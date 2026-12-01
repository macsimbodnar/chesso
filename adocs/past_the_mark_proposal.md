# What follows the 3000 mark: a costed proposal — 2026-12-01

S343, closing `2026-12-01_plan_adversarial-F03`. Written while S267's gauntlet
held the machine: nothing was built or run for it. **It proposes and decides
nothing.** DEC-054, DEC-175 and DEC-179 are the owner's and stand as they are;
S029 stays parked until the owner rules. It is meant to be read beside S267's
reading, and DEC-366 (3) (a) puts the phase question to the owner with it in
hand if that reading is 3000 or more.

**The reading, added 2026-12-01 after S267 closed.** S267's drift point
against `1680439` read G = +334.88 +/- 18.89 where the gate needs 232, and its
anchor mean R = 3043.1 with h = 29.8 over six anchors at 10+0.2 (DEC-370:
Stash v21.0 left out on its forfeit rate): DEC-366 (3)'s outcome (a). It is a
dated reading and not the 3000 claim, which stays S152's. DEC-371 then fixed
S126's design and price, and DEC-372, by the coordinator on the owner's
delegation, applied outcome (a) and summarised section 7: C1, C2 and C4 stay
the owner's and undecided; C3 (a), C5 (b) and (c) taken; C6 (a), C7, C8 (a)
and C9 (a) recorded as unchanged. The text below was written before the
reading; where it spoke of the reading as future it now points here. After
the fast check C6 was split: C6 is now the data policy alone, and the node
budget is its own choice, C6n, open.

Read with it: `adocs/data/2026-09-27_nnue_training_preparation.md` (the
literature pass this builds on, sections 3 and 4, and its source list).
This document does not repeat that pass; it prices it on this machine's
measurements and turns it into choices.

**How figures are marked.** *Measured*: a run on this workstation, named where
it is recorded. *Arithmetic*: mine, from measured inputs named beside it.
*Guess*: no measurement exists; the cheapest one that would replace it is in
section 9. Published figures are reported figures: they say what to try and
never what will happen here (DEC-019). No position, move or game is judged
anywhere in this document.

**Provenance.** No source file, table, network, weight file or data set of
any other project was opened. Sources are documentation, release notes, papers,
wiki pages and forum posts, each named with its licence in section 10. No
other engine's tuned constant appears here, not even as an example (DEC-016,
DEC-084 as amended by DEC-105, DEC-104, DEC-221). Ratings of other engines are
quoted as list readings, which is what they are.

---

## 1. The answer, short

1. **Where things stand.** The plan's only target is 3000 on the CCRL Blitz
   1CPU list, without a network (DEC-071, DEC-179). The last list reading was
   2766 (S240, 2026-09-27); the drift arithmetic put the engine near 3010
   (F01); S267's gauntlet read it on 2026-12-01 (the reading above, DEC-366).
   The end goal is the top of that list, which on the list S267's preflight
   fetched stands at **3791**. The
   distance is about **790 points**, and the highest hand-crafted engine the
   record names reads 3565 (section 2).
2. **Recommendation.** On outcome (a), which S267 read: record the phase
   transition as a decision (choice C1), un-park the network in the agent lane
   at once (C2), keep the machine on S126 (the full refit, already next by
   DEC-366 (a)), and build the network's pieces beside it. The first network
   is small, trained by the owner on this engine's own self-play at a low node
   budget, and played against the hand-crafted evaluation by SPRT. Parallel
   search stays where DEC-175 put it.
3. **Price to the first network's verdict**, beyond what the plan already
   holds: about **18 to 44 machine-hours** (section 6). That is **6 to 15
   days** at the 3 hours a day the record shows (F09) and **1 to 2.5 days** at
   18 hours a day. Under DEC-372 (3) the machine plays S126 and then S152's
   claim first, so the calendar to that verdict also contains them: about
   **36 to 165 machine-hours** in all, **12 to 55 days** at 3 hours a day and
   **2 to 9** at 18 (*arithmetic*, section 6). To the band where published
   own-data network lineages reach 3300 to 3500: about **230 to 680
   machine-hours** more, **2.5 to 7.5 months** at 3 hours a day, **2 to 5.5
   weeks** at 18. The top itself is beyond what one six-core machine has
   priced in the record.
4. **Ten choices** for the owner, in section 7: C1 to C9 and C6n, the node
   budget split from C6; the phase transition first. Three block every
   network step past the code itself: the trainer and its dependencies (C4),
   storage (C5), and the node budget (C6n). The data policy (C6) blocks
   nothing while it stays as DEC-002 has it.
5. **The weakest figures** are the low-budget datagen rate (extrapolated, not
   measured), the network's inference cost (arithmetic, no prototype), and
   the trainer's run time (a guess). Each has a cheap measurement that would
   firm it (section 9); the trainer's is Net 0's run, which is the owner's.

---

## 2. Where the project stands, and the distance to the top

**The mark.** DEC-258 (1): met when S152's anchor-mean point estimate at
10+0.2 reads 3000 or more. DEC-366 (3) states three outcomes before a game:
(a) at or above 3000, the phase question goes to the owner with this
document; (b) within the half-width below, S126 and S127 run and the gauntlet
is read again; (c) short by more, S126 and S127 then the evaluation tail.
DEC-369 makes the reading exact. This document matters under (a); under (b)
or (c) its building steps can still be started in the agent lane, which is
the owner's call (C2). S267 read (a) (DEC-370, DEC-372 (1)): a reading, not
the claim.

**The list today.** Read from the copy S267's preflight fetched on
2026-12-01 (`.tuning/coord/S267/check_gauntlet_20261201_025221/ccrl_check.html`,
untracked; the page's own line: computed November 28, 2026), with the same
extraction S264 recorded:

| reading | value |
|---|---|
| 1CPU entries | 2706 |
| at or above 3000 | 1102 |
| at or above 3400 | 544 |
| at or above 3600 | 260 |
| the top 1CPU entry | Stockfish 19, **3791** +/-10 |
| the top entry of any configuration | Reckless 0.9.0 8CPU, 3810 |

**Lineages the record already names, on the same list.** These are list
readings of release versions, each release carrying more than its network,
so they are directions and not forecasts (DEC-019):

| lineage | last version without a network | first with one | later |
|---|---|---|---|
| Leorik (MIT) | 2.5: 2918 | 3.0: 3266, a single-hidden-layer perspective net of S029's shape on 622 M own self-play positions (release note) | 3.1: 3424; 3.2: 3489 (more than 6 B positions, per the 2026-09-27 pass) |
| Stockfish (GPL-3.0) | 11: 3564 | 12: 3656 | 19: 3791 |
| Viridithas (engine AGPL-3.0, nets CC0) | -- | -- | 20.0.0: 3749; every net trained "exclusively on its own self-play games" (README, via the 2026-09-27 pass) |

`adocs/specs.md` records the hand-crafted ceiling the other way: engines one
version before their first network read 3565, 3482, 3356 and 3346. So a
hand-crafted engine can go well past 3000, and every lineage the record
names went further with a network than without one. Viridithas is the record's
existence proof that own data alone reaches within about 40 points of the
top.

**What the hand-crafted route is yielding now.** The five evaluation families
taken for their published price read +19.26 to +49.19; the two cheap ones
+5.88 and -0.66; the first of the tail -13.23 (F06). The three left (S102's
screen, S266, S133) each forecast about zero in their own files. S126, the
refit, is the one large number left on that route (F04, DEC-367).

---

## 3. The network

### 3.1 What exists toward it

- **The hook.** Every piece change in `make_move` goes through
  `src/bitboard.cpp` `add_piece`, `remove_piece` and `move_piece`, which call
  `src/eval_tables.hpp` `eval_add_piece` and `eval_remove_piece` to keep four
  scalar accumulators (material, the packed piece-square pair, phase) in
  `board_t`. `src/bitboard.cpp` `unmake_move_impl` reverses them by calling
  the same two functions directly: cheap for four numbers. A network's
  accumulator is two vectors of N 16-bit integers; reversing them that way
  doubles the work per node. `CLAUDE.md`'s design is the other one: the
  accumulator lives per ply in the search stack, make writes the child's slot
  from the parent's, unmake pops it and does nothing else. Nothing of that
  per-ply stack exists yet.
- **The oracle.** `src/bitboard.cpp` `eval_accumulators_match` is INV-4's
  check, asserted on every make and unmake in Debug and run by
  `test_invariants` over 2.1 M make and unmake calls in every build. The
  network's "incremental equals refresh" check (S029's accepts) is the same
  test with a wider value.
- **The data pipeline.** `tools/datagen`: fixed-node self-play, random opening
  plies, adjudication, the quiescence-leaf walk (S082), the law-correct
  repetition rule (S331, DEC-349), filters that print their own cost,
  `fen result score phase` rows in TSV. `tools/corpus_split.py` splits by game.
  The archive rule (DEC-183, DEC-235).
- **The fitting machinery.** `tools/tuner`: the project's own Adam and AdaGrad
  (`tools/tuner_optimiser.hpp`), the by-game held-out split, the win-probability
  target with a fitted scale (`tools/tuner_target.hpp`). It fits 1214 linear
  and lightly nonlinear constants; it is not a network trainer, but its split,
  target and held-out discipline are what a trainer reuses.
- **One admissible corpus already on disk.** S122's regenerated pool,
  `.tuning/s122/corpus/`: 150000 games of this engine at 100000 nodes a move
  under the law-correct rule, **18786043 root rows**, 1.4 GB of TSV per view
  (measured, its `generate.log`). Old enough to be a weaker engine's games,
  and it carries F06's rare label defect (3.4 below); good enough for the
  owner's first training run, a pipeline-check net, at zero datagen cost.
- **The hardware** (`.moltke.local.md`, the 2026-09-27 pass, `df`):
  i7-8700K, 6 cores and 12 threads, AVX2 without AVX-512 or VNNI; 15 GB RAM;
  NVIDIA RTX 5070 Ti, Blackwell, 16 GB; 449 GB on `/`, 98 % used, with
  `.tuning/` holding 40 GB. **Free space is a dated reading and falls as runs
  write: 13 GB on the morning of 2026-12-01, 9.6 GB at 14:51 the same day**
  (`df -h`). No PyTorch or numpy in `~/.venv/chess`.

### 3.2 The candidate architectures

All three are described from published descriptions only (CPW *NNUE*, CC
BY-SA 3.0, which credits Nasu's 2018 shogi paper as the origin; `bullet`'s
documentation, MIT; Leorik's release notes, MIT repository). Widths, scales
and every other number in them are chosen here by held-out loss and decided
by SPRT, never taken from a project (DEC-105).

**Net 0, the pipeline check: `(768 -> n) x 2 -> 1`, n small (tens).**
- *What it is.* 768 binary inputs per perspective (two colours, six piece
  types, 64 squares), one hidden layer of n units per perspective, the two
  halves combined with the side to move first, one output (CPW *NNUE*'s
  perspective form; `bullet`'s documentation: "Just start with basic 768
  inputs").
- *Why.* It proves the whole chain -- corpus, trainer, export, quantised
  inference, accumulator, the INV-4 oracle -- before any datagen. Trained by
  the owner on S122's existing rows, on a run the agent states (DEC-015 as
  amended by DEC-041). Its held-out loss is read on a by-game validation set
  beside the hand-crafted evaluation's, through the same win-probability
  mapping; a match is optional. Lithander reports "a tiny network" already
  "en par with HCE" in his engine (TalkChess, via the 2026-09-27 pass): a
  direction, not a forecast.
- *Hooks.* Every `add_piece`, `remove_piece` and `move_piece` adds or subtracts
  one column of n per perspective: at most four columns a move (castling),
  three for a capture-promotion. No king buckets, so no refresh except at a
  search's root and wherever `make_move` runs outside the search (UCI
  `position`, `datagen`'s game loop, the leaf walk). The null move copies the
  parent's slot.
- *Accumulator.* Per ply: 2 x n x 2 bytes; under 1 KB a ply.

**Net A, the first one measured: `(768 -> N) x 2 -> 1`, N in the low
hundreds, clipped activation.**
- *What it is.* Net 0 at a width chosen by held-out loss: S029's sketch said
  256 to 512. Leorik 3.0's first network was this shape, trained on 622 M own
  positions (release note); it is the record's cleanest own-data precedent.
- *Hooks and accumulator.* As Net 0. At N = 256: 1 KB a ply, 128 KB for a
  128-ply stack, one per thread.
- *Inference.* 16-bit first layer, updated with AVX2 integer adds; the
  output a clipped dot product of 2N values. A scalar path that agrees bit
  for bit, for the MacBook's ARM build and the clang/libc++ build the gate
  holds (S298).
- *What it needs of the data:* the record says "a few million" rows train a
  small net and "one billion seems about enough to train pretty good 256
  hidden layer nets" (Lithander, TalkChess, via the 2026-09-27 pass); Leorik's
  first used 622 M. Section 3.4 prices 100 M to 1 B.

**Net B, the larger second one:** a first layer several times Net A's width,
squared clipped activation, king input buckets with horizontal mirroring,
material output buckets; every size chosen here by held-out loss.
- *What it adds.* The steps Leorik took from 3.0 to 3.2 -- wider, squared
  clipped activation, a few mirrored king input buckets, material output
  buckets (release notes, via the 2026-09-27 pass) -- in the order `bullet`'s
  documentation advises: width first, then buckets. On the list that lineage
  moved 3266 to 3489 over two releases with ten times the data. One change at
  a time: each is its own verdict here.
- *Hooks.* The primitives must also know each side's king square: a king move
  that changes its own bucket or crosses the mirroring file refreshes that
  perspective's accumulator from the board (about 30 columns), the same
  rebuild S133's file already prices for its king-relative tables. CPW
  describes a refresh cache keyed by bucket and colour ("Finny tables") that
  makes the refresh a delta; it is a later speed step, behaviour-neutral by
  node count (INV-6). Output buckets need the piece count, which `board_t`
  already holds.
- *Accumulator.* At four times N, say: 4 KB a ply, 512 KB a thread over 128
  plies; only the current path is touched.
- *What it needs of the data.* More inputs need more rows (`bullet`'s
  documentation: large feature sets "need much more data"); the lineage that
  took these steps trained on more than 6 B positions.

**Past Net B** the record's frontier (threat inputs, pairwise multiplication,
deeper layers) is published too, but it is where the largest engines and the
largest data sets are; it is not priced here.

### 3.3 Inference cost against the present evaluation

**The present evaluation's share of the clock is not measured on HEAD.** What
the tree holds:

| reading | value | source |
|---|---|---|
| `evaluate()` per call, pure path, ten positions | 75.93 ns | S125's close (`adocs/data/S125_bench_eval.txt`), before S118's pawn cache and before S101 and S122 |
| the pawn pass alone | 12.69 % of `bench` instructions | S118, on S125's tree; S118 then cached it, -6.3 to -6.5 % cycles |
| stage two (the expensive half) | 1096 instructions a call; the lazy shortcut skips 51 % of lazy calls | S122's census |
| four families since 2026-10-08 | +3.2 to +5.0 % instructions each, whole engine | S121, S123, S125, S101 stamps |
| search speed | about 5 M nodes a second on `bench` | S279 |
| always paying the full evaluation | 11.7 % of nps (2026-08-19), 5.0 % (2026-10-06) | `adocs/specs.md`, S120 |

*Arithmetic:* at 5 M nodes a second a node costs about 200 ns; at one call a
node near 76 ns, the evaluation would be near 38 % of the clock. Calls per
node are not recorded, and the evaluation has changed since both readings.
So: **somewhere between a quarter and a half of the time, unmeasured.** One
profile of `bench` would say (section 9).

*Arithmetic, no prototype:* Net A at N = 256 costs per evaluated node at most
four column updates per perspective (at most 2048 16-bit adds, 128 AVX2
operations), a 1 KB write into the child's slot, and an output of 2N clipped
products (32 AVX2 multiply-adds): **about 30 to 80 ns a node, guessed** --
the present evaluation's order, and it computes no attack sets. Net B at four
times the width: **about 120 to 300 ns, guessed**, which would cost on the
order of 20 to 50 % of nodes a second. Published direction: Stockfish's first
network, much larger than Net A, "roughly halved search speed" against its
hand-crafted evaluation and still gained (CPW *NNUE*, CC BY-SA 3.0). Every
network verdict prices its nps cost beside it, and a net that predicts better
and plays worse is recorded as that.

Under a network the lazy shortcut and its clamp (`src/search_params.hpp`
`LAZY_EVAL_MARGIN`) have nothing to skip: they are the hand-crafted
evaluation's devices and stay with it.

### 3.4 The corpus

**Rows needed, as a range with its source.**

| net | rows | source |
|---|---|---|
| Net 0 | the 18.8 M S122 already wrote | "a few million" train a small net (Lithander, via the 2026-09-27 pass) |
| Net A | **100 M to 1 B**; first target 150 M, then the held-out curve | Leorik 3.0: 622 M (release note); "one billion ... pretty good 256 hidden layer nets" (Lithander); "100M+" and "a few hundred million" (TalkChess posters, via the 2026-09-27 pass) |
| Net B | **1 B to 6 B** across generations | Leorik 3.1 on 5.2 B and 3.2 on more than 6 B (via the 2026-09-27 pass) |

The size is decided as S083 decided the hand-crafted corpus: held-out loss at
C/4, C/2 and C, and more rows only while a doubling still pays more than a
stated margin.

**The rate, measured at one budget and extrapolated to a second.**
- **100000 nodes a move, measured:** S122's pool, S331's law-correct datagen,
  12 threads, the machine alone: 150000 games in **19 h 57 m 27 s**, 7516
  games an hour, **125.24 root rows a game, 0.94 M rows an hour**
  (`.tuning/s122/corpus/generate.log`; S331's own 2400-game reading was 7448
  games an hour). The games' searches spent 2096070835767 nodes (the log's
  `walk` line) over 20984268 searches (its `filter` line: 20984267
  considered and 1 that completed no iteration): **99888 nodes a searched
  position**, and **111576 per root row written**, since 0.895 of the
  searched positions pass the filter (*arithmetic*). 2.43 M nodes a
  second per hardware thread (*arithmetic*: the searches' nodes over
  19 h 57 m 27 s and 12 threads).
- **5000 nodes a move, extrapolated:** the budget the from-scratch record
  reports (TalkChess, 2025: "Set a hard node limit ... e.g 5k nodes";
  others 5k to 40k). At the measured per-thread speed a 5000-node move is
  about 2.1 ms of search; a fixed per-move overhead that the record has never
  measured adds to it. *Arithmetic*, at 0.895 root rows a searched position
  and 12 threads: **12 to 19 M rows an hour** for an overhead of 0 to 1.2 ms a
  move, if game length and the filter's share hold. Unmeasured; S083 named
  the three-minute smoke that would measure it and did not run it.
- *What the budget trades:* a label from a 5000-node search is shallower than
  one from 100000 nodes. The record's from-scratch loop generates at a few
  thousand nodes and regenerates with each new net; the choice is the
  owner's (C6n), and a small control set at a higher budget lets held-out
  loss compare the two offline.

**Hours, and calendar days at the observed 3 h a day (F09) and at 18 h a day.**

| rows | 100000 nodes (0.94 M/h, measured) | 5000 nodes (12 to 19 M/h, extrapolated) | 5000 nodes, days at 3 h / 18 h |
|---|---|---|---|
| 18.8 M | already on disk | -- | -- |
| 100 M | 106 h | 5.3 to 8.3 h | 1.8 to 2.8 / 0.3 to 0.5 |
| 150 M | 159 h | 7.9 to 12.5 h | 2.6 to 4.2 / 0.4 to 0.7 |
| 600 M | 638 h | 32 to 50 h | 11 to 17 / 1.8 to 2.8 |
| 1 B | 1064 h | 53 to 83 h | 18 to 28 / 2.9 to 4.6 |
| 6 B | -- | 316 to 500 h | 105 to 167 / 18 to 28 |

At 100000 nodes a billion rows is 355 days at 3 hours a day: that budget is
out for a network corpus on this machine. Once a network generates its own
data, the rate falls by whatever nps the network costs (3.3).

**The label.** Each row carries the game's result under the laws (DEC-349:
S331's rule, third occurrence only) and the engine's own search score at that
row, which is this project's own output and allowed (DEC-016). The trainer's
target blends the two; the blend and the win-probability scale are chosen by
held-out loss on a by-game split, with the game result alone selecting
(DEC-064's rule). No row ever carries another engine's score; Stockfish and
the tablebases stay analysis tools, never label sources (DEC-016).

**The filter.** Which rows are kept is an offline choice, priced in rows lost,
as S082 chose its leaf: positions in check, rows whose searched move is a
capture or promotion (or the quiescence leaf instead of the root, S082's
answer for the hand-crafted fit), the first plies after random opening moves,
mate-band scores. Each filter prints its own cost, as `datagen`'s already do.
The rate table above counts rows written; divide by the share kept.

**Provenance.** Every game is this engine's self-play from random opening
plies. DEC-002's text says "self-play only"; the owner's reading of
2026-09-28 that human-game positions with this project's own labels are
fine was never recorded as a decision (the 2026-09-27 pass carries a draft).
That is choice C6; the node budget is C6n.

**Disk.** TSV runs 74.5 bytes a row (S122's root pool: 1399913781 bytes,
18786043 rows); a compact binary row is about 32 bytes (the 2026-09-27 pass's
design, unbuilt). 150 M rows: 11.2 GB as TSV, 4.8 GB binary. 1 B rows: 75 GB
and 32 GB. **At 9.6 GB free (14:51, 2026-12-01, 3.1) one TSV view of
generation 0 does not fit, and a billion rows do not fit at all** (C5). At
the morning's 13 GB that one view would have fitted with under 2 GB to spare
on a disk 98 % full that every run writes to; S122 wrote three views (root,
qs and pv, 4.1 GB for its 18.8 M rows), which at 150 M rows is about 33 GB.
RAM is 15 GB: a billion binary rows do not fit in memory, so the trainer
streams from disk.

**The label defect `2026-12-01_adversarial-F06`.** `tools/datagen_rules.hpp`
`terminal_result` tests the hundredth halfmove before checkmate, so a mate
delivered on the hundredth reversible ply labels every row of its game 0.5
where the laws say 1 or 0. Rare: adjudication usually ends such a game first.
For a network it is the same wrong label it is for the hand-crafted fit.
S352 fixes it before S126's fit and counts it in the recorded corpora; **any
network corpus is generated after S352 lands and carries none of it.**
S122's existing pool carries it at the rate S352 will count, which is
acceptable for Net 0, the owner's pipeline-check run, and for nothing that
ships.

### 3.5 The trainer

DEC-015 as amended by DEC-041: the agent builds the trainer, prepares the
data and states the run; **the owner runs the training**, every run, Net 0's
included. The agent's part ends at the stated run: the trainer's own unit
tests run on synthetic rows, read no corpus and train nothing that could
ship, and that is all of the training the agent runs. On 2026-09-28 the
owner deferred the choice of trainer to when the plan is prepared (the
2026-09-27 pass, section 9 item 2). DEC-104 frames the goal as using
"specialized tools taken where they exist and built ad hoc where they do not,
for training, fine-tuning and testing".

**Options** (each a DEPS question for the owner; C4 puts them in DEC-265's
form):

| option | written in | depends on | runs on | buys | costs |
|---|---|---|---|---|---|
| T1 own trainer in C++, no GPU | C++20, beside `tools/tuner` | nothing new | the 12 CPU threads | no dependency; reuses the tuner's split, target and Adam | holds the CPU that plays every match and datagen; slowest; the owner's run blocks the machine |
| T2 own trainer in Python on PyTorch, GPU | Python | PyTorch (BSD-3-Clause), numpy (BSD-3-Clause), NVIDIA's CUDA runtime in the wheel (NVIDIA's licence, not open source); a few GB in the venv (*guess*) | the RTX 5070 Ti, loader threads on the CPU | the GPU, idle today, takes the training; a few hundred lines of own code; full control of quantisation and export | a dependency and its disk; Blackwell needs PyTorch 2.7 or later built with CUDA 12.8 (PyTorch forum threads; verified at install) |
| T3 `bullet` | Rust, CUDA | `bullet` (MIT), the Rust toolchain (cargo 1.95 is present), crates downloaded from crates.io | GPU; its CPU backend is "not intended for serious training" (its README) | the trainer the record's own-data precedents used (Leorik, Viridithas); least agent work | someone else's training code in the artefact's lineage; the engine reads its export format; S264 refused Rust builds for the untrusted crates they download |
| T4 own trainer in CUDA C++ | C++ and CUDA | the CUDA toolkit (NVIDIA's licence) | GPU | no Python; fastest own option | the most agent work; a toolkit install |

**What the GPU carries.** Net B is under ten million parameters with a
handful of king buckets (*arithmetic*): tens of MB with the optimiser's
state, against 16 GB. The GPU is not the limit; the loader is: decoding rows
on six cores and streaming them from a nearly full disk through 15 GB of RAM.

**How long one run takes. Guesses, all of them.** A run is tens of passes
over the corpus, stopped by held-out loss. *Guessed* throughput: 1 to 5 M
rows a second for T2 or T3 with the loader the limit; 0.2 to 1 M rows a
second for T1 on 12 threads (about 50 thousand arithmetic operations a row
for Net A, *arithmetic*). Then:

| run | position-passes | T2 or T3 (GPU) | T1 (CPU, holds the machine) |
|---|---|---|---|
| Net 0 on 18.8 M rows, 20 to 50 passes | 0.4 to 0.9 B | 1 to 16 min | 6 min to 1.3 h |
| Net A on 150 M rows, 20 to 50 passes | 3 to 7.5 B | 10 min to 2 h | 0.8 to 10 h |
| Net B on 1 B rows, 20 to 50 passes | 20 to 50 B | 1 to 14 h | 6 to 70 h |

Net 0's run on S122's rows, the owner's, replaces the guessed throughput
under every line of this table with a measurement (section 9). Whatever is
chosen: a held-out split by
game, checkpoints, an export with a provenance header (data digests,
generating engine commit, trainer commit, settings, parent net), and a
float-against-quantised check the engine's test reads (the 2026-09-27 pass,
N2).

### 3.6 Acceptance

**Before a game:** the second tier (DEC-141), because `make_move` and the
search are touched: Debug self-play grepped for `Assertion`, the incremental
accumulator equal to a refresh at every node, quantised equal to float within
a stated tolerance on pinned positions, the scalar and AVX2 paths equal, the
mate suite green (`CLAUDE.md`: pruning that hides a mate is the recurring
bug, and a new evaluation changes every margin's meaning). And a gate that can
only refuse: the net's held-out loss on the fixed validation set must be
below the hand-crafted evaluation's through the same mapping. Held-out loss
has not always predicted strength here (DEC-259), so it never ships a net; it
only stops a match that would be wasted.

**The verdict:** the net against the hand-crafted evaluation at the harness,
8+0.08, `{0, 5}` nElo, DEC-143's worst case (41861 games, 19.84 h at the
midpoint) and abort rule written first, nps cost recorded beside it. The
candidate is the flag-on build; the reference is HEAD.

**The second control, in DEC-368's spirit:** an evaluation that costs nodes a
second is the case where a short control and a long one disagree most (F07;
CPW *NNUE*: the Elo a faster search buys shrinks as hardware improves, which
a longer control imitates). So: on H1, the fixed
1000-pair estimate at 32+0.32 (3 h 40 m to 3 h 45 m); on H0 or no verdict,
the same estimate before the net is closed, and an interval clear of zero on
the positive side opens an SPRT there in S283's form.

**The list:** on the first H1, a gauntlet. The seven anchors top out at 3153
(Stash 30.0, S264), so a networked engine above about 3200 outgrows them:
anchors above 3150 are an S264-shaped agent step and a 30-minute smoke before
that gauntlet (3 h 36 m at the smoke's rate).

**What "it lost" means and costs.** H0 at `{0, 5}` says the net is not 5 nElo
better than the hand-crafted evaluation; it does not say networks fail here.
A clear loss stops early (the ledger's fast class averages 1 h 39 m); a net
near zero can run to the 18.96 h cap. What follows a loss is read, not
argued: held-out loss against the hand-crafted one says whether the net
predicts worse (data, label, trainer) or predicts better and plays worse
(speed, scale, the search's margins). The record's from-random lineage took
7 to 8 generations to reach its hand-crafted level (Sovaz1997, via the
2026-09-27 pass); generation 0 here starts from a hand-crafted engine's own
data near the mark, which is where Leorik's first net started. A loss costs one
verdict's hours and the generation behind it; the hand-crafted evaluation
keeps playing.

### 3.7 What becomes of what exists

- **The hand-crafted evaluation and its 1214 fitted constants (1143 shipped):**
  kept compiled. It is generation 0's data engine, the fallback while no net
  has an H1, and the reference every net plays. Retiring it later is a
  decision with its own `{-5, 0}` verdict, not a deletion (C8).
- **The tuner** stays the hand-crafted evaluation's. Its split, target and
  optimiser are reused by T1 or re-implemented in T2; `tools/corpus_split.py`
  already splits by game in Python.
- **The goldens (DEC-142).** Nineteen test files name goldens. While the net
  is behind a flag, none moves. When a net becomes the default, every golden
  that reads a search result -- the `bench` total in commit messages
  (DEC-140), `tools/search_bench.py`'s counts, the mate floors, the node rows
  in `tests/test_search.cpp` -- moves once and is re-derived by its own script.
  The precedent is S083's landing: five owner rulings (DEC-313) and days. The
  hand-crafted evaluation's own goldens (the trace, the tuner gradient, the
  pinned evaluation positions) stay valid if their tests call the hand-crafted
  function by name rather than `evaluate()`.
- **The open evaluation steps.** On outcome (a) DEC-366 already moves S102's
  screen, S266 and S133 to the reserve. Under a network: S133's king-relative
  tables are the cheap end of Net B's king buckets (its own file says so) and
  are superseded; S102's and S266's terms are hand-crafted refinements DEC-138
  already called superseded by the network. They stay in the reserve, for the
  hand-crafted evaluation only.
- **S126, the full refit,** runs anyway under (a). It is worth more, not
  less, with a network coming: it makes generation 0's data engine stronger,
  and the hand-crafted claim (S152) is read on it.
- **S127, the last search lane.** The search's margins (reverse futility,
  futility, razoring, ProbCut, the time manager's score drop) are centipawns
  against an evaluation's scale and noise. A net trained to the same
  win-probability scale keeps the scale to first order and changes the spread.
  So a lane fitted before the first net is fitted to an evaluation about to
  be replaced, and one more lane follows the first shipped net in any case
  (F04's item 4 says the same). C3 asks which.

---

## 4. Parallel search

**Where it sits.** DEC-175: phase two, entered by the decision that opens
phase two; the form is Lazy SMP from the literature; one constraint binds now,
that every table added to the search says whether it is per-thread or shared.
`Threads` is advertised with a maximum of 1 and honoured.

**What Lazy SMP is,** as CPW *Lazy SMP* (CC BY-SA 3.0) describes it: several
threads search the same root and share one transposition table, starting at
different depths or with varied root ordering, and gain from what each
other's searches leave in the table; the page says it "scales surprisingly
well up to 8 cores and beyond" and records its adoption in 2016.

**What it costs here.** *Agent work, guessed at one to two steps:* a thread
pool and the `Threads` option (a UCI surface change: `specs.md`, `MANUAL.md`,
`test_uci_surface`); one `search_state_t` per thread; the transposition table
made safe to share (an entry keeps 32 bits of key, and today the move and the
mate line are guarded against a wrong entry while the score and bound are
not); the stop flag and the clock on the main thread; Threads=1 kept
node-identical (INV-6), so every verdict at the harness is unchanged. A
ThreadSanitizer build (the compiler's, no dependency). *Machine:* a match at
T threads a game runs 12 / T games at once, so it plays at about 2110 / T
games an hour (*arithmetic*): a 1000-game scaling estimate at 4 threads is
about 2 h; a `{0, 5}` SPRT at 4 threads could take 79 h at its midpoint, so
multi-thread changes would be estimated, not verdicted. The machine has six
physical cores: an 8-thread build cannot be measured as the list plays it.

**What the 1CPU entry rewards and does not.** It rates one thread at the
list's conditions (DEC-085, DEC-089). Parallel search is worth **zero** to it.
A 4CPU or 8CPU build is a separate entry, tested when the list's testers
choose. On today's list, versions rated 2950 to 3350 on 1CPU read a median
**+79** on their 4CPU entry (67 pairs, -56 to +160) and **+108** on their
8CPU entry (18 pairs, +77 to +164); versions at 3690 and above read a median
+33 on their 8CPU entry (64 pairs, +7 to +69) (*arithmetic* on the
2026-11-28 list). Published: about +180 for eight threads at long control,
Stockfish's measurement (DEC-089's record).

**Recommendation** (C9): leave DEC-175 as it is. Build it after the network
loop's first plateau, when a multi-CPU entry is wanted. A network adds one
more per-thread table (the accumulator stack), which DEC-175's constraint
already covers.

---

## 5. The distance, and what would have to be true

From the mark to the top of the 1CPU list is about **790 points** on the
repository's own reading of the list (section 2). The hand-crafted route has
headroom on the record (3346 to 3565 for engines one version before their
first network) but its yield per machine-hour is falling (F06). The network
route's published lineages moved +348 (Leorik 2.5 to 3.0) and +92 (Stockfish
11 to 12) at their first network, as release deltas, and own-data lineages
reach 3489 (Leorik 3.2) and 3749 (Viridithas 20.0.0).

**For the recommended sequence (section 6) to be wrong, one of these would
have to hold:**
1. S267's reading is short of 3000 (DEC-366 (b) or (c)): then the order
   stays hand-crafted, and only the agent-lane building is in question (C2).
   It did not hold: S267 read outcome (a) (the reading above).
2. The 5000-node datagen rate is overhead-bound, well below 12 M rows an
   hour: every corpus price in 3.4 stretches by the same factor.
3. Net A's inference costs several times the estimate, so the nps it loses
   eats what it predicts better.
4. The first nets read H0 and stay there for generations, as the from-random
   record did for 7 to 8: then the hand-crafted route's per-hour yield is the
   better one for that period.
5. Each training run waits days on the owner: the machine sits on a corpus
   with nothing to measure (C7).
6. The disk is not solved first (C5).

---

## 6. The recommended sequence, priced

Machine-hours on the workstation's CPU. Every training run is the owner's,
Net 0's included (DEC-015 as amended by DEC-041): a run on the GPU is not
counted here, one on the CPU only if T1 is chosen. Calendar days at the 3
hours a day the ledger shows (F09, a floor on use) and at the 18 hours a day
the plan's cost section assumed.

| # | what | machine-hours | days at 3 h | days at 18 h |
|---|---|---|---|---|
| 1 | the owner's rulings, section 7 | 0 | -- | -- |
| 2 | S126, the refit, already next by DEC-366 (a), as DEC-371 designs it (guard games, the fit, one `{0, 5}` SPRT, the 32+0.32 estimate on H0) and prices it on S083's record, the corpus kept | 7.4 / 21 / 89 (best / middle / worst, DEC-371) | 2.5 / 7 / 30 | 0.4 / 1.2 / 4.9 |
| 3 | the owner's milestone (DEC-071), in the machine's order after S126 by DEC-372 (3): S152's claim on the refit hand-crafted engine, both controls: 3.47 h plus a second control of 6.9 to 28.4 h (F08) | 10.4 to 31.9 | 3.5 to 11 | 0.6 to 1.8 |
| 4 | the network's agent-lane steps, written in worktrees while 2 and 3 play (DEC-260): inference behind a build flag with the per-ply accumulator, node-identical with the flag off; the binary corpus row and a 5000-node datagen mode; the trainer with its unit tests on synthetic rows (3.5); the lane ends at Net 0's run stated. Machine only for gates, the Debug self-play and one timing | 2 to 4 (*guess*) | 0.7 to 1.3 | 0.1 to 0.2 |
| 5 | Net 0 trained by the owner on S122's rows, on the run step 4 states; its held-out loss and the trainer's throughput are read from it (section 9) | 0 on T2, T3 or T4 | -- | -- |
| 6 | the cheap measurements of section 9: a profile, two datagen smokes, a random-weights net's nps | under 1 | 0.3 | 0.1 |
| 7 | generation 0: 150 M rows at 5000 nodes, and a 10 M-row control set at 20000 nodes for the offline comparison (C6n (a)) | 10 to 16 (*extrapolated*) | 3.3 to 5.3 | 0.6 to 0.9 |
| 8 | Net A trained by the owner | 0 on T2, T3 or T4 | -- | -- |
| 9 | Net A's verdict at 8+0.08 (the fast-class mean 1 h 39 m to the 18.96 h cap) and its 32+0.32 reading (3 h 40 m to 3 h 45 m) | 5.3 to 22.7 | 1.8 to 7.6 | 0.3 to 1.3 |
| | **to Net A's verdict, steps 4 to 9** | **about 18 to 44** | **6 to 15** | **1 to 2.5** |
| | **with S126 and S152 before them, as DEC-372 (3) orders the machine: steps 2 to 9** (*arithmetic*, S126 best to worst) | **about 36 to 165** | **12 to 55** | **2 to 9** |
| 10 | on H1: anchors above 3150, their smoke and a gauntlet (about 4 h); one search lane against the net (about 9 h), verified at the harness (1 h 39 m to 18.96 h) and at 32+0.32 (S283 took 8 h 48 m; up to about 19 h) | about 24 to 50 | 8 to 17 | 1.3 to 2.8 |
| 11 | the loop to the 3300 to 3500 band: regenerate with each new net to 2 to 6 B rows in all (105 to 500 h), Net B's four steps and the nets between them, each trained by the owner, 12 to 20 verdicts at the ledger's mean of 5 h 46 m (69 to 115 h), readings and lanes (about 60 h) | about 230 to 680 | 77 to 227 | 13 to 38 |
| 12 | the band above 3600 | not priced: an order of magnitude more data and verdicts at effects the harness resolves slowly | | |

Steps 2 and 4 overlap: the agent lane builds while the machine refits. The
owner's turnaround on each training run, Net 0's included, is not in the
calendar and could dominate it. Everything after step 9 is an estimate of the
kind DEC-019 warns about: it says what the work is, not what it will return.

**The order, and why.** Step 2 before 7 because a stronger data engine makes
better labels and S126 is already the next run. Net 0, the owner's run on
S122's rows, before any datagen because it proves the chain with no datagen
and, on a GPU trainer, no machine-hours. Generation 0 at 5000 nodes because
at 100000 a useful corpus is months of this machine (3.4).
Net A before Net B because one change at a time and because Net A's
inference is about the present evaluation's cost, so its verdict reads the
evaluation and not the speed. The search lane after the first shipped net
because its margins are against the evaluation that will play.

---

## 7. The choices, for the owner

Each is in DEC-265's form: why it is needed, what each answer changes,
costs, risks and leaves unmeasured, and a recommendation with its reason.
Where an answer costs or leaves unmeasured nothing, it says so. C6n is the
node budget, split from C6 after the fast check.

### C1. The phase transition

*Why now.* DEC-014: "the transition between phases is a decision to be
recorded, not a drift." Phase one is "to reach the level the published
literature describes"; phase two is experiment. The network and Lazy SMP are
both published literature, yet DEC-179 places the network "after the mark"
and DEC-175 puts parallel search in phase two, so the mark ends neither
phase by its definition (F03). No agent can settle which phase the next work
belongs to.

- **(a) Phase one continues past the mark, redefined to include the
  network.** The mark becomes the network's entry gate; phase one ends when
  the network loop plateaus. Phase two, invention, stays closed. *Changes:*
  S029 becomes the next phase-one work; DEC-175's parallel search stays in
  phase two. *Costs:* one decision. *Risks:* phase one has no natural end;
  the plateau needs a definition (say, two consecutive H0s at one
  architecture). *Unmeasured:* nothing new.
- **(b) Phase two opens at the mark**, with the network, Lazy SMP and
  experiments all in it. *Changes:* DEC-014's literature-first order ends now.
  *Costs:* experiments compete with the network for the same nights. *Risks:*
  DEC-014's own reason: an experiment measured on a hand-crafted engine at
  3000 may not transfer to the networked one that replaces it.
  *Unmeasured:* nothing new, as (a).
- **(c) No transition yet:** the mark is claimed by S152 first (both
  controls, after S126 and S127), and the question is asked then, as DEC-179
  reads. *Changes:* nothing until S152 reads. *Costs:* S152's 10 to 32 h and
  S127's lane before any network step starts. *Risks:* F03's drift: the agent
  lane idles on the network meanwhile. *Unmeasured:* section 9's network
  figures (inference cost, the trainer's throughput, whether a net predicts
  better) until S152 reads.

**Recommendation: (a).** It keeps DEC-014's reason intact -- invent on the
strongest platform -- and the strongest platform the literature describes has
a network. The network is documented technique; calling it phase two would
open experiment before the platform exists.

### C2. When S029 un-parks, and what it may do at first

*Why.* DEC-179: un-parked "by a decision taken when S152 reads the mark".
DEC-366 (a) asks the phase question at S267's gauntlet, a reading that is
expressly not the claim (DEC-369 (6)).

- **(a) At S267's reading, agent lane only.** *Changes:* the building steps
  of section 6 step 4 start beside S126; no datagen and no network verdict
  until S126 has landed. *Costs:* agent time; about 3 machine-hours of gates
  and timings (step 4: 2 to 4). *Risks:* the claim (S152) is still unread
  when network work starts; it can be read later on a pinned hand-crafted
  commit, since the hand-crafted evaluation stays compiled. *Unmeasured:* the
  claim's second control, until S152.
- **(b) At S152's claim**, as DEC-179 is written. *Changes:* nothing in the
  written plan; the agent lane waits for S152. *Costs:* the network's lead
  time (the longest on the plan) starts one or two runs later. *Risks:* none
  new. *Unmeasured:* section 9's network figures until S152 reads, 10.4 to
  31.9 machine-hours after S126 (section 6 step 3).
- **(c) Now, whatever the reading.** *Changes:* the building steps start
  without waiting for S267; S267 has read outcome (a), so (c) now starts when
  (a) does. *Costs:* as (a). *Risks:* none left since the reading; before it,
  builds for DEC-366's outcome (b) or (c) could have waited weeks.
  *Unmeasured:* as (a).

**Recommendation: (a).** Building costs about 3 machine-hours of gates and no
datagen, the lead time is the longest on the plan, and nothing measured is
lost.

### C3. What the machine does between the reading and the first network verdict

*Why.* DEC-366 (a) says S126 runs; it says nothing of S152 and S127 under (a).

- **(a) S126, then S152's claim on the refit engine, then the network; S127
  after the first shipped net.** *Changes:* S152 moves ahead of the network
  and S127 behind the first shipped net. *Costs:* S152, 10 to 32 h. *Risks:*
  if the first nets read H0 for weeks, the hand-crafted engine plays
  unrefitted margins meanwhile. *Unmeasured:* S127's lane on the hand-crafted
  engine.
- **(b) S126, S127, S152, then the network** (the written order). *Changes:*
  none. *Costs:* S127's lane, about 9 h plus verification at both controls
  (DEC-368; S283 took 8 h 48 m), before any network run. *Risks:* a lane
  fitted to an evaluation that is about to be replaced, and another lane
  after the net in any case. *Unmeasured:* section 9's network figures, for
  S127's lane longer than under (a).
- **(c) S126, then the network; S152 and S127 only if the network stalls.**
  *Changes:* S152 and S127 leave the order unless the network stalls.
  *Costs:* the least. *Risks:* the milestone "3000 without a network" is
  never claimed at both controls. *Unmeasured:* the claim at both controls
  (S152) and S127's lane, unless the network stalls.

**Recommendation: (a).** S126 is the cheapest large number and strengthens
generation 0; the claim is the owner's stated milestone (DEC-071) and costs a
day or two of machine; S127's lane is better spent on the evaluation that
will play.

### C4. The trainer and its dependencies (DEPS)

*Why.* The owner deferred it on 2026-09-28; every network run, Net 0's
included, depends on it, and a dependency is the owner's to allow (DEPS).
The four options and what each buys and costs are in 3.5.

- **T1, own C++ on the CPU.** *Changes:* a network trainer in C++20 beside
  `tools/tuner`; no new dependency. *Costs:* agent time; every one of the
  owner's runs holds the 12 CPU threads, guessed 6 min to 1.3 h for Net 0,
  0.8 to 10 h for Net A, 6 to 70 h for Net B (3.5). *Risks:* the owner's runs
  and the matches contend for the machine that measures, the binding
  constraint (F09); the slowest option. *Unmeasured:* its throughput, until
  Net 0's run.
- **T2, own Python on PyTorch and CUDA.** *Changes:* PyTorch and numpy
  (BSD-3-Clause) and NVIDIA's CUDA runtime (NVIDIA's licence, not open
  source) enter `~/.venv/chess`; a few hundred lines of own Python. *Costs:* a
  dependency; a few GB of disk (*guess*) on a disk at 9.6 GB free (C5); agent
  time; guessed minutes to two hours a Net A run. *Risks:* Blackwell needs
  PyTorch 2.7 or later built with CUDA 12.8 (forum threads, unverified here);
  the loader, not the GPU, is the limit (3.5) and its CPU threads share the
  cores a match plays on, so a run goes between matches or a match lowers
  `CONCURRENCY` (the MACHINE rule). *Unmeasured:* whether the wheel runs on
  this GPU and driver, which an install, once allowed, answers in minutes;
  its throughput, until Net 0's run.
- **T3, `bullet` (MIT).** *Changes:* `bullet` and its crates from crates.io
  built with the Rust toolchain (cargo 1.95 is present); the engine reads
  `bullet`'s export format. *Costs:* the least agent work; a Rust build of
  downloaded crates. *Risks:* another project's training code in the
  network's lineage, which DEC-104 permits as a tool ("specialized tools
  taken where they exist"), while DEC-221's preference for implementing from
  a description, stated for search techniques, points the other way; S264
  refused Rust builds for the untrusted crates they download. *Unmeasured:*
  whether it builds and runs on this GPU; its throughput, until Net 0's run.
- **T4, own CUDA C++.** *Changes:* the CUDA toolkit (NVIDIA's licence)
  installed; own GPU code, no Python. *Costs:* the most agent work; the
  toolkit's disk, unpriced until its installer's size is read. *Risks:* the
  most own code on a GPU path nothing here tests yet; the toolkit's Blackwell
  support, unverified here. *Unmeasured:* its throughput, until Net 0's run;
  the toolkit's size.

**Recommendation: T2.** The machine's CPU is the scarcest thing on the plan
and the GPU is idle; an own trainer keeps quantisation and export matched to
the engine's own inference and keeps the originality claim whole; PyTorch is
a framework, not chess code.

### C5. Storage

*Why.* `/` had 9.6 GB free at 14:51 on 2026-12-01 (13 GB that morning, 3.1);
generation 0 as one TSV view is 11.2 GB, a billion binary rows 32 GB, and
T2's install a few GB more.

- **(a) A second disk for corpora.** *Changes:* corpora move off the working
  disk. *Costs:* money, unpriced until a disk is chosen, and the owner's
  hands. *Risks:* none for the data. Settles every later generation.
  *Unmeasured:* nothing: no run is involved.
- **(b) Reclaim part of `.tuning/`'s 40 GB** by archiving finished runs to the
  Synckeeper folder under DEC-235's rule. *Changes:* finished runs leave the
  working disk for the owner's archive. *Costs:* agent time. *Risks:*
  archiving a directory a later step reads (S122's pool is S126's corpus and
  stays). Settles generation 0 only. *Unmeasured:* how many GB it frees,
  until the finished runs are listed with their sizes; no run is involved.
- **(c) Small corpora until Net A's verdict**: a binary row and 150 M rows,
  about 5 GB, inside what (b) frees. *Changes:* network corpora are written
  in the binary row and held at 150 M rows. *Costs:* the binary row and its
  writer in `datagen` (agent time, section 6 step 4). *Risks:* the decision
  on (a) waits a month at 3 h a day. *Unmeasured:* whether Net A wants more
  than 150 M rows (3.4's held-out curve), until the disk allows more.

**Recommendation: (b) and (c) now, (a) at Net A's H1.** Nothing past
generation 0 is worth buying a disk for until a net has won a game series.

### C6. The data policy

*Why.* DEC-002 says "self-play only"; the owner's 2026-09-28 reading allows
human-game positions with this project's labels, unrecorded. A network corpus
is where the difference would first matter, and no agent can widen DEC-002.

- **(a) Self-play only, from random opening plies, as DEC-002 has it.**
  *Changes:* nothing. *Costs:* none. *Risks:* none new: every corpus so far is
  of this kind. *Unmeasured:* what human-game starting positions would add.
- **(b) As (a), plus human-game starting positions** (a CC0 database), each
  corpus stating its share of rows by source; the draft DEC in the
  2026-09-27 pass records it. *Changes:* DEC-002's text, by a decision.
  *Costs:* a download, a datagen mode that starts from a file. *Risks:* one
  more variable in the first verdict. *Unmeasured:* their worth, until a
  corpus with them is compared with one without by held-out loss.

**Recommendation: (a)** for generation 0, one change at a time; (b) is a
later, measured option once the loop runs. The label is the game's result
under the laws blended with this engine's own search score, chosen offline;
no row carries another engine's score, ever.

### C6n. The node budget of a network corpus

*Why.* The budget decides label depth against hours (3.4). Today's corpora
are at 100000 nodes a move, where a billion rows is 355 days at 3 hours a
day; 3.4 leaves the choice to the owner because it changes how every network
corpus is made. Open until S029 un-parks: no network corpus is generated
before then.

- **(a) 5000 nodes, with a 10 M-row control set at 20000 nodes** compared
  offline by held-out loss. *Changes:* network corpora are generated at 5000
  nodes; the hand-crafted corpora are untouched. *Costs:* 10 to 16
  machine-hours for generation 0 and its control (*extrapolated*, section 6
  step 7). *Risks:* shallower labels than the hand-crafted corpora, by as
  much as the control set says; the rate is extrapolated and could be
  overhead-bound (section 5 item 2). *Unmeasured:* the rate at 5000 and 20000
  nodes, until two datagen smokes (section 9); what the shallower label
  costs, until the control set is compared.
- **(b) 100000 nodes, as the hand-crafted corpora.** *Changes:* nothing in
  how corpora are made. *Costs:* 106 h per 100 M rows, 159 h for generation
  0's 150 M (3.4). *Risks:* months to the first corpus. *Unmeasured:* whether
  a lower budget would serve, which nothing would then test.

**Recommendation: (a).** Generation 0 in days rather than months (3.4's
table), and the control set measures what the shallower label costs instead
of arguing it.

### C7. Who runs the training

*Why.* DEC-015 as amended by DEC-041 keeps the network training run the
owner's, for the reason that the engine bears the owner's name; DEC-034 was
a one-run delegation for a fit. Each generation waits on the owner otherwise.

- **(a) The owner runs every run.** *Changes:* nothing (DEC-015 as amended
  by DEC-041). *Costs:* the owner's time for each run, unpriced until the
  first runs price it (section 6 leaves the turnaround out of the calendar).
  *Risks:* the calendar is the owner's availability; a corpus waits idle.
  *Unmeasured:* nothing: no run is involved in the choice.
- **(b) The owner runs Net 0 and Net A, then decides on a standing
  delegation** for re-trainings at stated settings, each run still disclosed
  in its step file. *Changes:* nothing for Net 0 and Net A; a second
  decision after them. *Costs:* one more decision later. *Risks:* as (a) for
  the first two runs. *Unmeasured:* nothing: no run is involved in the
  choice.
- **(c) A standing delegation now.** *Changes:* the agent runs re-trainings
  at stated settings. *Costs:* one decision now; no machine time. *Risks:*
  DEC-041, which delegated every fit and measurement, kept the network
  training out of its delegation in so many words; this would reverse that.
  *Unmeasured:* nothing: no run is involved; the owner would delegate before
  seeing a run's settings.

**Recommendation: (b).** The first runs are the ones whose settings the
owner should see; after two, the owner knows what a run is and can decide
from it.

### C8. The hand-crafted evaluation once a net ships

*Why.* Once a net ships, the hand-crafted evaluation stops playing; whether
it is kept is a choice the record has not made, and deleting its tests is a
recorded decision under the TESTS rule, so no agent can settle it (3.7).

- **(a) Kept compiled** as fallback, data engine for comparison and the
  reference every net plays; its tests call it by name. *Changes:* nothing.
  *Costs:* two evaluation paths; its goldens maintained. *Risks:* code that no
  game plays rots unless its tests run, which they would. *Unmeasured:*
  nothing: no run is involved.
- **(b) Retired after the second shipped net**, under a `{-5, 0}` verdict
  and a recorded decision for each test deleted (TESTS rule). *Changes:* the
  hand-crafted evaluation and its tests leave the tree. *Costs:* one
  verdict. *Risks:* no fallback if a later net regresses. *Unmeasured:* a
  later net against the retired evaluation, which no longer plays.

**Recommendation: (a)** until two consecutive nets have shipped; ask again
then. It is the reference every net plays, and keeping it costs only its
tests' upkeep.

### C9. Parallel search

*Why.* DEC-175 places parallel search in phase two, entered by the decision
that opens it, so C1's answer moves it; the end goal names the strongest CPU
engine while the 1CPU entry rates one thread only (section 4). No agent can
move DEC-175.

- **(a) As DEC-175 says: phase two**, after the network loop's first
  plateau. *Changes:* nothing. *Costs:* nothing now. *Risks:* none to the
  1CPU entry; the multi-CPU entries wait for the plateau. *Unmeasured:* a
  multi-CPU entry until then.
- **(b) A step at the phase transition**, for a 4CPU entry beside the 1CPU
  one. *Changes:* a thread pool and the `Threads` option, as section 4
  describes. *Costs:* one or two agent steps and a few machine-hours of
  scaling estimates (section 4). *Risks:* competes for nights with the
  network; buys nothing on the 1CPU list. *Unmeasured:* multi-thread changes
  by SPRT, which would be estimated and not verdicted (section 4), and an
  8-thread build as the list plays it, on six cores.
- **(c) Never.** *Changes:* DEC-175 reversed by a decision. *Costs:* one
  decision; no machine time. *Risks:* the end goal names the strongest CPU
  engine, and the top entry of the list in any configuration is a
  multi-thread one (Reckless 0.9.0 8CPU, 3810). *Unmeasured:* every
  multi-CPU figure, for good.

**Recommendation: (a).** It costs nothing now and DEC-175's per-table rule
already keeps the door open.

Capacity itself (a second machine, rented cores, the workstation on at
night) is S347's question and is not repeated here; every calendar figure in
this document scales with its answer.

---

## 8. What each accept of S343 points to

| accepts | where |
|---|---|
| (1) one document, documents only | this file; nothing under `src/`, `tests/` or `tools/`; nothing un-parked |
| (2) the network: architectures and hooks, corpus and its price, label and provenance rules, trainer and GPU, run time, inference cost, acceptance, the fate of what exists | 3.2, 3.4, 3.5, 3.3, 3.6, 3.7 |
| (3) parallel search | 4 |
| (4) the distance and the sequence, priced at both rates | 2, 5, 6 |
| (5) every option in DEC-265's form | 7 |
| (6) no other engine's code, table or data; every source's licence | the provenance paragraph above, 10 |

---

## 9. What this document does not know, and the cheapest measurement that would tell

| unknown | what it moves | cheapest measurement | cost |
|---|---|---|---|
| the hand-crafted evaluation's share of the clock on HEAD | 3.3's comparison | one `samply` profile of `bench` (`tools/samply_report.py`; needs `perf_event_paranoid` at 1, the owner's `sudo`) | about 10 min of machine |
| datagen's rate at 5000 and 20000 nodes | every corpus price, steps 7 and 11 | two 600-game smokes of `tools/datagen` (S083's suggestion) | under 10 min |
| rows kept by each filter | the divisor on every corpus price | counting S122's existing root rows by kind | minutes of I/O, no engine |
| Net A's nodes a second | 3.3, the verdict's speed term | the inference step with a random-weights net, `bench` against the flag-off build | about 10 min, once step 4 exists |
| whether PyTorch runs on this GPU | C4 | install in the venv, once the owner has allowed the dependency (C4), and one tensor operation | minutes, a few GB of disk |
| the trainer's throughput and a run's length | 3.5's whole table | Net 0's run on S122's 18.8 M rows, which is the owner's (DEC-015 as amended by DEC-041), on the run the agent states (section 6 step 5) | the owner's run: 1 to 16 min of GPU, or 6 min to 1.3 h of CPU on T1 (*guess*, 3.5) |
| whether a net predicts better than the hand-crafted evaluation at all | whether step 9 is worth its hours | the held-out loss of Net 0, from the owner's run above, against the hand-crafted one on a by-game validation set | the same owner's run, no match |
| where the engine stands | whether any of this is asked now | S267's gauntlet | read 2026-12-01: R 3043.1, h 29.8 over six anchors, a reading and not the claim (DEC-370; the claim is S152's) |
| how many hours a day the machine gives | every calendar figure | S347 | agent time |

---

## 10. Sources and their licences

Read 2026-12-01 unless stated. Ideas, descriptions and published results
only.

- **Chess Programming Wiki**, *NNUE* (https://www.chessprogramming.org/NNUE)
  and *Lazy SMP* (https://www.chessprogramming.org/Lazy_SMP): CC BY-SA 3.0,
  per the page footer. The architecture, the accumulator, quantisation, the
  refresh cache, the speed remark; Lazy SMP's description and history.
- **Nasu, Y. (2018)**, the original NNUE paper for shogi, known here through
  CPW's account: no licence stated; the idea only.
- **`bullet`**, README and `docs/1-basics.md`
  (https://github.com/jw1912/bullet): MIT, Jamie Whiting, 2023 (its
  `LICENSE`). Backends, the advice to start at 768 inputs and widen first,
  the CPU backend's status.
- **Leorik 3.0 release notes** (https://github.com/lithander/Leorik/releases/tag/3.0):
  the repository is MIT (recorded in S133's file and the 2026-09-27 pass);
  the page states no licence. Architecture, 622 M self-play positions,
  trained with `bullet`.
- **PyTorch**, `LICENSE` (https://github.com/pytorch/pytorch): BSD-3-Clause.
  Blackwell (sm_120) support from 2.7.0 with CUDA 12.8 builds: PyTorch forum
  threads, 2025 (https://discuss.pytorch.org/t/rtx-5050-sm-120-support-timeline-when-in-stable-pytorch/224288);
  forum posts, no licence stated; to be verified at install.
- **CCRL Blitz rating list**, computed November 28, 2026, as fetched by
  S267's preflight: no licence stated; read as published ratings.
- **Through `adocs/data/2026-09-27_nnue_training_preparation.md`**, each with
  the licence that pass recorded: Viridithas's README (engine AGPL-3.0, nets
  CC0); TalkChess threads (forum posts, no licence stated; Lithander,
  Sovaz1997, Sapling and others, 2023 to 2025); Leorik's 3.1 and 3.2 data
  figures; the Lichess databases (CC0); Stockfish's documentation
  (`nnue-pytorch`, GPL-3.0, read as description only).
- **This repository:** `adocs/audit/2026-12-01_plan_adversarial.md` (F01 to
  F09), `adocs/audit/2026-12-01_adversarial.md` (F06), `adocs/specs.md`,
  `adocs/plan.md` (the ledger and its class means), `adocs/data/S264_anchors.md`,
  `adocs/plan_done/S082_datagen_qsearch_leaf_labels.md`,
  `adocs/plan_done/S083_corpus_scale_fifty_million.md`,
  `adocs/plan_done/S331_datagen_threefold.md`,
  `adocs/plan_done/S122_king_safety_rebuild.md`,
  `adocs/plan_done/S118_pawn_hash_table.md`, `adocs/plan_todo/S029_nnue.md`,
  `adocs/plan_todo/S133_king_relative_psqt.md`, `.moltke.local.md`, and
  DEC-002, DEC-014, DEC-015, DEC-016, DEC-019, DEC-034, DEC-041, DEC-054,
  DEC-064, DEC-071, DEC-084, DEC-085, DEC-089, DEC-104, DEC-105, DEC-138,
  DEC-142, DEC-143, DEC-175, DEC-179, DEC-221, DEC-258, DEC-259, DEC-265,
  DEC-349, DEC-366 to DEC-372 (DEC-370 to DEC-372 read after S267 closed);
  `AGENTS.md`'s DEPS, MACHINE and TESTS rules; `df -h` at 14:51 on
  2026-12-01.
