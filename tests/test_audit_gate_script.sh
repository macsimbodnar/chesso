#!/usr/bin/env bash
#
# Regression test for adocs/audit/2026-12-01_tools_methods.md, findings F03,
# F07 and F08. Written by the audit, which left it out of tests/CMakeLists.txt:
# cases 2 and 4 were red at bbe2cec and the audit fixes nothing. S362 fixed
# both and registered it in the fast label; each case was seen red first, at
# e6037c2 (cases 2 and 4), on that gate with its suite deleted (case 1), and
# under adocs/data/S362_script_mutants.py's G27, an H0 log read as no verdict
# (case 3, the precondition).
# By hand:
#
#   bash tests/test_audit_gate_script.sh [path-to-gate.sh]
#
# The sandbox is tests/test_gate_script.sh's: a throwaway git repository, stubs
# for cmake, ctest and clang-format.sh, and a build/src/chesso that prints a
# canned signature. No engine is built and no suite runs. Since S362 the gate
# reads both build directories' caches before the suite (F10), so the sandbox
# carries the three lines of each it reads.
#
# F03. NO TEST HOLDS THE GATE TO RUNNING THE SUITE. tests/test_gate_script.sh
# stubs cmake and ctest to exit 0 and never makes one fail, so it passes on a
# gate.sh with the TESTS rule's whole command deleted.
#
#   1. the fast label red in build-tune alone -> GATE-FAILED, before any
#      signature is read. Holds at bbe2cec; red on a gate.sh without the suite.
#
# F07. THE 20 MB RULE READS RENAMES IN ONE MODE AND NOT IN THE OTHER.
# `--message` lists what the commit adds with `git diff --cached`, which
# detects renames by default, and keeps `--diff-filter=AM`; a file renamed and
# enlarged is status R and is never sized. The same commit read by ref goes
# through `git diff-tree`, which does not detect renames, and is refused.
#
#   2. a tracked file under the line, renamed and grown past it, staged,
#      `--message` -> GATE-FAILED naming the file
#
# F08. DEC-220'S BLOCK IS HELD TO ITS LOG BY TWO SHAS AND NOTHING ELSE. The
# estimate, the LLR, the verdict and the counts are a claim: tools/ledger.py
# prints plan.md's ledger from the block, never from the log.
#
#   3. precondition: a block that says what its log says   -> GATE-DONE
#   4. the same block with the estimate's sign and the verdict turned over
#      -> GATE-FAILED

set -uo pipefail

# The caller's repository stays out (S418): every variable git lists as naming
# a repository is cleared before anything here runs git. DEV_MANUAL.md, "Test".
unset $(git rev-parse --local-env-vars)
# And none of the caller's git configuration (S420): no global and no system
# file, for git here and in every program this starts. DEV_MANUAL.md, "Test".
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1

gate_script="${1:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/tools/gate.sh}"
failures=0

fail()
{
  echo "FAIL: $*" >&2
  failures=$((failures + 1))
}

[[ -r "$gate_script" ]] || { echo "FAIL: no script at $gate_script" >&2; exit 1; }

tmp="$(mktemp -d "${TMPDIR:-/tmp}/chesso-audit-gate.XXXXXX")"
trap 'rm -rf "$tmp"' EXIT

make_sandbox()
{
  rm -rf "$tmp/stub" "$tmp/repo"
  mkdir -p "$tmp/stub" "$tmp/repo/tools" "$tmp/repo/build/src" "$tmp/repo/adocs/data"
  printf '#!/bin/sh\nexit 0\n' > "$tmp/stub/cmake"
  # Red for build-tune when the sandbox says so, green otherwise.
  cat > "$tmp/stub/ctest" << 'STUB'
#!/bin/sh
here="$(dirname "$0")"
if [ -e "$here/tune_is_red" ]; then
  case "$*" in *build-tune*) exit 8 ;; esac
fi
exit 0
STUB
  chmod +x "$tmp/stub/cmake" "$tmp/stub/ctest"
  printf '#!/bin/sh\nexit 0\n' > "$tmp/repo/clang-format.sh"
  printf '#!/bin/sh\ncat > /dev/null\necho "bestmove e2e4"\necho "12345 nodes 999 nps"\n' \
    > "$tmp/repo/build/src/chesso"
  chmod +x "$tmp/repo/clang-format.sh" "$tmp/repo/build/src/chesso"
  mkdir -p "$tmp/repo/build-tune"
  printf 'CMAKE_BUILD_TYPE:STRING=Release\nCHESSO_TUNE:BOOL=OFF\nCMAKE_HOME_DIRECTORY:INTERNAL=%s\n' \
    "$tmp/repo" > "$tmp/repo/build/CMakeCache.txt"
  printf 'CMAKE_BUILD_TYPE:STRING=Release\nCHESSO_TUNE:BOOL=ON\nCMAKE_HOME_DIRECTORY:INTERNAL=%s\n' \
    "$tmp/repo" > "$tmp/repo/build-tune/CMakeCache.txt"
  cp "$gate_script" "$tmp/repo/tools/gate.sh"
  chmod +x "$tmp/repo/tools/gate.sh"
  git -C "$tmp/repo" init -q
  git -C "$tmp/repo" config user.email audit@example.invalid
  git -C "$tmp/repo" config user.name audit
  printf 'build\nbuild-tune\n' > "$tmp/repo/.gitignore"
  printf 'notes\n' > "$tmp/repo/adocs/notes.md"
  git -C "$tmp/repo" add -A
  git -C "$tmp/repo" commit -q -m "audit sandbox, base"
}

gate()
{
  # gate <args...>: prints the gate's whole output, then its status on a line.
  (
    cd "$tmp/repo" || exit 127
    PATH="$tmp/stub:$PATH" tools/gate.sh "$@"
  ) > "$tmp/out.txt" 2>&1
  echo $?
}

show()
{
  sed 's/^/    /' "$tmp/out.txt" >&2
}

# 1. F03. A red fast label in the tune build stops the gate.
make_sandbox
: > "$tmp/stub/tune_is_red"
status="$(gate)"
if [[ "$status" == 0 ]] || ! grep -q '^GATE-FAILED: TESTS rule command failed' "$tmp/out.txt"; then
  fail "case 1 (F03): ctest red in build-tune and the gate did not refuse on the suite, exit $status"
  show
fi

# 2. F07. A tracked file renamed and grown past the line, in --message mode.
make_sandbox
python3 - "$tmp/repo/adocs/data/report.txt" 600000 1 << 'PY'
import random, sys
random.seed(int(sys.argv[3]))
with open(sys.argv[1], "w") as out:
    for i in range(int(sys.argv[2])):
        out.write("%d line\n" % random.getrandbits(60))
PY
git -C "$tmp/repo" add -A
git -C "$tmp/repo" commit -q -m "a report under the line"
git -C "$tmp/repo" mv adocs/data/report.txt adocs/data/report_v2.txt
python3 - "$tmp/repo/adocs/data/report_v2.txt" 500000 2 << 'PY'
import random, sys
random.seed(int(sys.argv[3]))
with open(sys.argv[1], "a") as out:
    for i in range(int(sys.argv[2])):
        out.write("%d more\n" % random.getrandbits(60))
PY
git -C "$tmp/repo" add -A
bytes="$(wc -c < "$tmp/repo/adocs/data/report_v2.txt")"
printf 'Rename and extend the report\n' > "$tmp/msg.txt"
if ((bytes <= 20 * 1024 * 1024)); then
  fail "case 2: the fixture is $bytes bytes, not over the line; the case proves nothing"
elif ! git -C "$tmp/repo" diff --cached --raw | grep -q $'\tadocs/data/report_v2.txt$'; then
  fail "case 2: the fixture is not staged"
else
  status="$(gate --message "$tmp/msg.txt")"
  if [[ "$status" == 0 ]] || ! grep -q 'report_v2.txt' "$tmp/out.txt"; then
    fail "case 2 (F07): a $bytes byte file entered by rename passed --message, exit $status: $(tail -1 "$tmp/out.txt")"
  fi
fi

# 3 and 4. F08. The block against its log's own result.
write_log()
{
  cat > "$tmp/repo/adocs/data/run.log" << 'LOG'
Results of cand-1a2b3c4 vs ref-5d6e7f8 (8+0.08, 1t, 16MB, noob_3moves.epd):
Elo: -13.23 +/- 8.24, nElo: -19.03 +/- 11.84
LOS: 0.08 %, DrawRatio: 38.19 %, PairsRatio: 0.86
Games: 3310, Wins: 822, Losses: 948, Draws: 1540, Points: 1592.0 (48.10 %)
Ptnml(0-2): [122, 428, 632, 400, 73], WL/DD Ratio: 0.90
LLR: -2.95 (-100.2%) (-2.94, 2.94) [0.00, 5.00]
SPRT ([0.00, 5.00]) completed - H0 was accepted
LOG
}

block()
{
  # block <elo line> <llr line>
  printf 'Record S999 verdict\n\nA body.\n\n'
  printf 'SPRT | cand 1a2b3c4 vs ref 5d6e7f8, 8+0.08, Hash=16, noob_3moves.epd, {0, 5} nElo\n'
  printf '%s\n%s\n' "$1" "$2"
  printf 'Games | N: 3310 W: 822 L: 948 D: 1540, Ptnml [122, 428, 632, 400, 73]\n'
  printf 'Wall | 1 h 35 m, 2072.7 games/h, forfeits 0\n'
  printf 'Log | adocs/data/run.log\n'
}

make_sandbox
write_log
git -C "$tmp/repo" add -A
block 'Elo | -13.23 +/- 8.24, nElo -19.03 +/- 11.84' 'LLR | -2.95 (-2.94, 2.94) -> H0' > "$tmp/msg.txt"
status="$(gate --message "$tmp/msg.txt")"
if [[ "$status" != 0 ]] || ! grep -q '^GATE-DONE' "$tmp/out.txt"; then
  fail "case 3 (precondition): a block that says what its log says was refused, exit $status"
  show
fi

block 'Elo | 13.23 +/- 8.24, nElo 19.03 +/- 11.84' 'LLR | 2.95 (-2.94, 2.94) -> H1' > "$tmp/msg.txt"
status="$(gate --message "$tmp/msg.txt")"
if [[ "$status" == 0 ]]; then
  fail "case 4 (F08): the log reads Elo -13.23, LLR -2.95, H0 accepted; a block claiming +13.23, +2.95, H1 passed: $(tail -1 "$tmp/out.txt")"
fi

if ((failures > 0)); then
  echo "$failures failure(s)" >&2
  exit 1
fi
echo "ok"
