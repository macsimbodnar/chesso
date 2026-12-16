id:         S457
goal:       the full-density refit -- T0's command run on every admitted qs row of T0's 132716 training games, 109.6 a game, held-out d +0.00074526 +/- 0.00010566 against T0 (DEC-444) -- is decided against HEAD by one `{0, 5}` SPRT at 8+0.08, after DEC-371 (1)'s guard on 12000 fresh games of HEAD; on H1 it lands by S126's landing rules, on H0 or no verdict 46 rows a game stands and nothing lands
accepts:    (0) the step starts only on the owner's word on DEC-392 (1) and DEC-394 (4), recorded as a decision later than DEC-445; before it, no stage that holds the machine runs; (1) before the first stage, this file carries the pre-registration below and `adocs/data/S457_density.sh` its stages (`rows`, `margin`, `training`, `movement`, `feasible`, `paste`, `candidate`, `scale`, `seeds`, `sample`, `guard`, `collinear`, `weights`, `stage`, `gates`, `sprt`), committed, every stage refusing an input whose sha256 is not the one named here and writing into its record the build it read with, that build's stamp and its binaries' sha256 (DEC-376 (6)), and `adocs/data/S457_weighted_gain.py` reproduces `adocs/data/S126_refit.py` `gain_of` exactly at w = 1 on S126's guard fixture, `s126/l2/fit/guard/guard/start.txt` (`c9be0e08...`) and `candidate.txt` (`f256d078...`) against `gain.txt` (`39e6eea9...`) beside them, and reads a planted per-game fixture whose weighted answers are known; (2) the density rows are 14550543 rows of 132716 games at sha256 `0fcee1fb...` and the candidate is `s126/close/density/fit/fit.vector` (`283412f5...`) with `fit.hpp` (`f75dfab5...`), as DEC-444 (5) keeps them; (3) the fit's frozen census (`9c97a62b...`) at the candidate over the density rows at K 1.3083 with `--also 300`, read by `adocs/data/S122_screen.py` `margin_read --round 1 --margin 300`, prints `MARGIN 300`, and `S122_screen.py` `clamp` at 300 prints no `STOP` (DEC-333 (6)'s 1.0 %); otherwise the step stops for the coordinator before any game; no fit is made inside this step (DEC-445 (1)); (4) section 2's readings, each on the build section 2 names for it, every stop among them passed, before the guard's games: the training rows' audit, ties and R^2 on build S; movement with no group zeroed, and the curve's columns read by the coordinator before the paste; `feasible`; the paste's checks; the exact check equal game for game; `feature_audit` at the candidate; K, truncation and spread recorded; the scale by phase recorded (DEC-379 (3)); (5) 12000 guard games of HEAD at seed 2027160000 with S126's guard settings, the `seeds` check passing first, the run's terminal marker read, their own rule-H games dropped; (6) the guard of section 3, each set at its own K from REF's tune build: condition 1, d_guard > 1.645 se_guard; condition 2, abs(d_guard - d_fixed) <= 2.58 sqrt(se_guard^2 + se_fixed^2); `guard: pass`, or the step stops for the coordinator before any SPRT game; (7) the close's C2 rule on the fresh sets finds no pair moved apart at flat gain, or the step stops for the coordinator; (8) the weighting readings of section 5 on the fixed, side and fresh sets, each labelled by its pre-registered rule and recorded, deciding nothing; (9) the staged tree of section 6: `CORRHIST_MAX`'s range top at the new `PAWN`, every golden re-derived by its script, inside DEC-299's guard the ceilings and budgets the script answers applied, the owner's stops read in DEC-334's form, `adocs/data/S422.sh`'s five configurations, M06a and the six second-phase mutants killed, the TESTS gate in both builds, `tools/gate_extra.sh` and the Debug self-play with no `Assertion`, all on the staged tree before the run, the reds the SPRT plays over named; (10) the SPRT exactly as section 7 states it, its pre-registration naming what DEC-387 (6) lists, the scale by phase first, the open DEC-171 findings re-read and named on the day, its banner read before the first game finishes, its abort rule applied, the verdict recorded with DEC-220's block, the trimmed log and `candidate.diff` under `adocs/data/` (DEC-254); (11) `git log REF.. -- src/` shows no commit at the verdict, and on H1 none but the landing's (DEC-445 (5)); (12) on H1, DEC-371 (10)'s Stockfish check of every adjudicated decisive game (section 7), the owner's ruling where a stop of DEC-371 (9) was read, the paste landing byte for byte as played, the TESTS gate green in both builds at the landing commit, the documents of section 8 in it, the ledger in the next (DEC-398), and the block boundary's two drift points (DEC-445 (7)); on H0 or no verdict nothing under `src/`, `tests/` or `tools/` lands, nothing more is played (DEC-445 (6)), the reading is recorded as zero or unresolved, and 46 rows a game stands; (13) what section 9 lists stays in place until this step closes or the owner drops it
touches:    adocs/data/S457_density.sh, adocs/data/S457_weighted_gain.py, adocs/data/S457_*.txt and .log (the readings, the adjudication check, the trimmed SPRT log), adocs/data/S457_candidate.diff, adocs/data/README.md, this file; on H1 only: src/eval_tables.hpp and src/evaluation.cpp (the weights as the tuner emits them), src/search_params.hpp (`CORRHIST_MAX`'s range top and the "since S126's" pawn sentences), the golden sites under tests/ each by its script, specs.md, MANUAL.md, DEV_MANUAL.md, adocs/data/S385_provenance.py (`file_row` for src/eval_tables.hpp)
excludes:   any fit: no margin round, no fit continued from HEAD's constants, no K re-fitted for the fit, no group refit, no bisection; the corpus regenerated (DEC-394 (4): phase three's); any `src/` change but the paste's, and any other `src/` commit from REF to the verdict and on H1 to the landing; the harness batch mid-way through the SPRT; changing 46 in `tools/corpus_split.py` or any recipe text; the tuner's sources; a 32+0.32 reading on any outcome; any reading of S126's 2027140000 guard games for this candidate; any network work (DEC-378, DEC-384); another engine's constants as a seed or an expectation; a chess judgement of the agent's own
decisions:  DEC-445, DEC-444, DEC-392, DEC-394, DEC-371, DEC-373, DEC-376, DEC-379, DEC-380, DEC-381, DEC-387, DEC-443, DEC-333, DEC-299, DEC-305, DEC-307, DEC-059, DEC-259, DEC-286, DEC-368, DEC-143, DEC-155, DEC-063, DEC-171, DEC-220, DEC-254, DEC-334, DEC-362, DEC-363, DEC-393, DEC-398, DEC-406, DEC-142, DEC-141, DEC-258, DEC-423, DEC-424, DEC-202, DEC-235, DEC-372, DEC-409, DEC-135
closes:     <!-- none: S126's density reading, DEC-371 (1), a finding filed by DEC-444 -->
paused_by:
author:
done:

**This step does not start without the owner's word on DEC-392 (1) and DEC-394 (4).**

- DEC-392 (1), his, made S126 the release's only strength work.
- DEC-394 (4) says "the next fit of the hand-crafted evaluation is phase three's".
- A second strength step before the release "changes the first and amends the second, and is his" (DEC-444 (4)).

DEC-444 filed this step on 2026-12-11, not started. The question was put to him on 2026-12-12, in DEC-265's form, and
is not answered as this file lands. Until he rules, its entry stands in part IV, carried out of phase one by name
(DEC-394). DEC-445 rules the design it is filed with and starts nothing; his answer is a later decision. Everything
below is written for the case that he gives his word to play it before the release.

**Paths.** A path that begins `s083/`, `s122/`, `s126/` or `coord/` lies under `.tuning/`: it is the machine's and
gitignored (DEC-235), and each is named with its sha256's first hex. `.tuning/apply_fit.py`, `.tuning/verify_fit.py`
and `.tuning/reanchor.py` are tracked.

## Why

S126's close took DEC-371 (1)'s density reading as DEC-443 narrows it. T0's command ran unchanged on every qs row the
corpus's preparation admits, from the same 132716 training games: 14550543 rows, 109.6 a game, against the corpus's
6064697, which `tools/corpus_split.py` `sample` caps at 46 a game.

**What it read** (`s126/close/density/gain.txt`, `0e69ceb2...`), on the early stop's file (the fixed view less H,
1283495 rows of 11548 games) at margin 300 and K 1.3083:

- T0 0.079375, the density fit 0.078629;
- d = +0.00074526 +/- 0.00010566 by game, against m 0.000082;
- 41 % of T0's own gain over its start, +0.00182498, at the same K.

**What it can mean** (DEC-444 (2)).

- The corpus's cap weights games almost equally; the density file weights them by length, as every held-out file
  here does. The longest quarter of games carries 40 % of the rows at full density and 25 % under the cap. Part of d
  may be the fit matching the held-out file's weighting rather than learning from more positions.
- The ledger in `adocs/plan.md` holds twelve SPRT verdicts on evaluation changes chosen first on a held-out loss
  (DEC-259's family screens, and S083's and S126's refits): eight H1 and four H0. The H0s are S136, and S124's
  endgame family with its two parts.
- The two refits are the closest cases. S083's held-out 0.001026 read +116.07 +/- 23.26 Elo, and S126's 0.00182498
  read +81.53 +/- 19.41: 2.5 times apart per unit of gain. Both were early stops (568 and 742 games), so both are
  biased upward (DEC-063; DEC-423 (2) says so of S126's).
- None of this predicts what this candidate would read.

Games decide. DEC-444 (3) files this step: the density fit as a candidate against HEAD, guarded on fresh games as
DEC-371 (1) guarded the landed fit, with readings pre-registered that separate rows from weighting, decided by one
SPRT. What each outcome means is stated below, before a game is played.

## The design the step is filed with: the coordinator's rulings of 2026-12-11, DEC-445

1. **DEC-445 (1). The margin stays HEAD's 300.** A census on the density rows that does not read `MARGIN 300`, or
   reads a clamp `STOP`, stops the step for the coordinator before any game. No fit is made inside this step.
2. **DEC-445 (2). The weighting readings are records and decide nothing.** The guard on fresh games decides whether
   the SPRT is played.
3. **DEC-445 (3). 12000 fresh guard games of HEAD at unused seeds**, [2027160000, 2027172000), played after the fit.
4. **DEC-445 (4). The guard drops every position the density file holds**, in every set (DEC-379 (1)'s population
   rule).
5. **DEC-445 (5). `src/` is frozen strictly from the candidate's REF to the verdict, and on H1 to the landing.**
6. **DEC-445 (6). On H0 or no verdict nothing more is played.** There is no 32+0.32 estimate.
7. **DEC-445 (7). On H1 the step's close is a block boundary with both drift points.** DEC-202's 32+0.32 reading is
   not owed.

Every other rule of S126's carries, as DEC-445 words it. The section "S126's rules, and how this step carries each"
lists each: carried, moved by a later decision, or without an object for a candidate already fitted.

## The candidate, fixed before anything runs

- **Files.** `s126/close/density/fit/fit.vector` (`283412f5...`) and `fit/fit.hpp` (`f75dfab5...`); its log
  `fit/fit.log` (`0c954e94...`) and record `s126/close/density/density.txt` (`f08181de...`). DEC-444 (5) keeps the
  stage's outputs whole.
- **Command.** T0's round-2 command with `--data` and the outputs changed:
  - the fit's frozen tuner (`1b42bef6...`), built at `f75e546`, starting from its compiled constants, which are
    `f75e546`'s (recorded as `s126/l2/pre/k/k.vector`, `04ac8b0f...`);
  - `--k 1.3083 --margin 300 --optimiser adam --lr 1 --lambda 0 --epochs 20000 --patience 20 --hold-levels`, with
    T0's freeze and its tie list `s126/l2/pre/ties/ties.txt` (`27eead62...`).
  - It converged in DEC-371 (5)'s sense: stopped by patience, best epoch 4400, stopped at 6400, under the 20000 cap.
- **Piece values,** density against T0 (HEAD): `PAWN` 92 / 99, `KNIGHT` 344 / 376, `BISHOP` 312 / 345, `ROOK`
  477 / 525, `QUEEN` 918 / 1011. These are data, read beside the verdict, deciding nothing.
- **HEAD's side of every census:** T0's `s126/l2/fit/r2_m300/e20000/fit.vector` (`6bc17443...`) and `fit.hpp`
  (`858d3a65...`).
- **REF:** the commit this step starts at, its `src/` equal to `d011b158`'s unless a `src/` commit lands before the
  start. `paste_check` and `src_check` read against REF.

## What is pre-registered before anything runs

### 1. The rows and the candidate held

`S457_density.sh rows` checks the density file's sha256. If the file were missing, against DEC-444 (5), the stage
stops for the coordinator and rebuilds nothing. Every later stage refuses a candidate whose two files are not the
sha256 above.

### 2. Before the guard's games: the builds, the margin, the training rows, the candidate

**The builds** (DEC-376 (6)). Each stage's record names the build it read with, the build's stamp, and its binaries'
sha256. A stage refuses a build that is not the one this table names.

| build | what | read for |
|---|---|---|
| F | the fit's frozen tools, `s126/l2/fit/bin/`: `tuner` (`1b42bef6...`), `margin_census` (`9c97a62b...`), `test_tuner_gradient` (`527495ef...`), built at `f75e546` | the margin census; K at the fit's start on its own rows; every census of section 3; the scores of section 4's counterfactuals |
| S | a clean Release build at `f75e546`, in a worktree of its own: `chesso`, `tools/feature_audit` and the trace library, stamped `f75e546` with no `-dirty` | the training rows' readings: DEC-376 (6) binds them to a clean build whose `src/` and `tools/` are the fit tuner's commit, and `f75e546`'s constants are the fit's start |
| R, RT | REF's clean Release and tune builds, `build` and `build-tune`, stamped REF | `datagen` for the guard games; each set's own K at REF's constants; `feasible`'s proofs; the trace library `adocs/data/S126_phase3_rows.cpp` is compiled against for the scale and collinearity readings |
| C, CT | the staged tree's Release and tune builds: a worktree at REF with the paste, stamped `<REF>-dirty`, its difference from REF the paste's alone (`paste_check`, `src_check`) | K at the candidate; the exact check; `feature_audit`, `truncation_scan` and `tools/eval_spread` at the candidate; section 6's goldens and gates; the SPRT's candidate |

**The margin** (DEC-445 (1), DEC-371 (6)). F's census at the candidate over the density rows, `--also 300`, at K
1.3083, then two reads of it:

- `adocs/data/S122_screen.py` `margin_read --round 1 --margin 300`. At round 1 any pass at 300 reads `MARGIN 300`,
  whatever the pick.
- `S122_screen.py` `clamp --margin 300`. DEC-333 (6)'s stop: a clamp share past `CLAMP_SHARE_BOUND` 1.0 % prints
  `STOP`, as `S126_refit.sh` `fit` stops on it.

Anything but `MARGIN 300` with no `STOP` stops the step for the coordinator, and no fit is made.

- **Beside it, recorded and deciding nothing:**
  - on the fixed view at 300 the density vector reads bound 0.065 % and graded mass 6.01 %, against `ROW_BAR` 0.5 %
    and `MASS_BAR` 10 % (`tools/margin_census.cpp`; `s126/close/density/density_census.log`, `899ea7d4...`);
  - the fit's trace reports the clamp binding on 8647 of 14550543 rows, 0.059 % (`fit/fit.log`).
- **Not used:** `adocs/data/S126_refit.sh` `fit`, which opens round 1 with a new fit at its `SHIPPED_MARGIN` of 275.

**The training rows' readings, on S.** S126 read these on its own training rows before its fit (`S126_refit.sh`'s
"BEFORE THE FIT"). The density file is this candidate's training rows, and no stage has read it yet:

| reading | how | rule |
|---|---|---|
| `audit` | S's `tools/feature_audit` with the refit's free names over the density rows, `--no-columns`, judged by `adocs/data/S126_audit_check.py` (DEC-376 (1)'s rule: 1131 free at rank 1084, nullity 47 = 32 dead + 7 gauges + 8 levels, no collinearity at 0.99) | a different reading stops (DEC-373 (4), DEC-371 (5)) |
| `ties` | `adocs/data/S126_ties.py` over that audit's support lines, each shipped tie under its own step's rule (DEC-376 (2), DEC-371 (13)) | a list other than `s126/l2/pre/ties/ties.txt` (`27eead62...`), or a free cell under 1000 games no shipped tie covers, stops: the fit ran with that list |
| `ksr2` | `adocs/data/S126_ks_r2.cpp` compiled against S's trace library, over the density rows | with the five frozen (`king_safety.attackers` in the freeze) the ten readings are recorded and the stage passes on the freeze (DEC-376 (1), DEC-371 (14)) |

DEC-376 (6) also re-took its readings on the landed tree before the fit. Here the fit has run, so the readings are
taken before the first SPRT game instead, and a failure stops the step for the coordinator.

**Movement and the curve's columns** (DEC-371 (7), DEC-376 (1)). `S126_refit.py` `movement` over the candidate's
header against HEAD's, no build. A group zeroed at the candidate and not at HEAD stops (DEC-371 (7)); a frozen group
moved is a failure. The report names the curve's columns with their HEAD and fitted values, and the coordinator reads
them before the paste and says so in this file (DEC-376 (1)).

**`feasible`** (DEC-380 (2)). `S126_refit.sh` `feasible`'s form: the engine's headroom proofs at REF's tree, S368's,
on the candidate's header. A fail stops; S382's reach and S383's width are named as open findings.

**The paste.** `.tuning/apply_fit.py <fit.hpp> --root <worktree at REF>` (`3f5e0598...`); `.tuning/verify_fit.py`
1214 of 1214 (`a92b8e0f...`); `S126_refit.py` `params_check`, `paste_check` and `src_check`; bench recorded; C and CT
built.

**The readings at the candidate** (DEC-371 (4), (5), (7)):

| reading | how | rule |
|---|---|---|
| K | the `k` stage's form at margin 300 over the density rows: F's tuner at the fit's start; RT's tuner at REF's constants; CT's tuner at the candidate's | records, with the ratios and the piece values (DEC-371 (4)) |
| Exact | CT's `margin_census` at its own constants against F's census `--vector` the candidate, on the early stop's file, game for game, in the close's `exact` form | a difference stops: the tree would not be the candidate |
| `feature_audit` at the candidate over the density rows | C's, judged by `S126_audit_check.py` | a failure is a finding and stops |
| Truncation and spread | C's `truncation_scan` worst against the bound (3.875 while the curve is live and tempo 0), and C's `tools/eval_spread` (S126's step file, "The margin") | reported (DEC-371 (7)); the truncation goldens, whose reading is "0 past their own bound" (`adocs/data/S126_goldens.txt` section 10), are re-derived by script in section 6, and a red there is named before the run |

**The scale by phase** (DEC-379 (3), carried by DEC-387 (6)). On the side set, prepared as section 3 prepares it,
`adocs/data/S126_phase3_rows` compiled against RT's trace library scores HEAD's vector (A) and the candidate (B) at
margin 300, and `adocs/data/S126_phase3.py` `scale` prints, as S126's selection read it:

- K per phase bucket at HEAD and at the candidate;
- the slope of the candidate's score on HEAD's, by bucket;
- the spread of |score| for each;
- the gain at each vector's own single K and at its own K per phase bucket, jackknifed by game.

It is a record and decides nothing, as S126 read it before its run (`adocs/data/S126_sprt.sh`, "The scale by
phase"). What it is for here: the density fit lowers every piece value against HEAD's (`QUEEN` 918 against 1011,
`PAWN` 92 against 99), so the evaluation's scale moves against search margins set on HEAD's scale, and the reading
shows by how much in each phase. The run names it as the risk it carries (section 7). The gain at each vector's own K
per phase bucket is the calibration-free gain S126 selected on (DEC-381 (4)).

### 3. The guard: DEC-371 (1) on fresh games (DEC-445 (3), (4))

**The games.**

- 12000 games of HEAD's `datagen` (R) with S126's guard settings, as `adocs/data/S126_refit.sh`'s "THE SETTINGS"
  states them: `--leaf qs --games 12000 --nodes 100000 --threads 12 --quiet-limit 30000`, everything else the corpus's
  defaults.
- Seed 2027160000: games [2027160000, 2027172000), workers [2027160000, 2027160012).
- The `seeds` check of `S126_refit.sh`'s form scans every datagen settings line under `.tuning/` and `adocs/data/` and
  every reserved range, and refuses any overlap. No record under `adocs/` names a seed from 2027160000 to 2027179999.
- Detached, with a terminal marker on every exit path.
- Played after the fit, which DEC-371 (1)'s "before the fit" cannot be for a fit already made; they stay unread until
  this candidate's guard, as DEC-387 (5) kept its own (DEC-445 (3)).

**The sets**, every row on a position the density file holds dropped (`adocs/data/S122_screen.py` `sample_prep
--exclude` the density file), rule H's games dropped at read time (DEC-381 (4)):

- **the fixed set:** `s126/l2/corpus/fixed_qs.tsv` (`bc41d9ae...`), prepared before the guard's games. The density
  file was cut without validation positions, so every row is expected to stay; the count is the record;
- **the side sample:** S122's, less H, `s126/l2/corpus/side_qs_inside.tsv` (`0da9de47...`), prepared before the
  guard's games, read beside and deciding nothing;
- **the guard:** the new sample's rows inside |column 3| < 1000, less its own rule-H games
  (`adocs/data/S126_phase5.py` `games --view qs --order s352`, then `adocs/data/S126_l2_sample.py`).

S126's 2027140000 guard games are not read for this candidate: their read record, `s126/l2/sample/reads.txt`, binds
them to one fit (DEC-387 (5)'s precedent, DEC-445 (3)).

**K and the losses.**

- Each set's own K at REF's constants comes from RT's tuner, `--epochs 0 --only material`, at margin 300. This is
  DEC-376 (5)'s form and `read_sample`'s probe, with F's tuner replaced because it carries `f75e546`'s constants.
- The losses by game come from F's census with `--vector` at HEAD's vector and at the candidate, each set at its own
  K and margin 300.
- d = loss(HEAD) − loss(density), jackknifed by game (`S126_refit.py` `gain_of`).

**The rule** (`S126_refit.py` `guard_read`, `SIGNIFICANCE` 1.645, `AGREEMENT` 2.58):

- condition 1: d_guard > 1.645 se_guard;
- condition 2: abs(d_guard − d_fixed) <= 2.58 sqrt(se_guard^2 + se_fixed^2), with d_fixed the fixed set at its own K.

The density stage's +0.00074526 is at the training K 1.3083 and is not d_fixed. In S126 the fixed set read
+0.00169046 at its own K 1.1239 against +0.00182498 at 1.3083 (`s126/l2/fit/guard/reading.txt`).

**The outcome.** Both conditions hold: `guard: pass`. Either fails: the step stops for the coordinator before any
SPRT game, DEC-371 (1)'s form. DEC-371 (1)'s recommended answer, regeneration by HEAD, is phase three's here
(DEC-394 (4)), so the answer this file expects is that the step closes unplayed with 46 a game standing. No second
sample, no re-read.

### 4. After the guard: the collinearity rule (DEC-371 (5))

This is the close's `collinear` rule, taken whole (`adocs/data/S126_close_readings.sh`, "collinear"), on RT's trace
library and F's census:

- pairs are each `_mg` cell with its `_eg` cell;
- near-collinear means cos >= 0.80 over the training rows (here the density rows) at the start
  (`s126/l2/pre/k/k.hpp`, `c1d4e4ce...`);
- moved apart means |(d_mg − d_eg) − (median(row_mg) − median(row_eg))| >= 200;
- at flat gain means collapsing every such pair leaves the fresh sets' loss within one error, |e| <= se, with fresh =
  the new guard set and the side sample pooled by game, each at its own K.

C2 non-empty with |e| <= se is a finding and stops for the coordinator. C1, C3 and C4 are printed beside and decide
nothing.

### 5. The separating readings: records, deciding nothing (DEC-445 (2))

`adocs/data/S457_weighted_gain.py` reads the per-game census files (`index game rows sse`). Each game's sse and rows
are weighted by w_g, and the error is `gain_of`'s jackknife by game.

| reading | w_g | what it is |
|---|---|---|
| D | 1 | full density |
| C | min(n_g, 46) / n_g | the loss as the corpus's own draw weights each game: its exact expectation, no seed |
| E | 1 / n_g | each game equal |
| T | 1, by tercile of n_g, cut on each set's own n_g | where d sits by game length |

**Labels, fixed now, for C and E on each set:**

- "holds": d_w > 1.645 se_w;
- "not shown": abs(d_w) <= 1.645 se_w, which says no more than that;
- "reversed": d_w < −1.645 se_w.

**T carries no label.** Both explanations predict a gain in long games, since the extra rows come only from games
with n_g > 46.

**The sets:**

- R1, the fixed view at the training K 1.3083 (`s126/l2/fit/fixed_candidate.txt`, `95eff70a...`, and
  `s126/close/density/density.games`, `3b5a2e07...`). Both files exist; it may be read once this section is
  committed.
- R2, the side sample.
- R3, the fresh set.

R3 is read first, with R1 and R2 beside. None stops the step or moves the SPRT. The SPRT's outcome is recorded
beside them.

### 6. The staged tree, all before the run (DEC-371 (9))

1. **The tree** is C and CT of section 2: the paste, its checks and the exact check already passed.
2. **The search parameters:** `CORRHIST_MAX`'s range top moves to the new `PAWN` (DEC-307 (2)), and the "since
   S126's" sentences name S457.
3. **Every golden by its script**, by `adocs/data/S126_goldens.txt`'s table (DEC-142).
   - Inside DEC-299's guard the mate-carry ceilings and budgets the script answers are applied (DEC-371 (9)).
   - The stand-pat cases' bounds stay offsets from `QUIET_ROOK_EVAL` (+15, −85) and move with it.
   - A red `POSITIONAL_ROOM` (`tests/test_evaluation.cpp`) is answered by DEC-059's re-anchor, as DEC-371 (9) has it.
     The re-anchored vector is then the candidate, recorded before any SPRT game.
   - A mate-safety property red that is not a golden takes DEC-305's form: no SPRT before its node and rule are
     found by tool.
4. **The owner's stops**, read in DEC-334's form (DEC-371 (9)). The SPRT plays the staged tree and the owner rules
   only on H1:
   - `EXACT_FLOOR` under 157;
   - `MATE_IN_THREE_FLOOR` under 11;
   - a mate-carry ceiling up by more than 2;
   - a recurrence of `test_tuner_gradient`'s 1e-6.
5. **The configurations and mutants:** `adocs/data/S422.sh`'s five configurations; M06a with the six second-phase
   mutants (B04, C02, C05, C07, R02, MW02), each killed by its own case (DEC-393 (5)).
6. **The gates:** the TESTS gate in both builds, `tools/gate_extra.sh` and the Debug self-play grepped for
   `Assertion` (DEC-371 (9), DEC-141).
7. **The reds:** any red the SPRT plays over is named in this file before the run, as S126's three were.

### 7. The SPRT

**The block:** `SPRT | cand <REF>+<hex> vs ref <REF>, 8+0.08, Hash=16, noob_3moves.epd, {0, 5} nElo`, alpha = beta =
0.05.

- 8+0.08 for an evaluation change (DEC-286); `{0, 5}` by DEC-259 (b) and DEC-371 (10).
- Concurrency 12, one thread a side, `fastchess.sh`'s adjudication unchanged.
- `books/noob_3moves.epd` (untracked, `2011193b...`) is copied into the worktree first.

**What its pre-registration names** (DEC-387 (6)):

- **the scale by phase, the risk this run carries** (DEC-379 (3)): section 2's figures, K per phase bucket at HEAD and
  at the candidate and the slope by bucket, written into the run's block before the run;
- the candidate and why it is played: the density fit, filed by DEC-444, as fitted;
- mop-up at HEAD's weights on both sides, frozen in the fit;
- the filtered labels: the density rows are the same filtered games as T0's corpus (DEC-381 (4), DEC-387 (1));
- the fresh guard and its reading;
- every open finding by id (below);
- the A/A question, answered on the day.

**Cost** (DEC-143; `adocs/testing_strategy.md` section 1.1):

- 41861 games at the midpoint, 19.84 h at 2110 games an hour;
- 25591 on a bound, 12.13 h;
- about 4100 games, 1.9 h, if the true effect is 20 nElo (S126's inferred 71074 / (e − 2.5));
- cap 20950 rounds, 41900 games, 19.86 h;
- watcher ceiling 40 h, wall-clock only while awake;
- a night start (DEC-155).

**The A/A:** none owed unless a harness change has landed since S124's of 2026-11-12. If one has, its one A/A is read
first (DEC-394 (2)).

**The abort rule**, `adocs/data/S126_sprt.sh`'s seven items: void and nothing read on

1. a crash, disconnect, stall or illegal move;
2. time forfeits over 1.0 % of either engine's games (`tools/forfeit_report.py --max-pct 1.0`);
3. a banner that is not the pin;
4. another load while it plays, read by DEC-363's bins;
5. mains power lost, a hang or an uncommanded reboot;
6. the 40 h ceiling with neither bound;
7. the owner's stop, resumed under DEC-362.

Nothing stops it on its figures.

**The open DEC-171 findings this run is taken while open** (`plan.md` "How a change is measured", "Every run"). As at
2026-12-12, from part II and the pending files' `closes:`; re-read and re-named on the day.

- **The `src/` fillers the freeze holds:**
  - S351 (2026-12-01_adversarial-F05);
  - S354 (2026-12-01_adversarial-F08);
  - S353 (2026-12-01_adversarial-F07);
  - S393 (`Hash`'s refused allocation unreported over UCI, DEC-171 (b));
  - S383 (`evaluate()`'s width unproved) and S382 (`ks_curve_reach`), both read at the candidate in section 2;
  - S348 (2026-12-01_adversarial-F01, -F03);
  - S411 (S385's F16).
- **The harness batch:**
  - S371 (runs end their engines);
  - S377 (2026-12-03_claim-F03);
  - S361 (2026-12-01_tools_methods-F01, -F02);
  - S356 (`fastchess.sh`'s identity check);
  - S363 (2026-12-01_tools_methods-F04);
  - S355 (the rating tool's request);
  - S451 (short shas spelled one way);
  - S453 (a boundary script's toolchain);
  - S372 (every run leaves its hours).
- **The tools S457 runs:**
  - S365 (2026-12-01_tools_methods-F09, the tuner's number parsing);
  - S395 (`datagen`, `feature_audit` and `margin_census` numeric parsing);
  - S399 (the tuner's game split; no fit here);
  - S394 and S410 (the tuner fixture's goldens);
  - S452 (golden scripts run as written).
- **The rest:**
  - S403 (the gate on bash 3.2);
  - S409 (the portable arch's test path);
  - S378 (`spsa_driver.py`'s engines);
  - S420 (a sandbox test reads its caller's git configuration);
  - S430 (the weekly Debug label);
  - S424 and S425 (the archive);
  - S427 (S385's F4);
  - S428 (S385's F11);
  - S455 (`DEV_MANUAL.md`'s counts);
  - S366 (2026-12-01_tools_methods-F12).

**Three outcomes:**

- **H1:** it lands, section 8. The stopping Elo is biased upward (DEC-063) and is not the effect.
- **H0:** nothing lands and nothing more is played (DEC-445 (6)). It is recorded as zero at this control beside its
  stopping figure, the diff kept (DEC-254), and 46 a game stands.
- **No verdict** (the cap or the ceiling): as H0, recorded as unresolved.

**Read beside the verdict, deciding nothing:**

- section 5's labels;
- the piece values, K's ratios and the scale by phase;
- `adocs/data/S124_adjudication.py` on the run's PGN against part A's baseline (DEC-371 (10)), since a smaller
  endgame score meets the harness's adjudication (DEC-379 (3)).
- **On H1 only: the Stockfish check of every adjudicated decisive game** (DEC-371 (10): "on H1, S083's Stockfish check
  of every adjudicated decisive game"), by the tool and never by judgement:
  `~/.venv/chess/bin/python -I <S083's v2 script> <the run's games.pgn>`.
  - The script is `coord/S083/verdict/adjud_check2.py` (`74460e86...`): `/usr/games/stockfish` at Threads 4 and
    Hash 64, each decisive adjudicated game's last position at depth 16 with a 60 s belt.
  - It writes into `adocs/data/S457_adjud_check.txt` in `adocs/data/S126_adjud_check.txt`'s form. S126's checked
    449 adjudicated decisive games of the 742 played, in 482 s of search (the sum of its per-game times, the longest
    21.1 s), and agreed on all 449.
  - At S126's rate, 0.65 s for each game played: about 0.7 h at 4100 games, 4.6 h at 25591, 7.6 h at 41900. A run
    with more draws checks fewer games.

### 8. On H1: the landing (DEC-445 (5), (7))

- **The tree:** the paste lands byte for byte as played; no `src/` commit comes between REF and it.
- **The adjudication check** of section 7, before the landing.
- **If a stop of DEC-371 (9) was read on the staged tree,** the owner rules before the landing (DEC-334's form). S126
  read H1 on 2026-12-05 and landed on 2026-12-11 after his route 4 (DEC-393 (1), DEC-406).
- **The gates:** the TESTS gate in both builds at the landing commit. `gate_extra.sh` and the Debug self-play are
  taken again only if a ruling changed the tree after the run.
- **The commit:** DEC-220's block and `Bench:`. Its documents:
  - `specs.md`'s proof figures and margin lines;
  - `MANUAL.md`'s `CorrHistMax` row and pawn rows;
  - `DEV_MANUAL.md`'s corpus and goldens text;
  - `adocs/data/README.md`;
  - `src/eval_tables.hpp`'s provenance comment;
  - `adocs/data/S385_provenance.py`'s `file_row` for `src/eval_tables.hpp`.
- **The next commit:** the ledger and the plan's figures (DEC-398).
- **The block boundary** (DEC-445 (7)): DEC-258 (3)'s point and S374's near point on one HEAD, with no commit or
  compile between, in `adocs/data/S126_boundary.sh drift` and `adocs/data/S374_near_drift.sh near`'s forms.

### 9. Kept until this step closes or the owner drops it

Sizes are `du -sb`.

**The density stage's outputs**, `s126/close/density/` (1100230092 bytes), are kept whole (DEC-444 (5)).

**The inputs beyond them:**

| path under `.tuning/` | bytes | sha256 | why |
|---|---|---|---|
| `s126/l2/corpus/fixed_qs.tsv` | 96865293 | `bc41d9ae...` | the fixed set |
| `s126/l2/corpus/side_qs_inside.tsv` | 94926877 | `0da9de47...` | the side sample |
| `s126/l2/fit/bin/` (`tuner`, `margin_census`, `test_tuner_gradient`) | 2300171 | `1b42bef6...`, `9c97a62b...`, `527495ef...` | build F |
| `s126/l2/fit/r2_m300/e20000/` (`fit.vector`, `fit.hpp`) | 24580 | `6bc17443...`, `858d3a65...` | HEAD's side of every census |
| `s126/l2/pre/`: `k/k.hpp`, `k/k.vector`, `audit/report.txt`, `ties/ties.txt`, `ksr2/ks_r2.txt` | 414257 | `c1d4e4ce...`, `04ac8b0f...`, `300f8d5b...`, `27eead62...`, `b204f152...` | the fit's start (movement, collinear), the pre-fit audit the audit and collinear forms print beside, the tie list the fit ran with |
| `s126/l2/fit/guard/guard/start.txt`, `candidate.txt`, `gain.txt` | 647134 | `c9be0e08...`, `f256d078...`, `39e6eea9...` | the reader's fixture test; the rest of `s126/l2/fit/guard/` is no input |
| `s083/curve/s0/cand_6226944_s1.tsv` | 493831292 | `2e0e3de9...` | the coverage goldens' corpus |
| `coord/S083/verdict/adjud_check2.py` | 1753 | `74460e86...` | the H1 adjudication check |
| the new sample's directory | about 109 MB, as S126's `s126/l2/sample/` (109287910) | written by `sample` | the guard |

- `books/noob_3moves.epd` (9839116 bytes, `2011193b...`), untracked, is outside `.tuning/`.
- `s122/prepared/` (8366467831 bytes) is not needed while DEC-444 (5) keeps the density file.

**How they are protected.**

- Nothing under `.tuning/` is removed without the owner's word. S439 clears "as far as the owner's word of DEC-409 (7)
  reaches and no further".
- `adocs/data/S358_hold.tsv` holds `s122` and `s083` by DEC-372 (4), and its `s126` row holds S126's run folder whole
  while S457 is open (DEC-445's consequences). S439's list takes none of these while S457 is open.
- If S457 is carried past the release, what becomes of them is the owner's to say.

## S126's rules, and how this step carries each

| S126's rule | here |
|---|---|
| DEC-371 (1) the guard: a failure stops for the coordinator | carried, section 3; fresh games and the population by DEC-445 (3), (4) |
| DEC-371 (1) the guard's games played before the fit | no object: the fit is made; the games are played after it and stay unread until this candidate's guard, as DEC-387 (5) kept its own (DEC-445 (3)) |
| DEC-371 (1) regeneration by HEAD, the recommended answer to a failed guard | moved by DEC-394 (4) to phase three: a failed guard stops for the coordinator, and this file expects the step to close unplayed |
| DEC-371 (1) S122's side sample read beside | carried, sections 3 and 5 |
| DEC-371 (4), DEC-376 (3) K fitted once at the start's constants and held; K re-read at the candidate as a record | the fit's K held as run (1.3083, T0's); the re-reads carried, section 2 |
| DEC-371 (5) convergence: patience before the cap, a cap stop re-run at 80000 | holds as run (best 4400, stopped 6400 of 20000); no fit here |
| DEC-371 (5), DEC-373 (4) the audit rule before the fit stops | carried on the density rows, section 2, before the first SPRT game |
| DEC-371 (5) a near-collinear pair moved apart at flat gain stops | carried, section 4 |
| DEC-371 (6) the margin's fixed point from 275, three rounds | **changed by DEC-445 (1)**: 300 read once at round 1; no round |
| DEC-371 (6), DEC-333 (6) the 1.0 % clamp stop | carried, section 2 |
| DEC-371 (7) a zeroed group stops; K, piece values, truncation reported | carried, section 2 |
| S126's step file, "The margin": a fresh `truncation_scan` and `tools/eval_spread` at the candidate | carried, section 2, as records |
| DEC-371 (9) goldens by script; the owner's stops in DEC-334's form; DEC-305; `POSITIONAL_ROOM` by DEC-059; `CorrHistMax` with `PAWN`; the stand-pat offsets; `gate_extra.sh` and the Debug self-play before the run | carried, section 6 |
| DEC-371 (9) inside DEC-299's guard the ceilings and budgets the script answers applied | carried, section 6 |
| DEC-371 (10) one `{0, 5}` SPRT, S101's abort rule, A/A if the harness moved, H1 byte for byte, no bisection, adjudication read, the Stockfish check on H1 | carried, sections 7 and 8 |
| DEC-371 (10) the 32+0.32 estimate on H0 or no verdict | **changed by DEC-445 (6)**: none |
| DEC-371 (10) on H1, "then S127" | moved by DEC-392 (1): S127 is carried out of phase one |
| DEC-371 (11) F24 closes with S126 | no object: S126's finding, closed with it |
| DEC-371 (13), DEC-376 (2) the tie list, every shipped tie under its own step's rule, on the training rows | carried on the density rows, section 2 |
| DEC-371 (14), DEC-376 (1) the linear five's R^2, recorded on the freeze | carried, section 2 |
| DEC-371 (15) DEC-364's wording | no object: a wording ruling for S126's free set, which this fit kept |
| DEC-376 (1) the curve's columns, named in the movement report and read by the coordinator before any paste | carried, section 2 |
| DEC-376 (4), (5) the seed check's reserved ranges; each set at its own K | carried, section 3 |
| DEC-376 (6) every reading from a clean build at the fit tuner's `src/` and `tools/` | carried, section 2: build S at `f75e546`, and every stage names its build; its "re-taken on the landed tree before the fit" has no object, the fit having run |
| DEC-379 (1) the guard's population fixed before it is read, in every set | carried as DEC-445 (4) |
| DEC-379 (3), DEC-387 (6) the scale by phase: K per phase at HEAD and at the candidate, the slope by phase | carried, section 2, a record; named in section 7 as the risk the run carries |
| DEC-379 (4) on H0 or no verdict the next candidate, the same fit with K held per phase; on H1 S127's lane on the new scale | the next candidate: replaced by DEC-445 (6), a new fit being phase three's (DEC-394 (4)); S127's lane: moved by DEC-392 (1) |
| DEC-379 (5) no pull toward the shipped vector; fresh games on a fixed population decide and report | the pull: no object, no fit is made; fresh games deciding and reporting: carried, sections 3 and 5 |
| DEC-380 (2) `feasible` before any paste | carried, section 2 |
| DEC-380 (4) selection among feasible candidates; HEAD's guard games unread until the chosen candidate's final guard | the selection: no object, one candidate; the guard games unread until its guard: carried, DEC-445 (3) |
| DEC-380 (6) the one SPRT on the chosen feasible candidate, its pre-registration saying which it is and why | carried, section 7 |
| DEC-373 (3) the fixed validation file not touched | carried: no stage here reads or writes it; section 3 reads its copy less H, `s126/l2/corpus/fixed_qs.tsv` (DEC-387 (3)), and writes only a further prepared copy of that |
| DEC-373 (2), (5); DEC-381 (5), (6); DEC-387 (1), (2) | held as run: the density rows are T0's filtered games, labelled by their game results alone, with mop-up frozen at its shipped weights |
| DEC-387 (3) the early stop on the fixed set less H; the untouched file's figure printed beside, deciding nothing | the stop: held as run, on `fixed_qs.tsv`; the figure beside: not printed by the density stage, and no stage here prints it; it decides nothing |
| DEC-373 (1); DEC-379 (2); DEC-380 (1), (3), (5), (7), (8); DEC-381 (1), (2); DEC-387 (4), (7) | no object: rulings on S352's count, S126's first candidate, its trials, the labels' defect and its order, spent before its SPRT |
| DEC-381 (3) what mop-up does not fix stays a finding; S129's probing stays where S345 leaves it | no object: no stage here touches those findings or S129 |
| DEC-381 (4) the fresh sets drop H's games at read time; selection on the side sample at each vector's own K per phase | carried, section 3; with one candidate nothing is selected, and the gain at own K per phase is read in section 2's scale reading |
| DEC-387 (5) the guard games fresh for the candidate | carried as DEC-445 (3) |
| DEC-387 (6) what the SPRT's pre-registration names | carried, section 7 |
| DEC-394 (2) no `src/` change from REF to close | carried as DEC-445 (5) |
| S126's block boundary on H1 (`plan.md`) | carried as DEC-445 (7) |
| DEC-371 (2), (3), (12) the freeze, the hold, the flag; (8) F06 and the ply cap | hold as run: the same freeze, `--hold-levels`, and the same 132716 games, so (8)'s preparation carries |

## The order of work, with times (on the owner's word)

| # | what | machine | time |
|---|---|---|---|
| 0 | the owner's word recorded; S126 closed | — | — |
| 1 | the script, the reader and its fixture test; the pre-registration committed; REF fixed | compile window | agent work |
| 2 | `rows`: the sha256 check | yes | about 1 min |
| 3 | build S at `f75e546` (no build time is recorded: 5 to 15 min, inferred); `margin` (30 s, inferred from S126's 12 s on 6.06 M rows); `training` on S (the audit about 3.3 min from S126's 82 s on 6.06 M rows, the ties and R^2 about 1.3 min from its 9 s and 24 s); `movement` and the coordinator's read of the curve's columns; `feasible`; `paste` (C and CT built, untimed and not in this row's time); `candidate` (three K runs, the exact check, the audit, truncation, spread); the fixed and side preps; `scale` (under 1 min: S126's took 16 s) | yes | about 21 to 39 min, inferred |
| 4 | `seeds`, then `sample`: 12000 games, detached | yes | 1 h 46 m (S126's second sample) |
| 5 | `guard` (rule H, the guard's prep, three K probes, six censuses, the read), then `collinear` | yes | about 15 to 20 min, inferred |
| 6 | `weights` | no | seconds |
| 7 | `stage`: the search parameters, the goldens, S422's five builds, the mutants | yes | 0.9 / 2.6 / 3.6 h: low = the timed items, 0.85 h (S170 grid 594 s, `S310_adagrad_step` 6 m 11 s, mutants 35 min); middle and high = S126's price for the re-derivation, 2 to 3 h, plus the mutants' 35 min; S422's builds untimed and not included |
| 8 | `gates`: the TESTS gate, `gate_extra.sh`, the Debug self-play | yes | 1.1 h (1073 + 2947 + 16 s) |
| 9 | the fast check over the staged diff; the SPRT at night | yes | 1.9 / 12.1 / 19.9 h; ceiling 40 h |
| 10 | H1: the adjudication check, an owner's ruling if a stop was read, the TESTS gate at the landing, the commit, the ledger, the two drift points | yes | 0.7 / 4.6 / 7.6 h of adjudication check; 0.3 h of gate; 1.7 / 1.8 / 1.9 h of drift points |
| 10' | H0 or no verdict: the record commit | no | minutes |

**Totals.**

- **Before any SPRT game:** rows 2 to 5 come to about 2.4 to 2.8 h, the guard's 12000 games among them. A margin,
  training, movement, `feasible` or candidate stop comes before the guard's games.
- **To the verdict,** machine-hours, low / middle / high:
  - the guard's games, row 4: 1.8;
  - the readings, rows 2, 3 and 5: 0.6 / 0.8 / 1.0 (about 37 to 60 minutes, inferred);
  - the staged tree, row 7: 0.9 / 2.6 / 3.6;
  - the gates, row 8: 1.1;
  - the SPRT, row 9: 1.9 / 12.1 / 19.9;
  - **total 6.3 / 18.4 / 27.4.**
- **On H1, 2.7 / 6.7 / 9.8 more:** the adjudication check, 0.7 / 4.6 / 7.6 h at the SPRT's three game counts; the
  TESTS gate at the landing, 0.3 h (1073 s); the two drift points, 1.7 / 1.8 / 1.9 h (S374's row in `plan.md`). The
  H1 path is **9.0 / 25.1 / 37.2**.
- **Not in the figures:**
  - S422's five builds, untimed in its file and in `adocs/data/S422.sh`;
  - the builds C and CT of the staged tree, untimed: at S's inferred 5 to 15 minutes each, 0.2 to 0.5 h more;
  - 0.5 h for the harness batch's A/A, if the batch lands before the SPRT (28 m 26 s, `.moltke.local.md`);
  - 0.8 h of `gate_extra.sh` and the Debug self-play again, if a ruling changes the tree after the run;
  - a red mate-safety property: DEC-305's form, for which S126's price table carried 0 / 0 / 20.3 h ("guard
    verdicts if a property goes red", from S083's three).
- **The `src/` freeze** spans all of it, from REF to the verdict and on H1 to the landing, plus any wait for an
  owner's ruling.

## What is not done

- **No fit of any kind** (DEC-445 (1)): no margin round, no fit from HEAD's constants, no K re-fit, no group refit, no
  bisection.
- **No new corpus and no new labels.** The regenerated corpus is phase three's (DEC-394 (4)).
- **No change to the 46 a game recipe** in any tool or text, on any outcome.
- **No `src/` commit** from REF to the verdict, and on H1 to the landing, but the paste's. No harness change during
  the SPRT.
- **No 32+0.32 reading** on any outcome (DEC-445 (6), (7)).
- **No reading of S126's 2027140000 guard games** for this candidate.
- **No network work.** No other engine's constant as a seed or an expectation. No chess judgement: the mate goldens
  are read by their scripts, and the adjudicated games by the oracle's script.
