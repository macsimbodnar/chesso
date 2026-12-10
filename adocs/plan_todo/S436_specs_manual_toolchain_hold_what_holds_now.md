id:         S436
goal:       `adocs/specs.md` holds what holds now, its dated readings moved out to the files that hold them, and `MANUAL.md` and `TOOLCHAIN.md` lose their change history (DEC-409; `AGENTS.md`: specs holds current state only)
accepts:    (1) each dated reading `specs.md` keeps as history -- the strength readings before DEC-389, the profile's tables, a node-count proof -- is replaced by one sentence naming the step file or the `adocs/data/` reading that holds it; (2) each "since", "until" or "before" clause naming a step or a date in `MANUAL.md` is removed where the sentence then states what holds now; the option table's three number columns and every name `tests/test_uci_surface.cpp` reads in the file are kept; (3) a tool `TOOLCHAIN.md` describes twice, once per machine, gets one section with a line per machine; the heading "The chess oracle, and the one way to ask it that lies" is kept, scripts under `adocs/data/` citing it by name; (4) `--params` exits 0 with `tools/plan_prose_check.py` `PARAM_PHRASES` unchanged, or a phrase row moved with its sentence in the same commit; `test_uci_surface` green; (5) S358's table is diffed before and after as in S435's accept (4) (`specs.md` names 11 of the entries of 2026-12-10, S419's reading); every `adocs/data/` path a removal names is still named by another tracked file, shown by a script; (6) one commit per document, each `No functional change`, the TESTS gate in both builds green
touches:    adocs/specs.md, MANUAL.md, TOOLCHAIN.md, tools/plan_prose_check.py, adocs/data/
excludes:   `MANUAL.md`'s release notes, S390's; the known-bugs corrections and the open items S386 makes; `DEV_MANUAL.md`, S435's; `src/`; any test
decisions:  DEC-409, DEC-017, DEC-389, DEC-392
closes:
paused_by:
author:
done:

## Why

`AGENTS.md` says `specs.md` holds current state only. S419 read 998 lines at `2f87467` with 66 dated clauses and
112 lines shared with another document; `MANUAL.md` carries 53 dated clauses and `TOOLCHAIN.md` describes tools
by machine. A reader of the release meets these files first after the notes at the top of `MANUAL.md`.

## Order and price

After S433; after S386, which corrects `MANUAL.md`'s known bugs and `specs.md`'s open items, so that two steps do
not rewrite the same paragraphs; before S390, which writes the release notes at the top of `MANUAL.md`, and
S391. Agent work, three commits; no machine beyond the gate and S358's table.
