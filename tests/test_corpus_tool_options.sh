#!/usr/bin/env bash
#
# S395: datagen, feature_audit and margin_census read every number whole and in
# its range, or refuse it by name, as S365 made the tuner do
# (tools/option_number.hpp). Until S395 they read with atoi, atof, atoll and
# strtoull and no end check: `datagen --nodes 1e5` played at 1 node a move,
# `--threads -1` asked for 4294967295 threads, `feature_audit --sample 0`
# divided by zero, and `margin_census --k O.7` read 0 and took the vector's K
# without a word.
#
#   bash tests/test_corpus_tool_options.sh <datagen> <feature_audit> <margin_census> \
#     <truncation_scan> <eval_spread> <magic_gen> <make_book> <mate_trace> <node_share_census>
#
# Every row runs one tool with its output or its corpus in a directory that
# does not exist, so no row plays a game, loads a corpus or starts a thread on
# any build, the base's included. A refused row gives the bad value and needs
# exit 1 and `<option>: cannot read '<text>'`. An accepted row needs the run
# to end at the first refusal after the option loop -- datagen's `cannot write`,
# the others' `could not load`, or margin_census's `cannot read` of a missing
# vector -- and nothing else printed. Every option a usage text names has a
# row, checked against the usage itself.
#
# S468 added six more tools in one table, a row per numeric option their option
# loops read: a value not read whole and one outside the range, each refused,
# and one read. Each runs at a missing input, or for magic_gen and mate_trace
# without the mode or the FEN, where the run ends as a bare run of the tool
# does. Their usage texts are not checked against the table.

set -uo pipefail

datagen="${1:-}"
feature_audit="${2:-}"
margin_census="${3:-}"
truncation_scan="${4:-}"
eval_spread="${5:-}"
magic_gen="${6:-}"
make_book="${7:-}"
mate_trace="${8:-}"
node_share_census="${9:-}"
for binary in "$datagen" "$feature_audit" "$margin_census" "$truncation_scan" "$eval_spread" "$magic_gen" \
  "$make_book" "$mate_trace" "$node_share_census"; do
  [[ -n "$binary" && -x "$binary" ]] || { echo "FAIL: nine binaries needed, '$binary' is not executable" >&2; exit 1; }
done

failures=0
fail()
{
  echo "FAIL: $*" >&2
  failures=$((failures + 1))
}

work="$(mktemp -d "${TMPDIR:-/tmp}/chesso-corpus-options.XXXXXX")"
trap 'rm -rf -- "$work"' EXIT
absent="$work/absent"

# GNU timeout bounds each run where it exists, well under ctest's TIMEOUT, so a
# hang is named by its row; ctest's TIMEOUT bounds the whole script where it
# does not, as on macOS.
limit=()
command -v timeout > /dev/null && limit=(timeout 20)

run()
{
  # run <tool> <name> <options...>: the status, the output in $work/<name>.log
  local tool="$1" name="$2"
  shift 2
  case "$tool" in
    datagen) set -- "$datagen" --out "$absent/$name.tsv" "$@" ;;
    feature_audit) set -- "$feature_audit" --data "$absent/$name.tsv" "$@" ;;
    margin_census) set -- "$margin_census" --data "$absent/$name.tsv" "$@" ;;
    truncation_scan) set -- "$truncation_scan" --data "$absent/$name.tsv" "$@" ;;
    eval_spread) set -- "$eval_spread" --data "$absent/$name.tsv" "$@" ;;
    magic_gen) set -- "$magic_gen" none "$@" ;;
    make_book) set -- "$make_book" build "$absent/$name.pgn" --out "$absent/$name.bin" "$@" ;;
    make_book_dump) set -- "$make_book" dump "$absent/$name.bin" "$@" ;;
    mate_trace) set -- "$mate_trace" "$@" ;;
    node_share_census) set -- "$node_share_census" --fens "$absent/$name.txt" "$@" ;;
  esac
  ${limit[@]+"${limit[@]}"} "$@" > "$work/$name.log" 2>&1 < /dev/null
  echo $?
}

refused()
{
  # refused <tool> <name> <option> <text>
  local tool="$1" name="$2" option="$3" text="$4" status
  status="$(run "$tool" "$name" "$option" "$text")"
  if [[ "$status" != 1 ]] || ! grep -qF -- "$option: cannot read '$text'" "$work/$name.log"; then
    fail "$name: $tool $option '$text' exited $status: $(tail -1 "$work/$name.log")"
  fi
}

accepted()
{
  # accepted <tool> <name> <options...>
  local tool="$1" name="$2" status want want_status=1
  shift 2
  case "$tool" in
    datagen) want="cannot write $absent/$name.tsv" ;;
    feature_audit | margin_census) want="could not load $absent/$name.tsv: cannot read $absent/$name.tsv" ;;
    truncation_scan) want="cannot read $absent/$name.tsv" ;;
    eval_spread) want="could not read $absent/$name.tsv" ;;
    make_book) want="cannot open '$absent/$name.pgn'" ;;
    make_book_dump) want="cannot open '$absent/$name.bin'" ;;
    node_share_census) want="cannot read $absent/$name.txt" want_status=2 ;;
    magic_gen | mate_trace) want="$("${!tool}" 2>&1 < /dev/null)"; want_status=$? ;;
  esac
  status="$(run "$tool" "$name" "$@")"
  if [[ "$status" != "$want_status" || "$(cat "$work/$name.log")" != "$want" ]]; then
    fail "$name: $tool $* exited $status: $(tail -1 "$work/$name.log")"
  fi
}

# datagen. A trailing letter, a letter for a digit, an empty value, an
# exponent, an overflow, a negative count, a space before the number, and
# each end of each range.
refused datagen games_trailing --games 200x
refused datagen games_letter --games x200
refused datagen games_empty --games ''
refused datagen games_overflow --games 99999999999999999999
refused datagen games_top --games 184467440737095507
refused datagen games_negative --games -1
refused datagen nodes_exponent --nodes 1e5
refused datagen nodes_zero --nodes 0
refused datagen nodes_space --nodes ' 5000'
refused datagen random_plies_trailing --random-plies 8x
refused datagen random_plies_negative --random-plies -1
refused datagen random_plies_top --random-plies 2147483648
refused datagen max_plies_letter --max-plies O
refused datagen max_plies_negative --max-plies -1
refused datagen max_plies_top --max-plies 2147483648
refused datagen opening_limit_low --opening-limit -2
refused datagen opening_limit_trailing --opening-limit 400x
refused datagen opening_limit_top --opening-limit 2147483648
refused datagen opening_limit_space --opening-limit ' -1'
refused datagen opening_limit_sign --opening-limit -
refused datagen resign_score_exponent --resign-score 2e3
refused datagen resign_score_negative --resign-score -1
refused datagen resign_score_top --resign-score 2147483648
refused datagen resign_plies_zero --resign-plies 0
refused datagen resign_plies_float --resign-plies 6.0
refused datagen resign_plies_negative --resign-plies -6
refused datagen quiet_limit_letter --quiet-limit 1O00
refused datagen quiet_limit_negative --quiet-limit -1
refused datagen quiet_limit_top --quiet-limit 2147483648
refused datagen threads_zero --threads 0
refused datagen threads_top --threads 1025
refused datagen threads_negative --threads -1
refused datagen threads_float --threads 1.5
refused datagen seed_negative --seed -1
refused datagen seed_overflow --seed 18446744073709551616
refused datagen seed_letter --seed 1O
refused datagen hash_zero --hash 0
refused datagen hash_top --hash 4097
refused datagen hash_unit --hash 16MB

accepted datagen datagen_low --games 0 --nodes 1 --random-plies 0 --max-plies 0 \
  --opening-limit -1 --resign-score 0 --resign-plies 1 --quiet-limit 0 --threads 1 --seed 0 --hash 1
accepted datagen datagen_high --games 184467440737095506 --nodes 18446744073709551615 \
  --random-plies 2147483647 --max-plies 2147483647 --opening-limit 2147483647 --resign-score 2147483647 \
  --resign-plies 2147483647 --quiet-limit 2147483647 --threads 1024 --seed 18446744073709551615 --hash 4096
accepted datagen datagen_plus --games +2 --opening-limit +400
accepted datagen datagen_strings --leaf root --games-out "$absent/games.tsv"

# feature_audit.
refused feature_audit plant_k_letter --plant-k O.7
refused feature_audit plant_k_zero --plant-k 0
refused feature_audit plant_k_negative --plant-k -0.7
refused feature_audit plant_k_trailing --plant-k 0.7x
refused feature_audit plant_k_nan --plant-k nan
refused feature_audit plant_k_inf --plant-k inf
refused feature_audit plant_k_empty --plant-k ''
refused feature_audit sample_zero --sample 0
refused feature_audit sample_negative --sample -1
refused feature_audit sample_exponent --sample 2e5
refused feature_audit sample_overflow --sample 18446744073709551616

accepted feature_audit audit_low --plant-k 1e-3 --sample 1
accepted feature_audit audit_high --plant-k .7624 --sample 18446744073709551615
accepted feature_audit audit_strings --plant "$absent/planted.tsv" --plant-group tempo --free all \
  --no-columns --no-identities --no-occurrence --no-collinearity

# margin_census. `--also` reads each item between two commas.
refused margin_census k_letter --k O.7
refused margin_census k_zero --k 0
refused margin_census k_negative --k -1
refused margin_census k_nan --k nan
refused margin_census k_inf --k inf
refused margin_census k_empty --k ''
refused margin_census census_threads_negative --threads -1
refused margin_census census_threads_top --threads 1025
refused margin_census census_threads_letter --threads x
refused margin_census also_letter --also x
refused margin_census also_zero --also 0
refused margin_census also_top --also 2001
refused margin_census also_exponent --also 3e2
refused margin_census also_empty --also ''
status="$(run margin_census also_item --also 300,30O,400)"
if [[ "$status" != 1 ]] || ! grep -qF -- "--also: cannot read '30O'" "$work/also_item.log"; then
  fail "also_item: --also 300,30O,400 exited $status: $(tail -1 "$work/also_item.log")"
fi
status="$(run margin_census also_trailing_comma --also 300,)"
if [[ "$status" != 1 ]] || ! grep -qF -- "--also: cannot read ''" "$work/also_trailing_comma.log"; then
  fail "also_trailing_comma: --also 300, exited $status: $(tail -1 "$work/also_trailing_comma.log")"
fi
refused margin_census loss_margin_zero --loss-margin 0
refused margin_census loss_margin_top --loss-margin 2001
refused margin_census loss_margin_trailing --loss-margin 275x
refused margin_census loss_margin_empty --loss-margin ''

accepted margin_census census_low --k 1e-3 --threads 0 --also 1 --loss-margin 1
accepted margin_census census_high --k 1.3083 --threads 1024 --also 325,2000 --loss-margin 2000
status="$(run margin_census census_strings --k 1 --vector "$absent/fit.vector" --games "$absent/games.txt")"
if [[ "$status" != 1 || "$(cat "$work/census_strings.log")" != "cannot read $absent/fit.vector" ]]; then
  fail "census_strings: --vector --games exited $status: $(tail -1 "$work/census_strings.log")"
fi

# S468's six. A row: the tool, the option, a value not read whole, one outside
# the range, one read.
while read -r tool option bad outside good; do
  refused "$tool" "${tool}_${option#--}_bad" "$option" "$bad"
  refused "$tool" "${tool}_${option#--}_outside" "$option" "$outside"
  accepted "$tool" "${tool}_${option#--}_good" "$option" "$good"
done << 'EOF'
truncation_scan   --min       2.8x  inf         -1
truncation_scan   --limit     x200  -1          200000
truncation_scan   --report    20x   -1          20
eval_spread       --limit     2e5   -1          200000
magic_gen         --seed      1O    -1          20260904
make_book         --max-ply   x16   0           16
make_book         --min-games x2    4294967296  2
make_book_dump    --top       10x   -1          10
mate_trace        --start     40x   -1          40
mate_trace        --stride    2x    0           2
mate_trace        --needed    18x   128         127
mate_trace        --hash      16MB  0           4096
node_share_census --depth     12x   127         126
node_share_census --hash      16MB  4097        1
EOF

# make_book dump read only --top, skipping any other word and a last one.
status="$(run make_book_dump dump_unknown --tpo 5)"
if [[ "$status" != 1 || "$(cat "$work/dump_unknown.log")" != "unknown flag '--tpo'" ]]; then
  fail "dump_unknown: dump --tpo 5 exited $status: $(tail -1 "$work/dump_unknown.log")"
fi
status="$(run make_book_dump dump_no_value --top)"
if [[ "$status" != 1 || "$(cat "$work/dump_no_value.log")" != "flag '--top' needs a value" ]]; then
  fail "dump_no_value: dump --top exited $status: $(tail -1 "$work/dump_no_value.log")"
fi

# A value at the end of the line with nothing after it, and an unknown word
# there, which is no option and gets the usage alone.
last()
{
  # last <tool> <name> <word> <named>: named is 1 when the word is an option
  local tool="$1" name="$2" word="$3" named="$4" status
  status="$(run "$tool" "$name" "$word")"
  if [[ "$status" != 1 ]]; then
    fail "$name: a bare $word at the end exited $status"
  elif ((named)) && ! grep -qF -- "$word: no value follows it" "$work/$name.log"; then
    fail "$name: a bare $word at the end: $(head -1 "$work/$name.log")"
  elif ((!named)); then
    if grep -qF -- "no value follows it" "$work/$name.log" || ! grep -qE -- "--(data|out) FILE" "$work/$name.log"; then
      fail "$name: a bare $word at the end: $(head -1 "$work/$name.log")"
    fi
  fi
}
last datagen datagen_missing --nodes 1
last feature_audit audit_missing --sample 1
last margin_census census_missing --k 1
last datagen datagen_unknown_last --node 0
last feature_audit audit_unknown_last --samples 0
last margin_census census_unknown_last --loss 0

# Every option a usage text names has a row above. feature_audit has no
# --help and prints its usage for any word it does not take, on stdout.
covered()
{
  # covered <name> <list> <fewest> <command...>
  local name="$1" list="$2" fewest="$3" named=0 option
  shift 3
  "$@" > "$work/$name.log" 2>&1
  for option in $(grep -oE -- '--[a-z][a-z-]*' "$work/$name.log" | sort -u); do
    named=$((named + 1))
    [[ " $list " == *" $option "* ]] || fail "$name: the usage names $option and no row covers it"
  done
  ((named >= fewest)) || fail "$name: the usage names $named options, fewer than the $fewest it lists"
}
covered datagen_help "--out --games --nodes --random-plies --max-plies --opening-limit --resign-score \
--resign-plies --quiet-limit --leaf --threads --seed --hash --games-out" 14 "$datagen" --help
# --only and --hold-levels are the tuner's, named in --free's line.
covered audit_help "--data --plant --plant-k --plant-group --sample --free --no-columns --no-identities \
--no-occurrence --no-collinearity --only --hold-levels" 12 "$feature_audit" --help
covered census_help "--data --vector --k --threads --also --games --loss-margin" 7 "$margin_census" --help

if ((failures > 0)); then
  echo "$failures failure(s)" >&2
  exit 1
fi
echo "ok"
