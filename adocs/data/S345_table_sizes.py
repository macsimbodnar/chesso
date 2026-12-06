#!/usr/bin/env python3
"""S345: the arithmetic behind the sizes an own three-to-five-man generator would
handle. Counts, not measurements. Standard library only.

    python3 adocs/data/S345_table_sizes.py

A king pair is legal when the kings stand on different, non-adjacent squares.
Without pawns the eight symmetries of the board apply and a pair is counted once
per orbit; with a pawn only the left-right mirror applies. Pawns take the 48
squares between the back ranks, the other men the squares the kings and pawns
leave (like men of one colour and type counted once per set).
Positions are per side to move; both sides are counted where a table is
two-sided. Illegal positions (side not to move in check) are not removed, which
is how a direct index counts them.
"""
import itertools
from math import comb

SQ = range(64)


def fr(s):
    return s % 8, s // 8


def adjacent_or_same(a, b):
    (fa, ra), (fb, rb) = fr(a), fr(b)
    return max(abs(fa - fb), abs(ra - rb)) <= 1


def sym(s, k):
    f, r = fr(s)
    for _ in range(k & 3):
        f, r = 7 - r, f
    if k & 4:
        f = 7 - f
    return r * 8 + f


def orbits(transforms):
    seen, count = set(), 0
    for a, b in itertools.product(SQ, SQ):
        if adjacent_or_same(a, b) or (a, b) in seen:
            continue
        count += 1
        for k in transforms:
            seen.add((sym(a, k), sym(b, k)))
    return count


PAWNLESS = orbits(range(8))
MIRROR = orbits([0, 4])


def table(men):
    """men: the non-king men, white's before the v, e.g. 'BNv' for KBNvK."""
    white, black = men.split("v")
    pawns = (white + black).count("P")
    n = MIRROR if pawns else PAWNLESS
    # Pawns first, on the 48 squares between the back ranks, then the pieces on
    # what the kings and pawns leave.
    pawn_squares = 48
    for side in (white, black):
        k = side.count("P")
        n *= comb(pawn_squares, k)
        pawn_squares -= k
    free = 62 - pawns
    for side in (white, black):
        for kind in sorted(set(side) - {"P"}):
            k = side.count(kind)
            n *= comb(free, k)
            free -= k
    return n


def label(men):
    white, black = men.split("v")
    return "K" + white + "vK" + black


def material_tables(n_men):
    kinds = "QRBNP"
    out = []
    for w in range(0, n_men - 1):
        b = n_men - 2 - w
        if b > w:
            continue
        for ws in itertools.combinations_with_replacement(kinds, w):
            for bs in itertools.combinations_with_replacement(kinds, b):
                a, c = "".join(ws), "".join(bs)
                if w == b and c > a:
                    continue
                if w == 0:
                    continue
                out.append(a + "v" + c)
    return out


if __name__ == "__main__":
    print(f"legal king pairs: {PAWNLESS} under eight symmetries, {MIRROR} under the mirror")
    for name in ("Rv", "Qv", "BBv", "BNv", "QvR", "RPvR"):
        n = table(name)
        print(f"{label(name)}: {n} positions a side, "
              f"{2 * n} both sides, {2 * n / 4 / 2**20:.2f} MiB at 2 bits, "
              f"{2 * n / 2**20:.1f} MiB at a byte")
    for n_men in (3, 4, 5):
        names = material_tables(n_men)
        total = sum(2 * table(x) for x in names)
        print(f"{n_men} men: {len(names)} material tables, {total} positions both sides, "
              f"{total / 4 / 2**20:.1f} MiB at 2 bits, {total / 2**20:.1f} MiB at a byte")
