#!/usr/bin/env bash
set -euo pipefail

# Plays the working tree against a reference build and runs an SPRT on the
# result.
#
#   ./fastchess.sh                  vs HEAD, gainer SPRT, elo0=0 elo1=5, hours
#   ./fastchess.sh --fast           vs HEAD, looser bounds, few hundred games
#   ./fastchess.sh --nonreg         vs HEAD, non-regression, elo0=-5 elo1=0
#   REF=HEAD~1 ./fastchess.sh       measure against some other commit instead
#   OUT=<dir> ./fastchess.sh        where the pgn and log land
#   AA=1 ./fastchess.sh             play an identical build against itself on
#                                   purpose, to calibrate the harness
#   SRAND=<n> ./fastchess.sh        replay another run's opening sequence, the
#                                   seed read off its banner
#   ROUNDS=<n> AA=1 ./fastchess.sh  fixed rounds and no SPRT: a calibration or
#                                   a drift reading, never a verdict
#   SPRT_BOUNDS="elo0=<x> elo1=<y> alpha=<a> beta=<b>" ./fastchess.sh
#                                   the SPRT's pair and error rates, in place
#                                   of the bare form's elo0=0 elo1=5 at 0.05
#   SPRT_ROUNDS=<n> ./fastchess.sh  cap the SPRT at n rounds, 2n games, in
#                                   place of the bare form's 20000, and keep
#                                   it. Neither one goes with ROUNDS or with a
#                                   mode argument; both are read below the
#                                   mode block, which says why (S284)
#   TC=32+0.32 ./fastchess.sh       play at another control; default 8+0.08
#   HASH=64 ./fastchess.sh          another hash per engine; default 16 MB
#   CAND=<ref> REF=<ref> ./fastchess.sh
#                                   play two commits against each other. The
#                                   working tree is not played and not read
#   BARE_FEN=1 ./fastchess.sh       both sides through tools/bare_fen_relay.py,
#                                   every position sent as a bare FEN (S272)
#
# WHICH BOUNDS, AND WHY THE PAIR IS NOT A DETAIL. The hypothesis pair sets the
# cost of a verdict as much as the hardware does. S068 measured one constant
# twice with the same binaries: elo0=0 elo1=5 ran 6 h 36 m over 9036 games and
# returned nothing, elo0=-5 elo1=5 returned H1 in 1 h 41 m over 2312, both at
# 1371 games/h (DEC-063). So:
#
#   default   elo0=0  elo1=5    a change claimed to gain. The published band
#                               for an engine of this strength (CPW tabulates
#                               {0,5} for top-200, {0,10} below it).
#
# THE BOUNDS ARE NORMALIZED ELO, NOT LOGISTIC ELO. `model=normalized` below is
# fastchess's default and its --help says so in as many words: "normalized -
# Uses nElo (default)". So elo0/elo1 above are nElo, and a verdict against
# elo0=-5 excludes a regression of 5 *nElo*, which is smaller in logistic Elo
# -- how much smaller depends on the draw rate and is read off each run's own
# printed pair, not from a constant: measured 3.54 at 44.75 % draws (S165's
# 18598 games) and 3.92 to 3.99 at the lower draw rates of S107, S085 and S021.
#
# The setting is deliberate and must not be changed to `logistic` to make the
# numbers read as Elo. The CPW table cited above states no scale, but its rows
# are Stockfish STC {0,2} and LTC {0.5,2.5}, which are fishtest's own bounds,
# and fishtest expresses bounds in normalized Elo. `model=normalized` is what
# makes {0,5} mean what the source it was taken from means. 2026-08-21
# adversarial F09, S157.
#   --nonreg  elo0=-5 elo1=0    a change that is not expected to gain and must
#                               not cost -- a simplification, a rewrite, a
#                               constant moved for another reason.
#   --fast    elo0=0  elo1=10   a first look, alpha=beta=0.10.
#
# Neither default brackets an effect from one side only: a bound pair that
# cannot contain the truth random-walks to the round limit. When the expected
# effect is genuinely two-sided, pass the pair in SPRT_BOUNDS and record which
# pair ran. S021 and S076, before S284, called fastchess themselves from their
# own committed scripts under adocs/data/, each with its own -sprt line.
#
# AND ONE READING THAT IS NOT A BOUND PAIR: THE LONGER CONTROL, ONCE PER BLOCK.
# A verdict that moves a pruning or reduction parameter -- a margin, depth
# bound, reduction coefficient or divisor in src/search_params.hpp deciding
# whether a node or move is searched at all, or how much shallower -- has its
# class read once more at `TC=32+0.32 HASH=64`, as one fixed 1000-pair match
# beside S199's drift point at the block boundary, never a re-take per verdict:
# an estimate with its own interval, never a verdict. The 8+0.08 SPRT decides
# whether a change ships; the longer control decides what may be written about
# its magnitude. Per verdict the rule would cost more than the whole plan --
# 13 re-takes at {-5, 0} -- which is the reason it is per block. Outside it:
# evaluation weights, ordering tables, TM_*, hash and table layout, and any
# change proved behaviour-neutral on node counts. S151, DEC-202.
#
# The reference is built from a git ref into a worktree under .ref-builds/, so
# what the number means is always attributable to a commit range. It used to be
# a binary sitting in ~/.local/bin, which drifted out of date silently and made
# every result measure an unknown amount of unrelated work.
#
# NOTE ON WHAT THIS CAN MEASURE. Games are played at a time control, so a
# change that makes the engine faster shows up here and a change that only
# reorders equal work does not. The reverse holds for fixed-nodes matches. If a
# change leaves the node count identical, this is the only tool that will see
# it; if it changes the tree, expect the result to mix the two effects.

# A MARKER ON EVERY EXIT PATH, SUCCESS AND FAILURE BOTH, because a detached run
# is watched by something that has to be able to stop (AGENTS.md WATCHERS,
# DEC-061). `marked` keeps the trap from printing a second one after fail() has
# spoken.
#
# Armed here, before the first git call, and not after the candidate snapshot
# where it used to sit. S160 put `git rev-parse --short HEAD` above the old
# trap, so a run launched outside a git checkout died `fatal: not a git
# repository` with no marker at all -- and the fallback watcher DEV_MANUAL.md
# teaches breaks only on SPRT-RUN-(DONE|FAILED), so it would have spun until
# its ceiling. Each scratch file is guarded by `-n` rather than removed
# unconditionally: `rm -f ""` is itself an error on GNU coreutils, which would
# make the trap fail on every path that exits before the file exists. The two
# engine snapshots are kept since S363: a resume plays them.
marked=0
# Set beside SPRT-RUN-DONE at the end of the file. Read by the trap, which asks
# whether the script reached that line rather than asking the shell how it died.
completed=0
fail()
{
  marked=1
  echo "SPRT-RUN-FAILED: $*" >&2
  exit 1
}

#
# THE TRAP DOES NOT TRUST THE STATUS IT IS HANDED. macOS ships bash 3.2.57, and
# there an EXIT trap reads `$? == 0` when the shell aborts on an unbound
# variable under `set -u`; bash 5 reads 1. The `set -e` shape is unaffected, so
# only the shape this trap was written for was masked -- the script printed no
# marker and exited 0, and the watcher of a detached run would have spun to its
# ceiling on that silence. Asking `completed` instead is version-independent.
# S167.
trap 'status=$?
      [[ -n "${relay_tmpdir:-}" ]] && rm -rf "$relay_tmpdir"
      [[ -n "${tree_index:-}" ]] && rm -f "$tree_index"
      [[ -n "${lock_dir:-}" ]] && rm -rf "$lock_dir"
      if ((marked == 0 && (status != 0 || completed == 0))); then
        echo "SPRT-RUN-FAILED: exited $status" >&2
        ((status != 0)) || status=1
      fi
      exit $status' EXIT

# EVERY GIT CALL IS ANCHORED TO THE SCRIPT, NOT TO THE CALLER'S DIRECTORY. They
# read cwd by default, so an absolute-path launch from inside another checkout
# stamped the banner with *that* repository's sha and date, resolved the
# reference against it and built a worktree from it -- while playing chesso's
# binary. The paths derived from $0 were already immune; the git calls were not.
#
# Done with a wrapper rather than by adding -C at each site, so a git call added
# later inherits the anchor instead of reintroducing the bug. Every `git ...`
# below is this function; `$real_git` is the real one.
#
# The binary is resolved once instead of being reached through the `command`
# builtin at each call, because bash 3.2 does not suppress errexit for `command`
# on the left of `||`. The dirty-tree probe was then `git diff --quiet HEAD ||
# diff_status=$?`, and git exits 1 there on every working-tree run -- which is
# every --fast run -- so the script died at that line, before its banner, with
# the trap above reporting success. A plain external command in the same
# position is suppressed correctly. S167. (The probe is a tree comparison
# since S256; the `||` calls on git below still depend on this.)
repo="$(cd -- "$(dirname -- "$0")" && pwd)"
real_git="$(command -v git)"
git()
{
  "$real_git" -C "$repo" "$@"
}

# A STOPPED RUN IS RESUMED BY `RESUME=<OUT> ./fastchess.sh` (S363, DEC-362).
# The record is OUT/preflight.txt's lines starting `fastchess.sh `; a wrapper
# may write its own lines there first. DEV_MANUAL.md, "A stopped run is resumed
# by the script".
sha256_of()
{
  if command -v sha256sum > /dev/null; then
    sha256sum -- "$1" | awk '{ print $1 }'
  else
    shasum -a 256 -- "$1" | awk '{ print $1 }'
  fi
}
record()
{
  printf 'fastchess.sh %s\n' "$*" >> "$record_file" || fail "cannot write $record_file"
}
# Sets `value` to the rest of the record's one line with this key.
recorded()
{
  local lines nl=$'\n'
  lines="$(grep "^fastchess\.sh $1 " "$record_file" 2> /dev/null || true)"
  [[ -n "$lines" && "$lines" != *"$nl"* ]] || fail "$record_file holds no single '$1' line; the run cannot be resumed"
  value="${lines#"fastchess.sh $1 "}"
}
# What DEC-362 (2) holds besides the binaries.
machine()
{
  echo "kernel $(uname -r)"
  echo "cores $(sysctl -n hw.physicalcpu 2> /dev/null || nproc)"
  echo "governor $(cat /sys/devices/system/cpu/cpu*/cpufreq/scaling_governor 2> /dev/null | sort -u | xargs)"
}

# pgn_pairs <pgn> <cand> <bounds> <pairs> [<out> <rest>]: the games a
# state of <pairs> pairs counts. fastchess counts a pair, one Round's two
# games, when it completes: in the last segment the first complete pairs in
# file order, the earlier segments (each starting after a game in <bounds>)
# being whole. This reproduced its report on seven concurrency-12 SPRT runs.
# The PGN is the one fastchess left at a clean exit, so every game is whole.
# It resumes at round <pairs>+1, so above concurrency 1 a few rounds are played
# twice or never; they are printed. <out> takes the counted games, <rest> the
# others. Exits 1 on a PGN that does not hold the state.
pgn_pairs()
{
  local files=("$1")
  [[ -z "${5:-}" ]] || files+=("$1")
  awk -v cand="$2" -v bounds="$3" -v want="$4" -v out="${5:-}" -v rest="${6:-}" '
    function hval(s) { sub(/^\[[A-Za-z]+ "/, "", s); sub(/"\][ \t\r]*$/, "", s); return s }
    function seg(i,  j) { for (j = nb; j > 1; j--) if (i > cb[j]) return j; return 1 }
    function cls(a, b) {
      if (a == b) return a a
      if (a == "W" || b == "W") return (a == "L" || b == "L") ? "WL" : "WD"
      return "LD"
    }
    function take(i) {
      counted[i] = 1; counted[mate[i]] = 1; pairs++; played[rnd[i]]++; if (rnd[i] + 0 > top) top = rnd[i] + 0
      tally[pts[i]]++; tally[pts[mate[i]]]++; tally[cls(pts[i], pts[mate[i]])]++
    }
    function list(s) { return s == "" ? "none" : substr(s, 2) }
    function report(  i, j, k, a, n, r, twice, never) {
      reported = 1
      for (i = 1; i <= g; i++) {
        pts[i] = res[i] == "1/2-1/2" ? "D" : ((white[i] == cand) == (res[i] == "1-0")) ? "W" : "L"
        j = seg(i)
        k = j SUBSEP rnd[i]
        if (k in open) { mate[i] = open[k]; mate[open[k]] = i; delete open[k]; order[j, ++made[j]] = i }
        else open[k] = i
      }
      for (j = 1; j < nb; j++) for (n = 1; n <= made[j]; n++) take(order[j, n])
      a = want - cb[nb] / 2
      if (a < 0 || a > made[nb]) { print "the state counts " want " pairs, and games.pgn holds " pairs + made[nb]; exit 1 }
      for (n = 1; n <= a; n++) take(order[nb, n])
      for (r = 1; r <= top; r++) if (!(r in played) && r <= want + 0) never = never "," r
      for (r = 1; r <= top; r++) if ((r in played) && (played[r] > 1 || r > want + 0)) twice = twice "," r
      printf "counted %d pairs %d wins %d losses %d draws %d", 2 * pairs, pairs, tally["W"], tally["L"], tally["D"]
      printf " penta_WW %d penta_WD %d penta_WL %d penta_DD %d penta_LD %d penta_LL %d", tally["WW"], tally["WD"], tally["WL"], tally["DD"], tally["LD"], tally["LL"]
      printf " rounds-twice %s rounds-never %s\n", list(twice), list(never)
    }
    BEGIN { nb = split(bounds, cb, " ") }
    FNR == NR {
      if ($0 ~ /^\[Event /) g++
      else if ($0 ~ /^\[White "/) white[g] = hval($0)
      else if ($0 ~ /^\[Result "/) res[g] = hval($0)
      else if ($0 ~ /^\[Round "/) rnd[g] = hval($0)
      next
    }
    FNR == 1 { report(); h = 0 }
    { if ($0 ~ /^\[Event /) h++; print > ((h in counted) ? out : rest) }
    END { if (!reported) report() }' "${files[@]}"
}
# check_state <config.json> [<out> <rest>]: DEC-362 (3), the state's games are
# twice its pairs and games.pgn's counted games carry its nine counts. Sets
# `tallied`, or `state_why` and fails.
check_state()
{
  local k n want="" pairs=0 games=0
  for k in wins losses draws penta_WW penta_WD penta_WL penta_DD penta_LD penta_LL; do
    n="$(sed -n "s/^[[:space:]]*\"$k\":[[:space:]]*\([0-9]*\),*[[:space:]]*\$/\1/p" "$1" 2> /dev/null | head -1)"
    [[ -n "$n" ]] || { state_why="$1 has no $k"; return 1; }
    want="$want $k $n"
    case "$k" in
      penta_*) pairs=$((pairs + n)) ;;
      *) games=$((games + n)) ;;
    esac
  done
  ((games == 2 * pairs)) || { state_why="its wins, losses and draws are $games games, its pairs $pairs"; return 1; }
  if ! tallied="$(pgn_pairs "$pgnfile" "$cand_name" "$bounds" "$pairs" "${2:-}" "${3:-}")"; then
    state_why="games.pgn does not hold it: $tallied"
    return 1
  fi
  [[ " $(sed -e 's/^.* wins /wins /' -e 's/ rounds-twice .*//' <<< "$tallied")" == "$want" ]] \
    || { state_why="games.pgn's counted games read '${tallied% rounds-twice*}', the state '${want# }'"; return 1; }
}

# FASTCHESS RUNS IN A PROCESS GROUP OF ITS OWN, AND WHAT IT LEAVES THERE IS
# ENDED (S371). It ends its engines when it finishes, stops on an exception or
# catches SIGINT, and on nothing else: on 2026-12-02 S152's third probe's
# fastchess died of SIGPIPE and ten engines ran on into the next launch. They
# keep its group. run_reaped makes that group with `set -m`, waits for
# fastchess, then sends the group TERM, waits up to two seconds and sends KILL.
# Only fastchess's descendants are in it -- not this script or a watcher --
# and the kernel gives its id, fastchess's PID, to no new process while it has
# a member. A KILL to this script's group does not reach it. rating.sh carries
# end_group and S371's run_reaped.
#
# THE STOP (S363): TERM to this script or its group, or a Ctrl-C. fastchess
# gets SIGINT, saves its state and ends its engines, within stop_wait seconds
# (0.2 s measured, 2.2 s with an engine thinking past its clock); then the
# state's and the PGN's digests are recorded. HUP is passed on, no stop.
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
stop_signal=""
stop_wait=20
stop_run()
{
  [[ -z "$stop_signal" ]] || return 0
  stop_signal="$1"
  record "stopped $1 $(date '+%Y-%m-%d %H:%M:%S %z')"
  kill -INT "$group" 2> /dev/null || true
}
run_reaped()
{
  local status=0 polls=0
  set -m
  "$@" &
  set +m
  group=$!
  trap 'stop_run INT' INT
  trap 'stop_run TERM' TERM
  # A kill that finds the group already empty is not a failure of the run.
  trap 'kill -HUP -- "-$group" 2> /dev/null || true' HUP
  # A trap ends the wait while fastchess still runs; the last wait's status is fastchess's.
  while kill -0 "$group" 2> /dev/null; do
    if [[ -z "$stop_signal" ]]; then
      status=0
      wait "$group" || status=$?
    elif ((polls < stop_wait * 10)); then
      sleep 0.1 || true
      polls=$((polls + 1))
    else
      break
    fi
  done
  trap - INT TERM HUP
  if [[ -n "$stop_signal" ]]; then
    kill -0 "$group" 2> /dev/null && status=124
    end_group "$group" || true
    ((status != 124)) || fail "stopped by SIG$stop_signal, and fastchess did not end within $stop_wait s of SIGINT, so it saved no state at the stop: the run is void"
    [[ -s "$outdir/config.json" && -e "$pgnfile" ]] || fail "stopped by SIG$stop_signal before fastchess saved a state: the run is void"
    record "saved config sha256 $(sha256_of "$outdir/config.json") games sha256 $(sha256_of "$pgnfile")"
    fail "stopped by SIG$stop_signal; resume it with RESUME=$outdir ./fastchess.sh"
  fi
  end_group "$group" || true
  return "$status"
}
# The invocation below stays the line `fastchess \`, which case 2 of
# tests/test_fastchess_script.sh injects before; this runs it through
# run_reaped.
fastchess()
{
  run_reaped command fastchess "$@"
}

# WHAT THE RUN COST, READ FROM THE PGN AND NOT FROM THE LOG. `-log` is
# WARN-and-above by default and comes back empty, and an empty log is
# indistinguishable from one that was never written -- grepping it for time
# losses passes for free (S089). The PGN is the record of what happened.
#
# On forfeits this census reports and does not void. Both sides here are
# chesso, so a thin time-management margin costs both about equally and is
# noise rather than bias; rating.sh voids on forfeits because there the margin
# is the opponent's too. A forfeit rate that is not near zero is still a reason
# to stop and look: 8+0.08 leaves MOVE_OVERHEAD_MS 50 about 2.5 times less room
# per move than 10+0.2 did. A crash or a disconnect is a different matter and
# after_match voids the run on it (S212, 2026-09-10_adversarial-F31).
#
# after_match serves a first launch and a resume (S363): games.pgn then holds
# every segment's counted games, and the void reads the uncounted ones too.
terminations()
{
  grep -h '^\[Termination' "$pgnfile" 2> /dev/null | sort | uniq -c | sort -rn
}

count()
{
  grep -hc "$1" "$pgnfile" 2> /dev/null || true
}

# A CRASH OR A DISCONNECT VOIDS THE RUN. A TIME FORFEIT DOES NOT, AND THE TWO
# ARE NOT THE SAME KIND OF THING. A forfeit is a real game result -- the loser
# ran out of clock and the points are genuinely the opponent's -- and here it
# costs both sides about equally, because both sides are chesso. A crash does
# not divide: only one side carries the change under test, and a run whose
# games ended because an engine died measures the death. `rating.sh` has voided
# on this since DEC-075 and this script only counted it, with a justification
# that covered forfeits alone (2026-09-10 adversarial F31). Given the two
# `position fen` crashes the same audit found, worth closing.
#
# The set of expected terminations is asserted rather than a guessed spelling
# grepped for, exactly as rating.sh does it, so a failure cannot hide behind a
# word nobody anticipated.
#
# THE MARKER STILL COMES LAST, AND THAT IS NOT DECORATION. Every watcher of a
# detached run breaks on SPRT-RUN-(DONE|FAILED) and on nothing else (DEC-061,
# AGENTS.md WATCHERS), so a void that printed INVALID and stopped there would
# leave the watcher spinning to its ceiling -- the S167 and S177 failure,
# reintroduced by the fix for a different finding. fail() prints the marker.
#
# UNDER BARE_FEN=1 A POSITION THE RELAY PASSED UNCHANGED reached its engine as
# base plus moves, so the run was not wholly the regime its banner claims. The
# relay passes only a line it cannot read -- an invalid FEN, an illegal move --
# which fastchess does not send, so a note here is a relay defect, and the run
# is void the way a crash voids it. S272.
after_match()
{
  local games draws forfeits unexpected relay_notes f
  local pgns=("$pgnfile")
  for f in "$outdir"/games.stop*.uncounted.pgn; do
    [[ ! -e "$f" ]] || pgns+=("$f")
  done

  # grep prints 0 and exits 1 when a pattern misses, which `|| true` absorbs; a
  # missing file prints nothing at all, so the default is what makes that case
  # read as zero games rather than as an empty arithmetic expression.
  games="$(count '^\[Result ')"
  draws="$(count '^\[Result "1/2-1/2"\]')"
  forfeits="$(count '^\[Termination "time forfeit"\]')"
  games="${games:-0}"
  draws="${draws:-0}"
  forfeits="${forfeits:-0}"

  echo
  echo "=== $games games in $pgnfile ==="
  terminations || true
  if ((games > 0)); then
    # Decisive rate is reported for interpretation, not because the book is
    # chosen to keep it high: Pohl's floor is about 45 % draws -- below that the
    # opening is simply winning and the pair scores 1:1 with no signal in it --
    # and chesso runs under that floor on every book measured so far, book
    # choice included (S219, DEC-189).
    awk -v g="$games" -v d="$draws" -v f="$forfeits" 'BEGIN {
      printf "draws     %d of %d, %.1f %%\n", d, g, 100 * d / g
      printf "decisive  %d of %d, %.1f %%\n", g - d, g, 100 * (g - d) / g
      printf "forfeits  %d of %d, %.2f %%\n", f, g, 100 * f / g
    }'
  fi

  unexpected="$(grep -h '^\[Termination' "${pgns[@]}" 2> /dev/null \
    | grep -cvE '"(normal|adjudication|time forfeit)"' || true)"
  unexpected="${unexpected:-0}"

  if ((unexpected > 0)); then
    echo
    echo "SPRT-RUN-INVALID: $unexpected crashes/disconnects -- $unexpected game(s) ended"
    echo "                  outside normal, adjudication and time forfeit. Only one"
    echo "                  side carries the change, so this run measured the"
    echo "                  failure and not the difference. Nothing is reported."
    record "ended SPRT-RUN-FAILED: void"
    fail "the run is void: $unexpected crash/disconnect termination(s) in ${pgns[*]}"
  fi

  if [[ -n "$bare_fen" ]]; then
    relay_notes=0
    if [[ -f "$relay_notes_file" ]]; then
      relay_notes="$(grep -c '' "$relay_notes_file" || true)"
    fi
    echo "relay     $relay_notes position line(s) passed unrewritten"
    if ((relay_notes > 0)); then
      echo
      echo "SPRT-RUN-INVALID: $relay_notes position line(s) reached an engine unrewritten"
      echo "                  under BARE_FEN=1 ($relay_notes_file), so this run is not"
      echo "                  the regime its banner claims. Nothing is reported."
      record "ended SPRT-RUN-FAILED: void"
      fail "the run is void: the relay passed $relay_notes position line(s) unchanged"
    fi
  fi

  # DEC-363's bins and DEC-362 (4)'s comparison are read by hand, per segment.
  if ((segments > 1)); then
    check_state "$outdir/config.json" || fail "the pooled games.pgn does not hold fastchess's final state: $state_why"
    echo "segments  $segments after games.pgn's games $bounds; ${tallied%% wins *}, as fastchess counts them"
  fi

  record "ended SPRT-RUN-DONE $tag $outdir"
  completed=1
  echo "SPRT-RUN-DONE $tag $outdir"
}

# THE RESUME takes a run ended by the script's stop, its state and PGN as
# saved, and the binaries, book, script and machine of the record (DEC-362
# (1), (2), (5)), and a state that holds the PGN (3). Anything else is refused
# by name before a file changes.
segments=1
bounds=0
if [[ -n "${RESUME:-}" ]]; then
  for name in OUT REF CAND AA SRAND ROUNDS SPRT_BOUNDS SPRT_ROUNDS TC HASH BARE_FEN RELAY_PYTHON CONCURRENCY; do
    [[ -z "${!name:-}" ]] || fail "$name beside RESUME is refused: a resume plays what config.json saved"
  done
  [[ -z "${1:-}" ]] || fail "$1 beside RESUME is refused: a resume plays what config.json saved"
  record_file="$RESUME/preflight.txt"
  recorded out
  outdir="$value"
  [[ "$(cd "$RESUME" && pwd -P)" == "$(cd "$outdir" 2> /dev/null && pwd -P)" ]] \
    || fail "RESUME=$RESUME is not the directory its record names, $outdir"
  pgnfile="$outdir/games.pgn"
  ended="$(grep '^fastchess\.sh ended ' "$record_file" || true)"
  [[ -z "$ended" ]] || fail "the run in $outdir has ended (${ended#fastchess.sh ended })"
  recorded run
  read -r _ tag _ cand_name _ _ _ bare_fen <<< "$value"
  [[ "$bare_fen" == 0 ]] || fail "the run in $outdir played BARE_FEN=1, whose relay copy was in TMPDIR; it restarts from zero"
  bare_fen=""

  stop="$(awk '/^fastchess\.sh segment /{ s = "" } /^fastchess\.sh (stopped|saved) /{ s = s $0 "\n" } END { printf "%s", s }' "$record_file")"
  [[ "$stop" == *"fastchess.sh stopped "* ]] \
    || fail "the run in $outdir was not stopped by this script, so it ended by a KILL, a power cut, a crash or a signal to fastchess itself; DEC-362 keeps it void, and it restarts from zero in a new directory"
  [[ "$stop" =~ fastchess\.sh\ saved\ config\ sha256\ ([0-9a-f]+)\ games\ sha256\ ([0-9a-f]+) ]] \
    || fail "the run in $outdir was stopped, and fastchess saved no state at the stop; it is void"
  [[ "$(sha256_of "$outdir/config.json" 2> /dev/null)" == "${BASH_REMATCH[1]}" \
    && "$(sha256_of "$pgnfile" 2> /dev/null)" == "${BASH_REMATCH[2]}" ]] \
    || fail "config.json or games.pgn in $outdir is not what the stop saved; the run is void"

  for what in candidate reference fastchess book script; do
    recorded "$what"
    read -r _ want path <<< "$value"
    case "$what" in
      fastchess) path="$(type -P fastchess)" || fail "no fastchess on PATH" ;;
      script) path="$repo/$(basename -- "$0")" ;;
    esac
    [[ "$(sha256_of "$path" 2> /dev/null)" == "$want" ]] \
      || fail "the $what $path is not the one the run started with (sha256 $want); DEC-362 (2) voids the run"
  done
  while read -r key now; do
    recorded "$key"
    [[ "$now" == "$value" ]] || fail "the $key reads '$now', and the run started under '$value'"
  done < <(machine)

  mkdir "$outdir/run.lock" 2> /dev/null \
    || fail "$outdir/run.lock exists: another resume runs, or one was killed; remove it by hand once nothing plays in $outdir"
  lock_dir="$outdir/run.lock"
  segments="$(grep -c '^fastchess\.sh segment ' "$record_file")"
  bounds="$(sed -n 's/^fastchess\.sh segment [0-9]* counted-before \([0-9]*\) .*/\1/p' "$record_file" | xargs)"
  rest="$outdir/games.stop$segments.uncounted.pgn"
  rm -f "$pgnfile.cut" "$rest"
  check_state "$outdir/config.json" "$pgnfile.cut" "$rest" \
    || { rm -f "$pgnfile.cut" "$rest"; fail "the saved state does not read consistent (DEC-362 (3)): $state_why"; }
  # The stopped PGN keeps a name of its own.
  ln "$pgnfile" "$outdir/games.stop$segments.pgn"
  [[ -e "$pgnfile.cut" ]] || : > "$pgnfile.cut"
  mv "$pgnfile.cut" "$pgnfile"
  cp "$outdir/config.json" "$outdir/config.stop$segments.json"
  read -r _ counted _ <<< "$tallied"
  record "stop $segments ${tallied%% wins *} rounds-twice${tallied##* rounds-twice}"
  segments=$((segments + 1))
  bounds="$bounds $counted"
  record "segment $segments counted-before $counted started $(date '+%Y-%m-%d %H:%M:%S %z')"
  echo "resume    segment $segments of $outdir, after ${tallied%% wins *}"
  cd "$outdir"
  fastchess -config file="$outdir/config.json"
  after_match
  exit 0
fi

# THE DEFAULT REFERENCE IS HEAD, AND THE BANNER PRINTS IT. It used to be the
# fixed sha 7b4d9a4 -- the 2026-08-08 pre-achesso baseline, set that day and
# never moved -- which by the time it was found was several hundred Elo stale
# (S028's evaluation fit alone measured +188.74 since it). A run that omitted
# REF reached H1 at --fast bounds in minutes whatever the change under test
# was: the DEC-020 class, armed in the default of the project's own per-change
# instrument, while CLAUDE.md taught the bare form. HEAD keeps the bare
# invocation meaningful -- it measures the uncommitted diff against the commit
# the tree sits on, which is the working-tree-versus-reference contract this
# header already describes. S160, 2026-08-22_adversarial-F02.
REF="${REF:-HEAD}"

# A CANDIDATE THAT IS A COMMIT INSTEAD OF THE WORKING TREE. CAND=<ref> builds
# that ref the same way the reference is built and plays it, so a run can
# measure two commits neither of which is checked out -- which is what a
# reading taken long after the change landed needs (S151 replays S085's
# shipped vector against its own parent). The working tree is then neither
# read nor played: no build/ is required, the dirty flag does not apply, and
# the A/A guard below keys on the two commits.
CAND="${CAND:-}"

# THE BOOK IS PICKED BY MEASUREMENT. S219 (2026-09-12) compared four CC0
# books -- one HEAD binary against itself at a fixed time handicap, pooled
# over two counterbalanced passes -- by M = nElo^2 x games/hour: noob3
# 154101610, uho4060v4 132307458, popularpos 128933263, uho4852 (the
# incumbent) 123838572 -- adocs/data/S219_book_compare.md. noob_3moves.epd
# won outright, more than one combined standard error clear of the rest, and
# it is balanced (DEC-189). The old argument for an unbalanced book (DEC-083)
# was that a balanced book draws about 91 % between engines of equal strength
# (Pohl's measurement) and a drawn pair carries no signal; S105 measured
# chesso itself drawing only 40.3 % on a balanced book, already under Pohl's
# own 45 % floor, so that argument did not hold at this engine's strength. It
# is 9.4 MB unpacked, gitignored, and fetched by books/fetch_book.sh against a
# pinned digest -- the zip digest is not yet pinned, and that script's header
# says why.
book="$repo/books/noob_3moves.epd"
book_format="epd"
candidate="$repo/build/src/chesso"

# 8+0.08, the control the engines this plan reads figures from test at, and
# about 29 s a game against the 52 s of the 10+0.2 that ran until S105 -- the
# same resolution for a little over half the machine time. DEC-083.
#
# TC overrides it, and the default is what every verdict this project has taken
# was taken at, so a run that sets it is a different regime and says so in its
# pre-registration. The longer-control reading above is the one use there is a
# rule for; anything else is a new question and needs its own decision. S151.
tc="${TC:-8+0.08}"

# 16 MB, because what transfers across time controls is table *pressure* and
# not table size: at the rating list's 2'+1" a game writes on the order of
# 660 M nodes against 5.6 to 11 M entries, 60 to 120 overwrites per entry, and
# 16 MB at 8+0.08 reproduces that ratio where 128 MB undershoots it about
# eightfold. DEC-088.
#
# HASH overrides it, and the reason the two knobs exist together is that they
# are not independent: four times the clock is about four times the nodes a
# game writes, so holding Hash at 16 while TC goes to 32+0.32 quadruples the
# pressure instead of holding it. `TC=32+0.32 HASH=64` is the pair that keeps
# DEC-088's invariant, and it is fishtest's own LTC practice. S151.
hash="${HASH:-16}"

# A BARE FEN EACH MOVE, BOTH SIDES. BARE_FEN=1 launches each engine through
# tools/bare_fen_relay.py, which replaces every `position ... moves ...` line
# with `position fen <the board it reaches>` and passes everything else
# unchanged. That is a client that sends the board: the one regime where S271
# (DEC-264) changes play, and not this harness's own, which holds the base
# fixed for a game. Off by default, because every verdict before S272 was taken
# without it; a run that sets it is a different regime and says so in its
# pre-registration, as one that sets TC does. S272.
#
# The relay is python and needs python-chess, so RELAY_PYTHON names the
# interpreter, ~/.venv/chess/bin/python by default (TOOLCHAIN.md); a python
# that cannot import it stops the run here, before anything is built. The relay
# is snapshotted like the candidate, so an edit to the tree during a run cannot
# change what plays, and the banner prints its blob. Both sides' `id name` is
# asked through it, so a relay that cannot start stops the run before a game.
#
# PYTHON RUNS IT ISOLATED, `-I`, FROM A DIRECTORY OF ITS OWN. Python puts a
# script's directory first on sys.path, and PYTHONPATH after it, both ahead of
# python-chess: a `chess.py` beside a snapshot written straight into /tmp was
# imported in its place (S272's fast check). `-I` drops both, and user
# site-packages, and keeps the interpreter's own; the `mktemp -d` directory is
# the snapshot's alone. The import probe below runs the same way, so what it
# finds is what the relay will.
#
# Its cost is adocs/data/S272_relay_latency.txt. fastchess sends `isready`
# after `position` and starts the clock at `go`, after `readyok`, so the
# rewrite is paid off the clock and the clock pays only the two hops `go` and
# `bestmove` take through the relay -- on both sides alike.
bare_fen="${BARE_FEN:-}"
case "$bare_fen" in
  '' | 1) ;;
  *) fail "BARE_FEN must be 1 or unset, got '$bare_fen'" ;;
esac
relay_python="${RELAY_PYTHON:-$HOME/.venv/chess/bin/python}"
# fastchess runs in OUT since S363, so a relative path would name another file.
[[ "$relay_python" == /* ]] || relay_python="$PWD/$relay_python"
relay_source="$repo/tools/bare_fen_relay.py"
relay_tmpdir=""
relay_snapshot=""
relay_notes_file=""
chess_version=""
if [[ -n "$bare_fen" ]]; then
  [[ -r "$relay_source" ]] || fail "BARE_FEN=1 but there is no relay at $relay_source"
  [[ -x "$relay_python" ]] \
    || fail "BARE_FEN=1 but RELAY_PYTHON '$relay_python' is not an executable; it needs python-chess"
  chess_version="$("$relay_python" -I -c 'import chess; print(chess.__version__)' 2> /dev/null)" \
    || fail "BARE_FEN=1 but '$relay_python' cannot import python-chess, which the relay needs"
fi

# Every core the machine reports, whatever kind it is: efficiency cores on
# Apple silicon (DEC-048, superseding DEC-042), SMT siblings on the Linux
# machine (DEC-050, where `nproc` answers 12 for 6 physical cores). Measurement
# capacity is the binding constraint on the whole plan and S027 spent about
# twenty hours of it on six verdicts.
#
# What that buys and what it costs. Games are timed, so a game sharing a
# physical core -- or landing on an efficiency one -- is played slower than a
# game that does not. The scheduler decides which, not the match, so over a run
# both engines are hit about equally and the effect inflates variance rather
# than biasing the result. It is still variance neither engine controls and
# nothing corrects, so a run may need more games to reach its bound. Both
# decisions were taken knowingly on that trade.
#
# CONCURRENCY still overrides, and it is the dial to reach for when a run has to
# share the machine or when a result needs to be as clean as this setup can make
# it. Do not set it below the default to be polite: nothing else should be
# running during a match.
all_cores="$(sysctl -n hw.physicalcpu 2> /dev/null || nproc)"
concurrency="${CONCURRENCY:-$all_cores}"

# Adjudication cuts dead games and gets to a verdict faster.
#
# RESIGNATION IS TWO-SIDED, AND THAT IS NOT THE DEFAULT. Two-sided does not
# mean the engines agree. In the installed fastchess, `ResignTracker::update`
# in app/src/matchmaking/match/match.hpp counts each ply whose mover's score is
# `score` or more in magnitude, of either sign, or a mate, and
# `ResignTracker::resignable` waits for `movecount` such moves from each engine
# in a row; then `Match::adjudicate` in match.cpp gives the loss to the engine
# that just moved, on its own first score below zero. Both must report large
# scores; their signs are never compared (2026-12-03_claim-F03). Without the
# flag the losing side's own score alone ends the game -- the installed
# harness says so in its own --help, "twosided - if true, enables two-sided
# resignation. Defaults to false" (alpha 1.8.1 20260720-daa3ea2) -- and this
# script passed `-resign movecount=3 score=400` and nothing else until S212,
# while rating.sh's comment claimed the opposite property in the sentence that
# justified the setting.
#
# What that was worth, counted from the tracked PGNs rather than argued
# (2026-09-10 adversarial F04): 76 % of the A/A's games and 84 % of the S088
# rating run's ended by adjudication, and of the decisive ones 11 of 676 were
# one-sided in self-play (1.6 %) against 514 of 2627 (19.6 %) in the rating
# run, where chesso conceded alone 311 times and its opponents 203. In
# self-play with one evaluation scale the exposure is that 1.6 % floor, which
# is why the SPRT ledger is not corrupted by it -- and why the flag costs this
# harness almost nothing in throughput while removing the hazard the evaluation
# block creates the moment a candidate's scale moves (S039, S122, S126): under
# one-sided adjudication the side with the larger scale resigns first in equal
# positions, and that is the candidate.
#
# `score=400` and `movecount=3` stay. fastchess's own example and fishtest both
# use 600, so this truncates games earlier than the practice it was taken from;
# moving it is a throughput trade that gets its own decision, and two
# adjudication changes under one A/A cannot be priced apart. DEC-174.
adjudication="-draw movenumber=40 movecount=8 score=10 -resign movecount=3 score=400 twosided=true"

# THE FREE MATE CHECK. `-check-mate-pvs` makes fastchess verify, for every info
# line that reports a mate score, that the principal variation has the length
# the score claims and ends in checkmate. It costs nothing, it needs no
# position file, and it is the one check on mate handling that a unit test
# cannot reach: it runs over every position both engines actually meet, which
# is tens of thousands a night rather than the twenty-odd a constructed set can
# hold. S145.
#
# What it does and does not catch. It is a *consistency* check on what the
# engine says about the mates it does find -- a wrong distance, a wrong sign, a
# PV that does not end in mate -- and it is silent about a mate the engine
# never reported at all. That second failure is the one reverse futility
# causes, and it is what the constructed set in adocs/data/S145_mate_set.tsv is
# for. The two do not overlap and neither substitutes for the other.
#
# Failures arrive as fastchess output on the run's stdout and stderr, which the
# detached form of this script redirects into its own log. Verified against the
# installed binary, alpha 1.8.1 20260720-daa3ea2: `-check-mate-pvs` is
# accepted and documented as "Check that PVs for mate scores have the correct
# length and end in checkmate."
mate_pv_check="-check-mate-pvs"

case "${1:-}" in
  --fast)
    # few hundred games
    sprt="elo0=0 elo1=10 alpha=0.10 beta=0.10"
    rounds=1500
    tag="fast"
    ;;
  --nonreg)
    # not expected to gain, must not cost
    sprt="elo0=-5 elo1=0 alpha=0.05 beta=0.05"
    rounds=20000
    tag="nonreg"
    ;;
  "")
    # SPRT will stop by it self
    sprt="elo0=0 elo1=5 alpha=0.05 beta=0.05"
    rounds=20000
    tag="full"
    ;;
  *)
    fail "unknown argument '$1'; expected --fast, --nonreg or nothing"
    ;;
esac

# A PAIR AND A CAP FROM THE ENVIRONMENT, FOR A RUN WHOSE PRE-REGISTRATION BOOKED
# WHAT NO MODE CARRIES. SPRT_BOUNDS="elo0=<x> elo1=<y> alpha=<a> beta=<b>"
# replaces the pair the bare form runs, and SPRT_ROUNDS=<n> replaces its
# 20000-round cap and keeps the SPRT -- which ROUNDS below does not, by design.
# The route before them was to edit the case above for the run, so what played
# was not in git and the file sat dirty in main for the whole run; and a name
# this script does not read is silently ignored, so a pre-registration's pair
# could be passed and {0, 5} played under its name. S283's {0, 10} at alpha =
# beta = 0.05, capped at 5250 rounds, is the run that needed both (DEC-289).
#
# Refused beside a mode argument, which names a pair and a cap of its own, so
# a run carrying both would say two things; and beside ROUNDS, which removes
# the SPRT either one sets up and prints no bounds (S198). Every field is
# checked here and not left to fastchess, so a typo costs a message rather
# than a build: four numbers in that order, one space apart -- the unquoted
# `$sprt_args` below splits the string into fastchess's argv -- elo0 below
# elo1, and alpha and beta each strictly between 0 and 0.5. The banner prints
# the pair on its bounds line and the cap on a cap line, and the tag is `env`,
# so the PGN's event, the default output directory and the done marker do not
# name the bare form. Unset, or set empty, neither one changes a line fastchess
# is handed or the banner prints. S284.
sprt_env=""
[[ -z "${SPRT_BOUNDS:-}" ]] || sprt_env="SPRT_BOUNDS"
[[ -z "${SPRT_ROUNDS:-}" ]] || sprt_env="${sprt_env:+$sprt_env and }SPRT_ROUNDS"
sprt_cap=""
if [[ -n "$sprt_env" ]]; then
  [[ -z "${1:-}" ]] \
    || fail "$sprt_env beside $1 is refused: $1 fixes its own bounds and round cap, and $sprt_env would replace them; run with no mode argument"
  [[ -z "${ROUNDS:-}" ]] \
    || fail "$sprt_env beside ROUNDS is refused: ROUNDS removes the SPRT, and a fixed-rounds run prints no bounds (S198); set one or the other"

  if [[ -n "${SPRT_BOUNDS:-}" ]]; then
    sprt_number='-?[0-9]+(\.[0-9]+)?'
    sprt_form="^elo0=($sprt_number) elo1=($sprt_number) alpha=($sprt_number) beta=($sprt_number)\$"
    [[ "$SPRT_BOUNDS" =~ $sprt_form ]] \
      || fail "SPRT_BOUNDS must be exactly 'elo0=<x> elo1=<y> alpha=<a> beta=<b>', four numbers one space apart, got '$SPRT_BOUNDS'"
    # Odd groups are the four numbers; each even one is a fraction inside one.
    sprt_elo0="${BASH_REMATCH[1]}"
    sprt_elo1="${BASH_REMATCH[3]}"
    sprt_alpha="${BASH_REMATCH[5]}"
    sprt_beta="${BASH_REMATCH[7]}"
    awk -v lo="$sprt_elo0" -v hi="$sprt_elo1" 'BEGIN { exit !(lo + 0 < hi + 0) }' \
      || fail "SPRT_BOUNDS needs elo0 below elo1, got elo0=$sprt_elo0 elo1=$sprt_elo1"
    awk -v a="$sprt_alpha" -v b="$sprt_beta" \
      'BEGIN { exit !(a + 0 > 0 && a + 0 < 0.5 && b + 0 > 0 && b + 0 < 0.5) }' \
      || fail "SPRT_BOUNDS needs alpha and beta each above 0 and below 0.5, got alpha=$sprt_alpha beta=$sprt_beta"
    sprt="$SPRT_BOUNDS"
  fi

  # No leading zero, so `0` is refused with the rest and the games the banner
  # computes are not read as octal.
  if [[ -n "${SPRT_ROUNDS:-}" ]]; then
    case "$SPRT_ROUNDS" in
      0* | *[!0-9]*) fail "SPRT_ROUNDS must be an unsigned integer above 0 with no leading zero, got '$SPRT_ROUNDS'" ;;
    esac
    sprt_cap="$SPRT_ROUNDS"
    rounds="$sprt_cap"
  fi

  tag="env"
fi

# FIXED ROUNDS, AND WHY THAT IS NEVER A VERDICT. ROUNDS=<n> replaces the mode's
# round limit and removes the SPRT entirely, so the run stops where it was told
# to rather than where a likelihood ratio happened to cross a bound.
#
# That is what a calibration needs and what an SPRT cannot give it. In an A/A
# the true difference is zero by construction, so the pair distribution that
# comes back is the harness's alone -- but an SPRT on it accepts H1 with
# probability alpha exactly, stopping at a game count the result itself chose,
# and variance read over that denominator is read over a number the answer
# picked. Fixed rounds give a known denominator and a known error bar,
# v * sqrt(2/(n-1)) as adocs/data/S105_pairs.py prints it, about 6.3 % of v at
# 500 pairs. S199's drift readings want the same thing for the same reason.
#
# The bounds do not merely go unused here, they go unprinted: a bounds line
# over a run nothing tested against is the DEC-020 class of banner. The
# MEASUREMENT rule is on the screen instead. S198, DEC-143.
sprt_args="-sprt $sprt model=normalized"
if [[ -n "${ROUNDS:-}" ]]; then
  case "$ROUNDS" in
    '' | *[!0-9]*) fail "ROUNDS must be an unsigned integer, got '$ROUNDS'" ;;
  esac
  rounds="$ROUNDS"
  sprt_args=""
fi

# Seven digits, asked for: git widens a bare `--short` with the object count,
# eight here from 2026-12-10, and every record, cached build and stamp before
# then names a commit by seven. Git still answers longer where seven is
# ambiguous. cmake/build_info.cmake and tools/gate.sh ask the same (S451).
head_sha="$(git rev-parse --short=7 HEAD)"
ref_sha="$(git rev-parse --short=7 "$REF")"

# Empty unless CAND was set, and that emptiness is what every branch below
# reads to tell the two modes apart. Resolved beside the other two so a typo
# costs a message rather than a build.
cand_sha=""
if [[ -n "$CAND" ]]; then
  cand_sha="$(git rev-parse --short=7 "$CAND")"
fi

# IS THE TREE DIRTY, ASKED ONCE, AND AS THE BUILD SEES IT. The tree is what
# `git add -A` would commit -- staged, unstaged and untracked alike, ignored
# files not -- written through a scratch copy of the index so the real one is
# not touched, and it is dirty when that tree is not HEAD's. Untracked files
# count because src/CMakeLists.txt globs `*.cpp`: an untracked source is in the
# binary. This was `git diff --quiet HEAD` until S256's fast check, which cannot
# see an untracked file, so a tree changed only by one read as clean and was
# named `cand-<HEAD>` -- a sha that is not what played. (And not a bare `git diff
# --quiet` before that, which read a fully staged diff as clean.) Every step
# fails loudly: an unknown answer must not read as clean, or the A/A guard
# below is silently disarmed. The index is copied rather than read from HEAD so
# only changed files are hashed; the blobs `git add` writes are loose objects
# gc collects. Under CAND the working tree is not read at all.
diff_status=0
wt_tree=""
if [[ -z "$cand_sha" ]]; then
  tree_index="$(mktemp "${TMPDIR:-/tmp}/chesso-index.XXXXXX")"
  real_index="$(git rev-parse --absolute-git-dir)/index"
  if [[ -f "$real_index" ]]; then
    cp "$real_index" "$tree_index"
  else
    GIT_INDEX_FILE="$tree_index" "$real_git" -C "$repo" read-tree HEAD \
      || fail "could not read HEAD into a scratch index, so whether the tree is clean is unknown"
  fi
  GIT_INDEX_FILE="$tree_index" "$real_git" -C "$repo" add -A \
    || fail "git add -A into a scratch index failed, so whether the tree is clean is unknown"
  wt_tree="$(GIT_INDEX_FILE="$tree_index" "$real_git" -C "$repo" write-tree)" \
    || fail "git write-tree from the scratch index failed, so whether the tree is clean is unknown"
  rm -f "$tree_index"
  tree_index=""
  [[ "$wt_tree" == "$(git rev-parse 'HEAD^{tree}')" ]] || diff_status=1
fi

# CANDIDATE AND REFERENCE AT THE SAME COMMIT, NOTHING UNCOMMITTED THAT REACHES
# THE BINARY, ARE THE SAME ENGINE. An SPRT between identical engines does not
# return zero: it random-walks until a bound is crossed by luck, and at --fast
# alpha 0.10 that is one run in ten reporting a gain that does not exist.
#
# WHAT REACHES THE BINARY is `build_inputs`: src/ (the embedded book,
# src/openings.bin, included), cmake/ and CMakeLists.txt. The two sides' trees
# -- the reference commit's, and the candidate commit's or the tree
# candidate.diff is made of -- are compared path by path before anything is
# written, for every REF, and when they differ in none of those paths the run
# is an A/A whatever else differs. The sha equality is only the short way.
# Until S361 any change stood the guard down: an untracked note, or a document
# edited and the binary rebuilt `-dirty`, played HEAD against HEAD as an SPRT
# named `cand-<HEAD>+<hex>` (2026-12-01_tools_methods-F01), and so did a
# clean tree against REF=HEAD~1 with only a pre-registration commit between
# them. Read from the trees and not by building here:
# a build inside the script would make a launch a compile and race one in
# progress, and it would not decide the question, since a document's edit
# builds a `-dirty` binary of HEAD's code. A path the list misses refuses a
# real change by name and costs a relaunch; a missed A/A costs a night and
# records a false H0.
#
# The test is on state, not on who chose the reference. S160 asked whether REF
# was passed, which let REF=<HEAD's own sha>, REF=master and REF=$(git rev-parse
# HEAD) -- the form saved runner scripts use -- play the full A/A anyway, and
# the refusal message said "pass REF=<sha>", walking the reader straight into
# it. AA=1 is the opt-in instead, because an A/A calibration of the harness is a
# thing somebody asks for by name, not something a ref spelling falls into.
#
# WITH CAND SET THE GUARD ASKS A DIFFERENT QUESTION, because the tree is not
# the candidate. Two commits that resolve to the same sha are the same build
# whatever the working tree holds, so a dirty tree must not rescue the run --
# under the working-tree guard it would, and the run would be an unannounced
# A/A between two copies of one commit.
build_inputs="src cmake CMakeLists.txt"
same_build=0
aa_why=""
aa_hint=""
aa_sides="the commit $ref_sha"
if [[ -n "$cand_sha" && "$cand_sha" == "$ref_sha" ]]; then
  same_build=1
  aa_why="candidate $cand_sha and reference $ref_sha are the same commit"
elif [[ -z "$cand_sha" && "$ref_sha" == "$head_sha" ]] && ((diff_status == 0)); then
  same_build=1
  aa_why="reference $ref_sha is HEAD and the tree is clean"
  aa_sides="$ref_sha with a clean tree"
else
  if [[ -n "$cand_sha" ]]; then
    cand_side_tree="$cand_sha"
    cand_side="candidate $cand_sha"
  else
    cand_side_tree="$wt_tree"
    cand_side="the working tree"
  fi
  # A path not in the list that does reach the binary is refused by name
  # below, never played as an A/A unannounced; the failure branch is unread
  # by the tests, which have no git that fails here alone.
  reach_status=0
  git diff-tree --quiet -r "$ref_sha" "$cand_side_tree" -- $build_inputs || reach_status=$?
  case "$reach_status" in
    0) same_build=1 ;;
    1) ;;
    *) fail "git diff-tree exited $reach_status, so whether the two sides differ in what reaches the binary is unknown" ;;
  esac
  if ((same_build == 1)); then
    changed="$(git diff-tree -r --name-only "$ref_sha" "$cand_side_tree" \
      | awk 'NR <= 3 { printf "%s%s", (NR > 1 ? ", " : ""), $0 } END { if (NR > 3) printf " and %d more", NR - 3 }')" \
      || fail "git diff-tree failed, so the paths the two sides differ in are unknown"
    aa_why="$cand_side and reference $ref_sha differ only in paths outside build_inputs ($build_inputs), which reach no binary: $changed"
    aa_hint="; a path named here that does reach the binary belongs in build_inputs in fastchess.sh"
    aa_sides="$ref_sha's build, with no change that reaches the binary"
  fi
fi

if ((same_build == 1)); then
  [[ -n "${AA:-}" ]] \
    || fail "$aa_why, so both sides are the same build and there is nothing to measure; change something, or set AA=1 to calibrate the harness against itself on purpose$aa_hint"
  echo "A/A CALIBRATION: both sides are $aa_sides, so this run"
  echo "                 measures the harness and not the engine. AA is set."
  echo
fi

# WHAT THE CANDIDATE WAS CONFIGURED AS, AND WHAT THE REFERENCE IS CONFIGURED
# WITH. `build/` is whatever it was last configured as; the reference used to
# be configured with bare defaults and never compared. They agreed by luck and
# not by check -- cmake/arch.cmake defaults CHESSO_ARCH to `native`, so both
# got -march=native on this machine -- and 11 of the 30 cached worktrees on
# disk predate S104 and hold binaries with no hardware popcount, which S104
# measured at +12.62 % nps on its own (2026-09-10 adversarial F06).
#
# One pair is read here and used twice: the banner prints it, and `build_ref`
# both configures with it and judges a cached worktree against it. Configuring
# with it is what keeps the judgement from looping -- a reference configured
# with bare defaults and judged against `build/`'s would be stale on every run
# and rebuilt on every run.
#
# The fallback is cmake's own default rather than a refusal, because `build/`
# does not have to exist: under CAND neither side is the working tree.
#
# cache_value <cache> <key> [<absent>]: the entry's value, or <absent> when the
# cache, or the entry, is not there. A cache cmake wrote records every key
# below, an empty value included; the tests' stub caches record only some.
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

# IS A BUILD A PLAIN RELEASE BUILD (S361, 2026-12-01_tools_methods-F02). The
# reference is configured Release, and arch and tune were the only settings of
# build/ anything read, so a Debug, RelWithDebInfo, `-pg` or sanitized build/
# played a Release reference with nothing on the banner. A RelWithDebInfo or a
# `-pg` moves speed by a few percent, which is the size of effect {0, 5}
# decides. Prints what in the cache given is not plain Release -- the build
# type, CMAKE_CXX_FLAGS, SANITIZER read as CMake reads a boolean, CHESSO_PGO --
# and nothing when all four are, or are not recorded. tools/gate.sh asks
# build/ the build type the same way; rating.sh carries this function too.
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

want_arch="native"
want_tune="OFF"
cand_cache="$repo/build/CMakeCache.txt"
if [[ -r "$cand_cache" ]]; then
  cache_arch="$(cache_value "$cand_cache" CHESSO_ARCH)"
  cache_tune="$(cache_value "$cand_cache" CHESSO_TUNE)"
  if [[ -n "$cache_arch" ]]; then want_arch="$cache_arch"; fi
  if [[ -n "$cache_tune" ]]; then want_tune="$cache_tune"; fi
fi
# The compiler and its release flags are configured into the reference and
# judged in it when build/ records them; empty, each commit's CMake picks its
# own.
want_cxx="$(cache_value "$cand_cache" CMAKE_CXX_COMPILER)"
want_flags_release="$(cache_value "$cand_cache" CMAKE_CXX_FLAGS_RELEASE)"

# The first line of `<compiler> --version`, which a built reference keeps
# beside its cache: the path alone names no compiler once a package upgrade
# replaces what it points at. No pipe, so no SIGPIPE under pipefail.
cxx_version_file="chesso_cxx_version.txt"
cxx_version()
{
  local out="" nl=$'\n'
  out="$("$1" --version 2> /dev/null)" || out=""
  echo "${out%%"$nl"*}"
}

# Asked of build/ only when build/ is what plays: under CAND a cached commit is
# asked the same by ref_cache_ok, and a fresh one is configured plain Release.
if [[ -z "$cand_sha" ]]; then
  cand_why="$(not_plain_release "$cand_cache")"
  [[ -z "$cand_why" ]] \
    || fail "build/ is configured $cand_why ($cand_cache), and the reference is a plain Release build, so the two would differ by the build and not the change; remove build/ and configure it as DEV_MANUAL.md's Build section gives, rebuild and run again"

  # A BINARY OLDER THAN A SOURCE IS NOT THE TREE'S, whatever its stamp says:
  # built `-dirty`, then a second edit, and the stamp and `git diff HEAD` still
  # agree while candidate.diff holds an edit the binary does not. As
  # adocs/data/S426_sprt.sh asks it. A missing binary is refused below.
  # --clean-first: Ninja relinks nothing for a newer cmake/ file, so it recurs.
  if [[ -x "$candidate" ]]; then
    stale_paths=()
    for path in $build_inputs; do
      [[ ! -e "$repo/$path" ]] || stale_paths+=("$repo/$path")
    done
    if ((${#stale_paths[@]} > 0)); then
      newer="$(find "${stale_paths[@]}" -type f -newer "$candidate")" \
        || fail "find failed, so whether a source is newer than $candidate is unknown"
      nl=$'\n'
      [[ -z "$newer" ]] \
        || fail "${newer%%"$nl"*} is newer than $candidate, so the binary may not hold the tree's change; rebuild it with 'cmake --build build --clean-first' and run again"
    fi
  fi
fi

tune_label="off"
case "$want_tune" in
  [Oo][Nn] | 1 | [Tt][Rr][Uu][Ee] | [Yy][Ee][Ss]) tune_label="on" ;;
esac

stamp="$(date +%Y%m%d_%H%M%S)"

# THE SEED, BECAUSE FASTCHESS RECORDS IT NOWHERE. `-openings ... order=random`
# has always been passed, so which openings a run played -- and in which order,
# which decides the pairs -- was drawn from an unrecorded seed and could not be
# replayed. fishtest passes `-srand` with `order=random` for exactly this
# reason.
#
# Measured on alpha 1.8.1 20260720-daa3ea2: the seed appears on no stream, in
# no log and in no PGN header, and the parser is a 64-bit unsigned integer (a
# 20-digit value is refused with `stoull: out of range`, and seed + 2^32 gives
# a different sequence, so nothing is truncated to 32 bits). The banner below
# and the -event header are therefore the seed's only records.
#
# The default is derived from the run stamp, so it is unique per run and reads
# as the time the run started; SRAND overrides it to replay a sequence. What a
# replay reproduces is the openings and not the games: search under a clock is
# not deterministic, and the seed-to-sequence mapping is fastchess's own, so it
# needs the same book, the same fastchess and the same -openings options.
#
# Validated before the output directory is made and before the reference is
# built, so a typo costs a message rather than a directory and a compile. S198.
seed="${SRAND:-${stamp//_/}}"
case "$seed" in
  '' | *[!0-9]*) fail "SRAND must be an unsigned integer, got '$seed'" ;;
esac

# One directory per run, stamped, as rating.sh's outdir already does. The old
# fixed /tmp/fastchess_<tag>.pgn was appended to by every run that shared a
# tag, so a census over it mixed matches: after S089's 500-game run the file
# held 587 games, 87 of them against an earlier reference, and an unfiltered
# termination count read 421/166 instead of the run's real 359/141. "Filtered
# to the run" is now the filename rather than a grep nobody remembers to write.
#
# Under the tree's own .tuning/, gitignored, and not under /tmp, which this
# machine wipes at boot: two launches were restarted on 2026-09-13 for exactly
# that. The directory is the run's evidence until the owner's archive takes it;
# adocs/data/ takes the log the verdict names and the reading. DEC-235.
outdir="${OUT:-$repo/.tuning/sprt_${tag}_${stamp}}"
[[ "$outdir" == /* ]] || outdir="$PWD/$outdir"
mkdir -p "$outdir"
logfile="$outdir/fastchess.log"
pgnfile="$outdir/games.pgn"
record_file="$outdir/preflight.txt"

# The stamp makes the default unique, but OUT is a name the caller chose and
# can choose twice -- and that walks straight back into the trap above, since
# fastchess appends. Refuse rather than mix two matches into one census.
[[ ! -e "$pgnfile" ]] \
  || fail "$pgnfile already exists; fastchess appends, so this run's census would mix it with an earlier match"
! grep -q '^fastchess\.sh ' "$record_file" 2> /dev/null \
  || fail "$record_file already records a run; one run to a directory"

[[ -r "$book" ]] || fail "no book at $book, fetch it with books/fetch_book.sh"

# WHAT THE CANDIDATE IS CALLED, AND WHAT A WORKING-TREE CANDIDATE PLAYED. The
# name is what fastchess writes into the log's `Results of` line and the PGN,
# and DEC-220's block is checked against that line. It was the bare word
# `candidate` for every working-tree run, so a verdict measured from the tree
# -- S207's, S055's (DEC-253) -- could carry no block: the log named no sha.
# S256.
#
#   CAND=<ref>           cand-<sha>               the commit
#   clean tree           cand-<HEAD>              the tree is HEAD
#   dirty tree           cand-<HEAD>+<12 hex>     HEAD plus the diff below
#
# The hex is the start of `git hash-object` of the diff saved as
# `$outdir/candidate.diff`, which is a git blob id: once the diff is committed
# under adocs/data/ beside the log, `tools/gate.sh` and `tools/ledger.py` find
# it in the commit's tree by that id, whatever the file is called.
#
# THE DIFF IS HEAD AGAINST THE TREE THE DIRTY TEST ABOVE WROTE, so what is
# named dirty and what is saved are one object: untracked sources included, and
# a diff that left them out would not rebuild the candidate. `diff-tree`,
# plumbing, and not `git diff`, so diff.noprefix, diff.renames and their kin in
# someone's config cannot change the bytes and with them the hash.
#
# What this pins is the tree at launch, not the build: the binary's `id name`
# below proves it was built on HEAD with something uncommitted, and nothing
# proves which something. Build, then launch, then leave the tree alone until
# the snapshot is taken, as before.
diff_file=""
diff_hex=""
if [[ -n "$cand_sha" ]]; then
  cand_name="cand-$cand_sha"
elif ((diff_status == 0)); then
  cand_name="cand-$head_sha"
else
  diff_file="$outdir/candidate.diff"
  git diff-tree -r -p --binary --full-index HEAD "$wt_tree" > "$diff_file" \
    || fail "git diff-tree failed, so the candidate's diff is unknown"
  [[ -s "$diff_file" ]] \
    || fail "the tree is dirty but its diff against HEAD came out empty at $diff_file"
  diff_blob="$(git hash-object --no-filters "$diff_file")"
  diff_hex="${diff_blob:0:12}"
  cand_name="cand-$head_sha+$diff_hex"
fi

# IS A CACHED WORKTREE STILL THE THING IT IS NAMED AFTER. It used to be played
# whenever its binary existed, and nothing asked anything else of it: not that
# the worktree is still at that commit, not that it is clean, not that it was
# built like the candidate. `.ref-builds/2b54a4f` was dirty on the day the
# audit looked.
#
# Three questions, and any `no` rebuilds rather than refuses. A rebuild is
# nearly free with ccache warm; a refusal would make a stale cache something
# somebody has to clear by hand before the run they wanted, which is the state
# that produced the dirty worktree in the first place.
#
#   1. is it a worktree at all, and is it clean -- `git status --porcelain`
#      empty, which `build/` does not disturb because .gitignore covers it;
#   2. is it at <sha>;
#   3. was it configured like the candidate: arch, tune and compiler, and a
#      plain Release build (S361).
#
# Every reason goes to stderr: the caller captures this function's stdout, and
# `build_ref`'s is the binary path.
#
# `git -C "$dir"` through the wrapper above becomes `git -C "$repo" -C "$dir"`.
# git's -C is cumulative and an absolute path wins outright, so these ask the
# worktree and not the repository -- which is also why the wrapper is safe to
# reach for here rather than a second bare `git`.
ref_cache_ok()
{
  local dir="$1" sha="$2"
  local cache="$dir/build/CMakeCache.txt"
  local at cached_arch cached_tune cached_why cached_cxx cached_flags kept_version now_version

  if ! git -C "$dir" rev-parse --is-inside-work-tree > /dev/null 2>&1; then
    echo "Cached reference $sha: $dir is not a git worktree." >&2
    return 1
  fi

  if [[ -n "$(git -C "$dir" status --porcelain 2> /dev/null)" ]]; then
    echo "Cached reference $sha: its worktree is dirty." >&2
    return 1
  fi

  at="$(git -C "$dir" rev-parse --short=7 HEAD 2> /dev/null || true)"
  if [[ "$at" != "$sha" ]]; then
    echo "Cached reference $sha: its worktree is at '$at'." >&2
    return 1
  fi

  if [[ ! -r "$cache" ]]; then
    echo "Cached reference $sha: no CMakeCache.txt, so how it was built is unknown." >&2
    return 1
  fi

  cached_arch="$(cache_value "$cache" CHESSO_ARCH)"
  cached_tune="$(cache_value "$cache" CHESSO_TUNE)"
  if [[ "$cached_arch" != "$want_arch" || "$cached_tune" != "$want_tune" ]]; then
    echo "Cached reference $sha: built arch '$cached_arch' tune '$cached_tune', candidate is arch '$want_arch' tune '$want_tune'." >&2
    return 1
  fi

  cached_why="$(not_plain_release "$cache")"
  if [[ -n "$cached_why" ]]; then
    echo "Cached reference $sha: built $cached_why, not a plain Release build." >&2
    return 1
  fi

  cached_cxx="$(cache_value "$cache" CMAKE_CXX_COMPILER)"
  if [[ -n "$want_cxx" && "$cached_cxx" != "$want_cxx" ]]; then
    echo "Cached reference $sha: built with '$cached_cxx', candidate with '$want_cxx'." >&2
    return 1
  fi

  cached_flags="$(cache_value "$cache" CMAKE_CXX_FLAGS_RELEASE)"
  if [[ -n "$want_flags_release" && "$cached_flags" != "$want_flags_release" ]]; then
    echo "Cached reference $sha: built with release flags '$cached_flags', candidate with '$want_flags_release'." >&2
    return 1
  fi

  # Asked only of a cache that names its compiler, as every cache cmake
  # writes does; the tests' stub caches name none.
  if [[ -n "$cached_cxx" ]]; then
    if [[ ! -r "$dir/build/$cxx_version_file" ]]; then
      echo "Cached reference $sha: no record of its compiler's version." >&2
      return 1
    fi
    kept_version="$(< "$dir/build/$cxx_version_file")"
    now_version="$(cxx_version "$cached_cxx")"
    if [[ -z "$now_version" || "$kept_version" != "$now_version" ]]; then
      echo "Cached reference $sha: built by '$kept_version', '$cached_cxx' is now '$now_version'." >&2
      return 1
    fi
  fi

  return 0
}

# BUILD A COMMIT INTO ITS OWN WORKTREE, ONCE PER COMMIT, AND PRINT THE BINARY.
# One function for both sides, called twice, because the two sides of a CAND
# run have to be built the same way or the difference between them is the
# build and not the change. It was the reference's block alone until S151.
#
# The progress line goes to stderr: stdout is the binary path this function
# returns, and a `Building ...` on it would be captured into the caller's
# variable instead of read. Both streams land in the same log for a detached
# run, which is the only place either is read.
#
# EVERY COMMAND IN HERE IS CHECKED BY HAND, BECAUSE `set -e` DOES NOT REACH
# INSIDE A COMMAND SUBSTITUTION. Both call sites are `x="$(build_ref ...)"`,
# and bash does not apply errexit to the subshell that runs: a `cmake` exiting
# 1 left the function running on to its final `echo` and the caller taking a
# path to a file that was never produced. Measured 2026-09-12 on the reference
# side: the banner printed, fastchess was handed `cmd=<nonexistent>`, every
# game failed to start and the script reached `SPRT-RUN-DONE` -- a run that
# looks finished and played nothing. The inline block this function replaced
# was not exposed, because it ran in the script's own shell where errexit
# applies; the factoring is what moved it into a subshell.
#
# So each command ends in `|| return 1` and the binary is re-checked before the
# path is printed. Returning without printing is deliberate: the caller then
# gets an empty string, and its own `[[ -x ]]` check is the second line of
# defence rather than the first. Case 17 of tests/test_fastchess_script.sh.
build_ref()
{
  local sha="$1"
  local dir binary built_cxx
  dir="$(git rev-parse --show-toplevel)/.ref-builds/$sha" || return 1
  binary="$dir/build/src/chesso"

  # A cached binary that does not answer ref_cache_ok's three questions is
  # cleared rather than played. `git worktree remove` and not a bare `rm -rf`:
  # the directory is a registered worktree, and a bare removal leaves the
  # registration behind, which makes the `git worktree add` below refuse the
  # path. `prune` covers the fallback and any registration a hand-removed
  # directory left. If the directory somehow survives, this returns rather than
  # falling through to play what it just judged unplayable.
  if [[ -x "$binary" ]] && ! ref_cache_ok "$dir" "$sha"; then
    echo "Clearing that worktree and rebuilding $sha." >&2
    git worktree remove --force "$dir" > /dev/null 2>&1 || rm -rf "$dir" || return 1
    git worktree prune > /dev/null 2>&1 || true
    [[ ! -e "$dir" ]] || return 1
  fi

  if [[ ! -x "$binary" ]]; then
    echo "Building reference $sha ..." >&2
    git worktree add --detach "$dir" "$sha" > /dev/null || return 1
    # Configured with the candidate's own arch, tune, compiler and release
    # flags rather than with bare defaults, so the two sides of the match do not
    # differ by those. They can
    # still differ by the build: each commit's own CMake decides the rest, and
    # a commit before S273 builds without the branch padding a later one
    # applies (cmake/arch.cmake) -- 1.5 to 3 % in single-process timings on the
    # workstation. The banner's padding line says which side has it. An older
    # commit that has no such option takes the -D as an unused variable and
    # keeps it in its cache, which is what makes the judgement above stable
    # there too.
    cmake -S "$dir" -B "$dir/build" -G Ninja \
      -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_COMPILER_LAUNCHER=ccache \
      ${want_cxx:+"-DCMAKE_CXX_COMPILER=$want_cxx"} \
      ${want_flags_release:+"-DCMAKE_CXX_FLAGS_RELEASE=$want_flags_release"} \
      -DCHESSO_ARCH="$want_arch" -DCHESSO_TUNE="$want_tune" > /dev/null \
      || return 1
    cmake --build "$dir/build" --target chesso \
      -j"$(sysctl -n hw.logicalcpu 2> /dev/null || nproc)" > /dev/null || return 1
    # A build that exits 0 and produces nothing is the same failure as one that
    # exits 1, and it is the one a wrong target name or a moved output path
    # gives.
    [[ -x "$binary" ]] || return 1
    built_cxx="$(cache_value "$dir/build/CMakeCache.txt" CMAKE_CXX_COMPILER)"
    if [[ -n "$built_cxx" ]]; then
      cxx_version "$built_cxx" > "$dir/build/$cxx_version_file" || return 1
    fi
  fi

  echo "$binary"
}

# The candidate is the working tree unless CAND named a commit. In that mode
# build/ is neither read nor required, so the readability check that guards the
# working-tree binary would be asking about a file nothing plays.
if [[ -n "$cand_sha" ]]; then
  candidate="$(build_ref "$cand_sha")" \
    || fail "building the candidate $cand_sha failed; its output is above"
  [[ -x "$candidate" ]] \
    || fail "building the candidate $cand_sha left no binary at '$candidate'"
else
  [[ -x "$candidate" ]] || fail "no candidate at $candidate, build it first"
fi

# Snapshot both sides before playing a single game.
#
# fastchess spawns the engine binary once per game, so pointing it at build/
# means a rebuild part way through silently swaps the engine under the match
# and the result becomes a mixture of two versions. That has already happened
# once. Copying it makes the match immune to whatever the working tree does
# next.
#
# The template is spelled out rather than passed to `mktemp -t`, which is a
# BSD-ism: GNU mktemp rejects a template with no X's in it and the script died
# here on Linux, before a single game.
#
# A CAND candidate is snapshotted too, deliberately: one code path, and a
# `.ref-builds/` worktree rebuilt or removed during a run swaps the engine
# under the match exactly as a `build/` rebuild does. Since S363 the reference
# too, both in OUT and kept for a resume.
#
# Where each side was built, for the banner's padding line, and the tree it
# was built from, for check_identity, read before the snapshot replaces the
# path: build/ for the working tree, the commit's own worktree under CAND.
cand_build_cache="${candidate%/src/chesso}/CMakeCache.txt"
cand_tree="${candidate%/build/src/chesso}"
snapshot="$(mktemp "$outdir/chesso-candidate.XXXXXX")"
cp "$candidate" "$snapshot"
chmod +x "$snapshot"
candidate="$snapshot"

reference="$(build_ref "$ref_sha")" \
  || fail "building the reference $ref_sha failed; its output is above"
[[ -x "$reference" ]] \
  || fail "building the reference $ref_sha left no binary at '$reference'"
ref_build_cache="${reference%/src/chesso}/CMakeCache.txt"
ref_tree="${reference%/build/src/chesso}"
snapshot="$(mktemp "$outdir/chesso-reference.XXXXXX")"
cp "$reference" "$snapshot"
chmod +x "$snapshot"
reference="$snapshot"

# The relay's snapshot, for the candidate's reason. fastchess splits `args=` on
# spaces, so a path holding one would hand the relay the wrong engine; refused
# rather than quoted, since how fastchess reads quotes there is not documented.
# The blob is what played: HEAD's own when the banner says so.
#
# The notes file is where the relay writes a `position` line it passed
# unchanged: fastchess discards an engine's stderr, and the engines inherit
# this environment. Emptied here, so a note in it is this run's, and named on
# the banner, so a watcher can poll it while the run plays.
launcher=()
if [[ -n "$bare_fen" ]]; then
  relay_tmpdir="$(mktemp -d "${TMPDIR:-/tmp}/chesso-relay.XXXXXX")"
  relay_snapshot="$relay_tmpdir/bare_fen_relay.py"
  cp "$relay_source" "$relay_snapshot"
  for path in "$relay_snapshot" "$candidate" "$reference"; do
    [[ "$path" != *[[:space:]]* ]] \
      || fail "BARE_FEN=1 passes '$path' to the relay through fastchess's args=, which splits on spaces"
  done
  launcher=("$relay_python" -I "$relay_snapshot")
  relay_notes_file="$outdir/relay_notes.txt"
  : > "$relay_notes_file"
  export BARE_FEN_RELAY_NOTES="$relay_notes_file"
  relay_blob="$(git hash-object --no-filters "$relay_snapshot")"
  if [[ "$relay_blob" == "$(git rev-parse -q --verify HEAD:tools/bare_fen_relay.py 2> /dev/null || true)" ]]; then
    relay_state="HEAD's"
  else
    relay_state="NOT HEAD's tools/bare_fen_relay.py"
  fi
fi

# A busy machine invalidates a timed match, and it is worth knowing before
# spending an hour rather than after.
#
# THE ONE-MINUTE LOAD AVERAGE, AGAINST THE CORE COUNT. This summed
# `ps -A -o %cpu=` until S212, which is each process's average over its own
# lifetime and not what the machine is doing now: measured here at a one-minute
# load average of 0.79 that sum read 255, over the 60 it warned at, so the
# guard fired on every run and carried no information (2026-09-10 adversarial
# F32). The load average is the number of tasks runnable or in uninterruptible
# sleep, which is the quantity a match competes with.
#
# THE THRESHOLD IS A QUARTER OF THE MACHINE -- 3.00 here, of 12 cores. A match
# already books every core it can see (DEC-050), so the question is not whether
# anything else is running -- something always is -- but whether enough is
# running that the games queue behind it rather than behind each other, and a
# quarter of the cores is where that starts. An idle machine here reads 0.00 to
# 1.00 one-minute, so the guard stays quiet, and that is what makes it worth
# reading when it does not. It warns and refuses nothing, as before: the
# judgement is the reader's.
#
# Neither readable is a stated non-check and not a silent pass. macOS has no
# /proc/loadavg and answers `sysctl -n vm.loadavg` with `{ 0.79 0.91 0.95 }`,
# whose second field is the one-minute figure; a machine with neither gets a
# line saying the guard did not run.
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
    echo "         much as the engine. Check with: ps aux | sort -rnk3 | head"
    echo
  fi
fi

# The commit date beside each sha is what makes a stale reference visible
# before an hour is spent on it: a pair of shas says nothing about how far
# apart the two sides are, and the old fixed default was two weeks and several
# hundred Elo behind without one line of this banner saying so. S160.
#
# The dirty flag is the one computed above, not a second `git diff`: two calls
# can disagree if the tree changes mid-run, and the one the guard judged is the
# one the banner has to report.
commit_date()
{
  git show -s --date=short --format=%cd "$1"
}

# Whether a side's build pads branches off 32-byte boundaries, from the
# CHESSO_BRANCH_PAD entry cmake/arch.cmake records in that build's cache since
# S273. The padding alone moved single-process timings 1.5 to 3 % on the
# workstation, and `config` above does not match the padding, so two sides can
# differ in it -- a reference before S273 does -- and this is where that shows.
# A cache with no entry is a commit whose CMake never padded.
pad_state()
{
  case "$(cache_value "$1" CHESSO_BRANCH_PAD)" in
    ON) echo "on" ;;
    "") echo "off (unrecorded: before S273)" ;;
    *) echo "off" ;;
  esac
}

dirty=""
((diff_status == 0)) || dirty="  + uncommitted changes"

# With CAND the candidate line carries that commit and NO dirty flag: the flag
# describes the working tree, the working tree is not being played, and a run
# that reported `+ uncommitted changes` beside a commit candidate would be
# saying the opposite of what it measured. The engine name was set above, by
# the same rule, so the PGN says which commit -- and which diff -- it held.
if [[ -n "$cand_sha" ]]; then
  echo "candidate  $cand_sha  $(commit_date "$cand_sha")"
else
  echo "candidate  $head_sha  $(commit_date HEAD)$dirty"
fi
if [[ -n "$diff_file" ]]; then
  echo "diff       $diff_file  blob $diff_hex"
fi
echo "reference  $ref_sha  $(commit_date "$ref_sha")"
echo "sha256     cand $(sha256_of "$candidate")  $candidate"
echo "sha256     ref  $(sha256_of "$reference")  $reference"
# What the candidate was built as, which the reference is built to match. Two
# shas say which commits were compared and nothing about whether the two
# binaries were compiled for the same machine; this is the other half. The
# `build` line is the candidate's own cache's build type and compiler,
# `unrecorded` when it holds none (S361); a line of its own, because scripts
# such as adocs/data/S126_boundary.sh match `config` whole.
echo "config     arch $want_arch  tune $tune_label"
echo "build      type $(cache_value "$cand_build_cache" CMAKE_BUILD_TYPE unrecorded)  cxx $(cache_value "$cand_build_cache" CMAKE_CXX_COMPILER unrecorded)"
echo "padding    cand $(pad_state "$cand_build_cache")  ref $(pad_state "$ref_build_cache")"
echo "tc $tc  hash $hash  concurrency $concurrency of $all_cores cores"
echo "book       $(basename "$book")"
echo "seed       $seed"
if [[ -n "$bare_fen" ]]; then
  echo "relay      bare FEN each move, both sides: tools/bare_fen_relay.py blob ${relay_blob:0:12} ($relay_state)"
  echo "           on $relay_python -I, python-chess $chess_version"
  echo "           notes to $relay_notes_file"
fi
if [[ -n "$sprt_args" ]]; then
  echo "bounds     $sprt"
  # Rounds and games both, because a pre-registration books games and fastchess
  # is handed rounds: each round is two games under -repeat.
  if [[ -n "$sprt_cap" ]]; then
    echo "cap        $sprt_cap rounds, $((2 * sprt_cap)) games, from SPRT_ROUNDS; no bound by then is no verdict"
  fi
else
  echo "bounds     none -- fixed $rounds rounds, a calibration or drift reading, NOT a verdict"
fi
echo "out        $outdir"
echo

# WHAT EACH SIDE SAYS IT IS, ASKED BEFORE THE FIRST GAME. The two names on the
# argv below -- `cand-<sha>[+<hex>]` and `ref-<sha>` -- are this
# script's own variables, so until S212 every archived PGN's engine names were
# an assertion about what was meant to be built rather than a property of what
# played (2026-09-10 adversarial F05). The banner does not close it either: it
# reports the same intention. `rating.sh` has refused an opponent whose
# `id name` disagrees with the manifest since DEC-068, after exactly this class
# of mistake put a development build where a tagged one was expected, and
# nothing did it for chesso's own binary. DEC-020's +301 Elo is what the class
# costs when it fires.
#
# The engine answers `id name Chesso <sha>[-dirty] <arch>[ tune]`, stamped
# through a header regenerated on every build (S212), so the sha is the commit
# the binary was compiled from.
#
# THE THREE ANSWERS, AND WHAT EACH ONE MEANS.
#
#   `Chesso <sha>` agreeing with the label   plays.
#
#   `Chesso` with nothing after it           plays, with a line saying the
#     check did not happen. Every commit before S212 answers the bare literal,
#     and most of what the reference mechanism exists to reach is one of them:
#     refusing would make `REF=<any older sha>` unrunnable, which is a worse
#     instrument than one that says what it could not verify.
#
#   anything else                            refused: a stamp under 7
#     characters, empty included, which names no commit, or one that is not
#     the label's commit or whose `-dirty` its own test does not bear out.
#
# `-dirty` IS HELD TO THE STAMP'S OWN TEST, EITHER WAY, IN THE TREE THAT SIDE
# WAS BUILT FROM: build/'s checkout for the working tree, `.ref-builds/<sha>`
# otherwise. cmake/build_info.cmake appends it when `git diff --quiet HEAD`
# fails -- tracked files, staged or not, never an untracked one -- so a
# `-dirty` binary where that finds nothing was built from edits no longer on
# disk, and a clean one where it finds something was built without them. A
# rebuild clears either. This used to key on the `git add -A` reading above,
# which counts untracked files, and allowed `-dirty` without requiring it;
# rating.sh separated the two readings at S349, and this follows it (S356).
#
# The probe is rating.sh's, guard for guard, including why `|| true` is the
# point rather than a swallowed error: not every engine exits on `quit`, so
# `timeout` returns 124 for a probe that in fact answered, and under
# `set -o pipefail` that status would kill this script with no message. The
# caller checks the string. Under BARE_FEN=1 the probe goes through the relay,
# as the games do; the relay passes `uci` and `id name` unchanged.
if command -v timeout > /dev/null; then
  timeout_cmd=timeout
elif command -v gtimeout > /dev/null; then
  timeout_cmd=gtimeout
else
  fail "neither timeout nor gtimeout on PATH, so neither side can be asked what it is -- brew install coreutils on macOS"
fi

engine_id()
{
  { printf 'uci\nquit\n' | "$timeout_cmd" -k 1 5 ${launcher[@]+"${launcher[@]}"} "$1" 2> /dev/null \
    | sed -n 's/^id name //p' | head -1 | tr -d '\r'; } || true
}

check_identity()
{
  local binary="$1" label="$2" want="$3" tree="$4"
  local got name rest token bare redo stamp_status=0

  got="$(engine_id "$binary")"
  [[ -n "$got" ]] \
    || fail "the $label printed no 'id name' line within 5s of 'uci'"

  echo "id name    $label  $got"

  name="${got%% *}"
  [[ "$name" == "Chesso" ]] \
    || fail "the $label says 'id name $got', which is not this engine"

  if [[ "$got" == "Chesso" ]]; then
    echo "           ^ no build stamp: every commit before S212 answers the bare"
    echo "             literal, so what this binary holds cannot be checked here."
    return 0
  fi

  rest="${got#"$name"}"
  rest="${rest# }"
  token="${rest%% *}"
  bare="${token%-dirty}"
  redo="clear it with 'git worktree remove --force $tree' and run again, which rebuilds it"
  if [[ "$tree" == "$repo" ]]; then
    redo="rebuild it with 'cmake --build build' and run again"
  fi

  ((${#bare} >= 7)) \
    || fail "the $label says 'id name $got', whose stamp '$bare' is under 7 characters, too short to name a commit; $redo"

  # An abbreviation against an abbreviation: the engine's comes from
  # `git rev-parse --short=7` at build time and the label's from the same command
  # in this script, so they are the same length on the same repository.
  # Compared as prefixes anyway, so a build stamped with eight digits, as
  # every build from 2026-12-10 until S451 was, is a longer answer and not a
  # refused run.
  if [[ "$bare" != "$want"* && "$want" != "$bare"* ]]; then
    fail "the $label says it was built from '$bare', but this run labelled that side '$want' -- the binary is not the commit the banner claims"
  fi

  git -C "$tree" diff --quiet HEAD || stamp_status=$?
  case "$stamp_status" in
    0) [[ "$bare" == "$token" ]] \
      || fail "the $label says '$token', but 'git diff HEAD' in $tree, the test its stamp is made by, finds nothing uncommitted, so it was built from edits no longer on disk; $redo" ;;
    1) [[ "$bare" != "$token" ]] \
      || fail "the $label says '$token', but 'git diff HEAD' in $tree, the test its stamp is made by, finds uncommitted changes it was built without; $redo, or revert them" ;;
    *) fail "git diff --quiet HEAD exited $stamp_status in $tree, so whether the $label's stamp should read -dirty is unknown" ;;
  esac
}

check_identity "$candidate" "$cand_name" "${cand_sha:-$head_sha}" "$cand_tree"
check_identity "$reference" "ref-$ref_sha" "$ref_sha" "$ref_tree"
echo

# Each side's command: the binary, or the relay's python with the relay and the
# binary as its arguments.
cand_cmd=(cmd="$candidate")
ref_cmd=(cmd="$reference")
event="chesso $tag $stamp srand=$seed"
if [[ -n "$bare_fen" ]]; then
  cand_cmd=(cmd="$relay_python" args="-I $relay_snapshot $candidate")
  ref_cmd=(cmd="$relay_python" args="-I $relay_snapshot $reference")
  event="$event bare-fen"
fi

# The record a resume reads, and fastchess in OUT, where it saves its state.
fastchess_path="$(type -P fastchess)" || fail "no fastchess on PATH"
record "out $outdir"
record "run tag $tag cand $cand_name ref ref-$ref_sha bare_fen ${bare_fen:-0}"
for what in "candidate $candidate" "reference $reference" "fastchess $fastchess_path" "book $book" \
  "script $repo/$(basename -- "$0")"; do
  record "${what%% *} sha256 $(sha256_of "${what#* }") ${what#* }"
done
while read -r key now; do record "$key $now"; done < <(machine)
record "segment 1 counted-before 0 started $(date '+%Y-%m-%d %H:%M:%S %z')"
cd "$outdir"

fastchess \
  -engine "${cand_cmd[@]}" name="$cand_name" \
  -engine "${ref_cmd[@]}" name="ref-$ref_sha" \
  -openings file="$book" format="$book_format" order=random \
  -srand "$seed" \
  -each tc="$tc" option.Hash="$hash" option.Threads=1 \
  $sprt_args \
  $adjudication \
  $mate_pv_check \
  -rounds "$rounds" \
  -repeat \
  -concurrency "$concurrency" \
  -recover \
  -event "$event" \
  -pgnout file="$pgnfile" nodes=true timeleft=true \
  -log file="$logfile"

after_match
