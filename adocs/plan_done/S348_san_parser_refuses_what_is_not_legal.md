id:         S348
goal:       the SAN parser returns a move only if it is legal in the position and is the move the text names, so the book builder and the position extractor never apply another one
accepts:    (1) F01: `algebraic_to_move()` refuses `O-O` and `O-O-O` wherever castling is not legal -- the right gone, a square between occupied, the king in check or crossing an attacked square -- and `tests/test_audit_san_parser.cpp`'s seven refusals, red at `d10092f`, are green; `printf 'O-O\n' | pgn_to_positions` from the start position exits non-zero and prints no position; (2) F03: a move with both file and rank disambiguation, `Qh4e1` in the audit's position, comes back as that queen's move and the test's case for it is green; (3) the audit's test file is registered in `tests/CMakeLists.txt` under the fast label, its preconditions kept; (4) `make_book` and `pgn_to_positions` are read for every other way a SAN string could be applied without the generator having produced it, and what is found is fixed here if it is this defect and reported if it is another; (5) no book or corpus the tree records was built from a line the old parser misread: the recorded inputs are replayed through the fixed parser and the count of lines that now refuse is reported, zero or not; (6) `chesso bench` unchanged, `No functional change` for the engine; both gated builds green
touches:    src/bitboard.cpp, src/bitboard.hpp, tools/make_book.cpp, tools/pgn_to_positions.cpp, tests/test_audit_san_parser.cpp, tests/test_make_book_tools.sh, tests/assets/san_grammar.tsv, tests/assets/san_round_trip.tsv, tests/CMakeLists.txt, adocs/data/S348_san_oracle.py, adocs/data/S348_replay.py, adocs/data/README.md, adocs/plan_todo/S461_pgn_to_positions_promotion_letter.md, DEV_MANUAL.md
excludes:   the UCI move parser, which reads coordinate moves; PGN features the tools do not claim (comments, variations, NAGs)
decisions:  DEC-171, DEC-023, DEC-148, DEC-142
closes:     2026-12-01_adversarial-F01, 2026-12-01_adversarial-F03
blocks:
paused_by:
author:     Opus 5.5 subagent, briefed by the coordinator: part one written 2026-12-17 on `1840df9c`
done:       2026-12-17 -- part two on `1840df9c` with this tree (`chesso-s348`), logs in the coordinator's `.tuning/coord/S348/p2/`: the audit's test red first on the parent, 2 of 2 cases and 9 of 77 assertions; then green with S348's three cases, 5 of 5; the five fast tests that read SAN green in `build` and `build-tune`, and `./clang-format.sh --check` clean; `chesso bench` 4299093, the parent's; `tools/search_bench.py` identical to the parent at depths 9 and 12 (INV-6); the grammar and 16920 generated tokens through both binaries, 0 differences in no class; the recorded inputs replayed, 51730 games, 0 lines now refuse, 0 differ; the book rebuilt byte-identical; 14 of 14 mutants killed; no Debug self-play owed (DEC-141: generator, make/unmake and search untouched); then moved onto `e6038d4a`, every hunk clean; the suites are the landing gate's: the landing commit is made only on a green `tools/gate.sh`, which runs TESTS in both builds and the format check on the tree it holds, the merged one

## Why

`adocs/audit/2026-12-01_adversarial.md`, F01 and F03, both observed. The parser returns the castling move for `O-O` and `O-O-O` without asking
the generator whether it is legal, and both tools then apply it: `pgn_to_positions` prints `RNBQ1RK1 b kq - 1 1`
for `O-O` from the start position and exits 0. A queen move written with file and rank, `Qh4e1`, comes back as
another queen's move. CLAUDE.md sends every "get this position onto a board" job through `pgn_to_positions`, so a
wrong position there is a wrong answer to a chess question, silently. `2026-09-03_adversarial-F02`'s closure was
partial: the castling path is what it left. Filler under DEC-171: tools, not play. The two findings share one
function and one test file, so one step closes both, each by its own accept.

## Work

**Part one, 2026-12-17, on `1840df9c`, text only: the machine was held by other steps.** Nothing below was compiled
or run but python-chess and the scripts named; part two takes every reading.

**The callers, read.** `algebraic_to_move()` is called by `tools/make_book.cpp` (`build`), by
`tools/pgn_to_positions.cpp`, and by tests: `tests/test_chesso.cpp` and `tests/test_audit_san_parser.cpp`. Nothing
in `src/` calls it, and the UCI path reads coordinate moves through its own parser. So the engine's play cannot
move, and `chesso bench` must stay 4299093.

**The form chosen: read the token, then scan the generated moves.** `parse_san()` reads the token into a piece, a
destination, the origin's file and rank, a capture mark and a promotion. `algebraic_to_move()` then scans
`generate_moves()`, which returns legal moves only, and returns the one move that fits, or 0 with a reason: `not a
SAN move`, `no legal move matches it`, `more than one legal move matches it`. Castling tokens become a king move to
g1, c1, g8 or c8 with the castling flag and go through the same scan, so F01's early returns are gone.

The token is read as before, DEC-148 to the letter: the trailing marks stripped, `O-O` and `O-O-O` exact, the first
character a piece or a file letter, every `x` after it the capture mark, the character after the first `=` the
promotion and the rest after `=` dropped, the destination the last two characters left. Only the origin is read
otherwise: walking back from the destination, the first file and the first rank met, anything else skipped. The
old walk went forward and stopped at the first file letter followed by a rank, so it read nothing of `Qh4e1` (F03)
and `Nd4f5`. The old function was 283 lines; the new code is 138, a struct and one helper included, and no lambda.
`bitboard.cpp` loses 248 lines and gains 103.

`generate_moves()` is legal-only (INV-1, held by perft in `test_movegen`, `test_perft` and `bench_movegen`), and
the old `is_move_legal()` call inside the scan was membership in that same list, so dropping it loses no check. The
round-trip case also ties python-chess's legal count to the generator's in seventeen positions.

Patching the old parser instead, as the audit suggests, would send the two castling tokens into the scan and take
the disambiguation from what stands between piece and destination. That is this form less the struct; the scan
for exactly one match, which closes the ambiguous case, would have to be added to it either way.

**Ambiguity.** Today the scan returns the first generated move that fits, in square order from a8: `Nd2` with
knights on b1 and f1 is b1d2, `Nf5` with four knights is d6f5. After: refused, `more than one legal move matches
it`. A SAN writer never emits an ambiguous token, so a real one means a broken or hand-written PGN. python-chess
refuses the same tokens (`AmbiguousMoveError`).

**Round two, 2026-12-17.** A first draft also refused letters and digits with no place in SAN between piece and
destination (`NNf3`) and newly read `0-0`, `a8Q` and `Nf3.`; it was dropped for DEC-148, which no one has lifted.
A second draft also kept the old forward walk as a filter, so that nothing refused would be newly read; it was
dropped in round three, when the coordinator admitted one newly read class: a token naming its full origin square
with a stray character before it, `Q1b2d4`, which is F03's full origin under DEC-148's tolerance.

**What is read, today and after.** No form the old parser read is newly refused as syntax, and the one form newly
read is a full origin square after a stray character (F03). The full table is `tests/assets/san_grammar.tsv`, 94
rows. Its third column is the parser's contract, written by hand in `adocs/data/S348_san_oracle.py`; python-chess's
reading stands beside it as the check, and a row where the two differ carries a note. Today's column below is read
from the old code and from a Python port of it, and R7's probe confirms it from the binaries.

| form | example | today and after |
|---|---|---|
| castling | `O-O`, `O-O-O`, `O-O+` | read; after, only where castling is legal |
| castling with zeros | `0-0` | refused |
| check, mate and annotation marks | `e4+`, `Qxf7#`, `e4!?` | dropped, not verified |
| promotion with `=` | `a8=Q`, `axb8=N` | read |
| promotion without `=`, or in brackets | `a8Q`, `a8(Q)` | refused |
| promotion letter lower case or a king | `a8=q`, `a8=K` | refused, no move to the last rank without one |
| capture with `x` | `Nxf3`, `exd5`, `ed5x` | read; the mark must match the move |
| pawn capture with no `x` or no file | `ed5`, `xd5` | refused |
| file, rank, or both | `Nbd2`, `N1f3`, `Qh4e1` | read; file and rank together read right only after |
| characters inside that are neither file nor rank | `N.f3`, `NNf3`, `Ng1-f3` | skipped (DEC-148) |
| a file or rank before the one nearest the destination | `Nfbd2`, `Nd46f5`, `Q1b2d4` | skipped after; today it bound, and `Q1b2d4` was refused |
| anything after the destination but `=` and marks | `Nf3.`, `exd6e.p.` | refused |
| null move | `--`, `Z0`, `0000` | refused |

**Every grammar token whose reading changed**, with its class:

| position | token | today | after | class |
|---|---|---|---|---|
| start | `O-O`, `O-O-O` | e1g1, e1c1 | refused | not legal |
| start | `g1f3` | f2f3 | refused | not legal: no pawn on g1 |
| knights b1, f1 | `Nd2`, `N1d2` | b1d2 | refused | more than one move |
| queens e4, h4, h1 | `Qh4e1`, `Qh4-e1` | e4e1 | h4e1 | another move than the one named |
| queens e4, h4, h1 | `Qe1`, `Qhe1`, `Q4e1` | e4e1, h4e1, e4e1 | refused | more than one move |
| queens b2, b6, f2, f6 | `Qb2d4` | b6d4 | b2d4 | another move than the one named |
| queens b2, b6, f2, f6 | `Qfb2d4` | f6d4 | b2d4 | another move than the one named |
| queens b2, b6, f2, f6 | `Q1b2d4` | refused | b2d4 | the full origin it names is now read (F03) |
| knights d4, d6, h4, h6 | `Nd4f5`, `Nh6f5` | d6f5 | d4f5, h6f5 | another move than the one named |
| knights d4, d6, h4, h6 | `Nf5`, `Ndf5`, `N4f5` | d6f5, d6f5, d4f5 | refused | more than one move |

Over the table: 6 another move, 8 more than one, 3 not legal, 1 full origin now read, 76 the same. Beyond it, R7
puts every printable ASCII character into every interior position of 75 real moves, 16920 tokens, through both
binaries and classes each difference. The Python ports gave 16547 the same, 175 another move, 186 not legal, and 12
full origins now read, every one `Qcb2d4` with `c` a stray file or rank, from `Q1b2d4` to `Qhb2d4`; none in no
class. R7 prints the last class's list. A difference in no class is a defect of the new parser and fails the run.

**What the two tools do on a refusal.** `pgn_to_positions` prints `could not parse '<token>' at ply <n>: <reason>`
on stderr and exits 1. The lines it printed for the plies before stay on stdout; the caller checks the exit status.
`tools/error_profile.py` does (`convert()` drops the game on a non-zero exit); `tools/analyse_game.py` reads a file a
person wrote, so `DEV_MANUAL.md`'s "Analyse a game" now says to check the exit first. `make_book build` reports
`game <n> cut short: cannot parse '<token as written>' at ply <n>: <reason>` for the first twenty, refuses the build
and writes nothing unless `--allow-cut-short`, as since S174. Only the reason is new.

**Accept (4): other ways a SAN string reaches the board.** In both tools the only path from movetext to the board is
`algebraic_to_move()` then `make_move()`. `make_book` also loads a `[FEN]` tag through `load_FEN()`, which is not SAN
and is S353's area. `pgn_to_positions` starts from the start position only. With the parser returning a generated
move or 0, nothing else applies a move the generator did not produce. `make_move()` still refuses only a full history
stack, and both tools' "cannot play" and "illegal" branches stay for that case.

**Accept (5): the recorded inputs.** Read from `adocs/data/S385_provenance.py`, `DEV_MANUAL.md`, `adocs/data/README.md`
and the steps that ran the tools (S016, S018, S146, S175, S379):

| input | built through the parser | on this machine |
|---|---|---|
| `books/8moves_v3.pgn`, 34700 games | `src/openings.bin` by `make_book` (S146, S175) | yes, sha256 `5835239f…`, the pin |
| `adocs/data/S018_match.pgn`, 210 games | `S018_raw.tsv` by `tools/error_profile.py` through `pgn_to_positions` | yes, tracked |
| `adocs/data/S028_match.pgn`, 120 games | `S028_raw.tsv`, the same way | yes, tracked |
| S379's three frames, `.tuning/s152_gauntlet_20261202_133616/games.pgn`, `.tuning/s152_second_20261202_175610/games.pgn`, `.tuning/s375_ext_10_0.2_20261203_125817/games.pgn`, 6012, 6012 and 4676 games | S379's sampled games by `pgn_to_positions`, cross-checked by python-chess, 0 refused in each reading | yes, sha256 equal to the readings' `b3dbdfcc…`, `5e06ee39…`, `5c28c994…` |

None is missing. S016's one game was never kept. The other PGNs under `adocs/data/` (S021, S068, S076, S087, S088,
S105, S198, S219) are match records no recorded result read through the parser; S024 and S292 read theirs with
python-chess, because those games start from a `[FEN]` tag. The archive was not opened: every input these rows
name is already on disk. `adocs/data/S348_replay.py` replays all
51730 games through `pgn_to_positions` built at `1840df9c` and at this step, compares exit status and output line by
line, and has python-chess replay the same tokens as a third reader against the new output. Expected: no line
differs and python-chess agrees on every ply; any difference is listed with game, ply, token and the three readings.
The shipped book is rebuilt by the new `make_book` and must keep sha256 `77f47f1b…db06b58`.

**Tests.** `tests/test_audit_san_parser.cpp` keeps the audit's two cases unchanged and is registered under `fast`,
beside `test_audit_polyglot_key`. Three cases added:

- the grammar table, `tests/assets/san_grammar.tsv`, 94 tokens: each gives the move or the reason the table states,
  a move leaves `reason` empty, each of the four outcomes is reached, and a row where python-chess reads otherwise
  carries a note;
- python-chess's SAN for every legal move of seventeen positions, `tests/assets/san_round_trip.tsv` (445 moves),
  reads back as that move, and each position's row count equals the generator's move count; the positions hold
  three queens, four queens, three bishops and four knights needing file and rank, a pinned knight, castling both
  ways for both colours, en passant and promotions for both colours, mates, and Kiwipete;
- the engine's own `move_to_algebraic()` over the same positions reads back as the move it was written for.

Both tables are goldens (DEC-142): `adocs/data/S348_san_oracle.py write` writes them with python-chess 1.11.2, and
`test_s348_san_oracle` (`--check`) re-derives them and compares byte for byte, skipped (77) without python-chess.
`tests/test_make_book_tools.sh` gains property 14, an illegal `O-O` through both tools (no book; no position printed,
exit non-zero; both naming token and reason), and 15, `Qh4e1` from a FEN tag building the entry h4e1 and `Qe1`
refused as ambiguous.

Checked before any build, with python-chess only: a line-for-line Python port of the new parser
(`.tuning/coord/S348/port.py`, scratch) agrees with all 94 grammar rows and all 445 round-trip rows, and with
python-chess on all 2622 SAN moves of the JSON fixtures that `tests/test_chesso.cpp` applies through the parser.

**Mutants**, one per guard, as patches for part two (R9); each names the rows expected to kill it, checked first
against a Python port with each mutant as a switch (scratch): M01 castling returned before the scan (the audit's
first case, `O-O` from the start, property 14); M02 the castling-flag comparison dropped (`Kg1`); M03 the origin's
rank ignored (`Qh4e1`) and M04 its file (`Nbd2`); M05 `matches >= 1` (`Nd2`); M06 the capture comparison dropped
(`Nxf3`); M07 the promotion comparison dropped (`a8=Q`); M08 the piece comparison dropped (`Nf3`); M09 the
first-character test for a pawn dropped (`.Nf3`); M10 the walk's file guard dropped, so the last file met counts
(`Nfbd2`, `Qfb2d4`), and M11 its rank guard (`Nd46f5`, `Q1b2d4`); M12 the trailing-mark strip dropped (`O-O+`); M13
`x` kept in the body (`ed5x`); M14 the promotion not cut at `=` (`a8=Q`). Not a pruning, reduction or extension
rule, so no `tools/mutation_check.py` run is owed (DEC-141 (2)); nor is the Debug self-play: the generator,
`make_move`, `unmake_move` and the search are not touched.

**Documents.** `DEV_MANUAL.md`: the book section states the new contract, "Analyse a game" says the reason is printed
and the earlier lines stay, and the python-chess paragraph counts four tests. `MANUAL.md` checked: it names
`make_book` once, for the book's origin, and nothing this step changes. `adocs/specs.md`: a sentence for the
coordinator in the hand-back; DEC-148's sentence stays.

**Found beside it.** `pgn_to_positions` writes the long-algebraic column of a promotion without its piece letter
(`a7a8`, not `a7a8q`): filed as S461. The one reader that compares that column is this step's
`adocs/data/S348_replay.py`, which takes it with or without the letter.

**Part two, starts.** The driver's first start, 2026-12-17 04:39, stopped at R1 on its own pattern, not on a
reading: the red was the one expected (7 castling refusals, `Qh4e1` read back as e4e1, `CHECK( 36 == 39 )`), but
the log's line carries `print_move`'s piece glyph and the driver matched the text without it (`p2/drive_1.log`). A
second start was stopped by hand in R2 while the driver's other patterns were read against their sources
(`p2/drive_2.log`). The third start is the reading.

**Part two, 2026-12-17 04:41 to 04:47, on `1840df9c`**, under the coordinator's lock, one driver running the run
list in order (`.tuning/coord/S348/p2_drive.sh`, logs beside it in `p2/`):

- R1, the red: the audit's file against the parent's parser, 2 of 2 cases red, 9 of 77 assertions: the 7 castling
  refusals each `came back as e1g1` or `e1c1`, `Qh4e1, written for h4e1, read back as e4e1` and `CHECK( 36 == 39 )`.
- R2: both builds clean under `-Werror`; `test_audit_san_parser`, `test_s348_san_oracle`, `test_make_book_tools`,
  `test_chesso` and `test_s379_oracle` green in `build` and `build-tune`, 5 of 5 each, none skipped; the audit file
  5 of 5 cases. R3: `./clang-format.sh --check` clean.
- R4: `chesso bench` 4299093 for S348 and for the parent. R5: `tools/search_bench.py` at depths 9 and 12, node
  counts and best moves identical to the parent's in all three positions (INV-6).
- R6: the parent reads `O-O` from the start as e1g1 and prints the `RNBQ1RK1` board, exit 0; S348 prints nothing,
  `could not parse 'O-O' at ply 0: no legal move matches it`, exit 1; `e4 e5 O-O Nf6` prints plies 0 and 1 and
  refuses ply 2, exit 1.
- R7, old against new from the binaries: the grammar's 94 tokens read as the contract (0 differences); by class 6
  another move, 8 more than one move, 3 not legal, 1 full origin now read, 76 the same; the 16920 generated tokens
  175 another move, 186 not legal, 12 full origins now read, 16547 the same; 0 in no class. Every full origin now
  read is `b2d4` among the four queens of `k7/8/1Q3Q2/8/8/8/1Q3Q2/7K w - - 0 1`, from `Q1b2d4` (grammar and
  generated), `Q3b2d4`, `Q4b2d4`, `Q5b2d4`, `Q7b2d4`, `Q8b2d4`, `Qab2d4`, `Qcb2d4`, `Qdb2d4`, `Qeb2d4`, `Qgb2d4`
  and `Qhb2d4`: a stray file or rank before the square the token names.
- R8, accept (5): `adocs/data/S348_replay.txt`, 51730 games and 2626995 plies over the six inputs, refused by
  neither parser, read identically by both, and python-chess agreeing on every move and board: 0 lines now refuse.
  The shipped book rebuilt by S348's `make_book`: `games cut short 0`, 172232 entries, sha256 `77f47f1b…db06b58`,
  the committed file's.
- R9: 14 of 14 mutants killed, M01 also by `tests/test_make_book_tools.sh` (6 FAIL lines); green after restoring.

The worktree was then moved onto `e6038d4a` (S353 and S438 landed) with the diff applied by `git apply --3way
--index`, every hunk clean; the runs above are on `1840df9c`.
