id:         S368
goal:       the compile-time overflow proofs of stage one and mobility are tightened to what a board `load_FEN` accepts can reach, so a fit the engine can hold is not refused by slack in the proof, with no play-time code moved
accepts:    (1) `src/evaluation.cpp`'s `stage_one_bound`, `stage_one_with_mopup` and mobility asserts bound by each side's men adding one cell of a half (N x (highest or 0 - lowest or 0), and 15 men a side over one half's four mobility tables in place of 32 x the largest of either half) and by one man a square (the fifteen largest per-square maxima and minima over the five tables, the pawn's rank 1 and 8 cells included or asserted zero, since a promotion passes through a pawn on the eighth rank), each argument stated beside its assert with the `evaluate()` accumulation order it relies on cited, every partial sum bounded and not only the last; (2) every reader and snippet that repeats a bound follows in the same change (`adocs/data/S101_screen.py`, `S123_screen.py` and `S125_screen.py` `headroom`, `adocs/data/S126_refit.py` `bounds`, `shares` and `tight`, the tuner's emitted snippets), and `feature_audit`, the headroom readers and `adocs/data/S126_refit.sh feasible` agree with the compiler on HEAD's constants and on S126's main candidate and trials; (3) HEAD's constants compile under both the old and the new forms, and a planted header between the two forms compiles under the new form only, seen; a planted header past the new form fails by name; (4) `chesso bench` and `tools/search_bench.py`'s streams are identical to the parent's (INV-6), no line that runs at play time is touched, both gated builds and the fast suite green, `tools/gate_extra.sh`'s sanitizer stage run on the result; (5) `adocs/specs.md` and `DEV_MANUAL.md` state the bounds as the code proves them
touches:    src/evaluation.cpp (asserts and their constexpr helpers only), src/eval_tables.hpp (the same), adocs/data/S101_screen.py, adocs/data/S123_screen.py, adocs/data/S125_screen.py, adocs/data/S126_refit.py, tools/tuner.cpp (emitted snippets), tools/feature_audit.cpp, adocs/specs.md, DEV_MANUAL.md
excludes:   widening the packed halves; refusing a ninth pawn in `load_FEN`, a UCI-surface change that would tighten stage one further and is reported, not made; any change to a fitted constant; any change to what `evaluate()` computes
decisions:  DEC-380, DEC-379, DEC-371, DEC-171
closes:
blocks:
paused_by:
author:     Opus 5.5 subagent, briefed by the coordinator (DEC-185)
done:       2026-12-04 -- the four packed-sum proofs read what a board `load_FEN` accepts can reach: `psqt_bound`, `stage_one_bound`, `stage_one_with_mopup` (beside the pawn-free part, `mopup_counts()` firing only with no pawn on the board, its trace test killing M1 and M2) and `mobility_bound`, at HEAD's constants 8781, 18913, 18913 and 6353 where the forms before read 21152, 27929, 30293 and 7521, the compiler, `S126_refit.py bounds` and `adocs/data/S368_bounds.py`'s enumeration agreeing (`adocs/data/S368_compile_window.txt`); accept (3) seen; `S126_refit.sh feasible` agreeing on HEAD's constants, S126's vectors and the plants; INV-6 by bench 4586026, `search_bench.py` at 9 and 12 and the object code; rebased on `19379d5`, 75 of 75 fast in both builds, format clean; `tools/gate_extra.sh` whole on the landing tree `GATE-EXTRA-DONE 6 stages 2541 s` (prose, citations, debug, sanitize 75 of 75 with the sanitizer's bench 4586026, perft, clang 75 of 75 twice), run without `OUT`, a first run with `OUT` set red on `test_s152_void_anchor` alone and reported; files outside `touches:` named in the work section; `tools/tuner.cpp` and `tools/feature_audit.cpp` hold no bound, nothing to do

## Why

S126's phase 4, 2026-12-01 (`adocs/data/S126_paste_proofs.txt`, `adocs/data/S126_paste_headroom_shares.txt`). The
proofs that the packed evaluation cannot overflow count 2N times the largest magnitude where each side adds one cell
per man, and fifteen times the best square where one man stands on a square. Read tighter and still soundly, stage
one is 18913 at HEAD where the source proves 27929, and mobility 6353 where it proves 7521: every array can grow by
1.17 from HEAD under the proofs as written and by much more under the tight ones. The first trial fit the engine
could hold sat 497 under the limit. A proof change is behaviour-neutral (INV-6) and owes no match. Lands before the
refit's candidate is chosen if the choice needs the room, otherwise as filler.

## The work, 2026-12-03 (written; no build, no compile, no test binary until the coordinator's compile window)

Written while S375's rating run held the machine: no compile and no build of any kind, light Python that reads
files only, `clang-format-22` over the touched files. Every figure below is a Python reading of the tree's sources
at `77e5fe7`'s constants; the compiler's own figures are the compile window's (below), and until then they are
claims.

**The proofs** (`src/eval_tables.hpp`, `src/evaluation.cpp`; asserts, their `constexpr` helpers and comments only).
Each argument sits beside its assert and names the order it relies on.

| constant | per half | relies on |
|---|---|---|
| `psqt_bound` (was `psqt_fits_packed`, 32 x the largest entry) | `psqt_reach()`: kings' spread + the 15 largest per-square highest entries of the five other tables (0 where negative) + the 15 largest per-square lowest negated (likewise), every square, the pawn's ranks 1 and 8 among them | `load_FEN`'s 16 men a colour with one king; `make_move_impl()` takes the captured man off before the mover lands, `move_piece()` is off-then-on, a promotion pawn-off-then-piece-on, `unmake_move_impl()` the same shape: every state of `board->psqt` holds at most one king and 15 men a colour, each colour's on distinct squares |
| `stage_one_bound` | `pieces_half()` (the above, placement and outposts/space at reach x \|w\|) + `pawn_cells_reach()` (15 x (highest or 0 - lowest or 0)) of the passed buckets, S123's free, safe, candidate and S125's seven + 7 x that of the two king distances + 15 x \|w\| a flat | `cheap_score()`: `pawn_pass()`'s own sum (flats, buckets White's then Black's, candidates, S125), `outside_pawn_terms()` (placement, A and B passer by passer, outposts, space's piece part), `board->psqt`, mop-up last; every addition one man's cell or one feature's White-less-Black count, so every partial sum is a subset of each term's adds |
| `stage_one_with_mopup` | max(`stage_one_bound`, `pieces_half()` + `mopup_half()`); `mopup_half()` = max(reaches x positive weights, reaches x negative weights negated) | `mopup_counts()` returns a side only on a board with no pawn, where every pawn term adds nothing; `mopup_terms()` adds one side's counts, signed |
| `mobility_bound` (was an inline expression) | per half, 15 x the four tables' spread + that half's `threat_family_half()` | the stage-two loop: knights to queens, one cell each, White's then Black's, 15 a side; `threat_sum` its own accumulator; `taper()` reads the two summed |

Beyond the step's listed forms, two more, each sound by the argument beside it and each overturnable alone:
`stage_one_with_mopup`'s pawn-free branch (mop-up no longer adds its 2364 to stage one's 18913) and `mopup_half()`'s
sign form (identical at the shipped weights, all non-negative).

**At `77e5fe7`'s constants** (`S368_bounds.py enumerate HEAD --tree . --worktree`, model and closed form agreeing):
psqt 8781 (was 21152), stage one 18913 mg / 17411 eg (was 24317 / 27929), with mop-up 18913 (was 30293; 21277
without the pawn-free branch), mobility 4456 mg / 6353 eg (was 7521); stage one with mop-up has 13854 of 32767 to
spare (2474 before; 11490 without the branch). S126's vectors, mop-up as each header carries it (0, tuners older
than `b5948dd`) and, `--mopup-from-tree`, at its shipped weights: the main candidate `418c9103...` 31046 and 26505
(41756 / 44120 and 52039 before), round 1 31120 and 25005, the `--lambda 0.5` trial 24458 and 11456 (32270 / 34634
and 20323 before); every one holds every bound. The uniform growth from HEAD's magnitudes that keeps stage one is now
1.733 (1.173 before); king safety's packed sum, untouched by S368, is now the first to bind at 1.333.

**The readers** follow in the same change: `adocs/data/S126_refit.py` `bounds`, `shares`, `tight` (S368's forms;
`--worktree` reads a tree's files as they stand; a header may be `HEAD`; `tight` now prints the form before S368 and
the 8-pawn lead beside the source's; the "mop-up frozen at 0" and "0 at both vectors" texts are gone, each header's
own mop-up is printed); its SNIPPETS hold S368's source text; `adocs/data/S135_screen.py`, `S123_screen.py` and
`S101_screen.py` `headroom` (S125_screen.py's follows through S123's and S135's, its own arithmetic unchanged).
**Found and fixed in `bounds`:** `space_reach` is written `{24, 24 * 8, 24 * 15}` and `weights_of()` read its digits
apart, so the reading took reaches 24, 24 and 8 for 24, 192 and 360 -- silent while space is frozen at 0, and in the
2026-12-01 shares reading's space rows; `reach_values()` evaluates each element now.

**The independent reader**, `adocs/data/S368_bounds.py`: each bound from a model of who adds what (read from the
code, written in its header), by a dynamic programme over the men and the squares, never the closed form; `compiler`
asks the compiler for its own value through a probe; `plants` and `accept3` are accept (3). `--self-test`
(`test_s368_bounds`, fast) holds model and form equal on the tree's constants and 300 random vectors, S368's form
never above the one before, the snippets, the plants and the applier: green in 1.9 s. `tests/test_evaluation.cpp`
holds `psqt_reach()` to the same programme over the squares in C++, on the shipped tables and 600 random ones
(unbuilt). The plants: `adocs/data/S368_plants/`, eight headers and `plants.txt`.

**Not touched though `touches:` names them:** `tools/tuner.cpp` emits no bound and no snippet of one (the snippets
that repeat a bound are `S126_refit.py`'s SNIPPETS, which follow); `tools/feature_audit.cpp` reads no bound.
**Touched though `touches:` does not name them:** `adocs/data/S135_screen.py` (S123's and S125's `headroom` take the
tables, buckets and flats from it), `tests/test_evaluation.cpp`, `tests/CMakeLists.txt`, `adocs/data/README.md`,
the new `adocs/data/S368_bounds.py` and `adocs/data/S368_plants/`.

**Open until the compile window:** both builds; the compiler's values against both readings, four configurations,
S126's vectors as carried and with mop-up shipped, and the form before S368 at `77e5fe7`; accept (3) seen; `chesso
bench` 4586026 and `tools/search_bench.py` at depths 9 and 12 against the parent; `test_s368_bounds` and
`test_evaluation` in both builds; `S126_refit.sh feasible` in a scratch clone where this diff is a commit.

### The coordinator's rulings of 2026-12-03, applied

**The pawn-free branch, pinned (ruling 1).** The condition, `src/evaluation.cpp` `mopup_counts()`, as it stands:

```cpp
  const bool white_lone = board->occupancies[WHITE] == bitboards[W_KING];
  const bool black_lone = board->occupancies[BLACK] == bitboards[B_KING];

  if (white_lone == black_lone) { return -1; }

  const int side = white_lone ? BLACK : WHITE;
  const int base = (side == WHITE) ? W_PAWN : B_PAWN;

  if (bitboards[base + W_PAWN] != 0) { return -1; }
```

(then `if (units < 2 || units == knights) { return -1; }`, a material test on the side with men). Its one caller
that adds into stage one's pair is `mopup_terms()`, `const int side = mopup_counts(board, counts); if (side < 0) {
return; }` before its adds, called from `cheap_score()` alone (`if constexpr (mopup_live || trace_build) {
mopup_terms(board, &pair); }`); `endgame_family_counts()` reads the same function and adds nothing. What it is: **no
pawn of either colour.** Exactly one side's occupancy is its king's square alone, so that side has no pawn, and the
other side's pawn bitboard is empty. It reads `occupancies[c]` as the union of `c`'s twelve bitboards, which
`load_FEN` builds and `make_move_impl()` keeps and asserts. **The branch stands as written.**

**Its guard is the test, not the compiler**: the condition is a run-time one no `static_assert` sees. The test is
`tests/test_eval_trace.cpp`, "mop-up adds nothing to a board that holds a pawn" (fast). It reads the term itself.
`mopup_terms()` records `TERM_MOPUP` in the trace build exactly where it adds into the pair, and the case counts those
entries. Each of eight starts is in mop-up's domain first. They are rook, queen, two bishops, and bishop and knight,
each side strong, each side to move, and the precondition is that `TERM_MOPUP` is recorded. Then every white and every
black pawn `load_FEN` accepts on ranks 2 to 7 is added, one at a time, and no `TERM_MOPUP` entry may appear. Each
colour must have been read on some board. The mutant that loosens mop-up's condition is planted in the compile window,
and the case must go red on it:

- M1 deletes `if (bitboards[base + W_PAWN] != 0) { return -1; }`, so the strong side may hold pawns.
- M2 lets a side with pawns count as lone.

Both are listed in `.tuning/coord/S368/compile_window.md`.

**Leads, recorded and not taken (rulings 4 and 7):**
- **King safety's packed sum** is the first bound a uniform growth from HEAD's magnitudes now meets: factor 1.333,
  24576 of 32767 at `77e5fe7`.
  - Its assert is `src/evaluation.cpp`'s unnamed `static_assert(2 * (16 * (1 + 9) + 4 * 8) *
    largest_weight(king_safety_mg, king_safety_eg) + 2 * std::max(ks_family_half(...), ks_family_half(...)) <= 32767,
    "king safety's packed sum can overflow a 16-bit half")`.
  - It has no named constant; `S126_refit.py bounds` and `S126_refit.sh feasible` call it `king_safety_packed`.
  - Its form keeps the slacks S368 took out elsewhere: 384 x the largest magnitude of either half, and twice the
    family's larger half.
- **A ninth pawn refused by `load_FEN`** would cut stage one with mop-up to 14524 at HEAD's constants. `tight` prints
  that row; it needs a UCI-surface change.
- **Further slacks:**
  - The kings could share the men's distinct squares.
  - A side's fifteen men could be shared between the tables and the pawn arrays, since fifteen queens and fifteen
    passers are never on one board.
  - A pawn's cells could be bounded jointly across the arrays it enters.

**Where the accepts and the code part (ruling 8)**, each with nothing to do:
- The accepts name "the tuner's emitted snippets". `tools/tuner.cpp` emits no bound and no snippet of one: the header
  it writes holds the constants and its run stamp. The snippets that repeat a bound are `S126_refit.py`'s SNIPPETS,
  which follow.
- The accepts name `tools/feature_audit.cpp` among the readers that agree with the compiler. It reads no bound: it
  audits the trace's design matrix.
- The step's Why gives a uniform growth of 1.17 from HEAD. That was stage one's under the forms before S368. Stage
  one's is 1.733 now, and the first bound such a growth meets is king safety's packed sum at 1.333, above.

**The recorded reading left as it was (ruling 6):** `adocs/data/S126_paste_headroom_shares.txt` keeps its space rows
(reaches 24, 24, 8). Its row in `adocs/data/README.md` says so and that S368 corrected the reader.

### The compile window, 2026-12-03 12:43 to 12:47 (`adocs/data/S368_compile_window.txt`)

Steps 0 to 9 of `.tuning/coord/S368/compile_window.md` ran, every one as expected. The coordinator's gate shared the
machine for part of it, so no timing is read.

- **Step 1, the compiler against both readings.** It agrees on all four bounds for HEAD's constants and the four S126
  vectors, in all four configurations (plain, `CHESSO_TUNE`, `CHESSO_TRACE`, both) and again with
  `--mopup-from-tree`. Each value is what the Python readers gave in the morning:
  - HEAD's constants: 8781, 18913, 18913, 6353.
  - The main candidate `418c9103`: 9817, 31046, 31046, 26505.
  - Round 1: 9756, 31120, 31120, 25005.
  - The `--lambda 0.5` trial: 8096, 24458, 24458, 11456.

  Under `77e5fe7`'s own source:
  - The compiler reads `stage_one_bound` 27929 and `stage_one_with_mopup` 30293 for HEAD's constants.
  - The main candidate and round 1 fail `stage_one_bound`, `stage_one_with_mopup` and the mobility assert, at 41756 and
    41926 for stage one, which is the form before S368 as `before_s368_of()` reads it.
- **Step 2, accept (3), seen.** HEAD's constants compile under both forms. Each `between` plant fails its bound by name
  before S368 and compiles under S368; each `past` plant fails its bound by name under S368.
- **Step 3, `S126_refit.sh feasible`**, run in a scratch repository holding this change as its commit:
  - It passes on HEAD's constants (S126's `l2` zero-epoch header), the main candidate, round 1 and the trial.
  - It stops on each `_past` plant with readers, reading and compiler agreeing, never broken: mobility_threats 32776;
    psqt 32781 with stage one 42913 twice; stage one 32773 twice; stage one with mop-up 32776.
- **Step 6, INV-6.**
  - `chesso bench` reads 4586026 for both the S368 build and the parent's (`77e5fe7` by `git archive`).
  - `tools/search_bench.py` is identical at depth 9 (25473 c3d5, 127664 e2a6, 34197 d7c8q) and at depth 12 (94541 c3d5,
    353715 e2a6, 409231 d7c8r).
  - `evaluation.cpp.o` and `bitboard.cpp.o` disassemble identically to the parent's.
- **Steps 7 and 9.** `test_evaluation`, `test_eval_trace` and `test_s368_bounds` pass in `build` and in `build-tune`,
  3 of 3 in each. The psqt case passes 603 of 603 assertions and the mop-up case 1528 of 1528.
- **Step 8, both mutants killed.**
  - M1 (the strong side's pawn test deleted): 372 of 1528 assertions red.
  - M2 (a side holding pawns counted as lone): 372 of 1528 red.
  - After the restore (sha256 checked) the case is green again.

Not run here, the coordinator's at landing: the whole fast suite in both builds, `tools/gate.sh`, and
`tools/gate_extra.sh`'s sanitizer stage.

### The landing, 2026-12-04, on `19379d5`

**Rebase.** Before anything was restored, the saved work was checked against its hand-back
(`.tuning/coord/S368/SHA256SUMS`, every file OK) and against the worktree: the worktree's diff equalled `S368.diff`
byte for byte, and the new files equalled their copies. The tracked files were restored, `git merge --ff-only
19379d5` was taken, and `git apply --3way` applied the diff; the step file's hunks went onto
`adocs/plan_current/`, and the new files stayed in place. No stash and no force operation. Three conflicts, each
resolved by hand:

- `tests/CMakeLists.txt`: S379's `test_s379_census` and S368's `test_s368_bounds` were both added after
  `test_s375_pooled`. Both are kept, S379's first.
- `adocs/data/README.md`: S375's and S379's rows and S368's three rows were all appended at the table's end. All are
  kept, S368's last.
- The step file's `author:` line: the coordinator's line from `8c3cd75` is kept.

Every other added or removed line of the diff is in the rebased tree; a line-by-line comparison found no hunk
dropped.

**Proof that nothing moved**, at `19379d5`, whose `src/`, `CMakeLists.txt` and `cmake/` equal `77e5fe7`'s, so the
compile window's parent build is this commit's engine:
- **The gate chain**, `cmake --build build -j8 && ctest --test-dir build -L fast && cmake --build build-tune -j8 &&
  ctest --test-dir build-tune -L fast && ./clang-format.sh --check`: 75 of 75 in `build`, 75 of 75 in `build-tune`,
  and the format check clean. S379's oracle shared the machine, so no timing is read.
- **INV-6.** `chesso bench` reads 4586026, the parent's. `tools/search_bench.py` gives the same nodes and best moves
  at depth 9 (25473 c3d5, 127664 e2a6, 34197 d7c8q) and at depth 12 (94541 c3d5, 353715 e2a6, 409231 d7c8r).
  `evaluation.cpp.o` and `bitboard.cpp.o` disassemble the same as the parent's.
- **Readers against the compiler**, HEAD's constants: `S368_bounds.py compiler` reads 8781, 18913, 18913 and 6353,
  and the enumeration, `S126_refit.py bounds` and the screens' `headroom` (S101 4456 / 6353; S125 18913 / 17411)
  give the same.
- **Mutants.** M1 and M2 are killed again, 372 of 1528 assertions red for each. The file was restored, its sha256
  checked (`f01f0d9c...`), and the case is green.
- **`tools/gate_extra.sh`, whole**, on this tree with the step file already moved. Its marker is in the stamp.
  - A first run, with `OUT` set in its environment, went red on one test only: `test_s152_void_anchor`, in the
    sanitize and clang stages, because `S152_reading.sh` refuses a run with `OUT` set. The test is green in both
    gated builds.
  - That run was stopped, the tree was finished, and the gate was run again without `OUT`.
  - A finding outside the step, reported and not fixed: `gate_extra.sh` documents `OUT=<dir>` as its way to name the
    log directory, and that leaks into every stage's environment.

**The accepts.**
- (1) The four proofs are in S368's forms, each argument beside its assert, with every partial sum bounded.
- (2) The readers follow. `feasible`, the screens and the compiler agree on HEAD's constants and on S126's vectors and
  plants. `tools/tuner.cpp` and `tools/feature_audit.cpp` hold no bound, as the rulings section says.
- (3) Seen, in the compile window.
- (4) Bench, `search_bench.py` and the object code are the parent's, and both gated builds are green; the sanitizer
  stage is in the stamp.
- (5) `DEV_MANUAL.md` is in this change. `adocs/specs.md` takes the coordinator's text in the landing commit
  (`.tuning/coord/S368/shared_docs.md`).
