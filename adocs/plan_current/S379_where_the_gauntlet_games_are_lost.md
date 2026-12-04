id:         S379
goal:       where the gauntlet's games are lost, every chess statement from Stockfish or the tablebase: in a sample of the games S152's engine lost, and drew from a position the oracle calls won, the move where the game slipped away is found by rules fixed first, counted in categories fixed before any game is opened, and each class is sent to phase one, phase three or noise with its evidence; nothing is fixed
accepts:    (1) the method below, with the coordinator's rulings on the choices at the end, is committed before any
            script of this step reads a game of a frame; the reading prints that commit's sha at its head; (2) a
            census script under `adocs/data/` reads a whole frame with no engine, has a self-test on planted games,
            and reproduces S152's records before it prints anything new: 6012 games a frame and 668 a pairing,
            terminations 5053 adjudication and 959 normal at 10+0.2 and 5012, 999 and one time forfeit at 30+0.6,
            each anchor's score as `S152_gauntlet_reading.txt` and `S152_second_reading.txt` print it, Stash v30.0
            101/193/374 at 10+0.2, and 1281 and 1390 draws; its reconstructed clock puts Puffin 5.0's one loss on
            time below zero and no chesso clock below zero; (3) the oracle driver refuses as `tools/analyse_game.py`
            `EngineError` does (a position answered with no score line, or with bound lines only, exits non-zero
            naming game and ply), red first against stub engines in `tests/test_analyse_game.py`'s form; every
            sampled game is replayed by `build/tools/pgn_to_positions` and by python-chess, and a game whose two
            FEN sequences differ is refused and counted; (4) a calibration of at least 60 positions from frame A,
            at the run's node limit and worker count, is timed on this machine before the first oracle stage, and
            every stage is re-priced from it and split by the rule in "Cost" before it is launched; every run is
            detached with a terminal marker and a self-terminating watcher, and none runs while a rated match
            plays; (5) the classification is printed by a script from the raw records alone, with no engine, and
            shows the flag matrix, the stratum weights, Wilson 95 % intervals on Kish's effective n, Newcombe's
            intervals for each loss-against-control difference (U2) and the share in "other"; (6) the
            reading under `adocs/data/` answers WHEN, HOW and AGAINST WHOM per frame, and gives every class a
            destination by rule (g): each phase-one candidate with its minimized reproducing position, the UCI
            commands, chesso's answers at `0178dd8` and at HEAD, its rate over ten fresh runs and the statement of
            `adocs/specs.md` or the INV it breaks; each phase-three item by name for the close-out's triage; each
            noise class with its reason; (7) nothing changes in `src/`, `rating.sh`, `fastchess.sh`,
            `references.tsv` or the book; raw records stay under `.tuning/s379/` and are archived per DEC-235;
            every file added under `adocs/data/` is under 20 MB; the fast suite is green in both builds if
            `tests/` changed
touches:    adocs/data/ (S379_census.py, S379_oracle.py, S379_classify.py, S379_calibration.txt, S379_events.tsv, S379_reading.txt), adocs/data/README.md (their rows), tests/ (the driver's stub-engine test) and tests/CMakeLists.txt (its registration), DEV_MANUAL.md (checked; a paragraph only if the scripts are meant for reuse), `.tuning/s379/` (raw records, untracked); tools/error_profile.py (its `Engine`, ruling 1: option A)
excludes:   fixing anything found (each phase-one candidate becomes a later step with its failing test; BUGS as
            DEC-171 scopes it decides the order); new games of any kind; tuning, fitting or training on any figure
            or position of this study, now or later (DEC-016); any conclusion about a position from the engine's
            own score alone; any chess statement not taken from the oracle or the tablebase (DEC-023); an Elo
            figure for any class (DEC-019); re-scoring a game or re-reading a verdict of S152 or S375; why the
            anchors disagree, which is S380's
decisions:  DEC-016, DEC-019, DEC-023, DEC-030, DEC-031, DEC-033, DEC-155, DEC-171, DEC-235, DEC-265, DEC-384, DEC-387
closes:     <!-- none: the owner's request of 2026-12-02, "a tool-driven study of where the gauntlet's games are lost", not an audit -->
blocks:
paused_by:
author:     Opus 5.5 subagent, briefed by the coordinator (DEC-185), 2026-12-03
done:

## Why

The owner asked for three investigations after the claim's reading on 2026-12-02, and answered YES to each
(`status.md`, the 21:05 entry). This is the second: "a tool-driven study of where the gauntlet's games are lost".
DEC-384 closes phase one in a reasonable manner: every open point is finished now or moved to phase three by name. A
study of the losses is how the close-out learns which weaknesses are defects, fixed in phase one under BUGS as
DEC-171 scopes it, and which are strength, carried to phase three and re-evaluated on the network engine. This step
decides neither. It classes each pattern with its evidence and hands the classes on.

**The games exist.** S152's two runs played `0178dd8` against nine anchors, 6012 games at 10+0.2 and 6012 at
30+0.6. Every move carries the mover's own score, depth and time used (`{-0.75/12 0.173s}`); book moves are marked
`{book}`, 16 plies of `8moves_v3.pgn`; the headers carry the result, the termination, `PlyCount`, `ECO` and
`Opening`. Counted at drafting with `grep -c`, nothing parsed: 1281 draws at 10+0.2 and 1390 at 30+0.6. With
chesso's 71.6 % in each run's final table that leaves about 1066 and 1012 losses. 5053 and 5012 games ended by
adjudication (the review). S375 adds games of the same kind against up to ten new anchors near 3000.

**The last such study is old.** S018 (2026-08-10) profiled 210 games against sgambetto under loose adjudication on
the MacBook: the early middlegame cost most per move and the evaluation was biased upward in every phase (DEC-032);
DEC-033 then split errors into search and evaluation. Every block of the plan has changed the engine since. Nothing
measured on the engine as it stands says where its losses come from.

**The rule it is built around.** `CLAUDE.md`, "Chess judgement is not yours to make", and DEC-023. Whether a
position is won, whether a move lost it, whether an ending is won: each comes from Stockfish at a node limit
(DEC-030) or from the Syzygy tables. The engine's own score is data and is quoted, never a premise. Reading a game
finds the move one was already looking for, so the categories are fixed here, before any game is opened, and a
script assigns them.

## Method, fixed before any game is opened

Drafted 2026-12-03 from 09:10 CET by an agent briefed by the coordinator. Nothing in a frame was parsed; the counts
above came from `grep -c` over the header lines. Nothing below changes after the first game is read, except by rule
(f), which is itself fixed here. The coordinator's rulings on the six choices were recorded on 2026-12-03 at 13:07
CET, and its twelve rulings on the method's own text (W1 to W4, U1 to U8) at 13:11 CET, all before any game of a
frame was opened. Both stand at the end of this file; the text below is the method as ruled, corrected in place
where it was wrong, and names the ruling where it depends on one.

### (a) The frames and the sample

- **Frame A**: `.tuning/s152_gauntlet_20261202_133616/games.pgn`, 10+0.2. **Frame B**:
  `.tuning/s152_second_20261202_175610/games.pgn`, 30+0.6. Both are read only; nothing is written under
  `.tuning/s152_*`. Frame A is read first and frame B after it, by the same rules (ruling 3). **Frame C** (ruling
  4, U4): S375's extension games at 10+0.2, once S375's extension is read: its losses by the rule below (30 an
  anchor, 15 a colour) and its own control of 60 wins stratified by anchor; no draws. It is read beside A, never
  pooled with it for a rate and never read against A's control.
- The census (b) reads every game of a frame. The oracle reads a sample, drawn with `random.Random(379 + k)` for
  frame k = 0, 1, 2, each stratum's games listed in PGN order. A stratified allocation in proportion is rounded by
  largest remainder (U8):
  - **Losses.** Per anchor, up to 30 of chesso's losses, 15 with each colour; a colour with fewer gives all it has
    and the other fills to 30. The pair results in each run's final table bound the far anchors' losses (for
    Blunder 7.1.0, at most 10 at 10+0.2 and 3 at 30+0.6), so a frame gives at most 243 at 10+0.2 and 223 at
    30+0.6. Priced at 250.
  - **Draws from a won position.** A draw is screened in when, at three consecutive moves of one engine after the
    book, chesso's own score is +150 or more or the anchor's own score is -150 or less. The screen only chooses
    which draws the oracle sees; it concludes nothing. Up to 120 screened-in draws a frame, stratified by anchor in
    proportion. **An audit** of 40 screened-out draws a frame, drawn the same way and scored in full, measures what
    the screen misses; the reading prints that rate with its interval. An audit draw in which the oracle finds a
    P_w is classed by the same rules and printed beside the screened-in draws' rates, never pooled with them, and
    takes no destination in (g): the audit exists to measure what the screen missed, and its classes are shown for
    comparison only, which the reading says (N7). The reading prints the miss rate times the frame's whole
    screened-out population as its estimate of the won draws the screen left, with its interval (U5); an anchor whose
    screened-out draws drew no audit game is named, and the reading says the sampled anchors' rate is extended to it
    (RP2).
  - **Control.** 60 of chesso's wins a frame, stratified by anchor in proportion. The predicates of (e) are
    computed over these games too, so that a pattern common to every game is not read as a cause of losses.
- Rates over a frame are weighted by each stratum's population over its sample; the weights are printed. Each rate
  is printed with its Wilson 95 % interval on Kish's effective n, (sum w)^2 / sum w^2 (U2).
- **A game the two replays refuse** ((c)) is dropped from the sample and never replaced; its cell is weighted by
  its population over the games actually scored, and a cell left with none is named. The reading names each
  refused game (anchor, colour, round, the ply of the first difference and both FENs there) and says such games
  are not a random subset of their cell; each goes to the coordinator as evidence for S348. If the refusals pass
  5 % of a frame's sampled games, the stage ends FAILED and comes to the coordinator: that is a convention
  difference between the two replays, not S348 (RP1).
- A sampled game is scored from the position before chesso's first move after the book to its last position, as
  `tools/error_profile.py` `analyse_game` does. Screened-in draws are scored whole, from the book exit, like every
  other sampled game, so that the draws-against-control comparison reads both sides over the same range; a draw's
  event is found over the whole scored range by (d)'s rule as written (N3).

### (b) The census, no engine

A script reads a whole frame and prints, per anchor and colour: wins, draws and losses; terminations; the kinds of
draw (adjudication, threefold repetition, fifty moves, stalemate, insufficient material); chesso's losses on time;
plies; each game's book line (its `{book}` moves); per book line and pairing, chesso's points from the two games of
the pair (0 to 2), and the count of book lines chesso lost with both colours, which (h) scores (U6); and whether
frames A and B drew the same book lines (neither run's `config.json` records a seed).

**The clock** is reconstructed: the clock a move starts on is the base time plus the increment of every own move
after the book up to and including this one, less the times the PGN records for the own moves before it; "the clock
before" a move, here and in (e), is that figure. The increment counts before the move because fastchess's own
overruns say so: on the three forfeits of the committed `S088_rated_c12_INVALID.pgn` (1118, 149 and 1309 ms) the
reconstruction comes out to the millisecond this way and one increment off the other way (checked 2026-12-03,
13:19 CET, before any game of a frame was opened; the census's self-test holds it). It is a reconstruction from
fastchess's printed times, and it is checked against the one known forfeit: Puffin 5.0's loss on time at 30+0.6 (an
overrun of 38 ms) must come out below zero at its last move, and no chesso clock may, since chesso lost no game on
time in either run.

**One trap, read and avoided.** fastchess's final table has a `Draw` column that is the share of pairs scored one
point each (the middle pentanomial bin), not of games drawn: Stash v30.0's row reads 23.7 % where 193 of its 668
games, 28.9 %, were draws. The census counts games.

### (c) The oracle

- **Stockfish**, `/usr/games/stockfish` (TOOLCHAIN.md names `Stockfish dev-20260810-5062aee5`; the run records the
  `id name` it answers), one thread, its default hash, `ucinewgame` before each game, **1000000 nodes a position**
  (ruling 2; DEC-030: median depth 21 when measured). Scores are clamped to +/-1000 as `tools/error_profile.py`
  `CLAMP_CP` does; a mate score counts as +/-1000. Stockfish is asked at every position, five pieces or fewer
  included, and its raw score (`cp` or `mate n`) stays in the record beside v (W4). The record keeps Stockfish's
  raw answer unclamped (`cp n` or `mate n`) beside the clamped value, and at five pieces or fewer the WDL, the DTZ,
  the halfmove counter and U3's flag beside the ruled value (RP6).
- **No history** (U7). Each position goes as `position fen <FEN>`, as `tools/error_profile.py` sends it, with no
  moves before it. So the oracle never sees a repetition, and it does see the halfmove counter the FEN carries.
- **The tablebase** for five pieces or fewer: the Syzygy 3-4-5 tables under `~/syzygy/`, probed through
  python-chess (TOOLCHAIN.md, "The tablebase, and the venv that reads it"). Its value replaces Stockfish's: a win
  +1000, a draw 0, a loss -1000; a cursed win or a blessed loss counts as a draw, because these games played under
  the fifty-move rule. **The counter in the FEN is read too (U3):** `probe_wdl` assumes a counter of zero, so a win
  or a loss counts only when the counter leaves room for it, by the rule python-chess's `probe_dtz` docstring gives
  (quoted in the script): with WDL +/-2, DTZ n and halfmove counter h, it stands when h + |n| <= 99, is a draw when
  h + |n| >= 101, and at h + |n| = 100, where the docstring's "can be off by one" leaves the result uncertain, takes
  the draw value and a flag in the record; the reading counts the flagged positions and the events they touch. A
  position of five pieces or fewer that keeps a castling right is in no table and takes Stockfish's value (U8).
- **A position with no legal move** is valued by the rules through python-chess: checkmate -1000 for the side to
  move, stalemate 0. It is never sent to the oracle, and the reading counts such positions (W3).
- **Confirmation** (W1): two positions of every event are asked again at **10000000 nodes**, each after its own
  `ucinewgame` (U8): for one error, the positions before and after m_d; for a slide, P_h and P_l (P_w and P_d for
  a draw). Class R's final position is asked again the same way (W2). A position the tablebase values is not asked
  again: its value is the table's (U8).
- **It refuses, never defaults.** The driver refuses as `tools/analyse_game.py` `EngineError` does: a position
  answered without one `info` line carrying both a score and a `pv`, or answered only with `lowerbound` or
  `upperbound` lines, stops the run naming the game and the ply. The one exception is the answer to a position
  with no legal move, a score with no pv beside `bestmove (none)`, which `Engine` accepts and this driver never
  asks for (W3). `tools/error_profile.py` `Engine` does not refuse today; ruling 1 fixes it inside this step, red
  first against stub engines on both sides of that line, before any oracle stage, and the reading says that S018's
  figures were taken with the old code.
- **Positions** are built by `build/tools/pgn_to_positions`, the engine's own parser (DEC-023's tool), and again by
  python-chess from the same SAN. A game whose two FEN sequences differ is refused and counted, as (a) says (RP1).
  S348 is open
  (`2026-12-01_adversarial-F01`, `-F03`: the SAN parser can apply a move other than the one the text names); this
  check is what makes the study independent of it, and both finding ids stand in this pre-registration (DEC-171).
- **Never a training or tuning input.** No position or score of this study enters a fit, a corpus or a network's
  data, in this step or later (DEC-016; COPYING). The raw files say so in their header.

### (d) The decisive move, by rule

v(p) is the oracle's value of a position from chesso's side, clamped, the tablebase first. The cost of a chesso
move is the oracle's value before it less the value after it, from chesso's side: `tools/error_profile.py`'s
convention, positive when chesso gave that much away.

**A loss:**

- **P_h**: the last chesso-to-move position with v >= -100. None after the book: the event is class B.
- **P_l**: the first chesso-to-move position after P_h with v <= -300. None: the oracle never calls the game lost,
  and the event is class H, or else U (e).
- **The window W** is chesso's moves from P_h up to P_l. **The decisive move m_d** is the move in W with the largest
  cost; of equal costs, the earliest (RP15). It is **one error** if its cost is 150 or more and at least half of
  v(P_h) - v(P_l); otherwise the loss is **a slide**.
- **Confirmed** (W1): one error whose cost at 10000000 nodes, the position before m_d against the position after
  it, is 100 or more; a slide whose P_h at 10000000 nodes is still -100 or more and whose P_l is still -300 or less.

**A draw from a won position**, mirrored: **P_w** the last chesso-to-move position with v >= +200 (none: the screen's
false positive, counted, no event); **P_d** the first chesso-to-move position after it with v <= +50, or the final
position if the game ended first; W, m_d, one error or slide, and confirmation as for a loss, with +200 and +50 in
place of -100 and -300. A draw whose final position still has v >= +200 has no decisive move in W; it is class H
or R, or else U (e), and the move it records is chesso's last move of the game (W2). When P_d is the final position
because the game ended before v fell to +50, the event carries a flag saying so, and its slide is confirmed when
P_w is still +200 or more and the final position still under +200 at 10000000 nodes (RP15).

**Recorded per event**: frame, anchor, colour, book line, `ECO`; the move number of m_d; its phase band
(`tools/error_profile.py` `PHASE_BANDS`, on the engine's own phase from the converter's fifth column); its material
class; v, chesso's own score and depth at P_h and at m_d; the anchor's own score at its reply; time used on m_d and the
reconstructed clock before it; chesso's median depth and median time per move in the game; the costs at 1000000 and
10000000 nodes; the tablebase WDL before and after m_d where it applies, with U3's flag; Stockfish's raw score
beside every tablebase value (W4); the termination.

**Material class** of the position before m_d, computed by python-chess from its FEN: **QQ** both sides have a queen;
**Q1** one side has one; **RR** no queen, both sides a rook; **R1** no queen, one side has rooks; **MM** no queen or
rook, minor pieces; **PP** kings and pawns only. A flag, **imbalanced**, when the two sides' pieces other than pawns
differ by type or count.

**Move-number bands**: 9 to 20, 21 to 40, 41 to 60, 61 to 80, over 80.

### (e) The categories, assigned by the script

Every predicate that holds is recorded (the flag matrix, printed whole). Each event takes one class, the first that
holds in this order:

1. **H, harness.** Chesso lost on time, played an illegal move, crashed or disconnected; or the result was
   adjudicated and the oracle at the final position disputes it (a loss with v >= -100; a draw with v >= +200).
   Any other termination that is neither normal nor adjudication on a sampled game is not H: the game is flagged,
   counted and printed by name, and a control win keeps its place in the control, flagged (RP11).
2. **B, from the book.** A loss with no P_h.
3. **R, repetition or fifty moves** (W2). A draw that ended by threefold repetition or the fifty-move rule whose
   final position has v >= +200 at 1000000 nodes and again at 10000000. If the second fails, the event is U. Its
   recorded move is chesso's last move of the game. Its v is the final position's own value without the game's
   history (U7): the oracle does not see the repetition that ended the game.
4. **U, not confirmed.** The decisive move or the slide is not confirmed at 10000000 nodes (W1), R's final position
   is not (W2), or a loss has no P_l and is not H (d; U8).
5. **T, time.** Chesso's reconstructed clock before m_d is under a tenth of the base time: 1.0 s at 10+0.2, 3.0 s
   at 30+0.6.
6. **K, tablebase.** The position before m_d has five pieces or fewer, and its tablebase value, under the fifty-move
   counter as (c) reads it (U3), is better for chesso than the value after m_d.
7. **M, mate inside the horizon** (W4). Stockfish's raw score gives chesso a mate in n at P_h or P_w with 2n - 1 at
   most chesso's reported depth at that move, and chesso's own score there is not a mate score. The tablebase holds
   no mate distance and does not enter M.
8. **S, unseen then seen.** One error; chesso's own score at m_d is 200 or more above v after m_d; and its own score
   falls by 150 or more within its next two moves.
9. **V, held over-estimate.** Chesso's own score is 150 or more above v before the move at four or more consecutive
   chesso moves ending at m_d (for a slide: anywhere in W), with |v| <= 300 before each, as the control's V reads it.
10. **L, slide.** A slide not in V.
11. **O, other.**

The flag matrix shows each event's full set of predicates, so the precedence hides nothing. **For the control** (U1),
the predicates T, K, M, S and V are computed as per-game indicators over the whole scored range of a game, the same
way in the sampled losses and in the control wins, so the two rates compare. A **costly** move is a chesso move of
cost 150 or more. A game holds:

- **T** when a costly move was made with chesso's reconstructed clock before it under a tenth of the base time;
- **K** when a chesso move from a position of five pieces or fewer leaves a tablebase value, read as (c) rules,
  worse for chesso than before it;
- **M** when at a chesso-to-move position Stockfish's raw score gives chesso a mate in n, 2n - 1 is at most chesso's
  reported depth at its move there, and chesso's own score there is not a mate score;
- **S** when at a costly move chesso's own score is 200 or more above v after it, and its own score falls by 150 or
  more within its next two moves;
- **V** when at four or more consecutive chesso moves chesso's own score is 150 or more above v before the move,
  with |v| <= 300 before each.

B and L have no control predicate (U1). The same five indicators are computed over the screened-in draws that have
an event and compared with the control wins by the same rule, as a separate comparison (RP15).

**Search or evaluation.** Every S, V and L event's decisive position, at most 200 a frame, is asked again of chesso at
4000000 and at 64000000 nodes and both answers are costed by the oracle, DEC-033's method as `tools/depth_vs_eval.py`
`probe` does it, each position after an answer valued as (c) and (d) value every position, the tablebase first, by
this step's own driver (RP8). Where a frame has more than 200 such events, 200 are drawn with
`random.Random(3790 + k)` in event order (U8). The share of cost the deeper search removes is printed per class. It
describes a phase-three item and changes no class.

### (f) The rule for adding a category

Frame A is classified first, with no addition, and that reading prints its classes, the counts before. Then, once,
the section "## Rule (f) additions" at the end of this file, after the rulings and outside the method text the method
commit covers (so the method commit never changes, N1), is committed in one of two forms, with the time read from
`date`: an addition, one `f-category:` line (a capital letter and a name) and one `f-predicate:` line (clauses
`field op value` over the events file's fields, joined by `and`; op one of `==`, `!=`, `<`, `<=`, `>`, `>=`; value a
number or a quoted string), or one line `f-none:` saying no category is added. That commit is the (f) commit, and
the section changes exactly once: the classifier walks the commits from the method commit to the (f) commit and
refuses if any commit before the (f) commit held a decision line (a line beginning `f-none:`, `f-category:` or
`f-predicate:`; the placeholder's wording may change), and refuses a HEAD or a working tree whose section differs
from the (f) commit's. An addition is allowed only when its predicate holds on 10 or more of frame A's events classed
O without it, audit events excluded, because they are never pooled with the others (U5) and the threshold is the
stricter for it. Every read that takes an addition counts it, frames B and C included, from frame A's own records as
classed without the addition (which must exist under the same method commit), prints the count and refuses fewer.
Before the one commit, a dry run on frame A alone reads the working tree's uncommitted section, prints the count the
real read would print by the same comparison, and writes nothing; the commit is made only on the count it printed. A
trial of an (f) decision on a side branch is forbidden, and the classifier refuses to rewrite a frame's events or
reading under an (f) commit other than the one that frame already names (review 4).
Frames B and C are never classified without the (f) commit: their readings are refused without it, and frame A's
final reading takes it too, so no event of B or C is classified before the (f) decision is committed and no
timestamp is trusted. The oracle's files depend on the method commit alone. An added class enters the precedence
directly above O and is applied to every event of every frame, not only to O; the counts before and after are both
printed. Its destination is fixed now, before the class exists: (ii), by count and interval with no control test,
which the reading says; (g)(i)'s clause for an event shown to break a statement of `adocs/specs.md` or an INV still
applies to its events one by one. Every classification output records the method commit and the (f) commit, and a
reading names both; the frames side by side need the same (f) commit in every frame. If O is still more than a
quarter of a frame's events, the reading says the categories do not describe those losses. Nothing is stretched to
fit (review 3).

### (g) Where each class goes

- **(i) A defect reachable in play (DEC-171)**, a candidate until it is reproduced. H events with a loss on time, an
  illegal move, a crash or a disconnect; R events where chesso's own score at its last move of the game was +100 or
  more, so its own search called the game won and it drew (W2); M events (the recurring hazard: pruning that hides
  a mate); and any event a finding shows breaking a statement of `adocs/specs.md` or an INV, named. A candidate
  carries: its minimized reproducing position (the shortest history from a FEN that still reproduces it), the UCI
  commands with the game's reconstructed clock and Hash 128, chesso's answers at `0178dd8` and at HEAD, the rate over
  ten runs in fresh processes, and the statement or INV it breaks. The coordinator files the step; that step writes
  the failing test and observes it red before any fix (TESTS). A candidate that does not reproduce is (iii), with its
  rate. Reproduction decides (i); M's control comparison is printed beside it and decides nothing here.
- **(ii) A strength item for phase three** (U2): classes S, V, K, and T without a forfeit, each only when Newcombe's
  hybrid score interval for the difference between its predicate's per-game rate in the sampled losses and in the
  control wins (each side's Wilson 95 % limits on its Kish effective n) has its lower end above zero; and classes B
  and L, which have no control predicate, by count and interval with no control test, which the reading says (U1); R
  events whose own score at chesso's last move is under +100, by count and interval with no control test, which the
  reading says (RP15); and a draw event of class S, V, K or T only when the draws-against-control comparison for its
  predicate has its lower end above zero (RP15); and a class added under (f), by count and interval with no control
  test, its destination fixed before it existed (review 3). Listed by name, with counts, intervals and the
  search-or-evaluation share, for the close-out's triage (DEC-384).
- **(iii) Noise**: U; H events that are adjudication disputes, whose rates per pairing go to S380 and beside S377's
  count and are not an engine item; any of S, V, K and T whose difference interval, losses or draws against the
  control, does not have its lower end above zero, the reading printing which side of zero the difference fell
  (U2, RP15); a candidate that does not reproduce.
- **No destination**: an audit event (N7, (a)).

The reading states the number of loss-against-control and draw-against-control comparisons made, per frame and in
all, and that no correction for multiplicity is applied (U2, RP15).

### (h) What the reading prints

Per frame, then the frames side by side:

- **WHEN**: decisive moves by move-number band, phase band and material class, weighted.
- **HOW**: one error against slide; the class counts; chesso's own score against v at P_h and at m_d; its depth
  against its median depth; time used and the clock; the anchor's own score at its reply.
- **AGAINST WHOM**: per anchor and colour, the census's results and pair results, and the class mix with Wilson
  intervals; book lines lost with both colours, with the oracle's v at their book exit (U6: one position a line,
  the book-exit FEN both games share, at 1000000 nodes inside the losses stage; the census prints the count first,
  and a count over 2000 stops for the coordinator before that stage's command line is fixed); results by `ECO`
  group (letter and first digit).
- **Counted beside**: the positions with no legal move, valued by the rules (W3); the tablebase positions U3
  flagged, and the events they touch.

Every chess statement in the reading names its source: Stockfish at a node count, the tablebase, or python-chess's
rules for a position with no legal move.

## Cost

**Agent days: 3 to 4.5.** The pre-registration's rulings and the census with its self-test, about 1; the driver,
its stub-engine test and the FEN cross-check, 0.5 to 1; the classifier and the reading, about 1; each phase-one
candidate's minimization, 0.25 to 0.5.

**Machine**, six workers, hours of wall time:

| stage | positions | low | middle | high |
|---|---|---|---|---|
| calibration, before anything else | 60 + 10 chesso re-asks | minutes | minutes | minutes |
| losses, one frame, 250 games | 26250 | 1.98 | 2.87 | 3.71 |
| draws, one frame, 120 screened-in and 40 audit draws, whole (N3) | 16800 | 1.27 | 1.84 | 2.38 |
| control wins, one frame, 60 games | 6300 | 0.48 | 0.69 | 0.89 |
| confirmation at 10000000 nodes, one frame, about 310 events, 2 positions each | 6200 at the 1000000 price | 0.47 | 0.68 | 0.88 |
| chesso asked again, one frame, at most 200 | 200 | 0.20 | 0.21 | 0.23 |
| **one frame** | | **4.40** | **6.29** | **8.09** |
| **frames A and B** | | **8.8** | **12.6** | **16.2** |
| book lines lost with both colours (U6), one frame, per 100 lines, inside the losses stage | 100 | 0.01 | 0.01 | 0.01 |
| frame C (U4), losses, per admitted anchor, 30 games | 3150 | 0.24 | 0.34 | 0.45 |
| frame C, losses, seven admitted anchors, 210 games | 22050 | 1.66 | 2.41 | 3.12 |
| frame C, control wins, 60 games | 6300 | 0.48 | 0.69 | 0.89 |
| frame C, confirmation at 10000000 nodes, at most 210 events, 2 positions each | 4200 at the 1000000 price | 0.32 | 0.46 | 0.60 |
| frame C, chesso asked again, at most 200 | 200 | 0.20 | 0.21 | 0.23 |
| **frame C, seven anchors** | | **2.66** | **3.77** | **4.84** |

**Where each figure comes from.** Seconds a position a worker at 1000000 nodes:

- **low 1.63**: DEC-030's mean over 20 positions, one process;
- **middle 2.36**: S018's run, 27124 positions in 8.8 h with six workers at 3000000 nodes, 7.01 s a position a
  worker, scaled to 1000000 nodes by DEC-030's 1.63 over 4.84;
- **high 3.06**: DEC-030's worst of the 20, 2.11 s, times S018's six-worker factor, 7.01 over 4.84, 1.448.

10000000 nodes is priced at ten times 1000000 (DEC-030's means grow with the nodes: 0.83, 1.63, 4.84 s at 0.5, 1
and 3 million). About 105 positions a game: the claim's PGN, counted with `grep -c` at drafting, has 2695 games under
100 plies, 2842 from 100 to 199 and 475 of 200 or more; band midpoints give a mean near 119 plies, less the 16 book
plies. That is an estimate and the census prints the exact figure per stratum. Chesso's re-ask: 4000000 plus
64000000 nodes at the 3.6 to 3.8 million nodes a second `DEV_MANUAL.md` records, plus two oracle calls, 22 to 25 s a
position.

**Every oracle figure above was measured on the MacBook**: DEC-030 and S018 predate the workstation (DEC-049). The
repository holds no figure for Stockfish on this machine. So the calibration runs first and its seconds a position
replace the three columns before any stage is launched.

**The splitting rule, fixed now.** A stage priced at four hours or more at the calibrated figure is split by anchor
into runs each under four hours, or scheduled for the night when there is better work for the day (DEC-155, the
coordinator's call). The sample is never cut to fit a slot.

**The census** is a pass over an 18 to 19 MB PGN in Python, seconds of CPU. It runs between runs, not while a rated
match plays.

## What this step may not conclude

- Nothing about a position, a move, an ending or an opening from an agent's reading. Every such statement quotes
  Stockfish at its node count or the tablebase.
- Nothing about a position from the engine's own score alone. That score is data, quoted beside the oracle's.
- No Elo for a class, and no class as the cause of the claim's distance to 3000 or of the anchors' disagreement
  (DEC-019; S380).
- A phase-one candidate is not a defect until it reproduces on chesso alone, outside the game. Nothing is fixed
  here.
- A count in losses alone says nothing. A class is read against the control wins.
- Nothing about whether an anchor plays well or badly. Its own scores are quoted, never assessed.
- No finding re-reads or qualifies S152's or S375's reading. Adjudication disputes are counted and handed on.
- No position or score of this study becomes a tuning, fitting or training input (DEC-016).

## The six choices, as the coordinator ruled them

Ruled by the coordinator on 2026-12-03 and recorded at 13:07 CET by this step's implementer, before any game of a
frame was opened. Each ruling stands first; the question as it was put follows it unchanged, so the record shows
what was chosen between.

| choice | ruled |
|---|---|
| 1. the oracle driver | **A**: `tools/error_profile.py` `Engine` fixed inside this step, red first |
| 2. the node limit | **1000000**; decisive positions confirmed at 10000000 |
| 3. the frames | **A, then B**, by the same rules |
| 4. frame C | **included at 10+0.2**, read beside A, never pooled with it, once S375's extension is read |
| 5. against S126's runs | **DEC-387's order kept**; this step takes the day slots S126 and S375 leave |
| 6. the census | **between runs**, never beside a rated match |

**1. The oracle driver. Ruled: A.** `tools/error_profile.py` `Engine` is fixed inside this step, red first against
stub engines in `tests/test_analyse_game.py`'s form: a position answered with no score line, or with bound lines
only, is refused naming the game and the ply. The reading says S018's figures were taken with the old code.
*Why it was asked:* `tools/error_profile.py` already does most of what (c) needs over a
whole PGN: it skips the book, reads the phase column, flushes per game, resumes, runs workers and limits by nodes.
But its `Engine` returns a score of 0 for a position answered with no score line, and it reads a `lowerbound` or
`upperbound` line as a value. Those are the two shapes S214 removed from `tools/analyse_game.py`
(`2026-09-10_adversarial-F28`). `tools/depth_vs_eval.py` imports the same `Engine`, and the study uses both.
*Options:*
- **A. Fix `tools/error_profile.py` `Engine` inside this step**, red first against stub engines in
  `tests/test_analyse_game.py` `stub`'s form. Changes one method and adds a test; about half an agent day. Risk:
  a tool other records were made with changes; S018's figures were taken with the old code, and the reading says so.
  Unmeasured: whether either shape ever fired in S018's run.
- **B. A separate filler step first**, the same fix, this step paused by it. The same cost plus a step's overhead;
  keeps this step's touches narrow.
- **C. A driver of this step's own under `adocs/data/`** with `tools/analyse_game.py`'s refusals, nothing in
  `tools/` changed. About the same cost; leaves the known shape in `tools/` for the next user, to be filed.

*Recommendation: A.* The study is the tool's next user, its first output must not rest on a default, and the fix
is one method that no open step touches.

**2. The node limit. Ruled: 1000000 nodes a position; the decisive positions are confirmed at 10000000, as (c)
and (d) say.** *Why:* it sets every oracle row of the cost table. *Options:* 1000000 (planned; median depth
21 when measured); 500000 (0.83 s mean, median depth 18; halves every oracle row); 3000000 (S018's; about triples
them). *Recommendation: 1000000,* because the sweep only has to find the window, and the decisive positions are
confirmed at 10000000.

**3. Which frames. Ruled: A, then B, by the same rules.** *Why:* the owner's bar is read at both controls; the
claim is frame A. *Options:* A then B, by the same rules (11.7 h at the middle figure, four or more day runs); A
only (5.8 h); A's losses stage only (2.9 h, one day run, no control and no draws, so no class can be called noise
by rule (g)). *Recommendation: A, then B,* because a class seen at one control only is a finding about that
control, and the definitions do not change between the two.

**4. Frame C. Ruled: included at 10+0.2, read beside A and never pooled with it, once S375's extension is read.**
*Why:* S375's new anchors sit near 3000, where the interval is decided. *Options:* sample their
losses at 10+0.2 by the same rule once S375 is read (about 0.34 h an admitted anchor at the middle figure), or leave
them out. *Recommendation: include them at 10+0.2,* read beside A and never pooled with it.

**5. Where the oracle stages sit against S126's runs. Ruled: DEC-387's order is kept; this step takes the day
slots S126 and S375 leave.** *Why:* DEC-387 gives S126's machine runs the first free slot
after S375's reading at 10+0.2. BUGS says a defect reachable in play, once found, is fixed before the next
play-altering change, and S126's verdict is one. *Options:* keep DEC-387's order and give this step the slots S126
leaves (no delay to S126; a defect found later means S126's verdict was taken on a tree that held it, recorded as
such); or put frame A's losses stage, under four hours at the high figure, in the first day slot after S375's last
run (S126 waits that slot; amends DEC-387's order, the owner's to know). *Recommendation: keep DEC-387's order*
unless the coordinator has a free day slot before S126's first run, because the losses stage alone cannot class
anything as noise and its finding would wait for the rest anyway.

**6. The census during a rated match. Ruled: between runs, never beside a rated match.** *Why:* it costs seconds
of CPU, under the census threshold of 120 CPU-s in any ten minutes. *Options:* run it between runs, or beside a
match. *Recommendation: between runs,* because the machine runs nothing else while a rated match plays, and nothing
waits on the census for hours.

## The method's text, as the coordinator ruled it

The implementer's first reading of the drafted method, before any game of a frame was opened, found four errors
(W1 to W4) and eight gaps (U1 to U8). The coordinator ruled on each on 2026-12-03, recorded at 13:11 CET. The method
was not yet committed, so the text above is corrected in place; these are the rulings and their reasons.

- **W1, accepted.** One error is confirmed on the positions before and after m_d at 10000000 nodes (cost there 100
  or more), a slide on P_h and P_l (P_w and P_d for a draw); two positions an event. *Because* the draft's P_h and
  the position after m_d confirm neither: m_d need not be W's first move, and a slide is a statement about P_h and
  P_l.
- **W2, accepted.** The precedence is H, B, R, U, T, K, M, S, V, L, O. R is a draw ended by threefold repetition or
  the fifty-move rule whose final position has v >= +200 at 1000000 nodes and again at 10000000, U if the second
  fails; its recorded move is chesso's last move, where (g)(i)'s "+100 or more" is read. *Because* such a draw has
  an empty or one-move window whose slide cannot be confirmed, so under the draft every R event fell into U first.
- **W3, accepted.** A position with no legal move is valued by the rules through python-chess (checkmate -1000 for
  the side to move, stalemate 0), never sent to the oracle, and counted by the reading; the fixed `Engine` accepts a
  score with no pv only beside `bestmove (none)` and refuses every other such answer, and its test covers both sides
  of that line. *Because* Stockfish answers such a position with a score and no pv (`tools/error_profile.py`'s
  comment, S018's first run), so the draft's refusal would have stopped the run at every game lost by mate.
- **W4, accepted.** M reads Stockfish's mate score only; Stockfish is asked at every position, the tablebase
  replaces v at five pieces or fewer, and Stockfish's raw score stays in the record beside it. *Because* Syzygy
  holds WDL and DTZ and no mate distance.
- **U1, accepted.** The control's five per-game indicators are (e)'s, over the whole scored range, a costly move
  being a chesso move of cost 150 or more; B and L have no control predicate and go to (ii) by count and interval
  with no control test, which the reading says. *Because* the draft named the indicators without defining them.
- **U2, ruled stricter than proposed.** Every rate carries its Wilson 95 % interval on Kish's effective n; a class
  goes to (ii) only when Newcombe's hybrid score interval for the difference, loss rate less control rate, has its
  lower end above zero, otherwise (iii) with the side of zero printed; the number of comparisons is stated, with no
  multiplicity correction. *Because* the control has 60 games and its own sampling error, so a point rate is not
  enough.
- **U3, accepted.** A tablebase win or loss counts only when the fifty-move counter leaves room for it, by the rule
  python-chess's `probe_dtz` docstring gives, quoted in the script; where that docstring leaves the result uncertain
  within DTZ's rounding, the position takes the draw value and a flag, and the reading counts both. *Because*
  `probe_wdl` assumes a zero counter while Stockfish reads the FEN's, and the method already counts cursed wins as
  draws for the same reason.
- **U4, ruled.** Frame C is its losses (30 an anchor, 15 a colour) and its own control of 60 wins stratified by
  anchor, no draws; read beside A, never pooled, never against A's control; re-priced in the cost table. *Because*
  (a) and the cost table disagreed, and without its own control no class of C could be sent anywhere by (g).
- **U5, accepted.** Audit draws are classed and printed beside the screened-in rates, never pooled; the reading
  prints the miss rate times the screened-out population, with its interval. *Because* each audit draw would carry
  a weight of 20 to 30 and swamp the screened-in rates.
- **U6, accepted.** One position a book line lost with both colours, the book-exit FEN, at 1000000 nodes inside the
  losses stage; the census prints the count first, and a count over 2000 stops for the coordinator before that
  stage's command line is fixed. *Because* (h) asked for v at those book exits and most of those games are not in
  the sample.
- **U7, accepted.** (c) states that positions go as `position fen` with no history: the oracle never sees a
  repetition and does see the halfmove counter; class R says its v is the position's own value without the game's
  history. *Because* the draft left the protocol unstated and R's reading depends on it.
- **U8, accepted, seven points.** Proportional allocation by largest remainder; the first screened position is the
  position before the first of the three moves, and "8 plies before" is clipped at the book exit; a loss with no P_l
  that is not H is U; each 10000000-node position after its own `ucinewgame`; tablebase positions not asked again;
  a position of five pieces or fewer with a castling right takes Stockfish's value; more than 200 S, V and L events
  in a frame are sampled to 200 with `random.Random(3790 + k)`. *Because* each was a choice the draft left open and
  any of them made after a game was read would be a choice made on the data.

### Review 1, before the commit (RP1 to RP15)

An independent review of the method and of this step's scripts against it, made before anything was committed,
found fifteen points (`.tuning/coord/S379/review_1.md`, kept outside the tree). The coordinator ruled on each on
2026-12-03, recorded at 13:58 CET; the method text above is corrected in place where a ruling is marked (M).

- **RP1 (M).** A game the two replays refuse is dropped, never replaced, and its cell weighted by its population over
  the games scored; the reading names each refused game and says such games are not a random subset; each goes to
  the coordinator as evidence for S348; refusals over 5 % of a frame's sampled games end the stage FAILED. *Because*
  one refusal made the whole frame unreadable, and a game dropped without re-weighting skews its cell.
- **RP2 (M).** The audit's estimate multiplies by the frame's whole screened-out population; anchors that drew no
  audit game are named and the sampled anchors' rate is said to be extended to them. *Because* largest remainder
  can give an anchor no audit game, and its draws were then in neither the rate nor the multiplier.
- **RP3.** Three self-test paths that could not fail now can, each seen red against a mutant: sub-sampling from a
  pool larger than the sample, the ids re-derived in the test from `random.Random(379 + k)` and different between
  frames; the tablebase branch of the value function across U3's three bands with the flag; the routing of a class
  whose Newcombe lower end is above zero to (ii). *Because* a wrong seed, a moved band or an inverted comparison
  stayed green.
- **RP4.** The method commit must be an ancestor of HEAD, and the method's text at it, from "## Method" to the end
  of this section, must equal the working tree's; every raw file records the method sha, the script's own sha256
  and the PGN's sha256; no frame-reading mode takes another repository. *Because* any commit carrying the heading,
  in any repository, passed.
- **RP5.** The stage sheet runs split stages one after another, each with its own ceiling, every ceiling at least
  twice the time the calibration prices; frames B and C get their own lines; a frame is chosen by `--frame A|B|C`,
  which maps to fixed paths. *Because* pasted as a block the split started eighteen workers at once, the ceilings
  were the MacBook's, and a hand-edited path could score frame A's games under frame B's indices.
- **RP6 (M).** Stockfish's raw answer is kept unclamped beside the clamped value, and the table's WDL, DTZ, counter
  and flag beside the ruled value. *Because* W4 asked for the raw score and the record held the clamped one.
- **RP7.** The oracle refuses a PGN whose sha256 is not the census's; the classifier refuses raw files whose header
  (method, nodes, tablebase, PGN, first ply against the sample's start) is not what it was asked to read, and the
  re-ask file likewise. *Because* a wrong input otherwise cost hours before anything caught it.
- **RP8 (M).** The re-ask's answers are costed by this step's own value function, the tablebase first, inside
  `S379_oracle.py`; `tools/depth_vs_eval.py` is not changed. *Because* its reference had no table and no U3 rule.
- **RP9, RP10, RP12, RP13, RP14.** The re-ask log prints the population count; the adjudication-dispute rates per
  pairing are printed for S380; the calibration times ten chesso re-asks; a bad command line ends with the FAILED
  marker; the frames side by side state the number of comparisons in all. *Because* each was missing.
- **RP11.** H's harness clause holds only when chesso is the side at fault in a game ended by time, an illegal move,
  a crash or a disconnect; any other such termination is flagged, counted and printed by name, never H. *Because*
  the code had called any such termination H, a draw or an anchor's forfeit included; (e) now says so.
- **RP15 (M).** A draw whose P_d is its final position: the slide is confirmed when P_w is still +200 or more and the
  final position still under +200 at 10000000 nodes, the event flagged. R under +100 at chesso's last move goes to
  (ii) by count and interval, no control test. The five indicators are compared over the screened-in draws with an
  event against the control too, and a draw event of S, V, K or T is routed by that comparison; these count among
  the comparisons. Of equal costs, the earliest move is m_d. *Because* the first case was U by construction, the
  second and the draw events had no destination, and the tie-break was the code's alone.

### Review 2, before the commit (N1 to N7, and two points of review 1 left open)

A second independent review of the revised method and scripts, before anything was committed, closed twelve of
review 1's fifteen points and found seven new ones (`.tuning/coord/S379/review_2.md`, kept outside the tree). The
coordinator ruled on 2026-12-03, recorded at 14:28 CET; the points marked (M) correct the method text above in place.

- **N1 (M).** A rule (f) addition is written in its own section, "## Rule (f) additions", after the rulings and
  outside the method text the method commit covers, and committed before it is applied; the oracle's files depend
  on the method commit alone; the classifier applies it only from a commit that is an ancestor of HEAD and whose
  (f) section equals the working tree's, records that commit beside the method commit, and a reading names both;
  the frames side by side need one method commit and one (f) state, else the reading names the frame to classify
  again. *Because* writing (f) into the method text changed the method commit, so frame A's reading named a
  commit whose text lacked the category it applied, and the frames side by side refused.
- **N3 (M).** Screened-in draws are scored whole, from the book exit; the sentence on 8 plies before the screen
  leaves (a), and with it U8's clip; the draws stage is re-priced in the cost table. *Because* the draws were read
  over a shorter range than the control wins, which pushed every draws-against-control difference toward zero.
- **N7 (M).** An audit event is classed and printed beside and takes no destination; the reading says the audit
  measures what the screen missed and shows its classes for comparison only. *Because* audit events were routed by
  a comparison computed over the screened-in draws alone.
- **Review 1's 3 (c), the other side.** A self-test case where an interval that reaches zero goes to (iii), seen
  red against a router that always answers (ii). *Because* only the (ii) side was tested.
- **Review 1's 13, the census.** A missing PGN or a missing reading file ends with `S379-CENSUS-FAILED`, not a
  traceback. *Because* only the census's own refusals were marked.
- **N2, N4, N5, N6, code only.** The calibration takes the next sampled loss in its seeded order when one fails the
  two replays and says how many it skipped; `--resume` refuses a file whose provenance is not the current run's; the
  confirmation records the list it was made from and the classifier refuses another; `--part` needs `--parts`, and
  parts of one stage must agree on N. *Because* each let a run continue on inputs that were not its own.

### Review 3, before the commit (rule (f)'s own conditions)

A third independent review, before anything was committed, closed the nine points left from reviews 1 and 2 and
found that rule (f)'s own conditions were enforced nowhere (`.tuning/coord/S379/review_3.md`, kept outside the tree):
the self-test's passing path read frame B, then committed and applied a predicate that moved one event. The
coordinator ruled on 2026-12-03, recorded at 14:40 CET; (f) above is rewritten in place (M).

- **Rule (f), M.** Frame A is classified first with no addition. The (f) section is then committed once, as an
  addition or as `f-none:`, and that is the (f) commit. Frames B and C are refused without it, and frame A's final
  reading takes it. The section changes exactly once, checked by walking the commits from the method commit to the
  (f) commit and against HEAD. An addition holds on at least 10 of frame A's events classed O without it, counted
  and printed. Its destination is (ii) by count and interval, with no control test, fixed now; (g)(i)'s clause for a
  broken statement of `adocs/specs.md` or an INV still applies to its events one by one. The frames side by side
  need one (f) commit in every frame, and "none applied" is no state frame B or C can be in. *Because* the gates
  took any well-formed commit, so a predicate chosen after reading frames B and C passed as pre-registered, and its
  class had no destination fixed before it existed.
- **The count, overturned at the acceptance (the coordinator's, 2026-12-03, 14:46 CET).** The 10 events are counted
  over frame A's events classed O without the addition, audit events excluded. *Because* audit events are never
  pooled with the others (U5), and the threshold is the stricter for it.

### Review 4, before the commit (rule (f), the count and its recovery)

A fourth check, on planted repositories before anything was committed, found rule (f) not fully closed
(`.tuning/coord/S379/review_4.md`, kept outside the tree); the step file's structure had no finding. The coordinator
ruled on 2026-12-03, recorded at 14:52 CET; (f) above is corrected in place (M).

- **The count everywhere.** Every read that takes an addition counts it, frames B and C included, from frame A's own
  records as classed without the addition, which must exist under the same method commit. *Because* frame B printed
  a reading under an addition frame A's count refused.
- **The dry run, M.** A mode on frame A alone reads the working tree's uncommitted (f) section and prints the count
  the real read would print, by the same comparison, writing nothing and needing no commit; frames B and C are
  refused. The commit is made only on the count it printed. A trial of an (f) decision on a side branch is
  forbidden, and a frame's events or reading are never rewritten under an (f) commit other than the one the frame
  already names. *Because* the count could be seen only after the one permitted commit, so a failed count locked the
  study, and a side branch was the only trial and defeated "changes once".
- **The walk, M.** Between the method commit and the (f) commit no commit may hold a decision line; the placeholder's
  wording may change. *Because* a re-wrapped placeholder would have locked rule (f) for good.

## Rule (f) additions

Decided 2026-12-04 12:38 CET by the coordinator, once, on frame A's reading with no addition (`.tuning/s379/A/reading.txt`:
236 loss events, O 103, 42.7 % weighted; 72 screened-in draw events, O 57) and on the implementer's analysis of
frame A's O events from the events file's own fields (`.tuning/coord/S379/f_analysis.md`, sha256 `955f52a0...`), before
any event of frame B or C was classified. This section lies outside the method text the method commit covers.

f-none: no predicate over the events file's fields states a mechanism shared by ten or more of frame A's O events; every predicate the grammar can state is one field's level chosen after looking at them

Why no category is added. Every O event is a confirmed one error that fails S. Of the 103 loss events in O, 60
meet S's first condition (chesso's own score 200 or more above v after m_d) and fail its second (the own score
falling 150 within two moves): the fall comes at chesso's third move in 16 of them, by its fifth in 34, later in
26. That is the largest group in O, and its mechanism is S's own, outside S's window. Rule (f) adds a category and
never moves a threshold of an existing one, and the events file holds no later own score for a predicate to read.
40 loss events fail both of S's conditions and 3 meet only the fall; of the 57 draw events in O, 38 fail both and
19 fail the fall. Nothing in O is near V, T, K or M. The three additions the grammar can state were each one
field's level fitted on frame A: a won draw with the own score still up at the error (47 events, the count moving
smoothly with the level), a loss with the own score already down (71, close to restating v before the error), and
a late decisive move (88, a restatement of the reading's WHEN table). A fitted label would reach the triage as a
class that looks like a finding. So O stays, the reading keeps its line that the categories do not describe these
events, and the group outside S's window is reported beside the reading as a count for the close-out's triage and
not as a class. Frames B and C are read under this decision.
