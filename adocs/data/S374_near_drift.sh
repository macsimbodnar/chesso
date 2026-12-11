#!/usr/bin/env bash
#
# S374: the near drift point at S126's block boundary, written before it is played. The boundary's
# HEAD binary against `81db9a3`, S267's HEAD: 1000 pairs, 2000 games, fixed rounds, no bounds, at
# `fastchess.sh`'s regime with nothing overridden (8+0.08, Hash 16, `noob_3moves.epd`), in the
# form of `adocs/data/S267_reading.sh drift`. Its row goes to `adocs/data/S374_drift_near.tsv`,
# written only after the ltc stage is read (below).
# Not a verdict, not an attribution to one change, not a rating (DEC-108). The pre-registration
# -- outcomes, price, abort rule, open findings -- is in S374's step file, "Pre-registration".
#
#   adocs/data/S374_near_drift.sh check                    every check and the command, no game
#   adocs/data/S374_near_drift.sh near                     every check, then the run
#   adocs/data/S374_near_drift.sh banner <out> <console>   a started run's banner against the pin
#
# THE ORDER at the boundary (S374 accepts (2)), one HEAD, no commit and no compile between,
# nothing else on the machine: `adocs/data/S126_boundary.sh drift` (DEC-258 (3)'s point, HEAD
# against `1680439`), then this point, then `S126_boundary.sh ltc`. No tracked file changes from
# the drift stage's launch to the ltc stage's end, series files, `status.md` and `plan.md`
# included: every run refuses a tracked difference from HEAD. After this point only the checks
# of its reading run and `S199_drift.py ... --dry-run` prints its row, kept under its OUT as
# `row_dry_run.txt`; after the ltc stage is read, the drift stage's row is appended to
# `S267_drift.tsv` and then this point's to `S374_drift_near.tsv` (`S126_boundary.sh`'s header,
# THE ROWS).
#
# A STOPPED OR VOID POINT restarts from zero (no decision extends DEC-362's resume to it): up to
# 57 m, replayed on the same candidate file before the ltc stage starts.
#
# THE RECIPE AND THE HARNESS, as `S126_boundary.sh`'s header states them: the point refuses unless
# `git log 81db9a3..HEAD -- fastchess.sh tools/forfeit_report.py cmake CMakeLists.txt` is empty,
# so the candidate is built and played by the recipe and the harness its reference had; it
# refuses any variable a first configure or a build reads (the list in the code), and
# `preflight.txt` records each side's compiler and flags lines and `g++ --version`.
#
# THE CANDIDATE is the binary the drift stage played. That stage writes HEAD, bench and the
# binary's sha256 to `.tuning/s126_boundary_candidate.env` under the tree; this script refuses to
# play unless the file is there, names the HEAD it runs at, and `.ref-builds/<HEAD>/build/src/chesso`
# answers `id name Chesso <HEAD> native`, benches the file's total and hashes to its sha256. A
# commit between the two points moves HEAD and the build stamp, and this point stops before a game.
#
# THE REFERENCE, `81db9a3` (2026-12-01, bench 4707943), held to sha256 `c7bee348...` (in full
# below): S267's `cand_sha256` (`adocs/data/S267_pins.txt`), the binary S267's three runs played;
# padding on. It sits in the main tree's `.ref-builds/81db9a3` since 2026-12-01. A mismatch stops
# the point before a game.
#
# THE ABBREVIATION IS SET TO 7, for the reason `S126_boundary.sh`'s header gives: on 2026-12-11
# `git rev-parse --short` answers 8 digits (`81db9a3e`), and under 8 `fastchess.sh` would build
# `81db9a3` again into `.ref-builds/81db9a3e`, stamped `81db9a3e`, other bytes than the pin.
# Exported as `core.abbrev=7` through `GIT_CONFIG_COUNT` for this script and what it starts;
# `fastchess.sh` is not changed.
#
# THE CHECKS before a game, the drift stage's: the tracked tree HEAD's and nothing untracked under
# `src/`, `cmake/`, `tools/` or `tests/`; no override of what is played or built in the
# environment; kernel, fastchess, 12 cores and the book's sha256 as pinned (moved: DEC-143's A/A first); `build/`
# native and tune off; each side built if absent by `build_ref`'s commands, then asked
# `ref_cache_ok`'s three questions and held by sha256; the one-minute load average at or under
# 3.00, waited for up to ten minutes. POWER: the workstation has no battery, and neither
# `fastchess.sh` nor S267's drift stage checks power on it; nor does this script.
#
# LAUNCH (the coordinator, from `/home/max/ws/chesso`, after the drift stage's run ends):
#   nohup setsid -w nice -n 10 adocs/data/S374_near_drift.sh near > .tuning/s374_near.console 2>&1 & echo $!
# Markers: `SPRT-RUN-(DONE|FAILED)`, printed by `fastchess.sh` and by every refusal here; `check`
# prints `S374-CHECK-OK` or `S374-CHECK-FAILED`, `banner` `S374-BANNER-OK` or
# `S374-BANNER-MISMATCH`. The watcher's ceiling is 7200 s, as S267's drift stage had.
#
# Written 2026-12-11 for S374 at `93889755`. Nothing here was run but `check` and the sandbox test
# `adocs/data/S374_boundary_test.sh`, whose output is `S374_boundary_test.txt`.

set -uo pipefail

# THE FIXED PINS.
ref="81db9a3"
ref_sha256="c7bee3484686f5d70f8ae65b301ba9b4150f0acbd67bfecb78c2c662d81b61af"
ref_date="2026-12-01"
ref_pad="on"
kernel="7.2.15-76070215-generic"
fastchess_version="fastchess alpha 1.8.1 20260720-daa3ea2"
cores="12"
noob_sha256="2011193b4854e9a8cfdc05312ca2dbaffa6ceae3abbdee20e2ead2a18a603347"
load_max="3.00"
cand_file_rel=".tuning/s126_boundary_candidate.env"
recipe_base="81db9a3"

# Every exit path prints the marker the caller waits on: a refusal through fail, a normal end
# through `finished=1`, anything else -- an unbound variable under `set -u` -- through the trap.
# A failed `exec` exits without running EXIT traps (S199's header), hence `execfail` and the
# `fail` after it at the end.
stage="near"
case "${1:-}" in
  check) mode="check"; marker="S374-CHECK-FAILED" ;;
  banner) mode="banner"; marker="S374-BANNER-MISMATCH" ;;
  near) mode="run"; marker="SPRT-RUN-FAILED" ;;
  *) mode="usage"; marker="SPRT-RUN-FAILED" ;;
esac
finished=0
trap 'rc=$?; ((finished)) || echo "$marker: S374 ${stage:-?}: exited $rc before any marker" >&2' EXIT
fail()
{
  echo "$marker: S374 ${stage:-?}: $*" >&2
  finished=1
  exit 1
}

usage="usage: $0 near | check | banner <out> <console>"
[[ "$mode" != "usage" ]] || fail "$usage"
shift 1
tc_banner="tc 8\\+0\\.08  hash 16"
bench=""
out=""
console=""
if [[ "$mode" == "banner" ]]; then
  (($# == 2)) || fail "$usage"
  out="$1"
  console="$2"
else
  (($# == 0)) || fail "$usage"
fi

repo="$(cd -- "$(dirname -- "$0")/../.." && pwd)" || fail "cannot find the tree from $0"
cd "$repo" || fail "cd $repo"
cand_file="$repo/$cand_file_rel"

sha256_of() { sha256sum "$1" 2> /dev/null | cut -d' ' -f1; }

# NOTHING FROM THE CALLER'S ENVIRONMENT SETS WHAT IS PLAYED OR HOW IT IS BUILT. The harness's
# variables (S267's list), no git configuration (the next lines set one), and every variable a
# first configure or a build reads, from the documentation installed on 2026-12-11:
#   cmake 3.28.3, `cmake --help-manual cmake-env-variables`: every name under "Environment
#     Variables that Change Behavior", "...that Control the Build" (the <LANG> forms for this
#     project's languages, C, CXX and ASM) and "...for Languages" (ASM<DIALECT> spelled out);
#     the CTest section and CCMAKE_COLORS are left, since neither ctest nor ccmake runs here;
#   gcc 13.3.0, `man gcc`, ENVIRONMENT, except LANG, LC_CTYPE, LC_MESSAGES, LC_ALL and TMPDIR
#     (see `S126_boundary.sh`'s header);
#   ld 2.42, `man ld`: ENVIRONMENT (GNUTARGET, LDEMULATION, COLLECT_NO_DEMANGLE), and
#     LD_RUN_PATH and LD_LIBRARY_PATH from its -rpath and -rpath-link options;
#   ccache 4.9.1, `man ccache`, CONFIGURATION: "environment variables with names starting with
#     CCACHE_", refused by that prefix;
#   ninja 1.11.1, `man ninja`: names no environment variable.
harness_names=(TC HASH ROUNDS REF CAND OUT MANIFEST CONCURRENCY FORFEIT_MAX_PCT SRAND AA
               BARE_FEN RELAY_PYTHON SPRT_BOUNDS SPRT_ROUNDS GIT_CONFIG_COUNT GIT_CONFIG_PARAMETERS)
build_names=(CMAKE_APPBUNDLE_PATH CMAKE_FRAMEWORK_PATH CMAKE_INCLUDE_PATH CMAKE_LIBRARY_PATH
             CMAKE_MAXIMUM_RECURSION_DEPTH CMAKE_PREFIX_PATH CMAKE_PROGRAM_PATH SSL_CERT_DIR SSL_CERT_FILE
             ADSP_ROOT CMAKE_APPLE_SILICON_PROCESSOR CMAKE_BUILD_PARALLEL_LEVEL CMAKE_BUILD_TYPE
             CMAKE_COLOR_DIAGNOSTICS CMAKE_CONFIGURATION_TYPES CMAKE_CONFIG_TYPE
             CMAKE_CROSSCOMPILING_EMULATOR CMAKE_EXPORT_COMPILE_COMMANDS CMAKE_GENERATOR
             CMAKE_GENERATOR_INSTANCE CMAKE_GENERATOR_PLATFORM CMAKE_GENERATOR_TOOLSET CMAKE_INSTALL_MODE
             CMAKE_C_COMPILER_LAUNCHER CMAKE_CXX_COMPILER_LAUNCHER CMAKE_ASM_COMPILER_LAUNCHER
             CMAKE_C_IMPLICIT_LINK_DIRECTORIES_EXCLUDE CMAKE_CXX_IMPLICIT_LINK_DIRECTORIES_EXCLUDE
             CMAKE_ASM_IMPLICIT_LINK_DIRECTORIES_EXCLUDE CMAKE_C_LINKER_LAUNCHER CMAKE_CXX_LINKER_LAUNCHER
             CMAKE_ASM_LINKER_LAUNCHER CMAKE_MSVCIDE_RUN_PATH CMAKE_NO_VERBOSE CMAKE_OSX_ARCHITECTURES
             CMAKE_TOOLCHAIN_FILE DESTDIR LDFLAGS MACOSX_DEPLOYMENT_TARGET VERBOSE
             ASM ASMFLAGS ASM_NASM ASM_NASMFLAGS ASM_MASM ASM_MASMFLAGS ASM_MARMASM ASM_MARMASMFLAGS
             ASM-ATT ASM-ATTFLAGS CC CFLAGS CSFLAGS CUDAARCHS CUDACXX CUDAFLAGS CUDAHOSTCXX CXX CXXFLAGS
             FC FFLAGS HIPCXX HIPFLAGS HIPHOSTCXX ISPC ISPCFLAGS OBJC OBJCXX RC RCFLAGS SWIFTC
             GCC_COMPARE_DEBUG GCC_EXEC_PREFIX COMPILER_PATH LIBRARY_PATH GCC_EXTRA_DIAGNOSTIC_OUTPUT
             CPATH C_INCLUDE_PATH CPLUS_INCLUDE_PATH OBJC_INCLUDE_PATH DEPENDENCIES_OUTPUT
             SUNPRO_DEPENDENCIES SOURCE_DATE_EPOCH
             GNUTARGET LDEMULATION COLLECT_NO_DEMANGLE LD_RUN_PATH LD_LIBRARY_PATH)
declare -A refused_name=()
for name in "${harness_names[@]}" "${build_names[@]}"; do refused_name[$name]=1; done
# Read from `env -0`, not `${!name}`: `ASM-ATT` is no shell name, yet a process can carry it.
while IFS= read -r -d '' entry; do
  name="${entry%%=*}"
  if [[ -n "${refused_name[$name]+set}" || "$name" == CCACHE_* ]]; then
    fail "$name is set in the environment ('${entry#*=}'); this run is booked without it"
  fi
done < <(env -0)
export GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=core.abbrev GIT_CONFIG_VALUE_0=7

# THE COMMIT AND THE TREE.
head_full="$(git rev-parse --verify --quiet HEAD)" || fail "no HEAD in $repo"
head="$(git rev-parse --short HEAD)" || fail "git rev-parse --short HEAD failed"
git diff --quiet HEAD \
  || fail "tracked files differ from HEAD: $(git diff --name-only HEAD | head -3 | paste -sd' ')"
untracked="$(git ls-files --others --exclude-standard -- src cmake tools tests | head -3)"
[[ -z "$untracked" ]] || fail "untracked files under src/, cmake/, tools/ or tests/: $untracked"
ref_full="$(git rev-parse --verify --quiet "$ref^{commit}")" || fail "the reference $ref names no commit here"
ref="$(git rev-parse --short "$ref_full")"
[[ "$ref_full" != "$head_full" ]] || fail "HEAD is the reference $ref"
recipe_moved="$(git log --format=%h "$recipe_base..HEAD" -- fastchess.sh tools/forfeit_report.py cmake CMakeLists.txt)" \
  || fail "git log $recipe_base..HEAD failed"
[[ -z "$recipe_moved" ]] \
  || fail "the harness or the build recipe moved since $recipe_base (git log $recipe_base..HEAD -- fastchess.sh tools/forfeit_report.py cmake CMakeLists.txt: $(paste -sd' ' <<< "$recipe_moved")); the candidate would not be built and played as the near reference and S267's point were"


# THE MACHINE AND THE TOOLS (S267's regime pins).
[[ "$(uname -r)" == "$kernel" ]] || fail "kernel $(uname -r), pinned $kernel: DEC-143's A/A first"
got_fc="$(fastchess --version 2> /dev/null | head -1)"
[[ "$got_fc" == "$fastchess_version" ]] || fail "'$got_fc', pinned '$fastchess_version': DEC-143's A/A first"
[[ "$(nproc)" == "$cores" ]] || fail "$(nproc) cores, pinned $cores"
[[ "$(sha256_of books/noob_3moves.epd)" == "$noob_sha256" ]] || fail "books/noob_3moves.epd is not the pinned book"
read -r load_1min _ < /proc/loadavg || fail "cannot read /proc/loadavg"
governor="$(cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor 2> /dev/null || echo unknown)"

cache_value()
{
  awk -v key="$2" 'index($0, key ":") == 1 { sub(/^[^=]*=/, "", $0); print $0; exit }' "$1" 2> /dev/null || true
}
want_arch="native"
want_tune="OFF"
if [[ -r build/CMakeCache.txt ]]; then
  want_arch="$(cache_value build/CMakeCache.txt CHESSO_ARCH)"
  want_tune="$(cache_value build/CMakeCache.txt CHESSO_TUNE)"
  want_arch="${want_arch:-native}"
  want_tune="${want_tune:-OFF}"
fi
[[ "$want_arch" == "native" && "$want_tune" == "OFF" ]] \
  || fail "build/ is configured arch '$want_arch' tune '$want_tune'; fastchess.sh builds both sides to match it, and both are held as native, tune OFF"

# THE CANDIDATE FILE, read as text, never sourced: three keys, each once, nothing else.
file_head=""
file_bench=""
file_sha256=""
if [[ -e "$cand_file" ]]; then
  while IFS= read -r line || [[ -n "$line" ]]; do
    [[ "$line" =~ ^(head|bench|cand_sha256)=([0-9a-f]+)$ ]] \
      || fail "$cand_file: '$line' is not head=, bench= or cand_sha256= with a bare value"
    case "${BASH_REMATCH[1]}" in
      head) [[ -z "$file_head" ]] || fail "$cand_file sets head twice"; file_head="${BASH_REMATCH[2]}" ;;
      bench) [[ -z "$file_bench" ]] || fail "$cand_file sets bench twice"; file_bench="${BASH_REMATCH[2]}" ;;
      cand_sha256) [[ -z "$file_sha256" ]] || fail "$cand_file sets cand_sha256 twice"; file_sha256="${BASH_REMATCH[2]}" ;;
    esac
  done < "$cand_file"
  [[ -n "$file_head" && -n "$file_bench" && "$file_sha256" =~ ^[0-9a-f]{64}$ ]] \
    || fail "$cand_file does not hold head=, bench= and a 64-hex cand_sha256= once each"
  [[ "$file_head" == "$head" ]] \
    || fail "$cand_file names HEAD $file_head and HEAD is $head: a commit landed between the boundary's runs"
  [[ -z "$bench" || "$file_bench" == "$bench" ]] || fail "$cand_file holds bench $file_bench, not $bench"
fi
cand_sha256="$file_sha256"
[[ -n "$bench" ]] || bench="$file_bench"
if [[ "$mode" != "check" && -z "$cand_sha256" ]]; then
  fail "no $cand_file: S126_boundary.sh drift writes it, and this point plays only the binary that stage played"
fi

cand_dir="$repo/.ref-builds/$head"
ref_dir="$repo/.ref-builds/$ref"

if [[ "$mode" == "banner" ]]; then
  [[ -r "$console" ]] || fail "cannot read the console $console"
  [[ -n "$cand_sha256" ]] || fail "no $cand_file to hold the candidate to"
  [[ "$(sha256_of "$cand_dir/build/src/chesso")" == "$cand_sha256" ]] || fail "$cand_dir/build/src/chesso is not cand_sha256"
  [[ "$(sha256_of "$ref_dir/build/src/chesso")" == "$ref_sha256" ]] || fail "$ref_dir/build/src/chesso is not the pinned $ref"
  want=("^candidate  ${head}  [0-9]{4}-[0-9]{2}-[0-9]{2}$"
        "^reference  ${ref}  ${ref_date}$"
        "^config     arch native  tune off$"
        "^padding    cand on  ref ${ref_pad}$"
        "^${tc_banner}  concurrency ${cores} of ${cores} cores$"
        "^book       noob_3moves\\.epd$"
        "^bounds     none -- fixed 1000 rounds, a calibration or drift reading, NOT a verdict$"
        "^out        ${out}$"
        "^id name    cand-${head}  Chesso ${head} native$"
        "^id name    ref-${ref}  Chesso ${ref} native$"
        "^Started game 1 of 2000 ")
  for re in "${want[@]}"; do
    grep -qE -- "$re" "$console" || fail "no line matching /$re/ in $console"
  done
  ! grep -qE "^(A/A CALIBRATION|relay |diff  )" "$console" || fail "an A/A, relay or diff line in $console"
  ! grep -q "^WARNING: the one-minute load average" "$console" || fail "the harness warned of load in $console"
  echo "S374-BANNER-OK $stage $out head $head"
  finished=1
  exit 0
fi

stamp="$(date +%Y%m%d_%H%M%S)"
if [[ "$mode" == "run" ]]; then
  out="$repo/.tuning/s374_${stage}_${stamp}"
  [[ ! -e "$out" ]] || fail "$out already exists"
else
  out="$repo/.tuning/s374_checks/check_${stage}_${stamp}"
fi
mkdir -p "$out" || fail "mkdir $out"
record="$out/preflight.txt"
# A record that cannot be written is a refusal, never a silent pass.
note() { printf '%s\n' "$*" | tee -a "$record" || fail "cannot write $record"; }

note "S374 $stage, $mode, $(date '+%Y-%m-%d %H:%M:%S %z')"
note "head        $head ($(git show -s --date=iso --format=%cd HEAD)), bench to hold ${bench:-unknown (no candidate file yet)}"
note "reference   $ref ($ref_date), sha256 $ref_sha256"
note "candidate   ${cand_sha256:-not yet held} (from ${cand_file_rel}$([[ -e "$cand_file" ]] || echo ', absent'))"
note "git         core.abbrev=7 through GIT_CONFIG_COUNT, for this script and what it starts"
note "machine     kernel $(uname -r), $(nproc) cores, governor $governor (read, not set), load $load_1min"
note "fastchess   $got_fc; book noob_3moves.epd sha256 $noob_sha256"
note "recipe      git log $recipe_base..HEAD -- fastchess.sh tools/forfeit_report.py cmake CMakeLists.txt: empty"
note "compiler    c++ is $(readlink -f "$(command -v c++)" 2> /dev/null || echo 'not found'); $(g++ --version 2> /dev/null | head -1 || true)"


# BOTH SIDES BUILT HERE IF ABSENT, by build_ref's own commands, so `fastchess.sh` finds them
# cached, and both held before a game, asked `ref_cache_ok`'s three questions too.
hold_side()
{
  local role="$1" sha="$2" dir="$3" pin="$4"
  local binary="$dir/build/src/chesso" id got_bench got_sha
  if [[ ! -x "$binary" && "$mode" == "run" ]]; then
    note "building    $role $sha into $dir"
    { git worktree add --detach "$dir" "$sha" \
        && cmake -S "$dir" -B "$dir/build" -G Ninja -DCMAKE_BUILD_TYPE=Release \
             -DCMAKE_CXX_COMPILER_LAUNCHER=ccache -DCHESSO_ARCH=native -DCHESSO_TUNE=OFF \
        && cmake --build "$dir/build" --target chesso -j"$cores"; } > "$out/build_$sha.log" 2>&1 \
      || fail "building $role $sha failed; $out/build_$sha.log"
    [[ -x "$binary" ]] || fail "building $role $sha left no binary at $binary"
  fi
  if [[ ! -e "$binary" ]]; then
    note "to build    $role $binary (by the run, before its first game)"
    return 0
  fi
  [[ -z "$(git -C "$dir" status --porcelain 2> /dev/null)" ]] || fail "$dir is dirty"
  [[ "$(git -C "$dir" rev-parse --short HEAD 2> /dev/null)" == "$sha" ]] || fail "$dir is not at $sha"
  [[ "$(cache_value "$dir/build/CMakeCache.txt" CHESSO_ARCH)" == "native" \
     && "$(cache_value "$dir/build/CMakeCache.txt" CHESSO_TUNE)" == "OFF" ]] \
    || fail "$dir/build is not configured arch native, tune OFF; fastchess.sh would rebuild it"
  local cache_lines
  cache_lines="$(grep -E '^CMAKE_(CXX_COMPILER|CXX_COMPILER_LAUNCHER|CXX_FLAGS[A-Z_]*|BUILD_TYPE|EXE_LINKER_FLAGS(_RELEASE)?):' "$dir/build/CMakeCache.txt" 2> /dev/null || true)"
  [[ -n "$cache_lines" ]] || cache_lines="(no compiler or flags line in its CMakeCache.txt)"
  while IFS= read -r line; do note "cmake       $role $line"; done <<< "$cache_lines"
  id="$({ printf 'uci\nquit\n' | timeout -k 1 5 "$binary" 2> /dev/null | sed -n 's/^id name //p' | head -1 | tr -d '\r'; } || true)"
  [[ "$id" == "Chesso $sha native" ]] || fail "$binary says 'id name $id', not 'Chesso $sha native'"
  got_sha="$(sha256_of "$binary")"
  if [[ "$role" == "candidate" ]]; then
    if [[ -n "$bench" ]]; then
      got_bench="$( (cd "$out" && "$binary" bench 2> /dev/null) | grep -E '^[0-9]+ nodes [0-9]+ nps$' | tail -1 | cut -d' ' -f1)"
      [[ "$got_bench" == "$bench" ]] || fail "$binary benches '$got_bench', not $bench"
    fi
    if [[ -n "$pin" ]]; then
      [[ "$got_sha" == "$pin" ]] || fail "$binary is sha256 $got_sha, not cand_sha256 $pin from $cand_file_rel"
    fi
    held_cand_sha256="$got_sha"
    note "held        candidate $binary: id name $id, bench ${got_bench:-not run}, sha256 $got_sha"
  else
    [[ "$got_sha" == "$pin" ]] \
      || fail "$binary is sha256 $got_sha, not the pinned $pin; nothing was played (git worktree remove --force $dir, and decide before rebuilding: a rebuild is held to the same pin)"
    note "held        reference $binary: id name $id, sha256 $got_sha, the pin"
  fi
}
held_cand_sha256=""
hold_side candidate "$head" "$cand_dir" "$cand_sha256"
hold_side reference "$ref" "$ref_dir" "$ref_sha256"

cmd=(env CAND="$head" REF="$ref" ROUNDS=1000 CONCURRENCY="$cores" OUT="$out" "$repo/fastchess.sh")
note "cwd         $out (fastchess's config.json lands here)"
note "command     ${cmd[*]}"
if [[ "$mode" == "check" ]]; then
  echo "S374-CHECK-OK $stage (nothing played; $out holds what this check wrote)"
  finished=1
  exit 0
fi

cp -p "$cand_file" "$out/candidate.env" || fail "cp $cand_file $out/candidate.env"

# A QUIET MACHINE AT THE FIRST GAME, as S267's drift stage waited for it.
waited=0
until awk -v l="$(cut -d' ' -f1 /proc/loadavg)" -v t="$load_max" 'BEGIN { exit !(l <= t) }'; do
  ((waited < 600)) || fail "the one-minute load average is $(cut -d' ' -f1 /proc/loadavg), over $load_max after ten minutes: another load is on the machine"
  sleep 15
  waited=$((waited + 15))
done
note "load        $(cut -d' ' -f1-3 /proc/loadavg) at launch, after ${waited} s"

[[ -x "$repo/fastchess.sh" ]] || fail "no executable $repo/fastchess.sh"
cd "$out" || fail "cd $out"
shopt -s execfail
exec "${cmd[@]}"
fail "exec ${cmd[*]}"
