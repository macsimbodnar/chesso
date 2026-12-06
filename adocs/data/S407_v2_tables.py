#!/usr/bin/env python3
"""S407 v2: the tables S407 commits, from adocs/data/S407_v2.sh's raw output.

    S407_v2_tables.py <outdir>

Reads <outdir>/raw and prints, in this order:

  1. readings: each tree and CMake configuration's ctest entry, every run --
     the four finite-difference cases' worst and column, the tally, the exit
     status, ctest's time for the entry and the load average around it
  2. variants: each scratch variant's test binary, the same four readings,
     and the fused multiply-adds left in its test unit's object
  3. the cause, on head: for each variant with the factor case's column 484
     read, how many of the case's 5721 rows score (at the weights, and at
     each side of 484's step) and leave a residual (each side) that differs
     from GCC Debug's, 484's two means against Debug's and Release's, and how
     many columns' analytic gradients differ from Debug's and from Release's
  4. D's forms: per tree, configuration and case, the worst relative error and
     its column under each way of forming the two sides' sums (the probe's
     side_sums() names them), the largest distance of each from the
     long-double difference, the floored metric's worst, and every column
     whose resolution (one ulp of the larger mean over 2 x step over the
     analytic gradient) is past 1e-7 with its reading as a multiple of it
  5. timing: error_range() over the factor case's rows, ns a row
  6. tuner: tools/tuner.cpp's object with and without std::fma in the sum
  7. pair: DEC-356's rule run on 484 (head) and on 655 then 484 (a3)
  8. section 4 summed up per tree and case

Every number is read from a file under raw/; nothing is re-computed but the
floored metric and the ratios, whose formulas are printed beside them.
"""

import difflib
import json
import re
import statistics
import sys
from pathlib import Path

CASES = ("factor", "gradient", "clamp", "group")
PATTERNS = {
    "factor": re.compile(r"MESSAGE: endgame factor: worst relative error (\S+) at parameter (\d+)"),
    "gradient": re.compile(r"MESSAGE: worst relative error (\S+) at parameter (\d+)"),
    "clamp": re.compile(r"MESSAGE: clamp case: worst relative error (\S+) at parameter (\d+)"),
    "group": re.compile(r"MESSAGE: group: worst relative error (\S+) at parameter (\d+)"),
}
TREES = ("head", "land", "a3")
CONFIGS = ("gR", "gD", "gP", "cR", "cD", "gB", "gA", "gW")


def worsts(text):
    out = {}
    for case, pat in PATTERNS.items():
        m = pat.search(text)
        out[case] = (float(m.group(1)), int(m.group(2))) if m else None
    return out


def fmt_w(w):
    if w is None:
        return "-"
    mark = " RED" if w[0] >= 1e-6 else ""
    return f"{w[0]:.6g} at {w[1]}{mark}"


def tally(text):
    m = re.search(r"\[doctest\] test cases:\s*(\d+) \|\s*(\d+) passed \|\s*(\d+) failed", text)
    a = re.search(r"\[doctest\] assertions:\s*(\d+) \|\s*(\d+) passed \|\s*(\d+) failed", text)
    if not m or not a:
        return "no tally"
    return f"cases {m.group(2)}/{m.group(1)}, assertions {a.group(1)} ({a.group(3)} failed)"


def section(title):
    print()
    print("=" * 78)
    print(title)
    print("=" * 78)


def readings(raw):
    section("1. readings: ctest's test_tuner_gradient entry in each CMake build")
    print("tree | config | run | factor | gradient | clamp | group | tally | ctest | time s | load before -> after (1-min)")
    for t in TREES:
        for c in CONFIGS:
            for n in (1, 2, 3):
                f = raw / f"{t}-{c}.run{n}.log"
                if not f.exists():
                    continue
                s = f.read_text()
                w = worsts(s)
                ex = re.search(r"CTEST-EXIT (\d+)", s)
                tm = re.search(r"test_tuner_gradient \.+\s*(\*{0,3}\w+)\s+([\d.]+) sec", s)
                lb = re.search(r"LOAD-BEFORE (\S+)", s)
                la = re.search(r"LOAD-AFTER (\S+)", s)
                print(f"{t} | {c} | {n} | " + " | ".join(fmt_w(w[k]) for k in CASES) +
                      f" | {tally(s)} | exit {ex.group(1) if ex else '?'} {tm.group(1) if tm else ''}"
                      f" | {tm.group(2) if tm else '?'} | {lb.group(1) if lb else '?'} -> {la.group(1) if la else '?'}")
    # The flags each build compiled the test unit with, from its own record.
    print()
    print("the test unit's flags, from each build's compile_commands.json (head; the clones' are the same but for paths):")
    for c in CONFIGS:
        cc = raw.parent / "build" / f"head-{c}" / "compile_commands.json"
        if not cc.exists():
            continue
        for e in json.loads(cc.read_text()):
            if e["file"].endswith("tests/test_tuner_gradient.cpp"):
                cmd = e.get("command") or " ".join(e["arguments"])
                flags = [a for a in cmd.split() if a.startswith(("-O", "-g", "-m", "-f", "-std", "-stdlib", "-DNDEBUG"))]
                print(f"  {c}: {cmd.split()[0]} {' '.join(flags)}")


def variants(raw):
    section("2. variants: the test unit compiled again with a build's own command, edits and flags as named")
    print("tree | config | variant | edits | flag | factor | gradient | clamp | group | tally | fma in the test unit's object")
    rows = []
    for d in sorted((raw / "v").iterdir()):
        if not (d / "summary.txt").exists():
            continue
        s = (d / "summary.txt").read_text()
        if "VARIANT-END" not in s:
            print(f"{d.name}: did not end")
            continue
        head = re.search(r"VARIANT (\S+) (\S+) (\S+) edits=(\S+) flag=(\S+)", s)
        t, c, name, edits, flag = head.groups()
        if not (d / "test.log").exists():
            continue
        tl = (d / "test.log").read_text()
        w = worsts(tl)
        fm = re.search(r"FMA-IN-TEST-UNIT (\d+)", s)
        rows.append((TREES.index(t), CONFIGS.index(c), name, t, c, edits, flag, w, tally(tl), fm.group(1) if fm else "?"))
    for r in sorted(rows):
        _, _, name, t, c, edits, flag, w, tl, fm = r
        print(f"{t} | {c} | {name} | {edits} | {flag} | " + " | ".join(fmt_w(w[k]) for k in CASES) + f" | {tl} | {fm}")


def parse_col(path):
    rows, tail = {}, None
    for line in path.read_text().splitlines():
        f = line.split("\t")
        if f[0] == "ROW":
            # row, phase, target, mid, up, down, slope 2^-6, slope 2^-7, diff up, diff down, outer
            rows[int(f[1])] = f[2:]
        elif f[0] == "COL-TAIL":
            tail = dict(x.split(" ", 1) for x in f[1:])
    return rows, tail


def parse_ana(path):
    return {int(f[1]): f[2] for f in (l.split("\t") for l in path.read_text().splitlines()) if f[0] == "ANA"}


def cause(raw):
    section("3. the cause, on head: factor case, column 484 (psqt_eg[knight][h5]), each variant against GCC Debug (gD) and GCC Release (gR)")
    v = raw / "v"
    ref_d = v / "head-gD-base_col"
    ref_r = v / "head-gR-base_col"
    if not ref_d.exists() or not ref_r.exists():
        print("no reference variants")
        return
    d_rows, d_tail = parse_col(ref_d / "col484.txt")
    r_rows, r_tail = parse_col(ref_r / "col484.txt")
    d_ana, r_ana = parse_ana(ref_d / "ana.txt"), parse_ana(ref_r / "ana.txt")
    print(f"gD: up {d_tail['up']} down {d_tail['down']} error {d_tail['error']}")
    print(f"gR: up {r_tail['up']} down {r_tail['down']} error {r_tail['error']}")
    print("rows differing from gD's: score at the weights / at +step / at -step, residual at +step / at -step; then from gR's, the same;")
    print("484's means; 484's error; analytic columns differing from gD's and gR's; analytic[484] equal to gD's")
    names = sorted(p.name for p in v.iterdir() if (p / "col484.txt").exists() and p.name.startswith("head-"))
    for n in names:
        rows, tail = parse_col(v / n / "col484.txt")
        ana = parse_ana(v / n / "ana.txt")

        def diff(ref):
            idx = (2, 3, 4, 7, 8)  # mid, up, down, diff up, diff down (after phase, target)
            return "/".join(str(sum(1 for r in rows if rows[r][i] != ref[r][i])) for i in idx)

        up_d = "=gD" if tail["up"] == d_tail["up"] else ("=gR" if tail["up"] == r_tail["up"] else "other")
        dn = "=gD" if tail["down"] == d_tail["down"] else ("=gR" if tail["down"] == r_tail["down"] else "other")
        ad = sum(1 for p in ana if ana[p] != d_ana[p])
        ar = sum(1 for p in ana if ana[p] != r_ana[p])
        print(f"{n[5:]:<20} rows {len(rows)} vs gD {diff(d_rows):<22} vs gR {diff(r_rows):<22} up {tail['up']} ({up_d}) "
              f"down {tail['down']} ({dn}) error {tail['error']:<12} analytic vs gD {ad} vs gR {ar}; "
              f"[484] {'=gD' if ana[484] == d_ana[484] else 'differs'}")


def parse_dist2(path):
    cols = []
    for line in path.read_text().splitlines():
        f = line.split("\t")
        if f[0] != "DIST2":
            continue
        vals = [float(x) for x in f[3:]]
        cols.append({"p": int(f[1]), "name": f[2],
                     "err": vals[0], "wide": vals[1], "quad": vals[2],
                     "d1": vals[3], "d2": vals[4], "d3": vals[5],
                     "dist_d1": vals[6], "dist_d2": vals[7], "dist_d3": vals[8], "dist_q": vals[9],
                     "res": vals[10], "analytic": vals[11], "numeric": vals[12], "numeric_quad": vals[13]})
    ok = "[doctest] Status: SUCCESS!" in path.read_text()
    return cols, ok


def dforms(raw):
    section("4. D's forms, the floored metric and the resolution, per tree, configuration and case (base variants' probe)")
    print("forms: case = error_range() as the build compiles it; wide = long double (v1's reference); quad = __float128;")
    print("D(i) = Neumaier per side rounded to one double mean; D(ii) = the (sum, compensation) pairs differenced")
    print("before the division, squares rounded; D(iii) = the same over exact squares (fma(d, d, -p)).")
    print("dist = relative(numeric of the form, numeric of wide), the largest over the case's columns.")
    print("floored = |numeric - analytic| / max(|numeric|, |analytic|, G), G the case's largest |analytic|.")
    print("Every run's own checks (the reconstruction equals check_differences(), plain sum equals error_range()) passed")
    print("unless the line says FAILED.")
    for t in TREES:
        for c in CONFIGS:
            for k in CASES:
                f = raw / "v" / f"{t}-{c}-base" / f"dist_{k}.txt"
                if not f.exists():
                    continue
                cols, ok = parse_dist2(f)
                if not cols:
                    print(f"{t} {c} {k}: no DIST2 lines")
                    continue

                def worst(key):
                    m = max(cols, key=lambda x: x[key])
                    return f"{m[key]:.3g} at {m['p']}"

                g = max(abs(x["analytic"]) for x in cols)
                fl = max(cols, key=lambda x: abs(x["numeric"] - x["analytic"]) /
                         max(abs(x["numeric"]), abs(x["analytic"]), g))
                flv = abs(fl["numeric"] - fl["analytic"]) / max(abs(fl["numeric"]), abs(fl["analytic"]), g)
                print(f"{t} {c} {k} ({len(cols)} columns){'' if ok else ' FAILED'}: case {worst('err')}; wide {worst('wide')}; "
                      f"quad {worst('quad')}; D(i) {worst('d1')}; D(ii) {worst('d2')}; D(iii) {worst('d3')}; "
                      f"dist D(i) {worst('dist_d1')}, D(ii) {worst('dist_d2')}, D(iii) {worst('dist_d3')}, quad {worst('dist_q')}; "
                      f"floored {flv:.3g} at {fl['p']} (G {g:.4g})")
                # A column with a zero analytic gradient reads the absolute
                # error (check_differences()'s rule under 1e-12): no resolution.
                fragile = sorted((x for x in cols if x["analytic"] != 0.0 and x["res"] > 1e-7),
                                 key=lambda x: -x["res"])
                zero = sum(1 for x in cols if x["analytic"] == 0.0)
                if zero:
                    print(f"    {zero} columns with a zero analytic gradient; worst absolute error there "
                          f"{max(x['err'] for x in cols if x['analytic'] == 0.0):.3g}")
                # The three coarsest, then the case's worst column and the
                # factor case's 484 and 655 (the columns S407 names) if not
                # among them.
                shown = fragile[:3]
                worst_col = max(cols, key=lambda x: x["err"])
                extra = [worst_col] + [x for x in cols if k == "factor" and x["p"] in (484, 655)]
                for x in extra:
                    if x["analytic"] != 0.0 and all(x["p"] != y["p"] for y in shown):
                        shown.append(x)
                for x in shown:
                    print(f"    resolution {x['res']:.4g} at {x['p']} {x['name']}: case {x['err']:.6g} = "
                          f"{x['err'] / x['res']:.3f} resolutions; wide {x['wide']:.3g}; |g| {abs(x['analytic']):.4g}; "
                          f"floored blind below a relative error of {1e-6 * g / abs(x['analytic']):.3g}")


def timing(raw):
    section("5. timing: S407 timing, error_range() over the factor case's 5721 rows, threads 1, ns a row")
    f = raw / "timing.txt"
    if not f.exists():
        print("not run")
        return
    by = {}
    checks = {}
    loads = []
    for line in f.read_text().splitlines():
        m = re.match(r"(\S+) load (\S+) TIME\t.*evals (\d+)\tseconds (\S+)\tns_per_row (\S+)\tcheck (\S+)", line)
        if not m:
            continue
        by.setdefault(m.group(1), []).append(float(m.group(5)))
        checks.setdefault(m.group(1), set()).add(m.group(6))
        loads.append(float(m.group(2)))
    for label, v in by.items():
        print(f"{label:<20} runs {len(v)} median {statistics.median(v):.1f} min {min(v):.1f} max {max(v):.1f} "
              f"(sum of means {' '.join(sorted(checks[label]))})")
    if loads:
        print(f"1-min load at the runs: {min(loads):.2f} to {max(loads):.2f}")


def tuner(raw):
    section("6. tuner: tools/tuner.cpp compiled with the tuner's own command, plain and with std::fma in error_range()'s sum")
    d = raw / "tuner"
    if not d.exists():
        print("not run")
        return
    print("whole: objdump -dr lines of each object, and how many differ; the build's own object against the plain one.")
    print("floating point: each function's floating-point arithmetic instructions in order, mnemonics only (registers,")
    print("offsets and addresses dropped), and each call to fma() (a relocation naming it); the lines that differ.")
    for c in ("gR", "gD", "gP", "cR"):
        s = d / c / "summary.txt"
        if not s.exists():
            continue
        print(s.read_text().rstrip())
        seqs = [fp_sequence(d / c / f"o{v}.dis") for v in (0, 1)]
        diff = [x for x in difflib.unified_diff(seqs[0], seqs[1], lineterm="", n=0)
                if x[:1] in "+-" and not x.startswith(("+++", "---"))]
        print(f"  floating point: plain {len(seqs[0])}, fma {len(seqs[1])}, differing {len(diff)}")
        for x in diff:
            fn, insn = x[1:].split("\t")
            print(f"    {x[:1]} {insn:<10} in {fn[:110]}")


FP = re.compile(r"^v?(fn?m(add|sub)\w*|mul|add|sub|div|sqrt|min|max)[a-z0-9]*s[sd]$")


def fp_sequence(path):
    out, fn = [], ""
    for line in path.read_text().splitlines():
        m = re.match(r"^[0-9a-f]+ <(.*)>:$", line)
        if m:
            fn = m.group(1)
            continue
        if re.search(r"R_X86_64_\w+\s+fma(-0x4)?$", line):
            out.append(f"{fn}\tcall fma")
            continue
        m = re.match(r"^\s*[0-9a-f]+:\t(.*)$", line)
        if not m:
            continue
        words = [w for w in m.group(1).split() if w not in ("cs", "ds", "data16", "rex", "rex.W")]
        if words and FP.match(words[0]):
            out.append(f"{fn}\t{words[0]}")
    return out


def pair(raw):
    section("7. pair: DEC-356's rule run on the columns S407 names (S407_v2_pair.cpp), the case before and after each pick")
    d = raw / "pair"
    if not d.exists():
        print("not run")
        return
    keep = re.compile(r"^(base|with the pair|  column|TARGET|  PICK|    \S|  NO PICK|\[doctest\] Status)")
    for run in sorted(d.iterdir()):
        print(f"-- {run.name}")
        for line in (run / "pair.txt").read_text().splitlines():
            if keep.match(line) and "Refused" not in line:
                print(line)


def dsummary(raw):
    section("8. section 4 summed up: per tree and case, each form's largest worst over the five configurations it was read in, and the largest distance from wide")
    forms = (("case", "err", None), ("wide", "wide", None), ("quad", "quad", None),
             ("D(i)", "d1", "dist_d1"), ("D(ii)", "d2", "dist_d2"), ("D(iii)", "d3", "dist_d3"))
    print("form: largest worst (configuration, column); distance from wide (configuration, column); configurations past 1e-6")
    for t in TREES:
        whole = {}
        for k in CASES:
            got = {}
            for c in CONFIGS:
                f = raw / "v" / f"{t}-{c}-base" / f"dist_{k}.txt"
                if f.exists():
                    cols, _ = parse_dist2(f)
                    if cols:
                        got[c] = cols
            if not got:
                continue
            print(f"{t} {k} (read in {' '.join(got)}):")
            for label, key, dkey in forms:
                best = max(((max(cols, key=lambda x: x[key]), c) for c, cols in got.items()),
                           key=lambda m: m[0][key])
                red = [c for c, cols in got.items() if max(x[key] for x in cols) >= 1e-6]
                line = f"    {label:7s} {best[0][key]:.3g} ({best[1]}, {best[0]['p']})"
                if dkey:
                    far = max(((max(cols, key=lambda x: x[dkey]), c) for c, cols in got.items()),
                              key=lambda m: m[0][dkey])
                    line += f"; from wide {far[0][dkey]:.3g} ({far[1]}, {far[0]['p']})"
                line += f"; past 1e-6: {' '.join(red) if red else 'none'}"
                print(line)
                w = whole.get(label)
                if w is None or best[0][key] > w[0]:
                    whole[label] = (best[0][key], best[1], k, best[0]["p"])
        print(f"{t}, over the four cases:")
        for label, _, _ in forms:
            if label in whole:
                v, c, k, col = whole[label]
                print(f"    {label:7s} {v:.3g} ({c}, {k} case, {col}); margin under 1e-6 x{1e-6 / v:.3g}")


def main():
    out = Path(sys.argv[1])
    raw = out / "raw"
    readings(raw)
    variants(raw)
    cause(raw)
    dforms(raw)
    timing(raw)
    tuner(raw)
    pair(raw)
    dsummary(raw)


if __name__ == "__main__":
    main()
