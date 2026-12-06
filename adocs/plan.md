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

## Where chesso stands, 2026-12-04

**Re-derived on 2026-12-04 for the close, from the ledger at 68 rows, the last S369 (`b5948dd`), and from DEC-389's
reading.** The 2026-12-01 derivation it replaces, with S267's per-anchor lines and its arithmetic against S240, is in
`git show 19bc864:adocs/plan.md`.

- **The rating, certain (DEC-389).** Over sixteen anchors, S152's nine and the seven S375 admitted, on `0178dd8`
  (bench 4586026): at 10+0.2 **R 3045.69, h 22.52, R - h 3023.17**; at 30+0.6 **R 3044.32, h 14.41, R - h
  3029.91**; h is DEC-369 (1)'s t half-width of the anchor mean. In the reading's words: "the anchors were extended
  because the first interval missed 3000, so this interval covers less than its nominal 95 %; no correction is
  applied (DEC-385 (2))" (`adocs/data/S375_ext_10_reading.txt`, `adocs/data/S375_ext_30_reading.txt`).
- **The claim, S152: met by DEC-258 (1), not certain by DEC-385.** R 3034.87 over nine anchors at 10+0.2, h 37.32,
  interval 2997.55 to 3072.19; at 30+0.6 R 3043.94, h 26.53, interval 3017.41 to 3070.48
  (`adocs/plan_done/S152_rating_checkpoint_after_search_block.md`).
- **HEAD plays as that engine.** `19bc864`'s bench is 4586026, `0178dd8`'s: S368 changed proofs and comments only,
  `No functional change`. S126's candidate, staged in its worktree, reads 4299093 and is played by its one SPRT; on
  an H1 the release is another engine and is rated alone (S389, DEC-382 (7)).
- **Why the anchors disagree** (Cochran's Q 71.80 on 8 df at 10+0.2, 42.89 at 30+0.6, over the claim's nine) is
  S380's question, and **where the games are lost** is S379's. Neither re-reads a recorded reading.
- **The drift series** against `1680439`, the build S240 rated, at 8+0.08, 2000 games a point: +147.40 +/- 12.91
  (2026-10-14), +293.62 +/- 17.15 (2026-11-01), **+334.88 +/- 18.89** (2026-12-01, `81db9a3`;
  `adocs/data/S267_drift.tsv`); the same pair at 32+0.32 read nElo 498.45 +/- 15.23, 1.055 +/- 0.047 of the 8+0.08
  nElo (`adocs/data/S267_ltc.log`). Estimates, never verdicts and never a rating (DEC-108). On an H1 of S126 its
  close takes the series' next point and S374's near point beside it; on H0 or no verdict both wait for the next
  boundary, since they would measure S369 alone, already read at +0.78 +/- 3.30.
- **The last list reading before the search and evaluation blocks**: about 2766 on 2026-09-27, S240's five-anchor
  mean for `1680439` (`adocs/data/rating_2026-09-27_S240_ccrl_blitz.md`). Another anchor set, so the difference to
  the readings above is not a gain read on one scale.

**The ledger since `1680439`: 36 verdicts**, the rows from S238 on, S055's in `adocs/data/ledger_seed.tsv`, and
S369's (`python3 tools/ledger.py`). Each figure is a verdict's point estimate in Elo, which early stopping biases
upward (DEC-063); a drift point, a fixed match, carries no stopping bias.

- **Thirteen H1s landed a gain at the harness, +369.76 summed.** The search: S113 ProbCut +7.70, S131 quiet queen
  promotions in quiescence +17.84, S115 the fail-low pull +4.24, S116 razoring at depth one +8.36, S119 the cluster
  table +5.24, S261 the search block's fitted vector +59.78. The evaluation: S083's refit +116.07, and six families,
  +150.53 between them -- S135 piece placement +5.88, S121 mobility +19.26, S123 passed pawns +49.19, S125 pawn
  structure +22.89, S101 threats +33.87, S122 king safety +19.44.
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

**What is open** is the Open list at the foot of this file, in five parts: what is in progress (S126's one SPRT, the
drift points at its close on an H1, S379 and S380); the fillers and defects that close in phase one; the release's
own steps; what is carried out of phase one by name, with what was dropped and by which decision; and phase two, not
started.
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

**I. In progress.** S126's one `{0, 5}` SPRT of the refit is the release's only strength work (DEC-392 (1)); what
it owes before an H1 lands is listed in its entry and stays S126's; S384, the one debt with a step file of its
own, closed on 2026-12-05. **On an H1 of S126** its close, the block boundary, takes DEC-258 (3)'s drift point against `1680439` and
S374's against `81db9a3`, the last pair of phase one's series, on the engine the release plays; on H0 or no verdict
both are carried by name to the next boundary (S374's own clause; the triage's "on an H1 only"), since they would
measure S369 alone, read already at +0.78 +/- 3.30. S379 and S380,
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

**III. The release's own steps, in the order they run**: the provenance audit (S385); the code clean-up (S386); the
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
never verdicts, and none is a rating (DEC-108). S126's staged paste moves comments and one option's range top in
`src/search_params.hpp` and no pruning or reduction parameter's value; the coordinator confirms that at the landing
before the DEC-202 reading is ruled out.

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

**Re-derived on 2026-12-04 for the close, from the ledger at 68 rows, the last S369 (`b5948dd`), from the throughputs
`.moltke.local.md` and `adocs/specs.md` record, and from the step files.** Machine-hours on the workstation, low /
middle / high; the middle is one path, not an expectation. A figure no measurement gives is marked an estimate with
what it rests on. Agent work is not priced: it runs beside the machine (DEC-260). The throughputs: 2110 games an hour
at 8+0.08 on `noob_3moves.epd` (DEC-190's A/A, `.moltke.local.md`); 534 at 32+0.32 and Hash 64 (the same file's
second measurement); for a rated run, 1470, 1393.7 and 1231 games an hour at 10+0.2 and 461.7 and 406.4 at 30+0.6
(`adocs/specs.md`, `DEV_MANUAL.md`).

| entry | what holds the machine | hours, low / middle / high | priced from |
|---|---|---|---|
| S380 | its Stockfish stage and three timed stages, the night of 2026-12-04 | 9.0 / 10.2 / 11.5 | its step file's admitted stages, 9.04 / 10.22 / 11.47 (round 7 of its method) |
| S379 | frame B's last stages from 2026-12-04 15:30, and frame C | 4.8 / 5.9 / 6.9 | frame B's stage prices as S379's pricing printed them at 2026-12-04 12:40 (draws, wins, confirmation and re-ask, about 2.1 h left) and S379's table for frame C, 2.66 / 3.77 / 4.84 |
| S126 | its one `{0, 5}` SPRT at 8+0.08 | 1.9 / 12.1 / 19.9 | DEC-143's formula at 2110 games an hour, S126's section 7; the cap at 20950 rounds |
| S126 on H0 or no verdict | the 1000-pair estimate at 32+0.32; an SPRT there only if its interval clears zero | 3.75 / 3.75 / 12.55 | 2000 games at 534 an hour; S283's row, 8 h 48 m, for the SPRT |
| S374, with DEC-258 (3)'s point, on an H1 of S126 only | two 2000-game drift points at S126's close | 1.7 / 1.8 / 1.9 | S267's point, 52 m 14 s; 57 minutes at 2110 an hour (S374's file) |
| part II's harness batch | one 1000-game A/A after it (DEC-143) | 0.5 | 1000 games in 28 m 26 s (`.moltke.local.md`) |
| the rated smoke of S389 (3), on an H1 only and only if a step of the batch cannot show `rating.sh`'s argument list byte-identical | 600 games through `rating.sh`, S264's form | 0 / 0 / 0.5 | S264's smoke, 600 games at 1299 games an hour |
| S345 | a profile in a quiet compile window | 0.5 | its step file, an estimate |
| S358 | the archive pass's compression | 0.5 / 1 / 2 | an estimate, the triage of 2026-12-02; it frees disk, not cores |
| part II's `src/` fillers | `gate_extra.sh` once over them and the Debug self-play for S351 and S354 (DEC-141) | 0.8 | `GATE-EXTRA-DONE 6 stages 2541 s` at S368's landing |
| S386 | bench and `tools/search_bench.py`; a timing only if a speed effect is claimed | 0.1 / 0.2 / 1.0 | minutes in a compile window; DEC-266's 30 to 60 minutes for a timing |
| S388 | `gate_extra.sh`, the Debug self-play, the full mutation pass over 265 mutants | 13.7 / 15.7 / 18.5 | 2541 s; S118's 175 and 203 s a row (`adocs/data/S118_mutants.txt`); 240 s a row, the 2026-09-22 estimate |
| S366 | `build_release.sh`'s three profile-guided passes, bench and an interleaved timing | 1 / 2 / 3 | an estimate, the triage of 2026-12-02; its accept (2) measures it |
| S389, on an H1 only | the release gauntlet at both controls, sixteen anchors, 10688 games a control | 30.4 / 30.8 / 35.0 | 7.27 / 7.67 / 8.68 h at 10+0.2 and 23.15 / 23.15 / 26.30 h at 30+0.6, the rates above |
| S385, S387, S390, S391, S392, S393, S394, S395 and the other fillers | gates in compile windows; S395's short `datagen` run | not priced | tooling is outside these tables, as in S347's section (4) |

**The path to the version, machine-hours, low / middle / high:**

- **Shared by every path** (S380, S379, S126's SPRT, the A/A, S345, S358, the fillers' second tier, S386, S388,
  S366): **32.8 / 48.9 / 64.6.**
- **On an H1 of S126 at 8+0.08**, with the two drift points, S389 and, at the high end, the rated smoke: **64.9 /
  81.5 / 102.0.**
- **On H0 or no verdict**, with the 32+0.32 estimate and, at the high end, its SPRT reading H0; no drift point, no
  S389: **36.6 / 52.7 / 77.2.**
- **On H0 at 8+0.08 and then an H1 at 32+0.32**, the refit landing in S283's form, the drift points, S389 and, at the
  high end, the smoke: **77.5 / 94.1 / 114.6.**

At the 5.90 machine-hours a day the record showed from 2026-10-08 to 11-13 (S347's windows,
`adocs/data/S347_machine_hours.txt`), the H1 path is 11.0 / 13.8 / 17.3 days and the H0 path 6.2 / 8.9 / 13.1; at
18 hours a day, 3.6 / 4.5 / 5.7 and 2.0 / 2.9 / 4.3. The largest item every path shares is S388's mutation pass,
whose rows are measured on a fast label two thirds the size of today's. An estimate from the ledger and the step
files, re-derived at every verdict (DEC-136), never a schedule.

The earlier prices are history: on 2026-10-08 the whole plan was priced at roughly 250 to 320 machine-hours, and on
2026-12-01 S346 priced the order S126, S152, S127 at 34.3 / 57.3 / 148.2 (`git show 19bc864:adocs/plan.md`, "What
this costs"). S391's record sets them against what was spent.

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

- S404  **`tools/gate.sh` asks what git does not see outside `src/` too** -- in both modes, before the suite: no untracked file, ignored or not, under `tests/`, `tools/`, `cmake/` or at the root as `.clang-format-ignore`, `PreLoad.cmake`, `Platform/` (`__pycache__/*.pyc` and the gate itself excluded), the same inside the `tests/doctest` submodule in a refusal of its own (removal the remedy), no flag hiding an edit at the root or under those three; a tracked, pattern-free root `.clang-format-ignore` in place of a walk above the checkout, held by the suite; the inputs traced with `strace` over configure, build, preprocess, suite and format check; cases 65 to 70 in a fourth entry, `test_gate_inputs`; 288 of 288 mutants killed (S400's 172, G143 to G219 and G224 to G234, the fast check's 24, C01 to C04), S400's G128 only at the run's load (S405 (8)); ordinary path identical, 66-commit sweep the same from both gates with the submodule checked out and not; `adocs/` unasked (D-a), S408 filed
- S358  **Every finished run a record names is in the owner's archive, verified, and the owner has the list of what may leave the working disk; nothing was deleted** -- `adocs/data/S358_archive_table.py` reads `.tuning/` against the archive folder, by du's allocated blocks with `coord/` split one level, a unit over 100000000 bytes: for each entry the records that name it (the plan's three shared views apart), the tracked scripts that read it (a literal in their code, or a data file tied to them by stem or by a join of a fixed list of literals), the symlinks into it, the archives that hold its files and their sidecars, and a status; the table and the candidates file one reading of the commit's tree at 13:05: 43 units, 29 held (40595.1 MB; 15 of them, 3351924736 bytes, held only by a read or a link), 13 archived whole (1933.2 MB), `coord/S119_files` open while S406 names it, and 2301 entries under the threshold, never candidates; 81 archives added, 635579244 bytes (16 in round one; 65 in round two, every finished run under the threshold that a record names, one per step), each built under `.tuning/`, `xz -t` and `sha256sum -c` passed, its member list equal to its manifest, moved archive then sidecar and checked again inside the folder; the folder holds 135, every sidecar passing, the 70 older ones unchanged by sha256; the question in DEC-265's form in the step file, its list `adocs/data/S358_removal_candidates.txt` (A1 10 units, 1419927552 bytes in 8 archives; A2 three SPSA lanes, 513224704 bytes, whose engine snapshots no archive holds), each unit with the tracked files that name it and its restore command, `--verify` passed on all 13; recommended: remove nothing now, A1 once its archives are confirmed on a second machine and `--verify` passes just before; a reading given its run as an argument is beyond any search, so a re-run over a removed unit restores it first; `--verify` and `--manifest` refuse a unit whose path leaves `.tuning/` or passes through a symlink, before any archive is read; `DEV_MANUAL.md`'s archive section; `test_s358_archive_table` 148 checks, every write of its helpers checked to lie in its temporary directory, which is its working directory, its git in an environment built from nothing with its repository search stopped at that directory, stopped if any other variable is set, its own git calls run there and refusing a path outside in four forms (absolute, after `--option=`, climbing, an existing name), a new name under the test's link not, 166 of 166 single-site cuts killed (`adocs/data/S358_script_mutants.py`), each in a decoy repository of its own, none moving it, its home or an inherited repository; both gated builds 83/83 each under `unshare`, none skipped; nothing deleted but the step's build folder; S406 filed for the trees in `coord/S119_files` and `coord/S101`, the 15 units held only by a read or a link and the 51 runs no record names. No `src/` change
- S345  **No independent description of the Syzygy format exists; the second profile ranks the move picker first** -- (1) sixteen sources read and thirteen declined with their reasons, none passes the test; proposed "keep as a different step", an own retrograde generator for three and four men, written into S129's file, its step text pending the owner's route (`adocs/data/S345_tablebase_sources.md`); (2) callgrind on `02c12ad`, `.text` identical to the timed build and within 0.07 % of `perf_counters`' instructions: the evaluation stage 11.58 / 11.49 %, `negamax_at` 9.52 / 9.94 %, the selection sort 9.47 / 9.11 %, the generator 4.44 / 4.25 %, `threat_terms` 4.13 / 4.46 %, the slider lookups 7.41 / 7.10 % (`adocs/data/S345_profile_audit.md`); (3) ranked S401 the move picker (estimate +4 to +10 %, derived, every upper corner held to the measured cycles), S032, S402 a per-square magic entry, S030 last and proposed retired; the release baseline re-taken on the frozen tree (S388's amendment, which S391's record cites)
- S400  **`tools/gate.sh` judges the tree a commit holds** -- in both modes, before the suite: no file under `src/` that git does not track, ignored files included (`--message` asked nothing of the kind, and by ref S350's `--exclude-standard` passed `src/build-x.cpp`), and no `src/` path whose skip-worktree or assume-unchanged flag hides a working file that is not its index blob (read with `git hash-object`); every run of a binary -- the bench, a cached parent's `uci`, the parent's bench -- ends within `probe_deadline`, 60 s from its own start, the Release `CHESSO_TEST_TIMEOUT` (bench measured 1.17 to 1.25 s native, portable and tune), written by hand without `timeout`: the binary in its own process group, killed with every child at the deadline, on output cut short and by the exit trap, `GATE-FAILED` naming it; a `Log |` path with a `.`, `..` or empty component refused in both modes (history: 48 lines, none so spelt); cases 57 to 64 in a third ctest entry `test_gate_tree`, red first, 54 failures on `83ed040`'s gate, every case among them, cases 1 to 56 unchanged and `ok` on both gates; the fast check's five surviving cuts and one wording cut killed by rows added to cases 58, 59, 60 and 62 (a header in each `src/` rule, a binary printing past the deadline, a suite longer than the deadline, a mis-spelt log path in a subdirectory, each mode's words); 172 of 172 mutants killed (`adocs/data/S400_script_mutants.py`: S359's 132 with G38 and G39 re-cut where the untracked check moved, every S359 row and every row of S400's first table still red on its cases, G103 to G142 over S400's rules, the production deadline's cut killed by the golden alone); the ordinary path unchanged: `--message` with the real suites on S369's verdict commit and stubbed on a documents-only, a `Bench:` and a `No functional change` commit, calls byte-identical, exits equal, output identical under S350's normalisation and byte-identical where stubbed; 63 commits by ref, `d6eaeb0..83ed040` and every commit with a `Log |` line among them, the same verdict and output from both gates, none refused; both gated builds 81/81 each under `unshare`, none skipped, `test_gate_script` 29.3 and 31.6 s, `test_gate_standing` 14.0 and 14.5 s and `test_gate_tree` 24.6 and 27.4 s of 60 under `ctest` at a one-minute load of 0.8 to 0.9, `test_gate_tree` at most 29.6 s under 12 busy loops; S403, S404 and S405 filed. No `src/` change
- S373  **The SPRT's stopping rule is priced on the project's own record, and no rule beats today's by the first branch: the zero is recorded** -- `tools/sprt_replay.py` recomputes the GSPRT LLR from every printed pentanomial block (Van den Bergh's notes, [L9]) and holds it to the printed two decimals on all 36012 blocks of the 64 committed logs; on the 46 `{0, 5}` logs its cuts reproduce section 1 exactly (201652, 142678, 101766 games saved at 12000, 16000, 20000), and the difference from the study's 45 / 556630 is S272's 716 games; `tools/sprt_sim.py`, on the latest A/A's pentanomial shifted by the GSPRT's own constrained fit, gives today's rule P(H1) 0.0434 at 0 and 0.7849 at +5, and its uncapped Wald test meets DEC-143's 25591 / 41861 and 0.05 / 0.95 within two errors; every candidate accepts a true zero more often than today's (cap by sign +0.043, cuts +0.11 to +0.17, 2-SPRT at A = 2.29865 +0.009), so none clears (5)'s first branch, and every candidate's P(H1) at 0 is above 0.05 (lowest the 2-SPRT, 0.0522), so at a bar of 0.05 the second branch would read zero too; under the prior fitted to the 49 `{0, 5}` rows (form B, a deconvolved two-normal mixture, the reading; form A, two-class, the sensitivity) every rule's true nElo per machine-hour is printed -- today 2.86 / 1.38, the cuts 3.69 to 4.81 / 1.88 to 2.68, the cap by sign 2.88 / 1.38, the 2-SPRT 2.23 / 1.10 -- a figure that scores a shipped zero as free; the second branch's frontier is printed and unread, waiting on choice (a); after two fast checks the tests pin every line whose break moved a printed figure that the two checks and the mutant script found: `test_sprt_tools` registered (66 cases), 81 of 81 mutants killed and one argued equivalent, and the reading regenerated byte for byte after the prior's assembly moved into helpers; 81 fast tests in each build, beside S359's `test_gate_standing`. Nothing of the test's stopping rule changed. No `src/` change

## Open

**Restructured 2026-12-04 for the close of phase one, on the owner's rulings of that day (DEC-392), as DEC-394
applies them.** S375 read the rating certain at both controls (DEC-389), the first of DEC-384's three conditions; the
other two -- the open points closed or carried out of phase one by name with the code cleaned up, and the engine
versioned -- are what this list serves. The order's history before today is in `git show 19bc864:adocs/plan.md`.

### I. In progress

1. S126  **in progress; the release's only strength work (DEC-392 (1))** -- every shipped constant in the evaluation refitted, on the filtered labels with mop-up frozen at its shipped weights (DEC-387); T0 chosen and its guard passed on 2026-12-04, pasted in `chesso-s126r` (bench 4586026 -> 4299093); its one `{0, 5}` SPRT at 8+0.08 plays directly after S380's timed stages, 12 to 20 hours, the machine alone (DEC-391, DEC-393); **owed before an H1 lands, all S126's (S384 closed on 2026-12-05):** `S126_coverage_rows.cpp` for parameter 1163 in S121's rule, M06a's ply-2 direct guard re-picked by its script, the mutation pass's phase 2, the threats plant's entry (a `slow` family or a raised TIMEOUT, the coordinator's at the landing), the owner's ruling on `test_tuner_gradient`'s 1e-6 recurrence (DEC-371 (9)), and the fast check over the paste's diff; on H0 or no verdict nothing lands, the 1000-pair estimate at 32+0.32 is taken, and an interval clear of zero on the positive side opens an SPRT there in S283's form
2. S374  **conditional: on an H1 of S126 only**, directly after S126 at its close, after DEC-258 (3)'s point against `1680439` on the same HEAD -- the drift series gains a 1000-pair point against `81db9a3`, S267's HEAD, the increment read at about +/-11 Elo instead of +/-25; the last pair of phase one's series, on the engine the release plays; on H0 or no verdict both points are carried by name to the next block boundary, since they would measure S369 alone, read at +0.78 +/- 3.30 (S374's own clause); moving the pin stays the owner's (methods study, proposal 6)

### II. Finished in phase one: the fillers and defects

DEC-171 closes every filler inside the block boundary it sits in, and the close of phase one is the last. By reach:
what the engine reads and its proofs first, in `src/` and after S126 closes; then the harness, as one batch after
S380's games, S126's SPRT and S374's points where they are taken, with one A/A and nothing played between the
batch's first change and it; then the gate, the SPSA driver, the tuner, its fixture and the corpus tools, and the
stopping-rule study; then the documents and the archive.

3. S351  filler (DEC-171), what the engine reads over UCI -- a `position` with an unknown base changes nothing (`2026-12-01_adversarial-F05`)
4. S354  filler (DEC-171), what the engine reads over UCI -- the UCI reader splits on tabs (`2026-12-01_adversarial-F08`)
5. S393  filler (DEC-171 (b)), what the engine does with `setoption name Hash` -- a value inside the advertised range that the machine cannot allocate in full is reported over UCI, the table halved or dropped said in one `info string`, where today only the log knows (`MANUAL.md`'s known bugs; the coordinator's ruling of 2026-12-04)
6. S353  filler (DEC-171), what the engine reads in a FEN -- a FEN fullmove number is read whole or refused (`2026-12-01_adversarial-F07`)
7. S383  filler (DEC-171), named in S126's pre-registration -- `evaluate()`'s own width is proved or clamped: no compile-time proof holds its result inside the transposition table's 16-bit field or under the mate band (the asserts imply 33933 at HEAD; the release build clamps on store, a Debug build asserts); the largest value reached on 1.8 million aimed boards is 24693 (found by the review of S368's proofs, 2026-12-04)
8. S382  filler (DEC-171), named in S126's pre-registration -- `ks_curve_reach` counts fifteen attackers of a type: the king-safety curve's overflow proof assumes at most ten knights, bishops or rooks and nine queens where `load_FEN` accepts fifteen of one type; not binding at HEAD (14709 of 46340 at fifteen a type) nor at S126's two fits (found by the same review)
9. S348  filler (DEC-171), the parser the chess tools read positions through -- the SAN parser refuses illegal castling and keeps a full disambiguation, so `pgn_to_positions` and the book builder never apply another move (`2026-12-01_adversarial-F01`, `-F03`)
10. S371  filler (DEC-171), the harness batch's first, after S380's games, S126's SPRT and S374's points where they are taken; its 1000-game A/A (DEC-143) is taken once, after S372, the batch's last, with nothing played between the batch's first change and it, and on a failure the batch is bisected by change -- `rating.sh`, `fastchess.sh` and the probe stage end their engines on every exit path; a fastchess killed by a signal left ten engines at full speed on 2026-12-02 (DEC-383 (4))
11. S377  filler (DEC-171), with S371 -- `rating.sh` and `fastchess.sh` state the resign adjudication fastchess implements, and a run's record counts the decisive adjudications that fired without both engines agreeing on the loser (`2026-12-03_claim-F03`)
12. S361  agent work, with S356, in the harness batch -- `fastchess.sh` decides an A/A from what reaches the binary and refuses a candidate that is not a Release build; `rating.sh` the same (`2026-12-01_tools_methods-F01`, `-F02`)
13. S356  filler (DEC-171), with S361 -- `fastchess.sh`'s identity check holds the stamp to its own test, as S349 made `rating.sh` (found by S349)
14. S363  agent work, in the harness batch after S361 -- the harness resumes a match stopped under DEC-362 itself, with the binaries it started with and the same void checks (`2026-12-01_tools_methods-F04`)
15. S355  filler (DEC-171), in the harness batch, before S389 -- the rating tool's request names nobody and the list is fetched before the first game (found by S267's prep)
16. S372  filler, the harness batch's last, after S371 -- every machine run leaves a row of its hours, and a runner starts a list's pre-registered stages one after another, so a night is used to its end and the record shows it (methods study, proposal 2; S347 (2); DEC-377 (4)); **the batch's one 1000-game A/A follows it**, read with `adocs/data/S105_pairs.py` before the next verdict or rated run (DEC-143); each of S371, S377, S361, S355 and this step, which edit `rating.sh`, shows the `fastchess` argument list byte-identical in both modes as S370 did, or a rated smoke is owed before S389 (S389 (3))
17. S403  filler (DEC-171), after S400, in a day session on the MacBook -- the gate's `tree` part run on bash 3.2 and recorded, S400's fast check's three readings of 3.2 checked there (the terminal handed to the gate's group after the probe's `wait` when `tools/gate.sh &` runs with stderr on a terminal, a missed kill if `set -m` gives no group in the process substitution, a `Killed: 9` notice); and, by its 2026-12-06 amendment, the `inputs` part run there too, for its 3.2 forms and as case 70's first reading of the root `.clang-format-ignore` on the Mac's clang-format, its version recorded, a red precondition brought back before the Mac's next gated commit (S404's second fast check)
18. S405  filler (DEC-171), after S400 -- the gate's small remainders, one step: a symlinked `Log |` path judged the same in both modes, `GATE-FAILED: exited 0` printed on INT, TERM or HUP while the gate exits 130, 143 or 129, a probed binary's child that leaves its group, `stty tostop`, and the two cuts of the probe's clock that survive S400's rows, each held by a row red on it: the start cached at the gate's first probe, which would refuse the parent's bench after a fresh `--build-parent` build, and the deadline doubled, which case 60's 10 s allowance admits; and, by its 2026-12-06 amendment, S400's G128 surviving twice at load (six jobs near load 7; four jobs at nice 10, load 4.4 to 5.0), against 11 of 11 and 7 of 7 kills by hand, reproduced or recorded, and `test_gate_tree`'s 51 to 55 s of 60 at nice 10 under 12 busy loops measured under `ctest` and split or recorded (S400, its two fast checks, S404)
19. S408  filler (DEC-171), after S404 -- `adocs/` made safe from what git does not see, by S404's D-a (options 4 and 5): `adocs/data/S105_pairs.py` and `S198_pairs.py` run with `-I` and every script or test the suite runs that puts `adocs/data/` on `sys.path` appends it, each shown red first importing a planted `adocs/data/json.py`; an index flag under `adocs/` refused in both modes, cases 41's and 68's flagged logs reconciled by a narrowed ask or a recorded decision; untracked files there still unasked (S404's fast check, D-a)
20. S378  filler (DEC-171), after S371 and S364 -- `tools/spsa_driver.py` ends the engines of an iteration's match on every exit path, by S371's mechanism (found while S371 was written, DEC-386 (5))
21. S365  filler (DEC-171), after S126 closes -- the tuner refuses a number it cannot read whole (`2026-12-01_tools_methods-F09`)
22. S394  filler (DEC-171), after S126 closes -- the tuner fixture's thin-margin goldens, `ADAGRAD_HOLD_STEP` and `CLAMP_PUSH`, re-derived by their own scripts with each margin recorded, never relaxed, and `tests/test_tuner_box.sh` reads the endgame-scale factors by the layout's offsets instead of `tail -n 37` (S102's fast check)
23. S395  filler (DEC-171), after S365, whose parser it reuses -- `datagen`, `feature_audit` and `margin_census` refuse a number they cannot read whole; what S365's `excludes:` leaves read and reported closes here (the methods study's section 18)
24. S357  filler (DEC-171) -- `datagen` reads the last position of a game stopped at its ply cap; phase two's first corpus is `datagen`'s (found by S352)
25. S406  filler (DEC-171), after S358, before S392's cut -- what S358 left held or unnamed is settled, nothing deleted: (a) the trees in `coord/S119_files` and `coord/S101` shown rebuildable from a commit the repository holds, or their sources archived, and S347's read settled; (b) for the 15 units held only by a tracked script's read or a link, 3351924736 bytes, each reading script's output ruled final or its read kept, the owner deciding wherever a ruling releases a unit, the five `coord/S152` links included; (c) the 51 runs under 100 MB that no record names, 413.3 MB, each named and archived or classed scratch; the table, the candidates file and the question's lists re-derived by `S358_archive_table.py` after it (S358's hand-back)

### III. The release's own steps, in the order they run

26. S385  agent work only -- the provenance audit: every tracked file traced to this project or to a named third party with its licence; `tests/doctest`, `tests/third_party/nlohmann`, `UCI.txt`, the book and the list extracts read by hand; each gap a step or a decision before the cut (COPYING, DEC-016, DEC-104)
27. S386  after part II's `src/` entries and S126's close -- the code clean-up, code only (DEC-392 (3)): dead code, stale TODOs and false statements, `MANUAL.md`'s entry on futility pruning, razoring and singular extensions and the "S220 measures the trend" sentences among them; the dormant terms documented as dormant; INV-6 at every commit
28. S387  the last `src/` change -- version 1.0.0 from CMake's project version into `id name Chesso 1.0.0 <sha> <arch>`, every identity check reading both forms; `specs.md` and `MANUAL.md` before `test_uci_surface` (SURFACE)
29. S388  on the tree S387 leaves, frozen from here -- the TESTS gate in both builds, `gate_extra.sh`, the Debug self-play and the full mutation pass over `tools/mutants/`, at night (13.7 to 18.5 h); in the same compile window, S345's profile re-taken on the frozen tree for the release's evaluation cost (its 2026-12-06 amendment; 1.5 minutes of counters in a quiet window, then about 30 minutes of callgrind), the reading S391's record cites
30. S366  **moved here from the fillers (DEC-394)**, one night on the frozen tree -- `build_release.sh` proves the binaries it ships are the commit it was run at, and is known to still work (`2026-12-01_tools_methods-F12`)
31. S389  **conditional: played only on an H1 of S126 (DEC-392 (1)), otherwise closed unplayed** -- the release gauntlet at 10+0.2 and 30+0.6 on the anchors the owner rules on S380's recommendation, pre-registered and read alone, on `rating.sh`'s plain Release build as DEC-389 was; the anchors' harness warnings with their counts, Nawito 22.07's among them, put to the owner beside S380's recommendation; the batch's argument-list proofs or a rated smoke first; 30.4 / 30.8 / 35.0 h on sixteen anchors
32. S390  after S389 on an H1, after S366 otherwise -- the release notes at the top of `MANUAL.md`: version, commit, bench, the rating with its coverage sentence as DEC-389 states it and the build it was read on beside S366's speed ratio for the shipped binaries, the short-mate-line count from S126's SPRT log, the known limitations with the endings still drawn, what is carried out of phase one; `README.md` untouched
33. S391  after S390 -- the phase's record: what phase one cost and bought, every figure printed from the ledger, `git log` and the step files by a script
34. S392  last -- the cut: the local annotated tag `v1.0.0` for the owner to push, the archive under DEC-235, `status.md`, and the decision that records the transition (DEC-014, DEC-384)

### IV. Carried out of phase one, by name (DEC-394)

Each goes to phase three, after the network, unless its entry says otherwise, for the reason the entry gives. None
holds the machine in phase one.

35. S127  **carried out of phase one, DEC-392 (1): behind the first shipped net; its phase, two or three, not ruled** -- the last SPSA lane over the whole search parameter set and an independent SPRT of what it returns: a lane fitted now is fitted to the evaluation the network replaces (DEC-372 (3)); DEC-139's `NodesTime`, DEC-200's `TmHardPercent`, the methods study's proposal 7 and DEC-368's trigger ride with it
36. S129  **carried, DEC-392 (2); S345 (1) read no independent description of the format, and proposes "keep as a different step"** -- three, four and five man tablebase probing, written from the format description: the costliest item left with the least-known gain, and independent of the evaluation, so it loses nothing by waiting; no description passes S345's test (the designer's prose describes the design and, in 2018, the compression only in outline; his 2022 posts are written in his source's identifiers; a Stack Exchange answer is based on the probing code), so the step as written stops and its retirement is a decision (its 2026-10-08 section); proposed in its place, an own retrograde generator for three and four men inside the engine (35 tables, 38 MiB at 2 bits), its goal and accepts written at the end of `adocs/data/S345_tablebase_sources.md` and filed only if the owner rules that route when phase three takes it up; a hand-written bishop-and-knight term rides with it, not ruled, and a four-man table would subsume it
37. S401  **carried, S345's 2026-12-04 amendment and DEC-392 (1); S345 (3) ranks it first** -- the move picker returns today's pick without a data-dependent branch: the selection sort is 9.47 / 9.11 % of instructions and 21 % of simulated mispredictions; estimate +4 to +10 %, derived (not a measurement), every corner above DEC-266's 2 % threshold; that no node changes is its first accept, by INV-6, then DEC-266's timing
38. S032  **carried, DEC-394; S345 (3) ranks it second** -- PEXT sliding attacks where BMI2 exists, keeping magics as fallback: the slider lookups are 7.41 % of bench's instructions and 7.10 % of pos11's, and PEXT is estimated at +2.2 to +4.6 % alone (S345's profile, derived; not a measurement), its low corner just above DEC-266's 2 % threshold, so DEC-266's method plans the timing; a network takes the evaluation's share of those lookups and leaves the generator's, SEE's and the pins'; behind S401
39. S402  **carried, S345's 2026-12-04 amendment and DEC-392 (1); S345 (3) ranks it third** -- one magic entry per square with the shift precomputed: GCC rebuilds `64 - relevant_bits` at every lookup, 2.61 / 2.55 % of instructions; estimate +0.8 to +1.5 %, derived, under DEC-266's 2 % threshold and above every A/A floor measured here (0.14 to 0.78 %); portable; perft and INV-6 first; S032's fallback if it lands first
40. S030  **carried, DEC-394; S345 (3) ranks it last and proposes it retired** -- move_t drops the moving piece and becomes 16 bits: the move list does not miss (its code holds under 0.1 % of the modelled cycles in L1 misses), and a 16-bit move leaves the table at three entries a cluster; a guess of 0 to +0.5 %, at and under the A/A floors measured here, so a timing may not resolve it, for a change across six areas; its retirement is the owner's ruling
41. S102  **carried, DEC-394; its terms stay in the tree at zero weight, documented as dormant (DEC-392 (3))** -- outpost and space terms, 24 tuner columns frozen in S126's fit: its own file forecasts about zero (F06) and a network supersedes hand-crafted terms (DEC-138); waits for a ruling that the hand-crafted evaluation stays the player beside a network; no screen script exists yet
42. S266  **carried, DEC-394** -- a complexity term moves the endgame score toward or away from zero, never past it: forecast about zero and superseded under a network (DEC-138); waits on S102's screen (DEC-374 (2)) and the same ruling
43. S133  **carried, DEC-394** -- the piece-square tables become king-relative: the cheap end of a network's king buckets; waits for the network's input design, and drops by a decision if a network with buckets ships
44. S025  **carried, DEC-394** -- retry searching losing captures after the quiets: its premise, capture history, is not in the tree (S023 v1 read H0) and the ordering measured slower three ways (DEC-022); waits for a capture history returned by a decision
45. S265  **carried, DEC-394** -- a late capture or promotion that SEE does not call losing reduced on its own schedule by capture history: the same absent premise (DEC-258 (8), DEC-273); waits with S025
46. S311  **carried, DEC-392 (3); parked by the owner, DEC-342** — a comment rule in `AGENTS.md` and `tools/comment_budget.py`: the owner parked the comment work as inconclusive and ruled "clean up the code" to be the code; waits for the owner's word, as parking it was
47. S312  **carried with S311, DEC-392 (3)** — the log-shaped comment blocks become what the code cannot say, with current values, read old against new
48. S313  **carried with S312, DEC-392 (3)** — five steps after S312, comment tokens per step are measured again and the cleanup's verdict recorded, zero included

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

49. S029  **phase two; parked, not started (DEC-054, DEC-179, DEC-378, DEC-384 (2)): nothing before phase one is closed** — a perspective network evaluation trained on chesso's own self-play
50. S360  **phase two; parked with S029, not started (DEC-378, DEC-384 (2))** -- the network lane's step files written from the proposal's section 6, the owner's open choices restated whole
