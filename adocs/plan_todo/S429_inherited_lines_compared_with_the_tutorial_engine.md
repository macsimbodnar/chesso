id:         S429
goal:       the inherited `src/` lines the 2026-09-10 audit recorded no comparison for are compared with the tutorial engine by a clean auditor, at the release candidate (the owner, DEC-412)
accepts:    (1) the lines are listed by tool at the release candidate: what `git blame` still gives to the `bitboard` branch in the files S385's F5 names (the openings, the utilities, the log header, `data_structures.hpp`, the transposition table, the mask tables, and `bitboard.hpp`'s table layer), with the count beside S385's about 1140 and 1233; (2) a clean auditor, reading the tutorial engine's source for this comparison only, repeats the 2026-09-10 audit's method on those lines and writes a dated report under `adocs/audit/`; (3) every finding becomes a step or a decision before S387; none is fixed by the auditor; (4) nothing of the other source enters the tree but the short lines the report quotes as evidence
touches:    adocs/audit/, adocs/plan.md, adocs/decisions.md
excludes:   any edit to `src/`; any other engine's source; the lines the 2026-09-10 audit compared
decisions:  DEC-412, DEC-104, DEC-016
closes:
paused_by:
author:
done:

## Why

S385's F5: 3833 lines of `src/` were last written on `bitboard`, and for about 1140 of them (about 1233 with
`bitboard.hpp`'s table-layer lines) the 2026-09-10 audit's text records no comparison. DEC-104 needs the owner's
word to read that source; he gave it on 2026-12-10 for this comparison (DEC-412).

## Order and price

After the refactor's last change to those files and before S387, the last `src/` change: the refactor removes and
rewrites many of these lines, so what is compared is what ships. One session, no machine.
