id:         S415
goal:       the gate test holds each class of the `adocs/` flag rule by two names, so a class narrowed to one file is red (S408's fast check, F1), and no part of the gate test runs past its limit beside a machine-filling load (found by S408)
accepts:    (1) case 74 gains, in each glob class of S408's rule and in both modes, a second flagged and edited file whose name the first one's pattern does not cover (`adocs/specs.md` beside `adocs/plan.md`, a `.txt` that does not end `_reading.txt`, and so on through every class), rows added and no existing row changed, each new row observed red first on a gate whose class is narrowed to the first name: the fast check's cuts K09, K11 and K17 for their three classes, a cut of the step's own for every other; (2) the `base` part (cases 1 to 43) and the `standing` part (cases 44 to 56) are split as S405 and S408 split theirs, the cases' text unchanged, every case in exactly one part, `all` still running every case and every part registered, so that at nice 10 beside twelve busy loops at nice 0 every part of the gate test ends inside its limit, three runs each, the times recorded near idle and under that load; no `TIMEOUT` is raised; (3) the mutant table in S408's form, `adocs/data/S415_script_mutants.py` and `.txt`: every earlier row still red on the cases its table names, K09, K11, K17 and the step's own class cuts killed by case 74, the staged diff of the tree the table ran on kept with the run's files so that tree can be rebuilt, and the stamp says whether the script can count a part's timeout as a kill and, if it can, how the table was checked against it; (4) `tools/gate.sh` is not edited; (5) the TESTS gate in both builds and the format check green; `DEV_MANUAL.md`'s account of the parts follows; `MANUAL.md` checked; `adocs/data/S414_index_check.py` exits 0; S403's step file gains what the Mac must run of the new parts, append only; no `src/` change
touches:    tests/test_gate_script.sh, tests/CMakeLists.txt, adocs/data/README.md, adocs/data/S415_script_mutants.py, adocs/data/S415_script_mutants.txt, DEV_MANUAL.md, adocs/plan_todo/S403_gate_tree_part_on_the_mac_bash_3_2.md
excludes:   any change to `tools/gate.sh`; raising a `TIMEOUT`; relaxing or re-wording an existing case; the three forms `tests/test_adocs_import_order.py` does not hold and the tree does not contain (a CMake path form, a `${PYTHON:-python3}` call, an insert inside `main()`)
decisions:  DEC-171, DEC-404
closes:
paused_by:
author:     Opus 5.5 subagent, 2026-12-07, briefed by the coordinator (DEC-185)
done:       2026-12-09, by the subagent, after two rounds of the fast check; the coordinator commits. (1) case 74 gains a second file in each of the ten glob classes, both flags in turn, both modes, four rows, no existing row changed (17 lines of the test file removed, none in a case); red first on K09, K11, K17 and seven cuts of the step's own, each narrowing a class to case 74's first file (each the four new rows in `adocs`, none before them), green on the shipped gate; the 13 cuts that keep both planted names survive: S417. (2) `base` and `standing` four parts each, six new fast entries (99 per build), no `TIMEOUT` moved; every case in exactly one part in `all`'s order, `all` every case; `stamps`, `table` and `overrides` rebuild V2 and C1 by 45's and 46's own commands less their gate runs, held to them line by line by a text guard every part of the sixth sandbox runs (the fast check's F1): before it the check's six drifts green in the four standing parts, 24 of 24; with it red in each and in `all`, a replay edited alone red, 78 of 78, each by the guard's line; since round three (the second check's F1) gate runs dropped on the case's side only and a replay whose line names `run_gate_in` red: a gate run with its `if`, or a command on a `status=` line, added to either replay green in all five parts before, 20 of 20, red after with a bare call too, 25 of 25, and the earlier drifts and six broken extractions red again on the final file, 91 of 91, each one FAIL, the guard's; the shipped file green; what it does not compare (a command on a case's `status=` line or in its checking `if`, what follows a `fail` message, what a line calls, the guard itself) stated in its comment and `DEV_MANUAL.md`; what each case inherits checked by a static trace and a dump at the start of each of cases 1 to 56 under `all` and its part; three runs each at nice 10 beside 12 nice-0 busy loops, every part inside 60 s, the slowest `stamps` 38.6 to 40.4 s before the guard and 39.0 to 41.4 s as shipped, after a 60 s warm-up of the loops, where S408's `base` read 105.1 to 106.7 s and `standing` 122.7 to 125.8 s; near idle S415's parts 2.6 to 18.9 s; every exit 0, the loops gone after. (3) 386 of 386 killed, every one by an assertion, no crash, no timeout, the table run whole three times from a clone of the staged tree, the third (2026-12-09 00:50 to 02:55, 124 min at four jobs at nice 10, tree `44e4bde`) on the final test file and script, every row of every kind run by the script's own runner since the second, so a crash and a timeout are told apart on the C, P and I rows too (the fast check's F2, shown on stand-ins that crash and hang, 9 of 9 PIDs gone), no row's columns moved between the three; G279 to G288 by case 74 alone, every row of S408's 376 red on exactly the cases and tests it names; S408's rows read id by id (376 of 376) before each run; the staged diff saved before each run, and the third's tree differs from the completing tree only in the four files its header names, none read by a test of the table. (4) `tools/gate.sh` not edited. (5) TESTS 99 of 99 in both builds and the format check green, 2026-12-09 02:56 to 03:11; the real gate under `--message` on the staged tree with the commit draft `GATE-DONE 4586026 (no src/ change, no signature owed)`, 03:12 to 03:26, before this stamp; `DEV_MANUAL.md` follows; `MANUAL.md` checked, no change; `S414_index_check.py` exit 0; S403 amended, item (9) with (c), the guard on 3.2 and its `${3:-}`; no `src/` change. The second tier (DEC-141) is not owed: S415 touches neither `make_move`, `unmake_move`, the generator nor the search and adds no pruning, reduction or extension rule; it changes a test script, its registration, documents and evidence.

## Why

Two things S408 left, both in the gate's test and neither in the gate.

S408's rule asks classes of files under `adocs/`, so that a fixture a later test adds there is asked unnamed. Its
fast check found that no row holds this: case 74 plants one file in each class, and a gate whose class is narrowed
to that one name passes the whole gate test and the audit gate test. Three of the check's cuts survive that way.
K09 asks `adocs/plan.md` alone in place of every `.md` directly under `adocs/`, and leaves `adocs/specs.md`
unasked, which `test_plan_params` reads. K11 asks only the `.txt` files ending `_reading.txt` and leaves three
`.txt` files the suite reads today unasked. K17 asks only the `.sh` files starting with `S`, which leaves nothing
unasked today. The coordinator ran the shipped gate, K09 and K11 through the `adocs` part: all three pass. The
shipped rule itself is right: the check's attacks on it were all refused. The fix is rows in case 74, and it owes
the mutant table's gate rows again, which the second thing owes anyway, so S408 was committed as its check found
it, fit, and F1 is carried here, as DEC-404 (5) carried S405's survivors into S408.

S408's implementer measured, by hand, the `base` part at 102.5 to 105.0 s and the `standing` part at 125.5 to
128.6 s of their 60 s limits, at nice 10 beside twelve busy loops at nice 0, on S408's parent; near idle they read
about 20 s and 12 s. The fast check did not reproduce the loaded figures. Every other part ends inside its limit
under that load since S405 and S408 split `tree` and `inputs`. A TESTS run beside such a load reads two timeouts
that say nothing about the tree, and a mutant run that fills the machine could count one as a kill.

Filler under DEC-171: none of this reaches play, the UCI surface or a reported score.

## Order and price

After S408. One compile window and one mutant table run, 104 minutes at four jobs when S408 took it; a fast check
over the diff.

## Work

By the implementer, 2026-12-07, in the worktree `chesso-s415` at `8a4fdc2`; scratch under its `.tuning/s415/`.

### (1) Case 74 by a second name in each class

Ten files, one per glob class of S408's rule, each named outside any narrowing of the class to the first file case
74 planted there: `adocs/specs.md`, `plan_todo/later.md`, `plan_current/open.md`, and under `adocs/data/`
`pairs.py`, `measure.sh`, `table.tsv`, `positions.txt`, `match.pgn`, `oracle.json`, `probe.cpp`. Committed in the
eighth sandbox after S408's rows, so those run on the tree they ran on. Rows: all ten flagged in turn (from
assume-unchanged, then from skip-worktree, so each file carries each flag once) and edited; precondition each time
`git status` naming nothing, no file its index blob, each carrying its flag; refused by ref and under `--message`
naming all ten with their flags in git's order, before the suite, in each mode's words, with the remedy. Four rows.
The S219 log is a `:(literal)` class of one file and has no second name.

Red first, the `adocs` part, against ten cuts of the gate, each a class narrowed to its first file: K09 (every
top-level `.md` as `adocs/plan.md`), K11 (every `.txt` as `*_reading.txt`), K17 (every `.sh` as `S*.sh`), copied
from S408's fast check, and the step's own seven, each other glob class as its first file's literal name. With
case 74 as S408 left it each cut passed (exit 0, no failure); with S415's rows each failed exactly the four new
rows, each refusal naming every second file but its own class's (K09 left out `adocs/specs.md`, K11
`positions.txt`, K17 `measure.sh`, each own cut its class's file). The shipped gate passes both. The mutant
script's G279 to G288 are these ten cuts byte for byte.

`git diff` of the test file against `8a4fdc2` removes 17 lines, none in a case: the usage line, the parts
paragraph, the part check and its message, one comment line before case 1 and the `standing` guard's line. Every
other line of `8a4fdc2`'s file stands in the same order, so no case's text changed; rows and guards are added.

### (2) The parts

`base` (1 to 43) became `base` (1 to 8, 10 to 17, 21 to 28, 9), `sizes` (18 to 20, 29, 36, 37), `numbers` (30
to 35) and `refs` (38 to 43); `standing` (44 to 56) became `standing` (48, 45, 46, 49, 50), `stamps` (44), `table`
(47, 52, 54, 55) and `overrides` (51, 53, 56). Six new fast entries, `TIMEOUT 60` each like every other; no
`TIMEOUT` changed. The boundaries come from per-case times read under load: S408's tree's `base` and `standing`
instrumented with a mark at each case's start, run at nice 10 beside 12 busy loops (`base` 104.8 s, `standing`
125.5 s); the slow cases were 31 (19.8 s), 30 to 35 together (32 s), 38 to 43 (21.4 s), 44 (35.8 s), 53 (20.1 s),
47 (12.8 s), 52 (11.1 s) and 46 (10.9 s), so 30 to 35 and 38 to 43 went apart and 44 stands alone.

What a case inherits. Cases 1 to 43 share the first sandbox and, by the code every part runs, the six block lines;
32 to 35 read the lines 31 saves and 31 amends the commit 30 makes, all `numbers`; 28 reads the second
repository 10 makes, both `base`. Cases 44 to 56 share the sixth sandbox's history: every case after 45 reads V2,
which 45 commits, and 47 and 51 to 56 read C1, which 46 commits; 53 calls `override6`, which 51 defines, both
`overrides`; 49 makes and reads its own side branch. V2 and C1 could not go with every reader, so `stamps`,
`table` and `overrides` first make V2, and `table` and `overrides` C1, by 45's and 46's own commands without their
gate runs, under a guard `all` never takes, each then checking the state it leaves (V2's ledger stamp, as 45
checks it; C1 at HEAD, the checkout clean, C1's ledger V2's), and since round two held to 45 and 46 line by line
by a text guard (below). How it was checked:

- Selection: each part's cases read from a run that prints a mark at each case's start: every case of `all` in
  exactly one part, none in two, none outside `all`, each part's in `all`'s order.
- A static trace, per case, of every variable and sandbox path it reads, to the case or the shared code that last
  wrote it, under `all` and under its part: no read without a writer in its part; where the writer differs, the
  two replays (V2, C1), and the six block lines, which cases among 24 to 42 restore under `all` and the shared
  code sets in a part, to the same values (the dump below).
- A dynamic dump at the start of each of cases 1 to 56, under `all` and under the case's part: the six block
  lines; which sandboxes exist; the first sandbox's branch, status, flags and HEAD subject; and the sixth
  sandbox's branch, branches, subject chain, status, flags, HEAD's file list, `plan.md` at HEAD and in the working
  tree (commit ids masked), the overrides file, and `v1`, `v2`, `s0`, `s0_full`, `c1`, `stamp_v1`, `stamp_v2`,
  `block_v2`, `seed_rows6`. Identical but for three things no case of
  that part reads: the second repository outside `base` (read by 10 and 28 only, both `base`); the side branch in
  `table` and `overrides` (made and read by 49 only); and the first sandbox's HEAD subject in `sizes`, `numbers`
  and `base`'s 9 (18 and 30 commit on it and their gate reads only that commit; 9 reads only `gate.sh`). Case
  55's detached HEAD names a different commit id under each run, `all` and `table` alike, since its commit's date
  differs.

Times, by hand at nice 10, each part and the whole file, three runs each, S408's tree and S415's interleaved, from
clones of each (`8a4fdc2`, and S415's staged tree as a scratch commit): near idle 07:34 to 07:58 (load 0.4 to
1.3; the disk's I/O pressure 53 to 92 %, cause not found, round two below), beside 12 busy loops at nice 0 07:58 to
09:17 (load 12.8 to 14.4), every exit 0; the busy loops gone after (0 of 24 processes alive). Beside the loops
S408's `base` read 105.1 to 106.7 s and `standing` 122.7 to 125.8 s; S415's parts `base` 28.9 to 29.8, `sizes`
20.9 to 22.4, `numbers` 32.9 to 33.6, `refs` 21.7 to 22.2, `standing` 32.3 to 34.0, `stamps` 38.6 to 40.4,
`table` 32.5 to 33.6, `overrides` 33.7 to 34.3 s, every other part 11.9 to 25.0 s; `all` 381.6 to 383.3 s
against 374.2 to 376.5. Near idle S415's parts read 2.6 to 18.9 s. The whole table is in `DEV_MANUAL.md`. These
are round one's test file. The file as shipped, the replay guard in it, timed alone (round three, below): beside
the loops after a 60 s warm-up `standing` 31.7 to 35.2 s, `stamps` 39.0 to 41.4, `table` 32.8 to 33.9,
`overrides` 34.1 to 36.2; `DEV_MANUAL.md`'s table and `tests/CMakeLists.txt` give these.

### (3) Mutants

`adocs/data/S415_script_mutants.py`, 386 cuts: S408's 376, loaded from `S408_script_mutants.py` (not edited), each
written as S408's script writes it (its 362 files byte for byte the files S408's writer makes); and S415's G279 to
G288, the ten red-first cuts above, byte for byte, built from the gate's own call and case 74's `read74`. Each gate
cut runs against every part `tests/CMakeLists.txt` registers, each alone, where S408's ran `all`, so each column is
the cases as the suite runs them since the split; each ledger cut against `tests/test_ledger.py` and the four
parts 44 to 56 run in, their union one column.

The three lessons the coordinator gave:

1. The whole earlier table read: `--table` prints every row of S408's table with its columns and refuses unless the
   rows read are every row the file holds, id by id, and its header's count. Before the run, from the table's
   clone: 376 row lines, 376 ids distinct, 376 read, header 376 of 376, none unread, each among the cuts written as
   the same kind; the ids it printed, sorted, identical to a `grep` of the file's row ids (376 each, `diff` empty).
   The same again before round two's and round three's runs, from each one's clone: 376 of 376, ids identical.
2. The staged diff of the table's tree saved beside the run's log before the run started: round one's at 09:19
   (the run at 09:39, tree `9c048a6`), round two's at 14:15:11 (the run at 14:15:31, tree `516a662`), round
   three's at 2026-12-09 00:50:43 (the run at 00:50:57, tree `44e4bde`), each time the clone's HEAD tree and the
   worktree's index tree the same id and the working tree equal to the index.
   Nothing the table reads changed after round three's: from that tree to the one S415 completes with, only this
   file, `DEV_MANUAL.md`, `adocs/data/README.md` and `S415_script_mutants.txt` change, as the table's header says,
   and no test the table runs reads any of them (a `grep` of the gate test, the audit gate test, the ledger test,
   the guard, the import test, `gate.sh` and `ledger.py`: each hit a message, a comment or a sandbox path).
3. A timeout or a crash: the script can count a crash as a kill and tells it apart. Each test run ends one of four
   ways: an assertion (a FAIL or ERROR line; a kill), a crash (non-zero or a signal and no such line, written
   `exit<n>@<where>` or `signal<n>@<where>`; a kill, counted apart, as every earlier table counted a non-zero
   exit), a timeout (still running after 600 s, its process tree killed from `/proc`, written `timeout@<where>`;
   never a kill, a row with only timeouts is TIMEOUT and the run exits 1), green. The header counts each. In
   round one this held for the gate and ledger rows only: the C, P and I rows ran by the earlier scripts' runner,
   without a ceiling, and their `exit <n>` would have read as an assertion (the fast check's F2; no such cell was
   written). Since round two it holds for every row (below). All three runs: 386 killed by an assertion, 0 by a
   crash alone, 0 timeouts. The reading was tried on hand-made outcomes before the
   run (a non-zero exit, a signal, a timeout, a case number) and on four rows run by the script's own functions
   (the shipped gate green on every part; G279 by 74; G128 by 64; G270 by 41, 68 and 74; L01 as in S408's table);
   and, after it, the timeout path on a hanging tree, the ceiling set to 2 s over a bash whose child and grandchild
   sleep 30 s: `timeout@x` in 2.0 s, both sleepers dead after.

The runs: a clone of the worktree, the staged diff applied and committed there as a scratch commit on a branch; 4
jobs. Round one: 2026-12-07 09:39:15 to 11:45:07, 126 minutes against an estimate of 2 h 15 min, load 0.20 at the
start and 5.94 at the end, 1.92 to 4.76 logged each minute, the disk's pressure 37 to 74 %. Round two, the table in
the tree: at nice 10, 14:15:31 to 16:22:30, 127 minutes against an estimate of 2 h 10 min, load 2.68 at the start
(falling after the timing run's busy loops) and 5.94 at the end, 1.78 to 5.00 logged each minute, the disk's
pressure 38 to 79 %. Round three, the table in the tree, on the final test file and script: at nice 10, 2026-12-09
00:50 to 02:55, 124 minutes against an estimate of 2 h 10 min, 1.92 to 4.93 logged each minute, the disk's pressure
53 to 80 %. Each started under `nohup` and `setsid` through a helper that resets SIGINT and SIGHUP to their
defaults, the script restoring both as S408's does; four live test processes read from `/proc/<pid>/status` a
minute in, `SigIgn` 0x4 each, SIGQUIT alone, so INT and HUP reach them. **386 of 386 killed**: G279 to G288 each by
case 74 alone; every row of S408's table, 376, red on exactly the cases and tests it names there, no column gaining
or losing one; S400's G128 by 64 alone; cases 64 and 72 name 11 and 27 of the 308 gate rows, as in S408's. Round
two's table against round one's, row by row: 386 in both, none in one only, no row's verdict or columns moved; only
the header changed. Round three's against round two's: 386 in both, none in one only, no row's verdict or columns
moved; the rows byte for byte, only the header's date, tree, minutes and loads changed.

### Round two: the fast check's F1 and F2

S415's fast check (2026-12-07 12:35 to 13:32) found two things the code did not hold; the coordinator ruled
both fixed by code, three notes by words, and the table run again whole.

**F1, the replays held to their cases.** Six drift cuts written from the check's description -- case 45's notes
text, its verdict id (S989 for S991, its own precondition updated), its candidate sha, a file added; case 46's
message, one more change committed -- each with the replays untouched, were green in all four of `standing`,
`stamps`, `table` and `overrides` on round one's test file (24 of 24 runs exit 0, no FAIL line), as the check
found. A guard now holds them, outside every case, in the code every part of the sixth sandbox runs: `stamps`,
`table` and `overrides`, which replay, and `standing` and `all`, which run 45 and 46, so a drift is red whichever
part runs. In round two's form (round three, below, keeps a replay's lines whole) it read the test file itself (its
own path from `BASH_SOURCE`): case 45's or 46's lines from its header to the `fi` that closes its part, less each
gate run (the `status="$(run_gate_in ...)"` line and the `if` ... `fi` that checks it), against the replay's lines,
gate runs dropped from them too, between two marker comments added inside the replay blocks; leading blanks
dropped, blank and comment lines skipped, a `fail` line read as `fail` alone; same lines in the same order, or
`FAIL: the V2 replay is not case 45's commands less its gate runs, from line <n>: case 45 [...], the replay [...]`
(C1's, 46's). No line of cases 1 to 74 changed: the test file differs from round one's only in the guard (79 lines
before case 48's block), the two replays' comments and markers, and the C1 replay, which now carries 46's two stale
copies, written and staged before the right one, so it is 46's commands less its gate runs exactly, with no
exception to read past. With the guard: all six drifts red in each of the four parts and in `all` (30 of 30, the
guard's line naming the first line apart; D2 under `all` also red in 44 and 47 as before); three replay-side drifts
-- V2's notes text, C1's message, and C1 in round one's form without the stale copies -- red in each of the four
parts (12 of 12); the shipped file green in the four parts and `all`. Written again from the final file after a
comment's re-wording, the same: 36 of 36 red, shipped green in the five. What it did not hold, as round two's words
had it (round three corrects and widens them): what a line calls (`write_log`, `block6`, `stage6`, `plan6`,
`ledger6`, a variable set before the case) is the same code under both and is not compared; nothing inside a
dropped gate run, a command put inside the checking `if` included; a `fail` line's message. Its FAIL label starts
with no digit, so a table reading `^FAIL: (\d+)` credits it to no case; a run red by it alone would read
`exit1@<part>`, a crash; it reads only the test file, which no row cuts, so it is green in every run of the table.
Cost: the four parts of the sixth sandbox timed again beside 12 nice-0 busy loops, three runs each, round one's
file and the final one interleaved (13:57 to 14:14, no warm-up, load 2.0 to 13.8 by the log), read `standing` 33.1
to 35.1 s against 31.6 to 33.6, `stamps` 41.3 to 42.3 against 40.2 to 40.3, `table` 35.9 to 36.3 against 33.2 to
33.7, `overrides` 36.7 to 37.1 against 33.3 to 34.1, every exit 0, near idle 4.1 to 5.5 s both; the slowest part
42.3 s, 17.7 s inside its 60. (A first attempt at this timing was void: started under `nice -n 10` so its parts
would have run at 19, and stopped by the process group of `$!`, which was `setsid`'s parent; `setsid` had forked,
so its child ran on beside the restarted run for four minutes. Both were stopped by their sessions' groups and the
48 busy-loop PIDs their logs recorded, 51 of 51 then gone by PID, and the timing run a third time alone.)

**F2, every row's runs read alike.** The root, guard and import rows (C01 to C04, P01 to P34, I01 to I10) ran
through S404's, S405's and S408's row functions, whose runner has no ceiling and whose cell for a non-zero exit
with no FAIL line, `exit <n>`, the reading counted as an assertion. `S415_script_mutants.py` now has its own
`root_row`, `guard_row` and `import_row`, each preparing the cut as the earlier script does and running it by
S415's runner: the 600 s ceiling with the process tree killed, and the tokens `exit<n>@<where>`,
`signal<n>@<where>`, `timeout@<where>` (<where> `inputs`, `guard`, `imports`). Shown before the table, with the
ceiling lowered to 5 s in the demonstration only: a guard row whose stand-in test exits 3 with no FAIL line reads
`exit3@guard` and the verdict `crash`, one killed by SIGSEGV `signal11@guard`, `crash`, one printing a unittest
FAIL line `7`, `killed`; an import row (I01's copy) with a stand-in that exits 3, `exit3@imports`, `crash`; a root
row (a clone at HEAD, a stand-in written over its gate test) that exits 4, `exit4@inputs`, `crash`; and for each of
the three kinds a stand-in that hangs with a child and a grandchild under it, each PID written by the stand-in
itself: cut at 5.0 s, `timeout@guard`, `timeout@imports`, `timeout@inputs`, the verdict `TIMEOUT`, and 9 of 9
recorded PIDs gone after, checked by PID in `/proc`; nothing left in the scratch directory. The docstring says the
timeout path reads `/proc` and is Linux-only (the check's N5), and that a precondition line whose label starts with
digits is credited to the first case it names, in a part where that case does not run as well (N2); so does the
README row.

**The notes.** N3: `DEV_MANUAL.md`'s cause for the near-idle disk pressure is "cause not found", with what was
seen (85 to 96 % at 13:12 with nothing of the gate test running, the one visible writer `jbd2/dm-1-8`; an
earlier 10 s sample found no process writing over 1 MB). N4: the table's header names the tree it ran at and
what the completing tree changes after it. N1, the 13 surviving cuts that keep both planted names (an
enumeration, or one pattern covering both), is not this step's defect: S417, filed by the coordinator.

**The table again.** Run whole at the tree holding the final test file and the final script, `516a662`,
the staged diff saved first (sha256 `182fffc1...`); 386 of 386 killed, every one by an assertion, no crash, no
timeout, 127 minutes at four jobs (the runs above). No row's columns moved from round one's: the guard reads
only the test file, which no row cuts; the C1 replay's added commands (two `plan6` and two `stage6`, one
`ledger6 --rev`) call no gate and leave a commit of the same tree; and no C, P or I run crashed or hung under
either runner. The header names the tree it ran at and what the completing tree changes after it.

### Round three: the second fast check's F1

The second fast check (2026-12-07 17:14 to 17:49, cut short by the machine's shutdown) found the guard dropping
gate runs on both sides, so a gate run added to a replay, or a command put on a replay's `status=` line, was
compared to nothing: its two cuts green in all five parts. A replay is its case's commands less its gate runs, so
it holds none. The guard now drops gate runs on the case's side only -- a line starting `status="$(run_gate_in `,
whole, anything after it on the line included, and, when the next line starts `if `, that `if` to its `fi`,
condition and body -- drops nothing more from a replay's lines (blank and comment lines skipped and a `fail` line
cut to `fail` on both sides, as before), and fails `the V2 replay runs the gate ...` (C1's) when a replay's line,
read so, names `run_gate_in`. Only the guard's lines and its comment changed; cases 1 to 74 and the two replay
blocks are byte for byte round two's. The FAIL line's first-differing line number now counts past the case's last
line when the replay is the longer: on a C1 replay with `echo extra` added at its end, the guard's code run alone
read `from line 9: case 46 [(ends)], the replay [c1=...]`, a line both share, in round two's file, and `from line
10 ... [echo extra]` now.

Red first, cuts of my own: in V2's replay a gate run with its checking `if`, a command on a `status=` line, a bare
gate call; in C1's the first two. On round two's file the four `status=` cuts green in all five parts, 20 of 20, as
the check found; the bare call already red there, 5 of 5, a line the replay's side did not drop. With the change
all five red in each part, 25 of 25, by the new line. Still red with the change, each by the guard's line: the 36
earlier drift runs (D1 to D6 and the three replay-side drifts in the four standing parts) and the check's six ways
of breaking the extraction (45's header renamed, a second line starting like 46's header, V2's from-marker removed,
C1's to-marker removed, V2's to-marker re-indented, both of 45's extractions emptied) in all five parts, 30 of 30.
The shipped file green in the five. Each red run printed one FAIL, the guard's: 96 of the 121 runs, at four jobs at
nice 10 from a clone of `8a4fdc2` holding each file, 2026-12-08 23:51 to 23:59. After the comment's last re-wording
(the code the same) the cuts were written again from the final file and run again, 2026-12-09 00:33 to 00:40: G1 to
G5 and X1 to X6 red in the five parts, D1 to D6 and Q1 to Q3 in the four, 91 of 91, one FAIL each, the guard's; the
shipped file green in the five. Removing C1's to-marker, or re-indenting V2's, now reads as a replay running the
gate, the extraction running on to a later gate run.

What the guard does not hold, as its comment, `DEV_MANUAL.md` and this file now say: a command put on a case's
`status=` line, or in the condition or body of the `if` that checks it, which is not compared though it can change
the history under `standing` and `all` and not in the parts that replay (the check's `r6 commit --allow-empty` on
46's last gate run: HEAD past C1 under `standing` and `all`, every case green); what follows `fail "...";` on a
line starting `fail `; what a line calls, which reaches both alike only while it is set by the code every part of
the sixth sandbox runs, before case 48's block, and changed by no case (48 runs before 45 only in `standing` and
`all`, 44 between 45 and 46 only under `all`); and the guard itself: deleting it is green.

Times, the file as shipped, timed alone at nice 10 from a clone of `8a4fdc2` holding it, three runs each,
2026-12-09 00:40 to 00:49: near idle (load 1.0 to 1.2, I/O pressure 72 to 93 %) `standing` 4.4 to 4.6 s, `stamps`
4.4 to 4.7, `table` 4.5 to 5.1, `overrides` 4.2 to 4.3; beside 12 nice-0 busy loops after a 60 s warm-up (load 8.0
to 13.6, I/O pressure 22 to 31 %) 31.7 to 35.2, 39.0 to 41.4, 32.8 to 33.9 and 34.1 to 36.2 s; every exit 0, the
slowest part 41.4 s, 18.6 s inside its 60; the loops' 24 processes, the `timeout` PIDs from `$!` and their loop
children, stopped by PID, 0 alive after. A first timing, 23:59 to 00:08, on the file before its comment's last
re-wording (the code the same), read 34.2 to 35.4, 40.0 to 41.2, 32.7 to 35.5 and 35.9 to 36.6 s beside the loops;
it is kept with the evidence, not used. These replace the earlier figures where `tests/CMakeLists.txt` and
`DEV_MANUAL.md` state the shipped file's times. Round two's guard timing read load 2.0 to 13.8 in its log, its
first loaded runs with no warm-up, not the 12 to 14 this file gave (corrected above).

**The table again.** Run whole at the tree holding the final test file, script and `tests/CMakeLists.txt`,
`44e4bde`, the staged diff saved first (sha256 `0d612a28...`): 386 of 386 killed, every one by an assertion, no
crash, no timeout, 124 minutes at four jobs at nice 10, 2026-12-09 00:50:57 to 02:55:11 (the runs above). No row's
columns moved from round two's: the rows are byte for byte round two's, only the header's date, tree, minutes and
loads differ; the guard reads only the test file, which no row cuts. A first start at 00:11:11, tree `0215a66`, I
stopped 46 rows in, at 00:31:41, by its session's group, when I found the guard's comment over-claiming (it said a
replay naming `run_gate_in` anywhere is red; comment lines are skipped and `fail` lines cut first); its logs are
kept with the evidence, not used, and the red-first set and the timing were run again on the re-worded file
(above).

The other notes: the script's docstring and the README row say that a process which has left the tree and keeps the
output pipe open makes a run wait, after the kill, until it ends, with no bound, and that a run killed at the
ceiling skips the test's EXIT trap and leaves its sandbox under `TMPDIR` (N4, N5); `DEV_MANUAL.md`'s list of the
edits after which the tables are run again names the process guard, `tests/test_src_starts_no_process.py`, apart
from the replay guard (N9).

### (4) and (5)

`tools/gate.sh` is not edited (`git diff 8a4fdc2 -- tools/gate.sh` empty), nor anything under `src/`.
`DEV_MANUAL.md`: case 74's rows by a second name, the six new entries with the parts, what each inherits and how
that was checked, the replay guard and what it holds and does not, the timing table (its four rows for the sixth
sandbox's parts the file as shipped), the disk pressure's cause not found, and S415's mutant set, its reading of
every row and its command; one sentence of the S359 and S400 paragraph, "as the mutant set does", now "as the
mutant sets did until S415's, which runs each part". `MANUAL.md` checked again in round three: it names
`tools/gate.sh` only for the `Bench:` line a commit carries; no change. `adocs/data/README.md` has a row for each
new file and `python3 -I -B adocs/data/S414_index_check.py` exits 0 (`S414-INDEX-OK`). S403's step file gains its
fourth amendment, item (9), appended, nothing above it changed; round two adds (c) to it, the guard on 3.2, and
round three names the guard's `${3:-}` there. `tests/CMakeLists.txt`'s comments name the parts and their times
beside the loops, the file as shipped (round three's timing). Round two: TESTS 99 of 99 in both builds and the
format check green, 2026-12-07 16:23:54 to 16:39:14; the real gate under `--message` with the commit draft on the
staged tree `f5253df`, 16:39:28 to 16:54:50, `GATE-DONE 4586026 (no src/ change, no signature owed)`;
`tools/plan_prose_check.py` in its default, `--prose`, `--citations`, `--touches` and `--gate` modes, 0 flagged
each, and `tests/test_plan_citations.py`, 20 tests OK. Round three: TESTS 99 of 99 in both builds and the format
check green, 2026-12-09 02:56:51 to 03:11:49; the real gate under `--message` with the commit draft on the staged
tree `4fb6e25`, 03:12:01 to 03:26:58, `GATE-DONE 4586026 (no src/ change, no signature owed)`; on that tree
`tools/plan_prose_check.py` in its five modes, 0 flagged each, `tests/test_plan_citations.py`, 20 tests OK, and
`S414_index_check.py`, `S414-INDEX-OK`.
