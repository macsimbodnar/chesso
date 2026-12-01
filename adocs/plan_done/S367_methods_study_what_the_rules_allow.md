id:         S367
goal:       the owner has a ranked, costed list of improvements to the methods the project measures, tunes and tests with, each checked against the repository's rules and each with the measurement that would prove it
accepts:    (1) a document under `adocs/` that, for every method in use -- the SPRT regime and its bounds, the time controls and the 32+0.32 estimate, the opening book, adjudication, concurrency, the drift series and the rating gauntlet, the evaluation tuner with its corpus, labels, optimiser and stops, the data generator's settings, the SPSA lane, the speed measurements, the mutation checks and the two gates -- says what the project does (traced to the script), what the published state of the art does differently (each source cited: a paper, the wiki, a testing framework's documentation), and what the difference is worth here in machine-hours or in trust, as an estimate labelled as one; (2) every proposal is checked against each rule it could touch and says so: nothing copied from another engine, no code, tables, constants or data (DEC-016, DEC-104, DEC-221); published figures decide what to try and never what to conclude (DEC-019); DEC-143's A/A after any harness change; no dependency without the owner (DEPS); a proposal that breaks a rule is listed as refused with the rule, not proposed; (3) each proposal states the experiment that would decide it on this machine, its price from the ledger's class means, and what would be read to accept or reject it; nothing is adopted by argument; (4) the parts of the tooling the audit of 2026-12-01 did not read (`tools/feature_audit.cpp`, `tools/tuner_trace.hpp`, `tools/tuner_groups.hpp`, `tools/tuner_optimiser.hpp`, `tools/datagen.cpp`, the corpus tools, `tools/margin_census.cpp`, `tools/make_book.cpp`) are read for method, not for defects, and a defect met on the way is reported as a finding for the coordinator; (5) the ranked list is put to the owner in DEC-265's form, at most seven items, each with what it changes, costs, risks and leaves unmeasured; no step is created by this step
touches:    adocs/ (one document), the step file
excludes:   any code; any run on the machine; the network and anything of S029's lane (DEC-378); parallel search; phase two; adopting any proposal
decisions:  DEC-143, DEC-019, DEC-016, DEC-104, DEC-221, DEC-265, DEC-378, DEC-171
closes:
blocks:
paused_by:
author:     Opus 5.5 subagent, briefed by the coordinator, 2026-12-01
done:       2026-12-01 -- accepts (1)-(5) hold, the step completes at landing. (1) `adocs/methods_study.md` sections 1 to 13: every method named, traced to its script and symbol, the state of the art with sources L1 to L40 (section 19) and what could not be sourced (section 20), the worth here labelled record, arithmetic or estimate; (2) each section's rule check, eight refusals in section 16; (3) each section's experiment with its price from the ledger's class means and its accept and reject reading; (4) section 14, the unread tools read for method, two defects in section 18; (5) section 15, seven proposals in DEC-265's form, each saying which part is whose (1 and 2 the coordinator's, 7 the owner's, 3 to 6 split), fifteen ideas considered and not ranked in section 17; no step created, nothing adopted. `tools/plan_prose_check.py --citations` flags nothing on either file; `DEV_MANUAL.md` and `MANUAL.md` checked, no change by this step (one stale `DEV_MANUAL.md` sentence reported, section 18); nothing built, played, fitted or generated; readers of a few seconds under `nice -n 19` only; the fast check's one medium and six lows fixed in place (the section below)

## Why

The owner asked on 2026-12-01 for an adversarial review of the tools and methods and, where there are improvements,
a plan to implement them within the repository's rules. The audit of that day
(`adocs/audit/2026-12-01_tools_methods.md`) answered the first half: twelve findings, all of one kind, a guard
narrower than its comment, and no recorded verdict shown wrong. It proposed no change of method and left the
tuner's and the generator's internals unread. This step is the second half: not what is broken, but what could be
better, priced and tested against the rules before anything is planned. Agent-only, documents; web reading is
allowed and names neither the project nor its owner in any request.

## 2026-12-01: the study (the implementer)

Documents only. Nothing was built, played, fitted or generated, and the machine was not used beyond single-threaded
readers of a few seconds under `nice -n 19`. Nothing here is a chess judgement.

**What was read.** `AGENTS.md` and `CLAUDE.md`; `adocs/status.md`'s top sections, `adocs/plan.md` whole,
`adocs/testing_strategy.md`, `adocs/eval_tuning_strategy.md`, `DEV_MANUAL.md`'s sections on the match harness, the
rating run, SPSA and the tuner and datagen, `TOOLCHAIN.md`'s headings; decisions by id (DEC-002, -016, -019, -048,
-050, -059, -063, -082, -084, -104, -105, -143, -155, -170, -190, -195, -196, -202, -211, -216, -220, -221, -222,
-235, -258, -259, -265, -266, -286, -299, -305, -344, -345, -349, -362, -363, -366 to -378); S347's and S267's
records, `adocs/data/S347_machine_hours.txt`; the audit of the day; the committed `{0, 5}` SPRT logs (their printed
LLR and pentanomial lines only); and, for method, the tools the audit did not read (section 14 of the study).

**How the figures were taken.** Seven readers in the coordinator's scratch, `.tuning/coord/S367/`, untracked:
`ledger_stats.py` (the ledger table by outcome and bounds), `llr_paths.py` and `cut_replay.py` (the printed LLR at a
cut, over 45 logs), `cut_sim.py`, `cut_sim2.py` and `wald_nocap.py` (a Brownian approximation of the `{0, 5}` test;
without a cap it gives 25613 games on the lower bound against DEC-143's 25591 and 44526 at the midpoint against
41861, 6 % over), `re_mean.py` (S267's six solves). A first simulation of the 2-SPRT with
uncalibrated thresholds was discarded and is not quoted.

**The literature.** Two lookups, by fresh subagents briefed to search for methods only and to name neither the
project nor its owner nor this machine in any request; their reports were read and every claim the study keeps is
cited in its section 19. What they could not find is section 20. Two claims of the first draft were dropped on their
reports: that fastchess adjudicates by tablebase, and Whitehead's triangular test, neither confirmed.

**What the study found that the coordinator may want first.** S126's two open stops are method questions the
literature answers (proposals 1 and 5); DEC-170 named S126 as the point that reopens a ridge. DEC-368's trigger, an
interval clear of zero, would not have fired on S099's own estimate, the case it cites (section 2, section 18). The
40000-game cap costs power at the upper bound, about 0.79 against the promised 0.95 by the estimate (section 1).

## 2026-12-01: the fast check, and what changed (the implementer)

The coordinator's fast check reproduced the five load-bearing figures (the 70 %, the 12000-game replay and its one
flipped verdict, the 21 % and the 79 %, the anchors' I-squared and between-anchor sd), found every attribution of a
part to the coordinator or the owner matching its decision, and checked 16 of the 40 sources, none fabricated. It
asked for one medium and six lows, each verified here before it was fixed; documents only, nothing run but
`wald_nocap.py`, a few seconds under `nice -n 19`.

1. **Medium: proposal 4 broke the rating procedure.** Ten anchors at 468 games each would put near-mark solves at
   about +/-27 to +/-33, partly outside the +/-30 per solve that S087's accepts require (the specification DEC-067
   records as the owner's); DEC-072 measured 668 a pairing as the floor that meets it, and S152 `excludes:` changing
   the procedure. Section 7 and proposal 4 now name the floor and the exclusion; the recommendation is more anchors at
   668 (up to 6680 games, about 1 h 22 m more at 10+0.2 and 3 to 12 h at the second control, from S267's measured 1470
   an hour and S152's own estimates), each admitted on its probe's solve before S152 so that S152 is not the test of
   its own design; fewer games a pairing is listed as an owner's question, not recommended.
2. **Low: a crude SPRT-under-prior model exists.** The 2015 post in L8 models the SPRT under a two-class prior;
   sections 1 and 20 say what it does and does not cover.
3. **Low: two experiments could not reject.** Proposal 2 now rejects the queue below 9 busy hours on nights it held two
   ready runs; proposal 6 is called arithmetic, with one check that can fail (a printed interval wider than +/-12.3).
4. **Low: proposal 5's criterion had no noise bar.** It now reads each kept term against a one-sided Bonferroni bar
   for the number of terms (z 2.33, 2.58, 2.81 for 5, 10, 20) and the fixed set against the fresh one over all terms.
5. **Low: the no-cap figures came from no saved script.** `wald_nocap.py` is saved beside the others and its output,
   25613 and 44526, replaces 25821 and 43494.
6. **Low: two sources carried more than they say.** Pohl's band is narrowed to his advice among unbalanced sets, and
   the trigger to re-take S219's comparison is labelled this study's own (55 %); L38 is cited only for its warning that
   tuned values are time-sensitive.
7. **Low: DEC-265's form and the count.** The as-is options of proposals 2 to 6 carry costs, risks and what stays
   unmeasured; the summary, the table and this stamp say per proposal which part is whose.
8. **Low: S365's scope.** Section 18 now says S365's `excludes:` already has `datagen`'s, `margin_census`'s and
   `feature_audit`'s option parsing read and reported, and adds `margin_census` falling back to the vector's K when
   `--k` reads as 0.
