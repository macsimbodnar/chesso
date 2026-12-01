id:         S358
goal:       every finished run under `.tuning/` that a record names is in the owner's archive under DEC-235, verified, and the owner is shown what may then leave the working disk and what it frees
accepts:    (1) a table, committed under `adocs/data/` and produced by a script beside it: every directory under `.tuning/` over 100 MB, its size, the step and record that name it, and whether an archive of it exists in the owner's folder with a `.sha256` that checks; (2) each run a record names and no archive holds is archived as a `tar.xz` with a `.sha256` sidecar, built under `.tuning/`, `xz -t` and `sha256sum -c` passed, then moved into the archive folder, never built in place; (3) **nothing is deleted by the step**: the list of what is now safe to remove, with the bytes each frees, goes to the owner as a question in DEC-265's form, and a corpus or pool an open step reads (S126's, by DEC-371) is on no such list; (4) `DEV_MANUAL.md` says how a finished run is archived, traced to the script; no `src/` change
touches:    adocs/data/, DEV_MANUAL.md, tools/ (one script, if the table needs it)
excludes:   deleting anything; changing where `fastchess.sh` or `rating.sh` write; the corpora themselves: DEC-372 (4) keeps corpora small until a first net's verdict and asks the owner for a disk then, and no corpus is archived, moved or listed for removal by this step
decisions:  DEC-235, DEC-265, DEC-372
closes:
blocks:
paused_by:
author:
done:

## Why

DEC-372 (4), from the proposal's storage choice (`adocs/past_the_mark_proposal.md`, section 7, C5 (b)): the
working disk stood at 98 % with 11 GB free on 2026-12-01, a regeneration of S122's corpus needs about 12.5 GB, and
`.tuning/` holds finished runs whose records are already in the tree. Archiving is the reversible half; removal
is the owner's.
