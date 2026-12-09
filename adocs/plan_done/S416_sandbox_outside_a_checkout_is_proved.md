id:         S416
goal:       a test sandbox that claims to lie outside a git checkout proves it first, so a suite run whose `TMPDIR` lies inside a checkout no longer has `fastchess.sh` add a worktree to that checkout (found at S408, its fast check's Q8)
accepts:    (1) a test first, observed red on the tree the step starts on, in a scratch clone and never in a real checkout: with `TMPDIR` inside the clone, `tests/test_fastchess_script.sh`'s case 8 leaves a worktree registered in the clone under `.ref-builds/`, and after the fix leaves none; (2) the three sites that rest on the premise -- that case 8, "a run outside a git checkout"; the same file's dirty-working-tree case, where the saved diff is applied in a directory extracted by `git archive`; and the row of `tests/test_mutation_check.py` that expects "outside any git tree" -- each set `GIT_CEILING_DIRECTORIES` to the sandbox's parent and first assert that git finds no repository from the sandbox, failing by name when it does; every other sandbox under `tests/` that removes or lacks a `.git` is found by tool and listed in the step file, each fixed the same way or shown not to need it; (3) the fast suite run twice in a scratch clone, with `TMPDIR` inside the clone and outside it, gives the same verdicts, and `git worktree list` and `git status --porcelain --ignored` of the clone read the same before and after each; (4) `fastchess.sh` and `rating.sh` are not edited, so no A/A is owed (DEC-143); the TESTS gate in both builds and the format check green; `DEV_MANUAL.md` and `MANUAL.md` checked; no `src/` change
touches:    tests/test_fastchess_script.sh, tests/test_mutation_check.py, DEV_MANUAL.md
excludes:   any change to `fastchess.sh` or `rating.sh`: started in a directory inside a repository, git answers for that repository, which is git's rule and no defect of the harness
decisions:  DEC-143, DEC-171
closes:
paused_by:
author:     Opus 5.5 subagent, 2026-12-09, briefed by the coordinator (DEC-185)
done:       2026-12-09 13:39 CET, round five, by the subagent in /home/max/ws/chesso-s416 at `1015329`, staged, nothing committed; the coordinator gates and commits. (1) In a scratch clone with `TMPDIR` inside it: on the starting tree with the clone dirty, case 8 passed and left `.ref-builds/1015329` registered in the clone with an engine built there; so did round one's case 8 with only the run's `export` cut (the fast check's N1), and round two's under five cuts that change the environment after the question or hand the question its ceiling apart from the run (the second fast check's F1). (2) Each cut that deletes, empties or replaces case 8's export red by case 8's question, no worktree added; dropping only the word `export` green while a ceiling is inherited, since the run keeps it; the five F1 cuts red by the run's new last assertion, `SPRT-RUN-FAILED: exited 128`, each after the run had registered its worktree and built its engine: it detects, it does not prevent, and any run ending with status 128 outside the script's own `fail` passes it, as the four tried did (no commit, a `.git` file naming a missing directory, a repository refused for its owner, a `REF` git cannot resolve), none writing in what it found; case 27's and the row's cuts red by their own names; through a symlinked `TMPDIR` each cut red by its own name with case 30 red beside it; round three's files green inside and outside, with no inherited ceiling and with an inherited list holding an empty entry, and red by case 30 alone through a symlink, a trailing or a doubled slash, case 8's run ending `exited 128` in each; every other sandbox under `tests/` found by a grep (55 lines, 29 files) and by an strace of every fast test that sees a git process whatever its environment (starting tree: 15984 git processes, 45 climbing, all at the three sites; round two's final tree: 15959, none), listed above, none needing the fix; round four, in the clone: on the staged tree `acc3d05` before this stamp, `TMPDIR` inside, both files green and the five F1 cuts each red by the new message alone, and with `TMPDIR` outside both files green; before that tree was staged, on the same two test files, the four runs ending with status 128 in what they found green, none writing there. (3) The fast suite in the clone on tree `7c25840`, round three's staged tree then, after a warm-up run: 99 of 99 with `TMPDIR` inside and outside, the same verdicts test by test, the clone's `git worktree list` and `git status --porcelain --ignored` equal before and after each; not rerun since, comments, one failure message and words having changed. (4) `tools/gate.sh --message` with round four's draft on round four's staged tree `acc3d05`, one launch: 99 of 99 in both builds and the format check green within it, then `GATE-DONE 4586026 (no src/ change, no signature owed)`; round three's gate ran on `dd3a9eb`. Since `acc3d05` round five changed comments and words only: `DEV_MANUAL.md`'s sentence on the runs the last assertion passes and the draft's, case 8's comment, both `ceiling_above` comments, and this file; it ran no gate, the coordinator's gate running the whole suite in both builds on the final tree before the commit. Round five re-ran on its staged tree `2fbdeca` before this stamp, in a scratch clone with the staged diff applied: both test files whole, green with `TMPDIR` inside the clone and outside it, and `./clang-format.sh --check` green; on the final tree, the prose, citations, touches and gate checks, `test_plan_citations` and the S414 index check, all green; `fastchess.sh`, `rating.sh`, `tools/gate.sh` and `src/` unchanged, no A/A owed (DEC-143); `DEV_MANUAL.md` updated, `MANUAL.md` checked and unchanged. Found outside the step: a `TMPDIR` not spelled canonically turns case 30, `test_gate_refs` and `test_gate_probe` red; a fresh clone's first suite run writes `__pycache__/`; an exported `GIT_DIR` reaches past these tests.

## Why

On 2026-12-07 S408's implementer ran the fast suite under a trace with `TMPDIR` inside its worktree. Afterwards
that worktree held `.ref-builds/352292f`, a git worktree registered in the main repository, and
`test_fastchess_script` had failed in that run on `dirty working tree`. S408's fast check traced it. Case 8 of
`tests/test_fastchess_script.sh` makes a sandbox, removes its `.git` and runs `fastchess.sh` there to see the
terminal marker of a run outside a checkout. It never checks that the sandbox is outside one. Under a `TMPDIR`
inside a checkout, git's search climbs out of the sandbox and finds the enclosing repository; `fastchess.sh` then
builds its reference under that repository's `.ref-builds/` and adds a worktree there. The case still passes,
because the run fails later and prints its marker. The check showed the mechanism from an empty directory: `git
rev-parse --show-toplevel` printed the enclosing checkout, and failed once `GIT_CEILING_DIRECTORIES` was set. The
other two sites rest on the same unchecked premise.

The TESTS rule's precondition clause is what is broken: a test asserting what happens outside a checkout first
establishes that it is outside one. The reach is real here because steps' briefs put `TMPDIR` under `.tuning/`,
inside a checkout, so any such run can repeat it; until this step closes, a brief sets `GIT_CEILING_DIRECTORIES`
beside `TMPDIR`. Filler under DEC-171: nothing reaches play, the UCI surface or a reported score.

## Order and price

After S415, which holds the machine for its table. Tests only: one compile window and a fast check.

## Work

By the implementer, 2026-12-09, in the worktree `chesso-s416` at `1015329`; scratch under its `.tuning/s416/`. Five
rounds: the first handed back at 06:45; the second at 09:35, after the fast check read "not fit", which restructured
case 8 (the check's N1) and corrected the words below (its B1 to B5, N2 to N4); the third at 12:00, after the second
fast check read "not fit" on one wording defect, closed by one more assertion in case 8 and words (its F1), with its
F2 to F7 and F9; the fourth after the third fast check read "not fit" on one false sentence here (its R1), with its R2
to R7 and R10: words and one failure message; the fifth after the fourth fast check read "not fit" on one sentence
round four added to `DEV_MANUAL.md` (its B1), with its notes 1 to 6: words. Every run for accepts (1) to (3) ran in a
scratch clone of the worktree
(`git clone --no-hardlinks`, doctest from the main checkout's submodule, Release `build/`), with
`GIT_CEILING_DIRECTORIES` exported at `.tuning/s416`, above the clone; round two's trace put `TMPDIR` in a second
scratch clone beside it, dirty by one untracked file. From an empty directory under the clone's `.tuning/tmp_in`, `git
rev-parse --show-toplevel` printed the clone; from one under `.tuning/s416/tmp_out` it failed, not a git repository.
So `TMPDIR` inside the clone is the defect's condition, the clone standing for the enclosing checkout, and `tmp_out`
the clean one. Every run started with SIGHUP, SIGINT, SIGQUIT, SIGPIPE and SIGXFSZ at their defaults: a wrapper resets
them and execs the run, and each run recorded `SigIgn` 0. The main checkout's `git worktree list` read 10 lines before
and after every run.

### The fix

`tests/test_fastchess_script.sh` gains `ceiling_above`, which prints the ceiling a directory with no `.git` is used
under, and `repository_from`, which prints the git directory `git rev-parse --absolute-git-dir` finds from a
directory, or nothing: under the ceiling given as its second argument, or, given none, under the environment as
exported. Case 8 exports its sandbox's ceiling once, in one subshell, and asks `repository_from` there with no
ceiling, so git answers under the environment the script then runs under; the subshell prints what git found and does
not start the script, or runs it and prints its status. Outside it the case fails by name on the first, and otherwise
reaches its two existing assertions, their text unchanged. Round one gave the question and the run the ceiling
separately, and the fast check's cut deleting only the run's `export` left the case green with S408's incident
repeated; observed here too, (1) below. The shared export guarantees that deleting, emptying or replacing it reaches
the question and the run alike. It does not cover a change to the environment after the question -- later in the
subshell, in `run_sandbox`, or in `fastchess.sh` -- which the question cannot see: round two's comment said the two
"cannot differ", and five such cuts left the case green with the incident repeated (the second fast check's F1; (1)
below). So round three adds a third assertion after the two, on the run itself: the run must end `SPRT-RUN-FAILED:
exited 128`, or the case fails by its own name, `did not end 'SPRT-RUN-FAILED: exited 128', git's status when it finds
no repository; its git may have found one`. Round three's message named a found repository as the cause, which the
branch does not observe (the third fast check's R3). Outside every checkout the script's first git call,
`head_sha="$(git rev-parse --short HEAD)"`, finds no repository and git exits 128; `fastchess.sh` runs under `set -euo
pipefail`, so the shell exits with that status, and its EXIT trap, no `fail` having printed a marker, prints
`SPRT-RUN-FAILED: exited $status`. The line before it in `out.txt` is git's own `fatal: not a git repository (or any
of the parent directories): .git`, which says it more directly, but git translates it: under `LC_ALL=de_DE.UTF-8` it
printed `fatal: Kein Git-Repository (oder irgendeines der Elternverzeichnisse): .git` here, status 128 still. So the
case reads the status line. That assertion detects; it does not prevent. A run that saw a repository has done what it
did there before the case reads its last line, and under each of the five cuts the clone's worktree was still
registered and its engine built when the case went red. The question before the run prevents what it can see; the
assertion after it catches what the question cannot. Case 27 shows its `git archive` extract outside every checkout
under the extract's ceiling and gives the same ceiling to `git apply`. `tests/test_mutation_check.py` gains the same
`ceiling_above`; `Sandbox` keeps the root's ceiling and runs the tool under it in `run` and `spawn`, and
`test_the_header_names_where_the_mutant_list_was_read_from` fails by name through `Sandbox.repository_from` before its
first run when git finds a repository from the root. A tool run asks git about its list only when it reaches the
list's header line, after the fixture is validated: traced, on the final tree the file launches the tool 62 times (61
`run`, one `spawn`); 34 reach the header and ask, 32 about a list at the root and 2 about one in the sandbox's
repository, and 28 are refused before it and ask git nothing about the list. On the starting tree, where the row stops
at its first assertion, 60 launches, and all 32 that asked from the root climbed into the enclosing checkout and ran
`status` there. Every run takes the ceiling all the same: harmless where nothing asks about the list, and simpler than
choosing.

The ceiling is the directory's parent as its physical path (`pwd -P`, `os.path.realpath`), then the inherited
`GIT_CEILING_DIRECTORIES` if one is set. Git compares each ceiling with the directory it runs in, read with symlinks
resolved, and resolves a ceiling's own symlinks only in the entries before the list's first empty one. So either
property alone stops git: the normalized physical path, as `pwd -P` and `os.path.realpath` print it, in any position,
or any absolute path before the list's first empty entry. The parent here has both, first and the normalized physical
path.
Round two's words had it inverted, the physical path needed and first only harmless (the second fast check's F3).
Probed in round three from a directory reached through a symlink inside the clone, `<link>` the parent's path through
the link, `<real>` its physical path, `X` another directory: `<link>`, `<link>:`, `<link>:X`, `X:<link>` and
`<link>::X` stop git; `:<link>` and `X::<link>` find the clone; `<real>`, `:<real>`, `X::<real>`, `<real>::X` and
`X:<real>` stop it; an empty list or none finds the clone. Probed again in round four the same way (the third fast
check's R5), `<real with //>` being the physical path with one slash doubled inside it: after an empty entry a
physical path spelled with a doubled slash or a `.` component does not stop git, `:<real with //>`, `:<real>/.` and
`X::<real with //>` finding the clone, and one with a trailing slash does, `:<real>/` stopping it as `:<real>` does;
before any empty entry the same spellings stop it, `<real with //>`, `<real>/.`, `<real with //>::X` and
`X:<real with //>`. The tests depend on no ceiling the caller exports
(green with it unset), and the caller's is kept because it can only stop git sooner, never later.

### (1) Red first

The starting tree, the clone clean, `TMPDIR` inside, the whole fast suite under round one's git wrapper: 97 of 99.
`test_fastchess_script` failed on `dirty working tree: the saved diff does not rebuild the tracked change` (in a
directory inside a checkout `git apply` takes the diff's paths from the checkout's top, skips every one outside the
current directory, and exits 0; reproduced alone, `Skipped patch`); `test_mutation_check` failed the `list` row, whose
header read `list ... mutants.py clean`. Case 8 passed and left no worktree: on a clean checkout the A/A guard refuses
before the reference is built.

The starting tree, the clone dirtied by the step-file move as a step's worktree is, `TMPDIR` inside, the two files:
case 8 passed, the clone's `git worktree list` went from one line to two, the second `.ref-builds/1015329 (detached
HEAD)` with a real engine built in it, and `git status --porcelain --ignored` gained `!! .ref-builds/`: S408's
incident. Round one's test first, its three assertions with no ceiling, same condition: all three red by name and no
worktree added. Round one's shipped files, same condition: both green, the worktree list and the status unchanged.

Round one's files with the fast check's cut, the run's `export` deleted and the question kept, the clone dirty by the
copied files, `TMPDIR` inside: `test_fastchess_script.sh` exited 0, the clone's worktree list went from one line to
two, `.ref-builds/1015329`, with an engine of 3168376 bytes built in it. That is N1, and why case 8 now asks inside
the run's subshell.

Round three, round two's files with the second fast check's five cuts, the clone dirty by round two's staged diff,
`TMPDIR` inside: `GIT_CEILING_DIRECTORIES=` as a prefix on case 8's `run_sandbox`; `unset GIT_CEILING_DIRECTORIES`
before it; the same `unset` inside `run_sandbox`'s subshell after its `cd`, a shared helper far from case 8; the
export of `""` with the question handed its ceiling as a second argument; and the export deleted with the same. Each
left `test_fastchess_script.sh` exiting 0, the clone's worktree list going from one line to two, `.ref-builds/1015329`
with an engine of 3168376 bytes built in it, and `!! .ref-builds/` in its status.

### (2) The three sites, and every other sandbox

Case 8's cuts, on the final files, `TMPDIR` inside the clone: the `export` deleted, the `export` of `""`, the ceiling
variable set to the inherited value, and set to `""`. Each is red by case 8's own name, `the sandbox is inside one,
git finds <clone>/.git from <sandbox>; the run was not started`, and by nothing else; the clone's worktree list stays
one line and its status unchanged. With no ceiling inherited, the deleted `export` is red the same way. Dropping only
the word `export` loses nothing while the caller exports a ceiling, since bash keeps an exported variable exported on
assignment and the run has the parent's ceiling: green; with none inherited it is red by name. These, rerun on round
three's files, read the same. The five cuts of (1), on round three's files: each red by the new assertion's name and
by nothing else, and each still left `.ref-builds/1015329` registered in the clone with its engine built, as before
the assertion. Under them the run had found the clone and ended on its own check, `SPRT-RUN-FAILED: the
cand-1015329+<hex> says it was built from '<sha>', but this run labelled that side '1015329'`, exit 1, which the two
older assertions accept. Round four, on the staged tree `acc3d05` (before this stamp), the clone put on it by `git
apply --index` of the staged diff, `TMPDIR` inside: the five cuts each red by round four's message alone, each after
`.ref-builds/1015329` was registered in the clone with its engine built, the run ending on the same check of its own.
Kinds of cut still pass: any run that ends with status 128 outside the script's own `fail`. One was run in round
three: with `TMPDIR` inside a scratch clone of an empty repository, no commit yet, the prefix cut is green. The run,
without the ceiling, climbs to that repository, its first git call dies there with git's 128 (`fatal: Needed a single
revision`, shown by a copy printing case 8's `out.txt`), and the trap prints the same `SPRT-RUN-FAILED: exited 128`.
The run stopped at that call: the empty clone's worktree list, status and refs read the same after. The uncut file
under the same `TMPDIR` is green, its `out.txt` reading `not a git repository`: the ceiling holds there. Round four
ran the prefix cut, with a copy printing case 8's `out.txt`, on round four's test file in four such cases (the third
fast check's R2 and R4), the build clone at `1015329` with the worktree's diff applied before round four's tree was
staged, the test files the same as that tree's, each green with no `FAIL` line: `TMPDIR` inside that empty clone again
(`fatal: Needed a single revision`); inside a directory under the build clone's `.tuning/` whose `.git` file names a
missing directory (`fatal: not a git repository: <dir>/no-such-gitdir`); inside the build clone with
`GIT_TEST_ASSUME_DIFFERENT_OWNER=1` added on the cut's run, under which git refused the clone for its owner (`fatal:
detected dubious ownership in repository at '<clone>'`); and inside the build clone with the cut's run given `REF`
`no-such-ref`, its first `rev-parse`, of `HEAD`, answering from the clone and its second, of `REF`, dying (`fatal:
Needed a single revision`; the order read in `fastchess.sh`). Each ended `SPRT-RUN-FAILED: exited 128`. In each, what
the run could reach, the empty clone or the build clone with the run's `TMPDIR` left out, read the same just before
and just after the run: every file and directory by path, type, size and mtime, the worktree list, `status --porcelain
--ignored` and the refs. These runs had `GIT_OPTIONAL_LOCKS=0` exported for the whole batch, the runs under test
included; the fourth fast check repeated the four cases with it on the harness's calls only and read the same. The
uncut file in the empty clone is green again, `not a git repository`.

Case 27 and the row, round one's cuts, each site's ceiling replaced by the inherited value for the question and the
run both, `TMPDIR` inside: each red by its own name and nothing else, no worktree added. The fast check's run-only
cuts, the question keeping its ceiling, on the final files: case 27's `git apply` without the ceiling is caught by the
case's later assertion, `dirty working tree: the saved diff does not rebuild the tracked change`, alone. The row with
`run` and `spawn` without the ceiling is caught by the row's own regex, the header reading `list <root>/mutants.py
clean`, alone. Through a symlinked `TMPDIR` inside the clone, each of round one's three cuts was red by its own name,
with case 30 red beside it; case 30 fails there on the starting tree too (below).

Round three's files, both run whole: exit 0 with `TMPDIR` inside the clone, inside with no ceiling inherited, inside
with an inherited list holding an empty entry (`:<ceiling>`, no symlink), and outside the clone, as round two's were;
through a symlink inside the clone, and outside it through a symlink, with a trailing slash and with a doubled slash,
the mutation file exits 0 and `test_fastchess_script.sh` is red by case 30 alone. In six of them -- inside, outside,
and the four symlink and slash spellings -- a copy printing case 8's `out.txt` showed the same two lines, `fatal: not
a git repository (or any of the parent directories): .git` and `SPRT-RUN-FAILED: exited 128`. Both builds: the gate,
(4).

The search, by two tools. Static: `grep -nE 'mktemp|mkdtemp|TemporaryDirectory|NamedTemporaryFile|gettempdir|rm
-rf[^;]*\.git\b|rmtree\([^)]*\.git' tests/*.sh tests/*.py tests/*.cpp tests/*.hpp`, comments dropped: 55 lines in 29
files, on the starting tree and the final one alike; 17 of them are `TemporaryDirectory()` with the default prefix, in
`test_spsa_driver.py` (10), `test_s380_stage.py` (4), `test_plan_citations.py` (2) and `test_bare_fen_relay.py` (1).
Dynamic, in round two, by a means that does not depend on the environment: every fast test alone under `strace -f` on
`execve`, `getcwd`, `openat`, `chdir` and the fork calls, on the starting tree, with `TMPDIR` inside the canary clone,
a pass-through `git` first on `PATH` and a marker variable exported around the suite. A git process works where its
first `getcwd` puts it, moved by each `-C`; it climbed if it opened anything under the canary's `.git/`.

15984 git processes. By who started them and with what: 10365 by a test or the program it drives, with the caller's
environment, through `PATH`; 4302 with `PATH` replaced by a stub directory whose `git` links to the one on `PATH`, in
the 17 entries of `test_gate_script.sh` and in `test_rating_script.sh`; 23 with an environment built from nothing, by
`adocs/data/S358_archive_table.py --self-test`, which clears `os.environ` before its git calls; none by absolute path;
1294 by git itself, 2 of them children of S358's calls that inherited the empty environment, so all 25 of S358's git
processes ran without the caller's environment (23 it started, 2 git's own). Round one's wrapper, found only through
`PATH` and logging only while its variable was set, saw none of S358's 25 nor the rest of git's own; its count is
dropped here. By where they worked: 15899 under `TMPDIR`, of which 15830 opened a repository there, 24 opened none,
and 45 climbed into the canary, all at the three sites -- case 8's sandbox 12 (`fastchess.sh`'s `rev-parse` and `show`
calls, `add -A` into its scratch index, `write-tree`, `diff-tree`, `hash-object`, `worktree add`), case 27's extract 1
(`apply`), the mutation sandbox's root 32 (`rev-parse --show-toplevel`). 36 worked in the canary itself as their
consequence: 32 `status --porcelain` after the root's 32, and four on `worktree add`'s new worktree (its two children,
two `fastchess.sh` calls); a `cp` of the canary's index was the one other process to open it. The remaining 49 worked
in the clone's own tree, on purpose: `test_plan_citations` 19, `test_src_starts_no_process` 6, `test_s331_measure` 5,
six `test_gate_*` entries 15, and one each in `test_build_info_freshness`, `test_fastchess_script`,
`test_plan_touches` and `test_plan_citation_freshness`. The two scripts under `tests/` that ctest does not run, traced
alone the same way: `test_audit_fastchess_candidate.sh` 145 git processes, all under `TMPDIR` and in its own
repositories, none climbing; `test_audit_tuner_options.sh` none; both red on their own audit cases, as in round one.

Every hit, by what the trace showed:

- fixed, the three sites: `test_fastchess_script.sh`'s case 8 sandbox (`make_sandbox`, then its `.git` removed) and
  case 27's extract (`chesso-fastchess-apply.`); `test_mutation_check.py`'s `Sandbox` root (`chesso-mutation-check.`)
- a repository of their own, every git process working in them opening it: `test_fastchess_script.sh`'s `make_sandbox`
  in every other case; `test_audit_gate_script.sh`; `test_clang_format_script.sh`, both; `test_gate_script.sh`, all 17
  entries, where 3 to 8 processes in five entries opened no repository; `test_rating_script.sh`'s sandbox;
  `test_ledger.py`'s `chesso-ledger-`, `-override-` and `-rev-` directories (808 processes; its missing-file directory
  shares the first prefix); `test_src_starts_no_process.py`; `test_mutation_check.py`'s repository and worktree;
  `test_s380_stage.py`'s four default-prefix directories (5230 processes over its two entries, `checks` and `run`);
  `test_build_info_freshness.sh`, whose case 5 directory `plain` has no `.git` and since S228 sits under the test's
  own ceiling with its precondition checked (its 2 processes opened no repository);
  `test_audit_fastchess_candidate.sh`, not run by ctest. Outside `tests/`, the fast suite's self-tests that run git
  from a temporary directory do it in their own repositories, none climbing: `adocs/data/S358_archive_table.py`
  (default prefix, 25, under its own ceiling), `S380_causes.py` (default prefix, 708), `S379_census.py` (171),
  `S379_classify.py` (129) and `S379_oracle.py` (71)
- no `.git` and no git process working in them: `test_s331_measure.sh`, `test_datagen_exit.sh`,
  `test_s152_void_anchor.sh`, `test_datagen_repetition.sh`, `test_tuner_box.sh`, `test_make_book_tools.sh`,
  `test_gate_extra_script.sh`, `test_adocs_import_order.py`, `test_analyse_game.py`, `test_spsa_probe.py`,
  `test_sprt_tools.py` (2), `test_audit_spsa_run_directory.py`, `test_error_profile.py`, `test_corpus_split.py`,
  `test_spsa_driver.py`'s ten default-prefix directories and its `chesso-s364-` (the test runs no git at all),
  `test_bare_fen_relay.py`'s one (likewise), `test_plan_citations.py`'s two (its 19 git processes work in the clone),
  `test_mutation_check.py`'s `chesso-mutant-anchors.`, `test_ledger.py`'s `chesso-ledger-message-` and its
  `NamedTemporaryFile`, `test_fastchess_script.sh`'s `chesso-fastchess-aborting.` (a file);
  `test_audit_tuner_options.sh`, not run by ctest
- not a sandbox: `test_rating_script.sh`'s second hit, `mktemp` in its list of utilities

On the final tree the same trace: 99 of 99 passed; 15959 git processes in the same classes (23 started with an
environment built from nothing and 2 of git's own in it, S358's 25, 4302 under a replaced `PATH`, none by absolute
path, 1293 by git itself); 15910 under `TMPDIR`, and no process opened the canary's `.git/`; the canary's worktree
list and status read the same before and after. Case 8's question and the script's first `rev-parse` found no
repository from the sandbox, nor case 27's question and `git apply` from the extract.

### (3) The fast suite, `TMPDIR` inside and outside

Round three: the clone at the starting tree with round three's staged diff applied by `git apply --index` as staged
then (tree `7c25840`; after it this file's text changed, and in round four the comments of both test files, case 8's
new failure message and `DEV_MANUAL.md`'s words, and in round five comments and words again; not rerun since), so the
clone is dirty as the incident needs. A
warm-up run of the fast suite first, `TMPDIR` `.tuning/s416/tmp_w3`: 99 of 99. Then, at nice 10, `TMPDIR` the clone's
`.tuning/tmp_in`: 99 of 99; `TMPDIR` `.tuning/s416/tmp_out3`: 99 of 99, the verdicts the same test by test. Before and
after each, `git worktree list` of the clone one line, the clone alone, and `git status --porcelain --ignored` the
same: the step's staged paths, `adocs/data/__pycache__/`, `build/` and `tools/__pycache__/`; the `TMPDIR` listing the
same. The warm-up run, the clone fresh, had left the same status but for the two `__pycache__/` it wrote. Rounds one
and two read the same on their trees.

### (4) Gate and documents

`fastchess.sh`, `rating.sh`, `tools/gate.sh` and `src/` are not edited, so no A/A is owed (DEC-143) and no signature.
Round four, in the worktree, at nice 10 with SIGHUP, SIGINT, SIGQUIT, SIGPIPE and SIGXFSZ at their defaults,
`CLANG_FORMAT_MAJOR=22`: `tools/gate.sh --message` with round four's commit draft, on the staged tree `acc3d05` (the
stamp written after it), one launch, its session id read before anything else and watched to its marker. The gate runs
the TESTS rule's command itself: 99 of 99 in each build and the format check green, then `GATE-DONE 4586026 (no src/
change, no signature owed)`. No separate TESTS-gate launch this round. Round three's gate ran in the worktree the same
way on that round's staged tree `dd3a9eb`, its stamp written after it: the TESTS gate exactly as `AGENTS.md` states
it, then `tools/gate.sh --message` with that round's draft: TESTS 99 of 99 in each build and the format check green,
then `GATE-DONE 4586026 (no src/ change, no signature owed)`, one launch, its session id read before anything else and
watched to its marker. Round two's was three launches, only the third counting: my stop of the first, on the tree
before one docstring word and one count were corrected, reached its launching shell and not its session, so it ran
beside the second for 11 minutes on the same build directories. Its own log was green in both builds and ended
`RUN-DONE`, after which its wrapper read the second launch's log by name and printed `TESTS gate red` and
`RUN-FAILED`. The second passed its first build's suite, and I then killed it, taking it for the first. The third ran
alone. The second tier is not owed: no `make_move`, `unmake_move`, generator or search change.

`DEV_MANUAL.md`: the paragraph on `test_fastchess_script` says which two directories have no `.git`, how they are used
and why, that case 8 asks git in the subshell the script runs in, what that shared export reaches and what it does
not, the run's last assertion and the runs it passes, and what the climb did; the paragraph on
`test_mutation_check.py` says the same of the sandbox root, and which runs ask git about the list. `MANUAL.md`
checked: it names a checkout only for the engine's `id name` stamp, nothing these tests touch; no change. No test
added or removed: 99 fast tests in each build.

### Found outside the step

A `TMPDIR` not spelled canonically turns three fast tests red, each run with `TMPDIR` outside any checkout and the
ceiling intact, on the starting tree as on the final one. Case 30 (`BARE_FEN=1`) of `test_fastchess_script.sh` fails
through a symlink, with a trailing slash, or with a doubled slash, with `the args= are not -I, the relay snapshot and
each side's own binary`; spelled plainly it passes. The cause, shown by three diagnostic lines added after that
failure in a scratch copy: the case looks for `args=-I <snapshot> <sandbox>/.ref-builds/<ref>/build/src/chesso` with
`<sandbox>` spelled as `mktemp` returned it from `TMPDIR` (`<T>/` gives `<T>//chesso-fastchess-smoke.X`, a doubled
slash stays, a link stays the link), and the script prints the reference under `git rev-parse --show-toplevel`, which
printed the sandbox's physical path with single slashes. `test_gate_refs` and `test_gate_probe` fail with a trailing
slash and with a doubled slash, 10 `FAIL` lines between them -- `test_gate_refs` cases 40 (`a cache answering
[<answer>] was not refused naming the answer`, six answers) and 43 (`a cache naming a commit alike in seven digits was
not refused before its bench`, two), `test_gate_probe` case 60 (`uci` and `parent bench`: `a binary that never answers
was not refused naming [<T>//chesso-gate-smoke.X/repo7/.ref-builds/<sha>/build/src/chesso] and the deadline after the
suite`) -- and pass through a symlink and spelled plainly. Their cause is not sought here; a follow-up step takes it.
The whole fast suite under a symlink with a trailing slash was run by the second fast check, not here: those three
red, 96 of 99 passed. Not run on macOS.

A first run of the fast suite in a fresh clone writes `tools/__pycache__/` and `adocs/data/__pycache__/` (gitignored):
the trace on the starting tree, with every `__pycache__/` outside `build/` removed before it, shows the first writers,
`test_corpus_split` (`python3 tests/test_corpus_split.py`, no `-B`; `corpus_split`) and `test_s198_pairs` (`python3 -I
adocs/data/S198_pairs.py --self-test`; `-I` does not imply `-B`; `S024_pair_stats` and `S105_pairs`), and later tests
add files to both. So accept (3)'s "equal before and after" held on a warm clone in every round. Round three's clone
was fresh, and its warm-up run's status gained exactly those two, `!! adocs/data/__pycache__/` and `!!
tools/__pycache__/`.

An exported `GIT_DIR` reaches past these tests altogether, by the fast check against a scratch repository:
`test_fastchess_script.sh` failed 40 assertions and wrote 84 worktrees and 88 commits into the repository `GIT_DIR`
named, cases 1 to 7 before case 8's question, and case 8's own `make_sandbox` does too (`git init`, two commits,
`worktree add`; read, not run); `test_mutation_check.py` errored in `Sandbox()`'s setup before the row's question. Not
run here. `repository_from` prints such a repository, as its comment now says, but does not keep it out of either
file.
