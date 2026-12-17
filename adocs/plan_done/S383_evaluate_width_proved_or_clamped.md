id:         S383
goal:       `evaluate()`'s result on every board `load_FEN` accepts is either proved at compile time to fit `tt_entry_t::eval`'s int16 and to stay under the mate band, or bounded by a clamp at one named place, so that no constants the other asserts admit can store a clamped static score or hand the search one inside the mate band
accepts:    (1) a failing test first, the failure observed: a planted constant that passes every static_assert (the `QUEEN 2300` plant below, or one like it) and drives `evaluate()` past INT16_MAX on an accepted board; seen red today as the Debug assert in `src/transposition_table.cpp` `tt_eval_to_store`, and as that function's release clamp returning -32767 for -41424; (2) the step answers one question and states the measurement its answer rests on. Either (a) a compile-time proof: a static_assert, its argument written beside it, that the largest |evaluate()| on an accepted board fits int16 and stays under `MATE_MIN`. That largest value is material, stage one's positional integer, the stage-two clamp at `LAZY_EVAL_MARGIN`'s largest settable value (2000 in the tune build, the range `src/search_params.hpp` `LAZY_EVAL_MARGIN` declares) and tempo, together. As the bounds stand this reads 33933 at HEAD, over INT16_MAX, so (a) needs a tighter term (for instance a man's value and its table cell bounded together) and not the present terms asserted as they are. Or (b) a clamp at one named place, with a guard test on a board that reaches it, and the proof the choice needs: a clamp that cannot change any reachable score is proved behaviour-neutral by `chesso bench` and `tools/search_bench.py` (INV-6, `No functional change`); one that can change play is decided by SPRT; (3) the tune build's `LAZY_EVAL_MARGIN` range is covered by whichever form is chosen; (4) every consumer of the raw score is named in the step with what it does at the bound: the table's store (`tt_eval_to_store`), quiescence's stand pat, `corrected_static_eval`'s clamp, and the mate-band tests in `normalize_score` and `de_normalize_score`; (5) no test relaxed or deleted; both gated builds and the `fast` label green, the format check clean
touches:    src/evaluation.cpp (`cheap_score`, the one place), src/evaluation.hpp, src/data_structures.hpp, src/transposition_table.cpp and src/search_params.hpp (comments), src/search.cpp (one static_assert and a comment), tests/test_evaluation.cpp, adocs/data/S383_width.py, adocs/data/S383_width.txt, adocs/data/S383_plant.py, adocs/data/S383_reach.cpp, adocs/data/README.md, adocs/plan_todo/S386_code_clean_up_before_the_version.md (a dated amendment)
excludes:   any retuning of piece values, or of any fitted constant, to make the range fit; widening `tt_entry_t` (it is 20 bytes by assert, three to a cache line); the packed-sum proofs, which are S368's and sound
decisions:  DEC-171, DEC-141
closes:
paused_by:
author:     Opus 5.5 subagent, briefed by the coordinator: written 2026-12-17 on `e735335e` in the worktree `chesso-s383`, part one (no build); round two and part two the same day on `9983b966`, the tree then moved to `72bf2048`
done:       2026-12-17 -- part two on `9983b966` (`p2_drive.sh` under the coordinator's lock, 06:09 to 06:14; the tree then moved to `72bf2048`, S460, which touches no line of this step): R1a `accept1: pass`, QUEEN 2300 at the parent `exit 134` in the assert build and `stored -32767` for `evaluate -41956` in release, on this tree `evaluate -32767 cheap -32467`; the guard red on the parent, 10 of 33, then green, 33 of 33 in `build` and 101 of 101 in `build-tune`; bench 4299093 and `tools/search_bench.py` identical at 9 and 12; R6 `max |cheap| 24445 max |evaluate| 24745 floor 30767 holds`, identical on both libraries; seven mutants killed; cost +0.126 % instructions over bench (the coordinator's reading). The landing commit is made only on a green `tools/gate.sh`, which runs TESTS in both builds and the format check on the tree it holds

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

## Work, part one (2026-12-17, written on `e735335e`, nothing built)

**The answer: (b), a clamp at one named place, `src/evaluation.cpp` `cheap_score`.** The ground is the arithmetic in
`adocs/data/S383_width.py`, its output `adocs/data/S383_width.txt`, read from the tree's own constants. S126's refit
has landed: QUEEN 1011, `stage_one_with_mopup` 29612, `LazyEvalMargin` 300 with a top of 2000, tempo 0. Three forms
of a compile-time bound on max |material + a half of stage one's pair|, which bounds |evaluate()| once tempo and the
margin are added (the taper and the endgame factor weigh the two halves by p / 24 and (24 - p) / 24 x f / F, each in
[0, 1]; truncation toward zero keeps an integer bound):

| form | at `e735335e` | + margin 300 | + margin 2000 | room under INT16_MAX at 2000 | growth it allows |
|---|---|---|---|---|---|
| the asserts as they stand: 15 x QUEEN + `stage_one_with_mopup` | 44777 | 45077 | 46777 | -14010 | x0.687 |
| a man's value with its own table cell (the brief's example) | 43467 | 43767 | 45467 | -12700 | x0.708 |
| per man: each man's whole share, fifteen a side | 29991 | 30291 | 31991 | 776 | x1.026 |
| per man, each man on a square of his own | 29557 | 29857 | 31557 | 1210 | x1.041 |

- The first two are over INT16_MAX and under MATE_MIN by only 1223 and 2533 at margin 2000.
- The per-man form is the least a per-man proof could show, not a proof. It grants, unchecked, that every pawn array
  and flat adds at most once per pawn and every placement feature at most once per piece. Each of those fifteen-odd
  claims would have to be read from the code and asserted. It also needs the bad bishop counts (a product, 7 x 8)
  and S102's space area, which are not per man at all, to stay at weight 0.
- Even granted, its room at the tune build's margin is 776 centipawns, a uniform growth of 2.6 %; with each man on a
  square of his own, as `psqt_reach()` reads the tables, 1210 and 4.1 %. S126's refit moved the two forms from 24844
  and 24664 at `f243861` to 29991 and 29557, about +20 %. So an ordinary refit breaks either, and the build would
  then refuse a fit whose real boards read about 24700 (the step's own aimed search, above).
- Tying the phase to the men gains nothing: the queen gives both the largest middlegame share (1011 + 466 + 85 =
  1562) and the full phase, so fifteen queens already weigh the middlegame half whole. A tighter proof would need the
  features' mutual exclusions read from the code, which no assert on weights can check.

So (a) has no plain proof here: a per-man bound fits only by granting some fifteen attributions no assert checks.
The clamp costs one bounded `std::clamp` per evaluation and is sound by four lines of arithmetic, at any weights.

**The clamp.** `cheap_score` ends `return std::clamp(side, -limit, limit)` with `limit = INT16_MAX - LAZY_EVAL_MARGIN`:

- Every form of the score comes through `cheap_score`: `evaluate()`, `evaluate(board, table)`, both `evaluate_lazy()`,
  `evaluate_cheap()` (its comment says so: "every form of the score comes through here").
- `evaluate()` is the clamped cheap score plus stage two, which `expensive_score` clamps to +/-`LAZY_EVAL_MARGIN`.
  So |`evaluate()`| <= INT16_MAX.
- The lazy shortcuts return the clamped cheap score -/+ `LAZY_EVAL_MARGIN`, also within +/-INT16_MAX. The shortcut
  stays sound: the full score is still within the margin of the cheap one it is decided on.
- Accept (3): the limit reads the margin itself, a constant in the release build and the variable in the tune build.
  So it covers every value `LazyEvalMargin` can be set to, 0 to 2000, and not only the declared top.
- The mate band: a `static_assert(INT16_MAX < MATE_MIN, ...)` in `src/search.cpp` beside the mate band's own assert.
- The comment over `tt_entry_t::eval` now states the clamp and no measurement; `evaluate()`'s declaration in
  `src/evaluation.hpp` states the range.

**What the clamp costs and why it does not hide the case.**

- The cost: two compares and two moves on every evaluation, expected; no speed claim is made. Part two's R7 counted
  the wrong symbols (below); the coordinator's `tools/perf_counters` reading over `chesso bench` puts it at +0.126 %
  instructions.
- The case a clamp hides is a refit that pushes a real board into it, flattened in silence. Two tripwires:
  - `tests/test_evaluation.cpp` "the static score never reaches the mate band" (S213's case) now also requires
    |`evaluate_cheap()`| < INT16_MAX less `LazyEvalMargin`'s declared top, 30767, the lowest the clamp sits.
    It holds over the test corpus and the case's 80000 generated placements, fifteen queens against a lone king
    among them. A refit that reaches the clamp there turns the case red with a message that names the clamp.
  - `tools/tuner_trace.hpp`'s load check holds `exact_score()` to `evaluate()` on every corpus row.
    `exact_score()` does not clamp stage one, so a row at the clamp is a mismatch, and `tools/tuner.cpp`,
    `margin_census` and `feature_audit` refuse the whole corpus on one (finding 1 below).

**Accept (4), every consumer of the raw score at the bound |`evaluate()`| <= 32767:**

- `src/transposition_table.cpp` `tt_eval_to_store`: its assert holds; its release clamp is the identity on every
  value `evaluate()` returns. -32768, `TT_EVAL_NONE`, is never produced, so a stored score is never read as "none".
- `src/search.cpp` `quiescence`, `static_eval` and `stand_pat`: `evaluate_lazy()` gives the score or a shortcut bound,
  both within +/-32767, 15233 short of `MATE_MIN`. From there it goes to:
  - the fail-high store through `normalize_score`, which passes it unchanged;
  - the ply-cap and `MAX_QSEARCH_DEPTH` returns;
  - `futility_base`, +`QS_FUTILITY_MARGIN`.
  None of these can carry a static score into the band.
- `corrected_static_eval`: raw plus at most `CorrHistMax`'s top, 99, so 32866 at most. Its clamp to +/-(MATE_MIN - 1)
  is never reached from `evaluate()`.
- The corrected score's readers -- the improving stack, reverse futility's `rfp_eval - margin`, razoring, the null
  move and futility -- see at most +/-32866, under `MATE_MIN`.
- `correction_update` reads the raw score as `score - raw`, the difference clamped to +/-`CorrHistMax` before it is
  scaled, so no raw value at the bound moves an entry further than any other.
- `normalize_score` and `de_normalize_score`: both act only above `MATE_MIN`, so a static score passes through
  unchanged.
- Beyond the four the step names:
  - `negamax_at`'s ply-cap `return evaluate(...)`: within int16;
  - `search()`'s `mate_found`: plies to mate = MATE_MAX - |score| >= 16233, outside the band's 1000;
  - `src/leaf_walk.cpp`: compares a value with `evaluate()`, unchanged.

**The fit tools.** No weight-reading assert is added; the one new assert reads `INT16_MAX` and `MATE_MIN` only. So
`adocs/data/S126_refit.py`, `S122_screen.py` and `S368_bounds.py` need to learn nothing: no fit can fail to compile
for this step. What a fit can now do is reach the clamp, and the suite says so (above). `S383_width.py`'s per-man
reading could serve a fit's `feasible` stage as a lead, not a refusal; reported, not made.

**Accept (1), the failing test first, two forms, stated before either is run:**

- `adocs/data/S383_plant.py accept1 --ref e735335e`. It plants `#define QUEEN 2300` (the step's) and 3500 (past
  MATE_MIN) into copies of `e735335e`'s `src/` and of this tree's, then builds the step's probe on the step's
  board, with asserts and with `-DNDEBUG`.
  - Red at the base: both plants compile, so every static_assert passes. |`evaluate()`| > INT16_MAX, and > 48000
    for 3500. The assert build aborts in `tt_eval_to_store` (exit 134, its `Assertion` line). The `-DNDEBUG` build
    stores -32767, not `evaluate()`.
  - On this tree: both builds exit 0, `evaluate_cheap()` is -32467 (the clamp, margin 300), `evaluate()` and the
    lazy bounds are within int16, and the store keeps `evaluate()` whole.
  - The step's -41424 was read at `f243861`'s tables; this base's numbers are read, not assumed.
- The fast guard, `tests/test_evaluation.cpp` "a static score is held inside int16". The step's board, fifteen
  queens holding the phase at 24, with the material accumulator planted 100000 either way.
  - It checks `evaluate_cheap()` on the clamp, every form within int16, the table form, the exact lazy score and both
    shortcuts, and `tt_eval_to_store` keeping `evaluate()` whole.
  - The tune build runs it at the margin's 0, 300 and 2000 and restores the margin on every exit.
  - Red at the base, run alone (`-tc`): 1 case, 33 assertions, 10 failed. That is five a board: the value on the
    clamp, |`evaluate()`|, both shortcuts' magnitudes and the store. Green after: 33 of 33 in `build`, 101 of 101
    in `build-tune`.

**Hand mutants, each to be shown killed in part two** (patches beside the run list):

| mutant | what it does | expected |
|---|---|---|
| EW1 | no clamp | the guard case red |
| EW2 | limit INT16_MAX, the margin dropped | the guard case red: the value on the clamp, the shortcut |
| EW3 | one side only, `std::min(side, limit)` | the guard case red, on the +100000 plant |
| EW4 | limit 20000 lower | the guard case red: the value on the clamp; other cases may also redden |
| EW5 | QUEEN 2300, a refit past the clamp | S213's case red at its clamp check, with its message |
| EW6 | MATE_MIN 32000 | `chesso_engine` does not compile: "a static score can reach the mate band" |
| EW7 | limit `INT16_MAX - 300`, the default written in | accept (3)'s: `build` green, `build-tune` red at 0 and 2000 |

**Play does not change (INV-6), to be proved in part two:**

- `chesso bench` 4299093.
- `tools/search_bench.py` identical nodes and best moves against the base's binary at depths 9 and 12.
- The aimed search `adocs/data/S383_reach.cpp`: hill climbs from fifteen-of-a-type and mixed seeds on +/-cheap and
  +/-`evaluate()`. It must find no accepted board with |`evaluate_cheap()`| >= 30767, and print the same lines
  against this tree's library and the base's.
- So `No functional change`.

**Not owed.** DEC-141 (1)'s Debug self-play: no line of `make_move`, `unmake_move`, the generator or the search
changes. The search gains only a compile-time line, and the evaluation's clamp binds on no board the search sees
(INV-6 above). DEC-141 (2): no pruning, reduction or extension rule.

**Documents.** `adocs/specs.md`'s evaluation row gains one sentence, in the hand-back for the coordinator.
`DEV_MANUAL.md` and `MANUAL.md` were checked; neither states `evaluate()`'s range, and `LazyEvalMargin`'s meaning is
unchanged, so neither needs a change. Three comments this change made false are rewritten (rule 15): over
`tt_eval_to_store`'s clamp, and the reverse futility bound in `src/search.cpp` `negamax_at` and in
`src/search_params.hpp`, which named the material and table sums as what bounds the static score.

**Findings outside the step:**

1. `tools/tuner_trace.hpp` `exact_score()` says "At the weights the engine was built with this is evaluate()
   exactly". That now holds inside the clamp only. No corpus row is near it, and a row past it is a load mismatch,
   on which the tuner and its two tools refuse the whole corpus. Left unmirrored on purpose: mirroring the clamp
   there would turn that refusal into a silent fit of a clamped row.
2. `tt_eval_to_store`'s release clamp is now reached by no caller: every store passes `TT_EVAL_NONE`, an int16 read
   back from the table, or `evaluate()`, and the tests seed it in range (300, -42, `TT_EVAL_NONE`). DEV_MANUAL rule
   8 would remove it and keep the assert. It stays in this step, one goal per change; S386's step file carries a
   dated amendment naming it. `corrected_static_eval`'s clamp stays for good: `tests/test_search.cpp` "a corrected
   score never reaches the mate band" drives raw scores up to +/-MATE_MAX through `search_corrected_eval_probe`,
   and `specs.md` promises the corrected score stays inside the band whatever the raw one is.

## Round two (2026-12-17, on `9983b966`)

The coordinator's fast check agreed with (b). Taken from it: the driver keys a red case on doctest's `ERROR:` line,
not on its `TEST CASE:` header, which a passing case's `MESSAGE` also prints; EW7 holds accept (3); the per-square
form and the reason no tighter proof is plain, above; the two consumers accept (4) lacked; the instruction count
read on the functions the search calls; the three stale comments; finding 2 corrected. The tree moved from
`e735335e` to `9983b966` (S393, S459), which touch no line of this step; the base of every comparison moved with it.

## Part two, the readings (2026-12-17, on `9983b966`)

`p2_drive.sh` under the coordinator's lock, 06:09:23 to 06:13:57, ended `S383-P2 RUN-DONE`. Every reading below is
the one the run list states.

- R1a, accept (1)'s red in its build form, `S383_plant.py accept1 --ref 9983b966`, all eight lines `as expected`:
  - `ref  9983b966 QUEEN 2300 assert: built yes, exit 134; margin 300 evaluate -41956 cheap -41656`
  - `ref  9983b966 QUEEN 2300 NDEBUG: built yes, exit 0; ... evaluate -41956 ... stored -32767`
  - `ref  9983b966 QUEEN 3500 NDEBUG: built yes, exit 0; ... evaluate -59956 ... stored -32767`, past `MATE_MIN`
  - `tree tree     QUEEN 2300 NDEBUG: built yes, exit 0; margin 300 evaluate -32767 cheap -32467 lazy_beta -32767
    lazy_alpha -32167 stored -32767`, and the same for 3500 and for both assert builds
  - `accept1: pass`
- R1b, the guard on the parent's six engine files: `assertions: 33 | 23 passed | 10 failed`; S213's case green.
- R2: the guard 33 of 33 in `build` and 101 of 101 in `build-tune`; the eight named tests green in each. S213's case
  reads "corpus: 2696 positions, max |evaluate()| 16221; placements: 66430 accepted, max |evaluate()| 24554".
- R3: the format check clean. R4: `chesso bench` 4299093 on both sides.
- R5: `tools/search_bench.py` identical nodes and best moves at depths 9 and 12 (28235, 79575, 27382 and 138177,
  262322, 114926 nodes; best c3d5, e2a6, d7c8q).
- R6, the aimed search, the same lines against both libraries: "boards accepted 4689359, restarts 2400, steps 3000,
  margin 300, declared top 2000" and `S383-REACH max |cheap| 24445 max |evaluate| 24745 floor 30767 holds`.
- R7 measured the wrong symbols: `evaluate(board, table)` read 53 and `evaluate_lazy(..., table)` 97 instructions on
  both sides, because the clamp lies in a function they call. The coordinator's reading stands in for it:
  `tools/perf_counters` over `chesso bench`, three interleaved pairs at 06:14, base 9934583656, 9934583020 and
  9934583472, this tree 9947134517, 9947135785 and 9947135807 instructions, +0.126 %. Cycles were too noisy to read
  beside S382's runs. That is the cost.
- R8: EW1, EW2 and EW3 red on the guard alone; EW4 on the guard and S213's case; EW5 on the guard, S213's case and
  "each piece is worth what the tables say"; EW6 does not build; EW7 33 of 33 in `build` and `assertions: 101 | 93
  passed | 8 failed` in `build-tune`. The restored tree green in both.
