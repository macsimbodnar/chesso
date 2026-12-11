id:         S448
goal:       the engine's data and hot paths are made leaner where the change is simpler or measured faster -- the search state's layout, the killers per ply, 16-bit correction entries, one set of Zobrist keys, unmake through the side-templated hooks in place of the runtime-dispatched ones (the evaluation's accumulator hooks themselves stay, INV-4), the en-passant square by `x ^ 8`, no redundant legality scans (the refactor's step 10, DEC-408); no step alters play
accepts:    (1) started only on the owner's word after S446's checkpoint, recorded as a decision, and in the scope that word gives; (2) each change of the S448 rows of `adocs/data/S423_findings.txt` and the list above in a commit of its own, first shown to hold or dropped with the reason; (3) every commit proved by INV-6 (`tools/search_bench.py` identical node counts and best moves, same bench total); a struct whose layout changes re-read by `adocs/data/S423_structs.py`, and the tests that `memcmp` a `board_t` green in every build; (4) each change kept only if the code is simpler, or if its speed is measured above the session's A/A floor of two padded layouts with instructions moving the same way (DEC-266); a change under the floor that is not simpler is reverted and recorded as zero in this file; (5) every mutant whose anchor the step moves is re-anchored in the same commit and shown killed by `tools/mutation_check.py --only <id>`, verdicts in this file; (6) DEC-141's second tier before completion: Debug self-play, four rounds at 4+0.04, no `Assertion`, `tools/gate_extra.sh` with deep perft and the sanitizer build's bench equal to Release's; (7) the 16-bit correction entries are shown to hold every value the shipped and the tune ranges admit, by a compile-time assert
touches:    src/data_structures.hpp, src/bitboard.cpp, src/bitboard.hpp, src/search.cpp, src/correction_history.hpp, src/chesso.cpp, tests/, tools/, tools/mutants/, adocs/plan_todo/
excludes:   any change to what the engine computes or plays; the carried speed steps S401, S402, S032 and S030, which stay in phase three (DEC-392 (1), DEC-394); any test relaxed or deleted
decisions:  DEC-408, DEC-266, DEC-141, DEC-142, DEC-392
closes:
paused_by:
author:
done:

## Why

DEC-408: more efficient, "compattando le struct, rimuovendo branch o path non necessari, rimuovendo dati che non sono
necessari o utili". At `2f874677` (`adocs/data/S423_structs.txt`): `search_state_t` is 1467136 bytes with 7 in holes
and holds `killer_moves[2][128]`, a ply's two killers 512 bytes apart; `zobrist_randoms_t`, 12960 bytes, sits inside
every `game_t`; `transposition_table_t` carries 6 bytes in holes and 7 at its tail.

## Order and price

After S447 and on the owner's word; the last refactor step that changes `src/` code.

Counted work: seven mutants anchor in the S448 rows' lines at `2f874677` (in `lmr_node_adjustment`);
`make_move` and `unmake_move` carry the board mutants of `src/bitboard.cpp` (20 in the file). `make_move` is the NNUE
hook (`CLAUDE.md`'s hazards): `add_piece`, `remove_piece` and `move_piece` stay its alphabet, and every evaluation
term stays accumulated (INV-4): row B23 changes which form of the hooks `unmake_move` calls, not whether it calls
them. `tools/magic_gen.cpp` reads `game.hash_randoms` to compare the engine's keys, so the one set of Zobrist keys
edits it.

Proof classes: behaviour-neutral and a speed claim each; the second tier, because `make_move`, `unmake_move` and the
search are touched. Agent work three to four days; machine: per change an INV-6 run, an instruction count and a
timing against the session's A/A floor (30 to 60 minutes with its perturbations, S386's figure), the mutation runs
and the self-play. No step alters play.
