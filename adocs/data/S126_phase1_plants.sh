#!/usr/bin/env bash
# S126's phase 1, 2026-12-01: the levels' hold (DEC-371 (3)) seen red on each
# plant and green without one, S102_phase1_plants.sh's form. Never applied to
# a delivered tree: adocs/data/S126_phase1_plants.patch goes onto a scratch
# copy of the working tree in OUT, its plant picked at run time by S126_PLANT,
# and one Release build comes out of it. tools/mutation_check.py takes mutants
# under src/ alone, so the hold's plants are here.
#
#   adocs/data/S126_phase1_plants.sh      # OUT defaults to .tuning/s126/plants
#   JOBS=6 NICE=15 adocs/data/S126_phase1_plants.sh   # the defaults
#
# The plants, S126_PLANT:
#   1  fit_step() without its hold_levels() call: the brief's plant, the
#      projection call removed
#   2  a level's move along its row's cells alone, its table's squares left
#      out: the sums still come back, the evaluation moves
#   3  the gauges left out of the joint hold, each level its own projection:
#      the levels held, the gauges walked off by the levels' moves
#   4  a tie of any scale counted as following its anchor
#   5  an endgame level held with S124's factors free or off F
#
# What each must read (red: the case fails; green: it passes):
#
#   plant  test_tuner_gradient's level case  test_tuner_groups' hold case
#   0      green                             green
#   1      red                               green  (it never calls fit_step)
#   2      red   (apart)                     red    (the move's null check)
#   3      red   (a gauge's sum)             red    (8 sums kept, not 12)
#   4      green (no tie there)              red    (7 held, not 8 refused)
#   5      green (its factors frozen at F)   red    (8 held, not 4)
#
# Plant 3's groups row was first annotated "a gauge's sum"; the run of
# 2026-12-01 read it red on the REQUIRE before, the kept count, which
# stops the case first. The red/green the script judges is unchanged.
#
# Each run's doctest tally goes to OUT/tally.txt with the first failing line,
# and each row is judged against the table. Ends S126-PLANTS-DONE when every
# row reads as the table says, S126-PLANTS-FAILED otherwise.
set -uo pipefail

root="$(git rev-parse --show-toplevel)"
OUT="${OUT:-$root/.tuning/s126/plants}"
JOBS="${JOBS:-6}"
NICE="${NICE:-15}"
patch="$root/adocs/data/S126_phase1_plants.patch"
fail() { echo "$*"; echo S126-PLANTS-FAILED; exit 1; }

[ -f "$root/tests/doctest/doctest/doctest.h" ] || fail "tests/doctest is empty: update the submodule first"
tally="$OUT/tally.txt"

rm -rf "$OUT/src_tree" && mkdir -p "$OUT/src_tree" || fail "cannot make $OUT"
# The working tree as it stands, tracked and new files alike: phase 1 is
# staged, not committed, while it is built. The doctest submodule is one
# gitlink entry, a directory, copied whole below.
(cd "$root" && git ls-files --cached --others --exclude-standard -z |
  grep -zv '^tests/doctest$' |
  xargs -0 -I{} cp --parents {} "$OUT/src_tree/") || fail "copy"
cp -r "$root/tests/doctest/." "$OUT/src_tree/tests/doctest/" || fail "doctest"
(cd "$OUT/src_tree" && patch -p1 < "$patch") > "$OUT/patch.log" || fail "patch"

cmake -S "$OUT/src_tree" -B "$OUT/build" -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_CXX_COMPILER_LAUNCHER=ccache > "$OUT/cfg.log" 2>&1 ||
  fail "configure"
nice -n "$NICE" cmake --build "$OUT/build" -j"$JOBS" --target \
  test_tuner_gradient test_tuner_groups > "$OUT/build.log" 2>&1 ||
  fail "build"

: > "$tally"
unexpected=0

gradient_case="the fit holds the eight mobility levels still under --hold-levels"
groups_case="the levels are held by projection only where all of one is free"

# One doctest run: its binary, a plant, its case, the reading the table wants.
run() {
  local bin="$1" plant="$2" cases="$3" want="$4"
  local log="$OUT/run_${bin}_p${plant}.log"
  (cd "$OUT/src_tree" && S126_PLANT="$plant" nice -n "$NICE" \
    "$OUT/build/tests/$bin" "--test-case=$cases" > "$log" 2>&1)
  local status=$?
  local got=green
  [ "$status" -ne 0 ] && got=red
  # A filter that matched nothing exits 0 over no case: never a green.
  grep -qE '^\[doctest\] test cases: +1 \|' "$log" || got="no case run"
  local verdict="as the table says"
  if [ "$got" != "$want" ]; then
    verdict="UNEXPECTED, the table says $want"
    unexpected=$((unexpected + 1))
  fi
  printf '%s plant %s: %s, %s; %s\n' "$bin" "$plant" "$got" "$verdict" \
    "$(grep -E '^\[doctest\] (test cases|assertions):' "$log" | tr -s ' ' | paste -sd' ')" >> "$tally"
  grep -m1 -E 'ERROR|CHECK\(|REQUIRE\(' "$log" | sed 's/^/    first: /' >> "$tally"
}

run test_tuner_gradient 0 "$gradient_case" green
run test_tuner_gradient 1 "$gradient_case" red
run test_tuner_gradient 2 "$gradient_case" red
run test_tuner_gradient 3 "$gradient_case" red
run test_tuner_gradient 4 "$gradient_case" green
run test_tuner_gradient 5 "$gradient_case" green

run test_tuner_groups 0 "$groups_case" green
run test_tuner_groups 1 "$groups_case" green
run test_tuner_groups 2 "$groups_case" red
run test_tuner_groups 3 "$groups_case" red
run test_tuner_groups 4 "$groups_case" red
run test_tuner_groups 5 "$groups_case" red

cat "$tally"
[ "$unexpected" -eq 0 ] || fail "$unexpected rows read other than the table"
echo S126-PLANTS-DONE
