id:         S435
goal:       `DEV_MANUAL.md` is rewritten in the order a newcomer works -- build, test, format, measure, play, rate, tune, tools -- each fact once and the per-step history out, that history left to the step files and git (the owner, DEC-409 (2))
accepts:    (1) the manual's sections stand in that order, with a line at its head saying that what it said at a step is `git show <sha>:DEV_MANUAL.md`; each fact is stated once, with a pointer where another document holds it; no paragraph narrates a step's history that the step's file holds; (2) three or four commits, one per group of sections, each `No functional change` and each with the TESTS gate green in both builds; (3) the TESTS command stays fenced once and byte-equal with `AGENTS.md`'s (`--gate`), and every number `--params` reads in the manual keeps a form it reads; (4) `adocs/data/S358_archive_table.py` is run over `.tuning/` with `--repo` at the parent and at each commit (the same folder, the same cache), and the two tables' status per entry are diffed: an entry whose status moves because the manual stopped naming it is listed with the record that still names it, and none moves to `no record`; the run-directory paths the manual names before (62 strings naming 40 of the entries of 2026-12-10, S419's reading) and after are listed in the step's record; (5) every `adocs/data/` path the removed text names is still named by another tracked file, shown by a script; `adocs/data/S414_index_check.py`, and `adocs/data/S385_provenance.py` on a scratch commit, exit 0; (6) a heading that code or a test quotes (the gate's messages name "Build"; comments in 20 files name sections such as "Test" and "The gate") is kept, or every quoting site is edited in the same commit, found by a search the stamp shows; (7) the step says what becomes of three lists the manual holds -- the refactor's rules S423 writes, what the gate test's rows do not hold (S417, DEC-410), and S420's -- each kept once in its section
touches:    DEV_MANUAL.md, tools/, tests/, adocs/data/
excludes:   `AGENTS.md`, and the TESTS command's change of DEC-416 (b), which S437 lands in both files in one commit; `src/`; any test's assertion and any check's behaviour; `MANUAL.md`, `TOOLCHAIN.md` and `adocs/specs.md`, which are S436's
decisions:  DEC-409, DEC-017, DEC-416, DEC-401, DEC-410, DEC-408, DEC-140
closes:
paused_by:
author:
done:

## Why

The manual is 10054 lines at `2f87467`. S419's counts: 1584 lines name a step or a decision, 346 carry a dated
clause, 268 share a ten-word run with another document; "Test" alone is 3554 lines, "The gate" 1735 and "The node
signature" 1055, a per-step account of bench totals that every commit's `Bench:` trailer already holds. The owner
ruled the rewrite without per-step history (DEC-409 (2)).

## Order and price

After S433 (true statements and their check first) and S434 (its ruled lines and its proposal frame the rewrite); after S423, which writes
the refactor's rules into this manual; while no other step edits the same section (S424 and S386 also edit the
manual). Before S391. The largest of the clean-up's steps by lines: agent work, three or four commits, and S358's
table run at the parent and at each commit, with its cache.
