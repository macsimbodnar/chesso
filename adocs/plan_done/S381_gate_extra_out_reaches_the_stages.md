id:         S381
goal:       `tools/gate_extra.sh` takes `OUT` out of the environment once it has read it, so its documented `OUT=<dir>` invocation no longer reaches the `fast` label its stages run, where `adocs/data/S152_reading.sh` refuses it and `test_s152_void_anchor` goes red
accepts:    (1) a failing test first, the failure observed: a case in `tests/test_gate_extra_script.sh` drives the nested `tools/gate_extra.sh` over its fake tree with `OUT` set and fails because a stage sees `OUT` in its environment, run and seen red on the unfixed script; (2) the fix: `tools/gate_extra.sh` unsets `OUT` after `outdir` is read from it, as it unsets `STAGES` (S225); the outdir is still the one `OUT` names; (3) the reproduction below exits 0 under `OUT=<dir> tools/gate_extra.sh`'s environment, the new case and case 11 are green, no test relaxed or deleted, `test_s152_void_anchor` and `S152_reading.sh`'s refusal unchanged; (4) both gated builds and the `fast` label green, the format check clean; `STAGES=sanitize OUT=<dir> tools/gate_extra.sh` ends `GATE-EXTRA-DONE` with its logs in `<dir>`
touches:    tools/gate_extra.sh, tests/test_gate_extra_script.sh, DEV_MANUAL.md (the extra gate's section, if it states the `OUT` override)
excludes:   any change to `adocs/data/S152_reading.sh`, `adocs/data/S267_reading.sh` or `adocs/data/S375_reading.sh` and their refusal of a caller's `OUT` (that refusal is right: a booked run takes no output path from its caller); any change to `src/`
closes:
paused_by:
author:     Opus 5.5 subagent, 2026-12-05, briefed by the coordinator
done:       2026-12-05 -- the suite green in both builds at the closing commit (`tools/gate.sh`, the coordinator's); case 18 of `tests/test_gate_extra_script.sh` (the `ctest` stub records `OUT` in a log of its own, `ctest_out`, case 11's untouched) seen red first on the unfixed script, one failure, `18: OUT reached a stage's environment`, its marker and log checks passing; the fix is `unset OUT` directly under `outdir="${OUT:-/tmp/chesso_gate_extra_${stamp}}"`, before any stage, the outdir still the one `OUT` names; two mutants killed by case 18 (the unset removed: 1 failure; moved above the read: 8, case 1's INV-6 check among them); the three tests that refuse an inherited `OUT` -- `test_s152_void_anchor` (12 failures, the step's), `test_s380_stage` (7) and `test_s380_stage_run` (8 and a `run_path` traceback, S398's ground), both through `S380_stage.sh`'s same refusal loop -- each exit 0 under `env -u OUT` and in the stage environment of `OUT=<dir>` on the fixed script, not touched; `tests/test_gate_extra_script.sh` green, cases 11 and 18 among its eighteen, no assertion changed; both gated builds 78/78, none skipped, format check silent, inside a private PID namespace; `JOBS=8 STAGES=sanitize OUT=<dir> tools/gate_extra.sh` ended `GATE-EXTRA-DONE 1 stages 1170 s <dir>` with `01_sanitize.log` in `<dir>`, 78/78 under the sanitizers, INV-6 both 4586026 nodes; the three `_reading.sh` scripts, `S380_stage.sh`, the two test files and `src/` unchanged (`git diff` empty); `DEV_MANUAL.md` changed (the extra-gate section: `OUT` unset and why, case 18, the guard's count and timing), `MANUAL.md` checked, unchanged (the UCI surface is untouched); the coordinator's fast check found nothing real, its one wording point taken (the new comment's "a booked run's reader" now "script", the guard test re-run, `ok`); `plan_prose_check.py` in its five modes and `tests/test_plan_citations.py` green on the closed file; no second tier owed (no `make_move`, generator or search change)

## Why

Found by S368 at its landing, 2026-12-04 (`.tuning/coord/S368/landing_logs/gate_extra_run1_OUT_set_04_sanitize.log`).
A tools defect, not reachable in play, on the UCI surface or in a reported score: filler under DEC-171, scheduled
behind the next strength step.

**What the header documents.** `tools/gate_extra.sh` line 8, `#   JOBS=6 OUT=/tmp/run tools/gate_extra.sh  override
cores and outdir`, and DEV_MANUAL.md's extra-gate section repeats the line.

**The mechanism.** `OUT` given as a command prefix is in the script's environment. Line 124 reads it, `outdir="${OUT:-/tmp/chesso_gate_extra_${stamp}}"`, and nothing unsets it, so every stage inherits it. Two stages run the whole `fast` label:
- `stage_sanitize`, line 263: `ctest --test-dir "$repo/build-sanitize" -L fast`.
- `stage_clang`, line 390: `ctest --test-dir "$repo/$dir" -L fast`, once for each of `build-clang` and `build-clang-tune`.

`tests/test_s152_void_anchor.sh` is in that label. It drives `adocs/data/S152_reading.sh read gauntlet` (its lines 96, 108, 117 and 133). Before reading anything, that script refuses any of fifteen names set in the caller's environment, `OUT` among them, at lines 226 to 229 (the message is line 228): `S152-READ-REFUSED: S152 gauntlet: OUT is set in the environment ('<dir>'); this run is booked without it`. Every case of the test then misses its expected line: 12 failures.

The debug stage runs six named tests (line 233) and the perft stage the `slow` label (line 300); neither includes this test.

`tools/gate_extra.sh` already fixes the same class for `STAGES`: lines 438 to 447 unset it after reading, because the nested `gate_extra.sh` in `tests/test_gate_extra_script.sh` inherited it (S225, guarded by that test's case 11). `OUT` was never given the same treatment.

**Seen.** S368's first `gate_extra` run with `OUT` set went red on `test_s152_void_anchor` alone:
- In the sanitize stage, `64/75 Test #65 ... ***Failed`, "12 failure(s)"; the stage ended `FAILED (exit 8)`.
- In the clang stage's `build-clang` half, the same test red. The run was stopped before `build-clang-tune`'s suite.

The same tree, run without `OUT`, ended `GATE-EXTRA-DONE 6 stages 2541 s`, and the test is green in both gated builds.

**The reproduction**, about a second, nothing built (run 2026-12-04 10:28 on S368's tree: exit 1 with "12 failure(s)",
exit 0 with "0 failure(s)"):

    OUT=$(mktemp -d) bash tests/test_s152_void_anchor.sh; echo "exit $?"      # 1
    env -u OUT bash tests/test_s152_void_anchor.sh; echo "exit $?"            # 0

**Other scripts that read `OUT` from the environment** (grep over `fastchess.sh`, `rating.sh`, `tools/`, `tests/` and
`adocs/data/`):
- **The same refusal loop** is in `adocs/data/S267_reading.sh` (line 346) and `adocs/data/S375_reading.sh` (line 169).
  No `fast` test drives either today; one that did would go red the same way under an inherited `OUT`.
- **Read as an output default:** `fastchess.sh` line 577, `rating.sh` line 127 and `adocs/data/S331_measure.sh`
  line 54, plus many older `adocs/data/S*_sprt.sh`, `_screen.sh` and `_cost.sh` scripts that no test runs. The `fast`
  tests that drive the first three set their own `OUT`, which overrides the inherited one:
  - `tests/test_fastchess_script.sh` line 427
  - `tests/test_rating_script.sh` line 192
  - `tests/test_audit_fastchess_candidate.sh` line 115
  - `tests/test_s331_measure.sh` line 76

  The same holds for `tests/test_gate_extra_script.sh` (lines 256 and 496). None of them was red in the run above.
- So the one test the defect turns red today is `test_s152_void_anchor`. The fix at `gate_extra.sh`'s source covers
  the two `_reading.sh` scripts too.

## Work

Done 2026-12-05 in the worktree `/home/max/ws/chesso-s381` (branch `s381`, at `f77fd16`). Every command and its
output verbatim: `.tuning/coord/S381/S381_checks.txt` in the main tree.

**Two more tests refused the same way.** `test_s380_stage` and `test_s380_stage_run`, both in the `fast` label, drive
`adocs/data/S380_stage.sh`, whose refusal loop (`for name in TC HASH ROUNDS REF CAND OUT MANIFEST ...`) has
`S152_reading.sh`'s form and `OUT` among its names, with the message `S380-STAGE-FAILED <stage>: OUT is set in the environment ('<dir>'); this stage
is booked without it`. The three reproductions in the step's form, 16:16 to 16:19, outside any namespace, none
skipped, `OUT` a fresh `mktemp -d` and then `env -u OUT`:

- `bash tests/test_s152_void_anchor.sh`: exit 1, "12 failure(s)", each failing case refused `S152-READ-REFUSED: S152
  gauntlet: OUT is set in the environment (...)` or (case 2) missing the census that refusal left unwritten; without:
  exit 0, "0 failure(s)". The step's reading of 2026-12-04, unchanged.
- `python3 -I tests/test_s380_stage.py checks`: exit 1, "7 failure(s)", six of them the `S380-STAGE-FAILED ... OUT is
  set` line and the seventh the header-usage check, which reads the verb's usage from the refused run and gets none;
  without: exit 0, "0 failure(s)". 8 s each.
- `python3 -I tests/test_s380_stage.py run`: exit 1 after 70 s, eight `S380-STAGE-FAILED ... OUT is set` failures,
  then a traceback, `FileNotFoundError` on `.tuning/s380/ledger.tsv` from `run_path`, the ledger the refused stage
  never wrote (S398's ground: the test is not touched here); without: exit 0, "0 failure(s)", 51 s.

The fix is at `gate_extra.sh`'s source, so it covers both tests without touching them, `S380_stage.sh` or the three
`_reading.sh` scripts.

**The failing test first: case 18.** `run_sandbox` already exports `OUT="$tmp/out"` into every case, which is how a
command prefix reaches the script, so case 18 needs no driver of its own. The `ctest` stub now also records
`OUT=${OUT-unset}`, into a log of its own, `ctest_out`, so that case 11's check that every line of `ctest_env` is
`STAGES=unset` stays as it is; `run_sandbox` empties both. The case asserts exit 0, a `GATE-EXTRA-DONE 6 stages` marker
whose last field is `$tmp/out`, the six `NN_<stage>.log` there, a non-empty `ctest_out`, and no line in it but
`OUT=unset`. Against the unfixed script, 16:20: exit 1, "1 failure(s)", the one line `FAIL: 18: OUT reached a stage's
environment (OUT=/tmp/chesso-gate-extra-smoke.6bC4a6/out )`. The marker and the six logs were where they should be,
so it failed for the stated reason and no other.

**The fix.** `unset OUT` directly under `outdir="${OUT:-/tmp/chesso_gate_extra_${stamp}}"`, before
`mkdir -p "$outdir"` and so before any stage, with a comment in the form of `unset STAGES`'s in the driver: read once,
then taken out of the environment, the class, case 18 the guard. It sits at the read rather than beside `unset
STAGES`, so the read and its unset are one block; both places precede every stage. The outdir is the value read before
the unset: case 18's marker and log checks hold on the fixed script.

**Mutants.** The `unset OUT` line removed: case 18 red again, alone, "1 failure(s)". `unset OUT` moved above the read,
so `OUT` is never honoured: case 18's marker check and its six log checks red, and case 1's INV-6 check, which looks
for its line under `$tmp/out` ("8 failure(s)"). The second mutant's runs wrote five default outdirs under `/tmp`; they
were removed.

**Proofs.**

- **In the environment the stages see.** A throwaway tree holding the real script and, as its
  `tools/plan_prose_check.py`, a probe that prints the stage's `OUT` and runs the three reproductions; driven as
  `OUT=$d STAGES=prose $t/tools/gate_extra.sh`. The unfixed script (`git show f77fd16:tools/gate_extra.sh`): the stage
  saw `OUT=$d`, the three exited 1 (12, 7, and 8 failures with the traceback), `GATE-EXTRA-FAILED: prose $d`. The
  fixed script: the stage saw `OUT=unset`, the three exited 0 with "0 failure(s)" each, `GATE-EXTRA-DONE 1 stages 59
  s $d`, and the log in `$d`.
- `tests/test_gate_extra_script.sh tools/gate_extra.sh` on the fixed script: `ok`, exit 0, all eighteen cases, 11 and
  18 among them. No assertion of the seventeen earlier cases changed.
- **The TESTS rule's gate**, verbatim, 16:25 to 16:36, `build` and `build-tune` configured as `DEV_MANUAL.md` says,
  `CLANG_FORMAT_MAJOR=22`, detached and inside `unshare --user --map-current-user --pid --fork --mount-proc` so that
  no test saw a foreign engine: 78 of 78 passed in each build, no test skipped or not run, `./clang-format.sh
  --check` silent, exit 0, 669 s. `test_gate_extra_script` 4.50 and 4.66 s, `test_s152_void_anchor` 1.16 s twice,
  `test_s380_stage` 8.02 and 8.10 s, `test_s380_stage_run` 50.79 and 50.76 s, all passed.
- **Accept (4)'s run**, `JOBS=8 STAGES=sanitize OUT=<dir> tools/gate_extra.sh`, `<dir>` the main tree's
  `.tuning/coord/S381/gate_extra_sanitize`, 16:36 to 16:56, detached, in the same kind of namespace:
  `GATE-EXTRA-DONE 1 stages 1170 s <dir>`, and `<dir>` holds its one log, `01_sanitize.log`. In it the `fast` label
  under the sanitizers, 78 of 78 passed, none skipped, no sanitizer report, `test_s152_void_anchor`,
  `test_s380_stage` and `test_s380_stage_run` among them: the three reproductions green inside the documented
  invocation. INV-6 across builds: both 4586026 nodes.
- `git diff f77fd16 --` over `adocs/data/S152_reading.sh`, `S267_reading.sh`, `S375_reading.sh`, `S380_stage.sh`,
  `tests/test_s152_void_anchor.sh`, `tests/test_s380_stage.py` and `src/`: empty.
- `DEV_MANUAL.md`'s last edit (16:37, the guard paragraph's count and timing) came after the two-build gate ended
  (16:36): the tests that read it were re-run in `build/` (11 of 11) and under the sanitizers (accept (4)'s run, whose
  `fast` label started after its last link at 16:39:38), `build-tune` was not; the coordinator's closing gate runs both builds on the final tree.

**Documents.** `DEV_MANUAL.md`'s extra-gate section states the override (`JOBS=6 OUT=/tmp/run tools/gate_extra.sh`),
so it gets a paragraph beside the `STAGES` one: `OUT` is read into the outdir and unset, why (the three tests and the
scripts that refuse a caller's `OUT`), and case 18 as the guard. The guard paragraph's case count goes from seventeen
to eighteen, its timing is re-read, and its sentence on the cases observed red names case 18. The header of
`tools/gate_extra.sh` (`JOBS=6 OUT=/tmp/run tools/gate_extra.sh        override cores and outdir`) stays true.
`MANUAL.md` checked: the UCI surface is untouched, no change.
