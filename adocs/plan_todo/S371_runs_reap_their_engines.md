id:         S371
goal:       `rating.sh`, `fastchess.sh` and `adocs/data/S152_reading.sh`'s probe stage end the engines their fastchess started on every exit path, so a fastchess killed by a signal leaves no engine running into the next run
accepts:    (1) for each of the three, a test with a fake fastchess that starts a fake engine (a long `sleep` under an engine's name) and then dies on a signal (SIGPIPE, as on 2026-12-02, and SIGTERM): seen red first -- the fake engine survives, re-parented, and is found by its PID after the script has printed its marker -- and green after, no process the run started left; (2) the ordinary exit paths unchanged: every existing case of `tests/test_rating_script.sh` and `tests/test_fastchess_script.sh` green as it stands, the markers and exit statuses the same, and the `fastchess` command line each script issues byte-identical before and after, shown by a diff in the tests' sandboxes, on which the step states what DEC-143's words give (S349's precedent) and stops for the coordinator's ruling on the A/A; (3) the cleanup never ends the run's watcher, which is not the run's descendant, and never cuts the console filter before it has written the run's last line; (4) `DEV_MANUAL.md` says what each script does with its engines when fastchess dies; both gated builds green
touches:    rating.sh, fastchess.sh, adocs/data/S152_reading.sh, tests/test_rating_script.sh, tests/test_fastchess_script.sh, tests/CMakeLists.txt (only if a new test file is needed), DEV_MANUAL.md
excludes:   fastchess itself, a binary run as a tool; how games are played -- pairings, control, Hash, adjudication, book, concurrency; S152's pre-launch check, which stays in S152's runs; any start before S152's last run has ended
decisions:  DEC-143, DEC-171, DEC-369, DEC-383
closes:     <!-- none: found at S152's third probe, 2026-12-02, not by an audit -->
blocks:
paused_by:
author:
done:

## Why

S152's third probe (Supernova 2.4) ended with fastchess killed by a signal, exit 141, after its candidate had
disconnected 25 times. Ten engine processes of that probe ran on, re-parented, at full CPU -- seven `Leorik-2.4.bin`,
two `supernova-2.4.bin`, one `weiss-1.1.bin` -- and the one-minute load read 83.5 at 12:18:40, four minutes after
the probe's marker. The coordinator found them by `ps` before the next launch and ended them by PID. S152's step file,
"Ruled on the install", item 10, has the record.

fastchess ends its own engines -- SIGINT, then SIGKILL, to each -- when it finishes, when it stops on an
exception, and after it catches SIGINT. That is its source at the installed commit, `daa3ea2`: `stopProcesses` in its
`globals.cpp`, called from `main.cpp`. It catches no other signal, so SIGPIPE, SIGTERM and SIGKILL end it with its
engines still running. None of the three scripts ends them. `rating.sh`'s exit trap removes the candidate's snapshot
and its tree index and prints `RATING-RUN-FAILED`; the probe stage prints `S152-PROBE-RUN-DONE INVALID`; neither
touches fastchess's children.

**Reach (DEC-171).** Not in play, and it cannot make a run read valid: the run whose fastchess died is void already,
by its non-zero status (`rating.sh`, under `set -e`, and `fastchess.sh` alike) or by the probe stage's census. What it
contaminates is the NEXT run on the machine, as load. S152 covers that by its pre-launch check (`ps` for any engine,
chesso snapshot or fastchess before every launch and after any `INVALID` or `FAILED` marker), by the stage's wait
for a one-minute load of 3.00 or less, and by its load census, which counts a re-parented engine as foreign. So it is
a filler step behind the next strength step, and not before S152's last run: no commit lands from the claim's launch
to the second control's end (DEC-369 (7)), and S152's stages pin the harness to `HEAD`.

## How, for the implementer

The engines are fastchess's children. Once it is dead they are no longer anyone's in the run's tree, but they keep
its process group and session. A launch under `setsid` makes the run a session of its own, so the group is one
handle. Ending the group from the script's own exit trap would end the script with it, so the order matters, and the
watcher is outside the group and must stay so. The implementer chooses the mechanism and states its cost, after
reading the three scripts' exit paths. `fastchess.sh` runs fastchess the same way `rating.sh` does; check before
assuming it.
