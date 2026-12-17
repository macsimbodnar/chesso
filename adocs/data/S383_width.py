#!/usr/bin/env python3
"""S383: how wide evaluate() can be on a board load_FEN accepts, by three compile-time forms.

    python3 -B adocs/data/S383_width.py [--tree TREE] [--ref REF]...

Reads the tree's own constants (its HEAD, or each REF's `git show`) with
adocs/data/S126_refit.py's reader and prints, per half and at LAZY_EVAL_MARGIN's shipped
default and its range's top (src/search_params.hpp, `LazyEvalMargin`), the largest |evaluate()|
each form can prove, its room under INT16_MAX (tt_entry_t::eval's int16) and under MATE_MIN
(48000, src/search.cpp), and the uniform factor every weight could grow by before the form
fails INT16_MAX. Every form is a sum of weights times counts, homogeneous of degree one, so that
factor is (INT16_MAX - margin) / bound.

Why a half bounds the score: with f the endgame factor in [0, F] and p the phase in [0, 24],
material plus stage one's positional integer is (p / 24) (M + mg) + ((24 - p) / 24) (f / F) (M + eg)
before truncation (src/evaluation.cpp scaled_taper, taper), so its magnitude is at most the larger
of |M + mg| and |M + eg|; truncation toward zero keeps an integer bound. Tempo adds at most
max(|tempo_mg|, |tempo_eg|) and stage two at most the margin.

The forms, each a bound on max |M + half| over accepted boards (a side's men: one king and at
most fifteen others, load_FEN's 6a and 6b, pawns among them, up to fifteen):

  present  the asserts as they stand: 15 x the dearest piece, plus stage_one_with_mopup (its
           larger half is the assert's number).
  joint    a man's value and its own table cell together, the brief's example: psqt_reach()
           over value + cell, square by square, beside stage one's other terms as they stand.
  per-man  each man's whole share at once: a pawn's value, cell, every pawn array's highest
           cell (x 7 for a king's distance) and every positive structure flat; a piece's value,
           cell and every positive placement weight; fifteen of the best man for White less
           fifteen of the worst for Black, the kings' spread, and mop-up beside the pawnless
           case. GRANTED, NOT CHECKED: that every pawn array and flat adds at most once per pawn
           and every placement feature at most once per piece. Each such claim would have to be
           read from the code and asserted; one that fails only raises the bound. The two bad
           bishop counts (a product, 7 x 8) and S102's space area are not per man at all, and
           read 0 here only because their weights are 0. So this is the least a per-man proof
           could show, not a proof.
  per-sq   the per-man form with each man on a square of his own, as psqt_reach() reads the
           tables: the fifteen best squares' shares for White, the fifteen worst for Black, and
           mop-up beside the pawnless case. The same attributions granted.

Standard library, plus adocs/data/S126_refit.py (and through it S135_screen.py, S122_screen.py).
"""
import argparse
import os
import subprocess
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import S126_refit as R  # noqa: E402  (adocs/data/, by path)
from S135_screen import weights_of  # noqa: E402

INT16_MAX = 32767
MATE_MIN = 48000
PAWN_SQUARES = range(8, 56)  # ranks 7 to 2: load_FEN refuses a pawn on rank 1 or 8


def weights_at(tree, ref):
    """The weights the bounds read, at TREE's HEAD (REF None) or at REF."""
    if ref is None:
        return R.weights_over("HEAD", R.source_of(tree))
    source = {}
    for path in ("src/eval_tables.hpp", "src/evaluation.cpp", "src/evaluation.hpp"):
        source[path] = subprocess.run(["git", "-C", tree, "show", f"{ref}:{path}"],
                                      check=True, capture_output=True, text=True).stdout
    weights = {}
    for path in ("src/eval_tables.hpp", "src/evaluation.cpp"):
        weights.update(weights_of(source[path]))
    for name in R.REACHES:
        weights[name] = R.reach_values(source["src/evaluation.cpp"], name)
    return weights


def margin_row(tree, ref):
    """LazyEvalMargin's (default, top) from src/search_params.hpp's X row."""
    path = "src/search_params.hpp"
    if ref is None:
        text = open(os.path.join(tree, path)).read()
    else:
        text = subprocess.run(["git", "-C", tree, "show", f"{ref}:{path}"],
                              check=True, capture_output=True, text=True).stdout
    for line in text.splitlines():
        if '"LazyEvalMargin"' in line:
            fields = [f.strip() for f in line.split("(", 1)[1].split(")")[0].split(",")]
            return int(fields[2]), int(fields[4])
    raise SystemExit("no LazyEvalMargin row in " + path)


def values(w):
    return [w[p][0] for p in R.PIECES]


def present(w, h):
    """15 x the dearest piece and stage_one_with_mopup's terms in this half."""
    beside = R.total(R.pieces_terms(w, h) + R.mopup_terms(w, h))
    return 15 * max(values(w)) + max(R.total(R.stage_one_terms(w, h)), beside)


def joint(w, h):
    v = values(w)
    t = w[f"psqt_{h}"]
    high = [max(max(v[k] + t[k * 64 + sq] for k in range(5)), 0) for sq in range(64)]
    low = [max(-min(v[k] + t[k * 64 + sq] for k in range(5)), 0) for sq in range(64)]
    men = R.spread(t[320:]) + sum(sorted(high)[-15:]) + sum(sorted(low)[-15:])
    rest = R.total(R.stage_one_terms(w, h)) - R.total(R.psqt_terms(t, h))
    beside = R.total(R.pieces_terms(w, h) + R.mopup_terms(w, h)) - R.total(R.psqt_terms(t, h))
    return men + max(rest, beside)


def per_man(w, h):
    v = values(w)
    t = w[f"psqt_{h}"]
    pawn_hi = max(v[0] + t[sq] for sq in PAWN_SQUARES)
    pawn_lo = min(v[0] + t[sq] for sq in PAWN_SQUARES)
    for name in ("passed_pawn",) + R.PASSER_FAMILY + R.STRUCTURE_FAMILY:
        mult = R.DISTANCE if name in R.PASSER_KINGS else 1
        cells = w[f"{name}_{h}"]
        pawn_hi += mult * max(max(cells), 0)
        pawn_lo += mult * min(min(cells), 0)
    for x in w[f"pawn_structure_{h}"]:
        pawn_hi += max(x, 0)
        pawn_lo += min(x, 0)
    placement = w[f"piece_placement_{h}"] + w[f"outpost_{h}"]
    piece_hi = max(v[k] + t[k * 64 + sq] for k in range(1, 5) for sq in range(64))
    piece_lo = min(v[k] + t[k * 64 + sq] for k in range(1, 5) for sq in range(64))
    piece_hi += sum(max(x, 0) for x in placement)
    piece_lo += sum(min(x, 0) for x in placement)
    space = sum(r * abs(x) for r, x in zip(w["space_reach"], w[f"space_{h}"]))
    king = R.spread(t[320:])
    with_pawns = king + 15 * max(pawn_hi, piece_hi, 0) + 15 * max(-min(pawn_lo, piece_lo), 0) + space
    pawnless = (king + 15 * max(piece_hi, 0) + 15 * max(-piece_lo, 0) + space +
                R.total(R.mopup_terms(w, h)))
    return max(with_pawns, pawnless), (pawn_hi, pawn_lo, piece_hi, piece_lo)


def per_square(w, h):
    """per_man(), each man on a square of his own: the fifteen best squares' shares for White and the
    fifteen worst for Black, a man's share being the best (worst) of the types that may stand there."""
    v = values(w)
    t = w[f"psqt_{h}"]
    pawn_hi = pawn_lo = 0
    for name in ("passed_pawn",) + R.PASSER_FAMILY + R.STRUCTURE_FAMILY:
        mult = R.DISTANCE if name in R.PASSER_KINGS else 1
        cells = w[f"{name}_{h}"]
        pawn_hi += mult * max(max(cells), 0)
        pawn_lo += mult * min(min(cells), 0)
    for x in w[f"pawn_structure_{h}"]:
        pawn_hi += max(x, 0)
        pawn_lo += min(x, 0)
    placement = w[f"piece_placement_{h}"] + w[f"outpost_{h}"]
    place_hi = sum(max(x, 0) for x in placement)
    place_lo = sum(min(x, 0) for x in placement)
    space = sum(r * abs(x) for r, x in zip(w["space_reach"], w[f"space_{h}"]))
    king = R.spread(t[320:])
    out = []
    for pawns in (True, False):
        high, low = [], []
        for sq in range(64):
            best = max(v[k] + t[k * 64 + sq] + place_hi for k in range(1, 5))
            worst = min(v[k] + t[k * 64 + sq] + place_lo for k in range(1, 5))
            if pawns and sq in PAWN_SQUARES:
                best = max(best, v[0] + t[sq] + pawn_hi)
                worst = min(worst, v[0] + t[sq] + pawn_lo)
            high.append(max(best, 0))
            low.append(max(-worst, 0))
        bound = king + sum(sorted(high)[-15:]) + sum(sorted(low)[-15:]) + space
        out.append(bound if pawns else bound + R.total(R.mopup_terms(w, h)))
    return max(out)


def report(tree, ref):
    w = weights_at(tree, ref)
    default, top = margin_row(tree, ref)
    tempo = max(abs(w["tempo_mg"][0]), abs(w["tempo_eg"][0]))
    sha = subprocess.run(["git", "-C", tree, "rev-parse", "--short=8", ref or "HEAD"],
                         check=True, capture_output=True, text=True).stdout.strip()
    print(f"== {ref or 'HEAD'} ({sha}): QUEEN {w['QUEEN'][0]}, LazyEvalMargin default {default}, "
          f"top {top}, tempo {tempo}")
    print(f"   stage_one_with_mopup {R.with_mopup_of(w)[0]}")
    for name, form in (("present", present), ("joint", joint), ("per-man", per_man),
                       ("per-sq", per_square)):
        halves = {}
        for h in R.HALVES:
            out = form(w, h)
            halves[h] = out[0] if isinstance(out, tuple) else out
            if isinstance(out, tuple):
                ph, pl, qh, ql = out[1]
                print(f"   {name:8} {h}: a pawn's share {pl} to {ph}, a piece's {ql} to {qh}")
        bound = max(halves.values()) + tempo
        print(f"   {name:8} mg {halves['mg']}, eg {halves['eg']}; |M + half| + tempo {bound}")
        for margin in (default, top):
            total = bound + margin
            growth = (INT16_MAX - margin - tempo) / (bound - tempo)
            print(f"   {name:8}   at margin {margin:4}: {total:6}, room {INT16_MAX - total:6} under "
                  f"INT16_MAX, {MATE_MIN - total:6} under MATE_MIN; growth to INT16_MAX x{growth:.3f}")


def main(argv):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--tree", default=os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "..")))
    p.add_argument("--ref", action="append", default=[])
    args = p.parse_args(argv)
    report(args.tree, None)
    for ref in args.ref:
        print()
        report(args.tree, ref)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
