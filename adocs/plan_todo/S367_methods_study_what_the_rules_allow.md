id:         S367
goal:       the owner has a ranked, costed list of improvements to the methods the project measures, tunes and tests with, each checked against the repository's rules and each with the measurement that would prove it
accepts:    (1) a document under `adocs/` that, for every method in use -- the SPRT regime and its bounds, the time controls and the 32+0.32 estimate, the opening book, adjudication, concurrency, the drift series and the rating gauntlet, the evaluation tuner with its corpus, labels, optimiser and stops, the data generator's settings, the SPSA lane, the speed measurements, the mutation checks and the two gates -- says what the project does (traced to the script), what the published state of the art does differently (each source cited: a paper, the wiki, a testing framework's documentation), and what the difference is worth here in machine-hours or in trust, as an estimate labelled as one; (2) every proposal is checked against each rule it could touch and says so: nothing copied from another engine, no code, tables, constants or data (DEC-016, DEC-104, DEC-221); published figures decide what to try and never what to conclude (DEC-019); DEC-143's A/A after any harness change; no dependency without the owner (DEPS); a proposal that breaks a rule is listed as refused with the rule, not proposed; (3) each proposal states the experiment that would decide it on this machine, its price from the ledger's class means, and what would be read to accept or reject it; nothing is adopted by argument; (4) the parts of the tooling the audit of 2026-12-01 did not read (`tools/feature_audit.cpp`, `tools/tuner_trace.hpp`, `tools/tuner_groups.hpp`, `tools/tuner_optimiser.hpp`, `tools/datagen.cpp`, the corpus tools, `tools/margin_census.cpp`, `tools/make_book.cpp`) are read for method, not for defects, and a defect met on the way is reported as a finding for the coordinator; (5) the ranked list is put to the owner in DEC-265's form, at most seven items, each with what it changes, costs, risks and leaves unmeasured; no step is created by this step
touches:    adocs/ (one document), the step file
excludes:   any code; any run on the machine; the network and anything of S029's lane (DEC-378); parallel search; phase two; adopting any proposal
decisions:  DEC-143, DEC-019, DEC-016, DEC-104, DEC-221, DEC-265, DEC-378, DEC-171
closes:
blocks:
paused_by:
author:
done:

## Why

The owner asked on 2026-12-01 for an adversarial review of the tools and methods and, where there are improvements,
a plan to implement them within the repository's rules. The audit of that day
(`adocs/audit/2026-12-01_tools_methods.md`) answered the first half: twelve findings, all of one kind, a guard
narrower than its comment, and no recorded verdict shown wrong. It proposed no change of method and left the
tuner's and the generator's internals unread. This step is the second half: not what is broken, but what could be
better, priced and tested against the rules before anything is planned. Agent-only, documents; web reading is
allowed and names neither the project nor its owner in any request.
