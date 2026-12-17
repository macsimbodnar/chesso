id:         S411
goal:       the five mask tables typed into `src/bb_tables.hpp` -- `file_masks`, `rank_masks`, `isolated_file_masks`, `passed_w_pawns_masks` and `passed_b_pawns_masks` -- are derived at compile time from the geometry, as S211 derived the others, so `src/` holds no typed table whose origin nobody examined (S385's F16)
accepts:    (1) the five are built at compile time from the geometry and their 320 typed values are gone from `src/bb_tables.hpp`; (2) before they go, a throwaway program compares the derived tables value for value against the 320 literals of the tree the step starts on, all 320 equal, its output recorded under `adocs/data/` and the program kept out of the tree; (3) neutrality the project's way: INV-6 by `tools/search_bench.py`, identical node counts and best moves against the parent at depths 9 and 12, the depths S211 used; `test_perft` green over all its columns; `chesso bench` prints the parent's total and the commit ends `No functional change`; (4) the new tests are predicates over the geometry, as S211's are (a file mask is its file's eight squares, a passed-pawn mask the squares ahead of the pawn on its file and the neighbouring files, and so on), not a golden copy of the literals, each observed red first, and a mutant of each of the five builders is killed; (5) the file's header sentence that every table which is not a magic is derived is true of the file (S385's F17), the note of `src/bb_tables.hpp`'s row in `adocs/data/S385_provenance.py` is re-written to what the file then holds, and the script exits 0 on the step's own commit, its table re-written; (6) the stamp says which of the five the generator or the search reads and, if any, that the Debug self-play of DEC-141 ran with no `Assertion` in its log; (7) the TESTS gate in both builds and the format check green; `DEV_MANUAL.md` and `MANUAL.md` checked
touches:    src/bb_tables.hpp, tests/ (the predicates), adocs/data/ (the comparison's record), adocs/data/S385_provenance.py, DEV_MANUAL.md
excludes:   reading another engine's source, to compare or for any other reason (DEC-104); the magic tables and every table S211 derived; any change in what the engine computes or plays
decisions:  DEC-016, DEC-104, DEC-141
closes:
paused_by:
author:     Opus 5.5 subagent, briefed by the coordinator: written 2026-12-17 on `9983b966` in the worktree `chesso-s411`, part one (no build)
done:       2026-12-17 -- part two on `9983b966` (`p2_drive.sh` under the coordinator's lock, 06:36 to 06:42, stopped at R9; R10 by hand after it): (2) the parent's header and this one compiled in two units, 320 of 320 values equal, 512 bytes and `alignof` 8 on both sides (`adocs/data/S411_table_comparison.txt`); (4) the parent's literals green under the new suite, 5 of 5 cases and 20480 assertions, the five planted literals red in one build, each case at its own pair, 10487 assertions with 5 failed, the five builder mutants killed in one build, 20 with 5 failed, and green after; (3) `test_movegen`, `test_chesso`, `test_evaluation` and `test_perft` over all its columns 4 of 4 in `build` and in `build-tune`; `chesso bench` 4299093, the parent's; `tools/search_bench.py` identical nodes and best moves against the parent at depths 9 and 12 (INV-6); (7) format clean; (5) `adocs/data/S385_provenance.py` exit 0 and `S414_index_check.py` OK on a scratch commit with the record staged, the table the reading at `7f54092` by the amendment; (6) the evaluation reads three of the five, the generator and the search none, so the Debug self-play of DEC-141 is not owed; **R9 failed**: the prediction that every object would be the parent's was wrong, `evaluation.cpp.o` differs in `.text` in both builds (block layout in `cheap_score`, register allocation in `evaluate_mobility_and_king_safety<false>`, cause not established), and the coordinator counted +0.044 % instructions over `bench` with `tools/perf_counters`, cycles inside their spread; `std::array` kept by the coordinator's ruling; the TESTS suites left to the landing: the landing commit is made only on a green `tools/gate.sh`, which runs TESTS in both builds and the format check on the tree it holds; `DEV_MANUAL.md` changed, `MANUAL.md` checked, no change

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

## Work, part one (2026-12-17, written on `9983b966`, nothing built)

**The builders.** At the end of `src/bb_tables.hpp`, where the 125 lines of literals stood, 71 lines with their
comments, under a banner of their own so they do not read as part of the magics' block: `squares_in`, every square on
a range of rows and a range of columns, a range past the edge adding nothing; five per-square masks in its terms;
`mask_table`, which walks the 64 squares through one of them; and the five tables, `mask_table(file_mask_of)` and so
on. The masks, from the geometry the file already holds (row 0 is the eighth rank, so White advances toward lower
rows):

| table | the mask of a square on row `r`, column `c` |
|---|---|
| `file_masks` | rows 0 to 7, column `c` |
| `rank_masks` | row `r`, columns 0 to 7 |
| `isolated_file_masks` | rows 0 to 7 on column `c - 1`, and on column `c + 1` |
| `passed_w_pawns_masks` | rows 0 to `r - 1`, columns `c - 1` to `c + 1` |
| `passed_b_pawns_masks` | rows `r + 1` to 7, columns `c - 1` to `c + 1` |

The tables keep their order and their place after the magics. A function pointer and not a lambda (rule 6) and not
five copies of the loop: one loop, five one-line rules. `squares_in` is a name no file of `src/`, `tests/` or
`tools/` uses, and neither is any of the five `*_mask_of`.

**The type changes; nothing a reader sees does.** Each table was `static inline constexpr bb_t name[64]` and is
`static inline constexpr std::array<bb_t, 64>`: a C array cannot be initialised from a function's result, and S211's
three tables made the same move from `uint8_t[64]`. Kept: the element type, 64 entries, 512 bytes, the storage
(constant-initialised at compile time, no code runs at start-up), the linkage (`static`, one copy per unit that reads
it) and the alignment (GCC's rule for large aggregates covers an array and a struct holding one alike; part two's
object comparison is the check). Every reader indexes with `[]`, among them the `constexpr bb_t not_a =
~file_masks[0]` lines of `knight_moves` in `src/evaluation.cpp`, which `std::array`'s `constexpr operator[]` serves.
No reader in `src/` or `tests/` takes a table's address, size or type. So a lookup compiles to the same code: part two
checks it with `tools/object_identity.py`, every Release and tune object byte-identical to the parent's and
`src/bb_tables.hpp`'s tokens the one difference named. Not compared: the Debug build, where `std::array`'s
`operator[]` is a call at `-O0`.

**Reading (part two, R9): the prediction above was wrong.** 19 of 21 objects are byte-identical in each build;
`evaluation.cpp.o` differs in `.text` in both libraries of both builds. One look with `objdump -d` (the parent's
object from the driver's base build, this tree's from its restored build, both Release): the symbols are the same and
the three tables are reached through the same four relocations; `cheap_score` holds the same instructions in another
order with other padding, and `evaluate_mobility_and_king_safety<false>` differs in register allocation, about 130 of
its 1495 instructions after sorting. Why GCC chose differently for a `std::array` is not established. The
coordinator's count with `tools/perf_counters` over `chesso bench`, three interleaved pairs: 9934581492 to 9934581542
instructions on the parent, 9938970312 to 9938970377 on this tree, +0.044 %, cycles inside their spread. No accept
asks for identical objects and INV-6 holds; `std::array` stays (the coordinator's ruling).

**Who reads them (accept (6)).** `git grep` over `src/`, `tests/` and `tools/` at `9983b966`:

| table | `src/` | `tests/` |
|---|---|---|
| `file_masks` | `src/evaluation.cpp`: `neighbour_files`, `knight_moves`, `candidate_passers`, `king_shelter_features` | `test_chesso`, `test_evaluation` |
| `rank_masks` | `src/evaluation.cpp`: `pawn_pass` (`a7`, `a2`) and `king_shelter_features` | `test_evaluation` |
| `isolated_file_masks` | `src/evaluation.cpp`: `king_shelter_features` | -- |
| `passed_w_pawns_masks` | nothing (a comment in `src/evaluation.cpp` names it) | -- |
| `passed_b_pawns_masks` | nothing | -- |

`tools/` reads none. **The generator and the search read none of the five**: only the evaluation does. So the
Debug self-play of DEC-141 is not owed: the step touches no `make_move`, `unmake_move`, generator or search code,
and the evaluation's values are the parent's to the bit.

**Read by nothing.** `passed_w_pawns_masks` and `passed_b_pawns_masks` whole, in `src/` and `tools/`; from this step
on, the new suite's two passed-pawn cases read them. Left in place, derived like the others: the goal names all five,
and their removal is S386's, whose amendment of 2026-12-10 removes them "if they are still read by nothing" (S423's
two dead rows); its dated line of round two says the two builders and the two cases go with them. Of the three tables
that are read, every entry can be: `king_shelter_features` indexes `file_masks`, `isolated_file_masks` and
`rank_masks` by a king's square or a square one or two rows ahead of it, any square of the board.

**Tests (accept (4)).** A suite `movegen: square masks` in `tests/test_movegen.cpp`, after S211's `movegen: attack
tables`: five cases, one per table, each asking all 4096 (square, other) pairs whether `other` is in the mask. The
definition is stated in square names (`index_to_str`): a file is the name's letter and a rank its digit, so a file
mask holds the squares with the same letter, an isolated-pawn mask those whose letter is one away, a white
passed-pawn mask those at most one letter away with a higher digit, a black one with a lower. Nothing of the
builder's rows and columns is used, so an orientation error in the builder, White's way forward taken as row
`+1`, is red here rather than shared. The table is passed by its first element, so the same test compiles against
the parent's typed arrays. Nothing is stored, so no golden (DEC-142). No `tests/CMakeLists.txt` change.

**Red first.** The tests on the parent's header are green, which is itself a second check of the 320 literals against
the definition. The reds are five planted literals in that header, one per table, each red in its own case only, at a
pair and an assertion count `make_patches.py` computes from the tests' loop order before any run. Then five builder
mutants on this tree, one per builder, the same. Each case reads one table and each table comes from one builder, so
the five plants go into one build and the five mutants into another, every case red at its own pair (round two, by the
coordinator: ten library rebuilds fewer). Both lists, with the counts expected, are in the run list. Not a pruning,
reduction or extension rule, so `tools/mutation_check.py` is not owed (DEC-141 (2)).

**The comparison (accept (2)).** Two files out of the tree: one unit compiles the parent's own header (from `git show
9983b966`) and hands out its five arrays; the other compiles this tree's and compares the 320 values one by one,
printing per table and in total, with each side's size and type alignment (`alignof`); where the objects land is the
object comparison's. The record's header states the method and the sha256 of the two sources. No parsing, no
transcription: the compiler reads both. Its output goes to `adocs/data/S411_table_comparison.txt` in part two. A
Python transcription of the builders against the literals parsed from the parent's header gave 320 of 320 in part one,
and the tests' predicates green on all five literal tables.

**Provenance (accept (5) as amended).** `adocs/data/S385_provenance.py`'s row for `src/bb_tables.hpp` re-written:
origin (the five derived by S411, typed on the `bitboard` branch before), admitted-by (S411) and the note (the
header's sentence is true since S411). The table stays the reading at `7f54092`, by the amendment, and `touches:`
drops it. The header's sentence "Every table further down that is not a magic is derived here rather than typed" is
true of the file as it stands now, so the header is not edited.

**Documents.** `DEV_MANUAL.md`'s "Regenerate the magic numbers" said the magics were the only typed numbers since
S211: true only now, so it says S411 and names the masks among what is derived; `touches:` gains it. `MANUAL.md`
names none of the five and needs nothing. `adocs/specs.md` names only the magics in this file: no change.

**Part two** is one driver under the coordinator's lock, R0 to R10: the comparison, the parent's literals green under
the new tests and the five plants red, both builds with `test_movegen`, `test_chesso`, `test_evaluation` and
`test_perft`, the format check, `bench` against 4299093, `tools/search_bench.py` against the parent at depths 9 and
12, the five mutants, three interleaved `bench` pairs as information, `tools/object_identity.py` against the parent,
and accept (5)'s script and the data index on a scratch commit with the record staged. Each reading's expected value
was written before the run.

## Round two (2026-12-17 06:25, the coordinator's fast check)

`std::array` stands. Applied: the comparison exports all five tables' sizes and type alignments and its record
states the method and the two sources' sha256; the lock's wait is 12 hours; the reds and the mutants run as one
build each; the README row names `9983b966` as the commit the step was written on; `DEV_MANUAL.md` says "one or two
rectangles"; a banner above `squares_in`. S386's step file gains a dated line: with the two dead passed-pawn tables
go their two builders and the two test cases that now read them, and `adocs/data/S423_findings.py`'s two B01 rows
read MISSING on this tree (checked on a scratch commit of the index, `--rev`).

## Part two (2026-12-17, readings)

`p2_drive.sh` under the coordinator's lock, lock taken 06:36:28, stopped `RUN-FAILED at R9` at 06:42:23; R10 run by
hand after it. Logs under the coordinator's scratch directory, `p2/`.

- R1, the comparison: 320 of 320 equal, every table 512 bytes and `alignof` 8 on both sides, exit 0; the record is
  `adocs/data/S411_table_comparison.txt` with both blobs and both sources' sha256.
- R2: the parent's literals green under the new suite, 5 of 5 cases, 20480 of 20480 assertions; the five plants in
  one build, 5 of 5 cases red, each at its own logged pair, 10487 assertions with 5 failed, as computed.
- R3: `test_movegen`, `test_chesso`, `test_evaluation` and `test_perft` 4 of 4 in `build` and in `build-tune`, none
  skipped (`test_perft` 52.1 and 51.5 s); the suite 20480 of 20480 in each.
- R4: `./clang-format.sh --check` clean.
- R5: `chesso bench` 4299093 on this tree and on the parent.
- R6: `tools/search_bench.py` identical nodes and best moves against the parent at depths 9 and 12 (INV-6).
- R7: the five builder mutants in one build, 5 of 5 cases red at their own pairs, 20 assertions with 5 failed; the
  restored tree green, 20480 of 20480.
- R8, information: 3.82 to 3.84 M nps on this tree, 3.77 to 3.87 M on the parent, three interleaved pairs.
- R9: wrong, see the reading under the type paragraph above.
- R10, by hand on a scratch commit with the record staged: `S414_index_check.py` `S414-INDEX-OK`, exit 0;
  `S385_provenance.py` exit 0, every path covered, every row covering, every pin holding.
