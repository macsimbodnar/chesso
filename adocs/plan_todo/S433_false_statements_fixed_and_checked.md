id:         S433
goal:       the false statements S419 found in the manuals are fixed, and every statement about a flag, a default, a path or a command in the manuals that a script can check is checked by one, held by a fast test (DEC-017, DEC-409)
accepts:    (1) three of the false statements of `adocs/data/S419_inventory.md`, section 1, are corrected to what the code does, each traced to its code path: the fit `src/eval_tables.hpp` carries, in `DEV_MANUAL.md` (S083's, not S028's); the fast tests that need python-chess, in `DEV_MANUAL.md` (`test_s379_oracle` and `test_s379_classify` beside `test_bare_fen_relay`); the arches `build_release.sh` takes, in `MANUAL.md`; the fourth outside the rule files, where parallel search sits, lies in `adocs/specs.md`'s "Open items", which S386's accept (2) brings to DEC-394, and is left to S386; the three in `AGENTS.md` and `CLAUDE.md` are written as hunks in the step's lines for S437's diff and not applied; (2) a standard-library script reads `DEV_MANUAL.md`, `MANUAL.md`, `TOOLCHAIN.md` and `adocs/specs.md` but its "Open items" section and checks each statement of a form it recognises: a flag in a fenced command exists in the named tool's source, a backticked repository path exists in the tree, a stated default of a script's variable equals the script's own `${VAR:-default}`, and a stated default of a UCI option equals the engine's option line; the forms, and what it does not check, are listed in its docstring; (3) every statement it finds false at the step's base commit is fixed, or listed in the stamp with why it is not a statement about the tree (a planted example, a path narrated as removed); a fix that stops naming a run-directory entry or an `adocs/data/` path is listed with the tracked file that still names it, `adocs/data/S419_disk.py --check` over the old and new text showing which entries it named; (4) a fast test runs it over the tree and goes red on a planted false statement of each form, red first observed; `tests/test_uci_surface.cpp`, `--params` and `--gate` green; the TESTS gate in both builds green
touches:    DEV_MANUAL.md, MANUAL.md, TOOLCHAIN.md, adocs/specs.md, tools/, tests/, tests/CMakeLists.txt
excludes:   `AGENTS.md` and `CLAUDE.md`, whose hunks S437 carries; `adocs/specs.md`'s "Open items" section, S386's; a rewrite of any section, which is S435's and S436's; `src/`; `README.md`, the owner's
decisions:  DEC-409, DEC-017, DEC-392, DEC-142
closes:
paused_by:
author:
done:

## Why

DOCS asks that a statement about a flag, a default or a path be traced to the code that produces it. S419 found
seven false statements among 31 the analysis checked by hand, all seven still false at `2f87467`, and 2 false of
27 in a seeded sample. Nothing checks such statements today but `test_uci_surface` (names only) and `--params`
(search parameters only), so a rewrite of the manuals would carry the rest unchecked.

## Order and price

After S432, before S435 and S436, so that the rewrites start from true statements and keep the check that holds
them. Agent work: one script, one fast test, about a dozen lines of documents; no machine beyond the gate.
