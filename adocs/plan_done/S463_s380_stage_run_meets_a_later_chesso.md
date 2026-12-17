id:         S463
goal:       `tests/test_s380_stage.py` tells a stage refused by a `chesso` process started after its own orphan check from a failure of the check it runs
accepts:    (1) the failure first, observed: a process whose argument 0 ends `chesso`, started by the test's plant after `main()`'s orphan check, makes a check of `run_path` fail with a detail that names an unrelated cause, as on 2026-12-17; (2) such a refusal is reported as what it is -- a skip (77) or a named check that says another run's process was alive -- and never as a failure of the check it interrupted; (3) no existing assertion relaxed or removed; (4) `test_s380_stage_run` green in both builds, the `fast` label green
touches:    tests/test_s380_stage.py
excludes:   `adocs/data/S380_stage.sh`'s orphan pattern and `adocs/data/S380_causes.py`; any S380 reading, ledger copy, census or verdict
decisions:  DEC-171
closes:
paused_by:
author:     Opus 5.5 subagent, briefed by the coordinator: written 2026-12-17 on `4f54f046` in `chesso-s463`
done:       2026-12-17 -- on `4f54f046` with this tree (`chesso-s463`), no build: red first at the base, a plant named `chesso` started before the foreign-load launch (F1) failing F1 and both S397 checks, its detail ending on "no 'census' line", and plants at earlier launches crashing the test (`TypeError`, `FileNotFoundError`); with this tree every plant skips (77) each check from the refusal on and names the process, no traceback, and a failure planted before the refusal still exits 1; the `checks` and `paths` parts the same; unplanted, `run_path` alone 0 failures and `checks` 0; no assertion relaxed or removed; every run through a driver that kept E2 and E3 from starting the claim's binary, so `test_s380_stage_run` under ctest is left to the landing gate: the landing commit is made only on a green `tools/gate.sh`, which runs TESTS in both builds and the format check on the tree it holds; no file under `src/`, no bench; the Debug self-play and `tools/mutation_check.py` not owed, no `make_move`, generator or search change and no pruning rule; `DEV_MANUAL.md` and `MANUAL.md` checked, no change; no step filed

## Why

Found while doing S398, 2026-12-17, in the worktree `chesso-s398` on `b6db09e4`, running a planted copy of the test
(run_path alone, its first launch held at the load gate) at 08:23. `main()` checks the stage's orphan pattern once,
before any check runs. During the run another agent started `.tuning/coord/S426/base/build/src/chesso bench`. The
stage's own orphan check matched it (`$2 ~ /chesso$/`), so a later launch refused. Two checks then failed. The first
names the process only in its detail; the second's detail is the console's tail, so its cause is inferred, not shown:

```
FAIL  a census of a foreign load (VOID) records every played hub void, Puffin 5.0 now twice (F1): TAGE-FAILED e1-nine: before e1-nine:Puffin 5.0, processes are alive:  704923 /home/max/ws/chesso/.tuning/coord/S426/base/build/src/chesso bench;
FAIL  a relaunch under changed scripts is played, then voided at counts without --supersede (S397): ...
```

The test runs for about a minute, and the suite runs while other agents build and bench. A red gate from this costs
whoever meets it the diagnosis, as S398's crash did. Filler under DEC-171: a test of a tool, no play and no score.

## Work

2026-12-17 from 11:01, on `4f54f046`, the machine held by others (`NO_COMPILE` present; S365's gate ran meanwhile, in
its own pid namespace). No build. Every run at `nice -n 10`, one at a time, `TMPDIR` in a scratch directory, through a
driver like S398's: it imports the test, points `CLAIM_BIN` at nothing, and in `runpath` replaces `paths_path` by a
no-op, so an unplanted `run_path` exits 0. The plant is a link named `chesso` to `sleep`, started when the test calls
`next_second()` for the Nth time, just before its Nth launch and after `main()`'s orphan check, or 1.5 s later inside
that launch (N+0.5 below); killed by its own pid when the test returns. No other run's process met any of these runs.

**The choice: a skip.** `main()` already exits 77 when the orphan pattern matches at the start, and the docstring and
the ctest comment name that skip. A process that appears later is the same condition met later, so the same verdict.
A named failing check would turn the gate red for a cause the test itself calls a skip. A retry would wait out a
`chesso bench` of unknown length. The skip hides no failure seen before it: such a check is already in `fails`, and
the exit is 1.

**The change.** One place, `skip_foreign()`. A pattern, `REFUSED`, matches the stage's two refusal lines, taken from
`S380_stage.sh`: "processes of an earlier run are alive; end them by PID first:" and "before <stage>:<unit>, processes
are alive:". From the list after it, it keeps the processes whose `args` do not start in the test's own directory: the
test's lingering `fastchess` plants live there. If any is left, it prints `skip  <check>: the stage refused on a
process this test did not start: <pid args>` and names the check in `skipped`. The three check functions call it
first: `run_path`'s, `paths_path`'s and the `checks` part's `check_stage`. In `run_path` and `paths_path` it reads
every console of the run, so each check after the refusal is skipped, a pass too: the refusal leaves those checks on a
state it did not make. `check_stage` reads only its own call's output; those checks share no state. `main()` exits 1 on
any failure, else 77 on any skip.

**Found at the base, the same defect as a crash.** A launch refused at its start has no OUT, and `run_path` read it
without a guard: `TypeError` in `plant()` (plants at launches 2 and 3) and `FileNotFoundError` at the listing of the
second tree's runs (plant at 6). Fixed in scope: `plant()` returns when there is no OUT; `read()` hands the stage `out
or t`, as F1's read already did, so the read fails by name; the listing is guarded. By reading, not observed, an
`IndexError` came next: four checks took a unit's last row as `ledger(...)[-1]` on a unit the refused launch never
recorded. They read `[-1:] == [...]` now: the same test on a non-empty ledger, a named failure on an empty one.

| run | tree | result |
|---|---|---|
| plant at 9 (F1) | base | F1 and both S397 checks FAIL; F1's detail ends "no 'census' line in ..."; exit 1 |
| plant at 9+0.5 | base | the same three FAILs; F1's console "before e1-nine:Blunder 8.5.5, processes are alive" |
| plant at 2, 3 | base | `TypeError` in `plant()` after 2 and 3 launches; at 2 one FAIL first |
| plant at 6 | base | the linger check FAIL, then `FileNotFoundError` at the second tree's `.tuning/s380` |
| `checks`, plant at 3 | base | four FAILs naming the refusal; the live-fastchess check passes, on the plant |
| `paths`, plant at 2 | base | five FAILs naming the refusal; exit 1 |
| none | this | 17 ok, 0 failures, exit 0, 43.9 s |
| plant at 2, 3, 4, 6, 7, 8 | this | 2, 6, 7, 9, 11, 13 ok, the rest skipped by name, 0 failures, exit 77; 33 to 120 s |
| plant at 9, 9+0.5 | this | 14 ok, F1 and both S397 checks skipped, exit 77 |
| failure planted first, plant at 9 | this | the abandon check FAIL, three skips after it, exit 1 |
| `run`, none | this | 23 ok, E2 and E3 skipped (no claim), exit 77, 61.3 s |
| `paths`, plant at 2 | this | 1 ok, six skipped by the refusal, exit 77 |
| `checks`, none / plant at 3 | this | 8 ok, exit 0 / 3 ok, five skipped, exit 77 |

Both refusal forms, read from the base's outputs, are recognised by `skip_foreign()`, and the same lines with the plant
moved under the test's directory are not. A refusal of a launch the test does not wait on still costs `LAUNCH_WAIT`,
90 s, before its check is skipped (plants at 2 to 7). Two such waits leave the run inside ctest's 300 s, as S398 sized
it.
