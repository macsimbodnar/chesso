id:         S344
goal:       every open step file says what the decisions since it was written made of it, so an implementer briefed from the file builds to the plan in force
accepts:    (1) a dated amendment section in each of S267 (DEC-360, DEC-366: its place, the gauntlet and the 32+0.32 reading beside the drift point, what completes it), S126 and S133 (DEC-349 (5) and (6): the corpus and the held-out set they read; DEC-367: S126's place and research pass), S266 (its phase 1 was built on a tree that does not exist; `paused_by:` or a move back to `plan_todo/`, whichever the plan directories' rule requires, and DEC-367's condition), S102 (its screen waits on DEC-366 and DEC-367) and S152 (what DEC-366's reading leaves it); no accepts line is rewritten in place, the amendment states what replaces what; (2) S025 and S265 either carry an Open entry or `plan.md`'s rule "every pending step file appears as an Open entry" states their exemption as reserve files; (3) `plan_current/` holds only steps that are in progress or paused with `paused_by:` set; (4) `test_plan_citations`, `test_plan_touches` and `tools/plan_prose_check.py` green
touches:    adocs/plan_todo/, adocs/plan_current/, adocs/plan.md
excludes:   any change to what a step measures or accepts beyond what a recorded decision already made; anything under `adocs/plan_done/`
decisions:  DEC-349, DEC-360, DEC-366, DEC-367, DEC-259, DEC-171, DEC-265, DEC-368, DEC-369, DEC-370, DEC-371, DEC-372, DEC-373, DEC-374
closes:     2026-12-01_plan_adversarial-F11
blocks:
paused_by:
author:     Opus 5.5 subagent, briefed by the coordinator, 2026-12-01
done:       2026-12-01 -- (1) fifteen pending files amended with a dated section each, `decisions:` extended, no accepts line rewritten and nothing deleted (S025, S029, S030, S032, S102, S127, S129, S133, S152, S265, S266, S311, S312, S313, S346); the other ten checked and listed with their reasons; S267's clause moot, the file in plan_done; S126's amendment ready to paste at .tuning/coord/S344/S126_amendment.md, the file being another agent's; (2) both options with exact sentences at .tuning/coord/S344/plan_sentences.md, A recommended, plan.md the coordinator's; (3) plan_current holds S126 alone, in progress; (4) plan_prose_check --citations, --touches, --prose, --gate and --params flag nothing new from the worktree, the one --prose flag on S152's unchanged accepts predating this step, test_plan_citations.py OK; six findings for the coordinator, five of them ruled by DEC-374; fast check one medium and six lows, all fixed (DEC-374 cited by item in S152, S102, S133, S266, S346; S152's R and h; S029's C1, C2, C4 restated whole; S133's section; S266's base; the S126 scratch restored in the decisions' words; plan_sentences' reason corrected), and a seventh finding, S129 under DEC-368, reported unruled; checks re-run after the fixes: --citations, --touches, --gate 0 flagged, --prose only the pre-existing S152 flag; DEV_MANUAL.md and MANUAL.md checked, no command, flag, default or output changed; nothing built, run, played or fetched

## Why

`2026-12-01_plan_adversarial-F11`: S267's accepts place it "after S133 and before S126" and exclude "any rating
run"; S126 and S133 name the corpus DEC-349 retired; S266 sits in `plan_current/` built on a tree that was never
landed, with no `paused_by:`; S025 and S265 are pending files in no Open entry. An implementer is briefed from the
step file (AGENTS), so a stale file is a wrong brief. Filler under DEC-171: documents only.

## Shape

One Opus subagent, agent-only, documents only. The coordinator has already put a dated pointer to DEC-366 in S267
and to DEC-367 in S126, so the two steps that start first are not briefed stale; this step does the amendments in
full.

## 2026-12-01: what was done (the implementer)

Documents only, in the worktree `../chesso-s344` at `41d5c3b`: fifteen step files under `adocs/plan_todo/` amended,
this file, and two scratch files for the coordinator under `.tuning/coord/S344/`. Nothing built, run, played or
fetched; every command ran under `nice -n 19` while a run held the machine. Read against today's tree, not this
morning's: S267 had closed, S102 and S266 were back in `plan_todo/`, S126 was in progress, DEC-369 to DEC-373 and
S343's and S347's records had landed.

### Accept (1): every pending file, read whole against the decisions since its last amendment

Each amended file takes one dated section, "Amended 2026-12-01, DEC-...: ...", placed where that file keeps its
amendments (after the header, after a leading amendment section, or at the end), saying which clause no longer holds
as written and what holds instead, and its `decisions:` line is extended. No `accepts:` line is rewritten, no earlier
text is deleted, and no step's meaning moves beyond what a recorded decision made.

| file | decisions added | what the section says |
|---|---|---|
| S152 | DEC-366, DEC-369, DEC-370, DEC-371, DEC-372, DEC-374 | still the claim; behind S126 on the refit engine at both controls (DEC-372 (3)); DEC-370's six-anchor rule for any gauntlet until the owner rules; the Stash v21.0 question restated whole in DEC-265's form; R and h as DEC-369 (1) has them for S267, not yet ruled for S152; the list's fetch until S355; S347's price 10.1 / 13.6 / 31.6 h |
| S127 | DEC-295, DEC-367, DEC-368, DEC-371, DEC-372 | behind S126, then behind S152 while the network is parked or behind the first shipped net once it is opened, earlier when the machine would idle; verified by SPRT at the harness and at 32+0.32 (DEC-368); of the six steps named as adding axes only S099's correction is in the tree; the table-size census (DEC-295); what S126 moves under it |
| S133 | DEC-349, DEC-366, DEC-367, DEC-372, DEC-373, DEC-374 | reserve (DEC-372 (1)); a corpus S331's `datagen` wrote and its own held-out set, not S082's (DEC-349 (5), (6), DEC-367); DEC-259's screen before the match; after S126, a second refit if it lands; the mirror clause discharged by the trace |
| S266 | DEC-364, DEC-366, DEC-367, DEC-371, DEC-372, DEC-373, DEC-374 | reserve, moved back with S267's record; what exists, looked at: phase 0 committed in `260edde`, the draft and diff under `.tuning/coord/S266/`, **no phase 1 anywhere** (no branch, worktree, diff or commit, searched across all refs); DEC-352's base and S124's cells never landed; what a return re-reads |
| S102 | DEC-349, DEC-352, DEC-361, DEC-364, DEC-366, DEC-367, DEC-371, DEC-372, DEC-373, DEC-374 | phase 1 landed at `c41996f`, the accepts unmet; the screen and SPRT reserve (DEC-372 (1)); S126 freezes the 24 at zero (DEC-371 (2)), replacing the landing section's "the refit may fit them"; what a return re-reads |
| S029 | DEC-041, DEC-054, DEC-179, DEC-342, DEC-366, DEC-372 | still parked, and nothing in it reads as un-parked; what DEC-372 settled by changing nothing; C1, C2 and C4 restated whole in DEC-265's form from the proposal's section 7; C6n asked only at un-parking |
| S025, S265 | DEC-273, DEC-368 | reserve since S023's verdict 1 read H0 on 2026-10-15 and was reverted; DEC-273's conditions replace "if S023 is kept"; capture history is not in the tree; no decision returns them; DEC-368 if they ever play |
| S032, S030 | DEC-266 | "measured here" and the resolution clause read by DEC-266's method under 2 %; each competes with S345's findings and sits behind it |
| S129 | DEC-143, DEC-365, DEC-368 | the feasibility check is S345's accepts (1), kept or retired on its answer; DEC-365 adds a use and no figure; adjudication off owes DEC-143's A/A |
| S311, S312, S313 | DEC-341, DEC-342 (and DEC-343, DEC-348 in the first two) | parked by the owner and unstarted; the day's work removed; the S101 pause-check clauses lapsed with S101's H1; DEC-348 while parked |
| S346 | DEC-369, DEC-370, DEC-371, DEC-372, DEC-374 | the reading as it fell, six anchors; which entries are priced under (a); what S347 already wrote into `plan.md`'s cost section, so it is not done twice; DEC-371's price for S126 beside S347's |

Named in this step's accepts and not amended in the tree:
- **S267** is in `plan_done/` since `5db74d7` and is never edited there (AGENTS, "The plan"), so that clause of accept
  (1) is moot: S267 completed under the coordinator's pointer to DEC-366 and DEC-369's amendment.
- **S126** is being written by another agent in `../chesso-s126b`, so it is not edited here. Its amendment -- the
  accepts as DEC-371 and DEC-373 leave them, clause by clause, from the research pass's draft -- is ready to paste
  in `.tuning/coord/S344/S126_amendment.md`, with the `decisions:` line and the `touches:` widening DEC-371's
  consequences name. Pasted into a copy of the file at `41d5c3b` it flags nothing in `--citations`, `--touches` or
  `--prose`.

Not amended, each needing nothing:
- **S345**: written at `3c91ba6` beside DEC-364 to DEC-368; nothing in DEC-369 to DEC-373 touches what it reads,
  profiles or ranks.
- **S348, S350, S351, S353, S354, S356**: fillers written the same night; no later decision touches the SAN parser,
  the gate, `position`, FEN loading, UCI tokenising or `fastchess.sh`'s identity check.
- **S355**: cites DEC-369 (2) already, and its accepts are what DEC-369's consequences hand it; DEC-370 changes the
  hand sweep after a void, which its `excludes:` (the solver) keeps out.
- **S357**: checked against DEC-371, DEC-372 and DEC-373; nothing false. Its Why's "DEC-371 (8) and its amendments"
  is DEC-373 (2), which drops the 397 capped games from S126's training copy and leaves the recorded corpus that
  accept (2) counts as it is; its claim about the loop still holds at `41d5c3b` (`tools/datagen.cpp` `play_games`
  reads `terminal_result()` at the top of each ply and never after the cap's last move).
- **S358**: checked against DEC-371, DEC-372 and DEC-373; one loose citation reported to the coordinator rather than
  amended (`excludes:` gives DEC-372 (4) as holding "the corpora's own retention", while DEC-372 (4) says corpora
  stay small until a first net's verdict and asks for a second disk then); the exclusion itself is the step's own
  scope.

### Accept (2): S025 and S265

Not this step's to rule, and `plan.md` is the coordinator's. Both options are written out with their exact sentences
in `.tuning/coord/S344/plan_sentences.md`, in DEC-265's form: (A) two Open entries marked reserve, as S102's screen,
S266 and S133 carry; (B) the rule names them as an exemption. Recommended: A, which keeps the rule without
exceptions and uses the form DEC-372 (1) already gave the other three reserve files. No other pending file lacks an
Open entry, and every Open entry names an existing file (25 and 25).

### Accept (3)

`adocs/plan_current/` holds one file, S126, in progress: `author:` set, its research pass and phase 1 landed
(`7940af7`, `f7c703f`), phase 2 being written; not paused, so no `paused_by:`. S266 and S102 left it with S267's
record (`5db74d7`).

### Accept (4): the checks

From the worktree's root, after the edits, each under `nice -n 19`:
- `tools/plan_prose_check.py --citations`, its default set (the 27 pending files, this one included): 0 flagged;
  over the amended files named alone, 0 flagged.
- `--touches`, default set and amended files: 0 flagged.
- `--prose`, default set (`plan.md`): 0 flagged. Run over the amended step files named explicitly, it flags one
  sentence, S152's header, from wording in its unchanged `accepts:` that the mode's pending-tense rule matches; the
  same run over the files as they stand at `41d5c3b` flags the same sentence, so it is not new. A
  sentence of S152's amendment that tripped the same rule was reworded before the run recorded here.
- `--gate`: the two copies agree. `--params`, default set: exit 0, nothing printed. Over the amended files alone it
  prints only STALE lines, for phrase rules whose sentences live in `MANUAL.md` and `specs.md` outside that set.
- `tests/test_plan_citations.py`, the checker's planted cases: 20 tests, OK.
- S126's amendment pasted into a copy of the file at `41d5c3b`: `--citations`, `--touches`, `--prose` 0 flagged.
- `ctest --test-dir /home/max/ws/chesso/build -R 'test_plan_(citations|touches)$'`: 2 of 2 passed. That build's
  source directory is the main checkout at `41d5c3b`, so it proves the base green and nothing about these edits;
  the checker runs above, from this worktree, are this step's proof.

### Findings for the coordinator, not fixed here

Gaps, not stale sentences; each needs a decision, and decisions are not this step's.
1. **S152's engine on S126's H0.** DEC-372 (3) orders "S152's claim on the refit engine". On S126's H0 or no verdict
   nothing lands (DEC-371 (10)); no decision says whether S152 then follows at once on the unchanged engine, the one
   S267 read, or waits. It matters only on that branch.
2. **S266's and S102's bases interlock in the reserve.** DEC-352 builds S266's phase 1 "on S102's landed tree" and
   screens it after S102's; S102's screen is reserve (DEC-372 (1)), so S266 cannot be started as ruled while S102's
   screen stays there. A decision returning S266 alone has to say what it is built on and whether S102's screen
   comes first.
3. **Which training rows a returned tail screen reads.** S102's draft, DEC-351 and DEC-352 name S122's `corpus.tsv`;
   S126 trains on a copy filtered by DEC-373 (2), 406 games out. No decision says which a later screen of S102, S266
   or S133 uses, nor whether S133 uses S122's corpus at all (DEC-367 says "the corpus DEC-349 names", which is any
   corpus S331's `datagen` wrote).
4. **S358's citation.** Its `excludes:` names "the corpora's own retention, which DEC-372 (4) holds until a first
   net's verdict"; DEC-372 (4) says corpora "stay small until a first net's verdict" and asks for a second disk then,
   and says nothing on keeping the existing ones. The exclusion is the step's own scope; only the citation is loose.
5. **S133's accepts against DEC-259, for a second reading.** The accepts say "an SPRT verdict, recorded whatever it
   is"; DEC-259 (a) says a term failing the offline screen "is recorded with its figures and plays no match" and
   names S133 a family of one. The amendment reads the first within the second. Quoted here because the accepts were
   never re-worded when DEC-259 entered `decisions:` on 2026-10-08.
6. **Two prices for S126 in the record.** DEC-371 prices it on S083's record at 7.4 / 21 / 89 machine-hours with the
   corpus kept; S347's table priced it from the ledger's class means at 3.7 / 25.4 / 35.7 h. S346's accepts (2) asks
   for the first kind; S346's amendment shows both.

Seen and not a finding: `plan.md`'s Open preamble says S025 and S265 carry no Open entry "until S344 rules on them";
this step proposes and does not rule, and accept (2)'s scratch file is the proposal.

## 2026-12-01: the fast check, and what changed (the implementer)

The coordinator's fast check over the staged diff: structure clean, one medium and six lows. Meanwhile the
coordinator recorded DEC-374, ruling findings 1, 2, 3, 5 and 6 above: (1) on S126's H0 or no verdict S152 runs next
on the engine at HEAD, after S126's own 32+0.32 estimate; (2) S266 stays as DEC-352 left it, and a decision
returning it names its base tree and whether S102's screen is played first; (3) a tail screen returned from the
reserve trains on the rows the shipped constants were last fitted on, S126's filtered corpus if the refit landed and
S122's `corpus.tsv` if not, and reads the fixed validation set in both cases; (4) S133's accepts are read under
DEC-259 (a); (5) S126's price is DEC-371's. Finding 4, S358's citation, is not in DEC-374. Each item was checked
against the decision's text before the change.

- **Medium: amendments still called unruled what DEC-374 rules.** S152's sentence on the engine after S126's H0 now
  points to DEC-374 (1); S102's, S133's and S266's sentences on the training rows to DEC-374 (3); S266's base and
  order to DEC-374 (2); S133's reading of its accepts to DEC-374 (4); S346's two prices now say DEC-371's stands,
  by DEC-374 (5). DEC-374 is added to the `decisions:` lines of S152, S102, S133, S266 and S346.
- **Low 1, S152's R and h.** "No decision applies DEC-369 or DEC-366 (2) to this step" contradicted the anchors
  paragraph: DEC-372 (6) carries DEC-370's rule to any gauntlet and DEC-370 (1) and (2) read R and h as DEC-369 (1)
  has them. The paragraph now says so, and that no decision applies DEC-366 (2)'s two qualifiers.
- **Low 2, S029's restatements.** C1 (c)'s cost no longer names S127's lane, which DEC-372 (3) put behind the first
  shipped net once the network opens, with a note saying so. C1, C2 and C4 are restated whole from the proposal's
  section 7 at `41d5c3b`: each option's changes, costs, risks and what it leaves unmeasured, and each
  recommendation's reason.
- **Low 3, S133.** The forecast quoted is section 6's, not section 1's.
- **Low 4, S266.** "S102's landed tree in DEC-352's sense, the family past its verdict" attributed to DEC-352 what it
  does not say. The research pass's own count, `PARAM_COUNT` 1214 to 1218 on S102's landed tree, matches the
  zero-weight tree at `c41996f`; the phrase predates DEC-367's split of S102's landing, and only "the screen after
  S102's" needs S102's screen. The paragraph now says that, and that DEC-374 (2) leaves the base to the decision that
  returns S266.
- **Low 5, the S126 scratch amendment.** Restored in the decisions' words: DEC-371 (10)'s adjudication readings
  (`S124_adjudication.py` against part A's baseline; on H1, S083's Stockfish check of every adjudicated decisive
  game); (9)'s "the SPRT playing the staged tree and the owner ruling only on H1; inside DEC-299's guard the ceilings
  and budgets the script answers are applied"; (5)'s stop on a near-collinear pair moved apart at flat gain, after the
  fit and no longer turned into a check before it; DEC-373's order, the filter and its digests before the guard games
  are read. "S082's and S083's are history (DEC-349 (6))" now says what each item covers: (6) names S082's views,
  and (5) leaves S083's corpus out. DEC-374 (1) and (5) are cited where the order and the price are named, and
  DEC-374 is added to the proposed `decisions:` line.
- **Low 6, `plan_sentences.md`.** Option A's reason credited DEC-372 (1) with keeping the three reserve entries in
  the Open list; DEC-372 (1) moves them out of the open order, and the reserve-marked entries are `plan.md`'s own
  form. Corrected for the record, with a dated note; option A is already applied.
- **Low 7, S129 and DEC-368.** DEC-368's text gives the 32+0.32 estimate to "a search feature whose SPRT reads H0 or
  no verdict"; S129 probes in the search, but DEC-368 neither defines a search feature nor names tablebases, and
  says nothing of adjudication, which S129's SPRT must turn off. The text does not settle whether the estimate is
  owed or how it plays, so S129's amendment says that and adds DEC-368 to `decisions:`, and this step reports it
  (finding 7 below) without deciding it.

7. **Found by the fast check: S129 and DEC-368.** Whether a tablebase step whose SPRT reads H0 takes DEC-368's
   32+0.32 estimate, and whether that estimate plays with adjudication off as the step's own SPRT does, is not ruled.

Re-run after the changes, from the worktree root under `nice -n 19`: `--citations` and `--touches`, default set and
changed files, 0 flagged; `--prose`, default set 0 flagged, and over the changed files only the S152 header flag
that predates this step; `--gate` agrees. `--params` was not re-run, as the coordinator asked; the changes add no
parameter value.
