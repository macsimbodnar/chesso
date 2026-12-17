id:         S434
goal:       the closing routine stops growing the documents: a status section per close of at most ten lines and only the newest kept (DEC-409 (1)), decisions in the short form from DEC-406 on (DEC-409 (4)), and one fast test on what a script can size of those two; a third line, that a manual paragraph is rewritten and never appended with a "since" clause, is a proposal no decision rules, and becomes a rule only on the owner's yes to that hunk of S437
accepts:    (1) the rule lines for `AGENTS.md` are drafted in the step's lines for S437's diff: one status section per close, at most ten lines, the newest kept; a manual paragraph that a change makes stale is rewritten in place, never followed by a "since S<nnn>" paragraph (no decision rules this line: S437 shows it in its second group, apart); a decision from DEC-406 on in the form `AGENTS.md` states (heading, `Tags:`, `Decision:` with by whom, a one-line `Why:`); `AGENTS.md` is not edited here; (2) a standard-library fast test reads the tree and fails when `adocs/status.md` holds more than one dated close section or its newest runs past ten lines, or when a decision numbered DEC-406 or later in `adocs/decisions.md` carries a `Context:`, `Rejected:` or `Consequences:` field or a `Why:` of more than one sentence (DEC-406 to DEC-421 each hold a one-sentence `Why:`, wrapped over up to three lines); each red first observed on a planted file; (3) the test passes on the tree S432 leaves and on `decisions.md` at the step's base commit; each threshold is named at the test's site with the decision that sets it; (4) `DEV_MANUAL.md` states what the test holds and what it does not; until the owner's yes to S437's hunk it states the manual-paragraph line as a proposal, and the test checks nothing of it; (5) the header of `adocs/decisions.md` (its lines 3 to 16 at `2f87467`), which still prescribes `Context:`, `Rejected:` and `Consequences:` and "its rejected options", is brought to the short form by the coordinator in this step's commit, the implementer writing the text as a proposal; entries before DEC-406 are not touched and the test reads only entries from DEC-406 on; (6) the TESTS gate in both builds green
touches:    tests/, tests/CMakeLists.txt, DEV_MANUAL.md, adocs/decisions.md
excludes:   `AGENTS.md` and `CLAUDE.md`, whose lines S437 carries; any decision entry, before DEC-406 or after; the content of `status.md`, which is S432's
decisions:  DEC-409, DEC-265, DEC-109
closes:
paused_by:
author:
done:

## Why

S419 found where the growth comes from: a status section per close that is never dropped (78 older sections,
2361 lines at `2f87467`), decisions of 43 lines at the median, and manual paragraphs added after the paragraph
they supersede (346 lines of `DEV_MANUAL.md` carry a "since", "until", "before" or "after" clause with an id or a
date). A clean-up that leaves the routine as it is is undone by it. The owner ruled the section size and the short
form (DEC-409 (1) and (4)); the manual-paragraph line is S419's proposal, put to him in S437's second group.

## Order and price

After S432, whose file the test must read green; before S435, S436 and S437, whose rewrites it binds and whose
diff carries its rule lines. Agent work: one fast test and a paragraph; no machine beyond the gate.

## Amendment, 2026-12-16 (DEC-446 (4), by the coordinator)

DEC-440 to DEC-445 were written in the long form after DEC-409 (4) set the short form from DEC-406 on, and stay
as committed. For accept (2), as written, those six entries carry `Context:`, `Rejected:` or `Consequences:`
fields and the test would fail on the tree. DEC-446 (4) names them as the test's only exceptions: the test lists
the six ids at its site with DEC-446 as the decision that sets them, holds every other entry from DEC-406 on to
the short form, and is red on a planted long entry numbered DEC-446 or later. Accept (2)'s wording is unchanged;
the exception list is the reading DEC-446 gives it, and accept (3)'s "passes on the tree S432 leaves" is read
with it.
