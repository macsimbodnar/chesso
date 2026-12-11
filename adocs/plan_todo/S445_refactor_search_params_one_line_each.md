id:         S445
goal:       `search_params.hpp` holds each search parameter on one line with a short label, its history in `adocs/` (the refactor's step 7, DEC-408); no step alters play
accepts:    (1) each entry of the `CHESSO_SEARCH_PARAMS` list in `src/search_params.hpp` is its `X(...)` line with at most a one-line label; what its comment holds today that a reader needs -- the bound's kind (arithmetic, stated purpose, measured) and the test that would go red -- stays as that label or moves to one table under `adocs/`, and the history goes to `adocs/` or is dropped where a step file already holds it; (2) one comment-only commit, proved by `tools/object_identity.py` exit 0 against its parent, release and tune (the tune build is where the list becomes settable variables), and `No functional change`; (3) `tools/plan_prose_check.py --params` and `--citations` 0 flagged: `CHESSO_SEARCH_PARAMS` and `LAZY_EVAL_MARGIN` kept; (4) `tests/test_plan_citations.py` green unchanged: its precondition reads `GAME_PHASE_MAX` once in `src/search_params.hpp` inside a comment, so that comment line stays; (5) comment and code lines of `src/search_params.hpp` and `src/search_params.cpp` before and after, by `adocs/data/S423_lines.py`, in this file; (6) S312's two guards over every comment commit: a clean reader on a fresh context reads old against new over every rewritten or removed comment for information lost, and an encoding, a format rule, a hazard or a bound the old text held survives in the code, in a short comment or in `adocs/`, its findings fixed and its count of meaning-changing errors per 1000 comment lines recorded in this file; more than one per 1000 after that review stops the step for the owner
touches:    src/search_params.hpp, src/search_params.cpp, adocs/, DEV_MANUAL.md
excludes:   any parameter's name, default, range or UCI name changed; any code change; any test relaxed or deleted
decisions:  DEC-408, DEC-118, DEC-142
closes:
paused_by:
author:
done:

## Why

DEC-408: comments only where the code is not clear. `src/search_params.hpp` is 1389 lines, 1211 of them comment
(88.0 %), and the parameter list alone runs 1294 lines from its `#define` (`adocs/data/S423_findings.txt`). No mutant
anchors in its two files.

## Order and price

After S126's landing: S126's uncommitted diff touches `src/search_params.hpp`. Independent of the other refactor
steps otherwise.

Proof class: comment-only, by object identity in both builds; no INV-6 run is owed when the objects are identical.
No second tier: no code changes. Agent work a day; machine: four object builds. No step alters play.
