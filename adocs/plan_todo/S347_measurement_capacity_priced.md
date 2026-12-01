id:         S347
goal:       the owner can rule on measurement capacity from priced options, and every schedule on the plan is stated at the rate the record shows
accepts:    (1) the machine-hours actually used, by day, since 2026-10-08: the ledger's verdict hours from `git log`, and the hours the ledger does not hold -- lanes, datagen, fits, screens, A/As, readings -- totalled from their consoles' own start and end stamps where those survive, with what could not be recovered said; (2) a place the ledger or a file beside it records non-verdict machine runs from now on, proposed with its form, so the total can be audited; (3) the options for the owner in DEC-265's form, each priced: the workstation left on overnight or around the clock (what the record says it bought on the days it was on; power and noise are the owner's to weigh); rented cores (what `fastchess.sh` and `rating.sh` need to run elsewhere, DEC-143's A/A on any new machine, a price range from published rates fetched on the day with their date, and what a second machine does to DEC-195's regime and to the drift series); the MacBook for what it can carry (DEC-111's record); and keeping things as they are; (4) the plan's remaining order restated in calendar days at the observed rate and at 18 hours a day; (5) no option is taken: the ruling is the owner's
touches:    adocs/data/, adocs/plan.md, adocs/status.md
excludes:   buying, renting or configuring anything; any harness change; DEC-362's resume rule, which stands
decisions:  DEC-143, DEC-155, DEC-195, DEC-362, DEC-363, DEC-265, DEC-048, DEC-111
closes:     2026-12-01_plan_adversarial-F09
blocks:
paused_by:
author:
done:

## Why

`2026-12-01_plan_adversarial-F09`: the cost section assumes 18 machine-hours a day; the ledger shows 3.0 verdict
hours a day over the 36 days after the rewrite, then 18 days with no game. AGENTS.md and `specs.md` both call
measurement capacity the binding constraint on the plan, and no step, reserve entry or decision proposes adding
any. The coordinator put the short form of the question to the owner on 2026-12-01; this step prices it.

## Shape

One Opus subagent, agent-only, documents only; a web lookup of published rental rates is allowed and carries
nothing that identifies the project or its owner.
