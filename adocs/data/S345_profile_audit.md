# S345 part (2): the second profile audit, on 02c12ad -- 2026-12-06

S345's accepts (2) to (4), after part (1). Taken 2026-12-06 from 05:20 to 05:51 CET by the S345 subagent, in the
S345 worktree, on the tree in force (`02c12ad`). Nothing in `src/` is changed. Every figure below is a measured
count unless it is marked **estimate** or **guess**. No chess judgement is made anywhere; none was needed. Amended
the same day in round two, after S345's fast check: the per-call numbers relabelled, every estimate derived, the
stamps and the 2026-10-08 audit compared like for like, the proposed steps filed (S401, S402), and the re-take ruled.
Amended again in round three, after the second fast check: every estimate's upper corner made consistent with the
measured cycles (a cross-check line now holds each corner to them), the floor wording corrected (DEC-266's floor is
a session's A/A bound; 2 % is the threshold below which its method applies), and the re-take moved to S388.

**Where each figure comes from.** The run is `S345_profile.sh`, the reader `S345_profile.py`. The reader's output is
`S345_profile_reading.txt` (`read`) and `S345_profile_detail.txt` (`detail`, including the estimates' arithmetic).
The run's console is `S345_profile_console.txt` and its counters `S345_profile_counters.tsv`. Every figure below is
printed by one of those files. The exceptions are the static instruction counts, which come from `objdump` over
build-prof's binary through the reader's `disasm` mode, and the figures quoted from other committed files, named
where they appear. The static counts were read in round one on the profiled build-prof binary (`.text` sha256
4af1ebecc74ee61f). Round two re-read them with `disasm` on a rebuilt build-prof whose `.text` differs from it
(d98ad691b856c96f, equal to a `build` rebuilt beside it; the cause was not investigated), and the eight line counts
and the two site counts equal round one's. The two callgrind files the reader reads (`bench.cg`, `pos11.cg`, 0.67 and 0.79 MB) are not in
the tree. They are in `S345_profile_run.tar.xz` with the run's other raw files, handed to the coordinator; it goes
to the owner's archive at S358's archive pass, and `S345_profile.py detail` over its `profile/` directory
reproduces the detail file byte for byte.

## The answers

**The five largest costs, by source function.** Each instruction is charged to the function whose source line it
came from, inlined code included: the 2026-10-08 audit's form, which charged samples to source lines. Shares are of
each run's instructions. A function's prologue is charged to its signature line, which lies outside its body, so the
figure in the table leaves it out. The prologue is shown beside the figure where it is 0.1 % or more.

The same five lead on both workloads. On own lines the fourth and fifth swap places on pos11 (4.25 against 4.46);
with the prologue counted they do not (4.51 against 4.46). The 0.05-point gap means the order between those two
says nothing.

| | source function | bench | pos11 | the cut | worth in nodes per second |
|---|---|---|---|---|---|
| 1 | `evaluate_mobility_and_king_safety`, the expensive stage's own lines | 11.58 % (+0.22 prologue) | 11.49 % (+0.25) | none behaviour-neutral found; a term's cost goes only with the term, which is its family's keep-or-drop (DEC-259 and an SPRT) | ceiling the share; **no neutral cut, none proposed** |
| 2 | `negamax_at`'s own lines | 9.52 % (+0.58 prologue) | 9.94 % (+0.52) | none: no line holds more than 0.49 %; it is the search's control flow | **none proposed** |
| 3 | `pick_next_move`, the selection sort | 9.47 % | 9.11 % | the same pick, the first highest score in the tail, by a scan with no data-dependent branch; that no node changes is a requirement S401 must prove by INV-6 | **estimate +4 to +10 %**, derived under cost 3; ceiling the share |
| 4 | `generate_moves_body` | 4.44 % (+0.24 prologue) | 4.25 % (+0.26) | none found: bitboard serialisation, its mispredictions are loop exits, the capture flag already branch-free | **none proposed** |
| 5 | `threat_terms`, S101's family | 4.13 % | 4.46 % | as 1: S101's keep-or-drop | **none proposed** |
| next | the slider lookups, `get_bishop_attacks` and `get_rook_attacks` with the queen's call line, one family inlined at every caller | 7.41 % | 7.10 % | a per-square magic entry with the shift precomputed (S402, portable), and PEXT (S032); that attack sets and nodes stay the same is a requirement each must prove by perft and INV-6 | **estimate +0.8 to +1.5 %** for the entry, **+2.2 to +4.6 %** for PEXT alone, derived under "Next" |

Charged to `(outside a function)` and to nobody in the table: `quiescence`'s prologue (0.31 / 0.32 %), and the
`unpacked_move_t` constructor in src/data_structures.hpp, whose braces are indented inside its struct (1.44 / 1.27 %
over its lines). The detail file prints both, and the reader's docstring says why.

**The ranked list** (accept (3)), by expected gain over risk, against DEC-266's method. Below its 2 % threshold a
speed verdict is read against the session's own A/A floor, with a layout check. That floor is the A/A's largest
interval bound, and it was 0.14 to 0.78 % on cycles in the four cost readings' six sessions (the `A/A floor` lines
of `S121_cost_reading.txt`, `S123_cost_reading.txt`, `S125_cost_reading.txt` and `S101_cost_reading.txt`). Gains
under about 0.5 % are not resolved here:

1. **S401, the move picker** (cost 3). Estimate +4 to +10 %; risk low. Every corner is above the 2 % threshold and
   far above every measured floor.
2. **S032, PEXT.** Estimate +2.2 to +4.6 % on bench, +2.1 to +4.3 % on pos11, alone on today's code. Risk low to
   medium: two code paths; PEXT is microcoded on AMD before Zen 3; the Mac has none. The low corner sits just above
   the 2 % threshold, so the timing is planned by DEC-266's method, which reads a result on either side of it. Every
   corner is above every measured floor.
3. **S402, one magic entry per square, the shift precomputed** (the lookups' portable half). Estimate +0.8 to
   +1.5 %; risk very low. The band is under the 2 % threshold, so DEC-266's method reads it. The whole band is
   above every A/A floor measured here, so a zero is not the expected reading; its low end sits just above the
   highest floor, and the change counts only when its own interval lies wholly beyond the session's floor.
4. **S030, the 16-bit move.** A guess, not derived: 0 to +0.5 %. Its basis is that the misses it could save are
   under 0.1 % of modelled cycles. Risk medium and wide. The guess sits at and under the measured floors, so a
   timing may not resolve it. **Proposed: retire.**

Not ranked, with the reason:
- the evaluation's stage and `threat_terms`: no neutral cut; phase two replaces the hand-written evaluation.
- `negamax_at` and the generator: no concentrated cost.
- `score_move`'s out-of-line call, 2.11 calls a node on bench and 2.54 on pos11. Its call overhead is a guess of 0.5
  to 0.9 % of instructions, at 5 to 10 instructions of call and return over 9.69 M calls. That is at the measured
  floors' top, and S270 found inlining here a layout effect.
- `see_ge`, make and unmake: no cut found.

**S126's refit** does not move the ranking (a note at the end). The release baseline is re-taken on the frozen
tree, and that is placed in S388's file.

## The run

- **Instrument.** samply, the 2026-10-08 audit's profiler, cannot record here while `kernel.perf_event_paranoid` is
  2 (TOOLCHAIN.md), and lowering it needs root. The profile is valgrind 3.22's callgrind with `--cache-sim=yes
  --branch-sim=yes`. It charges every instruction to its source line and adds simulated cache misses and
  mispredicted branches. These are read beside kcachegrind's cycle estimate:
  CEst = Ir + 10 (Bcm + Bim) + 10 (I1mr + D1mr + D1mw) + 100 (ILmr + DLmr + DLmw).
  CEst models a CPU, not this one. Callgrind's branch predictor is 16384 two-bit counters indexed by the branch's
  address and recent history, "typical of ... around 2004" (valgrind's manual, "Branch Simulation Specifics"), and
  it reports counts, not cycles. Valgrind took the LL cache from the machine's L3, 12 MiB, adjusted to 24-way.
- **Machine and state.** The workstation, i7-8700K, 12 threads, governor `powersave` (read, not set).
  `/proc/loadavg` was 0.19 at 05:20:49 and 0.17 at the run's start, with no `NO_COMPILE`; 0.78 after the counters
  stage.
- **Binaries.** `build` is the configuration the matches play (Release, native, padded); `build-prof` is the same
  plus `-g`. Their `.text` sections were compared byte for byte and are identical (sha256 4af1ebecc74ee61f, 287766
  bytes; the run's console), so the profiled code is the timed code. `bench` is 4586026 on both, the history's last
  `Bench:` line; pos11 is 36598416 nodes on both. The profile-guided release build is not what the matches play and
  was not profiled.
- **Workloads.** `chesso bench` (depth 14, 8 positions, the gate's signature) and pos11, S020's 300 positions at
  depth 11 through `adocs/data/S135_cost.py workload` (the cost readings' workload). The audit used `bench 19` and
  100 positions at depth 11 on the MacBook.
- **Real counters,** `tools/perf_counters` on `build`, 5 runs each, in the window (`S345_profile_counters.tsv`).
  - bench, median: 10382750560 instructions, 5382035348 cycles, IPC 1.93, wall 1.19 s (3.86 M nodes a second).
  - pos11, median: 87109120721 instructions and 45909353460 cycles, IPC 1.90, wall 10.33 s.
  - bench's five instruction counts agree within 97, pos11's within 803. Cycles spread 1.3 % on bench (the first
    run high) and 0.2 % on pos11.
- **Callgrind matches the hardware.** Callgrind counts each iteration of memset's `rep` instruction, while the
  counter counts it as one instruction. Without those iterations callgrind's totals are 1.00015 (bench) and 1.00063
  (pos11) times the counter's. So the Ir shares below are shares of the real instruction counts, to within memset's
  1.41 % (bench) and 0.51 % (pos11).
- **What depends on load.** Only the counters' cycles and wall, taken in the window. Every callgrind count is a
  simulation and does not. The callgrind stage ran after the window closed, at a load up to 6.7.

## Against the 2026-10-08 audit

That audit profiled `29348c5` on the MacBook (M1, Apple clang, samply over `bench 19`). Different CPU, compiler,
profiler and workload, so the shares compare in size only and the scan counts per node, not in total.

| item | 2026-10-08, M1 samples | now, bench | now, pos11 |
|---|---|---|---|
| the selection sort, share | at least 8.1 % | 9.47 % | 9.11 % |
| elements scanned in `negamax_at`'s copy | 91.9 M over 4.08 M nodes, 22.5 a node | 87.6 M over 4.59 M nodes, 19.1 a node | 700.1 M over 36.6 M nodes, 19.1 a node |
| elements scanned in every copy, `quiescence`'s included | not counted | 89.2 M, 19.5 a node | 710.7 M, 19.4 a node |
| `make_move` | 7.93 % from the main loop (searched and pruned; F01 then removed the pruned) | 6.47 % at every site, inclusive | 5.70 % |
| the gives-check test | `is_check` after the make, 3.61 % | `move_gives_check` before it (S268), 3.88 % inclusive | 4.33 % |
| `see_ge` | 4.26 + 1.27 + 3.21 = 8.74 % over three sites | 6.48 % inclusive (S269 removed the dead calls) | 5.57 % |
| `game_tables()` | 0.52 % | 0.25 %, still out of line, 1.94 calls a node | 0.32 %, 2.55 a node |

The audit's count is "element scans in `negamax_at`" (`adocs/audit/2026-10-08_performance.md`, "Checked, not
findings"). The like-for-like row is `negamax_at`'s copy: the detail file splits the sort's counts by the symbol each
inlined copy runs in. The audit's two profile-led findings landed as S268 (+7.16 %) and S269 (+2.09 %), and their
targets shrank as those numbers say. The selection sort did not move. The audit listed it under "checked, not
findings" because sorting a stage once changes the order of equal scores. A faster scan that keeps the order is not
that change; it is cost 3.

## Against S121's, S123's, S125's and S101's cost stamps

The four stamps are the cycles each family added over its own parent, in that step's own session (bench 16 and
pos11 together, "all"). They landed in the order S121, S123, S125, then S118's pawn table, then S101. The table says
where each family's code is now, by the source functions and lines that carry it. The split is approximate: one
source line can serve two terms.

| family | stamp | its code now, bench | pos11 | reading |
|---|---|---|---|---|
| S101, threats | all +4.68 %, taken after S118 | `threat_terms` 4.13 % and the unions' OR in the piece loop 0.15 %: 4.3 % | 4.46 + 0.11: 4.6 % | stands whole; nothing reclaimed it |
| S121, mobility area and pins | mask 5 +3.22 % (all +3.38 %) | `pinned_pieces` 0.88 % inclusive (both its calls are the stage's) and the area, pin and pawn-attack lines 1.70 %: 2.6 % | 0.90 + 1.56: 2.5 % | stands |
| S123, passers | +4.96 % | the part paid at every call: `passer_family_side` 0.59 %, its `is_attacked` call 0.30 %, `chebyshev` (the kings' distance) 0.26 %, `candidate_passers` 0.08 %, part of `outside_pawn_terms` 0.21 %: 1.2 to 1.4 % | 1.28 + 1.06 + 0.87 + 0.03 + 0.26: 3.2 to 3.5 % | the per-call part stands, more than twice as heavy on pos11; the pawn-only part is behind S118's table |
| S125, structure | cand +3.50 %, all +4.20 % | inside `pawn_pass`, 0.80 % inclusive with S123's pawn-only part, run only on a pawn-table miss (209214 fills against 2244712 cheap-stage calls, 9.3 %) | 0.33 %, misses 3.7 % | reclaimed by S118 |

So 9 % of bench's instructions and 11 % of pos11's are the four families' code now.

**No total is formed against the stamps, and S118 is not subtracted from them.** S118 cached the whole pawn pass,
12.69 % of instructions and 554 a call at its parent (DEC-046's void note, and S118's step file). That pass held the
pawn-only parts of S123 and S125 and every earlier pawn term, so its −6.29 % and −6.54 % cycles cannot be split
among the families. The stamps are also cycles over each parent at its own time, while the shares here are
instructions of today's tree. Each row's reading stands alone. Round one subtracted S118's saving from the four
stamps' sum and called the result agreement; that subtraction is withdrawn.

The whole evaluation is 30.20 % of bench and 32.12 % of pos11, measured at the search's two entry points, inclusive.
The expensive stage is 23.30 % inclusive on both, the cheap stage `cheap_score` 4.96 % and 7.27 %, and the rest is
the entry points' own code. The lazy shortcut skips the expensive stage on 718016 of quiescence's 1729279 calls on
bench (41.5 %) and 5609975 of 14808589 on pos11 (37.9 %).

`2026-12-01_plan_adversarial-F12` quotes S125 at +3.20 % and S101 at +4.06 %. Their stamps read cand +3.50 % and all
+4.20 % (S125), and all +4.68 % (S101); +3.203 and +4.064 are confidence bounds in S125's reading. This reading uses
the stamps.

## The five costs, one by one

**1. The expensive stage's own lines.** The piece loop (each piece's attack set, its mobility count over S121's area,
its king-zone hits) and what is inlined into it besides the lookups and `threat_terms`.

Instructions a call can be counted three ways, and the three differ by a factor of two:

- **symbol self**: what callgrind charges to the compiled function itself. That includes everything the compiler
  inlined into it and excludes what it calls out of line.
- **own source lines**: the instructions whose source line lies inside the function's own body in src/, wherever
  they were compiled. Inlined helpers' lines are excluded, and so is its prologue (charged to its signature line).
- **inclusive**: every instruction executed from the call's entry to its return, out-of-line callees included.

| a call, bench / pos11 | calls | symbol self | own source lines | inclusive |
|---|---|---|---|---|
| the expensive stage | 1526696 / 14351993 | 1544 / 1364 | 799 / 702 | 1608 / 1422 |
| the cheap stage, `cheap_score` | 2244712 / 19961968 | 218 / 270 | 29.5 / 29.5 | 233 / 319 |
| `evaluate`, an entry point | 515433 / 5153379 | 46 / 46 | -- | 1883 / 1789 |
| `evaluate_lazy`, an entry point | 1729279 / 14808589 | 56 / 56 | -- | 1278 / 1277 |

Round one gave 1544 / 1364 and 218 / 270 as "the stage's own code"; they are symbol self.

**A later comparison with a network's cost uses the inclusive count at the two entry points**, with the whole
evaluation's inclusive share (30.20 / 32.12 %). The network replaces everything below those calls. An inclusive
count does not move when the compiler inlines differently below the entry points, which moves symbol self, or when
code moves between functions, which moves own source lines. That holds while `evaluate` and `evaluate_lazy`
themselves stay out of line: the reader reads inclusive cost from callgrind's `calls=` records, and an inlined call
leaves none. The accumulator updates in `make_move` (`eval_add_piece` and
`eval_remove_piece`, 2.05 / 1.81 % of instructions) sit outside those calls; they compare with the network's own
updates, apart. The per-call figures depend on the lazy shortcut's skip rate above. The release's figures are the
frozen tree's (the last section), not these.

*Cut:* none behaviour-neutral found. The stage reads each piece's attacks once (S263's finding still holds), and
the static score already comes from the transposition table where an entry carries it (S094). What remains is the
terms themselves: dropping or merging one changes the score, so it is a family's keep-or-drop under DEC-259, and the
network of phase two replaces the stage whole. *Worth:* none proposed.

**2. `negamax_at`'s own lines.** Diffuse. Its hottest line, the scoring loop's head, is 0.45 % (bench) and 0.49 %
(pos11), and every other line in its body is under 0.46 %. Its prologue, on its signature line, is 0.58 % and 0.52 %.
*Cut:* none short of restructuring the search. *Worth:* none proposed.

**3. The selection sort.** `pick_next_move` (src/search.cpp) scans the unvisited tail for the first highest score
at each pick. GCC compiles the scan branchy and scalar, 10.9 instructions an element on average: lines 854 and 855's
instructions over the elements scanned (line 855's conditional branches), 974.5 M over 89.2 M on bench. In quiescence's copy in `build-prof`
(0x1c578 to 0x1c5b0) the common path is a load, a compare and a `jl` on the data, and seven instructions of index and
address bookkeeping.

- bench: 89.2 M elements scanned at 6.39 M picks, 14.0 elements a pick, 1.39 picks a node.
- pos11: 710.7 M at 52.3 M picks, 13.6 a pick, 1.43 a node.
- Lines 854 and 855 are 9.25 % of bench's instructions and 8.89 % of pos11's.
- The sort holds 21.4 % and 21.7 % of all simulated mispredicted branches, the largest share of any function,
  against 0.38 % and 0.33 % of the L1 data misses.

*Cut:* return the same index, the first maximum, by a scan without a data-dependent branch. That can be a two-pass
vector form (the maximum, then the first index equal to it) or a branchless scalar one for short tails. Equal scores
are meant to keep today's order. Whether they do is not established by this argument: S401 must show it by INV-6
before anything else. The play-altering form the 2026-10-08 audit set aside (sorting a stage once) is not needed.

*Worth, an estimate, derived.* `S345_profile.py detail` prints this arithmetic under "Estimates", with the
assumptions as named constants:

1. **Measured.** On bench the sort executes 997.5 M instructions, 156 a pick over 6.39 M picks, with 18.9 M
   simulated mispredictions. On pos11: 7.98 G, 153 a pick over 52.3 M picks, and 167.7 M. Real cycles are 5.382 G
   and 45.909 G, the counters' medians.
2. **Assumption C:** a removed instruction costs at least 0.25 cycles, a four-wide core at full issue. Its upper
   value is derived, not assumed. It is the largest price at which the run's instructions, plus all its simulated
   mispredictions at the corner's K × P, do not exceed the measured cycles: at K = 1 and P = 20, 0.348 on bench and
   0.349 on pos11. Round two used 0.5, just under the run's 1 / IPC = 0.52, which already holds the misprediction
   stalls that corner then priced again; that corner implied 1.29 times the measured cycles, and is withdrawn.
3. **Assumption P:** a mispredicted branch costs 15 to 20 cycles, the range usually quoted for this core family.
   Callgrind models no timing, and nothing here measures it.
4. **Assumption K:** real mispredictions are 0.5 to 1.0 times callgrind's. Callgrind's predictor (above) cannot
   show what a newer one learns: patterned branches such as loop exits whose trip counts repeat. Line 855's compare
   depends on the data, and no predictor learns that much better. `tools/perf_counters` counts no branches, so the
   real count is unknown.
5. **The sort's cycles:** Ir × C + mispredictions × K × P = 7.3 to 13.5 % of bench's cycles, 7.1 to 13.4 % of
   pos11's. Round one's "roughly 9 to 12 %" sits inside this band and is withdrawn for it.
6. **Assumption NEW:** a two-pass vector pick that keeps the first maximum costs 30 to 45 instructions a pick:
   about 21 fixed (the horizontal maximum, the tail, the index, the swap) plus about 0.9 an element. This is counted
   from its instruction mix, not compiled.
7. **Removed:** the sort's instructions less NEW a pick, 710 to 806 M on bench. Also removed are the compare's
   mispredictions, 10.3 M. At the low end the vector loop's exit adds one back a pick (6.39 M), leaving 3.9 M.
8. **Saved:** 3.85 to 9.05 % of bench's cycles, nps **+4.0 to +10.0 %**; on pos11 3.77 to 9.04 %, **+3.9 to
   +9.9 %**.
9. **Cross-check: no corner may imply more cycles than the run measured.** The run's instructions at the corner's
   C, plus all its simulated mispredictions at its K × P, are 0.605 (bench) and 0.601 (pos11) of the measured
   cycles at the low corner, and 1.000 at the high corner, by the derivation of C's upper value.

So **+4 to +10 % nps, an estimate**. The low end takes every assumption at its least favourable. Round one's
"+3 to +8 %" had no written derivation, and round two's "+4 to +13 %" priced its high corner's mispredictions twice;
both are replaced by this band. What would take it below the low end: a real
predictor missing the compare under half as often as callgrind's, or a vector pick costing over 45 instructions.
S401 measures it.

**4. `generate_moves_body`.** 4.44 % and 4.25 % (with the prologue 4.69 and 4.51 %), over 2.18 M and 19.9 M calls of
its instantiations. Its hottest lines are the target loop's store (0.71 % on bench) and the two serialisation loops'
exits. Together they hold its 8.7 % and 7.6 % of the mispredicted branches. *Cut:* none found. *Worth:* none
proposed.

**5. `threat_terms`.** S101's family, 4.13 % and 4.46 %, with 3.6 % and 3.0 % of the mispredicted branches. Its cost
is its stamp's (above). *Cut:* as 1. *Worth:* none proposed.

**Next, the slider lookups** (S032's and S402's target). `get_bishop_attacks` and `get_rook_attacks`
(src/bitboard.hpp) are inlined at 85 and 86 sites, and called from the evaluation, the generator, SEE, the
gives-check test and the pin masks. They are 7.41 % of bench's instructions and 7.10 % of pos11's.

By line, bench and pos11:

| line | bench | pos11 |
|---|---|---|
| the mask | 1.52 % | 1.41 % |
| the magic multiply | 1.31 % | 1.26 % |
| the shift | 2.61 % | 2.55 % |
| the table load | 1.86 % | 1.80 % |

That is 7.29 % on bench and 7.02 % on pos11. `get_queen_attacks`' call line (76) adds 0.12 % and 0.08 % to make
7.41 % and 7.10 %. GCC rebuilds `64 - relevant_bits[index]` at each lookup. Statically, from `S345_profile.py
disasm` over build-prof's binary, that is 563 instructions on line 52 over 85 sites (6.6 a site) and 372 on line 66
over 86 (4.3 a site). Static counts weigh every site alike.

*Cut, two ways.* Both keep the attack sets by design. That nodes stay the same is again a requirement each step
proves by perft and INV-6.

- (a) **S402.** One entry per square holds the mask, the magic and the shift already subtracted, the layout the
  magic-bitboard literature describes. It works on every platform.
- (b) **PEXT, S032.** One instruction does mask, multiply and shift, which also shortens each lookup's dependency
  chain: and, multiply and shift take 1 + 3 + 1 cycles, PEXT takes 3 (Intel's figures since Haswell).

*Worth, an estimate, derived* (the same printout and assumption C; these cuts remove no misprediction). C's upper
value here is 0.455 on bench and 0.460 on pos11: the largest price consistent with the measured cycles once every
misprediction in the run carries the model's least price, K 0.5 × P 15. Round two priced these high corners at 0.5,
which implies 1.09 (bench) and 1.08 (pos11) times the measured cycles under that least price; those corners are
withdrawn. The detail file's cross-check lines print each corner's ratio: 0.605 and 0.601 at the low corners, 1.000
at these.

- **(a)** At both corners it removes the shift lines' excess over two instructions a site (a load of the stored
  shift and the shift), 1.64 % of bench's instructions and 1.60 % of pos11's. Priced at 0.25 cycles each, and at the
  upper value above, that gives **+0.8 to +1.5 % nps** on bench and +0.8 to +1.4 % on pos11. The shift amount is off
  the occupancy's dependency chain. If the removed work sat in issue slots that were idle anyway, the gain is
  lower, and this method cannot exclude that.
- **(b)** It keeps one or two instructions of the mask, multiply and shift lines (static counts per site, as above)
  and removes the rest: 4.39 to 4.91 % of bench's instructions, 4.22 to 4.72 % of pos11's. At the same two prices
  that gives **+2.2 to +4.6 % nps** on bench and +2.1 to +4.3 % on pos11, the shorter chain not counted. On top of
  (a) it is less by (a)'s part, since both remove the shift lines.

The evaluation's share of these lookups goes with the hand-written evaluation in phase two; the generator's, SEE's
and the pins' stay.

**Beside them.**
- make and unmake are 6.47 and 4.65 % inclusive on bench, 5.70 and 4.11 % on pos11. The accumulator updates,
  the source functions `eval_add_piece` and `eval_remove_piece`, are 2.05 and 1.81 %; they are the NNUE hook, which
  stays.
- `see_ge` is 6.48 and 5.57 %, its two early exits already in front.
- `score_move` is 4.64 and 5.44 % over 2.11 and 2.54 out-of-line calls a node.

**Fixed costs, absent from play.**
- memset is 1.41 % of bench's Ir. Of that, 1.27 % is `tt_reset`'s, eight calls, one for each bench position. It is
  also 67 % of bench's simulated LL misses.
- `initialize_game_const_data` is 0.25 % and `book_is_valid` 0.02 %.
- bench's nodes per second carry these costs. On pos11 they are 0.51 %, 0.03 % and 0.003 %.

## S030 and S032 on this profile

- **S030** halves the move list's entries. The list does not miss.
  - The selection sort, its largest reader, holds 0.38 % and 0.33 % of the simulated L1 data misses and none of the
    LL misses. It reads `scores[]` (int, untouched by S030) more than `moves[]`.
  - The generator's store into the list is 0.54 % and 0.58 % of the L1 misses.
  - All L1 data misses together are 3.0 % of the modelled cycles on both workloads, so the list's part is under
    0.1 %.
  - A 16-bit move in the table entry makes it 18 bytes, still three to a 64-byte cluster, so the table holds no
    more entries.
  - Meanwhile `MOVE_PIECE`'s reads become loads from `board->squares` at the history and countermove sites.
  - **Worth, a guess, not derived: 0 to +0.5 %, at and under the A/A floors measured here (0.14 to 0.78 %), so a
    timing may not resolve it; risk medium and wide (six areas). Proposed: retire, by a decision.**
- **S032** targets the lookups. Its file's "about 1 % of perft" stands beside the published pair it quotes, 13.5 s
  against 12.8 s, which is 5.2 % of perft time. This profile prices the search directly: estimate +2.2 to +4.6 %
  alone. Its low corner sits just above DEC-266's 2 % threshold, so DEC-266's method plans the timing. **Proposed: keep, ranked second.** If
  S402 lands first, it is S032's fallback, and S032's own gain is less by S402's part.

## Whether S126's refit owes a re-take

**The release baseline is re-taken on the frozen tree, not argued from this one.** S345's 2026-12-04 amendment
makes this profile also the hand-written evaluation's cost at the release, the figure a network's cost is later
compared against. That figure is the release tree's own. The re-take is `adocs/data/S345_profile.sh run`, with a new
`OUT`, on the tree S387 leaves, which S388 freezes. The three per-call numbers above are recorded from it for both
stages and both workloads, and its inclusive count at the two entry points is the one a network is compared against
(cost 1, while both stay out of line). The re-take costs 1.5 minutes of counters in a quiet window, then about 30
minutes of callgrind that load does not affect. It is placed as a dated amendment in
`adocs/plan_todo/S388_final_second_tier_and_mutation_pass.md`, the step that holds the frozen tree in a compile
window. The reading it leaves under `adocs/data/` is what S391's record cites. This run's figures remain phase one's
tree at `02c12ad`.

**A note on the ranking, which the refit does not move.** S126 is the same source with 1131 of 1149 constants
changed. New constants mean new trees, so the mix of quiescence and main-search nodes moves, and so do the list
lengths. bench and pos11 are already two different trees of the same code:

- their five largest shares differ by at most 0.42 points;
- the largest difference in any single function's self cost is the cheap stage's, 1.5 points (S123's passers).

The ranking rests on gaps far wider:

- the selection sort is 9.1 to 9.5 % of instructions and a fifth of all mispredictions;
- the lookups' removable part is 1.6 to 4.9 %;
- S030's ceiling is under 0.1 %.

A refit could also change the compiled evaluation, where it fits a whole liveness-flagged group to zero. That is
not argued here, because the re-take above reads the frozen tree's code as it is. S401 re-takes this profile on its
own result anyway (its accept (5)).
