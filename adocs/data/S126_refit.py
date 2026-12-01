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

PASTE-CHECK holds a pasted tree to the candidate it is said to carry: every
array and define the candidate header emits reads in TREE's src/eval_tables.hpp
and src/evaluation.cpp as the header has it, and every group DEC-371 (2)
freezes reads REF's value (`git show REF:...`), so the tree plays the fit and
nothing beside it. Exit 1 on any difference.
"""
import argparse
import math
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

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
    args = parser.parse_args(argv)
    return {"fit-read": fit_read, "movement": movement, "gain": gain,
            "guard-read": guard_read, "paste-check": paste_check}[args.command](args)


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except Refused as error:
        print(f"refused: {error}")
        sys.exit(1)
