id:         S425
goal:       the files of `.tuning/coord/S119_files` and `.tuning/coord/S101` that are not binaries are in the owner's archive, by S358's procedure, so both units can become removal candidates on a later ruling (DEC-414)
accepts:    (1) each archive is built under `.tuning/`, read whole (`xz -t`), its members held to a manifest, its `.sha256` checked there, then moved into the owner's folder and checked again in place, as S358 and S406 did; (2) the folder's listing before and after differs only by the new names; (3) the table then reads both units as archived whole but for their binaries; (4) nothing is deleted from `.tuning/` or from the folder
touches:    adocs/data/
excludes:   any removal; a new rule in the table; a bundle in place of `guards_clone/.git`
decisions:  DEC-414, DEC-401, DEC-235
closes:
paused_by:
author:
done:

## Why

The two units hold 4782 and 9782 files that are not binaries, 33.5 MB and 317.4 MB, which no archive holds, so no
ruling on readings can make them candidates. The owner chose to archive them (DEC-414, S406's option (ii)).

## Order and price

Filler (DEC-171), with S424. About 351 MB more in the owner's folder; minutes of machine.
