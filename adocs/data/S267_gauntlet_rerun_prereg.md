# S267 gauntlet, second run: written 2026-12-01 before its first game

Untracked because DEC-369 (7) allows no commit and S349's check allows no tracked edit
until the last of the three runs ends. It enters the record with the step's closing commit.
Its sha256 is in RUNNING.md and it was shown to the owner in the session at about 06:15.

## What happened to the first run

OUT `.tuning/s267_gauntlet_20261201_025232`, 02:52:32 to 06:04, 4676 games, HEAD `81db9a3`.
`rating.sh`: `FORFEIT-RATE-EXCEEDED: Stash v21.0`, `RATING-RUN-INVALID`. Abort rule (2):
**void, nothing read**, and it is never read under any later rule. It is archived with the
record.

- Stash v21.0: 9 time forfeits in 668 games, 1.35 %, limit 1.0 % (DEC-075).
- Every other anchor 0 of 668; chesso 0 of 4676. No crash, disconnect, stall, illegal move.
- All nine: Stash's own last comment is `0.00/<depth>` with depth 79 to 255, the move took
  0.37 to 5.93 s; overruns 10 to 3008 ms. DEC-076's hang, not a thin overhead.
  Rounds 690, 718, 1684, 1915, 1964, 2034, 2090, 2181, 2188; starts 03:49 to 05:51.
  Seven of the nine fell after 05:09, when no agent of this session was running.
- History at 10+0.2, concurrency 12, same binary: S088 3/668, S240 run 1 5/668, S240 3/668.
  Pooled with tonight 20/2672 = 0.75 %.
- A rerun voids again with probability 24 % at the pooled rate (Poisson 5.0, 7 or more) and
  79 % at tonight's rate (Poisson 9.0).

## The second run

Same stage (`S267_reading.sh gauntlet`), same pins, same seven anchors, same 1.0 % limit,
from zero, after the drift point; the 32+0.32 run follows it. Nothing in the harness moves.

## Proposed DEC-370 (the coordinator, on the owner's delegation; the owner may rule otherwise
## any time before the reading is taken, and A below is then what stands)

Fixed before a game of the second run, blind to any R (rating.sh exits before the anchor
sweep on INVALID, so no solve of the first run exists):

1. Stash v21.0 within 1.0 %, no other breach: the reading is the pre-registered one, seven
   anchors, R and h as DEC-369 has them.
2. `rating.sh` voids on the forfeit rate, **Stash v21.0 is the only engine over 1.0 %**, and
   no other clause of the abort rule fires (no crash, disconnect, stall, illegal move, banner
   mismatch, other load, stop): the reading is taken over the **six other anchors**.
   Stash v21.0's 668 games are removed from the PGN, the anchor sweep is solved by hand in
   `adocs/data/S088_solve.sh`'s form (DEC-076 (4)'s precedent), R is the mean of the six
   solves and h = t(0.975, 5) * s / sqrt(6). The record says six anchors wherever R appears,
   lists every forfeit with Stash's last reported score, depth and move time, and states that
   R over six is not the seven-anchor quantity (one anchor's residual is absent; h is about
   13 % wider at equal s).
3. Any other breach: void, restart from zero, as pre-registered.
4. The outcomes (a), (b), (c) of DEC-366 (3) are read from R and h as (1) or (2) gives them.
5. Why this and not a higher limit: a higher limit lets the hang's free points into R (each
   hang turns a game Stash scores 0.00 into a loss); leaving the anchor out lets none in. Why
   not drop Stash v21.0 from the set outright: the seven-anchor reading is kept whenever it
   is valid. DEC-075 refused dropping Stash on the ground that load was the cause; DEC-076
   then found the cause is the anchor's own hang at any concurrency.
6. The owner's alternatives: A, rerun unchanged with no fallback (a second void means a third
   run); C, also read the first run under (2), which would break its pre-registration and is
   not proposed.
