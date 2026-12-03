id:         S378
goal:       `tools/spsa_driver.py` ends the engines of an iteration's match on every exit path, as S371 makes the match scripts do, so a fastchess that dies on a signal leaves no engine running into the next iteration or the next run
accepts:    (1) a test with stub engines shows the defect first: a fastchess stand-in killed by a signal in the middle of an iteration leaves its engine processes alive on today's driver (seen red, the surviving process ids quoted), and none alive after the change; (2) the same holds when the driver itself is ended by a signal and when an iteration ends in error; (3) the mechanism is S371's (`tools/reap_group.py`, or what S371 landed in its place), not a second one, and the fastchess argument list the driver builds is byte-identical to its parent's, shown by a diff (no A/A owed, DEC-143); (4) a short lane on stubs runs to its marker with the same trajectory file as before the change; (5) the fast suite is green in both builds; `DEV_MANUAL.md` says what the driver ends
touches:    tools/spsa_driver.py, its test, DEV_MANUAL.md
excludes:   the driver's schedule, perturbations, objective or any tuned value; S364's refusals (a used directory, the marker), which share the file and land first; `rating.sh` and `fastchess.sh`, which are S371's
decisions:  DEC-143, DEC-171, DEC-383, DEC-386
closes:     <!-- none: found on 2026-12-02 while S371 was written, by reading, not by an audit -->
blocks:
paused_by:
author:
done:

## Why

On 2026-12-02 a probe's fastchess died on a signal and left ten engines at full speed (DEC-383 (4)). S371 closes
that path in `rating.sh`, `fastchess.sh` and the probe stage. Its implementer read `tools/spsa_driver.py` and
reported that the driver starts fastchess the same way and has the same path open. It is stated here as read, not
as observed: accept (1) observes it first.

**Reach (DEC-171).** No game of a recorded run is affected. Engines left running load the machine under whatever
is measured next, which the load census would void for a rated run and nothing would catch in a lane. A filler,
after S371 and S364, and before S127's lane starts.
