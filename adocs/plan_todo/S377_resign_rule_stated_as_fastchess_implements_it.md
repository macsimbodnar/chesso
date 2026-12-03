id:         S377
goal:       `rating.sh` and `fastchess.sh` state the resign adjudication fastchess actually implements, and a run's record counts the decisive adjudications that fired without both engines agreeing on the loser
accepts:    (1) the comments above the adjudication line in `rating.sh` and in `fastchess.sh` say what the installed fastchess does with `twosided=true` (both engines' scores large in magnitude for `movecount` moves each, then the mover's own negative score), each traced to the fastchess source at the installed commit by file and symbol, and no longer claim the engines must agree; `DEV_MANUAL.md` the same wherever it repeats the claim; (2) a script under `adocs/data/` or `tools/` reads a run's PGN and counts decisive adjudications in which some engine's last three scored moves do not all show 400 or more against the eventual loser, per pairing, with a self-test on planted games; (3) run over S152's two PGNs it returns the audit's counts (5 of 4721 at 10+0.2, 4 of 4613 at 30+0.6) or the difference is explained from the games; (4) the fastchess argument lists of both scripts are byte-identical to their parents' (no A/A owed, DEC-143), shown by a diff; (5) the fast suite is green in both builds
touches:    rating.sh, fastchess.sh, DEV_MANUAL.md, one new reader script and its test
excludes:   changing the adjudication settings, the fastchess version or a patch to it (each a harness change with its A/A, and the owner's if it is a dependency); re-scoring any game of a recorded run; S152's reading, which the nine games cannot move
decisions:  DEC-143, DEC-171, DEC-385
closes:     2026-12-03_claim-F03
blocks:
paused_by:
author:
done:

## Why

`adocs/audit/2026-12-03_claim.md`, finding F03: the scripts say a resign "needs both engines to agree"; the
installed fastchess checks only that both scores are large, of either sign, and then the side that just moved loses
on its first negative score. Nine decisive adjudications of S152's 12024 games fired without three moves of
agreement; in all nine both engines' final scores agree with the result. The finding also qualifies the closure of
`2026-09-10_adversarial-F04`: it holds in effect and not by the property it was closed on.

**Reach (DEC-171).** No game of a recorded run is shown wrong. A filler. Both scripts are pinned by S375's runs, so
it lands after S375's last run, with S371.
