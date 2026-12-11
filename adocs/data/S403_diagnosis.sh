#!/usr/bin/env bash
# S403: the causes of the three red tests S403_readings.txt reads on the
# MacBook, each shown by the smallest edit that turns it green, made in a
# throwaway clone of this checkout's HEAD and never in this checkout.
#
#   /bin/bash adocs/data/S403_diagnosis.sh <outdir>
#
#   R1 test_gate_script.sh case 67 (`strays`): Apple's /usr/bin/python3
#      (Xcode's 3.9.6) defaults sys.pycache_prefix to
#      ~/Library/Caches/com.apple.python unless -E or -I, so the stub's import
#      writes no __pycache__/ beside the module. The edit: the stub's python3
#      clears the prefix before it imports.
#   R2 test_gate_script.sh case 74's four rows by the tree's names (`names` to
#      `names4`): BSD grep 2.6.0 answers `grep -qF -f <file>` with "out of
#      memory", exit 2, for a pattern line over 65536 bytes, and the refusal
#      line is about 75 kB. The edit: the refusal compared as a whole line by
#      `cmp` instead of handed to grep as a pattern.
#   R3 test_fastchess_script.sh's BARE_FEN=1 case: BSD wc pads `wc -l < file`
#      with blanks, so `[[ "$(wc -l < relay_calls)" != 4 ]]` is true at 4.
#      The edit: `| tr -d ' '`, the form the file uses elsewhere.
#
# Each edit is shown with `git diff` and its part run before and after it.
# The last line is S403-DIAGNOSIS-DONE or S403-DIAGNOSIS-FAILED.
set -uo pipefail

marked=0
trap 'if ((marked == 0)); then echo "S403-DIAGNOSIS-FAILED: exited before reporting"; fi' EXIT

repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
out="${1:?outdir}"
mkdir -p "$out" || exit 1
out="$(cd "$out" && pwd -P)"
unset $(git rev-parse --local-env-vars)
export TIMEFORMAT=%R
clone="$out/clone"
rm -rf "$clone"
git clone -q "$repo" "$clone" || exit 1
cd "$clone" || exit 1
echo "# $(date '+%Y-%m-%d %H:%M:%S %Z'), clone of $(git rev-parse --short=12 HEAD) at $clone"
echo "# load $(sysctl -n vm.loadavg), $(pmset -g batt | sed -n 2p | tr -s '\t' ' ')"
echo "# python3 -c sys.pycache_prefix: [$(python3 -c 'import sys; print(sys.pycache_prefix)')], with -I: [$(python3 -I -c 'import sys; print(sys.pycache_prefix)')]"

run()
{
  # run <label> <command ...>: exit, seconds, FAIL lines
  local label="$1"
  shift
  { time "$@" > "$out/$label.out" 2>&1 ; } 2> "$out/$label.time"
  echo "   $label: exit $?, $(tail -n 1 "$out/$label.time") s, $(grep -c '^FAIL' "$out/$label.out") FAIL lines, last [$(tail -n 1 "$out/$label.out" | cut -c 1-160)]"
  grep '^FAIL' "$out/$label.out" | cut -c 1-200 | sed 's/^/     ! /'
}

echo "== R1, case 67"
run r1_before /bin/bash tests/test_gate_script.sh tools/gate.sh strays
sed -i '' "s/^python3 -c 'import sys; sys.path\[:0\] = \[\"tests\", \"tools\"\]; import helper, x'\$/python3 -c 'import sys; sys.pycache_prefix = None; sys.path[:0] = [\"tests\", \"tools\"]; import helper, x'/" tests/test_gate_script.sh
git diff --stat
git diff -U0 | sed -n '/^@@/,$p' | sed 's/^/   /'
run r1_after /bin/bash tests/test_gate_script.sh tools/gate.sh strays
git checkout -q -- tests/test_gate_script.sh

echo "== R2, case 74 by the tree's names"
run r2_before /bin/bash tests/test_gate_script.sh tools/gate.sh names
sed -i '' 's#^       || ! grep -qF -f "\$tmp/refusal74.txt" "\$tmp/out.txt"; then$#       || ! grep -F "GATE-FAILED: an index flag hides" "$tmp/out.txt" | cmp -s - "$tmp/refusal74.txt"; then#' tests/test_gate_script.sh
git diff --stat
git diff -U0 | sed -n '/^@@/,$p' | sed 's/^/   /'
for part in names names2 names3 names4; do
  run "r2_after_$part" /bin/bash tests/test_gate_script.sh tools/gate.sh "$part"
done
git checkout -q -- tests/test_gate_script.sh

echo "== R3, test_fastchess_script.sh's BARE_FEN=1 case"
run r3_before /bin/bash tests/test_fastchess_script.sh "$clone/fastchess.sh"
sed -i '' 's#^  || \[\[ "\$(wc -l < "\$relay_dir/relay_calls")" != 4 \]\]; then$#  || [[ "$(wc -l < "$relay_dir/relay_calls" | tr -d '"' '"')" != 4 ]]; then#' tests/test_fastchess_script.sh
git diff --stat
git diff -U0 | sed -n '/^@@/,$p' | sed 's/^/   /'
run r3_after /bin/bash tests/test_fastchess_script.sh "$clone/fastchess.sh"
git checkout -q -- tests/test_fastchess_script.sh
echo "# clone status after: [$(git status --short | tr '\n' '|')]"
marked=1
echo "S403-DIAGNOSIS-DONE"
