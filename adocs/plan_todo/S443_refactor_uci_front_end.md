id:         S443
goal:       the UCI front end (`chesso.cpp`, `uci.hpp`, `openings.*`, `main.cpp`) holds only the comments the code cannot say and is compacted to the owner's style (the refactor's step 5, DEC-408); no step alters play
accepts:    (1) a comment-only commit first over `src/chesso.cpp`, `src/uci.hpp`, `src/openings.cpp`, `src/openings.hpp`, `src/openings_embedded.S` and `src/main.cpp`, every comment held to rules 10 and 15 of `DEV_MANUAL.md`'s "Code style of the engine (`src/`)", proved by `tools/object_identity.py` exit 0 against its parent and `No functional change`; (2) then the S443 rows of `adocs/data/S423_findings.txt`, each first shown to hold or dropped with the reason: `promotion_to_string` and `poly_promo_to_bb_promo` replaced by the forms they duplicate, the byte-order helpers as one, the four legality searches as one, the per-handler `Command [x]` log lines as one (the analysis reads five as naming another command), the promotion switch as a table -- each code commit proved by INV-6 and `test_uci_surface` unchanged; (3) every mutant whose anchor the step moves is re-anchored in the same commit and shown killed by `tools/mutation_check.py --only <id>`, verdicts in this file; (4) `tools/plan_prose_check.py --citations` 0 flagged: `command_ponderhit` kept, or S386's file reworded in the same commit; (5) comment and code lines of the six files before and after, by `adocs/data/S423_lines.py`, in this file; (6) DEC-141's second tier before completion: Debug self-play, four rounds at 4+0.04, no `Assertion` in its log, and `tools/gate_extra.sh`; (7) S312's two guards over every comment commit: a clean reader on a fresh context reads old against new over every rewritten or removed comment for information lost, and an encoding, a format rule, a hazard or a bound the old text held survives in the code, in a short comment or in `adocs/`, its findings fixed and its count of meaning-changing errors per 1000 comment lines recorded in this file; more than one per 1000 after that review stops the step for the owner
touches:    src/chesso.cpp, src/uci.hpp, src/openings.cpp, src/openings.hpp, src/openings_embedded.S, src/main.cpp, tests/, tools/mutants/, adocs/plan_todo/
excludes:   any change to what the engine computes, plays or prints over UCI; any test relaxed or deleted; the root loop's staging (S447); the UCI `test` command and the tune build's switches and censuses, which stay; the version stamp (S387)
decisions:  DEC-408, DEC-141, DEC-142, DEC-171
closes:
paused_by:
author:
done:

## Why

DEC-408. `src/chesso.cpp` is 2720 lines, 799 of them comment, with 113 comment lines naming an id; the six files
hold 2098 code and 1071 comment lines at `2f874677` (`adocs/data/S423_findings.txt`).

## Order and price

After S351 and S354 (both edit `src/chesso.cpp`; S351's diff is uncommitted today) and S393 (`src/chesso.cpp` and
the transposition table's files), and after S386; before S387, the last `src/` change, and before S429, which reads
the inherited lines after the refactor's last change to them.

Rule 10 keeps the Polyglot table's source citation above `polyglot_randoms` in `src/openings.cpp` in place; the
decision id in it (DEC-121) goes in this step's comment commit, as every id does.

Row F26 of the findings (the reference out-parameters of `src/uci.hpp`) is not applied: rule 4 asks for pointers
for engine state only, and the owner's 2025 handlers take their arguments by reference.

Counted work: mutants anchored in the six files 18, all in `chesso.cpp`, one of them on comment text (`K06`); none in
the S443 rows' lines. Symbol citations into these files: 1 (`adocs/data/S423_citations.txt`).

Proof classes: comment-only, then behaviour-neutral, with `test_uci_surface` as the guard of what the engine prints.
The root loop is the search's, so the step owes DEC-141's second tier (accept (6)). Agent work two days; machine: object builds, `search_bench.py`, the mutation
runs in compile windows. No step alters play.
