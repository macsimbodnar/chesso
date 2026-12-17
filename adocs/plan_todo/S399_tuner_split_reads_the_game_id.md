id:         S399
goal:       `game_starts()` starts the tuner's game blocks where datagen's game id changes as well as where the ply does not rise, so two consecutive games are never counted or split as one
accepts:    (1) the defect first, observed and not assumed: a minimized test in `tests/test_tuner_split.cpp`, two games of two rows each under two ids, the second game's first ply above the first game's last, asserts two blocks and is seen red on this step's starting tree (one block) before the fix; (2) `parse_line` reads datagen's game id column where the row carries one and `dataset_t` keeps it beside the ply; `game_starts` starts a block where the id changes between consecutive rows or the ply does not rise, and on the ply alone where the corpus carries no id, with S066's existing cases green unchanged; the id is read for its change only, never as a game's name, so two pools that number their games from 0 alike are still cut, as `tools/margin_census.cpp` defines a game; (3) the count the tuner prints equals the corpus's distinct game ids on S126's L2 corpus, the shipped fit's: 132716 (132713 today), shown by the header the tuner prints on it with no fit kept, the awk counts below re-run beside it; as a second check, 137618 on DEC-373's corpus (137614 today); (4) what the three merged pairs changed in S126's shipped fit is stated in the stamp, from the code by symbol and that fit's own log: it ran under `--holdout`, and there `main` in `tools/tuner.cpp` trains on every corpus row and reads the blocks only for `starts.size()` in its header, so the merges changed no row it fitted on; the fit is not re-run and no shipped constant moves; (5) `tools/tuner_split.hpp`'s header, which says the corpus carries no game id, says what is read now; (6) the fast suite green in both builds
touches:    tools/tuner_split.hpp (`game_starts`, `row_ply`), tools/tuner_trace.hpp (`line_t`, `parse_line`, `dataset_t`), tools/tuner.cpp (the `game_starts` call), tests/test_tuner_split.cpp, DEV_MANUAL.md where it describes the split
excludes:   any re-fit, and any change to a shipped constant; S365's option parser; datagen's row format; `tools/margin_census.cpp`, which already reads the id
decisions:  DEC-171
closes:
paused_by:
author:
done:

## Why

Found while S126's landing was prepared, on 2026-12-05, settling why the tuner's header and the corpus filter disagree. The shipped
fit is `.tuning/s126/l2/fit/r2_m300/e20000`, on S126's L2 corpus (`.tuning/s126/l2/corpus/corpus.tsv`, sha256
`8edc7167...`, tuner built at `f75e546`, DEC-387). Its `fit.log` reads "6064697 positions, 132713 games, 6064697
train, 1283495 validation (17.4668%)", held out from `.tuning/s126/l2/corpus/fixed_qs.tsv`, and the K run on the
same corpus printed the same 132713 (`adocs/data/S126_l2_k.log`). The filter counts 132716 games for that file
(`adocs/data/S126_l2_filter.txt`, its `after` line). The S126 step file's item 5, "The game count", found the cause
and judged it harmless. The landing's check confirmed the cause.

A second observation of the same defect is on an earlier fit that S126 superseded: `.tuning/s126/fit/r2_m325/e20000`,
2026-12-01, tuner at `e6037c2`, on DEC-373's corpus (`.tuning/s126/corpus/corpus.tsv`, 6290136 rows). The tuner
printed 137614 games there (that fit's `fit.log`, and `adocs/data/S126_k_filtered.log`); the filter counts 137618
(`adocs/data/S126_l2_filter.txt`, its `corpus_in` line).

`game_starts` in `tools/tuner_split.hpp` starts a block where the ply does not rise. It never reads the game id: its
header says the corpus carries no game id, and it accepts the merge this allows as a coarser split, not a
contaminated one. `parse_line` reads the FEN, the result, the score and the phase, then the ply, and stops. Datagen
writes each game's id in the fifth column (`fen result score phase game_id ply distance`). So two consecutive games
whose kept plies happen to rise across the boundary are counted and split as one block. Counted from the main tree's
root on 2026-12-05, the shipped fit's L2 corpus first and DEC-373's corpus second:

```
$ awk -F'\t' 'NR==1{blocks=1; games=1; pg=$5; pp=$6; next} { if ($6<=pp) blocks++; if ($5!=pg) { games++; if ($6>pp) merged++ } ; pg=$5; pp=$6 } END {print "rows", NR, "blocks (game_starts)", blocks, "game-id changes+1", games, "id changes with rising ply (merged)", merged+0}' .tuning/s126/l2/corpus/corpus.tsv
rows 6064697 blocks (game_starts) 132713 game-id changes+1 132716 id changes with rising ply (merged) 3
$ awk -F'\t' '{print $5}' .tuning/s126/l2/corpus/corpus.tsv | sort -u | wc -l
132716
$ awk -F'\t' 'NR>1 && $5!=pg && $6>pp {print "line " NR ": game " pg " ends at ply " pp ", game " $5 " starts at ply " $6} {pg=$5; pp=$6}' .tuning/s126/l2/corpus/corpus.tsv
line 3507459: game 71263 ends at ply 8, game 12449 starts at ply 10
line 4465688: game 129100 ends at ply 16, game 10597 starts at ply 25
line 4542238: game 44825 ends at ply 37, game 114798 starts at ply 51
```

The same three commands on `.tuning/s126/corpus/corpus.tsv`, DEC-373's corpus, the superseded fit's:

```
rows 6290136 blocks (game_starts) 137614 game-id changes+1 137618 id changes with rising ply (merged) 4
137618
line 354668: game 33383 ends at ply 37, game 143769 starts at ply 40
line 3640315: game 71263 ends at ply 8, game 12449 starts at ply 10
line 4633412: game 129100 ends at ply 16, game 10597 starts at ply 25
line 4712768: game 44825 ends at ply 37, game 114798 starts at ply 51
```

On each corpus the awk block count, taken on datagen's ply column, equals the tuner's count. The id changes plus one
equal the distinct ids, so no id recurs out of its run. The difference is exactly the merged pairs: 3 and 4.

**What it can move, and how little.** It is filler under DEC-171. It reaches no play, no UCI surface and no reported
score, move or line, and it moves no shipped constant: the tuner is a tool. The shipped fit ran under `--holdout` (its
`command.txt`, and the fit stages of `adocs/data/S126_refit.sh` pass it). There `main` in `tools/tuner.cpp`, identical
at `f75e546` and at `6f9ee521` and untouched by S126's landing, sets every corpus row to train, calls
`tuner_split::split` only without `--holdout`, and reads the blocks only for `starts.size()` in the header it prints.
The shipped fit's `fit.hpp` header says "fixed held-out set, S082: 1283495 rows, every corpus row trains", and its
`fit.log` says 6064697 train of 6064697 positions. So the three merges moved nothing that fit computed. The superseded
fit on DEC-373's corpus ran the same way (its `fit.hpp`: "every corpus row trains"; 6290136 train of 6290136). S126's
phase-2 plant runs, 200 rows under the by-game split (`adocs/data/S126_phase2_plants.txt`), are the one S126 tuner run
that cut by block; whether a merged pair falls in those rows is unmeasured, and they measured the old tuner's plants,
not a candidate. Under the by-game split a merged pair is one indivisible block that lands wholly on one side. That
coarsens the split by 3 of 132716 games on the L2 corpus (0.0023 %) and contaminates nothing; the rows held out can
differ by those games' rows. It closes inside its block, beside S365 and S394.

**Amended 2026-12-17 by S353.** `row_ply()` reads a row's fullmove field with `atoi`, which stops at the first bad
character, takes a sign and is undefined past `INT_MAX`. This step also reads it whole, by the digit loop `row_ply()`
uses for the ply column, or refuses the row; `parse_line`'s `atoi` and `atof` beside it are the same class and are
named. Inert today: `tools/tuner_trace.hpp` passes every row through `load_FEN` after `parse_line`.
