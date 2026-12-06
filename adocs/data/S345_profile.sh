#!/usr/bin/env bash
# S345's second profile audit, the run. Reads with adocs/data/S345_profile.py.
#
#   adocs/data/S345_profile.sh check
#   nohup adocs/data/S345_profile.sh run > .tuning/s345/profile.console 2>&1 &
#
# Run from the S345 worktree's root, with `build` (Release, native, padded:
# the measured build) and `build-prof` (the same configuration with
# CMAKE_CXX_FLAGS=-g) built. OUT defaults to .tuning/s345/profile, and `run`
# refuses an OUT that exists.
#
# WHAT IT TAKES, on the tree in force:
#   1. the preflight: the date, the load, the governor (read, never set), the
#      CPU, valgrind's version, the tree's commit and a clean src/; no rated
#      match playing (.tuning/coord/NO_COMPILE in the main checkout); build's
#      and build-prof's .text sections byte-identical, so the profiled code is
#      the measured code; both binaries at the history's last `Bench:` total;
#      pos11's node total the same on both;
#   2. the counters: build/tools/perf_counters, user-space instructions and
#      cycles of the engine process, on `chesso bench` and on pos11, five
#      runs each, interleaved. The only part that depends on a quiet machine,
#      and it ends on S345-COUNTERS-DONE;
#   3. the profiles: callgrind with --cache-sim=yes --branch-sim=yes on
#      build-prof's binary, `bench` and pos11 in parallel. Their counts are a
#      simulation's and do not depend on the machine's load, only their wall
#      time does;
#   4. the reading: S345_profile.py read OUT > OUT/reading.txt.
#
# pos11 is S270's, S273's and the cost scripts' fixed-depth workload: S020's
# 300 positions searched to depth 11 through one engine process,
# adocs/data/S135_cost.py's `workload`, unchanged. Its PERF_COUNTERS hook runs
# the engine under `$PERF_COUNTERS -o $PERF_OUT ENGINE`; for the profile that
# command is this script, which execs callgrind when called with -o.
#
# The last line is S345-PROFILE-DONE or S345-PROFILE-FAILED (S345-CHECK-DONE
# or -FAILED for `check`), so the run goes detached under a watcher.

if [ "${1:-}" = "-o" ]; then
     out_file=$2
     shift 2
     exec valgrind --tool=callgrind --cache-sim=yes --branch-sim=yes \
          --callgrind-out-file="$out_file" "$@" 2> "$out_file.stderr"
fi

set -u
mode=${1:-}
case "$mode" in
     check) marker=S345-CHECK ;;
     run) marker=S345-PROFILE ;;
     *) echo "usage: $0 check|run"; exit 2 ;;
esac

bench_pid=
pos_pid=
stop_children() {
     for pid in $bench_pid $pos_pid; do kill "$pid" 2> /dev/null; done
}
fail() { echo "ERROR: $*"; stop_children; echo "$marker-FAILED"; exit 1; }
trap 'echo "ERROR: signal"; stop_children; echo "$marker-FAILED"; exit 1' INT TERM HUP

root=$(git rev-parse --show-toplevel) || fail "not in a git tree"
cd "$root" || fail "cd $root"
main_checkout=$(dirname "$(git rev-parse --path-format=absolute --git-common-dir)")
out=${OUT:-$root/.tuning/s345/profile}
script=$root/adocs/data/S345_profile.sh
engine=$root/build/src/chesso
prof_engine=$root/build-prof/src/chesso
counters=$root/build/tools/perf_counters
python=python3

echo "date:      $(date '+%Y-%m-%d %H:%M:%S %Z')"
echo "loadavg:   $(cat /proc/loadavg) (nproc $(nproc))"
echo "governor:  $(cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor 2> /dev/null || echo unknown)"
echo "cpu:       $(grep -m1 'model name' /proc/cpuinfo | sed 's/.*: //')"
echo "valgrind:  $(valgrind --version)"
echo "tree:      $(git rev-parse HEAD) $(git log -1 --format=%cd --date=iso)"

[ -e "$main_checkout/.tuning/coord/NO_COMPILE" ] && fail "a rated match is playing ($main_checkout/.tuning/coord/NO_COMPILE)"
[ -z "$(git status --porcelain -- src)" ] || fail "src/ differs from HEAD"
for f in "$engine" "$prof_engine" "$counters"; do
     [ -x "$f" ] || fail "missing $f"
done
grep -q '^CMAKE_CXX_FLAGS:STRING=-g$' build-prof/CMakeCache.txt || fail "build-prof is not configured with CMAKE_CXX_FLAGS=-g"

tmp=$(mktemp -d) || fail "mktemp"
objcopy -O binary --only-section=.text "$engine" "$tmp/build.text" || fail "objcopy build"
objcopy -O binary --only-section=.text "$prof_engine" "$tmp/prof.text" || fail "objcopy build-prof"
cmp -s "$tmp/build.text" "$tmp/prof.text" || fail ".text of build and build-prof differ"
echo "text:      identical, sha256 $(sha256sum < "$tmp/build.text" | cut -c1-16), $(stat -c %s "$tmp/build.text") bytes"
rm -rf "$tmp"
echo "binaries:  build $(sha256sum < "$engine" | cut -c1-16), build-prof $(sha256sum < "$prof_engine" | cut -c1-16)"

expected=$(git log --format=%B | grep -m1 -E '^Bench: [0-9]+$' | cut -d' ' -f2)
[ -n "$expected" ] || fail "no Bench: line in the history"
for b in "$engine" "$prof_engine"; do
     got=$("$b" bench 2> /dev/null | tail -1 | cut -d' ' -f1)
     [ "$got" = "$expected" ] || fail "$b bench $got, expected $expected"
done
echo "bench:     $expected on both"
pos_build=$($python adocs/data/S135_cost.py workload "$engine" 11) || fail "pos11 on build"
pos_prof=$($python adocs/data/S135_cost.py workload "$prof_engine" 11) || fail "pos11 on build-prof"
[ "$pos_build" = "$pos_prof" ] || fail "pos11 differs: $pos_build against $pos_prof"
echo "pos11:     $pos_build (positions, nodes) on both"

if [ "$mode" = check ]; then
     echo "$marker-DONE"
     exit 0
fi

[ -e "$out" ] && fail "$out exists"
mkdir -p "$out" || fail "mkdir $out"

# The counters, five rounds of the two workloads in turn.
for k in 1 2 3 4 5; do
     "$counters" -o "$out/bench_$k.cnt" "$engine" bench > /dev/null 2>&1 || fail "counters bench $k"
     PERF_COUNTERS=$counters PERF_OUT=$out/pos11_$k.cnt \
          $python adocs/data/S135_cost.py workload "$engine" 11 > "$out/pos11_$k.nodes" || fail "counters pos11 $k"
     [ "$(cat "$out/pos11_$k.nodes")" = "$pos_build" ] || fail "pos11 round $k searched another tree"
done
for w in bench pos11; do
     for k in 1 2 3 4 5; do
          sed "s/^perf_counters/$w/" "$out/${w}_$k.cnt"
     done
done > "$out/counters.tsv"
echo "loadavg after the counters: $(cat /proc/loadavg)"
echo "S345-COUNTERS-DONE $(date '+%Y-%m-%d %H:%M:%S %Z')"

# The profiles, in parallel; each process's PID from $!.
valgrind --tool=callgrind --cache-sim=yes --branch-sim=yes \
     --callgrind-out-file="$out/bench.cg" "$prof_engine" bench \
     > "$out/bench.cg.stdout" 2> "$out/bench.cg.stderr" &
bench_pid=$!
PERF_COUNTERS=$script PERF_OUT=$out/pos11.cg \
     $python adocs/data/S135_cost.py workload "$prof_engine" 11 > "$out/pos11.cg.nodes" &
pos_pid=$!
echo "callgrind: bench pid $bench_pid, pos11 pid $pos_pid, started $(date '+%H:%M:%S')"
wait "$bench_pid" || fail "callgrind bench"
echo "callgrind bench done $(date '+%H:%M:%S')"
wait "$pos_pid" || fail "callgrind pos11"
echo "callgrind pos11 done $(date '+%H:%M:%S')"
[ "$(tail -1 "$out/bench.cg.stdout" | cut -d' ' -f1)" = "$expected" ] || fail "bench under callgrind searched another tree"
[ "$(cat "$out/pos11.cg.nodes")" = "$pos_build" ] || fail "pos11 under callgrind searched another tree"

$python adocs/data/S345_profile.py read "$out" > "$out/reading.txt" || fail "reading"
echo "loadavg:   $(cat /proc/loadavg)"
echo "$marker-DONE $(date '+%Y-%m-%d %H:%M:%S %Z')"
