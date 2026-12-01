id:         S356
goal:       `fastchess.sh`'s identity check has the holes S349 closed in `rating.sh` closed too
accepts:    (1) `check_identity` refuses an empty stamp and one under 7 characters, where today its prefix test accepts both; (2) a side's `-dirty` is held to the stamp's own test, `git diff --quiet HEAD` as `cmake/build_info.cmake` writes it, in the tree that side was built from, either way, where today it keys on the `git add -A` reading, which counts untracked files the stamp does not; the working-tree mode's `candidate.diff` keeps its form (DEC-254); (3) a reference from before S212, which answers the bare `Chesso`, still plays with the run saying the check did not happen, as `specs.md` describes; (4) each refusal is a case in the script's own test, red first; (5) the fastchess command line is unchanged, shown by a diff on one committed pair and one working-tree pair, so DEC-143 owes no A/A; `DEV_MANUAL.md` follows; both gated builds green
touches:    fastchess.sh, tests/, DEV_MANUAL.md
excludes:   how a reference is built or cached; `rating.sh`, done by S349
decisions:  DEC-020, DEC-254, DEC-171, DEC-143
closes:
blocks:
paused_by:
author:
done:

## Why

Found by S349's implementer and its fast check, 2026-12-01: the two definitions of a dirty tree that S349 separated
in `rating.sh` are still one in `fastchess.sh`, and its prefix test accepts an empty or one-character stamp. No
build produces such a stamp today, and every recorded run's banner was read by hand, so this is filler under
DEC-171; it is the same class as DEC-020 and is closed before the next harness change rather than after.
