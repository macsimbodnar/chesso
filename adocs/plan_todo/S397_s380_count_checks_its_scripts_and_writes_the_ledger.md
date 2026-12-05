id:         S397
goal:       `adocs/data/S380_causes.py`'s `count` and `counts` refuse scripts that are not HEAD's blobs and write their intent and outcome to S380's ledger, as every other S380 mode that reads a result does
accepts:    (1) the gap first, observed and not assumed: on this step's starting tree, in a planted tree whose script is not HEAD's blob, both `count` and `counts` run to their end and leave no ledger row, and the record holds both runs; (2) `cmd_count` and `cmd_counts` each call `scripts_at_head` before they open any file, and `ledger_open` before reading and `ledger_close` after, as `cmd_e2` does: unit `count` for the one, and for the other the unit whose `games.pgn` it counts, its outcome naming the PGN's sha256 and the count it printed or the refusal; (3) the self-test asserts each mode's two rows (`opened`, then `done` naming what was written or counted and each input's sha256) and each mode's refusal of a script off HEAD, each seen red on the code before the fix, and a mutant that drops any of the calls killed; `test_s380_stage`'s `run` stays green with the stage now writing the `counts` rows; (4) no reading, ledger row, census or console of S380 is edited, and `count` is not run again on S380's readings, which `check_header` refuses under the fixed file (DEC-396 (3)); (5) the fast suite green in both builds
touches:    adocs/data/S380_causes.py (`cmd_count`, `cmd_counts`, `self_test`), adocs/data/README.md (`S380_causes.py`'s row)
excludes:   any change to S380's readings, its ledger copy, its verdicts or its count; running any S380 mode on real data; the other modes' checks, which hold; any change to how `adocs/data/S380_stage.sh` calls `counts` beyond what the new rows need
decisions:  DEC-171, DEC-395, DEC-396
closes:
paused_by:
author:
done:

## Why

Found by S380's record on 2026-12-05. S380's method (a) asks every mode that reads a result to refuse scripts that
are not HEAD's blobs, and to write its intent before the data and its outcome after. Every other data-opening mode of
`adocs/data/S380_causes.py` does both through `scripts_at_head`, `ledger_open` and `ledger_close`. `cmd_count` does
neither, and neither does `cmd_counts`. S380's count of 2026-12-05 11:21 ran `d706b9d`'s blobs, which is known only from its own header (`# script
S380_causes.py 8314bc2e...`, `# script S380_stage.sh dfa1ab65...`). S380's ledger, copied as
`adocs/data/S380_ledger.tsv`, holds no row for it.

`cmd_counts` opens a unit's `games.pgn` and checks that every pairing reached 2 x rounds games before the stage
records the unit `played`. It runs only inside a stage, whose preflight checked the blobs at the stage's start, and
the unit's `launch` and `played` or `void` rows are its trace; but a commit landing during a stage would go unseen by
it, and its own reading of the PGN is in no row. It is in this step because the gap is the same and the fix is the
same three calls.

Filler under DEC-171: it reaches no play and moves no reported score. No figure depends on either, and the count S380
took is not taken again. It closes inside its block. The fix changes `S380_causes.py`'s sha256 once more; S380's readings
are verified against `d706b9d`'s blobs already (DEC-396 (3)), so nothing is unbound by it.
