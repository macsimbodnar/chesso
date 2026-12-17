id:         S377
goal:       `rating.sh` and `fastchess.sh` state the resign adjudication fastchess actually implements, and a run's record counts the decisive adjudications that fired without both engines agreeing on the loser
accepts:    (1) the comments above the adjudication line in `rating.sh` and in `fastchess.sh` say what the installed fastchess does with `twosided=true` (both engines' scores large in magnitude for `movecount` moves each, then the mover's own negative score), each traced to the fastchess source at the installed commit by file and symbol, and no longer claim the engines must agree; `DEV_MANUAL.md` the same wherever it repeats the claim; (2) a script under `adocs/data/` or `tools/` reads a run's PGN and counts decisive adjudications in which some engine's last three scored moves do not all show 400 or more against the eventual loser, per pairing, with a self-test on planted games; (3) run over S152's two PGNs it returns the audit's counts (5 of 4721 at 10+0.2, 4 of 4613 at 30+0.6) or the difference is explained from the games; (4) the fastchess argument lists of both scripts are byte-identical to their parents' (no A/A owed, DEC-143), shown by a diff; (5) the fast suite is green in both builds
touches:    rating.sh, fastchess.sh, DEV_MANUAL.md, one new reader script and its test
excludes:   changing the adjudication settings, the fastchess version or a patch to it (each a harness change with its A/A, and the owner's if it is a dependency); re-scoring any game of a recorded run; S152's reading, which the nine games cannot move
decisions:  DEC-143, DEC-171, DEC-385
closes:     2026-12-03_claim-F03
blocks:
paused_by:
author:     Opus 5.5 subagent, briefed by the coordinator: written 2026-12-17 on `a2287f68` in `chesso-s377`
done:       2026-12-17 -- on `a2287f68` (S371's tree): (1) both scripts' comments and two `DEV_MANUAL.md` paragraphs state `twosided=true` as fastchess `daa3ea2` implements it, by `ResignTracker::update`, `ResignTracker::resignable` and `Match::adjudicate`; (2) `adocs/data/S377_agreement.py`, its self-test red on a stub (4 FAIL), green, three mutants each killed by a planted game, registered as `test_s377_agreement`; (3) 5 of 4721 and 4 of 4613, the audit's counts, `S377_agreement.txt`; (4) both scripts' fastchess argument lists byte-identical to `a2287f68`'s in the sandboxes, three modes and two; (5) the landing commit is made only on a green `tools/gate.sh`, which runs TESTS in both builds and the format check on the tree it holds

## Why

`adocs/audit/2026-12-03_claim.md`, finding F03: the scripts say a resign "needs both engines to agree"; the
installed fastchess checks only that both scores are large, of either sign, and then the side that just moved loses
on its first negative score. Nine decisive adjudications of S152's 12024 games fired without three moves of
agreement; in all nine both engines' final scores agree with the result. The finding also qualifies the closure of
`2026-09-10_adversarial-F04`: it holds in effect and not by the property it was closed on.

**Reach (DEC-171).** No game of a recorded run is shown wrong. A filler. Both scripts are pinned by S375's runs, so
it lands after S375's last run, with S371.

## Work

2026-12-17 from 12:42 CET, on `a2287f68`: no compile and no ctest, the machine held by others. Script tests on stubs
and the reader by hand, at `nice -n 10`.

**What the source does.** fastchess `alpha 1.8.1 20260720-daa3ea2`, read at `daa3ea2` in `/home/max/ws/fastchess`.
`ResignTracker::update` in `app/src/matchmaking/match/match.hpp`, under `twosided_`, adds one to a single counter for
each ply whose mover's score is a centipawn score of 400 or more in magnitude, or any mate, and zeroes it otherwise.
`Match::playMove` in `match.cpp` feeds it the mover's `lastScore()` after each move and calls `invalidate` when there
is none. `ResignTracker::resignable` holds at `move_count_ * 2` plies in a row. `Match::adjudicate`, called at the
start of the next turn with the engine that just moved as `us`, then gives that engine the loss when its own last
score is below zero, and writes `"{} wins by adjudication"` (`ADJUDICATION_WIN_MSG`) for the side to move. The signs
of the two engines' scores are never compared.

**(1)** `rating.sh`: the opening paragraph's "a resign needs both engines to agree for movecount moves" replaced by
the rule above and the weaker sense in which a scale cannot trigger one alone; "THE SENTENCE ABOVE BECAME TRUE ON
2026-09-13" replaced, since agreement never did. `fastchess.sh`: "`twosided=true` makes a resignation need *both*
engines to agree for `movecount` moves" replaced by the rule. `DEV_MANUAL.md`: the paragraph that opened "A
resignation needs both engines to agree" and the rating paragraph's "the flag that provides it". The tests' comments
(cases 6 and 18) say "two-sided", fastchess's own word, and claim no agreement: unchanged.

**(2)** `adocs/data/S377_agreement.py`, stdlib, its PGN parsing imported from `tools/error_profile.py`. Eight
planted games, each read otherwise by a reader counting by another rule (the self-test's comment lists them). Red on
a stub `count` returning nothing: 4 FAIL. Green: 0 failures, 0.04 s. Mutants, each killed: `agrees` taking fewer
than three scored moves (game 4), unscored plies read as 0 (game 3), the first ply always White's (game 7, the FEN).

**(3)** Over S152's two `games.pgn`, sha256 in `S377_agreement.txt`: 5 of 4721 at 10+0.2, all against Nawito 22.07;
4 of 4613 at 30+0.6, 3 against Nawito and the FabChess game the audit quotes, round 953, chesso's last three
+4.25, +5.57, -12.42. The audit's counts; no difference to explain. In all nine each engine's last score has the
result's sign.

**(4)** fastchess.sh: `tests/test_fastchess_script.sh` case 40's sandbox, a scratch copy that also runs `a2287f68`'s
script in the same sandbox and mode: full, fast and nonreg identical, 45 arguments each. rating.sh: case 21 with
`a2287f68`'s script as the third argument: bracket and rated identical, 43 arguments each. All 41 cases of the
fastchess test and the whole rating test pass on this tree.

**Outside the step.** `adocs/testing_strategy.md` still says "a resign needs both engines to agree", citing
`rating.sh`'s header; and `S124_adjudication.py`'s docstring with the readings `S124_adjudication.txt` and
`S126_adjudication.txt` say "both report 400 cp or more against one side". The last three are records, left as they
are; the first is the coordinator's to place.
