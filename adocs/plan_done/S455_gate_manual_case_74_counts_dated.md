id:         S455
goal:       `DEV_MANUAL.md`'s paragraph on what case 74's rows by the tree's names do not hold states its counts as read by a command at a named commit and no "today" the tree can outgrow, and the gate test's comment on the size of case 74's refusal line names no count or the one read with its commit
accepts:    (1) the count of tracked names under `adocs/` in case 74's classes re-read by a command written into this file, at `0bb210f`, at S417's commit `c1f26a22` and at the commit the step starts from, each output recorded here, so no count is copied from the paragraph; (2) the paragraph "What the rows do not hold" rewritten: its "where the rows flag 1028" replaced by the count (1) reads at the commit named beside it; "Today each leaves nothing unasked" replaced by a sentence dated to a named commit, followed by the condition under which each of the three cuts starts to leave a name unasked; and, for each condition, whether it holds at the step's starting commit, by a git read stated here: the bound (the class count against 1100), the list (the step files in `adocs/plan_current/` against two), the pattern (whether a tracked `.txt` directly under `adocs/data/` starts with a letter other than `S`); (3) the comment at case 74's read loop in `tests/test_gate_script.sh` names no count, or names the size read with its commit, and nothing else in the file changes; (4) no claim is written that the rows now kill a cut, unless (5) is taken; (5) only if the implementer argues in this file that a reader needs it: S417's mutant script run for the bound cut and the list cut on the starting tree, the verdict recorded; otherwise no mutant run; (6) `python3 -B tools/plan_prose_check.py --citations` and `--prose` green; both gated builds green and `./clang-format.sh --check` clean; `MANUAL.md` checked
touches:    DEV_MANUAL.md, tests/test_gate_script.sh (one comment)
excludes:   any assertion, case or part of `tests/test_gate_script.sh`; `tools/gate.sh`; S417's step file and every record under `adocs/data/` (append-only); the paragraph's other sentences, which are S417's account; rewriting `DEV_MANUAL.md`'s S417 section beyond the one paragraph and the counts it states
decisions:  DEC-135, DEC-171
closes:     <!-- none: found by S403's workstation half, 2026-12-11, and its fast check, not an audit -->
paused_by:
author:     Opus 5.5 subagent, briefed by the coordinator: written 2026-12-17 on `b6db09e4` in `chesso-s455`
done:       2026-12-17 -- on `b6db09e4` with this tree (`chesso-s455`): the class count read by the command below, 1027 at `0bb210f`, 1030 at `c1f26a22`, 1145 at `b6db09e4`, and 1145 again by the gate's own eleven pathspecs over the clean index at `b6db09e4`; the paragraph "What the rows do not hold" rewritten, its counts dated to `c1f26a22` and the three conditions read at `b6db09e4`, the list's and the bound's holding and the pattern's not; case 74's comment names no count, the test's diff one comment line, `bash -n` clean; no claim that the rows kill a cut, (5) not taken, no mutant run; `--citations` and `--prose` green; the full suites are left to the landing gate: the landing commit is made only on a green `tools/gate.sh`, which runs TESTS in both builds and the format check on the tree it holds; no file under `src/` changes, so no bench; `DEV_MANUAL.md` changed, `MANUAL.md` checked, no change; no step filed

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

## Work

2026-12-17 from 09:07, on `b6db09e4`: text only, no build and no run, the machine held by others.

**(1) The count**, by case 74's classes written as one pattern over the commit's tracked names:

```
for c in 0bb210f c1f26a22 b6db09e4; do
  git ls-tree -r -z --name-only $c -- adocs | tr '\0' '\n' \
    | grep -cE '^adocs/((plan_todo/|plan_current/)?[^/]*\.md|data/([^/]*\.(py|sh|tsv|txt|pgn|json|cpp)|S219_aa_calibration\.log))$'
done
```

It printed 1027 at `0bb210f`, 1030 at `c1f26a22` and 1145 at `b6db09e4`. The first two are the counts the same
section and S417's MacBook read name; no commit read gives 1028. As a cross-check, `git ls-files` with the gate's
eleven pathspecs (`tools/gate.sh`, the `inputs_flagged` call under "WHAT THE SUITE READS UNDER adocs/") over the
clean index at `b6db09e4` also counts 1145.

**(2) The three conditions**, each by a git read:

- The bound: the count above against 1100. 1030 at `c1f26a22`, 1145 at `b6db09e4`: holds at the start.
- The list: `git ls-tree --name-only <c> adocs/plan_current/`, the `.md` names. At `c1f26a22` S126's and S385's; at
  `b6db09e4` S385's and S403's. The count is two at both, but a list written at `c1f26a22` names S126's and not
  S403's. So the paragraph now states the condition as "a step file it does not name lands", which is what leaves a
  name unasked; by that it holds at the start. Two against two alone would have read "does not hold" and been wrong.
- The pattern: `git ls-tree --name-only <c> adocs/data/`, the `.txt` names not starting `adocs/data/S`. None at
  `0bb210f`, `c1f26a22` or `b6db09e4`: does not hold at the start.

The paragraph keeps its opening "every name the tree holds today": S417's account, excluded, and it names the tree at
whatever moment a cut is written, no count that can be outgrown. From its start to "No test here holds that kind."
it grows from 12 lines to 16 and from 154 words to 196: the dated counts, the list's two names and the conditions
read at `b6db09e4`.

**(3)** The comment at case 74's read loop said "about 75 kB at 1030 names". It now says the line grows with the
tree's names past BSD grep's 65536 bytes, and names no count. `git diff` of `tests/test_gate_script.sh` is that one
line; `bash -n` parses the file.

**(4), (5)** No kill is claimed. (5) is not taken: a reader of the paragraph needs to know whether a cut's condition
holds, which a git read settles; whether the rows then refuse the cut is a mutant's behaviour, which this step leaves
unmeasured.
