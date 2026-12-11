id:         S455
goal:       `DEV_MANUAL.md`'s paragraph on what case 74's rows by the tree's names do not hold states its counts as read by a command at a named commit and no "today" the tree can outgrow, and the gate test's comment on the size of case 74's refusal line names no count or the one read with its commit
accepts:    (1) the count of tracked names under `adocs/` in case 74's classes re-read by a command written into this file, at `0bb210f`, at S417's commit `c1f26a22` and at the commit the step starts from, each output recorded here, so no count is copied from the paragraph; (2) the paragraph "What the rows do not hold" rewritten: its "where the rows flag 1028" replaced by the count (1) reads at the commit named beside it; "Today each leaves nothing unasked" replaced by a sentence dated to a named commit, followed by the condition under which each of the three cuts starts to leave a name unasked; and, for each condition, whether it holds at the step's starting commit, by a git read stated here: the bound (the class count against 1100), the list (the step files in `adocs/plan_current/` against two), the pattern (whether a tracked `.txt` directly under `adocs/data/` starts with a letter other than `S`); (3) the comment at case 74's read loop in `tests/test_gate_script.sh` names no count, or names the size read with its commit, and nothing else in the file changes; (4) no claim is written that the rows now kill a cut, unless (5) is taken; (5) only if the implementer argues in this file that a reader needs it: S417's mutant script run for the bound cut and the list cut on the starting tree, the verdict recorded; otherwise no mutant run; (6) `python3 -B tools/plan_prose_check.py --citations` and `--prose` green; both gated builds green and `./clang-format.sh --check` clean; `MANUAL.md` checked
touches:    DEV_MANUAL.md, tests/test_gate_script.sh (one comment)
excludes:   any assertion, case or part of `tests/test_gate_script.sh`; `tools/gate.sh`; S417's step file and every record under `adocs/data/` (append-only); the paragraph's other sentences, which are S417's account; rewriting `DEV_MANUAL.md`'s S417 section beyond the one paragraph and the counts it states
decisions:  DEC-135, DEC-171
closes:     <!-- none: found by S403's workstation half, 2026-12-11, and its fast check, not an audit -->
paused_by:
author:
done:

## Why

S403's accept (5), read on the workstation at `1abe4024` (`adocs/data/S403_workstation.txt`, point (2)), rebuilt
case 74's refusal line from the index: 1139 names in the classes. `DEV_MANUAL.md`'s paragraph "What the rows do not
hold", written at S417, names three cuts of the gate's class rule that would pass every row because they still ask
every name the tree holds, and says "Today each leaves nothing unasked". The tree has outgrown two of them:

- **The bound.** The paragraph describes "naming at most 1100 flagged entries under `adocs/`, where the rows flag
  1028", and says it starts to leave a name unasked "when the classes hold more than 1100 names". The classes hold
  1139 at `1abe4024`, and 1141 after S403's workstation record adds `S403_workstation.sh` and `.txt`.
- **The list.** It describes "`adocs/plan_current/*.md` as the literal names of the two step files there", and says
  it starts to leave a name unasked "when a step file lands in `plan_current/`". `plan_current/` held two step files
  at `0bb210f` and at `c1f26a2` (S126, S385), and holds three at `1abe4024` (S126, S385, S403).
- **The pattern** still holds: every tracked `.txt` directly under `adocs/data/` starts with `S` at `1abe4024`.
- **The comment** at case 74's read loop in `tests/test_gate_script.sh` says the line is "about 75 kB at 1030
  names". It reads 79188 to 82616 bytes at 1139 names (`S403_workstation.txt`).

**The paragraph's 1028 matches no commit it could have been read at.** The count by case 74's rule, read by
`git ls-tree -r -z --name-only <commit> -- adocs` through the classes (`adocs`, `adocs/plan_todo` and
`adocs/plan_current` by `*.md`; `adocs/data` by `*.py`, `*.sh`, `*.tsv`, `*.txt`, `*.pgn`, `*.json`, `*.cpp` and
`S219_aa_calibration.log`), is 1027 at `0bb210f`, the commit the same section names ("At `0bb210f` that selects 1027
names"), and 1030 at S417's own commit `c1f26a22`, which is where the MacBook read 1030. No record names a tree at
1028. So (1) re-reads the count by a command and does not copy it.

**Nothing is red and nothing is less guarded.** The rows read the index each time they run. Growth adds names
to them; it removes none. The three cuts are hypothetical mutants, not code in the tree. What is wrong is a
paragraph and a comment.

**Why the step makes no claim that the rows now kill a cut.** S403's lines first proposed a goal that said which
cuts "have since started to be killed by the rows", and a correction that left that claim out. That is a claim about
how a mutant behaves. This project takes such a claim from a run, not from arithmetic on counts (CLAUDE.md,
"Nothing is believed without a measurement"). What can be read without a run is whether each cut's own stated
condition holds at a commit, by a git read. That is what the paragraph needs to stop being false. So the rewrite
states the conditions and whether they hold, and claims no kill. (5) leaves the mutant run open, if the implementer
argues that a reader needs the kill itself. The default is no run.

**Why the sentence is dated rather than updated.** Any count of today's tree goes stale at the next commit that
adds a data file. That is how "today" came to be wrong. A sentence dated to a commit, with the condition
that ends it, stays true.

## Class (BUGS as DEC-171 scopes it)

**A filler.** It is a defect in a document and a test comment. It is not reachable in ordinary play or on the UCI
surface. It moves no reported score, move or line, and no verdict of `tools/gate.sh` or of its test.

## Order and price

Documents only, beside S428. It should come before S435, which reorders `DEV_MANUAL.md` and takes per-step
history out, and could otherwise carry the stale paragraph along or drop it. No machine time beyond the gate, which
the test comment puts in play: (1) and (2) are git reads that take seconds, and there is no mutant run unless (5)
is argued.
