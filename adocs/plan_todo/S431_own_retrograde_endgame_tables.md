id:         S431
goal:       three- and four-man endgame tables computed by the engine's own retrograde generator and probed in the search and at the root, in place of a Syzygy prober (S129's successor on route (A); the owner, DEC-417)
accepts:    (1) the generator is written from the published descriptions of retrograde analysis, named in the step in DEC-221's form, and from no tablebase generator's or prober's source; (2) every three- and four-man material table is generated, and its win-draw-loss and its distance metric (DTZ50 or DTM; the step states which and why) are checked against a Stockfish binary with tablebases as the oracle, on a fixed random sample of positions per table, with zero disagreements; (3) memory and generation time are measured and stated (at start-up, on demand, or both; the step says which); (4) win-draw-loss is probed in the search under a piece-count bound and the distance at the root, with a direct guard test and a mutant it kills (DEC-141's tier); (5) the rating list's view of engine-computed tables is recorded before the SPRT; (6) the SPRT runs with adjudication off, after DEC-143's 1000-game A/A for that harness change; (7) a zero is recorded as zero
touches:    src/, tests/, tools/, MANUAL.md, adocs/specs.md
excludes:   the five-man tables and any file format of the project's own; the Syzygy format; the hand-written bishop-and-knight term carried with S129, which this step would subsume and which is retired only by its own decision
decisions:  DEC-417, DEC-258, DEC-221, DEC-143, DEC-141, DEC-392
closes:
paused_by:
author:
done:

## Why

S129 was kept on the condition that an independent description of the Syzygy format exists (DEC-258); S345 found
none. The owner chose route (A) on 2026-12-10 (DEC-417): the engine computes its own tables. The text is the
proposed step at the end of `adocs/data/S345_tablebase_sources.md`, filed as written.

## Order and price

Phase three, carried by name (DEC-392 (2)); not started before phase one is closed. Unmeasured: the gain, the
start-up or first-probe time, and whether the rating list admits tables an engine computes itself.
