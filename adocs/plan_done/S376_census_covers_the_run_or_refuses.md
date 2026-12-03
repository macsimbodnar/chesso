id:         S376
goal:       the load census reads `S152-LOAD: STANDS` only for a census that covers the run it is read for, from its first game to its end and logged against that run's own process; a census that stops early or belongs to another run is refused
accepts:    (1) `adocs/data/S152_load_census.py read` takes the run's end and the run's process id and refuses (the verdict a reading stage treats as untestable, never `STANDS`) when the last block is more than the gap limit before that end, or when any block's `run` field names another process; (2) its self-test gains one case for each refusal, built as the finding built them (the claim's census cut after its first fifteen blocks; a census that ended before the launch), each seen failing first on today's script, and one case showing a covering census of the right run still stands; (3) `adocs/data/S152_reading.sh` and `adocs/data/S375_reading.sh` pass both values at every place they read a census, taken from the run's own files (the end from the marker's time or `games.pgn`'s last write, the process id recorded by the stage that launches the run, written where the reading finds it) and never from an argument the operator types; (4) both real censuses of S152 (the claim's and the second control's) still read `S152-LOAD: STANDS` through the new check, with the figures the record holds, printed in the step file; (5) every existing self-test of the census and of the two reading scripts passes, `bash -n` is clean, and the fast suite is green in both builds; (6) `DEV_MANUAL.md` says what the census refuses
touches:    adocs/data/S152_load_census.py, adocs/data/S152_reading.sh, adocs/data/S375_reading.sh, tests (the census self-test's registration if it changes), DEV_MANUAL.md
excludes:   the census's thresholds (120 CPU-s in ten minutes, 240 an hour) and what counts as a foreign process; anything that reaches fastchess or a game; the watcher's four exits; re-reading S152's claim, which stands as read
decisions:  DEC-382, DEC-383, DEC-385, DEC-171
closes:     2026-12-03_claim-F02
blocks:     S375
paused_by:
author:     Opus 5.5 subagent, briefed by the coordinator (DEC-185)
done:       2026-12-03 08:26 -- `S152_load_census.py read` now requires `--run-start`, `--run-end` and `--run-pid` (repeatable). Through the existing `S152-LOAD: REFUSED` path (exit 2) it refuses a census: - whose last block is more than 180 s before the run's end; - with no block of the run's; - any of whose kept blocks (the last at or before the first game, and all after it) is logged against another PID. Blocks up to the first game that name another process are an earlier run's on a reused path. They are dropped before the trim, so a restart is held to the same 120 s late start as a first launch (the fast check's defect, fixed red-first).  Both reading stages take the three values from the run's files: `launched` and `run pids` from preflight.txt, the end from games.pgn's last write. Each stage writes `run pids` just before `launched`: its own PID (a gauntlet's `rating.sh` keeps it through the exec; a probe's fastchess is its child), plus its parent's when that parent is the `setsid` that forked it. That parent is `$!` and the census's `run` in both S152 launches, so the finding's literal "stage's `$$`" rule would have refused both. A run directory with no `run pids` is refused before the census. The probe stage takes the same check. No launch or watcher change.  Red, observed: - the census self-test with the new arguments accepted and ignored: 6 failures, all refusals; - the new void-anchor cases 5 to 8 on the HEAD `S152_reading.sh`: 5 failures; - the fast check's restart case on the staged script: 2 failures.  Green: - census self-test 30 ok; `test_s152_void_anchor` 14 ok; - S152_gauntlet_reading, S152_probe and S267 self-tests: 0 failures; - `bash -n` and py_compile clean; clang-format check (22) exit 0 at the first hand-back; - a mutant without the PID check fails 2 cases, one without the end check 1.  Accept (4): both real S152 censuses read STANDS through the new check, with figures identical to the recorded LOAD files; the finding's two reproductions read REFUSED. `S375_reading.sh` was patched the same way and checked in a sandbox. `DEV_MANUAL.md` says what the census refuses; `MANUAL.md` needs nothing (no UCI surface).  Known gap: no test runs the `run pids` writer; it is checked by hand at each launch, and its test goes to S372. Fast check: one real defect in the change, fixed first and red first (a restart whose watcher logs its first block after the first game was refused on the earlier run's block), two loose sentences corrected; no test runs the `run pids` writer: the coordinator checks the line at every launch and the test goes to S372. The fast suite green in both builds and the format clean under tools/gate.sh; no src/ change. Implemented by an Opus subagent; reviewed, stamped and committed by the coordinator.

## Why

`adocs/audit/2026-12-03_claim.md`, finding F02: the pre-registration makes the census the only thing that decides
abort clause (4), and the census never checks that it spans the run. A watcher that dies while the run plays on, or
a wrong census path, reads `S152-LOAD: STANDS` over the part it saw. The finding reproduced both on the claim's own
files. Neither of S152's runs hit it: the reviewer checked both censuses by hand (full coverage, every gap 61 s or
less, every block against the recorded wrapper process).

**Reach (DEC-171).** It cannot move a game. It can let a run be read as standing with hours of its play untested
for load, and S375's reading reuses the census, so it lands before S375's first probe.

## For the implementer

The finding's suggested resolution is the starting point, not a specification: where the run's end and process id
come from is to be read from the scripts (`rating.sh` is exec'd by the stage, so the stage's `$$` is the run's).
The probe stage reads a census too; say whether it passes through the same check and why. A reading stage must not
be able to stand on a census it could not test: the refusal's wording and exit are the existing `Refused` path's.

## The implementer's results, 2026-12-03

Written 2026-12-03 07:40 CET by the S376 implementer, in worktree `/home/max/ws/chesso-s370` (HEAD
`0178dd8`, S370 staged in its index, S376 unstaged on top). Evidence files: `.tuning/coord/S376/evidence/`.

### Design (written before the code)

**The finding's suggested PID rule would refuse both of S152's own runs.** Each census header names the PID the
watcher was given, `$!` of `nohup setsid -w nice -n 10 <stage> &`. In both S152 runs that PID is the `setsid`,
not the stage: `setsid` forks when it leads its process group, and the coordinator's shell runs with job control.
From the censuses: `3007043 ppid 2540 setsid "setsid -w nice -n 10 adocs/data/S152_reading.sh gauntlet"` and
`3007044 ppid 3007043 bash "bash /home/max/ws/chesso/rating.sh"`; the second control likewise, 3805723 (`setsid`)
and 3805724 (`rating.sh`). The stage's `$$` is 3007044, rating.sh's after the exec, and no header names it. Shown
again in scratch with the stage's own two lines (`evidence/launch_demo_*`): job control on (the coordinator's Bash
tool) gives `$!` = the `setsid`, which is the stage's `$PPID`; job control off gives `$!` = the stage's `$$`.

- **The run's PIDs.** The stage that launches the run writes `run pids    <$$>[ <$PPID>]` into `<OUT>/preflight.txt`
  just before `launched`, after the wait for a quiet machine, so a preflight with `launched` from this version
  always has it. `$$` is the stage, which rating.sh keeps through `exec` (a probe's fastchess is its child).
  `$PPID` is added only when `/proc/$PPID/comm` is `setsid`, the one forking wrapper of the launch form; it waits
  for the run (`-w`). A plain shell parent is never accepted: everything else it ran would count as the run's.
- **The run's end.** `games.pgn`'s last write, `stat -c %Y`. fastchess writes each game as it ends, nothing
  rewrites the file (rating.sh, the void-anchor solve and the pooled sweep all write elsewhere), and it marks the
  end of play, which is what clause (4) covers. The marker has no time in any file of the run. Only the console's
  mtime would give one, and the console's path is an operator argument. No `games.pgn`, or an empty one: `read`
  refuses (`fail`). Nothing was played to read.
- **`S152_load_census.py read`** takes `--run-start`, `--run-end`, `--run-pid` (repeatable). All three are now
  required: a census not tied to its run gives no verdict (an argparse error, exit 2, not STANDS). New refusals
  use the existing `Refused` path (`S152-LOAD: REFUSED ...`, exit 2): (a) any kept block (the last at or before
  the first game, and every block after it) whose `run` is not one of the PIDs given; (b) a last block more than
  `MAX_GAP` (180 s) before the end; (c) no block of the run's at all. A void run's restart, or a re-probe under
  the same name, reuses the census path (`.tuning/s152_<run>.census`, appended). **Corrected by the fast check
  (below):** the first hand-back said here that "the start trim already drops the earlier run's blocks". That
  holds only when the restart's watcher logged before `launched`. Blocks up to the first game that name another
  process are now dropped before the trim. `read` prints one more line before the verdict: `covers the run: first
  block N s before its first game, last block M s before its end, every block logged against process P`.
  Thresholds, DAEMONS and classification are unchanged.
- **The reading stages.** `S152_reading.sh read` and `S375_reading.sh read` take all three values from the run's
  files and pass them. A run directory with no `run pids` line (launched before S376, S152's two among them) is
  refused by `fail` before the census (`S152-READ-REFUSED ... no 'run pids' line`). S152's readings stand as
  recorded and are not re-read (excluded).
- **The probe stage** goes through the same check. `read probe` is the same code path, and the probe stage writes
  `run pids` and `launched` on the same lines before it starts fastchess. Why: a probe's admission (A0) also
  rests only on its census, so a probe census cut early, or another run's, would admit an anchor whose load was
  never tested.
- **What the coordinator's launch and watcher must do: nothing changes.** Same launch line, same watcher (`--run
  "$2"` = `$!`), same `read` arguments. Considered and rejected: making `$!` the stage (launch change), or having
  the watcher read the PID from `preflight.txt` (watcher change). Both cost a launch-procedure change, and the
  recorded `setsid` covers the same case.

### Red, observed before the change

The census self-test was run on today's logic with only the new arguments accepted and ignored (the stub, so that
the cases could call them): **6 failure(s)**, exactly the refusals; the cases that must stand were `ok`
(`evidence/census_selftest_red.txt`):

```
ok    a census covering the run, logged against its process, stands: got 'S152-LOAD: STANDS', want 'S152-LOAD: STANDS'
FAIL  the same census cut after its first fifteen blocks is refused: got False, want True
FAIL  another run's census that ended 35 minutes before the launch is refused: got False, want True
FAIL  a census covering the span, logged against another process, is refused: got False, want True
ok    a census logged against the setsid that forked the stage, recorded beside it, stands: ...
ok    an earlier run's blocks before this run's first game are not read: ...
FAIL  read: another run's census prints S152-LOAD: REFUSED, exit 2: got 0, want 2
FAIL  read: no verdict without the run's end and process: got 0, want 2
FAIL  read: no verdict without the run's first game: got 0, want 2
6 failure(s)
```

`tests/test_s152_void_anchor.sh`, new cases 5 to 8 on today's `S152_reading.sh`: **5 failure(s)**
(`evidence/void_anchor_red.txt`). Today's `read` printed `S152-LOAD: STANDS` for a census ending 1000 s before
`games.pgn`'s last write, for one logged against another process, and for a run with no `run pids`, and went on
to read the run:

```
FAIL  5. the census ends 1000 s before games.pgn's last write: refused: no 's before the run's end, over 180: ...' in:
        S152-LOAD: STANDS
        S152-READ-VOID gauntlet .../run5: the void-anchor rule does not hold -- S152-SOLVE-FAILED: 0 kept anchors ...
FAIL  6. the census is logged against another process than the run's: refused: ...
FAIL  7. a run that recorded no PID (launched before S376): refused before the census: ...
ok    8. logged against the second PID recorded (the setsid that forked the stage): it stands and is read
```

The finding's two reproductions on today's script both read `S152-LOAD: STANDS`, exit 0
(`evidence/finding_repro_red.txt`).

### Green

- `python3 -I -B adocs/data/S152_load_census.py --self-test`: 24 ok, `0 failure(s)`.
- `bash tests/test_s152_void_anchor.sh`: 12 ok, `0 failure(s)`. Cases 5 to 7 print, respectively:
  `S152-LOAD: REFUSED .../run5.census ends 999 s before the run's end, over 180: the clause cannot be tested`, then
  `S152-READ-VOID gauntlet .../run5: abort clause (4) or an untestable census; nothing of the run is read`;
  `S152-LOAD: REFUSED .../run6.census: its block at 1796279621 is logged against process 571338, not the run's
  (571339): another run's census, the clause cannot be tested`, then the same READ-VOID; and
  `S152-READ-REFUSED: S152 gauntlet: no 'run pids' line in .../run7/preflight.txt: launched before S376, its
  census cannot be tied to it`.
- `S152_gauntlet_reading.py`, `S152_probe.py`, `S267_gauntlet_reading.py --self-test`: 0 failures each (unchanged
  files, run because they read `S152_LOAD.txt`).
- `bash -n`: `S152_reading.sh`, `test_s152_void_anchor.sh` and the patched `S375_reading.sh` are clean.
  `py_compile` of `S152_load_census.py` is ok. `CLANG_FORMAT_MAJOR=22 ./clang-format.sh --check` exits 0.
- Mutants, by hand: removing the PID check fails 2 cases; removing the end check fails 1.
- `S375_reading.sh read`, in a scratch sandbox tree (`evidence/s375_sandbox.txt`). Old script: STANDS on a cut
  census and on another process's census. Patched: `S152-LOAD: REFUSED ... ends 999 s before the run's end` and
  `... not the run's ...`, each followed by `S375-READ-VOID ...: ... untestable census`; with no `run pids`,
  `S375-READ-REFUSED: S375 no 'run pids' line ...`. The covering case, and the case with the `setsid` recorded
  second, both stand: they go on to `no control line`, the fabricated directory's next refusal.

### Accept (4): S152's two real censuses through the new check

The run's real end (`games.pgn`'s last write) and the PIDs a post-S376 stage would have recorded, the stage and
its `setsid` (`evidence/accept4_*.txt`):

```
$ python3 -I adocs/data/S152_load_census.py read .tuning/s152_gauntlet.census --run-start 1796214983.841682929 --run-end 1796230514 --run-pid 3007044 --run-pid 3007043 --detail
S152 load census: .tuning/s152_gauntlet.census, 259 blocks over 15500 s
  largest foreign accrual over the census: ghostty[2835] 181.5 CPU-s (limit 1033, 240 an hour)
  largest foreign accrual in ten minutes:  ghostty[2835] 7.7 CPU-s (limit 120)
       181.5  ghostty[2835]
       147.4  btop[3675437]
        66.9  claude[12449]
         4.1  synckeeper[2559]
         0.1  rtkit-daemon[1584]
  covers the run: first block 2 s before its first game, last block 32 s before its end, every block logged against process 3007043
S152-LOAD: STANDS
rc=0

$ python3 -I adocs/data/S152_load_census.py read .tuning/s152_second.census --run-start 1796230578.159353799 --run-end 1796277457 --run-pid 3805724 --run-pid 3805723
S152 load census: .tuning/s152_second.census, 781 blocks over 46862 s
  largest foreign accrual over the census: ghostty[2835] 585.4 CPU-s (limit 3124, 240 an hour)
  largest foreign accrual in ten minutes:  claude[12449] 44.2 CPU-s (limit 120)
  covers the run: first block 3 s before its first game, last block 19 s before its end, every block logged against process 3805723
S152-LOAD: STANDS
rc=0
```

`diff` against `adocs/data/S152_gauntlet_LOAD.txt` and `.tuning/s152_second_20261202_175610/S152_LOAD.txt`: the
command line and the added `covers the run` line differ; every figure and both verdicts are identical.

The finding's two reproductions now refuse (`evidence/finding_repro_green.txt`):

```
$ ... read $S/census_first15.txt --run-start 1796214983.841682929 --run-end 1796230514 --run-pid 3007044 --run-pid 3007043
S152-LOAD: REFUSED $S/census_first15.txt ends 14691 s before the run's end, over 180: the clause cannot be tested
rc=2
$ ... read .tuning/s152_probe_puffin.census --run-start 1796214983.841682929 --run-end 1796230514 --run-pid 3007044 --run-pid 3007043
S152-LOAD: REFUSED .tuning/s152_probe_puffin.census: its block at 1796212862 is logged against process 547602, not the run's (3007043 3007044): another run's census, the clause cannot be tested
rc=2
```

The same Puffin census, read with its own PID 547602 so that only the end check acts: `ends 17652 s before the
run's end`, rc=2. (These are the first hand-back's outputs. After the fast-check fix below, the second line reads
`holds no block logged against the run's process (3007043 3007044)`: still REFUSED, rc=2.)

### The fast check's defect, fixed 2026-12-03 08:20 CET (main tree, unstaged on the staged S376)

**The defect.** When a run is restarted, or a candidate re-probed under the same name, the census path is reused
and appended to. The start trim keeps the last block at or before `launched`. If the restart's watcher logs its
first block only after `launched`, the kept block is the earlier run's, logged against the earlier process, and
the PID check refused a sound run. S152's watchers logged first only 2 s and 3 s before `launched`, so this is a
likely case. The `reused` self-test case covered only a watcher that logged before `launched`.

**The fix**, in `census()`, before the trim, when both the start and the PIDs are given: blocks at or before the
first game whose `run` is not one of the run's PIDs are dropped as an earlier run's. The trim and its 120 s
late-start allowance then apply to what is left, for a restart exactly as for a first launch. If nothing is
left, the census is refused: `holds no block logged against the run's process`.

**What it does not open**, each held by a self-test case that refuses for the stated reason:
- Blocks after the first game are never dropped, so another run's census that overlaps this one in time is still
  refused by the PID check (`overlap`: `its block at 80 is logged against process 800`). So is another
  watcher's block among the restart's (`interleaved`: `its block at 610 ...`).
- A census with no block of the run's is refused: the earlier run's blocks alone (`earlier_only`), and another
  run's census that ended before the launch (`before`). Both read `holds no block logged against the run's
  process`.
- The late start is still held to 120 s (`restart_later`: `starts 170 s after the run, over 120`).
- Only blocks before the first game are dropped, and before it only the last one kept counts, as the base of
  the accruals. A dropped block therefore never hides load during the run.
- The mirror case, a restart whose watcher logged before `launched`, still stands (`reused`).

**Red, on the staged script** (`evidence/fix_census_selftest_red.txt`), the reviewer's form: the earlier run's
blocks up to -100 against process 800, the restart's from 70, the first game at 30. 2 failures:

```
      refused: restart_late: its block at -100 is logged against process 800, not the run's (100): another run's census, the clause cannot be tested
FAIL  a restart whose watcher logs first after the first game stands: got "REFUSED: restart_late: its block at -100 is logged against process 800, not the run's (100): another run's census, the clause cannot be tested", want 'S152-LOAD: STANDS'
S152-LOAD: REFUSED restart_late: its block at -100 is logged against process 800, not the run's (100): another run's census, the clause cannot be tested
FAIL  read: the same, exit 0: got 2, want 0
2 failure(s)
```

The four must-not-open cases were already refused on the staged script, some for another reason. After the fix
each is refused for the reason stated above.

The same on real data (`evidence/fix_reused_late_real.txt`). The claim's census with its first block (the one
before `launched`) removed, and the Puffin probe's census prepended, as a reused path would hold them. The staged
script gives `REFUSED ... its block at 1796212862 is logged against process 547602`, rc=2. The fixed script gives
`covers the run: first block 58 s after its first game, ...`, `S152-LOAD: STANDS`, rc=0.

**Green.**
- Census self-test: 30 ok, 0 failures.
- `tests/test_s152_void_anchor.sh`: 14 ok, 0 failures.
- S152_gauntlet_reading, S152_probe and S267 self-tests: 0 failures each.
- `bash -n` clean on `S152_reading.sh`, `S375_reading.sh` and the test; py_compile ok.
- The `S375_reading.sh` sandbox, re-run with main's tracked script and the fixed census, refuses and stands as
  before (`evidence/fix_s375_sandbox.txt`).

**Accept (4), again** (`evidence/fix_accept4_*.txt`): byte-identical to the outputs above. The claim reads 259
blocks over 15500 s, ghostty 181.5 (limit 1033), window ghostty 7.7, `S152-LOAD: STANDS`. The second control
reads 781 blocks over 46862 s, ghostty 585.4 (limit 3124), window claude 44.2, `S152-LOAD: STANDS`. Against the
recorded LOAD files only the command line and the `covers the run` line differ.

The finding's reproductions, again: `census_first15.txt ends 14691 s before the run's end, over 180`, rc=2;
`s152_probe_puffin.census holds no block logged against the run's process (3007043 3007044)`, rc=2.

**One test change in the reading-level test, made by this fix.** Case 6's fixture had the other process's
only block before `launched`. The fix drops that block, so the census was still refused, but as "holds no
block". The assertion is unchanged. Case 6 now moves `launched` 10 s before the block, so it reads the PID check
as its name says. A new case 6b keeps the old fixture and asserts the "holds no block" refusal. Both refusals
are asserted; nothing was relaxed.

**The two sentences.** The census docstring, `DEV_MANUAL.md` and the `adocs/data/README.md` row now say what the
code does:
- The PID check covers every kept block: the last at or before the first game, and all after it.
- Blocks up to the first game naming another process are dropped first.
- A census with no block of the run's is refused.
- A gauntlet stage `exec`s `rating.sh`, which keeps the PID. A probe stage does not exec: its fastchess is its
  child.

### Known gap

No test runs the `run pids` writer (the stage's two lines before `launched`). It was shown only in scratch, with
the same two lines under both launch forms (`evidence/launch_demo_*`). The coordinator checks the line by hand at
every launch: `grep '^run pids' "$OUT/preflight.txt"` against the watcher's PID. A test of the writer goes to
S372, which rewrites the launch form. The reviewer's suggested `banner` guard is not added here, on the
coordinator's ruling.
