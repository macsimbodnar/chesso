id:         S363
goal:       a match stopped under DEC-362 is resumed by the harness, with the binaries it started with and the same void checks as a first launch
accepts:    (1) the candidate's snapshot is kept in the run's own directory, which survives a boot, the reference is snapshotted beside it, and both sha256 are on the banner and in `preflight.txt`; the exit trap no longer deletes what a resume needs; (2) `RESUME=<outdir> ./fastchess.sh` checks DEC-362 (2) and (3) itself (same commit pair by the snapshots' digests, same kernel and governor, the machine's state as the first segment recorded it), calls `fastchess -config file=<outdir>/config.json`, and then runs the same forfeit census, crash void, DEC-363 bins and terminal marker over every segment as a first launch runs over one; a mismatch is refused by name; (3) a run stopped by SIGTERM in a test harness with stub engines is resumed to its marker and its pooled result equals the uninterrupted run's on a fixed seed, seen red first; (4) the `fastchess` command line of a first launch differs from today's in the engines' `cmd=` paths alone, shown by a diff, and the two paths' binaries are byte-equal to the ones today's script plays; on that showing no A/A is owed under DEC-143 (S349's precedent), and if the diff shows anything else the step stops and the coordinator rules; (5) `adocs/data/S126_sprt.sh` and `rating.sh` are read for the same hand procedure and either use the mode or say why not; `DEV_MANUAL.md` replaces the hand procedure; both gated builds green
touches:    fastchess.sh, tests/test_fastchess_script.sh, tests/CMakeLists.txt, DEV_MANUAL.md, adocs/data/S126_sprt.sh (a pointer only)
excludes:   resuming a gauntlet or a drift point, which restart from zero (DEC-369 (5)); any change to DEC-362's conditions; the regime, bounds, book and adjudication
decisions:  DEC-362, DEC-363, DEC-143, DEC-369, DEC-171
closes:     2026-12-01_tools_methods-F04
blocks:
paused_by:
author:     Opus 5.5 subagent, briefed by the coordinator: written 2026-12-17 on `fa2d6525` in `chesso-s363`
done:       2026-12-17 -- (1) both snapshots are made in `OUT` and kept, their sha256 on two `sha256` banner lines and in `preflight.txt`, case 49; (2) `RESUME=<OUT>` takes only a run the script stopped, with the state and PGN digests its stop recorded, checks the binaries', book's and script's digests and the kernel, cores and governor against the record, holds the state's nine counts to the PGN, refuses anything else by name before a file changes, plays `fastchess -config file=<OUT>/config.json` and runs `after_match`, the first launch's census, void and marker, over every segment, cases 49 to 52, and case 53 that neither a HUP passed on nor a kill to an emptied group fails a run that ended well; the bins and DEC-362 (4) are read by hand, per the amendment; (3) a run stopped by TERM to its group, and one stopped twice, resume to the unbroken run's games and census on a fixed seed at concurrency 1, red first, cases 49 and 50, and the same with the real fastchess; (4) six launch shapes differ in the two `cmd=` lines alone, both snapshots byte-equal to what the base script plays, so DEC-143 owes no A/A, and fastchess now runs in `OUT`; (5) `S126_sprt.sh` not edited, `rating.sh` not given the mode, both argued below; `DEV_MANUAL.md` replaces the hand procedure, `MANUAL.md` checked, no change; seven mutants killed; the landing commit is made only on a green `tools/gate.sh`, which runs TESTS in both builds and the format check on the tree it holds; no file under `src/` changes, no bench; no step filed

## Why

`2026-12-01_tools_methods-F04`, medium. DEC-362 made a stopped SPRT resumable "until a step gives the harness
one", and no such step existed. The hand procedure works against a harness whose trap deletes the snapshot the
resume needs and whose crash void and census do not run on the resumed part; S124's part B was resumed that way.
With runs queued for the night and the workstation switched off by day, every long verdict can meet it.

## Amendment, 2026-12-17 (by the coordinator)

1. **DEC-363's bins and DEC-362 (4)'s comparison of the segments are read by hand** from `games.pgn`, which holds
   every segment, with `adocs/data/S267_bins.py`, as `fastchess.sh` never ran the bins on a first launch either. The
   script prints the games each segment starts after.
2. **Accept (3)'s equality with the uninterrupted run is shown at concurrency 1.** Above it a few rounds complete
   out of order, so a resume plays a few rounds twice and a few never; the counts stay fastchess's.

The `accepts:` line stays as written.

## Work

2026-12-17, two rounds, on `fa2d6525` in `chesso-s363`. Text, stub runs and the real fastchess with python stub
engines at concurrency 1, seconds a run; no build, no ctest, no chesso. Each script test run by hand at
`nice -n 10`, one at a time, after a check that no `test_s380_stage.py` ran. Round 2 follows the review's ruling:
DEC-362 stands, and a stop nobody commanded is void.

**What the installed fastchess does** (alpha 1.8.1 20260720-daa3ea2, stub engines, `strace` for the writes). It
saves `config.json` in its working directory on SIGINT, at the end and every few dozen games; not on TERM or KILL.
It writes in place, with no rename and no fsync. It counts a game when its pair, one Round's two games, completes,
and `-config file=` resumes at the round after its count and appends to the PGN. On SIGINT it exited in 0.2 s, and
in 2.2 s with an engine thinking past its clock.

**The stop.** TERM to the script, its PID or its group, or a Ctrl-C. `run_reaped` now runs in the script's own
shell, so the trap fires during `wait`: it records `stopped <signal> <date>`, sends fastchess SIGINT, waits up to
20 s, ends the group as S371 does, records `saved config sha256 <x> games sha256 <y>` and prints the marker last,
naming the signal. Every other end has no such lines and is refused as void: KILL, power cut, crash, a fastchess
dead of a signal, and SIGINT sent to fastchess itself, which exits 1 as on its own fatal errors. A Ctrl-C under
`... &` from a script is ignored by the shell, so TERM is the documented stop.

**What a resume checks**, each refused by name before a file changes: no setting or mode beside `RESUME`; the
record's `out` line names this directory; the run has not ended; not `BARE_FEN`; `stopped` and `saved` after the
last `segment` line and both digests matching; the snapshots', fastchess's, the book's and the script's sha256;
kernel, cores and governor; no `run.lock`; and DEC-362 (3): the state's games twice its pairs and its nine counts
those of `games.pgn`'s counted games. The digests cover the bounds, control, hash, rounds, names, seed and paths
the state holds, so round 1's identity checks went, and `host` with them.

**The pooled count is proved from the PGN.** `pgn_pairs` takes, in the last segment, the first complete pairs in
file order, the earlier segments whole. This reproduced fastchess's report on seven concurrency-12 SPRT runs, and
on the review's concurrency-4 stop it gives the state's nine counts and the rounds it found: twice 86, never 81.
The resume keeps the stopped PGN as `games.stop<n>.pgn` by a hard link, writes the counted games to a cut file and
the others to `games.stop<n>.uncounted.pgn`, checks `pgn_pairs`' status, and only then renames the cut over
`games.pgn`. It records `stop <n> counted <c> pairs <p> rounds-twice <list> rounds-never <list>` and
`segment <n+1> counted-before <c>`. At the end of a run of two segments or more the final state is held to the
pooled PGN the same way.

**Choices, the smaller change each.** fastchess runs in `OUT` (`cd`), where it writes its state: `-config
outname=` would add an argument, which accept (4) forbids, and the engine reads no file relative to its working
directory. `RELAY_PYTHON` is made absolute for that reason. The record is appended to `preflight.txt`, each line
`fastchess.sh `, after a wrapper's own lines; a first launch into an `OUT` that holds such lines is refused. The
lock is a `mkdir` taken by a resume alone, with no takeover. `after_match` is the old census in a function, for
both paths, and S371's block moved above the resume. Size: `fastchess.sh` +431 -179, of which 129 lines moved;
about 300 new, 102 of them comments.

**Accept (4).** S361's six launch shapes, base `fa2d6525` against the new script, a stub fastchess recording argv
and working directory. Each differs in the two `cmd=` lines alone (candidate from TMPDIR to `OUT`, reference from
`.ref-builds/` to `OUT`), both snapshots byte-equal to what the base plays. fastchess runs in `OUT`, not the
caller's directory, where each run wrote `config.json` before.

**Real fastchess**, 80 games, seed fixed, concurrency 1: TERM to the group at 66 games saved 33 pairs at the stop,
and the resume played the unbroken run's 80 games move for move; SIGINT to fastchess itself at 33 games ended
`exited 1` and its resume was refused as void.

**`S126_sprt.sh` and `rating.sh`.** `S126_sprt.sh` names "the owner's stop, resumed from fastchess's saved state
under DEC-362" as its stop rule (7). It is not edited: `adocs/data/README.md` keeps pre-registrations of runs
already taken unedited, and S126 ran on 2026-12-05. `rating.sh` has no hand procedure and is not given the mode:
it plays a gauntlet, and DEC-369 (5) restarts a gauntlet from zero. The step's `excludes` cited (4); corrected.

**Tests.** `tests/test_fastchess_script.sh` gains cases 49 to 52, one per part, against `model_fastchess`, a model
of the behaviour above, and a sub-case in 30:

- 49: TERM to the group, the marker, the `stopped` and `saved` lines, the snapshots, then a resume after `build/`
  and `.ref-builds/` are rebuilt, game for game and census line for line against the unbroken run;
- 50: TERM to the script's PID, then a second stop and resume, three segments;
- 51: ten refusals and a control, and SIGINT to fastchess refused as void;
- 52: a disconnect in a counted game and in an uncounted one each void the resumed run; a skewed final state;
- 53, round 3: a HUP passed on to a fastchess that survives it, and a group emptied between end_group's `kill -0`
  and its `kill -TERM` (a BASH_ENV whose `kill` makes it certain), each end a good run on `SPRT-RUN-DONE`;
- 30: a relative `RELAY_PYTHON` plays.

Fixture changes, no assertion weakened: cases 30 and 40 expect the reference's snapshot in `OUT` and `cmp` it
with the `.ref-builds` binary, case 40's golden moving that token, said at its site; cases 45 and 47 clear `OUT`
before a second run into the same sandbox.

**Red** on round 1's script with the final test file: 49 (2 FAIL), 50 (1), 51 (9), 52 (3), and the relative
`RELAY_PYTHON` (1). **Green**: the four parts, 0 FAIL, each under 10 s.

**Mutants**, each killed:

- the `stopped` line not read: 51 (SIGINT to fastchess), by name; the `saved` check behind it still refuses;
- the `saved` digests not compared: 51 (the state changed);
- the nine counts not compared: 51 (nine counts);
- the binaries' digests not compared: 51 (the candidate, the reference);
- the uncounted games out of the void: 52 (game 7);
- the status of a wait a HUP interrupted kept: 53 (HUP), exit 129;
- `end_group` unguarded: 53 (race), exit 1.

**Round 3.** Taking `run_reaped` out of its subshell had lost S371's `set +e`: a kill that finds the group
already empty ended a finished match `SPRT-RUN-FAILED`, and a HUP's status 129 outlived a later clean wait. Both
`end_group` calls and the HUP trap's kill are guarded again, and each wait sets the status afresh. Case 53 was red on
round 2's script, both sub-cases. The HUP trap's own guard is read, not run: no case makes its kill fail.
