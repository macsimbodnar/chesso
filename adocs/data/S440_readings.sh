#!/usr/bin/env bash
# S440: the MacBook's red fast tests (S403's R1 to R8), read before and after
# their fixes, each by the test that fails, as ctest runs it from build/.
#
#   /bin/bash adocs/data/S440_readings.sh <outdir> [build-dir] [entry ...]
#
# <outdir> is a scratch directory outside the checkout; each entry's whole
# ctest output goes to <outdir>/<entry>.out. [build-dir] defaults to build.
# With no entry, every entry S403 read red is run, in R1 to R8's order, and
# then the fastchess script test directly, whose FAIL line ctest cannot show
# while the entry times out (R3 under R4). On stdout: the versions, the load
# average and battery line, then per entry ctest's verdict line, its wall
# seconds as ctest prints them, and every FAIL, Traceback, Error or `command
# not found` line of its output (the first 20). The last line is
# S440-READINGS-DONE or S440-READINGS-FAILED.
set -uo pipefail

marked=0
trap 'if ((marked == 0)); then echo "S440-READINGS-FAILED: exited before reporting"; fi' EXIT

repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
out="${1:?outdir}"
build="${2:-build}"
shift
[[ $# -gt 0 ]] && shift
mkdir -p "$out" || exit 1
cd "$repo" || exit 1
export TIMEFORMAT=%R

if [[ $# -gt 0 ]]; then
  entries=("$@")
else
  entries=(test_gate_strays test_gate_names test_gate_names2 test_gate_names3 test_gate_names4
    test_fastchess_script test_tuner_box test_s358_archive_table test_s152_void_anchor test_s380_causes
    direct_fastchess)
fi

echo "# $(date '+%Y-%m-%d %H:%M:%S %Z'), HEAD $(git rev-parse --short=12 HEAD), $build"
echo "# $(/bin/bash --version | head -1); $(python3 --version 2>&1); $(ctest --version | head -1)"
echo "# git status --short: [$(git status --short | tr '\n' '|')]"
echo "# load $(sysctl -n vm.loadavg), $(pmset -g batt | sed -n 2p | tr -s '\t' ' ')"
for entry in "${entries[@]}"; do
  if [[ "$entry" == direct_fastchess ]]; then
    { time /bin/bash tests/test_fastchess_script.sh "$repo/fastchess.sh" > "$out/$entry.out" 2>&1; } 2> "$out/$entry.time"
    status=$?
    echo "== $entry: exit $status, $(tail -n 1 "$out/$entry.time") s"
  else
    ctest --test-dir "$build" -R "^${entry}\$" --output-on-failure > "$out/$entry.out" 2>&1
    status=$?
    echo "== $entry: exit $status"
    grep -E "Test +#[0-9]+: $entry " "$out/$entry.out" | sed 's/^/   /'
  fi
  grep -E '^FAIL|FAIL:|Traceback|Error|command not found|out of memory|extra characters' "$out/$entry.out" \
    | head -n 20 | cut -c 1-240 | sed 's/^/   ! /'
done
marked=1
echo "S440-READINGS-DONE"
