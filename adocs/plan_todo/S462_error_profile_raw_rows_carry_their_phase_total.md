id:         S462
goal:       `tools/error_profile.py --from-raw` bands a raw file on the phase total it was written under: raw rows carry their total, and a file without one is read at 24 or refused
accepts:    (1) the failure first, observed and not assumed: a raw file written at the 24 total (the shape of `S018_raw.tsv` and `S028_raw.tsv`) read by `--from-raw` on a tree whose `GAME_PHASE_MAX` is 40 puts its rows in other bands than at 24, and the record holds both outputs; (2) `write_raw` and `RawWriter` write the total the phase was emitted under, beside the rows; (3) `read_raw` bands each file on its own total, and a file without one is read at 24, the total every such file was written under, or refused -- the step chooses and states why; `phase_band` and `S379_classify.py`'s `md_phase_band` follow the choice; (4) `test_error_profile` holds a file at each total and one without; no existing assertion relaxed or removed; (5) the `fast` label green in both builds
touches:    tools/error_profile.py (`write_raw`, `RawWriter`, `read_raw`, `phase_band`), tests/test_error_profile.py, adocs/data/S379_classify.py only where it calls `phase_band`
excludes:   any recorded reading: `S018_raw.tsv`, `S028_raw.tsv` and S379's committed tables are not re-run or rewritten; the tuner and `feature_audit`, which need nothing (S426's fast check)
decisions:  DEC-171
closes:
paused_by:
author:
done:

## Why

Found by S426's fast check, 2026-12-17. `tools/error_profile.py` keeps its own copy of `GAME_PHASE_MAX` and bands
each row's phase by shares of it. A `--from-raw` file carries the phase as its engine emitted it and no total, so once
S426's weights move the total from 24 to 40, a file written at 24 is banded as if its phases were of 40: a silent
wrong output on a legacy file. No recorded reading moves and no test or open step reads those files through the
bands: `test_error_profile`'s planted rows and `S379_classify.py`'s self-test assert no band, and `build_release.sh`
groups by the stored column. So it is a filler under DEC-171, not a blocker of S426's match.

## Order and price

A filler, after S426 lands its weights; small, one file and its test. Nothing it changes is played. If the weights
do not land, the total stays 24 and the step closes with nothing to do.
