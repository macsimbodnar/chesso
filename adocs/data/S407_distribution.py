#!/usr/bin/env python3
"""S407: the endgame factor case's relative error over every column it reads,
per build, from the DIST lines of adocs/data/S407_probe.cpp's
'S407 distribution'.

    python3 adocs/data/S407_distribution.py <label>=<dist.txt> ...

Per build: the worst columns; how many columns read past the bound (1e-6) and
within a factor of ten of it (past 1e-7); and the resolution of each column's
reading -- one unit in the last place (ulp) of the mean error, divided by twice
the column's step and by its |analytic gradient|, which is the smallest move a
single rounding of either mean error makes in the case's relative error there.
A column whose resolution is near or past 1e-6 is decided by a rounding.

For two builds of one tree (the same columns and rows), each pair after the
first is also compared column by column against the first: how many columns'
central differences differ, by how many ulps of the mean error, and how many
cross the bound.
"""
import math
import sys

BOUND = 1e-6


def read(path):
    cols = {}
    head = tail = ""
    for line in open(path):
        f = line.rstrip("\n").split("\t")
        if f[0] == "DIST":
            cols[int(f[1])] = {
                "name": f[2], "scale": float(f[3]), "step": float.fromhex(f[4]),
                "analytic": float.fromhex(f[5]), "numeric": float.fromhex(f[6]),
                "up": float.fromhex(f[7]), "down": float.fromhex(f[8]),
                "error": float(f[11]),
                "wide": float(f[13]) if len(f) > 13 else math.nan}
        elif line.startswith("DIST-HEAD"):
            head = line.strip()
        elif line.startswith("DIST-TAIL"):
            tail = line.strip()
    return cols, head, tail


def resolution(c):
    u = max(math.ulp(c["up"]), math.ulp(c["down"]))
    g = abs(c["analytic"])
    return u / (2 * c["step"]) / g if g > 0 else math.inf


def main():
    builds = []
    for arg in sys.argv[1:]:
        label, path = arg.split("=", 1)
        cols, head, tail = read(path)
        builds.append((label, cols, head, tail))

    for label, cols, head, tail in builds:
        errs = sorted(cols.items(), key=lambda kv: -kv[1]["error"])
        past = [p for p, c in cols.items() if c["error"] >= BOUND]
        near = [p for p, c in cols.items() if c["error"] > BOUND / 10]
        res = {p: resolution(c) for p, c in cols.items()}
        zero = [p for p, c in cols.items() if c["analytic"] == 0.0]
        live = [p for p in cols if p not in zero]
        coarse = [p for p in live if res[p] >= BOUND]
        coarse10 = [p for p in live if res[p] > BOUND / 10]
        scaled = [p for p, c in cols.items() if c["scale"] > 1.0]
        print(f"== {label}: {len(cols)} columns; {head}; {tail}")
        print(f"   past the bound: {len(past)}; past bound / 10: {len(near)}; "
              f"columns with B1's scale above 1: {len(scaled)}")
        wide = sorted(cols.items(), key=lambda kv: -kv[1]["wide"])
        print(f"   the same difference with its two means summed in long double: "
              f"worst {wide[0][1]['wide']:.6g} at {wide[0][0]} ({wide[0][1]['name']}); "
              f"past the bound {sum(1 for _, c in wide if c['wide'] >= BOUND)}, past "
              f"bound / 10 {sum(1 for _, c in wide if c['wide'] > BOUND / 10)}; next "
              + ", ".join(f"{p} {c['wide']:.3g}" for p, c in wide[1:5]))
        print(f"   columns whose analytic gradient is exactly 0 (no row reads them; "
              f"their error is |numeric|): {len(zero)}, the largest such error "
              f"{max((cols[p]['error'] for p in zero), default=0.0):.3g}")
        print(f"   of the other {len(live)}, resolution (one ulp of the mean error in "
              f"the relative error) at or past the bound: {len(coarse)}; past bound "
              f"/ 10: {len(coarse10)}")
        by_res = sorted(live, key=lambda p: -res[p])
        print("   the coarsest ten: " + "; ".join(
            f"{p} {cols[p]['name']} |g| {abs(cols[p]['analytic']):.3g} res "
            f"{res[p]:.3g} err {cols[p]['error']:.3g}" for p in by_res[:10]))
        print("   the 15 worst: rank param name |analytic| scale error resolution "
              "error-with-wide-sums")
        for rank, (p, c) in enumerate(errs[:15], 1):
            print(f"   {rank:3d} {p:5d} {c['name']:28s} {abs(c['analytic']):.4g} "
                  f"{c['scale']:.4g} {c['error']:.4g} {res[p]:.4g} {c['wide']:.4g}")
        ranked = [p for p, _ in errs]
        by_g = sorted(live, key=lambda p: abs(cols[p]["analytic"]))
        for p in (484, 435, 655, 1132, 1163):
            if p in cols:
                g_rank = by_g.index(p) + 1 if p in by_g else 0
                print(f"   param {p} ({cols[p]['name']}): rank {ranked.index(p) + 1} of "
                      f"{len(cols)} by error, {cols[p]['error']:.4g}; |analytic| "
                      f"{abs(cols[p]['analytic']):.4g}, the {g_rank}th smallest of "
                      f"{len(live)}; resolution {res[p]:.4g}; with wide sums "
                      f"{cols[p]['wide']:.4g}")
        # The error against the resolution: a column read at its rounding floor
        # sits near a whole number of resolutions; one read by its truncation
        # does not care.
        bins = [0, 0, 0, 0]
        for p, c in cols.items():
            ratio = c["error"] / res[p] if res[p] > 0 else 0
            bins[min(3, int(ratio))] += 1
        print(f"   error / resolution: under 1 {bins[0]}, 1 to 2 {bins[1]}, 2 to 3 "
              f"{bins[2]}, 3 or more {bins[3]}")
        hist = {}
        for p, c in cols.items():
            e = c["error"]
            k = math.floor(math.log10(e)) if e > 0 else -99
            hist[k] = hist.get(k, 0) + 1
        print("   decades of error: " + ", ".join(
            f"1e{k}..: {hist[k]}" for k in sorted(hist)))

    base_label, base, _, _ = builds[0]
    for label, cols, _, _ in builds[1:]:
        if set(cols) != set(base):
            print(f"== {label} against {base_label}: not the same columns; not compared")
            continue
        steps = sum(1 for p in cols if cols[p]["step"] != base[p]["step"])
        an = sum(1 for p in cols if cols[p]["analytic"] != base[p]["analytic"])
        moved = []
        for p in cols:
            if cols[p]["numeric"] != base[p]["numeric"]:
                u = math.ulp(base[p]["down"])
                d_up = (cols[p]["up"] - base[p]["up"]) / u
                d_down = (cols[p]["down"] - base[p]["down"]) / u
                moved.append((p, d_up, d_down))
        crossed = [p for p in cols
                   if (cols[p]["error"] >= BOUND) != (base[p]["error"] >= BOUND)]
        largest = max((max(abs(a), abs(b)) for _, a, b in moved), default=0.0)
        print(f"== {label} against {base_label}: B1 steps that differ: {steps}; "
              f"analytic gradients that differ: {an}; "
              f"central differences that differ: {len(moved)} of {len(cols)}, the two "
              f"mean errors apart by at most {largest:.0f} ulps; columns crossing the "
              f"bound: {crossed}")
        wide_apart = max((abs(cols[p]["wide"] - base[p]["wide"]) for p in cols
                          if not math.isnan(cols[p]["wide"])), default=math.nan)
        print(f"   with wide sums: the largest change of a column's relative error "
              f"between the two builds {wide_apart:.3g}")
        worse = sorted(cols, key=lambda p: -(cols[p]["error"] - base[p]["error"]))[:5]
        print("   the five that grew most: " + "; ".join(
            f"{p} {base[p]['error']:.3g} -> {cols[p]['error']:.3g}" for p in worse))


if __name__ == "__main__":
    main()
