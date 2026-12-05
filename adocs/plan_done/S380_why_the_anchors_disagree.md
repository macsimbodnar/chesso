id:         S380
goal:       the nine anchors' disagreement, Cochran's Q 71.80 on 8 df at 10+0.2 and 42.89 at 30+0.6, is split by measurement, as far as measurements split it, among six candidate causes, on games that exist first and on new games only where admitted; the result is a recommendation for the release's own rating run, put to the owner, and no recorded reading is re-read
accepts:    (1) the method below, with the coordinator's rulings, is committed before any script of this step opens
            a game file, and no game file is opened before S375's last run is read; every script that opens one
            proves that commit first ((e): ancestry, the method's text and this `accepts:` block equal to the working
            tree's) and that its scripts are HEAD's blobs, and records itself in the step's ledger;
            (2) the zero-cost analyses are printed by `adocs/data/S380_causes.py`, with a self-test on planted
            games, and before printing anything new they reproduce the figures they start from: the nine solves at
            both controls to 0.1 by ordo without `-s`; Q 71.80 and 42.89 and tau 39.32 and 28.65 from the runs' own
            `ordo_anchored_*.txt` errors (S152's two readings); S375's pooled solves as its reading prints them;
            the ten admitted probes' A5 solves, S152's three and S375's seven, each on its own day's page; and
            the bootstrap's formula within 0.15 of ordo's solve for every anchor of every run read; no new figure
            reaches the console before every base figure is reproduced;
            (3) O, E1 (the nine's stage, then the seven's) and E2 are played after S375's last run, each priced
            before launch from the measured throughput (O from a calibration on this machine), each under four
            hours (DEC-155), detached with a terminal marker, a self-terminating watcher, S152's census and the
            orphan check before launch; an E2 arm over DEC-075's forfeit rate is "not playable here"; E3 only on
            C5c's trigger, refused by the stage otherwise; E4 not played; `rating.sh`, `references.tsv`, the book
            and the adjudication line unchanged, shown by a diff;
            (4) the reading, `adocs/data/S380_reading.txt`, gives each part of C1 to C6 one verdict line per set
            and control, in the words (c)'s table fixes for its kind, with its statistic, interval, data and
            games; for every adjustment Delta tau squared with its bootstrap interval and its share beside, stated
            as not additive across causes; the number of verdict lines, the number expected to read "shown" by
            chance if every null held, from each line's own null rate with the formula printed, and that no
            correction for multiplicity is applied;
            (5) no recorded reading changes: S152's and S375's files under `adocs/data/` are byte-identical
            before and after (the diff in the completion stamp), no anchor is added to or removed from any
            reading, and every diagnostic figure is labelled in its file's header as not R; (6) a recommendation
            for the design of the versioned release's rating run, in DEC-265's form (why it is asked; for each
            option what changes, its cost in games and hours at both controls from measured throughput, its risks
            and what it leaves unmeasured; the recommendation and its reason), option A being the procedure as
            S375 leaves it, handed to the coordinator for the owner; nothing adopted by this step; (7) run outputs
            under `.tuning/s380/`, archived per DEC-235; every file added under `adocs/data/` under 20 MB; the fast
            suite green in both builds if `tests/` changed
touches:    adocs/data/ (S380_causes.py, S380_stage.sh, S380_reading.txt and the data files the reading names), adocs/data/README.md (their rows), tests/ and tests/CMakeLists.txt (a self-test, if one is registered), DEV_MANUAL.md (checked), `.tuning/s380/` (runs, untracked); S379's `S379_census.py` and `S379_oracle.py` are imported, never edited
excludes:   re-reading, re-weighting or correcting any recorded reading or its verdict (S152's, S375's; DEC-385 (2)
            to (4), DEC-382 (7)); adding or removing an anchor (DEC-385 (3): the extension is taken once); changing
            `rating.sh`, `references.tsv`, the book, the adjudication or the rating procedure, which are the owner's
            (DEC-067) and receive a recommendation only; any statement of chesso's rating from a diagnostic; a
            published Elo figure as evidence (DEC-019); chess judgement except through Stockfish and the tablebase,
            and those only on book exits and adjudicated final positions (DEC-023); any game before S375's last run;
            where chesso's games are lost, which is S379's; editing S379's scripts
decisions:  DEC-016, DEC-019, DEC-023, DEC-030, DEC-067, DEC-075, DEC-143, DEC-155, DEC-235, DEC-258, DEC-265, DEC-369, DEC-382, DEC-383, DEC-385, DEC-386
closes:     <!-- none: the owner's request of 2026-12-02, "why the anchors disagree", after the second control; measuring the conditions of 2026-12-03_claim-F05 was sent here by DEC-386 (7), and F05 itself is closed -->
blocks:
paused_by:
author:     Opus 5.5 subagent, briefed by the coordinator (DEC-185), 2026-12-03; the coordinator holds the runs
done:       2026-12-05 12:40 -- every stage played and read, the record written ("## Record, 2026-12-05"); (1) the method committed at `f243861` before any game file was opened and after S375's last run was read, its gated text unchanged since (the gate's `method_commit`), every stage and reader that opens a game file proved it first, `counts` inside a stage after the stage's proof, and every data-opening mode in the ledger but `count` and `counts` (S397); (2) the base figures reproduced first in `adocs/data/S380_zero.txt` (the four runs' solves to 0.1, Q 71.80 / 42.89 and tau 39.32 / 28.65, S375's pooled solves, the ten probes' A5 solves, the fit within 0.046 to 0.050 of ordo); (3) O (18553 positions, 0 refused), E1 for the nine and the seven (2200 and 4200 games) and E2 (4020 games, 0 time forfeits in every arm) priced before launch, each under four hours (9.82 h in all against 9.04 / 10.22 / 11.47 priced), each census STANDS, E3 not triggered (`S380-E3-TRIGGER: no`), E4 not played; `git diff --stat f243861 d706b9d -- rating.sh references.tsv books/` empty, the book at its pin; (4) by DEC-396: the six files `S380_zero.txt`, `S380_o.txt`, `S380_e1_nine.txt`, `S380_e1_sixteen.txt`, `S380_e2.txt` and `S380_count.txt` with `S380_ledger.tsv`, 48 verdict lines, at most 2.35 expected "shown" by chance, no correction for multiplicity, the shares' non-additivity stated in the record; (5) `git diff --stat f243861 -- 'adocs/data/S152_*' 'adocs/data/S375_*'` empty at `d706b9d` and in the main tree, no anchor added or removed, every reading's header "DIAGNOSTIC, NOT R"; (6) the recommendation for S389's anchors in DEC-265's form, the record's section "The question put to the owner, 2026-12-05: which anchors S389 plays" with its warnings and options tables, A (the sixteen as S375 leaves them, 30.4 / 30.8 / 35.1 h), nothing adopted; (7) the run outputs under `.tuning/s380/` and their siblings `.tuning/s380_*` (every console, census, `.read` and `.load` file) archived together as `chesso_S380_runs_2026-12-05.tar.xz` (12237524 bytes, sha256 `1c5b0f20e5b72c43f540de48bb099c5d960a41b477c33b32d1c5c31e6112225c`) in the owner's archive folder, `sha256sum -c` OK there at 12:35:37, every file added under `adocs/data/` under 55 KB (the ledger copy, 54522 bytes, the largest), the suite in both builds green at the closing commit (`tools/gate.sh`, the coordinator's); the driver's remaining defects fixed with tests first and seen red (`read` calling `causes` and ending on its status, two mutants killed; `cmd_o_read`'s outcome row, DEC-395 (3); the `read` usage text; the claim-binary skip narrowed to E2 and E3), the self-test 131 ok and `test_s380_stage` `checks`, `paths`, `run` green in a PID namespace, `plan_prose_check.py` in its five modes and `tests/test_plan_citations.py` green; the two disclosures recorded as the files show them (E1 nine's census logged by three processes in turn, the set-aside first watcher, one block from the coordinator's correcting shell, the replacement watcher, 24.25 s of the run covered by neither file; the `read` verb's status 127, the readers then run by hand with the same file and arguments, their command lines recorded); `DEV_MANUAL.md` and `MANUAL.md` checked, neither changed; `adocs/data/README.md`'s rows for both scripts amended and seven rows added; `cmd_count`'s and `cmd_counts`' missing checks filed as S397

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
  S375's seven admitted probes, read since this was drafted, do not all: Leorik 2.4 less Weiss 1.1 is -6.9 (Altair),
  -80.1 (Bread), -7.6 (Counter), +2.2 (Drofa), +22.2 (Inanis), +70.5 (Marvin), -32.0 (Topple), three of seven
  higher on Leorik 2.4 (their A5 lines). One pair of anchors is not a test. It is why the test, E1 below, is worth
  its hours.

**The review sent part of it here.** `2026-12-03_claim-F05` named conditions that differ from the list's: a 12-move
general book there, `8moves_v3.pgn` here; 6-piece tables there, none here; 2'+1" on an i7-4770K there, 10+0.2 and
30+0.6 with twelve games at once on six cores here; and the anchors' own defaults, Stash v30.0's 100 ms move
overhead, FabChess's 25 ms, Weiss 1.1 without its tables. DEC-386 (7) closed the finding as a record and sent
measuring the conditions to this study.

**The owner asked for it** on 2026-12-02: "why the anchors disagree (after the second control)" (`status.md`, the
21:05 entry). DEC-385's consequences: the release is rated again on the whole set at both controls. How that run is
designed is what this study can inform, and only inform.

## Method, fixed before any game file is opened

Drafted 2026-12-03 from 09:30 CET by an agent briefed by the coordinator, reviewed by the implementer from 14:57 and
corrected in place to the coordinator's rulings on the implementer's points (the two sections at the end). No game
file was parsed; the figures above are the recorded readings' and the review's, and the Q of 58.1 is arithmetic on
S152's table.

### (a) When, and what it may touch

- This section, with the coordinator's rulings, is committed before any script of this step opens a game file.
  **No game file is opened before S375's last run is read**, so nothing found here can bear on a reading still being
  taken: the coordinator makes the method commit only after that reading, and no script opens a game file without
  that commit (review 1, F2 (vi)). Scripts and their self-tests on planted games may be written before; they are
  committed after the method commit, and every mode that opens a game file or reads a result refuses unless
  `S380_causes.py`, `S380_stage.sh` and the S379 and S152 scripts they import are HEAD's blobs.
- **The ledger**, `.tuning/s380/ledger.tsv`, is one history for the step, whatever the method's text (review 3,
  R1). The method commit is one commit: the earliest commit in which the step file carries the end-of-method marker.
  The gate requires the working tree's gated text (the method, the `accepts:` block and the `excludes:` block) to
  equal that commit's, refuses any later commit that changed it, naming that commit, and refuses a `--method` that
  is not the method commit; a revision of the method after its commit is not something a flag allows: it needs the
  coordinator's ruling and a change to this rule in the open. Stages and readers run only from the repository's main
  worktree. Every data-opening mode checks the scripts'
  blobs, then writes its intent (its inputs named, none opened) before it opens any data, and its outcome (each
  input's sha256) after (N4, N8). A run that ended without an outcome may be run again under the same scripts; under
  others only with `--supersede "<the coordinator's reason>"`, which the stage passes through for every stage, O
  included, and the reading prints every such change. A game stage's units (an E1 hub, E2, E3) are recorded
  `launch` and `played` by the stage, and `valid` or `void` by the stage's read once S152's census is read (N1);
  readers take only units recorded `valid`. The reading prints the ledger's sha256, and the ledger is copied to
  `adocs/data/` with the reading.
- No recorded reading is re-read. S152's and S375's verdicts stand as read (DEC-385 (2) to (4), DEC-382 (7)). No
  anchor is added or removed (DEC-385 (3)). Every re-solve, re-anchored mean or share computed here is a diagnostic,
  labelled so in its file's header, and never R.
- `rating.sh`, `references.tsv`, the book and the adjudication line are not changed. New games are played by
  `adocs/data/S380_stage.sh` in the form of `adocs/data/S152_reading.sh`'s probe stage: fastchess under `rating.sh`'s
  settings (10+0.2, Hash 128, concurrency 12, `-recover`, the adjudication line, `8moves_v3.pgn` drawn at random),
  refusing to start if `rating.sh`'s adjudication or book line has moved. An option an experiment changes is passed
  to that one engine in that one stage, and the stage prints it in its banner.
- **Chesso in E2 and E3 is the claim's engine**, the binary S375 preserved under `.tuning/coord/S375/engine/`
  (sha256 `e2841017...`, checked at launch), whatever HEAD holds by then: S368 and S126 change `src/` after S375's
  last run, and these games are compared with S152's pairings.
- **Nothing is chosen after data are seen.** Every threshold, category, analysis, replicate count and seed is fixed
  in this file. The rules here that depend on data are applied by code committed before the data are opened,
  checked by ancestry and the scripts' blobs, recorded in the ledger and applied once: C5b's median split, E3's
  trigger (C5c on the second control), the void and replay rules of (e), and O's split, which the calibration
  writes by code into the price file O's stage reads. No analysis is added after a game
  file is opened; one a reader would want is a later step.
- **Provenance.** Every output of every stage and of the reader carries in its header the method commit, each
  script's sha256 and each input's sha256; every reader refuses an input whose header is not the one it was asked to
  read; a resume refuses another provenance (O's by S379's `same_run`).

### (b) The data that exist

- **S152's two runs**, 6012 games each, chesso against the nine at 668 a pairing.
- **S152's probes**: FabChess v1.16 BMI2, Nawito 22.07 and Puffin 5.0, admitted, each 200 games against Leorik 2.4
  and 200 against Weiss 1.1 at 10+0.2 under `rating.sh`'s settings.
- **S375's probes** in the same form: Inanis 1.5.0, Drofa 3.1.0, Marvin 3.5.0, Altair 3.0.0, Counter 3.7, Topple
  0.7.5 and Bread 1.6.0 admitted; and its extension runs, once read.
- **Read for nothing**: the probes their own candidates voided or that were rejected, Amoeba 3.4 and Supernova 2.4
  (S152), Pingu 4.0.0, Amoeba 3.1 and Monolith 2 (S375; Monolith's games are clean, and it is not an anchor).
- **Recorded readings as tables only**: S240 (five anchors, `1680439`) and S267 (six, `81db9a3`). S088's is read only
  with its different conditions stated beside it (Hash 64, one-sided resignation).
- **The book lines, from the scheduler** (fastchess `daa3ea2`: the book shuffled with a seed drawn per run, truncated
  to `-rounds` lines, the next index taken for each pairing of each round). In S152's runs and S375's extension each
  pairing plays the same 334 lines once with each colour (nine and seven pairings, gcd with 334 is 1); the two
  controls share about 3 lines by chance (334 x 334 / 34700). In a probe each bridge plays its own 50 lines, four
  games each (two pairings, 100 rounds, gcd 2). The reader proves this from the games before it reads anything else
  (C5a).

### (c) The causes, each with its test

**One rule for all six.**

- **The bootstrap unit is the book line.** Before any statistic the reader derives each game's line from its
  `{book}` moves and groups each run's pairings by identical line sets. A replicate draws each group's lines with
  replacement, once for every pairing of the group, independently per run and per group, and takes every game on
  each drawn line. A run whose pairings' line sets overlap only in part, which the scheduler cannot produce, is
  resampled within each pairing instead, flagged beside every interval it enters. **B = 2000 replicates**, the seed
  fixed in the script; every interval is the replicates' 2.5 and 97.5 percentiles.
- **The solves.** Every point figure is ordo's. Each replicate's solves come from a formula: the logistic at ordo's
  scale (76 % at 202, `ordo -z`), ordo's fitted white advantage applied game by game, the expected score set equal to
  the observed (ordo's default solve, not maximum likelihood); a pool (E1) is fitted the same way. A run whose formula
  solve differs from ordo's printed solve by more than **0.15** for any anchor has its intervals read "not separated
  (solver)", counted. One function carries that tolerance and the failed-fit rule of (e) for every part.
- **Adjustments.** Where a cause gives an adjustment of the solves that fits nothing to the offsets, the reading
  prints Q and tau squared before and after it and **Delta tau squared = tau squared before less after**, both from
  the DerSimonian-Laird moment estimator untruncated (negative allowed; the truncated figures beside), with its
  interval: the replicates' 2.5 and 97.5 percentiles re-centred on the point (each replicate less the replicates'
  mean plus the point), because a replicate adds a draw of game noise to each solve and so shifts each side by its
  own within-variance (review 1, F4). The share (Delta over before) beside. The interval errs toward "not shown":
  the reviewer simulated 0.021 and 0.034 in all against the nominal 0.05, at C5b's and C1c's sizes (review 2, N7),
  and the coordinator accepted it as conservative. The self-test asserts each side at most 2.5 % plus a tolerance of
  1.0 point, and the two sides within 1.5 points of each other (the un-centred form reads 0.3 % and 3.0 % there and
  fails it), and prints its rates; the count gives the adjustments' share of the chance figure as "at most". A fitted slope is judged by its own interval and by a permutation of the regressor across the
  anchors (all 9! = 362880 at n = 9; 20000 drawn at n = 16, the seed fixed), the share of its fit beside, because a
  slope fitted to the same offsets removes tau squared even when it explains nothing. The shares are not additive:
  the causes overlap, and the reading says so beside them.
- **Sets and controls.** Each part reads S152's nine at each control and, where its data exist, S375's pooled set at
  each control S375 played: one verdict line per part, set and control. A part built on measurements taken at
  10+0.2 (C1c, C1d, C2's re-anchored residual) is read at 10+0.2 only; at 30+0.6 its figures are printed as "10+0.2
  measurements applied across controls", described only.
- **The words, by kind.** Every part has one kind and the reading uses its words and no others:

| kind | words | rule |
|---|---|---|
| adjustment | shown to remove, shown to add, not shown, not separated | Delta tau squared's interval wholly above 0, wholly below 0, holding 0; the adjustment cannot be computed |
| paired experiment | shown, not shown, not playable here | the difference's interval excludes 0, holds 0; an arm void by forfeits |
| test | shown, not shown | the interval excludes the null value or the statistic passes its 95 % point; otherwise |
| replay | persists, regresses | C5c's rule |
| descriptive | described, no verdict | printed only |

| part | kind |
|---|---|
| C1a, C1b at 10+0.2, C2, C3a, C3b, C6, the replays of E2's default arms | test |
| C1c, C4b, C4c, C5b's balanced half, C1d's three differences applied to the nine | adjustment |
| C1d | paired experiment |
| C5c, E3 | replay |
| C3c, C4a, C5a, C1b at 30+0.6, C1c's fitted slope, C4c's dispute shares, the diagonal Q's of C6 and C2 | descriptive |

**C1. The list's ratings, for these versions under these conditions.**

- *C1a, zero cost: persistence.* Each anchor's offset, re-centred on the anchors the two readings share, in S152's
  two controls (nine; one engine, two seeds), in S267 and S152 at 10+0.2 (six), and in S240 and S152 at 10+0.2
  (four, described only). The correlation across each pair of readings with its 95 % interval (Fisher's z on n - 3);
  shown when it excludes 0. S375's pooled solves of the nine are S152's own games solved again and enter no
  correlation. An offset that persists across chesso's versions and both controls belongs to the anchor: its list
  rating here, the conditions here, or a style every chesso version meets.
- *C1b, zero cost: the bridges.* Each admitted probe's solve on Leorik 2.4 less its solve on Weiss 1.1, the ten,
  each first reproduced as its A5 line on its own day's page and then solved on the claim's page of 2026-11-28, and
  chesso's at each control. The ten are a fixed list (each probe's directory and its PGN's sha256); the reader
  refuses another set. The statistic: the random-effects mean of the ten differences (DerSimonian-Laird, each
  difference's error from the line bootstrap within each bridge's 50 lines) with its Hartung-Knapp interval (t on
  n - 1 df), the bridges' list gap not holding here when it excludes 0; the fixed-effect mean beside. Chesso's
  difference at 10+0.2 is read against the prediction interval for one more engine (the between-probe tau squared,
  the mean's error and chesso's own, t on n - 1 df): shown when it falls outside. At 30+0.6 the same figures are
  described only, no verdict: the probes played at 10+0.2 (review 1, F5). Q over the ten is C2's zero-cost part.
- *C1c, E1: the anchors' ratings here, from games among themselves.* ordo over the anchor-against-anchor games
  alone, E1's and the admitted probes', `-W -D`, the pool's average fixed at the set's mean list rating on the
  claim's page; for each anchor, delta d_k = its list rating less its rating here; Q of the deltas, described. Then
  **re-anchoring**: S'_k = S_k - d_k, chesso solved against each anchor's rating here, its error from one bootstrap
  that resamples chesso's games and the pool's together, so the deltas' pool constraint is carried. C1c's verdict is
  Delta tau squared of the re-anchored solves against the list-anchored, an adjustment that fits nothing. Because
  the deltas average 0 over the set, re-anchoring leaves the mean unchanged and moves only the spread: a diagnostic,
  never R. The slope of the offsets on the deltas, corrected for attenuation by the deltas' bootstrap variance, is
  printed beside with its permutation p and its share of fit, described only: estimated deltas carry error, so an
  uncorrected slope falls below 1 even when list error is the whole cause. E1's games are played under the conditions here, so C1c measures each anchor's list
  rating not holding here for any reason, the conditions included; C1d measures three conditions alone. Read on the
  nine at 10+0.2 after E1's first stage, and on the sixteen after its second.
- *C1d, E2: F05's conditions, one at a time.* Paired arms against chesso, all in one stage so they share the
  machine and the hour, each configuration entered as its own opponent: Stash v30.0 at its default `Move Overhead`
  100 and at 20; FabChess at its default `MoveOverhead` 25 and at 5; Weiss 1.1 with `SyzygyPath` empty and set to
  the 3-4-5 tables under `~/syzygy/` (the list's 6-piece tables are not on this machine). The changed overheads are
  the defaults scaled by 0.2 over 1, the ratio of the increments here and on the list, so each takes the same share
  of the increment as it does there. **335 rounds**, so that with six arms (gcd(6, 335) = 1) every arm plays the
  same 335 lines once with each colour: 670 games an arm, 4020 in the stage. The statistic is the difference of the
  twins' solves (one sweep over the stage's games, each arm fixed at its list rating in turn, as `rating.sh` solves a
  gauntlet), its interval from the line
  bootstrap drawn jointly for both twins, so the line effect cancels; its resolution is under +/-31, the figure for
  two independent solves of S152's near-mark ordo95, 21.5 to 24.2. The nine's solves at 10+0.2 moved by the three
  differences give C1d's Delta tau squared. An arm over 1.0 % of its own games in time forfeits is "not playable
  here" (a described line), and its twins' comparison reads "not separated (arm not playable)", as does the replay
  line of a default arm not playable; with no twin pair playable, C1d's adjustment reads "not separated" (it cannot be
  computed); chesso over 1.0 % voids the stage (S152's clause (2)). C1d has no 30+0.6 line. **The default arms are S152's
  pairings played again** at 10+0.2 with a new seed: each is read against S152's recorded solve, the difference with
  its interval, a test (shown when it excludes 0), and C6's direct measure of one solve's repeatability.

**C2. Non-transitivity between engines.** What C1c leaves: the generalised Q of the re-anchored solves with the
covariance of the joint bootstrap's replicates, as C6's, on n - 1 df (no slope is fitted), shown when it passes its
95 % point; the diagonal Q with the combined errors beside, described (review 1, F14); and E1's own fit, whether the
anchors score against each other as one rating each allows: its residual chi-squared over the pairs on pairs less
free ratings degrees of freedom, shown when it passes its 95 % point. Zero-cost part: Q over C1b's ten differences,
the triangles of each probe, Leorik 2.4 and Weiss 1.1, shown when it passes its 95 % point.

**C3. The rating scale at large differences.**

- *C3a, zero cost*: the slope of solve on list rating with its interval (t at n - 2) at each control, over the nine
  (recorded 0.0756 and -0.0034) and over S375's pooled set. The regressor holds the list's own error, which tilts the
  slope by itself: the slope expected under list error alone, tau squared over the list ratings' variance from that
  set's own tau squared (an upper figure), is printed, and the line reads shown only when the t interval lies wholly
  above that figure or wholly below 0 (review 1, F1). A seeded simulation in the self-test, no scale effect and
  anchors scattered with tau 39, shows the false "shown" rate near 5 %. And over S375's seven alone,
  all within 14 list points: C6's generalised Q, shown when it passes its 95 % point; a set with no large
  differences that still disagrees is not explained by the scale. Not their spread against the nine's, which sit
  on a range of 765 list points.
- *C3b, E1*: the slope of the anchors' ratings here on their list ratings, chesso not involved, over the nine and
  over the sixteen, its interval the regression's own t interval on n - 2 df from the residuals, which hold the
  anchors' scatter about the line and the games' noise together; shown when it excludes 1 (the list's differences
  compressed or stretched here). The pool bootstrap's interval is printed beside as game noise alone (review 1, F1).
  The same simulation shows its false "shown" rate near 5 %. It chains differences of 250 or less, so it measures a scale factor between the
  list and here, not the curve's shape at 600 points.
- *C3c, zero cost, described only*: the nine solved under the normal link (the score as the normal distribution
  function of the difference, scaled to ordo's 76 % at 202) instead of the logistic, Delta tau squared as the
  model's sensitivity; and per pairing the observed draw rate and White's score, printed. No draw model is fitted.
  The solved difference reproduces each pairing's score by construction, so the score is not compared.

**C4. Adjudication and draw rate per pairing.**

- *C4a, zero cost, described*: per pairing, games drawn (counted from results; fastchess's final-table `Draw` column is
  the share of pairs scored one point each, not of games: Stash v30.0's row reads 23.7 % where 193 of 668 games were
  drawn), resign and draw adjudications, normal endings, White's score.
- *C4b, zero cost*: each anchor solved again on its own pairing's games, its own white advantage and draw rate,
  against the set's own sweep: the shift per anchor, printed, and Delta tau squared.
- *C4c, stage O*: the final position of every adjudicated game, valued through S379's oracle module
  (`S379_oracle.py`, imported, never edited: its value function, its tablebase rule, its no-legal-move rule and its
  refusals, as they are), every position cold (`ucinewgame` before each), Stockfish at 1000000 nodes (DEC-030), one
  thread, its default hash. A resignation is disputed when v from the loser's side is -100 or better; a draw when |v|
  is 200 or more. Per pairing the share disputed, over that pairing's adjudicated games of that kind, described; the
  adjustment, each solve recomputed without the disputed games, Delta tau squared.

**C5. The opening book.**

- *C5a, zero cost, described*: the line structure of every run, proved from the games before anything else is read
  ((b)); the line sets' overlap across runs; per pairing the pentanomial and the share of pairs scored one point
  each.
- *C5b, stage O*: per line, |v| at the book exit from Stockfish through the same module, cold. Each anchor is solved
  again on the lines with |v| at or under the run's median |v| over its lines and on the rest, the same lines for
  every anchor: Delta tau squared when the balanced half alone is used (an adjustment that fits nothing), and Q over
  the anchors' differences, balanced less unbalanced, a line-by-anchor interaction, shown when it passes its 95 %
  point.
- *C5c, zero cost first: replay.* Leorik 2.1 (-82.8 at 10+0.2) and Leorik 2.4 (+58.1), the largest offsets, read
  first on S152's second control, which played the nine again with a new seed and new games. **Persists** when the
  second control's offset has a 95 % interval (its line bootstrap) that excludes 0 with the first offset's sign;
  **regresses** when the interval holds 0, or excludes it with the other sign (the line then says the sign
  reversed). The second control changes the control and the seed together: a
  persistence there is the stronger evidence, since the offset survived a new draw of lines and games and a new
  control at once; a regression there cannot say which of the two moved it, and needs E3 to separate them. **E3 is
  played only if either anchor regresses**: the two anchors replayed at 10+0.2, 335 rounds (gcd(2, 335) = 1, every
  line once with each colour), 670 games each; the replay's offset is its solve less S152's R at 10+0.2, its
  interval from the replay's bootstrap and R's, read in the same words; beside it, the replay's Leorik 2.4 less
  Leorik 2.1 against the claim's 140.9, which cancels a shift between the days. Under a pure draw effect the replay
  is centred on 0 with the pairing's error; that expectation, the claim's own bootstrap error of the two offsets, is
  printed before the replay's games are read.
- *C5d, E4, not admitted* (the coordinator, 2026-12-03); the text stands for the record. Weiss 1.1, the anchor whose
  list rating is nearest 3000, played on `8moves_v3.pgn` and on `noob_3moves.epd` (whose "balanced" is its own
  description, not a finding), the difference of the two solves. Were it admitted: the two books as two fastchess
  processes launched together at concurrency 6 each, or back to back in a drawn order with that caveat; one anchor
  cannot tell a book effect on R from one on the disagreement.

**C6. Plain sampling.** Zero cost: each solve's error from the line bootstrap; Q with ordo95 alone, with ordo95 and
the list's error, and with the bootstrap's error and the list's, each against chi-squared on n - 1 df, described;
and **the generalised Q**, with the covariance matrix of the solves from the same B = 2000 replicates, about the
generalised-least-squares mean, against chi-squared on n - 1 df, because the solves of one run share their lines
and their errors covary. A test like the others: **"heterogeneity beyond sampling: shown"** when the generalised Q
passes its 95 % point, "not shown" otherwise; no line reads sampling as the cause (review 1, F3; nothing is
attributed by elimination). E2's default arms, and E3 if played, measure one solve's repeatability directly.

### (d) The experiments

| | what | games | control | why |
|---|---|---|---|---|
| O | Stockfish on book exits and adjudicated final positions, cold | none; each distinct position once across the sets: 334 exits a run (668 for S152), 10065 S152 final positions, S375's 334 and about 3930 at 10+0.2 and about 4232 at 30+0.6, S152's games inside S375's two pooled files not valued again | n/a | C4c, C5b |
| E1, the nine | anchor against anchor | 11 new pairs, 200 games each, 2200 | 10+0.2 | C1c, C2, C3b |
| E1, the seven | each of the seven against Puffin 5.0, FabChess 1.16 and Stash v30.0 | 21 pairs, 200 games each, 4200 | 10+0.2 | C1c, C2, C3b on sixteen |
| E2 | F05's conditions | 3 anchors, 2 arms of 670, 4020 | 10+0.2 | C1d, C6 |
| E3 | replay, only on C5c's trigger | 2 anchors, 670 each, 1340 | 10+0.2 | C5c |
| E4 | not admitted | (2 runs of 668) | | (C5d) |

**E1's pairs, the nine.** The nine pairs within 250 list points of each other number 17. S152's probes played six of
them (Leorik 2.4 and Weiss 1.1 each against FabChess, Nawito and Puffin), so E1 plays 11: Blunder 7.1.0 and Leorik 2.1;
Leorik 2.1 and Blunder 8.5.5; Leorik 2.1 and Nawito; Blunder 8.5.5 and Nawito; Blunder 8.5.5 and Leorik 2.4; Nawito
and Puffin; Leorik 2.4 and Weiss; Puffin and FabChess; Puffin and Stash; Weiss and Stash; FabChess and Stash. fastchess
plays no list of pairs, so they are five gauntlets with a hub as seed, one after another in one stage, 100 rounds
each: Leorik 2.1 (Blunder 7.1.0, Blunder 8.5.5, Nawito), Puffin (Nawito, FabChess, Stash), Blunder 8.5.5 (Nawito,
Leorik 2.4), Weiss (Leorik 2.4, Stash), FabChess (Stash). One pair at 200 games carries near 21 Elo of game noise,
one standard error, near an even score (S152's note on A5), so each anchor's rating here, from one to five pairs, is
known to roughly +/-18 to +/-41 at 95 %; Blunder 7.1.0's, from its one pair, is the loosest.

**E1's pairs, the seven** (the coordinator's ruling on P17). Each of Inanis 1.5.0, Drofa 3.1.0, Marvin 3.5.0, Altair
3.0.0, Counter 3.7, Topple 0.7.5 and Bread 1.6.0 against Puffin 5.0, FabChess 1.16 and Stash v30.0: three gauntlets
with Puffin, FabChess and Stash as hubs against the seven, 100 rounds each (gcd(7, 100) = 1, every pair all 100 lines
once with each colour). With their probes' 400 games each of the seven is rated here from five opponents, about
+/-18. The 21 pairs among the seven and the pairs with Nawito (251 to 265 list points away) are not played. A stage of
its own, played after the nine's stage is read, whatever that reading shows.

Every E1 game is played under the probes' settings, before S371 lands (ruling 3), so the probe games pool with them.

**Order, fixed now**: the zero-cost analyses (C5c's first reading among them); then O; then E1 for the nine, read;
then E1 for the seven; then E2; then E3 only if C5c reads "regresses" for either anchor on the second control. E4 is
not played.

### (e) Stops, refusals and enforcement

- **The abort rule** of every game stage is S152's (1) to (7) by reference, with S152's census read before anything
  of the stage is opened. Every unit (an E1 hub, E2, E3) is its own fastchess run. A unit's
  void includes S152's clause (2) by the claim's `tools/forfeit_report.py`: an engine over 1.0 % of its own games
  voids the hub or the run, except an E2 arm other than chesso, which is "not playable here". **No replay starts
  inside a stage**: a void ends the stage at once with its own marker naming the unit, and the coordinator launches
  the stage again through the same checks; the stage plays the units the ledger holds no valid run or two voids of.
  A launch is recorded `launch` with the unit's directory and the stage's console, its games `played` once every
  pairing holds 2 x rounds games (a short PGN is a `void` with that reason, review 3, R5). Any exit of the stage
  between a unit's `launch` and its `played` -- a `fail`, SIGTERM from the ceiling or the owner -- records that unit
  `void` with its reason from the stage's own exit trap (R2). **The ruled stop is SIGTERM to the stage's process
  group** (the group of the first PID of the preflight's `run pids` line): fastchess, kept in the foreground as the
  claim's harness runs it, and its engines die with it, and the trap then records the unit void within seconds; a
  TERM to the stage alone waits until fastchess ends, because bash defers a trapped signal until its foreground child
  returns (review 4); where the ledger cannot be written then (SIGKILL, power),
  `abandon` closes it, which is refused for a unit that has `played`, reads the console the launch recorded and no
  path a caller gives, is refused while anything the stage would see is alive or that console holds a marker, and
  counts as a void (R3). A `query` says which state a unit is in, "launched, not played" (abandon) or "played,
  unread" (the stage's read). The stage's read applies S152's census to the census file the launch recorded and
  printed for its watcher (the console's name with `.census`), never to an argument, and records each played unit
  `valid` on its STANDS line, and `void` on its VOID line, on any of its REFUSED lines, or when that census file does
  not exist once the run has ended ("no census was taken"; review 4, F1). Only an outcome that is none of these (a
  traceback, an unknown line) ends the read with an error and no event; for it, and for anything no rule foresaw,
  the one way out is the coordinator's void by ruling, `unit --event void --ruling --why "<reason>"`, recorded as
  such in the ledger and printed as such in the reading. A census void allows one more launch (N1). A unit void twice is not launched again: its
  pairs are dropped, the stage's marker names them, and the stage's read, reaching the reader with nothing to play
  (N6), prints "not played (void twice)" for every part that needed them, with the changed degrees of freedom,
  counted; E2 or E3 void twice writes C1d's, its replays' or C5c's lines as "not separated (void twice)", so the
  count is whole. Every ceiling the sheet arms is the one the stage's `check` prints for that launch (N10). The orphan
  check runs before every unit's launch, inside a stage too. Every ceiling is at least twice its own launch's
  expected time.
- **Enforced by the stage, not by the operator**: it refuses E3 without the trigger line in the zero-cost reading
  file whose header names the method commit; E4 always; any control but 10+0.2; a chesso binary that is not
  `e2841017...`; an option value that is not the ruled one; an anchor binary whose md5 is not `references.tsv`'s; an
  E2 binary whose option list has no line with the option's name, type and default, whatever follows the default
  (Stash `Move Overhead` spin 100, FabChess `MoveOverhead` spin 25, Weiss `SyzygyPath` string empty), matched by a
  function the self-test checks against the binaries' own lines, captured when the coordinator opens a window; and a launch while any engine, snapshot or fastchess is alive.
- **Each refusal, and what it does**:

| refusal | does | why |
|---|---|---|
| the method gate (ancestry or the method's text) | stops every script | nothing is read under another method |
| an input whose provenance header is not the one asked for | stops that reading | a wrong input is a wrong measurement; the way through is its stage run again |
| a run's line structure outside the scheduler's two | resampled within each pairing, flagged | the run is still read, with the flag beside every interval |
| the formula over 0.15 from ordo for an anchor | that run's intervals read "not separated (solver)", counted | the point figures stand; only the intervals lose their basis |
| O: a game the two replays disagree on | dropped and counted, as S379's RP1; O stops over 5 % | one game's text says nothing of the rest; many say the converter is wrong |
| O: an engine answer without score and pv, or with bounds only | stops naming the game and the ply, resumed with `--resume` after the coordinator's look | the instrument is broken; S379's rule |
| the census reader's VOID, any REFUSED line, or the recorded census file absent once the run has ended | every unit the launch played recorded void; played again once | abort clause (4); the path is the launch's own, so no refusal can be a slip (review 4, F1) |
| the census reader gives none of those (a traceback, an unknown line) | the read ends with an error and no event; the coordinator's void by ruling (`unit --event void --ruling --why`) is the one way out, printed as such in the reading | no rule decides it; a ruling does, in the open |
| an E2 arm over the forfeit rate | that arm "not playable here", counted | ruling 4 |
| a replicate whose fit fails (a player scoring all or nothing in the draw) | that part reads "not separated", the failed fits counted beside | dropping the replicate would bias the interval |
| a probe whose `manifest.tsv` names another binary than `references.tsv`'s row | stops that reading | its games are not the anchor's |
| a hub, E2 or E3 void twice | dropped, counted, "not played (void twice)" or "not separated (void twice)" | the ledger refuses a third launch |
| O's raw file without O's DONE marker, of another PGN, or whose valued and listed-refused positions are not the positions expected | stops that reading | an incomplete file would read unvalued positions as undisputed |
| a probe set other than the fixed ten, or a probe PGN whose sha256 is not the list's | stops that reading | another set is another measurement |
| a script that is not HEAD's blob, or a mode run again under other scripts without `--supersede` | stops that run | the code is part of the pre-registration |

### (f) What the reading counts

The reading prints the number of verdict lines it makes and the number expected to read "shown" by chance if
every null held: the sum of each line's own null rate, the formula printed, 0.05 for a test, an adjustment (2.5 %
each way) or a paired experiment, 0.025 for a replay ("persists" is one-sided); a line that cannot read "shown", and
a described one, is left out. **No correction for multiplicity is applied**, and no part is read as more than its
own line. At the plan above it makes 41 verdict lines without S375's 30+0.6 (48 with it), and two more if E3 is
played; about 2.0 would read "shown" by chance (39 x 0.05 + 2 x 0.025; 2.35 with S375's 30+0.6). By part: C1a 2,
C1b 2, C1c 2, C1d 4 (three pairs and the adjustment), E2's
replays 3, C2 5, C3a 4, C3b 2, C4b 3, C4c 3, C5b 6, C5c 2, C6 3; S375's 30+0.6 adds C3a 2, C4b 1, C4c 1, C5b 2 and
C6 1.

## Cost

**Agent days: 2.5 to 4.** The pre-registration's rulings, about 0.5; the zero-cost scripts and their self-tests, 1 to
1.5; the experiment stage, 0.5 to 1; the reading and the recommendation, 0.5 to 1.

**Machine**, hours of wall time, re-derived whole after the rulings:

| stage | low | middle | high | source |
|---|---|---|---|---|
| zero-cost analyses | CPU minutes | | | about 70 ordo solves without `-s` (milliseconds each), 2000 replicates a set and the permutations in Python, one core, while no match plays |
| O: S152's 668 exits and 10065 final positions, S375's 10+0.2 334 exits and about 3930 (S152's 84.0 % adjudicated), 14997 | 1.13 | 1.64 | 2.13 | seconds a position a worker, six workers: 1.63 (DEC-030's mean), 2.36 (S018's six-worker run scaled to 1000000 nodes), 3.06 (DEC-030's worst times S018's factor); the calibration on this machine first, the stage re-priced from it and split by run if it then passes four hours |
| O: S375's 30+0.6, about 4232 more | 0.32 | 0.46 | 0.60 | the same |
| E1, the nine: 2200 games, five hubs | 1.67 | 1.80 | 1.94 | S152's probes, 1317 to 1171 games an hour, mean 1222; S375's slowest probe, 1132, for the high figure, because each hub adds a start and a tail |
| E1, the seven: 4200 games, three hubs | 3.19 | 3.44 | 3.71 | the same |
| E2: 4020 games | 2.73 | 2.88 | 3.09 | the claim's 1393.7 games an hour at 10+0.2 (S152's record), within S152's pre-registered 1299 to 1470 |
| **the admitted stages: O (S152, S375 10+0.2 and 30+0.6), E1 both, E2** | **9.04** | **10.22** | **11.47** | five stages, each under four hours |
| E3, only on its trigger: 1340 games | 0.91 | 0.96 | 1.03 | as E2 |
| with E3 played | 9.95 | 11.18 | 12.50 | |
| E4, not admitted: 1336 games | 0.91 | 0.96 | 1.03 | for the record |

The draft's 6.4 hours (O 1.76, E1 1.80, E2 2.88 at the middle) grows to 10.22: E1's second stage adds 3.44 (the ruling
on P17), S375's 30+0.6 in O 0.46 (round 7), O falls by 0.12 (334 exits a run, P1), E2 is 4020 games where it was 4008.
Review 1 (F11) found that the code valued the claim's finals a second time inside S375's pooled file, about 20045
positions and 2.84 h at the high figure; O now values each distinct position once, and its figures are the 14997
above and S375's 30+0.6 about 4232, about 19229 in all and 1.45, 2.10 and 2.73 h, an upper count (positions that
coincide across sets are valued once). The calibration re-prices O before it is played and splits it by run,
by code, if it passes four hours.

**O's oracle figures were measured on the MacBook** (DEC-030 and S018 predate the workstation, DEC-049). If S379 has
not calibrated Stockfish here first, O starts with the same calibration of at least 60 positions, and its stage is
re-priced from it. Every stage of this step is under four hours at the high figure. Nothing at 30+0.6 is played in
this study (ruling 1).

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
- No verdict line is read as more than itself; the count of lines is printed and no correction for multiplicity is
  applied.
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

## Ruled by the coordinator, 2026-12-03, on the choices above (before any game file was opened)

1. **Experiments: the zero-cost analyses, O, E1 and E2**, each stage under four hours; E3 and E4 only by the order's
   rules; nothing at 30+0.6 in this study.
2. **S375's admitted anchors: included** in E1 and O. Seven were admitted on 2026-12-03: Inanis 1.5.0, Drofa 3.1.0,
   Marvin 3.5.0, Altair 3.0.0, Counter 3.7, Topple 0.7.5, Bread 1.6.0 (`references.tsv` at `955e1a3`). E1 and O are
   re-priced for them.
3. **The harness: A**, before S371 lands, directly after S375's last run, on the claim's harness, the orphan check
   before every launch.
4. **E2's changed values: the scaled values**, Stash v30.0's `Move Overhead` 20 and FabChess's `MoveOverhead` 5; an
   arm voided by forfeits is recorded as "not playable here".
5. **E2: paired arms** in one stage.
6. **O: S380 runs O** and skips what S379 scored at the same limit.

## The implementer's points on the method, 2026-12-03 (as handed back; the coordinator's rulings on them follow)

Read against the method above, against `rating.sh`, `adocs/data/S152_reading.sh`, the S152 and S375 records under
`adocs/data/`, and the source of the installed fastchess (`git -C /home/max/ws/fastchess show daa3ea2:<path>`). No
game file was opened. Each point says what would not be signed, the evidence, and a proposal.

**P1. Every pairing of a run plays the same book lines; the method assumes it does not.** In fastchess `daa3ea2`
(its own tree, `/home/max/ws/fastchess`, not this repository) the book is shuffled with a seed drawn from
`std::random_device` per run, unless `-srand`; then truncated to `-rounds` lines, in the book's setup; and the
scheduler takes the next index for each pairing of each round, modulo the truncated size, in its next-pairing and
fetch-id functions (the tournament config, the opening book and the base scheduler sources). S152's runs: nine pairings, 334 rounds, gcd(9, 334) = 1, so **each pairing plays
each of the same 334 lines once with each colour**. The two controls drew different seeds: about 334 x 334 / 34700 =
3.2 lines in common, expected (`8moves_v3.pgn` holds 34700). S375's extension: seven pairings, gcd 1, the same
structure. A probe: two pairings, 100 rounds, gcd 2, so each bridge plays its own 50 lines four times each.
Consequences: (i) C5a's "which lines each pairing drew" is fixed by the scheduler; (ii) C5b's regressors are the
same number for every pairing (mean |v| over the same lines) or zero by construction (mean v from chesso's side, each
line played with both colours), so the regression cannot be fitted; (iii) the pair bootstrap "per pairing" treats
pairings as independent where their errors share the line draw, which mis-states Q's and tau squared's intervals;
(iv) O's book exits are 334 a run, not up to 3006. *Proposal:* the reader derives the line of every game from its
`{book}` moves and groups each run's pairings by identical line sets before any statistic, refusing a partial
overlap; **the bootstrap unit is the line**: each replicate draws each run's lines with replacement, once for every
pairing that shares them, independently per run and per group; C5a keeps the pentanomial and the pairs scored one
point each, and reports the line sets' overlap across runs; C5b is P2's balanced-half adjustment; O is re-priced
(P16).

**P2. C5b replaced by an adjustment that can be measured.** Per line, Stockfish's |v| at the book exit (O). Each
anchor is solved again on the lines with |v| at or under the run's median |v| and on the rest, the same lines for
every anchor: the change in tau squared when the balanced half alone is used (an adjustment that fits nothing to the
offsets), and Q over the nine per-anchor differences (balanced less unbalanced), a line-by-anchor interaction, shown
when Q exceeds its 95 % point. Mean v from chesso's side is dropped.

**P3. A fitted adjustment removes tau squared when it explains nothing.** C1c's regression and C5b's "offsets
regressed on them" fit a slope to the same nine offsets. A regressor of pure noise removes about 1/(n - 1) of the
variance in expectation, and a bootstrap that resamples chesso's games keeps the regressor fixed, so its interval can
exclude 0 for noise. *Proposal:* the share-of-tau-squared verdict applies only to adjustments fitted to nothing in
the offsets; a fitted slope is judged by its own interval and by a permutation of the regressor across the anchors
(all 9! = 362880 at n = 9, 20000 drawn at n = 16, the share's permutation p printed), its share printed beside.

**P4. C1c's "pure list error predicts a slope of 1" does not hold with estimated deltas.** The deltas carry E1's
error, +/-18 to +/-41 at 95 %, so the fitted slope is attenuated toward 0 by var(d) / (var(d) + mean se squared) even
when list error is the whole cause: "1 against 0" does not separate the two. *Proposal:* test the slope of 1
directly, fitting nothing: **re-anchor**, S'_k = S_k - d_k, chesso solved against each anchor's rating here, its
error from one bootstrap that resamples chesso's games and E1's (and the probes') together, so the deltas' pool
constraint is carried; Q and tau squared before and after, the change with its interval. Because the pool's average
is fixed at the set's mean list rating, the d_k average 0 and re-anchoring leaves the mean unchanged and moves only
the spread (a diagnostic, never R). The fitted slope with an attenuation correction (reliability from the bootstrap
variances) is printed beside, no verdict. C2 is then the residual after re-anchoring: Q on n - 1 df (no slope is
fitted) with the combined errors. The inference reads "the anchor's list rating not holding here, for any reason, the
conditions included": E1's games are played under the same conditions, so C1c absorbs what C1d measures.

**P5. Verdict words exist for three kinds of part; accept (4) asks one for every part.** (c) fixes words for an
adjustment, a paired experiment and E3. C1a, C1b, C3a, C3b, C3c, C4a, C5a and C6 have none. And a share can be
negative: Stash v30.0's offset is -34.4, so an E2 arm that makes Stash stronger moves it further from R; "shown"
would then read as an explanation. *Proposal:* the statistic is **Delta tau squared = tau squared before less after**
(always defined; the ratio is not when DerSimonian-Laird truncates at 0), the share printed beside; words by kind:
adjustment "shown to remove" / "shown to add" / "not shown" / "not separated"; paired experiment "shown" / "not shown"
/ "not playable here"; test (C1b's common difference, C3a's and C3b's slopes, every heterogeneity Q, C6) "shown" /
"not shown" against its stated interval or 95 % point; descriptive (C4a, C5a, C3c) "described, no verdict". A table
in (c) names each part's kind.

**P6. C1a compares offsets from different anchor sets and from the same games.** Each reading's offsets are from
its own R: S240 over five (four in common with the nine; Stash 21.0 is not), S267 over six, S152 over nine. An offset
from a five-anchor mean and one from a nine-anchor mean differ by the sets' composition. S375's pooled solves of the
nine are S152's own games solved again (`-W` and `-D` alone move them), so their persistence is by construction.
*Proposal:* offsets re-centred on the anchors two readings share; S375's pooled reading enters C1a only for anchors
with games of their own there, which have no earlier reading, so C1a takes nothing from S375; pairs read: S152's two
controls (nine, one engine, two seeds), S267 x S152 (six), S240 x S152 (four, described only); "belongs to the anchor"
adds "or to the conditions here".

**P7. C1b has no statistic and mixes two lists.** S152's three probes solved against 2026-12-02's page and S375's
seven against 2026-12-03's; a move of Leorik 2.4 or Weiss 1.1 on the list shifts every difference. No A5 record
carries an error. *Proposal:* each A5 reproduced first on its own day's page, then every C1b figure solved against
the claim's page of 2026-11-28; the statistic is the inverse-variance mean of the ten probes' differences with its
interval (the line bootstrap within each bridge's 50 lines), "the bridges' gap not holding here: shown / not shown";
Q over the ten differences is C2's zero-cost triangle test; chesso's difference at each control less the probes'
mean, with its interval. The voided or rejected probes (Amoeba 3.4, Supernova 2.4, Pingu 4.0.0, Amoeba 3.1, Monolith 2)
are read for nothing. Recorded now, concluding nothing: S375's seven differences are -6.9 (Altair), -80.1 (Bread),
-7.6 (Counter), +2.2 (Drofa), +22.2 (Inanis), +70.5 (Marvin), -32.0 (Topple), three of seven higher on Leorik 2.4
(their A5 lines); the "Why" bullet on S152's three should say so beside it.

**P8. E2's arms do not share lines at 334 rounds.** Six pairings, gcd(6, 334) = 2: arms in even slots play one half
of the lines and arms in odd slots the other, each line four times. Three twins cannot all sit in slots of one parity
(three even slots, three odd), so at least one comparison pairs nothing but the hour. *Proposal:* **335 rounds**
(gcd(6, 335) = 1): every arm plays the same 335 lines once with each colour, 670 games an arm, 4020 in the stage; the
difference's interval from the line bootstrap drawn jointly for both twins, so the line effect cancels; "near +/-31"
becomes an upper figure.

**P9. E2's default arms are replays, free.** Stash v30.0 at 100, FabChess at 25 and Weiss with no tables are three of
S152's pairings played again at 10+0.2 with a new seed. *Proposal:* each default arm's solve is read against S152's
recorded solve, the difference with its interval, as C5c's and C6's repeatability for those three anchors.

**P10. E3 repeats a replay that exists, and its trigger is degenerate.** S152's second control already played the
nine again with a new seed and new games: Leorik 2.1 -82.8 then -62.7, Leorik 2.4 +58.1 then +57.2. E3's trigger,
"C5b or C6 reads not separated", always fires as written (C5b, P1 (ii)) or can never fire (C6 has no such word).
*Proposal:* C5c is read first at zero cost on the second control, with C5c's own rule (the second control's offset
and its bootstrap interval); **E3 is played only if that reads "regresses" for either anchor**, E4 only if E3 does.
The replay's offset is its solve less S152's R at 10+0.2, its interval from the replay's bootstrap and R's; beside
it, the replay's Leorik 2.4 less Leorik 2.1 against the claim's 140.9, which cancels any shift between the days. E3
at 335 rounds (gcd(2, 335) = 1), each anchor every line once a colour, as in the claim.

**P11. C3c's predicted score equals the observed by construction.** ordo's default solve (not maximum likelihood;
`-M` forces that) sets each rating so a player's expected score is its actual score, and in the star, with one anchor
fixed, chesso's equation reduces to its pairing with that anchor. Shown on planted games (P12). Only the draw rate
and the colour split carry information, and a predicted draw rate needs a draw model no file here states. *Proposal:* drop the score comparison; per pairing the observed draw rate and White's score against
a draw model the script states from the literature (Davidson's), fitted over the run's pairings, described only;
beside, the nine solved under the normal link (Thurstone-Mosteller) instead of the logistic, Delta tau squared as
the model's sensitivity, described only. Or drop C3c.

**P12. The bootstrap's solve has no tolerance, and can have a tight one.** "A logistic formula whose centre is checked
against ordo's" names no limit. Measured on planted star PGNs (scratch, ordo without `-s`, under a CPU-second): the
logistic at ordo's scale (76 % at 202, `ordo -h` `-z`) with ordo's fitted white advantage applied game by game,
expected score set equal to the pairing's score, reproduced ordo's `-W -D` solve within 0.05 at scores from 44 % to
98 %, at white advantages of 5.5 and 104.8; without the white term it missed by up to 26 at 104.8. `-D` does not move
the centre. *Proposal:* replicates use that formula with the run's own white advantage; every point figure is ordo's;
the script refuses if any anchor's formula centre is more than `FORMULA_TOLERANCE` = 0.15 from ordo's printed solve;
pool fits (E1) use a Bradley-Terry solve at the same scale with the same white term, refused on the same tolerance
against ordo.

**P13. C6's chi-squared assumes independent solves.** The nine share their lines (P1), so their errors covary.
*Proposal:* C6 adds the generalised Q with the bootstrap's covariance matrix about the generalised-least-squares mean,
against chi-squared on n - 1 df; "sampling is the whole cause: shown" only if that Q is under its 95 % point,
otherwise "not shown". The three diagonal Q's as written stay beside.

**P14. C1c, C1d and C2 at 30+0.6 would apply 10+0.2 measurements to 30+0.6 solves**, which "What this step may not
conclude" forbids. *Proposal:* those parts read 10+0.2 only; at 30+0.6 the re-anchored figures are printed beside as
"10+0.2 deltas applied across controls", described only.

**P15. The sets each part reads are not named.** (c) says "the nine solves"; S375's pooled set is sixteen.
*Proposal:* each part reads S152's nine at each control and, where its data exist, S375's pooled set; one verdict line
per part, set and control. C3a's "no large differences" is Q and tau squared over the seven alone, not their spread
against the nine's, which sit on a 765-point list range against 14.

**P16. O's protocol, its reuse of S379's scores, and its price.** (i) S379 scores a game's positions in sequence with
`ucinewgame` once per game, so a final position there is scored with the hash the game's earlier positions left; a
node-limited search depends on that hash, so it is not the measurement O makes cold. (ii) Unstated: the tablebase
for five pieces or fewer, whose side v is read from, mates and clamping, the refusal. (iii) "The share it disputes"
has no denominator. (iv) 334 exits a run (P1). *Proposal:* every position cold, `ucinewgame` and `isready` before it,
one thread, Stockfish's default hash, 1000000 nodes, deterministic; S379's score reused only where S379's record says it
was taken the same way (as S379 is written, none), and positions both scored are printed beside as an agreement check;
the tablebase, clamping, mate and refusal rules as S379 (c) states them; v from the loser's side for a resignation,
|v| for a draw; each share over that pairing's adjudicated games of that kind. Positions: S152 668 exits and 10065
final positions; S375 at 10+0.2 334 exits and about 3930 finals (S152's 84.0 % adjudicated); 14997 in all, 1.13, 1.64
and 2.13 h at the step's three seconds-a-position figures over six workers; about 19230 and 2.72 h at the high
figure if S375's 30+0.6 is played. The calibration first, as written.

**P17. E1 for the seven: the rule gives 42 pairs, the table prices two.** "Every pair within 250 their probes did
not play": each of the seven against Puffin 5.0, FabChess 1.16 and Stash v30.0 (21 pairs) and the seven among
themselves (21), 8400 games, 6.4 to 7.4 h; the table's 0.33 h an anchor is 400 games. Nawito 22.07 is 251 to 265 from
them. Options: (a) the 42 pairs, three stages; (b) **each of the seven against Puffin, FabChess and Stash**, 21 pairs,
4200 games, 3.19 to 3.71 h at 1317 to 1132 games an hour, one stage (three hubs of seven); (c) the seven by their
probes alone, no games, each rated here to about +/-30 to +/-35. *Recommendation: (b)*: each of the seven is then
rated from five opponents, about +/-18, and pairs among the seven, all within 14 list points, compare them through
five common opponents, which (b) already gives. The nine's eleven pairs stay a stage of their own, 1.67 to 1.94 h.

**P18. E1 cannot be one fastchess run.** fastchess plays no list of pairs. The eleven are five gauntlets with a hub as
seed, one after another in one stage at 100 rounds: Leorik 2.1 (Blunder 7.1.0, Blunder 8.5.5, Nawito), Puffin
(Nawito, FabChess, Stash), Blunder 8.5.5 (Nawito, Leorik 2.4), Weiss (Leorik 2.4, Stash), FabChess (Stash). Their line
structures differ (P1 groups them) and each hub adds a start and a tail, so the high figure is S375's slowest probe,
1132 games an hour.

**P19. Stops and enforcement.** (i) Each stage's abort rule is S152's (1) to (7) by reference; a void stage is played
again once from zero and a second void stops for the coordinator; in E1 a crash, stall or illegal move voids that hub.
(ii) The stage enforces what the method says: it refuses E3 or E4 without the trigger line in the reading's file, any
control but 10+0.2, a chesso binary that is not `e2841017...`, an option value that is not the ruled one, and an
anchor binary whose md5 is not `references.tsv`'s. (iii) E2 per arm: an arm over 1.0 % of its own games in time
forfeits is "not playable here" and its twin's comparison reads "not separated (arm not playable)", the other arms
read on; any other breach voids the stage. (iv) The stage asks each E2 binary its options before the launch and
refuses a missing option or a default other than the audit's (Stash `Move Overhead` 100, FabChess `MoveOverhead` 25,
Weiss `SyzygyPath` empty); `~/syzygy/` holds 290 files, the 3-4-5 set.

**P20. The method gate (the brief's item 2) cannot compare the whole file.** The step file is moved and stamped after
the method commit, so a whole-file comparison would refuse every reading. *Proposal:* the gate finds the step file by
its id in any plan directory, compares the text from "## Method, fixed before any game file is opened" to a marker
line at the end of the rulings, at the method commit and in the working tree, and requires the commit to be an
ancestor of HEAD.

**P21. Accept (2) reproduces three A5 solves; C1b reads ten.** And ordo95 comes from ordo's simulation (`-s 1000`,
random), so a new sweep reproduces the centres and not the errors. *Proposal:* all ten admitted probes' A5 solves
reproduced; the centres from new ordo solves without `-s`; Q and tau from the runs' own `ordo_anchored_*.txt` errors.
Checked by arithmetic on the recorded tables: ordo95 / 1.96 as the error gives Q 71.80 and tau 39.32, and 42.89 and
28.65; with the list's +/- as 95 % margins added, 58.15 and 34.17.

**P22. E4 is not one hour, and reads one anchor.** "Back to back" puts the two books in different hours, which E2 is
paired to avoid; and one anchor cannot tell a book effect on R from one on the disagreement. *Proposal:* if E4 is ever
admitted, the two books as two fastchess processes launched together at concurrency 6 each (twelve games at once, as
`rating.sh` plays), or back to back in a drawn order with the caveat; the reading says E4 measures Weiss's solve's
dependence on the book and nothing more; "balanced" is `noob_3moves.epd`'s own description, not a finding; the book's
sha256 pinned.

## Ruled by the coordinator on the implementer's points, 2026-12-03 (recorded 15:16 CET)

The method above is corrected in place to these rulings; the points stand above for the record.

**Accepted as proposed:**

- **P1**, the reader proves the line structure from the `{book}` moves before any statistic and refuses a partial
  overlap as (e) says; the bootstrap unit is the line, drawn jointly for the pairings that share it: because the
  scheduler shares the lines, and an interval must resample what was drawn.
- **P2**: because the regression it replaces had nothing to fit.
- **P3**: because a slope fitted to the offsets removes tau squared by construction.
- **P4**, re-anchoring, a diagnostic and never R, C2 the residual on n - 1 df: because estimated deltas pull a
  fitted slope toward 0.
- **P5**, Delta tau squared and the word table by kind: because accept (4) needs words for every part, and a share
  can be negative.
- **P6**: because offsets from different sets, or from the same games, do not compare.
- **P7**: because one list and a stated statistic make the ten differences one measurement.
- **P8**, 335 rounds: because at 334 the twins would play different lines.
- **P9**: because the default arms are replays already paid for.
- **P10**, C5c first at zero cost on the second control and E3 only on "regresses", the text saying that the second
  control changes the control and the seed together, so a persistence there is the stronger evidence and a
  regression there needs E3 to separate: because the replay exists and E3's old trigger was degenerate.
- **P12**, 0.15: because the formula reproduced ordo within 0.05 on planted games.
- **P13**, the number of replicates the covariance rests on stated (B = 2000): because the solves of a run share
  their lines.
- **P14**: because a measurement at 10+0.2 is not one at 30+0.6.
- **P15**: because each verdict must name its set and its control.
- **P18**: because fastchess plays no list of pairs.
- **P19**: because a rule the code does not enforce is not a rule.
- **P20**: because the step file is moved and stamped after the method commit.
- **P21**: because ordo95 is simulated, so only the centres reproduce.
- **P22**, E4 not admitted, its text standing for the record: because it reads one anchor and cannot share one hour.

**Ruled with a change:**

- **P11**: the score comparison leaves. Kept, described only, no verdict: the nine solved under the normal link,
  Delta tau squared as the model's sensitivity; per pairing the observed draw rate and White's score, printed. No
  draw model is fitted: because the score is reproduced by construction and no file here states a draw model.
- **P16**: accepted, and O is built on S379's own oracle module, not a second driver. S379's code
  (`.tuning/coord/S379/S379_code_v6.diff` against `955e1a3`, its method `S379_method_v7.diff`) is this step's base,
  committed in the same window; its value function, tablebase rule, no-legal-move rule and refusals are used as they
  are; anything O needs that the module does not offer is asked of the coordinator, never copied; S379's files are
  not this step's to edit: because one oracle gives one measurement.
- **P17**: option (b), each of the seven against Puffin 5.0, FabChess 1.16 and Stash v30.0, 4200 games, a stage of
  its own played after the nine's eleven pairs are read; the nine's stage first: because each of the seven is then
  rated from five opponents within four hours.

**Asked with the rulings, from the sibling study's reviews, and answered in the method:** the rules that depend on
data, each enforced by code or removed ((a), "Nothing is chosen after data are seen"); provenance in every output
and refusal of another ((a), "Provenance"); for every refusal, whether it drops and counts or stops, and why ((e));
every decision rule's test seen red against a mutant on both sides (the scripts' self-tests, quoted in the
hand-back); the count of comparisons and no correction for multiplicity ((f)); the cost table re-derived whole
("Cost").

## Corrections from writing the code, 2026-12-03 (the implementer's; for the coordinator's ruling)

Made in the method above while the code was written against it: (1) C5c, a second-control offset whose interval
excludes 0 with the other sign had no word; it reads "regresses", the sign reversed said beside, and so triggers E3;
(2) C1d, "each arm's games solved" is one sweep over the stage's games, each arm fixed in turn, as `rating.sh` solves;
(3) (e), two refusals the code needed: a replicate fit that fails, and a probe of another binary than the manifest's.

## Ruled by the coordinator on review 1, 2026-12-03 (recorded 16:18 CET)

The first review pass, `.tuning/coord/S380/review_1.md`, by a clean reviewer of the method and the code before any
run: 16 findings. The method above is corrected in place to these rulings.

- **F1** (C3b, C3a): C3b's interval is the regression's own t interval from the residuals, the pool bootstrap's
  beside as game noise; C3a prints the slope expected under list error alone and reads shown only beyond it or below
  0; both with a seeded simulation in the self-test: because a bootstrap of games cannot see the anchors' scatter.
- **F2** (enforcement): the scripts are committed after the method commit and every data-opening mode checks them
  against HEAD's blobs; the ledger, `--supersede`, the first valid run of each unit, no launch after two voids or
  after a valid run; O's split by code from the calibration; the gate compares the `accepts:` block; the coordinator
  makes the method commit only after S375's last run is read: because a rule the code does not hold is not applied
  once.
- **F3** (C6, the count): C6 reads "heterogeneity beyond sampling", a test like the others; the count sums each
  line's own null rate and prints the formula: because a failure to reject was read as an attribution, and the count
  was wrong.
- **F4** (Delta tau squared): untruncated on both sides, the interval re-centred on the point, a seeded null
  simulation in the self-test: because a replicate's tau squared carries one more draw of game noise.
- **F5** (C1b): a random-effects mean with the Hartung-Knapp interval, chesso against the prediction interval, the
  30+0.6 line described: because between-probe scatter is C2 and must not read as C1.
- **F6** to **F13**: O's raw file checked whole; S152's clause (2) in every game stage; a unit void twice reads as
  such and is counted; option lines matched by name, type and default; no replay inside a stage, the orphan check
  before every unit, ceilings twice each launch; each distinct position valued once; one function for the solver and
  failed-fit rules; the ten probes a fixed list: because each was a way to read a damaged or other input.
- **F14** (C2): the generalised Q after re-anchoring, the diagonal beside: as C6, for the same covariance.
- **F15**: every base figure reproduced before any new one reaches the console: as accept (2) says.
- **F16**: each smaller difference fixed or disputed with its proof, in the code's hand-back.

## Ruled by the coordinator on review 2, 2026-12-03 (recorded 17:36 CET)

The second review pass, `.tuning/coord/S380/review_2.md`: 13 of review 1's 16 closed, the statistics holding under
the reviewer's own simulations, and ten new points. The method above is corrected in place to these rulings.

- **N1**: a unit is `valid` only after its census is read and stands; `run` records `launch` and `played`, `read`
  records `valid` or `void`; `abandon` closes a launch with no marker and counts as a void; one void allows one more
  launch, two drop the unit: because a census void must reach the ledger.
- **N2**: O's crash and its refusals' format fixed, with an end-to-end test of `cmd_oracle` against S379's stub
  engine, one replay refusal in it, read back by `o-read`: because O had never run.
- **N3**: one method commit, found by the script; the ledger keyed by the gated text; a `valid` needs its launch and
  its `played`; stages and readers only from the main worktree; the ledger's sha256 printed and the ledger copied with
  the reading: because a second commit carrying the method escaped the ledger.
- **N4, N8**: the blob check before any game is parsed; intent before the data, outcome after; `--supersede` passed
  by the stage for every stage: because O could not be launched again after a fix.
- **N5, F13**: all ten probes on every reader's line; each probe PGN's sha256 checked by `e1` too; the list in the
  blob check: because a fixed list is fixed only where every reader holds it.
- **N6**: after two voids the stage's read reaches the reader, which writes the void-twice lines: so the count is
  whole.
- **N7**: Delta tau squared's interval is conservative, accepted as such and said so with the simulated rates:
  because no simulation here showed an interval nearer its nominal rate on both cases.
- **N9**: E2 with no playable twin reads C1d's adjustment "not separated"; a probe's failed basis still writes
  chesso's C1b line: so every line the count expects is written.
- **N10**: every ceiling from the stage's own `check`, its margin included: because typed figures had none.
- **F16's leftovers**: the sheet passes `--run second`; C1d has no 30+0.6 line.

## Ruled by the coordinator on review 3, 2026-12-03 (recorded 18:33 CET)

The third review pass, `.tuning/coord/S380/review_3.md`: 12 of review 2's 13 closed, five points found, all in the
ledger and the stage's handling of an interrupted or unread unit. The method above is corrected in place.

- **R1**: the method commit is the earliest carrying the end-of-method marker; the gated text (method, accepts,
  excludes) must equal it and no later commit may change it; the ledger is one history for the step; a revision
  after the commit needs the coordinator's ruling and a change to the rule, never a flag: because a revised method
  committed after data passed the gate with an empty ledger.
- **R2**: any exit between a unit's launch and its played records it void from the trap; `abandon` where the ledger
  cannot be written: because a stage stopped by SIGTERM left a unit nothing could close.
- **R3**: `abandon` refused for a played unit, reading only the console its launch recorded; `query` names the state;
  the sheet's recovery follows it: because a caller's path and a played unit must not reach `abandon`.
- **R4**: `void` only on the census reader's own verdict for the recorded census; anything else is an error and no
  event: because a mistyped path recorded a void that could not be undone.
- **R5**: every pairing's count checked before `played`: because a short PGN reached `valid` and stopped every reader.

## Ruled by the coordinator on review 4, 2026-12-03 (recorded 19:11 CET)

The fourth review pass, `.tuning/coord/S380/review_4.md`: R1 to R5 closed; two findings and one caveat, none high.
The method's (e) is corrected in place.

- **F1**: with the census path fixed by the launch, every REFUSED line of the census reader, and a census file never
  written, is a void; only an outcome that is none of VOID, STANDS, REFUSED or the absent file is an error, and the
  coordinator's void by ruling is its one way out, in the ledger and the reading: because a refusal can no longer be a
  typing slip, and a read must not be stuck.
- **R2's caveat**: the ruled stop is SIGTERM to the stage's process group, fastchess in the foreground; the sheet
  gives the line: because bash defers a trapped TERM until fastchess ends.
- **F2**: the self-test reads a process list it plants, never the machine's; the two stage tests say what they need
  and skip (77) elsewhere: because a live engine elsewhere must not fail a test of the code.

## Ruled by the coordinator on round 7, 2026-12-04 (recorded 10:33 CET)

- **O includes S375's 30+0.6 pooled run**, as (c), (f) and the Cost table's row already said; (d)'s O row and the
  admitted stages' line now name it, and the totals that follow are restated (about 19229 positions; the admitted
  stages 9.04, 10.22 and 11.47 h). No rule, threshold or verdict line changes: because the text must not carry two
  readings of O's population into its commit.

<!-- S380: end of the method. Nothing above this line is edited after the method commit. -->

## Two defects of the stage script, found at launch on 2026-12-04, fixed 2026-12-05

Recorded outside the method, which is unchanged: nothing between its marks, nor the accepts or excludes block, is
edited, so the gate's method commit stays `f243861`. Written 2026-12-05 01:30 CET by the subagent that made the fix;
the coordinator commits it.

**One class.** `run` changes directory to the stage's OUT before it plays or values (`cd "$out"` in
`adocs/data/S380_stage.sh`), and a path read after that change, relative to the tree, named nothing. `check` reads
from the tree's root and passed both launches.

1. **`run o` with a relative price file.** The coordinator's sheet gives `PRICE` relative (`.tuning/s380/o-calibrate_.../o_price.tsv`);
   `check o` read it from the root, `run o` handed it to the oracle after the `cd`, and the oracle died within a
   minute with `FileNotFoundError` (OUT `.tuning/s380/o_20261204_165713`, console `.tuning/s380_o.console`). The
   coordinator launched it again with the absolute path (OUT `o_20261204_165843`), and that run ended.
2. **`run e1-nine` handed fastchess `cmd=` empty.** `adocs/data/S380_stage.sh` `row_of` read `references.tsv` by a
   relative name; `check` and the preflight ask it before the `cd`, `anchor_args` after it, so every anchor's command
   was empty, fastchess refused it (`Option "-engine" expects key=value pairs, got "cmd="`) and the stage ended
   `S380-STAGE-DONE e1-nine VOID Leorik 2.1` (OUT `.tuning/s380/e1-nine_20261204_180057`, console
   `.tuning/s380_e1n.console`). Nothing was played. E2 and E3 build their anchors' commands the same way and would have
   failed the same way.

**Why the registered tests missed them.** `test_s380_stage_run`'s stub fastchess read only the engines' `name=` and
wrote games for them: an empty `cmd=` played on, and the test ran through defect 2 green on every launch it made
(its consoles held the same `grep: references.tsv` lines, never read). It ran E1 alone, never E2, E3 or O. No test
ran `run o` or `run o-calibrate` at all, since O needs Stockfish, and `test_s380_stage` gave every path absolute.

**The fix, one rule** (the PATHS paragraph in `adocs/data/S380_stage.sh`'s header). Every path a caller gives -- O's
runs and records, the price file, the earlier OUT of a resume, E3's zero reading -- is made absolute against the
tree's root at entry (`rooted`), which is where `check`, `banner` and `read` already resolved it, since the script
stands at the root until that `cd`; O's runs argument is taken as `--run TAG=DIR` and `--record TAG=FILE` pairs and
any other word is refused; `check` now refuses a run directory or record that does not exist; `row_of` reads
`references.tsv` from the root and returns the binary absolute; and every engine's `cmd=` must name an executable
before its unit's launch is recorded, so a path that still goes wrong fails the stage and spends no void.
`S380_causes.py` is unchanged: count and E3 accept the two readings written before the fix because
`adocs/data/S380_causes.py` `check_header` compares only the method line and that file's own sha256.

**Tests.** `tests/test_s380_stage.py` `paths_path`, part of the `run` test: its stub fastchess refuses an empty or
non-executable `cmd=` as fastchess does, and a stub oracle in O's python refuses any path that does not resolve from
the directory it starts in; E1 for the nine and the seven, E2 and E3 run from the root by the stage's relative path,
E3 with the sheet's relative zero reading, O with the sheet's relative price file, O's calibration with relative runs
and a record, O resumed from an earlier OUT named relative; one binary in the planted `references.tsv` is relative;
and an engine taken away between two hubs fails the stage before that hub's launch is recorded. Two refusals in the
`checks` test. Each was seen red on the unfixed script and green after; eight mutants of the fix were each killed and
the ninth, E3's zero reading not made absolute, survives as it must: E3 reads it only before the `cd`. E2 and E3 ask
the claim's preserved binary its `id name`, as their `check` does; the `run` test skips (77) without it.

**What was voided, and under which line of the method.** `e1-nine:Leorik 2.1`, one `void` at 18:01:01, reason
"fastchess exited 1", written by the stage's own void path. Method (e) counts a unit's voids whatever their cause --
a `fail` or a stop between launch and played is a void by the trap (R2) -- and a unit void twice is not launched
again, so this hub has one launch left: a second void of any kind would drop its three pairs, Blunder 7.1.0's only
pair among them. No ledger line undoes it: `adocs/data/S380_causes.py` `cmd_unit` takes a void, by ruling or not, only
for a launch with no outcome, and adds a void; it was refused on this launch on a copy of the ledger. The other four
hubs had no launch. The first O launch left `o part 1 opened` at 16:57:13 with no `done`; method (a) lets a run that
ended without an outcome run again under the same scripts, which the 16:58:43 relaunch did, and no reader pairs
`opened` with `done` (`ledger_open` reads a unit's first `opened` only to compare scripts; `ledger_history` reads
supersedes and rulings). Under the fixed script the readers not yet run (E1, E2, E3, the count) open; zero, the
calibration, O and o-read, first run under the old script, would each need `--supersede` to run again. Found beside
it, not of this class: `adocs/data/S380_causes.py` `cmd_o_read` writes no `done` row (it never calls
`ledger_close`), so the ledger holds `o-read opened` and no outcome, against (a)'s "its outcome (each input's sha256)
after"; the reading's own header carries every input's sha256. Fixing it changes that file's sha256, which every
earlier reading's header check and O's raw files would then refuse.

## Record, 2026-12-05

Recorded outside the method, which is unchanged: nothing between its marks, nor the `accepts:` or `excludes:` block,
is edited, so the gate's method commit stays `f243861`. Written 2026-12-05 from 12:20 CET by the subagent briefed for
the record; the coordinator commits it. Every figure here is a reading's own, quoted as printed. None is chesso's
rating (method (a)); no line is read as more than itself and no correction for multiplicity is applied (method (f)).

### What was played and valued

| stage | when, CET | units | games or positions | wall | games an hour | priced, low / middle / high | census | ledger |
|---|---|---|---|---|---|---|---|---|
| zero | 12-04 11:43:03 to 11:49:30 | none | no new games: S152's two runs, S375's two pooled runs, the ten probes | 6 m 27 s | | CPU minutes | | opened, done |
| O's calibration | 12-04 16:55:52 to 16:56:24 | none | 60 positions in 11 s on 6 workers, 1.12 s a position a worker | | | | | opened, done |
| O, first launch | 12-04 16:57:13 | none | nothing: the relative price file (defect 1 above) | | | 0.96 h | | opened, no done |
| O | 12-04 16:58:43 to 17:58:14 | one part | "O: 18553 positions asked, 18553 valued, 0 refused by the two replays"; the oracle 3107 s, 1.00 s a position a worker | 59 m 31 s | | 0.96 h | STANDS, 59 blocks | opened, done |
| o-read | 12-04 17:58:27 | none | | | | | | opened, no done (DEC-395 (3)) |
| E1 nine, first launch | 12-04 18:01:01 | Leorik 2.1 | nothing: an empty `cmd=` (defect 2 above) | | | | | launch, void |
| E1 nine | 12-05 02:27:22 to 04:20:15 | five hubs | 2200 games | 1 h 52 m 53 s | 1169 (hubs 1133 to 1201) | 1.67 / 1.80 / 1.94 h | STANDS, 113 blocks | each hub launch, played; valid 04:21:11 |
| E1 seven | 12-05 04:22:08 to 07:59:56 | three hubs | 4200 games | 3 h 37 m 48 s | 1157 (hubs 1148 to 1173) | 3.19 / 3.44 / 3.71 h | STANDS, 218 blocks | valid 08:00:41 and 08:00:42 |
| E2 | 12-05 08:01:44 to 11:20:38 | one run, six arms | 4020 games, 670 an arm, 0 time forfeits in every arm | 3 h 18 m 54 s | 1213 | 2.73 / 2.88 / 3.09 h | STANDS, 199 blocks | valid 11:21:14 |
| E3 | not played | | `S380-E3-TRIGGER: no` | | | | | |
| E4 | not played (not admitted) | | | | | | | |
| count | 12-05 11:21 | none | the five readings | | | | | no row (see Deviations, 5) |

10420 new games and 18553 positions valued. The stages held the machine 9.82 hours (35346 s: O 0.99, E1 1.88 and 3.63,
E2 3.31) against 9.04 / 10.22 / 11.47 priced; each under four hours. E2 ran over its high figure: 1213 games an hour
against the 1299 that figure assumed. One void, in which nothing was played, counted as that hub's one void (DEC-395
(2)). The census lines are each run's `S152_LOAD.txt`: the largest foreign accrual over the census and in ten minutes
was btop 51.1 CPU-s (limit 240) and claude 9.2 (limit 120) for O, btop 59.5 (445) and 5.1 for E1 nine, btop 118.4
(869) and 5.0 for E1 seven, btop 106.2 (793) and 4.9 for E2, every block of each logged against its run's process.

Accept (3)'s diff: `git diff --stat f243861 d706b9d -- rating.sh references.tsv books/` prints nothing, and
`books/8moves_v3.pgn` hashes to its pin, `5835239f...`. Accept (5)'s: `git diff --stat f243861 --
'adocs/data/S152_*' 'adocs/data/S375_*'` prints nothing, at `d706b9d` and in the main tree's working copy; no anchor
was added or removed; every reading's first line reads "S380: DIAGNOSTIC, NOT R".

### The readings

Six files under `adocs/data/`, copied from the main tree unchanged; `S380_count.txt`'s header binds the other five by
sha256.

| file | sha256 | written by `S380_causes.py` / `S380_stage.sh` |
|---|---|---|
| `S380_zero.txt` | `47f2cfb41c3115a0690fbfdb937e326f4ec8224006f883e4c3a9692c07ec7c5f` | `8314bc2e...` / `2fa17a9d...` (`169fdec`) |
| `S380_o.txt` | `dc1e4bb40d0211654d64e3f3c64185e3df1581c1fdfb6f29312346ca0ad96215` | `8314bc2e...` / `2fa17a9d...` (`169fdec`) |
| `S380_e1_nine.txt` | `28f8d6174473fdae706bf659f036548c89ccc9b778d26e3fc23f06410c2fa68c` | `8314bc2e...` / `dfa1ab65...` (`84d1181`) |
| `S380_e1_sixteen.txt` | `9b44453f10a1b8f7ff4c6b1021e2fd14828578b868dce73103f451fbd83ed376` | as E1 nine |
| `S380_e2.txt` | `628d35a4977d63006bdee68f6f370141bff8f2d5abe839886354bed87a8f9f78` | as E1 nine |
| `S380_count.txt` | `65ca8ebbe6cb2e0350a8ea61f98df9247616a3c8955918ee6937cf4cccb8aae4` | as E1 nine |
| `S380_ledger.tsv` | `77c502e275b6ec1afa4c8a592e893ded796ed4a86202df3b33d8f158fbc67084` | the ledger, copied after the count, as the count prints its sha256 |

`8314bc2e...` is `adocs/data/S380_causes.py` at `169fdec`, `84d1181` and `d706b9d`; `dfa1ab65...` is
`adocs/data/S380_stage.sh` at `84d1181` and `d706b9d`. Every other script's sha256 in the headers is its blob at
`d706b9d`. The base figures came first, as accept (2) asks: "reproduced nine at 10+0.2: 9 solves to 0.1 against
S152_gauntlet_reading.txt; Q 71.80 and tau 39.32 from the run's ordo errors; the fit within 0.046 of ordo (tolerance
0.15)", the same at 30+0.6 (Q 42.89, tau 28.65, 0.047), for the sixteen at both controls (0.050 each), and the ten
probes' A5 solves each on its own day's page.

### Every verdict line, as printed

The zero-cost reading, `S380_zero.txt` (21 lines and the trigger):

```
VERDICT | C6 | nine | 10+0.2 | test | shown | heterogeneity beyond sampling: generalised Q 76.67 on 8 df against 15.51 (B = 2000), GLS mean 3043.7
VERDICT | C3a | nine | 10+0.2 | test | not shown | slope of solve on list 0.0756, 95 % [-0.0844, 0.2355] (t at 7); list error alone gives 0.0247 (tau^2 1539.5 over the list's variance 62449, an upper figure); shown only above it or below 0; permutation p 0.2975 over 362880
VERDICT | C4b | nine | 10+0.2 | adjustment | not shown | errors from the line bootstrap: Q 70.54 -> 69.51 on 8 df, tau^2 1539.5 -> 1528.9 untruncated (1539.5 -> 1528.9 truncated), Delta 10.6, share 0.01, 95 % [-69.0, 111.0] re-centred, over 2000 replicates
VERDICT | C6 | nine | 30+0.6 | test | shown | heterogeneity beyond sampling: generalised Q 45.13 on 8 df against 15.51 (B = 2000), GLS mean 3045.5
VERDICT | C3a | nine | 30+0.6 | test | not shown | slope of solve on list -0.0034, 95 % [-0.1268, 0.1200] (t at 7); list error alone gives 0.0126 (tau^2 784.1 over the list's variance 62449, an upper figure); shown only above it or below 0; permutation p 0.9506 over 362880
VERDICT | C4b | nine | 30+0.6 | adjustment | not shown | errors from the line bootstrap: Q 40.67 -> 37.69 on 8 df, tau^2 784.1 -> 727.5 untruncated (784.1 -> 727.5 truncated), Delta 56.6, share 0.07, 95 % [-36.1, 167.3] re-centred, over 2000 replicates
VERDICT | C6 | sixteen | 10+0.2 | test | shown | heterogeneity beyond sampling: generalised Q 133.82 on 15 df against 25.00 (B = 2000), GLS mean 3053.6
VERDICT | C3a | sixteen | 10+0.2 | test | not shown | slope of solve on list 0.0882, 95 % [-0.0187, 0.1950] (t at 14); list error alone gives 0.0262 (tau^2 1101.3 over the list's variance 42020, an upper figure); shown only above it or below 0; permutation p 0.0996 over 20000
VERDICT | C3a (the seven) | sixteen | 10+0.2 | test | shown | disagreement without large differences: generalised Q 49.73 on 6 df against 12.59
VERDICT | C4b | sixteen | 10+0.2 | adjustment | not shown | errors from the line bootstrap: Q 120.80 -> 119.51 on 15 df, tau^2 1101.3 -> 1094.5 untruncated (1101.3 -> 1094.5 truncated), Delta 6.9, share 0.01, 95 % [-29.7, 52.6] re-centred, over 2000 replicates
VERDICT | C6 | sixteen | 30+0.6 | test | shown | heterogeneity beyond sampling: generalised Q 64.60 on 15 df against 25.00 (B = 2000), GLS mean 3043.6
VERDICT | C3a | sixteen | 30+0.6 | test | not shown | slope of solve on list 0.0008, 95 % [-0.0748, 0.0764] (t at 14); list error alone gives 0.0092 (tau^2 386.3 over the list's variance 42020, an upper figure); shown only above it or below 0; permutation p 0.9802 over 20000
VERDICT | C3a (the seven) | sixteen | 30+0.6 | test | shown | disagreement without large differences: generalised Q 13.71 on 6 df against 12.59
VERDICT | C4b | sixteen | 30+0.6 | adjustment | not shown | errors from the line bootstrap: Q 53.79 -> 50.95 on 15 df, tau^2 386.3 -> 362.0 untruncated (386.3 -> 362.0 truncated), Delta 24.3, share 0.06, 95 % [-20.3, 69.9] re-centred, over 2000 replicates
VERDICT | C1a | nine | both | test | shown | S152 10+0.2 x S152 30+0.6: r 0.778 over 9 anchors (Blunder 7.1.0, Leorik 2.1, Blunder 8.5.5, Nawito-22.07, Leorik 2.4, Puffin 5.0, Weiss 1.1, FabChess v1.16 BMI2, Stash v30.0), 95 % [0.236, 0.951]
VERDICT | C1a | nine | 10+0.2 | test | not shown | S267 x S152 10+0.2: r 0.601 over 6 anchors (Blunder 7.1.0, Leorik 2.1, Blunder 8.5.5, Leorik 2.4, Weiss 1.1, Stash v30.0), 95 % [-0.412, 0.949]
VERDICT | C1b | the ten probes | 10+0.2 | test | not shown | the bridges' gap not holding here: random-effects mean of 10 differences +6.8, 95 % [-26.2, 39.8] (Hartung-Knapp, t at 9), tau 31.8; fixed-effect +6.2 +/- 21.8 beside
VERDICT | C2 (zero cost) | the ten probes | 10+0.2 | test | not shown | triangles: Q over the 10 differences 16.32 on 9 df against 16.92
VERDICT | C1b | nine | 10+0.2 | test | not shown | chesso's Leorik 2.4 less Weiss 1.1 +47.1 against the prediction interval for one more engine +6.8 +/- 89.1 (tau, the mean's error and chesso's own, t at 9)
VERDICT | C5c | nine | 30+0.6 | replay | persists | Leorik 2.1: first offset -82.8 at 10+0.2; on the second control -62.7, 95 % [-95.4, -27.6]
VERDICT | C5c | nine | 30+0.6 | replay | persists | Leorik 2.4: first offset +58.1 at 10+0.2; on the second control +57.2, 95 % [29.8, 85.3]
S380-E3-TRIGGER: no
```

O's reading, `S380_o.txt` (12 lines):

```
VERDICT | C4c | nine | 10+0.2 | adjustment | not shown | errors from the line bootstrap: Q 68.21 -> 65.99 on 8 df, tau^2 1523.0 -> 1469.6 untruncated (1523.0 -> 1469.6 truncated), Delta 53.4, share 0.04, 95 % [-32.6, 161.4] re-centred, over 2000 replicates
VERDICT | C5b | nine | 10+0.2 | adjustment | not shown | errors from the line bootstrap: Q 68.21 -> 45.36 on 8 df, tau^2 1523.0 -> 1820.0 untruncated (1523.0 -> 1820.0 truncated), Delta -297.0, share -0.20, 95 % [-1493.7, 652.8] re-centred, over 2000 replicates (the balanced half alone)
VERDICT | C5b (interaction) | nine | 10+0.2 | test | not shown | line by anchor: Q over the anchors' balanced-less-unbalanced differences 12.94 on 8 df against 15.51
VERDICT | C4c | nine | 30+0.6 | adjustment | not shown | errors from the line bootstrap: Q 40.35 -> 39.28 on 8 df, tau^2 772.3 -> 747.0 untruncated (772.3 -> 747.0 truncated), Delta 25.3, share 0.03, 95 % [-20.3, 73.4] re-centred, over 2000 replicates
VERDICT | C5b | nine | 30+0.6 | adjustment | not shown | errors from the line bootstrap: Q 40.35 -> 32.33 on 8 df, tau^2 772.3 -> 1143.0 untruncated (772.3 -> 1143.0 truncated), Delta -370.7, share -0.48, 95 % [-1246.2, 343.8] re-centred, over 2000 replicates (the balanced half alone)
VERDICT | C5b (interaction) | nine | 30+0.6 | test | not shown | line by anchor: Q over the anchors' balanced-less-unbalanced differences 8.20 on 8 df against 15.51
VERDICT | C4c | sixteen | 10+0.2 | adjustment | not shown | errors from the line bootstrap: Q 119.06 -> 116.91 on 15 df, tau^2 1097.2 -> 1076.8 untruncated (1097.2 -> 1076.8 truncated), Delta 20.4, share 0.02, 95 % [-32.0, 72.4] re-centred, over 2000 replicates
VERDICT | C5b | sixteen | 10+0.2 | adjustment | not shown | errors from the line bootstrap: Q 119.06 -> 66.89 on 15 df, tau^2 1097.2 -> 1040.2 untruncated (1097.2 -> 1040.2 truncated), Delta 57.0, share 0.05, 95 % [-510.3, 540.5] re-centred, over 2000 replicates (the balanced half alone)
VERDICT | C5b (interaction) | sixteen | 10+0.2 | test | not shown | line by anchor: Q over the anchors' balanced-less-unbalanced differences 17.23 on 15 df against 25.00
VERDICT | C4c | sixteen | 30+0.6 | adjustment | not shown | errors from the line bootstrap: Q 54.07 -> 52.38 on 15 df, tau^2 388.6 -> 371.6 untruncated (388.6 -> 371.6 truncated), Delta 17.0, share 0.04, 95 % [-7.2, 45.1] re-centred, over 2000 replicates
VERDICT | C5b | sixteen | 30+0.6 | adjustment | not shown | errors from the line bootstrap: Q 54.07 -> 40.67 on 15 df, tau^2 388.6 -> 488.1 untruncated (388.6 -> 488.1 truncated), Delta -99.5, share -0.26, 95 % [-500.6, 230.2] re-centred, over 2000 replicates (the balanced half alone)
VERDICT | C5b (interaction) | sixteen | 30+0.6 | test | not shown | line by anchor: Q over the anchors' balanced-less-unbalanced differences 9.14 on 15 df against 25.00
```

E1's readings, `S380_e1_nine.txt` ("=== E1, nine: 3400 pool games over 17 pairs ===") and `S380_e1_sixteen.txt`
("=== E1, sixteen: 10400 pool games over 52 pairs ===", four lines each):

```
VERDICT | C1c | nine | 10+0.2 | adjustment | shown to remove | errors from the line bootstrap: Q 68.70 -> 7.90 on 8 df, tau^2 1504.6 -> -4.9 untruncated (1504.6 -> 0.0 truncated), Delta 1509.5, share 1.00, 95 % [619.3, 2333.0] re-centred, over 2000 replicates (re-anchored on the ratings here; the mean is unchanged, never R)
VERDICT | C2 | nine | 10+0.2 | test | not shown | non-transitivity after re-anchoring: generalised Q 8.47 on 8 df against 15.51 (B = 2000); diagonal Q 7.90 with the combined errors beside, described
VERDICT | C2 (E1's fit) | nine | 10+0.2 | test | not shown | the anchors among themselves: residual chi-squared 3.57 over 17 pairs on 9 df against 16.92
VERDICT | C3b | nine | 10+0.2 | test | not shown | slope of the ratings here on the list 0.991, 95 % [0.837, 1.144] (t at 7, from the residuals), against 1; the pool bootstrap's [0.906, 1.080] beside, game noise alone
VERDICT | C1c | sixteen | 10+0.2 | adjustment | shown to remove | errors from the line bootstrap: Q 116.62 -> 15.73 on 15 df, tau^2 1081.9 -> 12.7 untruncated (1081.9 -> 12.7 truncated), Delta 1069.2, share 0.99, 95 % [568.2, 1544.8] re-centred, over 2000 replicates (re-anchored on the ratings here; the mean is unchanged, never R)
VERDICT | C2 | sixteen | 10+0.2 | test | not shown | non-transitivity after re-anchoring: generalised Q 16.80 on 15 df against 25.00 (B = 2000); diagonal Q 15.73 with the combined errors beside, described
VERDICT | C2 (E1's fit) | sixteen | 10+0.2 | test | not shown | the anchors among themselves: residual chi-squared 37.72 over 52 pairs on 37 df against 52.19
VERDICT | C3b | sixteen | 10+0.2 | test | not shown | slope of the ratings here on the list 0.948, 95 % [0.843, 1.053] (t at 14, from the residuals), against 1; the pool bootstrap's [0.874, 1.033] beside, game noise alone
```

E2's reading, `S380_e2.txt` (7 lines; every arm "670 games, 0 time forfeit(s), 0.00 % against 1.0 %: playable"):

```
VERDICT | C1d | Stash v30.0 | 10+0.2 | paired experiment | not shown | chesso's solve against Stash v30.0 MO20 less against Stash v30.0 +2.5, 95 % [-28.8, 33.0]
VERDICT | C1d | FabChess v1.16 BMI2 | 10+0.2 | paired experiment | not shown | chesso's solve against FabChess v1.16 BMI2 MO5 less against FabChess v1.16 BMI2 +6.8, 95 % [-22.6, 36.9]
VERDICT | C1d | Weiss 1.1 | 10+0.2 | paired experiment | not shown | chesso's solve against Weiss 1.1 TB345 less against Weiss 1.1 -22.0, 95 % [-49.5, 5.4]
VERDICT | C1d | nine | 10+0.2 | adjustment | not shown | errors from the line bootstrap: Q 70.54 -> 56.95 on 8 df, tau^2 1539.5 -> 1766.9 untruncated (1539.5 -> 1766.9 truncated), Delta -227.4, share -0.15, 95 % [-763.8, 294.3] re-centred, over 2000 replicates (the nine moved by the playable differences)
VERDICT | E2 replay | Stash v30.0 | 10+0.2 | test | not shown | the default arm played again less S152's solve +6.1, 95 % [-26.6, 40.4]
VERDICT | E2 replay | FabChess v1.16 BMI2 | 10+0.2 | test | not shown | the default arm played again less S152's solve -10.6, 95 % [-41.1, 19.3]
VERDICT | E2 replay | Weiss 1.1 | 10+0.2 | test | not shown | the default arm played again less S152's solve +4.7, 95 % [-27.4, 35.5]
```

The shares printed beside every adjustment are not additive across causes: the causes overlap (method (c)). No
reading prints that sentence beside them; see Deviations, 4.

Described lines this record cites, no verdict: C1c's deltas, list less here, nine: Blunder 7.1.0 +34.9, Leorik 2.1
-93.8, Blunder 8.5.5 +15.4, Nawito-22.07 +5.4, Leorik 2.4 +29.4, Puffin 5.0 -9.3, Weiss 1.1 +7.6, FabChess +46.8, Stash
v30.0 -36.3, "Q of the deltas 74.84 on 8 df"; sixteen: Leorik 2.1 -108.8, Altair +61.1, Bread Engine 1.6.0 +47.3,
FabChess +38.6, Stash v30.0 -38.8, Drofa 3.1.0 -28.8, the other ten within 21, "Q of the deltas 168.63 on 15 df".
"C1c (described, no verdict): slope of offsets on deltas 0.797, share of fit 0.50, permutation p 0.0280 over 362880;
reliability of the deltas 0.871; corrected 0.916" (sixteen: 0.837, 0.60, 0.0002 over 20000, 0.891, 0.940). "C1c and C2
at 30+0.6 (described, no verdict; 10+0.2 measurements applied across controls): re-anchored Q 10.70, tau^2 130.4,
against list-anchored tau^2 720.9" (sixteen: Q 35.15, tau^2 350.8 against 316.1).

### The count, as `S380_count.txt` states it

```
verdict lines: 48 (adjustment 15, paired experiment 3, replay 2, test 28)
expected to read "shown" by chance if every null held: at most 2.35 = 2 x 0.025 + 46 x 0.050; 0 line(s) that cannot read "shown" left out; the adjustments' share is an upper figure, their re-centred interval erring toward "not shown" (simulated 0.021 and 0.034 in all, against 0.05; review 2, N7)
ledger /home/max/ws/chesso/.tuning/s380/ledger.tsv sha256 77c502e275b6ec1afa4c8a592e893ded796ed4a86202df3b33d8f158fbc67084 (copied to adocs/data/ with the reading)
no correction for multiplicity is applied; no line is read as more than itself (S380 (f))
```

By word, a tally of the 48 lines: "not shown" 37; "shown" 7 (C6 four times, C3a (the seven) twice, C1a over S152's two
controls once); "shown to remove" 2 (C1c, nine and sixteen); "persists" 2 (C5c). 48 is (f)'s figure with S375's
30+0.6, and E3 was not played. The count prints no `ledger:` line: the ledger holds no supersede and no ruling.

### Deviations and disclosures

1. **E1 nine's census was logged by three processes in turn** (the coordinator's disclosure and account, checked
   against the files).
   - **3469793, the first watcher**, started with the wrong root. Its file, set aside as
     `.tuning/s380_e1n2.census.wrongroot`, holds two blocks, at 02:27:25.34 and 02:28:25.43, logged against process
     3468760, where the preflight's `run pids` line names 3468776. The same watcher wrote the two lines of
     `.tuning/s380_e1n2.load` at 02:27:25 and 02:28:25.
   - **3472007, the coordinator's correcting shell, not a watcher.** It ran `S152_load_census.py log --out <census>
     --run 3468776 --watcher $$` once, which logged one block itself into the fresh `.tuning/s380_e1n2.census` at
     02:28:47.02, so that the file held a block inside the reader's 120 s at once; then the shell ended. The file shows
     one block from 3472007, its logging process 3472053.
   - **3472257, the replacement watcher**, armed by the coordinator's next command, logged 112 blocks from 02:28:53.39
     to the run's end.
   The recorded census starts 84 s after the run's first game, and the census reader covers that ("first block 84 s
   after its first game"; its rule refuses a start over 120 s late).
   Read here, read-only, with S152's census reader: the set-aside file against the run's process is refused ("its block
   at 1796434045 is logged against process 3468760, not the run's (3468776)"); against its own process it stands over
   its 60 s (btop and ghostty 0.5 CPU-s each, claude 2.8), which is a classification of one minute and not the method's
   verdict; the recorded census reproduces its `S152_LOAD.txt` (STANDS, btop 59.5 against 445, 5.1 in ten minutes); and
   both files joined, as a diagnostic only, stand (115 blocks over 6757 s, btop 60.2 against 450). Neither file accrues
   the run's first 2.66 s, from its launch at 02:27:22.68 to the first block at 02:27:25.34, or the 21.59 s from the
   set-aside file's last block at 02:28:25.43 to the recorded file's first at 02:28:47.02: 24.25 s in all, from the
   launch line of `.tuning/s380_e1n2.console` and the blocks' own times. The recorded verdict is the recorded
   census's, as the stage's read took it.
2. **The `read` verb ended at status 127 after the census, at every game stage** (the coordinator's disclosure,
   verified). `adocs/data/S380_stage.sh`'s `read` ended `exec causes ...`, and `causes` is a shell function, which
   `exec` cannot run: each of `.tuning/s380_e1n2.read`, `s380_e1s.read` and `s380_e2.read` holds
   `S380-COMPLETE-DONE`, then `exec: causes: not found`, then the reader's whole output to `S380-E1-DONE` or
   `S380-E2-DONE`, appended. The units' `valid` rows were written before the failing line. The coordinator then ran
   each reader by hand, from `/home/max/ws/chesso` with the variables of `.tuning/coord/S380/stage_commands_v2.sh`
   (R, M, CLAIM, SECOND, POOLED10, POOLED10_READING, POOLED30, PROBES9, PROBES7), each after the stage's `read` verb
   had been given the same arguments after `"$M"`:

```
python3 -I $R/adocs/data/S380_causes.py e1 --method "$M" --set nine --run claim=$CLAIM --run second=$SECOND "${PROBES9[@]}" "${PROBES7[@]}" --out $R/adocs/data/S380_e1_nine.txt >> $R/.tuning/s380_e1n2.read 2>&1
python3 -I $R/adocs/data/S380_causes.py e1 --method "$M" --set sixteen --run pooled10=$POOLED10 --record pooled10=$POOLED10_READING --run pooled30=$POOLED30 "${PROBES9[@]}" "${PROBES7[@]}" --out $R/adocs/data/S380_e1_sixteen.txt >> $R/.tuning/s380_e1s.read 2>&1
python3 -I $R/adocs/data/S380_causes.py e2 --method "$M" --run claim=$CLAIM --out $R/adocs/data/S380_e2.txt >> $R/.tuning/s380_e2.read 2>&1
```

   What is shown:
   - the same reader file: every reading's header names `S380_causes.py` `8314bc2e...`;
   - the same arguments: the ledger's `e1 nine`, `e1 sixteen` and `e2` `opened` rows name the inputs those commands
     pass, and the `done` rows name the sheet's out paths;
   - the seeds, fixed in the code;
   - `__file__` resolving to the same absolute path either way. The verb imports the file through `causes`
     (`python3 -I -c 'import S380_causes ...'` with `$repo/adocs/data` on `sys.path`), the hand runs name it
     absolutely, so the root and the scripts' sha256s the reader takes from it are the same.
   The two ways differ in `sys.path` and the module's name, which no code of the reader reads. What cannot be shown is
   that the verb would have printed the same: it never ran the reader.
3. **DEC-395.** (2): `e1-nine:Leorik 2.1`'s void of 2026-12-04 18:01:01 stays counted; the hub's second launch was
   valid, so no pair was dropped. (3): `adocs/data/S380_causes.py` `cmd_o_read` now writes its outcome row; the
   ledger's `o-read opened` of 2026-12-04 17:58:27 stays without a `done`, because o-read is not run again (O's raw
   file names the earlier `S380_causes.py`, which `_read_raw_one` would now refuse). Its Consequences' two smaller
   things are fixed: the `run` test's skip and the `read` usage text (below).
4. **Accept (4) as written is not met by the files as they are.** It names one reading, `adocs/data/S380_reading.txt`;
   the readers wrote six (above), and no `S380_reading.txt` exists. It asks each adjustment's share "stated as not
   additive across causes"; the readings print each share and the method's sentence (c) "The shares are not additive:
   the causes overlap, and the reading says so beside them", but no reading prints that statement. Neither can be put
   into a reading: a reading is not edited, and a reader run again under the fixed script needs `--supersede` and, for
   O's reading, O valued again (about one hour). Ruled by DEC-396: the six files are the reading, the shares'
   non-additivity is stated in this record (under the verdict lines above), and the readings are verified against
   `d706b9d`'s blobs.
5. **`count` and `counts` check no blobs, and neither writes a ledger row of its own.**
   - `adocs/data/S380_causes.py` `cmd_count` calls neither `scripts_at_head` nor `ledger_open`; method (a) asks both
     of a mode that reads a result. Its header names `S380_causes.py` `8314bc2e...` and `S380_stage.sh`
     `dfa1ab65...`, `d706b9d`'s blobs, so the scripts it ran are known from the file.
   - `cmd_counts`, which the stage runs on a unit's `games.pgn` before recording it `played`, calls neither either. It
     runs only inside a stage, whose preflight checked the blobs at the stage's start, and the unit's `launch` and
     `played` or `void` rows are its trace.
   Not fixed here: outside the defects this record was briefed to fix, and no figure depends on it. Filed as the
   filler S397 (DEC-171), on the coordinator's ruling.
6. **Two stage-script defects of 2026-12-04**, fixed 2026-12-05, are recorded in the section above.

### The driver's remaining defects, fixed 2026-12-05

Each with a test written first and seen red on the unfixed code, then green.

- **`read` through to the reader.** `adocs/data/S380_stage.sh`'s `read` now calls `causes` and exits on its status.
  `tests/test_s380_stage.py` `run_path` passes the reader's arguments through the read of a planted standing census
  and asserts the reader runs: status 1, the reader's own refusal on the fixed probe list (the planted tree holds no
  probe), its `e1 nine opened` row naming the planted claim, no `not found`. Red: status 127 and
  `exec: causes: not found`. Two mutants killed: the arguments dropped, and `exit 0` for `exit $?`.
- **`o-read`'s outcome row.** `cmd_o_read` calls `ledger_close` after writing the reading. `oracle_self_test` asserts
  `o-read`'s rows are `opened`, `done`, the `done` naming the reading and each input's sha256. Red: `[('opened', '',
  'claim')]`.
- **The `read` usage text.** The header's `read` line no longer names `<census>`. The `checks` test compares the
  header's arguments for `read` with the usage the verb prints. Red: `header ['<stage>', '<out>', '<console>',
  '<census>', '<method sha>'], verb ['<stage>', '<out>', '<console>', '<method sha>']`.
- **The claim-binary skip.** Only `paths_path`'s E2 and E3 launches need the claim's binary; without it those two are
  skipped by name, every other check runs, and the test exits 77 unless one failed. Seen with the binary hidden in a
  private mount: before, `skip: no claim binary ...` and nothing run; after, 19 checks run, 2 named skips, status 77.

**What the fix does to the record.** The readings' headers bind `S380_causes.py` and `S380_stage.sh` by sha256. Under
the fixed files every committed reading would be refused by `check_header` (in `count`, and the zero reading in `e3`),
O's raw file by `_read_raw_one` in `o-read`, an O resume by S379's `same_run`, and any rerun by `ledger_open` without
`--supersede`; the gate, `method_commit`, compares only the method, `accepts:` and `excludes:` text and is unaffected,
and `tools/gate.sh` reads no S380 file. `count` is taken and E3 was not triggered, so no mode reads a reading again.
The method binds the code a run used, by its blobs and the ledger, and forbids adding an analysis; it does not forbid
fixing the code after the count, and DEC-395 (3) orders the `o-read` fix now. The fix adds no analysis and changes no
figure. A later reader verifies a reading against its producing scripts by the headers: `git show
d706b9d:adocs/data/S380_causes.py | sha256sum` gives `8314bc2e...`, `S380_stage.sh` gives `2fa17a9d...` at `169fdec`
and `dfa1ab65...` at `d706b9d`; to run a reader again, a clone at `d706b9d` (stages and readers run only from a main
worktree), the archived games at the headers' paths and the ledger's copy.

### What stays unexplained

- **Why the anchors' list ratings do not hold here.** C1c reads "shown to remove" on the nine and on the sixteen at
  10+0.2, and the method's text says C1c measures "each anchor's list rating not holding here for any reason, the
  conditions included". The three conditions C1d measured alone read "not shown". No other line separates the list
  from the conditions here.
- **30+0.6.** No game was played at 30+0.6 (ruling 1); C1c and C2 there are described only, and C1b's 30+0.6 figures
  are described.
- **The seven among themselves.** "C3a (the seven)" reads "shown" at both controls; no line on the seven alone names a
  cause.
- **Leorik 2.1 and Leorik 2.4.** C5c reads "persists" for both on the second control, so E3 was not played; the second
  control changed the control and the seed together, and nothing here separates them.
- **The anchors' harness warnings.** The method does not read them; S389 carries them to the owner (DEC-394).

### The coordinator's rulings of 2026-12-05, and the close

- **Accept (4): DEC-396.** The six files are the reading, bound by the count's header, with the ledger's copy. The
  shares' non-additivity is stated in this record, and the readings are verified against `d706b9d`'s blobs, not HEAD's.
- **`cmd_count` and `cmd_counts`: S397**, a filler under DEC-171, filed in `plan_todo/`.
- **Accept (7), the archive:** `chesso_S380_runs_2026-12-05.tar.xz`, 12237524 bytes, sha256
  `1c5b0f20e5b72c43f540de48bb099c5d960a41b477c33b32d1c5c31e6112225c`, 124 files, with its `.sha256` sidecar in the
  owner's archive folder. It holds the run outputs under `.tuning/s380/` (the ledger, every stage's OUT, the units'
  PGNs, fastchess logs and consoles, O's raw files and logs) and their siblings `.tuning/s380_*` (every launch's and
  read's console, census, `.read` and `.load` file, the set-aside census among them), with the coordinator's checks
  before each launch, the launches' pid files and the stage sheets. The coordinator renamed it to the folder's convention, moved it, and verified it with
  `sha256sum -c` from inside the folder at 2026-12-05 12:35:37. It was built and verified under `.tuning/` first (`xz
  -t`, the listing, a full extraction against every file's sha256). Its manifest, every file's sha256 and size with
  what it holds and omits, stays beside its build as `.tuning/coord/S380/archive/S380_runs_2026-12-05.manifest.txt`,
  machine-local; neither DATA nor the method asks for it under `adocs/data/`.
- **Accept (6):** recommendation A for S389's anchors (the sixteen as S375 leaves them, 30.4 / 30.8 / 35.1 hours)
  goes to the owner as the next section, "The question put to the owner, 2026-12-05: which anchors S389 plays",
  whole, with the warnings table S389's accept (1) asks for. S380 does not wait for the answer, which is S389's.
- **The fast suite in both builds** is the coordinator's gate, run on the staged tree before the closing commit.

## The question put to the owner, 2026-12-05: which anchors S389 plays

For the owner, through the coordinator. Written 2026-12-05 by the subagent that wrote this record, and corrected at
12:56 CET on the fast check. Nothing here is adopted (accept (6)). A copy of this section is at
`.tuning/coord/S380/record/S380_owner_question.md`; this section is the copy of record.

**Recommendation: A, the sixteen anchors as S375 leaves them, at their list ratings, 668 games a pairing, both
controls, 10+0.2 first; 30.4 / 30.8 / 35.1 hours.** No line of S380 shows an effect S389 could remove by its own
settings, and the one adjustment a line shows would be a new rating rule. The reasons are under "Recommendation".

The question matters only if S126's SPRT reads H1. On H0 or no verdict S389 closes unplayed and this question lapses
(S389 accept (0), DEC-392 (1)). It is asked now so that S389's pre-registration does not wait on it.

### Why it is asked

- **DEC-390 (4):** which anchors the release's gauntlet plays is not decided. S380 was to end with a recommendation,
  put to you in this form.
- **DEC-392 (1):** on an H1 of S126 the release gets its own gauntlet at both controls. You were told "about 29
  hours". DEC-392 (1) calls that "the triage's figure for nine anchors", but the close-out triage's table (its item
  2.2) priced the release gauntlet at 23.0 / 28.8 / 42.5 hours for 12 / 15 / 21 anchors, so the 29 was its middle,
  fifteen anchors. At the measured rates, nine anchors cost 17.1 to 19.8 hours (option B) and sixteen 30.4 to 35.1
  (option A).
- **S389 accept (1):** your ruling is recorded as a decision before S389's pre-registration is written, and the
  question has to name each anchor's harness warnings and say what the recommendation does about each one (below).
- **What the agent cannot settle:** the anchor set is part of the rating procedure, which is yours (DEC-067). DEC-382
  (7) requires that what could be chosen after a reading's number is seen is fixed before it, so the ruling comes
  before S389's first game.

### What S380 did

Over nine anchors, the claim's solves of chesso disagreed far beyond game noise: Cochran's Q 71.80 on 8 df at
10+0.2, where 15.5 is the 95 % point. S380 tested six candidate causes on the games that already existed, on 18553
Stockfish valuations of book exits and adjudicated final positions, and on 10420 new games: 6400 of anchors against
each other (E1), and 4020 of chesso's claim binary against three anchors under two settings each (E2). Each cause got
one verdict line per anchor set and time control, in words fixed before any game. There were 48 lines; at most 2.35
were expected to read "shown" by chance if no cause held. No correction for multiplicity was applied, and no figure
is a rating of chesso.

**Terms.**
- **Solve:** chesso's rating from its games against one anchor, taken at that anchor's list rating.
- **R:** a reading's rating, the plain mean of its solves (DEC-369 (1)).
- **h:** the 95 % half-width of that mean, `t(0.975, n-1) s / sqrt(n)`, with s the standard deviation of the solves
  over the n anchors (DEC-369 (1)). The bar reads R - h.
- **Offset:** one solve less the mean of the solves.
- **tau^2:** the variance between the anchors beyond game noise.
- **Re-anchored:** each anchor taken at its rating measured here, from anchor-against-anchor games with chesso not in
  them, instead of at its list rating.
- **Nine** is the claim's set (S152); **sixteen** is the nine plus S375's seven.

### Why the anchors disagree, as far as S380's lines say

Every line below is quoted as printed in the six readings under `adocs/data/`. Each reading's header reads "No
figure in this file is chesso's rating".

1. **Disagreement beyond sampling at both controls, in both sets: "shown".**

```
VERDICT | C6 | nine | 10+0.2 | test | shown | heterogeneity beyond sampling: generalised Q 76.67 on 8 df against 15.51 (B = 2000), GLS mean 3043.7
VERDICT | C6 | nine | 30+0.6 | test | shown | heterogeneity beyond sampling: generalised Q 45.13 on 8 df against 15.51 (B = 2000), GLS mean 3045.5
VERDICT | C6 | sixteen | 10+0.2 | test | shown | heterogeneity beyond sampling: generalised Q 133.82 on 15 df against 25.00 (B = 2000), GLS mean 3053.6
VERDICT | C6 | sixteen | 30+0.6 | test | shown | heterogeneity beyond sampling: generalised Q 64.60 on 15 df against 25.00 (B = 2000), GLS mean 3043.6
```

2. **Taking the anchors at their ratings measured here: "shown to remove" at 10+0.2.** S380's method defines this
   line as measuring "each anchor's list rating not holding here for any reason, the conditions included".

```
VERDICT | C1c | nine | 10+0.2 | adjustment | shown to remove | errors from the line bootstrap: Q 68.70 -> 7.90 on 8 df, tau^2 1504.6 -> -4.9 untruncated (1504.6 -> 0.0 truncated), Delta 1509.5, share 1.00, 95 % [619.3, 2333.0] re-centred, over 2000 replicates (re-anchored on the ratings here; the mean is unchanged, never R)
VERDICT | C1c | sixteen | 10+0.2 | adjustment | shown to remove | errors from the line bootstrap: Q 116.62 -> 15.73 on 15 df, tau^2 1081.9 -> 12.7 untruncated (1081.9 -> 12.7 truncated), Delta 1069.2, share 0.99, 95 % [568.2, 1544.8] re-centred, over 2000 replicates (re-anchored on the ratings here; the mean is unchanged, never R)
```

   After re-anchoring, what remains reads "not shown":

```
VERDICT | C2 | nine | 10+0.2 | test | not shown | non-transitivity after re-anchoring: generalised Q 8.47 on 8 df against 15.51 (B = 2000); diagonal Q 7.90 with the combined errors beside, described
VERDICT | C2 | sixteen | 10+0.2 | test | not shown | non-transitivity after re-anchoring: generalised Q 16.80 on 15 df against 25.00 (B = 2000); diagonal Q 15.73 with the combined errors beside, described
```

   No game was played at 30+0.6, so these two parts have no verdict there.

3. **The three conditions that differ from the list, each measured alone: "not shown" at the values tried.**

```
VERDICT | C1d | Stash v30.0 | 10+0.2 | paired experiment | not shown | chesso's solve against Stash v30.0 MO20 less against Stash v30.0 +2.5, 95 % [-28.8, 33.0]
VERDICT | C1d | FabChess v1.16 BMI2 | 10+0.2 | paired experiment | not shown | chesso's solve against FabChess v1.16 BMI2 MO5 less against FabChess v1.16 BMI2 +6.8, 95 % [-22.6, 36.9]
VERDICT | C1d | Weiss 1.1 | 10+0.2 | paired experiment | not shown | chesso's solve against Weiss 1.1 TB345 less against Weiss 1.1 -22.0, 95 % [-49.5, 5.4]
VERDICT | C1d | nine | 10+0.2 | adjustment | not shown | errors from the line bootstrap: Q 70.54 -> 56.95 on 8 df, tau^2 1539.5 -> 1766.9 untruncated (1539.5 -> 1766.9 truncated), Delta -227.4, share -0.15, 95 % [-763.8, 294.3] re-centred, over 2000 replicates (the nine moved by the playable differences)
```

4. **The rating scale: "not shown"; the seven among themselves: "shown".** C3a reads "not shown" for both sets at
   both controls, and C3b on both sets, for example:

```
VERDICT | C3a | sixteen | 10+0.2 | test | not shown | slope of solve on list 0.0882, 95 % [-0.0187, 0.1950] (t at 14); list error alone gives 0.0262 (tau^2 1101.3 over the list's variance 42020, an upper figure); shown only above it or below 0; permutation p 0.0996 over 20000
VERDICT | C3b | sixteen | 10+0.2 | test | not shown | slope of the ratings here on the list 0.948, 95 % [0.843, 1.053] (t at 14, from the residuals), against 1; the pool bootstrap's [0.874, 1.033] beside, game noise alone
```

   The seven alone, all within 14 list points of each other:

```
VERDICT | C3a (the seven) | sixteen | 10+0.2 | test | shown | disagreement without large differences: generalised Q 49.73 on 6 df against 12.59
VERDICT | C3a (the seven) | sixteen | 30+0.6 | test | shown | disagreement without large differences: generalised Q 13.71 on 6 df against 12.59
```

5. **Adjudication, draw rate and the opening book: "not shown".** All eight C4 lines (C4b and C4c, both sets, both
   controls) and all eight C5b lines read "not shown", for example:

```
VERDICT | C4c | sixteen | 10+0.2 | adjustment | not shown | errors from the line bootstrap: Q 119.06 -> 116.91 on 15 df, tau^2 1097.2 -> 1076.8 untruncated (1097.2 -> 1076.8 truncated), Delta 20.4, share 0.02, 95 % [-32.0, 72.4] re-centred, over 2000 replicates
VERDICT | C5b (interaction) | sixteen | 10+0.2 | test | not shown | line by anchor: Q over the anchors' balanced-less-unbalanced differences 17.23 on 15 df against 25.00
```

6. **Persistence of the offsets: "shown" across the claim's two controls, "not shown" across S267 and S152;
   Leorik 2.1 and 2.4 "persist"; the default arms played again: "not shown".**

```
VERDICT | C1a | nine | both | test | shown | S152 10+0.2 x S152 30+0.6: r 0.778 over 9 anchors (Blunder 7.1.0, Leorik 2.1, Blunder 8.5.5, Nawito-22.07, Leorik 2.4, Puffin 5.0, Weiss 1.1, FabChess v1.16 BMI2, Stash v30.0), 95 % [0.236, 0.951]
VERDICT | C1a | nine | 10+0.2 | test | not shown | S267 x S152 10+0.2: r 0.601 over 6 anchors (Blunder 7.1.0, Leorik 2.1, Blunder 8.5.5, Leorik 2.4, Weiss 1.1, Stash v30.0), 95 % [-0.412, 0.949]
VERDICT | C5c | nine | 30+0.6 | replay | persists | Leorik 2.1: first offset -82.8 at 10+0.2; on the second control -62.7, 95 % [-95.4, -27.6]
VERDICT | C5c | nine | 30+0.6 | replay | persists | Leorik 2.4: first offset +58.1 at 10+0.2; on the second control +57.2, 95 % [29.8, 85.3]
VERDICT | E2 replay | Stash v30.0 | 10+0.2 | test | not shown | the default arm played again less S152's solve +6.1, 95 % [-26.6, 40.4]
VERDICT | E2 replay | FabChess v1.16 BMI2 | 10+0.2 | test | not shown | the default arm played again less S152's solve -10.6, 95 % [-41.1, 19.3]
VERDICT | E2 replay | Weiss 1.1 | 10+0.2 | test | not shown | the default arm played again less S152's solve +4.7, 95 % [-27.4, 35.5]
```

The shares beside the adjustments are not additive: the causes overlap. "Not shown" means that line's interval
held its null, not that the cause is absent. What stays unexplained:
- which reason makes the list ratings fail to hold here (line 2 covers every reason, and line 3 tried three
  conditions at one value each);
- everything at 30+0.6 beyond lines 1, 4, 5 and 6;
- what the seven's disagreement comes from.

The anchors' ratings here are described, with no verdict (`adocs/data/S380_e1_sixteen.txt`, list less here):
Leorik 2.1 -108.8, Altair +61.1, Bread Engine 1.6.0 +47.3, FabChess +38.6, Stash v30.0 -38.8, Drofa 3.1.0 -28.8; the
other ten are within 21.

### The anchors' harness warnings (S389 accept (1))

The counts are the per-engine figures `tools/trim_console.py` wrote into the four recorded reports: S152's claim
(10+0.2) and second control (30+0.6), and S375's extension at 10+0.2 and at 30+0.6. "Threefold" and "fifty" are
fastchess's "PV continues after" a threefold repetition or the fifty-move rule; "Illegal PV" is its `Illegal PV
move`.

DEC-386 (2) ruled that they stay beside the reading: "They are an anchor's PV failing fastchess's check of a line,
not a move played; no game ended on one". In all four reports, "terminations outside normal/adjudication/time
forfeit" is 0 and "log lines matching disconnect, stall, illegal move or crash" is 0. S380's method does not read
the warnings, and no verdict line concerns them.

| anchor | list | 10+0.2 | 30+0.6 |
|---|---|---|---|
| Leorik 2.4 | 2829 | threefold 23826, fifty 2478 | threefold 32441, fifty 3762 |
| Nawito 22.07 | 2743 | Illegal PV 14787, fifty 2051, threefold 779 | Illegal PV 14925, fifty 978, threefold 829 |
| Puffin 5.0 | 2978 | threefold 11262 | threefold 15653 |
| Leorik 2.1 | 2567 | threefold 10436, fifty 406 | threefold 17772, fifty 1721 |
| Blunder 8.5.5 | 2662 | threefold 1 | fifty 44, threefold 1 |
| Counter 3.7 | 3003 | threefold 13407, fifty 1613 | threefold 13551, fifty 1832 |
| Inanis 1.5.0 | 2994 | threefold 13173, fifty 458 | threefold 14821, fifty 546 |
| Topple 0.7.5 | 3004 | fifty 1470, threefold 34 | fifty 4078, threefold 17 |
| Blunder 7.1.0, Weiss 1.1, FabChess 1.16, Stash 30.0, Drofa 3.1.0, Marvin 3.5.0, Altair 3.0.0, Bread 1.6.0 | | none | none |

chesso itself: threefold 4 (claim), 4 (second control), none (S375 at 10+0.2) and 5 (S375 at 30+0.6).

### Options

**How the hours are computed:** `668 x pairings / rate`, from measured gauntlet rates.
- At 10+0.2: 1470 games an hour (S267's second gauntlet), 1393.7 (S152's claim), 1231 (S375's extension) and 1212.8
  (S380's E2 on 2026-12-05, chesso's claim binary against six arms, 4020 games in 3 h 18 m 54 s, the lowest
  measured).
- At 30+0.6: 461.7 (S152's second control) and 406.4 (S375's extension).
- **Low** pairs 1470 with 461.7, **middle** pairs 1393.7 with 461.7, **high** pairs 1212.8 with 406.4. S389's file
  gives 30.4 / 30.8 / 35.0 for sixteen anchors. Its high figure pairs 1231 with 406.4, measured before E2; the slower
  E2 rate adds 0.1 hour, so the high figure here is 35.1.

None of the three options needs a probe stage: every anchor in them is already admitted, with its binary in
`references.tsv`. Preflight and pins take minutes. Each control runs over four hours, so it goes to the night
(DEC-155), and 30+0.6 takes more than one night.

| option | pairings | games a control | 10+0.2 hours at 1470 / 1393.7 / 1231 / 1212.8 | 30+0.6 hours at 461.7 / 406.4 | both, low / middle / high |
|---|---|---|---|---|---|
| A, the sixteen | 16 | 10688 | 7.27 / 7.67 / 8.68 / 8.81 | 23.15 / 26.30 | 30.4 / 30.8 / 35.1 |
| B, the nine | 9 | 6012 | 4.09 / 4.31 / 4.88 / 4.96 | 13.02 / 14.79 | 17.1 / 17.3 / 19.8 |
| C, the sixteen without Leorik 2.1 | 15 | 10020 | 6.82 / 7.19 / 8.14 / 8.26 | 21.70 / 24.66 | 28.5 / 28.9 / 32.9 |

**DEC-382 (7), read for this choice.** It fixes before a reading's number is seen what could be chosen after it.
It names:
- the load census;
- that a reading stands for its engine;
- that a re-measurement is played only on an engine changed by an H1, pre-registered afresh, read alone, never
  pooled and never the better of two;
- that an anchor failing in the run or missing from the day's list is dropped or the run restarted by rules
  written beforehand.

It does not forbid choosing a later reading's anchors before that reading's first game, on earlier data. Any of A, B
or C ruled before S389's first game meets its letter. S389's own `excludes:` forbids an anchor added after the first
game, and DEC-385 (3) forbids adding an anchor at all; neither is touched by A, B or C.

**A. The sixteen as S375 leaves them** (the procedure as it stands).
- *Changes:* nothing. S389 runs as written: the sixteen at their list ratings on the claim's page, 668 games a
  pairing, 10+0.2 first.
- *Costs:* 10688 games a control; 30.4 / 30.8 / 35.1 hours.
- *Risks:* the disagreement line 1 reads as beyond sampling enters h through the solves' spread, as in DEC-389's
  reading, and the coverage sentence binds (DEC-390 (5)). No S380 line shows an effect of the conditions tried, the
  adjudication or the book (lines 3 and 5). A figure under 3000 is recorded as read, with no anchor, control or game
  added after it (S389 accept (6), DEC-385 (3)).
- *Leaves unmeasured:* why the list ratings do not hold here; the 30+0.6 side of line 2; any effect of the warnings.
- *The warnings:* every anchor keeps its warnings, which stay beside the reading per DEC-386 (2). S389 prints each
  anchor's counts from its own report beside its solve, as the table above does for the recorded runs.

**B. The nine of the claim only.**
- *Changes:* the seven of S375's extension are not played, so the reading has the nine anchors of S152's claim.
- *Costs:* 6012 games a control; 17.1 / 17.3 / 19.8 hours, 13 to 15 hours fewer than A.
- *Risks:* it undoes DEC-385's extension, which was taken to narrow the interval. S380's step file, following
  `adocs/methods_study.md` section 7, states that more anchors narrow h and more games do not. With n = 9 in place of
  16, h's `t / sqrt(n)` factor grows; what the spread s would be on the release is not measured.
  For context only: the C3a lines print tau^2 1539.5 for the nine and 1101.3 for the sixteen at 10+0.2 (784.1 and
  386.3 at 30+0.6). Those are figures from different game sets, S152's runs against S152's and S375's pooled, and no
  line compares them.
- *Gives up:* the seven anchors near 3000 that the extension added; the release is not measured against them.
- *Leaves unmeasured:* as A, and the release against the seven.
- *The warnings:* keeps those of Leorik 2.4, Nawito, Puffin, Leorik 2.1 and Blunder 8.5.5. It drops those of Counter,
  Inanis and Topple along with their anchors, not because of them.

**C. The sixteen without Leorik 2.1.**
- *Changes:* the anchor whose list rating and rating measured here differ most in both sets (described: -93.8 in the
  nine, -108.8 in the sixteen) is not played.
- *What is measured about it:* its offset in the claim's games is -82.8 at 10+0.2 and -62.7 at 30+0.6, negative at
  both controls, and it "persists" (line 6). In the claim's games, dropping an anchor with a negative offset raises
  the mean of the remaining solves. Whether that offset carries over to the release engine is not measured: the
  offsets were taken on the claim binary, and S267 against S152 reads "not shown" (line 6).
- *Costs:* 10020 games a control; 28.5 / 28.9 / 32.9 hours.
- *Risks:* the anchor is chosen by numbers already seen on an earlier engine, its delta and its offset. Ruled before
  S389's first game, that meets DEC-382 (7)'s letter; whether it moves the release's R, and in which direction, is not
  measured. The set also loses one of its two anchors below 2600.
- *Gives up:* one anchor, n = 15.
- *Leaves unmeasured:* whether Leorik 2.1's delta comes from its list rating or from a condition here (not
  separated); the other fifteen as in A.
- *The warnings:* drops Leorik 2.1's threefold and fifty-move blocks with it; the others as in A.

**Not offered, named so that the lever is visible:**
- *R re-anchored on ratings measured here* (line 2's adjustment applied to the release). This would be a new rating
  rule. S380's method labels every re-anchored figure "never R", and nothing in the project defines or validates it as
  a rating. It would also need the anchors' ratings here at 30+0.6, which no run measured, and no
  anchor-against-anchor rate at 30+0.6 has been measured to price that. If you want it, it is a design step of its
  own, pre-registered, before any release run.
- *Dropping an anchor for its warnings* (for example, Nawito's `Illegal PV move`). S380 read nothing about the
  warnings, and DEC-386 rejected dropping Nawito's games for them ("no rule written before the run reads a PV warning
  as a fault of the game"). Nawito's described delta is +5.4 in the nine and -8.4 in the sixteen.
- *More games a pairing:* 668 is DEC-067's and DEC-072's figure, and S380's step file states that more games do not
  narrow h.

### Recommendation

**A**, for three reasons:
1. No S380 line shows an effect S389 could remove by its own settings: the conditions tried (line 3), the
   adjudication and the book (line 5) and the scale (line 4) read "not shown".
2. The one adjustment a line shows, re-anchoring (line 2), is a rating rule that does not exist. Adopting it inside
   S389 would invent one.
3. B and C each give something up. B gives up seven anchors and the extension DEC-385 took to narrow the interval.
   C drops an anchor on numbers seen on another engine, and whether they carry over is not measured.

A costs 30.4 / 30.8 / 35.1 hours. S389's file prices it at 30.4 / 30.8 / 35.0, the high figure measured before E2's
slower rate. Every anchor's warnings stay beside the reading, counted, as DEC-386 (2) rules.
