#!/usr/bin/env bash
# S440, R2: case 74's rows by the tree's names compare the gate's refusal with
# the line the test builds, refusal74.txt, without `grep -F -f` (BSD grep
# refuses a pattern line over 65536 bytes). This shows the new comparison still
# fails when the refusal is not the one expected: in a throwaway clone of this
# checkout's HEAD, with this checkout's tests/test_gate_script.sh copied in, a
# line after refusal74.txt is written plants a wrong one, and the `names` part
# is run per plant. Nothing here touches this checkout.
#
#   /bin/bash adocs/data/S440_r2_proof.sh <outdir>
#
# Plants, each read against the gate's own (unchanged) line:
#   none        the shipped test: green
#   extra       one name more at the end of the list: the gate names one fewer
#   drop_last   the list's last name dropped: the gate names one more
#   drop_first  the list's first name dropped
#   swap        the list's first two names swapped: another order
#   prefix      a character added before the line's first: the line is longer
# The last line is S440-R2-PROOF-DONE or S440-R2-PROOF-FAILED.
set -uo pipefail

marked=0
trap 'if ((marked == 0)); then echo "S440-R2-PROOF-FAILED: exited before reporting"; fi' EXIT

repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
out="${1:?outdir}"
mkdir -p "$out" || exit 1
out="$(cd "$out" && pwd -P)"
unset $(git rev-parse --local-env-vars)
export TIMEFORMAT=%R
clone="$out/clone"
rm -rf "$clone"
git clone -q "$repo" "$clone" || exit 1
cp "$repo/tests/test_gate_script.sh" "$clone/tests/test_gate_script.sh" || exit 1
cd "$clone" || exit 1
echo "# $(date '+%Y-%m-%d %H:%M:%S %Z'), clone of $(git rev-parse --short=12 HEAD), test file $(git hash-object tests/test_gate_script.sh)"
echo "# load $(sysctl -n vm.loadavg 2> /dev/null || cut -d' ' -f1-3 /proc/loadavg), $(pmset -g batt 2> /dev/null | sed -n 2p | tr -s '\t' ' ')"
anchor='    } > "$tmp/refusal74.txt"'
if [[ "$(grep -cxF -- "$anchor" tests/test_gate_script.sh)" != 1 ]]; then
  echo "the anchor line is not once in the test"
  exit 1
fi
cp tests/test_gate_script.sh "$out/shipped.sh"

for plant in none extra drop_last drop_first swap prefix; do
  if [[ "$plant" == none ]]; then
    cp "$out/shipped.sh" tests/test_gate_script.sh
  else
    awk -v a="$anchor" -v p="$plant" '
      { print }
      $0 == a { print "    python3 -I -B \"$S440_PLANT\" " p " \"$tmp/refusal74.txt\"" }' "$out/shipped.sh" > tests/test_gate_script.sh
  fi
  cat > "$out/plant.py" << 'PY'
import sys
how, path = sys.argv[1], sys.argv[2]
with open(path) as f:
    s = f.read()
start = s.index(': [') + 3
end = s.index(']; clear each')
items = s[start:end].split('), ')
items = [x + ')' for x in items[:-1]] + items[-1:]
if how == 'extra':
    items.append('adocs/data/S440_not_in_the_tree.txt (%s' % items[-1].split(' (', 1)[1])
elif how == 'drop_last':
    items.pop()
elif how == 'drop_first':
    items.pop(0)
elif how == 'swap':
    items[0], items[1] = items[1], items[0]
body = ', '.join(items)
s = s[:start] + body + s[end:]
if how == 'prefix':
    s = 'x' + s
with open(path, 'w') as f:
    f.write(s)
PY
  { time S440_PLANT="$out/plant.py" /bin/bash tests/test_gate_script.sh tools/gate.sh names > "$out/$plant.out" 2>&1; } 2> "$out/$plant.time"
  status=$?
  echo "== $plant: exit $status, $(tail -n 1 "$out/$plant.time") s, $(grep -c '^FAIL' "$out/$plant.out") FAIL lines"
  grep '^FAIL' "$out/$plant.out" | cut -c 1-200 | sed 's/^/   ! /'
done
cp "$out/shipped.sh" tests/test_gate_script.sh
echo "# clone status after: [$(git status --short | tr '\n' '|')]"
marked=1
echo "S440-R2-PROOF-DONE"
