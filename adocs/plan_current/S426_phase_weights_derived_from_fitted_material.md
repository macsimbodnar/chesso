id:         S426
goal:       the game-phase weights are derived from the engine's own fitted material values, at one definition both sites read, and the change is decided by SPRT (the owner, DEC-413)
accepts:    (1) the derivation is stated before any game: which fitted values it reads, the formula, the rounding, and what it gives, written by a script under `adocs/data/` that reads the tree's tables; (2) `phase_value` in `src/eval_tables.hpp` and `men_in_phase_units` in `src/evaluation.cpp` come from one definition, and what moves with it is listed by tool: the taper's total, S124's endgame cell boundaries, the mop-up gate, the tuner's phase column and the phases stored in the corpora; (3) if the derived weights equal today's, the step proves the change neutral (INV-6) and records the origin; otherwise one SPRT with non-regression bounds pre-registered under DEC-143, the three outcomes and the abort rule stated, the Debug self-play and the mutation pass DEC-141 asks where the evaluation's accumulators change; (4) on H0 nothing lands and the question returns to the owner with the reading; (5) the fit of the weights is carried to phase three by name in `adocs/plan.md`; a zero is recorded as zero
touches:    src/eval_tables.hpp, src/evaluation.cpp, src/evaluation.hpp, tools/, tests/, adocs/data/, adocs/specs.md, DEV_MANUAL.md
excludes:   a fit of the weights by the tuner, which is phase three's; any other evaluation term
decisions:  DEC-413, DEC-084, DEC-105, DEC-143, DEC-141
closes:
paused_by:
author:     Opus 5.5 subagent, briefed by the coordinator (DEC-185): part one written 2026-12-17 in the worktree `chesso-s426`, nothing built; round two the same day on S411's tree
done:

## Why

S385's finding on `phase_value`: `{0, 1, 1, 2, 4, 0}` has been in the engine since S009, no fit has touched it and
nothing states where it comes from, against DEC-084 as amended by DEC-105. The owner ruled on 2026-12-10 that the
weights are derived now from the engine's own fitted values and fitted in phase three (DEC-413).

## Order and price

After S126's landing, since the derivation reads the refitted values and the SPRT's reference is the landed
engine; before S386. One step and, unless the weights come out equal, one SPRT.

## Three landings (the coordinator's ruling, 2026-12-17)

So that nothing rides with the match, the step lands in three commits, stacked:

- **A, the neutral change.** One definition of the phase, the tools and tests written in T, this file moved here with
  its record up to the neutral readings. `No functional change` by INV-6. It lands whatever the match says.
- **B, documents only, before the first game.** The derivation script and its output, the pre-registration,
  `adocs/data/S426_sprt.sh` with `ref` A's commit, the README rows, S462. Nothing in it is red on the tree without
  the weights; `test_s426_phase` is not in it.
- **C, the weights, the candidate.** `phase_value` and `GAME_PHASE_MAX` in their two files, the tests and goldens
  they move, the tools that follow, the `test_s426_phase` entry. The match plays C's tree against A; on an H1 C lands.

## Work, part one (2026-12-17, nothing built): the neutral change

**One definition (accept (2)), the neutral change.** `men_in_phase_units()` reads `phase_value`. A static_assert
holds `GAME_PHASE_MAX` to the start's sum, another holds a knight and a bishop to one weight, `MINOR_UNITS`. The
mop-up gate is "more units than a minor, knights alone excepted" and the endgame cells' column is `d <= 0`,
`d <= MINOR_UNITS`, more; at today's weights both are today's code. The tools' bounds are written in T:
`tuner_trace::truncation_bound()` and `test_eval_trace`'s `plain_bound` as 3 (T - 1) / T and
(T F - 1) / (T F), bit-identical at 24; `truncation_scan`'s usage line computed; `datagen`'s five bands over
0..T; `feature_audit`'s occurrence bands and its KBN identity computed; `error_profile.py`'s bands as shares of
its total. `S192_anchors.py` reads `phase_value` and the total from `src/`: 10 of 10 on its base, S411's tree on
`e3d8f988`, and on A, by `git archive` of each. Comments that stated 24, 23/24, 3071/3072 or 69/24 as current are
written in T. Expected INV-6: bench 4299093, `search_bench`
identical at depths 9 and 12 against the parent (part two, N3 and N4).

## Work, part one: the derivation and the weights

**The ruling.** The coordinator's, under the owner's delegation and his to reverse (DEC-447 as drafted): the design's
recommendation, `phase_value {0, 2, 2, 3, 6, 0}` and `GAME_PHASE_MAX` 40, written as literals with their origin.
**Holding the total at 24 is refused**: 24 is the sum of the vector under question, and DEC-134 says "Units are not
exempt by name". **The rule for the total was stated after the scan was seen**: the smallest T at which every count
of men keeps its share within one step, 1/T. So the whole scan, T 12 to 64, is printed in section 4 of
`adocs/data/S426_phase.txt`, and every measure there singles out 40. The half read decides
the result: the same rule gives 40 on the mean of the two halves, the one used, 18 on mg alone and 22 on eg alone;
the script's docstring says both.

**The derivation (accept (1)).** `adocs/data/S426_phase.py`, stdlib only, reads the tree's `src/eval_tables.hpp`
and `src/evaluation.cpp` (or a fitted header). A man's worth is its define plus the mean of its piece-square cell and
of its mobility cell, the mean of the two halves, by occupancy over S126's fixed set (20055 positions, every 64th
row; the file is machine-local, its sha256 in the output). Each type's share of the start's worth: N 0.04875,
B 0.04999, R 0.07541, Q 0.15169. Rounded at T = 40 that is `{2, 2, 3, 6}`; T x share N 1.950 B 2.000 R 3.017
Q 6.068. Pawns and kings are 0 by the phase's definition. The uniform means, which need no positions, give the same
vector, and so do the five other fitted headers read beside the tree (S457's density fit among them).
`S426_phase.txt` is its output at `e3d8f988`, the same as at `c144ffa3` but for the two header lines: nothing
it reads moved between them. `--check` reads the tree alone and exits 1 unless the tree is the
derivation, `men_in_phase_units()` reads `phase_value` and `tools/error_profile.py`'s copy of the total is the
tree's; `test_s426_phase` runs it in the fast label (under 0.1 s), in C. It needs no machine-local file.

**What moves with the weights, by tool.**

| site | moves to | how it is held |
|---|---|---|
| `phase_value`, `GAME_PHASE_MAX` | `{0, 2, 2, 3, 6, 0}`, 40 | the static_asserts, `test_s426_phase`, "weights the pieces the tables expect" (2, 2, 3, 6, 12) |
| the taper, `scaled_taper()`, tempo | over 40; the int32 assert reads 380.9 M of 2147 M | symbolic, compile-time |
| mop-up's domain | unchanged: KR 3, KBB and KBN 4, KQ 6 in; KB and KN 2 out; KNN out | `endgame_cases` now holds KNvK and KQvK too |
| the endgame cells' column | KBNvKR 0 -> 1 and KQvKBN 2 -> 1 for the strong side; inert, every cell at F | `endgame_cases`, the walk's `PHASE_UNITS` |
| the tuner's phase | from the trace, 0..40 in `uint8_t` | `load()` range-checks the stored column only, so 0..24 corpora still load |
| stored corpus phases | unchanged files; `feature_audit` counts them as disagreeing | expected, not regenerated |
| `datagen`'s bands, `feature_audit`'s, `error_profile.py`'s | 0-7 ... 32-40; seven bands of T/6; 37, 24, 12 | computed from the total |
| the truncation bound | 117/40 = 2.925, off F 2.950 | `truncation_bound()`; the pins are re-picked (goldens) |
| S192's anchors and the lazy bound | 316, 765 / 804, 1314, 258, -621, -667; 504 | `S192_anchors.py`, `adocs/data/S426_goldens.txt` |
| `S385_provenance.py`'s note on `src/eval_tables.hpp` | the origin named | the `.tsv` not regenerated, S126's precedent |

**Tests and mutants (DEC-141).** New: "the phase is both sides' men in the walk's phase units" (`test_eval_model`,
the engine's `game_phase()` against the walk's own units over S101's and S124's populations and the endgame cases;
both ends and more than half the phases seen); KNvK, KQvK, KBNvKR and KQvKBN in `endgame_cases`. The mutants, under
`.tuning/coord/S426/mutants/`, each applied to the weights tree, with what must kill it:

| mutant | killed by |
|---|---|
| PM1 one weight changed (queen 7, total 42) | "weights the pieces the tables expect"; also the one-definition test and `test_s426_phase` |
| PM2 `men_in_phase_units` back on its own literals (1, 1, 2, 4) | "the walk and the engine count the endgame family by hand" (KRvK leaves mop-up) |
| PM3 the total off the sum (41) | the static_assert, at compile time |
| PM4 the gate back on the literal 2 | "the walk and the engine count the endgame family by hand" (KBvK, KNvK enter) |
| PM5 the column back on `d == 1` | the same case (KQvKBN's column) |

PM2 is an equivalent mutant on the neutral tree, where the literals are the weights: no test can kill it there.
The Debug self-play (four rounds at 4+0.04, `grep -c Assertion` 0) runs in part two on the weights tree;
`tools/gate_extra.sh` runs at the close, after the goldens.

**The goldens.** Every golden the weights move is listed with its script in `adocs/data/S426_goldens.txt`. The
anchors are derived here, by `S192_anchors.py`, reproduced at the old weights first. The goldens a build
derives (the truncation pins, the coverage blocks, the fixture's, the mate rows, the floors, the S170 grid) are
derived after the H1, on the played tree, as S126's were; part two's suite run names which go red on the candidate,
and a red outside that list is a finding. **This departs from S369**, which derived every golden before its match.
The reason: they need builds and hours, and on H0 nothing lands.

**Findings.**

- Rows the design missed: `feature_audit`'s KBN identity ("11 mg - eg, at phase 2"); `test_eval_model`'s colour
  case thresholds 6 and 22; `test_eval_trace`'s and `src/evaluation.hpp`'s current-tense arithmetic in comments;
  `build_release.sh`'s and `DEV_MANUAL.md`'s "25 values of `game_phase()`" (the PGO workload reads S018's stored
  column, so it is unchanged); `S385_provenance.py`'s note; the "phase 1 to 23" wording of the coverage programs and
  `tests/test_eval_positions.hpp`, which goes with their re-derivation.
- Not this step's, filed as S462, a filler under DEC-171: `tools/error_profile.py --from-raw` and
  `adocs/data/S379_classify.py`'s `md_phase_band` read stored phases with the tree's total, so a raw file written at
  24 is banded wrongly at 40 (`S018_raw.tsv`, `S028_raw.tsv`, S379's readings). Historical evidence, not re-run.
- Budgets that may go red at 40, read by the suite: `test_tuner_gradient`'s threats plant (its pawn cell's
  middlegame row stood at phase 2 of 24) and the endgame plant's mop-up halves.

## Pre-registration (DEC-143), written before any game

The script is `adocs/data/S426_sprt.sh`, in S369's form; its header is the whole pre-registration.

- **The pair.** C, the weights, staged in the worktree on B's commit, against A, the neutral commit: `ref` in the
  script, DEC-254's dirty-tree form. B changes no file an engine is built from, so the candidate's engine is C's
  tree and the reference's is A's. `fastchess.sh --nonreg`: `{-5, 0}` nElo, alpha = beta = 0.05, 8+0.08, Hash 16,
  `noob_3moves.epd`, concurrency 12.
- **The price**, the nElo formula at `{-5, 0}` and the 2110 games an hour `.moltke.local.md` measured at 8+0.08 on
  `noob_3moves.epd` (DEC-190): the worst case, the truth at the midpoint -2.5, 41861 games, 19.84 h; at 0 nElo, a
  bound, 25591 games, 12.13 h, and the same at -5. The cap is 20000 rounds, 40000 games, 18.96 h, so a truth near
  the midpoint can end without a verdict. Night start (DEC-155). Watcher ceiling 144000 s.
- **The offline reading, deciding nothing.** Before any refit the new weights fit the project's data slightly worse:
  the tuner at zero epochs on S126's fixed set reads the validation error 0.075122 at A and 0.075150 at C (train
  0.079861 and 0.079883), part two's N5 and W4. The games decide; the reader of an H0 should know it was there.
- **The A/A pins.** 2026-11-12's: kernel 7.2.15-76070215-generic, fastchess alpha 1.8.1 20260720-daa3ea2, the
  book's sha256, `fastchess.sh` unchanged since `ba1cad68` (from `7214ce5` to A, `eb042c43`). The script refuses
  if any moved.
- **The abort rule.** S369's seven clauses: a crash, disconnect, stall or illegal move; forfeits over 1.0 %; a
  wrong banner; foreign load by DEC-363's bins; power, a hang or a reboot; the 40 h ceiling; the owner's stop.
  Nothing is stopped on its figures.
- **The three outcomes.** H1: the weights land with their origin, after the goldens are derived on the played tree;
  the fit goes to phase three by name (accept (5)). H0: nothing lands but the record; the question returns to the
  owner (accept (4)); A has landed already. No verdict: nothing lands until the owner rules. The commit that closes
  the run, the landing or the record, carries DEC-220's block in every case.
- **Open defects (DEC-171).** The fillers of `plan.md`'s Open list at REF, named in the script's header, S361,
  S363, S366, S462 and S463 among them. None changes what the engine plays.
- **When.** At night, after the owner answers on S457. **If S457 is played first and lands, A is rebased onto it as
  the new REF, the derivation is re-run on its tables and part two is run again, before this match**; a different
  vector is a new pre-registration.
- If the base moves before the match, the diffs are rebased and part two re-run; `ref`, the benches and the code
  lines are the only lines of the script rewritten, each change recorded here first. Every other sha in the script
  is written as REF or HEAD.
- Two lines were filled in after writing, before any game: `ref` `eb042c43`, A's commit, and `cand_bench`
  5076422, part two's bench of C's tree in both builds (W3).

## Part two, W1 on C: the reds, one by one (2026-12-17)

`ctest -L fast` on A + B + C, `p2_drive.sh` (`.tuning/coord/S426/`), in three runs: the first stopped at N1 on
`test_register`, the coordinator's bookkeeping, which the driver then regenerated for each suite; the second read N0
to N5 green on A, bench 4299093 in both builds and `search_bench` identical at depths 9 and 12, and stopped at W1 on
`test_s368_bounds`; the third, from W1, ended `RUN-DONE`. The same reds in both builds. Every red below is a check
that compares the tree with a number; none is a weakened assertion, and none is edited for the match.

| entry, case | line | read against asked | what it is |
|---|---|---|---|
| `test_eval_trace` "the pinned positions reach the truncation bound" | `difference > past` twice, `worst > top` | the pins sat at 69/24; the top is now 117/40 | golden: `truncation_positions`, re-picked by `S083_truncation_pick.py` over `truncation_scan --min 2.8` |
| `test_eval_trace` "the smooth score is within the truncation bound of the exact one" | `worst > 2.8` | the same pins | golden, with the pins |
| `test_eval_trace` "the factor's integer arithmetic is reconstructed at cells that move it" | `worst_scaled > plain_bound + LATTICE_MARGIN` | the off-F maximum is now 2.950 | golden: `cell_truncation_positions`, `S124_phase1_plants.sh`'s forced build and `truncation_scan` |
| `test_search` "pruning does not hide a forced mate", row "mate probcut hides, depth 9" | `REQUIRE(result.mate_found)` | no mate at depth 9; asked a mate in 5 | golden, not a defect (W1m): C reports the mate in 5 at depth 8 and from 10 to 14 and misses it at 9 with ProbCut off too; A reports it from 8 to 14. The row is re-mined by `S277_mine_mate_row.py` in guard mode against B04, as at S125, S101 and S126; Stockfish's word is in the record, `#+5` for Black at 5000000 nodes |
| `test_engine` "a narrowed window still finds a mate that appears mid-search", row `3rk2r/2P3P1/8/8/8/4K3/8/8 w k - 1 2` | `iterations[first_mate_depth - 2].kind == "cp"` | the mate first appears at 8; asked 9 | golden (W1f): `S369_first_mate_mine.py` on C exits `S369-FIRST-MATE-DONE`, row 1 reproduces 5 and 9, and row 2 is re-picked as `r4k2/R7/8/8/8/8/4K3/1R6 w - - 1 2`, `d8:cp1575 d9:mate5 d10:mate5`, its line 9 plies and checkmate by python-chess, Stockfish `#+5` at depth 20 and at 5000000 nodes: `{"r4k2/R7/8/8/8/8/4K3/1R6 w - - 1 2", 5, 9}` |
| `test_tuner_gradient` "a planted vector comes back: threats" (and its plant entry) | `fabs(fitted - value) < 0.5` | `threat_king` cell 1105 at 3.764, planted 3 | a budget, not a golden (DEC-331 (15)), raised, the tolerance unchanged (W1p): green at 128000, 192000 and 256000 epochs, so 128000 is the smallest measured green |
| `test_tuner_gradient` "the fit holds the eight mobility levels still under --hold-levels" | `fabs(level_shift(level, plain)) / columns > 0.01` | the knight endgame level walks 0.00526 a column; the held sum is 9e-14 | not a golden: the case's precondition that the plain fit walks each level. Its 300 epochs are a budget, raised, never the 0.01 (W1p): at 600 the smallest plain walk is 0.179 a column, at 1200 0.110, the case green at both, so 600 |
| `test_s368_bounds` | `FAIL S126_refit.py's snippets: ... ('#define GAME_PHASE_MAX 24')` | the source holds 40 | owed text, see below |

**`test_s368_bounds`, owed at the H1 landing.** Its guard is `adocs/data/S126_refit.py`'s `SNIPPETS`: each source line
whose arithmetic `bounds` repeats must still be in the source, so a stale reading is refused. The only
`GAME_PHASE_MAX` arithmetic there is `endgame_factor_numerator` (DEC-380): 128 x T x (2 x `stage_one_with_mopup` + 15
x the dearest piece), strictly under `INT32_MAX`. S368's own four bounds (`psqt_bound`, `stage_one_bound`,
`stage_one_with_mopup`, `mobility_bound`) do not read T and do not move. The proved bound does move: at the tree's
29612 and the queen's 1011 the numerator is 228523008 at 24 and 380871680 at 40, 10.6 % and 17.7 % of `INT32_MAX`; the
source's `static_assert` holds at 40 (C compiles). The edit, two lines of `adocs/data/S126_refit.py`:

- in `SNIPPETS`: `("src/evaluation.hpp", "#define GAME_PHASE_MAX 24"),` -> `("src/evaluation.hpp", "#define GAME_PHASE_MAX 40"),`
- `PHASE_MAX = 24` -> `PHASE_MAX = 40`

then `python3 -I -B adocs/data/S368_bounds.py --self-test` and `S368_bounds.py enumerate HEAD --tree .` green.
This site was missed by part one's list of what moves with the weights; `S426_goldens.txt` section 2 now has it.
The driver allows this entry red by that one line and the `self-test: 1 failures` tally; any other line stops it.

**Part two's other readings.** W2: `clang-format` clean, `S426_phase.py --check` green on C. W3: bench **5076422**
in both builds. W4: the held-out error at zero epochs, 0.075150 on C against 0.075122 on A (the pre-registration
says what it means). W5: the Debug self-play, 8 games, `Assertion` 0, `disconnect` 0. W6: the five mutants killed as
tabled above (PM3 by the build). W7: the restored tree green, bench 5076422. W8: `S426-MOBILITY positions 400 men
2796 differ 0 refused 0 agree`.

**What the H1 landing owes**, each by its script or edit, then the TESTS gate in both builds and `gate_extra.sh`:

1. `test_eval_trace`'s truncation pins: `truncation_scan --min 2.8` over S083's corpus and `S083_truncation_pick.py`;
   the cell pins by `S124_phase1_plants.sh`'s forced build and `truncation_scan`; the current-tense 2.875 of
   `test_eval_trace.cpp` and `DEV_MANUAL.md` becomes 2.925 with them.
2. `test_search` "pruning does not hide a forced mate", the ProbCut row: `S277_mine_mate_row.py`'s six commands,
   guard mode, B04 built from the played tree.
3. `test_engine` "a narrowed window still finds a mate that appears mid-search": row 2 becomes
   `{"r4k2/R7/8/8/8/8/4K3/1R6 w - - 1 2", 5, 9}`, the pick above, with its history line.
4. `test_tuner_gradient`: `threat_king`'s budget 96000 -> 128000 and the hold case's 300 epochs -> 600, each with its
   measurement in the comment; no tolerance and no floor moves.
5. `adocs/data/S126_refit.py`: the snippet and `PHASE_MAX`, 24 -> 40, as above.
6. The rest of `S426_goldens.txt` section 2, each by its script; any red not in this list is a finding.
