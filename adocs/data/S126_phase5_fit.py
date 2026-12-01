#!/usr/bin/env python3
"""S126's phase 5, item 4: what the disputed results do to a fit's readings. A
reading of two fixed vectors on recorded rows, never a fit and never a label
written anywhere: every label below exists only inside this program's memory.
Standard library, plus adocs/data/S126_phase3.py (its sigmoid, phase buckets
and per-game files) and adocs/data/S126_refit.py's gain_of (the jackknife by
game, reused, never a second one).

    S126_phase5_fit.py --set NAME=ROWS:CLASSES:GAMES_OUT [--set ...]
                       [--fresh NAME,NAME] [--blend-k 1.2240] [--out DIR]

ROWS is an S126_phase3_rows --rows file (`game ply phase result score_a
score_b`: a HEAD's constants, b the candidate, each the engine's exact integer
score at margin 325, White relative), CLASSES the S126_phase5.py rows file of
the same data file (`game result search men tb sig clock`, line for line; each
line's result is held to the rows file's), GAMES_OUT the S126_phase5.py games
file of the games the rows come from (its h_hold and h_hold_ply).

THE LABELS, fixed before any was read; H is rule H under its reading policy
`hold` (S126_phase5.py's header):
  a    the game's result, as recorded;
  b    the games H scores differently left out, every row of them;
  c    every row of a game labelled with H's result (the recorded result where
       H has no event);
  c2   c, and every row at or after the ply where H's event ends the game left
       out, in every game H ends early, whatever its result: the population a
       datagen adjudicating as the harness does would have written (L4's);
  d    rows with five men or fewer left out;
  tb   DIAGNOSTIC, NOT A CANDIDATE LABEL: rows the tables read W, L, D or S at
       their own clock labelled 1, 0, 0.5, 0.5, every other row its result.
       Printed apart so that the options can be compared; nothing proposes it.

THE READINGS, per set and label: rows kept and relabelled; K of each vector on
the set, one K and one K a phase bucket (phases 0-3, 4-7, ..., 20-23, 24, as
S126_phase3.py's), each the ternary search tools/tuner's fit_k does, over the
mean squared error accumulated per integer score; the candidate's gain over
HEAD, d = (sse_a - sse_b) / rows by game, jackknifed by game (gain_of), with
each vector at its own single K and with each at its own K per bucket (the
calibration-free gain); --fresh pools the named sets' games side by side, each
set at its own K. Then, on label a at each vector's own single K, the share of
the summed (e_a^2 - e_b^2) by row class: the tables' verdict against the game's
result on rows of five men or fewer, and H's verdict on the row's game.

THE BLEND (L5), per set: tools/tuner_target.hpp's target lambda *
sigma(K * search) + (1 - lambda) * result, with K the held 1.2240 and `search`
the row's datagen score, at lambda 0, 0.25, 0.5, 0.75 and 1; its mean on the
rows of games H scores differently, on the table rows called W or L in drawn
games, and on every other row, against H's result (resp. the tables' verdict,
measured not used) and against the recorded result; and K per bucket of HEAD's
scores fitted against the blended target at lambda 0.5 (a calibration reading,
deciding nothing: DEC-064 fits K against the result alone).
"""
import argparse
import collections
import math
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from S126_phase3 import bucket, sigmoid, write_games  # noqa: E402
from S126_refit import gain_of  # noqa: E402

VARIANTS = ("a", "b", "c", "c2", "d", "tb")
NB = 7
LAMBDAS = (0.0, 0.25, 0.5, 0.75, 1.0)
TB_LABEL = {"W": 1.0, "L": 0.0, "D": 0.5, "S": 0.5}


def load_h(path):
    """{game: (result, H's result or None, H's ply)} from an S126_phase5.py games file."""
    out = {}
    with open(path, encoding="ascii") as f:
        header = f.readline()[2:].split()
        ih, ip, ir = header.index("h_hold"), header.index("h_hold_ply"), header.index("result")
        for line in f:
            v = line.rstrip("\n").split("\t")
            out[int(v[0])] = (float(v[ir]), None if v[ih] == "-" else float(v[ih]), int(v[ip]))
    return out


def stream(rows_path, classes_path):
    with open(rows_path, encoding="ascii") as fr, open(classes_path, encoding="ascii") as fc:
        n = 0
        for lr in fr:
            lc = fc.readline()
            if not lc:
                raise SystemExit(f"{classes_path} ends before {rows_path}")
            n += 1
            g, ply, phase, result, sa, sb = lr.split()
            gid, res2, search, men, tb, _sig, _clock = lc.rstrip("\n").split("\t")
            if float(res2) != float(result):
                raise SystemExit(f"{classes_path} line {n}: result {res2} against the rows' {result}")
            yield int(g), int(ply), int(phase), float(result), int(sa), int(sb), int(gid), int(search), int(men), tb
        if fc.readline():
            raise SystemExit(f"{classes_path} runs past {rows_path}")


def labels_of(row, h):
    _g, ply, _phase, result, _sa, _sb, gid, _search, men, tb = row
    rec, hres, hply = h[gid]
    if rec != result:
        raise SystemExit(f"game {gid}: the games file's result {rec} against the row's {result}")
    hr = result if hres is None else hres
    return {
        "a": result,
        "b": None if hr != result else result,
        "c": hr,
        "c2": None if (hres is not None and ply >= hply) else hr,
        "d": None if men <= 5 else result,
        "tb": TB_LABEL.get(tb, result),
    }


def mse_of(hist, k):
    """hist: {score: [n, sum y, sum y^2]}; the mean squared error at k."""
    s = 0.0
    n = 0
    for score, (c, sy, syy) in hist.items():
        p = sigmoid(score, k)
        s += syy - 2.0 * sy * p + c * p * p
        n += c
    return s / n if n else 0.0


def fit_k(hist, lo=0.2, hi=3.0):
    """tools/tuner's fit_k: a ternary search on the mean squared error, here per score."""
    if not hist:
        return float("nan")
    for _ in range(60):
        m1 = lo + (hi - lo) / 3
        m2 = hi - (hi - lo) / 3
        if mse_of(hist, m1) < mse_of(hist, m2):
            hi = m2
        else:
            lo = m1
    return (lo + hi) / 2


def add(hist, score, y):
    t = hist.get(score)
    if t is None:
        hist[score] = [1, y, y * y]
    else:
        t[0] += 1
        t[1] += y
        t[2] += y * y


class Sig:
    """sigmoid(score, k) by lookup: scores are integers."""

    def __init__(self):
        self.tables = {}

    def __call__(self, score, k):
        t = self.tables.get(k)
        if t is None:
            t = self.tables[k] = {}
        v = t.get(score)
        if v is None:
            v = t[score] = sigmoid(score, k)
        return v


def read_set(name, rows_path, classes_path, games_path, blend_k, tmp):
    h = load_h(games_path)
    # pass 1: histograms for K, the relabelled counts, the blend
    hist = {(v, x, b): {} for v in VARIANTS for x in (0, 1) for b in range(NB + 1)}
    kept = collections.Counter()
    relabelled = collections.Counter()
    blend = collections.defaultdict(lambda: [0, [0.0] * len(LAMBDAS), [0.0] * len(LAMBDAS), [0.0] * len(LAMBDAS)])
    blend_hist = {b: {} for b in range(NB + 1)}
    sig = Sig()
    for row in stream(rows_path, classes_path):
        _g, _ply, phase, result, sa, sb, gid, search, men, tb = row
        b = bucket(phase)
        lab = labels_of(row, h)
        for v, y in lab.items():
            if y is None:
                continue
            kept[v] += 1
            if y != result:
                relabelled[v] += 1
            for x, s in ((0, sa), (1, sb)):
                add(hist[(v, x, b)], s, y)
                add(hist[(v, x, NB)], s, y)
        rec, hres, _hply = h[gid]
        hr = result if hres is None else hres
        if hr != result:
            cls = "rows of games H scores differently"
            ref = hr
        elif tb in ("W", "L") and result == 0.5:
            cls = "table W/L rows of drawn games H leaves drawn"
            ref = TB_LABEL[tb]
        else:
            cls = "every other row"
            ref = result
        t = blend[cls]
        t[0] += 1
        ps = sig(search, blend_k)
        for i, lam in enumerate(LAMBDAS):
            y = lam * ps + (1.0 - lam) * result
            t[1][i] += y
            t[2][i] += abs(y - ref)
            t[3][i] += abs(y - result)
        y5 = 0.5 * ps + 0.5 * result
        add(blend_hist[b], sa, y5)
        add(blend_hist[NB], sa, y5)
    ks = {key: fit_k(hh) for key, hh in hist.items()}
    kblend = [fit_k(blend_hist[b]) for b in range(NB + 1)]
    # pass 2: per-game sse at each vector's own single K and own K per bucket
    games = {}
    contrib = collections.Counter()
    contrib_rows = collections.Counter()
    nv = len(VARIANTS)
    for row in stream(rows_path, classes_path):
        g, _ply, phase, result, sa, sb, gid, _search, men, tb = row
        b = bucket(phase)
        lab = labels_of(row, h)
        acc = games.get(g)
        if acc is None:
            acc = games[g] = [0] * nv + [0.0] * (4 * nv)
        for i, v in enumerate(VARIANTS):
            y = lab[v]
            if y is None:
                continue
            acc[i] += 1
            ea1 = y - sig(sa, ks[(v, 0, NB)])
            eb1 = y - sig(sb, ks[(v, 1, NB)])
            ea2 = y - sig(sa, ks[(v, 0, b)])
            eb2 = y - sig(sb, ks[(v, 1, b)])
            base = nv + 4 * i
            acc[base] += ea1 * ea1
            acc[base + 1] += eb1 * eb1
            acc[base + 2] += ea2 * ea2
            acc[base + 3] += eb2 * eb2
            if v == "a":
                diff = ea1 * ea1 - eb1 * eb1
                rec, hres, _hply = h[gid]
                hr = result if hres is None else hres
                if men <= 5:
                    if tb in ("W", "L"):
                        match = (tb == "W" and result == 1.0) or (tb == "L" and result == 0.0)
                        key = ("<=5 men, tables W/L, game drawn" if result == 0.5 else
                               "<=5 men, tables W/L, result matches" if match else "<=5 men, tables W/L, result opposite")
                    elif tb in ("S", "E"):
                        key = "<=5 men, tables S/E, game drawn" if result == 0.5 else "<=5 men, tables S/E, game decisive"
                    elif tb == "D":
                        key = "<=5 men, tables D, game drawn" if result == 0.5 else "<=5 men, tables D, game decisive"
                    else:
                        key = "<=5 men, no table reading"
                else:
                    key = ">5 men"
                contrib[key] += diff
                contrib_rows[key] += 1
                hkey = ("H: drawn game scored decisive" if result == 0.5 and hr != 0.5 else
                        "H: decisive game scored drawn" if result != 0.5 and hr == 0.5 else
                        "H: decisive game reversed" if hr != result else "H: as recorded")
                contrib[hkey] += diff
                contrib_rows[hkey] += 1
                contrib["all"] += diff
                contrib_rows["all"] += 1
    # the per-game files and the gains
    out = {}
    print(f"\n== {name}: {rows_path}")
    print(f"   rows {kept['a']}; per label: kept, relabelled; K of HEAD (a) and the candidate (b), one K, then per "
          f"bucket 0-3 .. 24")
    for i, v in enumerate(VARIANTS):
        tag = v + (" (DIAGNOSTIC, NOT A CANDIDATE LABEL)" if v == "tb" else "")
        ka = [ks[(v, 0, b)] for b in range(NB)]
        kb = [ks[(v, 1, b)] for b in range(NB)]
        print(f"   {tag}: kept {kept[v]}, relabelled {relabelled[v]}; K a {ks[(v, 0, NB)]:.4f} b {ks[(v, 1, NB)]:.4f}")
        print("      K a per bucket " + " ".join(f"{k:.3f}" for k in ka))
        print("      K b per bucket " + " ".join(f"{k:.3f}" for k in kb))
        files = []
        for mode, label in ((0, "own_single_K"), (2, "own_K_per_bucket")):
            tallies = {}
            for g, acc in games.items():
                if acc[i] == 0:
                    continue
                base = nv + 4 * i + mode
                tallies[g] = [acc[i], acc[base], acc[base + 1]]
            pa = os.path.join(tmp, f"{name}_{v}_{label}_a")
            pb = os.path.join(tmp, f"{name}_{v}_{label}_b")
            write_games(tallies, pa, pb)
            d, se, ng, nr = gain_of(pa, pb)
            print(f"      gain {name} {v} {label:16s} {d:+.8f} +/- {se:.8f} ({d / se if se else 0:+.1f} errors), "
                  f"{ng} games, {nr} rows")
            files.append((pa, pb))
        out[v] = files
    total = contrib["all"]
    print(f"   label a at each vector's own single K: share of the summed e_a^2 - e_b^2 ({total:+.2f}) by row class")
    for key in sorted(contrib, key=lambda k: (k[0], -contrib[k])):
        if key == "all":
            continue
        print(f"      {key:42s} rows {contrib_rows[key]:8d} ({100.0 * contrib_rows[key] / contrib_rows['all']:6.2f} %), "
              f"gain share {100.0 * contrib[key] / total:+8.2f} %")
    print(f"   the blend at K {blend_k}: target lambda*sigma(K*search) + (1-lambda)*result, mean over the rows; "
          f"|target - reference| and |target - result| (reference: H's result on H's rows, the tables' on the "
          f"table rows, the result elsewhere)")
    for cls in sorted(blend):
        n, sy, sref, sres = blend[cls]
        print(f"      {cls} ({n} rows)")
        for i, lam in enumerate(LAMBDAS):
            print(f"         lambda {lam:.2f}: mean target {sy[i] / n:.4f}, |target - reference| {sref[i] / n:.4f}, "
                  f"|target - result| {sres[i] / n:.4f}")
    print("   K of HEAD per bucket against the lambda 0.5 target (deciding nothing): "
          + " ".join(f"{k:.3f}" for k in kblend[:NB]) + f"; one K {kblend[NB]:.4f}")
    return out


def pool_files(paths, out_a, out_b):
    """Games side by side, renumbered."""
    with open(out_a, "w") as fa, open(out_b, "w") as fb:
        fa.write("# index game rows sse (pooled)\n")
        fb.write("# index game rows sse (pooled)\n")
        index = 0
        for set_no, (pa, pb) in enumerate(paths):
            la = [x for x in open(pa) if not x.startswith("#")]
            lb = [x for x in open(pb) if not x.startswith("#")]
            for xa, xb in zip(la, lb):
                _i, g, n, s = xa.split()
                _j, g2, n2, s2 = xb.split()
                fa.write(f"{index} {set_no * 10000000 + int(g)} {n} {s}\n")
                fb.write(f"{index} {set_no * 10000000 + int(g2)} {n2} {s2}\n")
                index += 1


def main(argv):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--set", action="append", required=True)
    p.add_argument("--fresh")
    p.add_argument("--blend-k", type=float, default=1.2240)
    p.add_argument("--out")
    args = p.parse_args(argv)
    tmp = args.out or tempfile.mkdtemp(prefix="s126_phase5_fit_")
    os.makedirs(tmp, exist_ok=True)
    results = {}
    for item in args.set:
        name, rest = item.split("=", 1)
        rows_path, classes_path, games_path = rest.split(":")
        results[name] = read_set(name, rows_path, classes_path, games_path, args.blend_k, tmp)
    if args.fresh:
        names = args.fresh.split(",")
        print(f"\n== fresh: {' + '.join(names)} pooled by game, each set at its own K")
        for v in VARIANTS:
            for mode, label in ((0, "own_single_K"), (1, "own_K_per_bucket")):
                pa = os.path.join(tmp, f"fresh_{v}_{label}_a")
                pb = os.path.join(tmp, f"fresh_{v}_{label}_b")
                pool_files([results[n][v][mode] for n in names], pa, pb)
                d, se, ng, nr = gain_of(pa, pb)
                tag = " (DIAGNOSTIC, NOT A CANDIDATE LABEL)" if v == "tb" else ""
                print(f"   gain fresh {v:2s} {label:16s} {d:+.8f} +/- {se:.8f} ({d / se if se else 0:+.1f} errors), "
                      f"{ng} games, {nr} rows{tag}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
