id:         S383
goal:       `evaluate()`'s result on every board `load_FEN` accepts is either proved at compile time to fit `tt_entry_t::eval`'s int16 and to stay under the mate band, or bounded by a clamp at one named place, so that no constants the other asserts admit can store a clamped static score or hand the search one inside the mate band
accepts:    (1) a failing test first, the failure observed: a planted constant that passes every static_assert (the `QUEEN 2300` plant below, or one like it) and drives `evaluate()` past INT16_MAX on an accepted board; seen red today as the Debug assert in `src/transposition_table.cpp` `tt_eval_to_store`, and as that function's release clamp returning -32767 for -41424; (2) the step answers one question and states the measurement its answer rests on. Either (a) a compile-time proof: a static_assert, its argument written beside it, that the largest |evaluate()| on an accepted board fits int16 and stays under `MATE_MIN`. That largest value is material, stage one's positional integer, the stage-two clamp at `LAZY_EVAL_MARGIN`'s largest settable value (2000 in the tune build, the range `src/search_params.hpp` `LAZY_EVAL_MARGIN` declares) and tempo, together. As the bounds stand this reads 33933 at HEAD, over INT16_MAX, so (a) needs a tighter term (for instance a man's value and its table cell bounded together) and not the present terms asserted as they are. Or (b) a clamp at one named place, with a guard test on a board that reaches it, and the proof the choice needs: a clamp that cannot change any reachable score is proved behaviour-neutral by `chesso bench` and `tools/search_bench.py` (INV-6, `No functional change`); one that can change play is decided by SPRT; (3) the tune build's `LAZY_EVAL_MARGIN` range is covered by whichever form is chosen; (4) every consumer of the raw score is named in the step with what it does at the bound: the table's store (`tt_eval_to_store`), quiescence's stand pat, `corrected_static_eval`'s clamp, and the mate-band tests in `normalize_score` and `de_normalize_score`; (5) no test relaxed or deleted; both gated builds and the `fast` label green, the format check clean
touches:    src/evaluation.cpp or src/search.cpp or src/transposition_table.cpp (the one place chosen), src/data_structures.hpp (`tt_entry_t::eval`'s comment, which states the margin as a measurement), tests/, adocs/specs.md and DEV_MANUAL.md if a stated bound moves
excludes:   any retuning of piece values, or of any fitted constant, to make the range fit; widening `tt_entry_t` (it is 20 bytes by assert, three to a cache line); the packed-sum proofs, which are S368's and sound
closes:
paused_by:
author:
done:

## Why

Found by the second-pass review of S368 and S126's bounds, 2026-12-04, at HEAD `f243861`. No shipped or candidate
board reaches it; filler under DEC-171. It is named in the refit's SPRT pre-registration because the refit raises
stage one's bound and the queen's value, which both widen this range.

**What is wrong.** The pieces involved:
- `tt_entry_t::eval` is `int16_t` (`src/data_structures.hpp` `tt_entry_t`). The comment over the field defends the
  width by a measurement: "a maximum |evaluate()| of 22945 over 66430 accepted generated placements". No static_assert covers
  it.
- `src/transposition_table.cpp` `tt_eval_to_store` asserts the value in range on entry and clamps it to int16 in its
  return.
- `src/search.cpp` `MATE_MIN` is 48000. `normalize_score` and `de_normalize_score`, in the same file, read a score
  above it as a mate distance.
- Quiescence's stand pat (`src/search.cpp` `quiescence`, its `stand_pat`) is `evaluate_lazy()`'s value with no
  clamp. Only negamax's `corrected_static_eval` clamps, to ±(MATE_MIN − 1).

`evaluate()` is `evaluate_cheap()` plus stage two clamped to ±`LAZY_EVAL_MARGIN` (`src/evaluation.cpp` `expensive_score` and
`evaluate`). `evaluate_cheap()` is `board->material` plus stage one's positional integer plus tempo (`cheap_score`). With the
endgame factor in [0, F], that integer stays within |material| + `stage_one_with_mopup`.

**The range the asserts imply.** It is 15 x the largest piece value, plus `stage_one_with_mopup`, plus
`LAZY_EVAL_MARGIN`, plus |tempo| (0 at all three):

| constants | 15 x QUEEN | stage one with mop-up | at margin 275 | at 300 | at 2000 (tune build) |
|---|---|---|---|---|---|
| HEAD | 14745 | 18913 | 33933 | 33958 | 35658 |
| S126 main candidate, `fit/r2_m300/e20000/fit.hpp`, sha256 `858d3a65...` | 15165 | 29612 | 45052 | 45077 | 46777 |
| S126 trial, `trial_lambda_half/r1_m300/e20000/fit.hpp`, sha256 `9be2b46a...` | 14445 | 24079 | 38799 | 38824 | 40524 |

- Every row is over INT16_MAX and under 48000.
- At the packed asserts' own limit, where stage one with mop-up is 32767, the range reaches 48000 once QUEEN is 998
  at margin 275, or 883 at margin 2000. The main candidate's QUEEN is 1011.

**Measured.** The review ran instrumented copies over about 1.8 million accepted boards per build, random, seeded with
fifteen of a kind, and hill-climbed on each accumulator and on ±evaluate(). Every legal move from a share of them
was made and unmade. The largest |evaluate()| was 24165 at HEAD, 24693 at the main candidate and 23221 at the trial.
Nothing a board reaches comes near today, but the margin is a measurement, as the comment over `tt_entry_t::eval`
says, and not a proof.

**The counter-example, as run.** The board is a counting construction: fifteen white queens on the ring two squares
from a black king on d5, the white king on h1, Black to move, `8/1QQQQQ2/1Q3Q2/1Q1k1Q2/1Q3Q2/1QQQQ3/8/7K b - - 0 1`.
- At HEAD's constants, `evaluate()` reads -21669.
- With `#define QUEEN 2300` planted in a scratch copy, every static_assert passes and `evaluate()` reads -41424.
  - The assert build aborts in `tt_eval_to_store` with `Assertion 'eval == TT_EVAL_NONE || (eval > TT_EVAL_NONE &&
    eval <= INT16_MAX)' failed`, exit 134.
  - The `-DNDEBUG` build stores -32767.
- With `#define QUEEN 2800`, every static_assert passes and `evaluate()` reads -48924, inside the mate band.

**The reproduction**, a scratch directory, nothing in the tree written; about a minute per build:

```
S=$(mktemp -d) && git -C /home/max/ws/chesso archive f243861 src | tar -x -C "$S"
sed -i -E 's/^#define QUEEN +983$/#define QUEEN 2300/' "$S/src/eval_tables.hpp" && grep -n '^#define QUEEN' "$S/src/eval_tables.hpp"
cat > "$S/wide.cpp" <<'EOF'
#include <cstdio>
#include "bitboard.hpp"
#include "evaluation.hpp"
#include "transposition_table.hpp"
static game_t game;
int main() {
  initialize_game_const_data(&game);
  if (!load_FEN("8/1QQQQQ2/1Q3Q2/1Q1k1Q2/1Q3Q2/1QQQQ3/8/7K b - - 0 1", &game)) { std::puts("refused"); return 1; }
  const int eval = evaluate(&game.board);
  std::printf("evaluate %d\n", eval);
  std::fflush(stdout);
  tt_entry_t entry{};
  std::printf("stored %d\n", tt_eval_to_store(&entry, game.board.hash, eval));
}
EOF
cd "$S" && g++ -std=c++20 -O1 -w -Isrc wide.cpp src/bitboard.cpp src/evaluation.cpp src/utils.cpp \
    src/transposition_table.cpp -o wide -Wl,--unresolved-symbols=ignore-all && ./wide; echo "assert build: exit $?"
g++ -std=c++20 -O1 -w -DNDEBUG -Isrc wide.cpp src/bitboard.cpp src/evaluation.cpp src/utils.cpp \
    src/transposition_table.cpp -o wide_release -Wl,--unresolved-symbols=ignore-all && ./wide_release; echo "release: exit $?"
```

It printed `evaluate -41424`, the assertion and `assert build: exit 134`, then `evaluate -41424`, `stored -32767`,
`release: exit 0`. With 2800 in place of 2300 it printed `evaluate -48924`. The link flag stands in for the
translation units the program does not call; a test in the suite would link the engine library instead.

**What the implementer measures before choosing.**
- The largest |evaluate()| over accepted boards, by an aimed search like the one above, at the constants that will
  ship and with the tune build's margin at 2000. This decides whether a tighter compile-time term can reach under
  INT16_MAX.
- Whether a clamp at the chosen bound ever binds on what the search evaluates: `chesso bench`, `tools/search_bench.py`
  at depths 9 and 12, and the corpus. If it never binds, INV-6 settles the clamp. If it can, the choice is a play
  change and goes to SPRT.
- Which consumers read the raw score before any clamp. The stand pat in `src/search.cpp` `quiescence` is one; whether others exist
  is part of the step.
