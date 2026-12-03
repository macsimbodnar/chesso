id:         S380
goal:       the nine anchors' disagreement, Cochran's Q 71.80 on 8 df at 10+0.2 and 42.89 at 30+0.6, is split by measurement, as far as measurements split it, among six candidate causes, on games that exist first and on new games only where admitted; the result is a recommendation for the release's own rating run, put to the owner, and no recorded reading is re-read
accepts:    (1) the method below, with the coordinator's rulings on the choices at the end, is committed before any
            script of this step opens a game file, and no game file is opened before S375's last run is read;
            (2) the zero-cost analyses are printed by scripts under `adocs/data/`, each with a self-test on
            synthetic games, and before printing anything new they reproduce the figures they start from: the nine
            solves at both controls to 0.1, Q 71.80 and 42.89 and tau 39.32 and 28.65 (S152's two readings), S375's
            pooled solves as its reading prints them, and the three admitted probes' A5 solves (S152's probe
            records); (3) each experiment the coordinator admits is played after S375's last run, priced before
            launch from the measured throughput, under four hours or at night (DEC-155), detached with a terminal
            marker, a self-terminating watcher, S152's census and the orphan check before launch, an arm over
            DEC-075's forfeit rate void; `rating.sh`, `references.tsv`, the book and the adjudication line unchanged,
            shown by a diff; nothing is played if no experiment is admitted; (4) the reading,
            `adocs/data/S380_reading.txt`, gives each part of C1 to C6 one verdict line, in the words (c) fixes
            for it, with its statistic, interval, data and games, and the share of tau squared each adjustment
            removes with its bootstrap interval, stated as not additive across causes; (5) no recorded reading
            changes: S152's and S375's files under `adocs/data/` are byte-identical before and after (the diff in
            the completion stamp), no anchor is added to or removed from any reading, and every diagnostic figure
            is labelled in its file's header as not R; (6) a recommendation for the design of the versioned
            release's rating run, in DEC-265's form (why it is asked; for each option what changes, its cost in
            games and hours at both controls from measured throughput, its risks and what it leaves unmeasured; the
            recommendation and its reason), option A being the procedure as S375 leaves it, handed to the
            coordinator for the owner; nothing adopted by this step; (7) run outputs under `.tuning/s380/`, archived
            per DEC-235; every file added under `adocs/data/` under 20 MB; the fast suite green in both builds if
            `tests/` changed
touches:    adocs/data/ (S380_causes.py, S380_stage.sh, S380_reading.txt and the data files the reading names), adocs/data/README.md (their rows), tests/ and tests/CMakeLists.txt (a self-test, if one is registered), DEV_MANUAL.md (checked), `.tuning/s380/` (runs, untracked)
excludes:   re-reading, re-weighting or correcting any recorded reading or its verdict (S152's, S375's; DEC-385 (2)
            to (4), DEC-382 (7)); adding or removing an anchor (DEC-385 (3): the extension is taken once); changing
            `rating.sh`, `references.tsv`, the book, the adjudication or the rating procedure, which are the owner's
            (DEC-067) and receive a recommendation only; any statement of chesso's rating from a diagnostic; a
            published Elo figure as evidence (DEC-019); chess judgement except through Stockfish and the tablebase,
            and those only on book exits and adjudicated final positions (DEC-023); any game before S375's last run;
            where chesso's games are lost, which is S379's
decisions:  DEC-016, DEC-019, DEC-023, DEC-030, DEC-067, DEC-075, DEC-143, DEC-155, DEC-235, DEC-258, DEC-265, DEC-369, DEC-382, DEC-383, DEC-385, DEC-386
closes:     <!-- none: the owner's request of 2026-12-02, "why the anchors disagree", after the second control; measuring the conditions of 2026-12-03_claim-F05 was sent here by DEC-386 (7), and F05 itself is closed -->
blocks:
paused_by:
author:
done:

## Why

**The disagreement sets the interval.** At 10+0.2 the nine solves of S152's claim spread over 140.9 Elo with sd 48.55;
the reading prints Cochran's Q 71.80 on 8 df, I-squared 89 %, DerSimonian-Laird tau 39.32. At 30+0.6: spread 119.9,
sd 34.52, Q 42.89, I-squared 81 %, tau 28.65. Each solve's own game noise is far smaller (ordo95 21.5 to 58.2 at
10+0.2). Adding the list's own errors as if each were a 95 % margin, computed at drafting from the table in S152's
record, leaves Q at 58.1 on 8 df, against 15.5 for the 95 % point. Neither the games' error nor the list's stated
error accounts for it. The disagreement is what sets h (`adocs/methods_study.md` section 7; DEC-385's Why): more
anchors narrow h, more games do not. It decides whether the owner's bar is reached, and it is why S375 adds anchors.

**What the recorded tables already show**, read off them and concluding nothing:

- Offsets from R persist across the two controls: Leorik 2.4 +58.1 and +57.2, Leorik 2.1 -82.8 and -62.7, Stash
  v30.0 -34.4 and -32.7.
- In both families with two versions in the set, the newer version's solve is the higher at both controls (Leorik
  2.4 over 2.1, Blunder 8.5.5 over 7.1.0).
- Each of S152's three admitted probes solved higher on Leorik 2.4 than on Weiss 1.1 (FabChess +8.9, Nawito +70.3,
  Puffin +22.0, from the A5 lines of their probe records), and so did chesso (+47.1 at 10+0.2, +41.3 at 30+0.6).
  One pair of anchors is not a test. It is why the test, E1 below, is worth its two hours.

**The review sent part of it here.** `2026-12-03_claim-F05` named conditions that differ from the list's: a 12-move
general book there, `8moves_v3.pgn` here; 6-piece tables there, none here; 2'+1" on an i7-4770K there, 10+0.2 and
30+0.6 with twelve games at once on six cores here; and the anchors' own defaults, Stash v30.0's 100 ms move
overhead, FabChess's 25 ms, Weiss 1.1 without its tables. DEC-386 (7) closed the finding as a record and sent
measuring the conditions to this study.

**The owner asked for it** on 2026-12-02: "why the anchors disagree (after the second control)" (`status.md`, the
21:05 entry). DEC-385's consequences: the release is rated again on the whole set at both controls. How that run is
designed is what this study can inform, and only inform.

## Method, fixed before any game file is opened

Drafted 2026-12-03 from 09:30 CET by an agent briefed by the coordinator. No game file was parsed; the figures above
are the recorded readings' and the review's, and the Q of 58.1 is arithmetic on S152's table.

### (a) When, and what it may touch

- This section, with the coordinator's rulings on the choices at the end, is committed before any script of this
  step opens a game file. **No game file is opened before S375's last run is read**, so nothing found here can bear
  on a reading still being taken. Scripts and their self-tests on synthetic games may be written before.
- No recorded reading is re-read. S152's and S375's verdicts stand as read (DEC-385 (2) to (4), DEC-382 (7)). No
  anchor is added or removed (DEC-385 (3)). Every re-solve, re-anchored mean or share computed here is a diagnostic,
  labelled so in its file's header, and never R.
- `rating.sh`, `references.tsv`, the book and the adjudication line are not changed. New games are played by a stage
  in the form of `adocs/data/S152_reading.sh`'s probe stage: fastchess under `rating.sh`'s settings (Hash 128,
  concurrency 12, `-recover`, the adjudication line, the book drawn at random), refusing to start if
  `rating.sh`'s adjudication or book line has moved. An option an experiment changes is passed to that one engine
  in that one stage, and the stage prints it in its banner.
- **Chesso in E2 to E4 is the claim's engine**, the binary S375 preserved under `.tuning/coord/S375/engine/`
  (sha256 `e2841017...`, checked at launch), whatever HEAD holds by then: S368 and S126 change `src/` after S375's
  last run, and these games are compared with S152's pairings.

### (b) The data that exist

- **S152's two runs**, 6012 games each, chesso against the nine at 668 a pairing.
- **S152's probes**: FabChess v1.16 BMI2, Nawito 22.07 and Puffin 5.0, admitted, each 200 games against Leorik 2.4
  and 200 against Weiss 1.1 at 10+0.2 under `rating.sh`'s settings. Amoeba 3.4 and Supernova 2.4 voided their own
  probes and are read for nothing.
- **S375's probes** in the same form, and its extension runs, once read.
- **Recorded readings as tables only**: S240 (five anchors, `1680439`) and S267 (six, `81db9a3`). S088's is read only
  with its different conditions stated beside it (Hash 64, one-sided resignation).

### (c) The causes, each with its test

One rule for all six. Where a cause gives an adjustment of the nine solves, the reading prints Q and tau squared
before and after it, and **the share of tau squared it removes, with a 95 % interval from a pair bootstrap**
(each pairing's 334 pairs resampled, 2000 times). **Shown** if that interval excludes 0; **not shown** if it holds 0;
**not separated** if the data cannot give the adjustment. The shares are not additive: the causes overlap, and the
reading says so beside them. Where a cause is tested by a paired experiment (E2, E4), the statistic is the paired
difference with its interval, and shown means the interval excludes 0. E3 reads "persists" or "regresses", as C5c
fixes.

**C1. The list's ratings, for these versions under these conditions.**

- *C1a, zero cost: persistence.* Each anchor's offset from R in S240, S267, S152 at both controls and S375's pooled
  reading; the correlation of offsets across readings, with its interval. An offset that persists across chesso's
  versions and both controls belongs to the anchor: its list rating here, or a style every chesso version meets.
- *C1b, zero cost: the bridges.* Each probe's solve on Leorik 2.4 less its solve on Weiss 1.1, S375's probes
  included, against chesso's. A common difference across all of them is the bridges' list gap not holding here.
- *C1c, E1: the anchors' ratings here, from games among themselves.* ordo over the anchor-against-anchor games alone,
  `-W -D`, the pool's average fixed at the set's mean list rating; for each anchor, delta = its list rating less
  its rating here, with its error; Q of the deltas. Then a random-effects regression of chesso's offsets on the
  deltas: the slope with its interval, and the share of tau squared removed. **Pure list error predicts a slope of 1;
  pure non-transitivity predicts 0.**
- *C1d, E2: F05's conditions, one at a time.* Paired arms against chesso, both in one stage so they share the machine
  and the hour, each configuration entered as its own opponent: Stash v30.0 at
  its default `Move Overhead` 100 and at 20; FabChess at its default `MoveOverhead` 25 and at 5; Weiss 1.1 with
  `SyzygyPath` empty and set to the 3-4-5 tables under `~/syzygy/` (the list's 6-piece tables are not on this
  machine). The changed overheads are the defaults scaled by 0.2 over 1, the ratio of the increments here and on
  the list, so each takes the same share of the increment as it does there. Each arm 668 games. The statistic is the
  difference of the two arms' solves (ordo on each arm's games, the anchor fixed at its list rating); its resolution
  is near +/-31, from two solves of S152's near-mark ordo95, 21.5 to 24.2.

**C2. Non-transitivity between engines.** What C1c leaves: Q and tau squared of chesso's offsets after the
regression on the deltas, against chi-squared on 7 df with C6's calibrated errors; and E1's own fit, whether the
anchors score against each other as one rating each allows (its residual chi-squared). Zero-cost part: C1b's
triangles of chesso, Leorik 2.4, Weiss 1.1 and each probed engine. Not separated without E1.

**C3. The rating scale at large differences.**

- *C3a, zero cost*: the slope of solve on list rating with its interval (t at n - 2) at each control and over S375's
  pooled set (recorded at 0.0756 and -0.0034 for the nine); the spread of S375's new anchors among themselves, all
  within 150 of 3000, against the nine's (a set with no large differences that still disagrees is not explained by
  the scale).
- *C3b, E1*: the slope of the anchors' ratings here on their list ratings, chesso not involved. Under 1 is the list's
  differences compressed here.
- *C3c, zero cost*: ordo's model per pairing, its predicted score and draw rate at the solved difference against the
  observed.

**C4. Adjudication and draw rate per pairing.**

- *C4a, zero cost*: per pairing, games drawn (counted from results; fastchess's final-table `Draw` column is the share
  of pairs scored one point each, not of games: Stash v30.0's row reads 23.7 % where 193 of 668 games were drawn),
  resign and draw adjudications, normal endings, White's score.
- *C4b, zero cost*: each anchor solved again on its own pairing's 668 games, its own white advantage and draw rate,
  against the pooled sweep's: the shift per anchor and the share of tau squared.
- *C4c, stage O*: Stockfish at 1000000 nodes (DEC-030; `TOOLCHAIN.md`'s safe form) on the final position of every
  adjudicated game: per pairing, the share it disputes (a resignation with the loser at -100 or better; a draw with
  either side at 200 or more), and each solve recomputed without the disputed games, as a diagnostic.

**C5. The opening book per pairing.**

- *C5a, zero cost*: which book lines each pairing drew; whether pairings and the two controls share lines; per
  pairing the pentanomial and the share of pairs scored one point each.
- *C5b, stage O*: Stockfish at 1000000 nodes on every book exit: per pairing, the mean of |v| and the mean of v from
  chesso's side; the offsets regressed on them.
- *C5c, E3*: the two anchors with the largest offsets at 10+0.2, Leorik 2.1 and Leorik 2.4, replayed at 668 games
  with a new seed, so a new draw of book lines and of games. Read as **persists** when the replay's offset has a 95 %
  interval that excludes 0 with the first offset's sign (the offset belongs to the anchor), or **regresses** when the
  interval holds 0 (the first offset was the draw, of book lines or of games, which C5d and C6 then split). Under a
  pure draw effect the replay is centred on 0 with the pairing's error; that expectation is printed before the
  replay is read.
- *C5d, E4*: Weiss 1.1, the anchor whose list rating is nearest 3000, played twice back to back at 668 games, on
  `8moves_v3.pgn` and on `noob_3moves.epd` (installed and balanced); the difference of the two solves, shown if its
  interval excludes 0.

**C6. Plain sampling.** Zero cost: each solve's error derived again by the pair bootstrap, the solve by a logistic
formula whose centre is checked against ordo's; Q recomputed with ordo95 alone, with ordo95 and the list's error, and
with the bootstrap's error and the list's, each against chi-squared on n - 1 df. Sampling is shown to be the whole
cause only if Q falls under its 95 % point with calibrated errors. E3 measures one solve's repeatability directly.

### (d) The experiments

| | what | games | control | why |
|---|---|---|---|---|
| O | Stockfish on book exits and adjudicated final positions | none; at most 3006 book exits a run and 10065 final positions, plus S375's | n/a | C4c, C5b |
| E1 | anchor against anchor | 11 new pairs, 200 games each | 10+0.2 | C1c, C2, C3b |
| E2 | F05's conditions | 3 anchors, 2 arms of 668 | 10+0.2 | C1d |
| E3 | replay with a new seed | 2 anchors, 668 each | 10+0.2 | C5c, C6 |
| E4 | a second book | 1 anchor, 2 runs of 668 | 10+0.2 | C5d |

**E1's pairs.** The nine pairs within 250 list points of each other number 17. S152's probes played six of them
(Leorik 2.4 and Weiss 1.1 each against FabChess, Nawito and Puffin), so E1 plays 11: Blunder 7.1.0 and Leorik 2.1;
Leorik 2.1 and Blunder 8.5.5; Leorik 2.1 and Nawito; Blunder 8.5.5 and Nawito; Blunder 8.5.5 and Leorik 2.4; Nawito
and Puffin; Leorik 2.4 and Weiss; Puffin and FabChess; Puffin and Stash; Weiss and Stash; FabChess and Stash. One pair
at 200 games carries near 21 Elo of game noise, one standard error, near an even score (S152's note on A5), so each
anchor's rating here, from one to five pairs, is known to roughly +/-18 to +/-41 at 95 %; Blunder 7.1.0's, from its
one pair, is the loosest. S375's admitted anchors join with every pair within 250 their probes did not play (choice 2). Every E1 game
is played under the probes' settings so the probe games pool with them; that pooling is across S371 if S371 lands
between (choice 3).

**Order, fixed now**: the zero-cost analyses; then O; then E1; then E2; then E3 only if C5b or C6 reads "not
separated"; then E4 only if E3 reads "regresses" for either anchor. Each experiment is played only if the
coordinator admits it (choice 1).

## Cost

**Agent days: 2.5 to 4.** The pre-registration's rulings, about 0.5; the zero-cost scripts and their self-tests, 1 to
1.5; the experiment stage, 0.5 to 1; the reading and the recommendation, 0.5 to 1.

**Machine**, hours of wall time:

| stage | low | middle | high | source |
|---|---|---|---|---|
| zero-cost analyses | CPU minutes | | | about ten seconds an ordo solve (S375's pre-registration (e), from S152's smoke), at most 60 solves; the bootstraps in Python |
| O, 16077 positions | 1.21 | 1.76 | 2.27 | seconds a position a worker, six workers: 1.63 (DEC-030's mean), 2.36 (S018's six-worker run scaled to 1000000 nodes), 3.06 (DEC-030's worst times S018's factor); positions S379 scored at the same limit are skipped |
| O, each admitted S375 anchor, about 900 positions | 0.07 | 0.10 | 0.13 | the same |
| E1, 2200 games | 1.67 | 1.80 | 1.88 | S152's four probes that ran to the end: 400 games in 18 m 13 s to 20 m 30 s, 1317 to 1171 games an hour, mean 1222 |
| E1, each admitted S375 anchor, about 400 games | 0.30 | 0.33 | 0.34 | the same |
| E2, 4008 games | 2.73 | 2.88 | 3.09 | the claim's 1393.7 games an hour at 10+0.2 (S152's record), within S152's pre-registered 1299 to 1470 |
| E2, the changed arms alone, 2004 games | 1.36 | 1.44 | 1.54 | the same |
| E3, 1336 games | 0.91 | 0.96 | 1.03 | the same |
| E4, 1336 games | 0.91 | 0.96 | 1.03 | the same |
| E1 at 30+0.6, 2200 games | 5.04 | 5.43 | 5.67 | the second control's 461.7 games an hour (S152's record) times the probes' rate over the claim's at 10+0.2; a derivation, not a measurement |
| E2 at 30+0.6, 4008 games | 8.18 | 8.68 | 9.26 | 461.7 games an hour, bracketed as S375's pre-registration (e) brackets it |

**O's oracle figures were measured on the MacBook** (DEC-030 and S018 predate the workstation, DEC-049). If S379 has
not calibrated Stockfish here first, O starts with the same calibration of at least 60 positions, and its stage is
re-priced from it. Every run of this step at 10+0.2 is under four hours at the high figure. The 30+0.6 rows are
nights and are not recommended for this study.

## What this step may not conclude

- No recorded reading changes, and no verdict is qualified after the fact: S152's and S375's stand as read.
- No anchor's list rating is called wrong. The most this step can say is that it does not hold, under these
  conditions, against these engines, by so much.
- No statement of chesso's rating. A mean re-anchored on the anchors' ratings here is a diagnostic and is never
  quoted as the engine's rating.
- A cause that no measurement separated is reported as not separated. Nothing is attributed by elimination.
- No Elo for a condition beyond the paired difference measured at that control (DEC-019). A condition's effect at
  10+0.2 is not its effect at 30+0.6 unless it was measured there.
- Nothing about a position or an opening from an agent's reading. Stockfish and the tablebase are quoted with their
  limits, on book exits and adjudicated final positions only.
- No recommendation is adopted here. The owner decides the release's rating run.

## Choices left to the coordinator or the owner

**1. Which experiments are played.** *Why it is asked:* the zero-cost analyses separate some causes and not others,
and every experiment costs the machine hours S126, S371 and the close-out's runs also want. *Options:*
- **Zero cost and O only** (about 1.8 h): C4, C5a and b, C6 and parts of C1 and C3 are read; C1c, C1d, C2 and C3b are
  "not separated".
- **Add E1** (about 1.8 h more): the one test that splits list error from non-transitivity, and the scale among the
  anchors.
- **Add E2** (about 2.9 h more): F05's three conditions, each measured.
- **Add E3, then E4, by the order's rules** (about 1 h each).

*Recommendation: zero cost, O, E1 and E2, each under four hours;* E3 and E4 by the order's rules; nothing at 30+0.6
in this study. E1 is the measurement the question turns on, and E2 is the only way F05's conditions get a number.

**2. S375's admitted anchors in E1 and O.** *Why:* they sit within 150 of 3000, where the interval is decided, and
their probes already played the two bridges. *Options:* include them (about 0.33 h of E1 and 0.10 h of O each), or
read the nine alone. *Recommendation: include them,* because the release is rated on the whole set (DEC-385).

**3. The harness S380 plays on.** *Why:* S371 changes the process tree the games run under and is followed by a
1000-game A/A (DEC-385 (6), DEC-143). E1 pools new games with S152's probe games, and E3 and E4 compare with S152's
pairings. *Options:*
- **A. Before S371 lands**, directly after S375's last run, on the claim's harness, the orphan check before every
  launch (DEC-383 (4)). Every game of the study then comes from one harness. S371, S377 and S378 wait for these
  games, about 2 to 6 hours.
- **B. After S371's A/A is read.** S371 lands sooner. The new games and the old sit either side of one harness change,
  and the A/A is the evidence that they compare.

*Recommendation: A,* because E1's inference rests on pooling old and new games, and S371, S377 and S378 are fillers
(DEC-171) whose delay costs nothing measured.

**4. E2's changed values.** *Why:* the value decides what is measured. *Options:* the defaults scaled to the list's
share of the increment, 20 ms and 5 ms (planned); chesso's own 50 ms (`src/uci.hpp` `MOVE_OVERHEAD_MS`), which
weakens FabChess further rather than less and so does not test F05; 0 ms, the largest effect and the most forfeits,
each void past DEC-075's rate. *Recommendation: the scaled values,* because they ask F05's own question: what the
overhead costs here that it does not cost on the list. An arm voided by forfeits is recorded as "not playable here".

**5. Paired arms or changed arms alone in E2.** *Why:* the paired form doubles E2. *Options:* paired in one stage
(2.9 h) or the changed arms alone against S152's own pairings (1.4 h, across days and possibly across S371).
*Recommendation: paired,* because the differences sought are of the size of one solve's error, and a comparison
across days adds what the A/A has not measured.

**6. Who runs O.** *Why:* S379 scores only its sample's book exits and final positions. *Options:* S380 runs O and
skips what S379 scored at the same limit, or S379 widens to every game. *Recommendation: S380 runs O,* because the
whole population is this study's need and not S379's.

**7. The recommendation itself** goes to the owner after the reading, as accept (6) states. It is not asked now.
