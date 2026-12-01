id:         S349
goal:       `rating.sh` refuses to rate a binary that is not the commit it reports, as `fastchess.sh` has since S212
accepts:    (1) before any game `rating.sh` asks its snapshot of the candidate for `id name`, parses the sha as `fastchess.sh`'s `check_identity` does, and refuses, naming both, when it disagrees with `HEAD` or reads `-dirty` against a clean tree; the refusal is seen first on a planted stale binary and on a planted dirty one; (2) the dirty test is `fastchess.sh`'s form (S256), so a tree whose edits are all staged is dirty; (3) the banner's `candidate` line is what the binary answered, and the report and the PGN carry it: the engine's name in the PGN is no longer the literal `chesso` if the name can carry the sha without breaking `tools/ccrl_rating.py`'s and the report's readers, and if it cannot the step says why and where the sha is recorded instead; (4) `tests/test_rating_script.sh`'s case "the banner asks git for the candidate's commit" is replaced by cases for the refusals and the banner, the old behaviour's removal stated, not silently dropped (TESTS: deleting a case is recorded); (5) nothing about how games are played moves -- pairings, control, adjudication, book, concurrency -- shown by a diff of the fastchess command line before and after, so DEC-143 owes no A/A; (6) `DEV_MANUAL.md`'s rating section says what is refused; both gated builds green
touches:    rating.sh, tests/test_rating_script.sh, DEV_MANUAL.md
excludes:   building the candidate inside `rating.sh` (a decision of its own); any change to the anchors, the manifest or the solver
decisions:  DEC-020, DEC-068, DEC-143, DEC-171, DEC-366
closes:     2026-12-01_adversarial-F02
blocks:     S267
paused_by:
author:
done:

## Why

`adocs/audit/2026-12-01_adversarial.md`, F02, from the script's text. `rating.sh` plays whatever `build/src/chesso` is and prints git's `HEAD`
as the candidate: a build directory that lags the checkout is rated under the wrong commit, and nothing in the
report or the PGN can show it. S212 closed this class for `fastchess.sh` only (`2026-09-10_adversarial-F05`'s
closure was partial); DEC-020's +301 Elo is what the class costs when it fires. `rating.sh` produces the figure
the 3000 claim is read from, and DEC-366 reads it next: this step lands before S267's gauntlet plays. A defect
able to move a reported figure is not filler (DEC-171): it is fixed first.
