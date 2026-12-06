id:         S400
goal:       `tools/gate.sh` judges the tree a commit will hold: no file the build compiles escapes its tree check in either mode, no git index flag hides one, no probe of a binary can hang it, and a block's log path is read the same way in both modes
accepts:    (1) `tools/gate.sh --message` refuses an untracked `src/*.cpp` before the suite, as ref mode does since S350; reproduced first in `tests/test_gate_script.sh`: a staged commit that left a new source unadded goes green on the gate before this step. (2) An ignored file under `src/` that the glob compiles (`src/build-x.cpp`, which `.gitignore`'s `build-*` matches at any depth) is refused in both modes; reproduced first, green in both. (3) A path under `src/` marked skip-worktree or assume-unchanged whose working file is not its index blob is refused in both modes, or a recorded decision puts it out of reach; reproduced first, green in both. (4) The `uci` probe of `--build-parent`'s cached binary and `bench_of` end within a stated deadline on a binary that never answers, with a `GATE-FAILED` naming the binary, written without `timeout` (case 9 bans it: macOS has none); reproduced first with a stub that sleeps: the gate before this step does not return within the deadline. (5) A `Log |` line whose path is not canonical (`adocs/data/./x.log`, `adocs/data//x.log`) is judged the same in both modes, both refused or both read as the tracked file; reproduced first, green under `--message` and red by ref. (6) Every case red first on the gate before this step and green after, each new rule's mutants killed in `adocs/data/S350_script_mutants.py`'s form, and the ordinary path's output unchanged where the tree is clean: `--message` on one real commit, its calls and exit byte-identical and its output identical under S350's normalisation (make's `-j8` target order, ctest's timing column)
touches:    tools/gate.sh, tests/test_gate_script.sh, tests/CMakeLists.txt, DEV_MANUAL.md, adocs/data/S400_script_mutants.py, adocs/data/S400_script_mutants.txt, adocs/data/README.md, adocs/plan_todo/ (S403, S404 and S405, filed)
excludes:   `tools/gate_extra.sh`; the engine's `CMakeLists.txt` and `src/CMakeLists.txt` (whether the glob should become a list is not this step's)
decisions:  DEC-140, DEC-171
closes:
blocks:
paused_by:
author:     Opus 5.5 subagent, 2026-12-06, briefed by the coordinator
done:       2026-12-06 -- the suite green in both builds (81/81 each under `unshare`, none skipped, format check silent; `test_gate_script` 29.3 and 31.6 s, `test_gate_standing` 14.5 and 14.0 s, `test_gate_tree` 27.4 and 24.6 s of their 60 s under `ctest` at a one-minute load of 0.8 to 0.9, `test_gate_tree` at most 29.6 s under 12 busy loops); accept (1) and (2): in both modes, before the suite, `git ls-files --others --directory --no-empty-directory -- src/` must print nothing, so an unadded new source under `--message` and an ignored `src/build-x.cpp` either way are refused naming them, nothing called (cases 57, 58); accept (3): fixed in both modes, no decision needed -- every `src/` entry `git ls-files -s -v` tags `S`, `s` or `h` is read and refused when no regular file is there or `git hash-object` of it is not its index blob, naming path and flags; a flagged file that is its blob passes, and the remedy names one `git update-index` call per flag, since git applies only one of two given together (case 59); accept (4): `probe_of` runs the bench, a cached parent's `uci` and the parent's bench as a job of its own process group under `probe_deadline=60` (the Release `CHESSO_TEST_TIMEOUT`; bench 1.17 to 1.25 s native, portable and tune, `uci` 8 ms), whole-second `read -t` and `SECONDS`, no `timeout`; the group killed at the deadline, on output cut short and by the exit trap, `GATE-FAILED` naming the binary; the sandboxes replace the one line by 3 s and case 63 holds the production 60 as a golden, G123 and G124 separating the two; reproduced first with stubs sleeping 20 s, which 83ed040's gate waited out, and after it each refused in under 10 s with stub and child gone by PID (cases 60, 61, 64); accept (5): a `Log |` path with a `.`, `..` or empty component refused in both modes, the stricter reading, since none of the 48 `Log |` lines in `git log` is so spelt (case 62); accept (6): cases 57 to 64 in the third ctest entry `test_gate_tree`, red first, 54 failures on `83ed040`'s gate, every case among them, green after, cases 1 to 56 unchanged and `ok` on both gates, the audit test untouched and `ok`, an unknown part refused; 172 of 172 mutants killed (`adocs/data/S400_script_mutants.py`, S359's 132 with G38 and G39 re-cut, every S359 row and every row of the first round's table still red on its cases, G103 to G142; `S400_script_mutants.txt`); S400's fast check answered in a second round: its five surviving real cuts and its wording cut each red first, as the reviewer's own mutant, on a row added to case 58, 59, 60 or 62 and cut again as G137 to G142, its four equivalent cuts agreed in the table's header, `DEV_MANUAL.md` on stopping a gate (INT, TERM or HUP, never KILL) and on what meets the `src/` rule, `tools/gate.sh` unchanged; the ordinary path: `--message` by both gates with the real suites on `b5948dd` over its parent, calls byte-identical, exits 0, output identical under S350's normalisation, and stubbed on a documents-only, a `Bench:` and a `No functional change` change and by ref on HEAD, byte-identical raw; 63 commits by ref, `d6eaeb0..83ed040` and every `Log |` commit among them, the same exit and output from both gates, none newly refused; no ordinary `src/` state here refused; `DEV_MANUAL.md` changed (the gate section, the goldens table), `MANUAL.md` checked, unchanged; `adocs/data/README.md` rows for the two data files; `plan_prose_check.py` in its five modes and the bare run, and `tests/test_plan_citations.py`, green on the closed file; no second tier owed (no `make_move`, generator or search change); `src/` and `tools/gate_extra.sh` unchanged; found and not fixed, filed: S403 (the probe on the MacBook's bash 3.2, with the fast check's three readings), S404 (build inputs outside `src/`), S405 (a symlinked log, `GATE-FAILED: exited 0` after a signal, a child leaving the group, `stty tostop`, and the second fast check's two low survivors, the probe's start cached at the gate's first probe and the deadline doubled); the second fast check read fit to commit, six of its 38 cuts surviving, four of them equivalent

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

## Work

Done 2026-12-06 in the worktree `/home/max/ws/chesso-s400` (branch `s400`, at `83ed040`). Every command and its
output verbatim went to the checks file kept with the run under `.tuning/` (gitignored, the DATA rule); what it
shows is restated here. "The gate before this step" below is `git show 83ed040:tools/gate.sh`. `src/` is untouched.

**Accept (1) and (2): what git does not see under `src/`, in both modes** (`tools/gate.sh`, "WHAT GIT DOES NOT SEE
UNDER src/, IN BOTH MODES, S400"), after the by-ref tree check and before the standing and the suite. S350's
by-ref question `git ls-files --others --exclude-standard -- src/` is replaced, and now asked in both modes, by
`git ls-files --others --directory --no-empty-directory -- src/`: nothing is excluded, so `src/build-x.cpp`, which
`.gitignore`'s `build-*` matches at any depth, is named; a wholly untracked directory is named once by its name, an
empty one not at all. The refusal names the tree (`the staged tree` or the ref) and the remedy each mode has.
Reproduced first through the gate: case 57 (a staged edit of `src/a.cpp`, `src/new.cpp` never added) and case 58
(`src/build-x.cpp`, by ref and under `--message`; an ignored directory) pass the whole chain on the gate before
this step and are refused before the suite, nothing called, after it. An untracked file outside `src/` is still
not asked about.

**Accept (3): index flags under `src/`, fixed in both modes.** `git ls-files -z -s -v -- src/` tags an entry `S`
(skip-worktree), `h` (assume-unchanged) or `s` (both); each such entry is read, refused when no regular file is
there (`no such file`) or when `git hash-object` of it, the blob `git add` would write, is not its index blob (`not
its index blob`), naming the path and its flags. A flagged file that is its blob passes; a flagged link is refused,
since `hash-object` reads the file a link names. Sound in both modes, so no decision was needed: by ref the tree
check reads `git diff <ref>`, which trusts the flags, and in message mode the staged blob is what the commit holds,
so a flagged file that is not its blob is in either case a file the build reads and the commit does not hold. An
unmerged entry cannot be flagged (`git update-index` refuses, "Unable to mark file"), so `m` is not a tag the rule
meets. Found on the way: one `git update-index` call applies one flag -- given `--no-skip-worktree
--no-assume-unchanged` it clears the assume-unchanged one alone (git 2.43.0) -- so the remedy names one call per
flag, and case 59 sets and clears each flag with its own call and checks that none outlives its row. Case 59 is
red first on the gate before this step (assume-unchanged and edited, skip-worktree and absent, skip-worktree and
edited, both flags and edited, a flagged link untouched, each by ref and under `--message`), green after; a flagged
file equal to its blob passes both modes, a flagged and edited file outside `src/` passes `--message`.

**Accept (4): every run of a binary ends within a deadline** (`probe_of`, "EVERY RUN OF A BINARY ENDS WITHIN A
DEADLINE, S400"). The bench of `build/src/chesso`, the `uci` asked of a cached `--build-parent` binary and the
parent's bench run through it. The binary runs under `sh -c 'echo "<tag> pgid $$"; printf "<command>\nquit\n" |
<binary>'` as a background job of a subshell under `set -m`, so it leads a process group of its own and `sh` prints
the group's id before it starts anything; the subshell prints the exit status last, after a newline, on a line of
its own. The gate reads that output from fd 3 with whole-second `read -t`, the time left counted with `SECONDS`;
at the deadline, or when the output ends without the exit status, it kills the whole group (`kill -KILL --
-<pgid>`, the id refused unless it is a number above 1) and fails naming the binary: `did not end '<command>'
within the gate's <n> s deadline` or `stopped printing after <n> s ...`. The exit trap kills a group still recorded,
since a Ctrl-C reaches the gate's group and not the binary's. No `timeout`, `gtimeout` or `pgrep`; bash 3.2 forms
only (case 9 green). The deadline is `probe_deadline=60`: the `fast` label's per-test limit in a Release build
(`CHESSO_TEST_TIMEOUT`, `tests/CMakeLists.txt`). Measured with hyperfine at 03:01 at load 2.65 to 1.89, 10 runs
each: bench 1.197 +/- 0.028 s (1.173 to 1.245) native, 1.228 +/- 0.005 s portable (`build-portable`, made for this
in the worktree and removed after), 1.213 +/- 0.009 s tune; `uci` 7.8 to 8.4 ms over 30 runs; so 48 times the
slowest bench. Every binary the gate runs is Release: the cache check holds `build/` to it, `--build-parent` builds
Release and `fastchess.sh` caches Release builds. The tests shorten it with no second code path: each sandbox's gate
is a copy with the one `probe_deadline=` line replaced by 3 (the precondition asserts one line replaced), as cases
44 on replace `standing_start`, and case 63 holds the gate under test's line to the golden 60. G123 (the probe
reading a literal 60) dies on case 60 and G124 (the production line moved) on 63 alone: the pair that separates
them. Reproduced first: on the gate before this step, case 60's three hanging stubs (the bench; a cached parent's
`uci`; a parent answering `uci` and hanging on `bench`) each held it 20 s, the stub's own sleep, and case 64 (SIGINT
mid-probe) 20 s after the signal. After: each refused in under 10 s naming the binary, and the stub and its child,
looked up by PID with `ps -o stat= -p`, gone (a zombie counting as gone). Without the trap's kill (G128) case 64
finds both alive; without the group (G127) or killing `sh` alone (G126), case 60 does. Case 61: output cut short
before the exit status is refused at once, and a signature on an unterminated last line is still read, as the
plain pipeline read it.

**Accept (5): the log's spelling.** History first: `git log --format=%B 83ed040 | grep -E '^Log \|'` gives 48
lines over 47 paths, none with a `.`, `..` or empty component. So the stricter reading: the `Log |` path is refused
in both modes when it holds `/./`, `/../` or `//` (the shape fixes the `adocs/data/` start; a component at its
end, `x.log/` or `x/..`, names no file in either mode and each mode's own question refuses it). Case 62:
`adocs/data/./`, `adocs/data//` and `adocs/data/../data/` spellings of a tracked log, the precondition that message
mode's two questions find the file and `HEAD:<path>` does not; on the gate before this step each passes
`--message` and is red by ref, after it each is refused in both modes in the same words; the canonical spelling
passes both.

**Accept (6): red first.** The new part on the gate before this step: 30 failures, every case 57 to 64 among them,
the precondition included (no `probe_deadline` line to replace). Green after. Cases 1 to 56 unchanged -- the part
machinery admits `tree` and the guards over the old blocks moved from `!= standing` / `!= base` to `== all ||
== base` / `== standing`, which selects the same cases -- and `ok` on both gates; an unknown part still refused.
`tests/test_audit_gate_script.sh` untouched and `ok`. A third `fast` ctest entry, `test_gate_tree`.

**Mutants: 166 of 166 killed** (`adocs/data/S400_script_mutants.py`, `S400_script_mutants.txt`, 04:14 to 04:35,
six jobs under `nice`, inputs' sha256 checked unchanged after). S359's 132 loaded from its file, every anchor
where S359 left it but G38 and G39, re-cut under the same names at the lines S400 moved the untracked check to
(S359's script alone now stops at G38); S359's 30 ledger cuts unchanged. S400's 34: G103 to G119 the `src/` rule
-- among them the two cuts S350's table named as surviving it, `--exclude-standard` put back (G103) and the check
narrowed to `*.cpp` (G104), both killed by 58 -- G120 to G132 the deadline, G133 to G136 the log's spelling. Each
by the case written for it: G124, the production line moved, by 63 alone, and G123, the probe reading a literal
60, by 60; G128, the trap's kill gone, by 64 alone; G118, flags asked outside `src/`, by 59 and S350's case 41.
Every row of S359's table still red on every case and test it names. Before the run each of the 34 was checked
against the `tree` part alone, all red there. Not cut, the docstring says why: the guard on the group id `sh`
prints, the probe's first read and its tag, the id cleared after a run that ended, the drain after a kill.

**The ordinary path.** Both gates as untracked `tools/gate_old.sh` and `tools/gate_new.sh` copies in one scratch
clone, `cmake` and `ctest` behind PATH shims logging their argv, inside a private PID namespace,
`CLANG_FORMAT_MAJOR=22`. With the real suites: `b5948dd` (S369's H1, a DEC-220 block and `Bench: 4586026` over
`src/`) cherry-picked onto its parent, `--message` with its own message, both builds built beforehand: old and new
exit 0, `SPRT block checked: cand 97d86ff+951f59fc6b40 vs ref 97d86ff against adocs/data/S369_sprt.log, diff
adocs/data/S369_candidate.diff` and `GATE-DONE 4586026`, 436 and 449 s, 65 tests passed in each build; the four
calls byte-identical; the outputs 391 lines each, 173 differing raw, identical once make's `[ nn%] Built target`
lines are sorted per build without their percentages and ctest's timings (the column, `Total Test time`, the label
summary's `sec*proc`) masked. Suite stubbed, bench real (4586026), on `83ed040`: by ref on HEAD, and `--message`
over a documents-only, a `Bench: 4586026` and a `No functional change` change to `src/main.cpp`: each output
byte-identical raw, calls identical, exit 0. No line is added.

**The sweep by ref**, S359's method (a scratch clone, each commit detached with `83ed040`'s `tools/ledger.py` and a
stub `clang-format.sh` laid over it assume-unchanged, cmake and ctest stubbed, a binary printing the nearest
ancestor's `Bench:` total), both gates on 63 commits: `d6eaeb0..83ed040` with `d6eaeb0`, S359's five older
(`b5948dd`, `631bd6a`, `19bc864`, `00433ae`, `162777c`) and every commit with a `Log |` line in its message. All 63
exit 0 from both, output byte-identical: none newly refused.

**Ordinary working states.** `git status --short --ignored -- src/` prints nothing in the main tree and in the
worktrees `chesso-s373`, `chesso-s351` and `chesso-s126r` apart from their tracked edits, and no `src/` entry there
carries a flag; none would be refused.

**Documents.** `DEV_MANUAL.md`'s gate section: the order of checks, the `src/` rule in both modes and its remedies,
the deadline with its measurement and messages, the log's spelling, cases 57 to 64, the third ctest entry, the
mutant procedure on S400's script (S359's paragraph now says its script stops at G38). Each statement about a flag,
a default or a message traced to `gate.sh`. `MANUAL.md` checked, unchanged: the UCI surface is untouched and `bench`
is still asked as `bench` and `quit` on stdin. `adocs/data/README.md` has rows for the two data files.

**The gate.** Both gated builds 81/81 each inside `unshare --user --map-current-user --pid --fork --mount-proc`,
none skipped or not run, the format check silent, exit 0, 03:57 to 04:10 on 2026-12-06 (DEV_MANUAL's two configure
lines, then the command in `AGENTS.md`'s TESTS rule; `CLANG_FORMAT_MAJOR=22`), load 0.8 at either end.
`test_gate_script` 29.54 and 31.48 s, `test_gate_standing` 14.96 and 15.55 s, `test_gate_tree` 16.94 and 17.23 s,
`test_audit_gate_script` 2.52 and 2.54 s. `test_gate_script` was 20.2 to 29.3 s at S359: S400 adds about 25 ms to
every gate run (the two `git ls-files` calls 4 ms, the probe's `set -m` 5 ms, among it), 108 runs in the base part;
by hand, three interleaved readings each, 27.3 to 27.8 s on `83ed040`'s gate against 29.6 to 31.3 s on S400's.
About half its 60 s limit: the next cases belong in another part. No second tier owed: no `make_move`, generator
or search change. `src/` unchanged.

**Round two: S400's fast check.** Its report, its mutant script and this round's checks file stay with the run
under `.tuning/` (gitignored, the DATA rule); what they found is restated here and cut again as G137 to G142. The
gate code held; five real cuts of the reviewer's 32 and one wording cut survived every case. Test rows only, in
cases 58, 59, 60 and 62; `tools/gate.sh` unchanged, so the ordinary path above stands. Each row red first on the
reviewer's own mutant, written by the reviewer's script and run against the new `tree` part; that the first round's
cases missed it is the review's table, where each survives.
- F1, the deadline's two time rules. Case 60: `build/src/chesso` printing a line every 0.5 s for 20 s from a child
  it started, then its signature: refused at the deadline in under 10 s, stub and child gone by PID; red on R16 (the
  deadline restarted after every line: the gate held 20 s). And the suite's last call, the sandbox's
  `clang-format.sh`, sleeping 4 s past the 3 s deadline before an ordinary bench: `GATE-DONE` through the whole
  chain, the precondition that the gate ran longer than the deadline; red on R17 (`started=0`).
- F2, the `src/` rules beyond `*.cpp`. Case 58: an ignored `src/tmp.hpp` refused both ways, red on R03 (the strays
  filtered to `*.cpp` and directories). Case 59: a header `src/x.hpp`, committed with the link, assume-unchanged and
  edited, refused both ways, red on R10 (flags read on `*.cpp` only). No existing row's assertion changed.
- R07, the by-ref words. Case 58's header rows assert each mode's holder and remedy, and case 59 asserts on every
  refused row the holder, `HEAD` by ref and `the staged tree` under `--message`; red on R07 (7 failures).
- F3, the spelling past the first component. Case 62: S999's log again under `adocs/data/S999_runs/`, spelt
  `S999_runs/./`, `S999_runs//` and `S999_runs/../S999_runs/`, refused both ways in the same words, the canonical
  spelling passing both; red on R29 (6 failures).
- F4 and F6, `DEV_MANUAL.md` only: stop a gate with INT, TERM or HUP, whose exit trap kills the binary's group,
  since a KILL to the gate or its group runs no trap and leaves a hung binary running, where before S400 a group
  KILL took it; and what meets the `src/` rule in practice -- Finder's `.DS_Store`, an open editor's swap file, a
  tool's cache directory under `src/` -- with the remedy for each. The refusal already names each path
  and ends on its mode's remedy, so no code changed. The rule stays as built, every untracked file, the
  coordinator's ruling.
- F5 (bash 3.2, read only) and the `GATE-FAILED: exited 0` on a signal the reviewer saw on both gates go to the
  hand-back as proposed steps; neither is fixed here.

The new part on `83ed040`'s gate: 54 failures, every case among them (30 in the first round); the slow suite passes
there, as it must, since that gate has no deadline. Cases 1 to 56 and the header outside S400's block are
byte-identical to the first round (sha256 of the file without S400's header block and `tree` block equal), and
`base` and `standing` `ok`. The `tree` part by hand, one-minute load beside each: 20.7 to 21.1 s near idle (1.2 to
1.3, one core busy with another step's callgrind) and 28.9 to 29.6 s under 12 busy loops (5.4 rising to 10.8), far
inside its 60 s, so no fourth entry. No process left behind by PID after any run. Mutants: G137 to G142 are R03,
R10, R07, R16, R17 and R29 in this file's form; 172 of 172 killed in 24 minutes at six jobs, each new one by the
row written for it, every row of the first round's table and of S359's still red on the cases it names. The
reviewer's four equivalent cuts, R13, R14, R18 and R23, are agreed in the table's header, each with its reason.
Both gated builds 81/81 each inside `unshare`, none skipped or not run, the format check silent, exit 0, 05:59 to
06:12 (the script of the first round); `test_gate_tree` 27.4 and 24.6 s, `test_gate_standing` 14.5 and 14.0 s,
`test_gate_script` 29.3 and 31.6 s, at a one-minute load of about 0.9 and 0.8 just after each build's gate tests.
Alone under `ctest`, `test_gate_tree` read 26.8 and 28.2 s near idle (load 0.7) and 28.8 to 29.5 s under 12 busy
loops (0.6 rising to 9.5). Filed from the hand-back, ids the coordinator's: S403 (the `tree` part on the Mac's bash
3.2, with F5's three readings), S404 (the rule extended to the build inputs outside `src/`) and S405 (a symlinked
log, the marker after a signal, a child leaving the group, `stty tostop`), each filler under DEC-171.

**The second fast check** (over the second round, its report kept with the run under `.tuning/` like the first's):
fit to commit. Six of its 38 cuts survive, the first check's 32 again and six fresh ones aimed at the new rows: the
four equivalent ones, R13, R14, R18 and R23, whose reasons it accepted, and two low ones filed in S405 -- the
probe's start cached at the gate's first probe, and the deadline doubled, which case 60's 10 s allowance admits.
Text only after it: S403 checks the exit trap on bash 3.2 for TERM and HUP as well as INT, `DEV_MANUAL.md` says the
three were seen on bash 5.2, and the cache directory is a tool's under `src/`, not clangd's.
