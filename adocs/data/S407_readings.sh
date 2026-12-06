#!/usr/bin/env bash
# S407: test_tuner_gradient's main ctest entry read in a Release and a Debug
# build of one source tree, three runs each, with every MESSAGE and every
# failing CHECK the binary prints.
#
#   adocs/data/S407_readings.sh <tree> <outdir> [Release Debug ...]
#
# <tree> is a checkout's root (this repository's, or a scratch clone with a
# diff applied); <outdir> is a scratch directory, never under src/, tests/,
# tools/ or cmake/ (tools/gate.sh refuses untracked files there). Each
# configuration gets <outdir>/<config>, configured with the project's own
# CMakeLists and nothing else -- no compiler launcher, so nothing is written to
# a ccache directory -- and only the test's target is built. The runs go
# through ctest -V, so the command line, the working directory and the
# --test-case-exclude list are the entry's own (tests/CMakeLists.txt).
#
# Output: <outdir>/<config>/run<n>.log (ctest's whole output) and, on stdout,
# per run: the exit status, doctest's two tally lines, every MESSAGE line and
# every ERROR line with the CHECK line under it. The summary ends on
# S407-READINGS-DONE or S407-READINGS-FAILED, the marker a watcher polls.
#
# Nothing here is a timing: the numbers are floating-point results of a
# single-threaded check (the cases this reads pass threads = 1 to error_range
# and gradient), so machine load cannot move them. JOBS (default 6) and nice 19
# keep the build polite on a shared machine.
set -uo pipefail

marked=0
trap 'if ((marked == 0)); then echo "S407-READINGS-FAILED: exited before reporting"; fi' EXIT

tree="${1:?tree}"
out="${2:?outdir}"
shift 2
configs=("$@")
((${#configs[@]})) || configs=(Release Debug)
jobs_n="${JOBS:-6}"
runs="${RUNS:-3}"

[[ -r "$tree/tests/test_tuner_gradient.cpp" ]] || {
  marked=1
  echo "S407-READINGS-FAILED: $tree has no tests/test_tuner_gradient.cpp"
  exit 1
}
mkdir -p "$out" || exit 1

echo "tree $tree"
echo "head $(git -C "$tree" rev-parse --short=12 HEAD 2> /dev/null || echo none)"
echo "compiler $(c++ --version | head -n 1)"

failed=""
for cfg in "${configs[@]}"; do
  dir="$out/$cfg"
  echo "== $cfg: cmake -S $tree -B $dir -DCMAKE_BUILD_TYPE=$cfg"
  if ! nice -n 19 cmake -S "$tree" -B "$dir" -DCMAKE_BUILD_TYPE="$cfg" > "$dir.configure.log" 2>&1; then
    echo "configure failed: $dir.configure.log"
    failed="$failed $cfg"
    continue
  fi
  if ! nice -n 19 cmake --build "$dir" --target test_tuner_gradient -j"$jobs_n" > "$dir.build.log" 2>&1; then
    echo "build failed: $dir.build.log"
    failed="$failed $cfg"
    continue
  fi
  # The flags the test's unit was compiled with, from the build's own record.
  python3 - "$dir/compile_commands.json" << 'EOF'
import json, sys
for c in json.load(open(sys.argv[1])):
    if c["file"].endswith("tests/test_tuner_gradient.cpp"):
        flags = [a for a in c["command"].split() if a.startswith(("-O", "-g", "-D", "-m", "-f", "-std", "-W"))]
        print("flags " + " ".join(flags))
EOF
  for ((n = 1; n <= runs; ++n)); do
    log="$dir/run$n.log"
    nice -n 19 ctest --test-dir "$dir" -V --no-tests=error -R '^test_tuner_gradient$' > "$log" 2>&1
    rc=$?
    echo "-- $cfg run $n: ctest exit $rc"
    grep -E '^\S*[0-9]+: \[doctest\] (test cases|assertions):' "$log" | sed 's/^[0-9]*: //'
    grep -E 'MESSAGE:' "$log" | sed 's/^[0-9]*: //'
    # A failing CHECK, its values line and the CAPTUREs doctest logs under it.
    grep -E -A4 'ERROR:' "$log" | grep -E 'ERROR:|values:|logged:|:=' | sed 's/^[0-9]*: //'
  done
done

marked=1
if [[ -n "$failed" ]]; then
  echo "S407-READINGS-FAILED:$failed"
  exit 1
fi
echo "S407-READINGS-DONE"
