# Specs

What the software must do. Precedence: specs beat plan beat status. Code that
disagrees with this file is a bug or an unrecorded decision.

## What is being built

**The end goal: the strongest CPU chess engine in the world, built by
AI-driven development — open source under the MIT licence, and it stays MIT
(DEC-104).** Nothing is copy-pasted from another open-source project. The
techniques are bleeding edge: taken from the literature and research, invented
on the spot, or adapted — never copy-pasted — from other open-source engines
where their licence consents. The evaluation end-state is an own NNUE, or
whatever supersedes it, trained by this project on its own data — parked until
phase one, the engine without a network, is closed (DEC-054, DEC-071, DEC-384).
Every change is
decided by rigorous testing — SPRT and the other modern methods — with
specialized tools taken where they exist and built ad hoc where they do not,
for training, fine-tuning and testing. "CPU engine" names the arena: it plays
on CPUs, and a GPU may serve training, never play.

Built on the `achesso` branch — *agentic chesso* — to find out what AI-driven
development can produce. It is founded on the owner's own bitboard engine, its
test framework and its fastchess SPRT scripts, and on nothing else. DEC-013.

Phase one is the engine without a network: it reaches the level the published
literature describes, by reading documented technique and implementing it here
(DEC-014), and it ends when the rating is certain (DEC-385), its open points
are closed or moved to phase three by name, the code is cleaned up and the
engine is versioned. Phase two adds the network. Phase three re-evaluates what
phase one carried over. `adocs/plan.md` is phase one. DEC-384.

**Measured strength, 2026-12-04: the 3000 claim is met by DEC-258 (1) (R 3034.87
>= 3000 at 10+0.2 over nine anchors, 2026-12-02), and the rating is certain by
DEC-385 over sixteen anchors (R - h 3023.17 at 10+0.2 and 3029.91 at 30+0.6,
S375, DEC-389; the interval covers less than its nominal 95 %).** The anchor
mean R over 9 anchors is 3034.9 on the CCRL Blitz scale at
10+0.2, h +/- 37.3, the interval 2997.5 to 3072.2, spread 140.9 (S152, DEC-258
(1), `adocs/data/S152_gauntlet_reading.txt`). 6012 games of `0178dd8` at 10+0.2,
Hash 128, against 9 anchors from 7 families on the list computed 2026-11-28:
Blunder 7.1.0 (2388) 2981.1, Leorik 2.1 (2567) 2952.1, Blunder 8.5.5 (2662)
3083.5, Nawito 22.07 (2743) 3040.9, Leorik 2.4 (2829) 3093.0, Puffin 5.0 (2978)
3036.9, Weiss 1.1 (2987) 3045.9, FabChess 1.16 (3053) 3079.9, Stash v30.0 (3153)
3000.5. The claim's bar is the point estimate (DEC-258 (1)); h is t(0.975, 8) s
/ sqrt(9) over the solves (DEC-369 (1)). Beside it and not moving it, the same
gauntlet at 30+0.6 reads 3043.9 over 9 anchors, h +/- 26.5, the interval 3017.4
to 3070.5, spread 119.9 (2026-12-03, `adocs/data/S152_second_reading.txt`).
**The owner's bar for certainty is R - h at or above 3000 at both controls
(DEC-385), set after the claim had been read, and S375 met it on 2026-12-04
(DEC-389): over sixteen anchors, the nine and seven admitted on 2026-12-03, the
pooled reading is R 3045.7, h +/- 22.5, R - h 3023.2 at 10+0.2 and R 3044.3,
h +/- 14.4, R - h 3029.9 at 30+0.6 (`adocs/data/S375_ext_10_reading.txt`,
`adocs/data/S375_ext_30_reading.txt`). The interval covers less than its
nominal 95 %, the set having been extended after the first interval missed
(DEC-385 (2)). The rating is certain; phase one still ends only with its open
points closed and the engine versioned (DEC-384).** The
conditions differ from the list's, beside h and not measured: the list plays
ponder off, a general book to 12 moves and up to 6-piece tablebases at the
equivalent of 2'+1" on an i7-4770K; the gauntlet plays `8moves_v3.pgn`, no
tablebases for anybody, twelve games at once on six physical cores, every engine
at its defaults but Hash, which leaves Stash v30.0 its 100 ms move overhead,
half of 10+0.2's increment, FabChess 1.16 its 25 ms, and Weiss 1.1 without the
tables it has on the list. Each weakens an anchor here against its list rating;
Stash v30.0's solve was higher at 30+0.6 (3011.2) than at 10+0.2 (3000.5). This
is the claim; S267's reading of 2026-12-01 below is the history it follows.

**Measured strength, 2026-12-01, a reading and not the claim: the anchor mean R
over six anchors is 3043.1 on the CCRL Blitz scale, h +/- 29.8, spread 71.1**
(S267, DEC-366, DEC-369, DEC-370, `adocs/data/S267_gauntlet_reading.txt`). 4676
games of `81db9a3` at 10+0.2, Hash 128, against S264's seven anchors, on the
list computed 2026-11-28. `rating.sh` voided the run on Stash v21.0's forfeit
rate (10 of 668, 1.50 %, every other engine 0), so under DEC-370 (2), fixed
before the run's first game, Stash v21.0's 668 games were removed and the other
4008 solved with `ordo` anchored on each of the six in turn: Blunder 7.1.0
(2388) 3062.5, Leorik 2.1 (2567) 3016.1, Blunder 8.5.5 (2662) 3051.6, Leorik
2.4 (2829) 3071.0, Weiss 1.1 (2987) 3057.4, Stash v30.0 (3153) 2999.9. h is
t(0.975, 5) s / sqrt(6) over those six solves (DEC-369 (1)); a six-anchor mean
is not the seven-anchor quantity DEC-366 names. The set is S264's, not S240's
five, and the first run of the night is void and read nowhere. **This is not
the 3000 claim**, which is S152's, with its second control (DEC-258 (1),
DEC-366): it is a measurement, dated, and S152's reading above is newer. The
2026-09-27 figure below is kept as the history it is compared against.

**Measured strength, 2026-09-27: chesso is approximately 2766 on the CCRL Blitz
scale, the five-anchor mean, spread 94.1 -- +207 over S088 on the same five
anchors** (S240, DEC-234, `adocs/data/rating_2026-09-27_S240_ccrl_blitz.md`).
3340 games at 10+0.2 against S088's reference set, solved with `ordo` anchored
on each in turn: 2762.0, 2702.6, 2794.2, 2773.1, 2796.7; without Leorik 2.1,
2781.5 and a spread of 34.7. The interval is no narrower than about +/-60 for
the reasons given for S088 below, and the run is `rating.sh` at HEAD, not a
replay of S088's settings (hash 128, concurrency 12, a different opening draw,
two-sided adjudication). The top anchor, Leorik 2.4 at 2830, still scores
above chesso, so the set still brackets it, barely. **What follows is S088's
measurement, kept as the history the new figure is compared against.**

**Measured strength, 2026-08-18: chesso is approximately 2559 on the CCRL Blitz
scale, 95 % ±25, and the figure is soft.** 3340 games against **five** rated
engines from **three families**, solved with `ordo` anchored on each in turn.
`adocs/data/rating_2026-08-18_S088_ccrl_blitz.md` is the record. **`./rating.sh`
at HEAD does not re-derive it** (2026-09-10_adversarial-F07, corrected
2026-09-11): the script runs `Hash` 128 where S088 ran 64, every core where
S088 ran 6 -- "this figure only", its own record says -- and a different
unseeded opening draw, and the concurrency-12 variant of that run was voided
as `S088_rated_c12_INVALID.pgn`. **S212 decided it gets no flag**
(2026-09-13, DEC-204): only `Hash` is hard-wired -- concurrency and rounds are
already overrides -- the opening draw cannot be reproduced at all since
`rating.sh` passes no `-srand`, and S212 itself made the resignation
adjudication two-sided (DEC-174), so no invocation at HEAD plays S088's
experiment whatever its hash and concurrency. 2559 is the record of one run,
not something the script re-derives. S088, DEC-072 and DEC-075 to DEC-077.

Soft because the reference set disagrees internally by **121.8 Elo**, four times
the 30 the procedure allows; approximate because the games were played at
`10+0.2` rather than the list's "equivalent to 2'+1" on an i7-4770K". S087
measured 2570 over four engines and two families (still recorded in
`rating_2026-08-18_ccrl_blitz.md`), and **`src/` is byte-identical between the
two runs** — the instrument changed, the engine did not.

**And the `+/-25` is one anchor's `ordo` interval, not the interval on the
number** (2026-09-10_adversarial, Part B): it carries no term for the
anchor-choice dispersion (SD 52.9 over the five solves), for the anchors' own
CCRL error (+/-11 to +/-18), for the 334 openings each played ten times, or
for the one-sided adjudication DEC-174 corrects, so the defensible statement
is that the interval is no narrower than about +/-60 from anchor choice and
statistics alone. Four documents quote the +/-25 as if it were the whole
interval; this sentence is where that stops.

**And it stays the measured figure until the engine is near 3000, DEC-108.** The
owner's decision on 2026-08-23: the rating is re-measured once, near the goal,
and not at a block boundary — a checkpoint buys information and no strength, and
no number it could return would reorder `plan.md`. S152 is that run and carries
both time controls, S128's anchor-spread question having folded into it. So
between here and there the evidence of progress is the per-change SPRT ledger
and nothing else, which is what makes each run's pre-registered reading
load-bearing rather than a formality. **An estimate is not a measurement and does
not belong in this file**: asked on 2026-08-23, the kept positive point estimates
since S088 summed to about +90, DEC-063's own correction factor cut that to
about +49, and S104's +18.22 % was unpriced because what a ply is worth here has
never been measured — so 2600 to 2650 was the honest answer and 2559 ±25 soft is
still the number.

**Adding a third family did not close the spread; it identified it.** With
Leorik 2.1 set aside the solved rating rises monotonically with the anchor's own
rating and flattens at the top, so the disagreement is scale compression rather
than one misrated engine: across a CCRL span of 440 Elo the measured differences
span 375.3, a ratio of 0.853. No reference set fixes that. The leading candidate
is the time control, and attacking it is nobody's step yet. DEC-077.

**The target is at least 3000 on that scale, and it is pursued without a
network.** DEC-071, 2026-08-18, the owner's decision. It is a goal and not an
invariant: nothing fails a test for being below it. Reachability was checked
against the same list, single-CPU entries read 2026-08-18 -- Stockfish 11 at
3565, Komodo 14.1 at 3482, Xiphos 0.6 at 3356, Ethereal 11.75 at 3346 and six
more above 3130, every one a hand-crafted evaluation one version below that
engine's first network -- and against the Leorik 2.x line on this machine, which
carries no network file at any tag and reaches 2917. DEC-054 stands: S029 is
parked and NNUE is not reopened. **The claim is read as S152's anchor-mean
point estimate at `rating.sh`'s standing control, 10+0.2**, with the interval,
the anchor spread and the second control reported beside it -- not as the
interval's lower bound (DEC-258, the owner's, 2026-10-08). `./rating.sh` is re-run **when substantial work has been
done to the engine**, which is the owner's judgement and not a threshold an
agent derives (DEC-074, superseding DEC-071's "any landed step an SPRT credits
with 20 Elo or more"). Per-change decisions stay with the SPRT. The gauntlet
still has to be re-read sometimes, because every other figure here is self-play
against an earlier chesso and the factor between the two scales is not yet
measured; it costs about 7.3 to 8.7 hours a time at 10+0.2 over the sixteen
anchors of `references.tsv`, the nine S152 set and the seven S375 added on
2026-12-03 (10688 games, 668 a pairing, DEC-383, DEC-385; 1231 to 1470 games
an hour measured), and 23.1 to 26.3 hours at 30+0.6 (461.7 and 406.4 games an
hour measured, S152's second control and S375's extension).

## Prime directive

Chesso never plays or accepts an illegal move and never corrupts its own board
state; a reproduced correctness defect outranks every strength, speed and
feature item on the plan.

## Invariants

Numbered, testable properties. Referenced by number from code comments, test
names and commit messages. What guards each one is the table below, moved here
from `adocs/testing.md` when the moltke v1 migration deleted that ledger
(DEC-109): the invariant and the test that fails when it breaks belong in one
place, and the ledger's other 88 rows were per-step records already held by
`plan_done/` and `decisions.md`.

- **INV-1 Move generation is legal-only and exact.** Perft counts match an
  independent oracle at every tested position and depth. A generator that loses
  moves is faster and wrong, so node counts are checked before any timing is
  printed.
- **INV-2 `make_move` and `unmake_move` are exact inverses.** Bitboards,
  `squares[64]`, hash, the pawn key, castling rights, en passant and the
  evaluation accumulators after an unmake equal their values before the
  matching make. The pawn key (`board_t::pawn_hash`, S099) is maintained by the
  same three-function alphabet as the hash, from the pawns' own piece-square
  keys and nothing else, and equals `compute_full_pawn_hash()` at every node;
  `unmake_move` undoes it by xor, because `history_entry_t` stays 16 bytes.
- **INV-3 `generate_captures` and `generate_quiets` partition
  `generate_moves` exactly.** Same multiset, no overlap, no quiet move in the
  capture list.
- **INV-4 The incremental evaluation accumulators equal a full recomputation.**
  `material`, `psqt` (both piece-square sums packed into one `score_t` since
  S117) and `phase` are maintained by `make_move`;
  they must agree with rebuilding them from the bitboards, at every node.
- **INV-5 `evaluate()` is side-to-move relative.** Positive means the side to
  move is better. Callers apply no sign, and mirroring a position mirrors the
  side to move, so the score agrees rather than negates.
- **INV-6 A change is retained only against a measurement.** A change claimed
  behaviour-neutral proves it with identical node counts and identical best
  moves from `tools/search_bench.py`, and **is not sent to a match**: an SPRT
  cannot resolve a speed-up below about 0.24 % at short time control and spends
  a night saying so, so the strength claim is the interleaved timing converted
  at the published 1.43 Elo per percent of nps at long time control and 2.10 at
  short, named as a conversion and never as a verdict (2026-08-19, DEC-083). A
  change that alters play is retained only with an SPRT verdict against a named
  commit, and a verdict of zero is recorded as zero. (2026-08-13, S037: the
  count the tool reads is the whole search's, cumulative over every iteration,
  so the identity covers the whole tree.
  Before S037 `info nodes` was the current iteration's own count and the tool
  compared the final iteration alone — about half the search — so a change that
  altered depths 1..n-1 could pass. Every node figure recorded from the tool
  before that date is a sum of last iterations.)
  A verdict that moves a pruning or reduction parameter has its class read
  once more at a control four times `8+0.08` -- one fixed 1000-pair match at
  `32+0.32` with `Hash=64`, at the block boundary beside S199's drift point,
  an estimate with its interval and never a verdict -- before its magnitude is
  banked (2026-09-12, S151, DEC-202).

  **The baseline the tool reproduces today, from S203 on 2026-09-08:**
  `121530 / 801481 / 72924` at depth 9 and `636677 / 3520847 / 494098` at depth
  12, best moves `c3d5` / `e2a6` / `d7c8q` at both, and `bench` **26851183** --
  **26491479 from S207 on 2026-09-11**, which moved the bench total without
  moving one `search_bench` count, for the reason the search row gives, and
  **30046849 from S208 the same day**, which moved it again for a different
  reason: the bench set's one illegal position became legal (DEC-177), so the
  eighth tree is a different tree. `search_bench` did not move at either step.
  S203 redrew the Zobrist keys, which moves node counts once by design -- which
  positions share a transposition-table slot changes, so a cutoff is found or
  missed one ply earlier. The best moves did not move. Every node figure this
  file records against a named commit *before* that step is still what that
  comparison read; the sets are not interchangeable, and a behaviour-neutral
  claim is checked against its own parent's baseline, which `tools/gate.sh` does
  by construction.

  **The magic numbers are this project's own output, under a seed it chose.**
  The 128 sliding-attack constants in `src/bb_tables.hpp` come from
  `./build/tools/magic_gen magics --seed 20260904`, splitmix64 written out in
  `src/bitboard.cpp` as `project_random_next` with the seed beside it as
  `CHESSO_PROJECT_SEED`. They share **0 of 128** values with the set that stood
  here until 2026-09-08, which was generated in this repository in 2023 under a
  public tutorial's seed and coincided with that tutorial's published set value
  for value. `magic_is_collision_free` is the predicate the generator accepts a
  candidate with and the fast suite runs over all 128, with a zero magic as the
  precondition proving it can fail. Node-identical by construction: a magic is a
  perfect hash into a table whose size is fixed by the relevant-bit count, so a
  different valid set moves which slot an occupancy lands in and nothing
  `generate_moves` returns. S179, DEC-132.

  **The Zobrist keys are drawn the same way since S203, and the exposure is
  closed.** `init_zobrist` fills its 851 keys from `project_random_next` seeded
  with `CHESSO_PROJECT_SEED`, in the order pieces, castling, side, en passant --
  an order that is load-bearing, since the tool and the fast suite both replay
  it. Until 2026-09-08 they came from `std::uniform_int_distribution<uint64_t>`
  over `std::mt19937_64`, whose result the standard leaves
  implementation-defined, so the keys, the table indices and every node count
  recorded here were a property of the standard library as much as of this code;
  they matched between glibc and Apple libc++ when the MacBook handover check
  ran, which was a measurement and not a guarantee. `magic_gen zobrist --seed
  20260904` reports `matches init_zobrist: yes`, and the fast suite asserts the
  851 values equal that draw and that none is zero, all are distinct, no pair XOR
  equals a key and no two pair XORs are equal -- the linear-independence rule at
  the subset sizes that can be enumerated. Closes
  `2026-09-04_test_review-F08`. DEC-139, DEC-154, DEC-156.

  **Since S189 the neutral half is enforced rather than performed.** The
  `bench` command prints one node signature over eight fixed positions at
  `BENCH_DEPTH`, every commit touching `src/` carries it in its message as
  `Bench: <n>` or claims `No functional change` (DEC-140), and `tools/gate.sh`
  runs the TESTS rule's chain and then refuses a message whose number is not
  the one the built binary prints. `tools/search_bench.py` keeps the timing and
  per-position role; the gate is the number a script can read, which is what
  INV-6 had never had.

| invariant | what fails when it breaks |
|---|---|
| INV-1 | `test_movegen` *"shallow perft matches every column"*; `test_perft`, `ctest` label `slow`, over **nine** columns since S205 -- the four check columns its assets carry were parsed or ignored and never compared before that; `bench_movegen`, which verifies its counts before printing a single timing |
| INV-2 | `test_engine` *"hash and board survive make/unmake"*; `test_invariants` *"accumulators and squares survive make/unmake over the corpus"*, which compares `squares[]` against the bitboards and the whole `board_t` against its pre-make copy after every make and unmake, in every build (S190), and since S099 the pawn key against `compute_full_pawn_hash()` after every make, with the key required to move on every move that changes the pawns and on no other; `squares_match_bitboards` and the pawn key's oracle, asserted in `make_move_impl` and `unmake_move_impl` in Debug |
| INV-3 | `test_movegen` *"captures and quiets partition the list"*, 90.5 M assertions over a three-ply tree from every test FEN |
| INV-4 | `test_invariants` *"accumulators and squares survive make/unmake over the corpus"*, 2.1 M make_move calls, and *"the oracles see a planted drift"* for its precondition; `eval_accumulators_match`, asserted in `make_move_impl` and `unmake_move_impl` in Debug, called by the test in every build. Both gated builds are Release, where the asserts are dead, so until S190 nothing the gate ran enforced this (2026-09-04_test_review-F01) |
| INV-5 | `test_evaluation` *"colour symmetry over every test position"* and *"a mirrored start position is balanced"*; since S099 *"a mirrored position reads the same corrected score"*, the pawn correction learned and applied side-to-move relative; since S123 *"the passer sets mirror exactly under board mirroring"* and *"the passer family's counts mirror exactly"*; since S125 *"the structure family's sets mirror exactly"* and *"the structure family's counts mirror exactly"*, and `test_search` *"a side's observation moves its own slot and no other"*; since S118 *"a mirrored position reads the same through one table"*; since S101 *"the threat family's sets mirror exactly"* and *"the threat family's counts mirror exactly"* |
| INV-6 | `tools/gate.sh` for the neutral half -- the `bench` signature against the commit message's `Bench:` line, `test_gate_script` over its nine decisions and `test_uci_surface` *"bench prints one final signature line and repeats its total"* over the command; `tools/search_bench.py` still gives the per-position counts and best moves; an SPRT against a named commit for the half that alters play. **And the sanitizer build's `bench` total equals the Release one**, asserted in `tools/gate_extra.sh` stage 4 (S197, DEC-167): the two directories differ only in instrumentation, so a difference is a read of uninitialised or out-of-bounds memory that moved the tree and that neither sanitizer reported. It is the only reading of INV-6 that compares two builds of one commit rather than two commits |

**The numbering ends at INV-6 and there is no INV-7.** One commit cites one --
`68a61d0`, *"Restore S084's landed step file (INV-7)"*, 2026-08-20 -- and it is
the only record of the number anywhere outside git. What it enforced is a
workflow rule rather than a property of the engine: its body is *"plan_done/ is
append by move only"*, which is `AGENTS.md` section 2 (*"`adocs/plan_done/` is
never rewritten or trimmed, and this is enforced: it is the project history"*)
and section 10's hard prohibition on writing there. Read the commit as citing
those two. The number is not allocated to it, because an invariant here is a
testable property of the software with a test that fails when it breaks, and a
rule about which directories an agent may write to is neither. (2026-08-21, S140, closing
`2026-08-20_plan_review-F17`.)

## Behaviour

Chesso is a UCI engine. The protocol surface is the product surface; `MANUAL.md`
documents it and `test_uci_surface` (S017) makes it checkable.

**A line's tokens are separated by any run of white space, since 2026-12-17,
S354.** `uci_process_line()` splits every line with `tokenize_input()` on
`UCI_WHITE_SPACE` (`src/uci.hpp`): the space, the tab, `\n`, `\v`, `\f` and
`\r`, the six bytes `std::isspace` takes in the C locale and the set
`trim_whitespace()` strips. A run counts as one separator and a run at either
end of a line is dropped, so a Windows line end's `\r` is never part of the last
token, as before. UCI.txt allows it: "arbitrary white space between tokens is
allowed". A byte above 127 is not white space. It is the one place a line
becomes tokens: every command passes through it, and so does every line read
while a search runs. A command that reads several tokens as one text --
`setoption`'s name and value, `position fen`'s fields -- joins them with one
space, so a run of white space inside a value, a tab included, reads as one
space, as a run of spaces has since S172, and a FEN's fields keep their
meaning. Before S354 only the space separated: a tab joined its two neighbours
into one token, so `go<TAB>depth<TAB>1` named no command and was dropped with no
reply, and a tab inside a value was kept as a tab
(2026-12-01_adversarial-F08). `tests/test_audit_tab_separator.cpp` reads every
command in three forms -- single spaces, tabs, runs of mixed white space with a
run at each end -- and compares the tokens, and the answers wherever a command
prints or changes something.

**A line ends at `\n` or at `\r`, since 2026-12-17, S459.** `main()` reads
stdin with `read_line()` (`src/main.cpp`), a byte at a time through
`std::cin`, and ends a line at either byte, as UCI.txt allows: "'\n' can be
0x0d or 0x0a0d or any combination depending on your OS". So `\n`, a lone `\r`,
`\r\n` and `\n\r` each end a line. A pair reads as a line and then an empty
one, in which `uci_process_line()` finds no token: no command, no reply, no
effect on a running search. A line is handed over at its end byte and the byte
after it is never awaited, so a line ending in a lone `\r` is answered while
the input stays open. At the end of the input a last line with no line end is
still read. Input whose lines end in `\n` alone reads as it did with
`std::getline`. `tests/test_uci_line_ends.py` drives the binary over a pipe in
the four line ends, each reply awaited while the input is open, and compares
the replies with the `\n` form's.

**`id name` says which build answered, since 2026-09-13, S212.** The reply is
`id name Chesso <sha>[-dirty] <arch>[ tune]`: the short commit the binary was
compiled from, `-dirty` when tracked files were modified at build time, the
`CHESSO_ARCH` target, and ` tune` under `CHESSO_TUNE=ON` and nowhere else; a
binary built outside a git checkout answers `unknown`. All three come from
`cmake/build_info.cmake`, re-run on every build and rewriting its header only
when a value moves, so a rebuild after a commit carries the new sha with no
reconfigure -- configure time would go stale between the commit and the
rebuild and refuse a good run (DEC-204). `fastchess.sh` asks each side `uci`
before the first game and refuses when that sha disagrees with the label it
gave that side, the check `rating.sh` has run against every opponent since
DEC-068 and nothing ran against chesso: a PGN's engine names were the
harness's assertion about what it meant to build, the class DEC-020 cost +301
Elo. A binary answering the bare literal `Chesso` predates the stamp and
plays, with the run printing that the check did not happen.
`rating.sh` asks its own candidate since S349 and refuses a sha other than
HEAD's, a stamp under 7 characters, a bare `Chesso`, the tune build in a rated
run, and a `-dirty` that disagrees with `git diff --quiet HEAD`, the stamp's own
test, either way; the PGN names the candidate `chesso-<sha>[-dirty][-tune]`
(2026-12-01, S349, 2026-12-01_adversarial-F02).
`tests/test_uci_surface.cpp` "the uci reply carries the identification a GUI
needs" holds the form as a token check -- `<regex>` left the test on 2026-09-13 because gcc 13 under `-Werror` with the sanitizer flags cannot compile libstdc++'s regex, which had broken `build-sanitize` since S212. (2026-09-13, S212,
2026-09-10_adversarial-F05.)

**The `info` line's field set is golden since 2026-09-13, S213 (DEC-184).**
`MANUAL.md`'s "What a search prints" is normative, and `tests/test_uci_surface.cpp`
holds `expected_info_fields` against three ends at once -- the golden list, one
`go depth 6` on the start position, and the manual's own example -- so a field
added to or dropped from the engine's `info` line, or from the manual, goes red
from both directions (observed with `hashfull` spliced into the engine and
`seldepth` into the manual). The `test` command's table lost its three stale
labels rather than re-deriving them; the site says why. **`hashfull` is a
field since S119**, between `nps` and `pv`: permille of the table's first 1002
entries the current `go` has written (`tt_hashfull()`), reporting only.

**`position fen` takes four to six fields, and a FEN that does not load changes
nothing, since S176.** The clocks default to `0 1` when omitted and reading
stops at `moves`. A FEN with fewer than four fields, or one `load_FEN()`
rejects, is refused with one `info string` line (`MANUAL.md` has the two
shapes) and ends the command with the board, the history and every move applied
since the last `position` exactly as they were. Before S176 the short form was
dropped silently, `moves` was read as its fifth field, and a failed load reloaded
the last FEN without its moves -- so one malformed FEN after `startpos moves
e2e4` put the engine on the start position and then applied the moves that
followed to it (2026-09-03_adversarial-F04).

**The `moves` list follows the same rule since 2026-09-13, S210.** A token
that does not parse, one that is not legal on the board it arrives at, and
one the history has no room for each end the command with the board, the
history and every move applied since the last `position` exactly as they were
-- the whole command is atomic, the FEN refusals included: nothing is written
before the line has succeeded, so a refused command also leaves
`initial_position` unmoved and the book flag `still_in_opening` as it was
(`load_position()` loads, `commit_position_base()` commits once at the end).
One `info string`
line in four shapes, the fourth since S460 (`MANUAL.md` has them). Before S210
such a token was skipped and the rest of the list applied over the hole, silently under
`NDEBUG`, so `position` could end on a board the GUI never sent
(2026-09-04_adversarial-F02). **A `moves` list is bounded at
`POSITION_MAX_PLIES` = `HISTORY_MAX_SIZE - MAX_PLY - 1` = 4871** since the same
step: refusing only what `make_move` refuses leaves a position the search
cannot push a ply from -- at 4999 plies every root move was refused,
`first_legal_move()` with it, and the engine answered `bestmove 0000` with
legal moves on the board (2026-09-10_adversarial-F18). **The halfmove clock
saturates at 255** rather than wrapping: 256 reversible plies took it to 0 and
switched off the `>= 100` fifty-move test and `classify_repetition()`'s window
together (F17); the field stays 8 bits because `history_entry_t` is exactly 16
bytes (DEC-208), and `load_FEN` still refuses a clock above 255.
**A fullmove number above 65535 is refused too, since S353**: `board_t`
holds it in 16 bits and `load_FEN` cut a larger one to its low bits without
a word, so 70000 loaded as 4464 (2026-12-01_adversarial-F07). The field is
not widened, so no struct changes; both clocks are read as digits only, and a
refusal is `position fen`'s `does not load`.
**A `moves` list never takes the fullmove number past 65535, since S460**:
`command_position()` refuses a move of Black's from 65535 before trying it,
with S210's consequence, in a fourth shape, `the fullmove number would pass
65535`, since `make_move`'s `++` would wrap the 16-bit field to 0, a number
`load_FEN` refuses. `make_move` and `unmake_move` keep the plain `++` and
`--`: the search undoes every move it makes and reads no counter, so a root
at 65535 prints the same FEN after `go`.

**A `moves` list is never applied to a board the line did not load, since
2026-12-17, S351.** The bases are `startpos`, `fen` with its fields, and the
seven shortcuts `mate2w`, `mate2b`, `3frep`, `kiwipete`, `killer`, `blocked`,
`fine70`. A line that reaches `moves`, or its end, with no base loaded is
refused: the board, the history and every move applied since the last
`position` exactly as they were, and `initial_position` and `still_in_opening`
unmoved, since the refusal returns before `commit_position_base()`. One `info
string` line in two shapes (`MANUAL.md` has them): `<token>, not a base` names
the first token that was no base, and `<token>, no base given` is `position
moves ...` and a bare `position`, which reads `(none)`. A bare `position`, as
before, does not stop a running search; every other refused line stops it
first, as any `position` does, so a `go infinite` answers its `bestmove` at the
refusal. Any other token that is no base is ignored, before or after the base,
as before S351, so a line that loads a base plays exactly as it did: `position
startpos junk moves e2e4` plays e2e4 from the start position. After `fen` a
token is a FEN field until `moves` or six fields, so `position fen <four
fields> junk moves ...` reads `junk` as the halfmove clock and is refused as a
FEN that does not load, as before. Tokens compare case-sensitively, so `Fen` is not
`fen`. Before S351 a line that loaded no base played its `moves` on the board
the engine was already on: after `position startpos moves e2e4`, `position
startpoz moves e7e5` left the position after 1. e4 e5
(2026-12-01_adversarial-F05). `tests/test_audit_position_unknown_base.cpp`
holds the refused lines, the accepted forms against the game their plain forms
leave, and the running search at a refusal, bare and not.

**No `position` clears the transposition table since 2026-10-10, S271
(DEC-264).** A new base -- a FEN other than `initial_position` -- moves
`initial_position` and re-arms `still_in_opening`, and nothing else; the table
is cleared by `ucinewgame`, `clean-tt`, `bench`, which calls
`reset_for_new_game()` before each of its positions, any accepted `setoption
name Hash`, which reallocates it through `tt_resize()`, and `test`, which
clears before each entry whose FEN differs from `initial_position` -- the
condition the base clear had, so its output, a second `test` in one process
included, is the parent's (`tests/test_engine.cpp` "a repeated test reads the
same total"). Until S271
`commit_position_base()` also cleared the table, so a client sending a bare FEN
each move searched every move cold, +21.8 to +26.8 % nodes to the same depth
(`adocs/data/S271_replay.md`, 2026-10-08_performance-F04). fastchess and
python-chess hold the base fixed for a game, and fastchess sends `ucinewgame`
before each game, so harness play is unchanged: `bench` and
`tools/search_bench.py` read the parent's counts and best moves at S271.
`tests/test_engine.cpp` "a later board sent as a bare fen keeps the table"
holds the rule.

**`go infinite` answers `stop` and nothing else since S210**: the infinite
branch clears `depth`, `nodes`, `movetime` and the clock, and
`iterative_deepening_search()` holds open on `stop_search_signal` after its
depth loop, which is what a root whose tree collapses needs
(2026-09-10_adversarial-F19, DEC-197; 2026-09-04_adversarial-F01).
**`movestogo 0` is sudden death**, not one move left -- it was clamped to 1
and bought 46 % of the clock (F20). **The first iteration honours `stop` and
the hard timer** (F21); a cut depth-1 iteration reports no completed depth and
answers from `first_legal_move()`. **The root's answer after an aborted
iteration rests on a carried move, not on the table**: `search_state_t::
root_move_hint` holds the last completed iteration's best move and `negamax_at`
reads it at ply 0 on a table miss only (2026-09-04_adversarial-F03,
DEC-208). All of these alter play only under inputs no harness here sends and
were discharged node-identical at fixed depth; `bench` 7111579 unchanged.

**`go nodes N` stops on its Nth node, never past it, since 2026-10-14,
S279**: every node checks the limits as soon as it is counted, quiescence's
table cutoff included, so the stop flag is also polled at every count divisible
by 2048. Before it a quiescence table cutoff went unchecked: a budget ran over
by up to three nodes on 30 of 1028 probe budgets, and with the flag set before
the search 6724 of 150932 book positions read it 2048 to 6144 nodes late.
`bench` 3872032 and `search_bench` node-identical; no SPRT, DEC-279.
`tests/test_search.cpp` "a table cutoff that spends the node budget stops the
search" holds the rule.

**An `info` line that claims a mate shows the mate since 2026-09-02, S147**: a
`score mate N` carries a `pv` of `2N - 1` plies where the side to move delivers
it and `2|N|` where it receives it, and the position that line ends on is
checkmate. `pv_table` holds one move per main-search ply, so a mate found inside
quiescence used to stop the line at the iteration depth -- the score right, the
line short, which is what `fastchess -check-mate-pvs` had been reporting as
`Incomplete mating PV` on every SPRT since S145. The completion is **reporting
only and all or nothing**: after the search, the transposition table is walked
from the end of the stored line -- quiescence stores its nodes too -- and the
line is extended only when the walk reaches checkmate at exactly the claimed
distance, so a missing or overwritten entry leaves the short line rather than
publishing a wrong one. The last ply is looked for rather than read, because it
is the ply quiescence is least likely to have stored a move for: without that,
1 line of 524 in the mined set stayed short, its entry evicted inside the
iteration that wrote it. Nothing searches, counts a node or writes to the table
there. Behaviour-neutral for play and discharged on node counts: 121512 /
800769 / 62907 at depth 9 and 639228 / 3430710 / 367858 at depth 12, `c3d5` /
`e2a6` / `d7c8q` at both, identical to `8736aec` (INV-6). `test_mate_pv` is the
guard, in the fast label, asserting **every** mate line of every iteration over
both S145 sets -- 182 lines over the constructed set and 524 over the mined one
at depth 8 -- because the truncation was a shallow-iteration effect that the
last line of a search never shows. Since S295 the guarantee is checked and not
only measured: `search()` hands its reported line, after the walk, to
`cut_unreached_mate_pv()`, which cuts one at or past the distance that is not
checkmate there to one ply under it -- never below the move played, so beside
`mate 1` a wrong one-move line stays. **Closed since S296
(DEC-318, DEC-319):** a completed iteration's exact mate score could be
shorter than the position's -- on S145 mined line 168 `mate 4` at depth 8
against mate in 5 -- from a non-PV node that skipped moves by quiet SEE or
late move pruning and returned its fail-soft mated best as its bound
(`adocs/data/S295_trace.txt`); the search row's S296 rule removes it.

**The guarantee holds for a mate the search did not itself prove, since
2026-09-02, S170.** S147 left a residue of 10 `Incomplete mating PV` lines in
3000 games, and there was no walk that could close them: the score came from
one surviving table entry and the plies below it were gone. Three causes were
measured, and each has its own answer, all of them still reporting-only and all
of them still all-or-nothing (DEC-122).

- **A score inherited across searches.** `proven_mate_line_t` keeps the last
  line the engine was shown to deliver, with the position each of its moves is
  played from. A walk that stalls asks it for the move at this position *and at
  this remaining distance*, so a line proving another distance cannot answer.
  The store is the UCI layer's, cleared by `ucinewgame`, and null for any
  caller that builds a `search_state_t` of its own -- which is every test that
  drives `search()` directly, so their behaviour is untouched.
- **A proof this search made and then overwrote.** Two plies from the mate with
  nothing left to read, the defender's move is looked for instead of read, and
  only when *every* legal reply is mated in one -- what the claimed distance
  asserts about the position. Where it is not, the score is claiming a distance
  the position is not at and the line stays short and visible.
- **A score and a line from different iterations.** An aborted iteration
  supplies the line that will be played while the score stays the last
  completed one's, so the pair can claim a mate the line does not reach. The
  line is completed against the score it is printed beside, not only against
  the score its own iteration returned, and it stands only if it is then
  checkmate at exactly that distance (`mate_pv_reaches()`). A line the walk
  leaves short, or at or past the distance without a checkmate there --
  S294's cold cell, a 9-ply line beside `mate 4` -- gives way to the last
  completed line when that line starts with the same move and reaches the
  mate (S202, S295); otherwise a wrong one is cut to one ply under the
  distance, never below the move played, and a short one stays short
  (DEC-122). `ponder` is the second move of whatever is printed. S295,
  DEC-317.

`tests/test_mate_carry.cpp` is the guard, in the fast label: four games from
S147's run replayed move by move through one process at fixed node budgets,
which is the only shape that reproduces any of this -- `test_mate_pv` gives
every case its own `ucinewgame`, and on a cold table the first two do not
exist. The third does: S294 found it at cold cells. S294's half of the
aborted-line fallback is guarded by a `test_mate_pv` cell, and S295's by the
constructed-lines case since S296 retired its cell with the short mate it
rested on; the same cases guard the cut and the completed line's own check.
It asserts three things, and the split is S204's, DEC-162. **A line at least as
long as the distance it claims ends in checkmate at exactly that distance** --
DEC-122's own guarantee, asserted at zero, at whatever budget the row carries
and pinned to none; measured 0 in 881 mate lines over both sides of the sweep
grid by `adocs/data/S204_class_census.py`, and broken outside the fixture
once, by the long aborted line S295 closed. **A line shorter than the distance it
claims is counted against a per-case ceiling** rather than forbidden, because
DEC-122 leaves it short on a failed walk and S202 owns closing the class; the
ceiling is the worst cell the recorded grid shows for that case. **A majority of
the guarded cases must report a mate line at all**, over the set and not per
case, so the assertions above cannot pass vacuously. What retired the per-case
floor is that it was one cell of a sparse grid -- `C_mate7_depth11` reports a
mate line in one of nine budgets and its configured budget is that cell -- so
every change that moved the tree re-pinned it (DEC-161).

**A fourth cause, and it is a hole in the table rather than a wrong score,
since 2026-09-03, S171.** S170's own 3000-game run left **5** `Incomplete
mating PV` lines from one search, against **12** over three searches from
S147's build and 138 from the engine before either, and DEC-125 read that
residual as a wrong distance. DEC-127 measured it and it is not: the reported
`mate -9` is *deliverable* -- an 18-ply line from that root is legal throughout
and ends in checkmate, and the same warm replay at `Hash=256` prints it and
warns about nothing. The distance is sound and not optimal; the position's own
value is `mate -7`, and naming a longer mate at depth 11 is the search and not
the report. What went wrong at `Hash=16` was the walk: it stalled five plies
from the mate on one missing slot.

- **A slot the walk needs and the table has lost.** A collision takes one
  position at a time and a mating line's nodes are scattered across the table,
  so the children of a position whose entry is gone usually still have theirs.
  When nothing can be read, `certified_mate_move()` looks one ply down and
  takes the move whose child carries an **exact** score at exactly the distance
  the line still owes. A bound is refused: a lower bound of "mate in n" leaves
  a faster mate open, and a line built on one can be a road the position would
  not take. `tools/mate_trace.cpp` is the instrument that found this -- it
  replays a game through the UCI layer and prints the entry behind every
  position on a reported line.

**What is not covered, stated as a bound and not as an exception.** The
guarantee is that a published mate line **reaches the mate its score claims**.
It is not that the distance is the position's game-theoretic value: a
depth-limited search can name a longer mate than the fastest one, and DEC-127
is the measured case -- `mate -9`, an 18-ply line that does end in checkmate,
for a position whose value is `mate -7`. Finding the shortest mate is a search
property and belongs to the mate-breadth instruments, not here. The rate the
line guarantee is measured at, over 3000-game runs at 8+0.08 with
`fastchess -check-mate-pvs`: **138** lines from the engine before S147, **10**
after it, **5** after S170, and **8 from 1 search** after S171 -- the last taken
on the Linux workstation on 2026-09-07, beside **0 from 0** for `457e355` in the
same run, where the 5 is the MacBook's and stays attributed to it (DEC-049).
Both engines play in the same match, so the pair is measured together and no
figure crosses machines.

**The residual, and it is not a wrong score. DEC-150. S202 corrected that reading from the code (DEC-251): only two of the walk's lookups are keyed on the owed distance, and the table's `best_move` was taken from any entry, bounds included. The walk now reads a move certified at the distance still owed -- the entry's own when exact there, else a certified child -- before a bound entry's move. A cut-off iteration's line it cannot complete against the last finished score gives way to the last finished line when both start with the move played. Both are reporting only and INV-6 identical. Over the S170 grid they take 33 short lines of 873 to 19. The residue is still DEC-122's, short and never wrong, and 8 from 1 search remains the ceiling a census is read against until S202's census replaces it.** S171's 8 lines are one
search whose `mate 6` is the position's true distance -- `stockfish` gives `#+6`
at depth 20 and 30 -- read off the table at depth 3 on 1224 nodes, too shallow
to build the 11 plies it owes; the line that iteration built continues in the
table into a chain proving `mate 8`, so both distance-keyed lookups refuse and
the all-or-nothing rule leaves the line short and visible. No walk can close it:
the line the score names is not in the table to be found, and building it would
mean searching, which that path may not do. It is not a regression -- the same
three lines reproduce byte for byte on `457e355` -- and **S202** owns the class,
free to alter play under its own SPRT where S171 was not. 8 is the ceiling a
later census is read against, not a zero.

**The engine loads an opening book over UCI on the protocol's own option names,
since 2026-09-03, S172.** `OwnBook` (check, default false) enables it, `Book
File` (string, default `<embedded>`) says which book, and `Best Book Move`
(check, default false) says how a move is chosen among the entries for a
position. `<embedded>` and an empty value both mean the 172232 Polyglot entries
compiled into the binary; any other value is a path, loaded the moment the
option is set. **A book that will not load leaves the engine with no book**,
reported as `info string book [<path>] not loaded: <why>` on the UCI channel and
not only in the log -- there is no fallback to the built-in book, because a
harness that asked for one book and silently got another is measuring a
configuration nobody chose. Loading refuses a file that does not open, whose
size is not a whole number of sixteen-byte entries, or whose keys are not
sorted; the ordering is the format's own requirement and the probe is a binary
search over it, where until S172 it was a scan of every entry in the book per
position. Selection follows the format: the default draws in proportion to an
entry's `weight` and `Best Book Move` takes the heaviest, where before S172 the
draw was uniform and the weight field was never read at all. **The generator
behind that draw is seeded from `std::random_device`, and `CHESSO_BOOK_SEED` in
the environment replaces that seed, since S194.** It is read once in `uci_init`,
after the book is loaded and before any command: a non-empty whole base-10
unsigned number seeds the generator, so one process replays another's book
moves, and anything else is **refused** -- one `info string refused
[CHESSO_BOOK_SEED] <value>, not an unsigned 64-bit decimal integer. Seeding the
book draw from std::random_device` on the UCI channel in both builds, after
which the `std::random_device` seeding stands exactly as it does when the
variable is unset (DEC-184). It is not a UCI option and the golden surface is
unchanged; nothing else in the engine reads the variable and `Best Book Move`
never consults the generator. It exists so the UCI book path can be driven
deterministically by the fast suite, which is what closed
`2026-09-04_test_review-F06`. **All of it is off by default and no measurement
this project has taken has ever played a book move**, which is why the selection
change owes no SPRT (S158 established the same for the book's contents). The
`setoption` value is everything after `value` to the end of the line, which it
was not before S172 -- one token was read, so a path containing a space arrived
truncated, invisible while `Hash`, `Threads` and the search parameters were the
only options there were. **The book is stored as the raw Polyglot file
`src/openings.bin` and reaches the binary through `.incbin` from
`src/openings_embedded.S`** rather than as a 5220541-byte hex string decoded
into the heap at every startup. `tools/make_book` builds such a book from a PGN
and verifies one. DEC-129, DEC-130.

**The built-in book is built by this project from a source it can account for,
since 2026-09-03, S146.** It is `build/tools/make_book build
books/8moves_v3.pgn --out src/openings.bin` at the tool's defaults --
2755712 bytes, 172232 entries over 129613 positions, sha256
`77f47f1bd184df6d1e6be539c354b526558d2e4970c6dc565c5ea53e5db06b58`, reproducible
because the output is sorted. **Rebuilt 2026-09-04 by S175 to the format's keys**: the
2026-09-03 file (sha256 `3b89a4ad...15b873dd`) keyed 7 of its 172232 entries
with an en-passant component the format forbids, because `get_key()` looked for
the capturing pawn by index offset and wrapped round the board edge on the a-
and h-files; `adocs/data/S175_book_conformance.py` re-derives every entry from
the PGN with python-chess and reports 0 missing, 0 extra and 0 weight
mismatches against the shipped file (2026-09-03_adversarial-F01). The input is the committed CC0-1.0
`books/8moves_v3.pgn`, pinned by both digests in `books/fetch_book.sh`; the SAN
is read by the engine's own `algebraic_to_move` and keyed by its own `get_key`,
so no other engine's code, table or binary is anywhere in the path. **Since
S174 that parser fails closed**: a SAN token it cannot read returns no move in
every build instead of the fabricated one the Release build used to apply, PGN
suffix annotations (`!`, `?` and their pairs) are ignored like `+` and `#`, and
`make_book build` refuses to write when any game was cut short unless
`--allow-cut-short` says to drop such games from the bad token on -- so the
`games cut short 0` the digest above rests on is a gate and not a report
(2026-09-03_adversarial-F02). **Since S201 it also refuses a token that begins
with anything but a piece or a file letter**: the piece letter was read at
position 0 only, so a leading `.` or `-` fell to the pawn branch and the
disambiguation walk swallowed the letter behind it -- `.Nf3` came back as the
legal pawn push `f2f3` where the token means `g1f3`, which `make_move()`
applied and no caller could see. `1 .Nf3` is legal PGN import format, so a
book could be built from a wrong board with `games cut short 0`; characters
after the first stay as tolerated as they were, `N.f3` giving `g1f3`
(DEC-148). **The parser returns only a move the generator produced**: the
token is read into a piece, a destination, an origin file and rank when given,
a capture mark and a promotion, and the one legal move that matches is
returned; none, or more than one, is a refusal whose reason both tools print.
`O-O` and `O-O-O` are read only where castling is legal
(2026-12-01_adversarial-F01), and a file and rank given together name the
piece, `Qh4e1` among three queens (F03): the origin is the first file and the
first rank met walking back from the destination. The one form newly read is a
full origin square after a stray character, `Q1b2d4`. **Since S178 the
splitter also reads a move number indication glued to the move it introduces**
(`1.e4`, `2...Nc6`), **and since S200 the whitespace form as well** (`1 . e4`,
`1 .e4`, `1. ... e5`) -- all of it PGN import format, 8.2.2.1 -- so a
hand-written PGN builds the same book as its export form twin, and a cut-short
message quotes the token as the PGN wrote it, `2.Qxf7` rather than the `Qxf7`
that matches every line playing the move somewhere (DEC-147);
`books/8moves_v3.pgn` carries no such token, so the digest above is unchanged
and the engine binary with it. It replaced a 2610256-byte, 163141-entry book
inherited from the `bitboard` branch whose origin no document, commit or
person could establish -- that book is deleted, which is the ruling DEC-131
records. `OwnBook` defaults false and no measurement on record has ever played
a book move, so the swap alters no verdict; INV-6 holds it to that.
`polyglot_randoms[781]` is unaffected and stays what DEC-121 made it,
format-defining specification rather than a copied table.

There is one build that is not the product. `-DCHESSO_TUNE=ON` turns the
parameters in `src/search_params.hpp` from constants the compiler folds into
variables settable over UCI, and adds one spin option per parameter. **No
strength number is ever taken on it**: a constant that folds is not the same
code as a variable that must be loaded, and the difference is a timing rather
than a node count. The release build's option surface is the five lines it has
had since S172 -- three before it, the two builds' defaults are held equal member by member by
`test_search_params`, and `tools/search_bench.py` reports the same counts on
both with no `setoption` sent. (2026-08-16, S073. The parameter count is
deliberately not written here: it moves with every step that adds one, and
`test_search_params` is where it is pinned.) **The declared ranges are pinned
there too, since S142**: only the tune build reads a bound, so until then a
bound could move -- or fail to move when its reason did -- with the whole suite
staying green, and two of them had (2026-08-20\_plan\_review-F08 and -F14).

**A `setoption` naming a search parameter the tune build cannot honour answers
with one `info string` line**, naming the parameter and its range for a value
outside it or for a value that is not an integer in full, and naming the name for
an option the build does not have. A legal value prints nothing, and the release
build prints nothing in any of the three cases. `OwnBook`, `Book File`,
`Best Book Move`, `Hash` and `Threads` are outside this: their handlers are the
release build's, so a bad value for one of them stays log-only in both builds --
except two, both reported on the UCI channel in **both** builds because silence
there reads as success: a book `Book File` cannot load (S172), and a `Hash`
value that is not an integer in full, `info string refused [Hash] <value>, not
an integer`, or a well-formed integer no `long long` can hold, `..., out of
range` (S209). Before S137 all three were silent -- the
refusal went to a macro that compiles to nothing under `NDEBUG` and `build-tune`
is a Release build -- so a tuner could spend a night playing games against a
compiled default and read it as success. There is still no readback: `uci`
re-prints each parameter's compiled default, not its live value.
(2026-08-20, S137, DEC-093.)

**A whole `Hash` value the machine cannot allocate in full answers with one
`info string` line, in both builds, since S393**: `info string refused [Hash]
<value>, <asked> MB could not be allocated. Using <granted> MB` when a smaller
table was allocated, and `..., <asked> MB could not be allocated. Playing
without a transposition table` when none was. `<value>` is the token as sent
and `<asked>` that value clamped into 1-4096. `src/transposition_table.cpp`
`tt_resize` halves the size in whole megabytes until an allocation succeeds,
plays without a table when even 1 MB fails, and returns the megabytes granted,
0 for none; `command_setoption` in `src/chesso.cpp` prints the line after it
returns, behind `stop_and_join_search()`, so a running search's `bestmove`
comes before the line and the reply to the next command after it. A size
allocated in full prints nothing and is the same table as before, so play,
`bench` and `tools/search_bench.py` are unchanged. Two shortfalls are still not reported:
the default table `uci_init()` allocates before any line is read, and an
allocation the system grants by overcommit and cannot back when the search
touches its pages (`MANUAL.md`, "Known bugs and limitations").
`tests/test_hash_allocation.cpp` makes the allocation fail by linking with
`--wrap=mmap` and `--wrap=calloc`, so no hook is in the engine; it is Linux
only, and off Linux its ctest entry prints why and is skipped (exit 77).
(2026-12-17, S393, DEC-171, DEC-394.)

**An option name is compared without regard to case, and so is a check option's
value.** The protocol requires it -- `UCI.txt`: the name and value of the option
"should not be case sensitive" -- and until S209 `command_setoption` compared
with `==`, so `hash` and `ownbook` were answered `unknown option` in the tune
build and ignored in silence in the release one, and `True` was ignored for a
check option. Every advertised name folds, the search parameters included, so
`rfpmargin` is `RfpMargin` and `unknown option` now means a name that is not an
option in any casing; the setter is still called with the canonical spelling
from `src/search_params.hpp` `search_param_info`. Two values are **not** folded
and are taken as sent: `Book File`, which is a path, and a spin value, which is
a number. `tests/test_uci_surface.cpp` "no two advertised option names collide
when folded" is the precondition the fold needs -- two names differing only in
case would be one option to a folded comparison -- and it holds over the 33 the
tune build advertises. (2026-09-11, S209, 2026-09-10_adversarial-F11 to F13.)

**The `go` numbers take the same whole-token rule since 2026-09-13, S210**:
`std::from_chars` with `ptr == last`, answering `info string refused [go
<token>] <value>, not an integer` or `, out of range` in both builds; the
refused token is dropped and the rest of the line is still read -- a `go`
that answers nothing hangs a GUI -- and a whole integer outside a field's range
is still clamped. `bench` and `test` share the helper. Before S210 `wtime
0x1000` read as a clock of 0 and dropped the search onto the one-second
fallback, silently (DEC-208).

**Every path that mutates the board or the transposition table stops and joins
the search first**, the rule `src/chesso.cpp` `stop_and_join_search` states at
its definition. `clean-tt` was the one path that did not, until S209: a TSan
build driving `go infinite` and 40 `clean-tt` reported races between
`src/transposition_table.cpp` `tt_get_entry` and the `memset` where the same
harness with every other mid-search command reported none, and `memset` clears
low to high, so a probe could match a key not yet cleared and read a zeroed
score under an un-zeroed type.

**The binary that ships is not the binary that gets measured here, and both are
new since 2026-08-19.** `-DCHESSO_ARCH=` has four values: **`bmi2`
(`-march=x86-64-v3`) is the one that ships to a rating list**, `avx2` is the same
level with `-mno-bmi2` for Zen1 and Zen2 where PEXT is microcoded, `portable` is
`-march=x86-64-v2`, and `native` is the default because `build/` is the directory
that gets measured. `build_release.sh` refuses `native` by name: a binary built
for one machine raises SIGILL on an older one. Until S104 the release build
carried **no** architecture flag at all, so `std::popcount` compiled to a software
SWAR popcount — `objdump -d build/src/chesso | grep -c popcnt` returned **0** at
`20d058a` and returns **159** now, **125** in a profile-guided release target.
`build_release.sh` adds profile-guided optimisation on top, trained on a
fixed-depth search over 400 positions stratified by the engine's own
`game_phase()`, and the profile is regenerated per build and never committed.

**Behaviour-neutral, so INV-6 is discharged on node counts and no SPRT is owed
(DEC-083).** All four binaries return `164123 / 670488 / 84351` at depth 9 and
`1162576 / 5167100 / 683367` at depth 12, best moves `c3d5 / e2a6 / d7c8q`,
identical to `20d058a` to the node. **The shipping binary is +18.22 % faster**,
95 % CI +16.19 to +20.28, ratio 0.8459 geometric mean over one interleaved run of
10 rotating triples, paired t −21.90 — **+26.1 Elo at the published 1.43 per
percent, which is a conversion and not a verdict.** The architecture flag is
+12.62 % of that and the profile the remaining +4.98 %. **Measured on 400
positions the profile was not trained on**, because the same run over the training
positions reads +18.65 % and timing a profile-guided binary on its own workload is
not a measurement of it; the 0.43-point gap between the two is how small the
overfit is.

**Every timing and nps figure recorded before this step was taken on a binary
with no architecture flag and is not comparable with one taken after it**, the
same way DEC-049's machine move invalidated everything before it. Node counts are
unaffected and stay comparable. The new baselines on the native `build/`:
`bench_eval` **53.90 ns a call, 18.6 M calls per second**, against 83.35 and
86.41 ns on 2026-08-19 before the flag; `bench_movegen` **814.3 ms** for 12 M
perft nodes, resolution 0.2 %. (2026-08-19, S104.)

Engine state as of 2026-08-09, at commit `b6ef5c4`:

| area | state |
|---|---|
| move generation | legal-only, templated `<Color, Constrained, Type>`, ~90 Mnps perft |
| `generate_captures` / `generate_quiets` | partition `generate_moves` exactly (INV-3) |
| board | `board_t` 224 B (216 without S099's pawn key): bitboards, `squares[64]`, evaluation accumulators |
| position input | `load_FEN` validates syntax **and the two semantic classes that corrupt** since 2026-08-22, S161. A castling right whose king or rook is not on its square, and an en-passant square that is on the wrong rank for the side to move, has no enemy pawn on the victim square, has an occupied target square, **or -- since 2026-09-12, S042 -- has no pawn of the side to move standing where it could play the capture (the X-FEN reading, pseudo-legal, pins not examined)**, are **cleared and the position is accepted** -- not rejected, because GUIs, books and conversion tools send stale fields and the match harnesses sanitize rather than refuse. Both clearings happen after the fields are parsed and before `compute_full_hash()`, so a sanitized position hashes as the position it actually is. This is prime-directive work and not a strength item: the generator emits castles from the hard-coded `e1`/`e8`, `castling_rook()` answers from the king's target square rather than from the board, and every piece update is an xor -- so an unsupportable field did not produce an illegal move, it **created pieces**, silently in the Release build that ships and is measured. Perft (INV-1) could never see it, every perft FEN being semantically valid. Behaviour-neutral on every valid FEN and discharged on node counts: 121512 / 800769 / 62907 and `c3d5` / `e2a6` / `d7c8q` at depth 9, identical to `0a274c9` (INV-6). `2026-08-22_adversarial-F01`. **Two further classes are refused rather than repaired since 2026-09-11, S208**, and they are refused because neither can be repaired without inventing a position: **more than 16 pieces of one colour**, and **a pawn on rank 1 or rank 8**. Each names its own reason on the UCI channel in S176's shape, and `set_position()` already restores the whole game on a failure, so the board, the history and every move applied since the last `position` are left as they were. What they cost before: `QQQQQQQQ/k6Q/Q6Q/Q6Q/Q6Q/Q6Q/Q6Q/KQQQQQQQ w - - 0 1` loaded cleanly, generated **277** moves into the `move_t[270]` every caller declares on the stack, and aborted the **Release** binary with `*** stack smashing detected ***`, exit **134**, core dumped (`2026-09-10_adversarial-F09`); `P7/8/8/8/8/8/8/K6k w - - 0 1` and `K6k/8/8/8/8/8/8/p7 b - - 0 1` made `evaluate_pawns()` read `passed_pawn_mg[6]` off a six-entry table, which the sanitizer build reports as `index 6 out of bounds for type 'int [6]'` at `src/evaluation.cpp:516` and `:529`, and which in Release writes one `int` past the collecting caller's `int[2][6]` (`-F10`). Neither is reachable from legal play and no GUI sends either; both were reachable from `position fen`, which is also how corpora, `tools/pgn_to_positions`, `datagen` and any fuzzer reach the engine. **Two more are refused rather than repaired since 2026-09-13, S223**, and they close the rest of the sentence S161 wrote: **other than one king of each colour**, and **the side not to move in check** -- the engine's own attack test run from that king's square, which makes two adjacent kings a refusal by the same test rather than by a rule of their own. Same S176 shape and the same whole-game restore as S208's two, and they run after them, so a placement that breaks both hears S208's reason. What they cost before: `position fen 7k/8/8/8/8/8/8/K6R w - - 0 1 moves h1h8` was accepted and left `7R/8/8/8/8/8/8/K7 b - - 0 1`, the black king captured by a move the engine played (`2026-09-12_adversarial-F01`); `8/3p4/8/8/8/8/3P4/8 w - - 0 1` and `4K3/8/8/8/8/8/8/K6k w - - 0 1` loaded and were echoed back by the `fen` command. The refusal agrees with python-chess 1.11.2 `Board.status()` -- `NO_WHITE_KING`, `NO_BLACK_KING`, `TOO_MANY_KINGS`, `OPPOSITE_CHECK` -- over every FEN literal in `tests/`, `src/` and `tools/`: **3214 unique, 0 disagreements** over the 3199 that S208's classes and the parser do not answer for first (`adocs/data/S223_fen_census.py`, output in `S223_fen_census_after.txt`). Four branches that existed only for a kingless board became Debug assertions -- `is_check()`, `generate_moves_impl()` and `king_shelter_features()` in S223, `king_zone()` in S213 the same day -- and `make_move()` gained one that each side still has exactly one king after the move; `EMPTY_POS` and the `position empty` shortcut are gone, a shortcut for a board no loader accepts having no use. Node-identical, so the commit says `No functional change`: `bench` **7105111** and `search_bench` **47635 / 213916 / 26130** at depth 9 and **141455 / 1038779 / 175684** at depth 12, all unmoved, with the same best moves (INV-6). DEC-197. **Legality at large is still deliberately unchecked beyond those four** -- pawn counts below the 16-a-side bound, promoted-piece plausibility, the number of pieces giving check (python-chess's `TOO_MANY_CHECKERS` and `IMPOSSIBLE_CHECK`) and reachability at large are not tested, and the engine plays all of them correctly. **The 16-a-side bound cost one bench position its illegality**: `KILLER_POS` carried 17 white pieces and was kept on the grounds that the engine loaded it, which S208 made false, so its h3 pawn is gone -- `Status.VALID` to python-chess, the twelve promotions and the `f5e6` en-passant capture intact, legal moves 42 -> 48 -- and **`bench` moved 26491479 -> 30046849** while `search_bench` stayed node-identical at `121530 / 801481 / 72924`, which is the half of INV-6 that speaks for legal positions. DEC-177 |
| make/unmake | 16-byte history record, undo by xor, no board copy |
| evaluation | material, tapered piece-square tables, mobility, threats, king safety, passed pawns and pawn structure. The first two are maintained incrementally (INV-4). **Every packed sum the evaluation keeps is proved at compile time not to leave a 16-bit half, over the boards `load_FEN` accepts -- one king and at most fifteen other men a colour -- and over every partial sum, `board->psqt`'s every state through `make_move` and `unmake_move` included** (S368, DEC-380, DEC-387): `board->psqt` within its kings' table's spread plus the fifteen largest per-square highest entries of the five other tables and the fifteen largest per-square lowest negated, one man a square, the pawn's cells on ranks 1 and 8 read because a promotion stands the pawn there first (`psqt_bound`); stage one's pair within that plus placement and S102's terms at reach x |weight|, every array a side's pawns add one cell of at 15 x (its highest cell or 0 - its lowest or 0), S123's king distances at 7 x that and the three flats at 15 x |weight| (`stage_one_bound`); with mop-up, the larger of that and the pawn-free part -- the tables, placement and S102's -- plus mop-up's reach, since `mopup_counts()` fires only when one side is a lone king and the other has no pawn, a run-time condition `test_eval_trace`'s "mop-up adds nothing to a board that holds a pawn" guards (`stage_one_with_mopup`); mobility's pair, a half at a time, within 15 x that half's four tables' spread plus its threats (`mobility_bound`). At the landing's constants these read 8781, 18913, 18913 and 6353 of 32767 where the forms before S368 proved 21152, 27929, 30293 and 7521; no line that runs moved (bench 4586026, INV-6). Since S126's refit they read 8554, 29612, 29612 and 9220 of 32767. At those constants the forms before S368 would read 16128, 40759, 43123 and 15221, past the limit, so the refit needed S368's proofs (bench 4299093, `adocs/data/S126_goldens.txt` section 15; `S368_bounds.py enumerate HEAD --tree . --worktree`). A refit past any of them does not compile; `adocs/data/S126_refit.py bounds` and `adocs/data/S368_bounds.py` read them for a header before a paste. A ninth pawn a side stays accepted, so every pawn term reads fifteen pawns. **`evaluate()` stays within +/-INT16_MAX, the width of `tt_entry_t::eval`, by a clamp at one place** (2026-12-17, S383): `cheap_score()` holds stage one to +/-(INT16_MAX - `LAZY_EVAL_MARGIN`) and stage two adds at most the margin, at every value `LazyEvalMargin` can be set to, so every form of the score -- `evaluate()`, the lazy shortcuts, the table forms -- fits and none reads as `TT_EVAL_NONE`; `src/search.cpp` asserts INT16_MAX under `MATE_MIN`, so a static score is never read as a mate. The asserts' own terms bound it at 46777 at the tune build's margin of 2000; a per-man bound fits by 776 only by granting some fifteen attributions no assert checks (`adocs/data/S383_width.txt`). The clamp binds on no board the search evaluates (bench 4299093, `search_bench.py` identical, INV-6), and `test_evaluation`'s "the static score never reaches the mate band" fails a refit that pushes a generated board to it. Mobility and king safety are recomputed, each king's shelter read from S118's slot on a hit, behind a lazy shortcut that skips them when the cheap score is a margin clear of the window, and their sum is clamped to that margin so the bound holds by construction (2026-08-11, S034; 2026-08-12, S027). S101's threat family sits in stage two (2026-11-01, DEC-333): seven groups summed into mobility's pair before its taper, so under the clamp, all seven live at the screen's 1234567 fit since its H1; a group at zero and the unions it reads are in no expression. S122's king safety family sits in king safety's pair in stage two (2026-11-05, DEC-344, DEC-353): safe checks by N/B/R/Q on empty targets, the zone's weak squares and the storm's seven cells in S118's slot, linear, White's king's counts less Black's; and a curve T(x) = max(0, x)^2 / 2048 per king and half over twelve inputs, White's king's T taken off White's score before the one taper, so under the clamp. DEC-353's `1245` fit ships since its H1, fitted on S122's own corpus with every other constant frozen: the defenders at zero, the shipped linear five kept. Its `{0, 5}` SPRT at 8+0.08 read H1, Elo +19.44 +/- 9.07 over 2916 games, an early stop biasing the point estimate upward (`adocs/data/S122_sprt.log`); bench 5482277 -> 4707943; cost +5.28 %, nps -4.80 % (`adocs/data/S122_cost_reading.txt`, row `cand`). **S124's endgame family sits in the cheap stage, its thirteen scale factors at their identity and, since S369, mop-up at P1's weights** (2026-11-06, DEC-350; DEC-381); its fitted family read H0 on 2026-11-12 (Elo -13.23 +/- 8.24 over 3310 games, `adocs/data/S124_sprt.log`), mop-up alone H0 on 2026-11-13 (-0.27 +/- 2.95 over 24760, `adocs/data/S124_partA_sprt.log`) and F1's three cells alone H0 on 2026-12-01 (-2.69 +/- 4.48 over 11358, `adocs/data/S124_partB_sprt.log`), each an early stop; F2's ten cells were not measured alone, so nothing of any fit ships and S124 closed with the family at its identity, its thirteen factors and mop-up's six left to S126's refit (DEC-364, DEC-365): a scale factor f_c in [0, 128] per cell multiplies E1 -- `board->material` plus stage one's positional pair's endgame value -- inside stage one's one taper, `material + (128 X + (f_c - 128) E1 (24 - phase)) / 3072` with X `taper()`'s numerator, so at 128 it is `taper()`'s integer; thirteen cells by counts, the first that holds: a lone king (every dead position among them) none; one bishop a side on opposite colours, by the strong side's pawns P <= 2, 3 to 4, >= 5 with nothing but pawns, one cell with a rook a side, none otherwise; and P 0 to 2 by d, the strong side's men in phase units less the other's, <= 0, 1, >= 2; the strong side E1's sign; at 0 stage one keeps (material + the pair's middlegame half) phase / 24, E1's share alone removed. Mop-up's three linear pairs sit in the same pair in its domain, a lone king against a side with no pawn and two phase units or more, knights alone excepted: the lone king's centre Manhattan distance, 14 less the kings' Manhattan distance, and for K+B+N 7 less the lone king's Chebyshev distance to the nearer corner of the bishop's colour. **Since S369 mop-up ships** (DEC-381), at the weights S124's P1 fitted by SPSA on conversion, centre 96 mg and 15 eg, kings 149 and 13, corner 0 and 6, signed for the side with men, every cell still at 128: in the search's evaluation, mop-up's domain test in every cheap score and its counts inside the domain, the factor in no expression (bench 4586026); kept for the won endings it converts where nobody adjudicates, its own SPRT at the harness a non-regression `{-5, 0}` at 8+0.08 that read H1 on 2026-12-02, Elo +0.78 +/- 3.30 over 19696 games (`adocs/data/S369_sprt.log`), and part A's `{0, 5}` a zero, so a zero in adjudicated play, where the harness resigns most of those endings first; held by `test_conversion`, two tablebase-won starts mated inside the fifty-move rule at 100000 nodes a move. Before S369 both were at their identity, in no expression of the search's evaluation (INV-6, `adocs/data/S124_inv6.txt`, bench 4707943); stage two and its clamp are untouched, so the factor never scales a king safety term and the clamp never sees the factor. The trace records both candidate cells and the tuner picks by E1's sign at the weights it holds. The pawn terms are computed in the cheap stage instead, because the clamp would truncate them on the positions they exist for (2026-08-12, S027), and **since S118 the search computes what reads pawns alone once per pawn structure** (2026-11-01, DEC-332): `pawn_pass()` takes the two pawn bitboards as its only inputs and fills a 32-byte `pawn_entry_t` (the flats, the passed buckets, S123's candidate passers, S125's family, the passers, each side's file set); `outside_pawn_terms()` adds piece placement and S123's increments and king distances at every evaluation; `search_state_t` holds 2^12 entries, no UCI option, zeroed per `go`, indexed by `board_t::pawn_hash` and verified by both bitboards, so a hit is exact and a collision recomputes. A 16-byte slot beside each entry holds each king's shelter, raw before the sign, the clamp and the taper, tagged with the king's square, filled past the lazy shortcut and emptied with its entry; 192 KiB in all. `evaluate(board, table)` and `evaluate_lazy(..., table)` are the search's two sites; the pure forms, the tools and the trace and collecting paths hold no table. Bit-identical, INV-6 (`adocs/data/S118_inv6.txt`, bench 5707449); probes hit 89.7 to 96.4 %, a king's slot 70.5 to 74.6 % (`adocs/data/S118_hitrate.txt`); -6.29 % and -6.54 % cycles, -6.37 % wall, -9.01 % and -9.63 % instructions against the parent, credited by DEC-266, about +9.7 Elo at long control as a conversion and no verdict (`adocs/data/S118_cost_reading.txt`, row `total`); the slot alone reads zero and stays for S122 (DEC-332 (5)). **Each attack set a term reads is built once within its stage and shared by the terms of that stage**: the expensive stage looks a piece's own attack set up once and both mobility and king safety read it (2026-08-12, S027); the cheap stage's pawn terms build the squares beside each side's pawns, the pawn attacks and the pawn attack span once each, for backward and passed pawns (2026-10-13, S263). Those pawn sets are locals of `pawn_pass()`, which the search runs on a miss alone, so no other term can read them: an outside term reads what the entry stores, and an expensive-stage term builds its own, as S121's mobility count does, two shifts a side. No per-side union -- attacks by piece type, all attacks, squares attacked twice -- is built, because no term reads one; the first term that does builds it in its own stage. Passed pawns score in **five buckets**, own second rank to own sixth: a pawn on its own seventh is in none, because a passer there is one by definition and its bucket was exactly the signed sum of eight piece-square columns, so S134 added that bucket's mg -17 / eg +42 to the pawn tables' squares 8..15 and deleted it -- `evaluate()` identical on all 10795695 corpus rows, bench and `search_bench.py` node counts unchanged (2026-10-12, S134; DEC-090). Beside them since S123 (2026-10-30, DEC-329), in the cheap stage, at the weights S123's screen fitted on S083's corpus with every other constant frozen (all three groups kept, the ABC fit, monotonicity not imposed; cost +4.96 %, `adocs/data/S123_cost_reading.txt`; bench 6016079 -> 5434393; its `{0, 5}` SPRT at 8+0.08 read H1, Elo +49.19 +/- 15.06 over 1166 games, an early stop biasing the point estimate upward, `adocs/data/S123_sprt.log`, 2026-10-30): per own rank 2 to 7 a free and a safe increment (safe reads `is_attacked()` once per passer whose push square is empty) and a slope on each king's Chebyshev distance to the push square; per own rank 2 to 6 candidate passers (CPW's rule: no enemy pawn strictly ahead on the file, and no square on the path attacked by more enemy pawns than own). Beside the three pawn structure features since S125 (2026-10-31, DEC-331), in the cheap stage, read from the pawn fills, at the screen's 02567 fit on S083's corpus with every other constant frozen, monotonicity not imposed: isolated pawns by file b to h over the flat, phalanx by own rank 2 to 7, supported by own rank 3 to 7, one weak unopposed weight, the flats refitted to {1, -7, -6} / {-11, -20, 0}; bench 5434393 -> 5707449; cost +3.50 %, `adocs/data/S125_cost_reading.txt`, row `cand`; its `{0, 5}` SPRT at 8+0.08 read H1, Elo +22.89 +/- 10.02 over 2508 games, an early stop biasing the point estimate upward, `adocs/data/S125_sprt.log`, 2026-10-31. **An isolated pawn is never also counted backward** (S125's close, DEC-331 (3), (15)): backward counts the non-isolated pawns, and an isolated pawn whose stop square an enemy pawn attacks scores `isolated_backward`, a weight of its own at mg -6 / eg 0, backward's flat plus the zero increment the screen left, so no score moved (INV-6 against `cf8661b`, `adocs/data/S125_close_inv6.txt`); the fold adds P1's row to the cost, +0.37 % instructions, read zero. The screen dropped doubled pawns by file and backward pawns by own rank, which stay at zero weight, in no expression. Piece placement since S135 is five of its seven counts at fitted weights -- the bishop pair, a rook on an open file, a rook on a half-open file, and DEC-258's trapped pieces (minors on CPW's listed patterns, rooks in the own king's corner) -- fitted together on S083's corpus with every other constant frozen (DEC-259, DEC-315) and computed in the cheap stage beside the pawn terms. The bad bishop count and its rammed share stay at zero, dropped by the screen; a zero-weighted placement column is in no expression, so neither is computed. Mobility since S121 is a table per piece type indexed by its count -- knight 0 to 8, bishop 0 to 13, rook 0 to 14, queen 0 to 27 -- every cell fitted by S121's screen on S083's corpus with every other constant frozen, the queen's 26 and 27 sharing 25's cell because the corpus barely reaches them (DEC-326, DEC-084). The count excludes squares attacked by enemy pawns, and a piece pinned to its own king counts only the squares on its pin line; king safety's attack counts still read the raw attacks. The mobility area in place of `~own` with own blocked pawns excluded, and own low-rank pawns excluded as well, were screened and dropped (DEC-326). Its `{0, 5}` SPRT at 8+0.08 read H1, Elo +19.26 +/- 9.29 over 3160 games, an early stop biasing the point estimate upward (`adocs/data/S121_sprt.log`); bench 5069022 -> 6016079 (2026-10-29). The expensive stage computes each side's pawn attacks again and both colours' pins (`pinned_pieces()`); its cost is +3.22 %, S121's p5 row on cost-only builds, which add a popcount the shipped code does not and so slightly overstate it (`adocs/data/S121_cost_reading.txt`). **Since S126 (DEC-371, DEC-381 (4), DEC-393), the evaluation's constants are refitted together, in one fit: 1131 of the 1149 shipped, the other 18 frozen.** The corpus is S122's own, 137991 games of its landing's self-play with labels by the laws, less DEC-373's 373 games (137618), less the 4902 games rule H scores differently (DEC-381 (4)'s L2 filter): 132716 games, 6064697 rows (`adocs/data/S126_l2_filter.txt`). **1131 of the 1149 shipped constants are refitted**: 1125 free columns, and 6 columns tied to their anchors (S121's queen mobility 26 and 27 to 25, both halves; S125's `phalanx[5]` to `[4]`, both halves). The 7 gauges and 8 levels are held as constraints on the free set (`--hold-levels`). K is 1.3083, fitted at the constants before the refit (`adocs/data/S126_l2_k.log`). **The other 18 shipped constants are frozen at their shipped values:** mop-up's 6 (`mopup`, S124's P1 by SPSA, DEC-387 (2)); king safety's linear five in both halves, 10 (`king_safety.attackers`, DEC-376 (1)); the curve's defender input in both halves, 2 (`ks_curve.defenders`, shipped 0 and unread). **The 65 columns that do not ship are frozen too**: `endgame_scale` 13 (at 128), `outposts` and `space` 24, `tempo` 2, `piece_placement.bad_bishop` 4, `doubled_files` and `backward_ranks` 20, `ks_defenders` 2. In all: 1214 = 1125 free + 6 tied + 83 frozen. Shipped: T0's decided round, the fit `select` chose. On the side sample, at its own K per phase bucket, it gains +0.00096203 +/- 0.00009033 over the constants before it. The guard on the fresh sample passed, +0.00157327 +/- 0.00009970 (DEC-393). `LazyEvalMargin` 275 -> 300, its fixed point (DEC-371 (6)). `CorrHistMax`'s top follows `PAWN`, 84 -> 99. Its `{0, 5}` SPRT at 8+0.08 read H1: Elo +81.53 +/- 19.41, nElo +109.03 +/- 25.00 over 742 games, an early stop that biases the point estimate upward (`adocs/data/S126_sprt.log`). The oracle agreed on the winner of all 449 adjudicated decisive games (`adocs/data/S126_adjud_check.txt`). bench 4586026 -> 4299093 (2026-12-11, DEC-406). **Before S126, 1143 of the 1149 shipped constants were fitted to chesso's own self-play outcomes** (the other six, mop-up's, fitted by S124's P1 by SPSA on conversion and shipped since S369, above), two of them `isolated_backward`'s, backward's flat as fitted (1095 before S122's candidate, 1047 before S101's, 1045 before S125's close, 1007 before S125's family, 949 before S123's family, 825 before S121's table, 817 before S134 folded two into the tables, 815 before S135's ten placement weights), each term fitted with every other constant frozen so its SPRT measured one change. The corpus they were fitted to was **S082's pool's training side**: 137998 games of chesso's own self-play at 100000 nodes a move, each row the quiescence leaf of a sampled position labelled with the game's outcome, 46 rows a game, not deduplicated, 6226944 rows; the size is where a doubling stopped paying on S082's fixed validation set, held-out L 0.071838 against the previous constants' 0.072864, and the queen was re-anchored through the tuner's degeneracy before the paste (S083, DEC-304, DEC-307, DEC-059's form). S122's 48 were fitted on S122's own corpus instead (DEC-344 (1), DEC-349): 137991 games of its landing's self-play written by S331's `datagen`, labels by the laws, 6307294 rows. Its `{0, 5}` SPRT at 8+0.08 read H1, Elo +116.07 +/- 23.26 over 568 games, every adjudicated winner confirmed by Stockfish (`adocs/data/S083_sprt.log`), an early stop biasing the point estimate upward; bench 6042933 -> 3945487 (2026-10-25, DEC-313). **The tuner fits `evaluate()`'s own trace** since 2026-10-12, S262: a trace build -- `CHESSO_TRACE`, defined on the `chesso_engine_trace` library alone and in no engine binary, where `evaluation.cpp` compiles to the same object code without it -- records the coefficient of every weight `evaluate()` applies, and that record scored with the engine's integer tapers and clamp equals `evaluate()` on every one of the 10795695 corpus rows; the tuner checks it on every row it loads and refuses a corpus that breaks it |
| search | alpha-beta, transposition table, quiescence, PVS, aspiration windows, null move pruning, late move reduction, reverse futility pruning, staged generation, killers, history, countermoves, insufficient-material draws, pawn correction history. **The static evaluation every main-search node's consumers read is corrected since S099**, relanded by S286 after S283 read H1 at 32+0.32 where S099's own SPRT had read H0 at 8+0.08 (DEC-286): `negamax_at` computes the raw `evaluate()` once, as S108 made it, and adds a pawn correction table's entry for the node's side to move and pawn key -- a running average, learned inside the game, of how far the search's own score landed from the raw evaluation. The improving stack, reverse futility, razoring and the futility estimate read the corrected number; the table's evaluation field and the correction's own update read the raw one, so a correction read back through the table is applied once. The applied correction is at most `CorrHistMax` (47, half a pawn) either way, and the corrected score is held strictly inside the mate band's edge whatever the raw one is, asserted in `tests/test_search.cpp` "a corrected score never reaches the mate band". It learns beside the node's one store and nowhere else -- never in check, never from a capture best move at an exact score or a fail-high (a fail-low's best move is only its highest upper bound, so its capture teaches), never from a mate score, and from a bound only where the bound's direction agrees with the difference -- with a weight `min((depth + 1)^2, CorrHistWeightCap)` out of 256 at the node's remaining depth. The table is 4096 slots a side -- the next power of two above the 95th percentile of the distinct pawn keys a `go depth 12` reads, S099's census (DEC-270), not re-taken for the reland (DEC-286, DEC-295) -- the UCI layer's, kept across every `go` of a game and cleared by `ucinewgame`, by `bench` before each position and by `test` wherever it clears the transposition table; a search state that carries no table -- every test that drives the search itself -- reads the raw score and is the tree before S099. Quiescence is untouched: its stand pat reads the raw evaluation. `CorrHistMax` 0 is the off value. The pawn key it is indexed by is S099's part (a), INV-2. **Quiescence scores them too since 2026-09-13, S210**: `is_insufficient_material()` had one call site, `negamax_at` at `ply > 0`, so a capture inside quiescence that left KvK, KNvK or KBvK was handed to `evaluate()` and scored on the material left standing (65, 361 and 407 on the case's own three positions). The test is made on the position a move leaves rather than on the node entered -- the same set, since material is all the function reads and the entered node was answered a ply higher -- so the child is never created; unconditional, not gated on a capture, because a quiet promotion changes material and quiescence searches quiet moves in check. Reach counted before any match was booked (`adocs/data/S210_f22_census.py`, 11503 positions of the S219 A/A at depth 10): 0.062 % of the moves made in quiescence land on a dead board and **194 of 11503 root answers move, 1.687 %**, so DEC-107's census discharge does not apply and one `--nonreg` `{-5, 0}` run was owed and taken (`adocs/data/S210_f22_sprt.sh`, `9ef06f3` against `9075bf8`, 2026-09-13 to 14): **H1, LLR 2.98, `Elo 0.01 +/- 3.17`, `nElo 0.02 +/- 4.03` over 28598 games, 0 forfeits, and 0 of the 1661 games adjudicated drawn by insufficient material carry a mate score** -- not a regression, the point estimate at zero. `bench` 7111579 -> 7105111; `search_bench.py` node-identical at depths 9 and 12, which says only that its three positions never reach the class (2026-09-10_adversarial-F22). **One-ply continuation history was added and reverted on 2026-09-12, S024 verdict 1 (DEC-194)** -- built as follows, measured **H0** at `{0, 5}` nElo (LLR -2.96, nElo -5.48 +/- 7.20 over 8954 games, 0 forfeits) with the table exercised in 96 % of quiet reads, and taken out of the tree the same day; it returns as S222 with its own fitted scale. What was built: a table indexed by the previous move's piece and target and the current move's piece and target, written where plain history is written (the cutoff move credited, the quiets tried before it charged, the same graded formula) and read in `score_move` summed with plain history; every entry is gravity-bounded by `QuietHistoryMax` like plain history, so the quiet band's width doubles and still clears the countermove band above it, asserted in `tests/test_evaluation.cpp`; the table is indexed through one helper, `continuation_entry`, and only when a previous move exists -- ply 0 and the node after a null move pass none and touch nothing, asserted in `tests/test_search.cpp` with the guard's mutant killed. No constant of its own; the shared constants are fitted in S127's lane. `bench` 27322394 -> 22363740 while it was in, 27322394 again after the revert. **A repetition is scored as a draw only when the search itself walked into it, or when the position has occurred twice before, since 2026-09-11, S207**: `classify_repetition()` compares the index of the matching history entry against `search_state_t::root_history_size` -- `history.size` at the moment `search()` was entered, so the entry at that index is the root position itself -- and returns `DRAW` for a match strictly above it, or for a second match wherever both lie; `negamax_at` scores `DRAW_SCORE` on that class alone. **The key the compare reads is right since 2026-09-12, S042 (DEC-187)**: `make_move` used to xor the en passant key on every double push whether or not a pawn could capture, so the position after the push hashed differently from the identical position reached another way and `classify_repetition` skipped that occurrence -- 236 of 1500 self-play games at S219's comparison, 52 published scores wrong, -313 against 0 for one position and history. One helper, `en_passant_is_capturable`, mirrors the generator's candidate test and decides the square in `make_move_impl` and `load_FEN`, so the incremental key equals `compute_full_hash()` at every position and `generate_FEN`'s fourth field agrees with python-chess's X-FEN on all 115021 positions of the S219 A/A corpus. `bench` 30046849 -> 27322394; `--nonreg` `{-5, 0}` against `a3e84e1` on `noob_3moves.epd`: **H1, LLR 2.95, nElo +9.93 +/- 8.99 over 5741 games in 2 h 40 m 45 s, 0 forfeits**, not a regression of 5 nElo and no gain claimed. fastchess's "PV continues after threefold repetition" fell from 427 on the reference side to 1 on the candidate over the same games; the one is a PV-instability artefact on a threefold that follows a queen move, not a key defect. The published rule, and the reason it is not symmetric: a draw is returned if the position repeats once earlier but strictly after the root, or repeats twice before or at it, because a side that repeated inside the tree can repeat again behind the horizon while the side to move at the root gets to choose again and the opponent cannot force the third occurrence alone (CPW *Repetitions*; Stockfish PR #925, read as prose -- no source was opened, DEC-016). **The convention it replaces scored any earlier occurrence in the halfmove window as a draw, and no decision in this repository ever recorded it.** What it cost, measured at `ae4eed4` and not carried over from the audit: the start position less Black's queen with the history `g1f3 g8f6 f3g1`, `go depth 10` driven through python-chess's `chess.engine`, answered `score cp 0, nodes 5387, pv f6g8` against `score cp -1229, nodes 412680, pv e7e5` for the identical board with no history -- a false draw behind a tree **77 times smaller**, published for a position the engine is losing by a queen. Oracles, neither of them chesso: python-chess 1.11.2 on the position after `f6g8` reports `is_repetition(2) True`, `is_repetition(3) False`, `can_claim_threefold_repetition() False`, `is_game_over(claim_draw=True) False`, and stockfish at depth 18 with the same board and move history scores it **-703**. No draw exists. **It fires in ordinary play**, which is what separated it from the other findings of the 2026-09-10 audit: fastchess sends every game as `position startpos moves ...`, so the pre-root history *is* the game, and `tools/analyse_game.py` -- the tool `CLAUDE.md` mandates because agent chess judgement is banned -- reads those scores. After the change both readings are `-1229 / 412680 / e7e5`, identical with the history and without it. **`bench` moves 26851183 -> 26491479** (-1.34 %) while `search_bench` at depth 9 is node-identical -- `121530 / 801481 / 72924`, `c3d5` / `e2a6` / `d7c8q` -- and the two together say something exact rather than contradicting each other: the only class reachable from a bare FEN is the root position recurring once inside the tree, which the old rule called a draw and this one does not, and none of the three `search_bench` trees returns to its own root. INV-6 is therefore not available here and the games decided it: **`--nonreg` `{-5, 0}` nElo, alpha = beta = 0.05, H1 accepted -- LLR 2.96, Elo +3.32 +/- 5.00, nElo +4.47 +/- 6.72, LOS 90.36 %, PairsRatio 1.05, Ptnml [434, 1025, 2135, 1079, 456] over 10258 games in 4 h 26 m 56 s, 0 time forfeits of 10259 on either side** (`adocs/data/S207_sprt.sh` is the pre-registration, written before the first game). **What H1 at that pair establishes is that this is not a regression of 5 nElo or more, and nothing else**: an SPRT stops early exactly when the observed effect has run favourable, so the +3.32 is biased upward and is not the effect size (DEC-063). No gain is claimed; what the change is for is the score, and the oracles above are what establish that. Two fast-suite cases pinned the old convention and were **re-stated, not relaxed** (DEC-173) -- "the losing side takes an available repetition" and "a repetition is answered before the table is", each now reaching its position a third time, so the property each asserts is unchanged and the first's old input became the new red-first case. The two new cases are "one occurrence before the root is not a draw" and "the root's own occurrence is the boundary", the second being what separates `>` from `>=`; they kill mutants M35 and M36. **The boundary itself -- `search()`'s `state->root_history_size = game->history.size` -- is pinned since 2026-09-11, S215**, by a third case, "search() hands the rule the root's own index": one board searched three times through `search()` rather than through `negamax()` with the field set by hand -- a forced perpetual at depth 4 whose one pre-root entry is **not** the root position, where the cycle returns to the root's own entry and that is not a draw; the same history at depth 5, where the ply-1 position returns strictly inside the tree and is; and the same board with the cycle played before the root, which is a draw at the depth that answered the material. Every wrong boundary was observed red: `- 1` and `0` on the first, `+ 1` and the deleted assignment on the second. Until then nothing in the suite read that line -- mutated to `history.size - 1` the whole fast suite stayed green while `bench` moved **13 %**, 30046849 to 26117924. **What moves it is the underflow and not the root-recurrence class**, measured by S215's own fast check and then by an A/B: every `bench` root is loaded from a FEN and `load_FEN` zeroes the history, so `size - 1` is `SIZE_MAX` there and **no** in-tree draw is ever detected -- an explicit `SIZE_MAX` benches **26117924**, M39's total to the node. The root-recurrence reading is what `- 1` does to a root with a history behind it, which is ordinary play and is what the case asserts. Mutants M39 and M40. 2026-09-10_adversarial-F08. **A node whose halfmove clock has reached 100 scores a draw only once checkmate has been ruled out since 2026-08-22, S162**: FIDE 5.1.1 ends the game the instant checkmate is delivered and 9.6.2 states the same exception for the 75-move rule in so many words, so the clock test runs `is_check()` and one move generation before returning `DRAW_SCORE`, and a mated node falls through to the two sites that already know the distance -- `negamax`'s own no-legal-move return and quiescence's -- rather than computing a second copy of that arithmetic. Neither call is paid at a node whose clock has not reached 100, which is every node any benchmark visits. What it cost before: on `7k/6pp/8/8/8/7n/6P1/R6K w - - 99 60` at depth 1, where the clock reaches 100 on the mating move, the engine reported `cp 448` and played `g2h3`, discarding a mate in one it had already generated -- stockfish scores the same position `Mate(+1)` and python-chess reports the child mate at a clock of exactly 100. **The boundary itself is pinned since 2026-09-09, S193**: a root at clock 99 -- 21 replies, every one quiet, all landing on clock exactly 100, none of them mate and none insufficient material, established from the engine's own generator -- scores exactly **0** at depth 1, and the same placement at clock 98 does not (**929**). The clock-100 case cannot see the boundary: the root is exempt, so every node it reaches is at 101 or more, and an off-by-one to `>= 101` survived **all 27 test binaries** as M19 of the 2026-09-04 test review. The insufficient-material test immediately below cannot intercept a mated node: over all **1700560** legal positions it calls a draw -- two kings with at most one knight or bishop, either side to move -- exactly **0** are checkmate, enumerated rather than argued. Bench node counts and best moves are identical to `ecd735e` -- 639228 / 3430710 / 367858 at depth 12, `c3d5` / `e2a6` / `d7c8q` -- but that is not the whole of INV-6 here, because it only says no bench FEN approaches the boundary. **What carries it is a census over the games, and the insurance SPRT was killed on it (DEC-107)**: over 3356 games at 8+0.08, 102 peaked at a halfmove clock of 80 or more, so the branch does execute in about 3 % of games and 55 reached clock 100 on the board -- and the positions that were checkmate at a clock of 100 or more numbered **0**, at 90 or more also 0. The run had reached `LLR 0.09` in 3304 games, 2.9 % of the way to a bound, so its only reachable ending was the null its own accepts had pre-declared. `adocs/data/S162_clock_census.py` is the count and `adocs/plan_done/S162_fifty_move_mate_precedence.md` is the ledger. Reverse futility returns a static lower bound instead of searching and therefore cannot see a mate -- **since S234 (landed 2026-09-24) the number it is decided on is the node's estimate and not the static score, at `RfpTtEstimate` 1**: the transposition entry's own score where the entry's bound type certifies the direction that score has moved in from the static evaluation (a lower bound above it, an upper bound below it), never a score inside the mate band, never at a node in check and never from an exact entry -- S109's own rule with a second consumer rather than a new one -- and the bound returned is that same estimate less the margin, which on the lower-bound branch is weaker than what the entry already certifies; **a return blended toward beta was tried and left (S235, 2026-09-25)**: `RfpReturnWeight` hundredths of the way from beta up to that bound, seeded at 50, measured at `{0, 5}` nElo against the tree without it -- **H0, `Elo -2.64 +/- 4.76`, `nElo -3.45 +/- 6.22`, 11978 games in 5 h 42 m, 0 forfeits** (`adocs/data/S235_sprt.sh`, `adocs/data/S235_sprt.log`) -- an interval reaching above zero and read as a zero by its pre-registration, so the weight went to its off value 100 and the code left with it, the tree the parent's to the node (`bench` 4803214, eight replies, `search_bench` identical); `RfpTtEstimate` 0 puts both the comparison and the bound back on the static evaluation, which was the tree before the step, bench signature included (DEC-215); since S099 that static evaluation is the corrected one, so 0 gives the tree before S234 only with `CorrHistMax` 0 as well. The estimate is a pruning input and never a stored one: the entry's evaluation field holds what `evaluate()` returned and the per-ply static scores the improving flag compares hold that plus S099's pawn correction, at every setting, and no history update reads a static evaluation at all. This engine's null-move block has no static-score condition -- S114 tried two, a reduction term (verdict 1) and an entry gate (verdict 2), each reading the raw static evaluation, and both left with their verdicts -- and razoring, since S116, reads the static evaluation -- with S099's pawn correction added -- and never the estimate (its step file's form; whether its margin test joins the estimate behind `RfpTtEstimate` is a later question, not S116's verdict), so reverse futility is the whole of the routing. **Reverse futility is not tried at a node a whole search found mated, since S293 (DEC-311, DEC-312)**: where the node's entry is an upper bound or an exact score at or below `-MATE_MIN` written by a node at which no shallow-depth rule skipped a move (the entry's `no_move_skipped`, S292's condition), the margin is not tried. The rule is the null move's observation without the null move ("a special case of null move pruning without explicitly making one", the Chess Programming Wiki), whose premise is the best move's value (David-Tabibi and Netanyahu, ICGA Journal 25(3), 2002), and the table holds a search of every move that found the side to move mated. S291 found the rule failing high there 90 times over S289's four mate sets and never in 11503 ordinary-play positions at depth 10; without those returns eight reported scores and two best moves move, no exact mate is gained, and mined row 171's mate in 5 at depth 10 is lost to reverse futility at another node with no entry, DEC-158's price (`adocs/data/S291_reach.txt`, `adocs/data/S293_row171.txt`, `adocs/data/S293_reach.txt`). Held by `tests/test_search.cpp`'s `reverse futility does not fire at a node a whole search found mated`, five mutants killed (`tools/mutants/S293_reverse_futility_whole_search_guard.py`). A cut where no whole search has found the node mated stays DEC-158's price. Its `{-5, 0}` SPRT at 8+0.08 read H1, nElo +4.04 +/- 6.51 over 10954 games (`adocs/data/S293_sprt.log`), so it stays. **A node that skipped moves claims no mate it did not search, since S296 (DEC-318, DEC-319)**: at the end of the move loop, where a shallow-depth rule skipped a move (`move_skipped`) and every move the node searched came back at or below `-MATE_MIN`, the node stores and returns `alpha0` -- an upper bound at its own window's edge, the claim the skipped moves' premise makes -- in place of its fail-soft mated best; the pawn correction still reads the mated best and refuses it. DEC-318's form (a), chosen over form (b) (no move-loop pruning while every searched move is mated), which dropped `EXACT_FLOOR` (`adocs/data/S296_forms.txt`). Over S289's four mate sets, S294's grid and the S170 grid no reported mate is shorter than Stockfish's at 5000000 nodes, against 2 iterations, 16 searches and 28 before; over 11503 ordinary-play positions at depth 10 it fires 5715 times in 1532 searches and moves 189 root best moves; S145 root 76's mate in 5 is lost through depth 21, to the null move and reverse futility where the rule does not fire (`adocs/data/S296_root76.txt`). Held by `tests/test_search.cpp`'s `a node that skipped moves claims no mate it did not search`, two mutants killed (`tools/mutants/S296_skipped_mated_fail_low.py`). Its `{-5, 0}` SPRT at 8+0.08 read H1, nElo +1.36 +/- 5.00 over 18512 games (`adocs/data/S296_sprt.log`), so it stays. **Since S116, razoring**: at a non-PV node out of check, outside S097's verification, at most `RazorDepth` (1) plies from the leaves and at least `RfpMinPly` from the root (DEC-248), with alpha outside the mate band, a static evaluation `RazorMargin` (242, S261's fit of the seed 282) or more below alpha sends the node to quiescence on its own window, and that score ends the node only if it is at or below alpha (fail-soft); otherwise the node is searched. `RazorDepth` 0 is the tree before it, node for node (DEC-215); `bench` 3513310 -> 4081329; its `{0, 5}` nElo SPRT (`adocs/data/S116_sprt.sh`): **H1 on 2026-10-03 -- `Elo 8.36 +/- 5.62`, `nElo 11.16 +/- 7.50`, LLR 2.95, 8234 games, 0 forfeits** (`adocs/data/S116_sprt.log`), so razoring stays. Decided by one `{0, 5}` nElo SPRT against the tree without it (`adocs/data/S234_sprt.sh`): **H1 on 2026-09-25, `Elo 4.73 +/- 3.74`, `nElo 6.09 +/- 4.81`, 20062 games in 9 h 32 m, 0 forfeits either side** (`adocs/data/S234_sprt.log`), so the switch ships at 1 and stays for S116's second site, and S095's guarded mate row ships re-mined on this tree at depth 8 (DEC-142); it is **skipped at plies 0, 1 and 2 and applies from ply 3 down, with a remaining depth of 15 or less**, and five guards that were meant to make it mate-safe measured red or inert (2026-08-16, S033). Both bounds were SPSA-tuned in S085, the depth one from 6, and at 15 the assumption is made at every depth this engine reaches -- median 11 at the tuning control -- so the depth bound has stopped being a guard and `RFP_MIN_PLY` is the one that carries it. **S145 measured what that costs and what the floor is worth**, on a constructed set of forced mates spanning mate distances two to five so the guarded defender nodes land at plies 1, 3, 5 and 7, each proved by exhaustive AND/OR enumeration and corroborated by stockfish, neither of them chesso (`adocs/data/S145_mate_set.py`) -- **48 of them when S145 built it and 82 since S168 on 2026-09-01**. **That set was one motif when S145 built it, is three since S168, and the shape is counted rather than conceded (2026-09-01, S155 and S168)**: `adocs/data/S155_motif_census.py` reads the tracked TSV and reported **two material signatures over the 48, each the colour mirror of the other**, with a **lone queen as the mating force in 48 of 48** and `lead` **760 in 48 of 48**. DEC-114 is the owner's decision that one mating piece across a gate built to catch mating-piece defects is not enough. Over the 82 rows the census reports **five material signatures and three mating forces -- a queen in 48, a lone rook in 32, two knights in 2 -- with leads 760, 1160 and 1020**; S168 added families and replaced none, so every position S145 proved is still in the file. The narrowness that remains is close to forced by the hazard and not a defect in the set: the rule misfires only where the side to move is lost by force while materially ahead, and a frozen clump behind a blocked wall is close to the only way to build it. **Two things S168 measured are worth more than the rows it added.** A king and two knights does *not* give a knight mate by construction -- a mobile knight standing beside a wall pawn unfreezes the capture the non-adjacent files deny and the freed pawn queens with check, which is how **twelve of the first fourteen knight positions came out mated by a pawn**; the generator enforces the mating piece now and refuses a candidate whose line offers a promotion anywhere, under which three of the four knight families accept nothing and the fourth accepts two, so an all-quiet knight mate is **rare** and the count says so rather than hiding it. And the rook families are named for their force because the geometry did not survive being checked: the mate lands on the mated side's own back rank in **13 of 32**, so DEC-114's "back-rank mate" is in fact a lone-rook mate that is sometimes one. What the gate still cannot catch is stated as a list and not implied -- **no knight mate deeper than a mate in two (both knight rows are mates in two), no smothered mate, no king hunt, no open-line mate or line-opening sacrifice, no promotion mate -- the engine's own generator emits **1981 legal moves over the 82 roots and the 186 guarded defender nodes, of which 2 are pawn moves and 0 are promotions** (`S155_motif_census.py --moves`), and no position with a realistic material balance**; a pruning rule that hides a mate in any of those shapes passes this suite. **The breadth half of the gate is asserted since 2026-09-01, S156**, and it is the opposite instrument: `adocs/data/S145_mined_set.tsv` is 318 positions taken one per game from the engine's own SPSA games and labelled by stockfish at a node limit, nothing in it was built for the hazard, and `test_mate_breadth` scores the whole set at depth 10 as **a count with a floor of exact distances plus zero wrong signs** (159 since S296, DEC-319 (5): its ends **160 shipping and 159 weakened**, re-derived by S156's script, so the floor sits one below the shipping count and no longer separates `RfpMinPly` 1, which `MATE_IN_THREE_FLOOR` carries instead, 13 against 8, `adocs/data/S296_goldens.txt`; 158 since S083, its ends 159 shipping and 154 weakened then, set by the owner one below the shipping end and re-read by S156's script, `adocs/data/S083s_mined_floor_158.log`, DEC-313; 163 and 160 at S293, `adocs/data/S293_goldens.txt`; 164 and 160 at S286, re-derived by S156's script when S099's relanded correction raised both, `adocs/data/S286_mined_floor.log`; 159 with ends 160 and 156 on `be48e02`, re-read at S039, `adocs/data/S039_floors.log`; 143 when it was placed) -- never per position, because a search is allowed to miss any particular deep mate and a suite that forbids it is a suite that gets switched off, which is what happened to two of the seventeen engines S145 surveyed. Re-measured at that step's commit: **145 exact and 147 right-signed at `RfpMinPly` 3 and 2, 141 and 143 at 1 and 0**, so the floor sits strictly between what ships and what the weakened guard gives; S145 read 146 against 139 and the gap has narrowed from 7 to 4 as S142, S149 and S165 moved the tree. Reaching 1 and 0 needs the bound relaxed in a throwaway worktree, S142 having made 2 the declared minimum -- `adocs/data/S156_mined_floor_sweep.py` is that sweep and it also rebuilds the gate with the weakened value as its compiled-in default to observe the red. The reading is almost entirely a function of the mate distance: at the shipping defaults over the 82 the engine reports **26 of 26 mates in two with no delay, 12 of 24 mates in three, 1 of 16 at four and 0 of 16 at five** (S168, 2026-09-01; over S145's 48 the same sweep read 16/16, 9/16, 0/8 and 0/8), and no setting of either bound produces a false mate -- 0 wrong signs and 0 distances shorter than the proved minimum, over six settings times 82 positions and before that twelve times 48. The floor separates cleanly and the enlarged set separates it wider: `RfpMinPly` 2 and 3 are identical at 12 of 24 mates in three with every mate in two immediate, while 1 and 0 -- the same engine, the root being exempted by `!is_pv` -- drop to 10 of 24 and, on the mates in two, to 21 of 26 found and **15 of 26 on time**, eleven positions failing the clause that fences the tuner where seven failed it over the 48. Since S116 razoring reads the same floor, and at `RfpMinPly` 2 the mates in two read 26 found and 17 on time, so S251 raised the declared minimum to 3 (S154's `floor` at `711f788`); the shipped value was already 3 and the Release build is node for node the same. So `MATE_IN_THREE_FLOOR` is **11**; since S296 its ends are 13 shipping and 8 weakened (`adocs/data/S296_goldens.txt`) and it carries the `RfpMinPly` 1 separation again, `EXACT_FLOOR` no longer doing so (DEC-319 (5)); at S083 the weakened guard read 11 against the 12 that shipped, so the floor did not separate it and `EXACT_FLOOR` carried that separation, by the owner's ruling (DEC-313, `adocs/data/S083s_floor_sweep.log`; 12 and 7 at S286, `adocs/data/S286_floor_sweep.log`; 12 and 6 on `be48e02` at S039, `adocs/data/S039_floors.log`; 12 and 10 when S168 placed it), re-derived because S168 moved both ends and DEC-116 requires re-derivation whenever either moves. The deep classes are recovered by the *ceiling* and not by the floor, and **S148 measured what recovering them costs and decided against it, 2026-09-09, DEC-158**. Over the 82-row set at every ceiling from 0 to 15, the mate in five class is a cliff -- 11, 9, 6, 4, 1 of 16 at ceilings 0 to 4 and 0 from 5 up -- and the whole set reads 39 of 82 exact at the shipping 15 against 52 at 4, the largest ceiling where both deep classes survive. That candidate lost its SPRT: **nElo -7.31 +/- 5.60, Elo -5.66 +/- 4.33 over 14808 games at 8+0.08, H0 accepted against {-5, 0}**. So the ceiling stays at S085's 15 and the mates it loses -- **1 of 16 in four, 0 of 16 in five**, against 7 and 1 at the ceiling that was refused -- are its measured price and not an open question. The plateau starts at 10, not at 15: every count from 10 up is identical, so the shipping value confines nothing that three lower values do not also fail to confine. adocs/data/S148_rfp_ceiling_sweep.log for the grid, adocs/data/S148_sprt.log for the run. **Its four guards are asserted directly since 2026-09-09, S191**: `reverse futility does not fire at a node in check`, `... at a PV node`, `... above its depth bound` and `... inside the mate band`, one case each in `tests/test_search.cpp`, each establishing the guard's own condition at the node before the search and reading whether the rule fired. Only the negative edge of the mate band is constructible -- the positive one needs a static score near `MATE_MIN`, which `evaluate_expensive()`'s clamp to `LAZY_EVAL_MARGIN` makes unreachable, and it stays recorded as the inert half S145 measured. The in-check case needs `beta <= -32957` to bite at all, because in check the static score is the `TT_EVAL_NONE` sentinel and the guard is otherwise equivalent to its own removal. **Null move pruning guards both edges of the mate band since 2026-08-23, S165, and until then it guarded only the positive one.** **Both edges are asserted directly since 2026-09-09, S191**, by `tests/test_search.cpp`'s `a node at the positive edge of the mate band makes no null move` and `no defender node inside the mate band makes a null move` -- the second scoring all 104 rows of `adocs/data/S165_defender_set.tsv` with zero tolerance, which is the first time anything in `tests/` reads that file. The other three conditions of the block have their own cases in the same suite: `an in-check node makes no null move`, `a node with only kings and pawns makes no null move` and `a node whose parent already passed makes no null move`, and `a null-move fail-high against a mate returns the bound` holds the artefact rule that returns beta rather than the mate a pass produced. Each was observed red under the guard-removal mutant that matches it and green with the guard in place; the guards themselves are unchanged, and the engine's own node holds no probe code at all -- `negamax_at<PROBING>` is instantiated `<false>` everywhere the engine searches and `<true>` only at the node a test drives, because the branchy alternative measured **1.49 % of nodes per second, sd 0.66 % over 13 interleaved pairs**. **A null move is not made at a node a whole search found mated, since S292 (DEC-310)**: where the node's entry is an upper bound or an exact score at or below `-MATE_MIN` written by a node at which no shallow-depth rule skipped a move (the entry's `no_move_skipped`) -- a shallower search of every one of the node's moves found the side to move mated -- the pass is not tried, since a pass that fails high there is the comparison verified null-move pruning reads as a zugzwang (David-Tabibi and Netanyahu, ICGA Journal 25(3), 2002). A bound from a node that skipped a move is the best of the moves it searched and is not read; S289's guard, which read those too, read H0 at `{-5, 0}` and was reverted (DEC-309), 98 to 99 % of its firings on them (`adocs/data/S292_cost.txt`). It closes the case S289 found: six of the 31 roots `adocs/data/S165_defender_set.tsv` proves mated in two reported `cp 0` or about -670 through 12 iterations; all 31 report `mate -2` from iteration 7 (`adocs/data/S292_reach.txt`). Its price there: instrument 4's sweep, one table for the whole set, reads mates in three 1 of 15 with it against 2 without (`adocs/data/S292_goldens.txt`). Held by `tests/test_search.cpp`'s `a node a whole search found mated makes no null move` and `a node that skips a move says so in its entry` and `tests/test_engine.cpp`'s `a root mated in two reports the mate even where its node could pass`, nine mutants killed (`tools/mutants/S292_null_move_full_search_guard.py`). The pass where no whole search has found the node mated stays exposed, DEC-087 (e); its `{-5, 0}` SPRT at 8+0.08 read H1, nElo +0.50 +/- 4.41 over 23802 games (`adocs/data/S292_sprt.log`), so it stays. **A static-score term in the null move's reduction was tried and left, S114 verdict 1, landed and removed 2026-09-30 (DEC-243)**: past the block's guards R was `NullMoveBase + depth / NullMoveDivisor` (3 + depth/6, S085's fit, kept by DEC-244) plus one ply for every whole `NullMoveEvalMargin` (94, a pawn) the node's raw static evaluation stood above beta, at most `NullMoveEvalCap` (8), clamped at zero, the floor `depth - 1 - R >= 1` testing the whole of it, so a lead that would have left the null search no ply made the pass impossible and the node was searched; `NullMoveEvalCap` 0 gave the tree before S114 node for node (DEC-215). Before any game it moved `bench` 3429473 -> 4192793 and the fixed-node depths 47 -> 48 -- reach, not a forecast (DEC-239). Its one `{0, 5}` nElo SPRT against the tree without it (`adocs/data/S114_sprt.sh`) **accepted H0 at 2720 games on 2026-09-30 -- `Elo -18.54 +/- 10.19`, `nElo -23.81 +/- 13.06`, LLR -2.95, 0 forfeits** (`adocs/data/S114_sprt.log`), an interval wholly below zero, a loss: the term's code left with its margin and its cap, and the goldens re-derived for the candidate were restored with it, S248 then re-deriving the capture-mate rows on the reverted tree to 7, 7, 10, 10 -- `bench` 3429473, bench-identical to `d946b6f`'s (INV-6). **An entry gate on the null move was tried and left, S114 verdict 2, landed 2026-10-01 and removed the same day (DEC-243)**: the null move was tried only where the node's raw static evaluation stood at or above beta, `NullMoveEvalGate` at 1, in check `!is_in_check` keeping the gate from reading `TT_EVAL_NONE`; `NullMoveEvalGate` 0 gave the tree before it node for node (DEC-215). Before any game it moved `bench` 3513310 -> 4041913 and the fixed-node depths 48 -> 48 -- reach, not a forecast (DEC-239). Its one `{0, 5}` nElo SPRT against the tree without it (`adocs/data/S114_v2_sprt.sh`) **reached the 40000-game cap without a verdict on 2026-10-01 -- `Elo 1.07 +/- 2.61`, `nElo 1.40 +/- 3.40`, LLR -1.83, 0 forfeits** (`adocs/data/S114_v2_sprt.log`), an interval reaching above zero, read as a zero (DEC-063): the switch left with its clause, and the goldens re-derived for the candidate were restored with it -- `bench` 3513310, bench-identical to `465b43b`'s (INV-6). The eight null-move guard cases it repaired keep their drives at the node's own static score, since each premise holds without the gate. A margin on the gate, or a table-corrected input, is S127's to try. The floor stays inside the block, where without the term it tests what it tested before S114. Reverse futility has always tested `beta < MATE_MIN && beta > -MATE_MIN`; null move pruning tested the first half alone, so with `beta <= -MATE_MIN` -- a defender node inside a mate proof, where beta is a mate bound against the side to move -- any null-move result cleared beta and the node failed high on a reduced search's word. The reduced search is the instrument that misses mates and this rule hid a mate in two once already; no comment, decision or step ever recorded why the two rules differed. **Measured from the defender's side, which is the reading S145's sweeps cannot produce**: 104 defender nodes taken from `S145_mate_set.tsv`'s own `defender_nodes` column, each one's distance re-proved here by exhaustive AND/OR enumeration and corroborated by stockfish at 4000000 nodes -- 104 of 104 agreeing -- because that column walks the defender's *first legal reply* and not its longest, which makes the arithmetic `root_distance - (ply + 1) / 2` wrong on 3 of the 104. At depth `2k + 8` with both reverse futility bounds held, the guard takes the set from **80 of 104 exact to 82**, m2 28/31 to 29/31 and m3 2/15 to 3/15, with **0 false mates and 0 distances shorter than proved on both** and no delay regression anywhere. **And it is inert in ordinary play, counted rather than assumed**: over 400 corpus positions at depth 10 the negative band is reached on **0 of 301620** otherwise-eligible null-move nodes, against **3079 of 6252, 49.2 %** over the defender set. So `search_bench` is node-identical at depth 9 -- 121512 / 800769 / 62907, `c3d5` / `e2a6` / `d7c8q` -- and that is the reachability count restated, not a claim of behaviour neutrality: no bench position contains a mate bound. **H1 accepted** against `elo0=-5 elo1=0 alpha=0.05 beta=0.05` in **18598 games and 7 h 58 m 07 s** against `e918d05`, `LLR 2.96` past 2.94, `Elo 0.95 +/- 3.56`, `nElo 1.34 +/- 4.99`, `LOS 70.03 %`, `Ptnml(0-2) [688, 1883, 4161, 1824, 743]`, 50.14 %, DrawRatio 44.75 %, **0 time forfeits in 18601**. So a regression of **5 nElo** or more is excluded -- the bound is in normalized Elo, `fastchess.sh` passing `model=normalized`, and this run's own printed pair puts it at **3.54 logistic Elo** (`nElo 1.34` against `Elo 0.95`, ratio 1.41; the interval widths agree at 4.99/3.56 = 1.40) -- and no gain is claimed: the interval straddles zero and the reachability count is why it must -- an engine that never reaches the band in ordinary play cannot play differently there. **The run went nearly the full distance and that is the reading, not a defect**: a true effect at zero against a bound pair of [-5, 0] crawls to H1 rather than stopping early, which is DEC-063 from the other side. `adocs/data/S165_nmp_defender_sweep.py` is the sweep, `adocs/data/S165_defender_set.tsv` the proved set, `adocs/data/S165_sprt.sh` the run with its three readings pre-registered before the first game. `2026-08-22_adversarial-F04`. Its margin is **63 centipawns per remaining ply**, cut from the 75 S068 measured and the 100 S033 shipped unfitted: 14.5 % fewer nodes at depth 9 and, pooled over 11348 games, a small positive effect of about 3 to 5 Elo and not a regression of 5 or more (2026-08-17, S068; the bounds lesson is DEC-063). Aspiration windows search the root of each iteration from depth 2 in a band **21 centipawns** either side of the previous iteration's score; a failure moves the failing bound past the returned score by the band's current half-width and widens the band by `AspirationWidenPct` (155, S261's fit of the doubling S021 shipped), going to the full window past 437 or on a mate score; **since S115 a fail-low first brings beta down toward alpha by `AspirationFailLowPull` (3) quarters of the window**, never on an infinite bound, and every re-search runs at the iteration's own depth -- the published root fail-high reduction was built and refused on the fast suite's mate guards (DEC-245). S085 retuned the triple from the 5 / 50 / 400 S021 shipped, and the values here are `AspirationMinDepth`, `AspirationDelta`, `AspirationMaxDelta`, `AspirationWidenPct` and `AspirationFailLowPull` as they compile today; `AspirationFailLowPull` 0 is the tree before S115, node for node (DEC-215). The pull is decided by one `{0, 5}` nElo SPRT against the tree without it (`adocs/data/S115_sprt.sh`): **H1 on 2026-09-30 -- `Elo 4.24 +/- 3.39`, `nElo 5.58 +/- 4.46`, LLR 2.96, 23276 games, 0 forfeits** (`adocs/data/S115_sprt.log`), H1, the fail-low pull stays -- `bench` 3429473 -> 3513310. S021's schedule was chosen on node counts over 300 positions in three samples, where it costs 0.9248 of what the feature switched off costs and nothing else swept is below 0.9439, and one sample alone would have chosen a worse one. **H1 accepted over 824 games** against `elo0=-5 elo1=5`, `Elo: 35.12 +/- 19.06` -- the point estimate is biased upward by the early stop, so what the run establishes is the pre-registered claim, not a regression of **5 nElo** or more -- **3.99 logistic Elo** at this run's own pair, `nElo: 44.04 +/- 23.72` against `Elo: 35.12 +/- 19.06`, ratio 1.25 -- with the sign positive at `LOS: 99.99 %` (2026-08-17, S021) **Shallow-depth pruning entered the move loop on 2026-09-13, S109 (DEC-205)**: four rules over quiet moves at non-PV, non-check nodes past the first legal move and outside the mate band, all gated on the same reduction the move is searched with, `max(0, depth - lmr_adjusted_reduction(...))` through `lmr_depth_of` -- the table's ticks, the node-type terms and, since S236, the quiet's own history summed and rounded once, which is why a node type that reduces harder also prunes earlier (the gate read `lmr_reduction(depth, move_number)` when S109 landed; S098 verdict 2 gave it the node terms) -- late move pruning past a count of 7.33 moves, doubled when improving, flat in depth because the project's own census found the cutoff index falling with depth; futility at `static + 147 + 170 * lmr_depth <= alpha` on a static adjusted by a table score whose bound certifies a direction (S108's layer (c); the futility margin was its only consumer until S234); history pruning below `-576 * lmr_depth` on the raw butterfly entry, nearly inert until S222 lands the continuation table; and quiet SEE below `-50 * lmr_depth^2`; each covered to lmr depth 8 and each switched off exactly by its cap at 0, the bisection's legs. **The gives-check exemption binds all four, late move pruning included**: the published form without it lost `MATE_IN_2_B_POS`'s mate in two at depth 3 at every count below 30 moves, so DEC-180's red-guard clause fired and S218 folded in; the skip-quiets flag is set at generation and applied to each quiet before `make_move`, where `move_gives_check()` reads the exemption off the parent's board (S268); the probed node still applies it after. Past the flag a quiet is not asked futility, history pruning or quiet SEE, nor S091's exchange test, none of whose answers could change its fate (S269); the probed node records it under late move pruning. Every rule has a direct guard test in `tests/test_search.cpp` and a mutant `tools/mutation_check.py` kills; the mate case `6qk/7p/2p2p1B/4R2P/4P1Q1/1p4P1/5P2/6K1 w - - 1 43` (Stockfish `#+2`, `e5e8`) was observed red with the guards removed. `bench` 27322394 -> 7111579; **decided by S109's one SPRT at `{0, 5}` nElo against `50e3661` on `noob_3moves.epd`: H1, LLR 2.97, `Elo +46.90 +/- 15.43`, `nElo +56.76 +/- 18.44` over 1364 games in 37 m 51 s, 0 forfeits (2026-09-13).** **Capture SEE pruning and an extra reduction ply entered the move loop on 2026-09-14, S091**: a capture whose exchange evaluation loses more than `50 * lmr_depth` is skipped under the same node guards as S109's four quiet rules, to lmr depth 8, switched off exactly by its cap at 0; and any move -- capture or quiet -- the exchange evaluation puts under zero is searched one ply shallower inside late move reduction's eligibility, a capture being unreduced by that rule so the ply is its whole reduction. The gives-check exemption binds both, asked before `make_move` through `move_gives_check()` on a capture as on a quiet (S268); `is_check_move` stays hardcoded false on a capture for the reduction guard, which reads `capture_gives_check`. Every rule has a direct guard test and a mutant `tools/mutation_check.py` kills; three mined-set mates whose lines run through a losing capture were observed red under named mutants. `bench` 7105111 -> 6267842; decided by S091's one SPRT at `{0, 5}` on 2026-09-14 (`adocs/data/S091_sprt.sh`, `adocs/data/S091_sprt.log`): **H1, `Elo 46.52 +/- 15.43` at `8+0.08` over 1360 games**, both rules kept; the stopping run's figure is upward-biased and the claim is at least 5 nElo (DEC-063). **One-ply continuation history returned with a scale of its own on 2026-09-14, S222 (DEC-194, DEC-198, DEC-209)**: the table of S024 verdict 1 -- `cont_hist[12][64][12][64]` on `search_state_t`, keyed on the previous move's (piece, to) and this move's, reached through one helper `continuation_entry`, written at every quiet cutoff and summed into `score_move`'s quiet return -- rebuilt on its own constants. `ContHistBonus` and `ContHistMalus` grade it in thousandths of its own band at chesso's median remaining depth 11, its bound is the `int16_t` ceiling as a definition rather than a setting, and `ContHistWeight` decides how much of the quiet band the term spans, so the band is `[-(QuietHistoryMax + ContHistWeight x 32767 / 100), +the same]` and still clears the countermove band by 100 at both declared maxima -- 688107 against 700000, asserted at both edges. (Its ceiling was halved to 1000 for S231's second weight on 2026-09-18, DEC-218, and returned to 2000 with that table's revert on 2026-09-20, DEC-224.) Three axes and not four because a bound and a weight over one table are one degree of freedom: DEC-194's two suspects, the doubled share and the shared bound, are the same statement about that span and the fit tests them on it. Ply 0 and the node after a null move pass no previous move and touch nothing, each asserted with the mutant that breaks it killed. History pruning still reads the raw plain entry. `bench` 6267842 -> 5950740, -5.1 %, at 3.6 % fewer nodes per second; the defaults above were first settings and **S222's own SPSA lane fitted them on 2026-09-14/15** -- `tools/spsa_s222.json`, `adocs/data/S222_spsa.sh`, eleven axes, 1250 iterations over 60000 games at 2+0.02 on `UHO_4060_v3.epd` so tuning and verification share no openings, 8 h 37 m, `adocs/data/S222_spsa_trajectory.tsv`. Every axis moved, so the run is not stuck and the SPRT is owed: `ContHistBonus` 15 -> 17, `ContHistMalus` 15 -> 18, `ContHistWeight` 25 -> 26, `QuietHistoryMax` 8192 -> 8831, `HistoryBonusQuad` 1 -> 6, `HistoryBonusLin` 0 -> 19, `HistoryBonusConst` 0 -> 2, `HistoryMalusQuad` 1 -> 0, `HistoryMalusLin` 0 -> 17, `HistoryMalusConst` 0 -> 36, `HistPruneCoeff` 576 -> 612 -- plain history's six coefficients and its band fitted for the first time in this project's history, the bonus quadratic at `6d^2 + 19d + 2` and the malus linear at `17d + 36`. **The weight landed near its seed**, the lane's own pre-registered reading that neither of DEC-194's suspects -- the doubled share, the shared bound -- is what the fit found, and the "at or under 5" row that would have owed a second attribution run is not triggered. `bench` 5950740 -> 5685915. The census on the fitted build reads 96.62 / 95.15 / 19.15 % against S024's 97.56 / 96.19 / 27.14, with a same-tree control at the incumbent vector at 18.94 % that attributes the fall to S109's and S091's pruning and not to the fit (`adocs/data/S222_census.txt`). **One gainer SPRT `{0, 5}` at the harness regime against the tree before S222, `d785b89`, decides the step as one vector under one verdict** (`adocs/data/S222_sprt.sh`, DEC-210): H1 keeps all eleven values and opens the two-ply table as its own step; H0 reverts the table and the vector to that baseline together, the eight never-fitted axes' fit becoming a step of its own. **Decided 2026-09-15: H1, `Elo 11.13 +/- 6.90` at `8+0.08` over 6278 games** (LLR 2.95, `adocs/data/S222_sprt.log`); the vector and the table stay, the claim is at least 5 nElo (DEC-063), and the two-ply table is S231. **Late move reduction scaled by the move's history measured zero and is not in the tree, 2026-09-16, S098 verdict 1 (DEC-213)**: `r -= clamp(hist_sum / LmrHistDiv, +/-LmrHistClamp)` through one helper that S109's gate shared was measured at three scales -- the band seed 8675 inert below depth 12 by node count, the two-axis lane's 699 / 3 at `Elo -2.92 +/- 5.02` over 11524 games, the census p90 1442 / 3 at `Elo -2.34 +/- 4.73` over 13078 games -- and never cleared `{0, 5}` at 8+0.08, both intervals mostly below zero; the term left in DEC-194's shape, the reduction and the gate read the table alone as before, `quiet_history_sum` stays as `score_move`'s reader, and the census, the lane and both runs are the evidence (`adocs/data/S098_v1_*`). **Late move reduction is adjusted by the node's type since S098 verdict 2, 2026-09-16 (DEC-214)**: `negamax_at` carries `cut_node` beside `is_pv`, so the pair names the three published node types by the prediction rules (the root PV; a PV node's first child PV and the rest CUT; a CUT node's first child ALL and the rest CUT; an ALL node's children CUT; the zero-window re-search keeps the scout's label, the full-window re-search under a PV parent is PV, the null-move child is the parent's opposite), with a Debug assertion that no node is both PV and CUT; the reduction becomes `r + LmrCutNode + LmrNotImproving + LmrTtCapture - LmrPv`, each 1 with range 0 to 2 (DEC-105 (c)) and 0 as an off value, clamped where the raw table was clamped, and **S109's shallow-depth gate reads the same adjusted number**, so the gate and the reduction are one value; at all four off values the helper returns the raw table and the engine is the one before the step, bench signature included. A firing census came first -- 21.12 / 52.75 / 24.83 / 26.72 % of 5478549 reduction sites at depth 12 (`adocs/data/S098_v2_node_census.txt`) -- so no term shipped inert; `bench` 5685915 -> 5469072. **Decided 2026-09-16: H1, `Elo 29.05 +/- 11.52` at `8+0.08` over 1990 games** (LLR 2.95, `adocs/data/S098_v2_sprt.log`) against `50fd965`, the tree verdict 1's removal left; the four terms stay at 1 ply each, the claim is at least 5 nElo (DEC-063), verdict 3 (the re-search rule) opens against `a771260`, and S127 refits the four beside the table's own constants and S109's thresholds. **The depth a reduced move's re-search runs at answers that search since S098 verdict 3, and it answers it only upward**: `lmr_research_depth` returns `child_depth + 1` where the reduced score cleared the node's own fail-soft best by `LmrDeeperMargin` with a reduction of at least `LmrDeeperMinReduction`, and `child_depth` otherwise; the base is the node's `best_so_far` before the move and never alpha, the returned depth is always strictly greater than the reduced depth, and the full-window re-search is untouched. `LmrDeeperMargin` at its range top is **not** an off value -- the fail-soft best sits below alpha at every scout node, so the condition still fires there -- and the rule's off value is `LmrDeeperMinReduction` at its own range top (DEC-215), where the re-search runs at `child_depth` everywhere and the engine is the one before the verdict, bench signature included. **A second path ran the re-search one ply shallower until 2026-09-18 and was removed after it was measured**: the pair read `Elo -9.97 +/- 7.56` over 4496 games, the whole interval below zero, and the pre-registered bisection's leg 1 switched the shallower path off and read H1, `Elo 5.75 +/- 4.37` and `nElo 7.44 +/- 5.65` over 14510 games against the same reference, so the loss was that path's. It left with `LmrShallowerMargin`, with the `reduction >= 2` guard written only for it and with the floor at 1 that only it could reach; the removal is behaviour-neutral at the shipped configuration and INV-6 proves it rather than asserting it -- `bench` 4646334 unchanged, `tools/search_bench.py` identical in every count and best move at depths 9 and 12, and the tune build at the rule's off value back at the reference's 5469072. **Decided 2026-09-18 (DEC-217): S098's three verdicts are spent** -- history scaling measured zero and is not in the tree, the node-type terms gained 29.05 and stay, the re-search rule lost 9.97 whole and gained 5.75 as its deeper half alone, which is what ships. **S095, 2026-09-20 to 2026-09-21 (DEC-222 clause 2)**: the node adjustment gains a fifth term, so the reduction is `r + LmrCutNode + LmrNotImproving + LmrTtCapture + LmrNoTtMove - LmrPv`. `LmrNoTtMove` is added where the node's table entry carries no move at all -- no entry, or one quiescence wrote without a move, which since S094 is the only way a moveless entry is made -- and it is 1 with range 0 to 2 (DEC-105 (c)), 0 being an off value at which the sum is the four-term sum and the engine is the one before the step, bench signature included (DEC-215). The step was written as a node-level depth cut and re-formed to this before it was implemented; that cut stays available as a later step. Decided by one `{0, 5}` nElo SPRT against the tree without the term (`adocs/data/S095_sprt.sh`): **H1, `Elo 5.92 +/- 4.50`, `nElo 7.51 +/- 5.70`, 14252 games, 0 forfeits** -- the term stays at its seed for S127 to fit; the claim is at least 5 nElo (DEC-063). `bench` 4646334 -> 4579468; two mate-carry short-line ceilings rose with it (DEC-225). **Singular extension, S097 verdict 1, 2026-09-21.** At a non-root node with no exclusion active, whose transposition entry carries a move, was searched to at least `depth - SeTtDepthMargin`, certifies a lower or exact bound and holds a score outside the mate band, the node is searched again at `(depth - 1) / 2` against the window `SeMarginPerDepth * depth` below that score, with the entry's move excluded, and never at a node whose ply has reached `SePlyFactor * depth`. If every alternative fails below that window the entry's move is searched one ply deeper -- one ply, once per node, and never recursively. A node searched under an exclusion takes no table cutoff, writes no entry, makes no null move, runs no reverse futility and starts no verification of its own; a node whose only legal move was excluded returns its own alpha rather than a mate or a draw (DEC-226). `SeMinDepth` 6, `SeTtDepthMargin` 2, `SePlyFactor` 5 and `SeMarginPerDepth` 1 are the settings: S261's fit of the DEC-105 (c) seeds 10, 4 and 9, `SePlyFactor` reached by no probe and left out of the lane; `SeExtend` 1 is the switch whose 0 is the tree before the step, bench signature included (DEC-215 clause 2); `SeMultiCut` is verdict 2's switch, described after verdict 1's result below. The entry's depth, bound and score are copied out beside the table move before any recursion, because the slot can be overwritten by a deeper node. `bench` 4579468 -> 5066204; at `go nodes 1000000` the three `search_bench` positions reach depths 16, 13 and 15 against 17, 13 and 17 before -- the cost the SPRT has to pay back, recorded (`adocs/data/S097_v1_sprt.sh`). Decided by one `{0, 5}` nElo SPRT against `5c76ea9`, 2026-09-21: **H0, `Elo -0.81 +/- 3.70`, `nElo -1.06 +/- 4.81`, 20080 games, 0 forfeits** -- a zero and not a loss, the nElo interval [-5.87, +3.75] centred within one nElo of zero. The extension alone does not gain 5 nElo; it stays at `SeExtend` 1, not as a gain, as the carrier of verdict 2, the multicut, and the whole block leaves the tree if that verdict reads H0 (DEC-227). **Verdict 2, the multicut, landed 2026-09-21.** A verification that fails high instead ends the node: where its score reaches this node's own beta, some move other than the entry's already clears a bar just under the entry's score at a reduced depth, and the node returns **that score** -- the fail-soft value the search found and never the window's own bound -- without searching a move; never at a PV node, never a value inside the mate band, and never against a beta inside the negative mate band, each pinned by a case and a mutant (DEC-141), the mate case being a mined row of "pruning does not hide a forced mate" observed red with the guard removed. `SeMultiCut` is 1 since verdict 2, the switch whose 0 is verdict 1's tree exactly, bench signature included (DEC-215). `bench` 5066204 -> 4493659; at `go nodes 1000000` the three `search_bench` positions reach 17, 13 and 15 against 16, 13 and 15 with the extension alone, one of the two plies the extension cost coming back. Decided by one `{0, 5}` nElo SPRT against the tree with the extension alone, `f02f59a`, 2026-09-22 (`adocs/data/S097_v2_sprt.sh`): **H1, `Elo 7.17 +/- 5.13`, `nElo 9.31 +/- 6.66`, 10470 games, 0 forfeits either side** -- the multicut gains at least 5 nElo over the extension alone (DEC-063); both rules stay at 1, the extension's zero on record and kept as the carrier of a measured gain (DEC-227); the six settings stay at their DEC-105 (c) seeds for S127 to fit. **A check extension was tried and left, S188, 2026-09-22 (DEC-228, DEC-230).** The in-loop form DEC-133 kept for one verdict after DEC-087 retired the pre-move-loop one: a move that gives check searched one ply deeper inside the move loop. Its first form -- every check, bounded by a ply guard and a one-ply budget shared with the singular extension -- read five plies lost at a fixed node budget and `bench` +94.6 % on the tree before any game, so DEC-228 re-formed it to the literature's safe-check gate (the move's own static exchange at threshold zero, on the moved piece's destination square) restricted to the last `CheckExtMaxDepth` plies before the horizon, which met the stated bar (`bench` +28.1 %, one ply lost) and was measured: one `{0, 5}` nElo SPRT against the tree without it (`adocs/data/S188_sprt.sh`): **H0, `Elo -13.84 +/- 8.95`, `nElo -17.71 +/- 11.44`, 3542 games, 0 forfeits** -- a loss, the interval wholly below zero. The rule, its three settings, its cases and its mutants left in the same step, `src/` returning to the tree before it byte for byte (`bench` 4493659, `search_bench` identical at depths 9 and 12); the two goldens the deeper tree had moved returned by the re-derivation scripts it gave them, which stay. The check-extension question has no successor step. The reported line's guarantee is again exactly the depth of the iteration that produced it, the singular extension not having moved it on the case that holds it. **The reduction is accumulated in fixed point, S236, 2026-09-23 (DEC-231); the history term was tried as a fraction of a ply and left, 2026-09-24.** The table holds ticks of a ply -- 1024 to the ply, a compile-time constant beside `build_lmr_table` -- the node-type terms are summed in the same unit, and the sum is rounded to whole plies once, at `lmr_adjusted_reduction`'s return, by `LmrRoundBias` added before the shift. The bias is 0, which floors as the old `uint8_t` cast did, and that is a measurement and not a choice (DEC-231): at 512 and at every bias from one tick up the engine lost the mate in "pruning does not hide a forced mate", so the accumulator is behaviour-neutral -- `bench` 4493659 with all eight replies identical to the tree before it, `search_bench` identical at depths 9 and 12 -- and stays as the precondition a fractional reduction term would need; S237 and S238, the two steps it was kept for, left on their H0s without carrying a fraction -- S237 moved whole plies and S238 was measured at 1024 ticks, one ply (S245). S098 verdict 1's history term came back in that unit, `clamp(hist_sum * 1024 / LmrHistDiv, +/-LmrHistClamp)` subtracted on the same expression the move ordering scores a quiet with, seeded from a census of `quiet_history_sum` at depth 12 (DEC-105 (b), `adocs/data/S236_hist_census.txt`), and was measured twice against the tree without it at `{0, 5}` nElo (`adocs/data/S236_sprt.sh`, `S236_v2_sprt.sh`): at a two-ply clamp **H0, `Elo -1.60 +/- 4.25`, `nElo -2.05 +/- 5.44`, 15658 games** on a tree half again the parent's; at one ply **no verdict, `Elo 2.61 +/- 2.64`, `nElo 3.38 +/- 3.40`, 40000 games**, the stalled walk the pre-registration named, a zero by DEC-063. The term left with its two settings, its cases and mutants and the two mate rows mined on its trees, each predecessor restored; DEC-213 stands, and a pair for the idea would be S127's to fit against games, not a third run's to pick. The shallow-depth gate reads the same summed and rounded reduction through `lmr_depth_of`. **Hindsight reductions were tried and left, S237, 2026-09-25 to 2026-09-26 (DEC-222, DEC-232)**: a node reached through a reduced first search corrected its depth by one ply from the parent's reduction and the mover's static-evaluation delta, seeded from a census at depth 12 (`adocs/data/S237_census.txt`); its `{0, 5}` nElo SPRT against the tree without it (`adocs/data/S237_sprt.sh`) **accepted H0 at 8072 games on 2026-09-26 -- `Elo -5.08 +/- 6.07`, `nElo -6.34 +/- 7.58`, LLR -2.96, 0 forfeits either side** (`adocs/data/S237_sprt.log`); the nElo interval reaches above zero, so the pre-registration reads it as a zero and not a loss, and the two thresholds went to their off values with the code behind them -- `bench` 4803214, `cd9d0e7`'s own total node for node. **A cutoff count was tried and left, S238, landed 2026-09-26 and removed 2026-09-27 (DEC-222, DEC-233)**: a late quiet was reduced one ply more once more than `CutoffCountThreshold` 5 of the node's children (the census p75, `adocs/data/S238_census.txt`) had failed high in their own move loops; its `{0, 5}` nElo SPRT against the tree without it (`adocs/data/S238_sprt.sh`) **accepted H0 at 32574 games on 2026-09-27 -- `Elo 0.25 +/- 2.96`, `nElo 0.31 +/- 3.77`, LLR -2.95, 0 forfeits** (`adocs/data/S238_sprt.log`); the nElo interval reaches above zero, so the pre-registration reads it as a zero and not a loss, and the adjustment went to its off value with the code behind it, the capture-mate rows re-derived under DEC-233 restored with it -- `bench` 4803214, `1680439`'s own total node for node. **Quiescence per-move futility, S112 (landed 2026-09-27, DEC-221, DEC-233)**: out of check, a capture that is neither a promotion nor a checking move, whose best case -- the stand pat plus `QsFutilityMargin` (226, S261's fit of the seed 188, the wiki's "around 200" as two of chesso's pawns, DEC-134 (a)) plus the victim's price in the search's own `qs_futility_value` table, an en passant victim a pawn -- is at or below alpha, is skipped before S015's exchange gate, and that best case is folded into the node's fail-soft value and stored as an upper bound. `QsFutility` 0 is the tree before it, node for node (DEC-215). Decided by one `{0, 5}` nElo SPRT against the tree without it (`adocs/data/S112_sprt.sh`): **no verdict at fastchess's 40000-game cap on 2026-09-28 -- `Elo 1.96 +/- 2.63`, `nElo 2.54 +/- 3.40`, LLR 0.06, 0 forfeits** (`adocs/data/S112_sprt.log`); the nElo interval reaches above zero, so the pre-registration reads the stalled walk as a zero, and the code stays at its seeds on the one exception it names, S022 measuring S015's exchange gate and delta pruning against it (DEC-236) -- `bench` 4649650. **ProbCut, S113 (landed 2026-09-28, DEC-221, DEC-233)**: at a non-PV node out of check below the root and outside S097's verification search, at a remaining depth of at least `ProbCutMinDepth` (6, S261's fit of the seed 8, the check height of Jiang and Buro's depth pair, DEC-134 (a)) and above `ProbCutDepthOffset`, with beta above the losing mate band and the bar `beta + ProbCutMargin` (87, S261's fit of the seed 49, one standard deviation of this engine's own depth-8-on-depth-4 regression at the paper's t = 1.0, DEC-134 (b)) below the winning one, `negamax_at` tries each capture and promotion the exchange evaluation does not write off against that bar -- a zero-window quiescence first, then, where it holds, a zero-window search of the capture's reply at `depth - ProbCutDepthOffset` (3, S261's fit of the seed 5, which made the node-level pair the paper's (4, 8)); a capture that leaves insufficient material is answered `DRAW_SCORE` before either, so no dead board is scored on its material or stored, and the draw meets the bar like any other value (S244) -- and a capture that clears the bar ends the node with its fail-soft score, stored as a lower bound at the node-level depth that search proved, `depth - ProbCutDepthOffset + 1`; the block is skipped when the table already holds an upper bound or exact score under the bar at least that deep. `ProbCut` 0 is the tree before it, node for node (DEC-215). Decided by one `{0, 5}` nElo SPRT against the tree without it (`adocs/data/S113_sprt.sh`): **H1 on 2026-09-28 -- `Elo 7.70 +/- 5.41`, `nElo 9.87 +/- 6.93`, LLR 2.95, 9654 games, 0 forfeits** (`adocs/data/S113_sprt.log`); the settings stay at their seeds for S127 -- `bench` 3591364. **Quiescence searches quiet queen promotions, S131 (landed 2026-09-28, DEC-221)**: out of check it searches every capture and every promotion to a queen, the ones that take nothing included -- `generate_captures()` emits all four promotions (INV-3) and the filter drops only the three underpromotions that take nothing -- and a queen promotion that takes nothing meets S112's promotion exemption and S015's exchange gate, which it reaches through `see_ge()` because `capture_cannot_lose()` answers false on an empty target; a capturing promotion is a pawn's capture and never reaches `see_ge()`. It is ordered at `capture_score()`'s empty-victim row, -100. At 0 `QsQueenPromotions` gives the tree before it, node for node (DEC-215). Before any game the class was 0.85 % of the filter loop's moves over the bench positions at depth 12, and the exchange gate declined 96.5 % of it. Decided by one `{0, 5}` nElo SPRT against the tree without it (`adocs/data/S131_sprt.sh`): **H1 on 2026-09-29 -- `Elo 17.84 +/- 8.83`, `nElo 23.59 +/- 11.66`, LLR 2.97, 3412 games, 0 forfeits** (`adocs/data/S131_sprt.log`), where the admission census had predicted a zero -- `bench` 3429473. **Deleting S015's exchange gate in quiescence was tried and left, S022 verdict 1, landed and reverted 2026-09-29 (DEC-221)**: out of check quiescence stopped declining a move the exchange evaluation writes off, so every capture and queen promotion that passed the filter's drop and S112's futility test was searched and quiescence called neither `capture_cannot_lose()` nor `see_ge()`, behind `QsSeeGate` 0, whose 1 gave the tree before it node for node (DEC-215). Before any game the exchange evaluation wrote off 48.8 % of the filter loop's moves past the drop over the bench positions at depth 12; per-move futility skipped 7.0 % of those before the gate saw them and the gate declined the rest, 45.4 % of the loop's moves -- reach, not a forecast (DEC-239). Its one `{-5, 0}` nElo SPRT against the tree with the gate (`adocs/data/S022_v1_sprt.sh`) **accepted H0 at 900 games on 2026-09-29 -- `Elo -65.22 +/- 17.66`, `nElo -85.89 +/- 22.70`, LLR -2.96, 0 forfeits** (`adocs/data/S022_v1_sprt.log`), a regression: `QsSeeGate` went to 1 and the switch's code left with it, the four goldens re-derived for the candidate restored with it -- `bench` 3429473, `d446783`'s own total node for node. **A node-level delta early-out in quiescence was tried and left, S022 verdict 2, landed 2026-09-29 and removed 2026-09-30 (DEC-221)**: out of check, above `QsDeltaPhaseMin` 0 and before anything was generated, a node whose ceiling -- S112's futility base, the queen's price in S112's victim table, and that table's queen less its pawn when a pawn of the side to move stood on its seventh -- was at or below alpha ended there, returning the ceiling as an upper bound; it dropped the checking captures S112 searches, whether a capture gives check being unknown before generation, and never ran in check, behind `QsDeltaEarlyOut` 1, whose 0 gave the tree before it node for node (DEC-215). Before any game it ended 12.67 % of the out-of-check quiescence nodes that reach generation over the bench positions at depth 12, 72.3 % of them with nothing to generate and 804 with a move the tree searches -- reach, not a forecast (DEC-239). Its one `{0, 5}` nElo SPRT against the tree with S015's gate and without the early-out (`adocs/data/S022_v2_sprt.sh`) **reached fastchess's 40000-game cap with no verdict on 2026-09-30 -- `Elo 2.34 +/- 2.63`, `nElo 3.03 +/- 3.40`, LLR 0.87, 0 forfeits** (`adocs/data/S022_v2_sprt.log`), a zero by its third row: `QsDeltaEarlyOut` went to 0 and the code left with it, `QsDeltaPhaseMin` with it, the three goldens re-derived for the candidate restored with it -- `bench` 3429473, bench-identical to `58585f8`'s, S244's screen the one engine difference (DEC-242). Deleting delta pruning is S022's recorded outcome; S112's per-move futility is the form that stays. **A two-ply continuation history table was tried and left, S231, 2026-09-18 to 2026-09-20 (DEC-224)**: `cont_hist2[12][64][12][64]` beside the one-ply table, keyed on the move two plies back, on three axes of its own, fitted with the one-ply three in one 60000-game lane (every axis moved, none at a bound, `ContHist2Weight` 26 -> 24), and measured as one vector against `3a649c0`, the tree before it: **H0, `Elo -2.65 +/- 4.82`, `nElo -3.40 +/- 6.20`, 12070 games**, 0 forfeits, the census having the table read non-zero on 27.51 % of quiet scores so the zero is the technique's and not inert wiring. `src/` returned to `3a649c0` whole -- table, axes, and the one-ply three back to S222's fitted 17 / 18 / 26 -- proved by `bench` 4646334 to the node; `ContHistWeight`'s declared ceiling is 2000 again (DEC-218's halving went with the second weight). The lane, census and SPRT evidence stay under `adocs/data/` (`S231_spsa_trajectory.tsv`, `S231_census.txt`, `S231_sprt.log`). The two removal verdicts DEC-222 (7) attached to an H1 are not owed. The one-ply table's own H1 (DEC-210) is untouched. |
| exchange evaluation | `see()` exact, `see_ge()` fast; quiescence declines losing captures and a queen promotion that takes nothing onto a square it cannot hold -- a pawn's capture, a capturing promotion among them, is let through by `capture_cannot_lose()` before `see_ge()` is asked (S131); S022 re-measured the gate against a tree with per-move futility: H0 at 900 games on 2026-09-29, `Elo -65.22 +/- 17.66`, `nElo -85.89 +/- 22.70`, a regression (`adocs/data/S022_v1_sprt.log`), and it stays |
| time management | the clock becomes an allocation for this move -- `remaining / movestogo` with a `movestogo`, and **5 % of what is left plus half the increment** without one -- and the allocation becomes two limits: a soft one at 60 % that decides whether to begin another iteration, and a hard one at 300 % that a timer is armed at and that stops the search inside an iteration. The hard limit is clamped to `remaining - MOVE_OVERHEAD_MS` and floored by the S036 rule, and nothing downstream raises it; the soft limit is clamped to it. The soft limit is then scaled after each completed iteration by three factors multiplied together: **4 % off per consecutive iteration with an unchanged best move, up to 8**; up to **+50 % for a score that has fallen 100 centipawns or more since the previous one**; and, **since 2026-09-21, S132**, from the iteration at `TmNodeMinDepth` on, `(TmNodeBasePct - share) * TmNodeScalePct / 100`, where the share is the percentage of the root's own nodes spent under the move about to be played, accumulated over every iteration and every aspiration re-search of this `go` -- a choice that ate most of the search is not in doubt and gets less clock, a spread over many moves gets more. **The 30 % floor is on the product.** The third factor's three settings are chesso's own (DEC-105 (b)): a census of 300 stratified positions from the S021 pick at `go depth 12` (`adocs/data/S132_node_share_census.py`) put the median share at 53.5 %, and the two constraints -- neutral at the median, the floor at a share of 100 % -- give a scale of 151 and a base of 120, the depth gate being `AspirationMinDepth`'s value; a scale of 0 makes the third factor 100 at every share, which is the rule's off value, proved on the tree (DEC-215). The counting behind the share is behaviour-neutral (INV-6: identical `search_bench` counts and best moves at depths 9 and 12, `bench` 5066204 unmoved, the root snapshot priced at -0.10 % +/- 0.48 over twelve interleaved pairs), and the multiplier was decided by one `{0, 5}` nElo SPRT against `778c7b0`, 2026-09-21 (`adocs/data/S132_sprt.sh`): **H1, `Elo 16.28 +/- 8.47`, `nElo 21.21 +/- 11.01`, 3822 games, 0 forfeits either side** -- the claim is at least 5 nElo (DEC-063); the three settings stay at their census seeds for S127 to fit, with the time-management family's second-control caveat (S085) written into that lane, and a second-control confirmation before they are called shipped is the owner's parked question. A time the GUI named with `go movetime` is not scaled. **`DEFAULT_MOVES_TO_GO` is gone**: a sudden-death control no longer divides the clock by a move count nobody sent. The twelve constants are in `src/search_params.hpp` (S073) and the base allocation is deliberately the number the old formula produced at `movestogo 20`, so the SPRT measures the split and the scaling rather than a re-tuned base. **SPRT H1 accepted** at `elo0=0 elo1=10 alpha=0.10 beta=0.10`, 500 games in 21 m 59 s against `1069cc6`, `Ptnml(0-2) [13, 44, 94, 63, 36]`, and **0 time forfeits in the 500** -- checked from the PGN filtered to this run, because the fastchess log is WARN-only and was empty. The point estimate `+45.42 +/- 23.47` is **not** the effect size: an SPRT stops early exactly when the observed effect has run favourable. Recorded verdict: not a regression, sign positive (2026-08-18, S089; DEC-071). **The hard timer's disarm is one decision since 2026-08-23, S163.** `stop_search_after_ms()` sleeps and then asks whether the search it was armed for is still current; that check and its store into the stop flag are under `session_mutex`, and `begin_search_session()` publishes the new session id and the cleared flag under the same lock. Two separate atomics were not enough: a timer preempted between its load and its store raised the flag after the next `go` had cleared it, and that search died at its first poll -- depth 1 and an instant reply for no reason, iteration 1 running on the local `never_stop` so a move was still produced. Stale timers are the normal case and not an edge, a move ending at its soft limit with its hard timer still sleeping when the next `go` arrives, every move of every game. **Measured red then green with one harness and one widening**: a scratch 500 us `sleep_for` between the check and the store -- widening the window that already existed, not inventing one -- gave **46 hits in 12328 iterations** before the fix and **0 in 23651** after, `tools/timer_race_stress.py` both times. The unwidened race did not fire: **513787 iterations over 15 minutes on the pre-fix build**, one pinned core and the machine otherwise idle, 0 hits -- and 530104 in the same 15 minutes on the fixed build, also 0. That is the recorded outcome and not a claim that it cannot fire: the window is nanoseconds and the fix rests on the interleaving, with the harness kept as the net. `command_test` cleared the flag without moving the session, so the last `go`'s hard timer was armed against its searches; it calls the same helper now. Behaviour-neutral at fixed depth and discharged on node counts: 121512 / 800769 / 62907 and `c3d5` / `e2a6` / `d7c8q` at depth 9, identical to `c59cf5e` (INV-6). `2026-08-22_adversarial-F05` |
| absent, evaluation | S135's bad bishop and its rammed share, tempo, S125's dropped doubled pawns by file and backward pawns by rank, and S122's two defenders' weights, at zero since its screen dropped them — present in the code, shipped at zero weight; S122's P6 wider zone and P7's retired linear five were not taken (DEC-353). At zero they change no node and cost nothing: S135's cost run's `parent` comparison read the zero-weight landing inside the A/A floor on g++ 13.3, and since S135's form a zero-weighted placement column is in no expression whatever the columns beside it weigh; the tuner carries their 6, S125's 20, S122's 2 and, since S124's landing, S124's 19 -- the thirteen factors at 128, in no expression, and so since S124 closed on three H0 verdicts (DEC-364), and mop-up's six, at zero until S369 shipped five of them off zero (DEC-381) -- and, since S102's phase 1 landed (2026-12-01, DEC-351), S102's 24 -- the outposts' nine cells and space's three, a half each, at zero, in no expression, their screen waiting on DEC-366's reading and S126 (DEC-367) -- making 1214 fitted and 1149 shipped since S369 (DEC-314, DEC-331, DEC-333, DEC-350, DEC-353, DEC-381; 1214 and 1143 from S102's landing to S369's; 1190 and 1143 from S124's landing to S102's; 1171 and 1143 from S122's H1 to S124's landing; 1171 and 1095 from S122's landing to its candidate, its 50 in no expression; 1121 and 1095 before S122's landing; 1121 and 1047 from S101's landing to its candidate; 1073 and 1047 before S101; 1073 and 1045 from S125's candidate to its close; 1073 and 1007 from S125's landing to its candidate; 1013 and 1007 before S125; S123's 58 shipped at zero from its landing to its candidate, fitted and shipping since its H1, DEC-329; 955 and 949 before S123, 831 and 825 before S121's table). **Rook on the seventh is gone, not absent**: it was the signed sum of eight `psqt[rook][8..15]` columns, so its zero weight was folded into those squares and the feature deleted with passer bucket 5 (2026-10-12, S134; DEC-090). Measured from the engine before the deletion: both equal that occupancy on every corpus row, 1264773 and 550880 rows non-zero, 0 violations. `tools/feature_audit`'s identity report over the 823 left: rank exactly 784 (bounded both ways), the nullity of 39 all accounted for -- 32 pawn columns on ranks 1 and 8, five material-against-table directions, one per king table -- and no further exact dependency; on the 827-parameter layout the same report finds exactly the four the fold removed, at the same rank; and over the 831 since S135, on S083's corpus, rank exactly 792, the same 39, the four new columns identified. The rest of this row is the history of the five. **The reason is not "they measured zero", and S100 is what corrected that wording** (2026-08-20); for tempo it is, since S136's H0. Four of the five — the pair and the three rook features — share **one bundled SPRT**, −5.48 +/− 11.46 over 2284 games at `--fast` bounds `elo0=0 elo1=10`, and were then zeroed **by hand**; published figures for the parts are +8.2 for the pair and +9.86 for a rook file retune, which those bounds cannot resolve (DEC-063, DEC-084). Tempo **reached neither bound** at S027 — −0.69 +/− 9.64, LLR −1.46 against −2.20 over 3000 games — recorded as unresolved; **S136 measured it as zero**: fitted alone (`--only tempo --lambda 0` on S083's corpus, DEC-321) to mg 10 / eg 1 and kept by DEC-315's screen, its `{0, 5}` nElo SPRT at 8+0.08 read **H0** (nElo −0.90 +/− 4.70 over 21014 games, the stopping run's figure and not the effect size; 2026-10-28, `adocs/data/S136_sprt.log`), and the paste reverted whole (`adocs/data/S136_candidate.diff`). And every fit from S065 to S083 carried `--freeze tempo,piece_placement` (DEC-057), so all ten parameters were **held** at zero rather than fitted to it, until S135 fitted the placement group (2026-10-26) and S136 tempo (2026-10-27, H0 above); DEC-057's freeze was a command-line convention no file holds. What S100 did exclude, for all five: a wrong feature (10795695 rows re-extracted, 0 disagreements), a wrong gradient (worst 4.9e-8 against finite differences over all 827 parameters), a pipeline that cannot recover a known vector (18 of 22 identified parameters exact, train error 0.000000), and a coverage desert (every column non-zero on 5.10 % to 31.38 % of rows). Two of the six symptoms it diagnosed are **exact algebraic degeneracies and their split from the tables is not identified at all**: rook-on-the-seventh against `psqt[rook][8..15]` and passer bucket 5 against `psqt[pawn][8..15]`, both R² 1.000000 with 0 violations in 1264773 and 550880 non-zero rows, which is why `passed_pawn_mg[5]` read −17 as shipped until S134, −1 in S065's frozen fit and +22 in its unfrozen one while every other bucket moved by at most 4. Mobility arrived at S034, king safety, passed pawns and pawn structure at S027 |
| absent, search | extensions other than the singular one (S097 verdict 1, 2026-09-21; the safe check extension near the horizon was tried and left on 2026-09-22, S188), the node-level internal iterative reduction (S095 shipped the reduction-term form instead), delta pruning (S022 measured the node-level form and deleted it: no verdict at the 40000-game cap, `nElo 3.03 +/- 3.40`, a zero), capture history, the non-pawn and continuation correction tables (S110 and S111; the pawn-keyed one is present, S099 relanded by S286). **Forward futility, late move pruning, history pruning and quiet SEE pruning left this row on 2026-09-13, S109**, and the `improving` flag -- present as a definition since S108 with no in-search call site -- got its consumer there: late move pruning's count doubles when improving. Reverse futility left this row at S033 (2026-08-16), aspiration windows at S021 (2026-08-17) and razoring at S116 (the row named it until S286). **Measured 2026-08-19, this is what the row costs:** after `e4 e5 Nf3 Nc6 Bb5 a6` at `go movetime 250` chesso reaches **depth 12 on 1448572 nodes** where Stockfish reaches **depth 15 to 16 on 158837 nodes** — nine times the nodes, four plies shallower. DEC-081 is the decision that follows from it |
| absent, evaluation model | mobility's count has no area: S121's screen dropped own blocked and low-rank pawns' exclusions in place of `~own` (DEC-326), and the own king's square was never measured; king safety's five attacker and incidence weights stay linear beside S122's curve; retiring them was not taken (DEC-353) and is S126's lead. Also absent from play: the king zone's defenders, at zero (row above), and P6's wider zone (DEC-353); and an evaluation cache, outposts and space. Endgame scale factors are present in the code since S124's landing, at the identity and in no expression (row above). Mop-up, landed with them at zero, is not absent since S369: it ships at S124's P1 weights, `mopup_mg {96, 149, 0}` and `mopup_eg {15, 13, 6}` (row above). S124, S102 and S126 |
| machinery | ~~the transposition table is **direct-mapped**, one 24-byte entry per slot with no bucket; 24 bytes divides neither 32 nor 64, so entries straddle cache lines~~ **since S119 it is 64-byte clusters of three 20-byte entries** (an entry's last byte, padding until S292, is `no_move_skipped`: whether the node that wrote it searched every legal move, read only by the null move's table guard), aligned to the line (`static_assert`ed, and allocated so), indexed by the high bits of the hash through a 64 x 64 multiply so every megabyte of `Hash` is used (16384 clusters a MB; until then the entry count was floored to a power of two: 524288 entries in 12 MiB at Hash 16, now 786432 in 16 MiB). An entry keeps the hash's low 32 bits, so a match checks about 50 bits at Hash 16 and a probe of an absent position returns another's entry with probability 3 / 2^32; the move and the mate line are guarded against that, the score and bound are not (`tt_get_entry()` states the trade). A store of a position its cluster holds keeps the old rule (depth-preferred inside a search, always across searches); any other store takes the never-written way, else the way worth least, depth less 2 plies a search of age, age being a distance on the 16-bit generation's 65535-search cycle. **The child's cluster is prefetched since S119**, one line, the moment `make_move()` or `make_null_move()` returns in the search (`tt_prefetch()`); node-identical. **On Linux the table is an anonymous mapping aligned to 2 MiB and advised `MADV_HUGEPAGE` since S119**, falling back to `calloc()` aligned by hand to a line where the mapping is refused or the platform has no such advice; node-identical. Measured 2026-08-19, `go movetime 2000` from the start position: 16 MB against 512 MB is **36 % fewer nodes and 21 % lower nps**, and the rating list runs 128 to 256 MB while `fastchess.sh` runs 16. S119, and S105 for the regime |
| absent, machinery | ~~quiescence never probes or stores the transposition table~~ **it does both since 2026-08-18, S094**: an entry it writes is stored at `TT_DEPTH_QS = -1`, below every depth the main search can ask for, so it answers quiescence and nothing else, while quiescence accepts every entry in the table. `tt_entry_answers()` is the one place the depth rule lives and both callers go through it. The store carries no move where the node stood pat. **The SPRT that decides it returned zero**: 3000 games in 2 h 07 m against `bd45afe`, **no bound reached**, `LLR -1.32`, `Elo -0.23 +/- 9.32`, `nElo -0.31 +/- 12.43`, 49.97 %, 0 time forfeits. Recorded as zero and kept, DEC-079 -- the commit also carries the mate-score fix below, which is not a zero. Two things came out of it that were not in the plan: `de_normalize_score()` excluded `+/-MATE_MAX` and quiescence is the only writer that reaches it, so a mate with no legal reply read back three plies short until the bound was made inclusive; and `tt_store_entry()` no longer asserts a non-zero move, the main search asserting its own instead. ~~no static evaluation in a table entry~~ **the entry carries one since 2026-08-18, S094**: `int16_t eval`, `TT_EVAL_NONE` where the node that wrote it never had one. **The hazard the step names does not exist here and that is measured, not argued**: the field lands in padding the key's alignment was already reserving, so `sizeof(tt_entry_t)` is **24 before and after**, and `tt_resize()` floors the entry count to a power of two, which absorbs any entry size from 17 to 32 bytes -- 4 MB buys 131072 entries at 20, 24 or 32 bytes alike. So the layout change is behaviour-neutral and INV-6 is discharged on node counts rather than owed an SPRT: **164123 / 670488 / 84351 nodes, `c3d5` / `e2a6` / `d7c8q`**, identical to the commit before it. What is stored is the score and never the bound `evaluate_lazy()` returns in its place, which is why that function now reports which of the two it returned -- a bound is true on one side of one window and an entry outlives the window. Quiescence stores it where the shortcut did not fire; the main search stores it at the reverse-futility nodes, the only place it computes one, and no call was added anywhere to fill the field in (INV-4). **Quiescence reads it back in place of the recomputation, and that measured zero too**: **H0 accepted** in 1954 games and 1 h 23 m against `7d2da9d`, `LLR -2.21`, `Elo -6.40 +/- 11.42`, `nElo -8.64 +/- 15.40`, 49.08 %, 0 time forfeits -- H0 being "not a +10 improvement", which a true zero satisfies. INV-4 still holds -- the number came from the accumulators `make_move` maintains and nothing stopped maintaining them; what is skipped is a second rebuild of the same score from them. **The reach is small and measured**: over a depth 12 search on the kiwipete position, 2530591 quiescence nodes past the probe found any entry at all on **19901 of them, 0.79 %**, carried an evaluation on 11882 of those, and the number differed from a fresh `evaluate_lazy()` on about 0.05 % of nodes -- so the probe hit rate, not the field, is what limits it. ~~The reverse-futility site is not a consumer yet and is now S103~~ **it reads the field since 2026-08-19, S103**, which is where the value turned out to be: reverse futility takes the stored number where the probe it already paid for found one and calls `evaluate()` only otherwise. **Behaviour-neutral and discharged on node counts, no SPRT owed**: 164123 / 670488 / 84351 at depth 9 and 1162576 / 5167100 / 683367 at depth 12, `c3d5` / `e2a6` / `d7c8q` at both, identical to `45ec005`. **The hit rate is a property of how warm the table is and was counted, not argued**: 3368027 of 14589403 calls at the site, **23.09 %**, over 300 positions at depth 10 through one engine process, and **0 disagreements** with a fresh call; the three `search_bench` positions at depth 12, one process and one table for all three, read 173440 of 1617617, **10.72 %**, 0 disagreements. **The speed-up is +2.47 %**, 95 % CI +1.35 to +3.59 %, geometric mean ratio 0.9759 over one interleaved run of 24 alternating pairs, paired t -4.36. It is smaller than a single before-and-after comparison on this machine can resolve -- `bench_movegen` reported resolution 0.1 % but 2.6 % spread that session and `bench_eval` 3.0 % -- and the pairing is what resolves it. 291 ms of skipped `evaluate()` at 86.41 ns a call against an 11.55 s base predicts 2.52 %, which is the clock's number reached from the call count instead. **The bound conditions and the mate-score round trip were swept in 2026-08-20, S106, and nothing was found**: every store and probe in both searches was walked against the source, and the eight sites are correct -- the exactness test in both searches is against the bound the node started with, `de_normalize_score()` runs before the bound comparison so a mate bound is compared re-based, and quiescence's stand-pat lower bound is true because `evaluate_expensive()` is clamped to `+/-LAZY_EVAL_MARGIN`. What the step leaves behind is nine tests, each observed red under a stated mutation -- swapped bound conditions, comparison before adjustment, each of the four ply terms dropped, the draw tests moved below the probe -- and a `static_assert` that the mate band exceeds `MAX_PLY`, which the round trip has always depended on and nothing held. Two things are recorded as accepted rather than fixed: quiescence probes with no draw checks (GHI, the published state of the practice), and `negamax` could overwrite a stored `eval` with `TT_EVAL_NONE`, which S108 has since removed. **Quiescence stands pat on the table *score* and not only on the stored static evaluation since 2026-08-22, S130** -- the layer above S094's, and the one the published record prices best. Where the probe already paid for did not answer the node outright, its score is still a bound on this position, and it moves the stand pat in exactly the one direction its type certifies: a `TT_BETA_NODE` may only raise it, a `TT_ALPHA_NODE` may only lower it, an exact score replaces it -- the last arm unreachable today, since `tt_entry_answers()` returns an exact entry whatever the window is, and written anyway because the rule is stated by bound type and not by which arms the probe leaves over. **A mate-band score is never substituted**, tested on the raw score, which is ply-independent because the band is 1000 wide against a `MAX_PLY` of 128; the stand pat is handed to the parent and stored by three separate paths, and a mate distance entering there is a mate no search found. The `eval` field keeps S094's semantics exactly: `stored_eval` is fixed from the static number before the substituted stand pat exists, so an improved stand pat cannot reach it. **And the node stores only what it can still claim, which S130 as first written did not** -- the final store marked the entry exact whenever `best_value > alpha0`, which is correct while the stand pat is the static score and false once it is a bound, so `value >= s` was written back as `value == s` at the same key and depth, over the entry that certified it. The upper-bound case was unconditional: an upper-bound entry only reaches the stand pat when its score is above alpha, so the capped value is always above `alpha0`. Instrumented over three positions at depth 12, **386 of the 561 exact stores at that site were laundered bounds, 69 %**. The stand pat now carries its bound kind beside its number and the store degrades: still the raised stand pat means a lower bound, still the lowered one means an upper bound, and a searched move that took over the maximum restores exactness -- except where the floor was *lowered*, since the static score it displaced may beat that move too, which is the one asymmetry and it has its own test. With no entry every branch reduces to the pre-S130 code exactly, and a raise nothing beats now re-stores the same `TT_BETA_NODE` it read instead of upgrading its own evidence, so the substitution is fixpoint-stable. DEC-102. **The reach is thin and it was counted before the match was booked**: over the three `search_bench` positions at depth 12 in one process, quiescence reached the stand-pat site 1821940 times, found any entry on **20432 of them, 1.12 %** -- up from S094's 0.79 % as the probe warmed -- and substituted on **4161 raises, 0.228 % of sites**, plus 151 caps at 0.008 %; the exact arm fired 0 times and 0 entries were rejected for a mate score, which is why the band exclusion is held by a unit test and not by a counter. **The bound-valued stand pat is a pinned input class since 2026-08-23, S164**, and it was not one before: every other case searches a window wide enough that `evaluate_lazy()` cannot shortcut, so the substitution was only ever measured against the exact 563. The new case searches `(0, 100)`, where the cheap 567 less the 184 margin is already clear of beta and the stand pat handed to the substitution is a bound rather than a score. Gating the substitution on `static_eval_is_exact` is invisible to all 70 other cases in `test_search` and caught only by this one, `2026-08-22_adversarial-F07`. **The SPRT returned no verdict and that is the recorded outcome**: 16784 games in 7 h 12 m against `293a45b` at `elo0=0 elo1=5`, `Elo 1.14 +/- 4.04`, `nElo 1.48 +/- 5.26`, `LOS 70.95 %`, `LLR -0.71` inside `(-2.94, 2.94)`, 50.16 %, 0 time forfeits in 16788. Not a slow approach to a bound but an oscillation around zero: over 839 samples the LLR stayed inside `[-1.71, +0.69]`, never past 58 % of the way to H0 or 23 % to H1. **Kept and recorded as zero, DEC-103**, on a positive point estimate, the S005/S006/S015 precedent, a thin mechanism that S119 widens (S120 would have; retired, DEC-257), and -- the load-bearing reason -- the bound-type rule being durable infrastructure that S112, S022 and S116 each need before they substitute into the same stand pat. **The published figures did not transfer, for the third time this session**: Weiss cca90ea7 measured +10.78/+12.09/+21.44 and Ethereal 25e56feb +11.04/+3.12/+2.55, while Lynx PR #1319 -- the only exactly-shaped record, qsearch only on top of an existing eval-field read -- merged at about zero over 60152 games, and it is Lynx's number this reproduced. DEC-019. `adocs/data/S130_sprt.sh` is the run, its three readings pre-registered before the first game including the no-verdict clause with 8000 games on it, and `adocs/data/S130_sprt.log` is what it printed; an earlier run was killed at 103 games because it was measuring the unsound store, `adocs/data/S130_sprt_run1.log`. **Every main-search node that is not in check computes its static evaluation once and the entry carries it, since 2026-08-23, S108.** Until then the main search computed one **only at reverse-futility nodes** and `static_eval` was `TT_EVAL_NONE` everywhere else by design, which is why S092's improving flag was retired into this step: it had no input to read. The compute-or-read now sits at the top of the node, below the leaf test and the TT cutoff -- the entry's number where the probe already paid for found one, a fresh `evaluate()` otherwise, the sentinel in check -- and `search_state_t` carries `int static_evals[MAX_PLY]`, written by every node that recurses and **before** the first recursion, null move included, because a slot left unwritten holds the last node at that ply and improving would compare against a position that is not this one's ancestor. `evaluate()` and never `evaluate_lazy()`: a window-relative bound cannot be compared across plies or stored in an entry that outlives the window. `tt_eval_to_store()` is the store-side rule -- an incoming `TT_EVAL_NONE` keeps the number the slot already holds, but only when the key matches **and the generation says the slot was ever written**, since a fresh slot has key 0 and eval 0 and 0 is an ordinary evaluation. **The step shipped in two commits and the first is behaviour-neutral, discharged on node counts per INV-6**: 121512 / 800769 / 62907 at depth 9 and 639228 / 3430710 / 367858 at depth 12, `c3d5` / `e2a6` / `d7c8q` at both, identical to `bbbd9f4`, with the stored value held at its old semantics through one transitional variable so every store was byte-identical. **Its cost is the one number this step buys nothing back for: -1.21 % nps**, sigma 0.96 % on the paired ratio over 12 interleaved pairs at `go movetime 3000` from the start position, the candidate faster in **1 pair of 12** -- a sign test at p ~ 0.006, which matters because CLAUDE.md's rule 5 would call a bare -1.2 % noise and the pairing is what resolves it. About -1.7 Elo at DEC-083's conversion. **The second commit's reach was counted before the match was booked**, over 200 book positions at depth 12 with Hash 16: main-search stores carry an evaluation on **92389379 of 159810384, 57.8 %**, the preserve fires **259867** times, and of **137392769** quiescence stand-pat sites **794270 (0.578 %)** are reached with an entry carrying an evaluation, **313851 (0.228 %)** of those from a main-search entry, and **29492 (0.021 %)** of those get a number that differs from what `evaluate_lazy()` would have returned -- which is the whole behavioural surface of the change, a stand pat that is now an exact score where it was a lazy bound. **And the step's own prediction that node counts would move "by construction" was wrong at one hash and right at another, which is the finding worth keeping**: at the engine's default hash the same change is invisible -- 60 book positions at depth 11 read **63680446 nodes on both sides, 0 node-count and 0 best-move differences** -- while at the Hash 16 the S105 regime plays, 200 positions at depth 12 give **3 differing node counts** (-4.0 %, -24.5 %, -2 nodes), 0 differing best moves, and -0.15 % in total. The reach is a function of **replacement pressure**, not of depth or sample size, because a preserved evaluation is worth something exactly where entries are being evicted. So INV-6's node-count discharge is only ever as strong as the pressure the sample puts on the table, and a change to replacement or storage semantics has to be sampled at the hash the match plays or the discharge is measuring an engine nobody plays. `adocs/data/S108_node_reach.py` is the instrument and carries both readings. **H1 accepted** against `elo0=-5 elo1=0 alpha=0.05 beta=0.05` in **12774 games and 5 h 26 m 38 s** against `bbbd9f4` -- the step's parent and not the first commit, a deviation recorded in `adocs/data/S108_sprt.sh` before the first game so that the run prices the whole step and not only the half of it that the hoist's throughput cost is absent from -- `LLR 2.98` past 2.94, `Elo 2.28 +/- 4.40`, `nElo 3.13 +/- 6.03`, `LOS 84.58 %`, `Ptnml(0-2) [500, 1322, 2695, 1334, 536]`, 50.33 %, DrawRatio 42.20 %, **0 time forfeits in 12776**. So a regression of **5 nElo** or more is excluded -- **3.64 logistic Elo** at this run's own pair, `nElo 3.13` against `Elo 2.28`, ratio 1.37 -- and **no gain is claimed**: the interval reaches below zero and the pre-registered reading said the magnitude would not be established. What the positive sign does say, without establishing it, is that the read-back saving and the tightened stand pat between them covered the throughput the hoist spent -- the arithmetic on -1.21 % nps alone predicted about -1.7 Elo and the games did not read negative. `adocs/data/S108_sprt.log` is what the run printed.  Layer (c) of the step -- a direction-certified table *score* as the input to a pruning margin, Lynx #1973's +2.07 +/-1.50 -- was deferred to S109 by the owner's decision and is that step's first line. quiescence is capped at `MaxQsearchDepth` plies, 19 as shipped since S085 retuned it from 8. **Quiet history is butterfly-indexed with a malus and gravity ageing since 2026-08-22, S093.** It was `[piece][to]`, a `depth*depth` bonus to the move that cut off, no penalty for anything else, and a `std::min` saturation at 600000 standing in for ageing -- so it was a monotone "moves that ever worked" counter and not a signed preference, and two same-type pieces going to the same square shared one cell while two different pieces going the same way did not. It is now `int16_t quiet_history[2][64][64]`, `[side to move][from][to]`, 16 KB, updated by the one published line `entry += clamp(b) - entry*|clamp(b)|/QuietHistoryMax` with `+b` to the quiet that caused the cutoff and `-b` to every quiet the node searched before it. Three things follow from that algebra and each is asserted rather than argued: the interval `[-QuietHistoryMax, +QuietHistoryMax]` is closed under the update, so the ordering band is bounded by the update itself and the saturation is deleted rather than kept beside it; every update shrinks the old value by `(1 - |b|/MAX)`, so ageing is by construction and a periodic halving on top would age twice; and an unexpected cutoff moves an entry by the whole bonus where an expected one moves it by nothing. The malus span is built at the call site and appended to *after* the cutoff test, so the move that cut off is structurally absent from it -- Lynx shipped the inverse off-by-one and removing it measured +12.89 on its own -- and it mirrors the bonus gate exactly, `!is_capture` and nothing else. Its other published bug, charging the malus to moves whose `make_move` failed, cannot occur here: `generate_moves()` emits legal moves only. The band is a CLAUDE.md one-way door and the malus is what made its floor real, so `tests/test_evaluation.cpp` now pins both edges of the closed interval against the countermove band above and against the emptiness below, and `tests/test_search.cpp` drives an entry to each asymptote through the update rather than assigning it there. The three seeded bonus/malus coefficients are shipped equal and split only as tuner axes for S127; the published split (Weiss +5.78 LTC, Lynx `x^2+x+c`) is not claimed here. Play-altering by construction, so INV-6 is not available: `search_bench` at depth 13 reads 944870 / 5202441 / 533229 against `6e0afa0`'s 863774 / 7248224 / 529142, **+9.4 % / -28.2 % / +0.8 %, -22.7 % in total**, best move unchanged at all three, and node throughput down about 2 to 3 %. **H1 accepted** against `elo0=0 elo1=5` in 6412 games and 2 h 44 m against `6e0afa0`, `LLR 2.95`, `Elo 10.73 +/- 6.70`, `nElo 13.63 +/- 8.50`, `LOS 99.92 %`, 51.54 %, 0 time forfeits in 6413 -- so the mechanism gains **5 nElo** or more -- **3.94 logistic Elo** at this run's own pair, `nElo 13.63` against `Elo 10.73`, ratio 1.27 -- which is the pre-registered claim, and the magnitude is not established because the early stop biases the point estimate upward (DEC-063). **The published figures did not transfer and that is worth the sentence:** Weiss measured this at +37.49 +- 12.19 over 1228 games and Lynx at +28.0 +- 10.3, and neither interval overlaps the +10.73 +- 6.70 measured here over 6412. The direction transferred, the magnitude did not -- DEC-019 in the form that is easy to miss, because the change is a real gain and the number is still wrong. **History is still zeroed on every `go`, and since 2026-08-22 that is measured rather than inherited.** Carrying it through a game was S093 verdict 2, the second half of the same published mechanism and the thing every engine surveyed does: Lynx PR #637 measured +12.5 +/- 6.6 over 6419 games at LOS 100 % for exactly it, and PR #457 measured every alternative to keeping worse. Built here in full -- the table hoisted into a `quiet_history_t` the UCI layer owned, cleared on `ucinewgame` and on a root that does not descend from the last one searched -- and **H0 accepted in 6 h 35 m over 15398 games against `40f5b56`: `Elo -1.65 +/- 4.22`, `nElo -2.14 +/- 5.49`, `LOS 22.22 %`, `LLR -2.96`, 49.76 %, 0 forfeits in 15399.** A well-measured null and not an ambiguous one: the interval excludes the +5 the bounds were set to find and a loss of 6 or more alike. Reverted in full, DEC-101, and the reason it is reverted rather than kept as a zero is that it is the second transfer failure in one step -- verdict 1 measured a third of its prior and this measured the wrong sign -- and that the hoist demonstrably cost a silent `nullptr` dereference in `tools/datagen.cpp` for it. The design is not lost: `adocs/plan_done/S093_history_malus_and_ageing.md` keeps the descendancy rule, the three-stage red-first evidence and both verdicts, so reviving it is a re-measurement and not a rebuild. `adocs/data/S093_sprt_v1.sh` is the run and its three readings were pre-registered in the script header before the first game. **Eligibility for all three ordering tables is one predicate since 2026-08-20, S107: a non-capture that caused a cutoff, checks included** -- the countermove slot alone carries a second condition that was always there and is not an eligibility rule, `prev_move != 0`, since the root and the child of a null move have no previous move to index by. The gate also carried `!is_check_move`, so a quiet move that gives check entered no killer slot, no history cell and no countermove slot -- the one class of quiet this engine's own late move reduction refuses to reduce on the grounds that the line is forcing was the class its ordering memory refused to remember, and no comment or decision argued for it. **That refusal is asserted directly since 2026-09-09, S191**, by `a quiet move that gives check is not reduced`, beside `a capture is not reduced` and `a reduced move that beats alpha is searched again`; each finds its move in the node's own recorded move list, asserts that the reduction table would have returned a positive reduction at that depth and move number, and reads the reduction the move was actually searched with. Nothing in the published record does either: CPW's Killer, History and Countermove pages all gate on a non-capture at a cutoff and none carries a check condition. `is_check_move` now has exactly one consumer, the late move reduction guard, which is what S020 has to preserve. **H1 accepted** against `elo0=-5 elo1=0` in 3812 games and 1 h 37 m 52 s, `LLR 2.95`, `Elo 12.67 +/- 8.65`, `nElo 16.18 +/- 11.03`, `LOS 99.80 %`, 51.82 %, 0 time forfeits in 3813 -- so a regression of **5 nElo** or more is excluded -- **3.92 logistic Elo** at this run's own pair, `nElo 16.18` against `Elo 12.67`, ratio 1.28 -- and the sign is positive, while the magnitude is not established, the early stop biasing the point estimate upward (DEC-063, and S068 is the case where a pooled estimate fell from +12.18 to +5.02 under that correction). Play-altering by construction and measured so: `search_bench` at depth 11 reads 558693 / 2402718 / 325059 against `ec4d1dd`'s 563497 / 2420695 / 287100, -0.85 % / -0.74 % / **+13.2 %**, best move unchanged at all three. Eligibility says which moves may enter the tables. **The two killer slots routinely hold the same move, and since 2026-08-21, S149, that is a measured choice rather than an oversight** -- the store shifts slot 0 into slot 1 unguarded, so a quiet that fails high twice at one ply copies slot 0 onto itself. Killers survive every iteration of one `go`, so the repeat is the common case and not an edge: **351422 of 532133 stores, 66.0 %**, leaving both slots equal on **5115505 of 11531069 negamax nodes, 44.4 %**, over 11 positions at depths 12 to 22 and about 19 M nodes. `score_move` tests slot 0 first, so on those nodes no distinct move reaches the `ORDER_KILLER_1` band at all and the second refutation falls to the countermove band or into history. **CPW's *Killer Heuristic* replacement rule says the slots ought to hold different moves; implemented here it measured negative and was rejected.** The guard is two lines and it removed the duplication completely -- the same instrumentation reads **0 of 11146351 nodes** -- for negamax nodes -3.34 % and total nodes -2.87 % over the same 11 positions. It then lost: **H0 accepted** against `elo0=-5 elo1=5` in 2522 games and 1 h 05 m against `ac4c588`, `LLR -2.97`, `Elo -11.02 +/- 10.53`, `nElo -14.21 +/- 13.56`, `LOS 2.00 %`, 48.41 %, 0 time forfeits in 2524 -- so the published rule costs about 11 Elo on this search and DEC-019 has a fourth entry (`adocs/data/S149_sprt.sh` is the run and its bounds were pre-registered with all three readings). **The hypothesis for why was tested in S159 on 2026-09-09 and it is refuted, by a census rather than by a match.** The reading was that the unguarded shift discards whatever slot 1 held every time a quiet repeats, so it is also an ageing mechanism, and that the guard's cost was the stale killer it then preserved for the whole of one `go`. Counted over 18166063 nodes on 11 recorded positions (`adocs/data/S159_census_positions.txt`), on HEAD and on HEAD with the guard re-applied to an instrumented copy: **the stale share of distinct second-killer offers is 1.96 % against 1.91 %, flat.** The guard did not preserve proportionally staler killers. What it roughly doubled is how often a distinct second killer is offered at all -- **45.4 % of nodes against 88.8 %** -- and the stale count rose only with the offer count. So the 11 Elo attaches to offering the second killer twice as often and not to its age. On HEAD the unguarded shift already *is* the ageing mechanism, discarding slot 1 on **72.0 % of stores** (160423 of 222815, the duplication above re-counted on the new set at 44.0 % of nodes), which leaves a per-iteration clear **0.89 % of nodes** to act on: S159 built one, tested it, and reverted it unrun rather than spend a night on it. DEC-160. The table's lifetime therefore stays **one `go`**, and what the census leaves open is presence rather than age, with no step created for it. Found by 2026-08-21_adversarial-F01, whose second half stands regardless of the verdict: the test written for the slot counted slots that were **non-zero**, which a slot 0 copied onto itself satisfies. It counts **duplicated** slots now, asserting the behaviour that shipped and carrying the number that decided it, so an agent who re-guards the store goes red and finds the measurement instead of repeating the night. |

Both absent rows hold strength. **The evaluation row holds more of it**, which
is measured rather than assumed — see below and DEC-033. The machinery row is
what the audit of the search found while measuring that and has no steps yet.

### Where the centipawns actually go

Measured, not assumed. 13522 moves by chesso over 210 games against sgambetto at
10+0.2, every position scored by Stockfish `dev-20260803-762dd1da` at 3000000
nodes. S018, DEC-032. Phase is the engine's own `game_phase()`, so it names the
quantity the tapered evaluation tapers on.

| phase | moves | cp/move | share of 407740 cp | own score minus reference, mean |
|---|---|---|---|---|
| opening 22-24 | 1934 | 39.9 | 18.9 % | +39.2 |
| early middlegame 14-21 | 3323 | **44.1** | **36.0 %** | +77.4 |
| late middlegame 7-13 | 3493 | 28.4 | 24.3 % | **+100.2** |
| endgame 1-6 | 4570 | 18.3 | 20.5 % | +41.8 |
| pawn endgame 0 | 202 | 6.8 | 0.3 % | +29.5 |

Half the loss sits in moves costing 100 to 400 cp. Blunders above 400 cp are
0.5 % of moves and 9.3 % of the loss; moves under 25 cp are 73 % of moves and
7.7 % of the loss.

Two things followed. **The early middlegame is where the centipawns go**, not
the endgame, which is the cheapest phase per move outside pawn endgames. **The
evaluation is optimistic in every phase**, worst in the late middlegame. The
ranking is stable after removing mate-touching moves and after removing clamped
reference scores. It has been measured against one opponent only, and DEC-019
is the reason that matters.

#### The same profile after the constants were fitted

Added 2026-08-11 with DEC-035. S028 replaced every constant in the evaluation
and was worth +188.74 Elo, so the table above describes an engine that no longer
exists. Re-run identically -- same opponent, time control, adjudication,
reference and 3000000-node limit -- over 98 games and 5582 moves. Evidence in
`adocs/data/S028_raw.tsv`.

| phase | moves | cp/move | share of 154039 cp | own score minus reference, mean | median |
|---|---|---|---|---|---|
| opening 22-24 | 1098 | 31.6 | 22.5 % | -1.5 | 6 |
| early middlegame 14-21 | 1697 | **35.2** | **38.8 %** | -24.3 | 0 |
| late middlegame 7-13 | 1289 | 24.8 | 20.8 % | -40.3 | -4 |
| endgame 1-6 | 1448 | 18.6 | 17.5 % | -3.5 | -1 |
| pawn endgame 0 | 50 | 13.2 | 0.4 % | **+204.3** | 227 |

**The ranking is unchanged and the optimism is gone.** Per-move cost fell in
every phase except the endgame, which is flat at 18.6 against 18.3: the tuning
bought most where most of the loss already was, and moved the endgame least.
The bias reversed sign in four phases of five, but the medians say that is a
tail effect rather than a uniform shift. The exception is the pawn endgame,
which is the one place the old warning survives and the one place it got worse
-- on 22 moves, which decides nothing by itself.

### Search error or evaluation error

Added 2026-08-10 with DEC-033. The profile above says how much was given away
and where; it does not say why. 160 moves that cost 100 cp or more while the
game was still undecided were re-asked of chesso at 4000000 nodes, about its
budget per move at 10+0.2, and at 64000000 nodes, and both answers were costed
by the same reference. `tools/depth_vs_eval.py`, evidence in
`adocs/data/DEC033_depth_vs_eval.tsv`.

| | cp/move |
|---|---|
| as played in the game | 204.7 |
| at 4000000 nodes | 170.1 |
| at 64000000 nodes | 129.1 |

Sixteen times the search removes **24.1 %** of the error, 10.3 cp per doubling,
and **95 of the 160 moves are unchanged**. Where the move does change, cost
falls from 186.0 to 84.9. Quiet moves carry 82.8 % of all loss in the profile
and 1031 of its 1235 errors of 100 cp or more.

**Chesso is evaluation-limited, not depth-limited, on the errors that decide
games.** That is what put S028 next and reordered everything after it. The
figure bounds the search block too: about 10 cp per effective doubling is what
those steps are playing for.

Re-run on the fitted evaluation, 2026-08-11, DEC-035, same criteria and sample
size, evidence in `adocs/data/S028_depth_vs_eval.tsv`: as played 182.1, at 4M
139.7, at 64M 98.0. Sixteen times the search now removes **29.8 %** and **78 of
160 moves are unchanged**. The balance shifted toward the search and did not
turn over -- seventy per cent of the error still survives a sixteen-fold search
-- and the price is the same, **10.4 cp per effective doubling** against 10.3.
The order stands.

## Non-goals

- **Nothing is copied.** No source from another engine, no tables from another
  engine, no NNUE training data derived from another engine's evaluation or
  search. Ideas and published articles are used freely; that is the plan.
  Running another engine's binary as a tool creates no derivative work and is
  encouraged. DEC-016. Inspiration from another open-source engine is taken
  only where its licence consents, adapted and never copy-pasted. DEC-104.
  Another engine's constants are never seeds, and republication does not
  change their origin — a tuned table on the wiki is still an engine's
  table. DEC-084, DEC-105.
- **The agent does not run the NNUE network training.** It builds the trainer,
  prepares the data and states what the run should be; the owner executes that
  one run. Fits, measurements and evaluation tuning are the agent's to run.
  DEC-015 as amended by DEC-041. (2026-08-13: narrowed from "training or table
  tuning" — DEC-041 superseded DEC-015 for evaluation tuning and every kind of
  measurement, and S028's fit was agent-run.)
- **Published Elo figures are not targets.** They have failed to transfer three
  times here. They decide what to try, never what to conclude. DEC-019.
- **Phase-two experiments are not started early.** An idea measured against a
  weak engine produces a number that does not transfer. DEC-014.
- **`README.md` is not an agent-writable file.** DEC-017.
- **`master` and `bitboard` are lineage, not maintained here.** DEC-013.

## Open items

- The S013 LMR SPRT was killed at 96 % LLR, +129.2 +/- 33.8 over 183 games. It
  was never formally concluded.
- Measurement capacity is the binding constraint on the whole plan. The
  harness runs the surveyed engines' regime since 2026-08-20 (S105, DEC-083,
  DEC-088): `tc=8+0.08`, `Hash=16`, all 12 threads of the DEC-049 machine, and
  the book `books/noob_3moves.epd`, balanced, since 2026-09-12 (S219, DEC-189)
  -- the unbalanced `UHO_Lichess_4852_v1.epd` before that, and every verdict
  taken until then stays attributed to it. **Calibrated at 38.7 games a minute
  against the old regime's 23.1, measured over two A/A runs of 1000 games each
  in the same hour** -- so **x1.67, not the x3 DEC-083 priced**. It decomposes
  as x1.41 from the control (0.2579 to 0.1831 seconds a ply) and x1.20 from
  shorter games. **The unbalanced book buys the game length and nothing else**:
  the pair score variance is unchanged within its error bar (0.2343 +/- 0.0148
  against 0.2395 +/- 0.0152, ratio 1.022) while 1:1 pairs rose 41.6 % to 46.8 %
  and pairs decided by the opening 13.4 % to 19.8 %. **Pohl's >= 45 % draw
  floor is unreachable at this strength** and was already breached before the
  change: chesso self-plays the *balanced* book at 40.3 % draws where Pohl
  measured 91.6 % between engines 600 points stronger. The book was kept on
  the x1.20 and on DEC-083 until 2026-09-12; its stated reason did not hold
  here.
  **Re-decided by measurement, DEC-182 and DEC-189:** S219 compared four CC0
  books by fishtest's method re-sized for power -- one binary against itself
  at one doubling of time, 3000 games per book in two counterbalanced passes,
  pre-registered in `adocs/data/S219_book_compare.sh` -- on
  M = nElo^2 x games per hour, and `noob_3moves.epd` won outright: M
  154101610 +/- 8564337 against the incumbent's 123838572 +/- 7907059, hours
  per verdict 0.80 +/- 0.07 of the old book's. `adocs/data/S219_book_compare.md`
  is the reading. **The DEC-143 A/A on it, 2026-09-12** (1000 games, 0
  forfeits, governor `powersave`; `adocs/data/S219_aa_calibration.md`): **2110
  games an hour**, draws 35.3 %, plies a game 114, pair score variance
  **0.2905 +/- 0.0184** against S198's 0.2430 +/- 0.0154 -- outside the old
  band, as a book change is expected to be. Variance over throughput alone
  would price a verdict at 1.29 times S198's; combined with the comparison's
  measured signal (the balanced book turns the same strength difference into
  1.13 times the score) a verdict on `nElo` bounds costs **0.97** of what it
  did if that advantage holds near zero difference, where SPRTs run, and
  **1.29** if it vanishes there -- **a bracket, not a tie: DEC-191** corrects
  DEC-190's reading after the fast check showed the slope was measured only
  at the doubling. The book stays provisionally on the owner's leaning and
  **S220** measures the trend at a quarter handicap to close the bracket.
  **The band for the next A/A on this book is this run's**; budget from 2110
  games an hour until a run under `performance` re-measures it.
  `adocs/data/S105_calibration*` is the evidence. **0 time forfeits in 1000
  games at the faster control**, checked from the PGN before anything else was
  read -- both `fastchess.log` files were 0 bytes, the WARN-only default again.
  (2026-08-13: rewritten for the DEC-049 move -- the old text priced an hour on
  three Apple cores with `opendirectoryd` overhead and called for an x86-64
  box, which S032 and S029 now have.)
  **Re-calibrated on the workstation 2026-09-08 under DEC-143** -- the rule
  that a fixed-rounds A/A follows every harness change -- after the machine
  move, the opening seed and the two new PGN fields. One run of 1000 games at
  the same regime: **2277 games an hour, 37.9 a minute**, pair score variance
  **0.2430 +/- 0.0154** against S105's 0.2395 +/- 0.0152, `z = +0.16`, inside
  the band, and **0 time forfeits on either side**. So what a verdict costs has
  not moved; the throughput difference from 38.7 is game length and not machine
  speed (seconds a ply 0.1831 to 0.1791, plies a game 98.0 to 102.1). One nElo
  is 0.698 logistic Elo here, read off that run's own `Elo`/`nElo` pair.
  `adocs/data/S198_*` is the evidence.
- The experiment phase of DEC-014 has no steps and should not get any until the
  engine is strong enough for an experiment to mean something. Where it sits
  among DEC-384's three phases is the owner's and is asked; a transition
  between phases gets a decision entry when it happens.
- ~~The "absent, machinery" row above has no plan steps behind it.~~
  **Discharged 2026-08-18 by DEC-071** and re-ordered 2026-08-19 by DEC-081 to
  DEC-086. **Check extensions have no step and are not owed one**: S096 was
  retired outright by DEC-087 (a), because Ethereal removed check extensions for
  +4.1/+4.5 and Stormphrax removed them as a simplification, because the late
  move reduction here already refuses to reduce a checking move
  (`src/search.cpp:710`, `!is_in_check && !is_check_move`), and because S097
  covers the forcing-line concern. The id is not reused. Singular extensions are
  S097 (verdict 1, the extension, landed 2026-09-21 and measured zero, kept as
  verdict 2's carrier under DEC-227; verdict 2, the multicut, landed the same
  day for its own SPRT), the
  quiescence
  transposition probe and the static evaluation in the entry S094 (done),
  history malus, gravity and butterfly indexing S093, correction history S099,
  S110 and S111; SEE pruning of captures in the main search is S091, internal
  iterative reduction S095 and reduction refinement S098. Time management is
  S089 (done). **Late move pruning, futility, history pruning and quiet SEE
  pruning are one step, S109**, because the parts are inert apart — DEC-082;
  S109 landed 2026-09-13 with the gives-check exemption on all four (DEC-205)
  and its SPRT decides it. **The `improving` flag has no step of its own**: it
  needs a static evaluation at every node, which the main search did not
  compute, so S092 was retired into S108, which supplies it; S109's late move
  count is its first consumer. DEC-081 is the reordering: the search block now
  leads the evaluation block.

- **The lazy-evaluation clamp is the ceiling on how much the evaluation is
  allowed to say, and no step addressed that until 2026-08-19.**
  `evaluate_expensive()` clamps mobility, S101's threats **and** king safety to `+/-LAZY_EVAL_MARGIN`, 300 centipawns for the sum since S126 (275 from S122, 184 from S085), and `evaluate()`
  is `evaluate_cheap() + evaluate_expensive()` — so the clamp binds the real
  score, not only the shortcut's. A king-safety term strong enough to price a
  mating attack cannot exist under it. Measured 2026-08-19, `go movetime 2000`
  from the start position on the tune build: `LazyEvalMargin` at 0, 150 and 2000
  gives **6.55, 5.46 and 4.82 Mnps**, so paying the full evaluation everywhere
  costs 11.7 %. Re-measured 2026-10-06 by S120 over 300 positions at depth 11
  with the clamp kept: **5.0 % nps**, for a tree 7.5 % smaller and 2.6 % less
  wall time (`adocs/data/S120_measurements.txt`). S120's cache of the score
  behind the shortcut answered 0.1 to 0.4 % of calls and was retired
  (DEC-257). S039 measured retiring the shortcut and the clamp together under one
  non-regression verdict (DEC-258) and read H0 (record `ca578de`, revert
  `74d0adf`): nElo -16.46 +/- 9.52 at `{-5, 0}`, so both are kept. S122, the
  rebuild that needed the retirement, took the owner's amendment (DEC-324):
  the shortcut and the clamp stay, and S122 re-sizes `LAZY_EVAL_MARGIN` from
  its own fitted spread. S121's table binds the clamp on 0.355 % of S083's
  corpus rows, mobility p99 107 and maximum 229 (DEC-326 (9)). S122 re-sized
  `LAZY_EVAL_MARGIN` from its own fitted spread to 275 (DEC-344 (4)): fitted at
  184, the smallest multiple of 25 passing the 0.5 % rows / 10 % gradient-mass
  bars, refit there and passed at 0.138 % bound; at DEC-353's candidate the
  clamp binds on 0.153 % of S122's corpus against DEC-333 (6)'s 1.0 %.
  S126's refit re-decided it as the fixed point of its own margin, 275 -> 300
  (DEC-371 (6), `adocs/data/S126_goldens.txt` section 3).

- **Parallel search is not phase one, DEC-175** ("phase two" there is DEC-014's
  experiment phase, numbered before DEC-384 made phase two the network; where
  parallel search sits among the three is the owner's and is asked). Phase
  one's arena is the CCRL
  Blitz 1CPU list (DEC-089) and `Threads` is honestly `max 1`; no step, reserve
  entry or decision named SMP until 2026-09-10_adversarial-F15 asked. The form,
  when its phase opens, is Lazy SMP adapted from the literature, and the one
  constraint that binds now is that every table added to the search states
  whether it is per-thread or shared at its declaration.
