id:         S424
goal:       S358's archive table reads the owner's rulings on finished readings from a tracked list, so the units DEC-414 releases become removal candidates by the table and not by hand
accepts:    (1) a tracked list under `adocs/data/` holds each ruling of DEC-414 as S406's `adocs/data/S406_rulings.md` proposes it, a script and its unit per row, with the decision's id; (2) `adocs/data/S358_archive_table.py` reads the list: a hold whose every reason is a ruled-final reading is dropped, a unit with one kept holder stays held, and the table's output says which rule released a unit; (3) red first: a planted ruling for a script the list does not name, for a unit with a second holder and for `S124_adjudication.py` releases nothing, each seen by the table's self-test and a mutant it kills; (4) the candidates file is re-derived and shows the thirteen units of DEC-414 with the restore command for each; `coord/S101` only loses its hold; (5) nothing is removed by this step: a removal is the owner's second ruling on the re-derived list after a fresh `--verify` (DEC-401 (2))
touches:    adocs/data/, tests/, DEV_MANUAL.md
excludes:   any removal from `.tuning/` or from the owner's archive; the two tree units' files, which S425 archives
decisions:  DEC-414, DEC-401, DEC-403, DEC-235
closes:
paused_by:
author:
done:

## Why

S406 found fifteen units in `.tuning/` held only by a tracked script's read of them, and proposed which readings
are finished. The owner ruled them final on 2026-12-10 (DEC-414). The table does not read rulings yet, so until it
does nothing moves; S406 named this step and left it unfiled until his answer.

## Order and price

Filler (DEC-171), before S419's disk step uses the candidates list. Agent work and minutes of machine.
