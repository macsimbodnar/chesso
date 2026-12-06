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
