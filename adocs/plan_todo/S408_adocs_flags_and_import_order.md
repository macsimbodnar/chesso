id:         S408
goal:       the suite's reading of `adocs/` made safe from what git does not see, by S404's D-a ruling (options 4 and 5): the import class closed -- no script or test the suite runs takes a module from `adocs/data/` before the standard library -- and an index flag that hides an edit under `adocs/` refused in both modes; untracked files there still unasked
accepts:    (1) the import class: `adocs/data/S105_pairs.py` and `S198_pairs.py`, which `tests/CMakeLists.txt` runs without `-I`, run with `-I`, and every script or test the suite runs that puts `adocs/data/` (or its own directory there) on `sys.path` appends it rather than putting it first -- the list found by tool (a `grep` over `sys.path` in what the suite runs, each hit named in the step file), not from memory -- each shown first, red today, to import a planted `adocs/data/json.py` as `json`, then unable to; (2) the flags: a test first, red on today's gate, that an `adocs/` path assume-unchanged or skip-worktree and edited, or absent, passes both modes today, then refused in both modes before the suite by S404's reading, naming path, flag, why and the remedy; S350's case 41 holds a flagged log under `adocs/data/` passing (a sparse checkout's state, judged on V's own blob by ref) and S404's case 68 a flagged, edited `adocs/data/S999_runs.log` passing, so the step either narrows what it asks -- to the files the suite reads or imports there -- or changes those rows with a decision recorded, and says which and why; (3) no ordinary state refused: the main tree and every worktree, read only, and a by-ref sweep in S404's form, the same verdicts from both gates, with no network (`GIT_ALLOW_PROTOCOL=file`); (4) each new rule's mutants killed, in S404's script form, every earlier row still red on its cases; the TESTS gate in both builds and the format check green; `DEV_MANUAL.md`'s "Not asked, and why" follows; no `src/` change
touches:    tools/gate.sh, tests/test_gate_script.sh, tests/CMakeLists.txt, the scripts and tests the suite runs that put `adocs/data/` on `sys.path`, adocs/data/ (the mutant script and its table), DEV_MANUAL.md
excludes:   untracked files under `adocs/` (S404's D-a: a step in progress holds its evidence there untracked until the coordinator stages it, so asking would refuse its worktree's gate by ref); scripts under `adocs/data/` the suite does not run; `src/`
decisions:  DEC-171
closes:
paused_by:
author:
done:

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
