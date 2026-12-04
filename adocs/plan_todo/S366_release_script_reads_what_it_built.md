id:         S366
goal:       `build_release.sh` proves the binaries it ships are the commit it was run at, and is known to still work
accepts:    (1) after its last pass the script runs `bench` on each binary and compares the total with the commit's signature (the working tree's Release total, or the nearest `Bench:` line by `tools/gate.sh`'s rule), and compares `id name` with HEAD and the architecture; a mismatch fails the script by name; (2) the script is run once, at night, and its result recorded: whether it still works at this tree, how long its three passes take on this machine, and the nodes per second of each binary against the plain Release build over interleaved runs (DEC-266's method for a speed figure); (3) the three release directories on disk from 2026-08-19 are listed with what they are, and nothing is deleted; (4) whether a release stage belongs in `tools/gate_extra.sh` is put to the owner in DEC-265's form with the measured cost, three more builds a week; (5) `DEV_MANUAL.md` follows; no `src/` change
touches:    build_release.sh, DEV_MANUAL.md, adocs/data/
excludes:   publishing or tagging a release; any change to the profile-guided build's recipe; adding the stage to `gate_extra.sh`
decisions:  DEC-140, DEC-266, DEC-265, DEC-171
closes:     2026-12-01_tools_methods-F12
blocks:
paused_by:
author:
done:

## Why

`2026-12-01_tools_methods-F12`, low. The profile-guided binaries are the only ones meant to leave this machine,
the script checks one CPU flag and nothing about what it built, and it has not been run since before `bench`
existed. It owns a run of three compile passes on every core, so it waits for a night the machine is free.

## Placed 2026-12-04, DEC-394: one of the release's own steps

Moved out of the fillers into `plan.md`'s part III: its one night's run (accept (2)) is taken on the tree S388
freezes, after the version stamp (S387), so the binaries it proves carry `id name Chesso 1.0.0 ...` and are the ones
S392 archives. Its accepts and `excludes:` stand; the tag is S392's.
