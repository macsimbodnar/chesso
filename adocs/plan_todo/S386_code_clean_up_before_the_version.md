id:         S386
goal:       the release tree carries no dead code, no stale TODO and no false statement about the code, and the pass is proved behaviour-neutral by identical node counts (DEC-392 (3): "clean up the code" is the code)
accepts:    (1) the inventory first, written into this file before any edit: `git grep -n -E 'TODO|FIXME|XXX'` over `src/`, `tools/`, `tests/`, `cmake/`, `CMakeLists.txt` and the root scripts, and dead code found by a method stated here (a function no target references, a commented-out block, an `#if 0`), each item with its verdict -- removed, or replaced by one sentence stating the deliberate absence and its decision; at least the four of 2026-12-02: `src/openings.cpp`'s "More efficient way to loop over pieces", the commented check and mate flags under "Use this" in `src/bitboard.cpp` `algebraic_to_move` (after S348, which edits that function), the bare TODO in `src/chesso.cpp` `command_ponderhit` (pondering is absent by DEC-138 and carried to phase three), and the `-Ofast` TODO in `CMakeLists.txt`; (2) the false and stale statements, each corrected to what the code does and traced to the code path that does it: `MANUAL.md`'s known-bugs entry saying forward futility pruning, razoring and singular extensions are absent (present: S109, S116, S097, and `adocs/specs.md`'s search rows say so); "S220 measures the trend" in `adocs/specs.md` and in `DEV_MANUAL.md` (S220 was retired unrun, DEC-196); `adocs/specs.md`'s Open items that predate DEC-384 and DEC-392 brought to DEC-394; every other entry of `MANUAL.md`'s known-bugs list re-read against the tree, an entry S379 or S380 re-measured taken from its record; (3) the dormant evaluation terms stay, documented as dormant (DEC-392 (3)): `adocs/specs.md` lists each group that sits at zero weight in no expression, with the decision that left it there -- S135's bad bishop and rammed share, tempo (S136), S125's doubled-by-file and backward-by-rank terms, S122's defenders, S124's endgame-scale cells, S102's outpost and space columns -- and the comment at each group's code says the same, one sentence; (4) INV-6 at every commit that touches `src/`: bench and `tools/search_bench.py` at depths 9 and 12 identical to the parent in node counts and best moves, the message `No functional change`; where only comments moved, the two objects' code compared; a timing only if the pass claims a speed effect, by DEC-266's method; (5) a comment is edited only where it is false or names a TODO: the comment work S311 to S313 describe stays parked (DEC-342, DEC-392 (3)); (6) the TESTS gate in both builds and the format check green at every commit; `MANUAL.md` and `DEV_MANUAL.md` checked
touches:    src/, tests/, tools/, cmake/, CMakeLists.txt, fastchess.sh, rating.sh, build_release.sh, MANUAL.md, DEV_MANUAL.md, adocs/specs.md
excludes:   any change to what the engine computes or plays; any test relaxed, deleted or weakened; removing the dormant terms (DEC-392 (3)); the log-shaped comment blocks, which are S312's; `adocs/data/`, `adocs/plan_done/` and `adocs/audit/`, which are evidence; `README.md`, the owner's
decisions:  DEC-138, DEC-171, DEC-196, DEC-266, DEC-342, DEC-348, DEC-392, DEC-394
closes:
paused_by:
author:
done:

## Why

The owner's words for the close: "clean up the code". DEC-392 (3) reads them as the code -- dead code, stale TODOs and
false statements, proved by identical node counts -- and leaves the comment work parked and the dormant terms in the
tree. The release is the first version a reader meets; a known-bugs list that says razoring is absent, and a
manual that cites a step retired in September, are what that reader would meet first.

## Order and price

After every part-II step that touches `src/` (S351, S354, S353, S382, S383, S348) and after S126 closes, so that the
inventory is taken on the tree the release ships; before S387, so that the version stamp is the last `src/` change.
Machine: bench and `tools/search_bench.py` in a compile window, minutes (S368's INV-6 proof ran so); a timing, if one
is claimed, 30 to 60 minutes with its perturbations (DEC-266). Agent work about one to two days (the triage's figure
of 2026-12-02, an estimate).

## Amendment, 2026-12-06 (S385's findings F14 and F17, by the coordinator)

Two false statements join the inventory accept (1) starts from; nothing above is changed.

- `books/fetch_book.sh` says "the repository bundles nothing whose licence is unstated". S385 read files in the
  tree whose source states no terms (its F1, F3, F4 and F6). The sentence is reworded to what holds once the owner
  has answered S385's questions, or removed.
- `src/bb_tables.hpp`'s header, written by S211, says every table that is not a magic is derived and not typed;
  five are typed (S385's F16). S411 makes the sentence true. If S411 has not landed when this step runs, the header
  is reworded here instead.

## Amendment, 2026-12-10 (the owner's rulings, DEC-408 and DEC-411 (1), by the coordinator)

Two things join this step; nothing above is changed.

- This step is step 3 of the refactor the owner ruled on 2026-12-10 (DEC-408): dead code and false statements
  everywhere in `src/`. S423 files the refactor's steps and widens this one by its own dated amendment; the rules
  of DEC-408 bind it from then on.
- `UCI.txt` leaves the tree (DEC-411 (1), S385's question 1): it is cited by its URL with the archive's sha256, and
  every comment, test and document that cites it by line is reworded to cite the protocol by section or by the
  command's name. The provenance script's row for it goes with it and the script exits 0.

## Amendment, 2026-12-10 (S423)

What step 3 of the refactor adds to accept (1)'s inventory, from S423's record; nothing above is changed. The rows
are `adocs/data/S423_findings.txt`'s S386 rows, located at `2f874677`: 40 rows over 206 lines, the analysis's
reading of each to be shown before it is acted on, as `adocs/data/S423_refactor_analysis.md` says. By file, rows
(lines):

- dead: `src/bitboard.cpp` 7 (31), `src/utils.cpp` 3 (33), `src/bb_tables.hpp` 2 (48), `src/data_structures.hpp` 3
  (13), `src/openings.cpp` 4 (20), `src/log.hpp` 2 (8), `src/utils.hpp` 1 (5), `src/evaluation.cpp` 1 (4),
  `src/chesso.cpp` 3 (5), `src/uci.hpp` 1 (3);
- redundant: `src/chesso.cpp` 1 (4);
- false statements: `src/evaluation.cpp` 5 (16), `src/data_structures.hpp` 2 (6), `src/chesso.cpp` 2 (3),
  `src/evaluation.hpp` 1 (5), `src/eval_tables.hpp` 1 (1), `src/search_params.hpp` 1 (1).

Ten names occur in code of `src/`, `tests/` and `tools/` only at their definition, `print_bboard` at its definition
and declaration, and `is_debug` is written and never read (the record's name check). The owner's dead debug helpers
go and `print_nice_board` and `print_move` stay (DEC-408 (5)); `passed_w_pawns_masks` and `passed_b_pawns_masks`
are S411's first (its goal derives them), and this step removes them if they are still read by nothing. The search's and the
transposition table's dead code is S454's and is not repeated here.

Proof as above: INV-6 at every commit; a comment-only commit by `tools/object_identity.py` instead, and a mutant
whose anchor a removal moves is re-anchored and shown killed. The rules of `DEV_MANUAL.md`'s "Code style of the
engine (`src/`)" bind it.

Amendment, 2026-12-11 (the coordinator's ruling at S126's close): S423's row E10 in `src/eval_tables.hpp`, "A pawn
priced at 78", is closed by S126's comment commit, "Correct the fit comment above the piece-square tables", which
rewrote the sentence; the false statements in `src/eval_tables.hpp` are 0 (0), one row fewer than the count above.

Amendment, 2026-12-12 (the coordinator's ruling at S126's close, on its fast check's fifth round): the comment above
`src/evaluation.cpp` `expensive_score` reads "It costs nothing in real play. Over 149084 positions of S028 self-play
mobility ran p99 81 and a maximum of 143, so the clamp does not bind there at all; it binds only in the promotion
pile-ups where the number was never meaningful anyway". The clause after the semicolon (`src/evaluation.cpp` "it
binds only in the promotion pile-ups") is false: `expensive_score` clamps mobility, threats and king safety together
to `src/search_params.hpp` `LAZY_EVAL_MARGIN`, 300 since S126, and at 300 the clamp binds on 8620 of the 6064697 rows
of S126's corpus (`adocs/data/S126_close_short.log` "the clamp binds on 8620"), 3412 of them in the census's graded
set (`adocs/data/S126_goldens.txt` "LazyEvalMargin 300: the fit's own fixed point", its section 3), where the set is
`tools/margin_census.cpp` "either king with three or more attackers, a queen among them", with a safe check. S423's
rows do not hold it, and `adocs/data/S423_findings.py` is not changed, since it records S423's pass at `2f874677`.
With it the false statements in `src/evaluation.cpp` are 6, one more than the count above. The rest of that comment,
like every comment of the file, is held to rule 10 by S444's accept (2), and the block in `src/evaluation.hpp` on the
same clamp is S444's (its amendment of the same date).

Amendment, 2026-12-17 (the coordinator's ruling on S383's fast check): `src/transposition_table.cpp`
`tt_eval_to_store`'s release clamp, `std::clamp(eval, TT_EVAL_NONE + 1, ...)`, is dead since S383. No caller can
pass a value past it: every store passes `TT_EVAL_NONE`, an int16 read back from the table, or `evaluate()`, which
`src/evaluation.cpp` `cheap_score` holds within +/-INT16_MAX, and the tests seed it in range. Rule 8 removes it; the
assert above it stays as its guard, run by the Debug binaries (DEC-141's self-play and `tools/gate_extra.sh`).

## Amendment, 2026-12-17 (S411)

S411 derives the five mask tables of `src/bb_tables.hpp` from the geometry. With the two dead tables,
`passed_w_pawns_masks` and `passed_b_pawns_masks`, go their two builders, `passed_w_pawns_mask_of` and
`passed_b_pawns_mask_of`, and the two cases of `tests/test_movegen.cpp`'s suite `movegen: square masks` that read
them; `squares_in` and `mask_table` stay for the three tables still read. `adocs/data/S423_findings.py`'s two B01 rows
anchor the typed form and read MISSING from S411 on.
