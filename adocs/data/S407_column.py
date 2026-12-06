#!/usr/bin/env python3
"""S407: one column of one of test_tuner_gradient's finite-difference cases --
the probe's S407_CASE, the endgame factor case by default -- read in two builds
and against exact arithmetic.

    python3 adocs/data/S407_column.py <column dump A> <column dump B>

Each dump is the stdout of `S407_PARAM=<p> S407_probe -tc='S407 column'`
(adocs/data/S407_probe.cpp) from one build; adocs/data/S407_mechanism.sh makes
them. A is read as the Release build and B as the Debug build, but nothing here
depends on which is which.

What it prints, for the column:
  1. the two builds side by side: the analytic gradient, each side's mean
     error, the central difference and the case's relative error, and how far
     apart the two builds are, in units in the last place (ulps) of the mean
     error;
  2. which of the row quantities the two builds compute differently (the
     scores at the case's weights and on each side of the step, each side's
     residual, the gradient's outer factor), row by row;
  3. how each build's mean error is summed: error_range()'s `sum += diff *
     diff` replayed both ways from the build's own residuals -- the product
     rounded and then the sum (two roundings), and the product kept exact into
     the sum (one rounding, a fused multiply-add) -- and which replay is the
     build's number bit for bit;
  4. the exact reference: every row's score as the exact rational it is (the
     score at the case's integer weights sits on a 1/49152 grid, its slope in
     the column on a 1/3072 grid, both checked; the slope is the central
     difference of the row's score at 2^-6, held against the one at 2^-7), each side's mean error, the
     central difference and the derivative at 50 significant digits; and each
     build's distance from it, split into what the scores' rounding, the
     residuals' rounding and the sum's rounding each contribute.

Python's float is IEEE binary64 rounded to nearest, and int / int division is
correctly rounded, so the replays in 3 are the double operations exactly.
"""
import sys
from decimal import Decimal, getcontext
from fractions import Fraction
import math

getcontext().prec = 60
LN10_OVER_400 = 2.302585092994046 / 400.0  # tools/tuner_target.hpp, the double


def hexf(text):
    return float.fromhex(text)


def read_dump(path):
    out = {"rows": [], "sweep": []}
    for line in open(path):
        f = line.rstrip("\n").split("\t")
        if f[0] == "COL":
            out["param"] = int(f[1])
            out["name"] = f[2]
            out["analytic"] = hexf(f[4].split()[1])
            out["case"] = f[5].split()[1]
        elif f[0] == "COL-AT":
            out["saved"] = hexf(f[1].split()[1])
            out["p_up"] = hexf(f[2].split()[1])
            out["p_down"] = hexf(f[3].split()[1])
            out["step"] = hexf(f[4].split()[1])
        elif f[0] == "SWEEP":
            out["sweep"].append(f[1:])
        elif f[0] == "ROW":
            out["rows"].append({
                "row": int(f[1]), "phase": int(f[2]), "target": hexf(f[3]),
                "mid": hexf(f[4]), "up": hexf(f[5]), "down": hexf(f[6]),
                "slope1": hexf(f[7]), "slope_half": hexf(f[8]),  # at 2^-6 and 2^-7
                "diff_up": hexf(f[9]), "diff_down": hexf(f[10]),
                "outer": hexf(f[11])})
        elif f[0] == "COL-TAIL":
            out["e_up"] = hexf(f[2].split()[1])
            out["e_down"] = hexf(f[3].split()[1])
            out["numeric"] = hexf(f[4].split()[1])
    return out


def ulp(x):
    return math.ulp(x)


def rel(a, b):
    scale = max(abs(a), abs(b))
    return abs(a - b) / scale if scale > 1e-12 else abs(a - b)


def replay_plain(diffs):
    s = 0.0
    for d in diffs:
        s = s + d * d
    return s


def replay_fused(diffs):
    s = 0.0
    for d in diffs:
        s = float(Fraction(s) + Fraction(d) * Fraction(d))
    return s


def dsig(score):
    # The exact sigmoid of an exact score at 60 digits: 1 / (1 + exp(-x)),
    # x = k * score * ln10 / 400 with k = 1 and the double constant the tuner
    # uses (the reference is the tuner's function, not a better one).
    x = Decimal(score.numerator) / Decimal(score.denominator) * Decimal(LN10_OVER_400)
    return Decimal(1) / (Decimal(1) + (-x).exp())


def snap(value, grid, what, worst):
    scaled = value * grid
    nearest = round(scaled)
    worst[what] = max(worst.get(what, 0.0), abs(scaled - nearest))
    return Fraction(nearest, grid)


def main():
    a = read_dump(sys.argv[1])
    b = read_dump(sys.argv[2])
    n = len(a["rows"])
    assert n == len(b["rows"]) and a["param"] == b["param"]
    # The case's h (tests/test_tuner_gradient.cpp, as the probe's make_setting()
    # restates it); the step is h over B1's scale.
    h = {"factor": 0.01, "gradient": 0.01, "clamp": 0.005}[a["case"]]
    print(f"column {a['param']} {a['name']}, case {a['case']}, {n} rows; step {a['step']!r} "
          f"(h {h}, scale {Fraction(h) / Fraction(a['step']) if a['step'] else 0:.6g}); "
          f"the weight {a['saved']!r}, at {a['p_up']!r} and {a['p_down']!r}")
    assert a["step"] == b["step"] and a["saved"] == b["saved"]

    print("\n1. the two builds")
    for tag, d in (("A", a), ("B", b)):
        err = rel(d["numeric"], d["analytic"])
        print(f"   {tag}: analytic {d['analytic']:.17g}  up {d['e_up'].hex()}  "
              f"down {d['e_down'].hex()}  numeric {d['numeric']:.17g}  error {err:.6g}")
    u = ulp(a["e_down"])
    print(f"   ulp of the mean error {u:.6g}; one ulp in either side moves the "
          f"difference by {u / (2 * a['step']):.6g}, which is "
          f"{u / (2 * a['step']) / abs(a['analytic']):.6g} of |analytic|")
    print(f"   B - A: analytic {(b['analytic'] - a['analytic']) / ulp(a['analytic']):+.0f} ulps, "
          f"up {(b['e_up'] - a['e_up']) / u:+.0f} ulps, down {(b['e_down'] - a['e_down']) / u:+.0f} ulps")

    print("\n2. row quantities that differ between the builds")
    for key in ("mid", "up", "down", "diff_up", "diff_down", "outer", "slope1",
                "slope_half"):
        differ = [r for r, s in zip(a["rows"], b["rows"]) if r[key] != s[key]]
        most = max((abs(r[key] - s[key]) / ulp(r[key]) if r[key] else 0.0
                    for r, s in zip(a["rows"], b["rows"]) if r[key] != s[key]),
                   default=0.0)
        print(f"   {key:10s} {len(differ):5d} of {n} rows differ, by at most {most:.0f} ulps")

    print("\n3. the sums, replayed from each build's own residuals")
    for tag, d in (("A", a), ("B", b)):
        for side, key in (("up", "diff_up"), ("down", "diff_down")):
            diffs = [r[key] for r in d["rows"]]
            plain = replay_plain(diffs) / n
            fused = replay_fused(diffs) / n
            got = d["e_" + side]
            print(f"   {tag} {side:4s}: build {got.hex()}  two roundings {plain.hex()} "
                  f"({'equal' if plain == got else 'differs'})  fused {fused.hex()} "
                  f"({'equal' if fused == got else 'differs'})")

    print("\n4. the exact reference")
    worst = {}
    exact_rows = []
    for r in a["rows"]:
        mid = snap(r["mid"], 49152, "score x 49152", worst)
        slope = snap(r["slope1"], 3072, "slope (at 2^-6) x 3072", worst)
        snap(r["slope_half"], 3072, "slope (at 2^-7) x 3072", worst)
        exact_rows.append((r, mid, slope))
    for what, dist in worst.items():
        print(f"   grid check: largest distance of {what} from an integer {dist:.3g}")
    # Compared on the grid, so the two differences' last-place rounding does
    # not count as a disagreement.
    slope_disagree = sum(1 for r in a["rows"]
                         if round(r["slope1"] * 3072) != round(r["slope_half"] * 3072))
    print(f"   rows whose slopes at 2^-6 and 2^-7 disagree (a pick, a clamp or the "
          f"curve's kink within 2^-6 of the weight; the linear reference is not "
          f"exact on them): {slope_disagree}")

    saved = Fraction(a["saved"])
    du = Fraction(a["p_up"]) - saved
    dd = Fraction(a["p_down"]) - saved
    step = Fraction(a["step"])
    sum_up = Decimal(0)
    sum_down = Decimal(0)
    grad = Decimal(0)
    for r, mid, slope in exact_rows:
        t = Decimal(r["target"])
        su = dsig(mid + du * slope)
        sd = dsig(mid + dd * slope)
        sm = dsig(mid)
        sum_up += (t - su) ** 2
        sum_down += (t - sd) ** 2
        outer = Decimal(-2) * (t - sm) * sm * (1 - sm) * Decimal(LN10_OVER_400)
        grad += outer * Decimal(slope.numerator) / Decimal(slope.denominator)
    e_up = sum_up / n
    e_down = sum_down / n
    two_step = Decimal(2) * Decimal(step.numerator) / Decimal(step.denominator)
    fd = (e_up - e_down) / two_step
    g = grad / n
    print(f"   exact mean errors: up {e_up:.25e}  down {e_down:.25e}")
    print(f"   exact central difference {fd:.20e}")
    print(f"   exact derivative         {g:.20e}")
    print(f"   truncation, difference against derivative: {abs((fd - g) / g):.6g} relative")
    for tag, d in (("A", a), ("B", b)):
        an = Decimal(d["analytic"])
        nu = Decimal(d["numeric"])
        print(f"   {tag}: analytic against the exact derivative {abs((an - g) / g):.6g} relative; "
              f"numeric against the exact difference {abs((nu - fd) / fd):.6g}; "
              f"up {(Decimal(d['e_up']) - e_up) / Decimal(u):+.3f} ulps, "
              f"down {(Decimal(d['e_down']) - e_down) / Decimal(u):+.3f} ulps from exact")
        # Where each side's distance from exact comes from.
        for side, skey, dkey in (("up", "up", "diff_up"), ("down", "down", "diff_down")):
            by_scores = Decimal(0)
            by_diffs = Decimal(0)
            for r in d["rows"]:
                t = Decimal(r["target"])
                by_scores += (t - dsig(Fraction(r[skey]))) ** 2
                by_diffs += Decimal(r[dkey]) ** 2
            exact_side = e_up if side == "up" else e_down
            sc = (by_scores / n - exact_side) / Decimal(u)
            rs = (by_diffs / n - by_scores / n) / Decimal(u)
            sm = (Decimal(d["e_" + side]) - by_diffs / n) / Decimal(u)
            print(f"      {side:4s}: scores' rounding {sc:+.3f} ulps, residuals' rounding "
                  f"{rs:+.3f}, the sum's rounding {sm:+.3f}")
        print(f"      the case's relative error with this build's analytic and the exact "
              f"difference: {abs((fd - an) / max(abs(fd), abs(an))):.6g}")

    print("\n5. the sweep in h (each build's own lines)")
    for tag, d in (("A", a), ("B", b)):
        for s in d["sweep"]:
            print(f"   {tag} " + "  ".join(s))


if __name__ == "__main__":
    main()
