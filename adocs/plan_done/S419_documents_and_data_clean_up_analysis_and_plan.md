id:         S419
goal:       the documents and the data are cleaned up before phase one closes; this step is the clean-up's own analysis and its own plan, put to the owner, and the clean-up's steps are filed on his answers (the owner, 2026-12-10)
accepts:    (1) an inventory taken by tool and written under `adocs/data/`: the manuals, the rule files, `adocs/status.md`, `adocs/plan.md`, `adocs/specs.md`, `adocs/decisions.md`, the three plan directories and `adocs/audit/`, each with its size, who reads it (the rule that sends a reader there, the tests and tools that read it as text and what each needs of it), and what in it is duplicated, stale or history where a reader wants what holds now, the stale share from a sample checked against the code; and the data: `adocs/data/` by step, kind and size, each file classed as read by a test, the gate or a tool, named by a live document, named only by a done step, a decision or a commit, or named by nothing; and, apart from the tracked tree, `.tuning/`, `.ref-builds/`, the worktrees beside the repository and the owner's archive, by entry and size, with what a record names; (2) every rule a clean-up meets named beside the proposal that meets it (`plan_done/` as history, the audit reports, the append-only decisions, the DATA rule, the index and the provenance check over `adocs/data/`, S358's word on `.tuning/`), and each proposal that needs one changed put to the owner as a question saying why and what each answer implies (DEC-265); (3) a plan: the steps the clean-up would be, each with what it cuts, merges, moves or regenerates, what proves nothing a verdict names was lost, what it costs the tests and tools that read these files, and its place among the release's steps; (4) the owner's answers recorded as a decision and the steps filed in `plan.md`; this step edits, moves and deletes no document and no data file
touches:    adocs/plan.md, adocs/status.md, adocs/plan_todo/, adocs/data/
excludes:   any edit, move or deletion of a document or a data file, which is for the steps this one files; `src/`, `tests/` and `tools/`, the code being a separate proposal put to the owner the same day; `README.md`, the owner's; anything under `.tuning/` or in the owner's archive
decisions:  DEC-235, DEC-265, DEC-384, DEC-392
closes:
paused_by:
author:     Opus 5.5 subagent, 2026-12-10, briefed by the coordinator (DEC-185)
done:       2026-12-10 20:57 CET -- accepts (1) to (4) hold. (1) `adocs/data/S419_inventory.md` at `2f87467`, every count re-derived by `S419_documents.py`, `S419_data.py`, `S419_disk.py` and `S419_questions.py`, their outputs re-run at `2f87467` and byte-equal but the disk reading's, which is of 2026-12-10 20:46; a seeded sample of 30 statements, 2 false; `S419_data.py --self-test` passes and its 20-file `git grep -F` sample agrees on 19. Revised once after the fast check, as the Work section says. (2) its section 4, each proposal beside the rule it meets and DEC-409's item. (3) its section 5. (4) DEC-409 records the owner's answers; S432 to S439 filed in `adocs/plan_todo/`, their Open-list lines handed to the coordinator for `plan.md`. `S419_disk.py --check`: the eight step files and the inventory name no run-directory entry. `tools/plan_prose_check.py` bare and with `--prose`, `--citations`, `--touches`, `--gate`, `--params`, `tests/test_plan_citations.py`, `adocs/data/S414_index_check.py` and `adocs/data/S385_provenance.py` on a scratch commit exit 0. This step edited, moved and deleted no document and no data file, except that it added its eleven files under `adocs/data/` and their rows at the end of `adocs/data/README.md`, and the eight step files. `touches:` drops `adocs/decisions.md`, which the owner's answers reached through the coordinator. Nothing compiled or run against the engine. `DEV_MANUAL.md` and `MANUAL.md` checked: neither needs a change, the step changing no behaviour, command or flag.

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

## Work

Read and counted at `2f87467`, 2026-12-10, in the worktree `chesso-s419`; nothing compiled, timed or run against
the engine. The analysis of 2026-12-10 (three readers at `2fb871b`, outside the tree) was the starting material and
the owner's answers to its seven questions are DEC-409.

- **Accept (1), the inventory**, `adocs/data/S419_inventory.md`, every count re-derived by the scripts beside it:
  `S419_documents.py` (documents, plan directories, audit reports, `decisions.md`, `status.md`; output
  `S419_documents.txt`), `S419_documents.py --sample 5 20261210` (30 statements, `S419_sample.txt`, each checked by
  hand against the code: 23 true, 2 false, 2 dated readings, 2 rules, 1 not checked), `S419_data.py` (1292 files,
  257713985 bytes, classed by who names each; `S419_data_reading.txt`, `S419_data_files.tsv`), `S419_disk.py` (the
  run directory, 2364 entries and 49.52 GB with S358's committed status and S358's record rules over a clean clone,
  the worktrees, builds, books and the owner's archive; `S419_disk.txt`), `S419_questions.py` (80 blocks of
  `status.md` asking the owner, 25 with no decision of DEC-406 to DEC-421 naming their ids;
  `S419_questions.txt`). The analysis's seven false statements were read again at `2f87467`: all seven still false.
- **What the files name.** S358's table reads a run-directory entry named by a tracked file as a record, by a
  pending step file as held open, and by a script's same-stem output as a read. `S419_disk.py --check` over every
  file this step adds: only `S419_data_files.tsv` and `S419_data_reading.txt` name entries (23 under `coord/` that
  share a data file's name, all 23 already named by `adocs/data/README.md`), and neither carries a script's stem;
  the eight step files and the inventory name none.
- **Accept (2)**: section 4 of the inventory, each proposal beside the rule it meets and DEC-409's item.
- **Accept (3)**: section 5, the plan; **accept (4)**: DEC-409 records the answers, and the eight steps are filed in
  `plan_todo/` as S432 to S439, their Open-list lines proposed to the coordinator.
- **Counts that moved** since the analysis are in section 7 (decisions 399 to 416; data named by nothing 145 to 7
  by a different naming rule; worktrees five to eight).
- Index rows for the eleven new files under `adocs/data/` appended to its `README.md`.
- **Round two, after the fast check of 2026-12-10 ("not fit", five findings).** `S419_data.py` read markdown bold
  as a glob (`**Since S292**` named every S292 file): emphasis is now taken off a token first, `--self-test`
  holds the case (3 of its 9 cases red without the fix), and 243 files moved down a class: 123 / 178 / 498 / 462 /
  24 / 7. A seeded sample of 20 files re-classed by `git grep -F` agrees on 19; the one that differs, a pattern
  meant for another directory, is listed with the classifier's other limits. S439 now removes only entries of the
  owner's 277 (the committed table's `archived whole` rows) that pass a fresh `--verify`, keeps DEC-414's units
  out by rule, and defines closed-step scratch by S358's own functions. S437 splits its hunks into those a decision
  item rules and those none does (the Linux power check among them), and drops DEC-405 and DEC-407 as hunks. S433
  leaves `specs.md`'s "Open items" to S386. S434 brings the header of `decisions.md` to the short form through the
  coordinator. C6n joins the open questions; `S419_questions.py` now also lists the 101 clauses of `decisions.md`
  that leave something with the owner, each read by hand, which adds three later, triggered asks (round three: DEC-406 answers the 1e-6 ruling, and the transition at
  S392 is a scheduled record, not a question).
- **Round three, after the second fast check ("not fit", three points).** S439's scratch clause removes an entry
  only after a manifest of every file, binaries included, an archive of the whole entry, and that archive read
  whole in the owner's folder and matched file by file directly before the removal (round four: the entry on disk
  is hashed against the manifest at that moment too, and removed only when disk, manifest and archive agree); `--verify` without `--cache`
  or `--allow-binaries` runs directly before the 277's removals. `S419_disk.py --elf` counts the binaries: 42 of
  1554 closed steps' scratch entries hold 520 ELF files, 0.70 GB. DEC-371 (9)'s 1e-6 ruling leaves the questions
  (DEC-406). S434's manual-paragraph line is a proposal until the owner's yes in S437.
