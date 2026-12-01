id:         S348
goal:       the SAN parser returns a move only if it is legal in the position and is the move the text names, so the book builder and the position extractor never apply another one
accepts:    (1) F01: `algebraic_to_move()` refuses `O-O` and `O-O-O` wherever castling is not legal -- the right gone, a square between occupied, the king in check or crossing an attacked square -- and `tests/test_audit_san_parser.cpp`'s seven refusals, red at `d10092f`, are green; `printf 'O-O\n' | pgn_to_positions` from the start position exits non-zero and prints no position; (2) F03: a move with both file and rank disambiguation, `Qh4e1` in the audit's position, comes back as that queen's move and the test's case for it is green; (3) the audit's test file is registered in `tests/CMakeLists.txt` under the fast label, its preconditions kept; (4) `make_book` and `pgn_to_positions` are read for every other way a SAN string could be applied without the generator having produced it, and what is found is fixed here if it is this defect and reported if it is another; (5) no book or corpus the tree records was built from a line the old parser misread: the recorded inputs are replayed through the fixed parser and the count of lines that now refuse is reported, zero or not; (6) `chesso bench` unchanged, `No functional change` for the engine; both gated builds green
touches:    src/bitboard.cpp, tools/make_book.cpp, tools/pgn_to_positions.cpp, tests/test_audit_san_parser.cpp, tests/CMakeLists.txt, DEV_MANUAL.md
excludes:   the UCI move parser, which reads coordinate moves; PGN features the tools do not claim (comments, variations, NAGs)
decisions:  DEC-171, DEC-023
closes:     2026-12-01_adversarial-F01, 2026-12-01_adversarial-F03
blocks:
paused_by:
author:
done:

## Why

`adocs/audit/2026-12-01_adversarial.md`, F01 and F03, both observed. The parser returns the castling move for `O-O` and `O-O-O` without asking
the generator whether it is legal, and both tools then apply it: `pgn_to_positions` prints `RNBQ1RK1 b kq - 1 1`
for `O-O` from the start position and exits 0. A queen move written with file and rank, `Qh4e1`, comes back as
another queen's move. CLAUDE.md sends every "get this position onto a board" job through `pgn_to_positions`, so a
wrong position there is a wrong answer to a chess question, silently. `2026-09-03_adversarial-F02`'s closure was
partial: the castling path is what it left. Filler under DEC-171: tools, not play. The two findings share one
function and one test file, so one step closes both, each by its own accept.
