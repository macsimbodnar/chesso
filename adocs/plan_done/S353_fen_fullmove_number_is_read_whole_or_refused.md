id:         S353
goal:       a FEN whose fullmove number does not fit the board's field is refused or carried whole, never truncated without a word
accepts:    (1) the audit's reproduction, a fullmove number of 70000 loading as 4464, is a test case red first; (2) the loader either widens the field or refuses the FEN with the reason, whichever leaves `board_t`'s layout and the search's node counts untouched, the choice stated with what it costs; (3) the halfmove clock and every other numeric field of the loader are read for the same truncation and fixed or shown safe, each by a case; (4) `chesso bench` unchanged; both gated builds green; `MANUAL.md`'s FEN paragraph says what is refused
touches:    src/bitboard.cpp, tests/, MANUAL.md, adocs/plan_todo/S460_fullmove_counter_does_not_wrap_on_a_move.md, adocs/plan_todo/S399_tuner_split_reads_the_game_id.md
excludes:   any change to what a legal FEN loads as
decisions:  DEC-171
closes:     2026-12-01_adversarial-F07
blocks:
paused_by:
author:     Opus 5.5 subagent, briefed by the coordinator: written 2026-12-17 on `59377168` in `chesso-s353`
done:       2026-12-17 -- on `59377168` with this tree (`chesso-s353`): the new test red first at the base's `load_FEN`, 2 of 3 cases and 15 of 209 assertions, the audit's case and the four fullmove rows; then green, 3 of 3 and 209 of 209; the 34 fast tests that load a FEN green in `build` and `build-tune`; format clean; `chesso bench` 4299093, the parent's; `tools/search_bench.py` identical to `59377168` at depths 9 and 12 (INV-6); M1 killed (2 cases, 15 assertions), M2 killed (1 case, 4); the refusal's reason is in the log only, and over UCI the line is the generic `does not load`; the full suites are left to the landing gate: the landing commit is made only on a green `tools/gate.sh`, which runs TESTS in both builds and the format check on the tree it holds; perft and the Debug self-play not owed, no shared type or hot path changed; `MANUAL.md` changed, `DEV_MANUAL.md` checked, no change; S460 filed, S399 amended; the coordinator's fast check read once

## Why

`adocs/audit/2026-12-01_adversarial.md`, F07, observed. No game reaches move 65536, so this is filler under DEC-171; a loader that silently
changes what it was given is the class `2026-09-10`'s FEN findings closed elsewhere.

## Work

Part one, 2026-12-17 from 03:13, on `59377168`: text only, no build and no run, the machine held by others.
`touches:` names S460's file, the step this one files, and S399's, which takes `row_ply()`'s `atoi` (below).

**The choice: refuse.** `load_FEN` refuses a fullmove number above 65535 the way it refuses a halfmove clock above
255: `LOG_E` with the field and the FEN, `return false`, and over UCI `load_position()`'s `does not load` line with the
game put back. The number is read by `std::stoul` into an `unsigned long` as before, compared with `UINT16_MAX`, and
only then stored. 0 is still refused by the check below it, now on the whole number.

What each option costs, read from the code:

- `board_t`: `fullmove_counter` is its last field, a `uint16_t` after four one-byte fields. By hand from the field
  list, it sits at offset 216 and `sizeof(board_t)` is 224 with six bytes of tail padding, so a `uint32_t` or even a
  `uint64_t` would still fit in 224 (not measured; no build was allowed). Widening changes the field and its type,
  so it changes the layout accept (2) asks to keep; refusing changes no byte of any struct.
- The hot copies: none grows either way, since the size stays.
- The zobrist key: the counter is not in it (`compute_full_hash`), so neither option moves a key.
- The undo history: `history_entry_t` does not carry the counter. `make_move_impl` raises it with `++` after Black's
  move and `unmake_move_impl` lowers it with `--`, so a wider field would change that code, though not its count.
- `fen`: `generate_FEN` prints `int(board->fullmove_counter)`, so a wider field would print the number whole.
- What is sent: no game reaches move 65536. `POSITION_MAX_PLIES` bounds a `moves` list at 4871 plies, and the
  75-move rule bounds a game far below the field. A large number comes only from a composed or hand-edited FEN.
  python-chess 1.11.2 loads `4k3/8/8/8/8/8/8/4K3 w - - 0 70000` and prints it back whole (run under
  `~/.venv/chess/bin/python -I`), so a GUI could send one.

What refusing gives up: such a FEN, a legal position with a counter the engine never searches on, now "does not
load", where widening would have carried it whole. A wider field would still need a refusal at its own limit, so
widening only moves the bound. Refusing keeps the layout and `make_move` byte-identical, so the node counts cannot
move. Accept (4)'s bench and `tools/search_bench.py` prove that in part two.

**Every numeric field of the loader**, at `59377168` and after this step. Each row is a case in the new test; the
fullmove rows marked red are red at `59377168` by the code, to be observed in part two. `split_string` splits on
runs of whitespace, so no field is empty or starts with a space. `is_uint` admits only `0` to `9`, so `std::stoul`,
which would take a leading space, a sign or a trailing letter, never sees one; `std::isdigit` is the same in every
locale.

| field | input | at `59377168` | after |
|---|---|---|---|
| fullmove | `1`, `7000`, `65535` | loads whole | same |
| fullmove | `0001` | loads as 1 | same |
| fullmove | `0`, `00` | refused, "less then 1" | same |
| fullmove | `65536` | refused, read as 0 | refused, out of range |
| fullmove | `65537` | **loads as 1** (red) | refused |
| fullmove | `70000` | **loads as 4464** (red) | refused |
| fullmove | `4294967297` (2^32 + 1) | **loads as 1** (red) | refused |
| fullmove | `18446744073709551615` (2^64 - 1) | **loads as 65535** (red; `int` -1, then 16 bits) | refused |
| fullmove | `18446744073709551616` (2^64) | refused, `stoul` throws | same |
| fullmove | `-1`, `+1`, `1e3`, `12abc`, `0x10` | refused, `is_uint` | same |
| halfmove | `0`, `255` | loads whole | same |
| halfmove | `00255` | loads as 255 | same |
| halfmove | `256`, `4294967296`, 2^64 - 1 | refused, out of range | same |
| halfmove | 2^64 | refused, `stoul` throws | same |
| halfmove | `-1`, `+1`, `1e3`, `12abc` | refused, `is_uint` | same |
| placement | `44`, `17` on one rank | loads, summed to 8 | same |
| placement | `0`, `9`, `-` | refused, invalid char | same |
| placement | a rank of 16, 9 or 7 | refused | same |
| en passant | `e6`, capturable | loads whole | same |
| en passant | `e3`, nothing to capture | loads, cleared to `-` | same |
| en passant | `e0`, `e9`, `e10`, `e-`, `-3` | refused | same |
| any | five fields, or a trailing space | refused, not six sections | same |
| any | runs of spaces between fields | loads as single spaces | same |

The halfmove clock was already safe: range-checked against `HALFMOVE_CLOCK_MAX`, and `stoul`'s throw caught. The
placement digits are matched one character at a time into a `uint8_t` file counter that is checked after every
character, so it never passes 16. The en passant rank is a single character checked against `'1'` to `'8'`. Only
the fullmove number was cut down. Over UCI, `position fen` with four or five fields appends `0 1` or `1` (S176), so
there a missing clock loads as its default; the last case pins that.

`44` and `17` in a placement load, though python-chess refuses both ("two subsequent digits in position part of
fen"). They are read whole, as the sum, not truncated, and refusing them would change what a FEN loads as, which
`excludes:` keeps out. Reported, not changed.

**The other loaders.** `position fen` over UCI (`command_position()`, `load_position()` in `src/chesso.cpp`) only
gathers the fields and appends missing clocks; it reads no number itself and takes the fix through `load_FEN`. The
engine's book (`src/openings.cpp`) is keyed by hash and reads no FEN. `tools/make_book.cpp` loads a PGN's `FEN` tag
through `load_FEN`, and so do `tools/tuner_trace.hpp`, `tools/corpus_dedupe.hpp`, `tools/mate_trace.cpp`,
`tools/eval_spread.cpp`, `tools/truncation_scan.cpp`, `tools/margin_census.cpp` and `tools/feature_audit.cpp`.
`tools/datagen.cpp` and `tools/pgn_to_positions.cpp` read no FEN: both start from `DEFAULT_POSITION`. **One reader
has its own parse with the same class of fault:** `row_ply()` in `tools/tuner_split.hpp`, for a row without datagen's
ply column, reads the fullmove field with `atoi`, which stops at the first bad character (`12abc` reads as 12),
takes a sign and a leading space, and is undefined past `INT_MAX`. Reported here, not fixed. S365 and S395 own the
tools' option parsing only; S399, which edits the same file, carries it (below).

**The counter in play.** `make_move_impl` raises the counter with `++` after Black's move; `unmake_move_impl` lowers
it; `make_null_move` does not touch it. From 65535 with Black to move, a move wraps it to 0 and the unmake restores
65535. Nothing that searches reads it, so no score or move changes, but `position fen ... b - - 0 65535 moves e8d8`
leaves a board whose `fen` ends in 0, which `load_FEN` refuses. It happens at `59377168` and after this step alike,
since 65535 loads in both: this step's choice does not create it. Filed as S460 in `plan_todo/`.

**The test.** `tests/test_audit_fen_numeric_fields.cpp`, registered under `fast` after
`test_audit_position_unknown_base`. Three cases:

- the audit's reproduction, through `position fen`: after a control that 7000 loads whole and moves the game,
  `... w - - 0 70000` must not leave `... 0 4464`, must print exactly one line, `info string refused [position fen]
  <fen>, does not load`, and must leave the game after 1. e4 as it was (FEN, key and every history entry, S351's
  `game_state`). Red at `59377168` by the code;
- the table above, one row each: `load_FEN`'s verdict and, when it loads, the FEN it prints; then the same FEN by
  `position fen` from the board after 1. e4: a refused row prints exactly the one `does not load` line and leaves the
  game as it was, a loaded row prints nothing and leaves the expected FEN, a state other than the one before;
- an empty field is a missing field: five fields and a trailing space refused, runs of spaces loaded, and over UCI
  five fields loaded with S176's default `1`.

No golden (DEC-142): every expected FEN is the row's input, or its canonical form by a rule of the loader read above.
The one chess fact, that `e6` is capturable in `4k3/8/8/3Pp3/8/8/8/4K3 w - e6 0 1`, is python-chess's
(`has_legal_en_passant()` True, status valid), not read off a board.

**The guard's mutants**, for part two, each a hand edit of `src/bitboard.cpp`, the test target rebuilt and run:

- M1, the new `if (number > UINT16_MAX)` block deleted: the reproduction and the rows 65537, 70000, 2^32 + 1 and
  2^64 - 1 red, 15 assertions as at the base. 65536 stays refused, by the `< 1` check.
- M2, the bound off by one, `number >= UINT16_MAX`: the row 65535 red, 4 assertions.

Not a pruning, reduction or extension rule, so no `tools/mutation_check.py` run is owed (DEC-141 (2)). Neither
`make_move`, `unmake_move`, the generator nor the search is touched, so DEC-141's Debug self-play is not owed by its
letter and the run list does not carry it; perft is not owed either, since no shared type changed.

**Documents.** `MANUAL.md`'s `position` paragraph says the clocks are digits only and what is refused: 0 and above
65535 for the fullmove number, above 255 for the halfmove clock. The refusal shape is the existing `does not load`, so
`test_uci_surface`'s templates do not move. `specs.md`'s sentence on the halfmove clock gains the fullmove number,
in the hand-back's lines file for the coordinator. `DEV_MANUAL.md` checked: it states no FEN refusal and lists no
fast tests by name that this changes; no change.

**Round two of part one, 2026-12-17, on the coordinator's fast check** (`READY FOR ITS RUNS`, no code
defect). Taken: the commit message's sentence on the table now says what each field's rows hold; the run list
expects doctest's own counts, 15 failed assertions at the base and under M1, 4 under M2; S460's accept (2) keeps
only the `moves` refusal, since a saturating `make_move` cannot be undone exactly without a bit `history_entry_t`
does not carry; `row_ply()`'s `atoi` goes to S399 as a dated amendment; the Done line's audit id moved. Kept:
`UINT16_MAX`, not `std::numeric_limits<decltype(board->fullmove_counter)>::max()`, which follows a widened field
but reads less simply (rule 12); the comment above it names the width.

**Owed by part two**, on `59377168` with this tree: (a) the red: the new test registered with `src/bitboard.cpp` as at
`59377168`, the audit's case and the four fullmove rows red, every other row green; (b) the new test and every
test that loads a FEN, in `build` and `build-tune`; (c) `./clang-format.sh --check`; (d) `chesso bench` 4299093, the
parent's; (e) `tools/search_bench.py` identical at depths 9 and 12 against `59377168` (INV-6); (f) M1 and M2 killed.
The full TESTS command in both builds is the coordinator's commit gate.

**Part two, 2026-12-17, on `59377168` with this tree; logs in the coordinator's `.tuning/coord/S353/p2/`.** The
machine was this step's alone from 03:41:13 (`NO_COMPILE` taken) to 03:49:03 (removed); `run.log` ends `RUN-DONE`.

- (a) The red, 03:41:13 to 03:41:24: `src/bitboard.cpp` replaced by `59377168`'s, the test target built in a fresh
  `build`, the binary run: 3 cases, 2 failed; 209 assertions, 15 failed, as predicted. Then `src/bitboard.cpp` back
  from the index, `git diff --quiet` exit 0.
- (b) 03:41:24 to 03:48:41: the 34 fast entries the run list's regex names, green in `build` (162.09 s) and in
  `build-tune` (164.70 s); the new test alone 3 of 3, 209 of 209.
- (c) `./clang-format.sh --check` clean.
- (d) `chesso bench` 4299093 on this tree and on `59377168` built from `git archive`.
- (e) `tools/search_bench.py`, both binaries: depth 9 28235 / 79575 / 27382 nodes, `c3d5` / `e2a6` / `d7c8q`; depth
  12 138177 / 262322 / 114926, `c3d5` / `e2a6` / `d7c8q`; identical (INV-6).
- (f) 03:48:55 to 03:49:03, the mutants: M1, the guard deleted, killed, 2 cases and 15 of 209 assertions red; M2,
  `>=`, killed, 1 case and 4 of 208 assertions red (the 65535 row skips its loaded-FEN check). Restored: 3 of 3,
  209 of 209.
- After the readings, the comments of `tests/CMakeLists.txt` and the test's header say it was observed red at
  `59377168` (comment-only, not rebuilt).
