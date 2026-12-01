id:         S363
goal:       a match stopped under DEC-362 is resumed by the harness, with the binaries it started with and the same void checks as a first launch
accepts:    (1) the candidate's snapshot is kept in the run's own directory, which survives a boot, the reference is snapshotted beside it, and both sha256 are on the banner and in `preflight.txt`; the exit trap no longer deletes what a resume needs; (2) `RESUME=<outdir> ./fastchess.sh` checks DEC-362 (2) and (3) itself (same commit pair by the snapshots' digests, same kernel and governor, the machine's state as the first segment recorded it), calls `fastchess -config file=<outdir>/config.json`, and then runs the same forfeit census, crash void, DEC-363 bins and terminal marker over every segment as a first launch runs over one; a mismatch is refused by name; (3) a run stopped by SIGTERM in a test harness with stub engines is resumed to its marker and its pooled result equals the uninterrupted run's on a fixed seed, seen red first; (4) the `fastchess` command line of a first launch differs from today's in the engines' `cmd=` paths alone, shown by a diff, and the two paths' binaries are byte-equal to the ones today's script plays; on that showing no A/A is owed under DEC-143 (S349's precedent), and if the diff shows anything else the step stops and the coordinator rules; (5) `adocs/data/S126_sprt.sh` and `rating.sh` are read for the same hand procedure and either use the mode or say why not; `DEV_MANUAL.md` replaces the hand procedure; both gated builds green
touches:    fastchess.sh, tests/test_fastchess_script.sh, tests/CMakeLists.txt, DEV_MANUAL.md, adocs/data/S126_sprt.sh (a pointer only)
excludes:   resuming a gauntlet or a drift point, which restart from zero (DEC-369 (4)); any change to DEC-362's conditions; the regime, bounds, book and adjudication
decisions:  DEC-362, DEC-363, DEC-143, DEC-369, DEC-171
closes:     2026-12-01_tools_methods-F04
blocks:
paused_by:
author:
done:

## Why

`2026-12-01_tools_methods-F04`, medium. DEC-362 made a stopped SPRT resumable "until a step gives the harness
one", and no such step existed. The hand procedure works against a harness whose trap deletes the snapshot the
resume needs and whose crash void and census do not run on the resumed part; S124's part B was resumed that way.
With runs queued for the night and the workstation switched off by day, every long verdict can meet it.
