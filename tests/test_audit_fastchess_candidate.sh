#!/usr/bin/env bash
#
# Regression test for adocs/audit/2026-12-01_tools_methods.md, findings F01 and
# F02. Written by the audit, NOT registered in tests/CMakeLists.txt: it is red
# at bbe2cec and the audit fixes nothing. Run it by hand:
#
#   bash tests/test_audit_fastchess_candidate.sh [path-to-fastchess.sh]
#
# No game is played and no engine is compiled. The sandbox is the one
# tests/test_fastchess_script.sh builds, cut down: a throwaway git repository,
# a `fastchess` stub on PATH that records that it ran, one-line shell scripts
# for the two engines, and pre-built reference worktrees so nothing is built.
#
# F01. THE A/A GUARD ASKS WHETHER THE TREE IS HEAD'S, NOT WHETHER THE BUILD IS.
# fastchess.sh refuses a run whose two sides are one build ("there is nothing
# to measure") unless AA=1. It decides that from `git add -A`'s tree against
# HEAD's, so one file that reaches no binary -- a note under adocs/, an edit to
# a tracked document -- makes the tree "dirty", the guard stands down, and an
# SPRT of HEAD against HEAD is played under the name `cand-<HEAD>+<hex>`.
#
#   0. precondition: clean tree, REF unset                    -> refused
#   1. one untracked file outside every build input           -> refused
#   2. one tracked document edited, binary rebuilt (`-dirty`) -> refused
#   3. control: a tracked file under src/ edited and built    -> played
#
# F02. ONLY TWO OF THE CANDIDATE'S BUILD SETTINGS ARE READ. The reference is
# configured Release with the candidate's CHESSO_ARCH and CHESSO_TUNE, and
# nothing reads build/'s CMAKE_BUILD_TYPE, flags or compiler, so a build/ that
# is not Release is played against a Release reference with no line of the
# banner saying so.
#
#   4. build/ configured Debug, a real src/ diff -> refused, or the banner
#      names the build type
#
# Cases 0 and 3 hold at bbe2cec. Cases 1, 2 and 4 are the findings and are red
# there.

set -uo pipefail

script_under_test="${1:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/fastchess.sh}"
failures=0

fail()
{
  echo "FAIL: $*" >&2
  failures=$((failures + 1))
}

[[ -r "$script_under_test" ]] || { echo "FAIL: no script at $script_under_test" >&2; exit 1; }

stub_engine()
{
  # stub_engine <path> <stamp>: answers `uci` as the real engine does since
  # S212, `id name Chesso <sha>[-dirty] <arch>`.
  printf '#!/bin/sh\nprintf "id name Chesso %s native\\nuciok\\n"\nexit 0\n' "$2" > "$1"
  chmod +x "$1"
}

make_sandbox()
{
  local tmp sha rev
  tmp="$(mktemp -d "${TMPDIR:-/tmp}/chesso-audit-fastchess.XXXXXX")"
  mkdir -p "$tmp/build/src" "$tmp/books" "$tmp/stub" "$tmp/src" "$tmp/adocs"
  : > "$tmp/books/noob_3moves.epd"

  cat > "$tmp/stub/fastchess" << 'STUB'
#!/bin/sh
here="$(dirname "$0")/.."
touch "$here/fastchess_invoked"
printf '%s\n' "$@" > "$here/fastchess_args"
exit 0
STUB
  chmod +x "$tmp/stub/fastchess"

  cp "$script_under_test" "$tmp/fastchess.sh"
  chmod +x "$tmp/fastchess.sh"

  git -C "$tmp" init -q
  printf 'int main() { return 0; }\n' > "$tmp/src/engine.cpp"
  printf 'a tracked document\n' > "$tmp/adocs/status.md"
  printf 'build\n.ref-builds\n' > "$tmp/.gitignore"
  # The harness's own files at the top of the sandbox are not the tree's.
  printf '/*\n!/.gitignore\n!/src/\n!/adocs/\n' > "$tmp/.git/info/exclude"
  git -C "$tmp" add .gitignore src/engine.cpp adocs/status.md
  git -C "$tmp" -c user.email=audit@example.invalid -c user.name=audit \
    commit -q -m "audit sandbox, parent"
  printf '// second\n' >> "$tmp/src/engine.cpp"
  git -C "$tmp" add src/engine.cpp
  git -C "$tmp" -c user.email=audit@example.invalid -c user.name=audit \
    commit -q -m "audit sandbox, head"

  sha="$(git -C "$tmp" rev-parse --short HEAD)"
  stub_engine "$tmp/build/src/chesso" "$sha"
  printf 'CHESSO_ARCH:STRING=native\nCHESSO_TUNE:BOOL=OFF\nCMAKE_BUILD_TYPE:STRING=Release\n' \
    > "$tmp/build/CMakeCache.txt"

  for rev in HEAD HEAD~1; do
    sha="$(git -C "$tmp" rev-parse --short "$rev")"
    git -C "$tmp" worktree add --detach -q "$tmp/.ref-builds/$sha" "$rev"
    mkdir -p "$tmp/.ref-builds/$sha/build/src"
    printf 'CHESSO_ARCH:STRING=native\nCHESSO_TUNE:BOOL=OFF\nCMAKE_BUILD_TYPE:STRING=Release\n' \
      > "$tmp/.ref-builds/$sha/build/CMakeCache.txt"
    stub_engine "$tmp/.ref-builds/$sha/build/src/chesso" "$sha"
  done

  echo "$tmp"
}

# REF, AA and the rest unset: the default reference, HEAD, is what F01 is about.
run_sandbox()
{
  local tmp="$1"
  (
    cd "$tmp" || exit 127
    export PATH="$tmp/stub:$PATH" OUT="$tmp/out"
    unset REF AA CAND SRAND ROUNDS TC HASH BARE_FEN SPRT_BOUNDS SPRT_ROUNDS
    ./fastchess.sh --fast
  ) > "$tmp/out.txt" 2>&1
  echo $?
}

show()
{
  echo "--- $1/out.txt ---" >&2
  sed 's/^/    /' "$1/out.txt" >&2
  echo "--- end ---" >&2
}

expect_refused()
{
  # expect_refused <case> <sandbox> <status>
  local name="$1" tmp="$2" status="$3"
  if [[ -e "$tmp/fastchess_invoked" ]]; then
    fail "$name: fastchess was invoked -- both sides are HEAD's build and an SPRT was played"
    show "$tmp"
  elif [[ "$status" == 0 ]]; then
    fail "$name: exit 0 without playing"
    show "$tmp"
  fi
}

# 0. Precondition: the guard exists and fires on a clean tree.
dir="$(make_sandbox)"
status="$(run_sandbox "$dir")"
expect_refused "case 0 (precondition, clean tree)" "$dir" "$status"
grep -q 'same build' "$dir/out.txt" \
  || { fail "case 0: the refusal does not say the two sides are the same build"; show "$dir"; }
rm -rf "$dir"

# 1. One untracked note that reaches no binary. The binary is HEAD's, clean.
dir="$(make_sandbox)"
printf 'a note\n' > "$dir/adocs/note.md"
status="$(run_sandbox "$dir")"
expect_refused "case 1 (F01, an untracked file outside every build input)" "$dir" "$status"
rm -rf "$dir"

# 2. One tracked document edited, and build/ rebuilt after it, so the stamp
#    reads `-dirty` as cmake/build_info.cmake would write it. The engine is
#    still HEAD's source.
dir="$(make_sandbox)"
printf 'edited after the commit\n' >> "$dir/adocs/status.md"
stub_engine "$dir/build/src/chesso" "$(git -C "$dir" rev-parse --short HEAD)-dirty"
status="$(run_sandbox "$dir")"
expect_refused "case 2 (F01, a tracked document edited, binary rebuilt)" "$dir" "$status"
rm -rf "$dir"

# 3. Control: a real candidate. src/ edited, build/ rebuilt. This must play, or
#    the three cases above would pass on a script that refuses everything.
dir="$(make_sandbox)"
printf '// a change under test\n' >> "$dir/src/engine.cpp"
stub_engine "$dir/build/src/chesso" "$(git -C "$dir" rev-parse --short HEAD)-dirty"
status="$(run_sandbox "$dir")"
if [[ "$status" != 0 || ! -e "$dir/fastchess_invoked" ]]; then
  fail "case 3 (control): a candidate with a src/ diff was not played, exit $status"
  show "$dir"
fi
rm -rf "$dir"

# 4. F02: the same real candidate, from a build/ configured Debug. The
#    reference is always configured Release.
dir="$(make_sandbox)"
printf '// a change under test\n' >> "$dir/src/engine.cpp"
stub_engine "$dir/build/src/chesso" "$(git -C "$dir" rev-parse --short HEAD)-dirty"
printf 'CHESSO_ARCH:STRING=native\nCHESSO_TUNE:BOOL=OFF\nCMAKE_BUILD_TYPE:STRING=Debug\n' \
  > "$dir/build/CMakeCache.txt"
status="$(run_sandbox "$dir")"
if [[ -e "$dir/fastchess_invoked" ]] && ! grep -q 'Debug' "$dir/out.txt"; then
  fail "case 4 (F02): a Debug build/ was played against a Release reference and no line of the output says Debug"
  show "$dir"
fi
rm -rf "$dir"

if ((failures > 0)); then
  echo "$failures failure(s)" >&2
  exit 1
fi
echo "ok"
