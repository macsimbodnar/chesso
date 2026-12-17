id:         S394
goal:       the tuner fixture's thin-margin goldens are re-derived by their own scripts on the tree S126 leaves, with each margin recorded beside its golden, and `tests/test_tuner_box.sh` reads the endgame-scale factors from the layout's own offsets instead of a hard-coded `tail -n 37`
accepts:    (1) a failing test first for the box test, the failure observed: a planted vector with one more block appended after S102's columns makes `tests/test_tuner_box.sh`'s `tail -n 37 | head -n 13` read thirteen values that are not the factors, and the test passes or fails on them by accident, seen on today's script; then the factors are found by the offsets `tools/tuner_layout.hpp` declares (`EGS_BASE` to `ENDGAME_SCALE_END`), read by a tool or a printed layout and not by a second hand-typed count, and the planted case fails for the right reason before the fix and passes after; (2) `tests/test_tuner_gradient.cpp` `ADAGRAD_HOLD_STEP` and `CLAMP_PUSH` re-derived by the scripts their GOLDEN comments name (`adocs/data/S310_adagrad_step.cpp`, `adocs/data/S083_tuner_preconditions.cpp` `clamp`), on the tree as it stands after S126 closes, each run's output under `adocs/data/` and each margin -- the hold case's smallest plain walk against its floor, the clamp case's reading against its bound, the factor case's reading against its bound -- written beside its golden in DEC-142's form; (3) never relaxed: no tolerance, bound or planted value moves; a golden its script cannot re-derive on this machine stops the step, which says why (DEC-142); (4) the TESTS gate in both builds and the format check green; no `src/` change
touches:    tests/test_tuner_box.sh, tests/test_tuner_gradient.cpp, tools/tuner_layout.hpp (only to print the offsets, if no tool already does), adocs/data/ (the scripts' outputs), DEV_MANUAL.md
excludes:   any change to what the tuner fits or how; any tolerance or bound; S365's option parsing; any fit, match or timing
decisions:  DEC-142, DEC-171, DEC-316, DEC-361, DEC-394
closes:
paused_by:
author:
done:

## Why

S102's phase-1 fast check, recorded in `git show a68d02b9:adocs/status.md` (2026-12-01 02:30) and not acted on: `ADAGRAD_HOLD_STEP` and `CLAMP_PUSH` are
rule-picked by their scripts with thin margins (the hold case's smallest plain walk 0.1133, 11 times its floor; the
clamp case 1.72e-7 against 2e-7; the factor case 8.31e-7, 1.20 under its bound), and `tests/test_tuner_box.sh`
hard-codes `tail -n 37` for the blocks appended after the factors, so the next block appended reads the wrong values.
The coordinator ruled on 2026-12-04 that both close in phase one (DEC-394): the tuner is the hand-crafted
evaluation's, and a fixture that breaks silently at the next column added is a defect of the test.

## Order and price

After S126 closes (on an H1 its paste moves these goldens again, DEC-371 (9)'s path re-runs them), beside S365.
Machine: the scripts and the gate in a compile window, minutes.
