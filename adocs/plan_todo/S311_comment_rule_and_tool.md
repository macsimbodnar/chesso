id:         S311
goal:       a comment rule in `AGENTS.md` and `tools/comment_budget.py`, which reports what breaks it and proves a comment edit left the code identical
accepts:    the owner's word on the rule and on S312's scope, recorded as a decision; the rule in `AGENTS.md`'s Project rules; `tools/comment_budget.py --report <ref>` flags new or grown blocks over 15 lines, new id chains and log-shaped blocks and on HEAD lists the log-shaped set; `--identical <ref>` proves code identity, g++ or clang's preprocessor for C++, tokens for Python, the lexer for shell and CMake, observed red on an injected code change and green on `adocs/data/comment_study/pilot/`; the study's lexer fixtures a fast ctest; a `DEV_MANUAL.md` entry; report only, no gate; no dependency; both builds green
touches:    AGENTS.md, tools/comment_budget.py, tests/CMakeLists.txt, tests/test_comment_budget.py, DEV_MANUAL.md
excludes:   `adocs/data/` and `adocs/plan_done/`, which are evidence; any hunk `adocs/data/S101_pause_check.sh` names, until S101 closes; any match, fit or timing; any comment edit, which is S312's
decisions:  DEC-335, DEC-142, DEC-171, DEC-341, DEC-342, DEC-343, DEC-348
closes:
blocks:
paused_by:
author:
done:

## Amended 2026-12-01, DEC-341, DEC-342 and DEC-348: parked by the owner, unstarted

Written by S344 (`2026-12-01_plan_adversarial-F11`). No `accepts:` line is rewritten. This file is the one written
under DEC-335 and was not touched when the work was parked.

- **Parked.** DEC-341 (the owner, 2026-11-01): the comment work of that day was removed by a forward commit to
  `55d7e75`'s tree, keeping the study; no rule was adopted and no comment changed; DEC-336 to DEC-340 and S314 to
  S318 are spent. DEC-342 (the owner, the same day): the cleanup was inconclusive and is parked; S311, S312 and S313
  sit at the end of the Open list, parked and unstarted. No decision un-parks them, and starting this step again is
  the owner's word, as parking it was.
- **DEC-335's frame has lapsed.** The work was to run on a second machine by day, ahead of S101's SPRT. S101 closed
  on H1 the same evening and its family shipped (DEC-343), so the `excludes:` clause on the hunks
  `adocs/data/S101_pause_check.sh` names has expired by its own terms; DEC-342 had already kept the check only for a
  commit touching the paused diff's files before that close. "The second machine" below was written for DEC-335's
  day; which machine a resumed step runs on is not decided.
- **While parked** (DEC-348): a step that corrects a stale statement in a comment or a document changes only what is
  false and keeps the history; shortening and restructuring are this work's.

## Why

`adocs/data/comment_study/report.md`, read whole before starting: its "Proposed rule for `AGENTS.md`" is the draft the owner rules on,
and its lexers are the start of the tool. A rule costs almost nothing and stops about half of 15.5 KB a day, which no sweep does.

## The second machine

No `.tuning/`, books, worktrees or `.moltke.local.md`. `tools/gate.sh` on it may need its own `CLANG_FORMAT_MAJOR` (DEC-146): the pin is 23
and the workstation runs 22, so a rewrapped comment is the thing to check for. The compiler there is Apple clang, so the tool cannot assume
g++, and DEC-049's reference stays g++ on the workstation.
