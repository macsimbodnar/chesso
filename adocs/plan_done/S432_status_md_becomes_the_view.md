id:         S432
goal:       `adocs/status.md` becomes the view `AGENTS.md` describes -- last done, in progress, next, blocked, parked -- with one list of the questions still open to the owner, each once and whole, and its history left to git (the owner, DEC-409 (1))
accepts:    (1) a standard-library script under `adocs/data/` re-derives the open-question list at the step's base commit from `adocs/status.md`'s sections against DEC-406 to DEC-421 and every later decision: a question a decision answers leaves the list with the decision named; the questions S419's inventory found with no recorded outcome (`adocs/data/S419_inventory.md`, section 6) are in it unless a later decision answers one; each is written once and whole in DEC-265's form, why it is needed, what each answer implies and the recommendation; (2) the new `status.md` holds its header, the newest close in a section of at most ten lines, what is in progress, next and blocked, the open questions, the machine notes still in force (the last full `GATE-EXTRA-DONE` with its date and sha among them, where `tools/gate_extra.sh` sends a reader), and Parked with the items still open; the older dated sections and the closed Parked items are dropped, and the file's head names `git log -p -- adocs/status.md` as where they are; (3) the same script lists every `adocs/data/` path, step id, decision id and commit sha the dropped text names that no other tracked file names at the base commit; each is carried into the new file or a step file, or the stamp says why it is not needed; the list is in the step's record; (4) the implementer writes the new file as a proposal in the hand-back and the coordinator lands it, the file being the coordinator's (PLAN); `adocs/data/S414_index_check.py` exits 0; `adocs/data/S358_archive_table.py` `EXCLUDE` reads `status.md` as no record, so no entry of the run directory changes status, shown by the pattern at the commit
touches:    adocs/status.md, adocs/data/, adocs/decisions.md (DEC-446 only, landed by the coordinator), adocs/plan_todo/S434_rules_that_keep_the_documents_small.md (an amendment), adocs/plan_todo/S458_test_ledger_split_into_parts.md (new), adocs/plan_current/S385_provenance_audit_before_the_version.md, adocs/plan_todo/S372_run_record_and_night_queue.md, adocs/plan_todo/S394_tuner_fixture_margins_rederived.md, adocs/plan_todo/S102_outposts_and_space.md, adocs/methods_study.md, adocs/testing_strategy.md (the citations the cut leaves dangling; widened in round two by the coordinator)
excludes:   any other document; the closing routine's rules and the size test, which are S434's; `adocs/plan_done/`; `adocs/decisions.md` except DEC-446, appended in round two; `adocs/audit/`
decisions:  DEC-409, DEC-265, DEC-406, DEC-421, DEC-401
closes:
paused_by:
author:     Opus 5.5 subagent, 2026-12-16, briefed by the coordinator (DEC-185)
done:       2026-12-17 02:11 -- accepts (1) to (4) hold. (1) `adocs/data/S432_status_view.py` at `a68d02b9`, with the new tree read for `status.md` and `decisions.md`: 109 asking blocks, 80 ruled by S419 and 29 here, none unruled, and S419's ruling of the S412 block replaced (L10). S419's section 6 and DEC-406 to DEC-446 were re-read. Items 1 and 2's mop-up half leave on DEC-360 and DEC-365; "later" is read as later than the question, which the coordinator confirmed. Three of the owner's open points (`test_ledger`'s split, the half-limit aim, S124's part A) leave on DEC-446. The list is Q1 to Q4, L1 to L11 and T1 to T5, each once, with every to-do and reversible target held in the file. (2) The new file is as the record describes; Parked had fifteen items dropped and seven cut to one line, each named with what holds it. (3) Four dropped names, all commits, are named by no other tracked file; the record carries them. (4) The coordinator landed the file. `S414_index_check.py` and `S385_provenance.py` exit 0 on a scratch commit. S358's `EXCLUDE` reads `status.md` as no record, and the step's files name no run-directory entry. The plan checks in five modes, `test_plan_citations` and `git diff --cached --check` exit 0. `DEV_MANUAL.md` and `MANUAL.md` were checked and need no change. The subagent ran no build, suite or engine; the landing commit is made only on a green `tools/gate.sh`, which runs TESTS in both builds and the format check on the tree it holds.

## Why

`AGENTS.md` makes `status.md` the first file every session reads and calls it a view. S419 read it at `2f87467`:
2653 lines, 79 dated sections of which the newest is 12 lines and the older ones 2361, a Parked block of 271
lines with 12 of its 23 items struck through, and 80 blocks asking the owner something in 40 sections. The owner
answered every question open on 2026-12-10 (DEC-406 to DEC-421) and ruled that the file becomes the view, one list
of open questions in it (DEC-409 (1)). This step is what remains of the analysis's D2: the list, each question
once.

## Order and price

First of the clean-up's steps: every later brief reads the file it leaves, and S434's size test would be red on
today's. Agent work, a script and a proposed text; no machine. The coordinator lands the file.

## The record, 2026-12-16 (base `a68d02b9`)

**What was done.** `adocs/status.md` is rewritten as the view: 2804 lines and 327210 bytes at `a68d02b9`, 221 lines
and 17108 bytes proposed (276 lines in round one, 189 in round two). The file is handed to the coordinator, who lands it (accept (4)). The script is
`adocs/data/S432_status_view.py`; its output at the base, with the new file read from this step's staged index, is
`adocs/data/S432_status_view.txt`. Text only: no build, no suite, no engine run (the machine was held by S420's runs).

**Accept (1).** The script reads every block of the old file that asks the owner: 109 by its pattern, of which 80
are the blocks S419's own pattern read at `2f874677` and its inventory ruled (section 6), and 29 are ruled here,
26 written after S419's reading and 3 that only the wider pattern catches. Each ruling is open (Q), later (L), the
owner's to do, the coordinator's and his to reverse, answered (the decision named and held to a phrase of its
text), or asks nothing (the reason given); a block with no ruling or two is refused. S419's section 6 is re-read
item by item and every decision from DEC-406 on has a row. The list, in DEC-265's form, is the new file's "Open
questions for the owner": Q1 to Q4 open now, L1 to L11 later on their triggers, the owner's to-dos T1 to T5,
and a paragraph naming DEC-422, DEC-423 and DEC-442 to DEC-446 and the `trap -p` correction as the coordinator's.
- *A reading of "a later decision":* two items of S419's section 6 have a recorded answer that S419 did not read,
  each in a decision later than the question though earlier than DEC-406: item 1, the early reading of S267's gate
  asked on 2026-11-11, is DEC-360 ("Asked on 2026-11-11, the owner answered on 2026-11-12" that the coordinator
  should pick); item 2's first half, whether mop-up ships, is DEC-365 (asked on 2026-11-13, delegated on
  2026-12-01, kept at zero; DEC-381 reopened it and S369 shipped mop-up). Both leave the list with the decision
  named. Item 2's second half, the replay of part A (DEC-363), had none and was Q7 in the first round.
  The reading is "later than the question", not "later than S419's reading"; the coordinator confirmed it.
- *Round two, 2026-12-16:* the first round's Q5 (`test_ledger`'s time on the MacBook), Q6 (a half-limit margin
  rule) and Q7 (part A's replay) are ruled by DEC-446 (1) to (3), taken by the coordinator under the owner's
  delegation and drafted in this diff; the script holds each to a phrase of DEC-446 as the new tree has it.
  DEC-446 (4) keeps DEC-440 to DEC-445 in the long form, and S434's amendment of 2026-12-16 says what that means
  for its accept (2). S458 is filed by (1); before it was written `tests/test_ledger.py` was read (its section
  "Where the time goes" holds the reading, a count of call sites, nothing timed).
- *Questions of the old file that leave the list, and what answered them:* S403's two questions of 2026-12-10
  and the ids taken on the Mac (DEC-440); R7 and R11 (DEC-441); the drift pin (DEC-424, with L4 for the second
  look); the trap advice on bash 3.2 (the coordinator's ruling of 2026-12-11, `DEV_MANUAL.md` corrected); the
  80 blocks S419 ruled, by DEC-406 to DEC-421 and the earlier decisions its section 6 names.

**Accept (2).** The new file holds its header, which names `git log -p -- adocs/status.md` and
`git show a68d02b9:adocs/status.md`; "Last close", S432's own, written as of its landing with S126 in one line
and a marked place for S420's close, which lands before it; In progress;
Next; Blocked; the open questions; the machine notes in force, the last full `GATE-EXTRA-DONE` among them
(`GATE-EXTRA-DONE 6 stages 2947 s`, 2026-12-11, S126's landing tree, committed as `d011b158`, as S126's step file
records it), in a bullet of its own as `DEV_MANUAL.md` says and labelled "the Watching line" as
`adocs/testing_strategy.md` calls it, and the Blunder warning of 2026-12-01, which no other tracked file holds
(round three); and Parked. The 94 dated sections are dropped.

**Parked, pruned item by item.** Kept whole, byte for byte: the full mutation pass (2026-09-22, which S388 cites;
no step or decision has run it). Cut to one line in round two, each naming what holds it:
- the enrichment pass: DEC-184 (7) rules it as filler;
- DEC-033's item: DEC-081 supersedes the conclusion and DEC-033 holds the measurement (160 moves, 24.1 %, 95);
- S013's SPRT: its step file holds the reading (96 % LLR, +129.2 +/- 33.8, 183 games); the warning stays;
- measurement capacity: S105's step file holds the regime and the x1.67, the book question is closed (DEC-182,
  DEC-189, DEC-190), S347 priced the options, DEC-377 (4) queues runs for the night, and money or hardware is L3;
- the bounds: a rule, DEC-063, with S068's two runs in it;
- S001 to S016: the retro-stamp is DEC-001's adoption and DEC-027's move; the one-line warning stays;
- NNUE and S029: DEC-384 and DEC-378 hold it; the line says where S029 sits.
None is dropped whole in round two: each still carries a warning or a pointer that the decision alone does not
give a reader of the status. Dropped in round one, each closed by:
- S132's question: DEC-229. pixello's test sounds: DEC-207. S195's three findings: DEC-184. Calibrating the
  harness on the workstation: S198. The three lows of the 2026-09-04 audit: DEC-181. The two copies of the
  completion gate: DEC-184 and S214. `RFP_MIN_PLY`'s minimum: S142 and S148. The three questions of 2026-08-20:
  DEC-184, S085, S184. The 2026-08-16 plan-review findings: the 2026-09-04 plan review (DEC-062). The corpus:
  DEC-183. The `info` line's golden: DEC-184, S213. The tuner's last `--only` group: DEC-184, S214. These twelve
  were struck through in the file.
- The handover to the MacBook of 2026-08-23: discharged on 2026-08-27 by S167 and S024's runs there, as its own
  first line says; the rule it was kept to explain, that time-based figures stay with the machine that made them,
  is DEC-049's.
- The gitignored-evidence exposure: S024's share by DEC-111, the corpus by DEC-183, the fit scripts by S192.
- S015's quiescence SEE pruning, never re-measured: S022 re-measured it (done 2026-09-30).

**Accept (3).** The script's part 2: the cut drops 120 data names, 167 step ids, 106 decision ids and 67 commits
the old file named (round two; round one read 119, 147, 96 and 64 against the longer first draft); of them, 4 are named by no other tracked text file at the base, all commits, carried here:
`18481a4f` (2026-12-11, S374's close and S126's boundary readings, where the MacBook's commit was merged),
`5489c25` (2026-11-06, the handover whose `status.md` holds the entries before 2026-11-06, among them S125's
stopping-bias reading, which the data index's row for `S125_stopping_bias.py` now cites by it), `77ecb6f`
(2026-08-23, S166, the branch's end as the handover to the MacBook saw it) and `eed6817` (2026-11-12, the ledger
after S124's H0). Each stays in `git log` with its message, and the text that named it in
`git show a68d02b9:adocs/status.md`.

**Accept (4).** The file is a proposal in the hand-back; `adocs/data/S414_index_check.py` and
`adocs/data/S385_provenance.py` read a scratch commit of the staged tree; `adocs/data/S358_archive_table.py`'s
`EXCLUDE` holds `^adocs/(plan|status|decisions)\.md$`, so the archive table reads `status.md` as no record at
the commit, and no entry of the run directory changes status by the cut. The step's other new files name no
entry of the run directory (`S419_disk.py --check`).

**Readers of `adocs/status.md`, and what each needs.**
- `tools/gate_extra.sh` (a comment) and `DEV_MANUAL.md`: the last `GATE-EXTRA-DONE`'s date and sha, in a bullet
  of its own. Kept. `AGENTS.md`'s TESTS rule, which has the weekly run noted in the file, and
  `adocs/testing_strategy.md`'s Watching line: the same bullet.
- `tools/plan_prose_check.py --citations` reads it as the target of a step file's phrase citation (a quoted
  phrase after the file's name) and notes a phrase it does not hold; ungated. With the new file it notes nothing
  for any step file (the step's checks); S388 quotes "Parked", which the new file holds. No test reads its text:
  `tests/test_audit_fastchess_candidate.sh` writes a file of that name in its own sandbox.
- Scripts that read it at a commit they name (`S419_documents.py`, `S419_questions.py`, the comment study's
  `deps_scan.py`): unaffected. The comment study's `benefit_incidents.py` reads the working tree's file for
  four quotes (B84, B103, E07, E08); none was in the file at the base, so the cut changes nothing for it.
- `adocs/data/README.md`'s row for `S125_stopping_bias.py` cited a reading the file no longer held at the base;
  it now names `5489c25`.
- Citations the cut left dangling, fixed in round two (`touches:` widened): S385's step file (the sections of
  2026-12-03), S372's (two, 2026-12-02 18:01), S394's (2026-12-01 02:30, S102's phase-1 fast check) and S102's
  (the index debt) now cite `git show a68d02b9:adocs/status.md` with the section; `adocs/methods_study.md`'s three
  do the same with the sections of 2026-12-01 18:25 and 19:40; `adocs/testing_strategy.md`'s two are put in the
  past (the calibration "until S198 closed it", the anchors "from 2026-08-23"), and its Watching line resolves. Records that cite a dated section and
  are not edited: `adocs/decisions.md` (53 lines, append-only), 77 files of `adocs/plan_done/` (history), and the
  data files that do (`S124_partB_segments.txt`, `S358_removal_candidates.txt`, comments of the SPRT scripts);
  the new file's head sends each to `git log -p`.

**Round three, 2026-12-17, after the coordinator's fast check (16 points, each checked against its source).**
- Q4 rested on the reading of 2026-09-07 that 22 and 23 format the tree alike; DEC-440 (5) and S403's R9 read
  23.1.7 refusing `tt_cluster_t`'s three lines in `src/data_structures.hpp` since 2026-12-10. Its why, (b) and (c)
  are rewritten on that; (a) stays recommended. The same stale sentence in `.moltke.local.md` is machine-local and
  not edited here; a replacement is drafted for the coordinator.
- DEC-446 (1) and (2) are re-worded on the coordinator's rulings: the split is owed only if the MacBook, on a tree
  holding S420, still reads `test_ledger` above nine tenths of its limit, and that is the one trigger for any test.
  S458's goal and accepts follow: accept (1) is that MacBook reading with its power source, and the parts replace
  the `test_ledger` entry. The workstation's 10.21 and 8.55 s are context only.
- Machine notes: the Blunder warning (closed stdin) is carried. The to-dos are T1 to T5 and the script holds every
  `todo` and `reverse` target in the new file; a planted copy without T4, and one without the `trap -p` sentence,
  are refused with exit 2.
- S419 ruled the S412 block (whether the perft sources' terms are adequate) by DEC-411 to DEC-413, none of which
  rules them, and S412's excludes leave it the owner's: carried as L10, asked with S385's item (6) before the cut.
  S392's transition decision, recorded with his word, is L11.
- Q1: the plan written on DEC-392 (1) is DEC-394, the coordinator's, so it is cited as that. The disk question
  concerns S126's whole run folder, 3517690263 bytes by `du -sb` on 2026-12-17 (its `close/density/` 1100230092,
  the fit's outputs, DEC-444 (5); its `l2/corpus/` 689181498), held only by `S358_hold.tsv`'s `s126` row while
  S457 is open; S083's 493831292-byte corpus is held by DEC-372 (4) and stays (corrected in round four). Q3 (a)
  names the renumbering at a merge. The reversible paragraph says DEC-419 ratified DEC-398 to DEC-404 only.
- `excludes:` named `adocs/decisions.md` beside DEC-446's addition; it now excepts DEC-446.
- Point 15, S434's accept (2), is left as written, as the coordinator ruled; its amendment carries the reading.
- Disagreement with the fast check: none on substance. Point 7's count is eleven edits outside `status.md`: eight
  citations name `a68d02b9`, two in `adocs/testing_strategy.md` are put in the past tense, and the data index's
  S125 row names `5489c25`.

**Round four, 2026-12-17, after the fast check's second round (A to G, each checked against its source; no
disagreement).** DEC-446 (2) and its Why are re-worded so that nine tenths of the limit is the stated bar and the
Why claims no earlier ruling sets it; the script's row and `status.md` follow. Q1's disk sentence is corrected as
above. S403's item (15) is drafted against S420's staged text, to land after S420's (13), in a separate diff for
the coordinator. The reversible paragraph names only unratified rulings; L10 drops the clause that judged the
counts' status and gives 56 of 63. The landing command writes the script's output under `.tuning/` first.
