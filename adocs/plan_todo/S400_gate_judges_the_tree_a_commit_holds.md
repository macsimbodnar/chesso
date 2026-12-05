id:         S400
goal:       `tools/gate.sh` judges the tree a commit will hold: no file the build compiles escapes its tree check in either mode, no git index flag hides one, no probe of a binary can hang it, and a block's log path is read the same way in both modes
accepts:    (1) `tools/gate.sh --message` refuses an untracked `src/*.cpp` before the suite, as ref mode does since S350; reproduced first in `tests/test_gate_script.sh`: a staged commit that left a new source unadded goes green on the gate before this step. (2) An ignored file under `src/` that the glob compiles (`src/build-x.cpp`, which `.gitignore`'s `build-*` matches at any depth) is refused in both modes; reproduced first, green in both. (3) A path under `src/` marked skip-worktree or assume-unchanged whose working file is not its index blob is refused in both modes, or a recorded decision puts it out of reach; reproduced first, green in both. (4) The `uci` probe of `--build-parent`'s cached binary and `bench_of` end within a stated deadline on a binary that never answers, with a `GATE-FAILED` naming the binary, written without `timeout` (case 9 bans it: macOS has none); reproduced first with a stub that sleeps: the gate before this step does not return within the deadline. (5) A `Log |` line whose path is not canonical (`adocs/data/./x.log`, `adocs/data//x.log`) is judged the same in both modes, both refused or both read as the tracked file; reproduced first, green under `--message` and red by ref. (6) Every case red first on the gate before this step and green after, each new rule's mutants killed in `adocs/data/S350_script_mutants.py`'s form, and the ordinary path's output unchanged where the tree is clean: `--message` on one real commit, its calls and exit byte-identical and its output identical under S350's normalisation (make's `-j8` target order, ctest's timing column)
touches:    tools/gate.sh, tests/test_gate_script.sh, DEV_MANUAL.md
excludes:   `tools/gate_extra.sh`; the engine's `CMakeLists.txt` and `src/CMakeLists.txt` (whether the glob should become a list is not this step's)
decisions:  DEC-140, DEC-171
closes:
blocks:
paused_by:
author:
done:

## Why

Found by S350 (2026-12-05) and its fast check: what S350 does not fix in the gate's judgement of the tree it
benches. Filler under DEC-171: none of it reaches play, the UCI surface or a reported score. Each point says what
was observed and what was only read; this step reproduces every one through the gate before it fixes it.

- (a) **`--message` does not see an untracked source.** Read: message mode's tree test is `git diff --quiet ||
  fail "working tree has unstaged changes; ..."`, which lists no untracked file, and `src/CMakeLists.txt` takes
  `file(GLOB SRCS RELATIVE ${CMAKE_CURRENT_SOURCE_DIR} *.cpp)` without `CONFIGURE_DEPENDS`, so a configure run with
  the file present compiles it. A commit that forgot to `git add` a new source then passes the gate on a binary
  that holds it, and as committed it does not have the file: it does not link when a tracked file calls into it.
  Observed only by ref, before S350 (S350's reproduction (1), an untracked `src/extra.cpp`); not in message mode.
- (b) **An ignored source passes the untracked check.** Observed at git level, not through the gate: with the
  repository's `.gitignore`, `git check-ignore -v src/build-x.cpp` answers `.gitignore:2:build-*`, and
  `git ls-files --others --exclude-standard -- src/` over an untracked `src/build-x.cpp` and `src/plain.cpp` lists
  only `src/plain.cpp`. Read: the glob compiles both, so by ref the S350 check passes `src/build-x.cpp`, and
  message mode asks about neither.
- (c) **Both modes trust git's index flags.** Observed in S350's case 41 for a file under `adocs/data/`: marked
  assume-unchanged and edited, or skip-worktree and absent, it leaves `git diff --quiet HEAD --` clean. Read: both
  modes' tree tests are `git diff`, so the same flags on a path under `src/` hide an edit the build compiles. Not
  run under `src/`.
- (d) **A binary that hangs hangs the gate.** Read: `printf 'uci\nquit\n' | "$parent_binary"` in `--build-parent`'s
  cached branch and `bench_of`'s `printf 'bench\nquit\n' | "$1"` wait on the binary with no deadline. Case 9 of
  `tests/test_gate_script.sh` bans `timeout`, which macOS lacks, so the deadline is written by hand; AGENTS.md's
  WATCHERS rule gives one form. Not run.
- (e) **Ref mode is stricter than `--message` on a non-canonical log path.** Observed at git level, not through
  the gate: for a tracked `d/x.log`, `git cat-file -t HEAD:d/./x.log` and `HEAD:d//x.log` fail ("exists on disk,
  but not in 'HEAD'"), while `[[ -f ]]` holds and `git ls-files --error-unmatch` succeeds for both spellings. Read:
  the `Log |` shape, `adocs/data/[A-Za-z0-9._/-]+`, admits both, message mode checks with `[[ -f ]]` and `ls-files`
  and reads the file, and ref mode since S350 checks with `git cat-file -t "$ref:$log_path"` and reads the blob.
  So one message is green under `--message` and red by ref on the commit it makes.
