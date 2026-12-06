#!/usr/bin/env bash
# S407: the mechanism behind test_tuner_gradient's endgame factor case reading
# differently in Release and Debug, from the binaries adocs/data/S407_flags.sh
# built (its R0, the Release flags, and D0, the Debug flags).
#
#   adocs/data/S407_mechanism.sh <tree> <flags outdir> [param ...]
#
# For each parameter (default 484, the one Debug reads red on 49af12c): the
# probe's 'S407 column' dump from both builds, then adocs/data/S407_column.py
# over the two. Then the generated code: the floating-point instructions of
# error_range()'s worker -- the loop that sums `diff * diff` -- in each test
# binary, and of the lambda gradient() runs, as objdump disassembles them; and
# the compiler's own word on x87 against SSE (-mfpmath and FLT_EVAL_METHOD).
# The probe's 'S407 clamp heard rows' from both builds closes it.
#
# S407_CASE and S407_CLAMP_PUSH pass through to the probe (adocs/data/
# S407_probe.cpp): S407_CASE=gradient or clamp reads a column of that case
# instead of the endgame factor case's, and S407_CLAMP_PUSH sets the clamp
# case's push, for the column dumps and the heard rows alike.
#
# Writes <flags outdir>/column_<p>_<build>.txt and prints the rest. Nothing is
# a timing. Ends on S407-MECHANISM-DONE or S407-MECHANISM-FAILED.
set -uo pipefail

marked=0
trap 'if ((marked == 0)); then echo "S407-MECHANISM-FAILED: exited before reporting"; fi' EXIT

tree="$(cd "${1:?tree}" && pwd)"
out="$(cd "${2:?flags outdir}" && pwd)"
shift 2
params=("$@")
((${#params[@]})) || params=(484)
here="${BASH_SOURCE[0]}"
[[ "$here" == */* ]] && here="${here%/*}" || here="."
here="$(cd "$here" && pwd)"

for b in R0 D0; do
  [[ -x "$out/$b/S407_probe" && -x "$out/$b/test_tuner_gradient" ]] || {
    marked=1
    echo "S407-MECHANISM-FAILED: $out/$b has no probe or test binary; run S407_flags.sh R0 D0 first"
    exit 1
  }
done

for p in "${params[@]}"; do
  for b in R0 D0; do
    (cd "$tree" && S407_PARAM="$p" nice -n 19 "$out/$b/S407_probe" '-tc=S407 column' > "$out/column_${p}_$b.txt" 2>&1) || {
      marked=1
      echo "S407-MECHANISM-FAILED: the $b probe failed on column $p"
      exit 1
    }
  done
  echo "=== column $p (S407_CASE ${S407_CASE:-factor}, S407_CLAMP_PUSH ${S407_CLAMP_PUSH:-50}): adocs/data/S407_column.py, A = R0 (Release flags), B = D0 (Debug flags)"
  python3 "$here/S407_column.py" "$out/column_${p}_R0.txt" "$out/column_${p}_D0.txt" || {
    marked=1
    echo "S407-MECHANISM-FAILED: S407_column.py on column $p"
    exit 1
  }
done

echo
echo "=== the generated code: floating-point arithmetic in error_range()'s and gradient()'s workers and in smooth()"
for b in R0 D0; do
  echo "--- $b"
  objdump -d --no-show-raw-insn -C "$out/$b/test_tuner_gradient" | awk '
    /^[0-9a-f]+ <.*>:$/ {
      fn = ""
      # The body of the worker: _M_run where it is inlined (-O2 and up),
      # the operator() of the lambda where it is not (-O0).
      if ($0 ~ /lambda\(\)#1}/ && ($0 ~ /_M_run/ || $0 ~ /lambda\(\)#1}::operator\(\)\(\) const>:$/)) {
        if ($0 ~ /tuner_trace::error_range/) { fn = "error_range worker (the sum of diff * diff)" }
        else if ($0 ~ /tuner_trace::gradient/) { fn = "gradient worker" }
      }
      if ($0 ~ /^[0-9a-f]+ <tuner_trace::smooth\(/) { fn = "smooth (the score of a row)" }
      if ($0 ~ /^[0-9a-f]+ <tuner_trace::group_sums\(/) { fn = "group_sums (the sums of a group)" }
      next
    }
    fn != "" && /\t(v?fn?m(add|sub)[0-9]+[sp]d|v?(mul|add|sub|div)[sp]d)[ \t]/ {
      split($0, f, "\t"); split(f[2], m, " "); count[fn ": " m[1]]++
    }
    END { for (k in count) { printf "    %-60s %4d\n", k, count[k] } }' | sort
done

echo
echo "=== x87 or SSE: the compiler's own answer, for the flags of each baseline"
for flags in "-O3 -DNDEBUG -march=native" "-g -march=native"; do
  # shellcheck disable=SC2086
  fpmath="$(c++ $flags -Q --help=target 2> /dev/null | grep -E '^\s+-mfpmath=' | tr -s ' \t' ' ')"
  # shellcheck disable=SC2086
  eval_method="$(echo | c++ $flags -std=gnu++20 -dM -E -x c++ - | grep -E '__FLT_EVAL_METHOD__ |__FP_FAST_FMA ' | tr '\n' ' ')"
  echo "  $flags:$fpmath; $eval_method"
done
for b in R0 D0; do
  x87="$(objdump -d --no-show-raw-insn "$out/$b/test_tuner_gradient" | grep -cE '\tf(ld|st|stp|add|mul|sub|div)[lsp]?\b' || true)"
  echo "  $b: x87 arithmetic instructions in the test binary: $x87"
done

echo
echo "=== the clamp case's curve loop: rows heard only through a rounding residue"
for b in R0 D0; do
  (cd "$tree" && nice -n 19 "$out/$b/S407_probe" '-tc=S407 clamp heard rows' > "$out/heard_$b.txt" 2>&1)
done
python3 - "$out/heard_R0.txt" "$out/heard_D0.txt" << 'EOF'
import sys
def read(path):
    rows = {}
    for line in open(path):
        f = line.split("\t")
        if f[0] == "HEARD":
            rows[int(f[1])] = (int(f[2]), float(f[3]), int(f[4]))
    return rows
r, d = read(sys.argv[1]), read(sys.argv[2])
heard_r = {k for k, v in r.items() if v[0] > 0}
heard_d = {k for k, v in d.items() if v[0] > 0}
print(f"  unbound rows read: {len(r)} (R0), {len(d)} (D0)")
print(f"  rows with a curve input's gradient non-zero: R0 {len(heard_r)}, D0 {len(heard_d)}")
only = sorted(heard_r - heard_d)
print(f"  heard in R0 alone: {len(only)} rows; their loudest |gradient| in R0 at most "
      f"{max((r[k][1] for k in only), default=0.0):.3g}, the inputs "
      f"{sorted({r[k][2] for k in only})}")
both = sorted(heard_r & heard_d)
print(f"  heard in both: {len(both)} rows; their loudest |gradient| at least "
      f"{min((d[k][1] for k in both), default=0.0):.3g} (D0)")
print(f"  heard in D0 alone: {len(heard_d - heard_r)}")
EOF

marked=1
echo "S407-MECHANISM-DONE"
