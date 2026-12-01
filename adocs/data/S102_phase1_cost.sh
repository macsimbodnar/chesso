#!/usr/bin/env bash
# S102's phase 1, 2026-11-11: what the landed outposts and space cost the
# search once every part is live, in instructions (INV-4, DEC-351), and the
# code form of reach, DEC-351 Q2's pick on cost: set-wise, as landed, or a loop
# over the knights. adocs/data/S102_phase1_cost.patch runs the landed
# functions -- outpost_terms(), the pass's space block, space_pieces_term() --
# with every part on and forced non-zero weights into an asm barrier while the
# score stays the landing's (DEC-047's forced-weight method, S124_phase1_cost.sh's
# form). Instructions only, from tools/perf_counters; no cycle, wall or nps
# figure is read. Never a candidate: the patch goes onto a scratch copy of the
# working tree.
#
#   adocs/data/S102_phase1_cost.sh        # OUT defaults to .tuning/s102/cost1
#   JOBS=6 NICE=15 adocs/data/S102_phase1_cost.sh   # the defaults
#
# Six binaries, Release, `--target chesso`: base (the landing), set
# (-DS102_SINK=1, every outpost part, reach set-wise), loop (=2, reach a loop),
# space (=4), set_space (=5) and loop_space (=6). Each must read bench 4707943
# and base's bench 16 before any count. Five interleaved runs of each command;
# the first is printed, the spread beside it. Ends S102-COST1-DONE or
# S102-COST1-FAILED.
set -uo pipefail

root="$(git rev-parse --show-toplevel)"
OUT="${OUT:-$root/.tuning/s102/cost1}"
JOBS="${JOBS:-6}"
NICE="${NICE:-15}"
patch="$root/adocs/data/S102_phase1_cost.patch"
fail() { echo "$*"; echo S102-COST1-FAILED; exit 1; }
names=(base set loop space set_space loop_space)
bits=("" 1 2 4 5 6)

rm -rf "$OUT/src_tree" && mkdir -p "$OUT/src_tree" || fail "cannot make $OUT"
# The doctest submodule is one gitlink entry, a directory, copied whole below.
(cd "$root" && git ls-files --cached --others --exclude-standard -z |
  grep -zv '^tests/doctest$' |
  xargs -0 -I{} cp --parents {} "$OUT/src_tree/") || fail "copy"
cp -r "$root/tests/doctest/." "$OUT/src_tree/tests/doctest/" || fail "doctest"
(cd "$OUT/src_tree" && patch -p1 < "$patch") > "$OUT/patch.log" || fail "patch"

for i in "${!names[@]}"; do
  n="${names[$i]}"
  b="${bits[$i]}"
  cmake -S "$OUT/src_tree" -B "$OUT/build-$n" -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_CXX_COMPILER_LAUNCHER=ccache "-DCMAKE_CXX_FLAGS=${b:+-DS102_SINK=$b}" \
    > "$OUT/cfg_$n.log" 2>&1 &&
    nice -n "$NICE" cmake --build "$OUT/build-$n" -j"$JOBS" --target chesso \
      > "$OUT/build_$n.log" 2>&1 || fail "build $n"
done
nice -n "$NICE" cmake --build "$OUT/build-base" -j"$JOBS" --target perf_counters \
  > "$OUT/build_pc.log" 2>&1 || fail "build perf_counters"
pc="$OUT/build-base/tools/perf_counters"

base16=""
for n in "${names[@]}"; do
  n1=$(nice -n "$NICE" "$OUT/build-$n/src/chesso" bench 2>&1 | tail -1 | awk '{print $1}')
  n16=$(nice -n "$NICE" "$OUT/build-$n/src/chesso" bench 16 2>&1 | tail -1 | awk '{print $1}')
  echo "$n bench $n1 bench16 $n16"
  [ -z "$base16" ] && base16="$n16"
  [ "$n1" = 4707943 ] && [ "$n16" = "$base16" ] || fail "$n moved a node count"
done

rm -f "$OUT"/pc_*.txt
for i in 1 2 3 4 5; do
  for n in "${names[@]}"; do
    nice -n "$NICE" "$pc" -o "$OUT/pc_${n}_1.txt" -- "$OUT/build-$n/src/chesso" bench > /dev/null 2>&1 || fail "run"
    nice -n "$NICE" "$pc" -o "$OUT/pc_${n}_16.txt" -- "$OUT/build-$n/src/chesso" bench 16 > /dev/null 2>&1 || fail "run"
  done
done

python3 - "$OUT" "${names[@]}" <<'EOF' || fail "read"
import sys
out, names = sys.argv[1], sys.argv[2:]
def runs(b, w):
    return [int(l.split()[2]) for l in open(f"{out}/pc_{b}_{w}.txt")]
for w, name in (("1", "bench"), ("16", "bench 16")):
    base = runs("base", w)
    print(f"{name}: base {base[0]} (spread {max(base) - min(base)})")
    for b in names[1:]:
        r = runs(b, w)
        print(f"  {b:10s} {r[0]} (spread {max(r) - min(r)})  {100 * (r[0] / base[0] - 1):+.3f} %")
    s, l = runs("set", w)[0], runs("loop", w)[0]
    print(f"  loop against set: {100 * (l / s - 1):+.3f} %")
EOF
echo S102-COST1-DONE
