id:         S346
goal:       `plan.md`'s cost section and its "Where chesso stands" say what the record says on the day S267 is read, for the entries still open and no others
accepts:    (1) "Where chesso stands" is rewritten from S267's reading (the drift point, the 32+0.32 reading, the gauntlet with its per-anchor line and DEC-366 (2)'s two qualifiers), the ledger's verdicts since `1680439` and DEC-366's outcome as it fell; the 2026-10-08 text goes, `git` keeps it; (2) the cost table prices only the open entries, each from the ledger's own class means as `tools/ledger.py` prints them, with S126 priced on S083's record (its own SPRT and the three verdicts its paste needed, 20 h 17 m) and the reading's outcome deciding which tail entries are priced at all; (3) every figure typed there names the script or the ledger row that re-derives it (DEC-136), and anything that cannot be scripted is said to be an estimate; (4) `2026-09-04_plan_review-F03` and `-F04`'s class is named in the section as a recurrence, with what will stop the next one: a line in the verdict commit's checklist or a test, proposed
touches:    adocs/plan.md, adocs/status.md
excludes:   the calendar and capacity half, which is S347's; any change to the ledger's rows
decisions:  DEC-136, DEC-220, DEC-258, DEC-366, DEC-367, DEC-369, DEC-370, DEC-371, DEC-372, DEC-374
closes:     2026-12-01_plan_adversarial-F10
blocks:
paused_by:
author:     Opus 5.5 subagent, briefed by the coordinator, 2026-12-01
done:       2026-12-01 -- accepts (1)-(4) hold; documents only, the step completes at landing. (1) "Where chesso stands, 2026-12-01" rewritten whole from S267's record: drift +334.88 +/- 18.89 against 232, 32+0.32 nElo 498.45 +/- 15.23 (1.055 +/- 0.047), R 3043.08, h 29.78, spread 71.1 over six anchors with the per-anchor line and DEC-366 (2)'s 3034.4 +/- 45.4 and 3042.77, each with its file; S240's 2766 named as another anchor set, the four shared anchors +286.4 as arithmetic; 35 ledger verdicts since 1680439 as point estimates (DEC-063); outcome (a) and DEC-372; no sentence says the mark is met; (2) the cost table prices only the open entries, S126 at DEC-371's 7.4 / 21 / 89 h with S083's 20 h 17 m quoted from the ledger rows, the machine's order 34.3 / 57.3 / 148.2 h, 3 verdicts, up to 9; the reserve as reserve, the parked not priced; (3) each figure names its ledger row, script or file, the rest marked estimates; (4) F03, F04 and F10's class named as a recurrence, with a fourth `tools/gate.sh` rule proposed as a new step (S359 at the coordinator's filing), not built, stating what it must build -- `tools/ledger.py --rev`, a start in DEC-140's form, its cases' `python3` and copies in the gate test's sandbox -- and that it covers the ledger-moved figures only. Fast check: two mediums and two lows, each verified then fixed; by the coordinator's ruling (DEC-375 at landing) "What the gap needs" is retired whole, one sentence in the standing says so, "How this plan was made"'s dangling "the table above" fixed; the pins correction (1.48 / 1.21 like for like) and the rest of DEC-375's arithmetic in `.tuning/coord/S346/dec375_arithmetic.md`, untracked; S347's "S346 re-derives the rest" dropped on the coordinator's authority, its other sentences verbatim. The ledger block equals `tools/ledger.py`'s output; the formula table agrees with `adocs/testing_strategy.md` 1.1. `tools/plan_prose_check.py` --prose, --citations, --touches 0 flagged, --gate agrees, as at 41d5c3b; DEV_MANUAL.md and MANUAL.md checked, no change; nothing built, played or fetched

## Why

`2026-12-01_plan_adversarial-F10`: DEC-136 re-derives both sections at every verdict; the cost paragraph was last
touched on 2026-10-08, still prices the whole plan's 19 to 27 verdicts and implies class means the generated
paragraph below it no longer prints; "Where chesso stands" is headed stale and lands "near 2900, about 100 short"
from a table that priced the evaluation block at +48 to +61 where the ledger records +150.53 of point estimates and
a +116.07 refit it did not price. It waits on S267 because the reading is what the standing is.

## Amended 2026-12-01, DEC-370 and DEC-372: the reading as it fell, and what S347 already wrote

Written by S344 (`2026-12-01_plan_adversarial-F11`). No `accepts:` line is rewritten. S267 was read on 2026-12-01
and closed; this step is unpaused by that close (DEC-372's consequences).

- **Accepts (1), the reading.** DEC-366 (3)'s outcome fell as (a), applied by DEC-372. The gauntlet is a six-anchor
  reading (DEC-370 (2)): R 3043.08, h 29.78, spread 71.1, with Stash v21.0's games removed, and the record says six
  anchors wherever R appears. It is a dated reading and not the claim, which stays S152's (DEC-366, DEC-369 (6)).
  The per-anchor line and DEC-366 (2)'s two qualifiers -- the fitted line, 3034.4 +/- 45.4 at 3000, and the mean
  3042.77 over the anchors within 200 of the mark -- are in `adocs/data/S267_gauntlet_reading.txt`; the drift point
  and the 32+0.32 reading are in S267's record. `plan.md`'s section already opens with the coordinator's dated
  pointer to them, which this rewrite replaces with the section itself.
- **Accepts (2), which entries are priced.** Under (a), DEC-372 (1) moved S102's screen, S266 and S133 to the
  reserve, each returning only by a decision, and DEC-372 (3) set the machine's order: S126, S152, S127. Those, the
  fillers and the documents are the open entries priced; the reserve three are priced, if at all, as reserve.
- **What S347 already wrote** into `plan.md`'s cost section, from its record's section (4): the sentences after
  "never a schedule" in the paragraph that opens with the verdict count, which restate the old "14 to 18 days at 18
  hours a day" at the record's rates; the paragraph pricing the machine order after S267 at 30.6 / 61.8 / 94.9
  machine-hours with its days, which ends by leaving the rest of the section to this step; and S267's hours in the
  table's gate and D rows.
  Those are the calendar half `excludes:` leaves to S347; this step re-derives the rest -- the table's rows and the
  verdict count -- and does not write those sentences again.
- **S126's price on S083's record** is DEC-371's: 7.4 / 21 / 89 machine-hours with the corpus kept, 28 / 42 / 110
  regenerated. S347's table priced S126 at 3.7 / 25.4 / 35.7 h from the ledger's class means, before the design was
  fixed, and quotes DEC-371's beside it. DEC-374 (5) rules that DEC-371's price stands and that this step states it
  when it re-derives the cost section.

## 2026-12-01: what was done (the implementer)

Documents only, in `../chesso-s346` at `41d5c3b` with S344's amendment of this file applied first, and the two lines
the main tree's copy gained after it (DEC-374 in `decisions:`, the sentence on its (5)) copied in. Nothing built,
played, fetched or timed; every reader under `nice -n 19` while a run held the machine. No chess judgement: every
number is quoted from a recorded file or ledger row, or is arithmetic on quoted numbers and says so.

**What the two sections say now.**

- **"Where chesso stands, 2026-12-01"** (accept (1)), rewritten whole; the coordinator's dated pointer and the
  2026-10-08 bullets are gone, `git` keeps them. It carries a stamp (the ledger at 67 rows, the last S124's F1,
  `012e2f1`); S267's three runs, each with its file -- the drift point +334.88 +/- 18.89 against 232
  (`S267_drift.log`, the series' third row), the 32+0.32 run nElo 498.45 +/- 15.23, 1.055 +/- 0.047 of the 8+0.08
  nElo (`S267_ltc.log`, the ratio S267's record's), the gauntlet R 3043.08, h 29.78, spread 71.1 over six anchors
  with the per-anchor line and DEC-366 (2)'s two qualifiers, 3034.4 +/- 45.4 and 3042.77
  (`S267_gauntlet_reading.txt`); Stash v21.0's removal under DEC-370 (2), the void first run read nowhere, no
  seven-anchor mean; that it is a reading and not the claim, which stays S152's. Against S240's 2766 it says the two
  are different anchor sets and gives the four shared anchors' mean, 2763.9 to 3050.3, +286.4, as arithmetic and not a
  rating. The ledger since `1680439`, 35 verdicts: thirteen H1 gains at the harness summing to +369.76 (six
  families +150.53, S083 +116.07, S261 +59.78), five H1s on other terms (S283's relanding of S099, three non-regression
  guards, S272's bare-FEN client), fourteen H0s, three no-verdict zeros, each a point estimate that early stopping
  biases upward (DEC-063). DEC-366 (3)'s outcome (a) and what DEC-372 did with it; what is open.
- **"What this costs"** (accepts (2) and (3)): a stamp; a table of the open entries only -- S126 at DEC-371's 7.4 /
  21 / 89 h (DEC-374 (5)) with S083's record quoted from the ledger rows (S083 0 h 16 m; S289, S292, S293, 20 h 17 m);
  S152 and S127 as S347's section (4) and their files price them; S345, S032, S030, S129, the fillers; the reserve
  priced as reserve; the parked not priced. The machine's order, S126, S152, S127, 34.3 / 57.3 / 148.2 h; 3
  verdicts, up to 7 with S126's conditional ones, up to 9 with S129's and S030's. The 2026-10-08 count paragraph is
  kept as dated history (19 to 27 verdicts, 250 to 320 h, its class means traced to the ledger at 43 rows in
  `629d0b3`), because S347's calendar sentences convert exactly those hours and stay true only beside them. The gate
  row, now done, moves under the table with S347's words unchanged. "Re-derived, not restated" now says the cost and
  the standing move at every verdict, as DEC-136 rules, where the 2026-10-08 text said "at each block boundary" with
  no decision behind it. Accept (4)'s recurrence and proposal follow it.
- **"What the gap needs"** keeps its 2026-10-08 text and gains one dated paragraph: the forecast's +103 to +120
  before the gate against the drift point's +334.88; the evaluation's published-to-self-play ratio 1.58 on the five
  verified families (+144.65 against +91.66), 1.28 with the two unverified at their zero; the 0.54 not recomputable,
  its item list being in no tracked file; self-play to list 0.77 in S240's form (+286.4 over +369.76) and 0.86
  against the drift point.

**Checked and left alone.** The ledger's generated block equals `python3 tools/ledger.py`'s output byte for byte
(`diff` exact, 67 rows, mean 5 h 46 m, fast 1 h 39 m, slow 8 h 23 m). "What the formula says before a run" agrees
with `adocs/testing_strategy.md` section 1.1: 41861, 25591, 10465, 6398 and 5828 games are D / 25, 639770 / 25, D /
100, 639770 / 100 and the alpha = beta = 0.10 constant over 100, and the hours are those games at 2110 an hour; the
40000-game cap is 18.96 h.

**S347's text, found and left (`excludes:`).** (a) S127's middle is 22.74 h from the unrounded means (9 + 5.778 +
7.963), which S347 writes 22.8, so its middle total 61.8 is 61.7 and its DEC-371 variant 57.4 is 57.3; the table
says so in S127's row. (b) The reserve three re-derive to 18.6 to 38.8 h from the same means, against S347's 18.5 to
38.7; the table quotes S347's. (c) The last sentence of S347's paragraph, "S346 re-derives the rest of this
section.", is stale once this lands; the coordinator may drop it.

**Not re-derivable, and marked so in the text.** DEC-371's inferred inputs (the fit's 31 h worst case, the goldens'
11 h); S152's second control (S152's own scaling, unmeasured); S345's half hour and S032's and S030's 30 to 60
minutes (estimates); S129's SPRT with adjudication off (above the class means by an unmeasured amount); the 0.54;
the 2026-10-08 paragraph's "about 80 hours" (history, not re-derived).

**DEC-374 is cited** for S126's price ((5)) and S133's screen ((4)). It is written in the main tree and lands with
S344; this diff should land after it.

**Checks**, from the worktree root under `nice -n 19`: `tools/plan_prose_check.py` `--prose` (122 ids, 83 completed,
0 flagged), `--citations` (0 flagged over 27 files), `--touches` (0 flagged), `--gate` (agrees). The same four at
`41d5c3b` with only this file's amendment applied: 0, 0, 0 flagged and agrees. The diff applies cleanly to the main
tree's staged `plan.md` (`patch --dry-run`). `DEV_MANUAL.md` and `MANUAL.md` checked: no command, flag, default or
output changed, neither needs an edit. No `src/` change, no `Bench:` line owed, no SPRT block.

## 2026-12-01: the fast check, the coordinator's ruling, and what changed (the implementer)

The fast check re-derived every figure in the two sections and matched them. It found the scope clean and the three
deviations right. It raised two mediums and two lows; I verified each against the files before changing anything.
The coordinator ruled on my recommendation that "What the gap needs: arithmetic, not a forecast" is retired. The
coordinator records the ruling as DEC-375 at landing; this step does not write `decisions.md`.

1. **The retirement (the ruling; low 3 with it).** That section is removed from `plan.md` whole, its dated paragraph
   with it; `git` keeps it. "Where chesso stands, 2026-12-01" gains one sentence: the 2026-10-08 forecast table is
   retired by DEC-375, which records what the reading made of it, and the next number is S152's measurement. No ratio
   is carried forward in `plan.md`. Dangling references, found by `grep` over the file:
   - "How this plan was made": "found the gaps the table above shows" now reads "found the gaps DEC-258's context
     lists".
   - The recurrence paragraph: "the standing's arithmetic still landed" now reads "the arithmetic beside the standing,
     which DEC-375 retires, still landed".
   - "The order, in five parts": no reference to the table; its gate paragraph names the threshold only. Unchanged.
2. **Medium 1, verified and corrected.** The retired table's new-scope row held "pins +6.15", and S121 shipped the pin
   rule inside its H1:
   - its 2026-10-08 section: "Scope gained ... mobility respecting pins ... Stash's changelog, v30, +6.15";
   - its screen table: "P3, the pin rule ... kept";
   - its `done:` stamp: "ships ... the pin rule".

   So "the new-scope row's items that ran read H0" was wrong. The evaluation ratio's like-for-like form adds +6.15 to
   both denominators: 144.65 / 97.81 = 1.48, and 1.21 with the two unverified figures at zero. The first pass had
   1.58 and 1.28. The arithmetic, every figure with its source, is in
   `/home/max/ws/chesso/.tuning/coord/S346/dec375_arithmetic.md` for DEC-375's context. It is untracked.
3. **Medium 2, verified and corrected.** The proposal in "Priced by class" (accept (4)) now states four constraints
   as what the new step must build:
   - (a) `tools/ledger.py` takes no revision. It runs `git log` with none and reads `SEED` and `OVERRIDES` from the
     working tree. The step needs `--rev <commit>`, which the gate passes `HEAD` in `--message` mode and `<ref>^`
     otherwise.
   - (b) A start in DEC-140's form, with a case for an older commit.
   - (c) The rule covers the figures the ledger moves and nothing else. A gauntlet, a drift point, a 32+0.32
     reading, an Open-order decision or a step file's price moves no row, and a bumped stamp passes. These stay with
     the step that takes the reading and with the fast check.
   - (d) `tests/test_gate_script.sh` links only its listed utilities into a stub-only `PATH`. Its cases need
     `python3` linked in and copies of the ledger, the seed and the overrides.

   The coordinator files the step as S359. The goal and `accepts:` proposed for it:
   - goal: `tools/gate.sh` refuses the commit after a verdict until `plan.md`'s standing and cost sections are
     stamped at the ledger that verdict moved
   - accepts: (1) `tools/ledger.py --rev <commit>` prints the ledger as at that commit, reading `git log` from it and
     `adocs/data/ledger_seed.tsv` and `tools/ledger_overrides.tsv` as they stand there. At HEAD it prints byte for
     byte what the plain run prints; `tests/test_ledger.py` holds both.
     (2) "Where chesso stands" and "What this costs" each carry one stamp, "from the ledger at <n> rows, the last
     <run> (`<sha>`)". A malformed or missing stamp is refused by name.
     (3) A fourth gate rule, beside DEC-140's, DEC-220's and DEC-235's, runs `ledger.py --rev` at the parent:
     `HEAD` under `--message`, `<ref>^` under `tools/gate.sh <ref>`. It refuses when either stamp names fewer rows
     than that ledger prints, or when the table and figures paragraph under "The ledger" differ from its output.
     The commit that records a verdict passes.
     (4) The rule binds from a fixed commit on, in DEC-140's form, and `tools/gate.sh <ref>` on a commit before it
     is not refused for want of a stamp.
     (5) `tests/test_gate_script.sh` links `python3` into its stub `PATH` and copies the ledger, the seed and the
     overrides into its sandbox. It holds six cases, each red on the gate as it stands:
     - a stamp one row behind: refused, naming the section;
     - the recording commit: passes;
     - a matching stamp: passes;
     - a hand-edited ledger row: refused;
     - a commit before the start: passes;
     - `<ref>` mode against a HEAD with more rows: judged at `<ref>^`.

     (6) `DEV_MANUAL.md`'s gate section says what the rule covers, the figures the ledger moves, and what it does
     not: a gauntlet, a drift point, a 32+0.32 reading, an Open-order decision, a step file's price, and a stamp
     bumped without a re-derivation. Both gated builds green.
4. **Low 4.** In the kept 2026-10-08 count paragraph, "re-derived as verdicts land" now reads "an estimate from the
   ledger of that day, never a schedule; it was not re-derived as the verdicts after it landed (F10)". S347's
   sentence "S346 re-derives the rest of this section." is dropped, an edit the coordinator authorised. S347's other
   sentences are verbatim; three paragraphs are re-wrapped with their words unchanged, checked by a word-level
   `diff`.

**Checks after the changes**, worktree root, `nice -n 19`:
- `tools/plan_prose_check.py` `--prose`: 119 ids, 80 completed, 0 flagged.
- `--citations`: 0 flagged over 27 files.
- `--touches`: 0 flagged.
- `--gate`: agrees.

`DEV_MANUAL.md` and `MANUAL.md` were checked again; neither needs a change. Nothing was built, played or fetched.
