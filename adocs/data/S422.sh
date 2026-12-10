#!/bin/bash
# S422 (2026-12-10): the readings behind the row-by-row difference in
# tests/test_tuner_gradient.cpp, on one tree in the five configurations S407
# read (adocs/data/S407_v2.sh's cfg_args, without ccache):
#
#   gR  GCC Release (-O3 -march=native), what the commit gate builds
#   gD  GCC Debug (-O0)
#   gP  GCC Release, CHESSO_ARCH=portable (x86-64-v2, no FMA in the ISA)
#   cR  clang-22 Release, libc++, Ninja
#   cD  clang-22 Debug, libc++, Ninja
#
#   adocs/data/S422.sh <tree> <outdir> [phases]
#
# <tree> is a checkout whose working tree holds the change; <outdir> is
# scratch, outside every checkout's tracked paths. phases, in order, default
# all: builds probe mutants s083 pair.
#   builds   configure <outdir>/b/<c> from <tree>, build test_tuner_gradient,
#            run its main ctest entry twice: raw/build-<c>.run<n>.log
#   probe    adocs/data/S422_probe.cpp compiled with each build's own test
#            command (S422_xbuild.py), its two cases per setting, from <tree>:
#            raw/v/head-<c>-base/dist_<case>.txt, raw/mean/<c>-<case>.txt
#   mutants  per mutant a clone of <tree>'s HEAD under <outdir>/m/<m>, the
#            tree's uncommitted diff applied, S422_mutant.py's edit, each
#            configuration built there and its main entry run from the clone:
#            m1 and m2 in all five, m3 in gR (raw/m/<m>-<c>.log)
#   s083     adocs/data/S083_tuner_preconditions.cpp clamp, built by its
#            header's line against b/gR's trace library, run from <tree>
#   pair     adocs/data/S124_factor_gradient_rows.cpp as it is, and a scratch
#            copy whose case_check() takes the row-by-row difference, both by
#            its header's line against b/gR's library
# Each phase ends with a line; the run ends with S422-DONE or S422-FAILED.
set -u
tree="$(cd "$1" && pwd)"
out="$(mkdir -p "$2" && cd "$2" && pwd)"
phases=" ${3:-builds probe mutants s083 pair} "
here="$tree/adocs/data"
raw="$out/raw"
mkdir -p "$raw" "$out/tmp"
export TMPDIR="$out/tmp"
jobs_n=12

fail() { echo "S422-FAILED: $*"; exit 1; }
nocompile() { [[ -e /home/max/ws/chesso/.tuning/coord/NO_COMPILE ]] && fail "NO_COMPILE is set"; return 0; }

echo "# $(date '+%F %T %Z') S422 on $tree at $(git -C "$tree" rev-parse --short=12 HEAD), $(git -C "$tree" status --porcelain | wc -l) status lines"
echo "# $(c++ --version | head -n 1); $(clang++-22 --version | head -n 1); load $(cut -d' ' -f1-3 /proc/loadavg); $(nproc) cores"

configs=(gR gD gP cR cD)
clang_args="-G Ninja -DCMAKE_C_COMPILER=clang-22 -DCMAKE_CXX_COMPILER=clang++-22 -DCMAKE_CXX_FLAGS=-stdlib=libc++ -DCMAKE_EXE_LINKER_FLAGS=-stdlib=libc++"
cfg_args()
{
  case "$1" in
    gR) echo "-DCMAKE_BUILD_TYPE=Release" ;;
    gD) echo "-DCMAKE_BUILD_TYPE=Debug" ;;
    gP) echo "-DCMAKE_BUILD_TYPE=Release -DCHESSO_ARCH=portable" ;;
    cR) echo "$clang_args -DCMAKE_BUILD_TYPE=Release" ;;
    cD) echo "$clang_args -DCMAKE_BUILD_TYPE=Debug" ;;
  esac
}

# build_and_run SRC BUILD LOG RUNS
build_and_run()
{
  local src="$1" b="$2" log="$3" runs="$4" n
  nocompile
  { [[ -f "$b/CMakeCache.txt" ]] || cmake -S "$src" -B "$b" $(cfg_args "$c") > "$log.configure" 2>&1; } \
    && cmake --build "$b" --target test_tuner_gradient -j"$jobs_n" > "$log.build" 2>&1 \
    || fail "build $b ($log.build)"
  for ((n = 1; n <= runs; ++n)); do
    { echo "LOAD-BEFORE $(cat /proc/loadavg)"
      ctest --test-dir "$b" -V --no-tests=error -R '^test_tuner_gradient$' 2>&1
      echo "CTEST-EXIT $?"
      echo "LOAD-AFTER $(cat /proc/loadavg)"; } > "$log.run$n.log"
  done
}

worsts()
{
  grep -hE 'MESSAGE: (worst relative|endgame factor|clamp case|group|planted at)|ERROR:|values:|assertions:|CTEST-EXIT' "$1" \
    | sed -e 's/^[0-9]*: //' -e 's|^.*/tests/test_tuner_gradient.cpp:[0-9]*: ||' | tr '\n' '|'
}

if [[ "$phases" == *" builds "* ]]; then
  for c in "${configs[@]}"; do
    build_and_run "$tree" "$out/b/$c" "$raw/build-$c" 2
    for n in 1 2; do echo "build $c run$n: $(worsts "$raw/build-$c.run$n.log")"; done
  done
  echo "phase builds done"
fi

if [[ "$phases" == *" probe "* ]]; then
  push="$(grep -oE 'constexpr double CLAMP_PUSH = [0-9.]+' "$tree/tests/test_tuner_gradient.cpp" | awk '{print $NF}')"
  [[ -n "$push" ]] || fail "no CLAMP_PUSH in the tree's test file"
  for c in "${configs[@]}"; do
    nocompile
    python3 -I -B "$here/S422_xbuild.py" "$out/b/$c" "$here/S422_probe.cpp" "$out/probe/$c/probe" \
      > "$raw/probe-$c.build.log" 2>&1 || fail "probe build $c ($raw/probe-$c.build.log)"
    mkdir -p "$raw/v/head-$c-base" "$raw/mean"
    for k in factor gradient clamp group; do
      (cd "$tree" && S422_CASE=$k S422_CLAMP_PUSH=$push "$out/probe/$c/probe" '-tc=S422 distribution') \
        > "$raw/v/head-$c-base/dist_$k.txt" 2>&1
      (cd "$tree" && S422_CASE=$k S422_CLAMP_PUSH=$push "$out/probe/$c/probe" '-tc=S422 mean') \
        > "$raw/mean/$c-$k.txt" 2>&1
      echo "probe $c $k: $(grep -h '^DIST-TAIL' "$raw/v/head-$c-base/dist_$k.txt") | $(grep -h '^MEAN' "$raw/mean/$c-$k.txt") | $(grep -h 'Status:' "$raw/v/head-$c-base/dist_$k.txt" "$raw/mean/$c-$k.txt" | tr '\n' ' ')"
    done
  done
  echo "phase probe done (CLAMP_PUSH $push)"
fi

if [[ "$phases" == *" mutants "* ]]; then
  mkdir -p "$raw/m"
  git -C "$tree" diff HEAD --binary > "$out/tree.diff" || fail "tree diff"
  for m in m1 m2 m3; do
    clone="$out/m/$m/tree"
    rm -rf "$clone"
    mkdir -p "$out/m/$m"
    git clone -q --no-hardlinks "$tree" "$clone" || fail "clone $m"
    git -C "$clone" config submodule.tests/doctest.url /home/max/ws/chesso/tests/doctest
    git -C "$clone" -c protocol.file.allow=always submodule update --init -q || fail "submodule $m"
    if [[ -s "$out/tree.diff" ]]; then git -C "$clone" apply "$out/tree.diff" || fail "diff into $m"; fi
    python3 -I -B "$here/S422_mutant.py" "$clone" "$m" || fail "mutant $m"
    mconfigs=("${configs[@]}")
    [[ "$m" == m3 ]] && mconfigs=(gR)
    for c in "${mconfigs[@]}"; do
      build_and_run "$clone" "$out/m/$m/b/$c" "$raw/m/$m-$c" 1
      echo "mutant $m $c: $(worsts "$raw/m/$m-$c.run1.log")"
    done
  done
  echo "phase mutants done"
fi

if [[ "$phases" == *" s083 "* ]]; then
  nocompile
  (cd "$tree" && g++ -O2 -std=gnu++20 -march=native -DCHESSO_TRACE -I src -I tools -I tests \
      adocs/data/S083_tuner_preconditions.cpp "$out/b/gR/src/libchesso_engine_trace.a" -lpthread \
      -o "$out/S083_tuner_preconditions") || fail "S083 build"
  mkdir -p "$out/s083tmp"
  (cd "$tree" && "$out/S083_tuner_preconditions" clamp "$out/s083tmp") > "$raw/s083.txt" 2>&1
  echo "EXIT $?" >> "$raw/s083.txt"
  echo "s083: $(grep -E '^clamp: the rule|^clamp: no push|^EXIT' "$raw/s083.txt" | tr '\n' ' ')"
  echo "phase s083 done"
fi

if [[ "$phases" == *" pair "* ]]; then
  nocompile
  pair_build() {
    (cd "$tree" && g++ -O2 -std=gnu++20 -march=native -DCHESSO_TRACE -I src -I tools -I tests \
        -isystem tests/doctest/doctest -isystem tests/third_party/nlohmann "$1" \
        "$out/b/gR/src/libchesso_engine_trace.a" -lpthread -o "$2")
  }
  pair_build adocs/data/S124_factor_gradient_rows.cpp "$out/pair_keep" || fail "pair build"
  python3 -I -B - "$tree/adocs/data/S124_factor_gradient_rows.cpp" "$out/pair_rd.cpp" <<'PY' || fail "pair copy"
import sys
src = open(sys.argv[1]).read()
old = """    params[p] = saved + h;
    const double up = tuner_trace::error_range(
        model, data, params.data(), 1.0, index, 0, index.size(), 1, target);
    params[p] = saved - h;
    const double down = tuner_trace::error_range(
        model, data, params.data(), 1.0, index, 0, index.size(), 1, target);
    params[p] = saved;
    const double n = (up - down) / (2.0 * h);
"""
new = """    // S422 scratch copy: the row-by-row difference.
    const auto res = [&]() {
      std::vector<double> r(index.size());
      for (size_t i = 0; i < index.size(); ++i) {
        r[i] = target[index[i]] - tuner_trace::sigmoid(
                   tuner_trace::score(model, data, index[i], params.data()), 1.0);
      }
      return r;
    };
    params[p] = saved + h;
    const std::vector<double> ru = res();
    params[p] = saved - h;
    const std::vector<double> rd = res();
    params[p] = saved;
    double sum = 0.0;
    for (size_t i = 0; i < ru.size(); ++i) { sum += (ru[i] - rd[i]) * (ru[i] + rd[i]); }
    const double n = sum / static_cast<double>(index.size()) / (2.0 * h);
"""
if src.count(old) != 1:
    sys.exit(f"S422-PAIR-COPY: case_check's difference matches {src.count(old)} times")
open(sys.argv[2], "w").write(src.replace(old, new))
PY
  pair_build "$out/pair_rd.cpp" "$out/pair_rd" || fail "pair copy build"
  (cd "$out" && ./pair_keep) > "$raw/pair_keep.txt" 2>&1; echo "EXIT $?" >> "$raw/pair_keep.txt"
  (cd "$out" && ./pair_rd) > "$raw/pair_rd.txt" 2>&1; echo "EXIT $?" >> "$raw/pair_rd.txt"
  echo "pair keep: $(grep -E '^base:|^reproduces|^EXIT|Status' "$raw/pair_keep.txt" | tr '\n' ' ')"
  echo "pair rd: $(grep -E '^base:|^round|^reproduces|^EXIT|Status' "$raw/pair_rd.txt" | tr '\n' ' ')"
  echo "phase pair done"
fi

echo "S422-DONE $(date '+%F %T %Z')"
