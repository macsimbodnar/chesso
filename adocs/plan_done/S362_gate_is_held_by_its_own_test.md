id:         S362
goal:       `tools/gate.sh`'s own test fails when the gate stops doing its job, and the gate asks what it is building and what its result block says
accepts:    (1) `tests/test_audit_gate_script.sh` is registered and green, each case seen red at `e6037c2` first; `tests/test_gate_script.sh` gains cases that fail on a gate whose suite is removed: `ctest` red in each build directory in turn, `cmake --build` red, `clang-format.sh` red, each ending `GATE-FAILED` before a signature is read, and a recording stub that proves both directories were built and tested (F03: today the test prints `ok` on a gate with the TESTS rule's whole command deleted); the mutant "lines 158 to 163 removed" is killed and recorded; (2) the 20 MB rule reads `git diff --cached --no-renames`, so a file that enters by rename and grows is refused in `--message` mode as it is by ref (F07); (3) DEC-220's block is compared field by field with the named log's last `Results of` block and its `completed -` line: Elo and nElo with their intervals, LLR and its bounds, the verdict, N, W, L, D and the pentanomial; a flipped sign or verdict is refused; the 47 blocks already in `git log` still pass, shown by a script (F08); (4) before the suite the gate reads both caches and refuses unless `build` is Release with `CHESSO_TUNE` off and `build-tune` Release with it on, and its `ctest` calls carry `--no-tests=error`; the TESTS rule's command in `AGENTS.md` is quoted verbatim there, so that wording change is handed to the coordinator, not made (F10); (5) `tools/gate_extra.sh`'s comment on its six Debug binaries says what is true at this tree, and the Debug wall time of each of the six other registered binaries that drive `make_move` is measured and recorded, so the owner can be asked in DEC-265's form whether DEC-167 (2)'s list widens; the list itself is not changed (F11); (6) `DEV_MANUAL.md`'s gate section follows; both gated builds green
touches:    tools/gate.sh, tools/gate_extra.sh, tests/test_gate_script.sh, tests/test_audit_gate_script.sh, tests/CMakeLists.txt, DEV_MANUAL.md
excludes:   `tools/gate.sh <ref>`'s bench, which is S350's and lands after this step; the stamp rule, which is S359's and lands after S350; widening DEC-167 (2)'s list; any change to what DEC-140 or DEC-220 ask of a commit message
decisions:  DEC-140, DEC-220, DEC-235, DEC-167, DEC-118, DEC-171, DEC-265
closes:     2026-12-01_tools_methods-F03, 2026-12-01_tools_methods-F07, 2026-12-01_tools_methods-F08, 2026-12-01_tools_methods-F10, 2026-12-01_tools_methods-F11
blocks:
paused_by:
author:     coordinator (Claude Opus 5.5); implementer: one Opus 5.5 subagent
done:       2026-12-01 -- (1) `tests/test_audit_gate_script.sh` registered in the fast label and green, cases 2 and 4 red at `e6037c2`, case 1 red on that gate with its suite deleted, case 3 under mutant G27; `tests/test_gate_script.sh` cases 25 to 28 (recording stubs, each command of the chain red in turn, an empty label, the caches) red on that gate and on its no-suite cut, which the old test passed; the cut recorded as G01 of 35 script mutants of `tools/gate.sh`, 35 of 35 killed, three of them the fast check's survivors (`adocs/data/S362_script_mutants.*`; outside `tools/mutants/`, which refuses a file outside `src/`); (2) `--no-renames` in both modes, case 29 refuses a file renamed and grown past the line in `--message` mode and by ref, red at `e6037c2`; after the fast check the loop also sizes a type change (case 37) and skips a submodule pointer, on which it died `exited 128` (case 36), both red first; (3) the block held to its log's last result field by field, the `{e0, e1}` pair included since the fast check, the shas and the verdict read only from that result (cases 30 to 35, each red first on the gate or the cut it kills), and the 47 blocks in `git log` pass with 141 of 141 controls refused (`adocs/data/S362_block_replay.*`); (4) both caches read before the suite -- build type, CHESSO_TUNE (an empty or IGNORE value refused) and, since the fast check, the source directory -- and `--no-tests=error` on both `ctest` calls, case 28; the TESTS rule's wording in `AGENTS.md` and its `DEV_MANUAL.md` copy handed to the coordinator, unchanged here; (5) the comment says what is true: eight more fast binaries, two datagen script tests and `test_perft` make moves, not the audit's six; their Debug times measured as single readings under load (`adocs/data/S362_debug_times.txt`) and the owner's question written in DEC-265's form above, the list unchanged; (6) `DEV_MANUAL.md`'s gate section and stage table follow; `MANUAL.md` checked, no change; before the fast check both fast labels 64 of 64 inside the gate's own run on the staged tree, `GATE-DONE 4707943`; after it the stubbed script tests and the plan checks only, the fit holding the cores, and the gate is the coordinator's to run. The ref-mode log reading goes to S350. No `src/` change. Implemented by an Opus 5.5 subagent.

## Why

`2026-12-01_tools_methods-F03` (medium), `-F07`, `-F08`, `-F10`, `-F11` (low). Every commit is called green on
this script's word, and its test does not notice the suite being deleted from it. S350 and S359 both edit the
script next, so this step goes first: a change to a guard is only as safe as the test that would catch its
breaking.

## 2026-12-01: the gate's test, its two reads before the suite, and its block against its log (Opus 5.5 subagent, briefed by the coordinator)

Worked in the worktree `/home/max/ws/chesso-s362` at `ba8ad2a`. `tools/gate.sh` is byte-identical at `e6037c2`
and `ba8ad2a`, so "red at `e6037c2`" below is red on that file, saved as `.tuning/coord/S362/gate_e6037c2.sh`
in the main tree; the audit's mutant is `sed '158,163d'` of it. `tests/doctest` was initialised from the main
tree's local clone (`git -c protocol.file.allow=always submodule update --init --reference ...`), no network.
`adocs/data/` joins `touches:` for the five files below and their README rows.

### (1) F03: the test fails when the gate stops running the suite

Red first. `tests/test_gate_script.sh` as it stood printed `ok` on the gate and on the gate with lines 158 to
163 deleted, the audit's run reproduced. The audit's test, `tests/test_audit_gate_script.sh`, at `e6037c2`:
cases 2 (F07) and 4 (F08) red, case 1 green; on the gate with its suite deleted, case 1 red too
(`GATE-FAILED` never printed, `GATE-DONE 12345`). Case 3 is the precondition of case 4 and was seen red only
under a mutant, G27 below, which reads an H0 log as no verdict.

The stubs now record every call in `calls.log` and each can be turned red by a file under `$tmp/red`. Cases
25 to 28, run against `e6037c2`'s gate before they were run against the changed one: 25 (the whole chain in order,
then the bench) red there for lacking `--no-tests=error`; 26 (`cmake --build` red in `build`, `ctest` red in
`build`, the same two in `build-tune`, `clang-format.sh` red, each in turn: the suite's `GATE-FAILED` as the
last line and no `chesso bench` call) green there for the three commands it already ran unflagged and red for
the two `ctest` tokens; 27 (a label selecting nothing, over a stub shown to exit 0 without the flag) and 28
(the caches) red. On the gate with its suite deleted every one of 25 to 28 is red: 65 failure lines against 47
on `e6037c2`'s gate (`.tuning/coord/S362/test_gate_new_on_*.txt`). The audit test is registered in the fast
label beside `test_gate_script`; its sandbox gained the two cache files and a `build-tune` line in its
`.gitignore`, because the gate now refuses a tree without them -- fixtures, no assertion changed.

**The mutant is recorded as a script mutant, `adocs/data/S362_script_mutants.py`, not in `tools/mutants/`.**
`tools/mutation_check.py` refuses any mutant whose file is outside `src/` and judges one by the C++ fast suite
and the bench, neither of which reads `gate.sh`; S197's and S298's script mutants of `gate_extra.sh` are the
form the tree already uses for a shell script. G01 is the audit's cut, anchored on the six lines' text since
S362 moved them; G02 to G27 cut every other thing this step added or relies on. **27 of 27 killed**, each by
the case its entry names (`adocs/data/S362_script_mutants.txt`).

### (2) F07: one reading of what a commit adds

`--no-renames` on both the `git diff --cached` and the `git diff-tree` call. Case 29 builds its own scratch
repository: a 15000000-byte tracked file, `git mv`'d and grown to 21500000 bytes, shown to be a rename to a
plain `git diff --cached`, refused in `--message` mode and again by ref once committed, nothing called before
the refusal. Red at `e6037c2` (`--message` passed); the audit's case 2 the same. The comment's "a pure rename
moves no bytes in" was already false by ref and is gone; no tracked file is over the line (the largest is
18860862 bytes), so a pure rename refuses nothing today.

### (3) F08: every number of the block against the log's last result

The gate reads the log from its last `Results of` line to its end. That line must carry the block's two shas
(before S362, any `Results of` line in the log could); then Elo, its error, nElo, its error, the LLR and both
bounds, N, W, L, D and the pentanomial are compared with that block, and the verdict with its
`completed - H0|H1 was accepted` line, `none` without one. Numbers compare in one spelling (no `+`, no
trailing zeros, `-0` as `0`). Each refusal names the field and both values. Not compared, being outside the
accepts' list: the `SPRT |` line's control, hash, book and bounds pair, and `Wall |`. The regexes are held in
variables with bracket expressions, for bash 3.2.

Cases 30 to 33 over a fixture log shaped as fastchess writes one, a progress block above the final one: the
block passes (30); 14 turns over 13 fields each refused by name, the verdict both to H0 and to `none` (31); a
block copied from the progress block refused, and the final block spelt `+5.75`, `4.370` passes (32); over a
log with no `completed -` line `none` passes and H1 is refused (33). All red at `e6037c2`. The fixture logs of
cases 11 and 21 to 24 gained the final block's other lines and the `completed -` line, which their blocks had
claimed and the old fixture did not carry.

**The 47 blocks in `git log` all pass.** `adocs/data/S362_block_replay.py` runs each commit's message through
the gate in `--message` mode in a scratch repository holding its log -- and for the working-tree candidates
the diff -- byte for byte from that commit's own tree, the suite stubbed and the stub bench printing the
message's own `Bench:`. 47 of 47 pass; and two controls each, the verdict turned and the Elo raised by 0.01,
94 of 94 refused naming the field (`adocs/data/S362_block_replay.txt`). Four are `none` verdicts over logs
with no `completed -` line.

### (4) F10: what the gate builds

Before the suite `cache_or_fail` reads `build/CMakeCache.txt` and `build-tune/CMakeCache.txt`: Release, and
`CHESSO_TUNE` off and on respectively, read as CMake reads a boolean; a missing cache, another type or the
wrong setting is refused naming the directory, with nothing called. Both `ctest` calls carry
`--no-tests=error`. Case 28: six rows (`build` Debug, RelWithDebInfo, tune on; `build-tune` tune off,
Debug, no cache) refused, and a seventh, `build-tune` with `CHESSO_TUNE=1`, green. The TESTS rule in
`AGENTS.md` and its copy in `DEV_MANUAL.md` ("Test"), which `test_plan_gate` holds byte-equal, are unchanged
here: the wording change for both is in the report to the coordinator.

### (5) F11: the Debug list's comment, and what the others cost

The comment above `stage_debug()` said the six "are the ones that drive make_move and unmake_move; the tuner,
script, audit and surface tests make no moves". At this tree, by grep of each registered test's source for
`make_move`, `unmake_move`, `play_move`, the search entry points and `go`/`bench` over UCI: **eight** more
registered fast-label C++ binaries make moves or search, not the audit's six -- `test_datagen` (via
`play_move` and `terminal_result()`) and `test_uci_surface` (`bench`, `go`) are the two it did not list --
and so do two script tests through `tools/datagen` (`test_datagen_exit`, `test_datagen_repetition`) and the
slow label's `test_perft`. The comment now says that and that the list is DEC-167 (2)'s; the list is
unchanged. `DEV_MANUAL.md`'s stage table row says the same.

**Their Debug cost, single readings under load** (`adocs/data/S362_debug_times.txt`): one ctest run each in a
Debug build of this tree, while a tuner fit held about 830 % of the 12 threads (load 7.55 to 13.88), so upper
sizes, not benchmarks. `test_leaf_walk` 297.08 s, `test_uci_surface` 59.79, `test_invariants` 18.39,
`test_audit_go_infinite` 2.78, `test_audit_fen_semantics` 0.08, `test_datagen` 0.07, `test_en_passant_key` 0.07,
`test_audit_datagen_mate_on_hundredth` 0.06: the eight 378.32 s, the seven without `test_leaf_walk` 81.24 s.
The two datagen script tests 2.87 and 3.72 s. All passed. `test_perft` was not measured.

**The question for the owner, DEC-265's form: does DEC-167 (2)'s Debug list widen?**

*Why it is needed.* Stage 3 of `tools/gate_extra.sh` is the only place `src/`'s 230 runtime `assert(` lines
run, and it runs the six binaries DEC-167 (2) names. Its comment gave as the reason that they were the ones
that make moves; at this tree eight more registered fast binaries and two script tests make moves or search,
and a test added later lands in Release only, where every assert is dead, with nothing to say so. Which list
is worth its minutes is a cost the owner fixed once, and nothing measured here says whether the others reach
an assert the six do not -- that needs a coverage run.

*The options*, costs in the readings above, added to stage 3's 364 s once a week (the stage already builds
every target in `build-debug`, so no compile is added):

- **A. Keep the six** (the comment is already corrected). Costs nothing. Risks: a move-making test added later,
  like the eight, never runs with its asserts on. Unmeasured: whether the eight reach an assert the six miss.
- **B. Add all eight and the two datagen script tests.** About +385 s a week, stage 3 roughly doubled to about
  12.5 min. Risks: `test_leaf_walk` is 297 s of it, half the 600 s Debug per-test limit under tonight's load; a
  heavier night makes it a red stage that is the clock, the DEC-052 class. Unmeasured: the coverage it buys.
- **C. Add the seven cheap ones and the two script tests, and keep `test_leaf_walk` out on cost** as the three
  mate binaries are. About +88 s a week. Buys `test_invariants`' 2.1 million `make_move` calls and
  `test_uci_surface`'s `bench` and `go` searches with the asserts on. Risk: as A for `test_leaf_walk` and for
  any later test. Unmeasured: as B.
- **D. Select by exclusion** (every fast-label binary but the mate three), the audit's other form. Not priced:
  it would also take the tuner and evaluation binaries, which make no moves and whose Debug time was not
  measured -- the `test_tuner_gradient_plants_*` cases already time out at the 60 s Release limit under
  load.

Whichever list, it can live in `tests/CMakeLists.txt` as a ctest label set where each test is registered, so a
new move-making test opts in beside its own registration instead of in a regex in `gate_extra.sh`.

*Recommendation: C, with the label.* It covers the binary that walks two million moves through both
invariants and the one that drives the engine as a GUI does, about a minute and a half a week in all; it leaves
out the one test whose cost is a timeout risk, for the same reason the mate binaries are out; and the label
makes the next such test a choice made where it is written. If the owner wants `test_leaf_walk` too, measure
it on a quiet machine first: tonight's 297 s is an upper size.

### (6) Documents and the gate

`DEV_MANUAL.md`'s gate section: the order of what the gate does, the two reads before the suite, the flag,
the block's field comparison and the replay, the gate's own tests and the mutant loop; the stage-3 row.
`MANUAL.md` checked: it documents the UCI surface, which this step does not touch; no change. `specs.md`
describes the gate as running the TESTS chain and checking the signature, both still true; its INV-6 row's
"`test_gate_script` over its nine decisions" was already stale before this step (24 cases) and is the
coordinator's. No `src/` file is touched.

### The suite and the gate

The TESTS rule's command in this worktree, `CLANG_FORMAT_MAJOR=22`, builds at `-j6` under `nice`, first under a
tuner fit (one-minute load 12.3 at the start, 7.5 at the end, 12 threads): `build` 63 of 64,
`test_tuner_gradient_plants_threats` timed out at 60.07 s; `build-tune` 62 of 64, `test_tuner_gradient_plants_pawns` and `_threats` timed out at 60.07 s;
format clean. Rerun once when the fit had ended (load 6.3 falling): `threats` 22.35 s in `build`, `pawns` 15.47
and `threats` 22.55 in `build-tune`, all passed. No test or limit changed. Then the gate itself over the
staged tree, `tools/gate.sh --message` with the proposed commit message (load 5.1 at start): both fast labels
**64 of 64**, the format check clean, `GATE-DONE 4707943 (no src/ change, no signature owed)` -- the bench
total the brief names, no `src/` file touched (`.tuning/coord/S362/gate_run*.log`). `test_gate_script` 6.85 s
and `test_audit_gate_script` 2.03 s there. The same run over the staged tree with this record and its stamp in it, the only
other change a sentence of `DEV_MANUAL.md`, began at load 3.0 and met a second tuner fit started a minute later
(load 13.6 at its end): `test_tuner_gradient_plants_threats` timed out at 60.10 s in `build`, every other test of
the label passed, and the gate stopped on it as it should, `GATE-FAILED: TESTS rule command failed` with no bench
read. On the final text the five `test_plan_*` checks and the three gate-script tests passed again by hand;
the gate's rerun on the final tree waits for a quiet machine and is handed to the coordinator. No Debug self-play and no `gate_extra.sh` run: no `make_move`,
generator or search change, and `gate_extra.sh`'s diff is a comment.

Out of scope, seen: in ref mode the gate reads the named log from the working tree, not from the ref's tree
(`[[ -f "$log_path" ]]`, `grep ... "$log_path"`), so `tools/gate.sh <old ref>` holds an old block to today's
file; harmless while logs are never edited, and handed to S350 by the coordinator, which fixes ref mode's
bench the same way. The INV-6 row's "nine decisions" in `specs.md` is stale.

## 2026-12-01: the fast check's five items (Opus 5.5 subagent, briefed by the coordinator)

The coordinator's fast check found no high or medium problem and planted nine more mutants; three survived.
Each item below got its case first, seen red on the gate as it stood after the first round (saved as
`.tuning/coord/S362/gate_s362_v1.sh`) or on the surviving cut applied to it, and then the fix. Stubbed script
tests only: a tuning fit held the cores, and the coordinator runs the gate.

1. **The last result's shas.** Case 35: a log whose progress block names `cand-0f0f0f0 vs ref-e0e0e0e` and
   whose final block names the run's shas. A block naming the final shas passes (the precondition); one naming
   the progress shas over the final block's numbers is refused, naming both pairs. Red under the surviving cut,
   the shas looked for anywhere in the log (now G28): `FAIL: 35: a block naming the progress block's shas was
   not refused naming both pairs`.
2. **The verdict below the last result, and an unreadable CHESSO_TUNE.** Case 34: a log with its only
   `completed - H1` line above the last `Results of` line: `none` passes, H1 is refused. Red under the cut that
   searched the whole log (G29), both assertions. Case 28 gained `build-tune` rows with an empty CHESSO_TUNE
   and with `IGNORE`, refused; red under the cut that read them as on (G30), three FAIL lines a row. All three
   cuts printed `ok` under both tests as they stood.
3. **The `{e0, e1}` pair.** Compared with the `[e0, e1]` of the last result's `LLR:` line, fields `elo0` and
   `elo1`; case 31 gained a row for each, red on the first-round gate. `adocs/data/S362_block_replay.py` gained a
   third control, `e1` raised by 1: **47 of 47 blocks pass, 141 of 141 controls refused**.
4. **A submodule pointer and a type change.** The size loop reads `--diff-filter=AMT` and skips mode 160000.
   Case 36, in a scratch repository: a gitlink staged and then committed passes `--message` and by ref; red on
   the first-round gate, `fatal: git cat-file: could not get object info` and `GATE-FAILED: exited 128` in both
   modes. Case 37: a tracked symlink replaced by a 21000000-byte file, shown to be a `T`, refused in both
   modes; red on the first-round gate, which passed it in both. The type change was the same one-line change,
   so it is sized rather than reported.
5. **The cache's source directory.** `CMAKE_HOME_DIRECTORY` must be this repository, compared after
   `pwd -P` on both sides. Case 28 gained `other` (repo2's path) and `gone` (a path that does not exist),
   refused naming the directory and the path, and `link` (this repository through a symlink), green; the first
   two red on the first-round gate. `set_cache` writes the line for every sandbox repository; the audit test's
   sandbox and the replay's write it too -- fixtures, no assertion changed.

`write_log` gained the `earlycompleted` and `othershas` shapes. `adocs/data/S362_script_mutants.py` gained
G28 to G30, the three survivors, and G31 to G35 for what this round added; G12's anchor follows the filter to
`AMT`. **35 of 35 killed**, G28 by case 35, G29 by 34, G30 by 28, G31 and G32 by 31, G33 by 36, G34 by 37, G35
by 28 (`adocs/data/S362_script_mutants.txt`). The ref-mode log reading goes to S350, as noted above. `test_gate_script` 17.0 s and `test_audit_gate_script` 3.2 s by hand under the fit's load (12 on 12
threads), both `ok`, with `test_gate_extra_script` `ok` and the five `test_plan_*` checks green. The real suite
and the gate were not run in this round: the coordinator runs the gate on the quiet machine.
