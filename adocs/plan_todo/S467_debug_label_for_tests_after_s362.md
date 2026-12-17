id:         S467
goal:       the tests registered since S362 that make moves or search have their Debug time measured, and the owner is asked in DEC-265's form whether each takes the `debug` label
accepts:    (1) the seven -- `test_audit_position_unknown_base`, `test_audit_tab_separator`, `test_audit_fen_numeric_fields`, `test_hash_allocation`, `test_conversion`, `test_uci_line_ends`, `test_bare_fen_relay` -- each one's source read and the claim that it makes moves or searches shown by quoted call; (2) each one's Debug time read once in `build-debug`, serially, the load stated beside it, every test under nine tenths of its limit or reported; (3) the owner's question with the options and their weekly cost; the owner decides whether the label widens, as DEC-167 (2) was his list and DEC-416 (c) his answer, and the label is unchanged until he rules
touches:    a data file under `adocs/data/` with its README row; the step file
excludes:   the label itself, which moves only on the owner's ruling; `test_leaf_walk` and the mate binaries, out on cost (DEC-416 (c), DEC-167)
decisions:  DEC-416, DEC-167, DEC-171, DEC-265
closes:
paused_by:
author:
done:

## Why

Found while doing S430, 2026-12-17, by grep of the registered tests. S362 listed the tests that make moves at its
own tree, and DEC-416 (c) chose from that list. Registered since, and not in the `debug` label:
`test_audit_position_unknown_base`, `test_audit_tab_separator`, `test_audit_fen_numeric_fields`,
`test_hash_allocation` and `test_conversion` (C++; by grep for `make_move`, `go` and `bench`), and `test_uci_line_ends`
and `test_bare_fen_relay`, Python tests that drive the engine binary over UCI. Each runs only in Release, where the
asserts in `src/` are dead. `test_conversion` plays whole games at 100000 nodes a move, so its Debug cost may be
large; the others' are not known either.

## Order and price

Filler (DEC-171), after S430. One Debug build, which S430's stage already makes, and about seven ctest runs.
