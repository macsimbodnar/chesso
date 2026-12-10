id:         S430
goal:       the weekly Debug stage runs every cheap fast test that makes moves, chosen by a ctest label, and `test_tuner_gradient`'s main entry at the unchanged 1e-6 (the owner, DEC-416 (c) and DEC-406)
accepts:    (1) a ctest label names the Debug stage's tests in `tests/CMakeLists.txt`: today's six, the seven cheap fast binaries and the two script tests S362 found making moves; `test_leaf_walk` is not in it and the stage's text says why; (2) `tools/gate_extra.sh`'s Debug stage selects by the label, and its test sees a labelled test run and an unlabelled one not run; (3) `test_tuner_gradient`'s main entry joins the stage at the unchanged 1e-6, after S422, with a planted red seen red by the stage; (4) the stage's time is stated beside S362's reading of about 88 s more a week; (5) the stage's list in `DEV_MANUAL.md` follows; DEC-167 (2) is amended by the decisions cited
touches:    tools/gate_extra.sh, tests/CMakeLists.txt, tests/, DEV_MANUAL.md
excludes:   the Release and sanitizer stages; `test_leaf_walk` under Debug; any change to a test's assertions
decisions:  DEC-416, DEC-406, DEC-167, DEC-141
closes:
paused_by:
author:
done:

## Why

`gate_extra.sh`'s Debug stage is the only place `src/`'s asserts run, and it runs six binaries; S362 found eight
more fast binaries and two script tests that make moves, and S407 found that no gate runs `test_tuner_gradient`
under Debug, where it read red on `49af12c`. The owner chose option C and a route with D (DEC-416, DEC-406).

## Order and price

Filler (DEC-171), after S422. One compile window in Debug.
