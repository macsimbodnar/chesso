#!/usr/bin/env python3
"""S126's tie list, DEC-371 (13) as DEC-376 (2) rules it: every tie that ships is
inherited, each under the rule of the step that shipped it, applied by script to the
filtered corpus, and the list the fit reads is exactly that set.

    python3 adocs/data/S126_ties.py REPORT --out TIES
    python3 adocs/data/S126_ties.py --check TIES

REPORT is tools/feature_audit's output over S126's filtered training corpus
(adocs/data/S126_refit.sh audit).

THE SHIPPED TIES, enumerated from the landed families' own records and held to
them: S121's four (adocs/data/S121_screen_reading.txt, "== the ties at mask 5",
the tables that shipped), mobility_queen_mg and _eg 26 and 27 tied to 25; S125's
two (adocs/plan_done/S125_pawn_structure_completion.md, its candidate 02567's
P5 file), phalanx_mg and _eg 5 tied to 4; and S124's one, `endgame_scale 11 10`
(DEC-350 (2), adocs/plan_done/S124_endgame_scaling_factors.md), on a group
DEC-371 (2) freezes at F, so it is held by the freeze, both cells at 128, and
not passed to the tuner (ties_fit_mask() refuses a frozen end). S101, S122,
S123 and S135 recorded no tie; S102's columns ship at zero, frozen. The
enumeration is checked by script: every backticked tie line `<row> <cell>
<anchor>` in adocs/plan_done/*.md and adocs/data/*.txt (S126's own files left
out) and the S121 block must be one of these seven, and each of the seven must
be found in its record.

THE RULES, applied to REPORT's support lines: S121's (adocs/data/S121_screen.py
`ties`, its support_of and TIE_GAMES, 1000 games a half, the nearest supported
cell of the piece and half) over the mobility rows, and S125's
(adocs/data/S125_screen.py `ties`, DEC-331 (6), the same threshold, the nearest
supported cell of the array and half) over its family's free arrays, both run
by importing those files. A shipped tie the rule no longer names stays,
inherited; a shipped tie the rule names with another anchor, and any free cell
under 1000 games in any row that no shipped tie covers, are refused for the
coordinator (DEC-376 (2): "if a third tie turns up, add it under the same rule
and tell me").

--check TIES exits 0 when TIES holds exactly the six free shipped ties, 1
otherwise; adocs/data/S126_refit.sh fit refuses a list that differs.
"""
import argparse
import os
import re
import sys
import tempfile
from types import SimpleNamespace

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)

import S121_screen  # noqa: E402  (adocs/data/, by path)
import S125_screen  # noqa: E402

# (tie, the step that shipped it, the record it is read from)
SHIPPED = [
    ("mobility_queen_mg 26 25", "S121", "adocs/data/S121_screen_reading.txt"),
    ("mobility_queen_mg 27 25", "S121", "adocs/data/S121_screen_reading.txt"),
    ("mobility_queen_eg 26 25", "S121", "adocs/data/S121_screen_reading.txt"),
    ("mobility_queen_eg 27 25", "S121", "adocs/data/S121_screen_reading.txt"),
    ("phalanx_mg 5 4", "S125", "adocs/plan_done/S125_pawn_structure_completion.md"),
    ("phalanx_eg 5 4", "S125", "adocs/plan_done/S125_pawn_structure_completion.md"),
]
# Shipped on a group DEC-371 (2) freezes: held by the freeze, not passed.
FROZEN_SHIPPED = [
    ("endgame_scale 11 10", "S124", "adocs/plan_done/S124_endgame_scaling_factors.md"),
]
READING_BLOCK = "== the ties at mask 5 (audit/m5/ties.txt)"
TIE_LINE = re.compile(r"^(\w+) (\d+) (\d+)(?:\s+#.*)?$")
QUOTED = re.compile(
    r"`((?:mobility_[a-z]+|passed_[a-z_]+|candidate_passer|isolated_[a-z]+|doubled_file|"
    r"backward_rank|phalanx|supported|weak_unopposed|threat_[a-z]+|hanging_[a-z]+|ks_[a-z]+|"
    r"outpost|space)_(?:mg|eg)|endgame_scale) (\d+) (\d+)`")
SUPPORT = re.compile(r"^support (\w+)\[(\w+)\](?:\[(\w+)\])? rows (\d+) games (\d+)")
# Rows of the groups DEC-371 (2) freezes, whose cells no tie may bind.
FROZEN_ROWS = ("mopup_", "endgame_scale", "outpost_", "space_", "doubled_file_",
               "backward_rank_", "ks_defenders_", "tempo_")
S125_FREE_PARTS = ("P1", "P2", "P5", "P6", "P7")  # P3 and P4 frozen; P0's flats tie nothing


class Refused(Exception):
    pass


def s121_block():
    path = os.path.join(ROOT, "adocs/data/S121_screen_reading.txt")
    lines = open(path, encoding="utf-8").read().splitlines()
    try:
        start = lines.index(READING_BLOCK)
    except ValueError:
        raise Refused(f"{path} holds no `{READING_BLOCK}` block")
    found = []
    for line in lines[start + 1:]:
        if line.startswith("=="):
            break
        m = TIE_LINE.match(line.strip())
        if m:
            found.append(f"{m.group(1)} {m.group(2)} {m.group(3)}")
    return found


def enumerate_records():
    """Every tie the records name: S121's block and every quoted tie line."""
    found = {}
    for tie in s121_block():
        found.setdefault(tie, set()).add("adocs/data/S121_screen_reading.txt")
    for folder in ("adocs/plan_done", "adocs/data"):
        for name in sorted(os.listdir(os.path.join(ROOT, folder))):
            if name.startswith("S126_") or not name.endswith((".md", ".txt")):
                continue
            text = open(os.path.join(ROOT, folder, name), encoding="utf-8", errors="replace").read()
            for m in QUOTED.finditer(text):
                found.setdefault(f"{m.group(1)} {m.group(2)} {m.group(3)}", set()).add(f"{folder}/{name}")
    return found


def check_records():
    found = enumerate_records()
    want = {tie: record for tie, _step, record in SHIPPED + FROZEN_SHIPPED}
    problems = [f"{tie}, named in {', '.join(sorted(where))}, is no tie this list carries"
                for tie, where in sorted(found.items()) if tie not in want]
    problems += [f"{tie} is not in its record {record}"
                 for tie, record in sorted(want.items()) if record not in found.get(tie, set())]
    if problems:
        raise Refused("the records and the shipped list disagree: " + "; ".join(problems))
    print(f"records: {len(found)} ties named in the landed records, each one this list carries:")
    for tie, step, record in SHIPPED + FROZEN_SHIPPED:
        print(f"  {tie}  ({step}, {record})")


def s121_named(report):
    support = S121_screen.support_of(report)
    named = {}
    for half in ("mg", "eg"):
        for piece in S121_screen.PIECES:
            row = support[(half, piece)]
            supported = [c for c, (_, g) in enumerate(row) if g >= S121_screen.TIE_GAMES]
            if not supported:
                raise Refused(f"no {piece} {half} cell reaches {S121_screen.TIE_GAMES} games")
            for c, (rows, games) in enumerate(row):
                if games < S121_screen.TIE_GAMES:
                    anchor = min(supported, key=lambda a: (abs(a - c), a))
                    named[f"mobility_{piece}_{half} {c}"] = (anchor, rows, games)
    return named


def s125_named(report):
    named = {}
    with tempfile.TemporaryDirectory() as out:
        S125_screen.ties(SimpleNamespace(report=report, out=out))
        for part in S125_FREE_PARTS:
            for line in open(os.path.join(out, f"ties_{part}.txt"), encoding="utf-8"):
                m = re.match(r"^(\w+) (\d+) (\d+)\s+# rows (\d+) games (\d+)", line)
                if m:
                    named[f"{m.group(1)} {m.group(2)}"] = (int(m.group(3)), int(m.group(4)), int(m.group(5)))
    return named


def ties_in(path):
    out = set()
    for line in open(path, encoding="utf-8"):
        text = line.split("#", 1)[0].strip()
        if text:
            m = TIE_LINE.match(text)
            if not m:
                raise Refused(f"{path}: `{text}` is no tie line")
            out.add(f"{m.group(1)} {m.group(2)} {m.group(3)}")
    return out


def check(path):
    got = ties_in(path)
    want = {tie for tie, _s, _r in SHIPPED}
    if got != want:
        raise Refused(f"{path} ties {sorted(got)}, not exactly the shipped {sorted(want)} (DEC-376 (2))")
    print(f"ties-check: {path} holds exactly the {len(want)} shipped ties")


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("report", nargs="?")
    parser.add_argument("--out")
    parser.add_argument("--check")
    args = parser.parse_args()
    if args.check:
        check(args.check)
        return
    if not args.report or not args.out:
        raise Refused("REPORT and --out, or --check TIES")
    if os.path.exists(args.out):
        raise Refused(f"{args.out} exists: a tie list is written once, before the fit")

    check_records()
    named = {}
    print(f"rules: S121's and S125's, {S121_screen.TIE_GAMES} games a half, over {args.report}")
    for source, found in (("S121", s121_named(args.report)), ("S125", s125_named(args.report))):
        for key, (anchor, rows, games) in sorted(found.items()):
            named[key] = (anchor, rows, games, source)
            print(f"  {source} names {key} -> {anchor}: rows {rows}, games {games}")

    lines = [f"# S126's tie list, DEC-371 (13) as DEC-376 (2) rules it, by adocs/data/S126_ties.py from "
             f"{os.path.abspath(args.report)}",
             "# every tie that ships, under the rule of the step that shipped it; nothing else"]
    for tie, step, record in SHIPPED:
        row, cell, anchor = tie.split()
        key = f"{row} {cell}"
        if key in named and named[key][0] != int(anchor):
            raise Refused(f"{step}'s rule ties {key} to {named[key][0]} on this corpus, the shipped list to {anchor}")
        state = (f"{step}'s rule names it too, rows {named[key][1]} games {named[key][2]}" if key in named
                 else f"{step}'s rule no longer names it; inherited (DEC-376 (2))")
        lines.append(f"{tie}  # shipped, {step} ({record}); {state}")

    shipped_keys = {" ".join(t.split()[:2]) for t, _s, _r in SHIPPED}
    extra = [k for k in named if k not in shipped_keys]
    others = []
    for line in open(args.report, encoding="utf-8", errors="replace"):
        m = SUPPORT.match(line.strip())
        if not m or int(m.group(5)) >= S121_screen.TIE_GAMES:
            continue
        frozen = m.group(1).startswith(FROZEN_ROWS) or "[defenders]" in line
        row = m.group(1) if m.group(3) is None else f"{m.group(1)}_{m.group(2)}"
        cell = m.group(2) if m.group(3) is None else m.group(3)
        others.append(f"  {line.strip()}  ({'frozen, DEC-371 (2)' if frozen else 'free'})")
        if not frozen and not row.startswith("mobility_"):
            key = f"{row} {cell}"
            if key not in shipped_keys and key not in extra:
                extra.append(key)
    print(f"under {S121_screen.TIE_GAMES} games in the report: {len(others)} support lines")
    for line in others:
        print(line)
    if extra:
        raise Refused(f"a free cell under {S121_screen.TIE_GAMES} games no shipped tie covers: {sorted(extra)}; "
                      "the coordinator's (DEC-376 (2))")
    for tie, step, record in FROZEN_SHIPPED:
        lines.append(f"# {tie}: shipped, {step} ({record}), on a group DEC-371 (2) freezes at F; held by "
                     "the freeze, both cells at 128, not passed")
    with open(args.out, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")
    check(args.out)
    print(f"ties: {len(SHIPPED)} cells tied, every shipped tie and nothing else, written to {args.out}")
    print("ties: done")


if __name__ == "__main__":
    try:
        main()
    except (Refused, S121_screen.Refused, S125_screen.Refused) as error:
        print(f"refused: {error}")
        sys.exit(1)
