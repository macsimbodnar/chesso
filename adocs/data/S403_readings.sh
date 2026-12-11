#!/usr/bin/env bash
# S403 (1), (6) to (10) and (12): the gate test's parts, the audit gate test,
# the import-order test, the fastchess script test and the mutation-check test,
# each run once on the MacBook with /bin/bash (bash 3.2) and /usr/bin/python3
# (3.9), from this checkout's root, in the forms the step file gives.
#
#   /bin/bash adocs/data/S403_readings.sh <outdir> [label ...]
#
# <outdir> is a scratch directory outside the checkout; each run's whole
# output (stdout and stderr together) goes to <outdir>/<label>.out. With no
# label every run below is made, in this order. On stdout: the versions once,
# then per run the command, the load average and battery line before it, its
# exit status and wall seconds (bash's `time`, TIMEFORMAT=%R), its output
# whole when it is under 40 lines (else its first 40 and a sha256 of the
# whole), every `FAIL` line, every line of a list of forms that would show a
# bash 3.2, BSD tool or Python 3.9 difference, and the lines the step says
# must or must not print for that run. Nothing is timed against anything
# else; the 60 s is each ctest entry's limit (tests/CMakeLists.txt), which
# these direct runs do not impose. The last line is S403-READINGS-DONE or
# S403-READINGS-FAILED.
set -uo pipefail

marked=0
trap 'if ((marked == 0)); then echo "S403-READINGS-FAILED: exited before reporting"; fi' EXIT

repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
out="${1:?outdir}"
shift
mkdir -p "$out" || exit 1
cd "$repo" || exit 1

gate_test="tests/test_gate_script.sh"
# label|item|command (run by /bin/bash -c from the checkout's root)
runs=(
  "tree|(1)|/bin/bash $gate_test tools/gate.sh tree"
  "audit|(1)|/bin/bash tests/test_audit_gate_script.sh tools/gate.sh"
  "inputs|(6) (8)|/bin/bash $gate_test tools/gate.sh inputs"
  "probe|(7)|/bin/bash $gate_test tools/gate.sh probe"
  "stops|(7)|/bin/bash $gate_test tools/gate.sh stops"
  "stops_nohup|(7d)|nohup /bin/bash $gate_test tools/gate.sh stops > \"\$S403_OUT/stops_nohup.inner\" 2>&1 & wait \$!; s=\$?; cat \"\$S403_OUT/stops_nohup.inner\"; exit \$s"
  "links|(8)|/bin/bash $gate_test tools/gate.sh links"
  "untracked|(8)|/bin/bash $gate_test tools/gate.sh untracked"
  "strays|(8)|/bin/bash $gate_test tools/gate.sh strays"
  "doctest|(8)|/bin/bash $gate_test tools/gate.sh doctest"
  "adocs|(8) (9)|/bin/bash $gate_test tools/gate.sh adocs"
  "import_order|(8)|python3 -I -B tests/test_adocs_import_order.py ."
  "base|(9)|/bin/bash $gate_test tools/gate.sh base"
  "sizes|(9)|/bin/bash $gate_test tools/gate.sh sizes"
  "numbers|(9)|/bin/bash $gate_test tools/gate.sh numbers"
  "refs|(9)|/bin/bash $gate_test tools/gate.sh refs"
  "standing|(9)|/bin/bash $gate_test tools/gate.sh standing"
  "stamps|(9)|/bin/bash $gate_test tools/gate.sh stamps"
  "table|(9)|/bin/bash $gate_test tools/gate.sh table"
  "overrides|(9)|/bin/bash $gate_test tools/gate.sh overrides"
  "names|(12)|/bin/bash $gate_test tools/gate.sh names"
  "names2|(12)|/bin/bash $gate_test tools/gate.sh names2"
  "names3|(12)|/bin/bash $gate_test tools/gate.sh names3"
  "names4|(12)|/bin/bash $gate_test tools/gate.sh names4"
  "fastchess|(10)|/bin/bash tests/test_fastchess_script.sh $repo/fastchess.sh"
  "mutation_check|(10)|python3 -B tests/test_mutation_check.py MutationCheckTest"
  "all|(1)|/bin/bash $gate_test tools/gate.sh all"
)

# Forms that would show the Mac's tools disagreeing with the workstation's.
anomalies='syntax error|bad substitution|unbound variable|command not found|invalid option|illegal option|unknown option|not a valid identifier|bad array subscript|No such file|[Uu]sage:|warning:|Killed|Terminated|Hangup|Traceback|SyntaxError|TypeError|AttributeError|ModuleNotFoundError|ImportError'

# label|must|pattern: lines the step reads in a run. `no` must not print,
# `yes` must print.
expect=(
  "stamps|no|44-56 V2 precondition|47-56 C1 precondition|the V2 replay|the C1 replay"
  "table|no|44-56 V2 precondition|47-56 C1 precondition|the V2 replay|the C1 replay"
  "overrides|no|44-56 V2 precondition|47-56 C1 precondition|the V2 replay|the C1 replay"
  "standing|no|the V2 replay|the C1 replay"
  "all|no|44-56 V2 precondition|47-56 C1 precondition|the V2 replay|the C1 replay|74/tree"
  "names|no|74/tree"
  "names2|no|74/tree"
  "names3|no|74/tree"
  "names4|no|74/tree"
  "stops_nohup|yes|72/INT precondition"
  "stops_nohup|yes|72/HUP precondition"
  "fastchess|no|the sandbox is inside one|the extract the diff is applied in is inside a git checkout|BARE_FEN=1: the args= are not -I"
  "mutation_check|no|the sandbox is inside a git checkout"
)

echo "# $(date '+%Y-%m-%d %H:%M:%S %Z'), tree $(git rev-parse --short=12 HEAD), $(uname -m), $(sysctl -n hw.ncpu) cores"
echo "# git status --short: [$(git status --short | tr '\n' '|')]"
echo "# /bin/bash: $(/bin/bash --version | head -n 1)"
echo "# bash on PATH: $(command -v bash); sh: $(command -v sh) -> $(readlink /private/var/select/sh)"
echo "# $(git --version); git -c core.fsync=none: [$(git -c core.fsync=none rev-parse --is-inside-work-tree 2>&1 | tr '\n' '|')]"
echo "# python3: $(command -v python3), $(python3 --version 2>&1)"
echo "# clang-format: $(command -v clang-format), $(clang-format --version 2>&1)"
echo "# cmake: $(cmake --version | head -n 1); ctest $(ctest --version | head -n 1)"
echo "# $(sw_vers | tr '\n\t' '  ')"
echo "# TMPDIR=[$TMPDIR]"
echo "# CLANG_FORMAT_MAJOR=[${CLANG_FORMAT_MAJOR-unset}]"
echo "# trap -p INT HUP in this script: [$(trap -p INT HUP | tr '\n' '|')]"

export S403_OUT="$out"
export TIMEFORMAT=%R
for entry in "${runs[@]}"; do
  IFS='|' read -r label item command <<< "$entry"
  if (($# > 0)); then
    wanted=0
    for want in "$@"; do [[ "$want" == "$label" ]] && wanted=1; done
    ((wanted)) || continue
  fi
  echo
  echo "== $item $label: $command"
  echo "   before: load $(sysctl -n vm.loadavg), $(pmset -g batt | sed -n 2p | tr -s '\t' ' ' | sed 's/^ *//')"
  { time /bin/bash -c "$command" > "$out/$label.out" 2>&1 ; } 2> "$out/$label.time"
  status=$?
  secs="$(tail -n 1 "$out/$label.time")"
  echo "   exit $status, wall ${secs} s"
  lines="$(wc -l < "$out/$label.out" | tr -d ' ')"
  echo "   output: $lines lines, sha256 $(shasum -a 256 "$out/$label.out" | cut -c 1-16)"
  head -n 40 "$out/$label.out" | sed 's/^/   | /'
  ((lines > 40)) && echo "   | ... ($((lines - 40)) more lines in $out/$label.out)"
  echo "   FAIL lines: $(grep -c '^FAIL' "$out/$label.out")"
  grep '^FAIL' "$out/$label.out" | head -n 30 | sed 's/^/   ! /'
  echo "   anomaly forms: $(grep -cE "$anomalies" "$out/$label.out")"
  grep -nE "$anomalies" "$out/$label.out" | head -n 20 | sed 's/^/   ? /'
  for rule in "${expect[@]}"; do
    rlabel="${rule%%|*}"
    [[ "$rlabel" == "$label" ]] || continue
    rest="${rule#*|}"
    must="${rest%%|*}"
    pattern="${rest#*|}"
    n="$(grep -cE "$pattern" "$out/$label.out")"
    verdict=green
    if [[ "$must" == no && "$n" != 0 ]] || [[ "$must" == yes && "$n" == 0 ]]; then verdict=RED; fi
    echo "   expect $must [$pattern]: $n lines, $verdict"
  done
done
echo
echo "# after: load $(sysctl -n vm.loadavg); git status --short: [$(git status --short | tr '\n' '|')]"
marked=1
echo "S403-READINGS-DONE"
