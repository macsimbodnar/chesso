id:         S371
goal:       `rating.sh`, `fastchess.sh` and `adocs/data/S152_reading.sh`'s probe stage end the engines their fastchess started on every exit path, so a fastchess killed by a signal leaves no engine running into the next run
accepts:    (1) for each of the three, a test with a fake fastchess that starts a fake engine (a long `sleep` under an engine's name) and then dies on a signal (SIGPIPE, as on 2026-12-02, and SIGTERM): seen red first -- the fake engine survives, re-parented, and is found by its PID after the script has printed its marker -- and green after, no process the run started left; (2) the ordinary exit paths unchanged: every existing case of `tests/test_rating_script.sh` and `tests/test_fastchess_script.sh` green as it stands, the markers and exit statuses the same, and the `fastchess` command line each script issues byte-identical before and after, shown by a diff in the tests' sandboxes, on which the step states what DEC-143's words give (S349's precedent) and stops for the coordinator's ruling on the A/A; (3) the cleanup never ends the run's watcher, which is not the run's descendant, and never cuts the console filter before it has written the run's last line; (4) `DEV_MANUAL.md` says what each script does with its engines when fastchess dies; both gated builds green
touches:    rating.sh, fastchess.sh, adocs/data/S152_reading.sh, tests/test_rating_script.sh, tests/test_fastchess_script.sh, tests/CMakeLists.txt (only if a new test file is needed), DEV_MANUAL.md
excludes:   fastchess itself, a binary run as a tool; how games are played -- pairings, control, Hash, adjudication, book, concurrency; S152's pre-launch check, which stays in S152's runs; any start before S152's last run has ended
decisions:  DEC-143, DEC-171, DEC-369, DEC-383
closes:     <!-- none: found at S152's third probe, 2026-12-02, not by an audit -->
blocks:
paused_by:
author:     Opus 5.5 subagent, briefed by the coordinator: written 2026-12-17 on `1fb4e1ba` in `chesso-s371`
done:       2026-12-17 -- on `1fb4e1ba` with this tree (`chesso-s371`): accepts (1)-(4) hold. Red first on the base's three scripts, six `FAIL` lines -- `tests/test_rating_script.sh` cases 22 and 23 and `tests/test_fastchess_script.sh` case 41, SIGPIPE and SIGTERM each, every fake engine found by its PID after the marker -- and nothing else failing, again after the review's fix; each case red too, by its precondition, with a `sleep` that does not take the engine's name; then green: `test_rating_script.sh` ok, the four parts of `test_fastchess_script.sh` green, `test_s152_void_anchor.sh` ok, all run directly; four mutants of the cleanup killed by named cases, the bystander's among them; the `fastchess` command line byte-identical before and after in all three scripts and every mode; the coordinator ruled on 2026-12-17 that S371 owes no A/A alone and the batch's one A/A follows its last step; `tests/CMakeLists.txt` takes one comment's case range, 32 to 41, no new test file; the full suites are left to the landing gate: the landing commit is made only on a green `tools/gate.sh`, which runs TESTS in both builds and the format check on the tree it holds; no file under `src/` changes, no bench; the Debug self-play and `tools/mutation_check.py` not owed, no `make_move`, generator or search change and no pruning rule; `DEV_MANUAL.md` changed, `MANUAL.md` checked, no change; no step filed

## Why

S152's third probe (Supernova 2.4) ended with fastchess killed by a signal, exit 141, after its candidate had
disconnected 25 times. Ten engine processes of that probe ran on, re-parented, at full CPU -- seven `Leorik-2.4.bin`,
two `supernova-2.4.bin`, one `weiss-1.1.bin` -- and the one-minute load read 83.5 at 12:18:40, four minutes after
the probe's marker. The coordinator found them by `ps` before the next launch and ended them by PID. S152's step file,
"Ruled on the install", item 10, has the record.

fastchess ends its own engines -- SIGINT, then SIGKILL, to each -- when it finishes, when it stops on an
exception, and after it catches SIGINT. That is its source at the installed commit, `daa3ea2`: `stopProcesses` in its
`globals.cpp`, called from `main.cpp`. It catches no other signal, so SIGPIPE, SIGTERM and SIGKILL end it with its
engines still running. None of the three scripts ends them. `rating.sh`'s exit trap removes the candidate's snapshot
and its tree index and prints `RATING-RUN-FAILED`; the probe stage prints `S152-PROBE-RUN-DONE INVALID`; neither
touches fastchess's children.

**Reach (DEC-171).** Not in play, and it cannot make a run read valid: the run whose fastchess died is void already,
by its non-zero status (`rating.sh`, under `set -e`, and `fastchess.sh` alike) or by the probe stage's census. What it
contaminates is the NEXT run on the machine, as load. S152 covers that by its pre-launch check (`ps` for any engine,
chesso snapshot or fastchess before every launch and after any `INVALID` or `FAILED` marker), by the stage's wait
for a one-minute load of 3.00 or less, and by its load census, which counts a re-parented engine as foreign. So it is
a filler step behind the next strength step, and not before S152's last run: no commit lands from the claim's launch
to the second control's end (DEC-369 (7)), and S152's stages pin the harness to `HEAD`.

## How, for the implementer

The engines are fastchess's children. Once it is dead they are no longer anyone's in the run's tree, but they keep
its process group and session. A launch under `setsid` makes the run a session of its own, so the group is one
handle. Ending the group from the script's own exit trap would end the script with it, so the order matters, and the
watcher is outside the group and must stay so. The implementer chooses the mechanism and states its cost, after
reading the three scripts' exit paths. `fastchess.sh` runs fastchess the same way `rating.sh` does; check before
assuming it.

## Work

2026-12-17, 11:52 to about 12:30, on `1fb4e1ba` in `chesso-s371`. Text and stub runs only; no build, no ctest, no
engine. Each script test run by hand at `nice -n 10`, one at a time, after a check that no `test_s380_stage.py` ran.

**The exit paths read.** `rating.sh` runs fastchess in the foreground at the head of a pipeline (`tee`, the filter,
`tee`); a fastchess dead of a signal makes the pipeline's status 141 or 143, `set -e` ends the script and the exit
trap prints `RATING-RUN-FAILED`. `fastchess.sh` runs it in the foreground alone, with the same result and
`SPRT-RUN-FAILED`. The probe stage runs it as a background job and waits; it carries on to the census and prints
`S152-PROBE-RUN-DONE INVALID`. None of the three touched the engines, which keep fastchess's process group and session
after it dies. fastchess spawns them by `posix_spawn` with no attributes (`process_posix.hpp` at `74deac2`), so they
stay in its group, and it reads nothing from its stdin.

**The mechanism.** fastchess runs as a job of its own process group, made by `set -m`, which bash 3.2 has: S403 (2b)
saw `set -m` in a subshell give a child its own group on the MacBook's 3.2.57 (`tools/gate.sh`'s `probe_of`).
`end_group <id>` sends the group TERM, polls `kill -0 -- -<id>` every 0.1 s for at most 20 polls, then sends KILL; it
refuses an empty id, 0 and 1. In `rating.sh` and `fastchess.sh`, `run_reaped` is a subshell that starts fastchess
under `set -m`, turns it off at once (so no later foreground command takes the terminal), passes INT, TERM and HUP on
to the group, waits, calls `end_group`, and exits with fastchess's status. The call stays one line: `run_reaped
fastchess \` in `rating.sh`; in `fastchess.sh` a function `fastchess` runs `run_reaped command fastchess "$@"`, so the
line `fastchess \` that case 2 of `tests/test_fastchess_script.sh` injects before is kept (`command` execs the binary
in the job's own process, seen: the job's PID was the program's). The probe stage, already a background job, gets
`set -m` and `set +m` around its launch, `< /dev/null` (a background job's stdin before `set -m`), `end_group` after
`wait`, and `end_group` in its exit trap, before the marker, for a stage stopped first. Size, added: 50 lines of code and
comment in `rating.sh`, 55 in `fastchess.sh`, 30 in the stage.

**Points the step left open.**
- *What names the engines:* the process group, whose id is `$!` of the `set -m` job, fastchess's own PID. Read before
  fastchess can die, so its death does not matter. Never a name: no `pgrep`, `pkill` or `ps` match.
- *Nothing outside the run:* only fastchess's descendants are in the group. The script, `rating.sh`'s filter and tees,
  the sampler and any watcher stay in the script's group. Shown by a bystander, a copy of `sleep` named
  `s371-engine` like the fake engines, started by the test in the run's own process group, and a watcher polling the
  log for the marker: both outlive every run, and mutant M2, a name match, kills the bystander.
- *A recycled PID:* the kernel gives no new process a PID that is the id of a group with a member (Linux holds the
  number while any task uses it as a group id; BSD's fork skips an id in use by a group). So while an engine is left the
  id names fastchess's group and nothing else. Once the group is empty `kill -0` fails and nothing is sent; a new
  group of that id would need the whole PID space to cycle in the microseconds between the two calls.
- *Order:* TERM, at most two seconds of 0.1 s polls, KILL. An empty group costs one failed `kill -0`; a zombie
  awaiting its reaper can hold the poll its two seconds.
- *The filter and the log (accept (3)):* the group is ended only after fastchess has exited, and the filter is not in
  it, so the filter reads to the end of its input and writes its summary. Case 22 holds that the report has the
  console's last line and ends on `  total: 0 blocks, 0 lines`, and every case that `console.txt` (or `out.txt`) and
  `fastchess.log` keep the last line the fake fastchess wrote.
- *The Mac:* bash 3.2 forms only -- `set -m` in a subshell, `kill -- -<id>`, `local`, `(( ))`, `sleep 0.1` -- no
  `setsid`, no `timeout`, no bash 4 syntax. Not run on 3.2 here: case 22 and case 41 are what the MacBook runs next.
  The probe stage runs on the workstation only (its pins).

**Turned down.** `setsid`: the Mac has none. A Python or Perl launcher calling `setpgid`: a second program on the path
for what bash does itself, and no gain on the KILL limit below. Finding the engines afterwards by the script's own
group or session: that group can hold the caller's processes (a `tee` the run is piped into), so it would need a
`ps` walk and exclusions. An exit-trap-only form for `rating.sh` and `fastchess.sh`: it ends fastchess with TERM on a
Ctrl-C, where fastchess's own SIGINT stop runs today.

**What it costs.** fastchess's group is no longer the terminal's or the script's. A Ctrl-C reaches `run_reaped`,
which passes INT on, so fastchess still stops its engines itself; TERM and HUP to the script's group are passed on.
Seen on bash 5.2 with a stub fastchess that traps the three (`signals_to_group.txt` in the hand-back): INT, TERM and
HUP to the run's group each reached it and the engine was gone. Three stops no longer reach fastchess: a signal the
script started with ignored (INT under `... &` from a script, seen: nothing happened; HUP under `nohup`), a KILL to
the script's group, which took fastchess with it before S371, and any signal to the script's PID alone, which, as
before S371, ends the script and leaves fastchess running (bash runs the exit trap on TERM at once). `DEV_MANUAL.md`
says so.

**Red, on `1fb4e1ba`'s scripts.** `tests/test_rating_script.sh`: exit 1, `4 failure(s)`, exactly `22 (SIGPIPE)`,
`22 (SIGTERM)`, `23 (SIGPIPE)`, `23 (SIGTERM)`, each "engine(s) <pid> started by the run's fastchess still run after
its marker" (two PIDs under SIGTERM, the deaf engine with the plain one). `tests/test_fastchess_script.sh ... bounds`:
exit 1, `41 (SIGPIPE)` and `41 (SIGTERM)` the same way. Every other case green. The test kills what it finds.

**Green.** `tests/test_rating_script.sh rating.sh build_release.sh`: `ok`, 14 s. `tests/test_fastchess_script.sh`,
each part: `refs`, `builds`, `sides`, `bounds` green, `bounds` 4 s. `tests/test_s152_void_anchor.sh`: ok.
`tests/test_audit_fastchess_candidate.sh`, not registered in ctest, fails cases 1, 2 and 4 identically on the base
script and on this one. No `s371-engine` process left after any run.

**Mutants**, each a hand edit of a copy, each killed:

| | edit | killed by |
|---|---|---|
| M1 | `rating.sh`: `end_group` returns before signalling | 22 (SIGPIPE), 22 (SIGTERM) |
| M2 | `fastchess.sh`: TERM and KILL by `pkill -x s371-engine`, a name match | 41 (SIGPIPE), 41 (SIGTERM): the bystander |
| M3 | the probe stage: no KILL after the wait | 23 (SIGTERM): the engine that ignores TERM |
| M4 | `rating.sh`: no `set -m`, fastchess in the script's group | 22 (SIGPIPE), 22 (SIGTERM) |

**The command line (accept (2)).** Diffed in the tests' sandboxes, each base script against this one, the same
sandbox for both sides. `rating.sh`, case 21 with `1fb4e1ba`'s script as the reference: bracket and rated each
identical, 43 arguments. `fastchess.sh`, case 40's sandbox, both scripts run there in turn for each mode: none,
`--fast`, `--nonreg` each identical, 45 arguments. The probe stage, both versions' stages run with an argv-recording
stub: identical, 40 arguments. Nothing about how games are played moves: the argv, the environment, the working
directory and stdin are what they were. **DEC-143** asks a 1000-game A/A "after every change to the harness --
fastchess version, book, adjudication, machine": none of the four moves, and S349, whose argv changed in one label,
read that no A/A was owed. **The coordinator's ruling, 2026-12-17:** S371 owes no A/A alone; the batch's one A/A
follows its last step.

**The review's fixes, 2026-12-17 from 12:40.** The coordinator's review found no defect in the mechanism and four
things to fix. (1) Nothing showed the fake engine had run: the stub wrote `$!` unchecked, so with a `sleep` that is a
wrapper or a multicall binary the cases passed on unfixed code. The stub now records an engine's PID only once
`ps -o comm=` reads `s371-engine` for it, polling up to a second, for the deaf engine too (its old ready file was
written before its `exec`), and each case fails unless exactly the engines it started were recorded so. With
`sleep` a wrapper (`exec /usr/bin/sleep "$@"`) first on PATH, every case is red on this tree by that check: cases 22 and
23 four `0 of <n> engine(s) were seen running as s371-engine` lines, case 41 two, each beside the bystander's. On the
base's scripts once more: the same six red lines as before. On this tree: green. The four mutants, re-run: each still
killed by the same cases. (2) to (4) `DEV_MANUAL.md`'s paragraph is rewritten in two: what ends the engines, then how
to stop a run -- `kill -INT <fastchess's PID>` first, the stop DEC-362 can resume, since any TERM ends fastchess without
its save; what a KILL to the script's group does now; the marker up to two seconds before the last engine on a TERM to
the group; and `stty tostop`, so a run is launched detached.

**Other launchers.** `play()` in `adocs/data/S380_stage.sh` has the same form; its run is closed, and whoever starts
it again takes `run_reaped` first (the coordinator, 2026-12-17).
