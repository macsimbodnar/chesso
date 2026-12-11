#!/usr/bin/env bash
# S403 (11): the fast suite three times on the MacBook, in this checkout's
# build/ and build-tune/, as the TESTS rule runs it (`ctest --test-dir <dir>
# -L fast --output-on-failure`, serial):
#
#   1. own      TMPDIR as the Mac sets it, recorded first
#   2. doubled  TMPDIR the same directory spelled with a doubled slash
#   3. gitvars  GIT_DIR, GIT_WORK_TREE and GIT_INDEX_FILE set on the two ctest
#               commands alone, never exported here, at a scratch repository
#               made for it, whose refs, commit count, worktree list, status
#               and index are read before and after
#
#   /bin/bash adocs/data/S403_suite.sh <outdir> [own|doubled|gitvars ...]
#
# Before the runs: both directories built (`cmake --build <dir> -j8`, no
# change expected), `./clang-format.sh --check` once, and this checkout's
# HEAD, status, refs and worktrees, read again at the end. After the first
# run, `__pycache__` searched under tools/, tests/ and adocs/data/. <outdir>
# is a scratch directory outside the checkout; each ctest's whole output goes
# to <outdir>/<run>_<dir>.log and only its summary is printed here. The last
# line is S403-SUITE-DONE or S403-SUITE-FAILED.
set -uo pipefail

marked=0
trap 'if ((marked == 0)); then echo "S403-SUITE-FAILED: exited before reporting"; fi' EXIT

repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
out="${1:?outdir}"
shift
mkdir -p "$out" || exit 1
out="$(cd "$out" && pwd -P)"
cd "$repo" || exit 1
unset $(git rev-parse --local-env-vars)
export TIMEFORMAT=%R
want=("$@")
((${#want[@]})) || want=(own doubled gitvars)

own_tmpdir="$TMPDIR"
# The same directory with one separator doubled: the one after the
# directory's first component, so the path reached through /var's link is
# kept as the Mac spells it.
doubled_tmpdir="$(echo "$own_tmpdir" | sed 's#^/\([^/]*\)/#/\1//#')"

main_state()
{
  echo "   HEAD $(git -C "$repo" log -1 --format=%H)"
  echo "   status [$(git -C "$repo" status --short | tr '\n' '|')]"
  echo "   refs sha256 $(git -C "$repo" for-each-ref | shasum -a 256 | cut -c 1-16), $(git -C "$repo" for-each-ref | wc -l | tr -d ' ') refs"
  echo "   worktrees [$(git -C "$repo" worktree list --porcelain | grep '^worktree' | tr '\n' '|')]"
}

scratch_state()
{
  local s="$1"
  echo "   refs [$(git -C "$s" for-each-ref --format='%(refname) %(objectname:short)' | tr '\n' '|')]"
  echo "   commits $(git -C "$s" rev-list --all --count), HEAD $(git -C "$s" rev-parse --short HEAD)"
  echo "   worktrees [$(git -C "$s" worktree list --porcelain | grep -E '^(worktree|HEAD|branch)' | tr '\n' '|')]"
  echo "   status [$(git -C "$s" status --porcelain=v1 --untracked-files=all | tr '\n' '|')]"
  echo "   index sha256 $(shasum -a 256 "$s/.git/index" | cut -c 1-16), objects [$(git -C "$s" count-objects | tr '\n' ' ')]"
  echo "   config sha256 $(shasum -a 256 "$s/.git/config" | cut -c 1-16), files under .git $(find "$s/.git" -type f | wc -l | tr -d ' ')"
}

summary()
{
  # summary <log>: ctest's tally, its failures and its total time
  grep -E 'tests passed|tests failed|Total Test time' "$1" | sed 's/^/   /'
  sed -n '/The following tests FAILED/,$p' "$1" | grep -vE '^Errors while running' | sed 's/^/   /'
  grep -E 'Not Run|\*\*\*Timeout|\*\*\*Failed|\*\*\*Exception|Skipped|Disabled' "$1" | sed 's/^/   . /' | head -n 40
}

suite()
{
  # suite <run> <env assignment ...>: both directories' fast labels, serial
  local run="$1" dir status secs
  shift
  for dir in build build-tune; do
    echo "-- $run, $dir: $* ctest --test-dir $dir -L fast --output-on-failure"
    echo "   before: load $(sysctl -n vm.loadavg), $(pmset -g batt | sed -n 2p | tr -s '\t' ' ' | sed 's/^ *//')"
    { time env "$@" ctest --test-dir "$dir" -L fast --output-on-failure > "$out/${run}_$dir.log" 2>&1 ; } 2> "$out/${run}_$dir.time"
    status=$?
    secs="$(tail -n 1 "$out/${run}_$dir.time")"
    echo "   exit $status, wall $secs s, log $(wc -l < "$out/${run}_$dir.log" | tr -d ' ') lines, sha256 $(shasum -a 256 "$out/${run}_$dir.log" | cut -c 1-16)"
    summary "$out/${run}_$dir.log"
    # the passing tests' names and verdicts, one line each, for the comparison
    grep -E '^ *[0-9]+/[0-9]+ Test +#[0-9]+: ' "$out/${run}_$dir.log" \
      | sed -E 's/^ *[0-9]+\/[0-9]+ Test +#[0-9]+: ([^ ]+) [. ]*([A-Za-z*]+[A-Za-z ]*[A-Za-z]).*/\1 \2/' \
      | sort > "$out/${run}_$dir.verdicts"
    echo "   verdicts: $(wc -l < "$out/${run}_$dir.verdicts" | tr -d ' ') tests, $(grep -c ' Passed$' "$out/${run}_$dir.verdicts") Passed"
    echo "   case 30 (test_fastchess_script): $(grep -c 'BARE_FEN=1: the args= are not -I' "$out/${run}_$dir.log") lines naming it, test_fastchess_script $(grep '^test_fastchess_script ' "$out/${run}_$dir.verdicts" | cut -d' ' -f2-)"
  done
}

echo "# $(date '+%Y-%m-%d %H:%M:%S %Z'), tree $(git rev-parse --short=12 HEAD), runs: ${want[*]}"
echo "# TMPDIR=[$own_tmpdir]; physical [$(cd "$own_tmpdir" && pwd -P)]; doubled form [$doubled_tmpdir], physical [$(cd "$doubled_tmpdir" && pwd -P)]"
echo "== this checkout before"
main_state
for dir in build build-tune; do
  { time cmake --build "$dir" -j8 > "$out/prebuild_$dir.log" 2>&1 ; } 2> "$out/prebuild_$dir.time"
  echo "== cmake --build $dir -j8: exit $?, $(tail -n 1 "$out/prebuild_$dir.time") s, last line [$(tail -n 1 "$out/prebuild_$dir.log")]"
done
{ time ./clang-format.sh --check > "$out/format.log" 2>&1 ; } 2> "$out/format.time"
echo "== ./clang-format.sh --check: exit $?, $(tail -n 1 "$out/format.time") s, [$(tail -n 3 "$out/format.log" | tr '\n' '|')]"
echo "== __pycache__ under tools/, tests/, adocs/data/ before: [$(find tools tests adocs/data -name __pycache__ | tr '\n' ' ')]"

for run in "${want[@]}"; do
  case "$run" in
    own)
      echo
      echo "== run own: TMPDIR=[$own_tmpdir]"
      suite own "TMPDIR=$own_tmpdir"
      echo "== __pycache__ under tools/, tests/, adocs/data/ after run own: [$(find tools tests adocs/data -name __pycache__ | tr '\n' ' ')]"
      ;;
    doubled)
      echo
      echo "== run doubled: TMPDIR=[$doubled_tmpdir]"
      suite doubled "TMPDIR=$doubled_tmpdir"
      ;;
    gitvars)
      scr="$out/scratch_repo"
      rm -rf "$scr" "$scr.wt"
      git init -q "$scr"
      git -C "$scr" config user.email s403@example.invalid
      git -C "$scr" config user.name s403
      git -C "$scr" config commit.gpgsign false
      echo one > "$scr/one.txt"
      git -C "$scr" add one.txt
      git -C "$scr" commit -q -m one
      git -C "$scr" branch side
      git -C "$scr" tag t1
      echo two > "$scr/two.txt"
      git -C "$scr" add two.txt
      git -C "$scr" commit -q -m two
      git -C "$scr" worktree add -q "$scr.wt" side
      echo
      echo "== run gitvars: GIT_DIR=$scr/.git GIT_WORK_TREE=$scr GIT_INDEX_FILE=$scr/.git/index on each ctest alone"
      echo "   exported in this shell: [$(env | grep -E '^GIT_(DIR|WORK_TREE|INDEX_FILE)=' | tr '\n' '|')]"
      echo "-- the scratch repository before"
      scratch_state "$scr" | tee "$out/scratch_before.txt"
      suite gitvars "GIT_DIR=$scr/.git" "GIT_WORK_TREE=$scr" "GIT_INDEX_FILE=$scr/.git/index"
      echo "-- the scratch repository after"
      scratch_state "$scr" | tee "$out/scratch_after.txt"
      if cmp -s "$out/scratch_before.txt" "$out/scratch_after.txt"; then
        echo "   unchanged"
      else
        echo "   CHANGED:"
        diff "$out/scratch_before.txt" "$out/scratch_after.txt" | sed 's/^/   /'
      fi
      ;;
  esac
done

echo
echo "== the runs' verdicts compared, per directory"
for dir in build build-tune; do
  first=""
  for run in "${want[@]}"; do
    [[ -f "$out/${run}_$dir.verdicts" ]] || continue
    if [[ -z "$first" ]]; then
      first="$run"
    elif cmp -s "$out/${first}_$dir.verdicts" "$out/${run}_$dir.verdicts"; then
      echo "   $dir: $run's verdicts are $first's"
    else
      echo "   $dir: $run's verdicts differ from $first's:"
      diff "$out/${first}_$dir.verdicts" "$out/${run}_$dir.verdicts" | sed 's/^/   /'
    fi
  done
done
echo "== this checkout after"
main_state
echo "# $(date '+%Y-%m-%d %H:%M:%S %Z'), load $(sysctl -n vm.loadavg)"
marked=1
echo "S403-SUITE-DONE"
