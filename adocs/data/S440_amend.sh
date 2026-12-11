#!/usr/bin/env bash
# S440's amendment (DEC-441): R7's skip and R11's fork context, read on the MacBook.
#
#   /bin/bash adocs/data/S440_amend.sh <outdir> red|green
#
# red    before S379_oracle.py's edit: test_s380_causes and test_s379_oracle under ctest in build/.
# green  after it: in build/ and build-tune/ (each built first), every fast entry that imports or runs
#        adocs/data/S379_oracle.py -- test_s380_causes, test_s379_oracle, test_adocs_import_order,
#        test_s380_stage, test_s380_stage_run -- and test_s379_classify beside them; then R7's guard both
#        ways: test_s152_void_anchor under ctest (Skipped where /proc/stat is unreadable), and, in a
#        throwaway clone of HEAD with this checkout's test copied in, the guard's condition forced false
#        (`if false; then`), the test run whole by /bin/bash: its exit and its ok and FAIL counts.
# On stdout per entry ctest's verdict line and its FAIL or Error lines. The python3 multiprocessing start
# method is printed for both interpreters. The last line is S440-AMEND-DONE or S440-AMEND-FAILED.
set -uo pipefail

marked=0
trap 'if ((marked == 0)); then echo "S440-AMEND-FAILED: exited before reporting"; fi' EXIT

repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
out="${1:?outdir}"
stage="${2:?red or green}"
mkdir -p "$out" || exit 1
out="$(cd "$out" && pwd -P)"
unset $(git rev-parse --local-env-vars)
cd "$repo" || exit 1
echo "# $(date '+%Y-%m-%d %H:%M:%S %Z'), HEAD $(git rev-parse --short=12 HEAD), $stage"
echo "# S379_oracle.py sha256 $(shasum -a 256 adocs/data/S379_oracle.py | cut -d' ' -f1)"
for py in /usr/bin/python3 "$HOME/.venv/chess/bin/python"; do
  [[ -x "$py" ]] && echo "# $py $("$py" -I -c 'import multiprocessing, sys; print(sys.version.split()[0], "default start method", multiprocessing.get_start_method())')"
done
echo "# load $(sysctl -n vm.loadavg), $(pmset -g batt | sed -n 2p | tr -s '\t' ' ')"

entry()
{
  local build="$1" name="$2"
  ctest --test-dir "$build" -R "^${name}\$" --output-on-failure > "$out/${build}_$name.out" 2>&1
  echo "   $build $name: exit $?, $(grep -E "Test +#[0-9]+: $name " "$out/${build}_$name.out" | sed 's/^ *//')"
  grep -E '^FAIL|BrokenProcessPool|Error|skip' "$out/${build}_$name.out" | grep -v 'Errors while running' \
    | head -n 5 | cut -c 1-220 | sed 's/^/     ! /'
}

case "$stage" in
  red)
    echo "== red, build"
    entry build test_s380_causes
    entry build test_s379_oracle
    ;;
  green)
    for build in build build-tune; do
      echo "== green, $build"
      cmake --build "$build" -j8 > "$out/${build}_build.out" 2>&1 || echo "   the build of $build failed"
      for name in test_s380_causes test_s379_oracle test_s379_classify test_adocs_import_order test_s380_stage \
        test_s380_stage_run test_s152_void_anchor; do
        entry "$build" "$name"
      done
    done
    echo "== R7's guard forced false, in a clone"
    clone="$out/clone"
    rm -rf "$clone"
    git clone -q "$repo" "$clone" || exit 1
    sed 's|^if \[\[ ! -r /proc/stat \]\]; then$|if false; then|' tests/test_s152_void_anchor.sh \
      > "$clone/tests/test_s152_void_anchor.sh"
    echo "   the copy differs from this checkout's test in $(diff tests/test_s152_void_anchor.sh "$clone/tests/test_s152_void_anchor.sh" | grep -c '^[<>]') lines: [$(diff tests/test_s152_void_anchor.sh "$clone/tests/test_s152_void_anchor.sh" | grep '^>' | tr '\n' ' ')]"
    /bin/bash "$clone/tests/test_s152_void_anchor.sh" > "$out/forced.out" 2>&1
    echo "   forced: exit $?, $(grep -c '^ok' "$out/forced.out") ok, $(grep -c '^FAIL' "$out/forced.out") FAIL, last [$(tail -n 1 "$out/forced.out")]"
    grep '^FAIL' "$out/forced.out" | cut -c 1-120 | sed 's/^/     ! /'
    ;;
  *)
    echo "no stage [$stage]"
    exit 1
    ;;
esac
marked=1
echo "S440-AMEND-DONE"
