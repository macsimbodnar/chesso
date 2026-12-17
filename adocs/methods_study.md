# Methods study: what could be better, within the rules (S367)

**What this is.** The second half of the owner's request of 2026-12-01 (DEC-377 (5)). The first half,
`adocs/audit/2026-12-01_tools_methods.md`, said what is broken: twelve findings, planned as S361 to S366. This
document says what could be better: for every method the project measures, tunes and tests with, what it does, what
the published state of the art does differently, what the difference could be worth on this machine, whether the
repository's rules allow it, and the experiment that would decide it. Written at `e3846e4` by S367's implementing
agent. **Nothing here is adopted and no step is created.** The ranked list in section 15 is put to the owner in
DEC-265's form. It builds on `adocs/testing_strategy.md` (2026-09-04: the statistics, the match regime, correctness)
and `adocs/eval_tuning_strategy.md` (the tuning literature) and does not repeat them; where they already settled a
point it is cited, not re-argued. Out of scope: the network and anything of S029's lane (DEC-378), parallel search
(DEC-175), phase two.

**How the figures were taken.** Nothing was built, played, fitted or generated; the only processes were
single-threaded readers of a few seconds under `nice -n 19`. Every figure carries one of three labels:

- *record*: read from a tracked file named beside it -- the ledger table in `adocs/plan.md` (67 rows, the last S124's
  F1), a step record, a log under `adocs/data/`;
- *arithmetic*: computed from record figures by the rule stated beside it -- sums of ledger rows; the LLR fastchess
  printed every 20 games in the committed `adocs/data/S*_sprt.log` files; S267's six per-anchor solves;
- *estimate*: a model's output -- a Brownian approximation of the SPRT, a scaling -- never a measurement and never a
  conclusion (DEC-019).

The readers are the coordinator's scratch, untracked, in `.tuning/coord/S367/`: `ledger_stats.py` (the ledger by
outcome and bounds), `llr_paths.py` and `cut_replay.py` (the printed LLR at a cut), `cut_sim.py`, `cut_sim2.py` and
`wald_nocap.py` (the Brownian estimates), `re_mean.py` (the anchor arithmetic). Each re-derives its figures from
tracked files.

**Sources.** A claim about another project or a paper carries an id `[Ln]` resolved in section 19, with author or
site, title, year and the address it was read at on 2026-12-01. Where a source could not be found the text says so
and asserts nothing. Ideas and published methods are used freely; nothing is taken from another engine's code,
tables, constants or data (DEC-016, DEC-104, DEC-105, DEC-221). Nothing here is a chess judgement.

---

## 0. Summary

**The record's one large inefficiency is the slow class, and it is a property of the stopping rule, not of the
hardware.** Of the 281.4 hours the 49 `{0, 5}` verdicts took, 196.0 (70 %) went to runs that shipped nothing: 19 H0s
in 112.5 h and five runs with no verdict in 83.5 h, four of them capped at 40000 games after about 19 h each. The 15
H1s whose point estimate was 10 Elo or more took 21.1 h; the 9 below 10 took 61.6 h for +55.0 summed (*arithmetic*
on `adocs/plan.md`'s ledger; the estimates are upward-biased, DEC-063). A replay of the committed logs' printed LLR
says a sign-decided cut at 12000 games would have saved about 36 % of those runs' games and changed one decided
verdict; a Brownian estimate says what that costs in error rates, which is the owner's trade, and that today's cap
already accepts a true +5 nElo change about 79 % of the time rather than 95 % (section 1).

**The claim's interval is set by the anchors, not by the games.** On S267's six solves the anchors disagree more than
their own errors allow (Cochran's Q 19.97 on 5 degrees of freedom, I-squared 75 %, between-anchor sd about 27): more
games per anchor barely narrow h; more anchors near the mark at the same total do (section 7).

**The refit's two open stops are both textbook method questions**: cells walking far at flat loss is what a ridge
answers, and DEC-170 named exactly this as the condition that reopens it; a reused validation set reading higher
than fresh games is the case the adaptive-data-analysis literature describes, though its sources disagree on how large
the effect is in practice (section 8).

**The rest of the regime holds up against the field**: the pentanomial GSPRT in nElo, paired openings, the balanced
book at today's draw rate, OpenBench's adjudication, the A/A after every harness change, the drift series, the
signature gate, the mutation discipline. Eight kinds of idea are refused by the rules (section 16) and fifteen
considered and not ranked (section 17); two small defects, and one rule that would have missed its own precedent, are
in section 18. Seven proposals are ranked (section 15), each saying which part is whose: 1 and 2 are the
coordinator's whole, 7 is the owner's, and 3 to 6 split -- the measurement or the change inside a procedure the
coordinator's, the change to a recorded owner's rule the owner's.

---

## 1. The SPRT regime: bounds, error rates and the cap

**What the project does.** `fastchess.sh` hands fastchess `-sprt elo0=0 elo1=5 alpha=0.05 beta=0.05
model=normalized` (`fastchess.sh` `sprt_args`), the pentanomial GSPRT in normalized Elo over paired games
(`-repeat`), capped at 20000 rounds, 40000 games; `--nonreg` is `{-5, 0}`, `--fast` `{0, 10}` at 0.10, and
`SPRT_BOUNDS` / `SPRT_ROUNDS` set any other pair or cap per run (S284). Bounds straddle the expected effect (DEC-063);
an evaluation family takes `{0, 5}` (DEC-259); a pre-registration states the worst case and the abort rule
(DEC-143); a run that reaches the cap is read as zero (`adocs/plan.md`, "How a change is measured" and the ledger's
"no verdict" rows). The ledger is generated from the commits' result blocks (`tools/ledger.py` `classify`, DEC-220).

**The record, by outcome** (*arithmetic* on the 67 ledger rows; `.tuning/coord/S367/ledger_stats.py`):

| rows | runs | hours | games | of which |
|---|---|---|---|---|
| all | 67 | 387.1 | 778459 | H1 35 (154.5 h), H0 27 (149.1 h), no verdict 5 (83.5 h) |
| `{0, 5}` | 49 | 281.4 | -- | H1 25 (85.4 h), H0 19 (112.5 h), no verdict 5 (83.5 h) |
| `{0, 5}` H1, estimate 10 Elo or more | 15 | 21.1 | -- | +582.1 summed, from S222's +11.13 to S083's +116.07 |
| `{0, 5}` H1, estimate under 10 Elo | 9 | 61.6 | -- | +55.0 summed: S115, S234, S119, S098 v3 leg 1, S135, S095, S097 v2, S113, S116 |
| `{0, 5}` capped at 40000 | 4 | 76.3 | 160000 | S236 v2, S114 v2, S022 v2, S112, about 19 h each |

The sums are of stopping estimates, which DEC-063 says are biased upward, so they rank and do not measure. The
first group holds S132 v2 (at 32+0.32) and S272 (a bare-FEN client) beside the harness runs; S093 v1's H1 carries no
estimate in the table and is in neither group. **70 % of the `{0, 5}` hours shipped nothing; 7.5 % of them carried
91 % of the summed estimate.** That is not a defect: a run near a bound is expensive by construction
(DEC-143's table: 25591 games on a bound, 41861 at the midpoint). It is the price of the stopping rule, and the
stopping rule is a choice.

**What the state of the art does differently.**
- *The same test, narrower bounds, two stages.* fishtest runs STC `[0, 2]` then LTC `[0.5, 2.5]` and
  simplifications at `[-1.75, 0.25]`, still so in Stockfish's commits of late November 2026 [L1]; OpenBench documents
  no default pair and points at fishtest's calculator [L2]. These cost more per verdict, not less; fishtest buys them
  with distributed hardware. The CPW table the project took `{0, 5}` from is unchanged [L3].
- *A sequential test with a bounded horizon.* Wald's SPRT minimises the expected sample size at the two hypotheses
  and pays at the midpoint, where its expected length is largest and its tail long. Lorden's 2-SPRT runs two one-sided
  SPRTs against an intermediate value and stops at the first crossing: it nearly minimises the expected length at that
  value with the error rates held at both hypotheses, and its region closes, so it has a hard maximum [L4, L5, L14].
  In a published Bernoulli example at alpha = beta = 0.05 the optimum is about 11 % below Wald's test at the worst
  point (*inferred* from the paper's table, which did not compute the 2-SPRT itself) [L14]. Anderson's truncated test
  with converging boundaries is the older form of the same idea [L6].
- *In chess testing, discussed and not adopted.* Van den Bergh computed a 2-SPRT for fishtest's bounds of 2015: about
  10.5 % fewer games at the worst point, about 9 % more at the bounds, a hard maximum, and then preferred a test between
  the two [L7]. No framework found -- fishtest, OpenBench, fastchess, cutechess -- runs a 2-SPRT or a truncated SPRT
  [L7]. The harness here stops at 40000 and reads the stop as zero: a truncated SPRT whose terminal rule is "accept
  H0". No source was found that prices a truncated SPRT's error cost; section 1's estimate below is this study's.
- *Choosing the test for a stream of patches* by Elo gained per game under a prior over patch effects was worked in
  2013 for fixed-length tests: tests two and a half to three times shorter gained more Elo per unit of time, and the
  optimum was a broad plateau; a 2015 post modelled the SPRT itself under a two-class prior -- a share of good patches,
  the rest not -- and put the optimal confidence near one minus the square of that share; fishtest's 2020 bounds
  discussion compared pairs by worst-case games and regression rate, with no prior [L8]. That is the frame this section
  uses. The 2015 model is crude for this purpose: two classes rather than a distribution of effects, trinomial games
  rather than pentanomial pairs, and no cap or truncation; no analysis covering those was found.

**What the difference could be worth here.**

*A replay of the record* (*arithmetic*, `.tuning/coord/S367/cut_replay.py`): fastchess printed the LLR every 20 games
into the 45 committed `{0, 5}` logs, 556630 games. Cutting each run still inside the bounds at N games and deciding it
by the sign of its last printed LLR:

| cut | games saved | hours at 2110 an hour | share | decided runs that change | no-verdict runs decided |
|---|---|---|---|---|---|
| 8000 | 292188 | 138.5 | 52 % | S124 mop-up H0 to H1 | S112 H1, S114 v2 H0, S130 H1, S236 v2 H0, S022 v2 H0 |
| 12000 | 201652 | 95.6 | 36 % | S124 mop-up H0 to H1 | S112 H1, S114 v2 H0, S130 H0, S236 v2 H1, S022 v2 H0 |
| 16000 | 142678 | 67.6 | 26 % | S124 mop-up and S238 H0 to H1 | S112 H1, the other four H0 |
| 20000 | 101766 | 48.2 | 18 % | none | S112 H1, S114 v2 H0, S236 v2 H1, S022 v2 H0 |

Every H1 under 10 Elo keeps its H1 at every cut. **This agreement flatters the cut**: a run's final verdict is the
same path continued, so the early sign and the final verdict share their first N games. The replay prices the hours;
it cannot price the errors.

*The errors, estimated* (Brownian approximation of the `{0, 5}` nElo test, LLR drift (5 / C^2)(e - 2.5) and variance
25 / C^2 a game, C = 800 / ln 10, bounds +/-2.944, 2000 paths in steps of 100 games; `cut_sim.py`, `cut_sim2.py`).
Without a cap the same model (`wald_nocap.py`) gives 25613 expected games at e = 0 against DEC-143's 25591, 44526 at
the midpoint against 41861 (6 % over: the coarse steps and 2000 paths), and P(H1) 0.051 and 0.954 at the two bounds.
P(H1), and mean games:

| truth, nElo | today: cap 40000 read as zero | cap 40000 decided by sign | cut 20000 by sign | cut 12000 by sign | cut 12000 read as zero |
|---|---|---|---|---|---|
| -2.5 | 0.003, 14146 | 0.004, 14576 | 0.022, 13160 | 0.061, 10289 | 0.000, 10250 |
| 0 | 0.031, 23408 | 0.088, 23359 | 0.170, 16481 | 0.214, 11319 | 0.009, 11378 |
| +2.5 | 0.298, 29358 | 0.518, 29528 | 0.509, 18109 | 0.485, 11663 | 0.053, 11658 |
| +5 | 0.792, 22822 | 0.909, 23160 | 0.856, 16561 | 0.792, 11311 | 0.208, 11284 |

(Two runs of the same model give the first column twice, 0.031 to 0.035 at zero; the spread is the simulation's.)
Two readings follow, both *estimates*. **The cap already costs power at the upper bound**: a true +5 nElo change is
accepted about 79 % of the time rather than the 95 % beta = 0.05 promises, because about a fifth of such runs are
still inside the bounds at 40000 games and the cap reads them as zero. **A sign-decided cut at 12000 keeps that power
and halves the games, and pays for it at zero**: a true-zero change is accepted about 21 % of the time instead of 3 %,
a true -2.5 nElo change (about -1.8 Elo here) 6 % instead of 0.3 %. Whether that trade wins is a property of the
candidates: if most of them are zeros, a cut ships zeros; if most are small positives, the cap loses them. The record
says neither alone; a prior fitted to its 49 estimates, deconvolved by their errors, would.

**The rule check.**
- MEASUREMENT and DEC-063: a change that alters play is still decided by an SPRT; a stopping rule is part of the
  SPRT, so a new one changes what a verdict means and is pre-registered before the first game it governs.
- DEC-143: a pre-registration states the new rule's worst case and abort rule; the 2-SPRT's and a truncated test's
  worst case is their horizon, which is simpler to state than the SPRT's.
- DEC-259 (owner's) fixes `{0, 5}` for families and DEC-143 (owner's) the pre-registration: adopting a different
  stopping rule as the standard is the owner's.
- DEC-019: the published reductions for the 2-SPRT (10.5 % at the worst point in chess, about 11 % for the optimum in
  a Bernoulli example) say what to try; the replay and the simulation on this project's own record decide, and no
  published figure is carried into a price.
- DEC-143's A/A: a rule computed outside fastchess on its printed pentanomial, which stops fastchess by the signal
  DEC-362 already uses, changes no game, book, adjudication, version or machine; by DEC-143's list no A/A is owed. The
  coordinator rules on that before any run, as F04 of the audit asks for the resume path.
- DEPS: the replay and the simulation are standard-library Python, as `tools/ledger.py` is. No dependency.
- COPYING: fishtest's statistics are implemented from Van den Bergh's published notes [L9], not from its source.

**The experiment that would decide it, on this machine.** Agent work, no machine: (a) a replay tool that reads the
20-game pentanomial blocks of every committed `adocs/data/S*_sprt.log`, recomputes fastchess's GSPRT LLR and holds it
to the printed LLR on every block (the tool's own acceptance: agreement to the printed two decimals on all 45 `{0, 5}`
logs), then applies each candidate rule -- today's, the cap decided by sign, cuts at 12000, 16000 and 20000, a 2-SPRT
at `{0, 5}` with alpha = beta = 0.05 -- and prints hours and decisions per rule; (b) a simulation drawing pentanomial
games from the latest A/A's distribution (`adocs/data/S124_aa_20261112.txt`, Ptnml [33, 118, 192, 122, 35]) shifted by
a true effect drawn from a prior fitted to the 49 estimates, printing each rule's error rates at -2.5, 0, +2.5 and +5
nElo and its expected summed true Elo shipped per machine-hour. Price: one agent day; the simulation a few CPU-minutes
in a compile window. **Accept** for the owner a rule whose simulated error at e0 and e1 is no worse than today's
(0.031 and 0.792 in the table above) and whose replayed hours are at least 20 % lower, or one that ships more
simulated true Elo per hour at a false-accept rate the owner names. **Reject** if no rule clears that, and record the
zero.

## 2. The time controls, and the 32+0.32 estimate after a search H0

**What the project does.** Every verdict at 8+0.08, Hash 16 (DEC-083, DEC-088). At each block boundary one fixed
1000-pair match at 32+0.32, Hash 64, an estimate and never a verdict (DEC-202); since DEC-368 the same estimate after
every search feature that reads H0 or no verdict (about 3 h 40 m), an interval clear of zero on the positive side
opening an SPRT there in S283's form; S127's vector verified by SPRT at both controls. The claim is read at 10+0.2
(DEC-258 (1)). The record: S267's drift pair read 1.055 +/- 0.047 of its 8+0.08 nElo at 32+0.32; three tuned or
pruning blocks read 0.56 to 0.65 of their harness figure there (DEC-368's context); S099 read H0 at 8+0.08 and H1 at
32+0.32 (S283, `{0, 10}`, 8 h 48 m).

**What the state of the art does differently.** fishtest runs every gaining patch at STC and then at LTC, six times
the control, with tighter bounds at LTC; its maintainers keep the LTC stage because patches that pass STC often fail
there [L1, L10]. OpenBench engines mostly do the same. The project's hybrid -- one control for verdicts, the longer
one as an estimate at boundaries and after a search H0 -- is not a form any framework documents.

**What the difference could be worth here.** A second SPRT stage for every verdict would cost about four times the
games an hour per verdict (545 an hour at 32+0.32 against 2110; `.moltke.local.md`), which DEC-202 and DEC-222 refused
on the arithmetic. Adversarially, DEC-368's trigger has a resolution limit worth stating: a 1000-pair match carries
+/-15.2 nElo (DEV_MANUAL's "What 1000 pairs buys"), so an interval clear of zero needs a point estimate above about
15 nElo. **The case DEC-368 cites would not have fired it**: S099's own 32+0.32 estimate read nElo +12.46 +/- 15.23
(`adocs/data/S099_ltc.log`), its interval reaching zero; the owner opened S283 on the positive point estimate
(DEC-286), and S283 then found nElo +12.56 +/- 9.89. A true effect of that size clears DEC-368's bar about 36 % of the
time (*estimate*: P(Z > (15.23 - 12.5) / 7.77)). The search H0s in the ledger ended at -18.5 to +0.3 Elo, most within
4 of zero, so the trigger fires rarely either way, and the search verdicts left in phase one are S127's two, already
SPRTs at both controls. **No proposal**; the inconsistency is noted for the coordinator in section 18.

**The rule check.** Nothing proposed. A wider use of the longer control would be DEC-202's and DEC-368's to amend.

**The experiment.** None owed. If a later plan reopens the two-stage question, the ledger already prices it: the
32+0.32 rows S132 v2, S283, S110, S111 average 7 h 58 m (S347, section (4)).

## 3. The opening book

**What the project does.** `noob_3moves.epd`, balanced, 150932 positions, `order=random` from a seed printed on the
banner, paired by `-repeat` (`fastchess.sh` `book`; DEC-189, DEC-190). Chosen in September by S219's measure -- noise
at zero from an A/A, signal from a fixed time-doubling handicap -- and confirmed at the sixth and tenth verdicts by
the ledger's games per verdict (DEC-211, DEC-216). The SPSA lanes tune on `UHO_4060_v3.epd` and never on the
verification book (DEV_MANUAL, "Tune and verify on different openings").

**What has moved since** (*record*): the A/A's draws went from 35.3 % (2026-09-12, `adocs/data/S219_aa_calibration.md`)
to 47.6 % (2026-11-12, `adocs/data/S124_aa_20261112.txt`); its pair variance from 0.2905 to 0.2559; pairs white won
both from 13.0 % to 7.8 %. Verdict runs at 8+0.08: S238 38.3 % draws, S136 46.2 %, S124's mop-up 48.3 %; at 32+0.32
S283 52.1 % and S111 53.2 %.

**What the state of the art does differently.** Pohl recommends unbalanced (UHO) openings for strong engines, and for
choosing among his unbalanced sets a draw rate between about 45 % and 60 %, below which many 1:1 pairs shrink the
spread [L11] -- advice about which unbalanced set to use, not a rule for when to leave a balanced book; Stockfish's
regression tests have played `UHO_Lichess_4852_v1.epd` since 2026-02-04 and fishtest's fastchess page uses it [L12];
the wiki recommends balanced books for weaker engines and biased ones for stronger [L3]. The counter-reading is on
record too: the most biased pairs carry little information, and a 2017 comparison of normalized Elo per book in
self-play found the balanced books close together within large errors [L12]. fishtest's FAQ compares books the way
S219 did, by normalized Elo from fixed-games self-play at a time handicap [L12].

**What the difference could be worth here.** Under nElo bounds the games a verdict needs at a given nElo are fixed by
the bounds (DEC-143's table), so a book changes the cost only through the nElo a real change is worth -- S219's
"signal". At today's draws the balanced book is getting cheaper by itself: the same 5 nElo is about 3.6 logistic Elo
at the 0.2559 pair variance against 3.8 at 0.2905 (*arithmetic*: for a small difference nElo per Elo is 1 / sqrt(2 v),
v the pair-score variance on the 0-to-2 scale, from `adocs/testing_strategy.md` section 1.1's definitions; the ratio a
run prints beside its Elo is the one to quote, as DEV_MANUAL's "Which bounds" says). The harness's draws rose from 35 %
to 48 % in two months, which is the change S219's comparison was not taken at. If an unbalanced book gave 1.2 times the
nElo per Elo, a slow verdict would need 1 / 1.44 of its games, about 2.5 h of the slow class's 8 h 23 m (*estimate*,
in S219's own form, not Pohl's).

**The rule check.** The candidate books are CC0 data from a public book repository already pinned in
`books/fetch_book.sh` (DEC-189), not another engine's tables; DEC-143 owes an A/A after a book change and DEC-190
prices one by noise at zero and signal at a handicap; DEC-019: Pohl's 3.5 times the Elo spread
(`adocs/testing_strategy.md` section 2.1) is a reason to measure, never a price.

**The experiment.** S219's comparison at today's engine: each book at a fixed doubling handicap and an A/A per book,
fixed rounds; S219 spent one night of about 12000 games, about 5.7 h at 2110 an hour. Accept a switch only beyond one
combined standard error of hours per verdict, as DEC-190 read it. **Not ranked** (section 17): with three to nine
verdicts left in phase one the saving is a few hours. Run it at the start of phase two, or earlier if the A/A's draw
rate passes 55 % -- a threshold of this study's choosing, not a published one.

## 4. Adjudication

**What the project does.** `fastchess.sh` `adjudication`: `-draw movenumber=40 movecount=8 score=10 -resign
movecount=3 score=400 twosided=true`, the same in `rating.sh` (DEC-174). It ends most games: 1812 of S267's 2000
drift games, 4047 of its 4676 gauntlet games. No tablebase adjudication. DEC-371 (10) reads adjudication on S126's
PGN with `adocs/data/S124_adjudication.py`, deciding nothing.

**What the state of the art does differently.** fishtest resigns at 600 for 3 moves and draws from move 34 at 20 for
8; OpenBench's defaults are this project's numbers (`adocs/testing_strategy.md` section 2.1, surveyed 2026-09-04
and not re-read). The recorded criticism is that adjudication on shallow scores rewards some evaluation
characteristics [L13].

**What the difference could be worth here.** The record names the risk the criticism describes: S124's endgame
family delayed its own losing resignations by 13.6 plies against 2.4 (DEC-371's context), and an evaluation whose
scale moves -- S126's candidate moves the pawn from 84 to 96 -- meets a 400 threshold in different units from its
reference. `twosided=true` keeps it from deciding a game alone, and the reading DEC-371 (10) books is the check. A
tablebase adjudication would shorten games by an unmeasured few percent and would remove the engine's own endgame
play from what a verdict measures -- the wrong trade for an engine whose last family was an endgame one. **No
proposal.**

**The rule check.** A threshold or a tablebase is a harness change: DEC-143's A/A. Tablebase files are a download the
owner would approve (DEPS); they are not another engine's evaluation.

**The experiment.** None owed beyond DEC-371 (10)'s reading.

## 5. Concurrency and the node-rate bins

**What the project does.** Twelve games at once on six cores with SMT (DEC-048, DEC-050; `fastchess.sh` reads the
count from the machine). A load guard warns at a quarter of the machine. DEC-363 reads each side's nodes per second in
ten-minute bins before a verdict is written (`adocs/data/S267_bins.py`), an asymmetric dip voiding the run.

**What the state of the art does differently.** fishtest and OpenBench run one game per physical core and leave one
for the system; fishtest refuses slow or overloaded workers (`adocs/testing_strategy.md` section 2.1, surveyed
2026-09-04 and not re-read). Their reason is consistency across many machines, which a one-machine project does not
have.

**What the difference could be worth here.** Under nElo bounds a verdict's games do not depend on the noise per game,
so six games at once would roughly double every verdict's hours (2110 an hour to about 1055, *estimate*: a game's
length is set by its clock, DEV_MANUAL "Never scale a games-per-hour figure"). What SMT changes is the effective
control -- each game searches at about the speed a shared core gives -- and that is what DEC-368's 32+0.32 estimate
reads. **No proposal**; the bins are the instrument the frameworks' rule stands in for.

**The experiment.** None. A one-off A/A at `CONCURRENCY=6` (about 1 h) would price the effective-control difference
if a decision ever needed it.

## 6. The drift series

**What the project does.** `adocs/data/S199_drift.sh` and `adocs/data/S199_drift.py`: one fixed 1000-pair match at
the harness regime, HEAD against the pinned `1680439` (DEC-258 (3)), at each block boundary, read as a sum and never a
verdict; rows in `adocs/data/S267_drift.tsv`. The three points (*record*): +147.40 +/- 12.91 (2026-10-14), +293.62
+/- 17.15 (2026-11-01), +334.88 +/- 18.89 (2026-12-01, a score of 87.3 %); the last increment +41.26 +/- 25.51.

**What the state of the art does differently.** Stockfish's regression tests play master against the previous
release, 60000 games at 60+0.6 for about +/-1.3 Elo, and move the reference forward at each release [L15]: the same
instrument, with the reference kept near. The score's per-game variance, and with it the Elo error, grows as the score
leaves one half [L39].

**What the difference could be worth here.** The interval in nElo is fixed by the pair count (+/-15.23 at every
point), but the series is read in Elo against the verdicts' sum, and there it widens with the gap: 12.91, 17.15,
18.89. An increment between two points carries both errors. Against a pin at `81db9a3` -- whose distance from
`1680439` is S267's own drift point, so the bridge already exists -- the next point would read the increment directly
at about +/-10.9 Elo (*estimate*: DEV_MANUAL's 1.96 x 694.8 x sd / (2 sqrt(N)) at the latest A/A's pair sd 0.5059 and
1000 pairs), against about +/-25 for the difference of two old-pin points: about 2.3 times narrower, or the old pin
needing about five times the games for the same increment. What it costs: the total since `1680439` then carries the
bridge's +/-18.89 as well, so a near pin serves the increment and the old pin the total.

**The rule check.** The pin is DEC-258 (3)'s, an owner's ruling; moving it is the owner's. A second point at a near
pin beside the ruled one is a measurement the coordinator may add (52 minutes; no harness change, no A/A).

**The experiment.** The narrowing itself is arithmetic (above), so what a first point tests is its input: at the next
block boundary (S126's landing, if it lands) take both points, 2 x 52 minutes, and keep the near pin as the
increment's instrument unless its printed Elo interval is wider than +/-12.3, the arithmetic at the top of S219's
pair-variance band; otherwise record why and keep one point. Proposal 6.

## 7. The rating gauntlet and its anchors

**What the project does.** `rating.sh` plays chesso against each anchor, 334 rounds, 668 games a pairing, at 10+0.2,
Hash 128, and solves once per anchor with `ordo`, that anchor alone fixed at its list rating (`rating.sh` `ordo`
call, `-a` and `-A`); R is the plain mean of the solves and h = t(0.975, n - 1) s / sqrt(n) (DEC-369 (1)); the
fitted line of solve against list rating and the near-mark mean are printed beside it and move nothing (DEC-366 (2)).
S267, six anchors (*record*, `adocs/plan_done/S267_evaluation_block_checkpoint.md`, "The figures"): R 3043.08, sd
28.38, h 29.78, spread 71.1; the per-anchor ordo errors 22.7 to 71.4, the widest Blunder 7.1.0's at a 97.9 % score.

**What the state of the art does differently.** CCRL rates every engine in one BayesElo fit over about 2.5 million
games, white advantage and draw rate fitted from the data, and prints each engine's error; SPCC's list uses Ordo with
one anchor [L16]. Combining several estimates whose spread exceeds their own errors is the setting of
random-effects meta-analysis: DerSimonian and Laird estimate the between-estimate variance and weight each estimate by
its own variance plus it; Hartung and Knapp's t-based interval is the small-sample correction [L17, L18].

**What the difference could be worth here** (*arithmetic* on S267's six solves, each solve's standard error its
ordo95 / 1.96; `.tuning/coord/S367/re_mean.py`):

| estimator | centre | 95 % half-width |
|---|---|---|
| the plain mean, the record's R and h | 3043.08 | 29.78 |
| inverse-variance mean, heterogeneity ignored | 3040.33 | 12.27 |
| DerSimonian-Laird random effects, Hartung-Knapp interval | 3041.48 | 30.75 |

Cochran's Q is 19.97 on 5 degrees of freedom, I-squared 75 %, the between-anchor sd about 27 Elo. **The estimator
moves the centre by under 3 Elo; the anchors' disagreement sets the width.** Doubling the games per anchor would
shrink only the statistical part (about 12 of the 30). The width falls with the number of anchors: ten anchors within
about 250 of the mark at the procedure's 668 games each give h near 22 against 32 for six in the same model, where
S267 read 29.78 (*estimate*: each anchor's variance the between-anchor 750 plus a statistical 200 at 668 games; t at
9 against 5). Spreading today's 4676 games over ten anchors, 468 each, would give about the same h, near 23, but it
breaks the procedure (below): S267's near-mark solves carried ordo95 of 22.7 to 27.8 at 668 games, which scales to
about 27 to 33 at 468, partly outside the +/-30 a pairing must meet. Ten anchors at 668 cost 6680 games: about 4 h 33
m at the 1470 games an hour S267's second gauntlet measured, 1 h 22 m more than its 3 h 11 m, and at S152's second
control about 3 to 12 h more than its own estimates of 6.9 to 28.4 h for seven pairings (*arithmetic*, scaled by ten
over seven). The bar itself, the plain mean at 3000, is DEC-258 (1)'s and does not move; what moves is how much the
reading beside it can be trusted, which is what S152's claim is read with.

**The rule check.** Anchors are other engines' binaries run as tools, which DEC-016 encourages; a new anchor is probed
and pinned in S264's form, its licence recorded as S347 (B) did. The claim's estimator and bar are the owner's
(DEC-258 (1)). **The procedure is fixed and its floor is measured**: S087's accepts, the specification DEC-067 records
as the owner's, ask a 95 % interval of +/-30 or tighter on each solve, and DEC-072, the agent's on S088's delegation,
measured 668 games a pairing as the floor that meets it (+/-34 at 334, +/-24 to +/-28 at 668; `rating.sh`'s comment on
the rated default says the same); S152 `excludes:` "changing the reference manifest or the rating procedure, which
S087 and S088 fixed". So more anchors at 668 games a pairing change the manifest only, a step of S264's kind before
S152, and the extension is the coordinator's own decision on delegation (DEC-377 (3)); fewer games a pairing changes
the procedure, whose +/-30 criterion is the owner's, and is asked of the owner before S152 -- never decided by S152's
own reading. A random-effects interval printed beside R is a reader change, the coordinator's, in DEC-366 (2)'s form:
beside, moving nothing. DEPS: none -- `ordo` is installed and the arithmetic is the standard library's. DEC-019: no
published rating figure enters a reading.

**The experiment.** (a) No machine: compute the random-effects mean and interval on S240's and S267's solves and print
them beside R in the reading script, as DEC-366 (2)'s qualifiers are. (b) Before S152, so that S152 is not the test of
its own design: find up to four anchors within about 250 of the mark whose binaries and licences allow it, and probe
each in S264's form (about 0.5 h each; S264's smoke read 1663 s for 600 games). Admit an anchor only if its probe's
solve sits within twice the between-anchor sd (about 55) of S267's six-anchor R; reject it otherwise and record why.
S152 then plays every admitted anchor at 668 games. Proposal 4.

## 8. The evaluation tuner

**What the project does, end to end.** `tools/datagen.cpp` plays the engine against itself (section 9);
`tools/corpus_split.py` `split` holds 12000 whole games out as the fixed validation set and `sample` draws the
training rows, at most 46 a game, dropping any row on a held-out position; `tools/tuner.cpp` loads each row through the
engine's own trace build and refuses a row whose traced score differs from `evaluate()` (`tools/tuner_trace.hpp`
`load`), fits K once by ternary search against the result and holds it (`tools/tuner.cpp` `fit_k`), and descends the
mean squared error of sigmoid(K x score) against the game result (`tools/tuner_trace.hpp` `error_range`, `gradient`)
by full-batch Adam at lr 1 (`tools/tuner_optimiser.hpp` `adam_update`), reporting every 100 epochs and stopping after
20 reports without a new held-out best or at the 20000-epoch cap, escalated to 80000 (DEC-345). Every step holds the
seven gauges and, under `--hold-levels`, S121's eight mobility levels, and copies the ties (`tools/tuner_optimiser.hpp`
`fit_step`); `tools/feature_audit.cpp` proves the design's rank and null space before a fit. A family's terms are
screened on held-out loss and shipped by one SPRT (DEC-259). The latest run, S126's (*record*, `git show a68d02b9:adocs/status.md`, 2026-12-01 18:25 to 19:40):
1131 free columns of rank 1084 on 6290136 rows of 137618 games, K 1.2240, two margin rounds (275, then 325), a
patience stop at the best epoch 4000, held-out 0.084846 to 0.081738, in about an hour.

This is the Texel method as the wiki describes it and Grant's paper develops it -- squared error against the result, K
fitted once, the closed-form gradient over a stored linear trace [L19, L20] -- and several of the project's additions
(the per-row identity, the rank audit, the gauges and levels held by projection, the plant tests) have no counterpart
found in the public descriptions. The sub-sections below take each choice in turn.

### 8.1 Labels, leaf and sampling

- **Labels: the game result alone** (`--lambda 0`). S075 measured every blend worse on held-out error against the
  result, 0.118530 to 0.119213 against 0.118457 with a noise floor of 4e-05 (DEC-064). Grant labels with the result as
  well, on positions resolved along a deeper search's line [L20]; the network trainers blend a search score in and say
  which is better depends on the case [L21]; no comparison in playing strength for a hand-crafted evaluation was found
  [L22]. The held-out metric S075 chose is the result itself, which favours lambda 0 by construction; only an SPRT
  could say otherwise, and none was run. **Considered** (section 17): an SPRT of a blended fit is one slow verdict for a
  question the literature does not price.
- **Leaf: the quiescence leaf** (S082, `--leaf qs`): the standard choice the wiki and the tuning strategy describe
  [L19]; S082 chose it offline on the fixed set. No proposal.
- **Sampling: 46 rows a game**, whole games held out. Grant writes that many positions from one game make a
  lower-quality dataset [L20]; S082 chose 46 offline on the fixed set, against other densities, for this engine, and
  DEC-371 (1) reads every qs row of the same games beside S126's candidate. The literature's filters (skip in-check,
  mate scores, extreme scores) are applied in `tools/datagen.cpp` (section 9). Deduplication
  (`tools/corpus_dedupe.hpp`, S076) is built and unused since S083. No proposal.

### 8.2 Loss and K

**Mean squared error on the sigmoid, K held.** The wiki's Texel method and Grant's paper use squared error, and Grant
tried absolute error without success [L19, L20]. Log-loss is the maximum-likelihood objective of the same logistic
model; practitioners argued both ways in 2017 -- squared error's bounded penalty per row against log-loss's faster
convergence in one simulation that reached the same parameters -- and nobody measured playing strength [L22].
**Considered** (section 17): changing it is a tuner option and an SPRT, for an effect no source sizes.

### 8.3 The optimiser and its stops

**What it costs here** (*record*): a fit is about an hour (S126's); a curve group needed 24000 to 76000 epochs to
recover its own plants (DEC-345); DEC-371 prices S126's fit at 1.0 / 3.5 / 31 h, the high end the 80000-epoch cap.
S262 compared AdaGrad with Adam on held-out error and kept Adam (`tools/tuner_optimiser.hpp`, its header).

**What the state of the art does differently.** The public tuners are first-order: the wiki's Texel method is a
coordinate search, Grant's is full-batch AdaGrad with scheduled step drops [L19, L20]. Adam was designed for
stochastic objectives [L23]; for a deterministic, smooth, full-batch objective the optimisation literature finds batch
methods competitive and quasi-Newton (L-BFGS) and Gauss-Newton or Levenberg-Marquardt methods the classical choices,
with a gradient norm as the convergence measure [L24, L25] (that they would beat Adam here is *inferred*, no source
says it). **The chess record disagrees with the inference**: one author's L-BFGS did not converge on 1200 parameters
and did at 520; another's Levenberg-Marquardt was too slow, two trust-region methods worked, and one added mobility
term made the problem ill-conditioned enough to abort the fit [L22].

**What it could be worth here** (*estimate*): fits of minutes rather than an hour, and no 80000-epoch escalations, so
S126-class fits move from 1 to 31 h to well under an hour; and a Hessian's small eigenvalues name the flat directions
that section 8.4 is about, before a fit walks them -- the same ill-conditioning that stopped the 2017 fit [L22]. In
phase one that is a few machine-hours: the binding cost is verdicts, not fits. **Considered** (section 17), with its
trigger: a fit that escalates to the 80000-epoch cap again.

### 8.4 No regularisation, and the walk along flat directions

**What the project does.** No penalty term (DEC-170: the two exact degeneracies S100 proved are removed by structure,
S134, "the better answer to a ridge than a penalty that biases every other column, and the question reopens only if
S126's fit shows a second ridge"). Early stopping on the held-out set is the only brake on a direction the data does
not determine, beside the ties, freezes, gauges and levels that remove the ones the audit names.

**What the record now shows** (*record*, `git show a68d02b9:adocs/status.md`, 2026-12-01 19:40, S126's movement report): 50 columns moved by 200 or more
and 12 by 400 or more at flat held-out gain -- `mobility_queen_mg[25..27]` from 79 to 1502 and the endgame half from
-22 to -980, a king square of the middlegame table from 661 to -55, `ks_curve_mg`'s constant from -96 to -670. These
are thin cells (a queen attacking 25 or more squares) and near-collinear groups, walked by an optimiser that pays
nothing to walk them. **That is DEC-170's reopening condition.**

**What the state of the art does differently.** Ridge (Tikhonov) regularisation scales each singular direction by
s^2 / (s^2 + lambda): near-collinear directions, with small s, are shrunk hardest and well-determined ones barely;
the generalised form penalises the distance from a reference vector instead of from zero; lambda is chosen by
cross-validation [L26]. Early stopping is an implicit form of the same trade [L27]. In evaluation tuning,
practitioners describe L1 penalties that keep rare features at zero, with no measured effect; no use of a ridge toward
a reference vector was found, and Grant's paper uses no penalty (*inferred* from reading it) [L20, L22].

**What it could be worth here.** A penalty lambda x sum over free columns of w_j (x_j - s_j)^2 around the start s,
with w_j larger for thin columns (`tools/feature_audit.cpp` already prints each column's occurrence), holds the walked
cells near their shipped values at a held-out cost that is by construction small, because the directions they walk
are flat. In Elo it is unmeasured: a queen-mobility cell at 1502 is read in rare positions, where its cost or gain is
what only an SPRT sees. In trust it is the difference between a pasted vector whose thin cells moved by up to 1400
centipawns on little data and one whose movement the data paid for. **The adversarial objection is real**: S126
exists to move the constants away from values fitted on mislabelled rows (DEC-349, DEC-367), and a ridge centred on
those values pulls part of that bias back. Weighting the penalty by inverse occurrence keeps it off the well-supported
columns, where the label correction lives; choosing lambda on fresh games, not on the fixed set, keeps it honest.

**The rule check.** DEC-170 is the agent's own ruling on delegation and names S126 as the reopening point: the
coordinator decides. DEC-084 and DEC-105: the centre is the project's own shipped vector, no external constant. No
dependency (a term and its gradient in `tools/tuner_trace.hpp`'s sum). DEC-259: the screen still only removes and the
SPRT still decides. MEASUREMENT: the refit's one SPRT measures whatever vector the fit returns.

**The experiment.** On S126's filtered corpus and its guard games, fits at four values of lambda including 0 (about
1 h each, the coordinator's launches, after S126's open stops are read), each read for: held-out gain on the guard
games and on the fixed set, both at their own K (DEC-376 (5)); the movement report (columns moved by 200 and 400 or
more). Accept the largest lambda whose gain on the guard games is within one standard error of lambda 0's and that
removes every move of 400 or more; it then plays S126's one SPRT in place of the unpenalised vector. Reject, and
record the zero, if every lambda that holds the walks costs more than one standard error of fresh-games gain. Price:
4 to 5 machine-hours and one agent day; no added verdict. Proposal 1.

### 8.5 One fixed validation set, read many times

**What the project does.** Since S082 every fit and screen reads one fixed held-out set (DEC-259 (a) names it), built
once per corpus; S122's regenerated corpus's set has stopped every fit and decided every keep or drop of S122's
re-run screen, S124's screens and parts, and S126's fit and its margin rounds. Since DEC-344 (1) and DEC-371 (1) a
fresh sample of games is read beside it, deciding only as a guard.

**What the record shows** (*record*, `git show a68d02b9:adocs/status.md`, 2026-12-01 19:40, S126's guard reading): the refit's gain reads +0.002852 +/-
0.000133 on the fixed set at its own K, +0.002197 +/- 0.000127 on HEAD's 12000 fresh games, and +0.002274 +/- 0.000123
on S122's side sample, fresh games of the corpus's own engine. The two fresh sets agree; the fixed set reads 25 to
30 % higher, and against HEAD's games the difference, 0.000655, is past the 0.000474 DEC-371 (1) allowed.

**What the state of the art says.** A holdout reused for many adaptive decisions stops being an unbiased estimate of
fresh error; Dwork and colleagues give the bound and a mechanism that limits it; the standard practice is a final
test set untouched by selection [L28, L29]. How large the effect is in practice is disputed: large-scale re-tests
found little adaptive overfitting where many teams reused one test set: rebuilt test sets cost accuracy for reasons
other than adaptivity, and over a hundred Kaggle competitions showed little substantial overfitting [L30, L31]. **The
sources disagree on size, not on direction**, and the empirical ones had large test sets and many analysts, not one
analyst making many decisions on one set (*inferred*).

**What it could be worth here.** The cause of S126's gap is the fresh agent's to read by measurement, and adaptive
reuse is one candidate among others (early stopping selects the best epoch on the very set that then reports the
gain; the margin rounds choose on it too). Whatever the cause, the method question stands on its own: a family screen
keeps a term on a margin read on the same set that stopped the fit, so its keep/drop bar is read on an estimate biased
upward by the selection, and an over-permissive screen sends weak terms to the SPRT. The cost of the fix is known: a
fresh 12000-game sample per fit or screen, 1 h 40 m to 1 h 45 m (S126's guard games). Its value in phase one is
bounded -- S126 already reads a fresh set, and the tail families are reserve (DEC-372 (1)) -- and grows with every
family or refit after it.

**The rule check.** DEC-259 (a) names the fixed set as the screen's instrument and is the owner's: deciding screens on
a fresh set amends it. Early stopping on the fixed set and deciding on fresh games is a three-way split inside it,
which the coordinator could adopt for refits under DEC-371's form. No dependency; no copying; the guard games are
the project's own datagen.

**The experiment.** Already half run: S126's guard reading is the first measurement of fixed against fresh. Two more
cost nothing new: read S124's and S122's re-run screens' kept terms on S126's guard games, at their own fits' vectors
(the per-game mode of `tools/margin_census.cpp`, minutes each), and count how many keep decisions survive on fresh
games. Accept a three-way rule (stop on the fixed set, decide and report on a fresh sample) if a kept term's fresh gain
falls below zero beyond a Bonferroni bar for the number of terms read, or the fixed set's gains exceed the fresh ones
beyond 2.58 errors over all of them (proposal 5 states the bars); record the zero if neither fires. Proposal 5.

### 8.6 Ties, holds and the rank audit

`tools/tuner_groups.hpp` `hold_gauges`, `hold_levels`, `fold_ties` and `copy_ties`, and `tools/feature_audit.cpp`'s
modular rank and verified null vectors, are the structural answer to collinearity that DEC-170 preferred. They have no
counterpart in the public descriptions found and nothing in the literature argues for removing them. The levels and
gauges hold exact null directions; section 8.4 is about the near-null ones they cannot see. No proposal.

## 9. The data generator's settings

**What the project does.** `tools/datagen.cpp` `options_t`: 100000 nodes a move by node count, no clock; 8 uniform
random opening plies (`random_move`), an opening discarded past 400 cp (`opening_limit`); adjudication at 2000 cp for
6 plies (`resign_score`, `resign_plies`); a draw at 400 plies (`max_plies`); a 16 MB table cleared per game, as the
correction history is; three row filters, in check, a mate score, a score past `quiet_limit` (1000); one worker seed
per thread, `seed + index` (`play_games`); the game's end by the laws' order (`tools/datagen_rules.hpp`
`terminal_result`, S331, S352). Rate (*record*, DEC-371's context): 150000 games in 19 h 57 m, 7516 an hour with three
leaves written.

**What the state of the art does differently.** The network generators randomise the first plies, filter checks and
captures and extreme scores, deduplicate, and play at a few thousand nodes [L21]; the Texel description used 64000
fast games, about 8.8 M positions, book and mate positions dropped [L19]; Grant about a million games at one to four
seconds with aggressive adjudication [L20]. Practitioners report gains from more positions up to a plateau near two
million, as anecdotes [L22]. No controlled measurement of games against nodes per move was found [L22].

**What it could be worth here.** The node budget trades label quality against games: at 100000 nodes a game costs
about 5.7 s of one thread (*arithmetic*: 12 threads x 3600 s / 7516 games); at 25000 about four times the games would
come in the same hours (*estimate*, time a move following nodes), with outcomes from a weaker search. Which corpus
fits better is a held-out question S082 and S083 answered once for this engine, at 100000 (DEC-259's corpus recipe).
The adjudication at 2000 cp labels games the engine would mostly convert, and S124's P0 reads whether it does (DEC-349
(5)). **No proposal**: the corpus is S126's and was chosen by measurement; a new budget is a new corpus, 20 h, and
DEC-372 (4) keeps corpora small until the network, which is parked. A tablebase relabelling of endings was decided
against by DEC-349 (5).

## 10. The SPSA lane

**What the project does.** `tools/spsa_driver.py` `schedule`: fishtest's end-value form, alpha 0.602, gamma 0.101,
A at a tenth of the iterations; one paired mini-match a iteration, theta plus against theta minus. The lane size is
DEC-222 (8)'s, eight to nine hours: 1250 iterations of 24 pairs, 60000 games at 2+0.02 on `UHO_4060_v3.epd`, c_end four
times the smallest change that matters and r_end 0.004, both measured on a synthetic objective (S085; DEV_MANUAL
"Sizing a real run"); `check` probes every axis at both bounds before a game. The vector is a hypothesis an
independent SPRT decides; S127's is verified at the harness and at 32+0.32 (DEC-368). The record (*record*): S261's
31 axes, 8 h 54 m, read +59.78 +/- 16.52 at the harness and +33.46 +/- 10.89 at 32+0.32, a ratio of 0.56; DEC-368's
context puts three tuned or pruning blocks at 0.56 to 0.65; at 2+0.02 the median depth is 11 against 12 at 5+0.05
(DEV_MANUAL's wave table).

**What the state of the art does differently.** fishtest says normal-control tuning is usually preferred for search
parameters, a short control is for approximations or checking a tune, 60+0.6 gives the best scaling values, and node
time does not substitute for a real clock [L37]; vondele's readme for another optimiser warns that optimal parameters
are often time-sensitive and asks for verification at several controls [L38]. The only measured transfer
found runs the other way: tunes made at very long control that failed at short control and passed at long [L37]. No
measurement was found of short-control tunes failing at long control.

**What the difference could be worth here.** The record's own number is the 0.56: the lane gained at 32+0.32, by about
half its harness figure. Whether a lane at a longer control keeps more of it at 10+0.2, where the claim is read, is
not measured anywhere this study found. The cost (*estimate* from DEV_MANUAL's wave table, 10.9 s a wave of twelve
games at 2+0.02, 11.9 at 3+0.03, 24.4 at 5+0.05): 60000 games at 4+0.04 take about 15 to 18 h against the 8 h 54 m at
2+0.02, and the same nine hours buy about 30000 to 36000 games, near S085's measured resolution floor of 30000 (an
objective about 36 Elo deep). A comparison that could decide it -- a second lane at 4+0.04 and its two verdicts -- is
about 32 to 35 machine-hours (the lane, a harness SPRT at the slow mean 8 h 23 m, a 32+0.32 SPRT at the four rows' 7 h
58 m).

**The rule check.** DEC-222 (8) is the owner's and fixes the lane at eight to nine hours: a longer lane amends it.
DEC-084 and DEC-105: seeds stay the project's own. No dependency. DEC-019: fishtest's "60+0.6 is best" is a reason to
measure, not a conclusion.

**The experiment.** Within S127: play its lane as planned and read its 32+0.32 SPRT's estimate against its harness
estimate, as S261's was. Run a second lane at 4+0.04 only if the owner accepts about 32 to 35 h for the comparison, and
accept the longer control for later lanes only if its 32+0.32 estimate beats the short lane's by more than one
combined error. Proposal 7.

## 11. Speed measurement

**What the project does.** A behaviour-neutral change proves identity on node counts (`tools/search_bench.py`, the
`Bench:` line) and is timed, never matched (DEC-083). Under 2 % on the workstation DEC-266 rules: both sides padded,
an A/A of byte copies in the same session, interleaved pairs on two workloads (`tools/perf_counters.cpp`, hyperfine),
the A/A's largest bound as the floor, and agreement of instructions or of two layout perturbations.

**What the state of the art does differently.** Mytkowicz and colleagues showed that link order and environment size
bias measured speed and that almost no published study controlled for it; Stabilizer re-randomises layout at run time
so timings can be compared statistically, and is no longer maintained (its readme; LLVM 3.1) [L32, L33]. A lighter
practice builds several variants with random padding and reads the spread [L34].

**What the difference could be worth here.** The project found the same bias by itself (S270) and DEC-266's two
perturbations are a two-point version of the padding practice. A spread over, say, ten random paddings would give an
interval where DEC-266 gives an agreement test, at about ten builds and their timings. The speed steps left are S032
and S030, both waiting on S345. **Considered** (section 17).

## 12. The mutation checks and the two gates

**What the project does.** `tools/gate.sh` at every commit: the fast suite in both builds, the format check, the
`Bench:` line against the built binary, DEC-220's result block against its log, the 20 MB rule. `tools/gate_extra.sh`
weekly and before a step touching the search or the board: the Debug binaries, a sanitizer build, deep perft, the
prose and citation checks. `tools/mutation_check.py` `main` with hand-written mutants under `tools/mutants/`; a new
pruning, reduction or extension rule ships with a guard test and a mutant it kills (DEC-141). The audit of the same
day planned the gates' defects (S362).

**What the state of the art does differently.** Mutation tools such as Mull generate mutants from the compiler's IR
and are maintained (release 0.39.1, 2026-11-19) [L35]; the literature finds a small random sample of mutants
estimates the full mutation score [L36]. The engines' CI runs the signature check and sanitizers per commit, as the
gate does here (`adocs/testing_strategy.md` section 3.1).

**What the difference could be worth here.** Hand-written mutants aimed at each new rule are what the TESTS rule asks,
and a generated set would add breadth, not the per-rule kill the rule wants. Tooling cost the machine 21 h 52 m of
recorded runs and about 23 h 30 m more unrecorded from 2026-10-08 to 12-01 (S347's tooling row), mostly in compile
windows, not in place of verdicts. **No proposal**; Mull is a dependency (section 16).

## 13. The working method: one change at a time, screens before matches, and the idle machine

**What the record shows** (*record* and *arithmetic*):
- **One change at a time** is where the slow class comes from: single search changes made most of the 41 slow-class
  runs, mean 8 h 23 m. **Families are the efficient rows**: S121 1 h 30 m, S123 0 h 33 m, S125 1 h 12 m, S101 0 h 45
  m, S122 1 h 22 m, each H1 at +19 to +49, after screens of 0 h 26 m to 6 h 53 m, mean 2 h 40 m (S347, section (4));
  S124's family read H0 in 1 h 35 m and its two bisection parts then took 17 h 08 m. DEC-082 and DEC-259 are this
  project's own answer and the record supports them.
- **The machine sat idle about half of its up hours**: 52 % busy from 2026-10-08 to 11-13; the 13 whole nights it was
  up gave 5.8 busy hours each (S347, section (1)). DEC-377 (4) now queues a run for the night. What no record holds
  is how much of the rest of a night is lost when a run ends early: nothing starts the next one, and nothing records
  that nothing did -- S347's `Run |` record is proposed and not built.

**What the state of the art does differently.** fishtest and OpenBench are queues served by distributed workers, as
`adocs/eval_tuning_strategy.md` section 5.4 describes them: a worker takes the next test the moment one ends.
Factorial designs, which test several changes in one set of runs and keep each main effect attributable, are the
statistics literature's answer to one-at-a-time testing [L40]; no chess testing framework found uses one.

**What the difference could be worth here.** S347's projection (*estimate*, its section (3)): the main path S126,
S152, S127 at its middle of 61.8 h takes about 7.7 calendar days at the record's use of a whole night and about 4.8 if
queued nights reach 90 % use, unmeasured. A queue of pre-registered runs is what turns "a run queued for the night"
into "the night used". The factorial idea is considered and not ranked (section 17).

**The experiment.** Proposal 2.

## 14. The tools the audit did not read, read for method

- `tools/tuner_trace.hpp`: the tuner's model is the engine's own trace build, summed per row, with an identity check
  of every row's exact integer score against `evaluate()` at load (`load`, `exact_parts`) and a smooth relaxation
  (`smooth`) that keeps the clamp and differentiates it exactly. Implemented from Grant's description and the wiki
  (its header; DEC-221). Sound, and stronger than any public description found.
- `tools/tuner_groups.hpp`: the masks (`free_mask`, `freeze_mask`, `only_mask`), the seven gauges and their hold
  (`hold_gauges`), the ties (`parse_ties`, `fold_ties`, `copy_ties`), S121's levels (`level_hold`, `hold_levels`),
  S124's box (`box_scales`). Exact null directions are held by projection, so the loss path is the optimiser's alone.
- `tools/tuner_optimiser.hpp`: full-batch Adam and AdaGrad, a frozen parameter skipped so it comes out bit-identical;
  `fit_step` is the whole step. Section 8.3.
- `tools/tuner.cpp`: K by ternary search on [0.1, 5.0] against the result (`fit_k`); MSE; patience on held-out; the
  emitted header stamped with the corpus's identity. Section 8.2.
- `tools/feature_audit.cpp`: rank modulo a prime bounded by verified null vectors, occurrence by phase, collinearity
  against the tables, planted labels. This is the instrument a ridge's weights would read (section 8.4).
- `tools/datagen.cpp` and `tools/datagen_rules.hpp`: section 9; the laws' order since S352.
- `tools/corpus_split.py`, `tools/corpus_dedupe.hpp`, `tools/corpus_dedupe.cpp`: whole games held out before
  sampling; deduplication by the engine's own key, built and unused since S083.
- `tools/margin_census.cpp`: the clamp's census at a fit's integer weights and its per-game losses, which is what a
  fresh-games reading in section 8.5 would run.
- `tools/make_book.cpp`: builds and dumps the engine's own Polyglot book from a PGN with the engine's parser and key; a
  provenance tool for the shipped book, not a measurement instrument.
- `tools/spsa_driver.py`: section 10; the audit's F05 and F06 are S364's.

Section 18 has what was met on the way.

## 15. The ranked proposals, for the owner (DEC-265)

**Why the question is needed.** The owner asked on 2026-12-01 for the tools and methods to be reviewed adversarially
and for a plan where improvements exist within the rules (DEC-377). Sections 1 to 14 found seven worth a decision. An
agent cannot settle them alone: some change what a verdict, a fit or a reading means, which recorded decisions fix;
some spend machine-hours that would otherwise go to S126, S152 and S127; and the owner's rulings stand behind
proposals 3 (DEC-143, DEC-259), 5's screen half (DEC-259 (a)), 7 (DEC-222 (8)) and the moving of 6's pin (DEC-258
(3)). Ranked by expected value for reaching and then passing the 3000
mark on this machine: first what bears on the next run (S126), then what every remaining run inherits, then the
claim's reading, then the rest. Prices use the ledger's class means (fast 1 h 39 m, slow 8 h 23 m) and the measured
rates in `.moltke.local.md`; DEC-143's A/A is owed by none, because none changes fastchess, the book, adjudication or
the machine.

| # | proposal | price | who decides |
|---|---|---|---|
| 1 | the refit holds flat directions: a ridge toward the shipped vector, lambda chosen on fresh games | 1 agent day, 4 to 5 machine-hours, no verdict | the coordinator (DEC-170 and DEC-371 (5) are its own rulings) |
| 2 | a run record and a queue of pre-registered runs, so a night is used to its end | 1.5 agent days, gates only | the coordinator (tooling; DEC-377 (4)) |
| 3 | a stopping-rule study on the ledger's own paths, then a rule put to the owner | 1 agent day, no machine-hours | the study the coordinator; any new rule the owner |
| 4 | the claim's reading: more anchors near the mark at the procedure's 668 games, a random-effects interval beside R | 1 agent day, about 0.5 h a probe, then up to 2004 more games in S152: about 1 h 22 m at 10+0.2, 3 to 12 h at the second control | more anchors at 668 and the reader the coordinator; fewer games a pairing the owner (DEC-067); the bar the owner's (DEC-258 (1)) |
| 5 | fresh games decide and report, the fixed set only stops a fit | half an agent day and minutes, then 1 h 40 m a fit or screen | refits the coordinator; screens the owner (DEC-259 (a)) |
| 6 | a near pin beside the drift series' pin | 52 minutes a boundary | the added point the coordinator; moving the pin the owner (DEC-258 (3)) |
| 7 | S127's lane at a longer control | 0 as recommended; about 32 to 35 h for the comparison | the owner (DEC-222 (8)) |

### Proposal 1: the refit holds the directions its data does not determine

- **Why now.** S126's fit stopped for the coordinator on its movement report: 50 columns moved by 200 or more and 12 by
  400 or more at flat held-out gain (section 8.4). DEC-170 refused a ridge and named exactly this as the condition
  that reopens it. Whether the walked cells cost play is what no reading but the SPRT shows; which vector that one SPRT
  plays is decided before it.
- **Option A, a ridge.** *Changes:* `--ridge LAMBDA` in the tuner, a penalty lambda x sum w_j (x_j - s_j)^2 over the
  free columns around the start s, w_j larger for columns `tools/feature_audit.cpp` counts as thin, its gradient in
  the trace's sum, and a test that plants a flat direction and sees it held and a determined one left free. S126's fit
  at four values of lambda including 0. *Costs:* one agent day; 4 to 5 machine-hours of fits, launched by the
  coordinator; no added verdict; no A/A. *Risks:* the centre was fitted on rows DEC-349 found mislabelled, so a penalty
  that reaches the well-supported columns pulls back part of the correction S126 exists to make; the weights and a
  lambda chosen on fresh games are what keep it off them; one more knob chosen on data (section 8.5). *Unmeasured:*
  what the walked cells cost in play, at any lambda.
- **Option B, structure.** Tie or freeze the walked groups by S121's support rule and refit. *Costs:* one fit. *Risks:*
  a list chosen after seeing the walk; DEC-170 preferred structure for exact degeneracies, which these are not.
- **Option C, as is.** The SPRT plays the walked vector. *Costs:* none. *Risks:* an H0 spends the night and the refit
  with no diagnosis; an H1 ships 1500-centipawn cells nobody can account for.
- **Recommendation: A, measured beside B by the fresh agent that reads S126's stops**, because it is the general
  answer to near-null directions, its price is hours, and it is the reading DEC-170 itself booked for this fit.

### Proposal 2: the night is used to its end, and the record shows whether it was

- **Why.** The machine was busy 52 % of the hours it was up and the 13 whole nights it was on gave 5.8 busy hours each
  (S347). DEC-377 (4) queues one run for the night; nothing starts the next when it ends early, and nothing records the
  idle hours: S347's `Run |` record was proposed and not built.
- **Option A.** *Changes:* S347 (2)'s record as proposed (both harness scripts append a row at their terminal marker;
  a launch wrapper for every other run; a reader; the gate's shape check), and a sequential runner the coordinator
  launches with a list of pre-registered stage commands: it waits for each stage's terminal marker, starts nothing
  after a FAILED marker, a moved HEAD or a held compile lock (`.tuning/coord/NO_COMPILE`), and ends on its own marker.
  The chains it serves exist: S126's SPRT then, on H0, its 32+0.32 estimate; S152's two gauntlets; S127's lane then its
  harness SPRT. *Costs:* about 1.5 agent days (S347's day and half a day more); gates only. *Risks:* an unattended
  start on a state nobody looked at -- each stage's own identity checks are the guard, and the runner stops at the
  first failure; a stop the owner did not command still voids a run (DEC-362). *Unmeasured:* whether ready runs exist
  to fill the nights; S347's 8 to 13 hours a day is its own assumption.
- **Option B, as is.** *Costs:* nothing now. *Risks:* nights keep ending with the first run, as the 13 whole nights
  did at 5.8 busy hours of about 12. *Unmeasured:* the idle hours themselves.
- **The experiment.** Busy hours per whole night, from the record, over the next ten whole nights on which the queue
  held at least two ready runs, against the 5.6 to 5.8 S347 read. Accept at an average of 9 or more; reject the queue
  -- it did not use nights it had work for -- below 9 on those nights. Nights with one ready run or none are counted
  apart, and say whether the list rather than the queue is the limit.
- **Recommendation: A**, the cheapest lever on calendar days, and the one that makes the idle hours a number.

### Proposal 3: the stopping rule is priced on the ledger's own paths before anything changes

- **Why.** 70 % of the `{0, 5}` hours shipped nothing, four capped runs took 76.3 h, and by the Brownian estimate the
  cap itself accepts a true +5 nElo change about 79 % of the time rather than 95 % (section 1). A different rule trades
  hours against error rates; what a verdict means is DEC-143's and DEC-259's, the owner's.
- **Option A, the study, then a rule if one wins.** *Changes:* a replay tool over the committed logs that recomputes
  fastchess's LLR and holds it to the printed one on every 20-game block, and a simulation from the latest A/A's
  pentanomial under a prior fitted to the 49 estimates; both print hours and error rates for today's rule, the cap
  decided by sign, cuts at 12000 to 20000, and a 2-SPRT. A winning rule is then put to the owner with its numbers.
  *Costs:* one agent day, minutes of CPU, no machine-hours; a rule computed outside fastchess changes no game (the
  coordinator rules whether DEC-143's A/A applies). *Risks:* a looser rule ships zeros -- a sign cut at 12000 accepts a
  true zero about 21 % of the time against 3 % (*estimate*); the ledger's meaning changes at the rule's first run, so
  its block must name the rule. *Unmeasured:* the prior beyond the 49 tested candidates, which are not a random sample
  of ideas; how the rule carries to phase two's narrower bounds.
- **Option B, as is.** *Costs:* nothing now; at the record's rate about 70 % of the `{0, 5}` hours keep going to runs
  that ship nothing, and about one run in twelve reaches the cap. *Risks:* none new. *Unmeasured:* whether another
  rule would ship more true Elo per machine-hour, and the cap's power at the upper bound beyond the estimate.
- **Recommendation: A**, because it spends no machine time and every remaining verdict, and phase two's far longer
  ones, inherit the answer; the owner decides on numbers, not on this argument.

### Proposal 4: the claim is read with more anchors near the mark, and with the interval the anchors' disagreement gives

- **Why.** S152 is the claim. On S267's six solves the anchors disagree more than their errors allow (I-squared 75 %,
  between-anchor sd about 27), so more games per anchor would not narrow h and more anchors near the mark would
  (section 7). S152 `excludes:` changing the manifest or the rating procedure; the procedure's floor, 668 games a
  pairing, is DEC-072's measurement of the +/-30 per solve that S087's owner-specified accepts require (DEC-067). The
  design is chosen before S152 plays, never by its reading.
- **Option A, more anchors at the procedure's 668.** *Changes:* the reading script prints the DerSimonian-Laird mean
  and the Hartung-Knapp interval beside R, as DEC-366 (2)'s qualifiers are printed; a step of S264's kind pins up to
  four anchors within about 250 of the mark, each admitted on its probe's solve (section 7), Stash v21.0 leaving as
  DEC-377 (3) has it; S152 plays every anchor at 668 games. *Costs:* one agent day; about 0.5 h of machine per probe;
  S152 grows from 4676 to up to 6680 games, about 1 h 22 m more at 10+0.2 and 3 to 12 h more at its second control.
  *Risks:* the new anchors may disagree more than the old; binaries and licences may not be available; S152's set
  differs from S267's. *Unmeasured:* the new anchors' disagreement at 668 games until S152 plays. *Whose:* the
  coordinator's (DEC-377 (3); the procedure is unchanged).
- **Option B, more anchors at the same 4676 games, 468 a pairing.** *Changes:* as A, and the per-pairing count.
  *Costs:* no added games. *Risks:* near-mark solves at about +/-27 to +/-33, partly outside the +/-30 the procedure
  requires; the claim read on a procedure nothing has tested. *Unmeasured:* each solve's interval until S152 plays.
  *Whose:* the owner's, a change to S087's specification (DEC-067), asked before S152.
- **Option C, the reader alone.** *Changes:* the random-effects line beside R. *Costs:* half an agent day, no machine.
  *Risks:* none beyond a second interval to read beside h. *Unmeasured:* how far more anchors would narrow h.
  *Whose:* the coordinator's.
- **Option D, as is.** *Costs:* nothing. *Risks:* S152's interval is set by six or seven anchors' disagreement, as
  S267's was. *Unmeasured:* the same as C, and the random-effects reading.
- **Recommendation: A if at least three anchors within 250 of the mark can be pinned and admitted, else C**, because
  it keeps the owner's per-solve criterion, narrows h about as much as B would, and costs about an hour and a half at
  the standing control; B is not recommended. The bar, the plain mean at 3000, is DEC-258 (1)'s and moves in no
  option.

### Proposal 5: fresh games decide and report; the fixed set only stops a fit

- **Why.** S126's guard: the refit's gain reads 25 to 30 % higher on the fixed set than on two sets of fresh games,
  past DEC-371 (1)'s allowance (section 8.5). The fixed set has stopped and decided S122's, S124's and S126's fits.
  DEC-259 (a) names it as the screens' instrument and is the owner's.
- **Option A.** *Changes:* (a) now, a reading: the kept terms of S122's and S124's screens read on S126's guard games
  at their own fits' vectors (the per-game mode of `tools/margin_census.cpp`), counting the keep decisions that
  survive; (b) on its result, a three-way rule -- early stopping on the fixed set, keep or drop and the reported gain
  on a fresh sample per fit or screen. *Costs:* (a) half an agent day and minutes of machine; (b) 1 h 40 m of
  `datagen` per fit or screen. *Risks:* a fresh sample comes from HEAD, not the corpus's engine (S122's side sample
  says the gap is not the engine's); more machine per screen. *Unmeasured:* the cause of S126's gap, which the fresh
  agent reads.
- **Option B, as is**, the fresh sample a guard only. *Costs:* nothing. *Risks:* screens keep deciding on a set that
  read 25 to 30 % high once, and a weak term reaches the SPRT. *Unmeasured:* whether any kept term over-reads.
- **The criterion for (a)**: each kept term's gain on the guard games, paired by game with its jackknife error (DEC-345
  (5)'s side-reading form), counts as gone when it is below zero by more than the one-sided Bonferroni bar for the k
  terms read, family error 0.05 -- z 2.33 for 5 terms, 2.58 for 10, 2.81 for 20; and the fixed set over-reads as a
  whole when its gains exceed the fresh gains, paired over the k terms, by more than 2.58 errors of the mean
  difference. Accept (b) if either fires; reject it, and record the zero, if neither does.
- **Recommendation: (a) now, as part of reading S126's second stop; (b) for refits if (a)'s criterion fires, and then
  put to the owner for screens**, because (a) costs minutes and decides whether (b) is worth its hours.

### Proposal 6: a near pin beside the drift series' pin

- **Why.** The series is read in Elo and its increments now carry about +/-25 (section 6); the next boundary readings,
  S126's and S127's, are increments of tens. The pin is DEC-258 (3)'s.
- **Option A, a second point.** *Changes:* at each boundary one more 2000-game point against `81db9a3`, whose distance
  from `1680439` S267 measured. *Costs:* 52 minutes a boundary. *Risks:* two series to keep apart; a total since
  `1680439` through the near pin carries the bridge's error. *Unmeasured:* nothing new.
- **Option B, move the pin.** The owner's; saves the 52 minutes and ends the old series.
- **Option C, as is.** *Costs:* nothing. *Risks:* S126's and S127's increments read at about +/-25 again.
  *Unmeasured:* nothing new.
- **What decides it.** The narrowing is arithmetic, not an experiment: about +/-10.9 against the last increment's
  +/-25.51, a ratio of 0.43, at the latest A/A's pair variance. The one input a first point can show wrong is that
  variance at a small true difference, so keep the near pin unless its printed Elo interval is wider than +/-12.3, the
  same arithmetic at the top of S219's pair-variance band (0.2905 + 2 x 0.0184).
- **Recommendation: A at S126's boundary, B only if that point passes the check**, because it costs under an hour.

### Proposal 7: S127's lane at a longer control

- **Why.** S261's lane kept 0.56 of its harness gain at 32+0.32; fishtest prefers tuning at a normal control and says
  60+0.6 gives the best scaling values [L37]; DEC-222 (8), the owner's, fixes the lane at eight to nine hours.
- **Option A, as planned.** 2+0.02, about 9 h; its 32+0.32 SPRT's estimate read against its harness estimate, as
  S261's was. *Costs:* none added. *Unmeasured:* whether a longer control keeps more.
- **Option B, 4+0.04.** 60000 games, about 15 to 18 h over two nights by the driver's checkpoint. *Costs:* about 6
  to 9 h more.
  *Risks:* no control arm, so the result cannot be attributed to the control; a lane over two nights resumes from its
  checkpoint, which DEC-362 does not govern.
- **Option C, both lanes and their verdicts.** *Costs:* about 32 to 35 h more. *Risks:* three nights of machine for a
  question no source prices.
- **Recommendation: A, and C only if S127's ratio at 32+0.32 comes in below S261's 0.56**, because no measurement
  anywhere shows short-control lanes losing at long control and S261's still gained there.

## 16. Refused by the rules, and not proposed

1. **Labels or targets from another engine's evaluation or search** -- positions scored by Stockfish for the tuner,
   games adjudicated or played out by another engine as training data. DEC-016, DEC-002, CLAUDE.md's first
   foundation. Running another engine's binary as an analysis oracle, a perft oracle or an anchor stays allowed.
2. **Seeds from another engine's tuned output** -- published SPSA results, tuned tables, a fit started at another
   engine's constants, wherever they are republished. DEC-084 as amended by DEC-105.
3. **Another project's tuner, statistics or harness source in the tree** -- a Texel tuner, fishtest's or OpenBench's
   statistics code, fastchess's code. DEC-016, DEC-104, DEC-221: the methods here are implemented from their
   publications [L9, L20], as `tools/tuner_trace.hpp` records it was.
4. **Training or tuning data from games against other engines.** DEC-016: half of every such game is another engine's
   output.
5. **Tools that are dependencies**: Mull or dextool for mutants, Stabilizer for layout (also unmaintained [L33]),
   BayesElo to solve as CCRL does, a Python Bayesian-optimisation tuner, an OpenBench or fishtest instance, a numerical
   library (GSL, numpy) for the fits or the simulation. DEPS. None is proposed; every proposal above is standard
   library or the tree's own C++. The owner may ask for any of them.
6. **A conclusion from a published figure**: adopting an unbalanced book on Pohl's spreading, the 2-SPRT on its
   published 10.5 %, a longer SPSA control on fishtest's word, a corpus size on a forum's plateau. DEC-019. Each
   appears here only as the reason for an experiment.
7. **Anything of the network**, a trainer or network-style data used as a tuning method among them. DEC-378. Parallel
   search as a way to speed testing: DEC-175, out of scope.
8. **Tablebase probing code from Fathom in the engine.** DEC-258 (9).

## 17. Considered and not ranked

- **A second SPRT stage at a longer control for every verdict**: four times the hours a verdict; DEC-202 and DEC-368
  answer the scaling question at a fraction (section 2).
- **An unbalanced book now**: the saving is a few hours over the verdicts left in phase one; run S219's comparison at
  phase two, or earlier if the A/A's draws pass 55 %, a threshold of this study's choosing (section 3).
- **Tablebase adjudication**: removes the engine's own endgame play from what a verdict measures; a harness change and
  a download (section 4).
- **Resigning at 600 as fishtest does**: an unmeasured throughput trade; `twosided=true` already removes the scale
  hazard (DEC-174).
- **Six concurrent games**: under nElo bounds it doubles a verdict's hours and changes only the effective control,
  which DEC-368 reads (section 5).
- **Log-loss in place of squared error**: no source measures strength; one SPRT for an unsized effect (section 8.2).
- **A blended label by SPRT**: S075's held-out reading stands and no source sizes the strength effect (section 8.1).
- **A quasi-Newton optimiser**: a few machine-hours in phase one, and the chess record on second-order fits is mixed;
  its trigger is a fit escalating to the 80000-epoch cap again (section 8.3).
- **Another node budget or a larger corpus**: a new corpus is about 20 h, S082 and S083 measured the recipe, and DEC-372
  (4) keeps corpora small until the network (section 9).
- **Deduplication before sampling**: S083 chose the undeduplicated corpus and nothing in the record says it costs at
  46 rows a game.
- **Layout-randomised speed timing** (several padded builds instead of two perturbations): two speed steps remain and
  both wait on S345 (section 11).
- **Factorial designs for several search changes at once** [L40]: CLAUDE.md's sixth measurement rule is the owner's,
  search changes interact so main effects mislead, and DEC-082 already measures parts that are inert apart as one.
- **Testing changes against other engines instead of self-play**: dilutes the signal per game; the drift series and
  S152 already read how self-play gains transfer.
- **Rented cores or a second machine**: S347 priced them for the owner; nothing to add.
- **Human games as tuning data**: whether data the project did not generate may tune the hand-crafted evaluation is a
  provenance question for the owner -- DEC-002's self-play rule names the network, and no rule names this -- and
  nothing in the record asks for it.

## 18. Defects met on the way, for the coordinator

- **`tools/datagen.cpp` `main` reads every number with `atoi` or `strtoull` and no end check, and refuses only
  `--threads 0` and an empty `--out`.** From the text, not run (no build): `--nodes 1e5` reads as 1 node, `--quiet-limit
  1,000` as 1, a mistyped `--seed` as its digits' prefix; a corpus of about 20 hours would run as another experiment
  and exit 0. The same class in `tools/margin_census.cpp` (`--k` by `atof`) and `tools/feature_audit.cpp`
  (`--plant-k` by `atof`). `tools/margin_census.cpp` `main` then falls back to the vector's K without a word
  when `--k` reads as 0 (`--k O.7`). It is the audit's F09 (`2026-12-01_tools_methods-F09`) in the other tools; S365's
  `excludes:` already has their option parsing read and reported in its step file, and fixed there only if it is the
  same one-line change: this item is evidence for that reading. Low under DEC-171: the corpora that mattered were
  launched from committed scripts, and S126's `sample` stage refuses a command line other than the corpus's. Nothing
  new is suggested beyond handing this to S365's implementer.
- **`DEV_MANUAL.md`, "What a verdict costs, measured", says the book "stays provisionally and S220 measures the trend
  at a quarter handicap".** S220 was retired unrun (DEC-196) and the book was confirmed by the ledger readings of
  DEC-211 and DEC-216. Trivial, documents only.
- **DEC-368's trigger would not have fired on the case it cites.** It opens a 32+0.32 SPRT when the 1000-pair
  estimate's interval clears zero on the positive side; S099's estimate read nElo +12.46 +/- 15.23
  (`adocs/data/S099_ltc.log`), its interval reaching zero, and S283 was opened by the owner on the positive point
  estimate (DEC-286), then read H1. A rule, not code; whether a positive point estimate or a one-sided bar should open
  the SPRT is the coordinator's to rule under DEC-368, and in phase one only S127's lane is left for it to bind, whose
  verification is already an SPRT at both controls.

No recorded verdict, fit or reading was found wrong.

## 19. Sources

Read 2026-12-01 by two literature lookups of this step, which named neither the project nor its owner in any request.
Pages were summarised by the fetching tool; a figure from one is as reported there.

| id | source |
|---|---|
| L1 | fishtest wiki, "Creating my first test" (undated): STC 10+0.1, LTC 60+0.6, bounds in normalized Elo, https://official-stockfish.github.io/docs/fishtest-wiki/Creating-my-first-test.html ; Stockfish commit messages of 27 to 30 November 2026 carrying `[0, 2]`, `[0.5, 2.5]` and `[-1.75, 0.25]`, https://github.com/official-stockfish/Stockfish/commits/master |
| L2 | OpenBench wiki, "SPRT and Fixed-Game Workloads" (last edited 2024-03-29): no default bounds, fishtest's calculator linked, https://github.com/AndyGrant/OpenBench/wiki/SPRT-and-Fixed%E2%80%90Game-Workloads |
| L3 | Chess Programming Wiki, "Sequential Probability Ratio Test" (undated), https://www.chessprogramming.org/Sequential_Probability_Ratio_Test |
| L4 | G. Lorden, "2-SPRT's and the modified Kiefer-Weiss problem of minimizing an expected sample size", Annals of Statistics 4(2):281-291, 1976, doi 10.1214/aos/1176343407 |
| L5 | M. D. Huffman, "An efficient approximate solution to the Kiefer-Weiss problem", Annals of Statistics 11(1):306-316, 1983, doi 10.1214/aos/1176346081 |
| L6 | T. W. Anderson, "A modification of the sequential probability ratio test to reduce the sample size", Annals of Mathematical Statistics 31(1):165-197, 1960, doi 10.1214/aoms/1177705996 |
| L7 | M. Van den Bergh, talkchess thread "2-SPRT", 2015-01-28 and 2015-02-02, https://talkchess.com/viewtopic.php?p=607797 ; no 2-SPRT or truncated SPRT found in fishtest, OpenBench, fastchess or cutechess (searched 2026-12-01) |
| L8 | "BB+", OpenChess thread "LOS", 2013, https://open-chess.org/viewtopic.php?p=18557 ; K. Laskos, talkchess "Maximum ELO gain per test game played?", 2015, https://talkchess.com/viewtopic.php?t=56067 ; fishtest issue #865 "SPRT bounds V2", 2020-2021, https://github.com/official-stockfish/fishtest/issues/865 |
| L9 | M. Van den Bergh, "Comments on normalized Elo" and the GSPRT notes, https://cantate.be/Fishtest/normalized_elo_practical.pdf (mirror https://archive.org/stream/fishtest_mathematics/normalized_elo_practical_djvu.txt) ; as cited in `adocs/testing_strategy.md` section 6 |
| L10 | Stockfish issue #2600 (the STC-to-LTC record), as cited in `adocs/testing_strategy.md` section 1.1, https://github.com/official-stockfish/Stockfish/issues/2600 |
| L11 | S. Pohl, "UHO 2024" (2024), https://www.sp-cc.de/uho_2024.htm |
| L12 | Stockfish wiki, "Regression Tests" (mirror modified 2026-11-24), https://official-stockfish.github.io/docs/stockfish-wiki/Regression-Tests.html ; fishtest wiki, "Running Fastchess", https://official-stockfish.github.io/docs/fishtest-wiki/Running-Fastchess.html ; fishtest FAQ, https://github.com/official-stockfish/fishtest/wiki/Fishtest-faq ; K. Laskos, talkchess "Opening testing suites efficiency", 2017, https://talkchess.com/viewtopic.php?p=720979 ; Stockfish discussion #5079, as cited in `adocs/testing_strategy.md` |
| L13 | Stockfish issue #1904 (adjudication), as cited in `adocs/testing_strategy.md` section 2.1 |
| L14 | A. Novikov, A. Novikov, F. Farkhshatov, "A computational approach to the Kiefer-Weiss problem for sampling from a Bernoulli population", 2021, arXiv:2110.04802 ; J. Bartroff, A. Tartakovsky, "Beyond boundaries", 2024, arXiv:2403.18782 |
| L15 | Stockfish wiki, "Regression Tests" (as L12): previous release as reference, 60000 games at 60+0.6, about +/-1.3 Elo |
| L16 | CCRL 40/15 list, "Computed on November 27, 2026 with Bayeselo", https://computerchess.org.uk/ccrl/4040/ ; talkchess "CCRL question re bayeselo", https://talkchess.com/viewtopic.php?p=947019 ; SPCC list, https://www.sp-cc.de/ |
| L17 | R. DerSimonian, N. Laird, "Meta-analysis in clinical trials", Controlled Clinical Trials 7(3):177-188, 1986, doi 10.1016/0197-2456(86)90046-2 |
| L18 | J. Hartung, G. Knapp, "On tests of the overall treatment effect in meta-analysis with normally distributed responses", Statistics in Medicine 20(12):1771-1782, 2001, doi 10.1002/sim.791 |
| L19 | Chess Programming Wiki, "Texel's Tuning Method", https://www.chessprogramming.org/Texel%27s_Tuning_Method |
| L20 | A. Grant, "Evaluation & Tuning in Chess Engines", 2020, https://github.com/AndyGrant/Ethereal/blob/master/Tuning.pdf |
| L21 | nnue-pytorch wiki (about networks only), https://official-stockfish.github.io/docs/nnue-pytorch-wiki/docs/nnue.html |
| L22 | talkchess threads: "How Do You Automatically Tune Your Evaluation Tables", 2014 and 2022, https://talkchess.com/viewtopic.php?p=560222 and ?p=929854 (L1 penalties); "tuning via maximizing likelihood", 2017, ?p=734485 (squared error against log-loss); ?p=556280, 2014 (L-BFGS at 1200 parameters); ?p=730494, 2017 (nonlinear least squares, ill-conditioning); ?p=919391, ?p=944720, ?p=949197 (dataset size); "Why using the game result instead of evaluation scores", 2021, ?p=879155 |
| L23 | D. P. Kingma, J. Ba, "Adam: A Method for Stochastic Optimization", ICLR 2015, arXiv:1412.6980 |
| L24 | D. C. Liu, J. Nocedal, "On the limited memory BFGS method for large scale optimization", Mathematical Programming 45:503-528, 1989 ; K. Levenberg, Quarterly of Applied Mathematics 2(2):164-168, 1944 ; D. W. Marquardt, SIAM Journal on Applied Mathematics 11(2):431-441, 1963 |
| L25 | L. Bottou, F. E. Curtis, J. Nocedal, "Optimization Methods for Large-Scale Machine Learning", SIAM Review 60(2):223-311, 2018, arXiv:1606.04838 |
| L26 | A. E. Hoerl, R. W. Kennard, "Ridge Regression: Biased Estimation for Nonorthogonal Problems", Technometrics 12(1):55-67, 1970 ; Wikipedia, "Ridge regression" (generalised Tikhonov), https://en.wikipedia.org/wiki/Ridge_regression |
| L27 | L. Prechelt, "Early Stopping -- But When?", Neural Networks: Tricks of the Trade, LNCS 1524, 1998 ; Y. Yao, L. Rosasco, A. Caponnetto, "On Early Stopping in Gradient Descent Learning", Constructive Approximation 26:289-315, 2007 |
| L28 | C. Dwork, V. Feldman, M. Hardt, T. Pitassi, O. Reingold, A. Roth, "The reusable holdout: Preserving validity in adaptive data analysis", Science 349(6248):636-638, 2015 |
| L29 | Wikipedia, "Training, validation, and test data sets", citing C. Bishop, Neural Networks for Pattern Recognition, 1995, p. 372 |
| L30 | B. Recht, R. Roelofs, L. Schmidt, V. Shankar, "Do ImageNet Classifiers Generalize to ImageNet?", ICML 2019, arXiv:1902.10811 |
| L31 | R. Roelofs et al., "A Meta-Analysis of Overfitting in Machine Learning", NeurIPS 2019 |
| L32 | T. Mytkowicz, A. Diwan, M. Hauswirth, P. Sweeney, "Producing Wrong Data Without Doing Anything Obviously Wrong!", ASPLOS 2009 |
| L33 | C. Curtsinger, E. Berger, "STABILIZER: Statistically Sound Performance Evaluation", ASPLOS 2013 ; its repository's readme: no longer actively maintained, LLVM 3.1 |
| L34 | K. Beyls, "Towards Ameliorating Measurement Bias", EuroLLVM 2016, https://llvm.org/devmtg/2016-03/Presentations/Beyls2016_AmelioratingMeasurmentBias.pdf |
| L35 | Mull releases, 0.39.1 of 2026-11-19, https://github.com/mull-project/mull/releases |
| L36 | R. Gopinath et al., "How Hard Does Mutation Analysis Have to Be, Anyway?", ISSRE 2015 ; M. Papadakis et al., "Mutation Testing Advances: An Analysis and Survey", Advances in Computers 112, 2019 |
| L37 | fishtest wiki, "Creating my first test" (as L1), on SPSA's control and node time ; Stockfish tunes at very long control, 2022, https://nextchessmove.com/dev-builds/84b1940fcae95bb0a641dda9e85cb96f8c21cd22 |
| L38 | J. VandeVondele, nevergrad4sf readme (undated; about another optimiser, cited only for its warning that tuned values are time-sensitive), https://github.com/vondele/nevergrad4sf |
| L39 | Chess Programming Wiki, "Match Statistics", https://www.chessprogramming.org/Match_Statistics |
| L40 | G. E. P. Box, J. S. Hunter, W. G. Hunter, Statistics for Experimenters: Design, Innovation, and Discovery, 2nd ed., Wiley, 2005, its chapters on factorial and fractional factorial designs |

## 20. What could not be sourced

- A numerical price of a truncated SPRT's error cost: none found; section 1's is this study's own estimate.
- An analysis of SPRT bounds under a continuous prior over patch effects, with pairs and a cap: only fixed-length
  analyses and one crude two-class SPRT model were found [L8].
- fishtest's default SPRT book from its own source: read from its fastchess page and a third-party copy only [L12].
- OpenBench's default bounds and book: not documented [L2].
- CCRL's anchor; CEGT's method (its site did not answer).
- Any comparison in playing strength of squared error against log-loss, of labels, of optimisers, or of games against
  node budget, for a hand-crafted evaluation.
- A ridge toward a reference vector used in evaluation tuning; any measured effect of L1 penalties there.
- A measurement of short-control SPSA values failing at long control.
- The textbook passage on an untouched test set in Hastie, Tibshirani and Friedman (the site refused the fetch); L29
  carries the advice instead.
- Whitehead's triangular test was not confirmed by a fetched source and is not cited.
