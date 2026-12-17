id:         S393
goal:       a `setoption name Hash` inside the advertised range that the machine cannot allocate in full is reported over UCI: the engine says what table it runs with, a halved one or none, where today only its log knows
accepts:    (1) a failing test first, the failure observed and not assumed: a test that makes the table's allocation fail -- by a seam in `src/transposition_table.cpp` `tt_allocate` that a test can set, or by an address-space limit around the binary in a script test; the step says which and why -- and reads the UCI output of `setoption name Hash value <n>` there, seen red on today's tree: no line on stdout says the table was halved or dropped; (2) what the engine does is stated and kept or changed on purpose: today `src/transposition_table.cpp` `tt_resize` halves the cluster count until an allocation succeeds and runs with no table if none does; the step keeps that behaviour or states the change and its reason, and either way the reply is one `info string` line in the form of the refusal lines `MANUAL.md` documents, naming the size asked for and the size granted, or that the engine runs without a table; (3) SURFACE: `adocs/specs.md` and `MANUAL.md` describe the new line first, then `tests/test_uci_surface.cpp` "MANUAL.md documents the refusal lines" covers it; `MANUAL.md`'s known-bugs entry on `Hash` rewritten to what the engine now does; (4) the default and every allocation that succeeds print nothing new, so a run that plays now plays the same: bench unchanged and `No functional change`; (5) the TESTS gate in both builds and the format check green; the Debug self-play of DEC-141 four rounds clean if the step touches the search's use of the table
touches:    src/transposition_table.cpp, src/transposition_table.hpp, src/chesso.cpp, tests/test_hash_allocation.cpp, tests/test_uci_surface.cpp, tests/CMakeLists.txt, adocs/specs.md, MANUAL.md, DEV_MANUAL.md
excludes:   the table's layout, its clusters and its replacement; `Hash`'s range, default and the refusals S209 added; any other option; reporting anything when an allocation succeeds
decisions:  DEC-171, DEC-141, DEC-394
closes:
paused_by:
author:     Opus 5.5 subagent, briefed by the coordinator: written 2026-12-17 on `c8b17360` in the worktree `chesso-s393`, part one (no build); round two the same day on `b023b76c`
done:       2026-12-17 -- part two on `b023b76c` (`p2_drive.sh` under the coordinator's lock, 04:47 to 04:50; the tree then moved to `e6038d4a`, S438, which touches no `src/` or test source of this step): the red first, the parent's three engine files under this tree's test, 3 of 4 cases and 7 of 48 assertions red (cases 1, 2 and 4; no line printed, and 1.5 MB granted where 1 MB is asked, `REQUIRE_EQ( 1572864, 1048576 )`), case 3 green; then green, 4 of 4 cases and 49 of 49 assertions in `build` and in `build-tune`, ctest 4 of 4 in each (`test_hash_allocation`, `test_engine`, `test_leaf_walk`, `test_uci_surface`), none skipped, so the wrap bites; format clean; `chesso bench` 4299093, the parent's (`b023b76c` built from `git archive`: 4299093); `tools/search_bench.py` identical nodes and best moves against that binary at depths 9 and 12 (INV-6); the six hand mutants each killed in exactly the cases named (M1 1 and 4, M2 2, M3 2 and 3, M4 1 and 4, M5 1 and 4, M6 1, 2 and 4), each built before it was read, and green again after them; the Debug self-play not owed, the search's use of the table untouched (DEC-141 (1)); the TESTS suites left to the landing: the landing commit is made only on a green `tools/gate.sh`, which runs TESTS in both builds and the format check on the tree it holds; first run after the landing: `tools/gate_extra.sh`'s `sanitize` stage and its clang and libc++ stage, weekly, and the off-Linux branch of `tests/CMakeLists.txt` on the MacBook; `MANUAL.md` changed before `test_uci_surface`'s golden (+2 templates), `DEV_MANUAL.md` changed (the Linux-only test), the `specs.md` paragraph with the coordinator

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

## Work, part one (2026-12-17, written on `c8b17360`, nothing built)

**How the failure is made: a link seam, not code in the engine.** The test binary `tests/test_hash_allocation.cpp`
is linked with `-Wl,--wrap=mmap -Wl,--wrap=calloc` (`tests/CMakeLists.txt`). The linker then sends every call the
engine's objects make to `mmap()` and `calloc()` -- only `tt_allocate()` makes any -- to the test's `__wrap_mmap` and
`__wrap_calloc`, which refuse a request over a size the case sets, as the real ones refuse memory (`MAP_FAILED` or
`nullptr`, `errno` `ENOMEM`), and pass every other to `__real_mmap` and `__real_calloc`. This is accept (1)'s seam in
`tt_allocate`, set by a test, placed at link time: the shipped binary carries no hook, and `tt_allocate()` and
`tt_resize()` run as shipped, both of their calls failing as the system's would. The three forms weighed:

| form | shipped code | what it proves | sanitizer build | macOS |
|---|---|---|---|---|
| a settable seam in `tt_allocate` | a test hook in the engine, which the owner dislikes | the halving and the line, all three cases exactly | works | works |
| an address-space limit (`ulimit -v`, `setrlimit`) around the real binary | none | the real path, but not every case: a request below glibc's mmap threshold is served from free heap, so "no table" cannot be reached, and the size granted moves with the process's baseline | cannot start: ASan reserves terabytes of address space for its shadow, which `RLIMIT_AS` counts | not tried; Darwin is reported not to enforce `RLIMIT_AS`, unverified here |
| `--wrap` at link time (taken) | none | the halving and the line, all three cases exactly, through the shipped `tt_allocate()` | works: `__real_*` resolves to the sanitizer's interceptors; not run in part two (below) | not available: Apple's linker has no `--wrap` |

On macOS, and anywhere `CMAKE_SYSTEM_NAME` is not `Linux`, the binary is not built: its ctest entry prints
`test_hash_allocation: not built, this linker has no --wrap (S393, Linux only)` and exits 77 under
`SKIP_RETURN_CODE 77`, so ctest lists it as skipped, never as passed. `DEV_MANUAL.md`'s "Test" says so beside the
python-chess skips. The engine on macOS takes only the `calloc()` branch of `tt_allocate()`; the reporting in
`command_setoption` and the halving in `tt_resize` are the same code on both, so the Linux run covers them.

**Every way the table ends smaller than asked, read from the code:**

- the halving in `tt_resize`, after a `setoption name Hash` -- reported (below);
- no table at all, the same path when every size fails -- reported;
- the rounding to whole clusters -- none: a megabyte is exactly 16384 clusters of 64 bytes, so a size granted in
  full is used whole (S119);
- the default 16 MB that `uci_init()` allocates before any line is read -- halved or dropped the same way, **not
  reported**: no `setoption` was sent, and the step's goal is the `setoption`. `MANUAL.md`'s known-bugs entry says so;
- `ucinewgame`, `clean-tt`, `bench` and `test` clear the table with `tt_reset()` and allocate nothing; the leaf
  walker's own `TT_MIN_MB` table (`src/leaf_walk.cpp` `leaf_walker_t`) is a tool's, not on the UCI surface;
- the clamp into 1-4096 -- not a shortfall of memory; it stays silent, as `excludes:` keeps it.

**What the engine does, kept and changed on purpose (accept (2)).** Kept: halve, retry, and play without a table
when nothing is granted, never refusing to play. Changed: `tt_resize` halves in whole megabytes, `granted /= 2`,
and stops below `TT_MIN_MB`, where it halved the cluster count down to one cluster. Why: every table the engine can
run with is then a size `Hash` itself could be set to, so the line names whole megabytes, the unit the option is
set in; until now a 3 MB request could end at 1.5 MB and the last tables were a few clusters, below the advertised
minimum. A size granted in full is the same table as before, `granted * 16384` clusters, so a run that allocates
in full plays exactly as it did (accept (4)). `tt_resize` now returns the megabytes granted, 0 for none; its
other callers ignore it: `uci_init()`, the leaf walker, `tools/datagen.cpp` (a shortfall there stays log-only, as
datagen is no UCI surface) and the tests.

**The line**, printed by `command_setoption` in `src/chesso.cpp` after `tt_resize` returns, in the form of the
refusal lines `MANUAL.md` documents (`info string refused [<what>] <value>, <why>. <what instead>`, as the
`CHESSO_BOOK_SEED` line):

- halved: `info string refused [Hash] <value>, <asked> MB could not be allocated. Using <granted> MB`
- none: `info string refused [Hash] <value>, <asked> MB could not be allocated. Playing without a transposition table`

`<value>` is the token as sent and `<asked>` that value clamped into 1-4096, so the line also shows the clamp. A size
granted in full prints nothing; `excludes:` bars any report when an allocation succeeds.

**Order.** `uci_process_line()` runs commands one after another on the reader's thread. The `Hash` branch calls
`stop_and_join_search()` before `tt_resize`, so no search runs while the table is reallocated or the line is
printed; a running search's `bestmove` is printed before its thread is joined, so it precedes the line, and the
reply to any later command, `readyok` included, follows it. The fourth case pins both.

**Linux overcommit.** `/proc/sys/vm/overcommit_memory` reads 0 here, the heuristic mode: an anonymous mapping is
refused only when it is larger than the machine could ever back, so `mmap()` of 4096 MB succeeds on a machine with
less free, and memory is committed page by page when the search first writes it. The engine touches nothing at
allocation -- the mapping is zero on first touch, which is why a large `Hash` that no search fills costs nothing --
so it cannot see the shortfall; when it comes, the out-of-memory killer ends a process. Seeing it would mean
pre-faulting the table (`MAP_POPULATE` or a write per page): time and memory at every `setoption`, a different
allocation, and still a kill rather than an error. Out of this step's reach; `MANUAL.md`'s known-bugs entry states
it. Under mode 2 (strict) the mapping fails honestly and this step's line reports it.

**The search's use of the table is not touched**: `tt_get_entry`, `tt_store_entry`, `tt_prefetch`, `tt_hashfull`,
`tt_new_search` and `tt_reset` are unchanged, and a table granted in full is the same table. So DEC-141 (1)'s Debug
self-play is not owed, and no pruning, reduction or extension rule is added (DEC-141 (2)).

**The tests.** `tests/test_hash_allocation.cpp`, four cases:

1. halved: refused above 300 MB, `value 100000` ends at 256 MB and `value 300` at 150 MB; refused above 2 MB,
   `value 3` ends at 1 MB (whole megabytes, and the 1 MB mapping, which asks for 2 MB of slack, is refused, so
   `calloc()` grants it). Each the exact line, then `readyok`. Precondition each time: requests were refused and
   the table is the size granted.
2. none: everything refused, `value 64`, the exact line, then `readyok`, the table null; then the engine plays a
   `go depth 3` without one, and `value 16` recovers in silence.
3. in full: the default at `uci_init()` and `value` 64, 16, 1, -5 and 256 print nothing but `readyok`. Precondition
   each time: nothing refused, a request of at least the size passed to the real call, the table that size. Then
   `value 299` refused above 300 MB: the mapping, 2 MB larger than the table, is refused and `calloc()` grants
   299 MB in full, the second path to a full table, and nothing prints.
4. order: a `go infinite` running when `value 100000` arrives -- its one `bestmove`, then the line, then `readyok`,
   which ends the output.

**The red, stated before it is run** (part two, the test file and its registration on `c8b17360`, nothing else):
3 of 4 cases red, 7 of 48 assertions. Case 1: its first two line checks fail, no line printed, the first two
preconditions green (256 MB and 150 MB, which the cluster halving reaches too); the third precondition fails, the
table 1.5 MB where 1 MB is asked -- the old halving -- and ends the case, so 3 failed of 8 run. Case 2: the line
check fails, 1 of 9; the table is null and the `go` plays, as today. Case 3 green, 25 of 25 (no line from
`uci_init()` unless `CHESSO_BOOK_SEED` is set; the `value 299` row too, the cluster halving's first step being the
same `calloc()` of 299 MB). Case 4: the count and both order checks fail, 3 of 6. Green after the
change: 4 of 4 cases, 49 of 49 assertions.

**Mutants** (hand patches on this tree, each to be shown killed in part two): M1 drops the halved line (cases 1 and
4 red), M2 drops the none line (case 2), M3 prints on a size granted in full, `granted <= asked` (cases 2 and 3),
M4 stops the halving after one failure (cases 1 and 4, at the table precondition), M5 returns the size asked
instead of the size granted (cases 1 and 4), M6 holds the line and prints it after the next `readyok` (cases 1, 2
and 4). A mutant that does not build is no reading: the driver stops there.

**SURFACE.** `MANUAL.md` first: the `Hash` row, a paragraph with the two shapes under "Options", before "The book it ships with", and
the known-bugs entry rewritten to what the engine now does and what is still log-only. The `specs.md` paragraph is
in the hand-back, for the coordinator. Then `tests/test_uci_surface.cpp`'s `expected_refusal_templates` gains the two
templates, which "MANUAL.md documents the refusal lines" finds.

**Documents.** `MANUAL.md` changed (above); `DEV_MANUAL.md` gains the Linux-only test beside the python-chess skips.
`src/transposition_table.hpp`'s comment on `tt_resize` and the halving comment in `tt_resize` are rewritten to
`DEV_MANUAL.md`'s rule 10 (no step id, no history), as rule 15 asks of comments on changed code.

**Not run in part two, and why.** Three things first run after the landing, and the stamp names them:
`tools/gate_extra.sh`'s `sanitize` stage (ASan and UBSan, where `__real_mmap` and `__real_calloc` bind to the
interceptors) and its clang and libc++ stage, both weekly, neither owed by DEC-141 for a step that touches no
search, generator or make/unmake; and the off-Linux branch of `tests/CMakeLists.txt`, first configured on the
MacBook, where the entry is skipped by construction.

**The coordinator's reading, 2026-12-17, round two (reversible):** the link-time wrap is accept (1)'s seam in
`tt_allocate` that a test can set, and the 1 MB floor stands. Round two moved this tree onto `b023b76c` (S353
landed) and took the fast check's five fixes and its nits.

## Proofs, part two (2026-12-17, on `b023b76c`)

`/home/max/ws/chesso/.tuning/coord/S393/p2_drive.sh` ran R0 to R6 of the run list under the coordinator's lock,
04:47:05 to 04:50:18, load 4.83 at the start, and ended `S393-P2 RUN-DONE`. Every reading was the one the list
states:

| stage | reading |
|---|---|
| R1 red | exit 1; `test cases: 4 \| 1 passed \| 3 failed`, `assertions: 48 \| 41 passed \| 7 failed`; red cases 1, 2, 4; `REQUIRE_EQ( 1572864, 1048576 )` |
| R2 green | `build` and `build-tune`: ctest 4 of 4, none skipped; `test cases: 4 \| 4 passed`, `assertions: 49 \| 49 passed` |
| R3 format | clean |
| R4 bench | 4299093 on this tree and on `b023b76c` |
| R5 search_bench | depth 9: 28235, 79575, 27382 nodes, best c3d5, e2a6, d7c8q; depth 12: 138177, 262322, 114926, the same moves; identical on both binaries |
| R6 mutants | M1 red 1 4, M2 2, M3 2 3, M4 1 4, M5 1 4, M6 1 2 4, each as expected; restored: 49 of 49 |

The red was read as stated before it ran: the count, the cases, and the old halving's 1.5 MB.
