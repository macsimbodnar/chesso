id:         S421
goal:       the gate test holds the `adocs/` flag rule for a file carrying both flags and for a flagged file absent from the worktree, the two states S417's second fast check found unasked by any case (N8, N9)
accepts:    (1) red first, observed: the fast check's two cuts, rewritten by this step, each green through every part of the gate test and the audit gate test on the tree the step starts on: a gate that passes over a file under `adocs/` whose index entry carries both assume-unchanged and skip-worktree, and one that passes over a flagged file under `adocs/data/` that is absent from the worktree; (2) case 74 gains rows, by ref and under `--message`, that set both flags on a file and edit it, and rows that flag a file and remove it, in each class of the rule by the names S415 plants there, the precondition shown as case 74 shows it (the tag `git ls-files -v` prints for the state, `git status` naming nothing), the refusal naming each; rows added, no existing row changed; both cuts red on them, the shipped gate green; (3) what the new rows do not hold is stated with its bound in `DEV_MANUAL.md` beside S417's list: they hold the two states by the planted names and not by every name of the tree, and the step says what a cut narrowed to the planted names would need and what one more part per state costs each gate; (4) every part of the gate test inside its limit at nice 10 beside twelve busy loops at nice 0, the nice values read by tool and written in the log, three runs each, no `TIMEOUT` raised, a part of its own only if the rows need it; (5) the mutant table in S417's form, every earlier row still red on its cases, the two cuts killed by the new rows
touches:    tests/test_gate_script.sh, tests/CMakeLists.txt, adocs/data/, DEV_MANUAL.md, adocs/plan_todo/S403_gate_tree_part_on_the_mac_bash_3_2.md
excludes:   any change to `tools/gate.sh`; raising a `TIMEOUT`; relaxing or re-wording an existing case; untracked files under `adocs/` (S404's ruling stands); a test that compares the gate's source text with a list kept in the test
decisions:  DEC-171
closes:
paused_by:
author:
done:       2026-12-10, retired by the owner's decision (DEC-410), nothing built: the gate-test series on the `adocs/` flag rule ends, and the two kinds this step was filed for (a gate passing over a file under `adocs/` that carries both flags, one passing over a flagged file absent under `adocs/data/`) are listed in `DEV_MANUAL.md` as left by the gate test. No test, no table, no `src/` change. `MANUAL.md` checked, no change.

## Why

S417's second fast check, notes N8 and N9, 2026-12-10. Two cuts of `tools/gate.sh` pass all twenty-one parts of
the gate test and the audit gate test, at `0bb210f` and on S417's tree alike, so they are older than S417 and
outside its accepts, which ask each flag and not both at once.

- A gate that skips a file under `adocs/` when its index entry carries both flags. No row of case 74 sets both on
  one file; the refusal for that state is asked only for a file under `src/` and one under `tests/`.
- A gate that skips a flagged file under `adocs/data/` when the file is absent from the worktree. S408's one row
  for an absent file is a single name under `adocs/plan_todo/`.

The shipped rule refuses both; the gap is the test's, as in S408, S415 and S417.

This is the fourth step in a row on the same rule's test, each found by the fast check of the one before, and
each mutant table costs the machine about two and a half hours. The owner has been asked whether to bound the
series by a decision that states in `DEV_MANUAL.md` what the gate test holds and what it leaves; such a decision
closes this step without rows.

Filler under DEC-171: none of this reaches play, the UCI surface or a reported score.

## Order and price

After S420. One implementer round, one mutant table run (155 minutes at four jobs when S417 took it) and a fast
check. The rows go into the `adocs` part if its time allows; S417's four `names` parts cost each gate about two
minutes a build, and this step adds a part only where the timing forces it.
