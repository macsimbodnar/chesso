id:         S446
goal:       the test- and tool-only code that moves cleanly leaves the engine library for the support library S441 made, and the refactor's result so far is shown to the owner, who decides whether S447 and S448 start (the refactor's step 8 and its checkpoint, DEC-408 (1) and (3)); no step alters play
accepts:    (1) each candidate of `adocs/data/S423_symbols.txt` -- a symbol no release, tune or Debug link of the engine keeps, whose value no kept engine code reads, named by tests, tools or no outside user (in `src/bitboard.cpp` the SAN writer and reader with their helpers `count_legal_moves` and `get_ambiguous_move`, `see`, `is_capturing_king`, `is_position_repeated`, `magic_is_collision_free`, `is_move_legal`, and the three-argument `generate_quiets(bb_tables_t const*, board_t const*, unsigned int*)`, not the masks one the search calls; the test-only constants of `src/data_structures.hpp`; the census's other rows) -- gets a verdict in this file: moved to the support library, or kept with the reason: the engine reads its value, the tune build names it, Debug code names it (an `assert`, an `#ifndef NDEBUG` block or a `LOG_*` line), it reads a unit's file-local state, or it is a probe of the evaluation or the search, which stay (DEC-408 (3)); (2) before a symbol moves, a release, a tune and a Debug build of the engine alone (`chesso`, no test or tool target) still link without it, each build's command and exit in this file; (3) each move is proved by `tools/object_identity.py` on every engine unit the move does not edit, and by INV-6 (`tools/search_bench.py` identical node counts and best moves, same bench total); (4) `adocs/data/S423_symbols.py` re-run after the moves, its output beside this file's verdicts; (5) every mutant whose anchor the step moves is re-anchored in the same commit and shown killed by `tools/mutation_check.py --only <id>`; `tools/plan_prose_check.py --citations` 0 flagged (`algebraic_to_move` is cited by S386); (6) DEC-141's second tier before completion: Debug self-play, four rounds at 4+0.04, no `Assertion`, and `tools/gate_extra.sh`; (7) the checkpoint: a summary for the owner in this file -- lines of `src/` before the refactor and now by `adocs/data/S423_lines.py`, with the lines moved under `tools/support/` counted as their own row (S441's accept (8)) and neither as `src/` nor dropped; each step's commits and proofs; the symbols moved; and a bench reading against S423's quiet baseline (`adocs/data/S423_bench6.txt`, six runs by `adocs/data/S423_bench6.py` at `2f874677`, 4586026 nodes, mean 3904919 nps), that baseline re-taken by the same script at the parent of the refactor's first `src/` commit when a landing that alters play (S126's) moved the bench total in between: nodes equal to the baseline's, and the mean nps beside DEC-266's floor -- shown to him, and his word on S447 and S448 recorded as a decision before either starts
touches:    src/bitboard.cpp, src/bitboard.hpp, src/data_structures.hpp, src/CMakeLists.txt, tests/, tools/, tools/mutants/, adocs/plan_todo/, adocs/data/
excludes:   any change to what the engine computes or plays; the evaluation's and the search's probes; `print_nice_board` and `print_move`, which stay (DEC-408 (5)); `data_structures.hpp` split (DEC-408 (4)); S447 and S448's work before the owner's word
decisions:  DEC-408, DEC-141, DEC-142
closes:
paused_by:
author:
done:

## Why

DEC-408's answer (3): the test- and tool-only code that moves cleanly goes to a support library the tests link, and
the probes stay. His answer (1): the result is shown to him after this step, and steps 9 and 10 (S447, S448) start on
his word. S423's census (`adocs/data/S423_symbols.txt`) finds in `src/bitboard.cpp` 10 symbols that no release, tune
or Debug link of the engine keeps and whose value no kept engine code reads, 13919 bytes in the release objects,
named by tests, tools or no outside user; across the engine's units, 63 such symbols and 21919 bytes, most of them
the evaluation's and the search's probes, which stay. Its other classes are reasons to keep: `CHESSO_PROJECT_SEED`
is read by `init_zobrist` and `outpost_score` inside the constexpr `outpost_part_live` (the engine reads their value),
`gen_masks` and `print_move` are named by Debug code. Each candidate's definition was also blanked and its unit
compiled at `2f874677` (`adocs/data/S423_candidates_compile.txt`): all 61 definitions compile away, `count_legal_moves`
and `get_ambiguous_move` only together with `move_to_algebraic`, their one caller, so the three move together;
accept (2) repeats the check on the tree the move starts from, and adds the links. The S446 rows of
`adocs/data/S423_findings.txt` cover 603 lines.

INV-6 reads nodes, and no time control sees the refactor before S450: the checkpoint's bench reading is the owner's
one look at speed before he decides on S447 and S448.

## Order and price

After S442, S443 and S444, so that each moved function is moved once, already in the owner's style, and after S348,
which edits the SAN reader in `src/bitboard.cpp`. The support library is S441's.

Counted work: no mutant anchors in the S446 rows' lines at `2f874677`; the mutants of `src/bitboard.cpp` (20) are
re-checked where a move shifts their text. The test and tool objects that name `src/bitboard.cpp`'s candidates in
the census: `test_chesso`, `test_datagen`, `test_engine`, `test_invariants`, `test_leaf_walk`, `test_movegen`,
`test_search`, `debug_perft_app`, `magic_gen`, `make_book`, `pgn_to_positions`; each links the support library after
the move.

Proof classes: a move, by object identity of the untouched units and INV-6; the second tier, because the generator's
file is edited. Agent work two days; machine: object builds, `search_bench.py`, the mutation runs and the self-play.
Then the owner's review, on his calendar. No step alters play.
