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

## Amendment, 2026-12-17 (S434's lines, carried here by the coordinator)

The hunks S434 drafted and did not apply. Nothing above is changed.

**Group one, ruled (DEC-409 (1), DEC-409 (4); DEC-446 (4) for the exception).**

"One sentence" is the step's reading of the owner's "one-line" `Why:` (DEC-409 (4), S434's accept (2)), to be named
to him as a rewording when S437 shows the diff.

The base bullet, reworded to the same words, in `## Keep the memory current`:

```diff
 - `decisions.md`: a choice a future reader would re-derive gets a `DEC-<nnn>`
   entry when it is made, not after. Index on top, newest entry last, ids never
-  reused. Format: heading, `Tags:`, `Decision:` (and by whom), `Why:` (one
-  line). Decisions belong to the user; agents propose.
+  reused. Format: heading, `Tags:`, `Decision:` (and by whom), `Why:` (one
+  sentence). Decisions belong to the user; agents propose.
```

In `## Project rules`, after the DOCS bullet's last line `  DEC-017.` and before `- SURFACE:`, so a moltke upgrade
re-applies it (DEC-109):

```diff
   a default or where output goes is traced to the code path producing it.
   DEC-017.
+- MEMORY: **the closing routine keeps the memory small.** `status.md` holds
+  one section per close, at most ten lines, the newest only; the older ones
+  are in git (DEC-409 (1)). A decision from DEC-406 on is in the short form:
+  heading, `Tags:`, `Decision:` with by whom, and a `Why:` of one sentence,
+  no other field; DEC-440 to DEC-445 stay long (DEC-409 (4), DEC-446 (4)).
+  `tests/test_document_size.py` holds both.
 - SURFACE: `test_uci_surface` is the golden guard over the UCI surface;
```

If S437 states each rule once, the MEMORY line keeps only "from DEC-406 on, no other field, DEC-440 to DEC-445 long"
and points to the base bullet for the form. Which copy stays is S437's to settle with S438's "Index on top" line;
either way both say "one sentence".

**Group two, not ruled: lands only on a yes that names it.**

At the end of the DOCS bullet:

```diff
   a default or where output goes is traced to the code path producing it.
-  DEC-017.
+  DEC-017. A manual paragraph that a change makes stale is rewritten in
+  place, never followed by a "since S<nnn>" paragraph (S434's proposal).
```

On the owner's yes the parenthesis becomes the decision that records it, and `DEV_MANUAL.md`'s `test_document_size`
paragraph drops "That is a proposal, put to the owner in S437's second group; no decision rules it" in the same
commit. The test checks nothing of this line either way.

## Amendment, 2026-12-17 (S433's hunks, carried here by the coordinator)

S419's items 1, 6 and 7, drafted by S433 and not applied. Nothing above is changed.

Group one, each ruled by DEC-409 (3). The check found no other false statement in the two files: over
`AGENTS.md`, `CLAUDE.md` and `README.md` it reads 34 paths, no flag, variable or option statement, and none false.

**CLAUDE.md, the fit behind the piece-square tables (S419 item 1).**

Code path: `src/eval_tables.hpp`'s comment, "Which fit, and on what, is recorded in the provenance record's row
for this file"; `adocs/data/S385_provenance.py` `file_row('src/eval_tables.hpp'` names S126's T0 fit (6064697
qs-leaf rows), S083's before `d011b158`, S028's first.

```diff
-ones were available and refused, and have since been fitted by this project's
-own tuner over its own self-play (S028, 1490839 quiet positions from 20000
-games); no published table seeded them (DEC-105). Running another engine's
-*binary* as a tool creates no derivative work and is encouraged. DEC-016.
+ones were available and refused, and have since been fitted by this project's
+own tuner over its own self-play, first at S028; the fit they carry now is the
+one the provenance record's row for `src/eval_tables.hpp` names
+(`adocs/data/S385_provenance.py`); no published table seeded them (DEC-105).
+Running another engine's *binary* as a tool creates no derivative work and is
+encouraged. DEC-016.
```

**AGENTS.md TESTS, `-j8` (S419 item 6).**

Code path: `.moltke.local.md` describes the workstation as "6 physical cores / 12 threads"; `-j8` matches neither.
The command itself is untouched, so `--gate`'s byte-equal copies stay equal.

```diff
-  (`-j8`, the core count of the machine `.moltke.local.md` describes). The tune
+  (`-j8` is a fixed job count, not a core count; `.moltke.local.md` gives each
+  machine's cores). The tune
```

**CLAUDE.md, the done-step file pattern (S419 item 7).**

Code path: `adocs/plan_done/` holds ids past S099 (S422, S428); `S0nn` names only S000 to S099.

```diff
-| what a completed change cost and bought | `adocs/plan_done/S0nn_*.md` |
+| what a completed change cost and bought | `adocs/plan_done/S<nnn>_*.md` |
```

## Amendment, 2026-12-17 (S438's hunks, carried here by the coordinator)

Drafted by S438 and not applied. Nothing above is changed.

S438's accept (6). Drafted, not applied. Hunk A is written on top of S434's hunk on the same bullet ("one
sentence"). If S437 states each rule once, hunk C holds the rule and hunks A and B only point to it.

**A. The base bullet in `## Keep the memory current`: "Index on top" points to the register.**

```diff
 - `decisions.md`: a choice a future reader would re-derive gets a `DEC-<nnn>`
-  entry when it is made, not after. Index on top, newest entry last, ids never
-  reused. Format: heading, `Tags:`, `Decision:` (and by whom), `Why:` (one
-  sentence). Decisions belong to the user; agents propose.
+  entry when it is made, not after. Newest entry last, ids never reused; the
+  index is `adocs/register.md`, generated, never edited by hand. Format:
+  heading, `Tags:`, `Decision:` (and by whom), `Why:` (one sentence).
+  Decisions belong to the user; agents propose.
```

**B. The closing routine, the Finish bullet in `## The plan`.**

```diff
 - **Finish**: `accepts` holds and the TESTS and DOCS rules are satisfied; then
   write the `done:` stamp, move the file to `plan_done/`, update `plan.md`
-  (out of Open, into the last-five Done list) and `status.md`, and commit per
-  COMMITS. Completing a blocking child clears the parent's `paused_by:`.
+  (out of Open, into the last-five Done list) and `status.md`, regenerate the
+  register, and commit per COMMITS. Completing a blocking child clears the
+  parent's `paused_by:`.
```

**C. In `## Project rules`, at the end of S434's MEMORY bullet, so a moltke upgrade re-applies it (DEC-109).**

```diff
   `tests/test_document_size.py` holds both.
+  `adocs/register.md` is the index of decisions and step ids: a commit that
+  changes `decisions.md` or adds, moves or edits a step file runs
+  `python3 -B tools/register.py` and takes what it writes, a new decision
+  included; after a merge it is regenerated, never merged by hand.
+  `test_register` holds it (DEC-409 (4)).
```

Reading for the owner, one line: the "Index on top" rule had no index behind it; it now names the generated
register, and the closing routine and every new decision regenerate it (DEC-409 (4)).

**D. Group two, not ruled: lands only on a yes that names it.** In `## Project rules`, directly after hunk C's
lines, so a moltke upgrade re-applies it (DEC-109). It keeps the register's reading of "explicit marks" true for
new decisions (S438's fast check). S437's accept (2) list gains D as a group-two item; the owner's reading gives
D its own line, marked not ruled.

```diff
   `test_register` holds it (DEC-409 (4)).
+  A decision that changes another says "amends DEC-n" in its `Decision:`,
+  or marks the old entry with a `**VOID` line; wording the register does
+  not read leaves the old entry reading `in force`.
```

Reading for the owner, D: not ruled; a decision that changes another says "amends DEC-n" or voids it by a
banner, so the register shows the change (S438's fast check).
