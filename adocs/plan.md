# Plan

The strongest CPU chess engine in the world — MIT-licensed, nothing
copy-pasted, every change proved by SPRT — in C++20, bitboard based, built on
the `achesso` branch to find out what AI-driven development can produce
(DEC-013, DEC-104). See `specs.md` for what it must do and what it is today.

**This list closes phase one: the engine without a network (the owner, DEC-384).** Phase one ends when three things
hold together (DEC-384 (1)). The rating is certain: **met on 2026-12-04** (DEC-389), the whole 95 % interval at or
above 3000 at 10+0.2 and at 30+0.6 over sixteen anchors -- in the reading's words, "the anchors were extended because
the first interval missed 3000, so this interval covers less than its nominal 95 %; no correction is applied
(DEC-385 (2))". The open points are closed, or carried out of phase one by name -- to phase three, or, for S127 and
what rides with it, behind the first shipped net -- with the code cleaned up: parts I to IV of the Open list, applied
from the owner's rulings of 2026-12-04 (DEC-392) by DEC-394. And the engine is versioned: 1.0.0, part III. **Phase
two adds the network**, and nothing of it starts before phase one is closed (DEC-378 with DEC-384 (2)): S029 and
S360 sit in part V and are not planned further; when it opens the agent builds the trainer and the data and the
owner runs the training (DEC-015 as amended by DEC-041), and its first question, the trainer and its dependency, is
the owner's. **Phase three re-evaluates what phase one carried to it**, by name in part IV, on the network engine,
and then holds the experiments DEC-014 called its second phase and the parallel search DEC-175 deferred (DEC-392
(5)). A transition between phases is a decision recorded when it happens (DEC-014); S392 records this one.

## The goal, and how it was read

**At least 3000 on the CCRL Blitz scale, 1CPU entry, without a network** (DEC-071, DEC-089, DEC-179). The owner fixed
the claim's rule on 2026-10-08, before any result existed (DEC-258 (1)): an anchor-mean point estimate of 3000 or
more at `rating.sh`'s standing control, 10+0.2. S152's claim met it on 2026-12-02. After that reading the owner set
the bar phase one closes on (DEC-385): the whole interval at or above 3000 at both controls. S375 extended the
anchors once and read it certain (DEC-389). The bar was set after the claim's number had been seen, so it could only
delay the transition, never bring it forward, and every statement of the verdict carries its coverage sentence
(DEC-390 (5)).

## Where chesso stands, 2026-12-11

**Re-derived on 2026-12-11 after S126's landing, from the ledger at 69 rows, the last S126 (`d011b15`), and from
DEC-389's reading.** The 2026-12-04 derivation it replaces is in `git show 93889755:adocs/plan.md`; the 2026-12-01 one,
with S267's per-anchor lines and its arithmetic against S240, in `git show 19bc864:adocs/plan.md`.

- **The rating, certain (DEC-389).** Over sixteen anchors, S152's nine and the seven S375 admitted, on `0178dd8`
  (bench 4586026): at 10+0.2 **R 3045.69, h 22.52, R - h 3023.17**; at 30+0.6 **R 3044.32, h 14.41, R - h
  3029.91**; h is DEC-369 (1)'s t half-width of the anchor mean. In the reading's words: "the anchors were extended
  because the first interval missed 3000, so this interval covers less than its nominal 95 %; no correction is
  applied (DEC-385 (2))" (`adocs/data/S375_ext_10_reading.txt`, `adocs/data/S375_ext_30_reading.txt`).
- **The claim, S152: met by DEC-258 (1), not certain by DEC-385.** R 3034.87 over nine anchors at 10+0.2, h 37.32,
  interval 2997.55 to 3072.19; at 30+0.6 R 3043.94, h 26.53, interval 3017.41 to 3070.48
  (`adocs/plan_done/S152_rating_checkpoint_after_search_block.md`).
- **HEAD no longer plays as that engine.** S126's refit landed on 2026-12-11 by the owner's route 4 (DEC-406), `src/`
  byte for byte as its SPRT played it: HEAD's bench is 4299093, `0178dd8`'s 4586026. The rating above is that
  engine's dated reading and says nothing of the refit. The release is another engine and is rated alone (S389,
  DEC-382 (7)), on the sixteen anchors (DEC-415).
- **Why the anchors disagree** (Cochran's Q 71.80 on 8 df at 10+0.2, 42.89 at 30+0.6, over the claim's nine;
  `adocs/data/S380_zero.txt`) was S380's question. Its readings show disagreement beyond sampling at both controls and
  no effect S389 could remove by its own settings; its recommendation, the procedure as S375 leaves it, is the
  owner's ruling (DEC-415). **Where the games are lost** was S379's: nothing reaches phase one, and S, L, K and R are
  carried to phase three by name (DEC-397). Neither re-read a recorded reading.
- **The drift series** against `1680439`, the build S240 rated, at 8+0.08, 2000 games a point: +147.40 +/- 12.91
  (2026-10-14), +293.62 +/- 17.15 (2026-11-01), **+334.88 +/- 18.89** (2026-12-01, `81db9a3`;
  `adocs/data/S267_drift.tsv`); the same pair at 32+0.32 read nElo 498.45 +/- 15.23, 1.055 +/- 0.047 of the 8+0.08
  nElo (`adocs/data/S267_ltc.log`). Estimates, never verdicts and never a rating (DEC-108). S126's H1 makes its close
  a block boundary, and three readings are owed there on the same HEAD, the engine the release plays: the series' next
  point against `1680439`, S374's near point against `81db9a3`, and DEC-202's reading at 32+0.32 and Hash 64, since
  the landing moves `LAZY_EVAL_MARGIN` from 275 to 300 in `src/search_params.hpp`. None had been played when this
  section was derived.
  **2026-12-11, the three readings (S374):** the series' fourth point, `0dca1a5` against `1680439`, +355.35 +/- 19.82
  (`adocs/data/S267_drift.tsv`); the near point against `81db9a3`, +66.46 +/- 11.67
  (`adocs/data/S374_drift_near.tsv`); the 32+0.32 reading, nElo 551.09 +/- 15.23, 1.083 +/- 0.044 of the 8+0.08 nElo
  (`adocs/data/S126_ltc.log`). The far series' last increment, +20.47 +/- 27.38, and the near point disagree by 45.99
  against a combined +/-29.76 (S374's step file, "The reading"). By S199's form both points read below their bands,
  the far by 34.46 and the near by 4.18; no cause is given (DEC-423). Estimates, never verdicts and never a rating
  (DEC-108).
- **The last list reading before the search and evaluation blocks**: about 2766 on 2026-09-27, S240's five-anchor
  mean for `1680439` (`adocs/data/rating_2026-09-27_S240_ccrl_blitz.md`). Another anchor set, so the difference to
  the readings above is not a gain read on one scale.

**The ledger since `1680439`: 37 verdicts**, the rows from S238 on, S055's in `adocs/data/ledger_seed.tsv`, and
S126's (`python3 tools/ledger.py`). Each figure is a verdict's point estimate in Elo, which early stopping biases
upward (DEC-063); a drift point, a fixed match, carries no stopping bias.

- **Fourteen H1s landed a gain at the harness, +451.29 summed.** The search, +103.16: S113 ProbCut +7.70, S131 quiet
  queen promotions in quiescence +17.84, S115 the fail-low pull +4.24, S116 razoring at depth one +8.36, S119 the
  cluster table +5.24, S261 the search block's fitted vector +59.78. The evaluation, +348.13: two refits, S083's
  +116.07 and S126's of 1131 of the 1149 shipped constants +81.53, an early stop after 742 games in 22 minutes; and
  six families, +150.53 between them -- S135 piece placement +5.88, S121 mobility +19.26, S123 passed pawns +49.19,
  S125 pawn structure +22.89, S101 threats +33.87, S122 king safety +19.44.
- **Six more H1s, on other terms.** S099's pawn correction read H0 at 8+0.08 (-3.47) and relanded on S283's H1 at
  32+0.32, +8.51 at `{0, 10}`; S292 +0.35, S293 +2.85, S296 +0.96 and S369 +0.78 are non-regression guards at
  `{-5, 0}`, whose H1 says no loss of 5 nElo and claims no gain -- S369 shipped mop-up for the won endings it
  converts where nobody adjudicates (DEC-381 (2)); S272's +75.91 measured S271's table for a client that sends the
  board as a bare FEN, not the harness.
- **Fourteen read H0**, each candidate reverted or never landed: S238, S055, S022 v1 (the exchange gate stays),
  S114 v1, S099 at 8+0.08, S023 v1, S039 (the lazy shortcut and the clamp stay), S110, S111, S289, S136, and S124's
  three -- the endgame family, mop-up alone, F1's cells alone. **Three ran to the cap with no verdict** and are read
  as zero: S112, S022 v2 and S114 v2.
- Behaviour-neutral steps landed beside them with a timing and no match (S020, S117, S268, S269, S273, S118); the
  drift point holds them with everything else, and no ledger row does.

**What is open** is the Open list at the foot of this file, in five parts: what is in progress (nothing since
2026-12-12: S126 closed after its landing, the boundary's three runs of 2026-12-11 and the six readings of its close;
its density finding is S457, which stands in part IV until the owner rules, DEC-444); the
fillers and defects that close in phase one, S426's game-phase weights (DEC-413) and S399 among them; the release's
own steps, which since the owner's rulings of 2026-12-10 (DEC-406 to DEC-421) hold the clean-up of the documents and
the data (S432 to S439, DEC-409), the refactor of `src/` (S454 and S441 to S450, DEC-408) and the comparison of the inherited
lines (S429, DEC-412); what is carried out of phase one by name, S431 with S129's place among it (DEC-417), with what
was dropped and by which decision; and phase two, not started.
What each costs is "What this costs".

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

**On 2026-12-04 the list was restructured for the close of phase one**, on the owner's rulings of that day (DEC-392),
from the triage of every open item written on 2026-12-02 (`.tuning/coord/closeout/triage.md`, outside the tracked
tree), brought up to date with what had closed and been filed since. DEC-394 records it as applied: every item
finished now, carried out of phase one by name with its reason, or dropped by a decision. The 2026-10-08 order -- the
performance audit, parts A to D and the gate S267 closed -- is done or carried, and its text is in `git show
19bc864:adocs/plan.md`, "The order, in five parts".

## The order for the close, in five parts

**I. In progress.** S126's one `{0, 5}` SPRT of the refit is the release's only strength work (DEC-392 (1)); it
read H1 and the refit landed on 2026-12-11 (DEC-406); it closed on 2026-12-12; S384, the one debt with a step file of its own, closed on 2026-12-05. **On that H1** its close, the block boundary, takes DEC-258 (3)'s drift point against `1680439` and
S374's against `81db9a3`, the last pair of phase one's series, on the engine the release plays; on H0 or no verdict
both are carried by name to the next boundary (S374's own clause; the triage's "on an H1 only"), since they would
measure S369 alone, read already at +0.78 +/- 3.30. **On 2026-12-11** the three runs were played and read on `0dca1a57` and S374 closed: by S199's rule the far point is below its band by 34.46 and the near point, which reads S369 and S126 together, below its own by 4.18, with nothing more re-measured and no cause given (DEC-423); S126 closed on 2026-12-12 with DEC-371's six readings taken (its step file, "The readings at the close, taken 2026-12-11"): five are not a finding and the density reading is one, ruled by DEC-444 and filed as S457, which is not started and stands in part IV until the owner rules (DEC-392 (1), DEC-394 (4)). S379 and S380,
the owner's two studies of 2026-12-02, finish beside them: a class S379 sends to phase one becomes a step at the head
of part II (BUGS, DEC-171), and S380's recommendation decides, through the owner, which anchors S389 plays.

**II. Finished in phase one.** Every filler closes before the version: DEC-171 schedules a filler behind the next
strength step and does not carry it past the block boundary it sits in, and the close of phase one is the phase's
last boundary. The order is by reach: first the defects in what the engine reads and in its proofs -- UCI and FEN
input, `Hash`'s unreported refusal (S393) among them, then the two compile-time proofs S126's pre-registration
names, then the SAN parser the chess tools read positions through; then the harness and the tools -- the match
scripts as one batch followed by one 1000-game A/A (DEC-143), the gate scripts, the SPSA driver, the tuner, its
fixture and the corpus tools, the stopping-rule study; then the documents and the archive. **No `src/` change lands between S126's REF commit and its close**, so that an H1 lands the paste
byte for byte (DEC-371 (10)); the `src/` fillers are written in worktrees meanwhile (DEC-260) and land after it,
each `No functional change`. **The harness batch** (S371, S377, S361, S356, S363, S355, S372) lands only while no run it serves is in flight:
after S380's games, which play on the claim's harness (DEC-389's consequences), after S126's SPRT, and after S374's
points where they are taken. Nothing is played between the batch's first change and its one A/A, which is read
before the next verdict or rated run (DEC-143 binds when the A/A is read, not how many are taken); if it fails, the
batch is bisected by change. The batch's steps that edit `rating.sh` -- S371, S377, S361, S355 and S372 -- each show
the `fastchess` argument list it builds byte-identical in both modes, as S370 did, or a rated smoke through
`rating.sh` in S264's form is read before S389 (S389 (3) holds which step owes which).

**III. The release's own steps, in the order they run**: the provenance audit (S385) and the three steps its
findings filed outside `src/` (S412, S413 and S414, all three done; S411, its `src/` step, sits in part II); the code clean-up (S386); the
version stamp, the last `src/` change (S387); the final second tier and mutation pass on the frozen tree (S388);
`build_release.sh`'s one night on it (S366, moved here from the fillers); the release gauntlet, played only on an H1
of S126 (S389); the release notes at the top of `MANUAL.md` (S390); the phase's record (S391); and the cut (S392):
the local annotated tag `v1.0.0` for the owner to push, the archive, and the decision that records the transition.

**IV. Carried out of phase one, by name.** Each entry says where it goes -- phase three, unless it says otherwise:
S127 and what rides with it go behind the first shipped net, a place whose phase is not ruled -- why it does not make
sense to close now (the owner's test of 2026-12-02), and what it waits for; then the items with no step file, as
bullets; then what was dropped and by which decision. Carrying moves nothing in the tree: a carried step file stays
in `plan_todo/` with its entry here.

**V. Phase two**, the network: listed, parked, not planned further (DEC-378, DEC-384 (2)).

**At each block boundary** -- in phase one only S126's close, and only on its H1 -- the coordinator takes DEC-258
(3)'s drift point against `1680439` in S267's series and, where the block moved pruning or reduction parameters, one
DEC-202 reading at 32+0.32 and Hash 64; S374 adds the near point against `81db9a3` at the same HEAD. All are estimates,
never verdicts, and none is a rating (DEC-108). S126's landing moves comments and one option's range top in
`src/search_params.hpp` and one value there, `LAZY_EVAL_MARGIN`, 275 -> 300 (DEC-371 (6)); a margin's value moves, so
the DEC-202 reading is not ruled out and is taken at S126's close, after the two drift points (the coordinator,
2026-12-11). The three runs are
`adocs/data/S126_boundary.sh drift`, `adocs/data/S374_near_drift.sh near` and `S126_boundary.sh ltc`, in that order on one
HEAD, with no commit and no compile between, each restarting from zero if it stops (no decision extends DEC-362 to them). **Played on 2026-12-11**, 03:43 to 09:00, all three on
`0dca1a57` with no commit, compile or agent between: the readings are in S126's step file and S374's, the rows in
`adocs/data/S267_drift.tsv` and `adocs/data/S374_drift_near.tsv`, and the far point's reading by S199's rule, below its
band, is in DEC-423 with the near point's. The next boundary that takes the drift point plays both pins again (the
owner, DEC-424).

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
  match. The clean-up and the version stamp are proved this way.
- **A retirement that must not lose**: `{-5, 0}` non-regression (S039).
- **A release reading** (S389): a gauntlet at both controls, pre-registered, read alone and never pooled (DEC-382
  (7)), reported beside DEC-389's and not re-gating phase two (DEC-392 (1)).
- **Every run**: on mains power, detached, with a terminal marker and a
  watcher with four exits; its pre-registration names the open DEC-171
  findings by id.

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
play-altering one may not (DEC-172). S126's SPRT is the exception part II
states: nothing lands in `src/` until it closes.

An entry marked conditional runs only on the outcome it names. S389 otherwise
closes unplayed, with a stamp saying so; S374 otherwise moves to part IV with
DEC-258 (3)'s point, carried to the next boundary. The list then moves on.

## Reserve and parked

Since 2026-12-04 there is no reserve. What sat there, and what was parked, is part IV of the Open list, carried out of
phase one by name with its reason, or part V, phase two (DEC-394). The candidates that had no step file are part
IV's bullets; mate distance pruning and quiescence checks stay refused (DEC-087) and are under "Dropped by decision".

## What this costs

**Re-derived on 2026-12-11 after S126's landing, from the ledger at 69 rows, the last S126 (`d011b15`), from the
throughputs `.moltke.local.md` and `adocs/specs.md` record, and from the step files.** Machine-hours on the
workstation, low / middle / high; the middle is one path, not an expectation. A figure no measurement gives is marked
an estimate with what it rests on. Agent work is not priced: it runs beside the machine (DEC-260). The throughputs:
2110 games an hour at 8+0.08 on `noob_3moves.epd` (DEC-190's A/A, `.moltke.local.md`); 534 at 32+0.32 and Hash 64
(the same file's second measurement); for a rated run, 1470, 1393.7 and 1212.8 games an hour at 10+0.2 and 461.7 and
406.4 at 30+0.6 (`adocs/specs.md`, `DEV_MANUAL.md`, and S380's E2 for 1212.8,
`adocs/plan_done/S380_why_the_anchors_disagree.md`). `tools/gate_extra.sh` read `GATE-EXTRA-DONE 6 stages 2947 s` at
S126's landing; a mutant row of `tools/mutation_check.py` took 175 and 203 s in S118's two runs
(`adocs/data/S118_mutants.txt`) on a fast label of 50 tests, where today's holds 104, so those rows are floors, and
240 s is the 2026-09-22 estimate. The rows whose work has finished since 2026-12-04 -- S380, S379, S126's SPRT, S345
and S358 -- left the table; it stood in `git show 93889755:adocs/plan.md`.

**2026-12-11, after the boundary's runs:** the table's two rows for S374's points and DEC-202's reading are spent --
the three runs held the machine from 03:43 to 09:00 -- and stay in the table and in its totals until the next
re-derivation; S126's close owes the readings its step file lists, minutes for five of them and one fit for the
density reading (an estimate: 1 h 10 m to 1 h 36 m if it stops on patience as T0's did, over four hours on the cap).

**2026-12-12, at S126's close:** the six readings were taken on 2026-12-11; the density stage held the machine from
21:48 to 23:06 and its fit stopped on patience. S457 takes no row here while it is carried (part IV); DEC-445's
Consequences has the figures a row would take on the owner's word.

**2026-12-17, at S420's close:** its mutant table ran on `a68d02b9` in 118 min. The row stays until the next
re-derivation, as S374's and DEC-202's do.

| entry | what holds the machine | hours, low / middle / high | priced from |
|---|---|---|---|
| S374, with DEC-258 (3)'s point | two 2000-game drift points at S126's close | 1.7 / 1.8 / 1.9 | S267's point, 52 m 14 s; 57 minutes at 2110 an hour (S374's file); the middle their mean |
| DEC-202's reading at S126's close, on the drift points' HEAD | one fixed 1000-pair match at 32+0.32 and Hash 64 | 3.75 | 2000 games at 534 an hour (`.moltke.local.md`, one measurement, no spread); owed because the landing moves `LAZY_EVAL_MARGIN` 275 to 300 in `src/search_params.hpp` (`adocs/data/S126_candidate.diff`) |
| S420 | the gate test's mutant table on its staged tree | 2.6 | S417's 406 rows, 155 min at four jobs (`adocs/plan_done/S417_gate_test_classes_by_the_trees_own_names.md`) |
| part II's harness batch | one 1000-game A/A after it (DEC-143) | 0.5 | 1000 games in 28 m 26 s (`.moltke.local.md`) |
| the rated smoke of S389 (3), only if a step of the batch cannot show `rating.sh`'s argument list byte-identical | 600 games through `rating.sh`, S264's form | 0 / 0 / 0.5 | S264's smoke, 600 games at 1299 games an hour |
| part II's `src/` fillers | `gate_extra.sh` once over them and the Debug self-play for S351 and S354 (DEC-141) | 0.9 | 2947 s; the self-play "minutes" (S388's file), 0.1 h, an estimate |
| S426 | INV-6 alone if the derived weights equal today's; otherwise one `{-5, 0}` SPRT | 0 / 12.1 / 19.0 | the middle assumes the weights differ and the truth sits on a bound; DEC-143's formula at 2110 an hour: 25591 games with the truth on a bound; the harness's cap at 40000 games; its accept (3)'s Debug self-play and mutation runs not counted |
| S454 and S441 to S446, the refactor to its checkpoint | DEC-141's second tier for S454, S442, S443, S444 and S446; the mutation runs of the mutants each step moves; S441's one `./build_release.sh` | 6.6 / 7.8 / 26.6 | 2947 s and 0.1 h a second tier; 21 mutants in the steps' own lines at 175 and 203 s, 285 in their files at 240 s (each step file's counted work); S366's 1 / 2 / 3 for the build, an estimate |
| S447 and S448, on the owner's word at S446 | the second tier for each; the mutation runs of S447's 152 mutants and S448's 7 to 27; a timing for each of S448's seven changes kept for speed | 9.6 / 14.3 / 20.8 | as the row above; none to seven timings of 30 to 60 minutes (DEC-266, S448's file), none if each change is kept as simpler |
| S450 | the refactor's `{-5, 0}` SPRT, then the full mutation pass over 265 mutants on the refactored tree | 25.0 / 27.1 / 36.6 | its accept (1): 25591 games, 12.13 h, with the truth on a bound, where DEC-408 expects no change; the cap at 40000 games, 18.96 h; 265 rows at 175, 203 and 240 s |
| S386 | bench and `tools/search_bench.py`; a timing only if a speed effect is claimed | 0.1 / 0.2 / 1.0 | minutes in a compile window; DEC-266's 30 to 60 minutes for a timing |
| S388 | `gate_extra.sh`, the Debug self-play, the full mutation pass again on the tree S387 leaves, S345's profile re-taken; the pass runs twice because S450 proves the refactored tree and S388 the frozen one after the version stamp, as both step files say | 14.3 / 16.4 / 19.1 | 2947 s; 265 rows at 175, 203 and 240 s; 1.5 minutes of counters and about 30 of callgrind (its 2026-12-06 amendment) |
| S366 | `build_release.sh`'s three profile-guided passes, bench and an interleaved timing | 1 / 2 / 3 | an estimate, the triage of 2026-12-02; its accept (2) measures it |
| S389 | the release gauntlet at both controls, sixteen anchors (DEC-415), 10688 games a control | 30.4 / 30.8 / 35.1 | 7.27 / 7.67 / 8.81 h at 10+0.2 and 23.15 / 23.15 / 26.30 h at 30+0.6, the rates above (S380's options, DEC-396 (4)) |
| S385 (6), S387, S390 to S392, S394, S395, S399, S403, S409, S424, S425, S429, S430, S432 to S439, S445, S449 and the other fillers | gates in compile windows; S395's short `datagen` run; S399 a test and a tool change, no re-fit; S403 on the MacBook; S429 one session, no machine; S439's hashing frees disk, not cores | not priced | tooling is outside these tables, as in S347's section (4) |

**The path to the version, machine-hours, low / middle / high:**

- **Shared by every path** (S374 with DEC-258 (3)'s point, DEC-202's reading, S420, the A/A, the fillers' second
  tier, S426, the refactor to its checkpoint, S450, S386, S388, S366 and S389; at the high end the rated smoke):
  **86.9 / 105.9 / 150.5.**
- **With S447 and S448**, if the owner gives his word at S446's checkpoint (DEC-408): **96.5 / 120.2 / 171.2.** If he
  declines them, S449 follows S446 and the shared path is the path.

At the 5.90 machine-hours a day the record showed from 2026-10-08 to 11-13 (S347's windows,
`adocs/data/S347_machine_hours.txt`), the shared path is 14.7 / 18.0 / 25.5 days and the path with S447 and S448
16.4 / 20.4 / 29.0; at 18 hours a day, 4.8 / 5.9 / 8.4 and 5.4 / 6.7 / 9.5. The largest items every path shares are
S389's gauntlet and S450's SPRT with its mutation pass. The two full mutation passes, S450's and S388's, are priced
from rows measured on a fast label half the size of today's, and the refactor's high end counts every mutant in each
step's files. An estimate from the ledger and the step files, re-derived at every verdict (DEC-136), never a schedule.

The earlier prices are history: on 2026-10-08 the whole plan was priced at roughly 250 to 320 machine-hours; on
2026-12-01 S346 priced the order S126, S152, S127 at 34.3 / 57.3 / 148.2 (`git show 19bc864:adocs/plan.md`, "What
this costs"); on 2026-12-04 the path to the version on an H1 of S126 was 64.9 / 81.5 / 102.0, with S126's SPRT at
1.9 / 12.1 / 19.9 (`git show 93889755:adocs/plan.md`). That SPRT took 22 minutes; the refactor (DEC-408), S426
(DEC-413) and S420's table were filed after that pricing. S391's record sets them against what was spent.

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
| S126 | the refit of the evaluation | 0 h 22 m | 742 | `{0, 5}` | H1, +81.53 +/- 19.41 |

**The ledger holds 69: mean 5 h 44 m, median 5 h 07 m, 798897 games in 396.74 hours, 2013.7 an hour across the set.** **Fast class**, an effect outside the bounds interval -- twenty-seven runs, mean **1 h 36 m**. **Slow class**, inside it, on a bound or a true zero -- 42 runs, mean **8 h 24 m**.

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
the ledger in the commit after the one that records it, since a commit cannot carry its own row: the table grows
by one row and the figures paragraph moves with it. The cost estimate above and "Where chesso stands" are
re-derived with it, as DEC-136 rules; the 2026-10-08 text said "at each block boundary", which no decision
amended. Both carry their stamp, "from the ledger at <n> rows, the last <run> (`<sha>`)". `tools/gate.sh` holds
all three to `python3 tools/ledger.py --rev <parent>` from `d6eaeb0` on, so a verdict that lands without moving
them stops every commit after it until they move (S359, DEC-398; `DEV_MANUAL.md` has the commands).

**A recurrence, named (S346, `2026-12-01_plan_adversarial-F10`).** `2026-09-04_plan_review-F03` found the cost line
pricing a verdict at 45 to 75 minutes where the runs since S105 had averaged 4 h 40 m, and `-F04` found the Elo
arithmetic's inputs recorded nowhere; DEC-136 answered both with a rule -- derive both from recorded inputs and
re-derive them at every verdict -- and S182, S183 and S233 built what it reads. F10 found the class again, the two not
re-derived for 23 verdicts: the generated table moved at every verdict and the hand-derived sections beside it did
not. **The class is a figure derived by hand from a generated one, with nothing that fails when the generated one
moves**; a rule in prose has not stopped it twice. S359 built the check (`tools/gate.sh` refuses the commit after a
verdict until both sections are stamped at the ledger that verdict moved and the table is that ledger's), and its
file holds the design. What it
cannot cover, plainly: a gauntlet, a drift point, a 32+0.32 reading, a decision that reorders the Open list or a
price that moves in a step file adds no ledger row, and a stamp bumped without a re-derivation passes; those stay
with the step that takes the reading and with the fast check over each step.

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
Open entry and every Open entry names an existing step file. **Since 2026-12-04
the Open list is in five parts** (DEC-394): a part's heading and paragraphs are
prose, its numbered entries are the order, numbered through all five parts, and
a bullet in part IV names an item with no step file and orders nothing. A step
carried out of phase one keeps its file in `plan_todo/` and its entry in part IV.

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

- S351  **a `position` that loads no base changes nothing and says so** -- a line reaching `moves`, or its end, with no base loaded is refused in S176's shape, `info string refused [position] <token>, not a base` (the first token that was no base) or `<token>, no base given` (`position moves ...`, a bare `position`, the one refused line that does not stop a running search); a token that is no base in a line that loads one is ignored as before, so every line that loads a base plays as at the parent. Written on `f77fd16` on 2026-12-05 and held for S126; carried onto `a68d02b9` on 2026-12-16, its refusal brought to `DEV_MANUAL.md`'s rules for `src/` (no new lambda, short comments). The audit's test red again on this base (5 of 7 cases, 14 of 96 assertions), registered and green (7 of 7) with six more cases: the accepted forms pinned against their plain forms, a refused FEN followed by `moves` (already safe), and the running search at a refusal; the guard's three mutants killed. `chesso bench` 4299093 unchanged, search_bench identical, Debug self-play 0 `Assertion` (2026-12-01_adversarial-F05)
- S432  **done 2026-12-17; `status.md` is the view (DEC-409 (1))** -- 2804 lines cut to about 220. It holds the newest close, in progress, next, blocked, and the owner's questions once and whole in DEC-265's form: Q1 to Q4 open, L1 to L11 on their triggers, to-dos T1 to T5, and one paragraph on the coordinator's reversible rulings. Below them are the machine notes in force and Parked: fifteen items dropped, seven cut to one line, each named. The history is at `git show a68d02b9:adocs/status.md`. `adocs/data/S432_status_view.py` rules the 109 asking blocks and refuses an unruled block or a missing target. DEC-446 rules three of the owner's open points (`test_ledger`'s split, the half-limit aim, S124's part A) and keeps DEC-440 to DEC-445 in the long form; it files S458 and amends S434. Eleven edits outside the file repair what the cut left dangling: eight citations name `a68d02b9`, two are put in the past tense, and the data index's S125 row names `5489c25`.
- S420  **done 2026-12-17; the fast suite's sandboxes read no git configuration of their caller (S417's N5, DEC-421)** -- `GIT_CONFIG_GLOBAL=/dev/null` and `GIT_CONFIG_NOSYSTEM=1` at the top of eight test files and in four `adocs/data/` self-tests, the form `test_src_starts_no_process.py` has. Red first on `c1f26a2`: a global `core.hooksPath` turned 32 of 103 tests red, `commit.gpgSign` with no key 29, an attribute filter 24; after, none, no hook or filter run; on `a68d02b9` 135 of 135 per-test runs (45 git-running entries under three global files), no marker, no signing refusal, no sandbox left. S417's `core.fsync=none` removed, idle under the form by timing. S417's table read again on `a68d02b9` (tree `f1fd41c6`): 406 of 406 killed by an assertion, every row byte-equal to S417's, 118 min. The TESTS command green, 107 of 107 in both builds, format 0. Carried over the MacBook's merge and onto `a68d02b9`; R101 pinned to the combined `S380_causes.py`. Not held, listed in `DEV_MANUAL.md` with what would hold each: git's default attribute and ignore files, `/etc/gitattributes`, a caller's `GIT_TEMPLATE_DIR`, a `git` wrapper on `PATH`.
- S126  **done 2026-12-12; the refit of every shipped evaluation constant, H1 (DEC-371, DEC-387, DEC-406)** -- 1131 of 1149 refitted on S122's law-correct corpus less DEC-373's and rule H's games (T0, margin 300, K 1.3083), H1 at 8+0.08 after 742 games on 2026-12-05, landed byte for byte on 2026-12-11 by route 4 (bench 4299093); at the boundary on `0dca1a57`, estimates and no verdicts (DEC-108, DEC-202 (3)): far point against `1680439` 355.35 +/- 19.82, below S199's band 389.81 to 444.57; near point against `81db9a3` 66.46 +/- 11.67, below its band in the same form, 70.64 to 93.98; nothing more re-measured, the instruments' disagreement open (DEC-423); 32+0.32 over 8+0.08 in nElo 1.083 +/- 0.044 (S267's 1.055 +/- 0.047); DEC-371's readings at the candidate: K 1.3076 against 1.3083 (ratio 1.0005), the engine's exact held-out loss 0.079375 against 0.081200, the audit's rule passing, C2 not at flat gain (+2.89 errors) by the pre-registered rule, 43 groups none zeroed; the full-density fit reads the early stop's file 0.000745 +/- 0.000106 lower than T0 (d past m 0.000082): a finding (DEC-371 (1)), ruled by DEC-444: the landed refit stays as played and S126 closes on it; the finding is filed as S457, the full-density fit as a candidate against HEAD, not started, whether it is played before the release put to the owner on 2026-12-12 (DEC-392 (1), DEC-394 (4)) and carried out of phase one by name until he rules (DEC-394); the comment above the piece-square tables corrected to point at the provenance record's row for the file, which names T0's fit (`f527d633`, object code identical); F24 and plan_adversarial-F04 closed.
- S440  **The fast suite is green on the MacBook: 106 of 106 fast entries in both builds, three skipped, where S403 read ten red** (2026-12-11, the owner's rulings DEC-440 and DEC-441; the id is out of sequence by his word) -- BSD `grep`, `wc` and `sed`, bash 3.2 without `mapfile`, Xcode's python3 3.9.6 and its bytecode cache, and APFS's directories without blocks closed in the tests and tools; `test_fastchess_script` is four parts under its 60 s limit, with a guard that every case is in exactly one; `test_s152_void_anchor` is skipped where there is no `/proc`; S379's oracle pool forks by an explicit context; the Mac formats with clang-format 22.1.8 as the workstation does. No `src/` change, `tools/gate.sh` unchanged, no mutant table. **Unread on the workstation until its first gate after the pull.**

## Open

**Restructured 2026-12-04 for the close of phase one, on the owner's rulings of that day (DEC-392), as DEC-394
applies them.** S375 read the rating certain at both controls (DEC-389), the first of DEC-384's three conditions; the
other two -- the open points closed or carried out of phase one by name with the code cleaned up, and the engine
versioned -- are what this list serves. The order's history before today is in `git show 19bc864:adocs/plan.md`.

### I. In progress

Nothing since 2026-12-12: S126 closed (the Done list has it). The two other files in `plan_current/`, S403 and S385, stand at their own entries in parts II and III.

### II. Finished in phase one: the fillers and defects

DEC-171 closes every filler inside the block boundary it sits in, and the close of phase one is the last. By reach:
what the engine reads and its proofs first, in `src/` and after S126 closes; then the harness, as one batch after
S380's games, S126's SPRT and S374's points where they are taken, with one A/A and nothing played between the
batch's first change and it; then the gate, the SPSA driver, the tuner, its fixture and the corpus tools, and the
stopping-rule study; then the documents and the archive.

1. S354  filler (DEC-171), what the engine reads over UCI -- the UCI reader splits on tabs (`2026-12-01_adversarial-F08`)
2. S393  filler (DEC-171 (b)), what the engine does with `setoption name Hash` -- a value inside the advertised range that the machine cannot allocate in full is reported over UCI, the table halved or dropped said in one `info string`, where today only the log knows (`MANUAL.md`'s known bugs; the coordinator's ruling of 2026-12-04)
3. S353  filler (DEC-171), what the engine reads in a FEN -- a FEN fullmove number is read whole or refused (`2026-12-01_adversarial-F07`)
4. S383  filler (DEC-171), named in S126's pre-registration -- `evaluate()`'s own width is proved or clamped: no compile-time proof holds its result inside the transposition table's 16-bit field or under the mate band (the asserts imply 33933 at HEAD; the release build clamps on store, a Debug build asserts); the largest value reached on 1.8 million aimed boards is 24693 (found by the review of S368's proofs, 2026-12-04)
5. S382  filler (DEC-171), named in S126's pre-registration -- `ks_curve_reach` counts fifteen attackers of a type: the king-safety curve's overflow proof assumes at most ten knights, bishops or rooks and nine queens where `load_FEN` accepts fifteen of one type; not binding at HEAD (14709 of 46340 at fifteen a type) nor at S126's two fits (found by the same review)
6. S348  filler (DEC-171), the parser the chess tools read positions through -- the SAN parser refuses illegal castling and keeps a full disambiguation, so `pgn_to_positions` and the book builder never apply another move (`2026-12-01_adversarial-F01`, `-F03`)
7. S411  from S385's F16, after S126's landing, with part II's `src/` entries and before S386 -- the five mask tables typed into `src/bb_tables.hpp` (320 values) are derived at compile time from the geometry, compared once against the literals by a throwaway program, tested as predicates and proved neutral by INV-6, perft and an unchanged bench; no engine's source is read (DEC-104)
8. S426  after S126's landing, before S386 (the owner, DEC-413) -- the game-phase weights `{0, 1, 1, 2, 4, 0}`, unfitted and of no stated origin since S009, are derived from the engine's own fitted material values at one definition both sites read; neutral if they come out equal, otherwise one SPRT with non-regression bounds; the fit itself carried to phase three
9. S371  filler (DEC-171), the harness batch's first, after S380's games, S126's SPRT and S374's points where they are taken; its 1000-game A/A (DEC-143) is taken once, after S372, the batch's last, with nothing played between the batch's first change and it, and on a failure the batch is bisected by change -- `rating.sh`, `fastchess.sh` and the probe stage end their engines on every exit path; a fastchess killed by a signal left ten engines at full speed on 2026-12-02 (DEC-383 (4))
10. S377  filler (DEC-171), with S371 -- `rating.sh` and `fastchess.sh` state the resign adjudication fastchess implements, and a run's record counts the decisive adjudications that fired without both engines agreeing on the loser (`2026-12-03_claim-F03`)
11. S361  agent work, with S356, in the harness batch -- `fastchess.sh` decides an A/A from what reaches the binary and refuses a candidate that is not a Release build; `rating.sh` the same (`2026-12-01_tools_methods-F01`, `-F02`)
12. S356  filler (DEC-171), with S361 -- `fastchess.sh`'s identity check holds the stamp to its own test, as S349 made `rating.sh` (found by S349)
13. S363  agent work, in the harness batch after S361 -- the harness resumes a match stopped under DEC-362 itself, with the binaries it started with and the same void checks (`2026-12-01_tools_methods-F04`)
14. S355  filler (DEC-171), in the harness batch, before S389 -- the rating tool's request names nobody and the list is fetched before the first game (found by S267's prep)
15. S451  filler (DEC-171), in the harness batch, after S374's points -- every place the harness and its tools name a commit by a short sha spells it one way: `git rev-parse --short` prints eight hex digits since `2f874677` (2026-12-10), so a `REF=<seven>` run rebuilds its reference into `.ref-builds/<eight>` instead of reusing the cached build, a build recorded before then can no longer be held by its sha256 through `fastchess.sh`, a plain drift row stops differencing against its series, and `tools/ledger.py` would count a verdict re-carried in the other spelling twice; nothing a run prints is wrong (found by S374's implementer); the coordinator takes the step file's recommendation at the step's start, unless the owner rules otherwise: seven digits asked for explicitly wherever the harness derives a name, under the batch's one A/A, and the ledger's `verdict_key` compared by prefix
16. S453  filler (DEC-171), in the harness batch beside S451, before the next boundary that builds a candidate -- a boundary's launch script holds the toolchain that builds its candidate: each tool `PATH` resolves recorded and held against the reference build's `CMakeCache.txt`, the version line taken from the compiler cmake used, the candidate's cmake lines compared with the reference's by the script, its header true about `TMPDIR`, and the reading of `preflight.txt` made tracked (the script prints the held lines beside their pins; `DEV_MANUAL.md` lists reading them); a planted `PATH` entry refused in the sandbox test; the 2026-12-11 scripts stay byte for byte (found by S374's fast checks)
17. S372  filler, the harness batch's last, after S371 -- every machine run leaves a row of its hours, and a runner starts a list's pre-registered stages one after another, so a night is used to its end and the record shows it (methods study, proposal 2; S347 (2); DEC-377 (4)); **the batch's one 1000-game A/A follows it**, read with `adocs/data/S105_pairs.py` before the next verdict or rated run (DEC-143); each of S371, S377, S361, S355 and this step, which edit `rating.sh`, shows the `fastchess` argument list byte-identical in both modes as S370 did, or a rated smoke is owed before S389 (S389 (3))
18. S403  **in progress, three items owed: every reading the MacBook's session had was taken there (2026-12-10 and 11), the probe green on bash 3.2 with none of S400's three risks seen, the reds it found closed by S440 (the MacBook's step of that id); accept (5)'s workstation half green on 2026-12-11 at `1abe4024`, 107 of 107 fast entries in both builds, none skipped, the format check 0, the `tree` part 0, and S440's five points read there (`adocs/data/S403_workstation.txt`); `DEV_MANUAL.md`'s bash 3.2 sentences and its `trap -p` advice now name the MacBook's reading; owed are item (14), S422's gradient test on the MacBook, written here after the Mac had pulled and not read there, and item (13), written at S420's landing (2026-12-17): the form, its control and the fast label's times read on the MacBook, and item (15), `test_ledger`'s time there for S458 (DEC-446 (1))** -- filler (DEC-171), after S400, in a day session on the MacBook -- the gate's `tree` part run on bash 3.2 and recorded, S400's fast check's three readings of 3.2 checked there (the terminal handed to the gate's group after the probe's `wait` when `tools/gate.sh &` runs with stderr on a terminal, a missed kill if `set -m` gives no group in the process substitution, a `Killed: 9` notice); and, by its 2026-12-06 amendment, the `inputs` part run there too, for its 3.2 forms and as case 70's first reading of the root `.clang-format-ignore` on the Mac's clang-format, its version recorded, a red precondition brought back before the Mac's next gated commit (S404's second fast check); and, by its second (S405), the `probe` and `stops` parts run there too -- since S405 they hold cases 60 and 61, and 72 and 73 -- with S405's traps checked on 3.2: a trapped signal interrupting the probe's `read -t`, the marker naming the signal at status 128 + n, the re-raise stopping a calling script after a Ctrl-C, and cases 64's and 72's preconditions reading a signal ignored at entry; and, by its third (S408), the `links`, `untracked`, `strays`, `inputs`, `doctest` and `adocs` parts run there, S408's rows of 71 and 72 and case 74's helpers checked on 3.2, and `test_adocs_import_order` run under the Mac's python3; and, by its fourth (S415), the `base`, `sizes`, `numbers`, `refs`, `standing`, `stamps`, `table`, `overrides` and `adocs` parts run there, the preconditions of the V2 and C1 rebuilds, the guard holding them to cases 45 and 46, and case 74's rows by a second name checked on 3.2; and, by its fifth (S416), `test_fastchess_script` and `test_mutation_check` run there under the Mac's own `TMPDIR`, S416's three questions and case 30's verdict read, and S416's shell forms checked on 3.2; and, by its sixth (S418), the fast suite run there three times, under the Mac's own `TMPDIR`, under one holding a doubled slash and with the three git variables set at a scratch repository, and S418's shell and CMake forms checked on 3.2; and, by its seventh (S417), the `names`, `names2`, `names3` and `names4` parts run there, case 74's four rows by the tree's own names read on 3.2 with their new forms, and each part's time read against its limit; and, by its eighth (S422, item (14)), `test_tuner_gradient`'s main entry read there in a Debug and a Release build, each case's worst and its column set beside the workstation's
19. S409  filler (DEC-171), after S126's landing, before S388 -- the portable arch gets a scripted test path: a weekly `gate_extra.sh` stage builds Release with `CHESSO_ARCH=portable` and runs the fast label, so a red only that arch reads is found by a script (found by S407: `test_tuner_gradient` reads 6.53854e-6 at parameter 484 there on `49af12c`)
20. S378  filler (DEC-171), after S371 and S364 -- `tools/spsa_driver.py` ends the engines of an iteration's match on every exit path, by S371's mechanism (found while S371 was written, DEC-386 (5))
21. S365  filler (DEC-171), after S126 closes -- the tuner refuses a number it cannot read whole (`2026-12-01_tools_methods-F09`)
22. S399  filler (DEC-171), after S126 closes, beside S365 -- the tuner's game split reads datagen's game id: `game_starts()` starts a block where the id changes as well as where the ply does not rise, so two consecutive games are never counted or split as one (three such merges in S126's corpus, 132713 blocks for 132716 games, found at its landing); a failing test first; no re-fit and no shipped constant moves
23. S394  filler (DEC-171), after S126 closes -- the tuner fixture's thin-margin goldens, `ADAGRAD_HOLD_STEP` and `CLAMP_PUSH`, re-derived by their own scripts with each margin recorded, never relaxed, and `tests/test_tuner_box.sh` reads the endgame-scale factors by the layout's offsets instead of `tail -n 37` (S102's fast check)
24. S452  filler (DEC-171), with S394, after S126 closes -- every golden site under `tests/` names a script that runs as written on the tree: `adocs/data/S192_anchors.py` in a fast ctest entry (S126's paste left it at 1 of 10 with every gate green), `S124_phase1_plants.sh`'s patch brought to the tree (two hunks rejected since S369 and S126's `fit_step()`) and its ccache launcher dropped, and `S122_killer_slots.cpp`'s guard side scripted (found at S126's landing)
25. S410  filler (DEC-171), with S394, after S126 closes and after the step that takes S407's option D where the owner takes it -- `test_tuner_gradient`'s clamp case counts a curve input as heard only above a stated floor: contracting builds hear 18 unbound rows through residues of at most 6.78e-20, and `!= 0.0` would let one stand in for a row (found by S407)
26. S395  filler (DEC-171), after S365, whose parser it reuses -- `datagen`, `feature_audit` and `margin_census` refuse a number they cannot read whole; what S365's `excludes:` leaves read and reported closes here (the methods study's section 18)
27. S398  filler (DEC-171) -- `tests/test_s380_stage.py`'s `run_path` fails a named check when the launch it waits for never reaches S380's ledger, instead of crashing on an unguarded read; the test's two other polls of that shape named (found by S351, once under load, 2026-12-05)
28. S456  filler (DEC-171) -- a fast test whose sandbox fails while it is being built leaves no directory in `TMPDIR`: `tests/test_mutation_check.py`'s `Sandbox` and `tests/test_ledger.py`'s `WorkingTreeDiff.setUp` remove their root when a git command fails before the cleanup is registered (found by S420's implementer: 40 and 2 directories left per failing run)
29. S458  filler (DEC-171), after S420, its accept (1) in S403's next MacBook session -- `test_ledger` read on the MacBook on a tree holding S420, and split into parts that replace its one ctest entry only if it still reads above nine tenths of its 60 s there (DEC-446 (1)); no `TIMEOUT` raised, no case removed, every class in exactly one part by a guard
30. S430  filler (DEC-171), after S422 -- the weekly Debug stage selects its tests by a ctest label: today's six, the seven cheap fast binaries and the two script tests that make moves (DEC-416 (c)), and `test_tuner_gradient`'s main entry at the unchanged 1e-6 (DEC-406); `test_leaf_walk` stays out on cost
31. S424  filler (DEC-171) -- S358's archive table reads the owner's rulings on finished readings from a tracked list (DEC-414), so the thirteen units they release become removal candidates by the table; nothing is removed by it
32. S425  filler (DEC-171), with S424 -- the files of `coord/S119_files` and `coord/S101` that are not binaries go to the owner's archive by S358's procedure (DEC-414), about 351 MB; nothing is deleted
33. S427  filler (DEC-171), before S388 -- the eight rampart fixtures become upstream's current MIT files with its notice (DEC-411 (6)); every case that changes or disappears is named
34. S428  filler (DEC-171), documents only -- the comment study loses every passage quoting a system prompt its own notes label as extracted or leaked (DEC-411 (5)); each conclusion that rested on one is named
35. S455  filler (DEC-171), documents only, beside S428, before S435 -- `DEV_MANUAL.md`'s paragraph on what case 74's rows by the tree's names do not hold states its counts as read by a command at a named commit and no "today" the tree can outgrow: the bound cut's 1100 against 1139 names at `1abe4024`, the list cut's two step files against three in `plan_current/`, and a 1028 that matches no commit (1027 at `0bb210f`, 1030 at `c1f26a22`); each cut's condition stated with whether it holds by a git read, no claim that the rows now kill a cut and no mutant run unless the step argues one; the test's comment on the refusal line's size names no count or the one read (found by S403's workstation half and its fast check)

### III. The release's own steps, in the order they run

36. S385  (1) to (5) read at `7f54092`, (6) owed at the commit S392 names -- the provenance audit: 1936 paths on 126 rows, no engine's code or table found copied; findings F1 to F18 each a step or a decision before S392 starts, Q1 to Q7 with the owner; the re-run is seconds and reads `--since 7f54092` (COPYING, DEC-016, DEC-104)
37. S433  after S432, before S435 and S436 -- three false statements outside the rule files fixed, the fourth (in specs.md's Open items) left to S386; a script and a fast test check the manuals' flag, default, path and command statements
38. S434  after S432, before S435 to S437 -- the rules that keep the documents small, one fast test on status.md's close section and the short decision form; rule lines drafted for S437
39. S438  any time before S391 (the owner, DEC-409 (4)) -- a generated register of decisions and step ids, one script and one fast test; nothing moved
40. S439  before S392 (the owner, DEC-409 (7)) -- of the owner's 277 only those still archived whole and passing --verify directly before are removed, by literal path; DEC-414's units out; two books and the August builds removed; closed steps' coord scratch no record names archived whole, binaries included, and removed only when disk, manifest and archive agree directly before; git gc the owner's
41. S454  **the refactor's step 1 (DEC-408), S440 in S423's record until DEC-442; after S126's landing and S351** -- the search's and the transposition table's files: a comment-only commit proved by `tools/object_identity.py` and read old against new by a clean reader, then the dead and redundant code of S423's record by INV-6, every moved mutant shown killed, DEC-141's second tier; lands before S102's carried diff, which rebases; no step alters play
42. S441  **the refactor's step 2, after S454** -- `leaf_walk` leaves the engine library for a support library under `tools/support/` the tests and `datagen` link (DEC-408 (3)); `mutation_check.py`, `object_identity.py`, `S423_lines.py` and `cmake/pgo.cmake` widened with it; the engine's objects identical, its nine mutants re-anchored and killed
43. S435  after S433, S434 and S423, not beside another step editing the same section -- DEV_MANUAL.md in a newcomer's order, per-step history out, three or four commits (DEC-409 (2))
44. S437  after S433, S434 and S423; lands on the owner's yes (DEC-409 (3)) -- AGENTS.md and CLAUDE.md in one diff with DEC-416 (a), (b), DEC-411 D-d, DEC-408 (6) and the drafted rule lines
45. S386  after part II's `src/` entries and S126's close -- the code clean-up, code only (DEC-392 (3)): dead code, stale TODOs and false statements, `MANUAL.md`'s entry on futility pruning, razoring and singular extensions and the "S220 measures the trend" sentences among them; the dormant terms documented as dormant; INV-6 at every commit; **step 3 of the owner's refactor (DEC-408), widened by S423; `UCI.txt` leaves the tree here (DEC-411 (1))**; its file carries S423's amendment of 2026-12-10, the dead code and the false statements of S423's record by file
46. S436  after S386, before S390 -- specs.md current only; MANUAL.md and TOOLCHAIN.md without change history; the option table and the checks' phrases kept
47. S442  **the refactor's step 4, after S348, S353, S411 and S386** -- board, generator and parsers: comments, then compaction, by object identity and INV-6; `data_structures.hpp` stays one header; lands before S102's carried diff; second tier
48. S443  **the refactor's step 5, after S351, S354, S393 and S386** -- the UCI front end: comments, then compaction, by object identity, INV-6 and `test_uci_surface`; second tier
49. S444  **the refactor's step 6, after S126's landing, S382, S383, S426 and S386** -- the evaluation's comments and dead code, the term definitions to one `adocs/` document, the move ordering out of the evaluation's files; the zero-weight terms stay; lands before S102's carried diff; second tier
50. S445  **the refactor's step 7, after S126's landing** -- `search_params.hpp` one line per parameter, comment-only, by object identity in both builds
51. S446  **the refactor's step 8, after S442 to S444; the checkpoint: its result and a bench reading are shown to the owner and S447 and S448 start on his word** -- the test- and tool-only code that moves cleanly into S441's support library, each symbol first shown not needed by a release, a tune and a Debug link; the probes kept; second tier
52. S447  **on the owner's word at S446** -- the refactor's step 9: `negamax_at`, `quiescence`, `load_FEN` and the root loop as labelled stages, `generate_moves_body` and `make_move_impl` under 150 lines, templates to tables where not slower, one constant form, `color`, one way to the attack tables; INV-6 and instruction counts per commit; second tier
53. S448  **on the owner's word at S446, after S447** -- the refactor's step 10: layout, killers per ply, 16-bit correction entries, one set of Zobrist keys, unmake through the side-templated hooks (the accumulator hooks stay, INV-4), `x ^ 8`, no redundant legality scans; each kept only if simpler or measured above DEC-266's floor; second tier
54. S449  **after S448, or after S446 if the owner declines S447 and S448** -- the refactor's step 11: one fast test for the style rules a script can check; the `AGENTS.md` rule is S437's
55. S429  after the refactor's last change to the inherited files, before S387 (the owner, DEC-412) -- a clean auditor compares the inherited `src/` lines the 2026-09-10 audit recorded no comparison for (about 1140, 1233 with `bitboard.hpp`'s table layer, as S385's F5 counts them) with the tutorial engine; a dated report under `adocs/audit/`, every finding a step or a decision before S387; the refactor's last change to those files is S448's, or S446's if the owner declines S447 and S448
56. S450  **after S449 and S429, before S387** -- the refactor's step 12: one `{-5, 0}` non-regression SPRT of the refactored tree, pre-registered by the coordinator (41861 games, 19.84 h, at the midpoint), and the mutation pass over every mutant
57. S387  the last `src/` change -- version 1.0.0 from CMake's project version into `id name Chesso 1.0.0 <sha> <arch>`, every identity check reading both forms; `specs.md` and `MANUAL.md` before `test_uci_surface` (SURFACE)
58. S388  on the tree S387 leaves, frozen from here -- the TESTS gate in both builds, `gate_extra.sh`, the Debug self-play and the full mutation pass over `tools/mutants/`, at night (13.7 to 18.5 h); in the same compile window, S345's profile re-taken on the frozen tree for the release's evaluation cost (its 2026-12-06 amendment; 1.5 minutes of counters in a quiet window, then about 30 minutes of callgrind), the reading S391's record cites
59. S366  **moved here from the fillers (DEC-394)**, one night on the frozen tree -- `build_release.sh` proves the binaries it ships are the commit it was run at, and is known to still work (`2026-12-01_tools_methods-F12`)
60. S389  **conditional: played only on an H1 of S126 (DEC-392 (1)), otherwise closed unplayed** -- the release gauntlet at 10+0.2 and 30+0.6 on the anchors the owner rules on S380's recommendation, pre-registered and read alone, on `rating.sh`'s plain Release build as DEC-389 was; the anchors' harness warnings with their counts, Nawito 22.07's among them, put to the owner beside S380's recommendation; the batch's argument-list proofs or a rated smoke first; 30.4 / 30.8 / 35.0 h on sixteen anchors; **the owner rules the sixteen (DEC-415)**
61. S390  after S389 on an H1, after S366 otherwise -- the release notes at the top of `MANUAL.md`: version, commit, bench, the rating with its coverage sentence as DEC-389 states it and the build it was read on beside S366's speed ratio for the shipped binaries, the short-mate-line count from S126's SPRT log, the known limitations with the endings still drawn, what is carried out of phase one; `README.md` untouched
62. S391  after S390 -- the phase's record: what phase one cost and bought, every figure printed from the ledger, `git log` and the step files by a script
63. S392  last -- the cut: the local annotated tag `v1.0.0` for the owner to push, the archive under DEC-235, `status.md`, and the decision that records the transition (DEC-014, DEC-384)

### IV. Carried out of phase one, by name (DEC-394)

Each goes to phase three, after the network, unless its entry says otherwise, for the reason the entry gives. None
holds the machine in phase one.

64. S127  **carried out of phase one, DEC-392 (1): behind the first shipped net; its phase, two or three, not ruled** -- the last SPSA lane over the whole search parameter set and an independent SPRT of what it returns: a lane fitted now is fitted to the evaluation the network replaces (DEC-372 (3)); DEC-139's `NodesTime`, DEC-200's `TmHardPercent`, the methods study's proposal 7 and DEC-368's trigger ride with it
65. S457  **carried out of phase one by name, DEC-444 (4): not started; whether it is played before the release is the owner's, put to him on 2026-12-12** -- the full-density fit of S126's density reading (DEC-371 (1), DEC-443) as a candidate against HEAD: 14550543 rows of the corpus's 132716 games, 109.6 a game, against the landed fit's 6064697 at 46 a game at most, d = +0.00074526 +/- 0.00010566 on the early stop's file, a held-out loss and not strength (DEC-444 (2)); guarded on fresh games as DEC-371 (1) guarded the landed fit, with readings that separate rows from weighting, and decided by one SPRT, each outcome's meaning its pre-registration's (DEC-444 (3)), by the design DEC-445 rules, which starts nothing; not closed now because DEC-392 (1) made S126 the release's only strength work and DEC-394 (4) puts the next fit of the hand-crafted evaluation in phase three; the density stage's outputs kept whole under `.tuning/` until it closes or is dropped (DEC-444 (5))
66. S431  **carried to phase three with S129's place (DEC-392 (2)); the owner's route (A), DEC-417** -- three- and four-man endgame tables computed by the engine's own retrograde generator and probed in the search and at the root, written from the literature and from no generator's or prober's source; no Syzygy file; a Stockfish binary with tablebases as the oracle; then an SPRT with adjudication off
67. S401  **carried, S345's 2026-12-04 amendment and DEC-392 (1); S345 (3) ranks it first** -- the move picker returns today's pick without a data-dependent branch: the selection sort is 9.47 / 9.11 % of instructions and 21 % of simulated mispredictions; estimate +4 to +10 %, derived (not a measurement), every corner above DEC-266's 2 % threshold; that no node changes is its first accept, by INV-6, then DEC-266's timing
68. S032  **carried, DEC-394; S345 (3) ranks it second** -- PEXT sliding attacks where BMI2 exists, keeping magics as fallback: the slider lookups are 7.41 % of bench's instructions and 7.10 % of pos11's, and PEXT is estimated at +2.2 to +4.6 % alone (S345's profile, derived; not a measurement), its low corner just above DEC-266's 2 % threshold, so DEC-266's method plans the timing; a network takes the evaluation's share of those lookups and leaves the generator's, SEE's and the pins'; behind S401
69. S402  **carried, S345's 2026-12-04 amendment and DEC-392 (1); S345 (3) ranks it third** -- one magic entry per square with the shift precomputed: GCC rebuilds `64 - relevant_bits` at every lookup, 2.61 / 2.55 % of instructions; estimate +0.8 to +1.5 %, derived, under DEC-266's 2 % threshold and above every A/A floor measured here (0.14 to 0.78 %); portable; perft and INV-6 first; S032's fallback if it lands first
70. S102  **carried, DEC-394; its terms stay in the tree at zero weight, documented as dormant (DEC-392 (3))** -- outpost and space terms, 24 tuner columns frozen in S126's fit: its own file forecasts about zero (F06) and a network supersedes hand-crafted terms (DEC-138); waits for a ruling that the hand-crafted evaluation stays the player beside a network; no screen script exists yet
71. S266  **carried, DEC-394** -- a complexity term moves the endgame score toward or away from zero, never past it: forecast about zero and superseded under a network (DEC-138); waits on S102's screen (DEC-374 (2)) and the same ruling
72. S133  **carried, DEC-394** -- the piece-square tables become king-relative: the cheap end of a network's king buckets; waits for the network's input design, and drops by a decision if a network with buckets ships
73. S025  **carried, DEC-394** -- retry searching losing captures after the quiets: its premise, capture history, is not in the tree (S023 v1 read H0) and the ordering measured slower three ways (DEC-022); waits for a capture history returned by a decision
74. S265  **carried, DEC-394** -- a late capture or promotion that SEE does not call losing reduced on its own schedule by capture history: the same absent premise (DEC-258 (8), DEC-273); waits with S025
75. S311  **carried, DEC-392 (3); parked by the owner, DEC-342** — a comment rule in `AGENTS.md` and `tools/comment_budget.py`: the owner parked the comment work as inconclusive and ruled "clean up the code" to be the code; waits for the owner's word, as parking it was; for src/ the rule is DEC-408's list in DEV_MANUAL.md and S437's STYLE rule, and what stays parked here is the rule for what is outside src/
76. S312  **carried with S311, DEC-392 (3)** — the log-shaped comment blocks become what the code cannot say, with current values, read old against new; its src/ part is the refactor's (DEC-408), whose comment steps S454 and S442 to S445 carry its clean-reader review and its stop rule as accepts; what stays parked is outside src/
77. S313  **carried with S312, DEC-392 (3)** — five steps after S312, comment tokens per step are measured again and the cleanup's verdict recorded, zero included; the src/ clean-up it would measure is the refactor's (DEC-408), S454 and S441 to S450

**Carried with no step file**, each to phase three unless it says otherwise:

- **Search heuristics without a step**: threat-indexed, pawn-structure and low-ply quiet histories; double and negative
  singular extensions (DEC-138); DEC-222 (1)'s two consumers of the correction, in quiescence and as a reduction and
  margin input. Each is read against the hand-crafted evaluation's scale, and none has a measured band here.
- **Evaluation terms without a step**: fifty-move damping of the static evaluation (DEC-258); fortress detection and a
  castling-ability term (S217, DEC-192); an evaluation cache kept across moves (DEC-257), whose value is the
  evaluation's cost, which a network changes.
- **Parallel search** (DEC-175) and **the experiments DEC-014 named** sit in phase three after the carried points
  (DEC-392 (5)); parallel search is worth nothing to the 1CPU entry (`adocs/past_the_mark_proposal.md`, section 4).
- **Interface items** DEC-138 defers: pondering (the bare TODO in `command_ponderhit` goes in S386, the feature stays
  absent), MultiPV, Chess960 and contempt. **And `go mate N`**: a missing feature, not a defect -- the engine accepts
  it, logs it and searches as the rest of the line asks, or for its 1000 ms fallback when nothing else bounds the
  search, and answers `bestmove`, as `MANUAL.md` documents and UCI allows for what is not implemented. No earlier
  decision defers it (DEC-138 does not name it); DEC-394 does, by DEC-138's reason. S390 states them as limitations.
- **The methods study's proposal 5**, its screen half (fresh games decide and report), with the screens of S102, S266
  and S133; its refit half is DEC-381 (4)'s and was taken.
- **DEC-381 (4)'s corpus regenerated by the converting engine**: S126 runs on the filter (DEC-387 (1)), and the next
  fit of the hand-crafted evaluation is phase three's.
- **The refit's and the proofs' leads**: S126's, the king-safety curve's endgame half switched off under a queen attack
  by a weight at -512 that 1694 rows see, and parameter 1163's coverage if S126 does not land; S368's, a ninth pawn
  refused, kings sharing the men's squares, fifteen men shared between tables and pawn arrays, a pawn's cells bounded
  jointly, and `king_safety_packed` the first bound a uniform growth meets, at 1.333. Each binds only a later fit's
  room.
- **The reported score's reliability, in S028's form** (5582 moves of 98 games against Stockfish at 3000000 nodes,
  2026-08-11): re-measured on the network engine, since the score it measures is the evaluation the network replaces
  as the player; the release notes print S028's figures with their date and the refits they predate (S390).
- **On H0 or no verdict of S126: DEC-258 (3)'s drift point and S374**, to the next block boundary, with S374's entry
  moved here then.
- **A shorter-than-true mate by another route**, which `MANUAL.md` records as not excluded and unmeasured: a search
  question the network and its lane change.
- **What S379 sends to phase three**, by its record (`adocs/data/S379_side.txt` and the three readings, DEC-397):
  S, unseen then seen (class share of the sampled losses 16.1 %, 13.2 % and 17.9 % in frames A, B and C, and frame
  A's screened-in draws) and L, slide (28.8 %, 36.8 % and 29.9 %, and the screened-in draws of A and B), each with
  the share of its cost the deeper search removes (S 74.5 / 68.8 / 62.8 %, L 47.6 / 44.4 / 54.8 %); K (frame B's
  screened-in draws, 8) and R under +100 (frame B, one draw), with counts and intervals and no share, because the
  re-ask did not ask them; beside them, as a count and not a class, frame A's 60 of 103 losses in O meeting S's
  first condition outside its two-move window ((f), `19bc864`); each waits for the network engine, on which it is
  read again.

**Dropped by decision**, each recorded by DEC-394:

- S013's late move reduction SPRT that never concluded: superseded by the reduction verdicts since (S098 v2, S236,
  S261's lane), and nothing depends on it.
- S015's quiescence SEE, never re-measured: folded into S022, which read H0 (v1) and no verdict (v2).
- The enrichment pass, research sections written as steps near the top: it ends with phase one; a carried step gets
  its research pass when it returns.
- The methods study's proposal 1, a ridge toward the shipped vector: DEC-379 found its premise contradicted by the
  readings.
- The methods study's proposal 4, more anchors near the mark: done, by S152 (DEC-382 (2)) and S375.
- S369's trade, `test_mate_pv` announcing KRvK's mate later: a measured trade accepted with mop-up (DEC-381 (2)).
- Mate distance pruning and quiescence checks: refused by DEC-087, and they stay refused unless a phase-three
  decision reopens them.

### V. Phase two, not started

78. S029  **phase two; parked, not started (DEC-054, DEC-179, DEC-378, DEC-384 (2)): nothing before phase one is closed** — a perspective network evaluation trained on chesso's own self-play
79. S360  **phase two; parked with S029, not started (DEC-378, DEC-384 (2))** -- the network lane's step files written from the proposal's section 6, the owner's open choices restated whole
