id:         S403
goal:       the gate's `tree` part run on the MacBook's bash 3.2 and recorded, S400's fast check's three readings of 3.2 checked there, and a red outcome fixed before the Mac's next gated commit
accepts:    (1) on the MacBook, with `/bin/bash`, bash 3.2, its `--version` recorded: `tests/test_gate_script.sh tools/gate.sh tree`, the same with `all`, and `tests/test_audit_gate_script.sh tools/gate.sh`, each output and exit recorded under `adocs/data/` and named in the step file; (2) the three readings S400's fast check made from 3.2's source and could not run (its F5), each settled by a run of its own there: (a) the terminal handed away -- the gate started as `tools/gate.sh &` from an interactive shell with stderr on the terminal, over a stub binary, and the terminal's foreground process group read after each probe, against the interactive shell's: whether 3.2's `wait_for` gives the terminal to the gate's group after the probe's `wait "$!"` in `probe_of`, where bash 5 guards that call; (b) the missed kill -- whether `set -m` inside `probe_of`'s process substitution gives the probed `sh` a group of its own (its pgid against its pid, read by `ps -o pid=,pgid=`), and whether the deadline's kill and the exit trap's kill reach a hung stub and its child, read by PID, as cases 60 and 64 ask, the trap checked for TERM and HUP as well as case 64's INT, each sent to a gate whose binary hangs, since `DEV_MANUAL.md` says bash runs the exit trap on all three and that was seen on bash 5.2 only; (c) the notice -- whether a `Killed: 9` job notice is printed on the deadline path; (3) what each outcome changes in `tools/gate.sh`, written before the run and applied after it: (a) seen -- the probe gives the terminal back or is started so that 3.2 does not take it, with a case that reads the foreground group under a pty; (b) seen -- the probe's group made by a form 3.2 has, or, failing one, `DEV_MANUAL.md` says that on the Mac a hung binary is refused at the deadline and left running, with a decision proposed; (c) seen -- the notice silenced, or named in `DEV_MANUAL.md` as noise; none seen and every part green -- recorded green, no change; (4) a red outcome, a failing case, a missed kill or a terminal taken, is fixed, by its own failing test first, before the Mac's next gated commit; (5) the TESTS gate in both builds and the format check green on the workstation, and the `tree` part green on the Mac after any change; `DEV_MANUAL.md` follows; no `src/` change
touches:    tools/gate.sh (only on a red outcome), tests/test_gate_script.sh, adocs/data/ (the Mac's record), DEV_MANUAL.md
excludes:   the workstation's bash; any gate rule beyond `probe_of` and the exit trap; installing another bash on the Mac
decisions:  DEC-171
closes:
paused_by:
author:     Opus 5.5 subagent, 2026-12-10, on the MacBook, briefed by the coordinator (DEC-185)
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

## Pre-registration of (3), 2026-12-10 19:15 CET, written before (2a) to (2c) ran

By the implementer (Opus 5.5 subagent, on the MacBook, tree `c1f26a2`), before any run of (2a), (2b) or (2c);
nothing above is changed. How each reading is made, what counts as seen, and what each outcome changes in
`tools/gate.sh`. Nothing of it is applied in this session: the coordinator applies it after the readings, under
(4), each change preceded by its failing test, observed red on the Mac.

**The sandbox, for all three.** As the gate test's seventh: a scratch git repository outside every checkout, a
PATH of the gate test's linked utilities (`bash` among them, so the gate's `#!/usr/bin/env bash` is `/bin/bash`,
3.2.57) and stubs for `cmake`, `ctest` and `clang-format.sh`, the two caches, `c1f26a2`'s gate with its
`probe_deadline=` line alone replaced, and a stub `build/src/chesso`. Precondition: the clean root passes the
whole chain, `GATE-DONE 12345`.

**(2a) the terminal.** `/bin/bash -i` (no rc files) under a pty made by the Mac's `python3`, sitting at its
prompt, is typed `PATH=<stub> ./tools/gate.sh --build-parent &` over a commit claiming `No functional change`
with a cached parent that answers `uci` with its sha and benches, so the gate runs three probes: HEAD's bench,
the parent's `uci`, the parent's bench. Each stub sleeps 1 s first and writes `ps -o pid=,pgid=,tpgid=` of
itself at its start, which is after the previous probe's `wait`; the driver reads the same of the interactive
shell every 0.1 s throughout; after the marker it types `echo` and `ps` lines to the shell and reads whether
they answer. Then the same over a binary that hangs, deadline 3 s, for the deadline path. Preconditions: before
the gate, `tpgid` is the shell's pgid; the gate's pgid is its own PID and is not `tpgid`. **Seen**: any reading
from the first probe on in which `tpgid` is the gate's pgid, or any pgid but the shell's, or the shell not
answering or gone. **Not seen**: `tpgid` the shell's at every reading and the shell answering.
**Seen changes**: the probe no longer able to take the terminal. First form tried: the reading subshell's own
stderr taken off the terminal inside the process substitution, the binary's stderr handed on by another
descriptor so it stays the gate's, on the reading (unconfirmed, from bash's `jobs.c` as remembered) that a shell
without job control at its start uses its stderr as the terminal it hands over; if that does not hold under
the pty, the group made without `set -m` as in (b)'s change. With a new case in `tests/test_gate_script.sh`
that runs the gate in the background of an interactive shell under a pty (python3 `pty`, python3 being on the
stub PATH already) and reads `tpgid` against the shell's pgid after the gate ends: red on `c1f26a2`'s gate on
the Mac first, green after. On bash 5.2 it passes either way, the call guarded there, which its header says.

**(2b) the missed kill.** Three readings, the gate started from a `set -m` subshell as case 64 starts it, over
hang7's stub (records its PID and its 20 s sleep's): (i) the group: deadline 30 s, while the stub hangs, `ps
-o pid=,pgid=,ppid=` of the gate, the `sh` the probe starts, the stub and its sleep; (ii) the deadline's kill:
deadline 3 s, and after the gate's end each recorded PID read by `ps -o stat= -p` for up to 2 s, a zombie
counting as gone (gone7's rule); (iii) the exit trap's kill: deadline 30 s, INT, TERM and HUP each sent to the
gate's PID in a run of its own once both PIDs are recorded; the gate's status, its marker, its seconds from the
signal, and each PID as in (ii). **Seen**: the `sh`'s pgid not its own PID or equal to the gate's; any recorded
PID alive after its gate ended; or a (iii) run not ending within 5 s, 128 + n, with `GATE-FAILED: stopped by
SIG<name>, exit <128+n>`. **Seen changes**: cases 60 and 64 then read red in (7)'s `probe` and (1)'s `tree`
runs and are the failing tests, with TERM and HUP rows added to case 64 if only those miss. The group made by
another form 3.2 has, the first tried being `set -m` in the gate's own shell around the probe's `&` alone;
failing one, no change to the kill, and `DEV_MANUAL.md` says that on the Mac a hung binary is refused at the
deadline and left running, with a decision proposed.

**(2c) the notice.** The deadline run of (2b)(ii) with the gate's stdout and stderr in two files, and the
deadline run under the pty of (2a); each searched for `Killed`. **Seen**: the word in either. **Seen changes**:
the notice silenced where bash prints it, by (a)'s redirection of the reading subshell's stderr if it comes
from there and that keeps the binary's stderr the gate's; otherwise named as noise in `DEV_MANUAL.md`'s probe
paragraph, with the line it prints on the Mac.

**None seen, and every part (1), (6), (7), (8), (9) and (12) run is green**: recorded green, no change to
`tools/gate.sh`; `DEV_MANUAL.md`'s sentences that end "S403 checks bash 3.2" then name the Mac's reading. A
reading that cannot be made as written is recorded with the closest one, marked as such, and changes nothing
on its own account: the coordinator decides.

## Readings, 2026-12-10, on the MacBook

By the implementer (Opus 5.5 subagent), 19:12 to 20:50 CET, tree `c1f26a2` as pulled (`git fetch` failed in the
session, no SSH key), the step file's rename staged and these files untracked, nothing else changed. MacBook Air,
arm64, 10 cores, macOS 27.2.1, on battery (96 % to 92 %) until about 20:04, charging after, load average 1.3 to 2.9
of 10 before each run. `/bin/bash` 3.2.57(1)-release, the only bash on PATH, and `/bin/sh` is it; git 2.54.0 (Apple
Git-157), `core.fsync=none` read without a warning; `/usr/bin/python3` 3.9.6, Xcode's, the only python3; Homebrew
clang-format 23.1.7, `CLANG_FORMAT_MAJOR` unset; cmake and ctest 4.5.1; BSD grep 2.6.0-FreeBSD; `TMPDIR` is
`/var/folders/80/n1vbldrn2h997j2n25t95crw0000gn/T/`, through /var's link and ending in a slash. `build/` and
`build-tune/` were stale (1 Nov): rebuilt first, CMake re-ran in both, both green.

The data, each script beside its output, every command, output, exit and time there:

- `adocs/data/S403_readings.sh`, `adocs/data/S403_readings.txt`: (1), (6) to (10) and (12), each part and test run
  once with `/bin/bash` from the root, the versions at the top.
- `adocs/data/S403_probe.sh`, `adocs/data/S403_pty.py`, `adocs/data/S403_probe.txt`: (2a) to (2c), in a sandbox of
  the seventh's form, and (7d)'s `trap -p` read directly.
- `adocs/data/S403_diagnosis.sh`, `adocs/data/S403_diagnosis.txt`: the causes of R1 to R3 below, each shown by the
  smallest edit that turns its test green, in a throwaway clone; nothing applied here.
- `adocs/data/S403_signing.sh`, `adocs/data/S403_signing.txt`: S420's question, signed sandbox commits.
- `adocs/data/S403_suite.sh`, `adocs/data/S403_suite.txt`: (11), the fast suite three times, and the bytecode cache
  read after.
- `adocs/data/S403_probe_repeat.sh`, `adocs/data/S403_probe_repeat.txt`: the `probe` part ten times (R10).

**Each item.** Seconds are wall time of the direct run, against each ctest entry's 60 s.

- (1) `tree` green, 5.3 s. `all` red, exit 1, 173.4 s: seven FAIL lines, case 67's three (R1) and case 74's four
  rows by the tree's names (R2), nothing else. `tests/test_audit_gate_script.sh` green, 5.5 s.
- (2a) the terminal: **not seen**. In three sessions of an interactive `/bin/bash` under a pty, with the gate
  started there with `&` -- three probes, the deadline path, and the three probes with the gate's stderr in a file
  -- the terminal's foreground group was the shell's at every reading, each stub read it so at its start, and the
  shell answered a line typed after the marker: session 1, shell `96003 96003 96003` (pid pgid tpgid), gate `96008
  96008 96003`, the three stubs `96056 96054 96003`, `96092 96090 96003`, `96116 96114 96003`.
- (2b) the missed kill: **not seen**. The probed `sh` leads a group of its own, the stub and its sleep in it, the
  gate and the reading subshell in the gate's (`sh: 95284 95283 95284`, pid ppid pgid; `subshell: 95283 95238
  95238`; `gate: 95238 95237 95238`; `stub: 95286 95284 95284`; `sleep: 95288 95286 95284`). The deadline's kill
  reached the stub and its sleep, by PID, at 3.2 s; INT, TERM and HUP each sent to the gate's PID ended it in 0.04
  to 0.05 s, 130, 143 and 129, with `GATE-FAILED: stopped by SIG<name>, exit <128+n>`, both PIDs gone.
- (2c) the notice: **not seen**. No `Killed` on the deadline path, in the gate's stdout or stderr kept apart, from
  a plain or a `set -m` launcher, or on the terminal.
- (3) None of (a) to (c) seen, so the pre-registered branch is "no change to `tools/gate.sh`" for all three. The
  branch's second condition, every part green, does not hold: `strays`, `names` to `names4` and `all` are red, each
  by a test-side cause below and none in `probe_of` or the exit trap.
- (6) `inputs` green, 8.6 s: case 70 holds the root `.clang-format-ignore` with clang-format 23.1.7.
- (7) `probe` green, 22.6 s; `stops` green, 18.0 s. (a) case 64 (in `tree`) green, and the probe readings ended the
  gate 0.04 to 0.05 s after each signal; (b) case 72's rows green, and the probe's: 128 + n with the marker; (c)
  green: case 72's INT row's caller stopped, and the launcher's own job notices read `Interrupt: 2`, `Terminated:
  15`, `Hangup: 1`, a death by the signal. (d) `nohup /bin/bash tests/test_gate_script.sh tools/gate.sh stops &`
  from a script: exit 1, 73.9 s, seven FAIL lines, every INT and HUP row by name, TERM's rows green -- and
  **neither precondition line printed**: bash 3.2's `trap -p INT HUP` prints nothing in a shell started with both
  ignored, in a command substitution or not, while a `python3` started there reads both as `SIG_IGN`
  (`S403_probe.txt`). Silent there, never wrong, as the item allows; `DEV_MANUAL.md`'s "To check a shell, `trap -p
  INT HUP`" holds on bash 5.2 only.
- (8) `links` green, 10.9 s, case 71's row with HEAD elsewhere among it; `untracked` green, 6.4 s; `strays` red,
  9.0 s (R1); `inputs` above; `doctest` green, 8.9 s; `adocs` green, 8.8 s, case 74's helpers in 3.2's forms;
  `stops` above, case 72's stderr-apart and stderr-closed rows. `python3 -I -B tests/test_adocs_import_order.py .`
  green, 2.0 s, Python 3.9.6.
- (9) `base` 15.8 s, `sizes` 6.6, `numbers` 15.2, `refs` 9.5, `standing` 8.6, `stamps` 7.6, `table` 8.9,
  `overrides` 10.0, `adocs` 8.8: all green. (a) no `44-56 V2 precondition` or `47-56 C1 precondition` line in
  `stamps`, `table`, `overrides` or `all`; (b) `adocs` green; (c) no `the V2 replay` or `the C1 replay` line in
  `standing`, `stamps`, `table`, `overrides` or `all`.
- (10) `TMPDIR` recorded first. `/bin/bash tests/test_fastchess_script.sh` red, exit 1, 88.7 s, one FAIL: none of
  S416's three failures and not case 30's `BARE_FEN=1: the args= are not -I` -- S418's fix holds on the Mac's
  `TMPDIR`, through a link and ending in a slash, at `c1f26a2`, after S418 -- but the same `BARE_FEN=1` case red
  one check later (R3); and 88.7 s is past its ctest entry's 60 s (R4). `python3 -B tests/test_mutation_check.py
  MutationCheckTest` green, 46.7 s, `the sandbox is inside a git checkout` not printed.
- (12) `names`, `names2`, `names3`, `names4` each red, 14.3 to 14.4 s, one `74/tree` FAIL line each (R2). The gate
  refused each row naming all 1030 names with their flags (the per-name fallback found none missing); the test's
  check of the line is what failed. `git -c core.fsync=none` gave no warning on git 2.54.0.

**The red outcomes, R1 to R10, each brought back to the coordinator under (4), (6) and (12)'s clause.** None is in
`probe_of` or the exit trap, and none changes a verdict `tools/gate.sh` gives: in each the gate's own answer was
right where a case read it. But every one but R9 is a `fast` test red on the Mac, and R9 is the format check, so
the TESTS chain the gate runs is red on the Mac at `c1f26a2` and the Mac cannot pass a gated commit until they are
answered. Each cause was read from the code; R1 to R3 are shown by the edit that turns them green
(`S403_diagnosis.txt`), nothing applied.

- R1, `test_gate_strays`, case 67: `/usr/bin/python3` is Xcode's 3.9.6, whose `sys.pycache_prefix` is
  `~/Library/Caches/com.apple.python` unless `-E` or `-I` is given, so the stub's `python3 -c '... import helper,
  x'` writes its bytecode there and no `__pycache__/` beside the module: `67 precondition` fails, then the case's
  `echo notes` finds no `tests/__pycache__/` to write in and both `67/not-a-pyc` rows fail. With `import sys;
  sys.pycache_prefix = None;` first in the stub's line the part is green, 9.1 s.
- R2, `test_gate_names` to `test_gate_names4`, case 74's rows by the tree's names: BSD grep 2.6.0 answers `grep -qF
  -f <file>` with `grep: out of memory`, exit 2, for a pattern line over 65536 bytes (65536 matched, 65537 did not,
  read here), and the refusal line at 1030 names is about 75 kB. The gate refused each row naming every name with
  its flag (the fallback found none missing); the test's comparison failed. With the line compared whole, `grep -F
  "GATE-FAILED: an index flag hides" "$tmp/out.txt" | cmp -s - "$tmp/refusal74.txt"`, all four green, 12.5 to 12.9
  s each.
- R3, `test_fastchess_script`'s `BARE_FEN=1` case: BSD `wc -l < file` pads its count with blanks, so `[[ "$(wc -l <
  "$relay_dir/relay_calls")" != 4 ]]` holds at 4 and the case fails one check after case 30's. With `| tr -d ' '`,
  the file's form elsewhere, the test is green, 85.3 s.
- R4, `test_fastchess_script` takes 84.9 to 88.7 s run directly and times out at 60 s under ctest. 88 of its
  sandbox commits are GPG-signed here (S420), about 19 s of it: 65.9 s with signing off, still past 60 s.
- R5, `test_tuner_box`: `mapfile -t vec < <(...)` is bash 4; 3.2 prints `mapfile: command not found` and the test
  fails at once. The gate test's case 9 bans the form in `tools/gate.sh` only.
- R6, `test_s358_archive_table`, three of 149 checks: its fixtures' sizes are `st_blocks * 512`, and APFS gives a
  directory no blocks where ext4 gives 4 kB, so `emptyish` (three empty directories) and
  `sprt_s908_20260108_000000` fall under the self-test's 10000-byte line and land in the other section.
- R7, `test_s152_void_anchor`, 13 failures: GNU `sed -i 's/...' preflight.txt` in the test, which BSD sed reads as
  a suffix and a script (`extra characters at the end of p command`), and `S152_load_census.py`'s `log`, which
  reads `/proc/stat`.
- R8, `test_s380_causes`: `statistics.correlation` is Python 3.10's; 3.9.6 raises `AttributeError` in `cmd_zero`,
  four FAIL lines and a traceback.
- R9, not a test: `./clang-format.sh --check` is red with clang-format 23.1.7, the pin, on
  `src/data_structures.hpp` `tt_cluster_t`, whose one-member body 23 joins onto one line; the workstation checks
  with 22 (DEC-146).
- R10, `test_gate_probe`, once in the six suite directories: case 60's `uci` row in run own's `build-tune`, where
  the cached parent's stub recorded neither its call nor its PIDs before the sandbox's 3 s deadline. The gate's
  answer was right, `did not end 'uci' within the gate's 3 s deadline`; the stub had not reached its first line.
  Green in the other five, in the direct `probe` run, and in each of ten more runs of the part, 21.4 to 22.6 s
  (`S403_probe_repeat.sh`, `.txt`). Cause not read; a stall of over 3 s before the stub's first write is all the
  record shows. Noise for a real binary, whose deadline is 60 s; a flaky `fast` test on the Mac.
- Not red: `test_s380_stage` and `test_s380_stage_run` skip (77) by design here, no `/proc`.

**(11), the fast suite three times** (`S403_suite.txt`), serial, in `build/` and `build-tune/`, `TMPDIR` first read
as the Mac sets it, `/var/folders/80/n1vbldrn2h997j2n25t95crw0000gn/T/`. own: `build` 91 passed, 10 failed, 2
skipped, 607 s; `build-tune` 90, 11, 2, 625 s (R10 the eleventh). doubled, `TMPDIR` as
`/var//folders/80/n1vbldrn2h997j2n25t95crw0000gn/T/`: 91, 10, 2 in each, 605 and 602 s. gitvars, `GIT_DIR`,
`GIT_WORK_TREE` and `GIT_INDEX_FILE` on each ctest at a scratch repository of two commits, a branch, a tag and a
linked worktree, exported nowhere: 91, 10, 2 in each, 602 and 601 s. The ten failures are R1, R2 (four), R3 and R4
as one (`test_fastchess_script` times out at 60 s), R5, R6, R7 and R8, the same ten in all six; the verdicts agree
across the three runs but for R10. Case 30 cannot be read under ctest, the test killed at 60 s first; its direct
run is (10)'s. The scratch repository unchanged: refs, commit count, HEAD, worktree list, status, index and config
the same before and after. This checkout's HEAD (`c1f26a2`), refs and worktrees the same before and after the three
runs, its status changed only by these files. No `__pycache__/` under `tools/`, `tests/` or `adocs/data/` before
the first run or after any, and no new bytecode for this checkout in Apple's cache directory either, which on this
Mac is where a `python3` without `-B`, `-E` or `-I` would put it -- so the reading would catch a missing `-B` here.
Taken in this checkout, which held no `__pycache__/` before; **not in a fresh clone**, which would have cost a full
build of both directories and a fourth suite run: the closest reading, marked as such.

**Signing (S420's question, `S403_signing.txt`).** The global configuration's `commit.gpgsign true` reaches the
sandboxes: every sandbox commit is GPG-signed here, without a prompt. Ten commits take 1.99 s signed against 0.13 s
with `-c commit.gpgsign=false`, about 0.19 s a commit. The `probe` part signs 5 commits (21.1 s signed, 21.0 s with
a global configuration without signing); `test_fastchess_script` signs 88 (84.9 s against 65.9 s, 19 s of it). No
failure from signing; with gpg-agent asking for a passphrase every such test would stall.

**Not run, and why.** (4) and (5): the fixes and the workstation's gate are the coordinator's; nothing here applies
a fix. The `all` part and each ctest entry once, by the item's wording, and the three suite runs; no timing is
repeated but the `probe` part's (R10). No match, no `tools/gate_extra.sh`, no mutation table, no fit. The fresh
clone of (11), above. The machine was on battery until about 20:04 and charging after; load average 1.3 to 2.9 of
10 throughout, `opendirectoryd` the busiest process.

## After S440, 2026-12-11, by the coordinator

**The reds are closed by S440 and DEC-441, not here.** The owner ruled on 2026-12-11 (DEC-440) that the reds
are fixed first, as one step, and this record committed after. S440 closed R1 to R6 and R8 in the tests and
tools; R7 by the owner's ruling is a skip where there is no `/proc`; R9 by clang-format 22.1.8 on the Mac, run
with `CLANG_FORMAT_MAJOR=22` as the workstation does, with no change to the tree; R11, a red R8 had hidden, by an
explicit fork context in S379's oracle. R10 was not seen again in S440's suites, three runs of each build and
one in a fresh clone. `tools/gate.sh` is unchanged, as the pre-registration of (3) said for nothing seen.

**Accept (5), the Mac's half:** after S440's changes the `tree` part is green on the MacBook, exit 0 in 5.4 s,
and the fast suite 106 of 106 in both builds with three skips (`adocs/data/S440_suite.txt`).

**Item (11)'s fresh clone, taken now** (`adocs/data/S403_fresh_clone.sh`, `S403_fresh_clone.txt`): on S440's
tree, since on `c1f26a2` the suite was red here. One build and one run of the fast suite in a clone made for it:
106 of 106, the same three skips, 690.2 s, on battery; no `__pycache__/` and no `.pyc` in the clone outside
`build/` before or after, none under Apple's cache prefix for the clone's paths, and the clone's status clean.

**What the readings leave for other steps:** `trap -p INT HUP` prints nothing on bash 3.2 for a signal ignored
at the shell's entry, so `DEV_MANUAL.md`'s advice to check a shell that way holds on bash 5.2 only (not changed
here: put to the owner with the close); every sandbox commit of the fast tests is signed on this machine, about
0.19 s each (S420's subject); `test_ledger` reads 54.7 to 54.9 s of 60 here and `test_mutation_check` 46.7 to
47.3 s.

**Still owed, and why the stamp is not written:** accept (5)'s other half, the TESTS gate in both builds and
the format check green on the workstation, which the MacBook cannot give. It is the first gate run there after
the pull, and it is also the first reading of S440's forms on bash 5.2, GNU tools, ext4 and Python 3.12.

## Amendment, 2026-12-10 (S422, by the coordinator's ruling), placed here at the merge of 2026-12-11

One item, written on the workstation on 2026-12-10 after the MacBook had pulled `c1f26a2`: the session above did
not have it and took no reading of it. It stood after (12) in the workstation's copy of this file and is set
here unchanged, so that nothing above it moves. It is owed on the MacBook, on a tree that holds S422. No item
(13) stands in this file: the number is S420's, and S420's landing writes it.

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

## Accept (5) on the workstation, 2026-12-11

By the implementer (Opus 5.5 subagent, briefed by the coordinator, DEC-185), in a worktree of its own detached at
`1abe4024`, the tree after the merge `a841f010` that brought the MacBook's `aac4f667` (S440) onto the workstation's
line; the opening books copied in, `tests/doctest` checked out, `build/` and `build-tune/` configured in the
worktree with the Build section's two lines before the recorded run, which reads them as configured. The workstation: Linux, 12 cores, ext4 (GNU `stat -f` names its
magic `ext2/ext3`, `df -T` names it `ext4`), bash 5.2.21, Python 3.12.3, git 2.43.0, cmake and ctest 3.28.3, GCC
13.3.0, clang-format 22.1.8 with `CLANG_FORMAT_MAJOR=22`, GNU grep 3.11, GNU sed 4.9, `awk` the alternative
`/usr/bin/mawk`; `TMPDIR` and `PYTHONPYCACHEPREFIX` unset, `sys.pycache_prefix` None, `commit.gpgsign` unset.

The data: `adocs/data/S403_workstation.sh` and its output `adocs/data/S403_workstation.txt`, 21:02 to 21:21 CET,
load 0.6 to 1.4 of 12 before each command, every command at nice 10. The script was run twice, because one check
of the first run, the script's own check that the awk programs are the test's, compared the programs as the shell
evaluates them with the test file's quoted text and read "NOT in the test"; the check was changed to compare source
lines and the whole script run again. The first run's output is not kept in the tree. The record is the second run.

**What changed after the recorded run, and the record's one hand edit.** After the second run ended, `git diff
--cached --check` refused two trailing blanks in the record. Two edits were then made to the script, and none to
anything it runs: the line that prints each build directory's four CMakeCache entries joins them with `paste -sd ' '`
where it joined them with `tr '\n' ' '`, which left a blank at the line's end; and the configure command is built in
a variable and run as `${configure% }`, so `build/`'s, whose tune option is empty, does not end in a blank (that
path did not run in the recorded run, both directories being configured). In the record, the blank at the end of
its two CMakeCache lines -- `CHESSO_CHESS_PYTHON:FILEPATH=... CHESSO_TUNE:BOOL=OFF ... CMAKE_HOME_DIRECTORY:INTERNAL=...`
after `build_build` and the same with `CHESSO_TUNE:BOOL=ON` after `build_build-tune` -- was removed by hand, and
nothing else in the file was edited. Those two lines are byte for byte what the staged script prints: its
`grep ... | paste -sd ' '` line, run by hand over `build/CMakeCache.txt` and `build-tune/CMakeCache.txt`, compared
with bash's `==` against the record's two lines, read the same for both.

**Accept (5), the workstation's half: green.**

| command | exit | wall | reading |
|---|---|---|---|
| `cmake --build build -j8 && ctest --test-dir build -L fast --output-on-failure` | 0 | 521.9 s | 107 of 107 passed, none skipped |
| `cmake --build build-tune -j8 && ctest --test-dir build-tune -L fast --output-on-failure` | 0 | 456.4 s | 107 of 107 passed, none skipped |
| `./clang-format.sh --check` | 0 | 1.6 s | clang-format 22.1.8 |
| `bash tests/test_gate_script.sh tools/gate.sh tree` | 0 | 4.2 s | `ok`, SIGINT and SIGHUP at their defaults |

The slowest entries, in both builds: `test_s380_stage_run` 74.6 and 75.6 s (its limit is 300), then
`test_tuner_gradient_plants_threats` 39.9 and 40.4 s, `test_mate_carry`, `test_mate_breadth`, `test_gate_probe`
17.8 to 23.1 s. The entries S440 touched or split, `build` then `build-tune`, seconds: `test_fastchess_script` 5.4
and 2.3, `_builds` 6.5 and 2.8, `_sides` 8.2 and 3.1, `_bounds` 5.7 and 3.6; `test_gate_strays` 4.3 and 2.1;
`test_gate_names` to `names4` 3.4 to 7.3; `test_tuner_box` 0.04; `test_s358_archive_table` 0.29;
`test_s152_void_anchor` 1.25; `test_s380_causes` 10.3 and 9.2; `test_s380_stage` 7.6 and 8.3; `test_s379_oracle`
4.6 and 4.5; `test_ledger` 10.2 and 8.6. The coordinator's
gate on the merge, 2026-12-11 19:49 to 20:06, read 107 of 107 in each build with none skipped and the format check
0 (`GATE-DONE 4299093`); these readings agree with it.

**The five points of S440's "For the workstation to check first", each a reading:**

1. **The guard's two `awk` programs.** The machine's `awk` is mawk 1.3.4 20240123; BusyBox v1.36.1's awk is
   installed too, and `nawk` is mawk again; gawk and original-awk are not installed. Each program's source lines
   are in the test as written. Under mawk and BusyBox awk alike: the placement program prints nothing on the
   checkout and `case 23's after case 22's header` on a copy with case 22's line renamed 23; the registration
   program prints `refs) builds) sides) bounds)` on `tests/CMakeLists.txt` and the same with `extra)` on a copy
   with a fifth registration. The `)` is the field the program prints, the part followed by `add_test`'s closing
   parenthesis, which the test's `grep -c -x "<part>)"` expects. Each part directly, exit 0: `refs` 3.0 s,
   `builds` 4.0, `sides` 6.9, `bounds` 5.2, `all` 23.5, the last line naming its cases.
2. **The `names` parts' loop on bash 5.2.** `names` 8.4 s, `names2` 9.6, `names3` 7.6, `names4` 5.2, each exit 0
   and its last line `ok`, of 60. The index holds 1139 names in the classes here, against 1030 on the MacBook's
   `c1f26a2`. Case 74's refusal line, rebuilt from the index in the test's words, is 82605 bytes by ref with
   assume-unchanged, 79199 under `--message` with skip-worktree, 79188 by ref with skip-worktree and 82616 under
   `--message` with assume-unchanged, newline included. The test's read loop over an output holding the line read
   it held in 0.0072 s; over one where the line names one name more it read not held, in 0.0074 s. GNU grep's
   `-qF -f` over the same two files, for comparison: exit 0 and exit 1, 0.012 s each.
3. **`test_s358_archive_table` on ext4.** The self-test directly: `S358-SELF-TEST: 150 checks, 0 failures`,
   0.29 s. The fixture's two entries whose side of the 10000-byte line was the filesystem's, made on this
   filesystem (block size 4096) and read by the tool's own `disk_usage`: one empty directory 4096 bytes;
   `emptyish`, three empty directories under a fourth, 16384 bytes, which S440 moved to its own folder read at a
   line of -1, so its side holds whatever its blocks; `sprt_s908`'s directory and its 11000-byte file 16384 bytes,
   over the line, as S440 reasoned (12288 + 4096); the same directory with the 5500-byte file of the fixture before
   S440, 12288 bytes, over the line here only by the directory's 4096, which is the APFS failure S440 removed.
4. **`test_s380_causes`' C1a on Python 3.12.** The self-test directly: 0 failures, 10.4 s, its C1a check (`Fisher's
   interval on n - 3`) and `zero gives C1a, C1b, C2, C3a, C4b, C5c and C6 verdicts` ok. `S440_pearson.py` here,
   `statistics.correlation present`: it forms the three C1a stats from the recorded tables, printed to 0.1, as its
   header says, and not by `c1a()` from ordo's centres; each stat ends one line of `S380_zero.txt`, lines 323 to 325:
   `0.778 [0.236, 0.951]`, `0.601 [-0.412, 0.949]`, `0.913 [-0.394, 0.998]`. Its plain-sum formula is 0.0 apart from
   `pearson()` on all three pairs here; on the MacBook's 3.9.6 the first pair, S152 10+0.2 x S152 30+0.6, read
   1.1e-16 and the other two 0.0. **S440's question, answered by a direct reading:** on the same three pairs,
   `pearson()` against Python 3.12's `statistics.correlation` is at most 1.1e-16 apart, on S152 10+0.2 x S152
   30+0.6, and equal on the other two, so the hand-written Pearson stands in for the library's to the printed digits
   and far below.
5. **Case 67 with `PYTHONPYCACHEPREFIX` unset.** Unset in the session, read so at the record's top, and the part
   run under `env -u PYTHONPYCACHEPREFIX`: `strays` exit 0, 4.3 s, `ok`.

**And the three entries the MacBook skips run here.** `/proc/stat` is readable. `bash tests/test_s152_void_anchor.sh`
directly: exit 0, 1.3 s, 14 `ok` lines, no `FAIL`, no skip line; under ctest passed in both builds, so DEC-441's
guard passes through where `/proc` exists. `python3 -I -B tests/test_s380_stage.py checks`: exit 0, 7.8 s;
`... run`: exit 0, 75.6 s; both `0 failure(s)`, over `S380_causes.py` with S440's `pearson()` and `S379_oracle.py`
with its fork context; under ctest passed in both builds. No `__pycache__/` under `tools/`, `tests/` or
`adocs/data/` after the run.

**The documents.** `DEV_MANUAL.md` changes in four places. (1) The paragraph on `test_fastchess_script`'s four
parts gives the workstation's times beside the MacBook's, from the record above. (2) "The gate"'s sentence that
said INT, TERM and HUP each stop a gate with its binary "observed on bash 5.2, and S403 checks bash 3.2" now names
the MacBook's reading (`adocs/data/S403_probe.txt`): on bash 3.2.57 each of the three, sent to the gate's PID while
a stub binary hung, ended the gate in 0.04 to 0.05 s at 130, 143 and 129 with its marker, the stub and its child
gone, and none of the three risks S400's fast check read from 3.2's source was seen. (3) The sentence that ended
"the Mac's bash 3.2 is S403's", on case 72, now says the `stops` part, which runs case 72, read green on bash
3.2.57 (`adocs/data/S403_readings.txt`). (4) The advice to check a shell with `trap -p INT HUP`, and the sentence
on cases 64's and 72's preconditions that says `trap -p INT` then reads `trap -- '' SIGINT`, now say that this
holds on bash 5.2 and that the MacBook's bash 3.2.57, started with both signals ignored, printed nothing for either,
at top level and in `$( )`, while a `python3` started there read both `SIG_IGN` (`S403_probe.txt`, (7d)); so on
3.2 the check cannot tell, and those preconditions are silent there. (2) is what the pre-registration of (3) owes:
under "None seen" it asks that the sentences ending "S403 checks bash 3.2" name the Mac's reading. (3) and (4) are
owed under accept (5)'s "`DEV_MANUAL.md` follows". (4) is also the `trap -p` point that the coordinator's section
above put to the owner with the close; the coordinator ruled it a correction of a document to a recorded reading.
All three are written on the workstation from the tracked record. `MANUAL.md` was read for any sentence
naming the MacBook, bash 3.2, S403 or S440, or a UCI behaviour these readings touch: none, and no UCI surface
moved, so it needs nothing.

**Not read here, and why.** Nothing of the MacBook's bash 3.2 forms, which are the Mac's half; no fresh clone (the
worktree's first configure and build stand nearest); no repeat of a timing beyond the script's two runs; no
`tools/gate_extra.sh`, no match. `tools/gate.sh`, `src/` and every test unchanged.

**What S403 still owes:** item (14), `test_tuner_gradient` in a Debug and a Release build on the MacBook, on a tree
that holds S422 -- a MacBook reading the workstation cannot take; and item (13) once S420's landing writes it. The
`DEV_MANUAL.md` sentences the pre-registration and accept (5) owe are written in this commit. The `done:` stamp is
therefore not written.

## Amendment, 2026-12-11 (S420, by the coordinator's brief), placed after (14) at S420's landing

One item added, the (13) the amendment above leaves to S420's landing; it stands after (14) because (14) came in
at the merge. Nothing above is changed.

- (13) S420 gave every fast test that commits in a sandbox `GIT_CONFIG_GLOBAL=/dev/null` and
  `GIT_CONFIG_NOSYSTEM=1`: exported at the top of `tests/test_gate_script.sh`, `test_audit_gate_script.sh`,
  `test_fastchess_script.sh` (above its part table, so its four parts and `all` all run under it),
  `test_rating_script.sh` and `test_clang_format_script.sh`, set in `os.environ` in `tests/test_mutation_check.py`,
  `test_ledger.py` and `test_s380_stage.py` and at the start of the self-tests of `adocs/data/S379_census.py`,
  `S379_oracle.py`, `S379_classify.py` and `S380_causes.py`. It was read on the workstation only, bash 5.2, GNU
  tools and git 2.43. **Already read on the MacBook, before S420, by this step's session of 2026-12-10**
  (`adocs/data/S403_signing.txt`, `S403_readings.txt`): git 2.54.0 (Apple Git-157), so `GIT_CONFIG_GLOBAL`,
  which git's release notes for 2.32.0 introduce, is known to it; the global configuration sets
  `commit.gpgsign true` with `gpg.program` at Homebrew's gpg 2.5.24, and every sandbox commit of the fast tests
  was signed, without a prompt, about 0.19 s a commit (ten in 1.99 s against 0.13 s with `-c
  commit.gpgsign=false`), 5 in the gate test's `probe` part and 88 in `tests/test_fastchess_script.sh`; and (12)'s
  `git -c core.fsync=none` gave no warning there. S420 removed those three uses from case 74, so that form drops
  out of (12)'s list. **Still owed there, on a tree that holds S420**, the tree's sha recorded first: (a) the
  form holds on the Mac's git, read at the global scope alone (`--global`), so that the checkout's own
  configuration cannot answer for it: in a scratch directory under `.tuning/`, a file `g.cfg` holding `[user]
  name = FromGlobal`, `env GIT_CONFIG_GLOBAL=$PWD/g.cfg git config --global --show-origin --get user.name` prints
  `file:<that directory>/g.cfg`, a tab and `FromGlobal`, and exits 0 (the control), and `env
  GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 git config --global --show-origin --get user.name` prints
  nothing and exits 1; then `git config --global --get commit.gpgsign` with the owner's configuration as it is
  prints `true` and exits 0, and `env GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 git config --global --get
  commit.gpgsign` prints nothing and exits 1 (read so on the workstation's git 2.43 at S420's carry-over); (b) the signing gone: `adocs/data/S403_signing.sh`'s (b) readings again, `GIT_TRACE` counting the `gpg`
  git starts in the `probe` part and in the whole of `tests/test_fastchess_script.sh` (the script runs it with no
  part, which is `all`), none expected, where the session above counted 5 and 88; (c) the fast label in both builds with the owner's
  configuration as it is, the line `100% tests passed, ...` and the skips recorded (S440's three expected), and
  the times of the four `test_fastchess_*` entries, `test_ledger` and `test_mutation_check` set beside
  `adocs/data/S440_suite.txt`'s, and of `test_gate_names` to `test_gate_names4` beside (12)'s 14.3 to 14.4 s and
  S440's 12.1 to 12.3 s, read and not asserted; (d) whether `~/.config/git/attributes` or
  `~/.config/git/ignore` exists there, by listing and not by reading, since S420 does not hold them
  (`DEV_MANUAL.md`, "Nor does the caller's git configuration reach a sandbox"). The new shell is one line, `export
  GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1`, a form bash 3.2 has; no BSD tool is added. Each output and
  exit is recorded under `adocs/data/` beside the others and named in the step file. A red outcome, or a `gpg`
  start counted in (b), comes back to the coordinator before the Mac's next gated commit, as (4) does.

## Amendment, 2026-12-17 (S432, DEC-446 (1), by the coordinator), placed after S420's (13)

One item added for the next day session on the MacBook; nothing above is changed.

- (15) for S458's accept (1) (DEC-446 (1)): (13)(c)'s `test_ledger` time in each build, read inside the fast
  label as the gate runs it, with `pmset -g ps`'s power-source line beside each; every time at or below 54 s and
  S458 closes on the reading. The commit count is S458's, taken on the workstation.
