id:         S459
goal:       a lone carriage return ends a UCI line as a newline does, as the protocol text allows
accepts:    (1) a test drives the engine's own stdin reader with lines ending in a lone `\r`, in `\r\n` and in `\n\r`, and each line answers as the same input ending in `\n` answers (`isready`, `position startpos moves e2e4` then `fen`, `go depth 1`), red first at the step's base for the lone `\r`; (2) the empty line between the two bytes of a `\r\n` or `\n\r` pair adds no command and no reply, shown by the same test; (3) input ending in `\n` alone reads exactly as before: `test_uci_surface` unchanged and `chesso bench` unchanged; (4) `MANUAL.md` and `specs.md` say what ends a line; both gated builds green
touches:    src/main.cpp, tests/, MANUAL.md, adocs/specs.md
excludes:   what separates two tokens inside a line (S354); any command's meaning
decisions:  DEC-171
closes:
blocks:
paused_by:
author:     Opus 5.5 subagent, briefed by the coordinator: part one written 2026-12-17 on `e6038d4a`, worktree `chesso-s459`
done:       2026-12-17 -- on `e735335e` with this tree (`chesso-s459`), logs in the coordinator's `.tuning/coord/S459/p2/`: the red first, `src/main.cpp` as at `e735335e`, exactly `session[\r]`, `quit[\r]`, `eof[\r]` and `eof-bare[\r]`, the first two unanswered with the input open; then `test_uci_line_ends`, `test_uci_surface`, `test_audit_tab_separator` and `test_bare_fen_relay` green in `build` and `build-tune`, 4 of 4 each, none skipped, `test_uci_line_ends` in 0.17 s; `./clang-format.sh --check` clean (`CLANG_FORMAT_MAJOR=22`); the suites are the landing gate's: the landing commit is made only on a green `tools/gate.sh`, which runs TESTS in both builds and the format check on the tree it holds; `chesso bench` 4299093 from `argv`, from stdin and on `e735335e` (accept (3)); `tools/search_bench.py` identical nodes and best moves against `e735335e` at depths 9 and 12 (INV-6); the five hand mutants each killed with exactly its stated failures; reading costs +10.33 ns a byte over `getline`, under the 15 ns bound; `test_uci_surface`'s golden unmoved; `MANUAL.md` changed, `DEV_MANUAL.md` checked, no change; Debug self-play and `tools/gate_extra.sh` not owed (DEC-141); the specs paragraph with the coordinator; rebased onto `ca5cc024` (S393) for landing, `src/main.cpp` and `uci_process_line()` unchanged by it

## Why

Found by S354 on 2026-12-17, read from the code and not run. `UCI.txt`, the copy of the protocol this repository
ships: "all command strings the engine receives will end with '\n'", and "Note: '\n' can be 0x0d or 0x0a0d or any
combination depending on your OS". `main()` in `src/main.cpp` reads with `std::getline`, which ends a line at
`\n` only. For a GUI that ends its lines with a lone `\r` the read returns at no line: it waits for a `\n` or the end
of the input, so `uci` gets no answer, the same silence as 2026-12-01_adversarial-F08. At the end of the input the
lines arrive as one, and only its first command is dispatched. A `\r\n` line end is already read, its `\r` dropped as trailing white space. No GUI or harness on record
sends a lone `\r`, so this is filler under DEC-171.

## Work

**Part one, 2026-12-17, on `e6038d4a`: text only.** Others held the machine: nothing was compiled or run but
`clang-format-22`, the plan checks and `python3 -B`. Every claim below about what the engine does is read from the
code; part two runs it.

**Where a line is read: one place.** `main()` in `src/main.cpp` reads stdin and hands each line to
`uci_process_line()`; that loop reads every line, those sent while a search runs included, since the search has its
own thread. `chesso bench <n>` from the shell builds its line from `argv` and reads nothing. Nothing in `main()` or
`uci_init()` sets the streams: `std::cin` is synced with stdio (the default), so it reads through stdio's `stdin`
buffer, and it is tied to `std::cout`, so each read first flushes `std::cout`. Every write of the engine is
`uci_reply()`, which flushes after its line, so the tie flushes nothing a reply left behind.

**The reader, three choices compared.**

| reader | lines of code | on a pipe that stays open | at the end of the input |
|---|---|---|---|
| `std::getline` on `\n`, then split the line at `\r` | about 12 | a line ending in a lone `\r` is never handed over: `getline` waits for a `\n` that does not come. The defect the step removes | the lines run together arrive at once, then split |
| `std::cin.get(c)` until `\n` or `\r` | 15 | `get` returns each byte as `read()` delivers it: a line is handed over at its end byte and nothing after it is waited for | a last line with no line end is returned, then the next call fails |
| `\r\n` swallowed as one line end: after a `\r`, `peek()` for a `\n` | 16 | wrong: `peek()` blocks for the byte after the `\r`, so `isready\r` with nothing after it is not answered. Mutant M3 below is exactly this | as the second |

The second is taken: `read_line()` in `src/main.cpp`. It is the simplest that is right on an open pipe, and on input
whose lines end in `\n` alone it does what `getline` did, byte for byte: the line is cleared, bytes are taken to
the `\n`, which is dropped; an empty line is a line; at the end of the input a last line with no `\n` is still a
line and the next read fails, which ends the loop as before. A `\r\n` or `\n\r` pair is then a line and an empty
line. Swallowing the pair would need the byte after the line end, which is the wait the step forbids, or state
carried from one read to the next, which a test then has to cover in every order; the empty line costs nothing
(below), so it is kept, as accept (2) expects. A `\r` inside a line now ends it: `isready\rfen\n` is two lines where
it was one line of two tokens read as `isready`, as S354 left it. That is UCI.txt's reading, and no GUI on record
sends a `\r` inside a line. The comment over the loop named `getline`; it is rewritten (rule 15).

**What an empty line does, all the way through.** `uci_process_line("")`: `tokenize_input()` returns no token, the
`LOG_W` "No tokens in string" is reached and the call returns. No command is looked up or run, nothing goes to
stdout, no state changes; `stop_and_join_search()` is not called, so a running search runs on untouched. `LOG_W`
writes to `std::clog` (stderr) in a build without `NDEBUG` and is `if (false)` in Release, so in Release there is
nothing at all. In a Debug build a GUI on `\r\n` line ends now gets one such stderr line per line it sends, where
`getline` gave it none; stderr is not the UCI channel, and fastchess, which drives the Debug self-play, sends `\n`.
The engine keeps no log of its input. Accept (2) holds through the code that ran before this step; the test shows it.

**The end of the input, `quit`, a long line.** With a last line end, the read after it meets the end with nothing
taken and fails; without one, the read returns the partial line and the next one fails. A `quit` inside: the loop
tests `uci_is_running()` before each read, so after `quit\r` nothing more is read, the `\n` of a `\r\n` pair
included, and the engine exits 0 with its input still open. A long `position ... moves` line: per byte `get()`
builds a sentry, which flushes `std::cout` through the tie (an `fflush` of an empty buffer), and takes the byte with
one `getc`. `getline` under the synced stream is per byte too: `stdio_sync_filebuf` keeps no buffer of its own, so
libstdc++'s `getline` goes byte by byte through `snextc()`, a `getc` and then a `getc` and `ungetc` to look at the
next one. So both read through stdio's own `stdin` buffer at a few stdio calls a byte; neither makes a system call
per byte. That is the same order, not clearly nil: a line at move 150 is about 1500 bytes, so a few ns a byte is
some µs a line, against the tens of ms a move takes at the fastest control the project plays. Part two measures it
(R7) against a bound stated before the run. If it fails, the fallback is `std::cin.rdbuf()->sbumpc()` with one
`std::cout.flush()` a line, which skips the sentry.

**Other places that read UCI text by line.**

- `tools/bare_fen_relay.py`, the relay `fastchess.sh` puts between fastchess and the engine, reads with
  `sys.stdin.buffer.readline()`, which ends a line at `\n` only. Out: its one sender is fastchess, which writes
  `\n`; it is under `tools/`, outside `touches:`. A GUI on lone `\r` line ends would wait there before the engine.
- `tools/mate_trace.cpp` and `tools/node_share_census.cpp` pass lines they build to `uci_process_line()` and read
  no UCI input. The FEN-file readers (`node_share_census`, `truncation_scan`, `eval_spread`, `feature_audit`) read
  data files and drop a trailing `\r`. Out: not UCI.
- The drivers that talk to the engine (`tools/search_bench.py`, `tools/error_profile.py`, `build_release.sh`, the
  tests) are the GUI side: they write `\n` and read the engine's replies, every one ended by `uci_reply()` with `\n`.
  Out.

**The test, accepts (1) and (2).** `tests/test_uci_line_ends.py`, the real binary over a pipe, registered under
`fast` in `tests/CMakeLists.txt` after `test_bare_fen_relay`, the other test that drives the binary. Four line
ends: `\n`, a lone `\r`, `\r\n`, `\n\r`. Four properties, each in every line end:

- `session`: `isready`; `position startpos moves e2e4` then `fen`; `go depth 1`. Each group is written with its
  last line end and nothing after it, and its reply is awaited while the input is open, as a GUI awaits it. The
  replies, with the value after each `time` and `nps` word taken out, must equal the `\n` form's. This is the
  interactive case: a reader that waits for the byte after the `\r` does not answer.
- `quit`: `isready`, awaited, then `quit`: the engine must end with its input open, status 0, the `\n` form's
  replies.
- `eof` and `eof-bare`: `isready` and `fen` written at once and the input closed, with and without a line end
  after `fen`; the replies must be those of `isready\nfen\n`.

First the `\n` forms must answer as the session means: one `readyok`, a FEN unlike the one `fen` prints on a fresh
engine, one `bestmove`, no `info string refused`, and `readyok` alone before `quit`. The empty line of a pair adds
no reply in any comparison, and a command it ran would have to print nothing and change nothing later read.

No time limit a loaded machine can miss on the green path: a reply is awaited 30 s, and on the green path it comes
in milliseconds, so the wait decides nothing. On the red path the engine waits for a byte that never comes; the
wait turns the hang into a reading, then the input is closed and what the engine prints after that is shown in the
failure. The `go depth 1` reply is awaited and not left to the end of the input, because at the end `main()` stops
a running search and a depth-1 search cut short would make two forms differ for no reason of the reader's.
`CHESSO_BOOK_SEED` is taken out of the engine's environment, since a bad value prints a refusal at start. Each
failure prints `FAIL <property>[<line end>]`, which the run list matches.

Before any build, the test's own logic was run against a stub engine in Python with the wait at 2 s: a reader
splitting at `\n` or `\r` gave all green; a `\n`-only reader the four `\r` failures; a `peek` reader `session[\r]`
and `quit[\r]`; a reader dropping a bare last line the four `eof-bare`; an empty line that replies the eight
failures in `\r\n` and `\n\r`. That checks the test, not the engine.

**Accept (3).** `test_uci_surface` drives `uci_process_line()` and not `main()`, and no command, option, reply or
refusal changes, so its golden does not move and is not refreshed. `chesso bench` from `argv` reads no stdin;
`printf 'bench\nquit\n' | chesso` goes through `read_line()` with `\n` line ends, and both must print 4299093.
`tools/search_bench.py` writes `\n` lines, so its nodes and best moves must equal `e6038d4a`'s (INV-6).

**The red on this base.** Part two builds this tree with `src/main.cpp` taken from `e6038d4a` and runs the test.
Expected, exactly four failures, all in the lone `\r`: `session[\r]` and `quit[\r]` (`isready\r` not answered while
the input is open: `getline` waits; once the input closes `readyok` comes), `eof[\r]` and `eof-bare[\r]` (one line,
`isready\rfen`, read as `isready` with a stray token: `readyok` and no FEN). `\r\n` and `\n\r` are green at the base:
`getline` leaves a `\r` at a line's end or start, which the tokenizer drops.

**Mutants, for part two.** Each a diff applied, `chesso` rebuilt, the test run, the tree restored.

- M1, `\r` not a line end (`c == '\n'` alone): the base's four failures.
- M2, a last line with no line end dropped (`return false;` at the end of the input): `eof-bare` in all four line
  ends.
- M3, `\r\n` swallowed by a `peek()` after `\r`: `session[\r]` and `quit[\r]`, the two interactive cases of the lone
  `\r`. At the end of the input `peek()` returns at once, and in `\r\n` the `\n` has come in the same write.
- M4, an empty line replies (`uci_reply("info string empty line")` beside the `LOG_W` in `uci_process_line()`): all
  four properties in `\r\n` and `\n\r`, eight failures.

**DEC-141.** The step changes how `main()` reads a line and not `make_move`, `unmake_move`, the generator or the
search, and adds no pruning, reduction or extension, so its clauses do not bind and `tools/gate_extra.sh` and the
Debug self-play are not owed.

**Documents.** `MANUAL.md`: a paragraph at the head of "Commands", before the tokens paragraph, saying what ends a
line. `DEV_MANUAL.md` checked: it says nothing about how a line is read and lists `test_bare_fen_relay` only for
python-chess, which this test does not need; no change. The specs paragraph is with the coordinator.

**Round two of part one, 2026-12-17, on the coordinator's fast check** ("ready for its runs after two small
fixes"). Each point checked against the code first; all taken, none disputed. The worktree moved onto `e735335e`
(S348 landed: `src/bitboard.cpp`, the SAN parser, `No functional change`), the round-one diff applied with
`git apply --3way --index`; `src/main.cpp` and `uci_process_line()` are as at `e6038d4a`, so part two's base, the
red's `src/main.cpp` and the INV-6 binary are `e735335e`'s, and every expectation above holds there unchanged.

- Fix 1, `eof_case()` waited with no limit. A reader that never fails at the end of the input spins `main()`'s
  loop, the hazard the comment over it names, and the test's first call would hang with no `FAIL`. It now waits
  30 s for the engine to end and, past that, reads a last marker line, `<the engine did not end within 30 s of its
  input closing>`, so the comparison fails and says why. The driver runs the test under `timeout 900`. A fifth
  mutant guards it: M5, `return true;` at the end of the input. Expected failures `reference[\n]` (the first
  `eof_case()` carries the marker) and `session[\n]` (exit status None after its input closed, the engine killed),
  after about 90 s; the run stops at the failed reference, so nothing else is read. Checked on the stub: those two.
- Fix 2, R7 timed the wall clock, which a loaded machine stretches with no defect. It now takes the child's
  processor time, user and system, from `getrusage(RUSAGE_CHILDREN)` around each run, prints `/proc/loadavg` before
  and after, keeps the 15 ns bound, and exits 3 for a cost over it and 4 for an engine that exits non-zero, which
  the driver reports as no reading.
- `test_uci_line_ends` takes `CHESSO_TEST_TIMEOUT` raised to 240 s where it is lower, the form of
  `test_tuner_gradient_plants_threats`, so Debug's and the sanitizer's 600 s stay.
- `MANUAL.md`'s tokens paragraph said the `\r` of a Windows line end is never part of the last token: still true,
  but that `\r` now ends the line before it is split. It now says so.

**What R7 measures, and what it does not.** R7 sends no `go`, so no thread is ever started and glibc's stdio takes
no locks. In a game a search thread has run, every stdio call locks: there `getline` pays three locked calls a byte
and `get()` two (an `fflush` and a `getc`), so R7 reads the side less favourable to the new reader. On the Mac,
libc++'s `getline` takes one `getc` a byte, and `get()` adds an `fflush` of an empty buffer a byte; R7 does not
run there. That is some µs on a 1500-byte line.

**A value that runs to the end of the line, holding a `\r`.** `setoption name Book File value /a/x<CR>y.bin`: at
`e6038d4a` one line, split at the `\r` and rejoined with one space, so the path `/a/x y.bin`. Now two lines: the
value `/a/x`, then `y.bin`, whose tokens are searched for a command word like any line's, so a command word after
the `\r` now runs (`value /a/x<CR>quit` sets `/a/x` and quits). That is UCI.txt's reading, a `\r` ends a line, and
`MANUAL.md`'s "Neither byte is ever inside a line" covers it. A trailing `\r` of `\r\n` reads as before.

**Part two, 2026-12-17, on `e735335e` with this tree; logs in the coordinator's `.tuning/coord/S459/p2/`
(`drive.log` the index).** The machine was this step's alone: `NO_COMPILE` taken 05:25:50 at a load of 0.76,
removed 05:32:57 by the run's own exit trap. One script, `p2_drive.sh`, ended `S459-P2 RUN-DONE`, every reading as
the run list stated it before the run. On the coordinator's word the TESTS command was not run here: the landing
gate runs it on the tree that lands.

- R1, the red, 05:26:02, in 60 s: exit 1, exactly `eof-bare[\r]`, `eof[\r]`, `quit[\r]` and `session[\r]`.
  `session[\r]` and `quit[\r]`: "`isready` not answered while the input was open; once it was closed the engine
  printed readyok". `eof[\r]` and `eof-bare[\r]`: `readyok` alone against `readyok` and the start FEN. Then
  `src/` restored.
- R2, 05:27:07: `build` and `build-tune` built; the four tests 4 of 4 in each, none skipped (`test_bare_fen_relay`
  0.97 s, `test_uci_line_ends` 0.17 s); run directly, the test printed its summary line in under a second in each
  build, so no wait decided anything.
- R3: `./clang-format.sh --check` exit 0.
- R4: `4299093 nodes` from `chesso bench`, from `printf 'bench\nquit\n' | chesso` and from `e735335e`'s binary.
- R5: depth 9 28235 / 79575 / 27382, `c3d5` / `e2a6` / `d7c8q`; depth 12 138177 / 262322 / 114926, the same moves;
  identical on both binaries.
- R6, the mutants, 05:29:13 to 05:32:53, each killed with exactly its stated set: M1 the base's four (60 s); M2
  `eof-bare` in all four line ends; M3 `quit[\r]` and `session[\r]` (60 s); M4 the eight in `\r\n` and `\n\r`; M5
  `reference[\n]` (the start FEN followed by the marker) and `session[\n]` (exit status None), 90 s. Restored: green.
- R7, the cost: load 0.96 before and after. Processor time over 12 004 005 bytes, medians of 7 interleaved runs:
  `e735335e` 0.2622 s, this tree 0.3861 s, so **+10.33 ns a byte**, +15.49 µs on a 1500-byte line: under the 15 ns
  bound, and about 0.04 % of the 40 ms a move gets at 4+0.04. Not nil: reading plus tokenizing that line costs
  1.47 times what it did. Spreads were tight (base 0.2608 to 0.2818 s, new 0.3831 to 0.3986 s). It is recorded as
  the price of a reader that answers a lone `\r`; the fallback, `rdbuf()->sbumpc()` with one flush a line, stays
  unbuilt.

**Landing.** Rebased onto `ca5cc024` (S393 landed: `src/chesso.cpp`'s `Hash` path, the table, `MANUAL.md`'s
options, `tests/CMakeLists.txt` after `test_uci_surface`) with `git apply --3way --index`, clean. S393 touches
neither `src/main.cpp` nor `uci_process_line()`, and its commit is `No functional change`.
