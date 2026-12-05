#!/usr/bin/env bash
#
# Smoke test for tools/gate.sh, the commit gate. S189, DEC-140; S233, DEC-220;
# S362.
#
# The gate has three jobs. The first is to run the TESTS rule's suite in both
# build directories and stop on any red in it. The second is to compare one
# number the binary prints with one number the commit message claims, and to
# be right about when the number is owed. The third, from S233, is to hold a
# verdict-closing commit's result block to DEC-220's shape and to the log it
# names. None of the cases needs a real engine or a real suite: the sandbox is
# a throwaway git repository whose PATH holds stubs for cmake, ctest and
# clang-format.sh that record every call and exit 0 unless a case turns one
# red, two CMakeCache.txt files holding the lines the gate reads, and a
# `build/src/chesso` that prints a canned signature line. So this test
# measures the gate's logic and nothing about the machine it runs on.
#
# Until S362 every stub was a bare `exit 0` and none recorded anything, so the
# test passed on a gate.sh with the TESTS rule's whole command deleted
# (2026-12-01_tools_methods-F03). Cases 25 to 28 are the guard; the cut is
# G01 in adocs/data/S362_script_mutants.py.
#
#   1. `Bench: <n>` matching the binary, src/ touched      -> GATE-DONE, exit 0
#   2. `Bench: <n>` not matching                           -> GATE-FAILED, both
#                                                             numbers named
#   3. src/ touched, neither line                          -> GATE-FAILED
#   4. no src/ change, neither line                        -> GATE-DONE
#   5. `No functional change` over a matching parent       -> GATE-DONE
#   6. `No functional change` over a non-matching parent   -> GATE-FAILED
#   7. both lines at once                                  -> GATE-FAILED
#   8. a binary that prints no signature line              -> exactly one
#                                                             GATE-FAILED
#   9. static: parses under `bash -n`, and uses none of the bash 4 forms the
#      MacBook's bash 3.2 does not have
#  10. `No functional change` with no `Bench:` anywhere in the ancestry ->
#      exactly one GATE-FAILED, and it names --build-parent
#
# DEC-220's result block, S233. An `SPRT |` line in the message is the trigger
# and the log it names is the evidence:
#
#  11. a whole block over a tracked log whose last result carries the same
#      two shas and, since S362, every number the block states -> GATE-DONE
#  12. one of the six lines missing                         -> GATE-FAILED
#                                                              naming that line
#  13. one of the six malformed                             -> GATE-FAILED
#                                                              naming that line
#  14. one of the six written twice                         -> GATE-FAILED
#  15. a block whose shas are not the log's                 -> GATE-FAILED
#                                                              naming both
#  16. a `Log |` path that is untracked, and one that does not exist at all
#                                                           -> GATE-FAILED each
#  17. the same commit with no `SPRT |` line                -> GATE-DONE, and
#                                                              no block check
#
# DEC-235's size line, S241. A commit adds no file over 20 MB; S240's reports
# reached GitHub at 59 MB each:
#
#  18. a commit adding a 21 MB file                          -> GATE-FAILED,
#                                                              naming file and
#                                                              size, no suite
#  19. the same at 19 MB                                     -> GATE-DONE
#  20. the 21 MB file staged, in --message mode              -> GATE-FAILED
#
# A candidate played from a dirty working tree, S256. fastchess.sh names it
# `cand-<HEAD>+<hex>`, the hex the start of the saved diff's blob id:
#
#  21. a block with the token, over its log and the committed diff
#                                                           -> GATE-DONE,
#                                                              naming the diff
#  22. the same with the diff gone from the commit          -> GATE-FAILED
#                                                              naming the hex
#  23. the diff staged, in --message mode                   -> GATE-DONE
#  24. a log naming `cand-1a2b3c44<hex>`: the `+` is a literal, not a regex
#      quantifier                                           -> GATE-FAILED
#
# The suite itself and what it builds, S362 (F03, F10):
#
#  25. a green commit: calls.log holds both directories built, both tested
#      under `-L fast` with `--no-tests=error`, the format check, then the
#      bench, in that order and nothing else              -> GATE-DONE
#  26. `cmake --build` red in build, `ctest` red in build, the same two in
#      build-tune, `clang-format.sh` red, each in turn   -> GATE-FAILED for the
#                                                             suite, last line,
#                                                             no bench read
#  27. a fast label that selects nothing, in each directory -> GATE-FAILED,
#      over a ctest stub shown to exit 0 without the flag     no bench read
#  28. `build` Debug, RelWithDebInfo or tune; `build-tune` not tune, Debug,
#      unconfigured, or with an empty or IGNORE CHESSO_TUNE; a cache configured
#      from another checkout or from a path that is gone -> GATE-FAILED naming
#                                                             the directory,
#                                                             nothing called;
#      `build-tune` with CHESSO_TUNE=1, and a cache configured from this
#      checkout through a symlink                         -> GATE-DONE
#
# A file that enters by rename, S362 (F07):
#
#  29. a tracked file under the line, renamed and grown past it, shown to be
#      a rename to a plain `git diff --cached`: staged in --message mode, then
#      committed and read by ref                          -> GATE-FAILED each,
#                                                             naming file and
#                                                             size, no suite
#
# Every number of DEC-220's block against its log's last result, S362 (F08):
#
#  30. the whole block over a log with a progress block and a final one
#                                                          -> GATE-DONE
#  31. the `{e0, e1}` pair's two ends, the Elo, its error, the nElo, its
#      error, the LLR, its two bounds, the verdict (twice), N, W, L, D and the
#      pentanomial, each turned alone
#                                                          -> GATE-FAILED naming
#                                                             the field
#  32. the progress block's numbers                        -> GATE-FAILED; the
#      final block's spelt `+5.75`, `4.370`                -> GATE-DONE
#  33. a log with no `completed -` line: `none`            -> GATE-DONE; `H1`
#                                                          -> GATE-FAILED
#  34. its only `completed -` line above the last `Results of` line: `none`
#                                                          -> GATE-DONE; `H1`
#                                                          -> GATE-FAILED
#  35. a progress block naming other shas: the final shas  -> GATE-DONE; the
#      progress block's                                    -> GATE-FAILED
#
# Entries the size loop must read right, S362's fast check:
#
#  36. a submodule pointer, mode 160000, staged and then committed
#                                                          -> GATE-DONE each
#  37. a symlink replaced by a 21 MB file, a type change, staged and then
#      committed                                           -> GATE-FAILED each
#
# The tree a ref is judged on and the parent it is judged against, S350
# (2026-12-01_adversarial-F04), over a binary that benches what the checkout
# holds:
#
#  38. a ref other than HEAD, judged from a checkout of another commit
#                                                          -> GATE-FAILED for
#                                                             the tree, nothing
#                                                             called; from a
#                                                             checkout of it,
#                                                             judged on its own
#                                                             bench
#  39. HEAD over an uncommitted edit of src/, unstaged and staged, and over an
#      untracked src/*.cpp                                 -> GATE-FAILED each,
#                                                             nothing called;
#      an untracked file outside src/                      -> GATE-DONE
#  40. --build-parent over a cached parent binary: one whose `id name` names
#      the parent                                          -> asked and reused;
#      another commit, `-dirty`, ` tune`, the bare name, no answer, another
#      engine                                              -> GATE-FAILED naming
#                                                             the answer, not
#                                                             benched
#  41. a block's log by ref: edited at a later commit or unstaged
#                                                          -> GATE-FAILED for
#                                                             the tree; hidden
#                                                             from git by
#                                                             skip-worktree or
#                                                             assume-unchanged
#                                                          -> GATE-DONE on the
#                                                             ref's own log
#  42. a block's log by ref where the index is not the ref's and the working
#      tree is: an edit staged, a conflicted cherry-pick   -> GATE-DONE on the
#                                                             ref's own log;
#      a block naming a tracked directory                  -> GATE-FAILED, not
#                                                             a log the ref holds
#  43. --build-parent over a cached binary naming another commit that shares
#      the parent's first seven hex digits, or the seven digits both share
#                                                          -> GATE-FAILED naming
#                                                             the answer, not
#                                                             benched
#
# Usage: test_gate_script.sh <gate.sh>

set -uo pipefail

gate_script="${1:?path to gate.sh}"
failures=0

fail()
{
  echo "FAIL: $*" >&2
  failures=$((failures + 1))
}

if [[ ! -r "$gate_script" ]]; then
  echo "FAIL: no script at $gate_script" >&2
  exit 1
fi

tmp="$(mktemp -d "${TMPDIR:-/tmp}/chesso-gate-smoke.XXXXXX")"
trap 'rm -rf "$tmp"' EXIT

mkdir -p "$tmp/stub" "$tmp/repo/tools" "$tmp/repo/src" "$tmp/repo/build/src" \
         "$tmp/repo/docs"

# The utilities the gate reaches for, linked in by name. git is real: the gate
# reads a commit's message and its touched paths, which is the half of its
# logic a stub would hide.
for util in bash sh dirname basename mkdir rm cat chmod grep sed cut head tail \
            printf git env tr wc; do
  path="$(command -v "$util")" || { echo "FAIL: no $util on this machine" >&2; exit 1; }
  ln -s "$path" "$tmp/stub/$util"
done

cp "$gate_script" "$tmp/repo/tools/gate.sh"
chmod +x "$tmp/repo/tools/gate.sh"

# The suite the gate runs, stubbed: green by default, and every call recorded
# in calls.log with its arguments, so a case can ask what the gate ran and in
# what order (S362, 2026-12-01_tools_methods-F03 -- until then every stub was
# a bare `exit 0`, and the test passed on a gate.sh with the whole TESTS
# command deleted). A file under $tmp/red turns one call red:
#
#   cmake_build, cmake_build-tune   `cmake --build <dir>` exits 2
#   ctest_build, ctest_build-tune   `ctest --test-dir <dir>` exits 8
#   empty_build, empty_build-tune   that ctest selects no test: it prints what
#                                   ctest prints and exits 0, or 8 under
#                                   `--no-tests=error`, as ctest does
#   clang_format                    `clang-format.sh` exits 1
calls="$tmp/calls.log"
mkdir -p "$tmp/red"
cat > "$tmp/stub/cmake" << STUB
#!/bin/sh
echo "cmake \$*" >> "$calls"
case "\$* " in
  *"--build build "*) [ -e "$tmp/red/cmake_build" ] && exit 2 ;;
  *"--build build-tune "*) [ -e "$tmp/red/cmake_build-tune" ] && exit 2 ;;
esac
exit 0
STUB
cat > "$tmp/stub/ctest" << STUB
#!/bin/sh
echo "ctest \$*" >> "$calls"
case "\$* " in
  *"--test-dir build "*) dir=build ;;
  *"--test-dir build-tune "*) dir=build-tune ;;
  *) dir=none ;;
esac
[ -e "$tmp/red/ctest_\$dir" ] && exit 8
if [ -e "$tmp/red/empty_\$dir" ]; then
  echo "No tests were found!!!"
  case "\$* " in *" --no-tests=error "*) exit 8 ;; esac
fi
exit 0
STUB
cat > "$tmp/repo/clang-format.sh" << STUB
#!/bin/sh
echo "clang-format.sh \$*" >> "$calls"
[ -e "$tmp/red/clang_format" ] && exit 1
exit 0
STUB
chmod +x "$tmp/stub/cmake" "$tmp/stub/ctest" "$tmp/repo/clang-format.sh"

# The two caches the gate reads before the suite (S362, F10): `build` Release
# with CHESSO_TUNE off, `build-tune` Release with it on, each configured from
# the repository it sits in. Only the lines the gate reads; a case that bends
# one rewrites it and puts it back. `-` writes an empty CHESSO_TUNE.
set_cache()
{
  # set_cache <repo> <dir> <build type> <CHESSO_TUNE value> [source directory]
  local tune="$4"
  [[ "$tune" == "-" ]] && tune=""
  mkdir -p "$1/$2"
  printf '# This is the CMakeCache file.\nCMAKE_BUILD_TYPE:STRING=%s\nCHESSO_TUNE:BOOL=%s\nCMAKE_HOME_DIRECTORY:INTERNAL=%s\n' \
    "$3" "$tune" "${5:-$1}" > "$1/$2/CMakeCache.txt"
}
set_cache "$tmp/repo" build Release OFF
set_cache "$tmp/repo" build-tune Release ON

# The binary. `bench` is reached over stdin, so the stub reads its input away
# and prints the eight bestmove lines and the signature, which is the shape
# `bench_of` parses. It records its call too: a `chesso bench` line in
# calls.log is the signature being read.
set_bench()
{
  if [[ "$1" == "none" ]]; then
    printf '#!/bin/sh\ncat > /dev/null\necho "chesso bench" >> "%s"\necho "bestmove e2e4"\n' \
      "$calls" > "$tmp/repo/build/src/chesso"
  else
    printf '#!/bin/sh\ncat > /dev/null\necho "chesso bench" >> "%s"\necho "bestmove e2e4"\necho "%s nodes 999 nps"\n' \
      "$calls" "$1" > "$tmp/repo/build/src/chesso"
  fi
  chmod +x "$tmp/repo/build/src/chesso"
}
set_bench 12345

git -C "$tmp/repo" init -q
git -C "$tmp/repo" config user.email smoke@example.invalid
git -C "$tmp/repo" config user.name smoke

commit()
{
  # commit <message> [path ...]
  local message="$1"
  shift

  for path in "$@"; do
    echo "$RANDOM $path" >> "$tmp/repo/$path"
    git -C "$tmp/repo" add "$path"
  done

  git -C "$tmp/repo" commit -q --allow-empty -m "$message"
}

run_gate()
{
  run_gate_in "$tmp/repo" "$@"
}

run_gate_in()
{
  # run_gate_in <repo> [gate arguments ...]
  local repo="$1"
  shift
  : > "$calls"
  (
    cd "$repo" || exit 127
    export PATH="$tmp/stub"
    ./tools/gate.sh "$@"
  ) > "$tmp/out.txt" 2>&1
  echo $?
}

show()
{
  echo "--- out.txt ---" >&2
  sed 's/^/    /' "$tmp/out.txt" >&2
  echo "--- end ---" >&2
}

done_markers()   { grep -c 'GATE-DONE'   "$tmp/out.txt"; }
failed_markers() { grep -c 'GATE-FAILED' "$tmp/out.txt"; }

# The root of the ancestry, so cases 5 and 6 have a parent to read.
commit "root

Bench: 12345
Co-Authored-By: nobody <nobody@example.invalid>" src/a.cpp

# 1. A matching Bench line over a src/ change.
commit "a functional change

Bench: 12345
Co-Authored-By: nobody <nobody@example.invalid>" src/b.cpp
status="$(run_gate)"
if [[ "$status" -ne 0 ]]; then
  fail "1: matching Bench line exited $status"; show
fi
if [[ "$(done_markers)" -ne 1 || "$(failed_markers)" -ne 0 ]]; then
  fail "1: expected exactly one GATE-DONE"; show
fi
if ! grep -q 'GATE-DONE 12345' "$tmp/out.txt"; then
  fail "1: GATE-DONE does not carry the total"; show
fi

# 2. The same, with the previous signature left in the message: the case the
#    accepts asks to be observed red, and the reason the gate exists.
commit "a functional change carrying a stale signature

Bench: 12344
Co-Authored-By: nobody <nobody@example.invalid>" src/c.cpp
status="$(run_gate)"
if [[ "$status" -eq 0 ]]; then
  fail "2: a stale Bench line exited 0"; show
fi
if [[ "$(failed_markers)" -ne 1 ]]; then
  fail "2: expected exactly one GATE-FAILED, got $(failed_markers)"; show
fi
if ! grep -q '12344' "$tmp/out.txt" || ! grep -q '12345' "$tmp/out.txt"; then
  fail "2: the marker does not name both numbers"; show
fi

# Amended to the total the binary benches, which is what a developer does when
# the gate refuses -- red, then green, on the same commit. It also keeps the
# ancestry consistent for cases 5 and 6, whose parent walk reads the nearest
# `Bench:` line and would otherwise read this rejected one.
git -C "$tmp/repo" commit -q --amend -m "a functional change, signature corrected

Bench: 12345
Co-Authored-By: nobody <nobody@example.invalid>"
status="$(run_gate)"
if [[ "$status" -ne 0 ]]; then
  fail "2: the amended commit did not go green, exited $status"; show
fi

# 3. src/ touched, no line at all.
commit "a functional change with no signature at all" src/d.cpp
status="$(run_gate)"
if [[ "$status" -eq 0 ]]; then
  fail "3: a missing signature exited 0"; show
fi
if [[ "$(failed_markers)" -ne 1 ]]; then
  fail "3: expected exactly one GATE-FAILED"; show
fi

git -C "$tmp/repo" commit -q --amend -m "a functional change with its signature

Bench: 12345
Co-Authored-By: nobody <nobody@example.invalid>"

# 4. Documentation only: nothing under src/ moved, so nothing is owed.
commit "a documentation change" docs/manual.md
status="$(run_gate)"
if [[ "$status" -ne 0 ]]; then
  fail "4: a docs-only commit exited $status"; show
fi
if [[ "$(done_markers)" -ne 1 ]]; then
  fail "4: expected exactly one GATE-DONE"; show
fi

# 5. `No functional change` where the binary agrees with the ancestry.
commit "a rename that changes no search line

No functional change
Co-Authored-By: nobody <nobody@example.invalid>" src/e.cpp
status="$(run_gate)"
if [[ "$status" -ne 0 ]]; then
  fail "5: a true 'No functional change' exited $status"; show
fi
if [[ "$(done_markers)" -ne 1 ]]; then
  fail "5: expected exactly one GATE-DONE"; show
fi

# 6. The same claim against a binary that no longer benches the parent's total
#    -- a change that was thought neutral and was not. INV-6's whole point.
set_bench 11111
status="$(run_gate)"
if [[ "$status" -eq 0 ]]; then
  fail "6: a false 'No functional change' exited 0"; show
fi
if [[ "$(failed_markers)" -ne 1 ]]; then
  fail "6: expected exactly one GATE-FAILED"; show
fi
if ! grep -q '11111' "$tmp/out.txt" || ! grep -q '12345' "$tmp/out.txt"; then
  fail "6: the marker does not name both numbers"; show
fi
set_bench 12345

# 7. Both lines at once: the message contradicts itself and the gate does not
#    pick a winner.
commit "a change that claims both things

Bench: 12345
No functional change
Co-Authored-By: nobody <nobody@example.invalid>" src/f.cpp
status="$(run_gate)"
if [[ "$status" -eq 0 ]]; then
  fail "7: a message carrying both lines exited 0"; show
fi
if [[ "$(failed_markers)" -ne 1 ]]; then
  fail "7: expected exactly one GATE-FAILED"; show
fi

# 8. A binary that prints no signature at all -- a `bench` that regressed, or a
#    build that is not this engine. One marker, not a bare shell error.
set_bench none
commit "a functional change

Bench: 12345
Co-Authored-By: nobody <nobody@example.invalid>" src/g.cpp
status="$(run_gate)"
if [[ "$status" -eq 0 ]]; then
  fail "8: a binary with no signature line exited 0"; show
fi
if [[ "$(failed_markers)" -ne 1 ]]; then
  fail "8: expected exactly one GATE-FAILED, got $(failed_markers)"; show
fi
if ! grep -q "GATE-FAILED.*nodes" "$tmp/out.txt"; then
  fail "8: the marker does not say the signature line is missing"; show
fi
set_bench 12345

# 10. `No functional change` over an ancestry that carries no `Bench:` line at
#     all -- a history from before DEC-140, which is the situation
#     `--build-parent` exists for. A second repository, because the one above
#     has carried a `Bench:` line since its root commit.
#
#     This is the case the S189 fast check found missing: the parent walk had
#     no `|| true`, so with no match `grep` exited 1, `pipefail` failed the
#     assignment and errexit killed the script one line above the message
#     written for it -- the generic `GATE-FAILED: exited 1` on the one path
#     that most needs to say what to do next.
mkdir -p "$tmp/repo2/tools" "$tmp/repo2/src" "$tmp/repo2/build/src"
cp "$gate_script" "$tmp/repo2/tools/gate.sh"
chmod +x "$tmp/repo2/tools/gate.sh"
cp "$tmp/repo/clang-format.sh" "$tmp/repo2/clang-format.sh"
cp "$tmp/repo/build/src/chesso" "$tmp/repo2/build/src/chesso"
set_cache "$tmp/repo2" build Release OFF
set_cache "$tmp/repo2" build-tune Release ON

git -C "$tmp/repo2" init -q
git -C "$tmp/repo2" config user.email smoke@example.invalid
git -C "$tmp/repo2" config user.name smoke
echo "before the rule" > "$tmp/repo2/src/old.cpp"
git -C "$tmp/repo2" add src/old.cpp
git -C "$tmp/repo2" commit -q -m "a commit from before DEC-140"
echo "still nothing functional" >> "$tmp/repo2/src/old.cpp"
git -C "$tmp/repo2" add src/old.cpp
git -C "$tmp/repo2" commit -q -m "A change with no ancestor to compare against

No functional change"

(
  cd "$tmp/repo2" || exit 127
  export PATH="$tmp/stub"
  ./tools/gate.sh
) > "$tmp/out.txt" 2>&1
status=$?
if [[ "$status" -eq 0 ]]; then
  fail "10: 'No functional change' with no ancestor signature exited 0"; show
fi
if [[ "$(failed_markers)" -ne 1 ]]; then
  fail "10: expected exactly one GATE-FAILED, got $(failed_markers)"; show
fi
if ! grep -q 'build-parent' "$tmp/out.txt"; then
  fail "10: the marker does not say to re-run with --build-parent"; show
fi
if grep -q 'GATE-FAILED: exited' "$tmp/out.txt"; then
  fail "10: the trap's generic marker won over the specific one"; show
fi

# --- DEC-220's result block, cases 11 to 17 (S233) -------------------------
#
# The evidence a block is checked against: a fastchess log, tracked, whose
# last result block carries the `Results of cand-<sha> vs ref-<sha>` line the
# two shas have to match and every number the block states (S362, F08). The
# shape is fastchess's own: a progress block mid-run, whose numbers are not the
# run's and must not be read as them, then the final block, the `completed -`
# line that names the verdict, and the match's end.
mkdir -p "$tmp/repo/adocs/data"
write_log()
{
  # write_log <path> <cand token> [shape]. The shapes bend the log above its
  # last result, which the gate must not read (S362's fast check):
  #   nocompleted     no `completed -` line at all
  #   earlycompleted  one, but above the last `Results of` line, none below
  #   othershas       the progress block names other shas than the final one
  local shape="${3:-}" early="$2" early_ref=5d6e7f8
  if [[ "$shape" == "othershas" ]]; then
    early=0f0f0f0
    early_ref=e0e0e0e
  fi
  {
    cat << LOG
Started game 1 of 30000 (cand-$early vs ref-$early_ref)
--------------------------------------------------
Results of cand-$early vs ref-$early_ref (8+0.08, 1t, 16MB, noob_3moves.epd):
Elo: 3.10 +/- 6.20, nElo: 4.02 +/- 8.03
LOS: 83.65 %, DrawRatio: 34.69 %, PairsRatio: 1.06
Games: 7000, Wins: 2180, Losses: 2118, Draws: 2702, Points: 3531.0 (50.44 %)
Ptnml(0-2): [300, 820, 1214, 830, 336], WL/DD Ratio: 0.81
LLR: 1.20 (40.8%) (-2.94, 2.94) [0.00, 5.00]
--------------------------------------------------
LOG
    [[ "$shape" != "earlycompleted" ]] || echo "SPRT ([0.00, 5.00]) completed - H1 was accepted"
    cat << LOG
Finished game 14510 (ref-5d6e7f8 vs cand-$2): 1/2-1/2 {Draw by 3-fold repetition}
--------------------------------------------------
Results of cand-$2 vs ref-5d6e7f8 (8+0.08, 1t, 16MB, noob_3moves.epd):
Elo: 5.75 +/- 4.37, nElo: 7.44 +/- 5.65
LOS: 99.50 %, DrawRatio: 34.76 %, PairsRatio: 1.07
Games: 14510, Wins: 4559, Losses: 4319, Draws: 5632, Points: 7375.0 (50.83 %)
Ptnml(0-2): [603, 1695, 2522, 1729, 706], WL/DD Ratio: 0.82
LLR: 2.97 (100.9%) (-2.94, 2.94) [0.00, 5.00]
--------------------------------------------------
LOG
    [[ "$shape" == "nocompleted" || "$shape" == "earlycompleted" ]] \
      || echo "SPRT ([0.00, 5.00]) completed - H1 was accepted"
    echo "Finished match"
    echo "Total Time: 06:49:00 (hours:minutes:seconds)"
  } > "$1"
}
write_log "$tmp/repo/adocs/data/S999_sprt.log" 1a2b3c4
git -C "$tmp/repo" add adocs/data/S999_sprt.log
git -C "$tmp/repo" commit -q -m "the run log a block points at"

# The six lines, as DEC-220 states them, built one at a time so a case can
# drop, bend or repeat exactly one of them.
line_SPRT="SPRT | cand 1a2b3c4 vs ref 5d6e7f8, 8+0.08, Hash=16, noob_3moves.epd, {0, 5} nElo"
line_Elo="Elo | 5.75 +/- 4.37, nElo 7.44 +/- 5.65"
line_LLR="LLR | 2.97 (-2.94, 2.94) -> H1"
line_Games="Games | N: 14510 W: 4559 L: 4319 D: 5632, Ptnml [603, 1695, 2522, 1729, 706]"
line_Wall="Wall | 6 h 49 m, 2129.6 games/h, forfeits 0"
line_Log="Log | adocs/data/S999_sprt.log"

# block [skip] [extra] -- the whole block, minus one line by name, plus one
# raw line. A verdict-closing commit touches no src/, so these carry no
# signature and the docs-only path is the one under test.
block()
{
  local skip="${1:-}"
  local extra="${2:-}"
  local name value
  echo "Record S999's verdict"
  echo ""
  for name in SPRT Elo LLR Games Wall Log; do
    [[ "$name" == "$skip" ]] && continue
    eval "value=\$line_$name"
    echo "$value"
  done
  [[ -n "$extra" ]] && echo "$extra"
  echo "Co-Authored-By: nobody <nobody@example.invalid>"
}

# 11. The whole block over its own log. The commit touches no src/, so the
#     `Bench:` half is not owed and the block check is the only thing between
#     it and GATE-DONE -- which also shows the check runs before the early
#     exit the no-src/ path takes.
commit "$(block)" docs/manual.md
status="$(run_gate)"
if [[ "$status" -ne 0 ]]; then
  fail "11: a whole block over its own log exited $status"; show
fi
if [[ "$(done_markers)" -ne 1 || "$(failed_markers)" -ne 0 ]]; then
  fail "11: expected exactly one GATE-DONE"; show
fi
if ! grep -q 'SPRT block checked: cand 1a2b3c4 vs ref 5d6e7f8' "$tmp/out.txt"; then
  fail "11: the gate does not say it checked the block"; show
fi

# 12. One line missing. Each of the six in turn, because a loop that checks
#     only the first would not notice a name misspelled in the script.
for missing in SPRT Elo LLR Games Wall Log; do
  # Dropping `SPRT |` drops the trigger with it, so that one is tested by
  # replacing the line rather than removing it.
  if [[ "$missing" == "SPRT" ]]; then
    git -C "$tmp/repo" commit -q --amend \
      -m "$(block SPRT "SPRT | cand 1a2b3c4 vs ref 5d6e7f8")"
  else
    git -C "$tmp/repo" commit -q --amend -m "$(block "$missing")"
  fi
  status="$(run_gate)"
  if [[ "$status" -eq 0 ]]; then
    fail "12/$missing: a block missing its '$missing |' line exited 0"; show
  fi
  if [[ "$(failed_markers)" -ne 1 ]]; then
    fail "12/$missing: expected exactly one GATE-FAILED"; show
  fi
  if ! grep -q "$missing |" "$tmp/out.txt"; then
    fail "12/$missing: the marker does not name the line"; show
  fi
done

# 13. One line bent out of shape: an LLR outcome that is not one of the three.
git -C "$tmp/repo" commit -q --amend -m "$(block LLR "LLR | 2.97 (-2.94, 2.94) -> YES")"
status="$(run_gate)"
if [[ "$status" -eq 0 ]]; then
  fail "13: a malformed LLR line exited 0"; show
fi
if [[ "$(failed_markers)" -ne 1 ]]; then
  fail "13: expected exactly one GATE-FAILED"; show
fi
if ! grep -q "shape" "$tmp/out.txt" || ! grep -q "LLR |" "$tmp/out.txt"; then
  fail "13: the marker does not say the LLR line is out of shape"; show
fi

# 14. One line twice. Two `Games |` lines and the block stops meaning one run.
git -C "$tmp/repo" commit -q --amend -m "$(block "" "$line_Games")"
status="$(run_gate)"
if [[ "$status" -eq 0 ]]; then
  fail "14: a repeated Games line exited 0"; show
fi
if [[ "$(failed_markers)" -ne 1 ]]; then
  fail "14: expected exactly one GATE-FAILED"; show
fi

# 15. The shas the block claims are not the shas the log recorded -- the case
#     DEC-220 names, and the one a copy-pasted block from the previous verdict
#     lands in.
line_SPRT="SPRT | cand deadbee vs ref 5d6e7f8, 8+0.08, Hash=16, noob_3moves.epd, {0, 5} nElo"
git -C "$tmp/repo" commit -q --amend -m "$(block)"
status="$(run_gate)"
if [[ "$status" -eq 0 ]]; then
  fail "15: a block whose shas are not the log's exited 0"; show
fi
if [[ "$(failed_markers)" -ne 1 ]]; then
  fail "15: expected exactly one GATE-FAILED"; show
fi
if ! grep -q 'deadbee' "$tmp/out.txt" || ! grep -q '1a2b3c4' "$tmp/out.txt"; then
  fail "15: the marker does not name both the claimed and the recorded sha"; show
fi
line_SPRT="SPRT | cand 1a2b3c4 vs ref 5d6e7f8, 8+0.08, Hash=16, noob_3moves.epd, {0, 5} nElo"

# 16. The log the block names is untracked, then absent. Untracked first: the
#     file is there and the run happened, and the evidence still is not in the
#     repository, which is the whole point of naming it.
cp "$tmp/repo/adocs/data/S999_sprt.log" "$tmp/repo/adocs/data/S998_sprt.log"
line_Log="Log | adocs/data/S998_sprt.log"
git -C "$tmp/repo" commit -q --amend -m "$(block)"
status="$(run_gate)"
if [[ "$status" -eq 0 ]]; then
  fail "16: an untracked log exited 0"; show
fi
if [[ "$(failed_markers)" -ne 1 ]] || ! grep -q 'not tracked' "$tmp/out.txt"; then
  fail "16: expected one GATE-FAILED saying the log is not tracked"; show
fi
rm -f "$tmp/repo/adocs/data/S998_sprt.log"
status="$(run_gate)"
if [[ "$status" -eq 0 ]]; then
  fail "16: an absent log exited 0"; show
fi
if [[ "$(failed_markers)" -ne 1 ]] || ! grep -q 'S998_sprt.log' "$tmp/out.txt"; then
  fail "16: expected one GATE-FAILED naming the missing log"; show
fi
line_Log="Log | adocs/data/S999_sprt.log"

# 17. The same commit with the block removed: a message with no `SPRT |` line
#     takes exactly the path it took before S233, and the gate says nothing
#     about blocks. This is the unaffected-path case in the suite; the
#     twenty-message replay in the step file is the wider proof.
git -C "$tmp/repo" commit -q --amend -m "Record S999's verdict

Co-Authored-By: nobody <nobody@example.invalid>"
status="$(run_gate)"
if [[ "$status" -ne 0 ]]; then
  fail "17: a message with no SPRT line exited $status"; show
fi
if [[ "$(done_markers)" -ne 1 || "$(failed_markers)" -ne 0 ]]; then
  fail "17: expected exactly one GATE-DONE"; show
fi
if grep -q 'SPRT block' "$tmp/out.txt"; then
  fail "17: the gate checked a block that is not there"; show
fi

# 18. A commit adding a file over 20 MB is refused by name and size before
#     the suite runs (DEC-235, S241). 21000000 bytes is over 20 MiB.
head -c 21000000 /dev/zero > "$tmp/repo/docs/big_report.txt"
commit "a documentation change carrying a 21 MB report" docs/big_report.txt
status="$(run_gate)"
if [[ "$status" -eq 0 ]]; then
  fail "18: a 21 MB file exited 0"; show
fi
if [[ "$(failed_markers)" -ne 1 || "$(done_markers)" -ne 0 ]]; then
  fail "18: expected exactly one GATE-FAILED and no GATE-DONE"; show
fi
if ! grep -q 'docs/big_report.txt' "$tmp/out.txt" || ! grep -q '2100' "$tmp/out.txt"; then
  fail "18: the marker does not name the file and its size"; show
fi

# 19. The same commit with the file under the line passes: the line is on the
#     blob's size, not on the path.
head -c 19000000 /dev/zero > "$tmp/repo/docs/big_report.txt"
git -C "$tmp/repo" add docs/big_report.txt
git -C "$tmp/repo" commit -q --amend --no-edit
status="$(run_gate)"
if [[ "$status" -ne 0 ]]; then
  fail "19: a 19 MB file exited $status"; show
fi
if [[ "$(done_markers)" -ne 1 ]]; then
  fail "19: expected exactly one GATE-DONE"; show
fi

# 20. Message mode reads the staged tree: the 21 MB file staged and not yet
#     committed is refused the same way. Unstaged and removed afterwards so
#     the static case below sees the tree it expects.
head -c 21000000 /dev/zero > "$tmp/repo/docs/staged_report.txt"
git -C "$tmp/repo" add docs/staged_report.txt
printf 'a documentation change, staged\n' > "$tmp/message.txt"
status="$(run_gate --message "$tmp/message.txt")"
git -C "$tmp/repo" rm -q --cached docs/staged_report.txt
rm -f "$tmp/repo/docs/staged_report.txt"
if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 ]]; then
  fail "20: a staged 21 MB file was not refused"; show
fi
if ! grep -q 'docs/staged_report.txt' "$tmp/out.txt"; then
  fail "20: the marker does not name the staged file"; show
fi

# --- A working-tree candidate, cases 21 to 24 (S256) -----------------------
#
# fastchess.sh names a candidate played from a dirty tree `cand-<HEAD>+<hex>`,
# the hex the start of the blob id of the diff it saved. The block carries the
# same token, and the gate accepts it only when the tree under test holds a
# file under adocs/data/ with that blob id -- the diff is the half of the
# candidate HEAD does not say. S055's log could carry no sha at all.
printf 'diff --git a/src/x.cpp b/src/x.cpp\n--- a/src/x.cpp\n+++ b/src/x.cpp\n' \
  > "$tmp/repo/adocs/data/S997_candidate.diff"
wt_blob="$(git -C "$tmp/repo" hash-object --no-filters adocs/data/S997_candidate.diff)"
wt_hex="${wt_blob:0:12}"
write_log "$tmp/repo/adocs/data/S997_sprt.log" "1a2b3c4+$wt_hex"
git -C "$tmp/repo" add adocs/data/S997_sprt.log adocs/data/S997_candidate.diff
git -C "$tmp/repo" commit -q -m "a working-tree run's log and its diff"
line_SPRT="SPRT | cand 1a2b3c4+$wt_hex vs ref 5d6e7f8, 8+0.08, Hash=16, noob_3moves.epd, {0, 5} nElo"
line_Log="Log | adocs/data/S997_sprt.log"

# 21. The whole block, the token in it, over its log and a tracked diff whose
#     blob id the token names                              -> GATE-DONE
commit "$(block)" docs/manual.md
status="$(run_gate)"
if [[ "$status" -ne 0 || "$(done_markers)" -ne 1 ]]; then
  fail "21: a working-tree block over its log and its diff exited $status"; show
fi
if ! grep -q "SPRT block checked: cand 1a2b3c4+$wt_hex vs ref 5d6e7f8" "$tmp/out.txt" \
   || ! grep -q 'adocs/data/S997_candidate.diff' "$tmp/out.txt"; then
  fail "21: the gate does not say it checked the block and which diff it found"; show
fi

# 22. The same block with the diff gone from the tree: the token names a
#     candidate nothing in the repository can rebuild      -> GATE-FAILED
git -C "$tmp/repo" rm -q adocs/data/S997_candidate.diff
git -C "$tmp/repo" commit -q --amend --no-edit
status="$(run_gate)"
if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 ]]; then
  fail "22: a token whose diff is not in the tree was not refused"; show
fi
if ! grep -q "$wt_hex" "$tmp/out.txt"; then
  fail "22: the marker does not name the diff's blob id"; show
fi

# 23. Message mode reads the staged tree: the diff staged, not committed, is
#     found, and the block passes before the commit exists.
printf 'diff --git a/src/x.cpp b/src/x.cpp\n--- a/src/x.cpp\n+++ b/src/x.cpp\n' \
  > "$tmp/repo/adocs/data/S997_candidate.diff"
git -C "$tmp/repo" add adocs/data/S997_candidate.diff
block > "$tmp/message.txt"
status="$(run_gate --message "$tmp/message.txt")"
if [[ "$status" -ne 0 || "$(done_markers)" -ne 1 ]]; then
  fail "23: a staged diff was not found in --message mode (exit $status)"; show
fi
git -C "$tmp/repo" commit -q -m "the diff back in the tree"

# 24. The `+` is a literal, not a regex quantifier. A log recording
#     `cand-1a2b3c44<hex>` is another candidate, and an unescaped `+` in the
#     pattern would read `1a2b3c4+` as "one or more 4s" and pass it.
sed -i.bak "s/cand-1a2b3c4+$wt_hex/cand-1a2b3c44$wt_hex/" "$tmp/repo/adocs/data/S997_sprt.log"
rm -f "$tmp/repo/adocs/data/S997_sprt.log.bak"
git -C "$tmp/repo" add adocs/data/S997_sprt.log
git -C "$tmp/repo" commit -q -m "$(block)"
status="$(run_gate)"
if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 ]]; then
  fail "24: a log naming cand-1a2b3c44<hex> passed a block naming cand 1a2b3c4+<hex>"; show
fi
line_SPRT="SPRT | cand 1a2b3c4 vs ref 5d6e7f8, 8+0.08, Hash=16, noob_3moves.epd, {0, 5} nElo"
line_Log="Log | adocs/data/S999_sprt.log"

# --- The suite itself, cases 25 to 28 (S362, F03) ---------------------------
#
# What the gate called, one token per line of calls.log: `build:<dir>` for
# `cmake --build <dir>`, `test:<dir>` for `ctest --test-dir <dir>` -- with
# `,no-label` when it lacks `-L fast` and `,no-tests-pass` when it lacks
# `--no-tests=error` -- `format` for `clang-format.sh --check`, `bench` for the
# signature being read, and the raw line for anything else.
called()
{
  local line dir out=""
  while IFS= read -r line; do
    case "$line " in
      "cmake --build build "*) out="$out build:build" ;;
      "cmake --build build-tune "*) out="$out build:build-tune" ;;
      "ctest "*)
        dir="?"
        case "$line " in
          *" --test-dir build "*) dir=build ;;
          *" --test-dir build-tune "*) dir=build-tune ;;
        esac
        case "$line " in *" -L fast "*) ;; *) dir="$dir,no-label" ;; esac
        case "$line " in *" --no-tests=error "*) ;; *) dir="$dir,no-tests-pass" ;; esac
        out="$out test:$dir"
        ;;
      "clang-format.sh --check "*) out="$out format" ;;
      "chesso bench "*) out="$out bench" ;;
      *) out="$out [$line]" ;;
    esac
  done < "$calls"
  echo "${out# }"
}
whole_chain="build:build test:build build:build-tune test:build-tune format bench"

# 25. The TESTS rule's chain, whole and in order, then the signature: both
#     directories built, both tested under the fast label with
#     `--no-tests=error`, the format check, and only then the binary's bench.
#     This is also the precondition of every red case after it: the same
#     commit, with every stub green, goes green.
commit "a functional change the suite cases start from

Bench: 12345
Co-Authored-By: nobody <nobody@example.invalid>" src/h.cpp
status="$(run_gate)"
if [[ "$status" -ne 0 || "$(done_markers)" -ne 1 ]]; then
  fail "25: the green commit the suite cases start from exited $status"; show
fi
if [[ "$(called)" != "$whole_chain" ]]; then
  fail "25: the gate called [$(called)], not [$whole_chain]"; show
fi

# 26. Each command of the chain red in turn. The gate stops on it, ends with
#     its one marker for the suite, and never reads the signature. Without
#     the `|| fail` a red `&&` list does not stop the script under `set -e`,
#     and with the command deleted the gate goes green; both are red here
#     (G01 and G02 in adocs/data/S362_script_mutants.py).
for red in cmake_build ctest_build cmake_build-tune ctest_build-tune clang_format; do
  : > "$tmp/red/$red"
  status="$(run_gate)"
  rm -f "$tmp/red/$red"
  case "$red" in
    cmake_*) token="build:${red#cmake_}" ;;
    ctest_*) token="test:${red#ctest_}" ;;
    *) token="format" ;;
  esac
  if [[ "$status" -eq 0 ]]; then
    fail "26/$red: a red $token exited 0"; show
  fi
  if [[ "$(failed_markers)" -ne 1 || "$(done_markers)" -ne 0 ]] \
     || ! tail -n 1 "$tmp/out.txt" | grep -q '^GATE-FAILED: TESTS rule command failed'; then
    fail "26/$red: expected one GATE-FAILED for the suite as the last line"; show
  fi
  case " $(called) " in
    *" $token "*) ;;
    *) fail "26/$red: the gate never called $token, so its red did not stop it: [$(called)]" ;;
  esac
  case " $(called) " in
    *" bench "*) fail "26/$red: the signature was read after a red $token: [$(called)]" ;;
  esac
done

# 27. A fast label that selects nothing, in each directory in turn. ctest
#     prints "No tests were found!!!" and exits 0 unless told otherwise, so the
#     precondition is that the stub does exactly that without the flag, and
#     the gate is red only because it passes `--no-tests=error` (F10).
for dir in build build-tune; do
  : > "$tmp/red/empty_$dir"
  if ! PATH="$tmp/stub" ctest --test-dir "$dir" -L fast > /dev/null; then
    fail "27/$dir precondition: an empty label without --no-tests=error is already red"
  fi
  status="$(run_gate)"
  rm -f "$tmp/red/empty_$dir"
  if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 ]]; then
    fail "27/$dir: a fast label that selects nothing went green, exit $status"; show
  fi
  case " $(called) " in
    *" bench "*) fail "27/$dir: the signature was read over an empty label: [$(called)]" ;;
  esac
done

# 28. What the two directories are, read before the suite (F10): `build`
#     Release with CHESSO_TUNE off, `build-tune` Release with it on, both
#     configured from this repository. Each bent cache is refused by directory
#     with nothing called, and put back; case 25 is the precondition. The rows
#     are `<dir> <build type> <CHESSO_TUNE> <source> <expected>`, `-` for an
#     empty CHESSO_TUNE (S362's fast check: an unreadable value read as on
#     passed), and <source> one of: here, this repository's own path; link, the
#     same reached through a symlink, which is this checkout and goes green;
#     other, another checkout's (repo2's), whose tree the suite would build and
#     bench instead of this one; gone, a path that no longer exists. CMake reads
#     `1` as on, so that row is the tune build it is and goes green.
ln -s "$tmp/repo" "$tmp/repo_link"
for row in "build Debug OFF here red" "build RelWithDebInfo OFF here red" \
           "build Release ON here red" "build-tune Release OFF here red" \
           "build-tune Debug ON here red" "build-tune missing - here red" \
           "build-tune Release - here red" "build-tune Release IGNORE here red" \
           "build Release OFF other red" "build-tune Release ON gone red" \
           "build-tune Release 1 here green" "build Release OFF link green"; do
  read -r dir type tune source expected <<< "$row"
  case "$source" in
    here) home="$tmp/repo" ;;
    link) home="$tmp/repo_link" ;;
    other) home="$tmp/repo2" ;;
    gone) home="$tmp/no_such_checkout" ;;
  esac
  if [[ "$type" == "missing" ]]; then
    rm -f "$tmp/repo/$dir/CMakeCache.txt"
  else
    set_cache "$tmp/repo" "$dir" "$type" "$tune" "$home"
  fi
  status="$(run_gate)"
  set_cache "$tmp/repo" build Release OFF
  set_cache "$tmp/repo" build-tune Release ON
  if [[ "$expected" == "green" ]]; then
    if [[ "$status" -ne 0 || "$(called)" != "$whole_chain" ]]; then
      fail "28/$row: a cache that is this checkout's $dir/ did not go green through the whole chain, exit $status: [$(called)]"; show
    fi
    continue
  fi
  if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 ]]; then
    fail "28/$row: a $dir/ cache reading [$type $tune $source] was not refused, exit $status"; show
  fi
  if ! grep -q "GATE-FAILED: $dir/ " "$tmp/out.txt"; then
    fail "28/$row: the marker does not name $dir/"; show
  fi
  if [[ "$type" != "missing" && "$type" != "Release" ]] && ! grep -q "$type" "$tmp/out.txt"; then
    fail "28/$row: the marker does not name the build type $type"; show
  fi
  if [[ "$source" != "here" ]] && ! grep -qF "$home" "$tmp/out.txt"; then
    fail "28/$row: the marker does not name the source directory $home"; show
  fi
  if [[ -n "$(called)" ]]; then
    fail "28/$row: the gate called [$(called)] before refusing the cache"; show
  fi
done
rm -f "$tmp/repo_link"

# --- A file that enters by rename, case 29 (S362, F07) ---------------------
#
# 29. A tracked file under the line, renamed and grown past it. Its own
#     repository, because the file is 21 MB. Until S362 message mode read the
#     staged tree with rename detection on, saw an R and its filter dropped it,
#     while the same commit read by ref was an A and refused: both must
#     refuse. The precondition is that a plain `git diff --cached`, which the
#     gate read, does see a rename here.
mkdir -p "$tmp/repo3/tools" "$tmp/repo3/build/src" "$tmp/repo3/adocs/data"
cp "$gate_script" "$tmp/repo3/tools/gate.sh"
chmod +x "$tmp/repo3/tools/gate.sh"
cp "$tmp/repo/clang-format.sh" "$tmp/repo3/clang-format.sh"
cp "$tmp/repo/build/src/chesso" "$tmp/repo3/build/src/chesso"
set_cache "$tmp/repo3" build Release OFF
set_cache "$tmp/repo3" build-tune Release ON
git -C "$tmp/repo3" init -q
git -C "$tmp/repo3" config user.email smoke@example.invalid
git -C "$tmp/repo3" config user.name smoke
head -c 15000000 /dev/zero | tr '\0' 'x' > "$tmp/repo3/adocs/data/report.txt"
git -C "$tmp/repo3" add adocs/data/report.txt
git -C "$tmp/repo3" commit -q -m "a report under the line"
git -C "$tmp/repo3" mv adocs/data/report.txt adocs/data/report_v2.txt
head -c 6500000 /dev/zero | tr '\0' 'x' >> "$tmp/repo3/adocs/data/report_v2.txt"
git -C "$tmp/repo3" add adocs/data/report_v2.txt
printf 'Rename and extend the report\n' > "$tmp/message.txt"
renamed="$(git -C "$tmp/repo3" -c diff.renames=true diff --cached --raw)"
if [[ "$renamed" != *$'\tadocs/data/report.txt\tadocs/data/report_v2.txt'* ]] \
   || (($(wc -c < "$tmp/repo3/adocs/data/report_v2.txt") <= 20 * 1024 * 1024)); then
  fail "29 precondition: the fixture is not a rename past the line: [$renamed]"
fi
status="$(run_gate_in "$tmp/repo3" --message "$tmp/message.txt")"
if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 ]] \
   || ! grep -q 'adocs/data/report_v2.txt.* 21500000 bytes' "$tmp/out.txt"; then
  fail "29: a file grown past the line under a new name passed --message, exit $status"; show
fi
if [[ -n "$(called)" ]]; then
  fail "29: the suite ran before the size refusal: [$(called)]"
fi
git -C "$tmp/repo3" commit -q -F "$tmp/message.txt"
status="$(run_gate_in "$tmp/repo3")"
if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 ]] \
   || ! grep -q 'adocs/data/report_v2.txt.* 21500000 bytes' "$tmp/out.txt"; then
  fail "29: the committed rename past the line was not refused by ref, exit $status"; show
fi
rm -rf "$tmp/repo3"

# --- Every number of the block against its log, cases 30 to 33 (S362, F08) --
#
# 30. Precondition: the whole block over S999's log, whose last result is the
#     block's word for word, and whose earlier progress block is not.
commit "$(block)" docs/manual.md
status="$(run_gate)"
if [[ "$status" -ne 0 || "$(done_markers)" -ne 1 ]]; then
  fail "30: a block that says what its log's last result says exited $status"; show
fi

# 31. One number, or the verdict, turned in each field the gate compares. Each
#     is refused, names the field and quotes the block's value. `field|line`,
#     the line one of the six with one thing changed. The bounds pair of the
#     `SPRT |` line is held to the `[e0, e1]` of the log's last `LLR:` line
#     since S362's fast check: tools/ledger.py classes a row fast or slow by it.
line_Elo_ok="$line_Elo" line_LLR_ok="$line_LLR" line_Games_ok="$line_Games"
line_SPRT_ok="$line_SPRT"
for turned in \
  "elo0|SPRT | cand 1a2b3c4 vs ref 5d6e7f8, 8+0.08, Hash=16, noob_3moves.epd, {-5, 5} nElo" \
  "elo1|SPRT | cand 1a2b3c4 vs ref 5d6e7f8, 8+0.08, Hash=16, noob_3moves.epd, {0, 10} nElo" \
  "Elo|Elo | -5.75 +/- 4.37, nElo 7.44 +/- 5.65" \
  "Elo error|Elo | 5.75 +/- 4.73, nElo 7.44 +/- 5.65" \
  "nElo|Elo | 5.75 +/- 4.37, nElo 7.45 +/- 5.65" \
  "nElo error|Elo | 5.75 +/- 4.37, nElo 7.44 +/- 5.56" \
  "LLR|LLR | -2.97 (-2.94, 2.94) -> H1" \
  "LLR lower bound|LLR | 2.97 (-2.25, 2.94) -> H1" \
  "LLR upper bound|LLR | 2.97 (-2.94, 2.25) -> H1" \
  "verdict|LLR | 2.97 (-2.94, 2.94) -> H0" \
  "verdict|LLR | 2.97 (-2.94, 2.94) -> none" \
  "N|Games | N: 14511 W: 4559 L: 4319 D: 5632, Ptnml [603, 1695, 2522, 1729, 706]" \
  "W|Games | N: 14510 W: 4319 L: 4319 D: 5632, Ptnml [603, 1695, 2522, 1729, 706]" \
  "L|Games | N: 14510 W: 4559 L: 4559 D: 5632, Ptnml [603, 1695, 2522, 1729, 706]" \
  "D|Games | N: 14510 W: 4559 L: 4319 D: 5623, Ptnml [603, 1695, 2522, 1729, 706]" \
  "pentanomial|Games | N: 14510 W: 4559 L: 4319 D: 5632, Ptnml [706, 1695, 2522, 1729, 603]"; do
  field="${turned%%|*}"
  bent="${turned#*|}"
  name="${bent%% |*}"
  eval "line_$name=\$bent"
  git -C "$tmp/repo" commit -q --amend -m "$(block)"
  status="$(run_gate)"
  line_Elo="$line_Elo_ok" line_LLR="$line_LLR_ok" line_Games="$line_Games_ok"
  line_SPRT="$line_SPRT_ok"
  if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 ]]; then
    fail "31/$field: a block whose $field is not its log's passed: [$bent]"; show
    continue
  fi
  if ! grep -qF "the block's $field is [" "$tmp/out.txt"; then
    fail "31/$field: the marker does not name the $field"; show
  fi
done

# 32. The progress block's numbers, which are in the log, are not the run's:
#     a block copied from mid-run is refused. And the same numbers spelt
#     otherwise -- a leading `+`, a trailing zero -- are the log's and pass.
line_Elo="Elo | 3.10 +/- 6.20, nElo 4.02 +/- 8.03"
line_LLR="LLR | 1.20 (-2.94, 2.94) -> none"
line_Games="Games | N: 7000 W: 2180 L: 2118 D: 2702, Ptnml [300, 820, 1214, 830, 336]"
git -C "$tmp/repo" commit -q --amend -m "$(block)"
status="$(run_gate)"
if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 ]]; then
  fail "32: a block copied from the log's progress block passed"; show
fi
line_Elo="Elo | +5.75 +/- 4.370, nElo +7.44 +/- 5.65"
line_LLR="LLR | +2.97 (-2.94, 2.940) -> H1"
line_Games="$line_Games_ok"
git -C "$tmp/repo" commit -q --amend -m "$(block)"
status="$(run_gate)"
if [[ "$status" -ne 0 || "$(done_markers)" -ne 1 ]]; then
  fail "32: the log's numbers spelt with a + and a trailing zero were refused"; show
fi
line_Elo="$line_Elo_ok" line_LLR="$line_LLR_ok"

# 33. A log with no `completed -` line: the run stopped short of a bound, and
#     its verdict is `none`. `none` passes over it and H1 is refused.
write_log "$tmp/repo/adocs/data/S996_sprt.log" 1a2b3c4 nocompleted
git -C "$tmp/repo" add adocs/data/S996_sprt.log
git -C "$tmp/repo" commit -q -m "a run log with no verdict"
line_Log="Log | adocs/data/S996_sprt.log"
line_LLR="LLR | 2.97 (-2.94, 2.94) -> none"
commit "$(block)" docs/manual.md
status="$(run_gate)"
if [[ "$status" -ne 0 || "$(done_markers)" -ne 1 ]]; then
  fail "33: a 'none' block over a log with no completed line exited $status"; show
fi
line_LLR="$line_LLR_ok"
git -C "$tmp/repo" commit -q --amend -m "$(block)"
status="$(run_gate)"
if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 ]] \
   || ! grep -qF "the block's verdict is [H1]" "$tmp/out.txt"; then
  fail "33: an H1 block over a log with no completed line passed"; show
fi
line_Log="Log | adocs/data/S999_sprt.log"

# --- What lies above the last result, cases 34 and 35 (S362's fast check) ---
#
# 34. A `completed -` line above the last `Results of` line and none below it:
#     the verdict is the last result's, so `none` passes and H1 is refused. A
#     gate that searched the whole log for the verdict passed H1.
write_log "$tmp/repo/adocs/data/S994_sprt.log" 1a2b3c4 earlycompleted
git -C "$tmp/repo" add adocs/data/S994_sprt.log
git -C "$tmp/repo" commit -q -m "a run log whose only verdict line is above its last result"
line_Log="Log | adocs/data/S994_sprt.log"
line_LLR="LLR | 2.97 (-2.94, 2.94) -> none"
commit "$(block)" docs/manual.md
status="$(run_gate)"
if [[ "$status" -ne 0 || "$(done_markers)" -ne 1 ]]; then
  fail "34: a 'none' block over a log whose verdict line is above its last result exited $status"; show
fi
line_LLR="$line_LLR_ok"
git -C "$tmp/repo" commit -q --amend -m "$(block)"
status="$(run_gate)"
if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 ]] \
   || ! grep -qF "the block's verdict is [H1]" "$tmp/out.txt"; then
  fail "34: an H1 block passed on a verdict line above the log's last result"; show
fi

# 35. A progress block naming other shas than the final one. The block is
#     held to the last `Results of` line, so the final shas pass -- the
#     precondition -- and a block naming the progress block's shas over the
#     final block's numbers is refused, naming both pairs. A gate that looked
#     for the shas anywhere in the log passed it.
write_log "$tmp/repo/adocs/data/S993_sprt.log" 1a2b3c4 othershas
git -C "$tmp/repo" add adocs/data/S993_sprt.log
git -C "$tmp/repo" commit -q -m "a run log whose progress block names other shas"
line_Log="Log | adocs/data/S993_sprt.log"
commit "$(block)" docs/manual.md
status="$(run_gate)"
if [[ "$status" -ne 0 || "$(done_markers)" -ne 1 ]]; then
  fail "35: a block naming the final result's shas exited $status"; show
fi
line_SPRT="SPRT | cand 0f0f0f0 vs ref e0e0e0e, 8+0.08, Hash=16, noob_3moves.epd, {0, 5} nElo"
git -C "$tmp/repo" commit -q --amend -m "$(block)"
status="$(run_gate)"
if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 ]] \
   || ! grep -q '0f0f0f0' "$tmp/out.txt" || ! grep -q 'cand-1a2b3c4 vs ref-5d6e7f8' "$tmp/out.txt"; then
  fail "35: a block naming the progress block's shas was not refused naming both pairs"; show
fi
line_SPRT="$line_SPRT_ok"
line_Log="Log | adocs/data/S999_sprt.log"

# --- Entries the size loop must not trip on, cases 36 and 37 (S362) --------
#
# A scratch repository of its own, as for case 29.
mkdir -p "$tmp/repo4/tools" "$tmp/repo4/build/src" "$tmp/repo4/docs" "$tmp/repo4/tests/doctest"
cp "$gate_script" "$tmp/repo4/tools/gate.sh"
chmod +x "$tmp/repo4/tools/gate.sh"
cp "$tmp/repo/clang-format.sh" "$tmp/repo4/clang-format.sh"
cp "$tmp/repo/build/src/chesso" "$tmp/repo4/build/src/chesso"
set_cache "$tmp/repo4" build Release OFF
set_cache "$tmp/repo4" build-tune Release ON
git -C "$tmp/repo4" init -q
git -C "$tmp/repo4" config user.email smoke@example.invalid
git -C "$tmp/repo4" config user.name smoke
echo "notes" > "$tmp/repo4/docs/notes.md"
git -C "$tmp/repo4" add docs/notes.md
git -C "$tmp/repo4" commit -q -m "base"

# 36. A submodule pointer -- tests/doctest is one -- is a gitlink, mode
#     160000, whose id names a commit of another repository: `git cat-file -s`
#     on it fails, and until S362 the gate died `GATE-FAILED: exited 128`, so a
#     doctest bump could not pass. Staged in --message mode, then committed and
#     read by ref -> GATE-DONE each. The empty directory is an unpopulated
#     submodule, which `git diff` reads as no change.
git -C "$tmp/repo4" update-index --add \
  --cacheinfo 160000,0123456789abcdef0123456789abcdef01234567,tests/doctest
printf 'Bump tests/doctest\n' > "$tmp/message.txt"
status="$(run_gate_in "$tmp/repo4" --message "$tmp/message.txt")"
if [[ "$status" -ne 0 || "$(done_markers)" -ne 1 ]]; then
  fail "36: a staged submodule pointer did not pass --message, exit $status"; show
fi
git -C "$tmp/repo4" commit -q -F "$tmp/message.txt"
status="$(run_gate_in "$tmp/repo4")"
if [[ "$status" -ne 0 || "$(done_markers)" -ne 1 ]]; then
  fail "36: a committed submodule pointer did not pass by ref, exit $status"; show
fi

# 37. A type change, status T, is the other entry `--diff-filter=AM` dropped:
#     a tracked symlink replaced by a 21 MB file adds a blob as surely as an A
#     does. Refused in --message mode and by ref, naming the file.
ln -s notes.md "$tmp/repo4/docs/report"
git -C "$tmp/repo4" add docs/report
git -C "$tmp/repo4" commit -q -m "a link"
rm -f "$tmp/repo4/docs/report"
head -c 21000000 /dev/zero > "$tmp/repo4/docs/report"
git -C "$tmp/repo4" add docs/report
printf 'Replace the link with the report\n' > "$tmp/message.txt"
if ! git -C "$tmp/repo4" diff --cached --raw --no-renames | grep -q $' T\tdocs/report$'; then
  fail "37 precondition: the fixture is not a type change"
fi
status="$(run_gate_in "$tmp/repo4" --message "$tmp/message.txt")"
if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 ]] \
   || ! grep -q 'docs/report.* 21000000 bytes' "$tmp/out.txt"; then
  fail "37: a link turned into a 21 MB file passed --message, exit $status"; show
fi
git -C "$tmp/repo4" commit -q -F "$tmp/message.txt"
status="$(run_gate_in "$tmp/repo4")"
if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 ]] \
   || ! grep -q 'docs/report.* 21000000 bytes' "$tmp/out.txt"; then
  fail "37: a link turned into a 21 MB file passed by ref, exit $status"; show
fi
rm -rf "$tmp/repo4"

# --- The tree a ref is judged on, and the parent it is judged against, cases
# 38 to 41 (S350, 2026-12-01_adversarial-F04) -------------------------------
#
# A scratch repository of its own, whose binary benches the number held in the
# tracked file src/total: a build of the working tree benches what the working
# tree holds, and each commit's own tree benches what that commit holds -- the
# distinction the canned binary of every case above cannot make. P claims
# `Bench: 12345` and holds 11111; Q, at HEAD, claims and holds 12345.
mkdir -p "$tmp/repo5/tools" "$tmp/repo5/src" "$tmp/repo5/build/src" \
         "$tmp/repo5/adocs/data" "$tmp/repo5/docs"
cp "$gate_script" "$tmp/repo5/tools/gate.sh"
chmod +x "$tmp/repo5/tools/gate.sh"
cp "$tmp/repo/clang-format.sh" "$tmp/repo5/clang-format.sh"
printf '#!/bin/sh\ncat > /dev/null\necho "chesso bench" >> "%s"\necho "bestmove e2e4"\necho "$(cat "%s/src/total") nodes 999 nps"\n' \
  "$calls" "$tmp/repo5" > "$tmp/repo5/build/src/chesso"
chmod +x "$tmp/repo5/build/src/chesso"
set_cache "$tmp/repo5" build Release OFF
set_cache "$tmp/repo5" build-tune Release ON
r5()
{
  git -C "$tmp/repo5" "$@"
}
r5 init -q
r5 config user.email smoke@example.invalid
r5 config user.name smoke
echo 11111 > "$tmp/repo5/src/total"
echo a > "$tmp/repo5/src/a.cpp"
r5 add src
r5 commit -q -m "root

Bench: 11111"
echo b > "$tmp/repo5/src/b.cpp"
r5 add src
r5 commit -q -m "P, a src change whose message claims a bench its own tree does not give

Bench: 12345"
p5="$(r5 rev-parse --short HEAD)"
echo 12345 > "$tmp/repo5/src/total"
r5 add src
r5 commit -q -m "Q, the change that benches 12345

Bench: 12345"
q5="$(r5 rev-parse --short HEAD)"
q5_full="$(r5 rev-parse HEAD)"
branch5="$(r5 symbolic-ref --short HEAD)"

# 38. A ref other than HEAD. The precondition: HEAD, and Q by its own sha, over
#     a clean checkout of Q go green through the whole chain. P judged with the
#     checkout at Q benched Q's tree against P's message and passed until S350;
#     it is refused naming P, with nothing called. Judged from a checkout of P
#     it is red for P's own reason, its tree benching 11111.
for ref5 in HEAD "$q5"; do
  status="$(run_gate_in "$tmp/repo5" "$ref5")"
  if [[ "$status" -ne 0 || "$(called)" != "$whole_chain" ]] || ! grep -q 'GATE-DONE 12345$' "$tmp/out.txt"; then
    fail "38: a clean checkout of Q judged as $ref5 did not go green through the whole chain, exit $status: [$(called)]"; show
  fi
done
status="$(run_gate_in "$tmp/repo5" "$p5")"
if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 ]] \
   || ! grep -q "^GATE-FAILED: this checkout is not $p5's tree" "$tmp/out.txt"; then
  fail "38: P judged from a checkout of Q was not refused for the tree, exit $status"; show
fi
if [[ -n "$(called)" ]]; then
  fail "38: the gate called [$(called)] before refusing a checkout that is not P's"
fi
r5 checkout -q --detach "$p5"
status="$(run_gate_in "$tmp/repo5" "$p5")"
if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 ]] \
   || ! grep -q 'message says Bench: 12345, the binary benches 11111' "$tmp/out.txt"; then
  fail "38: P judged from its own checkout was not red for its own bench, exit $status"; show
fi

# 39. HEAD with something uncommitted. HEAD is P, which claims 12345 and holds
#     11111: src/total edited to 12345 and not committed passed until S350, the
#     edited tree benched against HEAD's message. Unstaged, then staged: each
#     refused for the tree, nothing called. Back at Q, an untracked
#     src/extra.cpp, which src/CMakeLists.txt's glob compiles into the binary,
#     is refused by name, nothing called; an untracked file outside src/ is not
#     asked about, as message mode does not ask -- the precondition that the
#     refusal is the glob's and not any untracked file's.
echo 12345 > "$tmp/repo5/src/total"
for how in unstaged staged; do
  if [[ "$how" == "staged" ]]; then
    r5 add src/total
  fi
  status="$(run_gate_in "$tmp/repo5")"
  if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 ]] \
     || ! grep -q "^GATE-FAILED: this checkout is not HEAD's tree" "$tmp/out.txt" || [[ -n "$(called)" ]]; then
    fail "39/$how: HEAD over an uncommitted edit of src/ was not refused for the tree before the suite, exit $status: [$(called)]"; show
  fi
done
r5 reset -q --hard
r5 checkout -q "$branch5"
echo x > "$tmp/repo5/src/extra.cpp"
status="$(run_gate_in "$tmp/repo5")"
if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 ]] \
   || ! grep -q '^GATE-FAILED: untracked under src/.*\[src/extra.cpp\]' "$tmp/out.txt" || [[ -n "$(called)" ]]; then
  fail "39/untracked: an untracked src/extra.cpp was not refused by name before the suite, exit $status: [$(called)]"; show
fi
rm -f "$tmp/repo5/src/extra.cpp"
echo x > "$tmp/repo5/docs/scratch.md"
status="$(run_gate_in "$tmp/repo5")"
if [[ "$status" -ne 0 || "$(called)" != "$whole_chain" ]]; then
  fail "39/elsewhere: an untracked file outside src/ was refused, exit $status: [$(called)]"; show
fi
rm -f "$tmp/repo5/docs/scratch.md"

# 40. --build-parent over a cached .ref-builds/<parent>. S moves src/total to
#     13579 and claims `No functional change`, and its parent Q benches 12345,
#     so the claim is false. The planted binary answers `uci` with a row's
#     `id name` (`-`: no such line at all) and benches the row's total. Until
#     S350 it was played whatever it was, and a cache benching 13579 passed S's
#     claim. The first two rows are the precondition: a cache that names Q, by
#     the short sha or by a longer abbreviation of it, is asked, reused --
#     benched, nothing built -- and its 12345 refuses the claim, naming both
#     numbers. Each other row is refused naming its answer, before its bench:
#     another real commit, a dirty build, the tune build, the bare name of a
#     build from before S212, no answer, and another engine claiming Q's sha.
echo 13579 > "$tmp/repo5/src/total"
r5 add src
r5 commit -q -m "S, changes the bench and claims it does not

No functional change"
cache5="$tmp/repo5/.ref-builds/$q5/build/src"
mkdir -p "$cache5"
for row in "Chesso $q5 native|12345|reused" \
           "Chesso ${q5_full:0:10} native|12345|reused" \
           "Chesso $p5 native|13579|refused" \
           "Chesso $q5-dirty native|13579|refused" \
           "Chesso $q5 native tune|13579|refused" \
           "Chesso|13579|refused" \
           "-|13579|refused" \
           "Stockfish $q5 native|13579|refused"; do
  IFS='|' read -r id total expected <<< "$row"
  answer="echo 'id name $id'"
  [[ "$id" == "-" ]] && answer=":"
  cat > "$cache5/chesso" << STUB
#!/bin/sh
input="\$(cat)"
case "\$input" in *uci*) echo "parent uci" >> "$calls"; $answer ;; esac
case "\$input" in *bench*) echo "parent bench" >> "$calls"; echo "bestmove e2e4"; echo "$total nodes 999 nps" ;; esac
STUB
  chmod +x "$cache5/chesso"
  status="$(run_gate_in "$tmp/repo5" --build-parent)"
  if [[ "$expected" == "reused" ]]; then
    if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 ]] \
       || ! grep -q "the binary benches 13579 against the parent's 12345" "$tmp/out.txt"; then
      fail "40/$id: a cache naming the parent did not refuse S's claim on its own bench, exit $status"; show
    fi
    if [[ "$(called)" != "$whole_chain [parent uci] [parent bench]" ]] || grep -q 'Building parent' "$tmp/out.txt"; then
      fail "40/$id: a cache naming the parent was not asked and reused as it is: [$(called)]"; show
    fi
    continue
  fi
  [[ "$id" == "-" ]] && id=""
  if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 ]] \
     || ! grep -qF "GATE-FAILED: the cached parent binary [$cache5/chesso] answers 'id name $id'," "$tmp/out.txt"; then
    fail "40/${id:--}: a cache answering [$id] was not refused naming the answer, exit $status"; show
  fi
  if [[ "$(called)" != "$whole_chain [parent uci]" ]]; then
    fail "40/${id:--}: a cache answering [$id] was benched or rebuilt before the refusal: [$(called)]"; show
  fi
done
rm -rf "$tmp/repo5/.ref-builds"
r5 reset -q --hard "$q5"

# 41. The DEC-220 block's log, by ref, read from the ref's tree. V records a
#     verdict over S999's log; the precondition is V at HEAD, clean, passing.
#     Until S350 ref mode read the log from the working tree and the index: V
#     judged with the checkout at a later W that edited the log was red on the
#     edited number, and V at HEAD with the log edited and not committed was red
#     on the edit -- both are now refused for the tree, nothing called. Where the
#     checkout is V's to git but the file is not V's blob -- the log
#     skip-worktree and absent, as a sparse checkout leaves it, then
#     assume-unchanged and edited -- `git diff` reads clean (the precondition,
#     each time), and V's own log is the one the block is held to: GATE-DONE.
write_log "$tmp/repo5/adocs/data/S999_sprt.log" 1a2b3c4
r5 add adocs/data/S999_sprt.log
r5 commit -q -m "the run log a block points at"
echo v > "$tmp/repo5/docs/notes.md"
r5 add docs/notes.md
r5 commit -q -m "$(block)"
v5="$(r5 rev-parse --short HEAD)"
status="$(run_gate_in "$tmp/repo5")"
if [[ "$status" -ne 0 || "$(done_markers)" -ne 1 ]] \
   || ! grep -q 'SPRT block checked: cand 1a2b3c4 vs ref 5d6e7f8 against adocs/data/S999_sprt.log' "$tmp/out.txt"; then
  fail "41: V at HEAD over its own log did not pass, exit $status"; show
fi
edit_log5()
{
  sed -i.bak 's/^Elo: 5.75 /Elo: 5.76 /' "$tmp/repo5/adocs/data/S999_sprt.log"
  rm -f "$tmp/repo5/adocs/data/S999_sprt.log.bak"
}
edit_log5
r5 add adocs/data/S999_sprt.log
r5 commit -q -m "W, the log edited after its verdict"
for how in later unstaged; do
  if [[ "$how" == "later" ]]; then
    status="$(run_gate_in "$tmp/repo5" "$v5")"
    tree="$v5"
  else
    r5 reset -q --hard "$v5"
    edit_log5
    status="$(run_gate_in "$tmp/repo5")"
    tree="HEAD"
  fi
  if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 ]] \
     || ! grep -q "^GATE-FAILED: this checkout is not $tree's tree" "$tmp/out.txt" || [[ -n "$(called)" ]]; then
    fail "41/$how: V over a log that is not its own was not refused for the tree before the suite, exit $status: [$(called)]"; show
  fi
done
r5 checkout -q -- adocs/data/S999_sprt.log
for flag in skip-worktree assume-unchanged; do
  r5 update-index "--$flag" adocs/data/S999_sprt.log
  if [[ "$flag" == "skip-worktree" ]]; then
    rm -f "$tmp/repo5/adocs/data/S999_sprt.log"
  else
    edit_log5
  fi
  if ! r5 diff --quiet HEAD --; then
    fail "41/$flag precondition: git diff does not read the checkout as V's"
  fi
  status="$(run_gate_in "$tmp/repo5")"
  if [[ "$status" -ne 0 || "$(done_markers)" -ne 1 ]] \
     || ! grep -q 'SPRT block checked: cand 1a2b3c4 vs ref 5d6e7f8 against adocs/data/S999_sprt.log' "$tmp/out.txt"; then
    fail "41/$flag: V's block was not held to V's own log, exit $status"; show
  fi
  r5 update-index "--no-$flag" adocs/data/S999_sprt.log
  r5 checkout -q -- adocs/data/S999_sprt.log
done

# 42. The block's log, by ref, where the index and the ref disagree and the
#     working tree is the ref's: the states the refusal before the suite lets
#     through, `git diff <ref>` comparing the ref with the working tree (S350's
#     fast check, whose reviewer planted the log read from the index and its
#     presence asked of the index, and neither was killed). Staged: an edit of
#     V's log added to the index, the file put back to V's blob. Conflicted: a
#     cherry-pick that conflicts on the log, which leaves it unmerged -- no
#     stage 0 -- with the file put back to V's blob. Each time `git diff` reads
#     the checkout as V's and the index holds no V's log at stage 0 (the
#     precondition), and V's block is held to V's own log: GATE-DONE. Directory:
#     a block naming a tracked directory under adocs/data/, which a pathspec
#     matches in the index (the precondition), is refused by ref as a log the
#     ref's tree does not hold as a file.
log5="adocs/data/S999_sprt.log"
for how in staged conflicted; do
  if [[ "$how" == "staged" ]]; then
    edit_log5
    r5 add "$log5"
  else
    r5 checkout -q -b side5 "$v5^"
    edit_log5
    r5 commit -q -am "X, the log's Elo moved on a side branch"
    sed -i.bak 's/^Elo: 5.76 /Elo: 5.77 /' "$tmp/repo5/$log5"
    rm -f "$tmp/repo5/$log5.bak"
    r5 commit -q -am "X2, and moved again"
    x5="$(r5 rev-parse HEAD)"
    r5 checkout -q "$branch5"
    if r5 cherry-pick "$x5" > /dev/null 2>&1 || [[ -z "$(r5 ls-files -u -- "$log5")" ]]; then
      fail "42/conflicted precondition: the cherry-pick did not leave the log unmerged"
    fi
  fi
  r5 show "$v5:$log5" > "$tmp/repo5/$log5"
  if ! r5 diff --quiet HEAD -- \
     || [[ "$(r5 rev-parse -q --verify ":$log5" 2> /dev/null || true)" == "$(r5 rev-parse "$v5:$log5")" ]]; then
    fail "42/$how precondition: the working tree is not V's to git diff, or the index holds V's log"
  fi
  status="$(run_gate_in "$tmp/repo5")"
  if [[ "$status" -ne 0 || "$(done_markers)" -ne 1 ]] \
     || ! grep -q 'SPRT block checked: cand 1a2b3c4 vs ref 5d6e7f8 against adocs/data/S999_sprt.log' "$tmp/out.txt"; then
    fail "42/$how: V's block was not held to V's own log with another in the index, exit $status"; show
  fi
  if [[ "$how" == "staged" ]]; then
    r5 reset -q --hard
  else
    r5 cherry-pick --abort
    r5 branch -q -D side5
  fi
done
mkdir -p "$tmp/repo5/adocs/data/S999_runs"
write_log "$tmp/repo5/adocs/data/S999_runs/S999_sprt.log" 1a2b3c4
r5 add adocs/data/S999_runs
r5 commit -q -m "a directory of run logs"
line_Log_kept="$line_Log"
line_Log="Log | adocs/data/S999_runs"
echo w >> "$tmp/repo5/docs/notes.md"
r5 add docs/notes.md
r5 commit -q -m "$(block)"
line_Log="$line_Log_kept"
if ! r5 ls-files --error-unmatch adocs/data/S999_runs > /dev/null 2>&1; then
  fail "42/directory precondition: the index does not match the directory as a pathspec"
fi
status="$(run_gate_in "$tmp/repo5")"
if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 ]] \
   || ! grep -qF "GATE-FAILED: the log [adocs/data/S999_runs] is not tracked in HEAD's tree" "$tmp/out.txt"; then
  fail "42/directory: a block naming a directory was not refused as a log HEAD does not hold, exit $status"; show
fi
r5 reset -q --hard "$v5"

# 43. --build-parent where the cached binary names another commit sharing the
#     parent's first seven hex digits (S350's fast check, whose reviewer
#     compared the shas on four and on seven digits, and neither was killed).
#     Two commits made deterministic -- fixed trees, identities and dates,
#     `git commit-tree` -- so their shas are known ahead: P6, the parent, and
#     X7, a root commit whose sha shares P6's first seven digits, each found by
#     a nonce in its message. The nonces are golden numbers, re-derived by
#     adocs/data/S350_prefix_pair.py whenever either commit's template moves;
#     the precondition asserts the property itself -- P6 and X7 different,
#     alike in seven digits, those seven ambiguous to git. S6, on P6, moves
#     src/total to 13579 and claims `No functional change`. The first row is
#     the precondition: a cache naming P6 in full is asked, reused, and red on
#     its own 12345. A cache naming X7 in full -- a real commit, not the
#     parent -- and one naming the seven digits both share are each refused
#     naming the answer, asked `uci` and never benched.
nonce_p6=36716 # GOLDEN (DEC-142): python3 adocs/data/S350_prefix_pair.py
nonce_x7=1210  # GOLDEN (DEC-142): python3 adocs/data/S350_prefix_pair.py
fixed5()
{
  GIT_AUTHOR_NAME=smoke GIT_AUTHOR_EMAIL=smoke@example.invalid \
  GIT_AUTHOR_DATE='1700000000 +0000' GIT_COMMITTER_NAME=smoke \
  GIT_COMMITTER_EMAIL=smoke@example.invalid GIT_COMMITTER_DATE='1700000000 +0000' \
    git -C "$tmp/repo5" commit-tree --no-gpg-sign "$@"
}
tree5()
{
  # tree5 <total>: a root tree holding src/total and nothing else
  local blob sub
  blob="$(printf '%s\n' "$1" | r5 hash-object -w --stdin)"
  sub="$(printf '100644 blob %s\ttotal\n' "$blob" | r5 mktree)"
  printf '040000 tree %s\tsrc\n' "$sub" | r5 mktree
}
tree12345="$(tree5 12345)"
p6_full="$(fixed5 "$tree12345" -m "P6, the parent, nonce $nonce_p6

Bench: 12345")"
x7_full="$(fixed5 "$tree12345" -m "X7, another commit sharing P6's first seven hex digits, nonce $nonce_x7")"
if [[ "$p6_full" == "$x7_full" || "${p6_full:0:7}" != "${x7_full:0:7}" ]] \
   || r5 rev-parse -q --verify "${p6_full:0:7}^{commit}" > /dev/null 2>&1; then
  fail "43 precondition: P6 [$p6_full] and X7 [$x7_full] are not two commits alike in seven digits; re-derive the nonces with adocs/data/S350_prefix_pair.py"
fi
s6_full="$(fixed5 "$(tree5 13579)" -p "$p6_full" -m "S6, changes the bench and claims it does not

No functional change")"
r5 reset -q --hard "$s6_full"
p6="$(r5 rev-parse --short "$p6_full")"
cache6="$tmp/repo5/.ref-builds/$p6/build/src"
mkdir -p "$cache6"
for row in "Chesso $p6_full native|12345|reused" \
           "Chesso $x7_full native|13579|refused" \
           "Chesso ${p6_full:0:7} native|13579|refused"; do
  IFS='|' read -r id total expected <<< "$row"
  cat > "$cache6/chesso" << STUB
#!/bin/sh
input="\$(cat)"
case "\$input" in *uci*) echo "parent uci" >> "$calls"; echo 'id name $id' ;; esac
case "\$input" in *bench*) echo "parent bench" >> "$calls"; echo "bestmove e2e4"; echo "$total nodes 999 nps" ;; esac
STUB
  chmod +x "$cache6/chesso"
  status="$(run_gate_in "$tmp/repo5" --build-parent)"
  if [[ "$expected" == "reused" ]]; then
    if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 ]] \
       || ! grep -q "the binary benches 13579 against the parent's 12345" "$tmp/out.txt" \
       || [[ "$(called)" != "$whole_chain [parent uci] [parent bench]" ]]; then
      fail "43/$id: a cache naming P6 was not asked, reused and red on its own bench, exit $status: [$(called)]"; show
    fi
    continue
  fi
  if [[ "$status" -eq 0 || "$(failed_markers)" -ne 1 ]] \
     || ! grep -qF "GATE-FAILED: the cached parent binary [$cache6/chesso] answers 'id name $id'," "$tmp/out.txt" \
     || [[ "$(called)" != "$whole_chain [parent uci]" ]]; then
    fail "43/$id: a cache naming a commit alike in seven digits was not refused before its bench, exit $status: [$(called)]"; show
  fi
done
rm -rf "$tmp/repo5"

# 9. Static. bash 3.2 on the MacBook has none of these (S167, S177), and the
#    comments in the script name no such form, so the whole file is searched.
if ! bash -n "$gate_script"; then
  fail "9: gate.sh does not parse"
fi
for form in 'mapfile' 'readarray' 'declare -A' '&>>' '\$(nproc)' '\btimeout '; do
  if grep -qE "$form" "$gate_script"; then
    fail "9: gate.sh uses [$form], which bash 3.2 does not have"
  fi
done
if grep -qE '\$\{[A-Za-z_]+,,\}' "$gate_script"; then
  fail "9: gate.sh uses \${x,,}, which bash 3.2 does not have"
fi

if [[ $failures -ne 0 ]]; then
  echo "$failures failure(s)" >&2
  exit 1
fi

echo "ok"
