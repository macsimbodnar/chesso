#!/usr/bin/env bash
# S403, accept (5), the workstation's half: the TESTS gate in both builds and
# the format check, and the five points S440's step file lists "for the
# workstation to check first", each taken as a reading on bash 5.2, GNU tools,
# ext4 and Python 3.12. In the form of S440_suite.sh and S403_readings.sh.
#
#   bash adocs/data/S403_workstation.sh <outdir>
#
# <outdir> is a scratch directory (the worktree's .tuning/); each command's
# whole output goes to <outdir>/<label>.out. On stdout: the versions, the
# tree's sha and status first; per command the load average before it, its
# exit and wall seconds (bash's `time`, TIMEFORMAT=%R), and the lines of its
# output the reading is about. Before every compile or test command the
# coordinator's machine lock, .tuning/coord/NO_COMPILE in the main checkout,
# is waited out (30 s polls, 2 h ceiling). Suites and tests run at nice 10.
#
# In order: configure and build both directories if they are not; the TESTS
# command of AGENTS.md as three runs (each build's chain, then the format
# check with CLANG_FORMAT_MAJOR=22), the second only if the first exits 0, as
# its && would; then (1) the two awk programs of tests/test_fastchess_script.sh
# under every awk installed, on the checkout's files and on one plant each,
# then each part and `all` directly; (2) the four `names` parts directly, and
# case 74's refusal line rebuilt from this checkout's index in the test's
# words, its size per row, and the test's read loop over it timed on this
# bash, held and, with one name more, not held; (3) S358's self-test directly,
# and the allocated blocks of the fixture's two filesystem-bound entries made
# on this filesystem and read by the tool's own disk_usage; (4) S380's
# self-test directly, its C1a and correlation lines, S440_pearson.py, and
# pearson() against 3.12's statistics.correlation on the same three pairs;
# (5) the `strays` part (case 67) with PYTHONPYCACHEPREFIX unset; then
# test_s152_void_anchor and test_s380_stage's two modes directly, and the gate
# test's `tree` part with SIGINT and SIGHUP at their defaults (as S440_suite.sh
# starts it). Last, every __pycache__ under tools/, tests/ and adocs/data/,
# and the tree's status. The last line is S403-WORKSTATION-DONE or
# S403-WORKSTATION-FAILED.
set -uo pipefail

marked=0
trap 'if ((marked == 0)); then echo "S403-WORKSTATION-FAILED: exited before reporting"; fi' EXIT

repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
out="${1:?outdir}"
mkdir -p "$out" || exit 1
out="$(cd "$out" && pwd -P)"
cd "$repo" || exit 1
no_compile="/home/max/ws/chesso/.tuning/coord/NO_COMPILE"
export TIMEFORMAT=%R
export GIT_ALLOW_PROTOCOL=file
export CLANG_FORMAT_MAJOR=22

echo "# $(date '+%Y-%m-%d %H:%M:%S %Z'), HEAD $(git rev-parse --short=12 HEAD), TMPDIR [${TMPDIR-unset}], PYTHONPYCACHEPREFIX [${PYTHONPYCACHEPREFIX-unset}]"
echo "# git status --short: [$(git status --short | tr '\n' '|')]"
echo "# $(bash --version | head -1); $(python3 --version 2>&1); $(git --version); $(cmake --version | head -1); $(ctest --version | head -1)"
echo "# $(c++ --version | head -1); $(clang-format-22 --version 2> /dev/null)"
echo "# grep $(command -v grep): $(grep --version | head -1); sed: $(sed --version | head -1); awk $(command -v awk) -> $(readlink -f "$(command -v awk)")"
echo "# $(uname -sr), $(nproc) cores; $(stat -f -c 'filesystem of the checkout: %T' .); $(stat -f -c 'of /tmp: %T' /tmp)"
echo "# python3 reads sys.pycache_prefix as [$(python3 -c 'import sys; print(sys.pycache_prefix)')]"
echo "# git commit.gpgsign [$(git config --global commit.gpgsign)]"
echo "# this script's SIGINT and SIGHUP as python3 reads them: $(python3 -I -c 'import signal; print(signal.getsignal(signal.SIGINT), signal.getsignal(signal.SIGHUP))')"

load() { echo "# load $(cut -d' ' -f1-3 /proc/loadavg) of $(nproc)"; }

# Waits while the coordinator holds the machine; a false return stops the run.
machine()
{
  local waited=0
  while [[ -e "$no_compile" ]]; do
    if ((waited >= 7200)); then
      echo "# NO_COMPILE still present after $waited s"
      return 1
    fi
    sleep 30
    waited=$((waited + 30))
  done
  if ((waited > 0)); then echo "# waited $waited s for NO_COMPILE"; fi
  return 0
}

status=0
# run <label> <command>: the command by bash -c at nice 10, its whole output in <outdir>/<label>.out.
run()
{
  local label="$1"
  shift
  machine || exit 1
  load
  { time nice -n 10 bash -c "$*" > "$out/$label.out" 2>&1; } 2> "$out/$label.time"
  status=$?
  echo "== $label: exit $status, $(tail -n 1 "$out/$label.time") s: $*"
  grep -E '^FAIL' "$out/$label.out" | cut -c 1-300 | sed 's/^/   /'
}

touched='test_fastchess_(script|builds|sides|bounds)|test_gate_strays|test_gate_names[234]?|test_tuner_box|test_s358_archive_table|test_s152_void_anchor|test_s380_causes|test_s380_stage|test_s380_stage_run|test_s379_oracle|test_ledger'
suite()
{
  run "$@"
  local f="$out/$1.out"
  grep -E '% tests passed|^Total Test time' "$f" | sed 's/^/   /'
  grep -E 'Test +#[0-9]+: ' "$f" | grep -v ' Passed ' | sed 's/^ */   ! /'
  grep -E 'Test +#[0-9]+: .* sec$' "$f" | awk '{ print $(NF-1), $4 }' | sort -rn | head -n 5 | sed 's/^/   slowest: /'
  grep -E "Test +#[0-9]+: ($touched) " "$f" \
    | awk '{ s = ($0 ~ / Passed /) ? "passed" : "NOT PASSED"; print "   time: " $4, s, $(NF-1) }'
}

echo
echo "=== the two build directories ==="
for pair in "build|" "build-tune|-DCHESSO_TUNE=ON"; do
  dir="${pair%%|*}"
  if [[ -r "$dir/CMakeCache.txt" ]]; then
    echo "# $dir: configured before this run"
  else
    configure="cmake -S . -B $dir -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_COMPILER_LAUNCHER=ccache ${pair#*|}"
    run "configure_$dir" "${configure% }"
    ((status == 0)) || exit 1
  fi
  run "build_$dir" "cmake --build $dir -j8"
  ((status == 0)) || exit 1
  echo "   $(grep -E '^(CMAKE_BUILD_TYPE|CHESSO_TUNE|CMAKE_HOME_DIRECTORY|CHESSO_CHESS_PYTHON)[:=]' "$dir/CMakeCache.txt" | paste -sd ' ')"
done

echo
echo "=== the TESTS command, AGENTS.md, as three runs ==="
suite suite_build "cmake --build build -j8 && ctest --test-dir build -L fast --output-on-failure"
first=$status
if ((first == 0)); then
  suite suite_build-tune "cmake --build build-tune -j8 && ctest --test-dir build-tune -L fast --output-on-failure"
else
  echo "== suite_build-tune: not run, the chain stops at the first red"
fi
run format "./clang-format.sh --check"
tail -n 3 "$out/format.out" | sed 's/^/   /'

echo
echo "=== (1) the awk programs of tests/test_fastchess_script.sh ==="
self=tests/test_fastchess_script.sh
place='/^# [0-9]+\. / { h = $2; sub(/\.$/, "", h) }
                  /^if in_part [0-9]+; then$/ { n = $3; sub(/;$/, "", n); if (n != h) print "case " n "'"'"'s after case " h "'"'"'s header" }'
reg='/test_fastchess_script\.sh$/ { getline; print $NF }'
# The programs as the test holds them: each source line of the two above, its shell quoting as written (the
# `'"'"'` of the test's own line), found in the test as a fixed string.
src="$(dirname "${BASH_SOURCE[0]}")/$(basename "${BASH_SOURCE[0]}")"
{
  sed -n "s/^place='//p" "$src"
  sed -n "/^place='/{n;s/'\$//p}" "$src"
  sed -n "s/^reg='\(.*\)'\$/\1/p" "$src"
} > "$out/awk_source_lines.txt"
while IFS= read -r line; do
  if grep -qF -- "$line" "$self"; then echo "# in the test: [${line#"${line%%[![:space:]]*}"}]"; else echo "# NOT in the test: [$line]"; fi
done < "$out/awk_source_lines.txt"
# One plant each: case 22's line renamed 23; a fifth registration with the part `extra`.
sed 's/^if in_part 22; then$/if in_part 23; then/' "$self" > "$out/plant_place.sh"
{ cat tests/CMakeLists.txt; printf '%s\n' 'add_test(NAME test_fastchess_extra' \
  '         COMMAND bash ${CMAKE_CURRENT_SOURCE_DIR}/test_fastchess_script.sh' \
  '                      ${CMAKE_SOURCE_DIR}/fastchess.sh extra)'; } > "$out/plant_CMakeLists.txt"
for awk_cmd in mawk "busybox awk" gawk original-awk nawk; do
  if ! command -v "${awk_cmd%% *}" > /dev/null; then
    echo "# $awk_cmd: not installed"
    continue
  fi
  case "$awk_cmd" in
    mawk) ver="$(mawk -W version 2>&1 | head -1)" ;;
    "busybox awk") ver="$(busybox 2>&1 | head -1)" ;;
    *) ver="$($awk_cmd --version 2>&1 | head -1)" ;;
  esac
  echo "-- $awk_cmd ($ver)"
  p="$($awk_cmd "$place" "$self")"
  echo "   placement, the checkout: exit $?, [$(echo "$p" | tr '\n' ' ')]"
  p="$($awk_cmd "$place" "$out/plant_place.sh")"
  echo "   placement, case 22's line renamed 23: exit $?, [$(echo "$p" | tr '\n' ' ')]"
  r="$($awk_cmd "$reg" tests/CMakeLists.txt)"
  echo "   registration, the checkout: exit $?, [$(echo "$r" | tr '\n' ' ')]"
  r="$($awk_cmd "$reg" "$out/plant_CMakeLists.txt")"
  echo "   registration, a fifth part: exit $?, [$(echo "$r" | tr '\n' ' ')]"
done
for part in refs builds sides bounds all; do
  run "fastchess_$part" "bash tests/test_fastchess_script.sh $repo/fastchess.sh $part"
  tail -n 1 "$out/fastchess_$part.out" | cut -c 1-200 | sed 's/^/   last line: /'
done

echo
echo "=== (2) the names parts, case 74's rows by the tree's names ==="
for part in names names2 names3 names4; do
  run "$part" "bash tests/test_gate_script.sh tools/gate.sh $part"
  grep -E '74/tree' "$out/$part.out" | cut -c 1-200 | sed 's/^/   /'
  tail -n 1 "$out/$part.out" | cut -c 1-200 | sed 's/^/   last line: /'
done
# The test's class74, in its words, over this checkout's index.
class74()
{
  local dir="${1%/*}" name="${1##*/}"
  case "$dir" in
    adocs | adocs/plan_todo | adocs/plan_current)
      case "$name" in *.md) return 0 ;; esac
      ;;
    adocs/data)
      case "$name" in
        *.py | *.sh | *.tsv | *.txt | *.pgn | *.json | *.cpp | S219_aa_calibration.log) return 0 ;;
      esac
      ;;
  esac
  return 1
}
names74=()
git ls-files -z -- adocs > "$out/names74.z"
while IFS= read -r -d '' path; do
  if class74 "$path"; then names74+=("$path"); fi
done < "$out/names74.z"
echo "# the index's names in the classes: ${#names74[@]}"
remedy8="clear each flag with its own call, 'git update-index --no-skip-worktree <path>' and 'git update-index --no-assume-unchanged <path>', and re-run"
for row in "ref|assume-unchanged" "message|skip-worktree" "ref|skip-worktree" "message|assume-unchanged"; do
  IFS='|' read -r how first <<< "$row"
  holder74="HEAD"
  [[ "$how" == ref ]] || holder74="the staged tree"
  for path in "${names74[@]}"; do
    printf ', %s (%s, not its index blob)' "$path" "$first"
  done > "$out/named74.txt"
  {
    printf '%s' "GATE-FAILED: an index flag hides from git a file under adocs/ that the suite reads or imports, so $holder74 is not what the suite would run: ["
    tail -c +3 "$out/named74.txt"
    printf '%s\n' "]; $remedy8"
  } > "$out/refusal74_$how-$first.txt"
  echo "   $how/$first: the refusal line $(wc -c < "$out/refusal74_$how-$first.txt") bytes with its newline"
done
# The read loop of case 74 over an output holding the line, timed on this bash, and over one where the line
# names one name more, which it must not hold.
want_file="$out/refusal74_ref-assume-unchanged.txt"
{ echo "earlier line"; cat "$want_file"; echo "GATE-FAILED: exited 1"; } > "$out/out74.txt"
{ echo "earlier line"; sed 's/\]; clear each/, adocs\/extra.md (assume-unchanged, not its index blob)]; clear each/' "$want_file"; } > "$out/out74_more.txt"
for case_file in out74.txt out74_more.txt; do
  t0=$EPOCHREALTIME
  IFS= read -r want74t < "$want_file"
  held74t=no
  while IFS= read -r line74t || [[ -n "$line74t" ]]; do
    if [[ "$line74t" == *"$want74t"* ]]; then
      held74t=yes
      break
    fi
  done < "$out/$case_file"
  t1=$EPOCHREALTIME
  echo "   the loop over $case_file ($(wc -c < "$out/$case_file") bytes): held $held74t, $(awk -v a="$t0" -v b="$t1" 'BEGIN { printf "%.4f", b - a }') s"
  t0=$EPOCHREALTIME
  grep -qF -f "$want_file" "$out/$case_file"
  g=$?
  t1=$EPOCHREALTIME
  echo "   GNU grep -qF -f over it, for comparison: exit $g, $(awk -v a="$t0" -v b="$t1" 'BEGIN { printf "%.4f", b - a }') s"
done

echo
echo "=== (3) test_s358_archive_table on this filesystem ==="
run s358 "python3 -I -B adocs/data/S358_archive_table.py --self-test"
tail -n 2 "$out/s358.out" | sed 's/^/   /'
grep -E 'units|entries under the threshold|no regular file|empty directories|split remainder' "$out/s358.out" | cut -c 1-160 | sed 's/^/   /'
mkdir -p "$out/s358_blocks" || exit 1
python3 -I -B - "$repo" "$out/s358_blocks" << 'EOF'
import importlib.util, os, sys
repo, base = sys.argv[1], sys.argv[2]
spec = importlib.util.spec_from_file_location('S358_archive_table', os.path.join(repo, 'adocs', 'data', 'S358_archive_table.py'))
t = importlib.util.module_from_spec(spec)
spec.loader.exec_module(t)
def write(p, b):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'wb') as f:
        f.write(b)
print('   on %s, statvfs block size %d' % (base, os.statvfs(base).f_bsize))
os.makedirs(os.path.join(base, 'empty_dir'), exist_ok=True)
for d in ('a', 'b', 'c'):
    os.makedirs(os.path.join(base, 'emptyish', d), exist_ok=True)
write(os.path.join(base, 'sprt_s908_20260108_000000', 'games.pgn'), b'diff --git\n' * 1000)
write(os.path.join(base, 'sprt_s908_before_s440', 'games.pgn'), b'diff --git\n' * 500)
for name, what in (('empty_dir', 'one empty directory'),
                   ('emptyish', "the fixture's unit of three empty directories (since S440 read at a line of -1)"),
                   ('sprt_s908_20260108_000000', "sprt_s908, its one 11000-byte file (S440's fixture)"),
                   ('sprt_s908_before_s440', 'the same at 5500 bytes, the fixture before S440')):
    p = os.path.join(base, name)
    own = os.lstat(p).st_blocks * 512
    du = t.disk_usage(p, set())
    print('   %-26s %6d bytes by disk_usage (the directory itself %d), %s the 10000-byte line: %s'
          % (name, du, own, 'over' if du > 10000 else 'under', what))
EOF
echo "   python block exit $?"

echo
echo "=== (4) test_s380_causes' C1a on Python 3.12 ==="
run s380_causes "python3 -I -B adocs/data/S380_causes.py --self-test"
grep -E 'C1a|pearson|correlation' "$out/s380_causes.out" | cut -c 1-200 | sed 's/^/   /'
tail -n 1 "$out/s380_causes.out" | cut -c 1-200 | sed 's/^/   last line: /'
run s440_pearson "python3 -I -B adocs/data/S440_pearson.py"
sed 's/^/   /' "$out/s440_pearson.out"
python3 -I -B - "$repo" << 'EOF'
import importlib.util, os, statistics, sys
repo = sys.argv[1]
data = os.path.join(repo, 'adocs', 'data')
spec = importlib.util.spec_from_file_location('S380_causes', os.path.join(data, 'S380_causes.py'))
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)
# The three pairs as S440_pearson.py forms them from the committed records.
claim, _ = c.recorded_table(os.path.join(data, c.RECORDED['claim'][0]), c.RECORDED['claim'][1], c.NINE)
second, _ = c.recorded_table(os.path.join(data, c.RECORDED['second'][0]), c.RECORDED['second'][1], c.NINE)
claim = {k: v[0] for k, v in claim.items()}
second = {k: v[0] for k, v in second.items()}
rec, _ = c.recorded_table(os.path.join(data, 'S267_gauntlet_reading.txt'),
                          '=== as solved, with the ratings the run read ===', c.S267_SIX)
rows, _ = c.S267.read_report(os.path.join(data, 'S240_rating_report.txt'))
s240 = {r['uci']: r['y'] for r in rows}
common = tuple(n for n in c.NINE if n in s240)
for label, x, y, names in (('S152 10+0.2 x S152 30+0.6', claim, second, c.NINE),
                           ('S267 x S152 10+0.2', {k: v[0] for k, v in rec.items()}, claim, c.S267_SIX),
                           ('S240 x S152 10+0.2', s240, claim, common)):
    ox, oy = c.offsets(x, names), c.offsets(y, names)
    xs, ys = [ox[n] for n in names], [oy[n] for n in names]
    mine, lib = c.pearson(xs, ys), statistics.correlation(xs, ys)
    print('   %s: pearson() %.17g, statistics.correlation %.17g, apart %.1e' % (label, mine, lib, abs(mine - lib)))
EOF
echo "   python block exit $?"

echo
echo "=== (5) case 67 with PYTHONPYCACHEPREFIX unset ==="
echo "# PYTHONPYCACHEPREFIX in this script's environment: [${PYTHONPYCACHEPREFIX-unset}]"
run strays "env -u PYTHONPYCACHEPREFIX bash tests/test_gate_script.sh tools/gate.sh strays"
grep -E '67' "$out/strays.out" | cut -c 1-200 | sed 's/^/   /'
tail -n 1 "$out/strays.out" | cut -c 1-200 | sed 's/^/   last line: /'

echo
echo "=== test_s152_void_anchor and test_s380_stage, run here ==="
echo "# /proc/stat readable: $([[ -r /proc/stat ]] && echo yes || echo no)"
run s152_void_anchor "bash tests/test_s152_void_anchor.sh"
echo "   ok lines $(grep -c '^ok' "$out/s152_void_anchor.out"), FAIL lines $(grep -c '^FAIL' "$out/s152_void_anchor.out"), skip lines $(grep -c '^skip' "$out/s152_void_anchor.out")"
for mode in checks run; do
  run "s380_stage_$mode" "python3 -I -B tests/test_s380_stage.py $mode"
  tail -n 2 "$out/s380_stage_$mode.out" | cut -c 1-200 | sed 's/^/   /'
done

echo
echo "=== the gate test's tree part, SIGINT and SIGHUP at their defaults ==="
run tree "python3 -I -c 'import os, signal, sys; signal.signal(signal.SIGINT, signal.SIG_DFL); signal.signal(signal.SIGHUP, signal.SIG_DFL); os.execv(sys.argv[1], sys.argv[1:])' /bin/bash tests/test_gate_script.sh tools/gate.sh tree"
tail -n 3 "$out/tree.out" | cut -c 1-200 | sed 's/^/   /'

echo
echo "# __pycache__ under tools/, tests/, adocs/data/: [$(find tools tests adocs/data -name __pycache__ | tr '\n' ' ')]"
echo "# git status --short: [$(git status --short | tr '\n' '|')]"
load
echo "# $(date '+%Y-%m-%d %H:%M:%S %Z')"
marked=1
echo "S403-WORKSTATION-DONE"
