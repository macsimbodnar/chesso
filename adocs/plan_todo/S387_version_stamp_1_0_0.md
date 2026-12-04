id:         S387
goal:       the engine names its version from one source: CMake's project version is 1.0.0 and `id name` reads `Chesso 1.0.0 <sha>[-dirty] <arch>[ tune]`, and every identity check in the harness reads that form and the one before it (DEC-392 (4))
accepts:    (1) SURFACE first: `adocs/specs.md` and `MANUAL.md` describe the new `id name` form, and only then `tests/test_uci_surface.cpp` "the uci reply carries the identification a GUI needs" and "the id name form check refuses a malformed identification" take it, with a case that the version printed is the one `CMakeLists.txt`'s `project` call declares; (2) one source: the version reaches `id name` from `project(... VERSION 1.0.0 ...)` through `cmake/build_info.cmake`'s generated header, beside the sha and the architecture, with no second literal anywhere in `src/`; `tests/test_build_info_freshness.sh` holds that a rebuild after a version change moves `id name` with no reconfigure, as it holds the sha; (3) every reader of `id name` the release's runs use reads both forms, the stamped one and `Chesso <sha> <arch>`, so a reference built before the stamp (`1680439` and `81db9a3`, the drift pins; `0178dd8`, the claim's engine) still identifies: `fastchess.sh` `check_identity` and `rating.sh` `identify` with its candidate check at least, each by a case in its existing test seen red against a stamped binary before the change; the full list re-derived by `git grep -l 'id name'` over the scripts and tools at this step's commit and written here, a script under `adocs/data/` that a finished run used listed as evidence and not edited; (4) bench unchanged and `tools/search_bench.py` identical, the message `No functional change`; (5) the TESTS gate in both builds and the format check green; `DEV_MANUAL.md` checked
touches:    CMakeLists.txt, cmake/build_info.cmake, src/chesso.cpp, tests/test_uci_surface.cpp, tests/test_build_info_freshness.sh, fastchess.sh, rating.sh, tests/test_fastchess_script.sh, tests/test_rating_script.sh, tests/test_audit_fastchess_candidate.sh, adocs/specs.md, MANUAL.md, DEV_MANUAL.md
excludes:   the tag, which is S392's; any other change to the UCI surface, the `id author` line or the binary's name; a version number continuing the 2025 tags (DEC-392 (4)); editing a script under `adocs/data/` that a finished run used
decisions:  DEC-020, DEC-068, DEC-143, DEC-392, DEC-394
closes:
paused_by:
author:
done:

## Why

The owner ruled the version 1.0.0, stamped as CMake's project version in `id name` (DEC-392 (4)). `id name` is not
decoration here: `fastchess.sh` refuses a side whose `id name` disagrees with the sha it labelled it with, and
`rating.sh` refuses a candidate that is not HEAD (S212, DEC-068's class), so a stamp that only one of them reads
would stop the next match or the release's own reading. The pins and the claim's engine were built before the stamp
and keep answering the old form, so both forms stay readable.

## Order and price

The last change to `src/` before the release tree is frozen (S388), after S386's clean-up. If the harness batch of
part II (S371 and the scripts beside it) has not landed, this step lands after it, so that `fastchess.sh` and
`rating.sh` are edited once more and not twice in flight. Machine: the gate, in a compile window; no match. A
harness change to `fastchess.sh`'s identity check alone moves no argument of the `fastchess` call; the step shows the
call's argument list byte-identical before and after, S370's form, and DEC-143 then owes no A/A.
