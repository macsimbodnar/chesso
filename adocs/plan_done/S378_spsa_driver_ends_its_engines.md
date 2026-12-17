id:         S378
goal:       `tools/spsa_driver.py` ends the engines of an iteration's match on every exit path, as S371 makes the match scripts do, so a fastchess that dies on a signal leaves no engine running into the next iteration or the next run
accepts:    (1) a test with stub engines shows the defect first: a fastchess stand-in killed by a signal in the middle of an iteration leaves its engine processes alive on today's driver (seen red, the surviving process ids quoted), and none alive after the change; (2) the same holds when the driver itself is ended by a signal and when an iteration ends in error; (3) the mechanism is S371's (`tools/reap_group.py`, or what S371 landed in its place), not a second one, and the fastchess argument list the driver builds is byte-identical to its parent's, shown by a diff (no A/A owed, DEC-143); (4) a short lane on stubs runs to its marker with the same trajectory file as before the change; (5) the fast suite is green in both builds; `DEV_MANUAL.md` says what the driver ends
touches:    tools/spsa_driver.py, its test, DEV_MANUAL.md
excludes:   the driver's schedule, perturbations, objective or any tuned value; S364's refusals (a used directory, the marker), which share the file and land first; `rating.sh` and `fastchess.sh`, which are S371's
decisions:  DEC-143, DEC-171, DEC-383, DEC-386
closes:     <!-- none: found on 2026-12-02 while S371 was written, by reading, not by an audit -->
blocks:
paused_by:
author:     Opus 5.5 subagent, briefed by the coordinator: written 2026-12-17 on `a2287f68` in `chesso-s378`
done:       2026-12-17 -- on `a2287f68` with this tree (`chesso-s378`): accepts (1) to (4) hold, (5)'s `DEV_MANUAL.md` part too. Red first on the base's driver: the five new cases of `tests/test_spsa_driver.py`, seven `FAIL` lines, each an engine started by the iteration's fastchess found alive by its PID after the driver's marker; each case red too by its precondition, with an engine that does not run under its name; then green, all 60 cases, and `tests/test_audit_spsa_run_directory.py` and `tests/test_spsa_probe.py` as they stand, run directly; five mutants killed by named cases, the bystander's among them; the `fastchess` argument list byte-identical over a 40-iteration stub lane on S261's config, and its `trajectory.tsv` too; no A/A owed by DEC-143's words, the ruling the coordinator's; the full suites are left to the landing gate: the landing commit is made only on a green `tools/gate.sh`, which runs TESTS in both builds and the format check on the tree it holds; no file under `src/` changes, no bench; the Debug self-play and `tools/mutation_check.py` not owed, no `make_move`, generator or search change and no pruning rule; `DEV_MANUAL.md` changed, `MANUAL.md` checked, no change; `tests/CMakeLists.txt` unchanged, its 120 s ceiling over a 27 s file; no step filed

## Why

On 2026-12-02 a probe's fastchess died on a signal and left ten engines at full speed (DEC-383 (4)). S371 closes
that path in `rating.sh`, `fastchess.sh` and the probe stage. Its implementer read `tools/spsa_driver.py` and
reported that the driver starts fastchess the same way and has the same path open. It is stated here as read, not
as observed: accept (1) observes it first.

**Reach (DEC-171).** No game of a recorded run is affected. Engines left running load the machine under whatever
is measured next, which the load census would void for a rated run and nothing would catch in a lane. A filler,
after S371 and S364, and before S127's lane starts.

## Work

2026-12-17, 13:21 to about 13:45, on `a2287f68` in `chesso-s378`. Text and stub runs only; no build, no ctest, no
engine. Each test file run by hand at `nice -n 10`, one at a time, after a check that no `test_s380_stage.py` ran.

**The exit paths read.** `MatchObjective.play` ran fastchess by `subprocess.run(capture_output=True, timeout=...)`.
On a timeout, a `Terminated` from TERM or HUP and a `KeyboardInterrupt`, `subprocess.run` sends fastchess SIGKILL and
reaps it; on a fastchess dead of a signal it raises `fastchess exited <status>`. None of the four reached the engines,
which keep fastchess's process group. A terminal's Ctrl-C reached them only because they shared the driver's group.
fastchess at `74deac2` gives an engine its own stderr pipe whenever it logs (`process_posix.hpp`,
`Logger::should_log_`), and the driver always passes `-log`, so no engine holds the driver's pipes: `communicate`
returns when fastchess dies, not when its engines do.

**The mechanism.** S371's, in Python. fastchess starts under `start_new_session=True`, so it leads a session and a
group of its own, which its engines inherit. `group = proc.pid` is read as `Popen` returns, before fastchess can die.
`end_match(proc, group)` runs in a `finally` around `communicate`, so on every way out: if fastchess still runs, SIGINT
to the group and up to `END_WAIT`, two seconds, for it to exit; then TERM, 0.1 s polls for two seconds, KILL, two
seconds more, as `end_group`; each poll reaps fastchess, whose zombie would hold the group. `signal_group` reads ESRCH,
and EPERM, as nothing left. Size: 56 lines added to `tools/spsa_driver.py` and 8 changed, 226 lines of test.

**Points the step left open.**
- *The group's id:* fastchess's PID, read at `Popen`'s return. Never a name: no `pgrep`, `pkill` or `ps` in the driver.
- *Nothing outside the group:* only fastchess's descendants are in it. Each run has a bystander, a copy of `sleep`
  named `s378-engine` like the engines, started by the test in the driver's own process group and deaf to the Ctrl-C
  that group is sent. It outlives every run; mutant M2, a name match, kills it.
- *A stop of the driver:* a terminal's Ctrl-C now reaches the driver alone, and `end_match` passes SIGINT to the group
  first, since fastchess ends its engines and saves only on SIGINT (`setCtrlCHandler` and `stopProcesses` in its
  `globals.cpp` at `74deac2`). TERM and HUP to the driver, and a timeout, take the same order. The stop signals and
  SIGINT are blocked by `pthread_sigmask` while the group is ended and delivered after, so a second Ctrl-C or TERM
  cannot cut the ending short and still ends the run. A stop takes up to six seconds before the marker.
- *Exit status and marker:* unchanged. 143, 129, 130 and 1 with `SPSA-FAILED` last, held by the existing cases and by
  each new one through `assert_failed_with`.
- *The Mac:* `start_new_session` is `setsid(2)`, `os.killpg` and `signal.pthread_sigmask` are POSIX; no `/proc`, no
  `prctl`. Not run on macOS here. macOS answers `kill` on a group of zombies alone with EPERM, not ESRCH (XNU's
  `killpg1`, read, not observed), which `signal_group` reads as gone, as `rating.sh`'s `kill -0` does.

**Turned down.** `process_group=0`: Python 3.11 and later only. `preexec_fn=os.setpgrp`: the same group by a hook the
`subprocess` documentation warns against; `setsid` also takes fastchess off the terminal, so S371's `stty tostop`
stop cannot happen. Sending SIGINT to fastchess alone: the terminal sent it to the whole group before, and S371's
`run_reaped` passes it to the group.

**What it costs.** A KILL to the driver, or to its group, no longer reaches fastchess or its engines; before, a KILL
to the group took them with it. `DEV_MANUAL.md` says to stop a run with TERM or Ctrl-C. The success path pays one
`killpg` that finds the group empty.

**Red, on `a2287f68`'s driver.** `python3 -B tests/test_spsa_driver.py TestTheIterationEndsItsEngines`: `FAILED
(failures=7)`, each "engine(s) [...] started by the iteration's fastchess still run after the driver's marker":
fastchess dead of SIGPIPE `[1832861, 1832866]`, of SIGTERM `[1835669, 1835674]`; the driver stopped by TERM
`[1843948, 1843953]`, by HUP `[1847227, 1847234]`, by Ctrl-C `[1840355]` (the engine deaf to INT); a second Ctrl-C
`[1819956]`; the timeout `[1820011, 1820012]`. The test kills what it finds. **The precondition:** with the engine a
shell wrapper that `exec`s `sleep`, every case is red on this tree, `0` of its engines and bystander seen running as
`s378-engine`.

**Green.** `tests/test_spsa_driver.py`: 60 cases ok, 26.9 s. `tests/test_audit_spsa_run_directory.py`: 5 ok.
`tests/test_spsa_probe.py`: 32 ok. No `s378-engine` left after any run.

**Mutants**, each a hand edit of a copy, each killed:

| | edit | killed by |
|---|---|---|
| M1 | `end_match` returns at once | every case: engines left, or the driver hung on fastchess |
| M2 | `signal_group` by a name match on `s378-engine`, then fastchess's PID | every case: the bystander |
| M3 | no SIGINT before TERM | TERM, HUP, Ctrl-C, timeout, second Ctrl-C: fastchess's first signal is SIGTERM |
| M4 | no `pthread_sigmask` | the second Ctrl-C: the engine deaf to INT and TERM left |
| M5 | no KILL after TERM | every case: the engine deaf to TERM left |

**The argument list and the trajectory (accepts (3), (4)).** `tools/spsa_s261.json` cut to 40 iterations of 24 pairs,
the engine a stub script and the book an empty file, through `tests/test_spsa_driver.py`'s deterministic fake
`fastchess` with one line added that records its argv. The base driver and this one, in turn, into the same `--out`:
both end on `SPSA-DONE`; the 40 argument lists of 97 arguments identical (sha256 `18d59ce3...`), `trajectory.tsv`
identical (sha256 `d02d531c...`), stdout identical. The argv, the environment, the working directory and stdin are
what they were; only the session moves. **DEC-143** asks an A/A after a change to "fastchess version, book,
adjudication, machine"; none moves. S371's ruling was that the batch's one A/A follows its last step.
