id:         S346
goal:       `plan.md`'s cost section and its "Where chesso stands" say what the record says on the day S267 is read, for the entries still open and no others
accepts:    (1) "Where chesso stands" is rewritten from S267's reading (the drift point, the 32+0.32 reading, the gauntlet with its per-anchor line and DEC-366 (2)'s two qualifiers), the ledger's verdicts since `1680439` and DEC-366's outcome as it fell; the 2026-10-08 text goes, `git` keeps it; (2) the cost table prices only the open entries, each from the ledger's own class means as `tools/ledger.py` prints them, with S126 priced on S083's record (its own SPRT and the three verdicts its paste needed, 20 h 17 m) and the reading's outcome deciding which tail entries are priced at all; (3) every figure typed there names the script or the ledger row that re-derives it (DEC-136), and anything that cannot be scripted is said to be an estimate; (4) `2026-09-04_plan_review-F03` and `-F04`'s class is named in the section as a recurrence, with what will stop the next one: a line in the verdict commit's checklist or a test, proposed
touches:    adocs/plan.md, adocs/status.md
excludes:   the calendar and capacity half, which is S347's; any change to the ledger's rows
decisions:  DEC-136, DEC-220, DEC-258, DEC-366, DEC-367, DEC-369, DEC-370, DEC-371, DEC-372, DEC-374
closes:     2026-12-01_plan_adversarial-F10
blocks:
paused_by:
author:
done:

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
