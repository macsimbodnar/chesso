# The refactor of the engine's code: its record (S423, DEC-408)

The owner ruled on 2026-12-10 that the engine's code (`src/`, tests excluded)
is refactored before phase one closes (DEC-408). Five read-only analysts and
one measuring agent wrote the proposal he ruled on, at `2fb871b`, outside the
tree. This file is what the refactor's steps need of it, every count
re-derived by a script of this directory at `2f874677`, the commit S423
started from. `DEV_MANUAL.md`'s "Code style of the engine (`src/`)" is the
rule list; this file is the counts, the findings by file and the proofs.

| script | output | what it re-derives |
|---|---|---|
| `S423_lines.py --rev 2f874677 --owner bitboard` | `S423_lines.txt` | lines of code, comment and blank by file of `src/`, id lines, commented-out code, comment blocks, functions over 150 lines; the same for the owner's branch `bitboard`, whole and its lines blamed to 2025 |
| `S423_findings.py --rev 2f874677` | `S423_findings.txt` | each finding of the analysis located by its text, its lines, its step, the mutants anchored in it; per step, the lines of its files and the mutants anchored in them; the code uses of each name called dead |
| `S423_symbols.py build <gc> <tunegc> <debuggc> <scratch>` | `S423_symbols.txt` | the symbols of the engine library that a link from `main` with `--gc-sections` at `-O0` does not reach; of those, the ones a tune or a Debug link keeps, the objects whose value kept engine code reads, and which tests and tools name the rest (`nm -u`) |
| `S423_structs.py build <scratch>` | `S423_structs.txt` | size, offsets and padding of every struct, from gdb's `ptype /o` over objects the build's own compile command made with `-g`, release, tune and trace |
| `S423_mutants.py --rev 2f874677 --lines` | `S423_mutants.txt` | the mutants of `tools/mutants/` by file of `src/`, those whose anchor holds comment text, the lines each anchor covers |
| `S423_citations.py --rev 2f874677` | `S423_citations.txt` | the symbol citations pending step files make into `src/`, and the pending steps whose `touches:` names `src/` |
| `S423_asserts.py --rev 2f874677 --build build` | `S423_asserts.txt` | `assert` and the names that embed a line or a path, by file; `-DNDEBUG` in the release build's compile commands; the source names release objects hold |
| `S423_candidates_compile.py S423_symbols.txt build <clone> <scratch> --control evaluation.cpp:obje:outpost_score` | `S423_candidates_compile.txt` | each S446 candidate's definition blanked in a scratch clone and its unit compiled with the release command: compiles without it, only with its candidate caller blanked too, or the error; `outpost_score` as the control |
| `S423_bench6.py build/src/chesso` | `S423_bench6.txt`, `S423_bench6_loaded.txt` | the bench's nodes per second over six runs of one binary, on a quiet machine and on a loaded one |

Each script prints the commit it read. `S423_symbols.py`'s `<gc>`, `<tunegc>`
and `<debuggc>` are three more builds of the same sources configured as its
docstring says.

## Counts

### Lines (`S423_lines.txt`)

`src/` at `2f874677`: 22904 lines, 10784 code, 8945 comment, 3175 blank;
comment lines are 45.3 % of the non-blank. Without `src/CMakeLists.txt`,
22842, 10758 and 8918, the analysis's figures. 1155 comment lines name a step,
decision or audit id; 256 comment blocks of ten lines or more hold 6045 lines.

| file | total | code | comment | blank | comment % |
|---|---|---|---|---|---|
| `search_params.hpp` | 1389 | 165 | 1211 | 13 | 88.0 |
| `evaluation.hpp` | 1239 | 325 | 856 | 58 | 72.5 |
| `search.hpp` | 341 | 99 | 212 | 30 | 68.2 |
| `data_structures.hpp` | 1308 | 472 | 671 | 165 | 58.7 |
| `search.cpp` | 3963 | 1427 | 2022 | 514 | 58.6 |
| `evaluation.cpp` | 4389 | 2401 | 1393 | 595 | 36.7 |
| `chesso.cpp` | 2720 | 1402 | 799 | 519 | 36.3 |
| `bitboard.cpp` | 3568 | 2153 | 775 | 640 | 26.5 |

The rest of the files are in the output. By the files each step edits
(`S423_findings.txt`):

| step | files | code | comment |
|---|---|---|---|
| S440 | `search.cpp`, `search.hpp`, `transposition_table.*`, `correction_history.hpp` | 1844 | 2440 |
| S441 | `leaf_walk.*` | 205 | 127 |
| S442 | `bitboard.*`, `data_structures.hpp`, `bb_tables.hpp`, `utils.*`, `log.hpp` | 3312 | 1615 |
| S443 | `chesso.cpp`, `uci.hpp`, `openings.*`, `openings_embedded.S`, `main.cpp` | 2098 | 1071 |
| S444 | `evaluation.*`, `eval_tables.hpp`, `eval_trace.hpp` | 3087 | 2438 |
| S445 | `search_params.*` | 212 | 1227 |

Functions over 150 lines, by brace matching: `negamax_at` 1810
(`src/search.cpp`, from line 1590), `load_FEN` 527, `iterative_deepening_search`
479, `pawn_pass` 454, `quiescence` 446, `generate_moves_body` 372,
`evaluate_mobility_and_king_safety` 372, `algebraic_to_move` 283,
`complete_mate_pv` 236, `threat_terms` 223, `command_setoption` 201,
`make_move_impl` 194, `command_go` 177, `command_position` 165.

### The owner's reference (`S423_lines.txt`)

`bitboard` at `d1fefa5`: 5552 lines under `src/` (5543 without
`CMakeLists.txt` and `openings.book`), 3904 code, 565 comment, 12.6 % comment.
By `git blame`'s author time, 4436 of the 5543 are from 2025 and 1107 from
2026; the 2025 lines, with `CMakeLists.txt` and `openings.book`, are 9.8 %
comment. Five functions over 150 lines:
`generate_moves` 194, `make_move` 200, `load_FEN` 265, `algebraic_to_move`
251, `negamax` 174. Read from the 2025 lines (blame on `bitboard`): plain
structs, tables over branches (`castling_rights[64]`), UPPER scalar constants
(`static constexpr int MIN`), lower-case tables, the piece loop
`for (int piece = W_PAWN; piece <= B_KING; ++piece)`, no lambda, no
`namespace`, no `enum class`, and one `class stopwatch_t` (`src/log.hpp`). The
generator's lambdas and the `x &= x - 1` loops on `bitboard` are 2026 lines
(`d036a36`).

### Symbols the engine does not reach (`S423_symbols.txt`)

Linked from `main` at `-O0` with `--gc-sections`, 1556 sections removed. A
reference count misses three uses, and the census reads each: what the tune
build names (the same link of a `CHESSO_TUNE=ON` build), what Debug code names
(the same link of a Debug build, asserts on), and the value of a constant the
compiler folds, which leaves no reference even at `-O0`. The last is read by
the name's word occurrences in `src/`'s code outside a declaration: one at top
level, in a function the release link keeps, in the body of a constexpr,
consteval or template function, or on a constant expression's line (a
`static_assert`, a constexpr declaration, `if constexpr`, an array bound)
makes the symbol read. The not-reached symbols by class, a symbol in the first
class that holds, with their size in the release objects:

| unit | tune build names it | Debug code names it | engine reads its value | tests only | tests and tools | no outside user | internal |
|---|---|---|---|---|---|---|---|
| `bitboard.cpp` | 0 | 4 (1443 B) | 4 (8 B) | 6 (7603 B) | 2 (6103 B) | 2 (213 B) | 50 (24 B) |
| `chesso.cpp` | 0 | 1 (319 B) | 3 (0 B) | 11 (360 B) | 4 (63 B) | 0 | 57 (0 B) |
| `evaluation.cpp` | 0 | 0 | 137 (2912 B) | 12 (3673 B) | 2 (276 B) | 0 | 43 (6507 B) |
| `leaf_walk.cpp` | 0 | 0 | 2 (0 B) | 2 (222 B) | 5 (824 B) | 2 (215 B) | 17 (1194 B) |
| `openings.cpp` | 0 | 0 | 2 (0 B) | 0 | 0 | 0 | 17 (0 B) |
| `search.cpp` | 0 | 0 | 3 (0 B) | 13 (684 B) | 0 | 0 | 53 (10411 B) |
| `search_params.cpp` | 3 (1830 B) | 0 | 0 | 1 (18 B) | 0 | 0 | 1 (600 B) |
| `transposition_table.cpp` | 0 | 0 | 3 (0 B) | 0 | 0 | 0 | 42 (0 B) |
| `utils.cpp` | 0 | 3 (3014 B) | 0 | 0 | 0 | 1 (1665 B) | 7 (0 B) |
| total | 3 (1830 B) | 8 (4776 B) | 154 (2920 B) | 45 (12560 B) | 13 (7266 B) | 5 (2093 B) | 287 (18736 B) |

No symbol is named by tools alone, and no constexpr function is named only
where the compiler evaluates it. The first three classes are reasons to keep a
symbol in the engine; the next three are S446's candidates, 63 symbols and
21919 bytes (61 definitions: a constructor and a destructor are two symbols
each), most of them probes that stay. S423's second review found
`outpost_score`, read inside the constexpr `outpost_part_live`, classed as a
candidate by the rule before this one; 32 file-local objects of no size moved
from internal to read with it.

Each candidate is also compiled away (`S423_candidates_compile.py`,
`S423_candidates_compile.txt`): its definition blanked in a scratch clone and
its unit compiled with the release command. 59 of the 61 compile without it;
`count_legal_moves` and `get_ambiguous_move`, declared only by their
definitions, compile away with their one caller, `move_to_algebraic`, a
candidate too, and move with it; none fails. The control, `outpost_score`,
does not compile without its definition. A compile does not see a link, and
the census's links do not see a compile; S446's accept (2) repeats both on the
real tree before each move: a release, a tune and a Debug build of the engine
alone without the symbol. What the rows hold:

- `bitboard.cpp`: candidates `see`, `move_to_algebraic`, `algebraic_to_move`,
  `get_ambiguous_move`, `count_legal_moves` (the last two called only from
  `move_to_algebraic`), `is_capturing_king`, `is_position_repeated`,
  `magic_is_collision_free`, the three-argument `generate_quiets` (the
  search calls the masks one) and `is_move_legal`: 10 symbols, 13919 bytes.
  Kept: `gen_masks` (called from `masks_match` under `#ifndef NDEBUG`),
  `move_belongs_to_side_to_move`, `eval_accumulators_match` and
  `squares_match_bitboards` (named inside `assert`s) by Debug code;
  `CHESSO_PROJECT_SEED`, which `init_zobrist` reads
  (`uint64_t state = CHESSO_PROJECT_SEED;`), and three of
  `eval_tables.hpp`'s piece-square tables by value.
- `chesso.cpp`: the `uci_last_*` accessors and `uci_tt`, `uci_game`,
  `uci_wait_for_search`, `uci_aborted_mate_line_probe`, read by tests and two
  tools; the `operator<<` over a `std::queue` that only `LOG_*` lines name is
  Debug's.
- `evaluation.cpp`: the weight tables (`*_mg`, `*_eg`, `*_score`,
  `endgame_scale`, `outpost_score`), which the evaluation reads as constants
  the compiler folds: the engine reads their value, and they stay. The
  feature counts the tuner, the eval trace and the tests read and the
  four-argument `evaluate_lazy` are tests' and tools': the evaluation's
  probes, which stay (DEC-408 (3)).
- `search.cpp`: `negamax`, `negamax_probed` and eleven `search_*_probe`
  functions: the search's probes, which stay; its 55 internal symbols hold
  the probe's copy of the search, `negamax_at<true>`, 10411 bytes at `-O3`.
- `search_params.cpp`: `search_param_count`, `search_param_info` and their
  table are the tune build's (`setoption` over the parameters).
- `utils.cpp`: `print_move` and its helper `promotion_to_str` are named by
  Debug code (`LOG_E` and `LOG_W` lines of `chesso.cpp` and
  `bitboard.cpp`) and stay (DEC-408 (5)); `print_bboard` has no outside user.

What the census still cannot see, from its docstring: a build it does not link
(`chesso_engine_trace`, whose users the tests' link catches; the sanitizer,
PGO and macOS builds, not read); names matched across units or overloads,
which err on the side of keeping; an inline function or template no unit
emits out of line, which is not listed at all. S446's accept (2) closes the
first for what it moves: a release, a tune and a Debug build of the engine
alone link without a symbol before it moves.

### Struct layouts (`S423_structs.txt`)

48 structs named; 46 found, two local to a function (`test_entry_t`,
`no_danger_t`). Every one compiled in more than one build has the same layout
in each. Padding gdb marks, by struct: `search_state_t` 1467136 bytes, 7 in
holes; `search_node_probe_t` 11696, 16 in holes; `transposition_table_t` 56,
6 in holes and 7 at the tail; `leaf_walker_t` 96, 10 and 14;
`uci_search_options_t` 88, 6 and 7; `uci_search_result_t` 544, 5 in holes;
`board_t` 224, 6 at the tail; `game_t` 93192, 13 at the tail;
`zobrist_randoms_t` 12960, inside every `game_t`; `tt_entry_t` 20, none.
`search_state_t` holds `move_t killer_moves[2][128]` at offset 48, so a ply's
two killers are 512 bytes apart.

### Mutants (`S423_mutants.txt`)

35 mutant files, 265 mutants, 278 text pairs, every anchor found exactly once
at `2f874677`. By file: `search.cpp` 182, `evaluation.cpp` 26, `bitboard.cpp`
20, `chesso.cpp` 18, `leaf_walk.cpp` 9, `transposition_table.cpp` 5,
`correction_history.hpp` 2, `data_structures.hpp` 1, `evaluation.hpp` 1,
`transposition_table.hpp` 1. Seven anchors hold comment text: `M36`
(`bitboard.cpp`), `K06` (`chesso.cpp`), `PT03` and `PT08` (`evaluation.cpp`),
`NB01` and `M03` (`search.cpp`), `TC04` (`transposition_table.cpp`). Five
mutants are declared equivalent. `tools/mutation_check.py` refuses a mutant
whose file is outside `src/`.

### Citations (`S423_citations.txt`)

59 pending step files make 33 symbol citations into `src/`, all resolving:
`evaluation.cpp` 12, `bitboard.cpp` 6, `search.cpp` 4,
`transposition_table.cpp` 4, `data_structures.hpp` 3, `search_params.hpp` 2,
`chesso.cpp` 1, `eval_tables.hpp` 1. 24 pending steps name `src/` in
`touches:`. A refactor step that renames or removes a cited symbol rewords
the citing step file in the same commit, or keeps the symbol.

### `assert` and line names (`S423_asserts.txt`)

13 files of `src/` hold 228 `assert(` calls in code; no file names
`__LINE__`, `__FILE__`, `__func__`, `__PRETTY_FUNCTION__`, `__builtin_LINE` or
`source_location`, and none undefines `NDEBUG`. All 21 `src/` entries of the
release build's compile commands carry `-DNDEBUG`. The release objects name
one source file each, their own basename in the `FILE` symbol.

### Bench noise (`S423_bench6.txt`)

Six `chesso bench` runs in a row of the Release binary of `2f874677`, nice 10
(read by `ps`), 4586026 nodes every run, twice:

| reading | time, 2026-12-10 | one-minute load before / after | mean nps | sd | range |
|---|---|---|---|---|---|
| quiet (`S423_bench6.txt`) | 21:30:45 to 21:30:52 | 0.42 / 0.51, no `cc1plus` | 3904919 | 0.63 % | 1.91 % |
| loaded (`S423_bench6_loaded.txt`) | 21:21:58 to 21:22:06 | 0.94 / 0.95, a reviewer's build running | 3895409 | 0.82 % | 2.35 % |

The later steps read against the quiet one. Its range is under DEC-266's 2 %
floor by 0.09 points; the loaded one's is above it. One bench run is a coarse
timer: a speed claim reads instruction counts and an A/A of two padded
layouts, never this spread. The analysis's six runs at `2fb871b` read a
standard deviation of 0.55 % and a range of 1.58 %.

## Findings by file

From `S423_findings.txt` at `2f874677`: the line ranges are where the text is
at that commit; each row's step is the one that removes or changes it. The
analysis's ids are kept (B board, F search or front, E evaluation, C style).
Classes: dead (read by nothing, or never taken), false (a comment the code
contradicts), redundant (a second form of the same thing), test-only and
tool-only (named by tests or tools alone), compact, construct, naming, style,
uniform (a rule of the style list), placement, comment (a block the comment
pass rewrites), structure, speed.

The "what" column is the analysis's reading, located here and not re-proved:
an arm never taken, a comment the code contradicts, a value always true. The
step that acts on a row shows it first, by a test, a run or the code, and
drops the row if it does not hold. The names the rows call dead or unread are
checked here: they occur in code (comments and literals blanked) of `src/`, `tests/` and `tools/` only at their definition:
`passed_w_pawns_masks`, `passed_b_pawns_masks`, `index_to_file`,
`piece_to_char`, `to_hexstr`, `POP_BIT`, `searchmoves`, `mate_in_n_moves`,
`CASTLING_SIZE`, `TURN_SIZE`; `print_bboard` at its definition and
declaration; `is_debug` at its definition and two writes.

**src/bb_tables.hpp**

| class | id | lines | step | what |
|---|---|---|---|---|
| dead | B01 | 336-359 | S386 | passed_w_pawns_masks, read by nothing (S411 cites it) |
| dead | B01 | 361-384 | S386 | passed_b_pawns_masks, read by nothing (S411 cites it) |

**src/bitboard.cpp**

| class | id | lines | step | what |
|---|---|---|---|---|
| dead | B05 | 3 | S386 | unused include <limits> |
| dead | B05 | 2776-2780 | S386 | commented-out flags under the TODO in algebraic_to_move (S348 first) |
| dead | B08 | 327, 441 | S386 | if (king_bb): false arm never taken since S223/S208 |
| dead | B08 | 162 | S386 | pawn mask that never changes all_pawns |
| dead | B09 | 778-792 | S386 | castling_rook()'s default arm |
| dead | B09 | 1030, 1142, 1783 | S386 | rook.piece != EMPTY, always true |
| dead | B10 | 2047, 2092, 2128, 2168 | S386 | size() < 1 in load_FEN: split_string yields no empty token |
| redundant | B19 | 763, 765, 981, 982, 1159, 1160 | S442 | promotion maps = pawn + promoted_to |
| test-only | B11 | 1495-1598 | S446 | see(), the oracle of see_ge (tests only) |
| test-only | B11 | 2552-2572 | S446 | SAN writer and its helpers |
| test-only | B11 | 2604-2752 | S446 | move_to_algebraic |
| test-only | B11 | 2755-3037 | S446 | algebraic_to_move (tools and tests; S348 edits it) |
| test-only | B11 | 1800-1811 | S446 | is_capturing_king |
| test-only | B11 | 3412-3442 | S446 | magic_is_collision_free (test_engine, magic_gen) |
| compact | B12 | 2426-2546 | S442 | generate_FEN's 12-case piece switch |
| compact | B15 | 3051, 3102 | S442 | fix_weirdo_castling written twice |
| compact | B17 | 3458-3561 | S442 | initialize_game_const_data: bishop and rook blocks alike |
| compact | B21 | 662, 668, 674, 680, 687, 694 | S442 | six public generator wrappers |
| compact | B22 | 1818-1840 | S442 | cleanup_board rewrites what its memset zeroed |
| construct | B20 | 492, 505 | S442 | template <color_t> only to pick a base index |
| uniform | B31 | 1017, 1094, 1413, 1499, 1722, 1747, 2365, 2405, 2582, 2725, 2738, 2994, 3151, 3451 | S447 | the tables parameter beside game_tables() |
| structure | C2 | 1897-2423 | S447 | load_FEN |
| speed | B23 | 1149, 1150, 1166, 1167, 1181, 1194, 1195, 1203 | S448 | unmake calls the runtime-dispatched eval hooks |
| speed | B26 | 1073, 1075 | S448 | side key toggled as two xors |

**src/bitboard.hpp**

| class | id | lines | step | what |
|---|---|---|---|---|
| construct | B32 | 203 | S442 | enum class repetition_kind_t |
| naming | C5 | 122, 123, 127 | S442 | colour beside color |

**src/chesso.cpp**

| class | id | lines | step | what |
|---|---|---|---|---|
| dead | F1 | 80, 1632, 1635 | S386 | is_debug, written and never read (owner's) |
| dead | F10 | 2219 | S386 | commented-out reply |
| dead | TODO | 2337 | S386 | bare TODO in command_ponderhit (S386's list) |
| false | F24 | 1603-1604 | S386 | 'the three lines above' (five option lines) |
| false | F24 | 459 | S386 | 'the check must be wick' |
| redundant | F3 | 37, 577, 581, 926 | S386 | opening_book_loaded = book non-empty |
| redundant | F4 | 380-403 | S443 | promotion_to_string duplicates utils' promotion_to_str (owner's) |
| compact | F12 | 446, 810, 845, 1010 | S443 | four legality searches over one generated list |
| compact | F17 | 1578, 1622, 1645, 1655, 1858, 1888, 1900, 2146, 2325, 2335, 2345, 2356, 2373, 2388, 2402, 2572, 2620 | S443 | 17 per-handler 'Command [x]' logs, 5 naming the wrong command |
| compact | F19 | 318-377 | S443 | algebraic_to_uci_move's promotion switch |
| comment | C1 | 1291-1313 | S443 | iterative_deepening_search's history blocks |
| structure | C2 | 1094-1572 | S447 | iterative_deepening_search, the root loop |

**src/correction_history.hpp**

| class | id | lines | step | what |
|---|---|---|---|---|
| redundant | F03 | 31, 41, 80, 107 | S440 | function templates over correction_table_t, one instantiation |

**src/data_structures.hpp**

| class | id | lines | step | what |
|---|---|---|---|---|
| dead | B02 | 170 | S386 | POP_BIT, no user (owner's) |
| dead | B03 | 332-341 | S386 | unpacked_move_t::operator bool, no boolean use |
| dead | B05 | 6, 9 | S386 | unused includes <list>, <stack> |
| false | B30 | 400-404 | S386 | board_t: scalars no longer follow hash |
| false | E10 | 829 | S386 | storm: 'nothing computes one today' |
| false | F03 | 671-703 | S440 | correction_table_t's comment: the S110/S111 tables it reserves for were reverted (H0) |
| redundant | F03 | 725-736 | S440 | template correction_table_t, one instantiation |
| redundant | F06 | 657 | S442 | transposition_table_t::entry_count = clusters x 3 |
| test-only | B11 | 43, 45, 129 | S446 | TT_SIZE, THREE_FOLD_REP_2_POS, CLOSED_POSITION |
| construct | B03 | 258-270 | S442 | position_t constructors and operators, used for .file/.rank only |
| comment | C1 | 741-785 | S442 | largest comment block of data_structures.hpp |
| speed | B27 | 284-300 | S448 | zobrist_randoms_t inside every game_t |
| speed | F20 | 1106 | S448 | killer_moves[2][MAX_PLY]: a ply's two killers 512 bytes apart |

**src/eval_tables.hpp**

| class | id | lines | step | what |
|---|---|---|---|---|
| false | E10 | 63 | S386 | 'A pawn priced at 78' (PAWN is 84) |

**src/evaluation.cpp**

| class | id | lines | step | what |
|---|---|---|---|---|
| dead | E09 | 4, 11, 17, 18 | S386 | unused includes |
| false | E10 | 95 | S386 | 'fitted value of 83' |
| false | E10 | 2535-2537 | S386 | mop-up 'Unneeded ... while weights are all zero' |
| false | E10 | 2661-2670 | S386 | 'at the identity neither is compiled in' (mop-up is) |
| false | E10 | 2614 | S386 | 'it is not the rule any more' against CLAUDE.md's hazard |
| false | E10 | 389 | S386 | undated '164 instructions' |
| construct | C7 | 942, 943, 944, 980 | S444 | lambdas all/any/at |
| construct | E11 | 3774 | S444 | std::conditional_t local |
| placement | E01 | 30-49 | S444 | move ordering at the head of evaluation.cpp |
| placement | E01 | 4330-4390 | S444 | capture_score / score_move at the tail of evaluation.cpp |
| comment | C1 | 373-498 | S444 | largest comment block of evaluation.cpp |

**src/evaluation.hpp**

| class | id | lines | step | what |
|---|---|---|---|---|
| false | E10 | 14-18 | S386 | undated timing '1.36 ns, against 15.93' |
| placement | E01 | 1165, 1195, 1234 | S444 | capture_score, quiet_history_sum, score_move in the header |
| comment | E15 | 21-43 | S444 | LAZY_EVAL_MARGIN described where it does not live |

**src/leaf_walk.cpp**

| class | id | lines | step | what |
|---|---|---|---|---|
| tool-only | F02 | 1-248 | S441 | datagen's corpus walk, whole file |

**src/leaf_walk.hpp**

| class | id | lines | step | what |
|---|---|---|---|---|
| tool-only | F02 | 1-162 | S441 | its header, whole file |

**src/log.hpp**

| class | id | lines | step | what |
|---|---|---|---|---|
| dead | B02 | 44-49 | S386 | to_hexstr, no caller (owner's) |
| dead | B05 | 9, 10 | S386 | commented-out log file |
| construct | C7 | 52-112 | S442 | class stopwatch_t (owner's) |

**src/openings.cpp**

| class | id | lines | step | what |
|---|---|---|---|---|
| dead | F11 | 9-13 | S386 | MSVC arm of U64 (no MSVC arm builds, DEC-130) |
| dead | F6 | 331-342 | S386 | swap_endian(uint32_t), no caller (owner's) |
| dead | F7 | 52, 56 | S386 | CASTLING_SIZE, TURN_SIZE, read by nothing |
| dead | TODO | 518 | S386 | 'More efficient way to loop over pieces' (S386's list) |
| redundant | F5 | 599-627 | S443 | poly_promo_to_bb_promo is the identity on 0..4 (owner's) |
| compact | F14 | 324, 331, 345, 368, 378 | S443 | three swap_endian overloads + entry_key/entry_field_16 |

**src/search.cpp**

| class | id | lines | step | what |
|---|---|---|---|---|
| dead | F09 | 7 | S440 | unused include <limits> |
| redundant | F01 | 1995, 2233 | S440 | one boolean computed twice under two names |
| redundant | F04 | 42-43 | S440 | one-argument history_gravity_update overload |
| redundant | F08 | 571-572 | S440 | zero_window_research() returns scouted_child() |
| redundant | F14 | 1671, 3699, 3733, 3779, 3843 | S440 | checkmate test written five times |
| compact | F13 | 1687, 1706, 1730, 1732, 1735, 1742 | S447 | TT entry copied into six locals |
| construct | F17 | 2996, 3003 | S447 | two lambdas memoising is_check |
| comment | C1 | 1891-1994 | S440 | largest comment block of search.cpp |
| structure | C2 | 1591-3399 | S447 | negamax_at |
| structure | C2 | 1127-1572 | S447 | quiescence |
| speed | F24 | 323-338 | S448 | lmr_node_adjustment's five ifs |

**src/search_params.hpp**

| class | id | lines | step | what |
|---|---|---|---|---|
| false | F29 | 746 | S386 | 'not asked for quiets at all' (it is) |
| comment | C3 | 50-1343 | S445 | the X-macro list |

**src/transposition_table.cpp**

| class | id | lines | step | what |
|---|---|---|---|---|
| redundant | F05 | 175-180 | S440 | tt_free = assert + tt_release |
| redundant | F18 | 311-385 | S440 | tt_store_entry scans the cluster twice |

**src/uci.hpp**

| class | id | lines | step | what |
|---|---|---|---|---|
| dead | F2 | 31, 32, 38 | S386 | searchmoves, ponder, mate_in_n_moves: never read or written |
| style | F26 | 104, 107 | S443 | reference out-parameters |

**src/utils.cpp**

| class | id | lines | step | what |
|---|---|---|---|---|
| dead | B02 | 135-139 | S386 | piece_to_char, only a commented-out call (owner's) |
| dead | B02 | 160-186 | S386 | print_bboard, no caller (owner's) |
| dead | B05 | 147 | S386 | commented-out call |
| compact | B12 | 101-109 | S442 | char_to_piece unordered_map (one letter table covers it) |

**src/utils.hpp**

| class | id | lines | step | what |
|---|---|---|---|---|
| dead | B02 | 14-18 | S386 | index_to_file, no caller (owner's helper) |

## The proofs

Each refactor commit is one class. A commit that mixes two owes both proofs.

### A comment-only commit

The release and the tune object code of every `src/` unit is byte-identical
before and after: `tools/object_identity.py --scratch <dir> <parent> <commit>`
(or `<parent> --worktree` before the commit), exit 0 and
`OBJECT-IDENTITY: identical`, read at `nice -n 19`. The commit's `Bench:` line
is the parent's (`No functional change`). Every mutant anchored on a changed
line is re-anchored in the same commit and `test_mutant_anchors` is green; a
comment-text anchor that moves is re-anchored on code text where the code
allows. Citations: `tools/plan_prose_check.py --citations` 0 flagged.

The tool on the engine itself (S423, a scratch clone of `2f874677`): the 104
comment lines of `src/search.cpp` from line 1891 removed and one word of a
comment of `src/data_structures.hpp` changed: release objects 21 of 21 and
tune 21 of 21 byte-identical, two files' tokens equal, exit 0. One token of
`tt_worth` in `src/transposition_table.cpp` changed (`-` to `+`): the two
objects of that unit differ in each build, in `.text`, `.eh_frame` and
`.symtab`, its tokens differ, exit 1.

What the tool cannot see, and what covers it:

- A build it does not make: Debug, the sanitizer build, PGO, another compiler
  or `-march`. In Release and tune `-DNDEBUG` removes every `assert`, and no
  file of `src/` names `__LINE__` or its kin (`S423_asserts.txt`), so a line a
  comment edit moves changes nothing in these objects. In Debug each `assert`
  embeds its line: the same edit changes the Debug object of each of the 13
  asserting files that has an assert below it. That is a changed line number in
  a message and nothing else, and the comment commit owes no Debug proof.
- A header no unit of `src/` includes, or an inline function or template no
  unit of `src/` uses, read by tests or tools: no `src/` object holds it. The
  tool compares the tokens (comments dropped) of every `src/` file whose text
  differs, and reports a difference.
- A comment's text read as data: a mutant anchor holding comment text (seven
  today) and a citation of a quoted phrase. `test_mutant_anchors` and
  `plan_prose_check.py --citations` see those. A comment cannot reach a macro:
  the preprocessor replaces each comment by a space before any expansion, so
  `#` cannot stringify one.

### A behaviour-neutral code change

INV-6: `tools/search_bench.py` gives identical node counts and best moves at
the parent and at the change, and the bench total is the parent's
(`No functional change`). Every mutant whose anchor the change moves is
re-anchored in the same commit and shown still killed:
`tools/mutation_check.py tools/mutants .ref-builds/mut --only <id>` for each,
its verdict in the step file. Where the change touches `make_move`,
`unmake_move`, the generator or the search, DEC-141's second tier: four
rounds of Debug self-play at 4+0.04 grepped for `Assertion`, and
`tools/gate_extra.sh` before the step completes. Tests that `memcmp` a whole
`board_t` read its padding: a layout change re-runs them in every build.

### A speed claim

Instruction counts, which do not move with load, and a timing read against
the session's A/A of two padded layouts (DEC-266). A change under that floor,
with instructions not moving the same way, is zero: it stays only when the
code is also simpler, and its step file says so. A speed claim never rests on
the six-bench spread below, which is one binary's.

### The closing non-regression SPRT

One SPRT closes the refactor (S450), with fastchess's `--nonreg` bounds
`{-5, 0}` nElo, alpha = beta = 0.05.

- Candidate: the commit that closes S449, the last refactor step.
- Reference: the commit before the refactor's first `src/` commit when every
  play-altering step that lands inside the refactor's span is itself closed by
  its own SPRT; otherwise the last such landing (S126's, S426's), with the
  refactor's commits before it covered by their own INV-6 proofs. The
  pre-registration names it with its bench total.
- Price, DEC-143's formula at 2110 games an hour (`adocs/plan.md`'s table):
  41861 games, 19.84 h, with the truth at the midpoint; 25591 games, 12.13 h,
  on a bound; the harness stops at 40000 games, 18.96 h.
- The abort rule and the three outcomes are the pre-registration's
  (DEC-143). Proposed: H1, the refactor closes; H0, the refactor's commits
  are bisected before anything else starts; no verdict at the cap is
  recorded as none and the owner rules.
- Who pre-registers: the coordinator, as the machine holder, in S450's file.

## Counts that moved since the analysis

- The owner's 2025 lines: the analysis read 4185 of 5543 from 2025 and 1358
  from 2026; `git blame` on `bitboard` reads 4436 and 1107, by author time and
  by committer time alike.
- Anchors spanning more than one line: 113 here, counting an anchor whose
  text holds a line break once leading and trailing ones are stripped; the
  analysis read 105.
- Test- and tool-only code: the analysis summed 45629 bytes of release
  functions present in `chesso` from a list of names. The census above reads
  reachability instead, less what the tune build, Debug code or a folded
  constant uses: 21919 bytes of external symbols named by tests, tools or no
  outside user, and 18736 bytes of internal ones. S423's first census, before
  its review, read 28485 and 21696: it counted those three uses as not
  reached (`CHESSO_PROJECT_SEED`, `gen_masks` and `print_move` among them).
  The second read 21955: it missed a read inside a constexpr function
  (`outpost_score`, 36 bytes).

Not re-derived, so not relied on by any step: the analysis's coverage run,
its instruction profile (callgrind) and its count of the owner's lines still
in today's `src/`. A step that needs one of them measures it.
