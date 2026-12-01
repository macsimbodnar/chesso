#!/usr/bin/env bash
set -euo pipefail

# S267's gauntlet, solved by hand with one anchor left out: DEC-370 (2), the coordinator's on
# the owner's delegation, fixed before the second run's first game.
#
#   nice -n 19 adocs/data/S267_gauntlet_solve.sh <run dir | its games.pgn> <engine> <out dir>
#
#   <run dir>   rating.sh's OUT: games.pgn, fastchess.log, report.txt and the list page
#               ccrl_list.html it fetched or was handed before the first game. Read only.
#   <engine>    the uci_name of the anchor to leave out, as references.tsv spells it.
#   <out dir>   a new or empty directory, never under adocs/: the filtered PGN goes there.
#
# WHY BY HAND. rating.sh exits on RATING-RUN-INVALID before its anchor sweep, so a run it
# voids has no solve (DEC-076 (4), S088_solve.sh's precedent). DEC-370 (2): when the only
# breach is one anchor's forfeit rate over 1.0 % (DEC-075), that anchor's games are removed
# from the PGN and the sweep is solved over the others; R is their mean. This script checks
# the rule's conditions on the run's own files, refuses if any fails, and then issues the
# sweep rating.sh would have issued, command for command:
#
#   ordo -q -p <pgn> -o <out>/ordo_anchored_<i>.txt -a <list rating> -A <anchor>
#        -s 1000 -F 95 -n <the run's concurrency> -W -D
#
# with the ratings read from the run's own saved list page through tools/ccrl_rating.py,
# which reads a cache that exists and fetches nothing. A missing or empty page is refused
# here, before the tool could fetch. ordo is deterministic: S240 run 2's first solve,
# re-issued 2026-12-01, matched its saved table byte for byte.
#
# WHAT IT WRITES, in <out dir>: games.pgn (the run's PGN without the left-out engine's
# games), ccrl_list.html (the run's page, cp -p, so its date column is the run's),
# anchors.tsv (all the manifest's anchors from that page, as rating.sh would have written
# it), ordo_anchored_<i>.txt (i from 0 over the anchors kept, in manifest order) and
# report.txt, the census and the sweep's `anchored on` lines in rating.sh's own form. Those
# names are rating.sh's, so `S267_gauntlet_reading.py <out dir>` reads this directory as it
# reads a rated run, every cross-check applied. report.txt quotes the run's
# `FORFEIT-RATE-EXCEEDED` line and not the `RATING-RUN-INVALID:` marker the reader refuses
# on: this directory is the reading rule (2) allows, its conditions checked here first.
#
# THE SIDE READING, in <out dir>/side_unfiltered/: the solve rating.sh's sweep would have
# issued on the left-out anchor over the UNFILTERED PGN, its forfeited games included.
# CONTAMINATED and NOT R: it shows what was left out, and no reading takes it.
#
# Counts games, reads ordo's solves; no chess judgement.

usage="usage: S267_gauntlet_solve.sh <run dir | games.pgn> <engine to leave out> <out dir>"
fail() { echo "S267-SOLVE-FAILED: $*" >&2; exit 1; }

[[ $# -eq 3 ]] || fail "$usage"
run="$1"
leave_out="$2"
out="$3"
[[ -f "$run" && "$run" == *.pgn ]] && run="$(dirname "$run")"
[[ -d "$run" ]] || fail "no run directory at $run"
run="$(cd "$run" && pwd)"
repo="$(cd "$(dirname "$0")/../.." && pwd)"

# The removal is fixed before the solve: S267's gauntlet plays 334 rounds of two games
# against each of seven anchors, so one anchor's games are 668 and 4008 remain.
expect_removed="${EXPECT_REMOVED:-668}"
expect_kept="${EXPECT_KEPT:-4008}"

for f in games.pgn fastchess.log report.txt; do
  [[ -s "$run/$f" ]] || fail "no $f in $run"
done
# Checked here because tools/ccrl_rating.py fetches the list when its cache is missing or
# empty, and this solve sends nothing.
[[ -s "$run/ccrl_list.html" ]] \
  || fail "no saved list page $run/ccrl_list.html; this solve never fetches one"
command -v ordo > /dev/null || fail "ordo not on PATH"

# Resolved before it is created, so a refused path leaves nothing behind.
out="$(realpath -m "$out")"
[[ "$out" != "$run" ]] || fail "the out directory is the run's own"
case "$out/" in
  */adocs/*) fail "the out directory $out is under an adocs/; the filtered PGN stays under .tuning/" ;;
esac
mkdir -p "$out"
[[ -z "$(ls -A "$out")" ]] || fail "$out is not empty"

# The run's concurrency, which rating.sh passes to ordo as -n.
concurrency="$(sed -n 's/^tc .* concurrency \([0-9]*\) of [0-9]* cores$/\1/p' "$run/report.txt" | head -1)"
[[ -n "$concurrency" ]] || fail "no concurrency line in $run/report.txt"

# uci_name -> ccrl_name, from the manifest, as S088_solve.sh reads it.
mapfile -t rows < <(awk -F'\t' '!/^#/ && NF >= 3 { print $1 "\t" $3 }' "$repo/references.tsv")
((${#rows[@]} >= 3)) || fail "the manifest has ${#rows[@]} engines"
ccrl_names=()
leave_ccrl=""
for row in "${rows[@]}"; do
  ccrl_names+=("${row#*$'\t'}")
  [[ "${row%%$'\t'*}" == "$leave_out" ]] && leave_ccrl="${row#*$'\t'}"
done
[[ -n "$leave_ccrl" ]] || fail "'$leave_out' is not a uci_name in references.tsv"

# DEC-370 (2)'s conditions, on the run's own files, by rating.sh's own commands: no
# termination outside normal, adjudication and time forfeit; no log line for a disconnect,
# stall, illegal move or crash; and the left-out engine the only one over the forfeit rate.
unexpected="$(grep -h '^\[Termination' "$run/games.pgn" \
  | grep -cvE '"(normal|adjudication|time forfeit)"' || true)"
broken="$(grep -ciE 'disconnect|stall|illegal move|crash' "$run/fastchess.log" || true)"
((unexpected == 0)) || fail "$unexpected termination(s) outside normal/adjudication/time forfeit: rule (2) does not apply"
((broken == 0)) || fail "$broken log line(s) for a disconnect, stall, illegal move or crash: rule (2) does not apply"
forfeit_all_status=0
forfeit_all="$("$repo/tools/forfeit_report.py" "$run/games.pgn" --max-pct 1.0)" || forfeit_all_status=$?
((forfeit_all_status == 1)) || fail "the run's forfeit report exited $forfeit_all_status, not 1 (one engine over the rate)"
over="$(sed -n 's/^FORFEIT-RATE-EXCEEDED: //p' <<< "$forfeit_all")"
[[ "$over" == "$leave_out" ]] \
  || fail "the engines over 1.0 % are '$over', not '$leave_out' alone: rule (2) does not apply"

# The filter: whole games, split where a game's [Event tag begins, as tools/forfeit_report.py
# splits them. A game is dropped when either side is the left-out engine.
counts="$(awk -v drop="$leave_out" -v dst="$out/games.pgn" '
  function flush() {
    if (buf == "") return
    if (w == "" || b == "") { bad++; return }
    if (w == drop || b == drop) removed++
    else { printf "%s", buf > dst; kept++ }
    buf = ""; w = ""; b = ""
  }
  /^\[Event / { flush() }
  { if (buf == "" && $0 !~ /^\[Event /) { if ($0 != "") stray++; next }
    buf = buf $0 "\n" }
  /^\[White "/ { w = substr($0, 9, length($0) - 10) }
  /^\[Black "/ { b = substr($0, 9, length($0) - 10) }
  END { flush(); printf "%d %d %d %d\n", removed, kept, bad, stray }
' "$run/games.pgn")"
read -r removed kept bad stray <<< "$counts"
total="$(grep -c '^\[Event ' "$run/games.pgn")"
((bad == 0 && stray == 0)) || fail "the PGN has $bad game(s) without both names and $stray stray line(s)"
((removed + kept == total)) || fail "removed $removed + kept $kept is not the PGN's $total games"
((removed == expect_removed)) || fail "removed $removed games, expected $expect_removed"
((kept == expect_kept)) || fail "kept $kept games, expected $expect_kept"
((kept == $(grep -c '^\[Event ' "$out/games.pgn"))) || fail "the filtered PGN does not hold $kept games"
if grep -qF -e "[White \"$leave_out\"]" -e "[Black \"$leave_out\"]" "$out/games.pgn"; then
  fail "the filtered PGN still names $leave_out"
fi
forfeit_kept_status=0
forfeit_kept="$("$repo/tools/forfeit_report.py" "$out/games.pgn" --max-pct 1.0)" || forfeit_kept_status=$?
((forfeit_kept_status == 0)) || fail "the filtered PGN's forfeit report exited $forfeit_kept_status"

cp -p "$run/ccrl_list.html" "$out/ccrl_list.html"
cmp -s "$run/ccrl_list.html" "$out/ccrl_list.html" || fail "the list page did not copy"
"$repo/tools/ccrl_rating.py" --cache "$out/ccrl_list.html" "${ccrl_names[@]}" > "$out/anchors.tsv" \
  || fail "an anchor is not on the run's saved list"
computed="$(grep -o 'Computed on [A-Z][a-z]* [0-9]*, [0-9]*' "$out/ccrl_list.html" | head -1 || true)"

{
  echo "S267 gauntlet solved by hand, DEC-370 (2): $leave_out left out"
  echo "run         $run"
  echo "run void    $(grep -m1 '^FORFEIT-RATE-EXCEEDED' "$run/report.txt" || echo 'no FORFEIT-RATE-EXCEEDED line')"
  echo "            rating.sh voided the run on that forfeit rate and stopped before its sweep"
  echo "$(grep -m1 '^candidate ' "$run/report.txt")"
  echo "$(grep -m1 '^pgn name ' "$run/report.txt")"
  echo "$(grep -m1 '^tc ' "$run/report.txt")"
  echo "games       $total in the run's PGN; $removed removed (every game of $leave_out); $kept kept in $out/games.pgn"
  echo "list        the run's saved page, md5 $(md5sum "$out/ccrl_list.html" | cut -d' ' -f1), ${computed:-no 'Computed on' line}"
  echo "ordo        $(ordo --version 2>&1 | head -1)"
  echo
  echo "=== terminations, the run's PGN ==="
  grep -h '^\[Termination' "$run/games.pgn" | sort | uniq -c | sort -rn
  echo "terminations outside normal/adjudication/time forfeit  $unexpected"
  echo "log lines matching disconnect, stall, illegal move or crash  $broken"
  echo
  echo "=== time forfeits per engine, the run's PGN, against 1.0 % of its own games ==="
  echo "$forfeit_all"
  echo
  echo "=== time forfeits per engine, the filtered PGN ==="
  echo "$forfeit_kept"
  echo
  echo "=== anchors, read from the run's saved list page ==="
  cat "$out/anchors.tsv"
  echo
  echo "=== chesso's solved rating, once per anchor choice, $leave_out left out ==="
} | tee "$out/report.txt"

i=0
for row in "${rows[@]}"; do
  uci="${row%%$'\t'*}"
  ccrl="${row#*$'\t'}"
  [[ "$uci" == "$leave_out" ]] && continue
  rating="$(awk -F'\t' -v n="$ccrl" '$1 == n { print $2 }' "$out/anchors.tsv")"
  [[ -n "$rating" ]] || fail "no anchor rating for $ccrl"
  solved="$out/ordo_anchored_$i.txt"
  ordo -q -p "$out/games.pgn" -o "$solved" -a "$rating" -A "$uci" \
    -s 1000 -F 95 -n "$concurrency" -W -D
  line="$(grep -E '^\s*[0-9]+\s+chesso' "$solved" || true)"
  [[ -n "$line" ]] || fail "$solved has no chesso line"
  echo "anchored on $uci at $rating (CCRL $ccrl):  $line" | tee -a "$out/report.txt"
  i=$((i + 1))
done

{
  echo
  echo "ordo intervals are trinomial. The SPRT verdicts in this repository run"
  echo "model=normalized and report nElo. The two are never quoted against each"
  echo "other."
} | tee -a "$out/report.txt"

side="$out/side_unfiltered"
mkdir -p "$side"
rating="$(awk -F'\t' -v n="$leave_ccrl" '$1 == n { print $2 }' "$out/anchors.tsv")"
[[ -n "$rating" ]] || fail "no anchor rating for $leave_ccrl"
ordo -q -p "$run/games.pgn" -o "$side/ordo_anchored_left_out.txt" -a "$rating" -A "$leave_out" \
  -s 1000 -F 95 -n "$concurrency" -W -D
line="$(grep -E '^\s*[0-9]+\s+chesso' "$side/ordo_anchored_left_out.txt" || true)"
{
  echo "SIDE READING, CONTAMINATED, NOT R: the run's UNFILTERED PGN, all $total games, its"
  echo "time-forfeited games included, solved on the left-out anchor as rating.sh's sweep would"
  echo "have solved it. No reading takes it; it shows what was left out."
  echo "  side, unfiltered, on $leave_out at $rating (CCRL $leave_ccrl):  $line"
} | tee "$side/side.txt"

echo "S267-SOLVE-DONE $out"
