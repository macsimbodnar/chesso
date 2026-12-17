# Audit 2026-12-01_tools_methods -- the tools and methods used to develop, test, evaluate and improve the engine, at commit `bbe2cec`

Audited 2026-12-01 against `bbe2cec`. Type: adversarial. Scope: everything that
is not the engine's own play -- the build and gate scripts, the test suite as an
instrument, the match and rating harnesses, the statistics, the tuner and its
corpus pipeline, the parameter lane, the ledger and the workflow -- judged
against `CLAUDE.md`, `AGENTS.md`, `adocs/specs.md` and `adocs/decisions.md`; and
verdicts on prior findings.

## How this was done, and what was not

- **Nothing was compiled, no match, rating run, fit or data generation was
  started.** `.tuning/coord/NO_COMPILE` was absent at every check, but a fit and
  another agent's compile were on the machine (one-minute load 1.7 to 5.7), so
  the work was reading, the binaries already in `build/`, and scripts that run
  for seconds on one thread.
- **HEAD moved during the audit**, `bbe2cec` -> `e6037c2` at 18:19, and `build/`
  was rebuilt then. Of the files a finding cites, only `tools/tuner.cpp` differs
  between the two, and not in the lines F09 cites
  (`git diff bbe2cec e6037c2 -- tools/tuner.cpp`: the `--only` and `--freeze`
  messages and the usage text). F09's line numbers are `bbe2cec`'s; its runs
  used `build/tools/tuner` as it stood, at `9f51513-dirty` and then at `e6037c2`.
  `fastchess.sh`, `rating.sh`, `tools/gate.sh`, `tools/gate_extra.sh`,
  `tools/spsa_driver.py`, `tools/ledger.py`, `build_release.sh` and
  `tests/test_gate_script.sh` are byte-identical at both.
- **Run:** F01, F02, F03, F05, F06, F07, F08, F09, each from the command or the
  test its finding gives. **From the text, not run:** F04 (needs a stopped
  match), F10 (the scripts' text and one `ctest` call), F11 (grep), F12 (needs
  three compile passes).
- **Four regression tests were written and left unregistered** in
  `tests/CMakeLists.txt`, as the earlier audits left theirs. Each was observed
  red at HEAD with its precondition cases green. They are named in their
  findings. Each builds its own throwaway git repository; `fastchess`, `cmake`
  and `ctest` are stubs there.
- **Read in full:** `tools/gate.sh`, `tools/gate_extra.sh`, `fastchess.sh`,
  `rating.sh`, `tools/spsa_driver.py`, `tools/corpus_split.py`,
  `tools/ccrl_rating.py`, `tools/forfeit_report.py`, `tools/trim_console.py`,
  `tools/search_bench.py`, `adocs/data/S105_pairs.py`, `cmake/arch.cmake`,
  `cmake/build_info.cmake`, `CMakeLists.txt`, `build_release.sh` (code lines),
  `tools/tuner_split.hpp` (code lines), `tools/tuner.cpp` `main()`.
  **Read in part:** `tools/ledger.py` (header), `tools/mutation_check.py`
  (header, `ctest()`, `verdict_of()`, the main loop),
  `tests/test_fastchess_script.sh`, `tests/test_gate_script.sh`,
  `tests/CMakeLists.txt`, `DEV_MANUAL.md`, DEC-143, DEC-167, DEC-259, DEC-341,
  DEC-362, DEC-373.
- **Not read:** `tools/feature_audit.cpp`, `tools/tuner_trace.hpp`,
  `tools/tuner_groups.hpp`, `tools/tuner_optimiser.hpp`, `tools/datagen.cpp`
  (the earlier audit of the day read it), `tools/corpus_dedupe.*`,
  `tools/make_book.cpp`, `tools/margin_census.cpp`, `tools/plan_prose_check.py`,
  `tools/error_profile.py`, `tools/depth_vs_eval.py`, `tools/samply_report.py`,
  `tools/timer_race_stress.py`, `clang-format.sh`, the per-step scripts under
  `adocs/data/` except the ones named below. No finding and no clean bill is
  given for them. The fast suite was not run as a whole.

## Verdict

Twelve findings, four medium and eight low. None shows a recorded verdict to be
wrong: every check made on the record itself came back clean, and that list is
at the end. What was found is of one kind. A guard exists and is argued for in
the script's own comments, and it asks a narrower question than the one the
comment states; or the guard lives in a per-step script under `adocs/data/` or in
a hand procedure, and the tool it protects does not have it.

| id | severity | one line |
|---|---|---|
| F01 | medium | `fastchess.sh`'s A/A guard asks whether the tree is HEAD's, not whether the build is: one document edit and HEAD plays HEAD as an SPRT |
| F02 | medium | `fastchess.sh` matches two of the candidate's build settings and reads no other; a `build/` that is not Release plays a Release reference unannounced |
| F03 | medium | `tests/test_gate_script.sh` passes on a `tools/gate.sh` with the TESTS rule's whole command deleted |
| F04 | medium | DEC-362's resume is a hand procedure against a harness that deletes the binary it needs and whose void checks do not run on the resumed part; no step gives the harness one |
| F05 | low | `spsa_driver.py run` into a directory an earlier run left splices two trajectories and plays the earlier run's engine |
| F06 | low | `spsa_driver.py run` ends in a traceback with no `SPSA-FAILED` for any error but two classes |
| F07 | low | the gate's 20 MB rule misses a file that enters by rename in `--message` mode, and catches it by ref |
| F08 | low | DEC-220's block is held to its log by two shas; estimate, LLR, verdict and counts are unchecked |
| F09 | low | the tuner reads its numbers with `atof`/`atoi`; `--lambda O.5` fits at lambda 0, `--report 0` dies on SIGFPE |
| F10 | low | `tools/gate.sh` never asks what `build/` and `build-tune/` are, and its `ctest` calls exit 0 on no tests |
| F11 | low | `gate_extra.sh`'s Debug stage states a reason for its six binaries that the tree no longer bears out |
| F12 | low | `build_release.sh` never reads the signature of the binary it ships, and has not been run since 2026-08-19 |

## Findings

### 2026-12-01_tools_methods-F01 — medium — `fastchess.sh`'s A/A guard asks whether the tree is HEAD's, not whether the build is: one document edit and HEAD plays HEAD as an SPRT

Status: closed -- S361, 2026-12-17; no audit has re-run it since. Previously: planned -- S361

**Evidence.** `fastchess.sh:496-499` states the guard: "CANDIDATE AND REFERENCE
AT THE SAME COMMIT, NOTHING UNCOMMITTED, ARE THE SAME ENGINE. An SPRT between
identical engines does not return zero: it random-walks until a bound is crossed
by luck". The test under it is `:518`,
`[[ "$ref_sha" == "$head_sha" ]] && ((diff_status == 0))`, and `diff_status` is
`:476-493`: the tree `git add -A` would commit against HEAD's, every tracked and
untracked file alike. A file that reaches no binary sets it. The identity check
then passes a clean stamp on a dirty tree (`:1106`, "allowed and not required",
`:1033-1038`).

**Run.** `tests/test_audit_fastchess_candidate.sh`, cases 0 to 3, REF unset,
`--fast`, `fastchess` a stub:

```
case 0  clean tree                                   refused, "same build"   (holds)
case 1  one untracked adocs/note.md, binary clean    FAIL: fastchess was invoked
case 2  tracked adocs/status.md edited, binary       FAIL: fastchess was invoked
        rebuilt and stamped -dirty
case 3  src/engine.cpp edited and built (control)    played                  (holds)
```

Case 1's banner:

```
candidate  51c506f  2026-12-01  + uncommitted changes
diff       .../out/candidate.diff  blob eeb33706b630
reference  51c506f  2026-12-01
id name    cand-51c506f+eeb33706b630  Chesso 51c506f native
id name    ref-51c506f  Chesso 51c506f native
```

Both sides are HEAD's source. The run is named `cand-<HEAD>+<hex>`, the name
DEC-220's block and the ledger then carry.

The main checkout met case 1's or case 2's condition for this whole audit: this
report, untracked, and at times the coordinator's staged documents.
`cmake/build_info.cmake:20-21`
says why that is the normal state: "`adocs/` and `.tuning/` carry untracked
evidence constantly".

S356 (in `plan_todo/`) does not close this. Its accept (2) holds a side's
`-dirty` to `git diff --quiet HEAD`. Case 1 is clean under that test and case 2
is honestly `-dirty`; both pass it and both still play, because the A/A guard is
not among its accepts.

**No recorded verdict is affected.** All eight working-tree verdicts in
`git log` name a `-dirty` candidate on the `id name` line of their logs, and
`012e2f1`'s message records the inspection that would have caught it ("both the
reference and the candidate's played binary bench 4707943 and differ at depth 1
where the cells reach"). That check is a person's, each time.

**Impact.** The standing way to take a verdict is a working-tree candidate
against its own HEAD (the last five blocks in `git log`). If the change is not in
the tree that is launched -- a paste that did not apply, the wrong worktree, a
revert -- the run is an A/A under an SPRT. At `{0, 5}`, alpha 0.05, it returns H0
nineteen times in twenty, after 25591 games and 12 hours in expectation
(`plan.md`'s DEC-143 table, truth on a bound), and the record reads "this change
is worth nothing" for a change that never played. The guard written for that
case does not fire.

**Suggested resolution.** Decide `same_build` from the diff the script already
saves: when `candidate.diff` names no path that reaches the binary (`src/`,
`cmake/`, `CMakeLists.txt`, the embedded book) and REF is HEAD, it is an A/A and
needs `AA=1`. Stronger, and it also closes S356's stale-binary case by
construction: have the script run `cmake --build build --target chesso` before
the snapshot, as `tools/gate.sh` does. Neither moves the `fastchess` command
line, so DEC-143 owes no A/A. Fold into S356 or a step beside it; register the
test.

### 2026-12-01_tools_methods-F02 — medium — `fastchess.sh` matches two of the candidate's build settings and reads no other; a `build/` that is not Release plays a Release reference unannounced

Status: closed -- S361, 2026-12-17; no audit has re-run it since. Previously: planned -- S361

**Evidence.** `fastchess.sh:656-663` reads `CHESSO_ARCH` and `CHESSO_TUNE` from
`build/CMakeCache.txt`. `:789-791` configures every reference
`-G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_COMPILER_LAUNCHER=ccache` with
those two and the default compiler. `ref_cache_ok` (`:694-729`) judges a cached
reference on the same two. `grep -c CMAKE_BUILD_TYPE fastchess.sh` is 1, the
reference's own; nothing reads the candidate's build type, `CMAKE_CXX_FLAGS`,
compiler, `SANITIZER` or `CHESSO_PGO`. The script's own comment names the class
it closed for arch and tune: "They agreed by luck and not by check" (`:633-639`,
`2026-09-10_adversarial-F06`). The banner already prints branch padding per side
because 1.5 to 3 % of speed is a verdict here (`:948-953`).

`rating.sh` has the same reach: it refuses the tune build (`:289-291`) and
`grep -c CMAKE_BUILD_TYPE rating.sh` is 0.

**Run.** `tests/test_audit_fastchess_candidate.sh`, case 4: a real `src/` diff,
a `-dirty` binary, `build/CMakeCache.txt` carrying
`CMAKE_BUILD_TYPE:STRING=Debug`:

```
FAIL: case 4 (F02): a Debug build/ was played against a Release reference and no line of the output says Debug
```

The banner reads `config     arch native  tune off` and the run reaches
`fastchess`.

On this machine today the directories are right: `build` is Release, g++,
`CHESSO_TUNE=OFF`; `build-tune` is Release, `ON`. That is the state of two
caches, not a check. `tools/gate_extra.sh:143-153` records how such a cache goes
wrong without anyone choosing it (DEC-052, an editor configuring a directory on
open).

**Impact.** A Debug `build/` is "tens of times slower" (`DEV_MANUAL.md:1521`) and
would be seen. A `RelWithDebInfo` one, a leftover `-pg` or
`-fno-omit-frame-pointer`, or a second compiler moves speed by a few percent, and
`specs.md`'s INV-6 converts a percent of nps at short control to 2.10 Elo: the
size of effect `{0, 5}` exists to decide, in either direction, attributed to the
change under test. Nothing on the banner or in the log would show it afterwards.

**Suggested resolution.** Read `CMAKE_BUILD_TYPE`, `CMAKE_CXX_COMPILER`,
`CMAKE_CXX_FLAGS`, `SANITIZER` and `CHESSO_PGO` from the candidate's cache;
refuse a candidate that is not Release with no extra flags, print compiler and
build type on the `config` line, and add them to `ref_cache_ok`'s questions. The
same lines in `rating.sh`. No command-line change.

### 2026-12-01_tools_methods-F03 — medium — `tests/test_gate_script.sh` passes on a `tools/gate.sh` with the TESTS rule's whole command deleted

Status: closed -- S362, 2026-12-01; no audit has re-run it since. Previously: planned -- S362

**Evidence.** `tools/gate.sh:4` gives the gate's first job: "Runs the TESTS
rule's suite in both builds". `:158-163` is that command, ending
`|| fail "TESTS rule command failed"`. `tests/test_gate_script.sh:104-110` stubs
`cmake`, `ctest` and `clang-format.sh` to `exit 0` and says "A red one is not a
case here". No stub records its arguments and none ever fails, so none of the 24
cases can tell whether the gate ran anything.

**Run.**

```
$ sed '158,163d' tools/gate.sh > gate_no_suite.sh
$ bash tests/test_gate_script.sh tools/gate.sh;      echo rc=$?     ->  ok, rc=0
$ bash tests/test_gate_script.sh gate_no_suite.sh;   echo rc=$?     ->  ok, rc=0
```

`tests/test_audit_gate_script.sh` case 1 makes `ctest` red for `build-tune`
alone. It holds at HEAD (`GATE-FAILED: TESTS rule command failed`) and is red on
the copy above.

The `|| fail` is the whole enforcement. Under `set -e` a failing command inside
an `&&` list does not exit the shell unless it is the last one, so a red `ctest`
in `build/` would pass without it.

`tools/mutation_check.py` does not reach here either: it refuses a mutant whose
file "is outside src/" (`tools/mutation_check.py:289`).

**Impact.** `specs.md`'s INV-6 row and the TESTS rule both rest on this script
("enforced rather than performed"). Two planned steps edit it next, S350 and
S359. An edit that drops or reorders the suite block, or loses one directory,
leaves `test_gate_script` green and every later commit "gated" with no suite
behind it.

**Suggested resolution.** Cases in `tests/test_gate_script.sh`: `ctest` red in
each directory in turn, `cmake --build` red, `clang-format.sh` red, each
`GATE-FAILED` before a signature is read; and a recording stub that proves both
directories were built and tested. Land them before S350 touches the script.

### 2026-12-01_tools_methods-F04 — medium — DEC-362's resume is a hand procedure against a harness that deletes the binary it needs and whose void checks do not run on the resumed part; no step gives the harness one

Status: closed -- S363, 2026-12-17; no audit has re-run it since. Previously: planned -- S363

**Evidence (from the record and the script's text; no match was stopped).**

- DEC-362 (`adocs/decisions.md:17642`), Consequences: "The resume path is not
  `fastchess.sh`'s: it is driven by hand from the saved state until a step gives
  the harness one". `grep -il resume adocs/plan_todo/ adocs/plan_current/`
  returns S311, S102 and S126, none of which is that step, and
  `grep -n -i resume fastchess.sh rating.sh` returns nothing.
- The candidate plays from `mktemp "${TMPDIR:-/tmp}/chesso-candidate.XXXXXX"`
  (`fastchess.sh:843`). The EXIT trap removes it (`:126`), and the script's own
  comment says `/tmp` is wiped at boot (`:573-574`). fastchess's `config.json`
  names that path. DEC-362 (2) needs "both engine binaries ... byte for byte the
  played ones". Both resumes so far met it from a copy made by hand before the
  stop: `adocs/plan_done/S124_endgame_scaling_factors.md:2722-2725`, "segment 2
  from the kept copy, restored after the boot".
- The harness's own checks do not run on a resumed run.
  `adocs/data/S124_partB_segments.txt:24`: "its SPRT-RUN-INVALID census did not
  run: segment 1's wrapper died at the stop and segment 2 ran fastchess
  directly, so it is read here". The crash void (`fastchess.sh:1206-1217`), the
  forfeit census and the terminal marker were each redone by a per-step script.
- The reference is not snapshotted at all (`:832-837`), so between two segments
  it is whatever `.ref-builds/<sha>/build/src/chesso` holds.
- It is the standing procedure, not a one-off: used twice (S124 parts A and B),
  and booked for the next run, `adocs/plan_current/S126_full_refit_after_search.md:61`,
  "S101's abort rule with DEC-363's bins and DEC-362's resume", an SPRT priced
  up to 19.9 h on a machine `plan.md` records at 4 to 6 hours of runs a day.

Both recorded resumes were checked with care and nothing here questions them.

**Impact.** Each resume repeats four hand steps that the harness does for an
unbroken run and that have no test: keep the snapshot before the stop, restore
it after the boot, verify two digests, rerun the census. Missing the first voids
the run under DEC-362 (2), up to a night of games. Missing the last lets a
crashed segment stand. The rule's reach is growing while the procedure stays by
hand: DEC-369 (5) extended it to a fixed-games run (`decisions.md:17825`).

**Suggested resolution.** The step DEC-362 names. Keep the candidate's snapshot
in `$outdir`, which survives a boot and is already the run's evidence; snapshot
the reference beside it; record both digests on the banner. Add a
`RESUME=<outdir>` mode that checks DEC-362 (2) and (3) itself, calls
`fastchess -config`, and then runs the same census, void and marker as a first
launch. The engine `cmd=` path changes and nothing else on the command line;
whether that is a harness change DEC-143 owes an A/A for is the coordinator's to
rule before the step lands.

### 2026-12-01_tools_methods-F05 — low — `spsa_driver.py run` into a directory an earlier run left splices two trajectories and plays the earlier run's engine

Status: closed -- S364, 2026-12-05; no audit has re-run it since. Previously: planned -- S364

**Evidence.** `tools/spsa_driver.py:319`: the engine is copied to
`<out>/engine.snapshot` only `if not os.path.exists(self.engine)`. `:748`: the
trajectory header is written only if the file is missing, and `:778` appends.
`:723-725` rewrites `run.json` when `--resume` is absent. Nothing refuses a
fresh run into a directory that holds a run.

**Run.** `tests/test_audit_spsa_run_directory.py`, two cases, both red:

```
AssertionError: 10 != 5 : trajectory.tsv holds two runs' rows under one header:
  iterations ['0', '1', '2', '3', '4', '0', '1', '2', '3', '4']
AssertionError: 'one' not found in ('two', 'refused') : the second run's config
  names engine_two and the snapshot it would play says 'one'
```

The second run had another seed and another start; `run.json` afterwards
describes it alone.

The guard exists, outside the tool: `adocs/data/S261_spsa.sh` refuses with "a
fresh run never reuses a run directory". `DEV_MANUAL.md:567-570` and `:652`
teach the bare `tools/spsa_driver.py run <config.json> --out .spsa/<name>`.

**Impact.** A lane restarted by the documented command after the tune build was
rebuilt plays the old binary under the new config: the DEC-020 class, in the
lane whose output is then shipped to an SPRT. `fastchess.sh:582-586` refuses the
same thing for its own PGN. The last lane, S127, is still to be written.

**Suggested resolution.** In `run()`: without `--resume`, refuse a directory
that holds `checkpoint.json`, `trajectory.tsv` or `engine.snapshot`. With it,
compare the snapshot's digest with one stored in the checkpoint.

### 2026-12-01_tools_methods-F06 — low — `spsa_driver.py run` ends in a traceback with no `SPSA-FAILED` for any error but two classes

Status: closed -- S364, 2026-12-05; no audit has re-run it since. Previously: planned -- S364

**Evidence.** `tools/spsa_driver.py:875` catches `(ConfigError, RunError)`
around `run()`, and `:866` reads `--sim` outside any `try`. The file's own
comment on the config load, `:827-831`, says why that is not enough: "a
traceback is not a line any watcher exits on -- it would sit until its ceiling
(DEC-061). Every exception". `DEV_MANUAL.md:646-647`: "The last line is
`SPSA-DONE` or `SPSA-FAILED`, both of them".

**Run.** `tests/test_audit_spsa_run_directory.py`, three cases, all red, each
after a precondition that the honest path ends on its marker:

```
resume over a checkpoint that does not parse   last line: json.decoder.JSONDecodeError: ...
--sim naming a file that is not there          last line: FileNotFoundError: ...
a run directory that cannot be written         last line: IsADirectoryError: ...
```

A full disk under `trajectory.tsv` (`OSError` at `:778`) and a `fastchess` gone
from PATH mid-run take the same exit.

**Impact.** AGENTS.md WATCHERS: "The run prints a terminal marker as its last
action, success and failure both". A watcher written to the rule still stops, on
process death. One that follows the manual's sentence waits to its ceiling. The
lane wrapper adds its own marker on a non-zero exit, so the recorded lanes were
covered; the tool is not.

**Suggested resolution.** One `except Exception` around the `--sim` load and
`run()`, printing the type, the message and `SPSA-FAILED`, as `check` has.

### 2026-12-01_tools_methods-F07 — low — the gate's 20 MB rule misses a file that enters by rename in `--message` mode, and catches it by ref

Status: closed -- S362, 2026-12-01; no audit has re-run it since. Previously: planned -- S362

**Evidence.** `tools/gate.sh:143`:
`git diff --cached --raw --no-abbrev --diff-filter=AM`. `git diff` detects
renames by default, so a file renamed and changed is status `R` and the filter
drops it. `:145` reads a commit with `git diff-tree`, which does not detect
renames, and sees the same file as an `A`. The comment at `:138-140` covers "a
pure rename" only.

**Run.** A scratch repository with the gate's suite stubbed: a tracked 18.5 MB
file, `git mv`'d and grown to 30.2 MB, staged, then committed.

```
git diff --cached --raw:
:100644 100644 75f18a8 6a48ade R061  adocs/data/report.txt  adocs/data/report_v2.txt
git diff --cached --raw --no-abbrev --diff-filter=AM:        (nothing)

tools/gate.sh --message msg.txt   ->  GATE-DONE 12345 (no src/ change, no signature owed)
tools/gate.sh            (HEAD)   ->  GATE-FAILED: [adocs/data/report_v2.txt] is 30193008 bytes,
                                      over the 20971520 this tree takes (DEC-235)
```

`tests/test_audit_gate_script.sh` case 2 is the `--message` half, on a file of
26439555 bytes: red.

**Impact.** `--message` is the mode that runs before the commit exists, so it is
the one that could stop the blob. A report regenerated larger under a new name,
in place of the old one, is this shape. The second run on the commit refuses
it, after the commit is made and with history not to be rewritten (GIT rule).

**Suggested resolution.** `--no-renames` on the `git diff --cached` call, so both
modes read one thing.

### 2026-12-01_tools_methods-F08 — low — DEC-220's block is held to its log by two shas; estimate, LLR, verdict and counts are unchecked

Status: closed -- S362, 2026-12-01; no audit has re-run it since. Previously: planned -- S362

**Evidence.** `tools/gate.sh:237-257` checks the six lines' shape and that the
`cand` and `ref` tokens are those of a `Results of` line in the named log. The
comment calls the rest what it is without the check: "the six lines are only a
claim". `tools/ledger.py` prints `plan.md`'s ledger from the block, never from
the log.

**Run.** `tests/test_audit_gate_script.sh` cases 3 and 4. The log's last result
reads `Elo: -13.23`, `LLR: -2.95`, "H0 was accepted". A block saying so passes
(case 3). The same block with `Elo | 13.23 ...` and `LLR | 2.95 (-2.94, 2.94) ->
H1`:

```
FAIL: case 4 (F08): ... a block claiming +13.23, +2.95, H1 passed: GATE-DONE 12345
```

**The record is clean today.** A script read all 47 blocks in `git log` against
the last result block of the log each names, in that commit's own tree: Elo,
nElo and both errors, LLR and its bounds, the bounds pair, N/W/L/D, the
pentanomial, time control, hash, book, and the verdict against fastchess's
"completed" line. 47 of 47 agree. `Wall` agrees with games over games per hour
on every row, and with the sum of both segments' "Total Time" on the two resumed
runs (5:53:15 + 5:50:50 for `390a043`'s 11 h 44 m).

**Impact.** A typed digit or a turned sign in a verdict commit becomes a ledger
row, a class mean and a price in `plan.md`, with history never rewritten. So far
every block was typed right.

**Suggested resolution.** In the same block of `gate.sh`, compare each numeric
field with the log's last `Results of` block and the verdict with its
`completed -` line, or with `none` when there is none. DEC-220's format does not
change.

### 2026-12-01_tools_methods-F09 — low — the tuner reads its numbers with `atof`/`atoi`; `--lambda O.5` fits at lambda 0, `--report 0` dies on SIGFPE

Status: closed -- S365, 2026-12-17; no audit has re-run it since. Previously: planned -- S365

**Evidence (`bbe2cec` line numbers).** `tools/tuner.cpp:866` `--lambda` and
`:883` `--validation` are `atof`; `:877` `--epochs`, `:879` `--report`,
`--patience` and `--threads` are `atoi`. `:937-943` says of lambda: "Refused
rather than clamped ... `atof` answers 0.0 for a value it cannot read -- which
is the pure game outcome and would look like a run that worked", and the check
under it is `valid_lambda`, which accepts 0.0. `:1352` is
`epoch % opts.report`. `--lr` alone is refused when unreadable (`:932`).

**Run.** `tests/test_audit_tuner_options.sh build/tools/tuner`, eight rows,
`--only material`:

```
case 0  readable numbers            exit 0                              (holds)
case 1  --lambda O.5                exit 0, table stamped "lambda 0.0000"
case 2  --report 0                  exit 136, "dumped core"
case 3  --epochs x200               exit 0, a table after no epoch
case 4  --validation O.2            exit 0, nothing held out
```

Cases 3 and 4 print "held-out error did not improve"; case 1 on a corpus with a
held-out set that improves prints no warning at all. The header's stamp does say
`lambda 0.0000`.

Beside it: the file's first usage line, `:3`,
`build/tools/tuner --data data.tsv --out tuned_tables.hpp`, is refused at HEAD
("the free set walks the mobility level ..."), since a bare `--only all` needs
`--hold-levels`.

**Impact.** A fit launched with a mistyped lambda runs for tens of minutes as a
different experiment and exits 0. The fits that mattered were launched from
committed scripts, which is why this is low.

**Suggested resolution.** Parse with `strtod`/`strtol` and an end-pointer check;
refuse `--report`, `--patience` and `--epochs` below 1 and `--validation`
outside [0, 1). Correct the header's usage line.

### 2026-12-01_tools_methods-F10 — low — `tools/gate.sh` never asks what `build/` and `build-tune/` are, and its `ctest` calls exit 0 on no tests

Status: closed -- S362, 2026-12-01; no audit has re-run it since. Previously: planned -- S362

**Evidence (from the text, and one `ctest` call).** `grep -c CMakeCache
tools/gate.sh` is 0. `:158-161` builds and tests two directories by name. The
TESTS rule's reason for the second is that it is "deliberately different code
under `CHESSO_TUNE=ON`" (DEC-118); nothing checks that `build-tune` is that, or
that either is Release. `tools/gate_extra.sh:143-158` calls the same omission "a
vacuous green waiting to happen" and closes it for its own directories with
`configure_and_verify`. It also passes `--no-tests=error` at each of its four
`ctest` call sites (`:138-141`, "a filter that matches nothing otherwise exits
0"); the gate passes it on neither of its two.

```
$ ctest --test-dir <a configured directory with no tests> -L fast --output-on-failure
No tests were found!!!        rc=0
$ ... --no-tests=error        rc=8
```

Both directories are right on this machine today (F02 lists them).

**Impact.** A `build-tune` configured without the option makes "both builds" one
build twice, and the tune build's break is found "months later by whoever next
tries to tune", which is the sentence the rule was written to prevent.

**Suggested resolution.** Before the suite, read the two caches and refuse
unless `build` is Release with `CHESSO_TUNE` off and `build-tune` Release with
it on; add `--no-tests=error`. The TESTS rule's command is quoted verbatim in
AGENTS.md, so the flag is a wording change there, the coordinator's.

### 2026-12-01_tools_methods-F11 — low — `gate_extra.sh`'s Debug stage states a reason for its six binaries that the tree no longer bears out

Status: closed -- S362, 2026-12-01; no audit has re-run it since. Previously: planned -- S362

**Evidence (grep; nothing run).** `tools/gate_extra.sh:211-215`: "The six
binaries are the ones that drive make_move and unmake_move; the tuner, script,
audit and surface tests make no moves, and the three mate binaries are out on
cost". The regex at `:225` is those six. Registered, non-mate binaries whose
sources call `make_move`, `unmake_move` or the search and are not in it:
`test_invariants`, `test_en_passant_key`, `test_leaf_walk`,
`test_audit_fen_semantics`, `test_audit_go_infinite`,
`test_audit_datagen_mate_on_hundredth`. Three of them are audit tests, which the
comment says make no moves. `src/` holds 230 `assert(` lines beside its
`static_assert`s, and the Debug builds are the only place they run.

Not shown: that any of the six reaches an assert the stage's six do not. That
needs a coverage run.

**The list is DEC-167 (2)'s, an owner's decision**, so widening it is not this
audit's to propose. What is reported is that the comment's reason is no longer
true of the tree, and that nothing fails when a new move-making test is added
outside the list.

**Impact.** A new invariant test lands in the fast label, Release, where every
`assert` is dead, and the weekly Debug stage does not pick it up.

**Suggested resolution.** Put the question to the owner in DEC-265's form: keep
six and correct the comment, or select by exclusion (everything but the three
mate binaries and the script tests), with the Debug cost of each of the six
measured first.

### 2026-12-01_tools_methods-F12 — low — `build_release.sh` never reads the signature of the binary it ships, and has not been run since 2026-08-19

Status: planned -- S366

**Evidence (from the text; not run -- three compile passes on every core).**
`build_release.sh:99-169`: instrumented build, workload, optimised build, then
one check, that `objdump` finds a `popcnt`. No `bench`, no test, no `id name`.
`grep -n bench build_release.sh` finds one comment. `tools/gate_extra.sh:237-282`
makes exactly this comparison for the sanitizer build and gives the reason:
"The two differ only in instrumentation, so a difference is a read ... that
neither sanitizer reported".

The three directories on disk:

```
build-release-bmi2      id name [Chesso]   no bench line   built 2026-08-19 15:13
build-release-avx2      id name [Chesso]   no bench line   built 2026-08-19 15:15
build-release-portable  id name [Chesso]   no bench line   built 2026-08-19 15:16
```

They predate S189's `bench` and S212's stamp. No gate stage builds a release
target. Whether the script still builds at HEAD was not confirmed.

**Impact.** The PGO binaries are the only ones meant to leave this machine and
the only ones a rating list would play. A stale profile, a mis-applied one or a
flag that changes behaviour would ship under a commit whose `Bench:` it does not
reproduce, and three and a half months of changes to `src/` and `cmake/` have
never been through the script.

**Suggested resolution.** After pass 3: run `bench`, compare its total with the
commit's signature (the working tree's Release total, or the nearest `Bench:`),
and compare `id name` with HEAD and the arch. Run the script once now to learn
whether it still works. A release stage in `gate_extra.sh` would hold it; that
is three more builds a week and the owner's call.

## Verdicts on prior findings

Re-measured from each finding's own reproduction where one could be run without
a compile.

| finding | recorded | re-measured at HEAD |
|---|---|---|
| `2026-12-01_adversarial-F02`, `rating.sh` never asks its candidate what it is | closed (S349) | **closed, holds.** `rating.sh:273-306` refuses a foreign name, a missing or short stamp, another sha, and `-dirty` either way against `git diff --quiet HEAD`; `tests/test_rating_script.sh` reads `ok`. The build type is outside what it asks: F02 here |
| `2026-12-01_adversarial-F04`, `gate.sh <ref>` benches the working tree | planned (S350) | **still open.** Scratch repository, two `src/` commits with true `Bench:` lines 111 and 222, `build/` at HEAD: `tools/gate.sh HEAD~1` -> `GATE-FAILED: message says Bench: 111, the binary benches 222` |
| `2026-12-01_adversarial-F06`, datagen labels a mate on the hundredth halfmove a draw | closed (S352) | **closed, holds.** `test_audit_datagen_mate_on_hundredth` is registered and passes, 8 of 8 assertions, on the binary built at `e6037c2` |
| `2026-12-01_adversarial-F01`, `-F03`, the SAN parser | planned (S348) | **unchanged by construction**: `git diff d10092f..bbe2cec -- src/bitboard.cpp` is empty. Not re-run; their test is unregistered and needs a compile |
| `2026-12-01_plan_adversarial-F10`, cost and standing not re-derived | closed (S346) | **closed for the ledger.** The table and the figures paragraph under "The ledger" in `plan.md` are byte-identical to `python3 tools/ledger.py` at `bbe2cec`, 67 rows. Nothing yet fails when that stops being true: S359, planned |
| `2026-09-10_adversarial-F04`, `-F05`, `-F06`, `-F31`, `-F32`; `2026-08-22_adversarial-F02`; `2026-08-13_adversarial-F01` (the harness: two-sided resignation, identity, reference cache, crash void, load guard, default REF, trap status) | closed | **closed, hold.** `tests/test_fastchess_script.sh`: "40 properties hold". `-F05` and `-F06` are closed for what they named; F01 and F02 here are the same two classes one question further |
| `2026-09-03_adversarial-F03`, `rating.sh` dies with no marker | closed | **closed, holds**: same test, `ok` |
| `2026-09-04_test_review-F10`, no calibration on this machine | accepted (DEC-139) | **the run it was owed exists.** A/A records on the workstation: S198, S212, S219, S272, `S124_aa_20261112.txt`; `S105_pairs.py --self-test` reads `SELF-TEST OK` |

Not re-measured: every finding about the engine's own play (out of scope), and
the plan-review findings other than `-F10`.

## Read adversarially, and clean

- **Every `src/` commit since S189 carries its line.** 135 commits touch `src/`
  from `dfee410` on: 81 `Bench:`, 54 `No functional change`, 0 with neither or
  both, and no `Bench:` on a commit outside `src/` that differs from the one
  before it.
- **The signature is true where it could be read.** `build/src/chesso` benches
  4707943, the nearest `Bench:`. The three cached references under
  `.ref-builds/` each bench their own commit's figure.
- **The 47 result blocks agree with their logs**, field by field (F08).
- **The ledger in `plan.md` is the generator's output**, byte for byte.
- **DEC-143's run-length table is right.** `{0, 5}` at alpha = beta = 0.05:
  ln(19)^2 / (5 sqrt(2) ln(10) / 800)^2 = 20930 pairs, 41861 games at the
  midpoint; 25591 on a bound; `{-5, 5}` 10465; `{0, 10}` at 0.10, 5828. All four
  as printed.
- **`spsa_driver.py`'s schedule and update are fishtest's**: with `c = c_end
  K^gamma` and `a = r_end c_end^2 (A + K)^alpha`, `a_k / c_k^2` is the file's
  `r(k)`, and the step is `r c_k (wins - losses) Delta`, clamped. The sign is
  guarded by a flipped run in its own test.
- **`S105_pairs.py`'s error bar**, `v sqrt(2 / (n - 1))`, assumes a normal pair
  score. On S124 part A's pentanomial the kurtosis is 2.62, so it overstates the
  bar by about 10 %: the safe side, and the file says "not a test".
- **`corpus_split.py` holds out whole games before anything is sampled**, reads
  its outputs back, and drops a training row on any held-out position; the tuner
  refuses a corpus that shares one. `tuner_split.hpp` infers a game boundary
  from a ply that does not rise; on a sampled corpus that can merge two games
  into one block and cannot split one, so it cannot leak.
- **Earlier reports were edited in their `Status:` lines only.** Every
  modification to `adocs/audit/` since 2026-09-01 was read: each is a `Status:`
  line, the wrapped continuation of one, or a blank line. No file under
  `adocs/plan_done/` was modified since 2026-10-01.
- **`decisions.md`**: 372 entries, DEC-001 to DEC-377, in order, no id twice;
  DEC-336 to DEC-340 are absent and DEC-341 says why. It has no index at its top,
  where AGENTS.md says "Index on top"; `grep '^## DEC-'` serves as one.
- **S356, S355, S357 and S359 already hold** what this audit would otherwise
  have reported about `fastchess.sh`'s stamp test, the rating list's fetch,
  datagen's ply cap and the stale standing.

Not confirmed, recorded as such: `spsa_driver.py` passes `-recover` and reads
only the W/L/D line, so a game an engine lost by crashing is, as far as its text
shows, a loss in the gradient where `fastchess.sh` voids the run. How the
installed fastchess scores such a game was not observed; no match was played.
