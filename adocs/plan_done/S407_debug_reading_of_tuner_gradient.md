id:         S407
goal:       the Debug build's reading of `test_tuner_gradient`'s endgame-factor case explained by tool, on the tree in force (`49af12c`) and on S126's prepared a3 tree, so the owner rules on it before any bound, step, fixture, flag or test list moves
accepts:    (1) The reading reproduced on `49af12c`: a Debug and a Release build, the same compiler and arch, each command and number recorded, every failing `CHECK` of `test_tuner_gradient`'s main ctest entry listed (case, parameter index and name, the two numbers), three runs of each build to show the reading is deterministic. (2) The same four readings (Debug and Release, three runs each) on S126's prepared a3 tree -- a scratch clone under `.tuning/s407/` at `f77fd16` with `S126_landing.diff`, `S126_option_a3.diff` and `S126_flat_scope.diff` applied in that order to `src/`, `tests/` and `tools/`, documents left out only where they conflict -- and on the tree with `S126_landing.diff` alone, so the owner sees what a3 changes in each configuration; before them `git diff f77fd16 49af12c -- src tests/test_tuner_gradient.cpp 'tools/tuner*'` shown, so the base is known equal or its difference named. (3) The cause found by tool, not argued: from the Debug and Release flag sets, builds that change one flag at a time (`-O0` against `-O2` and `-O3`; `-ffp-contract=off|on|fast`; `-march=native` against none; `-fno-inline`; `-DNDEBUG`; LTO), until the reading flips with a single flag; x87 against SSE stated from the compiler's own output; then the mechanism named from the generated code or an instrumented run -- which side moves (the analytic gradient or the finite difference), by how much per row, and whether DEC-361's per-column step, the summation order or a fused multiply-add is at fault -- with every instrumented source in scratch copies under `.tuning/s407/` only. (4) The size of the effect in context: the distribution of the case's error statistic over all its 494 parameters in each configuration, how many lie within a factor of ten of the bound, and whether parameter 484 is an outlier or the tail of a cluster, from a scratch instrumented copy. (5) Nothing under `tests/`, `src/` or `tools/` changes: no tolerance, step, bound, fixture, flag or test list. (6) The question for the owner written whole in DEC-265's form (why asked; for each option what it changes, costs, risks and leaves unmeasured; a recommendation and its reason), covering at least: leave Debug unrun for this test and record why; run it in `tools/gate_extra.sh`'s Debug stage with a bound justified by measurement; pin the floating-point contraction for the test's translation unit so both configurations compute the same thing; change the statistic; and how each option meets the ruling the owner is about to give on a3. (7) The readings under `adocs/data/` with rows in `adocs/data/README.md`, the scripts that produced them beside them, re-runnable from a clean checkout; `DEV_MANUAL.md` and `MANUAL.md` checked, the conclusion stated; the TESTS gate in both builds and the format check green before the stamp.
touches:    adocs/data/ (S407_* and README rows), this step file; DEV_MANUAL.md only if a statement there is shown false
excludes:   src/, tests/, tools/, cmake/, any CMakeLists.txt; any bound, tolerance, step, fixture, flag or test list; adocs/plan.md, status.md, specs.md, decisions.md (the coordinator's)
decisions:  DEC-171, DEC-361, DEC-371, DEC-142, DEC-265, DEC-316, DEC-356, DEC-169, DEC-167
closes:
blocks:
paused_by:
author:     Opus 5.5 subagent, 2026-12-06, briefed by the coordinator; round two the same day, on the fast check's seven findings; round three the same day, on the second check's four findings and eleven notes
done:       2026-12-06 17:12 CET -- accepts (1) to (7) hold, rounds two and three included. (1) and (2): four trees (`49af12c`, S126's landing, the landing with 1132's pair alone, landing plus a3) in five configurations, two equal runs each, in `adocs/data/S407_v3_tables.txt` U1 (`S407_v3.sh`, five runs 16:01 to 17:10, the third stopped by hand under another agent's load); three of them in eight configurations in round two's T1; portable Release and GCC Debug read `49af12c` red. (3): the red needs `error_range`'s square and the score tapers unfused together, and every other score group with the square unfused reads green (T2, U2). (4): T4, T8 and U3 to U8; summed exactly, the landing's worst is 1132's O(h^2) truncation, 1.17 times under. (5): nothing under `src/`, `tests/`, `tools/` or `cmake/` changed. (6): the owner's question with S126's routes side by side (a3 alone, D alone, D and a3, D and 1132's pair), part two's options, D's four forms and the planted error; the recommendation re-derived from the table: D's step first, then S126 by D alone. (7): five round-three files and their README rows, trailing blanks stripped on 6 and 17 lines of two earlier files; `DEV_MANUAL.md` and `MANUAL.md` checked and unchanged; the TESTS gate not owed by round three (only `adocs/` changed), round two's 82/82 in both builds standing; the prose checks silent. The plant entries were not read at `-O0` or under portable, and neither clang at `-ffp-contract=fast` nor the Mac was read. Round four, 2026-12-06 17:41 CET, text only, on the third check's ten notes: S126's H1 and what waiting costs quoted; route 5 (a3 now, D after) added, and "1132's pair now, D after" shown not to exist; D's step costed whole, with the Mac as a sub-choice; `CLAMP_PUSH` explained, +60 against +80; the five plants qualified; the recommendation re-derived to route 4 with D(iv) closing on the workstation; the 3.6e-12 citation replaced by a committed bound; proposed step 2's accept and the tree in force corrected. No build, run or new reading; the prose checks silent.

## Why

Another step, tracing a GCC Debug build (`-O0`) of `49af12c`, saw `test_tuner_gradient` fail one case of eighteen:
doctest printed `ERROR: CHECK( 6.53854e-06 < 1e-06 )` in "the endgame factor's gradient is the derivative, chain rule
in", at parameter 484 of 494 over 5721 rows. The Release build the commit gate runs passes, and `tools/gate_extra.sh`'s
Debug stage does not run this test. Round two found the same red in a supported Release configuration,
`CHESSO_ARCH=portable`, which no scripted path tests. A recurrence on `test_tuner_gradient`'s 1e-6 is an owner's stop
(DEC-371 (9), DEC-344 (9), under DEC-361), and the owner is about to rule on the same test for S126's prepared a3 form.
This step measures what the reading is on both trees, in eight configurations the project builds on x86, and what
causes it, before the owner answers. Under DEC-171 it is not a defect in play, on the UCI surface or in a reported score: the test
binary and the tuner are tools.

## Round two: what was wrong in v1

The fast check (`.tuning/coord/S407/S407_review.md`, gitignored) reproduced every v1 number bit for bit and found the
text built on them wrong in seven places. v1's four data files stand as readings; where their v1 interpretation
differs from this file, this file holds.

1. **The mechanism was half right, and its second half is withdrawn.** v1 named the fused multiply-add in
   `error_range`'s sum as the cause and said the scores and residuals, though they differ in 1010 and 304 rows, "move
   no mean at this column". That is false. 484's mean moves one ulp only when the sum's square is unfused *and* the
   scores carry the unfused stage-two and score tapers. Fusing the square alone removes the red; unfusing it alone
   does not cause it. v1's own replay showed this (`S407_mechanism.txt`, column 484: Release's residuals summed with
   two roundings give Release's mean), and v1 read it the wrong way round. v1's global flags flip both sites at once,
   which is why one flag looked like one site.
2. **"Debug" is GCC's `-O0`.** x86 clang 22 contracts at `-O0`, and its Debug build reads GCC Release's numbers. v1's
   "`-O0` forms no multiply-add at any setting" (option C) is true of GCC only, and "clang's contraction default" was
   measurable here and not measured.
3. **A supported Release configuration is red.** `CHESSO_ARCH=portable` (x86-64-v2, no FMA) reads GCC Debug's red on
   `49af12c`. v1 did not read it and wrote "the gate's Release build is green" as though that covered Release.
4. **A fourth case, and a wrong worst on a3.** "a nonlinear group's gradient is the derivative of the error" is a
   fourth finite-difference case through the same `error_range` and the same 1e-6; v1 left it out. On the a3 tree v1
   gave the worst as 2.31683e-7. It is 8.82996e-7 at 655 in the factor case, with 484 next in that case at 5.63993e-7,
   and 4.03843e-7 at 1217 in the group case. 655 and 484 both sit one rounding from red.
5. **D's portable form, as worded, fails.** A Neumaier sum rounded to one double mean per side keeps the floor. It
   reads the landing's clamp case red (6.38e-6 at 1163) and the tree in force's clamp case at 4.8e-7, worse than today.
   The forms that work difference the unrounded pairs.
6. **Four options were missing**: `std::fma` in the sum, the floored metric, DEC-356's pair, and a different step or
   column skipping. B was not named as DEC-361 names it, "Raising a bound (relaxing a test)".
7. **Minor.**
   - B's times were in no committed file.
   - "Byte-equal to the run's own outputs" holds for the run that wrote them. A re-run is equal but for the
     first-line time and the paths.
   - The S126 half of `S407_all.sh` needs the gitignored, machine-local landing folder, so "re-runnable from a clean
     checkout" holds for the `49af12c` half only.
   - Option A called 484 the gate's worst column on `49af12c`. 484 is its most fragile column; the worst is 435.

## Round three: what was wrong in v2

The second check (`.tuning/coord/S407/S407_review2.md`, gitignored) reproduced every v2 table from a clean clone and read
the mechanism as holding. It found four passages of the question unfit, each leaning toward the recommendation, and
eleven smaller points. v2's files stand as readings; where their interpretation differs from this file, this file holds.

1. **a3 and D are alternatives for the landing, and v2 did not say so.**
   - a3 changes tests only: three fixture pairs by DEC-316's rule in DEC-356's rounds (for 1132, then 74, then 1163),
     and `CLAMP_PUSH` from 40 to 60. That is three pairs for one recurrence, the class DEC-361 rejected, and the
     argument v2 used against (c).
   - v2's own T4 showed D(iii) alone reads the landing green.
   - v2 wrote "ruling a3 does not wait on this answer" and recommended a3 "on its own merits" without either fact. The
     question now sets the landing's routes side by side.
2. **"The only option green on both trees with a margin" was false.** D(ii) reads green on every tree, 8.67, 1.34,
   17.3 and 24.7 times under on head, the landing, la and a3 (U4), and (b) 60 times under, though blind. What sets D(iii) apart is its distance from an exact sum, now read against `__float128`
   (U4). v2's "6.1e-9" was the distance from `long double`, which is itself that far from `__float128`.
3. **"Reads the same in every configuration" was "the same verdict".** The readings differ where the residuals do
   (U4): the landing's 1132 reads 8.53e-7 in gR, cR and cD and 8.14e-7 in gD and gP.
4. **Recommendation 4 named B for something that is not B.** B is a raised bound. The main entry added to the Debug
   stage at the unchanged 1e-6 is now its own option, E.
5. **N1: the complement is committed.** Every score group but the tapers with the square unfused, read as one
   variant (U2).
6. **N2: a fourth form of D, measured.** The row-by-row difference, the sum over rows of (u - d)(u + d), is D(iv)
   (U3 to U6).
7. **N3 to N10, narrowed.**
   - "Every configuration" now names the configurations read: five for D and (b); gR, gD, gP, cR and cD for (a) and C.
     gB, gA and gW were read only as built (T1).
   - DEC-356's tree was not read. Its floor is DEC-356's own diagnosis, quoted.
   - (c)'s "as the rule does" holds in GCC Debug only. In Release the case is green before 484's pair and after it.
   - The software `fma`'s cost is quoted as its increment a row (U9), not as a ratio.
   - "No fit, report or selection moves" is inferred from the object comparison, not read from a tuner run.
   - The v2 console holds seven runs, and its README row says so.
   - Accept (7) cites only files in the diff.
   - Clang at `-ffp-contract=fast` was not read.
8. **N11.** Trailing blanks on six lines of `S407_mechanism.txt` and 17 of `S407_v2_console.txt` are stripped.
   Nothing else in either file changes.
9. **Found in round three.**
   - **A fifth case calls `check_differences()`.** "a planted error in the gradient reads red under the scaled step"
     reads two of the gradient case's columns, at the gradient case's setting. v1 and v2 named four cases. Its
     readings are among the gradient case's (U7).
   - **The golden `CLAMP_PUSH` has its own copy of the case's finite difference.** It is in
     `adocs/data/S083_tuner_preconditions.cpp`, whose clause (3) holds every column at 2e-7 (DEC-361 keeps "the clamp
     script's 2e-7"). A change to what the case computes leaves that copy behind unless it moves too. U10 reads the
     rule in D's forms.
   - **The landing with 1132's pair alone**, la (S126's prepared option (a)), is read as a fourth tree (U1, U3 to
     U7, U10, U11).
   - **`CLAMP_PUSH` moves under D.** In D's forms the clamp rule picks +80 on the landing, la and a3, where the trees
     carry +40, +40 and +60, and +50 on `49af12c`, as it carries (U10). The clamp case at +80 is read in U11.

## Round four: what the third check added

The third check (`.tuning/coord/S407/S407_review3.md`, gitignored) read round three fit to commit, with no finding
and ten notes. Round four is text only: no build, no run and no new reading. Every figure it adds is in a committed
table or quoted from S126's record with its path.

1. **N1.** The question says what waits, S126's measured H1 quoted from its record, and what waiting costs: no
   measurement. Route 5, a3 now and D after, is in the table and the text. "1132's one pair now, D after" is shown
   not to exist: la reads red in today's form and today's rule finds no push for it.
2. **N2.** D's step is costed whole, and the Mac is a sub-choice in DEC-265's form. Proposed step 1 follows (i):
   D(iv), closing on the workstation, with the Mac's reading a clause in S403.
3. **N3.** What `CLAMP_PUSH` is, and +60 against +80 from U10. The 1.03 times at +60 is S126's record, not U10.
4. **N4.** The 5 plants are named, all 1132 at -1.5e-6, one per configuration, and half of the grid's magnitudes
   every form reads red (U6). The blind widths are left out: no committed reading gives them.
5. **N5.** The recommendation is re-derived: route 4, D and 1132's one pair, in place of round three's route 2.
6. **N6.** "74 at 3.6e-12" was in no committed table. It is replaced by la's committed bound under D, at most
   4.0576e-8 over its whole gradient case (U4).
7. **N7.** Proposed step 2's accept names the whole-object comparison its text claims.
8. **N8.** The tree in force is `86098fd`. Nothing the test reads changed since `49af12c`, by the command in
   Part one.

## What was read, and where it is

- **v1**: `adocs/data/S407_readings.txt`, `S407_flags.txt`, `S407_mechanism.txt` and `S407_distribution.txt`, by
  `S407_all.sh` (2026-12-06 12:00:57 to 12:17:37 CET).
- **Round two**: `adocs/data/S407_v2_tables.txt`, eight sections, cited below as T1 to T8. `S407_v2_tables.py` writes
  it from the raw outputs of `adocs/data/S407_v2.sh`, whose consoles are `S407_v2_console.txt` (2026-12-06 13:46:14 to
  14:32:10 CET, seven runs). The instruments:
  - `S407_v2_overlay.py`: a scratch copy of `tools/` with named contraction sites unfused;
  - `S407_v2_xbuild.py`: one unit compiled with a configured build's own recorded command;
  - `S407_probe.cpp`, extended: the group case, D's three forms, a `__float128` reference, a timing case;
  - `S407_v2_pair.cpp`: DEC-356's rule run on named columns.
- **Round three**: `adocs/data/S407_v3_tables.txt`, eleven sections, cited below as U1 to U11. `S407_v3_tables.py`
  writes it from the raw outputs of `adocs/data/S407_v3.sh`, whose consoles are `S407_v3_console.txt` (2026-12-06 16:01:07 to 17:09:51 CET, five runs, the third stopped by hand).
  `S407_v3.sh` makes the trees and builds by `S407_v2.sh`'s own phases. The instruments added:
  - `S407_probe.cpp`, extended again: every central difference in hex (DIST4), the row-by-row difference among them,
    and the `__float128`, D(iii) and row-by-row differences against h (SWEEP4);
  - `S407_v3_s083.py`: a scratch copy of the clamp push rule with its finite difference in D's forms.
- **Trees.** `49af12c` (head), S126's landing (land), the landing with 1132's pair alone (la, S126's prepared option
  (a), round three), and landing plus a3 (a3). All but head are scratch clones at `f77fd16` with the S126 diffs.
- **Machine.** The workstation: i7-8700K, GCC 13.3.0, clang 22.1.8 with libc++, glibc 2.39.
- **What is a timing.** Nothing but T5, U9 and the ctest times in T1 and U1. Each build's two ctest runs are equal.

Configurations, each a CMake build directory of the tree's own `CMakeLists.txt` (T1 prints the test unit's flags):

| label | configuration |
|---|---|
| gP | GCC Release, `CHESSO_ARCH=portable`: `-O3 -march=x86-64-v2`, no FMA in the ISA |
| gR | GCC Release, `-O3 -march=native`: what the commit gate builds |
| gD | GCC Debug, `-g -march=native`, so `-O0` |
| cR | clang 22 Release, libc++, Ninja: `tools/gate_extra.sh`'s clang stage |
| cD | clang 22 Debug, libc++ |
| gB, gA | GCC Release, `CHESSO_ARCH` bmi2 (`-march=x86-64-v3`) and avx2 (the same, `-mno-bmi2`) |
| gW | GCC RelWithDebInfo with `SANITIZER=ON` (`-O2`): `tools/gate_extra.sh`'s sanitize stage |

The first five are read for every form and variant; gB, gA and gW were read only as built (T1).

## The readings, accepts (1) and (2)

`test_tuner_gradient`'s main ctest entry, two runs per build, equal (T1; U1 again in the first five configurations
and on la). Each case's worst relative error and its column. "Same" means bit for bit as printed.

| tree | configurations | factor | gradient | clamp | group | verdict |
|---|---|---|---|---|---|---|
| head | **gP** | **6.53854e-6 at 484** | 1.26601e-7 at 642 | 1.14734e-7 at 641 | 6.50858e-8 at 1219 | **red**, one CHECK, 63855 assertions |
| head | gD | the same as gP | | | | **red**, the same CHECK |
| head | gR, cR, cD, gB, gA, gW | 8.30801e-7 at 435 | 8.80624e-8 at 992 | 1.14734e-7 at 641 | 1.17778e-7 at 1217 | green, 65325 assertions |
| land | all eight | 8.82996e-7 at 655 | **1.18548e-5 at 1132** | **6.37971e-6 at 1163** | 3.23393e-7 at 1217 | **red**, two CHECKs |
| la | gR, gD, gP, cR, cD | 8.82996e-7 at 655 | **1.37103e-6 at 74** | **3.21422e-6 at 1163** | 1.49999e-7 at 1217 (2.26548e-7 in gD and gP) | **red**, two CHECKs |
| a3 | all eight | 8.82996e-7 at 655 | 2.31683e-7 at 877 | 1.94546e-7 at 891 | 4.03843e-7 at 1217 | green |

- **The base.** `git diff f77fd16 49af12c -- src tests/test_tuner_gradient.cpp 'tools/tuner*'` is empty (v1), so the
  S126 diffs apply to the tree in force.
- **The assertion counts** differ with contraction: 63855 against 65325 on head, 63803 against 65469 on the landing,
  64331 against 65997 on la, 65387 against 67053 on a3. This is the clamp case's curve loop (below), not a verdict.
- **The verdict follows only the tree**, except on head, where it follows whether the build contracts.
- **The fifth case.** "a planted error in the gradient reads red under the scaled step" also calls
  `check_differences()`, at the gradient case's setting, on two of its columns: the largest scale (1213, scale 64, on
  every tree) and the smallest gradient (141 on head, 1163 on the landing and on la, 877 on a3). Its clean readings
  are the gradient case's at those columns, all green, and its 1e-5 plants read red in every form (U7).

## The cause, accept (3)

Every sentence here cites a committed reading. "Unfused" means the named products pass through an empty `asm` in a
scratch copy of `tools/tuner_trace.hpp`, so GCC cannot fuse them; everything else is compiled with gR's own command
(T2). The site groups:

| group | the products |
|---|---|
| unf | the square in `error_range`'s `sum += diff * diff` |
| s1 | the linear sums |
| s2 | `group_sums` |
| s3 | the group taper and sign |
| s4 | the stage-two and score tapers |
| s5 | the factor term |
| g | the analytic gradient's products |

**Two sites together flip 484, not one.** Each line is the factor case on head, compiled with gR's command (T2, U2):

- Release with unf alone is green: 8.30801e-7 at 435, and 484 reads 7.14477e-8.
- Release with s4 alone is green.
- **Release with s4 and unf is red**, 6.53854e-6 at 484: GCC Debug's number (T2; U2 again).
- Release with unf and any one of s1, s2, s3 or s5 is green.
- **Release with s1, s2, s3, s5 and unf together, every score group but the tapers, is green**: 8.30801e-7 at 435,
  484 at 7.14477e-8 with Release's lower mean, 65325 assertions; with g added, the same worsts and 63855 assertions
  (U2, `nos4_unf` and `nos4_g_unf`).
- Release with s1 to s5 and unf is red.
- Release with every group (s1 to s5, g and unf) reads GCC Debug's worst in all four cases, and GCC Debug's analytic
  gradient in every column (T3, `gR-all`: analytic columns differing from gD's, 0).
- So within this grouping, in gR, unf and s4 are each necessary and together sufficient.

**Which rows move** (T3, against GCC Debug and GCC Release, at the weights / at +step / at -step):

- GCC Debug's scores differ from Release's in 1010 / 1010 / 1009 of 5721 rows, and its residuals in 304 / 304.
- Unfusing s1 or s2 moves no row.
- s3 moves 12 rows, s4 489, s5 641.
- s1 to s5 together make every row equal to GCC Debug's.

**484's two means** (T3):

- With s4 unfused, 647 rows still differ from GCC Debug's. Even so, with unf added, 484's lower mean error is GCC
  Debug's, `0x1.2a17d663e548dp-2`, against Release's `0x1.2a17d663e548ep-2`.
- The upper mean, `0x1.2a17d663bf889p-2`, is the same in every build and variant.
- `analytic[484]` is the same in every build and variant (T3, `[484] =gD` on every line), so the analytic gradient is
  not involved.

**Why one ulp is red.** One ulp of that mean is 6.467e-6 of 484's gradient, 4.29e-10 (T4: 484's resolution in the five
head configurations read). Release's 7.14477e-8 is 0.011 of it (T4). Its two sides' sum rounding happens to be equal,
+10.964 and +10.968 ulps off exact (v1, `S407_mechanism.txt`), which is not a margin.

**GCC's `-O0`, not "Debug".**

- GCC forms no FMA in gD's or gP's test object (T2, the fma column: 0).
- x86 clang contracts within an expression at every level, its default: cD's test object holds 36 FMAs (T2). cD
  computes GCC Release's scores in every row and every residual (T3, `cD-base_col`: 0 rows differ from gR's) and reads
  Release's four worsts (T1).
- Portable has no FMA in its ISA and reads exactly what GCC Debug reads (T1). Its scores are GCC Debug's in every row
  (T3, `gP-base_col`).

**Fusing the square is enough.** With `sum = std::fma(diff, diff, sum)` in `error_range` (the `fma` edit):

- GCC Debug, portable and Release at `-ffp-contract=off` read GCC Release's four worsts on head (T2: gD and gP `fma`,
  gR `coff_fma`).
- 484's lower mean is Release's (T3: `gD-fma_col` and `gP-fma_col`; U2: `gP-fma_col`), though their scores still
  differ from Release's in 1010 rows.
- So on this tree an unfused square is necessary for the red, and an explicitly fused one sufficient to remove it.

**The analytic gradient's own FMAs (g)** move 286 analytic columns against Release's (T3, `gR-g`). They also move the
clamp case's count from 65325 to 63855 assertions (T2, `g`; U2, `nos4_g_unf`), and no worst.

The clamp case's curve loop is as v1 read it:

- Release hears 18 unbound rows that GCC Debug does not, through residues of at most 6.78e-20 on inputs 1147, 1158
  and 1159.
- 15 of those rows reach a clamped weight and run 49 checks a side: 15 x 2 x 49 = 1470, the difference in assertions.
- Every curve input is also heard by a real gradient, at least 4.08e-7, in both builds (`S407_mechanism.txt`).
- Round two adds that this follows the gradient's products, group g, and not the sum.

**The landing's reds** are the rounding floor on columns with tiny gradients, read alike in all eight configurations
(T1) and every variant read (T2):

- 1132 in the gradient case: resolution 2.06e-6, read at 5.76 resolutions.
- 1163 in the clamp case: resolution 9.50e-6, read at 0.672 resolutions.

Summed exactly they read 8.52595e-7 in gR, cR and cD and 8.13778e-7 in gD and gP, whose residuals differ, and
6.27241e-8 in all five (U4). 1132's figure is its O(h²) truncation: its exact reading over (h / 0.01)² stays between
8.41e-7 and 8.65e-7 for h from 0.2 to 0.005 in gR and cR (U8). Below 0.005 the residuals' own rounding takes over
(1.84e-6 at h 0.002), so a smaller h does not help.

## The distribution, accept (4)

v1's distribution of `49af12c`'s factor case stands (`S407_distribution.txt`):

- **484 is an outlier, not the tail of a cluster.** It is the only one of the 475 live columns with a resolution past
  1e-6. The next are 527 at 5.17e-7 and 529 at 4.33e-7. 484's gradient is 12.5 times smaller than the next smallest.
- In GCC Debug and portable, 529 also reads at 1.028 resolutions, 4.44966e-7 (T4). One more ulp there stays green.

The other cases, on head (T4):

- **The group case** reads 1.17778e-7 at 1217 in the contracting builds and 6.50858e-8 at 1219 in gD and gP. The first is
  2.06 resolutions, the second 16.5. Summed exactly it reads at most 2.02e-9 (U4). It is not at a one-rounding floor.
- The gradient case reads its worst at 992 in the contracting builds (8.80624e-8) and at 642 in gD and gP (1.26601e-7,
  2.76 resolutions). Summed exactly it reads 1.16e-7 at 992 (U4), so that column's error is not the sum's rounding.

**On a3**, in the five configurations read for resolutions (T4) and the eight read as built (T1):

- The factor case holds two columns one rounding from red. **655 reads 8.82996e-7, 1.254 of its resolution 7.04e-7.
  484 reads 5.63993e-7, 1.205 of its resolution 4.682e-7.**
- One more ulp the same way would read about 1.59e-6 and 1.03e-6.
- Summed exactly, the factor case reads at most 1.07075e-8, at 484 (U4).
- The group case's 4.03843e-7 at 1217 is 14.5 resolutions of 2.79e-8: accumulated rounding, not a floor. Summed
  exactly it reads 6.42e-9 (U4).
- a3's three pairs are fixture rows, and the factor case does not read the fixture, so they cannot move 655 or 484.

## Accept (5)

Nothing under `src/`, `tests/`, `tools/`, `cmake/` or any `CMakeLists.txt` changed. Every variant was a scratch copy
under `.tuning/s407/`: overlays of `tools/`, objects compiled with a build's own command, the S126 clones and the
clamp rule's copies.

## The owner's question, accept (6)

**How should `test_tuner_gradient`'s finite differences meet the double sum's rounding floor: with S126's a3 pairs, with D's exact difference, or both, in which order, and what then for the builds no gate runs?**

*Why it is asked.*

- **Two trees read red.**
  - S126's landing reads two cases red in all eight configurations read: "gradient() is the derivative of the error it descends", 1.18548e-5 at 1132, and "the clamp's derivative is exact where it binds", 6.37971e-6 at 1163 (T1, U1). S126 waits on the owner's ruling on a3 for these two.
  - `49af12c` reads "the endgame factor's gradient is the derivative, chain rule in" red in portable Release and GCC Debug, 6.53854e-6 at 484 (T1). No gate is red: the commit gate builds GCC Release, `gate_extra.sh`'s Debug stage does not run this test, and nothing runs portable's tests.
- **Each red is a column with a tiny gradient on its rows**, where one rounding of one side's double mean is a large relative error. Summed exactly (U4), 1163 reads 6.27241e-8 and 484 reads 8.56078e-8. 1132 reads 8.52595e-7 (8.13778e-7 in gD and gP), and that is its O(h²) truncation (U8).
- **The 1e-6 is the owner's.** DEC-371 (9) makes a recurrence an owner's stop, and every route and option below changes a test, a fixture, a test list, a bound or the tuner's arithmetic.
- **The decisions pull two ways.**
  - DEC-316 answered a near-stationary weight with rows: "add fixture rows that move that parameter's gradient off zero, S100's precedent; the metric, h = 0.01 and the 1e-6 bound unchanged, every precondition that reads the fixture re-read".
  - DEC-356 did the same for the sum's rounding on such a weight: "The case keeps its relative metric, h 0.01 and its 1e-6. Its rows gain the one pair the rule in `S124_factor_gradient_options.txt` ("Option A, the rule, written 2026-11-05 before the program first ran") picks".
  - DEC-361 then rejected "Raising a bound (relaxing a test)" and "A further fixture pair per recurrence (the class returns with every family)", and took B1 because "It answers the class and not one more instance of it, and the test's power is measured unchanged: every planted error is still caught."

Readings: this file, `adocs/data/S407_v3_tables.txt` (U1 to U11) and `adocs/data/S407_v2_tables.txt` (T1 to T8).

*Part one: the routes for S126's landing.*

- **What waits.** S126's landing carries a measured H1. Its record, the landing's commit draft
  (`.tuning/coord/S126/landing/S126_commit_msg.txt`, gitignored and machine-local), gives "SPRT | cand
  162777c+7e7549ac4688 vs ref 162777c, 8+0.08, Hash=16, noob_3moves.epd, {0, 5} nElo", "Elo | 81.53 +/- 19.41, nElo
  109.03 +/- 25.00", "LLR | 2.96 (-2.94, 2.94) -> H1" and "Games | N: 742". The same draft says "The stopping run's
  Elo is upward-biased (DEC-063) and is not the effect."
- **What waiting costs.** No measurement. D and every fixture pair change only `tests/` and `adocs/`. The landing's
  rebase onto D touches no `src/` file, so the engine binary, `Bench:` (the run's 4299093, by the same draft) and the
  H1 stand, and no match is owed. What waiting costs is time: the gain is not in the tree until D's step closes, and
  whatever builds on S126 waits with it.
- **The tree in force.** S407 read `49af12c`; main is at `86098fd`. Nothing the test reads changed between them:
  `git diff --stat 49af12c 86098fd -- src 'tools/tuner*' tests/test_tuner_gradient.cpp tests/test_endgame_positions.hpp tests/test_eval_positions.hpp tests/test_helpers.hpp tests/test_temp_file.hpp adocs/data/S083_tuner_preconditions.cpp`
  prints nothing, and `tests/CMakeLists.txt` gained two entries, `test_gate_inputs` and `test_s358_archive_table`,
  and nothing else. So every head reading here holds for the tree in force.
- **What a3 is.** Tests only. `tests/test_eval_positions.hpp` gains three pairs by DEC-316's rule in DEC-356's rounds: round 1 for 1132 and round 2 for 74, both from `all_test_fens()`, round 3 for 1163 from S083's corpus. `tests/test_tuner_gradient.cpp`'s `CLAMP_PUSH` moves from +40 to +60, the clamp rule's pick on the 138 rows. The rest is documents and data (`S126_option_a3.diff`).
- **What D is.** `check_differences()`, which all five finite-difference cases call, forms each column's difference without the double sums' rounding: D(iii) or D(iv) below, which read alike to 2.8e-12 on every tree. The metric, h, B1 and the 1e-6 are unchanged. The clamp rule that re-derives `CLAMP_PUSH` has its own copy of the difference, which moves with it (U10).
- **la** is the landing with a3's first pair alone, the pair for 1132. S126 prepared it as its option (a); it is called la here, apart from (a) in part two. It is read because it splits what a3 buys under D.
- **What `CLAMP_PUSH` is.** A constant the clamp case adds to all eighteen king safety weights, middlegame and
  endgame, so that the clamp binds on some fixture rows. It is a fixture input, picked by its recorded script,
  `S083_tuner_preconditions.cpp clamp`, under DEC-142. It is not a tolerance: the case's 1e-6 and its exact-zero
  check on the clamped block do not move with it. The script's clause (3) holds the case's finite differences at
  2e-7 and reads the case's own difference, so the pick moves with the form.
- **`CLAMP_PUSH` moves under every route.** Today's form on the landing and on la finds no push from +10 to +200
  that satisfies the rule, so the landing's +40 is not the rule's answer even as it stands; on a3 it picks +60. In
  D's forms it picks +80 on the landing, la and a3, and still +50 on `49af12c` (U10). a3's +60 against D's +80:

  | | a3's +60 in today's form | +80 in D's forms |
  |---|---|---|
  | rows bound | 12 of 138 (U10) | 19 of 132 on the landing and of 134 on la, 21 of 138 on a3 (U10) |
  | every row's distance from the kink | at least 16.04 (U10) | at least 28.74 (U10) |
  | clause (3), against 2e-7 | 1.95e-7, 1.03 times under: S126's a3 record, not U10 | 8.46e-8, 2.4 times under (U10) |

  The 1.95e-7 is S126's reading, in `adocs/data/S126_a3_goldens.txt` section 2 of
  `.tuning/coord/S126/landing/S126_option_a3.diff`; S407 did not read it. By that record a3's +60 meets clause (3)
  by 2.6 %. If a refit's rounding crosses it, the rule picks another push and the script exits 2 against the case's
  +60: a golden mismatch, not a red test. Under D the rule still refuses pushes: +70 (2.75e-6) and +120 (5.21e-7) on
  clause (3), on the landing, la and a3 (U10). +80 binds more rows and keeps every row farther from the kink;
  neither loosens the case. The rows bound and the distances are the rule's own columns, which do not depend on the
  form: S126's record gives the same 12 rows and 16.04 at +60 in today's form.

| | 1: a3 alone | 2: D alone | 3: D and a3 | 4: D and la's pair | 5: a3 now, D after |
|---|---|---|---|---|---|
| changes | three fixture pairs; `CLAMP_PUSH` +40 to +60 | `check_differences()` and the clamp rule's copy; no fixture; `CLAMP_PUSH` +40 to +80 | D; three fixture pairs; `CLAMP_PUSH` +40 to +80 | D; one fixture pair; `CLAMP_PUSH` +40 to +80 | route 1 now; D later, `CLAMP_PUSH` +60 to +80 and the goldens re-derived again |
| the worst | 8.82996e-7 at 655, factor case: 1.13 times under | 8.52595e-7 at 1132, gradient case (8.13778e-7 in gD and gP): 1.17 times under | 8.45654e-8 at 1163, clamp case (3.8874e-8 at 840 in gD and gP): 11.8 times under | the same as 3 | route 1's until D lands, route 3's after |
| configurations past 1e-6 | none of eight | none of the five read | none of the five read | none of the five read | none |
| columns one rounding from red | 655 and 484, at 1.254 and 1.205 resolutions | none: D has no such rounding | none | none | 655 and 484 until D lands, then none |
| plants of 1.5e-6 or more read green | 10 of 85080 | 5 of 84760: all five are 1132 at -1.5e-6, one per configuration | none of 85080 | none of 84760 | 10, then none |
| lands | on the owner's ruling | after D's step | after D's step | after D's step | on the owner's ruling |
| costs | none now; the next floor column is another round of pairs | D's step, below; no match | D's step; a3 rebased onto it | D's step; the pair rebased onto it | D's step later; `CLAMP_PUSH` and the goldens re-derived twice; two pairs kept that buy nothing under D |
| precedent | DEC-316 and DEC-356; DEC-361 rejected the class | DEC-361's reason for B1 | both, the pairs for margin | DEC-361's B1 for the rounding; DEC-316's rows for the truncation D leaves | route 1's, then route 3's |

The worsts are over the five or eight configurations and four cases; under D, the clamp case is read at the push
the rule picks, +80 (U11). The plants are counted at each tree's own push (U6); at +80, D reads none of the clamp
case's green (U11). Half of the grid's magnitudes, +/-5e-6 and +/-1e-5, every form reads red on every tree in all
five configurations (U6), so the counts differ only at +/-1.5e-6 and +/-2e-6. Routes 4 and 5 are not among the
three the question began from: la was read because it splits route 3, and route 5 is the sequence the third check
named.

**1132's one pair now, D after, is not a sequence that exists.** la, the landing with that pair, reads red in
today's form in all five configurations read, 1.37103e-6 at 74 and 3.21422e-6 at 1163 (U1), and today's clamp rule
finds no push from +10 to +200 on its 134 rows (U10). The pair lands only on D.

**Route 1, a3 alone.**

- Changes: as above, prepared whole and gated on the landing tree (S126's `S126_a3_step_lines.md`: both builds 78 of 78).
- Reads (T1, U1): green in all eight configurations. The worst is 8.82996e-7 at 655 in the factor case, then 5.63993e-7 at 484, then 4.03843e-7 at 1217 in the group case.
- **655 and 484 sit at 1.254 and 1.205 of their resolutions** (T4), in every configuration read: one more ulp the same way reads about 1.59e-6 and 1.03e-6. a3's pairs are fixture rows, which the factor case does not read, so they cannot move either.
- Head's GCC Debug and portable red goes, but because the refit raises 484's gradient to 5.93e-9, not because anything was fixed: the landing alone reads 484 green in all eight (T1). That holds for every route.
- Costs: none now. DEC-361's "the class returns with every family": the next refit that lands a column on the floor is another round of pairs.
- Risks:
  - It is the class DEC-361 rejected, "A further fixture pair per recurrence (the class returns with every family)", three times for one recurrence.
  - Two of the three pairs and the push answer the sum's rounding, not truncation. Under D the landing reads 1163 at 6.27241e-8 at +40 (U4). la, which carries 1132's pair and not 74's, reads its whole gradient case under D at most 4.0576e-8, at 774 (U4), where today's form reads 74 at 1.37103e-6 in all five configurations (U1): 74 turns red only once 1132's pair moves the rounding. a3's own comment calls 1132's and 1163's reds "each an O(h^2) term over a near-stationary weight"; summed exactly, 1163's is the sum's rounding.
  - `CLAMP_PUSH` +60 meets clause (3) by 1.03 times, by S126's own record (above).
  - Today's form reads green ten plants of 1.5e-6 on a3, at 484 (+) and 655 (-) in each of the five configurations (U6).
- Leaves unmeasured: the Mac; the plant entries at `-O0` or under portable.

**Route 2, D alone.**

- Changes: `check_differences()` in `tests/test_tuner_gradient.cpp`, a check that keeps `error_range` covered (the form's mean within a stated number of ulps of `error_range`'s at each case's weights), and the clamp rule's copy in `adocs/data/S083_tuner_preconditions.cpp`. No fixture change. On the landing `CLAMP_PUSH` moves to +80, the rule's pick in D's forms on its 132 rows: 19 rows bound, every row 28.74 from the kink, its differences at most 8.46e-8 (U10). D lands first on the tree in force, where the rule keeps +50 and the worst is 1.16e-7 at 992, 8.62 times under (U4, U10, read on `49af12c`).
- Reads, D(iii) and D(iv) alike (U4, U11): factor 1.07075e-8 at 484; gradient 8.52595e-7 at 1132 in gR, cR and cD and 8.13778e-7 in gD and gP; clamp at +80 8.45654e-8 at 1163 (3.8874e-8 at 840 in gD and gP); group 2.18238e-9 at 1222. Green in the five configurations read, the worst 1.17 times under.
- **That 1.17 is truncation, the class D does not answer.** 1132's exact reading follows h² (U8). A refit that tips a column like it past 1e-6 is DEC-316's case, whose answer is rows. The test has stood green with less: 1.05 times at S121's candidate and 1.08 at S125's, each recorded in `DEV_MANUAL.md` as "green, and DEC-316's class if a refit tips it".
- Costs:
  - D's step, costed whole below, with the Mac's sub-choice.
  - S126's landing waits for D's step and is then rebased onto it. Both touch `tests/test_tuner_gradient.cpp`, and the landing's two reds are read again under D. No match: the landing's `src/`, `Bench:` and H1 stand.
- Risks:
  - 1132 sits at 0.85 of the bound, from truncation.
  - 5 of 84760 plants read green: all five are 1132 at -1.5e-6, one per configuration, because its truncation, 8.5e-7 the other way, offsets them (U6). Today's form reads 1132 red whatever is planted.
  - The coverage check brings a new ulp tolerance, which the owner accepts with the step.
  - The pair programs whose rounds read today's difference either keep their copies, re-deriving their pairs as written, or move: `S124_factor_gradient_rows.cpp`'s TARGET is "the case's worst", and `S126_gradient_rows.cpp` names TARGET by the first case past 1e-6. D's step says which.
- Leaves unmeasured: the Mac; the pair programs under D.

**Route 3, D and a3.**

- Changes: both. a3 is rebased onto D's step, and its `CLAMP_PUSH` moves to +80, the rule's pick in D's forms on the 138 rows, not a3's +60 (U10).
- Reads (U4, U11): factor 1.07075e-8 at 484; gradient 4.0576e-8 at 774; clamp at +80 8.45654e-8 at 1163 (3.8874e-8 at 840 in gD and gP); group 6.41566e-9 at 1222. 11.8 times under, and no plant of 1.5e-6 or more reads green (U6, U11).
- **What a3 buys on top of D, in numbers:**
  - Its first pair, 1132's, moves D's worst from 8.52595e-7 at 1132 to 8.45654e-8 at 1163, from 1.17 to 11.8 times under, and the plants read green from 5 to none. That pair alone is route 4.
  - Its second and third pairs, 74's and 1163's, buy nothing more in any worst: la and a3 read the same gradient worst (4.0576e-8 at 774) and the same clamp worst at +80 (8.45654e-8 at 1163) in all five configurations (U4, U11). Only the group case moves, from 2.1026e-9 to 6.41566e-9.
  - a3's push to +60 does not survive D: the rule picks +80 on all three trees.
- Costs: both routes' costs, and a3's goldens re-derived on D's rule.
- Risks: three pairs, two of which answer nothing D leaves; the class DEC-361 rejected, taken for margin.
- Leaves unmeasured: the Mac.

**Route 4, D and la's pair.** 1132's pair alone, as S126 prepared it, on D's step.

- Reads (U3, U4, U11): factor 1.07075e-8 at 484; gradient 4.0576e-8 at 774; clamp at +80 8.45654e-8 at 1163; group 2.1026e-9 at 1222. Route 3's worst, with one pair.
- Without D, la reads red in all five configurations read: 1.37103e-6 at 74 and 3.21422e-6 at 1163 (U1).
- Costs: route 2's, with S126's one-pair option rebased onto D and its preconditions re-read (DEC-316: "every precondition that reads the fixture re-read").
- Risks: the pair is taken on a column D reads green. What D leaves at 1132 is truncation over a near-stationary weight, DEC-316's class, whose recorded answer is rows; DEC-316's rule was written for a red, so taking it before the red is a reading the owner gives.
- Leaves unmeasured: the Mac.

**Route 5, a3 now, D after.** Route 1 lands on the owner's ruling; D's step follows and the tree ends in route 3's
state.

- Reads: route 1's (T1, U1, T4) until D lands, then route 3's (U4, U11).
- Costs: D's step later, as in route 2; `CLAMP_PUSH` and the goldens re-derived twice, +40 to +60 with a3 and +60 to
  +80 with D; two pairs kept that buy nothing under D.
- Risks: until D lands, route 1's: 655 and 484 one rounding from red, `CLAMP_PUSH` at 1.03 times its clause, ten
  plants of 1.5e-6 read green. After, route 3's: three pairs for one recurrence, the class DEC-361 names.
- What it buys over route 4: the H1 in the tree from the owner's ruling instead of from D's step's close; no
  measurement waits either way.
- Leaves unmeasured: the Mac.

*D's step, costed whole.* What proposed step 1 does, item by item:

- the form in `check_differences()`, `tests/test_tuner_gradient.cpp`, for all five cases;
- the coverage check that keeps `error_range` inside the cases' reach, with a new ulp tolerance the owner accepts;
- two mutants, today's double sums and one rounded mean per side, each shown killed where it reads red;
- S407's planted-error reading re-run on the chosen form;
- `S083_tuner_preconditions.cpp`'s clause (3) in the same form, `CLAMP_PUSH` re-derived by it (+50 on the tree in
  force);
- the pair programs' keep or move, ruled with the reason, and `touches:` naming them if they move
  (`adocs/data/S124_factor_gradient_rows.cpp`, and `adocs/data/S126_gradient_rows.cpp` once S126 has landed);
- `DEV_MANUAL.md`'s gradient-check paragraphs and its `CLAMP_PUSH` golden row;
- the TESTS gate in both builds (13 minutes here in round two) and the coordinator's fast check;
- no second tier: DEC-141's triggers, `make_move`, `unmake_move`, the generator and the search, are not touched; no
  match and no `Bench:` change;
- the Mac's reading, by the sub-choice below.

My estimate for the workstation part is one agent step of a few hours; it is not measured.

*The Mac, a sub-choice for D's step.*

- **Why it is asked.** Round three's proposed step 1 accepted "measurement on both machines". Only the owner's push
  and pull cross between the workstation and the MacBook, so a step that accepts a Mac reading spans a hand-off.
- **(i) D's step closes on the workstation**, with the form that needs no `fma`, no `volatile` and no
  `long double`: D(iv), the row-by-row difference. The Mac's reading of the five cases becomes a clause handed to
  S403's day session on the MacBook.
  - Changes: step 1 accepts the workstation's five configurations; S403 gains a clause.
  - Costs: nothing beyond D's own hours for S126.
  - Risks: a red found on the Mac after S126 has landed. It is then a recurrence on the 1e-6 and an owner's stop
    (DEC-371 (9)), read on the Mac's own build. Under D(iv) it is not the sum's rounding floor, which D removes: it is
    truncation, DEC-316's class with rows as its answer, or a defect on the Mac, fixed first.
  - Leaves unmeasured until S403: Apple clang and Apple's libm under D.
- **(ii) D's step waits for the Mac's reading.**
  - Changes: step 1 closes only after the owner's push, a Mac session and the pull back.
  - Costs: S126 waits for that hand-off, days.
  - Risks: none new on the Mac's side; the H1 stays out of the tree meanwhile.
  - Leaves unmeasured: nothing step 1 accepts.
- **Recommendation: (i).** D(iv) rests on nothing the compiler may change, and on x86 it reads within 2.8e-12 of
  the `__float128` difference under GCC and clang at every level read (U4, U5). Its weakest point: a red on the Mac
  would surface after S126 lands, as an owner's stop found on the machine the owner works on by day.

*Part two: the builds no gate runs.*

GCC Debug (`-O0`) and portable Release form no multiply-add; x86 clang Debug does, and reads GCC Release's numbers
(T1, T2). On `49af12c`, the tree in force until S126 lands, GCC Debug and portable read the factor case red. On the
landing and a3, all eight configurations give the gate's verdict (T1), and on la the five read (U1). So after
any route above these builds give the gate's verdict until a refit lands a column on the floor; D takes that case
away in the five configurations read for it. What each remaining option does for them:

- **A. Leave `test_tuner_gradient` out of every GCC `-O0` run, and record why.**
  - Changes: a decision and a `DEV_MANUAL.md` sentence; no code.
  - On `49af12c`: GCC Debug unrun; portable stays red unless the record names it too.
  - After the landing: nothing to record today, since every configuration read agrees.
  - Costs nothing now. Risks: the next column on the floor reads red in some builds and not others again, and each
    such red is an owner's stop.
- **B. Raise a bound for GCC `-O0` (DEC-361 rejected "Raising a bound (relaxing a test)").**
  - Changes: the Debug stage's binary list (DEC-167 (2)) and a second bound, above 6.54e-6 on `49af12c`.
  - On `49af12c`: green under the second bound, 6.5 times the gate's and within 1.5 of the 1e-5 the planted-error
    case plants. Two bounds for one statement. Portable needs the bound too.
  - After the landing: GCC `-O0` reads green at 1e-6, so B's second bound has nothing to do; what is left is E.
- **E. Add the main entry to `gate_extra.sh`'s Debug stage at the unchanged 1e-6.**
  - Changes: the stage's binary list (DEC-167 (2)); no bound.
  - On `49af12c`: the stage turns red, at 6.53854e-6 at 484, until S126 lands, or D or (a).
  - After the landing: green; it then sees the next floor column in GCC `-O0` if one comes, which today nothing
    does.
  - Costs, a wall reading: the main entry took 14.4 to 19.1 s in GCC Debug against 3.5 to 4.4 s in GCC Release, and
    14.9 to 15.7 s in clang Debug, under `nice -n 19` at a one-minute load of 1.4 to 5.1 on 12 threads (T1).
  - With it, a scripted portable path (proposed step 3) covers the other configuration that reads like GCC `-O0`.
- **C. Pin contraction off for the test's translation unit** (`-ffp-contract=off` in `tests/CMakeLists.txt`).
  - On `49af12c`: gR, cR and cD turn red, 6.53854e-6 at 484 (T2, `coff`), so the gate turns red. The landing keeps its
    two reds; a3 is unchanged (T2).
  - For GCC, `fast` instead of `off` does nothing: it is GCC's default already, and GCC forms no multiply-add at
    `-O0` or without FMA in the ISA. Clang at `fast` was not read.
  - Risks: the test would check an unfused compile of the tuner's header, not the one `tools/tuner` runs. DEC-169
    rejected `-ffp-contract=off` for the tools: "It would pin the 2.0 column against build flags for no gain". That is
    another column and statement, but the same trade.
- **(a) Fuse the square explicitly**: `sum = std::fma(diff, diff, sum);` in `error_range`, one line in
  `tools/tuner_trace.hpp`.
  - On `49af12c`: gR, gD, gP, cR and cD read GCC Release's four worsts, green, and so does gR at
    `-ffp-contract=off` (T2). The landing and a3 read unchanged (T2).
  - The tuner: the GCC Release objects with and without the edit hold the same floating-point instructions in the
    same order; only `main` differs, by stack slots and register allocation (T6, and the second check's comparison
    of the whole object in its gitignored review). So no fit, report or selection moves: that is inferred from the
    objects, not read from a tuner run. In GCC Debug and portable, `error_range`'s multiply and add become `call fma`. `tools/tuner.cpp` uses
    `error_range` for the k search, the start and per-report losses, the best-epoch selection and early stop, and the
    final loss, never for the gradient.
  - Costs without hardware FMA: glibc's software `fma`, forced on this CPU, adds about 170 ns a row to `error_range`
    (U9: 286.6 against 117.0 ns a row in portable, medians of nine interleaved runs; 169.6 ns as the difference of
    medians, 170.6 as the difference of minimums). With the CPU's FMA, portable's `fma` call costs 112.2 against
    110.9 ns a row. Each tuner loss over 5721 rows then takes about 1 ms more on a CPU without FMA; derived, not
    timed in the tuner.
  - Risks: it takes nothing off the floor. Head's worst stays 8.30801e-7 at 435 (1.2 times under), with 484 at 0.011
    resolutions; a3's 655 and 484 stay at 1.254 and 1.205. It makes builds agree; it does not make the reading
    robust. No recorded decision governs the tuner's sum; DEC-169's rejection concerns pinning contraction off.
- **(b) The floored, or normwise, metric**: |numeric - analytic| / max(|numeric|, |analytic|, G), G the case's
  largest gradient.
  - Reads at most 1.67e-8 on head, the landing and a3 in the five configurations read (T4), 60 times under the
    bound. la was not read with it.
  - Blind: at 484 on `49af12c` any relative error below 2.35 reads under 1e-6, so a derivative off by a factor of two
    passes; at a3's 655 the blind band is below 0.255.
  - DEC-316 rejected it: "A relative error floored at the fixture's largest gradient -- the standard normwise form, but
    it makes the check blind to a wrong derivative on a nearly stationary weight and changes what the case
    measures", and kept it as "the recorded alternative if it recurs". DEC-356 rejected it again: "(B) the normwise
    metric (5.63e-9 here; it would have flagged neither S101's 2.63e-7 nor S135's case, and is blind to a modest
    relative error on a small-gradient weight, S100's class)".
- **(c) DEC-356's precedent on `49af12c`: a fixture pair for the floor column**, by S124's rule
  (`S407_v2_pair.cpp`, T7).
  - In GCC Debug, with each round's worst as the next target, as the rule does there, up to its limit of three pairs:
    targeting 484, 484 then reads 3.49071e-7 and 435 turns red, 1.03176e-6; targeting 435, 711 turns red, 5.10049e-6;
    targeting 711, the case is green, 3.53522e-7 at 494 (2.8 times under). Six rows.
  - GCC Release followed GCC Debug's targets. It is green before 484's pair and after it (8.01788e-7 at 435), so the
    rule as written would not run there, or would stop after one pair. With the second pair it reads 711 red,
    3.88447e-6.
  - Portable was not read with the pairs; it computes GCC Debug's scores in every row (T3), so it should read GCC
    Debug's numbers. That is inference.
  - DEC-361 rejected it: "A further fixture pair per recurrence (the class returns with every family)". On `49af12c`
    the class returned twice within the rule's own three picks.
- **(d) A larger or per-column step, or skipping columns.**
  - 484's sweep (v1, `S407_mechanism.txt` section 5): from h 0.2 to 0.001 it reads green in both GCC builds only at
    h 0.02. No step clears both the truncation and the rounding term with a margin.
  - DEC-316 rejected re-choosing h: "h = 0.005 -- 7.26e-7, 1.4x inside the bound, the next refit red again, and S100's
    measured h re-chosen". A per-column step is B1 already (DEC-361); 484's scale is 1.
  - Skipping columns under a gradient floor is a relaxation: a wrong derivative confined to them would pass.

*D's forms.* Each keeps the metric, h, B1 and the 1e-6, and changes only how `check_differences()` forms the two
sides' difference. Read on head, the landing, la and a3, in gR, gD, gP, cR and cD, all four cases (U3, U4); the fifth
case's two columns are among the gradient case's (U7). Each tree's worst is the largest over the five configurations
and four cases. "From exact" is the largest relative distance from the `__float128` difference over every column,
case, tree and configuration read.

| form | head | land | la | a3 | from exact | needs |
|---|---|---|---|---|---|---|
| today's | **6.54e-6**, gD and gP | **1.19e-5** | **3.21e-6** | 8.83e-7 | 1.1e-5 | -- |
| (i) Neumaier per side, one rounded mean | 4.80e-7 | **6.38e-6** | **3.21e-6** | 1.79e-7 | 6.3e-6 | -- |
| (ii) the pairs differenced, squares rounded | 1.15e-7 | 7.45e-7 | 5.77e-8 | 4.05e-8 | 1.1e-7 | -- |
| (iii) the same over exact squares | 1.16e-7 | 8.53e-7 | 6.27e-8 | 4.06e-8 | 3.2e-16 | `std::fma`; `p` kept rounded |
| (iv) row by row, the sum of (u - d)(u + d) | 1.16e-7 | 8.53e-7 | 6.27e-8 | 4.06e-8 | 2.8e-12 | nothing |
| `long double`, v1's reference | 1.16e-7 | 8.50e-7 | 6.98e-8 | 4.06e-8 | 7.1e-9 | an x87 type |

- (i) fails: one rounded mean per side keeps the floor, on the landing and on la.
- (ii) removes the floor but keeps each square's rounding: 1.08e-7 from exact at the landing's 1132.
- (iii) is the same statement computed exactly. Its exact square needs `std::fma`, a libm call where the ISA has none.
  glibc's software `fma`, forced on this CPU, adds about 170 ns a call (U9); over the factor case's 5721 rows, 494
  columns and two sides that is about 1 s on a CPU without FMA, derived and not timed. The rounded square
  `p = d * d` must be kept from contraction, since GCC at `-O2` with FMA may fuse it into the addition after it; the
  probe stores it through a `volatile`.
- (iv) is the same difference of sums written row by row, so each term is the size of the difference and not of a
  side; a row the column does not reach adds exactly zero. It needs no `fma`, no compensation and no wider type.
  Whether the compiler fuses its product moves it by at most 3.5e-12 (U5: as written, rounded and fused, on every
  tree and configuration). (iii) and (iv) read the same worst everywhere and never disagree on a plant (U4, U6).
- **For a machine where `long double` is `double`, I would take (iv).** Neither (iii) nor (iv) uses a wider type, so
  both run there, but (iv) needs no `fma` and no `volatile`, and its exactness rests on nothing the compiler may
  change, where (iii)'s rests on `p` staying rounded. (iii) is the closer to exact, 3.2e-16 against 2.8e-12; both are
  more than five orders under the bound. On such a machine the `long double` reference is the double sum itself, and
  `__float128` is an x86 extension, so the check there is the two forms against each other. That is inference, not
  read on the Mac.

*A planted error* (U6): each column's analytic gradient times (1 + eps), both signs, the five cases' columns in the four cases' readings, on every tree and in the five configurations read.

- **At 1.5e-6 and above, D reads red every plant today's form reads red, but for one column whose truncation offsets the plant.** Of 84760 plants on head, today's form reads 7 green (435 at -1.5e-6 in all five configurations, 699 at +1.5e-6 in gD and gP); D(iii) and D(iv) read none green. On a3, today misses 10 of 85080 (484 at +1.5e-6, 655 at -1.5e-6), D none. On the landing, today misses 20 (484, 655, and 1163 and 74 in the gradient case), D misses 5: all five are 1132 at -1.5e-6, one per configuration, its truncation offsetting the plant. On la, today misses 25 (the landing's twenty, and 74 at -2e-6 in all five), D none.
- At 2e-6 and above D reads every plant red on every tree. Today's form misses 74 at -2e-6 on la, in all five configurations.
- At +/-5e-6 and +/-1e-5, half of the grid's magnitudes, every form reads every plant red on every tree in all five configurations (U6).
- At 1e-6, equal to the bound, the forms disagree on hundreds of columns both ways: each column's own truncation, signed, against the plant. A plant the size of the bound is at the boundary under either computation.
- D(iii) and D(iv) never disagree on a plant (U6).
- The fifth case's two 1e-5 plants read about 1e-5 under every form on every tree (U7).
- So D is today's statement computed exactly, not a relaxation. At 1.5e-6 and more it reads red what today reads red, but for 1132 on the landing, which today reads red whatever is planted, and it reads red the plants today's rounding hides.

*Recommendation.*

Re-derived in round four from the table, with route 4 weighed as the third check weighs it; round three recommended
route 2:

1. **Take D, as the owner's change to the test under DEC-371 (9), before S126 lands**, closing on the workstation
   with D(iv) (sub-choice (i)). It lands first on the tree in force, where nothing else moves: the rule keeps +50 and
   the worst is 1.16e-7, 8.62 times under (read on `49af12c`; nothing the test reads changed since).
2. **Then land S126 by route 4: D and 1132's one pair**, as S126 prepared it (its option (a)), with `CLAMP_PUSH` at
   +80, the rule's pick in D's forms (U10). It reads 8.45654e-8 at 1163, 11.8 times under, with no plant of 1.5e-6
   or more read green (U4, U6, U11).
3. **E and the portable test path, as the fillers they are.** After D the five configurations read give one verdict;
   E and the portable path keep GCC `-O0` and portable from going unread when the next refit tests that.
4. **Not (a)**, except as the fallback if the owner takes no change to the test now: one line ends `49af12c`'s
   portable and GCC `-O0` red and leaves every floor where it is. Not A, B, C, (b), (c) or (d).

*Reason.*

- **D answers the rounding class.** That is DEC-361's own reason for B1: "It answers the class and not one more
  instance of it, and the test's power is measured unchanged: every planted error is still caught." Under D no
  column sits one rounding from red on any tree, and every configuration read gives one verdict.
- **What D leaves is DEC-316's class, and its recorded answer is rows.** 1132's 8.5e-7 under D is O(h²) truncation
  over a near-stationary weight (U8), the class DEC-316 answered with "add fixture rows that move that parameter's
  gradient off zero, S100's precedent". What DEC-361 rejected, "A further fixture pair per recurrence (the class
  returns with every family)", was a pair for each recurrence of the rounding class, which D removes. One pair for
  the truncation column is DEC-316's remedy, not that.
- **Route 4 against route 2.** The same step, plus a pair S126 already prepared and gated. For it: 11.8 times under
  instead of 1.17, no plant read green instead of five, no column at 0.85 of the bound.
- **Route 4 against route 5.** Route 5 lands the H1 when the owner rules. Until D lands it reads as route 1: 655 and
  484 one rounding from red, `CLAMP_PUSH` +60 at 1.03 times its clause by S126's record, ten plants read green. Then
  it re-derives `CLAMP_PUSH` and the goldens a second time and keeps two pairs that buy nothing under D. Waiting
  costs no measurement: the landing's `src/`, `Bench:` and H1 stand through the rebase.
- **D keeps the test's power.** At 1.5e-6 and above it reads green no plant that today's form reads red on head, la
  or a3, and it reads red the 7, 25 and 10 plants today's rounding hides there (U6). Its one gap, on the landing
  without the pair, is 1132 at -1.5e-6, which route 4 closes.
- **What sets D(iii) and D(iv) apart from the other forms that read green** is their distance from the exact
  difference: at most 3.2e-16 and 2.8e-12, against D(ii)'s 1.08e-7 at the landing's 1132 and `long double`'s 7.1e-9
  (U4). D(ii) reads green on every tree (8.67, 1.34, 17.3 and 24.7 times under on head, the landing, la and a3) and
  (b) 60 times under, but D(ii) keeps each square's rounding and (b) is blind where the floor is.
- **For the builds no gate runs**, D makes A, B and C unnecessary and (a) redundant, and (b), (c) and (d) are worse
  than it on the evidence above. E costs about 15 s in GCC Debug, the portable path one weekly stage, and they read
  the two configurations that diverged here.

*Its weakest point.*

- **S126 waits for D's step.** Under (i) that is one agent step on the workstation, a few hours by my estimate, not
  measured; the H1 is not in the tree meanwhile. If the owner will not wait, route 5 is the honest alternative and
  ends in route 3's state.
- **The pair is taken on a column D reads green.** DEC-316's rule was written for a red; reading its class as
  licence before the red is the owner's to give. If the owner holds "no pair without a red", route 2 is the choice,
  at 1.17 times under with five plants read green at 1132.
- **Things the owner accepts with D:** the coverage check's ulp tolerance, and which pair programs keep today's
  difference in their copies.
- **x86 and glibc only.** The Mac is inferred, not read, until S403's session reads it under (i).

*The Mac, by inference.* This is not measured.

- Apple clang shares x86 clang's front end and its default of contracting within an expression, and every arm64 core has FMA. So the Mac's Debug build most likely contracts what x86 clang's Debug does, and reads like the Mac's Release build.
- What the Mac's Release build reads is not predicted here: its `exp` is Apple's libm. Under today's form, on a3, a one-ulp change in any row's residual can move 655 or 484 by one resolution; under D it cannot move a verdict.
- One command, from the repository root on the Mac, reads its Debug build: `cmake -S . -B .tuning/s407-mac -DCMAKE_BUILD_TYPE=Debug && cmake --build .tuning/s407-mac --target test_tuner_gradient -j8 && ctest --test-dir .tuning/s407-mac -V -R '^test_tuner_gradient$' | grep -E 'worst relative error|ERROR:|values:|test cases'`. With `-DCMAKE_BUILD_TYPE=Release` and another directory, the same command reads its Release build.

## Accept (7)

- **v1's readings** are `adocs/data/S407_readings.txt`, `S407_flags.txt`, `S407_mechanism.txt` and
  `S407_distribution.txt`, by `S407_all.sh` and its six helper scripts.
  - Round two re-ran `S407_all.sh` on its probe, and each file equalled the committed one but for its first line and
    the outdir path. That comparison is in the coordinator's hand-back, not in this diff, so it is reported here and
    not cited as a committed reading.
  - Round three's probe adds DIST4 and SWEEP4 lines only. v1's and v2's parsers match their own line names exactly
    (`S407_distribution.py` DIST, `S407_column.py` SWEEP and ROW, `S407_v2_tables.py` DIST2, ROW, ANA and COL-TAIL),
    so they read it as before.
  - `S407_mechanism.txt` has its trailing blanks stripped on six lines and nothing else changed.
- **Round two's readings** are `adocs/data/S407_v2_tables.txt` and `S407_v2_console.txt`, by `S407_v2.sh`,
  `S407_v2_overlay.py`, `S407_v2_xbuild.py`, `S407_probe.cpp`, `S407_v2_pair.cpp` and `S407_v2_tables.py`.
  `S407_v2_console.txt` holds seven runs and has its trailing blanks stripped on 17 lines.
- **Round three's readings** are `adocs/data/S407_v3_tables.txt` and `S407_v3_console.txt`, by `S407_v3.sh`,
  `S407_v3_s083.py`, `S407_probe.cpp` and `S407_v3_tables.py`, with round two's `S407_v2.sh`, `S407_v2_overlay.py`
  and `S407_v2_xbuild.py`. `adocs/data/README.md` has a row for each file.
- **What re-runs from a clean checkout.**
  - `adocs/data/S407_v3.sh [outdir] [S126 landing dir]` re-runs round three in one call with its default `PHASES`.
    Here it ran as five invocations by `PHASES`, the third stopped by hand under another agent's load and its
    phases run again by the fourth and fifth (`S407_v3_console.txt`).
    `python3 adocs/data/S407_v3_tables.py <outdir>` then rewrites the tables; the committed file is a header line
    naming the command and time, then its output.
  - Without the landing dir, the head half runs alone and says so. The landing, la and a3 halves need S126's diffs,
    which live only in the gitignored, machine-local `.tuning/coord/S126/landing/` on the workstation. Their sha256s
    are printed in the consoles.
  - The same holds for `S407_v2.sh` and `S407_all.sh`.
  - A re-run's files equal these but for the first-line time, the absolute paths, the timings and the loads.
- **`DEV_MANUAL.md` and `MANUAL.md` were checked; neither changes.**
  - No `DEV_MANUAL.md` statement is shown false. Its gradient-check paragraphs give Release readings under GCC and
    clang, which T1 and U1 confirm. It states no Debug or portable reading.
  - Its S206 note on FMA moving a double (`883c255` read with `-ffp-contract=off`, DEC-169) is the same mechanism in
    another place.
  - `MANUAL.md` says nothing about the tests.
- **The TESTS gate is not owed by rounds three and four.** They change only files under `adocs/`, round four this
  file alone; `S407_probe.cpp` and the scripts beside it are built by S407's scripts alone, from scratch directories, and `./clang-format.sh` skips
  `adocs/`. Round two's gate ran 2026-12-06 14:43:29 to 14:56:21 CET in the worktree's `build/` and `build-tune/`
  (82 of 82 in each, the format check silent); the coordinator's gate runs it again on commit.
- **The prose checks** flag nothing: `tools/plan_prose_check.py --prose`, `--citations` and
  `--touches` on this file, with `49af12c`'s tools and with `86098fd`'s once the diff is applied there; their output
  is in the coordinator's hand-back.

## Proposed steps

The ids are the coordinator's, from S409. Each is filed only on the owner's answer, except the two fillers.

1. **On D: "`check_differences()` forms each column's difference without the double sums' rounding".** As the
   recommendation's sub-choice (i) gives it.
   - touches: `tests/test_tuner_gradient.cpp`, `adocs/data/S083_tuner_preconditions.cpp`, `DEV_MANUAL.md`; and
     `adocs/data/S124_factor_gradient_rows.cpp`, with `adocs/data/S126_gradient_rows.cpp` once S126 has landed, only
     if the pair programs move.
   - accepts:
     - the form is D(iv), the row-by-row difference, which needs no `fma`, no `volatile` and no `long double`. The
       other form, D(iii) (exact squares by `std::fma` with the rounded square kept from contraction, the two (sum,
       compensation) pairs differenced before the division), is stated in the step file with S407's reading of it;
     - on the workstation every column of the five cases that call `check_differences()` reads within 1e-8 of D(iii)
       and of S407's `__float128` reading (`adocs/data/S407_probe.cpp`), in gR, gD, gP, cR and cD;
     - every case is green in all five on the tree it lands on;
     - S407's planted-error reading (`S407_v3_tables.py` section 6) re-run on the chosen form: no plant of 1.5e-6 or
       more that today's form reads red reads green, but for a column whose truncation offsets the plant, named (on
       S126's landing, 1132 at -1.5e-6, U6), and the planted-error case's two plants still read red;
     - one check holds the chosen form's mean within a stated number of ulps of `error_range`'s at each case's
       weights, so `error_range` stays inside the cases' reach;
     - a mutant that reverts to today's double sums is killed, and the step names where: on the tree in force (read
       on `49af12c`) it reads red only in GCC Debug and portable (484), on S126's landing in every configuration
       (1132 and 1163, U4); a mutant rounding each side to one double mean (D(i)) reads green on the tree in force
       (at most 4.80e-7) and red on the landing (1163);
     - `S083_tuner_preconditions.cpp`'s clause (3) takes the same form, and `CLAMP_PUSH` is re-derived by it
       (DEC-142): +50 on the tree in force as today, +80 once S126's landing is on it (U10); the pair programs, whose
       rounds read today's difference, either keep their copies with the reason stated or move, re-derived;
     - every other golden that reads the cases is re-derived;
     - the Mac's reading of the five cases, by the command in the question's Mac section, is handed to S403's day
       session on the MacBook as a clause, named in the stamp.
   - excludes: the bound, h, B1, the fixture, `tools/`; the Mac's reading itself, which is S403's. Under
     sub-choice (ii) the last accept becomes that reading, and the step waits for it.
2. **The fallback, only if the owner takes (a) and not D: "`error_range` fuses its square explicitly".**
   - touches: `tools/tuner_trace.hpp`.
   - accepts:
     - the tuner's GCC and clang Release objects compared whole, every function's disassembly (`objdump -d`),
       differ only in `main`'s stack slots and register allocation, and hold the same floating-point instructions
       by `S407_v2_tables.py` section 6's comparison; the test's Release units read the same numbers;
     - GCC Debug and portable read GCC Release's worsts in the five cases;
     - `error_range`'s time a row under portable with software `fma` is stated, as an increment.
3. **Filler, either way (DEC-171: a tool, not play): "`CHESSO_ARCH=portable` gets a scripted test path".**
   - touches: `tools/gate_extra.sh`, its test, `DEV_MANUAL.md`.
   - Why: portable is a shipped arch, since `build_release.sh portable` builds it, and nothing runs its tests. On
     `49af12c` its `test_tuner_gradient` reads red.
   - accepts:
     - a weekly stage configures Release with `CHESSO_ARCH=portable` and runs `ctest -L fast`;
     - its time is stated;
     - today's red is named in the stage's text until S126's landing, D or (a) removes it.
4. **On E: "`gate_extra.sh`'s Debug stage runs `test_tuner_gradient`'s main entry".**
   - touches: `tools/gate_extra.sh`, its test, `DEV_MANUAL.md`.
   - accepts:
     - the stage runs the main entry with its own exclude list at the unchanged 1e-6;
     - its time is stated;
     - a planted red is seen red by the stage;
     - DEC-167 (2) is amended by a decision.
5. **Filler, either way (DEC-171; a test's non-vacuity): "the clamp case hears a curve input only above a rounding
   residue".**
   - touches: `tests/test_tuner_gradient.cpp`.
   - Why: contracting builds count 18 unbound rows on head (20 on the landing) heard through residues of at most
     6.78e-20 from the gradient's own FMAs (group g). Today every curve input is also heard by a real gradient, at
     least 4.08e-7, so no check passes on a residue yet. `!= 0.0` would let one.
   - accepts:
     - the same rows are heard in every configuration;
     - a mutant that leaves an input heard only by a residue is killed.

## Choices the coordinator or the owner can overturn

- **The configurations are the project's own build directories**, plus scratch compiles with their recorded commands.
  Nothing was read on the Mac, and nothing with another libm.
- **The resolution of a column** is one ulp of the larger of its two mean errors, divided by twice its step and by its
  absolute analytic gradient: the move one rounding of one mean makes in the relative error. It is a scale, not a
  measured error.
- **The references.** `long double` (x87, a 64-bit mantissa) is v1's. `__float128` (113 bits) is round two's, and
  round three measures every form's distance from it (U4).
- **The unfusing method.** It is an empty `asm` on each product, so GCC keeps it rounded. A group is a set of
  statements matched by text in a scratch copy, and each match count is checked (`S407_v2_overlay.py`).
- **The timings.** T5 is v2's, nine interleaved runs at a load of 3.1 to 4.2. U9 is round three's, re-taken at 17:03
  once the other agent's busy loops had stopped, each run with its one-minute load (1.2 to 3.5). The first three
  rounds of the four native labels read up to 4.6 times their medians while the machine settled, so medians are
  quoted; the no-FMA pair, interleaved, is steady (113.8 to 131.7 against 284.4 to 302.4 ns a row). The no-FMA figure
  comes from glibc's software `fma` forced by `GLIBC_TUNABLES` on this CPU, not from a CPU without FMA, and it is
  quoted as an increment a row because a ratio moves with the load.
- **D's cost on a CPU without FMA** is derived from U9's increment and the five cases' row evaluations, not timed.
- **The pair readings** use S124's rule with the target named rather than taken from the case's worst. On a3 the case
  is green, so the rule as written would not run. On head in Release, 484 is not the worst.
- **The planted error** is planted offline: each column's analytic gradient times (1 + eps) against the numeric
  sides the probe printed, which do not depend on the analytic one. It reads what `check_differences()`'s metric
  would read; no test binary was run with a plant.
- **The clamp rule in D's forms** (U10) is a scratch copy of each tree's `S083_tuner_preconditions.cpp` built by its
  own recipe. Its form `case` must equal the program as it is, and does.
- **The clamp case at +80** (U11) is read by the probe with `S407_CLAMP_PUSH=80`, the push the rule picks in D's
  forms. No test binary carrying +80 was built, and the rule's other clauses at +80 are U10's.
- **Routes 4 and 5 go beyond the three routes asked for.** la was read to split route 3 and reads route 3's worst;
  route 5 is the sequence the third check named.
- **S126's records are quoted, not read by S407.** The H1 and `Bench:` come from the landing's commit draft and
  a3's 1.95e-7 at +60 from its `S126_a3_goldens.txt`, both in the gitignored, machine-local
  `.tuning/coord/S126/landing/`.
- **Only the main ctest entry is read.** The plant entries are not finite differences and were not run at `-O0` or
  under portable.
- **The routes' agent time** is an estimate from this step's own work, not a measurement.
- **The recommendation** is a judgement over measured facts. A ruling of A or C needs no step from S407 beyond the
  decision itself.
