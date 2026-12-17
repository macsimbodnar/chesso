id:         S456
goal:       a fast test whose sandbox fails while it is being built leaves no directory in `TMPDIR`: `tests/test_mutation_check.py`'s `Sandbox` and `tests/test_ledger.py`'s `WorkingTreeDiff.setUp` remove their root when a git command fails before the test's cleanup is registered
accepts:    (1) a failing case first, observed red on the tree before the fix: with `TMPDIR` at an empty scratch directory and one git command of the sandbox's build made to fail by a means the test itself sets up (never the caller's configuration, which S420 keeps out; for instance a `PATH` whose first `git` is a stub that fails on `commit`), a run of `MutationCheckTest` and one of `WorkingTreeDiff` leave their `chesso-mutation-check.*` and `chesso-ledger-*` roots behind, counted; (2) after the fix the same runs fail as before and leave `TMPDIR` empty: `Sandbox` removes its root when its constructor raises, both where `MutationCheckTest.setUp` builds it and where a test builds one in a subtest, and `WorkingTreeDiff` registers its removal with `addCleanup` before its first git command, or removes the root itself when `setUp` raises; (3) every other `setUp` and `setUpClass` of the two files that makes a directory read for the same order, each named in this file as already safe or fixed by the same form; (4) no case relaxed, no `TIMEOUT` raised, no program edited (`tools/mutation_check.py`, `tools/ledger.py`); both gated builds green and `./clang-format.sh --check` clean; `DEV_MANUAL.md` and `MANUAL.md` checked
touches:    tests/test_mutation_check.py, tests/test_ledger.py
excludes:   `tools/mutation_check.py`, `tools/ledger.py` and every other program; the other fast tests' sandboxes, unless (3)'s reading finds the same order there, which becomes a step of its own; the mutant tables over `tests/test_ledger.py` (S359's to S417's), owed only if a case's text changes, which this step is meant not to do
decisions:  DEC-171, DEC-421
closes:     <!-- none: found by S420's implementer, 2026-12-10, not an audit -->
blocks:
paused_by:
author:
done:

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
