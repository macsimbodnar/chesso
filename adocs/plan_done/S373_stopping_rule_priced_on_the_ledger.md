id:         S373
goal:       the SPRT's stopping rule is priced on the project's own record -- hours from the committed logs' printed LLR, error rates from a simulation of the latest A/A -- and a rule that wins is put to the owner with its numbers; nothing changes before the owner rules
accepts:    (1) `tools/sprt_replay.py`, standard-library Python, reads the 20-game pentanomial blocks every committed `adocs/data/S*_sprt.log` prints, recomputes the GSPRT LLR in normalized Elo from Van den Bergh's published notes ([L9] in `adocs/methods_study.md` section 19) and holds it to the printed LLR on every block: agreement to the printed two decimals on every `{0, 5}` log (45 at the study's `e3846e4`, section 1), a log it cannot hold named with its first disagreeing block and never skipped; (2) the same tool applies each rule -- today's (the cap at 40000 games read as zero), the cap decided by the sign of the last LLR, cuts at 12000, 16000 and 20000 games by sign, and a 2-SPRT at `{0, 5}` with alpha = beta = 0.05 -- and prints games, hours at 2110 an hour and decisions, per rule and per run; its cuts reproduce section 1's replay (201652, 142678 and 101766 games saved at 12000, 16000 and 20000; S124's mop-up turning H0 to H1 at 12000 and 16000, S238 too at 16000) or the step states each difference and its cause; (3) `tools/sprt_sim.py`, standard-library Python, draws pentanomial pairs from the latest A/A (`adocs/data/S124_aa_20261112.txt`, Ptnml [33, 118, 192, 122, 35]) shifted by a true effect, states how it shifts them, and prints for each rule P(H1) and mean games at -2.5, 0, +2.5 and +5 nElo with its own simulation error; without a cap its Wald test gives expected games at 0 and at 2.5 nElo, and P(H1) at the two bounds, within that error of DEC-143's 25591 and 41861 and of 0.05 and 0.95, or the step states the difference and its cause (section 1's coarse model read 6 % over at the midpoint); (4) under a prior over true effects fitted to the `{0, 5}` rows' estimates and deconvolved by their errors, its form written in this file before any rule's figure under it is printed (choice (b)), the simulation prints each rule's expected summed true Elo shipped per machine-hour; (5) `adocs/data/S373_stopping_rules.txt`, written by the two tools, holds both tables, and this file reads it by section 1's criterion: a rule goes to the owner if its simulated P(H1) at 0 and at +5 nElo are no worse than today's rule's in the same simulation (section 1's Brownian estimate read 0.031 and 0.792) and its replayed hours are at least 20 % lower, or if it ships more simulated true Elo per hour at the false-accept rate of choice (a); if no rule clears either, the zero is recorded; (6) a rule that clears it goes to the coordinator as the owner's question in DEC-265's form: its numbers, its worst case and abort rule as DEC-143 asks them, what DEC-220's block must name for a run under it, and what DEC-143's list gives for the A/A (section 1: a rule computed outside fastchess on its printed pentanomial, stopping it by DEC-362's signal, changes no game; the coordinator rules); (7) tests labelled `fast` in `tests/CMakeLists.txt`: the LLR against hand-derived values on a fixture of a few blocks, each rule on fixture paths whose decision is known by construction, every golden named at its site with the script that re-derives it (DEC-142); `DEV_MANUAL.md`'s "Which bounds" names the two tools and the reading; `MANUAL.md` checked; both gated builds green and `./clang-format.sh --check` clean
touches:    tools/sprt_replay.py (new), tools/sprt_sim.py (new), tests/ (their test), tests/CMakeLists.txt, adocs/data/ (the reading), DEV_MANUAL.md
excludes:   anything of the network (DEC-378); adopting any rule -- `fastchess.sh`'s `sprt_args` and `SPRT_ROUNDS`, the 40000-game cap, the bounds, `tools/ledger.py`'s `classify` and DEC-220's block stay as they are until the owner rules (DEC-143, DEC-259); any game, match or SPRT; reading or copying the statistics source of fastchess, fishtest or OpenBench (DEC-104, DEC-221; the study, section 16 item 3); numpy or any numerical library (DEPS; section 16 item 5); a rule computed inside fastchess; phase two's narrower bounds, which proposal 3 leaves unmeasured; carrying a published reduction into a price (DEC-019)
decisions:  DEC-019, DEC-063, DEC-104, DEC-142, DEC-143, DEC-220, DEC-221, DEC-259, DEC-265, DEC-362
closes:     <!-- none: the methods study's proposal 3 (S367, `adocs/methods_study.md` sections 1 and 15), not an audit -->
blocks:
paused_by:
author:     Opus 5.5 subagent, 2026-12-06, briefed by the coordinator
done:       2026-12-06 -- v3, after the coordinator's two fast checks: the suite green in both builds and `./clang-format.sh --check` clean in this worktree over `83d4637` (the gate 2026-12-06 02:41:03 to 02:51:44, exit 0), 80 fast tests in each, none skipped (81 expected on main, beside S359's `test_gate_standing`), `test_sprt_tools` among them at v2's 61 cases; v3 adds only test cases and mutants, and its 66 cases, ~2 s, pass alone, under `ctest` in both builds and on `83ed040` with this diff on top; `tools/sprt_replay.py` holds its LLR, implemented from Van den Bergh's notes ([L9]) with no statistics source read, to the printed two decimals on all 36012 blocks of the 64 committed logs, none failing to hold; on the 46 `{0, 5}` logs (accept (1)'s 45 was one short: S272's log, in the tree at `e3846e4`, was missing from the study's scratch list) its cuts reproduce section 1 exactly; `tools/sprt_sim.py`, deterministic at seed 20261206, gives the uncapped Wald test within two errors of DEC-143's 25591 / 41861 and 0.05 / 0.95; choice (b) written and hashed at 00:49:01 before any figure under the prior (first at 01:00:34); accept (5)'s first branch read: no rule clears it, the zero recorded; the second branch's frontier printed and marked unread, choice (a) unanswered; (6) does not arise; 81 of 81 single-line mutants killed (`adocs/data/S373_mutants.py`: v1's 23, three of them after a survivor got its test; 30 at v2 from the first fast check's survivors, its X12, X13, X16, X18, X19, X22 to X29, X32 and X33 rebuilt from their descriptions, and the lines beside them, S40 surviving the first v2 pass on a fixture at w = 0.5 until the fixture changed; 28 at v3 from the second fast check's N1 to N3 in the mixture helpers, the same class swept through them line by line, and the first fast check's X31, now killed by a case that recomputes the screen's self-check), and X09 argued equivalent in one line, run and reported; the tests pin every line whose break moves a printed figure that the two fast checks and the mutant script found; the prior's assembly, the frontier's flags, logistic Elo past the grid and form B's mesh and mass moved into helpers after the reading was written, and the reading regenerated by the same three commands and seeds is byte-identical to the committed one (2026-12-06 02:21:36 to 02:36:16, `cmp`, the header's seven lines copied); `ledger_estimates` tested with `read_commits` mocked by autospec, the seed's twelve `{0, 5}` rows a named golden, and the test file and a 200-path simulation identical in output on the main tree's `83ed040` (S359 landed) with this diff on top; `DEV_MANUAL.md`'s "Which bounds" names the tools and the reading, every flag and default traced; `MANUAL.md` checked, no change; nothing of `fastchess.sh`, `SPRT_ROUNDS`, the cap, the bounds, `tools/ledger.py` or DEC-220's block touched; no game, match, SPRT, fit or tuning run; `src/` unchanged

## Why

Of the 281.4 hours the 49 `{0, 5}` verdicts took, 196.0 (70 %) went to runs that shipped nothing: 19 H0s in 112.5 h
and five runs with no verdict in 83.5 h, four of them capped at 40000 games after about 19 h each, 76.3 h together
(the study, sections 0 and 1, *arithmetic* on `adocs/plan.md`'s ledger). A replay of the committed logs' printed LLR
says a sign-decided cut at 12000 games would have saved about 36 % of those runs' games and changed one decided
verdict (section 1). A Brownian estimate says today's cap already accepts a true +5 nElo change about 79 % of the time
rather than the 95 % beta = 0.05 promises, because about a fifth of such runs are still inside the bounds at 40000
games and the cap reads them as zero; and that the same cut at 12000 would accept a true zero about 21 % of the time
against 3 % (section 1, *estimate*). Whether a different rule wins is a property of the candidates, which the record
alone does not give; a prior fitted to its estimates would (section 1).

Those figures came from the coordinator's untracked scratch, `.tuning/coord/S367/` (the study's header). This step
makes the replay and the simulation tracked tools, held to fastchess's own printed LLR, so the owner decides on
numbers anyone can re-derive. Every remaining verdict, and phase two's longer ones, inherit the answer (proposal 3).

## Choices left open (DEC-265)

**(a) The false-accept rate for the second branch of (5). The owner's.** *Why asked:* section 1 accepts "one that
ships more simulated true Elo per hour at a false-accept rate the owner names" and names none. *Options:* **A**, the
owner names it before the simulation prints; no bar is chosen after seeing which rule wins. **B**, the step prints
the frontier, Elo per hour against P(H1) at a true zero, and the owner picks a point after reading it; the owner sees
the whole trade, and the bar is chosen after the candidates are seen. *If the owner has not answered when the step
starts*, (5) reads its first branch only and prints the frontier for the second, marked unread. **Recommendation: A at
0.05**, alpha's own value, the rate the `{0, 5}` test promises without a cap; today's rule reads 0.031 (section 1).

**(b) The prior's form. The implementer's, written here before it is used.** *Why asked:* section 1 asks for "a prior
fitted to its 49 estimates, deconvolved by their errors" and gives no form. Three facts bear on it: S093 v1's H1
carries no estimate (section 1), so 48 of the 49 rows do; the estimates are stopping estimates, which DEC-063 says run
high, so a prior fitted to them leans positive unless the step says how it treats that; and the 49 candidates are
not a random sample of ideas (proposal 3, *Unmeasured*). *Options:* **A**, the two-class form of the 2015 model
(a share of effects at zero, the rest at one size), which the study calls crude ([L8], section 1). **B**, a continuous
form, deconvolved. **C**, B as the reading and A as a sensitivity. **Recommendation: C**: the reading does not rest
on the form the study calls crude, and a rule that wins only under one form is reported as such.

## Choice (b) as taken, and how (5) is read -- written before any figure under the prior was printed

**Option C, as recommended.** The data are the 49 `{0, 5}` rows `tools/ledger.py` reads (its seed and the result
blocks in `git log`), each row's nElo estimate x_i and its printed 95 % half-width h_i, taken as s_i = h_i / 1.96 (the
half-width fastchess prints is 1.96 standard errors: S236 v2's 40000 games give C / sqrt(40000) x 1.96 = 3.40, its
printed +/- 3.40). All 49 carry one: the ledger's `nelo` column holds S093 v1's 13.63 +/- 8.50, read from its step
file; it is the table's Elo cell that carries none, which is what "48 of the 49" counted.

- **Form B, the reading:** a two-component normal mixture over the true effect e, g(e) = w N(m1, tau1^2) + (1 - w)
  N(m2, tau2^2), deconvolved: x_i ~ w N(m1, tau1^2 + s_i^2) + (1 - w) N(m2, tau2^2 + s_i^2), the five parameters by
  maximum marginal likelihood (Nelder-Mead from four fixed starts, the best kept; tau held within e^-7 to e^6, so a
  component may shrink to nearly a point).
- **Form A, the sensitivity:** a share pi at exactly 0 and the rest at one size d, x_i ~ pi N(0, s_i^2) + (1 - pi)
  N(d, s_i^2), both by maximum likelihood.
- **The stopping bias (DEC-063).** Each row's likelihood in e is taken as N(x_i; e, s_i^2), the fixed-sample one. A
  stopping rule that depends only on the data leaves the likelihood of the true effect as it would be at a fixed
  sample size, so a fit by marginal likelihood over every run -- H1, H0 and no verdict alike, all 49 -- needs no
  correction; the upward bias DEC-063 names belongs to the stopping estimate read alone, and to a fit over passes only.
  The approximation is the normal shape of each row's likelihood.
- **Integration.** Each rule's P(H1) and mean games are simulated at the grid points of `tools/sprt_sim.py` (GRID,
  -60 to +300 nElo), interpolated linearly between them and held flat beyond the ends; the expected true Elo shipped per
  machine-hour is 2110 x E[e 1{H1}] / E[games] under the prior, in nElo (the model's own unit) and in the model's
  logistic Elo, with batch-means errors paired against today's rule.
- **Under the prior a rule wins only if it wins under both forms**; one that wins under one form only is reported so.
- **Unmeasured:** the candidates are the tested ones, not a random sample of ideas; the rows are not independent (S132
  v2 is S132 at 32+0.32, the S098 and S124 legs are bisections of one change), and are fitted as if they were.

**How (5)'s first branch is read.** A rule goes to the owner if (i) its simulated P(H1) at 0 nElo is no higher than
today's and its P(H1) at +5 nElo no lower, both read on the paired point estimates (the rules share every path), and
(ii) its replayed hours over the `{0, 5}` logs are at least 20 % below today's. A rule whose replayed hours are a lower
bound (a censored run) and already above 80 % of today's fails (ii) whatever its censored runs would add; one whose
lower bound is below 80 % with runs censored is reported unresolved. A paired difference within two of its errors of
zero but on the wrong side still fails (i), and the reading says it is within the error. The second branch waits on
choice (a); its frontier is printed and marked unread.

## Price, class and order

- **Price:** one agent day; minutes of CPU, no machine-hours (the study, section 15 and proposal 3; section 1, "the
  simulation a few CPU-minutes in a compile window"). The replay reads every committed SPRT log: 64 files, 124870233
  bytes today (`adocs/data/*_sprt.log`).
- **Class:** filler, agent-only. It owns no run. Its CPU -- the replay over the logs, the simulation -- runs only in
  a compile window, never while a match or a census holds the machine.
- **Order:** it shares no file with another open step and may be written while a run plays. Its numbers are worth
  most before S127's verdicts are pre-registered and before phase two's bounds are chosen.

## Risks, and what stays unmeasured

- A looser rule ships zeros: a sign cut at 12000 accepts a true zero about 21 % of the time against 3 % (*estimate*,
  section 1). The step prices this; it does not decide it.
- The replay flatters a cut: a run's final verdict is the same path continued, so the early sign and the final
  verdict share their first N games. The replay prices the hours and cannot price the errors (section 1).
- The ledger's meaning changes at an adopted rule's first run, so its block must name the rule (proposal 3).
- *Unmeasured:* the prior beyond the tested candidates; how a rule carries to phase two's narrower bounds
  (proposal 3).

## As run: what moved after choice (b) was written

Choice (b) was written, hashed and copied at 2026-12-06 00:49:01 CET (sha256 `d8520e57...c92e0`; the coordinator holds
the copy). No rule's figure under the prior was printed before 01:00:34: the calibration and the replay before the
stamp print none, and the first simulation after it (00:49:31) stopped on a convergence bug before its prior stage.
Three things moved in between, none of them the prior's form:

- **The grid stops at +200 nElo, not +300.** The shifted A/A has no constrained maximum with an nElo past about 250,
  so the old code's maximum came back empty at 300 without a word. It now checks its constraint and refuses, and 300
  left the grid at 00:53. P(H1) and games are held flat past +200, as the text says for the ends. Form B puts 0.24 %
  of its mass past the two ends, and the reading prints that figure.
- **Logistic Elo past the ends** is taken in proportion to nElo at the nearer end, for the same reason. The nElo
  figure, which the reading's criterion uses, does not depend on it.
- **The integrals** run on a 0.05-nElo mesh from min(-400, m - 12 tau) to max(700, m + 12 tau) over both of form B's
  components. Form B's mass outside that is printed (0 to double precision).

## The reading: `adocs/data/S373_stopping_rules.txt`

Written by the two tools at 2026-12-06 01:05 CET, on this step's tree over `83d4637`, by the three commands its header
names. Every figure below is quoted from it.

**(1) The LLR holds.** 64 logs and 36012 blocks, and every printed LLR is recomputed to its two decimals. No log fails
to hold. 46 logs are `{0, 5}`. Accept (1)'s "45 at the study's `e3846e4`" is one short: `S272_sprt.log` (716 games,
committed in `e7375f5`) was in the tree at `e3846e4`, and the study's scratch list left it out. One printed percentage
disagrees at one decimal: S131's first block, [1, 4, 3, 2, 0], printed -3.0 % and recomputed -3.0579 %, with its LLR,
-0.09, holding. From the output alone that fits a small regularization of empty bins in fastchess's percentage.
fastchess's source was not read (DEC-104), so the cause is inferred, not shown.

**(2) The replay reproduces section 1.** Games saved against today: 201652 at 12000 (95.6 h, 36.2 %), 142678 at 16000
(67.6 h, 25.6 %), 101766 at 20000 (48.2 h, 18.3 %). S124's mop-up (part A) turns H0 to H1 at 12000 and 16000, and S238
does too at 16000. These are section 1's figures exactly. Totals are 557346 games and 264.1 h over 46 runs, against
the study's 556630 over 45. The difference is S272's 716 games, decided H1 at 716 under every rule, so no cut figure
moves. At 20000, S130 is censored: its log ends at 16784 still inside the bounds. The cap read by sign changes no
decided verdict and saves nothing. It decides the four capped runs (S022 v2 H1, S112 H1, S114 v2 H0, S236 v2 H1) and
leaves S130 censored. The 2-SPRT is censored on 45 of 46 runs: each log stopped (at Wald's verdict, at the cap, or at
S130's stop) before either of its statistics reached A. Only S238 decides, H0 at 32574. Its replayed hours are a lower
bound equal to today's.

**(3) The simulation.** At a true effect e it draws pairs from the maximum-likelihood pentanomial with nElo exactly e
given the A/A's counts, the GSPRT's own constrained fit. Its 4000 to 20000 paths per truth are shared by every rule.
Today's rule reads P(H1) 0.0434 +/- 0.0014 at 0 and 0.7849 +/- 0.0029 at +5. Section 1's Brownian estimate read 0.031
and 0.792. +5 agrees within the study's error (2000 paths, about +/-0.009). At 0, the study's own two runs read 0.031
and 0.035 (about +/-0.004 each), and this simulation is 0.008 to 0.012 higher. The study's model checks every 100
games where this one checks every pair, and is Brownian where this one draws pentanomial pairs. Its scratch is not in
the tree, so which of those differences causes it is not established (the fast check's estimate, added later, is under
*After the fast check* below). Of the other columns at 0 that section 1 shares,
two agree within its error (cap by sign 0.088 against 0.0865 +/- 0.0020; the cut at 12000, 0.214 against 0.2172 +/-
0.0029). One differs the other way (the cut at 20000, 0.170 against 0.1557 +/- 0.0026). What is shown is that the
simulation's own Wald test without a cap reproduces DEC-143. Expected games 25701 +/- 132 at 0 against 25591 (+0.4 %,
0.8 errors) and 42290 +/- 244 at 2.5 against 41861 (+1.0 %, 1.8 errors); P(H1) 0.0522 +/- 0.0016 against 0.05 (1.4
errors) and 0.9502 +/- 0.0015 against 0.95 (0.1 errors). All four are within two errors and two are within one. A +1 %
excess at the midpoint, if real, has a known cause: Wald's formula neglects the overshoot past the bounds. Section 1's
coarse model read 6 % over there. No uncapped path reached the 1000000-pair safety limit. The screen's largest error
over every exact evaluation is 0.154 of its envelope at the named truths and 0.418 over every grid point, against a
guard of 0.80.

**(4) Under the prior.** The 49 `{0, 5}` rows fit form B as w 0.654 at N(1.38, 5.90^2) and 0.346 at N(41.4, 41.1^2),
log-likelihood -216.7. They fit form A as 0.721 at 0 and 0.279 at 39.4, log-likelihood -296.3. Form B puts 0.32 of its
mass below 0, 0.22 in [0, 5) and 0.46 at 5 or more.

As a check against the record: today's rule's expected games is 12680 under form B and 16817 under form A. The 46
replayed `{0, 5}` runs averaged 12116 (557346 / 46): +4.7 % under form B, +39 % under form A.

Expected true nElo shipped per machine-hour at 2110 games an hour, form B / form A, with the paired difference from
today's rule in brackets (errors at most 0.005):

| rule | form B | form A |
|---|---|---|
| today | 2.859 | 1.379 |
| cap by sign | 2.880 (+0.021) | 1.379 (0) |
| cut at 12000 | 4.809 (+1.950) | 2.677 (+1.298) |
| cut at 16000 | 4.106 (+1.246) | 2.168 (+0.789) |
| cut at 20000 | 3.688 (+0.829) | 1.879 (+0.499) |
| 2-SPRT | 2.227 (-0.633) | 1.097 (-0.282) |

The figure scores a shipped zero as costing nothing. Under form A every rule ships the same 10.99 nElo per candidate
and only the games differ. That is why the second branch needs choice (a)'s bar, and why this step does not read it.

**(5) Read by section 1's criterion, first branch: the zero is recorded.** Each candidate fails (i), each with a
paired difference many errors from zero: P(H1) at 0 against today's on the same paths reads cap_sign +0.0431 +/-
0.0014, cut12000 +0.1739 +/- 0.0028, cut16000 +0.1376 +/- 0.0025, cut20000 +0.1123 +/- 0.0023, two_sprt +0.0089 +/-
0.0014. On (ii), 12000 (36.2 %) and 16000 (25.6 %) pass. 20000 saves at most 18.3 % (S130 censored, so a bound) and
fails. cap_sign saves nothing and fails. two_sprt's lower bound equals today's hours and fails. No rule clears both
conditions, so no rule goes to the owner by the first branch. The second branch waits on choice (a). Its frontier is
printed as the reading's last table, marked unread, and was not read.

**(6)** No rule clears (5), so no owner's question is made from it.

## After the fast check, 2026-12-06 02:27 CET -- added beside the reading

The coordinator's fast check (its report is in the coordinator's hand-back folder) found the reading sound and the
tests short: 17 of its 33 single-line mutants survived, 13 of them moving printed figures. The tests now pin those
lines (the stamp has the counts), the prior's assembly and the frontier's flags moved out of `reading()` into
helpers the tests reach, and the reading regenerated byte for byte after that move. One figure above changed: (4)'s
bracket read "errors 0.002 to 0.005", and the cap by sign's paired errors are 0.0002 under form B and 0 under form A,
so it reads "at most 0.005".

**Today's P(H1) at 0, 0.0434 against the study's 0.031: the fast check's estimate of the cause, not established.**
The fast check ran its own Brownian model on the study's stated drift and variance, capped at 20000 pairs: P(H1) at 0
reads 0.0373 +/- 0.0009 checked every 50 pairs (40000 paths; the study's 100-game steps) and 0.0404 +/- 0.0022
checked every 5 (8000 paths). On that estimate the study's 0.031 is about 1.6 of its own errors (2000 paths, about
+/-0.004) below its model's value, checking more often lifts the figure toward the per-pair rate, and the exact LLR's
own uncapped excess (this simulation's Wald without a cap, 0.0522 +/- 0.0016 against 0.05) covers the rest. The model
is the fast check's and is not in the tree; this step did not rerun it.

**Choice (a), what the first branch's figures already imply -- beside its text above, which is unchanged.** Every
candidate's P(H1) at a true zero is above 0.05: cap by sign 0.0865, the cuts 0.1557 to 0.2172, and the lowest, the
2-SPRT, 0.0522 +/- 0.0016. So at the bar the step recommends, 0.05, the second branch reads zero as well, and only a
bar above the 5 % the `{0, 5}` test promises would let a rule through. The bar is the owner's. Choosing one above
0.05 after seeing these figures is the bias option A was written to avoid. The question is restated whole for the
owner, in DEC-265's form, through the coordinator.

**After the second fast check, 2026-12-06 03:29 CET.** It found the v2 tests fit and three fresh survivors in the
helpers v2 added, each moving a printed figure: a component's variance read as its sd in form B's density, the
first component's spread taken from the second in its mass, the second's lower reach taken from the first's spread
in the mesh. New cases pin each with unequal spreads; the same class (a component's parameter where the other's is
due, each side of each reach, w against 1 - w, the mesh each list runs over) was swept through the helpers line by
line, and X31, which moved only the screen's self-check lines, is now killed by a case that recomputes that check.
No tool's code changed, so the reading stands as regenerated.
