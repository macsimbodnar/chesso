id:         S450
goal:       the refactored engine is shown not to play worse than the engine it started from, by one non-regression SPRT, and every mutant of `tools/mutants/` is killed on the refactored tree (the refactor's step 12, DEC-408)
accepts:    (1) the pre-registration, written into this file by the coordinator before the first game: candidate the commit that closes S449; reference the commit before the refactor's first `src/` commit, or, when a play-altering step (S126's landing, S426) landed inside the refactor's span, the last such landing, the refactor's commits before it covered by their own INV-6 proofs; bounds `{-5, 0}` nElo, alpha = beta = 0.05 (`./fastchess.sh --nonreg`), with DEC-143's worst-case games at 2110 games an hour (41861 games, 19.84 h, at the midpoint; 25591, 12.13 h, on a bound; the harness's cap at 40000 games, 18.96 h), the control, the book, Hash, the abort rule and the three outcomes; (2) the run and its verdict recorded under DEC-220's result block in the commit that closes the step, the log under `adocs/data/`; (3) `tools/mutation_check.py` over every mutant of `tools/mutants/` on the candidate tree: every mutant expected killed is killed and every declared equivalent survives, the table under `adocs/data/`; (4) on H0: the refactor's commits are bisected by their INV-6 proofs and bench totals before anything else starts, and the step stays open; on no verdict at the cap: recorded as none and put to the owner; (5) if the owner declined S447 and S448 at S446's checkpoint, the run is the same, candidate the commit that closes S449: the comment, dead-code and move commits of S454 and S441 to S446 still reach a time control only here
touches:    adocs/data/, adocs/plan_todo/S450_refactor_nonregression_sprt_and_mutation_pass.md
excludes:   any change under `src/`; any other match on the machine while the SPRT runs; S388's release gate, which runs on the tree S387 leaves
decisions:  DEC-408, DEC-143, DEC-220, DEC-141, DEC-266
closes:
paused_by:
author:
done:

## Why

DEC-408: nothing in the refactor is expected to cost or buy Elo, and one non-regression SPRT closes it. Each refactor
commit carries its own INV-6 or object-identity proof, which reads node counts and not time; S446's checkpoint
reads bench speed once; the SPRT is the one reading of the whole at a time control, where the speed changes of S447
and S448 count. S454 and S441 start after S126's landing, so the span holds a play-altering landing only if S426
lands inside it; the refactor's commits before such a landing are then read for speed by S446's bench and not at a
time control, and the pre-registration says so.

## Order and price

After S449 and S429's reading of the inherited lines (both on the refactored tree), before S387 and S388: the version
stamp is the last `src/` change and S388 freezes the tree after it.

Price: the SPRT is the machine's alone, 12 to 20 hours by DEC-143's formula (above), so it is scheduled for the night
(DEC-155); the mutation pass is hours of machine, after the SPRT or before it, never beside it. S388 runs the full
mutation pass again on the tree S387 leaves. No step alters play.
