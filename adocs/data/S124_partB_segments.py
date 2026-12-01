#!/usr/bin/env python3
"""DEC-362 (3) and (4) and DEC-363's bins for S124's part B: two segments of one resumed SPRT.

    python3 -I adocs/data/S124_partB_segments.py PGN STATE_AT_STOP FINAL_STATE CONSOLE1 CONSOLE2

`adocs/data/S124_partB_segments.txt` is the reading, with the command that made it. PGN is the
run's games.pgn, both segments appended; STATE_AT_STOP is fastchess's config.json as saved at the
stop, FINAL_STATE the same file as the resumed run left it, CONSOLE1 and CONSOLE2 the two
segments' consoles (all kept in the owner's archive, chesso_S124_partB_sprt_2026-12-01.tar.xz).

Part A's reading, `adocs/data/S124_partA_segments.py`, generalised and not edited, so part A's
reading stays reproducible as committed: its PGN reader, its pair statistics, its node rate rule
and its port of fastchess's LLR are imported from that file and used unchanged. What differs:
the segments are part B's dates, and the dip reading, which part A's run alone had, is replaced
by DEC-363's ten-minute bins over the whole run.

A game's segment is its GameStartTime's date (the stop was 2026-11-13 12:08, the resume
2026-12-01 00:29). A pair is the two games of one Round inside one segment, counted only when
both are in it, which is fastchess's own accounting; no pair is dropped as a duplicate. Checked
here: segment 1's pentanomial and W/L/D equal the state saved at the stop, segment 2's the final
state less it, the two pooled the final state.

THE BINS (DEC-363). Every game written, in ten-minute bins of GameStartTime; per bin each side's
nodes per second by part A's rule (the sum of n= over the sum of the move times, moves with a
time of 0 left out), each against the run's own rate over every game written, and the
candidate's rate over the reference's. A bin is printed `LOW` when either side reads more than
3 % under the run's rate, DEC-362 (4)'s yardstick, and `RATIO` when the candidate's rate over
the reference's departs from the run's by more than 3 standard deviations of the bins' ratios
about it. Counts games, scores and node rates; no chess judgement.
"""
import importlib.util
import math
import os
import statistics
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("partA", os.path.join(HERE, "S124_partA_segments.py"))
A = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(A)

SEGMENT_DATES = {1: "2026-11-13", 2: "2026-12-01"}


def main(pgn, state_stop, state_final, *consoles):
    rows = A.read(pgn)
    print("games in the PGN: %d" % len(rows))
    seg = {k: [g for g in rows if g["start"].startswith(d)] for k, d in SEGMENT_DATES.items()}
    for k in (1, 2):
        print("segment %d: %d games, file positions %d to %d, started %s to %s, last end %s" % (
            k, len(seg[k]), seg[k][0]["index"], seg[k][-1]["index"],
            min(g["start"] for g in seg[k]), max(g["start"] for g in seg[k]),
            max(g["end"] for g in seg[k])))
    print("games in neither: %d" % (len(rows) - len(seg[1]) - len(seg[2])))

    seen = defaultdict(list)
    for g in rows:
        seen[g["number"]].append(g)
    dups = {k: v for k, v in seen.items() if len(v) > 1}
    print("game numbers written twice: %d: %s" % (len(dups), ", ".join(
        "%d (positions %s, segments %s)" % (
            k, "/".join(str(g["index"]) for g in v),
            "/".join("1" if g in seg[1] else "2" for g in v)) for k, v in sorted(dups.items()))))
    top = max(seen)
    print("game numbers 1 to %d absent from the PGN: %s" % (top, sorted(set(range(1, top + 1)) - set(seen))))

    result = {}
    for k in (1, 2):
        ps, halves = A.pairs_of(seg[k])
        result[k] = (ps, halves)
        print("segment %d: %d complete pairs (%d games), half pairs not counted: %s" % (
            k, len(ps), 2 * len(ps), ", ".join(
                "game %d (round %d, position %d, %s)" % (
                    g["number"], g["round"], g["index"], g["start"][11:19]) for g in halves) or "none"))
    # Rounds complete in both segments: their first copy is in the saved state and their
    # second in segment 2; fastchess counted both, and so does this reading.
    by_round = {k: defaultdict(list) for k in (1, 2)}
    for k in (1, 2):
        for g in seg[k]:
            by_round[k][g["round"]].append(g)
    both = sorted(r for r in by_round[1] if len(by_round[1][r]) == 2 and len(by_round[2].get(r, [])) == 2)
    print("rounds complete in both segments, counted in both: %s" % both)

    sp_stop, wld_stop = A.state_penta(state_stop)
    sp_final, wld_final = A.state_penta(state_final)
    p1, p2 = A.penta(result[1][0]), A.penta(result[2][0])
    pooled = [a + b for a, b in zip(p1, p2)]
    counted = {k: [g for g in seg[k] if g not in result[k][1]] for k in (1, 2)}
    w1, w2 = A.wld(counted[1]), A.wld(counted[2])
    print("segment 1 ptnml %s, W L D %s; the state at the stop %s, W L D %s: %s" % (
        p1, w1, sp_stop, wld_stop, "equal" if p1 == sp_stop and w1 == wld_stop else "DIFFER"))
    seg2_state = [a - b for a, b in zip(sp_final, sp_stop)]
    seg2_wld = tuple(a - b for a, b in zip(wld_final, wld_stop))
    print("segment 2 ptnml %s, W L D %s; final state less the stop's %s, W L D %s: %s" % (
        p2, w2, seg2_state, seg2_wld, "equal" if p2 == seg2_state and w2 == seg2_wld else "DIFFER"))
    print("pooled ptnml %s; the final state %s, W L D %s: %s" % (
        pooled, sp_final, wld_final, "equal" if pooled == sp_final else "DIFFER"))

    s1, s2 = A.stats(result[1][0]), A.stats(result[2][0])
    sp = A.stats(result[1][0] + result[2][0])
    A.show("segment 1", s1)
    A.show("segment 2", s2)
    A.show("pooled   ", sp)
    z = A.compare(s1, s2, "segments 1 vs 2")
    # The difference segment 2 would need to read for |z| to reach 2.58, its error as it is.
    se_diff = math.sqrt(s1["se_elo"] ** 2 + s2["se_elo"] ** 2)
    print("segments 1 vs 2: |z| reaches 2.58 at an Elo difference of %.2f; segment 2's own 95 %% "
          "half-width is %.2f Elo" % (2.58 * se_diff, 1.96 * s2["se_elo"]))
    if both:
        variant = [sum(g["cand"] for g in by_round[1][r]) for r in sorted(by_round[1])
                   if len(by_round[1][r]) == 2 and r not in both]
        sv = A.stats(variant)
        A.show("segment 1 less the rounds also in segment 2", sv)
        A.compare(sv, s2, "that variant vs segment 2")

    n1, n2 = A.nps(seg[1]), A.nps(seg[2])
    moves = {}
    for who in ("cand", "ref"):
        moves[who] = 100.0 * (n2[who] - n1[who]) / n1[who]
        print("nps %s: segment 1 %.1f knps, segment 2 %.1f knps, %+.2f %% (%s 3 %%)" % (
            who, n1[who], n2[who], moves[who], "within" if abs(moves[who]) <= 3.0 else "PAST"))
    for k, n in ((1, n1), (2, n2)):
        print("segment %d: the candidate's rate is the reference's %+.2f %%" % (
            k, 100.0 * (n["cand"] - n["ref"]) / n["ref"]))
    print("terminations: %s" % dict(sorted(Counter(g["termination"] for g in rows).items())))
    print("verdict of (4)'s first two clauses: %s" % (
        "hold" if abs(z) <= 2.58 and all(abs(m) <= 3.0 for m in moves.values()) else "FAIL"))

    print()
    if not A.verify_llr(consoles):
        print("the port does not reproduce fastchess; no LLR below is read")
        return
    print("the port on the final state's pentanomial %s: LLR %.4f" % (sp_final, A.fastchess_llr(sp_final)))
    print("the port on segment 1 alone %s: LLR %.4f; on segment 2 alone %s: LLR %.4f" % (
        p1, A.fastchess_llr(p1), p2, A.fastchess_llr(p2)))

    print()
    print("DEC-363: each side's nodes per second in ten-minute bins of GameStartTime, every game written")
    run = A.nps(rows)
    run_ratio = run["cand"] / run["ref"]
    print("the run: cand %.1f knps, ref %.1f knps, the candidate's rate the reference's %+.2f %%" % (
        run["cand"], run["ref"], 100.0 * (run_ratio - 1.0)))
    bins = defaultdict(list)
    for g in rows:
        bins[g["start"][:15]].append(g)
    rates = {k: A.nps(v) for k, v in bins.items()}
    ratios = {k: r["cand"] / r["ref"] for k, r in rates.items()}
    sd = statistics.pstdev(ratios.values())
    low = []
    off = []
    for k in sorted(bins):
        r = rates[k]
        dc = 100.0 * (r["cand"] - run["cand"]) / run["cand"]
        dr = 100.0 * (r["ref"] - run["ref"]) / run["ref"]
        flag = []
        if dc < -3.0 or dr < -3.0:
            flag.append("LOW")
            low.append(k)
        if abs(ratios[k] - run_ratio) > 3.0 * sd:
            flag.append("RATIO")
            off.append(k)
        print(("  %s0  %3d games  cand %4.0f knps (%+5.2f %%)  ref %4.0f knps (%+5.2f %%)  cand/ref %+5.2f %%  %s" % (
            k.replace("T", " "), len(bins[k]), r["cand"], dc, r["ref"], dr,
            100.0 * (ratios[k] - 1.0), " ".join(flag))).rstrip())
    cand = [r["cand"] for r in rates.values()]
    ref = [r["ref"] for r in rates.values()]
    print("%d bins; cand %.0f to %.0f knps, ref %.0f to %.0f knps; cand/ref %+.2f %% to %+.2f %%, "
          "sd %.2f %% about the run's %+.2f %%" % (
              len(bins), min(cand), max(cand), min(ref), max(ref),
              100.0 * (min(ratios.values()) - 1.0), 100.0 * (max(ratios.values()) - 1.0),
              100.0 * sd, 100.0 * (run_ratio - 1.0)))
    print("bins LOW (either side more than 3 %% under the run's rate): %s" % (low or "none"))
    print("bins RATIO (cand/ref more than 3 sd from the run's): %s" % (off or "none"))
    # Whether the two sides' ratio holds across the stop: each segment's bins' ratios, their
    # mean and spread, and the shift's z by Welch's form over the bins.
    per = {k: [ratios[b] for b in bins if b.startswith(d)] for k, d in SEGMENT_DATES.items()}
    mean = {k: statistics.fmean(v) for k, v in per.items()}
    var = {k: statistics.variance(v) / len(v) for k, v in per.items()}
    shift = mean[2] - mean[1]
    print("cand/ref by bin: segment 1 %d bins mean %+.2f %% sd %.2f %%; segment 2 %d bins mean %+.2f %% "
          "sd %.2f %%; the shift %+.2f points, se %.2f, z %+.2f" % (
              len(per[1]), 100.0 * (mean[1] - 1.0), 100.0 * statistics.stdev(per[1]),
              len(per[2]), 100.0 * (mean[2] - 1.0), 100.0 * statistics.stdev(per[2]),
              100.0 * shift, 100.0 * math.sqrt(var[1] + var[2]), shift / math.sqrt(var[1] + var[2])))


if __name__ == "__main__":
    main(*sys.argv[1:])
