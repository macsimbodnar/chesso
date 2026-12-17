id:         S461
goal:       `pgn_to_positions` writes a promotion's long-algebraic column with its piece letter, `a7a8q`, as UCI does
accepts:    (1) a promotion and an under-promotion through `pgn_to_positions` print `a7a8q` and `a7a8n` in the third column, held by a case in `tests/test_make_book_tools.sh`; (2) every reader of that column in the tree is read and shown unaffected or changed with it; (3) `DEV_MANUAL.md`'s "Analyse a game" and the tool's header comment say what the column holds
touches:    tools/pgn_to_positions.cpp, tests/test_make_book_tools.sh, DEV_MANUAL.md
excludes:   the SAN parser, which is S348's; the other columns
decisions:  DEC-171, DEC-023
closes:
blocks:
paused_by:
author:     Opus 5.5 subagent, briefed by the coordinator: written 2026-12-17 on `72bf2048` in `chesso-s461`
done:       2026-12-17 -- on `72bf2048` with this tree (`chesso-s461`): case 16 red first at the base's `tools/pgn_to_positions.cpp`, four `FAIL: lan` lines, the promotions read `a7a8`, `a7a8`, `a7b8`, `b2c1`, nothing else failing; then green, `test_make_book_tools` 1 of 1 in `build` and `build-tune`, the tool printing `a7a8q` for `a8=Q` and `a7a8n` for `a8=N`; format clean; M1 (no letter) and M2 (upper case) killed, four lines each, green after the restore; every reader of the column read, none changed; the full suites are left to the landing gate: the landing commit is made only on a green `tools/gate.sh`, which runs TESTS in both builds and the format check on the tree it holds; no bench or `tools/search_bench.py`, no file under `src/` changes; the Debug self-play and `tools/mutation_check.py` not owed, no `make_move`, generator or search change and no pruning rule; `DEV_MANUAL.md` changed, `MANUAL.md` checked, no change; no step filed

## Why

Found while doing S348, by reading `tools/pgn_to_positions.cpp`: the third column is built as
`index_to_str(MOVE_FROM(move)) + index_to_str(MOVE_TO(move))`, so `a8=Q` and `a8=N` both print `a7a8`. The file's
header calls the column `lan`. One reader in the tree compares it, `adocs/data/S348_replay.py`, and it already
takes the column with or without the letter; `tools/analyse_game.py`, `tools/error_profile.py` and
`adocs/data/S379_oracle.py` read it into a tuple and do not use it. So this is filler under DEC-171: tools, not
play, and no recorded number rests on it.

## Work

Part one, 2026-12-17 from 06:10, on `72bf2048`: text only, no build and no run, the machine held by others.

**The change.** `tools/pgn_to_positions.cpp` builds the third column with `uci_move_to_algebraic()`, the printer
`bestmove` and `pv_to_string()` use, from a `uci_move_t` of `MOVE_FROM`, `MOVE_TO` and `MOVE_PROMOTED`, the same
three fields `pv_to_string()` takes. No second printer: `chesso.cpp` is in `chesso_engine`, which the tool links, and
`make_book` already includes `uci.hpp` the same way. Castling stays the king's move, `e1g1`, as the generator encodes
it. The tool's header and `DEV_MANUAL.md`'s "Analyse a game" now say what each column holds.

**The readers**, read at `72bf2048`:

| reader | what it does with the column | verdict |
|---|---|---|
| `adocs/data/S348_replay.py` | compares it with python-chess's `uci`, accepting `uci` or `uci[:4]` | unaffected |
| `tools/analyse_game.py` | reads it into a tuple, never prints or compares it | unaffected |
| `tools/error_profile.py` | reads it into a tuple, uses only the FEN and the phase | unaffected |
| `adocs/data/S379_oracle.py` `converter_rows()` | splits it off and drops it | unaffected |
| `S379_oracle.py` `fast_converter()` | a stub; plants `m.uci()[:4]`, the old shape | only `converter_rows()` reads it |
| `tests/test_make_book_tools.sh` case 5 | `e2e4` in the first row | unaffected, no promotion |
| `S380_stage.sh`, `tests/test_s380_stage.py` | ask only that the tool is executable, or plant a stub | unaffected |
| `S024_census_run.py`, `S292_census.py`, `S126_boundary.sh`, `S267_reading.sh`, C++ tests | prose only | unaffected |

**The test**, case 16 of `tests/test_make_book_tools.sh`: the whole third column of four constructed games, compared
as one string. `a8=Q` and `a8=N` (accept (1)), the capture-promotion `axb8=R` and Black's `bxc1=N`. The other moves
include pawn captures and a push to the seventh rank, so a letter where none belongs fails too. Each expected column
is python-chess 1.11.2's `Move.uci()` per move, under `~/.venv/chess/bin/python -I -B`; all four lines parse and end
valid. The case's shell logic was dry-run against a python-chess stub of the tool, not the tool: the full form passes,
the four-character form and the upper-case form each fail all four games.

Stated before any run. At `72bf2048`'s `tools/pgn_to_positions.cpp`: the script exits 1 with exactly four `FAIL: lan`
lines, one per game, and `4 failure(s)`; nothing else fails. With this tree: `ok`, exit 0. The mutants, each a
hand edit of the tool's column: M1, no letter (the base's two lines back): four `FAIL: lan` lines; M2, the letter
upper-cased on a promotion: four `FAIL: lan` lines.

Owed by part two: the red; the test green in `build` and `build-tune`; `./clang-format.sh --check`; M1 and M2
killed. No file under `src/` changes, so no bench and no `tools/search_bench.py`. Not the search, the generator or
`make_move`, so DEC-141's second tier is not owed. The full TESTS command is the coordinator's commit gate.

**Part two, 2026-12-17, on `72bf2048` with this tree; logs in the coordinator's `.tuning/coord/S461/p2/`.** The
driver started at 06:16:47 and waited for the machine; it held `NO_COMPILE` from 06:36:07 to 06:36:27, and its log
ends `S461-P2 RUN-DONE`.

- R1, the red: `tools/pgn_to_positions.cpp` replaced by `72bf2048`'s, the two tools built, the script run: exit 1,
  four `FAIL: lan` lines, one per game, the columns ending `a7a8`, `a7a8`, `a7b8`, `b2c1`; `4 failure(s)`; no other
  property failed. As predicted. Then `tools/` back from the index.
- R2: `test_make_book_tools` green in `build` and `build-tune`, 1 of 1; the script alone printed `ok`. The tool on
  `... a7 Rb4 a8=Q` printed `a8=Q` and `a7a8q` in its eleventh row, and `a8=N` and `a7a8n` with `a8=N`.
- R3: `./clang-format.sh --check` clean.
- R4: M1, no letter, killed, four `FAIL: lan` lines ending `a7a8`, `a7a8`, `a7b8`, `b2c1`; M2, the letter upper-cased,
  killed, four lines ending `a7a8Q`, `a7a8N`, `a7b8R`, `b2c1N`. Restored: `ok`.
