id:         S376
goal:       the load census reads `S152-LOAD: STANDS` only for a census that covers the run it is read for, from its first game to its end and logged against that run's own process; a census that stops early or belongs to another run is refused
accepts:    (1) `adocs/data/S152_load_census.py read` takes the run's end and the run's process id and refuses (the verdict a reading stage treats as untestable, never `STANDS`) when the last block is more than the gap limit before that end, or when any block's `run` field names another process; (2) its self-test gains one case for each refusal, built as the finding built them (the claim's census cut after its first fifteen blocks; a census that ended before the launch), each seen failing first on today's script, and one case showing a covering census of the right run still stands; (3) `adocs/data/S152_reading.sh` and `adocs/data/S375_reading.sh` pass both values at every place they read a census, taken from the run's own files (the end from the marker's time or `games.pgn`'s last write, the process id recorded by the stage that launches the run, written where the reading finds it) and never from an argument the operator types; (4) both real censuses of S152 (the claim's and the second control's) still read `S152-LOAD: STANDS` through the new check, with the figures the record holds, printed in the step file; (5) every existing self-test of the census and of the two reading scripts passes, `bash -n` is clean, and the fast suite is green in both builds; (6) `DEV_MANUAL.md` says what the census refuses
touches:    adocs/data/S152_load_census.py, adocs/data/S152_reading.sh, adocs/data/S375_reading.sh, tests (the census self-test's registration if it changes), DEV_MANUAL.md
excludes:   the census's thresholds (120 CPU-s in ten minutes, 240 an hour) and what counts as a foreign process; anything that reaches fastchess or a game; the watcher's four exits; re-reading S152's claim, which stands as read
decisions:  DEC-382, DEC-383, DEC-385, DEC-171
closes:     2026-12-03_claim-F02
blocks:     S375
paused_by:
author:     Opus 5.5 subagent, briefed by the coordinator (DEC-185)
done:

## Why

`adocs/audit/2026-12-03_claim.md`, finding F02: the pre-registration makes the census the only thing that decides
abort clause (4), and the census never checks that it spans the run. A watcher that dies while the run plays on, or
a wrong census path, reads `S152-LOAD: STANDS` over the part it saw. The finding reproduced both on the claim's own
files. Neither of S152's runs hit it: the reviewer checked both censuses by hand (full coverage, every gap 61 s or
less, every block against the recorded wrapper process).

**Reach (DEC-171).** It cannot move a game. It can let a run be read as standing with hours of its play untested
for load, and S375's reading reuses the census, so it lands before S375's first probe.

## For the implementer

The finding's suggested resolution is the starting point, not a specification: where the run's end and process id
come from is to be read from the scripts (`rating.sh` is exec'd by the stage, so the stage's `$$` is the run's).
The probe stage reads a census too; say whether it passes through the same check and why. A reading stage must not
be able to stand on a census it could not test: the refusal's wording and exit are the existing `Refused` path's.
