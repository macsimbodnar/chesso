id:         S025
goal:       retry searching losing captures after the quiets, now that capture history exists
accepts:    fixed-depth time measured against the two-stage build on all three search_bench positions with the benchmark's own reported resolution recorded; the SPRT is run only if that timing is not worse, and a timing that is worse is itself the recorded verdict and completes the step -- no clause here requires a non-worse timing to complete
            (Folded in from the retired S059 by DEC-086: the gate is
            outcome-neutral in the shape S051 gave S020 and S030, because this
            step's own evidence predicts the timing may well be worse again.)
touches:    src/search.cpp move picker and staging, src/evaluation.cpp score_move
excludes:   attempting it before S023 and S024 exist, which is the whole reason it was set aside
decisions:  DEC-022, DEC-258, DEC-273, DEC-368
closes:
blocks:
paused_by:
done:

## Amended 2026-12-01, DEC-273 and DEC-368: reserve since S023's verdict 1 read H0

Written by S344 (`2026-12-01_plan_adversarial-F11`). No `accepts:` line is rewritten.

- **The condition.** Replaces the section below's "run only if S023 is kept": DEC-273 (2026-10-13) split S023 into
  two verdicts, the capture-history margins first and the ordering key in `score_move` second, and made this step
  conditional on verdict 2's H1. Verdict 1 read H0 on 2026-10-15 and was reverted (`0cdd39a`); verdict 2 never ran,
  and this step returned to the reserve, as the section below says it would. `plan.md`'s "Reserve and parked" lists
  it there with S265, returned on S023 verdict 1's H0.
- **The goal's premise.** "Now that capture history exists" does not hold: capture history is not in the tree.
  `excludes:` binds as written, and S023's half of it is not met.
- **No decision returns it**, and `plan.md` gives it no Open entry; S344 handed the coordinator the sentence that
  settles which of the two the plan's rule wants (an Open entry marked reserve, or the rule naming the exemption).
- **DEC-368** (2026-12-01), if it ever plays: should its SPRT read H0 or no verdict, the fixed 1000-pair estimate at
  32+0.32, Hash 64, is taken before the step closes, and an interval clear of zero on the positive side opens an
  SPRT there in S283's form. The timing gate in front of the SPRT is unchanged.

## Promoted 2026-10-08, DEC-258

In the main order directly after S023, and run only if S023 is kept. Its
timing gate stands: a timing worse than the two-stage build is itself the
recorded verdict. On S023's H0 or no verdict this step returns to the
reserve.

## Reserve, 2026-08-19, DEC-087

Demoted with S023, which its own `excludes:` names as the precondition. It
returns when S023 does.

## It was tried once and measured slower, three ways

Depth 13, three positions, against the two-stage build:

| where the exchange analysis happened | result |
|---|---|
| exact `see()` inside `score_move` | +17.6 % |
| `see_ge` inside `score_move` | +13 % |
| lazily, in the picker, on the move about to be searched | +3 % |

Nodes do fall where it fires -- midgame 2288701 to 1870912 -- but the calls
cost more than the ordering saves on this engine. See DEC-022.

## How to rebuild it, since the code is not in the tree

- an `ORDER_BAD_CAPTURE` band below zero, since history scores start at zero and
  only climb, so the sign of the best remaining score says the good captures
  have run out;
- `score_move()` keeps scoring every capture optimistically;
- a `demote_if_losing_capture(game, move, &score)` called from the picker after
  `pick_next_move`, looping while it returns true, so each capture is asked at
  most once and only if the search actually reaches it;
- `negamax` generates the quiets when the best remaining score goes negative,
  rather than when the captures run out.

## The trap

The first version guarded on `*score >= ORDER_CAPTURE`. A losing capture is
scored `ORDER_CAPTURE` plus a *negative* victim term, so a queen taking a pawn
sits at 999200 -- below `ORDER_CAPTURE` -- and the guard rejected exactly the
moves it existed to catch. It looked like it worked and changed nothing.
**Identical node counts exposed it; the timings did not.** Guard on `*score < 0`
for "already demoted" instead.

## What would make it pay

Anything that makes the exchange analysis rarer or cheaper. S023 orders captures
without SEE at all, which is the reason this step sits after it.
