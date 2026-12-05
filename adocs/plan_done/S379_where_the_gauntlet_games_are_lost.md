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
done:       2026-12-05 13:14 -- three frames sampled, scored and read under method `565bce4` and the (f) commit `19bc864` (`f-none`): A, S152's claim at 10+0.2, 456 games; B, its second control at 30+0.6, 432; C, S375's extension's seven anchors at 10+0.2, 270, no draws (U4); 0 refused by the two replays in any frame; 38506 s of stages against 11.26 h priced, none beside a rated match; the readings bytes unchanged as `adocs/data/S379_A_reading.txt`, `S379_B_reading.txt`, `S379_C_reading.txt` and `S379_side.txt`, with `S379_f_analysis.md`; nothing to phase one: every H an adjudication dispute (A 3, B 2, C 0), the one R event under +100, no M event, and no reading names an event breaking `adocs/specs.md` or an INV, though no event was examined against either; so no step filed; to phase three by name: S (losses in A, B and C; A's screened-in draws) and L (losses in A, B and C; the screened-in draws of A and B), with the share of cost the deeper search removes, K (B's screened-in draws) and R under +100 (B's), with counts and intervals and no share, the re-ask not asking them (DEC-397 (3)); to noise: U (losses in A, B and C; draws in A and B), H's adjudication disputes (losses in A and B), V (losses in A, B and C), K (A's draws, B's one loss), S (B's draws) and T (no event); the audit events no destination; O over a quarter of every frame's every group, read as (f) says, with frame A's 60 of 103 beside S as a count and not a class (DEC-397 (1), (2)); the archive `chesso_S379_frames_2026-12-05.tar.xz` (3408892 bytes, sha256 `54057916e42decc01eb3b024a33efbf1f3175b07c424d8da920c0fbcc3e639a7`) in the owner's archive folder, `sha256sum -c` OK there at 2026-12-05 13:14:28 (the coordinator's); `plan_prose_check.py` in its five modes and on this file, `tests/test_plan_citations.py`, the classifier's own method and (f) comparison and the four S379 tests green on the record's tree; the fast suite in both builds at the closing commit (`tools/gate.sh`, the coordinator's); `DEV_MANUAL.md` (its `tools/error_profile.py` paragraph "since S379", still true at `c8d3015`) and `MANUAL.md` (no mention of S379, no UCI change) checked, neither changed; touched though `touches:` names them otherwise: the readings under per-frame names, not `S379_reading.txt`, and `S379_side.txt` and `S379_f_analysis.md`; `S379_events.tsv` stays with the runs (DEC-235)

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

## Record, 2026-12-05

Written on 2026-12-05, finished at 13:29 CET, by the subagent briefed for the record; the coordinator commits it. It
lies outside the method and outside the rule (f) section, and neither changes: `S379_census.py` `method_text` of this
file equals `565bce4`'s, and its `f_text` equals `19bc864`'s. Every figure is quoted as a reading, a log or the
coordinator's notes print it. Every chess statement is a reading's, so Stockfish's at the nodes it names, the
tablebase's, or python-chess's rules for a position with no legal move. No Elo for any class (DEC-019); nothing is
fixed (DEC-384).

### What was sampled and scored

Three frames, each run by the stage sheet (`.tuning/coord/S379/S379_stages_v6.txt`, sha256 `3f0849f7...`) under method
`565bce4`, and each read under the (f) commit `19bc864`. The calibration came first, on 2026-12-03 from 17:19 to 17:20
(`adocs/data/S379_calibration.txt`): 1.386 s a position a worker, 29.22 s a re-ask a worker. Times are CET. A stage's
seconds are the last figure of its own log.

| frame | the games | sampled and scored | refused by the two replays | positions at 1000000 nodes: losses (book exits among them), draws, wins | at 10000000 | re-asked | stages, run | priced |
|---|---|---|---|---|---|---|---|---|
| A | S152's claim, 10+0.2, `.tuning/s152_gauntlet_20261202_133616` | 236 losses, 120 screened-in and 40 audit draws, 60 control wins: 456 | 0 of 456 | 23906 (154), 30815, 5626 | 614 | 123 | 15685 s, 4.36 h | 4.65 h |
| B | S152's second control, 30+0.6, `.tuning/s152_second_20261202_175610` | 212, 120 and 40, 60: 432 | 0 of 432 | 21509 (137), 30505, 5286 | 553 | 116 | 15081 s, 4.19 h | 4.43 h |
| C | S375's extension, 10+0.2, seven anchors, `.tuning/s375_ext_10_0.2_20261203_125817` | 210 losses, 60 control wins, no draws stage (U4): 270 | 0 of 270 | 19375 (123), none, 6176 | 420 | 110 | 7740 s, 2.15 h | 2.18 h |

Each stage against its price. A was priced by the calibration, B by `price --frame B` at 2026-12-04 12:40 (no file
kept; the coordinator's running notes, quoted below, hold its figures), and C by `.tuning/s379/C/price.txt`:

- **A**, 2026-12-04: losses 08:13 to 10:02, 6536 s (1.53 h priced); draws 10:03 to 11:39, 5753 s (1.98 h); wins 11:42
  to 12:04, 1315 s (0.36 h); confirmation 12:05 to 12:29, 1470 s (0.51 h for at most 792 positions); re-ask 12:30 to
  12:40, 611 s (0.27 h). Read with no addition at 12:30; the (f) commit at 12:53; the final read at 12:53.
- **B**, 2026-12-04: losses 12:40 to 14:22, 6111 s (1.38 h); draws 14:23 to 16:05, 6122 s (1.96 h); wins 16:06 to
  16:26, 1222 s (0.34 h); confirmation 16:27 to 16:46, 1137 s (0.48 h for at most 744); re-ask 16:46 to 16:54, 489 s
  (0.27 h); the final read at 16:55.
- **C**, 2026-12-05: census, sample and price at 01:08; losses 01:08 to 02:20, 4334 s (1.24 h); wins 11:46 to 12:12,
  1601 s (0.40 h); events, then the confirmation 12:13 to 12:32, 1173 s (0.27 h); read at 12:33; re-ask 12:33 to 12:43,
  632 s (0.27 h); the final read and the side-by-side at 12:43.

In all, 38506 s (10.70 h) of stages against 11.26 h priced. No stage was priced at four hours or more, so none was
split. Each log ends `S379-ORACLE-DONE`, and each of the fourteen runs was detached with a watcher (the
coordinator's running notes, quoted below). No stage ran beside a rated match. Frame C's losses ended at 02:20,
and S380's first timed stage began at 02:27. S126's SPRT ran from 11:22 to 11:44, and frame C's wins began at 11:46.
Frames A and B shared the machine at times with gates, agents' suites, `gate_extra`, S126's selection and guard, and
a Debug self-play; frame C with S380's fix gate and the S384, S380 and S126 agents. None was a rated match. A's losses
ran at 1.19 times their price.

The notes' entry of 2026-12-04 16:27 adds, of frame B's events step, "(events takes no --f-sha; read does.)".

### The coordinator's running notes, quoted

`.tuning/coord/S126/RUNNING.md` is machine-local and not in the archive, so the lines that hold frame B's prices,
each stage's launch and its watcher are quoted here. A line beginning `>>` is this record's: it names the entry's
time and the line where the entry starts. Every other line is the note's own, verbatim, so its figures are the
coordinator's as written that minute.

```
>> the entry of 2026-12-04 08:14, RUNNING.md line 906
  **S379 frame A LOSSES LIVE since 08:13**: PID 973686 (.tuning/coord/S379/losses_A.pid; the shell holding setsid),
  log .tuning/s379/A/losses.log, ceiling 13860 s, watcher = background bjnwlmdf8; expect ~09:50. Node-limited, so
>> the entry of 2026-12-04 10:03, RUNNING.md line 930
  **S379 A DRAWS LIVE since 10:03:17**: PID 2426028 (.tuning/coord/S379/draws_A.pid), log .tuning/s379/A/draws.log,
  ceiling 17820 s, watcher = background (armed 10:03). After it: wins (ceiling 3300), then events + price (foreground),
>> the entry of 2026-12-04 11:42, RUNNING.md line 1009
  **S379 A DRAWS DONE 11:41 (5753 s). S379 A WINS LIVE since 11:42:25**: PID 3227774, log .tuning/s379/A/wins.log,
  ceiling 3300 s, watcher bg (armed 11:42). After it: events + price (foreground), confirm, read, reask, (f).
>> the entry of 2026-12-04 12:05, RUNNING.md line 1032
  S379 A CONFIRM LIVE since 12:05:10**: PID 3816123, log .tuning/s379/A/confirm.log, ceiling 3600 s, watcher bg.
>> the entry of 2026-12-04 12:30, RUNNING.md line 1045
  **S379 A REASK LIVE since 12:30:07**: PID 2406781, ceiling 2460 s, watcher bg bczwj8lo7.
>> the entry of 2026-12-04 12:40, RUNNING.md line 1062
- 2026-12-04 12:40: S379 A REASK DONE 12:40 (123 positions, 611 s). Frame B: sample rc 0 (137 book exits), priced: losses 21509
  positions 1.38 h (ceiling 12420), draws 30505 1.96 h (17640), wins 5286 0.34 h (3060), confirmation <= 744 0.48 h
  (4320), reask 0.27 h (2460). **S379 B LOSSES LIVE since 12:40:47**: PID 3222254, log .tuning/s379/B/losses.log,
  watcher bg (armed 12:41). B's events/read need --f-sha FSHA (the (f) commit, gate b3euxk01i pending).
>> the entry of 2026-12-04 14:23, RUNNING.md line 1081
  plan, the H1-only owner question). **S379 B LOSSES DONE 14:23 (349 items, 6111 s). S379 B DRAWS LIVE since
  14:23:29**: PID 1235707, log .tuning/s379/B/draws.log, ceiling 17640 s, watcher bg (armed 14:23). Expect ~16:10 to
>> the entry of 2026-12-04 16:06, RUNNING.md line 1158
- 2026-12-04 16:06: **S379 B DRAWS DONE 16:06 (160 items, 6122 s). S379 B WINS LIVE since 16:06:12**: PID 2298111, ceiling 3060 s,
  watcher bg (armed 16:06). After: events B (needs HEAD/working tree = FSHA's (f) section: fine), price B, confirm B
>> the entry of 2026-12-04 16:27, RUNNING.md line 1180
- 2026-12-04 16:27: **S379 B WINS DONE 16:27 (1222 s). events B: 288 (final still won 1, no P_l 2, one error 192, slide 93);
  confirmation list 553 positions. S379 B CONFIRM LIVE since 16:27:30**: PID 3573033, ceiling 3240 s, watcher bg.
  (events takes no --f-sha; read does.) After: read B --f-sha 19bc864, reask B (2460 s) -> ~17:20; then
>> the entry of 2026-12-04 16:46, RUNNING.md line 1185
- 2026-12-04 16:46: **S379 B CONFIRM DONE 16:46 (553 positions, 1137 s). READ B --f-sha 19bc864 rc 0**: 211 loss events: H 2, U 17,
  K 1, S 33 (13.2 %), V 5, L 65 (36.8 %), O 89 (39.7 %). **S379 B REASK LIVE since 16:46:43**: PID 3576701, ceiling
  2460 s, watcher bg. After it: read B again (final). Then S379 implementer (ac30ec273bfda8894) for the record of A
>> the entry of 2026-12-05 01:08, RUNNING.md line 1252
  **S379 C LOSSES LIVE since 01:08:11**: PID 9839 (.tuning/coord/S379/c_losses.pid), log .tuning/s379/C/losses.log,
  watcher bg. NEXT for C (sheet S379_stages_v6.txt, as for B): wins, events, confirm, read --f-sha 19bc864, reask,
>> the entry of 2026-12-05 11:48, RUNNING.md line 1362
- 2026-12-05 11:48: AFTER THE H1, three streams: **(1) S379 C WINS LIVE since 11:46** (PID 604686, log .tuning/s379/C/wins.log,
  ceiling 3600 s, watcher bg bamig4sw0); next for C: events, confirm (2460 s), read --f-sha 19bc864, reask (2460 s),
>> the entry of 2026-12-05 12:13, RUNNING.md line 1374
  420 positions. **S379 C CONFIRM LIVE since 12:13**: PID 3363036, log .tuning/s379/C/confirm.log, ceiling 2460 s,
  watcher bg bdu6itesg. NEXT: $PY -I adocs/data/S379_classify.py read --frame C --f-sha 19bc864 >
>> the entry of 2026-12-05 12:33, RUNNING.md line 1379
  S 38 (17.9 %), V 9 (3.9 %), L 63 (29.9 %), O 86 (41.6 %), H/B/R/T/K/M 0. **S379 C REASK LIVE since 12:33**: PID
  79900, log .tuning/s379/C/reask.log, ceiling 2460 s, watcher bg bsduc804k. NEXT: read C again (final, with the
```

The 16:46 entry's "211 loss events" is the coordinator's typo. 212 is right: frame B's `events.tsv` holds 212 loss
rows, and the entry's own class counts sum to 212.

### The readings in the tree

The bytes are unchanged, copied from the main tree's `.tuning/`. The raw files, the events files and the logs stay with
the runs and go to the archive below.

| file | from | bytes | sha256 |
|---|---|---|---|
| `adocs/data/S379_A_reading.txt` | `.tuning/s379/A/reading.txt`, 2026-12-04 12:53 | 66080 | `7e7d0978f667058c86565af8357c0e77bf2002691d546fa61723a739337fed8b` |
| `adocs/data/S379_B_reading.txt` | `.tuning/s379/B/reading.txt`, 2026-12-04 16:55 | 62401 | `e37edc5abc05de97e75141d6ec7016fa1716b896476ba108cfdff9ae6d5276bb` |
| `adocs/data/S379_C_reading.txt` | `.tuning/s379/C/reading.txt`, 2026-12-05 12:43 | 44586 | `9d928e231f651a2c0cf55fc09b4fc8ae043fe93875eb0af49741eaa1004eedeb` |
| `adocs/data/S379_side.txt` | `.tuning/s379/side.txt`, 2026-12-05 12:43 | 5196 | `f8bbaf4e344d517f71a286d4379db2a0b518747be1602de3a91cfb51f93d3396` |
| `adocs/data/S379_f_analysis.md` | `.tuning/coord/S379/f_analysis.md`, 2026-12-04 12:36, which the rule (f) section names | 12270 | `955f52a043da430f150338623cd2143f3797abc8125adb019edf14a5ddb64a84` |

Each reading's head names method `565bce4...`, the (f) commit `19bc864...` ("no category added"), the PGN's sha256
and four scripts' sha256. The four are the blobs at `d706b9d`.

### The classes, as printed

The frames side by side, `adocs/data/S379_side.txt`, whole but for its trailing blanks. Each class row equals the
class line of that frame's reading, count and interval; this was checked for every class of every frame, losses and
screened-in draws.

```
S379 reading, the frames side by side, never pooled
METHOD COMMIT 565bce413941114ef78e0f5ac29c53f9f7583282
RULE (f) COMMIT 19bc8640d74dd9c40377d09d402de47f0c67f33f
comparisons made in frame A: 10
comparisons made in frame B: 10
comparisons made in frame C: 5
comparisons made in all: 25, each at 95 %; no correction for multiplicity is applied (U2, RP14)

=== losses: count, weighted share [Wilson 95 % on Kish's n] ===
      frame A                           frame B                           frame C
n     236                               212                               210
H     3   0.8% [0.2%, 4.1%]             2   0.8% [0.1%, 4.1%]             0   0.0% [0.0%, 1.8%]
B     0   0.0% [0.0%, 2.7%]             0   0.0% [0.0%, 2.7%]             0   0.0% [0.0%, 1.8%]
R     0   0.0% [0.0%, 2.7%]             0   0.0% [0.0%, 2.7%]             0   0.0% [0.0%, 1.8%]
U     18   7.3% [4.0%, 12.8%]           17   7.5% [4.1%, 13.1%]           14   6.6% [3.9%, 10.9%]
T     0   0.0% [0.0%, 2.7%]             0   0.0% [0.0%, 2.7%]             0   0.0% [0.0%, 1.8%]
K     0   0.0% [0.0%, 2.7%]             1   0.5% [0.1%, 3.7%]             0   0.0% [0.0%, 1.8%]
M     0   0.0% [0.0%, 2.7%]             0   0.0% [0.0%, 2.7%]             0   0.0% [0.0%, 1.8%]
S     48  16.1% [10.9%, 23.0%]          33  13.2% [8.6%, 19.9%]           38  17.9% [13.3%, 23.8%]
V     6   4.4% [2.1%, 9.2%]             5   1.5% [0.4%, 5.2%]             9   3.9% [2.0%, 7.6%]
L     58  28.8% [22.0%, 36.8%]          65  36.8% [29.2%, 45.2%]          63  29.9% [24.0%, 36.5%]
O     103  42.7% [34.8%, 50.9%]         89  39.7% [31.9%, 48.0%]          86  41.6% [35.1%, 48.5%]
shape 3   0.8% [0.2%, 4.1%]             2   0.8% [0.1%, 4.1%]             0   0.0% [0.0%, 1.8%]             no P_l
shape 154  61.7% [53.4%, 69.3%]         129  55.3% [46.9%, 63.3%]         127  61.1% [54.3%, 67.5%]         one error
shape 79  37.5% [30.0%, 45.8%]          81  43.9% [35.9%, 52.3%]          83  38.9% [32.5%, 45.7%]          slide
move  130  54.8% [46.5%, 62.7%]         107  52.9% [44.6%, 61.0%]         120  57.3% [50.5%, 63.9%]         21-40
move  53  27.6% [20.8%, 35.5%]          44  18.7% [13.1%, 26.0%]          39  18.6% [13.8%, 24.4%]          41-60
move  21   7.0% [3.8%, 12.4%]           20   9.8% [5.9%, 16.0%]           16   7.5% [4.6%, 11.9%]           61-80
move  22   6.8% [3.7%, 12.3%]           30  12.8% [8.2%, 19.4%]           34  16.1% [11.7%, 21.8%]          9-20
move  7   3.1% [1.3%, 7.4%]             9   5.0% [2.4%, 10.0%]            1   0.5% [0.1%, 2.7%]             over 80

=== draws from a won position, screened in: count, weighted share [Wilson 95 % on Kish's n] ===
      frame A                           frame B                           frame C
n     72                                72                                0
H     0   0.0% [0.0%, 5.1%]             0   0.0% [0.0%, 5.1%]             -
B     0   0.0% [0.0%, 5.1%]             0   0.0% [0.0%, 5.1%]             -
R     0   0.0% [0.0%, 5.1%]             1   1.4% [0.2%, 7.4%]             -
U     2   2.7% [0.7%, 9.5%]             1   1.4% [0.2%, 7.4%]             -
T     0   0.0% [0.0%, 5.1%]             0   0.0% [0.0%, 5.1%]             -
K     2   2.8% [0.8%, 9.6%]             8  11.1% [5.7%, 20.4%]            -
M     0   0.0% [0.0%, 5.1%]             0   0.0% [0.0%, 5.1%]             -
S     4   5.5% [2.2%, 13.4%]            2   2.8% [0.8%, 9.6%]             -
V     0   0.0% [0.0%, 5.1%]             0   0.0% [0.0%, 5.1%]             -
L     7   9.8% [4.8%, 18.8%]            10  13.6% [7.5%, 23.4%]           -
O     57  79.1% [68.4%, 86.9%]          50  69.8% [58.4%, 79.2%]          -
shape 0   0.0% [0.0%, 5.1%]             1   1.4% [0.2%, 7.4%]             0   0.0% [0.0%, 100.0%]           final still won
shape 64  88.9% [79.5%, 94.2%]          60  83.7% [73.5%, 90.5%]          0   0.0% [0.0%, 100.0%]           one error
shape 8  11.1% [5.8%, 20.5%]            11  15.0% [8.5%, 25.0%]           0   0.0% [0.0%, 100.0%]           slide
move  14  19.5% [12.0%, 30.1%]          18  24.9% [16.4%, 36.0%]          0   0.0% [0.0%, 100.0%]           21-40
move  34  47.2% [36.1%, 58.5%]          30  41.7% [31.0%, 53.3%]          0   0.0% [0.0%, 100.0%]           41-60
move  15  20.8% [13.0%, 31.5%]          8  11.1% [5.8%, 20.5%]            0   0.0% [0.0%, 100.0%]           61-80
move  3   4.1% [1.4%, 11.5%]            1   1.3% [0.2%, 7.3%]             0   0.0% [0.0%, 100.0%]           9-20
move  6   8.5% [4.0%, 17.2%]            15  20.9% [13.1%, 31.6%]          0   0.0% [0.0%, 100.0%]           over 80
```

The readings also print these beside the classes:

- Kish's effective n: losses 140.7 (A), 137.4 (B) and 204.9 (C); screened-in draws 72.0 in A and in B.
- "share in O" is by count: 43.6 %, 42.0 % and 41.0 % of the losses, 79.2 % and 69.4 % of the screened-in draws.
- side.txt's move-band shares put every event of a frame in the denominator, and the readings' WHEN only the events
  with a decisive move (`S379_classify.py` `cmd_side` against `describe`). So A's band 21-40 reads 54.8 % there and
  55.2 % in the reading.
- Counted beside, (h): positions with no legal move, valued by the rules, A 3, B 4, C 0; tablebase positions the
  counter flagged (U3), A 0, B 3 ("events whose m_d they touch: 0"), C 0; of 120 screened-in draws a frame, 72 events
  and 48 of the screen's false positives in A and in B; book lines lost with both colours 154, 137 and 123, each
  valued at its book exit.
- The audit (beside, never pooled, no destination, N7): A 4 events (O 3, U 1) and B 4 (O 3, L 1). Every anchor drew
  an audit game in both frames, so no anchor's rate is extended (RP2).

### The control comparisons, as printed

Frame A:

```
=== THE SAMPLED LOSSES AGAINST THE CONTROL WINS: per-game indicators (U1, U2) ===
  T  losses   0.0% [0.0%, 2.7%] n_eff 140.7   control   0.0% [0.0%, 6.0%] n_eff 59.8   difference +0.0% [-6.0%, +2.7%]  (iii) noise: the difference's interval reaches zero; the difference is at or below zero
  K  losses   0.1% [0.0%, 2.8%] n_eff 140.7   control   1.7% [0.3%, 8.9%] n_eff 59.8   difference -1.6% [-8.8%, +1.5%]  (iii) noise: the difference's interval reaches zero; the difference is at or below zero
  M  losses   0.0% [0.0%, 2.7%] n_eff 140.7   control   3.4% [0.9%, 11.4%] n_eff 59.8   difference -3.4% [-11.4%, +0.2%]  printed beside; reproduction decides (i), not this comparison
  S  losses  32.1% [25.0%, 40.2%] n_eff 140.7   control   0.0% [0.0%, 6.0%] n_eff 59.8   difference +32.1% [+22.8%, +40.2%]  (ii) phase three: the difference's interval is above zero
  V  losses   9.9% [6.0%, 15.9%] n_eff 140.7   control   8.6% [3.8%, 18.4%] n_eff 59.8   difference +1.3% [-9.3%, +9.0%]  (iii) noise: the difference's interval reaches zero; the difference is above zero
  B  no control predicate (U1): (ii) by count and interval, no control test: 0 events,   0.0% [0.0%, 2.7%]
  L  no control predicate (U1): (ii) by count and interval, no control test: 58 events,  28.8% [22.0%, 36.8%]
=== THE SCREENED-IN DRAWS WITH AN EVENT AGAINST THE CONTROL WINS: per-game indicators (U1, U2, RP15) ===
  T  event   0.0% [0.0%, 5.1%] n_eff 72.0   control   0.0% [0.0%, 6.0%] n_eff 59.8   difference +0.0% [-6.0%, +5.1%]  (iii) noise: the difference's interval reaches zero; the difference is at or below zero
  K  event   2.8% [0.8%, 9.6%] n_eff 72.0   control   1.7% [0.3%, 8.9%] n_eff 59.8   difference +1.1% [-6.4%, +8.1%]  (iii) noise: the difference's interval reaches zero; the difference is above zero
  M  event   0.0% [0.0%, 5.1%] n_eff 72.0   control   3.4% [0.9%, 11.4%] n_eff 59.8   difference -3.4% [-11.4%, +2.2%]  printed beside; reproduction decides (i), not this comparison
  S  event   8.3% [3.9%, 17.0%] n_eff 72.0   control   0.0% [0.0%, 6.0%] n_eff 59.8   difference +8.3% [+0.8%, +17.0%]  (ii) phase three: the difference's interval is above zero
  V  event  52.8% [41.4%, 63.9%] n_eff 72.0   control   8.6% [3.8%, 18.4%] n_eff 59.8   difference +44.2% [+29.2%, +56.3%]  (ii) phase three: the difference's interval is above zero
comparisons made in frame A: 10 (losses 5, draws 5), each at 95 %; no correction for multiplicity is applied (U2, RP15)
the audit: 4 of 40 screened-out draws hold a P_w; miss rate   9.3% [3.5%, 22.2%]; times the frame's whole screened-out population 1009: 94 [36, 224] won draws the screen left (U5, RP2)
```

Frame B:

```
=== THE SAMPLED LOSSES AGAINST THE CONTROL WINS: per-game indicators (U1, U2) ===
  T  losses   0.0% [0.0%, 2.7%] n_eff 137.4   control   0.0% [0.0%, 6.0%] n_eff 59.8   difference +0.0% [-6.0%, +2.7%]  (iii) noise: the difference's interval reaches zero; the difference is at or below zero
  K  losses   0.5% [0.1%, 3.7%] n_eff 137.4   control   0.0% [0.0%, 6.0%] n_eff 59.8   difference +0.5% [-5.5%, +3.7%]  (iii) noise: the difference's interval reaches zero; the difference is above zero
  M  losses   0.0% [0.0%, 2.7%] n_eff 137.4   control   4.8% [1.6%, 13.5%] n_eff 59.8   difference -4.8% [-13.5%, -0.6%]  printed beside; reproduction decides (i), not this comparison
  S  losses  20.7% [14.8%, 28.2%] n_eff 137.4   control   0.0% [0.0%, 6.0%] n_eff 59.8   difference +20.7% [+12.3%, +28.2%]  (ii) phase three: the difference's interval is above zero
  V  losses   5.4% [2.7%, 10.6%] n_eff 137.4   control   8.6% [3.8%, 18.4%] n_eff 59.8   difference -3.2% [-13.4%, +3.9%]  (iii) noise: the difference's interval reaches zero; the difference is at or below zero
  B  no control predicate (U1): (ii) by count and interval, no control test: 0 events,   0.0% [0.0%, 2.7%]
  L  no control predicate (U1): (ii) by count and interval, no control test: 65 events,  36.8% [29.2%, 45.2%]
=== THE SCREENED-IN DRAWS WITH AN EVENT AGAINST THE CONTROL WINS: per-game indicators (U1, U2, RP15) ===
  T  event   0.0% [0.0%, 5.1%] n_eff 72.0   control   0.0% [0.0%, 6.0%] n_eff 59.8   difference +0.0% [-6.0%, +5.1%]  (iii) noise: the difference's interval reaches zero; the difference is at or below zero
  K  event  11.1% [5.7%, 20.4%] n_eff 72.0   control   0.0% [0.0%, 6.0%] n_eff 59.8   difference +11.1% [+3.0%, +20.4%]  (ii) phase three: the difference's interval is above zero
  M  event   8.3% [3.8%, 16.9%] n_eff 72.0   control   4.8% [1.6%, 13.5%] n_eff 59.8   difference +3.5% [-6.3%, +12.7%]  printed beside; reproduction decides (i), not this comparison
  S  event   2.8% [0.8%, 9.6%] n_eff 72.0   control   0.0% [0.0%, 6.0%] n_eff 59.8   difference +2.8% [-3.6%, +9.6%]  (iii) noise: the difference's interval reaches zero; the difference is above zero
  V  event  69.2% [57.7%, 78.6%] n_eff 72.0   control   8.6% [3.8%, 18.4%] n_eff 59.8   difference +60.5% [+45.5%, +71.2%]  (ii) phase three: the difference's interval is above zero
comparisons made in frame B: 10 (losses 5, draws 5), each at 95 %; no correction for multiplicity is applied (U2, RP15)
the audit: 4 of 40 screened-out draws hold a P_w; miss rate   9.8% [3.9%, 22.9%]; times the frame's whole screened-out population 1132: 111 [44, 260] won draws the screen left (U5, RP2)
```

Frame C (no draws, U4):

```
=== THE SAMPLED LOSSES AGAINST THE CONTROL WINS: per-game indicators (U1, U2) ===
  T  losses   0.0% [0.0%, 1.8%] n_eff 204.9   control   0.0% [0.0%, 6.0%] n_eff 59.9   difference +0.0% [-6.0%, +1.8%]  (iii) noise: the difference's interval reaches zero; the difference is at or below zero
  K  losses   0.0% [0.0%, 1.8%] n_eff 204.9   control   0.0% [0.0%, 6.0%] n_eff 59.9   difference +0.0% [-6.0%, +1.8%]  (iii) noise: the difference's interval reaches zero; the difference is at or below zero
  M  losses   0.0% [0.0%, 1.8%] n_eff 204.9   control   3.4% [1.0%, 11.5%] n_eff 59.9   difference -3.4% [-11.5%, -0.4%]  printed beside; reproduction decides (i), not this comparison
  S  losses  39.4% [32.9%, 46.2%] n_eff 204.9   control   1.6% [0.3%, 8.8%] n_eff 59.9   difference +37.7% [+28.1%, +44.7%]  (ii) phase three: the difference's interval is above zero
  V  losses  12.3% [8.5%, 17.5%] n_eff 204.9   control   5.0% [1.7%, 13.7%] n_eff 59.9   difference +7.3% [-2.2%, +13.5%]  (iii) noise: the difference's interval reaches zero; the difference is above zero
  B  no control predicate (U1): (ii) by count and interval, no control test: 0 events,   0.0% [0.0%, 1.8%]
  L  no control predicate (U1): (ii) by count and interval, no control test: 63 events,  29.9% [24.0%, 36.5%]
comparisons made in frame C: 5 (losses 5, draws 0), each at 95 %; no correction for multiplicity is applied (U2, RP15)
```

The draws' V line reads "(ii) phase three" in A and B. But (g) routes a draw *event* of class V, and no screened-in
draw took class V in either frame (the class tables above), so no destination line carries one. The M lines are
"printed beside; reproduction decides (i), not this comparison", and no event of any frame took class M.

### Where each class goes, as printed

Frame A:

```
  H, loss: (iii) noise: adjudication dispute, its rate per pairing to S380 beside S377's count                   3
  K, draw: (iii) noise: the difference's interval reaches zero; the difference is above zero (draws against the control, RP15) 2
  L, draw: (ii) phase three by count and interval, no control test                                               7
  L, loss: (ii) phase three by count and interval, no control test                                               58
  O, draw: none: an audit event, classed and shown for comparison only (N7)                                      3
  O, draw: other, counted for rule (f)                                                                           57
  O, loss: other, counted for rule (f)                                                                           103
  S, draw: (ii) phase three: the difference's interval is above zero (draws against the control, RP15)           4
  S, loss: (ii) phase three: the difference's interval is above zero                                             48
  U, draw: (iii) noise: not confirmed                                                                            2
  U, draw: none: an audit event, classed and shown for comparison only (N7)                                      1
  U, loss: (iii) noise: not confirmed                                                                            18
  V, loss: (iii) noise: the difference's interval reaches zero; the difference is above zero                     6
```

Frame B:

```
  H, loss: (iii) noise: adjudication dispute, its rate per pairing to S380 beside S377's count                   2
  K, draw: (ii) phase three: the difference's interval is above zero (draws against the control, RP15)           8
  K, loss: (iii) noise: the difference's interval reaches zero; the difference is above zero                     1
  L, draw: (ii) phase three by count and interval, no control test                                               10
  L, draw: none: an audit event, classed and shown for comparison only (N7)                                      1
  L, loss: (ii) phase three by count and interval, no control test                                               65
  O, draw: none: an audit event, classed and shown for comparison only (N7)                                      3
  O, draw: other, counted for rule (f)                                                                           50
  O, loss: other, counted for rule (f)                                                                           89
  R, draw: (ii) phase three by count and interval, no control test: chesso's own score at its last move +0, under +100 (RP15) 1
  S, draw: (iii) noise: the difference's interval reaches zero; the difference is above zero (draws against the control, RP15) 2
  S, loss: (ii) phase three: the difference's interval is above zero                                             33
  U, draw: (iii) noise: not confirmed                                                                            1
  U, loss: (iii) noise: not confirmed                                                                            17
  V, loss: (iii) noise: the difference's interval reaches zero; the difference is at or below zero               5
```

Frame C:

```
  L, loss: (ii) phase three by count and interval, no control test                                               63
  O, loss: other, counted for rule (f)                                                                           86
  S, loss: (ii) phase three: the difference's interval is above zero                                             38
  U, loss: (iii) noise: not confirmed                                                                            14
  V, loss: (iii) noise: the difference's interval reaches zero; the difference is above zero                     9
```

### Chesso asked again at 4000000 and 64000000 nodes

The engine asked was the claim's preserved binary, `.tuning/coord/S375/engine/chesso-0178dd8-native` (sha256
`e2841017...`), as every `raw_reask.tsv` header names it. Each answer was costed at 1000000 nodes by the step's own
value function (RP8). Each reading's lines, prefixed with the frame:

```
frame A  S  52 asked: cost 101.5 -> 25.9 cp a move, 74.5% removed by the deeper search; describes a phase-three item and changes no class
frame A  V  6 asked: cost 57.8 -> 16.2 cp a move, 72.0% removed by the deeper search; describes a phase-three item and changes no class
frame A  L  65 asked: cost 70.0 -> 36.7 cp a move, 47.6% removed by the deeper search; describes a phase-three item and changes no class
frame B  S  35 asked: cost 135.1 -> 42.1 cp a move, 68.8% removed by the deeper search; describes a phase-three item and changes no class
frame B  V  5 asked: cost 68.0 -> 21.6 cp a move, 68.2% removed by the deeper search; describes a phase-three item and changes no class
frame B  L  76 asked: cost 90.9 -> 50.6 cp a move, 44.4% removed by the deeper search; describes a phase-three item and changes no class
frame C  S  38 asked: cost 99.2 -> 36.9 cp a move, 62.8% removed by the deeper search; describes a phase-three item and changes no class
frame C  V  9 asked: cost 89.9 -> 50.2 cp a move, 44.1% removed by the deeper search; describes a phase-three item and changes no class
frame C  L  63 asked: cost 63.9 -> 28.8 cp a move, 54.8% removed by the deeper search; describes a phase-three item and changes no class
```

Frame B's L line counts 76: its 65 losses, its 10 screened-in draws and the audit event of game 2219, whose key
`raw_reask.tsv` holds. A's and C's lines hold no audit event.

### What differs between the frames, as `S379_side.txt` states it

side.txt prints each frame's figures beside the others' and tests nothing between them. Frame C is read beside A,
never pooled and never against A's control (method (a)), and each of the 25 comparisons it counts lies within one
frame. The rows whose point shares lie eight points or more apart are listed below. The cut is for display and is not
a test.

- Losses, L: 28.8 % (A), 36.8 % (B), 29.9 % (C).
- Losses, move band 41-60: 27.6 %, 18.7 %, 18.6 %.
- Losses, move band 9-20: 6.8 %, 12.8 %, 16.1 %.
- Screened-in draws (A and B only): K 2.8 % against 11.1 %; O 79.1 % against 69.8 %; band 61-80 20.8 % against
  11.1 %; band over 80 8.5 % against 20.9 %.

Where a reading routes a class by a comparison, the destinations also differ: S in the draws goes to (ii) in A and to
(iii) in B; K in the draws goes to (iii) in A and to (ii) in B; the one R event is B's; and C has no H event.

### The dispositions, by the readings' own lines

**To phase one: nothing.** (g)(i) takes these: H events with a loss on time, an illegal move, a crash or a
disconnect; R events where chesso's own score at its last move was +100 or more; M events; and any event a finding
shows breaking a statement of `adocs/specs.md` or an INV. None occurs in the readings:

- Every H event is an adjudication dispute, "(iii) noise: adjudication dispute, its rate per pairing to S380 beside
  S377's count": A 3, B 2, C 0. Each reading prints "TERMINATIONS NEITHER NORMAL NOR ADJUDICATION, chesso not at fault
  (RP11): 0".
- The one R event, frame B's game 1380 against Leorik 2.4, reads "chesso's own score at its last move +0, under +100
  (RP15)" and goes to (ii).
- Class M holds no event in any frame.
- No reading names an event that breaks a statement of `adocs/specs.md` or an INV. No event was examined against
  `adocs/specs.md` or an INV: `S379_classify.py` has no such test and the method no such step, so this half of
  (g)(i) rests on a finding that was never sought, not on one that came back empty.

So no phase-one candidate exists, no reproduction was owed and no step is filed; S398 is not used.

**To phase three, by name** ((ii), listed for the close-out's triage, DEC-384):

- **S, unseen then seen.** Losses in every frame: A 48 (16.1 % [10.9 %, 23.0 %]), B 33 (13.2 % [8.6 %, 19.9 %]),
  C 38 (17.9 % [13.3 %, 23.8 %]), each "(ii) phase three: the difference's interval is above zero". Per game, the
  losses less the control: +32.1 % [+22.8 %, +40.2 %], +20.7 % [+12.3 %, +28.2 %] and +37.7 % [+28.1 %, +44.7 %].
  Also frame A's screened-in draws: 4 (5.5 % [2.2 %, 13.4 %]), "(ii) ... (draws against the control, RP15)", at
  +8.3 % [+0.8 %, +17.0 %]. The deeper search removed 74.5 %, 68.8 % and 62.8 % of its cost (A, B, C).
- **L, slide.** Losses in every frame: A 58 (28.8 % [22.0 %, 36.8 %]), B 65 (36.8 % [29.2 %, 45.2 %]), C 63 (29.9 %
  [24.0 %, 36.5 %]). Also the screened-in draws of A, 7 (9.8 % [4.8 %, 18.8 %]), and of B, 10 (13.6 % [7.5 %,
  23.4 %]). Each is "(ii) phase three by count and interval, no control test". The deeper search removed 47.6 %,
  44.4 % and 54.8 % of its cost (A, B, C).
- **K, tablebase.** Frame B's screened-in draws only: 8 (11.1 % [5.7 %, 20.4 %]), "(ii) phase three: the
  difference's interval is above zero (draws against the control, RP15)", at +11.1 % [+3.0 %, +20.4 %]. No share:
  the re-ask did not ask them. The method's re-ask asks S, V and L events only ("123 S, V and L events; every one
  asked", `reask.log`), and nothing is asked again (DEC-397 (3)).
- **R, under +100.** Frame B, one screened-in draw (1.4 % [0.2 %, 7.4 %]), "(ii) phase three by count and interval,
  no control test: chesso's own score at its last move +0, under +100 (RP15)". No share: the re-ask did not ask it,
  for the same reason.
- B, from the book, has 0 events in every frame ("(ii) by count and interval, no control test: 0 events"), so
  nothing is carried.

**To noise** ((iii)), each with the reading's reason:

- **U, not confirmed:** losses A 18, B 17, C 14; screened-in draws A 2, B 1. "(iii) noise: not confirmed".
- **H, adjudication disputes:** losses A 3, B 2. "(iii) noise: adjudication dispute, its rate per pairing to S380
  beside S377's count". The rates are each reading's "ADJUDICATION DISPUTES PER PAIRING" table. In A: Leorik 2.1,
  Leorik 2.4 and Puffin 5.0, 1 of 30 sampled losses each. In B: Nawito-22.07 and Puffin 5.0, 1 of 30 each. In C:
  none.
- **V:** losses A 6, B 5, C 9. "(iii) noise: the difference's interval reaches zero"; the difference is above zero
  in A and C, at or below zero in B.
- **K:** frame A's screened-in draws, 2, and frame B's losses, 1. "(iii) noise: the difference's interval reaches
  zero; the difference is above zero".
- **S:** frame B's screened-in draws, 2, for the same reason "(draws against the control, RP15)".
- **T:** no event in any frame. Each of its comparisons reads "(iii) noise: the difference's interval reaches zero;
  the difference is at or below zero".

**No destination**: the audit events, A 4 (O 3, U 1) and B 4 (O 3, L 1). "none: an audit event, classed and shown for
comparison only (N7)".

**O, other**: losses A 103, B 89, C 86; screened-in draws A 57, B 50. Each reading prints "other, counted for rule (f)"
and, under every group, "OVER A QUARTER: the categories do not describe these events (f)".

- Rule (g) names no destination for O. Method (f) has the reading say "the categories do not describe those
  losses", and adds "Nothing is stretched to fit".
- The (f) commit `19bc864` added no category. It reports "the group outside S's window ... beside the reading as a
  count for the close-out's triage and not as a class".
- In frame A, 60 of the 103 loss events in O meet S's first condition and fail its second. The fall comes at chesso's
  third move in 16, by its fifth in 34, and later in 26 (the section's own figures; `adocs/data/S379_f_analysis.md`,
  section 2).
- No reading prints that count for frames B and C, and none is made here.

### What the plan takes

- **Part II: nothing.** No class goes to phase one, so no step is filed at its head.
- **Part IV** carries by name S and L (all three frames), with their counts, intervals and the share of cost the
  deeper search removes; and K (frame B's draws) and R under +100 (frame B), with counts and intervals and no share,
  because the re-ask did not ask them (DEC-397 (3)). Beside them, as a count and not a class, it carries frame A's 60
  of 103 losses in O meeting S's first condition outside its two-move window (DEC-397 (2)). The coordinator writes
  the line in `plan.md`.
- **S348**: no game was refused by the two replays in any frame, so no game goes to it as evidence (RP1).
- **The disputes' rates** go "to S380 beside S377's count" by (g)(iii). S380 closed on its own method, whose C4c
  valued every adjudicated final position itself, and does not read them. They stand in `S379_A_reading.txt` and
  `S379_B_reading.txt` beside S377 (2)'s count of decisive adjudications.

### The archive

- **What:** `chesso_S379_frames_2026-12-05.tar.xz`, 3408892 bytes, sha256
  `54057916e42decc01eb3b024a33efbf1f3175b07c424d8da920c0fbcc3e639a7`. Built 2026-12-05 at 12:56 under
  `.tuning/coord/S379/archive/`, with its `.sha256` sidecar and a manifest.
- **What it holds:** 107 files, 23252502 bytes: `.tuning/s379/` whole, and from `.tuning/coord/S379/` the stage
  sheets, the pid files, `fsha.txt`, `f_analysis.md` and the four reviews this file cites.
- **How it was checked:** `xz -t`; the listing against the file list; every extracted file's sha256 against the
  source's; the sources re-hashed unchanged; `sha256sum -c` of the sidecar.
- **Nothing** under `.tuning/` was deleted.
- **Its move:** the coordinator moved it with its sidecar into the owner's archive folder, under its name, and
  `sha256sum -c` read OK there at 2026-12-05 13:14:28. The independent fast check listed it there against the
  manifest, 107 files, every current file under `.tuning/s379/` inside.

### The accepts

1. **The method came first.** Method `565bce4` was committed on 2026-12-03 at 16:55:19, before any script read a game
   of a frame. The scripts landed with `b856ce6` at 17:02. The census's first run refused both frames (the
   coordinator's notes, 17:05). On the fixed script, `43bf0c5` at 17:19, it read them in the main tree at 17:19
   (`census.txt`'s time). Each reading prints "METHOD COMMIT 565bce4..." at its head.
2. **The census reproduces S152.** `S379_census.py` reads a whole frame with no engine, and its self-test is
   `test_s379_census`. Frames A and B print "RECORDS: REPRODUCED" before anything new (`.tuning/s379/A/census.txt`,
   `B/census.txt`):
   - 6012 games, 668 a pairing, in each;
   - terminations `{'adjudication': 5053, 'normal': 959}` (A) and `{'adjudication': 5012, 'normal': 999, 'time
     forfeit': 1}` (B);
   - draws 1281 (A) and 1390 (B);
   - each anchor's score "as the reading prints them", in each; A's W/D/L against Stash v30.0, `(101, 193, 374)`;
   - B's one forfeit, Puffin 5.0's: "game 1045: the loser on time below zero after its last move (reconstructed
     -38 ms, fastchess overrun 38 ms): True";
   - chesso's lowest reconstructed clock, 325 ms in game 1380 (A) and 49 ms in game 3949 (B), "not below zero:
     True".
3. **The driver refuses, and both replays agree.** `tools/error_profile.py` `Engine` refuses as `EngineError` does;
   `tests/test_error_profile.py` was red first, 5 of 7 on the old code and 7 of 7 after (`b856ce6`'s message). Every
   sampled game was replayed by both: "the two replays: 0 of the frame's 456 sampled games refused", 432 in B, 270 in
   C.
4. **Priced and run as ruled.** The calibration (60 of frame A's positions, 6 workers, 1000000 nodes) was timed on
   2026-12-03 at 17:19, before the first oracle stage (`S379_calibration.txt`). Every stage was priced from it before
   launch, and none at four hours or more. Every run was detached, each log ends `S379-ORACLE-DONE`, a watcher was
   armed on each (the running notes quoted above), and none ran beside a rated match (above).
5. **Classified from the raw records.** `S379_classify.py read` printed each reading from the raw records alone, with
   no engine. Each shows the flag matrix, the stratum weights, Wilson intervals on Kish's effective n, Newcombe's
   interval for every loss-against-control and draw-against-control difference, and the share in O.
6. **The readings answer and route.** The readings under `adocs/data/` answer WHEN, HOW and AGAINST WHOM per frame
   (frame C without draws, U4), and print each class's destination by (g). No phase-one candidate exists, so none
   carries a reproduction. The phase-three items are named above for the close-out's triage, and each noise class has
   its reason. DEC-397 reads (6) as holding: (1) O takes no destination under (g), and the readings say what (f)
   tells them to say; (2) part IV carries frame A's O count beside S, as a count and not a class; (3) K and R carry
   counts and intervals and no share, because the method's re-ask asks S, V and L only.
7. **Nothing outside the step moved.** S379's four commits (`565bce4`, `b856ce6`, `43bf0c5`, `19bc864`) and this
   record touch nothing in `src/`, `rating.sh`, `fastchess.sh`, `references.tsv` or the book:
   - `git diff --stat 565bce4 c8d3015 -- rating.sh fastchess.sh references.tsv books/` prints nothing;
   - `src/` was moved in that range only by S368's `5c695bf`;
   - `books/8moves_v3.pgn` hashes to `books/fetch_book.sh`'s pin, `5835239f...`.

   The raw records stay under `.tuning/s379/`, and the archive holding them is in the owner's folder (above). The
   largest file added under `adocs/data/` is 66080 bytes. Of S379's commits, only `b856ce6` changed `tests/`.
   `5c695bf`, `169fdec` and `84d1181` changed it afterwards, for other steps. So the gate of `b856ce6`
   (`.tuning/coord/S379/gate_code.log`, 74 of 74 in each build then) proves nothing about the suite now; the closing
   commit's gate does.

### Not shown, and noted

- No reading prints frame B's or frame C's count of O losses outside S's two-move window. Frame A's is the (f)
  section's.
- The per-game M indicator holds in every frame's control wins (3.4 %, 4.8 %, 3.4 %) and in 8.3 % of frame B's
  screened-in draws with an event. The readings print it beside, and it decides nothing.
- Frame B has 212 sampled losses (its reading, `side.txt` and `events.tsv`). The coordinator's note of 2026-12-04
  16:46 says "211", which is a typo (above).
- Frame C's census names its chesso `chesso-955e1a3`: the claim's engine, rebuilt and shown by S375 to be `0178dd8`'s
  by four gates. The re-ask used the preserved `0178dd8` binary in every frame.
- `touches:` names `S379_reading.txt` and `S379_events.tsv`. The three frames gave three readings, which landed under
  per-frame names, `S379_A_reading.txt`, `S379_B_reading.txt` and `S379_C_reading.txt`. Two files `touches:` does
  not name also landed: `S379_side.txt`, the frames side by side, and `S379_f_analysis.md`, the analysis the rule (f)
  section names by its sha256. The events files are derived from the raw records, so they stay with the runs and go
  to the archive (DEC-235).
