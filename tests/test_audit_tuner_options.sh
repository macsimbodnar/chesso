#!/usr/bin/env bash
#
# Regression test for adocs/audit/2026-12-01_tools_methods.md, finding F09.
# Written by the audit, NOT registered in tests/CMakeLists.txt: it is red at
# bbe2cec and the audit fixes nothing. Run it by hand against a built tuner:
#
#   bash tests/test_audit_tuner_options.sh build/tools/tuner
#
# F09. THE TUNER READS ITS NUMBERS WITH atof AND atoi AND CHECKS TWO OF THEM.
# `--lr` is refused when it does not read as a positive number. `--lambda`'s
# own comment says the same hazard is refused there -- "atof answers 0.0 for a
# value it cannot read -- which is the pure game outcome and would look like a
# run that worked" -- and the check under it accepts 0.0, so `--lambda O.5`
# fits at lambda 0 and exits 0. `--report 0`, or anything atoi reads as 0,
# divides by zero. `--epochs` and `--validation` read a typo as 0 and emit the
# constants the run started from.
#
#   0. precondition: the same corpus with every number readable -> exit 0
#   1. --lambda O.5        -> refused, no table written
#   2. --report 0          -> refused with a message, not killed by a signal
#   3. --epochs x200       -> refused, no table written
#   4. --validation O.2    -> refused, no table written
#
# The corpus is tests/test_tuner_box.sh's shape, eight rows; `--only material`
# because a bare `--only all` is refused since S126 without `--hold-levels`.

set -uo pipefail

tuner="${1:-}"
[[ -n "$tuner" && -x "$tuner" ]] || { echo "FAIL: no tuner binary given, or '$tuner' is not executable" >&2; exit 1; }

failures=0
fail()
{
  echo "FAIL: $*" >&2
  failures=$((failures + 1))
}

work="$(mktemp -d "${TMPDIR:-/tmp}/chesso-audit-tuner.XXXXXX")"
trap 'rm -rf -- "$work"' EXIT

while read -r group placement move; do
  label=0
  [[ "$group" == B ]] && label=1
  printf '%s w - - 0 %s\t%s\t0\t3\n' "$placement" "$move" "$label"
done > "$work/corpus.tsv" << 'ROWS'
A 8/8/8/8/5b2/8/2kP3R/7K 1
B 4kr2/8/8/4KQ2/8/8/8/8 2
A 1K1k4/8/8/8/R7/8/5P2/6b1 3
B 3K4/2r5/8/1Q6/8/8/7k/8 4
A 1k6/8/8/4RP2/8/5K2/b7/8 1
B 3Q4/4K3/8/1r6/8/4k3/8/8 2
A 4k3/8/8/8/8/3P4/K6R/b7 3
B 8/8/2r5/8/5k2/1Q6/4K3/8 4
ROWS

run()
{
  # run <name> <options...>: the tuner's status, its output in $work/<name>.log
  local name="$1"
  shift
  timeout 60 "$tuner" --data "$work/corpus.tsv" --out "$work/$name.hpp" \
    --only material --threads 1 "$@" > "$work/$name.log" 2>&1
  echo $?
}

status="$(run ok --lambda 0.5 --epochs 2 --report 1 --validation 0.2)"
[[ "$status" == 0 && -s "$work/ok.hpp" ]] \
  || fail "case 0 (precondition): a run with readable numbers exited $status: $(tail -1 "$work/ok.log")"

status="$(run lambda --lambda O.5 --epochs 2 --report 1)"
if [[ "$status" == 0 || -e "$work/lambda.hpp" ]]; then
  fail "case 1: --lambda O.5 exited $status and wrote a table stamped [$(grep -m1 '^// lambda' "$work/lambda.hpp" 2> /dev/null)]"
fi

status="$(run report --epochs 2 --report 0)"
if ((status > 128)) || [[ "$status" == 0 ]]; then
  fail "case 2: --report 0 exited $status (136 is SIGFPE) instead of refusing the value"
fi

status="$(run epochs --epochs x200 --report 1)"
if [[ "$status" == 0 || -e "$work/epochs.hpp" ]]; then
  fail "case 3: --epochs x200 exited $status and wrote a table after no epoch"
fi

status="$(run validation --validation O.2 --epochs 2 --report 1)"
if [[ "$status" == 0 || -e "$work/validation.hpp" ]]; then
  fail "case 4: --validation O.2 exited $status and wrote a table with nothing held out"
fi

if ((failures > 0)); then
  echo "$failures failure(s)" >&2
  exit 1
fi
echo "ok"
