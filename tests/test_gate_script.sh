#!/usr/bin/env bash
#
# Smoke test for tools/gate.sh, the commit gate. S189, DEC-140; S233, DEC-220;
# S362.
#
# The gate has three jobs. The first is to run the TESTS rule's suite in both
# build directories and stop on any red in it. The second is to compare one
# number the binary prints with one number the commit message claims, and to
# be right about when the number is owed. The third, from S233, is to hold a
# verdict-closing commit's result block to DEC-220's shape and to the log it
# names. None of the cases needs a real engine or a real suite: the sandbox is
# a throwaway git repository whose PATH holds stubs for cmake, ctest and
# clang-format.sh that record every call and exit 0 unless a case turns one
# red, two CMakeCache.txt files holding the lines the gate reads, and a
# `build/src/chesso` that prints a canned signature line. So this test
# measures the gate's logic and nothing about the machine it runs on.
#
# Until S362 every stub was a bare `exit 0` and none recorded anything, so the
# test passed on a gate.sh with the TESTS rule's whole command deleted
# (2026-12-01_tools_methods-F03). Cases 25 to 28 are the guard; the cut is
# G01 in adocs/data/S362_script_mutants.py.
#
#   1. `Bench: <n>` matching the binary, src/ touched      -> GATE-DONE, exit 0
#   2. `Bench: <n>` not matching                           -> GATE-FAILED, both
#                                                             numbers named
#   3. src/ touched, neither line                          -> GATE-FAILED
#   4. no src/ change, neither line                        -> GATE-DONE
#   5. `No functional change` over a matching parent       -> GATE-DONE
#   6. `No functional change` over a non-matching parent   -> GATE-FAILED
#   7. both lines at once                                  -> GATE-FAILED
#   8. a binary that prints no signature line              -> exactly one
#                                                             GATE-FAILED
#   9. static: parses under `bash -n`, and uses none of the bash 4 forms the
#      MacBook's bash 3.2 does not have
#  10. `No functional change` with no `Bench:` anywhere in the ancestry ->
#      exactly one GATE-FAILED, and it names --build-parent
#
# DEC-220's result block, S233. An `SPRT |` line in the message is the trigger
# and the log it names is the evidence:
#
#  11. a whole block over a tracked log whose last result carries the same
#      two shas and, since S362, every number the block states -> GATE-DONE
#  12. one of the six lines missing                         -> GATE-FAILED
#                                                              naming that line
#  13. one of the six malformed                             -> GATE-FAILED
#                                                              naming that line
#  14. one of the six written twice                         -> GATE-FAILED
#  15. a block whose shas are not the log's                 -> GATE-FAILED
#                                                              naming both
#  16. a `Log |` path that is untracked, and one that does not exist at all
#                                                           -> GATE-FAILED each
#  17. the same commit with no `SPRT |` line                -> GATE-DONE, and
#                                                              no block check
#  75. a whole block whose shas are eight digits, over a log naming its sides
#      so (S451)                                            -> GATE-DONE
#
# DEC-235's size line, S241. A commit adds no file over 20 MB; S240's reports
# reached GitHub at 59 MB each:
#
#  18. a commit adding a 21 MB file                          -> GATE-FAILED,
#                                                              naming file and
#                                                              size, no suite
#  19. the same at 19 MB                                     -> GATE-DONE
#  20. the 21 MB file staged, in --message mode              -> GATE-FAILED
#
# A candidate played from a dirty working tree, S256. fastchess.sh names it
# `cand-<HEAD>+<hex>`, the hex the start of the saved diff's blob id:
#
#  21. a block with the token, over its log and the committed diff
#                                                           -> GATE-DONE,
#                                                              naming the diff
#  22. the same with the diff gone from the commit          -> GATE-FAILED
#                                                              naming the hex
#  23. the diff staged, in --message mode                   -> GATE-DONE
#  24. a log naming `cand-1a2b3c44<hex>`: the `+` is a literal, not a regex
#      quantifier                                           -> GATE-FAILED
#
# The suite itself and what it builds, S362 (F03, F10):
#
#  25. a green commit: calls.log holds both directories built, both tested
#      under `-L fast` with `--no-tests=error`, the format check, then the
#      bench, in that order and nothing else              -> GATE-DONE
#  26. `cmake --build` red in build, `ctest` red in build, the same two in
#      build-tune, `clang-format.sh` red, each in turn   -> GATE-FAILED for the
#                                                             suite, last line,
#                                                             no bench read
#  27. a fast label that selects nothing, in each directory -> GATE-FAILED,
#      over a ctest stub shown to exit 0 without the flag     no bench read
#  28. `build` Debug, RelWithDebInfo or tune; `build-tune` not tune, Debug,
#      unconfigured, or with an empty or IGNORE CHESSO_TUNE; a cache configured
#      from another checkout or from a path that is gone -> GATE-FAILED naming
#                                                             the directory,
#                                                             nothing called;
#      `build-tune` with CHESSO_TUNE=1, and a cache configured from this
#      checkout through a symlink                         -> GATE-DONE
#
# A file that enters by rename, S362 (F07):
#
#  29. a tracked file under the line, renamed and grown past it, shown to be
#      a rename to a plain `git diff --cached`: staged in --message mode, then
#      committed and read by ref                          -> GATE-FAILED each,
#                                                             naming file and
#                                                             size, no suite
#
# Every number of DEC-220's block against its log's last result, S362 (F08):
#
#  30. the whole block over a log with a progress block and a final one
#                                                          -> GATE-DONE
#  31. the `{e0, e1}` pair's two ends, the Elo, its error, the nElo, its
#      error, the LLR, its two bounds, the verdict (twice), N, W, L, D and the
#      pentanomial, each turned alone
#                                                          -> GATE-FAILED naming
#                                                             the field
#  32. the progress block's numbers                        -> GATE-FAILED; the
#      final block's spelt `+5.75`, `4.370`                -> GATE-DONE
#  33. a log with no `completed -` line: `none`            -> GATE-DONE; `H1`
#                                                          -> GATE-FAILED
#  34. its only `completed -` line above the last `Results of` line: `none`
#                                                          -> GATE-DONE; `H1`
#                                                          -> GATE-FAILED
#  35. a progress block naming other shas: the final shas  -> GATE-DONE; the
#      progress block's                                    -> GATE-FAILED
#
# Entries the size loop must read right, S362's fast check:
#
#  36. a submodule pointer, mode 160000, staged and then committed
#                                                          -> GATE-DONE each
#  37. a symlink replaced by a 21 MB file, a type change, staged and then
#      committed                                           -> GATE-FAILED each
#
# The tree a ref is judged on and the parent it is judged against, S350
# (2026-12-01_adversarial-F04), over a binary that benches what the checkout
# holds:
#
#  38. a ref other than HEAD, judged from a checkout of another commit
#                                                          -> GATE-FAILED for
#                                                             the tree, nothing
#                                                             called; from a
#                                                             checkout of it,
#                                                             judged on its own
#                                                             bench
#  39. HEAD over an uncommitted edit of src/, unstaged and staged, and over an
#      untracked src/*.cpp                                 -> GATE-FAILED each,
#                                                             nothing called;
#      an untracked file outside src/                      -> GATE-DONE
#  40. --build-parent over a cached parent binary: one whose `id name` names
#      the parent                                          -> asked and reused;
#      another commit, `-dirty`, ` tune`, the bare name, no answer, another
#      engine                                              -> GATE-FAILED naming
#                                                             the answer, not
#                                                             benched
#  41. a block's log by ref: edited at a later commit or unstaged
#                                                          -> GATE-FAILED for
#                                                             the tree; hidden
#                                                             from git by
#                                                             skip-worktree or
#                                                             assume-unchanged
#                                                          -> GATE-DONE on the
#                                                             ref's own log
#  42. a block's log by ref where the index is not the ref's and the working
#      tree is: an edit staged, a conflicted cherry-pick   -> GATE-DONE on the
#                                                             ref's own log;
#      a block naming a tracked directory                  -> GATE-FAILED, not
#                                                             a log the ref holds
#  43. --build-parent over a cached binary naming another commit that shares
#      the parent's first seven hex digits, or the seven digits both share
#                                                          -> GATE-FAILED naming
#                                                             the answer, not
#                                                             benched
#
# The standing and the cost at the ledger, S359 (DEC-136), over copies of
# tools/ledger.py, the seed and the override file's header, python3 linked
# into the stub PATH:
#
#  44. a staged commit after a verdict whose stamps are a row behind the
#      ledger at HEAD; each section behind alone, a stamp missing, malformed,
#      twice, ahead, naming another run or commit, a section gone; plan.md
#      gone; a parent whose ledger does not print   -> GATE-FAILED naming
#                                                             the section or
#                                                             the file, nothing
#                                                             called
#  45. the commit that records a verdict, staged and then by ref
#                                                          -> GATE-DONE, the
#                                                             standing checked
#                                                             at its parent
#  46. a re-derived commit, both stamps at the ledger at HEAD -> GATE-DONE; read
#      from the index, so an unstaged stale copy does not pass it and an
#      unstaged right copy does not save a stale staged one
#  47. a ledger row edited by hand, the figures edited, a row dropped, a row
#      typed in, the section renamed away                  -> GATE-FAILED naming
#                                                             "The ledger"
#  48. a commit before the rule's start, by ref            -> GATE-DONE, the
#                                                             standing not
#                                                             checked; the start
#                                                             itself checked
#  49. <ref> where HEAD holds the ref's tree and two rows more -> judged at
#      <ref>^, GATE-DONE; HEAD itself judged at HEAD^, GATE-FAILED
#
# And after S359's fast check:
#
#  50. the production `standing_start`, read from the gate under test: one
#      commit of this repository, an ancestor of HEAD, the DEC-394
#      restructure                                         -> a golden
#  51. an override row whose sha closes no verdict, staged, then committed and
#      by ref                                              -> GATE-FAILED each in
#                                                             ledger.py's words,
#                                                             nothing called
#  52. a verdict whose subject names no step, staged, then by ref
#                                                          -> GATE-FAILED each;
#      the same block naming its step, staged and by ref   -> GATE-DONE
#  53. a verdict whose subject reads out garbled, and its override row: the
#      verdict, the row with plan.md at `--rev HEAD`, then the corrected
#      table                                               -> GATE-DONE each;
#      the plain run's table with the row, the next commit before the table is
#      corrected                                           -> GATE-FAILED naming
#                                                             `--rev HEAD`
#  54. by ref with HEAD on another commit, the checkout the ref's tree
#                                                          -> plan.md read from
#                                                             the ref, GATE-DONE
#  55. by ref on a commit before the start, HEAD after it  -> not bound,
#                                                             GATE-DONE
#  56. the table's header line bent past its first two cells, staged and by
#      ref                                                 -> GATE-FAILED naming
#                                                             `--rev <parent>`
#
# The tree a commit holds and a binary that never answers, S400, in a seventh
# sandbox carrying this repository's .gitignore, its gate's deadline 3 s:
#
#  57. a staged change that left a new src/ file unadded, --message
#                                                          -> GATE-FAILED naming
#                                                             it, nothing called;
#      the file staged                                     -> GATE-DONE
#  58. an ignored src/build-x.cpp, by ref and --message; an ignored directory
#      under src/; an ignored src/tmp.hpp, by ref and --message
#                                                          -> GATE-FAILED naming
#                                                             each, nothing
#                                                             called, the header
#                                                             in each mode's words;
#      an empty directory under src/                       -> GATE-DONE
#  59. a src/ path assume-unchanged and edited, skip-worktree and absent,
#      skip-worktree and edited, both flags and edited, a flagged link, a
#      header assume-unchanged and edited, by ref and --message
#                                                          -> GATE-FAILED naming
#                                                             path, flag and why
#                                                             in each mode's words,
#                                                             nothing called;
#      flagged and its index blob, each way; flagged and edited outside src/
#                                                          -> GATE-DONE
#  60. build/src/chesso hanging on `bench`, the same printing a line every
#      0.5 s for 20 s, a cached parent hanging on `uci`, one hanging on `bench`
#                                                          -> GATE-FAILED naming
#                                                             it inside 10 s, the
#                                                             stub and its child
#                                                             gone by PID;
#      a binary silent for 1 s before it answers; a suite running past the
#      deadline before an ordinary bench                   -> GATE-DONE
#  61. a binary whose output ends before the probe's exit status
#                                                          -> GATE-FAILED at once;
#      a signature on a last line with no newline          -> GATE-DONE
#  62. a `Log |` path spelt `./`, `//` or `../data/`, and the same inside a
#      subdirectory of adocs/data/, --message and by ref   -> GATE-FAILED each in
#                                                             the same words;
#      spelt as git names it, each place                   -> GATE-DONE each way
#  63. the production `probe_deadline`, read from the gate under test
#                                                          -> a golden
#  64. the gate sent SIGINT while a binary hangs, its deadline 30 s
#                                                          -> red inside 5 s, the
#                                                             stub and its child
#                                                             gone by PID, the
#                                                             deadline not what
#                                                             ended it
#
# What the build and the suite read outside src/, S404, in an eighth sandbox
# carrying this repository's .gitignore, each planted file shown read first by
# the compiler, python3, clang-format or cmake, or named by a staged file:
#
#  65. untracked tests/vector, tests/third_party/nlohmann/vector, tools/json.py,
#      a sourceless tests/json.pyc, an ignored tests/build-x.cpp,
#      cmake/version.h.in and cmake/sub/x.cmake each named by a staged file, a
#      directory under tools/, a second copy of the gate, two at once, by ref
#      and --message
#                                                          -> GATE-FAILED naming
#                                                             each, nothing
#                                                             called, in each
#                                                             mode's words
#  66. at the root of a commit older than its tracked .clang-format-ignore, an
#      untracked one, PreLoad.cmake and the platform file a configure probes
#      for, by ref and --message                           -> GATE-FAILED each;
#      the clang-format.sh stub, an ignored .moltke.local.md and tmp.txt, and
#      docs/scratch.md                                     -> GATE-DONE
#  67. the gate twice in a row after a suite that leaves __pycache__/*.pyc
#      under tests/ and tools/, and with an empty directory under tests/
#                                                          -> GATE-DONE each;
#      a file under tests/__pycache__/ that is not a .pyc  -> GATE-FAILED
#  68. tests/, tools/, cmake/ and root paths, the root's .clang-format-ignore
#      among them, assume-unchanged or skip-worktree and edited or absent, and
#      a flagged link, by ref and --message                -> GATE-FAILED naming
#                                                             path, flag and why
#                                                             in each mode's words
#                                                             and the remedy,
#                                                             nothing called;
#      flagged and its index blob; flagged and edited under docs/ and
#      adocs/data/                                         -> GATE-DONE
#  69. inside the submodule tests/doctest: an untracked header, an ignored
#      swap file, a file in its own submodule, a file in that submodule not
#      checked out beside one in the first, a header assume-unchanged and
#      edited, each unseen by the superproject's readings  -> GATE-FAILED naming
#                                                             each, in each
#                                                             mode's words, the
#                                                             remedy under
#                                                             --message removal;
#      an empty directory there, and the submodule a clone whose .git is a
#      directory, clean                                    -> GATE-DONE, and
#      holding an untracked header                         -> GATE-FAILED;
#      the submodule deinitialised, an empty directory     -> GATE-DONE;
#      files there that git cannot see                     -> GATE-FAILED
#  70. this repository's root .clang-format-ignore: tracked, present, no line
#      a pattern; and with the real clang-format.sh, a misformatted test
#      passed by a pattern in the sandbox's parent while the sandbox has no
#      root file                                           -> refused by
#                                                             clang-format.sh
#                                                             --check once this
#                                                             repository's file
#                                                             is at its root
#
# What the suite reads under adocs/, S408, in the eighth sandbox after case 70:
#
#  74. a file of each class the suite reads there -- adocs/'s .md, a step file
#      under plan_todo/ and plan_current/, under adocs/data/ a .py, .sh, .tsv,
#      .txt, .pgn, .json, .cpp and S219_aa_calibration.log -- assume-unchanged
#      or skip-worktree and edited, and one absent, by ref and --message
#                                                          -> GATE-FAILED naming
#                                                             each path, flag
#                                                             and why in each
#                                                             mode's words and
#                                                             the remedy,
#                                                             nothing called;
#      flagged and its index blob; flagged and edited outside the classes,
#      beside an untracked adocs/data/json.py              -> GATE-DONE
#      a second file in each glob class, named outside any narrowing of the
#      class to the first file's name, each flag in turn and edited, by ref
#      and --message                                       -> GATE-FAILED naming
#                                                             each (S415)
#      every name this checkout's index holds in the classes, all flagged
#      and edited, by ref and --message, with each flag     -> GATE-FAILED naming
#                                                             each (S417)
#
# The small remainders of S400, S405, in the seventh sandbox after case 64:
#
#  71. a `Log |` path git holds as a symbolic link, to the log and to no file,
#      --message and by ref                                -> GATE-FAILED each in
#                                                             each mode's words;
#      a directory whose first entry is a link             -> GATE-FAILED as
#                                                             before S405;
#      a link at <ref>, HEAD on the commit before it, by ref
#                                                          -> GATE-FAILED naming
#                                                             it as <ref> holds
#                                                             it (S408)
#  72. the gate sent INT, TERM or HUP mid-suite, to its process group, and
#      TERM to it alone                                    -> its status 128 + n,
#                                                             one marker naming
#                                                             the signal, no
#                                                             bench; a caller
#                                                             stopped by the INT;
#      TERM, its stderr read apart from its stdout         -> the marker on stderr
#                                                             alone (S408);
#      INT, the gate's stderr closed                       -> the gate and its
#                                                             caller stopped by
#                                                             the signal (S408)
#  73. the parent built for --build-parent past the deadline between two
#      probes                                              -> GATE-DONE; a binary
#      answering after the deadline and before twice it    -> GATE-FAILED naming
#                                                             the deadline
#
# Usage: test_gate_script.sh <gate.sh>
#        [all|base|sizes|numbers|refs|standing|stamps|table|overrides|tree|links|
#         probe|stops|untracked|strays|inputs|doctest|adocs|names|names2|
#         names3|names4]
#
# Twenty-one ctest entries share this file, each under the fast label's 60 s
# limit: `base` runs cases 1 to 8, 10 to 17, 75, 21 to 28 and 9, `sizes` 18 to
# 20, 29, 36 and 37, `numbers` 30 to 35, `refs` 38 to 43, `standing` the
# sixth sandbox and cases 48, 45, 46, 49 and 50, `stamps` 44, `table` 47, 52,
# 54 and 55, `overrides` 51, 53 and 56, `tree` 57 to 59, 63 and 64, `links`
# 62 and 71, `probe` 60 and 61, `stops` 72 and 73, `untracked` 65, `strays` 66
# and 67, `inputs` 68 and 70, `doctest` 69, `adocs` 74 but its four rows by
# the tree's names, which `names`, `names2`, `names3` and `names4` run, one
# each, each part keeping its cases' order (S405 split `tree` into `tree`,
# `probe` and `stops`; S408 split
# `links` from `tree` and the eighth sandbox's cases five ways, each part to
# hold under half its limit at nice 10 beside a nice-0 load that fills the
# machine; S415 split `base` four ways and `standing` four ways, each part to
# end inside its limit there; S417 put its four rows of 74 in parts of their
# own), with the helpers they borrow from the cases
# before them -- `write_log`, `block`, `called` and `whole_chain` -- defined
# in all twenty-one. `stamps`, `table` and `overrides` make the history cases
# 45 and 46 leave, by those cases' own commands, where they do not run them.
# `all`, the default, runs every case, as the mutant sets did up to S408's;
# S415's and S417's run each part. An unknown part is refused.

set -uo pipefail

# The caller's repository stays out (S418): every variable git lists as naming
# a repository is cleared before anything here runs git. DEV_MANUAL.md, "Test".
unset $(git rev-parse --local-env-vars)
# And none of the caller's git configuration (S420): no global and no system
# file, for git here and in every program this starts. DEV_MANUAL.md, "Test".
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1

gate_script="${1:?path to gate.sh}"
part="${2:-all}"
failures=0

case "$part" in
  all | base | sizes | numbers | refs | standing | stamps | table | overrides | tree | links | probe | stops | \
    untracked | strays | inputs | doctest | adocs | names | names2 | names3 | names4) ;;
  *)
    echo "FAIL: part [$part] is none of all, base, sizes, numbers, refs, standing, stamps, table, overrides, tree, links, probe, stops, untracked, strays, inputs, doctest, adocs, names, names2, names3, names4" >&2
    exit 1
    ;;
esac

fail()
{
  echo "FAIL: $*" >&2
  failures=$((failures + 1))
}

if [[ ! -r "$gate_script" ]]; then
  echo "FAIL: no script at $gate_script" >&2
  exit 1
fi

tmp="$(mktemp -d "${TMPDIR:-/tmp}/chesso-gate-smoke.XXXXXX")"
trap 'rm -rf "$tmp"' EXIT

mkdir -p "$tmp/stub" "$tmp/repo/tools" "$tmp/repo/src" "$tmp/repo/build/src" \
         "$tmp/repo/docs"

# The utilities the gate reaches for, linked in by name. git is real: the gate
# reads a commit's message and its touched paths, which is the half of its
# logic a stub would hide. python3 is real too, since S359: the gate runs
# tools/ledger.py, and cases 44 to 49 hold plan.md to what it prints.
for util in bash sh dirname basename mkdir rm cat chmod grep sed cut head tail \
            printf git env tr wc python3; do
  path="$(command -v "$util")" || { echo "FAIL: no $util on this machine" >&2; exit 1; }
  ln -s "$path" "$tmp/stub/$util"
done

cp "$gate_script" "$tmp/repo/tools/gate.sh"
chmod +x "$tmp/repo/tools/gate.sh"

# The suite the gate runs, stubbed: green by default, and every call recorded
# in calls.log with its arguments, so a case can ask what the gate ran and in
# what order (S362, 2026-12-01_tools_methods-F03 -- until then every stub was
# a bare `exit 0`, and the test passed on a gate.sh with the whole TESTS
# command deleted). A file under $tmp/red turns one call red:
#
#   cmake_build, cmake_build-tune   `cmake --build <dir>` exits 2
#   ctest_build, ctest_build-tune   `ctest --test-dir <dir>` exits 8
#   empty_build, empty_build-tune   that ctest selects no test: it prints what
#                                   ctest prints and exits 0, or 8 under
#                                   `--no-tests=error`, as ctest does
#   clang_format                    `clang-format.sh` exits 1
calls="$tmp/calls.log"
mkdir -p "$tmp/red"
cat > "$tmp/stub/cmake" << STUB
#!/bin/sh
echo "cmake \$*" >> "$calls"
case "\$* " in
  *"--build build "*) [ -e "$tmp/red/cmake_build" ] && exit 2 ;;
  *"--build build-tune "*) [ -e "$tmp/red/cmake_build-tune" ] && exit 2 ;;
esac
exit 0
STUB
cat > "$tmp/stub/ctest" << STUB
#!/bin/sh
echo "ctest \$*" >> "$calls"
case "\$* " in
  *"--test-dir build "*) dir=build ;;
  *"--test-dir build-tune "*) dir=build-tune ;;
  *) dir=none ;;
esac
[ -e "$tmp/red/ctest_\$dir" ] && exit 8
if [ -e "$tmp/red/empty_\$dir" ]; then
  echo "No tests were found!!!"
  case "\$* " in *" --no-tests=error "*) exit 8 ;; esac
fi
exit 0
STUB
cat > "$tmp/repo/clang-format.sh" << STUB
#!/bin/sh
echo "clang-format.sh \$*" >> "$calls"
[ -e "$tmp/red/clang_format" ] && exit 1
exit 0
STUB
chmod +x "$tmp/stub/cmake" "$tmp/stub/ctest" "$tmp/repo/clang-format.sh"

# The two caches the gate reads before the suite (S362, F10): `build` Release
# with CHESSO_TUNE off, `build-tune` Release with it on, each configured from
# the repository it sits in. Only the lines the gate reads; a case that bends
# one rewrites it and puts it back. `-` writes an empty CHESSO_TUNE.
set_cache()
{
  # set_cache <repo> <dir> <build type> <CHESSO_TUNE value> [source directory]
  local tune="$4"
  [[ "$tune" == "-" ]] && tune=""
  mkdir -p "$1/$2"
  printf '# This is the CMakeCache file.\nCMAKE_BUILD_TYPE:STRING=%s\nCHESSO_TUNE:BOOL=%s\nCMAKE_HOME_DIRECTORY:INTERNAL=%s\n' \
    "$3" "$tune" "${5:-$1}" > "$1/$2/CMakeCache.txt"
}
set_cache "$tmp/repo" build Release OFF
set_cache "$tmp/repo" build-tune Release ON

# The binary. `bench` is reached over stdin, so the stub reads its input away
# and prints the eight bestmove lines and the signature, which is the shape
# `bench_of` parses. It records its call too: a `chesso bench` line in
# calls.log is the signature being read.
set_bench()
{
  if [[ "$1" == "none" ]]; then
    printf '#!/bin/sh\ncat > /dev/null\necho "chesso bench" >> "%s"\necho "bestmove e2e4"\n' \
      "$calls" > "$tmp/repo/build/src/chesso"
  else
    printf '#!/bin/sh\ncat > /dev/null\necho "chesso bench" >> "%s"\necho "bestmove e2e4"\necho "%s nodes 999 nps"\n' \
      "$calls" "$1" > "$tmp/repo/build/src/chesso"
  fi
  chmod +x "$tmp/repo/build/src/chesso"
}
set_bench 12345

git -C "$tmp/repo" init -q
git -C "$tmp/repo" config user.email smoke@example.invalid
git -C "$tmp/repo" config user.name smoke

commit()
{
  # commit <message> [path ...]
  local message="$1"
  shift

  for path in "$@"; do
    echo "$RANDOM $path" >> "$tmp/repo/$path"
    git -C "$tmp/repo" add "$path"
  done

  git -C "$tmp/repo" commit -q --allow-empty -m "$message"
}

run_gate()
{
  run_gate_in "$tmp/repo" "$@"
}

run_gate_in()
{
  # run_gate_in <repo> [gate arguments ...]
  local repo="$1"
  shift
  : > "$calls"
  (
    cd "$repo" || exit 127
    export PATH="$tmp/stub"
    ./tools/gate.sh "$@"
  ) > "$tmp/out.txt" 2>&1
  echo $?
}

show()
{
  echo "--- out.txt ---" >&2
  sed 's/^/    /' "$tmp/out.txt" >&2
  echo "--- end ---" >&2
}

done_markers()   { grep -c 'GATE-DONE'   "$tmp/out.txt"; }
failed_markers() { grep -c 'GATE-FAILED' "$tmp/out.txt"; }

# The spelling the gate prints a path under its checkout in (S418). The gate
# takes its checkout from `cd` and `pwd`, run from the directory the case
# started it in, and bash spells that as the case reached it, a link kept,
# with empty and `.` components dropped and each `..` taking the component
# before it, but for a path that starts with exactly two slashes, which bash
# keeps. mktemp spells $tmp as TMPDIR is spelled, so a TMPDIR ending in a
# slash or holding two gives $tmp two. The rule is applied here to the text,
# apart from the gate's `cd` and `pwd`; an absolute path is assumed, as TMPDIR
# gives one. A `..` after a symbolic link is not supported, as a relative
# TMPDIR is not: there the logical path can name no directory, and bash's
# `cd` falls back to the physical one, which this rule does not follow.
lexical_path()
{
  local rest="$1" part out=""
  while [[ -n "$rest" ]]; do
    part="${rest%%/*}"
    if [[ "$rest" == */* ]]; then
      rest="${rest#*/}"
    else
      rest=""
    fi
    case "$part" in
      "" | .) ;;
      ..) out="${out%/*}" ;;
      *) out="$out/$part" ;;
    esac
  done
  [[ "$1" == //* && "$1" != ///* ]] && out="/$out"
  echo "${out:-/}"
}

# The root of the ancestry, so cases 5 and 6 have a parent to read.
commit "root

Bench: 12345
Co-Authored-By: nobody <nobody@example.invalid>" src/a.cpp

# Cases 1 to 43 run under `all` and, since S415, four parts -- `base`, `sizes`,
# `numbers` and `refs`, each case in one -- and the helpers among them that
# cases 44 on borrow are defined outside these `if`s, under every part.
if [[ "$part" == all || "$part" == base ]]; then

# 1. A matching Bench line over a src/ change.
commit "a functional change

Bench: 12345
Co-Authored-By: nobody <nobody@example.invalid>" src/b.cpp
status="$(run_gate)"
if [[ "$status" -ne 0 ]]; then
  fail "1: matching Bench line exited $status"; show
fi
if [[ "$(done_markers)" -ne 1 || "$(failed_markers)" -ne 0 ]]; then
  fail "1: expected exactly one GATE-DONE"; show
fi
if ! grep -q 'GATE-DONE 12345' "$tmp/out.txt"; then
  fail "1: GATE-DONE does not carry the total"; show
fi

# 2. The same, with the previous signature left in the message: the case the
#    accepts asks to be observed red, and the reason the gate exists.
commit "a functional change carrying a stale signature

Bench: 12344
Co-Authored-By: nobody <nobody@example.invalid>" src/c.cpp
status="$(run_gate)"
if [[ "$status" -eq 0 ]]; then
  fail "2: a stale Bench line exited 0"; show
fi
if [[ "$(failed_markers)" -ne 1 ]]; then
  fail "2: expected exactly one GATE-FAILED, got $(failed_markers)"; show
fi
if ! grep -q '12344' "$tmp/out.txt" || ! grep -q '12345' "$tmp/out.txt"; then
  fail "2: the marker does not name both numbers"; show
fi

# Amended to the total the binary benches, which is what a developer does when
# the gate refuses -- red, then green, on the same commit. It also keeps the
# ancestry consistent for cases 5 and 6, whose parent walk reads the nearest
# `Bench:` line and would otherwise read this rejected one.
git -C "$tmp/repo" commit -q --amend -m "a functional change, signature corrected

Bench: 12345
Co-Authored-By: nobody <nobody@example.invalid>"
status="$(run_gate)"
if [[ "$status" -ne 0 ]]; then
  fail "2: the amended commit did not go green, exited $status"; show
fi

# 3. src/ touched, no line at all.
commit "a functional change with no signature at all" src/d.cpp
status="$(run_gate)"
if [[ "$status" -eq 0 ]]; then
  fail "3: a missing signature exited 0"; show
fi
if [[ "$(failed_markers)" -ne 1 ]]; then
  fail "3: expected exactly one GATE-FAILED"; show
fi

git -C "$tmp/repo" commit -q --amend -m "a functional change with its signature

Bench: 12345
Co-Authored-By: nobody <nobody@example.invalid>"

# 4. Documentation only: nothing under src/ moved, so nothing is owed.
commit "a documentation change" docs/manual.md
status="$(run_gate)"
if [[ "$status" -ne 0 ]]; then
  fail "4: a docs-only commit exited $status"; show
fi
if [[ "$(done_markers)" -ne 1 ]]; then
  fail "4: expected exactly one GATE-DONE"; show
fi

# 5. `No functional change` where the binary agrees with the ancestry.
commit "a rename that changes no search line

No functional change
Co-Authored-By: nobody <nobody@example.invalid>" src/e.cpp
status="$(run_gate)"
if [[ "$status" -ne 0 ]]; then
  fail "5: a true 'No functional change' exited $status"; show
fi
if [[ "$(done_markers)" -ne 1 ]]; then
  fail "5: expected exactly one GATE-DONE"; show
fi

# 6. The same claim against a binary that no longer benches the parent's total
#    -- a change that was thought neutral and was not. INV-6's whole point.
set_bench 11111
status="$(run_gate)"
if [[ "$status" -eq 0 ]]; then
  fail "6: a false 'No functional change' exited 0"; show
fi
if [[ "$(failed_markers)" -ne 1 ]]; then
  fail "6: expected exactly one GATE-FAILED"; show
fi
if ! grep -q '11111' "$tmp/out.txt" || ! grep -q '12345' "$tmp/out.txt"; then
  fail "6: the marker does not name both numbers"; show
fi
set_bench 12345

# 7. Both lines at once: the message contradicts itself and the gate does not
#    pick a winner.
commit "a change that claims both things

Bench: 12345
No functional change
Co-Authored-By: nobody <nobody@example.invalid>" src/f.cpp
status="$(run_gate)"
if [[ "$status" -eq 0 ]]; then
  fail "7: a message carrying both lines exited 0"; show
fi
if [[ "$(failed_markers)" -ne 1 ]]; then
  fail "7: expected exactly one GATE-FAILED"; show
fi

# 8. A binary that prints no signature at all -- a `bench` that regressed, or a
#    build that is not this engine. One marker, not a bare shell error.
set_bench none
commit "a functional change

Bench: 12345
Co-Authored-By: nobody <nobody@example.invalid>" src/g.cpp
status="$(run_gate)"
if [[ "$status" -eq 0 ]]; then
  fail "8: a binary with no signature line exited 0"; show
fi
if [[ "$(failed_markers)" -ne 1 ]]; then
  fail "8: expected exactly one GATE-FAILED, got $(failed_markers)"; show
fi
if ! grep -q "GATE-FAILED.*nodes" "$tmp/out.txt"; then
  fail "8: the marker does not say the signature line is missing"; show
fi
set_bench 12345

# 10. `No functional change` over an ancestry that carries no `Bench:` line at
#     all -- a history from before DEC-140, which is the situation
#     `--build-parent` exists for. A second repository, because the one above
#     has carried a `Bench:` line since its root commit.
#
#     This is the case the S189 fast check found missing: the parent walk had
#     no `|| true`, so with no match `grep` exited 1, `pipefail` failed the
#     assignment and errexit killed the script one line above the message
#     written for it -- the generic `GATE-FAILED: exited 1` on the one path
#     that most needs to say what to do next.
mkdir -p "$tmp/repo2/tools" "$tmp/repo2/src" "$tmp/repo2/build/src"
cp "$gate_script" "$tmp/repo2/tools/gate.sh"
chmod +x "$tmp/repo2/tools/gate.sh"
cp "$tmp/repo/clang-format.sh" "$tmp/repo2/clang-format.sh"
cp "$tmp/repo/build/src/chesso" "$tmp/repo2/build/src/chesso"
set_cache "$tmp/repo2" build Release OFF
set_cache "$tmp/repo2" build-tune Release ON

git -C "$tmp/repo2" init -q
git -C "$tmp/repo2" config user.email smoke@example.invalid
git -C "$tmp/repo2" config user.name smoke
echo "before the rule" > "$tmp/repo2/src/old.cpp"
git -C "$tmp/repo2" add src/old.cpp
git -C "$tmp/repo2" commit -q -m "a commit from before DEC-140"
echo "still nothing functional" >> "$tmp/repo2/src/old.cpp"
git -C "$tmp/repo2" add src/old.cpp
git -C "$tmp/repo2" commit -q -m "A change with no ancestor to compare against

No functional change"

(
  cd "$tmp/repo2" || exit 127
  export PATH="$tmp/stub"
  ./tools/gate.sh
) > "$tmp/out.txt" 2>&1
status=$?
if [[ "$status" -eq 0 ]]; then
  fail "10: 'No functional change' with no ancestor signature exited 0"; show
fi
if [[ "$(failed_markers)" -ne 1 ]]; then
  fail "10: expected exactly one GATE-FAILED, got $(failed_markers)"; show
fi
if ! grep -q 'build-parent' "$tmp/out.txt"; then
  fail "10: the marker does not say to re-run with --build-parent"; show
fi
if grep -q 'GATE-FAILED: exited' "$tmp/out.txt"; then
  fail "10: the trap's generic marker won over the specific one"; show
fi

fi

# --- DEC-220's result block, cases 11 to 17 (S233) -------------------------
#
# The evidence a block is checked against: a fastchess log, tracked, whose
# last result block carries the `Results of cand-<sha> vs ref-<sha>` line the
# two shas have to match and every number the block states (S362, F08). The
# shape is fastchess's own: a progress block mid-run, whose numbers are not the
# run's and must not be read as them, then the final block, the `completed -`
# line that names the verdict, and the match's end.
mkdir -p "$tmp/repo/adocs/data"
write_log()
{
  # write_log <path> <cand token> [shape]. The shapes bend the log above its
  # last result, which the gate must not read (S362's fast check):
  #   nocompleted     no `completed -` line at all
  #   earlycompleted  one, but above the last `Results of` line, none below
  #   othershas       the progress block names other shas than the final one
  local shape="${3:-}" early="$2" early_ref=5d6e7f8
  if [[ "$shape" == "othershas" ]]; then
    early=0f0f0f0
    early_ref=e0e0e0e
  fi
  {
    cat << LOG
Started game 1 of 30000 (cand-$early vs ref-$early_ref)
--------------------------------------------------
Results of cand-$early vs ref-$early_ref (8+0.08, 1t, 16MB, noob_3moves.epd):
Elo: 3.10 +/- 6.20, nElo: 4.02 +/- 8.03
LOS: 83.65 %, DrawRatio: 34.69 %, PairsRatio: 1.06
Games: 7000, Wins: 2180, Losses: 2118, Draws: 2702, Points: 3531.0 (50.44 %)
Ptnml(0-2): [300, 820, 1214, 830, 336], WL/DD Ratio: 0.81
LLR: 1.20 (40.8%) (-2.94, 2.94) [0.00, 5.00]
--------------------------------------------------
LOG
    [[ "$shape" != "earlycompleted" ]] || echo "SPRT ([0.00, 5.00]) completed - H1 was accepted"
    cat << LOG
Finished game 14510 (ref-5d6e7f8 vs cand-$2): 1/2-1/2 {Draw by 3-fold repetition}
--------------------------------------------------
Results of cand-$2 vs ref-5d6e7f8 (8+0.08, 1t, 16MB, noob_3moves.epd):
Elo: 5.75 +/- 4.37, nElo: 7.44 +/- 5.65
LOS: 99.50 %, DrawRatio: 34.76 %, PairsRatio: 1.07
Games: 14510, Wins: 4559, Losses: 4319, Draws: 5632, Points: 7375.0 (50.83 %)
Ptnml(0-2): [603, 1695, 2522, 1729, 706], WL/DD Ratio: 0.82
LLR: 2.97 (100.9%) (-2.94, 2.94) [0.00, 5.00]
--------------------------------------------------
LOG
    [[ "$shape" == "nocompleted" || "$shape" == "earlycompleted" ]] \
      || echo "SPRT ([0.00, 5.00]) completed - H1 was accepted"
    echo "Finished match"
    echo "Total Time: 06:49:00 (hours:minutes:seconds)"
  } > "$1"
}
write_log "$tmp/repo/adocs/data/S999_sprt.log" 1a2b3c4
git -C "$tmp/repo" add adocs/data/S999_sprt.log
git -C "$tmp/repo" commit -q -m "the run log a block points at"

# The six lines, as DEC-220 states them, built one at a time so a case can
# drop, bend or repeat exactly one of them.
line_SPRT="SPRT | cand 1a2b3c4 vs ref 5d6e7f8, 8+0.08, Hash=16, noob_3moves.epd, {0, 5} nElo"
line_Elo="Elo | 5.75 +/- 4.37, nElo 7.44 +/- 5.65"
line_LLR="LLR | 2.97 (-2.94, 2.94) -> H1"
line_Games="Games | N: 14510 W: 4559 L: 4319 D: 5632, Ptnml [603, 1695, 2522, 1729, 706]"
line_Wall="Wall | 6 h 49 m, 2129.6 games/h, forfeits 0"
line_Log="Log | adocs/data/S999_sprt.log"

# block [skip] [extra] -- the whole block, minus one line by name, plus one
# raw line. A verdict-closing commit touches no src/, so these carry no
# signature and the docs-only path is the one under test.
block()
{
  local skip="${1:-}"
  local extra="${2:-}"
  local name value
  echo "Record S999's verdict"
  echo ""
  for name in SPRT Elo LLR Games Wall Log; do
    [[ "$name" == "$skip" ]] && continue
    eval "value=\$line_$name"
    echo "$value"
  done
  [[ -n "$extra" ]] && echo "$extra"
  echo "Co-Authored-By: nobody <nobody@example.invalid>"
}

if [[ "$part" == all || "$part" == base ]]; then

# 11. The whole block over its own log. The commit touches no src/, so the
#     `Bench:` half is not owed and the block check is the only thing between
#     it and GATE-DONE -- which also shows the check runs before the early
#     exit the no-src/ path takes.
commit "$(block)" docs/manual.md
status="$(run_gate)"
if [[ "$status" -ne 0 ]]; then
  fail "11: a whole block over its own log exited $status"; show
fi
if [[ "$(done_markers)" -ne 1 || "$(failed_markers)" -ne 0 ]]; then
  fail "11: expected exactly one GATE-DONE"; show
fi
if ! grep -q 'SPRT block checked: cand 1a2b3c4 vs ref 5d6e7f8' "$tmp/out.txt"; then
  fail "11: the gate does not say it checked the block"; show
fi

# 12. One line missing. Each of the six in turn, because a loop that checks
#     only the first would not notice a name misspelled in the script.
for missing in SPRT Elo LLR Games Wall Log; do
  # Dropping `SPRT |` drops the trigger with it, so that one is tested by
  # replacing the line rather than removing it.
  if [[ "$missing" == "SPRT" ]]; then
    git -C "$tmp/repo" commit -q --amend \
      -m "$(block SPRT "SPRT | cand 1a2b3c4 vs ref 5d6e7f8")"
  else
    git -C "$tmp/repo" commit -q --amend -m "$(block "$missing")"
  fi
  status="$(run_gate)"
  if [[ "$status" -eq 0 ]]; then
    fail "12/$missing: a block missing its '$missing |' line exited 0"; show
  fi
  if [[ "$(failed_markers)" -ne 1 ]]; then
    fail "12/$missing: expected exactly one GATE-FAILED"; show
  fi
  if ! grep -q "$missing |" "$tmp/out.txt"; then
    fail "12/$missing: the marker does not name the line"; show
  fi
done

# 13. One line bent out of shape: an LLR outcome that is not one of the three.
git -C "$tmp/repo" commit -q --amend -m "$(block LLR "LLR | 2.97 (-2.94, 2.94) -> YES")"
status="$(run_gate)"
if [[ "$status" -eq 0 ]]; then
  fail "13: a malformed LLR line exited 0"; show
fi
if [[ "$(failed_markers)" -ne 1 ]]; then
  fail "13: expected exactly one GATE-FAILED"; show
fi
if ! grep -q "shape" "$tmp/out.txt" || ! grep -q "LLR |" "$tmp/out.txt"; then
  fail "13: the marker does not say the LLR line is out of shape"; show
fi

# 14. One line twice. Two `Games |` lines and the block stops meaning one run.
git -C "$tmp/repo" commit -q --amend -m "$(block "" "$line_Games")"
status="$(run_gate)"
if [[ "$status" -eq 0 ]]; then
  fail "14: a repeated Games line exited 0"; show
fi
if [[ "$(failed_markers)" -ne 1 ]]; then
  fail "14: expected exactly one GATE-FAILED"; show
fi

# 15. The shas the block claims are not the shas the log recorded -- the case
#     DEC-220 names, and the one a copy-pasted block from the previous verdict
#     lands in.
line_SPRT="SPRT | cand deadbee vs ref 5d6e7f8, 8+0.08, Hash=16, noob_3moves.epd, {0, 5} nElo"
git -C "$tmp/repo" commit -q --amend -m "$(block)"
status="$(run_gate)"
if [[ "$status" -eq 0 ]]; then
  fail "15: a block whose shas are not the log's exited 0"; show
fi
if [[ "$(failed_markers)" -ne 1 ]]; then
  fail "15: expected exactly one GATE-FAILED"; show
fi
if ! grep -q 'deadbee' "$tmp/out.txt" || ! grep -q '1a2b3c4' "$tmp/out.txt"; then
  fail "15: the marker does not name both the claimed and the recorded sha"; show
fi
line_SPRT="SPRT | cand 1a2b3c4 vs ref 5d6e7f8, 8+0.08, Hash=16, noob_3moves.epd, {0, 5} nElo"

# 16. The log the block names is untracked, then absent. Untracked first: the
#     file is there and the run happened, and the evidence still is not in the
#     repository, which is the whole point of naming it.
cp "$tmp/repo/adocs/data/S999_sprt.log" "$tmp/repo/adocs/data/S998_sprt.log"
line_Log="Log | adocs/data/S998_sprt.log"
git -C "$tmp/repo" commit -q --amend -m "$(block)"
status="$(run_gate)"
if [[ "$status" -eq 0 ]]; then
  fail "16: an untracked log exited 0"; show
fi
if [[ "$(failed_markers)" -ne 1 ]] || ! grep -q 'not tracked' "$tmp/out.txt"; then
  fail "16: expected one GATE-FAILED saying the log is not tracked"; show
fi
rm -f "$tmp/repo/adocs/data/S998_sprt.log"
status="$(run_gate)"
if [[ "$status" -eq 0 ]]; then
  fail "16: an absent log exited 0"; show
fi
if [[ "$(failed_markers)" -ne 1 ]] || ! grep -q 'S998_sprt.log' "$tmp/out.txt"; then
  fail "16: expected one GATE-FAILED naming the missing log"; show
fi
line_Log="Log | adocs/data/S999_sprt.log"

# 17. The same commit with the block removed: a message with no `SPRT |` line
#     takes exactly the path it took before S233, and the gate says nothing
#     about blocks. This is the unaffected-path case in the suite; the
#     twenty-message replay in the step file is the wider proof.
git -C "$tmp/repo" commit -q --amend -m "Record S999's verdict

Co-Authored-By: nobody <nobody@example.invalid>"
status="$(run_gate)"
if [[ "$status" -ne 0 ]]; then
  fail "17: a message with no SPRT line exited $status"; show
fi
if [[ "$(done_markers)" -ne 1 || "$(failed_markers)" -ne 0 ]]; then
  fail "17: expected exactly one GATE-DONE"; show
fi
if grep -q 'SPRT block' "$tmp/out.txt"; then
  fail "17: the gate checked a block that is not there"; show
fi

# 75. A whole block whose shas are eight digits, over a log that names its
#     sides so, as fastchess.sh did from 2026-12-10 until S451 asked git for
#     seven: the block copies the log's names, and the gate accepts them.
write_log "$tmp/repo/adocs/data/S451_eight_sprt.log" 1a2b3c4d
sed -i.bak 's/ref-5d6e7f8\([^0-9a-f]\)/ref-5d6e7f80\1/g' "$tmp/repo/adocs/data/S451_eight_sprt.log"
rm -f "$tmp/repo/adocs/data/S451_eight_sprt.log.bak"
git -C "$tmp/repo" add adocs/data/S451_eight_sprt.log
git -C "$tmp/repo" commit -q -m "a run log naming its sides by eight digits"
line_SPRT="SPRT | cand 1a2b3c4d vs ref 5d6e7f80, 8+0.08, Hash=16, noob_3moves.epd, {0, 5} nElo"
line_Log="Log | adocs/data/S451_eight_sprt.log"
commit "$(block)" docs/manual.md
status="$(run_gate)"
if ! grep -q '^Results of cand-1a2b3c4d vs ref-5d6e7f80 ' "$tmp/repo/adocs/data/S451_eight_sprt.log"; then
  fail "75 precondition: the log does not name its sides by eight digits"
elif [[ "$status" -ne 0 || "$(done_markers)" -ne 1 || "$(failed_markers)" -ne 0 ]]; then
  fail "75: a whole block with eight-digit shas over its own log exited $status"; show
elif ! grep -q 'SPRT block checked: cand 1a2b3c4d vs ref 5d6e7f80' "$tmp/out.txt"; then
  fail "75: the gate does not say it checked the eight-digit block"; show
fi
line_SPRT="SPRT | cand 1a2b3c4 vs ref 5d6e7f8, 8+0.08, Hash=16, noob_3moves.epd, {0, 5} nElo"
line_Log="Log | adocs/data/S999_sprt.log"

fi

if [[ "$part" == all || "$part" == sizes ]]; then

# 18. A commit adding a file over 20 MB is refused by name and size before
#     the suite runs (DEC-235, S241). 21000000 bytes is over 20 MiB.
head -c 21000000 /dev/zero > "$tmp/repo/docs/big_report.txt"
commit "a documentation change carrying a 21 MB report" docs/big_report.txt
status="$(run_gate)"
if [[ "$status" -eq 0 ]]; then
  fail "18: a 21 MB file exited 0"; show
fi
if [[ "$(failed_markers)" -ne 1 || "$(done_markers)" -ne 0 ]]; then
  fail "18: expected exactly one GATE-FAILED and no GATE-DONE"; show
fi
if ! grep -q 'docs/big_report.txt' "$tmp/out.txt" || ! grep -q '2100' "$tmp/out.txt"; then
  fail "18: the marker does not name the file and its size"; show
fi

# 19. The same commit with the file under the line passes: the line is on the
#     blob's size, not on the path.
head -c 19000000 /dev/zero > "$tmp/repo/docs/big_report.txt"
git -C "$tmp/repo" add docs/big_report.txt
git -C "$tmp/repo" commit -q --amend --no-edit
status="$(run_gate)"
if [[ "$status" -ne 0 ]]; then
  fail "19: a 19 MB file exited $status"; show
fi
if [[ "$(done_markers)" -ne 1 ]]; then
  fail "19: expected exactly one GATE-DONE"; show
fi

# 20. Message mode reads the staged tree: the 21 MB file staged and not yet
#     committed is refused the same way. Unstaged and removed afterwards so
#     the static case below sees the tree it expects.
head -c 21000000 /dev/zero > "$tmp/repo/docs/staged_report.txt"
git -C "$tmp/repo" add docs/staged_report.txt
printf 'a documentation change, staged\n' > "$tmp/message.txt"
status="$(run_gate --message "$tmp/message.txt")"
git -C "$tmp/repo" rm -q --cached docs/staged_report.txt
rm -f "$tmp/repo/docs/staged_report.txt"
if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 ]]; then
  fail "20: a staged 21 MB file was not refused"; show
fi
if ! grep -q 'docs/staged_report.txt' "$tmp/out.txt"; then
  fail "20: the marker does not name the staged file"; show
fi

fi

if [[ "$part" == all || "$part" == base ]]; then

# --- A working-tree candidate, cases 21 to 24 (S256) -----------------------
#
# fastchess.sh names a candidate played from a dirty tree `cand-<HEAD>+<hex>`,
# the hex the start of the blob id of the diff it saved. The block carries the
# same token, and the gate accepts it only when the tree under test holds a
# file under adocs/data/ with that blob id -- the diff is the half of the
# candidate HEAD does not say. S055's log could carry no sha at all.
printf 'diff --git a/src/x.cpp b/src/x.cpp\n--- a/src/x.cpp\n+++ b/src/x.cpp\n' \
  > "$tmp/repo/adocs/data/S997_candidate.diff"
wt_blob="$(git -C "$tmp/repo" hash-object --no-filters adocs/data/S997_candidate.diff)"
wt_hex="${wt_blob:0:12}"
write_log "$tmp/repo/adocs/data/S997_sprt.log" "1a2b3c4+$wt_hex"
git -C "$tmp/repo" add adocs/data/S997_sprt.log adocs/data/S997_candidate.diff
git -C "$tmp/repo" commit -q -m "a working-tree run's log and its diff"
line_SPRT="SPRT | cand 1a2b3c4+$wt_hex vs ref 5d6e7f8, 8+0.08, Hash=16, noob_3moves.epd, {0, 5} nElo"
line_Log="Log | adocs/data/S997_sprt.log"

# 21. The whole block, the token in it, over its log and a tracked diff whose
#     blob id the token names                              -> GATE-DONE
commit "$(block)" docs/manual.md
status="$(run_gate)"
if [[ "$status" -ne 0 || "$(done_markers)" -ne 1 ]]; then
  fail "21: a working-tree block over its log and its diff exited $status"; show
fi
if ! grep -q "SPRT block checked: cand 1a2b3c4+$wt_hex vs ref 5d6e7f8" "$tmp/out.txt" \
   || ! grep -q 'adocs/data/S997_candidate.diff' "$tmp/out.txt"; then
  fail "21: the gate does not say it checked the block and which diff it found"; show
fi

# 22. The same block with the diff gone from the tree: the token names a
#     candidate nothing in the repository can rebuild      -> GATE-FAILED
git -C "$tmp/repo" rm -q adocs/data/S997_candidate.diff
git -C "$tmp/repo" commit -q --amend --no-edit
status="$(run_gate)"
if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 ]]; then
  fail "22: a token whose diff is not in the tree was not refused"; show
fi
if ! grep -q "$wt_hex" "$tmp/out.txt"; then
  fail "22: the marker does not name the diff's blob id"; show
fi

# 23. Message mode reads the staged tree: the diff staged, not committed, is
#     found, and the block passes before the commit exists.
printf 'diff --git a/src/x.cpp b/src/x.cpp\n--- a/src/x.cpp\n+++ b/src/x.cpp\n' \
  > "$tmp/repo/adocs/data/S997_candidate.diff"
git -C "$tmp/repo" add adocs/data/S997_candidate.diff
block > "$tmp/message.txt"
status="$(run_gate --message "$tmp/message.txt")"
if [[ "$status" -ne 0 || "$(done_markers)" -ne 1 ]]; then
  fail "23: a staged diff was not found in --message mode (exit $status)"; show
fi
git -C "$tmp/repo" commit -q -m "the diff back in the tree"

# 24. The `+` is a literal, not a regex quantifier. A log recording
#     `cand-1a2b3c44<hex>` is another candidate, and an unescaped `+` in the
#     pattern would read `1a2b3c4+` as "one or more 4s" and pass it.
sed -i.bak "s/cand-1a2b3c4+$wt_hex/cand-1a2b3c44$wt_hex/" "$tmp/repo/adocs/data/S997_sprt.log"
rm -f "$tmp/repo/adocs/data/S997_sprt.log.bak"
git -C "$tmp/repo" add adocs/data/S997_sprt.log
git -C "$tmp/repo" commit -q -m "$(block)"
status="$(run_gate)"
if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 ]]; then
  fail "24: a log naming cand-1a2b3c44<hex> passed a block naming cand 1a2b3c4+<hex>"; show
fi
line_SPRT="SPRT | cand 1a2b3c4 vs ref 5d6e7f8, 8+0.08, Hash=16, noob_3moves.epd, {0, 5} nElo"
line_Log="Log | adocs/data/S999_sprt.log"

fi

# --- The suite itself, cases 25 to 28 (S362, F03) ---------------------------
#
# What the gate called, one token per line of calls.log: `build:<dir>` for
# `cmake --build <dir>`, `test:<dir>` for `ctest --test-dir <dir>` -- with
# `,no-label` when it lacks `-L fast` and `,no-tests-pass` when it lacks
# `--no-tests=error` -- `format` for `clang-format.sh --check`, `bench` for the
# signature being read, and the raw line for anything else.
called()
{
  local line dir out=""
  while IFS= read -r line; do
    case "$line " in
      "cmake --build build "*) out="$out build:build" ;;
      "cmake --build build-tune "*) out="$out build:build-tune" ;;
      "ctest "*)
        dir="?"
        case "$line " in
          *" --test-dir build "*) dir=build ;;
          *" --test-dir build-tune "*) dir=build-tune ;;
        esac
        case "$line " in *" -L fast "*) ;; *) dir="$dir,no-label" ;; esac
        case "$line " in *" --no-tests=error "*) ;; *) dir="$dir,no-tests-pass" ;; esac
        out="$out test:$dir"
        ;;
      "clang-format.sh --check "*) out="$out format" ;;
      "chesso bench "*) out="$out bench" ;;
      *) out="$out [$line]" ;;
    esac
  done < "$calls"
  echo "${out# }"
}
whole_chain="build:build test:build build:build-tune test:build-tune format bench"

if [[ "$part" == all || "$part" == base ]]; then

# 25. The TESTS rule's chain, whole and in order, then the signature: both
#     directories built, both tested under the fast label with
#     `--no-tests=error`, the format check, and only then the binary's bench.
#     This is also the precondition of every red case after it: the same
#     commit, with every stub green, goes green.
commit "a functional change the suite cases start from

Bench: 12345
Co-Authored-By: nobody <nobody@example.invalid>" src/h.cpp
status="$(run_gate)"
if [[ "$status" -ne 0 || "$(done_markers)" -ne 1 ]]; then
  fail "25: the green commit the suite cases start from exited $status"; show
fi
if [[ "$(called)" != "$whole_chain" ]]; then
  fail "25: the gate called [$(called)], not [$whole_chain]"; show
fi

# 26. Each command of the chain red in turn. The gate stops on it, ends with
#     its one marker for the suite, and never reads the signature. Without
#     the `|| fail` a red `&&` list does not stop the script under `set -e`,
#     and with the command deleted the gate goes green; both are red here
#     (G01 and G02 in adocs/data/S362_script_mutants.py).
for red in cmake_build ctest_build cmake_build-tune ctest_build-tune clang_format; do
  : > "$tmp/red/$red"
  status="$(run_gate)"
  rm -f "$tmp/red/$red"
  case "$red" in
    cmake_*) token="build:${red#cmake_}" ;;
    ctest_*) token="test:${red#ctest_}" ;;
    *) token="format" ;;
  esac
  if [[ "$status" -eq 0 ]]; then
    fail "26/$red: a red $token exited 0"; show
  fi
  if [[ "$(failed_markers)" -ne 1 || "$(done_markers)" -ne 0 ]] \
     || ! tail -n 1 "$tmp/out.txt" | grep -q '^GATE-FAILED: TESTS rule command failed'; then
    fail "26/$red: expected one GATE-FAILED for the suite as the last line"; show
  fi
  case " $(called) " in
    *" $token "*) ;;
    *) fail "26/$red: the gate never called $token, so its red did not stop it: [$(called)]" ;;
  esac
  case " $(called) " in
    *" bench "*) fail "26/$red: the signature was read after a red $token: [$(called)]" ;;
  esac
done

# 27. A fast label that selects nothing, in each directory in turn. ctest
#     prints "No tests were found!!!" and exits 0 unless told otherwise, so the
#     precondition is that the stub does exactly that without the flag, and
#     the gate is red only because it passes `--no-tests=error` (F10).
for dir in build build-tune; do
  : > "$tmp/red/empty_$dir"
  if ! PATH="$tmp/stub" ctest --test-dir "$dir" -L fast > /dev/null; then
    fail "27/$dir precondition: an empty label without --no-tests=error is already red"
  fi
  status="$(run_gate)"
  rm -f "$tmp/red/empty_$dir"
  if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 ]]; then
    fail "27/$dir: a fast label that selects nothing went green, exit $status"; show
  fi
  case " $(called) " in
    *" bench "*) fail "27/$dir: the signature was read over an empty label: [$(called)]" ;;
  esac
done

# 28. What the two directories are, read before the suite (F10): `build`
#     Release with CHESSO_TUNE off, `build-tune` Release with it on, both
#     configured from this repository. Each bent cache is refused by directory
#     with nothing called, and put back; case 25 is the precondition. The rows
#     are `<dir> <build type> <CHESSO_TUNE> <source> <expected>`, `-` for an
#     empty CHESSO_TUNE (S362's fast check: an unreadable value read as on
#     passed), and <source> one of: here, this repository's own path; link, the
#     same reached through a symlink, which is this checkout and goes green;
#     other, another checkout's (repo2's), whose tree the suite would build and
#     bench instead of this one; gone, a path that no longer exists. CMake reads
#     `1` as on, so that row is the tune build it is and goes green.
ln -s "$tmp/repo" "$tmp/repo_link"
for row in "build Debug OFF here red" "build RelWithDebInfo OFF here red" \
           "build Release ON here red" "build-tune Release OFF here red" \
           "build-tune Debug ON here red" "build-tune missing - here red" \
           "build-tune Release - here red" "build-tune Release IGNORE here red" \
           "build Release OFF other red" "build-tune Release ON gone red" \
           "build-tune Release 1 here green" "build Release OFF link green"; do
  read -r dir type tune source expected <<< "$row"
  case "$source" in
    here) home="$tmp/repo" ;;
    link) home="$tmp/repo_link" ;;
    other) home="$tmp/repo2" ;;
    gone) home="$tmp/no_such_checkout" ;;
  esac
  if [[ "$type" == "missing" ]]; then
    rm -f "$tmp/repo/$dir/CMakeCache.txt"
  else
    set_cache "$tmp/repo" "$dir" "$type" "$tune" "$home"
  fi
  status="$(run_gate)"
  set_cache "$tmp/repo" build Release OFF
  set_cache "$tmp/repo" build-tune Release ON
  if [[ "$expected" == "green" ]]; then
    if [[ "$status" -ne 0 || "$(called)" != "$whole_chain" ]]; then
      fail "28/$row: a cache that is this checkout's $dir/ did not go green through the whole chain, exit $status: [$(called)]"; show
    fi
    continue
  fi
  if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 ]]; then
    fail "28/$row: a $dir/ cache reading [$type $tune $source] was not refused, exit $status"; show
  fi
  if ! grep -q "GATE-FAILED: $dir/ " "$tmp/out.txt"; then
    fail "28/$row: the marker does not name $dir/"; show
  fi
  if [[ "$type" != "missing" && "$type" != "Release" ]] && ! grep -q "$type" "$tmp/out.txt"; then
    fail "28/$row: the marker does not name the build type $type"; show
  fi
  if [[ "$source" != "here" ]] && ! grep -qF "$home" "$tmp/out.txt"; then
    fail "28/$row: the marker does not name the source directory $home"; show
  fi
  if [[ -n "$(called)" ]]; then
    fail "28/$row: the gate called [$(called)] before refusing the cache"; show
  fi
done
rm -f "$tmp/repo_link"

fi

if [[ "$part" == all || "$part" == sizes ]]; then

# --- A file that enters by rename, case 29 (S362, F07) ---------------------
#
# 29. A tracked file under the line, renamed and grown past it. Its own
#     repository, because the file is 21 MB. Until S362 message mode read the
#     staged tree with rename detection on, saw an R and its filter dropped it,
#     while the same commit read by ref was an A and refused: both must
#     refuse. The precondition is that a plain `git diff --cached`, which the
#     gate read, does see a rename here.
mkdir -p "$tmp/repo3/tools" "$tmp/repo3/build/src" "$tmp/repo3/adocs/data"
cp "$gate_script" "$tmp/repo3/tools/gate.sh"
chmod +x "$tmp/repo3/tools/gate.sh"
cp "$tmp/repo/clang-format.sh" "$tmp/repo3/clang-format.sh"
cp "$tmp/repo/build/src/chesso" "$tmp/repo3/build/src/chesso"
set_cache "$tmp/repo3" build Release OFF
set_cache "$tmp/repo3" build-tune Release ON
git -C "$tmp/repo3" init -q
git -C "$tmp/repo3" config user.email smoke@example.invalid
git -C "$tmp/repo3" config user.name smoke
head -c 15000000 /dev/zero | tr '\0' 'x' > "$tmp/repo3/adocs/data/report.txt"
git -C "$tmp/repo3" add adocs/data/report.txt
git -C "$tmp/repo3" commit -q -m "a report under the line"
git -C "$tmp/repo3" mv adocs/data/report.txt adocs/data/report_v2.txt
head -c 6500000 /dev/zero | tr '\0' 'x' >> "$tmp/repo3/adocs/data/report_v2.txt"
git -C "$tmp/repo3" add adocs/data/report_v2.txt
printf 'Rename and extend the report\n' > "$tmp/message.txt"
renamed="$(git -C "$tmp/repo3" -c diff.renames=true diff --cached --raw)"
if [[ "$renamed" != *$'\tadocs/data/report.txt\tadocs/data/report_v2.txt'* ]] \
   || (($(wc -c < "$tmp/repo3/adocs/data/report_v2.txt") <= 20 * 1024 * 1024)); then
  fail "29 precondition: the fixture is not a rename past the line: [$renamed]"
fi
status="$(run_gate_in "$tmp/repo3" --message "$tmp/message.txt")"
if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 ]] \
   || ! grep -q 'adocs/data/report_v2.txt.* 21500000 bytes' "$tmp/out.txt"; then
  fail "29: a file grown past the line under a new name passed --message, exit $status"; show
fi
if [[ -n "$(called)" ]]; then
  fail "29: the suite ran before the size refusal: [$(called)]"
fi
git -C "$tmp/repo3" commit -q -F "$tmp/message.txt"
status="$(run_gate_in "$tmp/repo3")"
if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 ]] \
   || ! grep -q 'adocs/data/report_v2.txt.* 21500000 bytes' "$tmp/out.txt"; then
  fail "29: the committed rename past the line was not refused by ref, exit $status"; show
fi
rm -rf "$tmp/repo3"

fi

if [[ "$part" == all || "$part" == numbers ]]; then

# --- Every number of the block against its log, cases 30 to 33 (S362, F08) --
#
# 30. Precondition: the whole block over S999's log, whose last result is the
#     block's word for word, and whose earlier progress block is not.
commit "$(block)" docs/manual.md
status="$(run_gate)"
if [[ "$status" -ne 0 || "$(done_markers)" -ne 1 ]]; then
  fail "30: a block that says what its log's last result says exited $status"; show
fi

# 31. One number, or the verdict, turned in each field the gate compares. Each
#     is refused, names the field and quotes the block's value. `field|line`,
#     the line one of the six with one thing changed. The bounds pair of the
#     `SPRT |` line is held to the `[e0, e1]` of the log's last `LLR:` line
#     since S362's fast check: tools/ledger.py classes a row fast or slow by it.
line_Elo_ok="$line_Elo" line_LLR_ok="$line_LLR" line_Games_ok="$line_Games"
line_SPRT_ok="$line_SPRT"
for turned in \
  "elo0|SPRT | cand 1a2b3c4 vs ref 5d6e7f8, 8+0.08, Hash=16, noob_3moves.epd, {-5, 5} nElo" \
  "elo1|SPRT | cand 1a2b3c4 vs ref 5d6e7f8, 8+0.08, Hash=16, noob_3moves.epd, {0, 10} nElo" \
  "Elo|Elo | -5.75 +/- 4.37, nElo 7.44 +/- 5.65" \
  "Elo error|Elo | 5.75 +/- 4.73, nElo 7.44 +/- 5.65" \
  "nElo|Elo | 5.75 +/- 4.37, nElo 7.45 +/- 5.65" \
  "nElo error|Elo | 5.75 +/- 4.37, nElo 7.44 +/- 5.56" \
  "LLR|LLR | -2.97 (-2.94, 2.94) -> H1" \
  "LLR lower bound|LLR | 2.97 (-2.25, 2.94) -> H1" \
  "LLR upper bound|LLR | 2.97 (-2.94, 2.25) -> H1" \
  "verdict|LLR | 2.97 (-2.94, 2.94) -> H0" \
  "verdict|LLR | 2.97 (-2.94, 2.94) -> none" \
  "N|Games | N: 14511 W: 4559 L: 4319 D: 5632, Ptnml [603, 1695, 2522, 1729, 706]" \
  "W|Games | N: 14510 W: 4319 L: 4319 D: 5632, Ptnml [603, 1695, 2522, 1729, 706]" \
  "L|Games | N: 14510 W: 4559 L: 4559 D: 5632, Ptnml [603, 1695, 2522, 1729, 706]" \
  "D|Games | N: 14510 W: 4559 L: 4319 D: 5623, Ptnml [603, 1695, 2522, 1729, 706]" \
  "pentanomial|Games | N: 14510 W: 4559 L: 4319 D: 5632, Ptnml [706, 1695, 2522, 1729, 603]"; do
  field="${turned%%|*}"
  bent="${turned#*|}"
  name="${bent%% |*}"
  eval "line_$name=\$bent"
  git -C "$tmp/repo" commit -q --amend -m "$(block)"
  status="$(run_gate)"
  line_Elo="$line_Elo_ok" line_LLR="$line_LLR_ok" line_Games="$line_Games_ok"
  line_SPRT="$line_SPRT_ok"
  if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 ]]; then
    fail "31/$field: a block whose $field is not its log's passed: [$bent]"; show
    continue
  fi
  if ! grep -qF "the block's $field is [" "$tmp/out.txt"; then
    fail "31/$field: the marker does not name the $field"; show
  fi
done

# 32. The progress block's numbers, which are in the log, are not the run's:
#     a block copied from mid-run is refused. And the same numbers spelt
#     otherwise -- a leading `+`, a trailing zero -- are the log's and pass.
line_Elo="Elo | 3.10 +/- 6.20, nElo 4.02 +/- 8.03"
line_LLR="LLR | 1.20 (-2.94, 2.94) -> none"
line_Games="Games | N: 7000 W: 2180 L: 2118 D: 2702, Ptnml [300, 820, 1214, 830, 336]"
git -C "$tmp/repo" commit -q --amend -m "$(block)"
status="$(run_gate)"
if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 ]]; then
  fail "32: a block copied from the log's progress block passed"; show
fi
line_Elo="Elo | +5.75 +/- 4.370, nElo +7.44 +/- 5.65"
line_LLR="LLR | +2.97 (-2.94, 2.940) -> H1"
line_Games="$line_Games_ok"
git -C "$tmp/repo" commit -q --amend -m "$(block)"
status="$(run_gate)"
if [[ "$status" -ne 0 || "$(done_markers)" -ne 1 ]]; then
  fail "32: the log's numbers spelt with a + and a trailing zero were refused"; show
fi
line_Elo="$line_Elo_ok" line_LLR="$line_LLR_ok"

# 33. A log with no `completed -` line: the run stopped short of a bound, and
#     its verdict is `none`. `none` passes over it and H1 is refused.
write_log "$tmp/repo/adocs/data/S996_sprt.log" 1a2b3c4 nocompleted
git -C "$tmp/repo" add adocs/data/S996_sprt.log
git -C "$tmp/repo" commit -q -m "a run log with no verdict"
line_Log="Log | adocs/data/S996_sprt.log"
line_LLR="LLR | 2.97 (-2.94, 2.94) -> none"
commit "$(block)" docs/manual.md
status="$(run_gate)"
if [[ "$status" -ne 0 || "$(done_markers)" -ne 1 ]]; then
  fail "33: a 'none' block over a log with no completed line exited $status"; show
fi
line_LLR="$line_LLR_ok"
git -C "$tmp/repo" commit -q --amend -m "$(block)"
status="$(run_gate)"
if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 ]] \
   || ! grep -qF "the block's verdict is [H1]" "$tmp/out.txt"; then
  fail "33: an H1 block over a log with no completed line passed"; show
fi
line_Log="Log | adocs/data/S999_sprt.log"

# --- What lies above the last result, cases 34 and 35 (S362's fast check) ---
#
# 34. A `completed -` line above the last `Results of` line and none below it:
#     the verdict is the last result's, so `none` passes and H1 is refused. A
#     gate that searched the whole log for the verdict passed H1.
write_log "$tmp/repo/adocs/data/S994_sprt.log" 1a2b3c4 earlycompleted
git -C "$tmp/repo" add adocs/data/S994_sprt.log
git -C "$tmp/repo" commit -q -m "a run log whose only verdict line is above its last result"
line_Log="Log | adocs/data/S994_sprt.log"
line_LLR="LLR | 2.97 (-2.94, 2.94) -> none"
commit "$(block)" docs/manual.md
status="$(run_gate)"
if [[ "$status" -ne 0 || "$(done_markers)" -ne 1 ]]; then
  fail "34: a 'none' block over a log whose verdict line is above its last result exited $status"; show
fi
line_LLR="$line_LLR_ok"
git -C "$tmp/repo" commit -q --amend -m "$(block)"
status="$(run_gate)"
if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 ]] \
   || ! grep -qF "the block's verdict is [H1]" "$tmp/out.txt"; then
  fail "34: an H1 block passed on a verdict line above the log's last result"; show
fi

# 35. A progress block naming other shas than the final one. The block is
#     held to the last `Results of` line, so the final shas pass -- the
#     precondition -- and a block naming the progress block's shas over the
#     final block's numbers is refused, naming both pairs. A gate that looked
#     for the shas anywhere in the log passed it.
write_log "$tmp/repo/adocs/data/S993_sprt.log" 1a2b3c4 othershas
git -C "$tmp/repo" add adocs/data/S993_sprt.log
git -C "$tmp/repo" commit -q -m "a run log whose progress block names other shas"
line_Log="Log | adocs/data/S993_sprt.log"
commit "$(block)" docs/manual.md
status="$(run_gate)"
if [[ "$status" -ne 0 || "$(done_markers)" -ne 1 ]]; then
  fail "35: a block naming the final result's shas exited $status"; show
fi
line_SPRT="SPRT | cand 0f0f0f0 vs ref e0e0e0e, 8+0.08, Hash=16, noob_3moves.epd, {0, 5} nElo"
git -C "$tmp/repo" commit -q --amend -m "$(block)"
status="$(run_gate)"
if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 ]] \
   || ! grep -q '0f0f0f0' "$tmp/out.txt" || ! grep -q 'cand-1a2b3c4 vs ref-5d6e7f8' "$tmp/out.txt"; then
  fail "35: a block naming the progress block's shas was not refused naming both pairs"; show
fi
line_SPRT="$line_SPRT_ok"
line_Log="Log | adocs/data/S999_sprt.log"

fi

if [[ "$part" == all || "$part" == sizes ]]; then

# --- Entries the size loop must not trip on, cases 36 and 37 (S362) --------
#
# A scratch repository of its own, as for case 29.
mkdir -p "$tmp/repo4/tools" "$tmp/repo4/build/src" "$tmp/repo4/docs" "$tmp/repo4/tests/doctest"
cp "$gate_script" "$tmp/repo4/tools/gate.sh"
chmod +x "$tmp/repo4/tools/gate.sh"
cp "$tmp/repo/clang-format.sh" "$tmp/repo4/clang-format.sh"
cp "$tmp/repo/build/src/chesso" "$tmp/repo4/build/src/chesso"
set_cache "$tmp/repo4" build Release OFF
set_cache "$tmp/repo4" build-tune Release ON
git -C "$tmp/repo4" init -q
git -C "$tmp/repo4" config user.email smoke@example.invalid
git -C "$tmp/repo4" config user.name smoke
echo "notes" > "$tmp/repo4/docs/notes.md"
git -C "$tmp/repo4" add docs/notes.md
git -C "$tmp/repo4" commit -q -m "base"

# 36. A submodule pointer -- tests/doctest is one -- is a gitlink, mode
#     160000, whose id names a commit of another repository: `git cat-file -s`
#     on it fails, and until S362 the gate died `GATE-FAILED: exited 128`, so a
#     doctest bump could not pass. Staged in --message mode, then committed and
#     read by ref -> GATE-DONE each. The empty directory is an unpopulated
#     submodule, which `git diff` reads as no change.
git -C "$tmp/repo4" update-index --add \
  --cacheinfo 160000,0123456789abcdef0123456789abcdef01234567,tests/doctest
printf 'Bump tests/doctest\n' > "$tmp/message.txt"
status="$(run_gate_in "$tmp/repo4" --message "$tmp/message.txt")"
if [[ "$status" -ne 0 || "$(done_markers)" -ne 1 ]]; then
  fail "36: a staged submodule pointer did not pass --message, exit $status"; show
fi
git -C "$tmp/repo4" commit -q -F "$tmp/message.txt"
status="$(run_gate_in "$tmp/repo4")"
if [[ "$status" -ne 0 || "$(done_markers)" -ne 1 ]]; then
  fail "36: a committed submodule pointer did not pass by ref, exit $status"; show
fi

# 37. A type change, status T, is the other entry `--diff-filter=AM` dropped:
#     a tracked symlink replaced by a 21 MB file adds a blob as surely as an A
#     does. Refused in --message mode and by ref, naming the file.
ln -s notes.md "$tmp/repo4/docs/report"
git -C "$tmp/repo4" add docs/report
git -C "$tmp/repo4" commit -q -m "a link"
rm -f "$tmp/repo4/docs/report"
head -c 21000000 /dev/zero > "$tmp/repo4/docs/report"
git -C "$tmp/repo4" add docs/report
printf 'Replace the link with the report\n' > "$tmp/message.txt"
if ! git -C "$tmp/repo4" diff --cached --raw --no-renames | grep -q $' T\tdocs/report$'; then
  fail "37 precondition: the fixture is not a type change"
fi
status="$(run_gate_in "$tmp/repo4" --message "$tmp/message.txt")"
if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 ]] \
   || ! grep -q 'docs/report.* 21000000 bytes' "$tmp/out.txt"; then
  fail "37: a link turned into a 21 MB file passed --message, exit $status"; show
fi
git -C "$tmp/repo4" commit -q -F "$tmp/message.txt"
status="$(run_gate_in "$tmp/repo4")"
if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 ]] \
   || ! grep -q 'docs/report.* 21000000 bytes' "$tmp/out.txt"; then
  fail "37: a link turned into a 21 MB file passed by ref, exit $status"; show
fi
rm -rf "$tmp/repo4"

fi

if [[ "$part" == all || "$part" == refs ]]; then

# --- The tree a ref is judged on, and the parent it is judged against, cases
# 38 to 41 (S350, 2026-12-01_adversarial-F04) -------------------------------
#
# A scratch repository of its own, whose binary benches the number held in the
# tracked file src/total: a build of the working tree benches what the working
# tree holds, and each commit's own tree benches what that commit holds -- the
# distinction the canned binary of every case above cannot make. P claims
# `Bench: 12345` and holds 11111; Q, at HEAD, claims and holds 12345.
mkdir -p "$tmp/repo5/tools" "$tmp/repo5/src" "$tmp/repo5/build/src" \
         "$tmp/repo5/adocs/data" "$tmp/repo5/docs"
cp "$gate_script" "$tmp/repo5/tools/gate.sh"
chmod +x "$tmp/repo5/tools/gate.sh"
cp "$tmp/repo/clang-format.sh" "$tmp/repo5/clang-format.sh"
printf '#!/bin/sh\ncat > /dev/null\necho "chesso bench" >> "%s"\necho "bestmove e2e4"\necho "$(cat "%s/src/total") nodes 999 nps"\n' \
  "$calls" "$tmp/repo5" > "$tmp/repo5/build/src/chesso"
chmod +x "$tmp/repo5/build/src/chesso"
set_cache "$tmp/repo5" build Release OFF
set_cache "$tmp/repo5" build-tune Release ON
r5()
{
  git -C "$tmp/repo5" "$@"
}
r5 init -q
r5 config user.email smoke@example.invalid
r5 config user.name smoke
echo 11111 > "$tmp/repo5/src/total"
echo a > "$tmp/repo5/src/a.cpp"
r5 add src
r5 commit -q -m "root

Bench: 11111"
echo b > "$tmp/repo5/src/b.cpp"
r5 add src
r5 commit -q -m "P, a src change whose message claims a bench its own tree does not give

Bench: 12345"
p5="$(r5 rev-parse --short HEAD)"
echo 12345 > "$tmp/repo5/src/total"
r5 add src
r5 commit -q -m "Q, the change that benches 12345

Bench: 12345"
q5="$(r5 rev-parse --short HEAD)"
q5_full="$(r5 rev-parse HEAD)"
branch5="$(r5 symbolic-ref --short HEAD)"

# 38. A ref other than HEAD. The precondition: HEAD, and Q by its own sha, over
#     a clean checkout of Q go green through the whole chain. P judged with the
#     checkout at Q benched Q's tree against P's message and passed until S350;
#     it is refused naming P, with nothing called. Judged from a checkout of P
#     it is red for P's own reason, its tree benching 11111.
for ref5 in HEAD "$q5"; do
  status="$(run_gate_in "$tmp/repo5" "$ref5")"
  if [[ "$status" -ne 0 || "$(called)" != "$whole_chain" ]] || ! grep -q 'GATE-DONE 12345$' "$tmp/out.txt"; then
    fail "38: a clean checkout of Q judged as $ref5 did not go green through the whole chain, exit $status: [$(called)]"; show
  fi
done
status="$(run_gate_in "$tmp/repo5" "$p5")"
if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 ]] \
   || ! grep -q "^GATE-FAILED: this checkout is not $p5's tree" "$tmp/out.txt"; then
  fail "38: P judged from a checkout of Q was not refused for the tree, exit $status"; show
fi
if [[ -n "$(called)" ]]; then
  fail "38: the gate called [$(called)] before refusing a checkout that is not P's"
fi
r5 checkout -q --detach "$p5"
status="$(run_gate_in "$tmp/repo5" "$p5")"
if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 ]] \
   || ! grep -q 'message says Bench: 12345, the binary benches 11111' "$tmp/out.txt"; then
  fail "38: P judged from its own checkout was not red for its own bench, exit $status"; show
fi

# 39. HEAD with something uncommitted. HEAD is P, which claims 12345 and holds
#     11111: src/total edited to 12345 and not committed passed until S350, the
#     edited tree benched against HEAD's message. Unstaged, then staged: each
#     refused for the tree, nothing called. Back at Q, an untracked
#     src/extra.cpp, which src/CMakeLists.txt's glob compiles into the binary,
#     is refused by name, nothing called; an untracked file outside src/ is not
#     asked about, as message mode does not ask -- the precondition that the
#     refusal is the glob's and not any untracked file's.
echo 12345 > "$tmp/repo5/src/total"
for how in unstaged staged; do
  if [[ "$how" == "staged" ]]; then
    r5 add src/total
  fi
  status="$(run_gate_in "$tmp/repo5")"
  if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 ]] \
     || ! grep -q "^GATE-FAILED: this checkout is not HEAD's tree" "$tmp/out.txt" || [[ -n "$(called)" ]]; then
    fail "39/$how: HEAD over an uncommitted edit of src/ was not refused for the tree before the suite, exit $status: [$(called)]"; show
  fi
done
r5 reset -q --hard
r5 checkout -q "$branch5"
echo x > "$tmp/repo5/src/extra.cpp"
status="$(run_gate_in "$tmp/repo5")"
if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 ]] \
   || ! grep -q '^GATE-FAILED: untracked under src/.*\[src/extra.cpp\]' "$tmp/out.txt" || [[ -n "$(called)" ]]; then
  fail "39/untracked: an untracked src/extra.cpp was not refused by name before the suite, exit $status: [$(called)]"; show
fi
rm -f "$tmp/repo5/src/extra.cpp"
echo x > "$tmp/repo5/docs/scratch.md"
status="$(run_gate_in "$tmp/repo5")"
if [[ "$status" -ne 0 || "$(called)" != "$whole_chain" ]]; then
  fail "39/elsewhere: an untracked file outside src/ was refused, exit $status: [$(called)]"; show
fi
rm -f "$tmp/repo5/docs/scratch.md"

# 40. --build-parent over a cached .ref-builds/<parent>. S moves src/total to
#     13579 and claims `No functional change`, and its parent Q benches 12345,
#     so the claim is false. The planted binary answers `uci` with a row's
#     `id name` (`-`: no such line at all) and benches the row's total. Until
#     S350 it was played whatever it was, and a cache benching 13579 passed S's
#     claim. The first two rows are the precondition: a cache that names Q, by
#     the short sha or by a longer abbreviation of it, is asked, reused --
#     benched, nothing built -- and its 12345 refuses the claim, naming both
#     numbers. Each other row is refused naming its answer, before its bench:
#     another real commit, a dirty build, the tune build, the bare name of a
#     build from before S212, no answer, and another engine claiming Q's sha.
echo 13579 > "$tmp/repo5/src/total"
r5 add src
r5 commit -q -m "S, changes the bench and claims it does not

No functional change"
cache5="$tmp/repo5/.ref-builds/$q5/build/src"
named5="$(lexical_path "$cache5")"
mkdir -p "$cache5"
for row in "Chesso $q5 native|12345|reused" \
           "Chesso ${q5_full:0:10} native|12345|reused" \
           "Chesso $p5 native|13579|refused" \
           "Chesso $q5-dirty native|13579|refused" \
           "Chesso $q5 native tune|13579|refused" \
           "Chesso|13579|refused" \
           "-|13579|refused" \
           "Stockfish $q5 native|13579|refused"; do
  IFS='|' read -r id total expected <<< "$row"
  answer="echo 'id name $id'"
  [[ "$id" == "-" ]] && answer=":"
  cat > "$cache5/chesso" << STUB
#!/bin/sh
input="\$(cat)"
case "\$input" in *uci*) echo "parent uci" >> "$calls"; $answer ;; esac
case "\$input" in *bench*) echo "parent bench" >> "$calls"; echo "bestmove e2e4"; echo "$total nodes 999 nps" ;; esac
STUB
  chmod +x "$cache5/chesso"
  status="$(run_gate_in "$tmp/repo5" --build-parent)"
  if [[ "$expected" == "reused" ]]; then
    if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 ]] \
       || ! grep -q "the binary benches 13579 against the parent's 12345" "$tmp/out.txt"; then
      fail "40/$id: a cache naming the parent did not refuse S's claim on its own bench, exit $status"; show
    fi
    if [[ "$(called)" != "$whole_chain [parent uci] [parent bench]" ]] || grep -q 'Building parent' "$tmp/out.txt"; then
      fail "40/$id: a cache naming the parent was not asked and reused as it is: [$(called)]"; show
    fi
    continue
  fi
  [[ "$id" == "-" ]] && id=""
  if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 ]] \
     || ! grep -qF "GATE-FAILED: the cached parent binary [$named5/chesso] answers 'id name $id'," "$tmp/out.txt"; then
    fail "40/${id:--}: a cache answering [$id] was not refused naming the answer, exit $status"; show
  fi
  if [[ "$(called)" != "$whole_chain [parent uci]" ]]; then
    fail "40/${id:--}: a cache answering [$id] was benched or rebuilt before the refusal: [$(called)]"; show
  fi
done
rm -rf "$tmp/repo5/.ref-builds"
r5 reset -q --hard "$q5"

# 41. The DEC-220 block's log, by ref, read from the ref's tree. V records a
#     verdict over S999's log; the precondition is V at HEAD, clean, passing.
#     Until S350 ref mode read the log from the working tree and the index: V
#     judged with the checkout at a later W that edited the log was red on the
#     edited number, and V at HEAD with the log edited and not committed was red
#     on the edit -- both are now refused for the tree, nothing called. Where the
#     checkout is V's to git but the file is not V's blob -- the log
#     skip-worktree and absent, as a sparse checkout leaves it, then
#     assume-unchanged and edited -- `git diff` reads clean (the precondition,
#     each time), and V's own log is the one the block is held to: GATE-DONE.
write_log "$tmp/repo5/adocs/data/S999_sprt.log" 1a2b3c4
r5 add adocs/data/S999_sprt.log
r5 commit -q -m "the run log a block points at"
echo v > "$tmp/repo5/docs/notes.md"
r5 add docs/notes.md
r5 commit -q -m "$(block)"
v5="$(r5 rev-parse --short HEAD)"
status="$(run_gate_in "$tmp/repo5")"
if [[ "$status" -ne 0 || "$(done_markers)" -ne 1 ]] \
   || ! grep -q 'SPRT block checked: cand 1a2b3c4 vs ref 5d6e7f8 against adocs/data/S999_sprt.log' "$tmp/out.txt"; then
  fail "41: V at HEAD over its own log did not pass, exit $status"; show
fi
edit_log5()
{
  sed -i.bak 's/^Elo: 5.75 /Elo: 5.76 /' "$tmp/repo5/adocs/data/S999_sprt.log"
  rm -f "$tmp/repo5/adocs/data/S999_sprt.log.bak"
}
edit_log5
r5 add adocs/data/S999_sprt.log
r5 commit -q -m "W, the log edited after its verdict"
for how in later unstaged; do
  if [[ "$how" == "later" ]]; then
    status="$(run_gate_in "$tmp/repo5" "$v5")"
    tree="$v5"
  else
    r5 reset -q --hard "$v5"
    edit_log5
    status="$(run_gate_in "$tmp/repo5")"
    tree="HEAD"
  fi
  if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 ]] \
     || ! grep -q "^GATE-FAILED: this checkout is not $tree's tree" "$tmp/out.txt" || [[ -n "$(called)" ]]; then
    fail "41/$how: V over a log that is not its own was not refused for the tree before the suite, exit $status: [$(called)]"; show
  fi
done
r5 checkout -q -- adocs/data/S999_sprt.log
for flag in skip-worktree assume-unchanged; do
  r5 update-index "--$flag" adocs/data/S999_sprt.log
  if [[ "$flag" == "skip-worktree" ]]; then
    rm -f "$tmp/repo5/adocs/data/S999_sprt.log"
  else
    edit_log5
  fi
  if ! r5 diff --quiet HEAD --; then
    fail "41/$flag precondition: git diff does not read the checkout as V's"
  fi
  status="$(run_gate_in "$tmp/repo5")"
  if [[ "$status" -ne 0 || "$(done_markers)" -ne 1 ]] \
     || ! grep -q 'SPRT block checked: cand 1a2b3c4 vs ref 5d6e7f8 against adocs/data/S999_sprt.log' "$tmp/out.txt"; then
    fail "41/$flag: V's block was not held to V's own log, exit $status"; show
  fi
  r5 update-index "--no-$flag" adocs/data/S999_sprt.log
  r5 checkout -q -- adocs/data/S999_sprt.log
done

# 42. The block's log, by ref, where the index and the ref disagree and the
#     working tree is the ref's: the states the refusal before the suite lets
#     through, `git diff <ref>` comparing the ref with the working tree (S350's
#     fast check, whose reviewer planted the log read from the index and its
#     presence asked of the index, and neither was killed). Staged: an edit of
#     V's log added to the index, the file put back to V's blob. Conflicted: a
#     cherry-pick that conflicts on the log, which leaves it unmerged -- no
#     stage 0 -- with the file put back to V's blob. Each time `git diff` reads
#     the checkout as V's and the index holds no V's log at stage 0 (the
#     precondition), and V's block is held to V's own log: GATE-DONE. Directory:
#     a block naming a tracked directory under adocs/data/, which a pathspec
#     matches in the index (the precondition), is refused by ref as a log the
#     ref's tree does not hold as a file.
log5="adocs/data/S999_sprt.log"
for how in staged conflicted; do
  if [[ "$how" == "staged" ]]; then
    edit_log5
    r5 add "$log5"
  else
    r5 checkout -q -b side5 "$v5^"
    edit_log5
    r5 commit -q -am "X, the log's Elo moved on a side branch"
    sed -i.bak 's/^Elo: 5.76 /Elo: 5.77 /' "$tmp/repo5/$log5"
    rm -f "$tmp/repo5/$log5.bak"
    r5 commit -q -am "X2, and moved again"
    x5="$(r5 rev-parse HEAD)"
    r5 checkout -q "$branch5"
    if r5 cherry-pick "$x5" > /dev/null 2>&1 || [[ -z "$(r5 ls-files -u -- "$log5")" ]]; then
      fail "42/conflicted precondition: the cherry-pick did not leave the log unmerged"
    fi
  fi
  r5 show "$v5:$log5" > "$tmp/repo5/$log5"
  if ! r5 diff --quiet HEAD -- \
     || [[ "$(r5 rev-parse -q --verify ":$log5" 2> /dev/null || true)" == "$(r5 rev-parse "$v5:$log5")" ]]; then
    fail "42/$how precondition: the working tree is not V's to git diff, or the index holds V's log"
  fi
  status="$(run_gate_in "$tmp/repo5")"
  if [[ "$status" -ne 0 || "$(done_markers)" -ne 1 ]] \
     || ! grep -q 'SPRT block checked: cand 1a2b3c4 vs ref 5d6e7f8 against adocs/data/S999_sprt.log' "$tmp/out.txt"; then
    fail "42/$how: V's block was not held to V's own log with another in the index, exit $status"; show
  fi
  if [[ "$how" == "staged" ]]; then
    r5 reset -q --hard
  else
    r5 cherry-pick --abort
    r5 branch -q -D side5
  fi
done
mkdir -p "$tmp/repo5/adocs/data/S999_runs"
write_log "$tmp/repo5/adocs/data/S999_runs/S999_sprt.log" 1a2b3c4
r5 add adocs/data/S999_runs
r5 commit -q -m "a directory of run logs"
line_Log_kept="$line_Log"
line_Log="Log | adocs/data/S999_runs"
echo w >> "$tmp/repo5/docs/notes.md"
r5 add docs/notes.md
r5 commit -q -m "$(block)"
line_Log="$line_Log_kept"
if ! r5 ls-files --error-unmatch adocs/data/S999_runs > /dev/null 2>&1; then
  fail "42/directory precondition: the index does not match the directory as a pathspec"
fi
status="$(run_gate_in "$tmp/repo5")"
if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 ]] \
   || ! grep -qF "GATE-FAILED: the log [adocs/data/S999_runs] is not tracked in HEAD's tree" "$tmp/out.txt"; then
  fail "42/directory: a block naming a directory was not refused as a log HEAD does not hold, exit $status"; show
fi
r5 reset -q --hard "$v5"

# 43. --build-parent where the cached binary names another commit sharing the
#     parent's first seven hex digits (S350's fast check, whose reviewer
#     compared the shas on four and on seven digits, and neither was killed).
#     Two commits made deterministic -- fixed trees, identities and dates,
#     `git commit-tree` -- so their shas are known ahead: P6, the parent, and
#     X7, a root commit whose sha shares P6's first seven digits, each found by
#     a nonce in its message. The nonces are golden numbers, re-derived by
#     adocs/data/S350_prefix_pair.py whenever either commit's template moves;
#     the precondition asserts the property itself -- P6 and X7 different,
#     alike in seven digits, those seven ambiguous to git. S6, on P6, moves
#     src/total to 13579 and claims `No functional change`. The first row is
#     the precondition: a cache naming P6 in full is asked, reused, and red on
#     its own 12345. A cache naming X7 in full -- a real commit, not the
#     parent -- and one naming the seven digits both share are each refused
#     naming the answer, asked `uci` and never benched.
nonce_p6=36716 # GOLDEN (DEC-142): python3 adocs/data/S350_prefix_pair.py
nonce_x7=1210  # GOLDEN (DEC-142): python3 adocs/data/S350_prefix_pair.py
fixed5()
{
  GIT_AUTHOR_NAME=smoke GIT_AUTHOR_EMAIL=smoke@example.invalid \
  GIT_AUTHOR_DATE='1700000000 +0000' GIT_COMMITTER_NAME=smoke \
  GIT_COMMITTER_EMAIL=smoke@example.invalid GIT_COMMITTER_DATE='1700000000 +0000' \
    git -C "$tmp/repo5" commit-tree --no-gpg-sign "$@"
}
tree5()
{
  # tree5 <total>: a root tree holding src/total and nothing else
  local blob sub
  blob="$(printf '%s\n' "$1" | r5 hash-object -w --stdin)"
  sub="$(printf '100644 blob %s\ttotal\n' "$blob" | r5 mktree)"
  printf '040000 tree %s\tsrc\n' "$sub" | r5 mktree
}
tree12345="$(tree5 12345)"
p6_full="$(fixed5 "$tree12345" -m "P6, the parent, nonce $nonce_p6

Bench: 12345")"
x7_full="$(fixed5 "$tree12345" -m "X7, another commit sharing P6's first seven hex digits, nonce $nonce_x7")"
if [[ "$p6_full" == "$x7_full" || "${p6_full:0:7}" != "${x7_full:0:7}" ]] \
   || r5 rev-parse -q --verify "${p6_full:0:7}^{commit}" > /dev/null 2>&1; then
  fail "43 precondition: P6 [$p6_full] and X7 [$x7_full] are not two commits alike in seven digits; re-derive the nonces with adocs/data/S350_prefix_pair.py"
fi
s6_full="$(fixed5 "$(tree5 13579)" -p "$p6_full" -m "S6, changes the bench and claims it does not

No functional change")"
r5 reset -q --hard "$s6_full"
p6="$(r5 rev-parse --short "$p6_full")"
cache6="$tmp/repo5/.ref-builds/$p6/build/src"
named6="$(lexical_path "$cache6")"
mkdir -p "$cache6"
for row in "Chesso $p6_full native|12345|reused" \
           "Chesso $x7_full native|13579|refused" \
           "Chesso ${p6_full:0:7} native|13579|refused"; do
  IFS='|' read -r id total expected <<< "$row"
  cat > "$cache6/chesso" << STUB
#!/bin/sh
input="\$(cat)"
case "\$input" in *uci*) echo "parent uci" >> "$calls"; echo 'id name $id' ;; esac
case "\$input" in *bench*) echo "parent bench" >> "$calls"; echo "bestmove e2e4"; echo "$total nodes 999 nps" ;; esac
STUB
  chmod +x "$cache6/chesso"
  status="$(run_gate_in "$tmp/repo5" --build-parent)"
  if [[ "$expected" == "reused" ]]; then
    if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 ]] \
       || ! grep -q "the binary benches 13579 against the parent's 12345" "$tmp/out.txt" \
       || [[ "$(called)" != "$whole_chain [parent uci] [parent bench]" ]]; then
      fail "43/$id: a cache naming P6 was not asked, reused and red on its own bench, exit $status: [$(called)]"; show
    fi
    continue
  fi
  if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 ]] \
     || ! grep -qF "GATE-FAILED: the cached parent binary [$named6/chesso] answers 'id name $id'," "$tmp/out.txt" \
     || [[ "$(called)" != "$whole_chain [parent uci]" ]]; then
    fail "43/$id: a cache naming a commit alike in seven digits was not refused before its bench, exit $status: [$(called)]"; show
  fi
done
rm -rf "$tmp/repo5"
fi

if [[ "$part" == all || "$part" == standing || "$part" == stamps || "$part" == table || "$part" == overrides ]]; then

# --- The standing and the cost at the ledger, cases 44 to 56 (S359, DEC-136) -
#
# plan.md's "Where chesso stands" and "What this costs" each carry one stamp,
# "from the ledger at <n> rows, the last <run> (`<sha>`)", and the table and
# figures under "The ledger" are tools/ledger.py's output; the gate holds the
# three to the ledger at the parent of the commit it judges, HEAD in message
# mode and <ref>^ by ref. A scratch repository of its own with copies of the
# script, the seed and the override file -- its header alone, since each row of
# the real one names a commit no sandbox holds, and the script refuses an
# override that corrects nothing. Its history: R0, whose plan.md carries no
# stamp; V1, recording a first verdict; S0, stamping both sections at V1's
# ledger, the rule's start here; V2, recording a second verdict; C1,
# re-derived at V2's ledger. The sandbox's gate is the gate under test with
# `standing_start` set to S0: the one line no sandbox can share with the real
# history. The plan writer wraps the cost stamp across a line break, as a
# re-wrap leaves it, follows the ledger with "Priced by class" quoting the
# stamp's form, which no section reads as a stamp, and pads the file past what
# a pipe holds.
src_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
mkdir -p "$tmp/repo6/tools" "$tmp/repo6/build/src" "$tmp/repo6/adocs/data" "$tmp/repo6/docs"
cp "$src_root/tools/ledger.py" "$tmp/repo6/tools/ledger.py"
cp "$src_root/adocs/data/ledger_seed.tsv" "$tmp/repo6/adocs/data/ledger_seed.tsv"
grep -E $'^(#|sha\t)' "$src_root/tools/ledger_overrides.tsv" > "$tmp/repo6/tools/ledger_overrides.tsv"
cp "$tmp/repo/clang-format.sh" "$tmp/repo6/clang-format.sh"
cp "$tmp/repo/build/src/chesso" "$tmp/repo6/build/src/chesso"
set_cache "$tmp/repo6" build Release OFF
set_cache "$tmp/repo6" build-tune Release ON
r6()
{
  git -C "$tmp/repo6" "$@"
}
ledger6()
{
  python3 "$tmp/repo6/tools/ledger.py" "$@"
}
nl=$'\n'
# A plan.md as large as the real one and larger -- 60605 bytes at 08afa89 --
# so a `printf ... | grep -q` under pipefail, whose printf takes SIGPIPE when
# grep exits on its first match, fails here as it did on the real file
# (S359's own sweep, before its fix): a small file is written whole before
# grep can exit, and passes.
# printf reuses its format for each of the 2000 arguments, which %.0s prints
# as nothing: built in, where appending in a loop took 3.3 s.
printf -v pad6 'Order lives here and nowhere else; a line of padding that makes plan.md larger than a pipe holds.\n%.0s' {1..2000}
plan6()
{
  # plan6 <where stamp> <costs stamp> <ledger block>; `-` for no stamp
  local where="$1" costs="$2"
  {
    printf '# Plan\n\n## Where chesso stands, the sandbox\n\n'
    if [[ "$where" == "-" ]]; then
      printf '**Derived from nothing yet.**\n'
    else
      printf '**Re-derived for the sandbox, %s, and from a reading.**\n' "$where"
    fi
    printf '\n## What this costs\n\n'
    if [[ "$costs" == "-" ]]; then
      printf '**Priced from nothing yet.**\n'
    else
      printf '**Re-derived for the sandbox, %s, from the\nthroughputs.**\n' "${costs/ rows, / rows,$nl}"
    fi
    printf '\n### What the formula says before a run, DEC-143\n\nNo stamp is read here.\n'
    printf '\n### The ledger: every SPRT verdict since the S105 regime\n\n**Generated, not typed.**\n\n'
    printf '%s\n' "$3"
    printf '\n### Priced by class\n\n'
    printf 'Both carry their stamp, "from the ledger at <n> rows, the last <run> (`<sha>`)", in the form S359 gates.\n'
    printf '\n## How this file works\n\n%s' "$pad6"
  } > "$tmp/repo6/adocs/plan.md"
}
block6()
{
  # block6 <subject> <cand> <log>: a recording commit's message over a log
  # write_log wrote
  printf '%s\n\n' "$1"
  printf 'SPRT | cand %s vs ref 5d6e7f8, 8+0.08, Hash=16, noob_3moves.epd, {0, 5} nElo\n' "$2"
  printf '%s\n' "Elo | 5.75 +/- 4.37, nElo 7.44 +/- 5.65" "LLR | 2.97 (-2.94, 2.94) -> H1" \
    "Games | N: 14510 W: 4559 L: 4319 D: 5632, Ptnml [603, 1695, 2522, 1729, 706]" \
    "Wall | 6 h 49 m, 2129.6 games/h, forfeits 0" "Log | $3" \
    "Co-Authored-By: nobody <nobody@example.invalid>"
}
stage6()
{
  r6 add adocs docs tools/ledger.py tools/ledger_overrides.tsv
}
r6 init -q
r6 config user.email smoke@example.invalid
r6 config user.name smoke
plan6 - - "No ledger here yet."
echo r0 > "$tmp/repo6/docs/notes.md"
stage6
r6 commit -q -m "R0, the root, its plan.md unstamped"
write_log "$tmp/repo6/adocs/data/S990_sprt.log" 9a9a9a9
stage6
r6 commit -q -m "$(block6 "Record S990's H1 for the first sandbox verdict" 9a9a9a9 adocs/data/S990_sprt.log)"
v1="$(r6 rev-parse --short HEAD)"
stamp_v1="$(ledger6 --rev HEAD --stamp)"
plan6 "$stamp_v1" "$stamp_v1" "$(ledger6 --rev HEAD)"
stage6
r6 commit -q -m "S0, both sections stamped at V1's ledger, the rule's start here"
s0="$(r6 rev-parse --short HEAD)"
s0_full="$(r6 rev-parse HEAD)"
branch6="$(r6 symbolic-ref --short HEAD)"
sed "s/^standing_start=[0-9a-f]*\$/standing_start=$s0_full/" "$gate_script" > "$tmp/repo6/tools/gate.sh"
chmod +x "$tmp/repo6/tools/gate.sh"
seed_rows6="$(ledger6 --no-git --table | tail -n +3 | wc -l | tr -d ' ')"
if [[ "$(grep -c "^standing_start=$s0_full\$" "$tmp/repo6/tools/gate.sh")" -ne 1 ]] \
   || [[ "$stamp_v1" != "from the ledger at $((seed_rows6 + 1)) rows, the last S990 (\`${v1:0:7}\`)" ]]; then
  fail "44-49 precondition: the sandbox's gate does not start at S0, or V1's stamp is [$stamp_v1]"
fi
standing6()
{
  # standing6 <parent as the gate names it> <stamp>: the line a pass prints
  printf 'Standing checked: "Where chesso stands", "What this costs" and "The ledger" are at the ledger at %s, "%s"' "$1" "$2"
}

# The V2 and C1 replays further on (S415) are cases 45's and 46's own commands
# without their gate runs. They are held to them here, by text, in every part
# that runs the sixth sandbox: `stamps`, `table` and `overrides`, which
# replay, and `standing` and `all`, which run 45 and 46, so that a drift is
# red whichever part runs, alone as `ctest` runs it or under `all`. A case's
# lines run from its header to the `fi` that closes its part; a replay's run
# between its two marker comments. In both, each line's leading blanks are
# dropped, blank and comment lines skipped and a line starting `fail ` read as
# `fail` alone, whatever follows on it. From a case's lines each gate run is
# dropped: a line starting `status="$(run_gate_in `, whole, anything after it
# on the line included, and, when the next line starts `if `, that `if` to its
# `fi`, condition and body. From a replay's lines nothing more is dropped, and
# a replay with a line, read so, naming `run_gate_in` is red: a replay holds
# no gate run. Then the two must be the same lines in the same order.
# Not held: a command put on a case's `status=` line, or in the condition or
# body of the `if` that checks it, is not compared, though it can change the
# history under `standing` and `all` and not in the parts that replay; what a
# line calls -- a helper such as write_log or plan6, a variable -- is not
# compared, and reaches both alike only while it is set by the code every
# part of the sixth sandbox runs, before case 48's block, and changed by no
# case (48 runs before 45 only in `standing` and `all`, and 44 between 45 and
# 46 only under `all`); and nothing holds this guard: deleting it is green.
# The FAIL labels start with no digit, so a mutant table that reads
# `^FAIL: (\d+)` as a case credits them to none.
self6="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/$(basename "${BASH_SOURCE[0]}")"
commands6()
{
  # commands6 <first line's prefix> <end> [keep]: the command lines, read as
  # above, of the block whose first line starts with the prefix, to <end>:
  # `fi`, the depth-0 `fi` closing a case's part, or a marker line; with
  # `keep`, a replay's, its gate runs not dropped
  local start="$1" end="$2" keep="${3:-}" line t inside=0 depth=0 skip=0 drop=0 out=""
  while IFS= read -r line || [[ -n "$line" ]]; do
    if [[ $inside -eq 0 ]]; then
      [[ "$line" == "$start"* ]] && inside=1
      continue
    fi
    t="${line#"${line%%[![:space:]]*}"}"
    if [[ $skip -gt 0 ]]; then
      case "$t" in
        "if "*) skip=$((skip + 1)) ;;
        fi) skip=$((skip - 1)) ;;
      esac
      continue
    fi
    if [[ $drop -eq 1 ]]; then
      drop=0
      if [[ "$t" == "if "* ]]; then
        skip=1
        continue
      fi
    fi
    if [[ "$end" == fi ]]; then
      if [[ "$line" == fi ]]; then
        [[ $depth -eq 0 ]] && break
        depth=$((depth - 1))
      elif [[ "$line" == "if "* ]]; then
        depth=$((depth + 1))
      fi
    elif [[ "$line" == "$end" ]]; then
      break
    fi
    [[ -z "$t" || "$t" == "#"* ]] && continue
    case "$t" in
      'status="$(run_gate_in '*) [[ -n "$keep" ]] || { drop=1; continue; } ;;
      "fail "*) t=fail ;;
    esac
    out="$out$t$nl"
  done < "$self6"
  printf '%s' "$out"
}
for row6 in "45|V2|  # the replay of case 45, from here|  # the replay of case 45, to here" \
           "46|C1|  # the replay of case 46, from here|  # the replay of case 46, to here"; do
  IFS='|' read -r case6 made6 from6 to6 <<< "$row6"
  held6="$(commands6 "# $case6. " fi)"
  replay6="$(commands6 "$from6" "$to6" keep)"
  if [[ "$(grep -c "^# $case6\. " "$self6")" -ne 1 || -z "$held6" || -z "$replay6" ]]; then
    fail "the $made6 replay: case $case6's header is not once in $self6, or its commands or the replay's markers were not found"
  elif [[ "$replay6" == *run_gate_in* ]]; then
    fail "the $made6 replay runs the gate, which a replay of case $case6 less its gate runs never does: [$(printf '%s\n' "$replay6" | grep run_gate_in | head -n 1)]"
  elif [[ "$held6" != "$replay6" ]]; then
    n6=0
    first6=""
    while IFS= read -r line6; do
      n6=$((n6 + 1))
      [[ "$line6" == "$(printf '%s\n' "$replay6" | sed -n "${n6}p")" ]] || { first6="$line6"; break; }
    done <<< "$held6"
    [[ -n "$first6" ]] || n6=$((n6 + 1))
    fail "the $made6 replay is not case $case6's commands less its gate runs, from line $n6: case $case6 [${first6:-(ends)}], the replay [$(printf '%s\n' "$replay6" | sed -n "${n6}p")]"
  fi
done

if [[ "$part" == all || "$part" == standing ]]; then

# 48. A commit before the start, by ref: V1, whose plan.md carries no stamp,
#     is not refused for want of one, and says the rule did not bind. S0, the
#     start, is bound and judged at its parent V1, whose ledger its stamps are
#     at -- the precondition that the line is the start's doing.
r6 checkout -q --detach "$v1"
status="$(run_gate_in "$tmp/repo6" "$v1")"
if [[ "$status" -ne 0 || "$(done_markers)" -ne 1 ]] \
   || ! grep -qF "Standing not checked: $v1 is not $s0_full or a descendant of it" "$tmp/out.txt" \
   || grep -q '^Standing checked' "$tmp/out.txt"; then
  fail "48: V1, before the start, was refused or did not say the rule does not bind it, exit $status"; show
fi
r6 checkout -q --detach "$s0"
status="$(run_gate_in "$tmp/repo6" "$s0")"
if [[ "$status" -ne 0 || "$(done_markers)" -ne 1 ]] \
   || ! grep -qF "$(standing6 "$s0^" "$stamp_v1")" "$tmp/out.txt"; then
  fail "48: S0, the start, was not judged at its parent and passed, exit $status"; show
fi
r6 checkout -q "$branch6"

# 45. The commit that records a verdict: its block adds a row its parent's
#     ledger does not hold, and its plan.md is still at that ledger. Staged, it
#     passes at HEAD; committed, by ref, at HEAD^.
write_log "$tmp/repo6/adocs/data/S991_sprt.log" 8b8b8b8
echo v2 >> "$tmp/repo6/docs/notes.md"
stage6
block6 "Record S991's H1 for the second sandbox verdict" 8b8b8b8 adocs/data/S991_sprt.log > "$tmp/message.txt"
status="$(run_gate_in "$tmp/repo6" --message "$tmp/message.txt")"
if [[ "$status" -ne 0 || "$(done_markers)" -ne 1 || "$(called)" != "$whole_chain" ]] \
   || ! grep -qF "$(standing6 HEAD "$stamp_v1")" "$tmp/out.txt" \
   || ! grep -q 'SPRT block checked: cand 8b8b8b8 vs ref 5d6e7f8' "$tmp/out.txt"; then
  fail "45: the recording commit, staged, did not pass at HEAD's ledger, exit $status: [$(called)]"; show
fi
r6 commit -q -F "$tmp/message.txt"
v2="$(r6 rev-parse --short HEAD)"
status="$(run_gate_in "$tmp/repo6")"
if [[ "$status" -ne 0 || "$(done_markers)" -ne 1 ]] \
   || ! grep -qF "$(standing6 'HEAD^' "$stamp_v1")" "$tmp/out.txt"; then
  fail "45: the recording commit, by ref, did not pass at HEAD^'s ledger, exit $status"; show
fi
stamp_v2="$(ledger6 --rev HEAD --stamp)"
block_v2="$(ledger6 --rev HEAD)"
if [[ "$stamp_v2" != "from the ledger at $((seed_rows6 + 2)) rows, the last S991 (\`${v2:0:7}\`)" ]]; then
  fail "45 precondition: V2's ledger stamps [$stamp_v2]"
fi

fi

# V2, made as case 45 makes it, for the parts that run a case after 45 and
# not 45 (S415): `stamps` runs 44, `table` and `overrides` 47 and 51 to 56,
# each on the history 45 leaves -- V2 at HEAD, its stamp and its ledger -- as
# under `all`. 45's commands without its gate runs, which read and write
# nothing the history holds, its precondition among them under a label of
# its own; held to case 45 line by line between the markers (above).
if [[ "$part" == stamps || "$part" == table || "$part" == overrides ]]; then
  # the replay of case 45, from here
  write_log "$tmp/repo6/adocs/data/S991_sprt.log" 8b8b8b8
  echo v2 >> "$tmp/repo6/docs/notes.md"
  stage6
  block6 "Record S991's H1 for the second sandbox verdict" 8b8b8b8 adocs/data/S991_sprt.log > "$tmp/message.txt"
  r6 commit -q -F "$tmp/message.txt"
  v2="$(r6 rev-parse --short HEAD)"
  stamp_v2="$(ledger6 --rev HEAD --stamp)"
  block_v2="$(ledger6 --rev HEAD)"
  if [[ "$stamp_v2" != "from the ledger at $((seed_rows6 + 2)) rows, the last S991 (\`${v2:0:7}\`)" ]]; then
    fail "44-56 V2 precondition: V2's ledger stamps [$stamp_v2]"
  fi
  # the replay of case 45, to here
fi

if [[ "$part" == all || "$part" == stamps ]]; then

# 44. The commit after the verdict, plan.md untouched: both stamps and the
#     table a row behind the ledger at HEAD. Refused naming all three, before
#     the suite. Then each bent alone over a plan otherwise at V2's ledger --
#     `<section>|<stamp or ->|<what the marker says>` -- and refused naming
#     that section and not the other: one behind; missing; malformed (no
#     backticks, a leading zero, eight hex digits); twice; ahead; another run;
#     another commit; and a section renamed away. Then plan.md taken out of
#     the index, refused for the file.
echo after >> "$tmp/repo6/docs/notes.md"
stage6
printf 'A documentation commit after the verdict\n' > "$tmp/message.txt"
status="$(run_gate_in "$tmp/repo6" --message "$tmp/message.txt")"
if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 || -n "$(called)" ]] \
   || ! grep -qF "\"Where chesso stands\" is stamped at $((seed_rows6 + 1)) rows, behind the $((seed_rows6 + 2)) the ledger at HEAD holds" "$tmp/out.txt" \
   || ! grep -qF "\"What this costs\" is stamped at $((seed_rows6 + 1)) rows, behind" "$tmp/out.txt" \
   || ! grep -qF "the table and figures under \"The ledger\" are not tools/ledger.py's output at HEAD (the table holds $((seed_rows6 + 1)) rows, the ledger $((seed_rows6 + 2)))" "$tmp/out.txt"; then
  fail "44: a commit a row behind the ledger at HEAD was not refused naming both sections and the table, exit $status: [$(called)]"; show
fi
behind_v2="${stamp_v2/ $((seed_rows6 + 2)) rows/ $((seed_rows6 + 1)) rows}"
for row in "Where chesso stands|$stamp_v1|is stamped at $((seed_rows6 + 1)) rows, behind the $((seed_rows6 + 2))" \
           "What this costs|$stamp_v1|is stamped at $((seed_rows6 + 1)) rows, behind the $((seed_rows6 + 2))" \
           "Where chesso stands|-|carries no stamp, and owes \"$stamp_v2\"" \
           "What this costs|-|carries no stamp" \
           "Where chesso stands|${stamp_v2//\`/}|'s stamp is malformed" \
           "Where chesso stands|${stamp_v2/ at / at 0}|'s stamp is malformed" \
           "What this costs|${stamp_v2/\`)/0\`)}|'s stamp is malformed" \
           "Where chesso stands|$stamp_v2, and again $stamp_v2|carries 2 stamps" \
           "What this costs|${stamp_v2/ $((seed_rows6 + 2)) rows/ $((seed_rows6 + 3)) rows}|is stamped \"from the ledger at $((seed_rows6 + 3)) rows" \
           "Where chesso stands|${stamp_v2/S991/S990}|is stamped \"" \
           "What this costs|${stamp_v2/${v2:0:7}/0000000}|is stamped \"" \
           "What this costs|renamed|has no \"What this costs\" section"; do
  IFS='|' read -r section bent says <<< "$row"
  where="$stamp_v2" costs="$stamp_v2"
  [[ "$bent" == "renamed" ]] || if [[ "$section" == "Where chesso stands" ]]; then where="$bent"; else costs="$bent"; fi
  plan6 "$where" "$costs" "$block_v2"
  if [[ "$bent" == "renamed" ]]; then
    sed -i.bak 's/^## What this costs$/## What it costs/' "$tmp/repo6/adocs/plan.md"
    rm -f "$tmp/repo6/adocs/plan.md.bak"
  fi
  stage6
  status="$(run_gate_in "$tmp/repo6" --message "$tmp/message.txt")"
  [[ "$section" == "Where chesso stands" ]] && other="What this costs" || other="Where chesso stands"
  if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 || -n "$(called)" ]] \
     || ! grep -qF "$section" "$tmp/out.txt" || ! grep -qF -- "$says" "$tmp/out.txt" \
     || grep -qF "\"$other\"" "$tmp/out.txt" || grep -qF '"The ledger"' "$tmp/out.txt"; then
    fail "44/$section [$bent]: not refused naming $section alone and saying [$says], exit $status: [$(called)]"; show
  fi
done
r6 rm -q --cached adocs/plan.md
status="$(run_gate_in "$tmp/repo6" --message "$tmp/message.txt")"
r6 reset -q --hard
if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 || -n "$(called)" ]] \
   || ! grep -qF 'GATE-FAILED: adocs/plan.md is not in the tree under test' "$tmp/out.txt"; then
  fail "44/plan.md gone: a staged commit without plan.md was not refused for it, exit $status: [$(called)]"; show
fi
# And a ledger that does not print at the parent -- a block in its history
# the script cannot parse -- is a refusal naming the script, its own message
# above the marker, on a branch of its own.
r6 checkout -q -b broken6
r6 commit -q --allow-empty -m "Record S993's H1 for a block that does not parse

SPRT | cand 6d6d6d6 vs ref 5d6e7f8"
printf 'A commit over a ledger that does not print\n' > "$tmp/message.txt"
status="$(run_gate_in "$tmp/repo6" --message "$tmp/message.txt")"
r6 checkout -q "$branch6"
r6 branch -q -D broken6
if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 || -n "$(called)" ]] \
   || ! grep -qF 'GATE-FAILED: tools/ledger.py --rev HEAD failed, so plan.md cannot be held to the ledger at HEAD' "$tmp/out.txt" \
   || ! grep -q '^ledger.py: .*SPRT' "$tmp/out.txt"; then
  fail "44/no ledger: a parent whose ledger does not print was not refused naming tools/ledger.py, exit $status: [$(called)]"; show
fi

fi

if [[ "$part" == all || "$part" == standing ]]; then

# 46. Both sections re-derived and stamped at V2's ledger, the table
#     regenerated: staged, it passes through the whole chain. plan.md is read
#     from the index, the tree the commit will hold: the right copy staged and
#     a stale one left unstaged passes the standing, and the gate's own
#     refusal of an unstaged edit is what stops it, after the suite; a stale
#     copy staged under a right one is refused for the standing, before it.
plan6 "$stamp_v2" "$stamp_v2" "$block_v2"
stage6
printf 'Re-derive the standing and the cost at the second verdict\n' > "$tmp/message.txt"
status="$(run_gate_in "$tmp/repo6" --message "$tmp/message.txt")"
if [[ "$status" -ne 0 || "$(done_markers)" -ne 1 || "$(called)" != "$whole_chain" ]] \
   || ! grep -qF "$(standing6 HEAD "$stamp_v2")" "$tmp/out.txt"; then
  fail "46: both sections and the table at the ledger at HEAD did not pass, exit $status: [$(called)]"; show
fi
plan6 "$stamp_v1" "$stamp_v1" "$(ledger6 --rev "$v1")"
status="$(run_gate_in "$tmp/repo6" --message "$tmp/message.txt")"
if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 || "$(called)" != "$whole_chain" ]] \
   || ! grep -qF "$(standing6 HEAD "$stamp_v2")" "$tmp/out.txt" \
   || ! grep -q 'GATE-FAILED: working tree has unstaged changes' "$tmp/out.txt"; then
  fail "46/unstaged stale: the staged plan.md was not the one read, exit $status: [$(called)]"; show
fi
stage6
plan6 "$stamp_v2" "$stamp_v2" "$block_v2"
status="$(run_gate_in "$tmp/repo6" --message "$tmp/message.txt")"
if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 || -n "$(called)" ]] \
   || ! grep -qF "\"What this costs\" is stamped at $((seed_rows6 + 1)) rows" "$tmp/out.txt"; then
  fail "46/staged stale: a stale plan.md staged under a right one passed the standing, exit $status: [$(called)]"; show
fi
stage6
r6 commit -q -F "$tmp/message.txt"
c1="$(r6 rev-parse --short HEAD)"
status="$(run_gate_in "$tmp/repo6")"
if [[ "$status" -ne 0 || "$(done_markers)" -ne 1 ]] \
   || ! grep -qF "$(standing6 'HEAD^' "$stamp_v2")" "$tmp/out.txt"; then
  fail "46: the re-derived commit, by ref, did not pass at HEAD^'s ledger, exit $status"; show
fi

fi

# C1, made as case 46 makes it, for the parts that run a case after 46 and
# not 46 (S415): `table` and `overrides`, on the history 46 leaves -- C1 at
# HEAD on the branch, both sections stamped at V2's ledger and the table its
# output -- as under `all`. 46's commands without its gate runs, the stale
# copies it writes and stages before the right one among them; held to case
# 46 line by line between the markers (above). Then the precondition, that
# the checkout is C1's and clean and the ledger at C1 V2's.
if [[ "$part" == table || "$part" == overrides ]]; then
  # the replay of case 46, from here
  plan6 "$stamp_v2" "$stamp_v2" "$block_v2"
  stage6
  printf 'Re-derive the standing and the cost at the second verdict\n' > "$tmp/message.txt"
  plan6 "$stamp_v1" "$stamp_v1" "$(ledger6 --rev "$v1")"
  stage6
  plan6 "$stamp_v2" "$stamp_v2" "$block_v2"
  stage6
  r6 commit -q -F "$tmp/message.txt"
  c1="$(r6 rev-parse --short HEAD)"
  # the replay of case 46, to here
  if ! r6 diff --quiet HEAD -- || [[ "$(ledger6 --rev HEAD --stamp)" != "$stamp_v2" ]]; then
    fail "47-56 C1 precondition: the checkout is not C1's, clean, or the ledger at C1 is not V2's"
  fi
fi

if [[ "$part" == all || "$part" == table ]]; then

# 47. The table or the figures edited by hand, staged over C1: a row's games, a
#     figure of the paragraph, a row dropped, a row typed in as the next
#     verdict's would be -- refused naming "The ledger" and the two counts,
#     with both stamps right, before the suite; and the section's heading
#     renamed away, refused for the section.
printf 'An edit to the ledger by hand\n' > "$tmp/message.txt"
for edit in "/^| S991 |/s/| 14510 |/| 14511 |/|$((seed_rows6 + 2))" \
            "s/^\\*\\*The ledger holds [a-z-]*:/**The ledger holds ten:/|$((seed_rows6 + 2))" \
            "/^| S990 |/d|$((seed_rows6 + 1))" \
            "/^| S991 |/p|$((seed_rows6 + 3))"; do
  script="${edit%|*}"
  rows="${edit##*|}"
  sed -i.bak "$script" "$tmp/repo6/adocs/plan.md"
  rm -f "$tmp/repo6/adocs/plan.md.bak"
  stage6
  if r6 diff --cached --quiet; then
    fail "47 precondition: [$script] changed nothing in plan.md"
  fi
  status="$(run_gate_in "$tmp/repo6" --message "$tmp/message.txt")"
  r6 reset -q --hard
  if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 || -n "$(called)" ]] \
     || ! grep -qF "the table and figures under \"The ledger\" are not tools/ledger.py's output at HEAD (the table holds $rows rows, the ledger $((seed_rows6 + 2)))" "$tmp/out.txt" \
     || grep -qF '"Where chesso stands"' "$tmp/out.txt"; then
    fail "47 [$script]: a ledger edited by hand was not refused naming \"The ledger\" alone, exit $status: [$(called)]"; show
  fi
done
sed -i.bak 's/^### The ledger: /### The table: /' "$tmp/repo6/adocs/plan.md"
rm -f "$tmp/repo6/adocs/plan.md.bak"
stage6
status="$(run_gate_in "$tmp/repo6" --message "$tmp/message.txt")"
r6 reset -q --hard
if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 || -n "$(called)" ]] \
   || ! grep -qF 'plan.md has no "The ledger" section' "$tmp/out.txt"; then
  fail "47/section gone: a plan.md whose ledger section is renamed away was not refused for it, exit $status: [$(called)]"; show
fi

fi

if [[ "$part" == all || "$part" == standing ]]; then

# 49. <ref> where HEAD holds the ref's tree and two rows more: T, on a side
#     branch from V2, records a third verdict and changes no file, so a
#     checkout of T is V2's tree (the precondition) and the ledger at T holds
#     two rows more than at V2^. V2 by ref is judged at V2^ and passes; T,
#     HEAD, is judged at T^ = V2, a row past its stamps, and refused.
r6 checkout -q -b side6 "$v2"
r6 commit -q --allow-empty -m "$(block6 "Record S992's H1 for the third sandbox verdict" 7c7c7c7 adocs/data/S990_sprt.log)"
if [[ "$(r6 rev-parse 'HEAD^{tree}')" != "$(r6 rev-parse "$v2^{tree}")" ]] \
   || [[ "$(ledger6 --rev HEAD --stamp)" != "from the ledger at $((seed_rows6 + 3)) rows, the last S992 ("* ]]; then
  fail "49 precondition: T is not V2's tree with a ledger two rows past V2^'s"
fi
status="$(run_gate_in "$tmp/repo6" "$v2")"
if [[ "$status" -ne 0 || "$(done_markers)" -ne 1 ]] \
   || ! grep -qF "$(standing6 "$v2^" "$stamp_v1")" "$tmp/out.txt"; then
  fail "49: V2 by ref, HEAD two rows past it, was not judged at V2^ and passed, exit $status"; show
fi
status="$(run_gate_in "$tmp/repo6")"
if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 || -n "$(called)" ]] \
   || ! grep -qF "\"Where chesso stands\" is stamped at $((seed_rows6 + 1)) rows, behind the $((seed_rows6 + 2)) the ledger at HEAD^ holds" "$tmp/out.txt"; then
  fail "49: T, HEAD, was not judged at T^ and refused, exit $status: [$(called)]"; show
fi
r6 checkout -q "$branch6"

# 50. The production start, a golden (DEC-142). Every sandbox runs the gate
#     with `standing_start` replaced -- by S0 here, and before case 44 by a
#     value no sandbox holds -- so no case above reads the value the real
#     history meets, and a digit off or another commit would leave the rule
#     never binding: the gate reads the exit 128 of a name that is no commit as
#     "not bound" (S359's fast check, F2). Read from the gate under test and
#     held to this repository: the full sha of one commit, an ancestor of HEAD,
#     whose subject is the golden below. Re-derived by `git log -1
#     --format=%s <standing_start>`; the start itself by S359's by-ref sweep
#     of the history, which chose it.
golden_start_subject="Restructure the plan for the close of phase one (DEC-394)"
start50="$(sed -n 's/^standing_start=//p' "$gate_script")"
if [[ "$(grep -c '^standing_start=' "$gate_script")" -ne 1 ]] \
   || [[ "$(git -C "$src_root" rev-parse --verify -q "$start50^{commit}")" != "$start50" ]] \
   || ! git -C "$src_root" merge-base --is-ancestor "$start50" HEAD 2> /dev/null \
   || [[ "$(git -C "$src_root" log -1 --format=%s "$start50" 2> /dev/null)" != "$golden_start_subject" ]]; then
  fail "50: standing_start [$start50] is not the full sha of a commit of $src_root, an ancestor of HEAD, subjected [$golden_start_subject]"
fi

fi

if [[ "$part" == all || "$part" == overrides ]]; then

# 51. An override row whose 40-hex sha closes no verdict -- S0's, a commit
#     with no block, standing in for a typo -- staged over C1, plan.md at C1's
#     ledger (S359's fast check, F1). Held to its parent alone it passed, and
#     every commit after it was refused, the one removing it among them.
#     Refused before the suite, in ledger.py's own words naming the row in the
#     index; committed past the gate, refused by ref, naming it in the commit.
override6()
{
  # override6 <full sha> <what>: one row more in the sandbox's override file
  printf '%s\t%s\tS359\n' "$1" "$2" >> "$tmp/repo6/tools/ledger_overrides.tsv"
}
override6 "$s0_full" "the start, which closes no verdict"
stage6
printf 'Correct a ledger row no verdict closed\n' > "$tmp/message.txt"
status="$(run_gate_in "$tmp/repo6" --message "$tmp/message.txt")"
if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 || -n "$(called)" ]] \
   || ! grep -qF "GATE-FAILED: the ledger this commit leaves does not print, so it is refused before the suite" "$tmp/out.txt" \
   || ! grep -qF "tools/ledger.py --pending $tmp/message.txt says [ledger.py: :tools/ledger_overrides.tsv:" "$tmp/out.txt" \
   || ! grep -qF "$s0_full closes no verdict the ledger prints" "$tmp/out.txt"; then
  fail "51: a staged override row closing no verdict was not refused before the suite in ledger.py's words, exit $status: [$(called)]"; show
fi
r6 commit -q -F "$tmp/message.txt"
b51="$(r6 rev-parse HEAD)"
status="$(run_gate_in "$tmp/repo6" "$b51")"
if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 || -n "$(called)" ]] \
   || ! grep -qF "tools/ledger.py --rev $b51 says [ledger.py: ${b51:0:7}:tools/ledger_overrides.tsv:" "$tmp/out.txt" \
   || ! grep -qF "$s0_full closes no verdict the ledger prints" "$tmp/out.txt"; then
  fail "51: the row, committed past the gate, passed by ref, exit $status: [$(called)]"; show
fi
r6 reset -q --hard "$c1"

fi

if [[ "$part" == all || "$part" == table ]]; then

# 52. A verdict whose subject names no step: the block whole over its log,
#     under "Record the H1 for a demo rule, step id left out". DEC-220's check
#     reads no subject and the parent's ledger holds no row of it, so it passed,
#     and no override row could rescue the commits after it, since the parser
#     refuses the subject before any override is applied (F1). Refused before
#     the suite, staged and by ref; the same block under a subject naming its
#     step, S995, passes staged and by ref.
write_log "$tmp/repo6/adocs/data/S995_sprt.log" 5f5f5f5
stage6
block6 "Record the H1 for a demo rule, step id left out" 5f5f5f5 adocs/data/S995_sprt.log > "$tmp/message.txt"
block6 "Record S995's H1 for a demo rule" 5f5f5f5 adocs/data/S995_sprt.log > "$tmp/message52.txt"
status="$(run_gate_in "$tmp/repo6" --message "$tmp/message.txt")"
if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 || -n "$(called)" ]] \
   || ! grep -qF "GATE-FAILED: the ledger this commit leaves does not print, so it is refused before the suite" "$tmp/out.txt" \
   || ! grep -qF "tools/ledger.py --pending $tmp/message.txt says [ledger.py: subject [Record the H1 for a demo rule, step id left out] carries no S<nnn> run id" "$tmp/out.txt"; then
  fail "52: a staged verdict whose subject names no step was not refused before the suite in ledger.py's words, exit $status: [$(called)]"; show
fi
status="$(run_gate_in "$tmp/repo6" --message "$tmp/message52.txt")"
if [[ "$status" -ne 0 || "$(done_markers)" -ne 1 || "$(called)" != "$whole_chain" ]] \
   || ! grep -qF "$(standing6 HEAD "$stamp_v2")" "$tmp/out.txt"; then
  fail "52: the same block under a subject naming its step did not pass staged, exit $status: [$(called)]"; show
fi
r6 commit -q -F "$tmp/message.txt"
n52="$(r6 rev-parse HEAD)"
status="$(run_gate_in "$tmp/repo6" "$n52")"
if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 || -n "$(called)" ]] \
   || ! grep -qF "tools/ledger.py --rev $n52 says [ledger.py: subject [Record the H1 for a demo rule, step id left out] carries no S<nnn> run id" "$tmp/out.txt"; then
  fail "52: the verdict naming no step, committed past the gate, passed by ref, exit $status: [$(called)]"; show
fi
r6 reset -q --hard "$c1"
write_log "$tmp/repo6/adocs/data/S995_sprt.log" 5f5f5f5
stage6
r6 commit -q -F "$tmp/message52.txt"
g52="$(r6 rev-parse HEAD)"
status="$(run_gate_in "$tmp/repo6" "$g52")"
if [[ "$status" -ne 0 || "$(done_markers)" -ne 1 ]] \
   || ! grep -qF "$(standing6 "$g52^" "$stamp_v2")" "$tmp/out.txt"; then
  fail "52: the verdict naming its step did not pass by ref, exit $status"; show
fi
r6 reset -q --hard "$c1"

fi

if [[ "$part" == all || "$part" == overrides ]]; then

# 53. A verdict whose subject names its step and reads out garbled, and the
#     commits its correction costs. V3, "Ship S994's demo rule on its H1
#     (S994)", passes as any recording commit does. C carries the override
#     row and plan.md at `tools/ledger.py --rev HEAD`, V3's ledger with the row
#     still garbled, since plan.md is held to the ledger at the parent and the
#     parent holds no row: it passes staged and by ref, and the plain run's
#     table, which reads the staged row, is refused naming `--rev HEAD`. C+1 is
#     refused until plan.md is at `--rev HEAD` again, the row corrected; the
#     stamps do not move, the row's run being the subject's. Two commits after
#     the verdict, the count DEV_MANUAL.md gives.
write_log "$tmp/repo6/adocs/data/S994_sprt.log" 4e4e4e4
stage6
block6 "Ship S994's demo rule on its H1 (S994)" 4e4e4e4 adocs/data/S994_sprt.log > "$tmp/message.txt"
status="$(run_gate_in "$tmp/repo6" --message "$tmp/message.txt")"
if [[ "$status" -ne 0 || "$(done_markers)" -ne 1 || "$(called)" != "$whole_chain" ]] \
   || ! grep -qF "$(standing6 HEAD "$stamp_v2")" "$tmp/out.txt"; then
  fail "53: V3, recording a verdict on a garbled subject, did not pass, exit $status: [$(called)]"; show
fi
r6 commit -q -F "$tmp/message.txt"
v3="$(r6 rev-parse HEAD)"
stamp_v3="$(ledger6 --rev HEAD --stamp)"
block_v3="$(ledger6 --rev HEAD)"
if [[ "$block_v3" != *"| S994 | Ship 's demo rule on its H1 (S994) |"* ]] \
   || [[ "$stamp_v3" != "from the ledger at $((seed_rows6 + 3)) rows, the last S994 (\`${v3:0:7}\`)" ]]; then
  fail "53 precondition: V3's row does not read out garbled, or its stamp is [$stamp_v3]"
fi
override6 "$v3" "the demo rule"
plan6 "$stamp_v3" "$stamp_v3" "$(ledger6)"
stage6
printf 'Correct the S994 row and re-derive at its verdict\n' > "$tmp/message.txt"
status="$(run_gate_in "$tmp/repo6" --message "$tmp/message.txt")"
if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 || -n "$(called)" ]] \
   || ! grep -qF "not tools/ledger.py's output at HEAD (the table holds $((seed_rows6 + 3)) rows, the ledger $((seed_rows6 + 3))): run python3 tools/ledger.py --rev HEAD and replace both, whole" "$tmp/out.txt"; then
  fail "53: C with the plain run's table was not refused naming --rev HEAD, exit $status: [$(called)]"; show
fi
plan6 "$stamp_v3" "$stamp_v3" "$block_v3"
stage6
status="$(run_gate_in "$tmp/repo6" --message "$tmp/message.txt")"
if [[ "$status" -ne 0 || "$(done_markers)" -ne 1 || "$(called)" != "$whole_chain" ]] \
   || ! grep -qF "$(standing6 HEAD "$stamp_v3")" "$tmp/out.txt"; then
  fail "53: C, the row with plan.md at --rev HEAD, did not pass staged, exit $status: [$(called)]"; show
fi
r6 commit -q -F "$tmp/message.txt"
c53="$(r6 rev-parse HEAD)"
status="$(run_gate_in "$tmp/repo6" "$c53")"
if [[ "$status" -ne 0 || "$(done_markers)" -ne 1 ]] \
   || ! grep -qF "$(standing6 "$c53^" "$stamp_v3")" "$tmp/out.txt"; then
  fail "53: C did not pass by ref at its parent, exit $status"; show
fi
echo c2 >> "$tmp/repo6/docs/notes.md"
stage6
printf 'A documentation commit after the correction\n' > "$tmp/message.txt"
status="$(run_gate_in "$tmp/repo6" --message "$tmp/message.txt")"
if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 || -n "$(called)" ]] \
   || ! grep -qF "not tools/ledger.py's output at HEAD (the table holds $((seed_rows6 + 3)) rows, the ledger $((seed_rows6 + 3))): run python3 tools/ledger.py --rev HEAD and replace both, whole" "$tmp/out.txt"; then
  fail "53: C+1 over the uncorrected table was not refused, exit $status: [$(called)]"; show
fi
if [[ "$(ledger6 --rev HEAD --stamp)" != "$stamp_v3" ]] \
   || [[ "$(ledger6 --rev HEAD)" != *"| S994 | the demo rule |"* ]]; then
  fail "53 precondition: the ledger at C is not the corrected row under V3's stamp"
fi
plan6 "$stamp_v3" "$stamp_v3" "$(ledger6 --rev HEAD)"
stage6
status="$(run_gate_in "$tmp/repo6" --message "$tmp/message.txt")"
if [[ "$status" -ne 0 || "$(done_markers)" -ne 1 || "$(called)" != "$whole_chain" ]] \
   || ! grep -qF "$(standing6 HEAD "$stamp_v3")" "$tmp/out.txt"; then
  fail "53: C+1 with the corrected table did not pass, exit $status: [$(called)]"; show
fi
r6 reset -q --hard "$c1"

fi

if [[ "$part" == all || "$part" == table ]]; then

# 54. By ref with HEAD on another commit (S359's fast check, F4): HEAD
#     detached at V2, whose plan.md is stamped at V1, and the index and the
#     working tree read to C1's tree, the checkout S350's tree check accepts for
#     C1. C1 by ref is read from C1 and not from HEAD, and passes at C1^.
r6 checkout -q --detach "$v2"
r6 read-tree --reset -u "$c1"
if r6 diff --quiet HEAD "$c1" -- adocs/plan.md || ! r6 diff --quiet "$c1" --; then
  fail "54 precondition: HEAD's plan.md is C1's, or the checkout is not C1's tree"
fi
status="$(run_gate_in "$tmp/repo6" "$c1")"
if [[ "$status" -ne 0 || "$(done_markers)" -ne 1 ]] \
   || ! grep -qF "$(standing6 "$c1^" "$stamp_v2")" "$tmp/out.txt"; then
  fail "54: C1 by ref, HEAD at V2, was not read from C1 and passed at C1^, exit $status"; show
fi

# 55. The other way about: HEAD at C1, after the start, and the checkout V1's
#     tree, before it. It is the ref the rule asks about, not HEAD: V1 by ref
#     is not bound, and passes.
r6 checkout -q -f --detach "$c1"
r6 read-tree --reset -u "$v1"
if ! r6 diff --quiet "$v1" --; then
  fail "55 precondition: the checkout is not V1's tree"
fi
status="$(run_gate_in "$tmp/repo6" "$v1")"
if [[ "$status" -ne 0 || "$(done_markers)" -ne 1 ]] \
   || ! grep -qF "Standing not checked: $v1 is not $s0_full or a descendant of it" "$tmp/out.txt"; then
  fail "55: V1 by ref, HEAD at C1, was bound or refused, exit $status"; show
fi
r6 checkout -q -f "$branch6"

fi

if [[ "$part" == all || "$part" == overrides ]]; then

# 56. The table's header line is compared with the rest (R14 of S359's fast
#     check): a seventh column on it, past the two cells the table's range
#     starts on, staged over C1 with both stamps right, is refused naming "The
#     ledger" and the command that prints what it is held to, `--rev HEAD`
#     (F3); committed past the gate, by ref, the command names `--rev <ref>^`.
plan6 "$stamp_v2" "$stamp_v2" "${block_v2/| bounds | verdict |/| bounds | verdict | note |}"
stage6
printf 'A seventh column on the ledger by hand\n' > "$tmp/message.txt"
status="$(run_gate_in "$tmp/repo6" --message "$tmp/message.txt")"
if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 || -n "$(called)" ]] \
   || ! grep -qF "the table and figures under \"The ledger\" are not tools/ledger.py's output at HEAD (the table holds $((seed_rows6 + 2)) rows, the ledger $((seed_rows6 + 2))): run python3 tools/ledger.py --rev HEAD and replace both, whole" "$tmp/out.txt" \
   || grep -qF '"Where chesso stands"' "$tmp/out.txt"; then
  fail "56: a header line bent past its first two cells was not refused naming \"The ledger\" and --rev HEAD, exit $status: [$(called)]"; show
fi
r6 commit -q -F "$tmp/message.txt"
h56="$(r6 rev-parse HEAD)"
status="$(run_gate_in "$tmp/repo6" "$h56")"
if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 || -n "$(called)" ]] \
   || ! grep -qF "not tools/ledger.py's output at $h56^ (the table holds $((seed_rows6 + 2)) rows, the ledger $((seed_rows6 + 2))): run python3 tools/ledger.py --rev $h56^ and replace both, whole" "$tmp/out.txt"; then
  fail "56: the bent header, committed past the gate, was not refused by ref naming --rev <ref>^, exit $status: [$(called)]"; show
fi
r6 reset -q --hard "$c1"
fi
rm -rf "$tmp/repo6"
fi

if [[ "$part" == all || "$part" == tree || "$part" == links || "$part" == probe || "$part" == stops ]]; then

# --- The tree a commit holds and a binary that never answers, cases 57 to 64
# (S400) ---------------------------------------------------------------------
#
# Since S405 two parts run them, each in its cases' order, the sandbox built
# for both and for a third: `probe` cases 60 and 61, `tree` the rest and
# S405's 71, `stops` S405's 72 and 73. One part read 45 to 54 s of its 60 at
# nice 10 under a full nice-0 load, and timed out at nice 19 (DEV_MANUAL.md,
# "The gate"). Since S408 a fourth, `links`, runs 62 and 71, which reads the
# log 62 commits, and `tree` keeps 57 to 59, 63 and 64: `tree` with 71 read 34
# to 35 s of its 60 there.
#
# A seventh scratch repository carrying this repository's own .gitignore, so
# `build-*`, `build` and `.ref-builds` are ignored there as here. Its gate is
# the gate under test with `probe_deadline` set to 3 s, the one line it does
# not share (the precondition asserts it); case 63 holds the production value.
# Its binary benches 12345 at once unless a case plants another.
src_root7="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
sleep_bin="$(command -v sleep)"
ps_bin="$(command -v ps)"
deadline7=3
mkdir -p "$tmp/repo7/tools" "$tmp/repo7/src" "$tmp/repo7/build/src" "$tmp/repo7/adocs/data" \
         "$tmp/repo7/docs"
cp "$src_root7/.gitignore" "$tmp/repo7/.gitignore"
sed "s/^probe_deadline=[0-9]*\$/probe_deadline=$deadline7/" "$gate_script" > "$tmp/repo7/tools/gate.sh"
chmod +x "$tmp/repo7/tools/gate.sh"
cp "$tmp/repo/clang-format.sh" "$tmp/repo7/clang-format.sh"
set_cache "$tmp/repo7" build Release OFF
set_cache "$tmp/repo7" build-tune Release ON
r7()
{
  git -C "$tmp/repo7" "$@"
}
stub7()
{
  # stub7 <path> <body>: an executable sh script at <path>
  mkdir -p "$(dirname "$1")"
  printf '#!/bin/sh\n%s\n' "$2" > "$1"
  chmod +x "$1"
}
bench7="cat > /dev/null
echo 'chesso bench' >> '$calls'
echo 'bestmove e2e4'
echo '12345 nodes 999 nps'"
# hang7 <call>: a body that records <call> in calls.log, then its own PID and
# its child's in hang7.pids, and waits on a 20 s sleep it started.
hang7()
{
  printf "echo '%s' >> '%s'\necho \$\$ > '%s'\n'%s' 20 &\necho \$! >> '%s'\nwait" \
    "$1" "$calls" "$tmp/hang7.pids" "$sleep_bin" "$tmp/hang7.pids"
}
# gone7: the PIDs hang7.pids names that are still alive, asked by PID, a
# zombie counting as gone; each is killed after it is named, so no case
# leaves one behind.
gone7()
{
  local pid state tries
  for pid in $(cat "$tmp/hang7.pids" 2> /dev/null); do
    for tries in 1 2 3 4 5 6 7 8 9 10; do
      state="$("$ps_bin" -o stat= -p "$pid" 2> /dev/null || true)"
      case "$state" in "" | Z*) break ;; esac
      "$sleep_bin" 0.2
    done
    case "$state" in
      "" | Z*) ;;
      *)
        echo "$pid"
        kill -9 "$pid" 2> /dev/null || true
        ;;
    esac
  done
}
stub7 "$tmp/repo7/build/src/chesso" "$bench7"
r7 init -q
r7 config user.email smoke@example.invalid
r7 config user.name smoke
echo a > "$tmp/repo7/src/a.cpp"
echo b > "$tmp/repo7/src/b.cpp"
echo notes > "$tmp/repo7/docs/notes.md"
r7 add .gitignore src docs
r7 commit -q -m "root

Bench: 12345"
if [[ "$(grep -c "^probe_deadline=$deadline7\$" "$tmp/repo7/tools/gate.sh")" -ne 1 ]] \
   || ! r7 check-ignore -q build/src/chesso || ! r7 check-ignore -q .ref-builds/x; then
  fail "57-64 precondition: the sandbox's gate does not carry a $deadline7 s deadline, or this repository's .gitignore does not ignore build/ and .ref-builds/ there"
fi
status="$(run_gate_in "$tmp/repo7")"
if [[ "$status" -ne 0 || "$(called)" != "$whole_chain" ]] || ! grep -q '^GATE-DONE 12345$' "$tmp/out.txt"; then
  fail "57-64 precondition: the sandbox's root, clean, did not pass the whole chain, exit $status: [$(called)]"; show
fi
printf 'A documentation change\n' > "$tmp/message_docs.txt"
fi

if [[ "$part" == all || "$part" == tree ]]; then

# 57. A staged change that left a new source unadded (S400's (a)): src/a.cpp
#     edited and staged, src/new.cpp written and never added. Until S400
#     --message passed it through the whole chain, its `git diff --quiet`
#     blind to an untracked file, on a binary the glob built with src/new.cpp
#     in it; refused naming it, nothing called. The precondition: the same
#     change with src/new.cpp staged passes the whole chain.
echo "a calls into new" >> "$tmp/repo7/src/a.cpp"
r7 add src/a.cpp
echo new > "$tmp/repo7/src/new.cpp"
printf 'Call into a new source\n\nBench: 12345\n' > "$tmp/message57.txt"
status="$(run_gate_in "$tmp/repo7" --message "$tmp/message57.txt")"
if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 || -n "$(called)" ]] \
   || ! grep -q '^GATE-FAILED: untracked under src/.* the staged tree does not hold.*\[src/new.cpp\]' "$tmp/out.txt"; then
  fail "57: a new source left unadded was not refused by name before the suite in --message mode, exit $status: [$(called)]"; show
fi
r7 add src/new.cpp
status="$(run_gate_in "$tmp/repo7" --message "$tmp/message57.txt")"
if [[ "$status" -ne 0 || "$(called)" != "$whole_chain" ]] || ! grep -q '^GATE-DONE 12345$' "$tmp/out.txt"; then
  fail "57: the same change with the new source staged did not pass the whole chain, exit $status: [$(called)]"; show
fi
r7 reset -q --hard

# 58. An ignored source (S400's (b)). This repository's .gitignore matches
#     `build-*` at any depth, so src/build-x.cpp is ignored, and S350's
#     question, `git ls-files --others --exclude-standard`, lists nothing (the
#     precondition), while the glob compiles it. By ref, and in --message mode
#     over a documentation change, the gate passed it through the whole chain
#     until S400; refused each way naming it, nothing called. An ignored
#     directory under src/ is named once, by its name; an empty directory,
#     which holds nothing to compile, passes the whole chain. And an ignored
#     header, src/tmp.hpp, which .gitignore matches by name and a source can
#     include, is refused each way in each mode's words: the rule is every
#     file git does not track, not `*.cpp` (S400's fast check, its F2 and R07).
echo x > "$tmp/repo7/src/build-x.cpp"
if ! r7 check-ignore -q src/build-x.cpp || [[ -n "$(r7 ls-files --others --exclude-standard -- src/)" ]]; then
  fail "58 precondition: src/build-x.cpp is not ignored, or S350's question lists it"
fi
for how in ref message; do
  if [[ "$how" == message ]]; then
    echo 58 >> "$tmp/repo7/docs/notes.md"
    r7 add docs/notes.md
    status="$(run_gate_in "$tmp/repo7" --message "$tmp/message_docs.txt")"
  else
    status="$(run_gate_in "$tmp/repo7")"
  fi
  if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 || -n "$(called)" ]] \
     || ! grep -q '^GATE-FAILED: untracked under src/.*ignored or not: \[src/build-x.cpp\]' "$tmp/out.txt"; then
    fail "58/$how: an ignored src/build-x.cpp was not refused by name before the suite, exit $status: [$(called)]"; show
  fi
done
rm -f "$tmp/repo7/src/build-x.cpp"
mkdir -p "$tmp/repo7/src/build-dir/sub"
echo o > "$tmp/repo7/src/build-dir/sub/q.o"
status="$(run_gate_in "$tmp/repo7" --message "$tmp/message_docs.txt")"
if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 || -n "$(called)" ]] \
   || ! grep -q '^GATE-FAILED: untracked under src/.*: \[src/build-dir/\]' "$tmp/out.txt"; then
  fail "58/directory: an ignored directory under src/ was not refused once by its name, exit $status: [$(called)]"; show
fi
rm -rf "$tmp/repo7/src/build-dir"
mkdir -p "$tmp/repo7/src/empty"
status="$(run_gate_in "$tmp/repo7" --message "$tmp/message_docs.txt")"
rmdir "$tmp/repo7/src/empty"
if [[ "$status" -ne 0 || "$(called)" != "$whole_chain" ]]; then
  fail "58/empty: an empty directory under src/ was refused, exit $status: [$(called)]"; show
fi
r7 reset -q --hard
echo '#define TMP 1' > "$tmp/repo7/src/tmp.hpp"
if ! r7 check-ignore -q src/tmp.hpp; then
  fail "58/header precondition: src/tmp.hpp is not ignored"
fi
for how in ref message; do
  if [[ "$how" == message ]]; then
    echo 58h >> "$tmp/repo7/docs/notes.md"
    r7 add docs/notes.md
    status="$(run_gate_in "$tmp/repo7" --message "$tmp/message_docs.txt")"
    words58="and the staged tree does not hold, ignored or not: [src/tmp.hpp]; git add what the commit holds and remove the rest"
  else
    status="$(run_gate_in "$tmp/repo7")"
    words58="and HEAD does not hold, ignored or not: [src/tmp.hpp]; remove them or run the gate from a checkout of HEAD"
  fi
  if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 || -n "$(called)" ]] \
     || ! grep -qF 'GATE-FAILED: untracked under src/' "$tmp/out.txt" \
     || ! grep -qF "$words58" "$tmp/out.txt"; then
    fail "58/header/$how: an ignored src/tmp.hpp was not refused by name before the suite in its mode's words, exit $status: [$(called)]"; show
  fi
done
rm -f "$tmp/repo7/src/tmp.hpp"
r7 reset -q --hard

# 59. A path under src/ whose index flag hides its working file (S400's (c)).
#     `<update-index flags>|<flag named>|<path>|<state>|<reason or green>`:
#     src/a.cpp assume-unchanged and edited; src/b.cpp skip-worktree and
#     absent, as a sparse checkout leaves it, skip-worktree and edited, and
#     both flags and edited (`git ls-files -v` tags those `h`, `S` and `s`;
#     one `git update-index` call sets one flag);
#     and src/link.cpp, a link to a.cpp, assume-unchanged and untouched, which
#     `git hash-object` reads through to a.cpp and never as the link's own
#     blob; and src/x.hpp, a header, assume-unchanged and edited, since the
#     rule is every path under src/, not `*.cpp` (S400's fast check, its F2).
#     Each time `git diff` reads the checkout as HEAD's and the working
#     tree as the index (the precondition), and by ref, and in --message mode
#     over a documentation change, the gate passed through the whole chain
#     until S400; refused each way naming the path, its flag and why, nothing
#     called, and naming what the suite would not build in its mode's words,
#     HEAD by ref and the staged tree under --message (the fast check's R07).
#     src/a.cpp assume-unchanged and untouched, its index blob, passes
#     the whole chain each way: the rule is the file's, not the flag's. Then
#     docs/notes.md assume-unchanged and edited, outside src/, passes
#     --message: the rule is src/'s.
ln -s a.cpp "$tmp/repo7/src/link.cpp"
echo '#pragma once' > "$tmp/repo7/src/x.hpp"
r7 add src/link.cpp src/x.hpp
r7 commit -q -m "a link and a header under src/

Bench: 12345"
for row in "--assume-unchanged|assume-unchanged|src/a.cpp|edited|not its index blob" \
           "--skip-worktree|skip-worktree|src/b.cpp|absent|no such file" \
           "--skip-worktree|skip-worktree|src/b.cpp|edited|not its index blob" \
           "--skip-worktree --assume-unchanged|skip-worktree, assume-unchanged|src/b.cpp|edited|not its index blob" \
           "--assume-unchanged|assume-unchanged|src/link.cpp|untouched|not its index blob" \
           "--assume-unchanged|assume-unchanged|src/x.hpp|edited|not its index blob" \
           "--assume-unchanged|assume-unchanged|src/a.cpp|untouched|green"; do
  IFS='|' read -r flags flag path state reason <<< "$row"
  for option in $flags; do
    r7 update-index "$option" "$path"
  done
  case "$state" in
    edited) echo edit >> "$tmp/repo7/$path" ;;
    absent) rm -f "$tmp/repo7/$path" ;;
  esac
  if ! r7 diff --quiet HEAD -- || ! r7 diff --quiet; then
    fail "59/$flags $path $state precondition: git diff does not read the checkout as HEAD's"
  fi
  for how in ref message; do
    if [[ "$how" == message ]]; then
      echo "$row" >> "$tmp/repo7/docs/notes.md"
      r7 add docs/notes.md
      status="$(run_gate_in "$tmp/repo7" --message "$tmp/message_docs.txt")"
    else
      status="$(run_gate_in "$tmp/repo7")"
    fi
    if [[ "$reason" == green ]]; then
      if [[ "$status" -ne 0 || "$(called)" != "$whole_chain" ]]; then
        fail "59/$flags $path $state/$how: a flagged file that is its index blob was refused, exit $status: [$(called)]"; show
      fi
      continue
    fi
    if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 || -n "$(called)" ]] \
       || ! grep -qF 'GATE-FAILED: an index flag hides from git a file under src/' "$tmp/out.txt" \
       || ! grep -qF "[$path ($flag, $reason)]" "$tmp/out.txt"; then
      fail "59/$flags $path $state/$how: $path was not refused naming its flag and [$reason] before the suite, exit $status: [$(called)]"; show
    fi
    holder59="HEAD"
    [[ "$how" == ref ]] || holder59="the staged tree"
    if ! grep -qF "that the build reads, so $holder59 is not what the suite would build" "$tmp/out.txt"; then
      fail "59/$flags $path $state/$how: the refusal did not name [$holder59] as what the suite would not build"; show
    fi
  done
  r7 update-index --no-skip-worktree "$path"
  r7 update-index --no-assume-unchanged "$path"
  if [[ -n "$(r7 ls-files -v -- src/ | grep -v '^H ' || true)" ]]; then
    fail "59/$flags $path $state: a flag outlived its row: [$(r7 ls-files -v -- src/ | tr '\n' ' ')]"
  fi
  r7 reset -q --hard
done
r7 update-index --assume-unchanged docs/notes.md
echo edit >> "$tmp/repo7/docs/notes.md"
status="$(run_gate_in "$tmp/repo7" --message "$tmp/message_docs.txt")"
r7 update-index --no-assume-unchanged docs/notes.md
r7 checkout -q -- docs/notes.md
if [[ "$status" -ne 0 || "$(called)" != "$whole_chain" ]]; then
  fail "59/elsewhere: a flagged file outside src/ was refused, exit $status: [$(called)]"; show
fi
fi

if [[ "$part" == all || "$part" == probe ]]; then

# 60. A binary that never answers (S400's (d)): hang7's stub, which waits on
#     a 20 s sleep it started, against the sandbox's 3 s deadline. Rows
#     `<row>|<binary the marker names>|<command>|<calls after the chain>`, all
#     by ref on S, which claims `No functional change` over a documentation
#     commit P, with --build-parent: build/src/chesso hanging on `bench`;
#     build/src/chesso printing a line every 0.5 s for 20 s from a child it
#     started, then its signature, so the deadline is the whole run's and not
#     the silence after each line (S400's fast check, its F1); a cached parent
#     hanging on `uci`; and one answering `uci` with P's id and hanging on
#     `bench`. Until S400 the gate waited out each stub's 20 s;
#     each now returns inside 10 s, after the suite, with one GATE-FAILED naming
#     the binary, the command and the deadline, and the stub and its child are
#     gone from the process table. And a binary silent for 1 s before it
#     answers is read whole: GATE-DONE through the whole chain. And the
#     deadline counts from the binary's start, not the gate's (F1 again): the
#     suite's last call, the sandbox's clang-format.sh, sleeps 4 s, past the
#     deadline, as a real suite takes minutes, before an ordinary bench, and
#     the gate ends GATE-DONE through the whole chain, the precondition being
#     that it ran longer than the deadline.
echo 60 >> "$tmp/repo7/docs/notes.md"
r7 add docs/notes.md
r7 commit -q -m "a documentation change"
p7="$(r7 rev-parse --short HEAD)"
p7_full="$(r7 rev-parse HEAD)"
cache7="$tmp/repo7/.ref-builds/$p7/build/src"
named7="$(lexical_path "$cache7")"
echo s >> "$tmp/repo7/src/a.cpp"
r7 add src/a.cpp
r7 commit -q -m "S, a src change that claims no functional change

No functional change"
for row in "bench|build/src/chesso|bench|" \
           "printing|build/src/chesso|bench|" \
           "uci|$named7/chesso|uci| [parent uci]" \
           "parent bench|$named7/chesso|bench| [parent uci] [parent bench]"; do
  IFS='|' read -r what binary command after <<< "$row"
  rm -f "$tmp/hang7.pids"
  case "$what" in
    bench)
      stub7 "$tmp/repo7/build/src/chesso" "cat > /dev/null
$(hang7 'chesso bench')"
      ;;
    printing)
      stub7 "$tmp/repo7/build/src/chesso" "cat > /dev/null
echo 'chesso bench' >> '$calls'
echo \$\$ > '$tmp/hang7.pids'
( i=0; while [ \$i -lt 40 ]; do echo \"info string \$i\"; '$sleep_bin' 0.5; i=\$((i + 1)); done ) &
echo \$! >> '$tmp/hang7.pids'
wait
echo 'bestmove e2e4'
echo '12345 nodes 999 nps'"
      ;;
    uci)
      stub7 "$cache7/chesso" "cat > /dev/null
$(hang7 'parent uci')"
      ;;
    *)
      stub7 "$cache7/chesso" "input=\"\$(cat)\"
case \"\$input\" in *uci*) echo 'parent uci' >> '$calls'; echo 'id name Chesso $p7_full native' ;; esac
case \"\$input\" in *bench*)
$(hang7 'parent bench')
;; esac"
      ;;
  esac
  started7=$SECONDS
  status="$(run_gate_in "$tmp/repo7" --build-parent)"
  elapsed7=$((SECONDS - started7))
  alive7="$(gone7)"
  stub7 "$tmp/repo7/build/src/chesso" "$bench7"
  if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 || "$(called)" != "$whole_chain$after" ]] \
     || ! grep -qF "GATE-FAILED: [$binary] did not end '$command' within the gate's $deadline7 s deadline" "$tmp/out.txt"; then
    fail "60/$what: a binary that never answers was not refused naming [$binary] and the deadline after the suite, exit $status: [$(called)]"; show
  fi
  if ((elapsed7 >= 10)); then
    fail "60/$what: the gate took $elapsed7 s over a binary that never answers, with a $deadline7 s deadline"
  fi
  if [[ "$(wc -l < "$tmp/hang7.pids" 2> /dev/null | tr -d ' ')" != 2 ]]; then
    fail "60/$what precondition: the stub did not record itself and its sleep"
  elif [[ -n "$alive7" ]]; then
    fail "60/$what: the stub or its sleep outlived the gate: [${alive7//$'\n'/ }]"
  fi
done
rm -rf "$tmp/repo7/.ref-builds"
stub7 "$tmp/repo7/build/src/chesso" "cat > /dev/null
echo 'chesso bench' >> '$calls'
'$sleep_bin' 1
echo 'bestmove e2e4'
echo '12345 nodes 999 nps'"
status="$(run_gate_in "$tmp/repo7")"
stub7 "$tmp/repo7/build/src/chesso" "$bench7"
if [[ "$status" -ne 0 || "$(called)" != "$whole_chain" ]] || ! grep -q '^GATE-DONE 12345 (no functional change)$' "$tmp/out.txt"; then
  fail "60/late: a binary silent for 1 s of the $deadline7 s deadline was not read whole, exit $status: [$(called)]"; show
fi
cat > "$tmp/repo7/clang-format.sh" << STUB
#!/bin/sh
echo "clang-format.sh \$*" >> "$calls"
'$sleep_bin' 4
exit 0
STUB
started7=$SECONDS
status="$(run_gate_in "$tmp/repo7")"
elapsed7=$((SECONDS - started7))
cp "$tmp/repo/clang-format.sh" "$tmp/repo7/clang-format.sh"
if ((elapsed7 <= deadline7)); then
  fail "60/slow suite precondition: the gate ran $elapsed7 s, not past the $deadline7 s deadline"
fi
if [[ "$status" -ne 0 || "$(called)" != "$whole_chain" ]] || ! grep -q '^GATE-DONE 12345 (no functional change)$' "$tmp/out.txt"; then
  fail "60/slow suite: an ordinary bench after a suite longer than the $deadline7 s deadline was not read, exit $status: [$(called)]"; show
fi

# 61. Output that stops short of the probe's last line: a binary that kills
#     the subshell reading it (its parent's parent), then prints its signature
#     and exits, so its output ends with no exit status after it. Refused at
#     once, naming the binary, not read as a bench: "stopped printing" is the
#     gate's words for an end before the deadline, so no clock is read here.
stub7 "$tmp/repo7/build/src/chesso" "cat > /dev/null
echo 'chesso bench' >> '$calls'
kill -9 \"\$('$ps_bin' -o ppid= -p \"\$PPID\" | tr -d ' ')\"
echo 'bestmove e2e4'
echo '12345 nodes 999 nps'"
started7=$SECONDS
status="$(run_gate_in "$tmp/repo7")"
elapsed7=$((SECONDS - started7))
stub7 "$tmp/repo7/build/src/chesso" "$bench7"
if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 || "$(called)" != "$whole_chain" ]] \
   || ! grep -qF "GATE-FAILED: [build/src/chesso] stopped printing after " "$tmp/out.txt"; then
  fail "61: output ending before the probe's exit status was not refused at once naming the binary, exit $status after $elapsed7 s: [$(called)]"; show
fi
# And a signature on a last line with no newline is still read, as the plain
# pipeline read it: the probe's exit status starts a line of its own.
stub7 "$tmp/repo7/build/src/chesso" "cat > /dev/null
echo 'chesso bench' >> '$calls'
echo 'bestmove e2e4'
printf '12345 nodes 999 nps'"
status="$(run_gate_in "$tmp/repo7")"
stub7 "$tmp/repo7/build/src/chesso" "$bench7"
if [[ "$status" -ne 0 || "$(called)" != "$whole_chain" ]] || ! grep -q '^GATE-DONE 12345 (no functional change)$' "$tmp/out.txt"; then
  fail "61/no newline: a signature on an unterminated last line was not read, exit $status: [$(called)]"; show
fi
fi

if [[ "$part" == all || "$part" == links ]]; then

# 62. A `Log |` path not spelt as git names the file (S400's (e)): S999's
#     log, tracked, named as `adocs/data/./`, `adocs/data//` and
#     `adocs/data/../data/` spell it. For each, message mode's two questions,
#     `[[ -f ]]` and `git ls-files --error-unmatch`, find the file and ref
#     mode's `HEAD:<path>` lookup finds nothing (the precondition), so until
#     S400 --message read the log and passed and the commit it made was red by
#     ref. Each is now refused in both modes in the same words, after the
#     suite. The canonical spelling passes both, the precondition that the
#     refusal is the spelling's. The same four again past the first component,
#     inside a subdirectory of adocs/data/, which holds several (S400's fast
#     check, its F3): S999's log under adocs/data/S999_runs/, named as
#     `S999_runs/./`, `S999_runs//` and `S999_runs/../S999_runs/` spell it.
write_log "$tmp/repo7/adocs/data/S999_sprt.log" 1a2b3c4
r7 add adocs/data/S999_sprt.log
r7 commit -q -m "the run log a block points at"
line_SPRT="SPRT | cand 1a2b3c4 vs ref 5d6e7f8, 8+0.08, Hash=16, noob_3moves.epd, {0, 5} nElo"
line_Elo="Elo | 5.75 +/- 4.37, nElo 7.44 +/- 5.65"
line_LLR="LLR | 2.97 (-2.94, 2.94) -> H1"
line_Games="Games | N: 14510 W: 4559 L: 4319 D: 5632, Ptnml [603, 1695, 2522, 1729, 706]"
line_Wall="Wall | 6 h 49 m, 2129.6 games/h, forfeits 0"
for spelt in adocs/data/S999_sprt.log adocs/data/./S999_sprt.log adocs/data//S999_sprt.log \
             adocs/data/../data/S999_sprt.log; do
  line_Log="Log | $spelt"
  block > "$tmp/message62.txt"
  echo "$spelt" >> "$tmp/repo7/docs/notes.md"
  r7 add docs/notes.md
  if [[ "$spelt" != adocs/data/S999_sprt.log ]] \
     && { [[ ! -f "$tmp/repo7/$spelt" ]] || ! r7 ls-files --error-unmatch "$spelt" > /dev/null 2>&1 \
          || r7 cat-file -e "HEAD:$spelt" 2> /dev/null; }; then
    fail "62/$spelt precondition: message mode's questions do not find the log, or HEAD:<path> does"
  fi
  for how in message ref; do
    if [[ "$how" == ref ]]; then
      r7 commit -q -F "$tmp/message62.txt"
      status="$(run_gate_in "$tmp/repo7")"
      r7 reset -q --hard HEAD^
    else
      status="$(run_gate_in "$tmp/repo7" --message "$tmp/message62.txt")"
    fi
    if [[ "$spelt" == adocs/data/S999_sprt.log ]]; then
      if [[ "$status" -ne 0 || "$(called)" != "$whole_chain" ]] \
         || ! grep -qF 'SPRT block checked: cand 1a2b3c4 vs ref 5d6e7f8 against adocs/data/S999_sprt.log' "$tmp/out.txt"; then
        fail "62/$how: a block naming its log as git does did not pass, exit $status: [$(called)]"; show
      fi
      continue
    fi
    if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 || "$(called)" != "$whole_chain" ]] \
       || ! grep -qF "GATE-FAILED: the 'Log |' line names [$spelt], which is not the path git names a file by" "$tmp/out.txt"; then
      fail "62/$spelt/$how: a log path git does not spell so was not refused in its own words, exit $status: [$(called)]"; show
    fi
  done
done
sub62=adocs/data/S999_runs
mkdir -p "$tmp/repo7/$sub62"
write_log "$tmp/repo7/$sub62/S999_sprt.log" 1a2b3c4
r7 add "$sub62/S999_sprt.log"
r7 commit -q -m "the run log in a subdirectory"
for spelt in "$sub62/S999_sprt.log" "$sub62/./S999_sprt.log" "$sub62//S999_sprt.log" \
             "$sub62/../S999_runs/S999_sprt.log"; do
  line_Log="Log | $spelt"
  block > "$tmp/message62.txt"
  echo "$spelt" >> "$tmp/repo7/docs/notes.md"
  r7 add docs/notes.md
  if [[ "$spelt" != "$sub62/S999_sprt.log" ]] \
     && { [[ ! -f "$tmp/repo7/$spelt" ]] || ! r7 ls-files --error-unmatch "$spelt" > /dev/null 2>&1 \
          || r7 cat-file -e "HEAD:$spelt" 2> /dev/null; }; then
    fail "62/$spelt precondition: message mode's questions do not find the log, or HEAD:<path> does"
  fi
  for how in message ref; do
    if [[ "$how" == ref ]]; then
      r7 commit -q -F "$tmp/message62.txt"
      status="$(run_gate_in "$tmp/repo7")"
      r7 reset -q --hard HEAD^
    else
      status="$(run_gate_in "$tmp/repo7" --message "$tmp/message62.txt")"
    fi
    if [[ "$spelt" == "$sub62/S999_sprt.log" ]]; then
      if [[ "$status" -ne 0 || "$(called)" != "$whole_chain" ]] \
         || ! grep -qF "SPRT block checked: cand 1a2b3c4 vs ref 5d6e7f8 against $sub62/S999_sprt.log" "$tmp/out.txt"; then
        fail "62/$how: a block naming its log in a subdirectory as git does did not pass, exit $status: [$(called)]"; show
      fi
      continue
    fi
    if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 || "$(called)" != "$whole_chain" ]] \
       || ! grep -qF "GATE-FAILED: the 'Log |' line names [$spelt], which is not the path git names a file by" "$tmp/out.txt"; then
      fail "62/$spelt/$how: a log path git does not spell so, past adocs/data/'s first component, was not refused in its own words, exit $status: [$(called)]"; show
    fi
  done
done
line_Log="Log | adocs/data/S999_sprt.log"
fi

if [[ "$part" == all || "$part" == tree ]]; then

# 63. The production deadline, a golden (DEC-142). Every case above runs the
#     sandbox's 3 s, so none reads the value a real gate waits, and a deadline
#     cut to 1 s would refuse every real bench while one raised past any
#     watcher's ceiling would hold it as before S400. Read from the gate under
#     test: one `probe_deadline=` line, and the golden's value. Re-derived as
#     the Release value of CHESSO_TEST_TIMEOUT, `sed -n 's/^ *set(CHESSO_TEST_TIMEOUT \([0-9]*\))$/\1/p'
#     tests/CMakeLists.txt | head -n 1`, the rule gate.sh states beside it.
golden_probe_deadline=60 # GOLDEN (DEC-142): Release CHESSO_TEST_TIMEOUT, tests/CMakeLists.txt
deadline63="$(sed -n 's/^probe_deadline=//p' "$gate_script")"
if [[ "$(grep -c '^probe_deadline=' "$gate_script")" -ne 1 || "$deadline63" != "$golden_probe_deadline" ]]; then
  fail "63: the gate's probe_deadline is [$deadline63], not the golden $golden_probe_deadline s"
fi

# 64. The gate interrupted while a binary hangs. Since S400 the binary runs in
#     a process group of its own, which a Ctrl-C at the terminal does not
#     reach, so the gate's trap kills it on the way out. The gate launched as
#     a job (`set -m`, so SIGINT is not ignored in it, as it would be in a
#     background command of a shell without job control) over hang7's
#     `build/src/chesso`, and sent SIGINT once the stub has recorded itself
#     and its sleep: the gate ends within 5 s of the signal, red, with one
#     marker, and the stub and its sleep are gone. Until S400 the gate waited
#     the stub out. Since S405 (its (8)) the gate here waits 30 s, not the
#     sandbox's 3, and a run its deadline ended fails by name: the INT is sent
#     only once the poll every 0.1 s has seen both PIDs, and when that took
#     past the 3 s deadline under load, the deadline killed the group and the
#     trap's kill was never what was tested (S400's G128 survived so, S404).
#     30 s is past the poll's 15 s and inside the stub's 20 s sleep, so with
#     no kill from the trap the sleep outlives the gate. And the INT must be
#     able to reach the gate: a shell started as a background command of a
#     script without job control inherits SIGINT ignored, bash cannot trap a
#     signal ignored at entry, and the gate then ignores the INT (S405's first
#     mutant table, launched so, read 64 and 72 red on every cut; ctest 3.28
#     restores the default for each test).
deadline64=30
sed "s/^probe_deadline=[0-9]*\$/probe_deadline=$deadline64/" "$gate_script" > "$tmp/repo7/tools/gate.sh"
if [[ "$(grep -c "^probe_deadline=$deadline64\$" "$tmp/repo7/tools/gate.sh")" -ne 1 ]]; then
  fail "64 precondition: the sandbox's gate does not carry a $deadline64 s deadline"
fi
if [[ "$(trap -p INT)" == "trap -- '' "*INT ]]; then
  fail "64 precondition: SIGINT is ignored in this shell, as in a background command of a script without job control, so no INT reaches the gate; run the suite in the foreground or through ctest"
fi
rm -f "$tmp/hang7.pids"
stub7 "$tmp/repo7/build/src/chesso" "cat > /dev/null
$(hang7 'chesso bench')"
: > "$calls"
(
  set -m
  cd "$tmp/repo7" || exit 127
  PATH="$tmp/stub" ./tools/gate.sh > "$tmp/out.txt" 2>&1 &
  gate7=$!
  tries=0
  while ((tries < 150)) && [[ "$(wc -l < "$tmp/hang7.pids" 2> /dev/null | tr -d ' ')" != 2 ]]; do
    "$sleep_bin" 0.1
    tries=$((tries + 1))
  done
  echo "$SECONDS" > "$tmp/int7.at"
  kill -INT "$gate7"
  wait "$gate7"
) > /dev/null 2>&1
status=$?
elapsed7=$((SECONDS - $(cat "$tmp/int7.at")))
alive7="$(gone7)"
stub7 "$tmp/repo7/build/src/chesso" "$bench7"
if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 ]] || ((elapsed7 >= 5)); then
  fail "64: the gate interrupted mid-probe did not end red within 5 s of the signal with one marker, exit $status after $elapsed7 s"; show
fi
if [[ "$(wc -l < "$tmp/hang7.pids" 2> /dev/null | tr -d ' ')" != 2 ]]; then
  fail "64 precondition: the stub did not record itself and its sleep"
elif [[ -n "$alive7" ]]; then
  fail "64: the stub or its sleep outlived the interrupted gate: [${alive7//$'\n'/ }]"
fi
if grep -qF "within the gate's $deadline64 s deadline" "$tmp/out.txt"; then
  fail "64: the gate's $deadline64 s deadline ended the run, not the INT, so the trap's kill was not tested"; show
fi
sed "s/^probe_deadline=[0-9]*\$/probe_deadline=$deadline7/" "$gate_script" > "$tmp/repo7/tools/gate.sh"
fi

if [[ "$part" == all || "$part" == links ]]; then

# 71. A `Log |` path git holds as a symbolic link (S405's (1)). Rows
#     `<link>|<what it names>`: adocs/data/S999_link.log naming S999's log,
#     committed by case 62, and adocs/data/S999_dangling.log naming no file.
#     Until S405 the two modes read different text for one block: under
#     --message `[[ -f ]]` and the read follow the link, so a link to the log
#     passed and a dangling one was no file; by ref `HEAD:<path>` is the
#     link's own blob, the path it names, which is no run log (the
#     precondition reads both). Each is now refused in both modes before
#     either reads it, in each mode's words, after the suite: the link staged
#     and not committed under --message, `the staged tree`; committed, `HEAD`
#     by ref. And the question is the entry's at that very path: a tracked
#     directory whose first entry is a link, named by the line, is refused as
#     before S405, as no file under --message and as no blob of HEAD's by ref.
for row in "S999_link.log|S999_sprt.log" "S999_dangling.log|S999_gone.log"; do
  IFS='|' read -r link names <<< "$row"
  ln -s "$names" "$tmp/repo7/adocs/data/$link"
  r7 add "adocs/data/$link"
  line_Log="Log | adocs/data/$link"
  block > "$tmp/message71.txt"
  if [[ "$(r7 ls-files -s -- "adocs/data/$link" | cut -d' ' -f1)" != 120000 ]] \
     || { [[ "$names" == S999_sprt.log ]] && [[ ! -f "$tmp/repo7/adocs/data/$link" ]]; }; then
    fail "71/$link precondition: the index does not hold a link, or the link does not reach the log"
  fi
  for how in message ref; do
    if [[ "$how" == ref ]]; then
      r7 commit -q -F "$tmp/message71.txt"
      if [[ "$(r7 cat-file blob "HEAD:adocs/data/$link")" != "$names" ]]; then
        fail "71/$link precondition: HEAD's blob for the link is not the path it names"
      fi
      status="$(run_gate_in "$tmp/repo7")"
      holder71="HEAD"
      r7 reset -q --hard HEAD^
    else
      status="$(run_gate_in "$tmp/repo7" --message "$tmp/message71.txt")"
      holder71="the staged tree"
    fi
    if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 || "$(called)" != "$whole_chain" ]] \
       || ! grep -qF "GATE-FAILED: the 'Log |' line names [adocs/data/$link], which $holder71 holds as a symbolic link, not a file" "$tmp/out.txt"; then
      fail "71/$link/$how: a log path git holds as a link was not refused as one in its mode's words, exit $status: [$(called)]"; show
    fi
  done
  r7 reset -q --hard
  rm -f "$tmp/repo7/adocs/data/$link"
done
mkdir -p "$tmp/repo7/adocs/data/S999_links"
ln -s ../S999_sprt.log "$tmp/repo7/adocs/data/S999_links/a.log"
cp "$tmp/repo7/adocs/data/S999_sprt.log" "$tmp/repo7/adocs/data/S999_links/b.log"
r7 add adocs/data/S999_links
r7 commit -q -m "a directory of logs, its first entry a link"
line_Log="Log | adocs/data/S999_links"
block > "$tmp/message71.txt"
if [[ "$(r7 ls-files -s -- adocs/data/S999_links | head -n 1 | cut -d' ' -f1)" != 120000 ]]; then
  fail "71/directory precondition: the directory's first entry is not a link"
fi
for how in message ref; do
  if [[ "$how" == ref ]]; then
    r7 commit -q --allow-empty -F "$tmp/message71.txt"
    status="$(run_gate_in "$tmp/repo7")"
    words71="GATE-FAILED: the log [adocs/data/S999_links] is not tracked in HEAD's tree"
    r7 reset -q --hard HEAD^
  else
    echo 71 >> "$tmp/repo7/docs/notes.md"
    r7 add docs/notes.md
    status="$(run_gate_in "$tmp/repo7" --message "$tmp/message71.txt")"
    words71="GATE-FAILED: the 'Log |' line names [adocs/data/S999_links], which is not a file in this repository"
    r7 reset -q --hard
  fi
  if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 ]] || ! grep -qF "$words71" "$tmp/out.txt"; then
    fail "71/directory/$how: a directory named by the line, its first entry a link, was not refused as before S405, exit $status: [$(called)]"; show
  fi
done
r7 reset -q --hard HEAD^
rm -rf "$tmp/repo7/adocs/data/S999_links"
# 71, by ref with HEAD elsewhere (S408's (S405-a), in case 54's form; S405's
#     fast check cut the by-ref entry to HEAD's, K01, and it survived every
#     row above, where HEAD is the ref): the link to S999's log committed
#     with its block as L71, HEAD then detached at L71's parent, which holds
#     nothing at that path, and the index and the working tree read to L71's
#     tree, the checkout S350's tree check accepts for L71. L71 by ref is
#     refused as a link, naming L71: the entry is L71's. Read from HEAD it is
#     no entry, and the link would go on to the existence checks and be
#     refused there as no run log, in other words (the precondition reads
#     both trees).
ln -s S999_sprt.log "$tmp/repo7/adocs/data/S999_link.log"
r7 add adocs/data/S999_link.log
line_Log="Log | adocs/data/S999_link.log"
block > "$tmp/message71.txt"
r7 commit -q -F "$tmp/message71.txt"
l71="$(r7 rev-parse --short HEAD)"
branch71="$(r7 symbolic-ref --short HEAD)"
r7 checkout -q --detach HEAD^
r7 read-tree --reset -u "$l71"
if [[ -n "$(r7 ls-tree HEAD -- adocs/data/S999_link.log)" ]] \
   || [[ "$(r7 ls-tree "$l71" -- adocs/data/S999_link.log | cut -d' ' -f1)" != 120000 ]] \
   || ! r7 diff --quiet "$l71" --; then
  fail "71/HEAD elsewhere precondition: HEAD holds an entry at the link's path, $l71 holds no link there, or the checkout is not $l71's tree"
fi
status="$(run_gate_in "$tmp/repo7" "$l71")"
if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 || "$(called)" != "$whole_chain" ]] \
   || ! grep -qF "GATE-FAILED: the 'Log |' line names [adocs/data/S999_link.log], which $l71 holds as a symbolic link, not a file" "$tmp/out.txt"; then
  fail "71/HEAD elsewhere: a link committed in $l71, judged by ref with HEAD on its parent, was not refused as a link naming $l71, exit $status: [$(called)]"; show
fi
r7 checkout -q -f "$branch71"
r7 reset -q --hard HEAD^
rm -f "$tmp/repo7/adocs/data/S999_link.log"
line_Log="Log | adocs/data/S999_sprt.log"
fi

if [[ "$part" == all || "$part" == stops ]]; then

# 72. The gate stopped by a signal mid-suite (S405's (2)). Until S405 bash ran
#     the exit trap with `$?` read as 0 after INT, TERM or HUP (S167's form,
#     seen by S400's fast check), so the gate printed `GATE-FAILED: exited 0`
#     while it ended 130, 143 or 129. Rows `<signal>|<status>|<sent to>|<the
#     stub's sleep>`: the sandbox's clang-format.sh, the suite's last call,
#     records itself and the sleep it waits on in hang7.pids, and once it has,
#     the signal is sent. To the gate's process group, as a Ctrl-C or a
#     hangup sends it, which reaches the stub too: the gate ends within 5 s,
#     its status the shell's 128 + n, one marker naming the signal and the
#     status, nothing called after the format check. A Ctrl-C reaches a script
#     that runs the gate as well, and bash carries on after a command that
#     exited 130 and stops after one that died of SIGINT: so the INT row runs
#     the gate from a caller that prints a line after it, which must not be
#     printed. And TERM sent to the gate alone, as `kill <pid>` sends it: bash
#     runs a trap between commands, so the gate acts once the running suite
#     command ends, the stub's 2 s here, in the same words and status. The
#     INT row needs SIGINT not ignored here, as case 64 does, for its reason,
#     and the HUP row SIGHUP, which `nohup` sets ignored.
for signal in INT HUP; do
  if [[ "$(trap -p "$signal")" == "trap -- '' "*"$signal" ]]; then
    fail "72/$signal precondition: SIG$signal is ignored in this shell, as under nohup or in a background command of a script without job control, so no $signal reaches the gate; run the suite in the foreground or through ctest"
  fi
done
for row in "INT|130|group|20" "TERM|143|group|20" "HUP|129|group|20" "TERM|143|alone|2"; do
  IFS='|' read -r signal code target nap <<< "$row"
  rm -f "$tmp/hang7.pids"
  cat > "$tmp/repo7/clang-format.sh" << STUB
#!/bin/sh
echo "clang-format.sh \$*" >> "$calls"
echo \$\$ > "$tmp/hang7.pids"
'$sleep_bin' $nap &
echo \$! >> "$tmp/hang7.pids"
wait
exit 0
STUB
  : > "$calls"
  (
    set -m
    cd "$tmp/repo7" || exit 127
    if [[ "$signal" == INT ]]; then
      PATH="$tmp/stub" bash -c './tools/gate.sh; echo "the caller went on after the gate, status $?"' > "$tmp/out.txt" 2>&1 &
    else
      PATH="$tmp/stub" ./tools/gate.sh > "$tmp/out.txt" 2>&1 &
    fi
    job72=$!
    tries=0
    while ((tries < 150)) && [[ "$(wc -l < "$tmp/hang7.pids" 2> /dev/null | tr -d ' ')" != 2 ]]; do
      "$sleep_bin" 0.1
      tries=$((tries + 1))
    done
    echo "$SECONDS" > "$tmp/signal72.at"
    if [[ "$target" == group ]]; then
      kill -"$signal" -- "-$job72"
    else
      kill -"$signal" "$job72"
    fi
    wait "$job72"
  ) > /dev/null 2>&1
  status=$?
  elapsed72=$((SECONDS - $(cat "$tmp/signal72.at")))
  limit72=5
  [[ "$target" == group ]] || limit72=$((nap + 5))
  pids72="$(wc -l < "$tmp/hang7.pids" 2> /dev/null | tr -d ' ')"
  gone7 > /dev/null
  if [[ "$pids72" != 2 ]]; then
    fail "72/$signal/$target precondition: the suite's stub did not record itself and its sleep"
  fi
  if [[ "$status" -ne "$code" || "$(failed_markers)" -ne 1 ]] \
     || ! grep -qxF "GATE-FAILED: stopped by SIG$signal, exit $code" "$tmp/out.txt" \
     || [[ "$(called)" != "build:build test:build build:build-tune test:build-tune format" ]]; then
    fail "72/$signal/$target: the gate stopped by SIG$signal mid-suite did not end $code with one marker naming the signal and nothing called after the suite's, exit $status: [$(called)]"; show
  fi
  if grep -qF 'the caller went on after the gate' "$tmp/out.txt"; then
    fail "72/$signal/$target: the script that ran the gate went on after the Ctrl-C, so the gate did not die of SIG$signal"; show
  fi
  if ((elapsed72 >= limit72)); then
    fail "72/$signal/$target: the gate took $elapsed72 s after SIG$signal, the suite's stub sleeping $nap s"
  fi
done
# 72, two rows of S408's, each over the same stub sleeping 20 s and the
#     signal sent to the gate's process group once it has recorded itself.
#     stderr apart (S405-b): TERM, the gate's stdout and stderr in two files;
#     the marker is on stderr and not on stdout, as fail()'s are. The rows
#     above read both merged, so S405's fast check's K06, the marker sent to
#     stdout, survived them. stderr closed (S405-e): INT, the gate run by a
#     caller with its stderr closed (`2>&-`); the marker cannot be written,
#     its `echo` fails, and under `set -e` that ended the exit trap with
#     status 1 before the gate killed itself, so the gate exited 1 where it
#     must die of the signal: the caller then went on, printing that 1. Since
#     S408 both `echo`s of the trap carry `|| true`: the caller dies of the
#     INT with the gate, 130, and prints nothing after it.
cat > "$tmp/repo7/clang-format.sh" << STUB
#!/bin/sh
echo "clang-format.sh \$*" >> "$calls"
echo \$\$ > "$tmp/hang7.pids"
'$sleep_bin' 20 &
echo \$! >> "$tmp/hang7.pids"
wait
exit 0
STUB
for row in "TERM|143|apart" "INT|130|closed"; do
  IFS='|' read -r signal code stderr72 <<< "$row"
  rm -f "$tmp/hang7.pids" "$tmp/err72.txt"
  : > "$calls"
  (
    set -m
    cd "$tmp/repo7" || exit 127
    if [[ "$stderr72" == closed ]]; then
      PATH="$tmp/stub" bash -c './tools/gate.sh 2>&-; echo "the caller went on after the gate, status $?"' > "$tmp/out.txt" 2>&1 &
    else
      PATH="$tmp/stub" ./tools/gate.sh > "$tmp/out.txt" 2> "$tmp/err72.txt" &
    fi
    job72=$!
    tries=0
    while ((tries < 150)) && [[ "$(wc -l < "$tmp/hang7.pids" 2> /dev/null | tr -d ' ')" != 2 ]]; do
      "$sleep_bin" 0.1
      tries=$((tries + 1))
    done
    echo "$SECONDS" > "$tmp/signal72.at"
    kill -"$signal" -- "-$job72"
    wait "$job72"
  ) > /dev/null 2>&1
  status=$?
  elapsed72=$((SECONDS - $(cat "$tmp/signal72.at")))
  pids72="$(wc -l < "$tmp/hang7.pids" 2> /dev/null | tr -d ' ')"
  gone7 > /dev/null
  if [[ "$pids72" != 2 ]]; then
    fail "72/$signal/stderr $stderr72 precondition: the suite's stub did not record itself and its sleep"
  fi
  if [[ "$status" -ne "$code" || "$(called)" != "build:build test:build build:build-tune test:build-tune format" ]] \
     || ((elapsed72 >= 5)); then
    fail "72/$signal/stderr $stderr72: the gate stopped by SIG$signal mid-suite did not end $code within 5 s with nothing called after the suite's, exit $status after $elapsed72 s: [$(called)]"; show
  fi
  if [[ "$stderr72" == apart ]]; then
    if [[ "$(grep -cxF "GATE-FAILED: stopped by SIG$signal, exit $code" "$tmp/err72.txt" 2> /dev/null)" != 1 ]] \
       || grep -qF 'GATE-FAILED' "$tmp/out.txt"; then
      fail "72/$signal/stderr apart: the marker naming SIG$signal is not once on the gate's stderr and absent from its stdout"; show
      echo "--- err72.txt ---" >&2
      sed 's/^/    /' "$tmp/err72.txt" >&2
    fi
  elif grep -qF 'the caller went on after the gate' "$tmp/out.txt"; then
    fail "72/$signal/stderr closed: the script that ran the gate went on after the Ctrl-C, so the gate with its stderr closed did not die of SIG$signal"; show
  fi
done
rm -f "$tmp/err72.txt"
cp "$tmp/repo/clang-format.sh" "$tmp/repo7/clang-format.sh"

# 73. The probe's clock (S405's (5) and (6), the two cuts S400's second fast
#     check found surviving S400's rows). The deadline counts from each
#     probe's own start, not the gate's first: P73, a documentation commit,
#     and S73 over it claiming `No functional change`, by ref with
#     --build-parent and no cached parent, so the gate builds the parent
#     between the bench and the parent's bench -- minutes in a real run, here
#     the cmake stub's 4 s past the 3 s deadline -- and the parent's bench is
#     read whole, GATE-DONE (no functional change); the precondition that the
#     parent was built between the two benches and that the gate ran past the
#     deadline. And the deadline is the deadline, not twice it, which case
#     60's 10 s allows for load: a binary that answers 5 s into its bench,
#     past the 3 s deadline and before 6 s, is refused naming the deadline,
#     inside those 10 s.
echo 73 >> "$tmp/repo7/docs/notes.md"
r7 add docs/notes.md
r7 commit -q -m "P73, a documentation change"
p73="$(r7 rev-parse --short HEAD)"
echo s73 >> "$tmp/repo7/src/a.cpp"
r7 add src/a.cpp
r7 commit -q -m "S73, a src change that claims no functional change

No functional change"
stub7 "$tmp/parent73" "$bench7"
cat "$tmp/stub/cmake" > "$tmp/cmake73.saved"
cat > "$tmp/stub/cmake" << STUB
#!/bin/sh
echo "cmake \$*" >> "$calls"
case "\$1 \$2" in
  "--build "*/.ref-builds/*)
    '$sleep_bin' 4
    mkdir -p "\$2/src"
    cat '$tmp/parent73' > "\$2/src/chesso"
    chmod +x "\$2/src/chesso"
    ;;
esac
exit 0
STUB
rm -rf "$tmp/repo7/.ref-builds"
started7=$SECONDS
status="$(run_gate_in "$tmp/repo7" --build-parent)"
elapsed7=$((SECONDS - started7))
calls73="$(called)"
cat "$tmp/cmake73.saved" > "$tmp/stub/cmake"
r7 worktree remove --force ".ref-builds/$p73" > /dev/null 2>&1
rm -rf "$tmp/repo7/.ref-builds"
r7 worktree prune
if [[ "$calls73" != "$whole_chain [cmake -S "*"/.ref-builds/$p73 -B "*"/.ref-builds/$p73/build -DCMAKE_BUILD_TYPE=Release] [cmake --build "*"/.ref-builds/$p73/build --target chesso -j8]"* ]] \
   || ((elapsed7 <= deadline7)); then
  fail "73/fresh parent precondition: the parent was not built after the bench, or the gate did not run past the $deadline7 s deadline ($elapsed7 s): [$calls73]"; show
fi
if [[ "$status" -ne 0 || "$calls73" != *"/build --target chesso -j8] bench" ]] \
   || ! grep -q '^GATE-DONE 12345 (no functional change)$' "$tmp/out.txt"; then
  fail "73/fresh parent: the parent's bench after a build longer than the $deadline7 s deadline was not read whole, exit $status after $elapsed7 s: [$calls73]"; show
fi
# 73/twice holds this bound and no tighter one (S408's (S405-c)): the gate
#     refuses an answer 5 s into its bench, so its deadline is at most 5 s,
#     5/3 of the sandbox's 3 s. A deadline doubled, 6 s (S405's G253), reads
#     the answer and is red here; one stretched by half, 4 s in bash's
#     integer arithmetic (S405's fast check's K08), refuses it as 3 s does,
#     and passes. No row in whole seconds holds it tighter: the probe reads
#     on only while `probe_deadline - (SECONDS - started)` is above 0, and
#     SECONDS counts whole seconds, so an answer T s in reads as T rounded
#     down or up by the phase of the second the probe started in. An answer
#     between 3 and 4 s is read by a 4 s deadline in some phases and refused
#     in others, and a row there would kill K08 by chance.
stub7 "$tmp/repo7/build/src/chesso" "cat > /dev/null
echo 'chesso bench' >> '$calls'
'$sleep_bin' 5
echo 'bestmove e2e4'
echo '12345 nodes 999 nps'"
started7=$SECONDS
status="$(run_gate_in "$tmp/repo7")"
elapsed7=$((SECONDS - started7))
stub7 "$tmp/repo7/build/src/chesso" "$bench7"
if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 || "$(called)" != "$whole_chain" ]] \
   || ! grep -qF "GATE-FAILED: [build/src/chesso] did not end 'bench' within the gate's $deadline7 s deadline" "$tmp/out.txt"; then
  fail "73/twice: a binary answering 5 s into its bench, past the $deadline7 s deadline and before twice it, was not refused naming the deadline, exit $status after $elapsed7 s: [$(called)]"; show
fi
if ((elapsed7 >= 10)); then
  fail "73/twice: the gate took $elapsed7 s over a binary answering 5 s into its bench, with a $deadline7 s deadline"
fi
fi

if [[ "$part" == all || "$part" == tree || "$part" == links || "$part" == probe || "$part" == stops ]]; then
rm -rf "$tmp/repo7"
fi

if [[ "$part" == all || "$part" == untracked || "$part" == strays || "$part" == inputs || "$part" == doctest || "$part" == adocs \
      || "$part" == names || "$part" == names2 || "$part" == names3 || "$part" == names4 ]]; then

# --- What the build and the suite read outside src/, cases 65 to 70 (S404) --
#
# Since S408 five parts run them, each in its cases' order, the sandbox built
# for each: `untracked` 65, `strays` 66 and 67, `inputs` 68 and 70, whose
# last line reads the file 68 commits, `doctest` 69, `adocs` S408's 74. The
# one part they were read 59 to 60 s of its 60 at nice 10 beside a nice-0 load
# that fills the machine, before 74, and 68 to 69 s with it; 65 to 67 as one
# part read 26 to 49 s there (DEV_MANUAL.md, "The gate").
#
# An eighth scratch repository carrying this repository's own .gitignore, so
# `build`, `build-*`, `tmp.txt` and `__pycache__` are ignored there as here,
# and a tree shaped as the build reads: a root CMakeLists.txt that a real
# configure can run, cmake/, tests/ with a vendored include directory and a
# doctest submodule, tools/, a misformatted test source. Its gate is the gate
# under test, an untracked copy at tools/gate.sh as in every sandbox, and its
# clang-format.sh the stub, untracked at the root. Each planted file is first
# shown read by the tool that reads it -- the compiler, python3, clang-format,
# cmake -- or named by the staged file that reads it, and each flagged one
# shown edited and hidden from `git status`.
src_root8="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cxx8="$(command -v c++ || command -v clang++ || command -v g++ || true)"
cmake8="$(command -v cmake || true)"
mkdir -p "$tmp/repo8/tools" "$tmp/repo8/src" "$tmp/repo8/build/src" "$tmp/repo8/cmake" \
         "$tmp/repo8/tests/third_party/nlohmann" "$tmp/repo8/docs" "$tmp/repo8/adocs/data"
cp "$src_root8/.gitignore" "$tmp/repo8/.gitignore"
cp "$gate_script" "$tmp/repo8/tools/gate.sh"
chmod +x "$tmp/repo8/tools/gate.sh"
cp "$tmp/repo/clang-format.sh" "$tmp/repo8/clang-format.sh"
set_cache "$tmp/repo8" build Release OFF
set_cache "$tmp/repo8" build-tune Release ON
printf '#!/bin/sh\ncat > /dev/null\necho "chesso bench" >> "%s"\necho "bestmove e2e4"\necho "12345 nodes 999 nps"\n' \
  "$calls" > "$tmp/repo8/build/src/chesso"
chmod +x "$tmp/repo8/build/src/chesso"
r8()
{
  git -C "$tmp/repo8" "$@"
}
# The C probe CMake makes for a platform file under the source directory,
# printed by the configure itself, so the name is this machine's.
cat > "$tmp/repo8/CMakeLists.txt" << 'CMAKE'
cmake_minimum_required(VERSION 3.18)
project(sandbox C)
if(NOT CMAKE_EFFECTIVE_SYSTEM_NAME)
  set(CMAKE_EFFECTIVE_SYSTEM_NAME ${CMAKE_SYSTEM_NAME})
endif()
message(STATUS "S404 probe Platform/${CMAKE_EFFECTIVE_SYSTEM_NAME}-${CMAKE_C_COMPILER_ID}-C-${CMAKE_SYSTEM_PROCESSOR}")
include(cmake/arch.cmake)
CMAKE
echo 'message(STATUS "S404 arch")' > "$tmp/repo8/cmake/arch.cmake"
printf 'BasedOnStyle: LLVM\n' > "$tmp/repo8/.clang-format"
echo 'int a() { return 1; }' > "$tmp/repo8/src/a.cpp"
printf 'add_executable(test_a test_a.cpp)\n' > "$tmp/repo8/tests/CMakeLists.txt"
printf '#include <vector>\nint  main( ) {return 0;}\n' > "$tmp/repo8/tests/test_a.cpp"
echo '#pragma once' > "$tmp/repo8/tests/third_party/nlohmann/json.hpp"
echo 'import json' > "$tmp/repo8/tests/helper.py"
echo 'import json' > "$tmp/repo8/tools/x.py"
echo notes > "$tmp/repo8/docs/notes.md"
echo log > "$tmp/repo8/adocs/data/S999_runs.log"
ln -s test_a.cpp "$tmp/repo8/tests/link.cpp"
r8 init -q
r8 config user.email smoke@example.invalid
r8 config user.name smoke
r8 add .gitignore .clang-format CMakeLists.txt cmake src tests tools/x.py docs adocs
# tests/doctest as here, a submodule whose doctest/ holds the header, with a
# .gitignore and a submodule of its own at deps/deep; cloned from local paths,
# which git allows a submodule only when told to.
for repo8 in deep8 doctest8; do
  git init -q "$tmp/$repo8"
  git -C "$tmp/$repo8" config user.email smoke@example.invalid
  git -C "$tmp/$repo8" config user.name smoke
done
echo '#pragma once' > "$tmp/deep8/deep.h"
git -C "$tmp/deep8" add deep.h
git -C "$tmp/deep8" commit -q -m deep
mkdir -p "$tmp/doctest8/doctest"
echo '#pragma once' > "$tmp/doctest8/doctest/doctest.h"
echo '*.swp' > "$tmp/doctest8/.gitignore"
git -C "$tmp/doctest8" add .gitignore doctest
git -C "$tmp/doctest8" -c protocol.file.allow=always submodule add -q "$tmp/deep8" deps/deep
git -C "$tmp/doctest8" commit -q -m doctest
r8 -c protocol.file.allow=always submodule add -q "$tmp/doctest8" tests/doctest
r8 -c protocol.file.allow=always submodule update -q --init --recursive
r8 commit -q -m "root

Bench: 12345"
for how8 in ref message; do
  if [[ "$how8" == message ]]; then
    echo root >> "$tmp/repo8/docs/notes.md"
    r8 add docs/notes.md
    status="$(run_gate_in "$tmp/repo8" --message "$tmp/message_docs8.txt")"
  else
    printf 'A documentation change\n' > "$tmp/message_docs8.txt"
    status="$(run_gate_in "$tmp/repo8")"
  fi
  if [[ "$status" -ne 0 || "$(called)" != "$whole_chain" ]]; then
    fail "65-70 precondition: the sandbox's root, clean, did not pass the whole chain $how8, exit $status: [$(called)]"; show
  fi
  r8 reset -q --hard
done
if [[ "$(r8 ls-files --others --exclude-standard | tr '\n' ' ')" != "clang-format.sh tools/gate.sh " ]]; then
  fail "65-70 precondition: the sandbox holds untracked files other than its gate and its clang-format.sh: [$(r8 ls-files --others --exclude-standard | tr '\n' ' ')]"
fi

# refused8 <case/row> <path named> <how: ref|message> <exit> [inside]: one
# GATE-FAILED naming <path>, in <how>'s words, nothing called -- by the
# untracked rule, or with `inside` by the submodule's, whose remedy under
# --message is removal alone, since git add refuses a path in a submodule.
refused8()
{
  local words rule="GATE-FAILED: untracked among what the build and the suite read outside src/"
  [[ "${5:-}" != inside ]] || rule="GATE-FAILED: untracked inside a submodule the build and the suite read"
  if [[ "$3" == message && "${5:-}" == inside ]]; then
    words="which the staged tree does not hold, ignored or not: [$2]; remove them, since git add refuses a path inside a submodule"
  elif [[ "$3" == message ]]; then
    words="which the staged tree does not hold, ignored or not: [$2]; git add what the commit holds and remove the rest"
  else
    words="which HEAD does not hold, ignored or not: [$2]; remove them or run the gate from a checkout of HEAD"
  fi
  if [[ "$4" -eq 0 || "$(failed_markers)" -ne 1 || -n "$(called)" ]] \
     || ! grep -qF "$rule" "$tmp/out.txt" \
     || ! grep -qF "$words" "$tmp/out.txt"; then
    fail "$1/$3: [$2] was not refused by name before the suite in its mode's words, exit $4: [$(called)]"; show
  fi
}
# both8 <case/row> <path named> [staged edit command] [inside]: the gate by
# ref on HEAD, then under --message over a documentation change and the staged
# edit, each held to refused8, the index put back after.
both8()
{
  local how
  for how in ref message; do
    if [[ "$how" == message ]]; then
      echo "$1" >> "$tmp/repo8/docs/notes.md"
      r8 add docs/notes.md
      [[ -z "${3:-}" ]] || eval "$3"
      status="$(run_gate_in "$tmp/repo8" --message "$tmp/message_docs8.txt")"
      r8 reset -q
      r8 checkout -q -- .
    else
      status="$(run_gate_in "$tmp/repo8")"
    fi
    refused8 "$1" "$2" "$how" "$status" "${4:-}"
  done
}
# The flag rule's remedy, the same in both modes.
remedy8="clear each flag with its own call, 'git update-index --no-skip-worktree <path>' and 'git update-index --no-assume-unchanged <path>', and re-run"

if [[ "$part" == all || "$part" == untracked ]]; then

# 65. An untracked file under tests/, tools/ or cmake/ that the build or the
#     suite reads. Rows, each planted alone and shown read first:
#     tests/vector, which the compiler takes for <vector> in tests/test_a.cpp,
#     tests/ being an include directory searched before the system's; the
#     same under tests/third_party/nlohmann/, a vendored include directory;
#     tools/json.py, which python3 imports as `json` with tools/ on its path,
#     as the suite's tests put it; tests/json.pyc, a .pyc with no source,
#     which python3 imports the same way from tests/; tests/build-x.cpp, which
#     .gitignore's `build-*` matches, named by a staged tests/CMakeLists.txt;
#     cmake/version.h.in, named by a staged configure_file in CMakeLists.txt;
#     cmake/sub/x.cmake, below cmake/'s top level, named by a staged include
#     in CMakeLists.txt, its directory named once;
#     tools/sub/, a directory, named once; tools/gate_copy.sh, a second
#     copy of the gate, which the exclusion of tools/gate.sh does not cover;
#     and tests/vector with tools/json.py, two at once, named in one list.
#     Until S404 each passed both modes through the whole chain; refused each
#     way naming it, before the suite, in each mode's words.
if [[ -z "$cxx8" ]]; then
  fail "65 precondition: no C++ compiler on PATH to show what tests/ supplies"
else
  printf 'int s404_planted_vector;\n' > "$tmp/repo8/tests/vector"
  if ! (cd "$tmp/repo8" && "$cxx8" -E -I tests tests/test_a.cpp 2> /dev/null) | grep -q s404_planted_vector; then
    fail "65/tests/vector precondition: the compiler did not take tests/vector for <vector>"
  fi
  both8 65/vector tests/vector
  rm -f "$tmp/repo8/tests/vector"
  printf 'int s404_planted_vendored;\n' > "$tmp/repo8/tests/third_party/nlohmann/vector"
  if ! (cd "$tmp/repo8" && "$cxx8" -E -isystem tests/third_party/nlohmann tests/test_a.cpp 2> /dev/null) | grep -q s404_planted_vendored; then
    fail "65/vendored precondition: the compiler did not take tests/third_party/nlohmann/vector for <vector>"
  fi
  both8 65/vendored tests/third_party/nlohmann/vector
  rm -f "$tmp/repo8/tests/third_party/nlohmann/vector"
fi
echo 'planted = "tools"' > "$tmp/repo8/tools/json.py"
if [[ "$(cd "$tmp/repo8" && PYTHONDONTWRITEBYTECODE=1 python3 -c 'import sys; sys.path.insert(0, "tools"); import json; print(json.planted)' 2> /dev/null)" != tools ]]; then
  fail "65/json.py precondition: python3 did not import tools/json.py as json"
fi
both8 65/json.py tools/json.py
rm -f "$tmp/repo8/tools/json.py"
echo 'planted = "tests"' > "$tmp/json8.py"
python3 -c 'import py_compile, sys; py_compile.compile(sys.argv[1], cfile=sys.argv[2], doraise=True)' \
  "$tmp/json8.py" "$tmp/repo8/tests/json.pyc"
if [[ "$(cd "$tmp/repo8" && PYTHONDONTWRITEBYTECODE=1 python3 -c 'import sys; sys.path.insert(0, "tests"); import json; print(json.planted)' 2> /dev/null)" != tests ]]; then
  fail "65/json.pyc precondition: python3 did not import tests/json.pyc as json"
fi
both8 65/json.pyc tests/json.pyc
rm -f "$tmp/repo8/tests/json.pyc"
echo 'int main() {}' > "$tmp/repo8/tests/build-x.cpp"
if ! r8 check-ignore -q tests/build-x.cpp || [[ -n "$(r8 ls-files --others --exclude-standard -- tests/)" ]]; then
  fail "65/build-x.cpp precondition: tests/build-x.cpp is not ignored, or --exclude-standard lists it"
fi
name65='printf "add_executable(test_x build-x.cpp)\n" >> "$tmp/repo8/tests/CMakeLists.txt"; r8 add tests/CMakeLists.txt'
eval "$name65"
if ! r8 show :tests/CMakeLists.txt | grep -qF build-x.cpp || r8 cat-file -e :tests/build-x.cpp 2> /dev/null; then
  fail "65/build-x.cpp precondition: the staged tests/CMakeLists.txt does not name it, or the index holds it"
fi
r8 reset -q
r8 checkout -q -- .
both8 65/build-x.cpp tests/build-x.cpp "$name65"
rm -f "$tmp/repo8/tests/build-x.cpp"
echo '#define S404 1' > "$tmp/repo8/cmake/version.h.in"
name65='printf "configure_file(cmake/version.h.in version.h)\n" >> "$tmp/repo8/CMakeLists.txt"; r8 add CMakeLists.txt'
eval "$name65"
if ! r8 show :CMakeLists.txt | grep -qF cmake/version.h.in || r8 cat-file -e :cmake/version.h.in 2> /dev/null; then
  fail "65/version.h.in precondition: the staged CMakeLists.txt does not name it, or the index holds it"
fi
r8 reset -q
r8 checkout -q -- .
both8 65/version.h.in cmake/version.h.in "$name65"
rm -f "$tmp/repo8/cmake/version.h.in"
mkdir -p "$tmp/repo8/cmake/sub"
echo 'message(STATUS "S404 sub")' > "$tmp/repo8/cmake/sub/x.cmake"
name65='printf "include(cmake/sub/x.cmake)\n" >> "$tmp/repo8/CMakeLists.txt"; r8 add CMakeLists.txt'
eval "$name65"
if ! r8 show :CMakeLists.txt | grep -qF cmake/sub/x.cmake || r8 cat-file -e :cmake/sub/x.cmake 2> /dev/null; then
  fail "65/cmake-sub precondition: the staged CMakeLists.txt does not name cmake/sub/x.cmake, or the index holds it"
fi
r8 reset -q
r8 checkout -q -- .
both8 65/cmake-sub cmake/sub/ "$name65"
rm -rf "$tmp/repo8/cmake/sub"
mkdir -p "$tmp/repo8/tools/sub"
echo o > "$tmp/repo8/tools/sub/q.o"
both8 65/directory tools/sub/
rm -rf "$tmp/repo8/tools/sub"
cp "$tmp/repo8/tools/gate.sh" "$tmp/repo8/tools/gate_copy.sh"
both8 65/gate_copy.sh tools/gate_copy.sh
rm -f "$tmp/repo8/tools/gate_copy.sh"
echo planted > "$tmp/repo8/tests/vector"
echo planted > "$tmp/repo8/tools/json.py"
both8 65/two "tests/vector, tools/json.py"
rm -f "$tmp/repo8/tests/vector" "$tmp/repo8/tools/json.py"

fi

if [[ "$part" == all || "$part" == strays ]]; then

# 66. At the root, the names a tool looks up there without being told to:
#     .clang-format-ignore, the nearest of which clang-format reads above each
#     file it checks -- untracked, as on a commit older than the tracked one
#     this repository holds since S404 (the sandbox tracks one from case 68
#     on), and shown first to pass the misformatted tests/test_a.cpp that the
#     same clang-format refuses without it; PreLoad.cmake and the platform file
#     CMake probes for under the source directory, each shown read by a real
#     configure of the sandbox. Refused each way, before the suite, in each
#     mode's words. And what the root holds that nothing reads that way: the
#     clang-format.sh stub, untracked in every sandbox, .moltke.local.md and
#     tmp.txt, both ignored, and docs/scratch.md -- all four at once, by ref
#     and under --message: GATE-DONE through the whole chain.
clang_format8=""
# clang-format.sh's candidates in its order, the first that reads
# .clang-format-ignore (18 or later) taken.
for candidate8 in "clang-format-${CLANG_FORMAT_MAJOR:-23}" /opt/homebrew/opt/llvm/bin/clang-format \
                  /usr/local/opt/llvm/bin/clang-format "/usr/lib/llvm-${CLANG_FORMAT_MAJOR:-23}/bin/clang-format" \
                  clang-format; do
  resolved8="$(command -v "$candidate8" 2> /dev/null || true)"
  [[ -n "$resolved8" && -x "$resolved8" ]] || continue
  major8="$("$resolved8" --version | grep -oE '[0-9]+\.[0-9]+\.[0-9]+' | head -n 1)"
  major8="${major8%%.*}"
  if [[ -n "$major8" ]] && ((major8 >= 18)); then
    clang_format8="$resolved8"
    break
  fi
done
if [[ -z "$clang_format8" ]]; then
  fail "66 precondition: no clang-format 18 or later, which reads .clang-format-ignore, as clang-format.sh finds one"
elif ! (cd "$tmp/repo8" && ! "$clang_format8" --dry-run -Werror tests/test_a.cpp > /dev/null 2>&1 \
        && printf 'tests/*\n' > .clang-format-ignore \
        && "$clang_format8" --dry-run -Werror tests/test_a.cpp > /dev/null 2>&1); then
  fail "66/.clang-format-ignore precondition: [$clang_format8] did not refuse tests/test_a.cpp without it and pass it with it"
fi
printf 'tests/*\n' > "$tmp/repo8/.clang-format-ignore"
both8 66/.clang-format-ignore .clang-format-ignore
rm -f "$tmp/repo8/.clang-format-ignore"
if [[ -z "$cmake8" ]]; then
  fail "66 precondition: no cmake on PATH to show what a configure reads"
else
  probe66="$("$cmake8" -S "$tmp/repo8" -B "$tmp/cmake8" 2>&1 | sed -n 's/^-- S404 probe //p')"
  rm -rf "$tmp/cmake8"
  echo 'message(STATUS "S404 planted preload")' > "$tmp/repo8/PreLoad.cmake"
  if [[ "$probe66" != Platform/* ]]; then
    fail "66 precondition: the sandbox's configure printed no platform probe: [$probe66]"
  else
    mkdir -p "$tmp/repo8/Platform"
    echo 'message(STATUS "S404 planted platform")' > "$tmp/repo8/$probe66"
  fi
  configure66="$("$cmake8" -S "$tmp/repo8" -B "$tmp/cmake8" 2>&1)"
  rm -rf "$tmp/cmake8"
  if ! grep -q 'S404 planted preload' <<< "$configure66" || ! grep -q 'S404 planted platform' <<< "$configure66"; then
    fail "66 precondition: a configure of the sandbox did not read PreLoad.cmake and $probe66"
  fi
  rm -rf "$tmp/repo8/Platform"
  both8 66/PreLoad.cmake PreLoad.cmake
  rm -f "$tmp/repo8/PreLoad.cmake"
  if [[ "$probe66" == Platform/* ]]; then
    mkdir -p "$tmp/repo8/Platform"
    echo 'message(STATUS "S404 planted platform")' > "$tmp/repo8/$probe66"
  fi
  both8 66/Platform Platform/
  rm -rf "$tmp/repo8/Platform"
fi
echo local > "$tmp/repo8/.moltke.local.md"
echo tmp > "$tmp/repo8/tmp.txt"
echo scratch > "$tmp/repo8/docs/scratch.md"
if ! r8 check-ignore -q .moltke.local.md || ! r8 check-ignore -q tmp.txt || r8 check-ignore -q docs/scratch.md \
   || r8 ls-files --error-unmatch clang-format.sh > /dev/null 2>&1; then
  fail "66/elsewhere precondition: .moltke.local.md and tmp.txt are not ignored, docs/scratch.md is, or clang-format.sh is tracked"
fi
for how8 in ref message; do
  if [[ "$how8" == message ]]; then
    echo 66 >> "$tmp/repo8/docs/notes.md"
    r8 add docs/notes.md
    status="$(run_gate_in "$tmp/repo8" --message "$tmp/message_docs8.txt")"
    r8 reset -q --hard
  else
    status="$(run_gate_in "$tmp/repo8")"
  fi
  if [[ "$status" -ne 0 || "$(called)" != "$whole_chain" ]]; then
    fail "66/elsewhere/$how8: an untracked file nothing reads by search was refused, exit $status: [$(called)]"; show
  fi
done
rm -f "$tmp/repo8/.moltke.local.md" "$tmp/repo8/tmp.txt" "$tmp/repo8/docs/scratch.md"

# 67. What a suite leaves behind. The sandbox's clang-format.sh, the suite's
#     last call, imports tests/helper.py and tools/x.py as the suite's Python
#     tests import theirs, so python3 writes a .pyc for each under
#     __pycache__/, and the gate is run twice in a row by ref: GATE-DONE through
#     the whole chain both times, the precondition that the first left both
#     .pyc files, ignored and untracked. Then the same by ref and under
#     --message with an empty directory under tests/: GATE-DONE. The untracked
#     tools/gate.sh beside them passes every run above. And a file under
#     tests/__pycache__/ that is not a .pyc, which nothing writes there: refused
#     each way, the directory named once, the exclusion being Python's cache
#     and nothing else in it. The stub clears sys.pycache_prefix before it
#     imports (S440): the MacBook's Xcode python3 sets it to a directory
#     under ~/Library/Caches, where it would write both .pyc files instead;
#     a python3 with no prefix set, the workstation's, is not changed by it.
cat > "$tmp/repo8/clang-format.sh" << STUB
#!/bin/sh
echo "clang-format.sh \$*" >> "$calls"
python3 -c 'import sys; sys.pycache_prefix = None; sys.path[:0] = ["tests", "tools"]; import helper, x'
exit 0
STUB
chmod +x "$tmp/repo8/clang-format.sh"
for run8 in first second; do
  status="$(run_gate_in "$tmp/repo8")"
  if [[ "$status" -ne 0 || "$(called)" != "$whole_chain" ]] || ! grep -q '^GATE-DONE 12345$' "$tmp/out.txt"; then
    fail "67/$run8: the gate after a suite that leaves __pycache__ was refused, exit $status: [$(called)]"; show
  fi
  if [[ "$run8" == first ]] \
     && { [[ "$(ls "$tmp/repo8/tests/__pycache__/"helper.*.pyc "$tmp/repo8/tools/__pycache__/"x.*.pyc 2> /dev/null | wc -l | tr -d ' ')" != 2 ]] \
          || ! r8 check-ignore -q tests/__pycache__ || ! r8 check-ignore -q tools/__pycache__; }; then
    fail "67 precondition: the first run's suite did not leave an ignored .pyc under tests/__pycache__/ and tools/__pycache__/"
  fi
done
cp "$tmp/repo/clang-format.sh" "$tmp/repo8/clang-format.sh"
mkdir -p "$tmp/repo8/tests/empty"
for how8 in ref message; do
  if [[ "$how8" == message ]]; then
    echo 67 >> "$tmp/repo8/docs/notes.md"
    r8 add docs/notes.md
    status="$(run_gate_in "$tmp/repo8" --message "$tmp/message_docs8.txt")"
    r8 reset -q --hard
  else
    status="$(run_gate_in "$tmp/repo8")"
  fi
  if [[ "$status" -ne 0 || "$(called)" != "$whole_chain" ]]; then
    fail "67/$how8: __pycache__ and an empty directory were refused, exit $status: [$(called)]"; show
  fi
done
rmdir "$tmp/repo8/tests/empty"
echo notes > "$tmp/repo8/tests/__pycache__/notes.txt"
both8 67/not-a-pyc tests/__pycache__/
rm -rf "$tmp/repo8/tests/__pycache__" "$tmp/repo8/tools/__pycache__"

fi

if [[ "$part" == all || "$part" == inputs ]]; then

# 68. A path outside src/ whose index flag hides its working file, read as
#     case 59 reads src/'s. `<update-index flags>|<flag named>|<path>|<state>|
#     <reason or green>`: tests/CMakeLists.txt assume-unchanged and edited;
#     tests/test_a.cpp skip-worktree and absent, skip-worktree and edited, both
#     flags and edited; cmake/arch.cmake and tools/x.py assume-unchanged and
#     edited; the root's CMakeLists.txt assume-unchanged and edited, its
#     .clang-format skip-worktree and edited, and its .clang-format-ignore
#     assume-unchanged and edited -- tracked from here on, as in this
#     repository since S404, the sandbox's root commit amended to hold one
#     with no pattern, so a flagged edit to it is the flag rule's to refuse;
#     tests/link.cpp, a link, assume-unchanged and untouched; and tools/x.py
#     assume-unchanged and its index blob. Each time the file is not its index
#     blob, or is absent, and `git status` names nothing (the precondition).
#     Until S404 each passed both modes; refused each way naming the path, its
#     flag and why, before the suite, naming what the suite would not run in
#     each mode's words, and the remedy. The blob passes each way. Then
#     docs/notes.md and adocs/data/S999_runs.log, each assume-unchanged and
#     edited: not read by the build, and a block's log is read out of the
#     commit by ref -- GATE-DONE each way.
printf '# No pattern, as in the repository this sandbox stands for.\n' > "$tmp/repo8/.clang-format-ignore"
r8 add .clang-format-ignore
r8 commit -q --amend --no-edit
if ! r8 ls-files --error-unmatch .clang-format-ignore > /dev/null 2>&1 || [[ -n "$(r8 status --porcelain --untracked-files=no)" ]]; then
  fail "68 precondition: the amended root commit does not track .clang-format-ignore, or the tree is not clean"
fi
for row in "--assume-unchanged|assume-unchanged|tests/CMakeLists.txt|edited|not its index blob" \
           "--skip-worktree|skip-worktree|tests/test_a.cpp|absent|no such file" \
           "--skip-worktree|skip-worktree|tests/test_a.cpp|edited|not its index blob" \
           "--skip-worktree --assume-unchanged|skip-worktree, assume-unchanged|tests/test_a.cpp|edited|not its index blob" \
           "--assume-unchanged|assume-unchanged|cmake/arch.cmake|edited|not its index blob" \
           "--assume-unchanged|assume-unchanged|tools/x.py|edited|not its index blob" \
           "--assume-unchanged|assume-unchanged|CMakeLists.txt|edited|not its index blob" \
           "--skip-worktree|skip-worktree|.clang-format|edited|not its index blob" \
           "--assume-unchanged|assume-unchanged|.clang-format-ignore|edited|not its index blob" \
           "--assume-unchanged|assume-unchanged|tests/link.cpp|untouched|not its index blob" \
           "--assume-unchanged|assume-unchanged|tools/x.py|untouched|green" \
           "--assume-unchanged|assume-unchanged|docs/notes.md|edited|green" \
           "--assume-unchanged|assume-unchanged|adocs/data/S999_runs.log|edited|green"; do
  IFS='|' read -r flags flag path state reason <<< "$row"
  for option in $flags; do
    r8 update-index "$option" "$path"
  done
  case "$state" in
    edited) echo edit >> "$tmp/repo8/$path" ;;
    absent) rm -f "$tmp/repo8/$path" ;;
  esac
  if [[ -n "$(r8 status --porcelain --untracked-files=no)" ]] \
     || { [[ "$state" != untouched ]] && [[ -f "$tmp/repo8/$path" ]] && cmp -s "$tmp/repo8/$path" <(r8 show ":$path"); }; then
    fail "68/$flags $path $state precondition: git status names a change, or the working file is its index blob"
  fi
  for how in ref message; do
    if [[ "$how" == message ]]; then
      if [[ "$path" == docs/notes.md ]]; then
        echo "$row" >> "$tmp/repo8/adocs/data/S999_runs.log"
        r8 add adocs/data/S999_runs.log
      else
        echo "$row" >> "$tmp/repo8/docs/notes.md"
        r8 add docs/notes.md
      fi
      status="$(run_gate_in "$tmp/repo8" --message "$tmp/message_docs8.txt")"
    else
      status="$(run_gate_in "$tmp/repo8")"
    fi
    if [[ "$reason" == green ]]; then
      if [[ "$status" -ne 0 || "$(called)" != "$whole_chain" ]]; then
        fail "68/$flags $path $state/$how: a flagged file the rule does not hold, or one that is its index blob, was refused, exit $status: [$(called)]"; show
      fi
      continue
    fi
    holder68="HEAD"
    [[ "$how" == ref ]] || holder68="the staged tree"
    if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 || -n "$(called)" ]] \
       || ! grep -qF "GATE-FAILED: an index flag hides from git a file outside src/ that the build or the suite reads, so $holder68 is not what the suite would run" "$tmp/out.txt" \
       || ! grep -qF "[$path ($flag, $reason)]; $remedy8" "$tmp/out.txt"; then
      fail "68/$flags $path $state/$how: $path was not refused naming its flag and [$reason] before the suite in its mode's words with the remedy, exit $status: [$(called)]"; show
    fi
  done
  r8 update-index --no-skip-worktree "$path"
  r8 update-index --no-assume-unchanged "$path"
  if [[ -n "$(r8 ls-files -v | grep -v '^H ' || true)" ]]; then
    fail "68/$flags $path $state: a flag outlived its row: [$(r8 ls-files -v | grep -v '^H ' | tr '\n' ' ')]"
  fi
  r8 reset -q --hard
done

fi

if [[ "$part" == all || "$part" == doctest ]]; then

# 69. Inside tests/doctest, a submodule, which neither reading of the
#     superproject sees. Each planted file is first shown unseen by the
#     superproject -- `git ls-files --others` names nothing and `git diff
#     --quiet` passes, as the tree checks before S404 read -- and refused by
#     ref and under --message naming it, in each mode's words, nothing called,
#     by a rule of its own: git add refuses a path inside a submodule (shown
#     first, checked out and not), so the remedy under --message is removal:
#     tests/doctest/doctest/vector, which the compiler takes for <vector>
#     through the system include directory tests/doctest/doctest;
#     tests/doctest/doctest/.doctest.h.swp, an editor's swap file that the
#     submodule's own .gitignore ignores; tests/doctest/deps/deep/stray.h,
#     inside the submodule's own submodule, which the submodule's own `git
#     ls-files --others` does not name either; two at once, named in one
#     list; and with deps/deep deinitialised, a file in its empty directory
#     beside tests/doctest/doctest/vector, the one named whole after the
#     other. tests/doctest/doctest/doctest.h assume-unchanged in the submodule
#     and edited, `git status` naming nothing: refused naming it, its flag and
#     why, and the remedy; the same header flagged and its blob: GATE-DONE. An
#     empty directory in the submodule: GATE-DONE. The submodule replaced by a
#     clone at its gitlink, whose .git is a directory and not a gitfile:
#     GATE-DONE clean, and an untracked header there refused naming it. Then
#     the submodule deinitialised, an empty directory: GATE-DONE each way
#     through the whole chain; and holding what `git status` does not name --
#     a checkout's doctest/ copied in, a dotfile, a name led by two dots, a
#     dangling link, each alone, refused naming the directory; and the link
#     beside an untracked tests/vector: the superproject's own refused first,
#     naming tests/vector alone.
clean69="?? clang-format.sh ?? tools/gate.sh "
if [[ -n "$cxx8" ]]; then
  printf 'int s404_planted_doctest;\n' > "$tmp/repo8/tests/doctest/doctest/vector"
  if ! (cd "$tmp/repo8" && "$cxx8" -E -isystem tests/doctest/doctest tests/test_a.cpp 2> /dev/null) | grep -q s404_planted_doctest; then
    fail "69/vector precondition: the compiler did not take tests/doctest/doctest/vector for <vector>"
  fi
fi
echo planted > "$tmp/repo8/tests/doctest/doctest/vector"
if r8 add -- tests/doctest/doctest/vector > /dev/null 2>&1 || r8 cat-file -e :tests/doctest/doctest/vector 2> /dev/null; then
  fail "69/vector precondition: git add took a path inside the checked-out submodule"
fi
r8 reset -q
for row in "vector|tests/doctest/doctest/vector" \
           ".doctest.h.swp|tests/doctest/doctest/.doctest.h.swp" \
           "stray.h|tests/doctest/deps/deep/stray.h" \
           "two|tests/doctest/doctest/array, tests/doctest/doctest/vector" \
           "deep not checked out|tests/doctest/doctest/vector, tests/doctest/deps/deep/"; do
  IFS='|' read -r name path <<< "$row"
  case "$name" in
    two)
      echo planted > "$tmp/repo8/tests/doctest/doctest/array"
      echo planted > "$tmp/repo8/tests/doctest/doctest/vector"
      ;;
    "deep not checked out")
      git -C "$tmp/repo8/tests/doctest" submodule deinit -q -f deps/deep
      if [[ ! -d "$tmp/repo8/tests/doctest/deps/deep" || -n "$(ls -A "$tmp/repo8/tests/doctest/deps/deep")" ]]; then
        fail "69/$name precondition: deps/deep is not an empty directory once deinitialised"
      fi
      echo planted > "$tmp/repo8/tests/doctest/deps/deep/stray.h"
      echo planted > "$tmp/repo8/tests/doctest/doctest/vector"
      ;;
    *) echo planted > "$tmp/repo8/$path" ;;
  esac
  if [[ -n "$(r8 ls-files --others --directory -- tests/)" ]] || ! r8 diff --quiet \
     || [[ "$name" == .doctest.h.swp && -n "$(git -C "$tmp/repo8/tests/doctest" ls-files --others --exclude-standard)" ]] \
     || [[ "$name" == stray.h && -n "$(git -C "$tmp/repo8/tests/doctest" ls-files --others)" ]] \
     || [[ "$name" == "deep not checked out" && "$(git -C "$tmp/repo8/tests/doctest" ls-files --others)" != doctest/vector ]]; then
    fail "69/$name precondition: the superproject's reading names it or git diff sees it, the swap file is not ignored, or the submodule's reading names the nested file"
  fi
  both8 "69/$name" "$path" "" inside
  rm -f "$tmp/repo8/tests/doctest/doctest/array" "$tmp/repo8/tests/doctest/doctest/vector" \
        "$tmp/repo8/tests/doctest/doctest/.doctest.h.swp" "$tmp/repo8/tests/doctest/deps/deep/stray.h"
done
r8 -c protocol.file.allow=always submodule update -q --init --recursive
git -C "$tmp/repo8/tests/doctest" update-index --assume-unchanged doctest/doctest.h
for how8 in ref message; do
  if [[ "$how8" == message ]]; then
    echo 69 >> "$tmp/repo8/docs/notes.md"
    r8 add docs/notes.md
    status="$(run_gate_in "$tmp/repo8" --message "$tmp/message_docs8.txt")"
    r8 reset -q --hard
  else
    status="$(run_gate_in "$tmp/repo8")"
  fi
  if [[ "$status" -ne 0 || "$(called)" != "$whole_chain" ]]; then
    fail "69/flag blob/$how8: a header assume-unchanged in the submodule and its index blob was refused, exit $status: [$(called)]"; show
  fi
done
echo edit >> "$tmp/repo8/tests/doctest/doctest/doctest.h"
if [[ "$(r8 status --porcelain | tr '\n' ' ')" != "$clean69" ]] || ! r8 diff --quiet \
   || cmp -s "$tmp/repo8/tests/doctest/doctest/doctest.h" "$tmp/doctest8/doctest/doctest.h"; then
  fail "69/flag precondition: git status names a change or a file but the sandbox's two untracked ones, git diff sees one, or the header is its blob"
fi
for how in ref message; do
  if [[ "$how" == message ]]; then
    echo 69 >> "$tmp/repo8/docs/notes.md"
    r8 add docs/notes.md
    status="$(run_gate_in "$tmp/repo8" --message "$tmp/message_docs8.txt")"
    r8 reset -q --hard
    holder69="the staged tree"
  else
    status="$(run_gate_in "$tmp/repo8")"
    holder69="HEAD"
  fi
  if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 || -n "$(called)" ]] \
     || ! grep -qF "GATE-FAILED: an index flag hides from git a file outside src/ that the build or the suite reads, so $holder69 is not what the suite would run" "$tmp/out.txt" \
     || ! grep -qF "[tests/doctest/doctest/doctest.h (assume-unchanged, not its index blob)]; $remedy8" "$tmp/out.txt"; then
    fail "69/flag/$how: the flagged header was not refused naming it, its flag and why before the suite in its mode's words with the remedy, exit $status: [$(called)]"; show
  fi
done
git -C "$tmp/repo8/tests/doctest" update-index --no-assume-unchanged doctest/doctest.h
git -C "$tmp/repo8/tests/doctest" checkout -q -- doctest/doctest.h
# green69 <row>: GATE-DONE through the whole chain by ref and under --message.
green69()
{
  local how
  for how in ref message; do
    if [[ "$how" == message ]]; then
      echo "$1" >> "$tmp/repo8/docs/notes.md"
      r8 add docs/notes.md
      status="$(run_gate_in "$tmp/repo8" --message "$tmp/message_docs8.txt")"
      r8 reset -q
      r8 checkout -q -- docs
    else
      status="$(run_gate_in "$tmp/repo8")"
    fi
    if [[ "$status" -ne 0 || "$(called)" != "$whole_chain" ]]; then
      fail "69/$1/$how: refused, exit $status: [$(called)]"; show
    fi
  done
}
mkdir -p "$tmp/repo8/tests/doctest/doctest/empty"
if [[ -n "$(ls -A "$tmp/repo8/tests/doctest/doctest/empty")" || "$(r8 status --porcelain | tr '\n' ' ')" != "$clean69" ]]; then
  fail "69/empty directory precondition: the directory holds something, or git status names it"
fi
green69 "empty directory"
rmdir "$tmp/repo8/tests/doctest/doctest/empty"
gitlink69="$(r8 ls-files -s tests/doctest | cut -d' ' -f2)"
rm -rf "$tmp/repo8/tests/doctest"
git clone -q "$tmp/doctest8" "$tmp/repo8/tests/doctest"
git -C "$tmp/repo8/tests/doctest" checkout -q --detach "$gitlink69"
if [[ ! -d "$tmp/repo8/tests/doctest/.git" || "$(r8 status --porcelain | tr '\n' ' ')" != "$clean69" ]] || ! r8 diff --quiet; then
  fail "69/.git directory precondition: the clone's .git is not a directory, or the superproject does not read it as its gitlink, clean"
fi
green69 ".git directory"
echo planted > "$tmp/repo8/tests/doctest/doctest/vector"
both8 "69/.git directory" tests/doctest/doctest/vector "" inside
rm -rf "$tmp/repo8/tests/doctest"
r8 -c protocol.file.allow=always submodule update -q --init --recursive
r8 submodule deinit -q -f tests/doctest
if [[ ! -d "$tmp/repo8/tests/doctest" || -n "$(ls -A "$tmp/repo8/tests/doctest")" ]]; then
  fail "69/deinit precondition: tests/doctest is not an empty directory once deinitialised"
fi
green69 deinit
for copied in doctest .gitignore ..x link; do
  case "$copied" in
    doctest) cp -R "$tmp/doctest8/doctest" "$tmp/repo8/tests/doctest/doctest" ;;
    .gitignore) cp "$tmp/doctest8/.gitignore" "$tmp/repo8/tests/doctest/.gitignore" ;;
    ..x) echo x > "$tmp/repo8/tests/doctest/..x" ;;
    link) ln -s nowhere "$tmp/repo8/tests/doctest/link" ;;
  esac
  if [[ "$(r8 status --porcelain | tr '\n' ' ')" != "$clean69" || -n "$(r8 ls-files --others --directory -- tests/)" ]]; then
    fail "69/copied $copied precondition: git status or the superproject's reading names it, or a file but the sandbox's two untracked ones"
  fi
  if [[ "$copied" == doctest ]] \
     && { r8 add -- tests/doctest/doctest/doctest.h > /dev/null 2>&1 || r8 cat-file -e :tests/doctest/doctest/doctest.h 2> /dev/null; }; then
    fail "69/copied doctest precondition: git add took a path inside the submodule not checked out"
    r8 reset -q
  fi
  both8 "69/copied $copied" tests/doctest/ "" inside
  if [[ "$copied" == link ]]; then
    echo planted > "$tmp/repo8/tests/vector"
    both8 "69/copied with tests/vector" tests/vector
    rm -f "$tmp/repo8/tests/vector"
  fi
  rm -rf "$tmp/repo8/tests/doctest/$copied"
done
r8 -c protocol.file.allow=always submodule update -q --init --recursive

fi

if [[ "$part" == all || "$part" == inputs ]]; then

# 70. This repository's root .clang-format-ignore (S404). clang-format reads
#     only the nearest .clang-format-ignore above each file it checks, so a
#     tracked one at the root that holds no pattern keeps one in any
#     directory above the checkout from taking a file out of `clang-format.sh
#     --check`, on every machine and for every run, the gate's or not. The
#     gate does not look above the checkout, where it could refuse a file the
#     person cannot remove; the suite holds the file instead, so a gate by ref
#     on a commit older than it judges as before: in this repository's index
#     (neither missing nor untracked), in its working tree, and no line a
#     pattern -- a line that, trimmed, is neither empty nor a `#` comment, as
#     clang-format 18 and 22 read one. Then the real clang-format.sh, this
#     repository's, run in the sandbox as the gate runs it: the misformatted
#     tests/test_a.cpp refused with no .clang-format-ignore at the sandbox's
#     root or in its parent (the precondition); passed with `repo8/tests/*` in
#     the parent while the root has none, the hole; and refused again, the
#     parent's file still there, once this repository's file is the root's.
ignore70="$src_root8/.clang-format-ignore"
if ! git -C "$src_root8" ls-files --error-unmatch -- .clang-format-ignore > /dev/null 2>&1; then
  fail "70: this repository's root .clang-format-ignore is not in its index, missing or untracked, so nothing keeps one above the checkout out of the format check"
elif [[ ! -f "$ignore70" ]]; then
  fail "70: this repository's root .clang-format-ignore is in its index but not in its working tree"
else
  pattern70="$(grep -vE '^[[:space:]]*(#|$)' "$ignore70" || true)"
  if [[ -n "$pattern70" ]]; then
    fail "70: this repository's root .clang-format-ignore holds a pattern, which takes files out of the format check: [${pattern70//$'\n'/ | }]"
  fi
fi
# format70: clang-format.sh --check in the sandbox, its output in format70.txt.
format70()
{
  (cd "$tmp/repo8" && bash "$src_root8/clang-format.sh" --check > "$tmp/format70.txt" 2>&1)
}
parent70="$tmp/.clang-format-ignore"
rm -f "$tmp/repo8/.clang-format-ignore" "$parent70"
if format70 || ! grep -q 'tests/test_a.cpp' "$tmp/format70.txt"; then
  fail "70 precondition: clang-format.sh --check did not refuse the misformatted tests/test_a.cpp with no .clang-format-ignore at the sandbox's root or above it: [$(tr '\n' ' ' < "$tmp/format70.txt")]"
else
  printf 'repo8/tests/*\n' > "$parent70"
  if ! format70; then
    fail "70 precondition: clang-format.sh --check refused with repo8/tests/* in the sandbox's parent and no root file: [$(tr '\n' ' ' < "$tmp/format70.txt")]"
  elif [[ ! -f "$ignore70" ]]; then
    fail "70: no root .clang-format-ignore in this repository to put at the sandbox's root"
  else
    cp "$ignore70" "$tmp/repo8/.clang-format-ignore"
    if format70 || ! grep -q 'tests/test_a.cpp' "$tmp/format70.txt"; then
      fail "70: with this repository's root .clang-format-ignore at the sandbox's root, repo8/tests/* in its parent still took tests/test_a.cpp out of clang-format.sh --check: [$(tr '\n' ' ' < "$tmp/format70.txt")]"
    fi
  fi
fi
rm -f "$parent70" "$tmp/format70.txt"
r8 checkout -q -- .clang-format-ignore

fi

if [[ "$part" == all || "$part" == adocs ]]; then

# 74. A file under adocs/ that the suite reads or imports, its index flag
#     hiding its working file (S408). Until S408 the gate asked nothing under
#     adocs/ (S404's D-a). Now a flag there is read as case 68 reads one
#     outside src/, over the classes S408's trace of the fast suite found it
#     reading: adocs/'s own .md files, the step files under plan_todo/ and
#     plan_current/, and under adocs/data/ its .py, .sh, .tsv, .txt, .pgn,
#     .json and .cpp files and S219_aa_calibration.log, the one log it reads.
#     Rows: a file of each class at once, assume-unchanged and skip-worktree
#     in turn, each edited; the plan_todo/ step file skip-worktree and absent.
#     Each time no file is its index blob, and `git status` names nothing (the
#     precondition). Until S408 each passed both modes; refused each way naming
#     every path, its flag and why, before the suite, naming what the suite
#     would not run in each mode's words, and the remedy. Then GATE-DONE each
#     way: each class's file flagged and its index blob; and flagged and edited
#     outside the classes -- a .md under plan_done/, a .md and a .patch under
#     adocs/data/, a .py below it -- beside an untracked adocs/data/json.py,
#     which the gate does not ask about (S404's D-a; S408 closed the import
#     class instead, test_adocs_import_order.py). Case 41's flagged log and
#     case 68's are outside the classes too.
read74=(adocs/data/S219_aa_calibration.log adocs/data/S999_census.cpp adocs/data/S999_fixture.json
        adocs/data/S999_games.pgn adocs/data/S999_reader.py adocs/data/S999_reading.txt
        adocs/data/S999_set.tsv adocs/data/S999_stage.sh adocs/plan.md
        adocs/plan_current/S998_step.md adocs/plan_todo/S999_step.md)
other74=(adocs/data/S999_change.patch adocs/data/S999_notes.md adocs/data/deep/S999_deep.py
         adocs/plan_done/S997_done.md)
mkdir -p "$tmp/repo8/adocs/plan_todo" "$tmp/repo8/adocs/plan_current" "$tmp/repo8/adocs/plan_done" \
         "$tmp/repo8/adocs/data/deep"
for path in "${read74[@]}" "${other74[@]}"; do
  echo "s408 $path" > "$tmp/repo8/$path"
done
r8 add adocs
r8 commit -q -m "S408's adocs files"
if [[ -n "$(r8 status --porcelain --untracked-files=no)" ]]; then
  fail "74 precondition: the sandbox is not clean after committing its adocs/ files"
fi
# flag74 <state> <first flag> <paths...>: <first flag> and the other one in
# turn from the first path, each file then edited, absent or untouched; the
# paths named with their flags, in the gate's words and git's index order, into
# named74.
flag74()
{
  local state="$1" first="$2" path index=0 flag
  shift 2
  named74=""
  for path in "$@"; do
    flag="$first"
    if ((index % 2 == 1)); then
      flag=assume-unchanged
      [[ "$first" == skip-worktree ]] || flag=skip-worktree
    fi
    index=$((index + 1))
    r8 update-index "--$flag" "$path"
    case "$state" in
      edited) echo edit >> "$tmp/repo8/$path" ;;
      absent) rm -f "$tmp/repo8/$path" ;;
    esac
    if [[ "$state" == absent ]]; then
      named74="$named74, $path ($flag, no such file)"
    else
      named74="$named74, $path ($flag, not its index blob)"
    fi
  done
  named74="${named74#, }"
}
# unflag74 <paths...>: both flags cleared and the tree put back; no flag left.
unflag74()
{
  local path
  for path in "$@"; do
    r8 update-index --no-skip-worktree "$path"
    r8 update-index --no-assume-unchanged "$path"
  done
  r8 reset -q --hard
  if [[ -n "$(r8 ls-files -v | grep -v '^H ' || true)" ]]; then
    fail "74: a flag outlived its row: [$(r8 ls-files -v | grep -v '^H ' | tr '\n' ' ')]"
  fi
}
# gate74 <how: ref|message> <row>: the gate by ref on HEAD, or under --message
# over a staged documentation change.
gate74()
{
  if [[ "$1" == message ]]; then
    echo "74 $2" >> "$tmp/repo8/docs/notes.md"
    r8 add docs/notes.md
    status="$(run_gate_in "$tmp/repo8" --message "$tmp/message_docs8.txt")"
  else
    status="$(run_gate_in "$tmp/repo8")"
  fi
}
for row in "edited|assume-unchanged|each class" "absent|skip-worktree|adocs/plan_todo/S999_step.md"; do
  IFS='|' read -r state first which <<< "$row"
  if [[ "$which" == "each class" ]]; then
    paths74=("${read74[@]}")
  else
    paths74=("$which")
  fi
  flag74 "$state" "$first" "${paths74[@]}"
  if [[ -n "$(r8 status --porcelain --untracked-files=no)" ]]; then
    fail "74/$state $which precondition: git status names a change"
  fi
  for path in "${paths74[@]}"; do
    if [[ -f "$tmp/repo8/$path" ]] && cmp -s "$tmp/repo8/$path" <(r8 show ":$path"); then
      fail "74/$state $which precondition: $path is its index blob"
    fi
  done
  for how in ref message; do
    gate74 "$how" "$row"
    holder74="HEAD"
    [[ "$how" == ref ]] || holder74="the staged tree"
    if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 || -n "$(called)" ]] \
       || ! grep -qF "GATE-FAILED: an index flag hides from git a file under adocs/ that the suite reads or imports, so $holder74 is not what the suite would run: [$named74]; $remedy8" "$tmp/out.txt"; then
      fail "74/$state $which/$how: not refused naming every path, its flag and why before the suite in its mode's words with the remedy, [$named74], exit $status: [$(called)]"; show
    fi
  done
  unflag74 "${paths74[@]}"
done
for row in "untouched|each class" "edited|outside the classes"; do
  IFS='|' read -r state which <<< "$row"
  if [[ "$which" == "each class" ]]; then
    paths74=("${read74[@]}")
  else
    paths74=("${other74[@]}")
    printf 'planted = True\n' > "$tmp/repo8/adocs/data/json.py"
  fi
  flag74 "$state" skip-worktree "${paths74[@]}"
  if [[ -n "$(r8 status --porcelain --untracked-files=no)" ]]; then
    fail "74/$state $which precondition: git status names a change"
  fi
  if [[ "$state" == edited ]]; then
    for path in "${paths74[@]}"; do
      if cmp -s "$tmp/repo8/$path" <(r8 show ":$path"); then
        fail "74/$state $which precondition: $path is its index blob"
      fi
    done
    if [[ "$(r8 ls-files --others --exclude-standard -- adocs/)" != adocs/data/json.py ]]; then
      fail "74/$state $which precondition: adocs/data/json.py is not untracked, or not alone: [$(r8 ls-files --others --exclude-standard -- adocs/ | tr '\n' ' ')]"
    fi
  fi
  for how in ref message; do
    gate74 "$how" "$row"
    if [[ "$status" -ne 0 || "$(called)" != "$whole_chain" ]]; then
      fail "74/$state $which/$how: a flagged file outside what the suite reads under adocs/, or one that is its index blob, or an untracked one, was refused, exit $status: [$(called)]"; show
    fi
  done
  rm -f "$tmp/repo8/adocs/data/json.py"
  unflag74 "${paths74[@]}"
done
# Since S415, each glob class by a second name (S408's fast check, F1). With
# one file in a class, a gate whose class was narrowed to that file's name --
# adocs/plan.md for every .md directly under adocs/, `*_reading.txt` for every
# .txt, `S*.sh` for every .sh -- passed every row above, and left unasked the
# files the suite reads there under other names, adocs/specs.md among them. So
# a second file in each glob class, its name sharing with the first nothing a
# narrowing could keep but the directory and the suffix: no leading S, no
# 999, no part of the first's stem. Committed after the rows above, which run
# on the tree they ran on before. Rows: the ten flagged in turn, from
# assume-unchanged and then from skip-worktree, so each carries each flag
# once, and edited. Each time git status names nothing, and each file is not
# its index blob and carries its flag (the precondition); refused each way
# naming every path, its flag and why, before the suite, in each mode's
# words, with the remedy.
second74=(adocs/data/match.pgn adocs/data/measure.sh adocs/data/oracle.json adocs/data/pairs.py
          adocs/data/positions.txt adocs/data/probe.cpp adocs/data/table.tsv
          adocs/plan_current/open.md adocs/plan_todo/later.md adocs/specs.md)
for path in "${second74[@]}"; do
  echo "s415 $path" > "$tmp/repo8/$path"
done
r8 add -- "${second74[@]}"
r8 commit -q -m "S415's second file in each class"
if [[ -n "$(r8 status --porcelain --untracked-files=no)" ]]; then
  fail "74/second precondition: the sandbox is not clean after committing the second files"
fi
for first in assume-unchanged skip-worktree; do
  flag74 edited "$first" "${second74[@]}"
  if [[ -n "$(r8 status --porcelain --untracked-files=no)" ]]; then
    fail "74/second from $first precondition: git status names a change"
  fi
  for path in "${second74[@]}"; do
    if cmp -s "$tmp/repo8/$path" <(r8 show ":$path"); then
      fail "74/second from $first precondition: $path is its index blob"
    fi
    case "$(r8 ls-files -v -- "$path")" in
      "h $path" | "S $path") ;;
      *) fail "74/second from $first precondition: $path carries no flag: [$(r8 ls-files -v -- "$path")]" ;;
    esac
  done
  for how in ref message; do
    gate74 "$how" "second from $first"
    holder74="HEAD"
    [[ "$how" == ref ]] || holder74="the staged tree"
    if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 || -n "$(called)" ]] \
       || ! grep -qF "GATE-FAILED: an index flag hides from git a file under adocs/ that the suite reads or imports, so $holder74 is not what the suite would run: [$named74]; $remedy8" "$tmp/out.txt"; then
      fail "74/second from $first/$how: not refused naming every second file, its flag and why before the suite in its mode's words with the remedy, [$named74], exit $status: [$(called)]"; show
    fi
  done
  unflag74 "${second74[@]}"
done
fi

if [[ "$part" == all || "$part" == names || "$part" == names2 \
      || "$part" == names3 || "$part" == names4 ]]; then

# Since S417, each class by every name the source tree holds in it (S415's
# fast check, N1): a gate whose class listed the two files planted above, or
# one pattern covering just those two, passed every row before this one. The
# names are the tracked ones under adocs/ of the checkout this file sits in,
# read from its index when the test runs. The classes are written here again,
# apart from the gate's call, so that a cut of the call is not followed. Each
# name is planted as one line naming it, not its contents, and committed. Four
# rows, one for each mode and flag, all the names flagged at once with the
# flag and edited: by ref with assume-unchanged (`names`), under --message
# with skip-worktree (`names2`), by ref with skip-worktree (`names3`) and
# under --message with assume-unchanged (`names4`). Each time git status names
# nothing, the flagged entries are exactly the tree's names with the flag, and
# no file is its index blob (the precondition); refused naming every one, its
# flag and why, before the suite, in the mode's words, with the remedy. A part
# for each row: the gate reads each flagged file with a git call of its own.
# A cut that still asks every name the tree holds passes these rows too
# (DEV_MANUAL.md, "The gate").
#
# class74 <path>: whether the gate asks <path> under adocs/, in this test's
# words: by its directory and its name's end.
class74()
{
  local dir="${1%/*}" name="${1##*/}"
  case "$dir" in
    adocs | adocs/plan_todo | adocs/plan_current)
      case "$name" in *.md) return 0 ;; esac
      ;;
    adocs/data)
      case "$name" in
        *.py | *.sh | *.tsv | *.txt | *.pgn | *.json | *.cpp | S219_aa_calibration.log) return 0 ;;
      esac
      ;;
  esac
  return 1
}
names74=()
if git -C "$src_root8" ls-files -z -- adocs > "$tmp/names74.z"; then
  while IFS= read -r -d '' path; do
    if class74 "$path"; then
      names74+=("$path")
    fi
  done < "$tmp/names74.z"
else
  fail "74/tree precondition: git ls-files read no index in $src_root8"
fi
if [[ ${#names74[@]} -eq 0 ]]; then
  fail "74/tree precondition: no tracked name under adocs/ in $src_root8 is in a class"
else
  mkdir -p "$tmp/repo8/adocs/plan_todo" "$tmp/repo8/adocs/plan_current" "$tmp/repo8/adocs/data"
  for path in "${names74[@]}"; do
    case "$path" in
      *$'\n'*) fail "74/tree precondition: [$path] holds a newline, which git hash-object --stdin-paths cannot read" ;;
    esac
    [[ -e "$tmp/repo8/$path" ]] || echo "tree $path" > "$tmp/repo8/$path"
  done
  # The empty commit on top keeps the gate by ref from sizing every
  # planted file.
  r8 add -- adocs
  r8 commit -q -m "the tree's names in each class"
  r8 commit -q --allow-empty -m "after the tree's names"
  if [[ -n "$(r8 status --porcelain --untracked-files=no)" ]]; then
    fail "74/tree precondition: the sandbox is not clean after committing the tree's names"
  fi
  case "$part" in
    names) rows74t="ref|assume-unchanged" ;;
    names2) rows74t="message|skip-worktree" ;;
    names3) rows74t="ref|skip-worktree" ;;
    names4) rows74t="message|assume-unchanged" ;;
    *) rows74t="ref|assume-unchanged message|skip-worktree ref|skip-worktree message|assume-unchanged" ;;
  esac
  for row in $rows74t; do
    IFS='|' read -r how first <<< "$row"
    tag=h
    [[ "$first" == assume-unchanged ]] || tag=S
    # In git's index order, the order ls-files gave. Into files: a string
    # grown a name at a time costs time quadratic in them.
    for path in "${names74[@]}"; do
      printf '%s %s\n' "$tag" "$path" >&5
      printf ', %s (%s, not its index blob)' "$path" "$first" >&6
    done 5> "$tmp/want74.txt" 6> "$tmp/named74.txt"
    printf '%s\0' "${names74[@]}" | r8 update-index "--$first" -z --stdin \
      || fail "74/tree from $first/$how precondition: git update-index --$first refused a name"
    for path in "${names74[@]}"; do
      echo edit >> "$tmp/repo8/$path"
    done
    if [[ -n "$(r8 status --porcelain --untracked-files=no)" ]]; then
      fail "74/tree from $first/$how precondition: git status names a change"
    fi
    # Every flagged entry, its tag, path and blob, in index order.
    r8 ls-files -z -s -v > "$tmp/entries74.z"
    while IFS= read -r -d '' entry; do
      meta="${entry%%$'\t'*}"
      path="${entry#*$'\t'}"
      tag="${meta%% *}"
      [[ "$tag" != H ]] || continue
      meta="${meta#* }"
      meta="${meta#* }"
      printf '%s %s\n' "$tag" "$path" >&4
      printf '%s\n' "$path" >&5
      printf '%s\n' "${meta%% *}" >&6
    done < "$tmp/entries74.z" 4> "$tmp/got74.txt" 5> "$tmp/paths74.txt" 6> "$tmp/blobs74.txt"
    if ! cmp -s "$tmp/got74.txt" "$tmp/want74.txt"; then
      fail "74/tree from $first/$how precondition: the flagged entries are not the tree's ${#names74[@]} names each with its flag: $(grep -c '' < "$tmp/got74.txt") flagged"
    fi
    r8 hash-object --stdin-paths < "$tmp/paths74.txt" > "$tmp/hashes74.txt"
    if [[ "$(grep -c '' < "$tmp/hashes74.txt")" -ne ${#names74[@]} ]]; then
      fail "74/tree from $first/$how precondition: git hash-object read $(grep -c '' < "$tmp/hashes74.txt") of the ${#names74[@]} files"
    fi
    while IFS= read -r path <&3 && IFS= read -r blob <&4 && IFS= read -r hash <&5; do
      if [[ "$hash" == "$blob" ]]; then
        fail "74/tree from $first/$how precondition: $path is its index blob"
      fi
    done 3< "$tmp/paths74.txt" 4< "$tmp/blobs74.txt" 5< "$tmp/hashes74.txt"
    if [[ "$how" == message ]]; then
      echo "74 tree from $first" >> "$tmp/repo8/docs/notes.md"
      r8 add docs/notes.md
      status="$(run_gate_in "$tmp/repo8" --message "$tmp/message_docs8.txt")"
    else
      status="$(run_gate_in "$tmp/repo8")"
    fi
    holder74="HEAD"
    [[ "$how" == ref ]] || holder74="the staged tree"
    # From a file: the line outgrows what one argument may hold.
    {
      printf '%s' "GATE-FAILED: an index flag hides from git a file under adocs/ that the suite reads or imports, so $holder74 is not what the suite would run: ["
      tail -c +3 "$tmp/named74.txt"
      printf '%s\n' "]; $remedy8"
    } > "$tmp/refusal74.txt"
    # A line of the output holding the refusal, as `grep -qF -f` asked until
    # S440: BSD grep refuses a pattern line over 65536 bytes ("out of
    # memory", exit 2), and this one grows with the tree's names past that.
    IFS= read -r want74t < "$tmp/refusal74.txt"
    held74t=no
    while IFS= read -r line74t || [[ -n "$line74t" ]]; do
      if [[ "$line74t" == *"$want74t"* ]]; then
        held74t=yes
        break
      fi
    done < "$tmp/out.txt"
    if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 || -n "$(called)" ]] \
       || [[ "$held74t" != yes ]]; then
      absent74t="none"
      for path in "${names74[@]}"; do
        if ! grep -qF -- "$path (" "$tmp/out.txt"; then
          absent74t="$path"
          break
        fi
      done
      fail "74/tree from $first/$how: not refused naming each of the tree's ${#names74[@]} names, its flag and why, before the suite in its mode's words with the remedy; first name not named [$absent74t], exit $status: [$(called)]"
      cut -c 1-400 "$tmp/out.txt" >&2
    fi
    printf '%s\0' "${names74[@]}" | r8 update-index --no-skip-worktree -z --stdin
    printf '%s\0' "${names74[@]}" | r8 update-index --no-assume-unchanged -z --stdin
    r8 reset -q --hard
    if [[ -n "$(r8 ls-files -v | grep -v '^H ' || true)" ]]; then
      fail "74/tree: a flag outlived its row: [$(r8 ls-files -v | grep -v '^H ' | head -n 5 | tr '\n' ' ')]"
    fi
  done
fi

fi
rm -rf "$tmp/repo8"
fi
if [[ "$part" == all || "$part" == base ]]; then

# 9. Static. bash 3.2 on the MacBook has none of these (S167, S177), and the
#    comments in the script name no such form, so the whole file is searched.
if ! bash -n "$gate_script"; then
  fail "9: gate.sh does not parse"
fi
for form in 'mapfile' 'readarray' 'declare -A' '&>>' '\$(nproc)' '\btimeout '; do
  if grep -qE "$form" "$gate_script"; then
    fail "9: gate.sh uses [$form], which bash 3.2 does not have"
  fi
done
if grep -qE '\$\{[A-Za-z_]+,,\}' "$gate_script"; then
  fail "9: gate.sh uses \${x,,}, which bash 3.2 does not have"
fi

fi

if [[ $failures -ne 0 ]]; then
  echo "$failures failure(s)" >&2
  exit 1
fi

echo "ok"
