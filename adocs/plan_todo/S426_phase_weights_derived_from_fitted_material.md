id:         S426
goal:       the game-phase weights are derived from the engine's own fitted material values, at one definition both sites read, and the change is decided by SPRT (the owner, DEC-413)
accepts:    (1) the derivation is stated before any game: which fitted values it reads, the formula, the rounding, and what it gives, written by a script under `adocs/data/` that reads the tree's tables; (2) `phase_value` in `src/eval_tables.hpp` and `men_in_phase_units` in `src/evaluation.cpp` come from one definition, and what moves with it is listed by tool: the taper's total, S124's endgame cell boundaries, the mop-up gate, the tuner's phase column and the phases stored in the corpora; (3) if the derived weights equal today's, the step proves the change neutral (INV-6) and records the origin; otherwise one SPRT with non-regression bounds pre-registered under DEC-143, the three outcomes and the abort rule stated, the Debug self-play and the mutation pass DEC-141 asks where the evaluation's accumulators change; (4) on H0 nothing lands and the question returns to the owner with the reading; (5) the fit of the weights is carried to phase three by name in `adocs/plan.md`; a zero is recorded as zero
touches:    src/eval_tables.hpp, src/evaluation.cpp, src/evaluation.hpp, tools/, tests/, adocs/data/, adocs/specs.md, DEV_MANUAL.md
excludes:   a fit of the weights by the tuner, which is phase three's; any other evaluation term
decisions:  DEC-413, DEC-084, DEC-105, DEC-143, DEC-141
closes:
paused_by:
author:
done:

## Why

S385's finding on `phase_value`: `{0, 1, 1, 2, 4, 0}` has been in the engine since S009, no fit has touched it and
nothing states where it comes from, against DEC-084 as amended by DEC-105. The owner ruled on 2026-12-10 that the
weights are derived now from the engine's own fitted values and fitted in phase three (DEC-413).

## Order and price

After S126's landing, since the derivation reads the refitted values and the SPRT's reference is the landed
engine; before S386. One step and, unless the weights come out equal, one SPRT.
