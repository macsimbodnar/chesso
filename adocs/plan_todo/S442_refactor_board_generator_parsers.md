id:         S442
goal:       the board, the generator and the parsers (`bitboard.*`, `data_structures.hpp`, `bb_tables.hpp`, `utils.*`, `log.hpp`) hold only the comments the code cannot say and are compacted to the owner's style (the refactor's step 4, DEC-408); no step alters play
accepts:    (1) a comment-only commit first over the seven files, every comment held to rules 10 and 15 of `DEV_MANUAL.md`'s "Code style of the engine (`src/`)", proved by `tools/object_identity.py` exit 0 against its parent and `No functional change`; (2) then the S442 rows of `adocs/data/S423_findings.txt`, each first shown to hold or dropped with the reason, in commits of one class each: the letter map and `generate_FEN`'s piece switch as tables, `fix_weirdo_castling` once, the bishop and rook blocks of `initialize_game_const_data` as one, the promotion maps, the color template that only picks a base index, the six generator wrappers, `cleanup_board`'s rewrites, `transposition_table_t::entry_count`, `position_t`'s operators, `enum class repetition_kind_t`, `class stopwatch_t` as a plain struct, `colour` as `color` -- each code commit proved by INV-6 (`tools/search_bench.py` identical node counts and best moves, same bench total); (3) `data_structures.hpp` stays one header (DEC-408 (4)); every struct whose layout changes has its size and offsets re-read by `adocs/data/S423_structs.py` and the tests that `memcmp` a `board_t` green in every build; (4) every mutant whose anchor the step moves is re-anchored in the same commit and shown killed by `tools/mutation_check.py --only <id>`, verdicts in this file; (5) DEC-141's second tier before completion: Debug self-play, four rounds at 4+0.04, no `Assertion`, and `tools/gate_extra.sh`; deep perft unchanged; (6) `tools/plan_prose_check.py --citations` 0 flagged: `add_piece`, `remove_piece`, `move_piece`, `load_FEN`, `project_random_next`, `algebraic_to_move`, `pawn_entry_t` and `tt_entry_t` kept, or the citing step file reworded in the same commit; (7) comment and code lines of the seven files before and after, by `adocs/data/S423_lines.py`, in this file; (8) S312's two guards over every comment commit: a clean reader on a fresh context reads old against new over every rewritten or removed comment for information lost, and an encoding, a format rule, a hazard or a bound the old text held survives in the code, in a short comment or in `adocs/`, its findings fixed and its count of meaning-changing errors per 1000 comment lines recorded in this file; more than one per 1000 after that review stops the step for the owner
touches:    src/bitboard.cpp, src/bitboard.hpp, src/data_structures.hpp, src/bb_tables.hpp, src/utils.cpp, src/utils.hpp, src/log.hpp, tests/, tools/mutants/, adocs/plan_todo/
excludes:   any change to what the engine computes or plays; any test relaxed or deleted; the test- and tool-only code (S446); `load_FEN`'s staging and the `tables` parameter (S447); the efficiency changes, the shared Zobrist keys and the unmake hooks among them (S448); the owner's `#define` move and bit macros, which stay
decisions:  DEC-408, DEC-266, DEC-141, DEC-142, DEC-171
closes:
paused_by:
author:
done:

## Why

DEC-408: compact, uniform, the owner's style. The seven files hold 3312 code and 1615 comment lines at `2f874677`
(`adocs/data/S423_findings.txt`); the S442 rows cover 397 lines, `data_structures.hpp` is 58.7 % comment
(`adocs/data/S423_lines.txt`).

## Order and price

After S348 (the SAN parser in `src/bitboard.cpp`), S353 (the FEN fullmove number in `src/bitboard.cpp`) and S411
(the mask tables in `src/bb_tables.hpp`) have landed, and after S386, whose dead code this step does not repeat: a
refactor step never lands on a file a pending step's uncommitted diff touches, and these three are written against
today's text. Carried steps that touch these files (S032, S133, S402, carried out of phase one) cite `add_piece`, `remove_piece`
and `move_piece`; those names stay, as `make_move`'s hook alphabet (`CLAUDE.md`'s hazards) needs them. S102, carried,
holds staged diffs in two worktrees (`chesso-s102p1` and `chesso-s102p1b`) on `src/data_structures.hpp`, which this
step edits: this step does not wait for it; the refactor lands first and S102 rebases its diff when it is taken up.

Counted work: mutants anchored in the seven files 21 (`bitboard.cpp` 20, `data_structures.hpp` 1), one of them on
comment text (`M36`); none in the S442 rows' lines. Symbol citations into these files from pending step files: 9
(`adocs/data/S423_citations.txt`).

Proof classes: comment-only, then behaviour-neutral, with a layout re-read where a struct changes; the second tier,
because the generator and `make_move` are touched. Agent work two to three days; machine: object builds,
`search_bench.py`, the mutation runs and the self-play in compile windows. No step alters play.
