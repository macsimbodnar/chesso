#!/usr/bin/env bash
set -euo pipefail

# Plays chesso in a gauntlet against reference engines with published CCRL
# Blitz ratings and solves the result into an absolute rating with ordo.
#
#   ./rating.sh --bracket        short run, no anchors, checks the set brackets
#   ./rating.sh                  rated run, solves and sweeps the anchors
#   TC=2+1 ./rating.sh           pick the time control
#
# S087, DEC-067, DEC-068.
#
# WHAT THIS IS FOR, AND WHAT fastchess.sh IS FOR. fastchess.sh answers "is this
# commit stronger than that one" and is the per-change gate. It cannot answer
# "how strong is chesso", because both sides of it are chesso. This answers that
# and is not a gate: it is run after a milestone, not before a commit.
#
# The two numbers are not comparable. ordo's intervals are trinomial; every SPRT
# verdict here runs model=normalized and reports nElo. Never quote one against
# the other.

repo="$(cd "$(dirname "$0")" && pwd)"
manifest="${MANIFEST:-$repo/references.tsv}"
book="$repo/books/8moves_v3.pgn"
candidate="$repo/build/src/chesso"

tc="${TC:-10+0.2}"

# The terminal marker, armed before the first command that can fail. S177: this
# used to be a fail() defined 60 lines further down and a cleanup-only trap
# another 50 after that, and on a machine without GNU coreutils the script died
# at `all_cores="$(nproc)"` -- exit 127, no marker, and under the WATCHERS rule
# a detached run's watcher spinning to its ceiling on the silence
# (2026-09-03_adversarial-F03; the class S167 removed for fastchess.sh). Every
# exit now prints one marker: fail() and the DONE paths mark themselves, and the
# trap covers whatever reached neither. `marked` is read rather than `$?`
# because bash 3.2's EXIT trap sees `$? == 0` for a `set -u` abort (S167).
marked=0
fail() { marked=1; echo "RATING-RUN-FAILED: $*" >&2; exit 1; }
trap 'status=$?
      [[ -n "${snapshot:-}" ]] && rm -f "$snapshot"
      [[ -n "${tree_index:-}" ]] && rm -f "$tree_index"
      if ((marked == 0)); then
        echo "RATING-RUN-FAILED: exited $status before the run could report" >&2
        ((status != 0)) || status=1
      fi
      exit $status' EXIT

# 128 MB, deliberately unlike fastchess.sh's 16. The two scripts match
# different invariants and S105 is where they parted. CCRL Blitz runs its
# engines at 128 to 256 MB (DEC-089, read from the live conditions page), and
# this script's whole job is to reproduce the list's absolute regime, so it
# takes the list's number. fastchess.sh matches table *pressure* instead --
# overwrites per entry at its own much shorter control -- which lands it at 16
# (DEC-088). Raised here from 64, which matched neither.
hash_mb=128

# Every core the machine reports, DEC-050, exactly as fastchess.sh. CONCURRENCY
# overrides.
#
# DEC-067 accepted this default against foreign engines knowingly: oversubscription
# need not hit both sides equally, because the side with the thinner
# time-management margin forfeits first. DEC-073 then dropped it to 6 after three
# forfeits, and DEC-075 put it back -- the owner's call to saturate the machine,
# and the drop was measured to buy nothing. Stash v21.0 forfeited 3 of its 668
# games at concurrency 12 (0.45 %) and 1 of 668 at concurrency 6 (0.15 %), and the
# concurrency-6 forfeit was a 25360 ms hang rather than a margin overrun. Load was
# never the cause. Concurrency 6 also costs 2.1x: 6.2 of 12 threads busy and
# 10.6 games/min against 22.6, measured on this machine.
#
# Counted through `sysctl` where it exists and `nproc` otherwise, fastchess.sh's
# form since S167; this script kept the bare `nproc` until S177 and died on it
# on this project's own machine.
all_cores="$(sysctl -n hw.physicalcpu 2> /dev/null || nproc 2> /dev/null || true)"
[[ -n "$all_cores" ]] || fail "cannot count cores: neither sysctl nor nproc on PATH"
concurrency="${CONCURRENCY:-$all_cores}"

# Adjudication, as fastchess.sh. Both pass `twosided=true`, and in the
# installed fastchess (daa3ea2) that does not make the engines agree.
# `ResignTracker::update` in app/src/matchmaking/match/match.hpp counts each
# ply whose mover's score is 400 or more in magnitude, of either sign, or a
# mate; `ResignTracker::resignable` waits for movecount such moves from each
# engine in a row; then `Match::adjudicate` in match.cpp gives the loss to the
# engine that just moved, on its own first score below zero. So an engine whose
# evaluation is on a different scale cannot trigger a resign alone only in that
# both must report large scores: their signs are never compared. 9 of S152's
# 12024 games fired without three moves of agreement (2026-12-03_claim-F03);
# adocs/data/S377_agreement.py counts them in a run's PGN.
#
# UNTIL 2026-09-13 EVEN THAT WAS MISSING, though this whole script depends on
# it, since chesso plays three independently scaled evaluations: `twosided`
# defaults to false in fastchess, this line did not pass it, and one engine's
# own score alone ended a game (2026-09-10 adversarial F04). Re-scored from
# `S088_rated_c6.pgn`, the run that produced the 2559: **514 of 2627 decisive
# adjudications were one-sided, 19.6 %**, chesso conceding alone 311 times and
# its opponents 203, and the direction is opponent-specific -- against Leorik
# 2.1 and the two Blunders chesso conceded alone 311 times to their 22, against
# Stash and Leorik 2.4 never once to their 181. Net one-sided concessions per
# game correlate with that anchor's solved rating at r = -0.505 on n = 5: a
# hypothesis, never considered by DEC-077, and a second candidate beside the
# time control for the 121.8 Elo anchor spread. S152's gauntlet is the first
# run where it cannot be the cause.
#
# `score=400` and `movecount=3` are unchanged and match fastchess.sh's. DEC-174.
adjudication="-draw movenumber=40 movecount=8 score=10 -resign movecount=3 score=400 twosided=true"

# ROUNDS is rounds PER PAIRING, and each round is two games with the colours
# reversed. The total is rounds x pairings x 2, so it grows with the manifest
# and is not a constant to be read off here; the run prints the derived total
# before it plays. Both defaults were quoted against a three-engine set until
# S088 and were already wrong for the four DEC-069 installed.
#
# The rated default is 334 rounds = 668 games per pairing, and that number is
# measured rather than chosen. In a gauntlet only chesso plays everybody, so the
# graph is a star and chesso's rating under a given anchor is fixed by that one
# pairing alone -- adding a rung adds an independent estimate and does not
# narrow any existing one. S087 measured 334 games per pairing at +/-34, outside
# the +/-30 the procedure requires, and 668 at +/-24 to +/-28, inside it. So 668
# is the floor for a rated run and the old 167 could not have met the criterion
# at any set size.
if [[ "${1:-}" == "--bracket" ]]; then
  mode="bracket"
  rounds="${ROUNDS:-34}"     # 68 games per pairing, enough for a 10-90 % check
else
  mode="rated"
  rounds="${ROUNDS:-334}"    # 668 games per pairing, the S087-measured floor
fi

stamp="$(date +%Y%m%d_%H%M%S)"
# Under the tree's own .tuning/, which is gitignored, and not under /tmp, which
# this machine wipes at boot: two SPRT launches were restarted on 2026-09-13
# for exactly that. The directory is the run's evidence until the owner's
# archive takes it; adocs/data/ takes the reading and report.txt. DEC-235.
outdir="${OUT:-$repo/.tuning/rating_${mode}_${stamp}}"
mkdir -p "$outdir"
pgnfile="$outdir/games.pgn"
logfile="$outdir/fastchess.log"
report="$outdir/report.txt"
console="$outdir/console.txt"

[[ -x "$candidate" ]] || fail "no candidate at $candidate, build it first"
[[ -r "$manifest" ]] || fail "no manifest at $manifest"
[[ -r "$book" ]] || fail "no book at $book"

# Written as `if`, not `command -v x || fail`: bash 3.2 does not suppress
# errexit for the `command` builtin on the left of `||`, so the old form exited
# before fail() ran and printed nothing (S167's second finding, S177 here).
if ! command -v fastchess > /dev/null; then fail "fastchess not on PATH"; fi
if ! command -v ordo > /dev/null; then fail "ordo not on PATH"; fi

# identify() below drives every engine through a GNU timeout. macOS has none;
# Homebrew's coreutils installs it as gtimeout. Resolved once, here, so a
# missing one is a named refusal before any engine is asked anything rather
# than an empty `id name` blamed on the engine.
if command -v timeout > /dev/null; then
  timeout_cmd=timeout
elif command -v gtimeout > /dev/null; then
  timeout_cmd=gtimeout
else
  fail "neither timeout nor gtimeout on PATH -- brew install coreutils on macOS"
fi

# Ask each binary what it is, before playing a single game.
#
# The filename is not evidence. The first install of this set put the Rustic
# workspace development build at /usr/games/rustic -- it answers `id name engine
# 3.99.36`, has no published rating, and would have been anchored at the tag
# build's 1792. A gauntlet whose opponent is not the engine the anchor belongs
# to produces a number that looks fine and means nothing.
#
# `quit` GOES ONLY AFTER THE ENGINE HAS ANSWERED, S370. Until then `uci` and
# `quit` went in one write, and on 2026-12-02 Asymptote 0.8 and Daydreamer
# 2.0.0-pre2 printed nothing to it: each acts on a `quit` already in its input
# before it answers, and answers in full when `quit` comes later -- the race
# TOOLCHAIN.md's "The chess oracle, and the one way to ask it that lies" names
# for `go`, reached through `uci`. So the engine's answer goes to a scratch
# file the writer can read, and the writer sends `uci`, polls that file every
# 0.05 s, and sends `quit` once `uciok` is in it, once the engine has ended
# (`ended`, written when the limit returns), or after 100 polls, a backstop
# the engine's own limit reaches first. A quick engine costs one poll, where
# a fixed pause before `quit` would cost its whole length every time. Every
# wait is bounded, nothing is left running in the background, and the scratch
# directory is removed before identify() returns. Status 2, and no name, when
# no scratch directory can be made, so the caller does not blame the engine.
#
# `|| true` is not swallowing an error, it is the point: no status the probe
# ends on is a verdict. Not every engine exits on `quit` -- Blunder 8.5.5 does
# not -- so `timeout` returns 124 for a probe that in fact succeeded and printed
# the name, and under `set -euo pipefail` that 124 once propagated out of the
# command substitution and killed the script with no message and a zero-byte
# log. Since S370 the engine's side of the pipe ends on writing `ended`, which
# keeps the 124 off it, and the writer's side ends on SIGPIPE, 141, whenever an
# engine answers and exits without reading its input, as most stubs in
# tests/test_rating_script.sh do. The probe's real result is the string, and
# an empty string is checked for by the caller.
identify() {
  local dir
  dir="$(mktemp -d "${TMPDIR:-/tmp}/chesso-identify.XXXXXX")" || return 2
  {
    {
      printf 'uci\n'
      polls=0
      until grep -q '^uciok' "$dir/answer" 2> /dev/null || [[ -e "$dir/ended" ]] \
        || ((polls >= 100)); do
        sleep 0.05
        polls=$((polls + 1))
      done
      printf 'quit\n'
    } 2> /dev/null \
      | { "$timeout_cmd" -k 1 5 "$1" > "$dir/answer" 2> /dev/null; : > "$dir/ended"; }
  } || true
  { sed -n 's/^id name //p' "$dir/answer" | head -1 | tr -d '\r'; } || true
  # rm prints its own error; a scratch directory left behind refuses nothing.
  rm -rf "$dir" || true
}

names=()
bins=()
ccrl_names=()

while IFS=$'\t' read -r uci_name binary ccrl_name _source _tag _md5; do
  [[ -z "${uci_name:-}" || "${uci_name:0:1}" == "#" ]] && continue
  [[ -x "$binary" ]] || fail "manifest names $binary, which is not executable"
  got="$(identify "$binary")" \
    || fail "no scratch directory under ${TMPDIR:-/tmp} to ask $binary for its name"
  [[ -n "$got" ]] || fail "$binary printed no 'id name' line within 5s of 'uci'"
  [[ "$got" == "$uci_name" ]] \
    || fail "$binary says 'id name $got', manifest says '$uci_name'"
  names+=("$uci_name")
  bins+=("$binary")
  ccrl_names+=("$ccrl_name")
done < "$manifest"

((${#names[@]} >= 3)) || fail "need at least 3 reference engines, manifest has ${#names[@]}"

# Snapshot the candidate before playing a single game. fastchess spawns the
# engine once per game, so pointing it at build/ lets a rebuild swap the engine
# mid-run and mix two versions into one result. fastchess.sh's own comment above
# `snapshot` has the incident this comes from.
snapshot="$(mktemp "${TMPDIR:-/tmp}/chesso-rated.XXXXXX")"
cp "$candidate" "$snapshot"
chmod +x "$snapshot"
# Removed on every exit by the trap armed at the top.

# WHAT THE CANDIDATE IS, ASKED OF THE SNAPSHOT BEFORE THE FIRST GAME. Until
# S349 the opponents above were asked and chesso was not: the banner printed
# git's HEAD, so a build/ left from an earlier commit was rated under the
# checkout's sha, and nothing in the report or the PGN could show it -- the
# PGN's name was the literal `chesso` (2026-12-01_adversarial-F02). S349 saw
# it happen: a 7214ce5 binary planted in build/ under HEAD d10092f was played
# and the banner read `candidate   d10092f`. DEC-020's +301 Elo is what the
# class costs when it fires, and S212 closed it for fastchess.sh only.
#
# The parse is fastchess.sh's check_identity. The engine answers
# `id name Chesso <sha>[-dirty] <arch>[ tune]`, the sha stamped by
# cmake/build_info.cmake on every build. Refused: no answer, or another
# engine's name; a stamp under 7 characters, which names no commit; a sha
# that is not HEAD's, compared as prefixes as fastchess.sh does; a `-dirty`
# that disagrees with the tree, below; and, in a rated run, the tune build,
# whose search parameters are UCI options -- a different program (DEC-118)
# and never the binary a figure is taken from. A bracket run plays it under a
# `-tune` name. One answer differs from fastchess.sh: it plays a bare `Chesso`
# because every commit before S212 answers it and its references reach them,
# but this script rates build/ of a checkout that stamps, so a bare answer is
# a binary older than the tree.
#
# `-dirty` IS CHECKED BY THE STAMP'S OWN TEST, IN BOTH DIRECTIONS.
# cmake/build_info.cmake appends it when `git diff --quiet HEAD` fails:
# tracked files against HEAD, staged or not, submodules included, untracked
# files not. The same command is asked here, so a `-dirty` binary where it
# finds nothing was built from edits no longer on disk, and a clean binary
# where it finds something was built before those edits -- each refused, and
# each cleared by a rebuild, because the rebuild stamps by this same test.
# S349's first version keyed this on the `git add -A` test below instead, and
# the two disagree: one untracked note let a stale `<HEAD>-dirty` binary
# play, a clean binary played on unbuilt tracked edits, and a file changed
# inside the tests/doctest submodule made a refusal no rebuild clears.
#
# The `git add -A` reading is fastchess.sh's since S256 and serves the banner
# and the saved diff only: the tree is what `git add -A` would commit,
# written through a scratch copy of the index so the real one is untouched,
# and dirty when it is not HEAD's. Untracked files count there because
# src/CMakeLists.txt globs `*.cpp`. The banner's old `git diff --quiet`
# compared the working tree with the index, so a fully staged tree read
# clean; S349 saw it. Every step fails loudly: an unknown answer must not
# read as clean.
head_sha="$(git -C "$repo" rev-parse --short=7 HEAD)" \
  || fail "git cannot read HEAD in $repo, so the commit to rate is unknown"
stamp_status=0
git -C "$repo" diff --quiet HEAD || stamp_status=$?
case "$stamp_status" in
  0) tracked_dirty=0 ;;
  1) tracked_dirty=1 ;;
  *) fail "git diff --quiet HEAD exited $stamp_status, so whether the candidate's stamp should read -dirty is unknown" ;;
esac
tree_index="$(mktemp "${TMPDIR:-/tmp}/chesso-index.XXXXXX")"
real_index="$(git -C "$repo" rev-parse --absolute-git-dir)/index" \
  || fail "git cannot name the index in $repo, so whether the tree is clean is unknown"
if [[ -f "$real_index" ]]; then
  cp "$real_index" "$tree_index"
else
  GIT_INDEX_FILE="$tree_index" git -C "$repo" read-tree HEAD \
    || fail "could not read HEAD into a scratch index, so whether the tree is clean is unknown"
fi
GIT_INDEX_FILE="$tree_index" git -C "$repo" add -A \
  || fail "git add -A into a scratch index failed, so whether the tree is clean is unknown"
wt_tree="$(GIT_INDEX_FILE="$tree_index" git -C "$repo" write-tree)" \
  || fail "git write-tree from the scratch index failed, so whether the tree is clean is unknown"
rm -f "$tree_index"
tree_index=""
head_tree="$(git -C "$repo" rev-parse 'HEAD^{tree}')" \
  || fail "git cannot read HEAD's tree, so whether the tree is clean is unknown"
tree_dirty=0
[[ "$wt_tree" == "$head_tree" ]] || tree_dirty=1

cand_id="$(identify "$snapshot")" \
  || fail "no scratch directory under ${TMPDIR:-/tmp} to ask the candidate $snapshot for its name"
[[ -n "$cand_id" ]] \
  || fail "the candidate $candidate printed no 'id name' line within 5s of 'uci'"
cand_engine="${cand_id%% *}"
[[ "$cand_engine" == "Chesso" ]] \
  || fail "the candidate $candidate says 'id name $cand_id', which is not this engine"
cand_rest="${cand_id#"$cand_engine"}"
cand_rest="${cand_rest# }"
cand_token="${cand_rest%% *}"
rebuild="rebuild it -- 'cmake --build build' -- and run again"
[[ -n "$cand_token" ]] \
  || fail "the candidate says 'id name $cand_id', with no build stamp: it predates S212, so it is not HEAD $head_sha; $rebuild"
cand_tune=0
if [[ "$cand_id" == *" tune" ]]; then
  cand_tune=1
fi
if ((cand_tune)) && [[ "$mode" == "rated" ]]; then
  fail "the candidate says 'id name $cand_id': the tune build, whose search parameters are UCI options (DEC-118), is never rated; rebuild build/ with -DCHESSO_TUNE=OFF and run again"
fi
cand_sha="${cand_token%-dirty}"
cand_dirty=0
[[ "$cand_sha" == "$cand_token" ]] || cand_dirty=1
if ((${#cand_sha} < 7)); then
  fail "the candidate's stamp '$cand_sha' is under 7 characters, too short to name a commit; $rebuild"
fi
if [[ "$cand_sha" != "$head_sha"* && "$head_sha" != "$cand_sha"* ]]; then
  fail "the candidate says it was built from '$cand_sha', but HEAD is '$head_sha' -- $candidate is not the commit this run would report; $rebuild"
fi
if ((cand_dirty && !tracked_dirty)); then
  fail "the candidate says '$cand_token', but 'git diff HEAD', the test its stamp is made by, finds nothing uncommitted, so it was built from edits no longer on disk; $rebuild"
fi
if ((!cand_dirty && tracked_dirty)); then
  fail "the candidate says '$cand_token', but 'git diff HEAD', the test its stamp is made by, finds uncommitted changes it was built without; rebuild it -- 'cmake --build build' -- to rate them, or revert them, and run again"
fi

# WHAT build/ WAS CONFIGURED AS, read from its cache with fastchess.sh's two
# functions (S361, 2026-12-01_tools_methods-F02). The stamp names the commit
# and the arch, and nothing here read the build type, so a Debug, `-pg` or
# sanitized build/ was rated as that commit. A setting that is not plain
# Release is refused by name; the banner prints the build type and the
# compiler, `unrecorded` when build/ has no cache.
cache_value()
{
  if [[ ! -r "$1" ]]; then
    echo "${3-}"
    return 0
  fi
  awk -v key="$2" -v absent="${3-}" 'index($0, key ":") == 1 {
                     sub(/^[^=]*=/, "", $0); print $0; found = 1; exit
                   }
                   END { if (!found) print absent }' "$1" 2> /dev/null || true
}
not_plain_release()
{
  local type flags sanitizer pgo why=""
  type="$(cache_value "$1" CMAKE_BUILD_TYPE unrecorded)"
  case "$type" in
    Release | unrecorded) ;;
    *) why="CMAKE_BUILD_TYPE '$type'" ;;
  esac
  flags="$(cache_value "$1" CMAKE_CXX_FLAGS)"
  [[ -z "$flags" ]] || why="$why${why:+, }CMAKE_CXX_FLAGS '$flags'"
  sanitizer="$(cache_value "$1" SANITIZER)"
  case "$(printf '%s' "$sanitizer" | tr '[:lower:]' '[:upper:]')" in
    "" | OFF | NO | FALSE | N | 0) ;;
    *) why="$why${why:+, }SANITIZER '$sanitizer'" ;;
  esac
  pgo="$(cache_value "$1" CHESSO_PGO)"
  case "$pgo" in
    "" | off) ;;
    *) why="$why${why:+, }CHESSO_PGO '$pgo'" ;;
  esac
  echo "$why"
}
cand_cache="${candidate%/src/chesso}/CMakeCache.txt"
cand_why="$(not_plain_release "$cand_cache")"
[[ -z "$cand_why" ]] \
  || fail "build/ is configured $cand_why ($cand_cache), and a rating is taken on a plain Release build; remove build/ and configure it as DEV_MANUAL.md's Build section gives, rebuild and run again"
# A binary older than a source is not the tree's, whatever its stamp says, as
# fastchess.sh asks it, with its words: --clean-first, since Ninja relinks
# nothing for a newer cmake/ file and the refusal would recur.
stale_paths=()
for path in src cmake CMakeLists.txt; do
  [[ ! -e "$repo/$path" ]] || stale_paths+=("$repo/$path")
done
newer=""
if ((${#stale_paths[@]} > 0)); then
  newer="$(find "${stale_paths[@]}" -type f -newer "$candidate")" \
    || fail "find failed, so whether a source is newer than $candidate is unknown"
fi
nl=$'\n'
[[ -z "$newer" ]] \
  || fail "${newer%%"$nl"*} is newer than $candidate, so the binary may not hold the tree's change; rebuild it with 'cmake --build build --clean-first' and run again"
cand_config="type $(cache_value "$cand_cache" CMAKE_BUILD_TYPE unrecorded)  cxx $(cache_value "$cand_cache" CMAKE_CXX_COMPILER unrecorded)"

# The candidate's name in the PGN, ordo's tables and fastchess's console: the
# binary's own stamp, so a PGN separated from its report still says what
# played. Prefixed `chesso-` so the solve loop's `chesso` match below holds.
cand_name="chesso-$cand_token"
if ((cand_tune)); then
  cand_name="$cand_name-tune"
fi

# WHAT A `-dirty` CANDIDATE PLAYED, SAVED BESIDE THE REPORT AS fastchess.sh
# SAVES IT (S256, DEC-254): HEAD against the tree the `git add -A` reading
# wrote, by `diff-tree`, plumbing, so untracked sources are in it and no
# diff.* setting in someone's config can change its bytes or its blob id. It
# pins the tree at launch, not the build: the stamp proves the binary was
# built on HEAD with tracked edits, and nothing proves which. A change only
# inside a submodule leaves it empty, and the banner says so.
diff_file=""
diff_blob=""
if ((cand_dirty)); then
  diff_file="$outdir/candidate.diff"
  git -C "$repo" diff-tree -r -p --binary --full-index HEAD "$wt_tree" > "$diff_file" \
    || fail "git diff-tree failed, so the candidate's diff is unknown"
  diff_blob="$(git -C "$repo" hash-object --no-filters "$diff_file")" \
    || fail "git hash-object failed on $diff_file"
fi

# What is uncommitted, for the banner: counted, so the line says what it is
# and cannot read as "these edits were rated" -- what played is the stamp.
changed_tracked="$(git -C "$repo" diff --name-only HEAD | awk 'END { print NR }')" \
  || fail "git diff --name-only HEAD failed, so what is uncommitted is unknown"
changed_untracked="$(git -C "$repo" ls-files --others --exclude-standard -- ':/' | awk 'END { print NR }')" \
  || fail "git ls-files --others failed, so what is uncommitted is unknown"

# THE LIST IS READ BEFORE THE FIRST GAME, AND ONLY THEN (S355, DEC-369 (2)).
# Until S355 a rated run first asked for the CCRL list after its games, so a
# site that did not answer cost a finished run. The page is today's copy under
# .tuning/ccrl/, fetched by tools/ccrl_rating.py when there is none -- the
# tool keeps a download only when it names every anchor -- or a page already
# in the run directory, as S152's and S267's scripts hand theirs over. It is
# read whole by the tool that reads it at the end, and must carry the list's
# "Computed on" date, which goes on the banner. The run keeps its own copy and
# the end reads that copy and fetches nothing, so a run that crosses midnight
# is solved on the list it started with.
if [[ "$mode" == "rated" ]]; then
  cache="$outdir/ccrl_list.html"
  anchors="$outdir/anchors.tsv"
  list_from="$cache"
  if [[ ! -s "$cache" ]]; then
    list_from="$repo/.tuning/ccrl/ccrl_list_$(date +%F).html"
    mkdir -p "${list_from%/*}" || fail "cannot make ${list_from%/*} for today's copy of the CCRL list"
    list_status=0
    "$repo/tools/ccrl_rating.py" --cache "$list_from" "${ccrl_names[@]}" > /dev/null || list_status=$?
    if ((list_status == 2)); then
      fail "the CCRL list could not be read before the first game, and no copy of today's is at $list_from; nothing was played -- run again once the site answers"
    fi
    ((list_status == 0)) \
      || fail "the CCRL list does not name every anchor, see above; nothing was played -- correct the CCRL name in $manifest, or remove $list_from if it is not the list, and run again"
  fi
  computed="$(grep -o 'Computed on [A-Z][a-z]* [0-9]*, [0-9]*' "$list_from" | head -1 || true)"
  [[ -n "$computed" ]] \
    || fail "$list_from has no 'Computed on' line, so it is not the list; nothing was played -- remove it and run again"
  if [[ "$list_from" != "$cache" ]]; then
    cp -p "$list_from" "$cache" || fail "cannot copy $list_from to $cache"
  fi
  "$repo/tools/ccrl_rating.py" --cache "$cache" "${ccrl_names[@]}" > "$anchors" \
    || fail "the list page $cache does not name every anchor, see above; nothing was played -- remove it and run again"
fi

# The one-minute load average against the core count, and not the sum of
# `ps -A -o %cpu=`, which is each process's average over its own lifetime: at a
# load average of 0.79 that sum read 255 here, so the guard fired on every run
# and carried no information (2026-09-10 adversarial F32). The threshold is a
# quarter of the machine, for the reason fastchess.sh's copy of this states at
# length: a match already books every core, so what matters is whether enough
# else is running that the games queue behind it. It warns and refuses nothing.
load_1min=""
if [[ -r /proc/loadavg ]]; then
  read -r load_1min _ < /proc/loadavg || load_1min=""
elif load_line="$(sysctl -n vm.loadavg 2> /dev/null)"; then
  load_1min="$(echo "$load_line" | awk '{ print $2 }')"
fi

if [[ -z "$load_1min" ]]; then
  echo "NOTE: neither /proc/loadavg nor 'sysctl -n vm.loadavg' could be read here,"
  echo "      so whether the machine is already busy has not been checked."
  echo
else
  busy_threshold="$(awk -v c="$all_cores" 'BEGIN { printf "%.2f", 0.25 * c }')"
  if awk -v l="$load_1min" -v t="$busy_threshold" 'BEGIN { exit !(l > t) }'; then
    echo "WARNING: the one-minute load average is $load_1min over $all_cores cores,"
    echo "         past the $busy_threshold this guard warns at -- a quarter of the"
    echo "         machine. A timed match on a loaded machine measures the load as"
    echo "         much as the engine."
    echo
  fi
fi

engine_args=(-engine "cmd=$snapshot" "name=$cand_name")
for i in "${!names[@]}"; do
  engine_args+=(-engine "cmd=${bins[$i]}" "name=${names[$i]}")
done

{
  echo "mode        $mode"
  echo "candidate   $cand_id"
  echo "pgn name    $cand_name"
  echo "build       $cand_config"
  if [[ -n "$diff_file" ]]; then
    if [[ -s "$diff_file" ]]; then
      echo "diff        candidate.diff beside this report, blob $diff_blob: HEAD against the tree at launch"
    else
      echo "diff        candidate.diff beside this report is empty: what 'git diff HEAD' finds is inside a submodule"
    fi
  fi
  if ((tree_dirty || tracked_dirty)); then
    echo "uncommitted at launch: $changed_tracked tracked file(s) differ from HEAD, $changed_untracked untracked"
    echo "            what played is the candidate line above; its stamp covers tracked files only"
  fi
  echo "opponents   ${names[*]}"
  echo "tc $tc  hash ${hash_mb}MB  concurrency $concurrency of $all_cores cores"
  echo "rounds $rounds  -> $((rounds * ${#names[@]} * 2)) games"
  echo "book        $(basename "$book")"
  if [[ "$mode" == "rated" ]]; then
    echo "list        ccrl_list.html beside this report, $computed${CCRL_LIST_URL:+, CCRL_LIST_URL=$CCRL_LIST_URL}"
  fi
  echo "output      $outdir"
  echo "console     console.txt beside this report, fastchess's output unfiltered; the report"
  echo "            drops the blocks it prints when a PV runs past a threefold repetition or the"
  echo "            fifty-move rule or holds an illegal move, counted per kind and engine (DEC-235)"
  echo
} | tee "$report"

# option.Threads is deliberately absent. None of the reference engines exposes
# it -- they are single-threaded by construction -- and chesso's is min 1 max 1.
# Sending an option an engine does not have is a way to lose a game to a
# protocol error rather than to strength. DEC-068.
#
# The console goes to console.txt whole and to the report through
# tools/trim_console.py, which drops the four-line block fastchess prints each
# time an engine's PV runs past a threefold repetition or the fifty-move rule,
# and the block of the same shape it prints when a move in an engine's PV is
# illegal, and counts each per rule or warning and engine where the output
# ends. S240's two reports were 59 MB each and 98.9 % that block -- 55065 of
# them, each repeating the game's move list, from the anchors' PVs -- and
# nothing read them; the PGN has the moves. S152's claim kept 14787 of the
# illegal-PV blocks, all Nawito 22.07's, 16 MB of its report (DEC-386). The
# broken-instrument check below reads fastchess's log, not the report. Under
# `pipefail` fastchess's status still decides the pipeline: the filter and
# both tees exit 0 whenever fastchess ran at all. DEC-235.
#
# FASTCHESS RUNS IN A PROCESS GROUP OF ITS OWN, AND WHAT IT LEAVES THERE IS
# ENDED (S371). It ends its engines when it finishes, stops on an exception or
# catches SIGINT, and on nothing else: on 2026-12-02 S152's third probe's
# fastchess died of SIGPIPE and ten engines ran on into the next launch. They
# keep its group. run_reaped makes that group with `set -m`, waits for
# fastchess, then sends the group TERM, waits up to two seconds and sends KILL.
# Only fastchess's descendants are in it -- not this script, the filter or a
# watcher -- and the kernel gives its id, fastchess's PID, to no new process
# while it has a member. A Ctrl-C reaches run_reaped and not the group, so it
# passes INT, TERM and HUP on. A KILL to this script's group does not reach it.
# fastchess.sh carries the same two functions.
end_group()
{
  case "$1" in
    "" | *[!0-9]* | 0 | 1) echo "end_group: '$1' is not fastchess's group" >&2; return 1 ;;
  esac
  kill -0 -- "-$1" 2> /dev/null || return 0
  kill -TERM -- "-$1"
  local polls=0
  while kill -0 -- "-$1" 2> /dev/null && ((polls < 20)); do
    sleep 0.1
    polls=$((polls + 1))
  done
  if kill -0 -- "-$1" 2> /dev/null; then kill -KILL -- "-$1"; fi
}
run_reaped()
(
  # The status is fastchess's, read by hand; a kill that finds the group
  # already empty is not a failure of the run.
  set +e
  set -m
  "$@" &
  set +m
  group=$!
  trap 'kill -INT -- "-$group"' INT
  trap 'kill -TERM -- "-$group"' TERM
  trap 'kill -HUP -- "-$group"' HUP
  wait "$group"
  status=$?
  # A trap ends the wait while fastchess still runs.
  while kill -0 "$group" 2> /dev/null; do
    wait "$group"
    status=$?
  done
  end_group "$group"
  exit "$status"
)

run_reaped fastchess \
  "${engine_args[@]}" \
  -tournament gauntlet -seeds 1 \
  -openings "file=$book" format=pgn order=random \
  -each "tc=$tc" "option.Hash=$hash_mb" \
  $adjudication \
  -rounds "$rounds" \
  -games 2 \
  -repeat \
  -concurrency "$concurrency" \
  -recover \
  -pgnout "file=$pgnfile" \
  -log "file=$logfile" \
  | tee "$console" \
  | "$repo/tools/trim_console.py" --summary \
  | tee -a "$report"

# Two different failures used to be one check, and DEC-075 split them.
#
# A CRASH, DISCONNECT, ILLEGAL MOVE OR STALL is a broken instrument. No rate of
# it is acceptable and it still voids the run at zero.
#
# A TIME FORFEIT is a real game result -- the loser ran out of clock and the
# points are genuinely the opponent's -- and is tolerated up to FORFEIT_MAX_PCT
# of an INDIVIDUAL ENGINE'S OWN GAMES. The denominator is not the run: 3
# forfeits in 3340 games is 0.09 % overall but 0.45 % of Stash's 668, so a
# whole-run threshold would tolerate sixteen of them landing on one engine while
# printing a comfortable number. DEC-075, DEC-076.
#
# The set of termination values present is still asserted rather than grepped
# for a string we guessed at, so a failure cannot hide behind a spelling nobody
# anticipated. `time forfeit` is now an expected value rather than a fatal one;
# anything outside the three still is not.
forfeit_max_pct="${FORFEIT_MAX_PCT:-1.0}"

{
  echo
  echo "=== terminations ==="
  grep -h '^\[Termination' "$pgnfile" | sort | uniq -c | sort -rn
} | tee -a "$report"

unexpected="$(grep -h '^\[Termination' "$pgnfile" \
  | grep -cvE '"(normal|adjudication|time forfeit)"' || true)"
broken="$(grep -ciE 'disconnect|stall|illegal move|crash' "$logfile" || true)"

# Not piped into tee: the exit status is the verdict and a pipeline would
# report tee's instead.
forfeit_status=0
"$repo/tools/forfeit_report.py" "$pgnfile" --max-pct "$forfeit_max_pct" \
  > "$outdir/forfeits.txt" 2>&1 || forfeit_status=$?

{
  echo "terminations outside normal/adjudication/time forfeit  $unexpected"
  echo "log lines matching disconnect, stall, illegal move or crash  $broken"
  echo
  echo "=== time forfeits per engine, against ${forfeit_max_pct} % of its own games ==="
  cat "$outdir/forfeits.txt"
} | tee -a "$report"

if ((unexpected > 0 || broken > 0 || forfeit_status != 0)); then
  {
    echo "RATING-RUN-INVALID:"
    ((unexpected > 0)) && echo "  $unexpected termination(s) outside normal, adjudication and time forfeit"
    ((broken > 0)) && echo "  $broken log line(s) matching disconnect, stall, illegal move or crash"
    ((forfeit_status == 1)) && echo "  an engine's time-forfeit rate is over ${forfeit_max_pct} % of its own games"
    ((forfeit_status == 2)) && echo "  the PGN could not be read or names no games"
    echo "A crash or a disconnect voids at zero. A forfeit rate is raised with"
    echo "FORFEIT_MAX_PCT only by a recorded decision -- DEC-075 set 1 %."
  } | tee -a "$report"
  marked=1
  echo "RATING-RUN-DONE $mode INVALID $outdir"
  exit 1
fi

if [[ "$mode" == "bracket" ]]; then
  {
    echo
    echo "=== bracketing: chesso's score against each reference ==="
    echo "Below 90 % against the strongest and above 10 % against the weakest"
    echo "means the set brackets chesso and a rated run is worth booking."
  } | tee -a "$report"
  ordo -q -p "$pgnfile" -o "$outdir/ordo_bracket.txt" -W -D -j "$outdir/h2h.txt"
  tee -a "$report" < "$outdir/h2h.txt"
  marked=1
  echo "RATING-RUN-DONE bracket OK $outdir"
  exit 0
fi

# Rated: anchors read from the list at run time, never hardcoded, and from the
# page read before the first game: without it the tool would fetch a new one.
[[ -s "$cache" ]] \
  || fail "the run's list page $cache is gone, and the end fetches nothing; the games are in $pgnfile -- put the page back and solve them by hand"
"$repo/tools/ccrl_rating.py" --cache "$cache" "${ccrl_names[@]}" > "$anchors" \
  || fail "an anchor is not on the CCRL list, see above"

{
  echo
  echo "=== anchors, from the CCRL Blitz list read before the first game, $computed ==="
  cat "$anchors"
  echo
  echo "=== chesso's solved rating, once per anchor choice ==="
} | tee -a "$report"

for i in "${!names[@]}"; do
  ccrl="${ccrl_names[$i]}"
  rating="$(awk -F'\t' -v n="$ccrl" '$1 == n { print $2 }' "$anchors")"
  [[ -n "$rating" ]] || fail "no anchor rating for $ccrl"
  solved="$outdir/ordo_anchored_$i.txt"
  ordo -q -p "$pgnfile" -o "$solved" -a "$rating" -A "${names[$i]}" \
    -s 1000 -F 95 -n "$concurrency" -W -D
  line="$(grep -E '^\s*[0-9]+\s+chesso' "$solved" || true)"
  echo "anchored on ${names[$i]} at $rating (CCRL $ccrl):  $line" | tee -a "$report"
done

{
  echo
  echo "ordo intervals are trinomial. The SPRT verdicts in this repository run"
  echo "model=normalized and report nElo. The two are never quoted against each"
  echo "other."
} | tee -a "$report"

marked=1
echo "RATING-RUN-DONE rated OK $outdir"
