id:         S404
goal:       S400's both-mode rule extended to the build inputs outside `src/` -- `CMakeLists.txt`, `cmake/`, `tests/`, `.clang-format` -- for untracked files the build reads and index flags that hide an edit, or the reason recorded why not
accepts:    (1) the inputs listed from the build, not from memory: what the top-level `CMakeLists.txt`, `src/CMakeLists.txt`, `tests/CMakeLists.txt` and `cmake/` read by glob, `include`, `add_subdirectory` or `configure_file`, what the suite's tests read from `tests/`, and what `clang-format.sh` reads, each named in the step file with the command it was found by; (2) a test first, red on today's gate, for each class: an untracked file the build reads outside `src/`, where a glob or a directory read makes one possible, and a tracked input marked skip-worktree or assume-unchanged and edited, each passing both modes today; (3) the gate refuses each in both modes before the suite, by S400's reading -- `git ls-files --others --directory --no-empty-directory` and `git ls-files -s -v` with each flagged entry read by `git hash-object` -- naming the path and the remedy; or, for an input where a refusal costs more than it buys, a decision proposed saying why it stays unasked; (4) no ordinary checkout refused: the main tree and every worktree at the step's parent, and a by-ref sweep in S400's form over the commits since S400, the same verdicts from both gates; (5) each new rule's mutants killed, in S400's script form; the TESTS gate in both builds and the format check green; `DEV_MANUAL.md` follows; no `src/` change
touches:    tools/gate.sh, tests/test_gate_script.sh, tests/CMakeLists.txt (only if a new part needs an entry), adocs/data/ (the mutant script and its table), DEV_MANUAL.md
excludes:   `src/`, which S400 covers; what the build does with its inputs; files the build does not read
decisions:  DEC-171
closes:
paused_by:
author:     Opus 5.5 subagent, 2026-12-06, briefed by the coordinator
done:       2026-12-06 14:59, by the subagent, round two on the fast check and the coordinator's rulings D-a to D-e, then a text-only v3 on the second fast check's notes N1 to N4; the coordinator commits. (1) the inputs traced with strace over configure, build, preprocess, the fast suite and the format check, the class table above; (2) cases 65 to 70 in the `inputs` part and a fourth fast entry, `test_gate_inputs`, 72 failures on `49af12c`'s gate and no precondition failure, case 70 red on this tree before the root file was added, cases 1 to 64 byte for byte and selecting the same; (3) the gate refuses each class in both modes before the suite, in each mode's words, what is untracked inside the submodule in a refusal of its own with removal the `--message` remedy; a tracked root `.clang-format-ignore` holding no pattern, held by case 70 with the real clang-format (18.1 and 22.1 checked), replaces the walk above the checkout; `adocs/` and the root's other names unasked as ruled (D-a, D-b), S408 filed, S405 amended below its text; (4) no ordinary state refused: every worktree, a 66-commit by-ref sweep the same from both gates with `tests/doctest` checked out and not, the ordinary path identical on five runs, the last over this step's staged change, and the real gate once under `--message` on the staged tree after the real suite, GATE-DONE; (5) 288 of 288 mutants killed in `adocs/data/S404_script_mutants.txt`, S400's G128 only at that run's load (S405 (8)); the table's 288 rows are the round-two run's, byte for byte, and its header's note on G128 was rendered afterwards from the script's `HEADER` constant with that run's recorded values, with no new run, so a re-run prints the same header with its own time and may read G128 either way; the TESTS command 83 of 83 in each build and the format check green at nice 10 under unshare; DEV_MANUAL.md follows, MANUAL.md checked and unchanged; no `src/` change, so DEC-141's second tier does not apply; bash 3.2 and clang-format 19 to 21 and 23 not run (S403 runs the Mac's bash)

## Why

S400 made the gate refuse, in both modes, a file under `src/` that git does not track and a `src/` path whose index
flag hides its working file, because the suite builds the checkout and the commit holds only what git sees. The
same holds for every other input the build or the suite reads: an assume-unchanged edit to `tests/CMakeLists.txt`
or to a test script, or an untracked file a glob picks up, changes what the suite runs while both modes read the
tree as clean. S400 left them out of its scope and named them in its hand-back. Filler under DEC-171: none reaches
play, the UCI surface or a reported score.

## Order and price

After S400; gates in compile windows, a by-ref sweep of minutes.

## What the build, the suite and the format check read (accept 1)

Found by tracing, not by recall. `strace -f -qq -y -e signal=none -e 'trace=%file,getdents64,chdir,fchdir'` over
five runs on the workstation, 2026-12-06 from 07:46, each on a Debug build directory of this worktree configured
for it (`.tuning/s404/bt`): T1 the configure (`cmake -S . -B <bt> -DCMAKE_BUILD_TYPE=Debug
-DCMAKE_CXX_COMPILER_LAUNCHER=ccache`), T2 the build (`cmake --build <bt> -j8`), T3 every translation unit of
`compile_commands.json` preprocessed (`-E -o /dev/null`, ccache dropped), T4 the `fast` suite (`ctest --test-dir
<bt> -L fast --output-on-failure`), T5 `CLANG_FORMAT_MAJOR=22 ./clang-format.sh --check`. Each trace digested by a
script that keeps every path inside the repository, outside the build directories, `.tuning/` and `.git/`, that a
process read, listed, wrote or probed and missed (`.tuning/s404/digest.py`; the script and each digest's headings
in the checks file). The command-line facts beside it: the include flags in `compile_commands.json` (`grep -oE`
over it) and the CMake files' own lines.

| class | who reads it, and the trace or command that shows it | can an untracked file enter | can a flag hide an edit | S404 |
|---|---|---|---|---|
| `CMakeLists.txt` at the root | the configure: `project`, `include(cmake/...)`, `add_subdirectory(src)`, `(tests)`, `(tools)` (T1 read) | no: read by its tracked name | yes | flag asked |
| `cmake/` | `arch.cmake`, `pgo.cmake` included at configure (T1 read); `build_info.cmake` run by the build (`CMakeLists.txt`'s `chesso_build_info` target, `cmake -P`) and by a test (T4 read) | yes: a module a staged `include` names | yes | both asked |
| `src/` | S400 | -- | -- | S400's rule |
| `tests/CMakeLists.txt` and the sources it names | `add_executable` over named `tests/*.cpp` (T1 read, 35 sources) | yes: a source a staged line names, ignored or not (`build-*`) | yes | both asked |
| `tests/` as an include directory | `-I tests` in 30 translation units; every system header looked up there first (T2/T3 missed: `tests/algorithm`, `tests/vector`, ... 453 probes) | yes: any header name | yes | both asked |
| `tools/` as an include directory, and its targets | `-I tests/../tools` in 13 units (T2 missed, 432 probes); `tools/CMakeLists.txt` and 14 sources (T1 read) | yes | yes | both asked |
| `tests/third_party/nlohmann` | `-isystem` in 31 units (T2 missed, 428 probes) | yes | yes | both asked, under `tests/` |
| `tests/doctest`, a submodule | `-isystem tests/doctest/doctest` in 30 units (T2 missed, 431 probes, `doctest.gch` among them). The superproject's `git ls-files --others` lists nothing inside it and `git diff --quiet` passes over an untracked file and a flagged edit there (case 69's preconditions); the copy of a checkout in an uninitialised one is seen by no git command; `git add` of a path inside it fails, checked out or not (`fatal: Pathspec ... is in submodule`, exit 128) | yes | yes, inside it | both asked in its own repository; a gitlink directory with no checkout refused when it holds files; untracked there refused by a rule of its own, removal the remedy under `--message` |
| Python under `tests/` and `tools/` | run by ctest and imported with `tools/` and `tests/` on the path (T4 read; `tools/__pycache__/*.pyc` written by T4) | yes: a module name shadowed (case 65's `json.py`, a sourceless `json.pyc`) | yes | both asked; `__pycache__/*.pyc` excluded, which every suite writes (T4 written) |
| root files the suite reads by name | `fastchess.sh`, `rating.sh`, `clang-format.sh`, `build_release.sh`, `.gitignore`, `.clang-format`, `AGENTS.md`, `DEV_MANUAL.md`, `MANUAL.md`, `references.tsv` (T4 read) | no: read by tracked names | yes | flag asked (`:(glob)*`) |
| names a tool looks up at the root unasked | `PreLoad.cmake` and twelve `Platform/<system>-<compiler>-<lang>-<processor>` names (T1 missed), `.clang-format-ignore` (T5 missed) | yes | -- | untracked asked |
| clang-format's own lookups | `.clang-format` at the root (T5 read); `.clang-format`, `_clang-format`, `.clang-format-ignore` in `src/`, `tests/`, `tools/` (T5 missed); `.clang-format-ignore` in every directory above the checkout up to `/` (T5 raw: `/home/max/ws/`, `/home/max/`, `/home/`, `/`), of which clang-format applies only the nearest (round two's experiment, 18.1 and 22.1) | yes, in each | yes (root) | in the asked directories by their rules; above the checkout by a tracked root `.clang-format-ignore` holding no pattern, which is then always the nearest, held by case 70 (round two); an ancestor's `.clang-format` is not read while the root holds one (`grep -c InheritParentConfig .clang-format`: 0) |
| `clang-format.sh`'s list | `git ls-files --cached --others --exclude-standard` less `adocs/` and `tests/third_party/` (the script) | an untracked C/C++ file anywhere else is checked too, which can only redden the check | -- | nothing to ask |
| `adocs/` | the suite reads `plan.md`, `specs.md`, lists `plan_todo/`, `plan_current/` and `adocs/data/` (T4 listed), runs `adocs/data/S105_pairs.py` and `S198_pairs.py` without `-I` (`tests/CMakeLists.txt`) and imports from there (T4 written: `adocs/data/__pycache__/`) | yes | yes | not asked, ruled (D-a option 1): a step in progress holds its evidence there untracked in its own worktree, its tracked tree equal to `HEAD`, until the coordinator stages it, and that worktree's gate by ref passes today; S408 is to close the import class and ask flags |
| `books/`, `.cursor/`, `.vscode/`, `.tuning/` | read by neither the build nor the suite (T4: only git's discovery probes under `.tuning/`) | -- | -- | not asked |
| the build directories | the caches, of which the gate reads three entries; `-I <build>/generated`, written by the build; a `PreLoad.cmake` there, probed by the configure and again by `cmake --build` when it regenerates (T1, T2 raw) | -- | -- | not asked: the cache's question, not git's (any other cache entry changes the build as much) |

T4 ran 79 of 82 tests green. Three were red for reasons of the trace run, not of the tree: `test_gate_script` read
`tests/test_gate_script.sh` while this step was editing it ("syntax error near unexpected token"), and
`test_clang_format_script` ran without `CLANG_FORMAT_MAJOR=22`; `test_tuner_gradient` stopped on SIGTRAP, doctest
breaking into what it took for a debugger (strace), and run again without strace in the same Debug build it fails
its endgame-factor case, 6.54e-06 against the 1e-6 bound (`tests/test_tuner_gradient.cpp`, "the endgame factor's
gradient is the derivative, chain rule in", `CHECK(check.worst < 1e-6)`). That last is a finding of its own, not
S404's: the gated builds are Release, where it passes, and `tools/gate_extra.sh`'s Debug stage does not run that
test. It is S407's.

## Work

`tools/gate.sh`: after S400's `src/` rule and before S359's standing, the same two questions outside `src/`, in
both modes and in each mode's words (S400's `$src_holder` and `$src_remedy`): one `git ls-files --others
--directory --no-empty-directory` over `tests/ tools/ cmake/ .clang-format-ignore PreLoad.cmake Platform/` less
`:(exclude,glob)**/__pycache__/*.pyc` and `:(exclude,literal)tools/gate.sh`; one `git ls-files -z -s -v` over
`:(glob)*` (the root's files), `cmake/`, `tests/`, `tools/`, each flagged entry read by `git hash-object`; each
gitlink met there asked the same in its own repository, its own submodules after it, a gitlink directory with no
checkout refused when it holds anything, what is untracked inside a submodule refused by a rule of its own (round
two). bash 3.2 forms only, builtins and git alone (the tests' sandboxes run the gate on a PATH of stubs, so an `ls`
there failed silently in the first draft; globs replace it). The flag reading is a function used for the
superproject and for each submodule, under names of its own so S400's mutant anchors are each still found once.

`.clang-format-ignore` at the root, tracked, six comment lines and no pattern (round two, D-d). Why it exists:
clang-format reads only the nearest `.clang-format-ignore` above each file it checks, so one in a directory above
the checkout -- the owner's `/home/max/ws/`, a shared `/tmp`, `/` -- could take any file out of `./clang-format.sh
--check` while git sees nothing; with this one at the root, it is always the nearest and it excludes nothing, on
every machine and in every run, the gate's or not. The first round's gate walked the directories above the
checkout instead; that refused a file the person may have no right to delete, and it refused every gate-test
sandbox under a checkout holding a root `.clang-format-ignore` (this round's v1 comparison, with `TMPDIR` inside the
worktree, read exactly that until rerun with `TMPDIR=/tmp`), which is the hazard the fast check's finding 4 named.
What is never formatted stays excluded by path in `clang-format.sh`'s list.

`tests/test_gate_script.sh`: a fifth part, `inputs`, cases 65 to 70, in an eighth sandbox; a fourth ctest entry,
`test_gate_inputs`. Cases 1 to 64 and every assertion untouched: the file's hunks against `49af12c` are the
header's case list and part paragraph, the part guard's two lines and the new block, and the old and new files
select the same cases in `base`, `standing` and `tree` (the FAIL lines of each part against a gate that refuses
everything, identical once sandbox paths and shas are masked; the tree part's only other difference is bash's own
line numbers in five "No such file" lines).

Red first: the `inputs` part against `49af12c`'s gate reads 72 failures (65: 20, 66: 6, 67: 2, 68: 20, 69: 24),
every refused row of cases 65 to 69 among them, and no precondition failure (each planted file is first shown read
by the tool that reads it, or named by a staged file; each flagged one shown edited and hidden from `git status`;
each submodule row shown unseen by the superproject's `ls-files` and `git diff`, and `git add` shown to refuse a
path there). Case 70 asks no gate: it was red on this tree, `not in its index`, before the root file was added.

No ordinary state refused (accept 4): S404's block, copied verbatim out of the gate and run read-only by ref's words
over the main tree and every worktree, every `.ref-builds` worktree among them, refuses nothing; the by-ref sweep over
`0614a37..49af12c` and S400's range, 66 commits, reads the same verdict from both gates on each, twice: with
`tests/doctest` not checked out (the empty-gitlink branch) and checked out from the main tree's checkout (the
submodule read whole), no commit skipped, every git command under `GIT_ALLOW_PROTOCOL=file`; the ordinary path,
five stubbed runs of each gate in a clone with `tests/doctest` checked out, the last over this step's whole staged
change, the same calls, exit and output; the gate twice in a row after a suite that leaves `__pycache__/*.pyc`
(case 67), and the real gate under `--message` after the real suite (the checks files). Sweeps of S359's and S400's
form, which laid files assume-unchanged under `tools/` and at the root, are now refused by the rule; S404's sweep
checks out each commit clean and puts both gates in an untracked `gates/` at the root.

Mutants (accept 5): `adocs/data/S404_script_mutants.py`, S400's 172, G143 to G219 and G224 to G234, the fast
check's 24 cuts under their ids, and C01 to C04 over the root file; 288 of 288 killed in 74 minutes at four jobs (load 2 to 7.7), each S404 cut by the case
written for it, every S400 row still red on its cases, every row shared with the first round's table red on the same
cases but 70 (`adocs/data/S404_script_mutants.txt`). Row G128's kill depends on load, so "288 of 288" holds it
only at that run's load. Three readings: the first round's six-job run, at a load near 7, killed all but S400's
G128, then killed by case 64 in each of three runs by hand; S404's fast check killed it in 11 of 11, under 12 busy
loops among them; its second fast check saw it survive once more in a 20-row sample (four jobs, nice 10, load 4.4
to 5.0), then die in 7 of 7. S405's amendment (8) is to reproduce or record it.

Cost: about 45 ms per gate run (`hyperfine -N`, load 10.2 decaying to 3.9): the block alone 47.5 +/- 0.7 ms against
1.1 ms for its preamble, the rest bash's loop over 199 + 264 index entries; a whole stubbed gate by ref 470.8 +/- 33.3
against 426.9 +/- 30.3 ms on `49af12c`'s. The parts by hand and under `ctest` are in `DEV_MANUAL.md`.

Not run here: bash 3.2 (none on the workstation); the forms are 3.2's and case 9's bans pass. S403 runs the gate
tests on the Mac's bash. clang-format 19 to 21 and 23, the pin (only 18.1 and 22.1 are installed here).

## Round two: the fast check and the coordinator's rulings

The fast check (`S404_review.md`, the coordinator's) read "not fit as it stands, fit once two test rows are added",
with seven findings and 33 cuts of its own; the coordinator ruled D-a to D-e. What changed:

- D-a, `adocs/` unasked (option 1); the evidence is the general case, a step in progress holding its evidence
  untracked at `HEAD` (finding 5); options 4 and 5 filed as S408.
- D-b and D-c as built; finding 7: under `--message` an untracked file inside `tests/doctest` is told to remove it,
  since `git add` refuses a path in a submodule, in a refusal of its own, asserted in case 69.
- D-d: the walk above the checkout left the gate, and its rows case 70; the tracked, pattern-free root
  `.clang-format-ignore` replaces it, held by the suite (case 70), not the gate; the root name stays asked untracked
  (case 66) and flagged (case 68). Checked with clang-format 18.1 and 22.1: the nearest file wins, a blank or `#`
  line is no pattern, an indented pattern is one.
- D-e: swap files, `.DS_Store`, emacs backups and locks under `tests/`, `tools/`, `cmake/` and inside
  `tests/doctest` are refused in both modes until removed, on DEC-399 (1)'s terms, no name list beyond the two
  exclusions (finding 3); `DEV_MANUAL.md` names each with its remedy.
- Finding 2: cases 68 and 69 assert the flag refusal's remedy. Finding 6: rows for R05 (`cmake/sub/x.cmake`), W03
  (an empty directory in the submodule), W01 (a submodule whose `.git` is a directory); M01's two-at-once row; a
  row with a deinitialised nested submodule beside a stray in the first.
