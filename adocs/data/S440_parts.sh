#!/usr/bin/env bash
# S440, R4: tests/test_fastchess_script.sh in four parts. Three readings.
#
#   /bin/bash adocs/data/S440_parts.sh <outdir> [guard] [direct] [ctest]
#
# guard   the split's guard red on each plant, in a throwaway clone of this
#         checkout's HEAD with this checkout's test file and tests/CMakeLists.txt
#         copied in, the `bounds` part run per plant: none (green); a case in
#         no part (22 dropped from `sides`); a case in two parts (22 added to
#         `bounds`); a case's line under another header (case 22's line
#         renamed 23); a part not registered (`builds`' entry dropped); the
#         file registered once more with no part. Nothing here touches this
#         checkout.
# direct  each part, then `all`, run directly from this checkout's root by
#         /bin/bash, its exit, wall seconds and last line.
# ctest   each of the four entries alone under ctest, in build/ and then
#         build-tune/ (both configured from this tree first), as the fast label
#         runs them; ctest's verdict line carries the seconds.
# With no reading named, all three in that order. Each run's output goes to
# <outdir>. On stdout: the git signing setting the sandboxes inherit, the load
# average and battery line before each reading. The last line is
# S440-PARTS-DONE or S440-PARTS-FAILED.
set -uo pipefail

marked=0
trap 'if ((marked == 0)); then echo "S440-PARTS-FAILED: exited before reporting"; fi' EXIT

repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
out="${1:?outdir}"
shift
readings=("$@")
[[ ${#readings[@]} -gt 0 ]] || readings=(guard direct ctest)
mkdir -p "$out" || exit 1
out="$(cd "$out" && pwd -P)"
unset $(git rev-parse --local-env-vars)
export TIMEFORMAT=%R
cd "$repo" || exit 1
echo "# $(date '+%Y-%m-%d %H:%M:%S %Z'), HEAD $(git rev-parse --short=12 HEAD), test file $(git hash-object tests/test_fastchess_script.sh)"
echo "# $(/bin/bash --version | head -1); git commit.gpgsign [$(git config --global commit.gpgsign)]"
load() { echo "# load $(sysctl -n vm.loadavg 2> /dev/null || cut -d' ' -f1-3 /proc/loadavg), $(pmset -g batt 2> /dev/null | sed -n 2p | tr -s '\t' ' ')"; }

for reading in "${readings[@]}"; do
  case "$reading" in
    guard)
      echo "== guard"
      load
      clone="$out/clone"
      rm -rf "$clone"
      git clone -q "$repo" "$clone" || exit 1
      cp tests/test_fastchess_script.sh tests/CMakeLists.txt "$clone/tests/" || exit 1
      cp "$clone/tests/test_fastchess_script.sh" "$out/test.sh"
      cp "$clone/tests/CMakeLists.txt" "$out/CMakeLists.txt"
      for plant in none nopart twoparts moved unregistered partless; do
        cp "$out/test.sh" "$clone/tests/test_fastchess_script.sh"
        cp "$out/CMakeLists.txt" "$clone/tests/CMakeLists.txt"
        case "$plant" in
          nopart) sed -i.bak 's/^  "sides|22 23 /  "sides|23 /' "$clone/tests/test_fastchess_script.sh" ;;
          twoparts) sed -i.bak 's/^  "bounds|32 /  "bounds|22 32 /' "$clone/tests/test_fastchess_script.sh" ;;
          moved) sed -i.bak 's/^if in_part 22; then$/if in_part 23; then/' "$clone/tests/test_fastchess_script.sh" ;;
          unregistered) sed -i.bak '/^add_test(NAME test_fastchess_builds$/,/fastchess\.sh builds)$/d' "$clone/tests/CMakeLists.txt" ;;
          partless)
            printf 'add_test(NAME test_fastchess_whole\n         COMMAND bash ${CMAKE_CURRENT_SOURCE_DIR}/test_fastchess_script.sh\n                      ${CMAKE_SOURCE_DIR}/fastchess.sh)\n' \
              >> "$clone/tests/CMakeLists.txt"
            ;;
        esac
        rm -f "$clone/tests/"*.bak
        echo "   $plant: test file differs by $(diff "$out/test.sh" "$clone/tests/test_fastchess_script.sh" | grep -c '^[<>]') lines, CMakeLists.txt by $(diff "$out/CMakeLists.txt" "$clone/tests/CMakeLists.txt" | grep -c '^[<>]')"
        { time /bin/bash "$clone/tests/test_fastchess_script.sh" "$clone/fastchess.sh" bounds > "$out/guard_$plant.out" 2>&1; } 2> "$out/guard_$plant.time"
        status=$?
        echo "   $plant: exit $status, $(tail -n 1 "$out/guard_$plant.time") s, $(grep -c '^FAIL' "$out/guard_$plant.out") FAIL lines, $(grep -c '^FAIL: the split' "$out/guard_$plant.out") of the split"
        grep '^FAIL' "$out/guard_$plant.out" | cut -c 1-220 | sed 's/^/     ! /'
      done
      cp "$out/test.sh" "$clone/tests/test_fastchess_script.sh"
      cp "$out/CMakeLists.txt" "$clone/tests/CMakeLists.txt"
      ;;
    direct)
      echo "== direct"
      load
      for part in refs builds sides bounds all; do
        { time /bin/bash tests/test_fastchess_script.sh "$repo/fastchess.sh" "$part" > "$out/direct_$part.out" 2>&1; } 2> "$out/direct_$part.time"
        status=$?
        echo "   $part: exit $status, $(tail -n 1 "$out/direct_$part.time") s, $(grep -c '^FAIL' "$out/direct_$part.out") FAIL lines, last [$(tail -n 1 "$out/direct_$part.out" | cut -c 1-150)]"
        grep '^FAIL' "$out/direct_$part.out" | cut -c 1-220 | sed 's/^/     ! /'
      done
      load
      ;;
    ctest)
      for build in build build-tune; do
        echo "== ctest, $build"
        cmake --build "$build" -j8 > "$out/ctest_${build}_build.out" 2>&1 || {
          echo "   the build of $build failed"
          continue
        }
        load
        for entry in test_fastchess_script test_fastchess_builds test_fastchess_sides test_fastchess_bounds; do
          ctest --test-dir "$build" -R "^${entry}\$" --output-on-failure > "$out/ctest_${build}_$entry.out" 2>&1
          status=$?
          echo "   $entry: exit $status, $(grep -E "Test +#[0-9]+: $entry " "$out/ctest_${build}_$entry.out" | sed 's/^ *//')"
          grep '^FAIL' "$out/ctest_${build}_$entry.out" | cut -c 1-220 | sed 's/^/     ! /'
        done
      done
      load
      ;;
    *)
      echo "no reading [$reading]"
      exit 1
      ;;
  esac
done
marked=1
echo "S440-PARTS-DONE"
