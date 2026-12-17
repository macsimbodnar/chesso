id:         S354
goal:       the UCI reader splits a line on tabs as on spaces, as the protocol text allows
accepts:    (1) `tests/test_audit_tab_separator.cpp`, red at `d10092f` (`go<TAB>depth<TAB>1` gives no `bestmove`), is registered under the fast label and green; (2) every command the engine accepts is read once with tabs and once with runs of mixed whitespace and answers as with single spaces, by a table-driven case; a FEN's own fields keep their meaning; (3) `test_uci_surface` is refreshed only if its golden moves, after `specs.md` and `MANUAL.md` say so (SURFACE); (4) `chesso bench` unchanged; both gated builds green; the Debug binary self-plays four rounds with no `Assertion` (DEC-141)
touches:    src/chesso.cpp, src/uci.hpp, tests/test_audit_tab_separator.cpp, tests/CMakeLists.txt, adocs/specs.md, MANUAL.md
excludes:   any command's meaning; S351's base token
decisions:  DEC-171, DEC-141
closes:     2026-12-01_adversarial-F08
blocks:
paused_by:
author:     Opus 5.5 subagent, briefed by the coordinator: part one written 2026-12-17 on `59377168`, worktree `chesso-s354`
done:       2026-12-17 -- on `59377168` with this tree (`chesso-s354`), logs in the coordinator's `.tuning/coord/S354/p2/`: the red again first, `src/chesso.cpp` as at `59377168` (its tokenizer and dispatcher byte-identical to `d10092f`'s), 4 of 4 cases and 25 of 121 assertions red; then green, 4 of 4 and 183 of 183; `test_engine`, `test_uci_surface`, `test_audit_position_unknown_base` and `test_audit_tab_separator` green in `build` and `build-tune`, 4 of 4 each, and `./clang-format.sh --check` clean (`CLANG_FORMAT_MAJOR=22`); the suites are the landing gate's: the landing commit is made only on a green `tools/gate.sh`, which runs TESTS in both builds and the format check on the tree it holds; `chesso bench` 4299093, the parent's (`59377168` built from `git archive`: 4299093); `tools/search_bench.py` identical nodes and best moves against that binary at depths 9 and 12 (INV-6); Debug self-play four rounds at 4+0.04, concurrency 8, 8 games, 0 `Assertion`, 0 `disconnect`, 0 `info string refused` (accept (4)); the four hand mutants each killed (M1 4 cases red, M2 3, M3 2, M4 3); `tools/gate_extra.sh` not owed (DEC-141 (1), (2) do not bind by their letter); `test_uci_surface`'s golden unmoved (accept (3)); `MANUAL.md` changed, `DEV_MANUAL.md` checked, no change; S459 filed in `plan_todo/`; the specs paragraph and the audit's `Status:` line with the coordinator

## Why

`adocs/audit/2026-12-01_adversarial.md`, F08, observed: tokens separated by a tab are read as one token and the whole line is dropped. The
protocol text allows arbitrary white space between tokens. No GUI on record sends tabs, so this is filler under
DEC-171.

## Work

**Part one, 2026-12-17, on `59377168`: text only.** A commit gate held the machine: nothing was compiled or run
but `clang-format-22` and the plan checks. Every claim below about what the engine does is read from the code;
part two runs it.

**Where a line becomes tokens: one place.** `uci_process_line()` in `src/chesso.cpp` calls `tokenize_input()`
and dispatches on its tokens. Every line reaches it: `main()`'s loop reads stdin with `std::getline` and passes
each line, and the lines a GUI sends while a search runs are read by that same loop, since the search has its own
thread. `chesso bench <n>` from the shell is joined by `main()` into the line `bench <n>` with single spaces and
goes through the same call. The change is there: `tokenize_input()` splits on any character of a set and skips a
run of them, and the call passes `UCI_WHITE_SPACE`.

Other places put tokens back together, and none needs a change, since each gets tokens and never the raw line:

- `command_setoption()` joins the name's tokens with a space and trims, and joins the value's tokens with a space;
- `command_position()` joins the FEN's fields with a space; `load_FEN()` then splits them again with
  `split_string()`, an `std::istream` read, which already took any white space;
- `main()` joins `bench`'s arguments with a space before the tokenizer sees them.

The comment over `setoption`'s value loop named the single space as the split; it is rewritten (rule 15).

**What white space is.** The six bytes `std::isspace` takes in the C locale: space, tab, `\n`, `\v`, `\f`,
`\r` (nothing in `src/` or the tools calls `setlocale`). It is the set `trim_whitespace()` already stripped from
a line's ends, so the ends and the inside of a line now agree. The audit's suggested resolution names
`std::isspace` too. A byte above 127, a UTF-8 no-break space among them, is not white space in the C locale, before
or after.

- The tab: the step's goal.
- A `\r` at the line's end (a GUI on Windows line ends): read today, `trim_whitespace()` inside the old
  `tokenize_input()` stripped it, and S351's accepted case "a trailing carriage return" pins it. After S354 it is a
  trailing run and is dropped the same way. No change.
- `\r`, `\n`, `\v` or `\f` inside a line: before, part of a token; after, a separator. This is wider than the
  goal's tab, and it is taken on purpose rather than silently: a set narrower than the one at the ends would make
  `go\rdepth 1` differ from `go depth 1\r` for no reason the protocol gives. No GUI on record sends them.

**`tokenize_input()` rewritten, its signature kept.** Three lines: skip a run, take a token to the next separator,
skip the next run. `trim_whitespace()` is no longer called there: a run at either end is skipped like any other,
so the trim was a check no input reached (rule 8). The parameter types are as before, so
`tests/test_engine.cpp` "tokenize_input splits on the delimiter and drops the padding", which passes `" "`, holds
unedited, and so part two's red build can link the base's `src/chesso.cpp` against this tree's `src/uci.hpp`. The
set is `UCI_WHITE_SPACE` in `src/uci.hpp`, so the test reads the set the dispatcher uses; `touches:` gains
`src/uci.hpp` for it.

**Values that may hold spaces.** A tab inside a value or a name is now a separator, and the value is rebuilt with
one space, as a run of spaces already was since S172. Before and after, on the code:

| line | at `59377168` | after S354 |
|---|---|---|
| `setoption name Book File value /a/My<TAB>Books/x.bin` | the path `/a/My<TAB>Books/x.bin`, the tab kept | the path `/a/My Books/x.bin`; a refusal names it so, `info string book [/a/My Books/x.bin] not loaded: ...` |
| `setoption name Book<TAB>File value x` | the name `Book<TAB>File`, no option: silent in the release build, `unknown option` in the tune build | `Book File` |
| `position fen <F, a tab between two fields>` | one field too few or a field with a tab: refused, `fewer than four fields` or `does not load` | F loaded, its fields as sent |
| `position fen <F, a tab inside a field>` | refused, `does not load` | the field split in two: refused, `does not load` |

So a tab in a value is changed into a space. That is not unnoticed: `MANUAL.md` says it under "Commands" and in
the `Book File` row, the specs paragraph says it, the test pins it on the `Book File` row (the refusal line names
the path with one space in all three forms), and where the path does not exist the refusal shows it. The one
silent case is a file whose name holds a space where the sender meant a tab; then that file loads. The protocol
gives white space between tokens no meaning, and the excludes' "any command's meaning" is kept: each command reads
its tokens as before, and only where a token ends has moved.

**What S351's tab lines now do.** S351 recorded eight lines with tabs, read at its base. With S354 each is read as
its single-space form: `position startpos<TAB>moves e2e4` loads the start position and plays e2e4, where S351
refused it as `startpos<TAB>moves, not a base`; `position<TAB>startpos` is the start position; `position startpos
moves<TAB>e2e4` and `moves e2e4<TAB>e7e5` play their moves; a FEN with a tab before its side to move loads. S351's
rule is untouched (`excludes:`); its refusal no longer fires on those lines because they now load a base.

**The test, accept (1) and (2).** `tests/test_audit_tab_separator.cpp` keeps the audit's case verbatim, its header
updated as S351 updated its file's, and adds three cases. Registered under `fast` beside S351's.

- "the protocol's three examples are one line": UCI.txt's `debug on` lines read as the tokens `debug`, `on`; an
  empty line and a line of all six bytes read as no token.
- "every command reads the same tokens in all three forms": `command_lines`, one line or more per command, is
  first required to cover `uci_command_names()`, so a new command fails until it is listed. Each line's
  single-space form must read as its words (the precondition), then its tab form and its mixed form must read as
  the same words. The mixed form has a run before the first token (`\v` in it), a run between tokens (`\f` in it)
  and a run at the end (`\r` and `\n`), so all six bytes appear. The FEN rows carry a FEN with every field and a
  four-field FEN.
- "every command answers in all three forms as with single spaces": each row is run from a fresh `uci_init()` and
  `ucinewgame`, with its setup lines, then its line in one form, and read. The reading is what the line printed
  plus, where the command changes something it prints nothing about, that state: the game (FEN, key, plies, every
  history key) for `position` and `ucinewgame`, the table's entry count for `Hash`, the used entries for
  `clean-tt`, `uci_is_running()` for `quit`, and for `stop` whether a `go infinite` answered without help. Two
  preconditions per row: the single-space form prints no `info string refused`, and its reading differs from the
  reading with no line at all, so a form that was dropped would show. Then the tab form and the mixed form must
  read the same.

What is compared for a search, and why: an `info` line without its `time` and `nps` values, `bench`'s total
without its rate, and no `Search time:` line from `test`. Those move with the clock; the rest (score, depth,
nodes, `hashfull`, PV, `bestmove`, the node total) is the tree, the same from the same state, and every form
starts from the same state. `stop` is read by a rescue: if the line is not read as `stop`, a plain `stop` is sent
after 3 s so the case reads "rescued" and does not hang; a `go infinite` never answers before `stop` (S210's
guard), so on the green path the deadline decides nothing. The precondition row for `stop`, with no line, does
wait the 3 s, once per run.

`debug`, `register` and `ponderhit` are in the tokens case and not the answers case: each prints nothing and
changes nothing a later command reads (`is_debug` is written and read by nothing), so their tokens are what can be
checked of them.

**Accept (3).** No golden of `test_uci_surface` moves: no command, option, `go` or `position` token, refusal
template or `info` field is added or removed, and no line is printed that was not printed before. `MANUAL.md` and
the specs paragraph describe the rule anyway; the golden is not refreshed.

**Mutants, for part two.** Each a hand edit, the test target rebuilt and run, then restored. The red lists are
lower bounds:

- M1, the tab: `\t` taken out of `UCI_WHITE_SPACE`. Expected red at least: the audit's case, the third protocol
  example, every tab form, the mixed forms the stray tab reaches, and their answers.
- M2, the run: in `tokenize_input()`'s loop, `start = string.find_first_not_of(delimiters, end);` becomes
  `start = (end == std::string::npos) ? end : end + 1;`, so a run of separators makes empty tokens. Expected
  red at least: all three protocol examples (the first by a trailing empty token after its `\n`) and every mixed
  form in the tokens case; among the answers, `go depth<run>1` refuses the empty token as `not an integer` and
  `position ... moves<run>e2e4` refuses it as `does not parse`.
- M3, the leading run: `size_t start = string.find_first_not_of(delimiters);` becomes `size_t start = 0;`, so a
  leading run makes one empty first token. Expected red in the tokens case only, at least (the second and third protocol
  examples, the empty line, the line of white space, every mixed form). The answers stay green:
  `uci_process_line()` skips a token that is no command, so a leading empty token is harmless there, and the
  tokens case is the guard.
- M4, the carriage return at the end: `\r` taken out of the set. Expected red at least: the line of white space
  and every mixed form in the tokens case, whose trailing run then leaves a `\r` token, and the answers that read
  it: `position` refuses it as a move, `setoption` reads it into the value. It pins the case `trim_whitespace()`
  used to cover.

**The red on this base.** `tokenize_input()` and `uci_process_line()` are byte-identical at `d10092f` and
`59377168` (each function's text hashed from `git show`), so the audit's red is read again with the base's
`src/chesso.cpp` and this tree's test, registration and `src/uci.hpp`. Expected: the audit's case red (the board
after 1. e4); the protocol examples red (the base splits on the six-byte string as one delimiter, never found);
the tokens case red at its precondition on its first line of two tokens, for that reason; the answers case red on
every row with more than one token, green on the nine one-token rows `uci`, `isready`, `ucinewgame`, `stop`,
`quit`, `pb`, `fen`, `help` and `clean-tt`, whose forms the base's trim already read.

**DEC-141.** The step changes the tokenizer and not `make_move`, `unmake_move`, the generator or the search, and
adds no pruning, reduction or extension, so clauses (1) and (2) do not bind by their letter and
`tools/gate_extra.sh` is not owed; the Debug self-play is owed by accept (4).

**Documents.** `MANUAL.md`: a paragraph at the head of "Commands" and the `Book File` row. `DEV_MANUAL.md`
checked: it says nothing about how a line is split and lists no fast test by name; no change. The specs paragraph
is with the coordinator.

**Found beside it, not fixed.** (a) `debug on` has no effect: `command_debug()` sets `is_debug` and nothing in
`src/` reads it. Already held: `adocs/data/S423_refactor_analysis.md` row F1, "is_debug, written and never read
(owner's)", for S386. (b) UCI.txt says a line end "can be 0x0d or 0x0a0d or any combination"; `main()` reads with
`std::getline`, which ends a line at `\n` only, so a GUI ending lines with a lone `\r` would have its lines run
together. No GUI on record does. Filed as S459 in `plan_todo/`, filler under DEC-171.

**Round two of part one, 2026-12-17, on the coordinator's fast check** ("ready for its runs after three small
edits"). Each point checked against the code first; all taken.

- Fix 1, `without_clock()` hid every `info` line's node count: the rule for `bench`'s rate, a word followed by
  `nps`, also hit `nodes N nps`. Now only a line whose last word is `nps`, `bench`'s closing total, loses the word
  before it, so the score, depth, nodes, `hashfull` and PV of every iteration are compared.
- Fix 2, the red at the base: the one-token answer rows are nine, `ucinewgame` among them; "The red on this base"
  and the run list name it.
- Fix 3, the answers case now first requires every name of `uci_command_names()` to be a row's first word or one
  of `debug`, `register`, `ponderhit`, as the tokens case requires of its table.
- Fix 4, the audit's F08 `Status:` line, is drafted in the hand-back's lines file for the coordinator.
- Nits: the tab form now has a tab at each end too, so a one-token line is read with tabs; the test header speaks
  of `d10092f` in the past tense; `table_entries_used()` counts an entry with a generation, the engine's own
  written mark (`tt_get_entry`), not a key that may be 0; the mutant lists are lower bounds. Two `src/` comments
  were stale and are corrected: over `trim_whitespace()` (it no longer trims a line, and its step ids go under
  rule 10) and over `uci.hpp`'s internals section (the white-space set below it is the protocol's).
  `game_state()` duplicates S351's helper; left for S446.

**Part two, 2026-12-17, on `59377168` with this tree; logs copied to the coordinator's `.tuning/coord/S354/p2/`
(`main.log` the index).** The machine was this step's alone: NO_COMPILE taken 03:18:35, removed 03:23:03 by the
run's own exit trap. One script, `run.sh`, detached under `setsid -w`, watched to its `RUN-DONE`. On the
coordinator's word of 2026-12-17 the TESTS command was not run here: the landing commit is made only on a green
`tools/gate.sh`, which runs TESTS in both builds and the format check on the tree it holds, so a run here would
prove a tree that never exists. The doctest submodule was checked out from the main checkout, and
`books/noob_3moves.epd` copied in.

- The red, 03:18:35 to 03:18:49. The md5 of `tokenize_input()` and of `uci_process_line()` equal at `d10092f`
  and `59377168`. `src/chesso.cpp` replaced by `59377168`'s, the test target built in a fresh `build`, `ctest -R
  test_audit_tab_separator` exit 8: 4 of 4 cases red, 25 of 121 assertions. The audit's case left the board after
  1. e4. The three protocol examples were red, the empty and white-space lines green. The tokens case was red at
  its REQUIRE on `debug on`. The answers case was red on the ten rows of more than one token, each in its tab
  form and its mixed form (20 assertions); for example the tab form of `setoption name Hash value 2` left 786432
  entries for 98304, and the `Book File` row printed nothing. The nine one-token rows were green. Then the file
  was restored and `git diff --quiet` exited 0.
- The touched tests, 03:18:49 to 03:21:06: `build` built, the four tests 4 of 4 (`test_audit_tab_separator` 4
  cases and 183 assertions in about 3 s; `test_audit_position_unknown_base` 7 cases and 103 assertions,
  unchanged); `build-tune` configured and built, 4 of 4; `./clang-format.sh --check` exit 0.
- Bench and INV-6, 03:21:07 to 03:21:18: `chesso bench` 4299093 on this tree and on `59377168` built from `git
  archive`. `tools/search_bench.py`, both binaries, compared on name, nodes and best move: depth 9 28235 / 79575
  / 27382, `c3d5` / `e2a6` / `d7c8q`; depth 12 138177 / 262322 / 114926, `c3d5` / `e2a6` / `d7c8q`; identical.
- The Debug self-play, 03:21:18 to 03:22:15: `build-debug` built, then `DEV_MANUAL.md`'s line, four rounds at
  4+0.04, concurrency 8, 8 games (W 4, L 1, D 3); `grep -c Assertion` 0 in the trace log and the output, 0
  `disconnect`, 0 `info string refused`, 936 `position fen` lines from fastchess.
- The mutants, 03:22:15 to 03:23:03, each an edit by script, the test target rebuilt, `ctest` with a 120 s
  timeout, then restored and `git diff --quiet` exit 0:
  - M1, the tab out of the set: killed, 4 of 4 cases red, 76 of 183 assertions; the `stop` row's tab form read
    "rescued", so the rescue worked and nothing hung.
  - M2, a run makes empty tokens: killed, 3 cases red (the protocol examples, the tokens case, the answers case),
    63 of 183.
  - M3, the leading run makes an empty token: killed, 2 cases red (the protocol examples and the tokens case),
    48 of 183. The answers case stayed green, as predicted: the dispatcher skips the empty token.
  - M4, `\r` out of the set: killed, 3 cases red (the protocol examples, the tokens case, the answers case), 29 of
    183.
  - Restored: 4 of 4, 183 of 183.
