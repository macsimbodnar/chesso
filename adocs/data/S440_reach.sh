#!/usr/bin/env bash
# S440, the fast check's finding 1: the precondition on case 1's run in a part
# that makes it with `reach` and does not run case 1.
#
#   /bin/bash adocs/data/S440_reach.sh <outdir> before|after|green <part>...
#
# before, after  in a throwaway clone of this checkout's HEAD, this checkout's
#                tests/CMakeLists.txt and tests/test_fastchess_script.sh copied
#                in -- the test `after` as it is,
#                `before` less the precondition's block -- with one line planted
#                in `reach`: the reached sandbox's stub fastchess removed, so
#                that run stops before the invocation. Each named part run
#                there by /bin/bash: exit, seconds, every FAIL line.
# green          each named part (or `all`) run on this checkout by /bin/bash.
# The last line is S440-REACH-DONE or S440-REACH-FAILED.
set -uo pipefail

marked=0
trap 'if ((marked == 0)); then echo "S440-REACH-FAILED: exited before reporting"; fi' EXIT

repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
out="${1:?outdir}"
stage="${2:?before, after or green}"
shift 2
mkdir -p "$out" || exit 1
out="$(cd "$out" && pwd -P)"
unset $(git rev-parse --local-env-vars)
export TIMEFORMAT=%R
cd "$repo" || exit 1
echo "# $(date '+%Y-%m-%d %H:%M:%S %Z'), HEAD $(git rev-parse --short=12 HEAD), test file $(git hash-object tests/test_fastchess_script.sh), $stage"
echo "# load $(sysctl -n vm.loadavg), $(pmset -g batt | head -2 | tr -s '\t\n' '  ')"

run()
{
  local label="$1" test="$2" script="$3" part="$4"
  { time /bin/bash "$test" "$script" "$part" > "$out/$label.out" 2>&1; } 2> "$out/$label.time"
  local status=$?
  echo "== $label: exit $status, $(tail -n 1 "$out/$label.time") s, $(grep -c '^FAIL' "$out/$label.out") FAIL lines"
  grep '^FAIL' "$out/$label.out" | cut -c 1-160 | sed 's/^/   ! /'
}

case "$stage" in
  before | after)
    clone="$out/clone_$stage"
    rm -rf "$clone"
    git clone -q "$repo" "$clone" || exit 1
    cp tests/CMakeLists.txt "$clone/tests/CMakeLists.txt" || exit 1
    test="$clone/tests/test_fastchess_script.sh"
    if [[ "$stage" == after ]]; then
      cp tests/test_fastchess_script.sh "$out/test_$stage.sh"
    else
      awk '/^  # Case 1.s evidence, as a precondition/ { skip = 1 }
           skip && /^  fi$/ { skip = 0; next }
           !skip' tests/test_fastchess_script.sh > "$out/test_$stage.sh"
    fi
    awk '{ print } /^  reached_dir="\$\(make_sandbox "\$script_under_test"\)"$/ { print "  rm -f \"$reached_dir/stub/fastchess\"" }' \
      "$out/test_$stage.sh" > "$test"
    echo "   the clone's test differs from this checkout's by: [$(diff tests/test_fastchess_script.sh "$test" | grep '^[<>]' | tr '\n' ' ' | cut -c 1-300)]"
    for part in "$@"; do
      run "${stage}_$part" "$test" "$clone/fastchess.sh" "$part"
    done
    ;;
  green)
    for part in "$@"; do
      run "green_$part" tests/test_fastchess_script.sh "$repo/fastchess.sh" "$part"
    done
    ;;
  *)
    echo "no stage [$stage]"
    exit 1
    ;;
esac
marked=1
echo "S440-REACH-DONE"
