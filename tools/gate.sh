#!/usr/bin/env bash
set -euo pipefail

# The commit gate. Runs the TESTS rule's suite in both builds and then checks
# the node signature the built binary prints against the `Bench:` line of the
# commit message under test (DEC-140, S189).
#
#   tools/gate.sh                        check HEAD
#   tools/gate.sh <ref>                  check any other commit, from a
#                                        checkout of it (S350)
#   tools/gate.sh --message FILE         check a message not yet committed,
#                                        against the staged tree
#   tools/gate.sh --build-parent ...     for `No functional change`, build the
#                                        parent and run its bench instead of
#                                        reading its message; a cached build
#                                        is played only once its `id name`
#                                        says it is the parent (S350)
#
# WHAT IT IS FOR. INV-6 -- a change claimed behaviour-neutral proves it with
# identical node counts -- was discharged by a person running
# `tools/search_bench.py` on two binaries and comparing three counts by eye,
# and nothing recorded the number where a script could read it. Every CI
# surveyed in `adocs/testing_strategy.md` 3.1 checks a bench signature from the
# commit message before anything else runs, and the fault-injection pass
# measured what it is worth here: 21 of 33 injected bugs moved the depth-9
# counts, including a one-ply reverse-futility floor drift that two of the
# three mate gates did not see.
#
# THE RULE IT ENFORCES. A commit that touches `src/` carries exactly one of:
#
#   Bench: <n>              the total `chesso bench` prints on that tree
#   No functional change    only when that total equals the parent's
#
# A commit that touches no `src/` file needs neither and may carry neither.
# "Ends with" in the COMMITS rule is read as "carries in its trailer block":
# commits here end with `Co-Authored-By:`, so the whole message is searched.
#
# THE SECOND RULE, DEC-220 and S233. A commit that closes an SPRT verdict --
# H1, H0 or no verdict -- carries the run's result block in fastchess's own
# line names, so that `git log` is the measurement ledger and
# `tools/ledger.py` can regenerate `plan.md`'s table from it:
#
#   SPRT | cand <sha> vs ref <sha>, <tc>, Hash=<n>, <book>, {e0, e1} nElo
#   Elo | <x> +/- <y>, nElo <x> +/- <y>
#   LLR | <l> (<a>, <b>) -> H1|H0|none
#   Games | N: <n> W: <w> L: <l> D: <d>, Ptnml [<5>]
#   Wall | <h> h <m> m, <g> games/h, forfeits <f>
#   Log | adocs/data/<file>
#
# An `SPRT |` line is the trigger: with one in the message all six are owed,
# each in that shape, and they have to say what the named log's last result
# says -- the two shas its `Results of` line names, the Elo and nElo with their
# errors, the LLR with its bounds, the `{e0, e1}` pair, N, W, L, D, the
# pentanomial, and the verdict of its `completed -` line below that `Results
# of` line, `none` when it has none (S362). A message with no
# `SPRT |` line is not touched by any of this. A candidate played from a dirty
# working tree is `cand <HEAD>+<hex>` (S256), and its diff is owed in the tree
# under adocs/data/, found by that blob id.
#
# THE THIRD RULE, DEC-235 and S241. A commit adds no file over 20 MB. S240's
# two rating reports reached GitHub at 59 MB each -- fastchess's whole console,
# 98.9 % the block it prints when a PV runs past a game-ending rule -- and
# GitHub warns at 50 MB and refuses at 100. A run's console, PGN and log stay
# with the run and go to the owner's archive; the tree takes the reading and
# a report trimmed to it. Checked before the suite, on the same tree the
# signature is read from.
#
# THE FOURTH RULE, DEC-136 and S359. From d6eaeb0 on, plan.md's "Where chesso
# stands" and "What this costs" each carry the stamp `tools/ledger.py --stamp`
# prints at the parent of the commit under test, and the table and figures
# under "The ledger" are its output there, so the commit after a verdict is
# refused until both sections are re-derived and the table regenerated. And
# the ledger the commit itself leaves must print, so a bad ledger input is
# refused in the commit that brings it. Checked before the suite; its comment
# below says what it reads and what it cannot hold.
#
# AND WHAT IT BUILDS, S362. Before the suite the two caches are read: `build`
# must be Release with CHESSO_TUNE off and `build-tune` Release with it on, both
# configured from this checkout, or "both builds" is not the two programs
# DEC-118 put in the gate. Both `ctest` calls carry `--no-tests=error`, so a
# label that selects nothing is red.
#
# AND THE TREE IT BUILDS IS THE COMMIT'S, S400. In both modes, before the
# suite: no file under src/ that git does not track, ignored or not, and no
# path under src/ whose index flag (skip-worktree, assume-unchanged) hides a
# working file that is not its index blob. Every run of the binary -- the
# bench, and the `uci` asked of a cached parent -- ends within a deadline, and
# a `Log |` path is refused unless it is spelt as git names the file, so both
# modes read one file. And since S404 the same two questions outside src/:
# no untracked file under tests/, tools/ or cmake/, inside a submodule there,
# nor at the root under a name CMake or clang-format looks up unasked, and no
# flag hiding an edit in any of those or in a file at the root. Each comment
# below says why.
#
# AND SINCE S405: a `Log |` path git holds as a symbolic link is refused in
# both modes, which read the link two ways; and INT, TERM or HUP ends the gate
# with a marker naming the signal and its status, 128 + n, not `exited 0`.
#
# AND SINCE S408: a flag hiding an edit to a file under adocs/ that the suite
# reads or imports is refused in both modes, before the suite. An untracked
# file there is still not asked.
#
# ON THIS MACHINE: `clang-format.sh` pins major 23 and the workstation has 22,
# so `export CLANG_FORMAT_MAJOR=22` before running this (`.moltke.local.md`,
# DEC-146). The pin is not overridden here: a gate that silences its own
# version check is not a gate.

# A MARKER ON EVERY EXIT PATH, SUCCESS AND FAILURE BOTH, armed before the first
# thing that can fail -- the same contract fastchess.sh's header states, for the
# same reason: a gate run detached is watched by something that has to be able
# to stop (WATCHERS rule, DEC-061). `marked` keeps the trap from printing a
# second marker after fail() has spoken; `completed` is what the trap asks,
# because bash 3.2 hands an EXIT trap `$? == 0` when the shell aborts under
# `set -u` and the status cannot be trusted (S167).
#
# `probe_pgid` is the process group of a binary being run under the deadline
# (probe_of, below), empty when none is. That group is not the gate's, so a
# Ctrl-C at the terminal does not reach it: the trap kills it on the way out,
# whatever the way out is (S400).
#
# `stopped_by` names the signal that stopped the gate, INT, TERM or HUP, empty
# while none has (S405). Until S405 none of the three was trapped, and bash ran
# the exit trap with `$?` read as 0, so a stopped gate printed `GATE-FAILED:
# exited 0` while it ended 130, 143 or 129, and a watcher reading the marker
# reported the wrong thing. Each now exits 128 + its number, and the exit trap
# names it; then the gate kills itself with that signal, so what ran it sees it
# die of the signal, as before S405: bash carries on after a command that
# exited 130 on a Ctrl-C, and stops after one that died of SIGINT. A trap runs
# between commands, so a signal sent to the gate alone while a suite command
# runs is acted on when that command ends; a Ctrl-C or a hangup reaches the
# whole process group, the command with it, and the gate at once.
#
# The trap's two markers carry `|| true` (S408, from S405's second round):
# with the gate's stderr closed the `echo` fails, and under `set -e` that
# ended the trap there, status 1, before the kill below, so a stopped gate
# exited 1 where it must die of the signal, and a plain failure exited 1
# whatever its status. No marker can be written then, either way.
marked=0
completed=0
probe_pgid=""
stopped_by=""
fail()
{
  marked=1
  echo "GATE-FAILED: $*" >&2
  exit 1
}

trap 'status=$?
      [[ -z "$probe_pgid" ]] || kill -KILL -- "-$probe_pgid" 2> /dev/null || true
      if ((marked == 0 && (status != 0 || completed == 0))); then
        if [[ -n "$stopped_by" ]]; then
          echo "GATE-FAILED: stopped by SIG$stopped_by, exit $status" >&2 || true
        else
          echo "GATE-FAILED: exited $status" >&2 || true
          ((status != 0)) || status=1
        fi
      fi
      if [[ -n "$stopped_by" ]]; then
        trap - EXIT "$stopped_by"
        kill -"$stopped_by" $$
      fi
      exit $status' EXIT
trap 'stopped_by=INT; exit 130' INT
trap 'stopped_by=TERM; exit 143' TERM
trap 'stopped_by=HUP; exit 129' HUP

# Anchored to the script and not to the caller, so a run from inside another
# checkout reads this repository -- the bug S160 fixed in fastchess.sh, avoided
# here by construction.
repo="$(cd -- "$(dirname -- "$0")/.." && pwd)"
real_git="$(command -v git)"
git()
{
  "$real_git" -C "$repo" "$@"
}

cd "$repo"

message_file=""
build_parent=0
ref=""

while (($# > 0)); do
  case "$1" in
    --message)
      shift
      (($# > 0)) || fail "--message needs a file"
      message_file="$1"
      ;;
    --build-parent) build_parent=1 ;;
    -*) fail "unknown option [$1]" ;;
    *)
      [[ -z "$ref" ]] || fail "two refs given: [$ref] and [$1]"
      ref="$1"
      ;;
  esac
  shift
done

if [[ -n "$message_file" ]]; then
  [[ -z "$ref" ]] || fail "--message and a ref are exclusive"
  [[ -f "$message_file" ]] || fail "no such message file [$message_file]"
else
  ref="${ref:-HEAD}"
fi

# THE SIZE OF WHAT THE COMMIT ADDS, before the suite, so the refusal is
# immediate. S240's two rating reports reached GitHub at 59 MB each -- a
# gauntlet's whole fastchess console, 98.9 % one warning family -- and
# GitHub warns at 50 MB and refuses at 100. A run's console, PGN and log stay
# with the run under .tuning/ and go to the owner's archive; what adocs/data/
# takes is the reading and a report trimmed to it (DEC-235). The line is 20 MB:
# an SPRT log, which DEC-220 requires in the tree, read 4 to 7 MB over 30000
# games, and nothing above the line has been evidence yet. Read from the
# staged index in message mode and from the commit otherwise -- the same tree
# the signature is read from -- as added, modified or type-changed blobs; a
# deletion moves no bytes in.
#
# `--no-renames` in both modes, so both read one thing (S362,
# 2026-12-01_tools_methods-F07). `git diff` detects renames by default and
# `git diff-tree` does not, so a file renamed and grown past the line was a
# status R the filter dropped in message mode -- the mode that runs before the
# commit exists -- and an A that was refused by ref, after it. Read without
# renames a rename is a deletion and an addition, and the added blob is sized;
# no tracked file is over the line, so a pure rename refuses nothing today.
#
# Two more entries, both found by S362's fast check. A type change, status T --
# a symlink replaced by a file -- adds a blob as an A does and was filtered out
# with `--diff-filter=AM`. And a submodule pointer, mode 160000 (tests/doctest
# is one), names a commit of another repository that `git cat-file -s` cannot
# read: the gate died `GATE-FAILED: exited 128` on it, so a doctest bump could
# not pass. A gitlink adds no bytes to this tree, so it is skipped by its mode.
max_blob_bytes=$((20 * 1024 * 1024))
if [[ -n "$message_file" ]]; then
  added="$(git diff --cached --raw --no-abbrev --no-renames --diff-filter=AMT)"
else
  added="$(git diff-tree -r --no-commit-id --raw --no-abbrev --no-renames --diff-filter=AMT "$ref")"
fi
while read -r _ mode _ blob _ path; do
  [[ -n "$path" ]] || continue
  [[ "$mode" != "160000" ]] || continue
  bytes="$(git cat-file -s "$blob")"
  ((bytes <= max_blob_bytes)) \
    || fail "[$path] is $bytes bytes, over the $max_blob_bytes this tree takes (DEC-235): keep it with the run, commit its reading"
done <<< "$added"

# WHAT THE TWO DIRECTORIES ARE, before the suite (S362,
# 2026-12-01_tools_methods-F10). The suite below builds and tests them by name,
# and "both builds" means two different programs only when they are: `build`
# Release with CHESSO_TUNE off, the shipping code, and `build-tune` Release with
# it on, the code every tuning run plays, where src/search_params.hpp is a
# settable variable instead of a constant (DEC-118). A `build-tune` configured
# without the option is the shipping build tested twice, and the break DEC-118
# was written for goes unseen again. Release, because that is the binary that
# ships and that fastchess.sh plays, and the configuration the fast label's
# 60 s per-test limit is set for (CHESSO_TEST_TIMEOUT, tests/CMakeLists.txt).
# tools/gate_extra.sh refuses a wrong cache for its own directories the same way
# (configure_and_verify). CHESSO_TUNE is read as CMake reads a boolean, so a
# directory configured with `-DCHESSO_TUNE=1` is the tune build it is; any other
# value, an empty one or IGNORE among them, is refused rather than guessed.
#
# And each must be this checkout's (S362's fast check): CMAKE_HOME_DIRECTORY,
# the source tree the cache was configured from, has to be this repository. A
# `build/` copied or linked in from another checkout would be built, tested and
# benched from that checkout's sources, and the gate would vouch for a tree it
# never compiled. Compared as physical paths, `pwd -P` on both sides, so a
# repository reached through a symlink -- macOS's /tmp is one -- is itself.
repo_physical="$(pwd -P)"
cache_or_fail()
{
  local dir="$1" want="$2" cache="$1/CMakeCache.txt" type tune home home_physical=""
  [[ -f "$cache" ]] \
    || fail "$dir/ is not configured: no $cache; configure it as DEV_MANUAL.md's Build section gives"
  home="$(sed -n 's/^CMAKE_HOME_DIRECTORY:[A-Z]*=//p' "$cache")"
  if [[ -n "$home" ]]; then
    home_physical="$(cd "$home" 2> /dev/null && pwd -P || true)"
  fi
  [[ -n "$home_physical" && "$home_physical" == "$repo_physical" ]] \
    || fail "$dir/ was configured from [$home], not from this checkout [$repo_physical]; remove $dir/ and configure it as DEV_MANUAL.md's Build section gives"
  type="$(sed -n 's/^CMAKE_BUILD_TYPE:[A-Z]*=//p' "$cache")"
  [[ "$type" == "Release" ]] \
    || fail "$dir/ is configured CMAKE_BUILD_TYPE=[$type], and the gate tests Release; remove $dir/ and configure it as DEV_MANUAL.md's Build section gives"
  tune="$(sed -n 's/^CHESSO_TUNE:[A-Z]*=//p' "$cache" | tr '[:lower:]' '[:upper:]')"
  case "$tune" in
    ON | YES | TRUE | Y | 1) tune=ON ;;
    OFF | NO | FALSE | N | 0) tune=OFF ;;
    *) fail "$dir/ carries CHESSO_TUNE=[$tune] in $cache, which is neither on nor off; remove $dir/ and configure it as DEV_MANUAL.md's Build section gives" ;;
  esac
  [[ "$tune" == "$want" ]] \
    || fail "$dir/ is configured with CHESSO_TUNE $tune, and the gate needs it $want there (DEC-118); remove $dir/ and configure it as DEV_MANUAL.md's Build section gives"
}
cache_or_fail build OFF
cache_or_fail build-tune ON

# WHAT TREE A REF IS JUDGED ON, S350 (2026-12-01_adversarial-F04). The suite
# below builds this checkout and the signature is read off what it built, so by
# ref the gate judges <ref> only when this checkout is <ref>'s tree. Until S350
# nothing compared the two: `tools/gate.sh <ref>` benched the working tree
# against <ref>'s `Bench:` line, and on HEAD an uncommitted edit under src/ was
# benched against HEAD's -- a pass or a failure about a tree the commit does not
# hold. Refused rather than built aside: a build of <ref> elsewhere would leave
# the suite judging this checkout. Two questions, before anything is built. The
# tracked files against <ref>'s tree as `git diff` reads them, staged and
# unstaged alike, the convention of message mode's refusal below and of the
# `-dirty` stamp (cmake/build_info.cmake). And no untracked file under src/,
# below, which since S400 asks the same in message mode. Message mode's own
# tree is the staged one, and the working tree is held to it after the suite.
if [[ -z "$message_file" ]]; then
  git diff --quiet "$ref" -- \
    || fail "this checkout is not $ref's tree, so the suite and the bench would judge another tree against its message; run the gate from a checkout of $ref (DEV_MANUAL.md, \"The gate\")"
fi

# WHAT GIT DOES NOT SEE UNDER src/, IN BOTH MODES, S400. src/CMakeLists.txt
# compiles `file(GLOB ... *.cpp)`, and src/ is every target's include
# directory, so a file there that the commit does not hold can be in the binary
# the signature is read from, and as committed the tree may not even link.
# Three ways git's own questions miss one, each a refusal here, before the
# suite:
#
# An untracked file. S350 asked by ref only; message mode's `git diff --quiet`,
# after the suite, lists no untracked file, so a commit that forgot to `git add`
# a new source passed on a binary that held it (S400's (a)).
#
# An ignored one. `--exclude-standard` drops what .gitignore matches, and its
# `build-*` matches at any depth, so `src/build-x.cpp` passed by ref as well
# (S400's (b)). Nothing is excluded here: every file under src/ that git does
# not track is named, a directory wholly untracked once by its name, an empty
# one not at all, since it holds nothing to compile. Outside src/ the build's
# other inputs are asked below (S404); an untracked file anywhere else is not
# asked about, in either mode.
#
# A path whose index flag hides its working file (S400's (c)). `git diff`
# takes a skip-worktree or assume-unchanged entry as matching its index blob
# without reading the file, so both modes' tree tests read clean over an edit,
# or over a file absent from a sparse checkout, which the build compiles or
# misses all the same (S350's case 41 saw it under adocs/data/). Each flagged
# entry under src/ is read: refused when no regular file is there, or when the
# file is not its index blob as `git hash-object` reads it -- the blob `git
# add` would write, through the same filters. A flagged file that is its blob
# passes. A flagged link is refused whatever it points at, since hash-object
# reads the file a link names and never the link's own blob. The build's
# other inputs are read the same way below (S404), and the files the suite
# reads under adocs/ (S408); a flagged file elsewhere, a block's log among
# them, is read out of the tree by ref and is the tree's in message mode
# (S350).
if [[ -n "$message_file" ]]; then
  src_holder="the staged tree"
  src_remedy="git add what the commit holds and remove the rest"
else
  src_holder="$ref"
  src_remedy="remove them or run the gate from a checkout of $ref"
fi
strays="$(git ls-files --others --directory --no-empty-directory -- src/)"
[[ -z "$strays" ]] \
  || fail "untracked under src/, which src/CMakeLists.txt's glob compiles or a source includes and $src_holder does not hold, ignored or not: [${strays//$'\n'/, }]; $src_remedy"
hidden=""
# `<tag> <mode> <blob> <stage>\t<path>`, NUL-ended. Under `-s` the tag is `H`,
# `S` for skip-worktree or `M` for an unmerged entry, lowercase when the entry
# is also assume-unchanged: `s` both flags, `h` assume-unchanged alone. An
# unmerged entry takes neither flag (`git update-index` refuses to mark one),
# so `m` does not occur. The remedy names one call per flag: given both
# options, `git update-index` applies the assume-unchanged one alone.
while IFS= read -r -d '' entry; do
  meta="${entry%%$'\t'*}"
  path="${entry#*$'\t'}"
  tag="${meta%% *}"
  meta="${meta#* * }"
  blob="${meta%% *}"
  case "$tag" in
    S) flag="skip-worktree" ;;
    s) flag="skip-worktree, assume-unchanged" ;;
    h) flag="assume-unchanged" ;;
    *) continue ;;
  esac
  if [[ ! -f "$path" ]]; then
    hidden="$hidden, $path ($flag, no such file)"
  elif [[ "$(git hash-object -- "$path")" != "$blob" ]]; then
    hidden="$hidden, $path ($flag, not its index blob)"
  fi
done < <(git ls-files -z -s -v -- src/)
[[ -z "$hidden" ]] \
  || fail "an index flag hides from git a file under src/ that the build reads, so $src_holder is not what the suite would build: [${hidden#, }]; clear each flag with its own call, 'git update-index --no-skip-worktree <path>' and 'git update-index --no-assume-unchanged <path>', and re-run"

# THE SAME TWO QUESTIONS OUTSIDE src/, IN BOTH MODES, S404. Asked where the
# build, the suite and the format check read, as traced on a configure, a
# build, a preprocess of every translation unit, the fast suite and
# clang-format.sh (S404's step file lists what each read and the command):
#
# No file git does not track, ignored or not, under tests/, tools/ or cmake/.
# tests/ and tools/ are include directories of the test targets, so the
# compiler looks in them for every header a test includes, <vector> among
# them, before the system's; the suite runs and imports Python from both; and
# their CMakeLists.txt name sources there, as CMakeLists.txt names cmake/'s,
# so a file a commit forgot to add is built here and missing from the commit.
# Two exclusions, neither a file read in place of one a commit holds: a .pyc
# under __pycache__/, which Python writes beside a source and reads only for
# that source as it stands; and tools/gate.sh, this script, tracked in every
# checkout and an untracked copy only where a test runs one. At the root,
# where the build reads by name and machine-local files lie ignored, only the
# names a tool looks up there unasked: .clang-format-ignore, the nearest of
# which clang-format reads above each file it checks, and PreLoad.cmake and
# Platform/, which CMake reads at configure. Since S404 the root's
# .clang-format-ignore is tracked and holds no pattern, so none above the
# checkout is read; the suite holds it so (test_gate_script.sh's case 70), not
# this script, which judges a commit older than the file as before.
#
# No path whose index flag hides its working file, read as for src/ above,
# under tests/, tools/ and cmake/ and at the root, whose files the build
# (CMakeLists.txt), the format check (.clang-format, clang-format.sh) and the
# suite (fastchess.sh, rating.sh, .gitignore and more) read by name.
#
# Not adocs/ here, though the suite reads there too: what it reads there is
# asked after these, for flags alone (S408, below).
#
# And both questions inside a submodule, tests/doctest, whose doctest/ is
# every test target's system include directory, searched before the
# compiler's own. A submodule is a repository of its own: neither reading
# above sees into it, and `git diff` takes an untracked file there as nothing
# and a flagged one as its blob, so the superproject's tree checks pass over
# both. Each gitlink the flag reading meets is asked in its own repository,
# whole, its own submodules after it. One not checked out is an empty
# directory, which passes; files there are no checkout git can read, and are
# refused as untracked. git add refuses a path inside a submodule, checked out
# or not ("is in submodule"), so what lies there is refused on its own, its
# remedy under --message removal alone.
inputs_strays="$(git ls-files --others --directory --no-empty-directory -- tests/ tools/ cmake/ .clang-format-ignore PreLoad.cmake Platform/ ':(exclude,glob)**/__pycache__/*.pyc' ':(exclude,literal)tools/gate.sh')"
inputs_inside=""
inputs_hidden=""
inputs_modules=""
# $1 the repository asked, `.` or a submodule's directory; $2 the prefix its
# paths are named with; the rest its pathspecs. The entry's form and its tags
# are the ones read for src/ above; mode 160000 is a gitlink.
inputs_flagged()
{
  while IFS= read -r -d '' input_entry; do
    input_meta="${input_entry%%$'\t'*}"
    input_path="${input_entry#*$'\t'}"
    input_tag="${input_meta%% *}"
    input_meta="${input_meta#* }"
    [[ "${input_meta%% *}" != 160000 ]] || inputs_modules="$inputs_modules$2$input_path"$'\n'
    input_meta="${input_meta#* }"
    input_blob="${input_meta%% *}"
    case "$input_tag" in
      S) input_flag="skip-worktree" ;;
      s) input_flag="skip-worktree, assume-unchanged" ;;
      h) input_flag="assume-unchanged" ;;
      *) continue ;;
    esac
    if [[ ! -f "$1/$input_path" ]]; then
      inputs_hidden="$inputs_hidden, $2$input_path ($input_flag, no such file)"
    elif [[ "$(git -C "$1" hash-object -- "$input_path")" != "$input_blob" ]]; then
      inputs_hidden="$inputs_hidden, $2$input_path ($input_flag, not its index blob)"
    fi
  done < <(git -C "$1" ls-files -z -s -v -- "${@:3}")
}
inputs_flagged . "" ':(glob)*' cmake/ tests/ tools/
while [[ -n "$inputs_modules" ]]; do
  input_module="${inputs_modules%%$'\n'*}"
  inputs_modules="${inputs_modules#*$'\n'}"
  if [[ ! -e "$input_module/.git" ]]; then
    # Not checked out, so git sees nothing there, `git status` included: a
    # directory holding files is named whole, as a copy of a checkout would be.
    # Globs, not ls, since the gate runs on bash and git alone; a pattern that
    # matches nothing stays as written and names no file.
    for input_file in "$input_module"/* "$input_module"/.[!.]* "$input_module"/..?*; do
      if [[ -e "$input_file" || -L "$input_file" ]]; then
        [[ -z "$inputs_inside" ]] || inputs_inside="$inputs_inside"$'\n'
        inputs_inside="$inputs_inside$input_module/"
        break
      fi
    done
    continue
  fi
  # An assignment, so a submodule git cannot read stops the gate (set -e).
  input_module_strays="$(git -C "$input_module" ls-files --others --directory --no-empty-directory)"
  while IFS= read -r input_stray; do
    [[ -n "$input_stray" ]] || continue
    [[ -z "$inputs_inside" ]] || inputs_inside="$inputs_inside"$'\n'
    inputs_inside="$inputs_inside$input_module/$input_stray"
  done <<< "$input_module_strays"
  inputs_flagged "$input_module" "$input_module/" .
done
[[ -z "$inputs_strays" ]] \
  || fail "untracked among what the build and the suite read outside src/, which $src_holder does not hold, ignored or not: [${inputs_strays//$'\n'/, }]; $src_remedy"
inputs_inside_remedy="$src_remedy"
[[ -z "$message_file" ]] || inputs_inside_remedy="remove them, since git add refuses a path inside a submodule"
[[ -z "$inputs_inside" ]] \
  || fail "untracked inside a submodule the build and the suite read, which $src_holder does not hold, ignored or not: [${inputs_inside//$'\n'/, }]; $inputs_inside_remedy"
[[ -z "$inputs_hidden" ]] \
  || fail "an index flag hides from git a file outside src/ that the build or the suite reads, so $src_holder is not what the suite would run: [${inputs_hidden#, }]; clear each flag with its own call, 'git update-index --no-skip-worktree <path>' and 'git update-index --no-assume-unchanged <path>', and re-run"

# WHAT THE SUITE READS UNDER adocs/, IN BOTH MODES, S408: the flag question
# alone, read as above. tools/plan_prose_check.py reads plan.md, specs.md and
# the step files under plan_todo/ and plan_current/; the suite runs or imports
# adocs/data/'s scripts, and they and the C++ tests read fixtures there. So a
# flag hiding an edit there hides from git what the suite ran. Asked over the
# classes S408's trace of the fast suite (strace over execve and openat) found
# it reading: adocs/'s own .md files, the step files, and under adocs/data/
# the .py, .sh, .tsv, .txt, .pgn, .json and .cpp files and the one log it
# reads, S219_aa_calibration.log. Classes and not a list, so a fixture a later
# test adds there is asked without a change here. Not the rest of adocs/: a
# run's log, read out of the commit by ref (S350; test_gate_script.sh's cases
# 41 and 68 hold a flagged one passing), a diff, a patch, the done steps and
# the audits, which nothing in the suite reads. An untracked file under adocs/
# is not asked (S404's D-a): a step's evidence lies there untracked in its own
# worktree until the coordinator stages it, so asking would refuse that
# worktree's gate by ref. The one way such a file reached the suite, a script
# taking a module from adocs/data/ before the standard library, is closed in
# the scripts instead (tests/test_adocs_import_order.py). `inputs_hidden` is
# empty here: the refusal above spoke otherwise.
inputs_flagged . "" ':(glob)adocs/*.md' ':(glob)adocs/plan_todo/*.md' ':(glob)adocs/plan_current/*.md' \
  ':(glob)adocs/data/*.py' ':(glob)adocs/data/*.sh' ':(glob)adocs/data/*.tsv' ':(glob)adocs/data/*.txt' \
  ':(glob)adocs/data/*.pgn' ':(glob)adocs/data/*.json' ':(glob)adocs/data/*.cpp' \
  ':(literal)adocs/data/S219_aa_calibration.log'
[[ -z "$inputs_hidden" ]] \
  || fail "an index flag hides from git a file under adocs/ that the suite reads or imports, so $src_holder is not what the suite would run: [${inputs_hidden#, }]; clear each flag with its own call, 'git update-index --no-skip-worktree <path>' and 'git update-index --no-assume-unchanged <path>', and re-run"

# THE FOURTH RULE, DEC-136 and S359: THE STANDING AND THE COST ARE AT THE
# LEDGER. plan.md's "Where chesso stands" and "What this costs" are derived by
# hand from the ledger and re-derived at every verdict (DEC-136); the table and
# figures under "The ledger" are tools/ledger.py's output. Nothing failed when
# the ledger moved and the prose did not, and the cost section stood unmoved
# through 23 verdicts (2026-12-01_plan_adversarial-F10, the class of
# 2026-09-04_plan_review-F03 and -F04). Each of the two sections carries one
# stamp, "from the ledger at <n> rows, the last <run> (`<sha>`)", and the
# commit is held to the ledger at its parent -- HEAD in message mode, <ref>^ by
# ref -- through `tools/ledger.py --rev`, which reads that commit's `git log`,
# seed and override file whatever the working tree holds: both stamps must be
# the stamp `--stamp` prints there, and the table and figures paragraph must be
# its output, line for line. The commit that records a verdict passes, its
# parent's ledger not yet holding the row its own block adds; the commit after
# it is refused until the table is regenerated and both sections are re-derived
# and stamped. A stamp behind is refused as behind, and one ahead of the
# ledger, or naming another run or commit, as not the ledger's: the stamp says
# which ledger the section was derived from, and a ledger the parent does not
# have is no derivation. What it reads is the tree under test, as the rules
# above read it: the staged index in message mode, the commit by ref.
#
# THE LEDGER THE COMMIT LEAVES (S359's fast check, F1). Held only to its
# parent, a commit bringing an input no ledger can print -- an override row
# whose sha closes no verdict, a block whose subject names no step -- passed,
# and every commit after it was refused, the one removing it among them, since
# each reads the input back out of its parent and history is not rewritten.
# So the commit's own ledger must print as well, once the parent's has:
# `tools/ledger.py --rev <ref>` by ref, and in message mode `--pending
# <message file>`, `git log` from HEAD with the seed and override file as
# staged and the message's own block, which writes nothing into the
# repository. The refusal is in ledger.py's own words.
#
# What it cannot hold, plainly (DEV_MANUAL.md, "The gate"): a figure no ledger
# row moves -- a gauntlet, a drift point, a 32+0.32 reading, an Open-order
# decision, a step file's price -- and a stamp moved without the section
# re-derived. Those stay with the step that takes the reading and the fast
# check over it.
#
# FROM d6eaeb0 ON, in DEC-140's form: the commit that restructured plan.md for
# the close of phase one (DEC-394) is the first to carry both stamps in this
# form, at the ledger of its parent, and every commit after it to S359's has.
# The rule binds a commit at or after it -- the staged commit when HEAD is, a
# ref when it is -- and passes any other with a line saying so, so `<ref>` on
# an older commit is not refused for want of a stamp. The value is a golden of
# tests/test_gate_script.sh, case 50, held to the real repository; a value that
# names no commit reads as not binding, and that line prints it whole.
standing_start=d6eaeb0899236ecf1409e1d4caed2d7855b5a0fb
if [[ -n "$message_file" ]]; then
  standing_tip="HEAD"
  standing_parent="HEAD"
  standing_tree=":"
  standing_own="--pending"
  standing_own_of="$message_file"
else
  standing_tip="$ref"
  standing_parent="$ref^"
  standing_tree="$ref:"
  standing_own="--rev"
  standing_own_of="$ref"
fi
if git merge-base --is-ancestor "$standing_start" "$standing_tip" 2> /dev/null; then
  standing_plan="$(git cat-file blob "${standing_tree}adocs/plan.md" 2> /dev/null)" \
    || fail "adocs/plan.md is not in the tree under test, and S359's rule holds its standing and cost to the ledger"
  # Two runs, the block and the stamp: neither prints the other. Their own
  # message, on a refusal, is on stderr above the marker.
  ledger_block="$(python3 tools/ledger.py --rev "$standing_parent")" \
    || fail "tools/ledger.py --rev $standing_parent failed, so plan.md cannot be held to the ledger at $standing_parent"
  ledger_stamp="$(python3 tools/ledger.py --rev "$standing_parent" --stamp)" \
    || fail "tools/ledger.py --rev $standing_parent --stamp failed, so plan.md cannot be held to the ledger at $standing_parent"
  # The run is the subject rule's (tools/ledger.py, RUN_RE): S<nnn> and its
  # qualifiers. The count starts at 1, so a leading zero, which (( )) would
  # read as octal, is malformed. Bracket expressions, no backslashes: the
  # convention of the block's regexes above.
  re_stamp='from the ledger at ([1-9][0-9]*) rows, the last (S[0-9]{3}(( v[0-9]+)|( leg [0-9]+)|( F[0-9]+))*) [(]`([0-9a-f]{7})`[)]'
  [[ "$ledger_stamp" =~ ^$re_stamp$ ]] \
    || fail "tools/ledger.py --rev $standing_parent --stamp printed [$ledger_stamp], not a stamp"
  ledger_rows="${BASH_REMATCH[1]}"
  # The ledger the commit leaves, once the parent's has printed: a parent whose
  # own does not is named as such above.
  standing_own_error="$(python3 tools/ledger.py "$standing_own" "$standing_own_of" 2>&1 > /dev/null)" \
    || fail "the ledger this commit leaves does not print, so it is refused before the suite, as every commit after it would be (S359): tools/ledger.py $standing_own $standing_own_of says [${standing_own_error}]"
  standing_problems=""
  # section_of <heading>: the lines under the heading, to the next heading of
  # any level. A subsection is not its parent's: "What this costs" ends where
  # its "### What the formula says" begins, and "Priced by class", below it,
  # quotes the stamp's form, which is not a stamp.
  section_of()
  {
    printf '%s\n' "$standing_plan" | sed -n "/^$1/,/^#/p" | grep -v '^#' || true
  }
  # stamp_check <heading> <name>: the section's one stamp against the ledger's.
  # Read as markdown reads a paragraph, line breaks as spaces, so a stamp a
  # re-wrap splits across two lines is still the one stamp. A heading is looked
  # for in a here-string and never through `printf ... | grep -q`: grep exits on
  # its first match, printf takes SIGPIPE on the rest of a file as large as
  # plan.md, and pipefail reads that as no match -- every section of the real
  # plan.md read as missing until S359's own sweep of the history found it.
  stamp_check()
  {
    local text found
    if ! grep -q "^$1" <<< "$standing_plan"; then
      standing_problems="$standing_problems; plan.md has no \"$2\" section"
      return 0
    fi
    text="$(section_of "$1" | tr '\n' ' ' | tr -s ' ')"
    found="$(printf '%s\n' "$text" | grep -o 'from the ledger at' | wc -l | tr -d ' ' || true)"
    if ((found == 0)); then
      standing_problems="$standing_problems; \"$2\" carries no stamp, and owes \"$ledger_stamp\""
    elif ((found != 1)); then
      standing_problems="$standing_problems; \"$2\" carries $found stamps, and owes one"
    elif ! [[ "$text" =~ $re_stamp ]]; then
      standing_problems="$standing_problems; \"$2\"'s stamp is malformed: [$(printf '%s\n' "$text" | grep -oE 'from the ledger at .{0,60}' | head -n 1 || true)], not \"from the ledger at <n> rows, the last <run> (\`<sha>\`)\""
    elif ((BASH_REMATCH[1] < ledger_rows)); then
      standing_problems="$standing_problems; \"$2\" is stamped at ${BASH_REMATCH[1]} rows, behind the $ledger_rows the ledger at $standing_parent holds: re-derive it (DEC-136) and stamp it \"$ledger_stamp\""
    elif [[ "${BASH_REMATCH[0]}" != "$ledger_stamp" ]]; then
      standing_problems="$standing_problems; \"$2\" is stamped \"${BASH_REMATCH[0]}\", and the ledger at $standing_parent stamps \"$ledger_stamp\""
    fi
  }
  stamp_check '## Where chesso stands' 'Where chesso stands'
  stamp_check '## What this costs' 'What this costs'
  # The table and the figures paragraph, from the table's header line to the
  # paragraph's first line, against the output whole: a row added, dropped or
  # edited by hand, or a figure, is a difference.
  ledger_heading='### The ledger: '
  if ! grep -q "^$ledger_heading" <<< "$standing_plan"; then
    standing_problems="$standing_problems; plan.md has no \"The ledger\" section"
  else
    plan_block="$(section_of "$ledger_heading" | sed -n '/^| run | what it measured |/,/^[*][*]The ledger holds /p')"
    if [[ "$plan_block" != "$ledger_block" ]]; then
      plan_rows="$(printf '%s\n' "$plan_block" | grep -c '^| ' || true)"
      standing_problems="$standing_problems; the table and figures under \"The ledger\" are not tools/ledger.py's output at $standing_parent (the table holds $((plan_rows > 0 ? plan_rows - 1 : 0)) rows, the ledger $ledger_rows): run python3 tools/ledger.py --rev $standing_parent and replace both, whole"
    fi
  fi
  [[ -z "$standing_problems" ]] \
    || fail "plan.md is not at the ledger at $standing_parent, \"$ledger_stamp\" (DEC-136, S359)${standing_problems}"
  echo "Standing checked: \"Where chesso stands\", \"What this costs\" and \"The ledger\" are at the ledger at $standing_parent, \"$ledger_stamp\""
else
  echo "Standing not checked: $standing_tip is not $standing_start or a descendant of it, where S359's rule starts"
fi

# THE SUITE FIRST. The TESTS rule's command, read as one status: piping ctest
# into anything hides the status behind the pipe's last stage (DEV_MANUAL.md,
# "Test"). A failure here is a failure of the gate, not a signature question,
# so it is reported as itself. `--no-tests=error` on both ctest calls (S362,
# F10): without it a label that selects nothing prints "No tests were found!!!"
# and exits 0, and the gate would go green on a suite that ran nothing.
cmake --build build -j8 \
  && ctest --test-dir build -L fast --output-on-failure --no-tests=error \
  && cmake --build build-tune -j8 \
  && ctest --test-dir build-tune -L fast --output-on-failure --no-tests=error \
  && ./clang-format.sh --check \
  || fail "TESTS rule command failed"

# THE SIGNATURE, off the binary the suite just built. `bench` runs
# synchronously, so `quit` written after it on the same pipe is read only once
# it has returned -- unlike `go`, where the same shape kills the search
# (TOOLCHAIN.md, "The chess oracle"). The last matching line is taken so a
# future `info string` cannot be mistaken for it.
#
# The `|| true` is load-bearing. `grep` exits 1 when a binary prints no
# signature line, and under `set -o pipefail` that fails the whole pipeline and
# the assignment with it, so errexit killed the script one line above the check
# written for exactly that case and the trap reported the generic
# `GATE-FAILED: exited 1`. Caught by case 8 of tests/test_gate_script.sh.
#
# EVERY RUN OF A BINARY ENDS WITHIN A DEADLINE, S400 (its (d)). The bench, and
# the `uci` a cached parent is asked below, waited on the binary with no
# limit, so one that never answered held the gate, and whatever watched it, to
# the watcher's ceiling. `probe_deadline` seconds is what a run gets: 60, the
# fast label's per-test limit in a Release build (CHESSO_TEST_TIMEOUT,
# tests/CMakeLists.txt), inside which test_uci_surface already runs the bench
# set twice in the suite this script has just passed. Measured 2026-12-06 on
# the workstation at load 2 to 3 (hyperfine, 10 runs each): a Release bench
# 1.17 to 1.25 s, native, portable -- the slowest arch fastchess.sh can cache
# a parent as -- and tune alike, so 48 times over; a `uci` answer 8 ms. Every
# binary the gate runs is a Release build: `build/` by the cache check above,
# a parent built below or cached by fastchess.sh, both Release. The line is
# replaced in the sandboxes of tests/test_gate_script.sh, as `standing_start`
# is, and held there to this value, a golden.
#
# By hand, because macOS has none of the tools that impose one, and in bash
# 3.2's terms: a whole-second `read -t` on the binary's output, and SECONDS.
# `probe_of <binary> <command>` writes `<command>` and `quit` down a pipe into
# the binary, as the plain pipeline did, and leaves what it printed in
# probe_out. The binary runs under `sh` as a job of its own process group --
# `set -m` in the reading subshell -- and `sh` prints the group's id, its own
# PID, before it starts anything, so that line comes first and the binary's
# own lines after it; the subshell prints the binary's exit status last, on a
# line of its own. A deadline that passes, or output that stops short of that
# last line, kills the whole group, the binary and anything it started, and is
# a GATE-FAILED naming the binary. To the second: SECONDS counts whole seconds.
probe_deadline=60
probe_of()
{
  local binary="$1" command="$2" tag="gate.sh probe $$" line started left ended=""
  probe_out=""
  started=$SECONDS
  exec 3< <(
    set -m
    sh -c 'echo "$1 pgid $$"; printf "%s\nquit\n" "$2" | "$3"' sh "$tag" "$command" "$binary" &
    status=0
    wait "$!" 2> /dev/null || status=$?
    printf '\n%s exit %s\n' "$tag" "$status"
  )
  # The group's id, refused unless it is one: `kill -- -1` is every process
  # this user owns.
  if IFS= read -r -t "$probe_deadline" line <&3 && [[ "$line" == "$tag pgid "* ]]; then
    line="${line#"$tag pgid "}"
    case "$line" in
      "" | *[!0-9]* | 0 | 1) ;;
      *) probe_pgid="$line" ;;
    esac
  fi
  while [[ -n "$probe_pgid" ]]; do
    left=$((probe_deadline - (SECONDS - started)))
    if ((left > 0)) && IFS= read -r -t "$left" line <&3; then
      case "$line" in
        "$tag exit "*)
          ended="${line#"$tag exit "}"
          break
          ;;
        *) probe_out="$probe_out$line"$'\n' ;;
      esac
    else
      break
    fi
  done
  if [[ -z "$ended" ]]; then
    [[ -z "$probe_pgid" ]] || kill -KILL -- "-$probe_pgid" 2> /dev/null || true
    probe_pgid=""
    # The subshell's own last line, once the group is dead; and the pipe closed.
    while IFS= read -r -t 2 line <&3; do :; done
    exec 3<&-
    if ((SECONDS - started >= probe_deadline)); then
      fail "[$binary] did not end '$command' within the gate's $probe_deadline s deadline, and was killed with every process it started (S400)"
    fi
    fail "[$binary] stopped printing after $((SECONDS - started)) s of '$command' and its $probe_deadline s deadline without saying how it ended, and was killed with every process it started (S400)"
  fi
  probe_pgid=""
  exec 3<&-
}

line_re='^[0-9]+ nodes [0-9]+ nps$'
bench_of()
{
  probe_of "$1" bench
  bench_total="$(printf '%s' "$probe_out" | grep -E "$line_re" | tail -1 | cut -d' ' -f1 || true)"
}

bench_of build/src/chesso
total="$bench_total"
[[ -n "$total" ]] || fail "bench printed no '<nodes> nodes <nps> nps' line"

# WHAT THE TREE UNDER TEST IS. In message mode it is the staged tree, so an
# unstaged edit would make the bench above measure something the commit will
# not contain. Refused rather than warned about: a signature taken from the
# wrong tree is worse than no signature.
if [[ -n "$message_file" ]]; then
  git diff --quiet || fail "working tree has unstaged changes; the bench above would not be the committed tree"
  touched="$(git diff --cached --name-only -- src/)"
  message="$(cat "$message_file")"
else
  touched="$(git diff-tree --no-commit-id --name-only -r "$ref" -- src/)"
  message="$(git log -1 --format=%B "$ref")"
fi

# DEC-220'S RESULT BLOCK, checked here -- immediately after the message is
# read and before the `Bench:` line it sits above -- rather than ahead of the
# suite. The order of everything else is left exactly as it was and the whole
# of S233's diff to this script is this block; the price is that a typo in a
# block is reported after the build rather than before it.
sprt_lines="$(printf '%s\n' "$message" | grep -cE '^SPRT \|' || true)"

if ((sprt_lines != 0)); then
  # One of each of the six, in any order. The order is DEC-220's prose and
  # nothing downstream reads it -- `tools/ledger.py` parses by line name. Two
  # `SPRT |` lines are a different matter: "the block's shas" would stop
  # meaning one thing, so a repeat of any line is refused.
  for name in SPRT Elo LLR Games Wall Log; do
    case "$name" in
      SPRT)
        shape='^SPRT \| cand [0-9a-f]{7,40}(\+[0-9a-f]{7,40})? vs ref [0-9a-f]{7,40}, [^,]+, Hash=[0-9]+, [^,]+, \{-?[0-9]+(\.[0-9]+)?, -?[0-9]+(\.[0-9]+)?\} nElo$' ;;
      Elo)
        shape='^Elo \| [-+]?[0-9]+(\.[0-9]+)? \+/- [0-9]+(\.[0-9]+)?, nElo [-+]?[0-9]+(\.[0-9]+)? \+/- [0-9]+(\.[0-9]+)?$' ;;
      LLR)
        shape='^LLR \| [-+]?[0-9]+(\.[0-9]+)? \([-+]?[0-9]+(\.[0-9]+)?, [-+]?[0-9]+(\.[0-9]+)?\) -> (H1|H0|none)$' ;;
      Games)
        shape='^Games \| N: [0-9]+ W: [0-9]+ L: [0-9]+ D: [0-9]+, Ptnml \[[0-9]+, [0-9]+, [0-9]+, [0-9]+, [0-9]+\]$' ;;
      Wall)
        shape='^Wall \| [0-9]+ h [0-9]+ m, [0-9]+(\.[0-9]+)? games/h, forfeits [0-9]+$' ;;
      Log)
        shape='^Log \| adocs/data/[A-Za-z0-9._/-]+$' ;;
    esac

    present="$(printf '%s\n' "$message" | grep -cE "^$name \|" || true)"
    ((present != 0)) \
      || fail "the message carries an 'SPRT |' line, so DEC-220's block is owed, and its '$name |' line is missing"
    ((present == 1)) \
      || fail "the message carries $present '$name |' lines; DEC-220's block has exactly one of each"

    shaped="$(printf '%s\n' "$message" | grep -cE "$shape" || true)"
    ((shaped == 1)) \
      || fail "the '$name |' line is not in DEC-220's shape: [$(printf '%s\n' "$message" | grep -E "^$name \|" | head -1)]"
  done

  # The block against its own evidence. Without this the six lines are only a
  # claim; with it a verdict in `git log` is pinned to the log that produced
  # it, which is what DEC-020 made attribution depend on.
  sprt_line="$(printf '%s\n' "$message" | grep -E '^SPRT \|' | head -1)"
  cand_sha="$(printf '%s\n' "$sprt_line" | sed -E 's/^SPRT \| cand ([0-9a-f+]+) vs ref ([0-9a-f]+),.*/\1/')"
  ref_sha="$(printf '%s\n' "$sprt_line" | sed -E 's/^SPRT \| cand ([0-9a-f+]+) vs ref ([0-9a-f]+),.*/\2/')"
  log_path="$(printf '%s\n' "$message" | grep -E '^Log \|' | head -1 | sed -E 's/^Log \| //')"

  # THE LOG'S PATH AS GIT SPELLS IT, S400 (its (e)). The shape above admits
  # `adocs/data/./x.log` and `adocs/data//x.log`; message mode's `[[ -f ]]` and
  # `git ls-files` read either as the tracked `adocs/data/x.log`, and ref mode's
  # `<ref>:<path>` lookup finds no such entry, so one message was green under
  # `--message` and red by ref on the commit it made, and a `..` component
  # reached another file in one mode only. Refused in both: a `.` or `..`
  # component, or an empty one, inside the path. One at its end -- `x.log/`,
  # `x.log/.`, `x/..` -- names no file in either mode and is refused there by
  # each mode's own question below. Every `Log |` line in `git log` at S400's
  # parent, 48 of them over 47 paths, is spelt as git names the file.
  re_log_unspelt='/[.][.]?/|//'
  ! [[ "$log_path" =~ $re_log_unspelt ]] \
    || fail "the 'Log |' line names [$log_path], which is not the path git names a file by: no '.' or '..' component, no empty one; write it as 'git ls-files adocs/data' prints it"

  # A LOG GIT HOLDS AS A LINK, S405 (S400's fast check). A tracked symbolic
  # link answered both modes' questions below and was read two ways: under
  # --message `[[ -f ]]` and the read follow it to the file it names, and by
  # ref `<ref>:<path>` is the link's own blob, the path it points at -- so a
  # link to a log, inside the tree or outside it, passed --message, and the
  # commit it made was refused by ref as no run log. Refused in both modes,
  # before either reads it, from the entry at exactly that path: the index's
  # under --message, <ref>'s tree by ref. A log is evidence the commit carries,
  # and a link carries only a path. No `Log |` line in `git log` at S405's
  # parent, 48 of them, names a link, and no tracked path is one. A directory
  # the line names is its own entry by ref and its files' under --message, so
  # the path must be the entry's: each mode's question below refuses it.
  if [[ -n "$message_file" ]]; then
    log_entry="$(git ls-files -s -- "$log_path")"
  else
    log_entry="$(git ls-tree "$ref" -- "$log_path")"
  fi
  [[ "${log_entry%% *}" != 120000 || "${log_entry#*$'\t'}" != "$log_path" ]] \
    || fail "the 'Log |' line names [$log_path], which $src_holder holds as a symbolic link, not a file; commit the log itself at that path"

  # THE LOG AS THE TREE UNDER TEST HOLDS IT, S350. In message mode that is the
  # working tree's file, which the unstaged refusal above makes the staged one,
  # and it is read exactly as before S350. By ref it is <ref>'s blob, read out
  # of the commit. Until S350 ref mode read the working tree and the index here
  # as well, so `tools/gate.sh <old ref>` judged a log edited, moved or trimmed
  # after it, and on HEAD judged an unstaged edit (S362's fast check). The
  # refusal before the suite now makes the two one file in all but what git's
  # index flags hide -- a skip-worktree log missing from a sparse checkout, an
  # assume-unchanged edit -- and the log is evidence the commit carries, so by
  # ref it is read from the commit. `log_read <command> [args]` runs the
  # command over the log: the file its last argument in message mode, the blob
  # on its stdin by ref.
  if [[ -n "$message_file" ]]; then
    [[ -f "$log_path" ]] \
      || fail "the 'Log |' line names [$log_path], which is not a file in this repository"
    git ls-files --error-unmatch "$log_path" > /dev/null 2>&1 \
      || fail "the log [$log_path] is not tracked; a verdict's evidence is committed with it"
  else
    [[ "$(git cat-file -t "$ref:$log_path" 2> /dev/null || true)" == "blob" ]] \
      || fail "the log [$log_path] is not tracked in $ref's tree; a verdict's evidence is committed with it"
  fi
  log_read()
  {
    if [[ -n "$message_file" ]]; then
      "$@" "$log_path"
    else
      git cat-file blob "$ref:$log_path" | "$@"
    fi
  }

  # The log's last result: from its last `Results of` line to its end. fastchess
  # prints a result block at an interval through the run and the run's own at
  # its end, followed by the `completed -` line when the SPRT reached a bound,
  # so the last block is the run's result and every one above it is progress.
  results_n="$(log_read grep -n '^Results of ' | tail -n 1 | cut -d: -f1 || true)"
  [[ -n "$results_n" ]] \
    || fail "[$log_path] carries no 'Results of cand-<sha> vs ref-<sha>' line; it is not a fastchess run log"
  final="$(log_read sed -n "${results_n},\$p")"
  results_line="$(sed -n 1p <<< "$final")"

  # The `+` of a working-tree token is a literal here and a quantifier to
  # grep -E, which would read `1a2b3c4+` as one or more 4s.
  grep -qE "^Results of cand-${cand_sha//+/\\+} vs ref-$ref_sha( |\$)" <<< "$results_line" \
    || fail "the block says cand $cand_sha vs ref $ref_sha, the last result in [$log_path] is [$results_line]"

  # EVERY NUMBER OF THE BLOCK AGAINST THAT RESULT (S362,
  # 2026-12-01_tools_methods-F08). The shas alone pin which run a block is
  # about and not what it says about it; tools/ledger.py prints plan.md's
  # ledger from the block and never from the log, so a typed digit or a turned
  # sign would become a ledger row, a class mean and a price, in a history that
  # is not rewritten. Compared: the Elo and nElo with their errors, the LLR with
  # its bounds, the `{e0, e1}` bounds pair of the `SPRT |` line against the
  # `[e0, e1]` the log's `LLR:` line carries -- tools/ledger.py classes a row
  # fast or slow by it (parse_bounds) -- the verdict, N, W, L, D and the
  # pentanomial. Not compared: the control, hash and book of the `SPRT |` line,
  # and the `Wall |` line, whose time comes from `Total Time` and whose
  # forfeits from fastchess.sh's census, not from the result block
  # (DEV_MANUAL.md).
  #
  # Numbers are compared as numbers in one spelling -- no leading `+`, no
  # trailing zeros after the point, `-0` as `0` -- so `+5.75` and `5.750` are
  # the log's `5.75`. Each regex is held in a variable and written with bracket
  # expressions rather than backslashes: an unquoted variable on the right of
  # `=~` reaches the libc regex as written, in bash 3.2 as in bash 5, where a
  # backslash typed inside `[[ ]]` is read differently by different versions.
  same_number()
  {
    printf '%s\n' "$1" | sed -E 's/^[+]//; s/([.][0-9]*[1-9])0+$/\1/; s/[.]0*$//; s/^-0$/0/'
  }
  agree()
  {
    # agree <what> <block's value> <log's value>
    [[ "$(same_number "$2")" == "$(same_number "$3")" ]] \
      || fail "the block's $1 is [$2], the last result in [$log_path] says [$3]"
  }
  block_line()
  {
    printf '%s\n' "$message" | grep -E "^$1 [|]" | head -1
  }
  log_line()
  {
    grep -m 1 -E "^$1" <<< "$final" || true
  }
  number='([-+]?[0-9]+([.][0-9]+)?)'
  count='([0-9]+)'
  ptnml='[[]([0-9, ]+)[]]'
  re_block_elo="^Elo [|] $number [+]/- $number, nElo $number [+]/- $number\$"
  re_log_elo="^Elo: $number [+]/- $number, nElo: $number [+]/- $number"
  re_block_llr="^LLR [|] $number [(]$number, $number[)] -> (H1|H0|none)\$"
  re_log_llr="^LLR: $number [(][^)]*[)] [(]$number, $number[)] [[]$number, $number[]]"
  re_block_bounds="[{]$number, $number[}] nElo\$"
  re_log_verdict='completed - (H[01]) was accepted'
  re_block_games="^Games [|] N: $count W: $count L: $count D: $count, Ptnml $ptnml\$"
  re_log_games="^Games: $count, Wins: $count, Losses: $count, Draws: $count"
  re_log_ptnml="^Ptnml[(]0-2[)]: $ptnml"

  line="$(block_line Elo)"
  [[ "$line" =~ $re_block_elo ]] || fail "cannot read the block's [$line]"
  b_elo="${BASH_REMATCH[1]}" b_elo_err="${BASH_REMATCH[3]}"
  b_nelo="${BASH_REMATCH[5]}" b_nelo_err="${BASH_REMATCH[7]}"
  line="$(log_line 'Elo: ')"
  [[ "$line" =~ $re_log_elo ]] \
    || fail "the last result in [$log_path] carries no 'Elo: <x> +/- <y>, nElo: <x> +/- <y>' line"
  l_elo="${BASH_REMATCH[1]}" l_elo_err="${BASH_REMATCH[3]}"
  l_nelo="${BASH_REMATCH[5]}" l_nelo_err="${BASH_REMATCH[7]}"
  agree "Elo" "$b_elo" "$l_elo"
  agree "Elo error" "$b_elo_err" "$l_elo_err"
  agree "nElo" "$b_nelo" "$l_nelo"
  agree "nElo error" "$b_nelo_err" "$l_nelo_err"

  line="$(block_line LLR)"
  [[ "$line" =~ $re_block_llr ]] || fail "cannot read the block's [$line]"
  b_llr="${BASH_REMATCH[1]}" b_llr_lo="${BASH_REMATCH[3]}" b_llr_hi="${BASH_REMATCH[5]}"
  b_verdict="${BASH_REMATCH[7]}"
  line="$(log_line 'LLR: ')"
  [[ "$line" =~ $re_log_llr ]] \
    || fail "the last result in [$log_path] carries no 'LLR: <l> (<pct>) (<a>, <b>) [<e0>, <e1>]' line"
  l_llr="${BASH_REMATCH[1]}" l_llr_lo="${BASH_REMATCH[3]}" l_llr_hi="${BASH_REMATCH[5]}"
  l_elo0="${BASH_REMATCH[7]}" l_elo1="${BASH_REMATCH[9]}"
  agree "LLR" "$b_llr" "$l_llr"
  agree "LLR lower bound" "$b_llr_lo" "$l_llr_lo"
  agree "LLR upper bound" "$b_llr_hi" "$l_llr_hi"

  line="$(block_line SPRT)"
  [[ "$line" =~ $re_block_bounds ]] || fail "cannot read the bounds pair of the block's [$line]"
  b_elo0="${BASH_REMATCH[1]}" b_elo1="${BASH_REMATCH[3]}"
  agree "elo0" "$b_elo0" "$l_elo0"
  agree "elo1" "$b_elo1" "$l_elo1"

  # `SPRT ([e0, e1]) completed - H0 was accepted`, after the last result, is
  # the verdict; a run stopped short of a bound prints no such line, and its
  # block says `none`.
  l_verdict="none"
  line="$(grep -m 1 -E "$re_log_verdict" <<< "$final" || true)"
  if [[ "$line" =~ $re_log_verdict ]]; then
    l_verdict="${BASH_REMATCH[1]}"
  fi
  [[ "$b_verdict" == "$l_verdict" ]] \
    || fail "the block's verdict is [$b_verdict], the last result in [$log_path] says [$l_verdict]${line:+, [$line]}"

  line="$(block_line Games)"
  [[ "$line" =~ $re_block_games ]] || fail "cannot read the block's [$line]"
  b_n="${BASH_REMATCH[1]}" b_w="${BASH_REMATCH[2]}" b_l="${BASH_REMATCH[3]}" b_d="${BASH_REMATCH[4]}"
  b_ptnml="${BASH_REMATCH[5]}"
  line="$(log_line 'Games: ')"
  [[ "$line" =~ $re_log_games ]] \
    || fail "the last result in [$log_path] carries no 'Games: <n>, Wins: <w>, Losses: <l>, Draws: <d>' line"
  l_n="${BASH_REMATCH[1]}" l_w="${BASH_REMATCH[2]}" l_l="${BASH_REMATCH[3]}" l_d="${BASH_REMATCH[4]}"
  agree "N" "$b_n" "$l_n"
  agree "W" "$b_w" "$l_w"
  agree "L" "$b_l" "$l_l"
  agree "D" "$b_d" "$l_d"
  line="$(log_line 'Ptnml[(]0-2[)]: ')"
  [[ "$line" =~ $re_log_ptnml ]] \
    || fail "the last result in [$log_path] carries no 'Ptnml(0-2): [<5>]' line"
  l_ptnml="${BASH_REMATCH[1]}"
  [[ "${b_ptnml// /}" == "${l_ptnml// /}" ]] \
    || fail "the block's pentanomial is [$b_ptnml], the last result in [$log_path] says [$l_ptnml]"

  # A CANDIDATE PLAYED FROM THE WORKING TREE, S256. fastchess.sh names it
  # `cand-<HEAD>+<hex>`, the hex the start of the blob id of the diff it saved,
  # because HEAD alone is not what played. The diff is the other half of the
  # candidate, so it is owed in the tree under test -- the staged tree in
  # message mode, the commit's otherwise -- under adocs/data/, found by blob
  # id and not by name. Without it the token names a candidate nothing in the
  # repository can rebuild, which is the attribution DEC-020 exists to keep.
  diff_note=""
  if [[ "$cand_sha" == *+* ]]; then
    diff_hex="${cand_sha#*+}"
    if [[ -n "$message_file" ]]; then
      listing="$(git ls-files -s -- adocs/data)"
    else
      listing="$(git ls-tree -r "$ref" -- adocs/data)"
    fi
    # `<mode> <blob> <stage>\t<path>` from ls-files, `<mode> blob <blob>\t<path>`
    # from ls-tree: the blob is the second or the third word before the tab.
    diff_path=""
    while IFS=$'\t' read -r meta path; do
      [[ -n "$meta" ]] || continue
      read -r _ word2 word3 <<< "$meta"
      if [[ "$word2" == "$diff_hex"* || "$word3" == "$diff_hex"* ]]; then
        diff_path="$path"
        break
      fi
    done <<< "$listing"
    [[ -n "$diff_path" ]] \
      || fail "the block's candidate $cand_sha was played from a working tree, and no file under adocs/data/ in the tree under test has the blob id $diff_hex; commit the run's candidate.diff beside its log"
    diff_note=", diff $diff_path"
  fi

  echo "SPRT block checked: cand $cand_sha vs ref $ref_sha against $log_path$diff_note"
fi

bench_lines="$(printf '%s\n' "$message" | grep -cE '^Bench: [0-9]+$' || true)"
nfc_lines="$(printf '%s\n' "$message" | grep -cxF 'No functional change' || true)"

if [[ -z "$touched" ]]; then
  # Nothing under src/ moved, so neither line is owed. One may still be there
  # -- a documentation commit that states the unchanged signature is not wrong
  # -- and it is checked if it is.
  if ((bench_lines == 0 && nfc_lines == 0)); then
    completed=1
    echo "GATE-DONE $total (no src/ change, no signature owed)"
    exit 0
  fi
fi

((bench_lines + nfc_lines != 0)) \
  || fail "commit touches src/ but carries neither 'Bench: <n>' nor 'No functional change'"
((bench_lines + nfc_lines == 1)) \
  || fail "message carries $bench_lines 'Bench:' and $nfc_lines 'No functional change' lines; exactly one is allowed"

if ((bench_lines == 1)); then
  claimed="$(printf '%s\n' "$message" | grep -E '^Bench: [0-9]+$' | cut -d' ' -f2)"
  ((claimed == total)) \
    || fail "message says Bench: $claimed, the binary benches $total"

  completed=1
  echo "GATE-DONE $total"
  exit 0
fi

# `No functional change` is a claim about the parent, so the parent's total has
# to come from somewhere. By induction every `src/` commit from S189's onward
# carries a verified line, so the nearest ancestor `Bench:` is the parent's
# total; --build-parent is the escape hatch for an ancestry that predates the
# rule or was rewritten.
if [[ -n "$message_file" ]]; then
  parent="HEAD"
else
  parent="$ref^"
fi

if ((build_parent == 1)); then
  # Seven digits, as fastchess.sh names its cache: one directory a commit (S451).
  parent_sha="$(git rev-parse --short=7 "$parent")"
  parent_dir="$repo/.ref-builds/$parent_sha"
  parent_binary="$parent_dir/build/src/chesso"

  if [[ ! -x "$parent_binary" ]]; then
    echo "Building parent $parent_sha ..."
    git worktree add --detach "$parent_dir" "$parent_sha" > /dev/null
    cmake -S "$parent_dir" -B "$parent_dir/build" -DCMAKE_BUILD_TYPE=Release > /dev/null
    cmake --build "$parent_dir/build" --target chesso -j8 > /dev/null
  else
    # A CACHED PARENT IS IDENTIFIED BEFORE IT IS BENCHED, S350
    # (2026-12-01_adversarial-F04; fastchess.sh closed the same reuse,
    # 2026-09-10_adversarial-F06, and this script did not). .ref-builds/<sha>
    # is fastchess.sh's cache as well as this one's, and the binary there can be
    # a build of another commit, of a dirty worktree, or the tune build, which
    # fastchess.sh makes of a reference whose candidate is one. Until S350 any
    # executable there was benched as the parent. The engine says what it is,
    # `id name Chesso <sha>[-dirty] <arch>[ tune]`, stamped on every build
    # (cmake/build_info.cmake, S212), and it is reused only when that sha is the
    # parent's, the build clean and not the tune one. Anything else, a build from
    # before S212 answering the bare name among it, is refused rather than
    # rebuilt: rebuilding means removing a worktree fastchess.sh may be playing
    # from. A binary built just above, from a fresh detached worktree, is the
    # parent by construction and is not asked.
    probe_of "$parent_binary" uci
    parent_id="$(printf '%s' "$probe_out" | sed -n 's/^id name //p' | head -n 1 || true)"
    re_parent_id='^Chesso ([0-9a-f]+) [^ ]+$'
    id_commit=""
    if [[ "$parent_id" =~ $re_parent_id ]]; then
      id_commit="$(git rev-parse --verify -q "${BASH_REMATCH[1]}^{commit}" || true)"
    fi
    [[ -n "$id_commit" && "$id_commit" == "$(git rev-parse --verify "$parent^{commit}")" ]] \
      || fail "the cached parent binary [$parent_binary] answers 'id name $parent_id', not 'Chesso $parent_sha <arch>', the clean shipping build of $parent_sha; remove it with 'git worktree remove --force .ref-builds/$parent_sha' and re-run, and the gate builds the parent itself"
  fi

  bench_of "$parent_binary"
  parent_total="$bench_total"
  [[ -n "$parent_total" ]] \
    || fail "parent $parent_sha printed no signature line; it predates bench"
else
  # The first `Bench:` at or below the parent. `-n 100` is the same window
  # Stockfish's CI takes its reference from.
  #
  # `|| true` for the reason the bench pipeline above has it: with no match
  # `grep` exits 1, `pipefail` fails the assignment and errexit kills the
  # script before the check written for this exact case -- an ancestry that
  # predates the rule, which is the situation `--build-parent` exists for, so
  # the one path that most needs its message was the one that lost it. Found by
  # the S189 fast check; case 10 of tests/test_gate_script.sh covers it.
  parent_total="$(git log --format=%B -n 100 "$parent" \
    | grep -E '^Bench: [0-9]+$' | head -1 | cut -d' ' -f2 || true)"
  [[ -n "$parent_total" ]] \
    || fail "'No functional change' but no ancestor carries a 'Bench:' line in the last 100 commits; re-run with --build-parent"
fi

((parent_total == total)) \
  || fail "'No functional change' but the binary benches $total against the parent's $parent_total"

completed=1
echo "GATE-DONE $total (no functional change)"
