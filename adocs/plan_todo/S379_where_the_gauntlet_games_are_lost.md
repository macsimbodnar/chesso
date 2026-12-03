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
            shows the flag matrix, the stratum weights, Wilson 95 % intervals and the share in "other"; (6) the
            reading under `adocs/data/` answers WHEN, HOW and AGAINST WHOM per frame, and gives every class a
            destination by rule (g): each phase-one candidate with its minimized reproducing position, the UCI
            commands, chesso's answers at `0178dd8` and at HEAD, its rate over ten fresh runs and the statement of
            `adocs/specs.md` or the INV it breaks; each phase-three item by name for the close-out's triage; each
            noise class with its reason; (7) nothing changes in `src/`, `rating.sh`, `fastchess.sh`,
            `references.tsv` or the book; raw records stay under `.tuning/s379/` and are archived per DEC-235;
            every file added under `adocs/data/` is under 20 MB; the fast suite is green in both builds if
            `tests/` changed
touches:    adocs/data/ (S379_census.py, S379_oracle.py, S379_classify.py, S379_calibration.txt, S379_events.tsv, S379_reading.txt), adocs/data/README.md (their rows), tests/ (the driver's stub-engine test) and tests/CMakeLists.txt (its registration), DEV_MANUAL.md (checked; a paragraph only if the scripts are meant for reuse), `.tuning/s379/` (raw records, untracked); tools/error_profile.py only if the coordinator rules option A of choice 1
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
author:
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
(f), which is itself fixed here.

### (a) The frames and the sample

- **Frame A**: `.tuning/s152_gauntlet_20261202_133616/games.pgn`, 10+0.2. **Frame B**:
  `.tuning/s152_second_20261202_175610/games.pgn`, 30+0.6. Both are read only; nothing is written under
  `.tuning/s152_*`. **Frame C** (choice 4): S375's extension games at each control, after S375's last run is read,
  sampled by the same rules and read beside A and B, never pooled with them for a rate.
- The census (b) reads every game of a frame. The oracle reads a sample, drawn with `random.Random(379 + k)` for
  frame k = 0, 1, 2, each stratum's games listed in PGN order:
  - **Losses.** Per anchor, up to 30 of chesso's losses, 15 with each colour; a colour with fewer gives all it has
    and the other fills to 30. The pair results in each run's final table bound the far anchors' losses (for
    Blunder 7.1.0, at most 10 at 10+0.2 and 3 at 30+0.6), so a frame gives at most 243 at 10+0.2 and 223 at
    30+0.6. Priced at 250.
  - **Draws from a won position.** A draw is screened in when, at three consecutive moves of one engine after the
    book, chesso's own score is +150 or more or the anchor's own score is -150 or less. The screen only chooses
    which draws the oracle sees; it concludes nothing. Up to 120 screened-in draws a frame, stratified by anchor in
    proportion. **An audit** of 40 screened-out draws a frame, drawn the same way and scored in full, measures what
    the screen misses; the reading prints that rate with its interval.
  - **Control.** 60 of chesso's wins a frame, stratified by anchor in proportion. The predicates of (e) are
    computed over these games too, so that a pattern common to every game is not read as a cause of losses.
- Rates over a frame are weighted by each stratum's population over its sample; the weights are printed.
- A sampled game is scored from the position before chesso's first move after the book to its last position, as
  `tools/error_profile.py` `analyse_game` does. A screened-in draw is scored from 8 plies before its first screened
  position.

### (b) The census, no engine

A script reads a whole frame and prints, per anchor and colour: wins, draws and losses; terminations; the kinds of
draw (adjudication, threefold repetition, fifty moves, stalemate, insufficient material); chesso's losses on time;
plies; each game's book line (its `{book}` moves); per book line and pairing, chesso's points from the two games of
the pair (0 to 2); and whether frames A and B drew the same book lines (neither run's `config.json` records a seed).

**The clock** is reconstructed: the base time, less the time the PGN records for each own move, plus the increment
after it. It is a reconstruction from fastchess's printed times, and it is checked against the one known forfeit:
Puffin 5.0's loss on time at 30+0.6 (an overrun of 38 ms) must come out below zero at its last move, and no chesso
clock may, since chesso lost no game on time in either run.

**One trap, read and avoided.** fastchess's final table has a `Draw` column that is the share of pairs scored one
point each (the middle pentanomial bin), not of games drawn: Stash v30.0's row reads 23.7 % where 193 of its 668
games, 28.9 %, were draws. The census counts games.

### (c) The oracle

- **Stockfish**, `/usr/games/stockfish` (TOOLCHAIN.md names `Stockfish dev-20260810-5062aee5`; the run records the
  `id name` it answers), one thread, its default hash, `ucinewgame` before each game, **1000000 nodes a position**
  (DEC-030: median depth 21 when measured). Scores are clamped to +/-1000 as `tools/error_profile.py` `CLAMP_CP`
  does; a mate score counts as +/-1000.
- **The tablebase** for five pieces or fewer: the Syzygy 3-4-5 tables under `~/syzygy/`, probed through
  python-chess (TOOLCHAIN.md, "The tablebase, and the venv that reads it"). Its WDL replaces Stockfish's score: a
  win +1000, a draw 0, a loss -1000; a cursed win or a blessed loss counts as a draw, because these games played
  under the fifty-move rule.
- **Confirmation**: two positions of every event, (d)'s P_h and the position after its decisive move, are asked again
  at **10000000 nodes**.
- **It refuses, never defaults.** The driver refuses as `tools/analyse_game.py` `EngineError` does: a position
  answered without one `info` line carrying both a score and a `pv`, or answered only with `lowerbound` or
  `upperbound` lines, stops the run naming the game and the ply. `tools/error_profile.py` `Engine` does not refuse
  today (choice 1).
- **Positions** are built by `build/tools/pgn_to_positions`, the engine's own parser (DEC-023's tool), and again by
  python-chess from the same SAN. A game whose two FEN sequences differ is refused and counted. S348 is open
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
  and the event is class H or U by (e).
- **The window W** is chesso's moves from P_h up to P_l. **The decisive move m_d** is the move in W with the largest
  cost. It is **one error** if its cost is 150 or more and at least half of v(P_h) - v(P_l); otherwise the loss is
  **a slide**.
- **Confirmed**: one error whose cost at 10000000 nodes is 100 or more; a slide whose P_h at 10000000 nodes is still
  -100 or more and whose P_l is still -300 or less.

**A draw from a won position**, mirrored: **P_w** the last chesso-to-move position with v >= +200 (none: the screen's
false positive, counted, no event); **P_d** the first chesso-to-move position after it with v <= +50, or the final
position if the game ended first; W, m_d, one error or slide, and confirmation as for a loss, with +200 and +50 in
place of -100 and -300.

**Recorded per event**: frame, anchor, colour, book line, `ECO`; the move number of m_d; its phase band
(`tools/error_profile.py` `PHASE_BANDS`, on the engine's own phase from the converter's fifth column); its material
class; v, chesso's own score and depth at P_h and at m_d; the anchor's own score at its reply; time used on m_d and the
reconstructed clock before it; chesso's median depth and median time per move in the game; the costs at 1000000 and
10000000 nodes; the tablebase WDL before and after m_d where it applies; the termination.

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
2. **B, from the book.** A loss with no P_h.
3. **U, not confirmed.** The decisive move or the slide is not confirmed at 10000000 nodes.
4. **T, time.** Chesso's reconstructed clock before m_d is under a tenth of the base time: 1.0 s at 10+0.2, 3.0 s
   at 30+0.6.
5. **K, tablebase.** The position before m_d has five pieces or fewer, and its WDL is better for chesso than the WDL
   after m_d.
6. **R, repetition or fifty moves.** A draw that ended by threefold repetition or the fifty-move rule with v >= +200
   at its final position.
7. **M, mate inside the horizon.** The oracle or the tablebase gives chesso a mate in n at P_h or P_w with 2n - 1
   at most chesso's reported depth at that move, and chesso's own score there is not a mate score.
8. **S, unseen then seen.** One error; chesso's own score at m_d is 200 or more above v after m_d; and its own score
   falls by 150 or more within its next two moves.
9. **V, held over-estimate.** Chesso's own score is 150 or more above v at four or more consecutive chesso moves
   ending at m_d (for a slide: anywhere in W), with |v| <= 300 at each.
10. **L, slide.** A slide not in V.
11. **O, other.**

The flag matrix shows each event's full set of predicates, so the precedence hides nothing. **For the control,** the
predicates T, K, M, S and V are computed as per-game indicators over whole games, the same way in the sampled losses
and in the control wins, so the two rates compare.

**Search or evaluation.** Every S, V and L event's decisive position, at most 200 a frame, is asked again of chesso
at 4000000 and at 64000000 nodes and both answers are costed by the oracle, DEC-033's method as `tools/depth_vs_eval.py`
`probe` does it. The share of cost the deeper search removes is printed per class. It describes a phase-three item
and changes no class.

### (f) The rule for adding a category

Once, after frame A is classified and before any event of frame B is: a category may be added when 10 or more events
in O share a predicate written only in the raw record's fields. The predicate is written into this file, with the
time read from `date`, before it is applied. It is applied to every event of every frame, not only to O; it enters
the precedence directly above O; the counts before and after are both printed. If O is still more than a quarter of
a frame's events, the reading says the categories do not describe those losses. Nothing is stretched to fit.

### (g) Where each class goes

- **(i) A defect reachable in play (DEC-171)**, a candidate until it is reproduced. H events with a loss on time, an
  illegal move, a crash or a disconnect; R events where chesso's own score at the repeating or fifty-move move was
  +100 or more, so its own search called the game won and it drew; M events (the recurring hazard: pruning that hides
  a mate); and any event a finding shows breaking a statement of `adocs/specs.md` or an INV, named. A candidate
  carries: its minimized reproducing position (the shortest history from a FEN that still reproduces it), the UCI
  commands with the game's reconstructed clock and Hash 128, chesso's answers at `0178dd8` and at HEAD, the rate over
  ten runs in fresh processes, and the statement or INV it breaks. The coordinator files the step; that step writes
  the failing test and observes it red before any fix (TESTS). A candidate that does not reproduce is (iii), with its
  rate.
- **(ii) A strength item for phase three**: classes S, V, L, K, B, and T without a forfeit, each when its rate in
  losses is above the control's. Listed by name, with counts,
  intervals and the search-or-evaluation share, for the close-out's triage (DEC-384).
- **(iii) Noise**: U; H events that are adjudication disputes, whose rates per pairing go to S380 and beside S377's
  count and are not an engine item; any class whose per-game rate in losses has a Wilson 95 % interval overlapping
  the control wins' rate for the same predicate; a candidate that does not reproduce.

### (h) What the reading prints

Per frame, then the frames side by side:

- **WHEN**: decisive moves by move-number band, phase band and material class, weighted.
- **HOW**: one error against slide; the class counts; chesso's own score against v at P_h and at m_d; its depth
  against its median depth; time used and the clock; the anchor's own score at its reply.
- **AGAINST WHOM**: per anchor and colour, the census's results and pair results, and the class mix with Wilson
  intervals; book lines lost with both colours, with the oracle's v at their book exit; results by `ECO` group
  (letter and first digit).

Every chess statement in the reading names its source: Stockfish at a node count, or the tablebase.

## Cost

**Agent days: 3 to 4.5.** The pre-registration's rulings and the census with its self-test, about 1; the driver,
its stub-engine test and the FEN cross-check, 0.5 to 1; the classifier and the reading, about 1; each phase-one
candidate's minimization, 0.25 to 0.5.

**Machine**, six workers, hours of wall time:

| stage | positions | low | middle | high |
|---|---|---|---|---|
| calibration, before anything else | 60 + 10 chesso re-asks | minutes | minutes | minutes |
| losses, one frame, 250 games | 26250 | 1.98 | 2.87 | 3.71 |
| draws, one frame, 120 screened-in from 8 plies before the screen and 40 audit draws in full | 12600 | 0.95 | 1.38 | 1.78 |
| control wins, one frame, 60 games | 6300 | 0.48 | 0.69 | 0.89 |
| confirmation at 10000000 nodes, one frame, about 310 events, 2 positions each | 6200 at the 1000000 price | 0.47 | 0.68 | 0.88 |
| chesso asked again, one frame, at most 200 | 200 | 0.20 | 0.21 | 0.23 |
| **one frame** | | **4.08** | **5.83** | **7.49** |
| **frames A and B** | | **8.2** | **11.7** | **15.0** |
| frame C, losses only, per admitted anchor, 30 games | 3150 | 0.24 | 0.34 | 0.45 |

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

## Choices left to the coordinator or the owner

**1. The oracle driver.** *Why it is asked:* `tools/error_profile.py` already does most of what (c) needs over a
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

**2. The node limit.** *Why:* it sets every oracle row of the cost table. *Options:* 1000000 (planned; median depth
21 when measured); 500000 (0.83 s mean, median depth 18; halves every oracle row); 3000000 (S018's; about triples
them). *Recommendation: 1000000,* because the sweep only has to find the window, and the decisive positions are
confirmed at 10000000.

**3. Which frames.** *Why:* the owner's bar is read at both controls; the claim is frame A. *Options:* A then B, by
the same rules (11.7 h at the middle figure, four or more day runs); A only (5.8 h); A's losses stage only (2.9 h,
one day run, no control and no draws, so no class can be called noise by rule (g)). *Recommendation: A, then B,*
because a class seen at one control only is a finding about that control, and the definitions do not change between
the two.

**4. Frame C.** *Why:* S375's new anchors sit near 3000, where the interval is decided. *Options:* sample their
losses at 10+0.2 by the same rule once S375 is read (about 0.34 h an admitted anchor at the middle figure), or leave
them out. *Recommendation: include them at 10+0.2,* read beside A and never pooled with it.

**5. Where the oracle stages sit against S126's runs.** *Why:* DEC-387 gives S126's machine runs the first free slot
after S375's reading at 10+0.2. BUGS says a defect reachable in play, once found, is fixed before the next
play-altering change, and S126's verdict is one. *Options:* keep DEC-387's order and give this step the slots S126
leaves (no delay to S126; a defect found later means S126's verdict was taken on a tree that held it, recorded as
such); or put frame A's losses stage, under four hours at the high figure, in the first day slot after S375's last
run (S126 waits that slot; amends DEC-387's order, the owner's to know). *Recommendation: keep DEC-387's order*
unless the coordinator has a free day slot before S126's first run, because the losses stage alone cannot class
anything as noise and its finding would wait for the rest anyway.

**6. The census during a rated match.** *Why:* it costs seconds of CPU, under the census threshold of 120 CPU-s in
any ten minutes. *Options:* run it between runs, or beside a match. *Recommendation: between runs,* because the
machine runs nothing else while a rated match plays, and nothing waits on the census for hours.
