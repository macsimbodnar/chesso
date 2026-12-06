id:         S410
goal:       `test_tuner_gradient`'s clamp case counts a curve input as heard only above a stated floor, so a rounding residue of the gradient's own arithmetic cannot stand in for a row that moves the input
accepts:    (1) the case's hearing test reads each curve input's gradient against a floor in place of `!= 0.0`; the floor is a golden named at its site with the script that re-derives it (DEC-142), placed between the residues and the real gradients S407 read (at most 6.78e-20 against at least 4.08e-7 on `49af12c`), both ends re-read on the tree the step lands on; (2) the same rows are heard in GCC Release, GCC Debug, portable Release, clang Release and clang Debug, the counts recorded under `adocs/data/`; (3) a mutant that leaves a curve input heard only through a residue is killed, observed red, and the case as it stands today is shown to pass that mutant; (4) the case's 1e-6, its exact-zero check on the clamped block, the step h, the fixture and `CLAMP_PUSH` do not move; (5) the TESTS gate in both builds and the format check green; `DEV_MANUAL.md`'s goldens table gains the floor's row; `MANUAL.md` checked; no `src/` change
touches:    tests/test_tuner_gradient.cpp, adocs/data/ (the floor's script and the counts), DEV_MANUAL.md
excludes:   the bound, the step, the fixture rows and `CLAMP_PUSH` (S394 and the owner's ruling on S407's question); the form of `check_differences()` (S407's option D, the owner's); `tools/`; `src/`
decisions:  DEC-142, DEC-171, DEC-371
closes:
paused_by:
author:
done:

## Why

S407 found that builds which contract a multiply and an add count 18 unbound fixture rows as hearing a curve input
that GCC Debug does not count, 20 on S126's landing: the gradient's own fused arithmetic leaves residues of at most
6.78e-20 on those inputs, and the case asks `!= 0.0`. Today every curve input is also heard by a real gradient, at
least 4.08e-7 in both builds (`adocs/data/S407_mechanism.txt`), so no check passes on a residue yet. The next refit
or fixture change can leave an input whose only hearing is a residue, and the case's non-vacuity clause would pass
on it in one build and fail in another. Filler under DEC-171: a test's non-vacuity, not play.

## Order and price

After S126 closes, and after the step that takes S407's option D where the owner takes it: all three edit
`tests/test_tuner_gradient.cpp`, and the floor's two ends are read on the tree those leave. With S394, which
re-derives the same case's `CLAMP_PUSH`. Agent work; one compile window for the five configurations and the TESTS
gate.
