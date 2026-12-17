#!/usr/bin/env bash
#
# Regression test for adocs/audit/2026-12-01_tools_methods.md, finding F09,
# written by the audit and red at bbe2cec; registered by S365, which makes the
# tuner read every number whole or refuse it (tools/option_number.hpp).
#
#   bash tests/test_audit_tuner_options.sh <tuner binary> <default|tune>
#
# The second argument names the build: `--margin` is refused by the default
# build and set by the tune build, and its rows differ there.
#
# F09. THE TUNER READ ITS NUMBERS WITH atof AND atoi AND CHECKED TWO OF THEM.
# `--lr` was refused when it did not read as a positive number. `--lambda`'s
# own comment said the same hazard was refused there -- "atof answers 0.0 for a
# value it cannot read -- which is the pure game outcome and would look like a
# run that worked" -- and the check under it accepted 0.0, so `--lambda O.5`
# fitted at lambda 0 and exited 0. `--report 0`, or anything atoi read as 0,
# divided by zero. `--epochs` and `--validation` read a typo as 0 and emitted
# the constants the run started from.
#
# The audit's cases, as it wrote them:
#
#   0. precondition: the same corpus with every number readable -> exit 0
#   1. --lambda O.5        -> refused, no table written
#   2. --report 0          -> refused with a message, not killed by a signal
#   3. --epochs x200       -> refused, no table written
#   4. --validation O.2    -> refused, no table written
#
# S365's rows, after them. A refused row gives the bad value first and S365's
# quick tail after it, so the tuner has to refuse the value when it reads it:
# exit 1, no table, and `<option>: cannot read '<text>'` on stderr. An accepted
# row gives the tail first and its values after, and has to exit 0 with a
# table. The tail stops any run at its first report: with nothing held out the
# held-out error never improves, and `--patience 1` stops there. Every option
# the usage text names has a row, checked against `--help` itself.
#
# The corpus is tests/test_tuner_box.sh's shape, eight rows; `--only material`
# because a bare `--only all` is refused since S126 without `--hold-levels`.
# The fixed held-out set is eight more of test_tuner_box.sh's rows, none of
# them a position of the corpus.

set -uo pipefail

tuner="${1:-}"
build="${2:-}"
[[ -n "$tuner" && -x "$tuner" ]] || { echo "FAIL: no tuner binary given, or '$tuner' is not executable" >&2; exit 1; }
[[ "$build" == default || "$build" == tune ]] || { echo "FAIL: the second argument is '$build', not default or tune" >&2; exit 1; }

failures=0
fail()
{
  echo "FAIL: $*" >&2
  failures=$((failures + 1))
}

work="$(mktemp -d "${TMPDIR:-/tmp}/chesso-audit-tuner.XXXXXX")"
trap 'rm -rf -- "$work"' EXIT

# GNU timeout bounds each run where it exists, well under ctest's TIMEOUT, so a
# hang is named by its row; ctest's TIMEOUT bounds the whole script where it
# does not, as on macOS.
limit=()
command -v timeout > /dev/null && limit=(timeout 20)

rows()
{
  while read -r group placement move; do
    label=0
    [[ "$group" == B ]] && label=1
    printf '%s w - - 0 %s\t%s\t0\t3\n' "$placement" "$move" "$label"
  done
}

rows > "$work/corpus.tsv" << 'ROWS'
A 8/8/8/8/5b2/8/2kP3R/7K 1
B 4kr2/8/8/4KQ2/8/8/8/8 2
A 1K1k4/8/8/8/R7/8/5P2/6b1 3
B 3K4/2r5/8/1Q6/8/8/7k/8 4
A 1k6/8/8/4RP2/8/5K2/b7/8 1
B 3Q4/4K3/8/1r6/8/4k3/8/8 2
A 4k3/8/8/8/8/3P4/K6R/b7 3
B 8/8/2r5/8/5k2/1Q6/4K3/8 4
ROWS

rows > "$work/holdout.tsv" << 'ROWS'
A 7k/P7/8/8/3R4/4b3/1K6/8 1
B 7r/5k2/2K5/8/8/8/4Q3/8 2
A 8/8/7R/1b1K4/8/6P1/8/4k3 3
B 8/6k1/5r2/8/8/8/8/2QK4 4
A 8/1KP5/8/8/2b5/5k2/8/2R5 1
B 8/8/8/3Q4/5K1k/8/8/6r1 2
A 6k1/8/R4P2/8/1b6/8/7K/8 3
B 8/8/8/1r6/2k5/5Q2/K7/8 4
ROWS

printf '# no ties\n' > "$work/ties.txt"

run()
{
  # run <name> <options...>: the tuner's status, its output in $work/<name>.log
  local name="$1"
  shift
  ${limit[@]+"${limit[@]}"} "$tuner" --data "$work/corpus.tsv" --out "$work/$name.hpp" \
    --only material --threads 1 "$@" > "$work/$name.log" 2>&1
  echo $?
}

status="$(run ok --lambda 0.5 --epochs 2 --report 1 --validation 0.2)"
[[ "$status" == 0 && -s "$work/ok.hpp" ]] \
  || fail "case 0 (precondition): a run with readable numbers exited $status: $(tail -1 "$work/ok.log")"

status="$(run lambda --lambda O.5 --epochs 2 --report 1)"
if [[ "$status" == 0 || -e "$work/lambda.hpp" ]]; then
  fail "case 1: --lambda O.5 exited $status and wrote a table stamped [$(grep -m1 '^// lambda' "$work/lambda.hpp" 2> /dev/null)]"
fi

status="$(run report --epochs 2 --report 0)"
if ((status > 128)) || [[ "$status" == 0 ]]; then
  fail "case 2: --report 0 exited $status (136 is SIGFPE) instead of refusing the value"
fi

status="$(run epochs --epochs x200 --report 1)"
if [[ "$status" == 0 || -e "$work/epochs.hpp" ]]; then
  fail "case 3: --epochs x200 exited $status and wrote a table after no epoch"
fi

status="$(run validation --validation O.2 --epochs 2 --report 1)"
if [[ "$status" == 0 || -e "$work/validation.hpp" ]]; then
  fail "case 4: --validation O.2 exited $status and wrote a table with nothing held out"
fi

# S365's rows.
quick=(--epochs 2 --report 1 --patience 1 --validation 0)

refused()
{
  # refused <name> <option> <text>
  local name="$1" option="$2" text="$3" status table=""
  status="$(run "$name" "$option" "$text" "${quick[@]}")"
  [[ -e "$work/$name.hpp" ]] && table=", a table written"
  if [[ "$status" != 1 || -n "$table" ]] ||
    ! grep -qF -- "$option: cannot read '$text'" "$work/$name.log"; then
    fail "$name: $option '$text' exited $status$table: $(tail -1 "$work/$name.log")"
  fi
}

accepted()
{
  # accepted <name> <options...>
  local name="$1" status
  shift
  status="$(run "$name" "${quick[@]}" "$@")"
  [[ "$status" == 0 && -s "$work/$name.hpp" ]] \
    || fail "$name: $* exited $status: $(tail -1 "$work/$name.log")"
}

# A trailing letter, a letter for a digit, an empty value, an overflow, a
# negative count, a space before the number, and each end of each range.
refused epochs_trailing --epochs 200x
refused epochs_empty --epochs ''
refused epochs_overflow --epochs 99999999999999999999
refused epochs_top --epochs 2147483647
refused epochs_negative --epochs -1
refused epochs_space --epochs ' 2'
refused report_zero --report 0
refused report_negative --report -1
refused patience_zero --patience 0
refused patience_negative --patience -5
refused patience_float --patience 20.0
refused threads_zero --threads 0
refused threads_top --threads 1025
refused threads_float --threads 1.5
refused seed_negative --seed -1
refused seed_overflow --seed 18446744073709551616
refused seed_letter --seed 1O
refused k_negative --k -1
refused k_letter --k O.9
refused k_inf --k inf
refused k_nan --k nan
refused lambda_nan --lambda nan
refused lambda_inf --lambda inf
refused lambda_high --lambda 1.5
refused lambda_trailing --lambda 0.5x
refused lambda_space --lambda ' 0.5'
refused lr_zero --lr 0
refused lr_inf --lr inf
refused lr_nan --lr nan
refused lr_empty --lr ''
refused lr_overflow --lr 1e999
refused validation_one --validation 1
refused validation_negative --validation -0.1
refused validation_nan --validation nan
refused margin_letter --margin x
refused margin_negative --margin -1
refused margin_overflow --margin 99999999999

# A value at the end of the line with nothing after it.
status="$(run missing "${quick[@]}" --epochs)"
if [[ "$status" != 1 || -e "$work/missing.hpp" ]] ||
  ! grep -qF -- "--epochs: no value follows it" "$work/missing.log"; then
  fail "missing: a bare --epochs at the end exited $status: $(tail -1 "$work/missing.log")"
fi
# An unknown word at the end gets the usage alone: it is no option, so nothing
# can follow it.
status="$(run unknown_last "${quick[@]}" --hold-level)"
if [[ "$status" != 1 || -e "$work/unknown_last.hpp" ]] ||
  grep -qF -- "no value follows it" "$work/unknown_last.log" ||
  ! grep -qF -- "--hold-levels" "$work/unknown_last.log"; then
  fail "unknown_last: a bare --hold-level at the end exited $status: $(head -1 "$work/unknown_last.log")"
fi

# What a recorded command gives is read as it was: the zero-epoch K probe, each
# end of a range, a plus sign, a leading dot and an exponent.
accepted probe --epochs 0
accepted edges_whole --epochs +2 --report 2147483647 --patience 2147483647 \
  --threads 2 --seed 18446744073709551615
accepted edges_real --lambda 1 --k 1.5 --validation 0.99 --lr 1e-3
accepted dot --lambda .5 --k 0 --validation 0

# The top of --threads read without starting 1024 threads: the run ends at the
# missing corpus, the first refusal after the option loop.
status="$(${limit[@]+"${limit[@]}"} "$tuner" --data "$work/absent/corpus.tsv" --only material \
  --threads 1024 > "$work/threads_top_ok.log" 2>&1; echo $?)"
if [[ "$status" != 1 ]] ||
  ! grep -qxF "could not hash $work/absent/corpus.tsv" "$work/threads_top_ok.log"; then
  fail "threads_top_ok: --threads 1024 exited $status: $(tail -1 "$work/threads_top_ok.log")"
fi

# The options that take no number, each as a run uses it.
status="$(run strings "${quick[@]}" --freeze tempo --tie "$work/ties.txt" --hold-levels \
  --vector "$work/strings.vec" --optimiser adagrad --lr 0.5)"
[[ "$status" == 0 && -s "$work/strings.hpp" && -s "$work/strings.vec" ]] \
  || fail "strings: --freeze --tie --hold-levels --vector --optimiser exited $status: $(tail -1 "$work/strings.log")"

accepted holdout --holdout "$work/holdout.tsv"

if [[ "$build" == default ]]; then
  status="$(run margin_default "${quick[@]}" --margin 184)"
  if [[ "$status" != 1 || -e "$work/margin_default.hpp" ]] ||
    ! grep -qF -- "--margin needs the tune build" "$work/margin_default.log"; then
    fail "margin_default: --margin 184 on the default build exited $status: $(tail -1 "$work/margin_default.log")"
  fi
else
  accepted margin_tune --margin 184 --epochs 0
  status="$(run margin_range "${quick[@]}" --margin 2001)"
  if [[ "$status" != 1 || -e "$work/margin_range.hpp" ]] ||
    ! grep -qF -- "--margin 2001 is outside LazyEvalMargin's range" "$work/margin_range.log"; then
    fail "margin_range: --margin 2001 on the tune build exited $status: $(tail -1 "$work/margin_range.log")"
  fi
fi

# Every option the usage text names has a row above.
covered=" --data --out --only --freeze --tie --hold-levels --k --lambda --optimiser --lr --epochs --report "
covered+="--patience --validation --holdout --threads --seed --vector --margin --help "
"$tuner" --help > "$work/help.log" 2>&1
status=$?
[[ "$status" == 0 ]] || fail "help: --help exited $status"
named=0
for option in $(grep -oE -- '--[a-z][a-z-]*' "$work/help.log" | sort -u); do
  named=$((named + 1))
  [[ "$covered" == *" $option "* ]] || fail "help: the usage names $option and no row covers it"
done
((named >= 18)) || fail "help: the usage names $named options, fewer than the 18 it lists"

if ((failures > 0)); then
  echo "$failures failure(s)" >&2
  exit 1
fi
echo "ok"
