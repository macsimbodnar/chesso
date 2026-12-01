id:         S369
goal:       the engine wins the elementary won endings when nobody adjudicates
accepts:    written in full by the step's implementer, whose file replaces this one at landing: mop-up turned on at S124's own fitted weights and nothing else; a direct guard test in the fast suite, red on `97d86ff` and green with it, with its mutant; every golden it moves re-derived by its script; conversion measured with and without it by S124's P1 instrument and at the corpus's 100000 nodes a move; both gated builds green and a new `Bench:`; one non-regression SPRT, `{-5, 0}` nElo at 8+0.08, pre-registered under DEC-143
touches:    src/evaluation.cpp, tests/, adocs/data/, adocs/specs.md, MANUAL.md, DEV_MANUAL.md
excludes:   tablebase probing (S129); the harness's and `datagen`'s adjudication; the refit and the corpus (S126); S124's endgame scale cells
decisions:  DEC-381, DEC-365, DEC-350, DEC-084, DEC-142, DEC-143, DEC-171
closes:
blocks:     S126
paused_by:
author:     the coordinator; implemented by an Opus 5.5 subagent in `../chesso-s369`, briefed 2026-12-01
done:

## Why

DEC-381, 2026-12-01. S126's phase 5 found that at 100000 nodes a move, with no adjudication, the engine draws
positions a tablebase calls won inside the fifty-move rule: rook against bare king in 1450 of 4835 games at
`7fe9f89` and 104 of 379 at HEAD (`adocs/data/S126_phase5_games.txt`). Those draws are in the corpus the refit trains
on. Created in `plan_current/` as S126's blocker (AGENTS.md, "Discovered mid-step"): S126 is paused by it.
