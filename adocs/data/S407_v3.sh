#!/usr/bin/env bash
# S407 v3: round three's readings, over the trees and builds adocs/data/S407_v2.sh
# makes.
#
#   adocs/data/S407_v3.sh [outdir] [S126 landing dir]
#
# outdir defaults to .tuning/s407/v3 under this checkout (gitignored; never
# under src/, tests/, tools/ or cmake/, which tools/gate.sh refuses untracked
# files in); the landing dir is S407_v2.sh's, and without it only this
# checkout's tree is read. PHASES (default "base variants sweep timing la
# clamp push80 reruns") picks phases; JOBS (default 6) bounds the compiles and runs in
# flight; REPS (default 9) the timing's rounds. Every process runs under
# nice 19. The phases run in the order below.
#
# base: S407_v2.sh's trees and builds phases, unchanged, into the same outdir:
#   the three trees (head, land, a3) and their ctest entries in GCC Release,
#   GCC Debug, GCC portable, clang-22 Release and clang-22 Debug (gR gD gP cR
#   cD), each run twice.
# variants: as S407_v2.sh runs them (its run_variant(), copied here):
#   - every tree and configuration's base variant (the test unit and the
#     probe, adocs/data/S407_probe.cpp, compiled again with the build's own
#     command), the probe's 'S407 distribution' on all four cases, whose DIST4
#     lines (since v3) carry every form of the central difference in hex,
#     the row-by-row difference among them;
#   - on head in GCC Release, the score's groups but the tapers (s1, s2, s3,
#     s5) with the sum's square unfused (unf), without and with the
#     gradient's own products (g): the complement of the two-site claim;
#     beside it, as v2 read them, unf alone and s4 with unf;
#   - the fma edit's probe in gP and gR, for the timing.
# sweep: the probe's 'S407 column' for the landing's 1132 in the gradient case
#   in gR, gD and cR: each h's error with the case's, __float128's, D(iii)'s
#   and the row-by-row difference (SWEEP4).
# timing: S407_v2.sh's timing phase (error_range() over the factor case's 5721
#   rows, threads 1): gP base against gP fma and gR base against gR fma,
#   interleaved, REPS rounds, then the gP pair with glibc told the CPU has no
#   FMA; each line carries the 1-minute load.
# la: a fourth tree, the landing with S126's option (a) alone, its first pair
#   (for 1132; S126_option_a.diff from the landing dir, which applies on the
#   landing), cloned as S407_v2.sh clones the others, built and run in the
#   same five configurations, and its base variants run as above.
# clamp: the clamp push rule, the golden CLAMP_PUSH's script
#   (adocs/data/S083_tuner_preconditions.cpp clamp, each tree's own copy),
#   built by its header's recipe against the tree's gR trace library: as it
#   is, and as S407_v3_s083.py's copy, run with S407_FORM case, d3 and rd.
# push80: the clamp case at +80, the push the clamp rule picks in D's forms on
#   land, la and a3 (U10), read by each base variant's probe ('S407
#   distribution', S407_CASE=clamp, S407_CLAMP_PUSH=80) on those trees.
# reruns: every tree and configuration's ctest entry run twice again, its two
#   run logs replaced, for a machine quieter than the one the builds ran on:
#   the entry carries ctest's 60 s timeout, which a nice 19 run can pass on a
#   loaded machine. Nothing is rebuilt.
#
# Raw output goes to <outdir>/raw; S407_v3_tables.py <outdir> writes the tables
# S407 commits. Ends on S407-V3-DONE or S407-V3-FAILED.
set -uo pipefail

marked=0
trap 'if ((marked == 0)); then echo "S407-V3-FAILED: exited before reporting"; fi' EXIT
fail()
{
  marked=1
  echo "S407-V3-FAILED: $*"
  exit 1
}

here="${BASH_SOURCE[0]}"
[[ "$here" == */* ]] && here="${here%/*}" || here="."
here="$(cd "$here" && pwd)"
repo="$(cd "$here/../.." && pwd)"
out="${1:-$repo/.tuning/s407/v3}"
landing="${2:-}"
phases=" ${PHASES:-base variants sweep timing la clamp push80 reruns} "
jobs_n="${JOBS:-6}"
reps="${REPS:-9}"
evals="${EVALS:-1000}"
mkdir -p "$out/raw" || fail "cannot create $out"
out="$(cd "$out" && pwd)"
raw="$out/raw"

if [[ -e /home/max/ws/chesso/.tuning/coord/NO_COMPILE ]]; then
  fail "NO_COMPILE is set: nothing compiled"
fi

echo "# $(date '+%F %T %Z') S407 v3 on $(git -C "$repo" rev-parse --short=12 HEAD)"
echo "# $(c++ --version | head -n 1); $(clang++-22 --version | head -n 1)"
echo "# $(ldd --version | head -n 1); load $(cut -d' ' -f1-3 /proc/loadavg); $(nproc) cores"

# ---------------------------------------------------------------- base
if [[ "$phases" == *" base "* ]]; then
  PHASES="trees builds" JOBS="$jobs_n" bash "$here/S407_v2.sh" "$out" "$landing" > "$raw/v2_base.log" 2>&1
  grep -q '^S407-V2-DONE' "$raw/v2_base.log" || fail "S407_v2.sh trees builds ($raw/v2_base.log)"
  grep -E '^(# tree|built)' "$raw/v2_base.log"
fi

declare -A tree_dir push
tree_dir[head]="$repo"
push[head]=50
trees=(head)
for t in land a3; do
  if [[ -d "$out/trees/$t" ]]; then
    tree_dir[$t]="$out/trees/$t"
    trees+=("$t")
  fi
done
push[land]=40
push[a3]=60
# Option (a) leaves the landing's CLAMP_PUSH.
push[la]=40
echo "# trees read: ${trees[*]}"
configs=(gR gD gP cR cD)

# ---------------------------------------------------------------- variants
# tree|config|name|edits (comma separated)|flag|probe runs, as in S407_v2.sh
variants=""
add() { variants+="$1"$'\n'; }
for t in "${trees[@]}"; do
  for c in "${configs[@]}"; do
    add "$t|$c|base|||dist"
  done
done
add "head|gR|nos4_unf|s1,s2,s3,s5,unf||col"
add "head|gR|nos4_g_unf|s1,s2,s3,s5,g,unf||col"
add "head|gR|unf|unf||col"
add "head|gR|s4_unf|s4,unf||col"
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

# ---------------------------------------------------------------- sweep
if [[ "$phases" == *" sweep "* ]]; then
  if [[ -n "${tree_dir[land]:-}" ]]; then
    for c in gR gD cR; do
      d="$raw/v/land-$c-base"
      [[ -x "$d/probe" ]] || fail "no probe in $d (run the variants phase)"
      (cd "${tree_dir[land]}" && S407_CASE=gradient S407_PARAM=1132 nice -n 19 "$d/probe" '-tc=S407 column') > "$d/col1132.txt" 2>&1
      echo "sweep land $c 1132: exit $?"
    done
  else
    echo "sweep: no landing tree"
  fi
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
    one "gP-base" "$raw/v/head-gP-base/probe" ""
    one "gP-fma" "$raw/v/head-gP-fma_col/probe" ""
    one "gR-base" "$raw/v/head-gR-base/probe" ""
    one "gR-fma" "$raw/v/head-gR-fma_col/probe" ""
  done
  for ((r = 1; r <= reps; ++r)); do
    one "gP-base-nofma-cpu" "$raw/v/head-gP-base/probe" "GLIBC_TUNABLES=glibc.cpu.hwcaps=-FMA,-AVX2"
    one "gP-fma-nofma-cpu" "$raw/v/head-gP-fma_col/probe" "GLIBC_TUNABLES=glibc.cpu.hwcaps=-FMA,-AVX2"
  done
  echo "timing: $(wc -l < "$tlog") runs, 1-min load $(awk '{print $3}' "$tlog" | sort -n | sed -n '1p;$p' | tr '\n' ' ')"
fi

# ---------------------------------------------------------------- la
cfg_args()
{
  local clang_args="-G Ninja -DCMAKE_C_COMPILER=clang-22 -DCMAKE_CXX_COMPILER=clang++-22"
  clang_args+=" -DCMAKE_CXX_FLAGS=-stdlib=libc++ -DCMAKE_EXE_LINKER_FLAGS=-stdlib=libc++"
  case "$1" in
    gR) echo "-DCMAKE_BUILD_TYPE=Release" ;;
    gD) echo "-DCMAKE_BUILD_TYPE=Debug" ;;
    gP) echo "-DCMAKE_BUILD_TYPE=Release -DCHESSO_ARCH=portable" ;;
    cR) echo "$clang_args -DCMAKE_BUILD_TYPE=Release" ;;
    cD) echo "$clang_args -DCMAKE_BUILD_TYPE=Debug" ;;
  esac
}
if [[ "$phases" == *" la "* ]]; then
  [[ -n "$landing" && -r "$landing/S126_option_a.diff" ]] || fail "la needs the landing dir's S126_option_a.diff"
  clone="$out/trees/la"
  rm -rf "$clone"
  git clone -q --no-checkout "$repo" "$clone" \
    && git -C "$clone" -c advice.detachedHead=false checkout -q f77fd16 \
    || fail "clone la"
  rmdir "$clone/tests/doctest" 2> /dev/null
  cp -a "$repo/tests/doctest" "$clone/tests/doctest" && rm -f "$clone/tests/doctest/.git"
  for d in S126_landing.diff S126_option_a.diff; do
    git -C "$clone" apply --index "$landing/$d" || fail "$d does not apply to la"
  done
  echo "# tree la: f77fd16 with S126_landing.diff S126_option_a.diff; $(cd "$landing" && sha256sum S126_landing.diff S126_option_a.diff | awk '{print substr($1,1,12)}' | tr '\n' ' ')"
  tree_dir[la]="$clone"
  for c in "${configs[@]}"; do
    b="$out/build/la-$c"
    # shellcheck disable=SC2046
    { nice -n 19 cmake -S "$clone" -B "$b" $(cfg_args "$c") > "$raw/la-$c.configure.log" 2>&1 \
        && nice -n 19 cmake --build "$b" --target test_tuner_gradient -j"$jobs_n" > "$raw/la-$c.build.log" 2>&1; } \
      || fail "build la $c ($raw/la-$c.build.log)"
    nice -n 19 ctest --test-dir "$b" --show-only=json-v1 > "$raw/la-$c.ctest.json" 2> /dev/null
    for n in 1 2; do
      log="$raw/la-$c.run$n.log"
      echo "LOAD-BEFORE $(cat /proc/loadavg)" > "$log"
      nice -n 19 ctest --test-dir "$b" -V --no-tests=error -R '^test_tuner_gradient$' >> "$log" 2>&1
      echo "CTEST-EXIT $?" >> "$log"
      echo "LOAD-AFTER $(cat /proc/loadavg)" >> "$log"
    done
    echo "built la $c: $(grep -h 'test_tuner_gradient \.*' "$raw/la-$c".run*.log | sed 's/  */ /g' | tr '\n' ';')"
  done
  running=0
  for c in "${configs[@]}"; do
    run_variant la "$c" base "" "" dist &
    running=$((running + 1))
    if ((running >= jobs_n)); then
      wait -n
      running=$((running - 1))
    fi
  done
  wait
  bad="$(grep -l 'BUILD-FAILED' "$raw"/v/la-*/summary.txt 2> /dev/null | tr '\n' ' ')"
  [[ -z "$bad" ]] || fail "la variant builds: $bad"
  missing="$(grep -L 'VARIANT-END' "$raw"/v/la-*/summary.txt 2> /dev/null | tr '\n' ' ')"
  [[ -z "$missing" ]] || fail "la variants that did not end: $missing"
  echo "la: $(ls -d "$raw"/v/la-*/ | wc -l) base variants built and run"
fi
if [[ -d "$out/trees/la" ]]; then
  tree_dir[la]="$out/trees/la"
  trees+=(la)
fi

# ---------------------------------------------------------------- clamp
clamp_tree()
{
  local t="$1" tree="${tree_dir[$1]}" d="$raw/s083/$1" lib="$out/build/$1-gR/src/libchesso_engine_trace.a"
  local form
  mkdir -p "$d/scratch"
  {
    python3 "$here/S407_v3_s083.py" "$tree" "$d/S083_forms.cpp" || { echo "S083-FAILED copy"; return; }
    # S083's header's recipe, from the tree's root, with its gR build's library.
    for src in adocs/data/S083_tuner_preconditions.cpp "$d/S083_forms.cpp"; do
      local bin="$d/s083_orig"
      [[ "$src" == "$d/S083_forms.cpp" ]] && bin="$d/s083_forms"
      (cd "$tree" && nice -n 19 g++ -O2 -std=gnu++20 -march=native -DCHESSO_TRACE -I src -I tools -I tests \
        "$src" "$lib" -lpthread -o "$bin") || { echo "S083-FAILED build $src"; return; }
    done
    (cd "$tree" && nice -n 19 "$d/s083_orig" clamp "$d/scratch") > "$d/orig.txt" 2>&1
    echo "EXIT $?" >> "$d/orig.txt"
    for form in case d3 rd; do
      (cd "$tree" && S407_FORM="$form" nice -n 19 "$d/s083_forms" clamp "$d/scratch") > "$d/$form.txt" 2>&1
      echo "EXIT $?" >> "$d/$form.txt"
    done
    echo "S083-END"
  } > "$d/summary.txt" 2>&1
}
if [[ "$phases" == *" clamp "* ]]; then
  for t in "${trees[@]}"; do
    clamp_tree "$t" &
  done
  wait
  bad="$(grep -l 'S083-FAILED' "$raw"/s083/*/summary.txt 2> /dev/null | tr '\n' ' ')"
  [[ -z "$bad" ]] || fail "clamp: $bad"
  for t in "${trees[@]}"; do
    echo "clamp $t: $(grep -h '^clamp:' "$raw/s083/$t/orig.txt" | tail -n 1) | d3: $(grep -h '^clamp:' "$raw/s083/$t/d3.txt" | tail -n 1) | rd: $(grep -h '^clamp:' "$raw/s083/$t/rd.txt" | tail -n 1)"
  done
fi

# ---------------------------------------------------------------- push80
if [[ "$phases" == *" push80 "* ]]; then
  running=0
  for t in land la a3; do
    [[ -n "${tree_dir[$t]:-}" ]] || continue
    for c in "${configs[@]}"; do
      d="$raw/v/$t-$c-base"
      [[ -x "$d/probe" ]] || fail "no probe in $d"
      { (cd "${tree_dir[$t]}" && S407_CASE=clamp S407_CLAMP_PUSH=80 nice -n 19 "$d/probe" '-tc=S407 distribution') > "$d/dist_clamp80.txt" 2>&1
        echo "push80 $t $c: exit $?"; } &
      running=$((running + 1))
      if ((running >= jobs_n)); then
        wait -n
        running=$((running - 1))
      fi
    done
  done
  wait
fi

# ---------------------------------------------------------------- reruns
if [[ "$phases" == *" reruns "* ]]; then
  for t in "${trees[@]}"; do
    for c in "${configs[@]}"; do
      b="$out/build/$t-$c"
      [[ -d "$b" ]] || continue
      for n in 1 2; do
        log="$raw/$t-$c.run$n.log"
        echo "LOAD-BEFORE $(cat /proc/loadavg)" > "$log"
        nice -n 19 ctest --test-dir "$b" -V --no-tests=error -R '^test_tuner_gradient$' >> "$log" 2>&1
        echo "CTEST-EXIT $?" >> "$log"
        echo "LOAD-AFTER $(cat /proc/loadavg)" >> "$log"
      done
      echo "rerun $t $c: $(grep -h 'test_tuner_gradient \.*' "$raw/$t-$c".run*.log | sed 's/  */ /g' | tr '\n' ';')"
    done
  done
fi

marked=1
echo "S407-V3-DONE"
