id:         S364
goal:       `tools/spsa_driver.py run` never continues another run's trajectory or engine by accident, and ends on a terminal marker whatever stops it
accepts:    (1) `tests/test_audit_spsa_run_directory.py` is registered and green, its five cases seen red at `e6037c2` first: without `--resume`, a directory holding `checkpoint.json`, `trajectory.tsv` or `engine.snapshot` is refused by name; with `--resume`, the snapshot's sha256 is compared with one stored in the checkpoint and a mismatch is refused; (2) every exit of `run` and of the `--sim` load prints one terminal marker as its last action: `SPSA-FAILED <type>: <message>` for any exception, not for two classes only, as `DEV_MANUAL.md` already promises (AGENTS.md WATCHERS); (3) the audit's unconfirmed point is settled by observation, not by reading: how fastchess reports a crashed or disconnected game to the driver under `-recover`, whether the driver's W/L/D count takes it as a loss, and whether a lane's gradient has ever read one (the recorded lanes' logs, S261's and S124's, are grepped); a crash that enters the gradient as a loss is fixed here if the fix is a void in the driver, or filed as its own step if it is more; (4) `DEV_MANUAL.md` follows; both gated builds green; no `src/` change
touches:    tools/spsa_driver.py, tests/test_audit_spsa_run_directory.py, tests/CMakeLists.txt, DEV_MANUAL.md
excludes:   the schedule, the update rule and the parameter set, which S127 owns; any lane run
decisions:  DEC-222, DEC-171, DEC-061
closes:     2026-12-01_tools_methods-F05, 2026-12-01_tools_methods-F06
blocks:
paused_by:
author:
done:

## Why

`2026-12-01_tools_methods-F05` and `-F06`, both low, and both in the tool S127's lane runs on for about nine
hours. Lands before S127.
