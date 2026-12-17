id:         S465
goal:       `margin_census` reads a row's game id whole, as `tools/tuner_split.hpp` does since S399, or refuses the corpus
accepts:    (1) the defect first, observed and not assumed: a corpus whose fifth column is `7x` on one row and `x` on another, read by `margin_census --games` on this step's starting tree, shows both taken, `7x` as game 7 and `x` as game 0; (2) each is then refused with the line named, and a row without the column still reads as -1, as now; (3) S126's held-out file gives the same `--games` output byte for byte before and after; (4) the fast suite green in both builds
touches:    tools/margin_census.cpp (`graded_rows`), a test that runs it on a small corpus
excludes:   the numeric options, which are S395's; `tools/tuner_trace.hpp`'s `parse_line`, which is S464's
decisions:  DEC-171
closes:
paused_by:
author:
done:

## Why

Found while doing S395, on 2026-12-17, by reading the code; S365's record named it first, in its `excludes:` report
("the `game` column by `strtoll` without one"). `graded_rows()` reads the fifth column with `strtoll(field.c_str(),
nullptr, 10)`, which takes the longest prefix and gives 0 when there is none. The id only says where a game changes,
so a bad one can join two games or split one in the `--games` file that `adocs/data/S122_screen.py side-read` pairs by
game. Filler under DEC-171: it reaches no play and no reported score, only a per-game loss file read offline.

## Order and price

Any time after S399, whose reader of the same column it can follow. No machine beyond the gate.
