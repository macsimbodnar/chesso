id:         S360
goal:       the network's agent lane has its steps: each building step of the proposal's section 6 is a step file with testable accepts, in order, and S029's file says what DEC-377 made of it
accepts:    (1) one step file under `adocs/plan_todo/` for each building step of `adocs/past_the_mark_proposal.md` section 6 up to "Net 0's run stated", each with a goal, testable accepts, touches, excludes and the decisions it rests on, and none that has an agent run a network training (DEC-015 as amended by DEC-041; DEC-377 (1)); (2) the steps that do not depend on the trainer's dependency (C4, still asked: DEC-377 (6)) are marked so and ordered first, and the ones that do say exactly what waits on the owner's answer; (3) every choice the lane meets that is the owner's is restated whole in DEC-265's form in the step that meets it: C4 the trainer, C6n the generation's node budget, and any other the proposal's section 7 leaves open, with the coordinator's recommendation; (4) the COPYING rule is written into each step it touches: the network's architecture, its feature set, its quantisation and its training data are this project's own, from published descriptions and the project's own self-play, nothing taken from another engine's code, tables, weights or data (DEC-016, DEC-104, DEC-221), and the completion stamp of each step says so; (5) each step that will be measured says how: bit-exactness tests against a reference implementation in the tuner's style, `make_move`'s accumulator hook under INV-4's rule, the SPRT a shipped net owes and its pre-registration's form; (6) S029's step file gains a dated amendment for DEC-377, no accepts line rewritten; (7) `tools/plan_prose_check.py` flags nothing new; the Open entries proposed for `plan.md` are handed to the coordinator, not written
touches:    adocs/plan_todo/
excludes:   any code, any data generation, any training; choosing the trainer or the node budget; opening phase two; any change to S126, S152 or S127
decisions:  DEC-377, DEC-372, DEC-015, DEC-041, DEC-016, DEC-104, DEC-221, DEC-265, DEC-179, DEC-054, DEC-002
closes:
blocks:
paused_by:
author:
done:

## Why

DEC-377, 2026-12-01: the owner opened the network's agent lane. The proposal (S343) prices the lane and orders it,
and it is a proposal: an implementer is briefed from a step file. This step turns the proposal's section 6 into
step files, agent-only work beside S126's and S152's runs, so the first building step can start from a brief that
carries its tests, its copying rule and the questions that are still the owner's. Documents only.
