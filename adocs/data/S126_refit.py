#!/usr/bin/env python3
"""S126's refit, the readings adocs/data/S126_refit.sh and adocs/data/S126_sprt.sh
take (DEC-371, DEC-373). Standard library only, plus adocs/data/S135_screen.py and
adocs/data/S122_screen.py, imported so headers and tools/margin_census --games
files are parsed exactly as the screens before it parsed them.

    S126_refit.py fit-read LOG
    S126_refit.py movement START.hpp CANDIDATE.hpp
    S126_refit.py gain NAME START_GAMES CANDIDATE_GAMES
    S126_refit.py guard-read FIXED GUARD SIDE
    S126_refit.py paste-check TREE --ref REF --candidate CANDIDATE.hpp
    S126_refit.py bounds HEADER --tree TREE [--worktree] [--terms]
    S126_refit.py shares HEAD.hpp CANDIDATE.hpp --tree TREE [--worktree]
    S126_refit.py tight HEAD.hpp CANDIDATE.hpp --tree TREE [--worktree] [--terms]
    S126_refit.py params-check TREE --ref REF [--ref-file FILE]
    S126_refit.py src-check TREE --ref REF --candidate CANDIDATE.hpp

FIT-READ prints how a tuner log stopped -- `stopped patience` or `stopped cap`,
the last a stop on --epochs before --patience fired -- with its best epoch and
its start and best losses.

MOVEMENT is DEC-371 (7)'s per-group reading between two emitted headers, the
start (the shipped constants, a zero-epoch run's) and the candidate: per group
of the tuner's (GROUPS below, each a set of the header's arrays or of their
cells), the L2 and the largest move, the columns moved by 1 or more, and every
group whose every column is 0 at the candidate while one was not at the start,
printed `STOP zeroed <group>`: DEC-371 (7)'s stop, a corpus finding for the
coordinator. Frozen groups are read too and must not move; one that moved
prints `STOP frozen moved <group>`. The five piece values are printed before
and after, and every input of the curve's two halves (DEC-376 (1)). Exit 0
whatever it reads; the shell reads the STOP lines.

GAIN reads two tools/margin_census --games files of one set (the start vector's
and the candidate's, one K, one margin) into the held-out gain, d = (start sse
- candidate sse) / rows, positive when the candidate predicts better, and its
error by game, the jackknife over games of the ratio of sums
(S122_screen.py side-read's arithmetic). Prints `gain NAME d se games rows`.

GUARD-READ takes three GAIN lines' files -- the fixed set's at its own K
(DEC-376 (5)), HEAD's guard games' and S122's side sample's, each at its own
K, named by --k-fixed, --k-guard and --k-side -- and applies DEC-371 (1)'s two
conditions to the guard games: d_guard > 1.645 se_guard, and |d_guard -
d_fixed| <= 2.58 sqrt(se_guard^2 + se_fixed^2), the two sets' games disjoint
and so independent. The fixed set's gain at the training K (--fixed-train,
--k-train), the fit's own reading, is printed beside it and decides nothing
here, as is the side sample. Prints `guard: pass` or `STOP: <which>`.

PASTE-CHECK holds a pasted tree's values to the candidate it is said to carry:
every array and define the candidate header emits reads in TREE's
src/eval_tables.hpp and src/evaluation.cpp as the header has it, and every group
DEC-371 (2) freezes reads REF's value (`git show REF:...`). It reads values only:
a code edit, or a constant the tuner does not emit, passes it. SRC-CHECK (phase
4's fast check) is what holds the two files whole: REF's src/ with the candidate
applied by REF's own apply_fit.py, compared token for token and word for word in
the comments, layout aside. Exit 1 on any difference.

BOUNDS, SHARES and TIGHT (S126's phase 4, DEC-380; S368's forms since S368) read what
the engine can hold: BOUNDS each weight-reading static_assert of src/evaluation.cpp
and src/eval_tables.hpp for a header over TREE's HEAD sources, by array, with --terms
(the `feasible` stage of S126_refit.sh prints it beside the compiler, which
decides); SHARES the three bounds a refit presses, every term's share at HEAD and at
a candidate and the largest uniform growth from HEAD's (its first reading, in the
forms before S368, adocs/data/S126_paste_headroom_shares.txt); TIGHT those bounds
as the source proves them beside the forms before S368 (phase 4's lead,
adocs/data/S126_paste_proofs.txt, which S368 built) and stage one were load_FEN to
refuse a ninth pawn, still a lead. HEADER, HEAD.hpp or CANDIDATE.hpp may be `HEAD`,
the sources' own constants; --worktree reads TREE's files as they stand rather than
its HEAD. adocs/data/S368_bounds.py enumerates the same bounds another way and asks
the compiler for its own values. PARAMS-CHECK holds a paste's
src/search_params.hpp to what S126_sprt.sh may play: the code REF's but
LazyEvalMargin's default and CorrHistMax's top at PAWN, a changed comment only a
block comment of the X-macro whose changed sentences name the pawn.
"""
import argparse
import difflib
import math
import os
import re
import subprocess
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from S135_screen import weights_of  # noqa: E402  (adocs/data/, by path)
from S122_screen import games_of  # noqa: E402

PIECES = ("PAWN", "KNIGHT", "BISHOP", "ROOK", "QUEEN")
MOBILITY = [f"mobility_{p}_{h}" for p in ("knight", "bishop", "rook", "queen") for h in ("mg", "eg")]


def both(name, cells=None):
    return [(f"{name}_mg", cells), (f"{name}_eg", cells)]


# The tuner's groups and terms (tools/tuner_groups.hpp free_mask(), PLACEMENT_TERMS
# and CURVE_TERMS) as arrays of the emitted header, or cells of one; and whether
# DEC-371 (2) frees them. Every value of a full header is in exactly one, 1214 in
# all, which movement() checks.
GROUPS = [
    ("material", [(p, None) for p in PIECES], True),
    ("psqt", [("psqt_mg", None), ("psqt_eg", None)], True),
    ("mobility", [(m, None) for m in MOBILITY], True),
    ("king_safety.attackers", both("king_safety", [0, 1, 2, 3, 4]), False),  # DEC-376 (1)
    ("king_safety.shield", both("king_safety", [5, 6]), True),
    ("king_safety.files", both("king_safety", [7, 8]), True),
    ("passed_pawns", both("passed_pawn"), True),
    ("pawn_structure", both("pawn_structure"), True),
    ("piece_placement.bishop_pair", both("piece_placement", [0]), True),
    ("piece_placement.rook_open", both("piece_placement", [1]), True),
    ("piece_placement.rook_half_open", both("piece_placement", [2]), True),
    ("piece_placement.bad_bishop", both("piece_placement", [3, 4]), False),
    ("piece_placement.trapped", both("piece_placement", [5, 6]), True),
    ("tempo", [("tempo_mg", None), ("tempo_eg", None)], False),
    ("passed_advance", both("passed_free") + both("passed_safe"), True),
    ("passed_kings", both("passed_king_own") + both("passed_king_enemy"), True),
    ("candidate_passers", both("candidate_passer"), True),
    ("isolated_backward", both("isolated_backward"), True),
    ("isolated_files", both("isolated_file"), True),
    ("doubled_files", both("doubled_file"), False),
    ("backward_ranks", both("backward_rank"), False),
    ("phalanx", both("phalanx"), True),
    ("supported", both("supported"), True),
    ("weak_unopposed", both("weak_unopposed"), True),
    ("threat_pawn", both("threat_pawn"), True),
    ("threat_piece", both("threat_piece"), True),
    ("threat_minor", both("threat_minor"), True),
    ("hanging_piece", both("hanging_piece"), True),
    ("hanging_pawn", both("hanging_pawn"), True),
    ("threat_king", both("threat_king"), True),
    ("threat_push", both("threat_push"), True),
    ("ks_checks", both("ks_checks"), True),
    ("ks_weak", both("ks_weak"), True),
    ("ks_defenders", both("ks_defenders"), False),
    ("ks_storm", both("ks_storm"), True),
    ("ks_curve.core", both("ks_curve", [0, 1, 2, 3, 4, 5]), True),
    ("ks_curve.checks", both("ks_curve", [6, 7, 8, 9]), True),
    ("ks_curve.weak", both("ks_curve", [10]), True),
    ("ks_curve.defenders", both("ks_curve", [11]), False),
    ("mopup", both("mopup"), False),
    ("endgame_scale", [("endgame_scale", None)], False),
    ("outposts", both("outpost"), False),
    ("space", both("space"), False),
]
# src/evaluation.hpp ks_curve_input_t's order; defenders, the last, is frozen.
CURVE_INPUTS = ("constant", "knight attackers", "bishop attackers", "rook attackers",
                "queen attackers", "zone attacks", "knight checks", "bishop checks",
                "rook checks", "queen checks", "weak", "defenders")
PARAMS = 1214
FREE_COLUMNS = 1131  # DEC-371 (2) less king_safety.attackers, DEC-376 (1)

BEST = re.compile(r"^best: train ([0-9.]+)\s+validation ([0-9.]+)\s+.*\(start ([0-9.]+) / ([0-9.]+)")
EPOCH = re.compile(r"^epoch\s+(\d+)\s+train (\S+)\s+validation (\S+).*?(\*)?$")
PATIENCE = "no improvement in "
RUN = re.compile(r"^// run\s+(\d+) epochs max")
# Under --lambda above 0 (a phase 3 trial) the tuner adds a `wdl` column, the held-out
# error against the game result, which the checkpoint and the stop read; fit-read prints it.
WDL = re.compile(r"^best: .*\swdl ([0-9.]+)\s+\(start .*\swdl ([0-9.]+)\)")
SIGNIFICANCE = 1.645
AGREEMENT = 2.58


class Refused(Exception):
    pass


def cells_of(weights, name, cells):
    if name not in weights:
        raise Refused(f"the header emits no {name}")
    values = weights[name]
    if cells is None:
        return [(name, i, v) for i, v in enumerate(values)]
    return [(name, i, values[i]) for i in cells]


def grouped(weights):
    """{group: [(array, index, value)]}, checked to cover 1214 values once each."""
    out = {}
    seen = set()
    for group, members, _free in GROUPS:
        out[group] = []
        for name, cells in members:
            for entry in cells_of(weights, name, cells):
                key = entry[:2]
                if key in seen:
                    raise Refused(f"{key} is in two groups")
                seen.add(key)
                out[group].append(entry)
    total = sum(len(v) for v in out.values())
    if total != PARAMS:
        raise Refused(f"the groups hold {total} values of the header, not {PARAMS}")
    free = sum(len(out[g]) for g, _m, f in GROUPS if f)
    if free != FREE_COLUMNS:
        raise Refused(f"DEC-371 (2)'s free groups hold {free} values, not {FREE_COLUMNS}")
    return out


def fit_read(args):
    best_epoch = 0
    patience = False
    best = None
    wdl = None
    cap = None
    for line in open(args.log, encoding="utf-8", errors="replace"):
        m = EPOCH.match(line.rstrip("\n"))
        if m and m.group(4):
            best_epoch = int(m.group(1))
        if line.startswith(PATIENCE):
            patience = True
        m = BEST.match(line)
        if m:
            best = m.groups()
        m = WDL.match(line)
        if m:
            wdl = m.groups()
    header = args.log[:-len(".log")] + ".hpp"
    if os.path.exists(header):
        for line in open(header, encoding="utf-8"):
            m = RUN.match(line)
            if m:
                cap = int(m.group(1))
    if best is None:
        raise Refused(f"{args.log} has no best: line; the fit did not finish")
    print(f"fit {args.log}: stopped {'patience' if patience else 'cap'}, cap {cap}, best epoch "
          f"{best_epoch}, validation {best[3]} -> {best[1]}, train {best[2]} -> {best[0]}"
          + (f"; against the result (wdl, what the stop read) {wdl[1]} -> {wdl[0]}" if wdl else ""))
    return 0


def movement(args):
    start = grouped(weights_of(open(args.start).read()))
    cand = grouped(weights_of(open(args.candidate).read()))
    stops = []
    print(f"{'group':32s} {'cols':>5s} {'L2':>10s} {'largest':>8s} {'moved>=1':>9s}  free")
    for group, _members, free in GROUPS:
        a = start[group]
        b = cand[group]
        deltas = [y[2] - x[2] for x, y in zip(a, b)]
        l2 = math.sqrt(sum(d * d for d in deltas))
        largest = max((abs(d) for d in deltas), default=0)
        moved = sum(1 for d in deltas if abs(d) >= 1)
        print(f"{group:32s} {len(a):5d} {l2:10.2f} {largest:8d} {moved:9d}  {'free' if free else 'frozen'}")
        if not free and moved:
            stops.append(f"STOP frozen moved {group}")
        if free and all(y[2] == 0 for y in b) and any(x[2] != 0 for x in a):
            stops.append(f"STOP zeroed {group}")
    values = weights_of(open(args.start).read())
    after = weights_of(open(args.candidate).read())
    print("pieces    " + ", ".join(f"{p} {values[p][0]} -> {after[p][0]}" for p in PIECES))
    # DEC-376 (1): the curve read whole, every input of both halves, start and candidate,
    # for the coordinator before any paste; nothing here judges it.
    for half in ("mg", "eg"):
        name = f"ks_curve_{half}"
        for i, label in enumerate(CURVE_INPUTS):
            state = "frozen" if i == len(CURVE_INPUTS) - 1 else "free"
            print(f"curve     {name}[{label}] {values[name][i]} -> {after[name][i]}  {state}")
    for line in stops:
        print(line)
    print(f"movement: {len(GROUPS)} groups, {sum(1 for s in stops if 'zeroed' in s)} zeroed, "
          f"{sum(1 for s in stops if 'frozen' in s)} frozen moved")
    return 0


def gain_of(start_path, cand_path):
    start = games_of(start_path)
    cand = games_of(cand_path)
    if [(g[1], g[2]) for g in start] != [(g[1], g[2]) for g in cand]:
        raise Refused(f"{start_path} and {cand_path} do not hold the same games in the same "
                      "order, row for row")
    rows = [g[2] for g in start]
    diff = [a[3] - b[3] for a, b in zip(start, cand)]
    n_rows = sum(rows)
    d = sum(diff) / n_rows
    total = sum(diff)
    leave = [(total - x) / (n_rows - r) for x, r in zip(diff, rows)]
    mean = sum(leave) / len(leave)
    se = math.sqrt((len(leave) - 1) / len(leave) * sum((v - mean) ** 2 for v in leave))
    return d, se, len(start), n_rows


def gain(args):
    d, se, games, rows = gain_of(args.start, args.candidate)
    print(f"gain {args.name} {d:+.8f} {se:.8f} {games} {rows}")
    return 0


def read_gain(path):
    for line in open(path, encoding="utf-8"):
        fields = line.split()
        if len(fields) == 6 and fields[0] == "gain":
            return fields[1], float(fields[2]), float(fields[3]), int(fields[4]), int(fields[5])
    raise Refused(f"{path} holds no `gain` line")


def guard_read(args):
    fixed = read_gain(args.fixed)
    guard = read_gain(args.guard)
    side = read_gain(args.side)
    labels = ((fixed, args.k_fixed, "the fixed set's own K, DEC-376 (5)"),
              (guard, args.k_guard, "the guard games' own K"),
              (side, args.k_side, "the side sample's own K"))
    if args.fixed_train:
        labels += ((read_gain(args.fixed_train), args.k_train,
                    "the training K, the fit's own reading (DEC-371 (7)), deciding nothing here"),)
    for (name, d, se, games, rows), k, what in labels:
        print(f"{name:10s} d {d:+.8f} +/- {se:.8f} by game at K {k} ({what}), {games} games, {rows} "
              f"rows, {d / se if se > 0 else float('inf'):+.2f} errors")
    _n, d_fixed, se_fixed, _g, _r = fixed
    _n, d_guard, se_guard, _g, _r = guard
    first = d_guard > SIGNIFICANCE * se_guard
    spread = math.sqrt(se_guard ** 2 + se_fixed ** 2)
    second = abs(d_guard - d_fixed) <= AGREEMENT * spread
    print(f"condition 1, positive past {SIGNIFICANCE} errors: d_guard {d_guard:+.8f} against "
          f"{SIGNIFICANCE * se_guard:.8f}: {'pass' if first else 'fail'}")
    print(f"condition 2, the fixed set's gain at its own K within {AGREEMENT} errors of the "
          f"difference: |{d_guard:+.8f} - {d_fixed:+.8f}| = {abs(d_guard - d_fixed):.8f} against "
          f"{AGREEMENT * spread:.8f}: {'pass' if second else 'fail'}")
    print(f"beside it, deciding nothing: S122's side sample d {side[1]:+.8f} +/- {side[2]:.8f} "
          f"at its own K {args.k_side}")
    if first and second:
        print("guard: pass")
    else:
        which = " and ".join(w for w, ok in (("condition 1", first), ("condition 2", second))
                             if not ok)
        print(f"STOP: the side reading, {which} (DEC-371 (1)): the fit stops for the "
              "coordinator, and regeneration by HEAD is the recommended answer")
    return 0


def paste_check(args):
    cand = weights_of(open(args.candidate).read())
    tree = {}
    ref = {}
    for path in ("src/eval_tables.hpp", "src/evaluation.cpp"):
        tree.update(weights_of(open(os.path.join(args.tree, path)).read()))
        ref.update(weights_of(subprocess.run(
            ["git", "-C", args.tree, "show", f"{args.ref}:{path}"],
            check=True, capture_output=True, text=True).stdout))
    problems = []
    emitted = grouped(cand)
    for group, members, free in GROUPS:
        for name, index, value in emitted[group]:
            if name not in tree:
                problems.append(f"the tree has no {name}")
                continue
            here = tree[name][index]
            if here != value:
                problems.append(f"{name}[{index}] reads {here} in the tree, {value} in the candidate")
            if not free and name in ref and ref[name][index] != here:
                problems.append(f"{name}[{index}], frozen by DEC-371 (2), reads {here} against "
                                f"REF's {ref[name][index]}")
    if problems:
        for line in problems[:20]:
            print(f"paste-check: {line}")
        raise Refused(f"{len(problems)} differences: the tree is not the candidate's paste")
    print(f"paste-check: every value the candidate emits is the tree's, the frozen ones "
          f"REF's ({args.ref})")
    return 0


# --------------------------------------------------- what the engine can hold (DEC-380)

# The static_asserts of src/evaluation.cpp and src/eval_tables.hpp whose truth a paste
# moves, each with the arithmetic that forms its bound, written out by array so a failing
# bound says which arrays fill it. The compiler is the proof checker, and the `feasible`
# stage (S126_refit.sh) asks it; this reading explains, and must agree with it. Constants
# the source declares as arrays (piece_placement_reach, outpost_reach, space_reach) are
# read from it; those written inside a function body or an assert are held to their
# source text by SNIPPETS, and a snippet the source no longer holds refuses the reading
# rather than repeat stale arithmetic.
#
# The forms are S368's: a side's men each add one cell of an array, at most fifteen a
# side, so an array reaches 15 x (its highest cell or 0 - its lowest or 0), seven times
# that for a king's distance; the piece-square tables read square by square, one man a
# square (psqt_reach() in src/eval_tables.hpp); the structure flats 15 x each weight;
# mop-up beside the part of stage one that counts no pawn, since its boards have none;
# mobility a half at a time, 15 x the four tables' spread with that half's threats.
# adocs/data/S368_bounds.py enumerates every one of them another way and must agree; the
# forms before S368 stay below as `before_s368_of()`, which `tight` prints beside them.
HALF = 32767
CURVE_LIMIT = 46340
INT32 = 2 ** 31 - 1
# ks_curve_reach's counts, read from the one line of source SNIPPETS holds them to: 15
# attackers of a type, any 15 men load_FEN accepts beside a king (S382).
CURVE_MOST_TEXT = "constexpr int most[12] = {1, 15, 15, 15, 15, 135, 8, 13, 14, 27, 9, 9};"
CURVE_MOST = tuple(int(v) for v in re.findall(r"\d+", CURVE_MOST_TEXT.split("=", 1)[1]))
SNIPPETS = (
    ("src/eval_tables.hpp", "for (int k = 0; k < 15; ++k) {"),
    ("src/eval_tables.hpp", "lowest[square] = std::max(lowest[square], -table[type][square]);"),
    ("src/eval_tables.hpp", "return (king_high - king_low) + fifteen_largest(highest) +\n"
                            "         fifteen_largest(lowest);"),
    ("src/eval_tables.hpp", "std::max(psqt_reach(psqt_mg), psqt_reach(psqt_eg));\n"
                            "static_assert(psqt_bound <= 32767,"),
    ("src/evaluation.cpp", "return 15 * (high - low);"),
    ("src/evaluation.cpp", "return pawn_cells_reach(free) + pawn_cells_reach(safe) +\n"
                           "         7 * (pawn_cells_reach(king_own) + pawn_cells_reach(king_enemy)) +\n"
                           "         pawn_cells_reach(candidate);"),
    ("src/evaluation.cpp", "int bound = psqt_reach(table) + outpost_space;"),
    ("src/evaluation.cpp", "int bound = pieces_half(table, placement, outpost_space) +\n"
                           "              pawn_cells_reach(passed) + family + structure_family;"),
    ("src/evaluation.cpp", "bound += 15 * weight;"),
    ("src/evaluation.cpp", "constexpr int reach[MOPUP_FEATURE_COUNT] = {6, 12, 7};"),
    ("src/evaluation.cpp", "above += reach[i] * std::max(weights[i], 0);\n"
                           "    below += reach[i] * std::max(-weights[i], 0);\n"
                           "  }\n"
                           "  return std::max(above, below);"),
    ("src/evaluation.cpp", "static constexpr int stage_one_with_mopup =\n"
                           "    std::max(stage_one_bound,\n"
                           "             std::max(pieces_half(psqt_mg,"),
    ("src/evaluation.cpp", "if (f < 0 || f > ENDGAME_SCALE_ONE) { return false; }"),
    ("src/evaluation.cpp", "int64_t{ENDGAME_SCALE_ONE} * GAME_PHASE_MAX *\n"
                           "            (int64_t{stage_one_with_mopup} +\n"
                           "             (15 * int64_t{std::max({PAWN, KNIGHT, BISHOP, ROOK, QUEEN})} +\n"
                           "              stage_one_with_mopup)) <\n"
                           "        int64_t{INT32_MAX},"),
    ("src/evaluation.cpp", "return pawn_cells_reach(pawn) + threat_piece_reach(piece) +\n"
                           "         pawn_cells_reach(minor) + pawn_cells_reach(hanging) +\n"
                           "         pawn_cells_reach(hanging_pawn) + pawn_cells_reach(king) * 8 / 15 +\n"
                           "         pawn_cells_reach(push);"),
    ("src/evaluation.cpp", "const int high = std::max({highest_or_zero(knight), highest_or_zero(bishop),\n"
                           "                             highest_or_zero(rook), highest_or_zero(queen)});"),
    ("src/evaluation.cpp", "static constexpr int mobility_bound =\n"
                           "    std::max(mobility_half(mobility_knight_mg,"),
    ("src/evaluation.cpp", "static_assert(mobility_bound <= 32767,"),
    ("src/evaluation.cpp", "return 8 * magnitude(checks[0]) + 13 * magnitude(checks[1]) +\n"
                           "         14 * magnitude(checks[2]) + 27 * magnitude(checks[3]) +\n"
                           "         9 * magnitude(weak[0]) + 9 * magnitude(defenders[0]) +\n"
                           "         3 * largest_entry(storm);"),
    ("src/evaluation.cpp", "static_assert(2 * (16 * (1 + 9) + 4 * 8) *\n"
                           "                          largest_weight(king_safety_mg, king_safety_eg) +\n"
                           "                      2 * std::max(ks_family_half(ks_checks_mg,"),
    ("src/evaluation.cpp", CURVE_MOST_TEXT),
    ("src/evaluation.cpp", "ks_curve_reach(ks_curve_eg)) <= 46340,"),
    ("src/evaluation.hpp", "inline constexpr int ENDGAME_SCALE_ONE = 128;"),
    ("src/evaluation.hpp", "#define GAME_PHASE_MAX 24"),
)
MOPUP_REACH = (6, 12, 7)
SCALE_ONE = 128
PHASE_MAX = 24
KS_PACKED = 2 * (16 * (1 + 9) + 4 * 8)
MEN = 15          # a side's men beside its king: load_FEN's 16 a colour, one a king
DISTANCE = 7      # chebyshev()'s largest, a king's distance to a push square
PASSER_FAMILY = ("passed_free", "passed_safe", "passed_king_own", "passed_king_enemy", "candidate_passer")
PASSER_KINGS = ("passed_king_own", "passed_king_enemy")
STRUCTURE_FAMILY = ("isolated_backward", "isolated_file", "doubled_file", "backward_rank",
                    "phalanx", "supported", "weak_unopposed")
THREAT_FAMILY = ("threat_pawn", "threat_piece", "threat_minor", "hanging_piece",
                 "hanging_pawn", "threat_king", "threat_push")
MOBILITY_TYPES = ("knight", "bishop", "rook", "queen")
HALVES = ("mg", "eg")


def source_of(tree, worktree=False):
    """{path: text} of TREE's sources the bounds read, held to SNIPPETS: its HEAD's, or with
    WORKTREE the files as they stand (a change read before it is committed)."""
    out = {}
    for path in ("src/eval_tables.hpp", "src/evaluation.cpp", "src/evaluation.hpp"):
        if worktree:
            with open(os.path.join(tree, path)) as handle:
                out[path] = handle.read()
        else:
            out[path] = subprocess.run(["git", "-C", tree, "show", f"HEAD:{path}"],
                                       check=True, capture_output=True, text=True).stdout
    where = "working" if worktree else "HEAD"
    for path, snippet in SNIPPETS:
        if snippet not in out[path]:
            raise Refused(f"{tree}'s {where} {path} no longer holds the arithmetic this reading "
                          f"repeats ({snippet.splitlines()[0]!r}): bring `bounds` to the source first")
    return out


REACHES = ("piece_placement_reach", "outpost_reach", "space_reach")


def reach_values(text, name):
    """A reach array of the source, each element evaluated: space_reach is written
    {24, 24 * 8, 24 * 15}, whose digits weights_of() reads apart (24, 24, 8, 24, 15), and
    the bounds read three reaches of 24, 24 and 8 from it until S368."""
    m = re.search(rf"\b{name}\[\w+\] = \{{([^}}]*)\}};", text)
    if not m:
        raise Refused(f"the sources declare no {name}")
    values = []
    for element in m.group(1).split(","):
        factors = [f.strip() for f in element.split("*")]
        if not all(re.fullmatch(r"-?\d+", f) for f in factors):
            raise Refused(f"{name} holds {element.strip()!r}, not a product of integers")
        value = 1
        for f in factors:
            value *= int(f)
        values.append(value)
    return values


def weights_over(header, source):
    """The header's weights over the sources', every array the bounds read; HEADER `HEAD`
    reads the sources' own constants."""
    weights = {}
    for path in ("src/eval_tables.hpp", "src/evaluation.cpp"):
        weights.update(weights_of(source[path]))
    for name in REACHES:
        weights[name] = reach_values(source["src/evaluation.cpp"], name)
    if header != "HEAD":
        weights.update(weights_of(open(header).read()))
    return weights


def spread(values):
    """max(highest, 0) - min(lowest, 0): pawn_cells_reach()'s form, over 15."""
    return max(max(values), 0) - min(min(values), 0)


def largest(values):
    """largest_entry()'s form."""
    return max(abs(v) for v in values)


def psqt_terms(table, half):
    """psqt_reach() (src/eval_tables.hpp) as (term, multiplicity, magnitude): the kings'
    spread, and the fifteen largest per-square highest entries of the five tables, each
    read as 0 where negative, and the fifteen largest per-square lowest negated, each read
    as 0 where negative; every square read, the pawn's on ranks 1 and 8 among them."""
    if len(table) != 384:
        raise Refused(f"psqt_{half} holds {len(table)} values")
    high = [max(max(table[t * 64 + sq] for t in range(5)), 0) for sq in range(64)]
    low = [max(-min(table[t * 64 + sq] for t in range(5)), 0) for sq in range(64)]
    return [(f"psqt_{half} kings, highest or 0 less lowest or 0", 1, spread(table[320:])),
            (f"psqt_{half} the 15 largest per-square highest entries", 1, sum(sorted(high)[-MEN:])),
            (f"psqt_{half} the 15 largest per-square lowest entries, negated", 1, sum(sorted(low)[-MEN:]))]


def pieces_terms(w, half):
    """pieces_half(): board->psqt, piece placement, S102's outposts and space."""
    terms = psqt_terms(w[f"psqt_{half}"], half)
    for f, (r, v) in enumerate(zip(w["piece_placement_reach"], w[f"piece_placement_{half}"])):
        terms.append((f"piece_placement_{half}[{f}]", r, abs(v)))
    for f, (r, v) in enumerate(zip(w["outpost_reach"], w[f"outpost_{half}"])):
        terms.append((f"outpost_{half}[{f}]", r, abs(v)))
    for f, (r, v) in enumerate(zip(w["space_reach"], w[f"space_{half}"])):
        terms.append((f"space_{half}[{f}]", r, abs(v)))
    return terms


def stage_one_terms(w, half):
    """stage_one_half() for one half as (term, multiplicity, magnitude); the bound is the
    sum of multiplicity x magnitude."""
    terms = pieces_terms(w, half)
    terms.append((f"passed_pawn_{half} spread", MEN, spread(w[f"passed_pawn_{half}"])))
    for f, v in enumerate(w[f"pawn_structure_{half}"]):
        terms.append((f"pawn_structure_{half}[{f}]", MEN, abs(v)))
    for name in PASSER_FAMILY:
        mult = MEN * DISTANCE if name in PASSER_KINGS else MEN
        terms.append((f"{name}_{half} spread", mult, spread(w[f"{name}_{half}"])))
    for name in STRUCTURE_FAMILY:
        terms.append((f"{name}_{half} spread", MEN, spread(w[f"{name}_{half}"])))
    return terms


def mopup_terms(w, half):
    """mopup_half(): one side's counts, signed for it, so the larger of the reaches times
    the positive weights and the reaches times the negative ones negated; one term, its
    magnitude that larger sum, the side it comes from in the name."""
    v = w[f"mopup_{half}"]
    above = sum(r * max(x, 0) for r, x in zip(MOPUP_REACH, v))
    below = sum(r * max(-x, 0) for r, x in zip(MOPUP_REACH, v))
    which = "positive" if above >= below else "negative"
    return [(f"mopup_{half}: 6, 12, 7 x its {which} weights", 1, max(above, below))]


def threat_terms(w, half):
    """threat_family_half() for one half as (term, multiplicity, magnitude): threat_piece
    by its own reach (its highest pair-or-triple of positive weights less its lowest of
    negative ones, times 15), threat_king's 15 x spread x 8 / 15 as 8 x spread (exact,
    15 x spread being a multiple of 15)."""
    p = w[f"threat_piece_{half}"]
    above = [max(x, 0) for x in p]
    below = [min(x, 0) for x in p]
    high = max(above[0] + above[2], above[1] + above[3] + above[4])
    low = min(below[0] + below[2], below[1] + below[3] + below[4])
    terms = []
    for name in THREAT_FAMILY:
        if name == "threat_piece":
            terms.append((f"threat_piece_{half} reach (high - low)", 15, high - low))
        elif name == "threat_king":
            terms.append((f"threat_king_{half} spread", 8, spread(w[f"{name}_{half}"])))
        else:
            terms.append((f"{name}_{half} spread", 15, spread(w[f"{name}_{half}"])))
    return terms


def mobility_terms(w, half):
    """mobility_half() and threat_family_half() for one half: 15 x the four tables' cells'
    spread, that half's, and the threats."""
    cells = [v for t in MOBILITY_TYPES for v in w[f"mobility_{t}_{half}"]]
    return ([(f"mobility_{half} the four tables' spread ({min(cells)} to {max(cells)})", MEN,
              spread(cells))] + threat_terms(w, half))


def ks_family_terms(w, half):
    """ks_family_half() for one half as (term, multiplicity, magnitude)."""
    c = w[f"ks_checks_{half}"]
    return [(f"ks_checks_{half}[0]", 8, abs(c[0])), (f"ks_checks_{half}[1]", 13, abs(c[1])),
            (f"ks_checks_{half}[2]", 14, abs(c[2])), (f"ks_checks_{half}[3]", 27, abs(c[3])),
            (f"ks_weak_{half}", 9, abs(w[f"ks_weak_{half}"][0])),
            (f"ks_defenders_{half}", 9, abs(w[f"ks_defenders_{half}"][0])),
            (f"ks_storm_{half} largest", 3, largest(w[f"ks_storm_{half}"]))]


def total(terms):
    return sum(m * v for _t, m, v in terms)


def with_mopup_of(w):
    """stage_one_with_mopup: the larger of stage_one_bound and, a half at a time, the
    pieces' part with mop-up. Returns (value, terms of the side that sets it, note)."""
    one = {h: stage_one_terms(w, h) for h in HALVES}
    beside = {h: pieces_terms(w, h) + mopup_terms(w, h) for h in HALVES}
    worst = max(HALVES, key=lambda h: total(one[h]))
    bworst = max(HALVES, key=lambda h: total(beside[h]))
    if total(one[worst]) >= total(beside[bworst]):
        return (total(one[worst]), one[worst],
                f"stage_one_bound's {worst} half; the pieces' part with mop-up reads "
                f"mg {total(beside['mg'])}, eg {total(beside['eg'])}")
    return (total(beside[bworst]), beside[bworst],
            f"the pieces' part with mop-up, the {bworst} half (mg {total(beside['mg'])}, "
            f"eg {total(beside['eg'])}); stage_one_bound {max(total(one[h]) for h in HALVES)}")


def bounds_of(w):
    """One entry for each weight-reading static_assert, in source order:
    (name, value, limit, holds, [(term, multiplicity, magnitude)], note). The value is
    formed as the source forms it; a `max` over halves keeps the larger side's terms, the
    note giving the other. `psqt_fits_packed` is the name S126_refit.sh's `feasible` keys
    on; the source's constant is psqt_bound since S368."""
    out = []
    ps = {h: psqt_terms(w[f"psqt_{h}"], h) for h in HALVES}
    pworst = max(HALVES, key=lambda h: total(ps[h]))
    psqt = total(ps[pworst])
    out.append(("psqt_fits_packed", psqt, HALF, psqt <= HALF, ps[pworst],
                f"src/eval_tables.hpp psqt_bound, the {pworst} half (mg {total(ps['mg'])}, "
                f"eg {total(ps['eg'])})"))
    one = {h: stage_one_terms(w, h) for h in HALVES}
    worst = max(HALVES, key=lambda h: total(one[h]))
    stage = total(one[worst])
    out.append(("stage_one_bound", stage, HALF, stage <= HALF, one[worst],
                f"src/evaluation.cpp stage_one_bound, the {worst} half (mg {total(one['mg'])}, "
                f"eg {total(one['eg'])})"))
    mopup, mterms, mnote = with_mopup_of(w)
    out.append(("stage_one_with_mopup", mopup, HALF, mopup <= HALF, mterms,
                f"src/evaluation.cpp stage_one_with_mopup, {mnote}"))
    scale = w["endgame_scale"]
    outside = sum(1 for f in scale if f < 0 or f > SCALE_ONE)
    out.append(("endgame_scale_range", outside, 0, outside == 0,
                [("endgame_scale cells outside [0, 128]", 1, outside)],
                f"src/evaluation.cpp: every factor in [0, {SCALE_ONE}]; they read {min(scale)} to {max(scale)}"))
    dearest = max(w[p][0] for p in PIECES)
    numerator = SCALE_ONE * PHASE_MAX * (2 * mopup + 15 * dearest)
    out.append(("endgame_factor_numerator", numerator, INT32, numerator < INT32,
                [("stage_one_with_mopup, twice", 2 * SCALE_ONE * PHASE_MAX, mopup),
                 ("the dearest piece", 15 * SCALE_ONE * PHASE_MAX, dearest)],
                "src/evaluation.cpp: the endgame factor's numerator in int32, strictly under"))
    mob = {h: mobility_terms(w, h) for h in HALVES}
    mworst = max(HALVES, key=lambda h: total(mob[h]))
    mobility = total(mob[mworst])
    out.append(("mobility_threats", mobility, HALF, mobility <= HALF, mob[mworst],
                f"src/evaluation.cpp mobility_bound, the {mworst} half (mg {total(mob['mg'])}, "
                f"eg {total(mob['eg'])})"))
    ks = largest(w["king_safety_mg"] + w["king_safety_eg"])
    fam = {h: ks_family_terms(w, h) for h in HALVES}
    fworst = max(fam, key=lambda h: total(fam[h]))
    safety = KS_PACKED * ks + 2 * total(fam[fworst])
    out.append(("king_safety_packed", safety, HALF, safety <= HALF,
                [("king_safety largest, either half", KS_PACKED, ks)] +
                [(t, 2 * m, v) for t, m, v in fam[fworst]],
                f"src/evaluation.cpp king safety's packed sum, the family's {fworst} half"))
    curve = {h: [(f"ks_curve_{h}[{CURVE_INPUTS[i]}]", m, abs(v))
                 for i, (m, v) in enumerate(zip(CURVE_MOST, w[f"ks_curve_{h}"]))] for h in HALVES}
    cworst = max(curve, key=lambda h: total(curve[h]))
    reach = total(curve[cworst])
    out.append(("ks_curve_reach", reach, CURVE_LIMIT, reach <= CURVE_LIMIT, curve[cworst],
                f"src/evaluation.cpp ks_curve_reach, the {cworst} half (mg {total(curve['mg'])}, "
                f"eg {total(curve['eg'])})"))
    return out


def before_s368_of(w):
    """The three bounds S368 tightened, as the source proved them before it (77e5fe7):
    {psqt_fits_packed, stage_one_bound, stage_one_with_mopup, mobility_threats: value}.
    32 x the largest psqt entry; stage one with the tables' 15 x spread, 2 x 15 x the
    largest magnitude of the passed buckets and S123's arrays (x 7 for a distance), 3 x
    15 x the largest flat; mop-up's every |weight| x its reach added on; mobility 32 x the
    largest cell of either half with the larger threat half."""
    out = {"psqt_fits_packed": 32 * max(largest(w["psqt_mg"]), largest(w["psqt_eg"]))}
    halves = {}
    for h in HALVES:
        table = w[f"psqt_{h}"]
        b = spread(table[320:]) + MEN * spread(table[:320])
        b += 2 * MEN * largest(w[f"passed_pawn_{h}"])
        b += len(w[f"pawn_structure_{h}"]) * MEN * largest(w[f"pawn_structure_{h}"])
        b += sum(r * abs(v) for r, v in zip(w["piece_placement_reach"], w[f"piece_placement_{h}"]))
        for name in PASSER_FAMILY:
            b += 2 * MEN * (DISTANCE if name in PASSER_KINGS else 1) * largest(w[f"{name}_{h}"])
        b += sum(MEN * spread(w[f"{name}_{h}"]) for name in STRUCTURE_FAMILY)
        b += sum(r * abs(v) for r, v in zip(w["outpost_reach"], w[f"outpost_{h}"]))
        b += sum(r * abs(v) for r, v in zip(w["space_reach"], w[f"space_{h}"]))
        halves[h] = b
    out["stage_one_bound"] = max(halves.values())
    out["stage_one_with_mopup"] = out["stage_one_bound"] + max(
        sum(r * abs(v) for r, v in zip(MOPUP_REACH, w[f"mopup_{h}"])) for h in HALVES)
    cells = max(largest(w[f"mobility_{t}_{h}"]) for t in MOBILITY_TYPES for h in HALVES)
    out["mobility_threats"] = 32 * cells + max(total(threat_terms(w, h)) for h in HALVES)
    return out


def eight_pawns_of(w):
    """Stage one with mop-up were load_FEN to refuse a ninth pawn a side, a UCI-surface
    change S368 excludes and reports: every pawn array's 15 men read as 8, the tables' 15
    unchanged (a side keeps fifteen men). A lead, proving nothing."""
    def scaled(terms):
        out = 0
        for t, m, v in terms:
            pawn = any(t.startswith(n) for n in ("passed_pawn", "pawn_structure") + PASSER_FAMILY
                       + STRUCTURE_FAMILY)
            out += (m * 8 // MEN if pawn else m) * v
        return out
    stage = max(scaled(stage_one_terms(w, h)) for h in HALVES)
    beside = max(total(pieces_terms(w, h) + mopup_terms(w, h)) for h in HALVES)
    return max(stage, beside)


def bounds(args):
    """Each weight-reading static_assert for HEADER over TREE's sources: `bound NAME VALUE
    LIMIT pass|over`, with --terms every non-zero term largest first, then `bounds: pass`
    or `bounds: NAME VALUE over LIMIT; ...`. Exit 0 whatever it reads."""
    w = weights_over(args.header, source_of(args.tree, args.worktree))
    over = []
    for name, value, limit, holds, terms, note in bounds_of(w):
        print(f"bound {name} {value} {limit} {'pass' if holds else 'over'}  ({note})")
        if args.terms:
            for term, mult, mag in sorted(terms, key=lambda t: -t[1] * t[2]):
                if mult * mag:
                    print(f"    {mult * mag:>10}  = {mult:>5} x {mag:<6} {term}")
        if not holds:
            over.append(f"{name} {value} over {limit}")
    print("bounds: " + ("; ".join(over) if over else "pass"))
    return 0


def shares(args):
    """DEC-380's table for the coordinator, in S368's forms: for the three bounds a refit
    presses -- stage_one_bound, stage_one_with_mopup and mobility_threats -- every term
    each reads, per half, with HEAD's magnitude, the candidate's, the multiplicity, the
    contribution and its share of that half's total at each; the largest magnitude the
    term alone could take with every other term at HEAD's; and the largest uniform factor
    every magnitude could grow by from HEAD's with each bound, and all three, still
    holding. Every bound is a sum or a max of sums of multiplicity x magnitude, the
    fifteen-largest sums included, so it is homogeneous of degree one in the weights and
    the uniform factor is limit / HEAD's value. All eight bounds' factors are printed
    after the three."""
    source = source_of(args.tree, args.worktree)
    head = weights_over(args.head, source)
    cand = weights_over(args.candidate, source)
    for label, path in (("HEAD", args.head), ("candidate", args.candidate)):
        if path == "HEAD":
            print(f"{label:<9} the sources' own constants")
        else:
            print(f"{label:<9} {path}, sha256 {sha256_of(path)}")
    print(f"tree      {args.tree}'s {'working' if args.worktree else 'HEAD'} sources "
          "(src/evaluation.cpp, src/eval_tables.hpp, src/evaluation.hpp)")
    print()

    def table(title, rows_h, rows_c, limit, note=""):
        th, tc = total(rows_h), total(rows_c)
        print(f"== {title}: HEAD {th}, candidate {tc}, limit {limit}{note}")
        print(f"   {'term':<52} {'mult':>5} {'HEAD':>6} {'cand':>6} {'HEAD x m':>9} {'share':>6} "
              f"{'cand x m':>9} {'share':>6} {'alone':>7}")
        for (term, m, vh), (_t, _m, vc) in sorted(zip(rows_h, rows_c), key=lambda r: -r[1][1] * r[1][2]):
            alone = (limit - (th - m * vh)) // m if m else 0
            print(f"   {term:<52} {m:>5} {vh:>6} {vc:>6} {m * vh:>9} {100 * m * vh / th if th else 0:>5.1f}% "
                  f"{m * vc:>9} {100 * m * vc / tc if tc else 0:>5.1f}% {alone:>7}")
        print()
        return th, tc

    print("`alone` is the largest magnitude that term could take with every other term at HEAD's and the")
    print("bound still holding: (limit - (HEAD's total - the term's HEAD contribution)) / multiplicity.")
    print("A psqt row's magnitude is a sum of fifteen squares' entries, not one entry.")
    print()
    for half in HALVES:
        table(f"stage_one_bound, the {half} half", stage_one_terms(head, half), stage_one_terms(cand, half), HALF)
    print("== stage_one_with_mopup: the larger of stage_one_bound and, on mop-up's boards (no pawn on them),")
    print("   the pieces' part with mop-up's term, which read:")
    for half in HALVES:
        table(f"the pieces' part with mop-up, the {half} half", pieces_terms(head, half) + mopup_terms(head, half),
              pieces_terms(cand, half) + mopup_terms(cand, half), HALF)
    for label, w in (("HEAD", head), ("candidate", cand)):
        value, _terms, note = with_mopup_of(w)
        print(f"   {label}: stage_one_with_mopup {value}, set by {note}; mop-up's weights mg {w['mopup_mg']}, "
              f"eg {w['mopup_eg']}")
    print()
    for half in HALVES:
        table(f"mobility_threats, the {half} half", mobility_terms(head, half), mobility_terms(cand, half), HALF)
    print("== the largest uniform factor from HEAD's magnitudes, every bound holding (limit / HEAD's value)")
    factors = []
    for name, value, limit, _holds, _terms, _note in bounds_of(head):
        if name == "endgame_scale_range":
            continue
        cvalue = next(v for n, v, *_ in bounds_of(cand) if n == name)
        f = limit / value if value else float("inf")
        factors.append((f, name))
        print(f"   {name:<26} HEAD {value:>10}  candidate {cvalue:>10}  limit {limit:>10}  factor {f:7.3f}"
              f"  (the candidate is {cvalue / value:6.3f} x HEAD's)")
    three = [(f, n) for f, n in factors if n in ("stage_one_bound", "stage_one_with_mopup", "mobility_threats")]
    print(f"   the three together: {min(three)[0]:.3f}, set by {min(three)[1]}; all seven that scale: "
          f"{min(factors)[0]:.3f}, set by {min(factors)[1]} (the scale factors' range does not scale)")
    return 0


def tight(args):
    """The three bounds S368 tightened, for each vector: as the source proves them now, as
    it proved them before S368, and stage one with mop-up were load_FEN to refuse a ninth
    pawn a side (a UCI-surface change S368 excludes; a lead). Mop-up reads each header's
    own weights, which a header older than b5948dd carries at 0."""
    source = source_of(args.tree, args.worktree)
    rows = []
    for label, path in (("HEAD", args.head), ("candidate", args.candidate)):
        w = weights_over(path, source)
        now = {n: v for n, v, *_ in bounds_of(w)}
        before = before_s368_of(w)
        if path == "HEAD":
            print(f"== {label}: the sources' own constants")
        else:
            print(f"== {label}: {path}, sha256 {sha256_of(path)}")
        edge = [w[f"psqt_{h}"][sq] for h in HALVES for sq in list(range(8)) + list(range(56, 64))]
        print(f"   the pawn's cells on ranks 1 and 8, read in the per-square highest and lowest: "
              f"{sum(1 for v in edge if v)} of {len(edge)} nonzero")
        print(f"   mop-up's weights: mg {w['mopup_mg']}, eg {w['mopup_eg']}")
        for h in HALVES:
            print(f"   stage one {h}: {total(stage_one_terms(w, h))}; the pieces' part with mop-up "
                  f"{total(pieces_terms(w, h) + mopup_terms(w, h))}; mobility {total(mobility_terms(w, h))}")
            if args.terms:
                for term, m, v in sorted(stage_one_terms(w, h) + mopup_terms(w, h) + mobility_terms(w, h),
                                         key=lambda r: -r[1] * r[2]):
                    if m * v:
                        print(f"      {m * v:>8}  = {m:>4} x {v:<6} {term}")
        for name in ("psqt_fits_packed", "stage_one_bound", "stage_one_with_mopup", "mobility_threats"):
            rows.append((label, name, before[name], now[name]))
        rows.append((label, "stage_one_with_mopup, 8 pawns a side", before["stage_one_with_mopup"],
                     eight_pawns_of(w)))
        print()
    print(f"{'vector':<10} {'bound':<38} {'before S368':>12} {'S368, the source':>17} {'limit':>6}")
    for label, name, then, now in rows:
        print(f"{label:<10} {name:<38} {then:>12} {now:>17} {HALF:>6} {'holds' if now <= HALF else 'over'}")
    print("The 8-pawn row is a lead: it needs load_FEN to refuse a ninth pawn, which S368 excludes.")
    return 0


def sha256_of(path):
    import hashlib
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


# ------------------------------------------- the paste's src/search_params.hpp (DEC-380)

# The rule S126_sprt.sh holds src/search_params.hpp to, written 2026-12-01 in phase 4
# (finding 2): the paste moves LazyEvalMargin's default to the candidate's margin and
# CorrHistMax's top to PAWN (DEC-307 (2)), and may restate the comment sentences that give
# the pawn's value; nothing else. The file is read as C++ tokens, so a comment is known
# from code by the language and not by the look of a line:
#
#   code     everything outside comments -- identifiers, numbers, punctuation, string
#            and character literals; a line-continuation backslash is whitespace. The
#            tree's code tokens must be REF's one for one, except the default of the
#            X(LAZY_EVAL_MARGIN, "LazyEvalMargin", default, min, max) row and the max of
#            the X(CORRHIST_MAX, "CorrHistMax", default, min, max) row; and that max
#            must equal the tree's `#define PAWN` (src/eval_tables.hpp).
#   comments /* ... */ and // ... to the end of the line, paired in order with REF's
#            (the same count, so none is added, removed or moved past code). A pair
#            that differs must be a block comment inside the CHESSO_SEARCH_PARAMS(X)
#            macro in both files, and every sentence that differs -- the text with the
#            macro's trailing backslashes and runs of whitespace taken out, split after
#            `.`, `!` or `?` -- must name the pawn ("pawn", any case) in the version it
#            is in. A sentence that does not name the pawn reads as REF's.
MACRO = "CHESSO_SEARCH_PARAMS(X)"
TOKEN = re.compile(r"""\s+|\\\n|[A-Za-z_]\w*|\d\w*|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|.""", re.S)


def lex(text):
    """(code tokens [(token, offset)], comments [(kind, text, offset)]) of C++ source."""
    code, comments = [], []
    i = 0
    while i < len(text):
        if text.startswith("/*", i):
            j = text.find("*/", i + 2)
            if j < 0:
                raise Refused("an unterminated /* comment")
            comments.append(("block", text[i + 2:j], i))
            i = j + 2
        elif text.startswith("//", i):
            j = text.find("\n", i)
            j = len(text) if j < 0 else j
            comments.append(("line", text[i + 2:j], i))
            i = j
        else:
            m = TOKEN.match(text, i)
            tok = m.group(0)
            if not tok.isspace() and tok != "\\\n":
                code.append((tok, i))
            i = m.end()
    return code, comments


def macro_span(text):
    """[start, end) of the CHESSO_SEARCH_PARAMS(X) macro: its #define line to the first
    line after it that does not end in a backslash."""
    start = text.find("#define " + MACRO)
    if start < 0:
        raise Refused(f"no #define {MACRO}")
    pos = start
    while True:
        end = text.find("\n", pos)
        if end < 0:
            return start, len(text)
        if not text[pos:end].rstrip().endswith("\\"):
            return start, end
        pos = end + 1


def row_fields(code, name):
    """Indices in `code` of the five arguments of the X(name, ...) row."""
    for k in range(len(code) - 11):
        if code[k][0] == "X" and code[k + 1][0] == "(" and code[k + 2][0] == name:
            fields, cur = [], k + 2
            while code[cur][0] != ")":
                if code[cur][0] != ",":
                    fields.append(cur)
                cur += 1
            # A negative number is two tokens; these rows hold none.
            if len(fields) != 5:
                raise Refused(f"the X({name}, ...) row is not five plain fields")
            return fields
    raise Refused(f"no X({name}, ...) row")


def sentences(comment):
    flat = re.sub(r"\s+", " ", re.sub(r"\\\s*\n", " ", comment)).strip()
    return [s for s in re.split(r"(?<=[.!?])\s+", flat) if s]


def params_check(args):
    path = os.path.join(args.tree, "src/search_params.hpp")
    tree_text = open(path).read()
    if args.ref_file:
        ref_text = open(args.ref_file).read()
    else:
        ref_text = subprocess.run(["git", "-C", args.tree, "show", f"{args.ref}:src/search_params.hpp"],
                                  check=True, capture_output=True, text=True).stdout
    tables = open(os.path.join(args.tree, "src/eval_tables.hpp")).read()
    pawn = re.findall(r"^#define PAWN\s+(-?\d+)$", tables, re.M)
    if len(pawn) != 1:
        raise Refused("the tree's src/eval_tables.hpp has no single #define PAWN")
    pawn = pawn[0]
    problems = []

    ref_code, ref_comments = lex(ref_text)
    code, comments = lex(tree_text)
    allowed = {}
    for name, field in (("LAZY_EVAL_MARGIN", 2), ("CORRHIST_MAX", 4)):
        a, b = row_fields(ref_code, name), row_fields(code, name)
        if a[field] != b[field]:
            problems.append(f"the X({name}, ...) row moved among the code")
        allowed[b[field]] = name
    if len(code) != len(ref_code):
        problems.append(f"the code is {len(code)} tokens and REF's {len(ref_code)}: code was added or removed")
    else:
        for k, ((tok, off), (ref_tok, _)) in enumerate(zip(code, ref_code)):
            if tok != ref_tok and k not in allowed:
                line = tree_text.count("\n", 0, off) + 1
                problems.append(f"code differs at line {line}: '{ref_tok}' -> '{tok}'")
    top = code[row_fields(code, "CORRHIST_MAX")[4]][0]
    if top != pawn:
        problems.append(f"CorrHistMax's top is {top} and the tree's PAWN {pawn} (DEC-307 (2))")

    if len(comments) != len(ref_comments):
        problems.append(f"{len(comments)} comments against REF's {len(ref_comments)}: a comment was added or removed")
    else:
        span, ref_span = macro_span(tree_text), macro_span(ref_text)
        for (kind, text, off), (ref_kind, ref_text_c, ref_off) in zip(comments, ref_comments):
            if (kind, text) == (ref_kind, ref_text_c):
                continue
            line = tree_text.count("\n", 0, off) + 1
            if kind != "block" or ref_kind != "block" or not (span[0] <= off < span[1]) \
                    or not (ref_span[0] <= ref_off < ref_span[1]):
                problems.append(f"the comment at line {line} changed and is no block comment of {MACRO}")
                continue
            new, old = sentences(text), sentences(ref_text_c)
            matcher = difflib.SequenceMatcher(a=old, b=new, autojunk=False)
            for op, i1, i2, j1, j2 in matcher.get_opcodes():
                if op == "equal":
                    continue
                for s in old[i1:i2] + new[j1:j2]:
                    if not re.search(r"pawn", s, re.I):
                        problems.append(f"the comment at line {line} changes a sentence that names no pawn: '{s[:80]}'")
    if problems:
        for p in problems[:20]:
            print(f"params-check: {p}")
        raise Refused(f"{len(problems)} differences beyond the paste's: src/search_params.hpp")
    margin = code[row_fields(code, "LAZY_EVAL_MARGIN")[2]][0]
    changed = sum(1 for c, r in zip(comments, ref_comments) if c[:2] != r[:2])
    print(f"params-check: code REF's but LazyEvalMargin {margin} and CorrHistMax's top {top} = PAWN; "
          f"{changed} comment(s) changed, each sentence naming the pawn")
    return 0


# ------------------------------------- the paste's two evaluation files (phase 4's fast check)

PASTED = ("src/eval_tables.hpp", "src/evaluation.cpp")


def expected_paste(tree, ref, candidate, scratch):
    """REF's src/ by `git archive` into SCRATCH with CANDIDATE applied by REF's own
    .tuning/apply_fit.py: what a paste of the candidate onto REF is, and nothing beside."""
    archive = subprocess.run(["git", "-C", tree, "archive", ref, "src"], check=True, capture_output=True).stdout
    subprocess.run(["tar", "-x", "-C", scratch], input=archive, check=True)
    tool = os.path.join(scratch, "apply_fit.py")
    with open(tool, "w") as handle:
        handle.write(subprocess.run(["git", "-C", tree, "show", f"{ref}:.tuning/apply_fit.py"], check=True,
                                    capture_output=True, text=True).stdout)
    done = subprocess.run([sys.executable, tool, candidate, "--root", scratch], capture_output=True, text=True)
    if done.returncode != 0:
        raise Refused(f"REF's apply_fit.py could not place {candidate}: {done.stdout}{done.stderr}")


def comment_stream(comments):
    """Every comment's text in order, as one run of words: a comment re-wrapped by
    clang-format reads the same, a word added, removed or changed does not."""
    return " ".join(" ".join(text.split()) for _kind, text, _off in comments).split()


def src_check(args):
    """The tree's src/eval_tables.hpp and src/evaluation.cpp against REF's with the
    candidate applied (expected_paste), read as C++ tokens by lex(): the code tokens one
    for one and the comments' words in order. Layout -- clang-format's wrapping, spacing,
    a comment's line breaks -- is not compared. Nothing else may differ: not code (an
    assert relaxed, a pack widened, any logic), not a constant the tuner does not emit
    (piece_placement_reach, outpost_reach, space_reach, mop-up's reach, the curve's
    most), not a comment's words. A comment that states a pasted value stays as REF
    wrote it, a dated record; restating it is no part of a paste that is played."""
    import tempfile
    problems = []
    with tempfile.TemporaryDirectory(prefix="s126_src_check.") as scratch:
        expected_paste(args.tree, args.ref, args.candidate, scratch)
        for path in PASTED:
            mine = open(os.path.join(args.tree, path)).read()
            want = open(os.path.join(scratch, path)).read()
            code, comments = lex(mine)
            want_code, want_comments = lex(want)
            tokens, want_tokens = [t for t, _ in code], [t for t, _ in want_code]
            if tokens != want_tokens:
                matcher = difflib.SequenceMatcher(a=want_tokens, b=tokens, autojunk=False)
                shown = 0
                for op, i1, i2, j1, j2 in matcher.get_opcodes():
                    if op == "equal":
                        continue
                    line = mine.count("\n", 0, code[min(j1, len(code) - 1)][1]) + 1 if code else 0
                    problems.append(f"{path} line {line}: code {op}: "
                                    f"'{' '.join(want_tokens[i1:i2])[:60]}' -> '{' '.join(tokens[j1:j2])[:60]}'")
                    shown += 1
                    if shown == 5:
                        break
            words, want_words = comment_stream(comments), comment_stream(want_comments)
            if words != want_words:
                matcher = difflib.SequenceMatcher(a=want_words, b=words, autojunk=False)
                for op, i1, i2, j1, j2 in matcher.get_opcodes():
                    if op != "equal":
                        problems.append(f"{path}: a comment's words {op}: "
                                        f"'{' '.join(want_words[i1:i2])[:60]}' -> '{' '.join(words[j1:j2])[:60]}'")
                        break
    if problems:
        for p in problems:
            print(f"src-check: {p}")
        raise Refused(f"{len(problems)} differences: {', '.join(PASTED)} are not REF's with the candidate pasted")
    print(f"src-check: {', '.join(PASTED)} are REF's ({args.ref}) with {args.candidate} applied, token for token "
          f"and word for word in the comments; layout aside, nothing else")
    return 0


def main(argv):
    parser = argparse.ArgumentParser(description="S126's refit readings.")
    sub = parser.add_subparsers(dest="command", required=True)
    c = sub.add_parser("fit-read")
    c.add_argument("log")
    c = sub.add_parser("movement")
    c.add_argument("start")
    c.add_argument("candidate")
    c = sub.add_parser("gain")
    c.add_argument("name")
    c.add_argument("start")
    c.add_argument("candidate")
    c = sub.add_parser("guard-read")
    c.add_argument("fixed")
    c.add_argument("guard")
    c.add_argument("side")
    c.add_argument("--k-fixed", required=True)
    c.add_argument("--k-guard", required=True)
    c.add_argument("--k-side", required=True)
    c.add_argument("--fixed-train", default="")
    c.add_argument("--k-train", default="")
    c = sub.add_parser("paste-check")
    c.add_argument("tree")
    c.add_argument("--ref", required=True)
    c.add_argument("--candidate", required=True)
    c = sub.add_parser("bounds")
    c.add_argument("header", help="a tuner-emitted header, or HEAD for the sources' own constants")
    c.add_argument("--tree", required=True)
    c.add_argument("--worktree", action="store_true", help="read TREE's files as they stand, not its HEAD")
    c.add_argument("--terms", action="store_true")
    c = sub.add_parser("shares")
    c.add_argument("head")
    c.add_argument("candidate")
    c.add_argument("--tree", required=True)
    c.add_argument("--worktree", action="store_true")
    c = sub.add_parser("tight")
    c.add_argument("head")
    c.add_argument("candidate")
    c.add_argument("--tree", required=True)
    c.add_argument("--worktree", action="store_true")
    c.add_argument("--terms", action="store_true")
    c = sub.add_parser("src-check")
    c.add_argument("tree")
    c.add_argument("--ref", required=True)
    c.add_argument("--candidate", required=True)
    c = sub.add_parser("params-check")
    c.add_argument("tree")
    c.add_argument("--ref", required=True)
    c.add_argument("--ref-file", default="", help="REF's src/search_params.hpp from a file, for a smoke")
    args = parser.parse_args(argv)
    return {"fit-read": fit_read, "movement": movement, "gain": gain,
            "guard-read": guard_read, "paste-check": paste_check,
            "bounds": bounds, "shares": shares, "tight": tight, "src-check": src_check, "params-check": params_check}[args.command](args)


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except Refused as error:
        print(f"refused: {error}")
        sys.exit(1)
