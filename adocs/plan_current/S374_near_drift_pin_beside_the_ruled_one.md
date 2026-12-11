id:         S374
goal:       at the next block boundary the drift series gains one 1000-pair point against `81db9a3`, S267's HEAD, beside DEC-258 (3)'s point against `1680439`, so the increment since S267 is read directly at about +/-11 Elo instead of about +/-25
accepts:    (1) before the first game, this file carries the pre-registration and `adocs/data/S374_near_drift.sh` the launch: the boundary's HEAD as `CAND` against `REF=81db9a3` (bench 4707943; its build's sha256 the `c7bee348...` S267 recorded under "What was played", held in full), both sides held to their sha256 as S267's drift stage held them, since there `fastchess.sh`'s own identity check has the holes S356 closes (`adocs/data/S267_reading.sh` "the sha256 pins on both sides stand in for it", its header), 1000 pairs, 2000 games, fixed rounds, at `fastchess.sh`'s regime with nothing overridden (8+0.08, Hash 16, `noob_3moves.epd`), in the form of S267's drift stage (`adocs/data/S267_reading.sh`, its `env CAND=... REF=... ROUNDS=1000 ... fastchess.sh` line), detached, a terminal marker on every exit path as `adocs/data/S199_drift.sh` prints them, a watcher ceiling of 7200 s as S267's drift stage had; (2) the point is played at the boundary after DEC-258 (3)'s point against `1680439` on the same HEAD binary, with nothing else on the machine and no commit between the two; before its figure is read, `tools/forfeit_report.py --max-pct 1.0` over its PGN exits 0 and `adocs/data/S267_bins.py` reads `STANDS` (DEC-363); (3) `adocs/data/S199_drift.py <OUT> <console> --tsv adocs/data/S374_drift_near.tsv` appends its row to a file of its own, because `--check` differences only rows that share a reference (`adocs/data/S199_drift.py` "THE TREND, AND WHEN TWO ROWS MAY BE SUBTRACTED", its docstring); the script's note on a reference other than its `PIN`, `f548ff4`, is expected and recorded; (4) the reading, in this file: the point's printed Elo half-width against +/-12.3, beside the old-pin increment's half-width at the same boundary; at or inside +/-12.3 the near pin is kept as the increment's instrument at later boundaries and choice (a) goes to the owner; wider, the step records why and the series keeps one point; (5) `DEV_MANUAL.md`'s "The drift instrument, and what it is not", which names only `f548ff4` and says "The reference never changes", names the series against `1680439` (DEC-258 (3)) and the near point beside it; `MANUAL.md` checked; both gated builds green and `./clang-format.sh --check` clean at the script's commit
touches:    adocs/data/S374_near_drift.sh (new), adocs/data/S374_drift_near.tsv (new), adocs/data/S126_boundary.sh (new; S126's boundary, on the coordinator's ruling of 2026-12-11), adocs/data/S374_boundary_test.sh (new), adocs/data/S374_boundary_test.txt (new), adocs/data/README.md, adocs/data/ (the point's log, forfeit and bins readings), DEV_MANUAL.md
excludes:   anything of the network (DEC-378); moving, replacing or retiring the pin `1680439`, which is the owner's (DEC-258 (3)); a pin moved forward at every boundary, which the study does not propose; the 32+0.32 reading, whose pair stays HEAD against `1680439` (DEC-369 (4)); reading any point as a verdict or as an attribution to one change (DEC-108; S199's `excludes:`); any change to `fastchess.sh`, its regime or its book; any edit to the rows of `adocs/data/S267_drift.tsv` or `adocs/data/S199_drift.tsv`; a gauntlet or any rating
decisions:  DEC-108, DEC-143, DEC-258, DEC-265, DEC-363, DEC-369
closes:     <!-- none: the methods study's proposal 6 (S367, `adocs/methods_study.md` sections 6 and 15), not an audit -->
blocks:
paused_by:
author:     Opus 5.5 subagent, 2026-12-11, briefed by the coordinator (DEC-185)
done:

## Why

The drift series is read in Elo against the verdicts' sum. Its three points (*record*, `adocs/data/S267_drift.tsv`):
+147.40 +/- 12.91 (2026-10-14), +293.62 +/- 17.15 (2026-11-01), +334.88 +/- 18.89 (2026-12-01, a score of 87.3 %);
the last increment +41.26 +/- 25.51. The nElo half-width is fixed by the pair count, +/-15.23 at every point, but
the Elo half-width widens as the score leaves one half, and an increment between two points carries both errors (the
study, section 6).

Against a pin at `81db9a3`, whose distance from `1680439` is S267's own drift point, the next point would read the
increment directly at about +/-10.9 Elo (*estimate*: DEV_MANUAL's 1.96 x 694.8 x sd / (2 sqrt(N)) at the latest
A/A's pair sd 0.5059 and 1000 pairs) against about +/-25 for the difference of two old-pin points: a ratio of 0.43,
or the old pin needing about five times the games for the same increment (section 6, proposal 6). The cost: a total
since `1680439` through the near pin carries the bridge's +/-18.89 as well, so the near pin serves the increment and
the old pin the total (section 6). Stockfish's regression tests keep the reference near and move it at each release
([L15], section 6). The next boundary readings, S126's and S127's, are increments of tens (proposal 6).

## What decides it

The narrowing is arithmetic, not an experiment. The one input a first point can show wrong is the pair variance at a
small true difference. So the near pin is kept unless its printed Elo half-width is wider than +/-12.3: the same
arithmetic at the top of S219's pair-variance band, 0.2905 + 2 x 0.0184 (proposal 6). DEC-143's A/A is not owed:
nothing in the harness changes (section 6, "no harness change, no A/A").

## Choices left open (DEC-265)

**(a) Moving the pin. The owner's (DEC-258 (3)); asked only if the first near point passes (4).** *Why asked:* two
series cost 52 minutes a boundary and must be kept apart; a moved pin saves that and ends the old series. *Options:*
**A**, keep both points at each boundary: 52 minutes a boundary; increments at about +/-11, the total through the old
pin. **B**, move the pin to `81db9a3`: saves the 52 minutes; the series against `1680439` ends, and a total since it
carries the bridge's +/-18.89. **C**, as before this step: S126's and S127's increments read at about +/-25 again.
**Recommendation (the study's): A at S126's boundary, B only if that point passes the check**, because it costs under
an hour.

**(b) Which boundary. The coordinator's.** The study names S126's landing, "if it lands" (section 6). If S126 does not
land, the step waits for the next boundary at which DEC-258 (3)'s point is taken. Where DEC-258 (3)'s point is not
taken, this step adds none.

## Price, class and order

- **Price:** 52 minutes of machine at one boundary (the study, sections 6 and 15; S267's drift point played 52 m 14 s,
  `adocs/plan_done/S267_evaluation_block_checkpoint.md`, "The figures"); 57 minutes at `.moltke.local.md`'s 2110
  games an hour. DEC-258 (3)'s own point is owed at the boundary anyway and is not this step's cost. Agent time is not
  priced by the study: one launch script in an existing form and one reading.
- **Class:** holds the machine for one 2000-game point; the script is agent work written before it.
- **Order:** directly behind S126, at its boundary, after DEC-258 (3)'s point on the same HEAD. The script lands in a
  compile window between runs, before the boundary. Nothing is committed or run between the two points, so both play
  one candidate, built from the boundary's sha into `.ref-builds/<sha>` and held to one sha256. The coordinator states the boundary's points in `plan.md`'s "At each block
  boundary" paragraph.

## Risks

- Two series to keep apart; a total since `1680439` through the near pin carries the bridge's error (proposal 6).
- `81db9a3` must still build to the binary S267 played; the sha256 in (1) is the check, and a mismatch stops the
  point before a game.


## Pre-registration (written 2026-12-11, before any game of the boundary is played)

**What is played, and in what order.** S126's block boundary, on its H1 only, takes three runs on one HEAD, with no
commit and no compile between them and nothing else on the machine (accepts (2); the coordinator's ruling of
2026-12-11):

1. `adocs/data/S126_boundary.sh drift`: DEC-258 (3)'s point, HEAD against `1680439`, held to sha256
   `cb95391b82372ddc44c53bd46762f79434f6608c52363c603709442c940eb3bc`; its row goes to `adocs/data/S267_drift.tsv`
   after run 3 is read.
2. `adocs/data/S374_near_drift.sh near`: this step's point, the same HEAD binary against `81db9a3` (2026-12-01, bench
   4707943), held to sha256 `c7bee3484686f5d70f8ae65b301ba9b4150f0acbd67bfecb78c2c662d81b61af`, S267's
   `cand_sha256` (`adocs/data/S267_pins.txt`); its row goes to `adocs/data/S374_drift_near.tsv` after run 3 is
   read.
3. `adocs/data/S126_boundary.sh ltc`: the DEC-202 reading on the drift point's pair at 32+0.32, Hash 64.

**No tracked file changes from run 1's launch to run 3's end**: not a series file, not `adocs/status.md`, not
`adocs/plan.md`. Each run refuses a tracked difference from HEAD, and a commit moves HEAD, which the candidate file
refuses. So the order in which the rows are written is fixed here, before the result: after runs 1 and 2 only the
checks of their reading run, and `S199_drift.py ... --dry-run` prints the row each would write, its output kept under
that run's OUT as `row_dry_run.txt`. After run 3 is read, the two rows are appended for real, run 1's to
`S267_drift.tsv` and then run 2's to `S374_drift_near.tsv`, each compared with its dry run's row.

`S126_boundary.sh`'s header is the pre-registration of runs 1 and 3, as S267's header was of its stages; this
section is run 2's. The candidate is HEAD at launch; the coordinator states it is the commit directly after S126's
landing, which changes no line of `src/`. Run 1 builds it into `.ref-builds/<HEAD>` by `fastchess.sh` `build_ref`'s
commands, checks `id name Chesso <HEAD> native` and the bench total the coordinator passes (4299093, S126's paste),
and writes HEAD, bench and the binary's sha256 to `.tuning/s126_boundary_candidate.env`. This point refuses to play
unless that file is there, names the HEAD it runs at, and the binary benches its total and hashes to its sha256.
Each side is held by sha256 before a game, as S267's drift stage held them, since `fastchess.sh`'s own identity
check has the holes S356 closes. Each cached side is also asked the three questions `fastchess.sh`'s `ref_cache_ok`
asks (a clean worktree, at its commit, native, tune off), because a side failing one is removed and rebuilt by
`fastchess.sh`, unheld.

**The abbreviation.** Both scripts play under `core.abbrev=7`, exported through `GIT_CONFIG_COUNT`. On 2026-12-11
`git rev-parse --short` answers 8 digits (`16804395`, `81db9a3e`, HEAD `93889755`). S267 played under 7, and both
held binaries carry the 7-digit stamp (`id name Chesso 81db9a3 native`). Under 8, `fastchess.sh` would build
`.ref-builds/81db9a3e` afresh, with another stamp and so other bytes, and the hold would stop the point; under 7 it
finds the cached `.ref-builds/81db9a3`. `fastchess.sh` is not changed.

**The regime**, `fastchess.sh`'s defaults with nothing overridden: 8+0.08, Hash 16, `noob_3moves.epd` (sha256
`2011193b...`), concurrency 12 of 12, 1000 rounds, 2000 games, `-repeat`, no `-sprt`; the seed from the run stamp,
printed on the banner. Pinned and refused if moved: kernel 7.2.15-76070215-generic, fastchess alpha 1.8.1
20260720-daa3ea2, 12 cores, the book. The governor is read and printed, not set (DEC-195); `powersave` on
2026-12-11. The last fixed-rounds A/A, 2026-11-12, `7214ce5` against itself, was taken under this kernel,
fastchess and book (S267's script header). If the kernel, fastchess or the book has moved by launch, the script
refuses and the A/A comes first.

**The recipe and the harness.** The candidate is built and played by the recipe and the harness that the near
reference and S267's point had. Each of the three runs refuses unless `git log 81db9a3..HEAD -- fastchess.sh
tools/forfeit_report.py cmake CMakeLists.txt` is empty; it is empty at `93889755`, so DEC-143's A/A is not owed
("What decides it"). `src/CMakeLists.txt` is the candidate's own source, part of what is measured. Each run also
refuses if a variable that cmake, the compiler, the linker or ccache reads at a first configure or a build is set
in its environment: every name in cmake 3.28.3's `cmake-env-variables` manual (its CTest section and
`CCMAKE_COLORS` aside), gcc 13's ENVIRONMENT section, ld 2.42's ENVIRONMENT section with `LD_RUN_PATH` and
`LD_LIBRARY_PATH`, and every `CCACHE_` name, each list read from the installed documentation on 2026-12-11. A
`CXXFLAGS=-O1` candidate would bench the same nodes and pass every other hold. Not refused, since every shell sets
them: `PATH`, `LANG`, the `LC_` names gcc's page lists and `TMPDIR`. `preflight.txt` records each side's
`CMAKE_CXX_COMPILER`, `CMAKE_CXX_COMPILER_LAUNCHER`, `CMAKE_CXX_FLAGS*`, `CMAKE_BUILD_TYPE` and
`CMAKE_EXE_LINKER_FLAGS` lines from its `CMakeCache.txt`, the `c++` that `PATH` resolves, and `g++ --version`'s
first line. The workstation has no battery; neither
`fastchess.sh` nor S267's drift stage checks power on it, and the script does not either.

**DEC-143 for a fixed match.** No bounds, so the worst case is the games themselves: 2000. At `.moltke.local.md`'s
2110 games an hour (8+0.08, `noob_3moves.epd`, concurrency 12, `powersave`) the point is 57 minutes plus the load
wait (both sides are built by then). It is under DEC-155's four hours and starts when ready. The watcher's ceiling is
7200 s, as S267's drift stage had. The boundary's three runs together: 57 + 57 + 225 minutes at 2110 and 534 games
an hour, about 5 h 39 m, plus builds, waits and readings.

**The abort rule.** Void and nothing read:

1. a crash, disconnect, stall or illegal move: `fastchess.sh` voids itself (`SPRT-RUN-INVALID`, then
   `SPRT-RUN-FAILED`);
2. time forfeits over 1.0 % of either side's games: `tools/forfeit_report.py <OUT>/games.pgn --max-pct 1.0` exits
   non-zero;
3. a banner that is not the pin: `S374_near_drift.sh banner` prints `S374-BANNER-MISMATCH`; the run's session is
   stopped at once and relaunched when the cause is fixed;
4. another load: `adocs/data/S267_bins.py <OUT>/games.pgn` ends `S267-BINS: VOID` (an asymmetric dip, or a dip
   holding a forfeit, DEC-363); `STANDS` with `LOW` bins named stands, and the bins are recorded;
5. power lost, a hang, a reboot nobody commanded (DEC-362);
6. the watcher's ceiling;
7. the owner's stop.

A stopped or void run of the three restarts from zero: no decision extends DEC-362's resume to these runs, so
none is resumed. A void run is replayed before the next one starts. A void drift point costs up to 57 minutes and is
replayed before the near point. A void near point costs up to 57 minutes and is replayed on the same candidate file
before the ltc run. A void ltc run costs up to 3 h 45 m and is replayed alone, the candidate file kept. A refusal
before the first game is not a void: nothing was played. Nothing else stops the point, and it is not stopped on what
its figures read.

**The outcomes (accepts (4)).** `h_near` is the near point's printed Elo half-width, the `elo_95` column
`S199_drift.py` appends. Beside it, `h_old`, the old-pin increment's half-width at the same boundary:
`sqrt(h_far^2 + 18.89^2)`, with `h_far` the drift point's printed half-width (run 1) and 18.89 the 2026-12-01 point's.
That is the form of the step's +41.26 +/- 25.51 (`sqrt(17.15^2 + 18.89^2)` = 25.51).

- `h_near` at or inside +/-12.3: the near pin is kept as the increment's instrument at later boundaries, and choice
  (a) goes to the owner.
- `h_near` wider than +/-12.3: the step records why, from the pair variance the row prints, and the series keeps one
  point.

The size of the increment decides nothing. The reader's warning that the reference is not its `PIN`, `f548ff4`, is
expected and recorded (accepts (3)).

**What the point is not** (DEC-108). Not a rating: no figure of it enters `specs.md`'s measured strength. Not a
verdict, and not an attribution to S126 or to S369, the two verdicts landed since `81db9a3`: a fixed match gives a
sum. Nothing in the engine changes on any outcome.

**Open findings while the point is taken** (BUGS as scoped by DEC-171): the list in `S126_boundary.sh`'s header,
"OPEN FINDINGS", holds for this run too; none is run by a drift point except S371, by a stop.

## Work, part one (2026-12-11, at `93889755`)

- `adocs/data/S374_near_drift.sh` (the near point) and `adocs/data/S126_boundary.sh` (stages `drift` and `ltc`, on
  the coordinator's ruling of 2026-12-11) written. `bash -n` clean on both; `shellcheck` is not installed and was not
  run.
- `adocs/data/S374_drift_near.tsv` created with its header row; `S199_drift.py --check --tsv` reads it as 0 points.
- `adocs/data/S374_boundary_test.sh`, the sandbox test of both scripts: a clone, a stub `fastchess.sh`, the two
  references as worktrees holding copies of the real binaries, a stub candidate; the S126 banners read against
  S267's own consoles. Its output is `S374_boundary_test.txt`. No test of this kind exists in `tests/` for a sibling
  script (`S267_reading.sh`, `S199_drift.sh`), so it stays a data script.
- `check` in this worktree stops at its tree check, since this step's changes are uncommitted. In the sandbox,
  `check` passes for all three runs with the real reference bytes.
- Read only, in the main tree: `.ref-builds/1680439/build/src/chesso` is `cb95391b...` and
  `.ref-builds/81db9a3/build/src/chesso` is `c7bee348...`, each worktree clean and at its commit.

## Work, part one, round two (2026-12-11, at `93889755`, after the review `S374_review.md`)

- The rows: no tracked file changes between run 1's launch and run 3's end; the two appends come after run 3's
  reading, in order, and the dry runs before them are kept under each run's OUT. Both scripts' headers and the
  pre-registration above say so.
- The build: both scripts refuse the build-reading variables listed above and refuse unless `git log 81db9a3..HEAD
  -- fastchess.sh tools/forfeit_report.py cmake CMakeLists.txt` is empty (empty at `93889755`); `preflight.txt`
  records each side's compiler and flags lines and the compiler's version.
- The stop rule: restart from zero for all three runs; the resume path's words are gone from the script, this file
  and the run sheet. No code served it alone.
- `note()` refuses, with the marker, when `preflight.txt` cannot be written.
- The sandbox test's fastchess stub is now marked `--skip-worktree` instead of committed, so the harness check reads
  the real history. New cases: a series row appended between runs refuses the next run (three cases), `CXXFLAGS`, a
  `CCACHE_` name, `LD_RUN_PATH` and `ASM-ATT` refused, a moved `tools/forfeit_report.py` refused (two cases), an
  unwritable `preflight.txt` refused, and the record's compiler, flags and recipe lines present. 48 of 48 pass
  (`adocs/data/S374_boundary_test.txt`). No compile, no game.
