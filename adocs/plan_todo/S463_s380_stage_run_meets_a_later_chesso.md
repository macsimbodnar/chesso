id:         S463
goal:       `tests/test_s380_stage.py` tells a stage refused by a `chesso` process started after its own orphan check from a failure of the check it runs
accepts:    (1) the failure first, observed: a process whose argument 0 ends `chesso`, started by the test's plant after `main()`'s orphan check, makes a check of `run_path` fail with a detail that names an unrelated cause, as on 2026-12-17; (2) such a refusal is reported as what it is -- a skip (77) or a named check that says another run's process was alive -- and never as a failure of the check it interrupted; (3) no existing assertion relaxed or removed; (4) `test_s380_stage_run` green in both builds, the `fast` label green
touches:    tests/test_s380_stage.py
excludes:   `adocs/data/S380_stage.sh`'s orphan pattern and `adocs/data/S380_causes.py`; any S380 reading, ledger copy, census or verdict
decisions:  DEC-171
closes:
paused_by:
author:
done:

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
