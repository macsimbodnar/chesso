id:         S465
goal:       `margin_census` reads a row's game id whole, as `tools/tuner_split.hpp` does since S399, or refuses the corpus
accepts:    (1) the defect first, observed and not assumed: a corpus whose fifth column is `7x` on one row and `x` on another, read by `margin_census --games` on this step's starting tree, shows both taken, `7x` as game 7 and `x` as game 0; (2) each is then refused with the line named, and a row without the column still reads as -1, as now; (3) S126's held-out file gives the same `--games` output byte for byte before and after; (4) the fast suite green in both builds
touches:    tools/margin_census.cpp (`graded_rows`), a test that runs it on a small corpus: tests/test_margin_census_game_id.sh, tests/CMakeLists.txt; DEV_MANUAL.md where it describes `--games`
excludes:   the numeric options, which are S395's; `tools/tuner_trace.hpp`'s `parse_line`, which is S464's
decisions:  DEC-171
closes:
paused_by:
author:     Opus 5.5 subagent, briefed by the coordinator: written 2026-12-17 on scratch `1fb4e1ba` (S399 and S395 over `77cce61b`) in `chesso-s465`
done:       2026-12-17 -- on scratch `1fb4e1ba` (S399 + S395) in `chesso-s465`: the base's census wrote `7x` as game 7 and `x` as game 0 at exit 0; the test red on `bad_ids` in `build` and `build-tune`, then `test_margin_census_game_id` and `test_corpus_tool_options` 2 of 2 in each; S126's held-out `--games` output and console byte for byte the same; M1 and M3 killed; format clean; text, index and provenance checks clean. No `src/` change, so no bench and no `tools/search_bench.py`; no search, generator or `make_move` change and no pruning rule, so the Debug self-play and `tools/mutation_check.py` are not owed; `DEV_MANUAL.md` changed, `MANUAL.md` checked, no change. The landing commit is made only on a green `tools/gate.sh`, which runs TESTS in both builds and the format check on the tree it holds

## Why

Found while doing S395, on 2026-12-17, by reading the code; S365's record named it first, in its `excludes:` report
("the `game` column by `strtoll` without one"). `graded_rows()` reads the fifth column with `strtoll(field.c_str(),
nullptr, 10)`, which takes the longest prefix and gives 0 when there is none. The id only says where a game changes,
so a bad one can join two games or split one in the `--games` file that `adocs/data/S122_screen.py side-read` pairs by
game. Filler under DEC-171: it reaches no play and no reported score, only a per-game loss file read offline.

## Order and price

Any time after S399, whose reader of the same column it can follow. No machine beyond the gate.

## Work

Part one, 2026-12-17 from 11:41, on scratch `1fb4e1ba`: text only, no build and no run of the tool, the machine held
by others. At 11:51 the test was cut to three corpora, the coordinator's ruling: what a number may look like
is S399's to hold.

**What the tree says that the step does not.** Since S399, `parse_line()` in `tools/tuner_trace.hpp` reads the id
through `tuner_split::row_game()` and refuses one that is not whole ("unusable game id column"), and `load()` runs
before `graded_rows()`. So on datagen's rows of seven fields a bad id is already refused, by `load()`, on this step's
starting tree. `row_game()` reads the fifth field only on a row of seven, and reads any shorter row as id 0. The
census reads the fifth field on any row that has one. So the defect lives on rows of five or six fields, which
`load()` takes and `graded_rows()` alone reads the id of. Accept (1) is met on such rows, as written: their fifth
column is `7x` and `x`.

**The change**, `graded_rows()` only: the fifth field goes through `tuner_split::whole_number()`, S399's reader, and a
field it refuses ends the read with "unusable game id column: " and the line, `load()`'s own words, which `main`
prints before it exits 1. A row with no fifth field still reads as -1, and `--games` still refuses it. The census now
includes `tuner_split.hpp` by name; `tuner_trace.hpp` already includes it, so nothing new is compiled in.
`datagen_field()` is not used: it needs seven fields, and with it a row of five or six would read as -1, where today
its id is read. That would change what a row without the column is.

**Choices.** The id is nine digits at most and never signed, as the tuner reads it; a ten-digit id is refused, not
truncated. Which texts are whole is `whole_number()`'s contract, held by S399's case "the game id is read from datagen's
fifth field whole" in `tests/test_tuner_split.cpp` (`""`, `x`, `7x`, `-1`, `+7`, ` 7`, ten digits); this step's test
holds only what `graded_rows()` does with the answer.

**Not changed, found here.** On a row of five or six fields the census reads the id and the tuner, through
`row_game()`, reads 0; of the 791 `.tsv` files under `.tuning/`, none whose first row starts with a FEN has five or six
fields, and rows past each first were not read.

**The test**, `tests/test_margin_census_game_id.sh <margin_census>`, 60 lines, fast, in both builds, beside
`test_corpus_tool_options`. Three corpora of two rows of five fields or four, the start position and the one after 1.
e4, at `--k 1 --loss-margin 300 --threads 1`, `timeout 20` a run:

- `bad_ids`: ids `7x` then `x`: exit 1, the whole output "unusable game id column: " and the `7x` row, no games file;
- `whole_ids`: ids `7` and `123456789`: exit 0, `--games` writes `0 7 1` and `1 123456789 1`;
- `no_id`: four fields: the census runs with exit 0 without `--games`, and `--games` refuses "row 0 has no game
  column".

**Stated before any run.** On the starting tree's tool the test exits 1, `1 failure(s)`, the row `bad_ids`; the
other two pass. Mutants, each in `build`: M1 the trailing characters dropped before the read, so `7x` is taken and
`x` named: `bad_ids`; M3 a bad id read as absent, so `--games` refuses "row 0": `bad_ids`.

**Accept (3)**: the starting tree's census and this tree's, both from `build-tune` as S126 ran it, on S126's held-out
file `.tuning/s126/l2/corpus/fixed_qs.tsv` in the form S126's exact reading wrote `landed.games`: `--data <file> --k
1.3083 --loss-margin 300 --games <out> --threads <cores>`, the build's own weights, no vector. Both outputs, the
games file and the console, byte for byte the same; 11548 games, 1283495 rows, as `landed.log` recorded. The sse
column is not compared with `landed.games`: `src/eval_tables.hpp` has changed since.

Owed by part two: the defect seen on the starting tree's tool, the red, the green in both builds with
`test_corpus_tool_options`, accept (3), M1 and M3, the format check, the text checks. No file under `src/` changes,
so no bench and no `tools/search_bench.py`; no search, generator or `make_move` change and no pruning rule, so
DEC-141's second tier is not owed. `MANUAL.md` checked: it does not describe the census, no change.

## Readings, part two

One run of `.tuning/coord/S465/p2_drive.sh`, from 12:27:55, when it took the lock, to 12:29:03, every stage as
predicted. R1: on the base's census the defect corpus exits 0 with games `0 7 1` and `1 0 1`; the test fails
`bad_ids` alone in each build. R2: 2 of 2 in each build, 120 `fast` entries a build, the script `ok` alone, the
defect corpus refused at the `7x` row with no games file; format clean. R3: `fixed_qs.tsv` through both censuses,
11548 games and 1283495 rows, the games files (sha256 `95eff70a...`) and the consoles `cmp`-identical; wall 2.58 s
and 2.57 s, peak 475 MB each. R4: M1 and M3 killed by `bad_ids`, the restored tree `ok`. R5 and R6 clean.
