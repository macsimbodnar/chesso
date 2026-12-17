id:         S468
goal:       `truncation_scan`, `eval_spread`, `magic_gen`, `make_book`, `mate_trace` and `node_share_census` refuse a numeric option they cannot read whole, as S365 and S395 make the tuner and three corpus tools do
accepts:    (1) the defect first, observed and not assumed: for each of the six tools, a test row per numeric option given a value that is not a whole number in range (`x200`, a trailing letter, a negative count, an overflow) is seen taken or crashing on this step's starting tree; (2) each is then refused by name with exit 1, by `tools/option_number.hpp`'s parser and not a second one; (3) every recorded invocation of the six under `adocs/data/` still parses; (4) the fast suite green in both builds
touches:    tools/truncation_scan.cpp, tools/eval_spread.cpp, tools/magic_gen.cpp, tools/make_book.cpp, tools/mate_trace.cpp, tools/node_share_census.cpp, tests/test_corpus_tool_options.sh or a sibling test, tests/CMakeLists.txt, DEV_MANUAL.md
excludes:   what any option does; the tuner's options, S365's; `datagen`, `feature_audit` and `margin_census`, S395's
decisions:  DEC-171
closes:
paused_by:
author:     Opus 5.5 subagent, briefed by the coordinator: written 2026-12-17 on scratch `d7403fe9` (S464 over S399 and S395) in `chesso-s468`
done:       2026-12-17 -- on scratch `d7403fe9` (S464 over S399 and S395) in `chesso-s468`: 30 rows red first on the base's six tools in `build` and `build-tune`, each named, `--max-ply x16` and `--min-games x2` by abort, exit 134; then `test_corpus_tool_options`, `test_make_book_tools` and `test_doc_statements` 3 of 3 in both builds, the script `ok` alone; 26 recorded pairs fed, none refused, 4 not fed; seven ordinary invocations byte-identical to the base's; M1 and M2 killed, each exactly its predicted rows; format, text, index and provenance checks clean. One stop, the driver's own, no reading lost. `make_book dump`'s loop folded in by the coordinator. No `src/` change, no bench owed; no Debug self-play or `tools/mutation_check.py` owed, no `make_move`, generator or search change and no pruning rule; `DEV_MANUAL.md` follows, `MANUAL.md` checked, no change. The landing commit is made only on a green `tools/gate.sh`, which runs TESTS in both builds and the format check on the tree it holds

## Why

Found while doing S464, on 2026-12-17, by `grep` over `tools/`. `truncation_scan` reads `--min` by `atof` and
`--limit` and `--report` by `strtoull` without an end check; `eval_spread` reads `--limit` the same way; `magic_gen`
reads `--seed` the same way; `make_book` reads `--max-ply` by `std::stoi` and `--min-games` by `std::stoul`, which
read a prefix and throw, uncaught, on none; `mate_trace` reads `--stride` by `strtoul` and `--hash` by `atoi`;
`node_share_census` reads `--depth` and `--hash` by `atoi`. A mistyped value runs at another one and exits 0, the
class of `2026-12-01_tools_methods-F09`. Filler under DEC-171: offline tools, no play, no UCI surface, no reported
score.

## Order and price

Any time; after S395, whose parser it takes. No machine beyond the gate.

## Work

Part one, 2026-12-17 from 12:30, on the scratch commit `d7403fe9`. Text only, no build and no run of the tools, the
machine held by others.

**The change.** Each of the six reads every numeric option through `tools/option_number.hpp`'s `whole()` or `real()`,
unchanged, and exits 1 at the first it refuses, before any file is opened (accept (2)). No new function in the header.
The step's `## Why` names eleven options; the six loops read fourteen. The three it leaves out take the same fix:
`make_book dump --top` by `std::stoul`, and `mate_trace --needed` and `--start` by `strtoul`.

**The ranges**, each from what the tool does with the value:

| tool | option | range | from |
|---|---|---|---|
| truncation_scan | `--min` | any finite number | the loss is never below 0, so a negative `--min` prints every row, as S124's rebase readings ran it (`--min -1`) |
| truncation_scan | `--limit`, `--report` | 0 to 2^64 - 1 | the field's; 0 is every row and every hit |
| eval_spread | `--limit` | 0 to `SIZE_MAX` | the field's; 0 reads the whole file |
| magic_gen | `--seed` | 0 to 2^64 - 1 | the field's; `project_random_next` takes any state |
| make_book | `--max-ply` | 1 to `INT_MAX` | at 0 the book is empty, a file the engine's loader refuses |
| make_book | `--min-games` | 0 to 2^32 - 1 | the field's; `std::stoul` read 4294967296 and the cast made it 0 |
| make_book dump | `--top` | 0 to `SIZE_MAX` | the field's; 0 shows none |
| mate_trace | `--start` | 0 to `SIZE_MAX` | the field's; past the game no position is searched before the final one |
| mate_trace | `--stride` | 1 to `POSITION_MAX_PLIES` | 0 never advances the replay; past the longest game a position takes a stride searches the start ply alone, and near 2^64 the ply index wraps |
| mate_trace | `--needed` | 0 to `MAX_PLY - 1` | `complete_mate_pv()` walks no line of `MAX_PLY` plies or more |
| mate_trace, node_share_census | `--hash` | `TT_MIN_MB` to `TT_MAX_MB` | the Hash option's, which the engine clamps any other value to |
| node_share_census | `--depth` | 1 to `MAX_DEPTH` | `go depth`'s range |

Two refusals change form: `node_share_census --depth 0`, which printed "--depth must be at least 1" and exited 2, and
`mate_trace --stride 0`, which printed the usage and exited 2, are refused by name with exit 1. No usage text states a
range, so none changes.

**`make_book dump`'s loop**, a defect found on the way and folded into this step by the coordinator, 2026-12-17: it
stepped two words at a time and read only `--top`, so any other word was skipped with the one after it, and a last
word was never looked at. It now refuses both with exit 1, the word named, in `build`'s words: `unknown flag '<word>'`
and `flag '<word>' needs a value`.

**The test.** `tests/test_corpus_tool_options.sh` takes the six tools as six more arguments (`tests/CMakeLists.txt`)
and holds them in one table, a row per option: a value not read whole, one outside the range, and one read. A refused
value needs exit 1 and `<option>: cannot read '<text>'`. A read value needs the run to end as it ends today: at the
missing `--data`, `--fens`, PGN or book, or for `magic_gen` and `mate_trace`, run without a mode or a FEN, as a bare
run of the tool ends. `run()` and `accepted()` take one line per tool; stdin is `/dev/null`, since the table is read
from it. Two rows more hold the dump loop: `dump <bin> --tpo 5` and `dump <bin> --top`, each refused by its message.

**Stated before any run.** On the base's six tools the test exits 1 with 30 failures: the two dump rows, which run on
to the missing book, and each table row's not-whole and outside value: each is taken and runs on to the missing input, but `make_book --max-ply x16` and `--min-games x2`,
which abort on an uncaught `std::invalid_argument`, exit 134. The 14 read rows and every S395 row pass. Against a
Python model of the six option loops, the base's and this step's, the script gave those 30 and none. Mutants, each in
`build`: M1, `node_share_census --hash` back on `atoi`: its two refused rows; M2, `make_book --max-ply` from 0:
`make_book_max-ply_outside`. Each tool's output on one ordinary invocation, the base's binary and this tree's, is
byte for byte the same, `mate_trace`'s search times masked.

**Accept (3).** A reader in the step's scratch, `S468_recorded_values.py`, takes every pair of a numeric option after
one of the six named on a line of `adocs/data/` or `DEV_MANUAL.md`, `S170_cases.tsv`'s start and stride columns and
`S132_node_share_census.py`'s argparse defaults, and feeds each distinct pair alone in the test's accepted context.
Read from the text: 26 pairs fed, among them `truncation_scan --min -1` and `--min 0`, `mate_trace --start 64` and
`--needed 18`; 4 not fed, `S426_goldens.txt`'s `--min <3 x 39/40>` and this step's three examples in `DEV_MANUAL.md`.
Each fed pair is in its range.

## Readings, part two

Two runs of `.tuning/coord/S468/p2_drive.sh` on the staged diff `81d85a03`, which each run's start check measured. The
first took the lock at 13:01:02 and passed R0 to R4, then stopped at R5: M2 was read on M1's stale binary, since the
driver restored the source after M1 and did not rebuild `node_share_census`; it now rebuilds after each restore. The
second, `FROM=R5`, took the lock at 13:43:33 and ran R5 to R7, done at 13:43:46.

R1, the base's six tools under the new test: exit 1, `30 failure(s)` in each build, exactly the 30 predicted rows. Each
row ran on to the missing input or the usage, unnamed: `--stride 0` to the base's own usage with exit 2, every other
value taken, the two dump rows to `cannot open` the book; `make_book_max-ply_bad` and `make_book_min-games_bad` exited 134. R2: 3 of 3 in `build`
and `build-tune`, 119 `fast` entries in each, the script `ok` alone, format clean. R3: 26 pairs fed, 0 refused, 4 not
fed. R4: every exit 0 for both binaries; `truncation_scan` 4 rows scanned, none past its own bound; `matches
init_zobrist: yes`; the book 5 entries, 80 bytes; every output and the book byte for byte the same. R5, second run:
the fix `ok` first; M1 failed `node_share_census_hash_bad` and `node_share_census_hash_outside`, M2
`make_book_max-ply_outside`, each exactly its set; the restored tree `ok`. R6: clean, `false 0`. R7: `S414-INDEX-OK`,
provenance covering every path, the staged diff still `81d85a03`.
