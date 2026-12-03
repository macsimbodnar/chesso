id:         S374
goal:       at the next block boundary the drift series gains one 1000-pair point against `81db9a3`, S267's HEAD, beside DEC-258 (3)'s point against `1680439`, so the increment since S267 is read directly at about +/-11 Elo instead of about +/-25
accepts:    (1) before the first game, this file carries the pre-registration and `adocs/data/S374_near_drift.sh` the launch: the boundary's HEAD as `CAND` against `REF=81db9a3` (bench 4707943; its build's sha256 the `c7bee348...` S267 recorded under "What was played", held in full), both sides held to their sha256 as S267's drift stage held them, since there `fastchess.sh`'s own identity check has the holes S356 closes (`adocs/data/S267_reading.sh`, lines 125-129), 1000 pairs, 2000 games, fixed rounds, at `fastchess.sh`'s regime with nothing overridden (8+0.08, Hash 16, `noob_3moves.epd`), in the form of S267's drift stage (`adocs/data/S267_reading.sh`, its `env CAND=... REF=... ROUNDS=1000 ... fastchess.sh` line), detached, a terminal marker on every exit path as `adocs/data/S199_drift.sh` prints them, a watcher ceiling of 7200 s as S267's drift stage had; (2) the point is played at the boundary after DEC-258 (3)'s point against `1680439` on the same HEAD binary, with nothing else on the machine and no commit between the two; before its figure is read, `tools/forfeit_report.py --max-pct 1.0` over its PGN exits 0 and `adocs/data/S267_bins.py` reads `STANDS` (DEC-363); (3) `adocs/data/S199_drift.py <OUT> <console> --tsv adocs/data/S374_drift_near.tsv` appends its row to a file of its own, because `--check` differences only rows that share a reference (`adocs/data/S199_drift.py`, docstring, "THE TREND"); the script's note on a reference other than its `PIN`, `f548ff4`, is expected and recorded; (4) the reading, in this file: the point's printed Elo half-width against +/-12.3, beside the old-pin increment's half-width at the same boundary; at or inside +/-12.3 the near pin is kept as the increment's instrument at later boundaries and choice (a) goes to the owner; wider, the step records why and the series keeps one point; (5) `DEV_MANUAL.md`'s "The drift instrument, and what it is not", which names only `f548ff4` and says "The reference never changes", names the series against `1680439` (DEC-258 (3)) and the near point beside it; `MANUAL.md` checked; both gated builds green and `./clang-format.sh --check` clean at the script's commit
touches:    adocs/data/S374_near_drift.sh (new), adocs/data/S374_drift_near.tsv (new), adocs/data/ (the point's log, forfeit and bins readings), DEV_MANUAL.md
excludes:   anything of the network (DEC-378); moving, replacing or retiring the pin `1680439`, which is the owner's (DEC-258 (3)); a pin moved forward at every boundary, which the study does not propose; the 32+0.32 reading, whose pair stays HEAD against `1680439` (DEC-369 (4)); reading any point as a verdict or as an attribution to one change (DEC-108; S199's `excludes:`); any change to `fastchess.sh`, its regime or its book; any edit to the rows of `adocs/data/S267_drift.tsv` or `adocs/data/S199_drift.tsv`; a gauntlet or any rating
decisions:  DEC-108, DEC-143, DEC-258, DEC-265, DEC-363, DEC-369
closes:     <!-- none: the methods study's proposal 6 (S367, `adocs/methods_study.md` sections 6 and 15), not an audit -->
blocks:
paused_by:
author:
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
