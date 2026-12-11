#!/usr/bin/env bash
#
# S126'S BLOCK BOUNDARY: what S126's close owes on its H1, two stages of this one script,
# pre-registered here before any game is played:
#
#   drift  DEC-258 (3)'s drift point: the boundary's HEAD against `1680439`, 1000 pairs, 2000
#          games, at `fastchess.sh`'s regime -- 8+0.08, Hash 16, `noob_3moves.epd` -- in the form
#          of `adocs/data/S267_reading.sh drift`. Its row goes to `adocs/data/S267_drift.tsv`,
#          written only after the ltc stage is read (THE ROWS, below).
#   ltc    the DEC-202 reading: the same pair (DEC-369 (4)), the same candidate binary, 1000
#          pairs, 2000 games, at `TC=32+0.32 HASH=64`, in the form of `S267_reading.sh ltc`.
#
#   adocs/data/S126_boundary.sh check drift <bench> | check ltc   every check and the command
#   adocs/data/S126_boundary.sh drift <bench>                     every check, then the run
#   adocs/data/S126_boundary.sh ltc
#   adocs/data/S126_boundary.sh banner drift|ltc <out> <console>  a started run's banner
#
# Written 2026-12-11 by S374's implementer at `93889755`, on the coordinator's ruling of that
# day. Nothing here was run but `check` and the sandbox test `adocs/data/S374_boundary_test.sh`
# (output `S374_boundary_test.txt`). Run from the main tree, `/home/max/ws/chesso`; the script
# finds the tree from its own path.
#
# WHY THE LTC STAGE IS TAKEN. A block boundary takes the DEC-202 reading where the block moved
# pruning or reduction parameters. S126's landing moves `LAZY_EVAL_MARGIN` from 275 to 300 in
# `src/search_params.hpp` (DEC-371 (6), "The margin"; read on 2026-12-11 in the uncommitted diff
# of the worktree `chesso-s126r`, which holds the paste). That is a margin's value in that file,
# so the reading is taken: the coordinator's ruling of 2026-12-11. It is an estimate and never a
# verdict (DEC-202 (3), DEC-108).
#
# THE ORDER at the boundary, one HEAD, no commit and no compile between, nothing else on the
# machine: `S126_boundary.sh drift`, then `adocs/data/S374_near_drift.sh` (S374's near point,
# the same binary against `81db9a3`), then `S126_boundary.sh ltc`, the long one last.
#
# NO TRACKED FILE CHANGES from the drift stage's launch to the ltc stage's end: not a series
# file, not `adocs/status.md`, not `adocs/plan.md`. Every stage refuses a tracked difference
# from HEAD, and a commit moves HEAD, which the candidate file then refuses.
#
# THE ROWS, an order fixed before the result. After the drift stage and after the near point
# only the checks of their reading run, and the row each would write is printed by
# `S199_drift.py ... --dry-run`, its output kept under that run's OUT as `row_dry_run.txt`.
# After the ltc stage is read, the two rows are appended for real, in this order: the drift
# stage's to `adocs/data/S267_drift.tsv`, then the near point's to
# `adocs/data/S374_drift_near.tsv`. Each real append is compared with its dry run's row, and a
# difference is recorded with its cause.
#
# THE RECIPE AND THE HARNESS. The candidate is built and played by the recipe and the harness
# the near reference and S267's point had: every stage refuses unless `git log 81db9a3..HEAD
# -- fastchess.sh tools/forfeit_report.py cmake CMakeLists.txt` is empty (empty at
# `93889755`). `src/CMakeLists.txt` is the candidate's own source, part of what is measured,
# like the rest of `src/`. Nor does the caller's environment reach a build: every stage refuses
# if a variable that cmake, the compiler, the linker or the compiler cache reads at a first
# configure or a build is set (the list is in the code, each name with the documentation it was
# read from), and `preflight.txt` records each side's compiler and flags from its
# `CMakeCache.txt`, the `c++` it resolves and `g++ --version`'s first line. Not refused, since
# every shell sets them: `PATH` (which compiler is found; the record holds it), `LANG`,
# `LC_ALL`, `LC_CTYPE`, `LC_MESSAGES` (the language of messages) and `TMPDIR` (where
# temporary files go).
#
# THE CANDIDATE is HEAD at launch -- the coordinator states it is the commit directly after
# S126's landing, which changes no line of `src/` -- built by `fastchess.sh` `build_ref`'s own
# commands into `.ref-builds/<HEAD>` (CAND mode), as S267's drift stage built it. It must
# answer `id name Chesso <HEAD> native` and bench `<bench>`, the coordinator's figure (4299093,
# S126's paste). The drift stage writes HEAD, bench and the binary's sha256 to
#
#   .tuning/s126_boundary_candidate.env     (under the tree, gitignored; `head=`, `bench=`,
#                                            `cand_sha256=`, one each, read as text)
#
# and `S374_near_drift.sh` and the ltc stage refuse to play unless the file is there, names the
# HEAD they run at, and the binary hashes to it. A drift stage relaunched on a different HEAD
# refuses while the file names another: a commit has landed between the points. The coordinator
# removes the file by hand only to start a new boundary.
#
# THE REFERENCE, `1680439` (2026-09-26), the build S240 rated, held to sha256
# `cb95391b...` (in full below), the bytes S267's record gives for the build it played; padding
# off (it predates S273). It sits in the main tree's `.ref-builds/1680439` since 2026-12-01.
# A mismatch stops the stage before a game.
#
# THE ABBREVIATION IS SET TO 7. `git rev-parse --short` answered 7 hex digits when S267 played
# (its banner: `reference  1680439`); on 2026-12-11 it answers 8 (`16804395`, HEAD `93889755`):
# the object count passed git's threshold for an eighth digit. `fastchess.sh` names a cached
# side `.ref-builds/<git rev-parse --short>`, and the build stamps that string into the binary.
# Under 8 digits it would build `1680439` again into `.ref-builds/16804395`, stamped `16804395`:
# other bytes than `cb95391b...`, so the hold would refuse it, and the row's `ref` would read
# `16804395` beside the series' `1680439`, which `S199_drift.py --check` does not difference.
# So the script exports `core.abbrev=7` through `GIT_CONFIG_COUNT` for itself and everything it
# starts: git answers the shortest unique prefix of at least 7, the length S267 played under.
# `fastchess.sh` is not changed. A prefix that stops being unique at 7 gets 8, its cached
# directory is not found, and the sha256 hold stops the stage.
#
# THE REGIME, checked by `check` and by each stage before its first game: kernel `kernel`,
# `fastchess_version`, 12 cores, `books/noob_3moves.epd` at the sha256 below, the tracked tree
# HEAD's, nothing untracked under `src/`, `cmake/`, `tools/` or `tests/`, `build/` configured
# native and tune off (fastchess.sh builds both sides to match it), each cached side passing
# `fastchess.sh`'s `ref_cache_ok` (a clean worktree, at its commit, native, tune off; a side
# failing one is removed and rebuilt by `fastchess.sh`, unheld), the one-minute load average at
# or under 3.00 at the first game, waited for up to ten minutes and refused after, and the
# governor read and printed, never set (DEC-195; `powersave` on 2026-12-11). The last
# fixed-rounds A/A, 2026-11-12, `7214ce5` against itself, was taken under this kernel and
# fastchess on this book (S267's header), and the harness has not moved since (THE RECIPE AND
# THE HARNESS, above). If the kernel, fastchess or the book
# has moved by launch, the 1000-game A/A comes first (DEC-143) and this script refuses. The
# workstation has no battery: neither `fastchess.sh` nor S267's stages check power on it, and
# neither does this script; a power loss voids a stage (below).
#
# WHAT EACH STAGE COSTS, from `.moltke.local.md`'s measured rates (DEC-155, DEC-143):
#   drift  2000 games at 2110 an hour (8+0.08, `noob_3moves.epd`, concurrency 12, `powersave`):
#          57 m, plus the candidate's build (the reference is cached) and the load wait.
#          Ceiling 7200 s, as S267's drift stage had.
#   ltc    2000 games at 534 an hour (32+0.32, Hash 64): 3 h 45 m. Ceiling 27360 s, S267's,
#          S261's and S109's.
#   Each under four hours, so each starts when ready (DEC-155). Fixed rounds, no bounds: DEC-143's
#   worst case is the games themselves, 2000 a stage. With S374's near point between them, the
#   boundary plays about 5 h 39 m (57 + 57 + 225 minutes) plus builds, waits and readings.
#
# THE READINGS, written before a game. Neither stage has an outcome that changes the engine.
#   drift  `S199_drift.py <OUT> <console> --tsv adocs/data/S267_drift.tsv --verdicts <ids>
#          --conversions <ids>`, with `--dry-run` straight after the stage and without it
#          after the ltc stage is read (THE ROWS); the verdicts and conversions are those
#          landed since `81db9a3` (S369's H1 and S126's on 2026-12-11's ledger; S368's `src/`
#          change is `No functional change`), re-read at the boundary. S199's reading rule reads
#          it; it is not a verdict and not an attribution to S126 or S369 (DEC-108).
#   ltc    its console trimmed by `tools/trim_console.py` as S267's was (`S267_ltc.log`); its
#          nElo, read from its own `--dry-run` with `--tsv /dev/null` (no row anywhere), is
#          recorded beside the drift stage's nElo on the same pair, as the ratio
#          nElo(32+0.32) / nElo(8+0.08) with a 95 % interval by the delta method over the two
#          independent intervals, the form of S267's 1.055 +/- 0.047. It enters no outcome; a
#          regression at the longer control opens a decision, never an automatic revert
#          (DEC-202 (3)).
#   Neither figure enters `specs.md`'s measured strength (DEC-108).
#
# THE ABORT RULE, each stage. Void, and nothing read:
#   1. a crash, disconnect, stall or illegal move -- `fastchess.sh` voids itself
#      (`SPRT-RUN-INVALID`, then `SPRT-RUN-FAILED`);
#   2. time forfeits over 1.0 % of either side's games: `tools/forfeit_report.py <OUT>/games.pgn
#      --max-pct 1.0` exits non-zero (S101's rule, DEC-202 (4)'s);
#   3. a banner that is not the pin: `banner` prints `S126-BANNER-MISMATCH`; the run's session is
#      stopped at once and relaunched when the cause is fixed;
#   4. another load: `adocs/data/S267_bins.py <OUT>/games.pgn` ends `S267-BINS: VOID` (a dip that
#      is asymmetric or holds a forfeit, DEC-363); `STANDS` with `LOW` bins named stands, and the
#      bins are recorded;
#   5. power lost, a hang, a reboot nobody commanded (DEC-362's consequences);
#   6. the watcher's ceiling;
#   7. the owner's stop.
#   A stopped or void stage restarts from zero; no decision extends DEC-362's resume to these
#   runs, so none is resumed. A void stage is replayed before the next stage starts: a void
#   drift stage costs up to 57 m and is replayed before the near point; a void near point
#   (`S374_near_drift.sh`'s rule) is replayed before the ltc stage; a void ltc stage costs up
#   to 3 h 45 m and is replayed alone, the candidate file kept. A refusal before the first game
#   is not a void: nothing was played. Nothing else stops a stage, and no stage is stopped on
#   what its figures read.
#
# OPEN FINDINGS WHILE THESE RUNS ARE TAKEN (BUGS as scoped by DEC-171), by reach, the first four
# as S267's header reads them; none is run by these stages except where said. S351
# (`2026-12-01_adversarial-F05`, a `position` with an unknown base: fastchess sends `startpos`
# or `fen`); S354 (`-F08`, a tab between UCI tokens: fastchess sends spaces); S353 (`-F07`, a
# fullmove number over 65535: no book position has one); S348 (`-F01`, `-F03`, the SAN parser:
# `pgn_to_positions` and the book builder); S393 (`Hash` not allocated in full: 16 and 64 MB);
# S383, S382 (the evaluation's width and `ks_curve_reach` proofs, named in S126's
# pre-registration); S411 (S385's F16, the mask tables' origin); S356 (found by S349,
# `fastchess.sh`'s identity check: the sha256 holds stand in); S361
# (`2026-12-01_tools_methods-F01`, `-F02`: both sides CAND-mode Release builds, held by sha256);
# S363 (`-F04`, a resumed match: not reached, since no stage is resumed); S371
# (DEC-383 (4), a fastchess killed by a signal leaves its engines running: reached by a stop,
# after which the session is checked empty); S377 (`2026-12-03_claim-F03`, the resign
# adjudication stated and counted: the record's). The rest of the Open list's part II is the
# rating tool, the tuner, the gate, the archive, the documents and the portable arch, none run
# here.
#
# LAUNCH (the coordinator, from `/home/max/ws/chesso`, each on its own command line, PID from $!):
#   nohup setsid -w nice -n 10 adocs/data/S126_boundary.sh drift 4299093 > .tuning/s126_drift.console 2>&1 & echo $!
#   nohup setsid -w nice -n 10 adocs/data/S126_boundary.sh ltc > .tuning/s126_ltc.console 2>&1 & echo $!
# Markers: `SPRT-RUN-(DONE|FAILED)`, printed by `fastchess.sh` and by every refusal here;
# `check` prints `S126-CHECK-OK` or `S126-CHECK-FAILED`, `banner` `S126-BANNER-OK` or
# `S126-BANNER-MISMATCH`.

set -uo pipefail

# THE FIXED PINS.
ref="1680439"
ref_sha256="cb95391b82372ddc44c53bd46762f79434f6608c52363c603709442c940eb3bc"
ref_date="2026-09-26"
ref_pad="off \\(unrecorded: before S273\\)"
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
case "${1:-}" in
  check) mode="check"; stage="${2:-}"; marker="S126-CHECK-FAILED" ;;
  banner) mode="banner"; stage="${2:-}"; marker="S126-BANNER-MISMATCH" ;;
  *) mode="run"; stage="${1:-}"; marker="SPRT-RUN-FAILED" ;;
esac
finished=0
trap 'rc=$?; ((finished)) || echo "$marker: S126 ${stage:-?}: exited $rc before any marker" >&2' EXIT
fail()
{
  echo "$marker: S126 ${stage:-?}: $*" >&2
  finished=1
  exit 1
}

usage="usage: $0 [check] drift <bench> | [check] ltc | banner drift|ltc <out> <console>"
case "$mode" in
  check | banner) shift 2 || fail "$usage" ;;
  run) shift 1 || fail "$usage" ;;
esac
case "$stage" in
  drift) tc_banner="tc 8\\+0\\.08  hash 16" ;;
  ltc) tc_banner="tc 32\\+0\\.32  hash 64" ;;
  *) fail "$usage" ;;
esac
bench=""
out=""
console=""
if [[ "$mode" == "banner" ]]; then
  (($# == 2)) || fail "$usage"
  out="$1"
  console="$2"
elif [[ "$stage" == "drift" ]]; then
  (($# == 1)) || fail "$usage"
  bench="$1"
  [[ "$bench" =~ ^[1-9][0-9]*$ ]] || fail "bench is '$bench', not a node count"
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
#     (see the header);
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
if [[ "$stage" == "ltc" && "$mode" != "check" && -z "$cand_sha256" ]]; then
  fail "no $cand_file: the drift stage writes it, and this stage plays only the binary that stage played"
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
  echo "S126-BANNER-OK $stage $out head $head"
  finished=1
  exit 0
fi

stamp="$(date +%Y%m%d_%H%M%S)"
if [[ "$mode" == "run" ]]; then
  out="$repo/.tuning/s126_${stage}_${stamp}"
  [[ ! -e "$out" ]] || fail "$out already exists"
else
  out="$repo/.tuning/s126_boundary_checks/check_${stage}_${stamp}"
fi
mkdir -p "$out" || fail "mkdir $out"
record="$out/preflight.txt"
# A record that cannot be written is a refusal, never a silent pass.
note() { printf '%s\n' "$*" | tee -a "$record" || fail "cannot write $record"; }

note "S126 boundary $stage, $mode, $(date '+%Y-%m-%d %H:%M:%S %z')"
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

if [[ "$stage" == "drift" ]]; then
  cmd=(env CAND="$head" REF="$ref" ROUNDS=1000 CONCURRENCY="$cores" OUT="$out" "$repo/fastchess.sh")
else
  cmd=(env CAND="$head" REF="$ref" ROUNDS=1000 TC=32+0.32 HASH=64 CONCURRENCY="$cores" OUT="$out" "$repo/fastchess.sh")
fi
note "cwd         $out (fastchess's config.json lands here)"
note "command     ${cmd[*]}"
if [[ "$mode" == "check" ]]; then
  echo "S126-CHECK-OK $stage (nothing played; $out holds what this check wrote)"
  finished=1
  exit 0
fi

# The drift stage writes the candidate file, or finds it already naming this binary.
if [[ "$stage" == "drift" ]]; then
  [[ -n "$held_cand_sha256" ]] || fail "the candidate was not held"
  if [[ -z "$cand_sha256" ]]; then
    printf 'head=%s\nbench=%s\ncand_sha256=%s\n' "$head" "$bench" "$held_cand_sha256" > "$cand_file" \
      || fail "cannot write $cand_file"
    note "wrote       $cand_file_rel: head=$head bench=$bench cand_sha256=$held_cand_sha256"
  else
    note "kept        $cand_file_rel, which already names this binary"
  fi
fi
cp -p "$cand_file" "$out/candidate.env" || fail "cp $cand_file $out/candidate.env"

# A QUIET MACHINE AT THE FIRST GAME, as S267's stages waited for it.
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
