id:         S413
goal:       the doctest submodule fetches without a key: `.gitmodules` names doctest's public https URL in place of the SSH one, so anyone who clones the released tree can build and run its tests (S385's F7)
accepts:    (1) `.gitmodules` reads `https://github.com/doctest/doctest.git` for `tests/doctest`; (2) the gitlink is unchanged, `ae7a135`, and `git submodule status` reads the same commit before and after; (3) `git ls-remote --tags` on the new URL, with no key offered, lists the tag S385's table names for the gitlink, its commit the gitlink's, the output recorded in the stamp; (4) `DEV_MANUAL.md`'s clone instructions are read against the new URL and say what an existing clone runs to follow it (`git submodule sync`); (5) `adocs/data/S385_provenance.py`'s row for the submodule states the new URL, no pin moves, and the script exits 0 on the step's own commit, its table re-written; (6) the TESTS gate in both builds and the format check green; `MANUAL.md` checked; no `src/` change
touches:    .gitmodules, DEV_MANUAL.md, adocs/data/S385_provenance.py, adocs/data/S385_provenance.tsv
excludes:   moving the gitlink or updating doctest; admitting doctest by decision, which S385 proposes and the owner rules; the owner's existing clones, whose configuration only the owner changes
decisions:  DEC-016
closes:
paused_by:
author:
done:

## Why

S385's F7: `.gitmodules` names `git@github.com:doctest/doctest.git`, which only a machine holding a GitHub key can
fetch. The version is the first time the tree leaves the project as a named thing, and a clone that cannot fetch
the test framework cannot run the suite the release notes cite.

## Order and price

Before S392. Agent work; one request to a public host that names nothing of the project, and the TESTS gate. With
S412 and S414, in any order.
