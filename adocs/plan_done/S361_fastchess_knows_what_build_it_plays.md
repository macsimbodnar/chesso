id:         S361
goal:       `fastchess.sh` decides "this is an A/A" from what reaches the binary and refuses a candidate whose build is not the one a verdict is taken on; `rating.sh` reads the same
accepts:    (1) `tests/test_audit_fastchess_candidate.sh` is registered under the fast label and green, its cases 1, 2 and 4 seen red at `e6037c2` first: with REF unset, an untracked note or an edited tracked document does not turn HEAD against HEAD into an SPRT named `cand-<HEAD>+<hex>`; the script decides `same_build` from the saved `candidate.diff` (no path that reaches the binary: `src/`, `cmake/`, `CMakeLists.txt`, the embedded book) or builds `chesso` before the snapshot as `tools/gate.sh` does, the choice argued in the step file, and an A/A still needs `AA=1`; (2) the candidate's `CMAKE_BUILD_TYPE`, `CMAKE_CXX_COMPILER`, `CMAKE_CXX_FLAGS`, `SANITIZER` and `CHESSO_PGO` are read from its cache: a candidate that is not Release with no extra flags is refused by name, compiler and build type are printed on the `config` line, and `ref_cache_ok` asks the same of the reference; `rating.sh` carries the same lines; (3) the `fastchess` command line is unchanged, shown by a diff of the command the two versions print for one fixed input, so DEC-143 owes no A/A; (4) `tests/test_fastchess_script.sh` and `tests/test_rating_script.sh` hold every earlier property and gain a case for each refusal, red first; `DEV_MANUAL.md` follows; both gated builds green
touches:    fastchess.sh, rating.sh, tests/test_audit_fastchess_candidate.sh, tests/test_fastchess_script.sh, tests/test_rating_script.sh, tests/CMakeLists.txt, DEV_MANUAL.md
excludes:   the match's regime, bounds, book, adjudication and concurrency; S356's stamp test, which lands first or with this step by the same agent; the resume, which is S363's
decisions:  DEC-143, DEC-020, DEC-254, DEC-171
closes:     2026-12-01_tools_methods-F01, 2026-12-01_tools_methods-F02
blocks:
paused_by:
author:     Opus 5.5 subagent, briefed by the coordinator: written 2026-12-17 on S356's tree in `chesso-s361`
done:       2026-12-17 -- on S356's tree: (1) `tests/test_audit_fastchess_candidate.sh` registered under the fast label as the audit wrote it, cases 1, 2 and 4 red at `e6037c2` and on S356's script, green now; `same_build` is read from the two sides' trees, the reference commit's against the candidate commit's or the tree `candidate.diff` is made of, path by path against `src/`, `cmake/` and `CMakeLists.txt`, for every REF, the choice argued below, and an A/A still needs `AA=1`, cases 44 and 47; a binary older than a build input is refused in both scripts with `cmake --build build --clean-first` in the words, cases 48 and rating 25; (2) a `build/` that is not plain Release is refused by the setting's name in both scripts before anything is written, cases 45 and rating 24, a `build` line under the unchanged `config` line prints build type and compiler, and `ref_cache_ok` rebuilds a reference that is not plain Release, names another compiler or release flags, or whose compiler's kept version line is absent or changed, case 46; (3) the `fastchess` argv byte-identical before and after in six launch shapes and in `rating.sh`'s two, so DEC-143 owes no A/A; (4) every earlier case kept, each new one red first, on S356's scripts in round 1 and on round 1's in round 2, seven mutants each killed by a named case; `DEV_MANUAL.md` rewritten where it said a dirty tree plays and where it listed what `ref_cache_ok` asks, `MANUAL.md` checked, no change; the landing commit is made only on a green `tools/gate.sh`, which runs TESTS in both builds and the format check on the tree it holds; no file under `src/` changes, no bench; no step filed

## Amendment, 2026-12-17 (by the coordinator)

Accept (2) says the compiler and build type "are printed on the `config` line". They print on a `build` line of their
own, under `config`, because `adocs/data/S126_boundary.sh` and `S374_near_drift.sh` match the `config` line whole.
Nothing else in the accept changes.

## Why

`2026-12-01_tools_methods-F01` and `-F02`, both medium. The guard that stops HEAD playing HEAD as a verdict asks
whether the tree equals HEAD, and a document edit or an untracked file answers no; and the script matches two of
the candidate's build settings and reads no other, so a `build/` that is not Release plays a Release reference with
nothing on the banner. No recorded verdict is affected (the audit read all eight working-tree verdicts). DEC-020 is
why attribution matters here: one run reported +301 Elo and meant nothing. Scheduled ahead of the other fillers
because every SPRT passes through this script.

## Work

2026-12-17, 13:10 to 13:25, and a second round 13:25 to 13:40 after review, on S356's tree in `chesso-s361`. Text and stub runs only: no build, no ctest, no engine.
Each script test run by hand at `nice -n 10`, one at a time, after a check that no `test_s380_stage.py` ran.

**The choice: read the diff, not build.** `same_build` is decided from `git diff-tree` between HEAD and the tree
`candidate.diff` is made of, before anything is written. With REF at HEAD and a change that touches none of
`build_inputs` (`src/`, the embedded book with it, `cmake/`, `CMakeLists.txt`), the run is an A/A. Building in the
script was refused for three reasons:

- it makes every launch a compile, and one can race a build of `build/` in progress, as `tools/gate.sh` runs one;
- it does not decide the question: a document edit builds a `-dirty` binary whose code is HEAD's;
- the audit's test has no `cmake` stub, so a build would force a change to that test, which the step forbids.

A stale binary is S356's stamp check, not this one. The cost of the list: a path it misses refuses a real change by
name, and the hint says to add it to `build_inputs`. A comment-only `src/` edit still plays an SPRT.

**The refusals.**

- REF at HEAD, the change outside `build_inputs`: "reference <sha> is HEAD and the tree changes only paths outside
  build_inputs (src cmake CMakeLists.txt), which reach no binary: <up to three paths>[ and <n> more], so both sides
  are the same build and there is nothing to measure; change something, or set AA=1 ...; a path named here that does
  reach the binary belongs in build_inputs in fastchess.sh". With `AA=1` the banner says "with no change that reaches
  the binary".
- `git diff-tree` failing: "git diff-tree exited <n>, so whether the tree's change reaches the binary is unknown".
- A working-tree `build/` that is not plain Release, in `fastchess.sh`: "build/ is configured <setting> '<value>'[, ...]
  (<cache>), and the reference is a plain Release build, so the two would differ by the build and not the change;
  remove build/ and configure it as DEV_MANUAL.md's Build section gives, rebuild and run again". In `rating.sh` the
  middle reads "and a rating is taken on a plain Release build". The settings: a build type other than `Release`, an
  empty one included; any `CMAKE_CXX_FLAGS`; `SANITIZER` true as CMake reads a boolean; `CHESSO_PGO` other than `off`.
- A cached reference built so, or with another compiler than `build/` records: not refused but rebuilt, with
  "Cached reference <sha>: built <setting>, not a plain Release build." or "... built with '<a>', candidate with
  '<b>'.". `build_ref` passes `build/`'s compiler to `cmake`, so the rebuilt one answers green next time.

A key a cache does not hold reads `unrecorded` on the `build` line and refuses nothing. Every cache cmake writes
holds all five; the test stubs hold only some. Under `CAND` `build/` is not played and not asked. Size
after both rounds: `fastchess.sh` +232 -65, `rating.sh` +46.

**Tests.** `tests/test_fastchess_script.sh` gains case 44 in `refs` and cases 45 and 46 in `builds` in round 1,
cases 47 and 48 in round 2, 48 properties.
Case 44 refuses an untracked note and an edited tracked document, plays `AA=1` with its line, and plays one new
untracked file under each of `src/`, `cmake/` and `CMakeLists.txt`. Case 45 refuses Debug, RelWithDebInfo, an empty
type, `-pg`, `SANITIZER=ON` and `CHESSO_PGO=use`; a plain Release `build/` plays with its line, and `CAND` plays beside
a Debug `build/`. Case 46 rebuilds a cached reference that is Debug, `-pg`, sanitized, PGO `generate` or `clang++`,
after a plain control that is not rebuilt. `tests/test_rating_script.sh` gains case 24, the same refusals and two
banner controls.

The fixture changes the accepts need, no assertion weakened:

- the sandbox commits a tracked `src/engine.cpp`;
- cases 3, 27 and 29 edit or add their file under `src/`, so it still reaches the binary;
- the stub `cmake` records the build type and compiler it is given;

`tests/CMakeLists.txt` registers the audit's test; it is unchanged.

**Red.** On S356's `fastchess.sh`: 18 `FAIL` lines, all in cases 23, 44, 45 and 46. The audit's test: cases 1, 2 and 4
red at `e6037c2` and on S356's script. On S356's `rating.sh`: 14 `FAIL` lines, all in case 24. **Green**: the four
parts and `all`, the audit's test, the whole rating test.

**Mutants**, each killed:

- M1, the path check replaced by "reaches": case 44, four `FAIL`, and audit cases 1 and 2;
- M2, `cmake` dropped from `build_inputs`: case 44's `cmake/extra.cmake` control;
- M3, the compiler check in `ref_cache_ok` dropped: case 46's `clang++`;
- M4, the flags check in `rating.sh` dropped: rating case 24's `-pg`.

**The command line.** S356's harness, both scripts in one sandbox per shape: the five shapes S356 ran, and `AA=1
ROUNDS=100` beside an untracked note, an A/A under the new guard. All six identical, 39 to 45 arguments. `rating.sh`:
case 21, run against S356's script, reads both its argvs identical.

**Round 2, after review.** Five findings, each fixed and, where a case can show it, red first on round 1's script:

- the A/A guard read `build_inputs` only when REF was HEAD, so a clean tree against `REF=HEAD~1`, with only a document
  committed between them, played the same code as an SPRT, and so did `CAND=HEAD REF=HEAD~1`. The two sides' trees
  are now compared for every REF; the sha equality stays as the short way. Case 47. The refusal reads "<the working
  tree | candidate <sha>> and reference <sha> differ only in paths outside build_inputs (...), which reach no binary:
  <paths>, so both sides are the same build ...". Its `git diff-tree` failure branch is unread by the tests, which
  have no git that fails there alone; the code says so;
- a binary built `-dirty` and then edited again passed: the stamp and `git diff HEAD` agree. In working-tree mode a
  file under `build_inputs` newer than `build/src/chesso` is refused, as `adocs/data/S426_sprt.sh` asks it: "<file> is
  newer than <binary>, so the binary may not hold the tree's change; rebuild it with 'cmake --build build' and run
  again". Case 48;
- `ref_cache_ok` knew the compiler by its path. A built reference now keeps the first line of its compiler's
  `--version` in `build/chesso_cxx_version.txt`, read without a pipe, and is rebuilt when the line is absent or the
  compiler answers another; `CMAKE_CXX_FLAGS_RELEASE` is compared with `build/`'s and passed to `cmake`. Asked only of
  a cache that names a compiler, as every cache cmake writes does. Every cached reference built before S361 is rebuilt
  once at its next use. Case 46's new entries;
- the build refusal came after the output directory and `candidate.diff` were written. The configuration block now
  runs before both; case 45 asserts that nothing is left;
- the `config` line is back to `arch <a>  tune <t>`, which `adocs/data/S126_boundary.sh` and `S374_near_drift.sh`
  match whole; the build type and compiler print on a `build` line of their own, in `rating.sh` too. Case 23 is back
  to its S356 form. The amendment above records it.

Fixture changes in round 2, no assertion weakened: the sandbox's second commit changes `src/engine.cpp` too, so
HEAD~1 against HEAD is not an A/A; case 29 rebuilds its stub after its untracked source, and case 44's controls after
their file, as case 48 requires; cases 45 and 46 use a stub compiler that answers a version line.

Red on round 1's `fastchess.sh`: 22 `FAIL` lines, in cases 23, 45, 46, 47 and 48; on its `rating.sh`, the two banner
controls of case 24. Green: the four parts and `all`, 48 properties, the audit's test, the whole rating test. Mutants:
M5, the trees read only when REF is HEAD, killed by case 47; M6, the newer-source refusal dropped, case 48; M7, the
version-line check dropped, case 46's changed line. The six argv shapes identical again, the same checksums as round 1.

**Round 3, 2026-12-17, 13:40 to 13:50.** Three items from the coordinator:

- the stale-binary refusal printed `cmake --build build`, which can leave the binary older: for a newer `cmake/`
  file, `CMakeLists.txt` or a header `chesso` does not read, Ninja reruns cmake or nothing and relinks nothing, so
  the next launch is refused again. Both scripts now print `cmake --build build --clean-first`, with one comment
  line why. This is read from Ninja's rules, not run: no compile was allowed while a gate held the machine. Case 48
  asserts the words and gains a control: a newer `cmake/extra.cmake` is refused, then a binary made newer plays;
- `rating.sh` had the same gap. It asks the same, in the same words. Rating case 25, red on round 2's `rating.sh`
  (it played the older binary), green now; `find` joins the rating sandbox's utilities;
- the amendment above, for accept (2).

Red on round 2's scripts: case 48's two refusals named the old command; rating case 25 played. Green: the four parts
and `all`, 48 properties, the audit's test, the whole rating test with case 21 identical against S356's script. The six
argv shapes identical, the same checksums.

**Left.** A `CXXFLAGS` in the environment reaches a freshly built reference, which is not judged again after it is
built; nothing in the tree sets one. A source deleted after the build leaves nothing newer than the binary, so the
stale-binary check does not see it.
