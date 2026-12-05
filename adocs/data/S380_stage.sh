#!/usr/bin/env bash
#
# S380: the stages that use the machine -- O (the oracle), E1 for the nine, E1 for the seven, E2 and E3 -- each
# in the form of S152_reading.sh's probe stage, run from the main tree. The method is S380's step file, sections
# (a) to (f); this header carries what the code enforces.
#
#   adocs/data/S380_stage.sh check <stage> <method sha> [<zero reading>]
#   adocs/data/S380_stage.sh run   <stage> <method sha> [<zero reading>]
#   adocs/data/S380_stage.sh banner <stage> <out> <console>
#   adocs/data/S380_stage.sh read  <stage> <out> <console> <method sha> [args for S380_causes.py]
#
#   <stage>: o-calibrate, o, e1-nine, e1-seven, e2, e3. E4 is refused (not admitted).
#
# Written 2026-12-03 while S375's extension held the machine: `bash -n` and the refusals that start nothing
# (no engine, no fastchess, no Stockfish) were run, nothing else.
#
# WHAT EVERY STAGE ENFORCES BEFORE IT STARTS ANYTHING (method (e)):
#   - the method commit, through `S380_causes.py gate`: an ancestor of HEAD whose method text is the tree's;
#   - nothing from the caller's environment sets what is played (TC, ROUNDS, CONCURRENCY ... refused);
#   - no engine, snapshot, chesso, Stockfish or fastchess process alive (the orphan check, DEC-383 (4));
#   - rating.sh's adjudication line and book line, byte for byte; the book's sha256; the kernel, fastchess daa3ea2
#     and twelve cores (S152's pins); rating.sh, references.tsv and the harness scripts as HEAD has them;
#   - every anchor binary's md5 as references.tsv's row, and its `id name`;
#   - E2 and E3: chesso is the claim's preserved binary (sha256 e2841017...), whatever HEAD holds;
#   - E2: each binary's option list holds the option and the default the audit read (Stash v30.0 `Move Overhead`
#     100, FabChess `MoveOverhead` 25, Weiss 1.1 `SyzygyPath` empty), and the changed arms play the ruled values
#     (20, 5, ~/syzygy);
#   - E3: the zero reading's file names this method commit and reads `S380-E3-TRIGGER: yes` (C5c);
#   - 10+0.2 only; nothing at 30+0.6 (ruling 1).
#
# THE GAMES. fastchess under rating.sh's settings: 10+0.2, Hash 128, concurrency 12, -recover, rating.sh's
# adjudication line, 8moves_v3.pgn at random, -repeat, -games 2. E1's hubs: 100 rounds each (a gauntlet with the
# hub as its seed), one after another; a void hub is played again once at the end of the stage, a second void is
# recorded and its pairs are not played (method (e)). E2 and E3: 335 rounds (P8, P10), one run, played again once
# on a void. A hub, E2 or E3 is void on a termination outside normal, adjudication and time forfeit, or a log line
# matching disconnect, stall, illegal move or crash (rating.sh's two tests); time forfeits are read per arm by the
# reader (E2) and never void the stage here.
#
# THE MARKER. Every stage ends on `S380-STAGE-DONE <stage> <OK|INVALID> <out>` or `S380-STAGE-FAILED <stage>: <why>`,
# the line its watcher waits for. `read` applies the census first (S152_load_census.py, S152's thresholds) and
# prints nothing of the run unless it says `S152-LOAD: STANDS`.
#
# PATHS (2026-12-05). `run` changes directory to its OUT before it plays or values (`cd "$out"`), and on 2026-12-04 two
# paths read after that named nothing: O's price file, given relative, and references.tsv, read relative, so every
# anchor's cmd= reached fastchess empty; `check` reads from the tree's root and passed both. One rule: every path a
# caller gives -- O's runs and records, the price file, the earlier OUT, E3's zero reading -- is made absolute against
# the tree's root at entry, where `check`, `banner` and `read` already resolve it (the script stands at the root until
# that `cd`); every file of the tree is named from "$repo"; and every engine's cmd= must be an executable before its
# unit's launch is recorded, so a path that still goes wrong fails the stage without spending the unit's void.

set -uo pipefail

kernel="7.2.15-76070215-generic"
fastchess_version="fastchess alpha 1.8.1 20260720-daa3ea2"
cores="12"
eightmoves_sha256="5835239f88cc2c7511b177c32392a69f3ede21819cf0616f80a7f907cd21d17e"
load_max="3.00"
tc="10+0.2"
adjudication="-draw movenumber=40 movecount=8 score=10 -resign movecount=3 score=400 twosided=true"
claim_bin=".tuning/coord/S375/engine/chesso-0178dd8-native"
claim_sha256="e2841017c47c8fd7b9f35bfc3c09751e0bfbea4dc7df275a7ae0fc52bb9af4ca"
claim_name="chesso-0178dd8"
venv_python="$HOME/.venv/chess/bin/python"
syzygy="$HOME/syzygy"
e1_rounds=100
e2_rounds=335
e3_rounds=335
o_workers=6
# E1's hubs (method (d)): hub|opponent|opponent..., uci names as references.tsv holds them.
e1_nine_hubs=("Leorik 2.1|Blunder 7.1.0|Blunder 8.5.5|Nawito-22.07"
              "Puffin 5.0|Nawito-22.07|FabChess v1.16 BMI2|Stash v30.0"
              "Blunder 8.5.5|Nawito-22.07|Leorik 2.4"
              "Weiss 1.1|Leorik 2.4|Stash v30.0"
              "FabChess v1.16 BMI2|Stash v30.0")
seven="Inanis 1.5.0|Drofa 3.1.0|Marvin 3.5.0|Altair|Counter 3.7|Topple 0.7.5|Bread Engine 1.6.0"
e1_seven_hubs=("Puffin 5.0|$seven" "FabChess v1.16 BMI2|$seven" "Stash v30.0|$seven")
# E2's arms (C1d): name in the PGN|uci name of the binary|option=value or nothing. S380_causes.py E2_TWINS
# carries the same names.
e2_arms=("Stash v30.0|Stash v30.0|"
         "Stash v30.0 MO20|Stash v30.0|Move Overhead=20"
         "FabChess v1.16 BMI2|FabChess v1.16 BMI2|"
         "FabChess v1.16 BMI2 MO5|FabChess v1.16 BMI2|MoveOverhead=5"
         "Weiss 1.1|Weiss 1.1|"
         "Weiss 1.1 TB345|Weiss 1.1|SyzygyPath=$syzygy")
# The defaults the audit read (2026-12-03_claim-F05), each a line of the binary's own option list.
e2_defaults=("Stash v30.0|Move Overhead|spin|100"
             "FabChess v1.16 BMI2|MoveOverhead|spin|25"
             "Weiss 1.1|SyzygyPath|string|<empty>")
e3_anchors=("Leorik 2.1" "Leorik 2.4")

mode="${1:-}"
stage="${2:-}"
fail()
{
  marked=1   # the EXIT trap, once armed, does not print a second marker
  echo "S380-STAGE-FAILED ${stage:-?}: $*"
  exit 1
}
case "$mode" in check | run | banner | read) ;; *) echo "usage: $0 check|run|banner|read <stage> ..." >&2; exit 2 ;; esac
case "$stage" in
  o-calibrate | o | e1-nine | e1-seven | e2 | e3) ;;
  e4) fail "E4 is not admitted (the coordinator, 2026-12-03)" ;;
  *) fail "no stage '$stage': o-calibrate, o, e1-nine, e1-seven, e2 or e3" ;;
esac
shift 2

repo="$(cd -- "$(dirname -- "$0")/../.." && pwd)" || fail "cannot find the tree from $0"
cd "$repo" || fail "cd $repo"
sha256_of() { sha256sum "$1" 2> /dev/null | cut -d' ' -f1; }
# S380_causes.py imported, not run as a script, so its bytecode is cached between the stage's many ledger calls.
causes() { python3 -I -c 'import sys; sys.path.insert(0, sys.argv[1]); import S380_causes as m; sys.exit(m.main(sys.argv[2:]))' "$repo/adocs/data" "$@"; }
md5_of() { md5sum "$1" 2> /dev/null | cut -d' ' -f1; }
# PATHS: a path made absolute against the tree's root, where the script stands until `run` moves to its OUT.
rooted() { if [[ "$1" == /* ]]; then printf '%s\n' "$1"; else printf '%s\n' "$repo/$1"; fi; }

for name in TC HASH ROUNDS REF CAND OUT MANIFEST CONCURRENCY FORFEIT_MAX_PCT SRAND AA SPRT_BOUNDS SPRT_ROUNDS; do
  [[ -z "${!name+set}" ]] || fail "$name is set in the environment ('${!name}'); this stage is booked without it"
done

# An engine's whole `uci` answer, `quit` only after `uciok` (S370's form, as S152_reading.sh asks).
uci_answer()
{
  local dir
  dir="$(mktemp -d "${TMPDIR:-/tmp}/s380-uci.XXXXXX")" || return 2
  {
    {
      printf 'uci\n'
      polls=0
      until grep -q '^uciok' "$dir/answer" 2> /dev/null || [[ -e "$dir/ended" ]] || ((polls >= 100)); do
        sleep 0.05
        polls=$((polls + 1))
      done
      printf 'quit\n'
    } 2> /dev/null | { timeout -k 1 5 "$1" > "$dir/answer" 2> /dev/null; : > "$dir/ended"; }
  } || true
  tr -d '\r' < "$dir/answer"
  rm -rf "$dir" || true
}

# references.tsv's row of a uci name: binary and md5. Read from "$repo" and the binary made absolute (PATHS): `run`
# asks it from its OUT, where a relative name read nothing and handed fastchess `cmd=` (2026-12-04).
row_of()
{
  local row
  row="$(grep -v '^#' "$repo/references.tsv" | awk -F'\t' -v n="$1" 'NF >= 6 && $1 == n { print $2 "|" $6 }' | head -1)"
  [[ -n "$row" ]] || return 0
  echo "$(rooted "${row%%|*}")|${row##*|}"
}

orphans()
{
  ps -eo pid,args | awk '$2 ~ /^\/home\/max\/ws\/engines\// || $2 ~ /chesso$/ || $2 ~ /\/chesso-rated\./ ||
                         $2 ~ /chesso-0178dd8-native$/ || $2 ~ /(^|\/)stockfish$/ || $2 ~ /(^|\/)fastchess$/'
}

# ------------------------------------------------------------------------------------------------ banner
if [[ "$mode" == "banner" ]]; then
  (($# == 2)) || fail "usage: $0 banner <stage> <out> <console>"
  out="$1"
  console="$2"
  grep -q "^S380 $stage, run," "$out/preflight.txt" 2> /dev/null || fail "$out is not an S380 $stage run"
  grep -q "^stage       $stage  tc $tc  hash 128MB  concurrency $cores of $cores cores" "$out/preflight.txt" \
    || [[ "$stage" == o* ]] || fail "$out's preflight does not state the settings"
  grep -q '^run pids    ' "$out/preflight.txt" || fail "no run pids line in $out/preflight.txt"
  ! grep -q "^S380-STAGE-FAILED" "$console" || fail "the stage failed: $(grep -m1 '^S380-STAGE-FAILED' "$console")"
  echo "S380-BANNER-OK $stage $out"
  exit 0
fi

# ------------------------------------------------------------------------------------------------ read
# N1: the census decides each unit this launch played: STANDS records it valid, VOID or REFUSED records it void
# (one more launch allowed, two voids drop it). Only then, and only when every unit of the stage holds a valid run
# or two voids, does the reader run; a launch that played nothing (its units all done) goes straight to it (N6).
if [[ "$mode" == "read" ]]; then
  (($# >= 3)) || fail "usage: $0 read <stage> <out> <console> <method sha> [args]"
  out="$(cd "$1" && pwd)" || fail "no directory $1"
  console="$2"
  method="$3"
  shift 3
  # R4: the census is the one the launch recorded and printed for its watcher, never an argument.
  census="$(sed -n 's/^census      \(.*\)$/\1/p' "$out/preflight.txt" 2> /dev/null | head -1)"
  [[ -n "$census" ]] || fail "no 'census' line in $out/preflight.txt: not a launch this script recorded"
  mapfile -t played < <(causes pending --method "$method" --out "$out" | grep -P '\t')
  if ((${#played[@]})) || [[ "$stage" == o* ]]; then
    launched="$(sed -n 's/^launched    \([0-9.]*\) .*/\1/p' "$out/preflight.txt" 2> /dev/null | head -1)"
    [[ -n "$launched" ]] || fail "no 'launched' line in $out/preflight.txt: not a run this script started"
    read -ra run_pids <<< "$(sed -n 's/^run pids    \([0-9][0-9 ]*\).*/\1/p' "$out/preflight.txt" | head -1)"
    ((${#run_pids[@]} > 0)) || fail "no 'run pids' line in $out/preflight.txt"
    last="$(find "$out" \( -name games.pgn -o -name 'raw_*.tsv' \) -printf '%T@\n' | sort -n | tail -1)"
    [[ -n "$last" ]] || fail "no games.pgn or raw file in $out: the run's end is unknown"
    pid_args=()
    for p in "${run_pids[@]}"; do pid_args+=(--run-pid "$p"); done
    # Review 4, F1: the census path is the launch's own, so every outcome of the census reader on it decides: STANDS
    # is valid; VOID, any REFUSED line, and a census file that does not exist once the run has ended ("no census was
    # taken") are void. Only an outcome that is none of these -- a traceback, an unknown line -- ends the read with an
    # error and no event; for it, and for anything no rule foresaw, the one way out is the coordinator's
    # `unit --event void --ruling --why "<reason>"`, a void by ruling that the reading prints as such.
    if [[ ! -e "$census" ]]; then
      verdict="S152-LOAD: none -- no census was taken ($census does not exist)"
      event=void
    else
      python3 -I adocs/data/S152_load_census.py read "$census" --run-start "$launched" --run-end "${last%.*}" \
        "${pid_args[@]}" > "$out/S152_LOAD.txt" 2>&1
      verdict="$(tail -1 "$out/S152_LOAD.txt")"
      case "$verdict" in
        "S152-LOAD: STANDS") event=valid ;;
        "S152-LOAD: VOID "* | "S152-LOAD: REFUSED "*) event=void ;;
        *) fail "the census reader gave no verdict on $census (${verdict:-nothing}): no unit is recorded; the way out is the coordinator's void by ruling" ;;
      esac
    fi
    echo "$verdict"
    for line in "${played[@]}"; do
      causes unit --method "$method" --unit "${line%%$'\t'*}" --event "$event" \
        --note "${line#*$'\t'}" > /dev/null || fail "the ledger refused ${line%%$'\t'*} $event"
      echo "unit ${line%%$'\t'*}: $event"
    done
  fi
  case "$stage" in
    o | o-calibrate)
      [[ "${verdict:-}" == "S152-LOAD: STANDS" ]] || { echo "S380-READ-VOID $stage $out: abort clause (4)"; exit 1; }
      echo "S380-READ-OK $stage $out: read O with S380_causes.py o-read"
      exit 0
      ;;
    e1-nine | e1-seven) mode_py=e1 ;;
    e2 | e3) mode_py="$stage" ;;
  esac
  if ! causes complete --method "$method" --stage "$stage"; then
    echo "S380-READ-PARTIAL $stage $out: launch the stage again; it plays the units left"
    exit 1
  fi
  # The readers take every unit's first valid run from the ledger, not from this directory (F2 (iii)). Called, not
  # exec'd: `causes` is a function, which exec cannot run (status 127 at e1-nine, e1-seven and e2, 2026-12-05).
  causes "$mode_py" --method "$method" "$@"
  exit $?
fi

# ------------------------------------------------------------------------------------------------ check, run
(($# >= 1)) || fail "usage: $0 $mode $stage <method sha> [<zero reading> | <runs> <price file> <part> [<earlier OUT>]]"
method_arg="$1"
supersede=()   # N4: `--supersede=<the coordinator's reason>`, the last argument, passed to every S380_causes.py run
last_arg="${!#}"
if [[ "$last_arg" == --supersede=* ]]; then
  supersede=(--supersede "${last_arg#--supersede=}")
  set -- "${@:1:$(($# - 1))}"
fi
zero="${2:-}"
price="${3:-}"
part="${4:-}"
previous="${5:-}"
# PATHS: the caller's paths made absolute against the root now, so that `run` reads after its `cd` what `check` read.
# O's runs are one argument of `--run TAG=DIR` and `--record TAG=FILE` pairs, split on blanks as the oracle's line
# splits them; a word that is neither is refused, since no path in it could be made absolute.
case "$stage" in
  e3) [[ -z "$zero" ]] || zero="$(rooted "$zero")" ;;
  o-calibrate | o)
    read -ra words <<< "$zero"
    resolved=()
    for ((k = 0; k < ${#words[@]}; k += 2)); do
      flag="${words[k]}"
      value="${words[k + 1]:-}"
      [[ "$flag" == --run || "$flag" == --record ]] && [[ "$value" =~ ^[a-z0-9]+=.+$ ]] \
        || fail "O's runs are '--run TAG=DIR' and '--record TAG=FILE' pairs, each path one word; not '$flag $value'"
      resolved+=("$flag" "${value%%=*}=$(rooted "${value#*=}")")
    done
    zero="${resolved[*]}"
    [[ -z "$price" ]] || price="$(rooted "$price")"
    [[ -z "$previous" ]] || previous="$(rooted "$previous")"
    ;;
esac
gate="$(causes gate --method "$method_arg" 2>&1 | tail -1)"
[[ "$gate" =~ ^S380-GATE-OK\ ([0-9a-f]{40})$ ]] || fail "the method gate: $gate"
method="${BASH_REMATCH[1]}"
left="$(orphans)"
[[ -z "$left" ]] || fail "processes of an earlier run are alive; end them by PID first: $(tr '\n' ';' <<< "$left")"
harness=(rating.sh references.tsv adocs/data/S380_causes.py adocs/data/S380_stage.sh adocs/data/S379_census.py
         adocs/data/S379_oracle.py adocs/data/S152_load_census.py adocs/data/S152_gauntlet_reading.py
         adocs/data/S267_gauntlet_reading.py adocs/data/S152_select.py tools/error_profile.py tools/ccrl_rating.py
         tools/forfeit_report.py)
git diff --quiet HEAD -- "${harness[@]}" \
  || fail "the harness differs from HEAD: $(git diff --name-only HEAD -- "${harness[@]}" | tr '\n' ' ')"
for f in "${harness[@]}"; do git ls-files --error-unmatch -- "$f" > /dev/null 2>&1 || fail "$f is not committed"; done
grep -qxF "adjudication=\"$adjudication\"" rating.sh || fail "rating.sh's adjudication line is not this stage's"
grep -qxF 'book="$repo/books/8moves_v3.pgn"' rating.sh || fail "rating.sh's book line has moved"
[[ "$(sha256_of books/8moves_v3.pgn)" == "$eightmoves_sha256" ]] || fail "books/8moves_v3.pgn is not the pinned book"
[[ "$(uname -r)" == "$kernel" ]] || fail "kernel $(uname -r), pinned $kernel: DEC-143's A/A first"
got_fc="$(fastchess --version 2> /dev/null | head -1)"
[[ "$got_fc" == "$fastchess_version" ]] || fail "'$got_fc', pinned '$fastchess_version'"
[[ "$(nproc)" == "$cores" ]] || fail "$(nproc) cores, pinned $cores"
command -v ordo > /dev/null || fail "ordo not on PATH"

stamp="$(date +%Y%m%d_%H%M%S)"
if [[ "$mode" == "run" ]]; then out="$repo/.tuning/s380/${stage}_${stamp}"; else out="$repo/.tuning/coord/S380/check_${stage}_${stamp}"; fi
[[ ! -e "$out" ]] || fail "$out already exists"
mkdir -p "$out" || fail "mkdir $out"
record="$out/preflight.txt"
note() { echo "$*" | tee -a "$record"; }
note "S380 $stage, $mode, $(date '+%Y-%m-%d %H:%M:%S %z')"
note "method      $method"
for f in adocs/data/S380_stage.sh adocs/data/S380_causes.py adocs/data/S379_oracle.py adocs/data/S379_census.py; do
  note "script      $f $(sha256_of "$f")"
done
note "head        $(git rev-parse --short HEAD) ($(git show -s --date=iso --format=%cd HEAD))"
note "machine     kernel $(uname -r), $(nproc) cores, load $(cut -d' ' -f1-3 /proc/loadavg)"
note "fastchess   $got_fc; $(ordo --version 2> /dev/null | head -1)"
[[ "$stage" == o* ]] || note "stage       $stage  tc $tc  hash 128MB  concurrency $cores of $cores cores"

check_anchor()
{
  local row bin md5 got
  row="$(row_of "$1")"
  [[ -n "$row" ]] || fail "references.tsv has no row for $1"
  bin="${row%%|*}"
  md5="${row##*|}"
  [[ -x "$bin" ]] || fail "$bin is not executable"
  [[ "$(md5_of "$bin")" == "$md5" ]] || fail "$bin is not md5 $md5"
  got="$(uci_answer "$bin" | sed -n 's/^id name //p' | head -1)"
  [[ "$got" == "$1" ]] || fail "$bin says 'id name $got', references.tsv '$1'"
  note "anchor      $1  $bin  md5 $md5  answers its name"
}
check_claim()
{
  [[ "$(sha256_of "$claim_bin")" == "$claim_sha256" ]] || fail "$claim_bin is not the claim's binary"
  local got
  got="$(uci_answer "$claim_bin" | sed -n 's/^id name //p' | head -1)"
  [[ "$got" == "Chesso 0178dd8 native" ]] || fail "$claim_bin says 'id name $got'"
  note "chesso      $claim_bin  sha256 $claim_sha256  as $claim_name"
}
# A unit's state in the ledger: "launch" if it may be launched, "skip" if it holds a valid run or two voids.
unit_launch()
{
  local got
  got="$(causes unit --method "$method" --unit "$1" --event query 2>&1)"
  case "$got" in
    *"may be launched"*) echo launch ;;
    *"already has a valid run"* | *"is void twice"*) echo skip ;;
    *) echo "error: $got" ;;
  esac
}

# The units this launch plays: E1's hubs the ledger holds neither a valid run nor two voids of; E2 and E3 one run.
units=()
case "$stage" in
  e1-nine | e1-seven)
    if [[ "$stage" == "e1-nine" ]]; then hubs=("${e1_nine_hubs[@]}"); else hubs=("${e1_seven_hubs[@]}"); fi
    declare -A seen=()
    for h in "${hubs[@]}"; do
      IFS='|' read -ra who <<< "$h"
      for a in "${who[@]}"; do [[ -n "${seen[$a]:-}" ]] || { check_anchor "$a"; seen[$a]=1; }; done
      units+=("$h")
    done
    per_unit_rounds="$e1_rounds"
    rate_lo=1317 rate_mid=1222 rate_hi=1132
    ;;
  e2)
    for d in "${e2_defaults[@]}"; do
      IFS='|' read -r a oname otype odefault <<< "$d"
      check_anchor "$a"
      bin="$(row_of "$a")"
      bin="${bin%%|*}"
      uci_answer "$bin" | causes option-check --name "$oname" --type "$otype" \
        --default "$odefault" > /dev/null 2>&1 || fail "$a's option list has no '$oname' of type $otype, default $odefault"
      note "option      $a: $oname $otype default $odefault"
    done
    check_claim
    [[ -d "$syzygy" && "$(find "$syzygy" -maxdepth 1 -name '*.rtbw' | wc -l)" == 145 ]] \
      || fail "$syzygy does not hold the 145 WDL tables of 3-4-5"
    for arm in "${e2_arms[@]}"; do note "arm         $arm"; done
    units=("run")
    per_unit_rounds="$e2_rounds"
    rate_lo=1470 rate_mid=1394 rate_hi=1299
    ;;
  e3)
    [[ -r "$zero" ]] || fail "E3 needs the zero reading's file"
    grep -qxF "# method $method" "$zero" || fail "$zero was not written under method $method"
    grep -qxF "S380-E3-TRIGGER: yes" "$zero" || fail "$zero does not read S380-E3-TRIGGER: yes: E3 is not played (C5c)"
    note "trigger     $zero  sha256 $(sha256_of "$zero")"
    check_claim
    for a in "${e3_anchors[@]}"; do check_anchor "$a"; done
    units=("run")
    per_unit_rounds="$e3_rounds"
    rate_lo=1470 rate_mid=1394 rate_hi=1299
    ;;
  o-calibrate | o)
    [[ -x "$venv_python" ]] || fail "no python-chess at $venv_python"
    [[ -x build/tools/pgn_to_positions ]] || fail "no build/tools/pgn_to_positions: S379's converter"
    [[ -x /usr/games/stockfish ]] || fail "no /usr/games/stockfish"
    [[ -n "$zero" ]] || fail "O needs its runs: --run claim=DIR --run second=DIR [--run pooled10=DIR] [--run pooled30=DIR] as one argument"
    read -ra words <<< "$zero"
    for ((k = 0; k < ${#words[@]}; k += 2)); do   # PATHS: what `run` hands the oracle exists, seen by `check` too
      p="${words[k + 1]#*=}"
      if [[ "${words[k]}" == --run ]]; then [[ -d "$p" ]] || fail "O's run $p is not a directory"
      else [[ -r "$p" ]] || fail "O's record $p is not a readable file"; fi
    done
    note "runs        $zero"
    if [[ "$stage" == "o" ]]; then
      [[ -r "$price" && "$part" =~ ^[1-9][0-9]*$ ]] || fail "O needs the calibration's o_price.tsv and a part number"
      grep -qxF "# method $method" "$price" || fail "$price was not written under method $method"
      line="$(grep -P "^part\t" "$price" | sed -n "${part}p")"
      [[ -n "$line" ]] || fail "$price has no part $part"
      note "part        $part: $line"
      hours="$(cut -f3 <<< "$line" | cut -d' ' -f1)"
      note "expect      $hours h by the calibration; ceiling $(awk -v h="$hours" 'BEGIN { printf "%d", 2 * h * 3600 + 600 }') s"
      if [[ -n "$previous" ]]; then
        grep -qxF "method      $method" "$previous/preflight.txt" 2> /dev/null || fail "$previous is not an O run under this method"
        [[ -s "$previous/raw_o_part$part.tsv" ]] || fail "$previous holds no raw_o_part$part.tsv to resume"
        note "resumes     $previous/raw_o_part$part.tsv  sha256 $(sha256_of "$previous/raw_o_part$part.tsv")"
      fi
    fi
    ;;
esac
if ((${#units[@]} > 0)); then
  todo=()
  for u in "${units[@]}"; do
    name="${u%%|*}"
    state="$(unit_launch "$stage:$name")"
    case "$state" in
      launch) todo+=("$u") ;;
      skip) note "unit        $stage:$name skipped: the ledger holds a valid run or two voids" ;;
      *) fail "the ledger refuses $stage:$name: $state" ;;
    esac
  done
  games=0
  for u in "${todo[@]}"; do
    IFS='|' read -ra who <<< "$u"
    if [[ "$stage" == e1-* ]]; then games=$((games + 2 * per_unit_rounds * (${#who[@]} - 1)));
    elif [[ "$stage" == "e2" ]]; then games=$((2 * per_unit_rounds * ${#e2_arms[@]}));
    else games=$((2 * per_unit_rounds * ${#e3_anchors[@]})); fi
  done
  note "expect      ${#todo[@]} unit(s), $games games: $(awk -v g=$games -v a=$rate_lo -v b=$rate_mid -v c=$rate_hi 'BEGIN { printf "%.2f, %.2f, %.2f h at %d, %d, %d games an hour", g / a, g / b, g / c, a, b, c }'); ceiling $((2 * games * 3600 / rate_hi + 600)) s; disk about $((games * 75 / 1000)) MB at 75 KB a game"
fi
if [[ "$mode" == "check" ]]; then
  echo "S380-CHECK-OK $stage (nothing played; $out holds what this check wrote)"
  exit 0
fi

# The planted repositories of tests/test_s380_stage.py alone may lower the gate's own load bar for a busy machine.
if [[ -n "${S380_LOAD_MAX:-}" ]]; then
  [[ -e "$repo/.s380-test" ]] || fail "S380_LOAD_MAX is set outside a planted test repository"
  load_max="$S380_LOAD_MAX"
  note "load max    $load_max (S380_LOAD_MAX, a planted test repository)"
fi
# R3, R4: the console this stage writes to (recorded with every launch, read by `abandon`) and the census its watcher
# logs, beside it with the same name: `.tuning/<x>.console` and `.tuning/<x>.census`.
console_path="$(readlink -f "/proc/$$/fd/1")"
[[ "$console_path" == *.console ]] || fail "the stage's output goes to '$console_path', not a <name>.console file"
note "census      ${console_path%.console}.census"
waited=0
until awk -v l="$(cut -d' ' -f1 /proc/loadavg)" -v t="$load_max" 'BEGIN { exit !(l <= t) }'; do
  ((waited < 600)) || fail "the one-minute load is $(cut -d' ' -f1 /proc/loadavg), over $load_max after ten minutes"
  sleep 15
  waited=$((waited + 15))
done
pids="$$"
[[ "$(cat "/proc/$PPID/comm" 2> /dev/null)" == "setsid" ]] && pids+=" $PPID"
note "run pids    $pids"
note "launched    $(date +%s.%N) $(date '+%Y-%m-%d %H:%M:%S %z')"
cd "$out" || fail "cd $out"
marked=0
current_unit=""   # R2: a unit launched and not yet played; any exit before its `played` records it void
current_dir=""
on_exit()
{
  local status=$?
  if [[ -n "$current_unit" ]]; then
    causes unit --method "$method" --unit "$current_unit" --event void --note "$current_dir" \
      --why "the stage ended (status $status) after its launch and before its played" > /dev/null 2>&1 \
      && echo "unit $current_unit: void (the stage ended before it was played)"
  fi
  if ((marked == 0)); then echo "S380-STAGE-FAILED $stage: exited before the stage could report $out"; fi
}
trap on_exit EXIT
trap 'exit 143' TERM
trap 'exit 130' INT
trap 'exit 129' HUP

# One fastchess run into its own directory. Valid: fastchess 0, no termination outside the three, no broken-instrument
# line, and S152's clause (2) by tools/forfeit_report.py -- for E2 chesso alone voids, the arms are read per arm.
play()
{
  local dir="$1" rounds="$2" status unexpected broken over
  shift 2
  mkdir -p "$dir"
  # $adjudication is split into its words on purpose, as rating.sh splits its own.
  # shellcheck disable=SC2086
  fastchess "$@" -tournament gauntlet -seeds 1 \
    -openings "file=$repo/books/8moves_v3.pgn" format=pgn order=random \
    -each "tc=$tc" "option.Hash=128" $adjudication -rounds "$rounds" -games 2 -repeat \
    -concurrency "$cores" -recover -pgnout "file=$dir/games.pgn" -log "file=$dir/fastchess.log" \
    > "$dir/console.txt" 2>&1
  status=$?
  unexpected="$(grep -h '^\[Termination' "$dir/games.pgn" 2> /dev/null | grep -cvE '"(normal|adjudication|time forfeit)"' || true)"
  broken="$(grep -ciE 'disconnect|stall|illegal move|crash' "$dir/fastchess.log" 2> /dev/null || true)"
  "$repo/tools/forfeit_report.py" "$dir/games.pgn" --max-pct 1.0 > "$dir/forfeits.txt" 2>&1
  over="$(sed -n 's/^FORFEIT-RATE-EXCEEDED: //p' "$dir/forfeits.txt")"
  [[ "$stage" == "e2" && -n "$over" && "$over" != *"$claim_name"* ]] && over=""
  echo "run $dir: fastchess exited $status, terminations outside the three $unexpected, broken-instrument lines $broken, over the forfeit rate: ${over:-none}" \
    | tee "$dir/census.txt"
  why_void="fastchess exited $status, $unexpected termination(s) outside the three, $broken broken-instrument line(s), over the forfeit rate: ${over:-none}"
  ((status == 0 && unexpected == 0 && broken == 0)) && [[ -z "$over" ]] || return 1
  # R5: every pairing at 2 x rounds games, the pairings the ones asked, before the unit is `played`; `counts` writes
  # its intent and its outcome as rows of the unit (S397), so it takes the method, the unit and any supersede.
  local pairings=$(( $(grep -c '^-engine$' <<< "$(printf '%s\n' "$@")") - 1 ))
  if ! counted="$(causes counts --method "$method" --unit "$stage:$name" --pgn "$dir/games.pgn" --rounds "$rounds" \
    --pairings "$pairings" "${supersede[@]}" 2>&1)"; then
    why_void="the games: $(grep -m1 '^REFUSED' <<< "$counted")"
    echo "run $dir: $why_void" | tee -a "$dir/census.txt"
    return 1
  fi
}
anchor_args()
{
  local a row
  for a in "$@"; do
    row="$(row_of "$a")"
    printf '%s\0%s\0%s\0' -engine "cmd=${row%%|*}" "name=$a"
  done
}

case "$stage" in
  e1-nine | e1-seven | e2 | e3)
    for u in "${todo[@]}"; do
      IFS='|' read -ra who <<< "$u"
      name="${who[0]}"
      left="$(orphans)"
      [[ -z "$left" ]] || fail "before $stage:$name, processes are alive: $(tr '\n' ';' <<< "$left")"
      [[ "$(unit_launch "$stage:$name")" == "launch" ]] || continue
      slug="unit_$(tr -c 'A-Za-z0-9.' '_' <<< "$name" | sed 's/_*$//')"
      if [[ "$stage" == e1-* ]]; then
        mapfile -d '' -t args < <(anchor_args "${who[@]}")
        rounds="$e1_rounds"
      else
        args=(-engine "cmd=$repo/$claim_bin" "name=$claim_name")
        if [[ "$stage" == "e2" ]]; then
          for arm in "${e2_arms[@]}"; do
            IFS='|' read -r aname uci opt <<< "$arm"
            row="$(row_of "$uci")"
            args+=(-engine "cmd=${row%%|*}" "name=$aname")
            [[ -z "$opt" ]] || args+=("option.$opt")
          done
          rounds="$e2_rounds"
        else
          for a in "${e3_anchors[@]}"; do row="$(row_of "$a")"; args+=(-engine "cmd=${row%%|*}" "name=$a"); done
          rounds="$e3_rounds"
        fi
      fi
      # PATHS: every engine's cmd= an executable before the launch is recorded, so a path gone wrong after the `cd`
      # fails the stage here instead of voiding the unit (Leorik 2.1's hub, 2026-12-04, fastchess handed `cmd=`).
      for x in "${args[@]}"; do
        [[ "$x" != cmd=* || (-f "${x#cmd=}" && -x "${x#cmd=}") ]] \
          || fail "before $stage:$name, an engine's '$x' names no executable; nothing is launched"
      done
      causes unit --method "$method" --unit "$stage:$name" --event launch --console "$console_path" \
        --note "$out/$slug" > /dev/null || fail "the ledger refused $stage:$name at its launch"
      current_unit="$stage:$name"
      current_dir="$out/$slug"
      if play "$out/$slug" "$rounds" "${args[@]}"; then
        # Played, not valid: the stage's read records valid or void once S152's census is read (N1).
        causes unit --method "$method" --unit "$stage:$name" --event played \
          --note "$out/$slug" > /dev/null || fail "the ledger refused to record $stage:$name played"
        current_unit=""
      else
        causes unit --method "$method" --unit "$stage:$name" --event void --why "$why_void" \
          --note "$out/$slug" > /dev/null
        current_unit=""
        marked=1
        echo "S380-STAGE-DONE $stage VOID $name $out"
        exit 1
      fi
    done
    dropped=()
    for u in "${units[@]}"; do
      name="${u%%|*}"
      [[ "$(unit_launch "$stage:$name")" == "skip" ]] || continue
      msg="$(causes unit --method "$method" --unit "$stage:$name" --event query 2>&1)"
      [[ "$msg" == *"void twice"* ]] && dropped+=("$name")   # captured, not piped: pipefail would hide the match
    done
    marked=1
    if ((${#dropped[@]})); then echo "S380-STAGE-DONE $stage OK $out; void twice, not played: ${dropped[*]}"; else echo "S380-STAGE-DONE $stage OK $out"; fi
    exit 0
    ;;
  o-calibrate | o)
    read -ra runs <<< "$zero"
    extra=(--calibrate 60)
    if [[ "$stage" == "o" ]]; then
      extra=(--price "$price" --part "$part")
      if [[ -n "$previous" ]]; then
        cp -p "$previous/raw_o_part$part.tsv" "$out/raw_o_part$part.tsv" || fail "cp the raw file to resume"
        extra+=(--resume)
      fi
    fi
    valid=1
    "$venv_python" -I "$repo/adocs/data/S380_causes.py" oracle --method "$method" "${runs[@]}" --out-dir "$out" \
      --workers "$o_workers" "${extra[@]}" "${supersede[@]}" > "$out/oracle.console" 2>&1 || valid=0
    tail -3 "$out/oracle.console"
    marked=1
    if ((valid)); then echo "S380-STAGE-DONE $stage OK $out"; else echo "S380-STAGE-DONE $stage INVALID $out"; fi
    ;;
esac
