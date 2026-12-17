id:         S458
goal:       `test_ledger` is read on the MacBook on a tree holding S420 and, if it still reads above nine tenths of its 60 s limit there, is split into parts that replace its one ctest entry, as `test_fastchess_script` was (DEC-446 (1), DEC-440 (3)); otherwise the step closes on that reading
accepts:    (1) the MacBook's reading, taken in S403's next day session on a tree holding S420: `test_ledger` under `ctest` in both builds as the gate runs it, each time recorded with the power source it ran on (`pmset -g ps`), and the count of sandbox commits and `tools/ledger.py` runs one run makes, counted by a script over the test, not by hand; the reading and the script are the step's record; if every time reads at or below 54 s, nine tenths of the limit, (2) to (5) are not owed and the step closes on (1) and (6) (DEC-446 (1)); (2) `tests/test_ledger.py` takes a part as its argument, `all` the default and running every case as today; a table in the file names each part and the test classes it runs, in their present order; (3) one guard every part runs holds the split: each test class is in exactly one part, each part is registered once in `tests/CMakeLists.txt`, and an unknown part is refused by name; the guard is shown red on three plants in a throwaway clone (a class in no part, a class in two parts, a part not registered); (4) the parts replace the `test_ledger` entry in `tests/CMakeLists.txt`, so no class runs twice in the gate; each part is its own entry under the `fast` label with `TIMEOUT 60`, none raised; no case is removed, weakened or reordered inside its class, no golden moves, and the parts together run as many cases as the test ran before, shown by both counts; (5) each part's time read on the workstation and on the MacBook, the power source recorded, each at or below 54 s, and written beside its ctest entry as S440 wrote the fastchess parts'; (6) the TESTS gate in both builds green
touches:    tests/test_ledger.py, tests/CMakeLists.txt, DEV_MANUAL.md (the test's paragraph), adocs/data/ (the step's record)
excludes:   `tools/ledger.py` and `tools/gate.sh`; any `TIMEOUT`; any golden of the test; `src/`; building `LedgerAtRevision`'s repository once per class (below); S403's step file, whose next session takes the reading of (1) and is the coordinator's to brief
decisions:  DEC-446, DEC-440, DEC-171
closes:
paused_by:
author:
done:

## Why

On the MacBook `test_ledger` read 54.85 and 54.74 s of its 60 s on 2026-12-11, on battery
(`adocs/data/S440_suite.txt`), past nine tenths of the limit. A slow day there turns the suite red, and a red suite
means no gated commit on that machine. DEC-446 (1) splits it if the MacBook still reads it so after S420. For
context only: the workstation reads it at 10.21 and 8.55 s (`adocs/data/S403_workstation.txt`), where no commit is
signed, so the workstation cannot show whether the MacBook's time is gone.

## Where the time goes, read from the test (S432, 2026-12-16, not measured)

Nearly all of it is git and Python start-up, as the test's own docstring says. The four classes that build a
throwaway repository do so in `setUp`, once per case, not once per class: `LedgerAtRevision`'s `setUp` makes five
commits, and `LedgerOfThePendingCommit` calls it for each of its fifteen cases, so the two classes' 22 cases make
about 110 commits before any case body runs, plus those the bodies make; the same two classes start
`tools/ledger.py` about 40 times by their call sites, more through loops. On the MacBook every sandbox commit was
signed by the caller's `commit.gpgSign`, about 0.19 s each (`adocs/data/S403_signing.txt`): on the order of 20 s
of the 55, by that count (inferred, not measured).

**A cheaper cause than the split exists, and the step reads it first.** S420, in flight when this step was filed,
gives `test_ledger`'s git calls no global and no system configuration (`GIT_CONFIG_GLOBAL` at the null device), so
the MacBook's signing leaves its sandboxes. The number of commits does not move with S420; their cost on the
MacBook does. Accept (1) is that reading, and decides whether (2) to (5) are owed. A second cheaper cause, building
`LedgerAtRevision`'s repository once per class and copying it per case, changes how the cases are set up and is
not this step's: it is named so that (1)'s reading can say whether it is worth a step of its own.

## Order and price

A filler (DEC-171) in the gate's batch of part II, after S420; its accept (1) waits for S403's next day session on
the MacBook, and, if the split is owed, (5)'s MacBook reading of the parts needs a second session there. Agent work: one test file, its ctest entries and a paragraph; the gate's two builds on the machine.
