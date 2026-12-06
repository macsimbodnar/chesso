#!/usr/bin/env python3
"""S407 v3: round three's tables, from adocs/data/S407_v3.sh's raw output.

    S407_v3_tables.py <outdir>

Reads <outdir>/raw and prints, in this order:

  1. readings: each tree and configuration's ctest entry, both runs (S407_v2
     tables' section 1, its code imported; the trees are head, land, la --
     the landing with S126's option (a), its first pair -- and a3)
  2. variants: each variant's test binary, the four readings and the fused
     multiply-adds in its test unit (S407_v2 tables' section 2), then the
     factor case's column 484 as each col variant's probe reads it
  3. forms: per tree, configuration and case, from the probe's DIST4 lines,
     each form's worst relative error against the analytic gradient and its
     column, and each form's largest distance from the __float128 difference
  4. section 3 summed up per tree: each form's largest worst over the
     configurations read, the configurations past 1e-6, and every distinct
     worst with the configurations that read it
  5. the row-by-row difference's three ways against each other: what fusing
     or not fusing its product moves
  6. a planted error: each column's analytic gradient times (1 + eps), read
     as the case reads it today, as D(iii) and as the row-by-row difference
     would; per tree, case and eps, the configurations that read alike grouped
  7. the fifth case that calls check_differences(), the planted-error case:
     its two columns' clean and planted readings under each form
  8. the landing's 1132 against h (SWEEP4): each form's error, and D(iii)'s
     over h squared
  9. timing (S407_v2 tables' section 5, each label's load range, and the
     software fma's increment a row: medians differenced, and minimums)
  10. the clamp push rule, S083_tuner_preconditions clamp, with its clause (3)
     computed as today and in D's two exact forms, per tree
  11. the clamp case at +80, the push section 10's rule picks in D's forms on
     land, la and a3, read by the probe in each form

relative() is the probe's and check_differences()'s: |n - a| / max(|n|, |a|),
or |n - a| where that scale is 1e-12 or less. Everything else is read from a
file under raw/; the formulas computed here are printed beside their results.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import S407_v2_tables as v2  # noqa: E402

# la: the landing with S126's option (a), its first pair (S407_v3.sh's la phase).
TREES = ("head", "land", "la", "a3")
CONFIGS = ("gR", "gD", "gP", "cR", "cD")
CASES = ("factor", "gradient", "clamp", "group")
# DIST4's fields after the column index, in order.
FIELDS = ("analytic", "case", "wide", "quad", "d1", "d2", "d3", "rd", "rd_r", "rd_f")
FORMS = (("case", "case"), ("wide", "long double"), ("quad", "__float128"),
         ("d1", "D(i)"), ("d2", "D(ii)"), ("d3", "D(iii)"), ("rd", "row-by-row"),
         ("rd_r", "row-by-row, product rounded"), ("rd_f", "row-by-row, product fused"))
EPS = (1e-6, -1e-6, 1.5e-6, -1.5e-6, 2e-6, -2e-6, 5e-6, -5e-6, 1e-5, -1e-5)


def relative(n, a):
    scale = max(abs(n), abs(a))
    return abs(n - a) / scale if scale > 1e-12 else abs(n - a)


def parse_dist4(path):
    cols = []
    text = path.read_text()
    for line in text.splitlines():
        f = line.split("\t")
        if f[0] != "DIST4":
            continue
        c = {"p": int(f[1])}
        for name, x in zip(FIELDS, f[2:12]):
            c[name] = float.fromhex(x)
        c["res"] = float(f[12])
        cols.append(c)
    return cols, "[doctest] Status: SUCCESS!" in text


def load(raw):
    got = {}
    for t in TREES:
        for c in CONFIGS:
            for k in CASES:
                f = raw / "v" / f"{t}-{c}-base" / f"dist_{k}.txt"
                if f.exists():
                    cols, ok = parse_dist4(f)
                    if cols:
                        got[(t, c, k)] = (cols, ok)
    return got


def col484(raw):
    print()
    print("the factor case's column 484 as each col variant's probe reads it (COL-TAIL), with its up and down means:")
    for d in sorted((raw / "v").iterdir()):
        f = d / "col484.txt"
        if not f.exists():
            continue
        _, tail = v2.parse_col(f)
        if tail:
            print(f"  {d.name:<24} error {tail['error']:<12} up {tail['up']} down {tail['down']}")


def forms(got):
    v2.section("3. forms, per tree, configuration and case (base variants' probe, DIST4)")
    print("case = error_range() as the build compiles it; long double = x87 sums; __float128 = 113-bit sums;")
    print("D(i) = Neumaier per side rounded to one double mean; D(ii) = the (sum, compensation) pairs differenced")
    print("before the division, squares rounded; D(iii) = the same over exact squares (fma(d, d, -p));")
    print("row-by-row = the sum over rows of (u - d)(u + d) as written; then with the product rounded first, and")
    print("with it fused by std::fma. worst = the largest relative(form, analytic) over the case's columns;")
    print("from quad = the largest relative(form, __float128) over them.")
    for (t, c, k), (cols, ok) in got.items():
        parts = []
        for key, label in FORMS:
            w = max(cols, key=lambda x: relative(x[key], x["analytic"]))
            part = f"{label} {relative(w[key], w['analytic']):.6g} at {w['p']}"
            if key != "quad":
                q = max(cols, key=lambda x: relative(x[key], x["quad"]))
                part += f" [from quad {relative(q[key], q['quad']):.3g} at {q['p']}]"
            parts.append(part)
        print(f"{t} {c} {k} ({len(cols)} columns){'' if ok else ' FAILED'}:")
        for part in parts:
            print(f"    {part}")


def summary(got):
    v2.section("4. section 3 summed up: per tree, each form's largest worst over the configurations read")
    print("form: largest worst (configuration, case, column), margin 1e-6 / it; largest distance from __float128;")
    print("configurations past 1e-6 in any case; then each case's distinct worsts and the configurations reading them")
    for t in TREES:
        keys = [key for key in got if key[0] == t]
        if not keys:
            continue
        print(f"{t} (read in {' '.join(sorted({key[1] for key in keys}, key=CONFIGS.index))}):")
        for key_f, label in FORMS:
            best, far, red = None, None, set()
            for (tt, c, k) in keys:
                cols, _ = got[(tt, c, k)]
                w = max(cols, key=lambda x: relative(x[key_f], x["analytic"]))
                wv = relative(w[key_f], w["analytic"])
                if best is None or wv > best[0]:
                    best = (wv, c, k, w["p"])
                if wv >= 1e-6:
                    red.add(c)
                q = max(cols, key=lambda x: relative(x[key_f], x["quad"]))
                qv = relative(q[key_f], q["quad"])
                if far is None or qv > far[0]:
                    far = (qv, c, k, q["p"])
            line = (f"    {label:<28} {best[0]:.6g} ({best[1]}, {best[2]}, {best[3]}), x{1e-6 / best[0]:.3g}")
            if key_f != "quad":
                line += f"; from quad at most {far[0]:.3g} ({far[1]}, {far[2]}, {far[3]})"
            line += f"; past 1e-6 in: {' '.join(sorted(red, key=CONFIGS.index)) if red else 'none'}"
            print(line)
        for k in CASES:
            print(f"  {t} {k}, distinct worsts:")
            for key_f, label in FORMS:
                seen = {}
                for c in CONFIGS:
                    if (t, c, k) not in got:
                        continue
                    cols, _ = got[(t, c, k)]
                    w = max(cols, key=lambda x: relative(x[key_f], x["analytic"]))
                    seen.setdefault(f"{relative(w[key_f], w['analytic']):.6g} at {w['p']}", []).append(c)
                print(f"    {label:<28} " + "; ".join(f"{v} ({' '.join(cs)})" for v, cs in seen.items()))


def rowdiff_ways(got):
    v2.section("5. the row-by-row difference's three ways: largest relative distance between them, per tree and configuration")
    for t in TREES:
        for c in CONFIGS:
            m_r = m_f = m_rf = 0.0
            same = True
            for k in CASES:
                if (t, c, k) not in got:
                    same = None
                    continue
                for x in got[(t, c, k)][0]:
                    m_r = max(m_r, relative(x["rd"], x["rd_r"]))
                    m_f = max(m_f, relative(x["rd"], x["rd_f"]))
                    m_rf = max(m_rf, relative(x["rd_r"], x["rd_f"]))
            if same is None:
                continue
            print(f"{t} {c}: as written vs rounded {m_r:.3g}; as written vs fused {m_f:.3g}; rounded vs fused {m_rf:.3g}")


def plant(got):
    v2.section("6. a planted error: analytic' = analytic x (1 + eps), each column with a non-zero analytic gradient")
    print("red = relative(form, analytic') >= 1e-6. Per tree, case and eps: the red counts under today's form, D(iii)")
    print("and the row-by-row difference (as written); the columns red today and green under D(iii), and green today")
    print("and red under D(iii) (at most eight named); the columns where D(iii) and the row-by-row difference")
    print("disagree. Configurations with the same line are grouped.")
    for t in TREES:
        for k in CASES:
            per = {}
            for c in CONFIGS:
                if (t, c, k) not in got:
                    continue
                live = [x for x in got[(t, c, k)][0] if x["analytic"] != 0.0]
                for eps in EPS:
                    def red(key, x):
                        return relative(x[key], x["analytic"] * (1.0 + eps)) >= 1e-6
                    t_red = [x["p"] for x in live if red("case", x)]
                    d_red = [x["p"] for x in live if red("d3", x)]
                    r_red = [x["p"] for x in live if red("rd", x)]
                    tr_dg = sorted(set(t_red) - set(d_red))
                    tg_dr = sorted(set(d_red) - set(t_red))
                    d_vs_r = sorted(set(d_red) ^ set(r_red))
                    line = (f"red today {len(t_red)}, D(iii) {len(d_red)}, row-by-row {len(r_red)} of {len(live)}; "
                            f"today red & D(iii) green {len(tr_dg)} {tr_dg[:8]}; "
                            f"today green & D(iii) red {len(tg_dr)} {tg_dr[:8]}; D(iii) vs row-by-row {len(d_vs_r)}")
                    per.setdefault(eps, {}).setdefault(line, []).append(c)
            if not per:
                continue
            print(f"{t} {k}:")
            for eps in EPS:
                for line, cs in per[eps].items():
                    print(f"    eps {eps:+.1e} ({' '.join(cs)}): {line}")
    # The plants a check exists for: at least 1.5 times the bound. Missed = green.
    print()
    print("over every tree, configuration and case, |eps| >= 1.5e-6: plants each form reads green (missed)")
    for t in TREES:
        miss = {"case": 0, "d3": 0, "rd": 0}
        plants = 0
        named = {"case": [], "d3": [], "rd": []}
        for c in CONFIGS:
            for k in CASES:
                if (t, c, k) not in got:
                    continue
                live = [x for x in got[(t, c, k)][0] if x["analytic"] != 0.0]
                for eps in EPS:
                    if abs(eps) < 1.5e-6:
                        continue
                    for x in live:
                        plants += 1
                        for key in miss:
                            if relative(x[key], x["analytic"] * (1.0 + eps)) < 1e-6:
                                miss[key] += 1
                                if len(named[key]) < 6:
                                    named[key].append(f"{c} {k} {x['p']} {eps:+.1e}")
        print(f"  {t}: {plants} plants; missed today {miss['case']} {named['case']}; D(iii) {miss['d3']} {named['d3']}; "
              f"row-by-row {miss['rd']} {named['rd']}")


def planted_case(raw, got):
    v2.section("7. the fifth case through check_differences(): \"a planted error in the gradient reads red under the scaled step\"")
    print("It reads two of the gradient case's columns at the gradient case's setting: the first of the largest")
    print("scale (DIST's scale) and the first of the smallest |analytic| above 1e-12; REQUIRE(clean < 1e-6), then")
    print("CHECK(planted >= 1e-6) with analytic x (1 + 1e-5). Each form's clean and planted reading:")
    for t in TREES:
        for c in CONFIGS:
            if (t, c, "gradient") not in got:
                continue
            f = raw / "v" / f"{t}-{c}-base" / "dist_gradient.txt"
            scale = {}
            for line in f.read_text().splitlines():
                g = line.split("\t")
                if g[0] == "DIST":
                    scale[int(g[1])] = float(g[3])
            cols = {x["p"]: x for x in got[(t, c, "gradient")][0]}
            large, large_scale, small, small_g = 0, 0.0, 0, float("inf")
            for p in sorted(cols):
                if scale[p] > large_scale:
                    large, large_scale = p, scale[p]
                g = abs(cols[p]["analytic"])
                if 1e-12 < g < small_g:
                    small, small_g = p, g
            parts = []
            for p, what in ((large, f"large {large} (scale {large_scale:g})"), (small, f"small {small} (|g| {small_g:.4g})")):
                x = cols[p]
                vals = []
                for key, label in (("case", "case"), ("d3", "D(iii)"), ("rd", "row-by-row")):
                    clean = relative(x[key], x["analytic"])
                    planted = relative(x[key], x["analytic"] * (1.0 + 1e-5))
                    vals.append(f"{label} {clean:.3g}/{planted:.3g}")
                parts.append(f"{what}: " + ", ".join(vals))
            print(f"{t} {c}: " + "; ".join(parts))


def clamp_rule(raw):
    v2.section("10. the clamp push rule (S083_tuner_preconditions clamp) with its clause (3) in each form, per tree")
    print("orig = the tree's own program; case, d3, rd = S407_v3_s083.py's copy under S407_FORM (case is error_range(),")
    print("as orig). Built by S083's own recipe against the tree's gR trace library. Each run's table and last lines;")
    print("for case, only whether its output equals orig's.")
    d = raw / "s083"
    if not d.exists():
        print("not run")
        return
    for t in TREES:
        td = d / t
        if not td.exists():
            continue
        orig = (td / "orig.txt").read_text() if (td / "orig.txt").exists() else ""
        print(f"-- {t}")
        print("  orig: " + " | ".join(l for l in orig.splitlines() if l.startswith(("clamp:", "EXIT"))))
        case = (td / "case.txt").read_text() if (td / "case.txt").exists() else ""
        print(f"  case equals orig: {case == orig}")
        for form in ("d3", "rd"):
            f = td / f"{form}.txt"
            if not f.exists():
                continue
            print(f"  {form}:")
            for line in f.read_text().splitlines():
                if line.lstrip().startswith(("push", "+")) or line.startswith(("clamp:", "EXIT")):
                    print(f"    {line}".rstrip())


def sweep(raw):
    v2.section("8. the landing's 1132, gradient case, against h (SWEEP4, B1's step h / scale)")
    print("each form's relative error against the analytic gradient; D(iii)'s over (h / 0.01)^2, which an O(h^2)")
    print("truncation term holds constant")
    for c in CONFIGS:
        f = raw / "v" / f"land-{c}-base" / "col1132.txt"
        if not f.exists():
            continue
        print(f"land {c}:")
        for line in f.read_text().splitlines():
            g = line.split("\t")
            if g[0] != "SWEEP4":
                continue
            d = dict(x.split(" ", 1) for x in g[1:])
            h = float(d["h"])
            a = float.fromhex(d["analytic"])
            vals = {n: relative(float.fromhex(d[n]), a) for n in ("case", "quad", "d3", "rd")}
            print(f"    h {h:<6g} case {vals['case']:.4g}  __float128 {vals['quad']:.4g}  D(iii) {vals['d3']:.4g}  "
                  f"row-by-row {vals['rd']:.4g}  D(iii)/(h/0.01)^2 {vals['d3'] / (h / 0.01) ** 2:.4g}")


def timing(raw):
    # S407_v2 tables' section 5, numbered here as section 9, with each run's load.
    v2.section("9. timing: S407 timing, error_range() over the factor case's 5721 rows, threads 1, ns a row")
    f = raw / "timing.txt"
    if not f.exists():
        print("not run")
        return
    by, loads = {}, {}
    for line in f.read_text().splitlines():
        m = v2.re.match(r"(\S+) load (\S+) TIME\t.*ns_per_row (\S+)\t", line)
        if m:
            by.setdefault(m.group(1), []).append(float(m.group(3)))
            loads.setdefault(m.group(1), []).append(float(m.group(2)))
    for label, vals in by.items():
        print(f"{label:<20} runs {len(vals)} median {v2.statistics.median(vals):.1f} min {min(vals):.1f} "
              f"max {max(vals):.1f}; 1-min load {min(loads[label]):.2f} to {max(loads[label]):.2f}")
    if "gP-base-nofma-cpu" in by and "gP-fma-nofma-cpu" in by:
        b, m = by["gP-base-nofma-cpu"], by["gP-fma-nofma-cpu"]
        print(f"software fma's increment a row (gP-fma-nofma-cpu - gP-base-nofma-cpu): median "
              f"{v2.statistics.median(m) - v2.statistics.median(b):.1f} ns, min {min(m) - min(b):.1f} ns")


def clamp80(raw):
    v2.section("11. the clamp case at +80, the push the clamp rule picks in D's forms on land, la and a3 (section 10)")
    print("each form's worst relative error and column over the case's columns, and its largest distance from __float128")
    for t in ("land", "la", "a3"):
        for c in CONFIGS:
            f = raw / "v" / f"{t}-{c}-base" / "dist_clamp80.txt"
            if not f.exists():
                continue
            cols, ok = parse_dist4(f)
            parts = []
            for key, label in (("case", "case"), ("d2", "D(ii)"), ("d3", "D(iii)"), ("rd", "row-by-row")):
                w = max(cols, key=lambda x: relative(x[key], x["analytic"]))
                q = max(cols, key=lambda x: relative(x[key], x["quad"]))
                parts.append(f"{label} {relative(w[key], w['analytic']):.6g} at {w['p']} [from quad {relative(q[key], q['quad']):.3g}]")
            print(f"{t} {c} ({len(cols)} columns){'' if ok else ' FAILED'}: " + "; ".join(parts))
            live = [x for x in cols if x["analytic"] != 0.0]
            plants = 0
            miss = {"case": [], "d3": [], "rd": []}
            for eps in EPS:
                if abs(eps) < 1.5e-6:
                    continue
                for x in live:
                    plants += 1
                    for key in miss:
                        if relative(x[key], x["analytic"] * (1.0 + eps)) < 1e-6:
                            miss[key].append(f"{x['p']} {eps:+.1e}")
            print(f"    plants of |eps| >= 1.5e-6: {plants}; read green today {len(miss['case'])} {miss['case'][:6]}; "
                  f"D(iii) {len(miss['d3'])} {miss['d3'][:6]}; row-by-row {len(miss['rd'])} {miss['rd'][:6]}")


def main():
    out = Path(sys.argv[1])
    raw = out / "raw"
    # v2's sections 1 and 2 over this round's trees, the la tree among them.
    v2.TREES = TREES
    v2.readings(raw)
    v2.variants(raw)
    col484(raw)
    got = load(raw)
    forms(got)
    summary(got)
    rowdiff_ways(got)
    plant(got)
    planted_case(raw, got)
    sweep(raw)
    timing(raw)
    clamp_rule(raw)
    clamp80(raw)


if __name__ == "__main__":
    main()
