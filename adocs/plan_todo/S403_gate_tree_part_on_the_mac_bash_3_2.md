id:         S403
goal:       the gate's `tree` part run on the MacBook's bash 3.2 and recorded, S400's fast check's three readings of 3.2 checked there, and a red outcome fixed before the Mac's next gated commit
accepts:    (1) on the MacBook, with `/bin/bash`, bash 3.2, its `--version` recorded: `tests/test_gate_script.sh tools/gate.sh tree`, the same with `all`, and `tests/test_audit_gate_script.sh tools/gate.sh`, each output and exit recorded under `adocs/data/` and named in the step file; (2) the three readings S400's fast check made from 3.2's source and could not run (its F5), each settled by a run of its own there: (a) the terminal handed away -- the gate started as `tools/gate.sh &` from an interactive shell with stderr on the terminal, over a stub binary, and the terminal's foreground process group read after each probe, against the interactive shell's: whether 3.2's `wait_for` gives the terminal to the gate's group after the probe's `wait "$!"` in `probe_of`, where bash 5 guards that call; (b) the missed kill -- whether `set -m` inside `probe_of`'s process substitution gives the probed `sh` a group of its own (its pgid against its pid, read by `ps -o pid=,pgid=`), and whether the deadline's kill and the exit trap's kill reach a hung stub and its child, read by PID, as cases 60 and 64 ask, the trap checked for TERM and HUP as well as case 64's INT, each sent to a gate whose binary hangs, since `DEV_MANUAL.md` says bash runs the exit trap on all three and that was seen on bash 5.2 only; (c) the notice -- whether a `Killed: 9` job notice is printed on the deadline path; (3) what each outcome changes in `tools/gate.sh`, written before the run and applied after it: (a) seen -- the probe gives the terminal back or is started so that 3.2 does not take it, with a case that reads the foreground group under a pty; (b) seen -- the probe's group made by a form 3.2 has, or, failing one, `DEV_MANUAL.md` says that on the Mac a hung binary is refused at the deadline and left running, with a decision proposed; (c) seen -- the notice silenced, or named in `DEV_MANUAL.md` as noise; none seen and every part green -- recorded green, no change; (4) a red outcome, a failing case, a missed kill or a terminal taken, is fixed, by its own failing test first, before the Mac's next gated commit; (5) the TESTS gate in both builds and the format check green on the workstation, and the `tree` part green on the Mac after any change; `DEV_MANUAL.md` follows; no `src/` change
touches:    tools/gate.sh (only on a red outcome), tests/test_gate_script.sh, adocs/data/ (the Mac's record), DEV_MANUAL.md
excludes:   the workstation's bash; any gate rule beyond `probe_of` and the exit trap; installing another bash on the Mac
decisions:  DEC-171
closes:
paused_by:
author:
done:

## Why

S400 bounded every run of a binary with a probe written for bash 3.2, since macOS has no `timeout`, and it was
never run on 3.2: the workstation has no such binary. Its fast check read 3.2's source and found three risks it
could not run: the interactive shell's terminal taken by the gate's group after each probe when the gate runs in
the background with stderr on a terminal, a kill that misses if job control gives no group inside a process
substitution, and a `Killed: 9` notice. The first touches the owner's shell and not the verdict; the second leaves
a hung binary running with the verdict still right; the third is noise. Filler under DEC-171: none reaches play,
the UCI surface or a reported score.

## Order and price

After S400, in a day session on the MacBook, the owner's daytime machine; minutes of runs, no match.

## Amendment, 2026-12-06 (S404's second fast check, by the coordinator's ruling)

One item added; nothing above is changed.

- (6) The same session also runs the gate test's `inputs` part, `bash tests/test_gate_script.sh tools/gate.sh
  inputs`, with `/bin/bash` as in (1), its output and exit recorded under `adocs/data/` beside the others and named
  in the step file. (1)'s `all` run passes through the same cases; this names the part for two reasons: its bash
  3.2 forms (S404's cases 65 to 70 and the block of `tools/gate.sh` they drive), and case 70, the first reading of
  the root `.clang-format-ignore` on the Mac's clang-format, whose `--version` is recorded with the run
  (`clang-format.sh` requires the major `CLANG_FORMAT_MAJOR` names, 23 unset). A red precondition there -- a
  clang-format that does not read a `.clang-format-ignore` in an ancestor directory, or reads a `#` line as a
  pattern -- is recorded and brought back to the coordinator before the Mac's next gated commit, as (4) does for a
  red outcome.

## Amendment, 2026-12-06 (S405, by the coordinator's ruling)

One item added; nothing above is changed.

- (7) Since S405 the gate test's `tree` part no longer holds cases 60 and 61: they are the `probe` part's, and
  S405's cases 72 and 73 are a `stops` part's (two new fast entries). The same session also runs
  `bash tests/test_gate_script.sh tools/gate.sh probe` and `... stops` with `/bin/bash`, as in (1), each output
  and exit recorded under `adocs/data/` beside the others and named in the step file; (1)'s `all` run passes
  through the same cases. And it checks S405's traps on bash 3.2, each by a run of its own: (a) a trapped
  signal interrupts the probe's whole-second `read -t` -- case 64 sends INT to the gate's PID while a binary
  hangs, its gate's deadline 30 s, and the gate must end within 5 s; (b) the exit trap prints `GATE-FAILED:
  stopped by SIG<name>, exit <128+n>` and the gate's status is 128 + n -- case 72's rows, by group and by PID;
  (c) the re-raise, `trap - EXIT <sig>; kill -<sig> $$` inside the exit trap, makes the gate die of the signal,
  so a calling bash script stops after a Ctrl-C -- case 72's INT row; (d) the preconditions of cases 64 and 72,
  which read `trap -p INT` and `trap -p HUP` as `trap -- '' SIGINT` when the signal was ignored at the shell's
  entry: `nohup bash tests/test_gate_script.sh tools/gate.sh stops &` once, and the 72/INT and 72/HUP
  precondition lines must print; if 3.2 prints nothing for a signal ignored at entry, the preconditions are
  silent there, never wrong, and that is recorded. Seen on bash 5.2 on the workstation; 3.2's `read` builtin
  and trap handling were never run. A red outcome is brought back to the coordinator before the Mac's next
  gated commit, as (4) does.

## Amendment, 2026-12-07 (S408, by the coordinator's brief)

One item added; nothing above is changed.

- (8) Since S408 the gate test has eleven parts: `tree` keeps cases 57 to 59, 63 and 64; `links` runs 62 and 71;
  the eighth sandbox's cases are five parts, `untracked` 65, `strays` 66 and 67, `inputs` 68 and 70, `doctest` 69
  and `adocs` S408's 74 (five new fast entries). The same session runs `bash tests/test_gate_script.sh tools/gate.sh
  <part>` with `/bin/bash` for each of `links`, `untracked`, `strays`, `inputs`, `doctest` and `adocs`, as in (1),
  each output and exit recorded under `adocs/data/` beside the others and named in the step file; (1)'s `all` run
  passes through the same cases. And it checks S408's rows on bash 3.2, each by a run of its own: (a) case 71's row by ref with HEAD
  on the commit before `<ref>` (`git checkout --detach HEAD^` then `git read-tree --reset -u <ref>`), refused naming
  the link as `<ref>` holds it; (b) case 72's TERM row with the gate's stderr in a file apart from its stdout, the
  marker once there and not on stdout; (c) case 72's INT row with the gate's stderr closed (`2>&-`) under a
  `bash -c` caller: the gate dies of SIGINT, status 130, and the caller does not print its line -- 3.2's `echo`
  to a closed stderr, `|| true` and the re-raise together; (d) case 74's helpers, written in 3.2's forms but never
  run there: indexed arrays expanded as `"${read74[@]}"` under `set -u`, `local` naming several variables, `shift
  2`, `(( index % 2 == 1 ))`, the gate's `:(glob)` and `:(literal)` pathspecs to the Mac's git. And it runs
  `python3 -I -B tests/test_adocs_import_order.py .` with the Mac's `python3`, its version recorded: `-I` with `-c`
  leaving the current directory off `sys.path` there too. Seen on bash 5.2 and Python 3.12 on the workstation
  only. A red outcome is brought back to the coordinator before the Mac's next gated commit, as (4) does.

## Amendment, 2026-12-07 (S415, by the coordinator's brief)

One item added; nothing above is changed.

- (9) Since S415 the gate test has seventeen parts: cases 1 to 43 are four, `base` 1 to 8, 10 to 17, 21 to 28 and
  9, `sizes` 18 to 20, 29, 36 and 37, `numbers` 30 to 35 and `refs` 38 to 43; cases 44 to 56 are four, `standing`
  48, 45, 46, 49 and 50, `stamps` 44, `table` 47, 52, 54 and 55, `overrides` 51, 53 and 56 (six new fast entries).
  The same session runs `bash tests/test_gate_script.sh tools/gate.sh <part>` with `/bin/bash` for each of
  `base`, `sizes`, `numbers`, `refs`, `standing`, `stamps`, `table`, `overrides` and `adocs`, as in (1), each
  output and exit recorded under `adocs/data/` beside the others and named in the step file; (1)'s `all` run
  passes through the same cases but not through what only the parts run. And it checks on bash 3.2, each by a run
  of its own: (a) the history `stamps`, `table` and `overrides` rebuild before their cases -- case 45's V2 commit
  and, in `table` and `overrides`, case 46's C1 -- whose preconditions print `44-56 V2 precondition` or `47-56 C1
  precondition` when the history is not 45's or 46's: neither line may print, and each of those three parts must
  end with no failure; (b) case 74's rows by a second name in each class, written in 3.2's forms but never run
  there: `"${second74[@]}"` under `set -u`, `cmp -s` against a process substitution `<(git show ":<path>")`, a
  `case` over `git ls-files -v`'s `h <path>` and `S <path>`, and the gate's ten `:(glob)` classes matching each
  second name on the Mac's git, whose refusal must name all ten with their flags in git's order, by ref and under
  `--message`; (c) the guard that holds those rebuilds to cases 45 and 46 by text, run in every part of the sixth
  sandbox, written in 3.2's forms -- the test file read by itself line by line through `read -r`, leading blanks
  stripped by `${line%%[![:space:]]*}`, here-strings, `IFS='|' read`, an optional third argument read as
  `${3:-}` under `set -u` -- whose failure prints `the V2 replay` or `the C1 replay`: neither may print in
  `standing`, `stamps`, `table`, `overrides` or (1)'s `all`. Seen on bash 5.2 on the workstation only. A red
  outcome is brought back to the coordinator before the Mac's next gated commit, as (4) does.

## Amendment, 2026-12-09 (S416, by the coordinator's ruling)

One item added; nothing above is changed.

- (10) S416 put three test directories under `GIT_CEILING_DIRECTORIES` at their parent's physical path and asks
  git, before anything runs there, whether it finds a repository from them: case 8's sandbox and case 27's extract
  in `tests/test_fastchess_script.sh`, and the `Sandbox` root of `tests/test_mutation_check.py`. Neither file was
  run on macOS, where `TMPDIR` is the system's own. The same session runs `/bin/bash
  tests/test_fastchess_script.sh` and `python3 -B tests/test_mutation_check.py MutationCheckTest` there with
  `TMPDIR` as the Mac sets it, `echo "$TMPDIR"` recorded first, each output and exit recorded under `adocs/data/`
  beside the others and named in the step file. Read from them: that none of S416's three failures prints (`the
  sandbox is inside one`, `the extract the diff is applied in is inside a git checkout`, `the sandbox is inside a
  git checkout`), and case 30's verdict (`BARE_FEN=1: the args= are not -I`), which S416 found red on the
  workstation whenever `TMPDIR` is reached through a link, ends in a slash or holds a doubled one, and which S418
  is to fix: the tree's sha is recorded with the verdict, so the reading says which side of S418 it was taken on.
  S416's shell forms were written for 3.2 and never run there: `pwd -P` in a command substitution,
  `${GIT_CEILING_DIRECTORIES:+:$GIT_CEILING_DIRECTORIES}` under `set -u`, `export` inside `$( )`, `(($# > 1))`,
  `[[ "$x" == "found "* ]]` and `${x#found }`. A red outcome is brought back to the coordinator before the Mac's
  next gated commit, as (4) does.

## Amendment, 2026-12-10 (S418, by the coordinator's ruling)

One item added; nothing above is changed.

- (11) S418 made the fast suite independent of how its caller spells `TMPDIR` and of the git variables the caller
  exports, and added shell and CMake forms that were written for bash 3.2 and BSD tools and never run there:
  `unset $(git rev-parse --local-env-vars)` at the top of the test scripts that run git; `lexical_path` in
  `tests/test_gate_script.sh` (`${rest%%/*}`, `${rest#*/}`, `${out%/*}`, `[[ "$rest" == */* ]]`, a `case` arm of
  `"" | .`, `[[ "$1" == //* && "$1" != ///* ]]`); `$(cd "$relay_dir" && pwd -P)` and `${relay_top#/}` in
  `tests/test_fastchess_script.sh`; and in `tests/CMakeLists.txt` a configure-time `execute_process`, `foreach(...
  IN LISTS ...)` and `cmake -E env --unset=...` on four registrations. The same session runs the fast suite there
  three times and records each output and exit under `adocs/data/` beside the others: under the Mac's own
  `TMPDIR` (`echo "$TMPDIR"` recorded first; the repository's Mac logs print temporary paths under
  `/private/var/folders/`, so it may be reached through a link, and whether it ends in a slash was never read);
  under one holding a doubled slash; and with `GIT_DIR`, `GIT_WORK_TREE` and `GIT_INDEX_FILE` set, for that one
  command and not exported in the session, at a scratch repository made for it, whose refs, commit count and
  worktree list are read before and after. Read from them: the same verdicts in all three, case 30's verdict (item
  (10) reads it on whichever side of S418 the tree is), the scratch repository unchanged, and no `__pycache__/`
  under `tools/` or `adocs/data/` after a first run in a fresh clone. A red outcome is brought back to the
  coordinator before the Mac's next gated commit, as (4) does.

## Amendment, 2026-12-10 (S417, by the coordinator's ruling)

One item added; nothing above is changed.

- (12) Since S417 the gate test has twenty-one parts: `names`, `names2`, `names3` and `names4` run case 74's four
  rows by the names the checkout's index holds in the `adocs/` flag rule's classes (1028 on S417's tree), one for
  each mode and flag: `names` by ref with assume-unchanged, `names2` under `--message` with skip-worktree, `names3`
  by ref with skip-worktree, `names4` under `--message` with assume-unchanged. The same session runs `bash
  tests/test_gate_script.sh tools/gate.sh names` and likewise `names2`, `names3` and `names4` with `/bin/bash`, as
  in (1), each output, exit and time recorded under `adocs/data/` beside the others and named in the step file;
  none may print a `74/tree` line. The rows' new forms, written for bash 3.2, BSD tools and Apple's git and never
  run there, are checked by those four runs: `class74`'s `case` over `${1%/*}` and `${1##*/}`; `names74+=(...)`
  and `"${names74[@]}"` under `set -u`; `while IFS= read -r -d ''` over a file `git ls-files -z` wrote; `$'\n'`
  and `$'\t'` in patterns; a `case "$part" in` choosing the row; `printf '%s\0' ... | git update-index --<flag>
  -z --stdin`; `IFS='|' read -r how first <<< "$row"`; a `while` loop writing on fds 4 to 6 and one reading three
  files on fds 3 to 5; `git hash-object --stdin-paths`; `cmp -s` of two files; `tail -c +3`; `grep -qF -f <file>`
  whose pattern is one line of about 71 to 74 kB at 1028 names; `grep -c ''`; `cut -c 1-400`; and `git -c
  core.fsync=none`, a key git versions before 2.36 do not know (the Mac's git version recorded, and whether it
  warns). Each part's time
  is read against its 60 s limit there too, since the gate's share of it grows with the names. Seen on bash 5.2,
  GNU tools and git 2.43 on the workstation only. A red outcome is brought back to the coordinator before the
  Mac's next gated commit, as (4) does.
- (14) S422 made `test_tuner_gradient`'s five finite-difference cases take each column's difference row by row,
  `central_difference()`, and hold the mean of each case's squared residuals within 64 ulps of `error_range()`'s
  (`MEAN_ULPS`, one CHECK per case). It was read on the workstation only, GCC 13.3 and clang 22 on x86
  (`adocs/data/S422_tables.txt`). The same session reads the main entry in a Debug and a Release build on the
  MacBook, from the repository root, `clang++ --version` and the tree's sha recorded first:
  `cmake -S . -B .tuning/s422-mac-debug -DCMAKE_BUILD_TYPE=Debug && cmake --build .tuning/s422-mac-debug --target
  test_tuner_gradient -j8 && ctest --test-dir .tuning/s422-mac-debug -V -R '^test_tuner_gradient$' | grep -E
  'worst relative error|planted at|ERROR:|values:|test cases|assertions'`, then the same with
  `-DCMAKE_BUILD_TYPE=Release` and `.tuning/s422-mac-release`; each output and exit recorded under `adocs/data/`
  beside the others and named in the step file. Read from them: each case's worst and its column, the two `planted
  at` lines, and that no CHECK fails. The workstation's readings to set them beside, on S422's tree, in GCC Release
  (clang Release and Debug the same but the clamp case's 1.03333e-8; GCC Debug and portable in brackets): the
  gradient case 1.15992e-7 at 992 [1.15997e-7], the factor case 8.56078e-8 at 484 [the same], the clamp case
  1.03332e-8 at 913 [1.13106e-8 at 641], the group case 2.00678e-9 at 1222 [2.01502e-9], the planted lines about
  1e-5 in all five; on S126's landing they move with it. A finite-difference CHECK
  red is a recurrence on the 1e-6 and an owner's stop (DEC-371 (9)); a `mean_ulps` CHECK red names the build's two
  means and is not answered by a larger `MEAN_ULPS`. Either is brought back to the coordinator, with the case, the
  column and the numbers, before the Mac's next gated commit, as (4) does.
