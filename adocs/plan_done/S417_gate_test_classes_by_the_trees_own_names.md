id:         S417
goal:       the gate test holds each class of the `adocs/` flag rule by the names the tree itself has, so a gate whose class is cut down to the planted names is red (S415's fast check, N1)
accepts:    (1) the `adocs` part gains rows, in both modes and for both flags, that plant in the sandbox every path the source tree holds under `adocs/` in the rule's classes, the paths taken from the tree by tool when the test runs and the classes stated in the test in its own words, apart from the gate's; each planted file is flagged and edited, the precondition is shown as case 74 shows it (`git status` names nothing, the file is not its index blob, the flag reads set), and the refusal must name every one; rows added and no existing row changed; (2) red first, observed: the thirteen cuts S415's fast check left alive (ten that name both planted files of a class as literals, three that cover both by one pattern), each rewritten by this step and green on the tree it starts on, each red on the new rows; the shipped gate green; (3) what still survives is stated with its bound: a cut that lists every name the tree holds today is the only kind left, and the step shows one such cut and says in `DEV_MANUAL.md` that the rows do not hold it; (4) at nice 10 beside twelve busy loops at nice 0 every part of the gate test ends inside its limit, three runs each, times recorded near idle and under that load, no `TIMEOUT` raised, a part split as S415 split its own where the new rows need it; (5) the mutant table in S415's form, `adocs/data/S417_script_mutants.py` and `.txt`: each registered part run alone, every run read as an assertion, a crash or a timeout, every earlier row still red on the cases its table names, the thirteen cuts killed by the new rows, the staged diff of the tree the table ran on kept
touches:    tests/test_gate_script.sh, tests/CMakeLists.txt, adocs/data/README.md, adocs/data/S417_script_mutants.py, adocs/data/S417_script_mutants.txt, DEV_MANUAL.md, adocs/plan_todo/S403_gate_tree_part_on_the_mac_bash_3_2.md
excludes:   any change to `tools/gate.sh`; raising a `TIMEOUT`; relaxing or re-wording an existing case; asking untracked files under `adocs/` (S404's ruling stands); a test that compares the gate's source text with a list kept in the test
decisions:  DEC-171, DEC-404
closes:
paused_by:
author:     Opus 5.5 subagent, 2026-12-10, briefed by the coordinator (DEC-185)
done:       2026-12-10, by the subagent, after three rounds of the fast check; the coordinator commits. (1) case 74 gains four rows, one for each mode and flag, a part each (`names` to `names4`), that plant, flag and edit every tracked name the checkout's index holds in the `adocs/` flag rule's classes (1028 on the completing tree), the classes in the test's own words, refused naming each with its flag; precondition by status, index tags and blobs; no line of an existing case changed. (2) red first: the 13 cuts S415's check left alive green at `0bb210f` on `adocs` and red on the rows; B1's G302 to G304, and G305, green through every part on round one's tree `cb414e0` and red on round two's, each on its pair's part; the shipped gate green. (3) does not hold as written, since "the only kind left" is false; what survives is wider: a list of the tree's names, a pattern that happens to cover them, a bound above their count, one shown of each passing every part; a cut telling planted bytes from the tree's; a class the tree empties; a gate skipping a file under `adocs/` with both flags set, and one skipping a flagged file absent under `adocs/data/` (older than the step, S421); each stated in `DEV_MANUAL.md`, the list, pattern and bound with when each starts to leave a name unasked, the emptied class with the classes holding fewest names, the other three named only; closed in that form by the coordinator's ruling, 2026-12-10. (4) 21 parts, 3 runs each at nice 10, near idle and beside 12 busy loops `ps` read at nice 0, 126 runs exit 0, the thinnest margin `stamps` 42.6 s, 17.4 s inside 60, the `names` parts at most 34.3 s; four parts added, no `TIMEOUT` moved. (5) 406 of 406 mutants killed by an assertion, no crash, no timeout, in one run on round two's tree `22410f4`, 155 min, not re-run in round three (the completing tree differs from it in six paths: `DEV_MANUAL.md`, the data index, the table file, this file, `tests/CMakeLists.txt` in comment lines only and the script in its docstring only); S415's 386 rows red on exactly their cases; G289 to G308 by case 74; the file is the run's, byte for byte. TESTS 103 of 103 in both builds and the format check green on `be053e2`, from which the completing tree differs in sentences only; prose, citation, index and provenance checks exit 0 on both. `MANUAL.md` checked, no change; S403's item (12) proposed. The second tier (DEC-141) is not owed: no `make_move`, `unmake_move`, generator or search change, no pruning rule; a test script, its registration, documents and evidence.

## Why

S408's rule asks classes of files under `adocs/`. S408's fast check found that case 74 held each class by one
planted file, and S415 added a second in each class, named outside any narrowing to the first. S415's fast check
then made the next cut: a class written as both planted names, or as one pattern that covers exactly those two.
Thirteen such cuts pass the `adocs` part. Six of them were run through all seventeen parts of the gate test and
the audit gate test, and pass everything. Between them they leave unasked files the suite reads today:
`S122_goldens.txt`, `S124_aa_20261112.txt`, `S240_rating_report.txt` and `ledger_seed.tsv`. It is S408's finding
one level up, and a third planted name would only move it one level further.

The shipped rule is right; the gap is again the test's. What the rule promises is that every file of those classes
in the tree is asked, so the rows that hold it take their names from the tree, in each mode with each flag: a cut
that leaves a tree name unasked in one mode with one flag, the file flagged and edited, is then red; one that still
asks every name the tree holds today stays green, beside the other kinds `DEV_MANUAL.md` lists as not held. The
classes are written a second time in the test, in its own words, because a test that reads them from the gate
would follow any cut of the gate.

A test that compared the gate's source text with a list would kill the same cuts and is excluded: it would be red
on every edit of those lines, right or wrong, and would say nothing about what the gate refuses.

Filler under DEC-171: none of this reaches play, the UCI surface or a reported score.

## Order and price

After S416. One mutant table run, about two hours at four jobs when S415 took it, and a fast check over the diff.
The table's test runs need no engine build; the TESTS gate at the end is one compile window.

## Work

By the implementer, 2026-12-10, in the worktree `chesso-s417` at `0bb210f`; scratch under its `.tuning/s417/`. Every
run below is in a scratch clone of the worktree there, each in its own session at nice 10, its signals reset first.
(1) to (6) are round one, the tree `cb414e0`; "Round two" below says what the fast check found and what changed,
and where they differ it holds.

### (1) The rows

Case 74 gains two rows, after S415's, in `tests/test_gate_script.sh`. The names: `git ls-files -z -- adocs` in the
checkout the test file sits in, its index, so tracked files only, each kept when `class74` puts it in a class.
`class74` writes the classes in the test's own words, by directory and the name's end (a `.md` directly in
`adocs/`, `plan_todo/` or `plan_current/`; directly in `adocs/data/` a `.py`, `.sh`, `.tsv`, `.txt`, `.pgn`, `.json`
or `.cpp`, or `S219_aa_calibration.log`), and does not read `tools/gate.sh`. At `0bb210f` it keeps 1027 names, the
same list, byte for byte, as `git ls-files` over the gate's eleven pathspecs there. Each name is planted in the
eighth sandbox as one line naming it, not its bytes (125429997 bytes at `0bb210f`), unless the sandbox holds it
already, and committed, with an empty commit on top so that the gate by ref does not size each planted file; the
add and the commits run with `core.fsync=none`, since the workstation's global `core.fsync=added` made the add 7.2
s against 0.09. Rows: every name flagged at once and edited, by ref from assume-unchanged (`names`) and under
`--message` from skip-worktree (`names2`), the flags alternating along git's index order, so each file carries each
flag once and is refused once in each mode. Flags are set and cleared by one `git update-index -z --stdin` call per
flag. The precondition, batched: `git status --porcelain --untracked-files=no` names nothing; `git ls-files -z -s
-v`'s flagged entries are exactly the names with their tags (`h`, `S`) and nothing else; `git hash-object
--stdin-paths` over them differs from each index blob. The refusal: one `GATE-FAILED`, nothing called, the exact
line in the mode's words naming every name with its flag and `not its index blob` in git's order, then the remedy,
read by `grep -qF -f` from a file (the line is about 60 kB). On failure the row names the first name the refusal
leaves out. No existing line of a case changed: `git diff 0bb210f` of the test file adds the block and changes four
lines outside every case (the usage line, the part check and its message, the eighth sandbox's part guard), and
re-words the parts paragraph.

### (2) Red first

Two clones, 2026-12-10 05:26 to 05:27, four at a time at nice 10: `c0` at `0bb210f`, and `c1`, `0bb210f` with this
step's test file, `tests/CMakeLists.txt` and `S417_script_mutants.py` committed (1028 names in its index). The
thirteen cuts are written by `S417_script_mutants.py`'s own writer, G289 to G301, from the gate's call and case 74's
`read74` and `second74`: family D, the ten glob classes each as the literal names of its two planted files
(G289 to G298); family E, `[ps]*.md`, `*[gs].txt` and `[St]*.tsv` (G299 to G301). Each of S415's fast check's
thirteen, as its `q1_cuts.txt` lists them (the reviewer's evidence), is one of these. Each cut: `c0`'s `adocs` part
exit 0, no failure; `c1`'s `adocs` exit 0; `c1`'s `names` red on its row, `74/tree from assume-unchanged/ref`, and
`names2` on its row, `74/tree from skip-worktree/message`, each naming the first tree name its refusal leaves out
(`adocs/comment_study.md` for G289 and G299, `plan_current/S126_full_refit_after_search.md` for G291,
`S022_v1_sprt_pairs.txt` for G295, `S022_v1_sweep.txt` for G300, `DEC033_depth_vs_eval.tsv` for G301). The shipped
gate: `c0`'s `adocs` and `c1`'s three parts exit 0.

### (3) What survives

One cut of the step's own, X01: `adocs/plan_current/*.md` as the literal names `c1`'s index holds there,
`S126_full_refit_after_search.md` and `S385_provenance_audit_before_the_version.md`, beside the two planted,
`S998_step.md` and `open.md`. It passed `c0`'s `adocs` and `c1`'s `adocs`, `names` and `names2` (exit 0 each, same
run). `DEV_MANUAL.md` says the rows do not hold such a cut and that the test that would, a comparison of the
gate's source text with a list, is excluded; and that the rows plant names and not bytes, so a cut telling a
planted file from the tree's by its contents is not held either. A class in which the tree holds no name gets no
planted name from these rows.

### (4) The parts

First form, the four runs of S415's form (each flag order in each mode) in one part: 19.8 s near idle, 148.4 s at
nice 10 beside 12 nice-0 busy loops after a 60 s warm-up (05:08 to 05:12). A run marked at each step (05:19)
found the gate's 1027 `git hash-object` calls and the test's own strings, grown a name at a time, the two costs:
in one part of one row, beside the loops after 30 s, the loop that built the strings 19.5 s and the gate run 17.3
s. So the strings go to files, and the rows are two parts of one gate run each, `names` and `names2`, registered as
S415 registered its own; no `TIMEOUT` changed. Before the strings went to files the two parts read 53.0 and 53.4
s beside the loops (05:14 to 05:16); after, the timing below.

Timed, every registered part, three runs each, by `ctest`'s command at nice 10, from a clone holding the test file
as shipped (tree `026d5f9`), 2026-12-10 05:28 to 06:01: near idle (load 0.66 to 2.11) and then beside 12 busy
loops at nice 0, their PIDs recorded as started and stopped by PID after a 60 s warm-up (load 7.88 to 13.89).
114 runs, every exit 0; the 12 loop PIDs gone after. Beside the loops the slowest part `stamps` 40.0 to 42.8 s,
17.2 s inside its 60; `names` 29.2 to 34.3 s, `names2` 30.3 to 32.9 s; every other part as `DEV_MANUAL.md`'s
table gives. Near idle every part 2.6 to 18.2 s.

### (5) Mutants

`adocs/data/S417_script_mutants.py` loads S415's script, not edited, and adds G289 to G301, the thirteen cuts of
(2), written from the gate's own call and case 74's planted names, a class or name not found once a hard error.
Not cut, in its docstring: a class cut to every name the tree holds in it today (X01 above), the S219 log's
literal magic, and the earlier tables' not-cut. Before the run, `--table` read S415's table whole: 386 rows, 386
ids distinct, every one read, its header's 386; the ids it printed identical to the file's; S415's writer's 372
files byte for byte the same as this script's. The staged diff saved first (it stays in the step's evidence, not
the tree). Run whole from a clone whose HEAD is a scratch commit of the staged tree (`580ec97`, the worktree
index's), `--run 4` at nice 10, 2026-12-10 06:01:39 to 08:22:27, 141 min, one-minute load 2.06 to 5.56: **399 of
399 killed, every one by an assertion, no crash, no timeout**; G289 to G301 each by case 74 alone; every row of
S415's 386 red on exactly the cases and tests S415's table names, no column moved. One sentence of the header
template, saying the files written after the run are not read by the table's tests, was too broad: case 74's
rows by the tree's names read every name, so the list they plant differs from the run's by this script's table,
added, and this file, moved out of `plan_todo/`; and the import order test copies every `adocs/data/*.py`, this
script among them, though it runs only those the suite runs. The template was corrected after the run and the
table's header rendered again from it with the run's own values by a scratch script that refuses unless the old
template rendered the run's header byte for byte; the rows are the run's, byte for byte. The tree that completes
S417 differs from the table's in that sentence of the script, the table's header, `DEV_MANUAL.md`,
`adocs/data/README.md` and this file.

### (6) Documents and gates

`DEV_MANUAL.md`, the gate section: case 74's rows by the tree's names, what they hold and what they do not (a cut
listing every tree name; a cut telling planted bytes from the tree's), and why no test here holds the first; the
two new entries, their cost and the timing table of the nineteen parts; S417's mutant set, its reading and its
command, S415's command kept as S415's evidence. `MANUAL.md` checked: it names `tools/gate.sh` only for the
`Bench:` line a commit carries; no change. `adocs/data/README.md` gains a row for each new file. S403's item is
proposed to the coordinator, not written there. `tools/gate.sh` and `src/` are not edited.

On the staged tree `43f8fd7`, the stamp not yet written and the header's sentence in its first correction, both builds configured as `DEV_MANUAL.md` does, Release,
without a compiler launcher: TESTS, 101 of 101 in both builds and the format check green, 2026-12-10 08:24:58 to
08:42:50; then `tools/plan_prose_check.py` in its default, `--prose`, `--citations`, `--touches` and `--gate`
modes, 0 flagged each, `tests/test_plan_citations.py`, 20 tests OK, `S414_index_check.py`, `S414-INDEX-OK`, and
`S385_provenance.py` on a dangling scratch commit of that tree, exit 0, 08:43:04 to 08:43:12. The same checks
were run again on round one's final tree, `cb414e0`, its stamp written: TESTS 101 of 101 in both builds and the
format check green, 08:44:52 to 09:00:30, the other checks exit 0, 09:00:38 to 09:00:45.

## Round two

The fast check over round one's tree `cb414e0` read "not fit" (its report is the coordinator's evidence; its runs
are the reviewer's).

- **B1, accept (1) per file.** Round one's two rows gave each name one flag per mode, by its parity along the
  index, so each file was held in two of the four (mode, flag) pairs. The reviewer's three cuts, each leaving one
  real file unasked in one pair (`S219_aa_calibration.log` and `S122_goldens.txt` under `--message` with
  skip-worktree, `ledger_seed.tsv` by ref with skip-worktree), passed every part and the audit gate test there.
  Ruled by the coordinator: every pair. Now four rows, one for each mode and flag, every name with the one flag:
  `names` by ref with assume-unchanged, `names2` under `--message` with skip-worktree, `names3` by ref with
  skip-worktree, `names4` under `--message` with assume-unchanged, a part each, registered as S415 registered its
  own, 60 s each, none raised. The alternation is gone. The precondition and the refusal are as in (1), with the
  one flag.
- **Red first for B1**, 2026-12-10 09:53 to 10:03, two clones: `cr1`, `0bb210f` with round one's diff applied (its
  tree `cb414e0`), and `cr2`, round two's working tree. Each cut and the shipped gate through every part each
  clone registers (19 and 21), each alone at nice 10, and the audit gate test. S417's script writes them as G302 to
  G308; G302, G303, G304 are byte for byte the reviewer's K01, K07, K08, and G307, G308 its K02, K03. G302 to
  G305 (the three, and `S124_aa_20261112.txt` under `--message` with assume-unchanged) pass every run on `cr1`
  and fail on `cr2` the one part of their pair, naming the file. G306 (`S240_rating_report.txt` by ref with
  assume-unchanged) and the whole-class cuts G307, G308 fail on both, each the one part of its pair. The shipped
  gate passes every run on both.
- **N1, accept (3) whole.** Three cuts that still ask every name the tree holds today: X01, round one's list for
  `plan_current/`; X02, `adocs/data/[Sp]*.txt` (every tracked `.txt` there starts with `S`, the planted one with
  `p`); X03, the gate naming at most 1100 flagged entries under `adocs/` (the rows flag 1028). Each passes every
  run on both clones in the same run. Each leaves nothing unasked today; X01 starts to when a step file lands in
  `plan_current/`, X02 when a tracked `.txt` there starts with another letter, X03 when the classes hold more than
  1100 names. `DEV_MANUAL.md` and the script's docstring name the kind whole.
- **N2.** `DEV_MANUAL.md` says a class the tree empties gets no row from the tree's names, and which classes hold
  fewest: at the tree that completes S417 the S219 log's (1), `plan_current/` (2), `.json` (8), `adocs/*.md` (10).
- **B2.** `tests/CMakeLists.txt` now says the 148.4 s was four gate runs in one part; `DEV_MANUAL.md` says four of
  the six cuts S415's reviewer ran through every part left files the suite reads unasked and two left nothing
  today, as that reviewer's; the commit draft says all thirteen passed the `adocs` part at `0bb210f`, six of them
  every part; `## Why` above no longer says a cut has to list every real name.
- **Timing, accept (4).** Every registered part, three runs each, from `cr2` (its test file the shipped one), the
  launcher at nice 0 and each part at nice 10; before the first run `ps` read the launcher and each of the 12 loops
  at nice 0, and at nice 10 a process started the way each part is started (`nice -n 10 sleep`); 2026-12-10 14:21 to 14:58, near idle (load 0.04 to 1.39) and beside the loops after a 60 s warm-up
  (load 7.93 to 13.97): 126 runs, every exit 0, the loops gone
  after. The thinnest margin is `stamps`, S415's part, 42.6 s, 17.4 s inside its 60; the four `names` parts 24.3
  to 34.3 s, 25.7 s inside at least. A first timing of round two (10:03 to 10:36) was launched at nice 10, so its
  loops ran at nice 10 and its parts at nice 19 (the second fast check's B3); none of its numbers is used.
- **The table, accept (5).** 406 of 406 killed, every one by an assertion, no crash, no timeout, the table re-run whole from a clone of
  round two's staged tree (`22410f4`), 2026-12-10 10:36:13 to 13:11:14, 155 min at four jobs at nice 10, one-minute
  load 2.15 to 8.48; G289 to G308 each by case 74 alone; every row of S415's 386 red on exactly its cases, and no row
  of round one's 399 moved. The header was settled before the run and the shipped file is the run's, byte for
  byte; the staged diff of that tree was saved first. Round one's header had been re-rendered after its run; this
  one was not.
- **The tree that completes S417 against the table's.** `git diff-tree -r` between `22410f4` and the completing
  tree names six paths, each modified: `DEV_MANUAL.md`, `adocs/data/README.md`, `adocs/data/S417_script_mutants.txt`,
  this file, `tests/CMakeLists.txt` and `adocs/data/S417_script_mutants.py`; no path added or removed, so case 74's
  rows plant the same names. The table's header names the first four. `tests/CMakeLists.txt` differs in comment
  lines only, round three's times (its diff with the comment lines dropped is empty); the script in its docstring
  only, round three's wording of G302 to G308 (the two files' syntax trees, the module docstring dropped, compare
  equal, and its `HEADER` rendered with the table's own values still equals the table's header byte for byte).
  `--table` prints the same output on both trees, the same 21 registered parts. No test of the table runs or reads
  the other four (the import order test copies `adocs/data/*.py` alone; case 74's rows read names under `adocs/` by
  `git ls-files`).
- **Documents.** `DEV_MANUAL.md`: the rows by the tree's names in their four pairs, B1's cuts, the kind that
  survives named whole with its three examples and when each would start to leave a name unasked, the classes
  holding fewest names, the four entries with the timing table of the twenty-one parts, and S417's mutant set.
  `adocs/data/README.md`: both S417 rows rewritten for 406 cuts and the re-run. `MANUAL.md` checked again: it names
  `tools/gate.sh` only for the `Bench:` line; no change. S403's item (12) proposed again, with four parts.
- **Gates.** TESTS (both builds, format check), `tools/plan_prose_check.py` in five modes,
  `tests/test_plan_citations.py`, the index check and provenance on a dangling scratch commit. TESTS on the staged
  tree `80c17cf`, before this stamp: 103 of 103 in both builds and the format check green, 2026-12-10 13:12:13 to
  13:28:20. The whole set again on the completing tree, this stamp written; the hand-back to the coordinator
  holds both.

## Round three

The second fast check's delta review read "not fit" on the documents; the tests and the table held.

- **B3.** Round two's first timing was launched through a nice-10 launcher, so its loops ran at nice 10 and its
  parts at nice 19, while the documents said nice-0 loops. Re-timed from a nice-0 launcher; before the first run `ps`
  read the launcher and the loops at nice 0 and a process started the way each part is started (`nice -n 10 sleep`)
  at nice 10, logged (`## Round two`, timing); every time and load now stated is that run's.
- **B4.** `## Why` now says what the rows make red and what stays green. `DEV_MANUAL.md`, the data index and the
  script's docstring give
  G302 to G304 as the check's B1 cuts, G305 and G306 as the step's own, G307 and G308 as the check's K02 and K03.
- **N10.** The `accepts:` line is back to its bytes at `0bb210f`; an earlier round had re-worded accept (3) inside
  the step. The stamp says how (3) closed.
- **N8, N9.** Two kinds older than the step pass every part: a gate skipping a file under `adocs/` with both flags
  set, and one skipping a flagged file absent under `adocs/data/`. `DEV_MANUAL.md` lists them as not held; S421
  takes them. Not fixed here.
- **N11.** The thinnest margin is `stamps`, 17.4 s in this run; the check's own run read 16.5 s.
- **Not re-run:** the mutant table. Its tree `22410f4` and the completing tree differ as `## Round two` says.
- **Gates.** TESTS, 103 of 103 in both builds and the format check green, on the staged tree `3e7b583`, 2026-12-10
  15:34:12 to 15:50:18, and on `be053e2`, 15:50:31 to 16:06:30, with `tools/plan_prose_check.py` in five modes,
  `tests/test_plan_citations.py`, the index check and provenance on a dangling scratch commit, each exit 0. The
  completing tree moves sentences only from `be053e2` (the third check's N12, N13, N16: this file, `DEV_MANUAL.md`
  and the script's docstring); on it those four checks ran again, TESTS not, which the coordinator's commit gate
  runs. The hand-back to the coordinator holds each reading.
