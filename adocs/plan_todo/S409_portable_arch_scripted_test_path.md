id:         S409
goal:       the portable arch, which `build_release.sh portable` ships, has a scripted test path: a weekly stage of `tools/gate_extra.sh` configures a Release build with `CHESSO_ARCH=portable` and runs the fast label, so a red that only that arch reads is found by a script and not by chance
accepts:    (1) `tools/gate_extra.sh` gains a stage that configures Release with `CHESSO_ARCH=portable` in its own build directory under `OUT`, builds it and runs `ctest -L fast`, red when a test fails, is skipped or does not run, in the form the other stages take (`STAGES` selects it, its log is named, the terminal marker counts it); (2) the stage is green on the tree the step lands on, every entry of the fast label run; a red it finds there is a finding fixed first, never an entry excluded to get green; (3) `tests/test_gate_extra_script.sh` holds the stage as it holds the others: listed, selected by `STAGES`, and a planted failing test seen red through it, observed red first; (4) the stage's time on this machine is stated in `DEV_MANUAL.md` beside the other stages', with the load it was read at, and the weekly line counts the stage; (5) the TESTS gate in both builds and the format check green; `MANUAL.md` checked; no `src/` change
touches:    tools/gate_extra.sh, tests/test_gate_extra_script.sh, DEV_MANUAL.md
excludes:   the portable build in the TESTS gate of every commit; the Debug stage's list (S407's option E, the owner's, DEC-167 (2)); any change to `tests/test_tuner_gradient.cpp` or its bound; `src/`; the Mac
decisions:  DEC-141, DEC-171
closes:
paused_by:
author:
done:

## Why

S407 read `test_tuner_gradient`'s endgame factor case red under `CHESSO_ARCH=portable` Release on `49af12c`,
6.53854e-6 at parameter 484 against the bound 1e-6, and nothing the test reads changed up to `86098fd`. No script
found it: the TESTS gate builds native Release, the tune build and nothing else, and `gate_extra.sh`'s six stages
build Debug, the sanitizers and clang, all native. Portable is not a scratch configuration: `build_release.sh
portable` builds a binary the release ships (S366 proves which commit it is). A shipped arch whose tests no script
runs is a class, and 484 is its first instance. Filler under DEC-171: a tool's reach, not play.

## Order and price

After S126's landing: S407 read S126's refit green at 484 in every configuration under every route the owner's
question lists, so on that tree the one red S407 found is gone and the stage names no known red. What else the fast
label reads under portable nobody has run, which is what accept (2) is for. Before S388, which runs `gate_extra.sh`
on the frozen tree. One more Release build and one fast label a week, minutes; agent work, with one
compile window for the TESTS gate and the stage's own run.
