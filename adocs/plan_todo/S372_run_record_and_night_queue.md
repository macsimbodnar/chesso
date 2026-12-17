id:         S372
goal:       every machine run leaves a row of its hours, and a runner the coordinator launches starts each pre-registered stage of a list when the one before it ends clean, so a night is used to its end and the record shows whether it was
accepts:    (1) the run record as S347's section (2) proposed it: `fastchess.sh` and `rating.sh` append one tab-separated row to `.tuning/runs.tsv` (gitignored, machine-local) at their terminal marker on every exit path -- the `*-RUN-DONE` line, each `fail()`, the EXIT trap -- with S347 (2)'s fields, a field a script cannot know written as the step states; a case per exit path in `tests/test_fastchess_script.sh` and `tests/test_rating_script.sh`, seen red first on today's scripts (no row) and green after; every existing case green as it stands, the markers and exit statuses the same, and the `fastchess` command line each script issues byte-identical before and after, shown by a diff in the tests' sandboxes, on which the step states what DEC-143's words give (S349's precedent, S347 (2)'s reading) and stops for the coordinator's ruling on the A/A; (2) `tools/run.sh <class> <step> -- <command>`, the launch wrapper for every other run (datagen, fits, screens, timings, lanes, `tools/gate_extra.sh`, mutation runs), takes the run's PID from `$!`, writes it, prints a terminal marker and appends the row on every exit path, the command's success, its failure and its death by a signal each a test case; (3) `tools/runs.py --pending` prints the `Run |` lines of the rows not yet taken and marks them taken, a second call printing nothing; `tools/runs.py --nights` prints busy hours for each night 20:00 to 08:00 on which the machine was up throughout, up-time read from the journal as `adocs/data/S347_machine_hours.py` reads it; `tools/ledger.py --runs` totals hours by class and by day beside the verdicts, `adocs/data/S347_machine_hours.txt` the seed for the window before the record; `tools/gate.sh` checks the shape of every `Run |` line in a commit message and, on the workstation, refuses a commit while rows older than it are untaken; each with cases in its own test, the gate's in `tests/test_gate_script.sh` seen red first; (4) the runner, `tools/run_queue.py`, standard-library Python, launched detached by the coordinator with a list of stages, each a committed pre-registration's launch command, its marker expressions, its ceiling and an optional condition on the previous stage's outcome read from that stage's own log; fake-stage tests show that it starts a stage only after the previous one printed its success marker; that it starts nothing more after a failure marker, a stage dead without a marker, a stage past its ceiling, a HEAD moved since launch, or the hold of choice (a); that it never signals a stage; that each stage leaves one row through (1) or (2); and that it ends on its own terminal marker on every path, its own SIGTERM included; (5) the ten-night reading of "The reading" below is written into this file before the first queued night; (6) `DEV_MANUAL.md` says how a run is recorded, launched through the wrapper, queued and watched; `MANUAL.md` checked; the `Run |` sentence for `AGENTS.md`'s COMMITS rule handed to the coordinator with choice (c); every golden in the new tests named at its site with the script that re-derives it (DEC-142); both gated builds green and `./clang-format.sh --check` clean
touches:    fastchess.sh, rating.sh, tools/run.sh (new), tools/runs.py (new), tools/run_queue.py (new), tools/ledger.py, tools/gate.sh, tests/test_fastchess_script.sh, tests/test_rating_script.sh, tests/test_ledger.py, tests/test_gate_script.sh, tests/ (the new tools' tests), tests/CMakeLists.txt, DEV_MANUAL.md
excludes:   anything of the network (DEC-378); what a run plays -- `fastchess`'s arguments, pairings, control, Hash, book, adjudication, concurrency, bounds and the stopping rule (S373's study); which runs are queued and in what order, which stays the coordinator's under DEC-113 and the Open list, each run keeping its own pre-registration; stopping or killing any stage; the resume of a stopped match (S363) and DEC-362's conditions; ending a dead fastchess's engines (S371); DEC-155's four-hour line; moving `.tuning/runs.tsv` off the working disk (S358 archives finished runs and does not change where the scripts write); starting before S152's last run has been read; landing while a run that `fastchess.sh` or `rating.sh` serves is in flight
decisions:  DEC-061, DEC-113, DEC-142, DEC-143, DEC-155, DEC-220, DEC-235, DEC-265, DEC-362, DEC-377, DEC-378
closes:     <!-- none: the methods study's proposal 2 (S367, `adocs/methods_study.md` section 15) and S347 (2)'s record, not an audit -->
blocks:
paused_by:
author:
done:

## Why

The machine was busy 52 % of the hours it was up from 2026-10-08 to 2026-11-13, and the 13 whole nights it was up
gave 5.8 busy hours each, 5.6 without tooling (S347, section (1); the methods study, section 13). DEC-377 (4) queues
one run for the night; it is the coordinator's own decision on delegation since DEC-378 (5). When that run ends
early nothing starts the next, and nothing records that nothing did: S347 (2) proposed the `Run |` record and did not
build it (the study, section 13). S347's projection puts the main path S126, S152, S127 at 61.8 h, about 7.7 calendar
days at the record's use of a whole night and about 4.8 if queued nights reach 90 % use (*estimate*, S347 section
(3), quoted in the study's section 13).

The chains a runner serves exist (the study, proposal 2): S126's SPRT and, on H0, its 32+0.32 estimate; S127's lane
and then its harness SPRT. S152's two gauntlets, the third chain the study names, end on 2026-12-03.

## The record and the runner, as the study and S347 fix them

- **The row.** S347 (2): `fastchess.sh` and `rating.sh` already hold the start, the out directory and the marker.
  Every other run goes through `tools/run.sh`, which replaces the hand-typed `nohup setsid -w nice -n 10 ...` line.
  A tracked file is refused: a file written by one run would make the next run's candidate a working tree (`+<hex>`,
  S256), and a run in flight would dirty the tree under a commit (S347 (2), "Why not a tracked tsv").
- **The commit line.** `Run | <class> | <start> | <end> | <h> h <m> m | <step> <what> | <out dir> | <marker>`, one
  per run, in the completing commit beside DEC-220's block (S347 (2)).
- **The runner.** It waits for each stage's terminal marker and starts nothing after a failure marker, a moved HEAD
  or a hold, and ends on its own marker (the study, proposal 2). Its stages are given in the form S267's launch table
  used: the command, the ceiling, the markers (`adocs/plan_done/S267_evaluation_block_checkpoint.md`). The runner
  itself is a long run: it is detached and watched under WATCHERS, four exits, ceiling at least twice the list's
  expected length. It never signals a stage, because a stop the owner did not command voids a run (DEC-362's
  Consequences): a stage past its ceiling ends the runner on its failure marker and is left to the coordinator.

## Choices left open (DEC-265)

**(a) What holds the runner. The coordinator's.** *Why asked:* the study names "a held compile lock
(`.tuning/coord/NO_COMPILE`)" as a stop. That file is up for the whole of every match today (`git show a68d02b9:adocs/status.md`,
2026-12-02 18:01), and no tool reads it (`tools/`, `fastchess.sh`, `rating.sh`). Read literally, the runner would
never start a chain's second stage. *Options:* **A**, a hold file of the runner's own, which the coordinator creates
to stop the list after the stage in flight; NO_COMPILE keeps its meaning, up for the whole list. Costs one more file;
risks confusing the two. **B**, a lock every build takes while it compiles, which the runner waits on. Touches every
build path, `tools/gate.sh` and `tools/gate_extra.sh` included, and a build typed by hand escapes it. **C**, the
literal reading: no chain advances while a match plays, so the runner does nothing. **Recommendation: A**, one
meaning per file and one file touched.

**(b) Where the ten-night reading sits. The coordinator's.** *Why asked:* the study's acceptance needs ten whole
nights on which the queue held two ready runs or more; inside the step, the step stays active for weeks. *Options:*
**A**, the step completes when (1) to (6) hold, with the reading written here; the coordinator takes it at the tenth
qualifying night and records the accept or reject as a decision, `status.md` carrying it until then. **B**, the step
stays in `plan_current/` until the tenth night; one file holds everything, and an active slot is held with no work in
it (PLAN). **Recommendation: A.**

**(c) Whether the `Run |` line enters the COMMITS rule by the coordinator's decision. The coordinator's, shown to
the owner.** *Why asked:* the gate's refusal makes the line a commit requirement, a change to `AGENTS.md`'s Project
rules, which takes a decision; DEC-220, whose block it sits beside, is the owner's; the study calls proposal 2 the
coordinator's whole (section 15). *Options:* **A**, the coordinator records it as its own on delegation (DEC-377 (4)
as DEC-378 (5) reads it) and shows the owner, who may reverse it. **B**, asked of the owner before the gate refuses
anything; the record is built and the refusal waits. **Recommendation: A**: the line adds to the commit and changes
nothing DEC-220 fixed.

## The reading (written here before the first queued night)

Busy hours per whole night, from the record (`tools/runs.py --nights`), over the next ten whole nights on which the
queue held at least two ready runs, against the 5.6 to 5.8 S347 read. **Accept** the queue at an average of 9 or
more; **reject** it -- it did not use nights it had work for -- below 9 on those nights. Nights with one ready run or
none are counted apart, and say whether the list rather than the queue is the limit. (The study, proposal 2.)

## Price, class and order

- **Price:** about 1.5 agent days, S347's day and half a day more; gates only on the machine, in compile windows
  (the study, section 15 and proposal 2).
- **Class:** filler, agent-only. It owns no run; the runner's first launch is the coordinator's, with a real list.
- **Not before** S152's last run has been read: no build, no suite and no commit until then (`git show a68d02b9:adocs/status.md`,
  2026-12-02 18:01). **Never lands while** a run that `fastchess.sh` or `rating.sh` serves is in flight, S126's SPRT
  first among them.
- **Shares files** with S361, S363, S370 and S371 (`fastchess.sh`'s and `rating.sh`'s exit paths and launch form)
  and with S350 and S359 (`tools/gate.sh`, `tools/ledger.py`). Written after them, it is written once on their result.

## Risks, and what stays unmeasured

- An unattended start on a state nobody looked at. Each stage's own identity checks are the guard, and the runner
  stops at the first failure (the study, proposal 2).
- A launch that bypasses the wrapper is invisible again; the gate's refusal covers forgetting to copy the rows, not
  bypassing the wrapper (S347 (2)).
- *Unmeasured:* whether ready runs exist to fill the nights; S347's 8 to 13 hours a day is its own assumption (the
  study, proposal 2).

## Amendment, 2026-12-17 (DEC-448, by the coordinator)

Carried out of phase one by name, to the start of phase two. The harness batch and its one A/A no longer wait for this
step. When it returns, its inventory of exit paths is taken again: S371, S361, S363 and S355 changed them.
