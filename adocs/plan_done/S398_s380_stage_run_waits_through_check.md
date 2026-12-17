id:         S398
goal:       `tests/test_s380_stage.py`'s `run_path` fails a named check when the launch it waits for never reaches S380's ledger, instead of falling through the wait and crashing on an unguarded read
accepts:    (1) the failure first, observed and not assumed: a plant that keeps the killed launch's `launch` row out of S380's ledger, or delays it past the wait, makes `run_path` crash on this step's starting tree -- `FileNotFoundError` on `.tuning/s380/ledger.tsv` with no ledger at all, `IndexError` on a ledger with no `launch` row -- and the record holds both outputs; (2) the wait before the SIGKILL in `run_path` -- `for _ in range(300)` over `ledger('e1-nine:Leorik 2.1')` with `_t.sleep(0.1)`, which today ends without a word when the row never comes -- fails through `check()` with a named message when its deadline passes, and the deadline tolerates a loaded machine: the record states the time the row takes idle and with the machine busy, and the deadline chosen from them; (3) the read of the pending launch that follows (`pend = [...]`) is reached only after that check holds, so neither exception can escape it; (4) the plant red through the named check and green without it; no existing assertion relaxed or removed; any other wait in the file with the same shape is named, and fixed here only if it can fail the same way; (5) `test_s380_stage_run` green in both builds, the `fast` label green
touches:    tests/test_s380_stage.py (`run_path`; `paths_path` only if accept (4) finds its poll can fail the same way)
excludes:   `adocs/data/S380_stage.sh` and `adocs/data/S380_causes.py`; any S380 reading, ledger copy, census or verdict; the test's other checks, which hold
decisions:  DEC-171
closes:
paused_by:
author:     Opus 5.5 subagent, briefed by the coordinator: written 2026-12-17 on `b6db09e4` in `chesso-s398`
done:       2026-12-17 -- on `b6db09e4` with this tree (`chesso-s398`), no build: P1 and P2 red first at the base, `FileNotFoundError` and `IndexError` from the `pend` read, as S351 saw; with this tree both fail the named wait check and the abandon check, no traceback; P3 passed the TERM check at the base on a launch that never ran and fails by name now; the green `run` part 0 failures, the rows in 1.7 to 3.1 s at loads 1.1 to 5.6, the deadline 90 s from them; P4 named `paths_path`'s poll, which fails by name, so unchanged; no assertion relaxed or removed; every run through a driver that kept E2 and E3 from starting the claim's binary, so `test_s380_stage_run` under ctest is left to the landing gate: the landing commit is made only on a green `tools/gate.sh`, which runs TESTS in both builds and the format check on the tree it holds; no file under `src/`, no bench; the Debug self-play and `tools/mutation_check.py` not owed, no `make_move`, generator or search change and no pruning rule; `DEV_MANUAL.md` and `MANUAL.md` checked, no change; S463 filed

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

## Work

2026-12-17 from 08:12, on `b6db09e4`, the machine held by others (`NO_COMPILE` present; another agent's gate
scripts and a `chesso bench` ran meanwhile). No build: the test is Python over stub engines, a stub fastchess and
git. Run at `nice -n 10`, one run at a time, with `TMPDIR` in a scratch directory, through a driver that imports the
test and points `CLAIM_BIN` at nothing. So `paths_path` skips E2 and E3, the only launches that start a real engine
(the claim's `uci` answer), and the `run` part exits 77 where nothing failed. Each plant is a copy of the test with
one edit, run against this tree. Loads are the one-minute figure read at each run's start, on 12 threads.

**The change**, in `run_path` only. `LAUNCH_WAIT`, 90 s, replaces the two waits' `range(300)`. A helper,
`reached()`, polls until the ledger holds what the launch must record or the deadline passes, then checks it by name
and prints the seconds it took. The first launch's `pend` read and the abandon that uses it run only when that check
holds; otherwise the abandon check fails, "not reached". The TERM check now also needs its wait to have held.

**The plants.** P1: the first launch held at the stage's load gate (`S380_LOAD_MAX` 0) past the wait. P2: P1 and an
empty ledger planted before it. P3: the TERM launch held the same way. P4: `paths_path`'s guard launch held the same
way.

| run | tree | load | result |
|---|---|---|---|
| `run` | base | 1.04 | 0 failures, 65.2 s |
| P1 | base | 0.99 | `FileNotFoundError` at the `pend` read, the line S351 met, 31.5 s |
| P2 | base | 0.94 | `IndexError` at the same read, 31.2 s |
| P3 | base | 4.72 | TERM check `ok` (0.0 s) on a launch that never ran; R5 and F1 fail two checks later |
| P1 | this, deadline 120 s | 2.09 | named wait FAIL at 120.0 s, the console tail `load max 0`; abandon FAIL "not reached"; nothing else |
| P2 | this | 1.06 | named wait FAIL at 90.0 s; abandon "not reached"; two more FAILs from a foreign `chesso bench` (S463) |
| P3 | this | 5.63 | named wait FAIL at 90.1 s; the TERM check FAIL; R5 and F1 fail after it, as at the base |
| P4 | this | 1.46 (end) | the guard check FAIL by name, ledger empty, no traceback; 614.6 s, the stage's own ten-minute gate |
| `run` | this, 120 s | 3.53 | 0 failures, rows in 1.8 and 1.7 s, 61.7 s |
| `run` | this | 4.33 | 0 failures, rows in 1.8 and 1.7 s, 63.4 s |

**The deadline.** The row took 1.7 to 1.8 s at loads 1.1 to 4.3 and 3.1 s at 5.6; no idle reading, the machine never
fell below 0.9. S351's wait ran out at 30 s with the load at 2.3 to 2.8 and another agent compiling, so the tail is
long and these readings do not bound it. 90 s is three times the wait that ran out. The `run` part takes about 65 s,
so two waits that both run out end near 245 s, inside the ctest `TIMEOUT` of 300 s that lets the named failure print.

**The other polls (accept (4)).** The TERM wait in `run_path` has the same shape. It does not crash, its reads are
guarded, but P3 shows it passes the TERM check on a launch that never ran. Fixed with the same helper. The poll in
`paths_path` before the stub engine is taken away has the same shape too. P4 shows that check fails by name when
the row never comes, with no crash and no false pass. Not changed. Its `p.wait()` has no bound, which P4 met only
because the plant holds the stage at its own gate.

**Found, outside the step.** `main()` checks for live engines once, at the start. A `chesso` process started during
the run makes the stage refuse, and a check fails on a cause it does not name. Filed as S463.
