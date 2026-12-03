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
touches:    rating.sh, adocs/data/, adocs/specs.md, adocs/plan.md, references.tsv (the manifest step, the coordinator's), DEV_MANUAL.md, adocs/data/README.md, tests/CMakeLists.txt (the readers' self-tests)
excludes:   changing the reference manifest or the rating procedure, which S087 and
            S088 fixed; any conclusion about an individual patch, which a gauntlet
            cannot attribute
decisions:  DEC-019, DEC-020, DEC-072, DEC-074, DEC-077, DEC-108, DEC-258, DEC-366, DEC-369, DEC-370, DEC-371, DEC-372, DEC-374, DEC-377, DEC-378, DEC-382, DEC-383
closes:     2026-08-21_adversarial-F04, 2026-12-03_claim-F01, 2026-12-03_claim-F04, 2026-12-03_claim-F05
blocks:
paused_by:
author:     Opus 5.5 subagents, briefed by the coordinator (DEC-185); the coordinator holds the runs
done:       2026-12-03 07:46 -- the claim read and recorded: met by DEC-258 (1) (R 3034.87 >= 3000 at 10+0.2); not certain by DEC-385 (R - h 2997.55 at 10+0.2, 3017.41 at 30+0.6), S375 decides. 6012 games of 0178dd8 at 10+0.2, Hash 128, against nine anchors from seven families on the list computed 2026-11-28: h 37.32 (t at 8), spread 140.9, sd 48.55; the second control at 30+0.6 R 3043.94, h 26.53, spread 119.9, paired second minus claim +9.08 +/- 23.57. Both censuses STANDS (259 and 781 blocks, gaps 60.1 s at most, every block the run's PID); time forfeits 0 and 1 (Puffin 5.0, 0.15 %); no termination outside the three and no broken-instrument line in either. Probes: FabChess 1.16, Nawito 22.07 and Puffin 5.0 admitted, Amoeba 3.4 and Supernova 2.4 rejected (A1); Stash v21.0 out. Compared with S088 2559 (spread 121.8), S240 2766 (94.1), S267 3043.08 (h 29.78, six anchors), none like for like. tools/trim_console.py drops and counts fastchess's Illegal PV move block (DEC-386; test red 3 of 15, then 15/15): record reports 1491255 and 1456966 bytes, the runs' own 17112295 and 16522723 archived. Review 2026-12-03_claim: F01, F04, F05 closed here, F02 -> S376, F03 -> S377. Records adocs/data/S152_*; archive chesso_S152_claim_2026-12-03.tar.xz (sha256 1e6b69eb...). Fast check: no wrong number and no code defect; three real and seven minor findings in the shared documents, fixed first (the phases' old numbering left in specs.md and plan.md, S376's landing order against S375's untracked script, DEC-385's owner label and its relation to DEC-382 (7), S378 filed for the tuner driver's engines). The fast suite green in both builds and the format clean under tools/gate.sh; no src/ change, bench 4586026 unmoved. DEV_MANUAL.md updated, MANUAL.md checked, no change. Implemented by Opus subagents; the runs held, the shared documents written and the record committed by the coordinator.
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

## Prepared 2026-12-01 to 02, DEC-382: the extended anchor set, the probes, the second control and the pre-registration

Written by the preparation's implementing agent (Opus 5.5, briefed by the coordinator) while S369's SPRT held every
core (`.tuning/coord/NO_COMPILE` up): nothing compiled, no engine binary started, no game played. The coordinator's
rulings it rests on are DEC-382's (the claim played next on the engine as it then stands; the set extended; the
claim's rule untouched). **Amended the same night on the coordinator's fast check** (one high finding, three medium,
three low): the abort clause on another load became a census test fixed before any game; the probes no longer
contain chesso; the stopping rule was made symmetric; the record of when the selection rule was written was
corrected (next section); four uncovered cases got rules; the reader prints the claim's line first; two resolution
figures were corrected. Each change is in the section it belongs to.

### The selection rule (written at about 23:31 to 23:32 on 2026-12-01; the record corrected below)

**What happened, corrected on the fast check's finding 4.** The first version of this heading said "23:40" and that
no row had been filtered; the times are these. The rule below was appended to this file in one write, at about 23:31
to 23:32 CET, and not edited afterwards. No file records that write; the order of the agent's calls does: before it,
the brief's reading (S264's record, whose rejected table names PeSTO among "closed source or commercial: nothing to
build" and Texel, Inanis, CuckooChess, Crafty and others by rating), the saved page's structure (its header, its
first rows, which are 8CPU entries near 3800, and the seven incumbents' rows); after it, the first parse of the page
(`list_all.tsv`, 23:32:41), the four windows ranked by scratch scripts (23:32:53 to 23:33:15), the release pages and
the first download (PeSTO, 23:34:26). `S152_select.py` and the windows file in the tree (23:51:10 and 23:51:15) were
written after the hand selection to put its mechanical part in the tree; they reproduce the scratch ranking slot for
slot. So the rule was fixed before any window of the 2026-11-28 list was ranked or any candidate's release page read,
but not in ignorance of the list: S264's record had named some of the engines in these bands, PeSTO's lack of source
among them.

**Source.** The CCRL Blitz list computed 2026-11-28, the page S267's second gauntlet saved
(`.tuning/s267_gauntlet_20261201_070037/ccrl_list.html`, 2456305 bytes, sha256 `1711717d...`; the hand solve's copy
is the same bytes), read offline: each row through `tools/ccrl_rating.py`'s own `rows()` (tags stripped, cells in
order: name, Elo, +, -, score, average opponent, draws, games), the name cell's class read beside it (`oss`, `free`,
`comm`, `priv`, the list's own colour legend). Nothing fetched.

**The slots.** Stash v21.0 leaves (DEC-377 (3)); the set keeps Blunder 7.1.0, Leorik 2.1, Blunder 8.5.5, Leorik
2.4, Weiss 1.1 and Stash v30.0, four families. Four slots, each filled by one anchor or left empty:

| slot | what for | window, list Elo inclusive | centre |
|---|---|---|---|
| A | Stash v21.0's replacement, near 2700 | 2663 to 2763, Stash v21.0's 2713 +/- 50 | 2713 |
| B1 | an addition below the mark | 2850 to 2949 | 2900 |
| B2 | an addition at the mark | 2950 to 3049 | 3000 |
| B3 | an addition above the mark | 3050 to 3150 | 3100 |

B1 to B3 split "within about 150 of 3000" into thirds so the additions bracket the mark from below, at and above
instead of crowding one side: the fitted line's value at 3000 and the near-mark mean (DEC-366 (2)) both read better
from a band covered on both sides.

**R1, the entry.** A 1CPU entry (no `<n>CPU` suffix), its name ending ` 64-bit` (every incumbent's does; the 64-bit
build is what runs here), and its name with ` 64-bit` stripped unique on the list, because `tools/ccrl_rating.py`
takes the first row that matches and says nothing (S264's Zahak 7.1).

**R2, a firm rating.** The list's interval at +/-20 or tighter, both sides. The incumbents read +/-11 to +/-18; an
anchor's list error enters its solve one for one, and at +/-20 its standard error, about 10, stays well under the
between-anchor sd S267's six solves read (about 27, the methods study's section 7), so the anchor's own rating does
not set its solve's error. On this list +/-20 is about 700 games and above; the list's own bold mark, 300 games, is
implied.

**R3, the order inside a slot.** (a) A family not in the set before one that is (Blunder, Leorik, Stash, Weiss);
(b) the smaller list interval (the larger of + and -); (c) more games; (d) nearer the slot's centre.

**R4, one entry per family.** A family is an engine's name without its version; engines one author publishes under
two names are one family where the release pages say so. A slot's first choice and its reserves are distinct
families, and no first choice shares a family with another slot's first choice. Slots are filled in the order B2,
B3, B1, A -- their centres' distance from S267's R, 3043 -- so a family good for two slots goes to the nearer one.
Reserves of different slots may share a family; only one of them can ever be admitted.

**R5, the practical conditions**, checked in this order; a candidate failing one is passed over for the next in R3's
order and the reason recorded:

1. *Licence*: published with the release, and it lets the binary be run as a tool -- any OSI licence, or freeware
   terms that permit use. Running another engine's binary is a tool use (DEC-016); nothing of it enters the tree but
   its name, version, md5 and licence. **It stays, the coordinator's ruling** (running a binary whose terms are not
   stated is not something this project does), and what it costs is stated where it was applied: without it B2's
   first choice would be PeSTO 2.210 (2987 +/-8, 5232 games) in place of Amoeba 3.4 (3035 +/-10), and B3's SmarThink
   1.98 (3073 +/-8, 5194 games) in place of Protector 1.9.0 (3119 +/-8); B1 and A would not change.
2. *Runs here*: the author's own release binary for Linux x86-64 at a level this CPU executes (the i7-8700K has AVX2
   and BMI2, no AVX-512), linked against at most this machine's glibc; or a source release that builds with what is
   already installed (gcc 13, make, cmake; go 1.22.2 for a module with no external module) and fetches nothing while
   it builds -- no cargo crates, no submodule from elsewhere, no package manager. A neural network the engine needs
   is acceptable when it is embedded in the binary or published in the same release (S264's accepts (2)); its md5 is
   recorded with the binary. A JVM, .NET, Node, a newer libc or a newer toolchain is a dependency: dropped.
3. *UCI*.
4. *One search thread by default*: no `Threads` option, or its default 1. `rating.sh` sends no `Threads` and no
   per-engine option (DEC-068), so an engine that defaults higher would need a `rating.sh` change, which is outside
   this step (`excludes:`): dropped.
5. *Hash 128 accepted*: `rating.sh` sends `option.Hash=128` to every engine, so a `Hash` option with a maximum of 128
   or more. An engine without one is dropped ("an option an engine does not have is a way to lose a game to a
   protocol error", `rating.sh`).
6. *No known habit that voids a run* (DEC-076's lesson): a crash, hang or time-loss defect stated for that version
   in its own release notes or the list's notes, or a need for pondering, a book, tablebases or a network connection.
7. *Fetchable without naming the project*: a plain HTTPS download from the author's release page or repository.

4 and 5 are read from the engine's documentation now and confirmed from its `uci` answer at the probe; nothing is
started before the match ends. A slot with no candidate passing all seven stays empty, and the set grows by fewer.

### The candidates, the rule applied (2026-12-01 23:32 to 2026-12-02 00:20)

R1 to R3 are mechanical: they were applied first by scratch scripts (23:32:53 to 23:33:15) and then put in the tree
as `adocs/data/S152_select.py` (23:51), whose output `adocs/data/S152_ccrl_windows_2026-11-28.tsv` is the same
ranking: every row that passes R1 and R2 inside a window, ranked by R3, 102 rows in B2, 126 in B3, 106 in B1, 99 in
A. R4 and R5 were then checked by hand from 23:34, each slot in R3's order, from the
author's release page or repository (licence file, release assets, build files; no engine source read for how it
plays) until a first choice and two reserves passed. Every row checked and why it passed or was passed over is
`adocs/data/S152_candidates.tsv`; 52 rows were checked for 12 places.

| slot | place | candidate | list 2026-11-28 | games | family (author) | licence, as stated | release | Linux |
|---|---|---|---|---|---|---|---|---|
| B2 | first | Amoeba 3.4 | 3035 +/-10 | 3279 | Amoeba (Richard Delorme), D | GPL-3.0 | github.com/abulmo/amoeba, `v3.4` | the author's binary |
| B2 | reserve 1 | Puffin 5.0 | 2978 +/-11 | 2340 | Puffin (kurt1288), C# | GPL-3.0 | github.com/kurt1288/Puffin, `5.0` | the author's binary (self-contained) |
| B2 | reserve 2 | Sentinel 2.0 | 2986 +/-11 | 2269 | Sentinel (Daniel Samek), C++ | GPL-3.0 | github.com/DanSamek/Sentinel, `2.0` | the author's binary |
| B3 | first | Protector 1.9.0 | 3119 +/-8 | 4783 | Protector (Raimund Heid), C | GPL-3.0 | sourceforge.net/projects/protector, `Protector_1_9_0.zip` | built here (`make COMPILER=GCC`) |
| B3 | reserve 1 | Invictus r382 | 3131 +/-8 | 4543 | Invictus (Edsel Apostol), C++ | GPL-3.0 | github.com/ed-apostol/InvictusChess, `r382` | built here (cmake) |
| B3 | reserve 2 | FabChess 1.16 | 3053 +/-9 | 4349 | FabChess (Fabian von der Warth), Rust | BSD-3-Clause | github.com/fabianvdW/FabChess, `v1.16` | the author's binary |
| B1 | first | Asymptote 0.8 | 2941 +/-8 | 4773 | Asymptote (Maximilian Lupke), Rust | GPL-3.0 | github.com/malu/asymptote, `v0.8` | the author's binary (broadwell) |
| B1 | reserve 1 | Daydreamer 2.0.0-pre2 | 2899 +/-9 | 4316 | Daydreamer (Aaron Becker), Rust | Apache-2.0 (`Cargo.toml`) | github.com/AaronBecker/daydreamer, `2.0.0-pre2` | the author's binary |
| B1 | reserve 2 | MinkoChess 1.3 | 2873 +/-10 | 3450 | MinkoChess (Borko Boskovic), C++ | GPL-3.0 | sourceforge.net/projects/umko, `MinkoChess1_3.zip` | the author's static binary |
| A | first | Supernova 2.4 | 2679 +/-10 | 3586 | Supernova (Minkai Yang), C | MIT | github.com/MichaeltheCoder7/Supernova, `v2.4` | built here (`make linux`) |
| A | reserve 1 | Nawito 22.07 | 2743 +/-11 | 2668 | Nawito (Ernesto Torres), C | GPL-3.0 | github.com/etorresf/Nawito64Bit, `Nawito-22.07` | the author's binary |
| A | reserve 2 | Donna 4.1 | 2703 +/-11 | 2661 | Donna (Michael Dvorkin), Go | MIT | donnachess.github.io (`donna-4.1-linux-64`) | the author's binary |

Every one is a family new to the set, so R3 (a) never had to reach an incumbent family. The first choices put the
additions at 2941, 3035 and 3119 and the replacement at 2679: with the six incumbents the set would read 2388, 2567,
2662, 2679, 2829, 2941, 2987, 3035, 3119, 3153 -- ten rungs, eight families, six within 200 of the mark.

What decided the places, briefly (each row's evidence is in the TSV):

- **No licence, no admission (R5.1), four times**: PeSTO 2.210 (B2 rank 2) and SmarThink 1.98 (B3 rank 1) publish
  Linux binaries with no licence or terms anywhere -- both archives were fetched to read them (23:34:26 and
  23:39:02) -- and Cheers 1.0.0 (B2 16) and Apotheosis 4.0.1 (A 9) publish Linux binaries from repositories without
  a licence. The condition stays (the coordinator's ruling); without it the set would hold PeSTO 2.210 at 2987 and
  SmarThink 1.98 at 3073 in place of Amoeba 3.4 at 3035 and Protector 1.9.0 at 3119, with B2's reserves Amoeba and
  Cheers and B3's Protector and Invictus: two rungs moved by 48 and 46 Elo, list errors +/-8 against +/-10 and
  +/-8. That is what the condition costs.
- **Windows-only, or no Linux build found (R5.2)**: Deuterium, Naum, Gogobello, Deep iCE, Francesca, Ceibo, Shield,
  Arminius, Chronos; **Bobcat 8.0 (B2 rank 8) was the first choice until its source was read for its build**: the
  `v8.0` tag includes `windows.h` and `intrin.h` without a guard, so it does not build on Linux without porting
  (fetched; recorded). Bison 9.11 the same (`windows.h`).
- **The build fetches code (R5.2)**: Topple 0.8.1 (B2 7), whose CMakeLists pulls Catch2 and Fathom from GitHub at
  configure time.
- **No release of the rated version (R5.2)**: Hakkapeliitta TCEC v2 (a 2016 TCEC binary; the repository ends in
  2015), Vengeance 3.0.0 (a commit message, no tag), monty 1.0.0, Sturddle 0.99, Zurichess Neuchatel.
- **A dependency (R5.2)**: Pirarucu 3.3.5 (a JVM).
- **Not reachable without signing in, or gone (R5.7)**: Godel, Hannibal, Quazar, Gaviota, Fridolin (classic Google
  Sites answer a sign-in), Senpai 2.0 (its official download answers 404), DiscoCheck, Murka, Nemo, Spark, Pawny,
  Frenzee (pages or repositories gone).
- **Not UCI (R5.3)**: Crafty 25.6 and 25.3. **Commercial (R5.1)**: Rybka 4.1, Deep Junior, Zappa.
- **One family (R4)**: Invictus and Hannibal share Edsel Apostol; Hannibal was passed over on R5.7, so Invictus
  stands.

Read from documentation and option strings now, confirmed at each probe: Asymptote 0.8 `Threads` default 1, `Hash`
to 65536; Amoeba 3.4 prints its `Threads` and `Hash` defaults at run time; Supernova 2.4 `Threads` default 1, `Hash`
1 to 4096 (its README); Protector 1.9.0 not documented. No fetched binary holds an AVX-512 instruction (Amoeba,
Nawito and Asymptote disassembled; Asymptote's is the broadwell build); Puffin's code is compiled at run time.

### What was fetched (2026-12-01 23:34 to 2026-12-02 00:03, with `curl -A 'Mozilla/5.0'`, nothing run)

Under `/home/max/ws/chesso/.tuning/coord/S152/anchors/<name>/`: `download/` as fetched (execute bits removed),
`unpacked/` where a binary was read for its headers, and `MANIFEST.txt` (fetch time, record time, URL, file, size,
sha256). The first five fetches -- PeSTO 23:34:26, SmarThink 23:39:02, Protector 23:39:58, MinkoChess 23:43:32,
Bison 23:44:42, CET -- were recorded in their manifests at 23:47:13 with that time in the first column; the manifests
were rewritten on 2026-12-02 with each file's fetch time (its mtime, set by curl when the download completed) beside
the time it was recorded, every sha256 re-checked.
33 MB fetched, 19 MB more unpacked. The licence text is inside each archive at the path the table gives.

| name | file | bytes | sha256 | licence text | kind |
|---|---|---|---|---|---|
| Amoeba 3.4 (B2 first) | `amoeba-3.4-linux.tar.xz` | 432856 | `6d20f1a8...c242d3a7` | GPL-3.0, the repository's `LICENSE` | binary; `amoeba-3.4` md5 `e9e8bcbdddecfcde5009984e3abe4cf3` |
| | `amoeba-v3.4-source.tar.gz` | 54858 | `5c16f7e4...46045d7a8` | the same | source of the binary |
| Puffin 5.0 (B2 reserve 1) | `Puffin-5.0` | 17802702 | `9a7f906b...2145d82` | `Puffin-5.0/LICENSE` in the source | binary, md5 `1456f251e1ca8d0df7769e525c6aff78` |
| | `puffin-5.0-source.tar.gz` | 132584 | `18bc7d96...ac799081` | the same | source |
| Protector 1.9.0 (B3 first) | `Protector_1_9_0.zip` | 683459 | `a6fcf52c...4265a0c7` | `Copying.txt`, `Readme.txt` (GPL; the Nalimov files' own terms allow building Protector) | source and a Win64 binary |
| Invictus r382 (B3 reserve 1) | `invictus-r382.tar.gz` | 53012 | `416a5426...b0ac2bf8` | `LICENSE` | source |
| Asymptote 0.8 (B1 first) | `asymptote-v0.8-linux-64bit-broadwell.tar.gz` | 1554632 | `36618f78...d985aed148` | GPL-3.0, the repository's `LICENSE` | binary; `asymptote` md5 `20406818ed74e24be92237246cfbeabf` |
| | `asymptote-v0.8-source.tar.gz` | 73516 | `93b2b845...4fbc7b4` | the same | source |
| Daydreamer 2.0.0-pre2 (B1 reserve 1) | `daydreamer-2.0.0-pre2-x86_64-unknown-linux-gnu.tar.gz` | 344444 | `db0409d7...6b1fd79d` | `Cargo.toml` `license = "Apache-2.0"` | binary; md5 `bf3c0a5f9b9c14fb4402fcd57bd4d80d` |
| | `daydreamer-2.0.0-pre2-source.tar.gz` | 772240 | `ae13c617...b2a45563` | the same | source |
| MinkoChess 1.3 (B1 reserve 2) | `MinkoChess1_3.zip` | 2549289 | `cc901920...657e36c66` | `README`, `Copying.txt` | binary and source; `MinkoChess_1.3_x64` md5 `a0e36cd7e288a015c10beca5068f5a0d` |
| Supernova 2.4 (A first) | `supernova-v2.4.tar.gz` | 248815 | `febd02d5...af1c6ca6` | `LICENSE` (MIT; Fathom's own `LICENSE` beside it) | source |
| Nawito 22.07 (A reserve 1) | `nawito-22.07.tar.gz` | 1058125 | `9543f9cb...daa67ba08` | `GPL-LICENSE.txt` | binary at `Linux/`, md5 `8592e7d5a0cdd28e923ba459d68bc0a2` |
| fetched to read, not candidates | `bobcat-v8.0.tar.gz`, `tkl_PeSTOLin2.210.zip`, `smt198.zip`, `Bison_9.11.zip` | | in each `MANIFEST.txt` | | rejected above |

Not fetched (reserve 2 of a slot whose reserve 1 is fetched): Sentinel 2.0, FabChess 1.16, Donna 4.1. Toolchains
the builds need, checked with `command -v` only: gcc 13.3 and g++, make, cmake (all present); the static links need
`libc.a` and `libstdc++.a`, both present. Nothing to install.

### Install, after the match (the coordinator; `NO_COMPILE` gone)

Each binary goes under `/home/max/ws/engines/` beside the incumbents (DEC-069), each source build in its own
directory there as S264's were. The four first choices, about five minutes in all:

```bash
E=/home/max/ws/engines; A=/home/max/ws/chesso/.tuning/coord/S152/anchors
test -e /home/max/ws/chesso/.tuning/coord/NO_COMPILE && echo STOP
# B2 Amoeba 3.4 (binary)
install -m 755 $A/amoeba-3.4/unpacked/amoeba-3.4/amoeba-3.4 $E/amoeba-3.4.bin
# B3 Protector 1.9.0 (build: its Makefile's GCC branch, static, -flto; `all` would call `del`)
mkdir -p $E/protector-1.9.0 && unzip -q $A/protector-1.9.0/download/Protector_1_9_0.zip -d $E/protector-1.9.0 \
  && (cd $E/protector-1.9.0/src && make COMPILER=GCC protector) > $A/protector-1.9.0/build.log 2>&1 \
  && install -m 755 $E/protector-1.9.0/src/Protector $E/protector-1.9.0.bin
# B1 Asymptote 0.8 (binary, the broadwell build)
install -m 755 $A/asymptote-0.8/unpacked/asymptote $E/asymptote-0.8.bin
# A Supernova 2.4 (build: its Makefile's `linux` target, gcc -std=c99 -static -flto -Ofast)
mkdir -p $E/supernova-2.4 && tar -xzf $A/supernova-2.4/download/supernova-v2.4.tar.gz -C $E/supernova-2.4 --strip-components=1 \
  && (cd $E/supernova-2.4 && make linux) > $A/supernova-2.4/build.log 2>&1 \
  && install -m 755 $E/supernova-2.4/bin/Supernova_2.4_linux $E/supernova-2.4.bin
# each: md5 for the manifest, the name it answers, its options
for b in amoeba-3.4 protector-1.9.0 asymptote-0.8 supernova-2.4; do
  echo "== $b $(md5sum < $E/$b.bin | cut -d' ' -f1)"
  printf 'uci\nquit\n' | timeout -k 1 5 $E/$b.bin | grep -E '^(id name|option name (Hash|Threads) )'
done
```

A build that fails, or a binary that answers no `uciok` in 5 s, fails R5.2 or R5.3 there and then: the slot's reserve
1 is installed instead (Puffin `install -m 755 $A/puffin-5.0/download/Puffin-5.0 $E/puffin-5.0.bin`; Invictus
`mkdir -p $E/invictus-r382 && tar -xzf $A/invictus-r382/download/invictus-r382.tar.gz -C $E/invictus-r382
--strip-components=1 && cmake -S $E/invictus-r382 -B $E/invictus-r382/build -DCMAKE_BUILD_TYPE=Release && cmake
--build $E/invictus-r382/build -j12 && install -m 755 $E/invictus-r382/build/invictus $E/invictus-r382.bin`;
Daydreamer `tar -xzf $A/daydreamer-2.0.0-pre2/download/daydreamer-*-linux-gnu.tar.gz -C $A/daydreamer-2.0.0-pre2/unpacked
&& install -m 755 $A/daydreamer-2.0.0-pre2/unpacked/daydreamer $E/daydreamer-2.0.0-pre2.bin`; Nawito `install -m 755
$A/nawito-22.07/unpacked/Nawito64Bit-Nawito-22.07/Linux/Nawito-22.07-linux-x64 $E/nawito-22.07.bin`, without its
`Nawito.ini`, which names a book). A reserve 2 is fetched then, by the same `curl -A 'Mozilla/5.0'` into its own
directory with its `MANIFEST.txt`.

### The probes: the admission rule, written before any probe (2026-12-02; chesso taken out on the fast check)

**Chesso is not in a probe** (the coordinator's ruling on the fast check's finding 2). The first form of this section
played the candidate in `rating.sh --bracket` beside two bridges; in a gauntlet the candidate never meets the
bridges, so its "rating through a bridge" was the bridge's list rating plus chesso's result against the bridge minus
chesso's result against the candidate -- a test of how chesso scores against the candidate, which is exactly what
must not choose an anchor -- and `rating.sh` would have printed chesso's scores and ordo's table to the console, a
preview of R from every probe. That form is withdrawn, unplayed.

**The form.** `adocs/data/S152_reading.sh probe <id name> <binary> <list name>` plays the candidate against the two
bridges directly: fastchess under `rating.sh`'s own settings -- 10+0.2, Hash 128, `8moves_v3.pgn` drawn at random,
`rating.sh`'s adjudication line (the stage refuses if `rating.sh`'s has moved), concurrency 12 of 12, `-recover` --
as a gauntlet whose seed is the candidate, 100 rounds of two games against each bridge: **400 games, 200 a pairing,
about 19 minutes** at S264's 1299 games an hour, ceiling 3600 s. The bridges are Leorik 2.4 and Weiss 1.1, two
families with no forfeit in any run, one below the mark and one at it (Stash v30.0 is not a bridge: its family is the
one whose v21.0 hung). The stage asks the candidate its `id name`, writes its `uci` answer to `options.txt` and
`manifest.tsv` (candidate, bridge, bridge), takes the day's list, starts the thread sampler (`S152_probe.py sample`),
plays, and ends `S152-PROBE-RUN-DONE OK|INVALID <OUT>` or `S152-PROBE-RUN-FAILED`.

**The rule**, which `S152_probe.py`'s header states the same way; `S152_reading.sh read probe <OUT> <console>
<census>` applies it, the census first:

- **A0** the census stands: `S152_load_census.py` over the watcher's census reads `S152-LOAD: STANDS` (abort
  clause (4), below).
- **A1** the probe ends `S152-PROBE-RUN-DONE OK` (no crash, disconnect, stall or illegal move, no termination outside
  normal, adjudication and time forfeit, every engine within 1.0 %). A probe voided by a bridge is played again
  once; **a bridge that voids a probe twice is replaced by the next of Leorik 2.4, Weiss 1.1, Blunder 8.5.5,
  Leorik 2.1, Blunder 7.1.0 not already a bridge** (`probe ... <bridge> <bridge>`), and the probe played again.
- **A2** the candidate lost no game on time. A rate that passes DEC-075 in 400 games still voids a 668-game pairing
  about half the time at 1 % (Poisson 6.7, seven or more), which is Stash v21.0's lesson.
- **A3** it played 400 games, 200 against each bridge; its `uci` answer shows no `Threads` option or a default of 1,
  and a `Hash` option with a maximum of 128 or more, or one it prints at run time.
- **A4** no candidate process used more than 0.80 of a core over its own life (one search thread thinks on its own
  moves only and reads near 0.5; two read near 1.0).
- **A5** its rating solved from its games against the bridges -- `ordo -a <bridge's list rating> -A <bridge> -W -D`
  over the probe's PGN for each bridge in turn, the mean of the two solves -- lies within **100** of its own rating
  on the day's list.

**The error of A5, and what 100 is.** At 200 games a pairing near an even score one solve's game noise is near 21 Elo
(S267's Weiss 1.1 pairing read ordo95 22.7 at 668 games, 11.6 a solve, times the square root of 668 / 200); the mean
of two, near 15; the bridges' list errors (+/-11, +/-18) add about 5 and the candidate's own (+/-8 to +/-11) about 5:
about 17 in all, a 95 % half-width near 33, before any difference between this machine's conditions and the list's.
**"Within 100" is a gate against a broken or wrong binary, not a calibration: it admits a defect of 100 about half the
time**, and one of 50 nearly always. It is wide on purpose; it asks only whether the binary plays near the strength
the list gives that engine, against two other listed engines, here.

**A rejected candidate** is replaced by the slot's next reserve, installed and probed the same way; a slot whose three
all fail stays empty. **No probe figure changes the claim's timing, its engine or its anchors except through this
admission rule as written**: a probe's ratings are not read for anything else, and nothing in a probe measures chesso.

**Commands**, from `/home/max/ws/chesso`; `<id name>` is what the install's loop printed. Each probe on its own
command line, its watcher armed at once (the census must start with the run), its banner after:

```bash
adocs/data/S152_reading.sh check probe "<id name>" /home/max/ws/engines/amoeba-3.4.bin "Amoeba 3.4"   # S152-CHECK-OK probe
nohup setsid -w nice -n 10 adocs/data/S152_reading.sh probe "<id name>" /home/max/ws/engines/amoeba-3.4.bin "Amoeba 3.4" \
  > .tuning/s152_probe_amoeba.console 2>&1 & echo $!
# arm the watcher (below) on .tuning/s152_probe_amoeba.console with that PID, markers S152-PROBE-RUN-(DONE|FAILED),
# ceiling 3600, census .tuning/s152_probe_amoeba.census; then, once the console has its cwd line:
OUT=$(sed -n 's/^cwd         \([^ ]*\) .*/\1/p' .tuning/s152_probe_amoeba.console)
adocs/data/S152_reading.sh banner probe "$OUT" .tuning/s152_probe_amoeba.console          # S152-BANNER-OK probe
# after the marker, and before anything of the run is opened:
adocs/data/S152_reading.sh read probe "$OUT" .tuning/s152_probe_amoeba.console .tuning/s152_probe_amoeba.census
#   S152-LOAD: STANDS, then the clauses and S152-PROBE ADMIT|REJECT <id name>
# then the same with protector-1.9.0.bin "Protector 1.9.0", asymptote-0.8.bin "Asymptote 0.8",
# supernova-2.4.bin "Supernova 2.4", one at a time
```

**Each probe: 400 games, about 19 minutes, 21 with the start; the four first choices about 1 h 25 m, and each reserve
needed 21 minutes more (4 h 10 m if all eight were).** Each is under four hours and starts when it is ready (DEC-155).

**After the probes, the manifest step (the coordinator's; a step of S264's kind, DEC-382 (2)).** `references.tsv`:
Stash v21.0's row removed and each admitted anchor's row added in S264's form, its header paragraph saying how each
was built, under `/home/max/ws/engines/`:

```
<id name>	/home/max/ws/engines/amoeba-3.4.bin	Amoeba 3.4	https://github.com/abulmo/amoeba/releases/tag/v3.4	v3.4	e9e8bcbdddecfcde5009984e3abe4cf3
<id name>	/home/max/ws/engines/protector-1.9.0.bin	Protector 1.9.0	https://sourceforge.net/projects/protector/files/Protector_1_9_0.zip	1.9.0	<md5 of the build>
<id name>	/home/max/ws/engines/asymptote-0.8.bin	Asymptote 0.8	https://github.com/malu/asymptote/releases/tag/v0.8	v0.8	20406818ed74e24be92237246cfbeabf
<id name>	/home/max/ws/engines/supernova-2.4.bin	Supernova 2.4	https://github.com/MichaeltheCoder7/Supernova/releases/tag/v2.4	v2.4	<md5 of the build>
```

and `DEV_MANUAL.md`'s "The set is seven rungs" paragraph and its Hash and Threads sentences re-read from the admitted
engines' `uci` answers; `rating.sh` itself does not change. That commit, with the second control ruled in
`S152_reading.sh`'s `second_tc` (below), is the last before the gauntlet.

### The second control, put to the coordinator in DEC-265's form (2026-12-02)

**Why it is asked.** The accepts require a second gauntlet "at a second control near the rating list's own", and S128's
three requirements stand (materially closer to the list's 2'+1" than 10+0.2 is, its cost recorded before it is
committed to, the two anchor spreads side by side). No decision chooses it. It trades machine hours against what the
reading can say, and a gauntlet cannot be resumed (fastchess drops a resumed tournament's statistics past two
engines), so its length is also the window the machine must stay on unbroken: a choice about the machine's nights,
not something the record settles. It must be ruled before the 10+0.2 gauntlet launches, because no commit may land
between that launch and the second run's end (DEC-369 (7)) and `second_tc` is in the committed script.

**The price.** P anchors after the probes, 6 to 10 (the six incumbents and the admitted). Hours from S267's second
gauntlet at 10+0.2 (4676 games in 3 h 10 m 55 s, 1470 games an hour) to S264's smoke (1299), scaled by k, the
nominal clock over 60 moves against 10+0.2's (the cost section's own rule; self-play fell 3.87 to 3.95 times for four
times the control):

| control | k | doublings past 10+0.2 / left to 120+1 | P 7 | P 8 | P 10 |
|---|---|---|---|---|---|
| 10+0.2, the claim | 1 | -- | 3.2 to 3.6 h | 3.6 to 4.1 h | 4.5 to 5.1 h |
| (a) 20+0.4 | 2 | 1.0 / 2.0 | 6.4 to 7.2 h | 7.3 to 8.2 h | 9.1 to 10.3 h |
| (b) 30+0.6 | 3 | 1.6 / 1.4 | 9.5 to 10.8 h | 10.9 to 12.3 h | 13.6 to 15.4 h |
| (c) 40+0.4 | 2.91 | 1.5 / 1.5 | 9.3 to 10.5 h | 10.6 to 12.0 h | 13.2 to 15.0 h |
| (d) 60+0.6 | 4.36 | 2.1 / 0.9 | 13.9 to 15.7 h | 15.9 to 18.0 h | 19.8 to 22.4 h |
| (e) 120+1, the list's nominal | 8.18 | 3.0 / 0 | 26.0 to 29.5 h | 29.7 to 33.7 h | 37.2 to 42.1 h |

**CCRL Blitz's own control is 2'+1" "equivalent ... on an Intel i7-4770K"** (the saved page's header): the list scales
its clock to a reference core. Here a game shares six physical cores with eleven others at concurrency 12, so the
equivalent of the list's control on this machine is 120+1 times the ratio of a 4770K core's speed to one of twelve
game slots' -- unmeasured; a bench at concurrency 12 would measure it. On any reading it is (e) or longer.

**What each can say, and not.** None moves the bar (DEC-258 (1)). Each reports R, h, the spread and the fitted slope
at its control beside the claim's, and over the anchors both read the paired difference per anchor (the reader's
`--beside`): with the anchors' own disagreement largely common to both controls, that difference reads to about
+/-18 at ten anchors (each solve's game noise near 18 at 668 games, S267's six ordo95 over 1.96, in each of the two
controls: 25 a difference, t at 9 over the square root of ten), where either R alone reads to about +/-20 -- the
pairing gains little over R alone, and the comparison is reported, never tested. It answers S128's question -- does the spread or the slope move with the clock (scale compression, DEC-077), or
not -- for the span it covers; "the spread did not move" is a valid, recorded outcome. (a) covers one doubling of the
three to the list's nominal; the effect per doubling is small (S267's 32+0.32 self-play read 1.055 +/- 0.047 of the
8+0.08 nElo for four times the clock), so one doubling may land inside the noise. (b) and (c) cover past half the
distance in doublings; (b) scales base and increment together, so its difference is the clock alone, where (c) also
changes the increment's share. (d) and (e) come nearest the list and cost a day or two of a machine that cannot stop.

**The forfeit risk, per anchor.** A longer clock gives each move more time, so margin overruns (S088's 149 to 1309 ms
at 10+0.2) grow rarer; a hang (DEC-076's kind) is a property of a position and the clock does not shorten it, and
Stash v21.0, the one anchor that hung, has left. Blunder 7.1.0 and 8.5.5, Leorik 2.1 and 2.4, Weiss 1.1 and Stash
v30.0 lost 0 of 668 on time in each of S267's two gauntlets; each new anchor is probed at 10+0.2 only, so its rate at
the second control is unmeasured until the run, and the void-anchor rule (below) covers one or two of them. A longer
run holds the same per-game rate over the same 668 games a pairing, so the risk per anchor does not grow with k; the
risk that the machine stops does.

**Recommendation: (b) 30+0.6.** It is past half the distance to the list's nominal in doublings for 1.5 times the
price of (a), its difference from the claim is the clock alone, and at ten anchors it is one long night launched in
the evening (DEC-377 (4)), 13.6 to 15.4 h with its ceiling at 110880 s. If the machine cannot be promised about 16 h
unbroken, (a) 20+0.4, which fits a night at any P. Not (d) or (e): a day or two unresumable for the last doubling.

### Pre-registration, 2026-12-02 (prepared by the implementing agent; nothing played)

Written before any probe or game. `adocs/data/S152_reading.sh` is the runner and its header carries the binding
parts; `adocs/data/S152_gauntlet_reading.py`, `S152_gauntlet_solve.sh` and `S152_probe.py` are the readers, their
self-checks run (below). The runs are launched by the coordinator from the main tree.

**What is played, in order.** (1) The probes, one per candidate, as above: each candidate against two bridges,
chesso absent, after S369's verdict. **No probe figure changes the claim's timing, its engine or its anchors except
through the admission rule as written.** (2) The manifest commit and `second_tc`'s ruling, the last commit. The claim
plays HEAD after S369's verdict -- HEAD with mop-up if S369 reads H1, HEAD otherwise (DEC-382 (1)). (3) **The claim**: `S152_reading.sh gauntlet`, `rating.sh` rated at
10+0.2, Hash 128, 334 rounds a pairing, 668 games each, on the extended `references.tsv` -- the six incumbents and the
admitted, P of 6 to 10, 668 P games -- with `chesso` the clean build of the pinned commit. At nine anchors, 6012 games,
it takes 4.1 to 4.6 hours at 1470 to 1299 games an hour, over DEC-155's four-hour line, and **it is played in the
day all the same: the night goes to the second control, the longer run, and nothing better waits for the machine
meanwhile** (the coordinator's ruling, DEC-383). (4) **The second control**:
`S152_reading.sh second <the claim's OUT>`, the same at `second_tc`, only after a claim run that `read` found valid
(the stage refuses an OUT without `S152_VALID.txt`, whose census does not stand, or which is not a 10+0.2 run); a
void claim run restarts from zero first. The pins -- `head`, `bench`, `cand_sha256`,
`manifest_sha256` -- live in `.tuning/coord/S152/pins.env`, which the coordinator writes after the last commit and the
clean build; every gauntlet stage refuses a HEAD, bench, binary or manifest that is not the pin.

**The list.** The claim is solved on the CCRL Blitz list as it stands on its launch day, fetched before the first game
by the script's own request (`curl` with its own client string, which names nobody; `tools/ccrl_rating.py` never
fetches, S355 being open) into `.tuning/coord/S152/list/ccrl_<date>.html`, reused the same day, validated (over 1 MB,
a "Computed on" line, every anchor present, two or more rated within 200 of 3000), and its "Computed on" date recorded.
The second control is solved on the claim's own page, copied from its OUT, so the two readings differ by the games
alone. Beside it, re-read and deciding nothing: R on the list computed 2026-11-28, the one the anchors were chosen on
(`S152_anchor_ratings_2026-11-28.tsv`, `--ratings`).

**R and h.** R is the plain mean of the per-anchor solves at 10+0.2 (S240's form, DEC-258 (1)); h = t(0.975, n-1) s /
sqrt(n) over the n solves (DEC-369 (1)). Printed beside R, every one deciding nothing: the per-anchor line (list
rating and error, games, chesso's score, solve, ordo95, distance from R), the spread, the fitted line's value at 3000
and 1 - slope, the mean over the anchors within 200 of the mark (DEC-366 (2)'s two qualifiers), and the
random-effects interval -- the inverse-variance mean, Cochran's Q and I-squared, the DerSimonian-Laird tau, the
random-effects mean and its Hartung-Knapp half-width (the methods study's section 7 and proposal 4; the reader's
self-test re-derives the study's figures on S267's six solves). **Resolution, stated before it is read**: S267's six
solves had a standard deviation of 28.4, which already holds both the anchors' disagreement (the study's tau, about
27) and each solve's game noise (about 18 a solve); at that sd h reads about 29 at six anchors, 26 at seven, 23 at
eight, 22 at nine and 20 at ten (t(0.975, n - 1) x 28 / sqrt(n)); a change of R smaller than that between two readings
is not shown. (The first version said "sd 31, the between-anchor 27 and a statistical 14", which counted the game
noise twice and put it too low; corrected on the fast check's finding 7.)
Fixed rounds, no SPRT bounds: DEC-143's worst case is the games themselves.

**The outcomes.**

- **R >= 3000 at 10+0.2: the mark is met (DEC-258 (1)).** The coordinator records it and puts the phase question to
  the owner with `adocs/past_the_mark_proposal.md`, its choices restated whole (DEC-372 (2), DEC-378 (2)); nothing of
  the network starts before the owner rules (DEC-378 (1)). S126 follows (DEC-382 (4)).
- **R < 3000: the mark is not met.** The hand-crafted work goes on with S126, then the order as `plan.md` has it.
- h, the interval, the spread, the qualifiers and the second control are reported beside R in either case and move
  neither outcome. The second control enters no outcome.

**The stopping rule, symmetric** (the coordinator's ruling on the fast check's finding 3). This reading stands for the
engine it is taken on, pass or miss. **A re-measurement after a miss is played only on an engine that differs from
this one by at least one change landed on an SPRT H1 (another commit, another bench), is pre-registered afresh, and
is read alone: never pooled with this run's games, never the better of two readings.** A pass is not re-measured to
confirm it. And because it is true: this claim is timed on S267's reading by DEC-366's design -- a reading at or above
the mark sends the plan to the claim, which is outcome (a) -- so the claim follows a reading that came out high; its
games are new, played on the engine as it stands after S369, and they are read alone, S267's never pooled with them.

**The abort rule, every run (probes, claim, second): void, and nothing read** -- (1) a crash, disconnect, stall or
illegal move (the harness voids itself); (2) time forfeits over 1.0 % of an engine's own games (`rating.sh` voids
itself, DEC-075), read under the void-anchor rule below for the two gauntlets and under A1 for a probe; (3) a banner
that is not the pin (`S152_reading.sh banner` prints `S152-BANNER-MISMATCH`; the run is stopped at once and relaunched
when the cause is fixed); (4) another load while it plays -- **decided by the census test below and by nothing else,
before anything that shows a result is opened**; (5) power lost, a hang, a reboot the owner did not command; (6) the
watcher's ceiling; (7) the owner's stop: a gauntlet restarts from zero. Nothing else stops a run, and none is stopped
on its figures.

**Abort clause (4) as a census** (the coordinator's ruling on the fast check's finding 1, high: S267 applied this
clause by judgement after its figures could be seen, and `rating.sh` tees every per-anchor solve to its report and
console before its marker, so a valid claim could have been voided at will once R was visible). Fixed now, before any
game:

- **What is logged.** The watcher appends, each minute, a census of every process -- pid, parent, start time, CPU time
  and the CPU time of the children it has reaped, `comm`, the start of the command line -- read from `/proc` by
  `adocs/data/S152_load_census.py log` (not `ps`, whose CPU time leaves out reaped children: a build is many short
  compilers whose time lands in `make`'s or `ninja`'s reaped total). About 30 ms of one core a minute.
- **What is the run's own.** By ancestry within each census: a process whose parents reach the run's PID (`$!` of the
  launch: the stage, `rating.sh`, fastchess, `tee`, the trimmer, every engine and the snapshot, the thread sampler) or
  the watcher's (its `bash`, `sleep`, `grep`, the logger). By ancestry and not by name, because a second fastchess is
  exactly what the clause is about. The kernel's threads (pid 2 and its children) and the daemons named in
  `S152_load_census.py`'s `DAEMONS` (fixed below from the baseline) are neither the run's nor foreign. Everything else
  is foreign, and its accrual is its CPU time plus its reaped children's since the run's first census block (all of
  it, if it started later), less the CPU of any run process it reaped (`systemd --user` reaps the run's root).
- **The test.** **VOID if and only if a foreign process accrues more than 240 CPU-seconds for each hour of the run (one
  hour at least) over the run, or more than 120 CPU-seconds inside any ten minutes of it**; otherwise STANDS. The numbers and the baseline they come from are in
  "The census thresholds" below. A census that starts more than two minutes after the run's first game, or has a gap
  of more than three minutes between blocks, is refused (`S152-LOAD: REFUSED`): the clause cannot then be tested and
  the run is void under (6).
- **When it is read.** First, by `S152_reading.sh read <run> <OUT> <console> <census>`, which prints only the
  census's verdict unless it is `S152-LOAD: STANDS`, and only then looks at the run's marker and reads it. The reader
  and the void-anchor solve both refuse a directory whose `S152_LOAD.txt` does not end `S152-LOAD: STANDS`. The
  run's `report.txt`, `console.txt` and ordo tables are not opened by hand before `read` has printed its verdict, and
  the watcher prints nothing of the console (`grep -q`). The same for the second control and for every probe.

**The census thresholds, fixed 2026-12-02 from a baseline taken under S369's match.** One block a minute for an hour,
00:26:34 to 01:26:39, 61 blocks, the match's tree as the run, while the coordinator's session and this agent worked
and the owner's terminal and a process viewer were open (`adocs/data/S152_load_baseline.txt`; the raw census,
1.3 MB, under `.tuning/coord/S152/census_baseline/` for the archive). Foreign CPU in that hour: the terminal
`ghostty` 43.1 CPU-s, the agent `claude` 36.7, `btop` 30.6, everything else under 1.1; the largest in any ten minutes
14.9 (`claude`). Hence **120 CPU-s in any ten minutes, about eight times the largest window** -- a fifth of one core
held for ten minutes, which a build at `-j12` crosses in about ten seconds, a single-threaded fit or test in two
minutes and a second match at once -- and **240 CPU-s per hour of the run, about 5.6 times the largest hour**: 1080
over a 4.5-hour claim, 3600 over a 15-hour second control. The daemons are the 41 system and desktop services the
baseline saw accrue CPU (`DAEMONS` in the script: `systemd`, `dbus-broker`, the `cosmic-*` desktop, `fwupd`,
`udisksd` and the like); user programs -- terminals, process viewers, agents, `synckeeper`, shells -- are foreign. The
baseline reads `S152-LOAD: STANDS` under them. The numbers change only by a decision, never after a census of S152's
has been read.

**The rule for an anchor that voids a run** (DEC-370 generalised to this set; written before any probe or game of S152, for
each control separately). `rating.sh` voids on the forfeit rate, and every breach is an anchor's forfeit rate over
1.0 % -- no clause (1) or (3) to (7) fires, no termination outside the three, chesso within the rate:

1. **At most two anchors over the rate, at least six anchors left, and at least two of those rated within 200 of 3000
   on the run's list**: the reading is taken over the anchors left. Every game of each over-rate anchor is removed
   from the PGN and the sweep `rating.sh` would have issued is issued over the rest by `S152_gauntlet_solve.sh <OUT>
   <dir> <engine> [<engine>]`, which checks each condition on the run's own files and refuses otherwise; R is the
   mean of the n solves left, h with t at n - 1, and the record says n anchors wherever R appears, lists every
   forfeit with the anchor's last reported score, depth and move time (`S267_forfeit_signatures.py`), and prints the
   side solve on each left-out anchor over the unfiltered PGN, contaminated and not R.
2. **Three or more anchors over the rate, fewer than six left, fewer than two near the mark, chesso over the rate, or
   any other breach**: void, restart from zero with the same manifest. A run whose third anchor forfeits is read as a
   machine or a harness at fault, not as anchors with habits.
3. Why six and two. Six is the count DEC-370 read S267's gauntlet over; below it h widens to about 35 at S267's
   spread (t at 4 is 2.78) and the set is smaller than the one any reading has stood on. Two is as many as the probes
   can have missed: each new anchor played 400 games at 10+0.2 without a forfeit, so a habit showing at 668 is
   plausible in one or two of them; a third over the rate says more about the machine or the harness than about
   anchors.
4. `read` applies this rule itself, after the census stands: on `RATING-RUN-DONE rated INVALID` it takes the engines
   `rating.sh` named over the rate, runs `S152_gauntlet_solve.sh` with them, and reads the result only if every
   condition held; it writes `S152_VALID.txt` with the basis. No hand chooses what is dropped.

**The cases the rules above did not cover, written now** (the fast check's finding 5):

- **An anchor that crashes, stalls or plays an illegal move in the claim's run** (or the second's): the run is void
  under (1) and restarts once from zero with the same manifest. If the same anchor does it again, it is dropped --
  a manifest commit that removes its row and nothing else, the pins rewritten, under the void-anchor rule's minimums
  (six left, two within 200 of the mark; else the reading is not taken and the coordinator decides) -- and the run
  restarts without it. **A third void of the claim, for any cause, stops for the coordinator.** That commit is the one
  exception to "no commit from the claim's launch": it lands between a void run and its restart, never during a run.
- **An anchor missing from, renamed on, or on more than one row of the list fetched on the day** (`tools/ccrl_rating.py`
  takes the first match silently; `S152_select.py --unique` counts them): found by the stage before the first game,
  which refuses and plays nothing. The anchor is dropped by the same kind of manifest commit under the same
  minimums, and nothing is played until the manifest and the list agree. The reader refuses the same on the run's
  saved page.
- **The dropping commit, corrected 2026-12-02 to what the code requires (DEC-383; the rule unchanged -- who is
  dropped, when, the minimums).** "Removes its row and nothing else" holds as written for the three anchors S152
  added. `S152_reading.sh` pins the six incumbents' rows (its `incumbents` list) and refuses a manifest without
  every one of them, so dropping an incumbent under either case above also removes it from that list, in the same
  commit, and nothing else.
- **`second` on a claim that did not end valid**: refused by the stage (no `S152_VALID.txt`, a census that does not
  stand, a run not at 10+0.2, other pins).
- **A probe voided twice by a bridge**: the next bridge of Leorik 2.4, Weiss 1.1, Blunder 8.5.5, Leorik 2.1,
  Blunder 7.1.0 not already a bridge, and the probe played again (the probes section).

**What enters `adocs/specs.md`** (DEC-369 (6)'s rule, applied to a claim): R with h, n, the spread, the per-anchor line
and the second control's R and spread, dated, worded as the claim's outcome, S267's 3043.1 kept as the reading this
one follows. Never: the fitted line's value, the near-mark mean, the random-effects figures, h_stat, any self-play
conversion. Drafted now, the figures filled from `adocs/data/S152_gauntlet_reading.txt`:

> **Measured strength, <date>: the 3000 mark is met. The anchor mean R over <n> anchors is <R> on the CCRL Blitz scale
> at 10+0.2, h +/- <h>, spread <spread>** (S152, DEC-258 (1), `adocs/data/S152_gauntlet_reading.txt`). <games> games of
> `<sha>` at 10+0.2, Hash 128, against <n> anchors from <f> families on the list computed <date>: <anchor (list)
> solve, for each>. The bar is the point estimate (DEC-258 (1)); h is t(0.975, <n-1>) s / sqrt(<n>) over the solves
> (DEC-369 (1)). Beside it and not moving it, the same gauntlet at <second_tc> reads <R2> over <n2> anchors, spread
> <spread2>. This is the claim; S267's reading of 2026-12-01 below is the history it follows.

> **Measured strength, <date>: the 3000 mark is not met. The anchor mean R over <n> anchors is <R> on the CCRL Blitz
> scale at 10+0.2, h +/- <h>, spread <spread>** (S152, DEC-258 (1), `adocs/data/S152_gauntlet_reading.txt`). <games>
> games of `<sha>` at 10+0.2, Hash 128, against <n> anchors from <f> families on the list computed <date>: <anchor
> (list) solve, for each>. h is t(0.975, <n-1>) s / sqrt(<n>) over the solves (DEC-369 (1)); the same gauntlet at
> <second_tc> reads <R2> over <n2> anchors, spread <spread2>, beside it. The mark stays the goal (DEC-071); the next
> measurement is a decision's (DEC-108). S267's reading of 2026-12-01 below is the history it follows.

**The record.** `adocs/data/S152_probe_<name>.txt` (each probe's `read` output, its command at the head);
`S152_gauntlet_reading.txt` (the claim's and the second's `read` outputs, each command at the head: the census
verdict, then the reader over the claim's valid directory with `--head`, `--ratings
adocs/data/S152_anchor_ratings_2026-11-28.tsv` and, for the second, `--beside`); `S152_gauntlet_report.txt` and
`S152_second_report.txt` (`rating.sh`'s trimmed reports); `S152_gauntlet_anchors.tsv`, `_forfeits.txt`,
`_preflight.txt`, `_LOAD.txt` and the second's; `S152_pins.txt`; the `references.tsv` change in its own commit.
**The archive (DEC-235)**: one `chesso_S152_claim_<date>.tar.xz` with a bare-name `.sha256`, holding every probe's and
gauntlet's directory, the consoles, the load logs and censuses, the pins and any void run's, built under `.tuning/`,
`xz -t` and `sha256sum -c` there, then moved in. No DEC-220 block: none is an SPRT. **No commit from the claim's
launch to the second control's end (DEC-369 (7))**, but the one manifest commit the restart rule above names; every
gauntlet stage refuses a HEAD that is not `head`. **Corrected 2026-12-02 (DEC-383): no tracked file is edited from
the claim's launch until the second control has launched** -- `S152_reading.sh` and `rating.sh` refuse a launch on
any tracked change (`git diff --quiet HEAD`), so a status edit made between the claim's end and the second's launch
would refuse the second. Status edits are made after the second control has launched, and stay uncommitted until
the record.

**Launch, watchers and the checklist.** Each launch on its own command line from `/home/max/ws/chesso`, the PID from
`$!`, and **the watcher armed at once**, before the banner check, so the census starts with the run:

```bash
nohup setsid -w nice -n 10 adocs/data/S152_reading.sh gauntlet > .tuning/s152_gauntlet.console 2>&1 & echo $!
nohup setsid -w nice -n 10 adocs/data/S152_reading.sh second <claim OUT> > .tuning/s152_second.console 2>&1 & echo $!
```

The watcher, one per run (the probes too), through `Monitor` with `persistent: true`, AGENTS.md's WATCHERS form with
four exits (either marker, the process gone, the ceiling) and the load and the census logged each minute; it prints
nothing of the console:

```bash
bash -c '
  end=$(($(date +%s)+CEILING))
  until grep -qE "MARKERS" "$1"; do
    if ! kill -0 "$2" 2>/dev/null; then grep -qE "MARKERS" "$1" && exit 0; exit 3; fi
    [ "$(date +%s)" -ge "$end" ] && exit 124
    echo "$(date +%FT%T) $(cut -d" " -f1-3 /proc/loadavg)" >> "$3"
    python3 -I /home/max/ws/chesso/adocs/data/S152_load_census.py log --out "$4" --run "$2" --watcher $$
    sleep 60
  done' _ /home/max/ws/chesso/.tuning/s152_RUN.console PID \
       /home/max/ws/chesso/.tuning/s152_RUN.load /home/max/ws/chesso/.tuning/s152_RUN.census
```

RUN, MARKERS and CEILING: a probe `probe_<name>`, `S152-PROBE-RUN-(DONE|FAILED)`, 3600; the claim `gauntlet`,
`RATING-RUN-(DONE|FAILED)`, twice its upper estimate, which `check gauntlet` prints (37025 s at ten anchors); the second
`second`, `RATING-RUN-(DONE|FAILED)`, twice its upper estimate, which `check second` prints (30+0.6 at ten anchors:
110880 s). The stage's own refusals print the same markers, so a refused launch ends its watcher at once.

From the last commit to the claim launched: (1) `git status --short` shows no tracked change; (2) `test -e
.tuning/coord/NO_COMPILE && echo STOP` prints nothing; `cmake --build build -j12`; (3) `build/src/chesso` answers `id
name Chesso <HEAD> native` and benches the expected total; (4) the pins: `mkdir -p .tuning/coord/S152 && printf '# S152
pins\nhead=%s\nbench=%s\ncand_sha256=%s\nmanifest_sha256=%s\n' "$(git rev-parse --short HEAD)" <bench> "$(sha256sum
build/src/chesso | cut -d' ' -f1)" "$(sha256sum references.tsv | cut -d' ' -f1)" > .tuning/coord/S152/pins.env`; (5)
`adocs/data/S152_reading.sh check gauntlet` ends `S152-CHECK-OK gauntlet`, having fetched the day's list and found each
anchor once on it; (6) `touch .tuning/coord/NO_COMPILE`; the load and `ps` show nothing else; (7) launch; (8) arm the
watcher at once; (9) once `$OUT/console.txt` has `Started game 1`: `adocs/data/S152_reading.sh banner gauntlet "$OUT"
.tuning/s152_gauntlet.console` ends `S152-BANNER-OK` (it reads the banner with `grep -q` and prints nothing of the
run), else stop the run. **After the marker, and before anything of the run is opened**: `adocs/data/S152_reading.sh
read gauntlet "$OUT" .tuning/s152_gauntlet.console .tuning/s152_gauntlet.census`, which prints the census's verdict,
then `S152-READ-VOID ...` or the reading and `S152_VALID.txt`. Then `check second "$OUT"`, launch, watcher, banner, and
`read second` the same way. After the last: `NO_COMPILE` removed, the record.

**Added after probe 3 and before any game of the claim (2026-12-02, DEC-383): no engine left over.** Before every
launch still to come -- the remaining probes, the claim and the second control -- this must print nothing:

```bash
ps -eo pid,args | awk '$2 ~ /^\/home\/max\/ws\/engines\// || $2 ~ /chesso$/ || $2 ~ /\/chesso-rated\./ || $2 ~ /(^|\/)fastchess$/'
```

and after any `INVALID` or `FAILED` marker the same check comes before anything else. A process it prints is ended
by its PID, never by name. Why: Supernova's probe ended with fastchess killed by a signal (exit 141), and ten of its
engines ran on, re-parented, at full CPU (item 10 of the rulings below). `rating.sh` plays chesso as its snapshot
`${TMPDIR:-/tmp}/chesso-rated.XXXXXX`, which `chesso$` alone does not match; the pattern names it, and fastchess.

**Added after probe 3 and before any game of the claim (2026-12-02, DEC-383): the count of every pairing.** A rule
written before any number of the claim exists. `read gauntlet` and `read second` read a run only if every pairing the
reader solves holds exactly 2 x rounds games, `rounds` as the run's own report states it (668 at 334), and the
report's opponents are `references.tsv`'s rows -- in a hand solve under the void-anchor rule, the run's opponents
less exactly the anchors the solve names. Otherwise `S152_gauntlet_reading.py` prints `REFUSED: <why>` and exits 1,
no `S152_VALID.txt` is written, and the run is void like any run `read` does not find valid. Why: the rated-OK path
checked the first game's banner and ordo against the PGN, never the count, so a fastchess that ended early with
exit 0 and no crash line would have been read on fewer games. Reading fastchess's source at the installed commit
(`daa3ea2`) shows no such path -- an interrupt exits 1, a signal kills it, and only a finished tournament or an
SPRT stop exits 0 -- and the check stands whether or not one exists.

**Open on the day, none reached by these runs unless said** (BUGS as scoped by DEC-171): `2026-12-01_adversarial`
F01 and F03 (S348, the SAN parser; fastchess reads the book itself), F04 (S350, the gate), F05 (S351, a `position`
with an unknown base; fastchess sends `startpos` or `fen`), F07 (S353, a fullmove number over 65535; no book line has
one), F08 (S354, tab-separated UCI tokens; fastchess sends spaces); `2026-12-01_tools_methods` F01 and F02 (S361,
`fastchess.sh`'s build identity; `rating.sh` checks its own, S349), F04 (S363, the harness's resume; a gauntlet
restarts from zero), F05 and F06 (S364, the SPSA driver), F09 (S365, the tuner), F12 (S366, the release script);
`2026-12-01_plan_adversarial-F12` (S345, tablebases); S355, the list's client string, which this script stands in for
by fetching the list itself; **S370, `rating.sh`'s `identify()` sending `uci` and `quit` at once** (found at the
install, DEC-383), which cannot move this reading: it can only refuse a run before its first game, and every anchor
in the manifest answers that form, or the run refuses before a game and nothing is read; **S371, the runs not ending
their engines when fastchess dies on a signal** (found at probe 3, DEC-383), which cannot move this reading either:
such a run is already void (`rating.sh` stops on fastchess's non-zero status and prints `RATING-RUN-FAILED`), and the
engines it leaves load the next run, which the pre-launch check above, the stage's load wait and the census catch
before or while it plays. **DEC-381's defect, won elementary endings drawn without adjudication, is S369's**: if
S369 reads H1 the claim plays the engine with mop-up; if not, the engine as it stands, and `rating.sh`'s two-sided
adjudication scores those endings as `fastchess.sh` does. The coordinator records which at launch.

### What the sections above no longer say as written (S344's form; no `accepts:` line rewritten)

- **"The anchors" (the 2026-12-01 amendment)**: "the manifest is S264's seven" and "until the owner rules on Stash
  v21.0, DEC-370's rule stands" are replaced. DEC-377 (3), standing as the coordinator's decision on delegation after
  DEC-378 (5), takes Stash v21.0 out when the set is next extended, and DEC-382 (2) extends it here; DEC-370's rule is
  generalised by the void-anchor rule above. The question "does Stash v21.0 stay" is answered by that decision; the
  owner may reverse it.
- **"When, and on which engine"**: replaced by DEC-382 (1) -- next after S369's verdict, on the engine then at HEAD,
  before S126 and not on the refit engine.
- **`excludes:` "changing the reference manifest"**: qualified. The manifest changes once, by the coordinator, between
  the probes and the claim (DEC-382 (2)), in its own commit; the rating procedure -- `rating.sh`, 668 games a pairing,
  10+0.2 -- does not change.
- **"The second control is not chosen"**: proposed above in DEC-265's form; the coordinator rules it before the claim.
- **"The price" and "Cost with S264's manifest"**: priced again above for 6 to 10 pairings at S267's measured 1470
  and S264's 1299 games an hour; seven pairings at 1349 is no longer the case.
- **"How R and h are read"**: unchanged for R and h; the random-effects interval and DEC-366 (2)'s two qualifiers are
  printed beside by this step's pre-registration, deciding nothing.
- **`touches:` and `decisions:`** are extended in place (they are not `accepts:`): `references.tsv` (the coordinator's
  manifest commit), `DEV_MANUAL.md`, `adocs/data/README.md` and `tests/CMakeLists.txt` (the readers' self-tests);
  DEC-377, DEC-378 and DEC-382, the last being recorded by the coordinator as this preparation is handed back.

### The scripts' self-checks, run on 2026-12-02 while the match played (no engine, no compiler, no network)

- `S152_load_census.py --self-test`: 0 failures -- a quiet run stands; a build (its compilers' time in `ninja`'s
  reaped total) and a second fastchess (foreign by ancestry, not by name) are VOID; the run's root reaped by
  `systemd` is credited back; a load before the run's first game is not counted; a census starting late or with a
  gap is refused; the fixed numbers are 120 and 240 and `systemd` is a daemon while `claude` is not. Over the baseline
  hour it reads `S152-LOAD: STANDS` (`S152_load_baseline.txt`). Registered as `test_s152_load_census`.
- `S152_reading.sh read` on fabricated runs (a report holding an R, never printed): a heavy census prints only
  `S152-LOAD: VOID make[400] 1500.0 over the run (limit 240)` and `S152-READ-VOID`; a standing census with no
  `RATING-RUN-DONE` line is void and reads nothing; a standing census on an invalid probe is void; a census starting
  16 minutes after the run is refused. `S152_LOAD.txt` never holds the R.
- `S152_gauntlet_reading.py --self-test`: 0 failures -- S267's six solves from its committed reading re-derive the
  record's R 3043.08 and h 29.78 and the methods study's Q 19.97 on 5, I-squared 75 %, tau 27.37, inverse-variance
  3040.33 +/- 12.27 and random-effects 3041.48 +/- 30.75; identities; the claim's line at the bar and above every
  qualifier; a fabricated seven-anchor run read end to end through S267's reader, a second control, the
  side-by-side; refusals of five anchors, another head, a `-dirty` candidate, a VOID census, no census, and an anchor
  on the list twice. Registered as `test_s152_gauntlet_reading`.
- `S152_probe.py --self-test`: 0 failures -- option parsing, the PGN's games, forfeits and pairings, A0 to A5 each
  failing alone, the boundary at exactly 100, a fabricated probe directory read end to end with ordo replaced by
  fixed tables, and refusals of a manifest naming chesso, games between the bridges and a missing sampler file.
  Registered as `test_s152_probe`.
- `S152_select.py --unique` on the saved page: Weiss 1.1, Amoeba 3.4 and Protector 1.9.0 once each (exit 0); `Zahak
  7.1` on two rows and an absent name refused (exit 1). Its default mode still reproduces the windows file.
- `S152_reading.sh`: `bash -n`; refusals of every malformed command line (`read` too), of `TC` in the environment, of a
  bridge outside the order and the same bridge twice, of an unfilled `second_tc` (filled as 10+0.2 too), of `second`
  on a claim directory that is missing, has no `S152_VALID.txt`, a VOID census, another control or no list page, of a
  missing pins file, and of a pins file malformed, with a key twice, an unknown key, a head that names no commit and
  another head. No stage was run past its checks.
- `S152_gauntlet_solve.sh`: `bash -n`; on fabricated run directories it refuses a missing or VOID census verdict, a
  short command line, three engines, one engine twice, a missing run directory, file or list page, an out directory
  under `adocs/` or not empty, an engine not in `references.tsv`, five anchors left of seven, a report whose opponents
  are not `references.tsv`'s, a termination outside the three, a crash line in the log, no engine over the rate, and
  an engine over the rate that is not the one named -- every refusal before `ordo` would run.
- `S152_probe.py sample` against a three-second `sleep` (no engine): it ends with the watched process.
- `tools/plan_prose_check.py --citations` and `--touches` on this file: 0 flagged.

**To smoke after the match** (each refuses or passes without a game unless said): `adocs/data/S152_reading.sh check
probe "<id name>" <binary> "<list name>"` for each first choice; one probe in full with its watcher and census (the
first real run of the new form) and `read probe` on it; after the manifest commit and the pins, `check gauntlet`;
`S152_gauntlet_solve.sh` on S267's second gauntlet, `.tuning/s267_gauntlet_20261201_070037`, with an `S152_LOAD.txt`
reading `S152-LOAD: STANDS` placed beside it by hand for the test only and `references.tsv` at S267's seven rows in a
scratch worktree at `81db9a3` -- it must reproduce `S267_gauntlet_reading.txt`'s six solves (`ordo -n 12` for about
ten seconds: not while a match plays); the reader on that directory.

### Installed and smoked, 2026-12-02 10:42 to 11:10 CET (an implementing agent; no probe played)

`NO_COMPILE` absent, load 0.0 to 0.4 before the smokes. Downloads re-checked against their `MANIFEST.txt` first.

**The install, by the Install section above.** Builds' logs at `.tuning/coord/S152/anchors/<name>/build.log`:

| slot | candidate | outcome | `/home/max/ws/engines/` | md5 | `id name` | Hash max / Threads default |
|---|---|---|---|---|---|---|
| B2 | Amoeba 3.4 | installed | `amoeba-3.4.bin` | `e9e8bcbdddecfcde5009984e3abe4cf3` | `Amoeba 3.4.l64p-l` | 1048576 / 1 |
| B3 | Protector 1.9.0 | **fails R5.2**: `make COMPILER=GCC protector` stops in `tablebase.c`, `pthread_spinlock_t` unknown under `-ansi`, which every GCC target of its Makefile carries | -- | | | |
| B3 | Invictus r382, reserve 1 | **fails R5.2**: the cmake build stops, `std::string` used without `<string>`, which gcc 13's library no longer pulls in | -- | | | |
| B3 | FabChess 1.16, reserve 2 | fetched 09:45:13Z (`FabChessv1.16BMI2`, static-pie, sha256 `7dca0dac...a246d8`; BSD-3-Clause, the tagged source's `LICENSE`), installed | `fabchess-1.16.bin` | `10bc9c9528bdfab60c68788df1902e51` | `FabChess v1.16 BMI2` | 131072 / 1 |
| B1 | Asymptote 0.8 | **no `uciok` to `printf 'uci\nquit\n'`**: it exits on `quit` before answering; with `quit` 0.05 s later it answers in full; 8 clean games under fastchess | `asymptote-0.8.bin` | `20406818ed74e24be92237246cfbeabf` | `Asymptote 0.8` | 65536 / 1 |
| B1 | Daydreamer 2.0.0-pre2, reserve 1 | the same (answers with `quit` 0.2 s later, not 0.05 s); and **disconnected** in one of 8 games under fastchess (abandoned at ply 163) | `daydreamer-2.0.0-pre2.bin` | `bf3c0a5f9b9c14fb4402fcd57bd4d80d` | `Daydreamer 2.0.0-pre2 (2.0.0-pre2-dirty-97e5c32)` | 65536 / no option |
| B1 | MinkoChess 1.3, reserve 2 | answers, but `option name SMP type spin default 12`: twelve search threads by default (R5.4's title); `OwnBook` and `Ponder` default true | `minkochess-1.3.bin` | `a0e36cd7e288a015c10beca5068f5a0d` | `MinkoChess 1.3 x64` | 10240 / no `Threads` |
| A | Supernova 2.4 | built (`make linux`), installed | `supernova-2.4.bin` | `493020ebcfc8870c20adefc6bd30c1f3` | `Supernova 2.4` | 4096 / 1 |

**B1 is put to the coordinator.** As the Install section's loop reads, all three fail and B1 stays empty. Asymptote's
failure is the form of the question, TOOLCHAIN's `quit`-before-answer trap: `rating.sh`'s `identify()` and this
script's `ask_id` send the same `uci` and `quit` at once, so with `rating.sh` as it stands every gauntlet would refuse
Asymptote before a game. `check probe` refuses it and Daydreamer the same way; the A3 parser reads `Threads` only, so
it passes MinkoChess (A4 would reject it).

**The smokes**, all under `.tuning/coord/S152/smoke/`:

- `S152_gauntlet_solve.sh` on S267's second gauntlet, leaving out Stash v21.0: the six solves and ordo95s and the
  side reading (3057.1, 31.4) exactly; the filtered PGN and the six ordo tables byte for byte those of
  `.tuning/coord/S267/record/solve_six/`; the reader over it, R 3043.08, h 29.78, Q 19.97, tau 27.37,
  random-effects 3041.48 +/- 30.75. A scratch tree, not a worktree: HEAD's script and tools (identical at
  `81db9a3`), `81db9a3`'s `references.tsv`, the run's files linked read-only, `S152_LOAD.txt` placed by hand.
- `check probe`: OK for Amoeba, FabChess, Supernova and MinkoChess; refused for Asymptote and Daydreamer (`id name`
  empty). `check gauntlet`: refused for the missing pins file, the real precondition. The day's list was fetched at
  10:48 (`.tuning/coord/S152/list/ccrl_2026-12-02.html`, computed November 28; only its CDN tokens differ from
  S267's page).
- The census: five live blocks over 240 s read `S152-LOAD: STANDS` (largest foreign accrual 6.8 CPU-s). The
  watcher form against fake consoles and `sleep` PIDs: the success and failure markers exit 0, the process's death
  3, the ceiling 124, each within one 60-s poll, its stdout empty.
- The probe path, 8 games a candidate (`probe_rounds` 2 in a scratch copy of the stage; not a probe, read for the
  harness only): Amoeba, FabChess and Supernova by the launch form with watcher, census, banner and `read probe`;
  Asymptote and Daydreamer by fastchess directly with the stage's arguments. No forfeit, no termination outside
  normal and adjudication, no harness line, but Daydreamer's disconnect.
- **A defect, fixed** (`S152_fix1`): the sampler watched the stage and wrote its `S152-THREADS` summary up to 20 s
  after the marker, so two of three `read probe` runs at the marker read A4 as "not sampled". It now watches
  fastchess and the stage waits for it before the marker (`census.txt` gains `sampler exited`); the re-smoke had the
  summary at the marker and read A4.
- Not fixed, a smoke's artifact: `ordo -D` did not converge on one 8-game PGN (the A5 solve spun until stopped);
  `-W` alone or no flag returned at once. A probe's 200 games a pairing are S267's form, which `-W -D` solved.

### Ruled on the install, 2026-12-02 (the coordinator on delegation, DEC-383), the probes and the manifest

1. **B1 stays empty.** The selection rule is applied as written ("the set grows by fewer"): the Install loop's test
   was fixed before the candidates were tried, and changing how a candidate is asked after seeing which ones fail is
   the freedom DEC-382 (7) removes. Asymptote 0.8 is not probed and not admitted; `rating.sh` is not touched before
   the claim.
2. **`rating.sh`'s `identify()` sending `uci` and `quit` at once** (the form TOOLCHAIN.md bans for `go`) is a tool
   defect not reachable in play: S370, a filler step, not started before this step's last run, and named among the
   pre-registration's open defects with why it cannot move this reading.
3. **B3 is FabChess 1.16, its reserve 2, the BMI2 build**, by the rule's own chain; its probe decides it. MinkoChess
   1.3's `SMP` is read as a threads option under R5.4. A finding, the rule unchanged: A3 and `check probe` read only
   an option named `Threads`, and the `SMP` default of 12 was caught by reading the option list, by neither of them;
   no candidate in play depends on it.
4. **The claim is played in the day** although nine anchors put it over DEC-155's four-hour line; the pre-registration
   says why where it states the estimate.
5. **The second control is 30+0.6** (DEC-382 (5)); `S152_reading.sh`'s `second_tc` holds it from the manifest commit.
6. **Installed under `/home/max/ws/engines/` and not in the manifest**, kept there because removal is the owner's:
   `amoeba-3.4.bin` (rejected by its probe, item 7), `supernova-2.4.bin` and its build tree `supernova-2.4/`
   (rejected by its probe, item 9), `asymptote-0.8.bin`, `daydreamer-2.0.0-pre2.bin`, `minkochess-1.3.bin`, the failed
   build trees `protector-1.9.0/` and `invictus-r382/`, and Stash v21.0's `stash-21.0.bin` and `stash-21.0/`.

7. **Amoeba 3.4 is rejected by A1, and B2 goes to its reserve 1, Puffin 5.0** (2978 on the list). Its probe ended
   `S152-PROBE-RUN-DONE INVALID`: fastchess logged 13 `Illegal move` warnings, every one Amoeba's and every one a
   promotion sent with an uppercase piece letter (`f2e1Q`, `f7f8Q`, `f7g8Q`, `e7e8Q`, `c2c1Q` and eight more), where
   `UCI.txt` writes a promotion in lowercase ("e7e8q (for promotion)"). 400 games are in the PGN; the census stood.
   The void is the candidate's own, not a bridge's, so it is not played again: A1 as written.
8. **A reader gap, the rule unchanged, no script change now.** For a probe the candidate itself voided, `read probe`
   prints `S152-READ-VOID` and its void's cause, and never `S152-PROBE REJECT`: it stops before `S152_probe.py`
   applies A0 to A5. A1 rejects such a candidate all the same. The verdict is read from the void's cause lines,
   which name the engine; a void a bridge caused reads the same way, and only the cause tells the two apart.
9. **Supernova 2.4 is rejected by A1, and slot A goes to its reserve 1, Nawito 22.07** (2743 on the list). Its probe
   ended `S152-PROBE-RUN-DONE INVALID` about two minutes in: 25 log lines of `Engine Supernova 2.4 disconnects` and
   `stalled / disconnected`, the first at 12:15:33 in game 17 against Leorik 2.4; 27 games in the PGN, 8 of them
   ended outside normal, adjudication and time forfeit; `fastchess exited 141`; the census stood; `read probe`
   printed `S152-READ-VOID` (item 8's gap). The candidate's own void, not played again. Beside it, as a fact: its
   8-game smoke at 11:02 the same morning was clean (fastchess exited 0, 8 games, no harness line, 0 forfeits).
10. **Engines left running after a void.** After Supernova's probe, with fastchess gone, ten engine processes of that
   probe ran on, re-parented, at full CPU: seven `Leorik-2.4.bin`, two `supernova-2.4.bin`, one `weiss-1.1.bin`,
   started 12:14:58 to 12:15:35; the one-minute load read 83.5 at 12:18:40. The coordinator found them by `ps`
   before the next launch and ended them by PID (TERM sufficed) at 12:18:55. The installs of Nawito 22.07 and Puffin
   5.0 (item 11), 12:17 to 12:18, ran beside them; no timed run was read under them (FabChess's probe ended at 12:14,
   before Supernova's began). The pre-launch check above is the rule taken from it.
11. **Installed 12:17 to 12:18, `check probe` OK for both:**
   - **Nawito 22.07**: the author's Linux binary `Nawito-22.07-linux-x64` (dynamically linked), without its
     `Nawito.ini`; md5 `8592e7d5a0cdd28e923ba459d68bc0a2`, `id name Nawito-22.07`. Its whole option list: `OwnBook`
     default false, `Book File` empty, `Hash` default 256 min 16 max 2048, `Clear Hash`, `UCI_AnalyseMode` default
     false; no `Threads` and no `Ponder` option. It answers `uci` and `quit` sent at once.
   - **Puffin 5.0**: md5 `1456f251e1ca8d0df7769e525c6aff78`, `id name Puffin 5.0`, `Hash` default 32 max 512,
     `Threads` default 1. The `uci` answer, with `quit` sent at once, took 0.411, 0.381 and 0.310 s, measured under
     item 10's load. One `strace -f -e trace=openat,mkdir,unlink,connect` run of `uci` and `quit`: no `connect` at
     all; writes only in `/tmp`, .NET's `clr-debug-pipe-<pid>-*` and `dotnet-diagnostic-<pid>-*-socket`, removed at
     its exit (`/tmp` the same before and after); beside itself it looked for `netcoredeps/` and
     `libcoreclrtraceptprovider.so`, both absent; no other file of its own, no settings file. The trace and the
     answers are under `.tuning/coord/S152/anchors/puffin-5.0/`.
12. **Two gaps found after probe 3, ruled before any game of the claim.** The count of every pairing is now checked
   by the reader, in `read gauntlet` and `read second` alike: the pre-registration's addition of the same date has
   the rule, and the reader's self-test has the cases, seen red before the change. Nothing ending fastchess's engines
   when fastchess dies on a signal is S371, a filler step not before this step's last run, covered meanwhile by the
   pre-launch check.
13. **Two anchors over the forfeit rate were read as one, fixed before the claim** (the coordinator's fast check of
   the manifest commit, medium). `tools/forfeit_report.py` prints every engine over the rate on one line,
   `FORFEIT-RATE-EXCEEDED: A, B`; `S152_reading.sh read` took the line as one engine and `S152_gauntlet_solve.sh`
   compared it whole, so item 1 of the void-anchor rule ("at most two anchors over the rate ... the reading is taken
   over the anchors left") voided a run with two. Both now split the line on ", " and refuse a manifest name that
   holds it; `forfeit_report.py` is unchanged. `tests/test_s152_void_anchor.sh` (`test_s152_void_anchor`) failed
   on the old scripts and passes on the new: two over the rate reach the solve, three void at the count. On real
   files, S267's second gauntlet with an eighth anchor added (a renamed copy of Blunder 8.5.5's 668 games, seven
   of them made time losses) now reads `S152-VALID void-anchor Clone X Stash v21.0`, R 3043.08 over S267's six;
   S267's own one-engine solve still reproduces its six solves, byte for byte.

The candidates table, the Install block and the probe commands above name Protector 1.9.0 and Asymptote 0.8 as first
choices; the install record and these rulings replace them: the probes are Amoeba 3.4 (B2, rejected), FabChess 1.16
(B3), Supernova 2.4 (A, rejected), Nawito 22.07 (A's reserve 1) and Puffin 5.0 (B2's reserve 1), in that order.

**The probes**, launched by the coordinator at `f405c31` one at a time, each read by `read probe` before anything of
it was opened; the records are `adocs/data/S152_probe_amoeba.txt`, `S152_probe_fabchess.txt`,
`S152_probe_supernova.txt`, `S152_probe_nawito.txt` and `S152_probe_puffin.txt`:

| slot | candidate | OUT under `.tuning/` | played | verdict |
|---|---|---|---|---|
| B2 | Amoeba 3.4 | `s152_probe_Amoeba_3.4.l64p_l_20261202_113152` | 11:31:52 to about 11:52 | **REJECT, A1**: `S152-READ-VOID` on the candidate's 13 illegal moves |
| B3 | FabChess 1.16 | `s152_probe_FabChess_v1.16_BMI2_20261202_115334` | 11:53:34 to about 12:14 | **ADMIT**: 0 forfeits, 400 games, 200 and 200, Threads 1, Hash max 131072, 0.545 of a core, solved 3030.4 against list 3053 (-22.6) |
| A | Supernova 2.4 | `s152_probe_Supernova_2.4_20261202_121458` | 12:14:55 to about 12:17 | **REJECT, A1**: `S152-READ-VOID` on 25 disconnect and stall lines naming Supernova |
| A | Nawito 22.07 | `s152_probe_Nawito_22.07_20261202_121912` | launched 12:19:20; the stage waited 195 s for the load (2.60 at its start), played 12:22:28 to about 12:41 | **ADMIT**: 0 forfeits, 400 games, 200 and 200, Threads absent, Hash max 2048, 0.527 of a core, solved 2753.3 against list 2743 (+10.3) |
| B2 | Puffin 5.0 | `s152_probe_Puffin_5.0_20261202_124146` | 12:41:47, no load wait, to about 13:01 | **ADMIT**: 0 forfeits, 400 games, 200 and 200, Threads 1, Hash max 512, 0.524 of a core, solved 3001.5 against list 2978 (+23.5) |

**The manifest commit** (DEC-382 (2), DEC-383): `references.tsv` loses Stash v21.0's row and gains the admitted
anchors' rows in list-rating order, its header saying how each was built or fetched; `DEV_MANUAL.md`'s set, its
cost of a rated run and its Hash and Threads sentences follow; `second_tc` is 30+0.6. The set it leaves: Blunder 7.1.0
(2388), Leorik 2.1 (2567), Blunder 8.5.5 (2662), Nawito 22.07 (2743), Leorik 2.4 (2829), Puffin 5.0 (2978), Weiss
1.1 (2987), FabChess 1.16 (3053), Stash v30.0 (3153) on the list computed 2026-11-28: nine anchors, seven families,
five within 200 of 3000. The pre-launch check printed nothing after each probe from Nawito's on, and Puffin left no
.NET file in `/tmp`.

### The claim's gauntlet, played and read 2026-12-02 (an implementing agent, written while the second control plays)

Written 2026-12-02 from 18:05 CET from the run's own files, the coordinator's reading and its notes. Nothing of the
second control was opened; no engine, build, test or match was run. Nothing is committed until the second control
has ended (DEC-369 (7)).

**What was played.** The claim, launched by the coordinator from the clean main tree at HEAD `0178dd8` ("Set S152's
anchors: Stash v21.0 out; Nawito, Puffin, FabChess in") at 13:36:16 CET by the launch line above, wrapper PID 3007043,
after the left-over-engine check printed nothing. The stage's preflight (`S152_gauntlet_preflight.txt`): every pin as
`.tuning/coord/S152/pins.env` holds it (`S152_pins.txt`, sha256 `26630d20...`); the candidate `build/src/chesso`, `id
name Chesso 0178dd8 native`, bench 4586026, sha256 `e2841017...`; the nine anchors each answering its name, md5s as
listed; `references.tsv` sha256 `ef4fb25e...`, 6012 games; the day's page, 2456305 bytes, md5 `0045f6aa...`, computed
November 28, 2026; fastchess alpha 1.8.1 `daa3ea2`, ordo 1.2.6; 12 cores, load 1.06 at launch, no wait; `rating.sh`
launched 13:36:23. `rating.sh` rated, 10+0.2, Hash 128, concurrency 12 of 12, 334 rounds, 668 games a pairing,
`8moves_v3.pgn`. The banner check printed `S152-BANNER-OK gauntlet ... head 0178dd8` at 13:36:31 (the coordinator's).
The watcher was the form above, markers `RATING-RUN-(DONE|FAILED)`, ceiling 33323 s (`check gauntlet` printed 33322
s); its census logged 259 blocks, 13:36:21 to 17:54:42 (`.tuning/s152_gauntlet.load`).

**When it ended.** fastchess's `Total Time: 04:18:49` for 6012 games, 1393.7 games an hour: inside the
pre-registration's 4.1 to 4.6 hours and 1299 to 1470 games an hour. `games.pgn` was last written at 17:55:14, and
`RATING-RUN-DONE rated OK /home/max/ws/chesso/.tuning/s152_gauntlet_20261202_133616` is the console's last line,
written at 17:55:25 (the file's modification time; the marker carries no clock), 4 h 19 m 09 s after the stage's
launch. The watcher exited 0 on the marker, and the left-over-engine check after it printed nothing (the
coordinator's).

**Read, census first, at 17:55:50 to 17:55:51** (the modification times of `S152_LOAD.txt` and `S152_VALID.txt`), before
anything of the run was opened, by

```bash
adocs/data/S152_reading.sh read gauntlet /home/max/ws/chesso/.tuning/s152_gauntlet_20261202_133616 \
  .tuning/s152_gauntlet.console .tuning/s152_gauntlet.census > .tuning/coord/S152/read_gauntlet.txt
```

exit 0: `S152-LOAD: STANDS`, then `S152_gauntlet_reading.py` over the run's directory with `--head 0178dd8` and
`--ratings adocs/data/S152_anchor_ratings_2026-11-28.tsv`. `S152_VALID.txt` reads `S152-VALID rated-ok` and the
directory. Every pairing held 668 games, 2 x 334, and the ordo tables and the PGN agree (the reader's checks). The
record is `adocs/data/S152_gauntlet_reading.txt`.

**The census: STANDS** (`adocs/data/S152_gauntlet_LOAD.txt`, the same read with `--detail` at 18:02). 259 blocks over
15500 s. The largest foreign accrual over the run: ghostty[2835] 181.5 CPU-s against 1033 (240 an hour). In any ten
minutes: ghostty[2835] 7.7 against 120. Over the run after it: btop 147.4, claude 66.9, synckeeper 4.1, rtkit-daemon
0.1.

**The harness's counts** (`S152_gauntlet_report.txt`, `S152_gauntlet_forfeits.txt`). Time forfeits: 0 of 668 for each
of the nine anchors, 0 of 6012 for chesso, against DEC-075's 1.0 %. Terminations: 5053 adjudication and 959 normal,
6012, none outside normal, adjudication and time forfeit. Log lines matching disconnect, stall, illegal move or crash:
0. The report counts those two over the run, not per anchor; both are 0, so they are 0 for every anchor. No abort
clause fired and no anchor was over the rate, so the void-anchor rule was not reached: the reading is over all nine.

Beside the counts, deciding nothing: fastchess printed 14787 `Warning; Illegal PV move` blocks, every one naming
`Nawito-22.07`, each with the `info` line, position and moves it was raised on (`fastchess.log` holds the same
14787), and 223 `Bestmove does not match beginning of last PV` warnings: Nawito-22.07 101, FabChess v1.16 BMI2 96,
Stash v30.0 24, Puffin 5.0 2. `rating.sh`'s pattern (`disconnect|stall|illegal move|crash`, case ignored) does not
match "Illegal PV move", and no game ended outside normal and adjudication. Nawito's probe log holds 3136 of the
same warning (`.tuning/s152_probe_Nawito_22.07_20261202_121912/fastchess.log`); its probe record,
`S152_probe_nawito.txt`, does not say so. The 14787 blocks are why the run's own `report.txt` is 17112295 bytes
against S267's 985867: the trimmer `rating.sh` ran drops only a PV run past a threefold repetition or the fifty-move
rule, 51243 blocks here.

**The record's report is not the run's `report.txt`** (the coordinator's ruling, 2026-12-02 evening: 17 MB twice
into a history never rewritten cannot be undone, a trimmed copy can). `tools/trim_console.py` now drops fastchess's
`Warning; Illegal PV move` block too -- the warning and its Info, Position and Moves lines, the shape all 14787 have
here -- and counts it per engine, as it counts the other two per rule and engine. The change was prepared in
`../chesso-s152` and exported as `.tuning/coord/S152/record/trim_illegal_pv.diff` (sha256 `809870b3...`), and applied
in the main tree on 2026-12-03 after `read second` (`rating.sh` pipes a run's output through the main tree's
trimmer, a file the launch pins; it was left alone while the second control played).
`tests/test_trim_console.py` gained three cases (the block goes whole; its count per engine beside a threefold
block's; a warning naming no engine counts as `unknown`); run directly, they failed against the unchanged trimmer
(3 of 15) and pass after the change (15 of 15). `adocs/data/S152_gauntlet_report.txt` is the run's `report.txt` with
its lines 13 to 76006 -- the trimmer's output, which the old trimmer reproduces byte for byte from the run's
`console.txt` -- replaced by the new trimmer's output over that `console.txt`; the banner above and `rating.sh`'s
sections below are the run's. It is 1491255 bytes and 16903 lines, sha256 `c3e94dee...`; the run's `report.txt` is
17112295 bytes and 76050 lines, sha256 `584711d9...`, and goes to the archive with `console.txt`. Checked in one pass:
the record's copy is the run's `report.txt` less exactly 14787 four-line blocks (59148 lines, every one Nawito-22.07's,
none malformed), with three lines of the summary otherwise different -- its heading, which now names both kinds, the
new row `Illegal PV move       Nawito-22.07    14787`, and `total: 66030 blocks, 264120 lines` for `total: 51243
blocks, 204972 lines`. The banner's lines 9 to 11, written by `rating.sh` at launch, still name only the first two
kinds; `rating.sh`'s banner names all three from this record's commit on. On 2026-12-03 the main tree's trimmer, with
the diff applied, rebuilt this copy again byte for byte (sha256 `c3e94dee...`).

**The reading** (`S152_gauntlet_reading.txt`, on the list as the run read it; the same table again on
`S152_anchor_ratings_2026-11-28.tsv`, "R moves by +0.00"):

| anchor | list | +/- | games | chesso's score | solve | ordo95 | off R |
|---|---|---|---|---|---|---|---|
| Blunder 7.1.0 | 2388 | 17 | 668 | 96.7 % | 2981.1 | 58.2 | -53.8 |
| Leorik 2.1 | 2567 | 18 | 668 | 90.0 % | 2952.1 | 34.1 | -82.8 |
| Blunder 8.5.5 | 2662 | 11 | 668 | 91.7 % | 3083.5 | 37.0 | +48.6 |
| Nawito 22.07 | 2743 | 11 | 668 | 84.5 % | 3040.9 | 29.3 | +6.0 |
| Leorik 2.4 | 2829 | 11 | 668 | 81.8 % | 3093.0 | 27.7 | +58.1 |
| Puffin 5.0 | 2978 | 11 | 668 | 58.3 % | 3036.9 | 21.5 | +2.0 |
| Weiss 1.1 | 2987 | 18 | 668 | 58.3 % | 3045.9 | 21.7 | +11.0 |
| FabChess 1.16 | 3053 | 9 | 668 | 53.8 % | 3079.9 | 22.0 | +45.0 |
| Stash v30.0 | 3153 | 16 | 668 | 29.6 % | 3000.5 | 24.2 | -34.4 |

**R 3034.87 over n = 9 anchors; h 37.32; spread 140.9; sd 48.55.** h = t(0.975, 8) x sd / sqrt(9) = 2.3060 x 48.55 / 3
(DEC-369 (1)); the spread is Leorik 2.4's 3093.0 less Leorik 2.1's 2952.1. The implementing agent re-derived all four
from the nine solves with one line of Python (`statistics.mean` and `stdev`, t = 2.306004): 3034.87, 140.9, 48.55 and
37.32, and the nine distances from R as the table has them. The 95 % interval, R - h to R + h, is 2997.55 to 3072.19.

**The outcome, in the pre-registration's words: R >= 3000 at 10+0.2, the mark is met (DEC-258 (1)).** The reader's
line: `THE CLAIM: R 3034.87 over 9 anchors, met (DEC-258 (1): R against 3000 at 10+0.2)`. What follows from it is the
pre-registration's first outcome as written; this section adds nothing to it. **Stated whole since the owner's ruling
of 2026-12-02 21:05 (DEC-385, `2026-12-03_claim-F01`): met by DEC-258 (1) (R 3034.87 >= 3000 at 10+0.2); not certain
by DEC-385 (R - h 2997.55 at 10+0.2, 3017.41 at 30+0.6).** DEC-385 is the owner's bar for certainty: R - h at or above
3000 at both controls. It was set after this reading and its interval had been seen, it does not rewrite the claim,
and S375 extends the anchor set to decide it.

**The conditions differ from the list's** (`2026-12-03_claim-F05`; S088's caveats 1 and 5 carried forward, with the
anchors' own options). Beside h, deciding nothing:

- The list: "Ponder off, General book up to 12 moves, up to 6 piece EGTB. Time control: Equivalent to 2'+1" on an
  Intel i7-4770K" (the run's saved page, `ccrl_list.html`, computed November 28, 2026).
- The gauntlet: `8moves_v3.pgn` (`rating.sh`'s `book=`); no tablebases for any engine (`rating.sh` sends one option,
  `option.Hash=128`, on fastchess's `-each`); 10+0.2, and 30+0.6 in the second control; twelve games at once (`-concurrency 12`)
  on the i7-8700K's six physical cores, twelve threads (`lscpu`).
- Every engine at its own defaults but Hash. Their `uci` answers, read 2026-12-03: Stash v30.0 `Move Overhead`
  default 100, half of 10+0.2's increment and a tenth of the list's; FabChess v1.16 BMI2 `MoveOverhead` default 25;
  Weiss 1.1 `SyzygyPath` default empty, so it plays here without the tables the list's conditions give it. No other
  anchor answers with a move-overhead or tablebase option.
- What the review says of them, and no more: each weakens an anchor here against its list rating, which raises
  chesso's solve against it; neither effect is measured; Stash v30.0's solve was higher at 30+0.6 (3011.2), where
  the overhead weighs less, than at 10+0.2 (3000.5).

**Printed beside R, every one deciding nothing** (the reader heads them "EVERY FIGURE BELOW QUALIFIES THE READING AND
MOVES NO BAR"):

- h_stat 11.81, sqrt(sum ordo95^2 + sum list^2) / 9; `specs.md`'s floor, 60.
- The fitted line, solve = 2821.93 + 0.0756 x list (OLS, unweighted): 3048.6 +/- 47.6 at 3000 (95 %, t at 7); 1 - slope
  0.924 (DEC-077's compression, slope form); residual sd 47.82.
- The mean over the five anchors within 200 of 3000 (Leorik 2.4, Puffin 5.0, Weiss 1.1, FabChess 1.16, Stash v30.0):
  3051.24.
- Inverse-variance mean 3042.39 +/- 8.98, heterogeneity ignored; Cochran's Q 71.80 on 8 df, I-squared 89 %,
  DerSimonian-Laird tau 39.32; random-effects mean 3036.84 +/- 36.56 (Hartung-Knapp, t at 8).
- On the 2026-11-28 ratings file, the list the anchors were chosen on: every figure the same, R moves by +0.00. The
  day's page was computed on that date too.

**Compared, as the `accepts:` line requires. No two rows are like for like**: the commits, the anchor sets, the lists
and the settings differ, as each row says. All four at 10+0.2.

| reading | date | commit | anchors (families) | games read | settings | R | spread | h |
|---|---|---|---|---|---|---|---|---|
| S088 | 2026-08-18 | `c2f1c43` | 5 (3): Blunder 7.1.0, Leorik 2.1, Blunder 8.5.5, Leorik 2.4, Stash v21.0 | 3340 | Hash 64, concurrency 6, resignation one-sided; list computed 2026-08-15 | 2559 +/- 25 (2558.5; the +/- 25 is one anchor's ordo interval) | 121.8 | none defined; `specs.md`: no narrower than about +/- 60 |
| S240 | 2026-09-27 | `1680439` | the same 5 (3) | 3340 | Hash 128, concurrency 12, two-sided; list read 2026-09-27 | 2766 (2765.7) | 94.1 | h_t 47.38, by S267's reader on 2026-12-01 |
| S267 | 2026-12-01 | `81db9a3` | 6 (4): S264's seven less Stash v21.0, removed under DEC-370 (2) | 4008 of 4676 | Hash 128, concurrency 12, two-sided; list computed 2026-11-28 | 3043.08 | 71.1 | 29.78 (t at 5) |
| S152 | 2026-12-02 | `0178dd8` | 9 (7) | 6012 | Hash 128, concurrency 12, two-sided; list computed 2026-11-28 | 3034.87 | 140.9 | 37.32 (t at 8) |

Sources: S088 from `adocs/specs.md`, `adocs/plan_done/S088_rating_fourth_family.md` and
`adocs/data/rating_2026-08-18_S088_ccrl_blitz.md` (its commit row); S240 from
`adocs/data/rating_2026-09-27_S240_ccrl_blitz.md`, its h_t from `adocs/data/README.md`'s row for
`S267_gauntlet_reading.py`; S267 from `adocs/data/S267_gauntlet_reading.txt` and
`adocs/plan_done/S267_evaluation_block_checkpoint.md`. Blunder 7.1.0, Leorik 2.1, Blunder 8.5.5 and Leorik 2.4 are in
all four sets; Weiss 1.1 and Stash v30.0 are in S267's and this one. This R is 8.21 below S267's, less than either
reading's h (29.78, 37.32), so by the resolution rule the difference is not shown; the stopping rule reads each alone.
The four spreads are over 5, 5, 6 and 9 solves.

**What the sections above no longer say as written** (S344's form; no `accepts:` line rewritten):

- **"Resolution, stated before it is read"** (the pre-registration): "at that sd h reads about ... 22 at nine" holds at
  S267's sd of 28. This run's nine solves have sd 48.55, h 37.32 and tau 39.32 (S267's: 28.4, 29.78, 27.37). For this
  reading the resolution is its h: a change of R under about 37 between it and another reading is not shown.

**The stopping rule now applies, symmetric as pre-registered.** This reading stands for `0178dd8`. A pass is not
re-measured to confirm it, and S267's games are never pooled with these.

**The second control**: `check second` on the claim's directory printed `S152-CHECK-OK second` at 17:55:57
(`.tuning/coord/S152/check_second_20261202_175557`: 30+0.6, 6012 games, 12.3 to 13.9 h, ceiling 99968 s); the
left-over-engine check printed nothing; launched 17:56:10, wrapper PID 3805723; `S152-BANNER-OK second ... head
0178dd8` at 17:56:25; watcher ceiling 99968 s. It is playing as this is written.

**The record's files written tonight**, uncommitted, rows in `adocs/data/README.md`: `S152_gauntlet_reading.txt` (the
command, `.tuning/coord/S152/read_gauntlet.txt` byte for byte, `rc=0`); `S152_gauntlet_report.txt` (the run's
`report.txt` through the new trimmer, above); `S152_gauntlet_anchors.tsv`, `_forfeits.txt` and `_preflight.txt` (the
run's `anchors.tsv`, `forfeits.txt` and `preflight.txt`, byte for byte); `S152_gauntlet_LOAD.txt` (the census read
with `--detail`, its command at the head); `S152_pins.txt` (`.tuning/coord/S152/pins.env`, byte for byte, the same as
the run's copy).

**What remains, after the second control** (none of it done tonight; on 2026-12-03 items 1 to 5 were done, in the
sections below, and item 6 is the coordinator's):

1. Its marker, the left-over-engine check, then `read second`, census first; its output in its own file,
   `S152_second_reading.txt` (written 2026-12-03 in that form at the coordinator's direction; "The record" above names
   `S152_gauntlet_reading.txt` for both), the reader with `--beside`.
2. The side by side the `accepts:` line requires: the two controls' anchor spreads, and the second control's R beside
   this one, reported and entering no outcome.
3. Its data files, `S152_second_report.txt`, `S152_second_anchors.tsv`, `_forfeits.txt`, `_preflight.txt` and
   `_LOAD.txt`, and their rows in `adocs/data/README.md`. `trim_illegal_pv.diff` applied in the main tree first; the
   second's report was written by the old trimmer, so its record copy is made as the claim's was, the new trimmer over
   its `console.txt` between the run's banner and `rating.sh`'s sections.
4. `adocs/specs.md`'s paragraph, met by DEC-258 (1) and not certain by DEC-385, with the second control's figures
   (the coordinator's; drafted at
   `.tuning/coord/S152/record/specs_draft.md`), and the manuals' sentences (`.tuning/coord/S152/record/doc_check.md`).
5. The archive (DEC-235): `chesso_S152_claim_<date>.tar.xz` with its bare-name `.sha256`, holding every probe's and
   gauntlet's directory, the consoles, load logs, censuses and pins, built under `.tuning/`, tested there, then moved in.
6. The suite in both builds, the fast check, the commit, the `done:` stamp and the move to `plan_done/`.

### The second control, played and read 2026-12-03 (an implementing agent)

Written 2026-12-03 from 07:28 CET from the run's own files, the coordinator's reading and its notes, on an idle
machine, nothing playing. It enters no outcome (the pre-registration's outcomes, DEC-258 (1)).

**What was played.** Launched by the coordinator at 17:56:10 on 2026-12-02 by the launch line above, wrapper PID
3805723, after `check second` (17:55:57) and the left-over-engine check, which printed nothing. The preflight
(`S152_second_preflight.txt`): the same pins (`S152_pins.txt`; the run's `pins.env` is byte for byte that file), the
same candidate sha256 `e2841017...` answering `Chesso 0178dd8 native`, bench 4586026, the same nine md5s and
manifest sha256; the claim's own page, `ccrl_list.html` copied from the claim's directory (byte for byte the same,
md5 `0045f6aa...`, computed November 28, 2026); load 2.52 at launch, no wait; `rating.sh` launched 17:56:18 with
`TC=30+0.6`. `rating.sh` rated, 30+0.6, Hash 128, concurrency 12 of 12, 334 rounds, 6012 games, `8moves_v3.pgn`.
`S152-BANNER-OK second ... head 0178dd8` at 17:56:25 and the watcher's ceiling 99968 s (the coordinator's).

**When it ended.** fastchess's `Total Time: 13:01:19` for 6012 games, 461.7 games an hour, inside `check second`'s
12.3 to 13.9 h. `games.pgn` was last written at 06:57:37 on 2026-12-03 and `RATING-RUN-DONE rated OK
/home/max/ws/chesso/.tuning/s152_second_20261202_175610`, the console's last line, at 06:57:48 (the file's
modification time), 13 h 01 m 38 s after the stage's launch. The watcher exited 0 on the marker and the
left-over-engine check printed nothing (the coordinator's).

**Read, census first, at 06:58:26 to 06:58:28** (the modification times of `S152_LOAD.txt` and `S152_VALID.txt`), by
`adocs/data/S152_reading.sh read second /home/max/ws/chesso/.tuning/s152_second_20261202_175610
.tuning/s152_second.console .tuning/s152_second.census > .tuning/coord/S152/read_second.txt` (the coordinator's notes
give the form; the exit status is inferred from `S152_VALID.txt`, which the stage writes only when the reader
succeeds): `S152-LOAD: STANDS`, then the reader over the claim's directory with `--beside` this one. `S152_VALID.txt`
reads `S152-VALID rated-ok` and the directory. The record is `adocs/data/S152_second_reading.txt`, which prints the
claim's reading again above the second's.

**The census: STANDS** (`adocs/data/S152_second_LOAD.txt`, the same read with `--detail` on 2026-12-03 at 07:23).
781 blocks over 46862 s, 17:56:15 to 06:57:17, the first 2.6 s before `launched`, the last 20 s before `games.pgn`'s
last write; the largest gap between blocks 60.1 s, and every block's header names `run 3805723` (counted with `awk`
over the headers; the review's "781 blocks ... gaps are 61 s or less" holds). The claim's census, counted the same
way: 259 blocks, largest gap 60.1 s, every header `run 3007043`. The largest foreign accrual over the second run:
ghostty[2835] 585.4 CPU-s against 3124 (240 an hour). In any ten minutes: claude[12449] 44.2 against 120. Over the run
after them: btop 457.1, claude 433.6, bash[4036399] 33.8, synckeeper 11.8, every other process 1.3 or less.

**The harness's counts** (`S152_second_report.txt`, `S152_second_forfeits.txt`). One time forfeit: Puffin 5.0 lost on
time to chesso, overrun 38 ms, 1 of its 668 games, 0.15 %, against DEC-075's 1.0 %; the forfeit report adds
"chesso-0178dd8 gained 1 point(s) from forfeits". Every other engine 0, chesso 0 of 6012. Terminations: 5012
adjudication, 999 normal and 1 time forfeit, 6012, none outside the three. Log lines matching disconnect, stall,
illegal move or crash: 0. No abort clause fired and no anchor was over the rate: the reading is over all nine.

Beside the counts, deciding nothing: 14925 `Warning; Illegal PV move` blocks, every one naming `Nawito-22.07`
(`fastchess.log` holds 14925 such lines), and 164 `Bestmove does not match beginning of last PV` warnings:
Nawito-22.07 88, FabChess v1.16 BMI2 47, Stash v30.0 21, Puffin 5.0 8.

**The record's report, made as the claim's was.** `adocs/data/S152_second_report.txt` is the run's `report.txt` with
its lines 13 to 76328 -- the trimmer's output, which HEAD's trimmer reproduces byte for byte from the run's
`console.txt` -- replaced by the main tree's trimmer (the diff applied) over that `console.txt`; the banner (lines 1
to 12) and `rating.sh`'s sections after line 76328 are the run's. It is 1456966 bytes and 16678 lines, sha256
`7da7e2b7e479a72171a2c1a732bc2ad37cede66de2a1411b35779e2d8e87bfdc`; the run's `report.txt` is 16522723 bytes and 76377
lines, sha256 `f38a8b8fd390a7e550382adc8293559cc7299fb4c2269ea0586f4e793e875229`, and goes to the archive with the
unfiltered `console.txt`. Checked in one pass: the record's copy is the run's `report.txt` less exactly 14925
four-line blocks (59700 lines, every one Nawito-22.07's, none malformed), with three summary lines otherwise
different -- its heading, the new row `Illegal PV move       Nawito-22.07    14925`, and `total: 88130 blocks, 352520
lines` for `total: 73205 blocks, 292820 lines`. The blocks dropped, per rule or warning and engine as the copy prints
them: threefold repetition Leorik 2.4 32441, Leorik 2.1 17772, Puffin 5.0 15653; Illegal PV move Nawito-22.07 14925;
fifty-move rule Leorik 2.4 3762, Leorik 2.1 1721, Nawito-22.07 978; threefold repetition Nawito-22.07 829; fifty-move
rule Blunder 8.5.5 44; threefold repetition chesso-0178dd8 4, Blunder 8.5.5 1. The claim's copy, for the same
table: threefold repetition Leorik 2.4 23826; Illegal PV move Nawito-22.07 14787; threefold repetition Puffin 5.0
11262, Leorik 2.1 10436; fifty-move rule Leorik 2.4 2478, Nawito-22.07 2051; threefold repetition Nawito-22.07 779;
fifty-move rule Leorik 2.1 406; threefold repetition chesso-0178dd8 4, Blunder 8.5.5 1; 66030 blocks.

**The reading at 30+0.6** (`S152_second_reading.txt`, "the other directory"):

| anchor | list | +/- | games | chesso's score | solve | ordo95 | off R |
|---|---|---|---|---|---|---|---|
| Blunder 7.1.0 | 2388 | 17 | 668 | 97.8 % | 3057.5 | 68.3 | +13.6 |
| Leorik 2.1 | 2567 | 18 | 668 | 91.3 % | 2981.2 | 35.3 | -62.7 |
| Blunder 8.5.5 | 2662 | 11 | 668 | 90.9 % | 3066.5 | 35.0 | +22.6 |
| Nawito 22.07 | 2743 | 11 | 668 | 84.3 % | 3038.8 | 28.8 | -5.1 |
| Leorik 2.4 | 2829 | 11 | 668 | 82.4 % | 3101.1 | 27.2 | +57.2 |
| Puffin 5.0 | 2978 | 11 | 668 | 57.1 % | 3028.5 | 20.9 | -15.4 |
| Weiss 1.1 | 2987 | 18 | 668 | 60.2 % | 3059.8 | 21.9 | +15.9 |
| FabChess 1.16 | 3053 | 9 | 668 | 49.7 % | 3050.9 | 21.0 | +7.0 |
| Stash v30.0 | 3153 | 16 | 668 | 30.9 % | 3011.2 | 23.6 | -32.7 |

**R 3043.94 over n = 9 anchors; h 26.53; spread 119.9; sd 34.52.** The reader's line: `SECOND CONTROL 30+0.6: R
3043.94 over 9 anchors, not the claim; it qualifies it and decides nothing`. The spread is Leorik 2.4's 3101.1 less
Leorik 2.1's 2981.2. The 95 % interval is 3017.41 to 3070.48 (from the unrounded R and h; the printed R 3043.94 plus
the printed h 26.53 gives 3070.47). Re-derived from the nine solves with one line of Python, as the claim's were.
Printed beside it and deciding nothing: h_stat 12.36; the fitted line, solve = 3053.59 - 0.0034 x list, 3043.3 +/-
36.8 at 3000 (t at 7), 1 - slope 1.003, residual sd 36.89; the mean within 200 of 3000, 3050.30 over the same five;
inverse-variance 3043.69 +/- 8.83; Cochran's Q 42.89 on 8 df, I-squared 81 %, tau 28.65; random-effects 3043.57 +/-
26.51 (Hartung-Knapp, t at 8).

**The two controls side by side, as the reader prints them** (S128's question, folded in by DEC-108; beside the
claim, not the claim):

```
10+0.2     n  9  R 3034.87  spread 140.9  sd 48.55  h 37.32  slope 0.0756, 1 - slope 0.924
30+0.6     n  9  R 3043.94  spread 119.9  sd 34.52  h 26.53  slope -0.0034, 1 - slope 1.003
```

Per anchor, second minus claim: Blunder 7.1.0 +76.4, Leorik 2.1 +29.1, Blunder 8.5.5 -17.0, Nawito 22.07 -2.1, Leorik
2.4 +8.1, Puffin 5.0 -8.4, Weiss 1.1 +13.9, FabChess 1.16 -29.0, Stash v30.0 +10.7. **The paired difference, second
minus claim: +9.08 +/- 23.57 (t at 8)**, -14.49 to +32.65, an interval that holds 0. The anchor spread is 140.9 at
10+0.2 and 119.9 at 30+0.6; the fitted slope of solve on list rating is 0.0756 and -0.0034. These are the figures the
`accepts:` line asks to be reported side by side; this record reads nothing further from them.

**Against the owner's bar** (DEC-385, set 2026-12-02 21:05, after the claim was read and before the second control
ended): R - h is 2997.55 at 10+0.2, 2.45 under 3000, and 3017.41 at 30+0.6. **The claim is met by DEC-258 (1) (R
3034.87 >= 3000 at 10+0.2); not certain by DEC-385 (R - h 2997.55 at 10+0.2, 3017.41 at 30+0.6).** S375 extends the
anchor set to decide it. The conditions that differ from the list's (the claim's reading section above) hold for this
control too, at 30+0.6.

**The record's files of the second control**, uncommitted, rows in `adocs/data/README.md`:
`S152_second_reading.txt` (the command, `.tuning/coord/S152/read_second.txt` byte for byte, `rc=0`);
`S152_second_report.txt` (above); `S152_second_anchors.tsv`, `_forfeits.txt` and `_preflight.txt` (the run's files,
byte for byte; the anchors file equals the claim's); `S152_second_LOAD.txt` (the census read with `--detail`, its
command at the head). The pins are `S152_pins.txt`, which both runs read.

**`rating.sh` and the trimmer, landed with this record.** `.tuning/coord/S152/record/trim_illegal_pv.diff`, sha256
`809870b3...` as exported, applied to the main tree with `git apply` on 2026-12-03. `tests/test_trim_console.py` run
directly: the new test against HEAD's trimmer (copied to a scratch tree) failed its 3 new cases of 15, and passes 15
of 15 in the main tree. `rating.sh`'s banner (its third `console` line) and its comment above the fastchess call now
name the third block, the comment adding that the broken-instrument check reads `fastchess.log`; no argument line and
nothing else changed. `tests/test_rating_script.sh`, run directly with the tree's `rating.sh` and
`build_release.sh`, prints `ok` and exits 0.

**The archive (DEC-235)**: `chesso_S152_claim_2026-12-03.tar.xz`, 57350420 bytes, sha256
`1e6b69ebe85c41ed82fc018fbd2d335558dc7a3338aa89634bdaa71069f2badb`, with its bare-name `.sha256`, in the owner's
archive folder (`.moltke.local.md`). It holds, from `.tuning/`, both gauntlets' directories whole, their wrapper
consoles, censuses and load logs, the five probes' directories, consoles, censuses and load logs, and
`.tuning/coord/S152/` as it stood at 07:33 on 2026-12-03 (the checks, the day's list page, the anchors' installs, the
smokes, both reads, the record's drafts): 29 items, 754554248 bytes, 599 files and 5 symbolic links (the smokes' links
to S267's run files, stored as links). Built under `.tuning/` with `tar | xz -6 -T0`; `xz -t` passed, `sha256sum -c`
passed there, `tar -tJf` lists 718 members, and the second control's `report.txt` extracted to a scratch directory is
byte for byte the original; then both files moved in with `mv` and `sha256sum -c` passed again from inside the folder.
Nothing was deleted: every run directory stays where it is (S375 reads the claim's).

### The review of the claim, 2026-12-03

`adocs/audit/2026-12-03_claim.md`, a clean reviewer on the claim, the second control, the probes, the scripts, pins
and data and this record, written after the second control was read. It re-derived the inputs and found them as
recorded. Five findings, and where each went:

- **`2026-12-03_claim-F01`** (medium), the record said "met" with no qualifier while the owner's bar is unmet at
  10+0.2: closed by this record. The owner's bar is DEC-385 (the coordinator's, with this commit); every place the
  claim is stated in the step file, `DEV_MANUAL.md`, `adocs/data/README.md` and the paragraph drafted for `specs.md`
  says both halves.
- **`2026-12-03_claim-F02`** (medium), the census never checks that it covers the run: step S376
  (`adocs/plan_todo/S376_census_covers_the_run_or_refuses.md`). Neither run hit it; the review checked both by hand and
  this record counted both censuses again (above).
- **`2026-12-03_claim-F03`** (low), `rating.sh`'s comment states a two-sided resign property fastchess `daa3ea2` does
  not implement, 9 of 12024 games touched: step S377 (`adocs/plan_todo/S377_resign_rule_stated_as_fastchess_implements_it.md`).
  `rating.sh`'s adjudication comment is not changed here.
- **`2026-12-03_claim-F04`** (low), the manual described a trimmer the tree did not have and a `specs.md` reading
  that did not exist: closed by this record. The trimmer diff, its test and both remade reports land in one commit
  with `DEV_MANUAL.md`'s sentences; the sentences naming `specs.md` are true once the coordinator places the
  paragraph in the same commit.
- **`2026-12-03_claim-F05`** (low), the conditions S088 named as caveats were dropped: closed by this record, carried
  beside h in the claim's reading section above, in `DEV_MANUAL.md`'s "Last result" and in the drafted paragraph.

Its verdicts on earlier findings: `2026-08-21_adversarial-F04` (no absolute-strength checkpoint) closes when this
record commits, as `closes:` has held; the others it re-read hold.
