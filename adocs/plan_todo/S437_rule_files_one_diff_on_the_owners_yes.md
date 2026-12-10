id:         S437
goal:       `AGENTS.md` and `CLAUDE.md` change in one diff the owner sees before the commit and that lands only on his yes: their wrong statements fixed, each rule stated once, incidents cut to their decision ids, and the wordings he has already ruled (the owner, DEC-409 (3))
accepts:    (1) GROUP ONE, the hunks the owner has ruled, each citing in the reading the decision item that rules it: the three wrong statements S419 found in the two files, the fit behind the piece-square tables, `-j8` against the machine `.moltke.local.md` describes and `adocs/plan_done/S0nn_*.md` (DEC-409 (3)); each rule stated once, `AGENTS.md` holding the rule and `CLAUDE.md` what the project is and why, the project rules staying in `AGENTS.md` for a moltke upgrade to re-apply (DEC-409 (3), DEC-109); each incident told inside a rule cut to its decision id (DEC-409 (3)); the DATA rule naming the trimmer's third block, `Illegal PV move` (DEC-416 (a)); `--no-tests=error` in the TESTS command of `AGENTS.md` and of `DEV_MANUAL.md` in the same commit (DEC-416 (b)); moltke named as the owner's project under MIT where `AGENTS.md` names it (DEC-411 D-d); the code-style project rule, its text from S423 (DEC-408 (6)); S434's lines on the status section per close (DEC-409 (1)) and on the short decision form from DEC-406 on (DEC-409 (4)); S438's line pointing the "Index on top" rule to the register (DEC-409 (4)); (2) GROUP TWO, proposals no decision rules, shown apart in the reading and landing only on a yes that names each: a Linux check beside the macOS-only POWER rule; S434's line that a manual paragraph is rewritten and never appended with a "since" clause; any false statement in the two files S433 finds beyond the three; (3) a reading of one page for the owner, hunk by hunk, the two groups apart: what changes, why, and the decision item or "not ruled"; (4) the step commits nothing before the owner's answer; a hunk he refuses, and every group-two hunk his yes does not name, is dropped and the rest shown again; (5) `--gate` green with the two TESTS copies byte-equal, and the TESTS gate in both builds green with `--no-tests=error` in the command; (6) a fast check over the diff reads that no rule's meaning moves beyond what the hunks list
touches:    AGENTS.md, CLAUDE.md, DEV_MANUAL.md
excludes:   `README.md`, the owner's; a hunk no decision rules, unless it is in group two and his yes names it; model and effort: DEC-405 says `AGENTS.md` is not changed, and DEC-407 leaves them to the coordinator; `adocs/decisions.md`; `DEV_MANUAL.md` beyond the TESTS command
decisions:  DEC-409, DEC-416, DEC-411, DEC-408, DEC-405, DEC-407, DEC-109
closes:
paused_by:
author:
done:

## Why

Every agent reads both files whole. At `2f87467` they are 580 lines, 37 of each share a ten-word run with another
document, and three statements in them are false (S419's inventory, section 1). Several rulings of 2026-12-10 wait
for the same diff: DEC-416 (a) and (b), DEC-411 D-d, DEC-408 (6). The files are the owner's, and he asked to see the
diff first (DEC-409 (3)). A proposal nobody has ruled, such as a Linux check beside the POWER rule, is shown to
him apart and lands only on his named yes.

## Order and price

After S433 and S434, whose hunks it carries, and after S423, which writes the code-style rule's text; before
S391. Agent work and one page for the owner; it waits on his answer.
