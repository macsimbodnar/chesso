id:         S432
goal:       `adocs/status.md` becomes the view `AGENTS.md` describes -- last done, in progress, next, blocked, parked -- with one list of the questions still open to the owner, each once and whole, and its history left to git (the owner, DEC-409 (1))
accepts:    (1) a standard-library script under `adocs/data/` re-derives the open-question list at the step's base commit from `adocs/status.md`'s sections against DEC-406 to DEC-421 and every later decision: a question a decision answers leaves the list with the decision named; the questions S419's inventory found with no recorded outcome (`adocs/data/S419_inventory.md`, section 6) are in it unless a later decision answers one; each is written once and whole in DEC-265's form, why it is needed, what each answer implies and the recommendation; (2) the new `status.md` holds its header, the newest close in a section of at most ten lines, what is in progress, next and blocked, the open questions, the machine notes still in force (the last full `GATE-EXTRA-DONE` with its date and sha among them, where `tools/gate_extra.sh` sends a reader), and Parked with the items still open; the older dated sections and the closed Parked items are dropped, and the file's head names `git log -p -- adocs/status.md` as where they are; (3) the same script lists every `adocs/data/` path, step id, decision id and commit sha the dropped text names that no other tracked file names at the base commit; each is carried into the new file or a step file, or the stamp says why it is not needed; the list is in the step's record; (4) the implementer writes the new file as a proposal in the hand-back and the coordinator lands it, the file being the coordinator's (PLAN); `adocs/data/S414_index_check.py` exits 0; `adocs/data/S358_archive_table.py` `EXCLUDE` reads `status.md` as no record, so no entry of the run directory changes status, shown by the pattern at the commit
touches:    adocs/status.md, adocs/data/
excludes:   any other document; the closing routine's rules and the size test, which are S434's; `adocs/plan_done/`, `adocs/decisions.md`, `adocs/audit/`
decisions:  DEC-409, DEC-265, DEC-406, DEC-421, DEC-401
closes:
paused_by:
author:
done:

## Why

`AGENTS.md` makes `status.md` the first file every session reads and calls it a view. S419 read it at `2f87467`:
2653 lines, 79 dated sections of which the newest is 12 lines and the older ones 2361, a Parked block of 271
lines with 12 of its 23 items struck through, and 80 blocks asking the owner something in 40 sections. The owner
answered every question open on 2026-12-10 (DEC-406 to DEC-421) and ruled that the file becomes the view, one list
of open questions in it (DEC-409 (1)). This step is what remains of the analysis's D2: the list, each question
once.

## Order and price

First of the clean-up's steps: every later brief reads the file it leaves, and S434's size test would be red on
today's. Agent work, a script and a proposed text; no machine. The coordinator lands the file.
