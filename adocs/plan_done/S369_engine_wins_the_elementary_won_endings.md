id:         S369
goal:       the engine wins the elementary won endings when nobody adjudicates
accepts:    (1) S124's mop-up ships at the weights its P1 fitted (`mopup_mg {96, 149, 0}`, `mopup_eg {15, 13, 6}`), taken from `adocs/data/S124_partA_candidate.diff` and nothing else, every endgame_scale cell at F: src/ differs from `97d86ff` outside comments by those two lines alone, and every compile-time proof holds in the four configurations; (2) a failing test seen first: `test_conversion`, in the fast label, plays a rook-against-bare-king start and a two-bishops start, engine against engine at 100000 nodes a move, one thread, no adjudication, and asserts the mate inside the fifty-move rule; its positions are picked by a script under `adocs/data/` from P1's tablebase-won starts and re-derived by it; red at `97d86ff`, green on the tree, its wall time stated in both builds; the mutant that zeroes mop-up's weights is in `tools/mutants/` and the test kills it; (3) every golden the change moves re-derived by its own script, DEC-365's three fixture reds included, none relaxed or deleted, and a golden no script re-derives reported as a finding; (4) conversion read at `97d86ff` and on the tree by P1's instrument as S124 ran it, beside P1's 759 and 862 of 984, what mop-up does not fix stated with its counts; (5) both suites green in both builds and the format check clean, `chesso bench` stated, the cost read against S124's, `specs.md`, `MANUAL.md` and `DEV_MANUAL.md` checked; (6) a `{-5, 0}` nElo SPRT at 8+0.08 pre-registered in `adocs/data/S369_sprt.sh` (DEC-143's price, abort rule and outcomes) and its verdict recorded with DEC-220's block, whatever it is; DEC-381 (2) decides by it: H1, mop-up ships, kept for its conversions with the zero in adjudicated play stated; H0, it stays at zero and the labels are handled by a filter alone; no verdict at the cap, the coordinator rules with part A's games beside it
touches:    src/evaluation.cpp, tests/test_conversion.cpp, tests/CMakeLists.txt, tests/test_engine.cpp, tests/test_evaluation.cpp, tests/test_search.cpp, tests/test_eval_positions.hpp, tests/test_mate_pv.cpp, tests/test_tuner_gradient.cpp, tools/mutants/, adocs/data/, adocs/specs.md, DEV_MANUAL.md
excludes:   tablebase probing (S129's); any change to adjudication in the harness or in `datagen`; the refit and its corpus (S126's); S124's endgame scale cells, which stay at F; refitting mop-up's weights
decisions:  DEC-381, DEC-365, DEC-364, DEC-350, DEC-358, DEC-084, DEC-142, DEC-143, DEC-171, DEC-220, DEC-254
closes:
blocks:     S126
paused_by:
author:     Opus 5.5 subagent, briefed by the coordinator (DEC-185)
done:       2026-12-02 -- the pre-registered `{-5, 0}` nElo SPRT at 8+0.08 read **H1**, Elo +0.78 +/- 3.30, nElo +1.14 +/- 4.85, LLR 2.97, 19696 games, 0 forfeits, DEC-363's bins `STANDS` (`adocs/data/S369_sprt.log`, `S369_candidate.diff` blob 951f59fc6b40, `S369_bins.txt`): mop-up ships at P1's weights, kept for its conversions with the zero in adjudicated play stated (DEC-381 (2)); conversion by P1's instrument 759 -> 862 of 984 (KRvK 157 -> 199 of 200, KBBvK 102 -> 126 of 126, KBNvK 22 -> 63 of 184, `S369_conversion.txt`); `test_conversion` red at 97d86ff and green here, MU01 killed by `tools/mutation_check.py` (fast 4/64, bench moved); every golden the change moves re-derived by its script and section 9's run at the landing, none moved (`S369_goldens.txt`, `S369_section9.txt`); rebased onto 86526f3 with src/ byte-equal to what played, bench 4586026; the TESTS command green in both builds (65 of 65 each, format clean); DEC-141's second tier: `tools/gate_extra.sh` debug, sanitize, perft, clang, citations ok, prose red on `plan.md`'s S367 sentence alone (red on 86526f3 too), the Debug self-play 8 games with 0 `Assertion` and 0 `disconnect`; five incomplete mating PVs read as DEC-122's short-line class (`S369_sprt_mate_pvs.txt`); `specs.md` and `DEV_MANUAL.md` updated, `MANUAL.md` read and unchanged

## Why

**The engine draws won endings by the fifty-move rule wherever nobody adjudicates, and the self-play corpus is such a
place.** Read 2026-12-01 by S126's reading of its corpus (`adocs/data/S126_phase5_games.txt` and `S126_phase5_fit.txt`
in the worktree `../chesso-s126l`, not yet landed; the diff `.tuning/coord/S126/S126_phase5.diff`): at 100000 nodes a
move with no adjudication, of the games whose root rows reach a position the Syzygy tables call won inside the
fifty-move rule, rook against bare king was drawn in 1450 of 4835 at `7fe9f89` (30.0 %) and 104 of 379 at HEAD
(27.4 %); two bishops 22 to 27 %; bishop and knight 82 to 85 %; queen against rook 50 to 70 %; rook and pawn against
rook 36 to 46 %; queen against bare king 5 of 4166. None is lost: they end by the fifty-move rule. 2.7 % of all
self-play games reach a tablebase win and are drawn, and the refit trains on those labels: about 40 % of the refit's
gain on fresh games sat on the 3.7 % of games the harness's own adjudication would have scored differently.

**The remedy is written and measured** (S124, `adocs/plan_done/S124_endgame_scaling_factors.md`). Mop-up drives a
bare king to the edge and brings the kings together; its weights were fitted by this project's own SPSA on conversion
(DEC-350 (4), DEC-358). P1 read 759 of 984 tablebase-won lone-king starts converted without it and 862 with it (KRvK
157 -> 199 of 200, KBBvK 102 -> 126 of 126, KBNvK 22 -> 63 of 184). Its SPRT at 8+0.08 (part A), where the
harness's resignation at 400 cp ends most of those games first, read nElo -0.39 +/- 4.33 (Elo -0.27 +/- 2.95, 24760
games), a zero, at +0.970 % instructions. DEC-365 left it at zero on that zero, noting the three fixture reds a ship
would repair and that "lone-king conversions stay weak wherever nobody adjudicates".

**What DEC-365 did not weigh**: the corpus generator does not adjudicate, so the weakness is in the training labels.
The coordinator ruled the non-conversion a defect under BUGS (DEC-381): fixed before the refit goes on. MEASUREMENT:
"a verdict of zero is recorded as zero, and the feature may still be kept with the reason stated". The question left
for an SPRT is whether shipping it costs play where the harness does adjudicate: a non-regression pair.

## 2026-12-01: the change, prepared (the implementer)

One Opus 5.5 subagent, briefed by the coordinator; worktree `../chesso-s369`, branch `s369` at `97d86ff`, everything
staged and nothing committed. `tests/doctest` initialised from the main tree's clone by `.moltke.local.md`'s recipe
(the URL key in the shared `.git/config` names the main tree's local clone); the books copied from the main checkout.

### The change

- `git apply --include='src/*' adocs/data/S124_partA_candidate.diff` applies to HEAD with an offset (its hunk at line
  2307, 433 lines on since `7214ce5`, by S102's landing); what it turns on is mop-up alone: the two arrays, every
  endgame_scale cell still 128. The comment over the arrays is rewritten for S369; no value is typed.
- **Every compile-time proof holds**: `src/evaluation.cpp` compiles `-Wall -Wextra -Werror` under plain, `CHESSO_TUNE`,
  `CHESSO_TRACE` and both (g++ 13.3). Read through a diagnostic: `stage_one_bound` 27929 (unmoved since S124's P1),
  `stage_one_with_mopup` 30293 against 32767, room 2474.
- **`chesso bench` 4707943 -> 4586026**, part A's candidate's count; the binary is byte-equal to the one built from
  the part A paste before the comment changed.
- INV-4: mop-up is computed where S124 put it, in `cheap_score()` from two occupancy compares, popcounts and two
  `get_lsb_index`; no piece is walked and nothing is accumulated.

### The guard, `tests/test_conversion.cpp`

- **The protocol** is datagen's shape and not P1's: one process plays both sides (`setoption name Hash value 16`,
  `ucinewgame`, then `position fen START moves ...` and `go nodes 100000` a ply, in-process through
  `uci_process_line()`), the game ended by `tools/datagen_rules.hpp`'s `terminal_result()`. `go nodes` arms no timer and
  consults no book, so the game is deterministic. Its own binary, so no other case touches its UCI layer.
- **The positions, by `adocs/data/S369_conversion_guard.py`** (rule fixed before the scan; reading
  `adocs/data/S369_guard.txt`): of P1's 200 fresh KRvK starts and 126 KBBvK starts, under this protocol, **44 KRvK and
  26 KBBvK qualify** (97d86ff draws, the tree mates); 97d86ff converts 156 and 100, the tree 200 and 126, and 97d86ff
  converts none the tree does not. The picks, the tree's shortest mates: `5K2/8/4r3/8/3k4/8/8/8 w - - 0 91`
  (KRvK:136496, the tables WDL -2 and DTZ -16 for White, the bare king) and `8/8/5K2/8/2k5/3b4/8/2b5 b - - 0 59`
  (KBBvK:4267, WDL 2 and DTZ 20 for Black). `verify` replays both in one process in the test's order and gets the
  scan's move lists.
- **Red at 97d86ff, seen**: both games run to the fifty-move rule (100 plies, clock 100), the test's move lists equal
  to the scan's head lists, 3.6 s. **Green on the tree**: mates in 14 and 21 plies, **0.48 s in `build/`**; the
  `build-tune/` time is in the gates below.
- **The margin is the green's, not the red's** (verify's reading, deciding nothing): the tree mates both starts at
  80000, 90000, 110000 and 120000 nodes; 97d86ff converts the rook's start at 80000, 90000 and 110000 and the bishops'
  at 80000 and 90000. Its failures are where its play happens to fall, so the red is this tree's, and the script is
  re-run with the mutant applied as `--head` whenever either end moves.
- **The mutant**: `tools/mutants/S369_mopup_conversion.py`, `MU01_mopup_weights_zero`, a prefix no file has used.
  Applied to an export of the tree by `mutation_check`'s own `apply_mutant`: `chesso` benches 4707943 and
  `test_conversion` is red, 4 of 622 assertions, 6.4 s.

### Every golden, each by its script (`adocs/data/S369_goldens.txt`)

| golden | 97d86ff | the tree | script |
|---|---|---|---|
| piece anchors, `QUIET_ROOK_EVAL` and `_CHEAP`, the lazy bound, quiet evasion, repetition | 585, 1023; 585, 578; 303; -521; -573 | **820, 1358; 820, 813; 538; -710; -706** | `S192_anchors.py` with S124's model taken from part A's diff, 10 of 10 at 97d86ff's weights first |
| coverage blocks, S121 S123 S125 S101 S124 S102 | 19, 4, 2, 6, 9, 4 pairs | five reproduce; **S124's corner pair ineligible, the rule takes `K7/8/8/1N2k3/8/7B/8/8 w` and its mirror**, then S124's and S102's reproduce | the six `*_coverage_rows.cpp` over S083's corpus |
| DEC-316's pair; DEC-356's pair; `CLAMP_PUSH` | | reproduce; reproduce; +50, the rule's pick | `S101_gradient_rows.cpp`, `S124_factor_gradient_rows.cpp`, `S083_tuner_preconditions.cpp both` |
| `ADAGRAD_HOLD_STEP` | 2 | **1**: onset 5, the rule answers 1 | `S310_adagrad_step.cpp` (exit 2 while the case carried 2) |
| the aborted-line cell | line 244 at 150000 | **line 101 (game 3499) at 40000**, run 30000..60000, 2 of 318 separate; the oracle `#+4` | `S294_fallback_cell.py`, MW02 applied to an export |
| node budget, ply-2's `first_exact`, `ALPHA`, the killer fence, `DRIVE_DEPTH` | | unmoved | `S192_node_budget.py`, `S083s_rfp_ply2.py`, `S121_alpha_window.cpp`, `S122_killer_slots.cpp`, `S188_repair_goldens.py s207` |
| first-mate | 9 and 9; the second row `r4k2/R7/8/8/8/8/4K3/1R6 w` | **9 and 9; the second row re-picked, `1r2k2r/R3P2R/8/8/8/8/8/4K3 w k - 1 2`** (below) | `S369_first_mate_mine.py` since S369, on the coordinator's ruling; `S188_repair_goldens.py first-mate` before |

**DEC-365's three fixture reds:**
1. **"removing a piece moves the score"** (the queen 375 past `POSITIONAL_ROOM` 150): S124's option (a). The case takes
   mop-up's share out, computed from `endgame_family_counts()` and the shipped arrays, with a precondition that the share
   is there exactly where the case names mop-up's domain; the positions and the 150 are kept, and mop-up's share is held
   by part A's case "mop-up is live at the shipped weights, signed for the side with men", taken into the tree.
2. **The planted bounds** of "quiescence stands pat on the stored score where the bound allows it" and "a substituted
   stand pat is stored as the bound it is": S124's option (a). Written from the anchor, `QUIET_ROOK_EVAL + 15` and
   `- 85` (600 and 500 at 585), with preconditions that one is above the stand pat and the other below it and above
   alpha's 0. At 97d86ff the two forms are the same numbers.
3. **First-mate, ruled by the coordinator 2026-12-01 and re-picked by a script.** Its second row,
   `r4k2/R7/8/8/8/8/4K3/1R6 w - - 1 2`, read cp through depth 10 with mop-up live, so the fixture lost its
   precondition, and `S188_repair_goldens.py first-mate` picks no position: a golden with no script (DEC-142). **The
   ruling: `adocs/data/S369_first_mate_mine.py` becomes the golden's script**, both rows, named at the golden's site in
   place of S188's for this case, and the second row is its first pick and no other. **Its rule**: of every FEN of
   `tests/assets/test_jsons/`, files in sorted order and FENs as written, each once, row 1's left out, the first whose
   mate first appears at 9 (the depth the rows name) with a centipawn iteration under it and one mate distance through
   10. **The pick**: `1r2k2r/R3P2R/8/8/8/8/8/4K3 w k - 1 2`, `d8:cp3211 d9:mate5 d10:mate5`, row `{..., 5, 9}`; the
   engine's line at 10 is 9 plies and checkmate by python-chess; Stockfish reads #+5 at 5000000 nodes and #+7 at depth
   20, so depth 20 alone reported a longer mate than the shortest. The first row reproduces, 9 and 5 (Stockfish #+5 at
   both). Only the fixture row changed; the case's preconditions and assertions are untouched, and it is green with
   precondition 3 (an aspiration failure) holding. On 97d86ff the rule picks `1r6/4k3/8/8/8/8/r7/R4K2 b - - 1 1`,
   the landed row being the second with the shape there: the rule is new with S369, not a re-derivation of the old
   pick (`adocs/data/S369_first_mate.txt`, every run). Written first as a reading over each test case's start FEN
   alone, it was amended to every FEN, both positions being expected positions, before any pick was taken.
   **A reading, not judged here**: the old second row first reports its mate, 5, at depth 9 on 97d86ff and at **12**
   on this tree (`go depth 13`, `d8` to `d11` `cp1734`): with mop-up on, the engine sees that mate in a won position
   three iterations later. S124's part A read the same 12.

**Not re-run here** (each over five minutes of the machine or needing mutant builds; part A read each unmoved on an
engine whose src/ differs by S102's terms at zero and S340's attribute, bench equal at both ends): `EXACT_FLOOR`,
`MATE_IN_THREE_FLOOR`, the S170 ceilings and budgets (a new grid for the command), `capture_mates` and the extra
ply's row, `mate_probcut_hides`, `LATE_CAPTURE_*`, the truncation positions, `LazyEvalMargin`, the census floors.
Commands in `adocs/data/S369_goldens.txt` section 9.

### Conversion (`adocs/data/S369_conversion.sh`; reading `adocs/data/S369_conversion.txt`)

P1's instrument as S124 ran it, unchanged (`S124_p0.py play`, P1's 984 fresh starts and KBBvK's 126, two processes,
100000 nodes, 100 plies), at 97d86ff and on the tree. Launched by the coordinator 2026-12-01 23:07, about 4.5 min of
the machine at eleven workers, `S369-CONVERSION-DONE`. P1's budget is the corpus's 100000, so this is the reading at
both budgets DEC-381 (2) names.

| class | starts | 97d86ff | the tree | 97d86ff alone | the tree alone |
|---|---|---|---|---|---|
| KRvK | 200 | 157 | 199 | 0 | 42 |
| KQvK | 200 | 200 | 200 | 0 | 0 |
| KRBvK | 200 | 191 | 200 | 0 | 9 |
| KRNvK | 200 | 189 | 200 | 0 | 11 |
| KBNvK | 184 | 22 | 63 | 10 | 51 |
| all fresh | 984 | **759** | **862** | 10 | 113 |
| KBBvK, in sample | 126 | 102 | 126 | 0 | 24 |

**P1's figures exactly, and every game P1's own**: start by start the move lists equal P1's records on both engines
and both sets (984 and 126 of each). 97d86ff's failures are the fifty-move rule 208, bound 6, stalemate 7, material 3,
threefold 1; the tree's, the fifty-move rule 107, stalemate 11, threefold 3, material 1. Plies to mate over the
converted, 37.7 mean on 97d86ff and 21.6 on the tree. Beside it, the guard's scan under one-process play: KRvK 156 ->
200 of 200, KBBvK 100 -> 126 of 126.

**What mop-up does not fix, findings with their counts**: bishop and knight against a bare king (63 of 184 on the
tree, the rest by the fifty-move rule 107, stalemate 11, threefold 3; and 10 starts 97d86ff converts that the tree
does not, all KBNvK; the corpus 82 to 85 % drawn); queen against rook and
rook and pawn against rook are outside its domain, no bare king (the corpus 50 to 70 % and 36 to 46 % drawn). S129's
tables answer them exactly, if S345 finds a description to write it from.

### The cost

`chesso bench` interleaved, twelve pairs (`.tuning/s369/nps_interleaved.txt`), one reading: 97d86ff 4021639 nodes per
second (sd 0.33 %), the tree 3934132 (sd 0.42 %), **-2.18 % paired, sd 0.41 %**. The two search different trees
(4707943 and 4586026 nodes), so this is not a per-node cost; S124's same-tree reading, +0.970 % instructions
(`S124_cost_masks.sh`), stays the cost measure.

### Gates

- Both builds without a warning; `chesso bench` **4586026** in both.
- The TESTS rule's command, `CLANG_FORMAT_MAJOR=22`, on the final tree after the conversion run's marker, one-minute
  load about 1.5: **64 of 64 in `build/` and 64 of 64 in `build-tune/`**, 7 m 05 s in all. Its format check then
  flagged one reflowed comment in `tests/test_engine.cpp`; `clang-format-22 -i` changed that comment's wrapping and
  nothing else, `./clang-format.sh --check` is clean, and both builds were rebuilt and `test_engine` re-run green in
  each. `test_conversion` 0.46 s in `build/` and 0.47 s in `build-tune/` run alone; `test_mutant_anchors` green with
  MU01 in the list; the `test_plan_*` entries green with this file in `plan_current/`.
- DEC-141's second tier: the change touches the evaluation and no `make_move`, `unmake_move`, generator or search code,
  and adds no pruning, reduction or extension rule, so neither the Debug self-play nor a mutation check is owed by the
  rule's letter; it moves the search's tree, so the Debug self-play and `tools/gate_extra.sh` are the coordinator's to
  ask for, as at S124's phase 2b.
- `adocs/data/S369_sprt.sh`: `bash -n` clean; `DRY=1` on the staged tree prints `DRY-RUN-WOULD-EXEC ... REF=97d86ff
  TC=8+0.08 HASH=16 CONCURRENCY=12 OUT=... ./fastchess.sh --nonreg`; planted, it refuses `SPRT_BOUNDS` set, `TC` set
  to another control, and an untracked file.

### Documents

- `adocs/specs.md`: the evaluation row says mop-up ships since S369 at P1's weights, every cell at 128; the absent row
  and the counts, 1214 fitted and 1149 shipped.
- `DEV_MANUAL.md`: the DEC-142 table's rows for the anchors, `QUIET_ROOK_EVAL`, the lazy bound, the quiet evasion,
  the repetition, the coverage blocks, first-mate (the re-picked row and its new script), the aborted-line cell, `CLAMP_PUSH`,
  `ADAGRAD_HOLD_STEP`, the factor's pairs, and a new row for `test_conversion`'s starts.
- `MANUAL.md`: read; it names no evaluation term or number and no option moves, so it does not change.
- `adocs/data/README.md`: rows for S369's files.

### The SPRT, pre-registered (`adocs/data/S369_sprt.sh`)

`fastchess.sh --nonreg`, `{-5, 0}` nElo, 8+0.08, Hash 16, `noob_3moves.epd`, concurrency 12, the staged tree against
REF `97d86ff` (DEC-254). 41861 games at the midpoint (19.84 h at 2110 an hour), 25591 on a bound (12.13 h); the cap
40000 games (18.96 h); watcher ceiling 40 h. **No A/A is owed**: kernel, fastchess build, book and `fastchess.sh` are
the 2026-11-12 A/A's, checked again by the script at launch. The run can show a loss and cannot show the gain: the
harness resigns at 400 cp. Beside it, deciding nothing: part A's final pentanomial reads LLR +2.16 at `{-5, 0}`.

The three outcomes, as DEC-381 (2) words them and the script's header carries them: **H1**, mop-up ships, kept for its
conversions with the zero in adjudicated play stated (MEASUREMENT's own clause), the refit's labels then following
DEC-381 (4) for a shipped mop-up; **H0**, it stays at zero and the labels are handled by a filter alone; **no verdict at
the cap**, the coordinator rules with part A's games beside it.

Launch, the coordinator's: `cd /home/max/ws/chesso-s369 && nohup setsid -w adocs/data/S369_sprt.sh >
/home/max/ws/chesso/.tuning/s369_sprt.console 2>&1 & echo $!`; marker `SPRT-RUN-(DONE|FAILED)`.

### Findings beyond the step, not fixed

- First-mate (above): its old second row's first mate moved from 9 to 12 with mop-up on, recorded as a reading.
- Stockfish at TOOLCHAIN.md's `Limit(depth=20)` read the first-mate pick #+7 where 5000000 nodes read #+5, the
  engine's own distance: the depth form alone can report a mate longer than the shortest. TOOLCHAIN.md does not say so.
- The guard's red rests on where 97d86ff's play falls at 100000 nodes; at 80000, 90000 and 110000 it converts the
  rook's start. A rule that also asked the head to fail across a run of budgets would hold the red longer; not taken,
  the rule having been fixed before the scan.
- One-process self-play (datagen's shape) and P1's two processes give different counts on the same starts (KRvK 156
  against 157, KBBvK 100 against 102 at 97d86ff): the protocol is part of a conversion figure.

## 2026-12-02: the verdict and the landing (the implementer)

One Opus 5.5 subagent, briefed by the coordinator; worktree `../chesso-s369`, everything staged, nothing committed.

### The verdict: H1

`adocs/data/S369_sprt.sh` launched by the coordinator 2026-12-01 23:25:31, `SPRT-RUN-DONE nonreg` 2026-12-02 08:42,
09:16:38. **H1**: Elo +0.78 +/- 3.30, nElo +1.14 +/- 4.85, LLR 2.97 (-2.94, 2.94) at `{-5, 0}`, 19696 games (W 5094,
L 5050, D 9552; 19698 in the PGN), Ptnml [548, 2347, 4005, 2409, 539]. By the pre-registered H1 row and DEC-381 (2):
**mop-up ships, kept for its conversions, with the zero in adjudicated play stated** (MEASUREMENT's clause). The run
shows that shipping it costs under 5 nElo where the harness adjudicates; it cannot show the gain, which is P1's and
this step's conversion reading. The stopping run's Elo is not the effect size (DEC-063).

The abort rule, read before the verdict: (1) none, no crash, disconnect, stall or illegal move; (2) 0 forfeits either
side (`tools/forfeit_report.py --max-pct 1.0`, rc 0); (3) the banner the pin: `cand-97d86ff+951f59fc6b40` against
`ref-97d86ff`, 8+0.08, Hash 16, concurrency 12 of 12, `noob_3moves.epd`, `{-5, 0}`, the candidate `97d86ff-dirty`,
game 1 of 40000; (4) DEC-363's bins `STANDS` (`adocs/data/S369_bins.txt`): 57 bins, cand/ref sd 0.17 % about -0.50 %,
one `LOW` bin, the last and partial one (2026-12-02 08:40, 73 games as the run wound down, the candidate -2.70 % and
the reference -3.03 %, symmetric), no `RATIO`; (5) to (7) none. Quarters +1.2, +0.3, -1.1, +2.8 Elo, chi-square 0.65,
p 0.88. The record: `adocs/data/S369_sprt.log` (`tools/trim_console.py --summary` over the console, which it holds byte
for byte, no block to drop), `adocs/data/S369_candidate.diff` (the run's `candidate.diff`, blob `951f59fc6b40`),
`adocs/data/S369_bins.txt`, `adocs/data/S369_sprt_mate_pvs.txt`.

### The landing's rebase

The staged tree's diff against `97d86ff` in `fastchess.sh`'s form (`git diff-tree -r -p --binary --full-index`) was
the played `candidate.diff` byte for byte (sha256 `cee05f2d...`) before anything moved. Reset to the base, fast-forward
to `86526f3`, `git apply --3way --index` of the saved diff: two overlaps, `adocs/data/README.md` (both sides appended
rows; both kept) and this file (main's stub, replaced by this one as the brief said). `86526f3`'s `src/` equals
`97d86ff`'s, and the rebased `src/` diff is byte-equal to the played one (sha256 `eb5b91bc...` three ways); `chesso
bench` 4586026. No `git stash`.

### Findings

- **`test_mate_pv`'s KRvK cell, a measured trade.** Line 244 of `S145_mined_set.tsv` (game 4411),
  `2k5/5K2/3R4/8/8/8/8/8 w - - 3 104`, cold, Hash 16, `go nodes 150000`: at 97d86ff the first completed mate iteration
  is depth 12, `mate 9`, at 107648 nodes (17-ply line); on this tree depth 14 completes at 27479 nodes on cp 3068 and
  depth 15 does not finish inside 150000, so no completed iteration scores a mate (`bestmove f7e7` on both). Swept on
  this tree: no mate at 150000 or 200000; the first completed mate iteration is **depth 15, `mate 7`, at 286901 nodes**
  (13 plies, the length mate 7 needs), the oracle's `#+7` (S122's reading of this cell), where 97d86ff printed `mate 9`
  (`adocs/data/S369_goldens.txt` section 11: the driver, the commands on both binaries and their output). The same
  direction as first-mate's old second row (9 -> 12): with mop-up on, a mate in a won lone-king ending is announced
  later and shorter, while conversion is better -- 759 -> 862 of 984 fresh starts, KRvK 157 -> 199 of 200, KBBvK 102
  -> 126 of 126, KBNvK 22 -> 63 of 184 (`adocs/data/S369_conversion.txt`). The cell moved to line 101 at 40000 by its
  script (above); recorded as a trade, not a defect.
- **Five `Incomplete mating PV` warnings, all the candidate's: DEC-122's documented short-line class.** fastchess's
  `-check-mate-pvs` warns when a mate score's `pv` is shorter than the claimed distance needs; specs.md and MANUAL.md's
  `pv` row promise a mating line that reaches the mate "or it is left short, and never wrong". Three searches in three
  games (one a rook against a bare king): against Stockfish at 5000000 nodes one distance equal and four longer, none
  shorter; every line legal; none reproduces cold on either binary, game 11474's reproduces warm. The candidate 3
  games of 19698, the reference 0, against 0.57 per 10000 side-games pooled over fourteen earlier runs (P(>=3) 0.10);
  part A 0 and 2, part B 2 and 8, S296 3 and 1, S136 2 and 1. No wrong score; no defect
  (`adocs/data/S369_sprt_mate_pvs.txt`).

### The mutant, re-run by the tool on the landing tree

`tools/mutation_check.py` refuses anything but a clean linked worktree at its own HEAD, and MU01 exists only in this
uncommitted tree, so the fixture was a throwaway git repository outside chesso's (no commit in chesso's repository):
the staged tree (`git write-tree` 92ec0c93) plus `tests/doctest`'s v2.4.11 files as its one commit, a linked worktree
of it configured Release with ccache, removed after. `CLANG_FORMAT_MAJOR=22 python3 tools/mutation_check.py
<fixture>/tools/mutants <fixture> --only MU01`: baseline green, 64 tests, bench 4586026; **`MU01_mopup_weights_zero
killed fast 4/64 bench moved 206.3s`**, mutation score 1 of 1. The cases that caught it include both of
`test_conversion`'s (`CHECK( game.mate )`), "mop-up is live at the shipped weights", the anchors and `QUIET_ROOK_EVAL`
cases, and first-mate's narrowed-window case. The first attempt was refused before any mutant (`the unmutated worktree
is red: 1 of 64 failed (test_clang_format_script)`): DEC-146's `CLANG_FORMAT_MAJOR=22` had not been exported.

### Section 9's goldens, run at the landing: every one holds

The goldens the first pass left to the coordinator (`adocs/data/S369_goldens.txt` section 9), run on the rebased tree
by one agent as the machine's only user, every command and its output in `adocs/data/S369_section9.txt` and a
summary as that file's section 10. **None moves, none needs a ruling, no test was edited.** `EXACT_FLOOR` 157:
shipping 167, weakened 155, the gate at `RfpMinPly` 1 red. `MATE_IN_THREE_FLOOR` 11: m3 12 of 24 shipping, 11
weakened (S083's shape, the floor not separating `RfpMinPly` 1, as before). `short_line_ceiling` 2, 13, 4, 1, 3, 3 over
the thirteen grids and with S369's (`adocs/data/S369_sweep_s170.txt`, identical cell for cell to
`S124_partA_sweep_s170.txt`); the S170 budgets byte-identical. `capture_mates` rows at 8, 8, 10, 12 with their labels;
`mate_the_extra_ply_hides` mate 4 at 7 to 12; `mate_probcut_hides` the landed row at depth 10; `LATE_CAPTURE_*`
exactly; `truncation_positions` the landed four; `cell_truncation_positions` the landed row (S124's plants patch
regenerated by context: its context carries mop-up at zero and the tuner's box call moved to `tuner_optimiser.hpp`);
`LazyEvalMargin` 275 picked at K 1.2171 and 1.3270; the five census floors 2.0 to 2.2 times under the census. Every
output is part A's but for timings and one doctest line number. S369's grid is not added to `test_mate_carry.cpp`'s
`--ceilings` command: it moves nothing and equals part A's, left to the coordinator.

### Documents (DOCS)

- `adocs/specs.md`: the evaluation row's S369 sentence now carries the verdict (H1, Elo +0.78 +/- 3.30 over 19696
  games, `S369_sprt.log`, a zero in adjudicated play); the "absent, evaluation model" row no longer lists mop-up as at
  the identity ("Endgame scale factors are present ... at the identity ...; mop-up ... is not absent since S369").
  Every other mop-up sentence in it was read: history, or already S369's wording.
- `DEV_MANUAL.md` checked: S340's clang paragraph said `mopup_terms()` sits behind a false `mopup_live`; it now says
  that since S369 `mopup_live` is true and only `scaled_taper()` is left so. The DEC-142 table's S369 rows stand.
- `MANUAL.md` checked: it names no evaluation term, weight, mop-up or conversion behaviour, and no option or output
  moves, so it does not change.
- `adocs/data/README.md`: rows for the run's record and the landing's readings.

### DEC-141's second tier, on the rebased tree

- `CLANG_FORMAT_MAJOR=22 OUT=.tuning/coord/S369/gate_extra/run tools/gate_extra.sh`, detached, 2026-12-02:
  **`GATE-EXTRA-FAILED: prose`, every other stage ok**: citations ok; debug ok, 415 s (the six Debug binaries, 100 %);
  sanitize ok, 1066 s (65 of 65 under the sanitizers, no runtime error, both builds' bench 4586026, INV-6 across
  builds); perft ok, 85 s (2 of 2); clang ok, 488 s (65 of 65 in `build-clang` and in `build-clang-tune`). **The prose
  stage's one flag is not this step's**: `tools/plan_prose_check.py --prose` flags `adocs/plan.md`'s sentence "...
  is planned as S361 to S366, and S367 studies what ..." (S367 is done), and exits 1 the same way on the main checkout
  at `86526f3`, clean; this step does not touch `plan.md`. The coordinator's to fix.
- The Debug self-play, `DEV_MANUAL.md`'s command with `build-debug/src/chesso` (Debug, built from this tree by the
  stage above) on both sides, 4 rounds at 4+0.04, `-repeat -concurrency 8 -recover -check-mate-pvs`, `-log ...
  level=trace engine=true`, outputs under `.tuning/coord/S369/selfplay/`: **8 games in 16 s, `grep -c Assertion` 0
  in the log and 0 in the console, 0 `disconnect`**, no crash or illegal move; 6 mates and 2 threefold repetitions.
  Owed by the letter of DEC-141 (1) or not (the change is in the evaluation alone), run because it moves the tree.
