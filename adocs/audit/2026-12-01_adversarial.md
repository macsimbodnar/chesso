# Adversarial audit — d10092f772fce3e6828116f7a7ff6d176cfc9375

Audited 2026-12-01 against `d10092f772fce3e6828116f7a7ff6d176cfc9375`.

Type: adversarial. Scope: the repository's code at that commit, and verdicts on
prior findings.

## How this was done, and what was not

- **Read first, run after.** `.tuning/coord/NO_COMPILE` existed from the start
  of the audit until 01:07 on 2026-12-01 (S124 part B's SPRT was playing), so
  every finding was first made by reading the code. Once the flag was gone, a
  Release build was configured in a scratch directory outside the tree
  (`cmake -S . -B <scratch> -DCMAKE_BUILD_TYPE=Release`, g++ 13.3.0, targets
  `chesso_engine`, `chesso`, `pgn_to_positions`), with the flag checked
  before each command. That binary answers
  `id name Chesso d10092f-dirty native` and `bench` prints **4707943**, the
  signature HEAD records. `-dirty` is the coordinator's uncommitted `adocs/`
  edits: `git diff HEAD -- src tools tests cmake CMakeLists.txt` is empty.
- **Run:** F01, F03, F05, F06, F07, F08, each from the command or test its
  finding gives. **Not run:** F02 (needs a rating match) and F04 (needs the
  gate's own builds); both are from the scripts' text. The fast suite was not
  run.
- Chess facts are python-chess 1.11.2's (`~/.venv/chess/bin/python -I`), not
  read off a board by eye. Each is quoted where it is used.
- Four regression tests were written, formatted with `clang-format-22`, and
  left **unregistered** in `tests/CMakeLists.txt`, as the earlier audits left
  theirs. Each was compiled by hand against the scratch `libchesso_engine.a`
  (`g++ -std=c++20 -O2 -DNDEBUG -Wall -Wextra -Werror`) and **observed red at
  `d10092f`, its preconditions green**. They are named in their findings.
- Read in full: `src/search.cpp` (quiescence, `negamax_at`, the mate walk,
  `search`), `src/chesso.cpp`, `src/bitboard.cpp`, `src/transposition_table.*`,
  `src/correction_history.hpp`, `src/data_structures.hpp`, `src/main.cpp`,
  `src/utils.cpp`, `tools/gate.sh`, `tools/datagen.cpp`,
  `tools/datagen_rules.hpp`, `tools/forfeit_report.py`,
  `tools/search_bench.py`. Read in part: `src/evaluation.cpp` (the pawn table,
  the shelter slot, the storm, stage two's tail, the lazy shortcut),
  `src/openings.cpp`, `src/leaf_walk.cpp`, `src/search_params.hpp` (the table),
  `rating.sh`, `fastchess.sh`, `tests/test_invariants.cpp`,
  `tests/test_chesso.cpp`, `tests/test_gate_script.sh`.
- Not read: `tools/tuner*.{cpp,hpp}`, `tools/feature_audit.cpp`,
  `tools/spsa_driver.py`, `tools/ledger.py`, `tools/mutation_check.py`,
  `tools/gate_extra.sh`, `build_release.sh`, most of `tests/`, and the body of
  the evaluation's term families. No finding and no clean bill is given for
  them.

## Verdict

Eight findings, none in the engine's play. The search, the generator,
`make_move`/`unmake_move`, the table and the UCI command layer were read
adversarially and gave nothing demonstrable. What was found sits at the edges:
the SAN parser the offline tools read games through, the two scripts that
attribute a measurement to a commit, one rule in the corpus generator, two
input paths that change a value without saying so, and one rule of the
shipped protocol text that the command reader does not follow.

| id | severity | one line |
|---|---|---|
| F01 | medium | the SAN parser returns `O-O` / `O-O-O` without asking whether castling is legal |
| F02 | medium | `rating.sh` never asks its own candidate binary what it is |
| F03 | low | the SAN parser drops a file-and-rank disambiguation and returns another piece's move |
| F04 | low | `tools/gate.sh <ref>` benches the working tree, and `--build-parent` reuses a cached binary unchecked |
| F05 | low | a `position` with an unknown base token applies its moves to the old board |
| F06 | low | datagen labels a mate on the hundredth halfmove a draw |
| F07 | low | a FEN fullmove number above 65535 is truncated in silence |
| F08 | low | tokens separated by a tab are one token, so the line is dropped |

## Findings

### 2026-12-01_adversarial-F01 — medium — the SAN parser returns `O-O` and `O-O-O` without asking whether castling is legal, and both tools then apply the move

Status: closed -- S348, 2026-12-17: algebraic_to_move() returns the one generated legal move a token names, castling included, or 0 with a reason; tests/test_audit_san_parser.cpp, red at `1840df9c` in its castling case, 7 of 7 refusals, green; `printf 'O-O\n' | pgn_to_positions` exits 1 and prints no position. Previously: planned -- S348

**Evidence.** `src/bitboard.cpp:2793-2838`: `algebraic_to_move()` matches the
two castling tokens first and returns
`NEW_MOVE(e1|e8, g1|c1|g8|c8, king, ..., castling)` from the side to move
alone. The scan of the legal list that every other token must match
(`src/bitboard.cpp:2992-3032`, `return 0` when nothing matches) is below both
returns and is never reached. Nothing on the path reads the castling rights,
the squares between, or whether a king or rook is there.

Both callers test only for 0 and then play the move:
`tools/pgn_to_positions.cpp:32-49`, `tools/make_book.cpp:399-401`.
`make_move()` is not a legality test (`src/bitboard.cpp:1089-1092`, "every
caller feeds this function a generated move"); its one refusal is a full
history stack (`:933`). Every piece update is an xor.

Traced by hand through `make_move_impl` for `O-O` on the start position, in a
Release build: the king's `move_piece` toggles e1 and g1 in the white
occupancy, so g1 reads empty while the knight's bitboard still holds it and
`squares[g1]` holds the king; the rook's `move_piece` does the same to h1 and
f1 over the bishop. The board is rewritten, `make_move` returns true. A Debug
build asserts instead.

python-chess on the same tokens: `O-O` and `O-O-O` are `IllegalMoveError` on
the start position, on `r3k2r/8/8/8/8/8/8/R3K2R w - - 0 1` (no right), on
`4k3/8/8/8/8/8/8/4K3 w - - 0 1` (no rook) and on
`r3k2r/8/8/8/8/5q2/8/R3K2R w KQkq - 0 1` (f1 and d1 attacked); legal on
`r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1`.

No test asks: `tests/test_chesso.cpp:361-411` lists the tokens that must
return 0 (`Qxf7`, `e5`, `Nf6`, `Ke2`, `.Nf3`, ...) and none is a castling
token; the JSON fixtures carry castling only in their lists of expected
legal moves.

**Run**, on the scratch Release build:

```
$ printf 'O-O\n' | tools/pgn_to_positions; echo "exit=$?"
0	O-O	e1g1	rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1	24
1	-	-	rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQ1RK1 b kq - 1 1	24
exit=0
$ printf 'e4 e5 O-O Nf6\n' | tools/pgn_to_positions; echo "exit=$?"
...
2	O-O	e1g1	rnbqkbnr/pppp1ppp/8/4p3/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2	24
3	Nf6	g8f6	rnbqkbnr/pppp1ppp/8/4p3/4P3/8/PPPP1PPP/RNBQ1RK1 b kq - 1 2	24
4	-	-	rnbqkb1r/pppp1ppp/5n2/4p3/4P3/8/PPPP1PPP/RNBQ1RK1 w kq - 2 3	24
exit=0
$ printf 'e4 e5 Qxf7\n' | tools/pgn_to_positions        # the control
could not parse 'Qxf7' at ply 2                          # exit 1
```

The printed board has the king on g1 and the rook on f1, the bishop and the
knight that stood there are gone from it, the phase column still reads 24,
and the tool plays on and exits 0.
`tests/test_audit_san_parser.cpp`, case "a castling token is a move only
where castling is legal": the two legal tokens read as the generator's moves,
and **7 of 7 refusals fail**, each `came back as e1g1 castling` or
`e1c1 castling`.

**Impact.** This is the path `2026-09-03_adversarial-F02` left: S174 made the
parser fail closed on its three other failure paths, and `adocs/specs.md`
(the built-in book paragraph) now states "a SAN token it cannot read returns
no move in every build" and calls `games cut short 0` "a gate and not a
report". For a castling token the position does not allow, neither holds:
`make_book build` writes a book from a rewritten board and reports no game cut
short; `pgn_to_positions`, the tool `CLAUDE.md` names for putting a position
on a board, prints positions that never occurred and exits 0. It needs a PGN
with an illegal castle, so a damaged or hand-written one. The shipped book is
not affected by this finding: S175 re-derived every entry with python-chess.
No UCI path reaches it.

**Suggested resolution.** Send the castling tokens through the same scan of
the generated list as every other token, so the move returned is the
generator's own or 0. Register the test.

### 2026-12-01_adversarial-F02 — medium — `rating.sh` never asks its own candidate what it is, so the commit it reports is git's and not the binary's

Status: closed -- S349, 2026-12-01; no audit has re-run it since. Previously: planned -- S349, ahead of S267's gauntlet

**Evidence (from the script's text; not run).** `rating.sh:25` sets `candidate="$repo/build/src/chesso"`;
`:133` checks only that it is executable; `:197` copies it to a snapshot and
plays the copy as `name=chesso`. The script never builds it. `identify()`
(`:169-172`) is called in one loop, over the manifest's opponents
(`:178-188`), and never on the candidate. The banner's line is
`candidate   $(git rev-parse --short HEAD)$(git diff --quiet || echo ' + uncommitted changes')`
(`:237`): the commit of the checkout, not of the binary.

So a `build/src/chesso` left from an earlier commit is played and the report
names HEAD. The dirty test is the weak form too: `git diff --quiet` compares
the working tree with the index, so a tree whose edits are all staged prints
no `+ uncommitted changes`. `fastchess.sh` replaced that form in S256
(`fastchess.sh:463-493`).

The engine has answered `id name Chesso <sha>[-dirty] <arch>` since S212, and
`fastchess.sh` refuses a side whose sha disagrees with its label
(`check_identity`, `fastchess.sh:1063-1108`). Its own comment says why
(`:1011-1015`): "`rating.sh` has refused an opponent whose `id name`
disagrees with the manifest since DEC-068 ... and nothing did it for
chesso's own binary. DEC-020's +301 Elo is what the class costs when it
fires." S212 closed that for `fastchess.sh` only.
`tests/test_rating_script.sh:101` pins the present behaviour: "The banner
asks git for the candidate's commit."

**Impact.** `rating.sh` produces the project's headline figure and the one the
3000 claim will be read from (`adocs/specs.md`: "read as S152's anchor-mean
point estimate at `rating.sh`'s standing control"). A stale or dirty binary
gives a rating attributed to the wrong commit, with nothing in the report or
the PGN able to show it: the PGN's engine name is the literal `chesso`. S240's
record carries a `bench` total beside its sha, which is a check made by hand
and not by the script. Fires only when the build directory lags the checkout,
which the per-commit gate normally prevents.

**Suggested resolution.** Call `identify` on the snapshot, parse the sha as
`fastchess.sh`'s `check_identity` does, and refuse on a mismatch with HEAD or
on `-dirty` against a clean tree. Take the dirty test from `fastchess.sh`.
Add the case to `tests/test_rating_script.sh`.

### 2026-12-01_adversarial-F03 — low — the SAN parser drops a file-and-rank disambiguation, so `Qh4e1` comes back as another queen's move

Status: closed -- S348, 2026-12-17: the origin is read back from the destination, so a file and rank given together both filter the scan; `Qh4e1` reads h4e1, red at `1840df9c` and green in the audit's case, the grammar table and the round trip over every legal move of seventeen positions. Previously: planned -- S348

**Evidence.** `src/bitboard.cpp:2903-2915`: the disambiguation walk stops at
the first file letter that is followed by a rank digit, taking it for the
destination. In `Qh4e1` that is `h4`, at once, so neither the file nor the
rank is recorded. The destination is then the last two characters, `e1`
(`:2968`), and the match loop returns the **first** generated legal move of
that piece to that square (`:2997-3025`).

python-chess on `2k5/8/8/8/4Q2Q/8/8/K6Q w - - 0 1` (valid): `h4e1` is
`Qh4e1`, `e4e1` is `Qee1`, `h1e1` is `Q1e1`; `parse_san('Qh4e1')` is `h4e1`.
The engine generates the queens in square order, a8 first
(`src/bitboard.cpp:358-378`), so the queen on e4 comes before the one on h4
and `Qh4e1` reads back as `e4e1`: a legal move, of the wrong piece, with no
error.

The engine writes that form itself: `move_to_algebraic()` emits file and rank
when neither is unique (`src/bitboard.cpp:2675-2679`). The round-trip test
runs on the start position only (`tests/test_chesso.cpp:335-353`), where no
move is ambiguous, and no JSON fixture carries such a token
(`grep -E '"move": "[QRBN][a-h][1-8]x?[a-h][1-8]'` over
`tests/assets/test_jsons/` finds none).

**Run.** `tests/test_audit_san_parser.cpp`, case "a token with file and
rank reads back as the move it was written for", round-trips every move of
that position:

```
ERROR: CHECK( back == moves[i] ) is NOT correct!
  logged: Qh4e1, written for h4e1, read back as e4e1
ERROR: CHECK( MOVE_FROM(named) == h4 ) is NOT correct!
  values: CHECK( 36 == 39 )
```

Every other move of the position round-trips; 36 is e4.

**Impact.** `make_book` and `pgn_to_positions` play a different move from the
one the PGN wrote, in silence, and every position after it is wrong. It needs
three like pieces that reach one square with both file and rank shared, so
long games with several promotions; `books/8moves_v3.pgn` cannot hold one in
eight moves. `tools/analyse_game.py` reads engine games through this parser.

**Suggested resolution.** Read the destination as the last two characters
first, and take the disambiguation from what stands between the piece letter
and it. Register the test.

### 2026-12-01_adversarial-F04 — low — `tools/gate.sh <ref>` benches the working tree against `<ref>`'s message, and `--build-parent` reuses a cached binary unchecked

Status: closed -- S350, 2026-12-05; no audit has re-run it since. Previously: planned -- S350

**Evidence (from the script's text; not run).** `tools/gate.sh:158-163` builds `build` and `build-tune` from the
checkout and runs the suite there; `:182` takes the signature from
`build/src/chesso`. `:193-196` then read the touched paths and the message
from `$ref`. No line checks `$ref` out, compares the tree with it, or refuses
a dirty tree. The dirty check exists in `--message` mode only (`:189-190`,
"a signature taken from the wrong tree is worse than no signature").

Two consequences, both from the text:

- `tools/gate.sh <ref>` for any commit other than HEAD compares the current
  tree's total with that commit's `Bench:` line. `DEV_MANUAL.md:964-966`
  documents the form as `# any other commit`, and the script's header as
  "check any other commit" (`:9`).
- `tools/gate.sh` on HEAD with uncommitted edits under `src/` benches the
  edited tree against HEAD's message.

`--build-parent` (`:333-343`) plays `.ref-builds/<sha>/build/src/chesso` if
it is executable, with no test that the worktree is clean, at that commit, or
freshly built. That is `2026-09-10_adversarial-F06`, which `fastchess.sh`
closed with `ref_cache_ok` (`fastchess.sh:694-720`) and this script did not
take.

`tests/test_gate_script.sh` has 24 cases; in all of them the binary is a stub
that prints a canned line, so none can have a tree that differs from the
commit under test.

**Impact.** The gate is what makes INV-6's neutral half "enforced rather than
performed" (`adocs/specs.md`). In ref mode a pass or a failure can be about a
tree the commit does not contain. The normal flow, `--message` before the
commit, is checked; the documented second run "on the commit once it exists"
is not, if anything was edited in between.

**Suggested resolution.** In ref mode refuse unless the working tree equals
`<ref>`'s tree (the `write-tree` comparison `fastchess.sh:480-493` already
makes), or build `<ref>` in a worktree. Give `--build-parent` the checks of
`ref_cache_ok`. Add the two cases.

### 2026-12-01_adversarial-F05 — low — a `position` whose base token is unknown applies its `moves` to the board the engine was already on

Status: closed -- S351, 2026-12-17: a `position` that reaches `moves`, or its end, with no base loaded is refused and the game left as it was; tests/test_audit_position_unknown_base.cpp, red at `a68d02b9` in 5 of 7 cases, green. Previously: planned -- S351

**Evidence.** `src/chesso.cpp:1947-2051`: `command_position()` loops over its
tokens and acts on `startpos`, the seven shortcuts, `fen` and `moves`. Any
other token falls through every `if` and is dropped. A `moves` token then
applies its list with `try_move()` to `game` as it stands (`:2010-2050`), and
the command returns true with no `info string`.

So after `position startpos moves e2e4`:

- `position startpoz moves e7e5` plays e7e5 on the board after e2e4;
- `position Fen 4k3/8/8/8/8/8/8/4K3 w - - 0 1 moves e7e5` skips `Fen` and the
  six fields one by one and does the same.

**Run:**

```
$ printf 'position startpos moves e2e4\nposition startpoz moves e7e5\nfen\nquit\n' | src/chesso
rnbqkbnr/pppp1ppp/8/4p3/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2
```

No refusal line. `tests/test_audit_position_unknown_base.cpp` holds both
forms and both fail, each leaving that FEN where the board after e2e4 was
asked for.

**Impact.** S176 and S210 made this command atomic on exactly this ground:
"applying the moves that follow to the old board would put the engine
somewhere the GUI did not send it" (`src/chesso.cpp:1968-1971`, and
`MANUAL.md`, "so the moves after a refused FEN are never applied to a board
they were not meant for"). The base token is the one way left to get there,
and it is silent in every build. No GUI or harness here sends it; a
hand-driven session or a script with a typo does. UCI's "ignore unknown
tokens" covers dropping the token; it does not make the moves that follow it
belong to the old board.

**Suggested resolution.** Refuse a `position` in which a token before `moves`
is not a base the engine knows, with one `info string refused [position]`
line and the state unchanged, as the FEN refusals do. Decide and state
whether a bare `position moves ...` is an accepted extension. Register the
test.

### 2026-12-01_adversarial-F06 — low — datagen labels a checkmate delivered on the hundredth halfmove a draw

Status: closed -- S352, 2026-12-01; no audit has re-run it since. Previously: planned -- S352

**Evidence.** `tools/datagen_rules.hpp:44`: `terminal_result()` returns 0.5 on
`halfmove_clock >= 100` as its first test. The mate test is twelve lines
below (`:56-60`) and is never reached for such a position.

The search holds the opposite rule and its comment argues it
(`src/search.cpp:1645-1675`, S162, `2026-08-22_adversarial-F03`: "The clock
alone is not a draw ... the mate has to be ruled out before the 100th halfmove
is allowed to score anything"), guarded by `tests/test_engine.cpp`
"checkmate outranks the hundredth halfmove".

python-chess on S162's own position, `7k/6pp/8/8/8/7n/6P1/R6K w - - 99 60`:
`a1a8` gives `R6k/6pp/8/8/8/7n/6P1/7K b - - 100 60`, checkmate, halfmove clock
100, `Outcome(termination=CHECKMATE, winner=True)`.

`tests/test_datagen.cpp` has two cases, both on repetition; neither reaches
the clock.

**Run.** `tests/test_audit_datagen_mate_on_hundredth.cpp` plays `a1a8`
there. The preconditions hold (not over at clock 99; after the move the clock
is 100, the side to move is in check and has no legal move), and then:

```
ERROR: CHECK( terminal_result(&game) == 1.0 ) is NOT correct!
  values: CHECK( 0.5 == 1 )
```

**Impact.** The engine plays that mate for a win and the corpus writes every
row of the game with result 0.5. Rare: the mating move must be the hundredth
reversible ply, and adjudication (`--resign-score` held for `--resign-plies`)
usually ends a won game first. It is a wrong label where it happens, in the
data the evaluation is fitted on, and the two rules disagree in one
repository.

**Suggested resolution.** Test for no legal move before the clock, or apply
the clock only when the side to move is not mated. Register the test.

### 2026-12-01_adversarial-F07 — low — a FEN fullmove number above 65535 is truncated without a word

Status: closed -- S353, 2026-12-17: `load_FEN` refuses a fullmove number above 65535 instead of cutting it to 16 bits; tests/test_audit_fen_numeric_fields.cpp, red at `59377168` in 2 of 3 cases, green. Previously: planned -- S353

**Evidence.** `src/bitboard.cpp:2180`:
`board->fullmove_counter = static_cast<int>(std::stoul(full_move));` into a
`uint16_t` (`src/data_structures.hpp:464`). The only test after it is `< 1`
(`:2187`). So `70000` loads as 4464, `65537` as 1, and `65536` is refused as
"can't be less then 1". The halfmove field beside it is range-checked and
refused (`:2140-2152`), with the reason written at the site: "a loader that
quietly moves the number the GUI sent is the S176 class".

**Run:**

```
$ printf 'position fen 4k3/8/8/8/8/8/8/4K3 w - - 0 70000\nfen\nposition fen 4k3/8/8/8/8/8/8/4K3 w - - 0 65536\nposition fen 4k3/8/8/8/8/8/8/4K3 w - - 256 1\nquit\n' | src/chesso
4k3/8/8/8/8/8/8/4K3 w - - 0 4464
info string refused [position fen] 4k3/8/8/8/8/8/8/4K3 w - - 0 65536, does not load
info string refused [position fen] 4k3/8/8/8/8/8/8/4K3 w - - 256 1, does not load
```

The third line is the control: the halfmove clock is refused, the fullmove
number is rewritten.

**Impact.** Reporting only. The counter is read by `fen`, the board print and
`tools/datagen.cpp:308` (`sampled_ply`), and by nothing that searches. No
game reaches the bound; a malformed FEN does.

**Suggested resolution.** Refuse a fullmove number the field cannot hold, as
the halfmove clock is refused, or widen the read and saturate, and say which.

### 2026-12-01_adversarial-F08 — low — tokens separated by a tab are read as one token, so the whole line is dropped

Status: closed -- S354, 2026-12-17: a line splits on any run of the six white-space bytes; tests/test_audit_tab_separator.cpp, red at `59377168` in 4 of 4 cases, green. Previously: planned -- S354

**Evidence.** `src/chesso.cpp:2696`: `uci_process_line()` splits its line with
`tokenize_input(input, " ")`, and `tokenize_input()` (`:601-620`) splits on
that literal delimiter and nothing else; `trim_whitespace()` strips the two
ends only. `UCI.txt:23-25`, the copy of the protocol this repository ships
and the one the code cites for its case rule (`src/chesso.cpp:302-303`):
"arbitrary white space between tokens is allowed", with the example
`"\t  debug \t  \t\ton\t  \n"`, which with `"debug on\n"` and
`"   debug     on  \n"` is said to "set the debug mode of the engine on".

So `go<TAB>depth<TAB>5` is the single token `go\tdepth\t5`, names no
command, and is dropped by the loop at `:2704-2719` with no reply. The
protocol's own third example reaches the `debug` handler with the arguments
`\t` and `\t\ton`, neither of which is `on` (`:1630-1636`).
`tests/test_engine.cpp:4140-4153` pins the space as the delimiter and has no
tab case. `MANUAL.md` and `adocs/specs.md` say nothing about it.

**Run:**

```
$ printf 'position startpos\ngo\tdepth\t1\nisready\nquit\n' | src/chesso; echo "exit=$?"
readyok
exit=0
```

No `bestmove`. `tests/test_audit_tab_separator.cpp` reads the same thing off
the board with `position<TAB>startpos`, no search: it fails, the board still
the one after e2e4.

**Impact.** A client that writes a tab gets silence: for `go`, no `bestmove`
ever, which a harness reads as a hang. fastchess, cutechess and python-chess
write single spaces, so no measurement here meets it. Same kind as
`2026-09-10_adversarial-F12`, the case rule from the same file.

**Suggested resolution.** Split on any run of white space
(`std::isspace` over `unsigned char`, as `trim_whitespace()` already
classifies). Register the test.

## Prior findings

Re-checked **by reading the code at `d10092f`**, not by re-running each
finding's reproduction: the window after the flag went was spent on this
report's own findings. "Holds" means the fix the
closing step describes is in the code at the lines given. It is weaker than a
re-run and is not offered as one.

| finding | verdict at `d10092f` |
|---|---|
| `2026-09-12_adversarial-F01` king capture from a FEN | closure holds: `src/bitboard.cpp:2316-2327`, `:2400-2413` |
| `2026-09-10_adversarial-F04` one-sided resignation | holds: `twosided=true` at `fastchess.sh:317`, `rating.sh:97` |
| `2026-09-10_adversarial-F05` no identity for chesso | holds for `fastchess.sh` (`:1063-1108`). **The same gap is open in `rating.sh`: F02 above** |
| `2026-09-10_adversarial-F06` cached reference unchecked | holds for `fastchess.sh` (`:694-720`). **The same reuse is in `tools/gate.sh --build-parent`: F04 above** |
| `2026-09-10_adversarial-F08` pre-root two-fold | holds: `src/bitboard.cpp:1650-1692`, `src/search.cpp:1639-1643` |
| `2026-09-10_adversarial-F09`, `-F10` load boundary | hold: `src/bitboard.cpp:2295-2314` |
| `2026-09-10_adversarial-F11` to `-F13` `clean-tt`, case, `Hash` | hold: `src/chesso.cpp:2632`, `:1704`, `:1751-1772` |
| `2026-09-10_adversarial-F17` to `-F22` | hold: `src/bitboard.cpp:1039-1043`, `src/chesso.cpp:2029`, `:2228-2252`, `:1551-1553`, `:2195`, `:1137`, `src/search.cpp:1495` |
| `2026-09-04_adversarial-F01` to `-F03` | hold: `src/chesso.cpp:1551-1553`, `:1924-2046`, `src/search.cpp:1700` |
| `2026-09-03_adversarial-F01` Polyglot key | holds: `src/openings.cpp`, `get_key()` takes the two sides by file |
| `2026-09-03_adversarial-F02` SAN parser fabricates | holds for its three paths (`src/bitboard.cpp:2962-2978`, `:3028-3032`). **The castling path was never closed: F01 above** |
| `2026-09-03_adversarial-F04` short FEN | holds: `src/chesso.cpp:1987-1993` |
| `2026-08-22_adversarial-F01` FEN semantics | holds: `src/bitboard.cpp:2330-2370` |
| `2026-08-22_adversarial-F03` mate on the hundredth halfmove | holds in the search (`src/search.cpp:1667-1675`). **The same rule is missing from datagen: F06 above** |
| `2026-08-22_adversarial-F04`, `-F05` | hold: `src/search.cpp:2167-2169`, `src/chesso.cpp:208-214`, `:623-637` |
| `2026-10-08_performance-F01`, `-F02`, `-F04` | hold: `src/search.cpp:1394`, `:2953`, `:2818`, `:2926`; `src/chesso.cpp:544-551` |

**One status line is stale, and it is the coordinator's to move.**
`2026-09-10_adversarial-F16` reads "planned — S126, in plan_todo/, whose
`closes:` names this finding". S126's `closes:` names
`2026-09-10_adversarial-F24` and nothing else
(`adocs/plan_todo/S126_full_refit_after_search.md:7`), and no file in
`plan_todo/` or `plan_current/` names F16. Two done steps do: S039
(`closes:` line, H0 on retiring the shortcut and the clamp) and S122
(`adocs/plan_done/S122_king_safety_rebuild.md:7`, and `:1834`, "It closes
`2026-09-10_adversarial-F16`"). In the code the clamp stands at
`+/-LAZY_EVAL_MARGIN` (`src/evaluation.cpp:3615`) and the margin is 275
(`src/search_params.hpp:1096`). S328 recorded the gap when S122 was still to
do; S122 has since completed and the line was not moved.

`2026-08-21_adversarial-F04` is still planned and still named by S152 in
`plan_todo/`. The accepted findings were not re-opened. The plan-review and
test-review reports' findings were not re-checked.

## Checked, not findings

- **The table's 32-bit key.** `tt_get_entry()` states which readers are
  guarded. Checked each: no path makes a table move that the generator did
  not emit at that node (`score_move` and the excluded-move test compare
  against the generated list; `complete_mate_pv` and `mate_pv_reaches` look
  the move up first; the root hint is a move a completed iteration returned).
  The score, depth, bound and evaluation are unauthenticated, as stated.
- **`move_gives_check()`** against `make_move()` + `is_check()`: direct,
  discovered, en passant, castling and promotion all follow from the one
  occupancy it builds. Four mutants and an agreement test cover it.
- **The pawn table and the shelter slot.** The verifier is the two pawn
  bitboards, so a hit is exact; the slot is keyed on the king's square and
  emptied on a fill; the shelter and the storm read pawns and that king only.
- **S296's fail-hard return** and its assert: with a move skipped and every
  searched move mated, alpha cannot have risen and is outside the band.
- **The abort paths at the root**: an aborted re-search with no line keeps the
  last completed iteration's move; `state->best_move` left by a fail-low is
  never read without a line.
- **`go nodes N`**, the stop poll, the session-id timer, `ucinewgame`,
  `setoption` under a live search: every writer of the board or the table
  joins first.
- **The signature chain.** All 60 commits touching `src/` since `29348c5`
  carry exactly one of `Bench: <n>` or `No functional change`. HEAD's total
  was re-derived, 4707943 on the scratch build; the others were not.
- **A null move stays in the repetition window.** `make_null_move()` pushes a
  history entry and raises the clock, so `classify_repetition()` can match a
  position from before the pass. Read as a design choice, not shown to move a
  result.
- **Stack depth on macOS** is as `2026-10-08_performance` left it: not
  re-measured here.
