#!/usr/bin/env bash
# S407: tests/test_tuner_gradient.cpp, and adocs/data/S407_probe.cpp which
# includes it, compiled by hand with one flag changed at a time from the
# Release and the Debug flag sets this tree's CMake gives the test's unit, then
# the test's main ctest entry run and the endgame factor case's reading kept.
#
#   adocs/data/S407_flags.sh <tree> <outdir> [variant ...]
#
# <tree> is a checkout's root, read for its sources; the probe is the one
# beside this script. <outdir> is a scratch directory (never under src/,
# tests/, tools/ or cmake/). The engine's trace library is built once per
# configuration by the tree's own CMake (<outdir>/lib-Release, lib-Debug;
# RELEASE_DIR and DEBUG_DIR point at existing build directories instead), and
# each variant names the library it links. With no variant named, all of them
# run, in the table below.
#
# The baselines are the flags the build's compile_commands.json shows for the
# test's unit (DEV_MANUAL.md, "The flags a Release unit compiles with"):
#   Release  -O3 -DNDEBUG -march=native -Wa,-mbranches-within-32B-boundaries
#   Debug    -g -march=native -Wa,-mbranches-within-32B-boundaries
# both with -std=gnu++20 -DCHESSO_TRACE and the test's include paths. -Werror
# is left out: a warning moves no floating-point result.
#
# Per variant, under <outdir>/<variant>/: the two binaries, test.log (the main
# entry's whole doctest output, run from <tree> with the entry's own
# --test-case-exclude list), dist_<case>.txt (the probe's 'S407 distribution'
# for each case in DIST_CASES, default "factor"; CLAMP_PUSH, default 50, is the
# clamp case's push) where the variant's line asks for it, and fma.txt (the count of fused multiply-add
# instructions objdump finds in the test binary, overall and in the functions
# whose demangled names hold tuner_trace or check_differences). One summary
# line per variant on stdout, then S407-FLAGS-DONE or S407-FLAGS-FAILED.
#
# Nothing here is a timing; JOBS (default 4) variants compile at once, each a
# single compiler process, under nice 19.
set -uo pipefail

marked=0
trap 'if ((marked == 0)); then echo "S407-FLAGS-FAILED: exited before reporting"; fi' EXIT

tree="$(cd "${1:?tree}" && pwd)"
out="${2:?outdir}"
shift 2
mkdir -p "$out" || exit 1
out="$(cd "$out" && pwd)"
jobs_n="${JOBS:-4}"
# The probe is this script's neighbour, so a scratch tree without it is read too.
here="${BASH_SOURCE[0]}"
[[ "$here" == */* ]] && here="${here%/*}" || here="."
probe_src="$(cd "$here" && pwd)/S407_probe.cpp"
[[ -r "$probe_src" ]] || { marked=1; echo "S407-FLAGS-FAILED: no $probe_src"; exit 1; }

PAD="-Wa,-mbranches-within-32B-boundaries"
REL="-O3 -DNDEBUG -march=native $PAD"
DBG="-g -march=native $PAD"

# name | flags | library | probe (dist: the distribution as well)
variants="
R0|$REL|Release|dist
R1_contract_off|$REL -ffp-contract=off|Release|dist
R2_contract_on|$REL -ffp-contract=on|Release|
R3_contract_fast|$REL -ffp-contract=fast|Release|
R4_no_march|-O3 -DNDEBUG $PAD|Release|dist
R5_no_inline|$REL -fno-inline|Release|
R6_O2|-O2 -DNDEBUG -march=native $PAD|Release|
R7_O1|-O1 -DNDEBUG -march=native $PAD|Release|
R8_O0|-O0 -DNDEBUG -march=native $PAD|Release|dist
R9_no_ndebug|-O3 -march=native $PAD|Release|
R10_lto|$REL -flto|Release|
R11_no_pad|-O3 -DNDEBUG -march=native|Release|
R12_debug_lib|$REL|Debug|
R13_no_fma|$REL -mno-fma|Release|dist
D0|$DBG|Debug|dist
D1_O1|-O1 -g -march=native $PAD|Debug|
D2_O2|-O2 -g -march=native $PAD|Debug|dist
D3_O3|-O3 -g -march=native $PAD|Debug|
D4_contract_fast|$DBG -ffp-contract=fast|Debug|
D5_contract_off|$DBG -ffp-contract=off|Debug|
D6_no_march|-g $PAD|Debug|
D7_no_inline|$DBG -fno-inline|Debug|
D8_ndebug|$DBG -DNDEBUG|Debug|
D9_no_g|-march=native $PAD|Debug|
D10_release_lib|$DBG|Release|
D11_lto|$DBG -flto|Debug|
P1_O2_contract_off|-O2 -g -march=native $PAD -ffp-contract=off|Debug|dist
"

wanted=("$@")

lib_dir()
{
  local cfg="$1" var dir
  var="$(echo "${cfg}_DIR" | tr '[:lower:]' '[:upper:]')"
  dir="${!var:-$out/lib-$cfg}"
  echo "$dir"
}

for cfg in Release Debug; do
  dir="$(lib_dir "$cfg")"
  if [[ ! -f "$dir/src/libchesso_engine_trace.a" ]]; then
    echo "building the $cfg trace library in $dir"
    nice -n 19 cmake -S "$tree" -B "$dir" -DCMAKE_BUILD_TYPE="$cfg" > "$out/lib-$cfg.configure.log" 2>&1 \
      && nice -n 19 cmake --build "$dir" --target chesso_engine_trace -j"$jobs_n" > "$out/lib-$cfg.build.log" 2>&1 \
      || { marked=1; echo "S407-FLAGS-FAILED: the $cfg library did not build"; exit 1; }
  fi
done

common=(-std=gnu++20 -DCHESSO_TRACE "-DCHESSO_SOURCE_DIR=\"$tree\""
        -I"$tree/tests" -I"$tree/src" -I"$tree/tools"
        -isystem "$tree/tests/doctest/doctest" -isystem "$tree/tests/third_party/nlohmann"
        -Wall -Wextra)

exclude="--test-case-exclude=a planted vector comes back: base,a planted vector comes back: pawns,a planted vector comes back: threats,a planted vector comes back: king_safety,a planted vector comes back: endgame,a planted vector comes back: king_curve"

build_one()
{
  local name="$1" flags="$2" cfg="$3"
  local d="$out/$name" lib
  lib="$(lib_dir "$cfg")/src/libchesso_engine_trace.a"
  mkdir -p "$d"
  # shellcheck disable=SC2086
  { nice -n 19 c++ $flags "${common[@]}" -c "$tree/tests/test_tuner_gradient.cpp" -o "$d/test.o" \
      && nice -n 19 c++ $flags "$d/test.o" -o "$d/test_tuner_gradient" "$lib" \
      && nice -n 19 c++ $flags "${common[@]}" -c "$probe_src" -o "$d/probe.o" \
      && nice -n 19 c++ $flags "$d/probe.o" -o "$d/S407_probe" "$lib"; } > "$d/build.log" 2>&1
  echo $? > "$d/build.rc"
}
selected=()
while IFS='|' read -r name flags cfg probe; do
  [[ -n "$name" ]] || continue
  if ((${#wanted[@]})); then
    keep=0
    for w in "${wanted[@]}"; do [[ "$w" == "$name" ]] && keep=1; done
    ((keep)) || continue
  fi
  selected+=("$name|$flags|$cfg|$probe")
done <<< "$variants"

# Compile JOBS variants at once; each compile is one process.
running=0
for v in "${selected[@]}"; do
  IFS='|' read -r name flags cfg probe <<< "$v"
  build_one "$name" "$flags" "$cfg" &
  running=$((running + 1))
  if ((running >= jobs_n)); then
    wait -n
    running=$((running - 1))
  fi
done
wait

failed=""
for v in "${selected[@]}"; do
  IFS='|' read -r name flags cfg probe <<< "$v"
  d="$out/$name"
  if [[ "$(cat "$d/build.rc" 2> /dev/null)" != "0" ]]; then
    echo "$name: build failed ($d/build.log)"
    failed="$failed $name"
    continue
  fi
  (cd "$tree" && nice -n 19 "$d/test_tuner_gradient" "$exclude" > "$d/test.log" 2>&1)
  rc=$?
  dist=""
  if [[ "$probe" == "dist" ]]; then
    for c in ${DIST_CASES:-factor}; do
      (cd "$tree" && S407_CASE="$c" S407_CLAMP_PUSH="${CLAMP_PUSH:-50}" nice -n 19 \
         "$d/S407_probe" '-tc=S407 distribution' > "$d/dist_$c.txt" 2>&1)
      dist="$dist; probe $c: $(grep -E '^DIST-TAIL' "$d/dist_$c.txt" | sed 's/^DIST-TAIL //')"
      grep -qE '^\[doctest\] Status: SUCCESS' "$d/dist_$c.txt" || dist="$dist (PROBE FAILED)"
    done
  fi
  objdump -d --no-show-raw-insn -C "$d/test_tuner_gradient" | awk '
    /^[0-9a-f]+ <.*>:$/ { fn = $0; next }
    /\tv?fn?m(add|sub)[0-9]*[sp][sd]/ { total++; if (fn ~ /tuner_trace|check_differences|step_scale/) inside++ }
    END { printf "fma_total %d fma_in_tuner_functions %d\n", total, inside }' > "$d/fma.txt"
  factor="$(grep -oE 'endgame factor: worst relative error [0-9.e+-]+ at parameter [0-9]+ of [0-9]+, over [0-9]+ rows' "$d/test.log" | head -n 1)"
  gradient="$(grep -oE 'MESSAGE: worst relative error [0-9.e+-]+ at parameter [0-9]+' "$d/test.log" | head -n 1 | sed 's/MESSAGE: worst/gradient case:/')"
  clamp="$(grep -oE 'clamp case: worst relative error [0-9.e+-]+ at parameter [0-9]+' "$d/test.log" | head -n 1)"
  tally="$(grep -E '^\[doctest\] test cases:' "$d/test.log" | tr -s ' ')"
  printf '%s | %s | lib %s | exit %d | %s | %s | %s | %s | %s%s\n' "$name" "$flags" "$cfg" "$rc" \
    "${factor:-no factor line}" "$gradient" "$clamp" "$tally" "$(cat "$d/fma.txt")" "$dist"
done

marked=1
if [[ -n "$failed" ]]; then
  echo "S407-FLAGS-FAILED:$failed"
  exit 1
fi
echo "S407-FLAGS-DONE"
