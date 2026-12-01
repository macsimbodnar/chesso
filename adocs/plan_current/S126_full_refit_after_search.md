id:         S126
goal:       every constant in the evaluation is refitted once the search that consumes them has stopped moving
accepts:    a fit over the corpus S082 and S083 produce, with the held-out figure from the by-game splitter S066 fixed; the emitted table carries the provenance stamp S077 added; an SPRT of the whole refit against the incumbent, recorded whatever it comes back as -- S065 is the precedent and it moved 827 constants in one verdict; **early stopping is on the held-out split and not on training loss**, because the documented overfitting signature is loss still falling while strength falls; any parameter group the fit drives to zero is reported as a corpus finding rather than shipped silently as zero, which is the S100 lesson applied forward
touches:    tools/tuner.cpp, tools/tuner_trace.hpp, tests/test_tuner_gradient.cpp, src/evaluation.cpp weights, src/eval_tables.hpp; phase 1 (2026-12-01, no src/): tools/tuner_groups.hpp, tools/tuner_optimiser.hpp, tools/tuner.cpp, tools/feature_audit.cpp, tests/test_tuner_groups.cpp, tests/test_tuner_gradient.cpp, .tuning/verify_fit.py, DEV_MANUAL.md, adocs/data/S126_phase1_plants.{sh,patch,txt}, adocs/data/S126_audit_check.py, adocs/data/S126_audit_free.txt, adocs/data/S126_k_head.log, adocs/data/S126_verify_fit_check.txt, adocs/data/README.md, this file
excludes:   adding or changing any term, which is what every step above this did
decisions:  DEC-084, DEC-041, DEC-258, DEC-259
closes:     2026-09-10_adversarial-F24, 2026-12-01_plan_adversarial-F04
blocks:
paused_by:
author:     the coordinator; phase 0 (research pass) by an Opus 5.5 subagent, briefed by the coordinator, 2026-12-01; phase 1 (the levels' hold, its audit reading, its tests, the verifier) by an Opus 5.5 subagent, briefed by the coordinator, 2026-12-01
done:

## Amended 2026-10-08, DEC-258 and DEC-259

The fit runs on S262's trace tuner, with held-out loss read on S082's fixed
validation set. It starts only after S267's drift gate has passed or the
owner has ruled past it.

## Amended 2026-12-01, DEC-367 and DEC-349: next after the reading, on the law-correct corpus

The coordinator's pointer; S344 writes the amendment in full. The refit moves ahead of S102's screen, S266 and
S133 and starts after S267's reading (DEC-367). It reads a corpus S331's datagen wrote under the laws, S122's
regenerated one being the candidate, and not S082's or S083's, whose two-fold rule labelled about a fifth of root
rows a draw where the game was decisive (DEC-349 (5) and (6)); the six landed fits it repairs are S083, S135,
S121, S123, S125 and S101. It opens with a research pass that states the corpus, what is freed (S124's thirteen
cells and mop-up's six, at their identity since DEC-364 and DEC-365, and S102's columns if its phase 1 has
landed), the guards, and a price on S083's record: its paste needed three further verdicts, 20 h 17 m.

## Why a refit is a step and not a chore

"Eval parameters are only optimal relative to the search that uses them" is the
second sentence of `adocs/eval_tuning_strategy.md`, and this plan changes the
search more than it has ever been changed. Every weight fitted before S109
lands was fitted against a tree that no longer exists.

The surveyed record puts a full retune repeatedly at +5 to +15 years apart,
and that range is now traced: one engine's own ledger of seven retunes reads
2.8, 4.0, 5.8, 10.2, 12.8, 24.6 and 39.4, median 10.2, each over 32000 games
(section 1). A rating jump this file used to quote for a release whose only
change was a fitted evaluation carried no source through two searches and is
deleted (DEC-203). The local evidence is what this step's argument rests on
anyway: S028 measured **+188.74** here doing the same thing. This is the
cheapest large number on the plan and it costs no engine code.

## Amended 2026-09-11, DEC-170: the gradient's clamp treatment is decided before the refit (F24)

`2026-09-10_adversarial-F24`: `tools/tuner_model.hpp`'s gradient ignores the
model's clamp on the mobility-plus-king-safety sum, defended by a stale
sentence -- "the term's maximum over 149084 real positions was 143 against a
bound of 150", a mobility-only figure at the old margin -- while
`tools/eval_model.hpp` already says the opposite. Measured at the shipping
weights over 400000 rows: 0.33 % of rows are clamped, carrying 0.44 % of the
stage-two gradient magnitude, and `tests/test_tuner_gradient.cpp`'s fixtures
contain no clamped row, so the finite-difference check has zero coverage of
the region where the gradient is knowingly not the derivative. Before this
step's fit: decide and write whether the clamp's boundary is treated as flat
(the derivative of a clamped term is zero) or ignored as today, state the
share of rows it touches at the then-current weights, and give the
finite-difference test one fixture row that is clamped so the choice is under
test either way. S039 read H0 and kept the clamp (record `ca578de`, revert
`74d0adf`); S122, whose design waits on the owner's amendment before S121
starts (DEC-258), may have moved or removed it by then, which changes the
share and not the obligation.

## Technical details (SOTA research, 2026-09-13)

S186's enrichment pass, DEC-097 as amended by DEC-137. Every figure carries a
URL or the word **unverified** with what this pass searched. Citations into
code name a symbol and no line (DEC-135). Every engine record read below is a
commit message, a pull-request body, a changelog entry, a release note or a
forum post -- never a source file and never a table (DEC-016).

### 1. State of the art

**The "+5 to +15 for a full retune" range is now traced to a published ledger,
and the ledger says it is right.** CPW *Texel's Tuning Method*
(https://www.chessprogramming.org/Texel%27s_Tuning_Method, fetched 2026-09-13)
carries Peter Osterlund's own running total for his engine: "Since 2014-01-01
when the first evaluation change based on this algorithm was included in my
engine, the Elo improvements caused by evaluation weight tuning (measured using
32000 games at 1+0.08) have been: 24.6 + 4.0 + 5.8 + 2.8 + 12.8 + 39.4 + 10.2 =
99.6 Elo". Seven retunes of one engine, each measured over 32000 games at a
fixed control: **2.8, 4.0, 5.8, 10.2, 12.8, 24.6 and 39.4**. Five of the seven
sit at or below 12.8 and the median is 10.2, which is the "+5 to +15" claim
with a source and a spread instead of a bare range -- and with a tail on both
sides that a range hides.

**The rating-jump figure this file used to quote survived two searches
unsourced and is deleted (DEC-203).** It was written as a release whose only
change was a fitted evaluation, moving the engine by several hundred points on
a public list. Searched 2026-09-04 by the plan review: not located. Searched
this pass: a web search for such a release and for the two ratings it named,
which surfaced Zurichess's evaluation write-up -- and
Medium returns HTTP 403 to every fetch route tried, so the article could not be
read; the CPW *Zurichess* page describes its releases in
release-delta terms ("about 100 Elo stronger", "about 80 Elo stronger") and
attaches none of them to an evaluation-only change. Not located. Nothing in
this step rests on it: the argument is the local one -- S028's **+188.74**
measured in this engine -- plus the sourced ledger above.

**The one sentence this step is built on is unsourced where it is written, and
this pass did not find a source for it either.** `adocs/eval_tuning_strategy.md`
opens with "Eval parameters are only optimal relative to the search that uses
them" and cites nothing. CPW *Texel's Tuning Method* and *Automated Tuning*
(https://www.chessprogramming.org/Automated_Tuning, fetched 2026-09-13) both
state the tuning method without saying anything about re-tuning after a search
change. The claim is kept because it is the strategy document's own and
because the seven-retune ledger is consistent with it, and it is marked here as
**unverified as a published claim**.

**Early stopping on the held-out split has no published figure and one published
warning.** CPW *Automated Tuning* names regularisation only for Vladimir
Medvedev's logistic regression and is silent on overfitting, holdout splits and
dataset size; CPW *Texel's Tuning Method* is silent on all three too. So the
accepts' rule -- stop on the held-out split, not on training loss -- is this
project's own and rests on S066's splitter fix and on DEC-170's F24 work, not
on a citation. **One engine record does state a threshold** and it is recorded
in S083's section 1, not here: Stash's changelog, v32.0 (2021-12-02), "the eval
doesn't overfit for datasets > 500k positions"
(https://github.com/mhouppin/stash-bot/blob/master/CHANGELOG.md). One author,
one parameter count, one corpus; it is direction and not a rule this step
adopts (DEC-019).

### 2. Shape for chesso

A refit of every constant, on the corpus S082 and S083 produce, with the
held-out figure from the by-game splitter S066 fixed and the provenance stamp
S077 added. `tools/tuner.cpp` is full-batch Adam over the closed-form gradient
in `tools/tuner_model.hpp`; its `--epochs` option is documented in its own
help text as "maximum full-batch steps", which is the fact
`adocs/eval_tuning_strategy.md`'s mini-batch paragraph diverges from -- see
that document's dated note of 2026-09-13.

**Departures from the published method, stated:**

- CPW's formulation fits against the **quiescence score** of the position in
  the corpus; chesso fits a linear model of `evaluate()` over stored features
  (`tools/eval_model.hpp`), which is the same objective reached through a
  design matrix and is what makes an epoch cheap. The model-equals-engine test
  is what keeps the two the same function.
- CPW's method has no validation split and no early stopping; this step has
  both, deliberately.
- CPW's `K` is fitted once and then held. This step does the same and says so.

### 3. Implementation sketch

- Fit `K` first, then the parameters, then quantise to integers **last** and
  re-measure -- rounding a few hundred parameters can cost measurable Elo if
  any sit near a decision boundary, which is
  `adocs/eval_tuning_strategy.md` section 2.5's warning and is why the SPRT is
  over the quantised vector and not the float one.
- The clamp decision the F24 amendment above requires is made **before** the
  fit, written down, with the share of clamped rows stated at the
  then-current weights and one clamped fixture row in
  `tests/test_tuner_gradient.cpp`.
- Any group the fit drives to zero is reported as a corpus finding, not
  shipped silently as zero.

### 4. Constants and seeds

**Every constant in the engine is a seed here in the only sense that matters:
the fit starts from what ships and ends where the data puts it.** No external
value enters. Two knobs are chosen rather than fitted and both are declared:

- **The learning rate and the epoch budget** -- **(c) the defaults
  `tools/tuner.cpp` already documents**, stated as such, moved only if the
  run's loss curve requires it and the move recorded.
- **The early-stopping patience** -- **(b) derived from this project's own
  runs**: the number of report intervals over which the held-out figure has
  historically stopped improving in this engine's fits, read at this step's
  start from the recorded runs rather than chosen.

`adocs/eval_tuning_strategy.md` section 2.5's "Learning rate around 1.0 on
centipawn-scale parameters" is a statement in this project's own strategy
document, not an engine's constant, and `tools/tuner.cpp`'s help text already
gives 1.0 as the default; it is form (c) and is recorded as the incumbent.

### 5. Pitfalls

- **Training loss is not the criterion.** The documented overfitting signature
  is loss still falling while strength falls; the accepts makes early stopping
  read the held-out split for that reason.
- **The splitter must be by game.** Positions from one game are correlated by
  construction -- at the published density, about 140 per game -- so a
  position-wise split leaks and reports a held-out figure that is not one.
  S066 fixed it; this step must not undo it.
- **Quantisation is a second change.** Fit in floats, round last, re-measure.
- **One verdict over 823 constants attributes nothing on a failure.** S065 is
  the precedent for the form and the bisect discipline (DEC-082) is what a
  negative verdict is followed by.
- **The clamp's gradient is knowingly not the derivative** in the clamped
  region. F24 measured 0.33 % of rows carrying 0.44 % of the stage-two
  gradient magnitude; S039 read H0 and kept the clamp (record `ca578de`), and
  S122, whose design waits on the owner's amendment before S121 starts
  (DEC-258), may have moved or removed it by then, which changes the share and
  not the obligation.
- **A published total is not a target.** The 99.6 Elo above is seven retunes of
  a different engine over years; it says the direction pays and nothing about
  the size here (DEC-019).

### 6. Measurement

Held-out error, reported. One SPRT of the whole refit against the incumbent at
the S105 regime, bounds stated in advance with the nElo worst case and the
abort rule (DEC-143), verdict recorded whatever it is. S065 is the precedent:
827 constants in one verdict. The expected size from the located record is the
+2.8-to-+39.4 band of a single retune at another engine, and the local
precedent is S028's +188.74 from hand-written starting values -- which is a
different situation and is not a prediction.

### 7. Interactions

- **S082 and S083 (before)**: the corpus and its size.
- **S134 (before)**: the parameter count this fits, 823 rather than 827, with
  the two exact degeneracies removed. DEC-170's ruling against regularisation
  reopens here **only if this fit shows a second ridge**, and
  `tools/feature_audit.cpp`'s report over the remaining columns is what that
  is read against.
- **S039 (done, H0, record `ca578de`)**: kept the clamp the F24 amendment is
  about.
- **S122 (before)**: may move or remove that clamp; its design waits on the
  owner's amendment before S121 starts (DEC-258).
- **S133 (immediately before)**: the tables this fit has to cover.
- **S127 (block 4)**: SPSA over the search parameters, after this.

### 8. References

- - https://www.chessprogramming.org/Texel%27s_Tuning_Method -- the seven-retune
  ledger quoted above, 24.6 + 4.0 + 5.8 + 2.8 + 12.8 + 39.4 + 10.2 = 99.6 Elo,
  each measured over 32000 games at 1+0.08; the objective, the sigmoid and `K`
  fitted once; **no treatment of validation splits, early stopping,
  regularisation or overfitting**. Fetched 2026-09-13.
- - https://www.chessprogramming.org/Automated_Tuning -- regularisation named
  only for Medvedev's logistic regression; overfitting, holdout splits and
  dataset size absent; **no Elo figure**. Fetched 2026-09-13.
- - `adocs/eval_tuning_strategy.md` -- the opening sentence this step is built
  on (**unverified as a published claim**), section 2.5 on the optimiser and
  on quantising last, and the dated note of 2026-09-13 recording where the
  document and `tools/tuner.cpp` diverge. Local, not literature.
- - `adocs/plan_done/S028_*` -- +188.74 measured in this engine. Local
  evidence, and the one the step's argument rests on.

## Noted 2026-11-02, S122's research pass and DEC-344: a corpus from head's own games

S122 fits on a new corpus, 150000 games played by `ba1cad6` on S082's command with `--quiet-limit 30000`
(the recipe's 1000 applied offline), under `.tuning/s122/corpus/`. Its reason is S122's: on a 12000-game
sample of head's games the king-danger gap read about half of S083's, and S083's best attacker curve was
not shown to transfer. S122 also reads one fit of its family on S083 against the new held-out set, which
prices the corpus change. Which corpus this step refits on stays this step's decision.

## 2026-12-01: the research pass

Read at `81db9a3`, bench 4707943 (the `Bench:` of `1ffc96e`; `96b70fc`, `5048611` and `c41996f` since are each `No
functional change`), in the worktree `../chesso-s126`, while S267's gauntlet held the machine under
`.tuning/coord/NO_COMPILE`: nothing built, run, fitted or played. Read: the step files of S028, S065, S076, S083, S122,
S124, S135, S136, S262, S289, S292, S293, S331 and S102; the decisions the brief named and those they cite; `tools/tuner.cpp`,
`tools/tuner_groups.hpp`, `tools/tuner_layout.hpp`, `tools/tuner_trace.hpp`, `tools/datagen.cpp`, `tools/datagen_rules.hpp`,
the weight arrays in `src/evaluation.cpp`; the corpus's own records under `.tuning/s122/` (gitignored, read in place). One
count was taken, `awk` over `.tuning/s122/corpus/games.tsv` (2.9 MB, a line a game); no corpus row was read. Every CPU
reading the ruling needs is listed at the end with its command. No position was judged (DEC-023). The proposal is
`.tuning/coord/S126/decision_draft.md`.

### 1. The precedents

| step | corpus | free | K | held-out, start -> best | verdict | what broke on the way |
|---|---|---|---|---|---|---|
| S028, 2026-08-11 | 1490839 rows, 20000 games, split by row | 773, all | 1.1141 | 0.113852 -> 0.108043, epoch 11200 | **+188.74 +/- 32.21**, 438 games at 10+0.2 | the paste did not compile (`PAWN` to `QUEEN` defined twice), so the ordering values split off as `MVV_*`, the band hazard; nine anchors; one wrong test |
| S065 | `selfplay_v2.tsv`, 11003693 rows, 119998 games, split by game | 827, then 817 with tempo and placement frozen (DEC-057) | 0.7624 | 0.122560 -> 0.117359, epoch 4800, 2082 s | **+21.10 +/- 10.47**, 3396 games | three guards: tempo's truncation bound, the four pinned FENs, `POSITIONAL_ROOM` (the queen 439 off); the paste reverted, DEC-059's re-anchor ruled, refit |
| S076 | the same, deduplicated by key, 1.8903 % dropped | 817 | 0.7801 (0.7595 undeduplicated, same constants) | 0.119608 -> 0.119458, best 1600, stop 3600 | **+26.68 +/- 16.40**, 1044 games, 46 m 48 s | re-anchoring, two guards |
| S083, 2026-10-22 to 10-25 | S082's pool, its training side at 46 qs rows a game, 6226944 rows, 137978 games; a fixed set of 12000 games | 823 less tempo and placement | 0.7237 | 0.072864 -> 0.071838, best 2400 | **+116.07 +/- 23.26**, nElo +153.75, 568 games, 16 m 18 s; every decisive game adjudicated, Stockfish at depth 16 agreeing 396 of 396 | 42 of 50 tests at the first paste: `EXACT_FLOOR` 163 -> 157, a mate in two the parent finds hidden (DEC-305), the multicut row, the queen's residual 273 (re-anchored, DEC-307 (1)), `CorrHistMax` pinned to `PAWN` 94 -> 84, the clamp push, the gauge walk; three guard verdicts, S289 (H0, 4 h 3 m, reverted, DEC-309), S292 (11 h 7 m), S293 (5 h 7 m); five owner's rulings (DEC-313); a mutation pass of 7 h 50 m |

Sources: each step's `done:` stamp and its sections "What actually happened" (S028), "The fit, as run" and "The paste,
and the three guards that stopped it" (S065), "The refit, and the one number in it that is not about weights" (S076),
"smoke and curve 0", "the landing", "the re-landing on S292's and S293's guards", "the owner's rulings" and "the SPRT's
H1" (S083); `2026-12-01_plan_adversarial-F10` for the 20 h 17 m.

What the record says, as it bears on this step:

1. **Every full refit moved the anchors and fired at least one guard, and every guard was answered by a ruling, never a
   relaxation.** The plan's cost table prices part D at "S126, S127's verification: 2" verdicts and carries none of it
   (F10).
2. **S083's expensive part was the search, not the fit.** Its curve, every fit in it, took 54 minutes; the 20 h 17 m went
   to three search guards, because the paste moved scores that reverse futility and the null move compare against margins
   written in the old scale (`S083_sprt.sh`'s "the scale"; DEC-305, DEC-311). Pawn 94 -> 84, knight 327 -> 371, bishop 308
   -> 352, rook 487 -> 519 (`adocs/data/S083_apply.txt`). A refit that moves the scale moves the meaning of every
   centipawn margin in `src/search_params.hpp`; S127 refits those after this step (DEC-367).
3. **K is fitted per corpus at the shipped constants and then held**, in every refit (`tools/tuner.cpp` `fit_k`, a
   ternary search at fixed constants, run when `--k` is 0, the default). The corpus moves it: S076's 1.9 % of rows moved it
   2.7 %.
4. **Early stopping already reads held-out loss.** The tuner keeps the best checkpoint by held-out error against the game
   result and stops after `--patience` reports with no new best (`tools/tuner.cpp` `main`). S065: 87.3 % of the gain inside
   100 epochs, 96.7 % inside 1000.
5. **The verdicts were short**: 438, 3396, 1044 and 568 games, none near a bound's worst case. The sizes are records,
   S028's from hand-written values, never a forecast (DEC-019).
6. **What each got wrong, by the later record.** S083's labels carry DEC-349's two-fold draws, so the six fits since
   stand on them (DEC-349 (4)). S065's and S076's corpora predate S207, when the search read a two-fold as a draw too
   (inferred from DEC-349's "since S207"). S065's first paste and S083's were red before their verdicts and needed rulings.

`adocs/eval_tuning_strategy.md`: section 2.6, "10M positions is a working minimum for a few hundred parameters"; 2.9,
"re-tuning after search changes typically yields +5 to +25"; 2.5, quantise last and re-measure, with the full-batch
departure of 2026-09-13; 10, "SPRT is the success criterion".

### 2. The corpus

**Law-correct corpora on this machine** (DEC-349 (5), (6)) are those S331's `datagen` wrote: S331's own 2400 games, a
measurement; **S122's regenerated corpus**, `.tuning/s122/corpus/`; and S122's side sample, `.tuning/s122/sample/`. S082's
pool, S083's corpus and S122's void corpus are not, and S082's views "are read by no new fit".

**S122's corpus, from its own records** (gitignored, read in place):

- The command, `generate.log`'s `command` line: `datagen --out pool.tsv --leaf root,qs,pv --games 150000 --nodes 100000
  --threads 12 --seed 2026500349 --quiet-limit 30000 --games-out games.tsv`; workers seeded 2026500349 to 2026500360,
  meeting no recorded run (its `seeds` lines).
- Engine `7fe9f89`, bench 5482277; datagen sha256 `730f827a...`, S331's binary built at `402e80c`; 2026-11-04 00:33:02 to
  20:30:29, **19 h 57 m, 7516 games an hour**; `exit 0`, `S122-CORPUS-DONE`. Its `repetition:` line: 81702 games
  recurred and 34164 of them ended other than drawn, games the old rule would have drawn.
- Results, counted here over `games.tsv`: 63093 won by White, 36901 lost, 50006 drawn, **33.34 %** drawn, against S331's
  32.83 % +/- 0.96 under the laws (`adocs/data/S331_reading.txt`, line 32).
- Prepared (`.tuning/s122/prepared/prepared.txt`, `split.txt`, `sample.txt`): split seed 20261102, 12000 games held out,
  game list sha256 `50966110...`; filter |column 3| < 1000; `corpus.tsv` **6307294 rows from 137991 games**, 46 qs rows a
  game (45.71), sha256 `04c596de...`; the fixed set's qs view **1384182 rows**, sha256 `faef5cd4...`, its root and pv views
  beside it; every qs row of the training games, `pool.tsv.qs.train`, **15857005 rows**. Adopted 2026-11-06 by S333's
  `adopt` (`verify.txt`).
- K: **1.2302** at `7fe9f89`'s constants (`k.txt`); **1.2171** at S122's candidate (`adocs/data/S122_kcheck.txt`, line 4),
  which is HEAD's evaluation, S124 at identity and S102 at zero moving no score. S083's corpus read 0.7237 at its start:
  the labels under the laws ask for a K about 1.7 times as large at a near-same scale (inferred from the two figures and
  DEC-349's draw rates).
- Disk: the pool 4.1 GB, `prepared/` 8.4 GB (`ls`); 13 GB free on `/` on 2026-12-01 (`df`).

**Is it enough?** 6307294 rows for 1141 free parameters (section 3), 5528 a parameter, against S083's 6226944 for 823,
7566. S083's curve at 823 read its last doubling, 3.1 to 6.2 M rows, at +0.000067 against m 0.000082, a stop, and every qs
row of the same games, 11.7 M, 0.000055 better, inside m. At 1141 the curve is unread. **The density reading costs no
datagen**: the same 138000 training games at every qs row, `pool.tsv.qs.train`. Proposed in S083's (4) form: read beside
the candidate, deciding nothing, and a finding for the coordinator if it beats 46 a game by more than S083's m. More games
are not proposed: S083's curve is the only measurement and it read flat.

**Is the engine that played it close enough?** `7fe9f89` is HEAD less one play change, S122's landing (`1ffc96e`: the
king-safety family and `LazyEvalMargin` from 184 to 275; Elo +19.44 +/- 9.07 at an early stop). `git log 7fe9f89..81db9a3
-- src/` holds four commits, three of them `No functional change`. The precedent is that the corpus is played by the engine
that ships: DEC-294 ("so the corpus is generated by the engine that ships") and DEC-304 (9) (one search change behind, the
corpus is regenerated). DEC-344 (1) refused an older corpus guarded by a sample because that guard was expected to fail: the
king-danger gap read about half on head's games. Here nothing measured says the lag matters, and nothing says it does not.
**Proposed: measure it.** 12000 games of HEAD's `datagen`, fresh worker seeds, the corpus's settings with `--leaf qs`,
about 1 h 40 m (inferred: the side sample's 1 h 34 m, 7652 games an hour, and S122's -4.80 % nps). The refit's held-out
gain over HEAD on those games, at their own K, jackknifed by game (DEC-345 (5)'s side reading), must be positive past 1.645
errors and agree with the fixed set's gain within 2.58 errors of the difference; otherwise the fit stops for the
coordinator and regeneration is the recommended answer. The sample's seeds meet no corpus's, so on that path it is the new
corpus's side sample too.

**What regeneration costs.** 150000 games at 7516 an hour is 20.0 h, measured on `7fe9f89`; at HEAD about 21 h (inferred:
-4.80 % nps, game length unchanged); the preparation about 6 min (`verify.txt` 20:32, `prepared.txt` 20:36); the side sample
about 1 h 40 m. Disk: about 12.5 GB against 13 GB free and S122's own 14 GB floor for `all` (its "Machine time and disk");
`.tuning/s082/` holds 9.2 GB of the pool DEC-349 (6) retires, the owner's archive's to take first (DEC-235).

**`2026-12-01_adversarial-F06`, a mate on the hundredth halfmove labelled a draw** (`tools/datagen_rules.hpp`
`terminal_result` reads the clock first). S352 counts the games before this fit. If the count is 0, nothing. Otherwise
**relabel those games' rows to the mate's result in the preparation**: unlike DEC-349's case the game ended on the same
position under both orders, so its result under the laws exists, and every row is the game's; the count, the ids and the
new digests recorded. Dropping the games is the fallback if no label is to be edited.

**Two more label rules, not the laws' either.** (a) **397 games, 0.26 %, ended at `datagen`'s 400-ply cap, scored 0.5**
(`tools/datagen.cpp` `max_plies`, "A game that ran out of plies without a verdict is scored a draw"; counted here: last ply
less first ply 400, all 397 drawn). At 46 rows a game, about 0.26 % of `corpus.tsv` (inferred from the sampling). (b) A
game in which one side holds 2000 cp for 6 plies is adjudicated by the search (`resign_score`, `resign_plies`, the
defaults); `games.tsv` does not say which games ended so and the share is not counted. Proposed: (a) leaves with F06's games
in one preparation change if S352 counts any, and stays recorded otherwise; (b) stays, recorded as unmeasured.

### 3. What is freed and what is frozen

The 34 groups partition 1214 columns (`tools/tuner_layout.hpp` `PARAM_COUNT`; the sizes in `DEV_MANUAL.md`, "What the
tuner fits"). Proposed:

| group or term | columns | proposed | why |
|---|---|---|---|
| material, psqt, mobility, king_safety, passed_pawns, pawn_structure | 5, 768, 132, 18, 10, 6 | free | shipped; fitted on the old labels, S083 and the families since |
| piece_placement but `.bad_bishop` | 10 | free | S135's five shipped weights |
| passed_advance, passed_kings, candidate_passers | 24, 24, 10 | free | S123 |
| isolated_backward, isolated_files, phalanx, supported, weak_unopposed | 2, 14, 12, 10, 2 | free | S125's shipped parts |
| the seven threat groups | 48 | free | S101 |
| ks_checks, ks_weak, ks_storm, `ks_curve.core`, `.checks`, `.weak` | 8, 2, 14, 12, 8, 2 | free | S122's `1245` (DEC-353) |
| **free** | **1141** | | |
| `piece_placement.bad_bishop` | 4 | frozen at 0 | S135's screen dropped it |
| tempo | 2 | frozen at 0 | S136's H0 in play |
| doubled_files, backward_ranks | 14, 6 | frozen at 0 | S125's screen dropped them |
| ks_defenders, `ks_curve.defenders` | 2, 2 | frozen at 0 | S122's P3 dropped; the curve's defender input ships at 0 too (`src/evaluation.cpp` `ks_curve_mg`, `ks_curve_eg`), and freeing either turns `ks_defenders_live` on |
| endgame_scale | 13 | **frozen at F = 128** | below |
| mopup | 6 | frozen at 0 | DEC-365; DEC-350 (4) fits it by SPSA on conversion, never by this loss |
| outposts, space | 18, 6 | **frozen at 0** | below |
| **frozen** | **73** | | |

The tuner's form: `--only all --freeze
mopup,endgame_scale,outposts,space,tempo,piece_placement.bad_bishop,doubled_files,backward_ranks,ks_defenders,ks_curve.defenders`.

- **The frozen set is what does not ship.** `adocs/specs.md`'s `absent, evaluation` row: "1214 fitted and 1143 shipped";
  the 73 are its 71 and the curve's two defender cells, which ship at 0 in an expression that does not read them. So the
  refit moves the value of every live constant and the liveness of none, which is the `excludes:` line.
- **The mobility levels: the tuner refuses this free set today.** `tools/tuner_groups.hpp` `mobility_levels_held`: a free
  set holding a piece's mobility row and its table half both walks one of S121's eight levels, null except on rows the
  clamp binds, and "a fit that frees both (S126's joint refit) must first give the levels a hold of their own";
  `tools/tuner.cpp` refuses before loading, and `DEV_MANUAL.md` ("What the tuner fits") names the hold as this step's. A
  gauge hold (`hold_gauges`) would move the level back along its direction and so move the clamped rows, which is why none
  exists. **Proposed: hold each level by projection**, the step's component along the level's direction removed after every
  step, so the row's cells less the table's squares stay at the shipped sum: the fit never walks the level, and no row moves
  by a correction the step did not make. Phase 1 builds it, with `feature_audit` counting a projected level as held, a test
  that a fit freeing both sides keeps the eight sums within 1e-9 of the start, red on a plant without the call, and the
  gradient case untouched (the projection comes after the step). The alternative, one cell a row and half pinned (16
  parameters), is a mask change and exact, but needs a rule for the cell; a question below.
- **The other null directions are held already.** `feature_audit` on this corpus at the landed tree
  (`adocs/data/S124_phase2_preconditions.txt`, section 1): rank 1142 of 1190, nullity 48, the 32 dead pawn columns, S134's
  7 (five material and table gauges and the two king sums, which `hold_gauges` holds once their columns are free), S121's 8
  levels and the mop-up corner pair, frozen here. S102's landing read the rank up by exactly its 24 (S102's step file). So
  the free set's nullity is 47, rank 1094 of 1141, every null direction dead or held once the levels are (inferred from the
  two readings; the audit over this free set is a reading owed below).
- **The piece values and the ordering bands.** The tuner fits `piece_value` (`tools/tuner_layout.hpp` `starting_params`).
  The ordering bands read `piece_values_abs`, built from the fixed `MVV_*` defines since S028 split them off
  (`src/evaluation.cpp`); SEE's `see_value` and quiescence's futility prices (S112's table in `src/search.cpp`) are fixed
  tables of their own. **No tuner column reaches the band hazard.** What follows `PAWN`: `CorrHistMax`'s declared range
  (`tests/test_search_params.cpp`, "the correction's ranges are the ones their purpose declares"), moved with it as DEC-307
  (2) did, and the sentences that state a pawn in `src/search_params.hpp`'s comments and `MANUAL.md`. `POSITIONAL_ROOM` 150
  (`tests/test_evaluation.cpp`, "removing a piece moves the score") fired on S065's queen and S083's; its answer is
  DEC-059's re-anchor (`.tuning/reanchor.py`), never a wider room.
- **Tempo** stays 0: S136 read it in play, H0, nElo -0.90 +/- 4.70 over 21014 games; the truncation guard keeps its
  tempo-zero form (DEC-322).
- **S124's thirteen cells: proposed frozen at F, which departs from DEC-364's body** ("the thirteen cells stay free
  parameters for S126, whose own verdict reads them"; its title reads "the cells stay at F for the refit"). The family fitted
  on this corpus, F1, F2 and mop-up, read **-13.23 +/- 8.24** (nElo -19.03 +/- 11.84); mop-up alone -0.27 +/- 2.95; F1
  alone -2.69 +/- 4.48; F2 alone was never played, and the family less its parts points below zero (inferred; early stops
  bias every figure, DEC-063); F3 was refused by the tablebase guard. The screen's F1 and F2 fit on this corpus moved nine of
  its ten cells off F (`adocs/data/S124_screen_f1_f2_fit.hpp`; S124's "What S126 inherits"), so freed they move again
  (inferred), and then: the refit's one verdict carries a family that lost 13 Elo on these labels, so an H0 attributes
  nothing (F05, DEC-364); `test_audit_design`'s first case and `feature_audit`'s identity report go red or `not computed`
  at cells off F, S124's open finding (b), unbuilt; the en passant key's precondition (`tests/test_en_passant_key.cpp`,
  `evaluate() < -200`) read -96 at F2's cells; a scaled reported endgame score delays its own losing resignations under the
  harness's two-sided rule, 13.6 plies against 2.4 (`adocs/data/S124_adjudication.txt`). Frozen, the factor is exactly 1 on
  every row and its chain rule the unscaled gradient (`tools/tuner_trace.hpp`, "S124's factor and its chain rule", r = 1):
  the refit is the shipped evaluation's shape refitted. The cost: the cells' worth in a joint fit stays unmeasured, a lead,
  and what the labels ask of those endings is carried by the material and the endgame tables, as before S124.
- **Mop-up stays at zero** (DEC-365): its held-out loss read -0.0000681 worse (S124, "DEC-352's re-read"), and DEC-350 (4)
  never fits it by this loss.
- **S102's 24 columns: proposed frozen at zero.** Freed, the refit becomes S102's measurement without DEC-259 (a)'s screen
  and DEC-351's nine parts in order, pays the terms' +6.74 % instructions (DEC-351) inside a verdict about constants, and an
  H0 attributes nothing. Frozen, S102's screen runs after S126 and S127 against the refit's constants (DEC-366 (b) or (c);
  S102's "The plan changed under this rebase"), and a smaller refit follows if it lands (DEC-367's consequences). DEC-367
  names the columns among the candidates: a question below.
- **The other dropped columns** (S135's bad bishop, S125's 20, S122's defenders) were dropped by screens, two of the three
  on S083's labels. Freed, each re-enters without its screen and turns its code on. Frozen; a re-screen against the refit's
  constants is a lead.
- **The linear five beside the curve stay free and stay.** Retiring them changes a term, this file's `excludes:`; DEC-353
  calls it a lead. With the curve's inputs free beside them they are the set's nearest thing to a ridge (S122's P7 read
  +0.000008 in the screen and -0.0000287 +/- 0.0000107 on the side sample): `feature_audit`'s collinearity report reads it
  before the fit, and DEC-170's ruling reopens only on what it reads.
- **The clamp, the margin and F24.** F24's three obligations are met in the tree: S262 differentiates the clamp exactly,
  so flat where it binds (its `done:` stamp); `tests/test_tuner_gradient.cpp` "the clamp's derivative is exact where it
  binds" holds clamped fixture rows at `CLAMP_PUSH` +50; the share at the current weights is 9619 of 6307294 rows, 0.153 %,
  at 275 (`adocs/data/S124_phase2_preconditions.txt`, section 1). The refit re-reads the share at its own weights and the
  margin by DEC-344 (4) (section 4). Proposed: F24 closes with this step on those citations.

### 4. The fit's method

- **K: fitted once at HEAD's constants on the training rows, and held** (`--k 0`, the default; this file's 2026-09-13
  section 2, "CPW's `K` is fitted once and then held"); expected to reproduce 1.2171. **No K rounds** (DEC-352's fixed
  point). With every constant free, the evaluation's scale and K trade along a near-null direction, exactly null for the
  linear terms, `sigma(K s)`, and broken only by the curve's square and the clamp at a fixed margin; K at its optimum for
  the start makes that direction stationary there, so the fit changes the shape and keeps the scale every centipawn margin
  of the search and the harness's 400 and 10 cp were set in (inferred, from the linear part's homogeneity). Rounds let the
  scale drift on the weak signals that break the ridge. **K is re-read at the candidate** (S122's and S124's `kcheck`
  form): K at the start over K at the candidate is the scale reading, beside the five piece values, deciding nothing.
- **No regularisation** (DEC-170). It reopens only if `feature_audit` over the free set reports a dependency or a
  collinearity beyond section 3's, or the fit moves a near-collinear pair apart while its gain is flat; either stops for
  the coordinator before any paste.
- **Optimiser and budget**: full-batch Adam at lr 1.0, the default (`tools/tuner.cpp` `usage`); the curve's divisor 2048
  puts lr 1 inside S262's band (DEC-344 (2)). `--epochs 20000 --report 100 --patience 20` (DEC-345 (1)), `--lambda 0`,
  `--threads 12`, `--holdout` the fixed set's qs view, margin 275. **Converged** means stopped by patience before the cap.
  A stop on the cap is run again at 80000 from the same start and read there (DEC-345 (2)'s form; a run is deterministic at
  a thread count, so the 20000 run is its prefix, S065); a stop on the cap at 80000 stops for the coordinator. `--seed` is
  unused under `--holdout`.
- **Time**: 0.30 s an epoch on these rows (S102's research pass, "Machine hours", from S122's margin fit), so 13 to 25 min
  at a patience stop like S083's and S122's (best 2400 and 3300, stops 4400 and 5300), 1 h 40 m at 20000 and 6 h 40 m at
  80000 (inferred). The density reading at 15.9 M rows about 2.5 times that (inferred, by rows).
- **The margin**, DEC-344 (4)'s fixed point from 275: `tools/margin_census` at the fit's weights; 275 passes if at most
  0.5 % of rows bind and the graded set's bound rows hold at most 10 % of its gradient mass at the clamped score; otherwise
  the smallest multiple of 25 above 275 that passes, refit from the same start, at most three rounds, then the coordinator.
  DEC-333 (6)'s 1.0 % stop reads at the candidate's margin. Proposed: the refit never lowers the margin; a lower one is a
  search change, S127's. A fresh `truncation_scan` and `tools/eval_spread` at the candidate.
- **Quantisation**: the tuner emits rounded integers; the census of the engine's exact score on the fixed set (S122's
  `kcheck` form) is the re-measure at the rounded vector, and its gain is the one reported.
- **Reported before and after**, each figure with its file: K at the start and at the candidate; held-out loss on the
  fixed set, start, best and rounded; the gain on S122's side sample (12000 games of `7fe9f89`, untouched by early
  stopping) and on HEAD's sample, each jackknifed by game; train loss; the epochs of the best and of the stop; **per group**
  the L2 and largest move, the columns moved by 1 or more, and any group every column of which rounds to 0 at the candidate
  while one did not at HEAD; the five piece values; the margin and its bound share; the truncation bound, 3 x 23/24 + 1 =
  3.875 while the curve is live and tempo 0 (S122's phase 2), and `truncation_scan`'s worst; `feature_audit` at the
  candidate. **A group driven to zero stops for the coordinator** as a corpus finding before any paste (the accepts,
  S100's lesson): ship the zero, stated, or freeze the group at HEAD and refit.

### 5. Guards and stops

**The owner's stops, carried** (DEC-344 (9), DEC-361's consequences), each in DEC-334's form, the SPRT playing the staged
tree and the owner ruling only on H1: `EXACT_FLOOR` under 157 (HEAD 166 shipping, 156 weakened, S122's phase 2);
`MATE_IN_THREE_FLOOR` under 11 (12 and 11, not separating since DEC-313 (2)); a mate-carry ceiling up by more than 2 (2, 13,
4, 1, 3, 3); a recurrence on `test_tuner_gradient`'s 1e-6 under DEC-361's per-column step. **A mate-safety property red
that is not a golden**, S083's ply-2 case, takes DEC-305's form instead: no SPRT until the node and the rule are found by
tool and a rule defect is fixed as its own measured change (S289, S292, S293: 20 h 17 m). Inside DEC-299's guard the
ceilings and S170 budgets the script answers are applied.

**Every golden a refit moves, each by its script** (DEC-142; S122's phase 2 and S124's phase 2b tables, `DEV_MANUAL.md`
"Goldens: named, scripted, re-derived"):

| golden | script |
|---|---|
| six piece anchors, `QUIET_ROOK_EVAL` and `_CHEAP`, the lazy bound 303, `black_static` 247, the quiet evasion -521, the repetition -573 | `adocs/data/S192_anchors.py` on the emitted header |
| `truncation_positions`, and the bound case's `worst > 2.8` | `build/tools/truncation_scan --min 2.8` on the corpus, `adocs/data/S083_truncation_pick.py` |
| `cell_truncation_positions` | `truncation_scan --min 2.875` on the forced build (`adocs/data/S124_phase1_plants.sh`) |
| the coverage blocks of S121, S123, S125, S101, S124 and S102 | each step's `adocs/data/S1nn_coverage_rows.cpp` |
| DEC-316's pair; DEC-356's factor rows | `adocs/data/S101_gradient_rows.cpp`; `adocs/data/S124_factor_gradient_rows.cpp` |
| the gradient case's worst, against 1e-6 | `test_tuner_gradient` |
| `CLAMP_PUSH`, the fixture's clearance; the gauge walk; `ADAGRAD_HOLD_STEP` | `adocs/data/S083_tuner_preconditions.cpp clamp` and `walk`; `adocs/data/S310_adagrad_step.cpp` |
| `EXACT_FLOOR`; `MATE_IN_THREE_FLOOR` | `S156_mined_floor_sweep.py` through `S136_overlay_run.py`; `S154_floor_margin_sweep.py floor` and `red` |
| `short_line_ceiling`; the S170 budgets | `adocs/data/S203_case_sweep.sh --ceilings`; `S170_pick_budgets.sh` |
| `capture_mates`' depths and labels; the extra ply's row | `S230_mine_r01_row.py depths`, shipped and the six S091 mutants |
| `mate_probcut_hides`; the aborted-line cell | `S277_mine_mate_row.py`, guard mode; `S294_fallback_cell.py` |
| the killer fence's depth 9 | `adocs/data/S122_killer_slots.cpp` |
| the node budget, 65024 and 3251 | `S192_node_budget.py` |
| `first_mate_depth`, `mate_in`; `DRIVE_DEPTH`; the ply-2 clause 6 | `S188_repair_goldens.py first-mate`, `s207`; `S083s_rfp_ply2.py` |
| `LATE_CAPTURE_*` | `S261_mine_late_capture.py sweep`, `pick` |
| `ALPHA` -2108 | `S121_alpha_window.cpp` |
| `golden_defaults`: `LazyEvalMargin` if it moves, `CorrHistMax`'s top with `PAWN` | `src/search_params.hpp`; DEC-307 (2) |
| bench; the readings (`test_mate_pv`'s lines, the defender sweep) | `chesso bench`; `test_mate_pv -s`, `S165_nmp_defender_sweep.py` |

Not moved by a refit: the census floors (`tests/test_invariants.cpp`, perft counts), the book's entries, the option count,
`depth_1_floor_ms`.

**Reds a refit can raise that are not goldens, with their answers written before the paste:** `POSITIONAL_ROOM`, DEC-059's
re-anchor (S065, S083); `CorrHistMax`'s range, DEC-307 (2); the two stand-pat cases planting table bounds of 600 and 500
around `QUIET_ROOK_EVAL` 585 (`tests/test_search.cpp`, "quiescence stands pat on the stored score where the bound allows
it" and "a substituted stand pat is stored as the bound it is"), red if the anchor leaves (500, 600): S124's option (a),
offsets from the named anchor, proposed for phase 1 by ruling, since the property does not depend on the anchor's value;
`test_en_passant_key`'s `evaluate() < -200` and `test_datagen_repetition`'s seed, preconditions read off the shipped
constants, each with S124's option (a); the first-mate position, whose S124 red was mop-up's, a golden re-read by its
script.

**Owed in phase 1, found here:** `.tuning/verify_fit.py` holds `TOTAL = 1190` and no `outpost_*` or `space_*` row while
`PARAM_COUNT` is 1214 since `c41996f`, so a paste is checked on 1190 alone, the class S083 and S124 each found. In scope,
trivial.

**Re-derivation time**: about 2 to 3 h of machine (S083's estimate, "Commands in order", step 7; its chains 435 to 444 s);
`tools/gate_extra.sh` about 30 min (S122's stages, 420, 83, 896 and 402 s) and the Debug self-play about 10 min, owed since
a moved margin binds DEC-141's second tier (S122) and proposed anyway, the whole tree's play moving; a mutation pass only
over the mutants a re-mined row kills (S261's 10 in 1288 s), the whole pass (S083's 7 h 50 m) only if a ruling edits a
test the mutants read. About a day of the agent's work (inferred from S122's and S124's phase 2).

### 6. The measurement

- **One `{0, 5}` nElo SPRT** of the staged refit against HEAD (DEC-259 (b)), 8+0.08, Hash 16, `books/noob_3moves.epd`,
  concurrency 12, in `adocs/data/S122_sprt.sh`'s working-tree form. DEC-143: **41861 games** with the truth at the
  midpoint, 19.84 h at 2110 an hour; 25591 on a bound, 12.13 h; cap 20950 rounds, 41900 games, 19.86 h; watcher ceiling
  40 h. Farther from the interval it is shorter: about 71074 / (e - 2.5) games for a true e nElo well above 5 (Wald's mean
  with the far barrier dropped, `adocs/testing_strategy.md` section 1.1's constant; inferred), so about 9500 at 10 nElo
  (4.5 h), 4100 at 20 (1.9 h), 480 at 150 (S083 took 568). This file's own forecast, the ledger's median 10.2 Elo, about
  13.5 nElo at the 1.32 to 1.39 nElo an Elo this book reads (S083, S122), resolves in about 6500 games, 3.1 h (inferred).
- **Abort rule**: S101's (a forfeit rate past 1.0 % on either side, a crash or a disconnect, mains power lost, another
  load, a banner not the pinned one, 40 h with neither bound), DEC-363's ten-minute bins read before the verdict, DEC-362's
  resume on the owner's stop. An A/A of 1000 games first if the harness moved since 2026-11-12's (DEC-143). The open DEC-171
  findings at the run's HEAD named by id, F06 among them unless S352 has landed.
- **The outcomes, written before a game.** **H1** lands the paste byte for byte as played, the goldens and the rulings,
  `specs.md`'s evaluation row on this corpus, `DEV_MANUAL.md`'s corpus sentence, `MANUAL.md`'s pawn rows, the record with
  DEC-220's block; then S127. **H0** and **no verdict**: nothing lands; the refit is recorded as zero at this control, its
  stopping figure beside it, the candidate's diff kept (DEC-254). **No bisection is pre-registered**: a refit is not the
  sum of parts, a group refit with the rest frozen being another fit; and S124's bisection spent 17 h 8 m on parts that
  read zero (DEC-364, F05). A second attempt, on a regenerated corpus or another K, is a new pre-registration and never this
  run's continuation (DEC-063).
- **The 32+0.32 estimate.** DEC-368 owes it to search features and keeps evaluation families at the harness, the block
  read once in S267. Proposed: **on H0 or no verdict only**, the fixed 1000-pair estimate at 32+0.32, Hash 64, about 3 h 45 m
  (`.moltke.local.md`, 534 games an hour), before the step closes as zero, an interval clear of zero on the positive side
  opening an SPRT there in S283's form. The refit is the plan's cheapest large number, it moves every margin's meaning, and
  without a bisection nothing else attributes its H0. On H1, none: DEC-366 (b) and (c) put the gauntlet after S127.
- **Adjudication.** `fastchess.sh` resigns when both engines report 400 cp for 3 moves and draws when both report 10 cp or
  less for 8 moves from move 40 (its `adjudication` line). Results are made by resignations: 53.5 % of S124's games, all 396
  of S083's decisive ones. A refit that moves the candidate's scale moves when its own resignations and draws fire, either
  way. K held keeps the scale to first order (section 4), and the reading is pre-registered, deciding nothing: K's ratio and
  the piece values before the run; after it, `adocs/data/S124_adjudication.py` on the run's PGN, against part A's as the
  near-null baseline (the candidate last to -400 cp in 4200 of 6412, by 2.2 plies, `adocs/data/S124_adjudication.txt`); on
  H1, S083's Stockfish check of every adjudicated decisive game's last position at depth 16 with its 60 s belt
  (`.tuning/coord/S083/verdict/adjud_check2.py`). The harness is not changed for this verdict: that would be a harness
  change, and owe an A/A.

### 7. The price

Machine hours, from the record where measured and inferred elsewhere:

| phase | best | middle | worst | from |
|---|---|---|---|---|
| phase 1's gate, the audit, K | 0.3 | 0.5 | 0.5 | S122's gates; `feature_audit` 1 m 02 s |
| HEAD's 12000-game sample, the corpus kept | 1.7 | 1.7 | 1.7 | the side sample's 1 h 34 m, -4.80 % nps |
| the fit, its readings, the margin's rounds | 1.0 | 3.5 | 31 | 0.30 s an epoch; the worst at 80000 in four fits and the density reading at its cap |
| the goldens, `gate_extra`, the Debug self-play, the cost | 2.5 | 3 | 11 | S083's estimate; S122's stages; a whole mutation pass |
| guard verdicts if a property goes red | 0 | 0 | 20.3 | S083's three |
| the A/A if the harness moved | 0 | 0.5 | 0.5 | 28 min |
| the SPRT | 1.9 | 12.1 | 19.9 | DEC-143 |
| 32+0.32 on H0 | 0 | 0 | 3.75 | DEC-368's form |
| **total, the corpus kept** | **7.4** | **21** | **89** | |
| regeneration in its place | +21 | +21 | +21 | 7516 games an hour, -4.80 % |
| **total, the corpus regenerated** | **28** | **42** | **110** | |

In days, at the **3 verdict-hours a day** the ledger shows (F09) and at **18**: the corpus kept, 2.5, 7 and 30 days, or
0.4, 1.2 and 4.9; regenerated, 9.3, 14 and 37, or 1.6, 2.3 and 6.1. S083's own for scale: about 30 h of machine from its
curve to its H1 with the mutation pass (54 min, three chains of about 7 min, 4 h 3 m, 11 h 7 m, 5 h 7 m, 16 m, 7 h 50 m;
summed here), 3.3 calendar days by `git log` (2026-10-22 10:55 to 2026-10-25 19:02). The middle column is one path, not an
expectation.

### 8. The order of work

0. **Now, no machine** (DEC-260): the coordinator's ruling on the questions below; S344's amendment of the accepts (a
   draft below); phase 1 written in a worktree: the levels' hold and its tests, `verify_fit.py` at 1214,
   `adocs/data/S126_refit.sh` and `.py` (the freeze list, the fit, the margin's fixed point, section 4's readings, the
   group movement, the pre-registration in its header), the HEAD sample's stage (S122's `sample` stage with a frozen HEAD
   `datagen` and fresh seeds through `S122_corpus.sh seeds`' check), `adocs/data/S126_sprt.sh`, and the stand-pat offsets if
   ruled. S352 beside it, as filler.
1. **After S267's last run, minutes**: both builds and both fast suites on phase 1; `feature_audit` over the free set,
   under a rule written before it runs (rank 1094 of 1141, nullity 47: the 32 dead pawn columns, the 7 gauges and the 8
   levels, each dead or held, no further dependency, the collinearity list read against S124's); K reproduced at 1.2171;
   S352's count.
2. **The corpus**: HEAD's sample, about 1 h 40 m, or the regeneration, about 21 h, after the disk is freed.
3. **The fit**: minutes to hours; it stops for the coordinator on a zeroed group, a ridge, the cap at 80000, three margin
   rounds or the side reading.
4. **The paste and the goldens** in a worktree, by an agent; the owner's stops read first.
5. **The SPRT**, then the record, or on H0 the 32+0.32 estimate.

No commit lands while S267 runs (DEC-369 (7)), nor while a fit freezes its tools at HEAD (S124's form).

### Questions, DEC-265's form, carried as proposals by the draft

1. **The corpus; the coordinator's.** *Why:* DEC-367 names S122's corpus the candidate, while DEC-294 and DEC-304 (9) want
   the engine that ships, and it is one family behind; no measurement says whether that matters. *(a) Keep it, guarded by
   12000 of HEAD's games:* about 1 h 40 m; the guard measures the lag on the loss, not in play; on its failure (b) follows and
   reuses the sample. *(b) Regenerate with HEAD, and S352's fix if it has landed:* about 21 h more, 9.2 GB moved to the
   archive first; the precedent kept and F06's class gone; at 3 hours a day, a week. *(c) Keep it unguarded:* 0 h; the
   precedent left with nothing measured. **Recommended (a):** it measures the one thing the precedent argues, at a twelfth
   of (b)'s price, and costs (b) nothing if it fails. DEC-344's "strength and correctness over machine time" argues for (b);
   (a) answers it by a measurement.
2. **S124's cells; the coordinator's, since it departs from DEC-364's body.** *Why:* DEC-364's body frees them for this
   verdict and its title keeps them at F. *(a) Frozen at F:* the shipped shape refitted, no S124 red, an H0 the refit's own;
   the cells' joint worth unmeasured. *(b) Free, boxed, behind S124's tablebase guard:* the verdict reads them with
   everything else; a family that lost 13 Elo on these labels rides inside it; `test_audit_design` and `feature_audit` need
   S124's finding (b) built first, a step of its own; the en passant precondition and the adjudication interaction return.
   **Recommended (a).**
3. **S102's 24; the coordinator's (DEC-367).** *(a) Frozen at zero:* S102's screen after S126 and S127, against the refit;
   a smaller refit if it lands. *(b) Free:* one verdict for both, no screen, +6.74 % instructions inside it, no attribution
   on H0. **Recommended (a)**, DEC-259 (a)'s rule.
4. **The other dropped columns and tempo.** **Recommended frozen at zero**, a re-screen against the refit a lead.
   *Alternative:* freed, each a dropped term back without its screen, its code live.
5. **K; the coordinator's.** **Recommended: once at HEAD's constants, held, re-read at the candidate as the scale reading.**
   *Alternatives:* DEC-352's rounds (the scale walks on weak signals, and every margin's meaning with it); a K from
   elsewhere (S083's 0.7237 belongs to the old labels).
6. **The levels' hold; the coordinator's.** *(a) Projection at the shipped level:* no choice of cell, `hold_gauges`'
   pattern, about thirty lines and a test (inferred). *(b) One cell a row and half pinned* by a rule written before it runs:
   a mask change, exact, an arbitrary cell. **Recommended (a).**
7. **On H0: the 32+0.32 estimate and no bisection; the coordinator's, extending DEC-368.** *(a) The estimate, no
   bisection:* 3 h 45 m. *(b) Neither:* DEC-368's letter; one control closes the plan's largest number. *(c) A bisection by
   group:* up to 19.9 h a part, for parts that are other fits. **Recommended (a).**
8. **The stand-pat cases' planted bounds; the coordinator's.** *(a) Offsets from `QUIET_ROOK_EVAL`, +15 and -85*, written
   in phase 1 before any paste, the property unchanged. *(b) Left as they are:* red if the anchor leaves (500, 600), then a
   ruling with the machine waiting. **Recommended (a)**, S124's own recommendation.

### CPU readings owed, for the coordinator with the machine free

1. **The free set's identity and collinearity**, about 1 to 5 min (S124's identity reading took 1 m 02 s without the
   collinearity report). The eight levels read free, by design, until the hold exists. Answers DEC-170's ridge question at
   the start, and whether any dependency beyond section 3's is there:
   `build/tools/feature_audit --data .tuning/s122/prepared/corpus.tsv --free
   material,psqt,mobility,king_safety,passed_pawns,pawn_structure,piece_placement.bishop_pair,piece_placement.rook_open,piece_placement.rook_half_open,piece_placement.trapped,passed_advance,passed_kings,candidate_passers,isolated_backward,isolated_files,phalanx,supported,weak_unopposed,threat_pawn,threat_piece,threat_minor,hanging_piece,hanging_pawn,threat_king,threat_push,ks_checks,ks_weak,ks_storm,ks_curve.core,ks_curve.checks,ks_curve.weak
   --no-columns > .tuning/coord/S126/audit_free.txt 2>&1`
2. **K and the start losses at HEAD**, about 2 min; `--only material` passes the levels' check and 0 epochs move nothing:
   `build/tools/tuner --data .tuning/s122/prepared/corpus.tsv --holdout .tuning/s122/prepared/pool.tsv.qs.validation --only
   material --epochs 0 --threads 12 --out .tuning/coord/S126/k_head.hpp --vector .tuning/coord/S126/k_head.vector 2>
   .tuning/coord/S126/k_head.log` -- expected `fitted K = 1.2171`.
3. **S352's count**, by its own accepts (3).

Nothing else is needed before the ruling; after phase 1, the fit is the next reading.

### Unmeasured or inferred, flagged

No fit, no count over a corpus row, no build. Inferred: every time not taken from a record (the HEAD sample, regeneration
at HEAD, the all-rows epoch, the patience stops, the agent's day); the scale argument for holding K; that freed cells move
off F again; the free set's rank once the levels are held; the SPRT's length away from its bounds; the 400-ply games'
share of rows. Unknown: whether one family's lag moves the refit (the guard measures it); the free set's convergence;
whether a mate-safety property goes red (S083's did); `datagen`'s share of games adjudicated at 2000 cp. Not measured
anywhere: any refit's worth on these labels.

### Proposed accepts, for S344's amendment (a draft; the header above is not edited)

A fit of every shipped constant, 1141 columns, the 73 that do not ship frozen at their values (section 3), on a corpus
S331's `datagen` wrote -- S122's regenerated corpus or one regenerated by HEAD -- with K fitted once at HEAD's constants and
held, early stopping on that corpus's fixed held-out set, the mobility levels held and the clamp's margin re-derived by
DEC-344 (4); the held-out gain read at the rounded vector, on the fixed set and on side samples of independent games, by
game; every group's movement reported, a group driven to zero a corpus finding that stops for the coordinator; the emitted
header carrying S077's stamp; every golden by its script, the owner's stops in DEC-334's form and a mate-safety property in
DEC-305's; one `{0, 5}` SPRT of the staged refit against HEAD, recorded whatever it reads, no bisection, and on H0 or no
verdict the 32+0.32 estimate before the step closes.

## Phase 1, 2026-12-01: the levels' hold, its audit reading, its tests, the verifier

DEC-371, recorded 2026-12-01 by the coordinator on the owner's delegation: (1) to (11) the research draft's, (12) to
(15) its rulings on this phase's findings, below. Written in `../chesso-s126` at `81db9a3` while S267's match held the
machine, nothing built or run then; the six C++ files formatted with clang-format-22 (each clean at HEAD, so only the new
lines moved); two python self-checks. Built, tested and read in phase B the same afternoon, "Phase B, measured" below. No
`src/` file is touched.

### What was written

- `tools/tuner_groups.hpp`: `level_t` and `levels()`, the eight; `held_levels(mask, ties, start)`, the levels a run can
  hold; `mobility_levels_held(mask, error, held = {})`, S121's refusal less the held ones, its message naming the option;
  `kept_t`, `level_hold_t`, `level_hold(levels, gauges)`, M's inverse built once a run; `hold_levels(hold, start, params)`.
- `tools/tuner_optimiser.hpp`: `fit_step()`, the tuner's whole step -- `fold_ties`, `descend()`, `copy_ties`,
  `hold_levels`, `box_scales`, the order the loop always took -- so a test runs the tuner's own step. `descend()` is
  unchanged.
- `tools/tuner.cpp`: `--hold-levels`; the loop calls `fit_step()`; `levels held by projection: n of 8: ...` after the
  gauges' line; `// levels     n of 8 mobility levels held by projection` in the header. Without the option every
  command line fits as before, one stderr line and one header comment more: the hold of no level writes nothing, and
  every other call is the one it was, in its order.
- `tools/feature_audit.cpp`: a level the tuner's projection holds is counted held as a gauge is, on its own line; the span
  line names them (only when there is one, so other reports read as before); a last line over the free set alone.
- `tests/test_tuner_groups.cpp` "the levels are held by projection only where all of one is free";
  `tests/test_tuner_gradient.cpp` "the fit holds the eight mobility levels still under --hold-levels".
- `adocs/data/S126_phase1_plants.{sh,patch}`: five plants, the table below. `tools/mutation_check.py` refuses a mutant
  outside `src/` (`validate()`), so the plants take S102's form instead.
- `adocs/data/S126_audit_check.py`: the audit rule, executable, written before the reading.
- `.tuning/verify_fit.py`: 1190 to 1214, the four outpost and space rows. **It is tracked** (`git ls-files` lists it;
  `.gitignore` keeps `!.tuning/*.py`), so it is edited here and staged; the copy and diff the brief asked for are in
  `.tuning/coord/S126/verify_fit.py.{new,diff}`, the same bytes.
- `DEV_MANUAL.md`: the option, the hold, the two tests and the plants under "What the tuner fits"; the audit's new lines
  under "Audit what a corpus contains". `MANUAL.md`: checked, nothing changes; it describes the UCI surface, which phase 1
  does not touch.

### The switch: a flag, `--hold-levels`

The gauges are held automatically because they are exactly null. The levels are null only where the clamp does not bind
and, for the endgame four, where S124's factor is F, so holding one takes the bound rows' say away: a modelling choice,
which the command and the emitted header should name. A fit still cannot run with a level free on both sides and unheld:
without the option the free set is refused before anything is loaded, as since S121, and the message names the option;
with it, a level the hold cannot serve is refused too. Either way loud. The refit's command gains `--hold-levels`.
DEC-371 (12) rules it so.

### The mathematics

**The eight directions.** For a piece type t, knight to queen (table index t, row width W = 9, 14, 15, 28) and a half h:
d = +1 on each of the W cells of `mobility_h[t]`, -1 on each of the 64 squares of `psqt_h[t]`, 0 elsewhere; |d|^2 = W + 64
(73, 78, 79, 92). The supports are disjoint, so the eight are orthogonal.

**Why null.** Every piece of type t adds one cell of its row and stands on one square, both signed by colour in the same
half, so d . x = 0 for the design row x of any position with the stage-two clamp left out. Mobility sits on the clamped
site and the table does not, so where the clamp binds, the cell's +c is cut and the square's -c is not. And S124's factor
adds (f_c / F - 1) E1 w_eg, E1 the material and the positional endgame sum (`tools/tuner_trace.hpp`): the endgame squares
are in E1 and the mobility row is not, so off F an endgame level moves the rows whose E1 picks that factor. **Found here,
not in the draft:** an endgame level is held only while every factor is frozen at F (`held_levels()`), which DEC-371 (2)
does; the test's own fixture freezes them for that reason.

**What is held.** s(p) = d . p, the row's cells less the table half's squares, kept at s(start).

**Removing the step's component keeps the sum.** A step from p to p' = p + D; its component along d is (d . D / |d|^2) d.
Removing it gives d . (p' - (d . D / |d|^2) d) = d . p + d . D - d . D = d . p. From p = start, by induction, s stays at
s(start). Since s(p) = s(start) before the step, d . (p' - start) = d . D, so putting the weights back onto the sum
measured from the start, p'' = p' - (d . (p' - start) / |d|^2) d, is the same move in exact arithmetic.

**Weights back onto the sums, from the start; gradient and Adam's moments untouched.** Three candidates:
- *The gradient projected.* Adam's step is m / sqrt(v) coordinate by coordinate, so a projected gradient's step still has
  a component along d -- S275's finding for the gauges. The test would read the held sums moving, as on plant 1 but
  smaller.
- *The step projected, relative to the vector before it.* Exact in exact arithmetic, but each step's rounding stays in the
  sum and the next measures from it: a walk of about one hold's rounding a step, ~1e-11 on a 92-column sum at |p| up to
  ~1000, so ~3e-9 at 80000 epochs if random and worse if biased, past the 1e-9 bound.
- *The weights put back onto the sums measured from the start* (chosen, `hold_levels()`, the form `hold_gauges()` has):
  each step's sum is off the start's by one hold's rounding however many steps ran. The bound 1e-9 against that estimate
  is about a hundredfold; phase B measures it on the fixture.
The moments are left as they are: they keep the bound rows' gradient along d (0.153 % of rows at 275), whose step the
hold removes, and Adam's per-coordinate scaling spreads a second-order share of it into other directions. If the gradient
also needed its level component removed, the 1e-9 case could not show it -- it reads sums, which the weight hold keeps
whatever the moments do; it would show as a held-out loss differing between this fit and one whose gradient's level
component is taken off before the step, on the corpus, where the bound rows are. Not built and not proposed: a reading if
the fit's curve gives cause.

**Joint with the gauges.** With material and psqt free, the gauge g of the same piece (+1 on `piece_value[t]`, -1 on all
128 squares of its two tables) is held on G(p), its squares' sum. s(g) = +64 and G(d) = -64: neither hold keeps the
other's sum, and applying one after the other leaves the first broken. So the sums kept are the levels' and those four
gauges', the moves are along d and g, and the amounts a solve M a = r, r the sums' drift from the start and M[i][j] the
i-th sum of the j-th move: p <- p - N M^-1 C (p - start). Per piece, kept {s_mg, s_eg, G}, moves {d_mg, d_eg, g}:

    M = [[W + 64, 0, 64], [0, W + 64, 64], [-64, -64, -128]],   det M = -128 W (W + 64), never zero

M is built and inverted once a run (Gauss-Jordan with partial pivoting, at most 12 x 12, block diagonal by piece). Every
move is along a null direction, so no row the clamp does not bind sees the hold and every gauge stays held; the net move
from the start is orthogonal to every d, so "the step's component along each level removed" holds of the whole step. With
material frozen no piece gauge is held, M is diagonal and the hold is each level's orthogonal projection, which the
structural test checks as such: every column moved by s / (W + 64).

**Ties.** S121 ships queen 26 and 27 tied to 25 in both halves. A tie of scale 1 keeps the level a direction of the tied
parameterisation; the hold moves every cell of a row by one amount, so tied and anchor stay bit-equal, and it runs after
`copy_ties` so a sum counts its tied cells at their anchor's value. Any other scale is refused on a held row, as
`box_scales` refuses one on `endgame_scale`.

### The audit rule, written before the reading (DEC-371 (5))

`adocs/data/S126_audit_check.py REPORT` holds it clause by clause: trace 0 differ; the 32 dead pawn squares the only zero
columns; 16 dependencies by construction (S134 7, S121 8, S124 1), none further; **the whole design rank exactly 1166 of
1214, nullity 48** (S124's local 1142 and S102's 24, read 1166 on S083's corpus; inferred here for S122's); the eight levels
each `held by the tuner's projection`; the span 48 of 48 with the eight projected; **the free set 1141 columns, rank
modulo 2^61-1 1094, nullity 47 = 32 dead + 7 gauges + 8 levels, all spanned**; design and linearisation checks under 1e-6;
no free column's collinearity at R^2 0.99 or more (the frozen outposts, space and bad bishop printed, deciding nothing).
Anything else stops for the coordinator before the fit. The free set's rank is read on the Gram matrix restricted to its
columns, a lower bound on the rational rank; the held vectors, exact and independent, bound the nullity from below; equal,
the reading is exact.

### The plants (`adocs/data/S126_phase1_plants.sh`, never in a delivered tree)

| plant | what | gradient case | groups case |
|---|---|---|---|
| 0 | none | green | green |
| 1 | `fit_step()` without its `hold_levels()` call (the brief's) | red | green, it never calls `fit_step()` |
| 2 | a level moved along its cells alone | red, `apart` | red, the null check |
| 3 | the gauges out of the joint hold | red, a gauge's sum | red, 8 sums kept and not 12 (first written "a gauge's sum"; the REQUIRE before it stops the case) |
| 4 | a tie of any scale follows its anchor | green, no tie | red, 7 held |
| 5 | an endgame level held with the factors free or off F | green, factors frozen | red, 8 and 8 held |

### Phase B, in order (`cd /home/max/ws/chesso-s126`; nothing timed is phase 1's)

0. `export CLANG_FORMAT_MAJOR=22`; `git -c protocol.file.allow=always submodule update --init tests/doctest` (empty here).
1. `cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_COMPILER_LAUNCHER=ccache` and
   `cmake -S . -B build-tune -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_COMPILER_LAUNCHER=ccache -DCHESSO_TUNE=ON`.
2. `adocs/data/S126_phase1_plants.sh` -> 12 rows as the table, `S126-PLANTS-DONE`; `cp .tuning/s126/plants/tally.txt
   adocs/data/S126_phase1_plants.txt`. About 5 to 15 min, most of it the scratch build.
3. The gate: `cmake --build build -j8 && ctest --test-dir build -L fast --output-on-failure && cmake --build build-tune -j8
   && ctest --test-dir build-tune -L fast --output-on-failure && ./clang-format.sh --check`. About 20 to 40 min cold.
4. `printf 'bench\nquit\n' | build/src/chesso | grep -E '^[0-9]+ nodes [0-9]+ nps$' | tail -1` -> `4707943 nodes ...`.
5. The audit, 2 to 5 min at 12 threads (S124's identity reading took 1 m 02 s; the collinearity and the free set's rank
   add to it): `build/tools/feature_audit --data /home/max/ws/chesso/.tuning/s122/prepared/corpus.tsv --free
   material,psqt,mobility,king_safety,passed_pawns,pawn_structure,piece_placement.bishop_pair,piece_placement.rook_open,piece_placement.rook_half_open,piece_placement.trapped,passed_advance,passed_kings,candidate_passers,isolated_backward,isolated_files,phalanx,supported,weak_unopposed,threat_pawn,threat_piece,threat_minor,hanging_piece,hanging_pawn,threat_king,threat_push,ks_checks,ks_weak,ks_storm,ks_curve.core,ks_curve.checks,ks_curve.weak
   --no-columns > adocs/data/S126_audit_free.txt 2>&1`, then `python3 adocs/data/S126_audit_check.py
   adocs/data/S126_audit_free.txt` -> `audit-check: pass`.
6. K at HEAD's constants, the refit's own mask, 1 to 2 min, about 3 GB: first the refusal, the same command without
   `--hold-levels`, exit 1 before any load with the message naming the option; then `build/tools/tuner --data
   /home/max/ws/chesso/.tuning/s122/prepared/corpus.tsv --holdout
   /home/max/ws/chesso/.tuning/s122/prepared/pool.tsv.qs.validation --only all --freeze
   mopup,endgame_scale,outposts,space,tempo,piece_placement.bad_bishop,doubled_files,backward_ranks,ks_defenders,ks_curve.defenders
   --hold-levels --epochs 0 --threads 12 --out /home/max/ws/chesso/.tuning/coord/S126/k_head.hpp --vector
   /home/max/ws/chesso/.tuning/coord/S126/k_head.vector`, both runs' stderr into `adocs/data/S126_k_head.log`. Expected:
   `1141 free`, `gauges held: 7 of 7`, `levels held by projection: 8 of 8`, `fitted K = 1.2171` (`adocs/data/S122_kcheck.txt`
   at the same evaluation; S124 at identity and S102 at zero move no score), the start losses, the zero-epoch WARNING S122's
   `k.log` also has; the header's `// levels     8 of 8`.
7. `python3 .tuning/verify_fit.py /home/max/ws/chesso/.tuning/coord/S126/k_head.hpp --root /home/max/ws/chesso-s126` ->
   `1214 parameters compared, 1214 identical`, exit 0; a copy with `outpost_mg`'s first cell 1 -> `MISMATCH outpost_mg`,
   exit 1; the installed 1190 script on that copy -> exit 0, the gap closed. Into `adocs/data/S126_verify_fit_check.txt`.
   Read here already on the engine's own sources as the emitted file: 1214 of 1214, exit 0; the plant exit 1 against the
   old script's exit 0.

### Phase B, measured (2026-12-01, the afternoon, after S267's last match)

In `../chesso-s126`, phase 1 staged on `81db9a3`; other agents' builds beside it, the one-minute load 0.5 to 5.9. Nothing
timed is read here; the wall times are for the plan.

1. **Both builds** compile clean under GCC, `-Wall -Wextra -Werror` (58 s and 43 s at `-j8`). Clang, stage 6 of
   `tools/gate_extra.sh`, was not run.
2. **The plants**, `adocs/data/S126_phase1_plants.sh`: **12 rows as its table, `S126-PLANTS-DONE`**
   (`adocs/data/S126_phase1_plants.txt`). Plant 1, the call removed, turns the level case red on its first clause, 8 of
   180 assertions, the held sums; plant 2 on `apart`; plant 3 on a gauge's sum; groups' plant 2 on the null check (32
   failed), 3 on the kept count, 4 on the 0.5 tie, 5 on the factor rule. **One deviation from the table's notes**: groups'
   plant 3 was annotated "a gauge's sum" and reads red on the REQUIRE before it, 8 sums kept and not 12; the red the
   script judges is the table's, the note is corrected in the script's header and the table above.
3. **The gate**, AGENTS.md's TESTS command with `CLANG_FORMAT_MAJOR=22`: 62 of 62 in `build`, 62 of 62 in `build-tune`,
   `./clang-format.sh --check` clean. The tune build's three plant entries read 5.3 s, 13.9 s and 22.3 s, no time-out.
4. **Bench**: `4707943 nodes` in both builds, as at `81db9a3`; no `src/` file is touched.
5. **The level case's readings** (`-s`): the smallest plain walk 0.0253 a column, over the 0.01 floor by 2.5; the
   largest held sum 4.83e-13, against 1e-9; the hold's move from the plain run's last vector parts the 92 of 136 fixture
   rows clear of the clamp at both ends by at most 3.41e-13; every level read by one of them. The 0.0253 is a
   precondition and not a golden; a refit moving the constants re-reads it with the case.
6. **The audit**, `build/tools/feature_audit` over `.tuning/s122/prepared/corpus.tsv` with the 31 names of DEC-371 (2),
   `--no-columns`, 97 s: trace 0 differ, the clamp binding on 9619; **the whole design rank exactly 1166 of 1214, nullity
   48**, no dependency beyond the 16 by construction; the eight levels each `held by the tuner's projection`; the span 48
   of 48; **the free set 1141 columns, rank modulo 2^61-1 1094, nullity 47, spanned by the 32 dead columns, the 7 gauges
   and the 8 levels**; design check 9.09e-13; collinearity on 203462 rows, the highest free column the fifth passer
   bucket's 0.696, space's count 0.961 frozen. `S126_audit_check.py`: **`audit-check: pass`**
   (`adocs/data/S126_audit_free.txt`). The 1166 the rule inferred from S102's reading on S083's corpus reads the same
   on S122's.
7. **The refusal and K** (`adocs/data/S126_k_head.log`): without `--hold-levels` the refit's mask is refused before any
   load, exit 1, on the knight middlegame level; with it, `1141 free`, `gauges held: 7 of 7`, `levels held by projection:
   8 of 8`, **`fitted K = 1.2171`**, S122's kcheck to the four places printed; start train 0.083756, validation 0.084794;
   the zero-epoch WARNING S122's `k.log` also has; the header's `// levels     8 of 8`. 38 s. The run took no `--tie`,
   which changes nothing in K: it is fitted at the shipped constants before any tie is copied.
8. **`verify_fit.py` at 1214** on that header (`adocs/data/S126_verify_fit_check.txt`): 1214 of 1214 identical, exit 0;
   `outpost_mg`'s first cell planted at 1, `MISMATCH outpost_mg`, exit 1; HEAD's 1190 script on the same copy, 1190
   identical, exit 0, the gap the four rows close.

Left unread: the clang build; the hold on a real fit, which is the next phase's.

### What the draft or the brief had that the code says otherwise, and the rulings

1. `.tuning/verify_fit.py` is tracked, not untracked (its own docstring says so since S121); edited here and staged.
2. `feature_audit`'s rank was over the whole design, never the free set; the free set's line is new here.
3. The draft's (5) and section 3 said `feature_audit`'s collinearity report reads the linear five beside the curve. It does
   not: it regresses placement, passer, outpost and space columns on table columns, nothing on the curve's inputs.
   **DEC-371 (14):** phase 2 adds the reading before the fit, the R-squared of each of the five on the curve's inputs over
   the training rows, and 0.99 or more stops for the coordinator.
4. Neither the draft nor (3) said an endgame level is null only at F; (2)'s freeze makes it hold, and the hold refuses
   otherwise. **DEC-371 (12).**
5. The draft's fit command named no `--tie`, while S121's queen 26 and 27 ship tied to 25 ("S126 inherits the list") and
   every screen since fitted with a tie list for cells under 1000 games (DEC-326 (5), DEC-084). **DEC-371 (13):** the refit
   inherits S121's list and adds a tie only where S121's rule, applied by script to this corpus before the fit, names one;
   the list recorded before the fit. The hold serves those ties, all of scale 1.
6. The draft said a gauge-style hold "would move the clamped rows" and the projection would not. Both move along d; the
   projection moves the bound rows by exactly the component it removes, the least any hold of the level can, where a
   gauge-style hold of the table's sum would move them by the sum's whole drift. DEC-371's Rejected line keeps the
   draft's wording; the choice is the same either way.
7. DEC-364's body and title disagreed on S124's cells. **DEC-371 (15):** frozen at F = 128, as (2) has it and as this
   phase's tests and audit rule assume.

### Tooling the later phases need that phase 1 does not carry

The tie list of DEC-371 (13): S121's shipped ties plus any S121's rule names on this corpus, by script, recorded before
the fit; the linear five's R-squared on the curve's inputs, DEC-371 (14); `adocs/data/S126_refit.sh` and `.py`, the HEAD
sample's stage and `S126_sprt.sh` (the research pass's section 8, step 0); the stand-pat offsets of DEC-371 (9).
