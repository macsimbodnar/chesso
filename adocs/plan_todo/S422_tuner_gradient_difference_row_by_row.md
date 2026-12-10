id:         S422
goal:       `check_differences()` in `tests/test_tuner_gradient.cpp` forms each column's difference row by row, without the double sums' rounding, at the unchanged 1e-6; S126's landing follows it (the owner, DEC-406)
accepts:    (1) the form is S407's D(iv), the row-by-row difference, with no `fma`, no `volatile` and no `long double`; D(iii) is stated in the step file with S407's reading of it; (2) on the workstation every column of the five cases that call `check_differences()` reads within 1e-8 of D(iii) and of S407's `__float128` reading (`adocs/data/S407_probe.cpp`), in GCC Release, Debug and portable and clang Release and Debug; (3) every case is green in all five on the tree the step lands on; (4) S407's planted-error reading (`adocs/data/S407_v3_tables.py`, section 6) is re-run on the form: no plant of 1.5e-6 or more that today's form reads red reads green, but for a column whose truncation offsets the plant, named, and the planted-error case's two plants still read red; (5) one check holds the form's mean within a stated number of ulps of `error_range`'s at each case's weights; (6) a mutant reverting to today's double sums is killed and the step names where (on the tree in force S407 read it red only in GCC Debug and portable; on S126's landing in every configuration), and a mutant rounding each side to one double mean is read on both trees; (7) `adocs/data/S083_tuner_preconditions.cpp`'s clause (3) takes the same form and `CLAMP_PUSH` is re-derived by it (DEC-142); the pair programs whose rounds read today's difference keep their copies with the reason stated, or move, re-derived; every other golden that reads the cases is re-derived by its script; (8) the Mac's reading of the five cases is handed to S403 as a clause, named in the stamp; (9) both gated builds green, no `Bench:` change
touches:    tests/test_tuner_gradient.cpp, adocs/data/S083_tuner_preconditions.cpp, adocs/data/, DEV_MANUAL.md, adocs/plan_todo/S403_gate_tree_part_on_the_mac_bash_3_2.md
excludes:   the bound 1e-6, the step h, the fixture's rows (S126's landing adds its one pair), `tools/`, `src/`; the Mac's reading itself, which is S403's; S126's landing
decisions:  DEC-406, DEC-371, DEC-316, DEC-142, DEC-167
closes:
paused_by:
author:
done:

## Why

S126's landing reads two cases of `test_tuner_gradient` red in every configuration (parameters 1132 and 1163).
S407 found the cause: on a column with a tiny gradient, one rounding of a side's summed error is a large relative
error. It read D, the same difference formed without that rounding, green on four trees in five configurations.
The owner ruled route 4 on 2026-12-10 (DEC-406): this step first, closing on the workstation, then S126 with the
one pair for 1132. The step's text is S407's proposed step 1 (`adocs/plan_done/S407_debug_reading_of_tuner_gradient.md`,
"Proposed steps"), with its costing under "D's step, costed whole".

## Order and price

Before S126's landing, which is rebased onto it. One agent step of a few hours by S407's estimate, not measured;
the TESTS gate in both builds; no second tier (DEC-141's triggers are not touched), no match.
