id:         S405
goal:       the gate's small remainders from S400, one step: a symlinked `Log |` path judged the same in both modes, the marker printed when a signal stops the gate, a probed binary's child that leaves its process group, `stty tostop`, and two cuts of the probe's clock that survive S400's rows -- the start cached at the gate's first probe, and the deadline doubled
accepts:    (1) a tracked symlink named by a `Log |` line: a test first, red today -- under `--message` the gate reads the file the link names, by ref the link's own blob, its target path, so the two modes judge different text -- then the path refused in both modes when its index entry is not a regular file, or both modes made to read the same text, the step saying which and why; (2) on INT, TERM or HUP the gate prints `GATE-FAILED: exited 0` while it exits 130, 143 or 129, since the exit trap reads `$?` as 0 (the S167 form, seen by S400's fast check on S400's gate for all three and on `83ed040`'s for INT and TERM): a test first that sends each signal to a gate mid-suite and reads the marker and the exit status, red today, then the marker naming the signal and the exit status kept, in bash 3.2 forms; (3) a child of a probed binary that leaves the binary's process group (`setsid`) or outlives a binary that ended normally: handled, with a case, or a decision proposed recording that chesso starts no such child and the gate owes nothing; (4) `stty tostop`: a probed binary runs in a background process group, so with `tostop` set on the terminal one that writes to the terminal is stopped by SIGTTOU and the gate reports the deadline: noted in `DEV_MANUAL.md` with the remedy, or handled with a case run under a pty; (5) the probe's start cached at the gate's first probe: a later probe in the same gate run -- the parent's bench after a fresh `--build-parent` build, which takes minutes -- would count from the first probe's start and be refused though it ran inside its own deadline, and no case of S400's puts a slow step between two probes, so that cut survives them: a row with a step longer than the deadline between two probes of one gate run, the gate ending `GATE-DONE`, red on that cut; (6) the deadline doubled: case 60 allows 10 s over the sandbox's 3 s deadline, for load, which admits a probe that waits twice the deadline: a row whose binary answers after the deadline and before twice it, refused naming the deadline, red on that cut, case 60's allowance left as it is; (7) each new rule's mutants killed, in S400's script form; the TESTS gate in both builds and the format check green; `DEV_MANUAL.md` follows; no `src/` change
touches:    tools/gate.sh, tests/test_gate_script.sh, tests/test_src_starts_no_process.py, tests/CMakeLists.txt, adocs/data/ (the mutant script and its table, their rows in README.md), DEV_MANUAL.md, adocs/plan_todo/S403_gate_tree_part_on_the_mac_bash_3_2.md (its amendment)
excludes:   the probe on the Mac's bash 3.2, which is S403's; build inputs outside `src/`, which are S404's; every other gate rule
decisions:  DEC-171
closes:
paused_by:
author:     Opus 5.5 subagent, 2026-12-06, briefed by the coordinator
done:       2026-12-06, accepts (1) to (9) hold: cases 71 and 72 red first on `86098fd`'s gate in 8 rows, case 73 green there by design, the clock being right already, and red on the cuts G252 and G253; all three green on S405's; the mutant table (run 3, 91 min at four jobs, load 0.31 to 5.45, no busy loops of S405's) 344 of 344 killed, each S405 cut by its own case, G128 by 64 alone, after two void runs whose tests started with SIGINT or SIGHUP ignored; TESTS 87 of 87 in both builds and the format check green; the gate under `--message` on the staged tree `GATE-DONE 4586026`; `DEV_MANUAL.md` follows, `MANUAL.md` checked, no change; no `src/` change, so no Debug self-play is owed (DEC-141: the step touches neither `make_move`, the generator nor the search). Moved onto `7f54092` before the stamp. After that gate of 22:13 only text changed, for the fast check: `DEV_MANUAL.md`, the guard's docstring in `tests/test_src_starts_no_process.py` (its 33 mutant rows re-run in the foreground, identical to the table, which is byte for byte as run), and this file's `touches:` and stamp; the coordinator's gate runs on the final tree. Every command and its output in the hand-back's `S405_checks.txt`

## Why

Small things S400 and its two fast checks found in `tools/gate.sh` and left out of S400's scope. A symlinked log is
the one way left for `--message` and a by-ref run to read different evidence for the same block. The marker after a
signal says the gate exited 0 when it did not, which a watcher reading the marker reports wrong. The next two are
edges of S400's own process group: a child that leaves it is not killed at the deadline, and `tostop` turns a
binary writing to the terminal into a deadline refusal. The second fast check's two surviving cuts are the probe's
clock: a start cached across probes would refuse the parent's bench whenever `--build-parent` builds the parent
afresh, and a doubled deadline is admitted by case 60's allowance; both survive S400's rows only for want of a row.
Filler under DEC-171: none reaches play, the UCI surface or a reported score.

## Order and price

After S400; gates in compile windows, minutes.

## Amendment, 2026-12-06 (S404's second round, by the coordinator's ruling)

Two items added, from S404's mutant runs and S404's fast check; nothing above is changed.

- (8) S400's `G128_trap_does_not_kill` survived twice, so its kill depends on load. S404's first full mutant
  run, six jobs at a one-minute load near 7 for 44 minutes, killed 253 of 254 and not it; case 64 then killed it
  in 3 of 3 runs by hand at load 1.4 to 5.8, and S404's fast check killed it in 11 of 11, each by case 64 alone: 3
  near idle, 5 under 12 busy loops at nice 0, 3 under the loops at nice 10 (load about 19). S404's second fast
  check saw it survive once more, in a 20-row sample of the committed table (four jobs, nice 10, the `all` part,
  load 4.4 to 5.0), then killed by case 64 in 7 of 7 runs against the `tree` part (3 alone at load 3.5 to 4.1, 4
  in parallel); S404's round-two table, four jobs at load 2 to 7.7, killed it. The reading, by S404 and by its fast check: case
  64 sends its INT only after polling every 0.1 s for the stub's two pids, so if more than the sandbox's 3 s
  deadline passes between the stub's start and the INT landing, the deadline kills the group first and the trap
  is never what ends the run. Reproduce it or record it: either case 64 made to fail by name when the deadline and
  not the trap ended the run (an edit to case 64, its other assertions kept byte for byte), or the reason it
  cannot happen at the loads the suite runs at recorded with the readings.
- (9) `test_gate_tree`'s headroom: S404's fast check read S400's `tree` part at 51.2 and 54.6 s of its 60 at nice
  10 under 12 busy loops at nice 0 (load about 19), exit 0, against 20.8 to 21.7 s near idle and 28.7 to 29.8 s
  under the loops at nice 0. A niced TESTS run beside a nice-0 load that fills the machine would bring it within
  about 5 s of its limit. Measure it under `ctest` at that load, and either split the part or record the margin
  and the load it holds at.

## Work

Everything run on the workstation, 2026-12-06, in the worktree `chesso-s405` at `86098fd`, the staged work moved
onto `7f54092` at the end by a saved diff applied three-way (no conflict; every path outside S405's the blob of
`7f54092`'s tree, S405's own lines the same); every command and its output, with the one-minute load beside each
timing, in the hand-back's `S405_checks.txt`. Sandboxes: the test's
own under `/tmp/chesso-gate-smoke.*` (`mktemp -d`, removed by the test), everything else under `.tuning/s405/`.

**(1) A `Log |` path git holds as a link.** Refused in both modes, not made to read the same text. Under
`--message` the entry is the index's (`git ls-files -s -- <path>`), by ref `<ref>`'s tree's (`git ls-tree <ref>
-- <path>`); mode 120000 at exactly that path is refused, `the 'Log |' line names [<path>], which <the staged
tree | HEAD> holds as a symbolic link, not a file; commit the log itself at that path`, before either mode's
existence question. Why refuse: a log is evidence the commit carries, a link carries only a path, whose target can
be outside the tree, change, or vanish; making by-ref read the target would need its own resolution of relative
and absolute targets against `<ref>`'s tree, and a link out of the tree would still have to be refused, so both
roads end in a refusal for the case that matters, and the refusal is six lines. No `Log |` line in `git log` at
`86098fd`, 48 lines in 48 commits over 47 paths, names a link (each is mode 100644 in its own commit's tree, and
`git ls-files -s | grep ^120000` is empty at `86098fd`). Case 71.

**(2) The marker after a signal.** INT, TERM and HUP are trapped: each sets `stopped_by` and exits 128 + n; the
exit trap kills the probed group as before, prints `GATE-FAILED: stopped by SIG<name>, exit <status>`, clears its
own traps for that signal and kills the gate with it, so the caller sees death by the signal (a calling bash
script stops after a Ctrl-C, which it would not after a plain `exit 130`). bash 3.2 forms only (`trap`, `kill
-<name> $$`, no `wait -n`). The cost, recorded in `DEV_MANUAL.md`: a signal sent to the gate's PID alone while a
suite command runs is acted on when that command ends, since bash runs a trap between commands; before S405 TERM
and HUP ended the gate at once and orphaned the suite command, and INT to the PID alone was ignored. Sent to the
group (Ctrl-C, hangup, `kill -TERM -- -<pgid>`) it is immediate. Case 72. A signal ignored when the gate started stays ignored, since bash cannot trap it: a gate
started as a background job of a script has INT ignored, under `nohup` HUP, and keeps the old behaviour for it
-- not stopped, no marker -- while TERM still stops it (`SigIgn` read per launch form; case 72 run so); recorded
in `DEV_MANUAL.md` with the check, `trap -p INT HUP`.

**(3) A probed binary's child that leaves its group or outlives it.** Not handled; a decision proposed (the
hand-back's lines, P1): `src/` starts no process, so the gate owes chesso nothing there, and the premise is held by
`tests/test_src_starts_no_process.py`, its own fast entry by the coordinator's ruling: the C and C++ sources git
tracks under `src/`, comments and literals blanked, may call none of `fork`, `vfork`, the `exec` family,
`posix_spawn(p)`, `popen`, `system`, `setsid`, `daemon`, `clone(3)`; members and names that merely contain one
pass, `std::thread` is no process. Each name is first found when planted in a sandbox copy of `src/` (from a list
written out apart from the reading's own), each call form found and each non-call form passed, an untracked file
not read; observed red, 5 of 5 tests, on a tracked `fork()` planted in a clone; the tree's only word matches are
prose in comments, `src/evaluation.hpp:444` (a chess fork) and `src/transposition_table.hpp:90` (the memory
system). Observed with stubs through the gate's own `probe_of`
(`.tuning/s405/tostop/`): a `setsid` child of a hung binary survives the deadline's kill (`Ss`, its own session);
one that keeps printing to the inherited pipe held the gate's read to 8 s against a 3 s deadline; a child left by a
binary that ended normally keeps running in the binary's old group. Handling either needs descendant tracking
that bash 3.2 and macOS do not give (no cgroups, no subreaper without a C helper; a `ps` walk races the
reparenting). Noted in `DEV_MANUAL.md`.

**(4) `stty tostop`.** Noted in `DEV_MANUAL.md` with the remedy, no handler. Observed under a pty with the gate's
own `probe_of` (`.tuning/s405/tostop/pty_run.py`): with `tostop` on, a stub writing one line to stderr, and one
whose `sh` prints `Segmentation fault`, were refused at the 3 s deadline; with `tostop` off, or with stderr in a
file, both read normally; a quiet stub read normally with `tostop` on. The release binary writes nothing to stderr
(`LOG_*` compile out under `NDEBUG`, `src/log.hpp`). Remedy: `stty -tostop`, or stderr redirected, as every
detached run already has it.

**(5) and (6) The probe's clock.** `86098fd`'s gate counts each probe from its own start and the deadline
single, so no gate change; two rows that S400's lacked, case 73: a `--build-parent` run whose parent build (the
cmake stub, 4 s) sits between the bench and the parent's bench, past the 3 s deadline, ending `GATE-DONE 12345
(no functional change)`, red on G252 (start cached at the first probe); and a binary answering 5 s into its bench,
refused naming the deadline in under 10 s, red on G253 (deadline doubled). Both pass on `86098fd`'s gate, as they
must.

**(8) G128.** Case 64 edited, its other assertions byte for byte: the sandbox gate it runs has a 30 s deadline
(swapped in before the run, the 3 s one restored after, the swap asserted), and the case fails by name when the
output carries the deadline's refusal. Shown deterministically in scratch copies of both tests with the INT sent
`G128_DELAY` seconds after the poll saw the stub's PIDs (a sleep standing in for load), the `tree` part, no busy
loops: with no delay, `86098fd`'s test kills the G128 cut of `86098fd`'s gate and S405's kills S405's; with a 4 s
delay, past the sandbox's 3 s deadline, `86098fd`'s test **passes on the cut** -- the deadline killed the group,
not the trap -- and S405's kills it, the stub outliving the gate; each unmutated gate passes both tests either
way. Then S405's test on the cut under 12 busy loops at nice 0, the test at nice 10: killed 10 of 10, each by case 64 (the stub outliving the gate), 40 to 42 s a run, load 5.6 rising to 21.2 (16:51 to 16:58), every loop stopped from its pid file and checked gone. And cases 64 and 72 first ask whether their signals can
reach the gate: SIGINT, and for 72's HUP row SIGHUP, ignored at the shell's entry (`trap -p` reading `trap -- ''
SIGINT`) fails by name, since bash cannot trap such a signal -- found when the first mutant table read 64 and 72 red
on every cut, (7). `ctest` restores both for each test (3.28.3: `bash -c 'ctest -R test_gate_stops &'` and under
`nohup`, green), so the gate's own runs are not hit.

**(9) The `tree` part's headroom.** Split, by the measurement the amendment asked for: S400's `tree` part read
45.0 to 53.7 s at nice 10 under 12 nice-0 loops and timed out 5 of 5 at nice 19. Now `tree` (57 to 59, 62 to 64,
71), `probe` (60, 61) and `stops` (72, 73), two new fast entries; the case selection proven by parsing both files'
part guards, and by a copy printing each case as it starts, every part run once, which reads the same: `86098fd`'s `tree` 57 58 59 60 61 62 63 64, S405's `tree` 57 58 59 62 63 64 71 and `probe` 60 61, `all`
unchanged but 71 72 73 after 64. After: near idle 4.5 to 4.9, 17.4 to 18.0 and 12.1 to 12.2 s; at nice 10 under the
loops 32.6 to 34.1, 23.8 to 24.7 and 19.3 to 19.5 s; at nice 19 `tree` and `probe` still time out, `stops` 57.1 to
57.9 s -- the scheduler's weight, not a part's size (the coordinator's ruling: recorded, not chased). The table is
in `DEV_MANUAL.md`.

**(7) Mutants, TESTS, documents.** `adocs/data/S405_script_mutants.py`, 344 cuts: S404's 288 loaded unedited,
S405's G235 to G257 over every line S405 added to the gate, P01 to P33 over the guard. Its table,
`adocs/data/S405_script_mutants.txt`, written whole at four jobs in 91 min, 20:08 to 21:39: the log's own lines
read a one-minute load of 0.31 at the start and 5.45 at the end, and a load logged every minute ran 1.93 to 5.05; no
busy loops of mine, only edits to documents meanwhile. 344 of 344 killed: each S405 gate cut by the case written for it (G235 to G238 and G240 to G243 by 71 alone, G244 to G251, G255 and G256 by 72 alone, G252 and G253 by 73 alone; G239, G254 and G257 by many cases, 71 or 73 among them), each P cut by the guard's test written for it, S400's G128 by case 64 alone, and every row of S404's table red on what that table names; 64 and 72 name 10 and 24 of the 277 gate rows. Two runs before it are void and not used. The first
(16:58 to 19:38, 344 of 344 "killed") had its runner started as a background command of a script, so every test
began with SIGINT ignored, which bash cannot trap: the gate ignored case 64's and 72's INT and both cases read red on
all 277 gate rows (S404's table names them on none but G128), so 11 rows -- G128, G244 to G251, G255, G256 -- had no
kill but theirs. Shown: the `stops` part run as `bash -c '... &'` fails 72/INT, exit 0 and the caller going on, the
same in the foreground passes, and R03's mutant alone passes 72; `ctest` started the same way passes (it restores
the default). The second (20:01), under `nohup`, showed its tests with SIGHUP ignored (`SigIgn` 0x5) and was stopped
at 20:03 by its recorded group. Fixed: the script restores SIGINT's and SIGHUP's handlers when started with them
ignored, and cases 64 and 72 fail by name on that precondition; the third run's tests read `SigIgn` 0x4, SIGQUIT
alone. The quick runs by hand before any table, in the foreground, had already killed each signal cut by 72's rows
and G128 by 64 (`S405_checks.txt`). TESTS in both builds under `unshare`, nice 10: 87 of 87 in each build, none skipped, and the format check green, 21:41 to 21:56 (`ctest` 428 and 432 s); the gate under
`--message` on the staged tree: `GATE-DONE 4586026 (no src/ change, no signature owed)`, 87 of 87 twice, the standing line at the ledger's 68 rows, 21:58 to 22:13. `DEV_MANUAL.md` follows: the linked log, the signals and the group form, a signal ignored at the gate's start,
what the deadline cannot reach (a `setsid` child, a child outliving the binary, the guard, `tostop` and its remedy),
cases 71 to 73 and the preconditions, the split with its timing table, the S405 set and its command; `MANUAL.md`
checked, no change (the gate is not on the UCI surface). No `src/` change.
