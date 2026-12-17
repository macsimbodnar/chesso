id:         S420
goal:       a fast test that makes commits in a sandbox reads no git configuration of its caller, so the suite's verdicts do not move with a global or system `core.hooksPath`, `commit.gpgSign` or attribute filter (S417's fast check, N5)
accepts:    (1) red first, observed, in a scratch clone with `GIT_CONFIG_GLOBAL` at a scratch file and `HOME` at a scratch directory, never the owner's own configuration: the fast tests whose verdict or sandbox differs under a global `core.hooksPath` naming a failing hook, under `commit.gpgSign=true` with no key, and under a `core.attributesFile` naming a filter, are listed by tool, each with its lines; (2) every such test gives its sandbox git commands no global and no system configuration, in the one form `tests/test_src_starts_no_process.py` already has (`GIT_CONFIG_GLOBAL` at the null device, `GIT_CONFIG_NOSYSTEM=1`), stated once in `DEV_MANUAL.md`; after it the three configurations of (1) change no verdict, shown by the same runs; (3) a test that needs a configuration key sets it itself in its sandbox, and the per-key options S417 added (`-c core.fsync=none`) go where (2) makes them idle, each removal shown to change no time beyond the run's own spread; (4) the programs are untouched and keep reading the caller's configuration: `tools/gate.sh`, `fastchess.sh`, `rating.sh`; a test of theirs that depends on it is named and left; (5) no existing case relaxed, no `TIMEOUT` raised; both gated builds green
touches:    tests/test_gate_script.sh, tests/test_audit_gate_script.sh, tests/test_fastchess_script.sh, tests/test_rating_script.sh, tests/test_clang_format_script.sh, tests/test_mutation_check.py, tests/test_ledger.py, tests/test_s380_stage.py, adocs/data/S379_census.py, adocs/data/S379_oracle.py, adocs/data/S379_classify.py, adocs/data/S380_causes.py, adocs/data/S385_provenance.py, adocs/data/S420_script_mutants.txt, adocs/data/README.md, DEV_MANUAL.md, adocs/plan_current/S403_gate_tree_part_on_the_mac_bash_3_2.md
excludes:   `tools/gate.sh`, `fastchess.sh`, `rating.sh` and what they read; the owner's own git configuration on either machine; `src/`; a guard test over every future test (S418's open proposal to the owner)
decisions:  DEC-171, DEC-421
closes:
paused_by:
author:     Opus 5.5 subagents, briefed by the coordinator (DEC-185): the first implementer 2026-12-10 (the design, the census, accept (1) and the edits), stopped by a workstation shutdown; a second from 2026-12-10 19:09 (accepts (2) to (5), the move onto `0dca1a57`, the table and the gates); a third from 2026-12-11 evening (the carry-overs onto `2b1d30a2` and `a68d02b9`, and the runs of 2026-12-16)
done:       2026-12-17 01:29 CET, by the third implementer in the worktree `chesso-s420c` at `a68d02b9`, staged, nothing committed; the coordinator commits. (1) Red first on `cA` (`c1f26a2`, 103 fast tests), by the first implementer: under a scratch global file with `core.hooksPath` at failing hooks 32 tests red, with `commit.gpgSign=true` and no key 29, with a `core.attributesFile` filter 24, each listed with its lines. (2) The form in eight test files and four `adocs/data/` self-tests, stated once in `DEV_MANUAL.md`; on `cF` (`c1f26a2` with the edits) the seven global files 103 of 103 each, no marker; per test on `0dca1a57`'s tree 126 of 126, and on `a68d02b9`'s (tree `f1fd41c6`) 135 of 135, 45 git-running entries under `hooks`, `gpg` and `attr`, no marker, no signing refusal, no sandbox left. Not held by the form, probed and listed in `DEV_MANUAL.md` with what would hold each: git's default attribute and ignore files, `/etc/gitattributes`, a caller's `GIT_TEMPLATE_DIR`, a `git` wrapper on `PATH`; not probed: `GIT_EXEC_PATH`, git before 2.32. (3) Identity set by each sandbox (green under `user.useConfigOnly=true`), no verdict moved with `init.defaultBranch`; S417's `-c core.fsync=none` removed, the four `names` parts timed three runs each on `cK` and `cF` with ranges overlapping. (4) No program edited; no test found that needs the caller's configuration. (5) No case relaxed, no `TIMEOUT` changed. S417's table on `f1fd41c6`: 406 of 406 killed by an assertion, rows byte-equal to S417's, 118 min. R101's pin moved to the edited `S380_causes.py`, read again over both sides' change. TESTS command green on `a621d082`, this tree but for this file's stamp, its readings paragraph and its move to `plan_done/`: `100% tests passed, 0 tests failed out of 107` in both builds, format check exit 0; prose, citation, touches and gate checks, `test_plan_citations`, S414 and S385 on a scratch commit green on the final tree. Carried over the merge `a841f010` and onto `a68d02b9` by `git apply --3way`, both sides of every shared file kept. `DEV_MANUAL.md` changed, `MANUAL.md` checked, no change. Second tier not owed: no `make_move`, generator or search change, no pruning rule. Filed: S456 (a failing `test_mutation_check` or `test_ledger` setup leaks sandboxes into `TMPDIR`); S403's item (13), the MacBook's half.

## Why

S417's fast check, note N5, 2026-12-10. S418 has every fast test that runs git unset the variables `git rev-parse
--local-env-vars` lists. `GIT_CONFIG_GLOBAL`, `GIT_CONFIG_SYSTEM` and `HOME` are not among them, so a caller's
global and system configuration still reaches every sandbox commit: the reviewer names `core.hooksPath`,
`commit.gpgSign` and a `core.attributesFile` filter, the last reaching the precondition's `git hash-object` and
the gate's alike. It was so before S417. On the workstation the global keys are the user's name and mail,
`init.defaultBranch` and `core.fsync=added`; the last made S417's `git add` of 1027 planted files take 7.2 s
against 0.09 s, and S417 passes `-c core.fsync=none` to three commands for it, which is a fix by key where the
cause is the file being read at all. `tests/test_src_starts_no_process.py` already runs its git with no global and
no system configuration.

Nothing is red today on either machine. The step is for the machine or the setting that is not here yet, and it
takes one cause of per-machine instructions away.

Filler under DEC-171: none of this reaches play, the UCI surface or a reported score.

## Order and price

After S403's next reading on the Mac, or before it if the machine is idle; not before S126's landing needs the
machine. One implementer round and a fast check; no mutant table is owed unless a case's text changes. The price
to watch is the one S415 to S418 paid: rounds over wording. The accepts ask runs, and the sentences say the runs.

## Work

Two implementers. The first, 2026-12-10 16:30 to 17:58, in the worktree `chesso-s420` at `c1f26a2`, wrote the
design, ran the census and accept (1), and made the edits; a workstation shutdown stopped it during a timing run,
whose two readings are not used. The second resumed at 19:09, checked the first's state by tool (the worktree's
diff equal to the clone `cF`'s staged diff, the four clones' HEADs and builds, the old sessions empty), ran (2) and
(3) on `c1f26a2`, and on 2026-12-11 moved the staged work onto `0dca1a57` by a saved diff (`git apply --3way
--index`, every path clean), in the worktree `chesso-s420b`, where the suite, the per-test probes, the mutant table
and the gates ran. Every probe ran in a scratch clone (`git clone --no-hardlinks`, doctest from the main checkout's
submodule, Release, no compiler launcher), with `GIT_CEILING_DIRECTORIES` at the scratch directory, `TMPDIR` under
it and outside every clone, through a wrapper that resets SIGINT, SIGHUP, SIGQUIT, SIGPIPE and SIGXFSZ and records
`SigIgn` (0 in every run), the suite at nice 10, one launch at a time. Every probe's configuration is a scratch file
reached by `env GIT_CONFIG_GLOBAL=<file> HOME=<scratch dir>` on that one command; no global or system file of the
owner's was written. The main checkout's worktree count, `HEAD`, flags and global configuration read the same
before and after every run; its `status --porcelain` went from 0 to 18 lines between 19:13 and 19:20 on
2026-12-10, staged document edits there that no run here writes, and read 2 lines through 2026-12-11. Commands
and outputs: the step's checks file, by accept.

The clones on `c1f26a2`: `cA`, the tree the step starts on (103 fast tests); `cF`, `c1f26a2` with this step's
`tests/` and `adocs/data/` edits (tree `434bbd9`); `cK`, the same without the `core.fsync` removal; `cN`, the
removal alone. On `0dca1a57` (104 fast tests): `cP` and `cE`, each with the staged tree committed in the clone
(tree `8dc3069`).

### The census and where the form goes

By strace over every fast test on `cA`, one at a time (the first implementer's): 103 tests, 41 start git. 36 make
a sandbox repository and add, commit or hash in it: `test_fastchess_script`, `test_clang_format_script`,
`test_rating_script`, the 21 `test_gate_*` parts, `test_audit_gate_script`, `test_src_starts_no_process`,
`test_build_info_freshness`, `test_mutation_check`, `test_ledger`, `test_s358_archive_table`, `test_s379_census`,
`test_s379_oracle`, `test_s379_classify`, `test_s380_causes`, `test_s380_stage`, `test_s380_stage_run`. Five run
git on the source checkout only, `rev-parse` or `ls-files`: `test_s331_measure`, `test_mutant_anchors`,
`test_plan_touches`, `test_plan_citations`, `test_plan_citation_freshness`. No configure-time git but S418's
`rev-parse --local-env-vars`. On `0dca1a57` one registration is new, `test_object_identity` (S423), read from its
source and not traced: it makes a sandbox repository and passes the form with each git call and to
`tools/object_identity.py`, as `tests/test_src_starts_no_process.py` does. `tests/test_audit_fastchess_candidate.sh`
and `adocs/data/S374_boundary_test.sh` run git and are not registered.

The form, `GIT_CONFIG_GLOBAL` at the null device and `GIT_CONFIG_NOSYSTEM=1`, goes beside S418's unset, at the top
of the file, so a run by hand is isolated too: exported in `tests/test_gate_script.sh` (the 21 parts),
`test_audit_gate_script.sh`, `test_fastchess_script.sh`, `test_rating_script.sh` and `test_clang_format_script.sh`;
set in `os.environ` in `tests/test_mutation_check.py`, `test_ledger.py` and `test_s380_stage.py` (so
`test_s380_stage_run` too); and at the start of the self-test of `adocs/data/S379_census.py`, `S379_oracle.py`,
`S379_classify.py` and `S380_causes.py`, where S418 put its clear. Exported, it reaches the programs these tests
start, `tools/gate.sh`, `fastchess.sh`, `rating.sh`, `clang-format.sh`, `tools/mutation_check.py`,
`tools/ledger.py`, `adocs/data/S380_stage.sh`, none of them edited. Left as they are:
`tests/test_src_starts_no_process.py` and `test_object_identity.py`, which have the form;
`tests/test_build_info_freshness.sh`, whose `HOME` and `XDG_CONFIG_HOME` are its sandbox, with
`GIT_CONFIG_NOSYSTEM=1` and `GIT_CONFIG_GLOBAL` unset because git takes that variable over `$HOME/.gitconfig`
(git's release notes for 2.32.0): the two forms agree that no global and no system file is read, and the second
also moves git's default attribute and ignore files into the sandbox and, by `git init --template=`, keeps a
caller's template out; `adocs/data/S358_archive_table.py`, whose self-test builds git's whole environment. Of the
five that read the source checkout, four keep the caller's configuration; the fifth, `test_mutant_anchors`, is
`tests/test_mutation_check.py`'s `MutantAnchorsTest` and runs its `git rev-parse` calls under that file's form.
Their verdicts did not move in (1) and none wrote a marker.

What editing the four `adocs/data/` scripts costs. No committed reading records their sha256 as they were at
`c1f26a2` except row R101 of `adocs/data/S385_provenance.py`, which pins `S380_causes.py`; R101's digest is now the
edited file's, `af34d4cd...`, and `S385_provenance.tsv` is not re-written, as S418 did not. The readings S418 lists
record the digests from before S418 (`S379_census.py` and `S379_oracle.py` in ten readings under `adocs/data/` and
in `S380_ledger.tsv`, `S379_classify.py` in three, `S380_causes.py` in `S385_provenance.tsv`; `git grep` of each
digest at `c1f26a2`), and re-deriving them needed the older blobs already. `S380_causes.py`'s `check_header`
refuses an input written by the file as it was at `c1f26a2`, as after S397's and S418's edits. The edit adds three
lines to each self-test and holds no rating (`git diff 0dca1a57 -- adocs/data/S380_causes.py`).

### (1) Red first, on `cA`

The fast label of `build/` (Release), whole, under each global file, by the first implementer, 2026-12-10 16:49
to 17:40: `id` (an identity only) 103 of 103; `empty` 103; `noid` (`user.useConfigOnly=true` alone) 103; `ws`
(identity, `init.defaultBranch=main`, `core.fsync=added`, the workstation's keys as Why lists them) 103.
`hooks` (identity and `core.hooksPath` at 23 hooks that each write a marker and exit 1): `69% tests passed, 32
tests failed out of 103`; `gpg` (identity and `commit.gpgSign=true`, no key, `HOME` at an empty scratch
directory): 29 failed; `attr` (identity and `core.attributesFile` giving every path a filter whose `clean` and
`smudge` write a marker and prefix the bytes): 24 failed. The red tests, each against `id`:

- `hooks`, 32: `test_fastchess_script`, `test_rating_script`, 21 gate parts (`test_gate_stops` a timeout),
  `test_audit_gate_script`, `test_mutation_check`, `test_ledger`, `test_s379_census`, `test_s380_causes`,
  `test_s380_stage`, `test_s380_stage_run`, `test_s379_oracle`, `test_s379_classify`;
- `gpg`, 29: the same but `test_s379_census`, `test_s379_oracle` and `test_s379_classify`;
- `attr`, 24: `test_fastchess_script`, `test_rating_script`, 18 gate parts (not `numbers`, `probe` or
  `stops`), `test_mutation_check`, `test_ledger`, `test_s380_causes`, `test_s380_stage_run`; no
  `test_audit_gate_script`, `test_s379_*` or `test_s380_stage`.

Lines that show it, one per test in the checks file, for instance `FAIL: fastchess was never invoked (exit status
128)` under `hooks` and `gpg` and `(exit status 1)` under `attr`; `FAIL: 65-70 precondition: the sandbox's root,
clean, did not pass the whole chain ref, exit 128: []` for the gate parts from `untracked` on; `FAILED
(errors=40)` for `test_mutation_check`; under `attr`, `FAIL  the scripts are HEAD's blobs in the planted tree:
refused: adocs/data/S380_causes.py differs from HEAD's blob`.

Each of the 41 alone under the three, by `ctest -R ^<test>$ -V` (the first implementer's, 17:41 to 17:54): the
verdicts above, and tests whose verdict held while the sandbox differed, each marker naming a directory under
`TMPDIR` as its `$PWD`: under `hooks`, `test_clang_format_script` (33 hook runs); under `gpg`, the same test (11
`gpg failed to sign` lines); under `attr`, `test_clang_format_script` (92 filter runs), `test_gate_numbers` (166),
`test_gate_probe` (43), `test_gate_stops` (59), `test_audit_gate_script` (63), `test_s379_census` (18),
`test_s379_oracle` (2), `test_s379_classify` (21), `test_s380_stage` (88). The five tests that read the source
checkout and the three already isolated: pass, no marker, under all three.

### (2) The form, after

On `cF`, by the second implementer, 2026-12-10 19:13 to 20:04, the same seven global files, the whole fast
label: every run `100% tests passed, 0 tests failed out of 103`, no hook and no filter marker, no `gpg failed to
sign` line; against `id` no verdict differs, and `cF`'s `id` run gives `cA`'s verdicts. Each of the 41 alone under
`hooks`, `gpg` and `attr` (20:04 to 20:17): 123 of 123 pass, no marker. On `0dca1a57` with the staged tree, `cP`,
2026-12-11 09:26 to 09:40: the 41 and `test_object_identity` alone under the three, 126 of 126 pass, no marker.
`TMPDIR` empty after each of these runs. `DEV_MANUAL.md`, "Test", states the form once, after S418's paragraph.

Not held, probed by the second implementer in a scratch repository (git 2.43, 2026-12-10 19:14): under the form
git still reads `$XDG_CONFIG_HOME/git/attributes` and `ignore`, or `$HOME/.config/git/attributes` and `ignore`
without `XDG_CONFIG_HOME` (`check-attr` printed `eol: crlf` from each; `check-ignore -v` named each ignore file
and `git add` of the ignored path exited 1), and a wrapper named `git` earlier on `PATH` ran. Held: a file named by
`GIT_CONFIG_SYSTEM`, `$XDG_CONFIG_HOME/git/config` and `$HOME/.config/git/config` were not read (each read with
the form left out, as the control). Command-line and environment configuration, `GIT_CONFIG_PARAMETERS` and
`GIT_CONFIG_COUNT`, are among the variables S418's unset clears. Also not held, probed at the carry-over onto
`2b1d30a2` (git 2.43, a throwaway directory, after the fast check of the carry-over found them): the system
attributes file, which `git var GIT_ATTR_SYSTEM` still names under the form (`/etc/gitattributes`, absent here;
`GIT_ATTR_NOSYSTEM=1` makes it print nothing); and a caller's `GIT_TEMPLATE_DIR`, not among `git rev-parse
--local-env-vars`: under the form `git init` copied a template's failing `pre-commit` hook, which failed the
commit, and its `config`, whose `user.name` git then read from `.git/config`; with the variable unset, or with
`git init --template=`, the commit passed. An `init.templateDir` in a global file is held. What would hold each
is in `DEV_MANUAL.md`; this step does not extend the form, since its accepts name the form and another form is a
new design that needs its own control. Not probed: `GIT_EXEC_PATH`, a git older than 2.32, before which git's
release notes for 2.32.0 have no `GIT_CONFIG_GLOBAL`. The owner's `$HOME/.config/git/ignore` exists on the workstation (its listing read, not its
contents), so the suite's sandboxes read it under the form.

### (3) What a sandbox needs, and `core.fsync`

The suite was green on `cA` under `noid`, where git refuses a commit whose identity the configuration does not
give (a scratch commit under it: `fatal: no email was given and auto-detection is disabled`, exit 128), so each sandbox that commits sets its identity itself; and green under `empty` and under `id` (git's default
branch name) as under `ws` (`main`), so no verdict depends on `init.defaultBranch`. On `cF` the same runs are green
with no global file read. No other key showed: `ws`, the only file with further keys, moved no verdict.

S417's `-c core.fsync=none` sat on three commands of case 74 only (`git grep core.fsync c1f26a2 -- tests tools
adocs/data`). Removed. Timed by the second implementer on the idle machine, 2026-12-10 19:10 to 19:13, run
`time2`: the launcher at nice 0 and each part at nice 10, both read by `ps` and logged before the first run; the
global file `ws`, with `core.fsync=added`; each of `names` to `names4` run three times on each of `cK`, `cF` and
`cN`, interleaved; load 0.08 before the first run, 1.27 at most; every run exit 0. Range (median), s:

| part | `cK`: form, fsync kept | `cF`: form, removed | `cN`: no form, removed |
|---|---|---|---|
| `names`  | 3.46-4.42 (3.92) | 3.45-5.49 (4.14) | 5.98-7.41 (6.96) |
| `names2` | 3.66-5.70 (4.66) | 3.76-5.23 (4.68) | 6.04-7.18 (7.17) |
| `names3` | 3.44-4.61 (3.79) | 3.67-5.81 (4.45) | 5.78-6.41 (6.07) |
| `names4` | 3.80-5.13 (4.27) | 3.64-4.79 (3.71) | 5.84-6.86 (6.51) |

`cK` and `cF` overlap in every part: under the form the removal changes no time beyond the runs' spread. `cN`, the
removal without the form, is slower in every part, the caller's `core.fsync` reaching the add. Readings of test
duration, not rated measurements.

### (4) and (5)

`git diff --cached --stat 0dca1a57` names `DEV_MANUAL.md`, the eight test files above, the four `adocs/data/`
scripts, `S385_provenance.py`, this file, `adocs/data/S420_script_mutants.txt` and `adocs/data/README.md`; no
`tools/gate.sh`, `fastchess.sh`, `rating.sh`, other program or `src/`. A test of theirs whose assertion needs the
caller's configuration to reach them: none found; the suite was green on `cA` with an empty global file and is
green with none read. No case relaxed: the diff of each test file adds the form's three lines outside every case,
and case 74 loses its three `-c core.fsync=none` with the comment that gave the reason. `tests/CMakeLists.txt` is
not changed, so no `TIMEOUT` is.

The mutant table. `tests/test_gate_script.sh`, `test_audit_gate_script.sh` and `test_ledger.py` change, and the
tracked mutant scripts that run them are S350's, S359's, S362's, S400's, S404's, S405's, S408's, S415's and S417's,
each loaded by the next, S417's last (`git grep` of the test names in `adocs/data/*mutant*.py`); no tracked mutant
script runs `test_fastchess_script.sh`, `test_rating_script.sh`, `test_clang_format_script.sh`,
`test_mutation_check.py`, `test_s380_stage.py` or the four self-tests. S417's script ran unchanged, `--run 4`, from `cE`'s root, a clone whose HEAD is a scratch
commit of this step's staged tree on `a68d02b9` (tree `f1fd41c6`), 2026-12-16 23:11:10 to 2026-12-17 01:09:28, 118
minutes at nice 10, the one-minute load 0.49 at the start and 4.82 at the end, logged each minute between 1.51 and
9.28: 406 of 406 killed, every one by an assertion, no crash, no timeout, and S415's 386 rows each red on every
case and test S415's table names (exit 0). Every row below the header is the same, byte for byte, as
`S417_script_mutants.txt`'s, which ran on S417's tree before `0dca1a57`: neither the move onto `0dca1a57` (whose
table, 2026-12-11, 117 minutes, gave the same rows), nor the merge of S440's cases 67 and 74 and the index's further
names under `adocs/`, changed a column. The output is `adocs/data/S420_script_mutants.txt`, with a row in
`adocs/data/README.md`. The staged diff of the tree it ran on is kept with the step's evidence; the final tree
differs from it in that file, the index and this file (moved, Work and stamp written), whose contents no test of
the table reads; case 74's rows read the names only.

Outside the step, reported and not fixed: a failing run of `tests/test_mutation_check.py` leaves its sandboxes in
`TMPDIR`. `Sandbox.__init__` makes its root by `mkdtemp` and commits in it before `setUp` registers
`addCleanup(self.box.close)`, so a git failure there leaks the root: 40 `chesso-mutation-check.*` directories after
each of the `hooks` and `gpg` runs of (1). `tests/test_ledger.py`'s `setUp` leaks the same way, `tearDown` not
running when `setUp` raises: 2 `chesso-ledger-*` after each.

## Carried over the merge of the MacBook's commit, 2026-12-11 (a third implementer, text only)

The work above was staged on `0dca1a57`. The branch then took the MacBook's `aac4f667` (S440: the fast suite green
on macOS) by the merge `a841f010`, and HEAD became `2b1d30a2`. This step's diff against `0dca1a57` was applied to
`2b1d30a2` by `git apply --3way --index`, in a worktree of its own, while a fit held the machine: nothing was built
or run, only read. Seventeen of eighteen paths applied cleanly; one conflicted, `adocs/data/S385_provenance.py`.
Both sides changed seven files; each holds both changes:

- `tests/test_fastchess_script.sh`: S440 split it into four parts (`refs`, `builds`, `sides`, `bounds`) with a
  guard that each case is in exactly one part and under its own header. The form sits after S418's unset, above
  the part table and outside every case, so each part and `all` run under it; the guard reads case headers,
  `if in_part <n>; then` lines and `tests/CMakeLists.txt`, none of which this step changes.
  `tests/CMakeLists.txt` is not changed: its four registrations and S440's comment hold.
- `tests/test_gate_script.sh`: S440 changed case 67's stub (`sys.pycache_prefix`) and case 74's check of the
  refusal (a read loop where `grep -qF -f` was); this step removes case 74's three `-c core.fsync=none`, about 75
  lines above that check, and adds the form at the top. Neither touches the other's lines.
- `adocs/data/S379_oracle.py` and `adocs/data/S380_causes.py`: S440 gave S379's pool an explicit fork context and
  S380 a `pearson()`; this step adds three lines to each self-test. Apart in each file.
- `adocs/data/S385_provenance.py`: both re-pinned R101, `S380_causes.py`, to their own bytes, S440 to `cfaac3b5...`
  and this step to `af34d4cd...`. Now pinned to the combined file, `202e72ff...`. The pin's rule (the script's
  docstring: a changed pinned file is read again before its row stands; the row: the file carries anchors' CCRL
  list ratings beside what was measured here) was applied by reading the combined file's whole diff against the
  bytes R101 pinned at `0dca1a57` (`0e7ea4db...`): S440's `pearson()` and the one call in `c1a()` that uses it,
  and this step's three lines in `self_test()`; no rating, no name and no third party's text.
- `DEV_MANUAL.md` and `adocs/data/README.md`: S440's text is in other sections and rows. One sentence added to
  this step's paragraph: the MacBook signed every sandbox commit (`adocs/data/S403_signing.txt`) and S440's times
  for the four parts were taken so; the form keeps that key out, which S403's item (13) reads there.

Also: `touches:` names S403's step file in `plan_current/`, where it is now. S403's item (13) is written, as a
dated amendment at the end of S403's step file, brought up to what the MacBook's session already read. The
leak named under "Outside the step" is filed as S456.

## Carried onto `a68d02b9`, 2026-12-16 (the third implementer)

The branch then took four commits (S403's accept (5) on the workstation and S455, and S126's close), and HEAD
became `a68d02b9`. The diff staged on `2b1d30a2` was applied to `a68d02b9` by `git apply --3way --index` in the
same worktree, moved there with nothing of the owner's touched. Nineteen of twenty paths applied cleanly; one
conflicted, S403's step file, where both sides appended at the end: the branch "Accept (5) on the workstation,
2026-12-11", this step the amendment with item (13). Both stand whole, the branch's section first and the
amendment after it, its added lines byte-equal to what was staged on `2b1d30a2`. Of the other three files both
sides changed, each holds both: `DEV_MANUAL.md` (the branch's bash 3.2 sentences, `trap -p` advice and S126's
corrections are in other paragraphs than this step's), `adocs/data/README.md` (the branch's rows are other rows)
and `adocs/data/S385_provenance.py` (the branch rewrote `src/eval_tables.hpp`'s row; R101 still pins
`S380_causes.py` at `202e72ff...`, which is still that file's digest, since the branch did not change it).
Nothing the branch gained is under `tests/` or `tools/`, or is one of the inputs of S417's cuts, so the runs owed
are the same; they run on this tree.

**Read on `a68d02b9`, 2026-12-16 22:50 to 2026-12-17 01:28, by the third implementer, with no other run of S420's.**
The runs owed on the merged tree, one at a time, each detached with an end marker and a watcher, in the environment of
one file that sets `TMPDIR` to a scratch directory under the worktree, `GIT_CEILING_DIRECTORIES` above it,
`GIT_ALLOW_PROTOCOL=file` and `CLANG_FORMAT_MAJOR=22`. The staged diff was compared byte for byte with the one the
clones apply before anything was cloned.

- Both builds configured and built in the worktree, Release, 22:50:46 to 22:52:48, exit 0.
- Accept (2) again, per test: a clone at `a68d02b9` with the staged diff committed (tree `f1fd41c6`, the
  worktree's), built Release; each of the 45 fast entries that run git, alone under `ctest -V`, under each of the
  global files `hooks`, `gpg` and `attr`, 22:56:35 to 23:10:31, load 0.79 at the start: 135 of 135 passed (`100%
  tests passed, 0 tests failed out of 1` in each), no hook marker, no filter marker, no `gpg failed to sign`;
  the scratch `TMPDIR` empty before and after. The three entries S440 added (`test_fastchess_builds`, `_sides`,
  `_bounds`) and the ones the merge changed are among the 45.
- S417's mutant table, whole, on a second such clone: (4) and (5) above, rows byte-equal to S417's. Its one-minute
  load read 6.0 to 9.28 from 23:28 to 23:36, above the 4.25 the `0dca1a57` table peaked at; the cause was not read.
  No run timed out and the rows are S417's, so no row rests on it.
- The TESTS command of `AGENTS.md`, as written, on this tree but for this file's stamp, this paragraph and its move to `plan_done/` (tree `a621d082`),
  01:11:38 to 01:28:14, load 0.95 at the start: `100% tests passed, 0 tests failed out of 107` in both builds
  (ctest 496.4 and 497.0 s), none skipped, format check exit 0; the scratch `TMPDIR` empty after, no file
  unstaged or untracked outside `.tuning/`. Read beside it, not asserted: `test_gate_names` to `names4` 5.4 to
  6.2 s in `build/` and 5.2 to 8.0 s in `build-tune/`; the four `test_fastchess_*` 4.6 to 6.7 s.
- The prose, citation, touches and gate checks of `tools/plan_prose_check.py`, `tests/test_plan_citations.py`,
  `git diff --cached --check`, and S414 and S385 on a scratch commit of the final tree: each exit 0.
