id:         S381
goal:       `tools/gate_extra.sh` takes `OUT` out of the environment once it has read it, so its documented `OUT=<dir>` invocation no longer reaches the `fast` label its stages run, where `adocs/data/S152_reading.sh` refuses it and `test_s152_void_anchor` goes red
accepts:    (1) a failing test first, the failure observed: a case in `tests/test_gate_extra_script.sh` drives the nested `tools/gate_extra.sh` over its fake tree with `OUT` set and fails because a stage sees `OUT` in its environment, run and seen red on the unfixed script; (2) the fix: `tools/gate_extra.sh` unsets `OUT` after `outdir` is read from it, as it unsets `STAGES` (S225); the outdir is still the one `OUT` names; (3) the reproduction below exits 0 under `OUT=<dir> tools/gate_extra.sh`'s environment, the new case and case 11 are green, no test relaxed or deleted, `test_s152_void_anchor` and `S152_reading.sh`'s refusal unchanged; (4) both gated builds and the `fast` label green, the format check clean; `STAGES=sanitize OUT=<dir> tools/gate_extra.sh` ends `GATE-EXTRA-DONE` with its logs in `<dir>`
touches:    tools/gate_extra.sh, tests/test_gate_extra_script.sh, DEV_MANUAL.md (the extra gate's section, if it states the `OUT` override)
excludes:   any change to `adocs/data/S152_reading.sh`, `adocs/data/S267_reading.sh` or `adocs/data/S375_reading.sh` and their refusal of a caller's `OUT` (that refusal is right: a booked run takes no output path from its caller); any change to `src/`
closes:
paused_by:
author:
done:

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
