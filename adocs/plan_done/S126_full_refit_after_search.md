id:         S126
goal:       every constant in the evaluation is refitted once the search that consumes them has stopped moving
accepts:    a fit over the corpus S082 and S083 produce, with the held-out figure from the by-game splitter S066 fixed; the emitted table carries the provenance stamp S077 added; an SPRT of the whole refit against the incumbent, recorded whatever it comes back as -- S065 is the precedent and it moved 827 constants in one verdict; **early stopping is on the held-out split and not on training loss**, because the documented overfitting signature is loss still falling while strength falls; any parameter group the fit drives to zero is reported as a corpus finding rather than shipped silently as zero, which is the S100 lesson applied forward
touches:    tools/tuner.cpp, tools/tuner_trace.hpp, tests/test_tuner_gradient.cpp, src/evaluation.cpp weights, src/eval_tables.hpp; phase 1 (2026-12-01, no src/): tools/tuner_groups.hpp, tools/tuner_optimiser.hpp, tools/tuner.cpp, tools/feature_audit.cpp, tests/test_tuner_groups.cpp, tests/test_tuner_gradient.cpp, .tuning/verify_fit.py, DEV_MANUAL.md, adocs/data/S126_phase1_plants.{sh,patch,txt}, adocs/data/S126_audit_check.py, adocs/data/S126_audit_free.txt, adocs/data/S126_k_head.log, adocs/data/S126_verify_fit_check.txt, adocs/data/README.md, this file; phase 2 (2026-12-01, no src/): tools/tuner_groups.hpp, tests/test_tuner_groups.cpp, tests/test_tuner_gradient.cpp, DEV_MANUAL.md, adocs/data/S126_refit.{sh,py}, adocs/data/S126_filter.{py,txt}, adocs/data/S126_ties.{py,txt}, adocs/data/S126_ks_r2.{cpp,txt}, adocs/data/S126_sprt.sh, adocs/data/S126_phase2_plants.{patch,txt}, adocs/data/S126_sample_smoke.txt, adocs/data/S126_phase2_smoke.txt, adocs/data/S126_audit_filtered.txt, adocs/data/S126_k_filtered.log, adocs/data/README.md, this file; widened 2026-12-01 by DEC-371's consequences (S344): adocs/data/, tests/, src/search_params.hpp, MANUAL.md; phase 3 (2026-12-01, no src/, no fit): adocs/data/S126_phase3.py, adocs/data/S126_phase3_columns.py, adocs/data/S126_phase3_rows.cpp, adocs/data/S126_phase3_adam.cpp, adocs/data/S126_phase3_{guard,scale,counterfactuals,movers,adam,smoke}.txt, adocs/data/S126_refit.{sh,py}, adocs/data/S126_sprt.sh, DEV_MANUAL.md, adocs/data/README.md, this file; phase 5 (2026-12-01, no src/, no fit, no label written): adocs/data/S126_phase5.py, adocs/data/S126_phase5_fit.py, adocs/data/S126_phase5_{games,fit}.txt, adocs/data/README.md, this file; restart (2026-12-03, no src/, no fit): adocs/data/S126_l2_filter.{py,txt}, adocs/data/S126_l2_sample.py, adocs/data/S126_l2_audit.txt, adocs/data/S126_l2_k.log, adocs/data/S126_l2_mopup.txt, adocs/data/S126_refit.sh, adocs/data/README.md, DEV_MANUAL.md, this file; 2026-12-04: adocs/data/S126_sprt.sh, adocs/data/S126_sprt_amend_smoke.txt; the landing by route 4 (2026-12-11): src/eval_tables.hpp, src/evaluation.cpp, src/search_params.hpp (the played diff's bytes), tests/ (the goldens and the fixture's two pairs), adocs/data/S126_*, adocs/data/S102_coverage_rows.cpp, adocs/data/S124_coverage_rows.cpp, adocs/data/S170_cases.tsv, adocs/data/README.md, adocs/plan_todo/S399_tuner_split_reads_the_game_id.md, DEV_MANUAL.md, MANUAL.md, this file; the close's pre-registration (2026-12-11, no src/, no run but `inputs`): adocs/data/S126_close_readings.sh, adocs/data/README.md, this file; the close's readings (2026-12-11, no src/, no run): adocs/data/S126_close_short.log, adocs/data/S126_close_density.log, adocs/data/S126_movement.txt, adocs/data/README.md, adocs/data/S385_provenance.py, DEV_MANUAL.md, MANUAL.md, this file; the comment commit (2026-12-11, comment only): src/eval_tables.hpp, adocs/data/S423_findings.py, adocs/data/S423_findings.txt, adocs/data/README.md, adocs/plan_todo/S386_code_clean_up_before_the_version.md; the close (2026-12-12, no src/): adocs/audit/2026-09-10_adversarial.md and adocs/audit/2026-12-01_plan_adversarial.md (one Status line each), adocs/data/S358_hold.tsv, adocs/plan_todo/S386_code_clean_up_before_the_version.md and adocs/plan_todo/S444_refactor_evaluation_comments_dead_code.md (one dated amendment each), this file
excludes:   adding or changing any term, which is what every step above this did
decisions:  DEC-084, DEC-041, DEC-258, DEC-259, DEC-349, DEC-364, DEC-365, DEC-367, DEC-371, DEC-372, DEC-373, DEC-374, DEC-376
closes:     2026-09-10_adversarial-F24, 2026-12-01_plan_adversarial-F04
blocks:
paused_by:
author:     the coordinator; phase 0 (research pass) by an Opus 5.5 subagent, briefed by the coordinator, 2026-12-01; phase 1 (the levels' hold, its audit reading, its tests, the verifier) by an Opus 5.5 subagent, briefed by the coordinator, 2026-12-01; phase 2 (the guard games' stage, the filter, the readings before the fit, the fit's, guard's and SPRT's scripts) by an Opus 5.5 subagent, briefed by the coordinator, 2026-12-01; phase 3 (the reading of the fit's two stops, the trial stage, three script items) by an Opus 5.5 subagent, briefed by the coordinator, 2026-12-01; phase 5 (the labels: the corpus's results against the harness's adjudication and the tablebase, read by measurement) by an Opus 5.5 subagent, briefed by the coordinator, 2026-12-01; restart (the L2 filter, the readings before the fit on it, r2 verified) by an Opus 5.5 subagent, briefed by the coordinator, 2026-12-03; the landing's preparation by an Opus 5.5 subagent, briefed by the coordinator, 2026-12-05; the landing by route 4 by an Opus 5.5 subagent, briefed by the coordinator, 2026-12-10; the close's readings recorded, the comment's correction and the close by an Opus 5.5 subagent, briefed by the coordinator, 2026-12-11 and 2026-12-12
done:       2026-12-12 -- H1 at 8+0.08 (742 games, 2026-12-05, adocs/data/S126_sprt.log), landed byte for byte by route 4 in d011b158 (bench 4299093, src/ da365d56 as played; DEC-406); boundary on 0dca1a57: far 355.35 +/- 19.82 below S199's band, near 66.46 +/- 11.67 below its band in the same form (DEC-423), 32+0.32/8+0.08 nElo 1.083 +/- 0.044, estimates (DEC-108, DEC-202 (3)); DEC-371's six readings by adocs/data/S126_close_readings.sh on 2b1d30a2 after their pre-registration, recorded in e1087601 ("The readings at the close, taken 2026-12-11"; consoles adocs/data/S126_close_short.log and adocs/data/S126_close_density.log): k K_cand 1.3076 (1.3083 reproduced, scale ratio 1.0005), exact 0.079375 at the engine's own constants (start 0.081200), audit pass (rank 1084, nullity 47), collinear C2 not at flat gain (+2.89 errors) by the pre-registered rule (the queen's three read flat: C3 collapses them alone, C1 holds them with the queen's 21 to 24, both deciding nothing), movement 43 groups 0 zeroed 0 frozen moved (adocs/data/S126_movement.txt), these five not a finding; density d +0.00074526 +/- 0.00010566 by game over 11548 games against m 0.000082 (the full-density fit 0.078629 against T0's 0.079375 on the early stop's file, patience at best epoch 4400), a finding under DEC-371 (1), ruled by DEC-444: the landed refit stays as played and S126 closes on it, the finding is filed as S457 and not started, whether it is played before the release is the owner's under DEC-392 (1) and DEC-394 (4), and until he rules it is carried out of phase one by name (DEC-394); K per phase copied from the selection's scale.txt; the comment above the piece-square tables corrected in f527d633, comment text only (object identity 21 of 21 objects in each build, bench 4299093 in both, search_bench.py identical to the parent at depths 9 to 12; S423's E10 dropped by its script's own rule, S423_findings.py --rev HEAD rows 101 missing 0; S386's count amended); TESTS: tools/gate.sh exit 0 on e1087601 and on f527d633, 107 of 107 fast tests in both builds each, none skipped, the format check in it; second tier: the landing's record (Debug self-play 8 games at 4+0.04, Assertion 0, on the played src/; gate_extra 6 of 6 on the landing's tree; M06a and six mutants killed), and the close's two commits touch no code (e1087601 no src/, f527d633 comment text with the objects identical), so no new run is owed; DOCS: DEV_MANUAL.md (two stale sentences) and MANUAL.md (one) corrected in e1087601, and both read again at the close by the three searches recorded in "Closed", nothing further owed, the provenance record's row for src/eval_tables.hpp brought to T0's fit; the archives chesso_S126_boundary_2026-12-11.tar.xz (sha256 47a1fcab...) and chesso_S126_close_2026-12-11.tar.xz (e73983d4...) in the owner's archive, each verified by sha256sum -c; adocs/data/S358_hold.tsv's rows s126, coord/S126 and coord/S351 brought to the close, s126 held whole while S457 is open: DEC-444 (5) keeps the density stage's outputs (close/density/) and S457's step file reads l2/corpus/, l2/fit/ and l2/pre/; F24 and plan_adversarial-F04 closed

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

## Phase 4, 2026-12-01: the paste, stopped at three static_asserts

Written in `../chesso-s126p` at `97d86ff` by an Opus 5.5 subagent on the coordinator's brief. No suite, `gate_extra`,
self-play, reading or match ran: the pasted tree does not compile. Evidence `adocs/data/S126_paste_headroom.txt`;
scratch `.tuning/coord/S126/phase4/`. No constant was edited, clipped or re-anchored (DEC-084).

**The paste.** The candidate's digests read as `candidate.txt` records them (`fit.hpp` `418c9103...`, `fit.vector`
`0f57f9aa...`, `candidate.txt` the one `fit.done` names). `.tuning/apply_fit.py` placed 5 defines, 2 tables, 71 arrays and
2 scalars; clang-format-22 over `src/eval_tables.hpp` and `src/evaluation.cpp`; `LAZY_EVAL_MARGIN` 275 -> 325 and
`CorrHistMax`'s top 84 -> 96 (DEC-307 (2)) in `src/search_params.hpp`. `.tuning/verify_fit.py`: 1214 of 1214 identical;
`S126_refit.py paste-check`: every emitted value the tree's, the frozen groups REF's.

**The stop.** Both builds fail on the same three asserts of `src/evaluation.cpp`, and on nothing else:
- `stage_one_bound <= 32767`, reading 41756 (the middlegame half; HEAD 24317). Of the 17439 more: the passers' king
  distances +7770 (210 times the largest own plus enemy weight, `passed_king_own_mg` -41 against 7), `passed_pawn_mg[4]`
  243 against 38 +6150 (30 times), the pieces' table spread +1320 (the queen's g2 577), placement +1152, the rest +1047;
  the endgame half 25230.
- `stage_one_with_mopup <= 32767`, the same 41756 (mop-up at 0).
- mobility's packed sum with the threats, 52039 (HEAD 6584): 32 times the largest mobility cell, the queen's 25 to 27 at
  1502 (48064 alone), against 119 at HEAD.
The screens' `headroom` readers agree with the compiler figure for figure (S125's and S101's); king safety's packed sum
(24670) and the curve's reach (19374, of 46340) pass. Round 1's vector fails the same two (41926, 48822). Centring the
mobility rows along their level directions would bring the mobility bound under (32 x 685 + 3975) and raise stage one's
to 52526, the queen's squares taking the shift (read, deciding nothing). Each assert's own comment and the screens'
pre-registrations since S101 say a fit past it "is not clipped and not pasted: the coordinator's (DEC-084)".

**Findings beside the stop.**
1. `adocs/data/S126_refit.sh`'s `fit` stage reads no headroom. S101's, S123's and S125's screens each refused a fit past
   its assert before a paste; the refit freed all three families at once and no stage read the asserts.
2. `adocs/data/S126_sprt.sh`'s guard on `src/search_params.hpp` exempts `//` lines and blank lines only, so an edit to a
   `/* */` comment line inside the X-macro, where every pawn sentence sits ("84 since S083's refit", lines about 254,
   423, 468, 673, 954, 1044), is refused as a row change, though its header says "outside comments". As written, a paste
   that restates the pawn sentences cannot be played.

**What a later paste can reuse.** The owner's stops at HEAD (item 1 of the brief): `EXACT_FLOOR` 157 (HEAD's ends 166 and
156, S122), `MATE_IN_THREE_FLOOR` 11 (12 and 11), `short_line_ceiling` 2, 13, 4, 1, 3, 3, `test_tuner_gradient`'s 1e-6.
The harness has not moved since 2026-11-12's A/A (`adocs/data/S124_aa_20261112.txt`): kernel 7.2.15 then and now, fastchess
alpha 1.8.1 20260720-daa3ea2, `noob_3moves.epd` sha256 `2011193b...`, `fastchess.sh` last changed 2026-11-02 and
`tools/forfeit_report.py` not since; the governor reads `powersave`, unrecorded in that A/A's file, whose 2063 games an hour
match the `powersave` rate (2110) and not `performance`'s (2277), inferred. So no A/A is owed on today's machine. The open
DEC-171 fillers at `97d86ff` (`plan.md`'s Open list): S364, S356, S348, S350, S351, S354, S353, S355, S357, S359, S365,
S366. `S126_sprt.sh` is left unpinned: its candidate, the fit's tuner and the commit it was built at depend on the ruling.

### DEC-380, applied: the paste out, what the engine can hold checked, the SPRT's guard made precise

The coordinator recorded the stop as DEC-380: what the engine can hold is part of the fit; nothing is clipped, the
packed halves are not widened, the proofs are not rewritten to admit the candidate, and the next candidates come from
trial fits. Applied here while the trial `lambda_half` held the machine (everything at `nice -n 19`, two threads at most,
no engine build, no suite):

1. **The paste is out of the tree.** `src/` is `97d86ff`'s byte for byte (`git restore --staged --worktree -- src/`).
   The three pasted files are kept as evidence in `.tuning/coord/S126/phase4/pasted_src/` with their sha256
   (`eval_tables.hpp` `69d41600...`, `evaluation.cpp` `de31a52a...`, `search_params.hpp` `04514bb9...`, in its
   `SHA256SUMS`) and their diff against `97d86ff`, `pasted_src.diff` (`7b5383af...`).
2. **Finding 1: `adocs/data/S126_refit.sh feasible <candidate>`** and the `fit` stage calls it (DEV_MANUAL.md, "S126's
   refit, stage by stage"). The eight `static_assert`s whose truth a weight moves are `psqt_fits_packed`
   (`src/eval_tables.hpp`), and in `src/evaluation.cpp` `stage_one_bound`, `stage_one_with_mopup`, the scale factors'
   range, the factor's int32 numerator, mobility's packed sum with the threats, king safety's packed sum and the
   curve's reach; every other `static_assert` in `src/`, `tools/` and `tests/` reads a width or a layout, which a paste
   does not move. The screens' readers, run as they stand, cover four: S101's (mobility with the threats), S123's and
   S125's (stage one, S125's the whole of it but S102's outposts and space, zero while frozen) and S122's (king safety
   and the curve). They miss `psqt_fits_packed`, the factors' range, mop-up's share, the numerator and the outpost and
   space terms. The cheapest sound check for those, and for all eight, is the compiler's: `src/evaluation.cpp` with
   the candidate applied to HEAD's `src/`, `-fsyntax-only` in the four configurations the build compiles it in, about a
   second each. `S126_refit.py bounds` writes all eight out by array; the readers, the reading and the compiler must
   agree or the check fails as broken. `fit` refuses to start unless the check passes HEAD's constants, and stops a
   candidate past a proof with `S126-FIT-STOPPED the engine cannot hold the candidate: ...`, no `candidate.txt`, no
   `fit.done`. Smoked (`adocs/data/S126_phase4_smoke.txt`): HEAD's constants pass (stage one 27929, the eg half, 24317
   the mg; mobility 7521, 6584 the mg half); tonight's candidate stops on stage one 41756 and mobility 52039; round 1's
   on 41926 and 48822; four planted compilers each fail the check by name; the slice's fit passes through it to
   `S126-FIT-DONE`, and with the check planted on tonight's header stops with neither file written.
3. **Finding 2: `adocs/data/S126_sprt.sh`'s guard on `src/search_params.hpp`** is now `S126_refit.py params-check`:
   the file read as C++ tokens, the code REF's but LazyEvalMargin's default and CorrHistMax's top, which must equal
   the tree's `PAWN` (DEC-307 (2)); the comments paired with REF's one for one, a changed one only a block comment of
   `CHESSO_SEARCH_PARAMS(X)` whose every changed sentence names the pawn. Smoked: the red paste with two pawn
   sentences restated passes; a value elsewhere changed, a value and a comment changed on one line (added, and
   joined onto an existing comment's line), a sentence naming no pawn, a top off `PAWN` and a `//` comment outside the
   macro are each refused. `S126_sprt.sh` itself was not run past its pins: no pasted tree stands to take it there.

### DEC-380's readings, and the guard bound to its candidate

Items 4 to 6 of the coordinator's brief, the same evening, the trial still holding the machine (all at `nice -n 19`,
two threads at most, no engine build). Nothing here changes a proof, a constant or the corpus.

4. **How the three bounds are formed, and a tighter one** (`adocs/data/S126_paste_proofs.txt`, a lead and not built).
   Each assert bounds every partial sum of an int32 packed pair, the endgame half high, so a partial past 32767 is
   wrong or overflows. `stage_one_bound` is `board->psqt` (kept by make_move's hooks) plus the pawn entry and the
   outside pawn terms, all White's less Black's; mobility is White's knights to queens adding one cell each, then
   Black's subtracting, the threats a second accumulator added last. The engine's `load_FEN` accepts 15 pawns or 15
   queens a side and refuses a seventeenth man and a back-rank pawn; python-chess counts 8 pawns and 16 men a side
   legal, a square distance at most 7 and a lone queen's 27 squares, and does not check promotions (nine queens beside
   six pawns read valid). Two slacks a sound proof can drop over the boards `load_FEN` accepts: the sign (each side's
   men add one cell of a half, so N x (highest or 0 - lowest or 0), `pawn_cells_reach()`'s form, in place of 2 x N x
   the largest magnitude, and for mobility 15 men a side over one half's cells in place of 32 x the largest of either
   half) and one man a square (the fifteen largest per-square maxima over the five tables in place of 15 x the one
   largest entry). With both, stage one reads 18913 at HEAD and 31046 at tonight's candidate, mobility 6353 and 26505,
   all under 32767 (the source proves 27929, 41756, 7521, 52039). A third, a `load_FEN` refusal of a ninth pawn, is a
   UCI-surface change: 14524 and 22016. The source change each needs is listed there; no line that runs would move.
5. **The shares and the uniform factor** (`adocs/data/S126_paste_headroom_shares.txt`, `S126_refit.py shares`):
   every term of the three bounds at HEAD and the candidate, its share and its room alone. From HEAD's magnitudes a
   uniform growth of **1.173** keeps every bound, set by stage one's endgame half (27929); mobility alone allows
   4.357, king safety's packed sum 1.333. Stage one's middlegame half went 24317 -> 41756 mostly by
   `passed_king_own_mg` (7 -> 41, room alone 47), `passed_pawn_mg` (38 -> 243, room 319) and
   the five piece tables' spread (670 -> 758, room 1233); mobility 7521 -> 52039 by the queen's cells 25 to 27 (119 -> 1502, room 937).
6. **The guard bound to its candidate** (phase 3's fast check). `S126_refit.sh guard` writes `FIT_OUT/guard`, a trial's
   with the trial, refuses a `GUARD_OUT` elsewhere and a candidate `feasible` does not pass, reads DEC-379 (1)'s
   population on all three sets -- rows not on a training position, the fixed set through the same `sample-prep`
   against the corpus alone -- states it in the reading's header with each set's kept rows, and prints the every-row
   figures beneath as deciding nothing; `reading.txt` names the candidate by the header's and `candidate.txt`'s
   sha256. `S126_sprt.sh` reads the pinned fit's own guard, requires the reading to name the pinned candidate, a
   ruling to name it too and to cite a decision tagged `s126` and `guard`, and compares directories after
   `realpath`, as `S126_refit.sh` now does for a trial's `FIT_OUT` against `MAIN_FIT` and for `SMOKE`'s directories.
   The main fit's first reading was first read on its old form for the main fit's candidate; the fast check below
   removed that branch. Smoked (`adocs/data/S126_phase4_smoke.txt` blocks 5 and 6): the guard on the slice fit to its
   expected stop with the new header and both populations; a trial without a guard, another candidate's reading, a
   ruling by an untagged decision and a ruling without the candidate refused; its own ruled reading and its own
   passing reading past the check (and, before the fast check, the main fit's old reading).

### Phase 4's fast check, fixed

The fast check over the diff `7b37781e...` found the `feasible` stage, the guard's sets, `params-check` and the shares
sound, and three things to fix, each verified first and fixed in this worktree (`src/` is `97d86ff`'s throughout):

1. **Medium: `S126_sprt.sh` did not hold the code of the two evaluation files to REF.** `paste-check` reads the values
   of the arrays the candidate emits, so a code edit (a relaxed `static_assert`, a widened pack, any logic) or a
   constant the tuner does not emit (`piece_placement_reach`, `outpost_reach`, `space_reach`, mop-up's reach, the
   curve's `most`) passed it, and its docstring said otherwise. `S126_refit.py src-check` now takes REF's `src/` by
   `git archive` into scratch, applies the pinned candidate there with REF's own `.tuning/apply_fit.py`, and compares
   the tree's `src/eval_tables.hpp` and `src/evaluation.cpp` with that through the same token reader as
   `params-check`: code tokens one for one, the comments' words in order, clang-format's layout aside. **A paste
   differs from that in nothing**: a comment that states a pasted value stays as REF wrote it, a dated record.
   `S126_sprt.sh` runs it after `paste-check`, before the build; `paste-check`'s docstring says what it reads.
   Smoked (`adocs/data/S126_phase4_smoke.txt` blocks 7 and 8) on a paste of the lambda_half trial's candidate: the
   plain and the formatted paste pass, and a comment re-wrapped over two lines passes; a `static_assert`'s limit
   raised, `piece_placement_reach`'s 15 lowered to 14 and one comment word changed are each refused, alone and
   through `S126_sprt.sh` (DRY, a `cmake` shim in place of the build), where the plain paste passes every check to
   the build.
2. **Low: the legacy branch is deleted.** It read the main fit's first reading for whatever `.tuning/s126/fit` held,
   bound to a directory and not to a candidate. That reading belongs to `418c9103...` alone, which cannot be built
   and will not be played (DEC-380 (1)); it stays a file under `.tuning/s126/guard/` and a record here. The main
   fit's candidate pinned now is refused, its fit having no guard of its own.
3. **Low: (b) of the tighter-proof lead read the pawn's back-rank cells out.** `board->psqt` passes through a pawn on
   the eighth rank during a promotion (`make_move_impl` moves the pawn before removing it; the undo puts it back on
   the promotion square), so those cells belong in the per-square maxima. `tight` now reads them and counts them: 0
   of 32 nonzero at HEAD and at tonight's candidate (and at the trial), and every figure it prints is unchanged.
   `adocs/data/S126_paste_proofs.txt` says a proof from this lead must read them or assert them zero.

## Phase 5, 2026-12-01: the labels, read by measurement

Written in `../chesso-s126l` at `97d86ff` by an Opus 5.5 subagent on the coordinator's brief, while trial fits held the
machine (nice 19, at most two processes). No fit, no `datagen`, no match; no label written into any corpus; nothing written
under `.tuning/s122/` or `.tuning/s126/`. Instruments: `adocs/data/S126_phase5.py` (`probe`, `games`, `rows`, `read`,
`compare`) and `adocs/data/S126_phase5_fit.py`, which reuses phase 3's `--rows` files, `S126_phase3.py`'s buckets and
`S126_refit.py`'s `gain_of`; the Syzygy 3-4-5 tables through python-chess as a measuring tool (the CHESS rule), never a
label. Every input's sha256 matches the digest its own preparation recorded. Readings: `adocs/data/S126_phase5_games.txt`
(items 1 to 3) and `adocs/data/S126_phase5_fit.txt` (items 4 and 6); scratch `.tuning/coord/S126/phase5/` (554 MB). Label
a of the fit reader reproduces phase 3's training, fixed-set and prepared-sample gains to the last digit. No position was
judged by the agent.

Sets: **pool**, S122's corpus, 150000 games of `7fe9f89` (its root view: every searched ply's position and score but the
in-check and mate-found ones); **side**, S122's side sample, 12000 games of `7fe9f89`; **guard**, HEAD's guard games, 12000
of `f7c703f` (bench 4707943). The last two have only a qs view; the method that reads them, run on the fixed set's 12000
pool games through their qs rows, gives the same harness result as the root view on 11999 of 12000 (`compare`).

### The rules, written before any game was read (the header of `S126_phase5.py`)

**Rule H, the harness's own adjudication on a game's own records.** fastchess `daa3ea2`'s trackers, read from its own source at
that commit (its match header's resign and draw trackers and its match loop's adjudication): after each move the mover's own score
updates two counters; resignation, two-sided: |s| >= 400 adds one, else reset (the sign is not read: with one engine on
both sides, "both agree" is six consecutive plies at |s| >= 400, three by each side), and the last mover loses once the
counter is 6 and its own score is below zero; draw: reset when the move left the clock at 0, |s| <= 10 adds one, else reset,
a draw at 16 from fullmove 41. On a datagen game s at ply p is the row's root score turned to the side to move; checks run
before every later move, at the end ply only when the rules did not end the game there. A ply with no row (in check, mate
found, a refused leaf) is `hold` (neither adds nor resets; the reading), `low` (resets) or `high` (adds): the bounds.
**The grid**: the longest sign-agreeing run at T = 200, 300, 400, 600, 1000, 2000 cp, flagged at N = 6, 12, 20, 40 plies.
**The tables' verdict at the row's own clock**: W/L, won inside the fifty-move rule (`S124_tb_probe.py`'s `law_verdict`,
c + |dtz| + 1 <= 100); S/E, |wdl| 2 spoiled or at the rounding edge; D drawn. **The end**: lines from the last root row to
the end ply, read in the playing datagen's order (`s331` for `7fe9f89`'s runs, `s352` for HEAD's).

### Item 1: how the games end, and how many the harness would score differently

**Datagen's own resignation is not rare: it ended at least 40856 of the pool's 99994 decisive games** (a row at or one ply
before the end, so no mate; 27.2 % of all games) and at most 99578; only 416 are certainly mates (the rest, 58722, end with
the last plies unrecorded, a mate or the 2000 cp resignation, `MATE|RESIGN`). DEC-371 (8)'s "games adjudicated at 2000 cp,
uncounted" is now counted. Draws: repetition 20858 (+7663 a perpetual in check the rows cannot verify), insufficient material
11891, fifty moves 8689, the cap 397, stalemate 232, mixed 242, unresolved 34. Median length 128 plies.

| set | games, drawn | H scores differently: hold [low, high] | rows of the view | draw -> 1-0 / 0-1 | decisive -> draw | reversed |
|---|---|---|---|---|---|---|
| pool, root view, `7fe9f89` | 150000, 50006 | **5523, 3.68 %** [5203, 5631] | 1256311 of 18786043, 6.69 % | 3182 / 2175 | 77 | 89 |
| side, qs view, `7fe9f89` | 12000, 4001 | 432, 3.60 % [404, 446] | 98998 of 1495802 | 253 / 171 | 4 | 4 |
| guard, qs view, HEAD | 12000, 4066 | 450, 3.75 % [426, 459] | 101468 of 1509601 | 255 / 181 | 3 | 11 |

On the rows a fit reads: the training corpus, **4902 of 137618 games, 225439 of 6290136 rows (3.58 %)**; the fixed set 452
games, 100687 rows (7.27 %); the guard games' qs rows inside the band 100129 (7.21 %), the side sample's 97360 (7.08 %). So
**about one drawn game in nine (5357 of 50006, 10.71 %) is a game the harness would have scored won**, by a resignation a
median 111 plies before the recorded draw; they ended by the fifty-move clock 3827, insufficient material 750, repetition
438, the cap 176, stalemate 105; their last material KRvK 1582, KQvKR 591, KRBvKR 472, KBNvK 361, KRNvKR 239, KBPvK 209,
KRvKR 150. The reverse is small: 77 decisive games the draw rule would have stopped, 89 the resignation would have given to
the other side. The sign-agreeing grid at 400 cp and 6 plies flags 5448 drawn games (H 5357); at 600, 2901; at 1000, 269; at
2000, none (datagen resigns there); at 400 the flags fall slowly with N (4984 at 12 plies, 4114 at 40): these are long runs,
not blips.

### Item 2: the tables, as a measuring tool, against the results and against rule H

Rows of five men or fewer: the fixed set 9.02 % of rows, the training rows 4.61 %; no such row holds a castling right. Fixed
set: tables W/L in a drawn game 19809 rows, S/E in a drawn game 6793 (together the lead's 26602; **74.5 % winnable inside the
fifty-move rule from the row's own clock**), D in a drawn game 80437, W/L matching 16196, opposite 7. KRvK: 17533 rows, 8836
of them W/L in drawn games; KQvKR 4309, 2250; KBNvK 3095, 1685. The guard and side sets read the same shares.

**Cross-table, drawn games (pool):** 4023 reached a position the tables call won inside the fifty-move rule; **rule H
catches 3302 of them (82.1 %**; low 3232, high 3306), and in 3296 of those its winner is the tables' winning side. H also
flags 2055 drawn games that reach no such position. **From H's event on**, of the 5357 drawn games H scores won: the tables
call a root row won for H's winner in **3273 (61.1 %)**; **every table row drawn in 1614 (30.1 %)** -- KRBvKR 444, KRNvKR
228, KRvKR 141, KBPvK 120, KBPvKB 69, KNNvK 63: there the engine held 400 cp for six plies in an ending the tables call a
draw, and H's label would be the engine's own misjudgment; no table row in 464 (8.7 %, more than five men to the end).
Side: 304 reached, 250 caught; 249 / 139 / 36. Guard: 314 reached, 263 caught; 260 / 143 / 32. **A rule made of the
engine's own scores finds four in five of the games the tables find, and one in three of its own finds the tables contradict.**

### Item 3: the engine's conversion, at 100000 nodes a move (counts; the BUGS ruling is the coordinator's)

A game counts once per material at its first root row the tables call won inside the fifty-move rule at that row's clock
(winner first); not converted = drawn (no game was lost).

| material | pool, `7fe9f89` | side, `7fe9f89` | guard, HEAD |
|---|---|---|---|
| KRvK | 4835 games, **1450 drawn (30.0 %)** | 389, 111 (28.5 %) | 379, **104 (27.4 %)** |
| KQvK | 4166, 5 (0.1 %) | 333, 0 | 332, 0 |
| KBNvK | 419, 357 (85.2 %) | 32, 28 (87.5 %) | 34, 28 (82.4 %) |
| KBBvK | 134, 29 (21.6 %) | 6, 2 | 11, 3 |
| KRBvK / KRNvK | 1477, 99 (6.7 %) / 1250, 75 (6.0 %) | 119, 11 / 87, 2 | 121, 4 / 87, 5 |
| KQvKR | 1233, 617 (50.0 %) | 64, 50 (78.1 %) | 80, 56 (70.0 %) |
| KRPvKR | 4961, 1782 (35.9 %) | 273, 135 (49.5 %) | 281, 129 (45.9 %) |
| any, by the first such row | 35783 (23.9 % of games), 4023 drawn (11.2 %) | 2851, 304 (10.7 %) | 2814, 314 (11.2 %) |

KRvK's failures end by the fifty-move clock (1353 of 1450 in the pool), a mean 99 plies after entry at a clock of 0.1:
the engine had its 50 moves from a fresh clock and did not mate. HEAD and `7fe9f89` read alike. S124's P0, from zeroed-clock
starts at HEAD and the same budget, read KRvK 157 of 200 converted (DEC-365): the game records agree. In 2.7 % of all games
(4023 of 150000) a table win was reached and drawn. The harness never sees these: its 400 cp resignation scores them first.

### Item 4: what the results do to a fit (`S126_phase5_fit.txt`)

Labels, fixed first: (a) as recorded; (b) the games H scores differently left out; (c) H's result on every row of a game;
(c2) H's result and every row from H's event on left out (L4's population); (d) rows of five men or fewer left out; (tb)
**diagnostic, not a candidate label**: table rows labelled by the tables' verdict at their own clock. K of HEAD's scores
(phase 3's margin-325 rows), one K and per phase bucket (0-3 endgame, 8-11 middlegame shown); the candidate's gain over HEAD
by game, each vector at its own K, and at its own K per bucket (calibration-free). Fresh = guard + side raw rows pooled.

| label | training K (eg / mg) | training gain, one K / per bucket | fixed gain | fresh K guard (eg / mg) | fresh gain, one K / per bucket |
|---|---|---|---|---|---|
| a | 1.2266 (0.809 / 1.421) | +0.00161 / +0.00122 | +0.00286 / +0.00147 | 0.988 (0.432 / 1.255) | **+0.00268 / +0.00125** |
| b | 1.3112 (0.945 / 1.503) | +0.00117 / +0.00101 | +0.00182 / +0.00105 | 1.146 (0.700 / 1.387) | **+0.00159 / +0.00078** (59 % / 62 %) |
| c | 1.3321 (0.973 / 1.527) | +0.00097 / +0.00089 | +0.00127 / +0.00072 | 1.193 (0.775 / 1.440) | +0.00112 / +0.00053 (42 % / 43 %) |
| c2 | 1.3072 (0.808 / 1.511) | +0.00143 / +0.00118 | +0.00203 / +0.00108 | 1.152 (0.541 / 1.420) | +0.00184 / +0.00086 (69 % / 69 %) |
| d | 1.3117 (1.147 / 1.440) | +0.00079 / +0.00089 | +0.00127 / +0.00096 | 1.150 (0.796 / 1.287) | +0.00103 / +0.00070 (38 % / 56 %) |
| tb, diagnostic | 1.2367 (0.850 / 1.419) | +0.00141 / +0.00108 | +0.00228 / +0.00119 | 1.019 (0.565 / 1.253) | +0.00210 / +0.00096 |

Every gain stays positive by 4 errors or more. **About 40 % of the candidate's gain on fresh games (41 % at one K, 38 % per
bucket) is on the 3.7 % of games the harness would score differently**; at one K the drawn-games-scored-won rows, 7 % of the
held-out rows, carry 43 to 50 % of it (training: 3.5 % of rows, 32 %). **The endgame rescale's cause survives in part**: the
endgame K against the middlegame K is 0.34 on the fresh rows as labelled, 0.50 without H's games, 0.54 under H's results,
0.62 without the small endings, so a fit on any of these labels would still tilt, less. The rest of the tilt's demand is on
correct labels: at one K the rows the tables call drawn in drawn games carry 37 % (fixed) to 42 % (guard) of the gain, the
candidate scoring KRPvKR, KRBvKR, KRNvKR, KBPvKB draws nearer zero; rows of five men or fewer carry 57 % (fixed) to 63 %
(guard) of it, 52 % on the training rows (the lead's 65 % on the fixed set reads 57 % at each vector's own K here).

### Item 5: the options (DEC-265's form)

**Why a question:** the fit's labels are the recorded results; one in nine drawn games is one the measuring harness scores
won, and a third of those the tables call drawn. No recorded decision rules which wins; DEC-349 (5) and DEC-350 (9) rule out
only tablebase relabelling.

1. **L2, recommended: the games rule H scores differently leave every fit and every reading, whole.** Changes 3.58 % of the
   training rows (4902 games), no label. Tooling: a filter stage in DEC-373's form -- `S126_phase5.py games` over S122's
   root view gives the ids (5523; minutes), a script under `adocs/data/` writes the filtered corpus as a new file with the
   counts and the sha256 before and after; S122's files untouched. Risks: it also drops the 1614 games whose draw the tables
   support, so the fit no longer sees that a sustained 400 cp in KRBvKR or KRNvKR is a draw; it selects on the score
   trajectory, so K rises (fresh 0.99 to 1.15) and the remaining data says a 400 cp run always ends decisive -- exactly the
   harness's world. Leaves unmeasured: a fit on it (a trial, about 35 min, phase 3's inference), its play (the SPRT).
2. **L7, the durable answer: make the engine convert, then regenerate.** KRvK drawn from a won entry 27 to 30 %, KQvKR 50 to
   78 %, KBNvK 82 to 88 %, at both engines (item 3). Mop-up converts 759 -> 862 of P1's 984 starts and read zero in play
   under the harness (DEC-365); S129 is the tablebase feasibility. A corpus from an engine that converts has these games
   decisive under every reading. Cost: a measured search or evaluation change, an SPRT, about 20 h of datagen, about 12.5 GB
   against **8.0 GB free on `/` tonight**.
3. **L4: regenerate with datagen adjudicating as the harness.** `--resign-score 400 --resign-plies 6` exist (sign-agreeing,
   mates counted, every ply searched; the grid's 400/6 flags 5448 drawn games against H's 5357); the move-40 draw rule needs
   a new option and a test. About 20 h (shorter games, inferred) and the disk above. Its population is (c2): 69 % of the
   gain kept, the 30 % self-confirmation inherited, and no row past a resignation, so the evaluation is never fitted on a
   played-out ending.
4. **L1: rescore by rule H** (c): keeps every row, aligns the label with what the SPRT scores; but 1614 of the 5357 rescored
   draws become wins the tables contradict, the engine's own misjudgment as the target (`tools/tuner_target.hpp`'s fixed-point
   hazard). Lowest kept gain, 42 %.
5. **L3: rows of five men or fewer out** (d): 4.6 % of training rows, no outside data; removes the correct table-drawn rows
   too (41 % of the training gain), leaves the flagged games' larger-material rows drawn, and leaves the small endings the
   engine plays unfitted. Endgame K 0.62 of the middlegame's.
6. **L5, `--lambda`**: on H's rows the target's mean distance to H's result falls 0.50 -> 0.35 at lambda 0.5 (0.19 at 1),
   while every undisputed row moves 0.095 off its result; it treats the 1614 contradicted games alike. A global blend, not a
   remedy for these rows; T2 is its trial.
7. **L6, the tables' verdicts as labels: not proposed.** It would relabel 34616 training rows (0.55 %) and covers only
   positions of five men or fewer. It meets DEC-016 ("Tables are never copied ... No NNUE training data derived from another
   engine's evaluation or search, ever"), DEC-104 ("its own NNUE ... trained by this project on its own data"; "Nothing is
   copy-pasted from another open-source project"), AGENTS.md COPYING ("no NNUE training data derived from another engine's
   evaluation or search"), and DEC-349 (5) / DEC-350 (9) ("No fit replaces a label by a tablebase's"; "an owner question").
   The owner's, if anyone's.

**The rule, for L2, written before it is applied to anything.** For each game, from its rows (the root view where it exists,
else the qs view): s_p the root search score at ply p, White relative; rule H exactly as above (400 cp, six consecutive
plies two-sided by |s|, the last mover with a negative own score resigns; the draw from fullmove 41 after 16 plies at
|s| <= 10, reset at clock 0; a ply with no row neither adds nor resets). **A game leaves when H's result differs from its
recorded result; every row of it leaves, before and after H's event; no row of a kept game is touched.** The fixed set is
not touched as a file (DEC-373 (3)); its held-out readings are taken with the same games left out at read time (452 games,
100687 rows); whether early stopping reads a filtered copy is the coordinator's (it currently rewards the disputed rows).
**A guard on fresh games under L2**: DEC-379 (1)'s population (rows not on a training position) in every set, less each
set's games rule H scores differently (the guard and side games from their own qs rows), the recorded results of the rest,
each vector at its own K and its own K per phase bucket, condition 2's form. Today's candidate reads there, on the two
prepared samples pooled, +0.00074214 +/- 0.00006942 per bucket (10.7 errors), against the fixed set's +0.00104526 under the
same rule (every fixed-set row is off the training positions, phase 3's question 1).

### Item 6: the selection reading

Phase 3's rule (i) reads the prepared side sample with each vector at its own K per phase bucket. For the as-fitted candidate
against HEAD it reads +0.00122073; **without the 432 games rule H scores differently, +0.00086066 (70 %)**: 30 % of today's
reading pays for predicting the engine's own conversion failures. **Proposed: the same rows and calibration, less the games
rule H scores differently, results as recorded** (label b); (c2) printed beside, deciding nothing. On the prepared guard
games: +0.00104386 -> +0.00062458. A trial whose advantage over another lives on those games is then not rewarded for it.

### Not established

Why HEAD's evaluation holds 400 cp for six plies in endings the tables call drawn (KRBvKR, KRNvKR): a reading of the score's
terms, not done. The in-check plies' scores (no row): bounded by the low and high policies, 5203 to 5631 games. The
`MATE|RESIGN` split (58722 decisive games end on plies the records do not show). What the harness would have scored in games
whose disputed stretch has more than five men (464 of H's draws reach no table row). The recurrence lead ("rook against a
bare king, 18 % of recurring rows") was not re-derived. Anything in play: L2's fit and its SPRT are unmeasured. DEV_MANUAL.md
and MANUAL.md read: no command, option or output moves with this phase.

## Restart, 2026-12-03: the labels on DEC-381 (4)'s filter branch, and the readings before the fit

Written in `../chesso-s126r` at `f75e546` by an Opus 5.5 subagent on the coordinator's brief
(`.tuning/coord/S126/agent_brief_2026-12-03.md`), before the day's match, builds clean at `f75e546` (bench 4586026) in the
worktree. No fit, no `datagen`, no match. The coordinator's rulings r1 to r6, drafted before this section, are recorded as
**DEC-387** (below, "The rulings, and the work after them").

**r2, verified** (`adocs/data/S126_l2_mopup.txt`). The tuner starts mop-up at the compiled values, `--freeze mopup` holds them
and the header emits them; `feasible` applies the header over HEAD's `src/`, so `stage_one_with_mopup` reads stage one's
larger half plus 2364 (mop-up's middlegame reach; 288 in the endgame). HEAD's own constants: 27929, with mop-up 30293 of
32767. **The room stage one has is now 30403, not 32767**: the 2026-12-01 `--lambda 0.5` trial (32270) reads 34634 over with
mop-up at its shipped values, and passes only because its header, from a `97d86ff` tuner, carries mop-up at 0.

**1. The filter** (`adocs/data/S126_l2_filter.py`, the `l2` stage of `S126_refit.sh`; `adocs/data/S126_l2_filter.txt`). Rule H's
results from `S126_phase5.py games` as committed: over S122's root view in six lanes by game id (2 m 30 s), line for line phase
5's `pool.games` once sorted by game; over the side sample, byte for byte phase 5's `side.games`. Every count phase 5 recorded is
reproduced and checked by the script: pool 5523 of 150000 games; the training corpus 6290136 rows of 137618 games to **6064697
of 132716**, 225439 rows (3.58 %) of 4902 games, sha256 `8edc7167...`; the fixed set's qs view, not touched, read less 452
games as a new file of 1283495 rows (`bc41d9ae...`, 100687 rows, 7.27 %); the side sample's band rows 1375360 to 1278000
(`0da9de47...`, 432 games, 97360 rows). Disk 690 MB under `.tuning/s126/l2/corpus` (6.9 GB free after); about 10 s.

**2. The readings before the fit, on that corpus** (`adocs/data/S126_l2_audit.txt`, `adocs/data/S126_l2_k.log`): the audit
passes as DEC-376 (1) restates it, 1131 free, rank 1084, nullity 47 (32 dead, 7 gauges, 8 levels), the whole design 1166 of
1214; **K 1.3083** at HEAD's constants at 275 (1.2240 on DEC-373's corpus; phase 5's label b read 1.3112); start loss train
0.081926, held out (less H's games) 0.081219; the tie list the six shipped ties; the linear five's R^2 recorded (largest
0.9916, frozen, passes on the freeze). `S126_refit.sh precheck` passes all four on sha256 `8edc7167...`.

**Tooling.** `S126_refit.sh`: the `l2` stage; every stage after it reads and writes under `.tuning/s126/l2/` (`CORPUS_OUT`,
`PRE_OUT`, `MAIN_FIT`, `FIT_OUT`); `filter` writes `DEC373_OUT`; where the corpus's record names a `holdout`, `--holdout` is
that file and the fixed file is read beside it at the decided round (`gain_fixed_whole.txt`, deciding nothing; r3); the fit
writes `decided.txt` before the feasibility check and a trial may start from a main fit stopped by that check alone. Smoked on
a 150000-row slice under `.tuning/coord/S126/restart/smoke/`: the fit to `S126-FIT-DONE` with both fixed readings; a trial
from a fit stopped by feasibility starts at its decided margin; a trial from a fit stopped on its cap is refused.
The side sample's population for the selection read by hand that morning (rows not on a training position, less H's games:
1270756 rows of 11568 games) was removed with the hand-built reader once the `select` stage below took both over.

### The rulings, and the work after them (DEC-387, 2026-12-03)

The coordinator's rulings on the first hand-back, recorded as **DEC-387**: (1) the filter now, regeneration not part of S126
(DEC-381 (4) amended in its timing); (2) mop-up frozen at its shipped weights in every trial, the 2364 it takes of stage one
recorded; (3) early stopping on the fixed set less H's games, the new file, the fixed file's figure beside and deciding
nothing; (4) T0 (the fit as designed on these labels) and T1 (`--lambda 0.5`), no third lambda; both expected past the room,
so the order after them is fixed: S368 first (the proofs tightened to what a legal board can reach, every candidate's
`feasible` re-read against its room without a new fit), then K held per phase (DEC-379 (4)), then a constraint in the fit, and
no candidate scaled down by hand; (5) fresh guard games from today's HEAD at seeds [2027140000, 2027152000), played before T0
and unread until the chosen candidate's final guard, each set less its own H games; the 2026-12-01 sample bound to the first
candidate alone; (6) the SPRT's pre-registration names the scale by phase, the trial played and why the first candidate was
not, mop-up at both sides, the filtered labels, the fresh guard, every open finding by id and DEC-371 (10)'s A/A question.
Nothing of S126 or S368 that changes `src/` lands before S375's last run. Written under S375's machine rule (no compile, no
suite, no run above about 30 CPU-seconds in ten minutes): what follows is written, smoked on small data where the limit
allowed, and run nowhere else.

1. **The second sample** (`S126_refit.sh` `sample`): `SAMPLE_SEED` 2027140000, games [2027140000, 2027152000), workers
   [2027140000, 2027140012), into `.tuning/s126/l2/sample`; the first sample's [2027126000, 2027138000) stays reserved
   (`FIRST_SAMPLE_SEED`, beside its own log) and this one is reserved as DEC-376 (4) asks. Expected 1 h 47 m (the first
   sample's 6280 s at `f7c703f` over S369's 0.978 nodes a second since mop-up, inferred), ceiling 3 h 30 m. A narrow scan of
   every `.log` and `.txt` under `.tuning/` and `adocs/data/` for datagen settings lines (1.9 CPU-s) found nothing in the range;
   the `seeds` stage's full scan (every text file under 20 MB, 6.6 GB) waits for a free machine and runs inside `sample`
   before anything is written.
2. **The guard on these labels** (`guard`): on `l2`'s corpus it reads only the second sample (its `sample.txt` must name seed
   2027140000), passes the sample through rule H (`S126_phase5.py games --view qs --order s352`, an empty table cache: H reads
   no table) and `adocs/data/S126_l2_sample.py` (the H games out, by `S126_l2_filter.py`'s own functions), takes the side
   sample less H's games from the corpus's record and the fixed set less them as the holdout, then DEC-379 (1)'s population in
   each; the reading names the sample and the H counts. A fit the feasibility check alone stopped is read once the check passes
   it at the tree's HEAD (DEC-387 (4)), from its `decided.txt` (which now records K). **The selection** (`select`,
   `CANDIDATES=<dirs>`): DEC-380 (4) under DEC-381 (4), each candidate through `feasible` at HEAD, the ones it passes read on
   the side population by `S126_phase3_rows` (built by the stage against `TUNE_BUILD`) and `S126_phase3.py scale`, the largest
   gain with each vector at its own K per phase bucket chosen, every pair read against each other beside, deciding nothing; no
   candidate the engine holds is a stop. Smoked under `.tuning/coord/S126/restart/smoke/`, `FEASIBLE_CXX=/bin/true` to keep
   the compiler's 4 passes out of the CPU limit (`feasible` itself was smoked in the morning): the guard on a 150-game slice of
   the first sample relabelled seed 2027140000 for the smoke (H scores 5 of 150 differently; 14.7 CPU-s), through every set
   to its expected stop on a candidate equal to HEAD; the selection was not smoked then: it compiles its reader (`g++`), which S375's rule forbade. Smoked in the evening window (below).
3. **The two reader lines** of `S126_refit.py` that print "mop-up frozen at 0" were corrected and then taken back out: S368's
   accepts own `bounds`, `shares` and `tight`, and the finding went to it.
4. **K held per phase, written and not compiled**, as its own diff (`.tuning/coord/S126/k_per_phase/S126_k_per_phase.diff`),
   to land only if DEC-387 (4)'s order reaches it: `tools/tuner_trace.hpp` takes a K table (`k_table_t`, one K per phase 0
   to 24, the row's own) beside one K, the loss and the gradient written once over the row's K; `tools/tuner.cpp` reads
   every row through a table, one K being a table equal everywhere, and `--k-phase fit` (one K per bucket of four phases and
   24 alone, fit_k's search over each bucket's training rows at the start, against the result) or `--k-phase FILE` (25 `phase
   K` lines) holds one per phase; no emitted snippet moves. Three cases in `tests/test_tuner_gradient.cpp`, DEC-379 (4)'s:
   a table equal at every phase is the one K bit for bit (loss, gradient and a 200-epoch fit); the finite-difference
   gradient with a table that differs at every phase; labels planted at K 0.7 below phase 12 and 1.4 above tilt a fit at the
   one K fit_k finds (the endgame's |score| falls, the middlegame's rises) and leave a fit at the planted table bit for bit
   where it started. Unbuilt and unrun: every threshold in the third case is a prediction until it runs. Landing it: build
   both, the suite, and a three-epoch run on a slice with the old and the new tuner and no `--k-phase`, header and vector
   byte for byte alike (INV-6's form for a tool). The table at HEAD's constants is the `k` stage's command with
   `--k-phase fit`, its `fitted K per phase` line written to a file, and the trial `TRIAL=k_phase TRIAL_ARGS="--k-phase
   <file>"` from T0 (`--k-phase` is no frame option, so `trial_check` takes it).
5. **The game count** (132713 where the filter counts 132716; 137614 against 137618 on DEC-373's corpus): the tuner counts
   blocks, not games. `tools/tuner_split.hpp` `game_starts()` starts a block where the sampled ply does not rise and does not
   read the game id; two adjacent games merge where the next game's first sampled ply stands above the last one's, which that
   header documents as safe (a merged block stays on one side of a split). Counted by `awk` over the files: 3 such boundaries
   in the L2 corpus and 4 in DEC-373's, exactly the differences. Not a defect: under `--holdout` the blocks are not used
   (every corpus row trains) and the number is printed only; under the by-game split a merge coarsens the split and
   contaminates nothing. `S126_phase3_rows` and `margin_census` read the id as well and count games exactly.

**Evening, 2026-12-03, the compile window beside the guard sample** (the sample launched 17:21 by the coordinator from this
worktree; T0 and T1 his, after it). Nothing ran on real data but readings of headers.

- **`select` smoked** (`.tuning/coord/S126/restart/smoke/select`, `select2`): on the morning slice's two candidates equal to
  HEAD, `S126-SELECT-DONE` at a gain of 0 (22 CPU-s, 188 s on the shared machine); then on the slice's HEAD-equal trial and a
  copy of the 2026-12-01 `--lambda 0.5` trial (`lh_copy`, a smoke's stand-in: its header carries mop-up at 0), both read under
  S368's proofs: the trial +0.00064765 +/- 0.00052465 per bucket over 183 games, chosen; the pair's reading equal to it, as
  it must be against a HEAD-equal partner.
- **A tree for S368's proofs** (`.tuning/coord/S126/restart/s368_tree`, `s368_tree.txt`): `43bf0c5`'s `src`, `tools` and
  `adocs/data` readers, S368's diff (`3cafdc8f...`) to its `src/` and readers, `.tuning/apply_fit.py`; its own `git` and two
  commits. `43bf0c5` equals `77e5fe7`, S368's base, in every path `feasible` reads. A first `git apply` run from inside the
  main checkout's directory before `git init` applied nothing (git ignores paths outside its directory) and the main tree read
  clean after. Read there: HEAD's constants 18913; **the 2026-12-01 candidates with mop-up set to its shipped weights hold
  under S368's proofs** (main 418c9103: stage one 31046, mobility 26505; `--lambda 0.5`: 24458, 11456): S368's own window
  read those headers with the mop-up of zero they carry, and mop-up does not move its stage-one figure.
- **Hardening after reading the sibling studies' defects** (`S126_refit.sh`; `fit()`, `run_fit()`, `trial_check()`,
  `sample()` and `feasible_check()` byte for byte as before, checked by `diff`):
  1. `guard` on these labels refuses unless the selection's own record (`SELECT_OUT/select.txt`) names this fit as its
     choice: DEC-380 (4)'s and DEC-387 (5)'s "unread until the chosen candidate's final guard" was enforced nowhere;
  2. `guard` holds the sample's `games.tsv`, which rule H's pass reads, to the digest `sample.txt` records (only `pool.tsv`
     was held);
  3. `select` holds a finished fit's header and vector to `candidate.txt`'s digests, and records every candidate's two
     files' digests (a fit stopped by feasibility records none of its own);
  4. `select` refuses a rows file whose lines are not the population's rows (a write cut short read as whole);
  5. a feasibility check that breaks on one candidate no longer ends `select` before the rest are read: every candidate is
     read, and the stage then stops without a choice, naming the broken ones;
  6. `FEASIBLE_TREE` (default this checkout): the tree whose proofs `guard` and `select` read a candidate against, so both
     can read under S368's proofs before S368 lands; the fit's own check is untouched and reads this checkout. Both records
     name the tree and its commit.
  Smoked: `guard` refused a sample whose `sample.txt` names no games digest, refused a fit the selection did not choose, and
  on the chosen one ran to `S126-GUARD-DONE` under S368's proofs (H 5 of 150 games; 28.6 CPU-s).

**2026-12-04: the selection's refusal, the rebase onto S368, the two fits on the landed proofs.**

- **The refusal was the script's, not a missing stage.** The coordinator's `select` at 10:39 (`FEASIBLE_TREE` at S368's tree)
  ended in three seconds on "filter.txt names no side sample less H's games as it is". The side sample less H's games was
  written on 2026-12-03 at 08:17 by the `l2` stage (`side_qs_inside.tsv`, 1278000 rows, `0da9de47...`) and recorded on its
  `side` line; nothing more was ever to run. `guard` and `select` read its digest with a pattern that matched every line
  starting `side `, and the real record also holds `side games <S122's side games.tsv>, 12000 games, sha256 ...`: two digests,
  never equal to one file's. The smokes passed because their record was written by hand without that line. Red first: the
  morning smoke record with the real record's `side games` line added refused the same way. Fixed by `record_file`, which
  reads the one line of the full form `KEY <path>: <rows> rows, <games> games, sha256 <hex>` and refuses zero or two; then
  `select` and `guard` ran on that record to `S126-SELECT-DONE` and `S126-GUARD-DONE`. The `holdout` and `after` lines are
  read as before (one line each in every record, the fits ran on them). Nothing a fit or a recorded figure used is touched.
- **The rebase.** The worktree's diff equalled `S126_restart_3.diff` byte for byte; with the fix it was saved as
  `S126_restart_4.diff` (`6bae59b9...`), the new files copied aside, the tree restored, `git merge --ff-only 5c695bf`, and
  `git apply --3way` of the saved diff: no conflict, every added and removed line of it kept (compared sorted). No conflict
  in `adocs/data/S126_refit.py` because S126's diff holds no hunk of it since 2026-12-03 (the reader lines went to S368).
- **The two fits on the landed proofs** (`5c695bf`, `feasible` on this tree, no `FEASIBLE_TREE`): T0
  (`.tuning/s126/l2/fit/r2_m300/e20000`, margin 300) pass, stage one 29612, mobility 9220, king safety 24164, the curve
  11759; T1 (`.tuning/s126/l2/trial_lambda_half/r1_m300/e20000`, margin 300) pass, stage one 24079, mobility 7001, king
  safety 23458, the curve 10252 (`.tuning/s126/l2/{fit,trial_lambda_half}_feasible_landed.txt`): the figures read on
  S368's scratch tree, unchanged.
- **The TESTS command on the rebased tree** (both builds rebuilt here at `5c695bf` with this diff staged, so their stamps read `-dirty`; the worktree's `f75e546` builds are gone with it, and no stage reads them now): 75 of 75 in `build`, 75 of 75 in `build-tune`, the format check clean (`CLANG_FORMAT_MAJOR=22`), 2026-12-04 10:43 to 11:00 beside S379's six Stockfish workers (`.tuning/coord/S126/restart/suites_rebased.log`).

**2026-12-04, the SPRT script amended to the coordinator's rulings of the day** (`adocs/data/S126_sprt.sh`, recorded by
the coordinator with the pre-registration; the draft is `.tuning/coord/S126/prereg_draft.md`):
1. The candidate is the vector `select` names: the chosen fit's `decided.txt`, its decided header the pinned candidate, its
   `feasible.txt` ending on the check's stop at a commit whose `src/` is not REF's, `S126_refit.sh feasible` on it passing
   at REF, and its guard reading `guard: pass` under REF's proofs, on the sample of seed 2027140000, for the fit the named
   selection chose under REF's proofs. A fit stopped by REF's own proofs is refused; `fit.done` and `candidate.txt` are
   required only of a fit that finished.
2. REF's `src/` is `5c695bf`'s `src/` tree by tree id, and `5c695bf` is the one commit touching `src/` in
   `f75e546..5c695bf`; `CMakeLists.txt` and `cmake/` are `f75e546`'s. `tools/` is no longer compared (the tuner is held by
   its sha256; S379's `tools/error_profile.py` moved since): beyond the ruling's words, flagged for the coordinator.
3. The header names the labels and their counts, mop-up on both sides, the two trials and the one played (a marker until
   `select` names it), why the first candidate was not played, the fresh guard's seeds (its reading a marker), the scale by
   phase, every open finding by id at `f243861`, and the A/A question: the last A/A is S124's of 2026-11-12, nothing in the
   harness has moved since (S370 changed `rating.sh` alone; S371 has not landed), none is owed.
Read DRY (`adocs/data/S126_sprt_amend_smoke.txt`): the script as it was refused T0 at REF's `src/` and, with that line
planted out, at the missing `fit.done`, red; amended, T0 reaches the guard check (no reading yet), and nine planted copies
are each refused by the check that names them, the last passing every check of the fit and the guard and stopping at the
margin because this tree holds no paste.

**2026-12-04, S126_bind: the candidate bound to its selection and its guard reading** (the fast check over `fbae561`
found three ways a candidate could pass by text alone; none changes the day's readings). Red first, each
(`adocs/data/S126_sprt_amend_smoke.txt`): `S126_sprt.sh` let a finished fit of DEC-373's labels (2026-12-01's
`--lambda 0.5`, its tuner built at `97d86ff`) through with a forged pass and again with a ruling, and a clone of T0 under
`.tuning/coord` with a hand-written pass; `S126_refit.sh guard` read the second sample for a fit of DEC-373's labels,
for a fit a selection made elsewhere chose, and for two fits one after the other.
1. **`S126_sprt.sh` holds both ways a fit ends to one set of requirements** (chosen over refusing a finished fit outright:
   DEC-387 (4)'s later fallbacks fit under the landed proofs and would finish): the fit under `.tuning/s126/l2`, its
   `fit.txt` saying its tuner was built at `f75e546`, `feasible` at REF, `guard: pass` (the ruling branch is gone), the
   reading under REF's proofs on seed 2027140000, the selection `.tuning/s126/l2/select/select.txt` itself, choosing the
   fit, its `files` line carrying the candidate's sha256, and the sample's read record naming this fit alone with a `done`
   line carrying the reading's sha256.
2. **`guard`'s checks follow the sample**: a sample of seed 2027140000 is read on DEC-381 (4)'s labels only, for the fit
   `$TUNING/s126/l2/select/select.txt` chose, every fit of these labels among its candidates, its `files` line carrying the
   candidate's digests; `SAMPLE_OUT/reads.txt` is written by the stage (`read` before any set, `done` with the reading's
   sha256), another fit is refused and a re-read of the same fit, its output moved aside first, is stated in the reading.
   `guard-record` wrote the real record from T0's reading of 11:54 (sha256 `57e90da5...`) at 12:01:
   `.tuning/s126/l2/sample/reads.txt`, sha256 `f18c5f83...`.
3. The fixtures are in the session scratchpad, outside every accepted tree, each header marked; the morning's clones
   under `.tuning/coord/` are removed. The real T0, read DRY, passes every check of the fit and the guard and stops at
   the margin (no paste yet).

**2026-12-04, the paste chain for T0** (the coordinator's go of that day; the worktree on `20a120a`, `git apply -R
--check` of S126_bind's diff clean). T0's decided round pasted, `verify_fit.py` 1214 of 1214, `params-check`,
`paste-check` and `src-check` passing; bench 4586026 -> 4299093. Every golden the paste moves re-derived by its own script,
each run's output under `.tuning/coord/S126/restart/goldens/`, the readings in `adocs/data/S126_goldens.txt`; the S170
grid is `adocs/data/S126_sweep_s170.txt`. The owner's mate stops hold: `EXACT_FLOOR` 162 shipping against 157 (156
weakened), `MATE_IN_THREE_FLOOR` 12 against 11, no mate-carry ceiling rising. Read DRY with its bracketed lines filled
(`.tuning/coord/S126/restart/S126_sprt_fill.diff`), `S126_sprt.sh` passes every check and stops at the exec. Held for
rulings, each red and none a golden its script answers (`S126_goldens.txt` section 12): the gradient case's 1e-6 at
1132, 1.00456e-5, and the planted case's at 74, 1.293e-6 -- DEC-344 (9)'s owner's stop under DEC-361, the 1132 reading
following from S102's coverage program dropping its first pair; parameter 1163, the curve's endgame queen-attacker
weight, flat on the fixture; the threat_king plant's 32000 epochs, recovered at 96000 and 128000; and `test_s368_bounds`'
self-test, whose `between` plants need the tree's constants to pass the form before S368. M06a, the ply-2 clause's
mutant, survives that case on the paste and is still killed by the fast suite ("a root mated in two reports the mate
even where its node could pass", and `test_mate_carry`).

**2026-12-04, the coordinator's rulings on the paste chain (DEC-393).** (1) `test_tuner_gradient`'s 1e-6 recurrence
rides red in DEC-334's form, DEC-371 (9)'s own words: the SPRT plays the staged tree and the owner rules only on H1; the
fixture stays as its scripts re-derive it, the dropped pair not kept by hand. (2) Parameter 1163's flat gradient rides
with (1); on H1, before the landing, `S126_coverage_rows.cpp` in S121's rule, its block appended last. (3) The
threat_king plant runs 96000 epochs, the smallest measured green; the tolerance and the planted values do not move.
Read after it: under ctest's 60 s Release ceiling the threats entry then times out (60.06 s with S379's oracle on the
machine; 63 s standalone, 34 s at 32000), so it stays red in the Release build; moving threat_king into a family of its
own under the `slow` label, as S122 did for king_curve, or the entry's ctest TIMEOUT raised with the case kept under
`fast`, is the coordinator's at the landing, neither taken now; the measured times and each one's gate cost are in
`adocs/data/S126_goldens.txt` section 12 (381 s under gate_extra's sanitizer, where it passes).
(4) `test_s368_bounds` rides for the run and becomes S384, closed before an H1 lands. (5) M06a is a finding and not a
blocker: the fast suite still kills it; the ply-2 case must kill it again before an H1 lands, re-picked by its script.

**The owner's question on H1, DEC-265's form: the 1e-6 recurrence.**
*Why it is asked.* DEC-344 (9)'s stop (DEC-371 (9)): a recurrence on `test_tuner_gradient`'s 1e-6 under DEC-361's
per-column step is the owner's. On the re-derived fixture "gradient() is the derivative of the error it descends" reads
its worst relative error **1.00456e-5 at parameter 1132**, `ks_defenders_eg` (shipped 0, the screen's dropped
defenders), and "a planted error in the gradient reads red under the scaled step" reads its clean case **1.293e-6 at
74**, its smallest non-zero gradient (|g| 1.64e-9). On 20a120a's fixture with the paste the first read 1.37608e-7 at
877. Variants, each the case rebuilt on an export of the paste: with S102's first pair kept (`3KN2r/2PP4/8/2k5/8/8/8/8
b` and its mirror, which S102's program drops because the rows re-picked above it close outpost[3] and outpost[4]),
**8.39744e-7 at 74**; with S122's DEC-316 pair in place of S101's, **1.20731e-5 at 1132**. So the 1132 reading follows
from the fixture losing that pair, the class DEC-316 and DEC-361 name (a weight near stationary on the fixture), and no
script now picks rows for 1132. Nothing here reaches play: the cases test the tuner's gradient.
*What each answer implies.* (a) **A pair for 1132 by DEC-316's rule** (S101's `S101_gradient_rows.cpp` with TARGET
1132, written as a new script before it runs), appended after the coverage blocks: the fixture's goldens (`CLAMP_PUSH`,
the walk, `ADAGRAD_HOLD_STEP`, DEC-316's pair) re-run; about an hour of agent work and minutes of machine; risk, the
next refit moves another weight past the bound, the class returning as DEC-361 foresaw. (b) **DEC-361's B2**, the root
mean square scale, or another step: unbuilt, unmeasured here. (c) **Accept the reading** as the truncation term of a
near-stationary weight: a test left red, which the gate forbids; it would need the bound or the case changed, which is
relaxing a test. Recommended: (a), the answer DEC-316 and DEC-356 already gave the class, with 1163's coverage
(ruling 2) built in the same pass so the fixture moves once.

**2026-12-04, after `gate_extra`: M06a's direct guard and the mutation pass's second phase** (DEC-393 (5)). The ply-2
case re-picked by `adocs/data/S126_rfp_ply2.py`, S252's scratch profile tracked, over the 186 defender nodes of
`adocs/data/S145_mate_set.tsv`: 30 separate on the paste against M06a, one with S252's shape (the shipped build reporting
`mate -2` at every depth from 4 to 12, M06a at none), row 79's third defender node, `7K/5r2/5k2/8/8/p2p1p1p/P2P1P1P/4BRBR
w`, its row's next node the ply-2 node. `first_exact` 4 shipped, 0 under M06a; the case green shipped and red under M06a
at its `first_exact` clause, its two drives' preconditions holding; Stockfish reads the root `Mate(-2)` and the ply-2 node
`Mate(-1)`. The six mutants the re-mined rows were picked for -- B04, C02, C05, C07, R02, MW02 -- each die in the fast
suite on an export of the candidate, each in its row's own case (`adocs/data/S126_goldens.txt` sections 8 and 13). So
nothing of (5) is owed before an H1 beyond the record.

## The SPRT, 2026-12-05, and the landing

**The run: H1.** `adocs/data/S126_sprt.sh` from 11:21, the machine alone, 22 minutes
(`adocs/data/S126_sprt.log`, the console through `tools/trim_console.py --summary`, nothing omitted;
`adocs/data/S126_candidate.diff`, the run's `candidate.diff` byte for byte, blob `7e7549ac4688`):

```
SPRT | cand 162777c+7e7549ac4688 vs ref 162777c, 8+0.08, Hash=16, noob_3moves.epd, {0, 5} nElo
Elo | 81.53 +/- 19.41, nElo 109.03 +/- 25.00
LLR | 2.96 (-2.94, 2.94) -> H1
Games | N: 742 W: 309 L: 138 D: 295, Ptnml [13, 51, 123, 120, 64]
Wall | 0 h 22 m, 2023.6 games/h, forfeits 0
Log | adocs/data/S126_sprt.log
```

The stopping run's figure is upward-biased (DEC-063) and is not the effect; 742 games put a wide interval on it, and
it is no rating. **The three outcomes, answered.** *H1 accepted*, reached: at 8+0.08 the refit is accepted as gaining,
H1's 5 nElo preferred to H0's 0 at alpha = beta = 0.05; it lands byte for byte as played once DEC-393 (7)'s conditions
hold, which this section states one by one. *H0* and *no verdict*: not reached, so the estimate at 32+0.32 they
pre-register is not owed; DEC-202's 32+0.32 reading is taken at S126's close all the same, the coordinator's, because
the landing moves `LAZY_EVAL_MARGIN` in `src/search_params.hpp`.
**The abort rule** (the script's seven items): (1) no `SPRT-RUN-INVALID`, the log ends `SPRT-RUN-DONE`; (2)
`tools/forfeit_report.py --max-pct 1.0`: 0 forfeits in 745 games for each engine, 0.00 %; (3) the banner is the pin,
`candidate 162777c + uncommitted changes`, `diff ... blob 7e7549ac4688`, `reference 162777c`, 8+0.08, Hash 16,
concurrency 12 of 12; (4) DEC-363's bins (`adocs/data/S267_bins.py`): 3 bins, cand/ref -0.01 % over the run, sd 0.02 %,
none LOW or RATIO, `S267-BINS: STANDS`; (5) mains power, a hang or a reboot: none in the log, the machine's power not
read by this agent; (6) 22 minutes against the 40 h ceiling; (7) no owner's stop.
**Read beside the verdict, deciding nothing.** `adocs/data/S126_adjudication.txt` (`S124_adjudication.py` beside part
A's near-null baseline): resignations end 60.3 % of the games against part A's 51.7 %, the candidate's way in 310 of
449; the 207 games played out are all drawn. S083's Stockfish check of every adjudicated decisive game's last position
at depth 16 (`adocs/data/S126_adjud_check.txt`): 449 games, every one at depth 16, the oracle agreeing on the
winner in all 310 of the candidate's wins and all 139 of its losses, the winner's margin under 200 cp in 4 and 2.

**What the refit fitted, against the goal's words.** The goal says every constant in the evaluation is refitted. The
played fit refitted 1131 of the 1149 shipped constants: 1125 free columns and 6 tied to their anchors (`fit.log`: "6
cells tied", "1125 free"). It held 18 shipped constants frozen at their values, each by a ruling or by being
unread: mop-up's 6 (DEC-387 (2)), the linear five's 10 in both halves (DEC-376 (1)), and `ks_curve.defenders`' 2
(shipped 0, unread). The 65 columns that do not ship were frozen too. `tools/tuner_groups.hpp`'s own masks count
83 frozen and 1131 free of 1214.

**The landing's preparation, 2026-12-05, in `../chesso-s126r`** (an Opus 5.5 subagent, briefed by the coordinator; its
proofs in `.tuning/coord/S126/landing/S126_checks.txt`, its readings in `adocs/data/S126_goldens.txt` section 14), on
main's `f77fd16`:
1. **The rebase.** The staged diff saved first, its blob the run's `candidate.diff`'s, and applied with `git apply
   --3way --index`, clean. `src/` byte-identical to `candidate.diff`'s `src/` part (tree `da365d56`); bench 4299093 in
   Release and in the tune build.
2. **DEC-393 (4)**: `test_s368_bounds` green on the paste since S384.
3. **DEC-393 (2)**: `adocs/data/S126_coverage_rows.cpp`, S121's rule over the curve's 24 parameters: one need open on
   the 130 rows, parameter 1163; `all_test_fens()` closes none, S083's corpus closes it with one pair (phase 8), its
   block appended after S102's with its marker (DEC-316's pair for 1132 follows it since the landing); it reproduces,
   and so do the six programs before it, re-run in order. S124's and S102's exited 1 on their own FLAT clause, 1163 over
   the rows through their blocks: a block appended after theirs cannot close a parameter on their span. The owner ruled
   on it (below).
4. **DEC-393 (3)**: the coordinator's choice of the two -- the threats entry keeps `fast`, its ctest TIMEOUT raised to
   240 s where the build's is shorter, the measured 66.2 s in the registration's comment.
5. **M06a and the mutation pass's second phase**, read there on an export of the landing tree: M06a died in
   `test_engine` at its direct guard, B04, C02, C05, C07 and R02 in `test_search`, MW02 in `test_mate_pv`. Read again on
   this landing's tree (below).
6. **What it read, in the difference before S422.** On the 132 rows two cases of `test_tuner_gradient` were red:
   "gradient() is the derivative of the error it descends", 1.18548e-5 at 1132 (`ks_defenders_eg[0]`, shipped 0, |g|
   3.03e-9, numeric and analytic 3.6e-14 apart), and "the clamp's derivative is exact where it binds", 6.37971e-6 at
   1163 at `CLAMP_PUSH` +40, with `S083_tuner_preconditions clamp` answering no push from +10 to +200. Both
   derivatives were right. S407 found the cause: on a column with a tiny gradient, one rounding of a side's double
   mean is a large relative error (`adocs/plan_done/S407_debug_reading_of_tuner_gradient.md`). The options put to the
   owner were each read on that tree: (a) one pair for 1132, (a2) a second for 74, (a3) a third for 1163 from S083's
   corpus, (b) DEC-361's B2, (c) the floored metric, (d) the reds accepted. S407 read them again in five
   configurations and proposed route 4; its file and DEC-406 hold the readings.
7. **Its TESTS command** read 77 of 78 in each build, `test_tuner_gradient` the red, at those two cases.

**The owner's rulings, 2026-12-10 (DEC-406).** On the 1e-6 recurrence, route 4: S422 first, `check_differences()`
forming each column's difference row by row at the unchanged 1e-6, then this landing with one fixture pair for
parameter 1132 by `adocs/data/S126_gradient_rows.cpp` (S101's rule, TARGET 1132, MULTIPLE 18), `CLAMP_PUSH` re-derived
by its script. On the FLAT clause, A: S124's and S102's coverage programs assert no flat column over their own family,
the whole range staying asserted by S126's coverage program and by `test_tuner_gradient`.

### The landing by route 4, 2026-12-11

In `../chesso-s126l` on `6f9ee521` (S422), by an Opus 5.5 subagent briefed by the coordinator; staged, nothing
committed. Every command and output in the hand-back's checks file; the readings in `adocs/data/S126_goldens.txt`
section 15.

1. **The apply.** `S126_landing.diff`, `S126_option_a.diff` (the pair for 1132) and `S126_flat_scope.diff` (ruling A),
   each by `git apply --3way --index`, in that order. 27 commits lie between `f77fd16` and `6f9ee521`; `git log
   f77fd16..6f9ee521 -- src/` is empty. One file conflicted, `DEV_MANUAL.md`: the gradient check's paragraph and four
   rows of the goldens table. Each keeps S422's text and every later row, with this landing's entries added first.
   `tests/test_tuner_gradient.cpp` applied clean and keeps S422's form whole; the landing changes `CLAMP_PUSH` and the
   threats budget there.
2. **The code is the code that was played.** The staged `src/` tree is `da365d56`, the 2026-12-05 preparation's; `diff -r`
   against the previous worktree's `src/` and against `162777c` with `adocs/data/S126_candidate.diff` applied prints
   nothing; that diff's blob is `7e7549ac4688`, the run's. Bench 4299093 in Release and in the tune build.
3. **The goldens, each by its script, over S083's corpus where it reads one.** The seven coverage programs, S121's,
   S123's, S125's, S101's, S124's, S102's and S126's, each reproduce their block and exit 0; S124's and S102's under
   ruling A, each printing 1163 as flat before its family and not asserted there. `S101_gradient_rows` and
   `S126_gradient_rows` each reproduce their pair and exit 0. `S126_gradient_rows`' rule reads the analytic gradient
   alone: candidate 4 of 4 eligible puts 1132's |g| from 3.03e-9 to 3.087e-5 against the 5.46e-8 it wants; its own copy
   of the difference, the form before S422, is printed after the pick and is no part of the rule, so it is kept (its
   header says why). `S083_tuner_preconditions clamp`, clause (3) in S422's form, picks **+80** on the 134 rows: 19 rows
   bound, every row 28.74 from the kink, finite differences 8.46e-8, as S407 read it (U10); the case carried +40 and
   exited 2; `CLAMP_PUSH` 40 -> 80. Its walk: 138 gauge rows, every plain shift clearing its floor. `S310_adagrad_step`:
   onset 4, the rule answers **2**, the case carrying 1 (exit 2); `ADAGRAD_HOLD_STEP` 1 -> 2, then both scripts exit 0.
   `S124_factor_gradient_rows` reproduces its two pairs (`factor_gradient_rows`). `S368_bounds.py enumerate` reads 8554,
   29612, 29612 and 9220 of 32767, agreeing. In a second round (2026-12-11, after the review) every golden under
   `tests/` the landing moves against `6f9ee521` was re-derived by the script its site names, on a scratch clone of the
   staged tree: 20 sites, all reproducing (`adocs/data/S126_goldens.txt` section 15's table). It found
   `S192_anchors.py`, whose values are the nine moved evaluation goldens, still carrying S369's anchors: 1 of 10
   reproduced, exit 1; its anchors moved to the tests' values and it prints 10 of 10, exit 0. Two runs needed a hand
   step: `S124_phase1_plants.sh` refuses at its patch on this tree, so the cell row was read with the S124_FORCED hunk
   placed by context, as on 2026-12-04; `S122_killer_slots.cpp`'s guard side is a hand edit by its own header.
4. **`test_tuner_gradient` in the five configurations** (`adocs/data/S422.sh`, then `S422_tables.py`, kept as
   `adocs/data/S126_route4_tables.txt`): GCC Release, Debug and portable, clang Release and Debug, two equal runs
   each, every case green. The gradient case reads 4.0576e-8 at 774 in all five; the factor case 1.07075e-8 at 484
   (1.07076e-8 in GCC Debug and portable); the clamp case at +80 8.45654e-8 at 1163 (3.8874e-8 at 840 in GCC Debug
   and portable); the group case 2.1026e-9 at 1222 (2.09369e-9 in GCC Debug and portable). Each is S407's reading of
   la, the same rows (U4, U11). Every column is within 8.13e-14 of the `__float128` reading; `mean_ulps` at most 1.
   S422's mutants: m1 (the double sums before S422) and m2 (one rounded mean per side) are killed in all five, each by
   the gradient case (1.37103e-6 at 74) and the clamp case (1.94297e-5 and 1.87641e-6 at 1163); m3 (`error_range()`
   over n + 1, GCC Release) by the five mean checks. S407's planted errors: of 84600 plants of 1.5e-6 or more, the
   row-by-row form reads none green, the form before S422 28. 1132 at -1.5e-6, which S407 named green under D
   without the pair (U6), reads red in all five with it. S407's la count was 84760: its clamp case, at the +40 la
   carried, has 815 columns with a gradient against 811 here at +80.
5. **The FLAT clause, ruling A**, on plants in scratch copies (`analytic[X] = 0`): S124's program reads a flat
   column inside its family (1171, `MOP_MG_BASE`) red, S102's one inside its own (1193) red; a flat 1163, outside
   both, leaves each at exit 0, printed "not asserted here" (1163 is flat there without a plant: at 124 and 130 rows
   S126's pair is not yet in). S126's coverage program reads 1171, 1193 and 1163 red; `test_tuner_gradient`'s first
   case, in a scratch clone, reads a flat 1163 red at its non-vacuity check (`p := 1163`).
6. **M06a and the six phase-2 mutants** by `tools/mutation_check.py` on a scratch clone of this tree (Release, the
   fast label; baseline green, 102 tests, bench 4299093): 7 of 7 killed. M06a dies in `test_engine` at its direct
   guard ("REQUIRE( first_exact == 4 )" reads 0) and in `test_mate_carry`; B04, C02, C05, C07 and R02 in `test_search`,
   MW02 in `test_mate_pv`. The threats plant is under `fast` with TIMEOUT 240 (`ctest --show-only=json-v1`). The Debug
   self-play is carried from the 2026-12-05 staged tree: `src/` is that tree's (item 2).
7. **The gate**, on the staged tree, the machine alone, 2026-12-11. The TESTS command as `AGENTS.md` states it:
   103 of 103 in `build` and 103 of 103 in `build-tune`, `./clang-format.sh --check` clean (1073 s; the threats entry
   39.5 s in Release). `tools/gate_extra.sh`, all six stages: `GATE-EXTRA-DONE 6 stages 2947 s` -- prose and
   citations ok; debug ok (6 of 6, 413 s); sanitize ok (103 of 103, 1460 s); perft ok (2 of 2, 85 s); clang ok
   (103 of 103 in Release and in tune, 989 s). Then `tools/plan_prose_check.py` in its five modes, `tests/test_plan_citations.py`,
   `adocs/data/S414_index_check.py` and `adocs/data/S385_provenance.py` on the staged tree: none flags anything.
8. **The manuals.** `DEV_MANUAL.md`: the gradient check's paragraph, the coverage blocks', `CLAMP_PUSH`'s,
   `ADAGRAD_HOLD_STEP`'s and the factor case's rows, the corpus paragraph's chain. `MANUAL.md` checked: the candidate's
   pawn, `LazyEvalMargin` and `CorrHistMax` rows stand and the UCI surface does not move; no change.

### The block boundary, 2026-12-11: the three runs

The step's last owed runs (the plan's Open entry; DEC-258 (3), S374's accepts, DEC-202), placed here by the coordinator
on 2026-12-11 and played by the coordinator that morning: `adocs/data/S126_boundary.sh drift`, then
`adocs/data/S374_near_drift.sh near`, then `S126_boundary.sh ltc`, all three on HEAD `0dca1a57` (the commit after the
landing `d011b158`; no line of `src/` differs between them), one candidate binary held across them (`id name Chesso
0dca1a5 native`, bench 4299093), with no commit, no compile and no agent between 03:43 and 09:00. The reading is taken
because the paste moves `LAZY_EVAL_MARGIN` from 275 to 300 in `src/search_params.hpp` (DEC-371 (6)), a margin's value in
that file. `S126_boundary.sh`'s header is the pre-registration of its two stages (57 m at 2110 games an hour and 3 h 45
m at 534, ceilings 7200 s and 27360 s). The figures below are each script's own print, read again from each run's
console and directory; the records are `adocs/data/S126_drift.log`, `adocs/data/S374_near.log`,
`adocs/data/S126_ltc.log`, `adocs/data/S126_boundary_forfeits.txt`, `adocs/data/S126_boundary_bins.txt`,
`adocs/data/S374_near_forfeits.txt` and `adocs/data/S374_near_bins.txt`; S374's step file has the near point's reading.

| run | pair, control | Elo | nElo | pentanomial | pair variance |
|---|---|---|---|---|---|
| drift | `0dca1a5` vs `1680439`, 8+0.08, Hash 16 | 355.35 +/- 19.82 | 508.86 +/- 15.23 | [3,11,102,209,675] | 0.1386 |
| near | `0dca1a5` vs `81db9a3`, 8+0.08, Hash 16 | 66.46 +/- 11.67 | 88.90 +/- 15.23 | [44,148,342,318,148] | 0.2728 |
| ltc | `0dca1a5` vs `1680439`, 32+0.32, Hash 64 | 367.23 +/- 19.64 | 551.09 +/- 15.23 | [1,13,77,234,675] | 0.1223 |

2000 games each, 1000 pairs, `books/noob_3moves.epd`. Each run's abort rule held: no `SPRT-RUN-INVALID`
(`invalid_count.txt` 0), 0 forfeits of 2000 on each side (`tools/forfeit_report.py`, rc 0), DEC-363's bins `S267-BINS:
STANDS` with no `RATIO` bin; each console ends `SPRT-RUN-DONE full`.

- **The far point** is point 4 of S267's series against `1680439` (`adocs/data/S267_drift.tsv`, its fourth row, verdicts
  since `S369,S126`, conversions none): 355.35 +/- 19.82, beside point 3 (2026-12-01, `81db9a3`) at 334.88 +/- 18.89. By
  arithmetic the two differ by +20.47 +/- 27.38. The half-width is `h_old = hypot(h_far4, h_far3)` = `hypot(19.82,
  18.89)`, computed by the coordinator at the read, not by a tracked script.
- **The near point** is point 1 of S374's series against `81db9a3` (`adocs/data/S374_drift_near.tsv`, its first row):
  66.46 +/- 11.67, the half-width inside the pre-registered +/-12.3.
- **DEC-202's reading at 32+0.32**: nElo 551.09 +/- 15.23 on the far point's pair. Over the far point's 508.86 it reads
  **1.083 +/- 0.044** (95 %, by the delta method over the two independent intervals), beside S267's 1.055 +/- 0.047 for
  the same pair at `81db9a3`; the nElo difference is +42.23 +/- 21.54. The ratio is `l/d +/- (l/d) * hypot(hl/l, hd/d)`
  with `l` the 32+0.32 nElo 551.09, `d` the 8+0.08 nElo 508.86 and `hl`, `hd` their half-widths, 15.23 each, computed by
  the coordinator at the read, not by a tracked script.

Each is an estimate on a fixed 1000 pairs: not a verdict, not an attribution to S126 or S369, and not a rating (DEC-108,
DEC-202 (3)); none enters `specs.md`'s measured strength. A regression at the longer control would have opened a
decision; the reading enters no outcome.

**The far point by S199's rule.** `S126_boundary.sh`'s header pre-registered "S199's reading rule reads it". The rule is
`adocs/plan_done/S199_drift_match_against_pinned_reference.md`'s "The reading rule, written before the first run": the
expected point is the previous point plus the logistic Elo point estimates of the verdicts landed since, plus the
conversions at DEC-083's rate; the half-width is the hypot of the two points' half-widths.

- Expected: point 3's 334.88 + S369's +0.78 + S126's +81.53 (the ledger's estimates; conversions none) = **417.19**.
- Half-width: `hypot(19.82, 18.89)` = **27.38**. Band: **389.81 to 444.57**.
- The point, 355.35, is **below the band**, 34.46 under its lower edge.
- What the rule says follows below the band: the verdicts landed since are the suspects for S183's discount, looked at
  in the order of their point estimates, S126 (+81.53) then S369 (+0.78); the next step is a decision on which to
  re-measure; never an automatic revert, never a claim that either was the cause.

**The decision, DEC-423** (the coordinator's, 2026-12-11).

- **The near point in the same form.** The same binary against `81db9a3`, the same regime, 1000 pairs, the same
  morning: +66.46 +/- 11.67. The reference against itself stands for the previous point, 0 with no interval, so the
  expected value is the two verdicts' sum, 0.78 + 81.53 = **82.31**, the half-width is the point's own, **11.67**, and
  the band is **70.64 to 93.98**. The point, 66.46, is **below it too**, 4.18 under its lower edge and 15.85 short of
  the sum. The sum is of SPRT point estimates, which early stopping biases upward (DEC-063); S126's is +81.53 +/- 19.41
  after 742 games.
- Beside these and **not S199's form**: widened by the two verdicts' own SPRT half-widths (19.41 and 3.30), the near
  band is 82.31 +/- `hypot(11.67, 19.41, 3.30)` = 22.89, 59.42 to 105.20, and holds its point; the far band is 417.19
  +/- `hypot(27.38, 19.41, 3.30)` = 33.72, 383.47 to 450.91, and its point is still 28.12 below.
- **Nothing more is re-measured.** A fixed-games run of S126 or of S369 alone against its parent is one more reading of
  the near kind, at about +/-11.7 for an hour of machine, and cannot settle what is open, which is the next item. No
  drift point is a verdict on either (DEC-108); S126's H1 is its SPRT's.
- **The two instruments' disagreement stays open, and no cause is given.** They read the same increment as +20.47 +/-
  27.38 (far, by difference) and +66.46 +/- 11.67 (near, directly), 45.99 apart against `hypot(11.67, 27.38)` = 29.76.
  Neither is taken as the right one. It goes into the owner's question on the drift pin (S374), and the next boundary
  that takes the drift point reads both side by side again if the owner keeps both.

Readings taken at this boundary: the far point by S199's rule (below its band), the near point in the same form (below
its band), and DEC-202's ratio at 32+0.32 (1.083 +/- 0.044). Each is an estimate, recorded as above.

### The readings at the close, pre-registered, 2026-12-11 21:05 CET

Written before any of the six readings ran; a first version at 20:43 was revised after the fast check, before any ran.
The one stage of `adocs/data/S126_close_readings.sh` run so far is `inputs`, which hashes the 29 pinned inputs and
writes nothing; on the script as committed it ended `S126-CLOSE-DONE inputs every input holds its sha256; nothing
written` (21:16, 29 of 29). DEC-371 pre-registered six readings that the landing did not take, and the coordinator
ruled on 2026-12-11 that all six are read before the stamp. The script takes each as one stage; its header has the
rules and the estimates. The coordinator starts every build and every run. Each stage that reads a build first proves
it is HEAD's candidate: a clean stamp at HEAD's sources, the generated stamp header naming the same commit and no
binary older than it, bench 4299093, and `.tuning/verify_fit.py` (sha256 `a92b8e0f...`) finding 1214 of 1214 of T0's
values in the tree. No reading decides anything about the landing, and **no outcome re-opens the H1 or moves a
shipped constant.**

- `k`: the fit's frozen tuner must first reproduce K 1.3083 at margin 275; then K at the candidate at margin 300.
  K_start (f75e546's constants, margin 275) over K_cand (margin 300) is the scale reading, with K_start over K_cand at
  margin 275 on both sides beside it, and the five piece values. A scale reading with no outcome.
- `exact`: the engine's exact-score loss on the early stop's file (the fixed set's qs view less H's games, DEC-387 (3))
  at its own constants, required equal game for game to `fit.vector`'s census, beside the start, the float best and the
  rounded vector. A record with no outcome.
- `movement`: the per-group table re-derived by `S126_refit.py movement`, byte for byte equal to the fit's own, kept as
  a data file. A record with no outcome.
- `audit`: `feature_audit` at the candidate, judged by the rule written before the fit (`S126_audit_check.py`). If the
  rule fails, the unlisted dependency or collinearity is **a finding** (DEC-371 (5)). If it passes, nothing follows. A
  crash of the checker is a failed stage, not a finding.
- `collinear`: DEC-371 (5)'s after-fit check in phase 3's C2 form, taken whole as `S126_phase3.py`'s `pair_table` and
  `posthoc_groups` compute it, as the coordinator ruled. A pair is a middlegame cell and its endgame cell (598 pairs in
  the layout). Near-collinear means cos >= 0.80 in the loss's metric, at the start, over the training rows; a pair
  below 0.80 does not count. Moved apart means |(d_mg - d_eg) - (median(row_mg) - median(row_eg))| >= 200, where d is
  a cell's move from the start and row_mg, row_eg are the moves of every cell of the pair's middlegame and endgame
  mobility row or table half (the pawn half without ranks 1 and 8): the difference of the two row medians. A pair in no
  mobility row or table half, 148 of the 598 with the curve's 12 among them, is compared against 0. Flat gain means
  fresh |e| <= se after those pairs are collapsed onto their rows (the guard games and the side sample pooled by game,
  each at its own K). C2 non-empty with fresh |e| <= se is **a finding** (DEC-371 (5)). C2 empty, or |e| > se, means
  nothing moved apart at flat gain. C1, C3 and C4 are printed beside and decide nothing.
- `density`: T0's round-2 command byte for byte (its file pinned by sha256 `744aa09e...`), only `--data` and the two
  outputs changed, by the fit's frozen tuner. The rows are every qs row of the same training games **that the corpus's
  own preparation admits** (DEC-443, narrowing DEC-371 (1)'s "every qs row"): from S122's `pool.tsv.qs.train` (sha256
  `d8107153...`, 15857005 rows of 138000 games), (1) DEC-373's 406 games and rule H's `corpus` and `pool` sets leave;
  (2) every row on a position one of S122's three validation views holds leaves, by the key
  `tuner_split::row_position` and `corpus_split.py`'s `position` both read, the FEN field's first four fields; (3)
  every row of a game with no row in T0's corpus leaves, none expected. Refused unless the games kept are exactly the
  corpus's. About 14.5 M to 15.03 M rows (inferred: 109.5 rows a corpus game in the fast check's sample of the pool's
  first million rows, 113.3 from the preparation's records). d = loss(T0) - loss(density) on the early stop's file,
  jackknifed by game. d > 0.000082 is **a finding** (DEC-371 (1)); otherwise 46 a game stands. Expected 1 h 7 m to
  1 h 35 m if it stops on patience as T0 did.
- **A stop on the cap.** A stop on the 20000 cap is named CAP and its d decides nothing. The reading is then
  `density80000`'s: the same stage from the same start with only `--epochs` made 80000 (DEC-371 (5)), refused unless
  `density` stopped on the 20000 cap. The coordinator orders it, at night if it is four hours or more (DEC-155); it
  runs past 3 h 51 m and at most 15 h 26 m to 18 h 43 m (inferred). A stop on the 80000 cap stops for the coordinator.

A finding is recorded in this file and goes to the coordinator, who rules on it (a decision, or a new step). The landed
refit stays as played whatever the readings print. The stamp follows once all six are recorded, with what "Not closed"
below lists beside them. Not read: `eval_spread` at the candidate, which the research pass named and DEC-371 did not
take.

### The readings at the close, taken 2026-12-11

Placed after their pre-registration and before the accepts walk, which cites them. Written from the recorded outputs;
nothing was re-run for this section.

**The run.** The coordinator ran `adocs/data/S126_close_readings.sh` from the main checkout on HEAD `2b1d30a2` (its
`src/` is `d011b158`'s), as one detached chain of the stages `inputs`, `k`, `exact`, `audit`, `collinear` and `movement`
in that order, launched 21:43:19. The chain's console is `adocs/data/S126_close_short.log`, byte for byte (160 lines,
sha256 `918500ed...`). It ends `S126-CLOSE-CHAIN-DONE`, each stage before it ending `S126-CLOSE-DONE`. `inputs` held
29 of 29 pinned inputs, the 29th `.tuning/verify_fit.py` (`a92b8e0f...`). Each stage that reads a build printed the same
proof first: `id 'Chesso 2b1d30a2 native'` (`build`, for `audit`) or `'... native tune'` (`build-tune`, for `k`,
`exact` and `collinear`), built at `2b1d30a2` with HEAD's sources, bench 4299093, and `verify_fit` 1214 of 1214
identical to T0's emitted header (`fit.hpp`, sha256 `858d3a65...`). The stage records are under the main checkout's
`.tuning/s126/close/<stage>/`; each one named below carries its sha256. **None of the five is a finding.**

- **`k`** (DEC-371 (4), (7); `.tuning/s126/close/k/k.txt`, sha256 `5b5dcdba...`, 21:43:23). The fit's frozen tuner
  (sha256 `1b42bef6...`, built at `f75e546`), zero epochs at margin 275 on the training corpus, gave **1.3083**. That
  reproduces the K the fit held: `adocs/data/S126_l2_k.log` reads K 1.3083, the clamp binding on 9518 rows, start train
  0.081926 and validation 0.081219, and the reproduction reads the same four (`.tuning/s126/close/k/reproduce.log`,
  sha256 `db48220d...`). HEAD's tune build at margin 300, K at the candidate: **K_cand 1.3076**. At margin 275, deciding
  nothing: 1.3077. The scale reading, K_start (margin 275) over K_cand (margin 300): **1.0005** (K_cand over K_start
  0.9995). Beside it, both at margin 275: 1.0005. K_cand over S122's 1.2302 (DEC-371's context) is 1.0629, and over
  S122's candidate's 1.2171 (`adocs/data/S122_kcheck.txt`) is 1.0744. The five piece values from the fit's movement
  reading: PAWN 84 -> 99, KNIGHT 371 -> 376, BISHOP 352 -> 345, ROOK 519 -> 525, QUEEN 983 -> 1011. At the candidate's
  own constants the trace reads 0 rows that differ from `evaluate()`, and the clamp binds on 8620 of 6064697 rows
  (0.142 %, as `adocs/data/S126_goldens.txt` section 3 reads). Before: DEC-379 (c) read the first candidate's global K
  ratio as 1.002. **Outcome: a scale reading with no outcome, as pre-registered.** What it does not show: the scale by
  phase. One global K near 1.0005 is compatible with K moving in opposite directions by phase, and the selection's
  `scale.txt` reads exactly that (below). The 1.0005 also mixes two changes, the margin and the constants; the second
  ratio, at 275 on both sides, isolates the constants and reads the same.
- **`exact`** (DEC-371 (7); `.tuning/s126/close/exact/exact.txt`, sha256 `3eb2650e...`, 21:44:46). This is
  `margin_census` from HEAD's tune build, run on the early stop's file (`fixed_qs.tsv`, the fixed set's qs view less
  H's games, 1283495 rows of 11548 games) at K 1.3083 and margin 300. At the engine's own constants it reads **mse
  0.079375**, and `fit.vector`'s census reads the same game for game (the stage requires it). The other figures on the
  same file:

  | what | read by | mse |
  |---|---|---|
  | start, `f75e546`'s constants | the fit's census (`fixed_start.txt`) | 0.081200 |
  | rounded vector | the fit's census (`fixed_candidate.txt`) | 0.079375 |
  | start, then the best epoch's float vector | the tuner (`read.txt`) | 0.081218, then 0.079386 |

  The gain from start to landed, jackknifed by game (`adocs/data/S126_refit.py` `gain_of`), is **+0.00182498 +/-
  0.00011482** over 11548 games, the held-out figure the walk below already gives. At K_cand 1.3076, deciding nothing:
  0.079371. **Outcome: a record with no outcome, as pre-registered.** The two instruments do not compute the same
  score. The tuner's figures are `tools/tuner_trace.hpp` `error_range` over `smooth`, the tuner's continuous score. The
  census's are the engine's integer score, `tools/tuner_trace.hpp` `exact_parts`, held to `evaluate()` row by row. At
  the start, one vector read by both at K 1.3083, they differ by 0.000018 (0.081218 against 0.081200). At the rounded
  vector, both at K 1.3076, the smooth score reads 0.079383 (`.tuning/s126/close/k/candidate.log`, sha256 `f783fd7a...`)
  and the exact 0.079371 (the "beside" line above; `.tuning/s126/close/exact/landed_kcand.log`, sha256 `232f63bc...`),
  0.000012 apart. So the rounded vector's exact 0.079375 reading 0.000011 under the float best's smooth 0.079386 is
  about the size of the two scores' difference at one vector, and does not show a gain from rounding. What it does not
  show: anything outside the fixed set's qs rows, and anything about play.
- **`audit`** (DEC-371 (5), (7); `.tuning/s126/close/audit/audit.txt`, sha256 `a98eeba2...`; `check.txt`
  `be651ae5...`; `report.txt` `f10996ca...`; 21:44:56). This is `tools/feature_audit` from HEAD's Release build over
  the training corpus with the refit's free names, `--no-columns`, judged by `adocs/data/S126_audit_check.py`. The
  checker read the free set as **1131 columns at rank 1084, nullity 47, spanned by 32 dead columns, 7 gauges and 8
  levels**, and the whole design as 1166 of 1214. It found 24 collinearity lines; the highest is `space count` at
  R^2 0.960435, on a frozen group, under 0.99. It printed **`audit-check: pass`**. The rank and nullity lines and
  every collinearity line read the same as the pre-fit report's (`adocs/data/S126_l2_audit.txt`: rank 1084, nullity
  47). By `diff`, `report.txt` differs from the pre-fit report in 17 lines only: the trace line's clamp count (8620
  against 9518), three identities lines (the design check's and the linearisation check's row samples and worst
  differences, X'X's largest diagonal), and the 13 `endgame_scale` support lines. **Outcome: the rule passes;
  nothing follows. Not a finding.** What it does not show: how far any column moved (`movement`), whether a move
  earns (`collinear`), and the linear five against the curve (DEC-371 (14)), which `feature_audit` does not read and
  which was read before the fit only.
- **`collinear`** (DEC-371 (5); `.tuning/s126/close/collinear/collinear.txt`, sha256 `e1c4547f...`; `pairs.txt`, 598
  pairs, `6ff4cd6f...`; 21:46:23). This is `S126_phase3_rows`, compiled against HEAD's tune trace library (binary
  `3db8e255...`, source `adocs/data/S126_phase3_rows.cpp`, `a13be2c2...`), with the fit's frozen census scoring the
  counterfactuals at margin 300. The sets are guard (K 1.1431), side (K 1.1074) and fixed (K 1.1239); fresh is guard
  and side pooled. Over the 598 pairs, **C2** (near-collinear, cos >= 0.80, moved apart by 200 or more against their
  row) holds **5 pairs, 10 columns**:

  | pair | cos | moves, mg/eg |
  |---|---|---|
  | `psqt_mg[king][6]` | 0.855 | +211/-99 |
  | `psqt_mg[king][7]` | 0.833 | -580/+73 |
  | `mobility_queen_mg[25]` | 0.943 | +274/-151 |
  | `mobility_queen_mg[26]` | 0.912 | +274/-151 |
  | `mobility_queen_mg[27]` | 0.969 | +274/-151 |

  Collapsing them onto their rows, fresh reads **e +0.00000567 +/- 0.00000196 (+2.89 errors)**: |e| > se, so C2, read
  whole as the rule reads it, did not move apart at flat gain. Beside it, deciding nothing: C1, the queen's pairs 21 to
  27 collapsed onto their row, prints "(+0.99 errors): moved at flat gain"; C3, the queen's 25 to 27 collapsed outright,
  prints "(+0.90 errors): moved at flat gain"; C4, every far pair collapsed (13 pairs, 26 columns; the 8 the line prints
  are pawn-table cells under cos 0.80), +9.74. C1 and C3 collapse C2's three queen pairs (C1 to the same values as C2,
  +62/-37, +63/-36 and +55/-44, with the queen's 21 to 24 added; C3 outright). So the tables show the queen's three
  reading flat without the two king squares, which lays C2's margin past one error to `psqt_mg[king][6]` and `[7]`. What
  they do not show: no group collapses the two king squares alone, and none the queen's three at C2's values without 21
  to 24, so the split is read across groups that differ by more than the king squares. The rule reads C2 whole; C1 and
  C3 decide nothing. The candidate over the start on the three sets reads guard +0.00157327 +/- 0.00009970, side
  +0.00150765 +/- 0.00009875 and fixed +0.00169046 +/- 0.00010359, each equal to the guard reading's
  (`.tuning/s126/l2/fit/guard/reading.txt`, sha256 `57e90da5...`, which `adocs/data/S126_sprt.sh`'s header quotes for
  guard and fixed). **Outcome: C2, read whole, is non-empty with |e| > se: by the rule, not a finding.** The rule's
  words for that case, "nothing moved apart at flat gain", overstate it: the queen's three read flat alone (C3 collapses
  the three alone, +0.90 errors; C1 holds them with the queen's 21 to 24, +0.99). Before: phase 3 read the first
  candidate's queen pairs at a cost of +0.0000547 (7.3 errors) and its king squares as flat at a stake under 1e-5
  (DEC-380 (7)). That was a different vector, so it is set beside this reading and not compared with it. What it does
  not show: each pair's own worth (one group is collapsed at a time), and any pair below cos 0.80, which does not count
  by the rule.
- **`movement`** (DEC-371 (7)). This is `adocs/data/S126_refit.py` `movement` over the start's header (`pre/k/k.hpp`,
  `verify_fit` against `162777c`'s `src/`, 1214 of 1214) and the candidate's. No build. The result is
  `adocs/data/S126_movement.txt` in the tree (sha256 `5cd05ab7...`; its header states it is byte for byte the fit's own
  `movement.txt`, `a8335a25...`, and the stage checks that). It reads **43 groups, 0 zeroed, 0 frozen moved**: psqt
  L2 1353.47, largest 580, 724 of 768 moved by 1 or more; mobility L2 809.53, largest 274, 132 of 132; every frozen
  group 0. The five piece values are as in `k`. **Outcome: a record with no outcome, as pre-registered.** It equals
  what the walk below quoted from the fit's reading. What it does not show: whether a move earns (`collinear`).
- **`density`** (DEC-371 (1) as DEC-443 narrows it; `.tuning/s126/close/density/density.txt`, sha256 `f08181de...`).
  Launched 21:48:16 by the coordinator, alone after the chain; it ended at 23:06:12 with `S126-CLOSE-DONE density
  FINDING`. Its console is `adocs/data/S126_close_density.log`, byte for byte (30 lines, sha256 `677b0c08...`). It reads
  no build of HEAD. Its two binaries are the fit's frozen tuner (`1b42bef6...`, built at `f75e546`) and frozen census
  (`9c97a62b...`), and it held all 13 of its pinned inputs, both binaries among them, before writing any output.
  - **The rows** (`rows.txt`, sha256 `d43277a0...`): the three views 4085841 rows, 2740969 positions; in, 15857005 rows
    of 138000 games, 225877 of them on a validation position (S122's `sample.txt` dropped 225877); (1) 1208046 rows of
    5275 listed games leave (5308 ids listed); (2) 98416 rows of the rest leave for a validation position, from 9310
    games, and 9 games keep no row; (3) 0 rows leave. Kept: **14550543 rows of 132716 games, the corpus's game set
    exactly**, 109.6 rows a game, inside the inferred 14.5 M to 15.03 M at its low end, as the fast check's sample
    (109.5) said. The rows file is `.tuning/s126/close/density/qs_train_l2.tsv`, sha256 `0fcee1fb...`.
  - **The command** is T0's round-2 command (`command.txt`, sha256 `744aa09e...`) with only `--data` and the two outputs
    changed. The stage builds it so, and compared token by token the two differ in those three paths only: `--holdout`
    the early stop's file, `--k 1.3083 --margin 300`, Adam at lr 1, `--lambda 0`, `--hold-levels`, the six ties, cap
    20000, report 100, patience 20, 12 threads.
  - **The fit** (`fit/fit.log`, sha256 `0c954e94...`): the trace reads 0 of 14550543 rows differing from `evaluate()`,
    with the clamp binding on 8647; 1125 free, gauges 7 of 7 and levels 8 of 8, as T0. Start: train 0.081488, validation
    0.081218. Best epoch **4400**: train 0.079044, validation **0.078616**. It stopped on patience at epoch 6400, 20
    reports after the best, under the 20000 cap, so no `density80000` is owed. Wall time 1 h 17 m 20 s, from the
    record's header (21:48:50) to the fit's outputs (23:06:09), inside the 1 h 7 m to 1 h 35 m expected. The input
    checks and the filter before it took 33 s (the launch at 21:48:16 to `rows.txt` at 21:48:49).
  - **The reading**, by the frozen census on the early stop's file (1283495 rows of 11548 games) at K 1.3083 and margin
    300 (`density_census.log`, sha256 `899ea7d4...`; `gain.txt`, `0e69ceb2...`). T0 reads mse **0.079375**
    (`fixed_candidate.txt`) and the density fit **0.078629**. d = loss(T0) - loss(density) is **+0.00074526 +/-
    0.00010566**, jackknifed by game over 11548 games and 1283495 rows, against S083's m 0.000082.

  T0 beside it, each figure from the fit's own record (T0's `read.txt` and the `exact` stage above). The games are
  counted by datagen's game id: 132716 is the corpus's count (`adocs/data/S126_l2_filter.txt`, its `after` line), which
  the density stage's filter matches. T0's own fit log prints 132713 games, because the tuner starts a game where the
  ply does not rise and never reads the id, so 3 consecutive games whose plies rise across the boundary are merged
  (S399's step file, "Why"); the density fit's log prints 132716.

  | | T0, `corpus.tsv` | density, `qs_train_l2.tsv` |
  |---|---|---|
  | training rows, games by id, rows a game | 6064697, 132716, 45.7 | 14550543, 132716, 109.6 |
  | start, the tuner: train / validation | 0.081924 / 0.081218 | 0.081488 / 0.081218 |
  | best epoch, stop | 3800, patience | 4400, patience |
  | best, the tuner: train / validation | 0.080544 / 0.079386 | 0.079044 / 0.078616 |
  | the engine's exact score on the early stop's file | 0.079375 | 0.078629 |

  The start's validation is 0.081218 on both sides: the same constants, on the same file, at the same K and margin. The
  two train figures are on different rows and are not compared. **Outcome: d > 0.000082, so a finding (DEC-371 (1)).**
  In the marker's words: "the density reading at 20000 epochs beats 46 a game by +0.00074526, more than m 0.000082".
  **Ruled by DEC-444: the landed refit stays as played and S126 closes on it; the finding is filed as its own step,
  S457, the full-density fit as a candidate against HEAD, guarded on fresh games and decided by one SPRT. S457 is not
  started by the decision: whether it is played before the release is put to the owner, since DEC-392 (1) made S126 the
  release's only strength work and DEC-394 (4) made the next fit of the hand-crafted evaluation phase three's, and until
  he rules it is carried out of phase one by name (DEC-394).**
  The density fit's header and vector stay under `.tuning/` for S457 and are not tracked here: `fit/fit.hpp` sha256
  `f75dfab506dc81875820393138373e5b08faed30432048dad3ca99b847ff6605`, `fit/fit.vector` sha256
  `283412f5b74f9425c761876d64303fc801dfbb3be07ef92b81dbd88718f9f457`.

  What it does not show:
  - Strength. It is a held-out loss over qs rows. No game was played with the density fit, and nothing here says how it
    plays.
  - A reading independent of the stop. The early stop's file chose each fit's best epoch and then reads both fits. That
    is the same on both sides, so the comparison is like for like, but neither figure is out of sample for its stop.
  - Why the density fit reads lower. The early stop's file holds every qs row of its games: 111.1 rows a game (1283495
    of 11548; S122's whole qs view, 1384182 rows of 12000 games, is 115.3, `adocs/data/S126_l2_filter.txt`). The density
    file holds 109.6 rows a game. T0's corpus holds at most 46 a game (`corpus_split.py sample --per-game 46`,
    `adocs/data/S122_corpus.sh`'s `PER_GAME`), 45.7 on average. So T0's corpus weighs its games nearly evenly, while the
    density file and the file that reads it both weigh each game by its count of qs rows. The reading cannot by itself
    tell "more rows" from "a weighting of games nearer the view's".
  - How far a second fit would move it. This is one fit from one start. No seed enters it: with `--holdout` the tuner
    leaves `--seed` unused (`tools/tuner.cpp`'s usage), and its header's `seed 1` names nothing drawn. The error above
    is over the reading file's games, not over draws of training games or of fits.

**The three readings that need no run.**

- **K per phase and the score slope** (DEC-379 (3), carried by DEC-387 (6)). This is a copy of a recorded reading,
  not a new one: the selection's `.tuning/s126/l2/select/fit/scale.txt` (sha256 `1a60281b...`), written 2026-12-04
  11:37 by `adocs/data/S126_refit.sh` `select` on the tune build at `fbae561`. It covers S122's side sample less H's
  games and less every row on a training position, 1270756 rows. The start is `f75e546`'s constants, HEAD before the
  landing; the candidate is T0:

  ```
  scale fit: 1270756 rows; K on the set: start 1.1195, candidate 1.1375, ratio start/candidate 0.9842
     phase bucket              0-3     4-7    8-11   12-15   16-19   20-23      24
     rows share              0.112   0.257   0.138   0.093   0.091   0.174   0.135
     slope cand on start     0.883   0.947   1.002   1.032   1.057   1.090   1.014
     K per bucket, start     0.712   1.043   1.371   1.372   1.323   1.278   1.104
     K per bucket, cand      0.830   1.107   1.360   1.323   1.263   1.194   1.079
  ```

  The file's remaining four lines are the |score| quantiles and the two gains: each vector at its own single K,
  +0.00152266 +/- 0.00009915; each at its own K per phase bucket, +0.00096203 +/- 0.00009033, the selection's figure.
  The candidate's scores fall against the start's at low phase (slope 0.883 at phase 0 to 3) and rise at high phase
  (1.090 at 20 to 23), the direction DEC-379 (c) read on the first candidate at 0.79 and 1.155.
- **DEC-371 (7)'s truncation bound.** The bound DEC-371 (7) names is 3.875 (3 x 23/24 + 1 while the curve is live and
  tempo 0, S122's phase 2), a bound on the raw difference between the tuner's smooth score and the engine's exact one.
  `adocs/data/S126_goldens.txt` section 10 read it on the paste over S083's corpus (6226944 rows, not T0's corpus):
  the largest raw difference is 3.736308, under 3.875. The scan's own worst, the taperings' loss alone since DEC-355
  (`tools/tuner_trace.hpp` `taperings_loss`), is 2.875, with 0 rows past their own bound (`tools/tuner_trace.hpp`
  `truncation_bound`).
- **`eval_spread` at the candidate** is not owed by DEC-371's words and was not read; the research pass named it.

**The manuals and the provenance record**, read for K, the pawn's and the queen's values and the fit's corpus. Two
sentences the landing made false are corrected. In `MANUAL.md`'s known-bugs entry on the reported score, the constants
"have been refitted twice since" now names S126 as the third refit. In `DEV_MANUAL.md`, "the file reads 983" for
`QUEEN` now reads 1011 since `d011b158`. Two more were false before the close and are corrected by the coordinator's
ruling. `DEV_MANUAL.md`'s "That fit is the one in `eval_tables.hpp` today", false since S065, now says it was S028's,
the first, and that the file's fit today is the one the provenance record's row names. `adocs/data/S385_provenance.py`'s
row for `src/eval_tables.hpp` named S083's fit and the re-anchored queen; it now names T0's fit (tuner `f75e546`,
6064697 rows of 132716 games, K 1.3083, `LAZY_EVAL_MARGIN` 300, held out 0.081218 to 0.079386), each figure with
its tracked source, and keeps S083's fit in its note. `adocs/data/S385_provenance.tsv` is that script's table at
`7f54092` and stays as written: it no longer reproduces from the script at that commit, and has not since rows
were added after it. The rest stands: the corpus paragraph "Since S126 the corpus the shipping weights descend from" (K
1.3083, `f75e546`, 6064697 rows, 132716 games); `MANUAL.md`'s pawn at 99 since S126 in `QsFutilityMargin`'s and
`ProbCutMargin`'s rows, and `CorrHistMax` 0 to 99; code-style rule 15's "the pawn is 84 at line 17", which is pinned
to `2f874677`.

### The accepts at the close, 2026-12-11, one by one

The header's `accepts:` as the 2026-12-01 amendment replaces it clause by clause (DEC-371, DEC-373), with DEC-376,
DEC-387 and DEC-393 read into it. Each against what exists now.

- *The corpus* (DEC-349 (5), DEC-371 (1), DEC-373 (2), DEC-387 (1)): S122's law-correct corpus less DEC-373's 406 games
  and less rule H's games, 6064697 rows of 132716 games, sha256 `8edc7167...` (`adocs/data/S126_filter.txt`,
  `adocs/data/S126_l2_filter.txt`); the emitted header names that file and digest. **Holds.**
- *The guard before the fit* (DEC-371 (1), DEC-387 (5)): 12000 fresh games of `f75e546`'s `datagen`, seeds [2027140000,
  2027152000), read once for the chosen fit: `guard: pass`, d_guard +0.00157327 +/- 0.00009970 against 0.00016401,
  condition 2 0.00011719 against 0.00037094 (`adocs/data/S126_sprt.sh`'s header, from the reading sha256 `57e90da5...`).
  **Holds.**
- *The held-out figure* (DEC-371 (1), DEC-387 (3)): early stopping on the fixed set's qs view less H's games, the fixed
  file read beside it (+0.00182498 +/- 0.00011482 and +0.00203970); S122's side sample beside it (+0.00096203 +/-
  0.00009033 by game in the selection). **Holds.** *The density reading*, every qs row of the same training games, read
  beside the candidate (DEC-371 (1)), as DEC-443 narrows it: **read, a finding.** The density fit, on 14550543 rows of
  exactly the corpus's 132716 games, stopped on patience at best epoch 4400. On the early stop's file it reads 0.078629
  against T0's 0.079375: d +0.00074526 +/- 0.00010566 by game over 11548 games, more than m 0.000082, **a finding**
  (DEC-371 (1)), **ruled by DEC-444**: the landed refit stays as played and S126 closes on it; the finding is filed as
  S457, not started, its place before the release put to the owner (DEC-392 (1)) and carried out of phase one by name
  until he rules (DEC-394) (`density`, "The readings at the close, taken 2026-12-11").
- *The provenance stamp* (S077): the emitted header names engine `f75e546`, the corpus's sha256, rows and bytes, K,
  seed, split and freeze list (`fit.hpp`, sha256 `858d3a65...`, named in `adocs/data/S126_goldens.txt`'s header).
  **Holds.**
- *The SPRT* (DEC-371 (10)): H1 on 2026-12-05, recorded with DEC-220's block in `d011b158` (`adocs/data/S126_sprt.log`).
  **Holds.**
- *Early stopping on the held-out split* (DEC-371 (5)): T0 "stopped patience, cap 20000, best epoch 3800, validation
  0.081218 -> 0.079386, train 0.081924 -> 0.080544" (the fit's `read.txt`): converged by patience before the cap.
  **Holds.**
- *A group driven to zero* (DEC-371 (7)): the fit's movement reading prints "movement: 43 groups, 0 zeroed, 0 frozen
  moved", and the fit's zeroed-group stop (`S126_refit.sh`, `STOP zeroed`) did not fire; re-derived at the close as
  `adocs/data/S126_movement.txt`, the same table byte for byte. **Holds.**
- *(2) the freeze*: 1125 free, 6 tied, 18 shipped constants frozen and the 65 that do not ship (section "What the refit
  fitted"). **Holds.** *(3) and (12)*: `--hold-levels`, "levels 8 of 8 mobility levels held by projection" in the
  emitted header. **Holds.** *(4)*: K 1.3083 fitted once at HEAD's constants and held (`adocs/data/S126_l2_k.log`); the
  audit before the fit, rank 1084 and nullity 47 as DEC-376 (1) restates it (`adocs/data/S126_l2_audit.txt`). Those
  clauses hold; the clause "re-read at the candidate as the scale reading" (`kcheck` form) is read at the close:
  the frozen tuner reproduces 1.3083, K_cand 1.3076 at margin 300, K_start over K_cand 1.0005, beside the five piece
  values (`k`, "The readings at the close, taken 2026-12-11"). **Holds.**
  *(5) and (14)*: the audit and the linear five's R^2 before the fit (largest 0.9916 on the filtered corpus, frozen, the
  restart's item 2; phase 2's `adocs/data/S126_ks_r2.txt`) **hold**; after the fit, `collinear` read C2's 5 pairs at
  fresh e +0.00000567 +/- 0.00000196, past one error, so, read whole as the rule reads it, C2 did not move apart at flat
  gain (the queen's three read flat: C3 collapses them alone, C1 holds them with the queen's 21 to 24, both deciding
  nothing), and `audit` at the candidate passes the rule written before the fit, rank 1084 and nullity 47 (both in "The
  readings at the close, taken 2026-12-11"; neither a finding). **Hold.** *(13)*: the six shipped ties, 6 cells tied
  (`adocs/data/S126_ties.txt`). **Holds.** *(6)*: the
  margin's fixed point, round 1 at 275 picking 300, round 2 holding 300; the clamp binds on
  0.142 % of rows against the 1.000 % stop (`adocs/data/S126_goldens.txt` section 3). **Holds.**
- *(7) Reported before and after.* In the tree: K (held, so no ratio at the fit); the fixed set's loss at the start
  (0.081219 held out, restart section) and the gain at the decided vector; the gain on both side samples by game; the
  five piece values; the margin and its bound share; the truncation bound and `truncation_scan`'s worst
  (`adocs/data/S126_goldens.txt` section 10: 102 rows past 2.8, worst 2.875, 0 past their own bound), with the bound
  3.875 now stated beside them. Read at the close (each in "The readings at the close, taken 2026-12-11"): per group
  the L2, the largest move and the columns moved by 1 or more, `adocs/data/S126_movement.txt`; K re-read at the
  candidate and its ratio, 1.3076 and 1.0005 (`k`); the held-out loss at the rounded vector as the engine's exact
  score, 0.079375 against 0.081200 at the start and the float best's 0.079386 (`exact`); `feature_audit` at the
  candidate, passing (`audit`); and, from DEC-379 (3), K per phase and the score slope copied from the selection's
  `scale.txt`. Before the close none of the first four was in the tree. **Holds.**
- *(8)*: the filter replaces relabelling; the games adjudicated at 2000 cp stay and are counted (phase 5, item 1).
  **Holds.**
- *(9) Guards*: every golden by its script (`adocs/data/S126_goldens.txt` sections 1 to 15); the owner's stops held
  (`EXACT_FLOOR` 162 against 157, `MATE_IN_THREE_FLOOR` 12 against 11, no mate-carry ceiling rising, section 6 and 7;
  the 1e-6 recurrence ruled by route 4, DEC-406); `CorrHistMax`'s range with `PAWN` (section 2); the stand-pat cases at
  offsets from `QUIET_ROOK_EVAL` (section 1); `POSITIONAL_ROOM` green (section 11); `tools/gate_extra.sh` and the Debug
  self-play on the staged tree before the run (the restart's "2026-12-04, after `gate_extra`" and section 11; the
  landing's own gate_extra, item 7). **Holds.**
- *(11) `2026-09-10_adversarial-F24`*: on (6) and the tree's clamp: the clamp differentiated exactly since S262,
  `tests/test_tuner_gradient.cpp` "the clamp's derivative is exact where it binds" green at `CLAMP_PUSH` +80 in five
  configurations (`adocs/data/S126_route4_tables.txt`), +80 binding 19 rows (`adocs/data/S126_goldens.txt`, section
  15, "the landing by route 4"), the share 0.142 % at the candidate's margin 300. **Holds.**
- *`2026-12-01_plan_adversarial-F04`* (`closes:`): its resolution, the full refit on the law-correct corpus as its own
  SPRT, is the SPRT above, landed in `d011b158`. **Holds.**
- *The second tier* (DEC-141; the landing moves `src/search_params.hpp`'s `LAZY_EVAL_MARGIN`, which the search reads):
  the Debug self-play, 8 games at 4+0.04 with `build-debug/src/chesso` on both sides, `Assertion` 0 in the log and the
  console, on the 2026-12-04 paste on `20a120a`, whose `src/` equals `162777c`'s with the played diff applied, the
  landed `src/` tree `da365d56` (`adocs/data/S126_goldens.txt` section 11; item 2 above); `tools/gate_extra.sh`, all six
  stages, `GATE-EXTRA-DONE 6 stages 2947 s` on the landing's staged tree (item 7). No pruning, reduction or extension
  rule is added, so no new guard or mutant is owed; M06a and the six phase-2 mutants killed (item 6). The evaluation
  terms' family rule (DEC-259) binds no new term: no term is added (`excludes:`). The close's two commits touch no code:
  `e1087601` no `src/`, `f527d633` comment text only with the object code identical (below), so they owe no second-tier
  run of their own; the record above covers the code that ships. **Holds.**
- *`excludes:`*: no term added or changed. **Holds.**

**Closed, 2026-12-12.** Every accept is read. DEC-371 (1)'s density reading is a finding, ruled by DEC-444 (`density` in
"The readings at the close, taken 2026-12-11"; the walk's *The held-out figure*). (4), (5)'s after-fit check and (7),
which did not hold when this walk was first written, are read at the close and hold (above). None is re-worded or waived
here. The coordinator's ruling of 2026-12-11: every reading DEC-371 pre-registered is read before the stamp, none is
dropped. Each item it set before the stamp is in the tree or made:

- **The six readings**, taken at the close by `adocs/data/S126_close_readings.sh`, a script that comes with the close
  (in the tree with the pre-registration above), with their pre-registration written into this file before the first is
  run: `k`, K re-read at the candidate and its ratio; `exact`, the held-out loss at the rounded vector as the engine's
  exact score; `audit`, `feature_audit` at the candidate; `collinear`, (5)'s after-fit check; `movement`, the per-group
  table as a data file; `density`, DEC-371 (1)'s reading. All six are taken and recorded in `e1087601`: five are not a
  finding, and `density` is a finding, ruled by DEC-444 (S457 filed, not started, put to the owner). Taken.
- **K per phase and the score slope** of DEC-379 (3), carried by DEC-387 (6): the figure copied from the selection's
  `scale.txt`, with that file's sha256. Copied.
- **(7)'s truncation bound**: one sentence stating it beside `truncation_scan`'s worst. Written.
- **The provenance comment above the piece-square tables in `src/eval_tables.hpp`**, which named S083's fit and a pawn
  at 78: corrected in `f527d633`, "Correct the fit comment above the piece-square tables", a comment-only commit on
  `e1087601`. Its proof, taken by the coordinator 2026-12-11 23:52:03 to 23:53:38 on the parent
  (`.tuning/coord/S126/close/proof.log`, sha256 `d3f0157c...`): `tools/object_identity.py` "release objects
  byte-identical: 21 of 21", "tune objects byte-identical: 21 of 21", "OBJECT-IDENTITY: identical", exit 0; bench
  4299093 in the release and the tune build; `tools/search_bench.py` the same nodes and best moves as the parent's
  binary at depths 9, 10, 11 and 12. That binary, `.tuning/coord/S126/close/chesso_parent` (sha256 `4d2ac440...`),
  carries the id `Chesso 35720267-dirty native` (read by `strings`). Its mtime, 2026-12-11 23:36:12, falls in the build
  that `.tuning/coord/S126/close/gate_b4.log` (sha256 `0099a233...`) opens at 23:36:08, which links `src/chesso` at its
  step 7 of 55. That gate ran on the readings' commit message with the readings staged, where `tools/gate.sh` refuses
  unstaged changes, and read no `src/` change, so the build compiled `35720267`'s `src/`, tree `da365d56`, which
  `e1087601` holds unchanged. The file's birth time, 23:51:48, with the mtime kept, makes it a copy made after the gate,
  the coordinator's, of which no log exists. That it is that build's binary is read from these times and not recorded;
  object identity and the bench do not use it. After it, `adocs/data/S423_findings.py --rev HEAD` reads "rows 101,
  missing 0", exit 0. Landed.
- **The archives**, the coordinator's at the close (DATA, DEC-235), in the owner's archive since 2026-12-12 00:09, each
  verified there by `sha256sum -c` against its sidecar: `chesso_S126_boundary_2026-12-11.tar.xz`, the three boundary
  runs (8148824 bytes, sha256 `47a1fcabbeecf32d740c74cb52d4f882de0c2df39dd8a78221885f654dcafe2f`), and
  `chesso_S126_close_2026-12-11.tar.xz`, the close's readings, every file of their stage directories and both consoles
  but the 1.1 GB density rows (103 files, 2632044 bytes, sha256
  `e73983d4501926f4295f5a1f5cdf57a846645c3eff161bfe2f22101fa3896b72`). Made.
- **The gates**, `tools/gate.sh` by the coordinator, both builds' fast suites and the format check: on `e1087601`,
  2026-12-11 23:36:08 to 23:51:25, 107 of 107 in each build, none skipped, `GATE-DONE 4299093 (no src/ change, no
  signature owed)`, exit 0 (`.tuning/coord/S126/close/gate_b4.log`, sha256 `0099a233...`); on `f527d633`, 23:53:48 to
  2026-12-12 00:08:53, 107 of 107 in each build, none skipped, `GATE-DONE 4299093 (no functional change)`, exit 0
  (`.tuning/coord/S126/close/gate_comment.log`, sha256 `b42afc1d...`). Green.
- **The manuals**, read again at the close, 2026-12-12, at `f527d633`, each search a `git grep -n -E` over
  `DEV_MANUAL.md` and `MANUAL.md`:
  `S126.*(in progress|plan_current|stays open|is open|owed|until|pending|not yet|will )|(in progress|plan_current|owed|until|pending).*S126`,
  then `S457|DEC-444|DEC-445|full-density|density reading`, then `S083's fit|a pawn at 78|pawn 78|78 cp`. Of the 108
  lines of `DEV_MANUAL.md` and 8 of `MANUAL.md` that name S126, the first matches 13 in `DEV_MANUAL.md` (twelve rows of
  the goldens table, each a golden S126 moved, held or read, and "From S083 until S126 the corpus ...") and two option
  rows in `MANUAL.md` (`LmrDeeperMargin`'s, whose "99 since S126's" stands beside "until 2026-09-18", and
  `LazyEvalMargin`'s "275 until S126's refit decided 300"), each a past or current fact and none saying the step is open
  or owes anything; the second matches nothing; the third finds only `DEV_MANUAL.md`'s histories of S083's paste and
  fit, no quote of the comment `f527d633` corrects. The close changes no flag, default, output or command, so nothing
  further is owed. Read.

The release's gauntlet is S389's (DEC-392 (1)).
