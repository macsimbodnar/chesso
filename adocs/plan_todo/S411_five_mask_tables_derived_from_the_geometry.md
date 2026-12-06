id:         S411
goal:       the five mask tables typed into `src/bb_tables.hpp` -- `file_masks`, `rank_masks`, `isolated_file_masks`, `passed_w_pawns_masks` and `passed_b_pawns_masks` -- are derived at compile time from the geometry, as S211 derived the others, so `src/` holds no typed table whose origin nobody examined (S385's F16)
accepts:    (1) the five are built at compile time from the geometry and their 320 typed values are gone from `src/bb_tables.hpp`; (2) before they go, a throwaway program compares the derived tables value for value against the 320 literals of the tree the step starts on, all 320 equal, its output recorded under `adocs/data/` and the program kept out of the tree; (3) neutrality the project's way: INV-6 by `tools/search_bench.py`, identical node counts and best moves against the parent at depths 9 and 12, the depths S211 used; `test_perft` green over all its columns; `chesso bench` prints the parent's total and the commit ends `No functional change`; (4) the new tests are predicates over the geometry, as S211's are (a file mask is its file's eight squares, a passed-pawn mask the squares ahead of the pawn on its file and the neighbouring files, and so on), not a golden copy of the literals, each observed red first, and a mutant of each of the five builders is killed; (5) the file's header sentence that every table which is not a magic is derived is true of the file (S385's F17), the note of `src/bb_tables.hpp`'s row in `adocs/data/S385_provenance.py` is re-written to what the file then holds, and the script exits 0 on the step's own commit, its table re-written; (6) the stamp says which of the five the generator or the search reads and, if any, that the Debug self-play of DEC-141 ran with no `Assertion` in its log; (7) the TESTS gate in both builds and the format check green; `DEV_MANUAL.md` and `MANUAL.md` checked
touches:    src/bb_tables.hpp, tests/ (the predicates), adocs/data/ (the comparison's record), adocs/data/S385_provenance.py, adocs/data/S385_provenance.tsv
excludes:   reading another engine's source, to compare or for any other reason (DEC-104); the magic tables and every table S211 derived; any change in what the engine computes or plays
decisions:  DEC-016, DEC-104, DEC-141
closes:
paused_by:
author:
done:

## Why

S385's F16: five tables in `src/bb_tables.hpp`, 320 values on 125 lines, were typed on the `bitboard` branch in
`b5ebd83` and `839eae9`, both of 2025-05-20, where S211 derived every other table that is not a magic. Audits and
steps name the five as uses; none examines where they came from, and S385 may not make the comparison that would
(DEC-104). Their values are fixed by the geometry, so deriving them needs no comparison and leaves no text of
unsettled origin in `src/`. The header S211 wrote already says every such table is derived (F17); this step makes
the sentence true.

## Order and price

After S126's landing, with part II's `src/` entries, and before S386, which otherwise rewords the header as a
false statement. One compile window: the comparison, `search_bench` at two depths, perft and the TESTS gate. No
match: identical node counts make an SPRT pointless (INV-6).

## Amendment, 2026-12-06 (by the coordinator's ruling)

Accept (5)'s last clause, "its table re-written", cannot hold and is dropped. `adocs/data/S385_provenance.tsv`
names in its first lines the commit it was read at, `7f54092`, and a table cannot name a commit that contains it.
The step re-writes the note of the file's row in the script and shows the script exits 0 on the tree it leaves;
the table stays the reading at `7f54092` until S385's accept (6) re-runs at the release commit. S412 and S413 were
ruled the same way before they started. Of `touches:`, the script stays and the table goes.
