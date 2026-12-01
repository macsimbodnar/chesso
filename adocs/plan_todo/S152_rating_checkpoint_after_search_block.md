id:         S152
goal:       the engine's absolute rating is re-measured once, near the 3000 mark, and it carries both time controls so the number it returns can be read
accepts:    one `rating.sh` run when the pending order is close to exhausted and a
            3000 claim is in reach -- **not** at a block boundary, DEC-108 -- with the
            solved rating and the anchor spread both reported and compared against
            S088's 2559 +/- 25 and its 121.8 Elo spread and S240's 2766 and its 94.1;
            **the 3000 claim is read as the anchor-mean point estimate at
            `rating.sh`'s standing control, 10+0.2, with its interval and the second
            control's reading reported beside it, not as the interval's lower bound
            (DEC-258)**; the manifest includes S264's anchors above 2850; the run's resolution is stated
            before it is read, because +/- 25 plus the family spread means it detects
            drift above roughly 50 Elo and nothing smaller; the same gauntlet is played
            at a second control near the rating list's own, which is S128's question
            folded in here by DEC-108, and the two anchor spreads are reported side by
            side so scale compression is separated from engine drift rather than
            assumed either way; whatever it returns is recorded, including "inside the
            forecast band", which is the expected outcome and a valid one; both runs
            are detached with a terminal marker and a self-terminating watcher
touches:    rating.sh, adocs/data/, adocs/specs.md, adocs/plan.md
excludes:   changing the reference manifest or the rating procedure, which S087 and
            S088 fixed; any conclusion about an individual patch, which a gauntlet
            cannot attribute
decisions:  DEC-019, DEC-020, DEC-072, DEC-074, DEC-077, DEC-108, DEC-258, DEC-366, DEC-369, DEC-370, DEC-371, DEC-372, DEC-374
closes:     2026-08-21_adversarial-F04
blocks:
paused_by:
done:

## Amended 2026-10-08, DEC-258

The owner fixed the claim standard before any result exists: the mark is met
when the gauntlet's anchor-mean point estimate at `rating.sh`'s standing
control reads 3000 or more. The interval, the anchor spread and the second
control are reported beside it and qualify the claim; they do not move the
bar. S264 installs the anchors this run needs and recomputes its cost with
the larger manifest. S267's drift gate sits before S126, so this run is
reached only if that gate passed or the owner ruled past it.

## Amended 2026-12-01, DEC-366, DEC-369, DEC-370 and DEC-372: what S267's reading leaves this step

Written by S344 (`2026-12-01_plan_adversarial-F11`). No `accepts:` line is rewritten; this section says which
clauses no longer hold as written and what holds instead.

**Still the claim.** S267 read the anchor mean R 3043.08 with h 29.78 over six anchors at 10+0.2
(`adocs/data/S267_gauntlet_reading.txt`): DEC-366 (3)'s outcome (a), and a dated reading at the standing control
that is expressly not the claim, which stays this step's (DEC-366, DEC-369 (6), DEC-372). DEC-258 (1)'s bar does not
move: the claim is this step's anchor-mean point estimate at 10+0.2, with its interval and the second control
reported beside it.

**When, and on which engine.** Replaces the accepts' "when the pending order is close to exhausted and a 3000 claim
is in reach". The 2026-10-08 section's condition on S267's gate is met: it passed, G +334.88 +/- 18.89 against 232.
DEC-372 (3) puts this step on the machine directly behind S126 -- "S152's claim on the refit engine at both
controls" -- and ahead of S127 while the network is parked, so the order is not close to exhausted when it runs.
DEC-108's "once" now reads as three readings: S240's, S267's and this one (DEC-366's consequences). The engine is
the tree S126 leaves: its paste on H1. On S126's H0 or no verdict nothing lands (DEC-371 (10)), and DEC-374 (1)
rules that this step then runs next on the engine at HEAD, after S126's own 32+0.32 estimate, at both controls,
without waiting for S127 or another strength step.

**The anchors.** Qualifies `excludes:` "changing the reference manifest or the rating procedure". The manifest is
S264's seven, as `adocs/data/S264_anchors.md` holds it. Until the owner rules on Stash v21.0 (below), DEC-370's rule
stands for any gauntlet (DEC-372 (6)), so for both of this step's controls: Stash v21.0 within DEC-075's 1.0 % and no
other breach, the seven-anchor reading; `rating.sh` void on the forfeit rate, Stash v21.0 the only engine over
1.0 % and no other clause of the abort rule firing, the reading taken over the six other anchors -- its 668 games
removed from the PGN, the sweep issued by hand in `S088_solve.sh`'s form (`adocs/data/S267_gauntlet_solve.sh` is
S267's), R the mean of the six solves, h with t at 5, and the record saying six anchors wherever R appears; any
other breach, void and restart from zero. DEC-370 was written for 10+0.2, and the five runs its context lists are
all at 10+0.2: Stash v21.0's forfeit rate at the second control has not been read.

**Asked of the owner on 2026-12-01, not ruled (DEC-372 (6)): does Stash v21.0 stay in the anchor set?** *Why:* in
five gauntlets at 10+0.2 it lost on time 3, 5, 3, 9 and 10 of its 668 games, every other anchor 0 -- 0.45 to
1.50 %, two of five runs over DEC-075's 1.0 % -- each forfeit a hang in its own process, DEC-076's kind (DEC-370);
the anchor set is outside this step's own scope (`excludes:`), so no implementer can settle it.
- *Drop it, and add a replacement near 2700 when the set is next extended* (the coordinator's recommendation).
  Changes: this step reads six anchors, unless a replacement is installed first, which is a manifest change and a
  step of S264's kind. Costs: none in machine time; 668 games fewer a control, about 30 minutes at 10+0.2 (the cost
  section below). Risks: R over six is not the seven-anchor quantity, and h is about 13 % wider at an equal spread
  (DEC-370 (2)). Unmeasured: the engine against an anchor near 2700, until a replacement is in.
- *Keep it under DEC-370's rule.* Changes: nothing. Costs: its 668 games a control are played either way and read
  nowhere when the run falls back. Risks: the anchor count is not known before a run; at its pooled rate a run
  falls back about one time in four, and at the rate of S267's first run 79 % of the time (DEC-370). Unmeasured:
  its rate at the second control.
- *Raise its forfeit limit.* Changes: DEC-075's abort rule, for one anchor. Costs: none in machine time. Risks:
  the hang's free points enter R (DEC-370's Why; in S267's second gauntlet 10 of chesso's 585.5 points against it
  came from forfeits). Unmeasured: nothing new.
- The recommendation's reason, from DEC-370's Why: leaving the anchor out lets none of the hang's points into R,
  and a dropped anchor voids no run.

**How R and h are read.** `rating.sh` prints one ordo solve per anchor and neither an anchor mean nor an interval
(DEC-369's context). DEC-369 (1) defined R as the plain mean of the solves and h as t(0.975, n-1) s / sqrt(n) for
S267's reading, and S267's reader, `adocs/data/S267_gauntlet_reading.py`, prints both with DEC-366 (2)'s qualifiers:
the per-anchor line, the fitted line's value at 3000 and the mean over the anchors within 200 of the mark. R and h
reach this step through the anchors paragraph above: DEC-372 (6) carries DEC-370's rule to any gauntlet until the
owner rules, and DEC-370 (1) and (2) read R and h as DEC-369 (1) has them, over seven solves or six. So the
accepts' "its interval" is DEC-369 (1)'s h. No decision applies DEC-366 (2)'s qualifiers, the fitted line and the
near-mark mean, to this step; whether it reports them is its pre-registration's to state. The list's ratings:
DEC-369 (2) solved S267's anchors against the list as computed on the day, fetched before the first game by the
reading script's own plain request. `rating.sh` fetches after the games, through a request that names the project, until S355 lands, and
DEC-369's consequences say the script's fetch stands in until then.

**The second control** is not chosen, and no decision chooses it. S267's 32+0.32 run on the drift's pair read
1.055 +/- 0.047 of the 8+0.08 nElo, recorded for this step's second control and entering no outcome; it is
self-play, not a gauntlet.

**The price.** Beside the cost section below: S267's second gauntlet played the same 4676 games at 10+0.2 in
3 h 10 m 55 s, about 1470 games an hour against the 1349 measured there. S347's record, section (4), prices this step
at 10.1 / 13.6 / 31.6 machine-hours (low, middle, high): the 10+0.2 gauntlet at 3.18 h, the second control from this
file's own table, unmeasured -- 20+0.4 6.9 h, 30+0.6 10.4 h, 120+1 28.4 h.

**The network.** DEC-179 un-parks S029 "by a decision taken when S152 reads the mark, not before". DEC-372 (2) has
put that timing to the owner, restated whole in S029's file; until the owner rules, DEC-179 stands and nothing in
this step changes.

## Cost with S264's manifest (written by S264, 2026-10-13)

S264 adds Weiss 1.1 (2987) and Stash v30.0 (3153), so the gauntlet has seven
pairings. `rating.sh` plays 334 rounds, 668 games, per pairing:

    games = 668 x P                  P = pairings = 7  ->  4676 games
    hours = 668 x P / G              G = games an hour at the control played

**G at 10+0.2 is measured: 1349 games an hour.** S240's valid run 2 played
3340 games in 2 h 28 m 31 s (fastchess's own total time) on this machine at
concurrency 12, hash 128. Run 1 took 2 h 30 m 45 s but was void and shared
the machine for its first hour, so it is not the reference. That is **29 m 42 s
a pairing**, and the standing control's gauntlet is **4676 games, about 3 h
28 m** -- against 2 h 29 m for S240's five anchors. One added pairing is about
30 minutes at 10+0.2.

**G at the second control is not measured, and is estimated by scaling.**
Throughput falls about in proportion to the control: the harness's own
self-play read 2110 games an hour at 8+0.08 and 534 to 545 at 32+0.32, a
factor 3.87 to 3.95 for a control four times as long. So at a control `k`
times the length of 10+0.2 -- `k = (base + 60 x inc) / 22` when the two do
not scale together, the nominal clock a side gets over 60 moves -- the
second gauntlet costs about `3.47 x k` hours and the pair `3.47 x (1 + k)`:

| second control | k | second gauntlet | both |
|---|---|---|---|
| 20+0.4 | 2 | 6.9 h | 10.4 h |
| 30+0.6 | 3 | 10.4 h | 13.9 h |
| 40+0.4 | 2.91 | 10.1 h | 13.5 h |
| 60+0.6 | 4.36 | 15.1 h | 18.6 h |
| 120+1, the list's nominal | 8.18 | 28.4 h | 31.8 h |

The 10+0.2 gauntlet is under DEC-155's four hours and starts when it is
ready; every second control above is a night run, and the last is two. The
second control's games-an-hour is re-read from the first 1000 games of its
own run before its finish time is promised. The anchors near chesso's
strength may lengthen games a little (fewer early adjudications). S264's
smoke run, 600 games against Leorik 2.4 and the two new anchors at 10+0.2,
read **1299 games an hour**: 1663 s from its start stamp to `report.txt`'s
last write (fastchess's own total, 27 m 42 s, agrees), 3.7 % under 1349 and
inside a run more than seven times shorter. At 1299 the standing control's
gauntlet is 3 h 36 m; budget 3 h 30 m to 3 h 40 m.

## Why five hours is the right price -- and why not yet

The plan's own budget is "roughly 75 to 110 machine-hours" and S088's run cost
5 h 02 m 49 s, so this is about 5 %. What it buys is the only check that the
summed per-patch deltas are the engine's strength. The plan already takes "a
fifth off for interaction", which is an estimate nothing measures, and DEC-020
is the case where an unattributed run reported +301 Elo and meant nothing.

**Deferred to near the goal by the owner, DEC-108, 2026-08-23.** The argument
this step was written on -- that 45 to 55 verdicts should not accumulate without
an end-to-end check -- is not withdrawn and is why the step is deferred rather
than retired. What the owner decided is that the checkpoint is not worth five
hours *at the block boundary*: it buys information and no strength, and no
result it could return would change the pending order, which was itself set by
an adversarial review against the published record. So the check is owed once,
before the 3000 claim, and not twice.

Two things follow and they are the reason this file is not just moved. **S128 is
folded in**, its substance carried below rather than lost with its file, because
its question is a property of how the final number is read and answering it on
the *current* engine and then again on the final one is the same night twice.
And **the estimate stays an estimate**:
asked on 2026-08-23, the honest answer was 2600 to 2650 -- the kept positive
point estimates sum to about +90, DEC-063's own correction factor (S068's pooled
estimate falling from +12.18 to +5.02) cuts that to about +49, and S104's
+18.22 % is unpriced because what a ply is worth here has never been measured.
None of that may be written into `specs.md` as the engine's rating. 2559 +/-25
soft is the last measured number until this step runs.

## What S128 carried in, folded here by DEC-108

S128 was "the gauntlet is replayed at a time control near the rating list's own,
to test whether the anchor spread is scale compression from 10+0.2". Its file is
gone and its id is not reused; this section is the substance, and the second
control in the `accepts:` above is the step it asked for.

**The number the whole plan is measured against is soft, and the control is the
named suspect.** `specs.md` carries 2559, 95 % +/-25, and calls it soft because
the references disagree internally by **121.8 Elo over five**, and **64.7 with
Leorik 2.1 dropped** -- against the 30 the procedure allows, so there is no
single dissenter to discard. S088 was written on "a third family can arbitrate a
disagreement between two"; a third family did not close the spread, it took it
from 83.1 over four anchors to 121.8 over five.

**DEC-077 is what makes the control the suspect rather than one misrated
engine.** The solved rating rises monotonically with the anchor's own rating and
flattens at the top, and across a CCRL span of 440 Elo the measured differences
span 375.3 -- a ratio of **0.853**. That is scale compression. Chesso is rated at
10+0.2 against a list played at 120+1, a twelvefold difference in base time, and
the surveyed record is explicit that Elo per doubling of time falls as the
control lengthens, so a short-control gauntlet compresses exactly the way the
measurement compresses. DEC-077 named the control as the leading candidate and
said attacking it was nobody's step. It is this one's.

Three requirements come from S128's own `accepts:` and are kept: the second
control is **materially closer to the list's 2 min plus 1 s than 10+0.2 is**, and
its cost is recorded before it is committed to; the **anchor spread** is reported
alongside the solved rating for both controls and compared against 121.8 and
against the 30 the procedure allows; and the reference manifest names the version
each result was played against. "The spread did not move" falsifies the
compression hypothesis and is a valid, recorded outcome. Its decisions were
DEC-074, DEC-077 and DEC-072 -- DEC-074 in particular leaves re-running the
gauntlet to the owner's judgement rather than to a threshold, which is the rule
DEC-108 has just exercised.

The reference set is out of scope here as it was there: DEC-077 says no reference
set fixes this.