#!/usr/bin/env bash
# S403: the gate test's `probe` part run N times in a row on the MacBook with
# /bin/bash, after its ctest entry test_gate_probe failed once in the first
# fast-suite run (S403_suite.txt, run own, build-tune: case 60's `uci` row, the
# cached parent's stub never recorded itself before the sandbox's 3 s
# deadline). Reads how often that happens.
#
#   /bin/bash adocs/data/S403_probe_repeat.sh <outdir> [N, default 10]
#
# Per run: exit, wall seconds, load before, and every FAIL line. The last line
# is S403-REPEAT-DONE or S403-REPEAT-FAILED.
set -uo pipefail

marked=0
trap 'if ((marked == 0)); then echo "S403-REPEAT-FAILED: exited before reporting"; fi' EXIT

repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
out="${1:?outdir}"
n="${2:-10}"
mkdir -p "$out" || exit 1
cd "$repo" || exit 1
export TIMEFORMAT=%R
echo "# $(date '+%Y-%m-%d %H:%M:%S %Z'), tree $(git rev-parse --short=12 HEAD), $n runs of the probe part"
red=0
i=1
while ((i <= n)); do
  before="$(sysctl -n vm.loadavg)"
  { time /bin/bash tests/test_gate_script.sh tools/gate.sh probe > "$out/probe_$i.out" 2>&1 ; } 2> "$out/probe_$i.time"
  status=$?
  ((status == 0)) || red=$((red + 1))
  echo "run $i: exit $status, $(tail -n 1 "$out/probe_$i.time") s, load before $before"
  grep '^FAIL' "$out/probe_$i.out" | cut -c 1-300 | sed 's/^/   ! /'
  i=$((i + 1))
done
echo "# $red of $n red; $(pmset -g batt | sed -n 2p | tr -s '\t' ' ')"
marked=1
echo "S403-REPEAT-DONE"
