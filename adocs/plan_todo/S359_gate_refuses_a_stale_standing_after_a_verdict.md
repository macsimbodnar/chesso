id:         S359
goal:       `tools/gate.sh` refuses the commit after a verdict until `plan.md`'s standing and cost sections are stamped at the ledger that verdict moved
accepts:    (1) `tools/ledger.py --rev <commit>` prints the ledger as at that commit, reading `git log` from it and `adocs/data/ledger_seed.tsv` and `tools/ledger_overrides.tsv` as they stand there, and at HEAD prints byte for byte what the plain run prints; `tests/test_ledger.py` holds both; (2) "Where chesso stands" and "What this costs" each carry one stamp, "from the ledger at <n> rows, the last <run> (`<sha>`)", and a malformed or missing stamp is refused by name; (3) a fourth gate rule, beside DEC-140's, DEC-220's and DEC-235's, runs `ledger.py --rev` at the parent -- `HEAD` under `--message`, `<ref>^` under `tools/gate.sh <ref>` -- and refuses when either stamp names fewer rows than that ledger prints or when the table and figures paragraph under "The ledger" differ from its output; the commit that records a verdict passes; (4) the rule binds from a fixed commit on, in DEC-140's form, and `tools/gate.sh <ref>` on a commit before it is not refused for want of a stamp; (5) `tests/test_gate_script.sh` links `python3` into its stub `PATH` and copies the ledger, the seed and the overrides into its sandbox, with six cases each red on the gate as it stands: a stamp one row behind (refused, naming the section), the recording commit (passes), a matching stamp (passes), a hand-edited ledger row (refused), a commit before the start (passes), `<ref>` mode against a HEAD with more rows (judged at `<ref>^`); (6) `DEV_MANUAL.md`'s gate section says what the rule covers -- the figures the ledger moves -- and what it does not: a gauntlet, a drift point, a 32+0.32 reading, an Open-order decision, a step file's price, and a stamp bumped without a re-derivation; both gated builds green
touches:    tools/gate.sh, tools/ledger.py, tests/test_gate_script.sh, tests/test_ledger.py, adocs/plan.md (the two stamps), DEV_MANUAL.md
excludes:   any change to the ledger's rows or to what a verdict commit carries (DEC-220); the readings no ledger row records, which stay with the step that takes them and with the fast check; S350's own fix, which this step is written after
decisions:  DEC-136, DEC-140, DEC-220, DEC-235, DEC-375, DEC-171
closes:
blocks:
paused_by:
author:
done:

## Why

S346's accept (4), 2026-12-01. `2026-09-04_plan_review-F03` and `-F04` and `2026-12-01_plan_adversarial-F10` are one
class: a figure in `plan.md` derived by hand from a generated one, with nothing that fails when the generated one
moves. DEC-136 says the standing and the cost are re-derived in the completing commit of every step that lands a
verdict; nothing checked it, and the cost section stood unmoved through 23 verdicts. S346's fast check found the
first form of this proposal unworkable against the tools as they are, and the four constraints it named are
written into the accepts: the ledger at a revision, a start point, the rule's stated reach, and the test's sandbox.
Filler under DEC-171. It lands after S350, which fixes the gate's own `<ref>` mode.
