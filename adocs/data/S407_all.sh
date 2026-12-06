#!/usr/bin/env bash
# S407's whole reading, from a clean checkout, into a scratch directory.
#
#   adocs/data/S407_all.sh [outdir] [S126 landing dir]
#
# outdir defaults to .tuning/s407/all under the checkout (gitignored; never
# under src/, tests/, tools/ or cmake/, which tools/gate.sh refuses untracked
# files in). The landing dir holds S126_landing.diff, S126_option_a3.diff and
# S126_flat_scope.diff (on the workstation, .tuning/coord/S126/landing/ of the
# main checkout, read-only); without it the S126 trees are skipped and said to
# be. Steps, each a script beside this one:
#
#   1. S407_readings.sh on this checkout: Release and Debug, three runs each
#   2. two scratch clones of this repository at f77fd16 (the diffs' base), the
#      landing diff applied to one and all three diffs, in order, to the other;
#      S407_readings.sh on each
#   3. S407_flags.sh on this checkout, every variant, the probe's distribution
#      for the factor, gradient and clamp cases where a variant asks for it
#   4. S407_flags.sh on each S126 tree: R0, R1_contract_off, D0 and D2_O2, the
#      clamp case's push the tree's own (40 on the landing, 60 with a3)
#   5. S407_mechanism.sh on this checkout's R0 and D0: column 484, the column
#      the Debug build reads red, and 435, the Release build's worst; then on
#      the landing tree's R0 and D0, column 1132 of the gradient case and 1163
#      of the clamp case (push 40), the two columns it reads red in every build
#   6. S407_distribution.py over every distribution
#
# Writes <outdir>/S407_{readings,flags,mechanism,distribution}.txt, each with
# the commands that made it; S407 copied them into adocs/data/. Ends on
# S407-ALL-DONE or S407-ALL-FAILED. Nothing is a timing. The base check of
# step 2 -- that f77fd16 and this checkout's HEAD hold the same src/,
# tests/test_tuner_gradient.cpp and tools/tuner* -- is printed, not assumed.
set -uo pipefail

marked=0
trap 'if ((marked == 0)); then echo "S407-ALL-FAILED: exited before reporting"; fi' EXIT
fail()
{
  marked=1
  echo "S407-ALL-FAILED: $*"
  exit 1
}

here="${BASH_SOURCE[0]}"
[[ "$here" == */* ]] && here="${here%/*}" || here="."
here="$(cd "$here" && pwd)"
repo="$(cd "$here/../.." && pwd)"
out="${1:-$repo/.tuning/s407/all}"
landing="${2:-}"
mkdir -p "$out" || fail "cannot create $out"
out="$(cd "$out" && pwd)"
base=f77fd16

stamp() { echo "# $(date '+%F %T %Z'), $(git -C "$repo" rev-parse --short=12 HEAD), $(c++ --version | head -n 1)"; }

# 1 and 2: the readings.
{
  stamp
  echo "# adocs/data/S407_readings.sh $repo $out/head"
  bash "$here/S407_readings.sh" "$repo" "$out/head" Release Debug
} > "$out/S407_readings.txt" 2>&1
grep -q '^S407-READINGS-DONE' "$out/S407_readings.txt" || fail "readings on $repo"

trees=()
if [[ -n "$landing" && -r "$landing/S126_landing.diff" ]]; then
  {
    echo
    echo "# the base: git diff --stat $base HEAD -- src tests/test_tuner_gradient.cpp 'tools/tuner*' (empty when equal)"
    git -C "$repo" diff --stat "$base" HEAD -- src tests/test_tuner_gradient.cpp 'tools/tuner*'
    echo "# rc $? ; the rest of tests/ and tools/ that differ (scripts and their registration, read by no C++ test):"
    git -C "$repo" diff --stat "$base" HEAD -- tests tools cmake CMakeLists.txt | tail -n 20
    echo "# the diffs, sha256:"
    (cd "$landing" && sha256sum S126_landing.diff S126_option_a3.diff S126_flat_scope.diff)
  } >> "$out/S407_readings.txt" 2>&1
  for t in land a3; do
    clone="$out/trees/$t"
    rm -rf "$clone"
    mkdir -p "$out/trees"
    git clone -q --no-checkout "$repo" "$clone" && git -C "$clone" -c advice.detachedHead=false checkout -q "$base" \
      || fail "clone $t"
    # The doctest submodule's files, from this checkout (the same gitlink at both shas).
    rmdir "$clone/tests/doctest" 2> /dev/null
    cp -a "$repo/tests/doctest" "$clone/tests/doctest" && rm -f "$clone/tests/doctest/.git"
    diffs=(S126_landing.diff)
    [[ "$t" == a3 ]] && diffs+=(S126_option_a3.diff S126_flat_scope.diff)
    for d in "${diffs[@]}"; do
      git -C "$clone" apply --check --index "$landing/$d" 2> /dev/null && git -C "$clone" apply --index "$landing/$d" 2> /dev/null \
        || fail "$d does not apply to $t"
    done
    {
      echo
      echo "# tree $t: $base with ${diffs[*]} applied whole (git apply --index, no conflict); src/ tests/ tools/ diff sha256:"
      git -C "$clone" diff --cached "$base" -- src tests tools | sha256sum
      echo "# adocs/data/S407_readings.sh $clone $out/$t"
      bash "$here/S407_readings.sh" "$clone" "$out/$t" Release Debug
    } >> "$out/S407_readings.txt" 2>&1
    grep -q "^tree $clone" "$out/S407_readings.txt" || fail "readings on $t"
    trees+=("$t")
  done
  [[ "$(grep -c '^S407-READINGS-DONE' "$out/S407_readings.txt")" == 3 ]] || fail "readings on the S126 trees"
else
  echo "# no S126 landing dir given or readable ('$landing'): the S126 trees are not read" >> "$out/S407_readings.txt"
fi

# 3 and 4: one flag at a time.
{
  stamp
  echo "# RELEASE_DIR=$out/head/Release DEBUG_DIR=$out/head/Debug DIST_CASES='factor gradient clamp' CLAMP_PUSH=50 adocs/data/S407_flags.sh $repo $out/flags-head"
  RELEASE_DIR="$out/head/Release" DEBUG_DIR="$out/head/Debug" DIST_CASES='factor gradient clamp' CLAMP_PUSH=50 \
    bash "$here/S407_flags.sh" "$repo" "$out/flags-head"
  for t in "${trees[@]}"; do
    push=40
    [[ "$t" == a3 ]] && push=60
    echo
    echo "# tree $t: RELEASE_DIR=$out/$t/Release DEBUG_DIR=$out/$t/Debug DIST_CASES='factor gradient clamp' CLAMP_PUSH=$push adocs/data/S407_flags.sh $out/trees/$t $out/flags-$t R0 R1_contract_off D0 D2_O2"
    RELEASE_DIR="$out/$t/Release" DEBUG_DIR="$out/$t/Debug" DIST_CASES='factor gradient clamp' CLAMP_PUSH=$push \
      bash "$here/S407_flags.sh" "$out/trees/$t" "$out/flags-$t" R0 R1_contract_off D0 D2_O2
  done
} > "$out/S407_flags.txt" 2>&1
[[ "$(grep -c '^S407-FLAGS-DONE' "$out/S407_flags.txt")" == $((1 + ${#trees[@]})) ]] || fail "flags"

# 5: the mechanism.
{
  stamp
  echo "# adocs/data/S407_mechanism.sh $repo $out/flags-head 484 435"
  bash "$here/S407_mechanism.sh" "$repo" "$out/flags-head" 484 435
  if [[ " ${trees[*]} " == *" land "* ]]; then
    echo
    echo "# S407_CASE=gradient S407_CLAMP_PUSH=40 adocs/data/S407_mechanism.sh $out/trees/land $out/flags-land 1132"
    S407_CASE=gradient S407_CLAMP_PUSH=40 bash "$here/S407_mechanism.sh" "$out/trees/land" "$out/flags-land" 1132
    echo
    echo "# S407_CASE=clamp S407_CLAMP_PUSH=40 adocs/data/S407_mechanism.sh $out/trees/land $out/flags-land 1163"
    S407_CASE=clamp S407_CLAMP_PUSH=40 bash "$here/S407_mechanism.sh" "$out/trees/land" "$out/flags-land" 1163
  fi
} > "$out/S407_mechanism.txt" 2>&1
mechanisms=1
[[ " ${trees[*]} " == *" land "* ]] && mechanisms=3
[[ "$(grep -c '^S407-MECHANISM-DONE' "$out/S407_mechanism.txt")" == "$mechanisms" ]] || fail "mechanism"

# 6: the distributions.
{
  stamp
  for c in factor gradient clamp; do
    args=()
    for v in R0 D0 R1_contract_off D2_O2 P1_O2_contract_off R4_no_march R8_O0 R13_no_fma; do
      [[ -f "$out/flags-head/$v/dist_$c.txt" ]] && args+=("head-$v=$out/flags-head/$v/dist_$c.txt")
    done
    echo
    echo "##### case $c, this checkout: adocs/data/S407_distribution.py ${args[*]##*=}"
    python3 "$here/S407_distribution.py" "${args[@]}"
    for t in "${trees[@]}"; do
      args=()
      for v in R0 D0 R1_contract_off D2_O2; do
        [[ -f "$out/flags-$t/$v/dist_$c.txt" ]] && args+=("$t-$v=$out/flags-$t/$v/dist_$c.txt")
      done
      echo
      echo "##### case $c, tree $t: adocs/data/S407_distribution.py ${args[*]##*=}"
      python3 "$here/S407_distribution.py" "${args[@]}"
    done
  done
} > "$out/S407_distribution.txt" 2>&1 || fail "distribution"

marked=1
echo "S407-ALL-DONE $out"
