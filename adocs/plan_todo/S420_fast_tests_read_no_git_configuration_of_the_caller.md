id:         S420
goal:       a fast test that makes commits in a sandbox reads no git configuration of its caller, so the suite's verdicts do not move with a global or system `core.hooksPath`, `commit.gpgSign` or attribute filter (S417's fast check, N5)
accepts:    (1) red first, observed, in a scratch clone with `GIT_CONFIG_GLOBAL` at a scratch file and `HOME` at a scratch directory, never the owner's own configuration: the fast tests whose verdict or sandbox differs under a global `core.hooksPath` naming a failing hook, under `commit.gpgSign=true` with no key, and under a `core.attributesFile` naming a filter, are listed by tool, each with its lines; (2) every such test gives its sandbox git commands no global and no system configuration, in the one form `tests/test_src_starts_no_process.py` already has (`GIT_CONFIG_GLOBAL` at the null device, `GIT_CONFIG_NOSYSTEM=1`), stated once in `DEV_MANUAL.md`; after it the three configurations of (1) change no verdict, shown by the same runs; (3) a test that needs a configuration key sets it itself in its sandbox, and the per-key options S417 added (`-c core.fsync=none`) go where (2) makes them idle, each removal shown to change no time beyond the run's own spread; (4) the programs are untouched and keep reading the caller's configuration: `tools/gate.sh`, `fastchess.sh`, `rating.sh`; a test of theirs that depends on it is named and left; (5) no existing case relaxed, no `TIMEOUT` raised; both gated builds green
touches:    tests/, DEV_MANUAL.md, adocs/plan_todo/S403_gate_tree_part_on_the_mac_bash_3_2.md
excludes:   `tools/gate.sh`, `fastchess.sh`, `rating.sh` and what they read; the owner's own git configuration on either machine; `src/`; a guard test over every future test (S418's open proposal to the owner)
decisions:  DEC-171
closes:
paused_by:
author:
done:

## Why

S417's fast check, note N5, 2026-12-10. S418 has every fast test that runs git unset the variables `git rev-parse
--local-env-vars` lists. `GIT_CONFIG_GLOBAL`, `GIT_CONFIG_SYSTEM` and `HOME` are not among them, so a caller's
global and system configuration still reaches every sandbox commit: the reviewer names `core.hooksPath`,
`commit.gpgSign` and a `core.attributesFile` filter, the last reaching the precondition's `git hash-object` and
the gate's alike. It was so before S417. On the workstation the global keys are the user's name and mail,
`init.defaultBranch` and `core.fsync=added`; the last made S417's `git add` of 1027 planted files take 7.2 s
against 0.09 s, and S417 passes `-c core.fsync=none` to three commands for it, which is a fix by key where the
cause is the file being read at all. `tests/test_src_starts_no_process.py` already runs its git with no global and
no system configuration.

Nothing is red today on either machine. The step is for the machine or the setting that is not here yet, and it
takes one cause of per-machine instructions away.

Filler under DEC-171: none of this reaches play, the UCI surface or a reported score.

## Order and price

After S403's next reading on the Mac, or before it if the machine is idle; not before S126's landing needs the
machine. One implementer round and a fast check; no mutant table is owed unless a case's text changes. The price
to watch is the one S415 to S418 paid: rounds over wording. The accepts ask runs, and the sentences say the runs.
