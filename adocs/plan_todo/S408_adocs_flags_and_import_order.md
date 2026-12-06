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
