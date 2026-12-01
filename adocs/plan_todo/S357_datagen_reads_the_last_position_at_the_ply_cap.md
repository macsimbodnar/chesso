id:         S357
goal:       a game `datagen` stops at its ply cap has its last position read, so a mate or a stalemate on the last allowed ply is scored as what it is and not as the cap's draw
accepts:    (1) a failing test first, seen red: a game stopped by `--max-plies` on a position with no legal move records the result the rules give, where at `81db9a3` the loop plays its last move and stops, `terminal_result()` never reads that position, and the game is scored 0.5; the position comes from the engine's own generator, never from a hand-tracked board; (2) the recorded corpora are counted for it by a script under `adocs/data/`: the games that ended at the cap are the upper bound on the affected (S122's regenerated corpus: 397 of 150000), and the step file says what the corpora cannot show; (3) for a fixed seed and a run in which no game reaches the cap, `datagen`'s output is byte-identical before and after, shown by `sha256sum`; (4) `DEV_MANUAL.md` follows; both gated builds green; no `src/` change, `No functional change`
touches:    tools/datagen.cpp, tools/datagen_rules.hpp, tests/test_datagen.cpp, adocs/data/, DEV_MANUAL.md
excludes:   the cap's value; the resignation and draw adjudication rules; regenerating any corpus; the engine
decisions:  DEC-171, DEC-349, DEC-371
closes:
blocks:
paused_by:
author:
done:

## Why

Found by S352's implementer, 2026-12-01, out of that step's scope. S352 puts the rules in their order (no legal
move before the fifty-move clock); this is the neighbouring hole: the last position of a capped game is never
asked whether it is over. Filler under DEC-171: `datagen` is not reachable in play or on the UCI surface. S126's
corpus treats the 397 cap-drawn games as DEC-371 (8) and its amendments say, so the refit does not wait on this step.
