id:         S434
goal:       the closing routine stops growing the documents: a status section per close of at most ten lines and only the newest kept (DEC-409 (1)), decisions in the short form from DEC-406 on (DEC-409 (4)), and one fast test on what a script can size of those two; a third line, that a manual paragraph is rewritten and never appended with a "since" clause, is a proposal no decision rules, and becomes a rule only on the owner's yes to that hunk of S437
accepts:    (1) the rule lines for `AGENTS.md` are drafted in the step's lines for S437's diff: one status section per close, at most ten lines, the newest kept; a manual paragraph that a change makes stale is rewritten in place, never followed by a "since S<nnn>" paragraph (no decision rules this line: S437 shows it in its second group, apart); a decision from DEC-406 on in the form `AGENTS.md` states (heading, `Tags:`, `Decision:` with by whom, a one-line `Why:`); `AGENTS.md` is not edited here; (2) a standard-library fast test reads the tree and fails when `adocs/status.md` holds more than one dated close section or its newest runs past ten lines, or when a decision numbered DEC-406 or later in `adocs/decisions.md` carries a `Context:`, `Rejected:` or `Consequences:` field or a `Why:` of more than one sentence (DEC-406 to DEC-421 each hold a one-sentence `Why:`, wrapped over up to three lines); each red first observed on a planted file; (3) the test passes on the tree S432 leaves and on `decisions.md` at the step's base commit; each threshold is named at the test's site with the decision that sets it; (4) `DEV_MANUAL.md` states what the test holds and what it does not; until the owner's yes to S437's hunk it states the manual-paragraph line as a proposal, and the test checks nothing of it; (5) the header of `adocs/decisions.md` (its lines 3 to 16 at `2f87467`), which still prescribes `Context:`, `Rejected:` and `Consequences:` and "its rejected options", is brought to the short form by the coordinator in this step's commit, the implementer writing the text as a proposal; entries before DEC-406 are not touched and the test reads only entries from DEC-406 on; (6) the TESTS gate in both builds green
touches:    tests/, tests/CMakeLists.txt, DEV_MANUAL.md, adocs/decisions.md
excludes:   `AGENTS.md` and `CLAUDE.md`, whose lines S437 carries; any decision entry, before DEC-406 or after; the content of `status.md`, which is S432's
decisions:  DEC-409, DEC-265, DEC-109
closes:
paused_by:
author:     Opus 5.5 subagent, 2026-12-17, briefed by the coordinator (DEC-185)
done:       2026-12-17 02:55 CET, by the implementer in the worktree `chesso-s434` at `ae821c7d`, staged, nothing committed; the coordinator commits. Round two applied the fast check's P1 to P5 and closed misspelt headings; round three, R2-1, every heading after DEC-406's entry opening a new entry with an unused id. (1) The `AGENTS.md` lines are drafted for S437's diff, the base bullet reworded to "one sentence" with them, the manual-paragraph line apart in its second group; `AGENTS.md` is not edited. (2) `tests/test_document_size.py` reads the tree and fails on more than one dated close section, on none, on a close section past ten lines, and on a decision from DEC-406 on, but DEC-440 to DEC-445, with a field beyond `Tags:`, `Decision:` and `Why:`, fields out of order or twice, text before `Tags:` other than a VOID banner, a `Why:` of more than one sentence, a heading naming it not spelt exactly, or a heading after DEC-406's entry that opens no new entry with an unused id; every rule observed red on a planted file or planted text and kept as a case beside its green twin; 23 mutants of the test read red. (3) Green on `ae821c7d`'s `status.md` and `decisions.md`, on S351's staged `status.md`, and with the proposed header; each threshold named at its site with DEC-409 (1), DEC-409 (4) or DEC-446 (4). (4) `DEV_MANUAL.md` says what the test holds and not, the manual-paragraph line as a proposal it checks nothing of. (5) The header text is a proposal and a ready patch, `S434_decisions_header.diff`, for the coordinator to land in this commit; no entry touched. (6) Not read by the implementer: the TESTS gate in both builds is the coordinator's commit gate's. Run here: the test under `python3 -I -B` and `-B` (3.12 only; no 3.9 on this machine); `tools/plan_prose_check.py` bare, `--prose`, `--citations`, `--touches`, `--gate`; `test_plan_citations`; `git diff --cached --check`; `S414_index_check.py` and `S385_provenance.py` on a scratch commit; all exit 0. No build, ctest or engine run. `MANUAL.md` checked, no change. Second tier not owed: no `make_move`, generator or search change. The fast suite gains one entry, 109 after S351's.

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

## The record, 2026-12-17 (base `ae821c7d`)

**What was done.** `tests/test_document_size.py`, registered in `tests/CMakeLists.txt` as `test_document_size`
(label `fast`, `python3 -I -B`, the source root as its argument; about 0.06 s, standard library only, no git). A
paragraph in `DEV_MANUAL.md`, after `test_clang_format_script`'s, says what it holds and what not. The lines for
S437's diff and the header of `adocs/decisions.md` are proposals in the hand-back, not in this diff.

**Readings chosen, and why.**
- A dated section of `status.md` is a heading carrying a `YYYY-MM-DD` date. The older form put the date first
  (`## 2026-12-16 22:28: S126 closed`), S432's form puts it after `Last close:`, and Parked's heading carries the
  date of its pruning; so a section is dated by its date, not by its wording, and Parked is named as no close. The
  one dated section must read `## Last close: <date> ...`: a reworded or undated close heading fails as "no close
  section".
- A line of the section is a line of the file as wrapped, from the heading to the line before the next heading of
  its level or higher, the heading and blank lines counted. It is S419's measure (`adocs/data/S419_documents.py`
  `status_stats`, "the newest is 12 lines"), which the owner answered with the ten of DEC-409 (1). S432's section
  reads 9 lines, S351's (the index of the main checkout at 02:30) 10.
- The short form is the heading, then `Tags:`, `Decision:` and `Why:`, once each, in that order and no other field;
  only a `**VOID` banner may stand before `Tags:`, the form the header gives a reversal. A field is a line opening
  at column 0 with a capitalised word and a colon; other lines continue the field above.
- One sentence: each code span read as one capitalised word (round two; round one read it as a lower-case word),
  then a sentence ends at `.`, `!` or `?`, after any closing quote, bracket or emphasis, followed by white space and
  a character that is not a lower-case letter; `e.g.`, `i.e.`, `cf.`, `vs.` and `viz.` end none. No case is special
  to one entry.

**What it reads, entry by entry, on `ae821c7d`** (`.tuning/coord/S434/S434_entry_readings.txt`): 26 entries from
DEC-406 on; 20 read, DEC-406 to DEC-424 and DEC-446, each `Tags,Decision,Why` and one sentence, its `Why:` over one
to three lines; 6 excepted, DEC-440 to DEC-445, each with `Context:`, `Rejected:` and `Consequences:`. Full stops
inside a read `Why:` that end no sentence: DEC-406 (`11.8`, `1.5e-6`), DEC-418 (`0.05`), DEC-424 (`45.99`). Two
oddities, neither red: the `Tags:` of DEC-423, DEC-444, DEC-445 and DEC-446 wrap over two or three lines, read as one
field; DEC-441's `Why:`, excepted, would read two sentences ("(1) The owner's word; ... today. (2) The tool ...").
No entry outside the six breaks the form.

**Reds, each observed on a planted file first** (`.tuning/coord/S434/plant.py`, a scratch root holding the planted
`adocs/status.md` and `adocs/decisions.md`, the test's tree cases run on it; `S434_plants.txt`):
- two close sections (`## 2026-12-16 22:28: S126 closed` added): exit 1, "a dated section that is not the close:
  line 21" and "2 dated sections, at most 1 (DEC-409 (1))";
- eleven lines (S351's ten and one more): exit 1, "the close section at line 12 runs 11 lines, at most 10";
- no close section, the date dropped: exit 1, "no close section: no heading reads `## Last close: <date>`"; the
  heading reworded to `## Newest close:`: exit 1, the same and "a dated section that is not the close: line 12";
- DEC-447 with `Context:`, with `Rejected:`, with `Consequences:`: exit 1 each, "a `<field>:` field, not in the
  short form (DEC-409 (4))";
- DEC-447's `Why:` of two sentences: exit 1, "a `Why:` of 2 sentences"; without `Why:`: exit 1, "fields ['Tags',
  'Decision'], the short form is ['Tags', 'Decision', 'Why']";
- DEC-440's own text renumbered DEC-447: exit 1, its three long fields named; the tree, holding it as DEC-440, and
  S351's status, exit 0.
The same reds are cases inside the test on planted text, each beside its green twin, so the test keeps them. Nine
mutants of the test, run on the tree (`S434_mutants.txt`), are each read red by it: the ten to eleven, one section
to two, DEC-445 out of the exceptions, the exceptions widened to DEC-447, the field rule off, the sentence count
off, Parked counted, the no-close return removed, `Why:` never read.

**Findings.** No document states the fast-test count as a present fact: the counts found (103, 106, 107) are dated
readings. `test_plan_prose`, which the brief named, does not exist; `test_plan_citations` was the model.

## Round two, 2026-12-17 02:47, on the fast check (`.tuning/coord/S434/S434_review.md`)

Each point checked before it was applied; none disputed, one narrowed.
- **P1, a sentence opening with a code span was not counted.** Code spans read as the lower-case word "code". Case
  ``One. `x` two.`` added and read 1 against 2 on round one's code (`S434_r2_red_first.txt`); spans now read "Code".
- **P2, a deeper heading or `---` ended the entry and hid every field below.** Cases with `### Rejected options` and
  `---` before `Rejected:` and `Consequences:` read green on round one's code, red now; an entry ends only at a level
  one or two heading. After DEC-406 the file holds no such line.
- **P3, three rules had no red case**: the heading form, text before `Tags:`, fields once each in order. Each plant
  (single-spaced heading; an unlabelled line before `Tags:`; `Tags:` and `Decision:` swapped; `Why:` twice) is read
  red by round one's code too (`S434_r2_p3_reds_on_r1.txt`) and is now a case.
- **Misspelt headings.** A line opening with `#` that names `DEC` and a number from DEC-406 on must be the exact heading
  (`### DEC-447`, `## DEC 447`, single spaces and a heading with no title each red; on round one's code the first two
  hid their entry and read green). Narrowed to numbers from DEC-406 on, because accept (5) has the test read only those
  entries. The only line of that shape not in the exact form on `ae821c7d` is the header's fenced example `## DEC-001
  YYYY-MM-DD  short title`, number 1, outside the rule; the proposed header writes `DEC-nnn`.
- **Nits:** the not-held list names the length of `Decision:` and an id used twice; "every close writes" gone; the Done
  line reads "more than one sentence"; the `DEV_MANUAL.md` paragraph wraps at 80 as its neighbours.
- **P4 and P5** are in the lines file: the header names where an amendment goes and says "older long form", also as
  `S434_decisions_header.diff`; the S437 hunk rewords the base bullet to "one sentence" with the group-one line, and
  says that is the step's reading of the owner's "one-line".

Mutants of the changed test (`S434_mutants_r2.txt`): 19, each a rule's removal or round one's form of P1, P2 and the
heading rule, all read red. The one survivor of the first run, the "not the close" message off, changed no verdict;
the two-section case now asserts the message names the line, and it is read red.

## Round three, 2026-12-17 02:52, on the delta check (R2-1)

- **R2-1, a heading below DEC-406 or with no id hid the entry after it.** After the first entry from DEC-406 on, every
  `# ` or `## ` line must be the exact heading with an id from DEC-406 on that no earlier entry holds: unused, not
  ascending, since a merge from the second machine may append a lower free id (the coordinator's change to the
  review's code). On round two's code `## DEC-nnn ...`, `## DEC-47 ...`, `## A title` and DEC-446 used twice read
  green; `## dec-447 ...` was already red there, by the case-blind spelling rule, and its case now kills that rule's
  `re.I` removal. A free DEC-430 after DEC-447 reads green (`S434_r3_red_first.txt`).
- `DEV_MANUAL.md` and the docstring say it; "an id used twice" left the not-held list, kept for entries before DEC-406.
- This record's sentence rule corrected above; the header's "stay as written" reads "stay in that form"; the
  `CMakeLists.txt` comment re-wrapped.
- Mutants (`S434_mutants_r3.txt`): 23, all read red. The case-blind spelling rule's removal first survived, `## dec-447`
  being red by the new rule too; a case `### dec-447` after an excepted entry, where only that rule sees it, kills it.
