id:         S452
goal:       every golden site under `tests/` names a script that runs as written on the tree, `S192_anchors.py`'s self-check is run by the gate, and the two re-derivations S126's landing took by hand -- the forced build's cell row and the killer slots' guard side -- are scripted
accepts:    (1) `S192_anchors.py` in the gate, failure first: in a scratch clone, the landed engine with the anchors of `6f9ee521`'s `adocs/data/S192_anchors.py` prints `1 of 10 reproduced` and exits 1, seen before the entry exists; then a fast ctest entry, `python3 -I -B adocs/data/S192_anchors.py`, green on the tree, and red on a plant in a scratch copy (one anchor off by one, and separately one piece value of `src/eval_tables.hpp` moved), each observed; its cost read from ctest. (2) `adocs/data/S124_phase1_plants.sh` runs as written on the tree: its patch applies with no reject and no fuzz past what `patch` reports today for the hunks that apply, or the hand placement is replaced by a scripted one; no compiler launcher under the user's home; then `cell_truncation_positions` re-derived by it, the scan's output kept, and the golden unchanged or moved to what the scan prints. (3) the guard side of `adocs/data/S122_killer_slots.cpp` scripted (a driver that writes S149's guard into a scratch copy, builds the library and runs the program, or the guard as a run-time switch of the program), and `test_search.cpp`'s "a search fills the ordering tables" depth re-derived by it. (4) the census: every golden site under `tests/` (DEC-142's form, `GOLDEN (DEC-142)` or its site's re-derive line) listed with the script it names, the command, and that command run as written on the tree at the step's close, its output kept under `adocs/data/`; a site that names no script is listed as one, with the reason its site gives (as `test_search_params.cpp`'s `golden_defaults` gives "src/search_params.hpp is the derivation") or a script written for it. `adocs/data/S126_goldens.txt` section 15's table is the starting list. `ADAGRAD_HOLD_STEP` and `CLAMP_PUSH` are S394's and are listed by reference to it, not re-run here
touches:    tests/CMakeLists.txt (the new entry), adocs/data/S124_phase1_plants.sh and its patch (or a new script beside them), adocs/data/S122_killer_slots.cpp (or a driver beside it), adocs/data/ (the census and the scripts' outputs, append-only: a new file where an old one would be edited), tests/*.cpp comments only where a site's re-derive line names a script that changes, DEV_MANUAL.md, adocs/data/README.md
excludes:   any change to a golden's value that its script does not print; any change to `src/`; `ADAGRAD_HOLD_STEP`, `CLAMP_PUSH` and `tests/test_tuner_box.sh` (S394); any tolerance, bound or assertion's strength; any fit, match or SPRT
decisions:  DEC-142, DEC-171, DEC-394
closes:
paused_by:
author:
done:

## Why

Found at S126's landing by route 4, 2026-12-11, when the review of round one asked for every golden the landing moves
to be re-derived by the script its site names (`adocs/data/S126_goldens.txt` section 15 has the table and every run).

**`S192_anchors.py` is run by no gate.** It models the evaluation from `src/eval_tables.hpp` and `src/evaluation.cpp`
in Python (stdlib only, `import os, re, sys`; nothing built) and exits 0 only if all ten anchors reproduce. Its anchors
are goldens whose sites name it as their re-derivation: `tests/test_evaluation.cpp` "each piece is worth what the
tables say"; `tests/test_search.cpp` `QUIET_ROOK_EVAL` and `QUIET_ROOK_EVAL_CHEAP`, "a side in check may not stand
pat", "quiescence stands pat on the stored score where the bound allows it", "a stand pat that is itself a bound is
still capped" and "the losing side takes an available repetition". The script holds them in each case's `anchors`
dict and in `QUIESCE_IN_CHECK` (`adocs/data/S192_anchors.py`). No ctest entry names it (`tests/CMakeLists.txt`),
`tools/gate.sh` does not, and the seven stages of `tools/gate_extra.sh` `all_stages` (`prose citations debug sanitize
perft clang portable`) do not; the two test files cite it in comments only. S126's paste moved nine of those goldens and not
the anchors, so on round one's staged tree it printed `1 of 10 reproduced` and exited 1 while the TESTS command read
103 of 103 in both builds and gate_extra all six stages ok. Round two moved the anchors; it now prints `10 of 10
reproduced`. It ran in well under a second there. A fast ctest entry is proposed over a gate_extra stage because the
fast label runs at every commit through `tools/gate.sh` and gate_extra runs weekly, and the defect is a paste
committed without its anchors.

**`S124_phase1_plants.sh` does not run as written.** On the landed tree its `patch -p1 < "$patch"` rejects two hunks,
read in a scratch archive of the tree: `src/evaluation.cpp` hunk 2 (the `S124_FORCED` cells around `endgame_scale`),
whose context holds `mopup_mg = {0, 0, 0}`, which S369 set to `{96, 149, 0}` (`b5948dd7`, 2026-12-02;
`src/evaluation.cpp` `mopup_mg`); and `tools/tuner.cpp` hunk 1 (plants 13 and 14 around the in-loop `box_scales`),
whose loop body moved into `tools/tuner_optimiser.hpp` `fit_step` (`f7c703f6`, S126 phase 1, 2026-12-01). The script
stops at `fail "patch"`. Its `build()` also passes `-DCMAKE_CXX_COMPILER_LAUNCHER=ccache`, which writes under the
user's home. `tests/test_eval_trace.cpp` `cell_truncation_positions` is re-derived on this build (the comment over
"the curve's integer arithmetic is reconstructed at weights that move it" names the script); S126 read it by hand at
its preparation and at its landing (`adocs/data/S126_goldens.txt` sections 12 and 15: hunk 2 placed by context, the
tuner hunk left out, the forced build without ccache, the scan at plants 0 and 9), and DEC-142 says a golden that
cannot be scripted is a finding.

**`S122_killer_slots.cpp`'s guard side is a hand edit.** Its header says, for the guard, to "apply it to
src/search.cpp's shift in a throwaway tree" and relink; the shift is the one assignment to `killer_moves[1][ply]`, in
`src/search.cpp` `negamax_at`. The depth of `tests/test_search.cpp` "a search fills the ordering tables" is by its
rule "the lowest depth from 8 at which the shipped library duplicates a second slot and the guard none", so half of
that rule has no script. S126 wrote the guard into a scratch clone by hand on 2026-12-11 (section 15).

**S394** holds `ADAGRAD_HOLD_STEP`, `CLAMP_PUSH` and `tests/test_tuner_box.sh`; this step does not duplicate them.

**BUGS, DEC-171.** A filler: none of the three reaches ordinary play, the UCI surface, or a reported score, move or
line. They are defects of the golden machinery: a golden can go stale with every gate green (the first), and two
goldens cannot be re-derived by their scripts as written (the second and third).

## Order and price

Beside S394, after S126 closes: S126's close moves no golden, and its drift points need the machine alone.
Machine: the census runs every golden script once on the tree. S126's round two ran 20 sites in about ten minutes
(mutant libraries built in scratch clones), plus one forced build; minutes, in a compile window.
