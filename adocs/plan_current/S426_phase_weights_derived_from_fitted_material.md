id:         S426
goal:       the game-phase weights are derived from the engine's own fitted material values, at one definition both sites read, and the change is decided by SPRT (the owner, DEC-413)
accepts:    (1) the derivation is stated before any game: which fitted values it reads, the formula, the rounding, and what it gives, written by a script under `adocs/data/` that reads the tree's tables; (2) `phase_value` in `src/eval_tables.hpp` and `men_in_phase_units` in `src/evaluation.cpp` come from one definition, and what moves with it is listed by tool: the taper's total, S124's endgame cell boundaries, the mop-up gate, the tuner's phase column and the phases stored in the corpora; (3) if the derived weights equal today's, the step proves the change neutral (INV-6) and records the origin; otherwise one SPRT with non-regression bounds pre-registered under DEC-143, the three outcomes and the abort rule stated, the Debug self-play and the mutation pass DEC-141 asks where the evaluation's accumulators change; (4) on H0 nothing lands and the question returns to the owner with the reading; (5) the fit of the weights is carried to phase three by name in `adocs/plan.md`; a zero is recorded as zero
touches:    src/eval_tables.hpp, src/evaluation.cpp, src/evaluation.hpp, tools/, tests/, adocs/data/, adocs/specs.md, DEV_MANUAL.md
excludes:   a fit of the weights by the tuner, which is phase three's; any other evaluation term
decisions:  DEC-413, DEC-084, DEC-105, DEC-143, DEC-141
closes:
paused_by:
author:     Opus 5.5 subagent, briefed by the coordinator (DEC-185): part one written 2026-12-17 in the worktree `chesso-s426`, nothing built; round two the same day on S411's tree
done:

## Why

S385's finding on `phase_value`: `{0, 1, 1, 2, 4, 0}` has been in the engine since S009, no fit has touched it and
nothing states where it comes from, against DEC-084 as amended by DEC-105. The owner ruled on 2026-12-10 that the
weights are derived now from the engine's own fitted values and fitted in phase three (DEC-413).

## Order and price

After S126's landing, since the derivation reads the refitted values and the SPRT's reference is the landed
engine; before S386. One step and, unless the weights come out equal, one SPRT.

## Three landings (the coordinator's ruling, 2026-12-17)

So that nothing rides with the match, the step lands in three commits, stacked:

- **A, the neutral change.** One definition of the phase, the tools and tests written in T, this file moved here with
  its record up to the neutral readings. `No functional change` by INV-6. It lands whatever the match says.
- **B, documents only, before the first game.** The derivation script and its output, the pre-registration,
  `adocs/data/S426_sprt.sh` with `ref` A's commit, the README rows, S462. Nothing in it is red on the tree without
  the weights; `test_s426_phase` is not in it.
- **C, the weights, the candidate.** `phase_value` and `GAME_PHASE_MAX` in their two files, the tests and goldens
  they move, the tools that follow, the `test_s426_phase` entry. The match plays C's tree against A; on an H1 C lands.

## Work, part one (2026-12-17, nothing built): the neutral change

**One definition (accept (2)), the neutral change.** `men_in_phase_units()` reads `phase_value`. A static_assert
holds `GAME_PHASE_MAX` to the start's sum, another holds a knight and a bishop to one weight, `MINOR_UNITS`. The
mop-up gate is "more units than a minor, knights alone excepted" and the endgame cells' column is `d <= 0`,
`d <= MINOR_UNITS`, more; at today's weights both are today's code. The tools' bounds are written in T:
`tuner_trace::truncation_bound()` and `test_eval_trace`'s `plain_bound` as 3 (T - 1) / T and
(T F - 1) / (T F), bit-identical at 24; `truncation_scan`'s usage line computed; `datagen`'s five bands over
0..T; `feature_audit`'s occurrence bands and its KBN identity computed; `error_profile.py`'s bands as shares of
its total. `S192_anchors.py` reads `phase_value` and the total from `src/`: 10 of 10 on its base, S411's tree on
`e3d8f988`, and on A, by `git archive` of each. Comments that stated 24, 23/24, 3071/3072 or 69/24 as current are
written in T. Expected INV-6: bench 4299093, `search_bench`
identical at depths 9 and 12 against the parent (part two, N3 and N4).
