id:         S391
goal:       what phase one cost and bought is written in one document whose every figure a script re-derives from the ledger, `git log`, the step files and the readings, so no figure in it is typed
accepts:    (1) `adocs/phase_one_record.md`, its figures printed by `adocs/data/S391_phase_record.py` (standard-library Python, reading `tools/ledger.py`'s output, `git log`, `adocs/plan_done/` and the reading files it names) and pasted whole, the script's command and commit at the file's head; (2) what it holds, at least: the span, from the first commit of the `achesso` branch to S388's frozen commit, and the steps done in it; every SPRT verdict by class and outcome with its hours and games, from the ledger, and the H1s' summed point estimates with DEC-063's stopping bias stated beside them; the machine-hours the record holds outside the ledger (gauntlets, drift points, fits, corpora, mutation passes), each from the file that states it and the rest marked unrecorded, never estimated; the strength readings in order -- S240's five-anchor mean, S267's reading, S152's claim, DEC-389's certain reading, S389's on an H1 -- and the drift series against `1680439`, each with its interval and a sentence on what makes two of them comparable or not; the forecasts the plan made against what was measured (the 2026-10-08 cost of roughly 250 to 320 machine-hours, as `git show 19bc864:adocs/plan.md` quotes it under "What this costs", and the published Elo figures CLAUDE.md's rule 7 names) and the negative results kept as zero; and what was carried and dropped, as DEC-394 records it; (3) the script's self-test on a planted ledger and a planted log, run in the step; re-run at S392's release commit, its output equal to the file's figures; (4) no chess judgement and no figure without its source beside it
touches:    adocs/phase_one_record.md (new), adocs/data/S391_phase_record.py (new), adocs/plan_todo/S391_phase_one_record.md, DEV_MANUAL.md (a pointer)
excludes:   any new measurement or match; a figure re-read from a run rather than from its record; anything of the network
decisions:  DEC-063, DEC-136, DEC-142, DEC-220, DEC-384, DEC-389, DEC-394
closes:
paused_by:
author:
done:

## Why

DEC-384 closes phase one "in a reasonable manner", and the branch exists to answer what AI-driven development can
build (CLAUDE.md). That answer is the record: what was tried, what it cost in machine-hours, what it bought, and how
often a confident prediction came out the other way. DEC-136's lesson is in its form: a hand-typed figure beside a
generated one goes stale with nothing to say so, so every figure here comes from a script.

## Order and price

After S390, before S392; written while S389 plays on an H1 and completed with its reading. Agent work only.
