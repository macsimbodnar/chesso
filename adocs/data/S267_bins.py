#!/usr/bin/env python3
"""DEC-363's ten-minute node-rate bins over one `fastchess.sh` run, for S267's drift point and
its 32+0.32 reading.

    python3 -I adocs/data/S267_bins.py <OUT>/games.pgn

S267's abort rule, written before a game (`adocs/data/S267_reading.sh`): another load on the
machine voids a run, and for the two `fastchess.sh` runs the record reads each side's nodes per
second in ten-minute bins before the figure is written (DEC-363's consequence). This is part B's
bins (`S124_partB_segments.py`, uncommitted when this was written) for a run of one segment,
built on part A's committed reader, imported and not edited: `S124_partA_segments.read` (the
candidate is the side named `cand-`, a move's time and `n=` from fastchess's comments) and
`.nps` (the sum of `n=` over the sum of the move times, moves with a time of 0 left out).

A bin is `LOW` when either side reads more than 3 % under the run's own rate, DEC-362 (4)'s
yardstick, and `RATIO` when the candidate's rate over the reference's departs from the run's by
more than 3 standard deviations of the bins' ratios about it. Each bin also counts the time
forfeits among the games it started. The last line is the reading, by DEC-363's rule: `VOID`
when a `LOW` bin is also `RATIO` (an asymmetric dip) or holds a forfeit; otherwise `STANDS`,
with the `LOW` bins named for the record. Counts games and node rates; no chess judgement.
"""
import importlib.util
import os
import re
import statistics
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("partA", os.path.join(HERE, "S124_partA_segments.py"))
A = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(A)


def forfeit_starts(path):
    """GameStartTime of every game whose termination is a time forfeit."""
    raw = open(path, encoding="utf-8", errors="replace").read()
    out = []
    for chunk in re.split(r"(?m)^(?=\[Event )", raw):
        head = dict(re.findall(r'^\[(\w+) "([^"]*)"\]', chunk, re.M))
        if head.get("Termination") == "time forfeit":
            out.append(head["GameStartTime"])
    return out


def main(pgn):
    rows = A.read(pgn)
    if not rows:
        print("S267-BINS: no games in %s" % pgn)
        return 2
    run = A.nps(rows)
    run_ratio = run["cand"] / run["ref"]
    print("%d games; the run: cand %.1f knps, ref %.1f knps, cand/ref %+.2f %%" % (
        len(rows), run["cand"], run["ref"], 100.0 * (run_ratio - 1.0)))
    bins = defaultdict(list)
    for g in rows:
        bins[g["start"][:15]].append(g)
    forfeits = defaultdict(int)
    for start in forfeit_starts(pgn):
        forfeits[start[:15]] += 1
    rates = {k: A.nps(v) for k, v in bins.items()}
    ratios = {k: r["cand"] / r["ref"] for k, r in rates.items()}
    sd = statistics.pstdev(ratios.values()) if len(ratios) > 1 else 0.0
    low, off, void = [], [], []
    for k in sorted(bins):
        r = rates[k]
        dc = 100.0 * (r["cand"] - run["cand"]) / run["cand"]
        dr = 100.0 * (r["ref"] - run["ref"]) / run["ref"]
        flag = []
        if dc < -3.0 or dr < -3.0:
            flag.append("LOW")
            low.append(k)
        if sd > 0 and abs(ratios[k] - run_ratio) > 3.0 * sd:
            flag.append("RATIO")
            off.append(k)
        if forfeits[k]:
            flag.append("FORFEIT %d" % forfeits[k])
        if "LOW" in flag and ("RATIO" in flag or forfeits[k]):
            void.append(k)
        print(("  %s0  %3d games  cand %5.0f knps (%+5.2f %%)  ref %5.0f knps (%+5.2f %%)  cand/ref %+5.2f %%  %s" % (
            k.replace("T", " "), len(bins[k]), r["cand"], dc, r["ref"], dr,
            100.0 * (ratios[k] - 1.0), " ".join(flag))).rstrip())
    print("%d bins; cand/ref sd %.2f %% about the run's %+.2f %%" % (len(bins), 100.0 * sd,
                                                                   100.0 * (run_ratio - 1.0)))
    print("bins LOW: %s" % (", ".join(low) or "none"))
    print("bins RATIO: %s" % (", ".join(off) or "none"))
    if void:
        print("S267-BINS: VOID -- an asymmetric dip or a forfeit in a dip: %s" % ", ".join(void))
        return 1
    print("S267-BINS: STANDS%s" % ((" -- LOW bins recorded: " + ", ".join(low)) if low else ""))
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__.split("\n\n")[1].strip(), file=sys.stderr)
        sys.exit(2)
    sys.exit(main(sys.argv[1]))
