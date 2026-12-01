id:         S361
goal:       `fastchess.sh` decides "this is an A/A" from what reaches the binary and refuses a candidate whose build is not the one a verdict is taken on; `rating.sh` reads the same
accepts:    (1) `tests/test_audit_fastchess_candidate.sh` is registered under the fast label and green, its cases 1, 2 and 4 seen red at `e6037c2` first: with REF unset, an untracked note or an edited tracked document does not turn HEAD against HEAD into an SPRT named `cand-<HEAD>+<hex>`; the script decides `same_build` from the saved `candidate.diff` (no path that reaches the binary: `src/`, `cmake/`, `CMakeLists.txt`, the embedded book) or builds `chesso` before the snapshot as `tools/gate.sh` does, the choice argued in the step file, and an A/A still needs `AA=1`; (2) the candidate's `CMAKE_BUILD_TYPE`, `CMAKE_CXX_COMPILER`, `CMAKE_CXX_FLAGS`, `SANITIZER` and `CHESSO_PGO` are read from its cache: a candidate that is not Release with no extra flags is refused by name, compiler and build type are printed on the `config` line, and `ref_cache_ok` asks the same of the reference; `rating.sh` carries the same lines; (3) the `fastchess` command line is unchanged, shown by a diff of the command the two versions print for one fixed input, so DEC-143 owes no A/A; (4) `tests/test_fastchess_script.sh` and `tests/test_rating_script.sh` hold every earlier property and gain a case for each refusal, red first; `DEV_MANUAL.md` follows; both gated builds green
touches:    fastchess.sh, rating.sh, tests/test_audit_fastchess_candidate.sh, tests/test_fastchess_script.sh, tests/test_rating_script.sh, tests/CMakeLists.txt, DEV_MANUAL.md
excludes:   the match's regime, bounds, book, adjudication and concurrency; S356's stamp test, which lands first or with this step by the same agent; the resume, which is S363's
decisions:  DEC-143, DEC-020, DEC-254, DEC-171
closes:     2026-12-01_tools_methods-F01, 2026-12-01_tools_methods-F02
blocks:
paused_by:
author:
done:

## Why

`2026-12-01_tools_methods-F01` and `-F02`, both medium. The guard that stops HEAD playing HEAD as a verdict asks
whether the tree equals HEAD, and a document edit or an untracked file answers no; and the script matches two of
the candidate's build settings and reads no other, so a `build/` that is not Release plays a Release reference with
nothing on the banner. No recorded verdict is affected (the audit read all eight working-tree verdicts). DEC-020 is
why attribution matters here: one run reported +301 Elo and meant nothing. Scheduled ahead of the other fillers
because every SPRT passes through this script.
