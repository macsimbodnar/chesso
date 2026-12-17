id:         S460
goal:       a move played from a fullmove number of 65535 with Black to move never leaves the counter at 0, so the engine never prints a FEN it refuses to load
accepts:    (1) the defect first, observed and not assumed: a minimized test sends `position fen 4k3/8/8/8/8/8/8/4K3 b - - 0 65535 moves e8d8`, then `fen`, and is seen red on this step's starting tree, the `fen` reply ending `1 0` and that FEN refused by `position fen`; (2) the `moves` list is refused in S210's shape when a move would push the counter past 65535, with what that costs stated; the fix leaves `board_t`'s and `history_entry_t`'s layout and the search's node counts untouched; (3) every other writer of `fullmove_counter` read for the same wrap and fixed or shown safe, each by a case; (4) `chesso bench` unchanged; `tools/search_bench.py` identical at depths 9 and 12 against the parent (INV-6); both gated builds green; the Debug self-play of four rounds at 4+0.04 with no `Assertion` if `make_move` or `unmake_move` changes (DEC-141); `MANUAL.md` and `specs.md` say what a `moves` list past the counter's limit does
touches:    src/chesso.cpp, tests/, MANUAL.md
excludes:   the loader's fullmove refusal, which is S353's; the halfmove clock, which saturates since S210
decisions:  DEC-171, DEC-208
closes:
paused_by:
author:     Opus 5.5 subagent, briefed by the coordinator: written 2026-12-17 on `e6038d4a` in `chesso-s460`
done:       2026-12-17 -- on `e6038d4a` with this tree (`chesso-s460`): the new cases red first at the base's `src/chesso.cpp`, 2 of 8 cases (4 and 6) and 8 of 262 assertions, the `fen` reply `3k4/8/8/8/8/8/8/4K3 w - - 1 0` seen and refused by `position fen`; then green, 8 of 8 and 262 of 262, with the 7 UCI and position tests green in `build` and `build-tune`; the binary prints the refusal line and leaves the start position; format clean; `chesso bench` 4299093, the parent's; `tools/search_bench.py` identical to `e6038d4a` at depths 9 and 12 (INV-6); M1 killed (cases 4, 5, 6, 11 assertions), M2 killed (cases 4, 5, 6, 10 assertions); the full suites are left to the landing gate: the landing commit is made only on a green `tools/gate.sh`, which runs TESTS in both builds and the format check on the tree it holds; the Debug self-play and `tools/mutation_check.py` not owed, `make_move` and `unmake_move` unchanged and no pruning rule added; `MANUAL.md` changed, `DEV_MANUAL.md` checked, no change; no step filed; the coordinator's fast check read once

## Why

Found by S353 while reading what `make_move` does with the fullmove number (2026-12-17, at `59377168`). `make_move_impl`
raises `fullmove_counter`, a `uint16_t`, after Black's move with a plain `++`, and `unmake_move_impl` lowers it with
`--`. From 65535 with Black to move, a move takes it to 0 and the unmake back to 65535. The search undoes every move it
makes and nothing that searches reads the counter, so no score, move or line changes. What does read it: `fen`, the
board print, and `tools/datagen.cpp`'s `sampled_ply`. A `position fen ... b ... 65535 moves <a black move>` therefore
leaves a board whose `fen` ends in 0, a fullmove number `load_FEN` refuses ("Fullmove number can't be less then 1").
S353 keeps 65535 loadable, the field's largest, so the wrap is the same before and after it; S353's choice does not
create it and its `excludes:` keeps it out.

No game reaches move 65535 (`POSITION_MAX_PLIES` bounds a `moves` list at 4871 plies), so the input is a FEN no game
produces. Filler under DEC-171, behind the next strength step.

## Work

Part one, 2026-12-17 from 04:56, on `e6038d4a`: text only, no build and no run, the machine held by others.

**Where the check stands.** In `command_position()`'s `moves` loop, beside S210's stack guard and after it, before
`try_move()`: if Black is to move and `fullmove_counter` is `UINT16_MAX`, `refuse_moves()` with the token. That is
S210's consequence word for word: `game = previous`, the board the command started from, with every move this line
already played taken back; `pending_base` is never committed, so `initial_position` and `still_in_opening` stay as
they were (S210, S351). The line:

```
info string refused [position moves] <move>, the fullmove number would pass 65535
```

A new template, so `MANUAL.md` describes it before `test_uci_surface`'s list carries it (SURFACE).

**What it costs.** A Black move from 65535 cannot be played over UCI at all: the FEN after it has no fullmove number
the engine loads, so there is nothing to put the engine on. The check stands before legality, as the stack guard does,
so at 65535 with Black to move every token that parses is refused with this reason, a legal move or not; a token that
does not parse is still `does not parse`, which comes first. `make_move` and `unmake_move` are untouched, so
`board_t`, `history_entry_t` and every node count are as they were. Saturating in `make_move` was the other form, and
S353's round two set it aside: an unmake cannot tell a saturated move from a raised one without a bit
`history_entry_t` does not carry.

**Every writer of the counter, and every path that plays moves**, read at `e6038d4a`:

| site | what it does | verdict | case |
|---|---|---|---|
| `make_move_impl`, `++` after Black's move | wraps 65535 to 0 | the only raiser; fixed at the `moves` list | 1, 3 |
| `unmake_move_impl`, `--` after Black's move | 0 back to 65535 | the exact inverse mod 2^16, so any made and undone line restores it | 5 |
| `cleanup_board`, `= 1` | resets the board | no wrap | -- |
| `load_FEN`, the number read | refuses 0 and above 65535 | S353's | S353's 1 and 2 |
| `make_null_move` | does not touch the counter | safe | -- |
| `go`: the search, the PV and mate replays, `first_legal_move`, `validate_book_move`, `check_move_legality` | make and unmake in pairs | safe: none reads the counter (no reader in `search.cpp`, `evaluation.cpp`, `transposition_table.cpp`, `compute_full_hash`, `get_key`), and the root is restored | 4 |
| `bench`, `test` | load their own FENs, fullmove 1 to 55 | cannot reach the limit | -- |
| `fen`, `pb` (`generate_FEN`, `print_nice_board`) | read only | print what the board holds; the refusal keeps 0 off the board | 1 |
| `tools/datagen.cpp`, `sampled_ply` reads the counter | every game from `DEFAULT_POSITION` | bounded: `make_move` refuses a full history, so a game ends by move 2501 | `static_assert` |
| `tools/pgn_to_positions.cpp`, prints `generate_FEN` | from `DEFAULT_POSITION` | bounded as datagen | `static_assert` |
| `src/leaf_walk.cpp`, `finish()` prints `generate_FEN` after its own moves | called by datagen only | bounded as datagen | `static_assert` |
| `tools/make_book.cpp`, a PGN's `FEN` tag then its moves | may wrap the counter | safe: it writes Polyglot keys, moves and weights; `get_key` does not read the counter | 5 |
| `tools/mate_trace.cpp`, a FEN then its moves | may wrap its own board | safe: it prints no FEN of its board; its engine side is `position fen ... moves`, now refused | 1 |
| the tuner (`tuner_trace.hpp`, `tuner_split.hpp`), `corpus_dedupe` and the other FEN readers | load FENs, play no move | cannot wrap | -- |
| Debug `assert`s | none reads the counter | safe | -- |

`tuner_split.hpp`'s `ply_index()` says `make_move()` "only ever advances" the counter. True of what it reads: datagen's
rows, bounded as above.

**The tests**, in `tests/test_audit_fen_numeric_fields.cpp` beside S353's, a second suite; no new binary. Five cases:

1. the reproduction: `position fen 4k3/8/8/8/8/8/8/4K3 b - - 0 65535 moves e8d8` from the board after 1. e4, then
   `fen`: the reply is not `3k4/8/8/8/8/8/8/4K3 w - - 1 0`, the one line is the refusal naming `e8d8`, the game is the
   one after 1. e4 (S351's `game_state`), and `position fen` loads what `fen` printed. Red at `e6038d4a` by the code;
2. the moves that fit: White's move at 65535 (`b - - 1 65535`), Black's move from 65534 (`w - - 1 65535`), and
   White's after it (`b - - 2 65535`): no line printed, the FEN as expected;
3. a refusal mid-list: `b ... 65534 moves e8d8 e1d1 d8e8` names `d8e8`, `w ... 65535 moves e1d1 e8e7` names `e8e7`,
   and both leave the game after 1. e4. Red at `e6038d4a`;
4. a search: the engine's own FEN after 1. e4 with its fullmove number set to 65535 and to 1, each `ucinewgame`,
   `position fen`, `go depth 6`: `fen` after `go` is the root's, and the two searches give the same last node count
   and `bestmove` line;
5. the board level: `make_move` from 65535 takes the counter to 0, `unmake_move` restores the FEN, and the zobrist hash
   and the Polyglot key after the move equal those of the same move from fullmove 1.

A `static_assert` beside them: `1 + HISTORY_MAX_SIZE / 2 < UINT16_MAX`, the bound for the tools that start from the
start position. Every expected FEN is python-chess 1.11.2's (`Board.push_uci`, run under `~/.venv/chess/bin/python
-I -B`, all moves legal, status valid), the counter aside: it prints 65536 where the engine wraps. No golden
(DEC-142): 65535 is the field's largest value.

Counts, stated before any run. After the fix the file holds 8 cases and 262 assertions: S353's 3 and 209, and 53 new
(9, 12, 6, 17 and 9). At `e6038d4a`'s `src/chesso.cpp`: 2 cases red, 1 and 3, and 8 assertions (4 and 4).

**The mutants**, each a hand edit of the new check in `src/chesso.cpp`:

- M1, the bound, `fullmove_counter == UINT16_MAX - 1`: cases 1, 2 and 3 red, 11 assertions (4, 4, 3).
- M2, the side, `active_color == WHITE`: cases 1, 2 and 3 red, 10 assertions (4, 4, 2).

Not a pruning, reduction or extension rule, so no `tools/mutation_check.py` run is owed (DEC-141 (2)). `make_move` and
`unmake_move` do not change, so DEC-141's Debug self-play is not owed and the run list does not carry it.

**Documents.** `MANUAL.md`: the `moves` block gains the fourth shape and its cause, and a paragraph after the halfmove
clock's says where the fullmove number stops, what is refused, and that a search from 65535 is unaffected.
`test_uci_surface`'s template list gains the line after S210's three. `specs.md`'s wording is in the hand-back for the
coordinator. `DEV_MANUAL.md` checked: it states no `moves` refusal and names this test file nowhere; no change.
`tests/CMakeLists.txt`: the existing registration's comment only.

**Owed by part two**, on `e6038d4a` with this tree: (a) the red; (b) the new cases and the UCI and position tests in
`build` and `build-tune`; (c) `./clang-format.sh --check`; (d) `chesso bench` 4299093, the parent's; (e)
`tools/search_bench.py` identical at depths 9 and 12 against `e6038d4a` (INV-6); (f) M1 and M2 killed. The full TESTS
command in both builds is the coordinator's commit gate.

**Round two of part one, 2026-12-17, on the coordinator's fast check** (ready for its runs, no defect). Taken: the
Done line says two of the five cases are red first and that every writer and tool is read and shown safe, not each by
a case; `leaf_walk.cpp`'s `finish()` is a row; `MANUAL.md` says a token that does not parse or that the history has
no room for is refused for that first, and the new paragraph stands before the halfmove clock's, so "The last four
shapes" again follows the clock; the driver's R2 checks the `fen` reply, and a failed restore ends in `RUN-FAILED`.
The two "to be seen red" comments take the observed result after R1.

**Part two, 2026-12-17, on `e6038d4a` with this tree; logs in the coordinator's `.tuning/coord/S460/p2/`.** The
driver started at 05:18:37 and waited for the machine; it held `NO_COMPILE` from 05:33:07 to 05:36:06, and its log
ends `S460-P2 RUN-DONE`.

- (a) The red, 05:33:18 to 05:33:29: `src/chesso.cpp` replaced by `e6038d4a`'s, the test target built and run: 8
  cases, 2 failed (4 and 6); 262 assertions, 8 failed, as predicted. The log shows the `fen` reply
  `3k4/8/8/8/8/8/8/4K3 w - - 1 0` and `refused [position fen] 3k4/8/8/8/8/8/8/4K3 w - - 1 0, does not load`:
  accept (1), observed. Then `src/` back from the index.
- (b) 05:33:29 to 05:35:54: the 7 tests green in `build` (16.03 s) and `build-tune` (15.76 s); the test alone 8 of 8,
  262 of 262 in each. The release binary on a pipe printed
  `info string refused [position moves] e8d8, the fullmove number would pass 65535`, then the start position's FEN.
- (c) `./clang-format.sh --check` clean.
- (d) `chesso bench` 4299093 on this tree and on `e6038d4a` built from `git archive`.
- (e) `tools/search_bench.py`, both binaries: depth 9 28235 / 79575 / 27382 nodes, `c3d5` / `e2a6` / `d7c8q`; depth
  12 138177 / 262322 / 114926, the same moves; identical (INV-6).
- (f) 05:35:59 to 05:36:06, the mutants: M1, the bound, killed, cases 4, 5 and 6 and 11 of 262 assertions red; M2,
  the side, killed, the same cases and 10 assertions. Restored: 262 of 262.
- After the readings, the comments of `tests/CMakeLists.txt` and of the new test block say it was observed red at
  `e6038d4a` (comment only, not rebuilt).
