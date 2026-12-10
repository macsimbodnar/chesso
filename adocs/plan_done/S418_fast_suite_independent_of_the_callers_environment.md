id:         S418
goal:       the fast suite gives the same verdicts and leaves the same tree however its caller spells `TMPDIR` and whatever git variables the caller exports (found at S416: its first fast check's B5, N2 and N3, its second's F2)
accepts:    (1) red first, in a scratch clone: on the tree the step starts on, case 30 of `tests/test_fastchess_script.sh` fails with `TMPDIR` reached through a symbolic link, ending in a slash, or holding a doubled slash, `test_gate_refs` and `test_gate_probe` fail with it ending in a slash or holding a doubled one, and all three pass with it spelled plainly; the fast suite is then run whole under each of the four spellings and every test whose verdict differs between them is listed in the step file, the cause of each traced and stated as the test's comparison or the program under test; a cause in `fastchess.sh`, `rating.sh` or `tools/gate.sh` stops the step there and comes back to the coordinator; after the fix the four runs give the same verdicts, each listed test comparing a path as the program under test prints it with that path derived apart from the program, and no assertion loses a term: every cut of the program that a changed case was red on before is red on it after, shown by run; (2) red first, against a scratch repository and never a real one: with `GIT_DIR`, `GIT_WORK_TREE` and `GIT_INDEX_FILE` exported at it, a run of `tests/test_fastchess_script.sh` and one of `tests/test_mutation_check.py` write commits and worktrees into that repository; every fast test that runs git is found by tool and listed, and after the fix a run of the whole fast suite under those exports leaves the scratch repository's refs, worktree list, index and object count as they were and gives the verdicts of a run without them; (3) a first run of the fast suite in a fresh clone, in each build, leaves `git status --porcelain --ignored` of the clone as it was apart from the build directories, with no `__pycache__/` under `tools/`, `adocs/data/` or `tests/`; what holds that after the step is named, or the step file says plainly that nothing does; (4) `fastchess.sh`, `rating.sh` and `tools/gate.sh` are not edited, so no A/A is owed (DEC-143); the TESTS gate in both builds and the format check green; `DEV_MANUAL.md` and `MANUAL.md` checked; no `src/` change
touches:    tests/test_fastchess_script.sh, tests/test_gate_script.sh, tests/test_mutation_check.py, tests/CMakeLists.txt, DEV_MANUAL.md, tests/test_audit_gate_script.sh, tests/test_build_info_freshness.sh, tests/test_clang_format_script.sh, tests/test_rating_script.sh, tests/test_s331_measure.sh, tests/test_ledger.py, tests/test_plan_citations.py, tests/test_s380_stage.py, tests/test_spsa_driver.py, tests/test_spsa_probe.py, tests/test_src_starts_no_process.py, adocs/data/S105_pairs.py, adocs/data/S198_pairs.py, adocs/data/S379_census.py, adocs/data/S379_classify.py, adocs/data/S379_oracle.py, adocs/data/S380_causes.py, adocs/data/S385_provenance.py
excludes:   any change to `fastchess.sh`, `rating.sh` or `tools/gate.sh`; an assertion that compares a whole path today turned into a pattern; a relative `TMPDIR`, which these tests never supported; the build's own git calls under an exported `GIT_DIR`
decisions:  DEC-143, DEC-171
closes:
paused_by:
author:     Opus 5.5 subagent, 2026-12-09, briefed by the coordinator (DEC-185)
done:       2026-12-10 01:52 CET, round two, by the subagent in the worktree `chesso-s418` at `2fb871b`, staged, nothing committed; the coordinator commits. (1) Red first on `cA`: 99, 98, 96 and 96 of 99 with `TMPDIR` plain, through a link, with a trailing and a doubled slash; three tests differ, each cause the test's comparison, none in `fastchess.sh`, `rating.sh` or `tools/gate.sh`; after, on `cG`, 99 of 99 under all four, the three tests green under four more spellings; 55 of S415's 78 row runs for cases 40, 43 and 60 red and 23 green, as the table, on `cA` and `cG`; case 30's five cuts red as before under all four spellings; a `..` after a symbolic link is a known limit, red before and after (the fast check's run). (2) Red first: with the three exports at a canary repository and `TMPDIR` inside its work tree, `tests/test_fastchess_script.sh` (stopped at 556 s) and `tests/test_mutation_check.py` each wrote commits and worktrees into it; census by strace and a static read, 36 fast tests start git; after, the whole suite under the three exports 99 of 99, the plain run's verdicts, the canary unchanged. (3) A fresh clone's first run left `tools/__pycache__/` and `adocs/data/__pycache__/` in each build before, nothing but the build directory after; nothing holds it. (4) No edit to `fastchess.sh`, `rating.sh`, `tools/gate.sh` or `src/`; S385's pin on `S380_causes.py` moved to the edited bytes, `S385_provenance.py` exit 0 on a scratch commit of the round-two tree; TESTS command and `tools/gate.sh --message` green on the round-two tree `5827f33` (`GATE-DONE 4586026`); prose, citation and index checks green there and on the final tree; `DEV_MANUAL.md` changed, `MANUAL.md` checked, no change. Second tier not owed.

## Why

S416 ran the fast suite under conditions no step had tried, and its fast checks tried more. Three things came
out that are not S416's, each a way the suite depends on the environment of whoever starts it.

Case 30 of `tests/test_fastchess_script.sh` (`BARE_FEN=1`) fails whenever `TMPDIR` is not spelled canonically:
through a symbolic link, with a trailing slash, or with a doubled slash, each with `TMPDIR` outside any checkout, on
the tree before S416 as on the tree after it. The case looks for the reference binary under the sandbox's path as
`mktemp` returned it, and `fastchess.sh` prints that binary under `git rev-parse --show-toplevel`, the physical
path with single slashes. The script is right. The case compares two spellings of one directory. S416's second
fast check then ran the whole suite under a `TMPDIR` reached through a link and ending in a slash: 96 of 99, with
`test_gate_refs` (cases 40 and 43) and `test_gate_probe` (case 60) red beside case 30. Those two are red with a
trailing slash alone and with a doubled one, and green through a link, on the tree before S416 as after it. Case
60's failure names a path with the doubled slash `mktemp` made of it; whether the comparison or `tools/gate.sh`
is at fault there was not traced. This repository's Mac logs under `adocs/data/` print temporary paths under
`/private/var/folders/`, so the Mac's own `TMPDIR` may well be one of the failing spellings; that was not run,
and S403 reads it there by its fifth amendment.

An exported `GIT_DIR` takes the tests' git commands out of their sandboxes. S416's first fast check exported one
at a scratch repository: `tests/test_fastchess_script.sh` wrote 84 worktrees and 88 commits into it, and
`tests/test_mutation_check.py` wrote more before failing in its setup. A hook, `git bisect run` and `git rebase
--exec` run their command with some of those variables exported, so a suite started from one of them could do
this to the repository it was started in. `tests/test_build_info_freshness.sh` says so and has cleared them at
its top since S228; which other tests that run git do the same is for the step to find.

And a first run of the suite in a fresh clone writes `tools/__pycache__/` and `adocs/data/__pycache__/`, both
gitignored: `test_corpus_split` runs `python3` without `-B`, `test_s198_pairs` runs `python3 -I`, which does not
imply `-B`, and later tests add files to both. So a step's "the tree reads the same before and after the suite"
holds only on a clone the suite has already run in, which is how S416's accept (3) held.

Filler under DEC-171: none of this reaches play, the UCI surface or a reported score. It is placed before S417
because the first of the three may be a red suite on the owner's other machine.

## Order and price

After S416, before S417. Tests only. The fast suite whole about ten times in scratch clones (four spellings before
and after, the exports, the fresh clone in each build), some eight minutes each here; one compile window for the
TESTS gate; a fast check over the diff.

## Work

By the implementer, 2026-12-09, in the worktree `chesso-s418` at `2fb871b`, scratch under its `.tuning/s418/`; staged,
nothing committed. Every run for accepts (1) to (3) ran in a scratch clone of the worktree (`git clone
--no-hardlinks`, doctest from the main checkout's submodule, Release, no compiler launcher), with
`GIT_CEILING_DIRECTORIES` exported at `.tuning/s418`, above every clone, `TMPDIR` under `.tuning/s418` and outside
every clone, at nice 10, one launch at a time, through a wrapper that puts SIGHUP, SIGINT, SIGQUIT, SIGPIPE and
SIGXFSZ back to their defaults and execs the run; each suite recorded `SigIgn` 0. `GIT_DIR`, `GIT_WORK_TREE` and
`GIT_INDEX_FILE` were set only on one command at a time, only at a canary repository under `.tuning/s418`. The main
checkout's worktree list (10 lines), `HEAD`, `status --porcelain` (0 lines), refs and object count read the same
before and after every run. `<R>` below is `.tuning/s418`. The clones: `cA` and `cT` at `2fb871b`; `cF1`, an
intermediate fixed tree; `cG` and `cH`, fresh clones at `2fb871b` with the worktree's `git diff HEAD` applied (sha256
`2a22c779...`, tree `0f90f29`), taken at 15:53 and 16:58, the two diffs equal.

Round two, 2026-12-10, after the coordinator's fast check, changed four paths after `cG` and `cH`: a comment in
`tests/test_gate_script.sh` (no code), R101's digest in `adocs/data/S385_provenance.py`, `DEV_MANUAL.md` and this file.
The runs on `cG` and `cH` below stand for every other path, whose blobs are theirs (`git ls-files -s` of each); the gate
and the checks in (4) ran on the round-two tree.

### The fix

Paths. Case 30 of `tests/test_fastchess_script.sh` takes the sandbox through `cd` and `pwd -P` and expects the
reference under that physical path, the spelling `git rev-parse --show-toplevel` gives `fastchess.sh`.
`tests/test_gate_script.sh` gains `lexical_path`, which applies to the text of a path the rule bash's `cd` and `pwd`
follow when the gate takes its checkout (`repo="$(cd -- "$(dirname -- "$0")/.." && pwd)"`): a link kept, empty and `.`
components dropped, each `..` taking the component before it, exactly two leading slashes kept. Case 30 drops the
second of two leading slashes from `pwd -P`'s answer, as `git rev-parse --show-toplevel` does. Cases 40 and 43 expect
the cached parent binary, and case 60's rows `uci` and `parent bench` the binary that never answers, under
`lexical_path` of the path the case built. Each assertion is the same whole-path `grep` as before; only the expected
string's derivation changed. A `..` after a symbolic link is outside that rule; (1) gives it as a known limit.

Git. Every fast test the census below found running git, but `test_s358_archive_table`, whose self-test builds git's
whole environment, now unsets before its first git command every variable `git rev-parse --local-env-vars` lists
(`GIT_DIR`, `GIT_WORK_TREE`, `GIT_INDEX_FILE`, `GIT_OBJECT_DIRECTORY`, `GIT_COMMON_DIR` and ten more): `unset $(git
rev-parse --local-env-vars)` at the top of `tests/test_fastchess_script.sh`, `test_gate_script.sh`,
`test_s331_measure.sh`, `test_clang_format_script.sh`, `test_rating_script.sh` and `test_audit_gate_script.sh`, and
beside `test_build_info_freshness.sh`'s narrower S228 `unset`, which stays; the same through `os.environ.pop` at the
top of `tests/test_mutation_check.py`, `test_src_starts_no_process.py`, `test_ledger.py`, `test_s380_stage.py` and
`test_plan_citations.py`, and at the start of the self-test of `adocs/data/S379_census.py`, `S379_oracle.py`,
`S379_classify.py` and `S380_causes.py`, which other scripts import; and for the four registrations that run
`tools/plan_prose_check.py` with no test file around it, by `cmake -E env --unset=<each>`, the list read by
`execute_process` at configure, which warns if git fails there. One form, at the place each test starts, because the
mutant scripts and the gate test's cuts run the test files directly, which no registration reaches, and CMake 3.18 has
no `ENVIRONMENT_MODIFICATION`. The programs under test are unchanged and still honour an exported `GIT_DIR`; the tests
clear it before starting them. The `--unset` list is read once, at configure: a later git that adds a name to the list
is covered at the next configure, and without git at configure CMake warns and the four tests see the caller's
variables.

Bytecode. Every `python3` in `tests/CMakeLists.txt` runs with `-B` (31 lines gain it; `test_adocs_import_order`'s
had it), but `test_s198_pairs` and `test_s105_pairs`, whose lines S408's mutants I01 and I02 (carried in S415's set)
anchor on; `S198_pairs.py` and `S105_pairs.py` set `sys.dont_write_bytecode` instead, before their imports from
`adocs/data/`. `S379_oracle.py`, `S379_classify.py` and `S380_causes.py` set it too: each self-test re-runs its own
file under `CHESSO_CHESS_PYTHON` without `-B`. Two children carry `-B` of their own: `test_spsa_driver.py`'s `-c` run
that imports `spsa_driver`, and `test_spsa_probe.py`'s run of `tools/depth_vs_eval.py`, which imports `error_profile`.

What editing the scripts themselves costs. Committed readings record the sha256 of the S379 scripts as they were:
`S379_census.py` and `S379_oracle.py` in ten readings under `adocs/data/` and in `S380_ledger.tsv`, `S379_classify.py`
in three of those ten (`git grep` of each old digest at `2fb871b`); re-deriving those readings now needs the older
blobs. `S380_causes.py`'s `check_header` refuses an input it wrote before this edit ("written by another
S380_causes.py"), as it did after S397's edit. And `adocs/data/S380_stage.sh`'s `causes()` imports `S380_causes` so that
bytecode is cached between calls; with the flag set at its top, the modules it imports after that get no `.pyc`, which
costs speed only (the fast check's reading; not timed).

`adocs/data/S385_provenance.py` pins `S380_causes.py` in row R101 by sha256, because the file carries anchors' CCRL list
ratings, and refuses a commit whose pinned bytes moved. The file was read again: the step's two blocks in it, the
bytecode flag with its comment and the self-test's git clear, hold no rating (`git diff 2fb871b --
adocs/data/S380_causes.py`). R101's digest is now the edited file's sha256, `0e7ea4db...`; `S385_provenance.tsv` is not
re-written, as S413 did not re-write it: the table names the commit it was read at. The pin still guards the same
thing, the file's bytes as last read.

`DEV_MANUAL.md`, "Test", gains a paragraph on the three; its two passages on the gate's `.pyc` exclusion no longer say
every suite run leaves `__pycache__/`.

### (1) `TMPDIR` spelled four ways, and four more

Red first, the scratch clone `cA` at `2fb871b`, `build/`, `TMPDIR` outside the clone and the ceiling intact, the fast
suite whole at nice 10, one launch at a time: spelled plainly, 99 of 99; through a symbolic link to a directory beside
it, 98 of 99; ending in a slash, 96 of 99; holding a doubled slash (`<R>//t_dbl`), 96 of 99. Three tests differ
between the four, and no other: `test_fastchess_script` red through the link, the trailing and the doubled slash, each
time by case 30 alone (`FAIL: BARE_FEN=1: the args= are not -I, the relay snapshot and each side's own binary`);
`test_gate_refs` and `test_gate_probe` red with the trailing and the doubled slash and green through the link, 10
`FAIL` lines between them each time -- case 40 six (`40/<answer>: a cache answering [<answer>] was not refused naming
the answer`), case 43 two, case 60 two (`60/uci` and `60/parent bench`: `a binary that never answers was not refused
naming [<T>//chesso-gate-smoke.X/repo7/.ref-builds/<sha>/build/src/chesso] and the deadline after the suite`). The
clone's worktree list, its `status --porcelain --ignored` and the `TMPDIR` listing read the same before and after each
run but the first, which wrote the two `__pycache__/` of (3).

The cause, traced with a copy of each test printing the expected and the printed string after the failure (case 30;
cases 40 and 43), and from ctest's own output for case 60, whose failure names the expected path and whose `show`
prints the gate's:

- Case 30. The test expects (line 1501 of the starting tree) `args=-I <snapshot>
  $relay_dir/.ref-builds/<ref>/build/src/chesso`, `$relay_dir` as `make_sandbox` got it from `mktemp -d
  "${TMPDIR:-/tmp}/chesso-fastchess-smoke.XXXXXX"` (line 140). `fastchess.sh` prints the reference as `build_ref`
  builds it, `dir="$(git rev-parse --show-toplevel)/.ref-builds/$sha"` and `binary="$dir/build/src/chesso"` (lines 760
  and 761), handed to fastchess as `args="-I $relay_snapshot $reference"` (line 1118). Through the link it expected
  `<R>/t_link/chesso-fastchess-smoke.X/...` and the script printed `<R>/t_real/chesso-fastchess-smoke.X/...`; with the
  trailing slash `<R>/t_trail//chesso-...` against `<R>/t_trail/chesso-...`; with the doubled one `<R>//t_dbl/...`
  against `<R>/t_dbl/...`. `git rev-parse --show-toplevel` from the sandbox printed the same string as `pwd -P` there
  each time.
- Cases 40 and 43. The test expects `GATE-FAILED: the cached parent binary [$cache5/chesso] answers 'id name <id>',`
  (lines 1662 and 1874, `$cache6` for 43), `$cache5` being `$tmp/repo5/.ref-builds/<sha>/build/src` with `$tmp` from
  `mktemp -d "${TMPDIR:-/tmp}/chesso-gate-smoke.XXXXXX"` (line 418). `tools/gate.sh` prints `[$parent_binary]` (line
  1132), `$parent_dir/build/src/chesso` (1102), `$repo/.ref-builds/$parent_sha` (1101), `repo="$(cd -- "$(dirname --
  "$0")/.." && pwd)"` (171): bash's logical path of the directory the case started it in. With the trailing slash the
  test expected `<R>/t_trail//chesso-gate-smoke.X/repo5/...` and the gate printed
  `<R>/t_trail/chesso-gate-smoke.X/repo5/...`; with the doubled one `<R>//t_dbl/...` against `<R>/t_dbl/...`. Through
  the link both spell the link, and the cases pass.
- Case 60. The rows `uci` and `parent bench` expect `GATE-FAILED: [$cache7/chesso] did not end '<command>' within the
  gate's 3 s deadline` (rows at lines 2911 and 2912, the grep at 2948), `$cache7` from `$tmp` as above; the gate
  prints `[$binary]` (line 753), the `$parent_binary` it probes (lines 1124 and 1135). Trailing slash: expected
  `[<R>/t_trail//chesso-gate-smoke.X/repo7/...]`, printed `[<R>/t_trail/chesso-gate-smoke.X/repo7/...]`.

In all three the program prints a path that names the file, the one physical and the other logical, and the test
compares it with another spelling of the same directory: the test's comparison, not the program. Nothing here lies in
`fastchess.sh`, `rating.sh` or `tools/gate.sh`.

After the fix, the fast suite whole in `cG`'s `build/` under the four spellings: 99 of 99 each, and no test's
verdict differs between them. Each run's worktree list, its `status --porcelain --ignored`, the `TMPDIR` listing and
the main checkout's readings were the same before and after. The three tests were also run alone under four more
spellings: `<R>/./t_plain`, `<R>/t_real/../t_plain`, the link with a trailing slash (`<R>/t_link/`), and
`/<R>/t_plain`, which starts with two slashes. On `cA` all three tests were red under the first three, with 11 `FAIL`
lines each. Under the fourth only `test_fastchess_script` was red, by case 30: the starting tree's gate cases already
match there, because bash keeps two leading slashes. On `cG` all three were green under all four.

A known limit: a `..` after a symbolic link, which the step does not support, as it does not support a relative
`TMPDIR`. The coordinator's fast check ran `tests/test_gate_script.sh`'s parts refs and probe on the fixed tree with
`TMPDIR=<RV>/tmp/deep/slink2/../sp`: refs exit 1 with 8 `FAIL` lines (case 40 six, 43 two), probe exit 1 (60 two), the
gate printing `[<RV>/tmp/sp/...]` and the test expecting `[<RV>/tmp/deep/sp/...]`; the starting tree was red there too.
Its probe of the gate's `cd` and `pwd` line, and one here (bash 5.2, `TMPDIR=<P>/A/link/../x` with `A/link` a link to
`../B/y` and no `<P>/A/x`): the gate's line printed `<P>/B/x/...`, and `lexical_path` gives `<P>/A/x/...`. The logical
path names no directory there, and bash's `cd` falls back to the physical one. `lexical_path`'s comment and
`DEV_MANUAL.md` say so.

Strictness. Two checks show that no assertion lost a term.

- **The gate cases.** S415's table has 38 rows that name case 40, 43 or 60, and these were run with the uncut gate
  beside them. Each ran as S415's script runs a gate row, in the two parts those cases are in: refs, which prints
  cases 38 to 43, and probe, which prints 57, 60 and 61. That makes 78 runs, with the mutants written from `cA`. Each
  run's red cases were compared with the table's cases for that part:
  - on `cA` spelled plainly, 78 of 78 equal;
  - on `cG` spelled plainly, 78 of 78 equal;
  - on `cG` with the trailing slash, 78 of 78 equal.

  In each set, 55 runs were red and the uncut gate was green.
- **Case 30.** Five cuts of `fastchess.sh` aim at the reference's `args=`:
  - started without `-I`;
  - handed the candidate's binary;
  - through the tree's relay instead of the snapshot;
  - the right binary under another spelling of its path (`$dir/build/src/../src/chesso`);
  - not relayed at all.

  Each was red on `cA` spelled plainly. On `cG` each is red under each of the four spellings, with the same `FAIL`
  lines as before, and the uncut script is green under all four. The first four are red by the line this step
  changed. The fifth is red by the branch before it in the same `if`.

`S415_script_mutants.py`, run from `cG`'s root, still writes its 386 mutants, so S408's and S415's anchors hold. The
34 mutants that differ from `cA`'s set are those of `tests/test_src_starts_no_process.py`. Each differs only by the
lines this step added.

### (2) Exported git variables

Red first, clone `cA` at `2fb871b`, the two files each run once from the clone's root with `GIT_DIR`, `GIT_WORK_TREE`
and `GIT_INDEX_FILE` set on that one command, all three at a fresh canary repository under `.tuning/s418/` (one file,
one commit), the canary's refs, worktree list, index, object count and reachable commits read before and after, and
the main checkout's five readings before and after each. `TMPDIR` outside the canary: `tests/test_fastchess_script.sh`
exited 1 with 74 `FAIL` lines; the canary's worktree list went from 1 line to 45, each added one a sandbox's
`.ref-builds/be54a53 (detached HEAD)` at the canary's own commit, and its index changed; its refs, its 3 loose objects
and its one reachable commit stayed. `tests/test_mutation_check.py MutationCheckTest` exited 1 with 41 `ERROR` lines,
its setup's `git -C <sandbox> add` refused, and left the canary as it was. With `TMPDIR` inside the canary's work
tree, so a sandbox's paths are inside `GIT_WORK_TREE`: `tests/test_fastchess_script.sh` ran 556 s and I stopped it by
TERM to its process group; by then the canary held 51 reachable commits (1 before), 65 worktrees (1) and 342 loose
objects and two packs (3 and none), its ref moved and its index changed. `tests/test_mutation_check.py` alone under
the same condition exited 1 with 49 `FAIL` or `ERROR` lines and left the canary with 43 reachable commits, 43
worktrees and 139 loose objects; its ref moved too.

The census, by two tools. First `strace -ff -e trace=execve,...` over every fast test, one at a time, from its own
ctest working directory and with its ctest command, read from `ctest --show-only=json-v1`. On the starting tree,
without the exports, 36 of the 99 start git: `test_s331_measure`, `test_fastchess_script`, `test_clang_format_script`,
`test_rating_script`, the 17 `test_gate_*` parts (`script`, `sizes`, `numbers`, `refs`, `standing`, `stamps`, `table`,
`overrides`, `tree`, `links`, `probe`, `stops`, `untracked`, `strays`, `inputs`, `doctest`, `adocs`),
`test_src_starts_no_process`, `test_audit_gate_script`, `test_build_info_freshness`, `test_mutation_check`,
`test_ledger`, `test_s358_archive_table`, `test_s379_census`, `test_s380_causes`, `test_s380_stage`,
`test_s380_stage_run`, `test_s379_oracle`, `test_s379_classify`, `test_plan_touches`, `test_plan_citations` and
`test_plan_citation_freshness`. With the three exports at a canary, made afresh before each test: 34 start git with
the canary's `GIT_DIR` in their environment, 33 exit otherwise than without them (every one 0 without, 1 with), 19
change the canary's refs, worktree list, index or object count, and 11 more its files only. The two whose git never
saw the canary's `GIT_DIR` are `test_build_info_freshness`, which has unset the three since S228, and
`test_s358_archive_table`, whose self-test builds git's environment whole; `test_plan_touches` saw it and passed both
ways, reading the canary's file list.
What strace cannot see: a git a test would start on a path the run did not take (a failure branch, a skip:
`test_bare_fen_relay` and the two S379 tests skip without python-chess), git reached other than by `execve`, and tests
outside the fast label. Second, a static read of each fast test's own files for a git command: it names the same tests
but three, `test_s331_measure`, `test_s379_oracle` and `test_s379_classify`, whose git is in a script or module they
load, and it names five that started none in the run: `test_mutant_anchors` runs another class of
`tests/test_mutation_check.py`; `test_plan_params` and `test_plan_gate` run modes of `tools/plan_prose_check.py` that
started no git in the run; `test_s368_bounds`'s git calls (lines 268, 291 and 402 of `adocs/data/S368_bounds.py`) were
not reached by its `--self-test`; and `tests/test_sprt_tools.py` holds the word only in prose and a mock's names
(lines 22 and 911 to 925). The static read's blind spot: git named other than as a word in the test's own files or the
file its command runs.

After the fix, the fast suite whole in `cG`'s `build/`, with the three variables set at a fresh canary repository
on the one `ctest` command:

- 99 of 99, the same verdicts as the plain run;
- the canary's refs, reachable commits (1), worktree list (1), index and objects (3 loose, no pack) were the same
  before and after;
- the canary's work tree held `canary.txt` alone, and its `status --porcelain --ignored` was empty.

The two files with `TMPDIR` inside the canary's work tree, where on the starting tree they wrote commits: each exited
0, and the canary read the same before and after.

### (3) Bytecode, a first run in a fresh clone

Red first in `build/`: `cA`, cloned fresh, `build/` configured and built, no suite run before A1. Its `git status
--porcelain --ignored` read `!! build/` before A1, and after A1 it read `!! adocs/data/__pycache__/`, `!! build/` and
`!! tools/__pycache__/`. In `build-tune/` the same on `cT`, a fresh clone of the starting tree: before configure its
status was empty, and after its first suite run (99 of 99) it read `!! adocs/data/__pycache__/`, `!! build-tune/` and
`!! tools/__pycache__/`.

The writers, found by strace in the plain sweep: every `__pycache__` under the clone, outside the build directories
and `.git`, was removed before each test and listed after it, and a writer is a process that created or renamed a file
there. On the starting tree, 16 tests left bytecode in the clone. Their own process wrote it in `test_corpus_split`,
`test_spsa_driver`, `test_audit_spsa_run_directory`, `test_spsa_probe`, `test_ledger`, `test_sprt_tools` and
`test_plan_citations` (each `python3` without `-B`), and in `test_s198_pairs`, `test_s105_pairs`,
`test_s152_gauntlet_reading`, `test_s152_probe`, `test_s375_pooled`, `test_s368_bounds` and `test_s380_causes`
(`python3 -I`). In `test_s379_oracle` and `test_s379_classify` the writer was the script's own re-run under
`~/.venv/chess/bin/python -I`. Bytecode outside the clone comes from `test_gate_strays` (case 67's stub `python3` in
its sandbox, which the case needs) and from `test_s380_stage` and `test_s380_stage_run` (`python3 -I -c "import
S380_causes"` from a sandbox's copy). The sweep finds the first writer of a file in each test, so a process importing
a module already cached is hidden until the first is fixed. The sweep on `cF1`, which held the fix but for its last
three lines, found three of those: `test_spsa_driver`'s `-c` child, `test_spsa_probe`'s run of
`tools/depth_vs_eval.py`, and `test_s380_causes`'s re-run of itself under the venv python for its oracle section.

After the fix, the first run in a fresh clone of the fixed tree, in `build/` (`cG`): after the suite, `git status
--porcelain --ignored` is the status before configure plus `!! build/`. There is no `__pycache__` in the clone, before
or after. In `build-tune/` (`cH`, the same diff): the same, `!! build-tune/` alone added, no `__pycache__`. On the
starting tree the same first run (`cT`, `build-tune/`) had added `adocs/data/__pycache__/` and `tools/__pycache__/`
too. The plain strace sweep over `cG`: 99 tests, each exit 0. No test left a `.pyc` in the clone. Three wrote `.pyc`
files into their sandboxes under `TMPDIR`: `test_gate_strays`, `test_s380_stage` and `test_s380_stage_run`, as on the
starting tree. In every suite run the `TMPDIR` listing read the same after as before. The sweep counted 16191 git
processes, as on `cF1`.

Nothing holds the result of (3). A new `python3` line in `tests/CMakeLists.txt` without `-B`, or a test that starts
Python without it on a module from the tree, brings the directories back. No test and no gate checks for them.
`DEV_MANUAL.md` "Test" says so.

### (4) Gate and documents

Round one, on the staged tree `2272316` (this file without this paragraph and its stamp), 2026-12-10, in the worktree,
nothing else running, one command after another: the TESTS command exactly as `AGENTS.md` states it, exit 0, `100% tests
passed, 0 tests failed out of 99` in `build/` and in `build-tune/` and the format check green; then `tools/gate.sh
--message` with the commit draft, exit 0, 99 of 99 in each build, `GATE-DONE 4586026 (no src/ change, no signature
owed)`; then `tools/plan_prose_check.py` bare and with `--prose`, `--citations`, `--touches` and `--gate`,
`tests/test_plan_citations.py` (20 tests, OK) and `adocs/data/S414_index_check.py` (`S414-INDEX-OK`), each exit 0. The
worktree's `status --porcelain --ignored` and the main checkout's readings were the same before and after each command.
The five prose checks, the citation test and the index check ran again on round one's final tree `61f1b91`, this
paragraph and the stamp in it. A run of the same commands on the same tree on 2026-12-09 was stopped by TERM in the
gate's `build-tune/` suite for a machine shutdown; its gate does not count.

Round two, 2026-12-10, on the staged tree `5827f33` (this file without this paragraph and its stamp), the same commands
in the same order, nothing else running: the TESTS command exit 0, `100% tests passed, 0 tests failed out of 99` in
`build/` and in `build-tune/` and the format check green; `tools/gate.sh --message` with the commit draft exit 0, 99 of
99 in each build, `GATE-DONE 4586026 (no src/ change, no signature owed)`; the five prose checks, the citation test (20
tests, OK) and the index check (`S414-INDEX-OK`) exit 0 each. `test_gate_refs`, `test_gate_probe` and
`test_mutant_anchors` passed in each build. The worktree's `status --porcelain --ignored` and the main checkout's
readings were the same before and after each command. Before it, on a scratch commit of that tree (`git commit-tree`,
no branch moved): `python3 -I -B adocs/data/S385_provenance.py --commit <c> --out <scratch>` exit 0 ("every path
covered, every row covering, every pin holding"), and `adocs/data/S414_index_check.py --commit <c>` exit 0; round one's
`S385_provenance.py` on a scratch commit of round one's tree exit 1, R101's pin refused. The five prose checks, the
citation test and the index check ran again on the final tree, this paragraph and the stamp in it.

`fastchess.sh`, `rating.sh`, `tools/gate.sh` and `src/` are not edited, so no A/A is owed (DEC-143) and no signature;
the second tier is not owed, no `make_move`, `unmake_move`, generator or search change.

`DEV_MANUAL.md`: "Test" gains a paragraph on the three ways the caller's environment reached the suite, what each test
now derives or clears and where, that a `..` after a symbolic link is not supported (round two), and that nothing holds
the bytecode result; the gate's untracked-input passage and
its "what meets it in practice" no longer say every suite run leaves `__pycache__/`. `MANUAL.md` checked: it names no
`TMPDIR`, git variable or bytecode, nothing these tests touch; no change. No test added or removed: 99 fast tests in
each build.

`touches:` was filed with five paths and now names all 23 the diff edits besides this file. The other 18: the test files
the census named (`tests/test_s331_measure.sh`, `test_clang_format_script.sh`, `test_rating_script.sh`,
`test_audit_gate_script.sh`, `test_build_info_freshness.sh`, `test_src_starts_no_process.py`, `test_ledger.py`,
`test_s380_stage.py`, `test_plan_citations.py`); the two whose children gained `-B` (`test_spsa_driver.py`,
`test_spsa_probe.py`); `adocs/data/S379_census.py`, `S379_oracle.py`, `S379_classify.py` and `S380_causes.py` (their
self-tests' git clear and, but in `S379_census.py`, the bytecode flag); `S105_pairs.py` and `S198_pairs.py` (the
bytecode flag); and `S385_provenance.py` (R101's digest).

### Found outside the step

`tests/test_build_info_freshness.sh`'s S228 comment (its lines 103 to 106) and this step's Why say that a hook, `git
bisect run` and `git rebase --exec` run their command with some of `GIT_DIR`, `GIT_WORK_TREE`, `GIT_INDEX_FILE` and
their kin exported. Read here with git 2.43 in a scratch repository: `git rebase --exec` and `git bisect run` exported
`GIT_PREFIX` alone of the fifteen `--local-env-vars` names; a pre-commit hook in the main worktree `GIT_INDEX_FILE`
(relative, `.git/index`) and `GIT_PREFIX`; one in a linked worktree `GIT_DIR` and `GIT_INDEX_FILE` too. That first
probe's hooks also listed `GIT_CONFIG_PARAMETERS`, one of the fifteen. A second probe, 2026-12-10, git 2.43: a
pre-commit hook in the main and in a linked worktree, each commit started without `-c`, listed no
`GIT_CONFIG_PARAMETERS`; a commit started as `git -c core.quotepath=true commit` listed
`GIT_CONFIG_PARAMETERS='core.quotepath'='true'`. So it comes from the committing git's `-c`. The comment is not edited;
`DEV_MANUAL.md` states what was read.

`tests/test_mutation_check.py`'s stub `cmake` sleeps 30 s for a `SLOW_BUILD` mutant (its line 279), and its `sleep`
outlived a green run of the file by about 20 s, its parent gone, before it exited by itself.
