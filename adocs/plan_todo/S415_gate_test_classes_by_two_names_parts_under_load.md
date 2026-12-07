id:         S415
goal:       the gate test holds each class of the `adocs/` flag rule by two names, so a class narrowed to one file is red (S408's fast check, F1), and no part of the gate test runs past its limit beside a machine-filling load (found by S408)
accepts:    (1) case 74 gains, in each glob class of S408's rule and in both modes, a second flagged and edited file whose name the first one's pattern does not cover (`adocs/specs.md` beside `adocs/plan.md`, a `.txt` that does not end `_reading.txt`, and so on through every class), rows added and no existing row changed, each new row observed red first on a gate whose class is narrowed to the first name: the fast check's cuts K09, K11 and K17 for their three classes, a cut of the step's own for every other; (2) the `base` part (cases 1 to 43) and the `standing` part (cases 44 to 56) are split as S405 and S408 split theirs, the cases' text unchanged, every case in exactly one part, `all` still running every case and every part registered, so that at nice 10 beside twelve busy loops at nice 0 every part of the gate test ends inside its limit, three runs each, the times recorded near idle and under that load; no `TIMEOUT` is raised; (3) the mutant table in S408's form, `adocs/data/S415_script_mutants.py` and `.txt`: every earlier row still red on the cases its table names, K09, K11, K17 and the step's own class cuts killed by case 74, the staged diff of the tree the table ran on kept with the run's files so that tree can be rebuilt, and the stamp says whether the script can count a part's timeout as a kill and, if it can, how the table was checked against it; (4) `tools/gate.sh` is not edited; (5) the TESTS gate in both builds and the format check green; `DEV_MANUAL.md`'s account of the parts follows; `MANUAL.md` checked; `adocs/data/S414_index_check.py` exits 0; S403's step file gains what the Mac must run of the new parts, append only; no `src/` change
touches:    tests/test_gate_script.sh, tests/CMakeLists.txt, adocs/data/README.md, adocs/data/S415_script_mutants.py, adocs/data/S415_script_mutants.txt, DEV_MANUAL.md, adocs/plan_todo/S403_gate_tree_part_on_the_mac_bash_3_2.md
excludes:   any change to `tools/gate.sh`; raising a `TIMEOUT`; relaxing or re-wording an existing case; the three forms `tests/test_adocs_import_order.py` does not hold and the tree does not contain (a CMake path form, a `${PYTHON:-python3}` call, an insert inside `main()`)
decisions:  DEC-171, DEC-404
closes:
paused_by:
author:
done:

## Why

Two things S408 left, both in the gate's test and neither in the gate.

S408's rule asks classes of files under `adocs/`, so that a fixture a later test adds there is asked unnamed. Its
fast check found that no row holds this: case 74 plants one file in each class, and a gate whose class is narrowed
to that one name passes the whole gate test and the audit gate test. Three of the check's cuts survive that way.
K09 asks `adocs/plan.md` alone in place of every `.md` directly under `adocs/`, and leaves `adocs/specs.md`
unasked, which `test_plan_params` reads. K11 asks only the `.txt` files ending `_reading.txt` and leaves three
`.txt` files the suite reads today unasked. K17 asks only the `.sh` files starting with `S`, which leaves nothing
unasked today. The coordinator ran the shipped gate, K09 and K11 through the `adocs` part: all three pass. The
shipped rule itself is right: the check's attacks on it were all refused. The fix is rows in case 74, and it owes
the mutant table's gate rows again, which the second thing owes anyway, so S408 was committed as its check found
it, fit, and F1 is carried here, as DEC-404 (5) carried S405's survivors into S408.

S408's implementer measured, by hand, the `base` part at 102.5 to 105.0 s and the `standing` part at 125.5 to
128.6 s of their 60 s limits, at nice 10 beside twelve busy loops at nice 0, on S408's parent; near idle they read
about 20 s and 12 s. The fast check did not reproduce the loaded figures. Every other part ends inside its limit
under that load since S405 and S408 split `tree` and `inputs`. A TESTS run beside such a load reads two timeouts
that say nothing about the tree, and a mutant run that fills the machine could count one as a kill.

Filler under DEC-171: none of this reaches play, the UCI surface or a reported score.

## Order and price

After S408. One compile window and one mutant table run, 104 minutes at four jobs when S408 took it; a fast check
over the diff.
