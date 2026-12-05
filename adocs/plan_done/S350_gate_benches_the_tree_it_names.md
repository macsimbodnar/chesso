id:         S350
goal:       `tools/gate.sh` never compares a commit's `Bench:` line with a binary built from another tree, and never trusts a cached parent binary it has not identified
accepts:    (1) `tools/gate.sh <ref>` benches a build of `<ref>`, or refuses, where at `d10092f` it benches the working tree against `<ref>`'s message; the wrong comparison is reproduced first, on a planted commit whose message disagrees with the working tree's bench; (2) `--build-parent` identifies a cached `.ref-builds/` binary by `id name` before reusing it and rebuilds or refuses on a mismatch, seen first on a planted stale cache; (3) each case is in the gate's own test, red first; (4) the automatic gate's ordinary path, `--message` on the staged tree, is byte-identical in what it builds and prints, shown on one real commit; (5) `DEV_MANUAL.md`'s gate section follows; both gated builds green
touches:    tools/gate.sh, tests/, DEV_MANUAL.md
excludes:   `tools/gate_extra.sh`; what the gate checks beyond the bench signature
decisions:  DEC-140, DEC-171, DEC-220
closes:     2026-12-01_adversarial-F04
blocks:
paused_by:
author:     Opus 5.5 subagent, 2026-12-05, briefed by the coordinator
done:       2026-12-05 -- the suite green in both builds at the closing commit (`tools/gate.sh`, the coordinator's); the three wrong comparisons reproduced first on the unfixed gate (`b9ed9df`'s) over a fake tree whose binary benches what the checkout holds: `tools/gate.sh <P>` from Q's checkout `GATE-DONE 12345` over P's own 11111, a stale `.ref-builds/` binary benched unasked to a false `GATE-DONE (no functional change)`, and a later-edited, an unstaged and a skip-worktree log each a false red by ref; the fix in `tools/gate.sh`: by ref, before anything is built, `git diff --quiet "$ref" --` and no untracked file under `src/` or `GATE-FAILED` for the tree; the block's log by ref read with `git cat-file blob "$ref:$log_path"` through `log_read`, message mode's argv unchanged; a cached `--build-parent` binary asked `uci` and reused only when its `id name` resolves to the parent's commit, clean and not tune, else refused naming the answer; cases 38 to 43 of `tests/test_gate_script.sh` red first on the unfixed gate (27 failures, all theirs; 42 and 43 written after the fast check), `ok` after, no assertion of cases 1 to 37 changed, `tests/test_audit_gate_script.sh` untouched and `ok` on both; 57 of 57 mutants killed (`adocs/data/S350_script_mutants.py`: S362's 35 with G13 re-anchored, S362's script alone now stopping at that anchor, and G36 to G57, G52 to G57 the fast check's survivors, each S350 cut by its own row; `S350_script_mutants.txt`); accept (4): `--message` by both gates in one scratch clone, cmake/ctest calls byte-identical and exit statuses equal, on `5c695bf` with the real suites (75 tests each) `GATE-DONE 4586026 (no functional change)` from both, the output byte-identical once make's `-j8` target order and ctest's timings are normalised, as the unfixed gate's own second run (the A/A) needs too, and on S126's prepared landing message, its DEC-220 block and placeholders, suite stubbed and bench real, the whole output byte-identical raw (`SPRT block checked: cand 162777c+7e7549ac4688 ...`, `GATE-DONE 4299093`); the three pieces seen on real engine binaries in that clone (an identified cache reused, a dirty and a tune build refused); both gated builds 78/78, none skipped, format check silent, inside a private PID namespace; `DEV_MANUAL.md` changed (the gate section: ref mode from a checkout and why, the recipe for an older commit, the log by ref, `--build-parent`'s identification, the cases, the mutant procedure on S350's script), `MANUAL.md` checked, unchanged (the UCI surface is untouched); `src/` and `tools/gate_extra.sh` unchanged; `plan_prose_check.py` in its five modes and `tests/test_plan_citations.py` green on the closed file; no second tier owed (no `make_move`, generator or search change); what it found and does not fix filed as S400

## Why

`adocs/audit/2026-12-01_adversarial.md`, F04, from the script's text, not run. The gate is what makes "every commit is green" and the `Bench:`
trailer mean something; two of its side paths compare a message with the wrong binary. `2026-09-10_adversarial-F06`'s
closure was partial. Filler under DEC-171: the ordinary path is not affected.

## Noted 2026-12-01, from S362's fast check

In ref mode the gate also reads the DEC-220 block's log from the working tree and the index (`[[ -f "$log_path" ]]`,
the `grep` and `sed` reads, `ls-files`), not from the ref's tree: `tools/gate.sh <old ref>` gives a false red after a
log is later edited, moved or trimmed, and ref mode on HEAD judges an unstaged edit of the log. Nothing is misjudged
today (all 47 logs are byte-identical at HEAD and at their own commits). The fix belongs with this step's: read the
log with `git show "$ref:$log_path"` in ref mode, beside the bench of the tree the ref names. No `accepts:` line is
rewritten; this is the same defect's second face.

## Work

Done 2026-12-05 in the worktree `/home/max/ws/chesso-s350` (branch `s350`, at `b9ed9df`). Every command and its
output verbatim: `.tuning/coord/S350/S350_checks.txt` in the main tree. "The unfixed gate" below is
`git show b9ed9df:tools/gate.sh`; accept (1)'s `d10092f` is the audit's tree, and S362 changed the script between
the two without changing a line of either path (`git diff d10092f b9ed9df -- tools/gate.sh` holds no line naming
`build_parent`, `parent_binary`, `.ref-builds`, `diff --quiet` or the ref's `diff-tree --name-only`).

**The three wrong comparisons, reproduced first on the unfixed gate**, over a fake tree in the form of
`tests/test_gate_script.sh` (stubbed `cmake`, `ctest` and `clang-format.sh` that record their calls) whose
`build/src/chesso` benches the number held in the tracked file `src/total`, so a build of the working tree benches
what the working tree holds and each commit's tree benches what that commit holds:

- (1) P holds 11111 and says `Bench: 12345`; Q, at HEAD, holds and says 12345. `tools/gate.sh P` from the checkout
  of Q: the whole suite run, then `GATE-DONE 12345`, a false green; from a checkout of P the same gate is red,
  `message says Bench: 12345, the binary benches 11111`. HEAD at P with `src/total` edited to 12345 and not
  committed: `GATE-DONE 12345`. HEAD at Q with an untracked `src/extra.cpp`, which `src/CMakeLists.txt`'s
  `file(GLOB SRCS ... *.cpp)` compiles: `GATE-DONE 12345`, nothing asked.
- (2) S holds 13579 and claims `No functional change` over Q's 12345; a planted `.ref-builds/<Q>/build/src/chesso`
  answering `id name Chesso 0f0f0f0 native` and benching 13579: `tools/gate.sh --build-parent` benched it unasked
  and printed `GATE-DONE 13579 (no functional change)`, a false green.
- (iii) V records a verdict over its log. With the checkout at a later W that edited the log's final `Elo:` from
  5.75 to 5.76, `tools/gate.sh V`: the suite run, then `the block's Elo is [5.75], the last result in
  [adocs/data/S999_sprt.log] says [5.76]`, a false red on V; at V with the same edit unstaged: the same red, the
  edit judged; at V with the log skip-worktree and absent (`git diff --quiet HEAD` clean): `not a file in this
  repository`, a false red.

**The fix, in `tools/gate.sh`, three pieces.**

- (1) By ref, after the two caches are read and before the suite, under `WHAT TREE A REF IS JUDGED ON`:
  `git diff --quiet "$ref" --` must hold, the tracked files against `<ref>`'s tree, staged and unstaged alike,
  else `GATE-FAILED: this checkout is not <ref>'s tree, ...`; and `git ls-files --others --exclude-standard --
  src/` must be empty, else `GATE-FAILED: untracked under src/, ... [<paths>]`. Refused rather than built aside:
  a build of `<ref>` elsewhere would leave the suite judging the checkout, which is the same defect. Only under
  `[[ -z "$message_file" ]]`, so `--message` runs none of it.
- (iii) By ref the log's presence is `git cat-file -t "$ref:$log_path"` = `blob` (else `the log [...] is not
  tracked in <ref>'s tree`, which keeps case 16's wording) and both reads go through `log_read`, which runs
  `grep`/`sed` with the file as their last argument in message mode -- the same argv as before -- and on `git
  cat-file blob "$ref:$log_path"` by ref. `git cat-file blob` is the plumbing form of the note's `git show`, with no
  textconv or pager to consult. One read path for both modes rather than a copy per mode, so a later change to how
  the last result is found cannot reach one mode only (the class of 2026-12-01_tools_methods-F07).
- (2) In `--build-parent`, when the cached binary exists, it is asked `uci` and reused only when its `id name`
  matches `^Chesso ([0-9a-f]+) [^ ]+$` and that sha resolves (`git rev-parse --verify`) to the parent's commit: no
  `-dirty`, no ` tune`, chesso and not another engine, any abbreviation. Anything else is `GATE-FAILED: the cached
  parent binary [...] answers 'id name <answer>', not 'Chesso <sha> <arch>', ...` with the `git worktree remove
  --force .ref-builds/<sha>` that clears it. Refused, not rebuilt: the directory is `fastchess.sh`'s cache too and
  rebuilding removes a worktree a match may be playing from. A binary the gate has just built from a fresh
  detached worktree is not asked, as before.

**The cases, red first: 38 to 41 of `tests/test_gate_script.sh`**, in a fifth scratch repository with the
`src/total` binary above. 38: HEAD and Q's sha over a clean checkout of Q green through the whole chain
(precondition); P from Q refused for the tree, nothing called; P from its own checkout red on its own bench. 39: HEAD
= P with `src/total` edited, unstaged then staged, refused, nothing called; an untracked `src/extra.cpp` refused by
name, nothing called; an untracked `docs/scratch.md` green (the precondition that the refusal is the glob's). 40: eight
cached binaries under S's false claim -- `Chesso <Q> native` and a ten-digit abbreviation of Q asked, reused with
nothing built, and red on their 12345 (precondition); P's sha, `-dirty`, ` tune`, the bare `Chesso`, no `id name`
line and `Stockfish <Q> native` each refused naming the answer, asked `uci` and never benched. 41: V at HEAD green
(precondition); V from W and V with the log edited unstaged refused for the tree, nothing called; the log
skip-worktree and absent, then assume-unchanged and edited, `git diff --quiet HEAD` clean each time (precondition),
both `GATE-DONE` on V's own log. On the unfixed gate the file read 23 failures, every one in cases 38 to 41 and
none in 1 to 37; on the fixed gate `ok`. No assertion of cases 1 to 37 changed; `tests/test_audit_gate_script.sh`
is untouched and `ok` on both.

**Mutants: 51 of 51 killed** at the hand-back, 57 of 57 after the fast check (below). `adocs/data/S350_script_mutants.py` writes S362's 35 cuts, read from S362's file, with
G13 at its new anchor -- S350 moved the line it cut, so S362's script alone stops at G13 with "appears 0 times" --
and S350's G36 to G51, the three pieces reverted part by part: the tree check gone (G36) or asked of the index
(G37), untracked sources unasked (G38) or every untracked file refused (G39); the ref's log asked of and read from
the checkout, whole (G40, G41) and one read at a time (G42, G43); the identification gone (G44), and the tune
build, a dirty build, another engine, another commit, a comparison by string, the bare name and no answer each
accepted in turn (G45 to G51). Each S350 cut fails its own row and the table, case by case, is
`adocs/data/S350_script_mutants.txt`.

**Accept (4): the ordinary path.** By construction first: every S350 line sits under `[[ -z "$message_file" ]]`,
in the `else` of an `if` on `$message_file`, or in `--build-parent`'s cached branch, except `log_read`, whose
message-mode branch runs `grep -n '^Results of ' "$log_path"` and `sed -n "${results_n},\$p" "$log_path"`, the argv
of before. Then by running both gates, each as an untracked `tools/gate_<v>.sh` copy in one scratch clone, so the
staged tree, the build directories and `repo` are the same for both, with `cmake` and `ctest` PATH shims that log
their argv, inside a private PID namespace, `CLANG_FORMAT_MAJOR=22`:

- **`5c695bf`, one real commit** (S368's "Tighten the packed-sum overflow proofs", `No functional change` over
  `src/`): a clone at its parent, `git cherry-pick -n 5c695bf`, its own message, the real suites in both builds
  (75 tests each). Old and new: exit 0, `GATE-DONE 4586026 (no functional change)`, 468 s and 465 s; the four
  `cmake`/`ctest` calls byte-identical; the output's 429 lines differ raw in two things only, the order and
  percentages of make's `[ nn%] Built target <t>` lines under `-j8` and ctest's timing column. The unfixed gate run
  a second time is the control: old against old differs raw in 376 lines of the same two kinds, old against new in
  354. With the build lines taken out, stripped of their percentage and sorted per build (106 each), and the
  timings masked, the three outputs are byte-identical, as are the three exit statuses and call logs.
- **S126's prepared landing, the message with a DEC-220 block**: a clone of `b9ed9df`, `S126_landing.diff`,
  `S126_option_a3.diff`, `S126_flat_scope.diff` applied in that order with `git apply --3way --index` (sha256s as
  their sidecars give), `S126_commit_msg_a3.txt` byte-copied, its four placeholders in it. The suite stubbed (the
  shims log and exit 0) with `build/` really built beforehand, so the size and cache checks, the format check, the
  bench, the block against `adocs/data/S126_sprt.log` with its working-tree token and the signature are the real
  ones. Old and new: exit 0, both print `SPRT block checked: cand 162777c+7e7549ac4688 vs ref 162777c against
  adocs/data/S126_sprt.log, diff adocs/data/S126_candidate.diff` and `GATE-DONE 4299093`, the whole output
  byte-identical raw, the calls byte-identical. Two builds and two suites per script were not run for this one:
  the message checks run after the suite, whose part of the comparison is the first bullet's.

**On the real engine, the three pieces** (that clone, the staged tree committed there as C, its bench 4299093, the
suite stubbed as above): `tools/gate.sh 5c695bf` from C's checkout, the unfixed gate `'No functional change' but the
binary benches 4299093 against the parent's 4586026` (a false red on a correct commit), the fixed gate refused for
the tree, the suite not called; C at HEAD, clean, the real submodule present: both `SPRT block checked ...` and
`GATE-DONE 4299093`. Under D, a comment on C with `No functional change`, `--build-parent` over
`.ref-builds/<C>`: C's own build (`id name Chesso 5ac4d6e native`) reused by both, `GATE-DONE 4299093`; the
staged tree's build (`Chesso b9ed9df-dirty native`, also 4299093) benched by the unfixed gate, `GATE-DONE`, and
refused naming it by the fixed one; the worktree's tune build (`Chesso b9ed9df-dirty native tune`, 4586026) a
false red on the unfixed gate and refused naming it on the fixed one. A first D appended its comment to the file's
unterminated last line and failed the format check in both gates; it was reset away in the scratch clone and
re-made.

**Proofs.**

- `bash tests/test_gate_script.sh tools/gate.sh`: `ok`; on the unfixed gate 23 failures, all in cases 38 to 41.
  `bash tests/test_audit_gate_script.sh`: `ok` on both gates, the file untouched.
- **The TESTS rule's gate**, verbatim, 20:59 to 21:09, `build` and `build-tune` configured as `DEV_MANUAL.md` says,
  `CLANG_FORMAT_MAJOR=22`, detached and inside `unshare --user --map-current-user --pid --fork --mount-proc`: 78 of
  78 passed in each build, none skipped or not run, `./clang-format.sh --check` silent, exit 0.
  `test_gate_script` 10.30 s and 27.88 s, `test_audit_gate_script` 1.99 s and 2.62 s.
- By hand, three interleaved readings each at load 2.4: `test_gate_script` 11.3 to 15.6 s with cases 38 to 41 and
  10.8 to 13.2 s without (`git show b9ed9df:tests/test_gate_script.sh` over the fixed gate); their cost is inside the
  spread. The 27.88 s reading inside the gate is the largest seen, against a 60 s limit.
- `git diff b9ed9df --` over `src/`, `tools/gate_extra.sh`, `tests/test_audit_gate_script.sh` and `adocs/audit/`:
  empty.
- `DEV_MANUAL.md`'s last edit (its timing sentence, from the gate run above) and this file's record came after the
  gate: the tests that read them, `test_plan_touches`, `test_plan_params`, `test_plan_gate`, `test_plan_citations`
  and `test_plan_citation_freshness`, with `test_gate_script` and `test_audit_gate_script`, were re-run in both
  builds on the closed tree, and `tools/plan_prose_check.py` in its five modes, the file-taking ones on this file,
  and `tests/test_plan_citations.py`, all green (S350_checks.txt, section 8).

**Documents.** `DEV_MANUAL.md`'s gate section: the usage block (`<ref>`: from a checkout of it), the order line,
a paragraph on what ref mode refuses and why, with the recipe for checking an older commit from a worktree of it,
the log read from the ref's tree, a paragraph on `--build-parent`'s identification, the DEC-140 and DEC-220
paragraphs' sentences on the parent and the log, the case list, and the mutant procedure moved to S350's script.
`tools/gate.sh`'s header usage lines; `tests/CMakeLists.txt`'s comment on `test_gate_script`; two rows in
`adocs/data/README.md` for `S350_script_mutants.py` and `.txt`, outside `touches:` as evidence files. `MANUAL.md` checked:
the UCI surface is untouched, no change. No `src/` change, and `tools/gate_extra.sh` untouched.

**Choices the coordinator may overturn.** Refusal over a build aside for (1), and over a rebuild for (2), both said
above. The tree test follows message mode's convention, tracked files as `git diff` reads them, plus untracked
files under `src/` only; `fastchess.sh`'s `git add -A` scratch-index tree would also refuse an untracked file
anywhere, and in every sandbox of `tests/test_gate_script.sh` `tools/gate.sh` and its stubs are untracked, so that
form would have moved the fixtures of most cases and case 16's untracked-log expectation. A build from before S212
cached under `.ref-builds/` cannot be identified and is refused, where `fastchess.sh` plays such a reference with a
note: clearing the cache lets the gate build it.

**Found, outside the step, and filed as S400.** Message mode's tree test is `git diff --quiet`, which does not see an
untracked `src/*.cpp` the glob compiles into the binary it benches: the hole (1)'s untracked check closes by ref,
open in `--message` (left alone here, accept (4)). Both modes trust git's index flags: a skip-worktree or
assume-unchanged edit under `src/` reaches the build unseen. Neither reachable in play, on the UCI surface or in a
reported score: filler under DEC-171. With what the fast check added -- an ignored source under `src/`, a binary that
hangs the gate, a non-canonical log path judged otherwise by ref than by `--message` -- they are
`adocs/plan_todo/S400_gate_judges_the_tree_a_commit_holds.md`, each point marked observed or read.

## After the fast check, 2026-12-05

The fast check found the change fit to commit, and four of its reviewer's mutants surviving cases 38 to 41, named
in its message by what they cut. They are written here as six, two readings each of "the log's presence asked of
the index" (stage 0, G53; a pathspec, G54) and of "the sha compared on four characters" (the resolved commit, G55;
the string, G57), beside G52 and G56. Each was observed surviving the test file as handed back first
(`tests/test_gate_script.sh` at sha256 `21c13631...`, and the audit test), then killed by a new case; all six are
G52 to G57 of `adocs/data/S350_script_mutants.py`.

- **The index was never told from the ref for the block's log.** In every case the index equalled the ref, so the
  log read from the index (`git cat-file blob ":$log_path"`, G52) and its presence asked of the index's stage 0
  (G53) or as a pathspec (`git ls-files --error-unmatch`, G54) all passed. Reachable despite the refusal, since `git
  diff <ref>` compares the ref with the working tree: **case 42**, at V, (staged) an edit of the log added to the
  index and the file put back to V's blob, and (conflicted) a cherry-pick from a side branch that conflicts on the
  log, leaving it unmerged with no stage 0, the file put back to V's blob; each time `git diff --quiet HEAD --`
  clean and the index holding no V's log at stage 0 (the precondition), and the gate `GATE-DONE` on V's own log.
  G52 dies on both rows, G53 on the conflicted one. (directory) a block naming a tracked directory under
  `adocs/data/`, which a pathspec matches in the index (the precondition), refused by ref as a log the tree does
  not hold, where G54 passes the presence check and fails later on another message. State B, the log removed from
  the index with the file kept, is refused by the tree check (`git diff --quiet <ref>` exits 1), so a presence
  check on stage 0 is told from the ref only by a conflict.
- **No cached binary named another commit sharing the parent's prefix.** The commit an `id name` names compared
  with the parent on four digits (G55), and its sha taken for the parent's when seven (G56) or four (G57) digits
  agree, survived. **Case 43**: P6 and X7 made deterministic, `git commit-tree` over fixed trees, identities and
  dates, their message nonces found by `adocs/data/S350_prefix_pair.py`, a birthday search (0.14 s), so their shas
  share seven digits, `72a23fa`; the nonces are goldens at their site and in DEV_MANUAL.md's table, and the case
  asserts the property itself (different, alike in seven digits, those seven ambiguous to git). S6 on P6 claims `No
  functional change`. A cache naming P6 in full is reused, red on its 12345 (the precondition); one naming X7 in
  full, a real commit, kills G55, G56 and G57; one naming the ambiguous seven digits kills G56 and G57. The form
  the coordinator offered for seven digits, an `id name` string that resolves to nothing, was not needed: both rows are
  real objects. G56 and G57 were first written outside the `=~` match, where `BASH_REMATCH` holds an earlier
  match's groups and case 40 killed them for that reason; moved inside it, where `BASH_REMATCH` is the id's, they
  survived cases 38 to 41.
- **Left surviving, near-equivalent:** the untracked check narrowed to `-- 'src/*.cpp'`, and `--exclude-standard`
  dropped from it, both observed passing both tests. The first differs only on an untracked file under `src/` that
  is not a `.cpp`, which the glob does not compile; the second only on an ignored file under `src/`, S400's point
  (b). What that check covers is S400's to settle, so no case pins either now; `S350_script_mutants.txt` names
  them in its header and they are not in the set.
- **Tallies.** 57 of 57 mutants killed, each S350 cut by its own row. The gate before S350 reads 27 failures over
  the new test file, all in cases 38 to 43 (42's staged and conflicted rows pass there: that gate reads the
  working tree, which they make V's). Under `ctest`, three interleaved readings each at load 2 to 4,
  `test_gate_script` 13.2 to 15.0 s with cases 42 and 43 and 10.3 to 14.3 s without, against the 60 s limit.
- **Documents.** `DEV_MANUAL.md`'s gate section (cases 38 to 43, the 57, the `ctest` readings) and a goldens-table
  row for the two nonces; `adocs/data/README.md`'s rows for the mutant files, moved to 57, and a row for
  `S350_prefix_pair.py`; the test file's header list; S400's step file. The commit message draft now says what this
  record says of accept (4) on `5c695bf`.
