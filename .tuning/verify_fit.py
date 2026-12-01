#!/usr/bin/env python3
"""Check that every one of the 1214 fitted numbers reached the engine's sources.

Re-extracts the weights from src/eval_tables.hpp and src/evaluation.cpp after the
paste and compares them, one by one, against the emitted header. A half-applied
fit looks like a fit that did not work, and a weight still holding the value the
engine shipped is indistinguishable from a term the fit had nothing to say about.

Usage: verify_fit.py <emitted.hpp> [--root TREE | --root=TREE]

823 since S134 folded the sixth passer bucket and rook on the seventh into the
tables (DEC-090): passed_pawn is five wide a phase and piece_placement three.
This list said six and four, and 827, until S083 -- the first fit pasted since
S076 -- found it; it would have refused a correct paste. 831 since S135, whose
four placement columns make piece_placement seven wide: a fit emitted by a
tuner built before S135 is three wide there and is refused here, which is
right, because it cannot place the four. --root names the tree read, the main
checkout by default.

955 since S121, whose mobility is eight one-dimensional tables, one per piece
type and half, 9, 14, 15 and 28 wide (src/evaluation.hpp, MOBILITY_WIDTH),
where it was mobility_mg[4] and mobility_eg[4]: a fit emitted by a tuner built
before S121 names arrays the engine no longer has and is refused, which is
right. .tuning/verify_fit.py is tracked -- .gitignore ignores `.tuning/*` and
then keeps `!.tuning/*.py` -- although S121's phase 1 wrote that it was
gitignored and landed this layout as adocs/data/S121_verify_fit.py alone; the
two are one file, copied over .tuning/verify_fit.py by S121's phase 2 commit.
.tuning/apply_fit.py needs no change, because its array pattern already takes
any one-dimensional `constexpr int name[N] = {...};`.

1013 since S123, whose passed pawn family is ten more one-dimensional arrays
in src/evaluation.cpp: passed_free, passed_safe, passed_king_own and
passed_king_enemy six wide a half (own ranks 2 to 7), candidate_passer five
(ranks 2 to 6). A fit emitted by a tuner built before S123 lacks them and is
refused, which is right.

1073 since S125, whose pawn structure family is fourteen more: isolated_backward
and weak_unopposed one wide a half, isolated_file and doubled_file seven (files
b to h), backward_rank three (own ranks 3 to 5), phalanx six (2 to 7) and
supported five (3 to 7). A fit emitted by a tuner built before S125 lacks them
and is refused, which is right.

1121 since S101, whose threat family is fourteen more: threat_pawn, hanging_piece,
threat_king and threat_push four wide a half, threat_piece five, threat_minor two
and hanging_pawn one. A fit emitted by a tuner built before S101 lacks them and is
refused, which is right.

1171 since S122, whose king safety family is ten more: ks_checks four wide a half,
ks_weak and ks_defenders one, ks_storm seven, and the curve's twelve inputs,
ks_curve. A fit emitted by a tuner built before S122 lacks them and is refused,
which is right.

1190 since S124, whose endgame family is nineteen more: mopup_mg and mopup_eg
three wide, and endgame_scale, thirteen cells of one half each. S124's phase 2b
found the list at 1171, so a paste of the family would have been checked on the
other 1171 alone. A fit emitted by a tuner built before S124 lacks them and is
refused, which is right.

1214 since S102, whose outposts and space are twenty-four more: outpost_mg and
outpost_eg nine wide, space_mg and space_eg three (src/evaluation.hpp,
OUTPOST_FEATURE_COUNT and SPACE_FEATURE_COUNT). S126's research pass found the
list at 1190 since c41996f, so a paste would have been checked on the other
1190 alone, the class S083 and S124 each found. A fit emitted by a tuner built
before S102 lacks them and is refused, which is right.
"""
import re
import sys


def arguments(flags):
    """(emitted, root, flags seen): the one positional, `--root TREE` or
    `--root=TREE`, and the bare flags this script knows. Anything else is
    refused, so a misspelt option cannot fall back to the main checkout."""
    emitted = None
    root = "/home/max/ws/chesso/"
    seen = set()
    args = sys.argv[1:]
    i = 0
    while i < len(args):
        arg = args[i]
        if arg == "--root":
            if i + 1 >= len(args) or not args[i + 1]:
                raise SystemExit("--root needs a directory")
            root = args[i + 1]
            i += 1
        elif arg.startswith("--root="):
            root = arg[len("--root="):]
            if not root:
                raise SystemExit("--root needs a directory")
        elif arg in flags:
            seen.add(arg)
        elif arg.startswith("-") or emitted is not None:
            raise SystemExit("unrecognised argument %s" % arg)
        else:
            emitted = arg
        i += 1
    if emitted is None:
        raise SystemExit("usage: %s <emitted.hpp> [--root TREE]" % sys.argv[0])
    return emitted, root.rstrip("/") + "/", seen


EMITTED, ROOT, _ = arguments(set())
TOTAL = 1214

WIDTHS = [
    ("PAWN", 1),
    ("KNIGHT", 1),
    ("BISHOP", 1),
    ("ROOK", 1),
    ("QUEEN", 1),
    ("psqt_mg", 384),
    ("psqt_eg", 384),
    ("mobility_knight_mg", 9),
    ("mobility_knight_eg", 9),
    ("mobility_bishop_mg", 14),
    ("mobility_bishop_eg", 14),
    ("mobility_rook_mg", 15),
    ("mobility_rook_eg", 15),
    ("mobility_queen_mg", 28),
    ("mobility_queen_eg", 28),
    ("king_safety_mg", 9),
    ("king_safety_eg", 9),
    ("passed_pawn_mg", 5),
    ("passed_pawn_eg", 5),
    ("pawn_structure_mg", 3),
    ("pawn_structure_eg", 3),
    ("piece_placement_mg", 7),
    ("piece_placement_eg", 7),
    ("tempo_mg", 1),
    ("tempo_eg", 1),
    ("passed_free_mg", 6),
    ("passed_free_eg", 6),
    ("passed_safe_mg", 6),
    ("passed_safe_eg", 6),
    ("passed_king_own_mg", 6),
    ("passed_king_own_eg", 6),
    ("passed_king_enemy_mg", 6),
    ("passed_king_enemy_eg", 6),
    ("candidate_passer_mg", 5),
    ("candidate_passer_eg", 5),
    ("isolated_backward_mg", 1),
    ("isolated_backward_eg", 1),
    ("isolated_file_mg", 7),
    ("isolated_file_eg", 7),
    ("doubled_file_mg", 7),
    ("doubled_file_eg", 7),
    ("backward_rank_mg", 3),
    ("backward_rank_eg", 3),
    ("phalanx_mg", 6),
    ("phalanx_eg", 6),
    ("supported_mg", 5),
    ("supported_eg", 5),
    ("weak_unopposed_mg", 1),
    ("weak_unopposed_eg", 1),
    ("threat_pawn_mg", 4),
    ("threat_pawn_eg", 4),
    ("threat_piece_mg", 5),
    ("threat_piece_eg", 5),
    ("threat_minor_mg", 2),
    ("threat_minor_eg", 2),
    ("hanging_piece_mg", 4),
    ("hanging_piece_eg", 4),
    ("hanging_pawn_mg", 1),
    ("hanging_pawn_eg", 1),
    ("threat_king_mg", 4),
    ("threat_king_eg", 4),
    ("threat_push_mg", 4),
    ("threat_push_eg", 4),
    ("ks_checks_mg", 4),
    ("ks_checks_eg", 4),
    ("ks_weak_mg", 1),
    ("ks_weak_eg", 1),
    ("ks_defenders_mg", 1),
    ("ks_defenders_eg", 1),
    ("ks_storm_mg", 7),
    ("ks_storm_eg", 7),
    ("ks_curve_mg", 12),
    ("ks_curve_eg", 12),
    ("mopup_mg", 3),
    ("mopup_eg", 3),
    ("endgame_scale", 13),
    ("outpost_mg", 9),
    ("outpost_eg", 9),
    ("space_mg", 3),
    ("space_eg", 3),
]


def extract(text):
    def strip(s):
        return re.sub(r"//[^\n]*", "", s)

    out = {}
    for name, value in re.findall(r"^#define (\w+)\s+(-?\d+)$", text, re.M):
        out[name] = [int(value)]
    for name in ("psqt_mg", "psqt_eg"):
        m = re.search(
            r"static constexpr int %s\[6\]\[64\] = \{(.*?)\n\};" % name, text, re.S
        )
        if m:
            out[name] = [int(v) for v in re.findall(r"-?\d+", strip(m.group(1)))]
    for name, body in re.findall(r"^(?:constexpr|const) int (\w+)\[\w+\] = \{([^}]*)\};", text, re.M):
        out[name] = [int(v) for v in re.findall(r"-?\d+", strip(body))]
    for name, value in re.findall(r"^(?:constexpr|const) int (\w+) = (-?\d+);", text, re.M):
        out[name] = [int(value)]
    return out


emitted = extract(open(EMITTED).read())
shipped = extract(
    open(ROOT + "src/eval_tables.hpp").read() + open(ROOT + "src/evaluation.cpp").read()
)

total = 0
same = 0
bad = []
for name, width in WIDTHS:
    if name not in emitted:
        bad.append("%s: missing from the emitted header" % name)
        continue
    if name not in shipped:
        bad.append("%s: missing from the engine sources" % name)
        continue
    a, b = emitted[name], shipped[name]
    if len(a) != width or len(b) != width:
        bad.append("%s: width %d emitted, %d shipped, %d expected" % (name, len(a), len(b), width))
        continue
    total += width
    same += sum(1 for x, y in zip(a, b) if x == y)
    if a != b:
        bad.append(
            "%s: %d of %d values differ from the emitted header"
            % (name, sum(1 for x, y in zip(a, b) if x != y), width)
        )

print("%d parameters compared, %d identical to the emitted header" % (total, same))
for line in bad:
    print("  MISMATCH " + line)
sys.exit(1 if (bad or total != TOTAL) else 0)
