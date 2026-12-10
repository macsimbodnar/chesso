#!/usr/bin/env python3
"""S422: the tables, from adocs/data/S422.sh's raw output.

    S422_tables.py <outdir>

Reads <outdir>/raw and prints:

  1. the main ctest entry per configuration, both runs, on the tree S422.sh
     read; and, where present, raw/before-<c>.run<n>.log, the same entry on
     the tree the step started from (read before the test changed)
  2. accept (2): per configuration and case, from the probe's FORM and DIST4
     lines, the largest |case's reading - D(iii)'s| and |case's reading -
     __float128's| over the case's columns (the reading is the relative error
     check_differences() returns), the largest relative distance of the
     case's difference from __float128's, and the case's worst
  3. accept (4): adocs/data/S407_v3_tables.py's section 6 and section 7, its
     own code, on these DIST4 lines: "today" is the difference the cases took
     before S422, "row-by-row" the case's own central_difference()
  4. accept (5): mean_ulps() per configuration and case, with the plain mean's
     and error_range()'s distance from the __float128 mean, in ulps
  5. accept (6): each mutant's main ctest entry per configuration
  6. the clamp rule and the pair program, as S422.sh's last two phases print

relative() is check_differences()'s, as S407_v3_tables.py has it.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import S407_v3_tables as v3  # noqa: E402

CONFIGS = ("gR", "gD", "gP", "cR", "cD")
CASES = ("factor", "gradient", "clamp", "group")
KEEP = ("MESSAGE: worst relative", "MESSAGE: endgame factor", "MESSAGE: clamp case",
        "MESSAGE: group", "MESSAGE: planted at", "ERROR:", "values:", "assertions:", "CTEST-EXIT")


def section(title):
    print()
    print(title)
    print("=" * 78)


def ctest_lines(path):
    out = []
    for line in path.read_text().splitlines():
        line = line.split(": ", 1)[1] if line[:1].isdigit() and ": " in line else line
        for key in KEEP:
            if key in line:
                out.append(line[line.index(key):] if key.startswith("MESSAGE") or key == "ERROR:" else line.strip())
                break
    return out


def readings(raw):
    section("1. the main ctest entry, test_tuner_gradient, per configuration and run")
    for tag, label in (("before", "the tree the step started from"), ("build", "the tree S422.sh read")):
        print(f"-- {label}")
        for c in CONFIGS:
            for n in (1, 2):
                name = f"{tag}-{c}.run{n}.log" if tag == "before" else f"build-{c}.run{n}.log"
                f = raw / name
                if not f.exists():
                    continue
                print(f"  {c} run {n}:")
                for line in ctest_lines(f):
                    print(f"    {line}")


def forms(raw):
    section("2. accept (2): the case's reading against D(iii)'s and __float128's, per configuration and case")
    print("reading = relative(numeric, analytic), as check_differences() returns it; |r - r(D(iii))| and")
    print("|r - r(quad)| their largest over the case's columns; rel(rd, quad) the largest relative distance of")
    print("the case's own difference from the __float128 difference; status = the probe's bit-for-bit check")
    print("that the case's reading is relative(central_difference(), analytic)")
    overall = [0.0, 0.0, 0.0]
    for c in CONFIGS:
        for k in CASES:
            f = raw / "v" / f"head-{c}-base" / f"dist_{k}.txt"
            if not f.exists():
                continue
            text = f.read_text()
            m_d3 = m_q = m_rq = 0.0
            at = [0, 0, 0]
            n = 0
            for line in text.splitlines():
                g = line.split("\t")
                if g[0] != "FORM":
                    continue
                n += 1
                vals = [float(x.split()[-1]) for x in g[5:8]]
                for i, v in enumerate(vals):
                    if v > (m_d3, m_q, m_rq)[i]:
                        at[i] = int(g[1])
                    if i == 0:
                        m_d3 = max(m_d3, v)
                    elif i == 1:
                        m_q = max(m_q, v)
                    else:
                        m_rq = max(m_rq, v)
            tail = [line for line in text.splitlines() if line.startswith("DIST-TAIL")]
            ok = "[doctest] Status: SUCCESS!" in text
            overall = [max(overall[0], m_d3), max(overall[1], m_q), max(overall[2], m_rq)]
            print(f"{c} {k} ({n} columns): |r - r(D(iii))| {m_d3:.3g} at {at[0]}; |r - r(quad)| {m_q:.3g} at {at[1]}; "
                  f"rel(rd, quad) {m_rq:.3g} at {at[2]}; {tail[0] if tail else 'no tail'}; "
                  f"status {'SUCCESS' if ok else 'FAILED'}")
    print(f"over all: |r - r(D(iii))| at most {overall[0]:.3g}; |r - r(quad)| at most {overall[1]:.3g}; "
          f"rel(rd, quad) at most {overall[2]:.3g}")


def means(raw):
    section("4. accept (5): mean_ulps() at each case's weights, per configuration")
    print("mean_ulps = |sum of squared residuals / n - error_range()| / ulp(error_range()); plain-vs-quad and")
    print("error_range-vs-quad: each mean's signed distance from the __float128 mean, in the same ulps")
    for c in CONFIGS:
        for k in CASES:
            f = raw / "mean" / f"{c}-{k}.txt"
            if not f.exists():
                continue
            lines = [line for line in f.read_text().splitlines() if line.startswith("MEAN")]
            print(f"{c} {k}: {lines[0] if lines else 'no MEAN line'}")


def mutants(raw):
    section("5. accept (6): the mutants' main ctest entry (S422_mutant.py), per configuration")
    d = raw / "m"
    if not d.exists():
        print("not run")
        return
    for m in ("m1", "m2", "m3"):
        for c in CONFIGS:
            f = d / f"{m}-{c}.run1.log"
            if not f.exists():
                continue
            print(f"  {m} {c}:")
            for line in ctest_lines(f):
                print(f"    {line}")


def tails(raw):
    section("6. the clamp rule (S083_tuner_preconditions clamp) and the pair program")
    for name in ("s083.txt", "pair_keep.txt", "pair_rd.txt"):
        f = raw / name
        print(f"-- {name}")
        if not f.exists():
            print("  not run")
            continue
        for line in f.read_text().splitlines():
            if line.strip() and not line.startswith("[doctest] doctest version") and "Run with" not in line \
                    and not set(line.strip()) <= set("=-"):
                print(f"  {line}")


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    raw = Path(sys.argv[1]).resolve() / "raw"
    readings(raw)
    forms(raw)
    got = v3.load(raw)
    section("3. accept (4): S407_v3_tables.py's sections 6 and 7 on these lines")
    v3.plant(got)
    v3.planted_case(raw, got)
    means(raw)
    mutants(raw)
    tails(raw)


if __name__ == "__main__":
    main()
