id:         S373
goal:       the SPRT's stopping rule is priced on the project's own record -- hours from the committed logs' printed LLR, error rates from a simulation of the latest A/A -- and a rule that wins is put to the owner with its numbers; nothing changes before the owner rules
accepts:    (1) `tools/sprt_replay.py`, standard-library Python, reads the 20-game pentanomial blocks every committed `adocs/data/S*_sprt.log` prints, recomputes the GSPRT LLR in normalized Elo from Van den Bergh's published notes ([L9] in `adocs/methods_study.md` section 19) and holds it to the printed LLR on every block: agreement to the printed two decimals on every `{0, 5}` log (45 at the study's `e3846e4`, section 1), a log it cannot hold named with its first disagreeing block and never skipped; (2) the same tool applies each rule -- today's (the cap at 40000 games read as zero), the cap decided by the sign of the last LLR, cuts at 12000, 16000 and 20000 games by sign, and a 2-SPRT at `{0, 5}` with alpha = beta = 0.05 -- and prints games, hours at 2110 an hour and decisions, per rule and per run; its cuts reproduce section 1's replay (201652, 142678 and 101766 games saved at 12000, 16000 and 20000; S124's mop-up turning H0 to H1 at 12000 and 16000, S238 too at 16000) or the step states each difference and its cause; (3) `tools/sprt_sim.py`, standard-library Python, draws pentanomial pairs from the latest A/A (`adocs/data/S124_aa_20261112.txt`, Ptnml [33, 118, 192, 122, 35]) shifted by a true effect, states how it shifts them, and prints for each rule P(H1) and mean games at -2.5, 0, +2.5 and +5 nElo with its own simulation error; without a cap its Wald test gives expected games at 0 and at 2.5 nElo, and P(H1) at the two bounds, within that error of DEC-143's 25591 and 41861 and of 0.05 and 0.95, or the step states the difference and its cause (section 1's coarse model read 6 % over at the midpoint); (4) under a prior over true effects fitted to the `{0, 5}` rows' estimates and deconvolved by their errors, its form written in this file before any rule's figure under it is printed (choice (b)), the simulation prints each rule's expected summed true Elo shipped per machine-hour; (5) `adocs/data/S373_stopping_rules.txt`, written by the two tools, holds both tables, and this file reads it by section 1's criterion: a rule goes to the owner if its simulated P(H1) at 0 and at +5 nElo are no worse than today's rule's in the same simulation (section 1's Brownian estimate read 0.031 and 0.792) and its replayed hours are at least 20 % lower, or if it ships more simulated true Elo per hour at the false-accept rate of choice (a); if no rule clears either, the zero is recorded; (6) a rule that clears it goes to the coordinator as the owner's question in DEC-265's form: its numbers, its worst case and abort rule as DEC-143 asks them, what DEC-220's block must name for a run under it, and what DEC-143's list gives for the A/A (section 1: a rule computed outside fastchess on its printed pentanomial, stopping it by DEC-362's signal, changes no game; the coordinator rules); (7) tests labelled `fast` in `tests/CMakeLists.txt`: the LLR against hand-derived values on a fixture of a few blocks, each rule on fixture paths whose decision is known by construction, every golden named at its site with the script that re-derives it (DEC-142); `DEV_MANUAL.md`'s "Which bounds" names the two tools and the reading; `MANUAL.md` checked; both gated builds green and `./clang-format.sh --check` clean
touches:    tools/sprt_replay.py (new), tools/sprt_sim.py (new), tests/ (their test), tests/CMakeLists.txt, adocs/data/ (the reading), DEV_MANUAL.md
excludes:   anything of the network (DEC-378); adopting any rule -- `fastchess.sh`'s `sprt_args` and `SPRT_ROUNDS`, the 40000-game cap, the bounds, `tools/ledger.py`'s `classify` and DEC-220's block stay as they are until the owner rules (DEC-143, DEC-259); any game, match or SPRT; reading or copying the statistics source of fastchess, fishtest or OpenBench (DEC-104, DEC-221; the study, section 16 item 3); numpy or any numerical library (DEPS; section 16 item 5); a rule computed inside fastchess; phase two's narrower bounds, which proposal 3 leaves unmeasured; carrying a published reduction into a price (DEC-019)
decisions:  DEC-019, DEC-063, DEC-104, DEC-142, DEC-143, DEC-220, DEC-221, DEC-259, DEC-265, DEC-362
closes:     <!-- none: the methods study's proposal 3 (S367, `adocs/methods_study.md` sections 1 and 15), not an audit -->
blocks:
paused_by:
author:
done:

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
