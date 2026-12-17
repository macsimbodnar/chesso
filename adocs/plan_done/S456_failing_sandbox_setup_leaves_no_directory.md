id:         S456
goal:       a fast test whose sandbox fails while it is being built leaves no directory in `TMPDIR`: `tests/test_mutation_check.py`'s `Sandbox` and `tests/test_ledger.py`'s `WorkingTreeDiff.setUp` remove their root when a git command fails before the test's cleanup is registered
accepts:    (1) a failing case first, observed red on the tree before the fix: with `TMPDIR` at an empty scratch directory and one git command of the sandbox's build made to fail by a means the test itself sets up (never the caller's configuration, which S420 keeps out; for instance a `PATH` whose first `git` is a stub that fails on `commit`), a run of `MutationCheckTest` and one of `WorkingTreeDiff` leave their `chesso-mutation-check.*` and `chesso-ledger-*` roots behind, counted; (2) after the fix the same runs fail as before and leave `TMPDIR` empty: `Sandbox` removes its root when its constructor raises, both where `MutationCheckTest.setUp` builds it and where a test builds one in a subtest, and `WorkingTreeDiff` registers its removal with `addCleanup` before its first git command, or removes the root itself when `setUp` raises; (3) every other `setUp` and `setUpClass` of the two files that makes a directory read for the same order, each named in this file as already safe or fixed by the same form; (4) no case relaxed, no `TIMEOUT` raised, no program edited (`tools/mutation_check.py`, `tools/ledger.py`); both gated builds green and `./clang-format.sh --check` clean; `DEV_MANUAL.md` and `MANUAL.md` checked
touches:    tests/test_mutation_check.py, tests/test_ledger.py
excludes:   `tools/mutation_check.py`, `tools/ledger.py` and every other program; the other fast tests' sandboxes, unless (3)'s reading finds the same order there, which becomes a step of its own; the mutant tables over `tests/test_ledger.py` (S359's to S417's), owed only if a case's text changes, which this step is meant not to do
decisions:  DEC-171, DEC-421
closes:     <!-- none: found by S420's implementer, 2026-12-10, not an audit -->
blocks:
paused_by:
author:     Opus 5.5 subagent, briefed by the coordinator: written 2026-12-17 on `b6db09e4` in `chesso-s456`
done:       2026-12-17 -- on `b6db09e4` with this tree (`chesso-s456`), Python 3.12.3, git 2.43.0: red first at the base, a `git` stub first on `PATH` failing on `commit`, `TMPDIR` empty before each run: `MutationCheckTest` 40 errors and 40 `chesso-mutation-check.*` roots left, `WorkingTreeDiff` 2 errors and 2 `chesso-ledger-*` roots, the subtest's own `Sandbox` 2 errors and 2 roots; then with this tree the same runs, the same error lines, `TMPDIR` empty in all three; without the stub `MutationCheckTest` 40 of 40, `MutantAnchorsTest` 4 of 4 and `tests/test_ledger.py` 81 of 81, each leaving `TMPDIR` empty; every other directory-making `setUp` and `setUpClass` of the two files read and named below, none changed; no case relaxed, no `TIMEOUT` changed, no program edited; the full suites are left to the landing gate: the landing commit is made only on a green `tools/gate.sh`, which runs TESTS in both builds and the format check on the tree it holds; no file under `src/` changes, so no bench and no `tools/search_bench.py`; the Debug self-play and `tools/mutation_check.py` not owed, no `make_move`, generator or search change and no pruning rule; S359's to S417's mutant tables not owed, no case's text changed; `DEV_MANUAL.md` and `MANUAL.md` checked, no change; no step filed

## Why

S420's implementer found it while turning the fast suite red on purpose (S420's step file, "(4) and (5)", the
paragraph "Outside the step"). With a global `core.hooksPath` at hooks that fail, and again with
`commit.gpgSign=true` and no key, every `git commit` in a sandbox failed, and each failing run left 40
`chesso-mutation-check.*` directories and 2 `chesso-ledger-*` directories in `TMPDIR`.

- **`tests/test_mutation_check.py`.** `Sandbox.__init__` makes its root by `tempfile.mkdtemp` and runs `git init`,
  `add`, `commit` and `worktree add` in it before it returns. `MutationCheckTest.setUp` registers
  `addCleanup(self.box.close)` only after `Sandbox()` returns, and the subtest that builds a `Sandbox` of its own
  does the same. A git failure inside the constructor leaves the root with nothing to remove it.
- **`tests/test_ledger.py`.** `WorkingTreeDiff.setUp` makes its repository by `tempfile.mkdtemp` and commits in it;
  its removal is in `tearDown`, which unittest does not run when `setUp` raises.

S420 keeps the caller's git configuration out of these sandboxes, so the two configurations that showed it no
longer reach them. A git failure in a sandbox's build still can: a full disk, a missing `git`, a git that refuses
the sandbox's path. Each leak is a few small directories; nothing reads them, and a later run does not fail because
of them.

## Class (BUGS as DEC-171 scopes it)

**A filler.** It is not reachable in ordinary play or on the UCI surface, and it moves no reported score, move or
line: it shows only when a fast test is already red, and what it leaves is scratch in `TMPDIR`. It goes behind the
next strength step, with the other test-side fillers.

## Work

2026-12-17 from 08:42, on `b6db09e4`, in the worktree `chesso-s456`. Two Python tests, run at `nice -n 10`, one at
a time; no compile and no ctest, the machine held by others. Neither class needs a built binary or the submodule:
`Sandbox` plants its own engine, `cmake` and `ctest` stubs, and `tests/test_ledger.py` runs `tools/ledger.py` with
`python3`. Outputs in the coordinator's `.tuning/coord/S456/out/`.

**The means of failure.** A `git` stub first on `PATH`, put there by the run's own environment and not by any git
configuration: it counts `commit` commands, lets the first `STUB_GIT_PASS` pass to `/usr/bin/git` and fails every
later one with exit 1. S420's form does not hold a `git` wrapper on `PATH`, as its stamp says, so the stub reaches
both sandboxes. With `STUB_GIT_PASS=0` every sandbox's first commit fails. With `STUB_GIT_PASS=1` and the one case
`test_a_test_that_did_not_run_is_no_kill_and_the_run_names_it`, the commit of `MutationCheckTest.setUp`'s sandbox
passes and each subtest's own `Sandbox()` fails: the second site accept (2) names.

**The red, at the base.** `TMPDIR` at a fresh empty directory each run; the roots counted after it.

| run | stub | result | commits seen | left in `TMPDIR` |
|---|---|---|---|---|
| `MutationCheckTest` | none | 40 of 40 | -- | 0 |
| `WorkingTreeDiff` | none | 2 of 2 | -- | 0 |
| `MutationCheckTest` | fail from 1 | `FAILED (errors=40)`, exit 1 | 40 | 40 `chesso-mutation-check.*` |
| `WorkingTreeDiff` | fail from 1 | `FAILED (errors=2)`, exit 1 | 2 | 2 `chesso-ledger-*` |
| the subtest case | fail from 2 | `FAILED (errors=2)`, exit 1 | 3 | 2 `chesso-mutation-check.*` |

The counts are S420's: 40 and 2 per failing run. The subtest's two are its subtests' roots; the root of
`setUp`'s sandbox went, because its `addCleanup` was registered.

**The change.** One form: the removal is in place before the first command that can raise, at the site that makes
the directory.

- `tests/test_mutation_check.py`: `Sandbox.__init__` makes the root, then calls `build()`, which holds the rest of
  the old constructor unchanged; on any exception it calls `close()` and raises again. A caller registers `close`
  only once the constructor returns, so the constructor removes the root itself. One edit covers both call sites,
  `MutationCheckTest.setUp` and the subtest. No call site changed.
- `tests/test_ledger.py`: `WorkingTreeDiff.setUp` registers `addCleanup(shutil.rmtree, self.repo)` on the line
  after `mkdtemp`, before `os.makedirs` and the first git command, and its `tearDown` goes. unittest runs the
  cleanups when `setUp` raises and does not run `tearDown`. This is the form `OverrideFromGitLog` and
  `LedgerAtRevision` already have. The removal is the same call as before (`shutil.rmtree`, errors not ignored);
  it now runs after the test as a cleanup instead of in `tearDown`.

**The green, with this tree**, the same five runs:

| run | stub | result | commits seen | left in `TMPDIR` |
|---|---|---|---|---|
| `MutationCheckTest` | none | 40 of 40 | -- | 0 |
| `WorkingTreeDiff` | none | 2 of 2 | -- | 0 |
| `MutationCheckTest` | fail from 1 | `FAILED (errors=40)`, exit 1 | 40 | 0 |
| `WorkingTreeDiff` | fail from 1 | `FAILED (errors=2)`, exit 1 | 2 | 0 |
| the subtest case | fail from 2 | `FAILED (errors=2)`, exit 1 | 3 | 0 |

"Fail as before": in each failing pair the `ERROR:` lines, the `CalledProcessError` lines, `Ran` and `FAILED`,
with the root's random name and the time masked, are identical between red and green (82, 6 and 6 lines). Also
green without the stub: `MutantAnchorsTest` 4 of 4 and the whole `tests/test_ledger.py` 81 of 81, each leaving
`TMPDIR` empty.

**(3) The other sites of the two files**, read for the same order:

| site | makes | verdict |
|---|---|---|
| `MutantAnchorsTest.setUpClass` | nothing: imports the tool | safe |
| `test_a_red_names_the_mutant_its_file_the_anchor_and_the_count` | `mkdtemp`, `addCleanup` next line | safe; a test |
| `LedgerFigures.setUpClass` | nothing: runs `tools/ledger.py` twice | safe |
| `OverrideFromGitLog.setUp` | `mkdtemp`, `addCleanup` on the next line, before `git init` | safe |
| `LedgerAtRevision.setUp` | `mkdtemp`, `addCleanup` on the next line, before the copies and git | safe |
| `LedgerOfThePendingCommit.setUp` | `LedgerAtRevision.setUp`, then `mkdtemp`, `addCleanup` next line | safe |
| `OverrideFile`'s `test_a_missing_file_is_refused` | `mkdtemp`, `addCleanup` on the next line | safe; a test |
| `OverrideFile.read` | a file, written and closed before `addCleanup(os.unlink, ...)` | outside (3): no directory |

None needed the form; none changed.

**Outside the step**, read only, not fixed and not filed: three other fast tests remove their directory in
`tearDown` after a `setUp` that can raise, with no git command in it. `tests/test_corpus_split.py` (`mkdtemp`,
then files written); `tests/test_audit_spsa_run_directory.py` and `tests/test_spsa_driver.py`
(`TemporaryDirectory`, whose finalizer removes it when the object is collected). `tests/test_spsa_driver.py`'s
`setUp` also sets `os.environ["PATH"]` and restores it only in `tearDown`, so a raise after that line would leave
the stub directory on `PATH` for the rest of that process.
