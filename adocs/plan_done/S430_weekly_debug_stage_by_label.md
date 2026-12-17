id:         S430
goal:       the weekly Debug stage runs every cheap fast test that makes moves, chosen by a ctest label, and `test_tuner_gradient`'s main entry at the unchanged 1e-6 (the owner, DEC-416 (c) and DEC-406)
accepts:    (1) a ctest label names the Debug stage's tests in `tests/CMakeLists.txt`: today's six, the seven cheap fast binaries and the two script tests S362 found making moves; `test_leaf_walk` is not in it and the stage's text says why; (2) `tools/gate_extra.sh`'s Debug stage selects by the label, and its test sees a labelled test run and an unlabelled one not run; (3) `test_tuner_gradient`'s main entry joins the stage at the unchanged 1e-6, after S422, with a planted red seen red by the stage; (4) the stage's time is stated beside S362's reading of about 88 s more a week; (5) the stage's list in `DEV_MANUAL.md` follows; DEC-167 (2) is amended by the decisions cited
touches:    tools/gate_extra.sh, tests/CMakeLists.txt, tests/, DEV_MANUAL.md
excludes:   the Release and sanitizer stages; `test_leaf_walk` under Debug; any change to a test's assertions
decisions:  DEC-416, DEC-406, DEC-167, DEC-141
closes:
paused_by:
author:     Opus 5.5 subagent, briefed by the coordinator: written 2026-12-17 on `1fb4e1ba` in `chesso-s430`
done:       2026-12-17 -- on `1fb4e1ba` with this tree (`chesso-s430`): (1) the label `debug` holds the sixteen, read by `ctest -N` against the names written in the driver, all still `fast`, none `slow`; `test_leaf_walk` out and the stage's text says why; (2) the stage runs `ctest -L '^debug$'`; its test red on the base's script with the six predicted lines and `ok` here, 7.17 s under ctest; case 19 sees the labelled test run and the `fast`, `debug_slow` and `nodebug` ones not; U1, U2 and U3 killed; (3) the whole stage green, and with 1.5e-6 planted in `central_difference()` red with `test_tuner_gradient` its one failed entry of sixteen, green once restored; (4) 454.20 s of ctest, 72.49 s more than the six's 381.71 s, against S362's 88 s; the largest share of a limit 28.7 %; (5) `DEV_MANUAL.md` follows, `MANUAL.md` checked, no change; DEC-167 (2) amended by DEC-416 (c) and DEC-406, no decision written; the full suites are left to the landing gate: the landing commit is made only on a green `tools/gate.sh`, which runs TESTS in both builds and the format check on the tree it holds; no file under `src/` changes, so no bench; DEC-141's second tier not owed; S467 filed

## Why

`gate_extra.sh`'s Debug stage is the only place `src/`'s asserts run, and it runs six binaries; S362 found eight
more fast binaries and two script tests that make moves, and S407 found that no gate runs `test_tuner_gradient`
under Debug, where it read red on `49af12c`. The owner chose option C and a route with D (DEC-416, DEC-406).

## Order and price

Filler (DEC-171), after S422. One compile window in Debug.

## Work

Part one, 2026-12-17 from 11:18, on `1fb4e1ba` (the scratch commit holding S399 and S395): text only, no build and
no run, the machine held by others.

**The label.** `debug`, set by `set_property(TEST ... APPEND PROPERTY LABELS debug)` beside each registration in
`tests/CMakeLists.txt`, so `fast` stays and a test joins where it is written. Sixteen entries: DEC-167 (2)'s six
(`test_chesso`, `test_openings`, `test_movegen`, `test_evaluation`, `test_search`, `test_engine`), one line under
their six registrations; the seven cheap fast binaries S362 measured (`test_datagen`,
`test_audit_datagen_mate_on_hundredth`, `test_audit_fen_semantics`, `test_en_passant_key`, `test_audit_go_infinite`,
`test_invariants`, `test_uci_surface`); the two datagen script tests (`test_datagen_exit`, `test_datagen_repetition`);
and `test_tuner_gradient`'s main entry, not its plant entries. `test_leaf_walk`'s registration says why it has no
label: 297 s in Debug under load (S362), half the 600 s limit. Nothing else in the file moves: no test's command,
timeout or assertion.

**The stage.** `stage_debug()` runs `ctest ... --no-tests=error -L '^debug$'` in `build-debug`, with no list of names
in the script. Anchored, because `ctest -L` takes a regex matched against each label: a bare `debug` would also take a
label such as `debug_slow`. Its comment now says what the label holds and why `test_leaf_walk` and the mate binaries
are out.

**Its test**, `tests/test_gate_extra_script.sh`. Case 1 asks that the Debug stage's call carries a `-L` and no `-R`.
New case 19 hands that one call to the real `ctest`, over a `CTestTestfile.cmake` it writes into the sandbox's
`build-debug`: four tests, each a `sh -c` touching a file, labelled `fast;debug`, `fast`, `fast;debug_slow` and
`fast;nodebug`. Only the first may run; then, that test made red, the stage and the run must be red. The stub keeps
every other call; the real `ctest` is found before `PATH` is cut to the stubs, and its absence is a failure, not a skip.

Stated before any run. On `1fb4e1ba`'s `tools/gate_extra.sh` the test exits 1 with six lines and `6 failure(s)`: case 1
"selects by no label" and "keeps a -R list beside its label"; case 19 "exited 1 with the labelled test green", "no DONE
marker naming the one debug stage", "the test labelled debug did not run" and "the labelled test red never ran" (the
six-name regex selects none of the four, and `--no-tests=error` makes that red). On this tree: `ok`. The mutants, in
`.tuning/coord/S430/mutants/`: U1, the label unanchored (`-L 'debug'`): two lines, `prefixed` and `suffixed` ran; U2,
no end anchor (`-L '^debug'`): one line, `prefixed` ran; U3, `stage_debug()` returning 0: two lines, "exited 0 with
the labelled test red" and "did not fail the debug stage".

**The planted red**, accept (3): `central_difference()`'s result times (1 + 1.5e-6), S407's planted size, on every
column at once, so the main entry's worst reads at least about 1.4e-6 against the unchanged 1e-6 whatever the column.
The whole Debug stage then exits red with `test_tuner_gradient` its one failed test of sixteen. Not re-read here: S422's
m1, the double sums, which S422 read red only in GCC Debug and portable on its tree; this tree has S126's landing and
the evaluation changes since, so its reading is not known.

**The time**, accept (4). Expected ctest total about 490 s: the six's 381.71 s in today's weekly stage
(`.tuning/gate_extra_2026-12-17/03_debug.log`, the stage 419 s), S362's seven 81.24 s and two 6.59 s, both upper sizes
read under load, and the main entry's 14.4 to 16.1 s in GCC Debug (S407's v2 console). About 105 s more a week against
S362's 88 s. Each test is held under nine tenths of its own limit as ctest reports it (DEC-446 (2)); none is raised.

**Documents.** `DEV_MANUAL.md`: the by-hand command for stage 3, its table row (the list, the label, what is out and
why; the wall cell names the old reading and this file), and the guard's paragraph (nineteen cases, case 19 and the
real ctest; S197's M4, whose anchor was the six-name regex, is gone). `MANUAL.md` checked: the UCI surface, no change.
DEC-167 (2) is amended by DEC-416 (c) and DEC-406 as recorded; no decision is written here. No other document names
the old list: `AGENTS.md`'s TESTS rule says "the Debug binaries", still true; `adocs/specs.md` cites stage 4 only.
`adocs/data/S197_script_mutants.py` is a record of its commit and keeps its M4; run today it stops on that anchor.

No file under `src/` changes, so no bench. DEC-141's second tier is not owed: no `make_move`, generator or search
change.

**Found, outside the step.** Tests registered since S362 that make moves or search, so not in its list or the label:
`test_audit_position_unknown_base`, `test_audit_tab_separator`, `test_audit_fen_numeric_fields`, `test_hash_allocation`
and `test_conversion` (C++, by grep for `make_move`, `go` and `bench`), and `test_uci_line_ends` and
`test_bare_fen_relay`, which drive the engine binary over UCI. Filed as S467.

**Part two, 2026-12-17, on `1fb4e1ba` with this tree; logs in the coordinator's `.tuning/coord/S430/p2/`.** The
driver started at 11:31:22, held `NO_COMPILE` from 11:33:02, and its log ends `S430-P2 RUN-DONE` at 11:49:46. Every
reading was as predicted.

- R0: the Debug build of every target, 37 s.
- R1: `ctest -N -L '^debug$'` lists the sixteen, `Total Tests: 16`; all sixteen still in `fast`, none in `slow`;
  limits 600 s, and 60 s for the two script tests. The driver's `comm` ran outside the C locale and warned that its
  input was unsorted; the two set checks were read again under `LC_ALL=C` on the same files: none missing, none slow.
- R2: on `1fb4e1ba`'s `tools/gate_extra.sh` the test exits 1 with the six predicted lines and `6 failure(s)`; here
  `ok`; under ctest in `build-debug`, 7.17 s of its 60.
- R3: U1 killed by two lines (`prefixed`, `suffixed` ran), U2 by one (`prefixed` ran), U3 by two ("exited 0 with the
  labelled test red", "did not fail the debug stage").
- R4: `STAGES=debug tools/gate_extra.sh`: `GATE-EXTRA-DONE 1 stages 455 s`, exactly the sixteen ran, 16 of 16, none
  of the unlabelled ones checked. **454.20 s of ctest, 72.49 s more than the six's 381.71 s in today's weekly run,
  against S362's 88 s.** The seven 54.49 s (`test_uci_surface` 38.94, `test_invariants` 12.77,
  `test_audit_go_infinite` 2.65), the two script tests 4.67 s, the main entry 13.96 s. Largest share of a limit:
  `test_movegen`, 172.42 s of 600, 28.7 %; no limit raised.
- R5: with the plant the stage exits 1, `GATE-EXTRA-FAILED: debug`, `test_tuner_gradient` the one failed entry of
  sixteen: worst 1.53846e-06 at parameter 811, and the factor, clamp and group cases red at 1.51e-6 to 1.54e-6.
  `tests/` restored, the entry rebuilt, passed in 14.33 s.
- R6: nothing unstaged or untracked, the staged diff's sha256 unchanged.
