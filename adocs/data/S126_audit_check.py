#!/usr/bin/env python3
"""S126's identity rule over the refit's free set, written 2026-12-01 before the
reading it judges (DEC-371 (5); the step file's "Phase 1").

    python3 adocs/data/S126_audit_check.py REPORT

REPORT is tools/feature_audit's output over S122's corpus with `--free` the
refit's 31 names (FREE below, the 1141 shipped columns; DEC-371 (2)), every
report but `columns`. The rule, clause by clause:

  - the trace is evaluate() on every row;
  - the zero columns are the 32 dead pawn squares and nothing else;
  - the dependencies by construction are S134's 7, S121's 8 and S124's corner
    pair, each holding on every row, and none further;
  - the whole design: rank exactly 1166 of 1214, nullity 48 (S124's local 1142
    and S102's 24; adocs/data/S102_preconditions.txt read 1166 on S083's
    corpus);
  - the eight levels each held by the tuner's projection, none free on both
    sides unheld, none held by the freeze;
  - the span: 48 of at most 48, eight of them projected levels, every null
    direction one Adam never moves or one held;
  - the free set: 1141 columns, rank modulo 2^61-1 1094, nullity 47 -- the 32
    dead columns, the 7 gauges and the 8 levels, spanning all 47;
  - the design and linearisation checks under 1e-6, S124's bound;
  - no collinearity line of a free column at R^2 0.99 or more, the tool's own
    line for a column the tables already carry; the frozen ones -- the bad
    bishop pair, S102's outposts and space -- are printed and decide nothing
    (S102 read space's count highest, 0.958, on S083's corpus).

Anything else stops for the coordinator before the fit. Prints the reading
and `audit-check: pass`, or raises with every clause that failed.

RESTATED 2026-12-01 by DEC-376 (1), before the re-read it judges: the linear
five of `king_safety` -- the term `king_safety.attackers`, ten columns -- are
frozen beside the curve that nearly duplicates them (S126_ks_r2.txt), the
group's shield and file terms staying free. The free set is 1141 less those
ten, **1131 columns, rank 1084, nullity 47**: the same 32 dead columns, 7
gauges and 8 levels, each dead or held, none of the ten frozen columns among
the 47; no free column's collinearity at 0.99 or more. Every other clause
stands as written.
"""
import re
import sys

FREE = ("material,psqt,mobility,king_safety.shield,king_safety.files,"
        "passed_pawns,pawn_structure,"
        "piece_placement.bishop_pair,piece_placement.rook_open,"
        "piece_placement.rook_half_open,piece_placement.trapped,"
        "passed_advance,passed_kings,candidate_passers,isolated_backward,"
        "isolated_files,phalanx,supported,weak_unopposed,threat_pawn,"
        "threat_piece,threat_minor,hanging_piece,hanging_pawn,threat_king,"
        "threat_push,ks_checks,ks_weak,ks_storm,ks_curve.core,"
        "ks_curve.checks,ks_curve.weak")
PARAMS, RANK_ALL = 1214, 1166
FREE_COLUMNS, FREE_RANK = 1131, 1084  # DEC-376 (1); DEC-371 (2)'s were 1141 and 1094
DEAD, GAUGES, LEVELS = 32, 7, 8
BY_CONSTRUCTION = {"S134": 7, "S121": 8, "S124": 1}
CHECK_BOUND = 1e-6
R2_STOP = 0.99
# The collinearity report's targets the refit freezes (DEC-371 (2)).
FROZEN_TARGETS = ("bad bishop", "bishop rammed", "outpost", "space")

TRACE = re.compile(r"^trace: \d+ rows, \d+ entries; (\d+) differ from evaluate\(\)")
ZERO = re.compile(r"^identities: (\d+) columns zero on every row:(.*)$")
BUILT = re.compile(r"^identities: by construction, (.*): (holds on every row|FAILS)$")
NO_MORE = "identities: no exact dependency beyond the ones listed above"
RANK = re.compile(r"^identities: rank over the rationals exactly (\d+) of (\d+), nullity (\d+)")
LEVEL = re.compile(r"^identities: mobility level, .*: (held by the tuner's projection|"
                   r"held by the freeze|free on both sides) ")
SPAN = re.compile(r"^identities: .* span (\d+) of at most (\d+) null dimensions: (.*)$")
SPAN_OK = "every null direction is one Adam never moves"
PROJECTED = ", 8 mobility levels held by projection,"
FREE_LINE = re.compile(
    r"^identities: the free set under --free (\S+): (\d+) columns, rank modulo "
    r"2\^61-1 (\d+), nullity (\d+); (\d+) zero columns, (\d+) gauges the tuner "
    r"holds and (\d+) mobility levels its projection holds span (\d+) of it: (.*)$")
FREE_OK = "every null direction of the free set is a dead column or one the tuner holds"
DESIGN = re.compile(r"^identities: design check: .* worst \|difference\| (\S+?)[;\s]")
LINEAR = re.compile(r"^identities: linearisation check: (\d+) rows .* worst "
                    r"\|difference\| (\S+) in d\(score\)/d\(param\)")
R2 = re.compile(r"^(.{18}) R\^2 (\S+)  on ")


def first(pattern, lines):
    return next((m for m in (pattern.match(x) for x in lines) if m), None)


def check(lines):
    problems = []

    m = first(TRACE, lines)
    if not m or int(m.group(1)) != 0:
        problems.append("the trace is not evaluate() on every row")

    m = first(ZERO, lines)
    names = m.group(2).split() if m else []
    dead = [z for z in names if re.fullmatch(r"psqt_(mg|eg)\[pawn\]\[[a-h][18]\]", z)]
    if len(dead) != DEAD or len(names) != DEAD:
        problems.append(f"zero columns {len(names)}, {len(dead)} of them dead pawn squares; "
                        f"the rule wants the {DEAD} and nothing else")

    counts = {tag: 0 for tag in ("S134", "S121", "S122", "S124")}
    for b in (BUILT.match(x) for x in lines):
        if not b:
            continue
        tag = re.search(r"\((S12[124])\)$", b.group(1))
        counts[tag.group(1) if tag else "S134"] += 1
        if b.group(2) == "FAILS":
            problems.append("a dependency by construction fails: " + b.group(1))
    for tag, want in list(BY_CONSTRUCTION.items()) + [("S122", 0)]:
        if counts[tag] != want:
            problems.append(f"{counts[tag]} of {tag}'s dependencies by construction, not {want}")
    if NO_MORE not in lines:
        problems.append("an exact dependency beyond the ones by construction")

    m = first(RANK, lines)
    if not m or tuple(int(x) for x in m.groups()) != (RANK_ALL, PARAMS, PARAMS - RANK_ALL):
        problems.append(f"the design's rank is not exactly {RANK_ALL} of {PARAMS}, "
                        f"nullity {PARAMS - RANK_ALL}")

    kinds = [k.group(1) for k in (LEVEL.match(x) for x in lines) if k]
    if kinds != ["held by the tuner's projection"] * LEVELS:
        problems.append(f"the levels read {kinds}, not {LEVELS} held by the tuner's projection")

    m = first(SPAN, lines)
    span_line = next((x for x in lines if SPAN.match(x)), "")
    if (not m or int(m.group(1)) != PARAMS - RANK_ALL or int(m.group(2)) != PARAMS - RANK_ALL
            or not m.group(3).startswith(SPAN_OK) or PROJECTED not in span_line):
        problems.append(f"the span line is not {PARAMS - RANK_ALL} of {PARAMS - RANK_ALL} "
                        "with the eight levels projected")

    m = first(FREE_LINE, lines)
    want = (FREE, FREE_COLUMNS, FREE_RANK, FREE_COLUMNS - FREE_RANK, DEAD, GAUGES, LEVELS,
            FREE_COLUMNS - FREE_RANK, FREE_OK)
    got = None
    if m:
        got = (m.group(1),) + tuple(int(x) for x in m.groups()[1:8]) + (m.group(9),)
    if got != want:
        problems.append(f"the free set reads {got}; the rule wants {want}")

    for name, pattern in (("design check", DESIGN), ("linearisation check", LINEAR)):
        m = first(pattern, lines)
        worst = float(m.groups()[-1]) if m else float("inf")
        if not worst < CHECK_BOUND:
            problems.append(f"the {name} reads {worst}, not under {CHECK_BOUND}")

    r2 = [(r.group(1).strip(), float(r.group(2))) for r in (R2.match(x) for x in lines) if r]
    if not r2:
        problems.append("no collinearity line")
    high = [(name, value) for name, value in r2
            if value >= R2_STOP and not name.startswith(FROZEN_TARGETS)]
    if high:
        problems.append(f"collinearity of a free column at or past {R2_STOP}: {high}")

    return problems, got, r2


def main():
    if len(sys.argv) != 2:
        raise SystemExit("usage: S126_audit_check.py REPORT")
    lines = open(sys.argv[1], encoding="utf-8", errors="replace").read().splitlines()
    problems, got, r2 = check(lines)
    print(f"audit-check {sys.argv[1]}: the rule's whole design {RANK_ALL} of {PARAMS}, "
          f"the free set {FREE_RANK} of {FREE_COLUMNS}, nullity {FREE_COLUMNS - FREE_RANK}: "
          f"{DEAD} dead, {GAUGES} gauges, {LEVELS} levels")
    if got:
        print(f"audit-check: free set read {got[1]} columns, rank {got[2]}, nullity {got[3]}, "
              f"span {got[7]}")
    if r2:
        name, value = max(r2, key=lambda x: x[1])
        print(f"audit-check: {len(r2)} collinearity lines, the highest {name} at {value:.6f}")
    if problems:
        raise SystemExit("audit-check: the identity rule fails: " + "; ".join(problems))
    print("audit-check: pass")


if __name__ == "__main__":
    main()
