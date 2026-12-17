id:         S399
goal:       `game_starts()` starts the tuner's game blocks where datagen's game id changes as well as where the ply does not rise, so two consecutive games are never counted or split as one
accepts:    (1) the defect first, observed and not assumed: a minimized test in `tests/test_tuner_split.cpp`, two games of two rows each under two ids, the second game's first ply above the first game's last, asserts two blocks and is seen red on this step's starting tree (one block) before the fix; (2) `parse_line` reads datagen's game id column where the row carries one and `dataset_t` keeps it beside the ply; `game_starts` starts a block where the id changes between consecutive rows or the ply does not rise, and on the ply alone where the corpus carries no id, with S066's existing cases green unchanged; the id is read for its change only, never as a game's name, so two pools that number their games from 0 alike are still cut, as `tools/margin_census.cpp` defines a game; (3) the count the tuner prints equals the corpus's distinct game ids on S126's L2 corpus, the shipped fit's: 132716 (132713 today), shown by the header the tuner prints on it with no fit kept, the awk counts below re-run beside it; as a second check, 137618 on DEC-373's corpus (137614 today); (4) what the three merged pairs changed in S126's shipped fit is stated in the stamp, from the code by symbol and that fit's own log: it ran under `--holdout`, and there `main` in `tools/tuner.cpp` trains on every corpus row and reads the blocks only for `starts.size()` in its header, so the merges changed no row it fitted on; the fit is not re-run and no shipped constant moves; (5) `tools/tuner_split.hpp`'s header, which says the corpus carries no game id, says what is read now; (6) the fast suite green in both builds
touches:    tools/tuner_split.hpp (`game_starts`, `row_ply`), tools/tuner_trace.hpp (`line_t`, `parse_line`, `dataset_t`), tools/tuner.cpp (the `game_starts` call), tests/test_tuner_split.cpp, DEV_MANUAL.md where it describes the split; amended 2026-12-17 by the coordinator: tools/feature_audit.cpp (its `game_starts` call), whose support lines count games by the same call on the same corpus, so the two tools would otherwise print different game counts for one file
excludes:   any re-fit, and any change to a shipped constant; S365's option parser; datagen's row format; `tools/margin_census.cpp`, which already reads the id
decisions:  DEC-171
closes:
paused_by:
author:     Opus 5.5 subagent, briefed by the coordinator: written 2026-12-17 on S365's final diff over S426's landed tree (scratch `652b0ff2` over `eb042c43`) in `chesso-s399`
done:       2026-12-17 -- on scratch `3c284af0` (`0da50a7f` + S365 r4) with this tree (`chesso-s399`), moved after to `652b0ff2` (`eb042c43` + S365's final diff) unchanged: case 13 red first at the base's `tools/tuner_split.hpp`, one block (`blocks 1`), and case 16 red with 4 of 6 failed, the base's `atoi` taking `5x`, `+5`, `1234567890`, `99999999999`; then green, the six tuner tests 6 of 6 in `build` and `build-tune`, the four new cases 32 of 32 assertions; the zero-epoch probe printed 132713 games at the base and 132716 after on S126's L2 corpus, 137614 and 137618 on DEC-373's, the awk counts beside them as in the Why section; `feature_audit` on a 117-row cut 2 games in all at the base and 3 after, 69 of 391 support lines up by one; M1 to M4 killed; format clean. Accept (4): the shipped fit ran under `--holdout` (its `command.txt`), and there `main` in `tools/tuner.cpp` sets the index to every corpus row and `train_count` to `data.size()`, calls `tuner_split::split` only without `--holdout`, and reads `starts` for `starts.size()` in its header line, in the empty-set warning, which cannot fire with a fixed set of 1283495 rows, and in `split_text` only without `--holdout`; its `fit.log` reads "6064697 positions, 132713 games, 6064697 train". So the three merged pairs changed that one number and no row it fitted on; the fit is not re-run and no shipped constant moves. The full suites are left to the landing gate: the landing commit is made only on a green `tools/gate.sh`, which runs TESTS in both builds and the format check on the tree it holds; no file under `src/` changes, so no bench and no `tools/search_bench.py`; no search, generator or `make_move` change and no pruning rule, so the Debug self-play and `tools/mutation_check.py` are not owed; `DEV_MANUAL.md` changed, `MANUAL.md` checked, no change; S464 filed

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

## Work

Part one, 2026-12-17 from 08:47, on the scratch commit `d96cacae`: `b6db09e4` with S365's `S365_part1_r3.diff`
(sha256 `75a338aa...`) applied, since S365 changes `tools/tuner.cpp` and lands first. Text only, no build and no run,
the machine held by others; the corpora read by `awk` only. At 09:22 the diff moved, unchanged, by `git apply
--3way`, to scratch `3c284af0`: `0da50a7f` (S426's neutral change on S398) with `S365_part1_r4.diff` (sha256
`62c111a1...`), since r3 did not build. S426 edits `tools/tuner_trace.hpp` (comments, `truncation_bound()`) and
`tools/feature_audit.cpp` (`GAME_PHASE_MAX` in place of 24); neither touches a line this step reads or changes. After part two the diff moved again, unchanged, to scratch
`652b0ff2`: `eb042c43`, S426 landed, with S365's final diff, which differs from its r4 only in S365's step file.

**The change.**

- `tools/tuner_split.hpp`: `sampled_ply_field()` becomes `datagen_field()`, which takes the column, so the id and
  the ply are read by one function. Its digit loop becomes `whole_number()`, used for the ply column, the new id
  column and the FEN's move number. `row_game()` reads the fifth field where the row has datagen's seven, and gives
  0 for a row without them. `game_starts()` takes the ids as a third argument and starts a block where the id
  changes or the ply does not rise. The argument defaults to empty, which cuts on the ply alone, so S066's cases and
  `tools/feature_audit.cpp` compile unchanged. The header says what is read now, in a section "AND THE GAME ID,
  S399".
- `tools/tuner_trace.hpp`: `line_t` gains `game`; `parse_line()` reads it through `row_game()` and refuses a row
  whose id is not a whole number ("unusable game id column"); `dataset_t` gains `game`, beside `ply`, pushed in
  `load()` after `append_row()`.
- `tools/tuner.cpp`: the one call passes `data.game`.
- `tools/feature_audit.cpp`, by the coordinator's amendment of `touches`: its call passes `data.game` too, so its
  support lines' `games G` and `N games in all` count games as the tuner's header does.

**Choices.**

- **The type is `uint32_t`.** datagen writes the id as a `uint64_t`, `kept * opts.threads + index`. The four files
  the probes read hold ids of at most 6 digits, the largest 143769, past `uint16_t`. `whole_number()` takes nine
  digits at most, so a `uint32_t` never wraps, and a longer id is refused, not truncated. **The cost** is 4 bytes a
  row: 24.3 MB on the L2 corpus's 6064697 rows and 5.1 MB on its 1283495 held-out rows, about 29 MB together, or
  up to 42 MB of capacity as `push_back` doubles. The probes measure the peak.
- **No id reads as 0, not as an empty vector,** so `load()` fills `game` for every row and a four-column corpus,
  all zeros, is cut on the ply alone. A file that joins a four-column corpus to a seven-column one starting at id 0
  is cut at the join by the ply only; such a file is not known to exist.
- **`append_row()` is unchanged.** Its 5-argument form is called by 9 sites in `tools/` and `tests/`, and by
  `adocs/data/S266_census.cpp`, which `adocs/data/S266_census.sh` builds for S266, still in `plan_todo/`. So `load()`
  pushes the id after it, and a dataset built row by row leaves `game` empty, which `game_starts()` reads as no ids.
- **The id is compared, never named**, as accept (2) asks: two pools that number their games from 0 alike are still
  cut by the ply.
- **S353's amendment.** The FEN's move number is read by `whole_number()` or the row is refused: no sign, no trailing
  character, nine digits at most. `parse_line()`'s `atof()` on the result and `atoi()` on the stored phase are the
  same class and are named here, not changed: `atof("nan")` passes the range check, since every comparison with NaN
  is false, and `"1.0x"` reads as 1. S464 is filed for them. `tools/option_number.hpp` does not serve either: it
  prints its refusal to stderr, naming an option, and returns false, while `parse_line()` runs on worker threads and
  hands its reason back in `error`. Bending it to do both is the change the brief rules out.

**The tests**, in `tests/test_tuner_split.cpp`, S066's twelve cases unchanged:

- 13, "two games under two ids are two blocks though the ply rises": accept (1)'s minimized case. Plies 8, 9, 10,
  11 under ids 7, 7, 8, 8. Precondition, the ply alone: one block. With the ids: two, the second at row 2.
- 14, "two games under one id are still cut by the ply": plies 8, 9, 8, 9 under id 0: two blocks.
- 15, "the game id is read from datagen's fifth field whole": the same two games as four datagen rows, through
  `row_ply()` and `row_game()`; the phase and the distance are constant, so an id read from either is one game. A
  row of four or six fields reads as id 0. Seven bad ids refused: empty, `x`, `7x`, `-1`, `+7`, ` 7`, ten digits.
- 16, "a FEN move number is read whole or refused": nine digits read, ply 1999999996; `5x`, `+5`, `1234567890` and
  `99999999999` refused.

Part two's first run stopped at R1, 09:36, with the red as predicted but its messages unreadable: this doctest
prints a `const char*` streamed into a message as an address and a `char` as its code. The two loops of bad values
now take a `std::string` and the ids' separators are strings; the assertions are the same.

**The red, and why it needs a shim.** The fix is a new argument and a new reader, so the new cases cannot compile
against the base's header as they stand. Part two compiles this tree's test file against the base's
`tools/tuner_split.hpp` with a forced include, the coordinator's `red_shim.hpp`, that supplies the two new names in
the base's terms: `game_starts()` with ids calls the base's on the ply alone, and `row_game()` gives every row id 0.
The base reads no id, so that is what it does. A control compiles this tree's header the same way first. Stated
before any run:

- control, cases 13 to 16 on this tree's header: 4 cases passed, 32 assertions passed;
- case 13 on the base: red, 2 assertions, 1 failed, "blocks 1";
- case 16 on the base: red, 6 assertions, 4 failed: `atoi()` takes `5x` and `+5` as 5, `1234567890` as itself, and
  `99999999999` as 1215752191, glibc's `atoi()` being `(int) strtol()`.

Mutants of this tree's header, cases 13 to 16 together (32 assertions when green):

| mutant | edit | expected |
|---|---|---|
| M1 | the id comparison dropped | cases 13 and 15 fail; 31 assertions, 2 failed |
| M2 | the ply comparison dropped | case 14 fails; 31 assertions, 1 failed |
| M3 | the id read from the ply column | case 15 fails; 32 assertions, 9 failed |
| M4 | the move number read by `atoi()` again | case 16 fails; 32 assertions, 4 failed |

**`feature_audit`, stated before any run.** A 117-row cut of the L2 corpus, lines 4542167 to 4542283, holds games
121947 (46 rows), 44825 (25) and 114798 (46); the last two are the merged pair at line 4542238. By `awk`, 2 blocks
on the ply alone and 3 on the id or the ply. `feature_audit --no-columns --no-identities --no-collinearity` on it, at
the base and after (tune build): exit 0, 117 rows, `0 differ from evaluate()`; every one of the 10 support headings
says `2 games in all` at the base and `3 games in all` after; the same support lines with the same `rows` both
times; a line's `games` is 0 where its rows are 0, 1 or 2 at the base otherwise, and after the same or one more;
at least one line rises. Which lines rise depends on which cells both games of the pair touch, which
only the trace says, so it is not predicted line by line.

**Accept (3), stated before any run.** The zero-epoch probe is each fit's own `command.txt` with `--epochs 0` and
`--out` and `--vector` moved to scratch, then deleted, on the tune build as S126 ran. On the base's tuner:
`6064697 positions, 132713 games` on the L2 corpus and `6290136 positions, 137614 games` on DEC-373's. On this
tree's: `132716 games` and `137618 games`. The `awk` counts of the Why section, re-run on 2026-12-17 from the main
tree's root, gave the same lines; a fourth, counting blocks where the id changes or the ply does not rise, gives
132716 and 137618. No row in either corpus or either held-out file has an id or ply column that is not 1 to 9
digits, or a move number that is not; every row has 7 fields.

**Accept (4), from the code.** `tools/tuner.cpp`, `tools/tuner_split.hpp` and `tools/tuner_trace.hpp` are identical
at `f75e546`, the shipped fit's tuner, and at `b6db09e4`. On today's base `tools/tuner_split.hpp` is still
`f75e546`'s; `tools/tuner_trace.hpp` differs by S426's lines only, and `dataset_t`, `append_row()` and `line_t`
through `load()` are the same text, so part two's red compares those parts and not the whole file. In `main()` the blocks, `starts`, are read four times:
by `tuner_split::split()`, called only without `--holdout`; by the header line, `starts.size()`; by the warning
for an empty held-out set, which prints only when `validation_count` is 0, and under `--holdout` it is the fixed
set's 1283495 rows; and by `split_text` for the emitted header, only without `--holdout`. Under `--holdout` the
index is every corpus row and `train_count` is `data.size()`. The shipped fit ran with `--holdout` (its
`command.txt`), and its `fit.log` reads "6064697 positions, 132713 games, 6064697 train". So the three merged
pairs changed one number in that log and nothing the fit computed. The fit is not re-run and no constant moves.

**Findings outside the step.**

- **Every recorded `games G` reading was taken with the ply-only count**: the support lines in
  `adocs/data/S121_screen_reading.txt`, `S101_preconditions.txt`, `S102_preconditions.txt`,
  `S124_preconditions.txt`, `S124_rebase_goldens.txt`, `S126_audit_free.txt`, `S126_audit_filtered.txt` and
  `S126_l2_audit.txt`. None is re-read. No test compares a support line. The screens' scripts (`S101_screen.py`,
  `S121_screen.py`, `S122_screen.py`, `S123_screen.py`, `S124_screen.py`, `S125_screen.py`, `S126_ties.py`) compare
  `games` with `TIE_GAMES`, 1000, a screen's threshold and not a golden. The id can only split a merged block, so a
  cell's count can only rise, by at most the merged pairs: 3 on the L2 corpus. A cell within 3 games under 1000
  could tie differently on a re-screen; none is re-screened here.
- `adocs/data/S275_walk.cpp` calls `game_starts()` the old way; it still compiles.
- `parse_line()`'s `atof()` passes a NaN result; S464.

**Part two, 2026-12-17; logs in the coordinator's `.tuning/coord/S399/`.** Rounds one and two never ran: r1 was
withdrawn for the `feature_audit` amendment, r2 died in the lock's wait with the shell that started it
(`p2_drive_0.log`, `p2_drive_1.log`). Round three, on `3c284af0`, stopped at R1 at 09:36 with the red as predicted
and the test's messages printing an address (`p2_drive_2.log`, above). Round four held `NO_COMPILE` from 10:17:56 to
10:22:17 and ended `S399-P2 RUN-DONE`; every reading below was stated before it ran.

- R1: the base's `tools/tuner_split.hpp` is `f75e546`'s, and so are `tools/tuner_trace.hpp`'s 254 read lines. Control
  4 of 4 cases, 32 of 32 assertions. Red: case 13 `assertions: 2 | 1 passed | 1 failed`, logged `blocks 1`; case 16
  `6 | 2 passed | 4 failed`, logged `taken: '5x'`, `'+5'`, `'1234567890'`, `'99999999999'`.
- R3: `test_tuner_split`, `test_eval_trace`, `test_audit_design`, `test_tuner_gradient`, `test_tuner_box`,
  `test_audit_tuner_options` 6 of 6 in `build` and `build-tune`; the four new cases 32 of 32 in each.
- R4, accept (3), the zero-epoch probe on each fit's own command, the tune build:

| corpus | base: games | after: games | peak KB, base -> after | wall s, base -> after |
|---|---|---|---|---|
| S126's L2 | 132713 | 132716 | 1890488 -> 1925244 (+34756) | 15.37 -> 15.46 |
| DEC-373's | 137614 | 137618 | 1965524 -> 2028788 (+63264) | 16.03 -> 16.30 |

  The rest of each header as predicted, `0 differ from evaluate()`, `0 corpus rows stand on one of its positions`, no
  fit kept. The peak rose by 33.9 MiB on L2, between the id's 28.0 MiB of rows and its 40 MiB of capacity; by
  61.8 MiB on DEC-373's, inside the 64 MiB bound but past the 40 MiB the id's capacity explains. The rest is
  unexplained and not read further; the wall time moved under 2 %. The awk counts byte-equal to the predicted lines on both corpora.
- R4b: `feature_audit` on the cut: 10 headings, `2 games in all` at the base, `3` after; 391 support lines, the same
  names and `rows`; 69 rise by one, 65 from 2 to 3 and 4 from 1 to 2, the rest unchanged.
- R5: M1 `31 | 29 | 2`, M2 `31 | 30 | 1`, M3 `32 | 23 | 9`, M4 `32 | 28 | 4`, each as predicted: all killed.
- R6 format clean; R7 the staged diff unchanged through the run.
