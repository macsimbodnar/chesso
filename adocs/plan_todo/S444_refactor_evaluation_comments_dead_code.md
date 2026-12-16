id:         S444
goal:       the evaluation's files hold only the comments the code cannot say, no dead code, and no move ordering; the terms' definitions are one document under `adocs/` (the refactor's step 6, DEC-408); no step alters play
accepts:    (1) the definitions and history of the evaluation's terms, now in comment blocks of `src/evaluation.cpp`, `src/evaluation.hpp`, `src/eval_tables.hpp` and `src/eval_trace.hpp`, are one document under `adocs/`, each term with its feature, its sign convention and the decision that admitted it; (2) a comment-only commit over the four files, every comment held to rules 10 and 15 of `DEV_MANUAL.md`'s "Code style of the engine (`src/`)", proved by `tools/object_identity.py` exit 0 against its parent and `No functional change`; (3) then the S444 rows of `adocs/data/S423_findings.txt`, each first shown to hold or dropped with the reason: the move ordering (`capture_score`, `quiet_history_sum`, `score_move` and their tables) moved out of the evaluation's files to the search's side, the `std::conditional_t` local and the lambdas as plain code -- each code commit proved by INV-6 (`tools/search_bench.py` identical node counts and best moves, same bench total); (4) the zero-weight terms, their tuner columns and the evaluation's probes stay (DEC-408, DEC-392 (3)); (5) every mutant whose anchor the step moves is re-anchored in the same commit and shown killed by `tools/mutation_check.py --only <id>`, verdicts in this file; (6) `tools/plan_prose_check.py --citations` 0 flagged: the 13 citations into these files kept or the citing step file reworded in the same commit; `test_trace_sink_tls` and the tune and trace builds green; (7) comment and code lines of the four files before and after, by `adocs/data/S423_lines.py`, in this file; (8) DEC-141's second tier before completion: Debug self-play, four rounds at 4+0.04, no `Assertion` in its log, and `tools/gate_extra.sh`, the move ordering's move touching the search; (9) S312's two guards over every comment commit: a clean reader on a fresh context reads old against new over every rewritten or removed comment for information lost, and an encoding, a format rule, a hazard or a bound the old text held survives in the code, in a short comment or in `adocs/`, its findings fixed and its count of meaning-changing errors per 1000 comment lines recorded in this file; more than one per 1000 after that review stops the step for the owner
touches:    src/evaluation.cpp, src/evaluation.hpp, src/eval_tables.hpp, src/eval_trace.hpp, src/search.cpp, src/search.hpp, tests/, tools/mutants/, adocs/, adocs/plan_todo/
excludes:   any change to what the engine computes or plays; any weight, table or term changed or removed; the evaluation's structure beyond dead code, comments and the move ordering (phase two); any test relaxed or deleted
decisions:  DEC-408, DEC-392, DEC-141, DEC-142, DEC-259
closes:
paused_by:
author:
done:

## Why

DEC-408. The four files hold 3087 code and 2438 comment lines at `2f874677`; `src/evaluation.hpp` is 72.5 % comment
(`adocs/data/S423_findings.txt`, `adocs/data/S423_lines.txt`). Move ordering is the search's and lives in the
evaluation's files today (the analysis's E01).

## Order and price

After S126's landing (its diff, uncommitted today, touches `src/eval_tables.hpp` and `src/evaluation.cpp`), S382 and
S383 (both on `src/evaluation.cpp`) and S426 (the game-phase weights, which alters play and is decided by its own
SPRT), and after S386. A refactor step never lands on a file a pending step's uncommitted diff touches. S102, carried,
holds staged diffs in two worktrees (`chesso-s102p1` and `chesso-s102p1b`) on `src/eval_trace.hpp`,
`src/evaluation.cpp` and `src/evaluation.hpp`, all three edited here: this step does not wait for it; the refactor
lands first and S102 rebases its diff when it is taken up.

Counted work: mutants anchored in the four files 27 (`evaluation.cpp` 26, `evaluation.hpp` 1), two on comment text
(`PT03`, `PT08`); one in the S444 rows' lines (`M30_mvv_lva_sign`, on the move ordering this step moves). Symbol
citations into these files: 13 (`adocs/data/S423_citations.txt`), from S102, S126, S266, S382 and S383.
`tests/test_trace_sink_tls.sh` reads the `eval_trace` namespace's `sink` by name: rule 3's "no namespace" is
applied there only with that test re-fixed in the same commit, or the namespace kept and the reason stated here.

Proof classes: comment-only, then behaviour-neutral. Moving the move ordering touches the search: DEC-141's second
tier (accept (8)). Agent work two to three days; machine:
object builds, `search_bench.py`, mutation runs and self-play in compile windows. No step alters play.

## Amendment, 2026-12-12 (the coordinator's ruling at S126's close, on its fast check's fifth round)

A comment block on the clamp of `src/search_params.hpp` `LAZY_EVAL_MARGIN` that the S444 rows of
`adocs/data/S423_findings.txt` "S444: 7 rows" do not name; nothing above is changed. Read at `f527d633`: the block
`src/evaluation.hpp` "The largest correction the expensive terms are allowed to apply", between the declarations
`src/evaluation.hpp` `evaluate_expensive_terms` and `src/evaluation.hpp` `game_phase`, keeps its paragraphs on 184,
`src/evaluation.hpp` "the clamp still never binds on that corpus" among them, as history ("kept as they were
measured"); its last value is `src/evaluation.hpp` "275 since S122's phase 2", and it does not say that the margin is
300 since S126 (DEC-371 (6)). It is stale by omission and log-shaped, S312's class, whose `src/` part the refactor's
comment steps carry. Accept (2) holds it to rule 10; what it bounds survives where accept (9) puts it, at the current
value. The false clause in the comment above `src/evaluation.cpp` `expensive_score` is S386's (its amendment of the
same date). The citations here and in S386's amendment are symbol and phrase citations into these files beside the 13
counted above, kept or reworded under accept (6).
