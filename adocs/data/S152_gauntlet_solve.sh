#!/usr/bin/env bash
set -euo pipefail

# S152's gauntlet solved by hand with one or two anchors left out: the rule for an anchor that
# voids a run, written in S152's step file before any game (it generalises DEC-370 (2) to the
# extended set). S267_gauntlet_solve.sh's form, for several engines.
#
#   nice -n 19 adocs/data/S152_gauntlet_solve.sh <run dir> <out dir> <engine> [<engine>]
#
#   <run dir>   rating.sh's OUT: games.pgn, fastchess.log, report.txt, the list page
#               ccrl_list.html S152_reading.sh handed it before the first game, and S152_LOAD.txt,
#               the census's verdict `S152_reading.sh read` wrote first. Read only. Called by
#               `S152_reading.sh read` itself, with the engines rating.sh found over the rate.
#   <out dir>   a new or empty directory, never under adocs/: the filtered PGN goes there.
#   <engine>    the uci_name of each anchor to leave out, as references.tsv spells it: exactly the
#               engines rating.sh found over the forfeit rate, one or two of them.
#
# WHY BY HAND. rating.sh exits on RATING-RUN-INVALID before its anchor sweep, so a run it voids has
# no solve (DEC-076 (4)). The pre-registered rule: when every breach is an anchor's forfeit rate
# over 1.0 % (DEC-075) -- no crash, disconnect, stall or illegal move, no termination outside
# normal, adjudication and time forfeit, chesso within the rate -- at most two anchors are over it,
# at least six anchors remain, and at least two of those are rated within 200 of 3000 on the run's
# own list, then the over-rate anchors' games are removed and the sweep rating.sh would have issued
# is issued over the rest. Anything else is void and the run restarts from zero. This script checks
# every condition on the run's own files and refuses otherwise, then issues, per kept anchor,
#
#   ordo -q -p <pgn> -o <out>/ordo_anchored_<i>.txt -a <list rating> -A <anchor>
#        -s 1000 -F 95 -n <the run's concurrency> -W -D
#
# with the ratings read from the run's saved page through tools/ccrl_rating.py, which reads a cache
# that exists and fetches nothing (a missing or empty page is refused here, before it could).
#
# WHAT IT WRITES, in <out dir>: games.pgn (the run's PGN without the left-out engines' games),
# ccrl_list.html (the run's page, cp -p), anchors.tsv (the manifest's anchors from that page),
# ordo_anchored_<i>.txt (i from 0 over the kept anchors in manifest order) and report.txt (the
# census, the run's tc line and the sweep's `anchored on` lines in rating.sh's form). Those are
# rating.sh's names, so `S152_gauntlet_reading.py <out dir>` reads the directory as it reads a
# rated run, every cross-check applied. report.txt quotes the run's FORFEIT-RATE-EXCEEDED lines
# and not the RATING-RUN-INVALID marker the reader refuses on.
#
# THE SIDE READINGS, in <out dir>/side_unfiltered/: for each left-out anchor, the solve rating.sh's
# sweep would have issued on it over the UNFILTERED PGN. CONTAMINATED and NOT R.
#
# Counts games, reads ordo's solves; no chess judgement.

usage="usage: S152_gauntlet_solve.sh <run dir> <out dir> <engine to leave out> [<engine>]"
fail() { echo "S152-SOLVE-FAILED: $*" >&2; exit 1; }

(($# >= 3 && $# <= 4)) || fail "$usage (one or two engines; more than two over the rate is void)"
run="$1"
out="$2"
shift 2
leave=("$@")
[[ -d "$run" ]] || fail "no run directory at $run"
run="$(cd "$run" && pwd)"
repo="$(cd "$(dirname "$0")/../.." && pwd)"
min_kept=6
min_near=2

for f in games.pgn fastchess.log report.txt; do
  [[ -s "$run/$f" ]] || fail "no $f in $run"
done
[[ -s "$run/ccrl_list.html" ]] || fail "no saved list page $run/ccrl_list.html; this solve never fetches one"
# Abort clause (4) first: S152_reading.sh read writes the census's verdict here before it calls this.
[[ "$(tail -1 "$run/S152_LOAD.txt" 2> /dev/null)" == "S152-LOAD: STANDS" ]] \
  || fail "$run/S152_LOAD.txt does not end S152-LOAD: STANDS: the census first (S152_reading.sh read)"
command -v ordo > /dev/null || fail "ordo not on PATH"

out="$(realpath -m "$out")"
[[ "$out" != "$run" ]] || fail "the out directory is the run's own"
case "$out/" in
  */adocs/*) fail "the out directory $out is under an adocs/; the filtered PGN stays under .tuning/" ;;
esac
mkdir -p "$out"
[[ -z "$(ls -A "$out")" ]] || fail "$out is not empty"

concurrency="$(sed -n 's/^tc .* concurrency \([0-9]*\) of [0-9]* cores$/\1/p' "$run/report.txt" | head -1)"
[[ -n "$concurrency" ]] || fail "no concurrency line in $run/report.txt"
rounds="$(sed -n 's/^rounds \([0-9]*\)  -> [0-9]* games$/\1/p' "$run/report.txt" | head -1)"
[[ -n "$rounds" ]] || fail "no rounds line in $run/report.txt"
per_pairing=$((2 * rounds))

# The manifest as played: references.tsv's rows, which must be the report's opponents line.
mapfile -t rows < <(awk -F'\t' '!/^#/ && NF >= 3 { print $1 "\t" $3 }' "$repo/references.tsv")
((${#rows[@]} >= 3)) || fail "the manifest has ${#rows[@]} engines"
uci_names=()
for row in "${rows[@]}"; do uci_names+=("${row%%$'\t'*}"); done
# tools/forfeit_report.py prints every engine over the rate on ONE line, joined by ", ", and the
# comparison below splits it: no uci name may hold ", ". Until 2026-12-02 the line was compared
# whole, so two engines over the rate never matched the two named (DEC-383).
for name in "${uci_names[@]}"; do
  [[ "$name" != *", "* ]] || fail "references.tsv's uci name '$name' holds ', ': FORFEIT-RATE-EXCEEDED cannot be split"
done
opponents="$(sed -n 's/^opponents   //p' "$run/report.txt" | head -1)"
[[ "$opponents" == "${uci_names[*]}" ]] \
  || fail "the report's opponents ('$opponents') are not references.tsv's ('${uci_names[*]}')"
for engine in "${leave[@]}"; do
  printf '%s\n' "${uci_names[@]}" | grep -qxF -- "$engine" || fail "'$engine' is not a uci_name in references.tsv"
done
[[ "${#leave[@]}" -eq 1 || "${leave[0]}" != "${leave[1]:-}" ]] || fail "the same engine named twice"
kept_n=$((${#rows[@]} - ${#leave[@]}))
((kept_n >= min_kept)) || fail "$kept_n anchors would remain, under the pre-registered $min_kept: void, restart from zero"

# The rule's conditions, on the run's own files, by rating.sh's own commands.
unexpected="$(grep -h '^\[Termination' "$run/games.pgn" | grep -cvE '"(normal|adjudication|time forfeit)"' || true)"
broken="$(grep -ciE 'disconnect|stall|illegal move|crash' "$run/fastchess.log" || true)"
((unexpected == 0)) || fail "$unexpected termination(s) outside normal/adjudication/time forfeit: void"
((broken == 0)) || fail "$broken log line(s) for a disconnect, stall, illegal move or crash: void"
forfeit_all_status=0
forfeit_all="$("$repo/tools/forfeit_report.py" "$run/games.pgn" --max-pct 1.0)" || forfeit_all_status=$?
((forfeit_all_status == 1)) || fail "the run's forfeit report exited $forfeit_all_status, not 1 (an engine over the rate)"
over="$(sed -n 's/^FORFEIT-RATE-EXCEEDED: //p' <<< "$forfeit_all" | sed 's/, /\n/g' | sort)"
want="$(printf '%s\n' "${leave[@]}" | sort)"
[[ "$over" == "$want" ]] || fail "the engines over 1.0 % are '$(tr '\n' ',' <<< "$over")', not the ones named: void"
if grep -q '^chesso' <<< "$over"; then fail "chesso is over the rate: void"; fi

cp -p "$run/ccrl_list.html" "$out/ccrl_list.html"
cmp -s "$run/ccrl_list.html" "$out/ccrl_list.html" || fail "the list page did not copy"
cp -p "$run/S152_LOAD.txt" "$out/S152_LOAD.txt" || fail "cp the census's verdict"
ccrl_names=()
for row in "${rows[@]}"; do ccrl_names+=("${row#*$'\t'}"); done
"$repo/tools/ccrl_rating.py" --cache "$out/ccrl_list.html" "${ccrl_names[@]}" > "$out/anchors.tsv" \
  || fail "an anchor is not on the run's saved list"
near=0
for row in "${rows[@]}"; do
  uci="${row%%$'\t'*}"
  if printf '%s\n' "${leave[@]}" | grep -qxF -- "$uci"; then continue; fi
  rating="$(awk -F'\t' -v n="${row#*$'\t'}" '$1 == n { print $2 }' "$out/anchors.tsv")"
  [[ "$rating" =~ ^[0-9]+$ ]] || fail "no list rating for ${row#*$'\t'} on the run's page"
  if ((rating >= 2800 && rating <= 3200)); then near=$((near + 1)); fi
done
((near >= min_near)) || fail "$near kept anchors within 200 of 3000, under the pre-registered $min_near: void"

# The filter: whole games, split where a game's [Event tag begins; dropped when either side is a
# left-out engine.
drop="$(printf '%s\n' "${leave[@]}")"
counts="$(awk -v drop="$drop" -v dst="$out/games.pgn" '
  BEGIN { n = split(drop, d, "\n"); for (i = 1; i <= n; i++) if (d[i] != "") gone[d[i]] = 1 }
  function flush() {
    if (buf == "") return
    if (w == "" || b == "") { bad++; return }
    if ((w in gone) || (b in gone)) removed++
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
((removed == ${#leave[@]} * per_pairing)) || fail "removed $removed games, expected ${#leave[@]} x $per_pairing"
((kept == kept_n * per_pairing)) || fail "kept $kept games, expected $kept_n x $per_pairing"
((kept == $(grep -c '^\[Event ' "$out/games.pgn"))) || fail "the filtered PGN does not hold $kept games"
for engine in "${leave[@]}"; do
  if grep -qF -e "[White \"$engine\"]" -e "[Black \"$engine\"]" "$out/games.pgn"; then
    fail "the filtered PGN still names $engine"
  fi
done
forfeit_kept_status=0
forfeit_kept="$("$repo/tools/forfeit_report.py" "$out/games.pgn" --max-pct 1.0)" || forfeit_kept_status=$?
((forfeit_kept_status == 0)) || fail "the filtered PGN's forfeit report exited $forfeit_kept_status"
computed="$(grep -o 'Computed on [A-Z][a-z]* [0-9]*, [0-9]*' "$out/ccrl_list.html" | head -1 || true)"

{
  echo "S152 gauntlet solved by hand, the void-anchor rule: ${leave[*]} left out"
  echo "run         $run"
  grep '^FORFEIT-RATE-EXCEEDED' "$run/report.txt" | sed 's/^/run void    /' || echo "run void    no FORFEIT-RATE-EXCEEDED line in the report"
  echo "            rating.sh voided the run on those forfeit rates and stopped before its sweep"
  grep -m1 '^candidate ' "$run/report.txt" || true
  grep -m1 '^pgn name ' "$run/report.txt" || true
  grep -m1 '^tc ' "$run/report.txt" || true
  echo "rounds $rounds  -> $total games"
  echo "games       $total in the run's PGN; $removed removed (every game of ${#leave[@]} anchor(s)); $kept kept over $kept_n anchors"
  echo "near mark   $near kept anchors rated 2800 to 3200 on the run's list"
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
  echo "=== chesso's solved rating, once per anchor choice, ${leave[*]} left out ==="
} | tee "$out/report.txt"

i=0
for row in "${rows[@]}"; do
  uci="${row%%$'\t'*}"
  ccrl="${row#*$'\t'}"
  if printf '%s\n' "${leave[@]}" | grep -qxF -- "$uci"; then continue; fi
  rating="$(awk -F'\t' -v n="$ccrl" '$1 == n { print $2 }' "$out/anchors.tsv")"
  [[ -n "$rating" ]] || fail "no anchor rating for $ccrl"
  solved="$out/ordo_anchored_$i.txt"
  ordo -q -p "$out/games.pgn" -o "$solved" -a "$rating" -A "$uci" -s 1000 -F 95 -n "$concurrency" -W -D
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
for row in "${rows[@]}"; do
  uci="${row%%$'\t'*}"
  ccrl="${row#*$'\t'}"
  if ! printf '%s\n' "${leave[@]}" | grep -qxF -- "$uci"; then continue; fi
  rating="$(awk -F'\t' -v n="$ccrl" '$1 == n { print $2 }' "$out/anchors.tsv")"
  [[ -n "$rating" ]] || fail "no anchor rating for $ccrl"
  slug="$(tr -c 'A-Za-z0-9.' '_' <<< "$uci")"
  ordo -q -p "$run/games.pgn" -o "$side/ordo_anchored_$slug.txt" -a "$rating" -A "$uci" \
    -s 1000 -F 95 -n "$concurrency" -W -D
  line="$(grep -E '^\s*[0-9]+\s+chesso' "$side/ordo_anchored_$slug.txt" || true)"
  {
    echo "SIDE READING, CONTAMINATED, NOT R: the run's UNFILTERED PGN, all $total games, its"
    echo "time-forfeited games included, solved on the left-out anchor as rating.sh's sweep would"
    echo "have solved it. No reading takes it; it shows what was left out."
    echo "  side, unfiltered, on $uci at $rating (CCRL $ccrl):  $line"
  } | tee -a "$side/side.txt"
done

echo "S152-SOLVE-DONE $out"
