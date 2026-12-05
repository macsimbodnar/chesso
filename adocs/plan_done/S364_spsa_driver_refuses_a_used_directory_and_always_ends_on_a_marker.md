id:         S364
goal:       `tools/spsa_driver.py run` never continues another run's trajectory or engine by accident, and ends on a terminal marker whatever stops it
accepts:    (1) `tests/test_audit_spsa_run_directory.py` is registered and green, its five cases seen red at `e6037c2` first: without `--resume`, a directory holding `checkpoint.json`, `trajectory.tsv` or `engine.snapshot` is refused by name; with `--resume`, the snapshot's sha256 is compared with one stored in the checkpoint and a mismatch is refused; (2) every exit of `run` and of the `--sim` load prints one terminal marker as its last action: `SPSA-FAILED <type>: <message>` for any exception, not for two classes only, as `DEV_MANUAL.md` already promises (AGENTS.md WATCHERS); (3) the audit's unconfirmed point is settled by observation, not by reading: how fastchess reports a crashed or disconnected game to the driver under `-recover`, whether the driver's W/L/D count takes it as a loss, and whether a lane's gradient has ever read one (the recorded lanes' logs, S261's and S124's, are grepped); a crash that enters the gradient as a loss is fixed here if the fix is a void in the driver, or filed as its own step if it is more; (4) `DEV_MANUAL.md` follows; both gated builds green; no `src/` change
touches:    tools/spsa_driver.py, tests/test_audit_spsa_run_directory.py, tests/CMakeLists.txt, DEV_MANUAL.md
excludes:   the schedule, the update rule and the parameter set, which S127 owns; any lane run
decisions:  DEC-222, DEC-171, DEC-061
closes:     2026-12-01_tools_methods-F05, 2026-12-01_tools_methods-F06
blocks:
paused_by:
author:     Opus 5.5 subagent, 2026-12-05, briefed by the coordinator
done:       2026-12-05 -- `tests/test_audit_spsa_run_directory.py` registered in the fast label and green, its five cases seen red first on the unfixed driver at `8bad4a8`, whose `tools/spsa_driver.py` is `e6037c2`'s blob (`6a5f4ee6...` at both); a fresh `run` into a directory holding `checkpoint.json`, `trajectory.tsv` or `engine.snapshot` refused by name before anything is written, a match checkpoint carrying `engine_sha256` and `--resume` refusing a snapshot that differs or is missing and a checkpoint from before S364 (refused, not trusted with a warning); every exit of `run` and of the `--sim` load enumerated by symbol and ending on one marker, `ERROR: <type>: <message>` then `SPSA-FAILED` for any exception, SIGTERM (143), SIGHUP (129, left ignored when inherited ignored) and Ctrl-C (130) included, SIGKILL, a power cut, the `--crash-after` hook and argparse's exit 2 unmarked by design; accept (2)'s literal `SPSA-FAILED <type>: <message>` not met as written, a deviation ruled by the coordinator on 2026-12-05 (the type and message on the `ERROR:` line before the marker); accept (3) settled by observation with the installed fastchess on the driver's own command line: a crashed, exited or disconnected engine's game is a loss tagged `abandoned`, an illegal move a loss tagged `illegal move`, fastchess exits 0, and the driver's count took both into the gradient, so the void is here (`void_unless_counted`: an ending outside the three `fastchess.sh` keeps, or a game count other than the iteration's, a check of the driver's own; a time forfeit kept; a void at k = 0 relaunched under a new `--out`), while no recorded lane read one (S261's 60000 games and S085's, S222's, S231's and S098 v1's, normal and adjudication only; S124's lane plays no fastchess and its run directory is not on the disk); 31 cases added to `tests/test_spsa_driver.py`: 22 first, 19 red on the original driver and 3 passing there as preconditions, the void's 4 red on the fix before it, then 9 and one assertion after the fast check, 5 red on the first hand-back's driver; 36 of 36 hand-applied mutants killed on the final tree, each new case killing its own, the 2 named equivalents surviving as stated; the ordinary path byte-identical to `8bad4a8`'s on the same seed and fake games, `engine_sha256` the one added field, re-proved on the final driver; `DEV_MANUAL.md` amended, the fast check's wording fixes included, `MANUAL.md` checked and unchanged; both gated builds 79/79, none skipped, the format check silent, inside a private PID namespace, on the first check's tree, and `test_sighup` since made independent of an inherited SIGHUP (the second fast check), `ctest -R spsa` 3/3 in both builds after it; `plan_prose_check.py` in its five modes and on this file, and `tests/test_plan_citations.py`, green; touches beyond the header recorded (`tests/test_spsa_driver.py`); no `src/` change, no lane run, so no second tier owed

## Why

`2026-12-01_tools_methods-F05` and `-F06`, both low, and both in the tool S127's lane runs on for about nine
hours. Lands before S127.

## Work

Done 2026-12-05 in the worktree `/home/max/ws/chesso-s364` (branch `s364`, at `8bad4a8`). Every command and its
output verbatim: `.tuning/coord/S364/S364_checks.txt` in the main tree. No `spsa_driver.py run` touched a real
parameter set or a real engine: the tests use the driver's synthetic objective and a fake `fastchess`; the only real
games are accept (3)'s experiment, played through `MatchObjective`'s own command line and never through `run`.

**Red first (accept (1)).** `git rev-parse e6037c2:tools/spsa_driver.py 8bad4a8:tools/spsa_driver.py` gives
`6a5f4ee6...` twice: the driver at this step's tree is `e6037c2`'s, byte for byte, so one run shows both. At 21:22,
`python3 tests/test_audit_spsa_run_directory.py -v` on the unmodified driver: five of five FAIL, each with the
audit's own message -- iterations `['0', '1', '2', '3', '4', '0', '1', '2', '3', '4']`; the snapshot says `'one'`;
and last lines `json.decoder.JSONDecodeError`, `IsADirectoryError` and `FileNotFoundError` with no marker.

**F05, the fix.** `RUN_FILES` names the three files; `run()` refuses a fresh run (no `--resume`) into a directory
holding any of them, by name, as a `RunError` raised before `run.json` is written, so the earlier run's frozen
config is left describing the earlier run. An existing empty directory is accepted (the lane runners `mkdir` first).
`MatchObjective.__init__` takes `snapshot_sha256`: without it (a fresh run) a snapshot already present is a
`ConfigError` -- the audit's second case constructs the objective directly, so the refusal has to live there as
well as in `run()` -- and with it (a resume) a missing snapshot or one whose `sha256_of` differs is a `ConfigError`.
Each checkpoint of a match run carries `engine_sha256`, appended after `digest`; a `--sim` run's checkpoint is
unchanged. The objective is now built before the resume's `truncate_trajectory` and the header write, so a refused
resume leaves `trajectory.tsv` as it found it.

**A checkpoint written before S364 meets `--resume`: refused.** It stores no `engine_sha256`, so nothing in the run
directory can tell the engine its trajectory was played with from a build copied in since; accepting it with a
warning is exactly the continuation F05 is about. The refusal is a `RunError` naming `engine_sha256` and S364
(`run()`, the `snapshot_sha256 = ck.get("engine_sha256")` branch), and it reaches match runs only: a `--sim`
checkpoint never held the field and resumes as before. No pre-S364 run is interrupted today (S127, the next lane,
is not written). Since the fast check the refusal also says what to do: that run cannot be continued, start a fresh
one with a new `--out`.

**F06, the fix.** In `main()`, the `--sim` load, `cfg.warnings()`, `run()` and the final vector are inside one
`try` whose handler takes `Exception`, `KeyboardInterrupt` and `Terminated`, and `failed()` prints `ERROR: <type>:
<message>` and then `SPSA-FAILED`, alone and flushed, as the last line. **Accept (2)'s text `SPSA-FAILED <type>:
<message>` is not met as written: a deviation, ruled by the coordinator on 2026-12-05.** The accept's text was a
slip against the manual's promise of a marker as the last line; the type and message are on the `ERROR:` line
before the marker, the form `check` has. The marker stays a line of its own because six assertions in `TestResume`,
there at `8bad4a8`, assert `proc.stdout.strip().endswith("SPSA-FAILED")`, and because a `RunError` from a
`fastchess` that exited non-zero carries up to 2000 characters of its stderr on the lines after the message, which on
the marker's line would push the marker off the last one. The watchers did not constrain it: they match `grep -qE
"SPSA-(DONE|FAILED)"` unanchored, and the runners print `SPSA-FAILED: <reason>` on their own exits. The config
load's message gains the type too. SIGTERM and, since the fast check, SIGHUP: `main()` installs `stop_on_signal` for
each of `STOP_SIGNALS` it does not find ignored, which ignores every stop signal it holds and raises
`Terminated(signum)` (a `BaseException`, so no `except Exception` on the way up takes it for an error); each
disposition it replaced is put back in the `finally`. Exit status: 1 for an exception, 130 for `KeyboardInterrupt`,
128 plus the signal for `Terminated` (143, 129), the statuses a shell reports when those signals kill a process.

The exits of `run` and of the `--sim` load, each with its marker:

| exit | where | prints, last line last | status |
|---|---|---|---|
| success | `main()` after the `try` | the vector, `SPSA-DONE` | 0 |
| config does not load (any exception) | `main()`, the config `try` | `ERROR: <config>: <type>: <message>`, `SPSA-FAILED` | 1 |
| `--sim` file missing, not JSON | `main()`, the run `try` | `ERROR: FileNotFoundError` / `JSONDecodeError: ...`, `SPSA-FAILED` | 1 |
| `cfg.warnings()` raises (`OverflowError`) | the same `try` | `ERROR: OverflowError: ...`, `SPSA-FAILED` | 1 |
| a used directory; no checkpoint; another digest; no `engine_sha256` | `run()`, `RunError` | `ERROR: RunError: ...`, `SPSA-FAILED` | 1 |
| snapshot present on a fresh run, missing or another sha256 on a resume; engine, book, `book_size`, no `fastchess`, `tc` | `MatchObjective`, `ConfigError` | `ERROR: ConfigError: ...`, `SPSA-FAILED` | 1 |
| simulator spec of the wrong length or draw rate | `SimObjective`, `ConfigError` | the same | 1 |
| spec of the wrong shape, checkpoint that does not parse or lacks a key, a file that cannot be written | anywhere in `run()` | `ERROR: KeyError` / `JSONDecodeError` / `IsADirectoryError: ...`, `SPSA-FAILED` | 1 |
| `fastchess` timed out, exited non-zero, printed no `Games:`, short a game; a void iteration | `MatchObjective.play`, `parse_match`, `Result.check`, `void_unless_counted` | `ERROR: RunError: ...` (after a non-zero exit, fastchess's stderr on the lines after it), `SPSA-FAILED` | 1 |
| Ctrl-C | the run `try` | `ERROR: KeyboardInterrupt`, `SPSA-FAILED` | 130 |
| SIGTERM; SIGHUP unless inherited ignored | `stop_on_signal`, the run `try` | `ERROR: Terminated: stopped by SIGTERM; ...` (or `SIGHUP`), `SPSA-FAILED` | 143; 129 |
| `--crash-after` | `run()`, `os._exit(9)` | nothing: a test hook standing in for a kill | 9 |
| SIGKILL, power cut | -- | nothing: no process can | -- |
| a bad command line | argparse, before `main()`'s code | usage on stderr, no marker, as DEV_MANUAL already said | 2 |

What is left unmarked by design: SIGKILL, the hook, argparse. What is left by a window: a SIGTERM or SIGHUP in the
microseconds between the `finally` restoring the default disposition and `SPSA-DONE` printing kills the process
before its marker, and a Ctrl-C, or a SIGTERM or SIGHUP after an ordinary exception, landing inside `failed()`
before the marker ends in a traceback; none is tested.
A SIGTERM while `MatchObjective.play` waits on `fastchess` was observed in accept (3)'s experiment: `subprocess.run`
kills `fastchess` on the way out, and its four engines were gone within a second.

**Accept (3), observed.** A stub UCI proxy over `build/src/chesso` that misbehaves at its sixth `go` -- `crash`
(kills its engine, then `SIGSEGV` on itself), `exit` (exit 0), `close` (closes its stdout and stays alive),
`illegal` (`bestmove a1a1`), `stall` (answers after 4 s) -- played as theta+ against `build/src/chesso` as theta-,
on the command line `MatchObjective.command` builds (`-games 2 -rounds 2 -repeat -concurrency 2 -recover`, `tc`
2+0.02, an eight-line book cut from `UHO_4060_v3.epd`), the installed `fastchess alpha 1.8.1 20260720-daa3ea2`,
21:26 to 21:27, load 1.1, four games a mode and a control. These games are not a measurement.

| mode | stdout's reason | `[Termination]` | `Player: plus` block | exit | `parse_match` W/L/D | before S364 |
|---|---|---|---|---|---|---|
| none (control) | `White mates` | `normal` x4 | absent | 0 | 2/2/0 | y 0 |
| crash | `White disconnects` | `abandoned` x4 | `Crashed: 4` | 0 | 0/4/0 | y -4, `Result.check` passes |
| exit | `White disconnects` | `abandoned` x4 | `Crashed: 4` | 0 | 0/4/0 | y -4 |
| close | `White disconnects` | `abandoned` x4 | `Crashed: 4` | 0 | 0/4/0 | y -4 |
| illegal | `White makes an illegal move` | `illegal move` x2, `normal` x2 | absent | 0 | 1/3/0 | y -2 |
| stall | `White loses on time (101ms overrun)` | `time forfeit` x2, `normal` x2 | `Timeouts: 2` | 0 | 1/3/0 | y -2 |

So fastchess under `-recover` scores a crashed, exited or disconnected engine's game as a loss, exits 0, and the
driver's count took it into the gradient as `y`. The same command again on the crash run's directory appended four
more games to its `games.pgn` (2622 bytes to 5244): fastchess appends.

The recorded lanes, read-only: S261's (`.tuning/spsa_s261_20261013_123913/`) 60000 games, `[Termination
"adjudication"]` 43714 and `"normal"` 16286, nothing else; no `disconnects`, `makes an illegal move`, `loses on time`
or `stalled` in its PGN, no `disconnect`, `stalled`, `illegal`, `crash` or `not responsive` in its `fastchess.log`,
whose 160 lines are 32 `Warning; PV continues after` entries and their continuations. The other driver lanes on the
disk read the same: S222 (46222 / 13778), S231 (44705 / 15295), S098 v1 (45967 / 14033), S085 under `.spsa/S085/`
(46216 / 13784), 60000 games each, zero matches in each PGN and log. No recorded lane's gradient read a crash, an
illegal move or a forfeit. S124's lane is not a driver lane: its P1 ran `adocs/data/S124_p1.py`, whose games
`adocs/data/S124_p0.py` plays through python-chess with no `fastchess`, so `-recover` never reached it. Its run
directory (`.tuning/s124/p1/run/` in the removed `../chesso-s124spsa` worktree, the per-start game ends with it) is
not on the disk, S124's record calls it "not elsewhere", and the owner's archive was not opened. What remains,
`adocs/data/S124_p1.log`, has its 150 iteration lines and no line matching `crash`, `disconnect`, `illegal`,
`abandon`, `Traceback`, `Refused` or `FAILED`. By reading only, not observed: `S124_p0.play_one` lets an engine's
death raise out of python-chess's `play` rather than score the start, so it could not have entered that objective as
a result.

**The verdict: a crash entered the gradient as a loss, and the fix is a void in the driver, so it is here.**
`MatchObjective.play` notes `games.pgn`'s size before `fastchess` and, after `parse_match`, hands the appended bytes
to `void_unless_counted`, which raises `RunError` when any `[Termination]` is outside `COUNTED_ENDINGS` (`normal`,
`adjudication`, `time forfeit`, the three endings `fastchess.sh` keeps, voiding a run on any other) or the part
holds other than `2 * pairs` endings, a check that is the driver's own: `fastchess.sh` has no count void. It is raised before the trajectory row and the checkpoint, so the iteration never reaches theta and
`--resume` plays it again; the void games stay in `games.pgn`. A time forfeit is kept: the engine was there, and
both sides are one binary. The fixed driver's reading of the six runs: the control 2/2/0 and the stall 1/3/0
counted; crash, exit and close `void iteration: 4 game(s) ended "abandoned"`; illegal `2 game(s) ended "illegal
move"`. Not done: a void that retries the iteration itself. A crash is a defect in the tune build (BUGS), so the run
stops on it as `fastchess.sh` does, and a lane runner's resume clause decides the rest.

**The tests.** Twenty-two cases added to `tests/test_spsa_driver.py`, against a fake `fastchess` first on `PATH`
(`FAKE_FASTCHESS`) that computes a result block from the options it is handed, or replays `CRASH_STDOUT` and
`CRASH_PGN`, the crash run's stdout and four games, verbatim; the illegal-move and forfeit cases substitute the
observed tag in them, as `TestMatchParsing` derives its sign case. `TestRunDirectory`: each of the three files
alone refused by name with `run.json` untouched (the names written in the test, so one dropped from `RUN_FILES`
fails it); the checkpoint's `engine_sha256` equal to the engine's sha256, computed in the test; a changed snapshot
refused after a trajectory-phase kill with `trajectory.tsv` unchanged (the honest resume as its precondition); a
missing snapshot refused and not copied in; a checkpoint without the field refused. `TestEveryExitEndsOnTheMarker`,
each through `drive()`, stdout and stderr in one stream as `> log 2>&1` keeps them, asserting exactly one marker
and it last: success; the config's type; `--sim` not JSON, of the wrong shape, of the wrong length; `warnings()`
overflowing; `run.json` a directory; a match objective whose book is missing; a planted `ZeroDivisionError` and a
planted `KeyboardInterrupt` in a child process (`planted()`); SIGTERM mid-run, status 143, the checkpoint still
parsing. `TestCrashVoid`: the crash run reads as four losses (precondition); abandoned, illegal move and three games
of four void; time forfeit, normal and adjudication kept; a void through `run` leaves the header alone and no
checkpoint.

**Red first, then green.** On the original driver (`git show 8bad4a8:tools/spsa_driver.py` in a scratch tree beside
the final test files), 21:52: 19 of the 22 new cases fail, each on the behaviour and not on a missing name (the
three files and the sha256 are spelled in the tests, not read from the driver); the three that pass are the
preconditions, by design: success ends on one marker, the crash run reads as four losses, and a forfeit, a normal and
an adjudicated ending are kept. On the F05/F06 fix before the void, 21:52: the four void cases fail, everything
else passes, the audit's five included. On the driver of the first hand-back: 46 of 46 in 5.6 s alone (24 cases in
3.2 s before the step), the audit's 5 of 5 in 0.3 s; the final counts are under "After the fast check".

**Mutants (27 of 27 killed).** Each applied by hand to a scratch copy of the final driver and run under both final
test files, 21:53 to 21:55, the edit and the failing cases in the record: the catch narrowed back to two classes (9
failing), the `--sim` load (2) and `warnings()` (1) moved out of the `try`, `KeyboardInterrupt` not caught (1), no
SIGTERM handler (1), the marker printed before the `ERROR:` line (17), the type dropped from `failed()` (14) and from
the config load (1), the used-directory refusal disabled (2), each of the three names dropped from `RUN_FILES` (1
each), a fresh `MatchObjective` reusing a snapshot it finds (1), the resume's sha256 comparison disabled (1), a
resume with no snapshot copying the build in (1), a checkpoint without `engine_sha256` trusted (1), the checkpoint
not storing it (3), the refusal after `run.json` is written (1), the trajectory truncated before the objective is
built (1), the void not called (4), `abandoned` counted (2), `illegal move` counted (1), the void's count unchecked
(1), the void reading the whole PGN (4), a time forfeit voided (1), success printing no marker (7), a signal's
status flattened to 1 (2). Not mutated in this first set: the handler's ignoring of a second signal, then thought
untestable; the fast check's set below pins it by calling the handler directly.

**Behaviour-neutral on the ordinary path.** The driver at `8bad4a8` and the final one, fresh runs on the same seed:
a `--sim` run (three axes, 2000 x 4 pairs) gives byte-identical `trajectory.tsv`, `run.json`, `checkpoint.json`
and stdout; a match run against the tests' fake `fastchess` in its computing mode (40 x 3 pairs) gives
byte-identical `trajectory.tsv`, `run.json`, `games.pgn` and stdout, and a `checkpoint.json` that is the old one
byte for byte once `, "engine_sha256": "<64 hex>"` is cut out of it, the field equal to the snapshot's sha256. That
field is the only one added.

**Accept (4).** `DEV_MANUAL.md`'s SPSA section: a paragraph under "Run it" on the run directory and the resume's
checks, the checkpoint's contents under "What a run leaves behind", the crash void after the forfeit count, the
exits and their markers under "Detach it and watch the marker", and the test counts under "What decides whether it
worked", each traced to the symbols named above. `MANUAL.md` checked, not changed: no UCI surface is touched and no
`src/` file changed. `tests/CMakeLists.txt` registers `test_audit_spsa_run_directory` beside `test_spsa_driver`,
label `fast`, `TIMEOUT 60`; it cost 0.43 s in `build` and 0.31 s in `build-tune` under ctest, and
`test_spsa_driver` 18.9 s and 5.8 s (5.6 s alone; the 18.9 s ran beside other load). The audit's file keeps every
assertion; its header says it is registered and that its third F06 case now ends through F05's refusal.

**Touches beyond the header.** `tests/test_spsa_driver.py`, which carries the thirty-one cases, the fake
`fastchess` and the crash run's verbatim output. The header's four files are touched as listed.

**For the coordinator, not filed.** A void at iteration 0 leaves `trajectory.tsv` (its header) and
`engine.snapshot` with no checkpoint, so that directory can be neither resumed nor reused and the relaunch takes a
new `--out`; that is the refusal working, and the runners' fresh path already makes a new directory. Since the
fast check `DEV_MANUAL.md` says so and `test_a_void_at_the_first_iteration_needs_a_new_out` pins it. The S261
runner's resume clause reads a checkpoint and a snapshot and passes `--resume`, which a post-S364 checkpoint
satisfies.

## After the fast check, 2026-12-05

The coordinator's fast check found the step fit to commit after wording fixes and no defect, and verified a resume
after a void byte-identical to a run that never crashed. The work below began at 22:12 by `date`. The two rulings:

- **(A) The marker form stays** -- `ERROR: <type>: <message>`, then `SPSA-FAILED` alone as the last line -- **and
  accept (2)'s text `SPSA-FAILED <type>: <message>` is recorded as not met as written: a deviation ruled by the
  coordinator on 2026-12-05.** The accept's text was a slip against the manual's promise; the type and message are
  on the `ERROR:` line before the marker. The F06 paragraph above now says so, and why the form was forced: six
  `TestResume` assertions of `endswith("SPSA-FAILED")`, not the watchers, whose `grep -qE "SPSA-(DONE|FAILED)"` is
  unanchored.
- **(B) A void stops the run**: endorsed.

**Wording.** `fastchess.sh` keeps `normal`, `adjudication` and `time forfeit` and voids a run on any other ending
(`grep -cvE '"(normal|adjudication|time forfeit)"'` in its crash-void block); it has no game-count void. The first
hand-back said the reverse, "the set `fastchess.sh` voids a run on", in `DEV_MANUAL.md`, in this record's verdict
and in `TestCrashVoid`'s docstring; all three now say it the right way round, and so do the comment above
`COUNTED_ENDINGS` and `void_unless_counted`'s docstring, which also name the count check as the driver's own, both
ways. The F06 paragraph's "the lane runners and their watchers match it whole" was false and is gone.

**SIGHUP, caught as SIGTERM is.** The first hand-back's "every exit the process can catch" overclaimed: SIGHUP was
not caught, so a run started without `nohup` whose terminal went away died with no marker and the status a SIGHUP
kill gives. `STOP_SIGNALS` is now `(SIGTERM, SIGHUP)`; `main()` installs `stop_on_signal` over each it does not find
ignored -- a SIGHUP inherited ignored, as `nohup` leaves it, stays ignored -- and puts back each disposition it
replaced in the `finally`; the handler ignores every stop signal it holds before raising `Terminated(signum)`, and
`failed()` returns `128 + exc.signum`: 143 for SIGTERM, 129 for SIGHUP. `DEV_MANUAL.md`'s "Detach it and watch the
marker" now names what is caught (any exception, SIGTERM, SIGHUP, Ctrl-C) and what cannot be (SIGKILL, a power cut,
`--crash-after`'s `_exit(9)`, argparse's exit 2), and says the `ERROR:` text is several lines for a `RunError` from
a `fastchess` that exited non-zero, with the marker still last.

**The pre-S364 checkpoint's refusal says what to do**: "this run cannot be continued, start a fresh one with a new
--out", in `run()`'s `engine_sha256` branch and in `DEV_MANUAL.md`.

**A void at the first iteration** leaves no checkpoint, so `--resume` refuses (no checkpoint) and a fresh run on the
same `--out` is refused (`trajectory.tsv, engine.snapshot`): the relaunch needs a new `--out`. `DEV_MANUAL.md` says
so.

**The new cases**, nine, and one assertion added to an S364 case:

| case | pins | red first |
|---|---|---|
| `test_sighup` | SIGHUP mid-run: one marker, last, `Terminated`, status 129, the checkpoint parsing | pre-fast-check driver: `-1 != 129` (killed unmarked); M26, M27, M25 |
| `test_an_ignored_sighup_stays_ignored` | started with SIGHUP ignored, a SIGHUP, then -- once a checkpoint shows the run outlived it -- a SIGTERM: stopped by SIGTERM, 143 | M28 (the handler installed over SIG_IGN), M05, M25 |
| `test_main_leaves_an_ignored_sighup_ignored` | `sd.main` in-process with SIGHUP ignored and `run` planted: SIGHUP ignored during the run and after, SIGTERM the run's handler | M28, with no delivery order involved; M26, M05 |
| `test_the_signal_handlers_are_put_back` | `sd.main` in-process on a success and on a failure leaves both dispositions as it found them | M30 (no restore in the `finally`), M02 |
| `test_a_second_signal_is_ignored` | `stop_on_signal` called directly: raises `Terminated` carrying the signal, both stop signals then ignored | M29 (the ignoring dropped) |
| `test_every_ending_fastchess_does_not_count_voids` | `abandoned`, `illegal move`, `unterminated` each void, the ending named | M31 (`unterminated` counted), M19, M20 |
| `test_games_beyond_the_iterations_void_it` | five games where four are owed, all normal: void, "5 game endings" | M32 (`!=` to `<`), M21 |
| `test_a_dangling_snapshot_link_is_refused` | a fresh `--sim` run into a directory whose `engine.snapshot` is a link to nothing: refused, the link's target not created | M33 (`lexists` to `exists` in `run()`), M09, M10c, M16 |
| `test_a_void_at_the_first_iteration_needs_a_new_out` | after a void at k = 0: `--resume` refused (no checkpoint), a fresh run on the same `--out` refused, a new `--out` runs to `SPSA-DONE` | M09, M10b, M10c; M18, M19 |
| `test_resume_refuses_a_checkpoint_without_a_digest`, one assertion added | the refusal's "start a fresh one with a new --out" | pre-fast-check driver: the text absent; M34 |

On the pre-fast-check driver (`98218205...`, the first hand-back's) under the final test files, 22:27: five of the
55 cases fail -- `test_sighup` (status -1: killed by the SIGHUP, unmarked) and the old-checkpoint text on the
behaviour; `test_the_signal_handlers_are_put_back`, `test_a_second_signal_is_ignored` and
`test_main_leaves_an_ignored_sighup_ignored` on the missing `STOP_SIGNALS` name, so their behavioural red is their
mutant's. The others pass there by design: the voids, the count, the dangling link and the k = 0 relaunch pin what the
first hand-back already did, and the ignored-SIGHUP case holds trivially on a driver that installs nothing for
SIGHUP; each is shown to bite by its mutant. (d) cost no sleep and no race: the second-signal case calls the handler
directly and the restore case calls `sd.main` in the test's own process.

**A flaky kill, found and closed.** The first version of `test_an_ignored_sighup_stays_ignored` sent SIGHUP and
SIGTERM back to back. It killed M28 in the first mutant pass and let it survive the second; run alone six times
under M28 it failed three times and passed three. Traced with a print in the mutant's handler: on a passing run
the SIGTERM's Python handler ran first and set SIGHUP ignored, and nothing of the SIGHUP followed -- no handler call,
no race report -- as a pending signal set to SIG_IGN is discarded. Two signals sent back to back are handled in no
fixed order here. The case now waits for a checkpoint written after the SIGHUP before
it sends the SIGTERM (`signalled()`), and `test_main_leaves_an_ignored_sighup_ignored` pins the same thing in-process
with no delivery at all; under M28 both failed six runs of six. On the final driver the order cannot matter: an
inherited SIG_IGN discards the SIGHUP in the kernel. Seen on the way, not changed: SIGHUP and SIGTERM sent together
to the final driver without `nohup` end on whichever handler runs first -- in the six recorded runs, five on 129 and
one on 143 -- with the marker the last line in all six; on the SIGHUP-first runs Python prints its own `OSError:
Signal 15 ignored due to race condition` traceback on stderr before the `ERROR:` line, the second signal reaching a
handler already set to SIG_IGN.

**Named equivalents, unpinned, run and surviving as expected.** E1, the flush dropped from `failed()`'s marker: the
marker is the last write, `main()` returns, and the interpreter flushes stdout at a normal exit, so the log ends the
same; only a kill between the print and the exit tells them apart, a window no test opens without racing. E2,
`MatchObjective`'s fresh-run refusal removed: `run()` refuses a directory holding `engine.snapshot`, a dangling link
included, before it builds the objective, so through `run` the objective's check never fires; it stays for a direct
construction, and the tests' direct constructions (`TestCrashVoid.replay`) are on fresh directories.

**Mutants: 36 of 36 killed on the final tree**, 22:27 to 22:31, each applied by hand to a scratch copy of the final
driver and run under both final test files, with an assertion that a test process dying without naming a case
cannot read as a survivor. They are the first set's 27, M02, M03, M05 and M25 re-aimed at the SIGHUP-aware code (M05
now drops SIGTERM from `STOP_SIGNALS`), and nine new: M26 no SIGHUP handler, M27 SIGHUP's status reported as
SIGTERM's, M28 the handler installed over an inherited SIG_IGN, M29 the second signal not ignored, M30 no restore in
the `finally`, M31 `unterminated` counted, M32 `!=` to `<` in the count, M33 `lexists` to `exists` in `run()`'s
refusal, M34 the refusal's advice dropped. E1 and E2 survive, as named above. Two earlier passes are in the checks
file: 22:16 to 22:20, before the k = 0 case, 36 of 36; 22:20 to 22:24, 35 of 36, M28 surviving -- the flaky kill.

**Proofs on the final tree** (`tools/spsa_driver.py` `c723f819...`, `tests/test_spsa_driver.py` `04c492d3...`, the
audit file unchanged at `49a50496...`). The three SPSA test files alone, 22:32, load 0.6: `test_spsa_driver` 55 of
55 in 5.2 s, `test_audit_spsa_run_directory` 5 of 5 in 0.25 s, `test_spsa_probe` 32 of 32 in 8.3 s. The
behaviour-neutral proof again, 22:22, the same script against `8bad4a8`'s driver: the `--sim` run byte-identical in
stdout, `trajectory.tsv`, `run.json` and `checkpoint.json`; the fake-match run byte-identical in stdout,
`trajectory.tsv`, `run.json` and `games.pgn`, and its `checkpoint.json` the old one byte for byte once `,
"engine_sha256": "<64 hex>"` is cut out, the field the snapshot's sha256 (`NEUTRAL-OK`). The gate, both builds,
inside a private PID namespace, 22:32 to 22:42, load 0.6 to 0.7: 79 of 79 in `build` (302 s) and 79 of 79 in
`build-tune` (296 s), none skipped or not run, `./clang-format.sh --check` silent, exit 0; `test_spsa_driver` 4.9 s
in each build, `test_audit_spsa_run_directory` 0.30 s. No timing-sensitive failure, so no re-run. `MANUAL.md`
checked again, unchanged: no UCI surface moved. `plan_prose_check.py` in each of its modes, and with `--prose`,
`--citations` and `--touches` on this file, and `tests/test_plan_citations.py`: green, after the last edit here.

**From the second fast check, 2026-12-05.** The coordinator's second fast check (25 of 25 idle and 25 of 25 under
load, every signal path ending on the marker and resuming to the uninterrupted trajectory) asked for one hardening
and two sentences; work from 23:03 by `date`.

- **`test_sighup` no longer depends on its parent.** Run by hand under `nohup`, or with `trap '' HUP`, the child
  inherited the ignored SIGHUP, the driver rightly kept it ignored, and the case ended in `TimeoutExpired` after
  30 s; ctest resets the disposition, so the gate never saw it. `signalled()` now starts the child with SIGHUP at
  `SIG_DFL` unless `hup_ignored`. Before, 23:03: the file under `nohup` 54 of 55, `test_sighup` an error
  (`subprocess.TimeoutExpired`), 34.8 s; the case alone under `trap '' HUP` (`SigIgn: 0000000000000001`) the same,
  30.1 s. After, 23:05: 55 of 55 under `nohup` in 4.8 s, the case alone under `trap '' HUP` in 0.05 s, 55 of 55 run
  plainly. M26, M27 and M28 still killed, each plainly and under `nohup`.
- **What a signal does to fastchess's processes.** `Terminated` raised while `MatchObjective.play` waits in
  `subprocess.run` makes `run` call `process.kill()` (its bare `except:`) and `Popen.__exit__` call `wait()`, so
  fastchess is killed and reaped; that is read from the standard library's source. Observed here, in accept (3)'s
  experiment: a SIGTERM during a real match left neither fastchess nor its four engines in `ps` one second later.
  The driver signals fastchess only; its engines end because the pipe from fastchess closes, which a real UCI engine
  takes as the end, and a child that ignored a closed pipe would be left orphaned. That last case was observed by
  the second reviewer, with a fake fastchess whose grandchild was a `sleep`, not here.
- **Windows of microseconds**, beside those listed under F06: a SIGHUP between the restore of SIGTERM and the
  restore of SIGHUP in `main()`'s `finally` raises `Terminated` from there, a traceback with no marker on the
  success path and after the marker on an ordinary exception's; any stop signal after the `finally` and before
  `SPSA-DONE` takes the default action and ends the run unmarked; a signal inside `failed()` after an ordinary
  exception raises out of it, a traceback. None is tested; the watcher's process-death exit covers each
  (WATCHERS). `DEV_MANUAL.md`'s marker paragraph now names them, says fastchess is killed and reaped, and says its
  engines are not signalled by the driver.

Re-run on this tree (`tests/test_spsa_driver.py` `48833e22...`, the driver unchanged at `c723f819...`), 23:07, load
0.4: `test_spsa_driver` 55 of 55 in 5.1 s, `test_audit_spsa_run_directory` 5 of 5 in 0.26 s, `test_spsa_probe` 32
of 32 in 8.3 s; `./clang-format.sh --check` silent; `ctest -R spsa` inside a private PID namespace 3 of 3 in `build`
and 3 of 3 in `build-tune`; `plan_prose_check.py` in each of its modes, and with `--prose`, `--citations` and
`--touches` on this file, and `tests/test_plan_citations.py`: green, after the last edit here. The full two-build gate
is the coordinator's, at the commit.
