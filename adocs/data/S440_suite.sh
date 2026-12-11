#!/usr/bin/env bash
# S440, accept (10): the TESTS gate on the MacBook, in the order the step names.
#
#   /bin/bash adocs/data/S440_suite.sh <outdir>
#
# cmake --build build -j8 && ctest --test-dir build -L fast --output-on-failure;
# the same for build-tune; CLANG_FORMAT_MAJOR=22 ./clang-format.sh --check
# (DEC-440); and S403's accept 5, /bin/bash tests/test_gate_script.sh
# tools/gate.sh tree, in the foreground's signal state: started through a
# python3 that sets SIGINT and SIGHUP to their defaults and then execs bash,
# because a run of this script started by `&` from a non-interactive shell (as
# its first one was) inherits SIGINT ignored, which bash cannot undo, and case
# 64 then cannot interrupt the gate (S403's (7d) reads the same). Each
# command's whole output goes to <outdir>/<label>.out; on stdout the load
# average and battery (`pmset -g batt | head -2`) before each, its exit and wall
# seconds, and for the two suites ctest's summary, every entry not passed, its
# five slowest entries, and the times of test_ledger and the four
# test_fastchess entries. The last line is S440-SUITE-DONE or S440-SUITE-FAILED.
set -uo pipefail

marked=0
trap 'if ((marked == 0)); then echo "S440-SUITE-FAILED: exited before reporting"; fi' EXIT

repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
out="${1:?outdir}"
mkdir -p "$out" || exit 1
out="$(cd "$out" && pwd -P)"
cd "$repo" || exit 1
export TIMEFORMAT=%R
echo "# $(date '+%Y-%m-%d %H:%M:%S %Z'), HEAD $(git rev-parse --short=12 HEAD), TMPDIR [${TMPDIR:-}]"
echo "# git status --short: [$(git status --short | tr '\n' '|')]"
echo "# $(/bin/bash --version | head -1); $(python3 --version 2>&1); $(ctest --version | head -1); $(clang-format-22 --version 2> /dev/null)"
echo "# git commit.gpgsign [$(git config --global commit.gpgsign)]"
load() { echo "# load $(sysctl -n vm.loadavg), $(pmset -g batt | head -2 | tr -s '\t\n' '  ')"; }
echo "# this script's SIGINT and SIGHUP as python3 reads them: $(python3 -I -c 'import signal; print(signal.getsignal(signal.SIGINT), signal.getsignal(signal.SIGHUP))')"

run()
{
  local label="$1"
  shift
  load
  { time /bin/bash -c "$*" > "$out/$label.out" 2>&1; } 2> "$out/$label.time"
  local status=$?
  echo "== $label: exit $status, $(tail -n 1 "$out/$label.time") s: $*"
  if [[ "$label" == suite_* ]]; then
    grep -E '% tests passed|^Total Test time' "$out/$label.out" | sed 's/^/   /'
    grep -E 'Test +#[0-9]+: .*(\*\*\*|Not Run|Skipped)' "$out/$label.out" | sed 's/^ */   ! /'
    grep -E 'Test +#[0-9]+: .* sec$' "$out/$label.out" | awk '{ print $(NF-1), $4 }' | sort -rn | head -n 5 \
      | sed 's/^/   slowest: /'
    grep -E 'Test +#[0-9]+: (test_ledger|test_fastchess_[a-z]+) ' "$out/$label.out" | awk '{ print "   time: " $4, $(NF-1) }'
  else
    tail -n 3 "$out/$label.out" | cut -c 1-200 | sed 's/^/   /'
  fi
}

run suite_build "cmake --build build -j8 && ctest --test-dir build -L fast --output-on-failure"
run suite_build-tune "cmake --build build-tune -j8 && ctest --test-dir build-tune -L fast --output-on-failure"
run format "CLANG_FORMAT_MAJOR=22 ./clang-format.sh --check"
run tree "python3 -I -c 'import os, signal, sys; signal.signal(signal.SIGINT, signal.SIG_DFL); signal.signal(signal.SIGHUP, signal.SIG_DFL); os.execv(sys.argv[1], sys.argv[1:])' /bin/bash tests/test_gate_script.sh tools/gate.sh tree"
load
marked=1
echo "S440-SUITE-DONE"
