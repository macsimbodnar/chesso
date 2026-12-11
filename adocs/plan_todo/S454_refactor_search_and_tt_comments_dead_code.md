id:         S454
goal:       the search's and the transposition table's files hold only the comments the code cannot say and no dead or redundant code, in the owner's style (the refactor's step 1, DEC-408); no step alters play
accepts:    (1) a comment-only commit first over `src/search.cpp`, `src/search.hpp`, `src/transposition_table.cpp`, `src/transposition_table.hpp` and `src/correction_history.hpp`, every comment held to rules 10 and 15 of `DEV_MANUAL.md`'s "Code style of the engine (`src/`)", proved by `tools/object_identity.py` exit 0 against its parent (release and tune) and `No functional change`; (2) then the dead and redundant code of `adocs/data/S423_findings.txt`'s S440 rows removed (the boolean computed twice, the one-argument `history_gravity_update`, `zero_window_research`, `tt_free`, the second cluster scan of `tt_store_entry`, the five checkmate tests, the `correction_table_t` template and its comment, the unused include), each row first shown to hold or dropped with the reason, proved by INV-6 (`tools/search_bench.py` identical node counts and best moves, same bench total); (3) every mutant whose anchor the step moves is re-anchored in the same commit and shown killed by `tools/mutation_check.py --only <id>`, the list and verdicts in this file, `test_mutant_anchors` green; (4) DEC-141's second tier before completion: Debug self-play, four rounds at 4+0.04, no `Assertion` in its log, and `tools/gate_extra.sh`; (5) `tools/plan_prose_check.py --citations` 0 flagged: the cited `MATE_MIN`, `quiescence`, `census_cutoff`, `tt_eval_to_store`, `tt_allocate` and `tt_resize` kept, or the citing step file reworded in the same commit; (6) comment lines and code lines of the five files before and after, by `adocs/data/S423_lines.py`, in this file; (7) S312's two guards over the comment commit: a clean reader on a fresh context reads old against new over every rewritten or removed comment for information lost, and an encoding, a format rule, a hazard or a bound the old text held survives in the code, in a short comment or in `adocs/`, its findings fixed and its count of meaning-changing errors per 1000 comment lines recorded in this file; more than one per 1000 after that review stops the step for the owner
touches:    src/search.cpp, src/search.hpp, src/transposition_table.cpp, src/transposition_table.hpp, src/correction_history.hpp, src/data_structures.hpp, tests/, tools/mutants/, adocs/plan_todo/
excludes:   any change to what the engine computes or plays; any test relaxed or deleted; the search's probes and `negamax_at`'s structure (S447); the efficiency changes (S448); the zero-weight evaluation terms
decisions:  DEC-408, DEC-266, DEC-141, DEC-142, DEC-392
closes:
paused_by:
author:
done:

## Why

The owner ruled on 2026-12-10 that the engine's code is refactored before phase one closes (DEC-408): dead and
redundant code out, comments only where the code is not clear. `src/search.cpp` is the file with the most comment
lines: 2022 of 3963, 58.6 %. S423's record (`adocs/data/S423_refactor_analysis.md`) has the counts and the findings
by line.

## Order and price

The refactor's first `src/` step. It starts after S126's landing and S351 have landed: S126's staged diff touches
`tests/test_engine.cpp`, where the `tt_free` calls this step edits are, and `tests/CMakeLists.txt`; S351's touches
`src/chesso.cpp` and `tests/CMakeLists.txt`. S102, carried, holds staged diffs in two worktrees (`chesso-s102p1` and
`chesso-s102p1b`) on `src/data_structures.hpp`, which this step edits for `correction_table_t` and its comment, and
on `src/eval_trace.hpp`, `src/evaluation.cpp` and `src/evaluation.hpp`: this step does not wait for it; the refactor
lands first and S102 rebases its diff when it is taken up. S383 and S393 touch `src/search.cpp` and
`src/transposition_table.cpp`: if either holds an uncommitted diff when this step would land, this step waits for its
landing; if not started, it is written on top of this one.

Counted work at `2f874677` (`adocs/data/S423_findings.txt`): the five files hold 1844 code and 2440 comment lines;
the S440 rows cover 246 lines. Mutants anchored in the five files: 190 (`search.cpp` 182,
`transposition_table.cpp` 5, `correction_history.hpp` 2, `transposition_table.hpp` 1), three of them on comment
text (`NB01`, `M03`, `TC04`); eleven sit in the S440 rows' lines. Tests call `tt_free` (`tests/test_engine.cpp`):
removing it edits those calls and no assertion.

Proof classes: comment-only (object identity), then behaviour-neutral (INV-6, re-anchored mutants killed); the second
tier, because the search is touched. Agent work about a day; machine: four object builds, `search_bench.py`, the
mutation runs of the re-anchored mutants and the self-play, in compile windows the coordinator gives. No step alters
play.

## Amendment, 2026-12-11 (the id, by the coordinator, DEC-442)

This step was S440 when S423 filed it. The MacBook took the same id for another step on 2026-12-11, neither
machine holding the other's allocation, and the merge of that day held two steps on it. This one, not started,
was given S454, and the MacBook's keeps S440 (DEC-442). Nothing else in this file is changed: "the S440 rows" of
`adocs/data/S423_findings.txt`, in accept (2) and under "Order and price", are the rows that file labels S440.
They are this step's, and S423's record keeps the id it was written with.
