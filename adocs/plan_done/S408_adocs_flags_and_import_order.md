id:         S408
goal:       the suite's reading of `adocs/` made safe from what git does not see, by S404's D-a ruling (options 4 and 5): the import class closed -- no script or test the suite runs takes a module from `adocs/data/` before the standard library -- and an index flag that hides an edit under `adocs/` refused in both modes; untracked files there still unasked
accepts:    (1) the import class: `adocs/data/S105_pairs.py` and `S198_pairs.py`, which `tests/CMakeLists.txt` runs without `-I`, run with `-I`, and every script or test the suite runs that puts `adocs/data/` (or its own directory there) on `sys.path` appends it rather than putting it first -- the list found by tool (a `grep` over `sys.path` in what the suite runs, each hit named in the step file), not from memory -- each shown first, red today, to import a planted `adocs/data/json.py` as `json`, then unable to; (2) the flags: a test first, red on today's gate, that an `adocs/` path assume-unchanged or skip-worktree and edited, or absent, passes both modes today, then refused in both modes before the suite by S404's reading, naming path, flag, why and the remedy; S350's case 41 holds a flagged log under `adocs/data/` passing (a sparse checkout's state, judged on V's own blob by ref) and S404's case 68 a flagged, edited `adocs/data/S999_runs.log` passing, so the step either narrows what it asks -- to the files the suite reads or imports there -- or changes those rows with a decision recorded, and says which and why; (3) no ordinary state refused: the main tree and every worktree, read only, and a by-ref sweep in S404's form, the same verdicts from both gates, with no network (`GIT_ALLOW_PROTOCOL=file`); (4) each new rule's mutants killed, in S404's script form, every earlier row still red on its cases; the TESTS gate in both builds and the format check green; `DEV_MANUAL.md`'s "Not asked, and why" follows; no `src/` change
touches:    tools/gate.sh, tests/test_gate_script.sh, tests/CMakeLists.txt, the scripts and tests the suite runs that put `adocs/data/` on `sys.path`, adocs/data/ (the mutant script and its table), DEV_MANUAL.md
excludes:   untracked files under `adocs/` (S404's D-a: a step in progress holds its evidence there untracked until the coordinator stages it, so asking would refuse its worktree's gate by ref); scripts under `adocs/data/` the suite does not run; `src/`
decisions:  DEC-171
closes:
paused_by:
author:     Opus 5.5 subagent, 2026-12-07, briefed by the coordinator (DEC-185)
done:       2026-12-07, by the subagent; the coordinator commits. (1) the import class closed: the hits found by strace over the fast suite and a grep, listed in the Work section, each one line (two CMake commands `-I`, five scripts append, `S331_measure.sh` `-I` twice, `S380_stage.sh` appends); `test_adocs_import_order` red 3 of 3 first, green after, and each hit shown importing a planted `adocs/data/json.py` before and the standard library's after. (2) the flag rule narrowed to the classes the suite reads, both modes, before the suite, in S404's reading; case 74 red on `352292f`'s gate (4 failures), green on S408's; cases 41 and 68 byte for byte and green; narrowing leaves no file the suite reads unasked. (3) 11 worktrees read only, no flag, no index written; ten ordinary states and 113 commits by ref (twice, `tests/doctest` out and in) the same from both gates. (4) 376 of 376 mutants killed (104 min at four jobs), each new cut by its own case, every row of S405's 344 red on its cases (24 of them checked after the run, the header's count re-rendered); `DEV_MANUAL.md`'s "Not asked, and why" follows; no `src/` change. S405-a, -b, -d, -e: K01, K06, K24 and S405-e's defect red on the new rows and killed in the table; S405-c: the bound stated, K08 not cut. Gate test split into eleven parts, no TIMEOUT raised. TESTS 93 of 93 in both builds and the format check green; the gate under `--message` on the staged tree `GATE-DONE 4586026 (no src/ change, no signature owed)`; second tier not owed. `MANUAL.md` checked, no change.

## Why

S404 traced what the suite reads and found `adocs/` among it: `plan.md`, `specs.md`, the step files it lists, and
`adocs/data/`'s scripts, two of them run without `-I`, so Python takes a module from `adocs/data/` before the
standard library, and some scripts put their own directory first on `sys.path` (`S097_mine_mate_row.py` among
them), which `-I` alone does not undo. An untracked `adocs/data/json.py` would be the `json` such a script imports,
and a flagged edit there hides from git what the suite ran. S404 left `adocs/` unasked because asking untracked
files would refuse a step's own worktree, whose evidence lies there untracked at `HEAD` until staged; the ruling
(option 1 now, options 4 and 5 as this step) closes the import class without that cost and asks flags, which no
worktree carries. Filler under DEC-171: none reaches play, the UCI surface or a reported score.

## Order and price

After S404; a test, a handful of one-line `sys.path` and `-I` edits, a gate rule in S404's form, a sweep of
minutes.

## Amendment, 2026-12-06 (S405's fast check and second round, by the coordinator's ruling, DEC-404 (5))

Five items added, held by the mutant table run this step already owes; nothing above is changed. The first four are
cuts S405's fast check made that survive today's tests; the fifth is a defect S405's second round found. Each is
observed red first, and the cuts join this step's mutant script.

- (S405-a) Case 71 gains a by-ref row with HEAD on another commit than `<ref>`, in case 54's form, so that a gate
  reading the link's entry from HEAD and not from `<ref>` is red. The check's cut K01 survives: the link is still
  refused there, by the existence and result-line checks, in other words.
- (S405-b) One row of case 72 reads the gate's stderr apart from its stdout and finds the `stopped by` marker there.
  K06, which drops the redirection, survives because the case reads both merged.
- (S405-c) Case 73's "twice" row states the bound it holds or holds a tighter one: a deadline stretched by half
  passes today (K08); the doubled one is killed (G253).
- (S405-d) The guard test `tests/test_src_starts_no_process.py` plants a `.c` and a `.h` beside its `.cpp` and
  `.hpp`, so that a guard reading only those two suffixes is red (K24).
- (S405-e) With its stderr closed, the exit trap's `echo` fails under `set -e` and the gate exits 1 instead of
  dying of the signal, where the gate before S405 died of it. The trap's two `echo`s get `|| true`, and a row of
  case 72 run with stderr closed sees the gate die of the signal.

## Work, 2026-12-07 (Opus 5.5 subagent, in the worktree `chesso-s408` at `352292f`)

### What the suite reads under adocs/, by tool

`strace -f -e trace=execve,openat` over `ctest -L fast` in the worktree, digested to every file under `adocs/` the
suite opened or ran and the command that did it. It runs or imports 19 Python scripts under `adocs/data/`
(S024_pair_stats, S105_pairs, S122_screen, S126_refit, S135_screen, S152_gauntlet_reading, S152_load_census,
S152_probe, S152_select, S198_pairs, S267_gauntlet_reading, S331_measure, S358_archive_table, S368_bounds,
S375_pooled, S379_census, S379_classify, S379_oracle, S380_causes) and four shell scripts (S152_gauntlet_solve.sh,
S152_reading.sh, S331_measure.sh, S380_stage.sh), and reads `adocs/plan.md`, `adocs/specs.md`, every step file
under `plan_todo/` and `plan_current/`, and under `adocs/data/` `.tsv`, `.txt`, `.pgn`, `.json` and `.cpp` files
and one log, `S219_aa_calibration.log`. A grep for `sys.path` and for `python3` without `-I` over those files and
over `tests/CMakeLists.txt` found the hits; the same grep over `tests/` and `tools/` found every `sys.path` change
there pointing at `tools/`, none at `adocs/data/`.

### (1) The import class: the hits, each changed by one line

- `tests/CMakeLists.txt`, `test_s198_pairs` and `test_s105_pairs`: `python3` to `python3 -I`.
- `adocs/data/S105_pairs.py`, `S198_pairs.py`, `S122_screen.py` and `S368_bounds.py`, each at module level:
  `sys.path.insert(0, HERE)` to `sys.path.append(HERE)`.
- `adocs/data/S126_refit.py`, at module level: `sys.path.insert(0, os.path.dirname(...))` to
  `sys.path.append(...)`.
- `adocs/data/S331_measure.sh`, its `premise` and `read` calls of the reader: `python3 "$reader"` to
  `python3 -I "$reader"`.
- `adocs/data/S380_stage.sh`, `causes()`: `sys.path.insert(0, sys.argv[1]);` to `sys.path.append(sys.argv[1]);`.

Not changed: `S122_screen.py`'s second `sys.path` line and `S135_screen.py`'s put `tools/` first, not
`adocs/data/`, and an untracked file under `tools/` is S404's refusal; the `sys.path` lines the grep found in
`S109_ltc.sh`, `S151_ltc.sh` and late in `S368_bounds.py` are comments, recipes run by hand and not by the suite.
Nothing pins an edited script by hash. The tests that run them stayed green (`test_s105_pairs`, `test_s198_pairs`,
`test_s331_measure`, `test_s368_bounds`, `test_s380_causes`, `test_s380_stage`, `test_s380_stage_run`).

`tests/test_adocs_import_order.py`, a fast entry, holds the class: (1) every `adocs/data/` script
`tests/CMakeLists.txt` runs has `-I`; (2) each script the suite runs or imports there, its top level run under
`-I -B` in a sandbox holding a planted `adocs/data/json.py`, imports the standard library's `json` (the sandbox
first shows that a directory inserted first imports the plant); (3) the four shell scripts start `python3` with
`-I` and insert nothing first. Red first on the tree before the edits, 3 of 3, naming each hit above; green after,
1.1 s. Each hit was also shown importing the planted `json` as it stood and the standard library's after.

### (2) The flag rule, narrowed

The narrowing is taken. `tools/gate.sh` asks, after S404's refusal and before the suite, in both modes, S404's flag
question over the classes the trace found: `adocs/*.md`, `adocs/plan_todo/*.md`, `adocs/plan_current/*.md`, and at
the top of `adocs/data/` `*.py`, `*.sh`, `*.tsv`, `*.txt`, `*.pgn`, `*.json`, `*.cpp` and
`S219_aa_calibration.log`, as `:(glob)` and `:(literal)` pathspecs. A refusal names each path, its flag and why, and
the remedy, in its mode's words. Cases 41 and 68 are byte for byte as at `352292f` and pass: their flagged logs are
in no class. Narrowing does not leave the hole: every file the trace saw the suite read under `adocs/` is in a
class. What it leaves is a file kind the suite starts reading later outside the classes (a second log, say), which
is unasked until the list grows; the gate's comment and DEV_MANUAL say so.

Case 74, new, in the eighth sandbox: a file of each class flagged in turn (assume-unchanged and skip-worktree,
alternating), each edited, all at once, and a step file skip-worktree and absent, each refused by ref and under
`--message`; green each way with each class's file flagged at its index blob, and with files outside the classes
flagged and edited beside an untracked `adocs/data/json.py`. `352292f`'s gate reads 4 failures in it, the refused
rows passing to `GATE-DONE` both ways; S408's gate reads none.

### S405's items

- (S405-a) Case 71's row by ref with HEAD on `<ref>`'s parent: red on K01 cut into `352292f`'s gate and into
  S408's; green on S408's.
- (S405-b) Case 72's TERM row with stderr apart: red on K06 (both gates); green on S408's.
- (S405-c) Case 73's twice row states its bound in a comment and holds it: the deadline at 5 s or less. No tighter
  row in whole seconds: the probe reads `SECONDS`, so an answer between 3 and 4 s is read by K08's 4 s deadline
  in some phases of the clock and refused in others. K08 survives and is named as not cut in
  `S408_script_mutants.py`'s docstring.
- (S405-d) The guard plants `.c` and `.h` beside `.cpp` and `.hpp`: K24 passes `352292f`'s guard and is red on
  S408's (`test_1`).
- (S405-e) Both trap markers carry `|| true`. Case 72's INT row with the gate's stderr closed under a `bash -c`
  caller: red on `352292f`'s gate (the gate exits 1, the caller goes on), green on S408's (130, the caller stops).

Each case at `352292f` against the staged file, the part guards set aside: 69 cases the same, 71 to 73 rows added
and none changed, 74 new; case 70's text loses the eighth sandbox's teardown line, which now follows case 74.

### The parts

Measured at nice 10 beside 12 busy loops at nice 0, the `inputs` part read 59 to 60 s of its 60 at `352292f`
and 68 to 69 s with case 74, `tree` 33.5 to 35 s with 71's row, and `untracked` (65 to 67) once 49 s. So the gate
test has eleven parts, five new fast entries: `tree` (57 to 59, 63, 64), `links` (62, 71), `untracked` (65),
`strays` (66, 67), `inputs` (68, 70), `doctest` (69), `adocs` (74). Each part alone and `all` are green. No
`TIMEOUT` was raised. Times by `ctest -R` at nice 10, three runs each, in DEV_MANUAL's table: every part S408
touched or added at or under 24.9 s beside the loops. `base` and `standing`, which S408 did not change, time out
there, at `352292f` too: by hand `base` 102.5 to 105.0 s against `352292f`'s gate and 105.3 to 106.7 s against
S408's, `standing` 125.5 to 128.6 and 129.8 to 130.7 s.

### (3) No ordinary state refused

- Every worktree of the repository, 11, read only (`git ls-files -v`, `-t`, the rule's pathspecs, S404's, untracked
  under `adocs/`, with `GIT_OPTIONAL_LOCKS=0`): no flag anywhere, each index file's mtime unchanged.
- Ten ordinary states in a clone at `352292f`, both gates: HEAD by ref; a docs change staged and by ref, beside an
  untracked `adocs/data/S999_evidence.txt` and `adocs/data/json.py`; a step file and a fixture staged and by ref; a
  `src/` change with `No functional change` and with `Bench:`, staged and by ref. Each the same exit, output and
  calls from both gates, all `GATE-DONE`.
- By ref over 113 commits, S405's 106 and the 7 since, `GIT_ALLOW_PROTOCOL=file`: 113 of 113 the same from both
  gates, 103 `GATE-DONE`, 10 refused by both at `tools/ledger.py --rev HEAD^`. Again with `tests/doctest`
  checked out in the clone (cloned from the worktree's submodule at the gitlink, `ae7a135`, the same in all 113):
  113 of 113 the same, 103 `GATE-DONE`, the same 10 refused.

### (4) Mutants

`adocs/data/S408_script_mutants.py`, 376 cuts: S405's 344, read from its file with every anchor where S405 left
it but G249's, re-anchored on the marker's line as S408 left it; every earlier gate cut applied with S408's rule set
aside and put back, since the rule repeats the `[[ -z "$inputs_hidden" ]]` test and the remedy S404's G171, M07
and others anchor on (the first write refused G171's anchor, found twice); S408's G258 to G278 (the adocs rule:
the call, each class, adocs/ whole, `.md` at any depth, a warning, S404's words, the holder by ref, after the
suite; K01, K06, S405-e's defect back), P34 (K24), I01 to I10 (each import edit undone in a copy against the
import test). Run from a clone of the staged tree, four jobs, at nice 10, 2026-12-07 02:36 to 04:20, 104 minutes,
load 0.5 to 5.8; its test processes began with SIGQUIT alone ignored, INT and HUP reaching them (read from
`/proc/<pid>/status` before the run went on). **376 of 376 killed**: G258 to G269 and G271 to G275 by case 74
alone, G270 by 41, 68 and 74, G276 (K01) by 71, G277 (K06) and G278 (S405-e) by 72, P34 by the guard's test 1,
I01 and I02 by the import test's test 1, I03 to I07 by its test 2, I08 to I10 by its test 3, C01 to C04 by 70,
S400's G128 by 64 alone. Every row of S405's table, 344, red on the cases and tests it names. The run read 320 of
them: the script's reading of S405's table took only its G, L, C and P rows, so S404's fast check's F, M, R and W
rows went unread; fixed after the run to read them as S405's script read S404's, the 24 compared against the
run's rows (red on every case each names) and the header's count re-rendered from the run's recorded values, the
376 rows byte for byte. K08 is not cut, its bound stated (S405-c).

### TESTS and the gate

The TESTS rule in the worktree at nice 10 with `-j6`, `TMPDIR` under `.tuning/s408/` and `GIT_CEILING_DIRECTORIES`
there, 2026-12-07 04:31 to 04:46: `build` 93 of 93 fast tests passed (427 s), `build-tune` 93 of 93 (449 s),
`./clang-format.sh --check` exit 0. A first run at 04:24 failed one test, `test_plan_citation_freshness`: this
file cited lines (`file:line`), which DEC-135 refuses; the hits are now named by place. In it the gate parts read
4.1 to 8.9 s and `test_gate_script` 25.7 and 29.5 s. Before then, under `strace` with `TMPDIR` inside the worktree
and no ceiling, `test_fastchess_script` had failed (`dirty working tree`) and a git worktree,
`.ref-builds/352292f`, was created inside `chesso-s408` and registered in the main repository; with the ceiling it
passed in both builds. The worktree is left for the coordinator.

The real gate under `--message` on the staged tree with the commit draft, at nice 10, 2026-12-07 04:49 to 05:04: 93 of 93 in each build, then
`GATE-DONE 4586026 (no src/ change, no signature owed)`, exit 0. It ran before this sentence and the stamp's
were written; the same gate ran again over the tree with them, the same verdict (the hand-back's checks).

The second tier (DEC-141) does not apply: S408 touches neither `make_move`, `unmake_move`, the generator nor the
search, and adds no pruning, reduction or extension rule; no Debug self-play, sanitizer build or
`tools/gate_extra.sh` run was owed or made.
