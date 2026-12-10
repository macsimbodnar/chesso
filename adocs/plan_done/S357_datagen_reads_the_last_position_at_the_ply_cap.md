id:         S357
goal:       a game `datagen` stops at its ply cap has its last position read, so a mate or a stalemate on the last allowed ply is scored as what it is and not as the cap's draw
accepts:    (1) a failing test first, seen red: a game stopped by `--max-plies` on a position with no legal move records the result the rules give, where at `81db9a3` the loop plays its last move and stops, `terminal_result()` never reads that position, and the game is scored 0.5; the position comes from the engine's own generator, never from a hand-tracked board; (2) the recorded corpora are counted for it by a script under `adocs/data/`: the games that ended at the cap are the upper bound on the affected (S122's regenerated corpus: 397 of 150000), and the step file says what the corpora cannot show; (3) for a fixed seed and a run in which no game reaches the cap, `datagen`'s output is byte-identical before and after, shown by `sha256sum`; (4) `DEV_MANUAL.md` follows; both gated builds green; no `src/` change, `No functional change`
touches:    tools/datagen.cpp, tools/datagen_rules.hpp, tests/test_datagen.cpp, tests/CMakeLists.txt, adocs/data/S357_count.py, adocs/data/S357_count.txt, adocs/data/README.md, DEV_MANUAL.md
excludes:   the cap's value; the resignation and draw adjudication rules; regenerating any corpus; the engine
decisions:  DEC-171, DEC-349, DEC-371
closes:
blocks:
paused_by:
author:     coordinator (Claude Opus 5.5); implementer: one Opus 5.5 subagent
done:       2026-12-10 -- (1) `tests/test_datagen.cpp`'s suite "datagen: the ply cap", four cases, red on `dd73741` plus the loop move without the fix's lines (`CHECK_EQ( 0.5, 1 )`, `CHECK_EQ( 0.5, 0 )` at cap 1, 11 of 12), green with the read after the loop in `play_game()`; planted mutants killed: a no-move position at the cap read as mate, one move past the cap, and `seen` told of the stop position; (2) `adocs/data/S357_count.py` over the corpus and sample runs: S122's corpus 397 of 150000 games at the cap, re-derived, S122's sample 26, S126's two samples 48 and 27, S331's 5, an upper bound, no row being marked as the stop position and one with no legal move never a row; (3) 48 games on seed 2027357000, none at the cap, every output file the same sha256 as `dd73741`'s, and the same at `--max-plies 30` with all 48 capped, both on round two's tree; (4) `DEV_MANUAL.md` follows, `MANUAL.md` needs nothing; 99 of 99 fast tests in `build` and `build-tune`, format clean, on `93bc7e3c` (round one's gate: `GATE-DONE 4586026 (no functional change)` on `143cdda1`); no `src/` change. No Debug self-play: no `make_move`, generator or search change. Implemented by an Opus 5.5 subagent.

## Why

Found by S352's implementer, 2026-12-01, out of that step's scope. S352 puts the rules in their order (no legal
move before the fifty-move clock); this is the neighbouring hole: the last position of a capped game is never
asked whether it is over. Filler under DEC-171: `datagen` is not reachable in play or on the UCI surface. S126's
corpus treats the 397 cap-drawn games as DEC-371 (8) and its amendments say, so the refit does not wait on this step.

## 2026-12-10: the seam, the read, and what the corpora can say (Opus 5.5 subagent, briefed by the coordinator)

Every run below is in the worktree `chesso-s357` or in a scratch clone of it under its `.tuning/s357/`, `before`,
checked out at `dd73741` (the tree the step starts on) and built Release without a compiler launcher.

**The seam.** The game loop was the body of `play_games()` in `tools/datagen.cpp`, out of a test's reach. It is now
`play_game()` in `tools/datagen_rules.hpp`, a template taking the search as `turn(game, &result)` (the move to play, or
0 to stop, setting `result` when it adjudicates) and the recurrence bookkeeping as `seen(recurred)`. `datagen.cpp`'s
loop body moved into those two lambdas with four changes: `played` in place of `&game`, which is the same pointer;
`break` after a search with no move and after adjudication became `return 0`; `result =` at adjudication became
`*result =`; and `make_move()` moved into `play_game()`, called on the move `turn` returns. Weighed and not taken: a
function scoring a stopped game alone, `result < 0 ? terminal_result(game) : result`, which is smaller but leaves the
loop's stopping at the cap untested; `play_game()` tests that, and no test checks that `datagen.cpp` calls either
function; and a test
running the `datagen` binary on a seed found to end a game on a mate at a small cap, a golden that moves with every
engine change (DEC-142), the road S331 and S352 refused.

**The fix**, one line after the loop: a game the loop left without a verdict has the position on the board read by
`terminal_result()`; a game still without a verdict is the cap's 0.5. Round one guarded the read with `ply ==
max_plies`; round two drops the guard (below). `seen` is not told of that position, so the `repetition:` line and
`--games-out`'s recurrence column count the positions they counted before; the line's won and lost counts follow the
corrected result of a game that recurred and stopped on a mate at the cap. Telling `seen` would be a second change
to S331's counts, left out, and round two's case holds it.

**Red, observed** (accept (1)). The clone at `dd73741` took the staged diff and then lost the fix line again (`git apply
-R` of the one-hunk fix diff, the header then `cmp`-equal to the seam alone), so the red tree is the starting tree plus
the seam and the new cases. `tests/test_datagen.cpp`, suite "datagen: the ply cap", three cases:

```
TEST CASE:  a mate the cap stops on is the mating side's
DEEPEST SUBCASE STACK REACHED (DIFFERENT FROM THE CURRENT ONE):
  White mates
test_datagen.cpp:382: ERROR: CHECK_EQ( result, white_result ) is NOT correct!
  values: CHECK_EQ( 0.5, 1 )
  logged: max_plies := 1
  Black mates
test_datagen.cpp:382: ERROR: CHECK_EQ( result, white_result ) is NOT correct!
  values: CHECK_EQ( 0.5, 0 )
  logged: max_plies := 1
[doctest] test cases:  11 |  10 passed | 1 failed | 0 skipped
```

Only the cap at the mating move is red; the same mates with the cap one past them, the stalemate at the cap and the
live position at the cap hold on both trees. Datagen records a stalemate and a cap draw alike, 0.5 in the result
column and nothing else apart, so the stalemate case pins the value and does not tell the two apart. The mates are
S352's two positions (`adocs/data/S352_positions.txt`); the stalemate is `tests/assets/test_jsons/stalemates.json`'s
first, `k7/1R6/2K5/8/8/8/8/8 b - -`, reached from `k7/8/2K5/8/8/8/8/1R6 w - - 0 1` by the rook from b1 to b7. In
each case the test asserts its precondition with the engine's parser and generator: for the mates and the stalemate,
legal moves before the move, none after, check or no check by `is_check()`, and for the stalemate the FEN the move
reached; for the live position, legal moves after the cap's two moves and no verdict. Two mutants planted one at a
time into the fixed header in the clone, each killed: the cap's read scoring any position with no legal move as a mate
(the stalemate case, `CHECK_EQ( 1, 0.5 )`), and the loop playing one move past the cap (the live case,
`REQUIRE_LT( 2, 2 )`, a third move asked for); the header `cmp`-equal to the staged one after.

**Green** (accept (1), (4)): `test_datagen` 11 of 11 in the worktree's `build/`. On the staged tree `143cdda1`, the TESTS command as `AGENTS.md` states it, 02:48 to 03:05: `100% tests passed, 0 tests failed out of 99` in `build` and in `build-tune`, `./clang-format.sh --check` exit 0. Then `tools/gate.sh --message` with the commit draft on the same tree: the same two lines and `GATE-DONE 4586026 (no functional change)`, exit 0. The stamp below is written after the gate, so the final tree differs from `143cdda1` in this file alone.

**Accept (3), byte-identical where no game reaches the cap.** `datagen --out pool.tsv --leaf root,qs,pv --games 48
--nodes 5000 --threads 1 --seed 2027357000 --games-out games.tsv`, one thread so the row order is the games' own, by
the clone's `dd73741` datagen and the worktree's: `pool.tsv.root`, `.qs`, `.pv` and `games.tsv` each the same sha256
(`b2fdcffb...`, `029b0dbf...`, `9df28c2c...`, `4c54c099...`), the closing lines the same, and `S357_count.py` over
each run's log: 0 of 48 games stopped at the cap. The same command with `--max-plies 30`, by `dd73741`'s datagen,
the seam's alone and the step's: 48 of 48 games stopped at the cap, every file the same sha256 in all three, so none
of those games stopped on a mate. So the seam changes nothing even at the cap, and the read changes no label where the
position the cap stops on is not a mate. The `dd73741` datagen's sha256 is `6a2db88e...`, the one S126's second sample froze.

**Accept (2), the corpora** (`adocs/data/S357_count.py`, `adocs/data/S357_count.txt`). A game played every move the
cap allows when its games-file end ply is its first ply plus `--max-plies`: the loop stops on the cap only after a
move, and every other stop comes before one. Over the corpus and sample runs, every `*.log` under `.tuning/` whose
`command   datagen ... --games-out` line books 2400 games or more (the 107 others book 64 or fewer, smoke runs and
the review's): **S122's regenerated
corpus, 397 of 150000** (0.26 %), re-derived and equal to DEC-371's figure; S122's side sample 26 of 12000; S126's two
samples 48 and 27 of 12000; S331's measurement 5 of 2400; every one scored 0.5. `--max-plies` is named by none of the
five commands; the default was 400 at each commit whose datagen ran them (`git show <c>:tools/datagen.cpp`). S082's
pool, S083's corpus's, has no games file and is not counted.

**What the corpora cannot show:** whether any of those games' last position was a mate or a stalemate. No row is
marked as the position a game stopped on, and no run writes the move that reached it or a move list. A `qs` or `pv`
row can name that position as a leaf past a sampled one (the review found 16 `qs` and 11 `pv` rows doing so at cap
30), but a stop position with no legal move is never a row: the cap asks no search there, so it is no root row, and
the walks refuse it (`rules_decide()` in `src/leaf_walk.cpp`, its last line, refused at the walk's two
`LEAF_TERMINAL` returns), so it is no `qs` or `pv` row. So each count is an upper bound on the games scored 0.5 on a
mate, not a count of them. A replay from each game's last root
row, `S352_count.py`'s form, could narrow S122's 397 and was not run. S126's preparation already drops the 397 from the
corpus it fits on (DEC-373 (2), `adocs/data/S126_filter.py`).

**DOCS.** `DEV_MANUAL.md`'s datagen section: what ends a game now says the cap is scored 0.5 unless the rules end the
game on the position the last move reached, and a paragraph says what S357 changed, where the loop now lives and the
count. `MANUAL.md` names neither `datagen` nor `--max-plies` (grep) and needs nothing. `specs.md` does not state how a
datagen game ends. No `src/` file is touched: `No functional change`.

## 2026-12-10: round two, after the fast check (Opus 5.5 subagent, briefed by the coordinator)

The fast check (the reviewer's runs, not this agent's) found the code fit and the wording not. Changes, each on the
coordinator's ruling:

**The guard dropped (N2).** The read after the loop is now `if (result < 0.0) { result = terminal_result(game); }`,
`ply` declared in the `for` again. The loop's exits, and what each leaves: (a) a verdict at the top of an iteration,
`result >= 0`, and the read is skipped; (b) `turn` returning 0, either after adjudication with `*result` set, read
skipped, or after a search with no move, `result` still the -1 that iteration's `terminal_result()` gave, on a board
the search left as it found it; (c) `make_move()` refusing, whose one refusal, the history guard in
`make_move_impl()` (`src/bitboard.cpp`, `return false` before the first history write), changes nothing on the
board. In (b) and (c) the read is of the position the loop has just read, with the same history, so it answers -1
again and the game is 0.5, as with the guard; (d) the loop's `max_plies` moves played, the fix. Run against
`dd73741` on round two's tree (`.tuning/s357/r2.log`), the datagen built from the worktree (sha256 `23627b81...`):
the no-cap run, 0 of 48 capped, and the `--max-plies 30` run, 48 of 48 capped, each give `pool.tsv.root`, `.qs`,
`.pv` and `games.tsv` the same sha256 as `dd73741`'s (`b2fdcffb`, `029b0dbf`, `9df28c2c`, `4c54c099`; `4df8b894`,
`af2a0e03`, `a726c347`, `b858b8a0`), the logs the same past the binary line.

**`seen` held by a case (N1).** "seen is told of the positions before a move, not the stop": the knights' shuffle
from the start position, cap 4, the stop position on the board a second time (`classify_repetition()` says
`ONCE_PRE_ROOT`); the test's own `seen` records four calls, all `false`. The reviewer's mutant Mg, `seen` told of
the stop position, planted into the shipped header in the clone: `CHECK_EQ( recurrences, std::vector<bool>{false,
false, false, false} )` fails, 11 of 12 cases pass; the shipped header 12 of 12.

**Red again on round two's tree.** `dd73741` plus round two's `tools/` and `tests/` diff less the fix's lines
(header `cmp`-equal to the shipped one without them): `CHECK_EQ( 0.5, 1 )` and `CHECK_EQ( 0.5, 0 )` at
`max_plies := 1`, `test_datagen.cpp:389`, 11 of 12 cases pass.

**Words.** "No run writes the position a game stopped on" was false (B1): the reviewer found `qs` and `pv` rows
naming it. Corrected in `DEV_MANUAL.md`, `S357_count.py`'s docstring and output, and this file: no row is marked as
the stop position, and one with no legal move is never a row. `S357_count.txt` is regenerated whole by one script
(the command is in the checks file), its selection now stated (B2): every `*.log` under `.tuning/` whose `--games-out`
command books 2400 games or more. The `repetition:` line's won and lost counts follow the corrected result (N4).
`tools/datagen_rules.hpp`'s comments cut to the `turn` contract and the fix's (N5); `DEV_MANUAL.md`'s long line
wrapped (N6); three sentences above made to say what the diff and tests show (N7), and the new suite's header in
`tests/test_datagen.cpp` the same; `tests/CMakeLists.txt`'s comment on `test_datagen` says what the suite plays
(N8), its only change there.

**Green, round two.** On the staged tree `93bc7e3c`, the TESTS command as `AGENTS.md` states it, 03:56 to 04:11:
`100% tests passed, 0 tests failed out of 99` in `build` and in `build-tune`, `./clang-format.sh --check` exit 0. No
`tools/gate.sh` from this agent in round two: the coordinator's runs at the close. The stamp below is written after
that run, so the final tree differs from `93bc7e3c` in this file alone.
