id:         S416
goal:       a test sandbox that claims to lie outside a git checkout proves it first, so a suite run whose `TMPDIR` lies inside a checkout no longer has `fastchess.sh` add a worktree to that checkout (found at S408, its fast check's Q8)
accepts:    (1) a test first, observed red on the tree the step starts on, in a scratch clone and never in a real checkout: with `TMPDIR` inside the clone, `tests/test_fastchess_script.sh`'s case 8 leaves a worktree registered in the clone under `.ref-builds/`, and after the fix leaves none; (2) the three sites that rest on the premise -- that case 8, "a run outside a git checkout"; the same file's dirty-working-tree case, where the saved diff is applied in a directory extracted by `git archive`; and the row of `tests/test_mutation_check.py` that expects "outside any git tree" -- each set `GIT_CEILING_DIRECTORIES` to the sandbox's parent and first assert that git finds no repository from the sandbox, failing by name when it does; every other sandbox under `tests/` that removes or lacks a `.git` is found by tool and listed in the step file, each fixed the same way or shown not to need it; (3) the fast suite run twice in a scratch clone, with `TMPDIR` inside the clone and outside it, gives the same verdicts, and `git worktree list` and `git status --porcelain --ignored` of the clone read the same before and after each; (4) `fastchess.sh` and `rating.sh` are not edited, so no A/A is owed (DEC-143); the TESTS gate in both builds and the format check green; `DEV_MANUAL.md` and `MANUAL.md` checked; no `src/` change
touches:    tests/test_fastchess_script.sh, tests/test_mutation_check.py, DEV_MANUAL.md
excludes:   any change to `fastchess.sh` or `rating.sh`: started in a directory inside a repository, git answers for that repository, which is git's rule and no defect of the harness
decisions:  DEC-143, DEC-171
closes:
paused_by:
author:
done:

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
