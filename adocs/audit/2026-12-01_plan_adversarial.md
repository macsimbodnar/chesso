# Adversarial plan review — d10092f772fce3e6828116f7a7ff6d176cfc9375

Reviewed 2026-12-01 against `d10092f772fce3e6828116f7a7ff6d176cfc9375`.

Type: adversarial review of the future plan against the project's goals.
Report id stem: `2026-12-01_plan_adversarial`.

## Scope, and what this pass did

In scope: what the project says it will do next and in what order -- `adocs/plan.md`
(the goal, the standing, the order, the cost, the Open list), the three step files in
`adocs/plan_current/` and the fourteen in `adocs/plan_todo/` -- measured against what
the project says it is for (`CLAUDE.md`, `adocs/specs.md` "What is being built",
DEC-013, DEC-014, DEC-104). The record it is measured with: the generated ledger in
`adocs/plan.md`, `git log`, `adocs/data/S267_drift.tsv`, the rating records, the
completion stamps under `adocs/plan_done/`, and the decisions the open steps cite.
The seven earlier plan reviews under `adocs/audit/` and the plan findings of the
adversarial reports were read for their verdicts; mine on them are at the end.

Read only. A timed match (S124's part B, resumed 2026-12-01 00:29) held the
workstation throughout: nothing was compiled, no project binary, test, benchmark, fit
or match was run. Only file reads, `git` read commands, `grep`, `sed` and `awk`. No
external source was fetched; every published figure below is one the repository
already records, cited where it is recorded. No position, move or ending is judged
anywhere in this report.

Three things outside the commit were read and are named where used:
`adocs/status.md` is modified in the working tree (18 lines added at its top, the
2026-12-01 00:35 section; not part of `d10092f`); `.tuning/s124b_sprt_resume1.console`,
the running match's console (untracked, a reading in flight and not a verdict); and
`.moltke.local.md` (machine-local, uncommitted).

Every figure marked *arithmetic* is mine, from the recorded inputs named beside it,
and is not a measurement (DEC-019).

## Verdict in one paragraph

The plan is a careful machine for adding hand-crafted evaluation terms one family
at a time, and the record says that machine has done its job: by the plan's own
conversion the engine has stood at or about the 3000 mark since 2026-11-01, unread.
What the plan does not contain is anything for the moment that reading comes back at
or above the mark, anything at all for the 500 and more points between the mark and
the end goal, or a reason to keep spending the one scarce resource -- machine-hours
on a workstation that is off by day on many days -- on the low-priced tail of the
evaluation block while the plan's self-described cheapest large number (the refit,
on labels now known to have been wrong) waits sixth in line. Twelve findings: four
high, five medium, three low.

## Findings

Every finding carries `Status: open`, the evidence, what it puts at risk, and a
suggested resolution that is stated and not applied.

---

### 2026-12-01_plan_adversarial-F01 — high — By the plan's own conversion the engine has stood at the mark since 2026-11-01; the reading that would confirm or refute it has waited a month behind a family that read H0

Status: closed -- S267, 2026-12-01; no audit has re-run it since. Previously: planned -- S267, moved to S124's close by DEC-366

**Evidence.**

- The mark needs "about +234 on the list" from S240's 2766, and
  `adocs/plan_todo/S267_evaluation_block_checkpoint.md` (lines 17 to 31) converts
  that to self-play against `1680439` by the one recorded transfer:
  234 / 0.83 = **282** in total, of which 50 is credited to what follows the gate,
  hence the gate at 232.
- `adocs/data/S267_drift.tsv`, second row: 2026-11-01, head `8ffce9b` against
  `1680439`, 2000 games, **+293.62 +/- 17.15**. That is above the gate's 232 by more
  than three half-widths and above the *total* of 282 at the point estimate.
  *Arithmetic*: 2766 + 0.83 x 293.62 = 3010.
- After that row two more families landed on H1: S101 **+33.87 +/- 12.33**
  (`bc550ea`, 2026-11-01) and S122 **+19.44 +/- 9.07** (`1ffc96e`, 2026-11-05).
  DEC-360's own Context says the drift point predates both.
- Nothing that alters play has landed since. `git log` over `d10092f`: the last
  commit carrying a new `Bench:` total is `1ffc96e`, 2026-11-05 (`Bench: 4707943`);
  `96b70fc` and `5048611` after it are `No functional change`; `adocs/status.md`'s
  2026-11-13 sections still read bench 4707943. **The engine whose strength is
  unknown has not changed for 26 days.**
- The coordinator asked on 2026-11-11 and DEC-360 (2026-11-12) answered: the gate
  and one 10+0.2 gauntlet are read "once S124's bisection has closed and S102 has
  its verdict". Its rejected alternative, reading at once, was refused because
  "the point would be stale within days". It would not have been: S124's family
  read H0 the same day and nothing has landed.
- What the wait has cost so far, from the ledger and `adocs/status.md`: S124's
  family SPRT 1 h 35 m, part A 11 h 44 m, part B 4 h 47 m before the shutdown and
  running again now -- beside the screen, P1's SPSA and an A/A. What the reading
  costs: a drift point "about an hour" (S267) and a seven-anchor gauntlet of 4676
  games, **3 h 28 m to 3 h 40 m**
  (`adocs/plan_todo/S152_rating_checkpoint_after_search_block.md`, lines 47 to 53
  and 77 to 80).
- What still stands in front of it by the pre-registered caps: part B's remainder
  (41900 less the 10304 games the console showed at 00:36, about 15 h at 2110 an
  hour), part C at up to 19.86 h, S102's screen (whose script is not written:
  `adocs/status.md`, section "2026-11-13 07:30", says phase 2 "has no screen script
  yet"), S102's SPRT at up to 19.86 h and its bisection at up to 39.72 h.
- The conversion itself is soft, and that is part of the finding, not a defence of
  the wait. 0.83 was measured on summed SPRT point estimates, not on a drift match;
  the drift series' two rows read 1.43 and 0.65 of the point estimates landed in
  their intervals (*arithmetic*: 147.40 against 103.16 for S113, S131, S115, S116,
  S119 and S261; 146.22 against 225.96 for S283, S292, S293, S083, S135, S296,
  S121, S123 and S125). The mark sits inside what the arithmetic cannot resolve.
  The gauntlet is the only instrument on the machine that can.

**What it puts at risk.** Both directions. If the engine is past the mark, every
machine-hour since 2026-11-05 has gone to hand-crafted terms the owner's own DEC-138
records as superseded by the network, and each further family does the same. If it
is short -- the transfer of evaluation gains to the list has never been measured,
and `adocs/plan.md` line 66 put the plan "about 100 short" -- then the re-plan
S267 exists to trigger is a month late and still queued. Either way the most
valuable four hours on the plan are scheduled behind up to five runs.

**Suggested resolution.** Take the drift point and the 10+0.2 gauntlet at the next
free window -- part B's verdict -- before part C and before S102. HEAD is the right
tree: it is the tree every remaining step builds on. Pre-register the outcomes
first (F02).

---

### 2026-12-01_plan_adversarial-F02 — high — No rule says what happens when the early reading comes back at or above the mark; the un-parking decision is bound to S152, seven steps later

Status: closed -- S267, 2026-12-01; no audit has re-run it since. Previously: planned -- S267, its outcomes written by DEC-366 (3)

**Evidence.**

- S267's accepts (3) has two branches: G >= 232 "continues the order", G < 232
  stops it. There is no third.
- DEC-360 adds the gauntlet and disarms it in the same paragraph: "The early
  gauntlet is a reading, not the claim: S152 still decides that." Its outcomes are
  not pre-registered anywhere; S267's step file was last edited on 2026-10-08
  (`629d0b3`), names a gauntlet only as the form the owner turned down, and still
  excludes "any rating run, which is S152's".
- DEC-179 and `adocs/plan.md` lines 12 to 14: S029 "is un-parked by a decision taken
  when S152 reads the mark, not before."
- The Open list at `d10092f`, entries 4 to 10: between the early gauntlet and S152
  stand S266, S133, S126, S032, S030, S127 and S129. On the plan's cost table that
  is two evaluation families, two tuning verdicts, a 9-hour lane, two timings and
  a tablebase prober written from scratch.
- Two of those, S266 and S133, are evaluation terms. DEC-138, the owner's,
  2026-09-04: "The evaluation terms are hand-crafted refinements the parked
  network supersedes (DEC-054)". S133's own file, line 34: "The idea is the cheap
  end of what a network buys".
- The project's rule for every other run is the opposite. AGENTS.md MEASUREMENT:
  "A run's pre-registration states ... its abort rule beside the three outcomes"
  (DEC-143). A gauntlet with a +/-60 interval, read without stated outcomes, is
  the one measurement on the plan that can be argued either way after the fact.

**What it puts at risk.** A reading of 3000 or more with no written consequence
leaves the written order in force: weeks of evaluation work whose only stated
purpose was to reach a mark already read as met, and a second "claim" gauntlet at
the end to confirm it. A reading just under 3000 -- inside the interval, and where
F08's arithmetic puts an engine that is truly at the mark -- has no consequence
either.

**Suggested resolution.** Before the gauntlet plays, a decision that states three
outcomes and what each does to entries 4 to 11: at or above the mark (which of
S266, S133, S126, S127, S129 still run before S152, and whether the un-parking
question goes to the owner now); inside the interval below it; and short by more
than the interval. This is the owner's (DEC-179 reserves it) and the QUESTIONS
rule's form fits it.

---

### 2026-12-01_plan_adversarial-F03 — high — Nothing past the mark exists: the end goal, the own network, parallel search and phase two have no step that can start

Status: closed -- S343, 2026-12-01; no audit has re-run it since. Previously: planned -- S343

**Evidence.**

- The goal (`CLAUDE.md`, `adocs/specs.md` lines 8 to 19, DEC-104): "the strongest
  CPU chess engine in the world", "its own NNUE, or whatever supersedes it".
- The plan's only target: "At least 3000 on the CCRL Blitz scale, 1CPU entry,
  without a network" (`adocs/plan.md` line 19).
- The distance between them, from the repository's own readings. `adocs/specs.md`
  lines 96 to 100: hand-crafted engines one version before their first network
  read 3565, 3482, 3356 and 3346 on the same list. `adocs/data/S264_anchors.md`:
  the list read 2026-10-12 has 2625 1CPU entries and **466 of them sit between
  2840 and 3210**. The mark is the middle of the list; the goal is its top, and
  the top is network engines.
- What exists for the distance:
  - S029, the network: 45 lines, last edited 2026-08-13 (`190849c`), parked. It
    names an architecture and a provenance rule. It states no corpus size, no node
    budget, no trainer design, no acceptance beyond "an SPRT", and nothing on what
    becomes of the hand-crafted evaluation, its tuner or the goldens tied to its
    constants. *Arithmetic* from the one recorded datagen rate
    (`adocs/plan_done/S082_datagen_qsearch_leaf_labels.md`, line 1207: 600 games in
    192 s at 100000 nodes a move, 61284 positions): about 1.15 million positions an
    hour, so 100 million positions at that budget is about 87 machine-hours. S029
    does not say whether it needs 10 million or a billion.
  - Parallel search: no step, by DEC-175, which also files the "published default"
    Lazy SMP under phase two.
  - Phase two: "has no steps yet" (`adocs/plan.md` line 10; `adocs/specs.md` line
    873).
- The phases no longer partition the work. `adocs/specs.md` line 25: phase one is
  "to reach the level the published literature describes". The network and Lazy
  SMP are both published literature; DEC-179 puts the first "after the mark" and
  DEC-175 puts the second in phase two. So the mark ends neither phase by its
  definition, and what follows it has no home in either.
- The agent lane has capacity that is not pointed there. Ninety step files carry
  a `done:` date on or after the 2026-10-08 rewrite; fifty-six of them (the S273
  to S342 range less the six that carried a verdict or a relanding) are tool,
  guard, fixture, diagnosis, comment and document steps by their goal lines.
  DEC-260 already lets src/ work be written in a worktree while a match plays.

**What it puts at risk.** The day the mark is read, the Open list holds a parked
sketch and three parked comment steps. The machine and the agents either stop or
drift into more hand-crafted work, which is the "drift" `CLAUDE.md` says the
phase transition must not be. And the step the goal depends on most is the one
with the longest lead time: a corpus, a trainer, inference code, and a training
run only the owner may start (DEC-015).

DEC-054, DEC-175 and DEC-179 are the owner's and are not reopened here. The
finding is that their consequence -- an empty plan on the far side of the mark --
has no step, and that preparing it costs no machine time.

**Suggested resolution.** One documents-only step now, in the agent lane, that
turns S029 into a costed proposal for the owner: corpus size and node budget from
the measured datagen rate, the trainer (built here, by S029's own text) and what
it needs of the workstation's GPU, the inference and accumulator work, the
acceptance run, the fate of the hand-crafted evaluation's goldens, and where Lazy
SMP sits. It decides nothing and un-parks nothing.

---

### 2026-12-01_plan_adversarial-F04 — high — Six landed fits rest on labels DEC-349 found wrong in a fifth of rows; their repair, S126, is sixth in the order, behind three families screened against those frozen constants

Status: closed -- S126, 2026-12-12: the full refit on the law-correct corpus, its own SPRT, H1 on 2026-12-05, landed in d011b158 (adocs/data/S126_sprt.log); the screens the resolution also names, S102, S266 and S133, were not taken: DEC-394 (4) carried all three out of phase one by name, so none has had its screen taken, against the refit's constants or the frozen ones. Previously: planned -- S126, moved ahead of the evaluation tail by DEC-367

**Evidence.**

- DEC-349 (2026-11-03): `datagen` scored a draw at any two-fold repetition, so
  "the old rule relabelled 22.79 % +/- 0.86 of all games" and 19.74 % of root
  rows "carry 0.5 where the game's result is 1 or 0". Its own Why: "A fifth of
  the rows wrong in a direction that mostly agrees with the row's own score is a
  bias, not noise. A part kept or dropped against it, and the constants it ships,
  are fitted to the old rule and not to chess."
- DEC-349 (4): "The fits that landed on S083's corpus (S083, S135, S121, S123,
  S125, S101) stand". Those are the ledger's +116.07, +5.88, +19.26, +49.19,
  +22.89 and +33.87. Its Rejected: "Regenerating S083's corpus and refitting the
  landed families now: their SPRTs stand, and S126 is the refit."
- S126 is entry 6 of the Open list, behind S124's bisection, S102, S267, S266 and
  S133. Its own file, line 32: "This is the cheapest large number on the plan and
  it costs no engine code." The record agrees: refits measured +21.10 (S065),
  +26.68 (S076) and +116.07 (S083, 16 minutes of SPRT).
- What it needs exists. The law-correct corpus: S122's regenerated one, 6307294
  rows from 137991 games (`adocs/plan_current/S266_complexity_term.md`, line 47).
  The trace tuner: S262, done.
- Meanwhile every screen fits one new term "with every other constant frozen"
  (DEC-259 (a)) -- on the corrected corpus, against constants fitted to the
  uncorrected one. Two screens have run that way. S122 read H1. S124's screen
  kept F1 at d +0.00368 against a margin of 0.0000282 and F2 at +0.001851 against
  0.0000209 (`adocs/plan_current/S124_endgame_scaling_factors.md`, section
  "2026-11-11: the screen's reading"), 130 and 89 times the margin, and the
  family then played **-13.23 +/- 8.24**. Nothing in the record separates the
  term from the frozen constants' label bias it was fitted against. S102, S266
  and S133 are queued to be screened the same way.
- AGENTS.md BUGS: "A known defect in the tree contaminates every measurement
  taken after it." DEC-171 scopes that to a defect "able to move a reported
  score"; six families' constants are every reported score.
- S126's and S133's step files still name the corpus DEC-349 retired (F11).

**What it puts at risk.** The three remaining screens, each of which can keep or
drop a term for absorbing a bias that the refit would remove; and the measured
strength itself, by whatever the refit is worth, for as long as it waits.

The plan's reason for the order is stated and real: a refit "once the search
that consumes them has stopped moving", and before S133 it would have to be
repeated. A repeat costs one more fit and one more SPRT. S124's bisection has
cost more than that already.

**Suggested resolution.** Run the full refit on the law-correct corpus next after
the reading of F01, as its own SPRT, and screen S102, S266 and S133 against its
constants. Price it honestly (F10): S083's paste needed three further verdicts
before it could land.

---

### 2026-12-01_plan_adversarial-F05 — medium — S124's bisection plays on against the family's own arithmetic, on an instrument the step says distorts the term, with an owner's question open that would void the run in progress

Status: closed -- DEC-364 and DEC-365, 2026-12-01

**Evidence.**

- The family: **-13.23 +/- 8.24** in 3310 games (`7f3acee`). Part A, mop-up alone:
  **-0.27 +/- 2.95** in 24760 games, 11 h 44 m (`390a043`). Part B, F1's three
  cells: -1.99 +/- 4.68 at 10304 games, LLR -2.28 of -2.94
  (`.tuning/s124b_sprt_resume1.console` at 2026-12-01 00:36; in flight, untracked,
  not a verdict). Part C, F2's ten cells, is pre-registered next at `{0, 5}`, cap
  41900 games, 19.86 h.
- *Arithmetic*: if the parts add, what is left for part C is about the family
  less A less B, near -11. Early stopping biases the family's figure (DEC-063)
  and parts need not add. But the only thing that speaks for F2 is the screen
  that kept it, and the screen kept the whole family that then lost; nothing
  measured in play points to a positive F2, and the step's own design note
  expected the tablebase guard to refuse it
  (`adocs/plan_current/S124_endgame_scaling_factors.md`, line 512).
- DEC-259 (c) orders the bisection on any H0 and has no rule for a family that
  reads significantly negative, or for stopping when the remaining part's implied
  effect is negative.
- The instrument. The same file, lines 519 to 521: "The adjudication reads the
  engines' own scores: a factor below 400 cp on a won ending postpones the
  two-sided resign". `fastchess.sh` line 317 resigns at 400 cp and draws at 10 cp
  on the engines' own scores. A term that scales the reported endgame score
  changes when its own games are adjudicated. No pre-registration for parts B or
  C reads the adjudication shares by side.
- The open question. `adocs/status.md`, section "2026-11-13 07:00": does mop-up
  ship anyway for its conversions; option (a) ends "parts B and C then replay
  against the new tree". It has been open since 2026-11-13 and part B was resumed
  on 2026-12-01 without it.

**What it puts at risk.** Up to 15 more hours of part B and 19.86 of part C for a
family whose best recorded outcome is zero, in front of F01's reading; and part
B's 10304 games if the owner answers (a).

**Suggested resolution.** Close S124 at part B's verdict by a decision: part C is
not played unless part B reads H1, the family is recorded at its identity, and
the cells stay free for S126, which "frees every cell and its own verdict reads
them" (the step's own words). Put the mop-up question to the owner before any
further S124 run. Amend DEC-259 (c) with a stop rule.

---

### 2026-12-01_plan_adversarial-F06 — medium — The three evaluation steps left each forecast zero in their own files, at bounds that cannot resolve what they forecast

Status: closed -- DEC-367, 2026-12-01

**Evidence.**

- S102 (`adocs/plan_current/S102_outposts_and_space.md`, lines 42 to 49): "Both
  terms are known to fit well and to be worth little on their own ... A verdict
  of zero is the expected outcome for at least one of the two".
- S133 (`adocs/plan_todo/S133_king_relative_psqt.md`, lines 80 to 100): the only
  per-feature figures located are +2.86 +/- 2.33 and +1.69 +/- 1.36, which "needed
  32 to 107 thousand games to resolve", and two failures; "#2657 is the closest
  located analogue to this step and it failed", -2.79 +/- 3.30. The step costs an
  accumulator rebuild at every bucket crossing, the one place INV-4 "could
  otherwise lose silently".
- S266: "a reserve candidate with no published figure" (its Why); on H0 no
  bisection (DEC-352, Q7); its design readings were taken "at K 1.3578, refit at
  S124's twelve cells", cells that did not land.
- The bounds. `adocs/plan.md` lines 246 to 254: at `{0, 5}` a truth at the
  midpoint, 2.5 nElo, expects 41861 games and "meets the cap before it meets a
  bound". The ledger: four runs ended that way -- S236 v2, S112, S022 v2 and S114
  v2, **76 h 20 m** between them for no verdict.
- The order was built highest-priced first (`adocs/plan.md` lines 135 to 146), so
  what is left is by construction the low-priced end. The record follows the
  pricing: the five families taken for their price read +19.26 to +49.19 (S121,
  S123, S125, S101, S122); the two taken first for being cheap read +5.88 in
  6 h 17 m (S135) and -0.66 in 9 h 46 m (S136); the first of the tail, S124, read
  -13.23.

**What it puts at risk.** Three slow-class runs at the ledger's mean of 8 h 27 m,
up to 19.86 h each, plus S102's two-part bisection, for terms whose own files
price them at or below the harness's resolution -- and each landing re-derives
the goldens and fixtures the last four families each took days over.

**Suggested resolution.** Let F02's decision say whether S102, S266 and S133 run
at all. If they do: after the refit (F04), and with each pre-registration stating
the smallest effect the run can resolve beside the effect the step file forecasts.

---

### 2026-12-01_plan_adversarial-F07 — medium — Every verdict is still taken at one short control, and the record has since produced the failure the 2026-08-21 audit described

Status: closed -- DEC-368, 2026-12-01; the block's 32+0.32 reading is S267's

**Evidence.**

- The four dual-control readings on record, harness verdict against the fixed
  1000-pair match at 32+0.32:

  | what | 8+0.08 | 32+0.32 |
  |---|---|---|
  | S085's vector (S151) | +21.02 +/- 9.86 | +11.99 +/- 11.57 |
  | S109's block (`adocs/data/S109_ltc.log`) | +46.90 +/- 15.43 | +30.65 +/- 12.11 |
  | S261's vector (`adocs/data/S261_ltc.log`) | +59.78 +/- 16.52 | +33.46 +/- 10.89 |
  | S099's correction | **-3.47 +/- 5.03, H0** | +8.34 +/- 10.20, then **+8.51 +/- 6.70, H1** (S283) |

  The three tuned or pruning blocks read 0.57, 0.65 and 0.56 of their harness
  figure (*arithmetic*; the harness figures are early-stopped and run high,
  DEC-063). The one single feature tested at both controls **reversed sign** and
  was relanded.
- DEC-286 closes the door behind it: "The harness stays 8+0.08 for every other
  verdict; this is one exception, by the owner, for one pair."
- The longer estimate on H0 was booked for S099 and S261 only (DEC-270 (3),
  DEC-269). S023's capture history read H0 at the harness the same week, -3.80
  +/- 5.18, and took S025 and S265 to the reserve with it: "No 32+0.32 estimate is
  booked: the pre-registration names none"
  (`adocs/plan_done/S023_capture_history.md`, line 1256). Its ordering half, the
  published use, was never played (DEC-273). S231, S235, S236, S237 and S238 are
  H0 at the harness, and none of their files mentions the longer control.
- S127, the last lane, is sized like S261's: fitted at 2+0.02, verified at
  8+0.08. The claim is read at 10+0.2 with Hash 128 and the list plays
  "equivalent to 2'+1".
- No reading at any second control exists for the evaluation block at all: the
  +116 refit and six families.
- `2026-08-21_adversarial-F03` quoted the published record on exactly this and is
  `closed` by S151 and DEC-202's block-boundary estimate, which covers blocks
  that moved pruning parameters and no single-change H0.

**What it puts at risk.** Features dropped at the harness that gain where the
claim is read, and tuned vectors banked at nearly twice what they are worth
there. Both bias the plan's arithmetic in directions it does not correct for.

**Suggested resolution.** Make DEC-270 (3) the rule and not the exception: a
search feature that reads H0 at the harness gets the 1000-pair estimate at
32+0.32 (3 h 45 m, `.moltke.local.md`) before it is closed. Verify S127's vector
by SPRT at the longer control, as S283 did. Take one 32+0.32 reading across the
evaluation block beside F01's gauntlet; S267's accepts (4) already owes it.

---

### 2026-12-01_plan_adversarial-F08 — medium — The claim is an anchor mean, and on the project's own compression figures the manifest reads a true 3000 as about 2964 to 2981 -- and reads differently on five anchors than on seven

Status: closed -- S267, 2026-12-01; no audit has re-run it since. Previously: planned -- S267, DEC-366 (2)

**Evidence.**

- DEC-258 (1): the mark is met when the "anchor-mean point estimate" at 10+0.2
  reads 3000 or more. `adocs/plan.md` lines 22 to 26: the interval, the anchor
  spread and the second control "qualify the claim; they do not move the bar".
- DEC-077 and `adocs/specs.md` (lines 88 to 93): "the solved rating rises
  monotonically with the anchor's own rating ... across a CCRL span of 440 Elo
  the measured differences span 375.3, a ratio of 0.853." S240 repeats the shape
  (`adocs/data/rating_2026-09-27_S240_ccrl_blitz.md`): 2762.0 against the 2388
  anchor, 2796.7 against the 2830 one, a ratio near 0.92 on those endpoints
  (*arithmetic*).
- S264's manifest: 2389, 2568, 2663, 2714, 2830, 2987 and 3153
  (`adocs/data/S264_anchors.md`). Five of seven are below the mark; the mean is
  2757.7.
- *Arithmetic*, assuming the compression is linear in the anchor's distance: an
  engine truly at 3000 solves to anchor + c x (3000 - anchor) against each, and
  the mean is 2757.7 + c x 242.3 -- **2964** at 0.853 and **2981** at 0.92. On
  S240's five anchors (mean 2632.8) the same engine reads 2946 and 2971. So the
  bar sits 19 to 36 below a true 3000 on the new manifest, and adding two anchors
  moved it by 10 to 18.
- S152 answers compression with a second control, whose choice is still open
  among five (6.9 to 28.4 h) and which by DEC-258 does not move the bar. DEC-360's
  early gauntlet is the standing control only.

**What it puts at risk.** The one number the phase transition hangs on moves
with which anchors are in the file, by an amount comparable to a whole evaluation
family, in a known direction, and the decision that fixed how the claim is read
was taken before the manifest was chosen. A reading of 2975 could be an engine
at the mark.

**Suggested resolution.** Report, beside the anchor mean, the fitted line of
solved rating against anchor rating and its value at 3000, and the mean over the
anchors within a stated distance of the mark. Whether either moves the bar is
the owner's; pin the manifest by decision before the first reading that counts.

---

### 2026-12-01_plan_adversarial-F09 — medium — The cost section assumes 18 machine-hours a day; the ledger shows 3, then 18 dark days; no step owns measurement capacity

Status: closed -- S347, 2026-12-01; no audit has re-run it since. Previously: planned -- S347

**Evidence.**

- `adocs/plan.md` lines 236 to 238: "roughly 250 to 320 machine-hours, 14 to 18
  days at 18 hours a day."
- The record. Twenty-three verdicts landed between 2026-10-11 and 2026-11-13,
  109 h 27 m of play by their `Wall` lines (*arithmetic* over `git log`): **3.0
  hours a day** over the 36 days since the rewrite. Lanes, datagen, fits, screens
  and readings are not in the ledger and are totalled nowhere in the tree, so the
  true figure cannot be audited; DEC-349 alone priced about 48 h of them.
- Then nothing: `d10092f` is dated 2026-11-13 12:15 and the next game was played
  2026-12-01 00:29 (working-tree `adocs/status.md`). Fifty-four days after a plan
  priced at 14 to 18, the order stands at the eighth of eleven families.
- DEC-362's Context: "The workstation is off by day on many days, so a run at
  the cap could never finish under that precedent." DEC-363: another session's
  load reached a verdict run unseen. S082's pool was cut by a power loss.
- AGENTS.md MACHINE and `adocs/specs.md` line 817 both say measurement capacity
  is the binding constraint on the plan. No open step, reserve entry or decision
  proposes adding any: `grep` over `adocs/plan_todo/`, `adocs/plan_current/` and
  `adocs/decisions.md` finds no second machine, rented cores or distributed
  harness.
- Scale against the goal. By the plan's own run-length table, `{0, 5}` at the
  midpoint is 41861 games; the same formula at `{0, 2}` is 6.25 times that,
  about 262000 games or 124 h here (*arithmetic*). The ledger's slow class
  already holds 40 of 66 runs, and what the remaining steps forecast of
  themselves (F06) is of that size.

**What it puts at risk.** Every schedule the owner reads off the plan, by a
factor of three to six; and beyond the mark, the ability to measure at all.

**Suggested resolution.** Restate the cost section in calendar terms from the
observed rate, and record non-ledger machine hours where the ledger can total
them. Put capacity to the owner as a question with its options priced.

---

### 2026-12-01_plan_adversarial-F10 — low — The cost and standing sections are not re-derived as DEC-136 requires, and S126 is priced at one verdict where its precedent took four

Status: closed -- S346, 2026-12-01; no audit has re-run it since. Previously: planned -- S346

**Evidence.**

- DEC-136: both lines "are re-derived in the completing commit of every step
  that lands a verdict". `git log -L222,238:adocs/plan.md`: the cost paragraph
  was last touched on 2026-10-08 (`629d0b3`) and once on 2026-11-01 for S118's
  row. It still prices all 19 to 27 verdicts of the whole plan, and its "168 to
  239 hours" and "120 to 171" imply class means of about 8 h 51 m and 6 h 19 m
  where the generated paragraph below it now prints 8 h 27 m and 5 h 47 m.
- "Where chesso stands" is headed "Stale since 2026-11-01" and its arithmetic
  table still lands "near 2900, about 100 short", priced from "+48 to +61" for
  the evaluation block against the +150.53 of point estimates the ledger since
  records for six families, and a further +116.07 for S083's refit, which the
  table did not price at all.
- The cost table prices part D at "S126, S127's verification: 2". S083, the
  precedent refit, took its own 16-minute SPRT and then S289 (4 h 3 m, H0), S292
  (11 h 7 m) and S293 (5 h 7 m) before it could land: DEC-305, "S083's paste hides
  a mate the parent finds". **20 h 17 m** of verdicts the table does not carry.

**What it puts at risk.** This is `2026-09-04_plan_review-F03` and `-F04` again:
the fix holds in form and the numbers have aged out from under it.

**Suggested resolution.** Re-derive both at F01's reading, for the remaining
entries only, with S126 priced on S083's record.

---

### 2026-12-01_plan_adversarial-F11 — low — Four open step files contradict decisions that moved them, and two pending files are outside the Open list

Status: closed -- S344, 2026-12-01; no audit has re-run it since. Previously: planned -- S344

**Evidence.**

- S267, accepts (3): "taken after S133 and before S126". DEC-360 moved it ahead
  of S266 and S133 and added a gauntlet; the file is unchanged since 2026-10-08,
  its accepts name no gauntlet and its excludes rule out "any rating run", so
  nothing states what completes one.
- S126: "a fit over the corpus S082 and S083 produce", "held-out loss read on
  S082's fixed validation set". DEC-349 (5) and (6): S126 reads a corpus S331's
  datagen wrote and S082's views "are read by no new fit".
- S133, accepts: "every entry is fitted on the S082 corpus". Same.
- S266 sits in `adocs/plan_current/` since 2026-11-05 with phase 1 "built on
  S102's landed tree", which does not exist; no `paused_by:`. Three files are in
  `plan_current/`.
- `adocs/plan.md` line 365: "Every pending step file appears as an Open entry".
  S025 and S265 are in `adocs/plan_todo/` and in no Open entry; they are named
  under "Reserve with a step file".

**What it puts at risk.** An implementer briefed from the step file, as the
AGENTS rule requires, builds to accepts a decision has overtaken.

**Suggested resolution.** A dated amendment in each file; an Open entry or a
stated exemption for the two reserve files.

---

### 2026-12-01_plan_adversarial-F12 — low — The tail of part D is three steps priced at or below what the instruments resolve, and S129's free feasibility check has not been made

Status: closed -- S345, 2026-12-06; no audit has re-run it since. Previously: planned -- S345

**Evidence.**

- S129: its own file calls the ratio "the worst on the plan"; the only
  three-man figure located is "0 Elo"; and "Its first act is the feasibility
  check -- whether an independent description of the compressed format exists".
  That check is documents only and has waited since 2026-10-08. Its SPRT is to
  run "with adjudication off", a harness change that owes an A/A (DEC-143), and
  `rating.sh` line 97 adjudicates the gauntlet that reads the mark the same way.
- S032: "about 1 % of perft". S030: "1-3 %", "risk is medium and wide rather
  than deep -- it touches six areas". DEC-266: on this machine a speed verdict
  under 2 % is read against an A/A floor and gains "under about 0.5 % become
  unmeasurable". S270's link-time optimization, which the 2026-10-08 performance
  audit forecast at 1.2 to 1.7 %, measured 1.59 % slower here.
- What did pay: the 2026-10-08 performance audit's two profile-led findings,
  +7.16 % (S268) and +2.09 % (S269), and S118's pawn cache at about -6.4 % cycles.
  Since that audit four families have added +3.22, +4.96, +3.20 and +4.06 % to
  the evaluation's cost (S121's, S123's, S125's and S101's stamps).

**What it puts at risk.** Little machine time; mostly agent time and, for S030,
a wide change to move ordering's keys just before the final lane and the claim.

**Suggested resolution.** Make S129's feasibility check now and retire or keep
it on the answer. Replace S032 and S030's slot with a second profile audit of
the heavier evaluation, and let its findings compete with them.

---

## Checked and clean

- S267's threshold was fixed before any evaluation result: the file's only
  commit is `629d0b3`, 2026-10-08; the first family verdict is S135's,
  2026-10-26.
- Every Open entry names an existing step file, and "Done recently" names five
  files that are in `adocs/plan_done/`.
- The ledger table's last 23 rows agree with the DEC-220 blocks in `git log`
  for the verdicts since 2026-10-08, by wall time, Elo and verdict.
- S030's, S032's and S025's accepts are outcome-neutral and carry the INV-6
  clause, as the earlier reviews asked.
- The step files cite no other engine's constant as a seed in the passages read
  (S102, S133, S266, S265); a full provenance pass was not made.

## Verdicts on prior findings

Read from each report's own text and `Status:` line; none could be re-run,
since re-running needs a build. All seven plan reviews show every finding
`closed` or `accepted` (moved by S328, 2026-11-03).

### Plan reviews

- **2026-08-13_plan_review** (nine), **2026-08-13_plan_review.2** (nine),
  **2026-08-16_plan_review** (ten), **2026-08-20_plan_review** (eighteen):
  closed, and almost all concern step files now in `adocs/plan_done/`, which
  cannot regress. The four that touch a still-open file hold as read:
  `2026-08-13_plan_review-F03` and `-F04` (S030 and S032 discharge INV-6; S032 is
  measurable here), `-F08` (S030 no longer requires a positive gain),
  `2026-08-13_plan_review.2-F03` (S030 splits the sites) and `-F04` (S025's gate
  is outcome-neutral). **Stand closed.**
- **2026-09-04_plan_review-F03** (the cost line) and **-F04** (the Elo
  arithmetic): closed by S182 and S183. The mechanism they asked for exists and
  the per-verdict means are generated. The totals and the standing have not been
  re-derived for 23 verdicts. **Closed as filed; the class recurs as F10 here,
  and the calendar half as F09.**
- **2026-09-04_plan_review-F06** (block 3 ordered by unsourced figures): closed
  by S185 and S186; the open files read (S102, S129, S133) carry sourced figures
  and say where there is none. **Stands closed.** What the sourcing shows is F06
  here.
- **2026-09-04_plan_review-F01, F02, F05, F07 to F10**: closed against files now
  done or re-seeded; not re-read. **Unchanged.**
- **2026-09-12_plan_adversarial-F01** (S151's book) and **-F02** (the build
  stamp): closed by S151 as run and by S228. **Unchanged, not re-run.** That
  report's coordinator-added note -- the mark "does not make that milestone a
  proxy for the current world-leading CPU frontier" and a later phase-transition
  decision "should specify hardware, threads, time controls" -- produced no
  step; it is F03 here.
- **2026-09-19_study_review** (seventeen): closed by DEC-221, DEC-222 and
  corrections in place. F07's recorded risk, that "a real longer-control gain
  can read zero or negative at 8+0.08", has since happened once in this
  repository (S099). **Stands closed; see F07 here.**

### Adversarial findings that are plan findings

- **2026-08-21_adversarial-F03** (single-control verdicts): `closed` by S151 and
  DEC-202. The rule that closed it covers block boundaries and no single-change
  H0, and the record since holds one sign reversal between controls and three
  shrinks. **Reopen in substance: F07 here.**
- **2026-08-21_adversarial-F04** (no absolute checkpoint): `planned -- S152`.
  S240 took the checkpoint the finding asked for on 2026-09-27, and DEC-360
  books a second. The line still reads planned. Thirty-two ledger rows follow
  S238, the last before the build S240 rated, with no absolute reading.
  **Planned stands; the delay is F01 here.**
- **2026-09-10_adversarial-F15** (no parallel search): `accepted`, DEC-175, which
  asks a later audit to cite it. Cited in F03. **Unchanged.**

## What I would do instead, ranked

Each with what it costs and what it leaves unmeasured.

1. **Read the mark now, with its outcomes written first** (F01, F02). At part
   B's verdict: a decision stating the three outcomes, then one drift point and
   one seven-anchor gauntlet at 10+0.2 on HEAD.
   *Costs*: about 1 h and 3 h 30 m of machine, and the owner's ruling on the
   outcomes. *Leaves unmeasured*: the second control; the anchor-mean's bias
   (F08), unless the per-anchor line is reported with it; how drift Elo converts
   to list Elo beyond this one pair of readings.

2. **Close S124 at part B and ask the mop-up question before any further run**
   (F05). Part C is not played unless B reads H1; the cells stay free for the
   refit.
   *Costs*: nothing. *Leaves unmeasured*: F2's cells alone at the harness (the
   refit's verdict reads them jointly), and mop-up's conversions in play, which
   only the owner's option (c) -- a run with resignation off, up to 20 h and an
   A/A -- would measure.

3. **Run the refit on the law-correct corpus next, ahead of S102, S266 and
   S133** (F04). S122's regenerated corpus and S262's tuner exist.
   *Costs*: the fit, one `{0, 5}` SPRT (16 minutes if it is large, 19.86 h at the
   cap), and on S083's precedent up to 20 h of guard verdicts; a second, smaller
   refit later if any of the three families lands after it. *Leaves unmeasured*:
   which of the six families' constants carried the label bias; the three
   families themselves.

4. **Then the search lane, verified at both controls** (F07). S127 moved up
   behind the refit: the search's parameters were last fitted on 2026-10-14,
   before a refit and six families changed the evaluation they are margins
   against.
   *Costs*: about 9 h of lane, one harness SPRT, and one SPRT at 32+0.32 on
   S283's form (S283 took 8 h 48 m; worst case about 19 h). *Leaves unmeasured*:
   the axes any later step adds, which is why the plan put the lane last; a
   further lane after the network would be needed in any case.

5. **Start the documents-only proposal for the far side of the mark** (F03), in
   the agent lane, beside items 1 to 4.
   *Costs*: agent time; no machine, no decision pre-empted. *Leaves unmeasured*:
   everything about the network until the owner trains one.

6. **Let the reading decide the evaluation tail** (F06). S102, S266 and S133 run
   only if item 1's decision says the mark is still short, and then against the
   refit's constants.
   *Costs*: nothing if they are dropped; if kept, three slow-class runs.
   *Leaves unmeasured*: three terms other engines carry and this one does not.
   That is a coverage gap, recorded as DEC-138 already records twenty-odd others.

7. **Make the longer-control estimate the rule for a search H0** (F07), and take
   one 32+0.32 reading across the evaluation block beside item 1.
   *Costs*: 3 h 45 m a time. *Leaves unmeasured*: the features already closed at
   the harness alone (S023, S231, S235, S236, S237, S238), unless a re-plan picks
   one up.

8. **Put capacity to the owner** (F09) and restate the cost section from the
   observed rate (F10).
   *Costs*: the owner's time, and whatever a second machine or rented cores cost;
   any new machine owes DEC-143's A/A. *Leaves unmeasured*: nothing; it is the
   measurement.

9. **Housekeeping** (F11, F12): amend S267, S126, S133 and S266; make S129's
   feasibility check; swap S032 and S030 for a second profile audit.
   *Costs*: agent time and an hour of timings. *Leaves unmeasured*: PEXT and the
   16-bit move on this machine.

## Limitations

- Nothing was built or run. No test, node count, timing or match in this report
  is mine; every number is quoted from the tree or is arithmetic on quoted
  numbers, and is marked.
- The 2997-line S124 file, the 794-line S102 file and `adocs/decisions.md`
  (17689 lines) were read by section and by decision id, not whole. The older
  plan reviews were read for titles and status lines; their bodies only where a
  still-open step is concerned.
- F01's and F08's arithmetic rests on ratios the project measured once each
  (0.83; 0.853 and about 0.92) and on a linear reading of the compression. They
  show which way the unknown points and that the gauntlet resolves it. They are
  not a rating.
- F04 does not show that the label bias cost strength, only that the record
  cannot rule it out and that the repair is the plan's own cheapest step.
- Part B's figures in F05 are a console reading of a run in flight and will
  have moved by the time this is read.
- Non-ledger machine hours (lanes, datagen, fits, screens) are not totalled in
  the tree, so F09's three hours a day is a floor on use, not the use.
