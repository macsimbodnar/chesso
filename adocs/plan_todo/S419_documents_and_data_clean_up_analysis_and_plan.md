id:         S419
goal:       the documents and the data are cleaned up before phase one closes; this step is the clean-up's own analysis and its own plan, put to the owner, and the clean-up's steps are filed on his answers (the owner, 2026-12-10)
accepts:    (1) an inventory taken by tool and written under `adocs/data/`: the manuals, the rule files, `adocs/status.md`, `adocs/plan.md`, `adocs/specs.md`, `adocs/decisions.md`, the three plan directories and `adocs/audit/`, each with its size, who reads it (the rule that sends a reader there, the tests and tools that read it as text and what each needs of it), and what in it is duplicated, stale or history where a reader wants what holds now, the stale share from a sample checked against the code; and the data: `adocs/data/` by step, kind and size, each file classed as read by a test, the gate or a tool, named by a live document, named only by a done step, a decision or a commit, or named by nothing; and, apart from the tracked tree, `.tuning/`, `.ref-builds/`, the worktrees beside the repository and the owner's archive, by entry and size, with what a record names; (2) every rule a clean-up meets named beside the proposal that meets it (`plan_done/` as history, the audit reports, the append-only decisions, the DATA rule, the index and the provenance check over `adocs/data/`, S358's word on `.tuning/`), and each proposal that needs one changed put to the owner as a question saying why and what each answer implies (DEC-265); (3) a plan: the steps the clean-up would be, each with what it cuts, merges, moves or regenerates, what proves nothing a verdict names was lost, what it costs the tests and tools that read these files, and its place among the release's steps; (4) the owner's answers recorded as a decision and the steps filed in `plan.md`; this step edits, moves and deletes no document and no data file
touches:    adocs/plan.md, adocs/status.md, adocs/decisions.md, adocs/plan_todo/, adocs/data/
excludes:   any edit, move or deletion of a document or a data file, which is for the steps this one files; `src/`, `tests/` and `tools/`, the code being a separate proposal put to the owner the same day; `README.md`, the owner's; anything under `.tuning/` or in the owner's archive
decisions:  DEC-235, DEC-265, DEC-384, DEC-392
closes:
paused_by:
author:
done:

## Why

The owner, 2026-12-10, after asking for an analysis of the engine's code: "aggiungi un nuovo step pre chiusura
fase uno. Pulizia documenti e dati. Questo richiede una analisi separata e un piano separato".

Phase one closes when the rating is certain, the open points are closed or carried by name with the code cleaned
up, and the engine is versioned (DEC-384). DEC-392 (3) read "clean up the code" as the code. The documents and
the data were in nobody's scope: `DEV_MANUAL.md` is 9813 lines, `adocs/decisions.md` 19759, `adocs/status.md`
2607 where the rule calls it a view, `adocs/data/` holds 1289 files and 251 MB, and `.tuning/` 46 GB beside the
tree (read 2026-12-10 at `2fb871b`).

Most of what a clean-up would touch is under a rule: a done step is history, an audit report is evidence, a
decision is never rewritten, a file under `adocs/data/` is what a verdict names and has an index row, and nothing
under `.tuning/` goes without the owner's word. So the clean-up cannot start as edits. It starts as an inventory
and a plan that says, for each proposal, which rule it meets, and the owner rules.

## Order and price

Now: the analysis reads and counts, compiles nothing and holds no machine. Its plan goes to the owner with the
analysis of the code. The steps it files run before S391, so that the phase's record is printed from the tree the
clean-up leaves, and before S392.
