#!/usr/bin/env bash
#
# S152's rule for an anchor that voids a run, item 1, with TWO anchors over the forfeit rate: the run
# is read over the rest. Found by the coordinator's fast check of the manifest commit, 2026-12-02
# (DEC-383): tools/forfeit_report.py prints every breach on ONE line, `FORFEIT-RATE-EXCEEDED: A, B`,
# and `S152_reading.sh read` and `S152_gauntlet_solve.sh` both took that line as one engine, so two
# anchors over the rate voided a run the rule says is read.
#
# A fabricated rated run in rating.sh's file names, copied scripts in a sandbox tree, ordo never
# reached: every anchor is rated far from 3000, so a solve that has accepted the engines over the
# rate stops at the pre-registered "two within 200 of 3000" -- a later refusal, which shows the
# earlier ones passed. Four cases:
#   1. two over the rate, through `S152_reading.sh read gauntlet`: the solve reaches that check
#   2. the same run, `S152_gauntlet_solve.sh` alone, given both names: the same
#   3. three over the rate: void at the count, "3 engine(s) over the forfeit rate"
#   4. a manifest row whose uci name holds ", " (the split's one assumption): refused by both
#
# Needs python3 and ordo on PATH (the solve checks ordo before it reads anything); runs no engine.

set -uo pipefail

root="$(cd "$(dirname "$0")/.." && pwd)"
tmp="$(mktemp -d)"
trap '[[ -n "$tmp" && -d "$tmp" ]] && rm -rf -- "$tmp"' EXIT
failures=0
check()
{ # what, file, fixed string expected in it
  if grep -qF -- "$3" "$2"; then
    echo "ok    $1"
  else
    echo "FAIL  $1: no '$3' in:"
    sed 's/^/        /' "$2"
    failures=$((failures + 1))
  fi
}

make_tree()
{ # dir, then the manifest's uci names
  local t="$1"
  shift
  mkdir -p "$t/adocs/data" "$t/tools"
  for f in S152_reading.sh S152_gauntlet_solve.sh S152_gauntlet_reading.py S267_gauntlet_reading.py \
           S152_select.py S152_load_census.py; do
    cp -p "$root/adocs/data/$f" "$t/adocs/data/$f"
  done
  cp -p "$root/tools/ccrl_rating.py" "$root/tools/forfeit_report.py" "$t/tools/"
  : > "$t/references.tsv"
  for n in "$@"; do printf '%s\t/x/engine\t%s\tsource\ttag\t0\n' "$n" "$n" >> "$t/references.tsv"; done
}

make_run()
{ # tree, run dir, comma-free list of the engines over the rate (one per line in $3), then the names
  local t="$1" run="$2" over="$3"
  shift 3
  mkdir -p "$run"
  local names=("$@") i=0 list='<p>Computed on November 28, 2026 with Bayeselo</p>'
  : > "$run/games.pgn"
  for n in "${names[@]}"; do
    # one round, two games a pairing: the anchor White in the first, Black in the second
    if grep -qxF -- "$n" <<< "$over"; then
      printf '[Event "f"]\n[White "%s"]\n[Black "chesso-1a2b3c4"]\n[Result "0-1"]\n[Termination "time forfeit"]\n\n1. e4 0-1\n\n' "$n" >> "$run/games.pgn"
    else
      printf '[Event "f"]\n[White "%s"]\n[Black "chesso-1a2b3c4"]\n[Result "1/2-1/2"]\n[Termination "normal"]\n\n1. e4 1/2-1/2\n\n' "$n" >> "$run/games.pgn"
    fi
    printf '[Event "f"]\n[White "chesso-1a2b3c4"]\n[Black "%s"]\n[Result "1/2-1/2"]\n[Termination "normal"]\n\n1. e4 1/2-1/2\n\n' "$n" >> "$run/games.pgn"
    list+="<tr><td>$n 64-bit</td><td>$((2100 + 50 * i))</td><td>+12</td><td>-12</td></tr>"
    i=$((i + 1))
  done
  echo "$list" > "$run/ccrl_list.html"
  echo "fastchess log, nothing broken" > "$run/fastchess.log"
  local IFS=' '
  printf 'opponents   %s\ntc 10+0.2  hash 128MB  concurrency 12 of 12 cores\nrounds 1  -> %d games\n' \
    "${names[*]}" $((2 * ${#names[@]})) > "$run/report.txt"
  "$t/tools/forfeit_report.py" "$run/games.pgn" --max-pct 1.0 > "$run/forfeits.txt" 2>&1
  # A census of one block taken now, the run launched a second later: it stands.
  python3 -I "$t/adocs/data/S152_load_census.py" log --out "$run.census" --run $$ --watcher $$
  printf 'launched    %s fabricated\npins        head=1a2b3c4 bench=1\n' "$(($(date +%s) + 1))" > "$run/preflight.txt"
  echo "RATING-RUN-DONE rated INVALID $(cd "$run" && pwd)" > "$run.console"
}

anchors=("Alpha 1.0" "Bravo 2.1" "Charlie 3.4.l64p-l" "Delta v4.0" "Echo 5.5" "Foxtrot 6.1" "Golf 7.0" "Hotel 8.2")

# 1 and 2: two over the rate, eight anchors, six left: the rule reads the rest.
make_tree "$tmp/t2" "${anchors[@]}"
make_run "$tmp/t2" "$tmp/t2/run" $'Charlie 3.4.l64p-l\nGolf 7.0' "${anchors[@]}"
check "fixture: forfeit_report puts both on one line" "$tmp/t2/run/forfeits.txt" \
  "FORFEIT-RATE-EXCEEDED: Charlie 3.4.l64p-l, Golf 7.0"
(cd "$tmp/t2" && adocs/data/S152_reading.sh read gauntlet "$tmp/t2/run" "$tmp/t2/run.console" "$tmp/t2/run.census") \
  > "$tmp/case1.txt" 2>&1
check "1. two over the rate: read passes both to the solve, which stops only at the near-mark check" \
  "$tmp/case1.txt" "S152-SOLVE-FAILED: 0 kept anchors within 200 of 3000, under the pre-registered 2: void"
"$tmp/t2/adocs/data/S152_gauntlet_solve.sh" "$tmp/t2/run" "$tmp/t2/solve2" "Charlie 3.4.l64p-l" "Golf 7.0" \
  > "$tmp/case2.txt" 2>&1
check "2. the solve alone, given both names: past the forfeit comparison to the near-mark check" \
  "$tmp/case2.txt" "S152-SOLVE-FAILED: 0 kept anchors within 200 of 3000, under the pre-registered 2: void"

# 3: three over the rate: void at the count, whatever else holds.
make_tree "$tmp/t3" "${anchors[@]}"
make_run "$tmp/t3" "$tmp/t3/run" $'Bravo 2.1\nCharlie 3.4.l64p-l\nGolf 7.0' "${anchors[@]}"
(cd "$tmp/t3" && adocs/data/S152_reading.sh read gauntlet "$tmp/t3/run" "$tmp/t3/run.console" "$tmp/t3/run.census") \
  > "$tmp/case3.txt" 2>&1
check "3. three over the rate: void at the count" "$tmp/case3.txt" \
  "3 engine(s) over the forfeit rate, or another breach; restart from zero"

# 4: a uci name holding ", " would be split in two: both scripts refuse the manifest.
comma=("Alpha 1.0" "Bravo, 2.1" "Charlie 3.4.l64p-l" "Delta v4.0" "Echo 5.5" "Foxtrot 6.1" "Golf 7.0" "Hotel 8.2")
make_tree "$tmp/t4" "${comma[@]}"
make_run "$tmp/t4" "$tmp/t4/run" $'Golf 7.0' "${comma[@]}"
(cd "$tmp/t4" && adocs/data/S152_reading.sh read gauntlet "$tmp/t4/run" "$tmp/t4/run.console" "$tmp/t4/run.census") \
  > "$tmp/case4.txt" 2>&1
check "4. read refuses a manifest name holding ', '" "$tmp/case4.txt" "holds ', '"
echo "S152-LOAD: STANDS" > "$tmp/t4/run/S152_LOAD.txt"
"$tmp/t4/adocs/data/S152_gauntlet_solve.sh" "$tmp/t4/run" "$tmp/t4/solve4" "Golf 7.0" > "$tmp/case4b.txt" 2>&1
check "4. the solve refuses a manifest name holding ', '" "$tmp/case4b.txt" "holds ', '"

echo "$failures failure(s)"
((failures == 0))
