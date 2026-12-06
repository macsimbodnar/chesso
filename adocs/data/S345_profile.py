#!/usr/bin/env python3
"""S345's second profile audit: reads what adocs/data/S345_profile.sh records.
Standard library only.

    S345_profile.py read OUT        the reading, from OUT/{bench,pos11}.cg and OUT/counters.tsv
    S345_profile.py detail OUT      the line-level figures the audit's text quotes, and
                                    its estimates with the assumptions they rest on
    S345_profile.py check FILE      parse one callgrind file and hold its self costs to its totals
    S345_profile.py disasm BINARY   the static counts the estimates use: instructions per
                                    lookup source line and references to the tables a lookup
                                    reads, from objdump over build-prof's binary (debug lines
                                    needed)

WHY CALLGRIND. The 2026-10-08 performance audit profiled with samply on the
MacBook. samply is installed on the workstation but records nothing while
kernel.perf_event_paranoid is 2, and lowering it needs root (TOOLCHAIN.md), so
this audit counts instead of sampling: valgrind's callgrind, which runs the
binary on a simulated CPU and charges every instruction to the source line and
function it belongs to. Its figures are instructions, exact and repeatable,
not time. With --cache-sim and --branch-sim it also counts simulated cache
misses and mispredicted branches, and the reading prints kcachegrind's cycle
estimate beside the instructions,

    CEst = Ir + 10 * (Bcm + Bim) + 10 * (I1mr + D1mr + D1mw) + 100 * (ILmr + DLmr + DLmw),

which is a model of a CPU and not this one: a share that moves between the Ir
and CEst columns says where the time goes that instructions do not show, and
nothing more. Both columns are shares of the run's own total.

TWO VIEWS OF "BY FUNCTION". The binary is -O3: most small functions are
inlined, so a symbol's self cost holds its inlined callees. The symbol view
prints that. The source view charges each instruction to the function whose
source line it came from (callgrind keeps the line of inlined code, fi= and fe=
in the file), using the definitions in the tree's src/: a function's lines run
from its opening brace at column 0 to the next closing brace at column 0 (the
tree's clang-format style), and the name is read off the nearest line at column
0 above the brace that holds a "(". Lines outside every such range are printed
as FILE:(outside a function). Two kinds of cost land there and belong to a
function all the same: a function's prologue, which the compiler charges to
the signature line above the brace (negamax_at's on its declaration line,
search.cpp:(outside a function)), and functions defined inside a class body,
whose braces are indented (data_structures.hpp's unpacked_move_t constructor).
So a function's source-view share omits its prologue, and the reading prints
those lines apart rather than guess whose they are. The callers table reads
calls= records, so it sees only calls that were not inlined.
"""

import collections
import os
import re
import statistics
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(
    __file__))))

EVENTS = ("Ir", "Dr", "Dw", "I1mr", "D1mr", "D1mw", "ILmr", "DLmr", "DLmw",
          "Bc", "Bcm", "Bi", "Bim")


def cest(c):
    """kcachegrind's cycle estimate over a cost vector in EVENTS order."""
    ix = {name: i for i, name in enumerate(EVENTS)}
    branch = c[ix["Bcm"]] + c[ix["Bim"]]
    l1 = c[ix["I1mr"]] + c[ix["D1mr"]] + c[ix["D1mw"]]
    ll = c[ix["ILmr"]] + c[ix["DLmr"]] + c[ix["DLmw"]]
    return c[ix["Ir"]] + 10 * branch + 10 * l1 + 100 * ll


class Profile:
    def __init__(self):
        self.events = []
        self.totals = None
        self.cmd = ""
        self.by_fn = collections.defaultdict(lambda: [0] * len(EVENTS))
        self.by_line = collections.defaultdict(lambda: [0] * len(EVENTS))
        # (callee, caller fn, caller file, caller line) -> [count, cost...]
        self.call_sites = collections.defaultdict(
            lambda: [0] + [0] * len(EVENTS))
        self.calls_in = collections.Counter()
        self.fn_file = {}
        # (symbol, file, line) -> cost: which copy of an inlined line ran
        self.by_fn_line = collections.defaultdict(lambda: [0] * len(EVENTS))


def parse(path):
    p = Profile()
    names = {"fl": {}, "fn": {}, "ob": {}}
    space = {"fl": "fl", "fi": "fl", "fe": "fl", "cfi": "fl", "cfl": "fl",
             "fn": "fn", "cfn": "fn", "ob": "ob", "cob": "ob"}
    cur = {"fl": "???", "fn": "???", "ob": "???"}
    file_now = "???"
    callee = None
    pending_call = None  # (count) while the next cost line is a call's
    last_line = 0
    n_events = 0

    def name_of(kind, text):
        m = re.match(r"\((\d+)\)(?: (.*))?$", text)
        table = names[space[kind]]
        if not m:
            return text
        if m.group(2) is not None:
            table[m.group(1)] = m.group(2)
        return table[m.group(1)]

    def position(tok, base):
        if tok == "*":
            return base
        if tok[0] in "+-":
            return base + int(tok)
        return int(tok, 0)

    with open(path, encoding="utf-8", errors="replace") as handle:
        for raw in handle:
            line = raw.rstrip("\n")
            if not line or line[0] == "#":
                continue
            if line.startswith("events:"):
                p.events = line.split()[1:]
                n_events = len(p.events)
                if tuple(p.events) != EVENTS:
                    sys.exit(f"{path}: events {p.events}, expected {EVENTS}"
                             " (record with --cache-sim=yes --branch-sim=yes)")
                continue
            if line.startswith("totals:"):
                p.totals = [int(x) for x in line.split()[1:]]
                continue
            if line.startswith("cmd:"):
                p.cmd = line[4:].strip()
                continue
            if line.startswith("positions:"):
                if line.split()[1:] != ["line"]:
                    sys.exit(f"{path}: positions {line}, expected line")
                continue
            m = re.match(r"(ob|fl|fi|fe|fn|cob|cfi|cfl|cfn)=(.*)$", line)
            if m:
                kind, text = m.group(1), m.group(2)
                value = name_of(kind, text)
                if kind in ("fl", "fi", "fe"):
                    file_now = value
                    if kind == "fl":
                        cur["fl"] = value
                elif kind == "fn":
                    cur["fn"] = value
                    p.fn_file.setdefault(value, file_now)
                elif kind == "ob":
                    cur["ob"] = value
                elif kind == "cfn":
                    callee = value
                continue
            if line.startswith("calls="):
                parts = line[6:].split()
                pending_call = int(parts[0])
                continue
            if line.startswith(("jump=", "jcnd=")):
                sys.exit(f"{path}: jump records, record without --collect-jumps")
            if re.match(r"[a-z]+:", line):
                continue
            toks = line.split()
            if not toks or not re.match(r"^(\d+|0x[0-9a-fA-F]+|[+-]\d+|\*)$",
                                        toks[0]):
                sys.exit(f"{path}: unreadable line {line!r}")
            last_line = position(toks[0], last_line)
            costs = [int(x) for x in toks[1:]] + [0] * (n_events - len(toks) + 1)
            if pending_call is not None:
                key = (callee, cur["fn"], file_now, last_line)
                site = p.call_sites[key]
                site[0] += pending_call
                for i, c in enumerate(costs):
                    site[i + 1] += c
                p.calls_in[callee] += pending_call
                pending_call = None
                continue
            fn_cost = p.by_fn[cur["fn"]]
            line_cost = p.by_line[(file_now, last_line)]
            copy_cost = p.by_fn_line[(cur["fn"], file_now, last_line)]
            for i, c in enumerate(costs):
                fn_cost[i] += c
                line_cost[i] += c
                copy_cost[i] += c
    return p


def check(p, path):
    if p.totals is None:
        sys.exit(f"{path}: no totals line")
    summed = [0] * len(EVENTS)
    for cost in p.by_fn.values():
        for i, c in enumerate(cost):
            summed[i] += c
    if summed != p.totals:
        sys.exit(f"{path}: self costs sum to {summed}, totals say {p.totals}")
    return summed


# ---------------------------------------------------------------- source view

def function_ranges(path):
    """[(first line, last line, name)] for the functions defined in a source file."""
    try:
        with open(path, encoding="utf-8") as handle:
            lines = handle.read().split("\n")
    except OSError:
        return []
    out = []
    i = 0
    while i < len(lines):
        text = lines[i]
        if text.startswith("{"):
            sig = None
            for j in range(i - 1, max(-1, i - 40), -1):
                above = lines[j]
                if above and not above[0].isspace() and not above.startswith(("//", "#")):
                    sig = above
                    break
            if sig is None or "(" not in sig or re.match(
                    r"(struct|class|union|enum|namespace)\b", sig):
                i += 1
                continue
            m = re.search(r"([A-Za-z_~][\w:~]*)\s*\(", sig)
            name = m.group(1) if m else sig.strip()
            if text.rstrip().endswith("}") and text.strip() != "{":
                out.append((i + 1, i + 1, name))
                i += 1
                continue
            k = i + 1
            while k < len(lines) and not lines[k].startswith("}"):
                k += 1
            out.append((i + 1, k + 1, name))
            i = k + 1
            continue
        i += 1
    return out


_range_cache = {}


def source_function(file_name, line):
    """'file:function' for a line of src/, else the file name or '???'."""
    if file_name in ("???", ""):
        return "???"
    norm = file_name.replace("\\", "/")
    m = re.search(r"(?:^|/)src/([^/]+)$", norm)
    if not m:
        return os.path.basename(norm)
    base = m.group(1)
    if base not in _range_cache:
        _range_cache[base] = function_ranges(os.path.join(ROOT, "src", base))
    for first, last, name in _range_cache[base]:
        if first <= line <= last:
            return f"{base}:{name}"
    return f"{base}:(outside a function)"


# ---------------------------------------------------------------- reading

def pct(part, whole):
    return 100.0 * part / whole if whole else 0.0


def short(name, width=78):
    name = re.sub(r"\(.*\)$", "()", name) if len(name) > width else name
    return name if len(name) <= width else name[:width - 3] + "..."


def table(title, rows, total_ir, total_cest, n, extra=None):
    print(f"\n{title}")
    print(f"  {'Ir share':>8}  {'CEst share':>10}  {'Ir':>14}  name")
    shown = 0.0
    for name, cost in rows[:n]:
        ir_share = pct(cost[0], total_ir)
        shown += ir_share
        tail = f"  {extra(name)}" if extra else ""
        print(f"  {ir_share:7.2f} %  {pct(cest(cost), total_cest):9.2f} %  "
              f"{cost[0]:>14}  {short(name)}{tail}")
    print(f"  {shown:7.2f} %  in the {min(n, len(rows))} rows shown")


def counters(out):
    path = os.path.join(out, "counters.tsv")
    rows = collections.defaultdict(list)
    if not os.path.exists(path):
        return rows
    with open(path) as handle:
        for line in handle:
            x = line.split()
            # workload instructions <n> cycles <n> wall_ms <ms> scaled <0|1>
            if len(x) >= 9 and x[1] == "instructions":
                rows[x[0]].append((int(x[2]), int(x[4]), float(x[6]), x[8]))
    return rows


def nodes_of(out, workload):
    """The node total the profiled run itself printed, or None."""
    try:
        if workload == "bench":
            with open(os.path.join(out, "bench.cg.stdout")) as handle:
                return int(handle.read().split("\n")[-2].split()[0])
        with open(os.path.join(out, "pos11.cg.nodes")) as handle:
            return int(handle.read().split()[1])
    except (OSError, IndexError, ValueError):
        return None


# Out-of-line symbols whose call counts per node are printed whatever their rank;
# a call inlined at some site is not counted there.
COUNTED = ("evaluate_mobility_and_king_safety", "cheap_score", "make_move",
           "unmake_move", "move_gives_check", "see_ge", "score_move",
           "tt_get_entry", "tt_store_entry", "generate_moves_body",
           "generate_quiets", "quiescence", "negamax_at", "__memset")


# The out-of-line symbols whose call sites are printed: what the search calls,
# not the search's own recursion.
LEAF = re.compile(r"(?<![A-Za-z0-9])(evaluate_mobility_and_king_safety|cheap_score|"
                  r"evaluate_lazy|make_move|unmake_move|move_gives_check|see_ge|"
                  r"score_move|tt_get_entry|tt_store_entry|generate_moves_body|"
                  r"generate_quiets|pinned_pieces|pinned_to_king|side_to_move_checkers|"
                  r"pawn_pass|is_attacked|attackers_to_square|"
                  r"least_valuable_attacker|__memset)")


def read(out):
    real = counters(out)
    for workload in ("bench", "pos11"):
        path = os.path.join(out, f"{workload}.cg")
        if not os.path.exists(path):
            print(f"\n=== {workload}: no {path}")
            continue
        p = parse(path)
        totals = check(p, path)
        total_ir = totals[0]
        total_cest = cest(totals)
        ix = {name: i for i, name in enumerate(EVENTS)}
        # The command as the tree sees it, without the checkout's own path.
        print(f"\n=== {workload}: {p.cmd.replace(ROOT + os.sep, '')}")
        print(f"callgrind: Ir {total_ir}, CEst {total_cest} (Ir / CEst "
              f"{total_ir / total_cest:.3f}); D1 misses "
              f"{totals[ix['D1mr']] + totals[ix['D1mw']]}, LL data misses "
              f"{totals[ix['DLmr']] + totals[ix['DLmw']]}, mispredicted branches "
              f"{totals[ix['Bcm']] + totals[ix['Bim']]} of "
              f"{totals[ix['Bc']] + totals[ix['Bi']]}; self costs sum to the totals")
        if real.get(workload):
            inst = statistics.median(r[0] for r in real[workload])
            cyc = statistics.median(r[1] for r in real[workload])
            scaled = sorted({r[3] for r in real[workload]})
            print(f"perf_counters on build/src/chesso, {len(real[workload])} runs, "
                  f"median: instructions {inst:.0f}, cycles {cyc:.0f}, IPC "
                  f"{inst / cyc:.3f}, scaled {','.join(scaled)}; callgrind's Ir over "
                  f"those instructions {total_ir / inst:.4f}")
            # callgrind counts each iteration of a rep-prefixed string
            # instruction, the hardware counter one instruction per rep.
            rep = sum(c[0] for (f, _), c in p.by_line.items()
                      if os.path.basename(f).startswith("memset"))
            print(f"  without memset's rep iterations ({rep}): Ir {total_ir - rep}, "
                  f"over those instructions {(total_ir - rep) / inst:.5f}")

        nodes = nodes_of(out, workload)
        if nodes:
            print(f"nodes {nodes}: Ir per node {total_ir / nodes:.1f}, CEst per node "
                  f"{total_cest / nodes:.1f}")
            print("calls per node (out-of-line calls only):")
            for stem in COUNTED:
                n = sum(c for name, c in p.calls_in.items()
                        if name and re.search(rf"(?<![A-Za-z0-9]){stem}", name))
                print(f"  {stem:<36} {n:>12}  {n / nodes:8.4f}")

        by_fn = sorted(p.by_fn.items(), key=lambda kv: -kv[1][0])
        table("By symbol, self cost (inlined code counted in the symbol it was "
              "inlined into):", by_fn, total_ir, total_cest, 25,
              extra=lambda name: f"calls {p.calls_in.get(name, 0)}")

        by_src = collections.defaultdict(lambda: [0] * len(EVENTS))
        for (file_name, line), cost in p.by_line.items():
            key = source_function(file_name, line)
            acc = by_src[key]
            for i, c in enumerate(cost):
                acc[i] += c
        src_rows = sorted(by_src.items(), key=lambda kv: -kv[1][0])
        table("By source function, self cost (each instruction charged to the "
              "function whose source line it came from):", src_rows, total_ir,
              total_cest, 30)

        # Where the simulated data cache misses and mispredicted branches fall:
        # what a change to a structure's size, or to a branch, can save.
        d1 = lambda c: c[ix["D1mr"]] + c[ix["D1mw"]]
        ll = lambda c: c[ix["DLmr"]] + c[ix["DLmw"]]
        bm = lambda c: c[ix["Bcm"]] + c[ix["Bim"]]
        print(f"\nBy source function, simulated data misses and mispredicted "
              f"branches (D1 {d1(totals)}, LL {ll(totals)}, mispredicted "
              f"{bm(totals)}; CEst charges 10, 100 and 10):")
        print("  D1 share  LL share  mispredict share  name")
        for key, cost in sorted(by_src.items(),
                                key=lambda kv: -(d1(kv[1]) + bm(kv[1])))[:16]:
            print(f"   {pct(d1(cost), d1(totals)):6.2f} %  "
                  f"{pct(ll(cost), ll(totals)):6.2f} %  "
                  f"{pct(bm(cost), bm(totals)):15.2f} %  {key}")

        by_file = collections.defaultdict(lambda: [0] * len(EVENTS))
        for (file_name, line), cost in p.by_line.items():
            key = source_function(file_name, line).split(":")[0]
            acc = by_file[key]
            for i, c in enumerate(cost):
                acc[i] += c
        table("By source file:", sorted(by_file.items(), key=lambda kv: -kv[1][0]),
              total_ir, total_cest, 15)

        line_rows = sorted(p.by_line.items(), key=lambda kv: -kv[1][0])
        print("\nHottest source lines, self cost:")
        print(f"  {'Ir share':>8}  {'CEst share':>10}  line")
        for (file_name, line), cost in line_rows[:40]:
            print(f"  {pct(cost[0], total_ir):7.2f} %  "
                  f"{pct(cest(cost), total_cest):9.2f} %  "
                  f"{os.path.basename(file_name)}:{line}  "
                  f"{source_function(file_name, line).split(':', 1)[-1]}")

        print("\nCall sites of the out-of-line leaf symbols (the search's own "
              "recursion left out, where inclusive cost means nothing): count, "
              "inclusive Ir share of the call, site")
        through = collections.defaultdict(lambda: [0] * len(EVENTS))
        for (callee, caller, file_name, line), site in p.call_sites.items():
            if callee == caller or not callee or not LEAF.search(callee):
                continue
            acc = through[callee]
            for i, c in enumerate(site[1:]):
                acc[i] += c
        for callee, cost in sorted(through.items(), key=lambda kv: -kv[1][0])[:24]:
            print(f"  {short(callee)}: {pct(cost[0], total_ir):.2f} % inclusive "
                  f"through calls, {p.calls_in.get(callee, 0)} calls")
            sites = [(k, s) for k, s in p.call_sites.items()
                     if k[0] == callee and k[1] != callee]
            for (c, caller, file_name, line), site in sorted(
                    sites, key=lambda kv: -kv[1][1])[:5]:
                print(f"      {site[0]:>11}  {pct(site[1], total_ir):6.2f} %  "
                      f"{os.path.basename(file_name)}:{line} in {short(caller, 50)}")


# The source functions the audit's family table reads, by the step that wrote
# them (S101 threats; S121 mobility area and pins; S123 passers; S125 and S123
# share pawn_pass, which S118's pawn table caches).
DETAIL_FUNCTIONS = (
    "evaluation.cpp:threat_terms", "evaluation.cpp:threat_piece_reach",
    "bitboard.cpp:pinned_pieces", "bitboard.cpp:pinned_to_king",
    "evaluation.cpp:passer_family_side", "evaluation.cpp:candidate_passers",
    "evaluation.cpp:pawn_cells_reach", "evaluation.cpp:outside_pawn_terms",
    "evaluation.cpp:pawn_pass", "evaluation.cpp:for_each_cell",
    "evaluation.cpp:pawn_entry_of", "evaluation.cpp:pawn_entry_fill",
    "bitboard.cpp:is_attacked_with_occupancy")


def detail(out):
    """The line-level figures the audit's text quotes, both workloads."""
    for workload in ("bench", "pos11"):
        path = os.path.join(out, f"{workload}.cg")
        if not os.path.exists(path):
            continue
        p = parse(path)
        totals = check(p, path)
        ix = {name: i for i, name in enumerate(EVENTS)}
        total_ir = totals[0]
        nodes = nodes_of(out, workload)
        print(f"\n=== {workload}: {nodes} nodes, Ir {total_ir}")
        src = {}

        def text(file_name, line):
            base = os.path.basename(file_name)
            if base not in src:
                try:
                    with open(os.path.join(ROOT, "src", base)) as handle:
                        src[base] = handle.read().split("\n")
                except OSError:
                    src[base] = []
            body = src[base]
            return body[line - 1].strip()[:72] if 0 < line <= len(body) else ""

        def lines_of(names):
            rows = [((f, l), c) for (f, l), c in p.by_line.items()
                    if source_function(f, l) in names]
            return sorted(rows, key=lambda kv: (kv[0][0], kv[0][1]))

        print("\nThe selection sort, per line (Bc conditional branches, Bcm "
              "mispredicted, simulated):")
        all_bm = totals[ix["Bcm"]] + totals[ix["Bim"]]
        sort_ir = sort_bm = 0
        for (f, l), c in lines_of({"search.cpp:pick_next_move"}):
            sort_ir += c[0]
            sort_bm += c[ix["Bcm"]] + c[ix["Bim"]]
            print(f"  {os.path.basename(f)}:{l:<5} Ir {pct(c[0], total_ir):5.2f} % "
                  f"{c[0]:>12}  Bc {c[ix['Bc']]:>11}  Bcm {c[ix['Bcm']]:>10}  "
                  f"D1mr {c[ix['D1mr']]:>8}  {text(f, l)}")
        print(f"  total: Ir {pct(sort_ir, total_ir):.2f} %, mispredicted "
              f"{sort_bm} = {pct(sort_bm, all_bm):.2f} % of the run's")

        print("\nThe slider lookups, per line:")
        look = 0
        for (f, l), c in lines_of({"bitboard.hpp:get_bishop_attacks",
                                   "bitboard.hpp:get_rook_attacks",
                                   "bitboard.hpp:get_queen_attacks"}):
            look += c[0]
            print(f"  {os.path.basename(f)}:{l:<5} Ir {pct(c[0], total_ir):5.2f} % "
                  f"{c[0]:>12}  D1mr {c[ix['D1mr']]:>9}  {text(f, l)}")
        print(f"  total: Ir {pct(look, total_ir):.2f} %")

        print("\nThe evaluation's piece loop, lines naming the pins, the area or "
              "the pawn attacks (S121):")
        s121 = 0
        for (f, l), c in lines_of({"evaluation.cpp:evaluate_mobility_and_king_safety"}):
            t = text(f, l)
            if re.search(r"pinned|\barea\b|const bb_t pawn_attacks\[2\]|^neighbour_files", t):
                s121 += c[0]
                print(f"  {os.path.basename(f)}:{l:<5} Ir {pct(c[0], total_ir):5.2f} %  {t}")
        print(f"  total: Ir {pct(s121, total_ir):.2f} %")

        print("\nNamed source functions, self cost:")
        by_src = collections.Counter()
        for (f, l), c in p.by_line.items():
            by_src[source_function(f, l)] += c[0]
        for name in DETAIL_FUNCTIONS:
            print(f"  {pct(by_src[name], total_ir):5.2f} %  {name}")

        print("\nThe lazy shortcut: calls into the expensive stage by caller")
        lazy = sum(c for n, c in p.calls_in.items() if n and n.startswith("evaluate_lazy("))
        for (callee, caller, f, l), site in sorted(p.call_sites.items()):
            if callee and callee.startswith("int evaluate_mobility_and_king_safety<false>"):
                print(f"  {site[0]:>10} from {short(caller, 50)} ({os.path.basename(f)}:{l})")
        print(f"  evaluate_lazy calls {lazy}")

        print("\nThe evaluation's two entry points the search calls, inclusive:")
        whole = 0
        for stem in ("evaluate(board_t const*, pawn_table_t*)",
                     "evaluate_lazy(board_t const*, int, int, bool*, pawn_table_t*)"):
            inc = sum(site[1] for (callee, caller, f, l), site in p.call_sites.items()
                      if callee == stem and caller != callee)
            whole += inc
            print(f"  {pct(inc, total_ir):5.2f} %  {stem}, {p.calls_in.get(stem, 0)} calls")
        print(f"  {pct(whole, total_ir):5.2f} %  together")

        # S345 v2: the figures the audit quotes that the sections above do not
        # print, so that each is re-derived from this file. Line numbers are
        # 02c12ad's.
        print("\nThe selection sort by the symbol its copy runs in (line 855's "
              "conditional branches are the elements scanned, line 858's the picks):")
        copies = collections.defaultdict(lambda: [0, 0, 0])
        for (fn, f, l), c in p.by_fn_line.items():
            if source_function(f, l) != "search.cpp:pick_next_move" or not fn:
                continue
            stem = "negamax_at" if "negamax_at" in fn else (
                "quiescence" if fn.startswith("quiescence") else fn)
            acc = copies[stem]
            acc[0] += c[0]
            if l == 855:
                acc[1] += c[ix["Bc"]]
            if l == 858:
                acc[2] += c[ix["Bc"]]
        for stem, (ir, scanned, picks) in sorted(copies.items()):
            print(f"  {stem:<12} Ir {pct(ir, total_ir):5.2f} %  elements {scanned:>11}  "
                  f"picks {picks:>10}  elements a node {scanned / nodes:6.2f}")

        print("\nInstructions a call, three ways (symbol self: the symbol's own "
              "instructions, inlined code included, out-of-line calls excluded; "
              "own source lines: only instructions from the function's own lines; "
              "inclusive: everything executed between entry and return):")
        stages = (("the expensive stage", "int evaluate_mobility_and_king_safety<false>(",
                   "evaluation.cpp:evaluate_mobility_and_king_safety"),
                  ("the cheap stage", "cheap_score(", "evaluation.cpp:cheap_score"),
                  ("evaluate (entry point)", "evaluate(board_t const*, pawn_table_t*)", None),
                  ("evaluate_lazy (entry point)",
                   "evaluate_lazy(board_t const*, int, int, bool*, pawn_table_t*)", None))
        for label, stem, source in stages:
            syms = [n for n in p.by_fn if n and n.startswith(stem)]
            calls = sum(p.calls_in.get(n, 0) for n in syms)
            self_ir = sum(p.by_fn[n][0] for n in syms)
            inc = sum(site[1] for (callee, caller, f, l), site in p.call_sites.items()
                      if callee in syms and caller != callee)
            own = (sum(c[0] for (f, l), c in p.by_line.items()
                       if source_function(f, l) == source) if source else None)
            own_text = f"{own / calls:8.1f}" if own is not None else "       -"
            print(f"  {label:<28} calls {calls:>10}  symbol self {self_ir / calls:8.1f}  "
                  f"own source lines {own_text}  inclusive {inc / calls:8.1f}")

        print("\nFurther single figures:")
        d1_all = totals[ix["D1mr"]] + totals[ix["D1mw"]]
        for stem in ("game_tables()", "initialize_game_const_data(", "book_is_valid("):
            syms = [n for n in p.by_fn if n and n.startswith(stem)]
            ir = sum(p.by_fn[n][0] for n in syms)
            calls = sum(p.calls_in.get(n, 0) for n in syms)
            print(f"  {stem:<30} self {pct(ir, total_ir):6.3f} %  calls {calls:>11}  "
                  f"a node {calls / nodes:7.4f}")
        lines = collections.defaultdict(lambda: [0] * len(EVENTS))
        for (f, l), c in p.by_line.items():
            lines[(os.path.basename(f), l)] = c
        c = lines[("evaluation.cpp", 3833)]
        print(f"  evaluation.cpp:3833 (S101's unions)  Ir {pct(c[0], total_ir):5.2f} %  "
              f"{text('src/evaluation.cpp', 3833)}")
        c = lines[("bitboard.cpp", 375)]
        print(f"  bitboard.cpp:375 (the generator's store)  D1 write misses {c[ix['D1mw']]} "
              f"= {pct(c[ix['D1mw']], d1_all):.2f} % of all D1 misses  {text('src/bitboard.cpp', 375)}")
        print(f"  all D1 misses at CEst's 10 each: {pct(10 * d1_all, cest(totals)):.2f} % of CEst")
        print(f"  {pct(by_src['evaluation.cpp:chebyshev'], total_ir):5.2f} %  evaluation.cpp:chebyshev (source function)")
        for stem, caller_stem in (("is_attacked(bb_tables_t", "cheap_score("),
                                  ("void pawn_pass<false>", "")):
            sites = [(site[0], site[1]) for (callee, caller, f, l), site in p.call_sites.items()
                     if callee and callee.startswith(stem) and caller != callee
                     and caller.startswith(caller_stem)]
            n_calls = sum(s0 for s0, _ in sites)
            inc = sum(s1 for _, s1 in sites)
            print(f"  {stem} from {caller_stem or 'any caller'}: calls {n_calls}, inclusive "
                  f"{pct(inc, total_ir):.2f} %")

        print("\nThe largest lines charged to (outside a function), and the function "
              "whose signature holds the line (its prologue), else none:")

        def signature_owner(base, line):
            if base not in _range_cache:
                source_function("src/" + base, line)
            body = src.get(base)
            if body is None:
                text("src/" + base, 1)
                body = src[base]
            for first, last, name in _range_cache.get(base, []):
                if line >= first:
                    continue
                sig = next((j + 1 for j in range(first - 2, max(-1, first - 42), -1)
                            if body[j] and not body[j][0].isspace()
                            and not body[j].startswith(("//", "#"))), None)
                if sig is not None and sig <= line:
                    return name, sig, first
            return None

        outside = sorted(((c[0], f, l) for (f, l), c in p.by_line.items()
                          if source_function(f, l).endswith(":(outside a function)")),
                         reverse=True)[:8]
        for ir, f, l in outside:
            base = os.path.basename(f)
            owner = signature_owner(base, l)
            print(f"  {pct(ir, total_ir):5.2f} %  {base}:{l:<5} prologue of "
                  f"{owner[0] if owner else 'none':<34} {text(f, l)[:56]}")
        print("\nEach named function's signature lines, the cost the source view leaves "
              "outside it:")
        for name in ("evaluation.cpp:evaluate_mobility_and_king_safety",
                     "search.cpp:negamax_at", "search.cpp:pick_next_move",
                     "bitboard.cpp:generate_moves_body", "evaluation.cpp:threat_terms",
                     "search.cpp:quiescence", "evaluation.cpp:cheap_score"):
            base, fn = name.split(":")
            source_function("src/" + base, 1)
            if base not in src:
                text("src/" + base, 1)
            first = next(fr for fr, la, nm in _range_cache[base] if nm == fn)
            body = src[base]
            sig = next(j + 1 for j in range(first - 2, max(-1, first - 42), -1)
                       if body[j] and not body[j][0].isspace()
                       and not body[j].startswith(("//", "#")))
            ir = sum(c[0] for (f, l), c in p.by_line.items()
                     if os.path.basename(f) == base and sig <= l < first)
            own = sum(c[0] for (f, l), c in p.by_line.items() if source_function(f, l) == name)
            print(f"  {name:<50} lines {sig}-{first - 1}: {pct(ir, total_ir):5.2f} %  "
                  f"own lines {pct(own, total_ir):5.2f} %, together {pct(own + ir, total_ir):5.2f} %")

        estimates(p, out, workload, nodes, ix, total_ir)


# Static instruction counts of the slider lookups' source lines over every
# inlined site (STATIC_LINES), and the references to each piece's relevant-bits
# table, one a site (STATIC_SITES). Round one printed them by objdump over the
# profiled build-prof binary at 02c12ad (the matches' configuration plus -g,
# its .text byte-identical to build's, sha256 4af1ebecc74ee61f). Round two
# re-read them with this file's disasm mode on a rebuilt build-prof whose .text
# differs from the profiled one's (d98ad691b856c96f, equal to a build rebuilt
# beside it; the cause was not investigated), and the eight line counts and the
# two site counts came out equal to round one's. They weigh every site alike; the dynamic weights are
# not known.
STATIC_LINES = {50: 252, 51: 203, 52: 563, 53: 273, 64: 208, 65: 193, 66: 372, 67: 268}
STATIC_SITES = {"bishop": 85, "rook": 86}

# The assumptions the estimates rest on. None is measured here.
#   C_LOW  cycles a removed instruction costs at the least: 0.25 on a core that
#       issues four a cycle. Its upper value is not a constant: it is derived
#       per workload so that no corner implies more cycles than the run
#       measured (the cross-check printed with the estimates). The run's
#       instructions at that price, plus all its simulated mispredictions at
#       the corner's K x P, fill the measured cycles exactly. A corner that
#       prices no misprediction of its own still owes every misprediction the
#       model's least price, K 0.5 x P 15. Round two priced the upper value at
#       0.5, just under the run's 1 / IPC = 0.52, which already holds the
#       misprediction stalls the picker then priced again;
#   P   cycles a mispredicted branch costs on this core: 15 to 20, the range
#       usually quoted for the Skylake family; callgrind models no timing;
#   K   real mispredictions over callgrind's: callgrind's predictor is 16384
#       two-bit counters indexed by address and recent history, "typical of
#       ... around 2004" (valgrind's manual, Branch Simulation Specifics). A
#       newer predictor learns patterned branches such as loop exits better
#       and a data-dependent compare little better, so 0.5 to 1.0;
#   NEW instructions a pick of a two-pass vector argmax that keeps the first
#       maximum, 30 to 45: about 21 fixed (horizontal maximum, tail, the index,
#       the swap) plus about 0.9 an element over 14 elements a pick; counted
#       from its instruction mix, not compiled.
C_LOW = 0.25
P = (15, 20)
K = (0.5, 1.0)
NEW = (45, 30)


def estimates(p, out, workload, nodes, ix, total_ir):
    real = counters(out).get(workload)
    if not real:
        return
    cycles = statistics.median(r[1] for r in real)
    instructions = statistics.median(r[0] for r in real)
    totals = p.totals
    bm_all = totals[ix["Bcm"]] + totals[ix["Bim"]]

    def c_max(k, pen):
        """The largest price an instruction can carry with every misprediction at k x pen."""
        return (cycles - bm_all * k * pen) / instructions

    c_sort_high = c_max(K[1], P[1])
    c_flat_high = c_max(K[0], P[0])
    print(f"\nEstimates, not measurements: the audit's arithmetic from this run's counts "
          f"and the assumptions named in this file (C_LOW {C_LOW}, P {P}, K {K}, NEW {NEW}); "
          f"real cycles, median {cycles}; real instructions, median {instructions}; "
          f"simulated mispredictions, all {bm_all}:")
    print(f"  C's upper value: {c_sort_high:.3f} where mispredictions cost K {K[1]} x P {P[1]} "
          f"(the picker's high corner), {c_flat_high:.3f} where they cost K {K[0]} x P {P[0]} "
          f"(the lookups' high corners)")
    for label, c, k, pen in (("low corners", C_LOW, K[0], P[0]),
                             ("the picker's high corner", c_sort_high, K[1], P[1]),
                             ("the lookups' high corners", c_flat_high, K[0], P[0])):
        implied = instructions * c + bm_all * k * pen
        print(f"  cross-check, no corner may imply more cycles than the run measured: {label}, "
              f"instructions x {c:.3f} + mispredictions x {k} x {pen} = {implied / cycles:.3f} "
              f"of the measured cycles")
    sort = [0] * len(EVENTS)
    for (f, l), c in p.by_line.items():
        if source_function(f, l) == "search.cpp:pick_next_move":
            sort = [a + b for a, b in zip(sort, c)]
    line = {}
    for (f, l), c in p.by_line.items():
        if os.path.basename(f) in ("search.cpp", "bitboard.hpp"):
            line[(os.path.basename(f), l)] = c
    picks = line[("search.cpp", 858)][ix["Bc"]]
    bm_sort = sort[ix["Bcm"]] + sort[ix["Bim"]]
    bm_855 = line[("search.cpp", 855)][ix["Bcm"]]
    ir_sort = sort[0]

    def share(x):
        return 100.0 * x / cycles

    low = ir_sort * C_LOW + bm_sort * K[0] * P[0]
    high = ir_sort * c_sort_high + bm_sort * K[1] * P[1]
    print(f"  the selection sort: Ir {ir_sort}, {ir_sort / picks:.1f} a pick over {picks} picks, "
          f"mispredicted {bm_sort}")
    print(f"    its cycles, Ir x C + mispredicted x K x P: {share(low):.1f} to {share(high):.1f} %")
    for new, c, k, pen, label in ((NEW[0], C_LOW, K[0], P[0], "low"),
                                  (NEW[1], c_sort_high, K[1], P[1], "high")):
        removed_ir = ir_sort - picks * new
        # the compare's mispredictions go; the vector loop's exit may add one a pick
        removed_bm = bm_855 - (picks if label == "low" else 0)
        saved = removed_ir * c + removed_bm * k * pen
        print(f"    a vector pick, {label}: removes Ir {removed_ir} and {removed_bm} "
              f"mispredictions, {share(saved):.2f} % of cycles, nps "
              f"+{100.0 * saved / (cycles - saved):.1f} %")

    def lines_ir(numbers):
        return sum(line[("bitboard.hpp", n)][0] for n in numbers)

    per_site = {n: STATIC_LINES[n] / STATIC_SITES["bishop" if n < 60 else "rook"]
                for n in STATIC_LINES}
    shift_ir = lines_ir((52, 66))
    # the entry keeps two instructions of each shift line, a load of the stored
    # shift and the shift, at both corners; only the price differs
    entry = sum(line[("bitboard.hpp", n)][0] * (per_site[n] - 2) / per_site[n]
                for n in (52, 66))
    print(f"  the shift lines 52 and 66: Ir {100.0 * shift_ir / total_ir:.2f} %; "
          f"static {per_site[52]:.1f} and {per_site[66]:.1f} instructions a site")
    for label, c in (("low", C_LOW), ("high", c_flat_high)):
        saved = entry * c
        print(f"    a per-square entry, {label}: removes Ir {100.0 * entry / total_ir:.2f} %, "
              f"{share(saved):.2f} % of cycles, nps +{100.0 * saved / (cycles - saved):.1f} %")
    # PEXT keeps one or two instructions of the mask, multiply and shift lines
    for label, keep, c in (("low", 2, C_LOW), ("high", 1, c_flat_high)):
        removed = 0
        for lines in ((50, 51, 52), (64, 65, 66)):
            static = sum(per_site[n] for n in lines)
            removed += lines_ir(lines) * (static - keep) / static
        saved = removed * c
        print(f"    PEXT, {label}: removes Ir {100.0 * removed / total_ir:.2f} %, "
              f"{share(saved):.2f} % of cycles, nps +{100.0 * saved / (cycles - saved):.1f} % "
              f"(its shorter dependency chain not counted)")


def disasm(binary):
    """Prints, from objdump -d -l over a binary with debug lines, the figures
    STATIC_LINES and STATIC_SITES hold: the instructions charged to each slider
    lookup source line (bitboard.hpp 50 to 53 and 64 to 67) over every inlined
    site, each beside its STATIC_LINES value, then the references to the four
    tables a lookup reads, the two relevant-bits counts (one a site, the counts
    STATIC_SITES holds) and the two magic-number tables. Nothing else."""
    import subprocess
    dump = subprocess.run(["objdump", "-d", "-l", "--no-show-raw-insn", binary],
                          check=True, capture_output=True, text=True).stdout
    counts = collections.Counter()
    refs = collections.Counter()
    where = None
    for raw in dump.split("\n"):
        m = re.match(r"^/\S*/([^/\s]+):(\d+)", raw)
        if m:
            where = (m.group(1), int(m.group(2)))
            continue
        if re.match(r"^ +[0-9a-f]+:", raw):
            counts[where] += 1
            for name in ("bishop_relevant_bits_count", "rook_relevant_bits_count",
                         "bishop_magic_numbers", "rook_magic_numbers"):
                if f"{name}>" in raw:  # the symbol may be mangled, _ZL26...
                    refs[name] += 1
    for n in sorted(STATIC_LINES):
        print(f"bitboard.hpp:{n} {counts[('bitboard.hpp', n)]} instructions "
              f"(STATIC_LINES {STATIC_LINES[n]})")
    for name, n in sorted(refs.items()):
        print(f"references to {name}: {n} (STATIC_SITES counts one a site)")


def main(argv):
    if len(argv) == 3 and argv[1] == "read":
        read(argv[2])
        return 0
    if len(argv) == 3 and argv[1] == "detail":
        detail(argv[2])
        return 0
    if len(argv) == 3 and argv[1] == "disasm":
        disasm(argv[2])
        return 0
    if len(argv) == 3 and argv[1] == "check":
        p = parse(argv[2])
        totals = check(p, argv[2])
        print(f"{argv[2]}: {len(p.by_fn)} functions, {len(p.by_line)} lines, "
              f"Ir {totals[0]}, self costs sum to the totals")
        return 0
    sys.exit(__doc__)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
