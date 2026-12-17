id:         S382
goal:       `ks_curve_reach` counts the attackers a board `load_FEN` accepts can hold, up to fifteen of one type, so the curve's assert is a true bound on x for every weight vector it admits, with no play-time code moved
accepts:    (1) a failing test first, the failure observed: either a compile-time plant in the manner of `adocs/data/S368_plants/` (a curve vector that passes the assert as HEAD writes it and whose x on the fifteen-queen ring below exceeds 46340), or a test that such a vector, compiled, overflows `positive_mg * positive_mg` on that ring under `-fsanitize=signed-integer-overflow`; run against HEAD's form and seen red; (2) `src/evaluation.cpp` `ks_curve_reach` counts what load_FEN accepts. The step states which of two options it takes, and why. (a) Fifteen of a type, `most[1..4] = 15`: at HEAD's constants this reads 14709, at S126's main candidate 14848 and at the `--lambda 0.5` trial 13099, all of 46340, where the form now reads 11829, 11759 and 10252. (b) Fifteen attackers in all: the four attacker inputs bounded together by 15 x the largest magnitude of the four weights, reading 11683, 11367 and 10782. Either way the argument is written beside the assert, and the comment over `ks_curve_reach` says what it counts; (3) the readers that repeat the bound follow in the same change and agree with the compiler on HEAD's constants and both candidates: `adocs/data/S126_refit.py` (the `ks_curve_reach` lines among its `SNIPPETS`, `CURVE_MOST`, and the curve's terms in `bounds_of()`) and `adocs/data/S122_screen.py` `headroom_of()` (its `most`); `adocs/data/S368_bounds.py` names the assert only by its message, in `MESSAGES`, and follows if the message changes; (4) only constexpr lines, static_assert lines and comments move in `src/`; `chesso bench` reads the parent's and `tools/search_bench.py`'s streams are identical (INV-6), commit `No functional change`; no test relaxed or deleted; both gated builds and the `fast` label green, the format check clean
touches:    src/evaluation.cpp (`ks_curve_reach`, its comment and assert only), adocs/data/S126_refit.py, adocs/data/S122_screen.py, adocs/data/S368_bounds.py (only if the message changes), tests/ (the failing test), adocs/data/ (a plant, if that form is chosen)
excludes:   any change to a fitted constant; any change to what `evaluate()` computes; the other king-safety bounds (`king_safety_packed` was checked and is sound); widening x's int
closes:
paused_by:
author:     Opus 5.5 subagent, briefed by the coordinator: written 2026-12-17 on `ca5cc024` in the worktree `chesso-s382`, part one (no build); round two the same day on `9983b966`
done:       2026-12-17 -- part two on `9983b966` (`p2_drive.sh` under the coordinator's lock, 06:14 to 06:17): the red first, the parent's compiler admitting the four plants (mg 30900 three times and 27810, no assert failed) and the fifteen-queen ring under UBSan with the queen plant stopping at `signed integer overflow: 46350 * 46350`, the ring without it evaluating; after the change each plant refused by `ks_curve_reach`'s message alone; `test_evaluation`, `test_eval_trace`, `test_eval_model`, `test_s368_bounds` and `test_adocs_import_order` 5 of 5 in `build` and `build-tune`, the new case 40 of 40; format clean; INV-6 by bench 4299093 both, `search_bench.py` equal at 9 and 12, and `object_identity.py` 21 of 21 objects byte-identical in release and tune, the one difference the tokens of `src/evaluation.cpp`; the compiler and both readers agreeing at 14848/11817 on the tree and the main candidate, 13099/11457 on the `--lambda 0.5` trial, 46350 over on the plants; M1 to M6 killed; the Debug self-play and `mutation_check.py` not owed (DEC-141); taken onto S383's landing tree, `adocs/data/README.md` S383's rows first; the landing commit is made only on a green `tools/gate.sh`, which runs TESTS in both builds and the format check on the tree it holds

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

## Work, part one (2026-12-17, written on `ca5cc024`, nothing built)

**The option: (a), fifteen of a type, `most[1..4] = 15`.** Both options are true bounds. (a) is one array literal, which
anyone can hold against `load_FEN()`'s two refusals in a minute, and each reader changes one list. (b) is tighter, 11367
against 14848 at the tree's constants, but it puts a second formula, 15 x the largest of the four attacker weights, in
the source and in both readers. The room it buys is not needed: under (a) the tree's constants use a third of the
limit. (a) also counts boards `load_FEN` refuses, fifteen of each of the four types at once, 60 attackers a side. That
is slack, and an over-count stays sound.

**What the count rests on.**
- `load_FEN()` in `src/bitboard.cpp`, block 6a, refuses "more than 16 pieces of one colour", and block 6b refuses
  "other than one king of each colour". So a colour holds at most 15 men beside its king, of any types: fifteen queens
  are accepted. Fifteen men of one type beside eight pawns are 24 men a colour, refused by the first check. Pawns are
  no curve input, so neither option counts such a board.
- No move adds a man: `make_move_impl()` takes a captured man off, and a promotion puts its piece where the pawn was
  taken off.
- The attacker inputs are `curve_attackers[1 - colour][type]++` in the piece loop of
  `evaluate_mobility_and_king_safety()`. The loop runs over `board->bitboards[base + type]`, knights to queens of one
  colour, and counts once each piece whose attacks meet the other king's zone: at most the men of that type, 15.

**The other entries, checked against the same code. None is short, so the four attacker entries are the whole defect.**
- The constant is 1.
- Zone incidences, 135: each attacker adds `count_bits(hits)`, `hits = attacks & defended_zone`. The zone is
  `king_zone()`'s `king_attacks[square] | (BB_1 << square)`, at most 9 squares, and there are at most 15 attackers.
- Safe checks, 8, 13, 14 and 27: `targets` lies inside `from[type]`, the knight's, diagonal, line and queen sets from
  the king's square, at most 8, 13, 14 and 27 squares on any occupancy.
- Weak and defended squares, 9 each: both sets are subsets of `zone[king]`.
- Every input is a count, so |x| is at most the sum of most[i] x |w[i]|. Every partial sum of the loop that forms
  `x_mg` and `x_eg` stays inside the same bound.

**Figures at `ca5cc024`**, a Python reading of the sources. The compiler's figures come in part two.

| constants | form before | (a), taken | (b) |
|---|---|---|---|
| the tree's (its curve is T0's, `858d3a65...`) | 11759 | 14848 (mg; eg 11817) | 11367 |
| T1, `--lambda 0.5` (`9be2b46a...`) | 10252 | 13099 (mg; eg 11457) | 10782 |

The Why's 14709 is `f243861`'s. S126's refit has landed since then, and the tree's curve is now T0's. At the tree's
constants (a) leaves 31492 of 46340: every curve weight could grow by 3.12 together. An ordinary refit fits, and T1
reads lower.

**The source.** In `src/evaluation.cpp` only `most[]`'s four attacker entries and two comments move, under
`DEV_MANUAL.md`'s rule 10. The comment over `ks_curve_reach` says what it counts, in three lines. The argument sits
beside the assert, in three lines: `load_FEN`'s count, no move adding a man, and the square and the taper. The old
comment's pointer to `S122_screen.py headroom` goes, because rule 10 bars a step id there; the readers name the
function instead.

**The failing test, accept (1): `adocs/data/S382_plants/`.** It holds four headers and `plants.txt` with their sha256.
- Each header sets `ks_curve_mg` to one attacker input at 3090 and every other input to 0. The eg half stays the tree's.
- 3090 is the smallest weight whose x at fifteen attackers of that type passes 46340: 15 x 3090 = 46350. The form
  before reads 30900 for the knight, bishop and rook plants and 27810 for the queen, so the base compiles all four.
- On the fifteen-queen ring the queen plant's x_mg is 15 x 3090 = 46350. Its square, 2148322500, is over 2^31 - 1.
  The ring is a counting construction.

The red on the parent (`9983b966` since round two), stated before it is run:
- The compiler, on the base's sources with each plant applied (`curve_agree.py --ref`, in the coordinator's directory),
  reads mg 30900 three times and 27810 once, and fails no static_assert. On the tree's own constants it reads mg 11759
  and eg 8391.
- The ring, built under `-fsanitize=signed-integer-overflow -fno-sanitize-recover=all` from the base's sources with
  the queen plant, exits non-zero. The sanitizer prints `runtime error: signed integer overflow: 46350 * 46350 cannot be
  represented in type 'int'` at `positive_mg * positive_mg`. Without the plant, the precondition, the same ring loads
  and evaluates and exits 0.

After the change, each plant fails "the king safety curve's x can overflow its square" and nothing else.

**The count the bound covers: `tests/test_evaluation.cpp`, "fifteen men of one type are fifteen curve attackers",**
**in the suite "evaluation: packed score" beside `psqt_reach`'s case.**
- The case takes four rings round a black king on d5, Black to move, the white king on h1.
- For each ring, `load_FEN` accepts it, and `king_danger_counts()` reads 15 attackers of that type for Black's king, 0
  of the other types, and 0 attackers for White's king.
- Its incidences read 30, 30, 27 and 62: a geometric count, and the queen's 62 is the one the Why measured.
- The rook ring is constructed here, `8/8/1RRRRR2/1RRkRR2/1RRRRR2/3R4/8/7K b - - 0 1`; the Why's aimed search kept no
  FEN.
- The case is green at the base and after the change. It pins what the bound must cover, and is not the red.

**The readers, accept (3).**
- `adocs/data/S126_refit.py`: `CURVE_MOST` is parsed from `CURVE_MOST_TEXT`, the same string `SNIPPETS` holds to the
  source, so the reading and its snippet cannot part. `bounds_of()` follows through `CURVE_MOST`.
- `adocs/data/S122_screen.py` `headroom_of()` takes `CURVE_MOST` from `S126_refit.py`, imported at the call because
  `S126_refit.py` imports `S122_screen.py` at its top. Its hand copy is gone; `--wide` still puts 180 incidences in
  place of 135 (15253 and 12177 at the tree's constants).
- `adocs/data/S368_bounds.py` is untouched, because the message is unchanged.
- Read in Python on the staged tree:
  - the tree's constants and T0: mg 14848, eg 11817;
  - T1: 13099 and 11457;
  - each plant: 46350 and 11817, over, which `headroom` refuses.
- `S368_bounds.py --self-test` is green; it holds every snippet to the working source.

**Hand mutants**, each killed in part two:
- M1 to M4 put one changed entry back each, to 10, 10, 10 and 9. Each lets its own plant compile, and only that one.
  `most[]` serves both halves, so each also moves the eg every plant reads: 11717, 11797, 11787 and 8541.
- M5 puts a hand copy of the counts back in `S122_screen.py`, its queen entry 9: the drift the import removes. The
  compiler and that reader then disagree on the tree's constants, mg 14848 and eg 11817 against 13474 and 8541.
- M6 puts the snippet's queen entry back to 9. `S368_bounds.py --self-test` is red, which part one has seen already in
  Python: `FAIL S126_refit.py's snippets: ... no longer holds the arithmetic this reading repeats`, exit 1. It was
  green again after the restore.

**Not changed, though they name the bound.**
- `adocs/data/S126_sprt.sh` and `S126_boundary.sh` are the refit's pre-registration, a record.
- `adocs/data/S122_p6_wide_zone.patch` carries P6's variant of the same comment and `most` line, from S122's screen,
  which DEC-353 closed. It applies at `ca5cc024` and no longer does after this change. A finding, reported and not
  fixed: P6 cannot be re-run on this tree.

**Touched, though `touches:` does not name it:** `adocs/data/README.md`, one row for `S382_plants/`, which
`S414_index_check.py` asks of every file under `adocs/data/`.

**Documents.** `DEV_MANUAL.md` and `MANUAL.md` were checked, and neither states the curve's bound. `adocs/specs.md`
states the packed sums' proofs and not the curve's. None of the three needs a change.

**What part two proves** (`.tuning/coord/S382/S382_run_list.md`): the red; `test_evaluation`, `test_eval_trace`,
`test_eval_model`, `test_s368_bounds` and `test_adocs_import_order` in `build` and `build-tune`; the format check; INV-6
by `chesso bench` 4299093, `tools/search_bench.py` at depths 9 and 12 against `9983b966`'s binary, and
`tools/object_identity.py` (every Release and tune object byte-identical, the tokens of `src/evaluation.cpp` the one
difference named); the readers against the compiler; the six mutants. Not owed: the Debug self-play, because no
`make_move`, generator or search line moves (DEC-141 (1)), and `tools/mutation_check.py`, because the change adds no
pruning rule.

### Round two (2026-12-17, the coordinator's fast check applied, on `9983b966`)

- The worktree moved from `ca5cc024` to `9983b966` (S459, `src/main.cpp` only, `No functional change`): the diff was
  saved, the tree reset to the new commit and the diff applied with `git apply --3way --index`, no stash; the staged
  diff equals the saved one hunk for hunk.
- The assert's comment read "at most 1048530", as the comment before it did. 46340 squared is 2147395600, and over the
  divisor 2048 that is 1048533, truncated: the comment says 1048533.
- `S122_screen.py` takes `CURVE_MOST` from `S126_refit.py` (above), so its copy no longer drifts; M5 follows.
- The new case moved from "king safety family symmetry" to "evaluation: packed score", beside `psqt_reach`'s case.
- The driver: R8's expected eg corrected (above); R7 stops on either reader's own failure; `GIT_OPTIONAL_LOCKS=0`;
  the base is `9983b966`, its binary's version stamp the main checkout's HEAD (cosmetic).

## Proofs, part two (2026-12-17, on `9983b966`)

`p2_drive.sh` took the coordinator's lock at 06:14:05 and ended `S382-P2 RUN-DONE` at 06:17:53, every reading as the
run list stated it before the run. The logs are in the coordinator's directory, not in the tree.

- **R1, the red on the parent.** The compiler on `9983b966`'s sources reads the tree's constants mg 11759, eg 8391, and
  each plant mg 30900 (knight, bishop, rook) or 27810 (queen), eg 8391, with no static_assert failed. The ring
  without the plant loads and evaluates (`evaluate -22621`, exit 0). With the queen plant, UBSan stops it at
  `src/evaluation.cpp` `positive_mg * positive_mg`: `runtime error: signed integer overflow: 46350 * 46350 cannot be
  represented in type 'int'`.
- **R2.** `test_evaluation`, `test_eval_trace`, `test_eval_model`, `test_s368_bounds` and `test_adocs_import_order`:
  5 of 5 in `build` and in `build-tune`. "fifteen men of one type are fifteen curve attackers": 1 case, 40 of 40
  assertions, in each build.
- **R3.** `./clang-format.sh --check` clean.
- **R4, R5, INV-6.** `chesso bench` 4299093 for this tree and for the parent. `tools/search_bench.py` gives the same
  nodes and best moves at depth 9 (28235 c3d5, 79575 e2a6, 27382 d7c8q) and depth 12 (138177 c3d5, 262322 e2a6,
  114926 d7c8q).
- **R6.** `tools/object_identity.py 9983b966 --worktree`: release and tune objects byte-identical, 21 of 21 each;
  one `src/` file differs, the one difference named `tokens of src/evaluation.cpp differ`.
- **R7, accept (3).** `curve_agree.py`: the compiler, `S126_refit.py bounds_of()` and `S122_screen.py headroom_of()`
  read mg 14848, eg 11817 on the tree's constants and on T0, 13099 and 11457 on the `--lambda 0.5` trial, and 46350
  and 11817 on each plant, which the compiler refuses by "the king safety curve's x can overflow its square" and
  nothing else. `CURVE-AGREE: agree`. The two readers' own commands: `bound ks_curve_reach 14848 46340 pass`, `bounds:
  pass`; `the curve's x: mg 14848, eg 11817 of 46340`.
- **R8, the mutants, all killed.** M1 to M4: only the mutant's own plant compiles, at mg 30900 eg 11717, 30900 eg
  11797, 30900 eg 11787 and 27810 eg 8541; the other three are refused at 46350. M5: `CURVE-AGREE: disagree`, the
  reader at mg 13474 eg 8541 against the compiler's 14848 and 11817. M6: `S368_bounds.py --self-test` exits 1 on
  `FAIL S126_refit.py's snippets`. Restored, the self-test and the agreement are green again.

**Taken onto S383's landing tree.** The staged diff was saved, the worktree detached onto a commit of S383's landing
tree and the diff applied with `git apply --3way --index`. One conflict, `adocs/data/README.md`, where both steps append
after the same row: S383's four rows first, then `S382_plants/`. Every other file applied cleanly, and
`src/evaluation.cpp` holds S383's clamp at the end of `cheap_score()` and this step's two hunks whole. The part-two runs
were on `9983b966`. S383 adds that clamp, comments and a static assert in `src/search.cpp`, none of them on the lines
this step reads or changes, and the bench the landing commit names is S383's; the landing gate runs the suites on the
tree that lands.

**Accepts.** (1) the plants, the red seen on the parent and the refusal after. (2) option (a), the argument beside the
assert, the comment saying what it counts. (3) both readers follow and agree with the compiler; `S368_bounds.py`
untouched, the message unchanged. (4) only a constexpr array and comments in `src/`, bench, `search_bench.py` and the
object code the parent's, no test relaxed or deleted; the gated builds and the format check are the landing gate's.
