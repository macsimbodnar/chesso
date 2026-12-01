id:         S124
goal:       the endgame half of the score is scaled toward a draw by what is actually on the board, and won lone-king and specialised endgames are scored so the stronger side converts them
accepts:    an SPRT verdict, recorded whatever it is; the factor scales **only the endgame half** of the tapered score and not the whole score; each case -- strong-side pawn count, opposite-coloured bishops, and the mop-up and specialised-endgame cases this family gains (DEC-258) -- is screened separately before the family's one SPRT (DEC-259), and a case the corpus barely holds is screened on a tool-labelled position set instead (tablebase WDL or Stockfish through python-chess, never the agent's reading, CHESS rule), because the surveyed record shows several such cases measuring zero and being removed again; mop-up is shown to convert: won lone-king positions, labelled won by a tablebase, are mated by the engine in self-play at a fixed node budget within a move bound stated before the run; every constant is fitted (DEC-084); the existing insufficient-material draw detection is not duplicated by this and the step says how the two divide
touches:    src/evaluation.cpp, src/evaluation.hpp, src/eval_tables.hpp, src/eval_trace.hpp, tools/tuner_trace.hpp, tools/tuner_groups.hpp, tools/tuner_layout.hpp, tools/tuner_optimiser.hpp, tools/tuner.cpp, tools/feature_audit.cpp, tools/audit_design.hpp, tools/truncation_scan.cpp, tools/eval_spread.cpp, tests/CMakeLists.txt, tests/test_evaluation.cpp, tests/test_eval_positions.hpp, tests/test_endgame_positions.hpp, tests/test_eval_model.cpp, tests/test_eval_trace.cpp, tests/test_tuner_gradient.cpp, tests/test_tuner_groups.cpp, tests/test_tuner_box.sh, tests/test_audit_design.cpp, tests/test_walked_counts.hpp, adocs/data/S101_gradient_rows.cpp, adocs/data/S310_adagrad_step.cpp, adocs/data/S122_screen.py, adocs/data/S083_truncation_pick.py, DEV_MANUAL.md, tests/test_search.cpp, tests/test_mate_pv.cpp, adocs/data/S192_anchors.py, adocs/data/S123_coverage_rows.cpp, adocs/data/S125_coverage_rows.cpp, adocs/data/S101_coverage_rows.cpp, .tuning/verify_fit.py, tests/test_mate_carry.cpp, tests/test_mate_breadth.cpp, adocs/data/S170_cases.tsv
excludes:   tablebases, which are S129; the 50-move decay, which is a separate small term in the reserve; the complexity term, which is S266
decisions:  DEC-071, DEC-084, DEC-258, DEC-259, DEC-350, DEC-358, DEC-362, DEC-363, DEC-364, DEC-365
closes:
blocks:
paused_by:
author:     the coordinator; phase 0 (research pass) by an Opus 5.5 subagent, briefed by the coordinator, 2026-11-03
done:       2026-12-01, closed at part B by DEC-364 (the record is the commit that moves this file): three {0, 5} SPRTs at 8+0.08, each H0 -- family -13.23 +/- 8.24 / 3310 (`7f3acee`), mop-up alone -0.27 +/- 2.95 / 24760 (`390a043`), F1's three cells alone -2.69 +/- 4.48 / 11358 (this commit), the last two pooled over two segments under DEC-362; part C (F2 alone) not played, recorded as not measured; factor on E1 alone, LONE divides it from the draw detector; cells screened in three parts with the tablebase guard (F3 refused); P1 862 of 984 within 100 plies; ships the identity, bench 4707943, mop-up at zero (DEC-365); 13 cells and mop-up's 6 free for S126; no src/ change at the close, tier 2 not owed; DEV_MANUAL.md and MANUAL.md read, unchanged; plan_prose_check all modes and gate_extra prose+citations clean; both gated builds green in the coordinator's gate.

## Amended 2026-10-08, DEC-259: screened offline, one SPRT for the family

**Scope gained 2026-10-08 (DEC-258):** mop-up -- the defending lone king
driven toward the edge, or toward a corner of the bishop's colour for king,
bishop and knight against king, the attacking king brought closer (CPW
*Mop-up Evaluation*) -- and specialised endgames beyond the two scaling
cases, each from a description (Grant 2020's scale factor for
opposite-coloured bishops and unwinnable material; Stash's changelog v26,
v30, v31, +3 to +9 a case). DEC-138 had deferred these on the premise that a
network would supersede them; DEC-179 removed it.

Each term -- and each part this file used to give a verdict of its own --
is first fitted with every other constant frozen and kept only if it lowers
held-out loss on S082's fixed validation set by more than the margin the
pre-registration states; a term that fails is recorded with its figures and
does not enter the match. The survivors ship under **one** `{0, 5}` nElo SPRT
for the family, with DEC-143's worst case and abort rule pre-registered. On
H0 or no verdict the family is bisected along a partition written in the
pre-registration, each part its own SPRT. Where this file names
`tools/eval_model.hpp` or `test_eval_model` as the tuner's mirror of a term,
S262's trace and its exact-reconstruction test discharge that clause once
S262 has landed. S263 built no per-side attack set, since no term read one;
a term here that needs one builds it once per evaluation. S039 read H0 (record `ca578de`,
revert `74d0adf`): the lazy shortcut and the clamp are kept. S122's design
waits on the owner's amendment before S121 starts (DEC-258), and that
amendment binds here.

## Why this is high on the evaluation block

It is a group every surveyed engine ships and chesso ships **none** of, it is
cheap, and it is low-risk. That coverage gap is the whole argument: the
2026-09-04 literature check confirmed that Ethereal, Berserk, Weiss and Stash
all have endgame scaling and that chesso has none of it, and CPW has no page
pricing the group. **Four Elo figures this paragraph used to open on carried no
source through two searches and are deleted (DEC-203)** -- one for a
drawish-endgame factor, two for scaling by strong-side pawn count and one for
the change from scaling the whole score to scaling only the endgame half. What
replaces them is traced and much smaller: **+1.09 to +3.94** for the additions
this step builds (section 1). The order this step sits in never rested on the
deleted numbers; it rests on the gap, and the expected size is single digits.

The warning is the shape of the tail. One engine measured **+0.94, +0.29,
+0.18 and +0.11** for further opposite-bishop special cases and **removed them
as neutral simplifications** -- three removals, all traced with URLs in
section 1, over 35 to 80 thousand games each. The numbers are quoted for their
*shape*, which is the point being made: the tail of this group measures at the
resolution limit of any harness this project can afford. Build the two that
pay, measure, and stop -- do not build the matrix.

`specs.md` records that the endgame is the cheapest phase per move in chesso's
own error profile and that DEC-033 found endgame errors the least
depth-fixable. That is an argument for this step, not against it: what is least
fixable by searching deeper is exactly what has to be fixed by knowing more.

## Technical details (SOTA research, 2026-09-13)

S186's enrichment pass, DEC-097 as amended by DEC-137. Every figure carries a
URL or the word **unverified** with what this pass searched. Citations into
code name a symbol and no line (DEC-135). Every engine record read below is a
commit message, a pull-request body, a changelog entry, a release note or a
forum post -- never a source file and never a table (DEC-016).

### 1. State of the art

**The group has no wiki page that prices it and the 2026-09-04 check said so;
that is unchanged.** Searched this pass: CPW has no page describing endgame
scale factors as an evaluation technique with a figure -- the material-draw
material is under *Material* and carries no number, which the review recorded.
The definitions this step implements therefore come from the engine record and
are read for form only.

**The tail figures are all four traced, and the tail is three removals, not
four cases.** Ethereal commit messages, reachable through
https://api.github.com/search/commits?q=repo:AndyGrant/Ethereal+Remove+SCALE
and https://api.github.com/search/commits?q=repo:AndyGrant/Ethereal+scaling
(fetched 2026-09-13). Commit messages only.

| this file quoted | traced to | figure as the message states it |
|---|---|---|
| +0.94 | commit 8db27ad52de3e0d029d3a122b4f22e17d099ce37, 2018-07-18, "Remove SCALE_OCB_TWO_KNIGHTS (#61)" | **+0.94 +/- 2.36** at 10.0+0.1s Hash 8MB, 35725 games |
| +0.29 | commit b314d7a037679ae8b0e513016218af12f1d8e007, 2018-08-30, "Remove SCALE_OCB_GENERAL (#71)" | **+0.29 +/- 1.83** at 10.0+0.1s, 59090 games; **+2.37 +/- 2.80** at 60.0+0.6s, 20200 games |
| +0.18 and +0.11 | commit 874e509ea284520c450159d3924ce09e2cc453a2, 2018-08-26, "Remove scaling for OCB with 2 Rooks" | **+0.18 +/- 1.71** short, 66670 games; **+0.11 +/- 1.39** long, 79950 games |

**Correction to this file's wording, from the trace.** The paragraph above used
to name a rating band and "four further opposite-bishop special cases", and
both halves of that were wrong. There are **three** removals, not
four: +0.18 and +0.11 are the short and long halves of the same one. And the
rating band had no source -- these are mid-2018 Ethereal commits and no fetched
source gives that engine's rating at the time -- so the band is deleted
(DEC-203) while the four numbers stay with their URLs. What the row establishes
is unchanged and is the point the file makes: every one of them sits inside its
own error bar, over 35 to 80 thousand games, at an engine that could afford
them.

**The additions this step builds are traced too, and they are an order of
magnitude below the figures this file used to quote for them.**

| what | figure | source |
|---|---|---|
| Ethereal "Endgame scaling for pawns (#176)", 2021-04-18 -- the strong-side pawn-count case | **+3.80 +/- 2.98** at 10.0+0.1s, 18836 games; **+3.83 +/- 2.76** at 60.0+0.6s, 14772 games | commit d62b0008aaef15bd2f86fdb73358d40ca20148fb |
| Ethereal "Scale eval to draw with a lone minor (#96)", 2019-10-31 | **+2.53 +/- 1.96** at 10.0+0.1s, 49225 games; **+1.70 +/- 1.15** at 60.0+0.6s, 106150 games | commit 725308a1bdf5852d8607ffaf74f5643766b4c30c |
| Ethereal "Evaluate OCB endgames using a scaling factor", 2018-07-10 | **+1.09 +/- 1.65** at 10.0+0.1s; **+2.47 +/- 1.95** at 60.0+0.6s | commit b4b24f48f8605417fcfaff8c06d890609476b2d4 |
| Stash v26, "Added a scaling function for endgames" | **3.94 +/- 3.09** at 60.0+0.6s Hash 64MB, bounds [0.00, 5.00], 20192 games | https://github.com/mhouppin/stash-bot/blob/master/CHANGELOG.md |

**So the four figures this file used to open on are deleted (DEC-203), and the
traced replacements are three to four times smaller.** Searched 2026-09-04 by
the plan review: not located, and CPW has no page pricing the group. Searched
this pass: the two Ethereal commit searches above, the Stash changelog scanned
for each of them (none occurs), and Berserk's scale-related pull requests
(https://api.github.com/search/issues?q=repo:jhonnold/berserk+scale+type:pr --
#271 "Eval Scaling", #274 "Phased eval scaling", #283, #484 "Scale eval on
FMR" at +1.98 +/- 1.58 / +1.45 +/- 1.05; none of the four numbers). Not
located.

**What this does to the step's own argument, stated plainly.** This file used
to open by calling the group "the largest evaluation group in the surveyed
record that chesso has **none** of". The traced record does **not** support the
"largest" half: the traced additions are +1.09 to +3.94, below the Stash ledger
entries that order block 3 (mobility +19.95, passers +22.27, connected pawns
+25.38), and that clause is rewritten above. What the order actually rests on
is untouched -- the **coverage gap**: all four surveyed engines ship endgame
scaling and chesso ships none, which the 2026-09-04 check confirmed and which
needs no number. The step keeps its place on the gap and on the cheapness, and
its expected size is single digits at best. That is an input to the bounds, not to the order; `adocs/plan.md`'s
block-3 sentence gives S124 no figure and so needs no change.

### 2. Shape for chesso

**Departure from the record, stated and load-bearing.** The accepts requires
the factor to scale **only the endgame half** of the tapered score. Every
traced record above scales in its own engine's framing and none of the
messages states which half it multiplies, so the figure this file used to quote
for "the specific change from scaling the whole score to scaling only the
endgame half" had no source and the design choice is chesso's own. It is the right one
here for a mechanical reason: `src/evaluation.cpp` `cheap_score` divides the
middlegame and endgame sums by phase, so a factor on the whole score would
scale a middlegame evaluation toward a draw in a position with a queen on the
board.

The order the accepts fixes -- strong-side pawn count first, opposite-coloured
bishops second -- now matches the traced sizes: +3.80 for the pawn-count case
against +1.09 for the OCB case.

### 3. Implementation sketch

- The factor is applied to the endgame summand before the taper division, and
  `tools/eval_model.hpp` carries the same arithmetic or the tuner fits a
  different function.
- The existing insufficient-material draw detection and this factor must
  divide cleanly: one returns a draw score, the other scales. The step states
  the boundary, per the accepts.
- One case at a time with a verdict each. The record is the argument: three of
  the OCB cases were removed again as neutral, over 35 to 80 thousand games.

### 4. Constants and seeds

**No seeds from any engine.** The scale factors are fitted (DEC-084 and the
accepts). No engine's scale-factor constants seed anything here wherever they
are republished (DEC-105, DEC-134), and no publication about the technique
gives a value, so form (a) is unavailable by fact and not by rule.

Where a starting value is needed it is **(c) the midpoint of a range declared
by purpose, stated as such**: a scale factor multiplies the endgame half, so
its range is 0 (a dead draw) to 1 (unscaled), and the midpoint is 1/2 expressed
in whatever fixed-point denominator the step picks. The denominator itself is
**(b) derived** -- chosen so the factor divides exactly in integers against
`GAME_PHASE_MAX`, and the step writes the arithmetic out.

### 5. Pitfalls

- **The tail measures at the resolution limit.** Three removals at +0.94,
  +0.29 and +0.18 over tens of thousands of games is the record saying that
  the matrix of special cases is not measurable by any harness this project
  can afford. Build the two that pay, measure, stop.
- **A bundle hides a neutral case.** The accepts forbids one, and the traced
  removals are why.
- **Scaling the whole score is a real bug, not a variant.** See section 2.
- **The draw detector and the factor can disagree.** A position the detector
  calls a draw and the factor scales to 40 % of a rook is a contradiction the
  step must not ship.
- **Long control does not rescue this group.** Two of the three traced
  additions are flat or lower at 60.0+0.6s.

### 6. Measurement

One SPRT per case at the S105 regime, bounds stated in advance with the nElo
worst case and the abort rule (DEC-143) -- and sized on **single digits**, not
on the deleted double-digit class. A verdict of zero is recorded as zero and the case
is not kept "because the engines have it"; the coverage argument justifies
*trying* it, never *keeping* it.

### 7. Interactions

- **S129 (block 4, optional)**: tablebases answer the same endgames exactly.
  The step states how the two divide if S129 ever lands.
- **S126 (block end)**: refits everything, including these factors.
- **S039 (before)**: the clamp is on the expensive stage; a scale factor on
  the endgame half is a cheap-stage change and the step says which stage it
  lands in.
- **DEC-033 and `adocs/specs.md`**: the endgame is the cheapest phase per move
  in chesso's own error profile and endgame errors were the least
  depth-fixable, which is the argument for the step and is local evidence, not
  literature.

### 8. References

- - https://api.github.com/search/commits?q=repo:AndyGrant/Ethereal+Remove+SCALE
  -- commits 8db27ad5 (+0.94 +/- 2.36), b314d7a0 (+0.29 +/- 1.83 / +2.37 +/-
  2.80), 874e509e (+0.18 +/- 1.71 / +0.11 +/- 1.39). Commit messages only.
  Fetched 2026-09-13.
- - https://api.github.com/search/commits?q=repo:AndyGrant/Ethereal+scaling --
  commits d62b0008 (#176, +3.80 +/- 2.98 / +3.83 +/- 2.76), 725308a1 (#96,
  +2.53 +/- 1.96 / +1.70 +/- 1.15), b4b24f48 (OCB scale factor, +1.09 +/- 1.65
  / +2.47 +/- 1.95). Commit messages only. Fetched 2026-09-13.
- - https://github.com/mhouppin/stash-bot/blob/master/CHANGELOG.md -- v26
  "Added a scaling function for endgames", 3.94 +/- 3.09 at 60.0+0.6s, bounds
  [0.00, 5.00], 20192 games; the entry also records that a material-key version
  and a material-quantity version were both tried and the simpler one kept.
  Changelog entries only; scanned 2026-09-13 for the four figures this file
  used to open on, none of which occurs.
- - https://api.github.com/search/issues?q=repo:jhonnold/berserk+scale+type:pr
  -- Berserk's scale-related pull requests; #484 "Scale eval on FMR"
  +1.98 +/- 1.58 / +1.45 +/- 1.05. Pull-request bodies only. Fetched
  2026-09-13.

## 2026-11-03: the research pass

Read at the stacked tree `88c6c7a` (HEAD `1bb3080` with the seven fillers S324 to S330 staged), bench 5482277
reproduced: counts, tablebase probes and instructions only, no fit, no match, no timing, nothing under `src/` or
`tools/` changed. Every figure's source is adocs/data/S124_census.txt, by adocs/data/S124_census.sh
(adocs/data/S124_census.cpp, S124_tb_probe.py, S124_twofold_check.py, S124_conversion.py), and adocs/data/S124_cost.txt, by
adocs/data/S124_cost.sh (S124_cost_sink.patch). The census reads the FEN, phase, game and ply columns; the result
column only of S122's prepared training corpus (`.tuning/s122/prepared/corpus.tsv`, 6230857 rows, 137994 games) at its
own K 0.7433, and of the raw qs pool's training games into the tablebase dump. S082's three fixed views of that corpus
(qs, root, pv, 12000 held-out games) are read for counts and their labels are unread; their game ids are read from the
qs view's game column alone. Every "won" or "drawn" below is the Syzygy 3-4-5 tables' through `python-chess`
(TOOLCHAIN.md's tablebase section), on training rows only, **at the row's own halfmove clock**: `probe_wdl` assumes a
zeroed clock and the games ran under the fifty-move rule, so where it reads 2 or -2, `probe_dtz`'s n decides, a win
only when clock + n + 1 <= 100 (python-chess documents that a returned n can mean n + 1 plies, DTZ50'' rounding),
drawn when clock + n > 100, and the rows at exactly 100 counted apart and read in no label. No position was judged
(DEC-023). Revised 2026-11-03 after the coordinator's fast check: the readings below were first taken at a zeroed
clock, games were classified by their qs leaves, the truncation bound and the cell's staleness in a refit were
misstated, and the datagen fix was named wrongly; each is corrected in place. **Two
departures from a reading-only pass, stated:** the raw pools `.tuning/s122/corpus/pool.tsv.qs` and `.root` were read
in place as well, for the rows past the 1000 filter and for the root rows games are classified by; and
adocs/data/S124_twofold_check.py ran about 2600 searches of
head's engine at 100000 nodes -- a census of what the search plays, no game, no timing. The proposal is
`.tuning/coord/S124/decision_draft.md`.

**What exists.** `src/evaluation.cpp` `cheap_score`: `taper` over `board->psqt` plus the pawn pair, one truncating
division by `GAME_PHASE_MAX`, then `board->material` added **untapered**, then tempo's own taper, negated for Black.
Stage two (`evaluate_mobility_and_king_safety`) tapers mobility with threats and king safety with its curve apart,
and `expensive_score` clamps their sum. So chesso has no stored "endgame half": stage one's is `eg_value(psqt +
pawns)`, stage two's are its two pairs' endgame values, and the material is in neither. **That is load-bearing for
the accepts' "scales only the endgame half".** `tools/tuner_groups.hpp` `gauges` holds five material/table directions
null: c onto `piece_value[t]` and c off every square of `psqt_mg[t]` and `psqt_eg[t]` is the same evaluation. Scale
`eg_value(psqt + pawns)` alone and those five stop being null on every scaled row, so the factor would scale an
arbitrary share of a piece's worth (the queen's endgame squares read -234 to -11 since DEC-307's re-anchor) and
`hold_gauges` would pin directions the loss now sees. Scale E1 = `board->material` + `eg_value(psqt + pawns)` and
both halves of every gauge move together: E1 is invariant. **The endgame half the factor scales is E1, material in
it.** What the cases read, all present: `board->bitboards` per piece (ten popcounts give every count a case needs),
`one_colour` (the bad-bishop columns' square colour, so bishop colours are two ANDs), the king squares, `board->phase`
(accumulated, both sides summed), and `src/bitboard.cpp` `is_insufficient_material` (king against king, or a lone
minor against a bare king). Per-side material is not accumulated -- `board->material` and `board->phase` are sums
over both sides -- so a case reads popcounts of bitboards the board already holds; no accumulator is rebuilt and no
piece walked, INV-4 is untouched. **The cost**, adocs/data/S124_cost.txt, the case, its cell and the scaled taper at
forced cells into an asm barrier in stage one, the score the landing's, node counts equal (5482277, 14931387), five
interleaved `tools/perf_counters` runs, spread under 320 instructions:

| sink build, instructions | `bench` | `bench 16` |
|---|---|---|
| eager: every count at every call | +2.554 % | +2.557 % |
| gated: past two pawns a side with a knight or a queen on the board, or not one bishop a side, nothing more read | +1.316 % | +1.264 % |

Stage one runs at every lazy call, the shortcut's included, which is where the cost sits; no cycle, wall or nps
was read. A gate on an accumulated per-side count, or a byte in the pawn entry, is cheaper and unmeasured.

**The cases, by counts** (adocs/data/S124_census.cpp; the first that holds). E1 > 0 makes White the strong side; P
is the strong side's pawns; d its men's phase units (knight and bishop 1, rook 2, queen 4, `phase_value`) less the
other's, so no count moves with a refit; which side is strong, E1's sign, does, and the form below
traces both candidate cells for that reason. DEAD is the detector's; LONE a king alone; OCB one bishop a side on
opposite colours, PURE with no knight, rook or queen, ROOK with one rook each and nothing else; PAWNS the rest with a
strong side. S122's corpus, rows and games; the views and S083's corpus as a share of rows:

| case or proposed cell | rows | % | games | qs view % | root % | pv % | S083 % |
|---|---|---|---|---|---|---|---|
| DEAD | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| LONE | 13274 | 0.213 | 3500 | 0.405 | 0.349 | 1.353 | 0.189 |
| of it mop-up's domain | 9742 | 0.156 | 2087 | 0.311 | 0.281 | 0.596 | 0.112 |
| of that, KBN | 1954 | 0.031 | 212 | 0.050 | 0.047 | 0.068 | 0.022 |
| OCB_PURE | 28600 | 0.459 | 2624 | 0.550 | 0.510 | 0.790 | 0.441 |
| OCB_ROOK | 57432 | 0.922 | 5228 | 1.175 | 1.122 | 1.444 | 0.945 |
| OCB_OTHER | 289610 | 4.648 | 28012 | 4.962 | 4.897 | 5.710 | 4.968 |
| PAWNS P=0 d<=0 | 8733 | 0.140 | 1957 | 0.204 | 0.190 | 0.287 | 0.111 |
| PAWNS P=0 d=1 | 24090 | 0.387 | 3176 | 0.670 | 0.627 | 0.973 | 0.381 |
| PAWNS P=0 d>=2 | 14567 | 0.234 | 2840 | 0.346 | 0.339 | 0.553 | 0.237 |
| PAWNS P=1 d<=0 | 58333 | 0.936 | 10568 | 1.297 | 1.185 | 1.982 | 0.821 |
| PAWNS P=1 d=1 | 54954 | 0.882 | 9253 | 1.253 | 1.166 | 1.780 | 1.013 |
| PAWNS P=1 d>=2 | 20724 | 0.333 | 4649 | 0.410 | 0.390 | 0.748 | 0.432 |
| PAWNS P=2 d<=0 | 139857 | 2.245 | 24868 | 2.930 | 2.695 | 3.995 | 2.092 |
| PAWNS P=2 d=1 | 102488 | 1.645 | 18196 | 2.140 | 1.993 | 2.922 | 1.983 |
| PAWNS P=2 d>=2 | 28867 | 0.463 | 6400 | 0.495 | 0.501 | 0.845 | 0.636 |
| OCB_PURE P<=2 | 8401 | 0.135 | 1047 | 0.159 | 0.146 | 0.258 | 0.119 |
| OCB_PURE P=3-4 | 14225 | 0.228 | 1747 | 0.250 | 0.235 | 0.352 | 0.225 |
| OCB_PURE P>=5 | 5907 | 0.095 | 840 | 0.139 | 0.128 | 0.180 | 0.096 |
| NONE (E1 = 0) | 13984 | 0.224 | 11698 | 0.222 | 0.214 | 0.190 | 0.207 |

Every proposed cell but one stands on 1047 games or more against DEC-326 (5)'s 1000; OCB_PURE P>=5 stands on 840 and
is tied to P=3-4 at scale 1 before any fit. P=0 d<=0, d>=2 and P=1 d>=2 are merged from the census's finer grid, whose
thin corners (P=0 d<=-1, 30 games; the d>=3 cells, 22 to 1081) are in adocs/data/S124_census.txt. **The fixed qs view,
the screen's instrument, holds 93, 162 and 101 games in OCB_PURE's three cells and 16 in KBN**; the PAWNS cells 191 to
2538. **The corpus barely holds mop-up's rows, and the filter is
why:** the raw qs pool has 227476 lone-king rows in 27756 games, 175227 of them past the recipe's |column 3| < 1000,
and the sampled corpus keeps 13274. The low-phase signatures are rook endings first (KRP2vKRP1 21359 rows, KRP1vKR
17158); 4290 signatures at phase 6 or below.

**What the labels read beside the shipped score.** S122's corpus at K 0.7433, reading A (below), a flat f per cell,
in sample, whole-game errors, f from 0 to 1.25 in steps of 1/32: a reading, never a fit. dMSE against f = 1, in 1e-6, per
the cell's rows and over all 6230857:

| cell | label | prediction | f | dMSE, cell | over all rows | f, reading B | dMSE B, cell |
|---|---|---|---|---|---|---|---|
| P=0 d<=0 | 0.496 | 0.521 | 0.312 | -1231 +/- 183 | -1.7 | 0.250 | -1689 +/- 167 |
| P=0 d=1 | 0.510 | 0.746 | 0.000 | -58694 +/- 923 | -226.9 | 0.000 | -59892 +/- 923 |
| P=0 d>=2 | 0.701 | 0.883 | 0.188 | -28619 +/- 2175 | -66.9 | 0.219 | -29676 +/- 2196 |
| P=1 d<=0 | 0.532 | 0.628 | 0.219 | -13356 +/- 444 | -125.0 | 0.188 | -13496 +/- 456 |
| P=1 d=1 | 0.702 | 0.787 | 0.531 | -7082 +/- 557 | -62.5 | 0.531 | -7203 +/- 564 |
| P=1 d>=2 | 0.875 | 0.897 | 0.906 | -181 +/- 93 | -0.6 | 0.875 | -227 +/- 138 |
| P=2 d<=0 | 0.614 | 0.651 | 0.750 | -1563 +/- 131 | -35.1 | 0.719 | -1602 +/- 140 |
| P=2 d=1, d>=2 | 0.786, 0.892 | 0.790, 0.898 | 1.000 | 0 | 0 | 1.000 | 0 |
| OCB_PURE P<=2 | 0.535 | 0.659 | 0.250 | -20192 +/- 1738 | -27.2 | 0.219 | -20147 +/- 1753 |
| OCB_PURE P=3-4 | 0.612 | 0.696 | 0.562 | -7592 +/- 1050 | -17.3 | 0.531 | -7805 +/- 1079 |
| OCB_PURE P>=5 | 0.627 | 0.689 | 0.656 | -4105 +/- 1166 | -3.9 | 0.625 | -4292 +/- 1210 |
| OCB_ROOK | 0.618 | 0.660 | 0.719 | -1677 +/- 267 | -15.4 | 0.688 | -1735 +/- 284 |
| OCB_OTHER | 0.667 | 0.673 | 0.906 | -46 +/- 28 | -2.1 | 0.938 | -40 +/- 19 |
| mop-up's domain | 0.666 | 0.943 | 0.156 | -74600 +/- 3435 | -116.6 | | |
| of it KBN | 0.518 | 0.963 | 0.000 | -192579 +/- 4659 | -60.4 | | |

The labels are the strong side's. The thirteen factor cells sum to -582 in sample; S122's pass read one linear safe-check cell
at -114.1 the same way, and S101's parts read +0.6e-5 to +5.3e-5 held out, a different
instrument. Reading B sits within about one error of A in every cell but P=0 d<=0 (-1689 against -1231 +/- 183, 0.6 over all
rows); at P=0 d=1, -59892 against -58694 +/- 923. OCB_OTHER, the
record's removed "general" case, reads -2.1. Past P = 2 the labels ask for f above 1, the side up material with many
pawns scored low: P=4 d=1 f 1.219 -19.2, P=5 d=1 1.25 (the grid's edge) -18.2, P=6 d=0 1.188 -16.6, P=5 d=0 1.156
-16.1; outside a factor toward a draw.

**What the tablebase reads, and why the labels cannot be fitted as they are.** The same reading over the training
corpus's rows of five men or fewer, once against each game's result and once against the tables' verdict at the
row's own clock under the fifty-move rule (WON 1, DRAWN and SPOILED 0.5, LOST 0; EDGE rows, at exactly 100, left out
of both), strong side's view (adocs/data/S124_tb_probe.py). Coverage is the share of the cell's rows the tables
reach:

| cell, five men or fewer | rows | coverage | games | game label | law label | f, games | f, law |
|---|---|---|---|---|---|---|---|
| P=0 d<=0 | 6849 | 78.4 % | 1605 | 0.500 | 0.500 | 0.281 | 0.281 |
| P=0 d=1 | 15252, 3 EDGE | 63.3 % | 2103 | 0.507 | 0.508 | 0.000 | 0.000 |
| OCB_PURE P<=2 | 1542 | 18.4 % | 208 | 0.501 | 0.501 | 0.000 | 0.000 |
| P=0 d>=2 | 9080, 2 EDGE | 62.3 % | 2065 | 0.670 | 0.932 | 0.125 | 1.250 |
| P=1 d<=0 | 24469 | 41.9 % | 5026 | 0.547 | 0.667 | 0.188 | 0.938 |
| P=1 d=1 | 5285 | 9.6 % | 1338 | 0.802 | 0.933 | 0.750 | 1.250 |
| P=1 d>=2 | 2035 | 9.8 % | 792 | 0.913 | 0.994 | 0.938 | 1.250 |
| P=2 d<=0 | 1744 | 1.2 % | 773 | 0.688 | 0.755 | 1.250 | 1.250 |
| mop-up's domain | 9742 | 100 % | 2087 | 0.666 | 0.990 | 0.156 | 1.250 |
| of it KBN | 1954 | 100 % | 212 | 0.518 | 0.954 | 0.000 | 0.938 |

P=2 d>=1, OCB_PURE P>=3 and OCB_ROOK have no row of five men or fewer. OCB_PURE P<=2's covered rows are its P=0 and
P=1 rows alone, so its P=2 rows, 82 % of the cell, are not read. Where the tables say drawn, the games agree within
0.002 and both ask the same f: KRvKB 1378 of 1418 rows drawn, KRvKN 1364 of 1529, KBPvKB on opposite colours 1312 of
1316. **Where the tables say won under the rule, the games drew**, and a factor fitted on them learns to scale such
endings toward a draw. At their own clocks mop-up's 9742 rows read 9546 won,
192 spoiled past the rule and 4 drawn; KBN's 1954 read 1775, 175 and 4. The zeroed clock overstated it: there KBN's
rows read won 1950 times. Across the PAWNS cells 56 rows won at a zeroed clock sit past the rule and 5 on its edge.

**How the games that reached a lone-king ending on the board ended** (adocs/data/S124_conversion.py, games classified
by their root rows in the raw root pool, positions the game stood in; a qs row is a leaf and no evidence that the game
reached it). Training games, from the side with men's view:

| signature | games reaching it | won | drawn | drawn with a root row won under the rule | drawn, last root row in it and won there |
|---|---|---|---|---|---|
| KRvK | 2315 | 894 | 1421 | 915 | 914 |
| KQvK | 1700 | 1451 | 249 | 249 | 249 |
| KBNvK | 212 | 14 | 198 | 195 | 155 |
| KRBvK | 739 | 448 | 291 | 290 | 284 |
| KRNvK | 623 | 379 | 244 | 242 | 230 |
| KBBvK | 68 | 30 | 38 | 38 | 37 |

Of the 1421 drawn KRvK games, 506 end on a root row the tables read drawn, every one with the lone king to move at a
clock of 0: the ending entered by a capture into a position the tables score drawn, never a won KRvK. Of the 914 that
end on a won root row, the clock there is under 40 in 859 and none is 90 or more. KBNvK's 43 drawn games not won at
their last root row are 40 past the rule there and 3 drawn: the fifty-move rule can account for those, not for the
155.

**Why those games drew, as far as counts say: an indication.** `tools/datagen.cpp` `terminal_result` scores a game
0.5 on `is_position_repeated`, a two-fold anywhere, while `src/search.cpp` `negamax_at` reads a single occurrence
before the root as no draw (DEC-173), so the search may repeat once and datagen ends the game there. The clocks above
rule out the fifty-move rule for most of them (inferred: the plies after a game's last root row are unrecorded). adocs/data/S124_twofold_check.py: from the last root row of each game
of the table's last column, the engine at 100000 nodes reaches, within two plies, a position the game's root rows
already hold in 240 of
those 914 KRvK games, 64 of 249 KQvK and 41 of 155 KBNvK. **An indication and not a bound either way:** that search is not datagen's -- its table did
not carry across the game, and it can repeat where datagen's search did not or miss one it made -- and a repetition
through a position in check is never recorded. **Nothing here separates head's play from datagen's rule**: S331
measures the rule's share and P0 measures head's conversion under the laws. In the match harness the same endings
mostly never play out: `fastchess.sh` resigns at 400 cp held three moves by both sides, and KRvK rows read |E1| about
620.

**The form, as this pass proposes it.** Every definition is chesso's own and is said to be (DEC-221). CPW *Mop-up
Evaluation*, read 2026-11-03: decided pawnless endings against a lone king, a bonus on the losing king's centre
Manhattan distance and on the kings' closeness, one formula with constants attributed to Chess 4.x; no scale factor
and no KBN feature. No engine's source was read; the step file's section 1 reads commit messages for figures only.

- **The scale factor.** One integer f_c per cell, F = 128 the identity, the domain [0, F]: 0 a draw, F unscaled, so the
  term never flips E1's sign. Thirteen cells, the first that holds: DEAD nothing (the search's draw); LONE nothing
  (mop-up's); OCB_PURE by P <= 2, 3 to 4, >= 5; OCB_ROOK; PAWNS for P 0 to 2 by d <= 0, 1, >= 2; anything else F.
  Twelve free after OCB_PURE P>=5's tie.
  Stage one's integer becomes material + (F X + (f_c - F) E1 (24 - phase)) / (24 F), X being the numerator `taper`
  divides today, truncating once as today: at f_c = F it is today's integer exactly. **The truncation bound moves once
  a cell leaves F:** one division by 24 F = 3072 loses up to 3071/3072 where `taper`'s lost 23/24, so a row in a cell
  off F reads within 2 x 23/24 + 3071/3072 = 2.916 of the smooth score with tempo zero, and 2.916 + 23/24 = 3.874 once
  tempo is fitted, against 2.875 and 3.833 today; on a build with every cell forced off F every case row is such a
  row. `tests/test_eval_trace.cpp` "the smooth score is within the truncation bound" therefore widens in phase 1 as a
  design decision recorded with its arithmetic, and `truncation_positions` and the comments stating 69/24 follow
  their script, as S122's would if its curve survives. |F X| is under 1.01e8 by the packed halves' 16-bit bounds, and
  the whole fits int32 for any |material| under 600000. F is DEC-134 form (b) from chesso's scale: a unit of f moves the score by under E1/128, under 8 cp up to
  E1 of 1000 (the cells' |E1| w means run 36 to 390), and 24 F is a constant divisor. **Reading A, stage one only:**
  stage two's endgame half stays unscaled (|E2| w means 18 to 37 cp over the cells), its clamp, the margin and S122's
  re-derivation untouched; B buys under one error above in all cells but P=0 d<=0, 0.6 over all rows. **The seed is the identity, f_c = F, DEC-134 form (b)
  as S121's identity seed**, so the landing is `No functional change` with liveness flags compiling the factor out;
  section 4's midpoint F/2 (form (c)) would move every case row at landing, and in a fit with the old constants frozen
  each cell is linear in f, so the seed does not decide the optimum.
  **The cell is a function of the counts and of E1's sign**, and E1 moves whenever material or the tables are free:
  a cell stored per row goes stale in a refit. So the trace records **both candidate cells**, the one White's being
  strong would select and Black's, and `exact_parts`, `smooth` and `gradient` pick by the current E1's sign. Where the
  pick switches E1 is zero and so is the factor's term, so the score stays continuous across it.
- **Mop-up.** Its domain: a lone king against a side with no pawn and men worth two phase units or more, knights alone
  excepted; all 9742 of its corpus rows have five men or fewer, and at their own clocks the tables read 9546 of them
  won, 192 spoiled past the fifty-move rule and 4 drawn (mean 0.990), KBN's 1954 at 0.954 with 175 spoiled. Three linear weight pairs in stage one's positional pair, signed for the side with men: the lone
  king's centre Manhattan distance, 0 to 6, and 14 less the kings' Manhattan distance, 0 to 12 (the page's two
  features); for K, B and N alone, 7 less the lone king's Chebyshev distance to the nearer corner of the bishop's
  colour (chesso's own). The page's 4.7 and 1.6 are a program's constants: not seeds (DEC-105, DEC-134). Seeded at
  zero, the identity, `No functional change`. **Not fitted on the loss:** the labels are the draws mop-up is for
  (games 0.666 against the tables' 0.990 under the rule), and at |E1| w of 597 the sigmoid at K 0.7433 is past 0.92, so the
  loss barely sees where the lone king stands (inferred, no fit run). Fitted instead by SPSA on the conversion test's
  own objective over chesso's own self-play from tablebase-won starts (DEC-084's "our own self-play data"), S261's
  lane in form; whether `tools/spsa_driver.py` takes a conversion objective unchanged is not read.
- **Specialised endgames: none beyond the cells.** KBN's corner is mop-up's; Stash's v26 entry records a material-key
  and a material-quantity version tried and the simpler kept, without saying here which, and the record's three
  opposite-bishop removals are the tail section 5 warns of. Below P = 3 the cells are a quantity form; KRP1vKR alone holds 17158 rows and its games and the tablebase
  disagree (P=1 d<=0: f 0.188 against 0.938), so no sub-class can be priced on the games' labels.

**What S262's machinery carries and what it lacks.** Carried: linear terms of any width in stage one's positional
pair (mop-up's three are ordinary `EVAL_TRACE` terms), `exact_parts`, `smooth`, `gradient`, the gauges, ties, `--only`.
**Lacking, for the factor: a product of parameters.** `group_t` is a per-side transform of its own inputs' sum and
cannot read another site's sum, so it cannot express f_c times E1. Missing: (1) the row's two candidate cells, a
byte each, which the trace records and `dataset_t` stores, picked by the current E1's sign; (2) the cells as parameters, one half each like material, in `tools/tuner_layout.hpp`;
(3) `exact_parts`: SITE_POSITIONAL's division with E1 in it, as above; (4) `smooth`: (f_c / F - 1) E1 w_eg added; (5)
`gradient`: d/df_c = E1 w_eg / F, every material weight a further coef (f_c / F - 1) w_eg, every positional endgame
weight's w_eg times f_c / F -- with the old constants frozen the cells are linear and only the first is needed, but
S126 refits everything and inherits the rest; (6) a box [0, F] applied after each step, as `hold_gauges` is; (7)
`tools/feature_audit.cpp` audits trace features, and a cell's column at the seed, E1 w_eg / F, is none, so the audit
is silent on the factor until it learns that column; (8) `--only` names and tie rows. The gauges stay null by
construction, E1 holding the material.

**The identity plan.** `tools/truncation_scan` holds `exact_score` to `evaluate` on every row and is the factor's
identity; under reading A `tools/eval_spread` reads stage two, which the factor does not touch, so it stays green and
blind to it, and its header says so. At the seed the factor is exactly zero and no plant shows, so the plants are
read on a build with every cell forced off F: a candidate cell one off, `exact_parts` scaling the endgame sum
without the material, its divisor 24 for 24 F, and the strong side read from E1 + E2 (the "split" rows,
adocs/data/S124_census.txt: 852 in OCB_PURE, 15 in P=0 d>=2) each turn the scan red. **A stale pick is invisible to
the scan**, which reads at the engine's own weights where the stored and the current sign agree: the tuner's tests
move one material weight until some row's E1 changes sign and hold the cell `exact_parts` and `smooth` pick to E1's
sign recomputed at the moved weights, red on a plant that picks by the shipped sign. A wrong count in the engine -- P read from the weak
side -- passes both tools, the trace reading the engine's own variable: the candidate cells and mop-up's three
distances get an independent walker by squares, `tests/test_walked_counts.hpp`'s form, red on a planted swap.
`tests/test_tuner_gradient.cpp` gains the cells' derivative and the chain rule into material and the positional
endgame weights against finite differences, a plant seen red.

**The screen, as proposed** (S122's form, DEC-331 (6), DEC-344 (3), DEC-345 (1)):

- **P0, a reading:** head's conversion test. Starts are distinct training-side root positions of mop-up's domain
  (positions the games stood in, not qs leaves), one a game: 200 each of KRvK, KQvK, KRBvK, KRNvK and KBNvK, and
  every KBBvK game's. **Each start's clock is zeroed**, and a start is kept only where the tables read 2 there, which
  at a zeroed clock is a win under the rule by their own definition (|dtz| <= 100); so the fifty-move rule and the
  bound coincide, and a start the game itself held past the rule is a fair start all the same. Self-play at 100000
  nodes a move under the laws -- threefold and the fifty-move rule, no adjudication; converted means mated within 50
  moves of the start. About 1100 games of at most 100 plies at 0.04 s
  a search: about 10 minutes on 12 cores. **If head converts every start here, mop-up has nothing to buy, is
  recorded as zero, and the drawn games above are datagen's rule alone.**
- **P1, mop-up:** SPSA over its three pairs on the P0 objective (plies to mate, the bound for a failure), about 3 h;
  then the conversion test on fresh starts. Kept iff it converts more paired starts than head by McNemar's one-sided
  z > 1.645 and no signature fewer.
- **The factor's parts**, on S122's prepared corpus at the landed tree's own K, the old constants frozen, earlier
  survivors live, each paired against the landed tree on S082's fixed qs view (DEC-326 (3)), kept iff d > max(1.645 sd(d_s), 2e-6) over five quarter samples, every fit at
  `--epochs 20000 --report 100 --patience 20` (DEC-345 (1)), largest signal first: **F1** P=0 d<=0, P=0 d=1, OCB_PURE
  P<=2 (3 cells, -256 in sample, where the tables and the games agree on the rows the tables cover -- 78 %, 63 % and
  18 % of the three cells' rows, OCB_PURE P<=2's being its P=0 and P=1 rows alone); **F2** P=0 d>=2 and P=1 and P=2 all d (7
  cells, -290, the classes the tablebase reads won); **F3** OCB_PURE P=3-4 and P>=5, OCB_ROOK (3 cells, -37, no row of
  five men or fewer). **And the tablebase guard, the accepts' tool-labelled screen:** a part's fitted cells read on the
  training side's rows of five men or fewer against the tables' verdict at each row's own clock (WON 1, DRAWN and
  SPOILED 0.5, LOST 0, EDGE rows left out, adocs/data/S124_tb_probe.py); a part that raises that loss by more than
  1.645 whole-game errors is refused whatever its held-out d. F2 is expected to be refused (inferred from the table above); F3
  has no such row and is screened on the loss alone, and its stamp says so.
- **The cost**, S122_cost.sh's form over masks F1, F2, F3, mop-up and all; it decides nothing, the verdict carries it.
- **The SPRT:** one `{0, 5}` nElo of the survivors at 8+0.08, Hash 16, `noob_3moves.epd`, concurrency 12, against the
  landed tree (DEC-259 (b)). DEC-143: 41861 games at the midpoint, 19.84 h at 2110 an hour; 25591 on a bound, 12.13
  h; cap 20950 rounds, 41900 games, 19.86 h. Abort rule S101's: a time-forfeit rate past 1.0 % on either side, a crash
  or a disconnect, mains power lost, another load on the machine, a banner not the pinned one, or 40 h with neither
  bound. An A/A of 1000 games first if the harness moved since the last. **The adjudication reads the engines' own
  scores**: a factor below 400 cp on a won ending postpones the two-sided resign, and mop-up's conversions mostly sit
  past it, so this verdict sees mop-up only where play reaches a lone king under 400.
- **On H0 or no verdict, in order, each `{0, 5}` against what has landed, survivors only, refit:** A = mop-up, B = F1,
  C = F2 and F3's survivors.
- **Machine hours, inferred, not measured:** P0 10 min; P1 about 3 h plus 10 min; each factor part six fits, about
  36 min at patience by S122's 0.87 s a part-epoch, up to 4 h 50 m at the cap: 2 to 15 h for three parts; the guard
  minutes; the cost about 1 h; the SPRT 12.1 to 19.9 h. About 19 to 39 h, the SPRT most of it, and up to three more
  verdicts of 19.9 h on H0.

**Interactions.**

- **S122 lands first.** Its terms are stage two's, which reading A does not scale, so its curve and its margin
  re-derivation are untouched by this factor, and this family's fits freeze S122's fitted constants: S124's screen
  starts on S122's landed tree, after S122's screen frees the machine.
- **S331 lands before S124's fits.** It changes `datagen` and regenerates nothing, so the labels S124 fits on are
  still S122's games, scored under the two-fold rule; what S331 brings here is its count of the games and rows that
  rule relabelled, on which Q1's pick waits.
- **The clamp and the lazy margin:** under A stage two and its clamp are unchanged and |`evaluate` - cheap| <=
  margin still holds, so the shortcut stays sound by construction; scaled cheap scores move which nodes take it, a
  play change the SPRT reads. Under B the clamp is still taken after the scaling and the bound holds too.
- **S266**, complexity, after this step: an additive term on the endgame half, sign-preserving. Its E must be E1 with
  the material in it, or its adjustment is gauge-dependent for the reason above; it composes with f on the same half
  and its step decides the order.
- **The fifty-move decay** (reserve, not built): a factor by the halfmove clock, which no key carries; this factor
  reads the board's men alone, so a stored evaluation stays a function of the position.
- **The insufficient-material detector:** no corpus or view holds a DEAD row (datagen ends the game there); the
  classifier tests the detector's condition first and leaves f = F, and the search returns `DRAW_SCORE` above the
  root before `evaluate` is asked. Same-colour bishops, dead by the laws and not by the detector (S067), fall in
  P=0 d<=0, which the games and the tablebase both read at f 0.281.
- **S129, tablebases:** a probe answers a five-man node exactly and supersedes both terms there; the factor's cells
  and mop-up still fire on six men and more, and on a machine without the files.
- **S099's pawn correction** learns the gap between search and raw evaluation in-game; a scaled raw score leaves it
  a smaller gap in these endings. Read by the SPRT, not argued.

**Questions**, each in DEC-265's form; the draft at `.tuning/coord/S124/decision_draft.md` carries them as proposals.

1. **The labels the factor is fitted on. Owner's if (b) is taken, the coordinator's otherwise.** *Why:* DEC-259
   screens on S082's fixed views and DEC-084 fits on self-play, and here the self-play results contradict the tables
   wherever they read a win under the fifty-move rule (P=0 d>=2: 0.670 against 0.932); the held-out views come from
   the same games, so the screen itself rewards learning draws the laws would not score, and nothing recorded says
   which label wins. **The pick waits on S331's measurement** of how much of that is datagen's rule. *(a)* Fit on the
   games' labels and refuse any part the tablebase guard refuses: 0 h; F2 is expected to fall, F1 and F3 stand on
   merit; F3's labels stay unchecked, six men and more. *(b)* Replace the five-man rows' labels by the tablebase's in
   the fit, at each row's clock: F2 can be fitted on the tables' verdicts where they exist, about 1.3 % of rows; a tool's verdict becomes a training
   target, which DEC-084's "our own self-play data" does not cover and no decision has allowed; six-man rows unchanged.
   *(c)* Regenerate after mop-up and S331: S122's recipe, 150000 games, about 15 to 19 h plus preparation, labels of
   games scored by the laws and played by an engine with mop-up; F2 read on them; it moves S122's corpus, which S126
   inherits. **Recommended (a) now, and (c) as S126's corpus question, unless S331 reads a share large enough that F2
   should wait for (c):** (a) costs nothing, ships only what both instruments agree on, and does not decide S126's
   corpus from here.
2. **Datagen's two-fold: settled, S331**, planned before S124 and in progress. The fix is `datagen`'s game-ending
   test reading `classify_repetition(&history, &board, history.size)` and ending the game on `DRAW` alone: with the root
   at the history's end every earlier occurrence lies before it, so only a third occurrence draws, the laws' and the
   harness's rule and the search's for positions before its root (DEC-173). A root of 0 would keep the defect, every
   earlier index lying above it, so the first recurrence would read `DRAW`. S331 also measures how many games and rows
   the two-fold rule relabelled, and Q1 waits on that number.
3. **Reading A or B. The coordinator's.** *Why:* the accepts says "the endgame half" and chesso's has two stages. *A:*
   stage one only; stage two, its clamp and S122's margin untouched; stage two's endgame half, 18 to 37 cp on average,
   unscaled in a scaled row. *B:* both stages; the case needed in stage two too, one more computation of it or a
   parameter through `expensive_score`, the clamp read after the scaling, `eval_spread` and the collecting
   instantiation gaining the factor; it reads within about one error of A in every cell but P=0 d<=0 (0.6 over all
   rows). **Recommended A.**
4. **The seed. The coordinator's.** *Why:* section 4 proposed the midpoint F/2, DEC-134 form (c), and S121 seeded at
   the identity, form (b). *Identity:* landing `No functional change`, INV-6 by `search_bench`, the fit's start the
   shipped evaluation. *Midpoint:* every case row moves at landing, a play change before any fit; with the old
   constants frozen each cell is linear in f, so it buys no other optimum. **Recommended the identity.**
5. **Mop-up's fit. The coordinator's for (a) and (c), the owner's for (b).** *Why:* DEC-084 ships no constant
   unfitted, and the loss cannot fit these three (above). *(a)* SPSA on the conversion objective, chesso's own
   self-play from tablebase-won starts: about 3 h, the thing the accepts tests; noisy at three parameters, read by the
   conversion test after. *(b)* Regress on the tablebase's distance to zeroing: minutes, but a tool's number as the
   target. *(c)* The tuner on the games' labels: 0 h, and it fits those draws. **Recommended (a).**
6. **The tuner's product. The coordinator's.** *Why:* with the old constants frozen only d/df_c is needed; S126 refits
   everything. *Frozen form:* items (1) to (4), (6) and d/df_c, and the tuner refusing any free old constant while a
   cell is free; S126 then builds the rest. *All of it:* items (1) to (8) now, one finite-difference check over
   material, the positional endgame weights and the cells. **Recommended all of it now**: the gradient check is written
   once, against the arithmetic it covers.

**Findings beyond the step, not fixed here.** (a) `tools/datagen.cpp` `terminal_result` adjudicates a draw on any
two-fold through `is_position_repeated`, the convention DEC-173 retired from the search; S331 takes it (Q2). (b) The step's `touches:` lacks `src/eval_trace.hpp`,
`tools/tuner_layout.hpp`, `tools/tuner.cpp`, `tools/feature_audit.cpp`, `tests/test_eval_trace.cpp`,
`tests/test_tuner_gradient.cpp` and `tests/test_walked_counts.hpp`, which this design needs. (c) Sections 3 and 4 still
name `tools/eval_model.hpp` and the midpoint seed; the 2026-10-08 amendment discharges the first, Q4 the second. (d)
Past P = 2 the labels read f above 1 on four cells, about -70 in sample together: an imbalance signal for S126 or S133,
outside a factor toward a draw, and unguarded by any tablebase.

**Unmeasured or inferred, flagged.** No fit ran: every "the fit would" is inferred. The label readings are in sample,
flat per cell, at the corpus's own K; held-out loss is the screen's. The tablebase reading covers five men or fewer.
The two-fold count is an indication, not a bound. The cost rows are a sink's instructions; the shipped form's are the cost
run's. No part's Elo, no nps.

## 2026-11-04: the ruling, DEC-350

The research pass's eleven items are ruled in DEC-350. Taken as written:
- the factor on E1, f in [0, 128], seeded at the identity;
- the thirteen cells;
- mop-up's three linear pairs, seeded at zero and fitted by SPSA on conversion;
- the tuner's product in full, with both candidate cells traced;
- the identity plan and its plants;
- the one `{0, 5}` SPRT and its bisection;
- the widened `touches:`.

Two items changed with DEC-349, which voids S122's corpus because `datagen` drew games at any two-fold until S331:
- The parts are read on S122's regenerated prepared corpus and its own held-out games, not on S082's fixed view.
- The labels are the games' results under the laws, written by S331's `datagen`. F2 is screened like F1 and F3, and no
  label is replaced by a tablebase's.

The tablebase guard and P0's conversion test stay, the guard at each row's own clock.

**Order.** Phase 1 is built while S122's corpus and screen run, and lands after S122's screen has ended. S124's fits wait
for S122's landing. The research pass's corpus counts are the void corpus's, and are re-read on the regenerated one.

## 2026-11-04: phase 1

One Opus 5.5 subagent, coordinated; worktree `../chesso-s124p1`, branch `s124p1` on `d83d6c0`, the diff staged and not
committed. DEC-350's items (1) to (6) built at the identity -- every cell's factor at F = 128, mop-up's three pairs at
zero -- so the landing is `No functional change`; nothing fitted on real data, timed or played, and no game generated.
Every definition is chesso's own and stated in src/evaluation.hpp (DEC-221); mop-up's first two counts are CPW *Mop-up
Evaluation*'s features, its constants a program's and no seed (DEC-105); no engine's source was read. F is DEC-134 form
(b); every forced value in a test, a plant or a sink is written where it is used and derived from nothing.

### The design as built, DEC-350

- **The factor, reading A** (`scaled_taper()`, src/evaluation.cpp): stage one's integer is `material + (128 X + (f_c -
  128) E1 (24 - phase)) / 3072`, X `taper()`'s numerator, one truncating division, so at f = 128 it is `taper()`'s
  integer exactly. E1 = `board->material + eg_value(pair)`, the pair being the psqt sum, the pawn families, placement
  and mop-up; mop-up's share of E1 never reaches a factor, mop-up firing only on LONE, which has no cell. The strong
  side is E1's sign; at E1 = 0 no cell. Stage two, its clamp and S122's margin are untouched. An int32 headroom
  `static_assert` covers the numerator at any weights the stage-one bound admits; a second keeps every cell in [0, F].
  **f = 0 removes E1's share and no more**: stage one keeps (material + the pair's middlegame half) phase / 24, a draw
  at phase 0 and elsewhere only where the two cancel. The research pass's "0 a draw" (above, "The scale factor") holds
  at phase 0 alone; the fast check's finding (6), corrected in src/evaluation.hpp's comment too.
- **The cells** (`endgame_cell(board, strong)`): LONE (a side's king alone) first, which holds every position
  `is_insufficient_material()` calls dead, so the detector and the factor divide without the detector being called
  here: the search draws those before `evaluate()`, LONE gives f = F, and mop-up's two phase units exclude them. Then
  OCB (one bishop a side, `one_colour` apart): PURE by P <= 2, 3-4, >= 5; ROOK, one rook a side and no knight or
  queen; any other no cell. Then PAWNS, P 0 to 2 by d <= 0, 1, >= 2. Numbered `endgame_cell_t`, PAWNS 3 P + column
  first, then the four OCB cells.
- **The gate**, the cells' first test: past two pawns of the strong side, with a knight or queen on the board or not
  one bishop a side, no cell can hold and nothing more is read. Tighter than the research pass's (both sides past two),
  the strong side being known; sound by the definitions, and the walk and the census below hold it so.
- **Mop-up** (`mopup_counts()`, `mopup_terms()`): the domain is one side lone (its occupancy its king's square, two
  compares) against a side with no pawn, two phase units or more, not knights alone; the three counts, the side with
  men's own, signed White's less Black's into stage one's pair, `TERM_MOPUP` in the trace. The stage-one 16-bit bound
  gains mop-up's reach (6, 12, 7 a weight) in `stage_one_with_mopup`.
- **Liveness, S101's form**: `endgame_scale_live` (a cell off F) and `mopup_live` (a weight off zero) gate both out of
  the search's `evaluate_cheap()`; the trace build computes both whatever their weights.
- **INV-4, what each reads**: the cells, popcounts of `board->bitboards` (pawns, knights, bishops, rooks, queens per
  side), the two side occupancies against the king bitboards, the bishops against `one_colour`, `board->material` and
  `eg_value(pair)`; mop-up, the same occupancies, one popcount pass over a side's men and two `get_lsb_index` for the
  kings. No accumulator rebuilt, no piece walked.
- **19 parameters, `PARAM_COUNT` 1171 -> 1190**: `MOP_` (3 a half) then `EGS_` (13, one half each, as a piece value),
  `ENDGAME_SCALE_END == PARAM_COUNT` asserted, no earlier index moved; groups `mopup` and `endgame_scale`; parts
  `endgame_scale.f1`, `.f2`, `.f3` (DEC-350 (7)'s F1 to F3, each by its cells); the tie row `endgame_scale`, one half
  and no suffix, so `endgame_scale 11 10` is DEC-350 (2)'s tie; the header emits `mopup_mg`, `mopup_eg` and
  `endgame_scale` in the engine's own form.
- **The trace** carries the two candidate cells in `record_t::cells`, set by `EVAL_TRACE_CELLS`, a byte each in
  `dataset_t::cells`; `sum_record()` refuses a cell past the thirteen (a new refusal case in `test_eval_trace`).

### The tuner's product, DEC-350 (5)

- `exact_parts()`: E1 the material and the positional endgame sum at the weights read, its sign's candidate, the
  factor inside the one positional division; `exact_parts_t` gains `e1` and `cell`. `smooth()`: `(f_c / F - 1) E1
  w_eg`, zero at F and at E1 = 0, so the score is continuous where the pick switches. `gradient()`: `d/df_c = E1 w_eg /
  F`; a piece value's coefficient `1 + (f_c / F - 1) w_eg`; a positional endgame weight's taper weight `w_eg f_c / F`.
- **The box** `tuner_groups::box_scales()` after each step and its ties, in tools/tuner.cpp. Not inside `descend()`:
  the box is no null direction, and "the fit holds every gauge still and no score sees the hold" compares `descend()`
  with the optimiser alone, so a box there read 348.6 and 130.2 apart (Adam, AdaGrad) on the cells it boxed, the box
  and not the hold. Out of `descend()` the case reads 7.96e-13 apart under Adam, and 3.50e-12 under AdaGrad at its old
  step of 2, 1.14e-12 at the 3 its golden now carries (below); its form unchanged.
- `tools/feature_audit`: the cells' columns while every cell is at F, the integer E1 (24 - phase) on the rows whose E1
  picks the cell (the 1/F a common factor); off F the identity report says `not computed`. The design check leaves the
  cells out of its sum, as it leaves the curve's inputs. `support endgame_scale[c] rows N games G candidate_rows M` and
  `mop-up (S124) support:` lines for the screen's ties. And one dependency by construction, found by the recovery
  below: **mop-up's corner pair is one direction** -- the count is non-zero on KBN against a king alone, always phase
  2, so `11 mopup_mg[2] - mopup_eg[2] = 0` on every row; held when the free set freezes a half, otherwise reported as a
  direction nothing holds (S121's mobility levels' form).
- `tools/truncation_scan`'s and `tools/eval_spread`'s headers say what each sees of the factor (DEC-350 (6)).

### The walk and the census

`walked_counts::endgame_family_features()` (tests/test_walked_counts.hpp): the men counted by walking the placement, a
bishop's colour from rank and file, the centre distance as the nearest of its four squares, the corner as the nearer
of the two of the bishop's colour found by asking all four; DEAD written out though LONE holds it. `test_eval_model`
"eval counts: S124's endgame family": S101's population and S124's (`tests/test_endgame_positions.hpp`, 49 signatures
each way round, seeded 20261104, 5719 positions), 17794 in all, both candidates and every mop-up count per side; the
rarest cell or count non-zero on 47 (White's OCB_PURE P >= 5); and 16 hand cases from the definitions, each as
written and mirrored. Green on first run; the plant is what says it can fail.

**The census as a check** (adocs/data/S124_cell_check.cpp, adocs/data/S124_cells_check.txt): over S083's corpus
(sha256 2e0e3de9...) and S082's three fixed views, read in place, FEN column only, the engine's candidates and counts
against the walk and against the trace's record: **0 rows differ** in 6226944 + 1015332 + 1015607 + 988086. On S083's
corpus the cells E1 picks read the research pass's `S083 %` column to the third decimal (P=0 d<=0 0.111 to P=2 d>=2
0.636, OCB_PURE 0.119 / 0.225 / 0.096, mop-up's domain 0.112 and KBN 0.022); OCB_ROOK 0.944 against 0.945, the 0.001
being the case's rows at E1 = 0, which pick no cell. S122's regenerated corpus does not exist yet.

### INV-6

`chesso bench` 5482277 in `build` and in `build-tune`. `tools/search_bench.py` against `d83d6c0`'s
binary (a clean `git archive` build, sha256 097eddc2...): depth 9 c3d5 39080 / d5e6 110485 / d7c8q 44098, depth 12
c3d5 219796 / e2a6 307606 / d7c8q 256487, node counts and best moves identical. `adocs/data/S124_objdiff.py` over the
two `evaluation.cpp.o`: every function identical once the padding is dropped, `endgame_family_counts()` the one new
(`adocs/data/S124_inv6.txt`).

### The cost, INV-4

`adocs/data/S124_phase1_cost.sh` (`S124_phase1_cost.patch`): the landed `mopup_terms()` and `scaled_taper()` copied
with forced non-zero weights into an asm barrier, the score the landing's, node counts checked equal first; five
interleaved `tools/perf_counters` runs, instructions only (`adocs/data/S124_phase1_cost.txt`):

| sink build, instructions | `bench` | `bench 16` |
|---|---|---|
| the factor alone (`S124_SINK=1`): the cell, its gate, the scaled taper | +1.205 % | +1.212 % |
| mop-up alone (`=2`): the domain's two compares, its counts where it holds | +1.037 % | +0.993 % |
| both (`=3`) | +1.906 % | +1.861 % |

Node counts 5482277 and 14931387 on all four builds before any count; spreads 308 to 921 instructions over five runs.
The factor sits under the research pass's gated +1.316 % / +1.264 %, its gate reading the strong side's pawns; mop-up's
+1 % is, inferred and not split, the domain test at every stage-one call, its counts running only in the domain. No cycle,
wall or nps was read: the verdict carries the cost (DEC-350's screen, "The cost").

### Guards, each seen red on a plant

`adocs/data/S124_phase1_plants.sh` on a scratch copy of the working tree with `adocs/data/S124_phase1_plants.patch`: a
`plants` build (the plant picked by `S124_PLANT`) and a `forced` one (`-DS124_FORCED`, every cell off F, the values
`test_eval_trace` forces); `adocs/data/S124_phase1_guards.txt` has every run's tally. Read again after the rulings,
plants 9 to 14 and the engine's own library new; the counts below are that run's.

| guard | plant (`S124_PLANT`) | read |
|---|---|---|
| walk, `test_eval_model` "eval counts: S124's endgame family" | none | green, 179059 assertions |
| | 6 the engine reads P from the weak side | red: 16078 checks, the first `engine.cell[side] == walk.cell[side]` |
| identity and forced cells, `plants` build, `test_eval_trace` "the trace reconstructs evaluate() exactly" and "the factor's integer arithmetic is reconstructed at cells that move it" | none | green, 55459 assertions |
| | 1 the trace's White candidate one off | red: 2024 checks, the forced-cell case's positional part; the identity at F blind, as DEC-350 (6) says |
| | 2 E1 without the material | red: 15211 checks, the forced-cell case (`parts.e1`); the identity at F blind |
| | 3 the divisor 24 for 24 F | red: 10246 checks, the identity at F as well, the numerator being 128 times taper()'s |
| | 4 the strong side from E1 + E2 | red: 97 checks, the forced-cell case, on the rows where the two signs part and the candidates differ |
| identity on the `forced` build, `test_eval_trace` "the trace reconstructs evaluate() exactly" and "the smooth score is within the truncation bound" | none | green, 20939 assertions; the worst gap 2.89193, the cell row (below) |
| | 1 | red: 367 checks, `exact_score() == evaluate()` |
| | 2 | red: 1294 checks, the same |
| | 3 | red: 2366 checks, the same |
| | 4 | **green**: no position of the identity case's list is a split row -- E1 and E1 + E2 apart in sign with candidates that differ; the forced-cell case, S124's population among its rows, reads it (above), and so does `truncation_scan` (below) |
| the tuner, `test_tuner_gradient` "the endgame factor's gradient is the derivative, chain rule in", "the factor's cell follows E1's sign when a fit moves it", "a step boxes the scale factors to [0, F]" | none | green, 12684 assertions |
| | 5 the pick by the shipped sign, the stale pick | red: 3 checks, `after.cell` and `s.cell` (4 against Black's 0) and the factor's share there |
| | 7 the chain rule dropped | red: the finite-difference worst 1.99 at parameter 476, `psqt_eg[knight][h6]` |
| | 8 the box left out | red: 2 checks, the factors left at 328 and -72 |
| the per-row truncation bound, `plants` build (every cell at F), "the smooth score is within the truncation bound" | none | green, 9000 assertions |
| | 10 the smooth score moved 0.03 on every row at F | red: 4 checks, `gap <= truncation_bound(...)`: a row at F keeps 3 x 23/24 |
| the forced-cell case, `plants` build | 9 `truncation_bound()` the old 3 x 23/24 on every row | red: 2 checks, the 2.89193 row and its mirror |
| identity and bound on the `forced` build | 9 | red: 2 checks, the same two rows |
| | 11 the engine's one pick reversed, both libraries | red: 796 checks, `exact_score() == evaluate()` |
| `tests/test_tuner_box.sh` on the `plants` build's tuner | none | green: `128 128 128 128 0 128 128 128 128 128 128 128 128` |
| | 13 the in-loop box call left out | red: `header factor 2 is 422, outside [0, 128]` |
| | 14 that call moved before the step | red: `header factor 2 is 132` |
| `adocs/data/S124_engine_eval.cpp`, `chesso_engine` against `chesso_engine_trace` on the `forced` build over S083's corpus | none | green: 0 rows of 6226944 differ |
| | 11 the pick reversed in both | green, 0 rows differ: the libraries agree, and the identity reads it red (above, 796 checks) |
| | 12 the pick reversed in `chesso_engine` alone | red: 840136 rows of 6226944 differ |
| `test_tuner_groups` "a tie names S124's factors by cell", the refusal of a scaled tie on a boxed row | the fix absent | red: 6 of its 20 assertions; green with it |
| `truncation_scan` on the `forced` build over S083's corpus, read in place | none | green: every row's identity holds, 6226944 rows; 102066 past 2.0, one past 2.875 (below) |
| | 1 | red: refused at its first disagreement, 108 against 85, `8/8/8/5p2/1k5K/8/6PP/8 b` |
| | 2 | red: 88 against 74, `8/5p2/8/5K2/2k4p/P7/1Q4PP/4q3 w` |
| | 3 | red: -5302 against 74, the same row |
| | 4 | red: -112 against -119, `6R1/6pp/4p3/4qpk1/8/R6P/6P1/6K1 w`, a split row the test positions lack |

### The planted recoveries

`test_tuner_gradient` "a planted vector comes back: endgame", a new `fast` entry: the thirteen cells from F to a plant
inside the box over the population's rows in a cell, 6000 epochs; mop-up from zero over its domain's rows, 32000
epochs. Green; 201 s wall and 17.4 s of CPU under the corpus's load (base's entry 115 s and 22.3 s), so S309's 30 s at
-j12 is unread and the coordinator's with the machine idle. **The corner pair is one direction** (above): the fit
returns 12.348 and 14.696 against 9 and 15 planted, 2 mg + 22 eg = 348.0 either way, so the case holds the pair to that
sum and the other four halves to their plants. The middlegame halves are slow, the domain's phases 2 to 6 giving them
a twelfth of the weight: the centre's 6.715 against 6 at 12000 epochs, 6.124 at 24000, 6.038 at 32000.

### Coverage and the preconditions

- **Coverage rows** (DEC-142), `adocs/data/S124_coverage_rows.cpp`, S121's rule over the family's 19: from the base 106
  rows 13 needs open (mop-up's six, seven cells); `all_test_fens()` closes six, S083's corpus the rest after 359421
  rows, 9 pairs, every row VALID by python-chess; the program reproduces its block; the gradient case's non-vacuity
  and the trace's both-ways case pass over the 124 (the smallest gradient from `MOB_MG_BASE` 3.06e-8, over S124's
  family 9.73e-7).
- The gradient case: **4.63e-7 at parameter 992, `passed_king_enemy_mg[1]`**, over the 124 (S122's 2.68e-7 at 985 on
  106). The factor's case: **3.02e-7 at parameter 726, `psqt_eg[king][b6]`, over the 482 parameters the product
  reaches**, 5715 rows; over all 1190 the worst is 2.4e-5 at `backward_rank_mg[0]`, an analytic 8.39669e-11 against
  8.39689e-11, the summation's rounding over a gradient that cancels on endgame rows, which is why the case reads the
  product's parameters and says so.
- `tools/feature_audit --free endgame_scale` over S083's corpus, read in place: the trace's identity on all 6226944 rows
  (0 differ); rank exactly 1118 of 1190, nullity 72, the 34 zero columns and 38 dependencies by construction (S122's
  37 and the corner pair), 0 further; the span `72 of at most 72`, the corner pair held by the freeze; the design check
  1.36e-12 over 200034 rows; every cell's column non-zero. Its support: the cells picked on 798 to 23018 games,
  OCB_PURE P<=2 905, P=3-4 1657, P>=5 798, so two of the three under DEC-326 (5)'s 1000 on this corpus; mop-up's
  centre and kings on 1789 and 1837 games, the corner on 196 (`adocs/data/S124_preconditions.txt`).
- A tuner smoke on the population written as a corpus (5719 rows, scratch): `--only endgame_scale --tie` with
  `endgame_scale 11 10`, 300 epochs: the load's identity 0 differ, 12 free, the tie and the box held (the fit drove
  nine cells to 0 against random labels), the header emitting the three new arrays. A smoke and no reading.
- The gauge walk (`S083_tuner_preconditions.cpp walk`): smallest plain shift 2.30 under Adam, the bishop's, and 1.76
  under AdaGrad at its step of 3, `psqt_eg[king]`'s, every hold at most 1.2e-14. `S310_adagrad_step.cpp`, the AdaGrad
  step golden, its second member found by identity since ruling 2 (below): the family's onset moves from 5 to 6 with
  the nine pairs, so its rule answers **3** where the case carried 2, and `ADAGRAD_HOLD_STEP` follows it (DEC-142); at
  3 `apart` 1.14e-12 at epoch 300, at most 5.24e-11 over the family through 1200, every hold at most 1.2e-14. The
  first report's 4 was the script's answer with its member dropping the list's last pair, one of S124's.
- **RED, and not mine to settle: the clamp case's `CLAMP_PUSH` golden has no re-derivation.** At +30 the KBN coverage
  pair (`8/8/8/2N1K3/2B5/4k3/8/8 b`, its mirror) reads 184.75, 0.75 from the kink, so "the clamp's derivative is exact
  where it binds" fails its precondition on two rows, and `S083_tuner_preconditions.cpp clamp` answers **no push from
  +10 to +200**: on the base 106 rows +30 was already the only push its rule took (every other binding push's finite
  difference past 2e-7, 3.4e-7 at +40, at `passed_king_enemy_mg[5]`), and the pair takes that one away. Tried and
  reverted: S121's eligibility with a clause keeping a pick a centipawn from the kink at CLAMP_PUSH picks another KBN
  pair (`8/1b6/3n4/K7/3k4/8/8/8 b`), and then the gradient case reads 1.01e-6 at parameter 112, red, and the clamp
  rule's +30 3.22e-7 at 141, so it trades one red for two. DEC-316's class; ruling (a), one DEC-316 pair, tried
  and taken out again, did not settle it (below, "The rulings on phase 1").

### Gates

Both builds without a warning (`-Werror`). `ctest -L fast -j12` under the corpus's load, the delivered tree after the
rulings, 59 entries with `test_tuner_box`: **`build` 45 pass at their clock, `build-tune` 46; every other entry but one
times out at its clock and passes run alone and unclocked** -- `build`'s 13: `test_movegen` 125 s, `test_search` 113,
`test_engine` 64, `test_leaf_walk` 129, the plant entries base 142, pawns 312, threats 415, king_safety 121 and
endgame 138, `test_mate_breadth` 328, `test_mate_carry` 279, `test_fastchess_script` 79, `test_plan_params` 37;
`build-tune`'s 12, the same less `test_plan_params`, 45 to 290 s -- **and `test_tuner_gradient` fails 2 of 61092
assertions, the clamp case's precondition above, in both builds** (`build`'s timed out at its clock and was run alone,
`build-tune`'s failed within it). `test_tuner_box` passes in both, 0.9 and 1.0 s.
`test_clang_format_script` with `CLANG_FORMAT_MAJOR=22`. `CLANG_FORMAT_MAJOR=22 ./clang-format.sh --check` clean.
`tools/plan_prose_check.py`, each mode alone, exit 0: `--touches` 0 flagged, `--params`, `--citations` 0 flagged,
`--gate` agrees, `--prose` 0 flagged. `chesso bench` 5482277 in both builds. **Tier 2 (DEC-141) does not bind**: no
`make_move`, `unmake_move`, generator or search change and no pruning, reduction or extension rule; under `src/` only
`evaluation.cpp`, `evaluation.hpp` and `eval_trace.hpp`. `tools/gate_extra.sh` was not run. DEV_MANUAL.md updated (the
gradient check's counts and the factor's case, `eval_spread`'s and `truncation_scan`'s view of the factor, the groups,
parts, tie row and box, `feature_audit`'s cell columns, support lines and the corner dependency, the coverage blocks and
the two goldens' rows; since the rulings the 482-parameter count, the tie refusal, `test_tuner_box` and both goldens'
rows again); MANUAL.md read and unchanged: no option, command or output of the engine moves.

**The truncation bound, DEC-350 (1): the conditional form, by the coordinator's ruling on the fast check.** First
built unwidened: on the `forced` build the case was green at 3 x 23/24 over its positions, none of which is a cell row
past 2.875. `truncation_scan` on that build over S083's corpus then found **one** row past it, `8/5k2/8/5K2/5NRP/8/8/5r2
b`, a row in a cell, at 2.891927, under 2 x 23/24 + 3071/3072 = 2.9163 (six more at 2.875 exactly), and the ruling took
that as the evidence the brief asked for. So the case's bound is now per row (`truncation_bound()`, DEC-350 (1) cited
there): a row whose cell is off F gets 2 x 23/24 + 3071/3072, every other row keeps 3 x 23/24, unchanged at the
identity. That row and its mirror are `cell_truncation_positions`, in the case and in the forced-cell case, whose
precondition now asserts a cell row past 3 x 23/24 (2.89193). Readings below, "The rulings on phase 1".

### The rulings on phase 1

The coordinator's two messages of 2026-11-04: rulings on the first report, then the fast check's six findings. Every
new guard below was seen red on its plant before it was read green; the readings are `adocs/data/S124_phase1_guards.txt`'s
and `adocs/data/S124_preconditions.txt`'s.

**Ruling 1, the clamp case: (a), DEC-316's form as DEC-343 applied it. Tried; it does not land, and I stopped as the
ruling says.** `adocs/data/S124_gradient_rows.cpp` (new) is `S101_gradient_rows.cpp`'s rule in a mode for the clamp
case's setting: the gradient read at the shipped constants with +40 on the eighteen king safety weights, the case's
labels, K 1; S121's eligibility and the case's own clause, each row of the pair more than a centipawn from the kink at
+40; TARGET `passed_king_enemy_mg[5]` (996), MULTIPLE 3; one pair. Over the 124 rows the base reads -4.759e-5 at 996;
153 eligible pairs tried, the pick `7K/1k6/8/8/8/8/pppppppp/NNNNNNNN w - - 1 2` and its mirror, which takes 996's
relative error at +40 from 3.40e-7 to 9.90e-8. `S083_tuner_preconditions.cpp clamp` over the 126 rows then still
answers no push from +10 to +200: +30 keeps the KBN coverage pair 0.75 cp from the kink, which no added row moves, and
+40's worst moves to 984, `passed_king_own_mg[5]` -- S101's own DEC-316 target -- at 3.39e-7, past 2e-7. The main
gradient case read 4.92e-7 at 992 with the pair, green; the clamp case red on the same two checks. The pair is out
again (tests/test_eval_positions.hpp at its 124 rows); the program stays as the reading, its header saying it did not
land, and on the delivered tree it prints its pick and reads the marker absent. (b), (c) and a second pair were not
tried.

Draft lines for the coordinator's decision:

- *Context:* S124's coverage block puts its KBN pair 0.75 cp from the clamp's kink at `CLAMP_PUSH` +30, and
  `S083_tuner_preconditions.cpp clamp` answers no push from +10 to +200 over the 124 rows. DEC-316's one pair, picked
  by `S101_gradient_rows.cpp`'s rule at the clamp case's setting (`adocs/data/S124_gradient_rows.cpp`), takes +40's
  failing parameter, `passed_king_enemy_mg[5]`, from 3.40e-7 to 9.90e-8, and the next, `passed_king_own_mg[5]`, then
  reads 3.39e-7: one pair does not settle it.
- *Decision:* the coordinator's, among (b) the rule's margin from 2e-7 to 4e-7, which answers +40 on the 124 rows and
  still +30 on the base 106; (c) the coverage rule's kink clause, which trades this red for two (above, "Coverage and
  the preconditions"); or more than one pair, which ruling 1 excluded.

**Ruling 2, S310's positional member: by identity.** S310's step file and the script's header both name the member as
the fixture less DEC-316's pair at S101's candidate, "the rows S101's fit went chaotic without"; "less its last pair"
was how S310 found it, the pair being last then, and S124's block made it stale. So `dec316_pair()` finds the pair by
its marker comment in tests/test_eval_positions.hpp (exit 2 if absent or not in the compiled list), and
`write_gauge_fixture()` drops it by identity, every other row keeping its own label and score. **Re-derived: the rule answers 3, not the
first report's 4.** The identity member is the harsher one: its four starts (shipped, 1, 3, 10 cp) first pass 1e-9 at
10, 6, 7, 7, where the positional member's, which had dropped S124's last pair, did at 12, 9, 9, 9 and the family's
onset was 8 (the case's own fixture, 12, 10, 8, 10, unchanged). Onset 6, half 3, and the shipped constants at 3 walk
1.7570 (176 times the floor) and travel 1428.1. `ADAGRAD_HOLD_STEP` is 3 and the script, run again with it, exits 0:
at 3 `apart` 1.14e-12 at epoch 300, at most 2.16e-12 through 1200 on the case's fixture and 5.24e-11 over the family,
4.3 decades under the bound, every hold at most 1.15e-14.

**Fixed on the way:** `adocs/data/S101_gradient_rows.cpp` asserted the fixture held exactly its base rows and its pair,
true until S124's block was appended; now at least that. It reproduces its pair (`yes`; 2.07e-6 to 1.11e-7 at 984).

**The fast check's six findings.**

1. *One pick, both libraries.* `scaled_taper()` computes the cell once, `endgame_cell(board, E1's sign)`, in both
   builds; the trace build alone also computes both candidates and records them, and nothing it records reaches the
   score. INV-6 re-read: `S124_objdiff.py` exit 0, every function identical, `endgame_family_counts()` the one new;
   `chesso bench` 5482277 in both builds. The guard over the non-trace library with cells off F:
   `adocs/data/S124_engine_eval.cpp` (new), built against the forced build's `libchesso_engine.a` and
   `libchesso_engine_trace.a`, prints `evaluate()` for every row of S083's corpus, compared line for line; the trace
   library is in turn held to `exact_score()` by the identity case and `truncation_scan`. Unplanted, 0 rows of 6226944
   differ; plant 12, the pick reversed in `chesso_engine` alone, 840136 differ; plant 11, reversed in both, 0 differ,
   and the forced identity case reads that one red, 796 checks. A plants-script guard, not a ctest entry: it needs the
   forced build.
2. *The box's call sites.* `tests/test_tuner_box.sh` (new, `test_tuner_box`, fast): 48 rows, KRP against KB labelled 0
   (cell 4, P=1 d=1) and KQ against KR labelled 1 (cell 2, P=0 d>=2), two of each a game; `--only endgame_scale --lr
   4 --epochs 200 --report 1`, so every epoch can be the emitted one; the header's and `--vector`'s factors in [0, 128]
   and equal, and the precondition that cells 4 and 2 sit at 0 and 128. Green, `128 128 128 128 0 128 128 128 128 128 128 128
   128`; red with the in-loop call left out (plant 13, `header factor 2 is 422`) and moved before the step (plant 14,
   `132`). The call before the loop is not
   guarded: it boxes the shipped constants, in [0, F] by a `static_assert`, after ties of scale 1, so no fit sees it.
3. *Ties on boxed rows.* `parse_ties()` refuses an `endgame_scale` tie of any scale but 1, "a tie on endgame_scale
   takes scale 1: the box after the ties would break any other". `test_tuner_groups` "a tie names S124's factors by
   cell, one half and no suffix" gained 0.5, 2 and -1 refused and an explicit 1 accepted: red before the fix, 6 of its
   20 assertions failed (the three refusals' two checks each); green after, 29042 assertions in the binary.
   DEV_MANUAL.md's sentence says so.
4. *DEV_MANUAL.md's count.* "all 1190" is now the 482 parameters the product reaches, with the reason: over all 1190
   the worst is 2.4e-5 at `backward_rank_mg[0]`, rounding over a gradient that cancels on endgame rows.
5. *The truncation bound, conditional* (above, "Gates"): `truncation_bound()` in tests/test_eval_trace.cpp, DEC-350
   (1) cited there; `cell_truncation_positions`, the scan's 2.89193 row and its mirror, in both cases. With every cell
   at F the case is green over 9000 assertions and red on plant 10, the smooth score moved 0.03 on every row at F (4
   checks), so a row at F keeps 3 x 23/24. With plant 9, the old bound on every row, the forced-cell case is red on the
   two rows (2 checks), and so is the forced build's bound case; unplanted both green, the forced build's worst gap
   2.89193.
6. *"0 is a draw"* corrected in src/evaluation.hpp's comment, in "The design as built" above and in the specs draft.

### Draft wording for specs.md, the coordinator's

- The `evaluation` row, after S122's sentence on its landing: "**S124's endgame family sits in the cheap stage at its
  identity** (2026-11-04, DEC-350): a scale factor f_c in [0, 128] per cell multiplies E1 -- `board->material` plus
  stage one's positional pair's endgame value -- inside stage one's one taper, `material + (128 X + (f_c - 128) E1 (24
  - phase)) / 3072` with X `taper()`'s numerator, so at 128 it is `taper()`'s integer; thirteen cells by counts, the
  first that holds: a lone king (every dead position among them) none; one bishop a side on opposite colours, by the
  strong side's pawns P <= 2, 3 to 4, >= 5 with nothing but pawns, one cell with a rook a side, none otherwise; and P 0
  to 2 by d, the strong side's men in phase units less the other's, <= 0, 1, >= 2; the strong side E1's sign; at 0
  stage one keeps (material + the pair's middlegame half) phase / 24, E1's share alone removed. Mop-up's
  three linear pairs sit in the same pair in its domain, a lone king against a side with no pawn and two phase units or
  more, knights alone excepted: the lone king's centre Manhattan distance, 14 less the kings' Manhattan distance, and
  for K+B+N 7 less the lone king's Chebyshev distance to the nearer corner of the bishop's colour. At 128 and zero both
  are in no expression of the search's evaluation (INV-6, `adocs/data/S124_inv6.txt`); stage two and its clamp are
  untouched. The trace records both candidate cells and the tuner picks by E1's sign at the weights it holds."
- The `absent, evaluation` row: "the tuner carries ..., S122's 50 ... and, since S124's landing, S124's 19 -- the
  thirteen factors at 128 and mop-up's six at zero, in no expression -- making 1190 fitted and 1095 shipped (1171 and
  1095 before S124's landing; ...)".
- The `absent, evaluation model` row: "endgame scaling factors" leaves the absent list for "endgame scale factors and
  mop-up, present in the code since S124's landing at the identity and in no expression (row above)".

### Pre-registered: the screen, a draft (DEC-350's parts and order, S122's form)

Every corpus figure below is the research pass's, on the void corpus, **to be re-read on S122's regenerated corpus**.
Nothing here is fixed until the coordinator writes the screen's script and this becomes its header; a change after
the first fit is a dated section here and a decision.

- **The corpus**: S122's regenerated prepared corpus (DEC-349) and its own held-out games, at the landed tree's K; the
  labels the games' results under the laws (DEC-349 (5), DEC-350 (9)). The identity rule before any fit:
  `feature_audit --free endgame_scale` on it -- at the landing, on S083's corpus, rank exactly 1118 of 1190, nullity
  72: S122's 71 (its 34 zero columns and 37 dependencies by construction) and the corner pair, 0 further; to be
  re-read -- every cell's column non-zero, and the corner pair held by the freeze.
- **P0, a reading: head's conversion test.** Starts: distinct training-side root positions of mop-up's domain, one a
  game, 200 each of KRvK, KQvK, KRBvK, KRNvK, KBNvK and every KBBvK game's; each start's clock zeroed and kept only
  where Syzygy reads 2 there; self-play at 100000 nodes a move under the laws, no adjudication; converted = mated within
  50 moves. About 10 min. If head converts every start, mop-up is recorded zero and P1 is not run.
- **P1, mop-up's SPSA** over its pairs on P0's objective (plies to mate, the bound for a failure), about 3 h, **the
  corner as one parameter** -- its middlegame half tied or frozen, the pair being one direction (above) -- then the
  conversion test on fresh starts; kept iff McNemar's one-sided z > 1.645 over head and no signature converts fewer.
  The SPSA instrument is not built (below).
- **F1, F2, F3**, `--only endgame_scale.f1`, `.f2`, `.f3`, in that order, the old constants frozen, earlier survivors
  live, each paired against the landed tree on the regenerated corpus's own held-out games, kept iff d > max(1.645
  sd(d_s), 2e-6) over five quarter samples, every fit `--epochs 20000 --report 100 --patience 20` (DEC-345 (1)); F3
  with `--tie` holding OCB_PURE P >= 5 to P 3-4 at scale 1 (`endgame_scale 11 10`) unless that cell's support reads
  1000 games or more (DEC-326 (5)). OCB_PURE P <= 2 stood on 1047 games on the void corpus and stands on 905 on
  S083's: if under 1000 on the regenerated one it has no supported neighbour in F1, and that stops for the
  coordinator before F1 is fitted. Research figures, void corpus: F1 -256 in sample, F2 -290, F3 -37 (1e-6, all rows).
- **The tablebase guard**, every part: the training side's rows of five men or fewer labelled by the tables at each
  row's own clock (WON 1, DRAWN and SPOILED 0.5, LOST 0, EDGE left out); a part raising that loss by more than 1.645
  whole-game errors is refused whatever its held-out d. F3 has no such row and is screened on the loss alone, and its
  stamp says so; F1's OCB_PURE cell is guarded on its P=0 and P=1 rows alone.
- **The cost**, `S124_phase1_cost.sh`'s sink at the candidate's masks; it decides nothing, the verdict carries it.
- **The SPRT**: one `{0, 5}` nElo of the survivors, 8+0.08, Hash 16, `books/noob_3moves.epd`, concurrency 12, against
  the landed tree; 41861 games and 19.84 h at the midpoint, 25591 and 12.13 h on a bound; cap 20950 rounds, 41900 games,
  19.86 h; S101's abort rule; an A/A of 1000 games first if the harness moved. The two-sided resign at 400 cp hides most
  of mop-up's conversions from the verdict, and this pre-registration says so.
- **On H0 or no verdict**, in order, each `{0, 5}` against what has landed, survivors only: A = mop-up, B = F1, C = F2
  and F3's survivors.
- **Machine hours, inferred**: P0 10 min; P1 about 3 h 10 m; a part's six fits about 36 min at patience to 4 h 50 m at
  the cap; the guard minutes; the cost about 1 h; the SPRT 12.1 to 19.9 h.

### Open, and what phase 2 builds

- **The clamp case's golden**: red, and ruling (a) did not settle it (above, "The rulings on phase 1"). What is left
  is the coordinator's: (b), the rule's margin, which answers +40 on these 124 rows by the table above, or more than
  one pair, which the ruling did not allow.
- **Mop-up's SPSA instrument**: not built. DEC-350 (4) fits mop-up by SPSA on conversion; the tune build exposes no
  evaluation weight over UCI, so the six would need tune-build options -- a UCI surface change (`test_uci_surface`,
  MANUAL.md, specs.md) -- or a driver that rebuilds per point; and `tools/spsa_driver.py` plays matches, not conversion
  starts. Phase 2's, with P0's conversion script.
- The screen's script, `S124_screen.sh`, is not written; the draft above is its header.

### Findings beyond the step, not fixed

- (a) **Mop-up's corner pair is one degree of freedom**, DEC-350 (4)'s "three linear pairs" notwithstanding: KBN
  against a king alone is always at phase 2, so the engine, the loss and an SPSA all see 2 mg + 22 eg of it and nothing
  else. P1 should fit it as one number (above). Not changed here: the ruling names three pairs.
- (b) `adocs/data/S310_adagrad_step.cpp`'s positional member: fixed by identity, the coordinator's ruling 2 (above,
  "The rulings on phase 1"); its rule then answers 3.
- (c) S122's screen pins the layout: `adocs/data/S122_screen.py` `PARAMS = 1171`, `EXPECTED_RANK = 1100`, and
  `.tuning/verify_fit.py` reads 1171 (S122's record). On a tree with this phase the audit reads rank 1118 of 1190, so
  an S122 `audit-check`, `apply` or `verify_fit` run there refuses; and `tools/tuner`'s header now emits `mopup_mg`,
  `mopup_eg` and `endgame_scale`, which `.tuning/apply_fit.py` (not read) would meet. Harmless while S122's screen
  runs on its frozen tools; the coordinator's order to settle.
- (d) The step's `touches:` (DEC-350 (11)) lacks what this phase also touches: `tests/test_eval_model.cpp`,
  `tests/test_eval_positions.hpp`, `tests/test_endgame_positions.hpp` (new), `tests/test_tuner_groups.cpp`,
  `tests/test_evaluation.cpp`, `tests/CMakeLists.txt`, `tools/tuner_groups.hpp`, `tools/tuner_optimiser.hpp`,
  `tools/truncation_scan.cpp`, `tools/eval_spread.cpp`, `DEV_MANUAL.md`. The header is the coordinator's.
- (e) Environment, not code: a command this harness moves to the background runs its later children at `SCHED_IDLE`
  (or nice 19 under `nice -n 10`), starved by the corpus's nice-0 threads; long runs here went through `nohup setsid
  nice -n 10`, which keeps them at nice 10. `.moltke.local.md`'s watcher section may want the note.

## 2026-11-05: phase 1 rebased onto S122

One Opus 5.5 subagent, coordinated; worktree `../chesso-s124p1b`, branch `s124p1b` at `bcc41f3`, S122's landing. Phase
1's diff (`c3c8f2d2...`, 40 files on `d83d6c0`) applied with `git apply --3way --index`, staged and not committed. No new
design; nothing fitted, timed or played. Every reading with its command is in `adocs/data/S124_rebase_goldens.txt`;
INV-6's is the second section of `adocs/data/S124_inv6.txt`. The sections above are phase 1's on `d83d6c0`, kept as
history. **Two reds remain that neither of the brief's stops names, and the diff does not land until they are ruled**
(below, "Two reds").

### The conflicts, each resolved by intent

Four of the nine overlapping paths conflicted. The other five (`adocs/data/README.md`, `adocs/data/S101_gradient_rows.cpp`,
`src/evaluation.cpp`, `src/evaluation.hpp`, `tests/test_evaluation.cpp`) merged cleanly and were read after.
- `tests/test_eval_positions.hpp`: S122's re-picked DEC-316 pair (candidate 5, with its DEC-354 comment) is kept. S124's
  block follows it, and the S101 pair that phase 1's side still carried is dropped. The block then re-derives unchanged
  (below).
- `tests/test_eval_trace.cpp`: S122 made the bound case's bound a local, `3 x 23/24 + 1` while its curve is live. S124
  made it per row, `truncation_bound()`. The curve's `+ 1` moves into `truncation_bound()` and into the forced-cell case's
  `plain_bound`, so that a row at F has one bound in both cases. The curve's truncations are in stage two and the factor's
  division is in stage one, so the two add. This is the merge that turns the forced-cell precondition red (RED 2).
- `tests/test_tuner_gradient.cpp`: `ADAGRAD_HOLD_STEP`'s and the walk floor's comments keep both histories, with the values
  re-derived. Phase 1 had put its endgame recovery case between S122's curve-recovery comment and that comment's own
  case, leaving the comment over the wrong case. The endgame case now sits before the comment, and S122's new paragraph
  ends it. A trivial misplacement, fixed in scope.
- `DEV_MANUAL.md`, three conflicts: S122's text is kept and S124's additions are laid on it with the rebased readings. They
  are the gradient check's paragraph and the rows for the coverage blocks, `CLAMP_PUSH` and `ADAGRAD_HOLD_STEP`.
- Beyond the text: `adocs/data/S124_coverage_rows.cpp` and `adocs/data/S124_gradient_rows.cpp` each carried a copy of
  `stage_two()` without S122's curve. S122's phase 2 fixed that copy in the other tools (DEC-354). Each now adds the curve
  in the same form; the coverage block's picks are unchanged by it.
- `adocs/data/S310_adagrad_step.cpp` finds DEC-316's pair by its marker, whose first line still reads "at S101's
  candidate". The two rows after it are now S122's re-pick, so the script's header, the function's comment and its
  error message say so. The identity pick drops S122's pair, and the logic is unchanged.

### Where the factor sits against S122's terms

The factor multiplies E1, `board->material + eg_value(pair)`, the pair being the psqt sum, the pawn families, placement
and mop-up, inside stage one's one taper in `cheap_score()`. S122's terms are in stage two: the checks, weak squares,
storm and curve, beside the linear five, in `evaluate_expensive()`'s mobility and king safety sum. That sum has its own
taper and is clamped at `LAZY_EVAL_MARGIN` 275. So the factor never scales a king safety term, and the clamp never sees
the factor. The two meet only in the residual between the smooth and the exact score, where each adds its own
truncation. **The identity holds at the new base:** with every factor at 128 and mop-up at zero, nothing scores
differently from `bcc41f3`.
- `chesso bench` reads 4707943 in both builds, `bcc41f3`'s.
- `tools/search_bench.py` against `bcc41f3`'s own binary gives node counts and best moves identical at depth 9 (c3d5
  25473, e2a6 127664, d7c8q 34197) and at depth 12 (c3d5 94541, e2a6 353715, d7c8r 409231). These are S122's phase 2
  streams.
- `adocs/data/S124_objdiff.py`: every function identical, `endgame_family_counts()` the one new.
- The cell census, `S124_cell_check` over S083's corpus and S082's three views, reads `adocs/data/S124_cells_check.txt`
  line for line, every block with 0 rows differing.
- The engine-against-trace guard, `S124_engine_eval.cpp` on a forced build, reads 0 rows of 6226944 differing. Plant 11
  reads 0 and plant 12 reads 840136, as on `d83d6c0`.

### Every golden, each by its script

| golden | phase 1 on `d83d6c0` | S122's landing | rebased | script |
|---|---|---|---|---|
| DEC-316's pair | S101's | candidate 5 | **candidate 5, reproduced** | `S101_gradient_rows` |
| S124's coverage block | 9 pairs; smallest gradients 3.06e-8, family 9.73e-7 | -- | **the same 9 pairs, reproduced**; 3.117e-8, family 1.020e-6 | `S124_coverage_rows`, S083's corpus |
| S121's, S123's, S125's, S101's blocks | reproduce | reproduce | **reproduce** | their four tools |
| the gradient case's worst | 4.63e-7 at 992 | 8.61e-7 at 984 | **8.60521e-7 at 984**, x1.16 | `test_tuner_gradient` |
| `CLAMP_PUSH` | no push, +30 red | +50 | **+40**: 4 rows bound, the farthest at 280.4, the nearest other at 253.3, every row 2.18 from the kink, finite differences 1.12e-7; +50 reads 2.05e-7 | `S083_tuner_preconditions clamp` |
| the fixture clear of the clamp | 113.3 against 183 | 174.4 against 274 | **174.4 against 274** | the same |
| `ADAGRAD_HOLD_STEP` | 3, onset 6 | 2, onset 5 | **3, onset 6**; apart 5.68e-13 at 300, the family at most 7.5e-12 | `S310_adagrad_step` |
| gauge walk, Adam / AdaGrad | 2.3017 / 1.7570 at 3 | 1.2516 / 0.3832 at 2 | **0.6927 / 1.3259 at 3**, both the rook's; apart 1.14e-12 / 5.68e-13, holds at most 1.04e-14 | `S083_tuner_preconditions walk` |
| the walked counts | 179059 assertions, 17794 positions | -- | **unchanged**; the counts read no weight | `test_eval_model` |
| the factor's gradient case | 3.02e-7 at 726 | -- | **3.4757e-6 at 726, red (RED 1)** | `test_tuner_gradient` |
| `cell_truncation_positions`, the forced-cell precondition | 2.891927 past 2.875 | -- | **no re-derivation; red (RED 2)** | `truncation_scan --min` on a forced build |
| forced `truncation_scan` | 7 past 2.875, worst 2.891927 | -- | 7030 past 2.875, worst 3.690165, every row's identity holding | the same |
| `feature_audit --free endgame_scale` | rank exactly 1118 of 1190, nullity 72 | -- | **not computed**: the tool's own refusal while S122's curve is off its seed; every support line unchanged | `tools/feature_audit` |
| ruling (a)'s pair | did not land | -- | moot: no pair among 784, exit 1 by its own clause | `S124_gradient_rows` |

Truncation and spread: S122's four `truncation_positions` and its bound case are green with S124's rows (worst 3.67232
past 3.6). Phase 1 changed no spread case. The plants, run again on scratch builds (the record's last section): every
plant red on `d83d6c0` is red again by its own check, except plants 9 and 10 (below, RED 2).

### The brief's two stops: neither fires

- (a) The gradient case's worst is 8.60521e-7 at 984, its rows as the rules pick them, under 1e-6. Not DEC-344 (9)'s third
  recurrence.
- (b) `CLAMP_PUSH`'s rule answers +40 on the rebased fixture. So `adocs/data/S124_clamp_options.txt` was not written.

### Two reds, not settled here: the coordinator's

Neither stop names these, and neither can be made green without changing a test, so both are left as they read. Each is
red in both builds; `ctest -L fast` reads 57 of 59 in `build/` and in `build-tune/`.

**RED 1, "the endgame factor's gradient is the derivative, chain rule in": 3.4757e-6 at parameter 726,
`psqt_eg[king][b6]`, against 1e-6.** Phase 1 read 3.02e-7 at the same parameter. The case's rows are S124's population,
which no rule picks and no weight moves, so S122's constants moved the error and not the rows.
- 726's analytic gradient, -1.98e-9, is 1.1e-5 of the largest the case reads.
- Numeric and analytic agree to about 6e-15 at every h. The relative error reads 2.1e-6 to 4.9e-6 from h 0.04 to 0.0025,
  flat in h, and Richardson's difference reads 3.99e-6. This is the summation's rounding floor over a weight nearly
  stationary on these rows, DEC-316's class, and the derivative is right.
- 1 of the 482 parameters is past 1e-6; the next, 739, reads 5.9e-7. The normwise reading is 5.63e-9.
- In DEC-354's names: B (smaller h) is red, F (Richardson) is red, C (normwise) is green, and D (rows) has no rule that
  picks rows for this case.

So only a metric change or a new row rule answers it, and either is a ruling. The case uses the same file and the same
1e-6 bound as DEC-344 (9)'s case. Whether it counts as that recurrence is the coordinator's to say; by the brief's words
it does not.

**RED 2, the forced-cell case's precondition, `worst_scaled > plain_bound`: 3.01941 against 3.875; and its golden
`cell_truncation_positions` has no re-derivation.** With S122's curve live, a row at F is bounded by 3.875 and a row in a
cell off F by 3.9163. The precondition needs a cell row past 3.875, and S083's corpus has none at the forced cells:
- The scan's worst cell row reads 3.544352, and the worst row of all 3.690165.
- With the curve held at its seed (a scratch probe over the whole corpus), the worst cell row reads 2.864258, and none
  passes 2.875.
- The golden's row itself reads 2.338053 with the curve live and 2.058594 with it at its seed. S122's linear weights
  moved it.

Two guards are blind at the new base for the same reason:
- **Plant 9**, the old bound on every row, now reads green on the forced build, and in the forced-cell case only the
  precondition fails.
- **Plant 10**, the smooth score moved 0.03 on every row at F, reads green in the bound case. The bound at F is 3.875
  and the worst row is 3.67232.

Options, each the coordinator's:
- (i) A per-row curve allowance, `+ 1` only where the two kings' T can differ. This is new design for both cases.
- (ii) The forced-cell case holds the curve at its seed, as it forces the cells. Even then S083's corpus has no evidence
  row, so it needs another corpus, S122's prepared one, or a constructed row.
- (iii) The precondition and plant 9's guard read only while the curve is at its seed, in S122's own form for its
  curve-constant clause. This is a recorded weakening while the curve is live.

### S122's pinned tools, finding (c) above: the coordinator's ruling

S122 is closed. `adocs/data/S122_screen.py`'s `PARAMS = 1171` and `EXPECTED_RANK = 1100` stay as they are, a tool
re-derived at its own tree in DEC-347's form, and one comment line beside the pins says so. The scripts under `.tuning/`
are gitignored and were not touched.

### Finding (d) above: `touches:` widened

The header now names every path phase 1 touched outside its own new data files, and the three other steps' tools it
edits.

### The pre-registration draft, what moved

- "The identity rule before any fit", `feature_audit --free endgame_scale`, no longer reads a rank at the landing. Its
  identity report is "not computed" while S122's curve is off its seed, so the screen's header needs another form for
  that rule.
- The supports are unchanged: OCB_PURE P<=2 on 905 games, P=3-4 on 1657, P>=5 on 798. Mop-up's corner is on 196 games.

### Gates

- Both builds: no warning. `chesso bench` 4707943 in both.
- `ctest -L fast -j10` in `build/` and `build-tune/`: 57 of 59 each. The two reds are RED 1 (`test_tuner_gradient`) and
  RED 2 (`test_eval_trace`). Every other entry is green within its clock, the machine idle but for this work.
- `CLANG_FORMAT_MAJOR=22 ./clang-format.sh --check` is clean.
- `tools/plan_prose_check.py`, each of the five modes exit 0: `--touches` and `--citations` 0 flagged, `--params`,
  `--gate` agrees, `--prose` 0 flagged.
- Tier 2 (DEC-141) does not bind: the rebase adds no `src/` change beyond phase 1's.
- The cost was not run again, as the brief says.
- `DEV_MANUAL.md` takes the rebased readings and the curve's allowance in the truncation scan's paragraph. `MANUAL.md`
  was read and is unchanged.
- `tools/truncation_scan.cpp`'s S124 header and usage lines gain the curve's allowance.
- `adocs/data/S124_phase1_plants.patch` is regenerated so that it applies without fuzz: one hunk's context moved with
  `truncation_bound()`'s curve term.

### Findings beyond the rebase, not fixed

- `feature_audit`'s identity report is not computed at S122's shipped constants (above). Every later family's
  rank-before-fit rule, S126's included, meets the same refusal.
- S122's own truncation bound at F, 3.875, sits 0.185 above the corpus maximum of 3.690. So `test_eval_trace`'s bound
  case cannot see a residual error under that, which is plant 10's blindness, S122's form and not S124's.
- `DEV_MANUAL.md`'s DEC-142 table has no row for phase 1's golden `cell_truncation_positions`. That was phase 1's
  omission, left until RED 2 is ruled.
- `adocs/data/S124_gradient_rows.cpp` answers a question DEC-354 withdrew. Its header now says it is moot, and it stays as
  the record of the reading on `d83d6c0`.

### 2026-11-05: the coordinator's rulings on the two reds, read

**RED 2, option (i) as ruled: it cannot work, so it was stopped before any change and (ii) was not tried.** The rule
gives a row its +1 only where S122's curve is non-zero there at the constants under test: either king, either half, x >
0. The shipped curve's endgame constant is 229, and over S083's corpus that rule fires on every row, 6226944 of
6226944, both at the shipped constants and at the case's forced cells (`adocs/data/S124_rebase_goldens.txt`, its last
section). So every bound keeps its +1:
- the precondition stays 3.01941 against 3.875;
- plants 9 and 10 stay green;
- S122's bound case at F keeps its 0.185 of slack.

Nothing of (i) is in the tree. For the ruling, the same probe also read the tightest per-row form, the curve's own
residual. That is `|d_mg phase + d_eg (24 - phase)| / 24`, where d_h is the two kings' fractions of T(x) in a half,
White's taken off.
- It holds on every row and is reached exactly.
- On the forced build one cell row passes a row at F's bound by 0.0078, `1k2r3/1pp5/p7/5q2/3Q4/2N3P1/5P2/3R2K1 w`.
- 13 rows (16 at the shipped constants) sit within 0.03 of their bound.

So that form would let `cell_truncation_positions` be re-derived and plants 9 and 10 read red, but it is not the rule
as ruled. `DEV_MANUAL.md`'s golden table gains the `cell_truncation_positions` row, which states that the golden is
pending.

**RED 1, the owner's: options A and B read, nothing applied** (`adocs/data/S124_factor_gradient_options.txt`).
- **A**: DEC-316's rule, written before it ran. The candidates are the population's own generator at twice the
  placements, with S101_gradient_rows.cpp's eligibility plus the case's E1 filter. It picks one pair after 157 eligible
  ones, `8/8/8/3r4/8/1k6/8/K3R3 w` and its mirror, which takes 726's gradient x65. The case then reads 6.27485e-7 at 739,
  `psqt_eg[king][g5]`, x1.59 under its bound, so the rule stops after one pair. With the pair appended to `population()`,
  every reader stays green and moves no golden. The only red left is RED 2's precondition, unchanged.
- **B**: normwise reads 5.632e-9 here. On the two earlier recurrences it reads S101's 2.63e-7 and at most 8e-9 for
  S135's, so it would have caught none of the three.

**`feature_audit`'s refusal, a finding for phase 2, not built.**
- The identity report has a column for S122's curve only where every side of every row shares one x per half. That
  holds at the seed, where x is the constant on every side. There each half's column is one slope times the integer
  `n_W,i - n_B,i` (`group_slopes()`).
- S122's own rank, 1100 of 1171 with nullity 71, was read there: phase 1 at the seed, where the constant's two columns
  are zero and the curve's other inputs' 22 columns duplicate the linear cells.
- At the shipped 1245 curve each king has its own x, so the tool refuses.
- What it lacks is the curve's columns linearised at the shipped x, row by row:
  `sign (max(x_W,h, 0) n_W,i - max(x_B,h, 0) n_B,i)` per half, times the half's taper weight.
- At integer weights x is an integer, so T'(x) = 2 max(x, 0) / 2048 is that integer over 1024. The common factor 1024
  changes no rank, and the column stays exact for the modular rank.
- The rank read then is the design's local rank at the shipped point. The curve's columns no longer duplicate the
  linear five there, so the by-construction count is not S122's 22. The pre-registration's identity rule must be
  restated for it.

### 2026-11-06: DEC-355 implemented

One Opus 5.5 subagent, coordinated, in `../chesso-s124p1b`, staged on the rebase and not committed. Nothing fitted,
timed or played. Every reading with its command is in `adocs/data/S124_rebase_goldens.txt`, its section "DEC-355
implemented".

**The two pick rules, amended before either script ran** (2026-11-06, each also at its golden's site and, for
`truncation_positions`, in `adocs/data/S083_truncation_pick.py`'s docstring):

- **`cell_truncation_positions`.** `truncation_scan` reads each row less its own curve residual since DEC-355, so
  `truncation_scan --data <corpus> --min 2.875` on the `-DS124_FORCED` build prints the rows past the bound a row at
  F would have in their place, which only a row whose cell is off F can pass. The golden is the hit with the largest
  reading, ties to the scan's first, and the cases add its mirror. With no hit there is no golden and the forced-cell
  precondition is red.
- **`truncation_positions`.** The scan's first column is the difference less the row's curve residual since DEC-355:
  on the 1/24 lattice again, its maximum 69/24, and past 69/24 on no row at F. So `S083_truncation_pick.py` keeps the
  hits at the scan's largest reading, each FEN once, as S083's rule wrote it, and S122's branch past 3.0 cannot fire.
  The command is unchanged: `truncation_scan --data <corpus> --min 2.8` on `build/`, then the script on its stdout.
  "The pinned positions reach the truncation bound" and the bound case's top clause read the same per-row quantity,
  past 2.0 each and the worst past 2.8.

**What changed.** `tools/tuner_trace.hpp` gains `curve_residual()`, the curve's exact share of a row's residual at the
integer weights read, `|d_mg phase + d_eg (24 - phase)| / 24` from each king's `(max(x, 0)^2 mod 2048) / 2048`, and
`truncation_bound()`, the taperings' per-row bound plus that residual. `tests/test_eval_trace.cpp`'s own
`truncation_bound()` and `curve_is_live()` are gone: the forced-cell case and the bound case call the shared one, and
`tools/truncation_scan` holds every corpus row to it (a row past it is counted, the first named, exit 1). Where a case or
the scan reads how near a row comes to its bound, it reads the difference less the row's residual against the
taperings' part: the forced-cell precondition, the bound case's top clause, the pinned case's two clauses, and the
scan's printed column, past-2.0 count, `--min` and worst. At the curve's seed the residual is zero and nothing reads
differently. Tempo's term in the shared bound reads the weights' tempo, which is the engine's at every weights the cases
use.

**Red first.** Under the per-row form, before either script ran, three cases read red on the stale goldens: the
forced-cell precondition 2.57812 against 2.875, and the bound case's and pinned case's top clauses 2.75 against 2.8.
No row any case reads was past its own bound. S122's four read 2.667, 2.625, 2.625 and 2.750 so.

**Condition 1, the bound on every corpus row: holds.** `truncation_scan` over S083's 6226944 rows reads 0 past their
own bound at the shipped constants (`build/`, `--min 2.8`: 88743 past 2.0, 66 past 2.8, the worst 2.875, the largest raw
difference 3.690165) and at the forced cells (a `-DS124_FORCED` build, `--min 2.875`: 90088 past 2.0, 5 past 2.875, the
worst 2.882772). 16 distinct positions sit exactly on their bound at the shipped constants.

**Condition 3, the goldens re-derived by their scripts after the amendments above.**
- `cell_truncation_positions`: `8/5k2/8/5K2/5NRP/8/8/5r2 b - - 6 68` -> `1k2r3/1pp5/p7/5q2/3Q4/2N3P1/5P2/3R2K1 w - - 0 32`,
  the largest of the forced scan's 5 hits. The other four sit at 69/24 and pass 2.875 by an ulp. The row reads 2.882772:
  raw 2.894674 less its residual 0.011902, 0.0078 past a row at F's 2.875 and 0.0336 under its own bound. It reads
  2.1845 at F.
- The precondition `worst_scaled > plain_bound` now reads **2.88277 > 2.875**, green on that row: checked 8673, moved
  4082, worst 3.29171.
- `truncation_positions`: S122's four (phases 1, 9, 15, 23) -> `8/8/3K2k1/p2B2r1/5RP1/8/8/8 b - - 1 69`,
  `8/6bk/1p2p1p1/4p2p/5r2/P6P/2R2BP1/1r1B1K1R w - - 6 38`, `r4k1r/6p1/p1nN3p/5b1n/1P5P/PP4P1/4N3/R4RK1 b - - 0 25` and
  `r1bqkb1r/ppp1pp1p/n5p1/3p4/6P1/P1N2N2/1PPPPPP1/R1BQKB1R w KQkq - 0 6`. These are phases 5, 11, 13 and 23, each at
  2.875, from 16 distinct positions at the maximum, by `S083_truncation_pick.py` on the `--min 2.8` scan.
- The bound case's top clause and the pinned case's each read 2.875 against 2.8, and every pinned row is past 2.0.
- The bound case's `worst > 3.6` -> `worst > 2.8`, and the pinned case's `3.0`/`3.6` -> `2.0`/`2.8`. Each is read on
  the per-row quantity, the clauses S122's landing had replaced.

**Condition 2, plants 9 and 10: red by their own checks.** The plants patch is regenerated: plant 9's hunk moved with
`truncation_bound()` into `tools/tuner_trace.hpp`, and the patch applies with no offset or fuzz. Plant 9 joins the forced
scan's runs.
- Plant 10 (the smooth score +0.03 at F) is red in the bound case on 4 checks: the four pinned rows, one of each mirror
  pair.
- Plant 9 (the old bound for every row) is red by `gap <= truncation_bound` in three places: the forced-cell case
  (2 checks, the golden's row and its mirror), the forced build's bound case (2), and the forced scan (exit 1, 1 corpus
  row past its own bound).
- Plant 0 is green in every run. Every other plant is red by its own check.

**Not touched:** RED 1 stayed as it read until DEC-356 below. Neither `src/` nor `feature_audit` was touched.

### 2026-11-06: DEC-356 implemented, the owner's option A

The pair DEC-356 names is appended to `population()` after the generator's rows. To keep the pick re-derivable, the
generator is now `placements()` (the same loop, seed and order), and `population()` is `placements()` followed by
`factor_gradient_rows`, the pair, named at its site as a DEC-142 golden with DEC-356 and its script.

- `adocs/data/S124_factor_gradient_rows.cpp`: the options file's scratch program promoted, in `S101_gradient_rows.cpp`'s
  form. The rule is in its header, as written before it first ran, and so is its build line. Its base is `placements()`
  and its candidates `placements(80)`. It exits 1 unless the pick is `factor_gradient_rows` and `population()` is the
  generator followed by them.
- Run, it reproduces the options file's output line for line: base 5715 rows, 3.4757e-6 at 726; the pick after 157
  eligible pairs (candidate 233 of 11339), |g| x65; the case with 5717 rows at 6.27485e-7 at 739. It ends "reproduces
  the landed pair: yes", exit 0.
- Its check, planted with the pair's rows swapped in a scratch header, reads NO and exits 1.
- The readers of `population()`:
  - the factor case reads **6.27485e-7 at 739** over 5717 rows, green (RED 1 closed);
  - the walk's two S124 cases read 179059 -> 179079 assertions;
  - the forced-cell case reads checked 8673 -> 8675 and moved 4082 -> 4084, its worsts 3.29171 and 2.88277 unchanged.
  No other golden script reads `population()`.
- The plants on the final tree (`.tuning/s124/plants_dec356`): every plant is red by its own check and plant 0 is green
  in every run. Plants 5, 7 and 8 are now red alone on their own cases, where RED 1's failure used to sit beside them.

### Gates, both rulings in

- Both builds: no warning; `ctest -L fast -j10` reads **59 of 59** in `build/` and in `build-tune/`, with
  `CLANG_FORMAT_MAJOR=22`.
- `chesso bench` reads 4707943 in both. No `src/` change.
- `clang-format.sh --check` is clean, and `tools/plan_prose_check.py` exits 0 in all five modes.
- `DEV_MANUAL.md` takes three things:
  - the golden rows for `cell_truncation_positions`, `truncation_positions`, the bound case and the new pair;
  - the truncation scan's per-row paragraph;
  - the factor case's DEC-356 reading.
- `MANUAL.md` was read: it says nothing about the truncation bound, the scan or the tuner's fixtures, so it does not
  change.

**Beyond the task, not fixed:**
- `adocs/data/S136_screen.py` (S136, in `plan_todo/`) reads `truncation_scan`'s first column. Since the fast check's
  finding 2 that column is |smooth - exact - C|, on the 1/24 lattice its tempo arithmetic assumes wherever stage two's
  clamp does not bind (until then `raw - |C|`, which is not, the claim this note first made). Its rules were written
  before S122's curve and should be re-read when S136 starts.
  - *The coordinator, 2026-11-06:* S136 is in `plan_done/` (tempo's H0, 2026-10-28), not `plan_todo/`. Its screen is a
    tool of a closed step, read at its own tree in DEC-347's form, so nothing is re-read; a later tempo step re-reads it.
- `adocs/data/S083_truncation_pick.py` (its docstring) and `adocs/data/S124_phase1_plants.sh` are touched and are not in
  the header's `touches:`; the header is the coordinator's.
  - *The coordinator, 2026-11-06:* `S083_truncation_pick.py` is added to `touches:`. `S124_phase1_plants.sh` is this
    step's own data file, which the header does not list.

### 2026-11-06: phase 1 lands, the coordinator

DEC-355 and DEC-356 hold as read above. The staged tree (`7c02c575` on `bcc41f3`, diff sha256 `24eb9284...`,
`.tuning/coord/S124/S124_phase1_dec355.diff`) is applied to HEAD with `git apply --3way --index`; `adocs/data/README.md`
merged with S332's rows kept. `specs.md` takes the draft wording above, its counts read on S122's H1 (1190 fitted, 1143
shipped; the draft's 1095 predates that H1). Phase 1 lands at the identity, `No functional change`, bench 4707943.
Phase 2 next: `feature_audit`'s local rank first (above), then the screen at K refit (DEC-352).

### 2026-11-06: the fast check's three findings

The coordinator's fast check over the DEC-355 and DEC-356 delta found the arithmetic exact and nothing weakened. It
raised three findings, and all three are fixed here, staged.

1. **Ulp rows.** A row exactly at 69/24 passes 2.875 by an ulp: four of the forced scan's five hits were such rows.
   So "only a row whose cell is off F can pass" and "one hit" were false. After a refit the rule could pick an ulp row,
   the precondition would then pass by about 1e-16, and plant 9 would go blind under its 1e-9 slack.
2. **The abs form is a lower bound only.** `curve_residual()` returned |C|, so `raw - |C|` is the taperings' loss
   only where the loss and C share a sign. Elsewhere it is less, and the claims "on the 1/24 lattice" and "what the
   taperings lost" were false; the bound carried 2|C| of unused slack on those rows.
3. **A stale comment.** The factor case's comment in `tests/test_tuner_gradient.cpp` still read 3.0e-7 and did not
   name DEC-356's pair.

**The signed form, proved before adoption** (a scratch probe over S083's 6226944 rows, C computed from the side
entries apart from `tuner_trace`'s, read against the taperings' bound alone; `adocs/data/S124_rebase_goldens.txt`):
- At the shipped constants and at the forced cells, 0 rows are past the bound and the worst sits exactly on it.
- Stage two's clamp binds on 9539 rows, and none of them is past: the worst reads 1.9598, 0.915 under its bound.
- At F every row off the 1/24 lattice is a row where the clamp binds: 9467 at the shipped constants, 9098 at the
  forced cells, and none elsewhere.
- At the forced cells exactly one row passes 69/24 + 1e-6: the cell golden's, at 2.906576.

The arithmetic for the clamp: the clamped sum's two sides differ by t + C, the two taperings' losses and the curve's
share. Where both sides bind, the reading is |t_pos - C|. Where one binds, the clamp's step is an integer between 0 and
t + C, so the reading less t_pos lies between -C and t. Neither reaches past 23/24 + max(46/24, |C|) = 69/24.

**The two pick rules, amended again before either script ran** (2026-11-06, the fast check's findings 1 and 2; each
also at its golden's site and, for `truncation_positions`, in `adocs/data/S083_truncation_pick.py`'s docstring):

- **`cell_truncation_positions`.** The scan reads each row as |smooth - exact - C|, C the curve's signed residual, and
  prints a row only where that passes `--min` by more than 1e-6. So a row exactly at 69/24 is not printed. The rule:
  - `truncation_scan --data <corpus> --min 2.875` on the `-DS124_FORCED` build prints only rows whose cell is off F,
    since every row at F is bounded by 69/24;
  - the golden is the hit with the largest reading, ties to the scan's first, and the cases add its mirror;
  - with no hit there is no golden, and the forced-cell precondition, read past 2.875 + 1e-6, is red.
- **`truncation_positions`.** The scan's first column is |smooth - exact - C|:
  - wherever stage two's clamp does not bind, exactly what the three taperings lost, on the 1/24 lattice with its
    maximum 69/24;
  - where the clamp binds, bounded by the same and off the lattice.

  `S083_truncation_pick.py` keeps the hits at the scan's largest reading, each FEN once, as S083's rule wrote it. Its
  code is unchanged, and so is the command: `truncation_scan --data <corpus> --min 2.8` on `build/`, then the script
  on its stdout.

**What changed, and what it read** (every line with its command in `adocs/data/S124_rebase_goldens.txt`, its section
"The fast check's three findings"):
- `curve_residual()` returns C with its sign. The new `taperings_loss()` reads |smooth - exact - C|, and
  `truncation_bound()` is now the taperings' bound alone. `LATTICE_MARGIN` = 1e-6 is shared: the scan's `--min` and
  past-2.0 counts and the forced-cell precondition (`worst_scaled > plain_bound + LATTICE_MARGIN`) use it. The test's
  `past_curve()` became `taperings_loss()`, and every comment, `DEV_MANUAL.md` line, docstring and note that said "on
  the 1/24 lattice" or "what the taperings lost" now says it of the signed reading, wherever the clamp does not bind.
- `cell_truncation_positions` stands: the forced scan's only hit, `1k2r3/1pp5/p7/5q2/3Q4/2N3P1/5P2/3R2K1 w`, at
  2.906576. That is 0.0316 past 2.875 and 0.0098 under its own bound, and the precondition reads 2.90658 against
  2.875 + 1e-6.
- `truncation_positions` -> `5k2/pp3p2/5P2/7p/P6P/3Bb1P1/2PrN3/4K3 b - - 0 32`,
  `8/6bk/1p2p1p1/4p2p/5r2/P6P/2R2BP1/1r1B1K1R w - - 6 38`, `2r4k/4np1p/3q1n2/pB1p1P2/P2P4/5Q2/6PP/R4RK1 b - - 0 25` and
  `r1b2rk1/ppp1ppbp/2nq2p1/8/N1B1P3/5N2/PPP2PPP/R1BQ1RK1 w - - 0 10`, phases 5, 11, 17 and 23, each at 2.875.
  - The shipped scan reads 105 past 2.8, 28 distinct positions at the maximum, and 0 rows past their own bound.
  - The pick of earlier that day, phases 5, 11, 13 and 23, still reads 2.875 each, but the rule now finds a phase 17
    row and takes the scan's first row nearest each target.
- The bound case's and the pinned case's top clauses read 2.875 against 2.8.
- Plants 9 and 10 are red by their own checks again, every other plant is red by its own, and plant 0 is green. The
  plants patch is regenerated; only its hunk headers moved.
- Finding 3: the factor case's comment now names DEC-356's pair and reads 6.27485e-7 at 739 over 5717 rows, x1.59
  under 1e-6. `S124_factor_gradient_rows` still reproduces the pair.
- Gates: both builds 59 of 59 with no warning, bench 4707943 in both, the format check clean, and `plan_prose_check.py`
  exits 0 in all five modes.

## 2026-11-06: phase 2 starts, the coordinator

Worktree `../chesso-s124p2`, branch `s124p2`, at `0bb182d`. Phase 2a, one Opus 5.5 subagent: `feature_audit`'s local
rank at the shipped point and the identity rule restated; the draft's corpus figures re-read on S122's regenerated
corpus; `S124_screen.sh` with the pre-registration as its header; P0's conversion test. No fit, SPSA or match is
started by the agent; the coordinator runs P0 and the parts. Mop-up's SPSA instrument waits for P0's reading (if head
converts every start, P1 is not run).

## 2026-11-06: phase 2a

One Opus 5.5 subagent, coordinated; worktree `../chesso-s124p2`, branch `s124p2` at `a4ef975`, the diff staged and not
committed. Nothing fitted, played or timed by the agent: the corpus scans, the audit, the tablebase labelling and a smoke
of the conversion script are readings; every fit, P0 and the SPRT are the coordinator's, from `adocs/data/S124_screen.sh`.

### Amended 2026-11-06, before the number was read: the identity rule for a local rank

Written before `feature_audit` first computed a rank on S122's regenerated corpus at the shipped constants. The draft's
rule ("Pre-registered: the screen, a draft", its first item) read the design at S122's curve's seed: rank 1118 of 1190 on
S083's corpus, nullity 72, the 34 zero columns being the 32 dead pawn squares and the curve constant's two, and 38
dependencies by construction, S122's 37 (S134's 7, S121's 8, the curve's 22 duplicates of linear cells) and the corner
pair. At the shipped constants each king has its own x, so the audit now reads the design linearised there (below,
"feature_audit's local form"): the curve's 24 columns are each side's slope at its own x times its own counts, the
constant's columns are no longer zero and the other 22 no longer duplicate a linear cell. So the rule is restated for
that local rank, and the expected figures follow from the design's construction alone:

- the trace's identity on every row (0 differ), and the report in its local form;
- the design check and the new linearisation check each under 1e-6;
- the zero columns the 32 dead pawn squares and nothing else;
- the dependencies by construction S134's 7, S121's 8 and the mop-up corner pair, 16, each holding on every row; no
  curve duplicate, and no exact dependency beyond the 16;
- so the rank over the rationals exactly 1190 - 32 - 16 = **1142, nullity 48**;
- under `--free endgame_scale`, the span 48 of at most 48: the 32 zero columns, the 7 held gauges, the 8 mobility
  levels and the corner pair held by the freeze;
- every cell's support line at rows > 0.

Anything else stops the screen for the coordinator before any fit, S122's form. The local rank is the design's at one
point: it says which directions the loss sees there, not that a direction stays seen once a fit moves the curve's x,
which no S124 part frees.

### feature_audit's local form, task 1

- **What it reads.** `tools/audit_design.hpp` (new) holds the design `tools/feature_audit` ranks, moved verbatim from
  `tools/feature_audit.cpp` so a test can read it, and adds the local form: where the curve's sides do not share one x,
  each half's column for input i is `sign (max(x_W, 0) n_W,i - max(x_B, 0) n_B,i)` times the half's taper weight times
  24, at the weights read, the divisor / 2 = 1024 dropped as a factor common to the group's columns; integers wherever
  every side's x is one (`local_form_exact()`), otherwise `not computed`. At a shared x the old form is kept unchanged,
  so the report at the seed reads as before. The rank is the design's local rank at that point.
- **Two checks in the report.** The design check sums the curve's columns at 1/divisor (T is of degree 2 in its
  weights, so its columns dotted with the weights are 24 divisor times its score), and the clamp's skip reads the curve
  inside stage two. A **linearisation check** reads every column of the sampled rows, over its scale (24, 24 F for a cell
  at F, 24 divisor / 2 for the curve), against the smooth score's central difference at h 1e-3, skipping rows within a
  centipawn of the clamp or with a side's x at 0; `tuner_trace::smooth_t` gains `stage_two`, the sum before the clamp,
  for that skip. `X'X` is now summed modulo 2^64 beside each diagonal in 128 bits and refused past 2^63: the curve's
  columns reach the 10^6s (largest diagonal 2.6e14 on the corpus, under 9.2e18), and by Cauchy-Schwarz a diagonal under
  2^63 bounds every partial sum, so each entry is read back exactly.
- **The test**, `tests/test_audit_design.cpp` (new, fast, the trace build; 0.3 s), over the curated list both ways
  round, the JSON suites and S124's population. (1) At the shipped weights the local form is the smooth score's
  derivative: 8048 rows, 432310 columns compared, 62802 of them the curve's, 6471 rows with both kings' x positive and
  apart; worst 5.68e-10 against 1e-6; the scales written in the test from the definitions, the difference its own code.
  (2) At the curve's seed (45 in both halves, every other input 0), the old form defined: the local form is the shared
  form times 45 column for column, 0 mismatches over 56270 curve entries; the rank over the curve's 24 columns and the
  22 linear cells they duplicate reads 22 in both forms (the test's own Gauss-Jordan); at the shipped weights 46.
- **Red on each plant** (`adocs/data/S124_phase2_plants.sh`, `.patch`, the tally in `adocs/data/S124_phase2_plants.txt`;
  `feature_audit` over the corpus's first 300000 rows):

  | plant | derivative case | seed case | design check | linearisation check | rank |
  |---|---|---|---|---|---|
  | 0 none | green, 5.68e-10 | green | 1.14e-12 | 1.56e-10 | 1142 |
  | 1 x for max(x, 0) | red, 1.05 | green | 132 | 1.27 | 1140 |
  | 2 Black's side at White's x | red, 2.54 | green | 207 | 4.05 | 1140 |
  | 3 the endgame half at the middlegame's x | red, 5.57 | green | 65.6 | 5.06 | 1142 |
  | 4 the slope squared | red, 2478 | red, mismatches | 510 | 2.82e3 | 1142 |

  Plants 1 to 3 agree with the old form at the seed, where both kings share x and it is positive, so only the shipped
  point sees them; plant 4 breaks the seed's proportionality too. The rank alone moved under two plants of four: it is
  no guard of the linearisation, the checks are.
- **Read on S122's regenerated corpus** (`adocs/data/S124_phase2_preconditions.txt`, section 1): rank exactly **1142 of
  1190, nullity 48**, the rule's figures written before the run: the 32 dead pawn columns, S134's 7, S121's 8 and the
  corner pair, 16 by construction each holding, 0 further dependencies, no curve duplicate; the span 48 of 48 under
  `--free endgame_scale`; design check 9.09e-13, linearisation check 1.56e-10 over 203125 rows; every cell's column
  non-zero. `S124_screen.py identity-check` passes it and refuses HEAD's report, whose identity read `not computed`.

### The draft's corpus figures re-read, task 2

Every figure, with its command, in `adocs/data/S124_phase2_preconditions.txt`. Amended 2026-11-06, before any fit, where
the draft's void-corpus figures moved:

- **Supports.** The thirteen cells on 1131 to 37360 games. **OCB_PURE P<=2 on 2438 games** (draft: 1047 void, 905
  S083): over the 1000, so F1 does not stop. **OCB_PURE P>=5 on 1131** (840 void, 798 S083): over the 1000, so the
  draft's F3 tie, `endgame_scale 11 10` "unless that cell's support reads 1000 games or more", does not bind and F3 fits
  the cell free. The rule is the draft's; its outcome moved because S331's datagen plays on past a two-fold and the games
  run longer.
- **Mop-up's domain**: 30812 rows in 4970 games (draft: 9742 in 2087), the engine's count and the piece counts' agreeing;
  KRvK 22522 rows in 4331 games, KBNvK 6546 in 389, KBBvK 1306 in 129, KRBvK 251, KRNvK 178, KQvK 4 (the |score| < 1000
  filter). The corner pair on 6205 rows, 389 games (draft: 1954 rows, 212 games).
- **The guard's rows**: 292936 of five men or fewer in 29986 games; at each row's own clock WON 46052, LOST 35108, DRAWN
  197583, SPOILED 13675 (White relative), EDGE 518 left out, none unprobed. By cell: F1's 38157, 72749 and 10959
  (OCB_PURE P<=2's P=0 and P=1 rows); F2's 28593, 81983, 9960, 3511, 3996, 0, 0; F3's none.
- **K at the identity: 1.2171** at the landed tree (the record's 1.2302 is `7fe9f89`'s, S122 at its seed), read by
  `adocs/data/S124_k_refit.cpp`, the tuner's `fit_k()` at the shipped constants; no tuner was run. The screen's `k` stage
  reads the tuner's own beside it.
- **P0's starts** from the raw root pool's training games: KRvK 7515 games with a root row (4121 won and distinct at a
  zeroed clock), KQvK 3869 (3525), KRBvK 1375 (1354), KRNvK 1175 (1156), KBNvK 407 (384), KBBvK 130 (126): 200 of each
  and KBBvK's 126, 1126 starts.

### The screen, `adocs/data/S124_screen.sh`, task 3

Stages `locate`, `tools`, `identity`, `k`, `guard`, `p0`, `part F1` to `F3`, `read`, `all`, `smoke`, each ending
`S124-<STAGE>-DONE` or `-FAILED`; helpers `adocs/data/S124_screen.py`. Its header is the pre-registration, every figure
from task 2. The tuner's groups `endgame_scale.f1`, `.f2`, `.f3` exist (phase 1); nothing was added to
`tools/tuner_groups.hpp`. **Amended 2026-11-06, before any fit, where the script departs from or makes exact the draft:**

1. **K, DEC-352** (the draft predates it): on each sample, round r fits the part at K_(r-1) from the landed constants and
   K_r is K refit at that fit's emitted vector by `S124_k_refit`; decided when K_r is within 1e-4 of K_(r-1), at most six
   rounds, else K-STOP. K_0 is the tuner's zero-epoch K at the identity, and `k` refuses unless `S124_k_refit` agrees
   with it within 1e-4 on every sample. A fit is read at its own decided K: the landed tree at K_0 (round 1's `start:`),
   an earlier survivor at its decided K, the part at its; round 1's d, every side at K_0, is printed beside and decides
   nothing.
2. **The tuner is build/'s**, not build-tune's: no part moves the margin, so the shipped 275 is every fit's.
3. **The guard's statistic**: "1.645 whole-game errors" is the paired rise of the tablebase-labelled loss, part less
   predecessor, over 1.645 of its error by game (the jackknife over games, `S122_screen.py side-read`'s), each vector at
   its decided K through `tools/margin_census`'s integer score. The guard reads every part; F3's own cells move no guard
   row, so F3 alone is screened on the loss, and earlier survivors refit with it are guarded.
4. **No escalation**: DEC-345 (2)'s re-run at 80000 was the curve's; these parts are linear in f with the old constants
   frozen, and a fit stopping on its 20000 cap is printed, a reading.
5. **P0's start rule made exact**: a game's first root row in the class; the WDL filter at the zeroed clock before the
   200 are taken; one start a position; one seeded shuffle a class, seed 20261106; `--skip 200` the next 200 for P1. P0
   decides no part and stops nothing: `P0-CONVERTS-EVERY-START` records mop-up zero, `P0-FAILS-TO-CONVERT` sends P1's
   instrument to the coordinator.
6. **Paired against the predecessor**: the draft's "each paired against the landed tree" is read in DEC-326 (3)'s and
   S122's form, the brief's: a part against the landed tree plus the survivors so far, which for F1, and for any part
   with no survivor before it, is the landed tree itself; a later part's fit frees the earlier survivors' cells again
   and is read against their decided fit set.
7. **Machine hours re-estimated** in the header: a part 2 to 3 h at three to four rounds, 6 to 9 h for the three,
   about 30 h a part at the worst; DEC-155's night.

8. **Amended 2026-11-06, DEC-357, before any fit and before the change is made: the guard reads both vectors at one
   K.** Amendment 3 read each vector at its own decided K, and K alone moves the guard's loss: the landed vector read
   at K 1.2171 and at 1.2671 differs by +0.0023, and at 1.3578 by +0.0063, each a refusal, so a part changing nothing
   but K is refused (the smoke refused F3's refit) and a falling K would blind the guard. Now the part's decided full
   fit and its predecessor (the landed tree, or the last survivor's decided full fit) are both read at the part's
   decided full-corpus K, DEC-352's reading K, and the guard refuses on that reading alone: a rise of the
   tablebase-labelled loss past 1.645 of its error by game. The same comparison with both at K_0, the identity's K, is
   printed beside it and decides nothing.
9. **Amended 2026-11-06, the fast check's finding 5: a cell under 1000 games other than the two the draft names stops.**
   The draft named OCB_PURE P<=2's stop and P>=5's tie; `S124_screen.py ties` also stops on any other cell under 1000
   games, a case no tie is pre-registered for, DEC-326 (5)'s rule having no supported neighbour named for it. Recorded
   here as the rule; it does not bind on this corpus, whose smallest cell stands on 1131 games.

**The smoke** (`S124_screen.sh smoke`, 40000 rows and a quarter of each view, 300 epochs, two starts a class): every stage
ran end to end on the working tree, the stamp `a4ef975-dirty`. The tuner's and `S124_k_refit`'s K agreed to the fourth
place on all six samples; K iterated two to four rounds a sample and converged everywhere; the identity and support rules
printed and did not bind on a slice (P<=2 on 14 games); F3's tie applied (P>=5 on 6 games, cells 10 and 11 fitted
equal); the guard passed F1 and F2 and refused F3's refit. A smoke, not a reading.

### P0's conversion script, task 4

`adocs/data/S124_p0.py` (`S124_conversion.py` is the research pass's game classification and is not touched):
`select`, `play`, `read`, `mcnemar`, the rules in its docstring and the screen's header. One record a start, `id class
game ply fen wdl dtz converted plies end moves`, `id` `class:game` the key P1's McNemar pairs by. Smoke only, twice: 12
starts, two a class, in 3 s at 100000 nodes; the records replay legally to their final positions. **The coordinator's
run**, about 5 to 10 min: `adocs/data/S124_screen.sh p0` (after `locate` and `tools`), or alone:

    ~/.venv/chess/bin/python adocs/data/S124_p0.py select --pool .tuning/s122/corpus/pool.tsv.root \
        --heldout .tuning/s122/prepared/pool.tsv.qs.validation --out OUT/starts.tsv
    ~/.venv/chess/bin/python adocs/data/S124_p0.py play --starts OUT/starts.tsv --engine build/src/chesso \
        --out OUT/records.tsv --nodes 100000 --workers 12
    ~/.venv/chess/bin/python adocs/data/S124_p0.py read OUT/records.tsv

### Mop-up's SPSA instrument: options, not built, task 5

Decided only if P0 reads a start head fails to convert. Whichever is built, the driver is new: `tools/spsa_driver.py`
plays paired mini-matches, and P1's objective is plies to mate over a batch of starts, the bound for a failure; its
`schedule()` and Rademacher step can be imported. The corner is one parameter (2 mg + 22 eg), five free.

- **(a) Tune-build UCI options for the six weights.** `mopup_mg` and `mopup_eg` read from settable variables under
  `CHESSO_TUNE`, `src/search_params.hpp`'s X-list form, `mopup_live` a runtime flag there; six options on the tune
  build's UCI surface, so `test_uci_surface`'s golden, `MANUAL.md` and `specs.md` move first (SURFACE), and DEC-118's
  class of divergence grows. Cost: one agent task under `src/` and the tune build's checks; at run time a point is a
  `setoption`, the draft's 3 h. Risk: the release build must read INV-6 identical (constexpr there; bench, objdiff),
  and the tune build pays the domain test at every stage-one call. Buys an instrument a later evaluation SPSA (S127)
  could reuse.
- **(b) A driver that rebuilds per point.** A scratch worktree, the six constants written into `src/evaluation.cpp`,
  `chesso` rebuilt (evaluation.cpp and the link under ccache, about 30 to 60 s at -j12, unmeasured), the starts played.
  No surface change and nothing under `src/` on the landed tree: S124's data files only. Cost: two builds an iteration,
  about 200 to 400 over 100 to 200 iterations, 2 to 6 h of builds beside the games, inferred; the stage-one bound's
  `static_assert` refuses a point past mop-up's reach at build time.
- **(c) The tuner on conversion-labelled rows**, P0's self-play positions labelled by whether their start converted:
  minutes and no instrument. But DEC-350 (4) rules SPSA; at |E1| w about 600 the sigmoid sits past 0.95 at K 1.2171, so
  the loss barely sees where the lone king stands whatever the label (the research pass's inference); a label "converted
  within the bound" is the engine's own outcome and not a game's result under the laws, a decision amending DEC-350 (4);
  and a Syzygy DTZ target is a tool's number, the owner's (the research pass's question 5 (b)).
- **Recommended (b)**: it changes nothing the engine ships or exposes, it is S124's alone, and its cost is machine hours
  a night holds. (a) is worth its surface change once a second evaluation term wants SPSA, as its own step.

### Gates, phase 2a

- Both builds without a warning; `ctest -L fast -j10` **60 of 60** in `build/` and in `build-tune/`, `test_audit_design`
  the new entry (0.5 s), with `CLANG_FORMAT_MAJOR=22`. `chesso bench` 4707943 in both: no `src/` change.
- `CLANG_FORMAT_MAJOR=22 ./clang-format.sh --check` clean; `tools/plan_prose_check.py` exits 0 in all five modes.
- Tier 2 (DEC-141) does not bind: no `make_move`, `unmake_move`, generator or search change, no pruning rule.
- `feature_audit` re-read on the corpus with the final, formatted binary: its output identical line for line to the
  reading above.
- `DEV_MANUAL.md`: the identity report's local form, the linearisation check, the Gram's exact summation, and the
  phase 2a reading; the stale "a trace carrying per-side entries is not ranked at all" (stale since S122's shared form)
  replaced. `MANUAL.md` read and unchanged: no option, command or engine output moves. `specs.md`: nothing proposed, the
  engine's behaviour does not move. `adocs/data/README.md` gains the nine new data files.

### Findings beyond phase 2a, not fixed

- **The record's K 1.2302 is not the landed tree's**: `.tuning/s122/prepared/k.txt` was read at `7fe9f89`, before S122's
  fit; at `a4ef975` K at the identity is 1.2171. The screen reads its own.
- **P0's two smokes failed to convert 3 of 12 and 5 of 12 starts**, every failure a fifty-move end at the bound, KBNvK's
  four starts among them: two draws of two starts a class, not a reading, but they make task 5's decision likely.
- KQvK stands on 4 rows of the training corpus, the |score| < 1000 filter dropping it: mop-up's corpus support is
  KRvK's and KBNvK's. P0 reads the raw root pool, where KQvK has 3525 starts.

### 2026-11-06: the fast check's findings on phase 2a

The coordinator's fast check found one blocker, ruled as DEC-357, and five low findings. All six are fixed, staged.

1. **The guard read each vector at its own K** (blocker, DEC-357; amendment 8 above, written before the change). Now
   `part` reads the part's decided full fit and its predecessor at the part's decided K, refuses on that reading alone,
   and prints the same comparison at K_0 for both beside it, `beside, deciding nothing: ...`, which carries no verdict.
   A new stage, `guard-probe`, which the smoke runs after F3, shows it on F3's predecessor at F3's K:
   - an inert probe, the predecessor with F3's own factors (cells no row of five men or fewer can stand in), moves the
     guard's loss by exactly 0 and passes;
   - a planted probe, every factor at 4 F = 512, moves it +0.0956 +/- 0.0101 by game and is refused.

   The smoke's F3 refit is still refused at the common K, +0.0000167 +/- 0.0000078. That is a reading and not K: the
   refit frees F1's and F2's cells again, and those cells move guard rows. F1 and F2 pass at their own K.
2. **A failed `S124_cell_check` was taken as done.** The census now writes a temporary file, keeps it only when it ends
   `S124-CELLS-OK`, and removes it on a failure.
3. **A failed `chesso bench` was stamped anyway.** `tools` now refuses unless the bench exits 0 and prints a node count,
   and writes no stamp otherwise.
4. **Only `src/` and `tools/` were held at HEAD.** The clean-at-HEAD check now covers every file the screen builds or
   runs:
   - `src/`, `tools/` and `tests/`, which holds the header `S124_cell_check.cpp` includes;
   - `S124_screen.sh`, `S124_screen.py`, `S135_screen.py` (imported), `S124_guard.py`, `S124_p0.py`,
     `S124_k_refit.cpp` and `S124_cell_check.cpp`.

   The Python helpers and `tools/corpus_split.py` run from copies frozen with their sha256 in `OUT/bin`, each checked
   at every stage.
5. **Any other cell under 1000 games stopping** was in no amendment. It is recorded as amendment 9 above; it does not
   bind here.
6. **The design check assumed one clamped group.** `audit_design::local_form_refusal()` now names a model with more than
   one group, or a group outside the clamp, and `feature_audit` prints `not computed` for it rather than misreading.
   `test_audit_design`'s third case checks the engine's model is accepted and both other forms are refused; it reads
   red on plant 5, the refusal disabled, and nowhere else.

**Re-run on the final tree:**
- `ctest -L fast` reads 60 of 60 in both builds, and bench reads 4707943 in both.
- The format check is clean, and all five prose modes exit 0.
- The plants script reads plant 0 green, plants 1 to 4 red as before, and plant 5 red in the refusal case alone
  (`adocs/data/S124_phase2_plants.txt`).
- The smoke runs end to end, the guard probes included.
- `feature_audit` on the corpus reads identically: rank 1142 of 1190, nullity 48.

## 2026-11-06: P1's instrument, option (b)

One Opus 5.5 subagent, coordinated; worktree `../chesso-s124spsa`, branch `s124p1spsa` at `8cc9a38`, the diff staged
and not committed. The coordinator chose option (b) (above, "Mop-up's SPSA instrument: options, not built, task 5"): a
driver that rebuilds per point, `adocs/data/S124_p1.py`. Nothing under `src/` changes and no UCI surface moves. P1 runs
because P0 read head failing 272 of 1126 starts (the screen's reading, 2026-11-06: 854 converted, 0.758; KBNvK 21 of
200, 171 of them by the fifty-move rule). Built and smoked only: no iteration was played on the registered batch and no
fresh-starts test was run on the full set. Both are the coordinator's, after the screen ends.

### The instrument

- **Scratch copies.** `setup` exports HEAD's `CMakeLists.txt`, `cmake/`, `src/`, `tests/` and `tools/` four times
  under `OUT/scratch/` with `git archive HEAD`: head, plus, minus and final. It configures each copy Release with
  ccache. `GIT_CEILING_DIRECTORIES` keeps the build stamp from reading the enclosing checkout, so `id name` reads
  `unknown`. A point is written as the two `mopup_mg` and `mopup_eg` lines of the copy's `src/evaluation.cpp`, each
  matched exactly once, and read back. Only `chesso` is rebuilt: `evaluation.cpp` and the link.
- **Setup's three checks**, before any game:
  - the head copy at the landed constants benches what `build/` benches;
  - ROOM is read by the compiler: `stage_one_bound` through a diagnostic, then held to the `static_assert` itself, so
    a half reaching exactly ROOM compiles and one reaching ROOM + 1 fires it;
  - **the build evaluates what was written**: `adocs/data/S124_engine_eval.cpp`, built against each copy's own
    `libchesso_engine.a`, reads `evaluate()` at a check vector and at head on every training start and four rows
    outside the domain. The difference is held to the file's own count of the three features times the vector,
    tapered: within 2 in the domain (two truncations) and exactly 0 outside. The counts are computed in Python from
    src/evaluation.hpp's definitions, not read from the engine.
- **The run**, `tools/spsa_driver.py`'s `Config`, `schedule()` and `Param.uci_value` imported from a copy frozen at
  setup, its form of the step.
  - Per iteration: the Rademacher draw; both points clamped, rounded and held under ROOM; written and built in
    parallel; the batch played by both builds through `S124_p0.play_one`, 12 games at a time.
  - y is the batch's mean of score(theta-) - score(theta+), and theta steps by r(k) c_i(k) y delta_i, held to its box.
  - Each iteration's records go to `OUT/run/iters/`, with both vectors and both binaries' sha256, and a row goes to
    `trajectory.tsv`. The checkpoint holds theta, k and the generator; `--resume` replays nothing and redraws the
    same deltas and batches. A run that failed inside iteration 0 has a `run.json` and no checkpoint, and `--resume`
    restarts it at 0 (the fast check's finding 2, below).
  - A digest of the config, the tree, the starts, ROOM, the frozen helpers and the script refuses a resume under any
    of them changed. Setup refuses a script that differs from HEAD's, except in the smoke.
- **The test.** `S124_p0.py select` with the training starts' own pool, held-out view and seed, `--skip 200`. Its pool
  and view sha256 are held to P0's, and the fresh starts are held disjoint from P0's 1126 by id and by position. Head
  and the candidate both play the fresh starts and KBBvK's 126 training starts. The verdict is DEC-358's exact
  tests (below), with `S124_p0.py mcnemar`'s reading printed beside, deciding nothing. It prints `S124-P1-KEPT` or
  `-NOT-KEPT`, then `S124-P1-TEST-DONE`. `rule-check` holds the rule on synthetic paired records.
- **`all`** runs setup, run (resumed if a `run.json` exists) and test, and ends `S124-P1-DONE` or `S124-P1-FAILED`.
  Every exception lands on the marker.

### Pre-registered, the script's header; amended from the draft before any iteration

The header carries every number. Where it departs from or makes exact the draft's P1 line ("Pre-registered: the
screen, a draft"):

1. **The corner's middlegame half is frozen** at its landed 0, the draft's "tied or frozen" read as the freeze, the
   form `tools/feature_audit` holds the same direction by. The endgame half carries 2 mg + 22 eg. Five free:
   centre and kings in both halves, the corner's endgame half.
2. **A failure scores 200 plies, twice the bound**, not the draft's "the bound for a failure". At the bound a failure
   scores what a mate on the last ply scores. Turning one failure into a mate at ply 80 then gains 20 plies, about
   what one start's mate length moves between theta+ and theta-: 20.2 on average over the smoke's 25 pairs both
   builds converted, at the smoke's larger perturbations. At 200 it gains 120, so the objective ranks conversion
   first, the order the kept rule reads.
3. **The batch**: 40 of each of the five classes and 21 of KBBvK, 221 of P0's 1126 an iteration. Each class has its
   own seeded shuffle a cycle, so every start is played once every 5 iterations (KBBvK every 6). K = 150, fixed: no
   early stop, the candidate theta after the 150th update. 442 games an iteration, 66300 in all.
4. **c and a scaled to the taper.** A middlegame weight reaches the domain's score at phase / 24, the phases being 2
   to 4 (mean 2.71), so c_end is 32 for the middlegame halves and 4 for the endgame halves. In Spall's form a_i =
   2 r_end c_end,i^2 (K + A)^alpha, so each axis moves the score alike. Spall's c is 6.635 and 53.08; a is 8.649 and
   553.6; A is 15; alpha 0.602, gamma 0.101.
5. **r_end = 0.0125, read on a synthetic objective.** The first calibration, 0.025, was sized from a guessed first
   gradient. It diverged on the smoke's synthetic quadratic at ten times the guessed steepness. The rule became "no
   divergence from a quarter to ten times it, at a per-start noise of 50 or 150 plies", and 0.0125 meets it. Of the
   seed's excess, 0.0125 leaves 28 to 30 % at a quarter, 2 to 3 % at one and 0 to 1 % at four and ten; 0.025 left 11
   to 26 %, 0 to 4 % and 0 to 2 %, then 609 to 1054 % at ten. The steepness is a guess, so the grid calibrates
   nothing beyond it.
6. **The integers.** A point is clamped to its box (middlegame [-256, 256], endgame [-64, 192]) and rounded half to
   even, as `spsa_driver` rounds. The frozen slot keeps its landed value. A half reaching past ROOM = 32767 -
   `stage_one_bound` (27929 at `8cc9a38`, ROOM 4838) is scaled toward zero, w to trunc(w ROOM / reach), and flagged.
   The boxes reach 4608 and 4800, so at this tree the clamp is a guard and binds nowhere.
7. **The fresh starts**: KRvK, KQvK, KRBvK, KRNvK 200 each and **KBNvK 184**, not 200 (384 won and distinct, 200 taken
   by P0), and **KBBvK none**. McNemar's z and the per-class rule read the five classes present. KBBvK is read on its
   126 training starts, head and candidate both played there. In sample, it can only refuse: the candidate is not
   kept if it converts fewer of them, and converting more helps nothing. *The rule is superseded by DEC-358, below.*
8. **The start**: the landed zeros, read from the tree; setup refuses any other start. No other engine's or page's
   number (DEC-105).

### Amended 2026-11-06, DEC-358, before iteration 0: the kept rule's exact tests

The fast check found that the kept rule compared raw per-class counts. Self-play is deterministic, so a class the
candidate does not touch still moves by chaos and falls below head's count about 40 % of the time. A candidate that
fixes KBNvK would mostly read NOT-KEPT on that alone. The uncorrected asymptotic z also keeps b = 0, c = 3 (z 1.73,
exact p 0.125). DEC-358 rules the replacement, which is in the header and in `test`:

- **Kept iff** the exact one-sided McNemar test over every fresh start reads p < 0.05: the binomial at 1/2 on the
  discordant pairs, the candidate converting more.
- **And no class** reads the exact one-sided test the other way, the candidate converting fewer, at p < 0.05.
- **KBBvK**, in sample on its 126 training starts, is held to the same per-class refusal. It can refuse and never
  helps keep.
- `S124_p0.py mcnemar` is unchanged, and its reading is printed beside, deciding nothing. The screen freezes that
  file, and P1 computes its own verdict.

`rule-check` holds the rule on synthetic paired records at the fresh set's sizes and head's P0 rates. The smoke runs
it, and `--plant raw` puts the raw count comparison back:

| case | DEC-358's rule | the rule replaced |
|---|---|---|
| b = 0, c = 3 in KBNvK | not kept, p 0.125 | kept |
| 120 KBNvK starts gained, one KRBvK start lost by chaos | kept | not kept: fewer in KRBvK |
| as above, and eight KRvK starts lost | not kept: KRvK p 0.0039 | not kept |
| as the second, and six KBBvK training starts lost | not kept: KBBvK p 0.0156 | not kept, on KRBvK |

### Measured, and the wall estimate

- **A point's build**, one `evaluation.cpp` and the link under ccache: 1.9 s alone at load 5, a cache miss. An
  iteration's two, built in parallel under S124's screen, took 2.3 to 3.2 s on a miss and 0.4 s on a hit. A hit is a
  point compiled before, as when a resumed run repeats one.
- **A ply**, in core-seconds:
  - 0.0420 on the idle machine at 12 games: P0, 1126 starts, 59111 plies, 207 s;
  - 0.0361 and 0.0471 in the two full smokes, at 4 games under the screen.
- **An iteration** at head's mix is 442 games and 23104 plies. That is 81 s of games at P0's figure and 91 s at the
  smokes' higher one, so 84 to 94 s with the builds, and 3.5 to 3.9 h for K = 150. The draft guessed 3 h.
- **The test**, about 9 min: the fresh select read the 1.4 GB pool in 71 s, then 2 x 984 fresh starts and 2 x 126
  KBBvK.
- **In all, 3.7 to 4.1 h**, at DEC-155's four-hour line, so where it runs is the coordinator's call. Conversions
  shorten the games as theta improves, so head's mix is the high figure. At worst every game runs to the bound, 4.2
  core-seconds a start, about 6.7 h. A watcher's ceiling: 8 h.
- **Play is deterministic** at `go nodes`: head played six starts twice, and all six move lists were identical. Every
  difference between theta+ and theta- on a start is the parameters', none of it the harness's.

### The smoke and its reds

`S124_p1.py smoke` runs the whole instrument on a slice: 4 training starts a class, 2 a class an iteration, 3
iterations, 2 fresh starts a class, 4 games at a time, under the screen. Output and every plant's red line are in
`adocs/data/S124_p1_smoke.txt`. It ran green in 169 s on the delivered script, checking these in order:

- **setup**: the head copy benches 4707943, as `build/` does. `evaluate()` at the check vector `11,5,0|7,13,19` moved
  within 1.167 of the Python counts' expectation on all 24 domain rows (bound 2), and by exactly 0 on the 4 rows
  outside. ROOM 4838 (`stage_one_bound` 27929): a half reaching 4838 compiles and one reaching 4839 fires the assert.
- **the clamp**: `400,400,0|800,800,800` (reaches 7200 and 20000) came back `268,268,0|193,193,193` (4824 and 4825)
  and compiles.
- **the identity**: the plus copy benches 4637995 at the check vector and 4707943 back at the zeros, head's.
- **the synthetic objective**: the registered schedule and batch take the seed's excess from 29.00 plies to 0.49; the
  same run with the update negated ends at 656.61.
- **the rule check**: DEC-358's four synthetic cases read as written (the amendment above), the replaced rule beside.
- **the run**: a planted failure inside iteration 0, before any checkpoint. `--resume` restarted it at 0 with the same
  draw, and its iteration 0 read what an uninterrupted run reads (y -47.67). It was then stopped after two iterations
  and resumed for the third, the trajectory holding k = 0, 1, 2.
- **determinism**: six of six move lists identical.
- **the test**: 10 fresh starts and KBBvK none, disjoint by id and by position; head, the candidate, the exact tests
  and the KBBvK guard all ran. The smoke's candidate after three noisy iterations read `S124-P1-NOT-KEPT` (p 1): a
  smoke, not a reading.

Each plant (`--plant`, a test hook in the script, its own OUT) turns the smoke red at its own guard:

| plant | break | caught by | red line |
|---|---|---|---|
| `swap` | each array's values written into the other array, read back through the same map | the eval check | worst 159.167 against 2, all 24 domain rows |
| `order` | each array's features written in reverse, read back the same way | the eval check | worst 61.333, 20 rows |
| `room` | ROOM read one too large, 4839 | the room check | 4839 does not compile |
| `noclamp` | the stage-one clamp skipped | the clamp check | reaches 7200 and 20000, does not compile |
| `sign` | the update negated | the synthetic check | 656.61 after the run, 0.49 negated |
| `raw` | the per-class raw count comparison DEC-358 replaced | the rule check | misreads `kbn-gain-chaos` |

The textual read-back cannot see `swap` or `order`, because the plant maps the writer and the reader alike. Only the
engine's own evaluation can, which is the point of the check.

### The coordinator's run

After the screen ends, with this diff committed, from the checkout whose HEAD carries it and with `build/` built at
that HEAD. Setup refuses a script that differs from HEAD's, and a `build/` that benches other than the head copy.
P0's starts are copied into `OUT/bin` at setup, so the screen's directory need not outlive the run.

    mkdir -p .tuning/s124/p1
    nohup setsid -w ~/.venv/chess/bin/python adocs/data/S124_p1.py all --out .tuning/s124/p1 \
        --train-starts /home/max/ws/chesso-s124p2/.tuning/s124/screen/p0/starts.tsv \
        > .tuning/s124/p1.log 2>&1 & echo $!

The watcher has four exits: `S124-P1-DONE`, `S124-P1-FAILED`, the PID gone, and a ceiling of 32400 s (9 h, twice
the high estimate; the fast check's finding 3). After a
failure, `S124_p1.py run --out .tuning/s124/p1 --resume`, then `test`, continues the same run. The verdict is the
line above `S124-P1-TEST-DONE`, `S124-P1-KEPT` or `-NOT-KEPT`. The candidate's two C++ lines are in
`.tuning/s124/p1/final.txt`.

### Gates

- Nothing under `src/` or `tools/` changed. `build/` (Release, ccache) builds without a warning, and `chesso bench`
  reads 4707943.
- `ctest -L fast -j6` in `build/`: 59 of 60 without the override. `test_clang_format_script` failed there because
  `CLANG_FORMAT_MAJOR` was not exported (`.moltke.local.md`, DEC-146), and passes with it set (1.41 s).
  `test_tuner_gradient_plants_threats` passed inside its timeout under the screen's load (44.95 s).
- The format check is clean with `CLANG_FORMAT_MAJOR=22`, and `tools/plan_prose_check.py` exits 0 in all five modes.
- After the fast check's three findings: the smoke and its six plants were re-run as above, `py_compile` passes,
  `ctest -R plan_ -j6` reads 5 of 5, and the format check and the five prose modes are clean again. The diff holds no
  shell file, so there is nothing for `bash -n`.
- Tier 2 (DEC-141) does not bind: no `make_move`, `unmake_move`, generator or search change, and no pruning rule. The
  build-tune gate is not run here: no source either build compiles moved.
- Docs:
  - `DEV_MANUAL.md` gains "An evaluation constant: a rebuild per point" at the end of its SPSA section;
  - `MANUAL.md` was read and is unchanged, since no option, command or engine output moves;
  - `specs.md` is unchanged, since the engine's behaviour does not move;
  - `adocs/data/README.md` gains `S124_p1.py` and `S124_p1_smoke.txt`;
  - `touches:` is not widened: the new files are S124's data files, as phase 2a's are, and `tools/spsa_driver.py` is
    imported, not changed.

### Findings beyond the task, not fixed

- **The fresh KBNvK set is 184 starts**, not the 200 a class the draft's P1 line implies: P0 took 200 of 384. It is
  recorded as amendment 7 above. KBNvK holds most of head's failures (171 of 272), so the test reads it on 184 pairs.
- **Self-play at `go nodes` is deterministic**, six of six in the smoke. So head's own P0 records are reproducible
  from its binary, and a pair's difference is the parameters' alone. It also means a start's outcome can move only
  when theta moves: the per-start noise the synthetic grid assumed is chaos in the parameters, not in the harness.
- **ccache is at its 5 GB cap here** (99.97 %, 1550 cleanups when read). A point is a miss either way, about 2 s, so
  the run does not depend on it; only a resumed iteration's repeat would hit.
- The main checkout moved to `d0cb418` while this was built, through S334's landing and DEC-358's ruling. The staged
  diff applies onto it cleanly (`git apply --check --3way`).

## 2026-11-06: the screen, stopped for a shutdown, the coordinator

The screen ran from `../chesso-s124p2` at `c496403` from 14:44 and was stopped at 18:09 for a shutdown, during F3's
full round 2.
- **P0:** 854 of 1126 converted.
- **F1 kept:** d +0.00368, m 0.0000282, guard -0.0339 +/- 0.0005; cells 46 / 0 / 20.
- **F2 kept:** d +0.001851, m 0.0000209, at K 1.3248; guard -0.00686 +/- 0.00027; fit
  `endgame_scale 45 0 9 29 81 114 86 128 123 19 128 128 128`.
- Readings: `../chesso-s124p2/.tuning/s124/screen/read/`.
- **The resume:** `all` reuses every decided fit and every round with `best:`. F3's round 2 re-runs. The command is in
  `adocs/status.md`'s handover.

## 2026-11-11: the screen's reading, the coordinator

Resumed 2026-11-11 18:45 from `../chesso-s124p2` at `c496403` after the shutdown, governor `powersave` (DEC-195);
`all` read F1 and F2 as decided and re-ran F3 from its full fit's round 2. `S124-ALL-DONE` at 20:44. Readings:
`../chesso-s124p2/.tuning/s124/screen/read/F1.txt`, `F2.txt`, `F3.txt`; they go into `adocs/data/` with the candidate.

| part | cells | d, held out, at K refit | m | quarters | guard, tablebase-labelled loss | outcome |
|---|---|---|---|---|---|---|
| F1 | P=0 d<=0, P=0 d=1, OCB_PURE P<=2 | +0.0036800 | 0.0000282 | +0.003676 to +0.003722 | -0.0339 +/- 0.0005 | kept |
| F2 | P=0 d>=2, P=1 and P=2 all d | +0.0018510 at K 1.3248 | 0.0000209 | +0.001829 to +0.001859 | -0.0068595 +/- 0.0002704 | kept |
| F3 | OCB_PURE P=3-4, OCB_PURE P>=5, OCB_ROOK | +0.0003910 at K 1.3367 | 0.0000126 | +0.000380 to +0.000397 | +0.0000086 +/- 0.0000010 | **dropped: refused by the guard** |

- **The candidate is F1 and F2**: `endgame_scale 45 0 9 29 81 114 86 128 123 19 128 128 128`, the decided fit
  `fits/f1_f2/full`, K 1.3248.
- **F3 is dropped as pre-registered, and what refused it is stated so nobody reads more into it.** F3's own three
  cells move no guard row (no row of five men or fewer). Its fit frees F1's and F2's cells again (amendment 6), and
  four of them moved by one unit of 128: `81 114 86 .. 123` to `80 113 85 .. 122`. That move raises the
  tablebase-labelled loss by 0.0000086, 8.6 of its errors by game and so past the rule's 1.645, and about a
  thousandth of what F2 lowered it by. Amendment 3 wrote this case down before any fit ("earlier survivors refit with
  it are guarded") and the smoke had already shown it, so the rule stands as written and F3's fit
  (`endgame_scale .. 50 77 103`) ships nowhere. Not re-read with F1's and F2's cells frozen: that would be a rule
  chosen after its result.
- **For S126:** F3's three cells read d +0.000391 held out on the games' labels and no tablebase row checks them.
  S126 frees every cell and its own verdict reads them.
- **P1 runs next** (below, "The coordinator's run"): started 2026-11-11 20:50 from `../chesso-s124spsa` at `54c892d`,
  PID 60757, setup green (bench 4707943 both, the eval check's worst 1.667 against 2, ROOM 4838).

## 2026-11-11: P1's reading, the coordinator

`S124_p1.py all` from `../chesso-s124spsa` at `54c892d`, 20:47 to 22:40, 1 h 53 m against the 3.7 to 4.1 h estimated:
conversions shortened the games, about 42 s an iteration from the tenth on. `S124-P1-KEPT`, `S124-P1-DONE`. Log
`../chesso-s124spsa/.tuning/s124/p1.log`; trajectory, both vectors and binaries' sha256 an iteration under
`.tuning/s124/p1/run/`; the test's records under `.tuning/s124/p1/test/`. They go into `adocs/data/` with the candidate.

- **The candidate, theta after the 150th update, clamped and rounded:** `mopup_mg = {96, 149, 0}`,
  `mopup_eg = {15, 13, 6}` (theta 96.39, 149.16 | 14.84, 12.82, 6.25; the corner's middlegame half frozen at 0). The
  ROOM clamp bound nowhere.
- **The kept rule, DEC-358:** over the 984 fresh starts head alone converts 10 and the candidate alone 113, exact
  one-sided p 1.545e-23; no class reads the other way (every p(fewer) 1).

| class | set | starts | head | candidate | head alone | candidate alone |
|---|---|---|---|---|---|---|
| KRvK | fresh | 200 | 157 | 199 | 0 | 42 |
| KQvK | fresh | 200 | 200 | 200 | 0 | 0 |
| KRBvK | fresh | 200 | 191 | 200 | 0 | 9 |
| KRNvK | fresh | 200 | 189 | 200 | 0 | 11 |
| KBNvK | fresh | 184 | 22 | 63 | 10 | 51 |
| KBBvK | in sample | 126 | 102 | 126 | 0 | 24 |
| all fresh | | 984 | 759 | 862 | 10 | 113 |

- The candidate's plies to mate over the converted: 21.6 mean, 20 median, 94 the longest; KBBvK 34.3 against head's
  52.9.
- **KBNvK is still not converted: 63 of 184, 0.342.** Its other ends: the fifty-move rule 107, stalemate 11, threefold
  3. The corner weight ended at 6 with its middlegame half frozen, and K was fixed at 150 with no early stop, so the
  run says nothing about what a longer one or a freed half would reach. A lead, not built: its own step if taken,
  or S129's tables, which answer the ending exactly.
- **Iteration 0 is most of the move:** theta- at the negative perturbation converted 128 of 221 against 191 at the
  positive one, y -60.58 plies, and theta stepped from 0 to 59.5 and 7.4. From iteration 1 on the batch converted 185
  to 201 of 221 on both sides and y stayed within a few plies.
- **The accepts' mop-up clause is answered by this reading**: won lone-king positions, labelled won by the tables at a
  zeroed clock, self-played at 100000 nodes a move under the laws, the bound 100 plies stated before the run. It
  converts five of the six classes at 0.995 or more and KBNvK at 0.342, said as it is.
- **The family's candidate is F1, F2 and mop-up.** Next: the paste, the cost, the SPRT.

## 2026-11-11: phase 2b, the candidate

One Opus 5.5 subagent, briefed by the coordinator; worktree `../chesso-s124p2`, branch `s124p2` at `7214ce5`, staged and
not committed. Every reading with its command is in `adocs/data/S124_goldens.txt`, the K re-read in
`adocs/data/S124_kcheck.txt`. No fit, match, SPRT, datagen or timing. Throwaway trees of the candidate (`7214ce5` plus
`src/evaluation.cpp`) carried the six S091 mutants, S149's guard, B04, MW02 and the mop-up plants, one at a time, each
removed after with its edited file checked back by sha256.

**Two owner's stops fire (DEC-344 (9)).** A mate-carry ceiling rises by more than 2: `C_mate7_depth11` 4 -> 10. And
test_tuner_gradient's bound recurs: the gradient case reads 1.69336e-6 at parameter 1002, DEC-316's pair script answers
no pair, and CLAMP_PUSH's script answers no push. Neither the ceiling, the pair, CLAMP_PUSH, the bound nor a rule is
changed. The gradient case is left red. In DEC-334's form the SPRT plays the staged tree and the owner rules only on H1.

### The paste, checked

- `.tuning/apply_fit.py` pasted a composed header: the screen's decided fit for F2
  (`.tuning/s124/screen/fits/f1_f2/full/r4/fit.hpp`, sha256 `c56cd322...`, K 1.3248), with P1's two lines from
  `final.txt` (sha256 `63b6e1fb...`) in place of its mop-up zeros. Before the paste `.tuning/verify_fit.py` found only
  S124's three arrays different, 14 values; after it, 1190 of 1190. Against the screen's own fit only mop-up differs.
- `.tuning/verify_fit.py` listed 1171 parameters, so S124's 19 would have gone unchecked. It now lists 1190, its
  docstring saying so, the fix in scope.
- Under `src/` only `src/evaluation.cpp` differs from HEAD: the three array lines (`endgame_scale`, `mopup_mg`,
  `mopup_eg`) and one comment paragraph saying what ships. **No line changes for liveness**: `endgame_scale_live` and
  `mopup_live` are `constexpr` reads of the arrays, so both turn true by the values alone.
- `LAZY_EVAL_MARGIN` does not move, read by the tool that sizes it: `tools/margin_census` over S122's corpus at K 1.3270
  picks 275, and `S122_screen.py clamp` reads 0.153 % bound at 275 against DEC-333 (6)'s 1.0 %. S122's candidate read the
  same; stage two and its clamp are untouched.
- `chesso bench` 4707943 -> **4587846** in both builds.

### The owner's stops (DEC-344 (9)), read first: two fire

| stop | reading | |
|---|---|---|
| `EXACT_FLOOR` under 157 | `S156_mined_floor_sweep.py --floor 157` via `S136_overlay_run.py`: **165** shipping, **156** weakened (the parent 166 and 156); the gate at `RfpMinPly` 1 red at 156 | holds, gap 9 |
| `MATE_IN_THREE_FLOOR` under 11 | `S154_floor_margin_sweep.py floor`: **12** of 24 shipping, **11** weakened (the parent 12 and 11); `red` fails on mate-in-two exactness alone | holds; S083's shape |
| a mate-carry ceiling rising by more than 2 | `S203_case_sweep.sh --ceilings` over the thirteen grids and S124's (`adocs/data/S124_sweep_s170.txt`): 2, 13, **10**, 1, 3, 3. C's rise is one cell of S124's grid, stride 1 at 2000000 nodes, 39 mate lines and 10 short; at C's own budget (100000, stride 1) it reads 0 and 0 | **fires**: the ceiling stays 4, and test_mate_carry is green at the landed budgets |
| a recurrence on `test_tuner_gradient`'s bound | the gradient case **1.69336e-6 at 1002**, `passed_king_enemy_eg[5]`, past 1e-6; DEC-316's pair script answers no pair; CLAMP_PUSH's no push from +10 to +200; DEC-356's reproduces, 6.27485e-7 at 739 | **fires**: the landed pair and +40 kept, the case red |

DEC-299's guard is not met, a ceiling rising, so the S170 budgets the picker answers on S124's grid (A 300000 -> 1000000,
C 100000 -> 1000000, E 300000 -> 100000, F 300000 -> 100000) are **not applied**; they wait on the owner's ruling, as
S101's E did.

**The gradient stop, step by step** (sections 2, 4 and 11 of the goldens file):
- On the paste, before any fixture row moved, the case read 1.36362e-6 at 984. DEC-316's rule then picked candidate 65
  of 65, S101's own pair (|g| 1.02e-3 against the 4.96e-4 wanted), and 984 read 8.9e-7 with it, the target alone.
- The coverage blocks above the pair then moved by their own programs (below): S121's lost a pair and S101's swapped one.
  On that base 984's gradient reads -5.58e-4, and no eligible pair of 898 triples it: **the rule answers no pair**.
- So the landed pair, S122's candidate 5, stays as HEAD has it. With S124's block re-derived after it, the case reads
  1.69336e-6 at 1002.
- **CLAMP_PUSH's rule answers no push**: every push from +10 to +200 reads its finite difference at 3.43e-7 or more,
  past 2e-7. +40 stays, where the clamp case reads 3.63e-7 at 52, green against its own 1e-6.
- Today's method only. S102's per-column step (B1, with the owner) was not applied.

### Every golden, each by its script

| golden | before | now | script |
|---|---|---|---|
| piece anchors, `QUIET_ROOK_EVAL` and `_CHEAP`, the lazy bound, `black_static`, quiet evasion, repetition | 107, 283, 353, 585, 1023, 0; 585, 578; 303; 247; -521; -573 | **107, 283, 353, 820, 1358, 0; 820, 813; 538; 247; -710; -706** | `S192_anchors.py`, **extended with S124's family**: each case's mop-up counts and both candidate cells, derived by hand from `src/evaluation.hpp`'s definitions, the factor's arithmetic in `score()`; 10 of 10 at HEAD's weights first. Re8's E1 is -88, Black's candidate, no cell |
| `truncation_positions` | phases 5, 11, 17, 23 | **unmoved**: 106 past 2.8, 24 distinct at 2.875, 0 past their own bound | `truncation_scan --min 2.8`, `S083_truncation_pick.py` |
| `cell_truncation_positions` | `1k2r3/1pp5/...`, 2.906576 | **unmoved**: the forced scan's one hit | `truncation_scan --min 2.875` on the plants script's forced build |
| coverage blocks | S121 19, S123 4, S125 2, S101 6, S124 9 pairs | **S121 18, re-derived; S123 4 and S125 2 reproduce; S101 6, one pair moved; S124 10, re-derived**; bases 42, 78, 86, 90 and 104 rows | `S121_`, `S123_`, `S125_`, `S101_`, `S124_coverage_rows.cpp` |
| DEC-316's pair | S122's candidate 5 | **kept; no pair answers: the stop** | `S101_gradient_rows.cpp` |
| DEC-356's pair | `8/8/8/3r4/8/1k6/8/K3R3 w` and its mirror | **reproduces**, 6.27485e-7 at 739 | `S124_factor_gradient_rows.cpp` |
| the gradient case's worst | 8.61e-7 at 984 | **1.69336e-6 at 1002, red: the stop** | `test_tuner_gradient` |
| `CLAMP_PUSH` | +40 | **kept; no push answers: the stop**; at +40 3.63e-7 at 52 | `S083_tuner_preconditions.cpp clamp` |
| the fixture clear of the clamp | 174.4 against 274 | **187.6** against 274 | the same |
| the gauge walk | 0.6927 / 1.3259 at 3 | Adam 0.0542 (the pawn's), AdaGrad 0.8440 at 3 and 0.6115 at 5; every plain shift clears 0.01 | `S083_tuner_preconditions.cpp walk`, `S310_adagrad_step.cpp` |
| `ADAGRAD_HOLD_STEP` | 3, onset 6 | **5, onset 10**; at 5 `apart` 1.14e-12 at epoch 300, the script exit 0 | `S310_adagrad_step.cpp` |
| `EXACT_FLOOR` 157; `MATE_IN_THREE_FLOOR` 11 | 166 / 156; 12 / 11 | **held**: 165 / 156; 12 / 11 | above |
| `short_line_ceiling` | 2, 13, 4, 1, 3, 3 | **C answers 10, not moved: the stop**; S124's grid not added to the command | `S203_case_sweep.sh --ceilings` |
| S170 budgets | A 300000, C 100000, E 300000, F 300000 | **not applied**: the picker answers A 1000000, C 1000000, E 100000, F 100000 | `S170_pick_budgets.sh` |
| `capture_mates` | 8, 8, 10, 12; C02 C05 C07, none, R02, R02 | **8, 8, 10, 9; C02 C05 C07, none, R02, C07 R02**; no distance moved | `S230_mine_r01_row.py depths`, shipped and the six S091 mutants |
| the killer fence's depth | 9 | **unmoved**: the candidate's counts are the parent's on this position | `S122_killer_slots.cpp`, S149's guard |
| `mate_probcut_hides` | `7k/5p1p/...` at 10, mate in 6 | **re-mined**: `8/pQ3b2/2p2k2/2N1b3/2n5/P5P1/3q2BK/8 b - - 6 44` at **9, mate in 6**; red under B04, green shipped; the oracle `#+6` | `S277_mine_mate_row.py`, guard mode |
| the aborted-line cell | line 244 (game 4411) at 150000 | **line 101 (game 3499) at 40000**, run 30000..60000, margin 10000 below and 20000 above; 2 of 318 separate; the oracle `#+4` | `S294_fallback_cell.py`, MW02 on a throwaway tree |
| node budget | 65024 / 3251 | **unmoved**: 11586, 0.71 of c, inside [7270, 32512] | `S192_node_budget.py` |
| first-mate | 9, 9 | **not re-derived, a finding**: the first position 9; the second, KRR against a lone king, first reports its mate at 12 (the parent at 9), outside the case's ten iterations; the case red | `S188_repair_goldens.py first-mate` |
| `DRIVE_DEPTH`; ply-2 | 4; 6 | **unmoved** | `S188_repair_goldens.py s207`; `S083s_rfp_ply2.py` |
| the extra ply's row | mate in 4 at 8 | **unmoved at 8** (shipped d7 d8 d10 d11 d12; d9 lost); the guard-opened build not re-swept | `S230_mine_r01_row.py depths` |
| `LATE_CAPTURE_*` | LQ02 at 7, LQ03 at 3 | **unmoved** | `S261_mine_late_capture.py sweep`, `pick` |
| `ALPHA` | -2108 | **kept**: inside the run -2182..-2001, 74 below and 107 above | `S121_alpha_window.cpp` |
| `golden_defaults` | `LazyEvalMargin` 275 | **unmoved**, the margin unmoved | -- |
| readings, none asserted | 699 mate_pv lines; defender 88/104 | **700** (177 and 523); **87/104** | `test_mate_pv -s`; `S165_nmp_defender_sweep.py` |
| `chesso bench` | 4707943 | **4587846** | -- |

### What the scripts needed, fixed in scope

- `S192_anchors.py` modelled no S124 term, so it reproduced the landing's anchors at the paste. Each case now states its
  mop-up counts (`mopup`) and both candidate cells (`cells`), and `score()` adds mop-up to stage one's pair and scales E1
  by the cell its sign picks. It reproduced all ten at HEAD's weights before it was read on the paste, and its computed
  values agree with every engine value the paste's red run printed (820, 813, -706, -710).
- `.tuning/verify_fit.py`: 1171 -> 1190 (above).
- `BASE_ROWS` in `S123_`, `S125_`, `S101_coverage_rows.cpp`, `S101_gradient_rows.cpp` and `S124_coverage_rows.cpp`, and
  the blocks' comments: 80, 88, 92, 104 and 106 -> 78, 86, 90, 102 and 104, S121's block being two rows shorter. Each is a
  structural count asserted against its block's marker, not a golden. `S124_gradient_rows.cpp`, moot since DEC-354, keeps
  its 124 and is not run.
- `adocs/data/S124_phase1_plants.patch` regenerated: its `src/evaluation.cpp` hunk carried the identity's values as
  context. Every added and removed line is byte-identical to the landed patch's.

### Guards for a live factor and live mop-up, each seen red on a plant

**Phase 1's plants at the candidate** (`S124_phase1_plants.sh` on a scratch copy; the tally in the goldens file, section
13): plant 0 green in every run, and every plant red by its own check, as on the landing. What each forced-cell case
reads now that the shipped cells sit off F:
- **"the trace reconstructs evaluate() exactly"**, on the `plants` build, reads the shipped cells. It now sees plants 1,
  2 and 3 by itself (364, 642 and 1184 checks), where at F it was blind. Plant 4, the strong side from E1 + E2, still
  needs the forced-cell case (120 checks): no row of the identity's list is a split row.
- **"the factor's integer arithmetic is reconstructed at cells that move it"** forces its own cells, so it reads the
  same at any shipped constants. It is still the only case that reaches F3's three cells, which ship at F.
- **The `forced` build** (`-DS124_FORCED`) is still needed: for F3's cells, and for `cell_truncation_positions`, whose
  rule reads the forced values. Its scan reads one row past 2.875, the landed golden's, at 2.906576.
- `S124_engine_eval.cpp`: 0 of 6226944 rows differ unplanted, 840136 on plant 12, 0 on plant 11 (which the forced
  identity reads, 798 checks).
- `tests/test_tuner_box.sh`: green unplanted, red on plants 13 (factor 2 at 252) and 14 (130).

**Phase 2a's plants at the candidate** (`S124_phase2_plants.sh`; section 14): **blind on plants 1 to 3**. The derivative
case is red at its precondition, the shipped scales at F, on every run, plant 0 included, and `feature_audit` computes no
identity on the slice. Plant 4 is red by the seed case and plant 5 by the refusal case, as before. A finding (below).

**Mop-up, a new case** (`tests/test_evaluation.cpp`, "mop-up is live at the shipped weights, signed for the side with
men"). Each pair moves the lone king and nothing else, with the same side to move. Stage one then moves by that king's
table entry and mop-up's share alone: no pawn is on the board, LONE picks no cell, and material and tempo are the same.
The expectation comes from `endgame_family_counts()` and the shipped arrays, not from a run. Two truncations separate it
from the measured difference by under 2.
- The precondition: the pair moves a mop-up count, and mop-up's share passes 3, so that a mop-up left out or signed for
  the lone king reads at least 2 off.
- Six pairs: KRvK, KQvK and KBNvK, each for both colours; the KBN pair moves the corner count.
- Green, 66 assertions. On a throwaway tree it is red on two plants: mop-up compiled out with its arrays as shipped (6
  of 6 pairs), and mop-up added White-relative for either side (the 3 pairs where Black has the men).

**INV-4**: no piece is walked. Mop-up reads two occupancies, one popcount pass and two `get_lsb_index`; the cells read
popcounts. `test_invariants`' accumulator cases are green in both builds (Gates).

**The draw detector, held by phase 1 and cited**: `test_eval_model` "eval counts: S124's endgame family". The walk writes
DEAD as no cell, and LONE holds every dead position. The hand case "KBvK: dead, and one phase unit" reads no cell and no
mop-up. In the engine, LONE is tested before any cell, and mop-up needs two phase units. Not duplicated.

### The mutants

`ctest -R test_mutant_anchors`: green, 0.08 s. The paste moves no line under any mutant's anchor, so none is
re-anchored and no kill is re-read.

### DEC-352's re-read (`adocs/data/S124_kcheck.sh`, `.txt`)

- The screen's frozen tuner reproduces K_0 1.2171. K refit at the candidate's constants is **1.3270**: this tree's
  tuner and `S124_k_refit` built against this tree agree. One round, since nothing is refit.
- Each part's decided pair, on the fixed set's qs view by the screen's census, at margin 275:

| part | outcome | m | screen d | its K | d at its K | d at K 1.3270 | |
|---|---|---|---|---|---|---|---|
| F1 | kept | 0.0000282 | +0.0036800 | 1.2647 | +0.0040597 | +0.0042324 | |
| F2 | kept | 0.0000209 | +0.0018510 | 1.3248 | +0.0022292 | +0.0022341 | |
| F3 | dropped | 0.0000126 | +0.0003910 | 1.3367 | +0.0004487 | +0.0004430 | a reading |

**No STOP**: both kept parts read above their m, with the screen's sign. The census reads the engine's exact score where
the screen read the tuner's smooth one, so its d at a part's K is not the screen's d. Beside it, deciding nothing,
mop-up's own d on the fixed set (F2's vector against the candidate, at 1.3270) reads **-0.0000681**. P1 kept mop-up on
conversion, not on this loss.

**The tablebase guard at the candidate (DEC-357)**: the candidate against the landed tree on the guard's 292418 rows,
both at K 1.3270: **pass**, -0.0419144 +/- 0.0005233 by game. Beside, both at K_0 1.2171: -0.0375166 +/- 0.0005035.

### The cost script, not its run (`adocs/data/S124_cost_masks.sh`)

Phase 1's sink, on an export of REF (the identity; `S124_screen.py landing-check` refuses anything else), with its three
forced arrays set to the candidate's values read from the working tree. Four builds: the parent, the factor alone,
mop-up alone and both. Every build must read the parent's `bench` and `bench 16` node counts before any count. Five
interleaved `tools/perf_counters` runs, instructions only. `bash -n` clean. **The smoke** (`SMOKE=1`, one `bench` run of
each): node counts 4707943 on all four, ending `S124-COST-MASKS-DONE`. A smoke, not a reading; the reading is the
coordinator's, on the idle machine.

### The SPRT, pre-registered (`adocs/data/S124_sprt.sh`)

- One `{0, 5}` nElo at 8+0.08, Hash 16, `books/noob_3moves.epd` (present in the worktree, sha256 `2011193b...`),
  concurrency 12: the candidate against REF.
- In S122_sprt.sh's working-tree form, DEC-334's because the ceiling stop fired. REF `7214ce5`; `screened` `c496403`,
  the commit the screen's stamp names, whose `src/` and build files are REF's byte for byte (P1 ran at `54c892d`, the
  same).
- The guards allow the three pasted arrays and nothing else under `src/`, read across clang-format's wrap. Within
  `endgame_scale` only the part's cells may move, and F3's three must sit at F. Every other weight array and define must
  read REF's by name.
- 41861 games expected at the midpoint, 19.84 h at 2110 an hour; 25591 on a bound, 12.13 h; cap 20950 rounds, 41900
  games, 19.86 h; watcher ceiling 40 h. Checked against `adocs/testing_strategy.md` section 1.1: 1046535 / 25 and
  639770 / 25.
- S101's abort rule; the A/A first if the harness moved (DEC-143). The three outcomes. On H1 the owner rules on the
  ceiling first. On H0 or no verdict, the bisection in the pre-registered order: A = mop-up, B = F1, C = F2.
- Its header says the harness's two-sided resignation at 400 cp hides most of mop-up's conversions, and names S339's
  three open findings, the only DEC-171 ones at `7214ce5`.
- `bash -n` clean; not run. The coordinator's bracketed block holds it: the script refuses while it stands.
- A dry copy (the block removed, the `exec` an echo) on the staged tree prints `DRY-RUN-WOULD-EXEC`. Planted, it
  refuses: a non-array line edited under `src/`; F3's cell 11 off F; part A or part B against the full candidate.
  The definitions guard reads each changed file whole, since `endgame_scale`'s values sit on its continuation line
  and a diff-line reader, S122's, missed them.

### Reds left, and questions for the coordinator

Besides the gradient case (the stop), six tests are red at the candidate. None is a golden its script re-derives, and
none was changed:
1. **`test_engine` "a narrowed window still finds a mate that appears mid-search"** (first-mate): its second position
   first reports its mate at 12, outside the case's ten iterations (above).
2. **`test_evaluation` "removing a piece moves the score"**: the queen's and the rook's deltas pass `POSITIONAL_ROOM`
   150 by mop-up's share (the queen 375), each a lone king against a piece, mop-up's domain.
3. **`test_en_passant_key`'s precondition** `evaluate() < -200` reads -96. Black's rook against White's two pawns picks
   the cell P=0 d>=2, whose 9 scales E1 to 9/128.
4. **`test_audit_design`'s first case** is red at its precondition, the shipped scales at F (above).
5. **`test_datagen_repetition`'s precondition**: six games at 1000 nodes, seed 5, reach no recurrence at the candidate.
6. **`test_search` "quiescence stands pat on the stored score where the bound allows it" and "a substituted stand pat
   is stored as the bound it is"** (5 checks): each plants table bounds of 600 and 500 around the quiet rook's static
   score, chosen when that read 585. At 820 both sit below it, so the legs where 600 must raise the stand pat fail.

Options for each, the coordinator's; nothing below is applied:
- **First-mate.** (a) A rule written before it runs that re-mines the second position, the first of a named mate set whose
  first mate falls inside the ten iterations with a centipawn iteration under it; new tooling, since
  `S188_repair_goldens.py` only reads. (b) Drive the case to 12 iterations: its form changes, and so do its
  preconditions' reach. (c) Leave it to the owner with the stop, as one more reading of what mop-up does to the search.
  Recommended: (a). The case's question, a mate through a narrowed window, is not mop-up's, and a rule keeps the golden
  re-derivable.
- **"removing a piece moves the score".** (a) Subtract mop-up's share, computed from `endgame_family_counts()` and the
  shipped arrays as the new mop-up case does, keeping the positions and the 150. Mop-up is then held by its own case.
  (b) Give the lone side a pawn: no position is then in mop-up's domain, but the cells then scale it (P=0 d>=2, 9/128),
  and the case stops asking about a piece alone. (c) Widen the 150: a weakening. Recommended: (a).
- **The en passant precondition.** The reproduction needs Black pawnless, so the strong side always reads P=0 and a
  cell holds. (a) Read the precondition at the search instead: History B, the case's control, already shows the
  repetition-free score is not 0; restated so, it carries no number. (b) Lower the bound past -96: a weakening by
  number. (c) A position with a different material balance whose cell sits nearer F: it moves the reproduction away
  from the step's. Recommended: (a), if History B carries the claim; otherwise the owner's.
- **`test_audit_design`'s first case.** (a) Read the local form at the shipped weights with the cells at F. That is the
  one point the integer design is defined at, and the case is about the curve. It narrows "the shipped weights". (b) A
  step of its own extending the audit's design to cells off F. Every later family's rank-before-fit rule needs it: S102
  rebases onto this candidate, then S266 and S126. Recommended: (b) as a step, and (a) only as its stopgap by ruling.
- **The planted bounds.** (a) Plant at `QUIET_ROOK_EVAL + 15` and `QUIET_ROOK_EVAL - 85`, the offsets the cases had at
  585, so the named anchor carries them through the next refit. (b) Read the cases on a position outside mop-up's
  domain: a second anchor to keep. Recommended: (a).
- **The repetition precondition.** (a) A rule written before it runs: the lowest seed from 5 at which the six-game run
  at 1000 nodes reaches a recurrence with rows past it, making the seed a named golden with its script. (b) More games
  at seed 5. Recommended: (a).

### Gates

- Both builds without a warning. `chesso bench` **4587846** in both. The commit trailer this tree expects:
  `Bench: 4587846`.
- `ctest -L fast -j12`, with `CLANG_FORMAT_MAJOR=22`, on the idle machine: **54 of 61 in `build/` and 54 of 61 in
  `build-tune/`**. The same seven red in each: `test_tuner_gradient` (the stop), `test_engine` (first-mate),
  `test_evaluation` ("removing a piece"), `test_search` (the planted bounds, two cases), `test_en_passant_key`,
  `test_audit_design` and `test_datagen_repetition`. Every other entry green within its clock; `test_mate_pv`,
  `test_mate_carry`, `test_mate_breadth`, `test_eval_trace`, `test_eval_model` and `test_invariants` among them.
- `CLANG_FORMAT_MAJOR=22 ./clang-format.sh --check` clean. `tools/plan_prose_check.py`, the default and each of its
  five modes: exit 0, 0 flagged.
- `tools/search_bench.py` streams, recorded, not identical (the paste moves play): depth 9 c3d5 25473 / e2a6 127664 /
  d7c8q 34197, the parent's node for node; depth 12 c3d5 94541 / e2a6 353718 / d7c8r 409232, against the parent's
  94541 / 353715 / 409231.
- `ctest -R test_mutant_anchors`: green.
- DEC-141's second tier: the paste moves no search code, but it moves the search's tree. The Debug self-play,
  `tools/gate_extra.sh` and the match are the coordinator's. `build-debug/` does not exist in this worktree and was not
  built. No pruning, reduction or extension rule is added, so no mutation check applies.

### Documents

- `DEV_MANUAL.md`: the DEC-142 table's rows for the anchors, the lazy bound, the quiet evasion, the repetition, the
  ceiling (the stop), the coverage blocks, `capture_mates`, `mate_probcut_hides`, first-mate (the finding), the
  aborted-line cell, `CLAMP_PUSH` and `ADAGRAD_HOLD_STEP`; the gradient check's paragraph (the stop); the identity
  report's `not computed` at the shipped cells. History kept in each.
- `MANUAL.md`: read and unchanged. No option, command or output of the engine moves; the evaluation's numbers are not
  stated there.
- `adocs/data/README.md`: rows for the screen's readings and the decided fit's header, P1's evidence, the goldens record,
  the S170 grid, the K re-read, the cost script and the SPRT script.
- `adocs/specs.md`: drafted below, not edited.
- `src/evaluation.cpp`'s comment over the arrays gains what ships, the landing's text kept.
- `touches:` widened by this phase: `tests/test_search.cpp`, `tests/test_mate_pv.cpp`, `adocs/data/S192_anchors.py`,
  `adocs/data/S123_coverage_rows.cpp`, `adocs/data/S125_coverage_rows.cpp`, `adocs/data/S101_coverage_rows.cpp` and
  `.tuning/verify_fit.py`, each another step's tool or test; the rest of the line kept as it was.

### Draft wording for specs.md, the coordinator's (phase 2b)

- The `evaluation` row, replacing phase 1's "S124's endgame family sits in the cheap stage at its identity" with:
  "**S124's endgame family is live in the cheap stage** (DEC-350; landed at its identity 2026-11-06, fitted values
  since S124's H1): a scale factor f_c in [0, 128] per cell multiplies E1 -- `board->material` plus stage one's
  positional pair's endgame value -- inside stage one's one taper, `material + (128 X + (f_c - 128) E1 (24 - phase)) /
  3072`, X `taper()`'s numerator. Thirteen cells by counts, the first that holds: a lone king (every dead position
  among them) none; one bishop a side on opposite colours, by the strong side's pawns P <= 2, 3 to 4, >= 5 with nothing
  but pawns, one cell with a rook a side, none otherwise; and P 0 to 2 by d, the strong side's men in phase units less
  the other's, <= 0, 1, >= 2; the strong side E1's sign. Shipped: P=0 at 45, 0 and 9 for d <= 0, 1, >= 2; P=1 at 29,
  81 and 114; P=2 at 86, 128 and 123; opposite bishops with P <= 2 at 19; the other three opposite-bishop cells at 128
  (refused by the tablebase guard). At 0 stage one keeps (material + the pair's middlegame half) phase / 24, E1's share
  alone removed. Mop-up's three linear pairs sit in the same pair in its domain, a lone king against a side with no
  pawn and two phase units or more, knights alone excepted: the lone king's centre Manhattan distance (96 mg, 15 eg), 14
  less the kings' Manhattan distance (149, 13), and for K+B+N 7 less the lone king's Chebyshev distance to the nearer
  corner of the bishop's colour (0, 6), signed for the side with men. Stage two and its clamp are untouched; the
  trace records both candidate cells and the tuner picks by E1's sign at the weights it holds."
- The `absent, evaluation` row: S124's 19 are no longer "in no expression": "the thirteen factors, ten off 128, and
  mop-up's six, five off zero".
- Whatever the coordinator writes after the verdict; nothing here is landed.

### Findings beyond the step, not fixed

- **`feature_audit`'s identity report is `not computed` at the candidate's shipped cells**, and with it
  `test_audit_design`'s derivative case and phase 2a's plants 1 to 3 go blind (above). S102's phase 1, which rebases onto
  this candidate, S266 and S126 each state a rank-before-fit rule that meets the refusal. The step that extends the
  design is option (b) above.
- **The first-mate position finds its mate three iterations later on the candidate** (12 against 9), KRR against a lone
  king. Mop-up raises the static score there from about 1290 to 1734, and the search then reads `cp` through depth 11.
  A reading, not a traced defect.
- **Mop-up's own held-out loss reads -0.0000681** on the fixed set at the candidate's K: worse by the games' labels,
  while P1's conversion test reads it better (DEC-358). Not a stop; the SPRT prices it.
- `adocs/data/S124_gradient_rows.cpp`, moot since DEC-354, still pins `BASE_ROWS` 124 against a marker it no longer
  finds. Not run, not changed.
- The extra ply's row reads mate 4 at its depth 8, d9 now lost. Its guard-opened build was not re-swept, so whether the
  row still separates is unread.
- S122's recorded `S122_sweep_s170.txt` was taken as the thirteenth grid. The ceilings command in
  `tests/test_mate_carry.cpp` does not add S124's grid, since the stop holds the ceiling.

### What is unmeasured

- The SPRT, the cost's reading, the Debug self-play and `tools/gate_extra.sh`: the coordinator's.
- The guard-opened sweep for the extra ply's row, and whether J01 and J02 still fail it.
- Whether the ten C short lines at 2000000 nodes are a defect: not traced the way S121's B was
  (`adocs/data/S121_case_b.txt`). The owner may want that reading with the stop.
- What a DEC-316 pair or a CLAMP_PUSH would read under another metric: today's method only.

## 2026-11-12: before the SPRT, the coordinator

Read on the staged tree, `7214ce5` plus `S124_candidate.diff` (sha256 `ecca2b17...`), before any game:

- **Fast check**, one Opus subagent, read-only: nothing blocks the run. The paste equals
  `adocs/data/S124_screen_f1_f2_fit.hpp` and `adocs/data/S124_p1_final.txt`, in `endgame_cell_t`'s order; no assertion
  is removed but three re-added with their new values; `S192_anchors.py`'s `score()` is `scaled_taper()`'s arithmetic;
  the SPRT script's guards, markers and arithmetic hold. Two lows for the repair after the verdict: the gates were
  read on binaries 49 minutes older than `src/evaluation.cpp`'s last write, so `bench` is read again on the rebuilt
  binary; and the new mop-up case's precondition reads `> 3.0` where its comment's claim needs `>= 4`. One note: no
  anchor of `S192_anchors.py` exercises a cell, every one being LONE but Re8, so the anchors certify mop-up alone, and
  the factor's arithmetic is held by the trace identity and `S124_engine_eval`.
- **`STAGES="debug sanitize clang" tools/gate_extra.sh`** on this worktree: every stage red on the tests listed under
  "Reds left" and on nothing else. Debug: `test_evaluation`, `test_search`, `test_engine`, four cases, no `Assertion`.
  Sanitize: the seven, no sanitizer report. Clang: the candidate compiles in both directories and six are red in
  each, `test_datagen_repetition` green under clang's library.
- **Debug self-play (DEC-141)**: `build-debug/src/chesso` against itself, four rounds at 4+0.04, 8 games: 0
  `Assertion` in the trace log and the console, 0 disconnects. The Debug binary's `bench` reads 4587846.
- **The cost** (`adocs/data/S124_cost_masks.sh`, five interleaved runs, instructions): node counts 4707943 and
  11777699 on all four builds.

| build | `bench` | spread | | `bench 16` | spread | |
|---|---|---|---|---|---|---|
| parent | 10412998665 | 885 | | 28072923508 | 923 | |
| factor | 10528799257 | 394 | +1.112 % | 28391596611 | 1776 | +1.135 % |
| mop-up | 10513992393 | 657 | +0.970 % | 28334264061 | 689 | +0.931 % |
| both | 10617994318 | 647 | **+1.969 %** | 28621819988 | 445 | **+1.955 %** |

  Taken while another session's soak test ran on the machine; the counts are per process and the spread, under
  1800 instructions in 1e10, says they held. It decides nothing; the verdict prices it.
- **The weekly `tools/gate_extra.sh` on `7214ce5`** ended `GATE-EXTRA-FAILED: clang`: clang with `-Werror` refuses
  `mopup_terms` and `scaled_taper` as not needed while the family sits at its identity. S340 is filed for it, filler
  (DEC-171), and this run is taken while it is open; it moves no play, and the candidate itself compiles under clang.

**The A/A that comes first (DEC-143), and its reading rule, written before it runs.** The kernel moved 7.2.6 ->
7.2.15 since the last fixed-rounds A/A, and every pre-registration since S083 named the kernel in "the same machine".
fastchess (alpha 1.8.1 20260720-daa3ea2), the book (sha256 `2011193b...`) and `fastchess.sh` (last changed `ba1cad6`,
comments) have not moved. `CAND=7214ce5 REF=7214ce5 AA=1 ROUNDS=500 ./fastchess.sh` from the main tree: 1000 games,
8+0.08, Hash 16, concurrency 12, about 28 minutes at 2110 an hour; watcher ceiling 3600 s. It starts only with no
other load on the machine. The SPRT starts when all of these hold:

1. The run ends `SPRT-RUN-DONE` with 1000 games and no `SPRT-RUN-INVALID`.
2. `tools/forfeit_report.py` at 1.0 % passes on both sides.
3. `adocs/data/S105_pairs.py` reads the pair-score variance within two combined standard errors of the book's
   0.2905 +/- 0.0184 (S219's A/A).
4. Throughput is recorded beside 2110 games an hour. Under 1900 the hours in `S124_sprt.sh` are restated from the
   measured figure before the run; the games are not.

If 1, 2 or 3 fails the SPRT does not start, and the failure is the owner's to read.

**The A/A's reading, 2026-11-12 02:40 to 03:09** (`.tuning/aa_s124_20261112/` in the main checkout, started after the
other session's soak test had left the machine): `SPRT-RUN-DONE full`, 1000 games, no `SPRT-RUN-INVALID`; 0 forfeits
on either side; pair-score variance **0.2559 +/- 0.0142** against the book's 0.2905 +/- 0.0184, z -1.49 on the
combined error 0.0232; 1000 games in 29 m 05 s, **2063 games an hour** beside 2110. All four clauses hold, so the SPRT
starts and its hours are not restated. Elo +2.78 +/- 15.42 between two copies of one commit, pentanomial
[33, 118, 192, 122, 35], draws 47.6 %, 631 games adjudicated.

## 2026-11-12: the SPRT, H0

One Opus 5.5 subagent, briefed by the coordinator: the record on the main tree at `739a537`, uncommitted, and part A's
tree (the next section). No match, fit or timing.

`adocs/data/S124_sprt.sh` as pinned 2026-11-12 by the coordinator, launched 03:10:52 from `../chesso-s124p2`. Its
working tree (the family's candidate, bench 4587846) played its HEAD `7214ce5` (the family at its identity, bench
4707943) and ended `SPRT-RUN-DONE`:

```
SPRT | cand 7214ce5+632626a385c6 vs ref 7214ce5, 8+0.08, Hash=16, noob_3moves.epd, {0, 5} nElo
Elo | -13.23 +/- 8.24, nElo -19.03 +/- 11.84
LLR | -2.95 (-2.94, 2.94) -> H0
Games | N: 3310 W: 822 L: 948 D: 1540, Ptnml [122, 428, 632, 400, 73]
Wall | 1 h 35 m, 2072.7 games/h, forfeits 0
Log | adocs/data/S124_sprt.log
```

`Wall`'s rate is N over fastchess's `Total Time` 01:35:49, S296's rule.

### The inspection, before the verdict was read as the record

- **Banner** (the console's): candidate `7214ce5 2026-11-11 + uncommitted changes`, `diff
  .../sprt_s124_20261112_031052/candidate.diff blob 632626a385c6`, reference `7214ce5 2026-11-11`, `arch native tune
  off`, padding on both, 8+0.08, hash 16, 12 of 12 cores, `noob_3moves.epd`, seed 20261112031052, `elo0=0 elo1=5
  alpha=0.05 beta=0.05`, cap 20950 rounds and 41900 games from `SPRT_ROUNDS`, out `.tuning/sprt_s124_20261112_031052`.
  No `relay` or `A/A CALIBRATION` line. The `id name`s are `cand-7214ce5+632626a385c6 Chesso 7214ce5-dirty native` and
  `ref-7214ce5 Chesso 7214ce5 native`; the first game line reads `Started game 1 of 41900`. All as the pin says.
  One line the pinned block does not list: `fastchess.sh`'s load guard warned the one-minute load average 3.55 over 12
  cores, 79 s after the A/A's last game ended (03:09:33). The A/A's twelve engines decaying out of the average is the
  inferred cause; the nodes-per-second reading below shows no load during the run.
- **Binaries.**
  - The reference `../chesso-s124p2/.ref-builds/7214ce5/build/src/chesso` benches **4707943**. Its worktree is clean
    at `7214ce5`; the binary was written 03:10:58 and not since.
  - The candidate played from `fastchess.sh`'s snapshot (`cp` of `../chesso-s124p2/build/src/chesso`), deleted at the
    end. That file was written 03:10:24, before the launch, and not since; it benches **4587846**, sha256
    `894fb7a6a452b13d...`, the binary phase 2b froze (`S124_goldens.txt`'s header). A copy is in
    `.tuning/coord/S124/played/`, since part A rebuilds `build/` there.
  - `git -C ../chesso-s124p2 diff HEAD --binary --full-index` equals the run's `candidate.diff` byte for byte; the
    staged diff equals `.tuning/coord/S124/S124_candidate_v2.diff` (sha256 `0a869b19...`); nothing untracked.
- **Crashes, disconnects, illegal moves**: none in the console or in `fastchess.log`, whose 7 entries are the
  warnings below. The PGN holds 3310 games, fastchess's numbers 1 to 3310 each once. Terminations: 2202 adjudication
  (1770 decisive, 432 drawn), 1108 normal (all drawn).
- **Forfeits**: `tools/forfeit_report.py --max-pct 1.0` reads 0 of 3310 for each engine, exit 0.
- **Console warnings**: 4 PV-past-threefold blocks (3 the reference's, 1 the candidate's; `trim_console.py`'s count)
  and **3 `Incomplete mating PV`**, all the candidate's, read in the next section.
- **Quarters** (`S121_sprt_mate_pvs.py quarters`, which reproduces S135's and S296's from their PGNs here too):
  **+6.7, -12.2, -14.7, -32.8**, each +/- 16.9 to 17.6; chi-square 10.05 on 3 degrees of freedom about the run's mean,
  p 0.02. Beside it, each side's nodes per second from the PGN's move comments, by the same quarters: the candidate
  1913, 1927, 1902, 1916 knps, the reference 1948, 1962, 1941, 1957, within 1.3 % (a side check,
  `.tuning/coord/S124/nps_quarters.py`, not committed). No load reached the machine during the run that a search
  would feel. The spread is recorded, not attributed: a run stopped at a bound is selected for a last stretch that
  moved toward it (DEC-063).
- **Kernel journal**, 03:10 to 04:47 (boot `39e9c73a`, from 2026-11-11 18:36:31, no suspend): no kernel entry. At
  error level only 13 `cosmic-notifications` lines at 03:13:03 (`Broken pipe`, the desktop's, user space); the rest
  is cron (03:10, 03:17, 04:17) and `fwupd-refresh` (03:44, 04:28). No machine check, OOM or thermal event.

The run stands.

### The three `Incomplete mating PV` warnings (`adocs/data/S124_sprt_mate_pvs.txt`)

S296's and S121's method by their committed scripts, run unchanged from the main checkout; the oracle DEC-319 (3)'s,
Stockfish at 5000000 nodes through python-chess in `TOOLCHAIN.md`'s safe form, from the bare FEN and with the game's
moves.

- All three are the candidate's, one search: game 2073, the candidate White, lost by it on adjudication at ply 151,
  its search at ply 150, depths 4, 5 and 6 (634 to 2465 nodes). None is the reference's.
- **The printed distance is longer than the oracle's, never shorter**: mate -11 printed three times, the oracle mate
  -5, the same side (White, to move, is mated). DEC-320's deeper reading does not arise.
- Each line is legal and shorter than its distance, 4, 5 and 6 of 22 plies: DEC-122's short-line class (DEC-162,
  S202's). One of S296's two shapes: a shallow iteration printing a mate too shallow to build its line, DEC-150's
  case. That the mate came off an entry the game's earlier searches wrote is inferred, as S136 and S121 inferred it.
- Not reproduced. Cold at the warning's depth on both binaries: cp lines (candidate -1590, reference -1049), no mate
  line, both play a2a1, the game's move. Warm, the game replayed at the PGN's node counts through the candidate's
  binary: every mate line at ply 150 is mate -5, complete and ending in checkmate; no earlier turn prints a short line.
- Rates (`S296_sprt_mate_pvs.py rates`, `S121_sprt_mate_pvs.py games`): candidate 9.06 lines and 3.02 searches per
  10000 games, 1 game of 3310; the reference 0. Pooled over the twelve earlier runs (S122, S101, S125, S123, S121,
  S136, S296, S135, S293, S292, S289, S283): 13 games with a warning in 225100 side-games, 0.58 per 10000; 3310 games
  expect 0.19, and 1 or more has Poisson probability 0.17. A count, recorded, not a finding.

### The A/A's reading (`adocs/data/S124_aa_20261112.txt`)

The four clauses written before it ran, each read again from its files: `SPRT-RUN-DONE full`, 1000 games, no
`SPRT-RUN-INVALID`; 0 forfeits a side; pair-score variance **0.2559 +/- 0.0162** against S219's 0.2905 +/- 0.0184,
combined error 0.0245, **z -1.41**, inside two combined errors; 2063 games an hour beside 2110. All hold. The bar the
coordinator's section above and the pin carry, 0.0142 with z -1.49, was taken short: `S105_pairs.py` and
`S198_pairs.py` print 0.0162, v sqrt(2 / (n - 1)) over 500 pairs. Clause 3 holds on either, so the SPRT's start
stands. The pin keeps its text as played (it is in the run's `candidate.diff`).

### The verdict, by the pre-registration

**The H0 row executes.** At 8+0.08 the fitted family is not shown to gain: H0's 0 nElo is preferred to H1's 5 at
alpha = beta = 0.05 (DEC-259 (b), DEC-350 (8)).

- **Nothing of the paste lands.** Nothing was committed, so nothing reverts: no file under `src/` or `tests/`, no
  golden data file and no golden's script of the candidate is carried (the sort below). `achesso`'s family stays at
  its identity with its goldens, bench 4707943. The measured paste stays reproducible as `adocs/data/S124_candidate.diff`
  (blob `632626a385c6`, DEC-254).
- **The stopping run's Elo is biased (DEC-063) and is not the effect size**: -13.23 +/- 8.24 at a stop in 3310
  games, under the 25591 the pre-registration expected with the truth on a bound.
- **The family's zero is the family's.** No part is credited or blamed from it. The bisection follows in the
  pre-registered order, survivors only, each `{0, 5}` against what has landed, each its own uncommitted tree stopping
  for the coordinator: A = mop-up (P1's six), B = F1 (the screen's decided F1 fit), C = F2 (the screen's decided F2
  fit, F1's cells freed again). Nothing has landed, so part A plays against `7214ce5` (the next section).
- **The owner's two stops are moot for the family.** They wait on H1 (DEC-334's form) and H1 did not come:
  `C_mate7_depth11`'s ceiling stays 4 and `test_tuner_gradient`'s bound and fixture stay as landed, nothing ruled.
  DEC-344 (9) reads again on each part's own tree; part A's reading is in the next section.
- **The family candidate's known reds are moot with it**: the gradient case and the six under "Reds left" above. The
  list is kept: parts B and C move the cells, and some of the six are the cells' (the en passant precondition's cell,
  the planted bounds, `test_audit_design`'s precondition). Each part reports the reds its own tree shows.
- F3's cells stay at F, refused by the tablebase guard (the screen's reading, `S124_screen_F3.txt`).

**What H0 leaves unmeasured.** Each part alone, which the bisection measures. Mop-up's conversions behind the
harness's 400 cp resignation (the script's own sentence), which P1's test read and this pair did not. The cost of a
part alone in play: the instructions of each (factor +1.112 %, mop-up +0.970 %) are recorded, and each part's verdict
prices its own.

### The trim, the diff and the archive

- `tools/trim_console.py --summary` from `.tuning/s124_sprt.console` (8030 lines, 639119 bytes) into
  **`adocs/data/S124_sprt.log`**, 8020 lines, 634827 bytes. The 4 PV-past-threefold blocks are dropped (16 lines) and
  counted at the foot; the three mating-PV warnings are kept, at the log's lines 5016, 5020 and 5024.
- The run's `candidate.diff` is **`adocs/data/S124_candidate.diff`**, 1074169 bytes, `cmp` equal to the run's; `git
  hash-object` gives `632626a385c6fde7a9f0bee2a9a5f4a5c29a112a`, the console's blob.
- **`chesso_S124_sprt_2026-11-12.tar.xz`** in the owner's archive (DEC-235), 6553212 bytes, sha256
  `5420340e83f4eac2093fc831a144dc7762e8e86bde39c12dceb6014512e0e28f`: the SPRT's console and out directory (PGN,
  `fastchess.log`, `candidate.diff`) and the A/A's console and out directory. Built under
  `.tuning/coord/S124/archive/`, `xz -t` and the listing read, every file extracted and `cmp` equal to its original,
  the sidecar naming the bare file; both moved in and `sha256sum -c` read from inside the folder. The originals stay
  in `.tuning/`.

### What lands with the record, and what does not

The worktree held 38 staged files. Each is sorted by one test: is it true on `achesso`, where the family sits at its
identity? The 24 that land were applied from the worktree by `git diff HEAD --binary --full-index` over their paths,
each blob checked equal to the worktree's file, `adocs/data/S124_sprt.sh` with the coordinator's pin.

| file | | why |
|---|---|---|
| `.tuning/verify_fit.py` | lands | the tool reads the family's 19 parameters, which exist at the identity: on `achesso` it compares 1190 and, against the screen's fit, finds only `endgame_scale` different |
| `S124_screen_F1.txt`, `_F2.txt`, `_F3.txt`; `S124_screen_f1_f2_fit.hpp`, `.log`, `_k.refit` | lands | the screen's evidence, read on the screened tree at the identity; parts B and C paste from the fits |
| `S124_p1.log`, `_trajectory.tsv`, `_setup.json`, `_final.txt`, `_select.txt`, `_head_fresh.tsv`, `_cand_fresh.tsv`, `_head_kbb.tsv`, `_cand_kbb.tsv` | lands | P1's evidence; part A pastes from `S124_p1_final.txt` |
| `S124_goldens.txt`, `S124_sweep_s170.txt`, `S124_kcheck.sh`, `S124_kcheck.txt` | lands, labelled | readings on the H0 candidate, true as records of it; no test or golden's script on `achesso` reads them (the sweep is in no `--ceilings` command, as S136's was not) |
| `S124_cost_masks.sh` | lands | the cost script as the coordinator ran it; the reading is the section above |
| `S124_sprt.sh` | lands | as played, the pin included: its blob is the one in `S124_candidate.diff` |
| this file; `adocs/data/README.md` | lands, edited | brought to the worktree's text, then this section; the README's phase 2b rows labelled and the record's rows added |
| `src/evaluation.cpp` | not | the paste |
| `tests/test_eval_positions.hpp`, `test_evaluation.cpp`, `test_mate_pv.cpp`, `test_search.cpp`, `test_tuner_gradient.cpp` | not | the candidate's goldens and its mop-up case |
| `S101_coverage_rows.cpp`, `S101_gradient_rows.cpp`, `S123_coverage_rows.cpp`, `S124_coverage_rows.cpp`, `S125_coverage_rows.cpp` | not | `BASE_ROWS` and picks of the candidate's fixture, asserted against it |
| `S192_anchors.py` | not | a golden's script; its S124 model also reproduces the identity, but it is carried by part A's tree, which needs it |
| `S124_phase1_plants.patch` | not | its context holds the candidate's arrays |
| `DEV_MANUAL.md` | not | every changed row states the candidate's goldens |

New with the record: `S124_sprt.log`, `S124_candidate.diff`, `S124_sprt_mate_pvs.txt` and `S124_aa_20261112.txt`.
`MANUAL.md` and `DEV_MANUAL.md` were read: nothing that ships moved, so neither changes.

### Gates on the main tree

On `739a537` with the record staged and the coordinator's `adocs/status.md` staged beside it for the run only,
`CLANG_FORMAT_MAJOR=22`: `tools/gate.sh --message .tuning/coord/S124/h0_commit_msg.txt` built both trees without a
warning and read **61 of 61 in `build/` and in `build-tune/`**, format clean, `SPRT block checked: cand
7214ce5+632626a385c6 vs ref 7214ce5 against adocs/data/S124_sprt.log, diff adocs/data/S124_candidate.diff`, `GATE-DONE
4707943 (no src/ change, no signature owed)`. `tools/plan_prose_check.py` in its default and five modes: 0 flagged.
`STAGES="prose citations" tools/gate_extra.sh`: both ok. Tier 2 does not bind: nothing under `src/`, `tests/` or the
search lands.

### Findings beyond the record, not fixed

- **`adocs/data/S124_phase1_plants.patch` no longer applies on `achesso`** since `5048611` (S340): its
  `src/evaluation.cpp` hunk at line 2097 carries `scaled_taper`'s signature before `[[maybe_unused]]` as context
  (`git apply --check` refuses it there). `S124_phase1_plants.sh` would stop on `achesso`. No ctest runs it.
  DEC-171's filler class.
- `.tuning/verify_fit.py`'s docstring still opens "every one of the 1171"; its body and `TOTAL` say 1190. Landed as
  the worktree had it.

## 2026-11-12: part A, the candidate

The same subagent. Part A of the bisection: mop-up alone, P1's six (`S124_p1_final.txt`, not refit), every
`endgame_scale` cell at F as landed, `{0, 5}` against `7214ce5`. REF stays `7214ce5`: the script's guards want REF's
`src/` byte for byte the screened tree's plus what has landed, and `achesso`'s `5048611` touches `src/evaluation.cpp`.
Every reading with its command is in `adocs/data/S124_partA_goldens.txt`. No fit, match, SPRT or timing.

### The tree

- **Reshaped, not fresh.** `../chesso-s124p2` already holds what the script reads that git does not: the screen's
  stamp (`.tuning/s124/screen/bin/stamp`), `books/noob_3moves.epd` and the run's reference build; a fresh worktree
  would have copied all three and built twice on 5 GB of disk. The family was saved first, under
  `.tuning/coord/S124/`: `S124_family_cached.diff` equals `S124_candidate_v2.diff` (sha256 `0a869b19...`) and
  `S124_family_wt_head_full.diff` equals the run's `candidate.diff` (blob `632626a385c6`), each checked; and a tree
  object of it, `family_tree.sha`, no ref pointing at it. No stash, no history touched.
- The documents and evidence the record carried to the main tree were dropped from the worktree (each first checked
  equal to its main-tree copy), so the part's `candidate.diff` holds the part alone. **Staged, 10 files, sha256
  `484ac455...`** (`.tuning/coord/S124/S124_partA_cached.diff`): `src/evaluation.cpp` (the three arrays' definitions,
  mop-up moved, and the comment over them), `tests/test_eval_positions.hpp`, `test_evaluation.cpp`,
  `test_mate_carry.cpp`, `test_mate_pv.cpp`, `test_search.cpp`, `adocs/data/S192_anchors.py`,
  `S124_phase1_plants.patch`, the new `S124_partA_sweep_s170.txt`, and `S124_sprt.sh` re-pinned. `DEV_MANUAL.md`'s
  DEC-142 rows are not edited there: they follow the part's landing, if it lands.
- **`chesso bench` 4707943 -> 4586026** in both builds. `tools/search_bench.py` at 9 and 12 reads the parent's
  streams node for node: those positions never reach mop-up's domain.

### Every golden, each by its script

| golden | 7214ce5 | part A | script |
|---|---|---|---|
| piece anchors, `QUIET_ROOK_EVAL` and `_CHEAP`, the lazy bound, quiet evasion, repetition | 585, 1023; 585, 578; 303; -521; -573 | **820, 1358; 820, 813; 538; -710; -706**, the family's values, no cell read | `S192_anchors.py`, the family's S124 model, 10 of 10 at 7214ce5's weights first |
| S121's, S123's, S125's, S101's coverage blocks | 19, 4, 2, 6 pairs | **reproduce** | their programs over S083's corpus |
| S124's coverage block | 9 pairs | **re-derived**: the corner pair `8/8/8/2N1K3/2B5/4k3/8/8 b` ineligible, the rule takes `K7/8/8/1N2k3/8/7B/8/8 w` from the corpus; then it reproduces | `S124_coverage_rows.cpp` |
| DEC-316's pair; DEC-356's pair | S122's candidate 5; the KRvKR pair | **reproduce** | `S101_gradient_rows.cpp`; `S124_factor_gradient_rows.cpp` |
| the gradient case's worst | 8.61e-7 at 984 | **8.60555e-7 at 984**, green | `test_tuner_gradient` |
| `CLAMP_PUSH`; the fixture clear of the clamp | +40; 174.4 | **+40, the rule's pick; 174.4** | `S083_tuner_preconditions.cpp both` |
| `ADAGRAD_HOLD_STEP` | 3, onset 6 | **3, onset 6** | `S310_adagrad_step.cpp` |
| `truncation_positions`; `cell_truncation_positions` | phases 5, 11, 17, 23; 2.906576 | **unmoved**; **unmoved**, the forced scan's one hit | `truncation_scan`, `S083_truncation_pick.py`; the plants script's forced build |
| `EXACT_FLOOR` 157; `MATE_IN_THREE_FLOOR` 11 | 166 / 156; 12 / 11 | **held: 167 / 155; 12 / 11** | `S156_mined_floor_sweep.py`, `S154_floor_margin_sweep.py` via `S136_overlay_run.py` |
| `short_line_ceiling`; S170 budgets | 2, 13, 4, 1, 3, 3 | **unmoved** with part A's grid (108 cells, 1553 mate lines, 11 short); the picker's TSV byte for byte the landed one | `S203_case_sweep.sh --ceilings`; `S170_pick_budgets.sh` |
| `capture_mates` | 8, 8, 10, 12; C02 C05 C07, none, R02, R02 | **unmoved**, the shipped profiles S122's | `S230_mine_r01_row.py depths`, shipped and the six S091 mutants |
| the killer fence's depth | 9 | **unmoved**, part A's counts the parent's | `S122_killer_slots.cpp`, S149's guard |
| `mate_probcut_hides` | S101's row at 10, mate in 6 | **unmoved**: the rule takes it again | `S277_mine_mate_row.py`, guard mode, B04 |
| the aborted-line cell | line 244 at 150000 | **line 101 (game 3499) at 40000**, run 30000..60000, 2 of 318 separate; the oracle `#+4` | `S294_fallback_cell.py`, MW02 |
| node budget; `DRIVE_DEPTH`; ply-2; the extra ply's row; `LATE_CAPTURE_*`; `ALPHA` | | **unmoved**: 11588 inside [7270, 32512]; 4; 6; mate 4 at 7 to 12; LQ02 7, LQ03 3; -2108 inside -2182..-2001 | `S192_node_budget.py`; `S188_repair_goldens.py s207`; `S083s_rfp_ply2.py`; `S230_mine_r01_row.py depths`; `S261_mine_late_capture.py`; `S121_alpha_window.cpp` |
| `LazyEvalMargin` | 275 | **unmoved**: `margin_census` picks 275 at K_0 1.2171 and at the family's 1.3270, the clamp 0.153 % | `tools/margin_census`, `S122_screen.py clamp` |
| first-mate | 9, 9 | **not re-derived, red**: the second position first reports mate at 12 (the parent at 9), as on the family | `S188_repair_goldens.py first-mate` |
| readings | 699 lines; defender 88/104 | 699 (177 and 522); 88/104 | `test_mate_pv -s`; `S165_nmp_defender_sweep.py` |

K is not refit for part A (no fit is the subagent's), so the margin is read at both K; both pick 275. Part A's grid is
added to `tests/test_mate_carry.cpp`'s `--ceilings` command, the thirteenth, as S122's was on its candidate. The
mutant and guard libraries came from a throwaway export (`git archive 7214ce5` plus part A's `src/evaluation.cpp`), not
a worktree, each file restored and checked. `S294_fallback_cell.py apply` wants a linked worktree, so MW02 went in by
`mutation_check`'s own `validate` and `apply_mutant`.

### Phase 1's guards at part A

`S124_phase1_plants.sh` on a scratch copy, its patch regenerated by context (every added and removed line
byte-identical to the landed patch's): plant 0 green in every run, every plant red by its own check, as at the landing
and at the family's candidate. The forced build's `chesso_engine` and `chesso_engine_trace` agree on all 6226944 rows.
Phase 2a's plants were not run: part A moves no cell, and `test_audit_design` is green at its precondition.

### The mop-up case, tightened

The fast check's low on the family's new case holds: a share past 3 does not make a mop-up left out read 2 or more off,
since the two truncations take up to 2 of it. The precondition now reads `>= 4.0` and its comment says 4; green, 78
assertions with the anchors case. A strengthening, made in scope.

### The owner's stops (DEC-344 (9)): none fires

`EXACT_FLOOR` 157 against 167 shipping and 155 weakened; `MATE_IN_THREE_FLOOR` 11 against 12 and 11, S083's shape; no
mate-carry ceiling rises (the thirteen grids and part A's read 2, 13, 4, 1, 3, 3); `test_tuner_gradient` green, the
gradient case 8.61e-7 at 984, so no recurrence on its bound.

### Reds, both builds

`ctest -L fast -j6`, `CLANG_FORMAT_MAJOR=22`: **58 of 61 in `build/` and in `build-tune/`**, the same three red, each
one of the family's "Reds left" and none changed:
1. `test_engine` "a narrowed window still finds a mate that appears mid-search": first-mate's second position, KRR
   against a lone king, first reports its mate at 12, outside ten iterations.
2. `test_evaluation` "removing a piece moves the score": the white queen's delta reads 375 off its material against
   `POSITIONAL_ROOM` 150, a lone king against the queen, mop-up's domain; the REQUIRE stops the case there, so the
   rook is unread.
3. `test_search` "quiescence stands pat on the stored score where the bound allows it" and "a substituted stand pat is
   stored as the bound it is" (5 checks): the planted 600 and 500 sit under the 820 stand pat.
Green at part A, red at the family: the gradient case, `test_en_passant_key`, `test_audit_design` and
`test_datagen_repetition`, each the cells'. Both builds without a warning; `./clang-format.sh --check` clean.

### The script and the dry run

`adocs/data/S124_sprt.sh` in the part's tree: `part="A"`, `ref="7214ce5"` re-pinned, and the coordinator's bracketed
block back with a draft inside it of what the sentence should say, every `<...>` the coordinator's; nothing else of
the header moves. `bash -n` clean. A dry copy (the block removed, the `exec` an echo) on the staged tree prints
`landing-check: every scale factor at F and mop-up at zero` and `DRY-RUN-WOULD-EXEC ... REF=7214ce5 ...`; no guard
refuses. The script itself was not run. `build/` is no older than its sources and benches 4586026.

### Not done, and findings

- DEC-141's second tier on part A's tree (Debug self-play, `tools/gate_extra.sh`) is the coordinator's.
- The header's launch line writes `.tuning/s124_sprt.console`, the family's console's name; that file is archived,
  but a part's run wants its own name. Not changed, the header being the pre-registration's.
- `S124_partA_goldens.txt` and this section sit on the main tree while part A's tree is not committed; part A's grid
  file and the rest of the part land with its verdict.

## 2026-11-13: part A, H0

One Opus 5.5 subagent, briefed by the coordinator: the record on the main tree at `e6ef283`, left unstaged for the
coordinator, and part B's tree (the next section). No match, fit or timing.

`adocs/data/S124_sprt.sh` as pinned for part A by the coordinator (the file written 2026-11-12 06:05:46; it lands as
`adocs/data/S124_partA_sprt.sh`) was launched 06:05:54 from `../chesso-s124p2`. Its working tree (mop-up alone, bench
4586026) played its HEAD `7214ce5` (the family at its identity, bench 4707943) **in two segments under DEC-362**, and
ended `SPRT-RUN-DONE rc=0`:

```
SPRT | cand 7214ce5+361ef1a30802 vs ref 7214ce5, 8+0.08, Hash=16, noob_3moves.epd, {0, 5} nElo
Elo | -0.27 +/- 2.95, nElo -0.39 +/- 4.33
LLR | -2.96 (-2.94, 2.94) -> H0
Games | N: 24760 W: 6391 L: 6410 D: 11959, Ptnml [696, 3000, 5004, 2987, 693]
Wall | 11 h 44 m, 2110.0 games/h, forfeits 0
Log | adocs/data/S124_partA_sprt.log
```

`Wall` is the two segments' fastchess `Total Time` summed, 05:53:15 + 05:50:50 = 11:44:05, and its rate N over that
(S296's rule): segment 1 alone 2104.1 games an hour, segment 2 2115.9.

### The two segments (DEC-362 (5))

- **Segment 1**, 2026-11-12 06:05:54 to 11:59:07, console `.tuning/s124a_sprt.console`. **Stopped at 11:59:07 by
  SIGINT to fastchess on the owner's command, the workstation being turned off for the day**, a reason that is not the
  run's reading. fastchess saved its state and exited; the wrapper's `SPRT-RUN-FAILED: exited 1` is that stop. Total
  time 05:53:15. The saved state, `config.json` sha256 `8b8ec2c42b89fb78d0308d16e0686c98d97b0a6c232e32f9c72430289e23ab8e`:
  12388 games, W 3257 L 3162 D 5969, 6194 pairs. The last report, at 12380 games: Elo +2.61 +/- 4.15, LLR 0.69.
- **Segment 2**, resumed 2026-11-13 00:03 by `fastchess -config file=config.json` in `../chesso-s124p2`, ended 05:53:54,
  console `.tuning/s124a_sprt_resume1.console`. Total time 05:50:50. The state it left, sha256 `2d66190039c1b5b4...`
  (`.tuning/coord/S124/partA_resume/config_final.json`).
- One out directory, both segments appended: `.tuning/sprt_s124_20261112_060554/` (`games.pgn`, 24763 games, sha256
  `23ac53f954e5af11...`; `fastchess.log`; `candidate.diff`, blob `361ef1a30802`). The PGN's first 77409849 bytes are
  the PGN at the stop (sha256 `3b677b6d0fa08c4f...`) and `fastchess.log`'s first bytes the copy kept at the stop: the
  resume only appended.

### DEC-362's checks (`adocs/data/S124_partA_segments.txt`, `S124_partA_segments.py`)

- **(1)** The pin did not move: the run's state carries the same seed (20261112060554), book, bounds, control and cap,
  and the two states differ in their statistics alone.
- **(2)** The coordinator's, read after the boot: kernel `7.2.15-76070215-generic`, fastchess alpha 1.8.1
  20260720-daa3ea2, the book, both binaries and the saved state at their recorded sha256 (`adocs/status.md`, 2026-11-13
  00:05). Read again here: the reference `26f526638ee4e05b...`, the candidate's kept copy and `/tmp`'s
  `a5b6bc74cb1855b8...`, the state `8b8ec2c42b89fb78...`.
- **(3) holds.** W + L + D = 12388 = 2 x 6194 pairs, exact; the pentanomial sums to the same pairs. The first report
  after the resume read 12396 games, above the saved count, with the same two names and the same bounds.
- **(4) holds.** Each segment's Elo from its own complete pairs: segment 1 **+2.66, se 2.12** (6194 pairs), segment 2
  **-3.20, se 2.15** (6186 pairs); the difference +5.87, se 3.01, **z +1.95**, inside 2.58. Each side's nodes per
  second from the PGN's move comments, segment 1 to 2: the candidate 1911.5 -> 1933.7 knps (**+1.16 %**), the
  reference 1920.8 -> 1937.6 (**+0.87 %**), both inside 3 %. S101's abort rule on the pooled run: 0 forfeits of 24763
  a side; terminations 15625 adjudication and 9138 normal, none outside `fastchess.sh`'s expected set (its
  `SPRT-RUN-INVALID` census never ran, segment 1's wrapper having died at the stop and segment 2 running fastchess
  directly, so it is read here); no crash, disconnect or illegal move line in either console.
- **(5)** This section and the commit's body.

**How the PGN reproduces fastchess's figures, and the pair written twice.** A game's segment is its `GameStartTime`'s
date, and a segment counts the complete pairs inside it, as fastchess counts. That reproduces fastchess exactly:
segment 1's pentanomial and W/L/D are the state at the stop, segment 2's the final state less it, and the two pooled
the final report. Game 12382 was in flight at the stop and never finished. fastchess resumed numbering from its 12388
counted games, at game 12389, although those 12388 are not games 1 to 12388: games 12389, 12390 and 12391 are written
twice, each copy on the same opening. **Round 6195 (games 12389 and 12390) is complete in both segments and counted in
both**: its first copy is in the saved state (the state less the report at 12380 is rounds 6192 to 6195, W 3 L 1 D 4).
Game 12391's first copy is a half pair, counted nowhere. **So 24763 games are written and 24760 counted**: not counted
are game 12381 (its partner never finished), segment 1's game 12391 (its partner in flight at the stop, both played
again) and game 24761 (its partner in flight at the verdict). Two of the three are the stop's, not the verdict's.

The brief and `status.md` said to drop the first copies, "the last two games written before 2026-11-13", and to take
segment 1 as the first 12388 games of the file. Neither holds as written: the first copies of 12389 and 12390 are file
positions 12387 and 12388 (the last two written are games 12391 and 12386), and they are in the state, so dropping
them makes segment 1 differ from it. The reading above keeps fastchess's accounting; read the brief's way anyway
(segment 1 less round 6195, a DD pair), segment 1 reads +2.66, se 2.12, z +1.95: no figure moves.

### The inspection, before the verdict was read as the record

- **Banner** (segment 1's console): `landing-check: every scale factor at F and mop-up at zero`; candidate `7214ce5
  2026-11-11 + uncommitted changes`, `diff .../sprt_s124_20261112_060554/candidate.diff blob 361ef1a30802`, reference
  `7214ce5 2026-11-11`, `arch native tune off`, padding on both, 8+0.08, hash 16, 12 of 12 cores, `noob_3moves.epd`,
  seed 20261112060554, `elo0=0 elo1=5 alpha=0.05 beta=0.05`, cap 20950 rounds and 41900 games, out
  `.tuning/sprt_s124_20261112_060554`. No `relay`, `A/A CALIBRATION` or load-guard line. `id name`s
  `cand-7214ce5+361ef1a30802 Chesso 7214ce5-dirty native` and `ref-7214ce5 Chesso 7214ce5 native`; `Started game 1 of
  41900`. All as the pin says. The pin's sentence dates itself "2026-11-12 06:10, before a game of part A is played";
  the file was written 06:05:46 and its blob is in the run's `candidate.diff` (06:05:54), so the text predates the
  first game and only its stated minute is late.
- **Binaries.**
  - The reference `../chesso-s124p2/.ref-builds/7214ce5/build/src/chesso` benches **4707943**, written 2026-11-12
    03:10:58 and not since.
  - The candidate: fastchess played `/tmp/chesso-candidate.DIcYIH` in both segments (segment 2 from the kept copy,
    restored after the boot). The kept copy `.tuning/coord/S124/partA_resume/chesso-candidate.DIcYIH`, `/tmp`'s file
    and the worktree's `build/src/chesso` (read 2026-11-13 before part B rebuilt it) are byte-equal, sha256
    `a5b6bc74cb1855b8...`; it benches **4586026**.
  - `git -C ../chesso-s124p2 diff HEAD --binary --full-index`, read before part B reshaped the tree, equals the run's
    `candidate.diff` byte for byte; the staged diff equals `.tuning/coord/S124/S124_partA_cached.diff` (sha256
    `484ac455...`).
- **Crashes, disconnects, illegal moves**: none in either console or in `fastchess.log`, whose three entries are the
  warnings below.
- **Forfeits**: `tools/forfeit_report.py --max-pct 1.0` reads 0 of 24763 for each engine, exit 0.
- **Console warnings**: no PV-past-repetition block in either console; **3 `Incomplete mating PV`**, all the
  reference's (below).
- **Quarters** (`S121_sprt_mate_pvs.py quarters`, over all 24763 games written): **+5.6, -0.4, +0.1, -6.4**, each +/-
  6.2; chi-square 7.22 on 3 degrees of freedom, p 0.07. Each side's nodes per second by the same quarters (the side
  check): the candidate 1919, 1904, 1932, 1935 knps, the reference 1928, 1914, 1937, 1938. Quarters 1 and 2 are segment
  1, 3 and 4 segment 2. The spread is recorded, not attributed: a run stopped at a bound is selected for a stretch that
  moved toward it (DEC-063).
- **Segment 1's dip.** In ten-minute bins every bin of the run reads the candidate between 1888 and 1945 knps but
  three: 2026-11-12 09:50 to 10:20, where the candidate reads 1833, 1781 and 1865 and the reference 1845, 1785 and
  1871, both down alike by up to 7 %, 1061 games started in it. Something shared the machine then; at error level the
  journal holds the desktop's user space at 09:54 and 10:08, and another project's session committed in its own
  repository on this machine at 09:56 (its reflog); that it was the load is inferred. DEC-362 (4) reads per segment and
  holds. **Whether S101's MACHINE clause ("another load starts on it") reaches a load found only afterwards is the
  coordinator's to rule**; nothing here voids the run on it.
- **The dip's sensitivity reading**, asked for by the coordinator; a reading, not a second verdict, the pre-registered
  verdict being the pooled run's (DEC-063). Inside the window [09:50:00, 10:20:00) the candidate read 1826.4 knps and
  the reference 1833.9, outside it 1926.8 and 1933.4, the candidate's rate the reference's -0.41 % and -0.34 %. Every
  complete pair with a game started inside goes, 531 pairs (1062 games): what is left, 23698 games, W 6127 L 6138 D
  11433, Ptnml [674, 2865, 4782, 2854, 674], reads Elo -0.16 +/- 3.03, nElo -0.24 +/- 4.42 and LLR -2.69 at `{0, 5}`,
  short of the -2.94 bound mostly by its count (the pooled proportions at 11849 pairs read -2.84); the dropped pairs
  alone read Elo -2.62 +/- 13.33, z -0.35 against the rest. The LLR is fastchess's normalized model ported from its
  source at the played build, checked first: it gives all 1239 reports of the two consoles to their printed decimals
  and -2.9643 on every pair (`S124_partA_segments.py`).
- **Kernel journal**, 2026-11-12 06:05 to 11:59:30 (boot `39e9c73a`) and 2026-11-13 00:03 to 05:54:30 (boot
  `405a369c`): no kernel entry in either. At error level only user space: in segment 1 `cosmic-notifications` (06:07,
  08:49, 10:05, 10:10), the desktop's panel, greeter, session and `bluetoothd` (09:54, 10:08, 10:25, 11:58) and
  `cosmic-comp` (09:57, 11:58); in
  segment 2 two `cosmic-notifications` lines at 00:04:55. No machine check, OOM, thermal or suspend line.

The run stands, the coordinator's ruling on the dip aside.

### The three `Incomplete mating PV` warnings (`adocs/data/S124_partA_sprt_mate_pvs.txt`)

S296's, S121's and the family's method by their committed scripts, run unchanged from the main checkout; the oracle
DEC-319 (3)'s, Stockfish at 5000000 nodes through python-chess in `TOOLCHAIN.md`'s safe form.

- **All three are the reference's**, two searches in two games, none the candidate's: game 6829 (segment 1), depth 1,
  6 nodes, and game 22079 (segment 2), depths 5 and 6; the reference Black and winning on adjudication in both.
- **No printed distance is shorter than the oracle's**: game 6829 mate 5 against the oracle's mate 5 (`ok`); game 22079
  mate 11 and mate 14 against mate 8 (`longer`); each side the oracle's. DEC-320's deeper reading does not arise.
- Each line is legal and shorter than its distance (1 of 9, 5 of 21, 6 of 27 plies): DEC-122's short-line class, S296's
  shallow-iteration shape; the entry is inferred, not traced.
- Not reproduced: cold at the warning's depth both binaries print cp lines and no mate, and play the game's move; warm,
  the game replayed at the PGN's node counts through the reference prints only complete mate lines.
- Rates: the reference 1.21 lines and 0.81 searches per 10000 games, 2 games of 24760; the candidate 0. Pooled over the
  thirteen earlier runs (the family's and the twelve its record pooled): 14 games in 231720 side-games, 0.60 per 10000;
  one side's 24760 games expect 1.50, and 2 or more has Poisson probability 0.44. A count, recorded, not a finding.

### The verdict, by the pre-registration

**The H0 row executes.** At 8+0.08 mop-up alone is not shown to gain: H0's 0 nElo is preferred to H1's 5 at alpha =
beta = 0.05.

- **Mop-up is recorded as zero at this control and stays at zero.** Nothing was committed, so nothing reverts: no file
  under `src/` or `tests/`, no golden data file and no golden's script of part A is carried (the sort below).
  `achesso`'s `mopup_mg` and `mopup_eg` stay `{0, 0, 0}` as landed, bench 4707943. The measured paste stays
  reproducible as `adocs/data/S124_partA_candidate.diff` (blob `361ef1a30802`, DEC-254).
- **The stopping run's Elo is biased (DEC-063) and is not the effect size**: -0.27 +/- 2.95 at a stop in 24760 games,
  near the 25591 the pre-registration expected with the truth on a bound.
- **The owner's stops on part A did not fire** (part A's section), and are moot on H0. Part A's three reds
  (first-mate, "removing a piece moves the score", the planted bounds) are moot with it.
- **Part B follows** against what has landed, which is nothing: REF stays `7214ce5` (the next section).
- **Whether mop-up ships anyway for its conversions is the owner's** (the question below).

**What H0 leaves unmeasured.** Mop-up's conversions behind the harness's two-sided resignation at 400 cp, which P1's
test read and this pair did not; mop-up at any other control; mop-up with the cells, which the family measured
together and read H0.

### The owner's question on mop-up (DEC-265's form), for the coordinator to carry

**Does mop-up ship anyway, its SPRT recorded as zero, for the conversions P1 measured?**

**Why it is needed.** Part A's pre-registered H0 row records mop-up as zero at 8+0.08 and leaves whether it ships for
its conversions (P1, DEC-358) to the owner. The agents cannot settle it: the two readings measure different things and
the rules let either decide. MEASUREMENT says a play-altering change is decided by SPRT, and also that "a verdict of zero
is recorded as zero, and the feature may still be kept with the reason stated". What each instrument sees:
- **P1** (`adocs/data/S124_p1_*`), over 984 fresh won lone-king starts, labelled won by the tables at a zeroed clock,
  self-played at 100000 nodes a move under the laws with a 100-ply bound: head converts 759, mop-up 862; head alone 10,
  mop-up alone 113, exact one-sided p 1.545e-23, no class the other way. KRvK 157 -> 199 of 200, KRBvK 191 -> 200, KRNvK
  189 -> 200, KQvK 200 -> 200, KBNvK 22 -> 63 of 184, KBBvK (in sample) 102 -> 126 of 126; 21.6 plies to mate on
  average.
- **The SPRT** sees mop-up only where a game reaches its domain under the harness's resignation: `fastchess.sh` ends a
  game at 400 cp held three moves by both sides (S212), and KRvK rows read |E1| about 620, so most lone-king endings are
  adjudicated before mop-up plays a move in them. What it measured is the price paid everywhere else: nElo -0.39 +/- 4.33.
- **The cost**: +0.970 % instructions on `bench` and +0.931 % on `bench 16` (`S124_cost_masks.sh`), every stage-one
  evaluation paying mop-up's domain test. Mop-up's held-out loss on the games' labels reads -0.0000681, worse.

**What each answer implies.**
- **(a) Ship mop-up as P1 fitted it** (`mopup_mg {96, 149, 0}`, `mopup_eg {15, 13, 6}`), the H0 recorded as zero and the
  reason stated as conversion. Changes: one agent rebases part A's tree onto `achesso` and repairs its three fixture reds
  by the options the family's "Reds left" lists; the anchors move (585 -> 820 and the rest), bench 4707943 -> 4586026,
  `specs.md`'s row. Costs: about one agent session and the +0.97 % above, in every search. Risks: a loss in play inside
  the SPRT's interval (its lower end -4.72 nElo) is not excluded; and parts B and C are then measured against a REF that
  carries mop-up, so part B's tree, built now on `7214ce5`, is rebuilt on the new REF before its run (THE PARTS table
  allows REF to carry mop-up). Leaves unmeasured: conversion in games the harness lets play out.
- **(b) Do not ship; mop-up stays at zero, as landed.** Changes: nothing; part B plays as built. Costs: none. Risks: the
  engine keeps failing to convert some won lone-king endings when nobody adjudicates (head converts 759 of 984 starts,
  KBNvK 22 of 184); S129, three to five man tablebase probing, would answer every class P1 tested, but it is conditional
  ("if an independent description exists") and twelfth in the Open list. Leaves unmeasured: the same.
- **(c) Measure conversion in play before deciding**: an SPRT of mop-up alone with the resignation adjudication off, or a
  longer control. Changes: a new pre-registration; a harness change owes a 1000-game A/A first (DEC-143, about 30
  minutes). Costs: up to about 20 h at the cap, before or after part B. Risks: a test chosen after H0 is read; it is a
  different question (conversion in play), stated as one. Leaves unmeasured: nothing of the above, at that control.

**Recommendation: (b).** The project ships what an SPRT shows, the SPRT read the in-harness gain as zero with a measured
cost, and the conversions it cannot see are what S129 would answer exactly; if the owner values conversion where no
tablebase plays, (c) measures it rather than (a) assuming it.

### The trim, the diff and the archive

- **`adocs/data/S124_partA_sprt.log`**: both consoles through one `tools/trim_console.py --summary`, segment 1 (29770
  lines), one plain line `=== DEC-362 BREAK: ...` saying where the stop and the resume fall, then segment 2 (29734
  lines); 59510 lines, 4760757 bytes. No block to drop in either console, so the log is the two consoles byte for byte
  (`cmp` on each part) plus that line and the foot. The warnings sit at its lines 16410, 53038 and 53042. The gate's
  check (`tools/gate.sh`, DEC-220) greps the log for any `Results of cand-7214ce5+361ef1a30802 vs ref-7214ce5` line and
  finds 1239, the two segments' reports under the same names; `tools/ledger.py` reads the commit's block and never the
  log, and its repeated-verdict key (cand, ref, log) differs from the family's. No tool needed a change.
- **`adocs/data/S124_partA_candidate.diff`**: the run's `candidate.diff`, 78302 bytes, `cmp` equal; `git hash-object`
  gives `361ef1a30802d02003187f96225f46a6084e6a53`, the banner's blob.
- **`chesso_S124_partA_sprt_2026-11-13.tar.xz`** in the owner's archive (DEC-235), 36594456 bytes, sha256
  `1678aa5f19a0c2c147baf7ba30105650ce32e37edd619c9d86550f988c8ad221`: both consoles, the out directory (PGN,
  `fastchess.log`, `candidate.diff`) and `.tuning/coord/S124/partA_resume/` (the state at the stop, the final state,
  the console and `fastchess.log` as kept at the stop, the candidate binary, both sums files), 12 files. Built under
  `.tuning/`, `xz -t` and the listing read, every file extracted and `cmp` equal to its original, the sidecar naming
  the bare file; both moved in, `sha256sum -c` read from inside the folder, no conflict copy. The originals stay in
  `.tuning/`.

### What lands with the record, and what does not

Part A's tree held 10 staged files and the pin. Each is sorted by one test: is it true on `achesso`, where mop-up sits at
zero?

| file | | why |
|---|---|---|
| `S124_sprt.sh` as pinned for part A | lands as `S124_partA_sprt.sh` | as played, its blob the one in `S124_partA_candidate.diff`; the family's `S124_sprt.sh` stays |
| `S124_partA_sweep_s170.txt` | lands, labelled | part A's grid, a reading of its tree; in no `--ceilings` command on `achesso` |
| `src/evaluation.cpp` | not | the paste |
| `tests/test_eval_positions.hpp`, `test_evaluation.cpp`, `test_mate_carry.cpp`, `test_mate_pv.cpp`, `test_search.cpp` | not | part A's goldens, its mop-up case and its grid in the ceilings command |
| `S192_anchors.py` | not | a golden's script carrying part A's anchors; part B's tree carries the model with REF's anchors |
| `S124_phase1_plants.patch` | not | its context holds part A's arrays; part B regenerated it |

New with the record: `S124_partA_sprt.log`, `S124_partA_candidate.diff`, `S124_partA_segments.py`,
`S124_partA_segments.txt` and `S124_partA_sprt_mate_pvs.txt`, with `adocs/data/README.md`'s rows. `MANUAL.md` and
`DEV_MANUAL.md` were read: nothing that ships moved, so neither changes.

### Findings beyond the record, not fixed

- **fastchess's resume numbers from its counted games, not from the games played**: a pair the state already holds is
  played again and counted twice, and a pair in flight at the stop is lost (round 6191 here). Harmless at one pair in
  12380, and recorded so the next resume expects it: segment 1's last pairs are not the first N games of the PGN.
- **The resume path skips `fastchess.sh`'s crash and disconnect census**, so its `SPRT-RUN-INVALID` never ran on either
  segment; it is read by hand above. A resume step for the harness (DEC-362's consequences) would carry it.
- The pin's sentence states 06:10 for a text written at 06:05:46 (above).

## 2026-11-13: part B, the candidate

The same subagent. Part B of the bisection: F1's three cells alone, the screen's decided F1 fit, not refit, mop-up at
zero since part A read H0, F3's cells and every other cell at F, `{0, 5}` against `7214ce5`. REF stays `7214ce5`: the
script's guards want REF's `src/` byte for byte the screened tree's plus what has landed, and nothing has. Every reading
with its command is in `adocs/data/S124_partB_goldens.txt`. No fit, match, SPRT or timing.

### The tree

- **Part A's tree saved first**, under `.tuning/coord/S124/`: `S124_partA_final_cached.diff` equals
  `S124_partA_cached.diff` (sha256 `484ac455...`), `S124_partA_final_wt_head_full.diff` equals the run's
  `candidate.diff` (blob `361ef1a30802`), `S124_partA_final_wt_head.diff` beside them, and a tree object of the staged
  index, `partA_tree.sha` (`d5b3c042...`), no ref pointing at it. fastchess's final `config.json` moved to
  `partA_resume/config_final.json` (sha256 `2d661900...`, `SHA256SUMS_final`). No stash, no history touched.
- **Reshaped, not fresh**, as part A was: part A's `src/`, `tests/` and plants patch restored to REF, its grid dropped
  (checked equal to the main tree's copy first), `S192_anchors.py` and `S124_sprt.sh` kept and edited for part B.
- **The paste.** `.tuning/apply_fit.py` over `.tuning/s124/screen/fits/f1/full/r2/fit.hpp` (sha256 `7cdb056b...`, K
  1.2647, the `decided` file's round), then `clang-format` 22 on `src/evaluation.cpp`, since the paste writes every
  array on one line: the only line that differs from REF is `endgame_scale`'s values, **{46, 0, 128, 128, 128, 128,
  128, 128, 128, 20, 128, 128, 128}**, with a comment paragraph over it saying what ships, part A's form. The main
  tree's `.tuning/verify_fit.py` (1190) reads every parameter the fit's before and after; the worktree's copy, at REF,
  still compares 1171 and would not have seen the cells.
- **Staged, 10 files, sha256 `26484f5e6d6d5ef7...`** (`.tuning/coord/S124/S124_partB_cached.diff`):
  `src/evaluation.cpp`; `tests/test_mate_breadth.cpp`, `test_mate_carry.cpp`, `test_search.cpp`,
  `test_tuner_gradient.cpp`; `adocs/data/S170_cases.tsv`, the new `S124_partB_sweep_s170.txt`, `S192_anchors.py` (the
  family's model, REF's anchors), `S124_phase1_plants.patch` (regenerated by context) and `S124_sprt.sh` (part B's
  draft). Nothing unstaged, nothing untracked.
- **`chesso bench` 4707943 in `build/`, `build-tune/` and `build-debug/`, REF's**: the three cells move no node of
  `bench`. `tools/search_bench.py` at 9 and 12 reads the parent's streams node for node. The cells are live: at depth
  1 a lone bishop each on opposite colours reads 31 against REF's 56, and with a pawn more 50 against 173 (the engine's
  own scores, quoted as data).

### Every golden, each by its script

| golden | 7214ce5 | part B | script |
|---|---|---|---|
| `EXACT_FLOOR` | 157; 166 / 156 | **165**: 166 shipping, 157 weakened, so 157 no longer separates `RfpMinPly` 1 (the gate there green at 157); one below shipping, DEC-313 (1)'s rule, a rise inside DEC-299's guard; at 165 the gate is red at 157 | `S156_mined_floor_sweep.py` via `S136_overlay_run.py`, the test file overlaid too |
| `MATE_IN_THREE_FLOOR` | 11; 12 / 11 | **unmoved**: 12 / 11, S083's shape; `red` red on mate-in-two exactness | `S154_floor_margin_sweep.py` |
| `short_line_ceiling` | 2, 13, 4, 1, 3, 3 | **unmoved** with part B's grid (108 cells, 1526 mate lines, 21 short; alone 0, 3, 3, 0, 3, 1); the grid added to the command, the thirteenth | `S203_case_sweep.sh --ceilings` |
| S170 budgets | C 100000, D 1000000 | **C 500000, D 4000000**, the rest unmoved; DEC-299's guard met, so applied, the TSV's header saying so; six of six cases now report a mate line, four before; the case takes 33.6 s against 16.1 | `S170_pick_budgets.sh` |
| `CLAMP_PUSH` | +40 | **+50**: six rows bound, every row 38.29 from the kink, finite differences 8.26e-8; +40 reads 3e-7, past the rule's 2e-7; the clamp case green at 8.26e-8 | `S083_tuner_preconditions.cpp clamp` |
| `mate_probcut_hides` | S101's row at 10, mate in 6 | **re-mined**: S121's row `8/8/1P6/P7/5k2/4p2P/2r5/6K1 b - - 0 60` at **10, mate in 4**, the cheaper of the two runs of one (71457 nodes against S101's row's 120315); Stockfish `#+4` for Black, its line ending in mate, the label `S097_candidates.tsv` held; red under B04 at `REQUIRE( result.mate_found )`, green shipped | `S277_mine_mate_row.py`, guard mode; `S296_oracle.py`; B04 on the export |
| piece anchors, `QUIET_ROOK_EVAL` and `_CHEAP`, the lazy bound, quiet evasion, repetition | 585, 1023; 585, 578; 303; -521; -573 | **unmoved**, 10 of 10 at REF's weights and at part B's: every case is LONE but Re8, whose E1 -88 picks Black's candidate, no cell | `S192_anchors.py`, the family's model |
| S121's, S123's, S125's, S101's, S124's coverage blocks | 19, 4, 2, 6, 9 pairs | **reproduce**, pair for pair | their programs over S083's corpus |
| DEC-316's pair; DEC-356's pair; the gradient case | | **reproduce**; the case 8.60555e-7 at 984, green | `S101_gradient_rows.cpp`; `S124_factor_gradient_rows.cpp`; `test_tuner_gradient` |
| `ADAGRAD_HOLD_STEP`; the gauge walk | 3, onset 6 | **3**, onset 7; every plain shift clears 0.01 | `S310_adagrad_step.cpp`; `S083_tuner_preconditions.cpp walk` |
| `truncation_positions`; `cell_truncation_positions` | | **unmoved** (105 past 2.8, the four the pick takes); **unmoved**, the forced scan's one row at 2.906576 | `truncation_scan`, `S083_truncation_pick.py`; the plants script's forced build |
| `capture_mates`; the killer fence | 8, 8, 10, 12; 9 | **unmoved**, the seven sweeps part A's byte for byte; part B's killer counts the parent's | `S230_mine_r01_row.py depths`; `S122_killer_slots.cpp`, S149's guard |
| the aborted-line cell | line 244 at 150000 | **unmoved**: the rule takes line 244 at 150000, run 130000..170000, 3 of 318 separate | `S294_fallback_cell.py`, MW02 on the export |
| first-mate; `DRIVE_DEPTH`; node budget; ply-2; the extra ply's row; `LATE_CAPTURE_*`; `ALPHA` | | **unmoved**: 9 and 9; 4; 11588 inside [7270, 32512]; 6; mate 4 at 7 to 12; LQ02 7, LQ03 3; -2108 inside -2182..-2001 | `S188_repair_goldens.py`; `S192_node_budget.py`; `S083s_rfp_ply2.py`; `S230_mine_r01_row.py`; `S261_mine_late_capture.py`; `S121_alpha_window.cpp` |
| `LazyEvalMargin` | 275 | **unmoved**: 275 at K_0 1.2171, F1's 1.2647 and the family's 1.3270, the clamp 0.153 % | `tools/margin_census`, `S122_screen.py clamp` |
| defender reading | 88/104 | 88/104, the parent's | `S165_nmp_defender_sweep.py` |

`DEV_MANUAL.md`'s DEC-142 rows for the four that moved are not edited in the part's tree: they follow its landing, if
it lands, as part A's would have.

### The owner's stops (DEC-344 (9)): none fires

- **`EXACT_FLOOR` under 157**: no. The shipping count is 166; the floor is re-derived up, 157 -> 165 (above). A
  falling floor would have been the owner's; a rise is inside DEC-299's guard, as S296's was. **The coordinator may
  prefer to put the rise to the owner, the floor having been the owner's at DEC-343**: reverting the one line puts 157
  back, green, and leaves `RfpMinPly` 1 unseparated by it, `MATE_IN_THREE_FLOOR` not separating either (12 / 11).
- **`MATE_IN_THREE_FLOOR` under 11**: no, 12 shipping.
- **A mate-carry ceiling rising by more than 2**: no ceiling rises.
- **A recurrence on `test_tuner_gradient`'s bound**: no, 8.61e-7 at 984 and both pairs reproducing.

### Phase 1's and phase 2a's plants

- **Phase 1** (`S124_phase1_plants.sh` on a scratch copy, its patch regenerated by context, every added and removed
  line the landed patch's): plant 0 green in every run, every plant red by its own check, as at the family's candidate.
  With cells off F, "the trace reconstructs evaluate() exactly" on the `plants` build sees plants 1, 2 and 3 by itself;
  plant 4 still needs the forced-cell case. `chesso_engine` and `chesso_engine_trace` agree on all 6226944 rows
  unplanted and on plant 11; plant 12 differs on 840136. `test_tuner_box.sh` green unplanted, red on 13 and 14.
- **Phase 2a** (`S124_phase2_plants.sh`, patch unchanged): **as at the family's candidate, blind on plants 1 to 3.**
  `test_audit_design`'s derivative case is red at its precondition (`scales_at_identity` at the shipped weights) on
  every run, plant 0 included, and `feature_audit` computes no identity ("S124's scale factors are off F at these
  weights"). Plant 4 is red by the seed case and plant 5 by the refusal case. The family's finding and its options
  (a) and (b) stand; part B adds no third.

### Reds, both builds

`ctest -L fast -j6`, `CLANG_FORMAT_MAJOR=22`: **60 of 61 in `build/` and in `build-tune/`**, the same one red:
`test_audit_design` "the audit's local form is the smooth score's derivative at the shipped weights", `REQUIRE(
audit_design::scales_at_identity(shipped.data()) )`, the family's "Reds left" 4, not changed. Green at part B that were
red at the family: the first-mate case, "removing a piece moves the score", the planted bounds (mop-up's three, mop-up
being at zero), the en passant precondition (its cell, P=0 d>=2, stays at F in F1), `test_datagen_repetition` and the
gradient case. All three builds without a warning; `./clang-format.sh --check` clean.

### The script and the dry run

`adocs/data/S124_sprt.sh` in the part's tree: `part="B"`, `ref="7214ce5"` as pinned, and the coordinator's bracketed
block back with part B's draft inside it, every `<...>` the coordinator's; nothing else of the header moves. `bash -n`
clean. A dry copy (the block removed, the `exec` an echo) on the staged tree prints `landing-check: every scale factor
at F and mop-up at zero` and `DRY-RUN-WOULD-EXEC env -u CAND ... REF=7214ce5 ... SPRT_ROUNDS=20950 ... ./fastchess.sh`;
no guard refuses. The guards were not re-planted for part B (phase 2b planted part A and part B against the full
candidate). The script itself was not run. `build/` is no older than its sources and benches 4707943; `build-debug/`
is built, Debug, and benches 4707943.

### Not done, and findings

- DEC-141's second tier on part B's tree (the Debug self-play, `tools/gate_extra.sh`) and the cost's reading are the
  coordinator's.
- **If the owner ships mop-up on part A's question**, REF moves and part B's tree is rebuilt on it before its run;
  every reading above is then re-read.
- The worktree's `.tuning/verify_fit.py` is REF's, 1171 parameters, blind to S124's 19; `achesso`'s 1190 copy was used.
  A part reshaped from REF meets this again.
- `S170_pick_budgets.sh`'s D, silent at stride 1 on part A's grid, answers 4000000 on part B's, and `test_mate_carry`
  doubles its time to 33.6 s under the 60 s Release timeout.
- `S124_partB_goldens.txt` and this section sit on the main tree while part B's tree is not committed; part B's grid
  and the rest of the part land with its verdict.
- `touches:` widened by parts A and B: `tests/test_mate_carry.cpp` (each part's grid in the ceilings command),
  `tests/test_mate_breadth.cpp` and `adocs/data/S170_cases.tsv` (part B's floor and budgets).

## 2026-12-01: part B, H0

One Opus 5.5 subagent, briefed by the coordinator: the record on the main tree at `d10092f`, left unstaged for the
coordinator, and S124's close (the next section). No match, fit or timing.

`adocs/data/S124_sprt.sh` as pinned for part B by the coordinator (the file written 2026-11-13 07:20:49; it lands as
`adocs/data/S124_partB_sprt.sh`) was launched 07:20:57 from `../chesso-s124p2`. Its working tree (F1's three cells
alone, bench 4707943) played its HEAD `7214ce5` (the family at its identity, bench 4707943) **in two segments under
DEC-362**, and ended `SPRT-RUN-DONE rc=0`:

```
SPRT | cand 7214ce5+9c54781f5309 vs ref 7214ce5, 8+0.08, Hash=16, noob_3moves.epd, {0, 5} nElo
Elo | -2.69 +/- 4.48, nElo -3.84 +/- 6.39
LLR | -2.98 (-2.94, 2.94) -> H0
Games | N: 11358 W: 2995 L: 3083 D: 5280, Ptnml [372, 1380, 2234, 1350, 343]
Wall | 5 h 24 m, 2100.5 games/h, forfeits 0
Log | adocs/data/S124_partB_sprt.log
```

`Wall` is the two segments' fastchess `Total Time` summed, 04:47:26 + 00:37:00 = 05:24:26, and its rate N over that
(S296's rule): segment 1 alone 2099.1 games an hour, segment 2 2111.4.

### The two segments (DEC-362 (5))

- **Segment 1**, 2026-11-13 07:20:57 to 12:08:21, console `.tuning/s124b_sprt.console`. **Stopped by SIGINT to
  fastchess on the owner's command, the workstation being shut down**, a reason that is not the run's reading. fastchess
  saved its state and exited; the wrapper's `SPRT-RUN-FAILED: exited 1` is that stop. Total time 04:47:26. The saved
  state, `config.json` sha256 `e59ab802ec29f0a1bafc9a3fd18f73cc6a50737fcf10c5f635d593ffec48e7fa`: 10056 games, W 2661
  L 2713 D 4682, 5028 pairs. The last report, at 10040 games: Elo -1.76 +/- 4.75, LLR -2.09.
- **Segment 2**, resumed 2026-12-01 00:29:23 by `fastchess -config file=config.json` in `../chesso-s124p2`, ended
  01:06:22, console `.tuning/s124b_sprt_resume1.console`. Total time 00:37:00. The state it left, sha256
  `16bc569b23fc7313...` (`.tuning/coord/S124/partB_resume/config_final.json`, a copy; the original stays in the
  worktree's root).
- One out directory, both segments appended: `.tuning/sprt_s124_20261113_072057/` (`games.pgn`, 11364 games, sha256
  `2a58f8058a675dce...`; `fastchess.log`; `candidate.diff`, blob `9c54781f5309`). The PGN's first 63109824 bytes (10060
  games) are the PGN at the stop (sha256 `ff8bbfbe32a0d872...`) and `fastchess.log`'s first 32477 bytes the copy kept
  at the stop: the resume only appended.
- Between the segments the machine was booted once more, 2026-11-25 11:19 to 11:57, on the same kernel; the saved
  state and both binaries read their recorded sha256 after it.

### DEC-362's checks (`adocs/data/S124_partB_segments.txt`, `S124_partB_segments.py`)

- **(1)** The pin did not move: the two states carry the same seed (20261113072057), book, bounds, control, cap and
  adjudication, and differ in their statistics alone.
- **(2)** The coordinator's, read after the boot: kernel `7.2.15-76070215-generic`, fastchess alpha 1.8.1
  20260720-daa3ea2, the book, both binaries and the saved state at their recorded sha256. Read again here: the
  reference `26f526638ee4e05b...`, the candidate's kept copy and `/tmp`'s `05bdb5e098cbe700...`, the state
  `e59ab802ec29f0a1...`, the book `2011193b4854...`, `SHA256SUMS` OK.
- **(3) holds.** W + L + D = 10056 = 2 x 5028 pairs, exact; the pentanomial sums to the same pairs. The first report
  after the resume read 10058 games, above the saved count, with the same two names and the same bounds.
- **(4) holds.** Each segment's Elo from its own complete pairs: segment 1 **-1.80, se 2.42** (5028 pairs), segment 2
  **-9.61, se 7.00** (651 pairs); the difference +7.81, se 7.41, **z +1.05**, inside 2.58. **Segment 2 is short**: its
  own 95 % half-width is 13.73 Elo and |z| would reach 2.58 only at a difference of 19.12, so this clause could not
  have seen a moderate change of regime; it holds and says no more. Each side's nodes per second, segment 1 to 2: the
  candidate 1925.6 -> 1908.9 knps (**-0.87 %**), the reference 1935.2 -> 1926.7 (**-0.44 %**), both inside 3 %. S101's
  abort rule on the pooled run: 0 forfeits of 11364 a side; terminations 7450 adjudication and 3914 normal, none
  outside `fastchess.sh`'s expected set (its `SPRT-RUN-INVALID` census never ran, as at part A, so it is read here); no
  crash, disconnect, stall or illegal move line in either console or `fastchess.log`; no kernel entry and no boot inside
  either window; the banner as pinned; 5 h 24 m played against the 40 h. Another load: DEC-363's bins, below.
- **(5)** This section and the commit's body.

**How the PGN reproduces fastchess's figures.** A game's segment is its `GameStartTime`'s date, and a segment counts the
complete pairs inside it; **fastchess's own accounting is the count, and no pair is dropped as a duplicate.** That
reproduces fastchess exactly: segment 1 is the state at the stop, segment 2 the final state less it. fastchess resumed at
game 10057, numbering from its counted games as at part A, and replayed the five of 10057 and up that segment 1 had
written. **Round 5029 (games 10057 and 10058) is complete in both segments and counted in both**, its first copy in the
saved state. Games 10059, 10061 and 10064 were half pairs at the stop, counted nowhere and played again. **Round 5027
is lost**: game 10054 was in flight at the stop and never finished, and the resume began past it, so game 10053 is
written and counted nowhere. 11364 games are written and 11358 counted. Read without round 5029's first copy, segment
1 reads -1.80, se 2.42, z +1.05: no figure moves.

### DEC-363's bins, read before the verdict was written

Each side's nodes per second in ten-minute bins of `GameStartTime`, 34 bins over every game written
(`S124_partB_segments.txt`):
- **No bin is out of line**: none reads either side more than 3 % under the run's rate (1923.7 and 1934.3 knps). The
  lowest is segment 2's first, a partial bin of 29 games at 00:29, the candidate -2.91 % and the reference -2.28 %; the
  next segment 1's last, 12:00, both -1.5 %, when the journal shows the desktop session closing before the shutdown
  (inferred).
  No dip like part A's.
- **The two sides' ratio does not hold exactly.** The candidate's rate is the reference's -0.50 % over segment 1's games
  and -0.93 % over segment 2's; by bin -0.50 % (29 bins, sd 0.19 points) and -1.00 % (5 bins, sd 0.19), a shift of -0.50
  points, z -5.36 over the bins, no single bin past 3 sd of the run's ratio. Small against DEC-362 (4)'s 3 % and on the
  side that pays the factor's gate in every evaluation, but real. Its cause is not established. On `status.md`'s record
  of the day two review agents ran on the machine during segment 2, barred from building while the sentinel stood; the
  coordinator's `claude` process had used 1 min 44 s of CPU over its 47 minutes when read at 01:13, inferred to include
  the reviewers' own work and not their child processes. That they moved the ratio is not shown, nor that the boot
  did. **Whether S101's "another load on the machine" reaches it is the coordinator's to rule**, as part A's dip was
  (DEC-363); DEC-363 voids an asymmetric dip, and this is a half-point asymmetry with no dip. Nothing here voids the run.

### The inspection, before the verdict was read as the record

- **Banner** (segment 1's console): `landing-check: every scale factor at F and mop-up at zero`; candidate `7214ce5
  2026-11-11 + uncommitted changes`, `diff .../sprt_s124_20261113_072057/candidate.diff blob 9c54781f5309`, reference
  `7214ce5 2026-11-11`, `arch native tune off`, padding on both, 8+0.08, hash 16, 12 of 12 cores, `noob_3moves.epd`,
  seed 20261113072057, `elo0=0 elo1=5 alpha=0.05 beta=0.05`, cap 20950 rounds and 41900 games, out
  `.tuning/sprt_s124_20261113_072057`. No `relay`, `A/A CALIBRATION` or load-guard line. `id name`s
  `cand-7214ce5+9c54781f5309 Chesso 7214ce5-dirty native` and `ref-7214ce5 Chesso 7214ce5 native`; `Started game 1 of
  41900`. All as the pin says. The pin's sentence dates itself "2026-11-13 07:25, before a game of part B is played";
  the file was written 07:20:49 and its blob is in the run's `candidate.diff` (07:20:57), so the text predates the first
  game and only its stated minute is late, as at part A.
- **Binaries.**
  - The reference `../chesso-s124p2/.ref-builds/7214ce5/build/src/chesso`, sha256 `26f526638ee4e05b...`, written
    2026-11-12 03:10:58 and not since, benches **4707943**. The main checkout's `.ref-builds/7214ce5/build/src/chesso`
    is byte-equal to it.
  - The candidate: fastchess played `/tmp/chesso-candidate.eP57w4` in both segments (segment 2 from the kept copy,
    restored after the boot). The kept copy `.tuning/coord/S124/partB_resume/chesso-candidate.eP57w4`, `/tmp`'s file and
    the worktree's `build/src/chesso` are byte-equal, sha256 `05bdb5e098cbe700...`; it benches **4707943**: F1's cells
    move no node of `bench`. It differs from the reference where the cells reach: at depth 1, one bishop a side on
    squares of opposite colours, 54 against 177 with one pawn and 76 against 323 with two; knight against bishop -36
    against -24; king and pawn against a lone king 145 on both (the engines' scores, quoted as data). The "31 against
    56" of the part's candidate section was read on a position it does not record, so these are this record's own.
  - `git -C ../chesso-s124p2 diff HEAD --binary --full-index`, read 2026-12-01 after the run, equals the run's
    `candidate.diff` byte for byte; the staged diff equals `.tuning/coord/S124/S124_partB_cached.diff` (sha256
    `26484f5e...`), saved again as `S124_partB_final_cached.diff` with the HEAD diffs and a tree object of the index,
    `partB_tree.sha` (`2fd0c0e5...`), no ref pointing at it.
- **Crashes, disconnects, illegal moves**: none in either console or in `fastchess.log`, whose 67 entries are the
  console's warnings.
- **Forfeits**: `tools/forfeit_report.py --max-pct 1.0` reads 0 of 11364 for each engine, exit 0.
- **Console warnings**: 21 PV-past-a-rule blocks (18 after a threefold, 3 after the fifty-move rule) and **46
  `Incomplete mating PV`**, read below.
- **Quarters** (`S121_sprt_mate_pvs.py quarters`, all 11364 games written): **-10.0, +1.6, +1.0, -3.1**, each +/- 9.1
  to 9.4; chi-square 3.74 on 3 degrees of freedom, p 0.29. Each side's nodes per second by the same quarters: the
  candidate 1926, 1923, 1929, 1916 knps, the reference 1935, 1932, 1942, 1928. Quarters 1 to 3 are segment 1; quarter 4
  holds segment 1's last 1537 games and segment 2's 1304.
- **Kernel journal**, 2026-11-13 07:20 to 12:09 (boot `405a369c`) and 2026-12-01 00:29 to 01:07 (boot `7d354b21`): no
  kernel entry in either. At error level only user space: in segment 1 `cosmic-notifications` at 07:22:52 and, 12:05:43
  to 12:06:18, the desktop's panel applets exiting 137, the greeter, `bluetoothd` and `cosmic-session`; in segment 2
  one `cosmic-greeter` line at 00:30:01. No machine check, OOM, thermal or suspend line.

The run stands, the coordinator's ruling on the ratio aside.

### The 46 `Incomplete mating PV` warnings (`adocs/data/S124_partB_sprt_mate_pvs.txt`)

Part A's method, by the committed scripts run unchanged; the oracle DEC-319 (3)'s, Stockfish at 5000000 nodes through
python-chess in `TOOLCHAIN.md`'s safe form.

- **46 lines, 15 searches, 10 games**: the reference's 43 lines in 12 searches of 8 games, the candidate's 3 in 3 of 2;
  game 10117's four consecutive searches print 33 of them.
- **No printed distance is shorter than the oracle's**, and every side is the oracle's: 92 readings, from the bare FEN
  and with the game's history, 30 `ok` and 62 `longer`. DEC-320's deeper reading does not arise.
- Each line is legal and shorter than its distance: DEC-122's short-line class (DEC-162, S202's), S296's
  shallow-iteration shape among them; the entry is inferred, not traced.
- Cold at each warning's depth, on both binaries: no incomplete line. Warm, each game replayed at the PGN's node counts
  through the warning side's binary: one short line, game 4411's at ply 119, the reference, depth 1, mate 10 with 1 of
  19 plies, the oracle's distance; none elsewhere.
- **Rates: the reference's is not residue.** The candidate 2 games of 11358, the reference 8. Pooled over the fourteen
  earlier runs (part A's and the thirteen it pooled), 16 games in 281240 side-games, 0.57 per 10000: one side expects
  0.65, so the candidate's 2 has Poisson probability 0.14 and the reference's 8 has 4.3e-7. The reference is the binary
  that printed in 2 of part A's 24760 games; what differs is the games. **Nine of the ten games are resignations against
  the candidate that waited for the candidate's own report**, by 1 to 87 plies, seven of the ten ending in a cell F1
  scales, 121 to 258 plies long. Inferred, not traced: F1's scaled report keeps lone endings on the board while the
  reference searches mates in them, and the class those searches print is counted per game. No distance is wrong.

### The adjudication reading, `2026-12-01_plan_adversarial-F05` (`adocs/data/S124_adjudication.txt`)

Asked by the plan review: a term that scales the reported endgame score changes when its own games are adjudicated.
Over the family's, part A's and part B's PGNs, every game written; a reading, not a verdict.

| run | games | resignation | draw rule | played out | resignations the candidate's way | its score, played out |
|---|---|---|---|---|---|---|
| family | 3310 | 1770 (53.5 %) | 432 (13.1 %) | 1108 | 822, 46.4 % | 0.5000 |
| part A | 24763 | 12801 (51.7 %) | 2824 (11.4 %) | 9138 | 6389, 49.9 % | 0.5002 |
| part B | 11364 | 6079 (53.5 %) | 1371 (12.1 %) | 3914 | 2997, 49.3 % | 0.4999 |

- **Every run's result is made by its resignations.** Games played out are draws but for six mates in 39437.
- **With F1 live, the resignations the candidate loses wait for its own report; those it wins do not.** In
  resignations the reference won, the candidate was the last to reach -400 cp in 2177 of 3082 in part B, by 4.9 plies
  when it was, against 4200 of 6412 and 2.2 plies in part A; in games ending in an F1 cell (either side strong), 482 of
  641 and **13.6 plies** against 597 of 1030 and **2.4**; the family 257 of 264 and 15.2. In resignations it won, its
  own wait is 1.8 to 2.1 plies in both parts. Only the candidate's evaluation differs between parts A and B.
- Games ending in an F1 cell: 21.7 % of part B's, the candidate 0.458 over them; 17.9 % of part A's, 0.495; the family
  23.0 %, 0.382. More end by the fifty-move rule (18.7 % against 13.6 %).
- **What it does not show**: whether any result changed (a delayed resignation that still came kept its result; one
  that ended in a draw by rule changed it in the candidate's favour, and the PGN cannot say which), so neither the size
  nor the sign of the instrument's effect on the verdict; the cell the engine used (the PGN holds no stage-one score,
  so "in an F1 cell" is a superset); and an effect size, the subsets being selected by play that differs between the
  runs. F1's worth where nobody adjudicates would take a run with the resignation off.
- The port of `endgame_cell()` is checked: its cells equal the engine's for each side on every final position of the
  three runs (`S124_cell_check`, 0 differences from the walk and the trace), and the engine's own pick at the landed
  weights puts 1530 of part B's final positions in an F1 cell, 2173 of part A's and 422 of the family's, against the
  superset's 2465, 4425 and 760.

### The verdict, by the pre-registration

**The H0 row executes.** At 8+0.08 F1's three cells alone are not shown to gain: H0's 0 nElo is preferred to H1's 5 at
alpha = beta = 0.05.

- **F1's cells are recorded as zero at this control and stay at F.** Nothing was committed, so nothing reverts: no file
  under `src/` or `tests/`, no golden data file and no golden's script of part B is carried (the sort below).
  `achesso`'s `endgame_scale` stays at 128 in every cell as landed, bench 4707943. The measured paste stays
  reproducible as `adocs/data/S124_partB_candidate.diff` (blob `9c54781f5309`, DEC-254).
- **The stopping run's Elo is biased (DEC-063) and is not the effect size**: -2.69 +/- 4.48 at a stop in 11358 games.
- **The owner's stops on part B did not fire** (part B's candidate section) and are moot on H0; part B's one red,
  `test_audit_design`'s first case at its precondition, is moot with it.
- **Part C is not played (DEC-364)**: the pre-registration's H0 row named part C next; DEC-364, written before this
  verdict, stops the bisection at part B unless it read H1. S124 closes (the next section).

**What H0 leaves unmeasured.** F1 at any other control; F1 where nobody adjudicates (the reading above); F1 with F2,
which the family measured together with mop-up and read H0; F2 alone.

### The trim, the diff and the archive

- **`adocs/data/S124_partB_sprt.log`**: both consoles through one `tools/trim_console.py --summary`, segment 1 (24213
  lines), one plain line `=== DEC-362 BREAK: ...` saying where the stop and the resume fall, then segment 2 (3296
  lines); 27518 lines, 2224895 bytes. The 21 PV-past-a-rule blocks (84 lines) are dropped and counted at the foot; each
  part is `cmp` equal to its console through `trim_console.py` alone. The mating-PV warnings sit at its lines 7014 to
  23576 and 24389 to 26901. The gate's check greps the log for `Results of cand-7214ce5+9c54781f5309 vs ref-7214ce5`
  and finds 568, the two segments' reports under the same names; `tools/ledger.py`'s repeated-verdict key (cand, ref,
  log) differs from the family's and part A's.
- **`adocs/data/S124_partB_candidate.diff`**: the run's `candidate.diff`, 64808 bytes, `cmp` equal; `git hash-object`
  gives `9c54781f530949989bb0ca7f649b52da879e2df8`, the banner's blob.
- **`chesso_S124_partB_sprt_2026-12-01.tar.xz`** in the owner's archive (DEC-235), 17594988 bytes, sha256
  `a1d07c6106dc5edc0b4f090ec77112eb2a487ab21716e070632c0bbdc88e5fd0`: both consoles, the out directory (PGN,
  `fastchess.log`, `candidate.diff`) and `.tuning/coord/S124/partB_resume/` (the state at the stop, the final state, the
  console and `fastchess.log` as kept at the stop, the candidate binary, both sums files), 12 files. Built under
  `.tuning/`, `xz -t` and the listing read, every file extracted and `cmp` equal to its original, the sidecar naming the
  bare file; both moved in, `sha256sum -c` read from inside the folder, no conflict copy. The originals stay in
  `.tuning/`. None of S124's three archives holds the reference binary; its copies are the two
  `.ref-builds/7214ce5/`.

### What lands with the record, and what does not

Part B's tree held 10 staged files and the pin. Each is sorted by one test: is it true on `achesso`, where every cell
sits at F?

| file | | why |
|---|---|---|
| `S124_sprt.sh` as pinned for part B | lands as `S124_partB_sprt.sh` | as played, its blob (`d08cfb39...`) the one in `S124_partB_candidate.diff`; the family's `S124_sprt.sh` stays |
| `S124_partB_sweep_s170.txt` | lands, labelled | part B's grid, a reading of its frozen build (its header says so), blob `489568e8...`; in no `--ceilings` command on `achesso` |
| `src/evaluation.cpp` | not | the paste |
| `tests/test_mate_breadth.cpp`, `test_mate_carry.cpp`, `test_search.cpp`, `test_tuner_gradient.cpp` | not | part B's goldens: `EXACT_FLOOR` 165, its grid in the ceilings command, `mate_probcut_hides` re-mined, `CLAMP_PUSH` +50 |
| `adocs/data/S170_cases.tsv` | not | part B's budgets, C 500000 and D 4000000 |
| `S192_anchors.py` | not | a golden's script with the family's model; landing a tool change is the step's that next frees the cells |
| `S124_phase1_plants.patch` | not | regenerated by context for part B's arrays; `achesso`'s copy still does not apply past `5048611` (the family's finding) |

New with the record: `S124_partB_sprt.log`, `S124_partB_candidate.diff`, `S124_partB_segments.py` and `.txt`,
`S124_partB_sprt_mate_pvs.txt`, `S124_adjudication.py` and `.txt`, with `adocs/data/README.md`'s rows; the README's
rows for `S124_partA_goldens.txt` and `S124_partB_goldens.txt` now say never shipped. `S124_partB_segments.py`
imports part A's reader, statistics and LLR port from `S124_partA_segments.py` and leaves that file as committed.

### Findings beyond the record, not fixed

- **The instrument and the term interact** (the adjudication reading): a part that scales the reported endgame score
  delays its own losing resignations under `fastchess.sh`'s two-sided rule. Recorded for S126, whose refit moves the
  same cells; no rule changes here.
- **fastchess's resume, again**: the round completed after the last state save is counted twice (5029) and the round in
  flight at the stop is lost (5027), as part A's finding said to expect. The resume path still skips
  `fastchess.sh`'s census; no step gives the harness a resume yet (DEC-362's consequences), and `DEV_MANUAL.md`
  describes none.
- The pin's sentence states 07:25 for a text written at 07:20:49, and keeps the removed bracket's closing `]`; the
  script's usage line still names the family's console. As played, so as landed.
- The ratio shift across the stop (DEC-363's bins above), the coordinator's to rule.

## 2026-12-01: S124 closes (DEC-364)

Part B read H0, so by DEC-364, written before its verdict, **part C is not played and S124 completes with the family at
its identity**. Mop-up stays at zero (DEC-365).

### What S124 leaves in the tree

- **The family's code at its identity** (DEC-350, landed 2026-11-06, `No functional change`): `endgame_cell()`,
  `scaled_taper()`, `mopup_counts()` and `mopup_terms()` in `src/evaluation.cpp`, the thirteen factors at 128 and
  mop-up's six weights at zero, gated by `endgame_scale_live` and `mopup_live` out of the search's `evaluate_cheap()`,
  so no node moves (INV-6, `adocs/data/S124_inv6.txt`, bench 4707943) and nothing is paid; marked `[[maybe_unused]]`
  for clang since S340.
- **The tuner's 19 columns**, `PARAM_COUNT` 1190: groups `mopup` and `endgame_scale`, parts `endgame_scale.f1` to
  `.f3`, the box, the factor's exact, smooth and gradient forms, the trace's two candidate cells; `feature_audit`'s
  columns and local form, and the headers of `truncation_scan` and `eval_spread`; their tests (the walk over
  `tests/test_endgame_positions.hpp`, the factor's gradient case, the cell truncation rows, the trace's refusal case).
- **P1's instrument**: `adocs/data/S124_p1.py` on `tools/spsa_driver.py`'s `Config`, with P0's conversion test
  (`S124_p0.py`, `S124_conversion.py`), described in `DEV_MANUAL.md` as the form for the next evaluation SPSA.
- **The screen's tools and readings**: `S124_screen.sh` and `S124_screen.py`, the tablebase guard (`S124_tb_probe.py`,
  `S124_guard.py`), `S124_screen_F1.txt`, `_F2.txt`, `_F3.txt` and the decided F1 + F2 fit with its log and K
  (`S124_screen_f1_f2_fit.hpp`, `.log`, `_k.refit`); the phase 1 and phase 2 plants scripts.
- **The three SPRTs' records**: each log, played diff, mating-PV reading and script as played; the two parts' segment
  readings; the A/A of 2026-11-12; the adjudication reading.

### What S124 measured

```
SPRT | cand 7214ce5+632626a385c6 vs ref 7214ce5, 8+0.08, Hash=16, noob_3moves.epd, {0, 5} nElo
Elo | -13.23 +/- 8.24, nElo -19.03 +/- 11.84
LLR | -2.95 (-2.94, 2.94) -> H0
Games | N: 3310 W: 822 L: 948 D: 1540, Ptnml [122, 428, 632, 400, 73]

SPRT | cand 7214ce5+361ef1a30802 vs ref 7214ce5, 8+0.08, Hash=16, noob_3moves.epd, {0, 5} nElo
Elo | -0.27 +/- 2.95, nElo -0.39 +/- 4.33
LLR | -2.96 (-2.94, 2.94) -> H0
Games | N: 24760 W: 6391 L: 6410 D: 11959, Ptnml [696, 3000, 5004, 2987, 693]

SPRT | cand 7214ce5+9c54781f5309 vs ref 7214ce5, 8+0.08, Hash=16, noob_3moves.epd, {0, 5} nElo
Elo | -2.69 +/- 4.48, nElo -3.84 +/- 6.39
LLR | -2.98 (-2.94, 2.94) -> H0
Games | N: 11358 W: 2995 L: 3083 D: 5280, Ptnml [372, 1380, 2234, 1350, 343]
```

The family (F1, F2 and mop-up, `7f3acee`), part A (mop-up alone, `390a043`) and part B (F1's three cells alone, this
record), 18 h 44 m of play in all. Beside them: the screen (F1 and F2 kept on held-out loss, F3 refused by the
tablebase guard), P1 (mop-up converts 862 of 984 tablebase-won lone-king starts at 100000 nodes within 100 plies
against head's 759; KBNvK 63 of 184), the cost (+1.112 % instructions for the factor, +0.970 % for mop-up, +1.969 %
both), and the adjudication reading.

### What is not measured

- **F2 alone**: recorded as not measured, not as zero (DEC-364). Nothing played speaks for it; the screen kept it.
- F3: refused by the guard and never played.
- Mop-up's conversions in play the harness does not adjudicate (DEC-365), and F1's worth there (the adjudication
  reading).
- Any part at another control; the cells refit with every other constant free.

### What lapses

- **The candidate trees' reds and golden moves.** The family's seven reds (the gradient case, first-mate, "removing a
  piece moves the score", the en passant precondition, `test_audit_design`'s first case, the repetition precondition,
  the planted bounds), part A's three, part B's one, and every golden a candidate tree re-derived (the family's
  anchors, coverage blocks and the rest of its DEC-142 rows; part A's anchors; part B's `EXACT_FLOOR` 165, `CLAMP_PUSH`
  +50, `mate_probcut_hides`' new row and S170 budgets) lapse with the trees that carried them. `achesso`'s goldens
  stand as landed.
- **The owner's two stops on the family** (`C_mate7_depth11`'s ceiling 4 -> 10, `test_tuner_gradient`'s bound) were
  moot on its H0 and did not fire on either part.
- **Part C's pre-registration** in `S124_sprt.sh`, and part A's question to the owner, which DEC-365 answers.
- The trees' diffs stay in `adocs/data/` (`S124_candidate.diff`, `S124_partA_candidate.diff`,
  `S124_partB_candidate.diff`), each rebuilds its candidate on `7214ce5`.

### What S126 inherits

- **The thirteen cells and mop-up's six as free parameters**, at 128 and zero on `achesso`, in the tuner's columns
  today (DEC-364, DEC-365, DEC-367).
- **The screen's decided fits as readings, not seeds to trust**: the family they came from lost and both parts read
  zero. F1's alone, `endgame_scale {46, 0, 128, ..., 20, 128, 128, 128}` at K 1.2647
  (`../chesso-s124p2/.tuning/s124/screen/fits/f1/full/r2/fit.hpp`, sha256 `7cdb056b...`, in that worktree alone; its
  three cells are in `S124_partB_candidate.diff`); F1 and F2's, `{45, 0, 9, 29, 81, 114, 86, 128, 123, 19, 128, 128,
  128}` at K 1.3248 (`S124_screen_f1_f2_fit.hpp`); F3's refused fit; P1's mop-up vector (`S124_p1_final.txt`).
- **`test_audit_design`'s first case and `feature_audit`'s refusal at cells off F**: met on `achesso`, where every
  cell is at F, and red again the moment a refit moves one; the family's option (b), a design for cells off F, is S126's to
  take or rule (the family's "Reds left" 4).
- **The adjudication reading**: a refit that scales the reported endgame score is read by an instrument that
  adjudicates on it.
- Still open under DEC-171: `S124_phase1_plants.patch` does not apply past `5048611`, the coordinator's step.

### The accepts, clause by clause

- "an SPRT verdict, recorded whatever it is": **holds**, three, each H0 (above).
- "the factor scales **only the endgame half**": **holds**: E1, stage one's endgame value with the material in it,
  inside the one taper (DEC-350 (1)); stage two and its clamp untouched.
- "each case ... screened separately before the family's one SPRT (DEC-259)": **holds as amended by DEC-350**: the
  cells screened in three parts, F1 to F3, on held-out loss; mop-up by P1's SPSA on conversion (DEC-350 (4), DEC-358);
  no specialised endgame beyond the cells (the research pass, "none beyond the cells").
- "a case the corpus barely holds is screened on a tool-labelled position set": **holds as amended by DEC-350**: the
  tablebase guard on every part's rows of five men or fewer (it refused F3), and P0's and P1's tablebase-labelled starts.
- "mop-up is shown to convert ... within a move bound stated before the run": **holds**: P1, 862 of 984 fresh starts
  within the 100-ply bound, KBNvK 63 of 184 said as it is. Shown, not shipped (DEC-365).
- "every constant is fitted (DEC-084)": **holds for every value measured**: the cells by the screen, mop-up by SPSA, no
  seed from another engine (F is DEC-134 form (b)). What ships is the identity, at which no constant acts (INV-6),
  because each fitted value lost or was not played (DEC-364, DEC-365); that is recorded, not repaired.
- "the existing insufficient-material draw detection is not duplicated ... and the step says how the two divide":
  **holds**: LONE is the cells' first test and holds every position the detector calls dead, which the search draws
  before `evaluate()` (phase 1, "The design as built").
- The amendment's bisection (DEC-259 (c)): **stopped at part B by DEC-364**, recorded rather than played.

### Documents

- `DEV_MANUAL.md` and `MANUAL.md` read: neither changes. What `DEV_MANUAL.md` says of S124 (the clang note, P1's
  instrument as the form for an evaluation SPSA, the tuner's 1190, the factor's gradient case, the trace and the
  audit's columns) describes code that stays; it states no shipped fit and no pending part. `MANUAL.md` names no
  evaluation number and no S124 option.
- `adocs/specs.md`: the wording below, the coordinator's.

### Draft wording for specs.md, the coordinator's

- The `evaluation` row: in place of "its fitted family read H0 on 2026-11-12, Elo -13.23 +/- 8.24 over 3310 games, an
  early stop (`adocs/data/S124_sprt.log`), so nothing of the fit shipped and its bisection, mop-up first, is pending":
  "its fitted family read H0 on 2026-11-12 (Elo -13.23 +/- 8.24 over 3310 games, `adocs/data/S124_sprt.log`), mop-up
  alone H0 on 2026-11-13 (-0.27 +/- 2.95 over 24760, `S124_partA_sprt.log`) and F1's three cells alone H0 on
  2026-12-01 (-2.69 +/- 4.48 over 11358, `S124_partB_sprt.log`), each an early stop; F2's ten cells were not measured
  alone, so nothing of any fit ships and S124 closed with the family at its identity, its thirteen factors and mop-up's
  six left to S126's refit (DEC-364, DEC-365)".
- The `absent, evaluation` row: after "S124's 19 -- the thirteen factors at 128 and mop-up's six at zero, in no
  expression --", add "and so since S124 closed on three H0 verdicts (DEC-364)".

### S124's worktrees, read and not removed

- **`../chesso-s124p2`** (branch `s124p2` at `7214ce5`, on `achesso`; 2.3 GB). Saved first under
  `.tuning/coord/S124/`: the staged diff as `S124_partB_final_cached.diff` (`cmp` equal to the recorded
  `S124_partB_cached.diff`, sha256 `26484f5e...`), the HEAD diffs (`S124_partB_final_wt_head_full.diff` is the run's
  `candidate.diff`, blob `9c54781f5309`), a tree object of the index (`partB_tree.sha`), fastchess's final state
  (`partB_resume/config_final.json`). Gitignored and **not elsewhere**: the screen's work under `.tuning/s124/screen/`
  (35 MB; its readings `read/F1.txt` to `F3.txt` and the F1 + F2 fit `c56cd322...` are in `adocs/data/`, but F1's
  decided fit `fits/f1/full/r2/fit.hpp`, `7cdb056b...`, F3's `fits/f1_f2_f3/full/r5/fit.hpp`, `5f64f240...`, every
  other round's and quarter's fit, the guard's census files and the screen's logs are not); part B's frozen tune build
  and libraries under `.tuning/s124/pb/bin/` (its `chesso` is the kept candidate); the scratch of phase 2a, phase 2b,
  part B's goldens and the family's cost builds (`.tuning/s124p2/`, `.tuning/s124/p2b/`, `pb/`, `cost_masks/`, about
  940 MB, mostly build copies, their readings in `adocs/data/`). Rebuildable or held elsewhere: `build/`, `build-tune/`,
  `build-debug/`, `books/` (byte-equal to the main checkout's), `.ref-builds/7214ce5/` (a nested worktree, 258 MB; its
  reference binary is byte-equal to the main checkout's `.ref-builds/7214ce5/build/src/chesso`).
- **`../chesso-s124spsa`** (branch `s124p1spsa` at `54c892d`, on `achesso`, clean; 1.1 GB). P1's evidence that
  `adocs/data/` holds is byte-equal to the run's (`p1.log`, `final.txt`, `setup.json`, `select.txt`, the four
  conversion tables, the trajectory). **Not elsewhere**: `.tuning/s124/p1/run/` (`run.json`, `checkpoint.json`, 150
  iteration files), `train.tsv`, `test/fresh.tsv`, `test/kbb_train.tsv`, `logs/` and `bin/` (P1's final and head
  binaries, `b10455a6...` and `a2404865...`), about 10 MB; the rest is build copies (`.tuning/s124p1/`, `scratch/`,
  `build/`).
