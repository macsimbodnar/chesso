#!/usr/bin/env python3
"""S126's phase 3: the tuner's 1214 columns by name, in tools/tuner_layout.hpp's
order, which is the order a tools/tuner --vector file holds them in. Standard
library only, plus adocs/data/S135_screen.py's header parser.

    S126_phase3_columns.py check HEADER VECTOR
    S126_phase3_columns.py values START_VECTOR CANDIDATE_VECTOR

CHECK reads HEADER's arrays in this order and refuses unless they are VECTOR's
integers one for one: the layout below is held to the tuner's own output, so a
column named here is the column the fit moved.

VALUES prints each piece's middlegame and endgame value at both vectors --
material plus the mean of its live table squares plus the mean of its mobility
cells, a sum no held direction moves (a gauge or a level shifts one part by
what it takes from another) -- and the three sums the holds keep a piece:
its two levels (mobility row less table half) and the gauge's squares.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from S135_screen import weights_of  # noqa: E402

PIECES = ("PAWN", "KNIGHT", "BISHOP", "ROOK", "QUEEN")
TABLE_PIECES = ("pawn", "knight", "bishop", "rook", "queen", "king")
MOBILITY_PIECES = (("knight", 9), ("bishop", 14), ("rook", 15), ("queen", 28))

# tools/tuner_layout.hpp's bases, MG_BASE to SPC_EG_BASE, as (array, width) a
# block; the pairs after the mobility rows are each `<name>_mg` then `<name>_eg`.
PAIRS = (("king_safety", 9), ("passed_pawn", 5), ("pawn_structure", 3), ("piece_placement", 7),
         ("tempo", 1), ("passed_free", 6), ("passed_safe", 6), ("passed_king_own", 6),
         ("passed_king_enemy", 6), ("candidate_passer", 5), ("isolated_backward", 1),
         ("isolated_file", 7), ("doubled_file", 7), ("backward_rank", 3), ("phalanx", 6),
         ("supported", 5), ("weak_unopposed", 1), ("threat_pawn", 4), ("threat_piece", 5),
         ("threat_minor", 2), ("hanging_piece", 4), ("hanging_pawn", 1), ("threat_king", 4),
         ("threat_push", 4), ("ks_checks", 4), ("ks_weak", 1), ("ks_defenders", 1),
         ("ks_storm", 7), ("ks_curve", 12), ("mopup", 3))
TAIL = (("endgame_scale", 13), ("outpost_mg", 9), ("outpost_eg", 9), ("space_mg", 3),
        ("space_eg", 3))
PARAMS = 1214


def layout():
    """[(array, cell)] for every column, in the vector's order."""
    out = [(p, 0) for p in PIECES]
    for half in ("mg", "eg"):
        out += [(f"psqt_{half}", i) for i in range(6 * 64)]
    for half in ("mg", "eg"):
        for piece, width in MOBILITY_PIECES:
            out += [(f"mobility_{piece}_{half}", i) for i in range(width)]
    for name, width in PAIRS:
        for half in ("mg", "eg"):
            out += [(f"{name}_{half}", i) for i in range(width)]
    for name, width in TAIL:
        out += [(name, i) for i in range(width)]
    assert len(out) == PARAMS, len(out)
    return out


COLUMNS = layout()
INDEX = {c: i for i, c in enumerate(COLUMNS)}


def label(i):
    """A readable name for column i: a table square as piece and square."""
    name, cell = COLUMNS[i]
    if name.startswith("psqt_"):
        return f"{name}[{TABLE_PIECES[cell // 64]}][{cell % 64}]"
    return f"{name}[{cell}]"


def read_vector(path):
    """(header lines, [int] * 1214) of a tools/tuner --vector file."""
    head, values = [], []
    for line in open(path, encoding="utf-8"):
        line = line.rstrip("\n")
        if not line:
            continue
        if line.startswith("#"):
            head.append(line)
        else:
            values.append(int(line))
    if len(values) != PARAMS:
        raise SystemExit(f"refused: {path} holds {len(values)} values, not {PARAMS}")
    return head, values


def write_vector(path, head, values, note):
    """VALUES under HEAD's lines and a `# phase3` note, in the tuner's form."""
    with open(path, "w", encoding="utf-8") as out:
        for line in head:
            out.write(line + "\n")
        out.write(f"# phase3 {note}\n")
        for v in values:
            out.write(f"{int(v)}\n")


def header_values(path):
    """The header's arrays read in the vector's order."""
    w = weights_of(open(path, encoding="utf-8").read())
    flat = {}
    for name, values in w.items():
        if name in ("psqt_mg", "psqt_eg"):
            flat[name] = values
        else:
            flat[name] = values
    return [flat[name][cell] for name, cell in COLUMNS]


def piece_value(v, t, half):
    squares = [v[INDEX[(f"psqt_{half}", t * 64 + s)]] for s in range(64)]
    if t == 0:
        squares = squares[8:56]
    mob = 0.0
    if 1 <= t <= 4:
        name, width = MOBILITY_PIECES[t - 1]
        mob = sum(v[INDEX[(f"mobility_{name}_{half}", i)]] for i in range(width)) / width
    mat = v[INDEX[(PIECES[t], 0)]] if t < 5 else 0
    return mat, sum(squares) / len(squares), mob


def values(argv):
    _h, a = read_vector(argv[0])
    _h, b = read_vector(argv[1])
    print(f"values: start {argv[0]}, candidate {argv[1]}")
    for t, piece in enumerate(TABLE_PIECES):
        for half in ("mg", "eg"):
            s, c = piece_value(a, t, half), piece_value(b, t, half)
            print(f"   {piece:6s} {half}: value {sum(s):7.1f} -> {sum(c):7.1f} ({sum(c) - sum(s):+7.1f}); material {s[0]} -> {c[0]}, "
                  f"mean square {s[1]:+.1f} -> {c[1]:+.1f}, mean mobility cell {s[2]:+.1f} -> {c[2]:+.1f}")
    for t in range(1, 5):
        name, width = MOBILITY_PIECES[t - 1]
        for v, tag in ((a, "start"), (b, "candidate")):
            mm = sum(v[INDEX[(f"mobility_{name}_mg", i)]] for i in range(width))
            me = sum(v[INDEX[(f"mobility_{name}_eg", i)]] for i in range(width))
            pm = sum(v[INDEX[("psqt_mg", t * 64 + s)]] for s in range(64))
            pe = sum(v[INDEX[("psqt_eg", t * 64 + s)]] for s in range(64))
            print(f"   {name:6s} {tag:9s} held: level mg {mm - pm}, level eg {me - pe}, gauge squares {pm + pe}; "
                  f"so mobility mg + eg {mm + me}")
    return 0


def main(argv):
    if len(argv) == 3 and argv[0] == "values":
        return values(argv[1:])
    if len(argv) != 3 or argv[0] != "check":
        print(__doc__)
        return 2
    _head, vector = read_vector(argv[2])
    header = header_values(argv[1])
    bad = [label(i) for i, (a, b) in enumerate(zip(header, vector)) if a != b]
    if bad:
        print(f"refused: {len(bad)} columns differ, the first {bad[:5]}")
        return 1
    print(f"columns: {argv[1]} and {argv[2]} agree on all {PARAMS} columns in the layout's order")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
