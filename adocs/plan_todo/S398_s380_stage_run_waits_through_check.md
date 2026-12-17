id:         S398
goal:       `tests/test_s380_stage.py`'s `run_path` fails a named check when the launch it waits for never reaches S380's ledger, instead of falling through the wait and crashing on an unguarded read
accepts:    (1) the failure first, observed and not assumed: a plant that keeps the killed launch's `launch` row out of S380's ledger, or delays it past the wait, makes `run_path` crash on this step's starting tree -- `FileNotFoundError` on `.tuning/s380/ledger.tsv` with no ledger at all, `IndexError` on a ledger with no `launch` row -- and the record holds both outputs; (2) the wait before the SIGKILL in `run_path` -- `for _ in range(300)` over `ledger('e1-nine:Leorik 2.1')` with `_t.sleep(0.1)`, which today ends without a word when the row never comes -- fails through `check()` with a named message when its deadline passes, and the deadline tolerates a loaded machine: the record states the time the row takes idle and with the machine busy, and the deadline chosen from them; (3) the read of the pending launch that follows (`pend = [...]`) is reached only after that check holds, so neither exception can escape it; (4) the plant red through the named check and green without it; no existing assertion relaxed or removed; any other wait in the file with the same shape is named, and fixed here only if it can fail the same way; (5) `test_s380_stage_run` green in both builds, the `fast` label green
touches:    tests/test_s380_stage.py (`run_path`; `paths_path` only if accept (4) finds its poll can fail the same way)
excludes:   `adocs/data/S380_stage.sh` and `adocs/data/S380_causes.py`; any S380 reading, ledger copy, census or verdict; the test's other checks, which hold
decisions:  DEC-171
closes:
paused_by:
author:
done:

## Why

Observed once by S351's implementer on 2026-12-05, in the worktree `/home/max/ws/chesso-s351` at `f77fd16` with
S351's uncommitted diff (`src/chesso.cpp`, `MANUAL.md` and three test files, none of which this test reads), during a
full `ctest --test-dir build -L fast` run while another agent compiled and ran tests in a second worktree (load
average 2.3 to 2.8 on 12 threads). The run's output, from S351's checks file:

```
71/79 Test #72: test_s380_stage_run ......................***Failed   52.01 sec
ok    run e1-nine from the root hands fastchess an executable cmd= for every engine (4 + 4 + 3 + 3 + 2), and ends OK (2026-12-04, defect 2)
...
ok    an engine with no executable at its unit fails the stage before the launch is recorded (no void spent)
Traceback (most recent call last):
  File "/home/max/ws/chesso-s351/tests/test_s380_stage.py", line 670, in <module>
    sys.exit(main(sys.argv))
             ^^^^^^^^^^^^^^
  File "/home/max/ws/chesso-s351/tests/test_s380_stage.py", line 572, in main
    run_path(book, fails)
  File "/home/max/ws/chesso-s351/tests/test_s380_stage.py", line 254, in run_path
    pend = [l for l in open(os.path.join(root, '.tuning', 's380', 'ledger.tsv')).read().splitlines()
                       ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
FileNotFoundError: [Errno 2] No such file or directory: '/tmp/tmp6ztld4nu/root/.tuning/s380/ledger.tsv'
```

Run alone straight after, it passed in 51.63 s, and it passed in both of S351's later full runs. The traceback's
line numbers are `f77fd16`'s. So the launch did not reach the ledger within the wait's 30 s under that load; the wait
ended without saying so; the stage was killed; and the unguarded read crashed the test, where a named check should
have failed. Filler under DEC-171: a test of a
tool, reaching no play and no reported score; but a red gate whose cause is a crash and not a check costs whoever
meets it the diagnosis, and it will be met again on a busy machine.

**The test at `a68d02b9`, read 2026-12-16.** The wait and the read are unchanged since `f77fd16`: in `run_path`,
the first launch (`S380_STUB_SLEEP` 30, `wait=False`) is followed by `for _ in range(300)` over
`ledger('e1-nine:Leorik 2.1')` with `_t.sleep(0.1)`, then `_t.sleep(1.0)`, the SIGKILL to the process group, and
`pend = [...]`, an unguarded `open()` of `.tuning/s380/ledger.tsv` indexed `[-1]`. What moved in the file: S418 put
a block at the top that clears the variables `git rev-parse --local-env-vars` names, and S397 rewrote the short-PGN
check (R5) and added two checks at the end of `run_path` (a relaunch under a changed script, with and without
`--supersede`), each a waited `launch`, no new poll. S420's pending edit adds one environment line at the top
(`GIT_CONFIG_GLOBAL`, `GIT_CONFIG_NOSYSTEM`) and touches nothing here. Two other polls in the file have the same
shape and are what accept (4) asks to name: in `run_path`, the one before the group SIGTERM, which waits for a
second `launch` row and the stub's pid file (the reads after it, `ledger()` and the pid file's `open()` inside a
`try`, are guarded); and in `paths_path`, the one before the stub engine is taken away (its reads are guarded by
`os.path.exists`). Whether either can fail the same way is this step's reading, not this note's.
