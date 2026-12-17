id:         S351
goal:       a `position` command whose base token is neither `startpos` nor `fen` leaves the board as it was and says so, and never applies its moves to the previous position
accepts:    (1) `tests/test_audit_position_unknown_base.cpp`, red at `d10092f`, is registered under the fast label and green: after `position startpos moves e2e4`, `position startpoz moves e7e5` leaves the position after 1. e4 and prints one `info string` naming the token; (2) the same for a `position` with no base at all and for `position fen` with a refused FEN followed by `moves`, each read and either shown already safe or fixed here; (3) `specs.md` and `MANUAL.md` describe the behaviour before `test_uci_surface`'s golden is refreshed, if it moves at all (SURFACE); (4) `chesso bench` unchanged; both gated builds green; the Debug binary self-plays four rounds with no `Assertion` (DEC-141)
touches:    src/chesso.cpp, tests/test_audit_position_unknown_base.cpp, tests/CMakeLists.txt, tests/test_uci_surface.cpp, adocs/specs.md, MANUAL.md, adocs/plan_todo/S398_s380_stage_run_waits_through_check.md
excludes:   any other command's parsing; tabs, which are S354's
decisions:  DEC-171, DEC-141
closes:     2026-12-01_adversarial-F05
blocks:
paused_by:
author:     Opus 5.5 subagent, briefed by the coordinator: written and checked 2026-12-05 on `f77fd16`; carried onto `a68d02b9` on 2026-12-16 by a second Opus 5.5 subagent
done:       2026-12-17 -- on `a68d02b9` with this tree (`chesso-s351b`): the red again first, `src/chesso.cpp` as at `a68d02b9` (unchanged since `d10092f`) and the seven-case file registered, 5 of 7 cases and 14 of 96 assertions red, e7e5 played on the board after 1. e4, the refused-FEN and accepted-form cases green; then green, 7 of 7 and 103 of 103; the TESTS command in both builds with `CLANG_FORMAT_MAJOR=22`, exit 0, 108 of 108 fast entries in each, no skip, format clean; `chesso bench` 4299093, the parent's (`a68d02b9` built from `git archive`: 4299093); `tools/search_bench.py` identical nodes and best moves against that binary at depths 9 and 12 (INV-6); Debug self-play four rounds at 4+0.04, concurrency 8, 8 games, 0 `Assertion`, 0 `disconnect`, 0 refusals over 1083 `position fen` lines (accept (4)); the guard's three hand mutants each killed by the new test (M1 4 cases red, M2 3, M3 1, at the seventh case's order check); `tools/gate_extra.sh` not run, plan.md's once over part II's `src/` fillers, and DEC-141 binds this step by accept (4) only; `MANUAL.md` changed before `test_uci_surface`'s golden (+2 templates), the `specs.md` paragraph with the coordinator; `DEV_MANUAL.md` checked, no change; S398 carried in `plan_todo/`; the coordinator's fast check read four rounds

## Why

`adocs/audit/2026-12-01_adversarial.md`, F05, observed: `position startpoz moves e7e5` after 1. e4 gives the position after 1. e4 e5. No GUI or
harness sends an unknown base, so this is filler under DEC-171, but a mistyped command should not move the board.

## Work

**The shortcut tokens, read from the code.** `command_position()` in `src/chesso.cpp` loads a base for `startpos`,
`fen` and seven shortcuts: `mate2w`, `mate2b`, `3frep`, `kiwipete`, `killer`, `blocked`, `fine70` -- the list
`expected_position_tokens` in `tests/test_uci_surface.cpp` already holds, and the table in `MANUAL.md`'s
"Non-standard position shortcuts". `empty` left with S223 (DEC-197). Tokens compare case-sensitively; UCI.txt makes
only option names case-insensitive.

**The red, first.** `command_position()` is unchanged between `d10092f` and `f77fd16` (`git diff d10092f f77fd16 --
src/chesso.cpp` is empty), so the audit's red was re-observed at `f77fd16`: the audit's file registered as it stood,
built, `ctest -R test_audit_position_unknown_base` failed 2 of 3 assertions, both on the board after 1. e4 e5
(`rnbqkbnr/pppp1ppp/8/4p3/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2`) where the board after 1. e4 was asked for, the
precondition green. The finding's reason: the unknown token fell through every `if` in the loop and the `moves` branch
then played e7e5 on `game` as it stood.

**A first version, withdrawn.** The first version of the fix refused every line in which a token before `moves` was
no base. The coordinator's Tier-1 fast check measured it against a binary built from `f77fd16` and found no code bug,
but a new rule no decision records, against this step's `excludes:` -- it refused lines the engine had always played:

- `position fen <F> junk moves e7e5`: loaded F and played e7e5 (what the sender named; UCI's "ignore it and try to
  parse the rest of the string") -- refused, old board;
- `position startpos<SP><TAB><SP>moves e2e4`: the board after 1. e4 -- refused, echoing a raw tab;
- `position startpos moves<TAB>e2e4`: the start position -- refused;
- `position fen <F><SP><TAB>moves e7e5`: F -- refused.

The coordinator's ruling of 2026-12-05 withdrew it and set the narrower rule below. The first version is kept as the
accepted-form case's mutant (Teeth).

**The rule, as implemented.** A `moves` list is never applied to a board the line did not load. A line is refused --
the game untouched, one `info string` -- exactly when it reaches `moves`, or its end, with no base loaded. A token
that is no base is otherwise ignored, before or after the base, silently, as at `f77fd16`, and a line that loads a
base behaves as it did there. A refused FEN stays S176's. The refusal names the first token that was no base, as
`<token>, not a base`; with none, it is `moves, no base given` or, for a bare `position`, `(none), no base given`.

**The fix, as carried onto `a68d02b9` (2026-12-16).** In `command_position()` in `src/chesso.cpp` the shortcut
`if`s, `fen` and `moves` become one `else if` chain, equivalent to the separate `if`s since no token matches two of
them; its last branch records the first token that is no base in `first_unknown` and otherwise ignores it.
`load_base` sets `base_given` on a load. The `moves` branch, reached with `base_given` false, records `moves` in
`unbased_at` and leaves the loop; after the loop, a line with `base_given` false prints one line -- `<first_unknown>,
not a base` when a token that is no base was seen, else `<unbased_at>, no base given`, `unbased_at` starting at
`(none)` -- and returns before `commit_position_base()`, so `initial_position` and `still_in_opening` are untouched.
A bare `position` prints `(none), no base given` where it already returned, before `stop_and_join_search()`, so a
running search is left alone as before. A bare `position moves ...` is not an accepted extension (the audit asked):
UCI.txt's form is `position [fen <fenstring> | startpos ] moves ...`, and accept (2) asks for it refused.

What changed from the 2026-12-05 form, and why, all inside this step's own lines: that form printed through two
new lambdas, `refuse_base` and `refuse_unbased`, written before `DEV_MANUAL.md`'s fifteen rules for `src/` (DEC-408,
2026-12-10), whose rule 6 allows no lambda but a thread's body; the two are gone and the refusal is the one block
after the loop. `refuse_base` also restored `game = previous`, a restore its own record called untestable (its
mutant survived by construction): with no base loaded no move has played, a `fen` that does not load returns on
its own, and a shortcut that fails `load_position()` puts the whole game back itself, so the restore is dropped
under rules 8 and 12 and a one-line comment states why. The comments this step adds are brought to rule 10: one
to three lines, no step, decision or audit id, no history. The lambdas `refuse_moves` and `load_base` were there
before the step and stay (rule 6 is the refactor's; S454 and its successors). The behaviour is meant to be the
2026-12-05 form's line for line; part two proves it on the same test file, unchanged.

**The forms of accepts (1) and (2), read on the binary at `f77fd16` and after the fix** (each from `position
startpos moves e2e4`, then `fen`):

| line | at `f77fd16` | after S351 |
|---|---|---|
| `position startpoz moves e7e5` | e7e5 played, nothing said | refused, `info string refused [position] startpoz, not a base`, board after 1. e4 |
| `position Fen 4k3/8/8/8/8/8/8/4K3 w - - 0 1 moves e7e5` | `Fen` and the six fields dropped one by one, e7e5 played, nothing said | refused, `... [position] Fen, not a base`, board after 1. e4 |
| `position moves e7e5` (no base) | e7e5 played, nothing said: F05 with no token to misspell | refused, `... [position] moves, no base given`, board after 1. e4 |
| `position` (nothing after it) | already safe: `return false` before anything, board kept, nothing said | refused, `... [position] (none), no base given`, board kept |
| `position fen 4k3/8/8/8/8/8/8/4K3 x - - 0 1 moves e7e5` | already safe: `... [position fen] ..., does not load`, board after 1. e4 | unchanged, one line |
| `position fen 4k3/8/8 moves e7e5` | already safe: `... [position fen] 4k3/8/8, fewer than four fields`, board after 1. e4 | unchanged, one line |

**The tab forms** (S354's; they must behave here as at `f77fd16`). The reviewer's eight lines, each in a fresh
process of the binary built from `f77fd16` and of this step's, from `position startpos moves d2d4`, then `fen`,
`isready` and `go depth 1` (`F` is the engine's own `fen` after 1. e4):

| line | verdict |
|---|---|
| `position fen F junk moves e7e5` (no tab; the stray token) | identical: F with e7e5 played, `bestmove d2d4` in both |
| `position startpos<SP><TAB><SP>moves e2e4` | identical: board after 1. e4, `bestmove e7e5` |
| `position startpos moves<TAB>e2e4` | identical: start position, `bestmove e2e4` |
| `position fen F<SP><TAB>moves e7e5` | identical: F, `bestmove e7e5` |
| `position startpos<TAB>moves e2e4` | **board and bestmove identical, a refusal line added**: the line's two tokens, `startpos<TAB>moves` and `e2e4`, are neither a base, so it loads none; `f77fd16` kept the board in silence, S351 keeps it and prints `info string refused [position] startpos<TAB>moves, not a base`, the tab raw |
| `position<TAB>startpos` | identical: no command, board kept, `bestmove d7d5` |
| `position startpos moves e2e4<TAB>e7e5` | identical: S210's `does not parse` refusal, board kept |
| `position fen <F with a tab before its side to move>` | identical: S176's `does not load` refusal, board kept |

Nothing a harness here sends changes: the Debug self-play's `position fen ... moves ...` lines drew no refusal (Proofs).

**The test.** `tests/test_audit_position_unknown_base.cpp` keeps the audit's case verbatim and adds five. Two helpers
start from the board after 1. e4. `check_refused` first shows that `position startpos moves e2e4 e7e5` plays and
moves the game, so a refused line that played its list on the old board would show. It then requires exactly one
`info string` line, the expected one, and the game exactly as it was: FEN, key, history length and every history
entry's fields, which is what `classify_repetition()` reads. `check_accepted` takes the game the plain form of the
same position leaves -- first required to play silently and to move the game -- and requires the line silent and on
that game; no FEN is written by hand. Cases:

- the unknown base, refused: misspelled and miscased with `moves`, and `position startpoz` alone;
- no base, refused: `position moves e7e5`, bare `position`;
- the refused FEN followed by `moves`, already safe and pinned: does not load, fewer than four fields, the king rule;
- the accepted forms, each on its plain form's game: `position startpos moves` and `position fen F moves` with empty
  lists; `position kiwipete moves e2a6` against `position fen <KIWIPETE_POS> moves e2a6`; `position startpos fen F`
  (two bases: F, the last, as at `f77fd16`); `position fen F junk moves e1d2`; `position startpos junk`; `position
  junk startpos moves e2e4 e7e5`; a trailing `\r`;
- the next command: `fen` prints the board after 1. e4 after the refusal, and the `bestmove` of a following `go
  depth 1` plays after 1. e4 and is refused after 1. e4 e5, both by the engine's own `position` legality check.

Registered under `fast` beside `test_audit_go_infinite`.

**Teeth, 2026-12-05 on `f77fd16`, the first form.** Three reference runs of the final test file, `src/chesso.cpp` swapped and the test target rebuilt each
time:

- at `f77fd16`'s `src/chesso.cpp`: 4 of 6 cases red, 13 of 95 assertions; green are the refused-FEN case and the
  accepted-form case, which pin what the engine already did;
- at the first, withdrawn version: 1 of 6 red, 6 of 95 assertions, all in the accepted-form case -- `position fen F
  junk moves e1d2`, `position startpos junk` and `position junk startpos moves e2e4 e7e5` each refused (`junk, not a
  base`) and left on the board after 1. e4. That is the accepted-form case's mutant, and it is killed;
- at the 2026-12-05 form of the fix: 6 of 6, 95 of 95.

Not a pruning, reduction or extension rule, so no `tools/mutation_check.py` run is owed (DEC-141 (2)).

**SURFACE.** `MANUAL.md`'s paragraph after the `moves` refusal block states the rule ("A `moves` list is never applied
to a board the line did not load") and the two shapes. The `specs.md` paragraph is in the hand-back for the
coordinator, to land in the same commit. Only then did `test_uci_surface`'s golden move: `expected_refusal_templates`
gains `info string refused [position] <token>, not a base` and `info string refused [position] <token>, no base
given`, as S176, S209, S210, S223 and S194 each added theirs. Both are still printed under the narrowed rule
(`position startpoz moves e7e5`, `position moves e2e4`, re-derived from the binary). `expected_position_tokens` does
not move. Its `position empty` check still holds: `empty` loads nothing and moves nothing, and is now refused out
loud.

**Documents.** `MANUAL.md` changed (above). `DEV_MANUAL.md` checked: it names no `position` refusal and no fast-test
list this step changes; no change.

**Found beside it.** `test_s380_stage_run` failed once in the first round's first gate run, under load: its wait for a
launch to reach S380's ledger ran out and an unguarded read crashed. Filed as S398 in `plan_todo/`.

**Proofs at `f77fd16`, 2026-12-05, on the first form (history; part two re-takes each on `a68d02b9`).** `chesso bench` 4586026, the parent's (`f77fd16` built from `git archive` in a scratch
directory: 4586026). `tools/search_bench.py` against that base binary: identical at depth 9 (25473 / 127664 / 34197,
`c3d5` / `e2a6` / `d7c8q`) and depth 12 (94541 / 353715 / 409231, `c3d5` / `e2a6` / `d7c8r`) -- INV-6. Both gated
builds 79 of 79 on the `fast` label, no skip, format check clean (`CLANG_FORMAT_MAJOR=22`, DEC-146).
`tools/plan_prose_check.py` in its five modes, and `--prose`, `--citations` and `--touches` on this file and S398's,
all exit 0 with nothing flagged; `tests/test_plan_citations.py` 20 tests OK. Debug self-play (DEC-141): four rounds at
4+0.04, concurrency 4 rather than DEV_MANUAL's 8 because another agent was compiling, 8 games, 0 `Assertion` in the
trace log and the output, 0 `disconnect`, 0 time losses; 1458 `position fen ... moves ...` lines from fastchess, none
refused. `tools/gate_extra.sh` with `OUT` unset (S381) and `JOBS=8`: `GATE-EXTRA-DONE 6 stages 2061 s`, the
sanitizer's `fast` label 79 of 79 (the new test included) and its bench `INV-6 across builds: both 4586026 nodes`,
both clang builds 79 of 79. The first round's readings on the withdrawn version (gate 79 of 79 twice, bench and
search_bench identical, self-play 0 `Assertion`, `GATE-EXTRA-DONE 6 stages 2516 s`) are superseded by these.

**Carried onto `a68d02b9`, 2026-12-16 (part one, text only: the machine was held by another step's runs).**
The hand-back `S351.diff` matched its sha256 and the worktree `/home/max/ws/chesso-s351` (staged and unstaged, against
`f77fd16`) byte for byte. A detached worktree at `a68d02b9` took it by `git apply --3way --index` with no conflict:
`tests/CMakeLists.txt` and `MANUAL.md` had moved on main since `f77fd16` (S418's `-B`, S126's timeout block; the
option table) but not near either hunk, and `src/chesso.cpp`, `tests/test_uci_surface.cpp` and
`tests/test_audit_position_unknown_base.cpp` had not moved. S398's step file is carried and brought to today's
`tests/test_s380_stage.py`. `touches:` now names `tests/test_uci_surface.cpp` whole and S398's file, which the first
form's stamp listed as gaps. `clang-format-22 --dry-run --Werror` over the three touched C++ files: clean.

**Owed by part two, on `a68d02b9` with this tree.** (a) The red observed again: the audit's test registered and
`src/chesso.cpp` as at `a68d02b9` (unchanged since `d10092f`), the test target rebuilt, its cases read red; (b) the
TESTS command in both builds, `CLANG_FORMAT_MAJOR=22` exported; (c) `chesso bench`, expected 4299093, the parent's;
(d) `tools/search_bench.py` against a binary built from `a68d02b9`, identical nodes and best moves (INV-6); (e) the
Debug self-play, four rounds at 4+0.04, 0 `Assertion` (accept (4)); (f) the new guard's mutants, each killed by the
new test: M1 the `moves` branch's `base_given` check dropped, M2 the after-loop refusal dropped, M3 the bare
`position`'s early refusal dropped. DEC-141's clauses do
not bind this step by their letter -- the parser calls `try_move()` and `stop_and_join_search()` but changes
neither, nor `make_move`, the generator or the search, and the guard is no pruning, reduction or extension rule --
so the self-play is owed by accept (4), the mutants by the brief, and `tools/gate_extra.sh` is plan.md's, once over
part II's `src/` fillers. The test file's comments that name `f77fd16` as where the red and the accepted forms were
read gain `a68d02b9` once part two has read them there.

**Round two of part one, 2026-12-16, on the coordinator's fast check** ("fit once named points are fixed"; it
confirmed the restructured `command_position()` the same as the 2026-12-05 form on every class of line, the same as
`a68d02b9` on every line that loads a base, and the dropped restore safe). Its points, each taken:

- P1. The bare `position`'s "leaves a running search alone" had no test, and with the refusal after the loop its
  early block looked redundant: deleted (M3), a bare `position` falls through, prints the same line and the same
  state, and only stops and joins the search. A seventh case, "a refused position stops a running search unless
  it is bare", in `tests/test_audit_position_unknown_base.cpp` beside the others (in-process, as
  `tests/test_audit_go_infinite.cpp` is, so it needs no file of its own): the precondition first, `go infinite`
  then `position startpoz`, one refusal and one `bestmove` at it; then `go infinite`, a bare `position`, its
  refusal and no `bestmove`, and exactly one after `stop`. No sleep decides it: `position` joins the search it
  stops before returning, and a `go infinite` never answers before `stop`. The early block's comment now says why
  it is there. The file's and its CMake entry's comments on what it searches are corrected (the entry said "no
  search" already on 2026-12-05).
- P2. `MANUAL.md`'s example `position fen <fen> junk moves ...` was false for a FEN of four or five fields: the
  `fen` branch takes fields until `moves` or six, so `junk` becomes a clock and `load_FEN` refuses it
  (`is_uint`), `does not load`. The example is now `position startpos junk moves e2e4`, and the paragraph says a
  token after `fen` is a field until `moves` or six fields; the specs draft likewise.
- P3. The withdrawn first version and its ruling leave the specs draft; this file keeps them.
- P4. `MANUAL.md` and the specs draft say that every refused line but a bare `position` stops a running search
  first, so a `go infinite` answers its `bestmove` at the refusal.
- Nits: the Markdown backticks in the `src/chesso.cpp` comment removed; S398's `touches:` names `paths_path`
  conditionally; the commit message's two sentences reworded. `unbased_at` stays: its `(none)` default is reached
  only through a shortcut that fails to load, and the shorter forms either print `moves` there, a token the line
  may not hold, or need a flag of the same size.

**Round three, 2026-12-16, on the fast check's second reading.** R1: the seventh case's bare half read the capture
while the `go infinite` it left running could still write into it, a data race on the green path. Both halves now
send their line and `stop`, join the search, and only then read (`during_go_infinite`); they decide by order. With
`position startpoz` the `bestmove` comes before the refusal (the precondition: the stop is visible); with a bare
`position` the refusal comes before the only `bestmove`, which arrives at `stop`. Under M3 the order flips, so the
case is red there; under M2 it is red at the first half's refusal. R2: the specs draft's stray-token sentence is
worded as `MANUAL.md`'s, with `junk`. R3: the run list's M2 line and its stale time, the CMake comment's count of
searches (three), the test header's sentence, the commit body's wrap and the plan draft's phrase.

**Part two, 2026-12-17, on `a68d02b9` with this tree; logs kept under the coordinator's `.tuning/coord/S351/p2/`,
collected in the hand-back's checks file.** The machine was this step's alone (NO_COMPILE set 01:32, cleared 01:53).

- (a) The red, 01:32:04 to 01:32:15: `src/chesso.cpp` replaced by `a68d02b9`'s (`git diff --quiet d10092f a68d02b9
  -- src/chesso.cpp` exit 0), the test target built in a fresh `build`, `ctest -R test_audit_position_unknown_base`
  exit 8: 7 cases, 2 passed, 5 failed; 96 assertions, 14 failed. Red: the audit's case (both boards after 1. e4 e5),
  the unknown base (no line, the old board played on), no base at all (no line; `position moves e7e5` played), the
  next `go` (`fen` printed the board after 1. e4 e5, `b1c3` refused after 1. e4 and played after 1. e4 e5), and the
  running search at its precondition (`position startpoz` printed no refusal). Green: the refused-FEN pins and the
  accepted forms. Then `src/chesso.cpp` back to the index, `git diff --quiet` exit 0.
- (b) The TESTS command, 01:32:25 to 01:50:46, exit 0: `build` 108 of 108 in 458.62 s, `build-tune` 108 of 108 in
  531.22 s, no skip, `./clang-format.sh --check` clean.
- (c), (d) 01:50:57 to 01:51:07: `chesso bench` 4299093 on this tree and on `a68d02b9` built from `git archive`.
  `tools/search_bench.py`, both binaries: depth 9 28235 / 79575 / 27382 nodes, `c3d5` / `e2a6` / `d7c8q`; depth 12
  138177 / 262322 / 114926, `c3d5` / `e2a6` / `d7c8q`; identical (INV-6).
- (e) 01:51:13 to 01:52:07: the Debug build, then `DEV_MANUAL.md`'s self-play line, four rounds at 4+0.04,
  concurrency 8, 8 games in 19 s (W 4, L 2, D 2), `grep -c Assertion` 0 in the trace log and the output, 0
  `disconnect`, 0 time losses, 0 `info string refused`, 1083 `position fen` lines from fastchess.
- (f) 01:52:20 to 01:52:31, hand mutants, each one block deleted, the test target rebuilt and run:
  M1, the `moves` branch's `base_given` check: killed, 4 cases red (unknown base, no base, next `go`, and the
  audit's), 9 of 103 assertions; M2, the refusal after the loop: killed, 3 cases red (unknown base, no base, and
  the running search at its first half's REQUIRE), 5 of 96; M3, the bare `position`'s early refusal: killed, 1 case
  red, the running search at its second half's order check (`refused[0] < answered[0]`), 1 of 103. Restored: 7 of
  7, 103 of 103.
- After the readings, the test file's comments that named `f77fd16` alone name `a68d02b9` too (comment-only); the
  test target rebuilt and run, 7 of 7, and `./clang-format.sh --check` clean, 01:53:15 to 01:53:23. The two
  builds' full suites were not re-run over that comment edit.
- The watcher over (f) exited "process gone" before the log's marker: the PID read was `setsid`'s parent, which
  had exited. The log itself ends `RUN-DONE`, and every reading above is from the logs.
