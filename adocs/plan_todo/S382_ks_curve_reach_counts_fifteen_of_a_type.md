id:         S382
goal:       `ks_curve_reach` counts the attackers a board `load_FEN` accepts can hold, up to fifteen of one type, so the curve's assert is a true bound on x for every weight vector it admits, with no play-time code moved
accepts:    (1) a failing test first, the failure observed: either a compile-time plant in the manner of `adocs/data/S368_plants/` (a curve vector that passes the assert as HEAD writes it and whose x on the fifteen-queen ring below exceeds 46340), or a test that such a vector, compiled, overflows `positive_mg * positive_mg` on that ring under `-fsanitize=signed-integer-overflow`; run against HEAD's form and seen red; (2) `src/evaluation.cpp` `ks_curve_reach` counts what load_FEN accepts. The step states which of two options it takes, and why. (a) Fifteen of a type, `most[1..4] = 15`: at HEAD's constants this reads 14709, at S126's main candidate 14848 and at the `--lambda 0.5` trial 13099, all of 46340, where the form now reads 11829, 11759 and 10252. (b) Fifteen attackers in all: the four attacker inputs bounded together by 15 x the largest magnitude of the four weights, reading 11683, 11367 and 10782. Either way the argument is written beside the assert, and the comment over `ks_curve_reach` says what it counts; (3) the readers that repeat the bound follow in the same change and agree with the compiler on HEAD's constants and both candidates: `adocs/data/S126_refit.py` (the `ks_curve_reach` lines among its `SNIPPETS`, `CURVE_MOST`, and the curve's terms in `bounds_of()`) and `adocs/data/S122_screen.py` `headroom_of()` (its `most`); `adocs/data/S368_bounds.py` names the assert only by its message, in `MESSAGES`, and follows if the message changes; (4) only constexpr lines, static_assert lines and comments move in `src/`; `chesso bench` reads the parent's and `tools/search_bench.py`'s streams are identical (INV-6), commit `No functional change`; no test relaxed or deleted; both gated builds and the `fast` label green, the format check clean
touches:    src/evaluation.cpp (`ks_curve_reach`, its comment and assert only), adocs/data/S126_refit.py, adocs/data/S122_screen.py, adocs/data/S368_bounds.py (only if the message changes), tests/ (the failing test), adocs/data/ (a plant, if that form is chosen)
excludes:   any change to a fitted constant; any change to what `evaluate()` computes; the other king-safety bounds (`king_safety_packed` was checked and is sound); widening x's int
closes:
paused_by:
author:
done:

## Why

Found by the second-pass review of S368 and S126's bounds, 2026-12-04, at HEAD `f243861`. A defect in a compile-time
proof that no shipped or candidate vector reaches; filler under DEC-171. It is named in the refit's SPRT
pre-registration because the refit's `feasible` stage trusts the assert.

**What is wrong.** The curve squares each king's x in an `int`: `positive_mg * positive_mg` and `positive_eg *
positive_eg`, in `src/evaluation.cpp` `evaluate_mobility_and_king_safety()`. The static_assert that follows
`ks_curve_reach()`, "the king safety curve's x can overflow its square", bounds x by `ks_curve_reach()`. That
function multiplies each weight by its input's largest count: `constexpr int most[12] = {1, 10, 10, 10, 9, 135, 8,
13, 14, 27, 9, 9};`. The comment over `ks_curve_reach()` says "a side's 15 men beside its king as attackers, of which
at most 10 of a type".
- Ten knights, bishops or rooks and nine queens are the most a game from the start position can promote to.
- `load_FEN` accepts any fifteen non-king men a colour (`src/bitboard.cpp` `load_FEN()`, its checks 6a and 6b). So up
  to fifteen of one type, which the curve's attacker inputs count one each (`curve_attackers[1 - colour][type]++`, in
  the piece loop of `evaluate_mobility_and_king_safety()`).

**The counter-example, as run.**
- The board is a counting construction: a black king on d5 and fifteen white queens on the ring of squares two away
  from it, each adjacent to the king's zone, with the white king on h1 and Black to move:
  `8/1QQQQQ2/1Q3Q2/1Q1k1Q2/1Q3Q2/1QQQQ3/8/7K b - - 0 1`.
  - `load_FEN` accepts it.
  - `king_danger_counts()` reads Black's curve inputs as 15 queen attackers and 62 zone incidences.
  - The same ring of fifteen knights reads 15 knight attackers, and of fifteen bishops 15 bishop attackers; an aimed
    search over accepted boards reached 15 rook attackers.
- The planted constant, in a scratch copy of `src/` (`git archive f243861 src`), with its two-line definition
  replaced: `constexpr int ks_curve_mg[12] = {0, 0, 0, 0, 4000, 0, 0, 0, 0, 0, 0, 0};`.
  - `ks_curve_reach` reads 36000 (`9 x 4000`), under 46340, so every static_assert of `evaluation.cpp` passes.
  - On the ring, x_mg is 15 x 4000 = 60000.
- Evaluated on the ring with `-fsanitize=signed-integer-overflow -fno-sanitize-recover=all`, the sanitizer stopped at
  the copy's `positive_mg * positive_mg` with `runtime error: signed integer overflow: 60000 * 60000 cannot be
  represented in type 'int'`. The reproduction below printed it again on 2026-12-04, exiting 1.
- Any vector whose queen weight lies in 3090 to 5148, every other weight 0, passes the assert (9w at most 46340) and
  overflows on this board (15w over 46340).

**The reproduction**, a scratch directory, nothing in the tree written; about a minute, mostly the compile:

```
S=$(mktemp -d) && git -C /home/max/ws/chesso archive f243861 src | tar -x -C "$S"
python3 -I -c "import re,sys; p=sys.argv[1]; s=open(p).read(); s=re.sub(r'constexpr int ks_curve_mg\[12\] = \{[^}]*\};', 'constexpr int ks_curve_mg[12] = {0, 0, 0, 0, 4000, 0, 0, 0, 0, 0, 0, 0};', s); open(p,'w').write(s)" "$S/src/evaluation.cpp"
cat > "$S/ring.cpp" <<'EOF'
#include <cstdio>
#include "bitboard.hpp"
#include "evaluation.hpp"
static game_t game;
int main() {
  initialize_game_const_data(&game);
  if (!load_FEN("8/1QQQQQ2/1Q3Q2/1Q1k1Q2/1Q3Q2/1QQQQ3/8/7K b - - 0 1", &game)) { std::puts("refused"); return 1; }
  std::printf("evaluate %d\n", evaluate(&game.board));
}
EOF
cd "$S" && g++ -std=c++20 -O1 -w -fsanitize=signed-integer-overflow -fno-sanitize-recover=all -Isrc ring.cpp \
    src/bitboard.cpp src/evaluation.cpp src/utils.cpp src/transposition_table.cpp -o ring \
    -Wl,--unresolved-symbols=ignore-all && ./ring        # the runtime error above, exit non-zero
```

The link flag stands in for the translation units the ring does not call (`chesso.cpp` needs a generated header). A
test in the suite would link the engine library instead.

**Why it does not bind today.** Counting fifteen of a type, the reach is 14709 at HEAD's constants, 14848 at S126's
main candidate (`.tuning/s126/l2/fit/r2_m300/e20000/fit.hpp`, sha256 `858d3a65...`) and 13099 at the trial
(`.tuning/s126/l2/trial_lambda_half/r1_m300/e20000/fit.hpp`, sha256 `9be2b46a...`), all of 46340. Fifteen in all reads
11683, 11367 and 10782. The largest x measured over about 1.8 million accepted boards per build, random and aimed,
was 4393 at HEAD, 6136 at the main candidate and 5308 at the trial. The attacker weights are spread across the four
types, so the 39 attackers the form allows in total more than cover the 15 a board can hold. The bound is short only
for a vector in which one type's weight dominates.
