id:         S447
goal:       the long search and parser functions read as labelled stages, templates that buy nothing measured become tables or plain code, and the code is uniform in its constant form, its spelling of color and its access to the attack tables (the refactor's step 9, DEC-408); no step alters play
accepts:    (1) started only on the owner's word after S446's checkpoint, recorded as a decision, and in the scope that word gives; (2) `negamax_at`, `quiescence`, `load_FEN` and the root loop of `iterative_deepening_search` each read as labelled stages, rule 11 of `DEV_MANUAL.md`'s "Code style of the engine (`src/`)", in commits of one function each; `generate_moves_body` (372 lines) and `make_move_impl` (194), neither a search routine nor a parser, each brought under 150 lines, and if the split is slower above the floor of accept (4), the function stays whole and the owner is asked whether rule 11 names it as an exception with that measurement as the reason, his answer recorded as a decision; (3) each template kept only where a gain above DEC-266's floor needs it, the rest tables or plain code; one constant form (rule 13); `colour` nowhere in `src/`; one way to reach the attack tables (the `tables` parameter or `game_tables()`); (4) every commit proved by INV-6 (`tools/search_bench.py` identical node counts and best moves, same bench total), and its instruction count by `perf stat` against its parent, a rise read against the session's A/A floor (DEC-266): a change that is slower above the floor is not kept; (5) every mutant whose anchor the step moves is re-anchored in the same commit and shown killed by `tools/mutation_check.py --only <id>`, verdicts in this file; (6) DEC-141's second tier before completion: Debug self-play, four rounds at 4+0.04, no `Assertion`, and `tools/gate_extra.sh`; (7) `tools/plan_prose_check.py --citations` 0 flagged
touches:    src/search.cpp, src/search.hpp, src/bitboard.cpp, src/bitboard.hpp, src/chesso.cpp, src/evaluation.cpp, src/evaluation.hpp, src/data_structures.hpp, tests/, tools/mutants/, adocs/plan_todo/
excludes:   any change to what the engine computes or plays; the evaluation's term functions' structure (phase two); the efficiency changes (S448); any test relaxed or deleted
decisions:  DEC-408, DEC-266, DEC-141, DEC-142
closes:
paused_by:
author:
done:

## Why

DEC-408: uniform and linear to read, simple. `negamax_at` is 1810 lines, `load_FEN` 527, `iterative_deepening_search`
479, `quiescence` 446 at `2f874677` (`adocs/data/S423_lines.txt`); `generate_moves_body` (372) and `make_move_impl`
(194) break rule 11 today, being neither a search routine nor a parser; the `tables` parameter and `game_tables()` both
reach the attack tables, at 14 sites of `src/bitboard.cpp` alone (`adocs/data/S423_findings.txt`).

## Order and price

After S454, S441 to S446 and the owner's word at S446's checkpoint; before S448. Nothing pending touches these functions
then.

Counted work: 152 mutants anchor in the S447 rows' lines at `2f874677`, most of them in `negamax_at` and
`quiescence`: the largest re-anchoring of the refactor. Staging one function per commit bounds each commit's set.

Proof classes: behaviour-neutral with a speed check, the second tier because the search and the generator are
touched. Agent work four to six days; machine: `search_bench.py` and `perf stat` per commit, the mutation runs of
the moved anchors and the self-play, in compile windows; the A/A floor of the session read once per timing session.
No step alters play.
