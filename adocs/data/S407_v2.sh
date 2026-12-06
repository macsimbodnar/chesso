#!/usr/bin/env bash
# S407 v2: test_tuner_gradient's four finite-difference cases read on three
# trees, in eight CMake configurations each, and in scratch variants of the
# tuner's arithmetic compiled with five of those configurations' own commands.
#
#   adocs/data/S407_v2.sh [outdir] [S126 landing dir]
#
# outdir defaults to .tuning/s407/v2 under this checkout (gitignored; never
# under src/, tests/, tools/ or cmake/, which tools/gate.sh refuses untracked
# files in). The landing dir holds S126_landing.diff, S126_option_a3.diff and
# S126_flat_scope.diff: on the workstation .tuning/coord/S126/landing/ of the
# main checkout, gitignored and machine-local, so without it only this
# checkout's tree is read, and the script says so. PHASES (default "trees
# builds variants timing tuner pair extra") picks phases; JOBS (default 6) bounds the
# compiles and runs in flight. Every process runs under nice 19.
#
# Trees: head (this checkout), land (f77fd16 with S126_landing.diff) and a3
# (land with S126_option_a3.diff and S126_flat_scope.diff), each a scratch
# clone made as adocs/data/S407_all.sh makes it.
#
# Configurations, each a CMake build of the target test_tuner_gradient from
# the project's own CMakeLists with nothing but these arguments:
#   gR  GCC Release (CHESSO_ARCH native, the gate's)
#   gD  GCC Debug (-O0)
#   gP  GCC Release, CHESSO_ARCH=portable (x86-64-v2: no FMA instruction)
#   cR  clang-22 Release, libc++, Ninja: tools/gate_extra.sh's clang stage
#   cD  the same, Debug
# and, in the extra phase, gB and gA (CHESSO_ARCH bmi2 and avx2, the other two
# shipped arches, x86-64-v3) and gW (RelWithDebInfo with SANITIZER=ON, the
# configuration of tools/gate_extra.sh's sanitize stage, whose ctest -L fast
# runs this entry). Each build's ctest entry is run twice (RUNS), with its
# time and the load.
#
# Variants: the test unit, and the probe (adocs/data/S407_probe.cpp), compiled
# with a build's own recorded command by S407_v2_xbuild.py, against an overlay
# of tools/ that S407_v2_overlay.py writes (its docstring names each edit),
# and/or with a flag appended. Each variant's test binary is run as the
# ctest entry runs it (its arguments and working directory from ctest's own
# record); the probe's runs are named in the variant table below. The base
# variant has no edit and no flag: the build's own unit, compiled again.
#
# timing: S407 timing on the factor case's 5721 rows, gP base against gP fma
# and gR base against gR fma, interleaved, each REPS times, then the gP pair
# again with glibc told the CPU has no FMA (GLIBC_TUNABLES), so its fma() and
# exp() take their non-FMA paths, as on a CPU without the instruction.
#
# tuner: tools/tuner.cpp compiled with the tuner's own command, with and
# without the fma edit, in gR, gD, gP and cR on head; the two objects'
# disassembly compared.
#
# pair: DEC-356's rule run on the columns S407 names, by S407_v2_pair.cpp, in
# GCC Debug and Release on head and a3.
#
# Raw output goes to <outdir>/raw; S407_v2_tables.py <outdir> writes the
# tables S407 commits. Ends on S407-V2-DONE or S407-V2-FAILED.
set -uo pipefail

marked=0
trap 'if ((marked == 0)); then echo "S407-V2-FAILED: exited before reporting"; fi' EXIT
fail()
{
  marked=1
  echo "S407-V2-FAILED: $*"
  exit 1
}

here="${BASH_SOURCE[0]}"
[[ "$here" == */* ]] && here="${here%/*}" || here="."
here="$(cd "$here" && pwd)"
repo="$(cd "$here/../.." && pwd)"
out="${1:-$repo/.tuning/s407/v2}"
landing="${2:-}"
phases=" ${PHASES:-trees builds variants timing tuner pair extra} "
jobs_n="${JOBS:-6}"
runs="${RUNS:-2}"
reps="${REPS:-5}"
evals="${EVALS:-1000}"
base=f77fd16
mkdir -p "$out/raw" || fail "cannot create $out"
out="$(cd "$out" && pwd)"
raw="$out/raw"

if [[ -e /home/max/ws/chesso/.tuning/coord/NO_COMPILE ]]; then
  fail "NO_COMPILE is set: nothing compiled"
fi

echo "# $(date '+%F %T %Z') S407 v2 on $(git -C "$repo" rev-parse --short=12 HEAD)"
echo "# $(c++ --version | head -n 1); $(clang++-22 --version | head -n 1)"
echo "# $(ldd --version | head -n 1); load $(cut -d' ' -f1-3 /proc/loadavg); $(nproc) cores"

declare -A tree_dir push
tree_dir[head]="$repo"
push[head]=50
trees=(head)

# ---------------------------------------------------------------- trees
if [[ -n "$landing" && -r "$landing/S126_landing.diff" ]]; then
  for t in land a3; do
    clone="$out/trees/$t"
    if [[ "$phases" == *" trees "* ]]; then
      rm -rf "$clone"
      mkdir -p "$out/trees"
      git clone -q --no-checkout "$repo" "$clone" \
        && git -C "$clone" -c advice.detachedHead=false checkout -q "$base" \
        || fail "clone $t"
      # The doctest submodule's files, from this checkout (the same gitlink at both shas).
      rmdir "$clone/tests/doctest" 2> /dev/null
      cp -a "$repo/tests/doctest" "$clone/tests/doctest" && rm -f "$clone/tests/doctest/.git"
      diffs=(S126_landing.diff)
      [[ "$t" == a3 ]] && diffs+=(S126_option_a3.diff S126_flat_scope.diff)
      for d in "${diffs[@]}"; do
        git -C "$clone" apply --index "$landing/$d" || fail "$d does not apply to $t"
      done
      echo "# tree $t: $base with ${diffs[*]}; $(cd "$landing" && sha256sum "${diffs[@]}" | awk '{print substr($1,1,12)}' | tr '\n' ' ')"
    fi
    [[ -d "$clone" ]] || fail "no tree $t (run the trees phase)"
    tree_dir[$t]="$clone"
    trees+=("$t")
  done
  push[land]=40
  push[a3]=60
else
  echo "# no S126 landing dir given or readable ('$landing'): only head is read"
fi

configs=(gR gD gP cR cD)
clang_args=(-G Ninja -DCMAKE_C_COMPILER=clang-22 -DCMAKE_CXX_COMPILER=clang++-22
            -DCMAKE_CXX_FLAGS=-stdlib=libc++ -DCMAKE_EXE_LINKER_FLAGS=-stdlib=libc++)
cfg_args()
{
  case "$1" in
    gR) echo "-DCMAKE_BUILD_TYPE=Release" ;;
    gD) echo "-DCMAKE_BUILD_TYPE=Debug" ;;
    gP) echo "-DCMAKE_BUILD_TYPE=Release -DCHESSO_ARCH=portable" ;;
    cR) echo "${clang_args[*]} -DCMAKE_BUILD_TYPE=Release" ;;
    cD) echo "${clang_args[*]} -DCMAKE_BUILD_TYPE=Debug" ;;
    gB) echo "-DCMAKE_BUILD_TYPE=Release -DCHESSO_ARCH=bmi2" ;;
    gA) echo "-DCMAKE_BUILD_TYPE=Release -DCHESSO_ARCH=avx2" ;;
    gW) echo "-DCMAKE_BUILD_TYPE=RelWithDebInfo -DSANITIZER=ON" ;;
  esac
}
# The extra phase's: the two other shipped arches, and tools/gate_extra.sh's
# sanitize stage's configuration (its ctest -L fast runs this entry).
extra_configs=(gB gA gW)

# ---------------------------------------------------------------- builds
build_cfg()
{
  local t="$1" c="$2" b="$out/build/$1-$2" n log targets
  {
      targets=(--target test_tuner_gradient)
      # The tuner phase compiles tools/tuner.cpp with these four's commands.
      [[ "$t" == head && " gR gD gP cR " == *" $c "* ]] && targets+=(--target tuner)
      # shellcheck disable=SC2046
      { nice -n 19 cmake -S "${tree_dir[$t]}" -B "$b" $(cfg_args "$c") > "$raw/$t-$c.configure.log" 2>&1 \
          && nice -n 19 cmake --build "$b" "${targets[@]}" -j"$jobs_n" > "$raw/$t-$c.build.log" 2>&1; } \
        || fail "build $t $c ($raw/$t-$c.build.log)"
      nice -n 19 ctest --test-dir "$b" --show-only=json-v1 > "$raw/$t-$c.ctest.json" 2> /dev/null
      for ((n = 1; n <= runs; ++n)); do
        log="$raw/$t-$c.run$n.log"
        { echo "LOAD-BEFORE $(cat /proc/loadavg)"; } > "$log"
        nice -n 19 ctest --test-dir "$b" -V --no-tests=error -R '^test_tuner_gradient$' >> "$log" 2>&1
        echo "CTEST-EXIT $?" >> "$log"
        echo "LOAD-AFTER $(cat /proc/loadavg)" >> "$log"
      done
      echo "built $t $c: $(grep -h 'test_tuner_gradient \.*' "$raw/$t-$c".run*.log | sed 's/  */ /g' | tr '\n' ';')"
  }
}
if [[ "$phases" == *" builds "* ]]; then
  for t in "${trees[@]}"; do
    for c in "${configs[@]}"; do
      build_cfg "$t" "$c"
    done
  done
fi
if [[ "$phases" == *" extra "* ]]; then
  for t in "${trees[@]}"; do
    for c in "${extra_configs[@]}"; do
      build_cfg "$t" "$c"
    done
  done
fi

# ---------------------------------------------------------------- variants
# tree|config|name|edits (comma separated)|flag|probe runs
#   probe runs: col (factor column 484 'S407 column' and the factor case's
#   'S407 analytic'), dist (all four cases' 'S407 distribution'), - (none)
variants=""
add() { variants+="$1"$'\n'; }
for t in "${trees[@]}"; do
  add "$t|gR|base|||dist"
  add "$t|gR|fma|fma||-"
  add "$t|gR|coff||-ffp-contract=off|-"
  add "$t|gR|coff_fma|fma|-ffp-contract=off|-"
  add "$t|gD|base|||dist"
  add "$t|gD|fma|fma||-"
  add "$t|gP|base|||dist"
  add "$t|gP|fma|fma||-"
  add "$t|cR|base|||dist"
  add "$t|cR|fma|fma||-"
  add "$t|cR|coff||-ffp-contract=off|-"
  add "$t|cD|base|||dist"
  add "$t|cD|fma|fma||-"
  add "$t|cD|coff||-ffp-contract=off|-"
done
# The cause, on head: Release with one group of sites unfused at a time, alone
# and with the sum's square unfused too; Debug with the sum fused.
add "head|gR|unf|unf||col"
for s in s1 s2 s3 s4 s5; do
  add "head|gR|$s|$s||col"
  add "head|gR|${s}_unf|$s,unf||col"
done
add "head|gR|sall|s1,s2,s3,s4,s5||col"
add "head|gR|sall_unf|s1,s2,s3,s4,s5,unf||col"
add "head|gR|g|g||col"
add "head|gR|all|s1,s2,s3,s4,s5,g,unf||col"
add "head|gR|base_col|||col"
add "head|gD|base_col|||col"
add "head|gD|fma_col|fma||col"
add "head|cD|base_col|||col"
add "head|gP|base_col|||col"
add "head|gP|fma_col|fma||col"
add "head|gR|fma_col|fma||col"

test_args()
{
  # The ctest entry's own arguments and working directory, one per line.
  python3 - "$1" << 'EOF'
import json, sys
for t in json.load(open(sys.argv[1]))["tests"]:
    if t["name"] == "test_tuner_gradient":
        wd = [p["value"] for p in t.get("properties", []) if p["name"] == "WORKING_DIRECTORY"]
        print(wd[0])
        for a in t["command"][1:]:
            print(a)
EOF
}

run_variant()
{
  local t="$1" c="$2" name="$3" edits="$4" flag="$5" probes="$6"
  local tree="${tree_dir[$t]}" b="$out/build/$t-$c" d="$raw/v/$t-$c-$name"
  local overlay=() flagarg=() unit wd args=()
  mkdir -p "$d"
  {
    echo "VARIANT $t $c $name edits=${edits:-none} flag=${flag:-none} probes=$probes"
    if [[ -n "$edits" ]]; then
      # shellcheck disable=SC2086
      python3 "$here/S407_v2_overlay.py" "$tree" "$d/ov" ${edits//,/ } || { echo "BUILD-FAILED overlay"; return; }
      overlay=(--overlay "$d/ov")
    fi
    [[ -n "$flag" ]] && flagarg=(--flag "$flag")
    local units=(test)
    [[ "$probes" != "-" ]] && units+=(probe)
    [[ "$name" == *_col ]] && units=(probe)
    for unit in "${units[@]}"; do
      python3 "$here/S407_v2_xbuild.py" "$tree" "$b" "$d" "$unit" "${overlay[@]}" "${flagarg[@]}" \
        || { echo "BUILD-FAILED $unit"; return; }
    done
    if [[ -x "$d/test" ]]; then
      objdump -d --no-show-raw-insn "$d/test.o" | grep -cE $'\tv?fn?m(add|sub)[0-9]*[sp][sd]' | sed 's/^/FMA-IN-TEST-UNIT /'
      mapfile -t args < <(test_args "$raw/$t-$c.ctest.json")
      wd="${args[0]}"
      (cd "$wd" && nice -n 19 "$d/test" "${args[@]:1}") > "$d/test.log" 2>&1
      echo "TEST-EXIT $?"
    fi
    if [[ "$probes" == col ]]; then
      (cd "$tree" && S407_CASE=factor S407_PARAM=484 nice -n 19 "$d/probe" '-tc=S407 column') > "$d/col484.txt" 2>&1
      echo "COL-EXIT $?"
      (cd "$tree" && S407_CASE=factor nice -n 19 "$d/probe" '-tc=S407 analytic') > "$d/ana.txt" 2>&1
      echo "ANA-EXIT $?"
    elif [[ "$probes" == dist ]]; then
      for k in factor gradient clamp group; do
        (cd "$tree" && S407_CASE="$k" S407_CLAMP_PUSH="${push[$t]}" nice -n 19 "$d/probe" '-tc=S407 distribution') > "$d/dist_$k.txt" 2>&1
        echo "DIST-EXIT $k $?"
      done
    fi
    echo "VARIANT-END"
  } > "$d/summary.txt" 2>&1
}

if [[ "$phases" == *" variants "* ]]; then
  running=0
  while IFS='|' read -r t c name edits flag probes; do
    [[ -n "$t" ]] || continue
    [[ -n "${tree_dir[$t]:-}" ]] || continue
    run_variant "$t" "$c" "$name" "$edits" "$flag" "$probes" &
    running=$((running + 1))
    if ((running >= jobs_n)); then
      wait -n
      running=$((running - 1))
    fi
  done <<< "$variants"
  wait
  bad="$(grep -l 'BUILD-FAILED' "$raw"/v/*/summary.txt 2> /dev/null | tr '\n' ' ')"
  [[ -z "$bad" ]] || fail "variant builds: $bad"
  missing="$(grep -L 'VARIANT-END' "$raw"/v/*/summary.txt 2> /dev/null | tr '\n' ' ')"
  [[ -z "$missing" ]] || fail "variants that did not end: $missing"
  echo "variants: $(ls -d "$raw"/v/*/ | wc -l) built and run"
fi

# ---------------------------------------------------------------- timing
if [[ "$phases" == *" timing "* ]]; then
  tlog="$raw/timing.txt"
  : > "$tlog"
  one()
  {
    local label="$1" bin="$2" env_mask="$3"
    local line
    line="$(cd "$repo" && env $env_mask S407_CASE=factor S407_EVALS="$evals" nice -n 19 "$bin" '-tc=S407 timing' | grep '^TIME')"
    echo "$label load $(cut -d' ' -f1 /proc/loadavg) $line" >> "$tlog"
  }
  for ((r = 1; r <= reps; ++r)); do
    one "gP-base" "$raw/v/head-gP-base_col/probe" ""
    one "gP-fma" "$raw/v/head-gP-fma_col/probe" ""
    one "gR-base" "$raw/v/head-gR-base_col/probe" ""
    one "gR-fma" "$raw/v/head-gR-fma_col/probe" ""
  done
  for ((r = 1; r <= reps; ++r)); do
    one "gP-base-nofma-cpu" "$raw/v/head-gP-base_col/probe" "GLIBC_TUNABLES=glibc.cpu.hwcaps=-FMA,-AVX2"
    one "gP-fma-nofma-cpu" "$raw/v/head-gP-fma_col/probe" "GLIBC_TUNABLES=glibc.cpu.hwcaps=-FMA,-AVX2"
  done
  echo "timing: $(wc -l < "$tlog") runs"
fi

# ---------------------------------------------------------------- tuner
if [[ "$phases" == *" tuner "* ]]; then
  for c in gR gD gP cR; do
    d="$raw/tuner/$c"
    mkdir -p "$d"
    # ov0 has no edit and ov1 the fma edit: two paths of one length, so a
    # __FILE__ either object holds moves no offset in the other.
    python3 "$here/S407_v2_overlay.py" "$repo" "$d/ov0" > /dev/null || fail "overlay none"
    python3 "$here/S407_v2_overlay.py" "$repo" "$d/ov1" fma > /dev/null || fail "overlay fma"
    for v in 0 1; do
      python3 "$here/S407_v2_xbuild.py" "$repo" "$out/build/head-$c" "$d/o$v" tuner --overlay "$d/ov$v" > "$d/o$v.build.log" 2>&1 \
        || fail "tuner $c $v"
      # -r: each call's target is a relocation line, so a call to fma() shows.
      objdump -dr --no-show-raw-insn -C "$d/o$v/tuner.o" | tail -n +4 > "$d/o$v.dis"
    done
    objdump -dr --no-show-raw-insn -C "$out/build/head-$c/tools/CMakeFiles/tuner.dir/tuner.cpp.o" | tail -n +4 > "$d/cmake.dis"
    echo "TUNER $c lines plain $(wc -l < "$d/o0.dis") fma $(wc -l < "$d/o1.dis") differing $(diff "$d/o0.dis" "$d/o1.dis" | grep -c '^[<>]') build-object-vs-plain $(diff "$d/cmake.dis" "$d/o0.dis" | grep -c '^[<>]')" > "$d/summary.txt"
    cat "$d/summary.txt"
  done
fi

# ---------------------------------------------------------------- pair
# DEC-356's rule run on the columns S407 names (S407_v2_pair.cpp says what
# differs from S124's program): on head 484, then each round's worst as the
# rule's next TARGET, three pairs, the rule's own limit (435 in GCC Debug once
# 484's pair is in, then 711); on a3 655 and then 484; each in GCC Debug and
# Release.
if [[ "$phases" == *" pair "* ]]; then
  for spec in "head gD 484,435,711" "head gR 484,435,711" "a3 gD 655,484" "a3 gR 655,484"; do
    read -r t c targets <<< "$spec"
    [[ -n "${tree_dir[$t]:-}" ]] || continue
    d="$raw/pair/$t-$c"
    mkdir -p "$d"
    python3 "$here/S407_v2_xbuild.py" "${tree_dir[$t]}" "$out/build/$t-$c" "$d" pair > "$d/build.log" 2>&1 \
      || fail "pair $t $c ($d/build.log)"
    (cd "${tree_dir[$t]}" && S407_TARGETS="$targets" nice -n 19 "$d/pair" '-tc=S407 pair') > "$d/pair.txt" 2>&1
    echo "pair $t $c $targets: exit $?; $(grep -cE '^  PICK' "$d/pair.txt") picks"
  done
fi

marked=1
echo "S407-V2-DONE"
