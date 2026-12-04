id:         S388
goal:       the release tree passes everything the project has, run once after the last change to `src/`, `cmake/` and `CMakeLists.txt`: the TESTS gate in both builds, `tools/gate_extra.sh`, the Debug self-play and a full mutation pass over `tools/mutants/`
accepts:    (1) the tree is frozen first: the commit this file names is the last before the cut to touch `src/`, `cmake/` or `CMakeLists.txt`, and S392 checks `git diff --quiet <this commit> <release commit> -- src cmake CMakeLists.txt`; (2) the TESTS gate in both builds and the format check green at that commit; (3) `tools/gate_extra.sh` ends `GATE-EXTRA-DONE` with every stage it has, its log under `adocs/data/`; (4) the Debug binary self-plays four rounds of `fastchess` at 4+0.04 (DEC-141) and its log holds no `Assertion`; (5) `tools/mutation_check.py` over every mutant in `tools/mutants/` (265 at `19bc864`), detached with its terminal marker and a watcher with four exits (WATCHERS), on a night (DEC-155): every row's verdict is its mutant's `expected`, and a survivor is filed as a step, named here, closed and the pass re-run over the rows it covers before S392 starts -- never answered by editing an `expected`; a survivor whose fix touches only `tests/` re-runs the rows it covers; **a fix that needs `src/` unfreezes the tree and restarts this step from (1)** on the commit that lands it; such a fix that leaves node counts and best moves identical is proved by INV-6 and lands `No functional change`, and one that alters play is decided by its own SPRT (MEASUREMENT), and if it lands the release is no longer the engine DEC-389 read, so S389 is then owed whatever S126 read; the run's results table under `adocs/data/`; (6) the bench total at that commit recorded here, the figure S390's notes quote
touches:    adocs/data/ (the logs and the mutation table), adocs/plan_todo/S388_final_second_tier_and_mutation_pass.md
excludes:   any change to `src/`, `tests/` or `tools/` -- a red stage or a surviving mutant is a step of its own, after which this step re-runs what it covers; any match or SPRT
decisions:  DEC-061, DEC-141, DEC-142, DEC-155, DEC-167, DEC-392, DEC-394
closes:
paused_by:
author:
done:

## Why

DEC-141's second tier and S196's mutants were each run against the step that added them, on a tree that has since
moved many times. The 2026-09-22 note in `status.md` ("Parked") records the case: S188's partial pass found S097's
E21 unpinned by a deeper tree, and the rows outside it were unproved. A version is the one tree that should carry
every guard proved on itself.

## Order and price

After S387, before S366's night and the release gauntlet, so that a guard found dead is fixed before thirty hours of
games are played on the tree. Machine, measured where it can be: `gate_extra.sh` took 2541 s at S368's landing
(`GATE-EXTRA-DONE 6 stages 2541 s`, 2026-12-04); the Debug self-play is minutes. The mutation pass: 265 rows at the
175 and 203 s a row of S118's two runs (`adocs/data/S118_mutants.txt`, a fast label of 50 tests) is 12.9 to 14.9 h,
and at the 240 s a row the 2026-09-22 note used, an estimate, 17.7 h; the fast label holds 78 tests now, so the
measured rows are a floor. Over four hours: a night, or two nights split by `--only` lists.
