id:         S440
goal:       the TESTS gate is green on the MacBook: the nine counts S403 read red there (R1 to R8 in its step file, R9 by the machine's formatter) are closed in the tests and tools, with no change to `tools/gate.sh` and none to `src/`
accepts:    (1) each red observed red on the MacBook before its fix, by the test that already fails (S403's record names each; the observation is repeated on the tree the fix starts from and recorded); (2) R1, `test_gate_strays` case 67: the stub leaves its `__pycache__/` on a python3 that sends bytecode to a cache prefix, and the case is green there; (3) R2, the four `names` parts: the refusal is compared without a `grep -F -f` pattern line over 65536 bytes, and the four parts are green on BSD grep; the comparison is no weaker than the one it replaces, which is said in the step file with the reason; (4) R3, `test_fastchess_script`'s `BARE_FEN=1` case reads `wc -l`'s count without its padding; (5) R4, `test_fastchess_script` is registered as several fast entries by part, as S415 did for the gate test, every case run by exactly one part and by a whole-script run, each part inside its 60 s limit on the MacBook under `ctest` with the owner's `commit.gpgsign true`, its time recorded, and no `TIMEOUT` moved; (6) R5, `tests/test_tuner_box.sh` uses no `mapfile`; (7) R6, `adocs/data/S358_archive_table.py`'s self-test holds on a filesystem that gives a directory no blocks: the fixture's sizes clear or miss the 10000-byte line by their files and not by directory blocks, the tool's own figure unchanged; (8) R7, `tests/test_s152_void_anchor.sh` edits in place in a form BSD and GNU sed both take, and what reads `/proc/stat` skips with 77 or is fed a fixture where there is no `/proc`, said which and why; (9) R8, `adocs/data/S380_causes.py` computes its correlation without `statistics.correlation`, by a hand-written Pearson whose value on the committed data is the one the workstation's record holds, to the digits that record prints; (10) the fast suite green in both builds on the MacBook, `-L fast`, and `CLANG_FORMAT_MAJOR=22 ./clang-format.sh --check` green there with clang-format 22.1.8 (DEC-440); the 2 skips S403 read (`test_s380_stage`, `test_s380_stage_run`, no `/proc`) may stay skips; (11) nothing relaxed: no assertion removed, no limit raised, no case skipped that ran before, on either machine; `DEV_MANUAL.md` follows where it names a changed form or a count of fast entries
touches:    tests/test_gate_script.sh, tests/test_fastchess_script.sh, tests/test_tuner_box.sh, tests/test_s152_void_anchor.sh, tests/CMakeLists.txt, adocs/data/S358_archive_table.py, adocs/data/S152_load_census.py, adocs/data/S380_causes.py, adocs/data/ (the step's record), DEV_MANUAL.md
excludes:   `tools/gate.sh`; `src/`; R10 (`test_gate_probe` red once in six suite runs, cause not established: recorded if seen again, not chased here); S420's subject (the sandbox commits stay signed on this machine); a mutant table over the gate test (the owner's ruling, DEC-440); any other bash 4, GNU or Python 3.10 form that no fast test reads red on the MacBook today; installing another bash or Python
decisions:  DEC-171, DEC-440, DEC-146
closes:
paused_by:
author:     Opus 5.5 subagent, 2026-12-11, on the MacBook, briefed by the coordinator (DEC-185, DEC-405)
done:       2026-12-11 15:00 CET, on the MacBook at `c1f26a2`, by the subagent and, for the last section and two edits named there, the coordinator; the coordinator commits and its gate on the commit is the suite's reading on the final tree. (1) Each red observed red before its fix (`adocs/data/S440_readings_red.txt`). (2) to (7) and (9): R1 to R6 and R8 green on the MacBook by the edits the step file lists, R4 as four parts of `test_fastchess_script` at 22.8 to 29.5 s of 60 with signing on and no `TIMEOUT` moved, 106 fast entries per build. (8) replaced by the owner's ruling (DEC-441): `test_s152_void_anchor` exits 77 where `/proc/stat` is not readable, so its 14 checks run on Linux only. R11, found under R8, closed by an explicit fork context in `adocs/data/S379_oracle.py` (DEC-441). (10) Both builds' fast label 106 of 106 with three skips, `test_s380_stage`, `test_s380_stage_run` and `test_s152_void_anchor`; `CLANG_FORMAT_MAJOR=22 ./clang-format.sh --check` 0 with clang-format 22.1.8; the gate test's `tree` part 0 (`adocs/data/S440_suite.txt`); once more 106 of 106 in a fresh clone (`adocs/data/S403_fresh_clone.txt`). (11) No assertion removed, no limit raised; the one skip is the owner's. The fast check, one round: fit, three findings, all applied -- a precondition a part lost in the split, proved red first (`adocs/data/S440_reach.txt`), and two sentences of `DEV_MANUAL.md`. No mutant table (DEC-440). `DEV_MANUAL.md` follows; `MANUAL.md` was checked and needs nothing, no UCI surface moved. No `src/` change, `tools/gate.sh` unchanged. **Not read: anything on the workstation** -- bash 5.2, GNU tools, ext4, Python 3.12; the step file lists what to check there first, and S403's accept (5) is that gate.

## Why

S403 ran the fast suite on the MacBook for the first time since the gate grew its parts and read ten tests red in
both builds, the same ten in three runs, and the format check red. In each the gate's own answer was right: the
causes are BSD grep, `wc` and `sed`, bash 3.2 lacking `mapfile`, Xcode's python3 3.9.6 and its bytecode cache, APFS
giving a directory no blocks, and a 60 s limit one script does not meet there. While they stand no commit made on
the MacBook is gated green, S403's own record included. Filler under DEC-171: none reaches play, the UCI surface or
a reported score.

## Order and price

Now, on the MacBook, before S403's record is committed (the owner, DEC-440). One implementer and one fast check.
The id is out of sequence by the owner's ruling of 2026-12-11: the workstation was allocating ids while the
MacBook could not fetch.

## Done on the MacBook, 2026-12-11

By the implementer (Opus 5.5 subagent), 11:27 to 12:30 CET, tree `c1f26a2` with the coordinator's and S403's
uncommitted files, nothing of them touched. MacBook Air, macOS 27.2, `/bin/bash` 3.2.57, `/usr/bin/python3` 3.9.6,
BSD userland, APFS, `commit.gpgsign true` (every sandbox commit signed). **On battery throughout** (100 % to 91 %,
discharging), load average 1.4 to 2.3 of 10 before each reading. No `timeout` moved, no assertion removed, no case
dropped or skipped; `tools/gate.sh`, `src/` and the documents the brief names untouched. **Six of eight reds are
green; R7 and R8 are not, each stopped on a cause outside this step's lines** (below).

The data, each script beside its output:

- `adocs/data/S440_readings.sh`, `S440_readings_red.txt` (11:27 to 11:31, before any edit) and
  `S440_readings_green.txt`: every entry S403 read red, as ctest runs it from `build/`, and the fastchess test
  directly, before and after.
- `adocs/data/S440_r2_proof.sh`, `.txt`: R2's comparison against six plants.
- `adocs/data/S440_parts.sh`, `.txt`: R4's guard against six plants, each part and `all` directly, and each part
  under ctest in both builds.
- `adocs/data/S440_pearson.py`, `.txt`: R8's figures.
- `adocs/data/S440_r7_prototype.diff`: R7's full fix, made and seen green in a throwaway clone, not applied.
- `adocs/data/S440_suite.sh`, `.txt`: accept (10).

**Per red.** Red is the reading in `S440_readings_red.txt`, green the one in `S440_readings_green.txt`.

- R1, `tests/test_gate_script.sh` case 67's stub (the sandbox's `clang-format.sh`): `sys.pycache_prefix = None;` before the imports.
  Red: `67 precondition` and both `67/not-a-pyc` rows. Green: `test_gate_strays` 9.05 s. `sys.pycache_prefix` is
  None unless `-X pycache_prefix` or `PYTHONPYCACHEPREFIX` sets it (3.8 on); importlib reads it at each write, so
  clearing it puts the `.pyc` under `__pycache__/` beside the module. On the workstation's 3.12 with neither set
  the assignment changes nothing.
- R2, the four `names` parts (`tests/test_gate_script.sh`, case 74's check of `refusal74.txt`): `grep -qF -f refusal74.txt out.txt`
  became a `while IFS= read -r` loop over `out.txt` that holds when a line contains the refusal's one line as a
  fixed string, `[[ "$line" == *"$want"* ]]`, the last line read even without its newline. **Exactly the old
  assertion, not a stronger one**: the refusal file is one line (the names have no newline, the remedy is one
  line, it ends `\n`), so `grep -F -f` had one pattern and asked "some line of the output contains it", which is
  what the loop asks, quoted text being literal in bash's pattern match. The form S403 tried, `grep -F <prefix> |
  cmp -s -`, is stronger (the line whole, and only one such line) and would also be no weaker; the exact one was
  taken so the workstation's verdict cannot move by construction. Red: `grep: out of memory` and the `74/tree`
  FAIL in each of the four. Green: 12.1 to 12.3 s each. Plants (`S440_r2_proof.txt`, the `names` part in a clone,
  a line after `refusal74.txt` is written rewriting it): unplanted green; one name more at the end (the gate
  naming one fewer), the last name dropped (the gate naming one more), the first dropped, the first two swapped
  (another order), a character before the line: each exit 1 with the `74/tree from assume-unchanged/ref` FAIL.
- R3, `tests/test_fastchess_script.sh` case 30 (`BARE_FEN=1`): `wc -l < relay_calls | tr -d ' '`, the gate test's
  form. Red: `FAIL: BARE_FEN=1: expected four isolated (-I) launches ...` (direct run). Green: `sides` and `all`
  pass. Every other `wc` in the four test files is already trimmed or read arithmetically; elsewhere in `tests/`
  every `wc` count is read by `-eq` or `(( ))`, which padding does not move. `adocs/data/S122_census.sh`'s sink-row
  check compares one as a string (`[ ... = 1 ]`); no fast test runs it; left.
- R4, `tests/test_fastchess_script.sh` in four parts, `tests/CMakeLists.txt` four entries. Red:
  `test_fastchess_script ... ***Timeout 60.28 sec`. The second argument is the part: `refs` cases 1 to 11
  (entry `test_fastchess_script`), `builds` 12 to 21 (`test_fastchess_builds`), `sides` 22 to 31
  (`test_fastchess_sides`), `bounds` 32 to 40 (`test_fastchess_bounds`); `all`, the default, every case in
  the old order; an unknown part refused. Cut from one timed run of each case (88.1 s in all, the slowest case
  32 at 5.9 s). Each case's body is wrapped, unindented, in `if in_part <n>; then ... fi`; 36 to 39's shared
  sandbox under `if in_part 36 || ... 39`; the helpers (`relay_stub`, `expect_refusal`) stay defined in every
  part. Shared state: case 1's `reached_dir` is read by 12, 13, 18, 23, 30 and 32, so case 1's two lines became
  `reach()`, which case 1 calls and which a part that runs one of those cases and not case 1 calls before its
  first case, asserting nothing on it; under `set -u` a part that read it without making it would die red. No
  other variable crosses a case (`date_re`, `unrecorded`, `env_pair` are their cases'). The final cleanup reads
  each sandbox variable by name, `${!v:-}`, since a part sets only its own. The guard, run by every part and by
  `all`: each case in exactly one part of the table, each case's header `# <n>. ` and its `if in_part <n>; then`
  once in the file, that line under its own header, 40 such lines, and each part registered once in
  `tests/CMakeLists.txt` with no registration of the file without a part. Plants, the `bounds` part in a clone
  (`S440_parts.txt`): unplanted green; 22 dropped from `sides`, 22 added to `bounds`, case 22's line renamed 23,
  `builds`' registration dropped, a fifth registration with no part: each exit 1 with its `the split` FAIL line
  and no other. Not held, said in the file's header and `DEV_MANUAL.md`: code put between a case's `fi` and the
  next header runs in every part. Times (seconds), signing on: directly refs 23.3, builds 24.4, sides 29.3, bounds 22.8, all 85.4; under ctest, `build` refs 18.2,
  builds 23.7, sides 28.1, bounds 21.1, `build-tune` 21.1, 23.2, 25.9, 22.4 (`S440_parts.txt`, run of 11:43 to 11:51, load
  2.1 to 2.3); in the green reading 23.3, 24.7, 28.7, 22.7; in accept (10) `build` 23.6, 24.9, 29.2, 22.9 and `build-tune` 22.8, 24.1, 28.6, 22.1. Fast entries 103 to **106 per
  build** (`ctest -L fast -N`).
- R5, `tests/test_tuner_box.sh`, its read of the vector: `mapfile -t vec < <(...)` became `vec=()` and a `while IFS= read -r vec_line
  || [[ -n "$vec_line" ]]` loop over the same pipeline, the same array in the same order, a last line without
  its newline kept as `mapfile` keeps it. Red: `mapfile: command not found`. Green: 0.09 s.
- R6, `adocs/data/S358_archive_table.py`'s self-test. Red: `units`, `entries under the threshold`, `no regular
  file` (3 of 149). `disk_usage` and everything the tool prints on real data unchanged; only the fixture moved.
  `sprt_s908_20260108_000000`'s one file, `diff`, is 11000 bytes (`* 1000`, was 5500): three 4 kB blocks, 12288,
  over the 10000 line by the file alone, where it had cleared it on ext4 only with the directory's 4 kB beside
  8 kB. `emptyish`, the unit of three empty directories, can have no size but its directories' blocks, 16384 on
  ext4 and 0 on APFS (measured here: a directory, a long symlink and a FIFO all read 0 blocks), so no size of
  its own clears 10000 on both; it moved to a folder of its own, `tuning_empty`, read by `build_rows` at a line
  of -1 bytes, which any size clears, with a check that it is a unit there, and its `no regular file` and
  `verify empty directories` checks read that row; `units` no longer lists it. 150 checks, 0 failures (green
  1.18 s). **The workstation's expected sides cannot move**: on ext4 `sprt_s908` reads 12288 + 4096 = 16384 >
  10000, a unit, as expected and as before; `emptyish` is a unit at -1 whatever its blocks; no other entry of
  the fixture changed, and S403's reading showed these two the only ones whose side depends on directory
  blocks. S358's mutants touching the size (M02, M33, R01, R02) still die here on the new fixture; R03 (the
  split remainder drops the directory's own blocks) survives on APFS, where a directory has no blocks to drop,
  as it did in substance before (its kill here was the three filesystem failures), and dies on ext4 by `split
  remainder`, which this step did not touch. `tests/CMakeLists.txt`'s "149 checks" is now 150;
  `adocs/data/README.md`'s row still says 149 (not this step's file).
- R7, `tests/test_s152_void_anchor.sh`: **not done, stopped on a cause outside S440's lines.** Red: 13 FAIL
  lines, `/proc/stat` missing in `S152_load_census.py log` and GNU `sed -i`. In a clone the in-scope half --
  `sed -i.bak ... && rm -f preflight.txt.bak` in cases 6 to 8, case 5's `touch -d @<epoch>` (BSD `touch -d` takes
  no `@`) as `os.utime` from `python3 -I`, and, where `/proc/stat` is unreadable, the census block written by the
  test in `log`'s form (its header and this shell's row, all `read` takes from a census of one block; with
  `/proc` the test calls `log` as now, so the workstation's path does not change, and `S152_load_census.py` is
  not edited) -- left 12 failures: `S152_reading.sh read` dies at `stat -c %Y`, its read of games.pgn's last write. Green there only with
  five edits to two scripts outside `touches`: `adocs/data/S152_reading.sh`'s `read` mode, the last write of games.pgn (`date -r <file> +%s`,
  which GNU and BSD date both take) and the engines over the forfeit rate (`mapfile` and `sed 's/, /\n/g'`,
  whose `\n` BSD sed writes as `n`), and `adocs/data/S152_gauntlet_solve.sh`'s `out` (`realpath -m`), its
  manifest `rows` (`mapfile`) and its `over` (`sed 's/, /\n/g'`). With
  all of them every check of the test passes, 0 failures. The whole diff is `adocs/data/S440_r7_prototype.diff`;
  applying it widens `touches` to those two scripts, the owner's or the coordinator's call. The fixture path
  was chosen over exit 77 because only `log` needs a live `/proc` and nothing the cases assert reads more than a
  block's header: with it every check runs on the Mac, where a skip would have run none.
- R8, `adocs/data/S380_causes.py`: `pearson()`, beside `fisher_interval()`, the 3.10 algorithm by hand -- deviations from `fsum`
  means, `fsum` of their products and squares, `sxy / sqrt(sxx * syy)`, the same `StatisticsError`s -- and
  `c1a()` calls it. On the committed inputs it reproduces `S380_zero.txt`'s three C1a lines to every printed
  digit, r and interval: `0.778 [0.236, 0.951]`, `0.601 [-0.412, 0.949]`, `0.913 [-0.394, 0.998]` (r
  0.778278050904878, 0.600580676410244, 0.912785123567200; a plain-sum formula agrees to 1e-16;
  `S440_pearson.txt`). Inputs: `reproduce_set()` holds ordo's centres within 0.051 of the recorded readings,
  which print 0.1 and are used here; their solves equal `S380_zero.txt`'s own per-anchor lines exactly. 3.12's
  `correlation` sums by `sumprod` and divides by a correctly rounded `sqrt` of the product, so the two agree to
  an ulp or so, far under the third decimal. The `cmd_zero` failures are gone. **The test is still red, on a
  failure R8's crash had masked (R11)**: `cmd_oracle runs end to end (BrokenProcessPool ...)` in the oracle
  self-test that the test runs under `~/.venv/chess/bin/python` (3.12, present on this Mac). macOS starts a
  `ProcessPoolExecutor`'s workers by spawn, and the worker cannot import `S379_oracle`, which `S380_causes.py`
  loads by path (`ModuleNotFoundError: No module named 'S379_oracle'`); Linux forks and inherits it. In a clone
  `multiprocessing.set_start_method('fork', force=True)` first in `--self-test-oracle` turns the test green (0
  failures in both), but that makes the test pass where the tool's own pool would still fail -- on the Mac now,
  and on the workstation when its Python reaches 3.14, whose Linux default is forkserver -- so it was not
  applied. The faithful fix is the pool's context of `S379_oracle.py`'s `ProcessPoolExecutor` (`mp_context`), a file outside
  `touches` that S380 imports "never edited". The owner's or the coordinator's call.

**Final verification** (`S440_suite.txt`, 12:03 to 12:26, load 1.7 to 2.1, battery 96 % to 91 % discharging).
`cmake --build build -j8 && ctest --test-dir build -L fast`: exit 8, 655.7 s, 106 entries, 101 passed, 3
failed, 2 skipped -- `test_s152_void_anchor` (R7) and `test_s380_causes` (R8's residual, R11), and
`test_plan_citation_freshness`, red on this step file's own `path:line` citations (DEC-135), rewritten to name
symbols and the entry re-run alone green, 0.26 s. `build-tune`: exit 8, 654.0 s, 102 passed, 2 failed (R7,
R11), 2 skipped. The skips are S403's two, `test_s380_stage` and `test_s380_stage_run`; none added.
`test_gate_probe` passed in both (R10 not seen). The slowest entry is not this step's: `test_ledger` 54.4 and
55.0 s of its 60, then `test_mutation_check` 46.3 and 47.2. `CLANG_FORMAT_MAJOR=22 ./clang-format.sh --check`:
exit 0. `/bin/bash tests/test_gate_script.sh tools/gate.sh tree` (S403's accept 5): exit 1 in the script, case
64's "did not end red within 5 s of the signal", because the script ran in a chain started by `&` from a
non-interactive shell, which starts with SIGINT ignored (S403's (7d) reads the same); `test_gate_tree` passed in
both suites, and the part re-run in the foreground from a shell with SIGINT at its default: exit 0, 6 s.

**Not done.** R7 and R8's residual, above, each with its prototype. `adocs/data/README.md` holds no row for the
S440 files and still says 149 checks for S358; not edited (not in `touches`). No mutant table, no
`tools/gate_extra.sh`, no match. The timing of each part was read once per build under ctest beside the green
and final readings; nothing was re-run under load.

**For the workstation to check first.** (1) `tests/test_fastchess_script.sh`'s guard on GNU awk or mawk: the
registration reader is `awk '/test_fastchess_script\.sh$/ { getline; print $NF }'` over `tests/CMakeLists.txt`,
and the placement check `awk '/^# [0-9]+\. / {...} /^if in_part [0-9]+; then$/ {...}'`; then each part and
`all`. (2) The `names` parts' loop on bash 5.2, its speed over the 75 kB line included. (3)
`test_s358_archive_table` on ext4, the reasoning above made a reading. (4) `test_s380_causes`' C1a lines on
3.12 against `S380_zero.txt`. (5) Case 67 with the workstation's environment, `PYTHONPYCACHEPREFIX` unset.

## Amendment, 2026-12-11 (the owner's rulings on R7 and R11, by the coordinator, DEC-441)

1. **R7: `tests/test_s152_void_anchor.sh` is skipped where there is no `/proc`.** The owner chose this over
   widening `touches` to `adocs/data/S152_reading.sh` and `adocs/data/S152_gauntlet_solve.sh`. The test exits 77
   at its top when `/proc/stat` is not readable, with one line on stderr saying why, and its registration in
   `tests/CMakeLists.txt` takes `SKIP_RETURN_CODE 77`, as `test_s380_stage`'s does. Nothing else in the test
   changes, and neither S152 script is edited: the workstation runs it as it does today but for the guard.
   **This replaces accept (8) by the owner's ruling.** On the MacBook the test's checks are no longer run, none
   of them: its 14 `check` calls (the fixture's, cases 1 to 4 with 4's two, and 5 to 8 with 5's, 6's and 6b's
   two each). `adocs/data/S440_r7_prototype.diff` stays as the record of the road not taken, the fix that would
   have run them on the Mac, seen at 0 failures in a clone.
2. **R11: the tool is fixed.** `touches` widens to `adocs/data/S379_oracle.py`, whose `ProcessPoolExecutor` is
   given an explicit fork context, `mp_context=multiprocessing.get_context('fork')`; `set_start_method` is not
   used. Red first on this tree, then `test_s380_causes` green in both builds, the other fast tests that import
   or run S379's oracle as green or skipped as before, and the Linux side read from the Python documentation.
3. **`touches` widens to `adocs/data/README.md`**, the data index: rows for every `S440_*` file and for S403's
   thirteen files, and S358's check count corrected to 150.

## After the amendment, 2026-12-11 (placed by the coordinator from the implementer's two reports; the implementer was handed back before the final run ended)

**R7's guard, proved both ways** (`adocs/data/S440_amend.sh`, `S440_amend.txt`): under `ctest` the entry reads
`***Skipped` in both builds, not passed; and in a throwaway clone with the guard's condition forced false the
test runs and is red as before, exit 1, 1 ok, 13 FAIL. The guard is what skips, not a broken test.

**R11.** Red at 13:38 on this tree, `test_s380_causes`: `cmd_oracle runs end to end (BrokenProcessPool ...)`.
Green after the edit in both builds, 31.2 and 31.5 s, with `test_s379_oracle`, `test_s379_classify` and
`test_adocs_import_order` passed, and `test_s380_stage` and `test_s380_stage_run` skipped as before. Both
interpreters on the MacBook, 3.9.6 and the venv's 3.12.16, read `spawn` as the default start method. **The Linux
side, read from the Python documentation and not run:** fork was the default start method on POSIX other than
macOS until 3.14 made it forkserver, so on the workstation's 3.12 a `ProcessPoolExecutor` given no context uses
the fork context, the one `get_context('fork')` returns. What could differ is the `Finalize` the worker's
initializer registers; the worker is the same fork process with the same bootstrap and the same
`multiprocessing.util`, so its exit function runs that finalizer as before. Neither S379's nor S380's header
keeps dated notes; S380's says S379's module is "imported and never edited", which is S380's statement of what
S380 does, and since this step the module has one edit, by S440. No header was rewritten.

**The data index.** No fast test and no line of `tools/gate.sh` reads `adocs/data/README.md`;
`adocs/data/S414_index_check.py` reads git's index, so its reading on the main clone needs the files staged. In
a throwaway clone with `adocs/data` copied and staged it printed `S414-INDEX-OK`, no unnamed file and no name
without a file. Rows added: thirteen for `S403_*`, seventeen for `S440_*`; S358's row says 150 checks.

**The first `tree` record was red for the record's own reason:** that chain was started with `&` from a
non-interactive shell, which starts it with SIGINT ignored, so case 64 could not interrupt its gate.
`S440_suite.sh` now starts `tree` through a `python3` that sets SIGINT and SIGHUP to their defaults and execs
bash, and prints the two states.

**Final verification, 13:47 to 14:09, on battery (89 % to 84 %), load 1.3 to 2.1 of 10**
(`adocs/data/S440_suite.txt`, written by `S440_suite.sh`):

| command | exit | wall | reading |
|---|---|---|---|
| `cmake --build build -j8 && ctest --test-dir build -L fast` | 0 | 655.8 s | 106 entries, none failed, 3 skipped |
| `cmake --build build-tune -j8 && ctest --test-dir build-tune -L fast` | 0 | 653.2 s | 106 entries, none failed, 3 skipped |
| `CLANG_FORMAT_MAJOR=22 ./clang-format.sh --check` | 0 | 0.7 s | clang-format 22.1.8 |
| `tests/test_gate_script.sh tools/gate.sh tree` | 0 | 5.4 s | S403's accept (5) on the Mac |

The skips are `test_s380_stage`, `test_s380_stage_run` and `test_s152_void_anchor`, the same three in both
builds. `test_fastchess_script`'s four entries, `build` and `build-tune`: `refs` 23.5 and 23.2 s, `builds` 25.2
and 24.7 s, `sides` 29.5 and 29.1 s, `bounds` 22.8 and 22.8 s, of 60. `test_gate_probe` passed in both (R10 not
seen). **Not this step's and close to its limit on this machine:** `test_ledger` 54.9 and 54.7 s of 60,
`test_mutation_check` 47.3 and 46.7 s.

**Unread until the workstation's gate:** every form this step wrote, on bash 5.2, GNU tools, ext4 and Python
3.12 -- the list under "For the workstation to check first" above, and the guard of `test_s152_void_anchor`
passing through where `/proc/stat` is readable.

## The fast check's three findings, 2026-12-11

- (1) A lost precondition: a part that makes case 1's run with `reach` and does not run case 1 asserted nothing
  on it, so case 30's "BARE_FEN unset" check, in `sides`, passed on a run that never reached fastchess.
- (2) `DEV_MANUAL.md` gave the parts' ctest times as 18 to 28 s; the final suite's record holds 22.8 to 29.5 s.
- (3) `DEV_MANUAL.md` did not say that `test_s152_void_anchor` skips where there is no `/proc`.

What changed. (1) `tests/test_fastchess_script.sh`, in the branch that calls `reach` without case 1: a
precondition on case 1's own evidence, the stub's `fastchess_invoked` record and `reached_status` of 0, failing as
`reach precondition: ...` and showing the sandbox. Not a case: the table, the 40 case lines and the guard are
unchanged. (2) The sentence now gives the per-part times of `adocs/data/S440_suite.txt` in both builds and names
it, and says the precondition. (3) One sentence where `DEV_MANUAL.md` describes the test with S152's other
self-tests: exit 77 where `/proc/stat` is not readable, read as skipped, its 14 checks on Linux only.

Readings, `adocs/data/S440_reach.sh` and `.txt`, 14:20 to 14:26 CET, load 1.2 to 2.4, on battery (84 % to 83 %).
In a clone the reached sandbox's stub fastchess removed in `reach`, so that run stops before the invocation
(exit 1). Before the edit: `sides` exit 0 and `bounds` exit 0, no FAIL line in either; `builds` red only by its
own reads of the run (cases 12, 13, 18). After: each of the three prints `FAIL: reach precondition: case 1's run
did not reach fastchess or exited non-zero (exit 1)`, `sides` and `bounds` that line alone. Green on this tree
directly: `refs` 23.0 s, `builds` 25.0, `sides` 30.0, `bounds` 22.7, `all` 87.2, each exit 0 with no FAIL line;
within a second of the final suite's ctest times for each part.

## The coordinator's two edits before the commit, 2026-12-11

- **The error strings of `pearson()` are this project's own words.** The implementer's three
  `StatisticsError` messages were CPython's, word for word; they now read `pearson: the two series differ in
  length`, `pearson: fewer than two points` and `pearson: a constant series has no correlation`. The types and
  the conditions are unchanged, and no test reads the text. `test_s380_causes` passed after it, 30.3 s.
- **R101 is pinned again.** `adocs/data/S380_causes.py` carries CCRL list ratings, so
  `adocs/data/S385_provenance.py` pins its bytes and refuses a commit where they moved, as S418 met. The file's
  diff against `c1f26a2` was read whole: one function, `pearson()`, and the one call that uses it in `c1a()`;
  no rating, no name and no third party's text. The pin is the edited file's sha256, `cfaac3b5...`. In a
  throwaway clone holding the candidate tree as one commit the script exits 0, 1994 tracked paths, every path
  covered and every pin holding, and `adocs/data/S414_index_check.py` prints `S414-INDEX-OK`.
  `adocs/data/S385_provenance.tsv` is not re-written, as S413 left it.
