id:         S355
goal:       no request this tree sends to an outside site names the project, and the rating run learns before its first game whether the list can be read
accepts:    (1) `tools/ccrl_rating.py`'s request carries a generic client string, where at `5a3bfe4` it sends `User-Agent: chesso-S087`; every other place the tree makes an outside request (`git grep` for the fetchers in `tools/`, the scripts and `adocs/data/`) is listed and read the same way; (2) `rating.sh` fetches or validates the list before the first game and refuses to start when the site does not answer and no cache of the day exists, where today it fetches after the games and a failure costs the run; the refusal is seen first against a stubbed fetch; (3) the list's own "Computed on" date is in the report; (4) the fastchess command line is unchanged, shown by a diff, so DEC-143 owes no A/A; (5) `tests/test_rating_script.sh` holds each case, red first; `DEV_MANUAL.md` follows; both gated builds green
touches:    tools/ccrl_rating.py, rating.sh, tests/test_rating_script.sh, DEV_MANUAL.md
excludes:   the anchors, the manifest, the solver
decisions:  DEC-171, DEC-143, DEC-369
closes:
blocks:
paused_by:
author:
done:

## Why

Found by S267's implementer, 2026-12-01. The rating tool's request names the project to the list's site, and it
is sent after the games, so a site that does not answer fails a four-hour run at its end. S267's script works
around both for its own run by fetching first with a plain request (DEC-369 (2)). Filler under DEC-171.
