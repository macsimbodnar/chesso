id:         S393
goal:       a `setoption name Hash` inside the advertised range that the machine cannot allocate in full is reported over UCI: the engine says what table it runs with, a halved one or none, where today only its log knows
accepts:    (1) a failing test first, the failure observed and not assumed: a test that makes the table's allocation fail -- by a seam in `src/transposition_table.cpp` `tt_allocate` that a test can set, or by an address-space limit around the binary in a script test; the step says which and why -- and reads the UCI output of `setoption name Hash value <n>` there, seen red on today's tree: no line on stdout says the table was halved or dropped; (2) what the engine does is stated and kept or changed on purpose: today `src/transposition_table.cpp` `tt_resize` halves the cluster count until an allocation succeeds and runs with no table if none does; the step keeps that behaviour or states the change and its reason, and either way the reply is one `info string` line in the form of the refusal lines `MANUAL.md` documents, naming the size asked for and the size granted, or that the engine runs without a table; (3) SURFACE: `adocs/specs.md` and `MANUAL.md` describe the new line first, then `tests/test_uci_surface.cpp` "MANUAL.md documents the refusal lines" covers it; `MANUAL.md`'s known-bugs entry on `Hash` rewritten to what the engine now does; (4) the default and every allocation that succeeds print nothing new, so a run that plays now plays the same: bench unchanged and `No functional change`; (5) the TESTS gate in both builds and the format check green; the Debug self-play of DEC-141 four rounds clean if the step touches the search's use of the table
touches:    src/transposition_table.cpp, src/transposition_table.hpp, src/chesso.cpp, tests/test_engine.cpp, tests/test_uci_surface.cpp, tests/CMakeLists.txt, adocs/specs.md, MANUAL.md, DEV_MANUAL.md
excludes:   the table's layout, its clusters and its replacement; `Hash`'s range, default and the refusals S209 added; any other option; reporting anything when an allocation succeeds
decisions:  DEC-171, DEC-141, DEC-394
closes:
paused_by:
author:
done:

## Why

`MANUAL.md`, "Known bugs and limitations": "`Hash` is not honoured when memory is refused ... If the allocation fails
the engine halves the cluster count and retries, and if every size fails it runs **without a transposition table**
rather than refusing to play. Nothing is reported back over UCI in any of these cases; the log records them." A GUI
sends `setoption name Hash` with a value inside the advertised range, and the engine may then play with a smaller
table or none and say nothing to it: a defect on the UCI surface as GUIs drive it (DEC-171 (b)), not an interface
item DEC-138 defers (DEC-138 names MultiPV, pondering, Chess960 and contempt). The coordinator's ruling of 2026-12-04
on the restructure's fast check, recorded in DEC-394.

## Order and price

Part II's first group, beside S351 and S354, written in a worktree while S126's SPRT plays and landed after S126
closes (no `src/` change between S126's REF commit and its close). Machine: the gate in a compile window.
