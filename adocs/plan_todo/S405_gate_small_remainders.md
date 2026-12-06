id:         S405
goal:       the gate's small remainders from S400, one step: a symlinked `Log |` path judged the same in both modes, the marker printed when a signal stops the gate, a probed binary's child that leaves its process group, `stty tostop`, and two cuts of the probe's clock that survive S400's rows -- the start cached at the gate's first probe, and the deadline doubled
accepts:    (1) a tracked symlink named by a `Log |` line: a test first, red today -- under `--message` the gate reads the file the link names, by ref the link's own blob, its target path, so the two modes judge different text -- then the path refused in both modes when its index entry is not a regular file, or both modes made to read the same text, the step saying which and why; (2) on INT, TERM or HUP the gate prints `GATE-FAILED: exited 0` while it exits 130, 143 or 129, since the exit trap reads `$?` as 0 (the S167 form, seen by S400's fast check on S400's gate for all three and on `83ed040`'s for INT and TERM): a test first that sends each signal to a gate mid-suite and reads the marker and the exit status, red today, then the marker naming the signal and the exit status kept, in bash 3.2 forms; (3) a child of a probed binary that leaves the binary's process group (`setsid`) or outlives a binary that ended normally: handled, with a case, or a decision proposed recording that chesso starts no such child and the gate owes nothing; (4) `stty tostop`: a probed binary runs in a background process group, so with `tostop` set on the terminal one that writes to the terminal is stopped by SIGTTOU and the gate reports the deadline: noted in `DEV_MANUAL.md` with the remedy, or handled with a case run under a pty; (5) the probe's start cached at the gate's first probe: a later probe in the same gate run -- the parent's bench after a fresh `--build-parent` build, which takes minutes -- would count from the first probe's start and be refused though it ran inside its own deadline, and no case of S400's puts a slow step between two probes, so that cut survives them: a row with a step longer than the deadline between two probes of one gate run, the gate ending `GATE-DONE`, red on that cut; (6) the deadline doubled: case 60 allows 10 s over the sandbox's 3 s deadline, for load, which admits a probe that waits twice the deadline: a row whose binary answers after the deadline and before twice it, refused naming the deadline, red on that cut, case 60's allowance left as it is; (7) each new rule's mutants killed, in S400's script form; the TESTS gate in both builds and the format check green; `DEV_MANUAL.md` follows; no `src/` change
touches:    tools/gate.sh, tests/test_gate_script.sh, adocs/data/ (the mutant script and its table), DEV_MANUAL.md
excludes:   the probe on the Mac's bash 3.2, which is S403's; build inputs outside `src/`, which are S404's; every other gate rule
decisions:  DEC-171
closes:
paused_by:
author:
done:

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
