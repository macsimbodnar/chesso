#!/usr/bin/env bash
#
# Smoke test for fastchess.sh. S035, closing 2026-08-13_adversarial-F01.
#
# Forty-eight properties. The second is the one that stops F01 recurring; 3 to 8
# are the default reference and the A/A guard -- the trap S160 disarmed and the
# defects its own first attempt shipped, each one reproduced before it was
# fixed; 9 to 11 are S198's seed, PGN fields and fixed-rounds mode; 12 to 15
# are S151's control, hash and commit-candidate overrides, each asserted on
# the argv as well as on the banner, and each with its default asserted beside
# it so a hard-wired override cannot pass; 16 and 17 are the reference build
# itself, which every case before them skips; 18 to 26 are S212's, one per
# finding of the 2026-09-10 audit's harness set -- F04, F06, F05, F31 and F32
# in that order; 27 to 29 are S256's candidate name; 30 and 31 are S272's
# bare-FEN relay; 32 is S273's branch padding; 33 to 40 are S284's pair and
# cap from the environment; 41 is S371's engines left by a fastchess killed by
# a signal; 42 and 43 are S356's build stamp, held as rating.sh holds its own;
# 44 to 46 are S361's: what makes HEAD against HEAD an A/A, and the build
# settings a side is played with:
#
#   1. the script reaches the `fastchess` invocation
#   2. a script that aborts before that point exits non-zero
#   3. with REF unset the reference is HEAD, printed with both commit dates
#   4. with REF unset and a clean tree the run is refused, not played, and
#      nothing is left on disk
#   5. the reference line carries the *reference's* date, not HEAD's
#   6. an explicit ref that resolves to HEAD is refused too: the guard reads
#      state, not who chose the ref
#   7. AA=1 is how the A/A calibration is asked for, and it says so on screen
#   8. a run outside a git checkout still prints a terminal marker
#   9. the banner prints the seed fastchess is given, and SRAND overrides it
#  10. the pgn records node counts and the clock left after every move
#  11. ROUNDS runs fixed rounds with no SPRT, and the banner says it is not a
#      verdict
#  12. TC reaches the engines and the banner prints it; unset, it is 8+0.08
#  13. HASH reaches the engines and the banner prints it; unset, it is 16
#  14. CAND plays that commit's own build rather than the working tree's, and
#      the candidate line is the commit, dated, with no dirty flag
#  15. CAND resolving to REF is refused with the A/A guard's sentence on a
#      dirty tree, and AA=1 is how it is asked for on purpose
#  16. a commit with no cached worktree is built, and that build is the one
#      played, on both sides of a CAND run
#  17. a build that fails stops the run, with a marker naming the sha, before
#      a game is played -- on both sides
#  18. resignation is adjudicated two-sided, at the score and movecount
#      DEC-174 fixed
#  19. a cached reference whose worktree is dirty is rebuilt before it plays
#  20. a cached reference whose worktree sits at another commit is rebuilt
#  21. a cached reference configured for another CHESSO_ARCH is rebuilt
#  22. a cache that answers all three questions is played, and nothing is built
#  23. the banner prints the candidate's arch and tune, and the reference is
#      configured with them
#  24. a side whose `id name` sha is not the one it was labelled with is
#      refused before a game; an engine predating the stamp plays, with a line
#      saying the check did not happen
#  25. a crash or disconnect termination voids the run -- SPRT-RUN-INVALID,
#      then a terminal marker as the last line, non-zero -- and a PGN holding
#      only expected terminations still reaches SPRT-RUN-DONE
#  26. the busy guard reads the one-minute load average, not `ps`'s lifetime
#      percentages
#  27. a working-tree candidate on a dirty tree is named `cand-<HEAD>+<hex>`,
#      and the diff saved beside the run hashes to the hex and rebuilds the
#      tree, untracked sources included, without touching the real index (S256)
#  28. a working-tree candidate on a clean tree is named `cand-<HEAD>`, and no
#      diff is saved (S256)
#  29. a tree changed only by an untracked source is dirty, named and saved as
#      one (S256)
#  30. BARE_FEN=1 launches both sides through a snapshot of the relay, under
#      RELAY_PYTHON in isolated mode (-I) from a directory of its own, each
#      with its own binary; the import probe and the identity probe are
#      isolated too and the latter goes through the relay; the banner prints
#      the relay's blob and its notes file, and the PGN event says bare-fen;
#      the sides are told where to note a line they pass unchanged, a stale
#      notes file is emptied at the start, and the census counts the notes;
#      the snapshot's directory is gone after the run. Unset, nothing of it
#      reaches fastchess or the banner (S272). A relative RELAY_PYTHON is
#      handed to fastchess absolute, which runs in OUT (S363)
#  31. BARE_FEN=1 with a python that cannot import python-chess, and a
#      BARE_FEN other than 1, stop the run before fastchess; a relay that
#      notes a position it passed unchanged voids the run (S272)
#  32. the banner prints, per side, whether that build pads branches off
#      32-byte boundaries, read from that side's own CMakeCache.txt, and a
#      cache with no record reads unpadded (S273)
#  33. SPRT_BOUNDS with no mode argument is the pair fastchess is handed and
#      the banner prints, the bare form's cap stays, no cap line is printed,
#      and the run is tagged `env` (S284)
#  34. SPRT_ROUNDS with no mode argument is the round count fastchess is
#      handed, the SPRT stays with the bare form's pair, and the banner prints
#      the cap in rounds and games (S284)
#  35. both together, in S283's shape -- CAND, REF, TC and HASH beside them --
#      reach fastchess and the banner as one run (S284)
#  36. either one beside --fast or --nonreg is refused before fastchess and
#      before the output directory, with a marker naming it (S284)
#  37. either one beside ROUNDS is refused the same way (S284)
#  38. an SPRT_BOUNDS that is not four numbers in order, whose elo0 is not
#      below its elo1, or whose alpha or beta is not strictly between 0 and
#      0.5 is refused the same way (S284)
#  39. an SPRT_ROUNDS that is not an unsigned integer above 0 is refused the
#      same way (S284)
#  40. with neither set, every mode hands fastchess the argv the script
#      handed it before S284, token for token, and prints the mode's bounds
#      line and no cap line -- the one case of 33 to 40 that holds at
#      4e6ca63 as well (S284)
#  41. a fastchess that dies of SIGPIPE, or of SIGTERM, leaves none of its
#      engines running after the run's marker -- one that ignores TERM
#      included -- while a bystander of the engine's name and a watcher, in
#      the run's own process group, live on, and the console and the log
#      keep their last lines; red on 1fb4e1ba's script (S371)
#  42. a side whose stamp is empty or under 7 characters is refused, on either
#      side; HEAD's full sha plays (S356)
#  43. a side's `-dirty` is held to `git diff --quiet HEAD`, the stamp's own
#      test, either way: a `-dirty` binary beside an untracked file only, and
#      a clean binary beside a tracked edit, are refused; a staged edit with a
#      `-dirty` binary plays (S356)
#  44. with REF unset, a tree whose change reaches no binary -- an untracked
#      note, an edited tracked document -- is refused as the A/A it is, and
#      AA=1 plays it as one; a change under src/, cmake/ or CMakeLists.txt,
#      tracked or not, plays (S361)
#  45. a working-tree candidate whose build/ is not a plain Release build --
#      another build type, an empty one, extra CMAKE_CXX_FLAGS, SANITIZER or
#      CHESSO_PGO -- is refused by name; a plain one plays with its build type
#      and compiler on the `build` line; under CAND build/ is not asked; a
#      refused run leaves no output directory (S361)
#  46. a cached reference whose cache is not a plain Release build, names
#      another compiler or release flags than the candidate's, or whose
#      compiler's version line is absent or changed, is rebuilt, configured
#      Release with the candidate's compiler and flags (S361)
#  47. two sides whose commits differ only outside src/, cmake/ and
#      CMakeLists.txt are an A/A for every REF, CAND or not (S361)
#  48. a working-tree candidate older than a file under src/, cmake/ or
#      CMakeLists.txt is refused before anything is written, even where its
#      stamp and `git diff HEAD` agree, with a command that clears it under
#      Ninja whatever the file is (S361)
#  49. TERM to the group stops a run on its marker, the state saved and its
#      digests recorded; RESUME plays the kept snapshots in OUT to the
#      unbroken run's games and census (S363)
#  50. TERM to the script's PID stops it the same way; a run stopped twice
#      resumes over three segments
#  51. a resume refuses, by name and before fastchess, a setting, no record,
#      a moved digest, another kernel, BARE_FEN, a changed state, nine counts
#      the PGN does not carry, a lock, an ended run, and SIGINT to fastchess
#  52. a disconnect in a counted or an uncounted game voids a resumed run; a
#      final state off the pooled PGN is refused
#  53. a run that ends well ends on SPRT-RUN-DONE after a HUP passed on, and
#      when the group empties between end_group's `kill -0` and its kill
#  54. where git abbreviates to eight digits, REF and CAND, spelled with seven
#      or eight, name each side and find its cached build by seven; a cache
#      left under eight digits is neither played nor cleared (S451)
#
# No game is played and no engine is compiled. `fastchess` is a stub on PATH,
# the candidate and the reference are one-line shell scripts, and the whole run
# happens inside a throwaway git repository, so the real .ref-builds/ and the
# real build/ are never read or written. Cases 16, 17 and 19 to 23 stub `cmake`
# as well and let `git worktree add` run for real inside that repository. The
# two directories with no .git of their own -- case 8's sandbox and the extract
# case 27 applies its diff in -- are used under a ceiling at their parent and
# shown, under it, to be outside every checkout before anything runs there,
# wherever TMPDIR lies (S416).
#
# Usage: test_fastchess_script.sh [path-to-fastchess.sh [part]]
# The first argument exists so a past revision of the script can be run through
# the same assertions, which is how this was observed failing at 44877c4.
#
# The part is all (the default), refs, builds, sides or bounds. Four ctest
# entries share this file, one a part, each under the fast label's 60 s:
# `refs` runs cases 1 to 11 and 44, `builds` 12 to 21, 45 and 46, `sides` 22
# to 31, 42 and 43, `bounds` 32 to 41, each part keeping its cases' order. S440 split it so, as S415 split
# the gate test, because the whole file took 85 to 89 s on the MacBook, with
# its sandbox commits signed, against the entry's 60 (S403's R4). Case 1's run
# is read by cases 12, 13, 18, 23, 30 and 32 as well, so a part that runs one
# of them and not case 1 makes that run first, by case 1's own two lines
# (`reach`), and asserts nothing on it. `all` runs every case, as the one entry
# did before S440. A guard every part runs holds the split: each case is in
# exactly one part of the table below, each case's header and its `if
# in_part <n>; then` line are in this file once, that line under that header
# and before the next, and each part is registered once in
# tests/CMakeLists.txt. Not held: code put between a case's `fi` and the next
# header runs in every part. An unknown part is refused.

set -uo pipefail

# The caller's repository stays out (S418): every variable git lists as naming
# a repository is cleared before anything here runs git. DEV_MANUAL.md, "Test".
unset $(git rev-parse --local-env-vars)
# And none of the caller's git configuration (S420): no global and no system
# file, for git here and in every program this starts. DEV_MANUAL.md, "Test".
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1

script_under_test="${1:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/fastchess.sh}"
part="${2:-all}"
failures=0

fail()
{
  echo "FAIL: $*" >&2
  failures=$((failures + 1))
}

# Each part and its cases, in the order `all` runs them.
fastchess_parts=(
  "refs|1 2 3 4 5 6 7 8 9 10 11 44 47 49 53"
  "builds|12 13 14 15 16 17 18 19 20 21 45 46 48 50 54"
  "sides|22 23 24 25 26 27 28 29 30 31 42 43 51"
  "bounds|32 33 34 35 36 37 38 39 40 41 52"
)
# The highest case number; the split's guard and the summary read it.
last_case=54
part_cases=""
part_names=""
for row in "${fastchess_parts[@]}"; do
  part_names="$part_names, ${row%%|*}"
  [[ "$part" == "${row%%|*}" ]] && part_cases=" ${row#*|} "
done
if [[ "$part" != all && -z "$part_cases" ]]; then
  echo "FAIL: part [$part] is none of all$part_names" >&2
  exit 1
fi

# in_part <case>: whether this run runs that case.
in_part()
{
  [[ "$part" == all || "$part_cases" == *" $1 "* ]]
}

# The guard over the split, read from this file and tests/CMakeLists.txt. Its
# labels start with no digit, so no case is credited with them.
self="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/$(basename "${BASH_SOURCE[0]}")"
owners=()
for row in "${fastchess_parts[@]}"; do
  for n in ${row#*|}; do
    if [[ ! "$n" =~ ^[1-9][0-9]*$ ]] || ((n > last_case)); then
      fail "the split: part ${row%%|*} names [$n], which is no case of 1 to $last_case"
      continue
    fi
    owners[n]="${owners[n]:-}${owners[n]:+ and }${row%%|*}"
  done
done
for ((n = 1; n <= last_case; n++)); do
  if [[ -z "${owners[n]:-}" ]]; then
    fail "the split: case $n is in no part, so no ctest entry runs it"
  elif [[ "${owners[n]}" == *" and "* ]]; then
    fail "the split: case $n is in more than one part: ${owners[n]}"
  fi
  if [[ "$(grep -c "^# $n\. " "$self")" != 1 ]]; then
    fail "the split: case $n's header [# $n. ] is not once in $self"
  fi
  if [[ "$(grep -c -x "if in_part $n; then" "$self")" != 1 ]]; then
    fail "the split: case $n's line [if in_part $n; then] is not once in $self"
  fi
done
if [[ "$(grep -c -E '^if in_part [0-9]+; then$' "$self")" != "$last_case" ]]; then
  fail "the split: $self holds $(grep -c -E '^if in_part [0-9]+; then$' "$self") case lines, not $last_case"
fi
# Each case's line comes after its own header and before the next one's.
misplaced="$(awk '/^# [0-9]+\. / { h = $2; sub(/\.$/, "", h) }
                  /^if in_part [0-9]+; then$/ { n = $3; sub(/;$/, "", n); if (n != h) print "case " n "'"'"'s after case " h "'"'"'s header" }' "$self")"
if [[ -n "$misplaced" ]]; then
  fail "the split: a case's line is not under its own header: $(echo "$misplaced" | tr '\n' ' ')"
fi
# Each part registered once: the line after the one naming this file ends
# with fastchess.sh and the part.
registered="$(awk '/test_fastchess_script\.sh$/ { getline; print $NF }' "$(dirname "$self")/CMakeLists.txt")"
for row in "${fastchess_parts[@]}"; do
  if [[ "$(grep -c -x "${row%%|*})" <<< "$registered")" != 1 ]]; then
    fail "the split: part ${row%%|*} is not registered once in tests/CMakeLists.txt: [$(echo "$registered" | tr '\n' ' ')]"
  fi
done
if [[ "$(grep -c '' <<< "$registered")" != "${#fastchess_parts[@]}" ]]; then
  fail "the split: tests/CMakeLists.txt registers this file $(grep -c '' <<< "$registered") times, not once a part: [$(echo "$registered" | tr '\n' ' ')]"
fi

if [[ ! -r "$script_under_test" ]]; then
  echo "FAIL: no script at $script_under_test" >&2
  exit 1
fi

# A sandbox is a git repository holding a copy of the script under test and
# every path the script derives from its own location: the candidate binary,
# the opening book, and a pre-built reference for HEAD so the worktree build is
# skipped. Prints the directory.
make_sandbox()
{
  local script="$1"
  local tmp sha head_sha

  tmp="$(mktemp -d "${TMPDIR:-/tmp}/chesso-fastchess-smoke.XXXXXX")"
  mkdir -p "$tmp/build/src" "$tmp/books" "$tmp/stub"

  # The book the script reads is 9.4 MB unpacked and gitignored
  # (books/fetch_book.sh fetches it), so the sandbox seeds an empty file of
  # the same name: the script checks that the path is readable, and
  # fastchess is a stub that never opens it. The name has to track
  # fastchess.sh -- a renamed book fails this test at the readability check
  # rather than silently.
  : > "$tmp/books/noob_3moves.epd"

  # The stub records that it ran and plays nothing. It reports its own
  # invocation through a file rather than through stdout, so the assertion
  # cannot be satisfied by the script merely echoing the word fastchess.
  #
  # It also writes its argument vector one argument per line, which is what
  # cases 9 to 11 read: what the banner says and what fastchess is handed are
  # two different claims, and only the second one decides which games are
  # played.
  #
  # And it asks each binary it was pointed at which one it is, in the order the
  # engines were given, into fastchess_engines. See the stub engines above for
  # why that is asked instead of read off the `cmd=` path.
  #
  # The binary is run with the `args=` that follow its `cmd=`, at the
  # engine's `name=`, so a side launched through the relay (case 30) runs as
  # fastchess would run it: the relay's python, the relay, then the binary.
  #
  # And it writes a PGN where it was told to put one, but only when the
  # sandbox left a `stub_pgn` file beside it: the census fastchess.sh runs
  # after the match reads that file and nothing else, so case 25's crash
  # termination has to arrive through it. Without the file the stub writes no
  # PGN at all, which is what every case before 25 assumes -- a census over a
  # missing file reads as zero games.
  cat > "$tmp/stub/fastchess" << 'STUB'
#!/bin/sh
here="$(dirname "$0")/.."
touch "$here/fastchess_invoked"
printf '%s\n' "$@" > "$here/fastchess_args"
: > "$here/fastchess_engines"
pgn=""
prev=""
cmd=""
eargs=""
for arg in "$@"; do
  case "$arg" in
    cmd=*) cmd="${arg#cmd=}" eargs="" ;;
    args=*) eargs="${arg#args=}" ;;
    name=*)
      if [ -n "$cmd" ]; then
        "$cmd" $eargs >> "$here/fastchess_engines"
        cmd=""
      fi
      ;;
    file=*) [ "$prev" = "-pgnout" ] && pgn="${arg#file=}" ;;
  esac
  prev="$arg"
done
if [ -n "$pgn" ] && [ -f "$here/stub_pgn" ]; then
  cat "$here/stub_pgn" > "$pgn"
fi
exit 0
STUB
  chmod +x "$tmp/stub/fastchess"

  cp "$script" "$tmp/fastchess.sh"
  chmod +x "$tmp/fastchess.sh"

  # Two commits over one tracked file, and a reference build for each.
  #
  # Tracked, because a case needs a working tree that differs from HEAD in a
  # way `git diff --quiet HEAD`, the stamp's test, answers; untracked files
  # never answer it.
  #
  # Two of them, because case 5 needs a reference whose commit date differs from
  # HEAD's -- with every case at ref == HEAD, printing HEAD's date on the
  # reference line is invisible, which is exactly the mutation that survived the
  # first version of this test. Only the committer date of the older commit is
  # forced, so `%cd` reads 2020-01-02 while `%ad` reads today: a banner built
  # from the author date fails this too.
  #
  # `.gitignore` is tracked and holds `build`, exactly as the real repository's
  # does, because the cached worktrees below are judged by `git status
  # --porcelain` being empty and each one carries its own `build/`. Case 19 is
  # about a *modified tracked file*, which is the state the real
  # `.ref-builds/2b54a4f` was found in. It holds `.ref-builds` as well, as the
  # real one does: a dirty working-tree run takes its diff through `git add
  # -A` (case 27), and unignored worktrees would enter it as embedded
  # repositories, with git's warning, where the real run never sees them.
  git -C "$tmp" init -q
  : > "$tmp/tracked.txt"
  # A tracked source under src/, one of the paths fastchess.sh reads as
  # reaching the binary: a case that plays HEAD's own tree against HEAD edits
  # it, since a change elsewhere is an A/A (S361).
  mkdir -p "$tmp/src"
  echo "int engine = 1;" > "$tmp/src/engine.cpp"
  printf 'build\n.ref-builds\n' > "$tmp/.gitignore"
  # Everything the harness itself writes at the top of the sandbox -- the
  # script copy, stubs, book, out.txt, the stubs' records -- is untracked, and
  # since S256's fast check an untracked file makes the tree dirty, as it makes
  # the build differ. Excluded locally, so only what a case creates on purpose
  # (a `*.cpp`, or a file under src/) counts, and `.gitignore` itself stays the
  # real one's shape.
  printf '/*\n!/.gitignore\n!/tracked.txt\n!/*.cpp\n!/src/\n' > "$tmp/.git/info/exclude"
  git -C "$tmp" add tracked.txt .gitignore src/engine.cpp
  GIT_COMMITTER_DATE="2020-01-02T03:04:05 +0000" \
    git -C "$tmp" -c user.email=smoke@example.invalid -c user.name=smoke \
      commit -q -m "smoke, parent"
  # The second commit changes src/ too, so a run of HEAD against HEAD~1 has a
  # change that reaches the binary and is not an A/A (case 47).
  echo second >> "$tmp/tracked.txt"
  echo "int second = 2;" >> "$tmp/src/engine.cpp"
  git -C "$tmp" add tracked.txt src/engine.cpp
  git -C "$tmp" -c user.email=smoke@example.invalid -c user.name=smoke \
    commit -q -m "smoke, head"

  # Each stub engine says which one it is when run, and the stub fastchess
  # above runs every binary it is handed and records what it said. That is the
  # only way to tell the two candidate sources apart: fastchess.sh copies the
  # candidate to a `mktemp` snapshot before the first game (DEC-020) and
  # removes it on exit, so the argv's `cmd=` is a random /tmp path in both
  # modes and the file it named is gone by the time an assertion could read
  # it. What the binary is survives the copy; where it came from does not.
  # Case 14.
  #
  # Each also answers `uci` with the `id name` line the real engine carries
  # since S212 -- `Chesso <sha> <arch>` -- because the script asks both sides
  # who they are before the first game and refuses a mismatch (case 24). The
  # working-tree stub answers HEAD's sha undecorated, as a build of the clean
  # tree does; a case that edits a tracked file and plays the tree plants it
  # again `-dirty`, as the rebuild would stamp it (cases 3 and 27, S356).
  head_sha="$(git -C "$tmp" rev-parse --short HEAD)"
  stub_engine "$tmp/build/src/chesso" "$head_sha" working-tree

  # The candidate's own configuration, which the banner prints and which the
  # reference worktrees below are checked against.
  printf 'CHESSO_ARCH:STRING=native\nCHESSO_TUNE:BOOL=OFF\n' \
    > "$tmp/build/CMakeCache.txt"

  # A cached reference is a real git worktree in the real thing, so it is one
  # here: `build_ref` asks whether it is clean and at its own sha before
  # playing it, and a plain directory is neither (cases 19 to 22).
  for rev in HEAD HEAD~1; do
    sha="$(git -C "$tmp" rev-parse --short "$rev")"
    git -C "$tmp" worktree add --detach -q "$tmp/.ref-builds/$sha" "$rev"
    mkdir -p "$tmp/.ref-builds/$sha/build/src"
    printf 'CHESSO_ARCH:STRING=native\nCHESSO_TUNE:BOOL=OFF\n' \
      > "$tmp/.ref-builds/$sha/build/CMakeCache.txt"
    stub_engine "$tmp/.ref-builds/$sha/build/src/chesso" "$sha" "ref-build $sha"
  done

  echo "$tmp"
}

# One stub engine: it answers `uci` with an `id name` line carrying the sha it
# is given, and then prints the word that identifies where it came from, which
# is what the stub fastchess records. Both halves matter and neither
# substitutes for the other -- the `id name` is what the script's own identity
# check reads, the word is what the assertions read.
stub_engine()
{
  local path="$1" sha="$2" word="$3"

  printf '#!/bin/sh\nprintf "id name Chesso %s native\\nuciok\\n"\necho %s\nexit 0\n' \
    "$sha" "$word" > "$path"
  chmod +x "$path"
}

# Turns a sandbox into one where `build_ref`'s build branch is actually taken.
#
# Every sandbox above pre-builds `.ref-builds/<sha>/build/src/chesso` for both
# commits, so `if [[ ! -x "$binary" ]]` is false on every path and the three
# commands inside it -- the worktree, the configure, the build -- never run in
# any of cases 1 to 15. That is the gap cases 16 and 17 close: the branch that
# is skipped is exactly the branch the real run takes, because a commit that
# has never been built has no cached worktree (2026-09-12 fast check).
#
# `git worktree add` is left real: the sandbox is a git repository and the
# checkout is one empty file. `cmake` is the stub, and it is the whole
# difference between the two cases -- `ok` produces a binary that says which
# sha it was built from, `fail` produces nothing and exits 1, which is what a
# broken compiler, a missing generator or a failed link all look like from
# here.
unbuild_sandbox()
{
  local tmp="$1" mode="$2"

  # `git worktree remove` and not `rm -rf`: the directories are registered
  # worktrees of the sandbox repository since S212, and a bare removal leaves
  # the registration behind, which makes the `git worktree add` the script is
  # about to run refuse the path.
  local dir
  for dir in "$tmp"/.ref-builds/*; do
    [[ -d "$dir" ]] || continue
    git -C "$tmp" worktree remove --force "$dir" > /dev/null 2>&1 || rm -rf "$dir"
  done
  git -C "$tmp" worktree prune > /dev/null 2>&1 || true
  rm -rf "$tmp/.ref-builds"

  stub_cmake "$tmp" "$mode"
}

# The `cmake` stub, which is what makes a rebuild observable. `ok` produces a
# binary that says which sha it was built from and a CMakeCache.txt carrying
# the configuration it was handed; `fail` produces nothing and exits 1, which
# is what a broken compiler, a missing generator or a failed link all look like
# from here. Either way it records that it ran, which is how case 22 asserts
# that a valid cache is played *without* a build.
stub_cmake()
{
  local tmp="$1" mode="$2"

  if [[ "$mode" == ok ]]; then
    cat > "$tmp/stub/cmake" << 'STUB'
#!/bin/sh
here="$(dirname "$0")/.."
touch "$here/cmake_invoked"

# `cmake --build <dir> --target chesso` is the call that produces the binary.
# <dir> is .ref-builds/<sha>/build, so the sha the binary names itself with is
# read back out of the path -- which is how case 16 tells the two sides of a
# CAND run apart, and how case 24 gets a rebuilt binary whose `id name` matches
# the side it was built for.
if [ "$1" = "--build" ]; then
  sha=$(basename "$(dirname "$2")")
  mkdir -p "$2/src"
  printf '#!/bin/sh\nprintf "id name Chesso %s native\\nuciok\\n"\necho fresh-build %s\nexit 0\n' \
    "$sha" "$sha" > "$2/src/chesso"
  chmod +x "$2/src/chesso"
  exit 0
fi

# The configure call, which is a no-op except for the cache it writes: the
# script hands it the candidate's CHESSO_ARCH and CHESSO_TUNE, and a rebuilt
# worktree that did not record them would be judged stale again on the next
# run -- a rebuild every time. Case 21 reads this file back.
# Case 46 reads the build type, the compiler and its release flags back too.
arch=native
tune=OFF
type=""
cxx=""
flags_release=""
build=""
prev=""
for arg in "$@"; do
  case "$arg" in
    -DCHESSO_ARCH=*) arch="${arg#-DCHESSO_ARCH=}" ;;
    -DCHESSO_TUNE=*) tune="${arg#-DCHESSO_TUNE=}" ;;
    -DCMAKE_BUILD_TYPE=*) type="${arg#-DCMAKE_BUILD_TYPE=}" ;;
    -DCMAKE_CXX_COMPILER=*) cxx="${arg#-DCMAKE_CXX_COMPILER=}" ;;
    -DCMAKE_CXX_FLAGS_RELEASE=*) flags_release="${arg#-DCMAKE_CXX_FLAGS_RELEASE=}" ;;
  esac
  [ "$prev" = "-B" ] && build="$arg"
  prev="$arg"
done
if [ -n "$build" ]; then
  mkdir -p "$build"
  printf 'CHESSO_ARCH:STRING=%s\nCHESSO_TUNE:BOOL=%s\n' "$arch" "$tune" \
    > "$build/CMakeCache.txt"
  [ -z "$type" ] || printf 'CMAKE_BUILD_TYPE:STRING=%s\n' "$type" >> "$build/CMakeCache.txt"
  [ -z "$cxx" ] || printf 'CMAKE_CXX_COMPILER:FILEPATH=%s\n' "$cxx" >> "$build/CMakeCache.txt"
  [ -z "$flags_release" ] || printf 'CMAKE_CXX_FLAGS_RELEASE:STRING=%s\n' "$flags_release" >> "$build/CMakeCache.txt"
fi
exit 0
STUB
  else
    cat > "$tmp/stub/cmake" << 'STUB'
#!/bin/sh
here="$(dirname "$0")/.."
touch "$here/cmake_invoked"
echo "stub cmake: deliberate failure" >&2
exit 1
STUB
  fi
  chmod +x "$tmp/stub/cmake"
}

# A compiler that answers `--version` with the line given, at stub/c++, and
# nothing else: what ref_cache_ok asks of a cache's compiler (cases 45, 46).
stub_cxx()
{
  printf '#!/bin/sh\necho "%s"\necho "second line"\n' "$2" > "$1/stub/c++"
  chmod +x "$1/stub/c++"
}

# Runs the sandboxed script and prints its exit status. Output lands in
# out.txt inside the sandbox so a failing assertion can show it, and OUT keeps
# the per-run pgn/log directory inside the sandbox as well, so a smoke run
# leaves nothing in /tmp.
#
# The second argument is the REF to pass, the third is AA, the fourth SRAND and
# the fifth ROUNDS. With none of them the four are left unset, which is what
# cases 3, 4, 7 and 9 are about: the default is the thing under test, so it
# cannot be supplied by the harness. They are unset explicitly rather than
# merely not set, so a value exported into the test's own environment cannot
# decide the result.
#
# TC, HASH and CAND come through this function's own environment -- written
# `TC=32+0.32 run_sandbox "$dir" HEAD~1` at the call -- rather than as a sixth,
# seventh and eighth positional argument, because five placeholders already
# have to be counted at every call site. They are captured before the subshell
# and then set or unset inside it under the same rule as the five above: the
# default is the thing under test, so the harness never supplies it by
# accident. Cases 12 to 15. SPRT_BOUNDS and SPRT_ROUNDS travel the same way
# (cases 33 to 40).
#
# SMOKE_MODE is the harness's own and fastchess.sh never reads it: the mode
# argument the script is run with. Unset it is --fast, which every case before
# S284 runs; set empty it is no argument at all, which SPRT_BOUNDS and
# SPRT_ROUNDS need because either one beside a mode is refused (case 36).
run_sandbox()
{
  local tmp="$1" ref="${2-}" aa="${3-}" srand="${4-}" rounds="${5-}"
  local tc="${TC-}" hash="${HASH-}" cand="${CAND-}"
  local bare_fen="${BARE_FEN-}" relay_python="${RELAY_PYTHON-}"
  local sprt_bounds="${SPRT_BOUNDS-}" sprt_rounds="${SPRT_ROUNDS-}"
  local mode="${SMOKE_MODE---fast}"
  (
    cd "$tmp" || exit 127
    export PATH="$tmp/stub:$PATH" OUT="$tmp/out"
    if [[ -n "$tc" ]]; then
      export TC="$tc"
    else
      unset TC
    fi
    if [[ -n "$hash" ]]; then
      export HASH="$hash"
    else
      unset HASH
    fi
    if [[ -n "$cand" ]]; then
      export CAND="$cand"
    else
      unset CAND
    fi
    if [[ -n "$bare_fen" ]]; then
      export BARE_FEN="$bare_fen"
    else
      unset BARE_FEN
    fi
    if [[ -n "$relay_python" ]]; then
      export RELAY_PYTHON="$relay_python"
    else
      unset RELAY_PYTHON
    fi
    if [[ -n "$ref" ]]; then
      export REF="$ref"
    else
      unset REF
    fi
    if [[ -n "$aa" ]]; then
      export AA="$aa"
    else
      unset AA
    fi
    if [[ -n "$srand" ]]; then
      export SRAND="$srand"
    else
      unset SRAND
    fi
    if [[ -n "$rounds" ]]; then
      export ROUNDS="$rounds"
    else
      unset ROUNDS
    fi
    if [[ -n "$sprt_bounds" ]]; then
      export SPRT_BOUNDS="$sprt_bounds"
    else
      unset SPRT_BOUNDS
    fi
    if [[ -n "$sprt_rounds" ]]; then
      export SPRT_ROUNDS="$sprt_rounds"
    else
      unset SPRT_ROUNDS
    fi
    ./fastchess.sh ${mode:+"$mode"}
  ) > "$tmp/out.txt" 2>&1
  echo $?
}

show()
{
  echo "--- $1/out.txt ---" >&2
  sed 's/^/    /' "$1/out.txt" >&2
  echo "--- end ---" >&2
}

# expect_refused <label> <sandbox> <status> <words>: a refusal before the
# first game -- fastchess never reached, a non-zero exit, and the marker
# carrying the refusal's own words, so another refusal cannot stand in for it
# (cases 42 and 43).
expect_refused()
{
  if [[ -e "$2/fastchess_invoked" ]]; then
    fail "$1: fastchess was invoked"
    show "$2"
  elif (($3 == 0)); then
    fail "$1: exited 0 without playing"
    show "$2"
  elif ! grep -q "SPRT-RUN-FAILED: .*$4" "$2/out.txt"; then
    fail "$1: refused, but not with [$4]"
    show "$2"
  fi
}

# A case about a directory outside any git checkout first proves it is outside
# one (S416). Every sandbox lies under TMPDIR, and steps' briefs put TMPDIR
# under .tuning/, inside a checkout. From a directory with no .git of its own,
# git's search for a repository then climbs out and answers for the enclosing
# checkout: with that checkout dirty, case 8 built its reference under the
# checkout's .ref-builds/, registered a worktree there, and still passed.
#
# Prints the GIT_CEILING_DIRECTORIES such a directory is used under: its
# parent, so git looks in the directory and below it and never above, then
# the caller's own list, kept so a ceiling exported around the suite still
# holds wherever this one does not reach, while the case needs none. Git
# compares each ceiling with the directory it runs in, which it reads with
# symlinks resolved, and resolves a ceiling's own symlinks only in the entries
# before the list's first empty one -- an inherited list can hold an empty
# entry, and macOS's TMPDIR is under /var, a link to /private/var. So either
# of two properties stops git: the normalized physical path, as `pwd -P` and
# `os.path.realpath` print it, in any position, or any absolute path before
# the list's first empty entry. The parent here has both: it stands first, and
# it is the normalized physical path.
ceiling_above()
{
  local parent
  parent="$(cd "$(dirname "$1")" && pwd -P)" || return 1
  echo "$parent${GIT_CEILING_DIRECTORIES:+:$GIT_CEILING_DIRECTORIES}"
}

# Prints the git directory git finds from the directory given, and nothing when
# it finds none: under the ceiling given second, or, with none given, under the
# environment as exported, which is the one a run started next from the same
# shell has. An exported GIT_DIR would be printed too; the caller's is cleared
# at the top of this file (S418).
repository_from()
{
  if (($# > 1)); then
    (cd "$1" && GIT_CEILING_DIRECTORIES="$2" git rev-parse --absolute-git-dir 2> /dev/null)
  else
    (cd "$1" && git rev-parse --absolute-git-dir 2> /dev/null)
  fi
}

# Case 1's run: its sandbox and the script run there once, REF=HEAD~1. Cases
# 12, 13, 18, 23, 30 and 32 read it too, so a part that runs one of them and
# not case 1 makes it here, by the same two lines, before its first case
# (S440); only case 1 asserts on it.
reach()
{
  reached_dir="$(make_sandbox "$script_under_test")"
  reached_status="$(run_sandbox "$reached_dir" HEAD~1)"
}
if ! in_part 1 && { in_part 12 || in_part 13 || in_part 18 || in_part 23 || in_part 30 || in_part 32; }; then
  reach
  # Case 1's evidence, as a precondition: the cases read this run's records, and case 30's "BARE_FEN
  # unset" check passes on a run that never reached fastchess (the S440 fast check).
  if [[ ! -e "$reached_dir/fastchess_invoked" ]] || ((reached_status != 0)); then
    fail "reach precondition: case 1's run did not reach fastchess or exited non-zero (exit $reached_status)"
    show "$reached_dir"
  fi
fi

# 1. The script reaches the fastchess invocation.
#
# REF=HEAD~1 rather than HEAD, here and in case 2: the sandbox tree is clean,
# and a reference resolving to HEAD on a clean tree is the A/A case that cases
# 4, 6 and 7 are about. These two are about reaching fastchess at all, so they
# stay off that path.
if in_part 1; then
reach

if [[ ! -e "$reached_dir/fastchess_invoked" ]]; then
  fail "fastchess was never invoked (exit status $reached_status)"
  show "$reached_dir"
elif ((reached_status != 0)); then
  fail "fastchess was invoked but the script exited $reached_status"
  show "$reached_dir"
fi
fi

# 2. A failure before the invocation is visible in the exit status.
#
# The injected line reproduces the shape of F01: an unbound variable under
# `set -u`, placed after the EXIT trap is armed and before fastchess runs. A
# trap that rewrites the status turns this into a silent success.
if in_part 2; then
anchors="$(grep -c '^fastchess \\$' "$script_under_test")"
if ((anchors != 1)); then
  fail "expected exactly one 'fastchess \\' line to inject before, found $anchors"
else
  aborting="$(mktemp "${TMPDIR:-/tmp}/chesso-fastchess-aborting.XXXXXX")"
  awk '/^fastchess \\$/ && !injected {
         print "echo \"$smoke_deliberately_unset_variable\""
         injected = 1
       }
       { print }' "$script_under_test" > "$aborting"

  abort_dir="$(make_sandbox "$aborting")"
  abort_status="$(run_sandbox "$abort_dir" HEAD~1)"
  rm -f "$aborting"

  # Non-vacuous by construction. The status assertion below is only evidence
  # about the trap if the run really stopped at the injected line: a script
  # that dies earlier for its own reasons would satisfy it by accident.
  if [[ -e "$abort_dir/fastchess_invoked" ]]; then
    fail "injected failure did not stop the script; the abort case proves nothing"
    show "$abort_dir"
  elif ! grep -q smoke_deliberately_unset_variable "$abort_dir/out.txt"; then
    fail "the run stopped before the injected line; the abort case proves nothing"
    show "$abort_dir"
  elif ((abort_status == 0)); then
    fail "script aborted before fastchess but exited 0 (the EXIT trap masks it)"
    show "$abort_dir"
  fi
fi
fi

# 3. With REF unset the reference is HEAD, and the banner says so.
#
# The default it replaced was the fixed sha 7b4d9a4, the 2026-08-08 baseline: a
# bare --fast run reached H1 in minutes whatever the change under test was
# (S160, 2026-08-22_adversarial-F02). The assertion reads the banner because
# the banner is all a run's reader has, and it pins the commit date beside each
# sha -- a sha pair alone never showed how far apart the two sides were.
#
# A tracked source is modified first: REF unset on a clean tree is case 4's
# refusal, and since S361 so is a change that reaches no binary (case 44), so
# without a real diff under src/ this case would assert on the wrong path.
if in_part 3; then
default_dir="$(make_sandbox "$script_under_test")"
echo change >> "$default_dir/src/engine.cpp"
default_sha="$(git -C "$default_dir" rev-parse --short HEAD)"
stub_engine "$default_dir/build/src/chesso" "$default_sha-dirty" working-tree
default_status="$(run_sandbox "$default_dir")"
date_re='[0-9]{4}-[0-9]{2}-[0-9]{2}'

if ((default_status != 0)); then
  fail "REF unset: the script exited $default_status"
  show "$default_dir"
elif ! grep -qE "^reference  $default_sha  $date_re\$" "$default_dir/out.txt"; then
  fail "REF unset: the banner does not name HEAD ($default_sha) and its date as the reference"
  show "$default_dir"
elif ! grep -qE "^candidate  $default_sha  $date_re  [+] uncommitted changes\$" "$default_dir/out.txt"; then
  fail "REF unset: the banner does not name the candidate's sha, date and uncommitted diff"
  show "$default_dir"
fi
fi

# 4. With REF unset and nothing uncommitted, the run is refused.
#
# Both sides would be the same build, and an SPRT between identical engines
# does not return zero -- it random-walks until a bound is crossed by luck. Case
# 7 is this case's positive control: the same sandbox, the same clean tree, the
# same resolved ref, AA=1 set, and the stub is invoked. So what is asserted here
# is the guard and not some other reason the run could not start.
if in_part 4; then
clean_dir="$(make_sandbox "$script_under_test")"
clean_status="$(run_sandbox "$clean_dir")"

if [[ -e "$clean_dir/fastchess_invoked" ]]; then
  fail "REF unset on a clean tree played a match between two identical builds"
  show "$clean_dir"
elif ((clean_status == 0)); then
  fail "REF unset on a clean tree exited 0 instead of refusing"
  show "$clean_dir"
elif ! grep -q 'SPRT-RUN-FAILED.*both sides are the same build' "$clean_dir/out.txt"; then
  # Pinned to the guard's own sentence, not to the bare marker: every fail() in
  # the script prints SPRT-RUN-FAILED, so a bare grep would keep this case green
  # if the guard were removed and some earlier refusal took its place.
  fail "REF unset on a clean tree refused, but not with the A/A guard's message"
  show "$clean_dir"
elif [[ -e "$clean_dir/out" ]]; then
  # The guard runs before `mkdir -p "$outdir"`, so a refused run leaves no
  # stamped output directory behind. It sat after the mkdir when first written.
  fail "the refused run created its output directory anyway"
  show "$clean_dir"
fi
fi

# 5. The reference line carries the reference's own commit date.
#
# Cases 1 to 4 all run with ref == HEAD, where a banner that printed HEAD's date
# on the reference line would be indistinguishable from a correct one -- and
# that mutation did survive the first version of this test. HEAD~1's committer
# date is forced to 2020-01-02 by make_sandbox, so the two dates cannot collide.
if in_part 5; then
older_dir="$(make_sandbox "$script_under_test")"
older_status="$(run_sandbox "$older_dir" HEAD~1)"
older_sha="$(git -C "$older_dir" rev-parse --short HEAD~1)"
older_head="$(git -C "$older_dir" rev-parse --short HEAD)"
# HEAD's own committer date, read the way the banner reads it. `date +%F` stood
# here until S193 and made the case fail across midnight: the script would print
# the date the commit carries and the test would expect the date the clock says.
# The reference line's forced 2020-01-02 above is what still catches a banner
# printing today's date. S193, 2026-09-04_test_review-F09.
older_head_date="$(git -C "$older_dir" show -s --date=short --format=%cd HEAD)"

if ((older_status != 0)); then
  fail "REF=HEAD~1: the script exited $older_status"
  show "$older_dir"
elif ! grep -qE "^reference  $older_sha  2020-01-02\$" "$older_dir/out.txt"; then
  fail "REF=HEAD~1: the reference line does not carry HEAD~1's sha and its own date"
  show "$older_dir"
elif ! grep -qE "^candidate  $older_head  $older_head_date\$" "$older_dir/out.txt"; then
  fail "REF=HEAD~1: the candidate line does not carry HEAD's sha and its own date"
  show "$older_dir"
fi
fi

# 6. An explicit ref that resolves to HEAD is refused as well.
#
# The guard reads state, not provenance. Asking whether REF was passed let
# REF=<HEAD's own sha>, REF=master and REF=$(git rev-parse HEAD) -- the form the
# saved runner scripts under adocs/data/ use -- play the full A/A anyway, which
# is the run that has nothing in it. The full sha is passed here because it is
# the spelling furthest from the word HEAD.
if in_part 6; then
explicit_dir="$(make_sandbox "$script_under_test")"
explicit_status="$(run_sandbox "$explicit_dir" "$(git -C "$explicit_dir" rev-parse HEAD)")"

if [[ -e "$explicit_dir/fastchess_invoked" ]]; then
  fail "an explicit ref resolving to HEAD on a clean tree played the A/A match"
  show "$explicit_dir"
elif ((explicit_status == 0)); then
  fail "an explicit ref resolving to HEAD on a clean tree exited 0 instead of refusing"
  show "$explicit_dir"
fi
fi

# 7. AA=1 is how that match is asked for, and the run says so.
#
# The calibration is a real use -- it measures the harness rather than the
# engine -- so it stays reachable. It is reached by naming it, which is what
# tells it apart from a bare run that has nothing in it.
if in_part 7; then
aa_dir="$(make_sandbox "$script_under_test")"
aa_status="$(run_sandbox "$aa_dir" "" 1)"

if [[ ! -e "$aa_dir/fastchess_invoked" ]]; then
  fail "AA=1 on a clean tree was refused (exit status $aa_status)"
  show "$aa_dir"
elif ((aa_status != 0)); then
  fail "AA=1 reached fastchess but the script exited $aa_status"
  show "$aa_dir"
elif ! grep -q 'A/A CALIBRATION' "$aa_dir/out.txt"; then
  fail "AA=1 played the match without saying it measures the harness"
  show "$aa_dir"
fi
fi

# 8. A run outside a git checkout still prints a terminal marker.
#
# Every git call is fatal there, and the marker is what a watcher breaks on: the
# fallback loop DEV_MANUAL.md teaches has no ceiling of its own, so a silent
# abort spins it forever. The first version of this change moved a git call
# above the trap and lost the marker on exactly this path.
#
# The ceiling is exported once, in one subshell, and git is asked there, with
# the environment the script then runs under, whether the sandbox is outside
# every checkout (S416, `ceiling_above`). Inside one the script would act on
# it, so it is not run at all. Deleting, emptying or replacing that export
# reaches the question as it reaches the run. A change to the environment
# after the question -- later in the subshell, in `run_sandbox` or in
# fastchess.sh -- is not seen by it, nor is the run's environment when the
# question is handed a ceiling of its own, so the last assertion reads how the
# run ended. Outside every checkout the script's first git call, `git rev-parse
# --short HEAD`, finds no repository and git exits 128, `set -e` ends the
# script with that status, and its EXIT trap prints `SPRT-RUN-FAILED: exited
# 128`. The line before it is git's own `fatal: not a git repository`, but git
# translates that under another locale (de_DE prints `Kein Git-Repository`),
# so the case reads the status. The question prevents what it can see; this
# assertion catches after the fact a run that saw a repository, with whatever
# that run did there already done. Any run that ends with status 128 outside
# the script's own `fail` passes it, one that ends so because its git died in
# a repository it found included, as in one with no commit yet.
if in_part 8; then
nogit_dir="$(make_sandbox "$script_under_test")"
rm -rf "$nogit_dir/.git"
nogit_ceiling="$(ceiling_above "$nogit_dir")"
nogit_result="$(
  export GIT_CEILING_DIRECTORIES="$nogit_ceiling"
  nogit_found="$(repository_from "$nogit_dir")"
  if [[ -n "$nogit_found" ]]; then
    echo "found $nogit_found"
  else
    run_sandbox "$nogit_dir" ""
  fi
)"

if [[ "$nogit_result" == "found "* ]]; then
  fail "a run outside a git checkout: the sandbox is inside one, git finds ${nogit_result#found } from $nogit_dir; the run was not started"
else
  nogit_status="$nogit_result"
  if ((nogit_status == 0)); then
    fail "a run outside a git checkout exited 0"
    show "$nogit_dir"
  elif ! grep -q 'SPRT-RUN-FAILED' "$nogit_dir/out.txt"; then
    fail "a run outside a git checkout aborted without a terminal marker"
    show "$nogit_dir"
  elif ! grep -q -x 'SPRT-RUN-FAILED: exited 128' "$nogit_dir/out.txt"; then
    fail "a run outside a git checkout did not end 'SPRT-RUN-FAILED: exited 128', git's status when it finds no repository; its git may have found one"
    show "$nogit_dir"
  fi
fi
fi

# 9. The banner prints the seed, and fastchess is handed the same one.
#
# fastchess echoes the seed nowhere -- not on stdout, not in its log, not in
# the PGN (measured on alpha 1.8.1 20260720-daa3ea2, S198 section 2) -- so the
# banner is a run's only record of which opening sequence it played. Two
# claims are asserted separately: what the banner says, and what the process
# was actually given. A banner line built from something other than the value
# passed would be invisible to either one alone.
if in_part 9; then
seed_dir="$(make_sandbox "$script_under_test")"
seed_status="$(run_sandbox "$seed_dir" HEAD~1)"
banner_seed="$(sed -n 's/^seed       \([0-9]*\)$/\1/p' "$seed_dir/out.txt")"
passed_seed="$(grep -A1 -x -- '-srand' "$seed_dir/fastchess_args" | tail -1)"

if ((seed_status != 0)); then
  fail "SRAND unset: the script exited $seed_status"
  show "$seed_dir"
elif [[ ! "$banner_seed" =~ ^[0-9]{14}$ ]]; then
  # Fourteen digits is the stamp with its underscore removed, YYYYMMDDHHMMSS,
  # which is what makes the default unique per run and readable as its time.
  fail "SRAND unset: the banner does not print a 14-digit derived seed (got '$banner_seed')"
  show "$seed_dir"
elif [[ "$passed_seed" != "$banner_seed" ]]; then
  fail "the seed passed to fastchess ('$passed_seed') is not the one the banner printed ('$banner_seed')"
  show "$seed_dir"
fi

# The override, which is how a run's openings are replayed. Same two claims.
override_dir="$(make_sandbox "$script_under_test")"
override_status="$(run_sandbox "$override_dir" HEAD~1 "" 424242)"
override_banner="$(sed -n 's/^seed       \([0-9]*\)$/\1/p' "$override_dir/out.txt")"
override_passed="$(grep -A1 -x -- '-srand' "$override_dir/fastchess_args" | tail -1)"

if ((override_status != 0)); then
  fail "SRAND=424242: the script exited $override_status"
  show "$override_dir"
elif [[ "$override_banner" != 424242 || "$override_passed" != 424242 ]]; then
  fail "SRAND=424242 was not honoured (banner '$override_banner', passed '$override_passed')"
  show "$override_dir"
fi
fi

# 10. The PGN records node counts and the clock left after every move.
#
# Both default to false in fastchess, and a census that wants them cannot get
# them back from a match already played. Asserted on the argument vector for
# the same reason as case 9: the stub writes no PGN.
if in_part 10; then
pgn_dir="$(make_sandbox "$script_under_test")"
pgn_status="$(run_sandbox "$pgn_dir" HEAD~1)"

if ((pgn_status != 0)); then
  fail "pgn fields: the script exited $pgn_status"
  show "$pgn_dir"
else
  for field in -pgnout nodes=true timeleft=true; do
    if ! grep -q -x -- "$field" "$pgn_dir/fastchess_args"; then
      fail "fastchess was not passed '$field'"
      show "$pgn_dir"
    fi
  done
fi
fi

# 11. ROUNDS plays fixed rounds with no SPRT, and the banner refuses the word.
#
# A fixed-rounds run is a calibration or a drift reading and never a verdict
# (MEASUREMENT rule): the stopping rule is the round count, so the bounds
# would be a claim nothing tested. The banner has to say that where a reader
# of the log will meet it. AA=1 because a fixed-rounds run of two identical
# builds is what this mode exists for.
if in_part 11; then
rounds_dir="$(make_sandbox "$script_under_test")"
rounds_status="$(run_sandbox "$rounds_dir" "" 1 "" 500)"
passed_rounds="$(grep -A1 -x -- '-rounds' "$rounds_dir/fastchess_args" | tail -1)"

if ((rounds_status != 0)); then
  fail "ROUNDS=500 AA=1: the script exited $rounds_status"
  show "$rounds_dir"
elif [[ "$passed_rounds" != 500 ]]; then
  fail "ROUNDS=500 did not reach fastchess as -rounds 500 (got '$passed_rounds')"
  show "$rounds_dir"
elif grep -q -x -- '-sprt' "$rounds_dir/fastchess_args"; then
  fail "a fixed-rounds run still passed -sprt, so it would stop on a bound"
  show "$rounds_dir"
elif ! grep -q 'fixed 500 rounds' "$rounds_dir/out.txt"; then
  fail "the banner does not say the run is fixed at 500 rounds"
  show "$rounds_dir"
elif ! grep -q 'NOT a verdict' "$rounds_dir/out.txt"; then
  fail "the banner does not say a fixed-rounds run is not a verdict"
  show "$rounds_dir"
fi
fi

# 12. TC=<control> reaches the engines, and the banner says so.
#
# Two claims, asserted separately for the same reason as case 9: a banner line
# built from something other than the value passed would satisfy either one
# alone. The argv is the one that decides which games are played.
#
# The control exists because every verdict this project has taken was taken at
# one control, and a vector tuned at a short one is the class the published
# record says regresses at a longer one (S151).
if in_part 12; then
tc_dir="$(make_sandbox "$script_under_test")"
tc_status="$(TC=32+0.32 run_sandbox "$tc_dir" HEAD~1)"

if ((tc_status != 0)); then
  fail "TC=32+0.32: the script exited $tc_status"
  show "$tc_dir"
elif ! grep -q -x -- 'tc=32+0.32' "$tc_dir/fastchess_args"; then
  fail "TC=32+0.32 did not reach fastchess in the -each line"
  show "$tc_dir"
elif ! grep -qE '^tc 32\+0\.32  ' "$tc_dir/out.txt"; then
  fail "the banner does not print the time control override"
  show "$tc_dir"
fi

# The default is the thing under test as much as the override is: a mutation
# that hard-wires 32+0.32 would pass everything above.
if ! grep -q -x -- 'tc=8+0.08' "$reached_dir/fastchess_args"; then
  fail "TC unset: fastchess was not given the default 8+0.08"
  show "$reached_dir"
fi
fi

# 13. HASH=<n> reaches the engines, and the banner says so.
#
# It travels with TC and not separately: four times the clock is about four
# times the nodes a game writes, so a longer control at the default 16 MB
# quadruples the overwrites per entry that DEC-088 fixed the default to hold.
if in_part 13; then
hash_dir="$(make_sandbox "$script_under_test")"
hash_status="$(HASH=64 run_sandbox "$hash_dir" HEAD~1)"

if ((hash_status != 0)); then
  fail "HASH=64: the script exited $hash_status"
  show "$hash_dir"
elif ! grep -q -x -- 'option.Hash=64' "$hash_dir/fastchess_args"; then
  fail "HASH=64 did not reach fastchess in the -each line"
  show "$hash_dir"
elif ! grep -qE '^tc [^ ]+  hash 64  ' "$hash_dir/out.txt"; then
  fail "the banner does not print the hash override"
  show "$hash_dir"
fi

if ! grep -q -x -- 'option.Hash=16' "$reached_dir/fastchess_args"; then
  fail "HASH unset: fastchess was not given the default 16"
  show "$reached_dir"
fi
fi

# 14. CAND=<ref> plays that commit's build and not the working tree's.
#
# This is the DEC-020 class on the candidate side: a change that resolves CAND
# for the banner and still hands fastchess `build/src/chesso` prints a run that
# is attributable to a commit and plays one that is not. The `cmd=` path cannot
# see it -- the candidate is snapshotted to a random /tmp name in both modes --
# so the assertion reads the identifying line of the binary fastchess was
# handed, which survives the copy. make_sandbox's stub engines carry it.
#
# The tree is dirtied first, and that is not decoration. The dirty flag belongs
# to the working tree and the working tree is not being played, so a candidate
# line carrying `+ uncommitted changes` beside a commit would be saying the
# opposite of what the run measures -- and on a clean tree there is no flag to
# print, which would make the assertion below pass against that mutation.
#
# THE CANDIDATE IS HEAD~1 AND THE REFERENCE IS HEAD, WHICH IS THE WAY ROUND
# THAT CAN FAIL. With CAND=HEAD the candidate's sha is HEAD's sha and its
# commit date is HEAD's date, so `echo "candidate  $head_sha ..."` and
# `commit_date HEAD` both print exactly what the correct line prints and the
# case is blind to either mutant -- both were observed surviving it
# (2026-09-12 fast check over S151's harness). HEAD~1 carries a different sha
# and the forced committer date 2020-01-02, so the two claims separate.
if in_part 14; then
cand_dir="$(make_sandbox "$script_under_test")"
echo change >> "$cand_dir/tracked.txt"
cand_status="$(CAND=HEAD~1 run_sandbox "$cand_dir" HEAD)"
cand_head="$(git -C "$cand_dir" rev-parse --short HEAD)"
cand_older="$(git -C "$cand_dir" rev-parse --short HEAD~1)"
cand_head_date="$(git -C "$cand_dir" show -s --date=short --format=%cd HEAD)"

if ((cand_status != 0)); then
  fail "CAND=HEAD~1 REF=HEAD: the script exited $cand_status"
  show "$cand_dir"
elif ! grep -q -x -- "ref-build $cand_older" "$cand_dir/fastchess_engines"; then
  fail "CAND=HEAD~1: fastchess was not handed the .ref-builds binary for $cand_older"
  show "$cand_dir"
elif grep -q -x -- 'working-tree' "$cand_dir/fastchess_engines"; then
  fail "CAND=HEAD~1: fastchess was handed build/src/chesso, so the tree was played"
  show "$cand_dir"
elif ! grep -qE "^candidate  $cand_older  2020-01-02\$" "$cand_dir/out.txt"; then
  fail "CAND=HEAD~1: the candidate line is not that commit, its own date, undecorated"
  show "$cand_dir"
elif ! grep -qE "^reference  $cand_head  $cand_head_date\$" "$cand_dir/out.txt"; then
  fail "CAND=HEAD~1: the reference line does not carry HEAD's sha and its own date"
  show "$cand_dir"
elif ! grep -q -x -- "name=cand-$cand_older" "$cand_dir/fastchess_args"; then
  fail "CAND=HEAD~1: the engine is not named for the commit it holds"
  show "$cand_dir"
fi
fi

# 15. CAND resolving to REF is refused, and a dirty tree does not rescue it.
#
# Same guard as cases 4 and 6 and the same reason -- an SPRT between identical
# engines random-walks to a bound rather than returning zero -- but it has to
# ask a different question here. The working-tree guard also requires a clean
# tree, and under it this run would be played: the tree is dirty, so the
# candidate "differs" from the reference while the two binaries are one commit.
if in_part 15; then
same_dir="$(make_sandbox "$script_under_test")"
echo change >> "$same_dir/tracked.txt"
same_status="$(CAND=HEAD~1 run_sandbox "$same_dir" HEAD~1)"

if [[ -e "$same_dir/fastchess_invoked" ]]; then
  fail "CAND and REF at the same commit played a match between two identical builds"
  show "$same_dir"
elif ((same_status == 0)); then
  fail "CAND and REF at the same commit exited 0 instead of refusing"
  show "$same_dir"
elif ! grep -q 'SPRT-RUN-FAILED.*both sides are the same build' "$same_dir/out.txt"; then
  fail "CAND and REF at the same commit refused, but not with the A/A guard's message"
  show "$same_dir"
fi

# The positive control for the case above, as case 7 is for case 4: the same
# sandbox and the same two refs with AA=1, which must reach fastchess. Without
# it the refusal could be some other objection to a CAND run entirely.
same_aa_dir="$(make_sandbox "$script_under_test")"
echo change >> "$same_aa_dir/tracked.txt"
same_aa_status="$(CAND=HEAD~1 run_sandbox "$same_aa_dir" HEAD~1 1)"

if [[ ! -e "$same_aa_dir/fastchess_invoked" ]]; then
  fail "AA=1 with CAND and REF at the same commit was refused (exit $same_aa_status)"
  show "$same_aa_dir"
elif ! grep -q 'A/A CALIBRATION' "$same_aa_dir/out.txt"; then
  fail "AA=1 with CAND played the match without saying it measures the harness"
  show "$same_aa_dir"
fi
fi

# 16. A commit with no cached worktree is built, and that build is played.
#
# The branch under test is `build_ref`'s `if [[ ! -x "$binary" ]]`, which every
# case above skips. Both sides are asserted, because the function is called
# twice and a mistake on one call site is invisible from the other: the
# reference here is built from HEAD~1 and the candidate from HEAD, and each
# stub binary names the sha its build directory sat under.
if in_part 16; then
build_dir="$(make_sandbox "$script_under_test")"
unbuild_sandbox "$build_dir" ok
build_status="$(CAND=HEAD run_sandbox "$build_dir" HEAD~1)"
build_head="$(git -C "$build_dir" rev-parse --short HEAD)"
build_older="$(git -C "$build_dir" rev-parse --short HEAD~1)"

if ((build_status != 0)); then
  fail "no cached build: the script exited $build_status"
  show "$build_dir"
elif [[ ! -e "$build_dir/fastchess_invoked" ]]; then
  fail "no cached build: fastchess was never invoked"
  show "$build_dir"
elif ! grep -q -x -- "fresh-build $build_head" "$build_dir/fastchess_engines"; then
  fail "no cached build: the candidate $build_head was not built and played"
  show "$build_dir"
elif ! grep -q -x -- "fresh-build $build_older" "$build_dir/fastchess_engines"; then
  fail "no cached build: the reference $build_older was not built and played"
  show "$build_dir"
elif grep -q -x -- 'working-tree' "$build_dir/fastchess_engines"; then
  fail "no cached build: fastchess was handed build/src/chesso"
  show "$build_dir"
fi
fi

# 17. A build that fails stops the run before a game is played, on both sides.
#
# This is the case the fast check of 2026-09-12 found open, and it is not a
# hypothetical: `set -e` does not reach inside a command substitution, so a
# `cmake` that exits 1 inside `build_ref` left the function running on to
# `echo "$binary"` and the caller taking a path to a file that was never
# produced. Observed against the script as it then stood: the reference side
# reached `SPRT-RUN-DONE` with fastchess handed a non-existent binary, and the
# candidate side died at `cp` with no sentence saying what had gone wrong.
#
# Pinned to the guard's own sentence rather than the bare marker, as case 4 is
# and for the same reason: every fail() prints SPRT-RUN-FAILED, so a bare grep
# would stay green on an unrelated abort -- and on the candidate side one
# already existed.
if in_part 17; then
for side in reference candidate; do
  broken_dir="$(make_sandbox "$script_under_test")"
  unbuild_sandbox "$broken_dir" fail
  if [[ "$side" == candidate ]]; then
    broken_status="$(CAND=HEAD run_sandbox "$broken_dir" HEAD~1)"
    broken_sha="$(git -C "$broken_dir" rev-parse --short HEAD)"
  else
    broken_status="$(run_sandbox "$broken_dir" HEAD~1)"
    broken_sha="$(git -C "$broken_dir" rev-parse --short HEAD~1)"
  fi

  if [[ -e "$broken_dir/fastchess_invoked" ]]; then
    fail "$side build failed and the match was played anyway"
    show "$broken_dir"
  elif ((broken_status == 0)); then
    fail "$side build failed but the script exited 0"
    show "$broken_dir"
  elif ! grep -q "SPRT-RUN-FAILED.*building the $side $broken_sha" \
    "$broken_dir/out.txt"; then
    fail "$side build failed without naming $broken_sha in a terminal marker"
    show "$broken_dir"
  fi
  rm -rf "$broken_dir"
done
fi

# 18. Resignation is adjudicated two-sided, and the other two tokens are where
#     they were.
#
# `twosided` defaults to false in the installed fastchess, so the flag's
# absence was one-sided adjudication under a comment in rating.sh claiming the
# opposite (2026-09-10 adversarial F04). Measured before the change: 11 of 676
# decisive adjudications in self-play were one-sided (1.6 %) and 514 of 2627
# (19.6 %) in the S088 rating run, where the two sides' evaluations are on
# different scales. DEC-174 also fixes `score=400` and `movecount=3`, so both
# are asserted here: this is the line a throughput argument would move next,
# and moving it re-prices every recorded verdict.
if in_part 18; then
for token in -resign movecount=3 score=400 twosided=true; do
  if ! grep -q -x -- "$token" "$reached_dir/fastchess_args"; then
    fail "the resign adjudication did not reach fastchess as '$token'"
    show "$reached_dir"
  fi
done
fi

# 19. A cached reference whose worktree is dirty is rebuilt before it is played.
#
# `.ref-builds/<sha>` was played whenever its binary existed and nothing asked
# anything else of it. Measured over the 30 directories on this machine
# (2026-09-10 adversarial F06): one was dirty and 11 predated S104's arch flag,
# so their binaries carry no hardware popcount -- a +12.62 % nps difference by
# S104's own measurement, on the side of a match whose entire output is the
# difference between the two sides.
#
# The `cmake` stub is what makes a rebuild visible, and its absence in cases 1
# to 15 is what makes those cases evidence that a *valid* cache is not rebuilt.
if in_part 19; then
dirty_ref_dir="$(make_sandbox "$script_under_test")"
stub_cmake "$dirty_ref_dir" ok
dirty_ref_sha="$(git -C "$dirty_ref_dir" rev-parse --short HEAD~1)"
echo dirt >> "$dirty_ref_dir/.ref-builds/$dirty_ref_sha/tracked.txt"
dirty_ref_status="$(run_sandbox "$dirty_ref_dir" HEAD~1)"

if ((dirty_ref_status != 0)); then
  fail "dirty cached reference: the script exited $dirty_ref_status"
  show "$dirty_ref_dir"
elif ! grep -q -x -- "fresh-build $dirty_ref_sha" "$dirty_ref_dir/fastchess_engines"; then
  fail "dirty cached reference: $dirty_ref_sha was not rebuilt before it was played"
  show "$dirty_ref_dir"
elif grep -q -x -- "ref-build $dirty_ref_sha" "$dirty_ref_dir/fastchess_engines"; then
  fail "dirty cached reference: the stale cached binary was played"
  show "$dirty_ref_dir"
fi
fi

# 20. A cached reference whose worktree sits at another commit is rebuilt.
#
# The directory name is the only thing that said which commit was inside it,
# and nothing moves it: a hand-run `git checkout` in one of those worktrees
# leaves `.ref-builds/<sha>` holding something else entirely, and the banner,
# the PGN and the step file all still name <sha>.
if in_part 20; then
moved_ref_dir="$(make_sandbox "$script_under_test")"
stub_cmake "$moved_ref_dir" ok
moved_ref_sha="$(git -C "$moved_ref_dir" rev-parse --short HEAD~1)"
git -C "$moved_ref_dir/.ref-builds/$moved_ref_sha" checkout -q --detach \
  "$(git -C "$moved_ref_dir" rev-parse HEAD)"
moved_ref_status="$(run_sandbox "$moved_ref_dir" HEAD~1)"

if ((moved_ref_status != 0)); then
  fail "moved cached reference: the script exited $moved_ref_status"
  show "$moved_ref_dir"
elif ! grep -q -x -- "fresh-build $moved_ref_sha" "$moved_ref_dir/fastchess_engines"; then
  fail "moved cached reference: $moved_ref_sha was not rebuilt before it was played"
  show "$moved_ref_dir"
fi
fi

# 21. A cached reference configured for another instruction set is rebuilt.
#
# The candidate is whatever `build/` was last configured as and the reference
# used to be configured with bare defaults, so the two agreed by luck --
# `cmake/arch.cmake` defaults CHESSO_ARCH to `native` -- and not by check.
# CHESSO_TUNE is the same question with a sharper edge: DEC-118 calls the tune
# build "deliberately different code".
if in_part 21; then
arch_ref_dir="$(make_sandbox "$script_under_test")"
stub_cmake "$arch_ref_dir" ok
arch_ref_sha="$(git -C "$arch_ref_dir" rev-parse --short HEAD~1)"
printf 'CHESSO_ARCH:STRING=bmi2\nCHESSO_TUNE:BOOL=OFF\n' \
  > "$arch_ref_dir/.ref-builds/$arch_ref_sha/build/CMakeCache.txt"
arch_ref_status="$(run_sandbox "$arch_ref_dir" HEAD~1)"

if ((arch_ref_status != 0)); then
  fail "mis-configured cached reference: the script exited $arch_ref_status"
  show "$arch_ref_dir"
elif ! grep -q -x -- "fresh-build $arch_ref_sha" "$arch_ref_dir/fastchess_engines"; then
  fail "a cached reference built for another CHESSO_ARCH was played unrebuilt"
  show "$arch_ref_dir"
fi
fi

# 22. A cache that answers all three questions is played, and nothing is built.
#
# The negative control for 19 to 21, and the case that stops the check being
# written as "rebuild always": `cmake` is on PATH and must not run. A rebuild
# every time would be minutes per run with a cold ccache, on the one tool that
# decides whether a change ships.
if in_part 22; then
valid_ref_dir="$(make_sandbox "$script_under_test")"
stub_cmake "$valid_ref_dir" ok
valid_ref_sha="$(git -C "$valid_ref_dir" rev-parse --short HEAD~1)"
valid_ref_status="$(run_sandbox "$valid_ref_dir" HEAD~1)"

if ((valid_ref_status != 0)); then
  fail "valid cached reference: the script exited $valid_ref_status"
  show "$valid_ref_dir"
elif [[ -e "$valid_ref_dir/cmake_invoked" ]]; then
  fail "a valid cached reference was rebuilt anyway"
  show "$valid_ref_dir"
elif ! grep -q -x -- "ref-build $valid_ref_sha" "$valid_ref_dir/fastchess_engines"; then
  fail "valid cached reference: the cached binary was not the one played"
  show "$valid_ref_dir"
fi
fi

# 23. The banner prints the candidate's configuration, and the reference is
#     built with it.
#
# Both halves, because either alone is satisfied by a mutant: a banner line
# built from a constant reads right on this machine, where `native` is the
# default, and a reference configured from `build/`'s cache without the banner
# saying so leaves the reader no way to know what was compared. The second
# sandbox configures `build/` for something else so neither can be a constant.
if in_part 23; then
if ! grep -qE '^config     arch native  tune off$' "$reached_dir/out.txt"; then
  fail "the banner does not print the candidate's arch and tune"
  show "$reached_dir"
fi

config_dir="$(make_sandbox "$script_under_test")"
stub_cmake "$config_dir" ok
config_sha="$(git -C "$config_dir" rev-parse --short HEAD~1)"
printf 'CHESSO_ARCH:STRING=bmi2\nCHESSO_TUNE:BOOL=ON\n' \
  > "$config_dir/build/CMakeCache.txt"
config_status="$(run_sandbox "$config_dir" HEAD~1)"

if ((config_status != 0)); then
  fail "CHESSO_ARCH=bmi2 candidate: the script exited $config_status"
  show "$config_dir"
elif ! grep -qE '^config     arch bmi2  tune on$' "$config_dir/out.txt"; then
  fail "the banner does not read the candidate's configuration from build/CMakeCache.txt"
  show "$config_dir"
elif ! grep -q '^CHESSO_ARCH:STRING=bmi2$' \
  "$config_dir/.ref-builds/$config_sha/build/CMakeCache.txt"; then
  fail "the reference was not configured with the candidate's CHESSO_ARCH"
  show "$config_dir"
elif ! grep -q '^CHESSO_TUNE:BOOL=ON$' \
  "$config_dir/.ref-builds/$config_sha/build/CMakeCache.txt"; then
  fail "the reference was not configured with the candidate's CHESSO_TUNE"
  show "$config_dir"
fi
fi

# 24. A side whose `id name` is not the commit it was labelled with is refused.
#
# The two names on the argv -- `candidate` and `ref-<sha>` -- are the script's
# own variables, so every archived PGN's engine names were an assertion about
# what was built and not a property of what played (2026-09-10 adversarial
# F05). `rating.sh` has refused an opponent whose `id name` disagrees with the
# manifest since DEC-068; nothing did that for chesso, and DEC-020's +301 Elo
# is what the class costs. The positive control is every other case in this
# file: the stub engines answer the sha they were made for and all of them
# play.
if in_part 24; then
wrongid_dir="$(make_sandbox "$script_under_test")"
stub_engine "$wrongid_dir/build/src/chesso" deadbee working-tree
wrongid_status="$(run_sandbox "$wrongid_dir" HEAD~1)"
wrongid_head="$(git -C "$wrongid_dir" rev-parse --short HEAD)"

if [[ -e "$wrongid_dir/fastchess_invoked" ]]; then
  fail "a candidate answering another commit's sha was played anyway"
  show "$wrongid_dir"
elif ((wrongid_status == 0)); then
  fail "a candidate answering another commit's sha exited 0 instead of refusing"
  show "$wrongid_dir"
elif ! grep -q "SPRT-RUN-FAILED.*deadbee" "$wrongid_dir/out.txt"; then
  fail "the refusal does not name what the binary said it was"
  show "$wrongid_dir"
elif ! grep -q "$wrongid_head" "$wrongid_dir/out.txt"; then
  fail "the refusal does not name the sha the run labelled that side with"
  show "$wrongid_dir"
fi

# An engine built before S212 answers the bare literal `id name Chesso`, and
# that has to keep playing: every commit the reference mechanism exists to
# reach is one of them, and refusing would make `REF=<any older sha>`
# unrunnable. It plays, and the run says the check did not happen.
oldid_dir="$(make_sandbox "$script_under_test")"
oldid_sha="$(git -C "$oldid_dir" rev-parse --short HEAD~1)"
printf '#!/bin/sh\nprintf "id name Chesso\\nuciok\\n"\necho ref-build %s\nexit 0\n' \
  "$oldid_sha" > "$oldid_dir/.ref-builds/$oldid_sha/build/src/chesso"
chmod +x "$oldid_dir/.ref-builds/$oldid_sha/build/src/chesso"
oldid_status="$(run_sandbox "$oldid_dir" HEAD~1)"

if ((oldid_status != 0)); then
  fail "a reference predating the build stamp was refused (exit $oldid_status)"
  show "$oldid_dir"
elif ! grep -q 'no build stamp' "$oldid_dir/out.txt"; then
  fail "a reference predating the build stamp played without saying so"
  show "$oldid_dir"
fi
fi

# 25. A game ending by crash or disconnect voids the run.
#
# The census counted crashes and disconnects and never voided on them, where
# `rating.sh` prints RATING-RUN-INVALID and exits 1 (2026-09-10 adversarial
# F31). The stated justification -- "both sides here are chesso" -- covers a
# time forfeit, which is a real game result costing both sides about equally,
# and does not extend to a crash: only one side carries the change under test.
#
# The terminal marker is the other half and it is not decoration. Every watcher
# of a detached run breaks on SPRT-RUN-(DONE|FAILED) and on nothing else
# (DEC-061, AGENTS.md WATCHERS), so a void that printed INVALID and stopped
# would leave the watcher spinning to its ceiling -- the S167 and S177 class,
# reintroduced by the fix for a different finding.
if in_part 25; then
crash_dir="$(make_sandbox "$script_under_test")"
cat > "$crash_dir/stub_pgn" << 'PGN'
[Result "1-0"]
[Termination "adjudication"]

1. e4 e5 1-0

[Result "0-1"]
[Termination "disconnect"]

1. e4 0-1
PGN
crash_status="$(run_sandbox "$crash_dir" HEAD~1)"

if [[ ! -e "$crash_dir/fastchess_invoked" ]]; then
  fail "the crash case never reached fastchess, so it proves nothing"
  show "$crash_dir"
elif ((crash_status == 0)); then
  fail "a run with a disconnect termination exited 0"
  show "$crash_dir"
elif ! grep -q 'SPRT-RUN-INVALID' "$crash_dir/out.txt"; then
  fail "a run with a disconnect termination did not print SPRT-RUN-INVALID"
  show "$crash_dir"
elif [[ "$(tail -1 "$crash_dir/out.txt")" != SPRT-RUN-FAILED* ]]; then
  fail "the voided run does not end on a terminal marker a watcher breaks on"
  show "$crash_dir"
fi

# The negative control, and it is what stops the case above passing for the
# wrong reason: the same stub writing the same shape of PGN with nothing
# unexpected in it has to reach SPRT-RUN-DONE.
census_dir="$(make_sandbox "$script_under_test")"
cat > "$census_dir/stub_pgn" << 'PGN'
[Result "1-0"]
[Termination "adjudication"]

1. e4 e5 1-0

[Result "0-1"]
[Termination "time forfeit"]

1. e4 0-1
PGN
census_status="$(run_sandbox "$census_dir" HEAD~1)"

if ((census_status != 0)); then
  fail "a run whose PGN holds only expected terminations exited $census_status"
  show "$census_dir"
elif grep -q 'SPRT-RUN-INVALID' "$census_dir/out.txt"; then
  fail "a normal PGN was voided; the crash case proves nothing"
  show "$census_dir"
elif [[ "$(tail -1 "$census_dir/out.txt")" != SPRT-RUN-DONE* ]]; then
  fail "a completed run does not end on SPRT-RUN-DONE"
  show "$census_dir"
fi
fi

# 26. The busy guard reads the machine's load and not `ps`'s lifetime averages.
#
# Static, because the quantity is the machine's own and there is nothing to
# stub: `/proc/loadavg` is a kernel file. `ps -A -o %cpu=` sums each process's
# average over its whole lifetime, which on this machine read 255 against a
# one-minute load average of 0.79 -- 3.2x over the warning threshold, so the
# guard fired on every run and carried no information (2026-09-10 adversarial
# F32). Comments are filtered out because the replacement's comment names the
# old form on purpose, exactly as tests/test_rating_script.sh case 5 does.
if in_part 26; then
if grep -v '^[[:space:]]*#' "$script_under_test" | grep -q 'ps -A -o %cpu='; then
  fail "the busy guard still sums ps lifetime percentages"
fi
if ! grep -q '/proc/loadavg' "$script_under_test"; then
  fail "the busy guard does not read the one-minute load average"
fi
fi

# 27. A working-tree candidate on a dirty tree is named by HEAD and the blob of
#     the diff it played, and that diff is saved beside the run's outputs.
#
# S055's run read `Results of candidate vs ref-4a7e8ce`, and no DEC-220 block
# can name a candidate whose log carries no sha (S256). The name is now
# `cand-<HEAD>+<12 hex>`, the hex being the start of `git hash-object` of the
# saved diff, so a committed copy of that diff is found by its blob id. Three
# claims, each checked against the artefact rather than the banner: fastchess
# is handed the name, the file hashes to it, and the file applied to HEAD
# rebuilds the tree that was played -- an untracked source included, because
# src/CMakeLists.txt globs `*.cpp` and an untracked file is in the build.
if in_part 27; then
wt_dir="$(make_sandbox "$script_under_test")"
echo change >> "$wt_dir/src/engine.cpp"
echo "int untracked_source = 1;" > "$wt_dir/src/untracked_source.cpp"
wt_head="$(git -C "$wt_dir" rev-parse --short HEAD)"
stub_engine "$wt_dir/build/src/chesso" "$wt_head-dirty" working-tree
wt_status="$(run_sandbox "$wt_dir")"
wt_name="$(grep -E '^name=cand-' "$wt_dir/fastchess_args" | head -1 || true)"
wt_hex="${wt_name#name=cand-"$wt_head"+}"
wt_diff="$wt_dir/out/candidate.diff"

if ((wt_status != 0)); then
  fail "dirty working tree: the script exited $wt_status"
  show "$wt_dir"
elif ! [[ "$wt_name" =~ ^name=cand-$wt_head\+[0-9a-f]{12}$ ]]; then
  fail "dirty working tree: the engine is not named cand-$wt_head+<12 hex>, got [$wt_name]"
  show "$wt_dir"
elif [[ ! -s "$wt_diff" ]]; then
  fail "dirty working tree: no diff saved at $wt_diff"
  show "$wt_dir"
elif [[ "$(git hash-object --no-filters "$wt_diff")" != "$wt_hex"* ]]; then
  fail "dirty working tree: $wt_diff does not hash to the name's $wt_hex"
  show "$wt_dir"
elif ! grep -qF "$wt_diff" "$wt_dir/out.txt"; then
  fail "dirty working tree: the banner does not say where the diff is"
  show "$wt_dir"
elif git -C "$wt_dir" ls-files --error-unmatch src/untracked_source.cpp > /dev/null 2>&1; then
  fail "dirty working tree: taking the diff staged a file in the real index"
  show "$wt_dir"
else
  # The extract has no .git, and `git apply` run inside a checkout takes the
  # diff's paths from that checkout's top and skips those outside the current
  # directory -- every one, here -- so the extract is shown to be outside every
  # checkout and the diff is applied under the same ceiling (S416).
  wt_apply="$(mktemp -d "${TMPDIR:-/tmp}/chesso-fastchess-apply.XXXXXX")"
  git -C "$wt_dir" archive HEAD | tar -x -C "$wt_apply"
  wt_ceiling="$(ceiling_above "$wt_apply")"
  wt_found="$(repository_from "$wt_apply" "$wt_ceiling")"
  if [[ -n "$wt_found" ]]; then
    fail "dirty working tree: the extract the diff is applied in is inside a git checkout, git finds $wt_found from $wt_apply"
  elif ! (cd "$wt_apply" && GIT_CEILING_DIRECTORIES="$wt_ceiling" git apply --binary "$wt_diff") > "$wt_apply.err" 2>&1; then
    fail "dirty working tree: the saved diff does not apply to HEAD: $(cat "$wt_apply.err")"
  elif ! cmp -s "$wt_apply/src/engine.cpp" "$wt_dir/src/engine.cpp"; then
    fail "dirty working tree: the saved diff does not rebuild the tracked change"
  elif ! cmp -s "$wt_apply/src/untracked_source.cpp" "$wt_dir/src/untracked_source.cpp"; then
    fail "dirty working tree: the saved diff leaves out an untracked source file"
  fi
  rm -rf "$wt_apply" "$wt_apply.err"
fi
fi

# 28. A working-tree candidate on a clean tree is HEAD, and is named for it.
#     No diff is saved: there is none, and an empty file would claim one.
if in_part 28; then
clean_wt_dir="$(make_sandbox "$script_under_test")"
clean_wt_status="$(run_sandbox "$clean_wt_dir" HEAD~1)"
clean_wt_head="$(git -C "$clean_wt_dir" rev-parse --short HEAD)"

if ((clean_wt_status != 0)); then
  fail "clean working tree: the script exited $clean_wt_status"
  show "$clean_wt_dir"
elif ! grep -q -x -- "name=cand-$clean_wt_head" "$clean_wt_dir/fastchess_args"; then
  fail "clean working tree: the engine is not named cand-$clean_wt_head"
  show "$clean_wt_dir"
elif [[ -e "$clean_wt_dir/out/candidate.diff" ]]; then
  fail "clean working tree: a diff was saved for a tree with nothing uncommitted"
  show "$clean_wt_dir"
fi
fi

# 29. A tree changed only by an untracked source is dirty, and is named and
#     saved as one. src/CMakeLists.txt globs `*.cpp`, so the file is in the
#     binary; `git diff --quiet HEAD` cannot see it and once named this run
#     `cand-<HEAD>` -- a sha that is not what played (S256 fast check).
if in_part 29; then
untracked_dir="$(make_sandbox "$script_under_test")"
echo "int only_untracked = 1;" > "$untracked_dir/src/untracked_source.cpp"
untracked_head="$(git -C "$untracked_dir" rev-parse --short HEAD)"
# Rebuilt after the file, as case 48 requires; the stamp's test does not see
# an untracked file, so it stays clean.
stub_engine "$untracked_dir/build/src/chesso" "$untracked_head" working-tree
untracked_status="$(run_sandbox "$untracked_dir")"

if ((untracked_status != 0)); then
  fail "untracked-only tree: the script exited $untracked_status"
  show "$untracked_dir"
elif ! grep -qE "^name=cand-$untracked_head\+[0-9a-f]{12}\$" "$untracked_dir/fastchess_args"; then
  fail "untracked-only tree: the engine is not named cand-$untracked_head+<12 hex>"
  show "$untracked_dir"
elif ! grep -q 'src/untracked_source.cpp' "$untracked_dir/out/candidate.diff" 2> /dev/null; then
  fail "untracked-only tree: the saved diff does not carry the untracked source"
  show "$untracked_dir"
fi
fi

# 30. BARE_FEN=1 plays both sides through a snapshot of the relay.
#
# The relay in the sandbox is one comment line, untracked, so its blob is not
# HEAD's and the banner must say so. RELAY_PYTHON is a stub that answers the
# import probe with a version only it prints, records the file it was handed
# and the first line of that file, and then runs the rest of its arguments --
# the binary -- the way the real relay starts the engine. So fastchess_engines
# says which binary each side ran through it, and relay_calls says what ran
# them: the identity probe and the stub fastchess, two each. Each record says
# whether python was asked for isolated mode, `-I`: without it python puts the
# script's own directory, and PYTHONPATH, ahead of python-chess, so a
# `chess.py` beside the snapshot would be what the relay imports. It also
# records the notes file it was told of, and with a third argument writes one
# note there, as the relay does for a line it passes unchanged.
relay_stub()
{
  local tmp="$1" probe_status="$2" write_note="${3:-}"
  mkdir -p "$tmp/tools"
  printf '# S272 smoke relay\n' > "$tmp/tools/bare_fen_relay.py"
  cat > "$tmp/stub/relay_python" << STUB
#!/bin/sh
here="\$(dirname "\$0")/.."
isolated=no
if [ "\$1" = "-I" ]; then
  isolated=yes
  shift
fi
if [ "\$1" = "-c" ]; then
  echo "probe isolated=\$isolated" >> "\$here/relay_probe"
  echo 9.9.9-stub
  exit $probe_status
fi
printf '%s %s %s\n' "\$isolated" "\$1" "\$(head -1 "\$1")" >> "\$here/relay_calls"
echo "[\${BARE_FEN_RELAY_NOTES:-}]" >> "\$here/relay_env"
if [ -n "$write_note" ] && [ -n "\${BARE_FEN_RELAY_NOTES:-}" ]; then
  echo "bare_fen_relay: passed unchanged (stub)" >> "\$BARE_FEN_RELAY_NOTES"
fi
shift
exec "\$@"
STUB
  chmod +x "$tmp/stub/relay_python"
}

if in_part 30; then
relay_dir="$(make_sandbox "$script_under_test")"
relay_stub "$relay_dir" 0
# A notes file left by an earlier run in the same OUT: emptied at the start,
# or this run would be voided for a note it never wrote.
mkdir -p "$relay_dir/out"
echo "bare_fen_relay: passed unchanged (a stale note)" > "$relay_dir/out/relay_notes.txt"
relay_status="$(BARE_FEN=1 RELAY_PYTHON="$relay_dir/stub/relay_python" run_sandbox "$relay_dir" HEAD~1)"
relay_ref="$(git -C "$relay_dir" rev-parse --short HEAD~1)"
# The script names the reference under `git rev-parse --show-toplevel`, which
# prints the sandbox's physical path with single slashes, while `mktemp` spells
# the sandbox as TMPDIR is spelled: through a link, the link; under a TMPDIR
# ending in a slash or holding two, with two. So the reference is expected
# under the physical path as `pwd -P` prints it, derived apart from git (S418),
# less the second of two leading slashes, which `pwd -P` keeps and git does not.
# Since S363 the relay plays the reference's snapshot in OUT, byte-equal to it.
relay_top="$(cd "$relay_dir" && pwd -P)"
[[ "$relay_top" == //* && "$relay_top" != ///* ]] && relay_top="${relay_top#/}"
relay_blob="$(git -C "$relay_dir" hash-object --no-filters "$relay_dir/tools/bare_fen_relay.py")"
relay_snap="$(head -1 "$relay_dir/relay_calls" 2> /dev/null | cut -d' ' -f2)"
relay_ref_snap="$(sed -n 's|^args=-I [^ ]* \([^ ]*/out/chesso-reference\.[A-Za-z0-9]*\)$|\1|p' "$relay_dir/fastchess_args" 2> /dev/null)"

if ((relay_status != 0)); then
  fail "BARE_FEN=1: the script exited $relay_status"
  show "$relay_dir"
elif [[ "$(grep -c -x -- "cmd=$relay_dir/stub/relay_python" "$relay_dir/fastchess_args")" != 2 ]]; then
  fail "BARE_FEN=1: fastchess was not handed RELAY_PYTHON as both sides' cmd="
  show "$relay_dir"
elif ! grep -qE "^args=-I $relay_snap [^ ]*/chesso-candidate\.[A-Za-z0-9]+\$" "$relay_dir/fastchess_args" \
  || ! grep -q -x -- "args=-I $relay_snap $relay_ref_snap" "$relay_dir/fastchess_args" \
  || ! cmp -s "$relay_ref_snap" "$relay_top/.ref-builds/$relay_ref/build/src/chesso"; then
  fail "BARE_FEN=1: the args= are not -I, the relay snapshot and each side's own binary"
  show "$relay_dir"
elif ! grep -q -x -- 'working-tree' "$relay_dir/fastchess_engines" \
  || ! grep -q -x -- "ref-build $relay_ref" "$relay_dir/fastchess_engines"; then
  fail "BARE_FEN=1: the binaries run through the relay are not the candidate's and the reference's"
  show "$relay_dir"
elif [[ "$(grep -c -x -- "yes $relay_snap # S272 smoke relay" "$relay_dir/relay_calls")" != 4 ]] \
  || [[ "$(wc -l < "$relay_dir/relay_calls" | tr -d ' ')" != 4 ]]; then
  fail "BARE_FEN=1: expected four isolated (-I) launches of one snapshot of the tree's relay, two probes and two sides"
  show "$relay_dir"
elif [[ "$(cat "$relay_dir/relay_probe" 2> /dev/null)" != "probe isolated=yes" ]]; then
  fail "BARE_FEN=1: the python-chess import probe did not run once, isolated (-I)"
  show "$relay_dir"
elif [[ "$(basename "$relay_snap")" != bare_fen_relay.py ]] \
  || [[ ! "$(basename "$(dirname "$relay_snap")")" =~ ^chesso-relay\.[A-Za-z0-9]+$ ]]; then
  fail "BARE_FEN=1: the snapshot [$relay_snap] is not bare_fen_relay.py in a chesso-relay.* directory of its own"
  show "$relay_dir"
elif [[ "$relay_snap" == "$relay_dir/tools/bare_fen_relay.py" || -e "$(dirname "$relay_snap")" ]]; then
  fail "BARE_FEN=1: the relay was run from the tree, or its directory [$(dirname "$relay_snap")] outlived the run"
  show "$relay_dir"
elif ! grep -qE "^relay      bare FEN each move, both sides: tools/bare_fen_relay.py blob ${relay_blob:0:12} \(NOT HEAD's" "$relay_dir/out.txt" \
  || ! grep -qE "python-chess 9\.9\.9-stub\$" "$relay_dir/out.txt" \
  || ! grep -q -x -- "           notes to $relay_dir/out/relay_notes.txt" "$relay_dir/out.txt"; then
  fail "BARE_FEN=1: the banner does not print the relay's blob, that it is not HEAD's, the python-chess version and the notes file"
  show "$relay_dir"
elif ! grep -qE '^chesso fast [0-9_]+ srand=[0-9]+ bare-fen$' "$relay_dir/fastchess_args"; then
  fail "BARE_FEN=1: the PGN event does not say bare-fen"
  show "$relay_dir"
elif [[ "$(grep -c -x -- "\[$relay_dir/out/relay_notes.txt\]" "$relay_dir/relay_env")" != 4 ]]; then
  fail "BARE_FEN=1: the probes and the sides were not told to note into the run's relay_notes.txt"
  show "$relay_dir"
elif ! grep -q -x -- 'relay     0 position line(s) passed unrewritten' "$relay_dir/out.txt"; then
  fail "BARE_FEN=1: the census does not count the relay's notes"
  show "$relay_dir"
fi
# A relative RELAY_PYTHON plays too: fastchess runs in OUT since S363, so the
# script hands it the absolute path.
rm -rf "$relay_dir/out" "$relay_dir/fastchess_engines"
relay_status="$(BARE_FEN=1 RELAY_PYTHON=stub/relay_python run_sandbox "$relay_dir" HEAD~1)"
if ((relay_status != 0)) || [[ "$(grep -c -x -- "cmd=$relay_dir/stub/relay_python" "$relay_dir/fastchess_args")" != 2 ]] \
  || ! grep -q -x -- 'working-tree' "$relay_dir/fastchess_engines"; then
  fail "BARE_FEN=1, RELAY_PYTHON relative: fastchess was not handed the python's absolute path, or the side did not run (exit $relay_status)"
  show "$relay_dir"
fi

# Unset, it is the run every verdict before S272 was taken with.
if grep -q '^args=' "$reached_dir/fastchess_args" \
  || grep -q 'bare-fen' "$reached_dir/fastchess_args" \
  || grep -q '^relay ' "$reached_dir/out.txt"; then
  fail "BARE_FEN unset: a relay reached fastchess, the event or the banner"
  show "$reached_dir"
fi
fi

# 31. A python without python-chess, or a BARE_FEN other than 1, stops the run
#     before fastchess.
if in_part 31; then
nochess_dir="$(make_sandbox "$script_under_test")"
relay_stub "$nochess_dir" 1
nochess_status="$(BARE_FEN=1 RELAY_PYTHON="$nochess_dir/stub/relay_python" run_sandbox "$nochess_dir" HEAD~1)"
if ((nochess_status == 0)) || [[ -e "$nochess_dir/fastchess_invoked" ]]; then
  fail "BARE_FEN=1 with no python-chess: the run went on (exit $nochess_status)"
  show "$nochess_dir"
elif ! grep -q "^SPRT-RUN-FAILED: BARE_FEN=1 but .* cannot import python-chess" "$nochess_dir/out.txt"; then
  fail "BARE_FEN=1 with no python-chess: no marker naming the missing import"
  show "$nochess_dir"
fi

badfen_dir="$(make_sandbox "$script_under_test")"
badfen_status="$(BARE_FEN=yes run_sandbox "$badfen_dir" HEAD~1)"
if ((badfen_status == 0)) || [[ -e "$badfen_dir/fastchess_invoked" ]]; then
  fail "BARE_FEN=yes: the run went on (exit $badfen_status)"
  show "$badfen_dir"
elif ! grep -q "^SPRT-RUN-FAILED: BARE_FEN must be 1 or unset, got 'yes'" "$badfen_dir/out.txt"; then
  fail "BARE_FEN=yes: no marker naming the bad value"
  show "$badfen_dir"
fi

# The stub notes once per launch, and all four -- two probes, two sides --
# run with the notes file set, so four notes.
noted_dir="$(make_sandbox "$script_under_test")"
relay_stub "$noted_dir" 0 note
noted_status="$(BARE_FEN=1 RELAY_PYTHON="$noted_dir/stub/relay_python" run_sandbox "$noted_dir" HEAD~1)"
if ((noted_status == 0)); then
  fail "BARE_FEN=1 with a noted position: the run was not voided"
  show "$noted_dir"
elif ! grep -q '^SPRT-RUN-INVALID: 4 position line(s) reached an engine unrewritten' "$noted_dir/out.txt" \
  || [[ "$(tail -1 "$noted_dir/out.txt")" != "SPRT-RUN-FAILED: the run is void: the relay passed 4 position line(s) unchanged" ]]; then
  fail "BARE_FEN=1 with a noted position: no SPRT-RUN-INVALID, or the last line is not the failure marker"
  show "$noted_dir"
fi
fi

# 32. The banner says, per side, whether that build pads branches.
#
# cmake/arch.cmake records CHESSO_BRANCH_PAD as an internal cache entry from
# S273 on; a commit before that records nothing and never padded, and the
# padding alone moved single-process timings 1.5 to 3 % on the workstation, so
# two sides that differ in it differ by the build and not only by the commit.
# Four sandboxes, so that neither a constant nor one cache read for both sides
# passes: every sandbox above records nothing and reads unpadded twice; a
# padded working tree against a reference with no record; a working tree
# recorded OFF against a reference recorded ON; and a CAND run, whose
# candidate is read from its own worktree and not from build/.
if in_part 32; then
unrecorded="off (unrecorded: before S273)"
if ! grep -qxF "padding    cand $unrecorded  ref $unrecorded" "$reached_dir/out.txt"; then
  fail "no record on either side: the banner does not print both sides unpadded"
  show "$reached_dir"
fi

pad_dir="$(make_sandbox "$script_under_test")"
echo 'CHESSO_BRANCH_PAD:INTERNAL=ON' >> "$pad_dir/build/CMakeCache.txt"
pad_status="$(run_sandbox "$pad_dir" HEAD~1)"
if ((pad_status != 0)); then
  fail "padded candidate: the script exited $pad_status"
  show "$pad_dir"
elif ! grep -qxF "padding    cand on  ref $unrecorded" "$pad_dir/out.txt"; then
  fail "padded candidate against an unrecorded reference: the banner does not say so"
  show "$pad_dir"
fi

pad_ref_dir="$(make_sandbox "$script_under_test")"
pad_ref_sha="$(git -C "$pad_ref_dir" rev-parse --short HEAD~1)"
echo 'CHESSO_BRANCH_PAD:INTERNAL=OFF' >> "$pad_ref_dir/build/CMakeCache.txt"
echo 'CHESSO_BRANCH_PAD:INTERNAL=ON' \
  >> "$pad_ref_dir/.ref-builds/$pad_ref_sha/build/CMakeCache.txt"
pad_ref_status="$(run_sandbox "$pad_ref_dir" HEAD~1)"
if ((pad_ref_status != 0)); then
  fail "padded reference: the script exited $pad_ref_status"
  show "$pad_ref_dir"
elif ! grep -qxF "padding    cand off  ref on" "$pad_ref_dir/out.txt"; then
  fail "candidate recorded OFF against a padded reference: the banner does not say so"
  show "$pad_ref_dir"
fi

pad_cand_dir="$(make_sandbox "$script_under_test")"
pad_cand_sha="$(git -C "$pad_cand_dir" rev-parse --short HEAD)"
echo 'CHESSO_BRANCH_PAD:INTERNAL=OFF' >> "$pad_cand_dir/build/CMakeCache.txt"
echo 'CHESSO_BRANCH_PAD:INTERNAL=ON' \
  >> "$pad_cand_dir/.ref-builds/$pad_cand_sha/build/CMakeCache.txt"
pad_cand_status="$(CAND=HEAD run_sandbox "$pad_cand_dir" HEAD~1)"
if ((pad_cand_status != 0)); then
  fail "padded CAND: the script exited $pad_cand_status"
  show "$pad_cand_dir"
elif ! grep -qxF "padding    cand on  ref $unrecorded" "$pad_cand_dir/out.txt"; then
  fail "CAND run: the candidate's padding is not read from its own worktree"
  show "$pad_cand_dir"
fi
fi

# 33. SPRT_BOUNDS is the pair the run plays, and the banner prints it.
#
# At 4e6ca63 the mode argument fixed the pair -- the bare form {0, 5} at 0.05,
# --fast {0, 10} at 0.10 -- and nothing read SPRT_BOUNDS, so passing a
# pre-registration's pair played {0, 5} under its name (DEC-289). The pair
# here is no mode's, with elo0 negative and alpha apart from beta, so neither
# a hard-wired mode pair nor two swapped fields pass. Argv and banner both, for
# case 9's reason. The bare form's cap stays: only SPRT_ROUNDS moves it. Red
# at 4e6ca63, whose argv carries elo0=0 elo1=5.
if in_part 33; then
env_bounds="elo0=-3 elo1=7 alpha=0.04 beta=0.06"
env_bounds_dir="$(make_sandbox "$script_under_test")"
env_bounds_status="$(SMOKE_MODE= SPRT_BOUNDS="$env_bounds" run_sandbox "$env_bounds_dir" HEAD~1)"
env_bounds_sprt="$(grep -A5 -x -- '-sprt' "$env_bounds_dir/fastchess_args")"
env_bounds_rounds="$(grep -A1 -x -- '-rounds' "$env_bounds_dir/fastchess_args" | tail -1)"

if ((env_bounds_status != 0)); then
  fail "SPRT_BOUNDS: the script exited $env_bounds_status"
  show "$env_bounds_dir"
elif [[ "$env_bounds_sprt" != "$(printf '%s\n' -sprt elo0=-3 elo1=7 alpha=0.04 beta=0.06 model=normalized)" ]]; then
  fail "SPRT_BOUNDS: fastchess was not handed -sprt $env_bounds model=normalized"
  show "$env_bounds_dir"
elif [[ "$env_bounds_rounds" != 20000 ]]; then
  fail "SPRT_BOUNDS alone: the bare form's 20000 rounds did not stay (got '$env_bounds_rounds')"
  show "$env_bounds_dir"
elif ! grep -qxF "bounds     $env_bounds" "$env_bounds_dir/out.txt"; then
  fail "SPRT_BOUNDS: the banner's bounds line is not the pair the run plays"
  show "$env_bounds_dir"
elif grep -q '^cap ' "$env_bounds_dir/out.txt"; then
  fail "SPRT_BOUNDS alone: the banner prints a cap line with SPRT_ROUNDS unset"
  show "$env_bounds_dir"
elif ! grep -qE '^chesso env [0-9]{8}_[0-9]{6} srand=[0-9]+$' "$env_bounds_dir/fastchess_args"; then
  fail "SPRT_BOUNDS: the PGN event does not tag the run env"
  show "$env_bounds_dir"
elif [[ "$(tail -1 "$env_bounds_dir/out.txt")" != "SPRT-RUN-DONE env $env_bounds_dir/out" ]]; then
  fail "SPRT_BOUNDS: the done marker does not tag the run env"
  show "$env_bounds_dir"
fi
fi

# 34. SPRT_ROUNDS caps the SPRT and keeps it, and the banner prints the cap.
#
# ROUNDS is the other way to move the cap, and it empties the SPRT by design
# (case 11, S198), so before S284 the only cap that kept one was the mode's --
# 20000 rounds, about 75 h at S283's control (DEC-289). 777 rounds and 1554
# games are numbers no mode carries, so neither half of the cap line can come
# from a constant. Red at 4e6ca63, whose argv carries -rounds 20000.
if in_part 34; then
env_cap_dir="$(make_sandbox "$script_under_test")"
env_cap_status="$(SMOKE_MODE= SPRT_ROUNDS=777 run_sandbox "$env_cap_dir" HEAD~1)"
env_cap_sprt="$(grep -A5 -x -- '-sprt' "$env_cap_dir/fastchess_args")"
env_cap_rounds="$(grep -A1 -x -- '-rounds' "$env_cap_dir/fastchess_args" | tail -1)"

if ((env_cap_status != 0)); then
  fail "SPRT_ROUNDS=777: the script exited $env_cap_status"
  show "$env_cap_dir"
elif [[ "$env_cap_rounds" != 777 ]]; then
  fail "SPRT_ROUNDS=777 did not reach fastchess as -rounds 777 (got '$env_cap_rounds')"
  show "$env_cap_dir"
elif [[ "$env_cap_sprt" != "$(printf '%s\n' -sprt elo0=0 elo1=5 alpha=0.05 beta=0.05 model=normalized)" ]]; then
  fail "SPRT_ROUNDS alone: fastchess was not handed the bare form's SPRT beside the cap"
  show "$env_cap_dir"
elif ! grep -qxF "bounds     elo0=0 elo1=5 alpha=0.05 beta=0.05" "$env_cap_dir/out.txt"; then
  fail "SPRT_ROUNDS alone: the banner's bounds line is not the bare form's pair"
  show "$env_cap_dir"
elif ! grep -q '^cap        777 rounds, 1554 games' "$env_cap_dir/out.txt"; then
  fail "SPRT_ROUNDS=777: the banner does not print the cap as 777 rounds, 1554 games"
  show "$env_cap_dir"
elif ! grep -qE '^chesso env [0-9]{8}_[0-9]{6} srand=[0-9]+$' "$env_cap_dir/fastchess_args"; then
  fail "SPRT_ROUNDS: the PGN event does not tag the run env"
  show "$env_cap_dir"
fi
fi

# 35. Both, in the shape S283's script launches them: a commit candidate, a
#     reference, the longer control and its hash beside the pair and the cap.
#
# The pair is --fast's {0, 10} with alpha and beta at 0.05 and not --fast's
# 0.10, so a run that fell back to the mode would show it. Red at 4e6ca63,
# whose argv carries elo0=0 elo1=5 and -rounds 20000.
if in_part 35; then
s283_dir="$(make_sandbox "$script_under_test")"
s283_status="$(CAND=HEAD TC=32+0.32 HASH=64 SMOKE_MODE= \
  SPRT_BOUNDS="elo0=0 elo1=10 alpha=0.05 beta=0.05" SPRT_ROUNDS=5250 \
  run_sandbox "$s283_dir" HEAD~1)"
s283_head="$(git -C "$s283_dir" rev-parse --short HEAD)"
s283_sprt="$(grep -A5 -x -- '-sprt' "$s283_dir/fastchess_args")"
s283_rounds="$(grep -A1 -x -- '-rounds' "$s283_dir/fastchess_args" | tail -1)"

if ((s283_status != 0)); then
  fail "S283's shape: the script exited $s283_status"
  show "$s283_dir"
elif [[ "$s283_sprt" != "$(printf '%s\n' -sprt elo0=0 elo1=10 alpha=0.05 beta=0.05 model=normalized)" ]]; then
  fail "S283's shape: fastchess was not handed -sprt elo0=0 elo1=10 alpha=0.05 beta=0.05"
  show "$s283_dir"
elif [[ "$s283_rounds" != 5250 ]]; then
  fail "S283's shape: fastchess was not handed -rounds 5250 (got '$s283_rounds')"
  show "$s283_dir"
elif ! grep -q -x -- 'tc=32+0.32' "$s283_dir/fastchess_args" \
  || ! grep -q -x -- 'option.Hash=64' "$s283_dir/fastchess_args" \
  || ! grep -q -x -- "name=cand-$s283_head" "$s283_dir/fastchess_args"; then
  fail "S283's shape: the control, the hash or the commit candidate did not reach fastchess"
  show "$s283_dir"
elif ! grep -qxF "bounds     elo0=0 elo1=10 alpha=0.05 beta=0.05" "$s283_dir/out.txt" \
  || ! grep -q '^cap        5250 rounds, 10500 games' "$s283_dir/out.txt"; then
  fail "S283's shape: the banner does not print the pair and the cap of 5250 rounds, 10500 games"
  show "$s283_dir"
fi
fi

# 36 to 39. What is refused, before fastchess and before the output directory.
#
# One sandbox for every row: a refusal plays nothing and writes nothing, and
# the two things a row that is wrongly played leaves behind are cleared before
# the next. REF=HEAD~1 on the sandbox's clean tree, so a row the script fails
# to refuse is played rather than stopped by the A/A guard -- which is what
# makes every row red at 4e6ca63, where nothing reads either name and each one
# plays. The marker is pinned to its opening words, as case 4 pins the guard's,
# because every fail() prints SPRT-RUN-FAILED.
#
# Arguments: a label, the mode (empty for none), ROUNDS, SPRT_BOUNDS,
# SPRT_ROUNDS, and the words the marker opens with.
if in_part 36 || in_part 37 || in_part 38 || in_part 39; then
refusal_dir="$(make_sandbox "$script_under_test")"
env_pair="elo0=0 elo1=10 alpha=0.05 beta=0.05"
fi

expect_refusal()
{
  local label="$1" mode="$2" rounds="$3" bounds="$4" cap="$5" says="$6"
  local status

  rm -rf "$refusal_dir/out" "$refusal_dir/fastchess_invoked"
  status="$(SMOKE_MODE="$mode" SPRT_BOUNDS="$bounds" SPRT_ROUNDS="$cap" \
    run_sandbox "$refusal_dir" HEAD~1 "" "" "$rounds")"

  if [[ -e "$refusal_dir/fastchess_invoked" ]]; then
    fail "$label: the run was played instead of refused"
    show "$refusal_dir"
  elif ((status == 0)); then
    fail "$label: the script exited 0 instead of refusing"
    show "$refusal_dir"
  elif ! grep -qF "SPRT-RUN-FAILED: $says" "$refusal_dir/out.txt"; then
    fail "$label: refused, but the marker does not open with '$says'"
    show "$refusal_dir"
  elif [[ -e "$refusal_dir/out" ]]; then
    fail "$label: the refused run made its output directory anyway"
    show "$refusal_dir"
  fi
}

# 36. Beside a mode argument. --fast and --nonreg each carry a pair and a cap
#     of their own, so a run naming a mode and the environment says two things.
if in_part 36; then
expect_refusal "SPRT_BOUNDS --fast" --fast "" "$env_pair" "" \
  "SPRT_BOUNDS beside --fast is refused"
expect_refusal "SPRT_BOUNDS --nonreg" --nonreg "" "$env_pair" "" \
  "SPRT_BOUNDS beside --nonreg is refused"
expect_refusal "SPRT_ROUNDS --fast" --fast "" "" 5250 \
  "SPRT_ROUNDS beside --fast is refused"
expect_refusal "SPRT_ROUNDS --nonreg" --nonreg "" "" 5250 \
  "SPRT_ROUNDS beside --nonreg is refused"
fi

# 37. Beside ROUNDS, which removes the SPRT either one sets up, and whose
#     banner prints no bounds by design (case 11, S198).
if in_part 37; then
expect_refusal "SPRT_ROUNDS with ROUNDS" "" 500 "" 5250 \
  "SPRT_ROUNDS beside ROUNDS is refused"
expect_refusal "SPRT_BOUNDS with ROUNDS" "" 500 "$env_pair" "" \
  "SPRT_BOUNDS beside ROUNDS is refused"
fi

# 38. A malformed SPRT_BOUNDS. The string is split unquoted into fastchess's
#     argv, so its shape is checked whole: two fields, the right fields in the
#     wrong order, a word for a number, a fifth token that would hand fastchess
#     a second model, and a doubled space. Then every side of each range at
#     its edge: elo0 equal to elo1 and above it, and alpha and beta each at 0
#     and at 0.5, so dropping any one of the four comparisons fails a row.
#     The equal pair is taken twice, the second time at -5, below the alpha
#     beside it, so elo1 read from the wrong capture group cannot pass.
if in_part 38; then
for bad_bounds in "elo0=0 elo1=10" \
  "elo1=10 elo0=0 alpha=0.05 beta=0.05" \
  "elo0=0 elo1=ten alpha=0.05 beta=0.05" \
  "elo0=0 elo1=10 alpha=0.05 beta=0.05 model=logistic" \
  "elo0=0  elo1=10 alpha=0.05 beta=0.05"; do
  expect_refusal "SPRT_BOUNDS='$bad_bounds'" "" "" "$bad_bounds" "" \
    "SPRT_BOUNDS must be exactly"
done
for bad_bounds in "elo0=5 elo1=5 alpha=0.05 beta=0.05" \
  "elo0=-5 elo1=-5 alpha=0.05 beta=0.05" \
  "elo0=10 elo1=0 alpha=0.05 beta=0.05"; do
  expect_refusal "SPRT_BOUNDS='$bad_bounds'" "" "" "$bad_bounds" "" \
    "SPRT_BOUNDS needs elo0 below elo1"
done
for bad_bounds in "elo0=0 elo1=10 alpha=0 beta=0.05" \
  "elo0=0 elo1=10 alpha=0.5 beta=0.05" \
  "elo0=0 elo1=10 alpha=0.05 beta=0" \
  "elo0=0 elo1=10 alpha=0.05 beta=0.5"; do
  expect_refusal "SPRT_BOUNDS='$bad_bounds'" "" "" "$bad_bounds" "" \
    "SPRT_BOUNDS needs alpha and beta each above 0 and below 0.5"
done
fi

# 39. A malformed SPRT_ROUNDS: zero, a leading zero, a unit, a sign.
if in_part 39; then
for bad_cap in 0 05250 5k -5; do
  expect_refusal "SPRT_ROUNDS='$bad_cap'" "" "" "" "$bad_cap" \
    "SPRT_ROUNDS must be an unsigned integer above 0"
done
fi

# 40. With neither set, every mode hands fastchess what it did before S284.
#
# GOLDEN: the three argument vectors below are the ones 4e6ca63's fastchess.sh
# hands fastchess -- bb20f35's is the same blob -- written out from that file's
# mode block and fastchess invocation, and re-derived by running this file
# against it: `git show 4e6ca63:fastchess.sh > <file>`, then
# `tests/test_fastchess_script.sh <file>`, where this case holds and 33 to 39
# fail. They move only when a change means to move a mode (DEC-142). S363
# moved one token on purpose: the reference's cmd= names its snapshot in OUT,
# where 4e6ca63's named the .ref-builds binary, and the snapshot is checked
# byte-equal to that binary.
#
# Token for token, because "unchanged" means a token added, dropped or moved
# anywhere fails it. Three tokens are not the script's to fix and are not
# compared as written: the two snapshots are fresh mktemp names and the event
# carries the run's stamp, so each is replaced by a placeholder, and the
# concurrency is the machine's, so it is read the way the script reads it. The
# seed is fixed through SRAND. The banner half is the line S284 touches: the
# mode's bounds and no cap line.
if in_part 40; then
golden_dir="$(make_sandbox "$script_under_test")"
golden_head="$(git -C "$golden_dir" rev-parse --short HEAD)"
golden_ref="$(git -C "$golden_dir" rev-parse --short HEAD~1)"
golden_top="$(git -C "$golden_dir" rev-parse --show-toplevel)"
# The book's directory is the script's own, which it reads as `cd` and `pwd`
# over its location, and OUT is exported verbatim; the reference's is git's.
golden_repo="$(cd "$golden_dir" && pwd)"
golden_cores="${CONCURRENCY:-$(sysctl -n hw.physicalcpu 2> /dev/null || nproc)}"

for golden_mode in "" --fast --nonreg; do
  case "$golden_mode" in
    --fast)
      golden_tag=fast golden_rounds=1500
      golden_pair=(elo0=0 elo1=10 alpha=0.10 beta=0.10)
      ;;
    --nonreg)
      golden_tag=nonreg golden_rounds=20000
      golden_pair=(elo0=-5 elo1=0 alpha=0.05 beta=0.05)
      ;;
    *)
      golden_tag=full golden_rounds=20000
      golden_pair=(elo0=0 elo1=5 alpha=0.05 beta=0.05)
      ;;
  esac
  golden_label="neither set, mode [${golden_mode:-none}]"

  rm -rf "$golden_dir/out" "$golden_dir/fastchess_args"
  golden_status="$(SMOKE_MODE="$golden_mode" run_sandbox "$golden_dir" HEAD~1 "" 424242)"
  printf '%s\n' \
    -engine "cmd=<snapshot>" "name=cand-$golden_head" \
    -engine "cmd=<ref snapshot>" "name=ref-$golden_ref" \
    -openings "file=$golden_repo/books/noob_3moves.epd" format=epd order=random \
    -srand 424242 \
    -each tc=8+0.08 option.Hash=16 option.Threads=1 \
    -sprt "${golden_pair[@]}" model=normalized \
    -draw movenumber=40 movecount=8 score=10 \
    -resign movecount=3 score=400 twosided=true \
    -check-mate-pvs \
    -rounds "$golden_rounds" \
    -repeat \
    -concurrency "$golden_cores" \
    -recover \
    -event "chesso $golden_tag <stamp> srand=424242" \
    -pgnout "file=$golden_dir/out/games.pgn" nodes=true timeleft=true \
    -log "file=$golden_dir/out/fastchess.log" > "$golden_dir/golden_args"
  golden_ref_snap="$(sed -n "s|^cmd=\\($golden_dir/out/chesso-reference\\.[A-Za-z0-9]*\\)\$|\\1|p" "$golden_dir/fastchess_args")"
  sed -e 's|^cmd=.*/chesso-candidate\.[A-Za-z0-9]*$|cmd=<snapshot>|' \
    -e "s|^cmd=$golden_dir/out/chesso-reference\\.[A-Za-z0-9]*\$|cmd=<ref snapshot>|" \
    -e 's|^chesso \([a-z]*\) [0-9]\{8\}_[0-9]\{6\} srand=|chesso \1 <stamp> srand=|' \
    "$golden_dir/fastchess_args" > "$golden_dir/played_args"

  if ((golden_status != 0)); then
    fail "$golden_label: the script exited $golden_status"
    show "$golden_dir"
  elif ! diff -u "$golden_dir/golden_args" "$golden_dir/played_args" > "$golden_dir/args.diff"; then
    fail "$golden_label: fastchess was not handed the argv it was handed before S284: $(cat "$golden_dir/args.diff")"
    show "$golden_dir"
  elif ! cmp -s "$golden_ref_snap" "$golden_top/.ref-builds/$golden_ref/build/src/chesso"; then
    fail "$golden_label: the reference's snapshot [$golden_ref_snap] is not byte-equal to the binary 4e6ca63 played"
  elif ! grep -qxF "bounds     ${golden_pair[*]}" "$golden_dir/out.txt"; then
    fail "$golden_label: the banner's bounds line is not the mode's pair"
    show "$golden_dir"
  elif grep -q '^cap ' "$golden_dir/out.txt"; then
    fail "$golden_label: the banner prints a cap line"
    show "$golden_dir"
  elif [[ "$(tail -1 "$golden_dir/out.txt")" != "SPRT-RUN-DONE $golden_tag $golden_dir/out" ]]; then
    fail "$golden_label: the done marker does not carry the mode's tag $golden_tag"
    show "$golden_dir"
  fi
done
fi

# 41. A fastchess killed by a signal leaves no engine running (S371).
#
# fastchess ends its engines when it finishes, stops on an exception or
# catches SIGINT, and on nothing else: on 2026-12-02 a probe's fastchess died
# of SIGPIPE and ten engines ran on into the next run. This fastchess starts a
# fake engine, a copy of `sleep` named s371-engine, with its stdout on a pipe
# of its own as fastchess gives it, writes a last line to its console and its
# log, and dies of the signal `die_by` names. Under SIGTERM it also starts an
# engine that ignores TERM, so the KILL after it is needed. Beside the run
# stand a bystander of the same name and a watcher of the marker, each in the
# run's own process group and neither its descendant; both must outlive it.
# tests/test_rating_script.sh cases 22 and 23 hold rating.sh and S152's
# probe stage the same way.
if in_part 41; then
reap_dir="$(make_sandbox "$script_under_test")"
cp "$(command -v sleep)" "$reap_dir/s371-engine"
cat > "$reap_dir/stub/fastchess" << 'STUB'
#!/bin/sh
here="$(dirname "$0")/.."
log=""
prev=""
for arg in "$@"; do
  [ "$prev" = "-log" ] && log="${arg#file=}"
  prev="$arg"
done
# An engine's PID is recorded only once `ps` reads it running under the fake
# engine's name: a `sleep` that is a wrapper or a multicall binary never does,
# and the case then fails instead of passing on an engine it never saw.
named()
{
  n=0
  while [ "$n" -lt 20 ]; do
    case "$(ps -o comm= -p "$1" 2> /dev/null)" in
      *s371-engine) echo "$1" >> "$here/engine_pids"; return 0 ;;
    esac
    sleep 0.05
    n=$((n + 1))
  done
}
: > "$here/engine_pids"
"$here/s371-engine" 30 > /dev/null &
named "$!"
if [ "$(cat "$here/die_by")" = TERM ]; then
  sh -c 'trap "" TERM; exec "$0" 30' "$here/s371-engine" > /dev/null &
  named "$!"
fi
echo "S371 log, last line" >> "$log"
echo "S371 console, last line"
kill -s "$(cat "$here/die_by")" $$
sleep 5
exit 97
STUB
chmod +x "$reap_dir/stub/fastchess"
# The PIDs given that still run as the fake engine: not gone, not a zombie
# waiting to be reaped, and not a PID handed to another program since.
s371_alive()
{
  local pid st comm
  for pid in "$@"; do
    read -r st comm <<< "$(ps -o stat=,comm= -p "$pid" 2> /dev/null)"
    [[ -n "$st" && "$st" != Z* && "$comm" == *s371-engine ]] && echo "$pid"
  done
}
for signal in PIPE TERM; do
  label="41 (SIG$signal)"
  died=141
  [[ "$signal" == TERM ]] && died=143
  echo "$signal" > "$reap_dir/die_by"
  rm -rf "$reap_dir/engine_pids" "$reap_dir/out"
  : > "$reap_dir/out.txt"
  "$reap_dir/s371-engine" 30 > /dev/null 2>&1 &
  bystander=$!
  (
    n=0
    until grep -q '^SPRT-RUN-' "$reap_dir/out.txt"; do
      ((n < 300)) || exit 124
      sleep 0.1
      n=$((n + 1))
    done
  ) &
  watcher=$!
  reap_status="$(run_sandbox "$reap_dir" HEAD~1)"
  watched=0
  wait "$watcher" || watched=$?
  if ((reap_status == 0)) || ! grep -q -x "SPRT-RUN-FAILED: exited $died" "$reap_dir/out.txt"; then
    fail "$label: fastchess did not die of SIG$signal before the marker, or no marker (exit $reap_status)"
    show "$reap_dir"
  fi
  want=1
  [[ "$signal" == TERM ]] && want=2
  if [[ "$(grep -c '' "$reap_dir/engine_pids" 2> /dev/null)" != "$want" ]]; then
    fail "$label: $(grep -c '' "$reap_dir/engine_pids" 2> /dev/null) of $want engine(s) were seen running as s371-engine, so the case shows nothing"
    show "$reap_dir"
  fi
  left="$(s371_alive $(cat "$reap_dir/engine_pids" 2> /dev/null))"
  if [[ -n "$left" ]]; then
    fail "$label: engine(s) $(echo $left) started by the run's fastchess still run after its marker"
    kill -KILL $left 2> /dev/null
  fi
  if [[ -z "$(s371_alive "$bystander")" ]]; then
    fail "$label: the bystander s371-engine $bystander, outside the run, did not survive it"
  fi
  kill -KILL "$bystander" 2> /dev/null
  wait "$bystander" 2> /dev/null
  if ((watched != 0)); then
    fail "$label: the watcher ended $watched, not 0 on the marker"
  fi
  if ! grep -q -x 'S371 console, last line' "$reap_dir/out.txt" \
     || [[ "$(tail -1 "$reap_dir/out/fastchess.log" 2> /dev/null)" != "S371 log, last line" ]]; then
    fail "$label: the console or the log lost its last line"
    show "$reap_dir"
  fi
done
fi

# 42. A stamp names a commit only at 7 characters or more (S356).
#
# check_identity compared the stamp with the label as prefixes, either way, so
# an empty stamp -- `Chesso  native`, or `Chesso -dirty native` -- and one of
# one to six characters each passed as a prefix of the label. rating.sh has
# refused both since S349. The bare `Chesso` of a build before S212 is not
# one of them: it still plays, with its line (case 24). Each refusal is pinned
# to its own words, so another refusal cannot stand in for it, and fastchess
# is never reached. REF=HEAD~1 keeps the A/A guard out of the way.
if in_part 42; then
short_dir="$(make_sandbox "$script_under_test")"
short_head="$(git -C "$short_dir" rev-parse --short HEAD)"
short_full="$(git -C "$short_dir" rev-parse HEAD)"
for stamp in "" "${short_head:0:1}" "${short_head:0:6}"; do
  rm -f "$short_dir/fastchess_invoked"
  stub_engine "$short_dir/build/src/chesso" "$stamp" working-tree
  short_status="$(run_sandbox "$short_dir" HEAD~1)"
  expect_refused "42 (candidate stamp [$stamp])" "$short_dir" "$short_status" "under 7 characters"
done
# `-dirty` and nothing before it, on a tree whose tracked edit makes `-dirty`
# the right suffix, so only the empty sha is left to refuse it.
echo change >> "$short_dir/tracked.txt"
rm -f "$short_dir/fastchess_invoked"
stub_engine "$short_dir/build/src/chesso" "-dirty" working-tree
short_status="$(run_sandbox "$short_dir" HEAD~1)"
expect_refused "42 (candidate stamp [-dirty])" "$short_dir" "$short_status" "under 7 characters"
git -C "$short_dir" checkout -q -- tracked.txt

# The reference side, the same way.
short_ref="$(git -C "$short_dir" rev-parse --short HEAD~1)"
stub_engine "$short_dir/build/src/chesso" "$short_head" working-tree
stub_engine "$short_dir/.ref-builds/$short_ref/build/src/chesso" "${short_ref:0:3}" "ref-build $short_ref"
rm -f "$short_dir/fastchess_invoked"
short_status="$(run_sandbox "$short_dir" HEAD~1)"
expect_refused "42 (reference stamp [${short_ref:0:3}])" "$short_dir" "$short_status" "under 7 characters"

# The control: HEAD's full sha is a longer spelling of the label and plays.
stub_engine "$short_dir/.ref-builds/$short_ref/build/src/chesso" "$short_ref" "ref-build $short_ref"
stub_engine "$short_dir/build/src/chesso" "$short_full" working-tree
rm -f "$short_dir/fastchess_invoked"
short_status="$(run_sandbox "$short_dir" HEAD~1)"
if [[ ! -e "$short_dir/fastchess_invoked" ]] || ((short_status != 0)); then
  fail "42 (control): a candidate stamped with HEAD's full sha was refused (exit $short_status)"
  show "$short_dir"
fi
fi

# 43. A side's `-dirty` is held to the stamp's own test, either way (S356).
#
# cmake/build_info.cmake appends `-dirty` when `git diff --quiet HEAD` fails:
# tracked files, staged or not, and never an untracked one. check_identity
# allowed `-dirty` whenever the `git add -A` tree differed from HEAD's, and
# never required it, so a `-dirty` binary beside an untracked file alone --
# built from edits no longer on disk -- played, and so did a clean binary on
# a tree whose tracked edit it was built without. rating.sh separated the two
# readings at S349. Each sub-case states its precondition on the sandbox
# first, so a refusal is about the state it names.
if in_part 43; then
stamp_dir="$(make_sandbox "$script_under_test")"
stamp_head="$(git -C "$stamp_dir" rev-parse --short HEAD)"

# An untracked source only: the `git add -A` tree differs, `git diff HEAD` not.
echo "int only_untracked = 1;" > "$stamp_dir/untracked_source.cpp"
stub_engine "$stamp_dir/build/src/chesso" "$stamp_head-dirty" working-tree
if ! git -C "$stamp_dir" diff --quiet HEAD \
   || [[ "$(git -C "$stamp_dir" status --porcelain)" != "?? untracked_source.cpp" ]]; then
  fail "43 precondition: the sandbox is not one untracked file on a clean tracked tree"
fi
stamp_status="$(run_sandbox "$stamp_dir" HEAD~1)"
expect_refused "43 (-dirty beside an untracked file only)" "$stamp_dir" "$stamp_status" \
  "says '$stamp_head-dirty', but 'git diff HEAD' in .*, the test its stamp is made by, finds nothing uncommitted"
rm -f "$stamp_dir/untracked_source.cpp" "$stamp_dir/fastchess_invoked"

# A tracked edit the clean binary was built without.
echo change >> "$stamp_dir/tracked.txt"
stub_engine "$stamp_dir/build/src/chesso" "$stamp_head" working-tree
if git -C "$stamp_dir" diff --quiet HEAD; then
  fail "43 precondition: the tracked edit does not make 'git diff --quiet HEAD' fail"
fi
stamp_status="$(run_sandbox "$stamp_dir" HEAD~1)"
expect_refused "43 (clean beside a tracked edit)" "$stamp_dir" "$stamp_status" \
  "says '$stamp_head', but 'git diff HEAD' in .*, the test its stamp is made by, finds uncommitted changes it was built without; rebuild it with 'cmake --build build'"

# The control: the same edit staged, which `git diff HEAD` reads, and a
# `-dirty` binary, plays.
git -C "$stamp_dir" add tracked.txt
rm -f "$stamp_dir/fastchess_invoked"
stub_engine "$stamp_dir/build/src/chesso" "$stamp_head-dirty" working-tree
stamp_status="$(run_sandbox "$stamp_dir" HEAD~1)"
if [[ ! -e "$stamp_dir/fastchess_invoked" ]] || ((stamp_status != 0)); then
  fail "43 (control): a -dirty binary on a staged edit was refused (exit $stamp_status)"
  show "$stamp_dir"
fi
fi

# 44. HEAD against HEAD is an A/A whatever else the tree holds (S361).
#
# The guard asked whether the tree was HEAD's, so one file that reaches no
# binary -- an untracked note, an edited document -- stood it down, and HEAD
# played HEAD as an SPRT named `cand-<HEAD>+<hex>`
# (2026-12-01_tools_methods-F01). It now asks whether the change touches
# src/, cmake/ or CMakeLists.txt. REF is unset throughout; each sandbox's
# exclude lets adocs/, cmake/ and CMakeLists.txt be seen, as in the tree.
if in_part 44; then
aa_note_dir="$(make_sandbox "$script_under_test")"
printf '!/adocs/\n!/cmake/\n!/CMakeLists.txt\n' >> "$aa_note_dir/.git/info/exclude"
mkdir -p "$aa_note_dir/adocs"
echo note > "$aa_note_dir/adocs/note.md"
if [[ "$(git -C "$aa_note_dir" status --porcelain)" != "?? adocs/" ]]; then
  fail "44 precondition: the sandbox is not one untracked note on HEAD"
fi
aa_note_status="$(run_sandbox "$aa_note_dir")"
expect_refused "44 (an untracked note)" "$aa_note_dir" "$aa_note_status" \
  "which reach no binary: adocs/note.md, so both sides are the same build"
if [[ -e "$aa_note_dir/out" ]]; then
  fail "44 (an untracked note): the refused run created its output directory"
fi

# A tracked document edited and build/ rebuilt after it, so the stamp reads
# `-dirty` and S356's check passes it: the audit's case 2.
rm -rf "$aa_note_dir/adocs"
echo change >> "$aa_note_dir/tracked.txt"
aa_note_head="$(git -C "$aa_note_dir" rev-parse --short HEAD)"
stub_engine "$aa_note_dir/build/src/chesso" "$aa_note_head-dirty" working-tree
if git -C "$aa_note_dir" diff --quiet HEAD; then
  fail "44 precondition: the tracked edit does not make the tree dirty"
fi
aa_note_status="$(run_sandbox "$aa_note_dir")"
expect_refused "44 (an edited document)" "$aa_note_dir" "$aa_note_status" \
  "which reach no binary: tracked.txt, so both sides are the same build"

# AA=1 plays it, and says why it is one.
aa_note_status="$(run_sandbox "$aa_note_dir" "" 1)"
if [[ ! -e "$aa_note_dir/fastchess_invoked" ]] || ((aa_note_status != 0)); then
  fail "44 (AA=1): an A/A asked for by name was refused (exit $aa_note_status)"
  show "$aa_note_dir"
elif ! grep -q 'A/A CALIBRATION: both sides are .* with no change that reaches the binary' "$aa_note_dir/out.txt"; then
  fail "44 (AA=1): the run does not say its tree's change reaches no binary"
  show "$aa_note_dir"
fi

# The controls: one new file in each path the list names, untracked, plays.
for input in src/extra.cpp cmake/extra.cmake CMakeLists.txt; do
  rm -rf "$aa_note_dir/fastchess_invoked" "$aa_note_dir/out" "$aa_note_dir/src/extra.cpp" \
    "$aa_note_dir/cmake" "$aa_note_dir/CMakeLists.txt"
  mkdir -p "$aa_note_dir/cmake"
  echo "# $input" > "$aa_note_dir/$input"
  stub_engine "$aa_note_dir/build/src/chesso" "$aa_note_head-dirty" working-tree
  aa_note_status="$(run_sandbox "$aa_note_dir")"
  if [[ ! -e "$aa_note_dir/fastchess_invoked" ]] || ((aa_note_status != 0)); then
    fail "44 (control, $input): a change that reaches the binary was refused (exit $aa_note_status)"
    show "$aa_note_dir"
  fi
done
fi

# 45. The candidate is a plain Release build, or the run is refused (S361).
#
# The reference is configured Release with build/'s arch and tune, and nothing
# read build/'s build type, flags, sanitizer or PGO, so a build/ that was not
# Release played a Release reference with nothing on the banner
# (2026-12-01_tools_methods-F02). A RelWithDebInfo or a `-pg` moves speed by a
# few percent, the size of effect {0, 5} decides. Each setting is refused by
# its name; a cache that records none of them reads `unrecorded` (case 23).
if in_part 45; then
type_dir="$(make_sandbox "$script_under_test")"
# A tree with a change under src/, built: a run that got past the refusal
# would make its output directory and write candidate.diff into it.
echo "int third = 3;" >> "$type_dir/src/engine.cpp"
stub_engine "$type_dir/build/src/chesso" "$(git -C "$type_dir" rev-parse --short HEAD)-dirty" working-tree
for entry in "CMAKE_BUILD_TYPE:STRING=Debug|CMAKE_BUILD_TYPE 'Debug'" \
  "CMAKE_BUILD_TYPE:STRING=RelWithDebInfo|CMAKE_BUILD_TYPE 'RelWithDebInfo'" \
  "CMAKE_BUILD_TYPE:STRING=|CMAKE_BUILD_TYPE ''" \
  "CMAKE_CXX_FLAGS:STRING=-pg|CMAKE_CXX_FLAGS '-pg'" \
  "SANITIZER:BOOL=ON|SANITIZER 'ON'" \
  "CHESSO_PGO:STRING=use|CHESSO_PGO 'use'"; do
  printf 'CHESSO_ARCH:STRING=native\nCHESSO_TUNE:BOOL=OFF\n%s\n' "${entry%%|*}" > "$type_dir/build/CMakeCache.txt"
  rm -rf "$type_dir/fastchess_invoked" "$type_dir/out"
  type_status="$(run_sandbox "$type_dir" HEAD~1)"
  expect_refused "45 (${entry%%|*})" "$type_dir" "$type_status" "build/ is configured ${entry#*|}"
  if [[ -e "$type_dir/out" ]]; then
    fail "45 (${entry%%|*}): the refused run left its output directory"
  fi
done

# The control: a plain Release build names its type and compiler. The cached
# references record the same compiler and its version, so neither is rebuilt
# (case 46).
stub_cxx "$type_dir" "stub c++ 1.0"
printf 'CHESSO_ARCH:STRING=native\nCHESSO_TUNE:BOOL=OFF\nCMAKE_BUILD_TYPE:STRING=Release\nCMAKE_CXX_COMPILER:FILEPATH=%s\nCMAKE_CXX_FLAGS:STRING=\nSANITIZER:BOOL=OFF\nCHESSO_PGO:STRING=off\n' \
  "$type_dir/stub/c++" > "$type_dir/build/CMakeCache.txt"
for type_ref in "$type_dir"/.ref-builds/*/build; do
  echo "CMAKE_CXX_COMPILER:FILEPATH=$type_dir/stub/c++" >> "$type_ref/CMakeCache.txt"
  echo "stub c++ 1.0" > "$type_ref/chesso_cxx_version.txt"
done
rm -rf "$type_dir/fastchess_invoked" "$type_dir/out"
type_status="$(run_sandbox "$type_dir" HEAD~1)"
if [[ ! -e "$type_dir/fastchess_invoked" ]] || ((type_status != 0)); then
  fail "45 (control): a plain Release build/ was refused (exit $type_status)"
  show "$type_dir"
elif ! grep -qxF "build      type Release  cxx $type_dir/stub/c++" "$type_dir/out.txt" \
  || ! grep -qx 'config     arch native  tune off' "$type_dir/out.txt"; then
  fail "45 (control): the build line does not name the build type and the compiler, or config changed"
  show "$type_dir"
fi

# Under CAND build/ is not played, so its build type refuses nothing. A new
# output directory, since the control's records a run (S363).
printf 'CHESSO_ARCH:STRING=native\nCHESSO_TUNE:BOOL=OFF\nCMAKE_BUILD_TYPE:STRING=Debug\n' > "$type_dir/build/CMakeCache.txt"
rm -rf "$type_dir/fastchess_invoked" "$type_dir/out"
type_status="$(CAND=HEAD~1 run_sandbox "$type_dir" HEAD)"
if [[ ! -e "$type_dir/fastchess_invoked" ]] || ((type_status != 0)); then
  fail "45 (CAND): a Debug build/, which a CAND run does not play, refused the run (exit $type_status)"
  show "$type_dir"
fi
fi

# 46. A cached reference is asked what the candidate is asked (S361).
#
# ref_cache_ok judged a cached reference on arch and tune alone. It now also
# rebuilds one whose cache is not a plain Release build, names another compiler
# or release flags than build/'s, or whose compiler no longer answers the
# version line kept beside the build, and build_ref configures it with build/'s
# compiler and flags and keeps the line, so the judgement holds on the next
# run. Each cache below differs from the control by one thing.
if in_part 46; then
ref_plain='CHESSO_ARCH:STRING=native\nCHESSO_TUNE:BOOL=OFF\nCMAKE_BUILD_TYPE:STRING=Release\nCMAKE_CXX_FLAGS:STRING=\nSANITIZER:BOOL=OFF\nCHESSO_PGO:STRING=off\n'
for entry in "" "CMAKE_BUILD_TYPE:STRING=Debug" "CMAKE_CXX_FLAGS:STRING=-pg" \
  "SANITIZER:BOOL=ON" "CHESSO_PGO:STRING=generate" "CMAKE_CXX_COMPILER:FILEPATH=/usr/bin/clang++" \
  "CMAKE_CXX_FLAGS_RELEASE:STRING=-O2" "version changed" "version absent"; do
  ref_type_dir="$(make_sandbox "$script_under_test")"
  stub_cmake "$ref_type_dir" ok
  stub_cxx "$ref_type_dir" "stub c++ 1.0"
  ref_type_cxx="$ref_type_dir/stub/c++"
  ref_type_sha="$(git -C "$ref_type_dir" rev-parse --short HEAD~1)"
  ref_type_build="$ref_type_dir/.ref-builds/$ref_type_sha/build"
  ref_type_cache="$ref_type_build/CMakeCache.txt"
  printf 'CMAKE_CXX_COMPILER:FILEPATH=%s\nCMAKE_CXX_FLAGS_RELEASE:STRING=-O3 -DNDEBUG\n' "$ref_type_cxx" \
    >> "$ref_type_dir/build/CMakeCache.txt"
  # The entry first: the cache's first line for a key is the one read.
  {
    [[ "$entry" != *:* ]] || echo "$entry"
    printf "$ref_plain"
    printf 'CMAKE_CXX_COMPILER:FILEPATH=%s\nCMAKE_CXX_FLAGS_RELEASE:STRING=-O3 -DNDEBUG\n' "$ref_type_cxx"
  } > "$ref_type_cache"
  echo "stub c++ 1.0" > "$ref_type_build/chesso_cxx_version.txt"
  ref_type_line="stub c++ 1.0"
  if [[ "$entry" == "version changed" ]]; then
    stub_cxx "$ref_type_dir" "stub c++ 2.0"
    ref_type_line="stub c++ 2.0"
  elif [[ "$entry" == "version absent" ]]; then
    rm "$ref_type_build/chesso_cxx_version.txt"
  fi
  ref_type_status="$(run_sandbox "$ref_type_dir" HEAD~1)"
  if [[ -z "$entry" ]]; then
    if ((ref_type_status != 0)) || [[ -e "$ref_type_dir/cmake_invoked" ]]; then
      fail "46 (control): a plain Release reference with the candidate's compiler was rebuilt, or the run failed (exit $ref_type_status)"
      show "$ref_type_dir"
    fi
  elif ((ref_type_status != 0)); then
    fail "46 ($entry): the script exited $ref_type_status"
    show "$ref_type_dir"
  elif ! grep -q -x -- "fresh-build $ref_type_sha" "$ref_type_dir/fastchess_engines"; then
    fail "46 ($entry): a cached reference built so was played unrebuilt"
    show "$ref_type_dir"
  elif ! grep -q -x 'CMAKE_BUILD_TYPE:STRING=Release' "$ref_type_cache" \
    || ! grep -q -x -F "CMAKE_CXX_COMPILER:FILEPATH=$ref_type_cxx" "$ref_type_cache" \
    || ! grep -q -x 'CMAKE_CXX_FLAGS_RELEASE:STRING=-O3 -DNDEBUG' "$ref_type_cache" \
    || [[ "$(cat "$ref_type_build/chesso_cxx_version.txt" 2> /dev/null)" != "$ref_type_line" ]]; then
    fail "46 ($entry): the rebuilt reference was not configured Release with the candidate's compiler and flags, or does not keep its version line"
    show "$ref_type_dir"
  fi
  rm -rf "$ref_type_dir"
done
fi

# 47. Two sides that differ only outside build_inputs are an A/A for every REF
#     (S361). The guard read the paths only when REF was HEAD, so a clean tree
#     against REF=HEAD~1, with only a document committed between them, played
#     the same code as an SPRT; so did CAND=HEAD REF=HEAD~1.
if in_part 47; then
docs_dir="$(make_sandbox "$script_under_test")"
echo "a pre-registration" >> "$docs_dir/tracked.txt"
git -C "$docs_dir" add tracked.txt
git -C "$docs_dir" -c user.email=smoke@example.invalid -c user.name=smoke \
  commit -q -m "smoke, a document"
docs_head="$(git -C "$docs_dir" rev-parse --short HEAD)"
stub_engine "$docs_dir/build/src/chesso" "$docs_head" working-tree
if ! git -C "$docs_dir" diff --quiet HEAD~1 HEAD -- src cmake CMakeLists.txt \
  || git -C "$docs_dir" diff --quiet HEAD~1 HEAD || [[ -n "$(git -C "$docs_dir" status --porcelain)" ]]; then
  fail "47 precondition: HEAD~1 and HEAD do not differ in tracked.txt alone, or the tree is not clean"
fi
docs_status="$(run_sandbox "$docs_dir" HEAD~1)"
expect_refused "47 (REF=HEAD~1, a clean tree)" "$docs_dir" "$docs_status" \
  "the working tree and reference .* differ only in paths outside build_inputs .*: tracked.txt, so both sides are the same build"
docs_status="$(CAND=HEAD run_sandbox "$docs_dir" HEAD~1)"
expect_refused "47 (CAND=HEAD REF=HEAD~1)" "$docs_dir" "$docs_status" \
  "candidate $docs_head and reference .* differ only in paths outside build_inputs .*: tracked.txt, so both sides are the same build"
docs_status="$(run_sandbox "$docs_dir" HEAD~1 1)"
if [[ ! -e "$docs_dir/fastchess_invoked" ]] || ((docs_status != 0)) \
  || ! grep -q "A/A CALIBRATION: both sides are .* with no change that reaches the binary" "$docs_dir/out.txt"; then
  fail "47 (AA=1): the A/A asked for by name was not played as one (exit $docs_status)"
  show "$docs_dir"
fi
# The control: HEAD~2 differs in src/, so it plays. A new output directory,
# since the A/A's records a run (S363).
rm -rf "$docs_dir/fastchess_invoked" "$docs_dir/out"
stub_cmake "$docs_dir" ok
docs_status="$(run_sandbox "$docs_dir" HEAD~2)"
if [[ ! -e "$docs_dir/fastchess_invoked" ]] || ((docs_status != 0)); then
  fail "47 (control, REF=HEAD~2): a reference that differs in src/ was refused (exit $docs_status)"
  show "$docs_dir"
fi
fi

# 48. A working-tree binary older than a build input is refused (S361). Built
#     `-dirty`, then a second edit and no rebuild: the stamp and `git diff
#     HEAD` agree, so S356's check passes it, and it played under a
#     candidate.diff it does not hold. The command printed is --clean-first,
#     the one a newer file that relinks nothing under Ninja still clears.
if in_part 48; then
stale_dir="$(make_sandbox "$script_under_test")"
stale_head="$(git -C "$stale_dir" rev-parse --short HEAD)"
echo "int first_edit = 1;" >> "$stale_dir/src/engine.cpp"
stub_engine "$stale_dir/build/src/chesso" "$stale_head-dirty" working-tree
touch -t 202001010000 "$stale_dir/build/src/chesso"
echo "int second_edit = 2;" >> "$stale_dir/src/engine.cpp"
if git -C "$stale_dir" diff --quiet HEAD || [[ ! "$stale_dir/src/engine.cpp" -nt "$stale_dir/build/src/chesso" ]]; then
  fail "48 precondition: the tree is not dirty, or the source is not newer than the binary"
fi
stale_status="$(run_sandbox "$stale_dir" HEAD~1)"
expect_refused "48 (a source newer than the binary)" "$stale_dir" "$stale_status" \
  "src/engine.cpp is newer than .*; rebuild it with 'cmake --build build --clean-first' and run again"
if [[ -e "$stale_dir/out" ]]; then
  fail "48: the refused run left its output directory"
fi
# The rebuild clears it.
stub_engine "$stale_dir/build/src/chesso" "$stale_head-dirty" working-tree
stale_status="$(run_sandbox "$stale_dir" HEAD~1)"
if [[ ! -e "$stale_dir/fastchess_invoked" ]] || ((stale_status != 0)); then
  fail "48 (control): the rebuilt binary was refused (exit $stale_status)"
  show "$stale_dir"
fi
# A newer file under cmake/ is refused the same way, and a binary made newer
# than it, as --clean-first leaves it, plays. Times set outright, in order.
mkdir -p "$stale_dir/cmake"
echo "# a module" > "$stale_dir/cmake/extra.cmake"
touch -t 202101010000 "$stale_dir/src/engine.cpp"
touch -t 202201010000 "$stale_dir/build/src/chesso"
touch -t 202301010000 "$stale_dir/cmake/extra.cmake"
rm -rf "$stale_dir/fastchess_invoked" "$stale_dir/out"
stale_status="$(run_sandbox "$stale_dir" HEAD~1)"
expect_refused "48 (a cmake/ file newer than the binary)" "$stale_dir" "$stale_status" \
  "cmake/extra.cmake is newer than .*; rebuild it with 'cmake --build build --clean-first' and run again"
touch -t 202401010000 "$stale_dir/build/src/chesso"
stale_status="$(run_sandbox "$stale_dir" HEAD~1)"
if [[ ! -e "$stale_dir/fastchess_invoked" ]] || ((stale_status != 0)); then
  fail "48 (control, cmake/): a binary newer than every build input was refused (exit $stale_status)"
  show "$stale_dir"
fi
fi

# The resume (S363). Cases 49 to 52 play the script against model_fastchess, a
# model of what S363 read off the installed fastchess: it saves config.json in
# its working directory on SIGINT and at the end, counts a pair when its second
# game ends, resumes with `-config file=` at the round after its count and
# appends to the PGN. Results are a function of the seed and the game, so a
# stopped and resumed run is held to an unbroken one game for game.
# STUB_HOLD_AT is a game after which it waits for a signal, STUB_CRASH_AT a
# game it ends by `disconnect`, STUB_SKEW a final save one win off. STUB_HUP_AT
# is a game after which it waits for hup_sent, surviving a HUP; STUB_LEAVE
# leaves a process in its group when it ends.
model_fastchess()
{
  cat > "$1/stub/fastchess" << 'STUB'
#!/bin/sh
here="$(dirname "$0")/.."
touch "$here/fastchess_invoked"
printf '%s\n' "$@" > "$here/fastchess_args"
pwd > "$here/fastchess_cwd"
echo "$$" > "$here/fastchess_pid"
[ -z "${STUB_HUP_AT:-}" ] || trap 'touch "$here/stub_hup"' HUP
n1="" c1="" n2="" c2="" rounds=0 seed=0 pgn="" prev=""
w=0 l=0 d=0 ww=0 wd=0 wl=0 dd=0 ld=0 ll=0
str() { sed -n "s/^ *\"$1\": \"\(.*\)\",*\$/\1/p"; }
num() { sed -n "s/^ *\"$1\": \([0-9]*\),*\$/\1/p"; }
if [ "$1" = "-config" ]; then
  cfg="${2#file=}"
  seed="$(num seed < "$cfg")" rounds="$(num rounds < "$cfg")" pgn="$(str pgn < "$cfg")"
  n1="$(str name < "$cfg" | sed -n 1p)" n2="$(str name < "$cfg" | sed -n 2p)"
  c1="$(str cmd < "$cfg" | sed -n 1p)" c2="$(str cmd < "$cfg" | sed -n 2p)"
  w="$(num wins < "$cfg")" l="$(num losses < "$cfg")" d="$(num draws < "$cfg")"
  ww="$(num penta_WW < "$cfg")" wd="$(num penta_WD < "$cfg")" wl="$(num penta_WL < "$cfg")"
  dd="$(num penta_DD < "$cfg")" ld="$(num penta_LD < "$cfg")" ll="$(num penta_LL < "$cfg")"
else
  for arg in "$@"; do
    case "$prev" in
      -rounds) rounds="$arg" ;;
      -srand) seed="$arg" ;;
    esac
    case "$arg" in
      cmd=*) if [ -z "$c1" ]; then c1="${arg#cmd=}"; else c2="${arg#cmd=}"; fi ;;
      name=*) if [ -z "$n1" ]; then n1="${arg#name=}"; else n2="${arg#name=}"; fi ;;
      file=*) [ "$prev" = "-pgnout" ] && pgn="${arg#file=}" ;;
    esac
    prev="$arg"
  done
fi
"$c1" > "$here/fastchess_engines"
"$c2" >> "$here/fastchess_engines"
save()
{
  {
    printf '{\n    "pgn": "%s",\n    "seed": %s,\n    "rounds": %s,\n' "$pgn" "$seed" "$rounds"
    printf '    "engines": [\n        {\n            "name": "%s",\n            "cmd": "%s"\n        },\n' "$n1" "$c1"
    printf '        {\n            "name": "%s",\n            "cmd": "%s"\n        }\n    ],\n' "$n2" "$c2"
    printf '    "stats": {\n        "%s vs %s": {\n' "$n1" "$n2"
    printf '            "wins": %d,\n            "losses": %d,\n            "draws": %d,\n' "$((w + ${1:-0}))" "$l" "$d"
    printf '            "penta_WW": %d,\n            "penta_WD": %d,\n            "penta_WL": %d,\n' "$ww" "$wd" "$wl"
    printf '            "penta_DD": %d,\n            "penta_LD": %d,\n            "penta_LL": %d\n        }\n    }\n}\n' "$dd" "$ld" "$ll"
  } > config.json
}
# A python, because a shell cannot trap a SIGINT ignored at its entry, as INT
# is under `... &` from a script.
hold()
{
  save
  mv config.json config.json.pending
  exec python3 -I -c 'import os, signal, sys
def stop(*_):
    os.replace("config.json.pending", "config.json")
    sys.exit(1)
signal.signal(signal.SIGINT, stop)
open(sys.argv[1], "w").close()
while True:
    signal.pause()' "$here/stub_holding"
}
games="$(grep -c '^\[Event ' "$pgn" 2> /dev/null)"
games="${games:-0}"
r=$(((w + l + d) / 2 + 1))
while [ "$r" -le "$rounds" ]; do
  for side in 1 2; do
    v=$(((seed + 7 * r + 3 * side) % 5))
    if [ "$v" -lt 2 ]; then cr=W; elif [ "$v" -eq 2 ]; then cr=D; else cr=L; fi
    if [ "$side" = 1 ]; then white="$n1" black="$n2"; else white="$n2" black="$n1"; fi
    case "$cr$side" in
      W1 | L2) res="1-0" ;;
      L1 | W2) res="0-1" ;;
      *) res="1/2-1/2" ;;
    esac
    games=$((games + 1))
    term=adjudication
    [ "$games" = "${STUB_CRASH_AT:-0}" ] && term=disconnect
    printf '[Event "e"]\n[Round "%d"]\n[White "%s"]\n[Black "%s"]\n[Result "%s"]\n[Termination "%s"]\n\n1. e4 e5 %s\n\n' \
      "$r" "$white" "$black" "$res" "$term" "$res" >> "$pgn"
    if [ "$side" = 1 ]; then
      first="$cr"
    else
      for x in "$first" "$cr"; do
        case "$x" in W) w=$((w + 1)) ;; L) l=$((l + 1)) ;; D) d=$((d + 1)) ;; esac
      done
      case "$first$cr" in
        WW) ww=$((ww + 1)) ;;
        WD | DW) wd=$((wd + 1)) ;;
        WL | LW) wl=$((wl + 1)) ;;
        DD) dd=$((dd + 1)) ;;
        LD | DL) ld=$((ld + 1)) ;;
        LL) ll=$((ll + 1)) ;;
      esac
    fi
    [ "$games" = "${STUB_HOLD_AT:-0}" ] && hold
    if [ "$games" = "${STUB_HUP_AT:-0}" ]; then
      touch "$here/stub_holding"
      polls=0
      while [ ! -e "$here/hup_sent" ] && [ "$polls" -lt 200 ]; do sleep 0.1; polls=$((polls + 1)); done
    fi
  done
  r=$((r + 1))
done
save "${STUB_SKEW:-0}"
if [ -n "${STUB_LEAVE:-}" ]; then sleep 5 & fi
exit 0
STUB
  chmod +x "$1/stub/fastchess"
}

# play_env <sandbox> <console> <VAR=value...>: the script run in the sandbox with
# no setting it reads but those given, OUT included, as a resume is run.
# launch_env does it in the background, in a process group of its own led by
# the script, its PID in `launched`.
unset_env=(-u REF -u CAND -u AA -u SRAND -u ROUNDS -u TC -u HASH -u BARE_FEN -u RELAY_PYTHON -u SPRT_BOUNDS
  -u SPRT_ROUNDS -u RESUME -u OUT -u CONCURRENCY -u STUB_HOLD_AT -u STUB_CRASH_AT -u STUB_SKEW -u STUB_HUP_AT -u STUB_LEAVE
  -u BASH_ENV)
play_env()
{
  local tmp="$1" console="$2"
  shift 2
  rm -f "$tmp/fastchess_invoked"
  (cd "$tmp" && exec env "${unset_env[@]}" PATH="$tmp/stub:$PATH" "$@" ./fastchess.sh) > "$console" 2>&1
  echo $?
}
launch_env()
{
  local tmp="$1" console="$2"
  shift 2
  rm -f "$tmp/stub_holding"
  set -m
  (cd "$tmp" && exec env "${unset_env[@]}" PATH="$tmp/stub:$PATH" "$@" ./fastchess.sh > "$console" 2>&1) &
  launched=$!
  set +m
}
# hold_then <sandbox> <signal> <group|script|fastchess>: waits up to 20 s for
# the model to hold, signals the run's group, the script or fastchess, and
# waits up to 20 s for the script to end, its status in `launched_status`.
hold_then()
{
  local tmp="$1" polls=0
  while [[ ! -e "$tmp/stub_holding" ]] && ((polls < 200)); do sleep 0.1; polls=$((polls + 1)); done
  case "$3" in
    group) kill "-$2" -- "-$launched" ;;
    script) kill "-$2" "$launched" ;;
    fastchess) kill "-$2" "$(cat "$tmp/fastchess_pid")" ;;
  esac
  polls=0
  while kill -0 "$launched" 2> /dev/null && ((polls < 200)); do sleep 0.1; polls=$((polls + 1)); done
  if [[ ! -e "$tmp/stub_holding" ]] || kill -0 "$launched" 2> /dev/null; then
    kill -KILL -- "-$launched" "-$(cat "$tmp/fastchess_pid")" 2> /dev/null
    wait "$launched" 2> /dev/null
    return 1
  fi
  wait "$launched" 2> /dev/null
  launched_status=$?
}
sha256_hex()
{
  local d
  d="$(sha256sum "$1" 2> /dev/null || shasum -a 256 "$1")"
  echo "${d%% *}"
}
# One line a game, a side named by its role: each sandbox's shas are its own.
game_lines()
{
  awk 'function tag(s) { s = $0; sub(/^[^"]*"/, "", s); sub(/"\][ \t\r]*$/, "", s); return s }
       function side(s) { s = tag(); return s ~ /^cand-/ ? "cand" : s ~ /^ref-/ ? "ref" : s }
       /^\[Round /{ r = tag() } /^\[White /{ w = side() } /^\[Black /{ b = side() } /^\[Result /{ x = tag() }
       /^\[Termination /{ print r, w, b, x, tag() }' "$1" 2> /dev/null
}
census_of()
{
  sed -n -e "s|$2|<out>|g" -e '/^=== /,/^forfeits /p' "$1"
}
# The unbroken run, 6 rounds, seed 424242, REF=HEAD~1, made once.
unbroken()
{
  [[ -z "${unbroken_dir:-}" ]] || return 0
  unbroken_dir="$(make_sandbox "$script_under_test")"
  model_fastchess "$unbroken_dir"
  unbroken_status="$(play_env "$unbroken_dir" "$unbroken_dir/out.txt" REF=HEAD~1 SRAND=424242 ROUNDS=6 OUT="$unbroken_dir/out")"
  if ((unbroken_status != 0)) || [[ "$(game_lines "$unbroken_dir/out/games.pgn" | grep -c '')" != 12 ]]; then
    fail "resume precondition: the unbroken run did not play its 12 games (exit $unbroken_status)"
    show "$unbroken_dir"
  fi
}
# stopped <var> <hold at> <signal> <group|script|fastchess> [<VAR=value>...]:
# a fresh sandbox, named in <var>, whose run of the unbroken shape is held
# after that game and signalled; fails the case unless the run ended non-zero.
stopped()
{
  local var="$1" at="$2" sig="$3" to="$4" tmp
  shift 4
  tmp="$(make_sandbox "$script_under_test")"
  eval "$var=\$tmp"
  model_fastchess "$tmp"
  launch_env "$tmp" "$tmp/out.txt" REF=HEAD~1 SRAND=424242 ROUNDS=6 OUT="$tmp/out" STUB_HOLD_AT="$at" "$@"
  if ! hold_then "$tmp" "$sig" "$to" || ((launched_status == 0)) \
    || [[ "$(grep -c '^\[Event ' "$tmp/out/games.pgn")" != "$at" ]]; then
    fail "$var precondition: the run was not held at game $at and ended by SIG$sig"
    show "$tmp"
    return 1
  fi
}
stop_marker()
{
  echo "SPRT-RUN-FAILED: stopped by SIG$1; resume it with RESUME=$2/out ./fastchess.sh"
}

# 49. TERM to a run's group is a stop a resume takes, and the resumed run is
#     the unbroken one game for game (S363, accepts (1) to (3)). The stop
#     leaves both snapshots in OUT, their sha256 on the banner and in the
#     record, fastchess's state saved at the stop and the record's `stopped`
#     and `saved` lines; the marker, last, names the signal. With build/ and
#     .ref-builds/ rebuilt meanwhile, the resume hands fastchess `-config
#     file=<OUT>/config.json` alone, plays the snapshots, keeps the stopped PGN
#     as games.stop1.pgn and plays game 7's round again.
if in_part 49; then
unbroken
if stopped term_dir 7 TERM group; then
  term_out="$term_dir/out"
  term_cand="$(ls "$term_out"/chesso-candidate.*)"
  term_ref="$(ls "$term_out"/chesso-reference.*)"
  term_ref_sha="$(git -C "$term_dir" rev-parse --short HEAD~1)"
  cp "$term_out/games.pgn" "$term_dir/stopped.pgn"
  if [[ "$(tail -1 "$term_dir/out.txt")" != "$(stop_marker TERM "$term_dir")" ]] \
    || ! grep -qE "^fastchess\.sh stopped TERM " "$term_out/preflight.txt" \
    || ! grep -qxF "fastchess.sh saved config sha256 $(sha256_hex "$term_out/config.json") games sha256 $(sha256_hex "$term_out/games.pgn")" "$term_out/preflight.txt" \
    || [[ "$(grep -c '"wins"' "$term_out/config.json")" != 1 ]]; then
    fail "49: the stop did not end on its marker with the state saved and its digests recorded"
    show "$term_dir"
  fi
  if ! cmp -s "$term_cand" "$term_dir/build/src/chesso" || ! cmp -s "$term_ref" "$term_dir/.ref-builds/$term_ref_sha/build/src/chesso"; then
    fail "49: the stop did not leave both snapshots, byte-equal to what was built, in $term_out"
  fi
  for side in "cand candidate $term_cand" "ref reference $term_ref"; do
    read -r short long path <<< "$side"
    digest="$(sha256_hex "$path")"
    if ! grep -qE "^sha256     $short +$digest  $path\$" "$term_dir/out.txt" \
      || ! grep -qxF "fastchess.sh $long sha256 $digest $path" "$term_out/preflight.txt"; then
      fail "49: the $long's sha256 is not on the banner and in the record"
    fi
  done
  stub_engine "$term_dir/build/src/chesso" 0000000 rebuilt-tree
  stub_engine "$term_dir/.ref-builds/$term_ref_sha/build/src/chesso" 0000000 rebuilt-ref
  term_status="$(play_env "$term_dir" "$term_dir/resume.txt" RESUME="$term_out")"
  if ((term_status != 0)) || [[ "$(tail -1 "$term_dir/resume.txt")" != "SPRT-RUN-DONE full $term_out" ]]; then
    fail "49: the resume did not reach the run's marker (exit $term_status)"
    sed 's/^/    /' "$term_dir/resume.txt" >&2
  elif [[ "$(cat "$term_dir/fastchess_args")" != "-config"$'\n'"file=$term_out/config.json" ]] \
    || [[ "$(cat "$term_dir/fastchess_cwd")" != "$term_out" ]]; then
    fail "49: the resume did not run fastchess -config file=$term_out/config.json alone, in OUT"
  elif ! grep -qx working-tree "$term_dir/fastchess_engines" || ! grep -qx "ref-build $term_ref_sha" "$term_dir/fastchess_engines"; then
    fail "49: the resume did not play the snapshots: [$(tr '\n' ' ' < "$term_dir/fastchess_engines")]"
  elif ! diff <(game_lines "$unbroken_dir/out/games.pgn") <(game_lines "$term_out/games.pgn") > "$term_dir/games.diff" \
    || ! diff <(census_of "$unbroken_dir/out.txt" "$unbroken_dir/out") <(census_of "$term_dir/resume.txt" "$term_out") >> "$term_dir/games.diff"; then
    fail "49: the pooled games or the census are not the unbroken run's: $(cat "$term_dir/games.diff")"
  elif ! cmp -s "$term_dir/stopped.pgn" "$term_out/games.stop1.pgn" \
    || ! grep -qx 'fastchess.sh stop 1 counted 6 pairs 3 rounds-twice none rounds-never none' "$term_out/preflight.txt" \
    || ! grep -q '^fastchess\.sh segment 2 counted-before 6 started ' "$term_out/preflight.txt" \
    || ! grep -q '^segments  2 after games.pgn.s games 0 6; counted 12 pairs 6,' "$term_dir/resume.txt"; then
    fail "49: the stop's PGN, record lines or segment line are not as the stop left them"
    sed 's/^/    /' "$term_out/preflight.txt" "$term_dir/resume.txt" >&2
  fi
fi
fi

# 50. TERM to the script's PID alone is the same stop, and a second stop and
#     resume number the segments, the pooled run still the unbroken one.
if in_part 50; then
unbroken
if stopped twice_dir 5 TERM script; then
  launch_env "$twice_dir" "$twice_dir/resume1.txt" RESUME="$twice_dir/out" STUB_HOLD_AT=9
  if ! hold_then "$twice_dir" TERM group || [[ "$(tail -1 "$twice_dir/resume1.txt")" != "$(stop_marker TERM "$twice_dir")" ]]; then
    fail "50 precondition: the first resume was not held at game 9 and stopped"
    sed 's/^/    /' "$twice_dir/resume1.txt" >&2
  else
    twice_status="$(play_env "$twice_dir" "$twice_dir/resume2.txt" RESUME="$twice_dir/out")"
    if ((twice_status != 0)) || [[ "$(tail -1 "$twice_dir/resume2.txt")" != "SPRT-RUN-DONE full $twice_dir/out" ]]; then
      fail "50: the second resume did not reach the marker (exit $twice_status)"
      sed 's/^/    /' "$twice_dir/resume2.txt" >&2
    elif ! diff <(game_lines "$unbroken_dir/out/games.pgn") <(game_lines "$twice_dir/out/games.pgn") > /dev/null \
      || ! grep -qx 'fastchess.sh stop 2 counted 8 pairs 4 rounds-twice none rounds-never none' "$twice_dir/out/preflight.txt" \
      || ! grep -q '^fastchess\.sh segment 3 counted-before 8 started ' "$twice_dir/out/preflight.txt" \
      || [[ ! -s "$twice_dir/out/games.stop2.pgn" ]]; then
      fail "50: three segments are not the unbroken run, or the second stop is not recorded as stop 2"
      sed 's/^/    /' "$twice_dir/out/preflight.txt" >&2
    fi
  fi
fi
fi

# 51. A resume refuses by name, before fastchess and with no file changed: a
#     setting beside it, a directory with no record, a snapshot or the kernel
#     moved, a BARE_FEN run, a state or PGN changed since the stop, a state
#     whose nine counts are not the PGN's though its digest is re-recorded, a
#     lock left, and a run that ended; each staging is undone and the same
#     resume then reaches its marker. A run whose fastchess was sent SIGINT
#     itself, which the script cannot tell from a fatal error, is void.
if in_part 51; then
if stopped refuse_dir 7 TERM group; then
  refuse_out="$refuse_dir/out"
  refuse_cand="$(ls "$refuse_out"/chesso-candidate.*)"
  refuse_ref="$(ls "$refuse_out"/chesso-reference.*)"
  mkdir -p "$refuse_dir/keep" "$refuse_dir/norecord"
  cp -p "$refuse_cand" "$refuse_ref" "$refuse_out/config.json" "$refuse_out/preflight.txt" "$refuse_dir/keep/"
  refusal()
  {
    local label="$1" words="$2" status before
    shift 2
    before="$(cd "$refuse_out" && cksum games.pgn config.json 2>&1)"
    status="$(play_env "$refuse_dir" "$refuse_dir/refused.txt" RESUME="${resume_dir:-$refuse_out}" "$@")"
    if [[ -e "$refuse_dir/fastchess_invoked" ]] || ((status == 0)) \
      || ! grep -q "^SPRT-RUN-FAILED: .*$words" "$refuse_dir/refused.txt"; then
      fail "51 ($label): not refused by [$words] before fastchess (exit $status)"
      sed 's/^/    /' "$refuse_dir/refused.txt" >&2
    elif [[ "$(cd "$refuse_out" && cksum games.pgn config.json 2>&1)" != "$before" ]]; then
      fail "51 ($label): the refused resume changed games.pgn or config.json"
    fi
  }
  refusal "a setting" "REF beside RESUME is refused" REF=HEAD~1
  resume_dir="$refuse_dir/norecord" refusal "no record" "holds no single 'out' line"
  printf 'x' >> "$refuse_cand"
  refusal "the candidate" "the candidate $refuse_cand is not the one the run started with"
  cp -p "$refuse_dir/keep/$(basename "$refuse_cand")" "$refuse_cand"
  printf 'x' >> "$refuse_ref"
  refusal "the reference" "the reference $refuse_ref is not the one the run started with"
  cp -p "$refuse_dir/keep/$(basename "$refuse_ref")" "$refuse_ref"
  printf '#!/bin/sh\n[ "$1" = -r ] && { echo 0.0.0-another; exit 0; }\nexec %s "$@"\n' "$(command -v uname)" > "$refuse_dir/stub/uname"
  chmod +x "$refuse_dir/stub/uname"
  refusal "the kernel" "the kernel reads '0.0.0-another'"
  rm -f "$refuse_dir/stub/uname"
  sed 's/ bare_fen 0$/ bare_fen 1/' "$refuse_dir/keep/preflight.txt" > "$refuse_out/preflight.txt"
  refusal "BARE_FEN" "played BARE_FEN=1"
  cp -p "$refuse_dir/keep/preflight.txt" "$refuse_out/preflight.txt"
  echo >> "$refuse_out/config.json"
  refusal "the state changed" "config.json or games.pgn in $refuse_out is not what the stop saved"
  # A win made a loss, the totals kept and the digest re-recorded, so the
  # comparison with the PGN is what answers.
  awk '/"wins":/ { w = $2 + 0 } /"losses":/ { l = $2 + 0 } { line[NR] = $0 }
       END { for (i = 1; i <= NR; i++) {
               if (line[i] ~ /"wins":/) sub(/[0-9]+/, w > 0 ? w - 1 : w + 1, line[i])
               if (line[i] ~ /"losses":/) sub(/[0-9]+/, w > 0 ? l + 1 : l - 1, line[i])
               print line[i] } }' "$refuse_dir/keep/config.json" > "$refuse_out/config.json"
  sed "s/^fastchess\.sh saved config sha256 [0-9a-f]*/fastchess.sh saved config sha256 $(sha256_hex "$refuse_out/config.json")/" \
    "$refuse_dir/keep/preflight.txt" > "$refuse_out/preflight.txt"
  if [[ "$(diff "$refuse_dir/keep/config.json" "$refuse_out/config.json" | grep -c '^>')" != 2 ]]; then
    fail "51 (nine counts) precondition: a win was not made a loss"
  fi
  refusal "nine counts" "does not read consistent (DEC-362 (3)): games.pgn's counted games read"
  cp -p "$refuse_dir/keep/config.json" "$refuse_dir/keep/preflight.txt" "$refuse_out/"
  mkdir "$refuse_out/run.lock"
  refusal "a lock" "run.lock exists"
  rmdir "$refuse_out/run.lock"
  refuse_status="$(play_env "$refuse_dir" "$refuse_dir/final.txt" RESUME="$refuse_out")"
  if ((refuse_status != 0)) || [[ "$(tail -1 "$refuse_dir/final.txt")" != "SPRT-RUN-DONE full $refuse_out" ]]; then
    fail "51 (control): with every staging undone the resume did not reach its marker (exit $refuse_status)"
    sed 's/^/    /' "$refuse_dir/final.txt" >&2
  else
    refusal "ended" "the run in $refuse_out has ended (SPRT-RUN-DONE full $refuse_out)"
  fi
fi
if stopped direct_dir 7 INT fastchess; then
  direct_status="$(play_env "$direct_dir" "$direct_dir/resume.txt" RESUME="$direct_dir/out")"
  if [[ -e "$direct_dir/fastchess_invoked" ]] || ((direct_status == 0)) \
    || ! grep -q '^SPRT-RUN-FAILED: the run in .* was not stopped by this script' "$direct_dir/resume.txt"; then
    fail "51 (SIGINT to fastchess): a run this script did not stop was resumed (exit $direct_status)"
    sed 's/^/    /' "$direct_dir/resume.txt" >&2
  fi
fi
fi

# 52. A resumed run's void reads every segment: a disconnect in a game the
#     stop's state counted, and one in game 7, which it did not and which
#     games.stop1.uncounted.pgn keeps, each void it, and a final state one win
#     off the pooled PGN fails it by name.
if in_part 52; then
for crash in 3 7; do
  if stopped void_dir 7 TERM group STUB_CRASH_AT="$crash"; then
    void_status="$(play_env "$void_dir" "$void_dir/resume.txt" RESUME="$void_dir/out")"
    if ((void_status == 0)) || ! grep -q '^SPRT-RUN-INVALID: 1 crashes/disconnects' "$void_dir/resume.txt" \
      || [[ "$(tail -1 "$void_dir/resume.txt")" != "SPRT-RUN-FAILED: the run is void: "* ]]; then
      fail "52 (game $crash): a disconnect in segment 1 did not void the resumed run"
      sed 's/^/    /' "$void_dir/resume.txt" >&2
    fi
    rm -rf "$void_dir"
  fi
done
if stopped skew_dir 7 TERM group; then
  skew_status="$(play_env "$skew_dir" "$skew_dir/resume.txt" RESUME="$skew_dir/out" STUB_SKEW=1)"
  if ((skew_status == 0)) || ! grep -q "^SPRT-RUN-FAILED: the pooled games.pgn does not hold fastchess's final state: " "$skew_dir/resume.txt"; then
    fail "52 (skew): a final state one win off the pooled games was not refused by name"
    sed 's/^/    /' "$skew_dir/resume.txt" >&2
  fi
fi
fi

# 53. Neither a HUP passed on nor a kill that finds fastchess's group already
#     empty fails a run that ends well (S363's round 3). The script is started
#     with HUP at its default, so its trap is set; the model notes that the HUP
#     reached it. The race is made certain by a BASH_ENV whose `kill` ends the
#     group, then reports the failure a kill to an emptied group would.
if in_part 53; then
hup_dir="$(make_sandbox "$script_under_test")"
model_fastchess "$hup_dir"
set -m
(cd "$hup_dir" && exec env "${unset_env[@]}" PATH="$hup_dir/stub:$PATH" REF=HEAD~1 SRAND=424242 ROUNDS=6 \
  OUT="$hup_dir/out" STUB_HUP_AT=5 python3 -I -c 'import os, signal
signal.signal(signal.SIGHUP, signal.SIG_DFL)
os.execv("./fastchess.sh", ["./fastchess.sh"])' > "$hup_dir/out.txt" 2>&1) &
launched=$!
set +m
polls=0
while [[ ! -e "$hup_dir/stub_holding" ]] && ((polls < 200)); do sleep 0.1; polls=$((polls + 1)); done
kill -HUP "$launched"
sleep 0.5
touch "$hup_dir/hup_sent"
polls=0
while kill -0 "$launched" 2> /dev/null && ((polls < 200)); do sleep 0.1; polls=$((polls + 1)); done
kill -KILL -- "-$launched" 2> /dev/null
wait "$launched" 2> /dev/null
hup_status=$?
if [[ ! -e "$hup_dir/stub_hup" ]]; then
  fail "53 (HUP) precondition: the HUP was not passed on to fastchess"
  show "$hup_dir"
elif ((hup_status != 0)) || [[ "$(tail -1 "$hup_dir/out.txt")" != SPRT-RUN-DONE* ]]; then
  fail "53 (HUP): a run that ended well after a HUP did not end on SPRT-RUN-DONE (exit $hup_status)"
  sed 's/^/    /' "$hup_dir/out.txt" >&2
fi
race_dir="$(make_sandbox "$script_under_test")"
model_fastchess "$race_dir"
cat > "$race_dir/kill_env" << 'ENV'
kill() {
  if [[ "$1" == -TERM && "$2" == -- ]]; then builtin kill "$@"; : > "$BASH_ENV.fired"; return 1; fi
  builtin kill "$@"
}
ENV
race_status="$(play_env "$race_dir" "$race_dir/out.txt" REF=HEAD~1 SRAND=424242 ROUNDS=6 OUT="$race_dir/out" STUB_LEAVE=1 \
  BASH_ENV="$race_dir/kill_env")"
if [[ ! -e "$race_dir/kill_env.fired" ]]; then
  fail "53 (race) precondition: end_group's kill was not reached with the group alive"
  show "$race_dir"
elif ((race_status != 0)) || [[ "$(tail -1 "$race_dir/out.txt")" != SPRT-RUN-DONE* ]]; then
  fail "53 (race): a kill that found the group empty failed a run that ended well (exit $race_status)"
  sed 's/^/    /' "$race_dir/out.txt" >&2
fi
fi

# 54. Each side is named, and its cached build found, by seven hex digits when
#     git abbreviates longer (S451). `git rev-parse --short` prints eight here
#     since 2026-12-10, so REF=<seven> looked for `.ref-builds/<eight>` and
#     built again a reference cached under seven. The sandbox sets
#     core.abbrev=8 in its own configuration to stand for that. A cache left
#     under eight digits is neither played nor cleared.
if in_part 54; then
abbrev_dir="$(make_sandbox "$script_under_test")"
stub_cmake "$abbrev_dir" ok
git -C "$abbrev_dir" config core.abbrev 8
abbrev_head="$(git -C "$abbrev_dir" rev-parse --short=7 HEAD)"
abbrev_ref="$(git -C "$abbrev_dir" rev-parse --short=7 HEAD~1)"
abbrev_head8="$(git -C "$abbrev_dir" rev-parse --short HEAD)"
abbrev_ref8="$(git -C "$abbrev_dir" rev-parse --short HEAD~1)"
if ((${#abbrev_head} != 7 || ${#abbrev_ref} != 7 || ${#abbrev_head8} != 8 || ${#abbrev_ref8} != 8)) \
  || [[ "$abbrev_ref8" != "$abbrev_ref"* || ! -x "$abbrev_dir/.ref-builds/$abbrev_ref/build/src/chesso" ]]; then
  fail "54 precondition: the sandbox does not print eight digits [$abbrev_head8 $abbrev_ref8] beside seven [$abbrev_head $abbrev_ref], or holds no .ref-builds/$abbrev_ref"
else
  abbrev_status="$(run_sandbox "$abbrev_dir" "$abbrev_ref")"
  if ((abbrev_status != 0)); then
    fail "54 (REF=$abbrev_ref): the script exited $abbrev_status"
    show "$abbrev_dir"
  elif [[ -e "$abbrev_dir/cmake_invoked" ]] || ! grep -q -x -- "ref-build $abbrev_ref" "$abbrev_dir/fastchess_engines"; then
    fail "54 (REF=$abbrev_ref): the reference cached at .ref-builds/$abbrev_ref was not the one played, unbuilt"
    show "$abbrev_dir"
  elif ! grep -q -x -- "name=cand-$abbrev_head" "$abbrev_dir/fastchess_args" \
    || ! grep -q -x -- "name=ref-$abbrev_ref" "$abbrev_dir/fastchess_args"; then
    fail "54 (REF=$abbrev_ref): fastchess was not handed name=cand-$abbrev_head and name=ref-$abbrev_ref: [$(grep '^name=' "$abbrev_dir/fastchess_args" | tr '\n' ' ')]"
  fi

  # CAND and REF spelled with eight digits are named and found by seven.
  rm -rf "$abbrev_dir/out" "$abbrev_dir/cmake_invoked"
  abbrev_status="$(CAND="$abbrev_head8" run_sandbox "$abbrev_dir" "$abbrev_ref8")"
  if ((abbrev_status != 0)); then
    fail "54 (CAND=$abbrev_head8 REF=$abbrev_ref8): the script exited $abbrev_status"
    show "$abbrev_dir"
  elif [[ -e "$abbrev_dir/cmake_invoked" ]] \
    || [[ "$(grep '^ref-build ' "$abbrev_dir/fastchess_engines" | tr '\n' ' ')" != "ref-build $abbrev_head ref-build $abbrev_ref " ]]; then
    fail "54 (CAND=$abbrev_head8 REF=$abbrev_ref8): the two builds cached under seven digits were not the ones played, unbuilt"
    show "$abbrev_dir"
  elif ! grep -q -x -- "name=cand-$abbrev_head" "$abbrev_dir/fastchess_args" \
    || ! grep -q -x -- "name=ref-$abbrev_ref" "$abbrev_dir/fastchess_args"; then
    fail "54 (CAND=$abbrev_head8 REF=$abbrev_ref8): fastchess was not handed name=cand-$abbrev_head and name=ref-$abbrev_ref: [$(grep '^name=' "$abbrev_dir/fastchess_args" | tr '\n' ' ')]"
  fi
fi

# A reference cached under eight digits only, as a run between 2026-12-10 and
# S451 left one: the seven-digit build is made beside it, and it is left whole.
abbrev8_dir="$(make_sandbox "$script_under_test")"
stub_cmake "$abbrev8_dir" ok
git -C "$abbrev8_dir" config core.abbrev 8
abbrev8_ref="$(git -C "$abbrev8_dir" rev-parse --short=7 HEAD~1)"
abbrev8_long="$(git -C "$abbrev8_dir" rev-parse --short HEAD~1)"
git -C "$abbrev8_dir" worktree remove --force "$abbrev8_dir/.ref-builds/$abbrev8_ref"
git -C "$abbrev8_dir" worktree add --detach -q "$abbrev8_dir/.ref-builds/$abbrev8_long" HEAD~1
mkdir -p "$abbrev8_dir/.ref-builds/$abbrev8_long/build/src"
printf 'CHESSO_ARCH:STRING=native\nCHESSO_TUNE:BOOL=OFF\n' > "$abbrev8_dir/.ref-builds/$abbrev8_long/build/CMakeCache.txt"
stub_engine "$abbrev8_dir/.ref-builds/$abbrev8_long/build/src/chesso" "$abbrev8_long" "ref-build $abbrev8_long"
if ((${#abbrev8_long} != 8)) || [[ -e "$abbrev8_dir/.ref-builds/$abbrev8_ref" ]]; then
  fail "54 precondition: [$abbrev8_long] is not eight digits, or .ref-builds/$abbrev8_ref is still there"
else
  abbrev_status="$(run_sandbox "$abbrev8_dir" "$abbrev8_ref")"
  if ((abbrev_status != 0)); then
    fail "54 (eight-digit cache): the script exited $abbrev_status"
    show "$abbrev8_dir"
  elif ! grep -q -x -- "fresh-build $abbrev8_ref" "$abbrev8_dir/fastchess_engines"; then
    fail "54 (eight-digit cache): the reference was not built afresh under .ref-builds/$abbrev8_ref"
    show "$abbrev8_dir"
  elif [[ ! -x "$abbrev8_dir/.ref-builds/$abbrev8_long/build/src/chesso" ]] \
    || ! git -C "$abbrev8_dir" worktree list --porcelain | grep -q -x -E "worktree .*/\.ref-builds/$abbrev8_long"; then
    fail "54 (eight-digit cache): .ref-builds/$abbrev8_long was not left whole and registered"
    show "$abbrev8_dir"
  fi
fi
fi

# Each sandbox by name; a part made only its own cases' (S440).
for sandbox in abbrev_dir abbrev8_dir hup_dir race_dir unbroken_dir term_dir twice_dir refuse_dir direct_dir void_dir skew_dir docs_dir stale_dir aa_note_dir type_dir short_dir stamp_dir reap_dir env_bounds_dir env_cap_dir s283_dir refusal_dir golden_dir \
  relay_dir nochess_dir badfen_dir noted_dir \
  pad_dir pad_ref_dir pad_cand_dir \
  wt_dir clean_wt_dir untracked_dir \
  reached_dir default_dir clean_dir older_dir \
  explicit_dir aa_dir nogit_dir seed_dir \
  override_dir pgn_dir rounds_dir tc_dir hash_dir \
  cand_dir same_dir same_aa_dir build_dir \
  dirty_ref_dir moved_ref_dir arch_ref_dir valid_ref_dir \
  config_dir wrongid_dir oldid_dir crash_dir census_dir abort_dir; do
  if [[ -n "${!sandbox:-}" ]]; then
    rm -rf "${!sandbox}"
  fi
done

if ((failures > 0)); then
  echo "$script_under_test: $failures assertion(s) failed" >&2
  exit 1
fi

if [[ "$part" != all ]]; then
  echo "$script_under_test: part $part, cases${part_cases% } of the $last_case properties hold"
  exit 0
fi
echo "$script_under_test: $last_case properties hold -- reaches fastchess, aborts non-zero, defaults REF to HEAD, dates each side from its own commit, refuses a clean-tree A/A however the ref is spelled, honours AA=1, marks an abort with no git, prints and passes the seed, records nodes and time left, runs fixed rounds without an SPRT, passes TC and HASH through to the engines with their defaults intact, plays CAND's own build undecorated, refuses CAND at REF on a dirty tree, builds an uncached commit on either side, stops on a failed build before a game is played, adjudicates resignation two-sided, rebuilds a cached reference that is dirty, moved or configured differently while playing a valid one unbuilt, prints and propagates the candidate's configuration, refuses a side whose id name is another commit, voids a run on a crash and still marks it, reads the load average, names a working-tree candidate by HEAD and the blob of the diff it saved, plays both sides through a snapshot of the bare-FEN relay only when BARE_FEN=1, refuses that run without python-chess or with another value, voids it when the relay passed a position unrewritten, prints whether each side pads its branches, plays SPRT_BOUNDS and SPRT_ROUNDS as the pair and the cap of a run with no mode argument and prints both, refuses either beside a mode, beside ROUNDS or malformed, with neither set hands fastchess the argv it was handed before S284 in every mode, leaves no engine of a fastchess killed by a signal running, refuses a stamp under 7 characters or a -dirty its own test does not bear out, refuses HEAD against a tree whose change reaches no binary, refuses a candidate that is not a plain Release build and prints its build type and compiler, rebuilds a reference that is not one or whose compiler changed, refuses an A/A across commits that differ in nothing that reaches the binary, refuses a binary older than a source, and names each side and finds its cached build by seven hex digits where git abbreviates to eight"
