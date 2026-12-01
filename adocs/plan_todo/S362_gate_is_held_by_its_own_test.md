id:         S362
goal:       `tools/gate.sh`'s own test fails when the gate stops doing its job, and the gate asks what it is building and what its result block says
accepts:    (1) `tests/test_audit_gate_script.sh` is registered and green, each case seen red at `e6037c2` first; `tests/test_gate_script.sh` gains cases that fail on a gate whose suite is removed: `ctest` red in each build directory in turn, `cmake --build` red, `clang-format.sh` red, each ending `GATE-FAILED` before a signature is read, and a recording stub that proves both directories were built and tested (F03: today the test prints `ok` on a gate with the TESTS rule's whole command deleted); the mutant "lines 158 to 163 removed" is killed and recorded; (2) the 20 MB rule reads `git diff --cached --no-renames`, so a file that enters by rename and grows is refused in `--message` mode as it is by ref (F07); (3) DEC-220's block is compared field by field with the named log's last `Results of` block and its `completed -` line: Elo and nElo with their intervals, LLR and its bounds, the verdict, N, W, L, D and the pentanomial; a flipped sign or verdict is refused; the 47 blocks already in `git log` still pass, shown by a script (F08); (4) before the suite the gate reads both caches and refuses unless `build` is Release with `CHESSO_TUNE` off and `build-tune` Release with it on, and its `ctest` calls carry `--no-tests=error`; the TESTS rule's command in `AGENTS.md` is quoted verbatim there, so that wording change is handed to the coordinator, not made (F10); (5) `tools/gate_extra.sh`'s comment on its six Debug binaries says what is true at this tree, and the Debug wall time of each of the six other registered binaries that drive `make_move` is measured and recorded, so the owner can be asked in DEC-265's form whether DEC-167 (2)'s list widens; the list itself is not changed (F11); (6) `DEV_MANUAL.md`'s gate section follows; both gated builds green
touches:    tools/gate.sh, tools/gate_extra.sh, tests/test_gate_script.sh, tests/test_audit_gate_script.sh, tests/CMakeLists.txt, DEV_MANUAL.md
excludes:   `tools/gate.sh <ref>`'s bench, which is S350's and lands after this step; the stamp rule, which is S359's and lands after S350; widening DEC-167 (2)'s list; any change to what DEC-140 or DEC-220 ask of a commit message
decisions:  DEC-140, DEC-220, DEC-235, DEC-167, DEC-118, DEC-171, DEC-265
closes:     2026-12-01_tools_methods-F03, 2026-12-01_tools_methods-F07, 2026-12-01_tools_methods-F08, 2026-12-01_tools_methods-F10, 2026-12-01_tools_methods-F11
blocks:
paused_by:
author:
done:

## Why

`2026-12-01_tools_methods-F03` (medium), `-F07`, `-F08`, `-F10`, `-F11` (low). Every commit is called green on
this script's word, and its test does not notice the suite being deleted from it. S350 and S359 both edit the
script next, so this step goes first: a change to a guard is only as safe as the test that would catch its
breaking.
