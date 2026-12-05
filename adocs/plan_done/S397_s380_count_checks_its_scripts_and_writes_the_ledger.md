id:         S397
goal:       `adocs/data/S380_causes.py`'s `count` and `counts` refuse scripts that are not HEAD's blobs and write their intent and outcome to S380's ledger, as every other S380 mode that reads a result does
accepts:    (1) the gap first, observed and not assumed: on this step's starting tree, in a planted tree whose script is not HEAD's blob, both `count` and `counts` run to their end and leave no ledger row, and the record holds both runs; (2) `cmd_count` and `cmd_counts` each call `scripts_at_head` before they open any file, and `ledger_open` before reading and `ledger_close` after, as `cmd_e2` does: unit `count` for the one, and for the other the unit whose `games.pgn` it counts, its outcome naming the PGN's sha256 and the count it printed or the refusal; (3) the self-test asserts each mode's two rows (`opened`, then `done` naming what was written or counted and each input's sha256) and each mode's refusal of a script off HEAD, each seen red on the code before the fix, and a mutant that drops any of the calls killed; `test_s380_stage`'s `run` stays green with the stage now writing the `counts` rows; (4) no reading, ledger row, census or console of S380 is edited, and `count` is not run again on S380's readings, which `check_header` refuses under the fixed file (DEC-396 (3)); (5) the fast suite green in both builds
touches:    adocs/data/S380_causes.py (`cmd_count`, `cmd_counts`, `self_test`), adocs/data/README.md (`S380_causes.py`'s row)
excludes:   any change to S380's readings, its ledger copy, its verdicts or its count; running any S380 mode on real data; the other modes' checks, which hold; any change to how `adocs/data/S380_stage.sh` calls `counts` beyond what the new rows need
decisions:  DEC-171, DEC-395, DEC-396
closes:
paused_by:
author:     Opus 5.5 subagent, 2026-12-05, briefed by the coordinator
done:       2026-12-05 -- the suite green in both builds at the closing commit (`tools/gate.sh`, the coordinator's); the gap observed first on `cfaea8c` in a planted tree whose script is not HEAD's blob (`cmd_count` returned 0 and wrote its file, `cmd_counts` printed `S380-COUNTS 3 pairings at 8 games`, no ledger row from either), both refusing there on the fixed tree; `cmd_count` and `cmd_counts` call `scripts_at_head` and `ledger_open` before any input is opened and `ledger_close` after, `count` as the unit `count` with the ledger among its inputs, `counts` as the stage's unit (new `--method`, `--unit`, `--supersede`), its outcome written when it counts or refuses the PGN, with the PGN's sha256 and the count printed or the refusal, a PGN it cannot open or decode raising with its intent alone, as the record and `adocs/data/README.md` now say; `adocs/data/S380_stage.sh` passes `counts` those three; twenty-two self-test checks added, fifteen on the brief and seven on the coordinator's fast check, twenty red on `cfaea8c`'s functions (11 of 11 as first written) and two passing on them by design (`count refuses a file of another method among its files`, `counts refuses a pairing short of 2 x rounds games`), the self-test 131 ok before and 153 ok after; twelve mutants killed, and the fast check's three `--supersede` survivors, observed first, killed by the seven and by two checks added at the end of `tests/test_s380_stage.py`'s `run_path` (a relaunch under a changed script voided at `counts` without `--supersede` and played with it, both red on `cfaea8c`'s scripts); the test's two exact-row checks re-pinned to the exact new sequences on the coordinator's ruling A, three `cmd_counts` mutants turning them red; `test_s380_stage` `checks` 8, `paths` 8, `run` 23 ok in a PID namespace, its `run_path` 30 s wait left to S398; both gated builds 78/78, none skipped, format check silent, inside a private PID namespace; touches beyond the header recorded (`tests/test_s380_stage.py`, `adocs/data/S380_stage.sh`, `tests/CMakeLists.txt`'s comments); the relaunch under other scripts recorded as a known limitation, pinned by the stage test as it stands, not fixed and not filed; no S380 reading, ledger row, verdict or count touched and no S380 mode run on real data, the live ledger's sha256 `77c502e2...` before and after, `adocs/data/S380_ledger.tsv` and the six readings unchanged; `adocs/data/README.md`'s row amended, `DEV_MANUAL.md` and `MANUAL.md` checked, neither changed; `plan_prose_check.py` in its five modes and `tests/test_plan_citations.py` green on the closed file; no second tier owed (no `make_move`, generator or search change)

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

## Work

Done 2026-12-05 in the worktree `/home/max/ws/chesso-s397` (branch `s397`, at `cfaea8c`). Every command and its
output verbatim: `.tuning/coord/S397/S397_checks.txt` in the main tree. Only planted trees, planted readings and
planted unit PGNs were used; no S380 mode ran on real data, and `count` was not run on S380's readings.

**The gap, observed (accept (1)).** A driver imports the starting tree's `S380_causes.py` (sha256 `97c09338...`),
builds the self-test's planted tree, writes a planted reading under its method and a planted unit PGN (three pairings
at 2 x 4 games), and commits a change to `adocs/data/S152_select.py` in the planted tree, so that a script is not
HEAD's blob; `scripts_at_head` refuses it there. Then, 19:21: `cmd_count` returned 0, wrote its file and printed its
last lines; `cmd_counts` returned 0 and printed `S380-COUNTS 3 pairings at 8 games`. Neither wrote a ledger row; the
planted tree's ledger did not exist at the end. The same driver on the fixed tree, 19:23: both refuse, `adocs/data/
S152_select.py differs from HEAD's blob`, no row, no file.

**The fix (accept (2)).** `cmd_count` calls `scripts_at_head` after `method_commit` and before anything is opened,
then `ledger_open` for the unit `count`, naming its files and the ledger, then builds its `Out`, which hashes the
files; after `out.write()` it calls `ledger_close`, `written <out>`, each input's sha256, the ledger's among them.
`cmd_counts` takes `--method`, `--unit` (the stage's unit, `STAGE:UNIT`) and `--supersede`, and calls `method_commit`,
`scripts_at_head` and `ledger_open` for that unit before it hashes or reads the PGN. Its outcome row is written when
it counts the PGN, `counted <pgn> sha256 <64 hex>: S380-COUNTS ...`, or refuses it, the reader's refusal or the
count's, `refused <pgn> sha256 <64 hex>: <the refusal>`, before the refusal is raised again. A PGN it cannot open
raises before the count (`file_sha256`), and an error that is not a refusal passes through it (a PGN it cannot decode
raises `UnicodeDecodeError`, seen in a planted tree); either leaves `opened` without an outcome, as `cmd_e2` does
when it raises after its intent and `cmd_count` when `check_header` refuses one of its files, and the self-test pins
`opened` alone for the PGN it cannot open. `count` takes `--supersede` too, since it now meets `ledger_open`'s rule.
`adocs/data/S380_stage.sh`'s `play` passes the counts call `--method "$method" --unit "$stage:$name"` and
`"${supersede[@]}"`, nothing else changed. The ledger is one of `count`'s inputs: the sha256 its reading prints is
the ledger through the count's intent row, and its outcome is the next row, so the line now says so ("through this
count's intent row, its outcome row next").

**The tests (accept (3)).** Twenty-two checks added to `self_test` in all: fifteen on the first brief and seven on
the coordinator's fast check (below). The fifteen: count's two rows, `opened` naming `zero.txt` and `ledger.tsv` and
`done` naming the reading and both sha256 prefixes; the ledger's sha256 the reading prints equal to the ledger without
its last row, that row count's `done`; a file of another method among count's files refused, then that refusal
coming after its intent row with no outcome; a file count cannot open named in its intent row before any is opened;
counts' two rows on a planted unit PGN; on a PGN one game short its refusal, then the refusal as its outcome; a PGN
counts cannot open named in its intent row first; counts refusing a commit that is not the method commit, before any
row (two checks); count and counts each refusing a script off HEAD, before any row, count's file unwritten (two
checks each). Thirteen of the fifteen are red on `cfaea8c`'s functions; two pass on the old code by design, `count
refuses a file of another method among its files` and `counts refuses a pairing short of 2 x rounds games`, each the
refusal whose rows the check after it reads. Red first, 19:22, on the unfixed functions: 11 of the 11 then written
failed and those two passed (133 ok). With all twenty-two, 20:26, the self-test with `cmd_count` and `cmd_counts` put
back as `cfaea8c` has them: 20 failures, 133 ok. Green: 153 ok, 0 failures (131 ok before the step, 146 before the
fast check). Twelve mutants, each applied by hand to a scratch copy and run through the self-test, all killed, here
with the failures each gave on the final self-test, 20:27 to 20:30: each of the three calls dropped from `cmd_count`
(3, 7 and 4 failures), `ledger_open` moved after `Out` (1) or after the files are read (2), `method_commit`,
`scripts_at_head` and `ledger_open` dropped from `cmd_counts` (4, 2, 7), the `ledger_close` of the refusal or of the
count dropped (2 each), and `ledger_open` moved after the PGN is hashed (1) or read (3).

**Two assertions of `tests/test_s380_stage.py`, re-pinned on the coordinator's ruling A of 2026-12-05.** With the
fix, the stage's `counts` writes `opened` and `done` under the unit between its `launch` and its `played` or `void`.
Two existing checks compare a unit's events exactly and went red on that alone (seen 19:28 in `run` and 19:30 in
`paths`; in the gate, inside a private PID namespace, `test_s380_stage_run` was the one failure of 78 in `build`, where
the `&&` chain stopped, and, run on by hand, the one failure of 78 in `build-tune`, nothing skipped, the format check
silent). The brief left an assertion counting rows to the coordinator's word; the implementer stopped and asked, and
the ruling was A: each check names the exact new sequence, because the step's own accept (3) has the stage writing
the `counts` rows and `run` green, the expectation moves because the specified behaviour moved, and the new form pins
more rows than the old one, so nothing is loosened (B, rows under a unit of their own, departs from accept (2)'s unit;
C, filtering the rows out, loosens; both refused). Proved on a scratch copy before the ruling: `run` 21 ok, 0
failures, as `cfaea8c`'s tree gave 21 ok before the fix.

**The re-pinned checks are not vacuous.** Each of three mutants drops one of `cmd_counts`' ledger calls in a scratch
copy of the fixed tree, and the stage test's `run` mode was run on it in a private PID namespace, 19:46 to 19:49:
`ledger_open` dropped, both re-pinned checks red, the no-executable guard reading `[('e1-nine:Leorik 2.1', 'launch'),
('e1-nine:Leorik 2.1', 'done'), ('e1-nine:Leorik 2.1', 'played')]` (19 ok, 2 failures); the `ledger_close` of the
count dropped, the guard red alone, `launch`, `opened`, `played` (20 ok, 1); the `ledger_close` of the refusal dropped,
the short-PGN check red alone (20 ok, 1).

**The `--supersede` path, on the coordinator's fast check of 2026-12-05.** Three mutants survived the 146-check
self-test and the 21-check `run`, each observed on a scratch copy of the tree inside a private PID namespace, 20:20 to
20:23. (a) `args.supersede = args.supersede or 'implied'` before `cmd_count`'s `ledger_open`: in that literal form it
died by accident, its 6 failures all from an `AttributeError` on two existing count namespaces that carry no
`supersede`, so it was run again in the form meant, `getattr(args, 'supersede', None) or 'implied'`: 146 ok, it
survived. (b) The same before `cmd_counts`' `ledger_open`: the self-test 146 ok, `run` 21 ok, it survived. (c)
`"${supersede[@]}"` dropped from the stage's `counts` call: `run` 21 ok, it survived.

Seven self-test checks added, in a planted tree of their own. Count and counts run first under a planted sha of
`S380_causes.py` (`SCRIPTS`, put back after), counts on the PGN one game short, so each unit's first `opened` row
carries other scripts; one check that those four rows were written. Then, under the real sha, for each mode: run
without `--supersede` it is refused (one check) naming `<unit> was first run under other scripts` and `run again only
with --supersede`, before any row (one check); run with `--supersede=<reason>` it writes `supersede` with the reason,
then `opened`, then `done` (one check). Two checks added at the end of `tests/test_s380_stage.py`'s `run_path`, Tree A
and Tree B of the known limitation below as registered checks, each in a planted repository of its own, about 5 s
each: without `--supersede`, Leorik 2.1 reads `launch`, `opened`, `done`, `void`, `launch`, `void`, the console names
the rule, and the second launch's `games.pgn` is on disk; with it, `launch`, `opened`, `done`, `void`, `launch`,
`supersede`, `opened`, `done`, `played`, and the stage ends OK. Red first: the seven are among the 20 failures above,
and on `cfaea8c`'s two scripts with the final test file, 20:34, `run` gave 19 ok and 4 failures, the two new checks and
the two re-pinned ones. After, 20:31 to 20:33, the three killed, (a) in both forms: (a) 3 failures in the self-test
(150 ok) in the form meant and 9 in the literal one, (b) 3 failures in the self-test (150 ok) and 1 in `run` (22 ok), (c) 1 failure in
`run` (22 ok).

**Touches beyond the header.** `touches:` names `adocs/data/S380_causes.py` and `adocs/data/README.md`. The step
also changed:

- `tests/test_s380_stage.py`, the two expectations above, on the coordinator's ruling A of 2026-12-05.
  `paths_path`'s no-executable guard, old: `[r[2] for r in rows if r[1] == 'e1-nine:Leorik 2.1'] == ['launch',
  'played'],`; new: `[r[2] for r in rows if r[1] == 'e1-nine:Leorik 2.1'] == ['launch', 'opened', 'done', 'played'],`.
  `run_path`'s short-PGN check (R5), old: `ledger('e1-nine:Puffin 5.0', root2)[-2:] == ['launch', 'void'] and 'the
  games:' in open(con).read(),`; new: `ledger('e1-nine:Puffin 5.0', root2)[-4:] == ['launch', 'opened', 'done',
  'void'] and` / `'the games:' in open(con).read(),`. And two checks added at the end of `run_path` on the
  coordinator's fast check (below): a relaunch under a changed script voided at `counts` without `--supersede`, and
  played with it. No other line of the file changed; `run_path`'s 30 s wait for a launch to reach the ledger is
  S398's and is left as it was.
- `adocs/data/S380_stage.sh`, the `counts` call in `play`: three arguments, `--method "$method"`, `--unit
  "$stage:$name"` and `"${supersede[@]}"`, which `ledger_open` and the new rows need (the method it is passed, the
  unit the rows belong to, and the coordinator's reason for a run under other scripts, which the method's (a) has the
  stage pass through for every stage), and the comment above it saying so. The call's other arguments and its handling
  of a refusal are unchanged.
- `tests/CMakeLists.txt`, the comments above `test_s380_causes` and `test_s380_stage_run`, which now name the new
  checks. No test was added, removed or re-labelled.

**Known limitation, not filed as a step.** A unit voided once and relaunched under other scripts than its first
`counts` run's is refused at `counts` unless the stage was given `--supersede=<reason>`, and the stage records that
refusal as the unit's void after its games are played. First observed in the stage test's planted repository (its
stub engines and stub fastchess, nothing played for real), 19:49 to 19:50, inside a private PID namespace. Tree A: the
first launch of `e1-nine` with one game short, so `e1-nine:Leorik 2.1` reads `launch`, `opened`, `done` (refused),
`void`; then a change to `adocs/data/S152_select.py` committed; the second launch passed the stage's preflight, played
the hub's games, and `counts` refused, `e1-nine:Leorik 2.1 was first run under other scripts (2026-12-05T19:49:59): run
again only with --supersede "<the coordinator's reason>"`; the stage wrote `launch` and `void` with that refusal as
its reason, and `unit --event query` then answered `e1-nine:Leorik 2.1 is void twice: not launched again (method
(e))`. Tree B, the same with `--supersede=planted: relaunch under the fixed script` given to the second launch: the
unit reads `launch`, `supersede` (the reason), `opened`, `done` (`S380-COUNTS 3 pairings at 200 games`), `played`.
Both trees are now registered checks at the end of `test_s380_stage.py`'s `run_path`, so the behaviour is pinned as
it stands: the unit is voided after its games. Before this step nothing checked the scripts of a relaunch against the
first; `ledger_open`'s rule now does, but only once the games are played. Still not fixed and not filed: S380 is
closed, no step in the plan runs `adocs/data/S380_stage.sh` on real data again, and this step's accept (4) forbids
it. The fix would be a check at the stage's preflight, before a launch is recorded.

**Proofs on the final tree.** The self-test, 20:24: 153 ok, 0 failures. `tests/test_s380_stage.py` in a private PID
namespace, 20:36 to 20:38: `checks` 8 ok, `paths` 8 ok, `run` 23 ok, no failure and no skip in any. The TESTS rule's
gate, verbatim, `build` and `build-tune` configured as `DEV_MANUAL.md` says, `CLANG_FORMAT_MAJOR=22`, detached and
inside `unshare --user --map-current-user --pid --fork --mount-proc`, 20:38 to 20:48: 78 of 78 passed in each build,
no test skipped or not run, `./clang-format.sh --check` silent, exit 0, 622 s; `test_s380_causes` 10.11 and 9.79 s,
`test_s380_stage` 7.73 and 8.13 s, `test_s380_stage_run` 60.60 and 61.92 s; no failure, so nothing timing-sensitive
to re-run, with another agent compiling in its own worktree meanwhile. This file and `adocs/data/README.md` took
wording edits during and after the gate, and no test reads the README; so `plan_prose_check.py` in its five modes and
with no mode, and on this file, `tests/test_plan_citations.py`, and the plan-prose and citation tests of both builds
were run again after the last edit: nothing flagged, OK.

**Also checked.** `DEV_MANUAL.md` and `MANUAL.md` checked, neither changed: neither describes `S380_causes.py`'s
modes or its ledger, and the UCI surface is untouched. `adocs/data/README.md`'s row for `S380_causes.py` now says
`count` and `counts` check and write as the others do. No reading, ledger row, census or console of S380 was opened
for writing, and no S380 mode ran on real data; `adocs/data/S380_ledger.tsv` and the six readings are unchanged
(`git diff` empty), and the live ledger `.tuning/s380/ledger.tsv` kept its sha256, `77c502e2...`, at 19:20 before the
work, at 20:03 after it, at 20:19 before the fast-check work and at 20:49 after it. No second tier owed: no `make_move`, generator or search change.
