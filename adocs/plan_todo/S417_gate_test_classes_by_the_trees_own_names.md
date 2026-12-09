id:         S417
goal:       the gate test holds each class of the `adocs/` flag rule by the names the tree itself has, so a gate whose class is cut down to the planted names is red (S415's fast check, N1)
accepts:    (1) the `adocs` part gains rows, in both modes and for both flags, that plant in the sandbox every path the source tree holds under `adocs/` in the rule's classes, the paths taken from the tree by tool when the test runs and the classes stated in the test in its own words, apart from the gate's; each planted file is flagged and edited, the precondition is shown as case 74 shows it (`git status` names nothing, the file is not its index blob, the flag reads set), and the refusal must name every one; rows added and no existing row changed; (2) red first, observed: the thirteen cuts S415's fast check left alive (ten that name both planted files of a class as literals, three that cover both by one pattern), each rewritten by this step and green on the tree it starts on, each red on the new rows; the shipped gate green; (3) what still survives is stated with its bound: a cut that lists every name the tree holds today is the only kind left, and the step shows one such cut and says in `DEV_MANUAL.md` that the rows do not hold it; (4) at nice 10 beside twelve busy loops at nice 0 every part of the gate test ends inside its limit, three runs each, times recorded near idle and under that load, no `TIMEOUT` raised, a part split as S415 split its own where the new rows need it; (5) the mutant table in S415's form, `adocs/data/S417_script_mutants.py` and `.txt`: each registered part run alone, every run read as an assertion, a crash or a timeout, every earlier row still red on the cases its table names, the thirteen cuts killed by the new rows, the staged diff of the tree the table ran on kept
touches:    tests/test_gate_script.sh, tests/CMakeLists.txt, adocs/data/README.md, adocs/data/S417_script_mutants.py, adocs/data/S417_script_mutants.txt, DEV_MANUAL.md, adocs/plan_todo/S403_gate_tree_part_on_the_mac_bash_3_2.md
excludes:   any change to `tools/gate.sh`; raising a `TIMEOUT`; relaxing or re-wording an existing case; asking untracked files under `adocs/` (S404's ruling stands); a test that compares the gate's source text with a list kept in the test
decisions:  DEC-171, DEC-404
closes:
paused_by:
author:
done:

## Why

S408's rule asks classes of files under `adocs/`. S408's fast check found that case 74 held each class by one
planted file, and S415 added a second in each class, named outside any narrowing to the first. S415's fast check
then made the next cut: a class written as both planted names, or as one pattern that covers exactly those two.
Thirteen such cuts pass the `adocs` part. Six of them were run through all seventeen parts of the gate test and
the audit gate test, and pass everything. Between them they leave unasked files the suite reads today:
`S122_goldens.txt`, `S124_aa_20261112.txt`, `S240_rating_report.txt` and `ledger_seed.tsv`. It is S408's finding
one level up, and a third planted name would only move it one level further.

The shipped rule is right; the gap is again the test's. What the rule promises is that every file of those classes
in the tree is asked, so the rows that hold it take their names from the tree: a cut then has to list every real
name to stay green, which is the one kind accept (3) states and leaves. The classes are written a second time in
the test, in its own words, because a test that reads them from the gate would follow any cut of the gate.

A test that compared the gate's source text with a list would kill the same cuts and is excluded: it would be red
on every edit of those lines, right or wrong, and would say nothing about what the gate refuses.

Filler under DEC-171: none of this reaches play, the UCI surface or a reported score.

## Order and price

After S416. One mutant table run, about two hours at four jobs when S415 took it, and a fast check over the diff.
The table's test runs need no engine build; the TESTS gate at the end is one compile window.
