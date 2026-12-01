id:         S349
goal:       `rating.sh` refuses to rate a binary that is not the commit it reports, as `fastchess.sh` has since S212
accepts:    (1) before any game `rating.sh` asks its snapshot of the candidate for `id name`, parses the sha as `fastchess.sh`'s `check_identity` does, and refuses, naming both, when it disagrees with `HEAD` or reads `-dirty` against a clean tree; the refusal is seen first on a planted stale binary and on a planted dirty one; (2) the dirty test is `fastchess.sh`'s form (S256), so a tree whose edits are all staged is dirty; (3) the banner's `candidate` line is what the binary answered, and the report and the PGN carry it: the engine's name in the PGN is no longer the literal `chesso` if the name can carry the sha without breaking `tools/ccrl_rating.py`'s and the report's readers, and if it cannot the step says why and where the sha is recorded instead; (4) `tests/test_rating_script.sh`'s case "the banner asks git for the candidate's commit" is replaced by cases for the refusals and the banner, the old behaviour's removal stated, not silently dropped (TESTS: deleting a case is recorded); (5) nothing about how games are played moves -- pairings, control, adjudication, book, concurrency -- shown by a diff of the fastchess command line before and after, so DEC-143 owes no A/A; (6) `DEV_MANUAL.md`'s rating section says what is refused; both gated builds green
touches:    rating.sh, tests/test_rating_script.sh, DEV_MANUAL.md
excludes:   building the candidate inside `rating.sh` (a decision of its own); any change to the anchors, the manifest or the solver
decisions:  DEC-020, DEC-068, DEC-143, DEC-171, DEC-366
closes:     2026-12-01_adversarial-F02
blocks:     S267
paused_by:
author:     Opus 5.5 subagent, briefed by the coordinator, 2026-12-01
done:       2026-12-01 -- accepts (1)-(6) hold; seen first on d10092f: 7214ce5 and d10092f-dirty builds played as candidate d10092f / name=chesso. rating.sh asks its snapshot for id name before any game (check_identity's parse) and refuses another engine, a bare Chesso, a stamp under 7 characters, a sha other than HEAD's, the tune build in a rated run (DEC-118), and a -dirty that disagrees with git diff --quiet HEAD, the stamp's own test, either way; the git add -A reading (S256) serves the banner and candidate.diff (DEC-254, blob on the banner) only; PGN name chesso-<sha>[-dirty][-tune]. Accept (2) deviates as the fast check directed: a staged tree is dirty under both tests, the refusal keys on the stamp's. fastchess argv differs in name= alone, both modes, so DEC-143 owes no A/A. Name readers identical on S240r2. Test cases 8-18 replace the "banner asks git" setup, red first (46 checks on d10092f, 24 on the first version). Fast check: one medium and three lows, all fixed before the commit. Fast suite 61/61 in both builds, clang-format, gate_extra prose+citations, gate.sh GATE-DONE; no src/ change, no Bench; DEV_MANUAL.md updated, MANUAL.md checked, specs.md's identity paragraph follows.

## Why

`adocs/audit/2026-12-01_adversarial.md`, F02, from the script's text. `rating.sh` plays whatever `build/src/chesso` is and prints git's `HEAD`
as the candidate: a build directory that lags the checkout is rated under the wrong commit, and nothing in the
report or the PGN can show it. S212 closed this class for `fastchess.sh` only (`2026-09-10_adversarial-F05`'s
closure was partial); DEC-020's +301 Elo is what the class costs when it fires. `rating.sh` produces the figure
the 3000 claim is read from, and DEC-366 reads it next: this step lands before S267's gauntlet plays. A defect
able to move a reported figure is not filler (DEC-171): it is fixed first.

## 2026-12-01: implemented, for the coordinator's stamp

Evidence for every line below is under `.tuning/coord/S349/evidence/` (gitignored). No game was played: every run
of `rating.sh` here had a stub `fastchess` first on `PATH` that writes its argument vector, asks the first `cmd=` for
`id name`, and plays nothing, and a stub `ordo`; the opponents were three stub engines from a scratch manifest.

### The defect, observed on the unchanged script first (verified)

`rating.sh` at `d10092f`, run from a worktree at `d10092f`, `--bracket`, with a binary planted at `build/src/chesso`:

| planted binary | tree | banner | the binary fastchess was handed answers |
|---|---|---|---|
| `.ref-builds/7214ce5`'s build, a stale one | clean | `candidate   d10092f` | `Chesso 7214ce5 native` |
| a `d10092f-dirty` build | clean | `candidate   d10092f` | `Chesso d10092f-dirty native` |
| a `d10092f-dirty` build | one edit, staged | `candidate   d10092f` | `Chesso d10092f-dirty native` |

All three were accepted and handed to fastchess as `name=chesso`. In the third, `git diff --quiet` read the tree as
clean, so the banner had no `+ uncommitted changes` while the build answered `-dirty`. The dirty build was made by
a temporary edit to a tracked file and a rebuild, both reverted. Each run then died after fastchess on the missing
PGN, as `tests/test_rating_script.sh` case 4 does.

### What changed

**`rating.sh`.** After the snapshot, before the load check and before any game:

1. **`HEAD`.** It reads `HEAD`'s short sha.
2. **The stamp's own dirty test.** It runs `git diff --quiet HEAD`, the command `cmake/build_info.cmake` stamps `-dirty`
   by. Exit 0 is clean, 1 is dirty, anything else is refused as unknown.
3. **The `git add -A` reading.** This is `fastchess.sh`'s S256 test: `git add -A` into a scratch copy of the index,
   `write-tree`, compared with `HEAD^{tree}`. Every step refuses on failure, and the trap removes the scratch index.
4. **The probe.** It asks the snapshot for `id name` with the same `identify` the opponents get, and parses it as
   `fastchess.sh` `check_identity` does.

It refuses with one `RATING-RUN-FAILED` line, before fastchess runs:

- no `id name` within 5 s: `the candidate <path> printed no 'id name' line within 5s of 'uci'`
- not `Chesso`: `the candidate <path> says 'id name <answer>', which is not this engine`
- a bare `Chesso`: `the candidate says 'id name Chesso', with no build stamp: it predates S212, so it is not HEAD <sha>; ...`
- a tune build in a rated run: `the candidate says 'id name Chesso <sha> <arch> tune': the tune build, whose search parameters are UCI options (DEC-118), is never rated; rebuild build/ with -DCHESSO_TUNE=OFF and run again`
- a stamp under 7 characters: `the candidate's stamp '<s>' is under 7 characters, too short to name a commit; ...`
- another sha: `the candidate says it was built from '<sha>', but HEAD is '<sha>' -- <path> is not the commit this run would report; ...`
- `-dirty` where `git diff --quiet HEAD` finds nothing: `the candidate says '<sha>-dirty', but 'git diff HEAD', the test its stamp is made by, finds nothing uncommitted, so it was built from edits no longer on disk; ...`
- clean where it finds something: `the candidate says '<sha>', but 'git diff HEAD', the test its stamp is made by, finds uncommitted changes it was built without; rebuild it -- 'cmake --build build' -- to rate them, or revert them, and run again`

The others end `rebuild it -- 'cmake --build build' -- and run again`. A rebuild clears every refusal except the
tune one, because the rebuild stamps by the same test.

One answer differs from `fastchess.sh`: a bare `Chesso` plays there and is refused here. `fastchess.sh`'s references
reach commits before S212, which answer the bare literal. This script rates `build/` of the checkout it sits in, and
every such checkout stamps, so a bare answer is a build older than the tree.

The tune build answers `id name Chesso <sha>[-dirty] <arch> tune`. The `build-tune` of this worktree answers
`Chesso d10092f-dirty native tune`. A bracket run plays it as `chesso-<sha>[-dirty]-tune`. MANUAL.md already calls
the tune build "never the binary a result is taken from", so refusing it in a rated run breaks no documented use.

**The banner.**

- `candidate` is the binary's `id name`, exactly.
- `pgn name` is the name fastchess is handed, `chesso-<sha>[-dirty][-tune]`. It is in the PGN's `White`/`Black`
  tags, the console and ordo's tables.
- When the played binary is `-dirty`, the run saves `HEAD` against the `git add -A` tree as `candidate.diff` in the
  run directory, and prints `diff        candidate.diff beside this report, blob <id>: HEAD against the tree at
  launch`. The diff is made by `fastchess.sh`'s `diff-tree -r -p --binary --full-index`, so untracked sources are in
  it and no `diff.*` setting moves its bytes. This is not the brief's literal `git diff HEAD --binary`; see the fast
  check below.
- When the change is only inside a submodule, the file is empty and the line says so.
- When anything is uncommitted, tracked or untracked:
  `uncommitted at launch: <n> tracked file(s) differ from HEAD, <m> untracked`, then
  `what played is the candidate line above; its stamp covers tracked files only`.
- The first version's ` + uncommitted changes` suffix on the candidate line is gone.

**`tests/test_rating_script.sh`.** The sandbox commit was set up under the comment "The banner asks git for the
candidate's commit". No case asserted that behaviour. It is removed, and the file says so in a dated line
(2026-12-01).

The sandbox now has:

- two commits; the first is the stale build's;
- a committed `.gitignore` of `*` and `!*.md`, so the tree is clean and an untracked note is possible;
- a nested repository `sub` committed as a gitlink, as `tests/doctest` is.

`run_sandbox` empties the run directory first and takes a mode, so a rated run is possible. Eleven new cases:

- 8: the banner's candidate line, in `out.txt` and `report.txt`, is the binary's answer, and `pgn name` is printed. A
  clean tree prints no `uncommitted` or `diff` line and saves no diff. fastchess gets `name=chesso-<HEAD>`.
- 9: a stale stamp is refused.
- 10: `-dirty` on a clean tree is refused.
- 11: a tree whose only edit is staged. Its precondition, that `git diff --quiet` reads that tree as clean, is asserted
  first. A `-dirty` build plays. The banner counts one tracked file. `candidate.diff` holds `+three` and its blob id is
  on the banner.
- 12: another engine's name, a bare `Chesso`, and no answer are each refused.
- 13: an untracked note. Precondition: the note is the one untracked file and the tracked files are clean. A
  `-dirty` build is refused, and a clean one plays with `0 tracked ..., 1 untracked` and no diff.
- 14: a tracked edit with a clean build is refused, naming `cmake --build build`.
- 15: a file changed inside `sub`. Precondition: `git diff --name-only HEAD` names `sub` alone and nothing is
  untracked. A `-dirty` build plays with an empty `candidate.diff` and the banner saying why. A clean build is refused.
- 16: a tune build is refused in a rated run and plays as `chesso-<HEAD>-tune` in a bracket run.
- 17: one character and six characters of `HEAD` are refused. `HEAD`'s full sha plays.
- 18: a candidate that never answers (`exec sleep 30`) is refused as one that did not answer. The `gtimeout` stub for
  this case writes down the limit it is asked for and enforces it in 1 s, not 5. It TERMs the probe at 1 s and KILLs
  it at 2, so the case costs about a second and cannot hang. All four probes, three opponents and the candidate,
  asked `-k 1 5`. The real 5 s is not waited out: it would add 5 s to every fast run. Before this case, the
  pass-through stub would have hung on a silent engine.

Every refusal case asserts four things: exit non-zero, exactly one marker and it a FAILED one carrying the named
strings, and no fastchess invocation. The last one is what tells a refusal from a run that died later. Cases 1 to 7
are unchanged. The whole file runs in 2.7 s.

**`DEV_MANUAL.md`**, "Rate the engine against the public lists". The paragraph covers:

- what is refused, and how each refusal is cleared;
- the stamp's dirty test;
- `candidate.diff`, and the `uncommitted` line;
- the new banner and PGN name;
- the rule that a run attributed to a commit is taken with nothing uncommitted.

`MANUAL.md` was checked. Its `id name` section says `fastchess.sh` refuses a mismatched side, which is still true, and
it describes the engine, not the rating harness. Unchanged.

### The fast check's four findings, fixed (2026-12-01)

1. **Medium.** The first version keyed `-dirty` on the `git add -A` tree, which does not match the stamp's test.
   - One untracked note let a stale `<HEAD>-dirty` build play.
   - A clean `<HEAD>` build played on tracked edits it did not have.
   - A file changed inside `tests/doctest` makes the stamp `-dirty` while `add -A` reads clean: a refusal no rebuild
     clears.

   Now `-dirty` must equal `! git diff --quiet HEAD` in both directions. The `add -A` reading is kept for the banner
   and the diff only. The brief asked for `git diff HEAD --binary` as the saved diff. I took `fastchess.sh`'s
   `diff-tree` of the `add -A` tree instead, for two reasons:
   - it includes untracked sources, which `src/CMakeLists.txt` globs into the build;
   - its bytes and blob id do not depend on anyone's `diff.*` config.

   Neither form carries a change inside a submodule; that case's file is empty and the banner says so.
2. **Low.** A tune build is refused in a rated run and named `-tune` in a bracket run. Other arches are not refused.
   The arch is on the candidate line.
3. **Low.** A stamp under 7 characters is refused.
4. **Low, test only.** Case 18 bounds a silent engine.

**Red first, verified.** The new test, against S349's first version (the staged `rating.sh`), fails 24 checks in cases
11 and 13 to 17. Case 18 passes there, since the first version already probed the candidate. Against `d10092f`'s
script it fails 46 checks, case 18's three among them. Against the fixed script it prints `ok`. Output is in
`.tuning/coord/S349/evidence/fastcheck/`.

**Real binaries, verified.** The fixed script ran from an ignored directory of a clean detached `d10092f` worktree,
since removed. Plants and outcomes:

| planted | tree | outcome |
|---|---|---|
| 7214ce5 | clean | refused, the sha |
| `d10092f-dirty` | clean | refused, `git diff HEAD` finds nothing |
| `d10092f` | clean | plays, no `uncommitted` line |
| this worktree's tune build, rated | clean | refused, tune |
| `d10092f-dirty` | an untracked note | refused |
| `d10092f` | an untracked note | plays, `0 tracked file(s) differ from HEAD, 1 untracked` |
| `d10092f` | a tracked edit | refused, `finds uncommitted changes it was built without` |
| `d10092f-dirty` | a tracked edit | plays, `candidate.diff` 475 bytes with its blob on the banner |

A first real run printed `0 untracked` beside a note. In that harness the script sat in a subdirectory, and
`ls-files --others` lists from the current directory down. It now takes the `:/` pathspec. In the tree `rating.sh`
sits at the top, so this was a harness effect, fixed anyway.

### Accepts

**(1) holds, verified.**

- Against `d10092f`'s `rating.sh` the test fails cases 8 to 18; cases 1 to 7 pass. Against the fixed script it prints
  `ok`.
- The real-binary refusals are the table above. Fastchess was not invoked in any refused run.

**(2) holds, with the deviation the fast check directed.** A fully staged tree is dirty under both tests: the
`git add -A` reading, which is `fastchess.sh`'s S256 form, and `git diff --quiet HEAD`. Case 11 asserts it after its
precondition. The refusal itself is now keyed on the stamp's own test and not on the S256 form, for finding 1.

**(3) holds, verified on a recorded run.** The name carries the stamp: `chesso-<sha>[-dirty][-tune]`. Its readers were
run on S240's valid run 2 (`.tuning/rating_S240r2_20260927_093311`, 3340 games). Every `White`/`Black` `"chesso"` tag
was rewritten to `"chesso-1680439"`, and nothing else in the file changed:

- `ordo` per anchor, `rating.sh`'s flags: the solve loop's own `grep -E '^\s*[0-9]+\s+chesso'` finds the line. All
  five anchored tables are identical to the original PGN's and to the recorded `ordo_anchored_*.txt`, modulo the name
  and its padding: 2762.0, 2702.6, 2794.2, 2773.1, 2796.7.
- The bracket form (`-W -D -j h2h`): the head-to-head table is identical modulo the name.
- `tools/forfeit_report.py`: exits 0, and its output is identical to the recorded `forfeits.txt` modulo the name.
- `tools/trim_console.py --summary` over the run's 59 MB console, with the name rewritten: identical modulo the name.
- `tools/ccrl_rating.py --cache` on the run's saved list: identical to the recorded `anchors.tsv`. It reads the
  anchors' CCRL names only, never the candidate's.

**(4) holds.** See `tests/test_rating_script.sh` above. The removal is stated in the file's header and here.

**(5) holds: one token changed, a label.** Re-taken after the fast check's fixes. The argument vector the stub
recorded was diffed, `d10092f`'s script against the fixed one, from the same directory, with the same `d10092f`
binary on a clean tree, the snapshot's random suffix masked:

    bracket:  3c3  < name=chesso  ---  > name=chesso-d10092f
    rated:    3c3  < name=chesso  ---  > name=chesso-d10092f

The other 42 lines are identical in each mode: engine order, `-tournament gauntlet -seeds 1`, book and order, tc,
Hash, adjudication, rounds, `-games 2 -repeat`, concurrency, `-recover`, and the output paths.

fastchess uses a name for logs, scoreboard keys, results output and the PGN. That was read in its source at
`74deac2`, in `/home/max/ws/fastchess`, which is not the installed binary's commit, `daa3ea2`. `strings` of the
installed binary has no `UCI_Opponent`, so no engine is told the name. *Inferred, not run:* a name cannot change
play. The opening draw was already unseeded per run (no `-srand`).

**(6)**: the `DEV_MANUAL.md` paragraph is written. The gates are below.

### For callers of `rating.sh`

- Every option and output file name is unchanged. `candidate.diff` is new, written only when the played binary is
  `-dirty`.
- Build `build/src/chesso` at `HEAD` first, and rebuild after any edit to a tracked file. A stale build, or a clean
  build on a tree with tracked edits, is refused instead of played.
- For a figure attributed to a commit, commit everything first, documents included, then build. The binary must
  answer the bare sha. Two kinds of run fall short of that:
  - A tree with tracked edits plays only a `-dirty` build, named `chesso-<sha>-dirty`, with `candidate.diff` saved.
  - Untracked files do not reach the stamp, but they put an `uncommitted at launch` line on the banner.
- The banner's `candidate` line changed from `<sha>[ + uncommitted changes]` to `Chesso <sha>[-dirty] <arch>[ tune]`.
  New lines follow it:
  - `pgn name` always;
  - `diff` when the build is `-dirty`;
  - `uncommitted at launch` plus one more line when anything is uncommitted.
- The PGN, the console, ordo's tables, `h2h.txt` and `forfeits.txt` name the candidate `chesso-<sha>[-dirty][-tune]`,
  not `chesso`. A reader that matches `chesso` exactly must take the prefix, as the solve loop does.
- A rated run refuses the tune build.

### Not done, and why

- Another arch is not refused. A `portable` or `bmi2` build of `HEAD` would be rated under the commit. The arch is on
  the candidate line and in the report; the PGN name does not carry it.
- `fastchess.sh` `check_identity` has the same shape as the first version's findings. It lets an empty or short sha
  through its prefix test and keys `-dirty` on its `add -A` reading. The file is outside `touches:`, and its own
  findings would be a step of their own.

### Gates, in this worktree, `CLANG_FORMAT_MAJOR=22`, after the fast check's fixes

- `build`: fast label, 61 of 61 passed, 259 s.
- `build-tune`: fast label, 61 of 61 passed, 213 s.
- `./clang-format.sh --check` exits 0.
- `STAGES="prose citations" tools/gate_extra.sh`: `GATE-EXTRA-DONE 2 stages`, both ok.

The first version's gates read 61 of 61 in both builds too. Nothing under `src/` changed, so no `Bench:` line is owed
and the second tier (DEC-141) does not apply.
