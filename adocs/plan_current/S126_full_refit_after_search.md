id:         S126
goal:       every constant in the evaluation is refitted once the search that consumes them has stopped moving
accepts:    a fit over the corpus S082 and S083 produce, with the held-out figure from the by-game splitter S066 fixed; the emitted table carries the provenance stamp S077 added; an SPRT of the whole refit against the incumbent, recorded whatever it comes back as -- S065 is the precedent and it moved 827 constants in one verdict; **early stopping is on the held-out split and not on training loss**, because the documented overfitting signature is loss still falling while strength falls; any parameter group the fit drives to zero is reported as a corpus finding rather than shipped silently as zero, which is the S100 lesson applied forward
touches:    tools/tuner.cpp, tools/tuner_trace.hpp, tests/test_tuner_gradient.cpp, src/evaluation.cpp weights, src/eval_tables.hpp; phase 1 (2026-12-01, no src/): tools/tuner_groups.hpp, tools/tuner_optimiser.hpp, tools/tuner.cpp, tools/feature_audit.cpp, tests/test_tuner_groups.cpp, tests/test_tuner_gradient.cpp, .tuning/verify_fit.py, DEV_MANUAL.md, adocs/data/S126_phase1_plants.{sh,patch,txt}, adocs/data/S126_audit_check.py, adocs/data/S126_audit_free.txt, adocs/data/S126_k_head.log, adocs/data/S126_verify_fit_check.txt, adocs/data/README.md, this file; phase 2 (2026-12-01, no src/): tools/tuner_groups.hpp, tests/test_tuner_groups.cpp, tests/test_tuner_gradient.cpp, DEV_MANUAL.md, adocs/data/S126_refit.{sh,py}, adocs/data/S126_filter.{py,txt}, adocs/data/S126_ties.{py,txt}, adocs/data/S126_ks_r2.{cpp,txt}, adocs/data/S126_sprt.sh, adocs/data/S126_phase2_plants.{patch,txt}, adocs/data/S126_sample_smoke.txt, adocs/data/S126_phase2_smoke.txt, adocs/data/S126_audit_filtered.txt, adocs/data/S126_k_filtered.log, adocs/data/README.md, this file; widened 2026-12-01 by DEC-371's consequences (S344): adocs/data/, tests/, src/search_params.hpp, MANUAL.md; phase 3 (2026-12-01, no src/, no fit): adocs/data/S126_phase3.py, adocs/data/S126_phase3_columns.py, adocs/data/S126_phase3_rows.cpp, adocs/data/S126_phase3_adam.cpp, adocs/data/S126_phase3_{guard,scale,counterfactuals,movers,adam,smoke}.txt, adocs/data/S126_refit.{sh,py}, adocs/data/S126_sprt.sh, DEV_MANUAL.md, adocs/data/README.md, this file
excludes:   adding or changing any term, which is what every step above this did
decisions:  DEC-084, DEC-041, DEC-258, DEC-259, DEC-349, DEC-364, DEC-365, DEC-367, DEC-371, DEC-372, DEC-373, DEC-374, DEC-376
closes:     2026-09-10_adversarial-F24, 2026-12-01_plan_adversarial-F04
blocks:
paused_by:
author:     the coordinator; phase 0 (research pass) by an Opus 5.5 subagent, briefed by the coordinator, 2026-12-01; phase 1 (the levels' hold, its audit reading, its tests, the verifier) by an Opus 5.5 subagent, briefed by the coordinator, 2026-12-01; phase 2 (the guard games' stage, the filter, the readings before the fit, the fit's, guard's and SPRT's scripts) by an Opus 5.5 subagent, briefed by the coordinator, 2026-12-01; phase 3 (the reading of the fit's two stops, the trial stage, three script items) by an Opus 5.5 subagent, briefed by the coordinator, 2026-12-01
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

## Amended 2026-12-01, DEC-371 and DEC-373: the accepts as the refit's design leaves them

Written by S344 (`2026-12-01_plan_adversarial-F11`) from the research pass's "Proposed accepts, for S344's amendment"
and the rulings that followed it. No `accepts:` line is rewritten; this section says, clause by clause, what replaces
what. DEC-371's items are cited by number.

**The goal.** "Every constant in the evaluation" reads as every **shipped** constant, 1141 columns; the 73 that do
not ship stay frozen at their shipped values (DEC-371 (2)). "Once the search that consumes them has stopped moving"
no longer holds as an order: S127's lane follows this step (DEC-367, DEC-372 (3)), so the refit is fitted under the
search as it stands at HEAD.

**The accepts, clause by clause.**
- *"a fit over the corpus S082 and S083 produce"* is replaced: the corpus is S122's regenerated one, written by
  S331's `datagen` under the laws (DEC-349 (5), DEC-371 (1)), which leaves out S083's corpus and its old two-fold
  labels; S082's fixed views stay history, read by no new fit (DEC-349 (6)). Its `corpus.tsv` trains, filtered
  first by DEC-373 (2): the 9 games S352 could not clear and the 397 stopped at the 400-ply cap, 406 games, leave by
  a filter on the game id, a script under `adocs/data/` recording the row counts and the sha256 of the corpus before
  and after; S122's own files are not rewritten and the filtered corpus is a new file. The data preparation writes
  the filter and its digests before the guard games are read (DEC-373's consequences). Before the fit, 12000 games
  of HEAD's `datagen` at the corpus's settings, `--leaf qs`, with fresh worker seeds checked against every recorded
  range, guard it: the refit's held-out gain over HEAD on those games, at their own K, jackknifed by game, must be
  positive past 1.645 errors and agree with the fixed set's gain within 2.58 errors of the difference, or the fit
  stops for the coordinator, regeneration by HEAD being the recommended answer (DEC-371 (1)).
- *"with the held-out figure from the by-game splitter S066 fixed"* is replaced: early stopping and the held-out
  figure read that corpus's fixed set's qs view, which DEC-373 (3) leaves unfiltered, counting and recording what it
  holds of the 406. S122's own side sample, 12000 games of `7fe9f89`, is read beside it as the untouched held-out
  figure. The density reading, every qs row of the same training games, decides nothing unless it beats 46 a game
  by more than S083's m, a finding for the coordinator (DEC-371 (1)).
- *"the emitted table carries the provenance stamp S077 added"* holds.
- *"an SPRT of the whole refit against the incumbent, recorded whatever it comes back as"* is replaced by DEC-371
  (10): one `{0, 5}` nElo SPRT of the staged refit against HEAD at 8+0.08, Hash 16, `noob_3moves.epd`, concurrency
  12, in `S122_sprt.sh`'s working-tree form; DEC-143's worst case 41861 games at the midpoint (19.84 h), 25591 on a
  bound (12.13 h), the cap 20950 rounds, ceiling 40 h; S101's abort rule with DEC-363's bins and DEC-362's resume; an
  A/A first if the harness moved since 2026-11-12. H1 lands the paste byte for byte, the goldens, the rulings and the
  documents. H0 or no verdict: nothing lands, the refit is recorded as zero at this control with its diff kept,
  **no bisection**, and the fixed 1000-pair estimate at 32+0.32, Hash 64, is taken before the step closes, an
  interval clear of zero on the positive side opening an SPRT there in S283's form. Adjudication is unchanged and
  read, deciding nothing: `adocs/data/S124_adjudication.py` on the run's PGN against part A's baseline; on H1,
  S083's Stockfish check of every adjudicated decisive game.
- *"early stopping is on the held-out split and not on training loss"* holds, in DEC-371 (5)'s form: full-batch
  Adam at lr 1, `--lambda 0`, `--epochs 20000 --report 100 --patience 20`, `--threads 12`, margin 275, `--holdout`
  the fixed set, `--hold-levels` (DEC-371 (12)); converged means stopped by patience before the cap; a stop on the
  cap is run again at 80000 from the same start and read there, and a stop on the cap at 80000 stops for the
  coordinator. No regularisation (DEC-170): a dependency or collinearity beyond the listed ones in `feature_audit`
  over the free set, read before the fit under a rule written first, or a near-collinear pair moved apart at flat
  gain, stops for the coordinator.
- *"any parameter group the fit drives to zero is reported as a corpus finding rather than shipped silently as
  zero"* is sharpened by DEC-371 (7): a group whose every column rounds to 0 at the candidate while one did not at
  HEAD stops for the coordinator, who ships the zero, stated, or freezes the group at HEAD and refits.

**Added by DEC-371 and DEC-373, each a condition of completion.**
- (2) Freed: the 1141 shipped columns. Frozen at their shipped values, the 73: `--freeze
  mopup,endgame_scale,outposts,space,tempo,piece_placement.bad_bishop,doubled_files,backward_ranks,ks_defenders,ks_curve.defenders`
  -- S124's thirteen cells at F = 128 (DEC-371 (15) settles DEC-364's two wordings), mop-up at 0 (DEC-365), S102's
  24 at 0.
- (3) and (12): the mobility levels held by projection, switched on by `--hold-levels`; an endgame level is null only
  while every `endgame_scale` factor sits at F, which (2) keeps; without the flag the tuner refuses a free set that
  frees a mobility row with its table half. Phase 1 built it (`f7c703f`).
- (4) and DEC-373 (4): K fitted once at HEAD's constants on the training rows and held (`--k 0`), re-read at the
  candidate as the scale reading beside the five piece values, deciding nothing. The feature audit and K are read on
  the filtered corpus before the fit with DEC-371's expectations unchanged -- rank 1094 of 1141, nullity 47: the 32
  dead pawn columns, the 7 gauges and the 8 levels, each dead or held -- and a different rank or nullity is a finding
  that stops the fit.
- (5) and (14): before the fit, under rules written first, `feature_audit` over the free set, where a dependency
  or collinearity beyond the listed ones stops for the coordinator, and the R-squared of each of the linear
  king-safety five on the curve's inputs over the training rows, where 0.99 or more stops for the coordinator; after
  the fit, a near-collinear pair moved apart at flat gain stops for the coordinator (the clause above).
- (13) Ties: S121's shipped list, plus a tie only where S121's rule, applied by script to this corpus before the fit,
  names one; the list recorded before the fit.
- (6) The margin: DEC-344 (4)'s fixed point from 275 upward, at most three rounds, then the coordinator; DEC-333
  (6)'s 1.0 % stop at the candidate's margin; the refit never lowers it.
- (7) Reported before and after: K and its ratio; held-out loss on the fixed set at the start, the float best and the
  rounded vector; the gain on both side samples by game; per group the L2, the largest move and the columns moved by
  1 or more; the piece values; the margin and its bound share; the truncation bound and `truncation_scan`'s worst;
  `feature_audit` at the candidate.
- (8) as DEC-373 (2) and (5) amend it: the filter above replaces relabelling, and games adjudicated at 2000 cp stay,
  recorded as unmeasured.
- (9) Guards: every golden by its script (DEC-142); DEC-344 (9)'s owner's stops carried -- `EXACT_FLOOR` under 157,
  `MATE_IN_THREE_FLOOR` under 11, a mate-carry ceiling up by more than 2, a recurrence on `test_tuner_gradient`'s
  1e-6 under DEC-361 -- each in DEC-334's form, the SPRT playing the staged tree and the owner ruling only on H1;
  inside DEC-299's guard the ceilings and budgets the script answers are applied; a mate-safety property red that
  is not a golden takes DEC-305's form, no SPRT before the node and rule are found by tool;
  `POSITIONAL_ROOM` by DEC-059's re-anchor; `CorrHistMax`'s range moving with `PAWN` (DEC-307 (2)); the two
  stand-pat cases planted at offsets from `QUIET_ROOK_EVAL`, +15 and -85, before any paste; `tools/gate_extra.sh` and
  the Debug self-play on the staged tree before the run.
- (11) `2026-09-10_adversarial-F24` closes with this step, on (6) and the tree's clamp derivative, clamp case and
  share.

**`excludes:`** holds -- "adding or changing any term". By DEC-371 (2) no column that does not ship is freed, so no
dropped term, unscreened family or cell returns through the refit, and the harness's adjudication is not changed for
this verdict (DEC-371's Rejected).

**The two sections above.** The 2026-10-08 section's "held-out loss read on S082's fixed validation set" is replaced
by the fixed set above; its condition on S267's gate is met, +334.88 +/- 18.89 against 232. The 2026-12-01 pointer's
candidates for freeing -- S124's cells, mop-up's six and S102's columns -- are all frozen by DEC-371 (2).

**Place and price.** First on the machine, then S152's claim (DEC-372 (3)); on H0 or no verdict, S152 runs next on
the engine then at HEAD, after this step's own 32+0.32 estimate (DEC-374 (1)). 7.4 / 21 / 89 machine-hours with the
corpus kept, 28 / 42 / 110 regenerated (DEC-371's consequences; section 7 of the research pass), and that price
stands over S347's table's (DEC-374 (5)).

**Read with DEC-376**, recorded after this section was written (the coordinator, 2026-12-01 evening): the linear king-safety five are
frozen at their shipped values (1131 free columns, rank 1084, nullity 47), every shipped tie is inherited (S121's four and
S125's two), K is fitted once, and the guard's second condition reads each set at its own K. "Phase 2" below has each as applied.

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

## Phase 2, 2026-12-01: the tooling for the fit, its readings, the guard and the verdict

Written in `../chesso-s126b` at `f7c703f` by an Opus 5.5 subagent on the coordinator's brief, in two parts: part A, the
guard games' stage, handed back and launched by the coordinator at 15:22; part B while those games held the machine,
everything under `nice -n 19`, at most four build jobs, single test binaries, never the gate or a fast suite, no
`datagen`, no match. No `src/` file is touched. Nothing timed here is a measurement.

### What was written

- `adocs/data/S126_refit.sh`, the refit's stages, each ending on one marker (`-DONE`, `-FAILED`, or `-STOPPED` for a
  pre-registered stop): `seeds` and `sample` (part A), `filter`, `audit`, `k`, `ties`, `ksr2`, `fit`, `guard`. Its header
  is the pre-registration of the sample and of the fit, item by item against DEC-371 and DEC-373.
- `adocs/data/S126_filter.py` (DEC-373 (2)), `adocs/data/S126_ties.py` (DEC-371 (13)), `adocs/data/S126_ks_r2.cpp`
  (DEC-371 (14)), `adocs/data/S126_refit.py` (the fit's and the guard's readers, and the SPRT's paste check),
  `adocs/data/S126_sprt.sh` (DEC-371 (10), the estimate of DEC-368 beside it).
- `tools/tuner_groups.hpp` `mobility_levels_held()`: finding (b)'s refusal. `tests/test_tuner_groups.cpp`: its cases in
  the existing refusal case. `tests/test_tuner_gradient.cpp`: finding (a)'s case and its fixture rows.
- `adocs/data/S126_phase2_plants.{patch,txt}`, `S126_sample_smoke.txt`, `S126_filter.txt`, `S126_k_filtered.log`,
  `S126_ks_r2.txt`, `S126_audit_filtered.txt`, `S126_ties.txt`; `DEV_MANUAL.md`; `adocs/data/README.md`'s rows. `MANUAL.md`: checked, nothing changes:
  it describes the UCI surface, which no file here touches.

### Part A: the guard games (DEC-371 (1))

The `sample` stage, smoked in the worktree (`adocs/data/S126_sample_smoke.txt`), then launched by the coordinator at
15:22:19 on the worktree's `build/` (stamp `f7c703f`, bench 4707943), seed 2027126000 against 28 logged runs and 4
reserved ranges: `S126-SAMPLE-DONE` at 17:07:00, 12000 games, 1509601 qs rows, 5081 won by White, 2853 lost, 4066
drawn, pool sha256 `e48834a9...`, the frozen datagen `b532f390...`. Its 1 h 45 m against the 1 h 39 m expected shared the
machine with this phase's nice-19 builds and is no measurement. The engine check is the stamp of `chesso` in the
datagen's own build directory (datagen carries none), its commit's `src/`, `tools/` and build files HEAD's, HEAD's
bench, and both binaries no older than the library they link; the settings are held to the corpus's `command` line and
to `tools/datagen.cpp` at the corpus's build commit byte for byte. Two smoke runs at one seed wrote the same rows,
games and results with different file digests: twelve threads' rows land in another order (not checked further).

### Phase 1's fast check: findings (a) and (b) (`adocs/data/S126_phase2_plants.txt`)

**(a) The tie order.** "the fit copies the ties before it holds the levels" runs the level case's held run with
S121's four queen ties, the tied cells out of the mask, the ties copied before the first step. The level case's
fixture never reaches the queen's last cells, so neither the anchor nor its tied cells would take a step and a wrong
order would read as a right one; three rows of a lone queen on a bare board are appended in a fixture of the case's
own, and the case first establishes, from the trace, that a queen cell from 25 up is read at both halves and that
each anchor takes a step of its own at the last epoch (`descend()` on a copy of the run's state, over 1e-6). Green as
shipped, 168 assertions, the largest held sum 8.53e-13; red with the two calls swapped (the patch), the queen's sums
-0.0195 (middlegame) and -0.0236 (endgame) against 1e-9, every other assertion green; green again with the patch
reverted. The main entry of `test_tuner_gradient`, its six planted-vector cases excluded as ctest excludes them: 18 of
18, 65317 assertions.

**(b) The refusal's gap: the claim holds.** From `tools/tuner_trace.hpp`: material is `SITE_MATERIAL`, added
untapered; mobility is `SITE_MOBILITY`, one taper whose two weights sum to one in the smooth score; so `piece_value[t]`
+ c with every cell of both of t's mobility rows - c moves no smooth score but where the clamp binds (mobility is a
clamped site, material is not) and, off F, through S124's factor, whose E1 holds the material and not the rows. It is
the piece's gauge less its two levels, and uses no table column. HEAD's tuner fitted `--only material,mobility`
holding nothing (`gauges held: 0 of 7`, `levels held by projection: 0 of 8`). The new cases -- `--only
material,mobility`, `--only all --freeze psqt,endgame_scale`, the queen's value and rows alone, each with its
precondition that the value and every cell are free and no square is -- read 7 failures of 34 on the unchanged
refusal; with the fix 34 of 34, the whole binary 22 of 22 cases, 43267 assertions, and the tuner refuses the command
before it hashes the corpus. The fix is general, per piece knight to queen: the null directions a g + b d_mg + e d_eg
the free set can move (a block with no free column forces its coefficient to zero) against those the held gauge and
levels span; the levels' own case keeps its message. Recorded commands it would now reject: none (every recorded
`--only` frees one family's groups, or `--only all` with the tables free; no recorded fit freezes `psqt`).
`DEV_MANUAL.md`'s "freeze one side" now says the values must not be left free beside the rows with the table frozen.
DEC-371's own free set passes with `--hold-levels` and is refused without it (the `k` stage reads both, below).

### DEC-373's filter (`adocs/data/S126_filter.txt`)

`corpus.tsv` 6307294 rows of 137991 games (sha256 `04c596de...`) to **6290136 rows of 137618 games**, sha256
`fd6b2a4c...`: 17158 rows of 373 games removed, the 9 possible games' 414 rows (S352's count) and 16744 rows of 364 of
the 397 capped games. The fixed set's qs view, untouched, holds **12146 rows of 33 of the capped games** and none of the
nine; every one of the 406 has rows on one side or the other (the 33 held out, the rest trained on). The ids, each
with its reason and its rows on each side, are in the record.

### The readings before the fit

Each a stage of `S126_refit.sh`, on the filtered corpus (sha256 `fd6b2a4c...`), under `nice -n 19` at four threads
(`feature_audit`, which runs a thread per hardware thread, pinned to four CPUs). The builds were this worktree's
`build-b` (Release) and `build-tune-b` (the tune build), both stamped `f7c703f-dirty`: the tree then differed from
`f7c703f` in `tools/tuner_groups.hpp` (finding (b)'s refusal) and two test files, nothing under `src/` or the build
files, and both bench 4707943. The stages refuse such a build; `DIRTY_OK=1`, written for this, lets `audit`, `k` and
`ksr2` -- never `fit` -- read on one and names the differing files in each record. The coordinator may take the four
again on the landed tree's clean builds (minutes each) by moving `.tuning/s126/pre/` aside.

- **The audit** (`adocs/data/S126_audit_filtered.txt`, DEC-373 (4)): **`audit-check: pass`**. The trace is
  `evaluate()` on every row, the clamp binding on 9617 rows (9619 on the unfiltered corpus); the whole design rank exactly **1166 of
  1214, nullity 48**; the free set **1141 columns, rank 1094, nullity 47**, spanned by the 32 dead columns, the 7 gauges
  and the 8 projected levels; design check 1.02e-12, linearisation check 1.82e-10; the highest collinearity space's
  count at 0.961, frozen. The same rank and nullity as phase 1 on the unfiltered corpus, as DEC-373 (4) expects.
- **K** (`adocs/data/S126_k_filtered.log`): without `--hold-levels` the refit's mask is refused before any load, exit
  1; with it 1141 free, 7 gauges and 8 levels held, **`fitted K = 1.2240`** against phase 1's 1.2171 on the unfiltered
  corpus (+0.57 %); start train 0.083713, validation 0.084847.
- **The tie list** (`adocs/data/S126_ties.txt`, DEC-371 (13)): S121's rule names exactly S121's shipped four,
  `mobility_queen_mg` and `_eg` 26 and 27 tied to 25 (690 and 740 games a half); the list was those four, and is
  six under DEC-376 (2), below. Beside it,
  deciding nothing: `phalanx_mg[5]` and `_eg[5]` read 201 games, a free cell under the threshold that S125's own rule
  tied to `[4]` and that ships tied (86 and 86, 68 and 68); DEC-371 (13) names S121's rule and list alone, so it is
  untied here, a finding for the coordinator below. Mop-up's corner, 388 games, is frozen.
- **The linear five's R^2 on the curve** (`adocs/data/S126_ks_r2.txt`, DEC-371 (14)): **STOP**. The columns are
  `feature_audit`'s design at HEAD's weights, the curve linearised each side at its own x, every training row:
  middlegame 0.598, 0.510, 0.679, 0.774, 0.818 (knight, bishop, rook, queen attackers, zone attacks); endgame 0.966,
  0.970, 0.980, **0.991**, 0.960. `king_safety_eg[queen attackers]` passes 0.99. Alone, the curve's endgame constant
  column explains 0.806 of it: the shipped curve's endgame queen-attacker weight is -512, so a side whose queen attacks
  has its endgame x below zero and its curve switched off, and the curve's endgame columns then say which side has the
  attacking queen; the other endgame attacker columns sit at 0.94 to 0.97 on their own curve column alone, x being
  near its constant where the curve is on. **The fit stops here for a ruling, as DEC-371 (14) has it**: the `fit` stage
  refuses on it (`.tuning/coord/S126/fit_refused_console.txt`). The slice the smokes used read the same column at 0.988. Ruled by DEC-376 (1), below:
  the five frozen by a named term, and the stage passes on the freeze.

### The stages that are not readings yet

- **`fit`**, DEC-371 (2) to (7), (12), (13): refused unless the four readings above pass on the corpus's sha256, and
  unless the two cases "the fit copies the ties before it holds the levels" and "the fit holds the eight mobility levels
  still under --hold-levels" pass in the test binary of the tuner's own build directory, run at the stage's start after
  that binary, the tuner and `margin_census` are frozen into `FIT_OUT/bin` with their sha256. **How the test binary is
  held to the tuner's tree:** both are read from `TUNE_BUILD`, whose `chesso` stamp must be clean at a commit whose
  `src/`, `tools/`, `tests/` and build files are HEAD's, and both must be no older than that build's trace library, whose
  `chesso.o` carries the stamp. That binds them to one tree as far as the directory's own build does, the strength of
  `sample`'s check of its datagen; a binary copied in by hand from another tree would pass, and only building both in
  the stage would close that, which the stage, building nothing, does not. Then the fit, `--only all --freeze <the 73 and, since DEC-376 (1), king_safety.attackers>
  --hold-levels --tie <the list> --k <K> --margin 275 --optimiser adam --lr 1 --lambda 0 --epochs 20000 --report 100
  --patience 20 --threads 12` against the fixed set's qs view; the cap's re-run at 80000; the margin's fixed point by
  `margin_census` and `S122_screen.py margin-read`, never below 275, every round at the one K (DEC-376 (3)); the
  movement, the clamp share and the fixed set's gain at the decided round. Its stops are `S126-FIT-STOPPED`.
- **`guard`**, DEC-371 (1): S122's side-sample preparation of the guard games, each sample's K, both vectors' losses by
  game, the two conditions, S122's side sample beside it.
- **`adocs/data/S126_sprt.sh`**, DEC-371 (10): `{0, 5}` nElo at 8+0.08, Hash 16, cap 20950 rounds, 41861 games at the
  midpoint (19.84 h) and 25591 on a bound (12.13 h) by the nElo formula; `estimate`, 1000 rounds at 32+0.32, Hash 64,
  for H0 or no verdict (DEC-368); the abort rule in S267's form; the three outcomes; no bisection. Refuses while the
  coordinator's pins are unfilled; past them it checks REF against the commit the fit's frozen tuner was built at,
  the staged paste against the pinned candidate (`S126_refit.py paste-check`) and `src/search_params.hpp`'s diff to
  the LazyEvalMargin and CorrHistMax rows.
- **Smokes** (`adocs/data/S126_phase2_smoke.txt`): every stage on a 6000-row slice under `SMOKE=1`; `fit` to its cap's
  stop and, at the booked epochs, to a patience stop through every reading to `S126-FIT-DONE`; `guard` on the real
  guard games to its stop (the slice's candidate is its start, so the gain is 0). Not exercised: a second margin round,
  the three-round stop, a zeroed group, the clamp stop, the guard's pass, `S126_sprt.sh` past its pins. Read beside the
  guard smoke: HEAD's guard games read K 1.0135 at HEAD's constants by the tuner's own split, against S122's side
  sample's recorded 1.0080 (`.tuning/s122/screen/side/sample.k`): the all-rows samples read a K near 1.01 where the
  46-a-game corpus reads 1.22.

### The tree's gate, on the quiet machine

AGENTS.md's TESTS chain in this worktree, `CLANG_FORMAT_MAJOR=22`, its builds `build-b` and `build-tune-b`, 17:31 to
17:40 after the coordinator's gates: both builds clean, **63 of 63** fast in each, `./clang-format.sh --check` clean
(`.tuning/coord/S126/phase2_gate.log`). Both benches 4707943. Again after DEC-376 (1)'s terms changed
`tools/tuner_groups.hpp`, `tools/tuner.cpp` and `tests/test_tuner_groups.cpp`, 18:00 to 18:10: both builds clean, 63 of 63
in each, format clean (`.tuning/coord/S126/phase2_gate2.log`). The three C++ files changed were clean at HEAD, so
`clang-format-22 -i` moved only this phase's lines.

### What the brief or the plan had that the code or the corpus says otherwise

1. **DEC-371 (14) fires** (ruled: DEC-376 (1), below): `king_safety_eg[queen attackers]` reads R^2 0.9913 on the curve's 22 free columns. The fit
   cannot start before a ruling; the `fit` stage refuses. The reading's form is this phase's: DEC-371 (14) says "on the
   curve's inputs", and the inputs as counts span a linear column exactly (each is a difference of two sides' counts),
   so the reading is taken against the columns the fit moves, the curve's design at HEAD's weights; the coordinator may
   rule another form.
2. **S125's shipped tie, phalanx 5 to 4, is outside DEC-371 (13)** (ruled: DEC-376 (2), below): S125's rule, the same 1000-game threshold, names it
   on this corpus (201 games) and it ships tied, while (13) names S121's rule and list alone. As written the refit frees
   `phalanx_mg[5]` and `_eg[5]` on 201 games. For a ruling: tie it (DEC-331 (6), DEC-084), or not.
3. **The `ksr2` and pre-fit builds were dirty.** The stages hold every build to a clean stamp; a worktree carrying the
   phase's own staged edits cannot build one without a commit or a stash, neither of which this phase may make, so
   `DIRTY_OK=1` lets the three readings read on such a build and names the differing files (no `src/` file). The fit has
   no such escape.
4. **Margin rounds and K** (ruled: DEC-376 (3), below): DEC-371 (4) holds K and (6) runs DEC-344 (4)'s rounds; S122's rounds fitted K at each round's
   margin. The `fit` stage does that for a round past the first, K at HEAD's constants at the round's margin, held for
   the round; round 1's K is the `k` stage's. A ruling may want round 1's K held through every round instead.
5. **The fixed set holds 33 of the 397 capped games** (12146 rows), untouched by DEC-373 (3); every held-out figure,
   start and best, reads them.
6. The brief's expected K "near 1.2171" reads 1.2240 on the filtered corpus; the rank and nullity are phase 1's.
7. **The seed check no longer sees S352's ranges** (ruled: DEC-376 (4), below). At the sample's launch it read 28 logged runs; at 17:35 it read 24:
   S352's compare runs (2027352000 at 2, 2400 and 12000 games, 2027352100 at 120) had their settings lines in run
   directories under `.tuning/` that are gone since, and the tracked `adocs/data/S352_compare.txt` keeps their
   `command` lines, which S122's mechanism does not read. The sample was checked against them; a later run's check
   would not be. For a ruling: reserve them in `S126_refit.sh`'s `reserved()` from that record, or read `command`
   lines too.

### DEC-376's rulings, applied (2026-12-01, the evening)

The coordinator ruled on the stop and the open points above as DEC-376, recorded at landing. Applied here, item by
item:

- **(1) The linear five frozen, by a named term.** The ruling first named the group `king_safety`; `free_mask()` gives
  it 18 columns, the five and four more a half -- `KS_SHIELD_NEAR`, `KS_SHIELD_FAR`, `KS_OPEN_FILE`,
  `KS_HALF_OPEN_FILE`, shipping 16, 7, -47, -25 and -8, -1, -4, 19 -- so it was stopped and ruled again: a term.
  `tools/tuner_groups.hpp` gains `KING_SAFETY_TERMS`, `king_safety.attackers` (the five, `KS_KNIGHT_ATTACKERS` to
  `KS_ZONE_ATTACKS`), `king_safety.shield` and `king_safety.files`, the group covered whole, a `static_assert` on the
  engine's order and width, `--only` and `--freeze` taking them as every other term, the tuner's usage and both
  refusals listing them. Test first: `test_tuner_groups` "the king safety terms partition the king safety group"
  (the ten columns by the layout's bases and the engine's enum, `--freeze king_safety.attackers` under `--only all`
  leaving the eight free, misspelt names refused, the three covering the group once) did not compile before the term
  existed, and the built tuner refused `--freeze king_safety.attackers` as an unusable list; green after, the whole
  binary 23 of 23. `FREEZE` gains `king_safety.attackers`. **The audit's rule, restated before its re-read**
  (`adocs/data/S126_audit_check.py`'s docstring): the free set 1141 less the ten, **1131 columns, rank 1084, nullity
  47**, the same 32 dead columns, 7 gauges and 8 levels, each dead or held, none of the ten among the 47; no free
  column's collinearity at 0.99 or more; every other clause as written. The `k` stage's free count, `S126_refit.py`'s
  `FREE_COLUMNS` and its group table follow; `ksr2` passes on the freeze and keeps the ten readings and the 0.9913.
  `movement.txt` lists every curve input, start and candidate. Re-read, in this worktree on build-b and build-tune-b (`DIRTY_OK=1`, 12 threads; the
  first DEC-371 reads moved to `.tuning/coord/S126/pre_dec371/`): **the audit `audit-check: pass`, the free set 1131
  columns at rank 1084, nullity 47**, the whole design 1166 of 1214 (`adocs/data/S126_audit_filtered.txt`); **K
  1.2240**, 1131 free, 7 of 7 gauges and 8 of 8 levels held, the mask refused without `--hold-levels`
  (`adocs/data/S126_k_filtered.log`); `ksr2` passing on the freeze, the 0.9913 kept (`adocs/data/S126_ks_r2.txt`).
- **Condition 2's K, ruled on the fast check's finding B** (cited "(5)" in that ruling, the number the dirty-build
  readings carry below; the record of DEC-376 settles it). The guard's condition 2 reads the fixed set's gain at the fixed set's own K, fitted at
  HEAD's constants by the probe the guard games get (0.9846 on the smoke, the fast check's figure); the gain at the
  training K stays the fit's reading and is printed beside it, every gain labelled with its K.
- **The phase's fast check, A to E.** (A) `pre_check` binds each reading to its inputs and refuses by name: the
  audit's record must name this free set and freeze list, K's command the freeze list and margin 275, the tie list be
  byte for byte a fresh `S126_ties.py` run, the R^2 record name the current source's sha256 and the freeze list, and
  every reading come from a clean build at the fit's tuner's `src/` and `tools/`; a `precheck` stage runs it alone,
  strict under `SMOKE=1`, and refused a stale tie list, a stale free set and the dirty readings by name. (B) as
  above. (C) `S126_sprt.sh` refuses a tree whose `LazyEvalMargin` is not the candidate header's margin (smoked at 300
  against 275). (D) `candidate.txt` and a new `fit.done` are written only past every check, and `guard` refuses a fit
  without `fit.done` (smoked on a stopped fit). (E) `S126_refit.py`'s groups split `king_safety` into its three terms,
  so the five read frozen and unmoved and a moved one fails the fit; `S126_ks_r2.cpp`'s header says it reads the five
  alone. Evidence: `adocs/data/S126_phase2_smoke.txt`, blocks 9 to 11.
- **(2) Ties: every shipped tie.** Six free -- S121's four, S125's `phalanx` 5 to 4 in both halves -- and S124's
  `endgame_scale 11 10` on a frozen group, held by the freeze; no other family recorded one (S101's 0 of 48, S123's
  none, S122's tie files empty, S135 has no tie rows, S102's columns frozen). `adocs/data/S126_ties.py` enumerates them
  from the records and checks them; both rules name the six again on the filtered corpus (queen 690 and 740 games,
  `phalanx[5]` 201); `fit` refuses any other list (`S126_ties.py --check`). `adocs/data/S126_ties.txt`.
- **(3) K held through every round**, the `k` stage's 1.2240; the per-round K probe is gone.
- **(4) Reserved ranges**: S352's two from `adocs/data/S352_compare.txt`'s command lines, the guard games' own,
  which their own seed skips.
- **(5)** `DIRTY_OK` unchanged; the four readings are one command each from the main checkout (the stage header).
- **(6)** The fit's console now carries the tuner's own lines as they come: the start's losses, every report (each
  new best marked), the stop, the best.
- **The curve's eg queen-attacker weight, -512, is a lead and not a finding of this step**: under a queen attack the
  curve's endgame half is switched off by it, and 1694 rows' linearised column sees it; changing a term is outside
  S126's `excludes:`. It is no bound: the tuner boxes only `endgame_scale`'s factors (`box_scales()`); the engine's
  one bound on the curve is `ks_curve_reach()` against 46340 (`src/evaluation.cpp`), which the shipped endgame half
  reaches at 9171; S122's fit `1245_e20000` stopped on patience at epoch 5300, its best 2000 earlier, and -512 is that
  best rounded to the integer the header emits.

### Still unbuilt or unrun

- The fit and the guard reading, waiting on the ruling of (14) above; the SPRT, on the fit and the paste.
- The paste and everything read at it (the step file's section 8, step 4): K at the candidate (`kcheck`), the exact-score
  census, `truncation_scan`, `eval_spread`, `feature_audit` at the candidate, every golden by its script, the owner's
  stops, `tools/gate_extra.sh` and the Debug self-play.
- The density reading of DEC-371 (1), every qs row of the training games: unbuilt (it would need DEC-373's filter over
  `pool.tsv.qs.train` too).
- The stand-pat offsets of DEC-371 (9): not in this phase's brief, unbuilt.
- `S126_sprt.sh` past the paste check: a pinned scratch copy was dry-checked to it on this unpasted worktree, which it
  refuses there as it must; no pasted tree exists yet to take it further.


## Phase 3, 2026-12-01: the fit's two stops, read by measurement

Written in `../chesso-s126c` at `e3846e4` by an Opus 5.5 subagent on the coordinator's brief, after `S126-FIT-DONE` (round
2 at margin 325, best epoch 4000) and the guard's `S126-GUARD-STOPPED` (condition 2). No fit, no paste, no match, no
`datagen`; nothing written under `.tuning/s126/` or `.tuning/s122/`. The unit of measurement is a zero-epoch score of a
vector on a set: `tools/margin_census --games` (the fit's frozen copy) and `adocs/data/S126_phase3_rows.cpp`, a reader
against the tune build's trace library whose per-row exact scores reproduce `margin_census` to 5e-11 a game on all three
held-out sets (`S126_phase3.py census-check`). Every gain is `S126_refit.py`'s `gain_of`, jackknifed by game; no second
jackknife was written. Scratch and every intermediate file: `.tuning/coord/S126/phase3/`. No chess position was judged.

### Question 1: why the fixed set reads higher (`adocs/data/S126_phase3_guard.txt`)

**(a) Selection, ruled out.** Round 2's log: validation 0.081738 at epoch 4000, 0.081746 at the stop, every report from
2900 to 6000 inside 0.081738 to 0.081752, so choosing the epoch on the fixed set is worth at most about 1e-5 of its
gain, under 2 % of the 0.00065. The fit kept no earlier vector (re-emitting one is a fit). Round 1's vector (epoch 3700,
margin 275) shows the same gap: fixed +0.00282884, guard +0.00217086, side +0.00225579.

**(d) K, ruled out.** At one common K the gap stays: at 1.2240 fixed +0.00307976, guard +0.00237532, side +0.00250641;
at 1.0 +0.00287523, +0.00216236, +0.00227760.

**(b), (c), (e) Population: the whole gap.** Rows classed by where their position recurs (the corpus, every view of the
training and held-out games, the other samples, a second game of their own set; `S126_phase3.py classes`):

| population | fixed | guard games (raw) | side sample (raw) | condition 2's form |
|---|---|---|---|---|
| every qs row | +0.00285151 +/- 0.00013323 | +0.00263526 +/- 0.00013386 | +0.00276922 +/- 0.00013202 | pass, 1.15 and 0.44 errors |
| rows not on a training position | the same (the corpus dropped the fixed set's positions) | +0.00250039 | +0.00262099 | pass, 1.88 and 1.24 |
| rows on a position that recurs nowhere (96 %) | +0.00201105 +/- 0.00011943 | +0.00187135 +/- 0.00012203 | +0.00193256 +/- 0.00011782 | pass, 0.82 and 0.47 |
| rows on a position that recurs (3.6 to 3.8 %) | +0.02411747 | +0.02283788 | +0.02410678 | pass, 1.12 and 0.01 |

The recurring rows are the same share of every set (fixed 0.0380, guard 0.0364, side 0.0377), 97 to 99 % at phase under
8, 86 to 88 % from drawn games, mean |score| at HEAD's constants 367 to 376 (the candidate's 269 to 277), and carry about
ten times the average gain in all three. **S122's preparation dropped from the corpus the rows standing on the fixed
set's positions, and `sample-prep` drops from a fresh sample the rows standing on the corpus's or the fixed set's**: the
rows it dropped, 28160 and 29415 (its own counts, matched to the row), are all recurring and read +0.0238 and +0.0254
(the rows it kept read the guard stage's own +0.00219676 and +0.00227417 to the last digit), so
the prepared samples keep 0.0165 and 0.0167 of recurring rows against the fixed set's 0.0380. That removal is 0.000438
of the guard's 0.000655 gap and 0.000495 of the side sample's 0.000578; what remains, 0.00022 and 0.00008, is 1.15 and
0.44 errors. Counts (e): results 0.420/0.331/0.248 (fixed), 0.423/0.339/0.238 (guard), 0.420/0.333/0.247 (side), median
last ply 119 in all three, games reaching ply 390 45, 56 and 36, carrying about 0.02 a row in each.

**The answer.** Neither reading the brief offered: the corpus played by `7fe9f89` generalises to HEAD's games (guard
against side 0.36 to 0.71 errors on every population), and the fixed set does not flatter the fit by selection; the two
sets were prepared asymmetrically, so condition 2 compared a population with its recurring endgames kept against two
with half of them removed. Regeneration would not change the reading. **Proposed ruling:** the stop is answered by
measurement, regeneration not needed; condition 2 read like for like passes at 0.44 to 1.88 errors on every population
above. For the final guard on the chosen vector, the coordinator rules the population once (recommended: every row not
on a training position, the fresh samples raw less the corpus's positions against the fixed set as it stands), written
before it is read. Could not separate: how much of the recurring rows' gain is the endgame rescale of question 2 rather
than anything about those positions; the reader's classes are by position key, not by game history.

**S367's study, sections 8.5 and Proposal 5, read against this** (the coordinator's input; its numbers unverified there):
it reads the same gap as a candidate for adaptive reuse of the fixed set. Measured here, reuse is not what it is: the
epoch's choice is worth under 1e-5, and on like-for-like rows the fixed set reads what fresh games read. The design it
proposes -- the fixed set stops a fit, a fresh sample decides and reports -- is sound and the trial selection below
uses it; its reason for S126 is the preparation, not the selection, and any such comparison is read on one population.

### Question 2: what moved, on which sets (`S126_phase3_counterfactuals.txt`, `S126_phase3_movers.txt`, `S126_phase3_scale.txt`)

The rule was written into `S126_phase3.py`'s docstring before any counterfactual was scored: the candidate with a group put
back to HEAD's values, e = gain(counterfactual -> candidate) on each set at its K, fresh = guard games and side sample
pooled by game (24000 games); |e| <= se flat, e < -se fitting the training run. Groups: the brief's six named cells (N1 to
N6); the 50 far movers (|move| >= 200) by kind (F1 mobility 32, F2 table squares 15, F3 the curve's two, F4
`passed_pawn_mg[4]`, FA all); T100 (237), T50 (336); S1000 (9) and S5000 (83) by training support; W each piece's two
values per phase put back; M the five values. Support, curvature and gradients: `S126_phase3_rows --columns --pairs` on the
training rows. The brief's counts hold: 336, 237, 50, 12; no frozen column moved.

- **List 1, moved at flat gain on the fresh samples (|e| <= se): none.** The one group inside 1.645 errors is N4,
  `psqt_mg[king][7]` 661 -> -55 (982 games): fresh +0.0000046 +/- 0.0000034, training +0.0000050 +/- 0.0000016.
- **List 2, fitting the training run (the reset raises the fresh gain): none.** N1 queen mobility 25 to 27 (2564, 690
  and 740 games): fresh +0.0000644 +/- 0.0000078 against training +0.0000292; N2 queen 23 (6210 games) +0.0000648;
  N3 rook 14 +0.000527; N5 the curve's mg constant and queen attackers +0.000138; N6 +0.00000093; S1000 +0.0000224
  +/- 0.0000046; S5000 +0.000131; FA +0.002286 +/- 0.000082; every group past 4.9 errors on the fresh samples.
- **DEC-371 (5)'s words, read literally** (post hoc, labelled so): the queen pairs 21 to 27 are near-collinear (cosine in
  the loss's metric 0.85 to 0.97; queen 25's two eigen-curvatures 6.3e-10 and 1.3e-11, ratio 48) and moved apart by 487
  to 2381; collapsing their moving apart onto their row's (C1) costs the fresh samples +0.0000547 +/- 0.0000075 (7.3
  errors), outright (C3, N1's) +0.0000347 (7.3). So they were not moved apart at flat gain; the king's squares 1, 7 and 12
  (cos 0.84 to 0.86) are the only near-collinear pairs whose move reads flat, and their stake is under 1e-5.

**The whole-row shift is the piece values tilted by phase, and it is the scale.** By the tuner's identities each piece's
gauge and two levels are held (`tools/tuner_groups.hpp` `hold_gauges`, `hold_levels`), which fixes three sums a piece
(the level sums and the table squares' total; checked: knight 116 -> 114, bishop 966, rook 1200 -> 1201, queen 2173 for
mobility middlegame plus endgame), so a piece's middlegame value can rise against its endgame value only as opposite
whole-row shifts of its mobility rows and table halves; nothing holds that direction, which is no null direction. The
values (material plus mean live square plus mean mobility cell) moved: pawn mg 112 -> 177, eg 143 -> 103; knight 394 ->
488, 331 -> 227; bishop 437 -> 514, 356 -> 244; rook 545 -> 689, 629 -> 477; queen 1395 -> 1892, 935 -> 522 (uniform
means, `S126_phase3_columns.py values`, in `S126_phase3_scale.txt`). In the engine's scores (`S126_phase3_scale.txt`): the
slope of the candidate's score on HEAD's by phase bucket is 0.789, 0.867, 0.966, 1.041, 1.096, 1.155, 1.072 on the
training rows (phase 0-3 to 24), 0.760 to 1.154 on the fixed set; K on the training rows 1.2266 at HEAD, 1.2241 at the
candidate (ratio 1.0021): **K held keeps the global scale and lets the fit move it by phase**, endgame scores about a
fifth smaller and late-middlegame ones about a seventh larger. The reason is in the labels: K fitted per phase bucket at
HEAD's constants on the training rows reads 0.809, 1.087, 1.421, 1.413, 1.369, 1.337, 1.188, so one K mis-calibrates
the endgame, and the fit rescales the evaluation to emulate a K by phase (the candidate's own per-phase K, 1.020 to
1.108, are flatter). **Half the held-out gain is that recalibration**: with each vector at its own K per phase bucket the
gain is fixed +0.00147215 +/- 0.00009039, guard +0.00104386 +/- 0.00009148, side +0.00122073 +/- 0.00009093, against
+0.0029, +0.0022, +0.0023 at one K; on the training rows +0.00121779 against +0.00161419. W's reset costs the fresh
samples 0.00241, more than the whole gain: in this parameterisation the shape the fit found is not separable from the
tilt by a uniform shift. By result the gain is the drawn games' (+0.0055 to +0.0068 a row), the White wins' about
+0.0003 to +0.0006 and the Black wins' negative (-0.0008 to -0.0012) on all three sets (`S126_phase3_guard.txt`).
**DEC-371 (9) against this:** its guards (`EXACT_FLOOR`, `MATE_IN_THREE_FLOOR`, the mate-carry ceilings, DEC-305's form
for a mate-safety red, `POSITIONAL_ROOM`, `CorrHistMax` with `PAWN`) are read at the paste, and none of them reads a
scale; S083's paste hid a mate the parent found after a global move of about a tenth (pawn 94 -> 84) against margins set
in centipawns. Here `PAWN` moves 84 -> 96 (+14 %, `CorrHistMax`'s range follows it by DEC-307 (2)) while the pawn's
endgame value falls about 28 % and every endgame score about 21 %; so `CorrHistMax` would follow the material define the
opposite way to the endgame scale. The harness's 400 cp resignation and the search's centipawn margins all read
endgame scores about a fifth smaller. Unmeasured: what that does in play.

### Question 3: why they moved (`S126_phase3_adam.txt`)

`tools/tuner_optimiser.hpp` `adam_update()`: the step is lr m/(sqrt(v) + 1e-8), about lr in size for a column whose
gradient keeps its sign whatever the gradient's size, so long as |g| is well above epsilon (queen 25's start gradients
3.4e-9 and 9.4e-9 give steps of 0.25 and 0.48 cp an epoch). The experiment, the tuner's own `adam_update()` on the
quadratic the loss is near the start over the pawn's value and queen 25's pair, every input the training rows' own: the
pair's optimum lies at +486 / -278, 23 times further than either half alone (+21 / -19), along the pair's flat eigen-
direction; Adam reaches +289 / -170 by epoch 1000 and +479 / -274 (98 %) by epoch 4000, while plain gradient descent at a
rate that converges the dense column by epoch 1000 has moved the pair +0.02 / -0.04 by 4000. Over the fit's 1099 reached
free columns, the move's rank correlation with |start gradient| is **-0.295** (gradient descent's would be strongly
positive), with curvature -0.348, with support in games -0.248; columns whose start gradient is under epsilon moved a
median 42 against the others' 22. Round 1 reached the same places (queen 25 mg 1401). S121's own fit of these cells
(`--only mobility`, S083's labels, 5000-epoch cap) moved queen 25 from its identity seed by about 29 / -122; S083's fit
moved 2 table squares by 200 or more (`psqt_mg[king][7]` 841 -> 661 was S083's), tonight's 15. S121's tie threshold
already names the mechanism ("an optimiser that steps every coordinate at its learning rate fits a cell a few games reach
to those games' results", its step file, item 5). **Mechanism:** a near-collinear pair (a cell whose rows sit in a narrow
band of phase) has a flat direction whose optimum is far; Adam walks it at its learning rate as if it were steep, and
early stopping on a global held-out loss does not stop it, because the direction's held-out loss falls with it. The tilt
is a different mechanism: a steep, well-supported direction, moved because a single K cannot be right for every phase.
Not singled out: how far the pair's distance grows from the start's +486 to the fit's +1423 through its coupling with the
tilt (the experiment holds everything else still).

### Question 4: remedies, ranked

1. **Hold the scale by phase: K per phase fitted once at HEAD's constants and held** (DEC-371 (4)'s own argument, per
   phase). Tuner code: `--k-phase FILE` (a K a phase 0 to 24, or a bucket of four, read by `tuner_target::sigmoid`'s
   callers in the loss, the gradient and the held-out readers) and a `k` stage reading that writes the table. Tests that
   pin it: a constant table reproduces today's error and gradient bit for bit on `test_tuner_gradient`'s fixture; the
   finite-difference case at 1e-6 with a varying table; a plant whose labels are drawn at a phase-dependent K, on which
   today's tuner tilts (slopes off 1) and the new one does not. Changes the objective's calibration, not its labels.
   Risks: a 25-value knob read on the training rows (fitted at HEAD like K, nothing chosen on held-out); the shape it
   finds is unmeasured. Cost: a small step and one trial fit.
2. **As it is.** The far movers and the tilt all earn on fresh games of both engines; the SPRT decides. Risks: a scale
   move larger and phase-dependent where S083's was global, read by no guard; an H0 attributes nothing (no bisection);
   an H1 ships endgame scores a fifth smaller that S127 then retunes margins against.
3. **`--lambda F`** (existing): it penalises nothing and pulls toward no vector; it blends the target toward
   sigma(K x the row's datagen search score), the engine's own search (`tools/tuner_target.hpp`); the checkpoint and the
   stop still read the result (`wdl`). It may weaken the tilt, whose rows are drawn games with large search scores;
   the result-only criterion favours lambda 0 on the fit's own objective, so it is a trial and not a remedy by itself.
4. **The study's Proposal 1, a ridge toward the start weighted to thin columns** (S367, read critically): tuner code,
   `--ridge LAMBDA` with weights from the support, a term lambda sum w_j (x_j - s_j)^2 in the gradient and not in the
   reported errors; tests: lambda 0 bit for bit, the finite-difference case on the penalised objective, a planted
   duplicate pair held near the start with it and walked without. **My readings disagree with its premise**: the study
   says the walked cells moved "at flat held-out gain"; measured, they earn on fresh games (N1 8 errors, S5000 8, C1 7),
   so a ridge strong enough to hold them costs measured gain, and it does not reach the tilt, which lives in
   well-supported whole rows. **DEC-170's objection applies to a pull toward the start as written**: it biases every
   column it weights toward HEAD's values, fitted on the labels DEC-349 found wrong; inverse-support weights shrink that
   on the dense columns and do not remove it. And in DEC-170's own terms this is no second ridge: the near-collinear
   pairs are directions the held-out loss sees (cosines 0.85 to 0.97, not 1), and the king's three squares are the only
   flat ones, at under 1e-5.
5. **Adam's epsilon raised** (tuner code, `--adam-epsilon`): steps go as g / epsilon below it, gradient descent's implicit
   pull toward the start on flat directions; same cost as 4, no penalty term. **`--lr`**: Adam is per-coordinate
   scale-free, so a smaller rate slows every column alike and the stop comes later at about the same place (the
   experiment's travel scales as lr x epochs). **`--patience`** shorter: truncates the walks (60 % of the way at 1000
   epochs in the experiment) by a knob read on the set that stops it. **`--optimiser adagrad`**: per-coordinate
   normalised too. **Ties at a higher threshold**: within a half only, so they cannot hold a middlegame-endgame pair, and
   DEC-376 (2) fixes the list. None recommended.

**Recommendation: 1, then the selection rule below; 2 if the coordinator rules the scale move acceptable on the evidence
that it earns.** The thin walks need no remedy on the loss's evidence; their play effect is the SPRT's.

### Question 5: trial fits, and the rule that selects, written before any trial runs

The stage option is built and smoked (`S126_refit.sh fit` with `TRIAL`, `TRIAL_ARGS`, `MAIN_FIT`; DEV_MANUAL.md "A trial
fit"; `S126_phase3_smoke.txt` block 4): round 2's command with one tuner option added, from round 2's margin 325, its own
rounds, stops and readings, into `.tuning/s126/trial_<name>`. Each about 35 minutes at round 2's 0.31 s an epoch and its
4000-to-6000-epoch stop (inferred; a second margin round doubles it), the watcher's ceiling 2 h.

| trial | command, from the main checkout | needs | shows |
|---|---|---|---|
| T1 `k_phase` | `nohup setsid -w env TUNE_BUILD=/home/max/ws/chesso/build-tune TRIAL=k_phase TRIAL_ARGS="--k-phase /home/max/ws/chesso/.tuning/s126/pre/k/k_phase.txt" adocs/data/S126_refit.sh fit > .tuning/s126/trial_k_phase_console.txt 2>&1 & echo $!` | remedy 1's step first (the option and the table) | the shape gain without the tilt |
| T2 `lambda_half` | `nohup setsid -w env TUNE_BUILD=/home/max/ws/chesso/build-tune TRIAL=lambda_half TRIAL_ARGS="--lambda 0.5" adocs/data/S126_refit.sh fit > .tuning/s126/trial_lambda_half_console.txt 2>&1 & echo $!` | nothing; launchable now | how much of the tilt follows the drawn games' results |
| T3 `ridge` | as T1 with `TRIAL_ARGS="--ridge <lambda>"` | remedy 4's code; only if the coordinator wants Proposal 1 measured | what holding the thin columns costs |

**The selection rule.** (i) The reading: S122's side sample as the guard stage prepared it
(`.tuning/s126/guard/side/sample.tsv`), each trial's vector against tonight's candidate, paired by game, each vector at
its own margin and **its own K per phase bucket fitted on the side sample** -- the calibration-free gain, which no vector
earns by rescaling its phases (`S126_phase3_rows --a <candidate vector> --b <trial vector>` at the shared margin, then
`S126_phase3.py scale`; at different margins, each vector's per-game sse from its own rows file and `gain_of` between
them); the one-K gain beside it, deciding nothing. HEAD's guard games stay unread until the chosen vector's final guard.
I agree with the coordinator's design and add only the per-phase K: at one K the reading rewards the tilt itself.
(ii) A remedy worked if its own measure holds -- T1: the slope of its score on HEAD's within 0.95 to 1.05 in every phase
bucket on the training rows (tonight's 0.789 to 1.155); T3: no free column moved by 400 or more (tonight's 12); T2 has no
remedy measure and is read for the record -- and its calibration-free side gain over tonight's candidate is not below
zero by more than one jackknife error. (iii) Among the trials that worked, the largest calibration-free gain; within one
error of each other, T1. (iv) The unremedied candidate is pasted as it is if no trial meets (ii), or if the coordinator
rules the per-phase scale move acceptable, named then in the SPRT's pre-registration as a known risk beside DEC-371 (9).

### Question 6: the three script items (`S126_phase3_smoke.txt`)

1. `S126_sprt.sh` line 3: 1131 columns (DEC-376 (1)).
2. `S126_refit.sh pre_check` runs `adocs/data/S126_audit_check.py` on the audit's report and requires its pass; smoked on
   a copy of `.tuning/s126/pre` (`S126-PRECHECK-DONE`) and on one with the report's free-set line edited and its stored
   `check.txt` still saying pass (refused by name).
3. `S126_sprt.sh` refuses unless the pinned candidate is the one the fit's `candidate.txt` names, `fit.done` records that
   `candidate.txt`, and the fit's sibling `guard/reading.txt` says `guard: pass` or `guard/ruling.txt` rules on it:
   first line `S126-GUARD-RULED DEC-<nnn>` (a heading `adocs/decisions.md` holds), and a line `reading <sha256 of
   guard/reading.txt>`. Smoked on a pinned scratch copy, `DRY=1`: no fit.done, a stopped guard without a ruling, a
   ruling on DEC-999, a ruling on another reading and a `candidate.txt` changed after `fit.done` each refused by name; a
   correct ruling and a passing reading each past the check to the next.

Also, found here and fixed: `S126_refit.py fit-read` printed the blended target's error as `validation` under a trial's
`--lambda`; it prints the result's (`wdl`) pair too, unchanged at lambda 0. And `pre_check`'s tie clause compares the tie
list byte for byte with a fresh run whose header names the report's path, so a copied `PRE_OUT` never passes it (the
smoke edited the copies' header lines); harmless in place, a note for anyone smoking a copy.

### Not established

What the tilt or the thin cells do in play (the SPRT's); whether a K by phase leaves the shape gain intact (T1); whether
the recurring rows' high gain is the rescale or the positions; the trajectory between the start and epoch 4000 (no
vector kept); a full Hessian's small eigenvalues beyond the mg/eg pairs (the reader reads each pair's cosine, not the
spectrum); `--lambda`'s effect on the tilt (T2). The uniform-mean piece values are one weighting of several; the slopes
by phase bucket are the model-free reading.
