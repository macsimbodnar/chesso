id:         S422
goal:       `check_differences()` in `tests/test_tuner_gradient.cpp` forms each column's difference row by row, without the double sums' rounding, at the unchanged 1e-6; S126's landing follows it (the owner, DEC-406)
accepts:    (1) the form is S407's D(iv), the row-by-row difference, with no `fma`, no `volatile` and no `long double`; D(iii) is stated in the step file with S407's reading of it; (2) on the workstation every column of the five cases that call `check_differences()` reads within 1e-8 of D(iii) and of S407's `__float128` reading (`adocs/data/S407_probe.cpp`), in GCC Release, Debug and portable and clang Release and Debug; (3) every case is green in all five on the tree the step lands on; (4) S407's planted-error reading (`adocs/data/S407_v3_tables.py`, section 6) is re-run on the form: no plant of 1.5e-6 or more that today's form reads red reads green, but for a column whose truncation offsets the plant, named, and the planted-error case's two plants still read red; (5) one check holds the form's mean within a stated number of ulps of `error_range`'s at each case's weights; (6) a mutant reverting to today's double sums is killed and the step names where (on the tree in force S407 read it red only in GCC Debug and portable; on S126's landing in every configuration), and a mutant rounding each side to one double mean is read on both trees; (7) `adocs/data/S083_tuner_preconditions.cpp`'s clause (3) takes the same form and `CLAMP_PUSH` is re-derived by it (DEC-142); the pair programs whose rounds read today's difference keep their copies with the reason stated, or move, re-derived; every other golden that reads the cases is re-derived by its script; (8) the Mac's reading of the five cases is handed to S403 as a clause, named in the stamp; (9) both gated builds green, no `Bench:` change
touches:    tests/test_tuner_gradient.cpp, adocs/data/S083_tuner_preconditions.cpp, adocs/data/README.md, adocs/data/S422.sh, adocs/data/S422_probe.cpp, adocs/data/S422_xbuild.py, adocs/data/S422_mutant.py, adocs/data/S422_tables.py, adocs/data/S422_tables.txt, adocs/data/S422_console.txt, DEV_MANUAL.md, adocs/plan_todo/S403_gate_tree_part_on_the_mac_bash_3_2.md
excludes:   the bound 1e-6, the step h, the fixture's rows (S126's landing adds its one pair), `tools/`, `src/`; the Mac's reading itself, which is S403's; S126's landing
decisions:  DEC-406, DEC-371, DEC-316, DEC-142, DEC-167
closes:
paused_by:
author:     Opus 5.5 subagent, 2026-12-10, briefed by the coordinator (DEC-185)
done:       2026-12-10 21:22 CET, by the subagent in the worktree `chesso-s422` at `2f874677`, staged, nothing committed; the coordinator commits. (1) D(iv), `central_difference()`, no `fma`, `volatile` or `long double`; D(iii) stated with S407's reading. (2) every column of the five cases within 5.87e-14 of D(iii)'s and `__float128`'s reading in gR, gD, gP, cR, cD (`adocs/data/S422_tables.txt` section 2). (3) all five green in all five; red first: gD and gP read the factor case 6.53854e-6 at 484 before the change. (4) no plant of 1.5e-6 or more read green (7 before); the offsetting column is S407's 1132 at -1.5e-6 on the landing (U6); the two plants red. (5) `MEAN_ULPS` 64, read at most 1 ulp. (6) m1 killed in gD and gP, not in gR, cR, cD; m2 not killed on this tree; the landing's readings are S407's (U1, U4); m3, read in gR only, killed by the five mean checks. (7) clause (3) in the case's form, `CLAMP_PUSH` re-derived +50; `S124_factor_gradient_rows.cpp` keeps its copy (reproduces; moved, picks none), `S101_gradient_rows.cpp` re-run (reproduces). (8) the Mac's reading proposed as S403's item (14). (9) both gated builds 103 of 103, format silent; `src/` untouched, no `Bench:` change.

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

## The form, accept (1)

**D(iv), the row-by-row difference**, in `tests/test_tuner_gradient.cpp`. `residuals()` gives, row by row in index
order, `target[row] - sigmoid(score(model, data, row, params), k)`, `error_range()`'s own statement for one row.
`central_difference()` takes the residuals u at saved + step and d at saved - step, restores the column, and returns
the double sum over rows of `(u[i] - d[i]) * (u[i] + d[i])`, over n and over twice the step. No `fma`, no `volatile`,
no `long double`, no compensation; the product is written plainly, so a build may fuse it into the add.
`check_differences()` keeps its signature, loop, B1's step, metric and result, and takes `numeric` from
`central_difference()` in place of the two `error_range()` calls; all five cases call it as before.

**D(iii), the other form, not taken.** Each side's residuals summed into a (sum, compensation) pair by Neumaier's sum
over exact squares: the rounded square p = d * d kept from contraction (S407's probe stores it through a `volatile`)
and its rounding error `fma(d, d, -p)` added into the compensation; the two pairs differenced before the division by
n and by twice the step. **S407's reading of it**: within 3.2e-16 of the `__float128` difference over every column,
case, tree and configuration read, the same worst as D(iv) everywhere, and never in disagreement with D(iv) on a
plant (S407, U4 and U6). It needs `std::fma`, a libm call where the ISA has none, and a store the compiler cannot fuse.

## Work

Tree: the worktree `chesso-s422` at `2f874677` with this step's change in the working tree, on the workstation
(i7-8700K, GCC 13.3.0, clang 22.1.8 with libc++). Configurations as S407 names them: gR GCC Release, gD GCC Debug, gP
GCC Release `CHESSO_ARCH=portable`, cR clang Release, cD clang Debug, each a scratch build directory of the worktree's
own CMake. Every number below is in `adocs/data/S422_tables.txt` (by `S422_tables.py` from `S422.sh`'s raw output,
console `S422_console.txt`, 20:49:45 to 20:59:12 CET), section named.

- **Red first** (section 1, "the tree the step started from"; the same configure and ctest commands, run before the
  test changed): gD and gP read the factor case red, `CHECK( 6.53854e-06 < 1e-06 )` at 484, 63855 assertions, in both
  runs; gR, cR and cD green, 8.30801e-7 at 435. After the change (section 1): every case green in all five, both
  runs; the gradient case 1.15992e-7 at 992 (1.15997e-7 in gD and gP), the factor case 8.56078e-8 at 484, the clamp
  case 1.03332e-8 at 913 (1.03333e-8 in cR and cD, 1.13106e-8 at 641 in gD and gP), the group case 2.00678e-9 at
  1222 (2.01502e-9 in gD and gP); the planted case's columns 1213 and 141 read 1.02e-11 and 1.49e-10 clean
  (1.26e-10 at 1213 in gD and gP) and about 1e-5 planted. 65330 assertions in gR, cR, cD and 63860 in gD, gP: five more than before, the five mean checks.
- **Accept (2)** (section 2, `S422_probe.cpp`, which asserts in every configuration and setting that the case's
  reading is `relative(central_difference(), analytic)` bit for bit, and passes): over every column of the four
  settings in the five configurations, the case's reading is within 5.87e-14 of D(iii)'s and 5.86e-14 of
  `__float128`'s, and its difference within 5.86e-14 of the `__float128` difference, relatively. The fifth case reads
  two of the gradient case's columns at its setting (section 3, S407's section 7).
- **Accept (3)**: section 1, above.
- **Accept (4)** (section 3, `S407_v3_tables.py`'s sections 6 and 7 run unchanged on the probe's DIST4 lines, "case"
  the difference before S422 and "row-by-row" the case's own): of 84760 plants at 1.5e-6 and above, the form reads
  none green; the difference before S422 reads 7 green (435 at -1.5e-6 in all five, 699 at +1.5e-6 in gD and gP), the
  same as S407 read on `49af12c` (U6). `S422_tables.txt` names six of the seven, `S407_v3_tables.py` naming at most
  six; the seventh, cD's 435 at -1.5e-6, was read by that section's loop with the cap lifted, on the same lines. On
  this tree no column's truncation offsets a plant. On S126's landing S407 named one: 1132 at -1.5e-6, one per
  configuration (S407, U6); S126's pair for 1132 is what DEC-406 lands with it.
  The planted case's two plants read about 1e-5 in all five (section 1's `planted at` lines; section 3, S407's
  section 7) and its CHECKs pass.
- **Accept (5)**: `mean_ulps()`, at each case's weights, |the double mean of the squared residuals - `error_range()`|
  over one ulp of `error_range()`, held at most `MEAN_ULPS` = 64 by a CHECK in each of the five cases. Read (section
  4): 0 ulps in 19 of 20 setting-configurations, 1 in gR's group setting; each mean at most 11 ulps from the
  `__float128` mean (the factor setting). m3 below, in gR only, reads 9.2e11 to 3.8e13 ulps.
- **Accept (6)** (section 5; `S422_mutant.py` in scratch clones of the worktree's HEAD with its diff applied, each
  built and run from the clone). **m1**, the double sums before S422: killed in gD and gP (the factor case, 6.53854e-6
  at 484, one CHECK), not killed in gR, cR and cD (8.30801e-7 at 435): the readings of the tree before the change.
  gR is the gated configuration, so the gate does not kill m1 on this tree; S430's Debug entry, once it lands, will.
  On S126's landing S407 read today's form red in every configuration, 1.18548e-5 at 1132 and 6.37971e-6 at 1163
  (S407, T1 and U1). **m2**, one compensated mean per side rounded to a double: not killed in any of the five, the
  worst 4.80351e-7 at 641 in the clamp case, which is S407's D(i) reading on `49af12c` (at most 4.80e-7, U4); on
  S126's landing S407 read D(i) red, 6.38e-6 at 1163 (S407, U4). Neither was re-read on the landing here. **m3**, an
  `error_range()` dividing by n + 1, in gR: the five mean checks red, nothing else (5 failed assertions); the
  differences read as without it.
- **Accept (7)** (section 6). `S083_tuner_preconditions.cpp`'s clause (3) takes the row-by-row difference
  (`residuals()` and the sum, as the case writes them); built by its header's line against gR's trace library and
  run from the worktree's root, the rule picks **+50**, six rows bound, every row 49.64 from the kink, finite
  differences 1.03e-8, exit 0: the case carries +50, and the sweep is S407's U10 row-by-row table for `49af12c` line
  for line. The pair programs: `S124_factor_gradient_rows.cpp` **keeps** its copy, because its rule's TARGET is the
  case's worst and its rounds run while that worst is past 1e-6, both read in the difference that picked the landed
  pairs; on this tree it prints S341's lines and `reproduces the landed pair: yes`, exit 0. A scratch copy on the
  row-by-row difference reads the base 8.56078e-8 at 484, runs no round, picks nothing and exits 1: moved, the rule
  would not re-derive the rows it picked. `S101_gradient_rows.cpp` and `S124_gradient_rows.cpp` keep theirs: their
  difference is printed after the pick, "no part of the rule". `S101_gradient_rows` run by its header's line on this
  tree reproduces its landed pair, exit 0 (the checks file has its output; 984 reads 1.68e-9 with the pair in its
  copy). `S124_gradient_rows` landed no pair (its header). `ADAGRAD_HOLD_STEP` (`S310_adagrad_step.cpp`), the
  coverage programs and `S135_gradient_rows.cpp` read no finite difference, and nothing they read moved.
- **Accept (8)**: the Mac's reading of the five cases is proposed as S403's item (14), written by the coordinator.
- **Accept (9)**: the TESTS gate, below. `src/` is untouched, so no `Bench:` change.
- No mutant under `tools/mutants/` anchors on `tests/test_tuner_gradient.cpp`.
- Programs that include the test file itself (S102's three, `S407_probe.cpp`, `S407_v2_pair.cpp`) take the new
  form when rebuilt; `S407_probe.cpp`'s "S407 distribution" asserts that the case equals the double-sum difference bit
  for bit, so on this tree it no longer reproduces its readings. They are records of their own commits and are not
  edited. Not run here.
- `DEV_MANUAL.md`: the gradient-check paragraph and the two golden rows (`CLAMP_PUSH`, `factor_gradient_rows`).
  `MANUAL.md` checked: it says nothing about the tests; unchanged.
- **The TESTS gate**, the command `AGENTS.md` states, on the staged tree in the worktree's `build/` and `build-tune/`
  (no compiler launcher), 21:03:05 to 21:21:31 CET: `100% tests passed, 0 tests failed out of 103` in each build, the
  format check silent, exit 0. The second tier is not owed: no `make_move`, `unmake_move`, generator or search change.
- `tools/plan_prose_check.py` bare, `--prose`, `--citations` and `--touches` on this file and `--gate`, and
  `tests/test_plan_citations.py`, flag nothing; `S414_index_check.py` prints `S414-INDEX-OK`;
  `S385_provenance.py` on a dangling scratch commit of the staged tree covers every path.
