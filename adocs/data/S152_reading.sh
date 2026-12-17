#!/usr/bin/env bash
#
# S152: THE CLAIM (DEC-258 (1), DEC-382) -- the anchor probes, then one gauntlet at 10+0.2 and one
# at the second control, on the extended anchor set, each a stage of this one script. The
# pre-registration is S152's step file, section "Pre-registration, 2026-12-02"; this header carries
# its binding parts. Written 2026-12-01/02 in S152's preparation while S369's SPRT held the
# machine, and amended the same night to the coordinator's rulings on the fast check: nothing here
# was run but `bash -n` and its refusals. Smoked on 2026-12-02 before any probe, and the probe's
# sampler fixed then: the step file's section "Installed and smoked, 2026-12-02".
#
#   adocs/data/S152_reading.sh check probe <uci name> <binary> <list name> [<bridge> <bridge>]
#   adocs/data/S152_reading.sh probe <uci name> <binary> <list name> [<bridge> <bridge>]
#   adocs/data/S152_reading.sh check gauntlet
#   adocs/data/S152_reading.sh gauntlet                                  the claim, 10+0.2
#   adocs/data/S152_reading.sh check second <the claim's OUT>
#   adocs/data/S152_reading.sh second <the claim's OUT>                  the second control
#   adocs/data/S152_reading.sh banner <probe|gauntlet|second> <out> <console>
#   adocs/data/S152_reading.sh read <probe|gauntlet|second> <out> <console> <census>
#
# Run from the main tree, `/home/max/ws/chesso`; the script finds the tree from its own path.
#
# NOTHING THAT SHOWS A RESULT IS OPENED BEFORE `read` (the fast check's finding 1). After a run's
# marker the only thing done is `read`, which first applies abort clause (4) as arithmetic --
# `S152_load_census.py read` over the census the watcher logged each minute -- and prints nothing
# else unless it says `S152-LOAD: STANDS`. Only then does it look at the run's marker, and only then
# does it run the reader (or, on a forfeit void, the void-anchor rule's solve and then the reader).
# The run's `report.txt`, `console.txt` and ordo tables are not opened by hand before that. The
# census is read for its own run (S376): from `launched` to games.pgn's last write, every block
# logged against preflight.txt's `run pids`, or `S152-LOAD: REFUSED`.
#
# THE PROBES (before the extended references.tsv is committed). The candidate plays the two bridges
# directly -- chesso is not in a probe (the fast check's finding 2) -- with fastchess under
# `rating.sh`'s own settings: 10+0.2, Hash 128, `8moves_v3.pgn`, rating.sh's adjudication line
# (checked equal to rating.sh's at HEAD), concurrency 12, a gauntlet with the candidate as its
# seed, 100 rounds of two games against each bridge: 400 games, about 19 minutes. The bridges are
# Leorik 2.4 and Weiss 1.1, and a bridge that voids a probe twice is replaced by the next of
# BRIDGE_ORDER not already a bridge. `read probe` admits or rejects by S152_probe.py's rule.
#
# THE PINS FOR THE TWO GAUNTLETS ARE NOT IN THIS FILE. `head`, `bench`, `cand_sha256` and
# `manifest_sha256` are read from `.tuning/coord/S152/pins.env` (gitignored), which the coordinator
# writes after the last commit and the clean build. Refused: a missing file, another key, a key
# twice or not at all, a malformed value, a value that disagrees with what the script finds.
#
# THE MANIFEST. S264's seven less Stash v21.0 (DEC-377 (3)), plus every candidate a probe admitted:
# 6 to 10 anchors, each name present once and only once on the day's list (an ambiguous or missing
# name refuses the run before a game; the anchor is dropped by a manifest commit, under the
# void-anchor rule's minimums, before anything is played).
#
# THE OUTCOMES, WRITTEN BEFORE A GAME (DEC-258 (1), DEC-378, DEC-108).
#   R  the plain mean of the per-anchor solves at 10+0.2; h = t(0.975, n-1) s / sqrt(n)
#      (DEC-369 (1)), printed beside with the spread, the per-anchor line, the fitted line's value
#      at 3000, the near-mark mean and the random-effects interval -- none of them moves the bar.
#   R >= 3000: the mark is met (DEC-258 (1)). R < 3000: it is not. Either reading stands for the
#   engine it was taken on; a re-measurement after a miss plays only an engine that differs by at
#   least one change landed on an SPRT H1, is pre-registered afresh and is read alone -- never
#   pooled with this run, never the better of two. The second control enters neither outcome.
#
# THE ABORT RULE, every run: void, and nothing read -- (1) a crash, disconnect, stall or illegal
# move; (2) forfeits over 1.0 % of an engine's own games, except as the void-anchor rule reads
# them; (3) a banner that is not the pin; (4) another load: `S152_load_census.py`'s verdict, VOID;
# (5) power lost, a hang, an uncommanded reboot; (6) the watcher's ceiling; (7) the owner's stop.
# A gauntlet void restarts from zero (fastchess drops a resumed gauntlet's statistics); a third void
# of the claim for any cause stops for the coordinator; an anchor that crashes, stalls or plays an
# illegal move in two runs is dropped (a manifest commit between the void and the restart).
#
# THE RULE FOR AN ANCHOR THAT VOIDS A RUN (DEC-370 generalised). rating.sh voids on the forfeit rate
# and every breach is an anchor's rate over 1.0 %, chesso within it: at most two anchors over it,
# at least six left, at least two of those within 200 of 3000 on the run's list -> `read` solves the
# rest with `S152_gauntlet_solve.sh` and reads them. Anything else: void.
#
# NO COMMIT FROM THE 10+0.2 GAUNTLET'S LAUNCH TO THE SECOND CONTROL'S END (DEC-369 (7)), but the
# manifest commit the restart rule above names; every gauntlet stage refuses a HEAD that is not
# `head`.

set -uo pipefail

# THE FIXED PINS, read on 2026-12-01 and checked as they stand.
kernel="7.2.15-76070215-generic"
fastchess_version="fastchess alpha 1.8.1 20260720-daa3ea2"
cores="12"
eightmoves_sha256="5835239f88cc2c7511b177c32392a69f3ede21819cf0616f80a7f907cd21d17e"
list_url="https://computerchess.org.uk/ccrl/404/rating_list_all.html"
load_max="3.00"
probe_rounds="100"
# rating.sh's adjudication line, byte for byte; the probe refuses if rating.sh's has moved.
adjudication="-draw movenumber=40 movecount=8 score=10 -resign movecount=3 score=400 twosided=true"
# The second control, ruled by the coordinator before the claim launches (the step file's
# proposal, DEC-265's form): 30+0.6, DEC-382 (5). `second` and `check second` refuse a value
# that is not base+increment, and the claim's own 10+0.2.
second_tc="30+0.6"

# The six incumbents as references.tsv holds them (S087, S088, S264): uci name, binary, list
# name, md5. Stash v21.0 is out of the set (DEC-377 (3)) and refused if present.
incumbents="Blunder 7.1.0|/home/max/ws/engines/blunder-7.1.0.bin|Blunder 7.1.0|294d3252a337c7b3814d169227de7082
Leorik 2.1|/home/max/ws/engines/Leorik-2.1.bin|Leorik 2.1|8300612936009ae7298aa1e59e6c3c7a
Blunder 8.5.5|/home/max/ws/engines/blunder-8.5.5.bin|Blunder 8.5.5|e354234b0929cf9d8f2b42b149509065
Leorik 2.4|/home/max/ws/engines/Leorik-2.4.bin|Leorik 2.4|8e53f8903322383a831e1e0a8a8630bc
Weiss 1.1|/home/max/ws/engines/weiss-1.1.bin|Weiss 1.1|a7868b74724741e357ae6c3ea23f3ecf
Stash v30.0|/home/max/ws/engines/stash-30.0.bin|Stash 30.0|36cc28332b5bad10c05589d474c165cb"
# The bridges a probe may use, in order: the first two by default, and a bridge that voids a
# probe twice is replaced by the next one not already a bridge (Stash v30.0 is not here: its family
# is the one whose v21.0 hung).
BRIDGE_ORDER=("Leorik 2.4" "Weiss 1.1" "Blunder 8.5.5" "Leorik 2.1" "Blunder 7.1.0")

stage="${1:-}"
case "$stage" in
  check) mode="check"; run="${2:-}"; shift 2 2> /dev/null || true ;;
  banner) mode="banner"; run="${2:-}"; shift 2 2> /dev/null || true ;;
  read) mode="read"; run="${2:-}"; shift 2 2> /dev/null || true ;;
  probe | gauntlet | second) mode="run"; run="$stage"; shift ;;
  *)
    echo "usage: $0 check|probe|gauntlet|second|banner|read ... (see the header)" >&2
    exit 2
    ;;
esac
case "$run" in
  probe | gauntlet | second) ;;
  *) echo "usage: $0 $stage <probe|gauntlet|second> ..." >&2; exit 2 ;;
esac
args=("$@")

# Every refusal prints the marker the run's watcher waits on (WATCHERS, DEC-061).
fail()
{
  local marker
  case "$mode:$run" in
    check:*) marker="S152-CHECK-FAILED" ;;
    banner:*) marker="S152-BANNER-MISMATCH" ;;
    read:*) marker="S152-READ-REFUSED" ;;
    run:probe) marker="S152-PROBE-RUN-FAILED" ;;
    *) marker="RATING-RUN-FAILED" ;;
  esac
  echo "$marker: S152 $run: $*" >&2
  exit 1
}

repo="$(cd -- "$(dirname -- "$0")/../.." && pwd)" || fail "cannot find the tree from $0"
cd "$repo" || fail "cd $repo"
coord="$repo/.tuning/coord/S152"
sha256_of() { sha256sum "$1" 2> /dev/null | cut -d' ' -f1; }
md5_of() { md5sum "$1" 2> /dev/null | cut -d' ' -f1; }
# Asking an engine `uci` (S370): `uci_answer` prints its whole answer, CR stripped, and sends `quit`
# only once `uciok` is in it, the engine has ended, or 100 polls of 0.05 s have passed, a backstop
# the engine's own `timeout -k 1 5` reaches first. Until S370 `uci` and `quit` went in one write, and
# Asymptote 0.8 and Daydreamer 2.0.0-pre2 exit unanswered on a `quit` already in their input (this
# step's install, 2026-12-02): TOOLCHAIN.md's "The chess oracle, and the one way to ask it that
# lies" race, reached through `uci`. rating.sh's identify() asks the same way, so a probe still
# refuses what rating.sh would. Status 2, and nothing printed, when no scratch directory can be made.
uci_answer()
{
  local dir
  dir="$(mktemp -d "${TMPDIR:-/tmp}/s152-uci.XXXXXX")" || return 2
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
ask_id()
{
  local answer
  answer="$(uci_answer "$1")" || return 2
  { sed -n 's/^id name //p' <<< "$answer" | head -1; } || true
}

# The arguments each stage takes.
bridges=("${BRIDGE_ORDER[0]}" "${BRIDGE_ORDER[1]}")
case "$mode:$run" in
  banner:*)
    ((${#args[@]} == 2)) || fail "usage: $0 banner $run <out> <console>"
    out="${args[0]}"
    console="${args[1]}"
    [[ -d "$out" && -r "$console" ]] || fail "usage: $0 banner $run <out> <console>"
    ;;
  read:*)
    ((${#args[@]} == 3)) || fail "usage: $0 read $run <out> <console> <census>"
    out="${args[0]}"
    console="${args[1]}"
    census="${args[2]}"
    [[ -d "$out" && -r "$console" && -r "$census" ]] || fail "usage: $0 read $run <out> <console> <census>"
    out="$(cd "$out" && pwd)"
    ;;
  *:probe)
    ((${#args[@]} == 3 || ${#args[@]} == 5)) \
      || fail "usage: $0 [check] probe <uci name> <binary> <list name> [<bridge> <bridge>]"
    cand_uci="${args[0]}"
    cand_bin="${args[1]}"
    cand_list="${args[2]}"
    if ((${#args[@]} == 5)); then
      bridges=("${args[3]}" "${args[4]}")
      [[ "${bridges[0]}" != "${bridges[1]}" ]] || fail "the same bridge twice"
      for b in "${bridges[@]}"; do
        printf '%s\n' "${BRIDGE_ORDER[@]}" | grep -qxF -- "$b" || fail "'$b' is not in the bridge order (${BRIDGE_ORDER[*]})"
      done
    fi
    ;;
  *:gauntlet) ((${#args[@]} == 0)) || fail "usage: $0 [check] gauntlet" ;;
  *:second)
    ((${#args[@]} == 1)) || fail "usage: $0 [check] second <the claim's OUT>"
    claim_out="$(cd "${args[0]}" 2> /dev/null && pwd)" || fail "no directory ${args[0]}"
    # Only after a claim that `read` found valid (the fast check's finding 5).
    grep -q '^S152-VALID ' "$claim_out/S152_VALID.txt" 2> /dev/null \
      || fail "$claim_out has no S152_VALID.txt: the claim's run did not end valid under 'read'"
    [[ "$(tail -1 "$claim_out/S152_LOAD.txt" 2> /dev/null)" == "S152-LOAD: STANDS" ]] || fail "$claim_out's census does not stand"
    grep -q '^tc 10+0.2  hash 128MB' "$claim_out/report.txt" 2> /dev/null || fail "$claim_out is not a 10+0.2 run"
    [[ -s "$claim_out/ccrl_list.html" ]] || fail "$claim_out holds no ccrl_list.html"
    ;;
esac

# The second control must be a ruled base+increment, never the claim's own 10+0.2.
if [[ "$run" == "second" && "$mode" != "read" ]]; then
  [[ "$second_tc" =~ ^[0-9]+(\.[0-9]+)?\+[0-9]+(\.[0-9]+)?$ ]] \
    || fail "second_tc is '$second_tc', not a ruled base+increment: the coordinator rules the second control first"
  [[ "$second_tc" != "10+0.2" ]] || fail "the second control cannot be the claim's own 10+0.2"
fi

# NOTHING FROM THE CALLER'S ENVIRONMENT SETS WHAT IS PLAYED.
for name in TC HASH ROUNDS REF CAND OUT MANIFEST CONCURRENCY FORFEIT_MAX_PCT SRAND AA \
            BARE_FEN RELAY_PYTHON SPRT_BOUNDS SPRT_ROUNDS; do
  [[ -z "${!name+set}" ]] || fail "$name is set in the environment ('${!name}'); this run is booked without it"
done

# ------------------------------------------------------------------------------- read
# The census first; nothing else is printed unless it stands.
if [[ "$mode" == "read" ]]; then
  launched="$(sed -n 's/^launched    \([0-9.]*\) .*/\1/p' "$out/preflight.txt" 2> /dev/null | head -1)"
  [[ -n "$launched" ]] || fail "no 'launched' line in $out/preflight.txt: not a run this script started"
  # The census is read for this run (S376): from its first game to its end, games.pgn's last write
  # (fastchess writes each game as it ends), every block logged against the PIDs the stage recorded
  # just before it started the run -- the run's own files, never an argument. A run launched before
  # S376 recorded none, and is refused here: its census cannot be tied to it.
  read -ra run_pids <<< "$(sed -n 's/^run pids    \([0-9][0-9 ]*\).*/\1/p' "$out/preflight.txt" | head -1)"
  ((${#run_pids[@]} > 0)) || fail "no 'run pids' line in $out/preflight.txt: launched before S376, its census cannot be tied to it"
  [[ -s "$out/games.pgn" ]] || fail "no games.pgn in $out: the run's end is unknown, and no game was played to read"
  ended="$(stat -c %Y "$out/games.pgn")" || fail "cannot read games.pgn's last write in $out"
  pid_args=()
  for p in "${run_pids[@]}"; do pid_args+=(--run-pid "$p"); done
  python3 -I adocs/data/S152_load_census.py read "$census" --run-start "$launched" --run-end "$ended" \
    "${pid_args[@]}" > "$out/S152_LOAD.txt" 2>&1
  verdict="$(tail -1 "$out/S152_LOAD.txt")"
  echo "$verdict"
  if [[ "$verdict" != "S152-LOAD: STANDS" ]]; then
    echo "S152-READ-VOID $run $out: abort clause (4) or an untestable census; nothing of the run is read"
    exit 1
  fi
  case "$run" in
    probe)
      grep -q "^S152-PROBE-RUN-DONE OK $out\$" "$console" || {
        echo "S152-READ-VOID probe $out: $(grep -E '^S152-PROBE-RUN-(DONE|FAILED)' "$console" | tail -1)"
        echo "  the void's cause, from the log and the PGN (no result read):"
        grep -iE 'disconnect|stall|illegal move|crash' "$out/fastchess.log" 2> /dev/null | head -5 | sed 's/^/  log: /'
        grep -A0 '^FORFEIT-RATE-EXCEEDED' "$out/forfeits.txt" 2> /dev/null | sed 's/^/  /'
        exit 1
      }
      python3 -I adocs/data/S152_probe.py read "$out" --console "$console"
      exit $?
      ;;
    gauntlet | second)
      if grep -q "^RATING-RUN-DONE rated OK $out\$" "$console"; then
        dir="$out"
        basis="rated-ok"
      elif grep -q "^RATING-RUN-DONE rated INVALID $out\$" "$console"; then
        # tools/forfeit_report.py prints every engine over the rate on ONE line, joined by ", ";
        # it is split here, which holds because no manifest name contains ", " -- refused first.
        # Until 2026-12-02 the line was taken as one engine, and two over the rate voided a run the
        # rule reads (the fast check of the manifest commit, DEC-383).
        while IFS= read -r name; do
          [[ "$name" != *", "* ]] || fail "references.tsv's uci name '$name' holds ', ': FORFEIT-RATE-EXCEEDED cannot be split"
        done < <(grep -v '^#' references.tsv | awk -F'\t' 'NF >= 3 { print $1 }')
        mapfile -t over < <(sed -n 's/^FORFEIT-RATE-EXCEEDED: //p' "$out/forfeits.txt" 2> /dev/null | sed 's/, /\n/g')
        if ((${#over[@]} < 1 || ${#over[@]} > 2)); then
          echo "S152-READ-VOID $run $out: ${#over[@]} engine(s) over the forfeit rate, or another breach; restart from zero"
          grep -iE 'disconnect|stall|illegal move|crash' "$out/fastchess.log" 2> /dev/null | head -5 | sed 's/^/  log: /'
          exit 1
        fi
        dir="$out/void_anchor_solve"
        if ! nice -n 19 adocs/data/S152_gauntlet_solve.sh "$out" "$dir" "${over[@]}" > "$out/void_anchor_solve.console" 2>&1; then
          echo "S152-READ-VOID $run $out: the void-anchor rule does not hold -- $(grep -m1 'S152-SOLVE-FAILED' "$out/void_anchor_solve.console")"
          exit 1
        fi
        basis="void-anchor ${over[*]}"
      else
        echo "S152-READ-VOID $run $out: no RATING-RUN-DONE line in $console; restart from zero"
        exit 1
      fi
      if [[ "$run" == "gauntlet" ]]; then
        head="$(sed -n 's/^pins        head=\([0-9a-f]*\) .*/\1/p' "$out/preflight.txt" | head -1)"
        python3 -I adocs/data/S152_gauntlet_reading.py "$dir" --head "$head" \
          --ratings adocs/data/S152_anchor_ratings_2026-11-28.tsv \
          && echo "S152-VALID $basis $dir" > "$out/S152_VALID.txt"
      else
        claim="$(sed -n 's/^claim       \(.*\)$/\1/p' "$out/preflight.txt" | head -1)"
        claim_dir="$(sed -n 's/^S152-VALID [^/]* \(\/.*\)$/\1/p' "$claim/S152_VALID.txt" 2> /dev/null)"
        [[ -n "$claim_dir" ]] || fail "the claim's $claim/S152_VALID.txt names no directory"
        head="$(sed -n 's/^pins        head=\([0-9a-f]*\) .*/\1/p' "$out/preflight.txt" | head -1)"
        python3 -I adocs/data/S152_gauntlet_reading.py "$claim_dir" --head "$head" \
          --ratings adocs/data/S152_anchor_ratings_2026-11-28.tsv --beside "$dir" \
          && echo "S152-VALID $basis $dir" > "$out/S152_VALID.txt"
      fi
      exit $?
      ;;
  esac
fi

# THE PINS (the two gauntlets only).
head=""
bench=""
cand_sha256=""
manifest_sha256=""
pins_sha256=""
if [[ "$run" != "probe" ]]; then
  pins_file="$coord/pins.env"
  [[ -f "$pins_file" ]] || fail "no pins file $pins_file; write it after the last commit and the clean build"
  while IFS= read -r line || [[ -n "$line" ]]; do
    case "$line" in "" | "#"*) continue ;; esac
    [[ "$line" =~ ^(head|bench|cand_sha256|manifest_sha256)=([0-9a-f]+)$ ]] \
      || fail "$pins_file: '$line' is not head=, bench=, cand_sha256= or manifest_sha256= with a bare value"
    key="${BASH_REMATCH[1]}"
    [[ -z "${!key}" ]] || fail "$pins_file sets $key twice"
    printf -v "$key" '%s' "${BASH_REMATCH[2]}"
  done < "$pins_file"
  [[ "$head" =~ ^[0-9a-f]{7,40}$ ]] || fail "$pins_file: head is '$head', not a sha of 7 to 40 hex"
  [[ "$bench" =~ ^[1-9][0-9]*$ ]] || fail "$pins_file: bench is '$bench', not a node count"
  [[ "$cand_sha256" =~ ^[0-9a-f]{64}$ ]] || fail "$pins_file: cand_sha256 is '$cand_sha256', not a sha256"
  [[ "$manifest_sha256" =~ ^[0-9a-f]{64}$ ]] || fail "$pins_file: manifest_sha256 is '$manifest_sha256', not a sha256"
  pins_sha256="$(sha256_of "$pins_file")"
  head_full="$(git rev-parse --verify --quiet "$head^{commit}")" || fail "head $head names no commit"
  [[ "$(git rev-parse HEAD)" == "$head_full" ]] || fail "HEAD is $(git rev-parse --short HEAD), not the pinned $head"
  head="$(git rev-parse --short "$head_full")"
fi
head_short="$(git rev-parse --short HEAD)" || fail "git cannot read HEAD"

# THE TREE: the engine's sources and the harness are HEAD's.
git diff --quiet HEAD -- src cmake CMakeLists.txt \
  || fail "src/, cmake/ or CMakeLists.txt differ from HEAD: $(git diff --name-only HEAD -- src cmake CMakeLists.txt | head -3 | tr '\n' ' ')"
untracked="$(git ls-files --others --exclude-standard -- src cmake | head -3)"
[[ -z "$untracked" ]] || fail "untracked files under src/ or cmake/: $untracked"
harness=(rating.sh references.tsv books/8moves_v3.pgn tools/ccrl_rating.py tools/trim_console.py
         tools/forfeit_report.py adocs/data/S152_probe.py adocs/data/S152_gauntlet_reading.py
         adocs/data/S152_gauntlet_solve.sh adocs/data/S152_load_census.py adocs/data/S152_select.py
         adocs/data/S267_gauntlet_reading.py)
git diff --quiet HEAD -- "${harness[@]}" \
  || fail "the harness differs from HEAD: $(git diff --name-only HEAD -- "${harness[@]}" | tr '\n' ' ')"
grep -qxF "adjudication=\"$adjudication\"" rating.sh \
  || fail "rating.sh's adjudication line is not this script's: the probe would not play rating.sh's settings"

# THE MACHINE AND THE TOOLS.
[[ "$(uname -r)" == "$kernel" ]] || fail "kernel $(uname -r), pinned $kernel: DEC-143's A/A first"
got_fc="$(fastchess --version 2> /dev/null | head -1)"
[[ "$got_fc" == "$fastchess_version" ]] || fail "'$got_fc', pinned '$fastchess_version': DEC-143's A/A first"
[[ "$(nproc)" == "$cores" ]] || fail "$(nproc) cores, pinned $cores"
command -v ordo > /dev/null || fail "ordo not on PATH"
command -v curl > /dev/null || fail "curl not on PATH"
[[ "$(sha256_of books/8moves_v3.pgn)" == "$eightmoves_sha256" ]] || fail "books/8moves_v3.pgn is not the pinned book"
read -r load_1min _ < /proc/loadavg || fail "cannot read /proc/loadavg"
governor="$(cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor 2> /dev/null || echo unknown)"

# THE MANIFEST: references.tsv's rows as uci|binary|list|md5.
manifest_rows="$(grep -v '^#' references.tsv | awk -F'\t' 'NF >= 6 { print $1 "|" $2 "|" $3 "|" $6 }')"
row_of() { grep -F -- "$1|" <<< "$manifest_rows" | awk -F'|' -v n="$1" '$1 == n' | head -1; }

if [[ "$mode" == "banner" ]]; then
  want=()
  case "$run" in
    probe)
      mapfile -t names < <(cut -f1 "$out/manifest.tsv" 2> /dev/null)
      ((${#names[@]} == 3)) || fail "no three-row manifest.tsv in $out"
      esc() { sed 's/[.[\*^$+?(){}|]/\\&/g' <<< "$1"; }
      want=("^probe       $(esc "${names[0]}") against $(esc "${names[1]}") and $(esc "${names[2]}")$"
            "^tc 10\\+0\\.2  hash 128MB  concurrency 12 of 12 cores$"
            "^rounds ${probe_rounds}  -> 400 games$"
            "^book        8moves_v3\\.pgn$"
            "^output      ${out}$")
      grep -qE "^Started game 1 of 400 \\(" "$out/console.txt" 2> /dev/null || fail "no 'Started game 1 of 400' in $out/console.txt yet"
      grep -q "chesso" "$out/manifest.tsv" && fail "chesso is in the probe's manifest"
      ;;
    gauntlet | second)
      [[ "$(sha256_of "$out/pins.env")" == "$pins_sha256" ]] || fail "$out/pins.env is not the pins file this stage read"
      snap="$(ls -t "${TMPDIR:-/tmp}"/chesso-rated.* 2> /dev/null | head -1)"
      [[ -n "$snap" ]] || fail "no ${TMPDIR:-/tmp}/chesso-rated.* snapshot: has rating.sh started?"
      [[ "$(sha256_of "$snap")" == "$cand_sha256" ]] || fail "the snapshot $snap is not cand_sha256"
      n="$(wc -l <<< "$manifest_rows")"
      names="$(cut -d'|' -f1 <<< "$manifest_rows" | paste -sd' ')"
      if [[ "$run" == "gauntlet" ]]; then tc_re="10\\+0\\.2"; else tc_re="$(sed 's/[.+]/\\&/g' <<< "$second_tc")"; fi
      want=("^mode        rated$"
            "^candidate   Chesso ${head}[0-9a-f]* native$"
            "^pgn name    chesso-${head}[0-9a-f]*$"
            "^opponents   $(sed 's/[.[\*^$+?(){}|]/\\&/g' <<< "$names")$"
            "^tc ${tc_re}  hash 128MB  concurrency 12 of 12 cores$"
            "^rounds 334  -> $((668 * n)) games$"
            "^book        8moves_v3\\.pgn$"
            "^output      ${out}$")
      grep -qE "^Started game 1 of $((668 * n)) \\(" "$out/console.txt" 2> /dev/null \
        || fail "no 'Started game 1 of $((668 * n))' in $out/console.txt yet"
      ! grep -qE "^(diff        |uncommitted at launch: [1-9])" "$console" \
        || fail "the banner reports a candidate.diff or tracked edits: not a clean HEAD"
      ;;
  esac
  # The banner lines are read with grep -q: nothing of the run is printed.
  for re in "${want[@]}"; do
    grep -qE -- "$re" "$console" || fail "no line matching /$re/ in $console"
  done
  ! grep -q "^WARNING: the one-minute load average" "$console" || fail "the harness warned of load in $console"
  echo "S152-BANNER-OK $run $out head $head_short"
  exit 0
fi

stamp="$(date +%Y%m%d_%H%M%S)"
slug=""
[[ "$run" == "probe" ]] && slug="_$(tr -c 'A-Za-z0-9.' '_' <<< "$cand_uci" | sed 's/_*$//')"
if [[ "$mode" == "run" ]]; then
  out="$repo/.tuning/s152_${run}${slug}_${stamp}"
else
  out="$coord/check_${run}${slug}_${stamp}"
fi
[[ ! -e "$out" ]] || fail "$out already exists"
mkdir -p "$out" || fail "mkdir $out"
record="$out/preflight.txt"
note() { echo "$*" | tee -a "$record"; }

note "S152 $run, $mode, $(date '+%Y-%m-%d %H:%M:%S %z')"
if [[ "$run" != "probe" ]]; then
  note "pins        head=$head bench=$bench cand_sha256=$cand_sha256 manifest_sha256=$manifest_sha256"
  note "pins file   $pins_file, sha256 $pins_sha256"
  cp -p "$pins_file" "$out/pins.env" || fail "cp $pins_file $out/pins.env"
fi
note "head        $head_short ($(git show -s --date=iso --format=%cd HEAD))"
note "machine     kernel $(uname -r), $(nproc) cores, governor $governor (read, not set), load $load_1min"
note "fastchess   $got_fc; $(ordo --version 2> /dev/null | head -1)"

# THE CANDIDATE, chesso, for the two gauntlets only: build/src/chesso clean at HEAD, the pinned
# bytes and bench, the tracked tree HEAD's (S349's rating.sh refuses a clean build beside an edit).
if [[ "$run" != "probe" ]]; then
  git diff --quiet HEAD \
    || fail "tracked files differ from HEAD: $(git diff --name-only HEAD | head -3 | tr '\n' ' ')-- rating.sh refuses a clean build then (S349)"
  binary="$repo/build/src/chesso"
  [[ -x "$binary" ]] || fail "no $binary; cmake --build build -j12 at HEAD first"
  newer="$(find src cmake CMakeLists.txt -type f -newer "$binary" 2> /dev/null | head -3)"
  [[ -z "$newer" ]] || fail "sources newer than $binary: $newer"
  id="$(ask_id "$binary")" || fail "no scratch directory under ${TMPDIR:-/tmp} to ask $binary for its name"
  [[ "$id" =~ ^Chesso\ ([0-9a-f]+)\ native$ ]] || fail "$binary says 'id name $id', not 'Chesso <sha> native'"
  [[ "$head" == "${BASH_REMATCH[1]}"* || "${BASH_REMATCH[1]}" == "$head"* ]] || fail "$binary was built from ${BASH_REMATCH[1]}, not $head"
  got_bench="$("$binary" bench 2> /dev/null | tail -1 | awk '{ print $1 }')"
  [[ "$got_bench" == "$bench" ]] || fail "$binary benches '$got_bench', pinned $bench"
  [[ "$(sha256_of "$binary")" == "$cand_sha256" ]] || fail "$binary is not cand_sha256"
  note "candidate   $binary: id name $id, bench $got_bench, sha256 $cand_sha256"
fi

# THE ANCHORS.
check_row()
{ # uci|binary|list|md5: executable, its md5, its name
  local uci bin ccrl md5 got
  IFS='|' read -r uci bin ccrl md5 <<< "$1"
  [[ -x "$bin" ]] || fail "$bin is not executable"
  [[ "$(md5_of "$bin")" == "$md5" ]] || fail "$bin is not md5 $md5"
  got="$(ask_id "$bin")" || fail "no scratch directory under ${TMPDIR:-/tmp} to ask $bin for its name"
  [[ "$got" == "$uci" ]] || fail "$bin says 'id name $got', the manifest '$uci'"
  note "anchor      $uci ($ccrl)  md5 $md5  answers its name"
}
list_names=()
case "$run" in
  probe)
    [[ -x "$cand_bin" ]] || fail "$cand_bin is not executable"
    got="$(ask_id "$cand_bin")" || fail "no scratch directory under ${TMPDIR:-/tmp} to ask $cand_bin for its name"
    [[ "$got" == "$cand_uci" ]] || fail "$cand_bin says 'id name $got', not '$cand_uci'"
    for b in "${bridges[@]}"; do [[ "$b" != "$cand_uci" ]] || fail "the candidate is a bridge"; done
    cand_md5="$(md5_of "$cand_bin")"
    note "probing     $cand_uci ($cand_list)  $cand_bin  md5 $cand_md5"
    uci_answer "$cand_bin" > "$out/options.txt" || fail "no scratch directory under ${TMPDIR:-/tmp} to ask $cand_bin for its options"
    grep -q '^uciok' "$out/options.txt" || fail "$cand_bin did not answer uciok within 5 s"
    while IFS= read -r line; do note "            $line"; done < <(grep -E '^option name (Threads|Hash) ' "$out/options.txt")
    printf '%s\t%s\t%s\t%s\t%s\t%s\n' "$cand_uci" "$cand_bin" "$cand_list" "probe" "probe" "$cand_md5" > "$out/manifest.tsv"
    list_names+=("$cand_list")
    for b in "${bridges[@]}"; do
      pinned="$(grep -F -- "$b|" <<< "$incumbents" | head -1)"
      [[ -n "$pinned" && "$(row_of "$b")" == "$pinned" ]] || fail "references.tsv's $b row is not the pinned one"
      check_row "$pinned"
      grep -v '^#' references.tsv | awk -F'\t' -v n="$b" '$1 == n' >> "$out/manifest.tsv"
      list_names+=("$(cut -d'|' -f3 <<< "$pinned")")
    done
    ((3 == $(wc -l < "$out/manifest.tsv"))) || fail "the probe's manifest is not three rows"
    ;;
  gauntlet | second)
    [[ "$(sha256_of references.tsv)" == "$manifest_sha256" ]] || fail "references.tsv is not manifest_sha256"
    ! grep -q '^Stash v21\.0|' <<< "$manifest_rows" || fail "Stash v21.0 is in references.tsv; it left the set (DEC-377 (3))"
    while IFS= read -r pinned; do
      [[ "$(row_of "${pinned%%|*}")" == "$pinned" ]] || fail "references.tsv's ${pinned%%|*} row is not the pinned one"
    done <<< "$incumbents"
    n_anchors="$(wc -l <<< "$manifest_rows")"
    ((n_anchors >= 6 && n_anchors <= 10)) || fail "$n_anchors anchors in references.tsv, not 6 to 10"
    while IFS= read -r row; do
      # `read` splits FORFEIT-RATE-EXCEEDED on ", ": no uci name may hold it.
      [[ "${row%%|*}" != *", "* ]] || fail "references.tsv's uci name '${row%%|*}' holds ', ': FORFEIT-RATE-EXCEEDED could not be split"
      check_row "$row"
      list_names+=("$(cut -d'|' -f3 <<< "$row")")
    done <<< "$manifest_rows"
    note "manifest    references.tsv, $n_anchors anchors, sha256 $manifest_sha256: $((668 * n_anchors)) games"
    ;;
esac

# THE LIST: the day's page, fetched once by curl with its own client string (it names nobody) and
# reused the same day; validated before a game. The second control reads the claim's own page,
# and only after a claim that `read` found valid.
page="$out/ccrl_list.html"
if [[ "$run" == "second" ]]; then
  [[ "$(sha256_of "$claim_out/pins.env")" == "$pins_sha256" ]] || fail "$claim_out was played under other pins"
  cp -p "$claim_out/ccrl_list.html" "$page" || fail "cp the claim's list page"
  note "claim       $claim_out"
  note "list        the claim's own page, $claim_out/ccrl_list.html"
else
  mkdir -p "$coord/list" || fail "mkdir $coord/list"
  day_page="$coord/list/ccrl_$(date +%F).html"
  if [[ ! -s "$day_page" ]]; then
    if ! curl -sSL --fail --max-time 120 -o "$day_page.part" "$list_url"; then
      rm -f "$day_page.part"
      fail "the list at $list_url did not answer; nothing was played -- retry later"
    fi
    mv "$day_page.part" "$day_page" || fail "mv $day_page"
    note "list        fetched now into $day_page"
  else
    note "list        the day's page, fetched earlier today: $day_page"
  fi
  (($(stat -c %s "$day_page") > 1000000)) || fail "$day_page is under 1 MB: not the list"
  cp -p "$day_page" "$page" || fail "cp $day_page $page"
fi
[[ "$mode" == "run" ]] || mv "$page" "$out/ccrl_check.html"
[[ "$mode" == "run" ]] && check_page="$page" || check_page="$out/ccrl_check.html"
computed="$(grep -o 'Computed on [A-Z][a-z]* [0-9]*, [0-9]*' "$check_page" | head -1)"
[[ -n "$computed" ]] || fail "the list page has no 'Computed on' line"
# Each name once and only once on the page: tools/ccrl_rating.py takes the first match silently.
unique="$(python3 -I adocs/data/S152_select.py --unique "$check_page" "${list_names[@]}" 2>&1)" \
  || fail "the list and the manifest disagree, nothing played: $unique -- drop the anchor by a manifest commit under the void-anchor rule's minimums"
ratings="$(python3 -I tools/ccrl_rating.py --cache "$check_page" "${list_names[@]}")" \
  || fail "an anchor is not on the list page; nothing was played"
note "list        $(stat -c %s "$check_page") bytes, md5 $(md5_of "$check_page"), $computed"
while IFS= read -r line; do note "            $line"; done <<< "$ratings"
if [[ "$run" != "probe" ]]; then
  near="$(awk -F'\t' '$2 >= 2800 && $2 <= 3200' <<< "$ratings" | wc -l)"
  ((near >= 2)) || fail "$near anchors rated within 200 of 3000 on this list, under 2"
fi

case "$run" in
  probe)
    note "expect      400 games, about 19 minutes (1299 games an hour, S264's smoke); ceiling 3600 s"
    cmd=(probe)
    ;;
  gauntlet)
    cmd=(env OUT="$out" "$repo/rating.sh")
    note "expect      $((668 * n_anchors)) games at 10+0.2: $(awk -v g=$((668 * n_anchors)) 'BEGIN { printf "%.1f to %.1f h at 1470 to 1299 games an hour", g / 1470, g / 1299 }'); ceiling $((2 * 668 * n_anchors * 3600 / 1299)) s"
    ;;
  second)
    k="$(awk -v t="$second_tc" 'BEGIN { split(t, a, "+"); printf "%.3f", (a[1] + 60 * a[2]) / 22 }')"
    cmd=(env OUT="$out" TC="$second_tc" "$repo/rating.sh")
    note "expect      $((668 * n_anchors)) games at $second_tc, k $k: $(awk -v g=$((668 * n_anchors)) -v k="$k" 'BEGIN { printf "%.1f to %.1f h", g * k / 1470, g * k / 1299 }'); ceiling $(awk -v g=$((668 * n_anchors)) -v k="$k" 'BEGIN { printf "%d", 2 * g * k * 3600 / 1299 }') s"
    ;;
esac
note "cwd         $out (fastchess's config.json lands here)"
note "command     ${cmd[*]}"
if [[ "$mode" == "check" ]]; then
  echo "S152-CHECK-OK $run (nothing played; $out holds what this check wrote)"
  exit 0
fi

# A QUIET MACHINE AT THE FIRST GAME: the one-minute load at or under load_max, waited for up to ten
# minutes and refused after that.
waited=0
until awk -v l="$(cut -d' ' -f1 /proc/loadavg)" -v t="$load_max" 'BEGIN { exit !(l <= t) }'; do
  ((waited < 600)) || fail "the one-minute load average is $(cut -d' ' -f1 /proc/loadavg), over $load_max after ten minutes: another load is on the machine"
  sleep 15
  waited=$((waited + 15))
done
note "load        $(cut -d' ' -f1-3 /proc/loadavg) at launch, after ${waited} s"
# THE RUN'S PROCESS, which `read` holds every census block to (S376): this stage's own PID, which
# rating.sh keeps through the exec below (a probe's fastchess is its child), and the `setsid` that
# forked this stage, when one did -- `nohup setsid -w nice ...` forks when it leads its process
# group, as both of S152's launches did, and `$!` of the launch, the watcher's `--run`, is then
# that `setsid`, which waits for the run.
pids="$$"
[[ "$(cat "/proc/$PPID/comm" 2> /dev/null)" == "setsid" ]] && pids+=" $PPID"
note "run pids    $pids"
note "launched    $(date +%s.%N) $(date '+%Y-%m-%d %H:%M:%S %z')"
cd "$out" || fail "cd $out"

if [[ "$run" != "probe" ]]; then
  shopt -s execfail
  exec "${cmd[@]}"
  fail "exec ${cmd[*]}"
fi

# THE PROBE: the candidate against the two bridges, chesso absent, rating.sh's own settings.
marked=0
# FASTCHESS'S ENGINES ARE ENDED WITH IT (S371). It ends them when it finishes, stops on an exception or catches
# SIGINT, and on nothing else: the third probe's fastchess died of SIGPIPE on 2026-12-02 and ten engines ran on into
# the next launch. They keep its process group, made its own by `set -m` below, so only its descendants are in it, and
# end_group sends that group TERM, waits up to two seconds and sends KILL: after fastchess exits, and from the exit
# trap when this stage is stopped first. rating.sh's end_group, the same lines.
fc_group=""
end_group()
{
  case "$1" in
    "" | *[!0-9]* | 0 | 1) echo "end_group: '$1' is not fastchess's group" >&2; return 1 ;;
  esac
  kill -0 -- "-$1" 2> /dev/null || return 0
  kill -TERM -- "-$1"
  local polls=0
  while kill -0 -- "-$1" 2> /dev/null && ((polls < 20)); do
    sleep 0.1
    polls=$((polls + 1))
  done
  if kill -0 -- "-$1" 2> /dev/null; then kill -KILL -- "-$1"; fi
}
trap 'if [[ -n "$fc_group" ]]; then end_group "$fc_group"; fi
      if ((marked == 0)); then echo "S152-PROBE-RUN-FAILED: exited before the probe could report $out"; fi' EXIT
engine_args=()
while IFS=$'\t' read -r uci bin _rest; do engine_args+=(-engine "cmd=$bin" "name=$uci"); done < "$out/manifest.tsv"
{
  echo "probe       $cand_uci against ${bridges[0]} and ${bridges[1]}"
  echo "tc 10+0.2  hash 128MB  concurrency $cores of $cores cores"
  echo "rounds ${probe_rounds}  -> 400 games"
  echo "book        8moves_v3.pgn"
  echo "output      $out"
}
# $adjudication is split into its words on purpose, as rating.sh splits its own. `< /dev/null` is what a background
# job's stdin was before `set -m`.
set -m
# shellcheck disable=SC2086
fastchess "${engine_args[@]}" -tournament gauntlet -seeds 1 \
  -openings "file=$repo/books/8moves_v3.pgn" format=pgn order=random \
  -each "tc=10+0.2" "option.Hash=128" $adjudication -rounds "$probe_rounds" -games 2 -repeat \
  -concurrency "$cores" -recover -pgnout "file=$out/games.pgn" -log "file=$out/fastchess.log" \
  > "$out/console.txt" 2>&1 < /dev/null &
fc_pid=$!
set +m
fc_group=$fc_pid
# The sampler watches fastchess, not this stage, and is waited for: its S152-THREADS summary is in
# threads.txt before the marker. Watching the stage, it wrote the summary up to 20 s after the
# marker, and the smoke's `read probe` at the marker read A4 as "not sampled" (2026-12-02).
nohup python3 -I "$repo/adocs/data/S152_probe.py" sample --binary "$cand_bin" --watch "$fc_pid" \
  --out "$out/threads.txt" --ceiling 5400 > /dev/null 2>&1 &
sampler_pid=$!
note "sampler     pid $sampler_pid -> $out/threads.txt"
wait "$fc_pid"
fc_status=$?
end_group "$fc_group"
fc_group=""
wait "$sampler_pid"
sampler_status=$?
unexpected="$(grep -h '^\[Termination' "$out/games.pgn" 2> /dev/null | grep -cvE '"(normal|adjudication|time forfeit)"' || true)"
broken="$(grep -ciE 'disconnect|stall|illegal move|crash' "$out/fastchess.log" 2> /dev/null || true)"
forfeit_status=0
"$repo/tools/forfeit_report.py" "$out/games.pgn" --max-pct 1.0 > "$out/forfeits.txt" 2>&1 || forfeit_status=$?
{
  echo "fastchess exited $fc_status"
  echo "sampler exited $sampler_status"
  echo "terminations outside normal/adjudication/time forfeit  $unexpected"
  echo "log lines matching disconnect, stall, illegal move or crash  $broken"
} | tee "$out/census.txt"
marked=1
if ((fc_status == 0 && unexpected == 0 && broken == 0 && forfeit_status == 0)); then
  echo "S152-PROBE-RUN-DONE OK $out"
else
  echo "S152-PROBE-RUN-DONE INVALID $out"
fi
