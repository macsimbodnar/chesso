id:         S418
goal:       the fast suite gives the same verdicts and leaves the same tree however its caller spells `TMPDIR` and whatever git variables the caller exports (found at S416: its first fast check's B5, N2 and N3, its second's F2)
accepts:    (1) red first, in a scratch clone: on the tree the step starts on, case 30 of `tests/test_fastchess_script.sh` fails with `TMPDIR` reached through a symbolic link, ending in a slash, or holding a doubled slash, `test_gate_refs` and `test_gate_probe` fail with it ending in a slash or holding a doubled one, and all three pass with it spelled plainly; the fast suite is then run whole under each of the four spellings and every test whose verdict differs between them is listed in the step file, the cause of each traced and stated as the test's comparison or the program under test; a cause in `fastchess.sh`, `rating.sh` or `tools/gate.sh` stops the step there and comes back to the coordinator; after the fix the four runs give the same verdicts, each listed test comparing a path as the program under test prints it with that path derived apart from the program, and no assertion loses a term: every cut of the program that a changed case was red on before is red on it after, shown by run; (2) red first, against a scratch repository and never a real one: with `GIT_DIR`, `GIT_WORK_TREE` and `GIT_INDEX_FILE` exported at it, a run of `tests/test_fastchess_script.sh` and one of `tests/test_mutation_check.py` write commits and worktrees into that repository; every fast test that runs git is found by tool and listed, and after the fix a run of the whole fast suite under those exports leaves the scratch repository's refs, worktree list, index and object count as they were and gives the verdicts of a run without them; (3) a first run of the fast suite in a fresh clone, in each build, leaves `git status --porcelain --ignored` of the clone as it was apart from the build directories, with no `__pycache__/` under `tools/`, `adocs/data/` or `tests/`; what holds that after the step is named, or the step file says plainly that nothing does; (4) `fastchess.sh`, `rating.sh` and `tools/gate.sh` are not edited, so no A/A is owed (DEC-143); the TESTS gate in both builds and the format check green; `DEV_MANUAL.md` and `MANUAL.md` checked; no `src/` change
touches:    tests/test_fastchess_script.sh, tests/test_gate_script.sh, tests/test_mutation_check.py, tests/CMakeLists.txt, DEV_MANUAL.md
excludes:   any change to `fastchess.sh`, `rating.sh` or `tools/gate.sh`; an assertion that compares a whole path today turned into a pattern; a relative `TMPDIR`, which these tests never supported; the build's own git calls under an exported `GIT_DIR`
decisions:  DEC-143, DEC-171
closes:
paused_by:
author:
done:

## Why

S416 ran the fast suite under conditions no step had tried, and its fast checks tried more. Three things came
out that are not S416's, each a way the suite depends on the environment of whoever starts it.

Case 30 of `tests/test_fastchess_script.sh` (`BARE_FEN=1`) fails whenever `TMPDIR` is not spelled canonically:
through a symbolic link, with a trailing slash, or with a doubled slash, each with `TMPDIR` outside any checkout, on
the tree before S416 as on the tree after it. The case looks for the reference binary under the sandbox's path as
`mktemp` returned it, and `fastchess.sh` prints that binary under `git rev-parse --show-toplevel`, the physical
path with single slashes. The script is right. The case compares two spellings of one directory. S416's second
fast check then ran the whole suite under a `TMPDIR` reached through a link and ending in a slash: 96 of 99, with
`test_gate_refs` (cases 40 and 43) and `test_gate_probe` (case 60) red beside case 30. Those two are red with a
trailing slash alone and with a doubled one, and green through a link, on the tree before S416 as after it. Case
60's failure names a path with the doubled slash `mktemp` made of it; whether the comparison or `tools/gate.sh`
is at fault there was not traced. This repository's Mac logs under `adocs/data/` print temporary paths under
`/private/var/folders/`, so the Mac's own `TMPDIR` may well be one of the failing spellings; that was not run,
and S403 reads it there by its fifth amendment.

An exported `GIT_DIR` takes the tests' git commands out of their sandboxes. S416's first fast check exported one
at a scratch repository: `tests/test_fastchess_script.sh` wrote 84 worktrees and 88 commits into it, and
`tests/test_mutation_check.py` wrote more before failing in its setup. A hook, `git bisect run` and `git rebase
--exec` run their command with some of those variables exported, so a suite started from one of them could do
this to the repository it was started in. `tests/test_build_info_freshness.sh` says so and has cleared them at
its top since S228; which other tests that run git do the same is for the step to find.

And a first run of the suite in a fresh clone writes `tools/__pycache__/` and `adocs/data/__pycache__/`, both
gitignored: `test_corpus_split` runs `python3` without `-B`, `test_s198_pairs` runs `python3 -I`, which does not
imply `-B`, and later tests add files to both. So a step's "the tree reads the same before and after the suite"
holds only on a clone the suite has already run in, which is how S416's accept (3) held.

Filler under DEC-171: none of this reaches play, the UCI surface or a reported score. It is placed before S417
because the first of the three may be a red suite on the owner's other machine.

## Order and price

After S416, before S417. Tests only. The fast suite whole about ten times in scratch clones (four spellings before
and after, the exports, the fresh clone in each build), some eight minutes each here; one compile window for the
TESTS gate; a fast check over the diff.
