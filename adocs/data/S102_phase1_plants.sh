#!/usr/bin/env bash
# S102's phase 1, 2026-11-11: every guard seen red on its plant and green
# without one (DEC-351 (8)), S124_phase1_plants.sh's form. Never applied to a
# delivered tree: adocs/data/S102_phase1_plants.patch goes onto a scratch copy
# of the tree in OUT, and two builds come out of it -- `plants`, Release, its
# plant picked at run time by S102_PLANT, every weight at the landing's zero,
# and `forced`, the same with -DS102_FORCED, every outpost and space weight
# off zero (values the patch writes and derives from nothing), the build the
# family's identity and the pawn table's byte are read on with a weight.
#
#   adocs/data/S102_phase1_plants.sh          # OUT defaults to .tuning/s102/plants
#   CORPUS=<corpus> adocs/data/S102_phase1_plants.sh
#   JOBS=6 NICE=15 adocs/data/S102_phase1_plants.sh   # the defaults
#
# The plants, S102_PLANT:
#   1  the outpost span without its neighbour files, the front span alone
#   2  White's rear span shifted the wrong way (a one-colour defect)
#   3  a knight jump that wraps from the h file onto the a file
#   4  Black's outpost region read as White's (a one-colour defect)
#   5  the space count stored plain, so the zero slot reads 0 (the store and
#      the decode both, src/data_structures.hpp's pawn_entry_space())
#   6  the pieces product's reader recomputes the count from the pawns and
#      ignores the entry's byte
#   7  an outpost cell traced into its neighbour's index
#   8  the outposts on the mobility site in tools/tuner_trace.hpp, their own
#      taper
#   9  the open-files product traced without its multiplier
#   10 tools/tuner_groups.hpp reads outpost.hole's column as the exchange's
#
# What each reads: test_eval_model's S102 suite (the walk), test_evaluation's
# S102 mirror suite, its pawn table cases and its colour symmetry, test_eval_trace's
# coefficient and identity cases, test_tuner_groups' partition case,
# tools/truncation_scan on the forced build over CORPUS (read in place, never
# copied; default S083's corpus), and on the forced build's chesso_engine
# library evaluate() pure (adocs/data/S124_engine_eval.cpp) against the trace
# library's and against evaluate() through the table, kept across rows and
# with each row's slot fresh (adocs/data/S102_table_eval.cpp). Each run's
# doctest tally or comparison goes to OUT/tally.txt, which adocs/data/S102_phase1_guards.txt takes. Ends
# S102-PLANTS-DONE or S102-PLANTS-FAILED.
set -uo pipefail

root="$(git rev-parse --show-toplevel)"
OUT="${OUT:-$root/.tuning/s102/plants}"
CORPUS="${CORPUS:-/home/max/ws/chesso/.tuning/s083/curve/s0/cand_6226944_s1.tsv}"
JOBS="${JOBS:-6}"
NICE="${NICE:-15}"
patch="$root/adocs/data/S102_phase1_plants.patch"
fail() { echo "$*"; echo S102-PLANTS-FAILED; exit 1; }

[ -f "$CORPUS" ] || fail "no corpus $CORPUS"
tally="$OUT/tally.txt"

rm -rf "$OUT/src_tree" && mkdir -p "$OUT/src_tree" || fail "cannot make $OUT"
# The working tree as it stands, tracked and new files alike: the landing is
# staged, not committed, while phase 1 is built. The doctest submodule is one
# gitlink entry, a directory, copied whole below.
(cd "$root" && git ls-files --cached --others --exclude-standard -z |
  grep -zv '^tests/doctest$' |
  xargs -0 -I{} cp --parents {} "$OUT/src_tree/") || fail "copy"
cp -r "$root/tests/doctest/." "$OUT/src_tree/tests/doctest/" || fail "doctest"
(cd "$OUT/src_tree" && patch -p1 < "$patch") > "$OUT/patch.log" || fail "patch"

build() {
  local name="$1" flags="$2"
  cmake -S "$OUT/src_tree" -B "$OUT/build-$name" -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_CXX_COMPILER_LAUNCHER=ccache "-DCMAKE_CXX_FLAGS=$flags" \
    > "$OUT/cfg_$name.log" 2>&1 &&
    nice -n "$NICE" cmake --build "$OUT/build-$name" -j"$JOBS" --target \
      test_eval_model test_evaluation test_eval_trace test_tuner_groups \
      truncation_scan chesso_engine chesso_engine_trace \
      > "$OUT/build_$name.log" 2>&1
}
build plants "" || fail "build plants"
build forced "-DS102_FORCED" || fail "build forced"

: > "$tally"

# One doctest run: its build, its binary, a plant, a case filter; the tally
# line and the first failing assertion's expression, if any.
run() {
  local name="$1" bin="$2" plant="$3" cases="$4"
  local log="$OUT/run_${name}_${bin}_p${plant}_$(printf '%s' "$cases" | md5sum | cut -c1-6).log"
  (cd "$root" && S102_PLANT="$plant" nice -n "$NICE" \
    "$OUT/build-$name/tests/$bin" "--test-case=$cases" > "$log" 2>&1)
  local status=$?
  printf '%s %s plant %s [%s]: exit %s, %s\n' "$name" "$bin" "$plant" "$cases" \
    "$status" "$(grep -E '^\[doctest\] (test cases|assertions):' "$log" | tr -s ' ' | paste -sd' ')" >> "$tally"
  grep -m1 -E 'ERROR|CHECK\(|REQUIRE\(' "$log" | sed 's/^/    first: /' >> "$tally"
}

walk="the engine counts the outposts and space the walk counts,the walk and the engine count the outposts and space by hand"
mirror="the outpost family's counts mirror exactly,the space family's counts mirror exactly"
zero="a pawnless structure's entry is the zero slot,a pawnless board with unequal pieces reads its space from the zero slot"
coefficient="every coefficient is the count its index names"
groups="the outpost and space parts partition their groups"
# The identity alone on the forced build: the bound case's precondition, its
# pinned rows at the bound, holds at the shipped constants and not at forced
# ones, and the bound itself is truncation_scan's on every row of CORPUS below.
identity="the trace reconstructs evaluate() exactly*"
table="a hit answers the space count from the entry's byte,a pawnless board with unequal pieces reads its space from the zero slot,the same pawns with other pieces read their own terms,a mirrored position reads the same through one table,every test position reads the same through the table"
symmetry="colour symmetry over every test position"

# The walk and the mirror at the landing's zeros: the counts are the
# collecting pass's, computed whatever the weights.
for p in 0 1 2 3 4; do run plants test_eval_model "$p" "$walk"; done
for p in 0 1 2 3 4; do run plants test_evaluation "$p" "$mirror"; done
# The zero-slot rule, read at the zeros: the byte and its decode.
for p in 0 5; do run plants test_evaluation "$p" "$zero"; done
# The trace's coefficients against the engine's counts.
for p in 0 7 9; do run plants test_eval_trace "$p" "$coefficient"; done
for p in 0 10; do run plants test_tuner_groups "$p" "$groups"; done

# With every weight off zero: the identity, the table through its byte, and
# the score's colour symmetry.
for p in 0 7 8 9; do run forced test_eval_trace "$p" "$identity"; done
for p in 0 5 6; do run forced test_evaluation "$p" "$table"; done
for p in 0 2 4; do run forced test_evaluation "$p" "$symmetry"; done

# The forced library the engine ships against the trace library, and
# through the table, kept and fresh, against its own pure form, row for row
# over CORPUS.
for lib in chesso_engine chesso_engine_trace; do
  nice -n "$NICE" g++ -std=c++20 -O2 -march=native -DNDEBUG -I "$OUT/src_tree/src" \
    "$root/adocs/data/S124_engine_eval.cpp" "$OUT/build-forced/src/lib$lib.a" \
    -lpthread -o "$OUT/eval_$lib" || fail "build eval_$lib"
done
nice -n "$NICE" g++ -std=c++20 -O2 -march=native -DNDEBUG -I "$OUT/src_tree/src" \
  "$root/adocs/data/S102_table_eval.cpp" "$OUT/build-forced/src/libchesso_engine.a" \
  -lpthread -o "$OUT/table_eval" || fail "build table_eval"

compare() {
  local what="$1" a="$2" b="$3"
  local differ
  differ=$(paste -d' ' "$a" "$b" | awk '$1 != $2' | wc -l)
  printf 'forced %s: %s rows of %s differ\n' "$what" "$differ" "$(wc -l < "$a")" >> "$tally"
}
for p in 0 5; do
  S102_PLANT="$p" nice -n "$NICE" "$OUT/eval_chesso_engine" "$CORPUS" > "$OUT/pure_p$p.txt" ||
    fail "eval_chesso_engine plant $p"
  for mode in kept fresh; do
    S102_PLANT="$p" nice -n "$NICE" "$OUT/table_eval" "$mode" "$CORPUS" > "$OUT/table_p$p.txt" ||
      fail "table_eval $mode plant $p"
    compare "chesso_engine through the table ($mode) against its pure form, plant $p" \
      "$OUT/pure_p$p.txt" "$OUT/table_p$p.txt"
  done
done
nice -n "$NICE" "$OUT/eval_chesso_engine_trace" "$CORPUS" > "$OUT/trace_p0.txt" ||
  fail "eval_chesso_engine_trace"
compare "chesso_engine against chesso_engine_trace, plant 0" "$OUT/pure_p0.txt" "$OUT/trace_p0.txt"
rm -f "$OUT"/pure_p*.txt "$OUT"/table_p*.txt "$OUT"/trace_p*.txt

# truncation_scan on the forced build: every row's identity, refused at the
# first it disagrees on.
for p in 0 7 8 9; do
  log="$OUT/scan_p$p.log"
  S102_PLANT="$p" nice -n "$NICE" "$OUT/build-forced/tools/truncation_scan" \
    --data "$CORPUS" --min 2.875 --report 20 > "$log" 2> "$log.err"
  status=$?
  printf 'forced truncation_scan plant %s: exit %s, %s\n' "$p" "$status" \
    "$(tail -1 "$log.err")" >> "$tally"
done

cat "$tally"
echo S102-PLANTS-DONE
