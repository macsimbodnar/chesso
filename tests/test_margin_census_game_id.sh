#!/usr/bin/env bash
#
# S465: margin_census refuses a corpus whose game id, the fifth field, is not
# read whole, the first bad row named, where strtoll took `7x` as game 7 and `x`
# as game 0. Which texts are whole is tuner_split::whole_number()'s, held by
# tests/test_tuner_split.cpp; this holds what graded_rows() does with it. Five
# fields, so load() reads the ply from the FEN and leaves the id to the census.
#
#   bash tests/test_margin_census_game_id.sh <margin_census>

set -uo pipefail
census="${1:-}"
[[ -n "$census" && -x "$census" ]] || { echo "FAIL: '$census' is not executable" >&2; exit 1; }
failures=0
fail() { echo "FAIL: $*" >&2; failures=$((failures + 1)); }
work="$(mktemp -d "${TMPDIR:-/tmp}/chesso-census-game-id.XXXXXX")"
trap 'rm -rf -- "$work"' EXIT
limit=()
command -v timeout > /dev/null && limit=(timeout 20)

t=$'\t'
start="rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1${t}0.5${t}0${t}24"
e4="rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1${t}0.5${t}0${t}24"

run()
{
  # run <name> <options...>: the corpus $work/<name>.tsv, the output in
  # $work/<name>.log; echoes the status
  local name="$1"
  shift
  ${limit[@]+"${limit[@]}"} "$census" --data "$work/$name.tsv" --k 1 --loss-margin 300 --threads 1 "$@" \
    > "$work/$name.log" 2>&1
  echo $?
}

printf '%s\n%s\n' "$start${t}7x" "$e4${t}x" > "$work/bad_ids.tsv"
status="$(run bad_ids --games "$work/bad_ids.games")"
if [[ "$status" != 1 || "$(cat "$work/bad_ids.log")" != "unusable game id column: $start${t}7x" ]]; then
  fail "bad_ids: 7x then x exited $status: $(tail -1 "$work/bad_ids.log")"
elif [[ -e "$work/bad_ids.games" ]]; then
  fail "bad_ids: refused, and a games file written"
fi

printf '%s\n%s\n' "$start${t}7" "$e4${t}123456789" > "$work/whole_ids.tsv"
status="$(run whole_ids --games "$work/whole_ids.games")"
got="$(sed 1d "$work/whole_ids.games" 2> /dev/null | cut -d' ' -f1-3 | tr '\n' ',')"
[[ "$status" == 0 && "$got" == "0 7 1,1 123456789 1," ]] || fail "whole_ids: exited $status, games '$got'"

# Four fields, no id: -1, which the census takes and --games refuses. The
# census's table goes to stdout, buffered, so the refusal may not be last.
printf '%s\n%s\n' "$start" "$e4" > "$work/no_id.tsv"
status="$(run no_id)"
[[ "$status" == 0 ]] || fail "no_id: without --games exited $status: $(tail -1 "$work/no_id.log")"
status="$(run no_id --games "$work/no_id.games")"
if [[ "$status" != 1 ]] || ! grep -qxF "row 0 has no game column; --games needs one" "$work/no_id.log"; then
  fail "no_id: --games exited $status"
fi

((failures > 0)) && { echo "$failures failure(s)" >&2; exit 1; }
echo "ok"
