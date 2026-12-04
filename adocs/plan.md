# Plan

The strongest CPU chess engine in the world — MIT-licensed, nothing
copy-pasted, every change proved by SPRT — in C++20, bitboard based, built on
the `achesso` branch to find out what AI-driven development can produce
(DEC-013, DEC-104). See `specs.md` for what it must do and what it is today.

**This whole list is phase one: the engine without a network (the owner, DEC-384).** It reaches the level the
published literature already describes, by reading documented technique and implementing it here -- never by
copying it (DEC-016, DEC-014). Phase one ends when three things hold together: the Elo is certain (DEC-385: the
whole 95 % interval at or above 3000 at 10+0.2 and at 30+0.6), the open points are closed, or moved to phase three
by name, with the code cleaned up, and the engine is versioned. **Phase two adds the network.** S029 stays parked
until phase one is closed (DEC-378 with DEC-384 (2)): the claim read as met on 2026-12-02 and that did not un-park
it. When it opens, the agent builds the trainer and the data and the owner runs the training (DEC-015 as amended by
DEC-041). **Phase three re-evaluates what phase one carried over**, on the network engine. Where DEC-014's
experiment phase sits among the three is the owner's and is asked.

## The goal, and how it is read

**At least 3000 on the CCRL Blitz scale, 1CPU entry, without a network**
(DEC-071, DEC-089, DEC-179). The owner fixed how the claim is read on
2026-10-08, before any result exists (DEC-258): the mark is met when S152's
gauntlet reads an **anchor-mean point estimate of 3000 or more at `rating.sh`'s
standing control, 10+0.2**. The interval -- no narrower than about +/-60 --
the anchor spread and the second control are reported beside it and qualify
the claim; they do not move the bar. A shortfall at any point leads to more
hand-crafted work, never to the network early (DEC-179).

## Where chesso stands, 2026-12-01

**2026-12-03, ahead of this section's next re-derivation: the claim is read.** R 3034.87 over nine anchors at 10+0.2
on `0178dd8` (bench 4586026): met by DEC-258 (1), the pre-registered point estimate; not certain by DEC-385 on those nine (R - h
2997.55 at 10+0.2; 3017.41 at 30+0.6, where R read 3043.94). **2026-12-04: certain on sixteen anchors** (S375,
DEC-389: R - h 3023.17 at 10+0.2 and 3029.91 at 30+0.6, an interval that covers less than its nominal 95 %,
DEC-385 (2)). The record is
`adocs/plan_done/S152_rating_checkpoint_after_search_block.md`. The text below is the 2026-12-01 derivation and
is re-derived when this file is restructured for the close of phase one (DEC-384).

**Re-derived on 2026-12-01 by S346 from S267's reading and from the ledger at 67 rows, the last S124's F1
(`012e2f1`).** The 2026-10-08 text this replaces is in `git`.

**S267 read the engine on 2026-12-01, and it is a reading, not the claim.** Three runs on `81db9a3` (bench 4707943),
recorded in `adocs/plan_done/S267_evaluation_block_checkpoint.md`, "The reading, 2026-12-01". The claim stays S152's,
at the standing control with the second control beside it (DEC-258 (1), DEC-366, DEC-369 (6)); nothing here says
the mark is met or claimed.

- **The drift point**, against `1680439`, the build S240 rated, at the harness's 8+0.08, Hash 16, 2000 games:
  **Elo +334.88 +/- 18.89**, nElo 472.45 +/- 15.23, where the gate needed 232 (`adocs/data/S267_drift.log`; the
  third row of `adocs/data/S267_drift.tsv`, +41.26 over 2026-11-01's +293.62, with S101 and S122 landed between).
- **The 32+0.32 run on the same pair**, Hash 64, 2000 games, an estimate and never a verdict: Elo +342.04 +/- 18.69,
  **nElo 498.45 +/- 15.23, 1.055 +/- 0.047 of the 8+0.08 nElo** (`adocs/data/S267_ltc.log`; the ratio is S267's
  record's, by the delta method).
- **The gauntlet at 10+0.2**, Hash 128, on S264's anchors, read over **six** of them: **R 3043.08, h 29.78**
  (t(0.975, 5) s / sqrt(6), DEC-369 (1) as DEC-370 (2) applies it), spread 71.1
  (`adocs/data/S267_gauntlet_reading.txt`, which `adocs/specs.md`'s "Measured strength, 2026-12-01" quotes).
  `rating.sh` voided the run on Stash v21.0's time forfeits, 10 of its 668 games (1.50 %; every other engine 0), and
  DEC-370 (2), fixed before that run's first game, removed Stash v21.0's 668 games and solved the other six by hand.
  The night's first gauntlet was void on the same anchor, 9 of 668, and is read nowhere. **No seven-anchor mean
  exists.** Per anchor -- list rating, chesso's score, solve: Blunder 7.1.0 2388, 97.9 %, 3062.5; Leorik 2.1 2567,
  92.8 %, 3016.1; Blunder 8.5.5 2662, 90.2 %, 3051.6; Leorik 2.4 2829, 79.9 %, 3071.0; Weiss 1.1 2987, 59.9 %, 3057.4;
  Stash v30.0 3153, 29.5 %, 2999.9. **DEC-366 (2)'s two qualifiers, beside R and moving nothing**: the fitted line of
  solve against list rating reads **3034.4 +/- 45.4 at 3000**, and the mean over the three anchors within 200 of the
  mark, Leorik 2.4, Weiss 1.1 and Stash v30.0, reads **3042.77** (the same file).

**Against S240, the engine's last list reading before it**: about 2766 on 2026-09-27, the five-anchor mean for
`1680439` (2765.7, spread 94.1; `adocs/data/rating_2026-09-27_S240_ccrl_blitz.md`). **The two are different anchor
sets** -- S240's five held Stash v21.0 and neither Weiss 1.1 nor Stash v30.0 -- so 3043.08 less 2765.7 is not a gain
read on one scale. On the four anchors both runs solved, Blunder 7.1.0, Leorik 2.1, Blunder 8.5.5 and Leorik 2.4,
the solves' mean moved from 2763.9 to 3050.3, **+286.4**: arithmetic on the two files' per-anchor lines, not a
rating, with each run's `ordo` fit taken over a different pool and the lists read two months apart (they differ by
at most 1 on these four).

**The ledger since `1680439`: 35 verdicts**, the rows from S238 on and S055's in `adocs/data/ledger_seed.tsv`
(`python3 tools/ledger.py`). Each figure is a verdict's point estimate in Elo, which early stopping biases upward
(DEC-063); the drift point, a fixed match, carries no stopping bias (S267's "The threshold").

- **Thirteen H1s landed a gain at the harness, +369.76 summed.** The search: S113 ProbCut +7.70, S131 quiet queen
  promotions in quiescence +17.84, S115 the fail-low pull +4.24, S116 razoring at depth one +8.36, S119 the cluster
  table +5.24, S261 the search block's fitted vector +59.78. The evaluation: S083's refit +116.07, and six families,
  +150.53 between them -- S135 piece placement +5.88, S121 mobility +19.26, S123 passed pawns +49.19, S125 pawn
  structure +22.89, S101 threats +33.87, S122 king safety +19.44.
- **Five more H1s, on other terms.** S099's pawn correction read H0 at 8+0.08 (-3.47) and relanded on S283's H1 at
  32+0.32, +8.51 at `{0, 10}`; S292 +0.35, S293 +2.85 and S296 +0.96 are non-regression guards at `{-5, 0}`, whose H1
  says no loss of 5 nElo and claims no gain; S272's +75.91 measured S271's table for a client that sends the board
  as a bare FEN, not the harness.
- **Fourteen read H0, each candidate reverted or never landed:** S238, S055, S022 v1 (the exchange gate stays),
  S114 v1, S099 at 8+0.08, S023 v1, S039 (the lazy shortcut and the clamp stay), S110, S111, S289, S136, and S124's
  three -- the endgame family, mop-up alone, F1's cells alone. **Three ran to the cap with no verdict and are read
  as zero:** S112, S022 v2 and S114 v2.
- Behaviour-neutral steps landed beside them with a timing and no match (S020, S117, S268, S269, S273, S118); the
  drift point holds them with everything else, and no ledger row does.

**DEC-366 (3)'s outcome fell as (a)**, by S267's "The outcome, arithmetic only": G 334.88 >= 232, so the order
continued, and R 3043.08 >= 3000. DEC-372 applied it: S102's screen, S266 and S133 left the order for the reserve,
each returning only by a decision (DEC-372 (1)); the machine's order became S126's refit, then S152's claim on the
refit engine at both controls, then S127 while the network is parked (DEC-372 (3)); and three choices are the
owner's, with nothing done on them until ruled -- the phase transition, when S029 un-parks, and the trainer with
its dependency (DEC-372 (2)). Whether Stash v21.0 stays an anchor is asked as well, and DEC-370's rule holds for any
gauntlet until it is ruled (DEC-372 (6)).

**The 2026-10-08 forecast table, "What the gap needs: arithmetic, not a forecast", is retired by DEC-375**, which
records what this reading made of it; the next number is S152's measurement.

**What is open** is the Open list at the foot of this file: on the machine S152 (DEC-382), S126 (DEC-371) and S127; beside them
the documents and the fillers; S345, on whose reading S129, S032 and S030 are kept, retired or replaced; the
reserve and the parked entries under "Reserve and parked". What each costs is "What this costs".

## How this plan was made

The order before 2026-10-08 grew out of four plan reviews and five audits: the
2026-08-19 review and its second pass (DEC-081 to DEC-089), the 2026-08-22,
2026-09-03, 2026-09-10 and 2026-09-12 audits, the 2026-09-04 plan and test
reviews (DEC-133 to DEC-144), the 2026-09-11 reorder for the goal and the
owner's rulings on the parked list (DEC-170 to DEC-184), and the 2026-09-19
study (DEC-220 to DEC-222). Their reasoning lives in `decisions.md` and in this
file as it stood before the rewrite: `git show a43ef3e:adocs/plan.md`.

On 2026-10-07 the coordinator wrote a plan from scratch without reading this
one -- a proposal, its research report and 29 step files -- and compared the
two; Codex corrected the comparison at the owner's request. On 2026-10-08 an
adversarial review of that comparison found the gaps DEC-258's context lists,
and the owner answered twelve questions: DEC-258 to DEC-261. The proposal and
the comparison are in history at `a43ef3e`; what was taken from them lives in
S261 to S267 and in the dated sections of the amended step files.

What carried over unchanged: the search block before the evaluation block;
the corpus before the fits it feeds; the seed rule (DEC-084 as made
provenance-based by DEC-105 and DEC-134); every step's tests, mate guards and
second tier (DEC-141, DEC-142); one verdict per search change.

## The order, in five parts

**First, the 2026-10-08 performance audit (S268 to S272).** Its three
behaviour-neutral speed-ups go before S119 on the owner's ruling (DEC-263):
the pre-make gives-check test, the dead rule tests after late move pruning,
and link-time optimization. Each owes an interleaved timing on the workstation
and no match, and every verdict after them is played by the faster engine.
Then the table survives a new base FEN (S271, DEC-264), which leaves harness
play unchanged and removes a cold table for a client that sends the board,
and the match that validates it through a bare-FEN relay if it is still
needed when the workstation is free (S272).

**A. Finish the search, on the workstation (S119 to S265).** The table's
cache-line clusters, aged replacement, prefetch and huge pages (S119; its
verdict also prices a third more entries at the harness's Hash=16, since
24-byte entries left a quarter of the allocation unused). Then the search
block's own SPSA lane, owed by DEC-222 (8) and never scheduled (S261), so
every later verdict, and the corpus, are played by a tuned search. Then pawn
correction history in a fixed slot (S099) -- its idle-night probe never ran --
with S110 and S111 (both H0 at 32+0.32, neither kept) and the two consumers
DEC-222 named only on its H1. Then
the capture-history family: capture history (S023), losing captures after the
quiets (S025) and late captures reduced by it (S265), the last two only if
S023 is kept.

**B. Foundations (S260 to S039, S082, S083).** Mostly the agent lane, written
while part A's matches play (DEC-260): the Apple clang build (S260), the
mutant rows (S259), the bit-exact fold of the two degenerate columns (S134),
the trace-based tuner (S262), the attack-set sharing (S263) and anchors above
2850 (S264). Then on the machine: retiring the lazy shortcut and the clamp
together was measured by one non-regression verdict (S039), which read H0 and
kept both (record `ca578de`), so the corpus and the fits still see the clamped
evaluation; the leaf-resolved corpus whose recipe is chosen offline on a fixed
validation set (S082); and its size and node budget, with the one corpus SPRT
(S083).

**C. The evaluation families (S135 to S133).** Each family screened offline
and measured by one SPRT, bisected on H0 (DEC-259). The zero-weight placement
group with bad bishop and trapped pieces added (S135) and tempo (S136) first,
because S134 unblocks them and they are cheap; then the families the Stash
record prices highest -- mobility with its area and pins (S121, v27 +19.95),
passed pawns (S123, v32 +22.27), pawn structure (S125, v31 +25.38); the pawn
cache once the pawn terms are worth caching (S118, DEC-087); threats with
hanging pieces and pawn-push threats (S101) before king safety, which reads
the cache and must not double-count attacks (S122); endgame scaling with
mop-up and specialised endgames (S124); outposts and space (S102);
complexity (S266); and the king-relative tables last, the largest parameter
count (S133).

**The gate (S267).** A fixed drift match against `1680439`, the build S240
rated, read against 232 self-play Elo, a threshold derived in S267 before any
family lands. Below it the order stops and the owner re-plans before S126.

**D. Close (S126 to S152).** The full refit on the trace tuner (S126); the
two speed steps, which owe timings rather than matches (S032, S030); the last
SPSA lane over the whole search set (S127); tablebase probing from a format
description, if an independent description exists (S129); and the rating,
both controls, on the new anchors (S152).

**At each block boundary** -- after S261, after the capture-history family,
and at S267 -- the coordinator takes one drift point against `1680439` in
S267's series and, where the block moved pruning or reduction parameters, one
DEC-202 reading at 32+0.32 and Hash=64. Both are estimates, never verdicts,
and neither is a rating (DEC-108).

## How a change is measured

- **A search change**: one verdict per change, `{0, 5}` nElo at 8+0.08,
  Hash=16, `noob_3moves.epd`, DEC-143's worst case and abort rule written
  before the first game.
- **An evaluation family** (DEC-259): each term fitted with every other
  constant frozen and kept only if it lowers held-out loss on S082's fixed
  validation set by more than the pre-registered margin; the survivors take
  one `{0, 5}` SPRT; an H0 or no verdict is bisected along a pre-registered
  partition. DEC-082's block rule for pruning is the precedent.
- **A behaviour-neutral change**: identical node counts and best moves from
  `tools/search_bench.py` (INV-6) and an interleaved timing (DEC-083); no
  match.
- **A retirement that must not lose**: `{-5, 0}` non-regression (S039).
- **Every run**: on mains power, detached, with a terminal marker and a
  watcher with four exits; its pre-registration names the open DEC-171
  findings (S259 until it closes).

## How to read the list with one machine

The coordinator holds the workstation (DEC-113) and takes the first Open entry
that owns a run. While that run plays, the next entry that owns no run -- a
document, a tool, a test -- may start, in list order. **Since DEC-260 that
includes src/ work written in a separate git worktree**: nothing is compiled,
tested or timed while a run holds the machine; the change lands between runs,
gated and timed then; and a play-altering change still waits its turn for its
own verdict, one at a time. An entry's dependencies are the entries above it,
so a step is never started out of order to fill the machine.

A run that ends while the owner is away is completed and the next run-owning
entry taken without waiting; the list is the authority. Between the verdicts
of a multi-verdict step, a src/ entry that is behaviour-neutral on node counts
may land, since it cannot contaminate the next verdict's attribution, and a
play-altering one may not (DEC-172).

An entry marked conditional runs only on the outcome it names; otherwise it
returns to the reserve, and the list moves on.

## Reserve and parked

**Conditional in the Open list:** none.

**Reserve with a step file:** S025 and S265, returned on S023 verdict 1's
H0 (2026-10-15, DEC-258 (8), DEC-273). S102's screen, S266 and S133, moved here on 2026-12-01
by DEC-366 (3)'s outcome (a) as DEC-372 (1) applies it: S102's terms stay in the tree at zero weight, and each of
the three returns only by a decision. The two correction consumers DEC-222 named --
the correction in quiescence and its magnitude as a reduction and margin
input -- have no step file (DEC-222 (1)).

**Reserve candidates without a step**, first in line at S267's re-plan:
threat-indexed, pawn-structure and low-ply quiet histories; double and
negative singular extensions; fifty-move damping of the static evaluation
(DEC-258); fortress detection and a castling-ability term (S217, DEC-192); an
evaluation cache kept across moves (DEC-257). Mate distance pruning and
quiescence checks stay refused (DEC-087).

**Parked:** S029, the network, and S360, the planning of its lane (DEC-054, DEC-179, DEC-378, DEC-384 (2): nothing of it
before phase one is closed); S311 to S313, the comment steps (DEC-342).

## What this costs

On the workstation, at the 2110 games an hour DEC-190 measured on
`noob_3moves.epd`.

**2026-12-03, ahead of this section's next re-derivation.** S152's row below is spent: the claim's gauntlet took
4 h 19 m and the second control at 30+0.6 took 13 h 01 m, 17 h 20 m of runs where the row's middle said 13.6. S375
is not in the table: its ten probes took 3 h 34 m (2026-12-03 09:08 to 12:42), its extension 3 h 48 m at 10+0.2 and
11 h 30 m at 30+0.6 (seven pairings, 1231.0 and 406.4 games an hour, against the 29 minutes and 1.44 h a pairing
its step file priced). The table is re-derived when this file is restructured for the close of phase one
(DEC-384).

**Re-derived on 2026-12-01 by S346 for the entries open after S267, from the ledger at 67 rows, the last S124's F1
(`012e2f1`).** A verdict is priced at the class means `python3 tools/ledger.py` prints in its figures paragraph
below -- fast class 1 h 39 m, slow class 8 h 23 m, all 67 rows 5 h 46 m -- unless its row names another source; a
figure no script or ledger row re-derives is marked an estimate. Only the open entries are priced: the done steps
are in the ledger and in `git`.

| entry | verdicts | other machine work | hours, low / middle / high | priced from |
|---|---|---|---|---|
| S126, the refit | one `{0, 5}` SPRT (DEC-371 (10)); before it, up to three guard verdicts if a mate-safety property goes red, as S083's paste needed (DEC-371 (9), DEC-305's form); after an H0, one SPRT at 32+0.32 only if the estimate there clears zero | HEAD's 12000 games, 1.7 h; the fit, 1.0 / 3.5 / 31 h; the goldens, `gate_extra`, the Debug self-play and the cost, 2.5 / 3 / 11 h; an A/A if the harness moved; the 32+0.32 estimate on H0, 3.75 h | **7.4 / 21 / 89** | DEC-371, as S126's section 7 tables it and DEC-374 (5) rules; that section marks which inputs are measured and which inferred. Its SPRT, 1.9 / 12.1 / 19.9 h, is DEC-143's formula, not the class means. Its worst case holds S083's record, the ledger's rows: S083's own SPRT 0 h 16 m, after S289 4 h 3 m (H0), S292 11 h 7 m and S293 5 h 7 m, the 20 h 17 m of guard verdicts its paste needed (DEC-305). The 32+0.32 SPRT is not in it: 8 h 48 m on S283's row |
| S152, the claim | none: two gauntlets | S152's two gauntlets with the larger manifest, 3.2 h at 10+0.2 as S267 measured it and 6.9 to 28.4 h at the second control (S152's estimate) | **10.1 / 13.6 / 31.6** | S347's section (4): 10+0.2 at the 3 h 10 m 55 s `adocs/data/S267_gauntlet_report.txt` prints as its total time; the second control is unchosen, so S152's "Cost with S264's manifest", unmeasured -- 20+0.4 6.9 h, 30+0.6 10.4 h, 120+1 28.4 h |
| S127, the last lane | two (DEC-368): a `{0, 5}` SPRT at the harness and one at 32+0.32 | the lane, about 9 h | **16.8 / 22.7 / 27.6** | S347's section (4): the lane at S261's 8 h 54 m (`adocs/data/S347_machine_hours.txt`, its lane row); the harness SPRT at the fast, all-rows and slow means; the 32+0.32 SPRT at the ledger's S132 v2 row, 6 h 8 m, the mean of its four 32+0.32 rows (S132 v2, S283, S110, S111), 7.96 h, and S111's row, 10 h 11 m. S347 rounds the middle to 22.8 |
| **the machine's order, S126, S152, S127 (DEC-372 (3))** | **3; up to 7 with S126's** | | **34.3 / 57.3 / 148.2** | the three rows summed |
| S345 | none | a profile in a quiet compile window, about half an hour | 0.5 | its step file, an estimate |
| S032, S030 | none: INV-6 by node counts; S030 an SPRT only where its tree changes | interleaved timings, 30 to 60 minutes each with perturbations (DEC-266) | 1 to 2 | S347's section (4), an estimate; each is kept, retired or replaced on S345's reading |
| S129 | 0 or 1, if S345 keeps it: its SPRT with adjudication off | | 1 h 39 m to 8 h 23 m | the class means, an underestimate: with adjudication off its games run to their end, longer than any ledger row's, by an amount unmeasured |
| the fillers S348, S350, S351, S354, S353, S355, S356, S357, S358 and the documents | none | gates in compile windows; S354's Debug self-play (DEC-141); S358's archive pass, disk and not cores | not priced | tooling is outside these tables, as in S347's section (4) |
| *reserve, each back only by a decision:* S102's screen, S266 and S133 (DEC-372 (1)); S025 and S265 (DEC-258 (8), DEC-273) | up to five, before bisections; S133's only on a passed screen (DEC-374 (4)) | a screen and a cost run each for the first three; S025's timing first | the three 18.5 to 38.7; S025 and S265 1 h 39 m to 8 h 23 m each | S347's section (4) for the three; the class means for the two |
| *parked:* S029, S311 to S313 | not priced | | | |

**3 verdicts on the machine's order, up to 7 with S126's conditional ones, and up to 9 with S129's and S030's**,
before bisections -- where this section counted 19 to 27 on 2026-10-08, when it priced the whole plan. **The machine's
order is 34.3 / 57.3 / 148.2 machine-hours** (low, middle, high) with S126 at DEC-371's price, whose middle is one
path and not an expectation (S126's section 7); S347's paragraph below states the same order at 30.6 / 61.8 / 94.9
with S126 at its own earlier row, 3.7 / 25.4 / 35.7, which DEC-374 (5) replaces with DEC-371's. Outside the order's
figure: S126's 32+0.32 SPRT, S129's and S030's, up to 25.6 h together at S283's row and the slow mean; 1.5 to 2.5 h of
profile and timings; the reserve. An estimate from the ledger and the step files, re-derived at every verdict
(DEC-136), never a schedule.

**On 2026-10-08 this section priced the whole plan, parts A to D: 19 verdicts on the main path, up to 27 with the
conditional ones**, before bisections. At the ledger's slow-class mean as it then stood, 8 h 52 m over 43 rows
(`git show 629d0b3:adocs/plan.md`) -- where single-digit effects run -- that was 168 to 239 hours; the flat mean, 6 h
19 m, gave 120 to 171 as the floor. With about 80 hours of lanes, datagen, readings and gauntlets: **roughly 250 to
320 machine-hours.** An estimate from the ledger of that day, never a schedule; it was not re-derived as the verdicts
after it landed (`2026-12-01_plan_adversarial-F10`). Until 2026-12-01 this paragraph read "14 to 18 days at 18 hours a
day"; the record does not show that rate. The same hours are 42 to 54 calendar days at the 5.90 hours of runs a day
the workstation gave from 2026-10-08 to 11-13, and 62 to 79 at the 4.05 it gave from 2026-10-08 to 11-30 with the dark
stretch (`adocs/data/S347_machine_hours.txt`, its windows section; S347).

**The gate, S267, closed on 2026-12-01**, its row moved here from the 2026-10-08 table as S347 wrote it: a drift
point, about 1 h, and a 32+0.32 reading, about 3 h 40 m; S267 ran them in 52 m and 3 h 29 m with two 10+0.2
gauntlets of 3 h 12 m, one void: 10 h 45 m of runs, 2026-12-01 02:52 to 13:44 (S347's section (4)).

**The machine order after S267 (DEC-372 (3)) -- S126, S152, S127 -- is 30.6 / 61.8 / 94.9 machine-hours
(low, middle, high; S347's section (4)): 5.2 / 10.5 / 16.1 calendar days at the record's 5.90 hours a day,
7.6 / 15.3 / 23.4 at 4.05, and 1.7 / 3.4 / 5.3 at 18.** S126's own price, 7.4 / 21 / 89 h (DEC-371), puts the
high end at 148 h, 25 days at 5.90. The rate is the owner's to change (S347's section (3)); until it changes,
these are the days.

### What the formula says before a run, DEC-143

The ledger prices the *expected* run; the nElo run-length formula
(`adocs/testing_strategy.md` section 1.1) prices the worst one, and every
pre-registration states it before the first game.

| pair | truth at the midpoint | truth on a bound |
|---|---|---|
| `{-5, 5}`, alpha=beta=0.05 | 10465 games, 4.96 h | 6398 games, 3.03 h |
| `{0, 5}` or `{-5, 0}`, alpha=beta=0.05 | 41861 games, 19.84 h | 25591 games, 12.13 h |
| `{0, 10}`, alpha=beta=0.10 (`--fast`) | 5828 games worst case, 2.76 h | |

The harness stops at 40000 games, 18.96 h, which can end a run with no
verdict: a truth near the midpoint of `{0, 5}` meets the cap before it meets a
bound.

### The ledger: every SPRT verdict since the S105 regime

**Generated, not typed (S233, DEC-220).** The table and the figures paragraph
after it are the output of `python3 tools/ledger.py`, which reads every commit
whose message carries DEC-220's result block and appends
`adocs/data/ledger_seed.tsv`, the twenty verdicts taken before that decision.
Re-run it at every verdict and replace both, whole: no row and no figure here
is typed by hand.

| run | what it measured | wall | games | bounds | verdict |
|---|---|---|---|---|---|
| S093 v1 | history malus and gravity | 2 h 44 m | 6412 | `{0, 5}` | H1 |
| S093 v2 | history persistence across `go` | 6 h 35 m | 15398 | `{0, 5}` | H0 |
| S107 | killers for checking quiets | 1 h 37 m 52 s | 3812 | `{-5, 0}` | H1 |
| S149 | killer slot dedupe | 1 h 05 m | 2522 | `{-5, 5}` | H0 |
| S108 | static evaluation at every node | 5 h 26 m 38 s | 12774 | `{-5, 0}` | H1 |
| S165 | null-move mate-band guard | 7 h 58 m 07 s | 18598 | `{-5, 0}` | H1 |
| S130 | table score as stand pat | 7 h 12 m | 16784 | `{0, 5}` | **no verdict** |
| S148 | reverse futility depth ceiling | 6 h 19 m 35 s | 14808 | `{-5, 0}` | H0 |
| S207 | a repetition before the root is not a draw | 4 h 26 m 56 s | 10258 | `{-5, 0}` | H1 |
| S042 | en passant key only when capturable, `noob_3moves.epd` | 2 h 40 m 45 s | 5741 | `{-5, 0}` | H1 |
| S024 v1 | one-ply continuation history, unfitted, `noob_3moves.epd` | 4 h 10 m 11 s | 8954 | `{0, 5}` | H0 |
| S109 | late move pruning, futility, history pruning and quiet SEE pruning as one block, `noob_3moves.epd` | 37 m 51 s | 1364 | `{0, 5}` | **H1**, +46.90 +/- 15.43 |
| S210 F22 | quiescence scores a dead position as a draw, `noob_3moves.epd` | 13 h 16 m 30 s | 28598 | `{-5, 0}` | H1, +0.01 +/- 3.17 |
| S091 | capture SEE pruning in the main search and an extra reduction ply for a losing capture, `noob_3moves.epd` | 38 m 11 s | 1360 | `{0, 5}` | **H1**, +46.52 +/- 15.43 |
| S222 | one-ply continuation history on its own fitted scale, with plain history's coefficients fitted beside it, one vector, `noob_3moves.epd` | 2 h 55 m 08 s | 6278 | `{0, 5}` | **H1**, +11.13 +/- 6.90 |
| S098 v1 | late move reduction scaled by history at its fitted scale (divisor 699, clamp 3), `noob_3moves.epd` | 5 h 25 m 46 s | 11524 | `{0, 5}` | H0, -2.92 +/- 5.02 |
| S098 v1 leg 2 | the same term at the census p90 (divisor 1442, clamp 3), the pre-registered bisection, `noob_3moves.epd` | 6 h 10 m 32 s | 13078 | `{0, 5}` | H0, -2.34 +/- 4.73 |
| S098 v2 | late move reduction adjusted by node type: one ply more at a cut node, when not improving and when the table move is a capture, one less at a PV node, `noob_3moves.epd` | 56 m 09 s | 1990 | `{0, 5}` | **H1**, +29.05 +/- 11.52 |
| S098 v3 | the re-search depth after a reduced fail-high: a ply shallower where the score barely beat alpha, a ply deeper where it cleared the node's own best by a margin, `noob_3moves.epd` | 2 h 06 m 45 s | 4496 | `{0, 5}` | H0, -9.97 +/- 7.56 |
| S098 v3 leg 1 | the same rule with the shallower path switched off, the deeper path alone, the pre-registered bisection, `noob_3moves.epd` | 6 h 49 m 01 s | 14510 | `{0, 5}` | **H1**, +5.75 +/- 4.37 |
| S055 | mobility and king safety tapered through one division instead of two, measured from the working tree, `noob_3moves.epd` | 5 h 26 m 16 s | 11372 | `{-5, 0}` | H0, -6.72 +/- 4.89 |
| S231 | the two-ply continuation history | 5 h 37 m | 12070 | `{0, 5}` | H0, -2.65 +/- 4.82 |
| S095 | the no-table-move reduction term | 6 h 39 m | 14252 | `{0, 5}` | H1, +5.92 +/- 4.50 |
| S097 v1 | the singular extension | 9 h 27 m | 20080 | `{0, 5}` | H0, -0.81 +/- 3.70 |
| S132 | the node-fraction time manager | 1 h 48 m | 3822 | `{0, 5}` | H1, +16.28 +/- 8.47 |
| S097 v2 | the multicut | 4 h 57 m | 10470 | `{0, 5}` | H1, +7.17 +/- 5.13 |
| S188 | the safe check extension | 1 h 42 m | 3542 | `{0, 5}` | H0, -13.84 +/- 8.95 |
| S132 v2 | the node-fraction time manager at 32+0.32 | 6 h 8 m | 3208 | `{0, 5}` | H1, +17.99 +/- 8.70 |
| S236 | the fractional history reduction | 7 h 31 m | 15658 | `{0, 5}` | H0, -1.60 +/- 4.25 |
| S236 v2 | the history term at one ply | 19 h 8 m | 40000 | `{0, 5}` | **no verdict** |
| S234 | reverse futility on the table-tightened estimate | 9 h 32 m | 20062 | `{0, 5}` | H1, +4.73 +/- 3.74 |
| S235 | the reverse-futility return blended toward beta | 5 h 42 m | 11978 | `{0, 5}` | H0, -2.64 +/- 4.76 |
| S237 | hindsight reductions | 3 h 50 m | 8072 | `{0, 5}` | H0, -5.08 +/- 6.07 |
| S238 | the cutoff count | 15 h 29 m | 32574 | `{0, 5}` | H0, +0.25 +/- 2.96 |
| S112 | per-move futility in quiescence at its seeds | 19 h 2 m | 40000 | `{0, 5}` | **no verdict** |
| S113 | ProbCut stays at its seeds | 4 h 34 m | 9654 | `{0, 5}` | H1, +7.70 +/- 5.41 |
| S131 | quiet queen promotions stay | 1 h 37 m | 3412 | `{0, 5}` | H1, +17.84 +/- 8.83 |
| S022 v1 | the exchange gate stays | 0 h 25 m | 900 | `{-5, 0}` | H0, -65.22 +/- 17.66 |
| S022 v2 | the delta early-out leaves | 19 h 3 m | 40000 | `{0, 5}` | **no verdict** |
| S114 v1 | the static-score term leaves | 1 h 17 m | 2720 | `{0, 5}` | H0, -18.54 +/- 10.19 |
| S115 | the fail-low pull stays | 11 h 7 m | 23276 | `{0, 5}` | H1, +4.24 +/- 3.39 |
| S114 v2 | the null move's entry gate leaves | 19 h 7 m | 40000 | `{0, 5}` | **no verdict** |
| S116 | razoring at depth one stays | 3 h 55 m | 8234 | `{0, 5}` | H1, +8.36 +/- 5.62 |
| S272 | a bare-FEN client gains from S271's table | 0 h 18 m | 716 | `{0, 5}` | H1, +75.91 +/- 16.87 |
| S119 | the cluster table gains at the harness setting | 7 h 43 m | 16128 | `{0, 5}` | H1, +5.24 +/- 4.06 |
| S261 | the search block's fitted vector ships | 0 h 28 m | 986 | `{0, 5}` | H1, +59.78 +/- 16.52 |
| S099 | the pawn key and the correction are reverted | 4 h 36 m | 9916 | `{0, 5}` | H0, -3.47 +/- 5.03 |
| S023 v1 | capture history in the margins reverts | 4 h 21 m | 9330 | `{0, 5}` | H0, -3.80 +/- 5.18 |
| S283 | S099's pair gains at 32+0.32, S099 relands | 8 h 48 m | 4738 | `{0, 10}` | H1, +8.51 +/- 6.70 |
| S039 | the lazy shortcut and the clamp are kept | 2 h 23 m | 5116 | `{-5, 0}` | H0, -12.23 +/- 7.08 |
| S110 | the non-pawn correction tables are reverted | 6 h 44 m | 3644 | `{0, 10}` | H0, -3.34 +/- 7.71 |
| S111 | the continuation correction tables | 10 h 11 m | 5484 | `{0, 10}` | H0, -1.01 +/- 6.15 |
| S289 | the null-move table guard | 4 h 3 m | 8716 | `{-5, 0}` | H0, -7.42 +/- 5.07 |
| S292 | the narrowed null-move guard | 11 h 7 m | 23802 | `{-5, 0}` | H1, +0.35 +/- 3.08 |
| S293 | reverse futility's whole-search mated guard | 5 h 7 m | 10954 | `{-5, 0}` | H1, +2.85 +/- 4.60 |
| S083 | the evaluation refit at 46 rows a game | 0 h 16 m | 568 | `{0, 5}` | H1, +116.07 +/- 23.26 |
| S135 | the piece placement family's joint fit | 6 h 17 m | 13406 | `{0, 5}` | H1, +5.88 +/- 4.40 |
| S296 | the mated fail-low after skipped moves | 8 h 38 m | 18512 | `{-5, 0}` | H1, +0.96 +/- 3.52 |
| S136 | tempo fitted alone at 10 / 1 | 9 h 46 m | 21014 | `{0, 5}` | H0, -0.66 +/- 3.44 |
| S121 | the mobility table and fold its parts | 1 h 30 m | 3160 | `{0, 5}` | H1, +19.26 +/- 9.29 |
| S123 | the passed pawn family | 0 h 33 m | 1166 | `{0, 5}` | H1, +49.19 +/- 15.06 |
| S125 | the pawn structure family | 1 h 12 m | 2508 | `{0, 5}` | H1, +22.89 +/- 10.02 |
| S101 | the threat family | 0 h 45 m | 1636 | `{0, 5}` | H1, +33.87 +/- 12.33 |
| S122 | the king safety family | 1 h 22 m | 2916 | `{0, 5}` | H1, +19.44 +/- 9.07 |
| S124 | the endgame family | 1 h 35 m | 3310 | `{0, 5}` | H0, -13.23 +/- 8.24 |
| S124 | mop-up alone | 11 h 44 m | 24760 | `{0, 5}` | H0, -0.27 +/- 2.95 |
| S124 | F1's three cells alone | 5 h 24 m | 11358 | `{0, 5}` | H0, -2.69 +/- 4.48 |
| S369 | mop-up at P1's weights | 9 h 16 m | 19696 | `{-5, 0}` | H1, +0.78 +/- 3.30 |

**The ledger holds 68: mean 5 h 49 m, median 5 h 15 m, 798155 games in 396.37 hours, 2013.7 an hour across the set.** **Fast class**, an effect outside the bounds interval -- twenty-six runs, mean **1 h 39 m**. **Slow class**, inside it, on a bound or a true zero -- 42 runs, mean **8 h 24 m**.

### Priced by class

The class of a row is `tools/ledger.py`'s (DEC-223): the nElo estimate's
interval either misses the bounds pair, which is fast class, or reaches it,
which is slow class -- an effect inside the interval or a true zero runs to
the wall. Two rows are classed against the rule and stay that way: **S149 and
S207** carry the hand classification the eleven pre-`noob_3moves.epd` rows were
given when the class means were first computed, where the rule reads both as
slow -- S149 at -14.21 +/- 13.56 against `{-5, 5}` and S207 at +4.47 +/- 6.72
against `{-5, 0}`. `python3 tools/ledger.py --audit-seed-class` prints the
comparison and `adocs/data/ledger_seed.tsv`'s header records it.

**Re-derived, not restated (DEC-136).** A step that lands a verdict re-runs
the ledger in its completing commit: the table grows by one row and the
figures paragraph moves with it. A verdict that lands without moving them is a
missed edit. The cost estimate above and "Where chesso stands" are re-derived with it, as DEC-136 rules; the
2026-10-08 text said "at each block boundary", which no decision amended.

**A recurrence, named (S346, `2026-12-01_plan_adversarial-F10`).** `2026-09-04_plan_review-F03` found the cost line
pricing a verdict at 45 to 75 minutes where the runs since S105 had averaged 4 h 40 m, and `-F04` found the Elo
arithmetic's inputs recorded nowhere; DEC-136 answered both with a rule -- derive both from recorded inputs and
re-derive them at every verdict -- and S182, S183 and S233 built what it reads. F10 found the class again, the two not
re-derived for 23 verdicts: the generated table moved at every verdict and the hand-derived sections beside it did
not, so the cost line still priced the whole plan's 19 to 27 verdicts and the arithmetic beside the standing, which
DEC-375 retires, still landed "near 2900". **The class is a figure derived by hand from a generated one, with nothing
that fails when the generated one moves**; a rule in prose has not stopped it twice.

**Proposed, not built, and filed as S359, whose goal is: "`tools/gate.sh` refuses the commit after a verdict until
`plan.md`'s standing and cost sections are stamped at the ledger that verdict moved."** It builds four things the
tools do not do today. (a) **A ledger at a revision.** `tools/ledger.py` takes none: it reads `git log` from HEAD and
the seed and the overrides from the working tree, so "the ledger at the parent" exists only in `--message` mode, and
under `tools/gate.sh <ref>` the gate would hold `<ref>`'s stamps against HEAD's ledger, S350's class of bug. The step
adds `tools/ledger.py --rev <commit>`, reading the log, `adocs/data/ledger_seed.tsv` and `tools/ledger_overrides.tsv`
as they stand at that commit; the gate passes it `HEAD` in `--message` mode and `<ref>^` otherwise. (b) **A start.**
No commit before the rule carries a stamp, so each would fail `tools/gate.sh <old ref>`; the rule binds from a fixed
commit on, in DEC-140's form, with a case for a commit before it. (c) **The stamp and the rule.** One stamp line per
section in the form both carry now, "from the ledger at <n> rows, the last <run> (`<sha>`)"; a fourth rule beside
DEC-140's, DEC-220's and DEC-235's refuses when either stamp names fewer rows than the parent's ledger prints, or when
the table and the figures paragraph under "The ledger" differ from its output. The commit that records a verdict still
passes, its own row not yet in its parent's log; the commit after it re-stamps or is refused. (d) **Its cases in
`tests/test_gate_script.sh`**, whose sandbox `PATH` holds its stub directory only: `python3` linked in and copies of
`tools/ledger.py`, the seed and the overrides placed in the throwaway repository; a stamp one row behind refused, the
message naming the section; the recording commit passing; a matching stamp passing; a hand-edited ledger row refused;
a commit before the start passing -- each seen red on the gate as it stands. **What it does not cover, plainly: the
rule covers the figures the ledger moves, and nothing else.** A gauntlet, a drift point or a 32+0.32 reading adds no
ledger row, S152's gauntlet among them; nor does a decision that reorders the Open list, or a price that moves in a
step file; and a stamp bumped without a re-derivation passes. Those stay with the step that takes the reading (S152's
`touches:` names `plan.md`) and with the fast check over each step, which reads whether the sections were re-derived.

## How this file works

Order lives here and nowhere else. Step detail lives in the step files under
`plan_todo/`, `plan_current/`, and `plan_done/`. Ids are allocated in creation
order and never renumbered or reused -- including for the retired S019, S026,
S031, S056 to S061, S063, S079 to S081, S086, S090, S092 and S096, and for
S128, folded into S152 by DEC-108 -- so reordering is a one-line edit to the
Open list. The 2026-10-07 proposal's P01 to P29 were never ids; what was
adopted from them got S260 to S267 (DEC-258).

Order is read from the numbered entries under `## Open`, and the next step is
the first of them. An id named in a sentence anywhere else in this file is
prose: it does not change the order. Every pending step file appears as an
Open entry and every Open entry names an existing step file.

**A citation names a file and a symbol, and repeats the path for each one.**
`src/search.cpp` `negamax`, `src/evaluation.hpp` `LAZY_EVAL_MARGIN`,
`tests/test_search.cpp` "pruning does not hide a forced mate" -- and, where
there is no definition to name, a phrase quoted out of the file. Never a line
number, and never `:917` after a sentence that named the file. Backtick the
symbol: the checker fires on a backticked identifier or a double-quoted phrase
directly after the path and on nothing else, so a path followed by an ordinary
word is prose and goes unchecked. The path is repeated because the checker
cannot decide which file an inherited path meant (DEC-120); the symbol replaced
the line because line citations drifted faster than they could be repaired
(DEC-135, gated in the fast suite since DEC-159). The check is existence, not
relevance.

**Both lists are maintained by hand** (moltke v1, DEC-109): completing a step
means moving its file, moving its entry from Open into `## Done recently`,
dropping the oldest of the five, re-running the ledger if it landed a verdict,
and rewriting `status.md` -- deliberately, in the completing commit.

## Done recently

- S368  **the packed-sum overflow proofs read what a board `load_FEN` accepts can reach** -- `psqt_bound` (one man a square, the fifteen largest per-square entries), `stage_one_bound` (each side's men one cell of an array, 15 x (highest or 0 - lowest or 0), 7 x for a king distance), `stage_one_with_mopup` (mop-up beside the pawn-free part, `mopup_counts()` firing only with no pawn on the board, guarded by a trace test that kills two mutants) and `mobility_bound` (15 x a half's four tables' spread with its threats), each argument beside its assert with the accumulation order it relies on; at HEAD's constants 21152 -> 8781, 27929 -> 18913, 30293 -> 18913 (13854 of 32767 spare where 2474 was), 7521 -> 6353; S126's main candidate, round 1 and `--lambda 0.5` trial hold every bound, mop-up shipped or not; the readers follow (`S126_refit.py` `bounds`, `shares`, `tight`, its `space_reach` misread fixed; the screens' `headroom`), `adocs/data/S368_bounds.py` reads every bound another way and the compiler agrees in four configurations; accept (3) seen; INV-6, bench 4586026, `search_bench.py` and the two objects' code the parent's; no functional change
- S375  **certain at both controls (DEC-389): R - h 3023.17 at 10+0.2 and 3029.91 at 30+0.6 over sixteen anchors** -- twelve candidates by a rule fixed before any was ranked; ten installed, seven admitted by S152's probe unchanged (Inanis 1.5.0, Drofa 3.1.0, Marvin 3.5.0, Altair 3.0.0, Counter 3.7, Topple 0.7.5, Bread 1.6.0), Pingu 4.0.0 and Amoeba 3.1 rejected under A1 and Monolith 2 under A2, Halogen 8.1 and Mr Bob 1.0.0 not built; the claim's engine, shown to be `0178dd8`'s by four gates, played them 4676 games a control, 3 h 48 m at 10+0.2 and 11 h 30 m at 30+0.6, read in one sweep with the claim's games: R 3045.69, h 22.52 and R 3044.32, h 14.41; the interval covers less than its nominal 95 % (DEC-385 (2)); the first of DEC-384's three conditions for the end of phase one, not the start of phase two; `adocs/data/S375_ext_10_reading.txt`, `adocs/data/S375_ext_30_reading.txt`
- S370  **an engine is asked its name only after it has answered `uci`** -- `rating.sh`'s `identify()` and S152's `ask_id` and options capture send `quit` after `uciok`, the engine's end or five seconds, where `uci` and `quit` went in one write; Asymptote 0.8 and Daydreamer 2.0.0-pre2, refused on 2026-12-02 for answering nothing, are identified; `tests/test_rating_script.sh` cases 19 to 21, case 19 seen red first; the fastchess argument list is byte-identical in both modes (43 arguments), so DEC-143 owes no A/A; the nine anchors and S375's ten candidates answered through it (`42378ca`, DEC-383 (1))
- S152  **the claim: R 3034.87 over nine anchors at 10+0.2, met by DEC-258 (1); not certain by DEC-385** -- 6012 games of `0178dd8` (bench 4586026), 668 a pairing, no forfeit; the nine solves have sd 48.55, so h is 37.32 and the interval, 2997.55 to 3072.19, crosses the mark; the second control at 30+0.6 read R 3043.94, h 26.53, interval 3017.41 to 3070.48, with one anchor's single loss on time; both load censuses stand; reviewed before it was recorded (`adocs/audit/2026-12-03_claim.md`: the claim stands as its rule defines it, five findings, three closed by the record and two planned as S376 and S377); the report's trimmer drops and counts a third block (DEC-386); the owner's rulings on the phases and on what certain means are DEC-384 and DEC-385 (`2026-08-21_adversarial-F04`, `2026-12-03_claim-F01`, `-F04`, `-F05`)
- S376  **a load census is read only for the run it covers** -- `adocs/data/S152_load_census.py` `read` requires the run's start, end and process ids and refuses a census that stops more than 180 s before the run's end, names another process from the first game on, or holds no block of the run; the stages record the run's process ids in its preflight and take the end from its games file, so nothing is typed by the operator; a restart on a reused census path keeps its late-start allowance; red first on the finding's two reproductions and eleven new cases; S152's two censuses still stand with the recorded figures; `S375_reading.sh` takes the same check; launch and watcher lines unchanged; fast check one real defect, fixed first; no `src/` change (`2026-12-03_claim-F02`)

## Open

**2026-12-04: S375 read certain at both controls (DEC-389), R - h 3023.17 at 10+0.2 and 3029.91 at 30+0.6 over sixteen anchors, and is closed.** The interval covers less than its nominal 95 %, the set having been extended after the first interval missed (DEC-385 (2)). That is the first of DEC-384's three conditions for the end of phase one; the other two, the open points closed or moved to phase three by name with the code cleaned up, and the engine versioned, are what this list now serves, and nothing of a network starts before them. The machine: S379's oracle stages (frame A since 2026-12-04, then B and C); S368 lands, and S126's selection and guard follow it; S380's method and scripts are committed and its timed stages take a night, on the claim's harness; S371 lands after S380's games with its 1000-game A/A, S377 with it and S378 behind it. The two paragraphs after this one are the order's history up to 2026-12-03.

**Reordered 2026-12-03 on S152's reading and the owner's rulings of 2026-12-02 (DEC-384, DEC-385, DEC-386).** The claim read R 3034.87 at 10+0.2 and is met by DEC-258 (1). The owner's bar for the end of phase one is the whole interval at both controls, which 10+0.2 misses by 2.45, so the machine goes to S375: S370 before its installs (closed 2026-12-03), then the probes (S375's preparation and the census fix its reading passes through, S376, from the claim's review, `adocs/audit/2026-12-03_claim.md`, landed on 2026-12-03), the pooled reading at 10+0.2 and, on a pass, at 30+0.6. S126's refit goes beside and behind it on the filtered labels. S371, S377 and S378 wait for S375's last run, because the first two change scripts its runs pin and the third builds on the first. Phase one is then closed, not stopped (DEC-384): the triage of every entry below into finish now, move to phase three by name, or drop; the two studies the owner asked for, filed on 2026-12-03 as S379 (where the gauntlet's games are lost) and S380 (why the anchors disagree); and the release's own steps, which get their step files and their entries when this list is restructured on the owner's answers about the close-out's scope. The paragraph after this one is the order's history up to 2026-12-02.

**Reordered 2026-12-01 on S267's reading (DEC-372), after the two adversarial reviews of the same day (`adocs/audit/2026-12-01_plan_adversarial.md`, `adocs/audit/2026-12-01_adversarial.md`, DEC-364 to DEC-368).** The machine, as DEC-382 reordered it on 2026-12-02 after S369's H1: S152's claim on the engine as it stands, at both controls and on the extended anchor set, then S126's refit (DEC-371, DEC-381 (4)), then S127 while the network is parked (behind the first shipped net once the owner opens it) -- earlier whenever the machine would otherwise idle. Beside it, needing no machine: the documents and the fillers in compile windows. S102's screen, S266 and S133 are reserve since DEC-372 (1); S025 and S265, reserve files since S023's verdict 1 read H0 (DEC-258 (8), DEC-273), carry Open entries marked reserve, as S102's screen, S266 and S133 do. **The network stays parked until the 3000 mark (the owner, DEC-378, which voids DEC-377's reading):** the phase, the un-parking and the trainer were the owner's, were raised at S152's reading on 2026-12-02, and the first two were answered by DEC-384; the trainer is still open. **The audit of the tools and methods (`adocs/audit/2026-12-01_tools_methods.md`, twelve findings, four medium) is planned as S361 and S363 to S366**. S362 landed on 2026-12-01 and the methods study, S367, was written the same day (`adocs/methods_study.md`).

1. S126  **restarted 2026-12-03 on the filtered labels with mop-up frozen at its shipped weights (DEC-387): both fits, T0 and T1 at `--lambda 0.5`, hold every proof since S368 landed (stage one 29612 and 24079 of 32767) and gain on the held-out set; `select` chose T0 on 2026-12-04 (+0.00096203 +/- 0.00009033 at its own K per phase bucket, T1 +0.00091147) and the guard on the fresh sample passed for it (+0.00157327 +/- 0.00009970, 15.8 errors, within the fixed set's reading); the paste with its goldens and the one `{0, 5}` SPRT at 8+0.08 follow, its script amended by DEC-391** -- every shipped constant in the evaluation is refitted (DEC-371, DEC-376); phases 1 to 5 landed; the first candidate cannot be built into the engine and is not pasted (DEC-380), and two fifths of its gain was the echo of games the engine failed to win (DEC-381); it resumes on labels less every game whose result the conversion rule would change, its candidates read by `feasible` first
2. S384  filler (DEC-171), closed before an H1 of S126 lands (DEC-393 (4)) -- `adocs/data/S368_bounds.py --self-test` plants its `between` headers on fixed constants and not on the tree's: T0's paste puts the tree's past the forms before S368, so `test_s368_bounds` is red on the pasted tree (found by S126's paste chain, 2026-12-04)
3. S374  directly after S126 -- a 52-minute point at S126's boundary, beside DEC-258 (3)'s: the drift series gains a point against `81db9a3`, S267's HEAD, beside the one against `1680439`, the increment read at about +/-11 Elo instead of +/-25; moving the pin stays the owner's (methods study, proposal 6)
4. S379  **in progress since 2026-12-03, the owner's request of 2026-12-02: its method was committed before any game was opened, after four passes of an independent review; its oracle stages take the slots S126 and S375 leave (DEC-387's order kept)** -- where the gauntlet's games are lost, every chess statement from Stockfish or the tablebase: a stratified sample of S152's losses at both controls, its draws from positions the oracle calls won and a control of its wins; the decisive move found by rules fixed first, counted in categories fixed before any game is opened, each class sent to phase one (a defect reachable in play, DEC-171, with a reproducing position), to phase three by name, or to noise; fixes nothing (DEC-384)
5. S380  **in progress since 2026-12-04, the owner's request of 2026-12-02: its method was committed before any game file was opened, after 22 points of its implementer and four passes of an independent review; its Stockfish stage and its three timed stages cost about 10.2 hours (9.0 to 11.5), each under four** -- why the anchors disagree (Q 71.80 on 8 df at 10+0.2, 42.89 at 30+0.6): the list's ratings under this project's conditions (F05's overheads and tables), non-transitivity, the scale, adjudication and draw rate, the book and sampling, each tested on games that exist first and on new games (anchor against anchor, F05's conditions) only where the coordinator admits them; no reading re-read, no anchor added (DEC-385 (3)); a recommendation for the release's rating run goes to the owner in DEC-265's form
6. S364  filler (DEC-171), before S127's lane -- `tools/spsa_driver.py run` refuses a used directory and always ends on a marker (`2026-12-01_tools_methods-F05`, `-F06`)
7. S381  filler (DEC-171) -- `tools/gate_extra.sh` takes `OUT` out of the environment once it has read it: its documented `OUT=<dir>` run passes the variable to the stages' `fast` label, where `S152_reading.sh` refuses it and `test_s152_void_anchor` goes red in the sanitize and clang stages (found at S368's landing, 2026-12-04)
8. S382  filler (DEC-171), named in S126's pre-registration -- `ks_curve_reach` counts fifteen attackers of a type: the king-safety curve's overflow proof assumes at most ten knights, bishops or rooks and nine queens where `load_FEN` accepts fifteen of one type, so a weight vector can pass the assert and overflow (planted and seen under the sanitizer); not binding at HEAD (14709 of 46340 at fifteen a type) nor at S126's two fits (found by the review of S368's proofs, 2026-12-04)
9. S383  filler (DEC-171), named in S126's pre-registration -- `evaluate()`'s own width is proved or clamped: no compile-time proof holds its result inside the transposition table's 16-bit field or under the mate band (the asserts imply 33933 at HEAD; the release build clamps on store, a Debug build asserts); the largest value reached on 1.8 million aimed boards is 24693 (found by the same review)
10. S127  **behind S375 and S126 while the network is parked, behind the first shipped net once it is opened (DEC-372 (3)); whether it is played in phase one at all is with the owner** -- the last SPSA lane, over the whole search parameter set, and an independent SPRT of what it returns; verified at the harness and at 32+0.32 (DEC-368)
11. S373  filler, no machine, its CPU in compile windows -- the stopping rule is priced on the committed logs' printed LLR and a simulation of the latest A/A, and a rule that wins goes to the owner with its numbers; nothing changes before the owner rules (methods study, proposal 3; DEC-143, DEC-259)
12. S361  agent work, with S356 -- `fastchess.sh` decides an A/A from what reaches the binary and refuses a candidate that is not a Release build; `rating.sh` the same (`2026-12-01_tools_methods-F01`, `-F02`)
13. S356  filler (DEC-171) -- `fastchess.sh`'s identity check holds the stamp to its own test, as S349 made `rating.sh` (found by S349)
14. S363  agent work -- the harness resumes a match stopped under DEC-362 itself, with the binaries it started with and the same void checks (`2026-12-01_tools_methods-F04`)
15. S345  filler -- the tablebase format's feasibility check and a second profile audit; S129, S032 and S030 are kept, retired or replaced on it (`2026-12-01_plan_adversarial-F12`)
16. S348  filler (DEC-171) -- the SAN parser refuses illegal castling and keeps a full disambiguation (`2026-12-01_adversarial-F01`, `-F03`)
17. S350  filler (DEC-171) -- `tools/gate.sh <ref>` and `--build-parent` bench the tree they name (`2026-12-01_adversarial-F04`)
18. S351  filler (DEC-171) -- a `position` with an unknown base changes nothing (`2026-12-01_adversarial-F05`)
19. S354  filler (DEC-171) -- the UCI reader splits on tabs (`2026-12-01_adversarial-F08`)
20. S353  filler (DEC-171) -- a FEN fullmove number is read whole or refused (`2026-12-01_adversarial-F07`)
21. S355  filler (DEC-171) -- the rating tool's request names nobody and the list is fetched before the first game (found by S267's prep)
22. S357  filler (DEC-171) -- `datagen` reads the last position of a game stopped at its ply cap (found by S352)
23. S358  filler, documents and one archive pass -- finished runs under `.tuning/` go to the owner's archive, and the owner is shown what may leave the working disk (DEC-372 (4))
24. S359  filler (DEC-171), after S350 -- `tools/gate.sh` refuses the commit after a verdict until `plan.md`'s standing and cost sections are stamped at the ledger that verdict moved (S346's accept (4), DEC-375)
25. S365  filler (DEC-171), after S126 closes -- the tuner refuses a number it cannot read whole (`2026-12-01_tools_methods-F09`)
26. S366  filler (DEC-171), a night's run -- `build_release.sh` proves the binaries it ships are the commit it was run at (`2026-12-01_tools_methods-F12`)
27. S371  filler (DEC-171), **after S375's last run (DEC-385 (6)), followed by a 1000-game A/A (DEC-143)**; written on 2026-12-02, not yet run -- `rating.sh`, `fastchess.sh` and the probe stage end their engines on every exit path; a fastchess killed by a signal left ten engines at full speed on 2026-12-02 (DEC-383 (4))
28. S377  filler (DEC-171), with S371 after S375's last run -- `rating.sh` and `fastchess.sh` state the resign adjudication fastchess implements, and a run's record counts the decisive adjudications that fired without both engines agreeing on the loser (`2026-12-03_claim-F03`)
29. S378  filler (DEC-171), after S371 and S364 and before S127's lane -- `tools/spsa_driver.py` ends the engines of an iteration's match on every exit path, by S371's mechanism (found while S371 was written, DEC-386 (5))
30. S372  filler, after S371 and never landing while a run `fastchess.sh` or `rating.sh` serves is in flight -- every machine run leaves a row of its hours, and a runner starts a list's pre-registered stages one after another, so a night is used to its end and the record shows it (methods study, proposal 2; S347 (2); DEC-377 (4))
31. S032  use _pext_u64 for sliding attacks where BMI2 exists, keeping magics as fallback; competes with S345's findings
32. S030  move_t drops the moving piece and becomes 16 bits; competes with S345's findings
33. S129  three, four and five man tablebase probing, written from the format description, if an independent description exists; kept or retired on S345's answer
34. S102  **reserve, DEC-372 (1); phase 1 landed 2026-12-01** -- outpost and space terms in the evaluation, one family: the terms are in the tree at zero weight, 24 tuner columns, frozen in S126's fit (DEC-371); the screen and its SPRT return only by a decision; no screen script exists yet
35. S266  **reserve, DEC-372 (1)** -- a complexity term moves the endgame score toward or away from zero, never past it, by how likely the stronger side is to convert, never flipping its sign
36. S133  **reserve, DEC-372 (1)** -- the piece-square tables become king-relative
37. S025  **reserve, DEC-258 (8) and DEC-273: S023's verdict 1 read H0 and verdict 2 never ran** -- retry searching losing captures after the quiets; it waits on a capture history the tree does not hold, and no decision returns it
38. S265  **reserve, DEC-258 (8) and DEC-273: S023's verdict 1 read H0** -- a late capture or promotion that SEE does not call losing reduced on its own schedule by capture history, which the tree does not hold; no decision returns it
39. S029  **parked, DEC-054, DEC-179, DEC-378 and DEC-384 (2): nothing before phase one is closed; the claim read as met did not un-park it** — a perspective network evaluation trained on chesso's own self-play
40. S360  **parked with S029, DEC-378 and DEC-384 (2)** -- the network lane's step files written from the proposal's section 6, the owner's open choices restated whole
41. S311  **parked, DEC-342** — a comment rule in `AGENTS.md` and `tools/comment_budget.py`, which reports what breaks it and proves a comment edit left the code identical
42. S312  **parked, DEC-342** — the log-shaped comment blocks become what the code cannot say, with current values, read old against new
43. S313  **parked, DEC-342** — five steps after S312, comment tokens per step are measured again and the cleanup's verdict recorded, zero included
