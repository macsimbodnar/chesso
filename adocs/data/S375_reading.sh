#!/usr/bin/env bash
#
# S375: THE EXTENSION -- chesso of S152's claim (`0178dd8`) against the anchors S375 admitted, one
# control per run, read together with S152's nine. The pre-registration is S375's step file,
# "Pre-registration, ruled by the coordinator 2026-12-02"; this header carries its binding parts.
# Written 2026-12-02 in S375's preparation while S152's second control held the machine: nothing
# here was run but `bash -n`. S152_reading.sh's form; the probes stay S152_reading.sh's own stage.
#
#   adocs/data/S375_reading.sh check ext 10+0.2
#   adocs/data/S375_reading.sh ext 10+0.2
#   adocs/data/S375_reading.sh check ext 30+0.6 <the 10+0.2 extension OUT> <S152's second-control OUT>
#   adocs/data/S375_reading.sh ext 30+0.6 <the 10+0.2 extension OUT> <S152's second-control OUT>
#   adocs/data/S375_reading.sh banner ext <out> <console>
#   adocs/data/S375_reading.sh read ext <out> <console> <census>
#
# Run from the main tree; the script finds the tree from its own path.
#
# THE BAR (the owner, 2026-12-02: "Interval above 3000 at both time controls"). At each control R is
# the plain mean of the per-anchor solves over S152's nine and the admitted new anchors, h =
# t(0.975, n-1) s / sqrt(n) (DEC-369 (1)); certain at that control iff R - h >= 3000. The order is
# in this script: `ext 30+0.6` refuses unless the 10+0.2 extension was read valid and its pooled
# reading ended `S375-CERTAIN-AT 10+0.2: yes` (S375_pooled.py ready30). A no at 10+0.2 is the
# verdict, "not certain on this engine", and 30+0.6 is not played. Taken once, never extended,
# never the better of two (DEC-385).
#
# THE SAME ENGINE (the coordinator's ruling 3). rating.sh plays build/src/chesso rebuilt at the
# day's HEAD, so its stamp is not 0178dd8. Four gates before the first game, all required, fail
# closed, written to <OUT>/S375_gates.txt, whose last line `S375-GATES-OK chesso-<sha> <sha256>` is
# the only licence for the read to rename the new run's candidate to chesso-0178dd8:
#   (1) `git diff --quiet 0178dd8 HEAD -- src cmake CMakeLists.txt`, nothing untracked there;
#   (2) build/'s configuration is the claim's (Release, PGO off, tune OFF, arch native, /usr/bin/c++
#       = g++ 13.3.0-6ubuntu2~24.04.1), the binary newer than every source and answering
#       `id name Chesso <HEAD> native`;
#   (3) `chesso bench` totals 4586026;
#   (4) S375_pooled.py gates: against the preserved copy of the claim's binary
#       (.tuning/coord/S375/engine/chesso-0178dd8-native, sha256 e2841017...), every differing byte
#       inside the stamp's sha or the GNU build id.
# And the harness: rating.sh's fastchess block, adjudication, Hash and ordo lines byte-identical to
# 0178dd8's; fastchess, kernel, cores and book as S152 pinned them.
#
# THE PINS are `.tuning/coord/S375/pins.env` (gitignored): head, bench, cand_sha256, manifest_sha256,
# written by the coordinator after the last commit and the clean build. Refused: S152_reading.sh's
# list of malformed files.
#
# THE MANIFESTS. The claim's is `git show 0178dd8:references.tsv`; the extension's is HEAD's
# references.tsv less every row of the claim's (each of which must still be there unchanged), at
# least three rows (ruling 4: fewer, no run, "not certain on this engine"). 30+0.6 plays the same
# rows as the 10+0.2 extension. rating.sh reads it through MANIFEST; references.tsv is not changed.
#
# THE LIST. Every anchor, old and new, is solved on the claim's own page (computed 2026-11-28),
# copied into the run's OUT before rating.sh starts, so rating.sh fetches nothing and the read's
# pooled sweep uses that page too.
#
# THE ABORT RULE, every run, by S152's rules (its step file): void and nothing read on a crash,
# disconnect, stall or illegal move; forfeits over 1.0 % except as the void-anchor rule reads them
# over this run (at most two extension anchors over the rate, nothing else breached: they are
# dropped from the pooled reading; anything else void); a banner that is not the pin; the census
# (S152_load_census.py, 120 CPU-s in any ten minutes, 240 an hour, read for this run: from
# `launched` to games.pgn's last write, every block logged against preflight.txt's `run pids`, or
# refused, S376); power, hang, reboot; the watcher's ceiling; the owner's stop. No commit from a
# run's launch to its read.

set -uo pipefail

kernel="7.2.15-76070215-generic"
fastchess_version="fastchess alpha 1.8.1 20260720-daa3ea2"
cores="12"
eightmoves_sha256="5835239f88cc2c7511b177c32392a69f3ede21819cf0616f80a7f907cd21d17e"
load_max="3.00"
claim_sha="0178dd8"
bench_pin="4586026"
ref_sha256="e2841017c47c8fd7b9f35bfc3c09751e0bfbea4dc7df275a7ae0fc52bb9af4ca"
claim10_out="/home/max/ws/chesso/.tuning/s152_gauntlet_20261202_133616"
page_sha256="3f10ed0a8998557f654ae1c5e1a9993ce0293dd82cb829f67eea45e7efacbba2"
compiler="/usr/bin/x86_64-linux-gnu-g++-13"
compiler_version="13.3.0-6ubuntu2~24.04.1"
cache_lines=("CMAKE_BUILD_TYPE:STRING=Release" "CHESSO_PGO:STRING=off" "CHESSO_TUNE:BOOL=OFF"
             "CHESSO_ARCH:STRING=native" "CMAKE_CXX_COMPILER:FILEPATH=/usr/bin/c++")

stage="${1:-}"
case "$stage" in
  check | banner | read) mode="$stage"; run="${2:-}"; shift 2 2> /dev/null || true ;;
  ext) mode="run"; run="ext"; shift ;;
  *) echo "usage: $0 check|ext|banner|read ... (see the header)" >&2; exit 2 ;;
esac
[[ "$run" == "ext" ]] || { echo "usage: $0 $stage ext ..." >&2; exit 2; }
args=("$@")

fail()
{
  local marker
  case "$mode" in
    check) marker="S375-CHECK-FAILED" ;;
    banner) marker="S375-BANNER-MISMATCH" ;;
    read) marker="S375-READ-REFUSED" ;;
    *) marker="RATING-RUN-FAILED" ;;
  esac
  echo "$marker: S375 $*" >&2
  exit 1
}

repo="$(cd -- "$(dirname -- "$0")/../.." && pwd)" || fail "cannot find the tree from $0"
cd "$repo" || fail "cd $repo"
coord="$repo/.tuning/coord/S375"
ref_bin="$coord/engine/chesso-0178dd8-native"
pooled_py=(python3 -I "$repo/adocs/data/S375_pooled.py")
sha256_of() { sha256sum "$1" 2> /dev/null | cut -d' ' -f1; }
md5_of() { md5sum "$1" 2> /dev/null | cut -d' ' -f1; }
# Asking an engine `uci` as S370 landed it in rating.sh's identify() and S152_reading.sh's ask_id,
# copied so the stage refuses what rating.sh would: `quit` only once `uciok` is in the answer, the
# engine has ended, or 100 polls of 0.05 s have passed. Status 2, and nothing printed, when no
# scratch directory can be made. (Until 2026-12-03 this stage paused a fixed second instead.)
uci_answer()
{
  local dir
  dir="$(mktemp -d "${TMPDIR:-/tmp}/s375-uci.XXXXXX")" || return 2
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

# ------------------------------------------------------------------------------- arguments
tc=""
ext10=""
second=""
case "$mode" in
  banner)
    ((${#args[@]} == 2)) || fail "usage: $0 banner ext <out> <console>"
    out="${args[0]}"; console="${args[1]}"
    [[ -d "$out" && -r "$console" ]] || fail "usage: $0 banner ext <out> <console>"
    ;;
  read)
    ((${#args[@]} == 3)) || fail "usage: $0 read ext <out> <console> <census>"
    out="$(cd "${args[0]}" 2> /dev/null && pwd)" || fail "no directory ${args[0]}"
    console="${args[1]}"; census="${args[2]}"
    [[ -r "$console" && -r "$census" ]] || fail "usage: $0 read ext <out> <console> <census>"
    ;;
  *)
    tc="${args[0]:-}"
    case "$tc" in
      10+0.2) ((${#args[@]} == 1)) || fail "usage: $0 [check] ext 10+0.2" ;;
      30+0.6)
        ((${#args[@]} == 3)) || fail "usage: $0 [check] ext 30+0.6 <the 10+0.2 extension OUT> <S152's second-control OUT>"
        ext10="$(cd "${args[1]}" 2> /dev/null && pwd)" || fail "no directory ${args[1]}"
        second="$(cd "${args[2]}" 2> /dev/null && pwd)" || fail "no directory ${args[2]}"
        ;;
      *) fail "the control is '$tc', not 10+0.2 or 30+0.6" ;;
    esac
    ;;
esac

# NOTHING FROM THE CALLER'S ENVIRONMENT SETS WHAT IS PLAYED.
for name in TC HASH ROUNDS REF CAND OUT MANIFEST CONCURRENCY FORFEIT_MAX_PCT SRAND AA \
            BARE_FEN RELAY_PYTHON SPRT_BOUNDS SPRT_ROUNDS; do
  [[ -z "${!name+set}" ]] || fail "$name is set in the environment ('${!name}'); this run is booked without it"
done

# THE ORDER, first of all: 30+0.6 only after the 10+0.2 pooled reading's pass line.
if [[ "$tc" == "30+0.6" ]]; then
  ready="$("${pooled_py[@]}" ready30 --ext10 "$ext10" 2>&1)" || fail "30+0.6 refused: $ready"
  [[ "$(tail -1 "$second/S152_LOAD.txt" 2> /dev/null)" == "S152-LOAD: STANDS" ]] || fail "$second's census does not stand"
  grep -q '^S152-VALID ' "$second/S152_VALID.txt" 2> /dev/null || fail "$second was not read valid by S152_reading.sh read"
  grep -q '^tc 30+0.6  hash 128MB' "$second/report.txt" 2> /dev/null || fail "$second is not a 30+0.6 run"
  grep -qxF "claim       $claim10_out" "$second/preflight.txt" 2> /dev/null || fail "$second is not the second control of $claim10_out"
fi

# ------------------------------------------------------------------------------- read
if [[ "$mode" == "read" ]]; then
  launched="$(sed -n 's/^launched    \([0-9.]*\) .*/\1/p' "$out/preflight.txt" 2> /dev/null | head -1)"
  [[ -n "$launched" ]] || fail "no 'launched' line in $out/preflight.txt: not a run this script started"
  # The census is read for this run (S376), as S152_reading.sh reads it: from its first game to
  # games.pgn's last write, every block logged against the PIDs the stage recorded just before it
  # started the run -- the run's own files, never an argument.
  read -ra run_pids <<< "$(sed -n 's/^run pids    \([0-9][0-9 ]*\).*/\1/p' "$out/preflight.txt" | head -1)"
  ((${#run_pids[@]} > 0)) || fail "no 'run pids' line in $out/preflight.txt: launched before S376, its census cannot be tied to it"
  [[ -s "$out/games.pgn" ]] || fail "no games.pgn in $out: the run's end is unknown, and no game was played to read"
  ended="$(stat -c %Y "$out/games.pgn")" || fail "cannot read games.pgn's last write in $out"
  pid_args=()
  for p in "${run_pids[@]}"; do pid_args+=(--run-pid "$p"); done
  python3 -I adocs/data/S152_load_census.py read "$census" --run-start "$launched" --run-end "$ended" \
    "${pid_args[@]}" > "$out/S375_LOAD.txt" 2>&1
  verdict="$(tail -1 "$out/S375_LOAD.txt")"
  echo "$verdict"
  if [[ "$verdict" != "S152-LOAD: STANDS" ]]; then
    echo "S375-READ-VOID $out: abort clause (4) or an untestable census; nothing of the run is read"
    exit 1
  fi
  tc="$(sed -n 's/^control     \(.*\)$/\1/p' "$out/preflight.txt" | head -1)"
  claimdir="$(sed -n 's/^claimdir    \(.*\)$/\1/p' "$out/preflight.txt" | head -1)"
  ext10="$(sed -n 's/^ext10       \(.*\)$/\1/p' "$out/preflight.txt" | head -1)"
  [[ "$tc" == "10+0.2" || "$tc" == "30+0.6" ]] || fail "no control line in $out/preflight.txt"
  [[ -d "$claimdir" ]] || fail "no claimdir line naming a directory in $out/preflight.txt"
  drops=()
  if grep -q "^RATING-RUN-DONE rated OK $out\$" "$console"; then
    basis="rated-ok"
  elif grep -q "^RATING-RUN-DONE rated INVALID $out\$" "$console"; then
    mapfile -t over < <(sed -n 's/^FORFEIT-RATE-EXCEEDED: //p' "$out/forfeits.txt" 2> /dev/null | sed 's/, /\n/g')
    if ((${#over[@]} < 1 || ${#over[@]} > 2)); then
      echo "S375-READ-VOID $out: ${#over[@]} engine(s) over the forfeit rate, or another breach; restart from zero"
      exit 1
    fi
    for e in "${over[@]}"; do drops+=(--drop "$e"); done
    basis="void-anchor ${over[*]}"
  else
    echo "S375-READ-VOID $out: no RATING-RUN-DONE line in $console; restart from zero"
    exit 1
  fi
  [[ ! -e "$out/pooled" ]] || fail "$out/pooled exists: a read is taken once"
  if ! nice -n 19 "${pooled_py[@]}" combine --claim-dir "$claimdir" --claim-manifest "$out/manifest_claim.tsv" \
      --ext-dir "$out" --ext-manifest "$out/manifest_ext.tsv" --page "$out/ccrl_list.html" \
      --out "$out/pooled" "${drops[@]}" > "$out/pooled.console" 2>&1; then
    echo "S375-READ-VOID $out: the pooled sweep refused -- $(grep -m1 'REFUSED' "$out/pooled.console")"
    exit 1
  fi
  "${pooled_py[@]}" read --pooled "$out/pooled" --claim-dir "$claimdir" --tc "$tc" > "$out/S375_POOLED.txt" 2>&1
  status=$?
  cat "$out/S375_POOLED.txt"
  ((status == 0)) || { echo "S375-READ-VOID $out: the pooled reader refused"; exit 1; }
  echo "S375-VALID $basis $out/pooled" > "$out/S375_VALID.txt"
  if [[ "$tc" == "10+0.2" ]]; then
    if grep -q '^S375-CERTAIN-AT 10+0.2: no ' <(tail -1 "$out/S375_POOLED.txt"); then
      "${pooled_py[@]}" verdict --r10 "$out/S375_POOLED.txt" | tee "$out/S375_VERDICT.txt"
    fi
  else
    "${pooled_py[@]}" verdict --r10 "$ext10/S375_POOLED.txt" --r30 "$out/S375_POOLED.txt" | tee "$out/S375_VERDICT.txt"
  fi
  exit 0
fi

# ------------------------------------------------------------------------------- the pins
pins_file="$coord/pins.env"
head="" bench="" cand_sha256="" manifest_sha256=""
[[ -f "$pins_file" ]] || fail "no pins file $pins_file; write it after the last commit and the clean build"
while IFS= read -r line || [[ -n "$line" ]]; do
  case "$line" in "" | "#"*) continue ;; esac
  [[ "$line" =~ ^(head|bench|cand_sha256|manifest_sha256)=([0-9a-f]+)$ ]] \
    || fail "$pins_file: '$line' is not head=, bench=, cand_sha256= or manifest_sha256= with a bare value"
  key="${BASH_REMATCH[1]}"
  [[ -z "${!key}" ]] || fail "$pins_file sets $key twice"
  printf -v "$key" '%s' "${BASH_REMATCH[2]}"
done < "$pins_file"
[[ "$head" =~ ^[0-9a-f]{7,40}$ ]] || fail "$pins_file: head is '$head'"
[[ "$bench" == "$bench_pin" ]] || fail "$pins_file: bench is '$bench', and the claim's engine benches $bench_pin"
[[ "$cand_sha256" =~ ^[0-9a-f]{64}$ ]] || fail "$pins_file: cand_sha256 is '$cand_sha256'"
[[ "$manifest_sha256" =~ ^[0-9a-f]{64}$ ]] || fail "$pins_file: manifest_sha256 is '$manifest_sha256'"
pins_sha256="$(sha256_of "$pins_file")"
head_full="$(git rev-parse --verify --quiet "$head^{commit}")" || fail "head $head names no commit"
[[ "$(git rev-parse HEAD)" == "$head_full" ]] || fail "HEAD is $(git rev-parse --short HEAD), not the pinned $head"
head_short="$(git rev-parse --short HEAD)"
if [[ "$mode" == "banner" ]]; then
  [[ "$(sha256_of "$out/pins.env")" == "$pins_sha256" ]] || fail "$out/pins.env is not the pins file this stage read"
  snap="$(ls -t "${TMPDIR:-/tmp}"/chesso-rated.* 2> /dev/null | head -1)"
  [[ -n "$snap" && "$(sha256_of "$snap")" == "$cand_sha256" ]] || fail "the snapshot ${snap:-(none)} is not cand_sha256"
  mapfile -t names < <(cut -f1 "$out/manifest_ext.tsv")
  m="${#names[@]}"
  tc="$(sed -n 's/^control     \(.*\)$/\1/p' "$out/preflight.txt" | head -1)"
  esc() { sed 's/[.[\*^$+?(){}|]/\\&/g' <<< "$1"; }
  want=("^mode        rated$" "^candidate   Chesso ${head_short} native$" "^pgn name    chesso-${head_short}$"
        "^opponents   $(esc "${names[*]}")$" "^tc $(esc "$tc")  hash 128MB  concurrency 12 of 12 cores$"
        "^rounds 334  -> $((668 * m)) games$" "^book        8moves_v3\\.pgn$" "^output      $(esc "$out")$")
  grep -qE "^Started game 1 of $((668 * m)) \\(" "$out/console.txt" 2> /dev/null || fail "no 'Started game 1 of $((668 * m))' in $out/console.txt yet"
  ! grep -qE "^(diff        |uncommitted at launch: [1-9])" "$console" || fail "the banner reports a candidate.diff or tracked edits"
  for re in "${want[@]}"; do grep -qE -- "$re" "$console" || fail "no line matching /$re/ in $console"; done
  ! grep -q "^WARNING: the one-minute load average" "$console" || fail "the harness warned of load in $console"
  echo "S375-BANNER-OK ext $tc $out head $head_short"
  exit 0
fi

# ------------------------------------------------------------------------------- the run's directory
stamp="$(date +%Y%m%d_%H%M%S)"
slug="${tc//+/_}"
if [[ "$mode" == "run" ]]; then out="$repo/.tuning/s375_ext_${slug}_${stamp}"; else out="$coord/check_ext_${slug}_${stamp}"; fi
[[ ! -e "$out" ]] || fail "$out already exists"
mkdir -p "$out" || fail "mkdir $out"
record="$out/preflight.txt"
note() { echo "$*" | tee -a "$record"; }
note "S375 ext $tc, $mode, $(date '+%Y-%m-%d %H:%M:%S %z')"
note "control     $tc"
note "pins        head=$head bench=$bench cand_sha256=$cand_sha256 manifest_sha256=$manifest_sha256"
cp -p "$pins_file" "$out/pins.env" || fail "cp $pins_file $out/pins.env"
[[ -n "$ext10" ]] && note "ext10       $ext10"
[[ -n "$second" ]] && note "second      $second"

# No engine, snapshot or fastchess left from an earlier run (S152's pre-launch check, made a refusal).
left="$(ps -eo pid,args | awk '$2 ~ /^\/home\/max\/ws\/engines\// || $2 ~ /chesso$/ || $2 ~ /\/chesso-rated\./ || $2 ~ /(^|\/)fastchess$/')"
[[ -z "$left" ]] || fail "processes of an earlier run are alive; end them by PID first: $(tr '\n' ';' <<< "$left")"

# THE TREE AND THE HARNESS: HEAD's, rating.sh's play identical to the claim's.
git diff --quiet HEAD || fail "tracked files differ from HEAD: $(git diff --name-only HEAD | head -3 | tr '\n' ' ')"
# The argument lines of rating.sh's fastchess call, from the line after `fastchess \` to the -log
# line: what S370 and S371 must leave as they are (the line that starts the call may gain a wrapper).
fc_block() { sed -n '/fastchess \\$/,/^  -log "file=\$logfile" \\$/p' | tail -n +2; }
play_lines() { grep -E '^(book=|tc=|hash_mb=|adjudication=)|-s 1000 -F 95 -n "\$concurrency" -W -D$'; }
[[ "$(grep -c 'fastchess \\$' rating.sh)" == "1" && -n "$(fc_block < rating.sh)" ]] || fail "not one fastchess call found in rating.sh"
[[ "$(fc_block < rating.sh)" == "$(git show "$claim_sha:rating.sh" | fc_block)" ]] \
  || fail "rating.sh's fastchess arguments differ from $claim_sha's: the runs would not be one procedure"
[[ "$(play_lines < rating.sh)" == "$(git show "$claim_sha:rating.sh" | play_lines)" ]] \
  || fail "rating.sh's book, control, Hash, adjudication or ordo line differs from $claim_sha's"
[[ "$(uname -r)" == "$kernel" ]] || fail "kernel $(uname -r), pinned $kernel: DEC-143's A/A first"
got_fc="$(fastchess --version 2> /dev/null | head -1)"
[[ "$got_fc" == "$fastchess_version" ]] || fail "'$got_fc', pinned '$fastchess_version': DEC-143's A/A first"
[[ "$(nproc)" == "$cores" ]] || fail "$(nproc) cores, pinned $cores"
command -v ordo > /dev/null || fail "ordo not on PATH"
[[ "$(sha256_of books/8moves_v3.pgn)" == "$eightmoves_sha256" ]] || fail "books/8moves_v3.pgn is not the pinned book"
note "head        $head_short ($(git show -s --date=iso --format=%cd HEAD)); machine kernel $(uname -r), $(nproc) cores, load $(cut -d' ' -f1 /proc/loadavg)"
note "fastchess   $got_fc; $(ordo --version 2> /dev/null | head -1)"

# THE FOUR GATES: the same engine as the claim's, or no run.
gates="$out/S375_gates.txt"
gate() { echo "$*" >> "$gates"; note "$*"; }
binary="$repo/build/src/chesso"
[[ -x "$binary" ]] || fail "no $binary; cmake --build build -j12 at HEAD first"
git diff --quiet "$claim_sha" HEAD -- src cmake CMakeLists.txt \
  || fail "gate 1: src/, cmake/ or CMakeLists.txt differ from $claim_sha: $(git diff --name-only "$claim_sha" HEAD -- src cmake CMakeLists.txt | head -3 | tr '\n' ' ')"
[[ -z "$(git ls-files --others --exclude-standard -- src cmake | head -1)" ]] || fail "gate 1: untracked files under src/ or cmake/"
gate "gate 1      no difference from $claim_sha under src/, cmake/, CMakeLists.txt; nothing untracked there"
for l in "${cache_lines[@]}"; do grep -qxF "$l" build/CMakeCache.txt || fail "gate 2: build/CMakeCache.txt lacks $l"; done
[[ "$(readlink -f /usr/bin/c++)" == "$compiler" ]] || fail "gate 2: /usr/bin/c++ is $(readlink -f /usr/bin/c++), not $compiler"
[[ "$(dpkg-query -W -f '${Version}' g++-13 2> /dev/null)" == "$compiler_version" ]] || fail "gate 2: g++-13 is not $compiler_version"
newer="$(find src cmake CMakeLists.txt -type f -newer "$binary" 2> /dev/null | head -3)"
[[ -z "$newer" ]] || fail "gate 2: sources newer than $binary: $newer"
id="$(ask_id "$binary")" || fail "gate 2: no scratch directory under ${TMPDIR:-/tmp} to ask $binary for its name"
[[ "$id" == "Chesso $head_short native" ]] || fail "gate 2: $binary says 'id name $id', not 'Chesso $head_short native'"
gate "gate 2      ${cache_lines[*]}; c++ = $compiler $compiler_version; id name $id"
got_bench="$("$binary" bench 2> /dev/null | tail -1 | awk '{ print $1 }')"
[[ "$got_bench" == "$bench_pin" ]] || fail "gate 3: $binary benches '$got_bench', the claim's $bench_pin"
gate "gate 3      bench $got_bench"
[[ "$(sha256_of "$ref_bin")" == "$ref_sha256" ]] || fail "gate 4: $ref_bin is not the claim's binary ($ref_sha256)"
[[ "$(sha256_of "$binary")" == "$cand_sha256" ]] || fail "$binary is not cand_sha256"
g4="$("${pooled_py[@]}" gates --ref "$ref_bin" --new "$binary" --old-sha "$claim_sha" --new-sha "$head_short" 2>&1)" \
  || fail "gate 4: $g4"
while IFS= read -r line; do gate "$line"; done <<< "$g4"
gate "S375-GATES-OK chesso-$head_short $cand_sha256"
note "candidate   $binary: id name $id, bench $got_bench, sha256 $cand_sha256"

# THE MANIFESTS: the claim's at 0178dd8, the extension's the rows HEAD's references.tsv adds.
[[ "$(sha256_of references.tsv)" == "$manifest_sha256" ]] || fail "references.tsv is not manifest_sha256"
rows_of() { grep -v '^#' | awk -F'\t' 'NF >= 6'; }
git show "$claim_sha:references.tsv" | rows_of > "$out/manifest_claim.tsv"
rows_of < references.tsv > "$out/all_rows.tsv"
((9 == $(wc -l < "$out/manifest_claim.tsv"))) || fail "$claim_sha's references.tsv does not hold nine rows"
while IFS= read -r row; do
  grep -qxF -- "$row" "$out/all_rows.tsv" || fail "the claim's row '${row%%$'\t'*}' is not in HEAD's references.tsv unchanged"
done < "$out/manifest_claim.tsv"
grep -vxF -f "$out/manifest_claim.tsv" "$out/all_rows.tsv" > "$out/manifest_ext.tsv"
rm -f "$out/all_rows.tsv"
m="$(wc -l < "$out/manifest_ext.tsv")"
((m >= 3)) || fail "$m admitted anchor(s): fewer than three, no run; recorded as 'not certain on this engine' (ruling 4)"
if [[ "$tc" == "30+0.6" ]]; then
  cmp -s "$out/manifest_ext.tsv" "$ext10/manifest_ext.tsv" || fail "the extension's rows differ from the 10+0.2 run's"
fi
list_names=()
while IFS=$'\t' read -r uci bin ccrl _src _tag md5; do
  [[ "$uci" != *", "* ]] || fail "uci name '$uci' holds ', ': FORFEIT-RATE-EXCEEDED could not be split"
  [[ -x "$bin" ]] || fail "$bin is not executable"
  [[ "$(md5_of "$bin")" == "$md5" ]] || fail "$bin is not md5 $md5"
  got="$(ask_id "$bin")" || fail "no scratch directory under ${TMPDIR:-/tmp} to ask $bin for its name"
  [[ "$got" == "$uci" ]] || fail "$bin says 'id name $got', the manifest '$uci'"
  note "anchor      $uci ($ccrl)  md5 $md5  answers its name"
  list_names+=("$ccrl")
done < "$out/manifest_ext.tsv"
while IFS=$'\t' read -r _uci _bin ccrl _rest; do list_names+=("$ccrl"); done < "$out/manifest_claim.tsv"
note "manifests   claim $claim_sha: 9 rows; extension: $m rows, $((668 * m)) games"

# THE CLAIM'S SIDE AND THE LIST: the claim's own page, every anchor on it exactly once.
if [[ "$tc" == "10+0.2" ]]; then side_out="$claim10_out"; else side_out="$second"; fi
claimdir="$(sed -n 's/^S152-VALID [^/]* \(\/.*\)$/\1/p' "$side_out/S152_VALID.txt" 2> /dev/null)"
[[ -n "$claimdir" && -d "$claimdir" ]] || fail "$side_out/S152_VALID.txt names no directory"
[[ "$(sha256_of "$side_out/ccrl_list.html")" == "$page_sha256" ]] || fail "$side_out/ccrl_list.html is not the claim's page"
cp -p "$side_out/ccrl_list.html" "$out/ccrl_list.html" || fail "cp the claim's page"
unique="$(python3 -I adocs/data/S152_select.py --unique "$out/ccrl_list.html" "${list_names[@]}" 2>&1)" \
  || fail "the claim's page and the manifests disagree: $unique"
note "claimdir    $claimdir"
note "list        the claim's page, sha256 $page_sha256, $(grep -o 'Computed on [A-Z][a-z]* [0-9]*, [0-9]*' "$out/ccrl_list.html" | head -1)"
if [[ "$tc" == "10+0.2" ]]; then k=1; else k=3; fi
note "expect      $((668 * m)) games at $tc: $(awk -v g=$((668 * m)) -v k=$k 'BEGIN { printf "%.1f to %.1f h", g * k / 1470, g * k / 1299 }'); ceiling $(awk -v g=$((668 * m)) -v k=$k 'BEGIN { printf "%d", 2 * g * k * 3600 / 1299 }') s"
note "cwd         $out (fastchess's config.json lands here)"
note "command     env OUT=$out MANIFEST=$out/manifest_ext.tsv TC=$tc $repo/rating.sh"
if [[ "$mode" == "check" ]]; then
  echo "S375-CHECK-OK ext $tc (nothing played; $out holds what this check wrote)"
  exit 0
fi

waited=0
until awk -v l="$(cut -d' ' -f1 /proc/loadavg)" -v t="$load_max" 'BEGIN { exit !(l <= t) }'; do
  ((waited < 600)) || fail "the one-minute load is $(cut -d' ' -f1 /proc/loadavg), over $load_max after ten minutes"
  sleep 15
  waited=$((waited + 15))
done
note "load        $(cut -d' ' -f1-3 /proc/loadavg) at launch, after ${waited} s"
# THE RUN'S PROCESS, which `read` holds every census block to (S376): this stage's own PID, which
# rating.sh keeps through the exec below, and the `setsid` that forked this stage, when one did --
# `nohup setsid -w nice ...` forks when it leads its process group, and `$!` of the launch, the
# watcher's `--run`, is then that `setsid`, which waits for the run.
pids="$$"
[[ "$(cat "/proc/$PPID/comm" 2> /dev/null)" == "setsid" ]] && pids+=" $PPID"
note "run pids    $pids"
note "launched    $(date +%s.%N) $(date '+%Y-%m-%d %H:%M:%S %z')"
cd "$out" || fail "cd $out"
shopt -s execfail
exec env OUT="$out" MANIFEST="$out/manifest_ext.tsv" TC="$tc" "$repo/rating.sh"
fail "exec rating.sh"
