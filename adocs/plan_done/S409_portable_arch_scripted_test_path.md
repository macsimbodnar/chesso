id:         S409
goal:       the portable arch, which `build_release.sh portable` ships, has a scripted test path: a weekly stage of `tools/gate_extra.sh` configures a Release build with `CHESSO_ARCH=portable` and runs the fast label, so a red that only that arch reads is found by a script and not by chance
accepts:    (1) `tools/gate_extra.sh` gains a stage that configures Release with `CHESSO_ARCH=portable` in its own build directory under `OUT`, builds it and runs `ctest -L fast`, red when a test fails, is skipped or does not run, in the form the other stages take (`STAGES` selects it, its log is named, the terminal marker counts it); (2) the stage is green on the tree the step lands on, every entry of the fast label run; a red it finds there is a finding fixed first, never an entry excluded to get green; (3) `tests/test_gate_extra_script.sh` holds the stage as it holds the others: listed, selected by `STAGES`, and a planted failing test seen red through it, observed red first; (4) the stage's time on this machine is stated in `DEV_MANUAL.md` beside the other stages', with the load it was read at, and the weekly line counts the stage; (5) the TESTS gate in both builds and the format check green; `MANUAL.md` checked; no `src/` change
touches:    tools/gate_extra.sh, tests/test_gate_extra_script.sh, DEV_MANUAL.md
excludes:   the portable build in the TESTS gate of every commit; the Debug stage's list (S407's option E, the owner's, DEC-167 (2)); any change to `tests/test_tuner_gradient.cpp` or its bound; `src/`; the Mac
decisions:  DEC-141, DEC-171
closes:
paused_by:
author:     Opus 5.5 subagent, briefed by the coordinator: written 2026-12-17 on `5d924ccf` in `chesso-s409`
done:       2026-12-17 15:35 -- on `5d924ccf` with this tree (`chesso-s409`): (1) `stage_portable()`, seventh in `all_stages`, configures `<OUT>/build-portable` at Release, `CHESSO_ARCH=portable`, `CHESSO_TUNE=OFF`, `CHESSO_PGO=off`, builds every target and runs `ctest -L fast`, red on a failed, skipped, disabled or not-run test; (2) `STAGES=portable tools/gate_extra.sh`: `GATE-EXTRA-DONE 1 stages 538 s`, 121 of 121 fast entries passed, none skipped, 0 FMA instructions in `test_tuner_gradient`; no red, nothing excluded; (3) case 20 and cases 1, 2, 13 and 18; red on `5d924ccf`'s script with `23 failure(s)`, `ok` here, six cuts killed; (4) `DEV_MANUAL.md`: 538 s at a one-minute load of 0.75 to 8.46, the weekly line "all seven stages"; (5) `MANUAL.md` checked, no change (no UCI surface moves); the landing commit is made only on a green `tools/gate.sh`, which runs TESTS in both builds and the format check on the tree it holds; no file under `src/` changes, so no bench; DEC-141's second tier not owed

## Why

S407 read `test_tuner_gradient`'s endgame factor case red under `CHESSO_ARCH=portable` Release on `49af12c`,
6.53854e-6 at parameter 484 against the bound 1e-6, and nothing the test reads changed up to `86098fd`. No script
found it: the TESTS gate builds native Release, the tune build and nothing else, and `gate_extra.sh`'s six stages
build Debug, the sanitizers and clang, all native. Portable is not a scratch configuration: `build_release.sh
portable` builds a binary the release ships (S366 proves which commit it is). A shipped arch whose tests no script
runs is a class, and 484 is its first instance. Filler under DEC-171: a tool's reach, not play.

## Order and price

After S126's landing: S407 read S126's refit green at 484 in every configuration under every route the owner's
question lists, so on that tree the one red S407 found is gone and the stage names no known red. What else the fast
label reads under portable nobody has run, which is what accept (2) is for. Before S388, which runs `gate_extra.sh`
on the frozen tree. One more Release build and one fast label a week, minutes; agent work, with one
compile window for the TESTS gate and the stage's own run.

## Work

Part one, 2026-12-17 from 14:57, on `5d924ccf`: text only, no build and no ctest of the tree, the machine held by
others. The script's test ran by hand on stubs, at `nice -n 10`, never beside a `test_s380_stage.py`.

**The stage.** `stage_portable()` in `tools/gate_extra.sh`, seventh and last in `all_stages`, so no stage is
renumbered. It configures `<OUT>/build-portable` with `-DCMAKE_BUILD_TYPE=Release -DCHESSO_ARCH=portable
-DCHESSO_TUNE=OFF -DCHESSO_PGO=off`, refuses a cache that does not carry all four, builds every target and runs
`ctest -L fast --no-tests=error`, its output written to `build-portable/ctest_fast.log` and copied into the stage's log.
A test that fails or has no executable makes ctest exit non-zero; a test that exits its `SKIP_RETURN_CODE` or is
`DISABLED` leaves ctest's exit 0 and is listed under "The following tests did not run:", which the stage reads as red.
`configure_and_verify()` takes an absolute directory as well, for the one under `OUT`.

**The configuration, read from `build_release.sh`.** That script passes `CMAKE_BUILD_TYPE=Release` and
`CHESSO_ARCH=portable` and leaves `CHESSO_TUNE` at its default `OFF`. Where the two still differ: the release is PGO
(`CHESSO_PGO=generate`, the workload, then `use`, on the `chesso` target), the stage is not, so the engine's layout
and inlining differ but not its arithmetic, as x86-64-v2 has no FMA to contract into; the stage builds every target,
the script `chesso` alone; the stage uses ccache as the launcher. On an arm64 Mac the stage is red at the configure,
because `cmake/arch.cmake` refuses `-march=x86-64-v2` there; the release cannot be built there either.

**The prediction, by reading, before any run.** Of the fast label's entries:

- Most likely to read differently: the five plant entries of `test_tuner_gradient` (`base`, `pawns`, `threats`,
  `king_safety`, `endgame`). Each is a fit whose epochs were set at the smallest green measured in native Release
  (the threats plant's 96000), and no one has read them without FMA: S407 read neither the plants at `-O0` nor under
  portable, and the Debug stage holds only the main entry. The sanitizer and clang stages read them green, both native.
  The threats plant's clock: 39.5 s native against its 240 s limit; the others under 15 s against 60 s.
- Read before and expected to hold: `test_tuner_gradient`'s main entry, which S422 read green in portable on its tree
  and S407 on S126's landing.
- Never read under portable or Debug, low risk: `test_audit_design`, a central difference per row at `H = 1e-3`
  against `1e-6`, with no long sum behind it.
- Skip, and so red here, while a process their orphan check matches is alive (a real engine, Stockfish, fastchess, a
  name ending in `chesso`): `test_s380_stage` and `test_s380_stage_run`. Their other conditions hold on the
  workstation: the book, 12 cores, the pinned kernel, and `CLAIM_BIN` for `run`'s E2 and E3. The four that need
  python-chess skip where `CHESSO_CHESS_PYTHON` has none; its default, the venv, has it here.
- Everything else holds: the search's one floating-point sum, `build_lmr_table()`'s, divides a product before it adds,
  so FMA has nothing to fuse there, and the rest of `src/` is integer but the clock, so node counts and their goldens
  do not move with the arch; `test_uci_surface` accepts `portable` in `id name`; the script tests run stubs;
  `test_trace_sink_tls` reads the objects under its own build directory; and no fast test reads the build directory's
  place relative to the tree. The engine-heavy fast tests, `test_mate_carry` at 22.5 s and `test_mate_breadth` at
  18.3 s natively, keep room under 60 s.

**Its test**, `tests/test_gate_extra_script.sh`. Case 1: seven stages, `build-portable` configured under `OUT` with
the four values, built, its fast label run with `--no-tests=error`, after build-clang-tune's; not in the tree.
Case 2: the stub's red fast label fails `sanitize clang portable`. Cases 13 and 18: seven stages, `07_portable.log`.
New case 20 hands the portable stage's ctest call to the real ctest over a `CTestTestfile.cmake` written into
`<OUT>/build-portable`: `fast_one` (`fast`), `fast_two` (`fast;debug`) and `slow_one` (`slow`), each touching a file.
Green: the two fast ran, the slow did not, `GATE-EXTRA-DONE 1 stages`. Then a fourth test, `fast`, red, exiting 77
under `SKIP_RETURN_CODE 77`, `DISABLED`, or with no executable: each `GATE-EXTRA-FAILED: portable`, with `fast_one` run.
Last, the stub's cache without `CHESSO_ARCH`: refused by name, not built.

Red first: on `5d924ccf`'s `tools/gate_extra.sh` the test exits 1 with `23 failure(s)` (`S409_red_base.txt`): case 1's
seven stages and five lines on the unconfigured `build-portable`, case 2's marker, case 13, case 18's marker and
`07_portable.log`, and thirteen lines of case 20, whose stage does not exist. On this tree: `ok`, 1.9 s. Six cuts of the
stage, each killed (`mutants/`): P1, the skip line not read: four lines, skip and disabled exit 0; P2, ctest's status
ignored: five lines, red and Not Run exit 0, and case 2; P3, `-L fast` dropped: three lines, `slow_one` ran; P4, the
directory in the tree: six lines in case 1; P5, `-DCHESSO_ARCH=portable` not passed: eighteen lines; P6, the arch not
verified: three lines in case 20, the stale cache built.

**Documents.** `DEV_MANUAL.md`: the weekly line counts seven stages; the order sentence; the table's row 7, its wall
read in part two; the paragraph on stage 7 with the by-hand commands, where it differs from the release, and the skip
rule; the clang paragraph no longer calls clang last; the guard's paragraph has twenty cases and case 20.

**Part two, 2026-12-17, on `5d924ccf` with this tree; logs in the coordinator's `.tuning/coord/S409/p2/`.** The
driver started at 15:09:49, took `NO_COMPILE` at 15:25:30 (load 0.75 1.06 1.29, 12 cores), and its log ends
`S409-P2 RUN-DONE` at 15:34:39. Every reading was as expected.

- R0: the doctest submodule at its recorded commit; no process the S380 tests' orphan check matches.
- R1: `STAGES=portable tools/gate_extra.sh`: `GATE-EXTRA-DONE 1 stages 538 s`. `ctest -N -L fast` lists 121, and the
  log reads `100% tests passed, 0 tests failed out of 121`, nothing under "did not run". The cache
  `CHESSO_ARCH:STRING=portable`, `-march=x86-64-v2` in the compile commands and no `-march=native`; 0 FMA instructions
  in `test_tuner_gradient` (the native `build/`'s 163). The tests 470.47 s of the 538; the slowest
  `test_s380_stage_run` 74.59 s (300 s limit), `test_tuner_gradient_plants_threats` 44.15 s (240 s), `test_mate_carry`
  23.93 s, `test_mate_breadth` 19.06 s. One-minute load 0.75 to 8.46 over 18 samples, the peak in the build.
- R2: not run, as stated before the run: the stage's whole label is over the two-minute allowance.
- R3: `test_gate_extra_script` alone under ctest in the portable build, 1.76 s, `ok`. Inside R1's label it read
  7.08 s, at a load of 1.20 at the nearest sample; the logs do not show what the difference is.
- R4: the prose, citation, touches and gate checks, `doc_statement_check` and `test_plan_citations` silent;
  `S414-INDEX-OK`; S385 every path covered; the staged diff still sha256 `3c42f290`.

**The prediction against the reading.** The five plant entries, the ones most at risk, are green without FMA:
`base` 5.80 s, `pawns` 15.73 s, `threats` 44.15 s, `king_safety` 7.65 s, `endgame` 6.75 s. The main entry green at
3.42 s, as S422 and S407 read it; `test_audit_design` green at 0.34 s; `test_s380_stage` and `test_s380_stage_run` ran
and passed, no foreign process being alive. No entry read otherwise than predicted, and none timed out.

**Closing.** `DEV_MANUAL.md`'s row 7 states the 538 s and its load, and the guard's time now reads 2 to 7 s with both
readings. `MANUAL.md` checked: no UCI surface moves. The `status.md` and S452 sentences that count six stages are the
coordinator's, handed over with the landing lines.
