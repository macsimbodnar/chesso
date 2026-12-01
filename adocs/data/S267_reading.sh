#!/usr/bin/env bash
#
# S267: THE READING AT PART B'S VERDICT (DEC-366) -- three runs on `achesso`'s HEAD, each a
# stage of this one script, pre-registered here before any game is played:
#
#   gauntlet  one gauntlet in S152's form: `rating.sh` rated, 10+0.2, Hash 128, S264's seven
#             anchors, 334 rounds a pairing, 4676 games. A reading, not the claim (S152's).
#   drift     S267's drift point: HEAD against `1680439`, 1000 pairs, 2000 games, at the
#             harness regime -- 8+0.08, Hash 16, `noob_3moves.epd` -- in S199's form. G.
#   ltc       the DEC-202 reading beside it: the same pair, 1000 pairs, 2000 games, at
#             32+0.32, Hash 64. An estimate, never a verdict.
#
#   adocs/data/S267_reading.sh check <gauntlet|drift|ltc>    every check, the command, exit 0
#   adocs/data/S267_reading.sh <gauntlet|drift|ltc>          every check, then the run
#   adocs/data/S267_reading.sh banner <run> <out> <console>  the run's banner against the pin
#
# Written 2026-12-01 in S267's preparation, before any of it ran, and amended the same day to
# DEC-369's rulings and to S349's `rating.sh`. Nothing here was run but `check`, and each stage
# against a stub fastchess, on the preparing worktree. Run from the main tree,
# `/home/max/ws/chesso`, at whatever `achesso`'s HEAD is at launch; the script finds the tree
# from its own path.
#
# THE PINS ARE NOT IN THIS FILE. `head`, `bench` and `cand_sha256` are read from
# `.tuning/coord/S267/pins.env` under the tree (gitignored, untracked), which the coordinator
# writes after the last commit and the clean build. A tracked edit here would make `git diff
# --quiet HEAD` non-empty, and S349's `rating.sh` then refuses the clean build, or, rebuilt,
# rates a `-dirty` one. Three lines, `key=value`, no spaces, `#` lines ignored, each key once:
#   head=<HEAD's sha, 7 to 40 hex>
#   bench=<the total `chesso bench` must print, decimal>
#   cand_sha256=<sha256 of build/src/chesso built clean at head, 64 hex>
# Refused: a missing file, another key, a key twice or not at all, a malformed value, and a
# value that disagrees with what the script finds. Each stage prints the pins and the file's
# sha256; each run copies the file into its `$OUT`; the record commits it as
# `adocs/data/S267_pins.txt`.
#
# THE ORDER: gauntlet, drift, ltc. The gauntlet first because it is the reading the plan turns
# on and because it is the one run that cannot be resumed (STOPS below), so it takes the first
# four-hour window; the 32+0.32 reading last because it is the least read by any outcome and
# the one run that can be resumed. No run's start waits on another's result and no run is
# skipped on one: all three are played whatever the others read.
#
# THE OUTCOMES, WRITTEN BEFORE A GAME (DEC-366 (3), verbatim in their arithmetic).
#
#   G  the drift point's Elo point estimate, HEAD against `1680439` (S267 accepts (2), (3)).
#      G >= 232 continues the order; G < 232 stops it: S126 does not start until the
#      coordinator has put to the owner the shortfall in self-play Elo, the reserve candidates
#      with their evidence and price, and a recommendation, and the owner has ruled; the
#      network's timing is not among the options (DEC-179). 232 does not move (DEC-258).
#   R  the gauntlet's anchor mean, the plain mean of the seven per-anchor solves; h its 95 %
#      half-width (HOW h IS READ below). Then by the gauntlet:
#      (a) R >= 3000: the mark is read at the standing control. The coordinator puts the phase
#          question to the owner with S343's costed proposal (DEC-179 keeps the un-parking the
#          owner's); S102's screen, S266 and S133 move to the reserve; S126 runs meanwhile.
#      (b) 3000 - h <= R < 3000: not read as met. S126, then S127, then the gauntlet again,
#          which is S152's; S102's screen, S266 and S133 wait on that second reading.
#      (c) R < 3000 - h: short. S126 and S127 run first, then S102's screen, S266 and S133 in
#          the written order, each against the refit's constants.
#      The gate comes first (DEC-369 (3)): (a) to (c) apply when G >= 232; G < 232 stops the
#      order whatever R reads, and R goes to the owner with the shortfall.
#   The 32+0.32 reading enters no outcome. It plays the drift point's pair, HEAD against
#   `1680439` (DEC-369 (4)), and is recorded beside G with the ratio of the two nElo figures,
#   the transfer of the same pair to four times the control, for S152's second control and
#   DEC-368.
#
# HOW R AND h ARE READ (adocs/data/S267_gauntlet_reading.py, tested on S240's run before
# this one). `rating.sh` prints one `ordo` solve per anchor -- `ordo -a <list rating> -A
# <anchor>`, -s 1000 -F 95 -- and nothing else: **no anchor mean and no interval on one.**
# S240's 2765.7 was the five lines averaged by hand; `specs.md`'s "no narrower than about
# +/-60" is a floor stated by the 2026-09-10 audit, never computed; ordo's per-anchor +/-
# (23 to 36 at S240) is one anchor's interval with that anchor held fixed. So "3000 - h" has no
# meaning until h is defined, and DEC-369 (1) defines it, before a game:
#   h = h_t = t(0.975, 6) x s / sqrt(7) = 2.4469 x s / 2.6458, s the standard deviation of the
#       seven solves -- the mean's 95 % half-width with the anchor as the sampling unit. It
#       carries the anchor-choice dispersion, the largest term the 2026-09-10 audit named,
#       and each solve's game noise and list error inside it. At S240's five it reads 47.38.
#   Printed beside it and not read by an outcome: h_stat, the games' and the list's errors
#   alone, sqrt(sum ordo95^2 + sum list^2) / 7 (13.71 at S240's five), which leaves out the
#   anchors' disagreement and would put an engine truly at 3000 -- which F08's arithmetic
#   reads as 2964 to 2981 -- in (c); and 60, `specs.md`'s floor for one solve.
#   Ruled by DEC-369 (1), 2026-12-01: h is h_t; h_stat and 60 are printed beside it and decide
#   nothing.
# Beside R and h (DEC-366 (2), F08), qualifying the reading and never moving DEC-258 (1)'s bar:
# the per-anchor line (list rating, games, score, solve, ordo's 95 %, distance from R); the
# OLS line of solve on list rating, its value at 3000 with its 95 %, and 1 - slope (DEC-077's
# compression); the mean over the anchors within 200 of 3000 -- Leorik 2.4, Weiss 1.1 and
# Stash v30.0 on every list read so far (2830 or 2829, 2987, 3153).
#
# THE LIST'S RATINGS. `rating.sh` reads the anchors' ratings from the CCRL Blitz list at run
# time (`tools/ccrl_rating.py`, `https://computerchess.org.uk/ccrl/404/rating_list_all.html`,
# which answers 302 to `/404/...`) and caches the page as `$OUT/ccrl_list.html`; a cache that
# exists is read and nothing is fetched. `tools/ccrl_rating.py` sends `User-Agent:
# chesso-S087`, which names this project to the site (S355 changes it), so this script fetches
# the page itself before the first game with curl's own client string and leaves it in
# rating.sh's cache: the run then sends nothing. A fetch that fails, or a page missing an
# anchor, refuses the run before a game (DEC-369 (2)); it is retried. **The solve uses the
# list as it stands on the day** (DEC-369 (2)), as every rated run has
# (S087, S088, S240): DEC-366 (1) pins the manifest -- the seven engines and their binaries,
# `references.tsv`, md5s below -- and the manifest never held ratings. The page's own
# "Computed on" date goes in the record. S264's 2026-10-12 read (`S267_anchor_ratings_
# 2026-10-12.tsv`) is printed beside as a re-read of the same games: on the list computed
# 2026-11-28 five anchors read one lower (2388, 2567, 2662, 2713, 2829, 2987, 3153 against
# 2389, 2568, 2663, 2714, 2830, 2987, 3153), so R moves by -0.71 between the two; at S240's
# five the same re-read moved R by +0.60.
#
# WHAT IS A RATING (DEC-108, S267 accepts (6)). The drift point and the 32+0.32 reading are
# self-play against an earlier chesso and are not ratings: no figure of theirs enters
# `specs.md`'s measured strength, and none is converted to the list by a factor there. The
# gauntlet is `rating.sh` rated, the instrument S240's 2766 came from; DEC-366 calls it a
# reading and DEC-108's "once" now counts three. DEC-369 (6), amending accepts (6): R, with
# h, the spread and the per-anchor line, enters `specs.md`'s measured strength as a dated
# reading at 10+0.2 that is expressly not the claim. Never in `specs.md` on any outcome: G, the
# 32+0.32 figure, the fitted line's value, the near-mark mean, h_stat, any self-play-to-list
# conversion, and any sentence that the mark is met (the claim is S152's).
#
# THE CANDIDATE'S IDENTITY (`2026-12-01_adversarial-F02`). Since S349 (`5a3bfe4`) `rating.sh`
# asks its snapshot for `id name` before a game, refuses a sha that is not HEAD's, a bare or
# short stamp, the tune build, and a `-dirty` that disagrees with `git diff --quiet HEAD`
# either way, and names the side `chesso-<sha>` in the PGN, ordo's tables and the report. This
# script keeps its own check before that one, because the sha256 pin is the stronger: it
# refuses unless `build/src/chesso` answers `id name Chesso <head> native` (no `-dirty`, no
# `tune`), is no older than any source, benches `bench` and hashes to `cand_sha256`, and the
# tracked tree is HEAD's (`git diff --quiet HEAD`, or rating.sh refuses the clean build);
# `banner` then checks the snapshot rating.sh plays (the newest `/tmp/chesso-rated.*`) against
# the same sha256 and the banner's `candidate` and `pgn name` lines against `head`, and the
# reader refuses a `-dirty` or `-tune` name. A clean build of one commit is the same bytes
# wherever it is built (measured: `1680439` built in two directories, `cb95391b...` both;
# `d10092f` in three, `f6d6d44b...` each), so `cand_sha256` is also what the drift stage builds
# into `.ref-builds/<head>` for the drift and 32+0.32 runs; there `fastchess.sh`'s own check
# has the holes S356 closes, and the sha256 pins on both sides stand in for it.
#
# THE REFERENCE, `1680439` (2026-09-26, "Remove S237's hindsight reductions on their H0"),
# the build S240 rated: `bench` 4803214, `id name Chesso 1680439 native`, sha256 `ref_sha256`
# below, padding off (it predates S273) as in both earlier rows of the series. Absent from the
# main tree's `.ref-builds/` on 2026-12-01, so the drift stage builds it -- and HEAD beside it
# -- from the commit with `fastchess.sh`'s `build_ref` commands before it starts the run, and
# checks both against their pins: `fastchess.sh` then finds them cached, and its load guard,
# read straight after it builds, does not report the build's own load (S261's drift point
# printed that warning at 3.10).
#
# WHAT EACH RUN COSTS, from the measured rates (`.moltke.local.md`, S152, S264; DEC-155):
#   gauntlet  4676 games at 1349 (S240's run 2) to 1299 (S264's smoke) an hour: 3 h 28 m to
#             3 h 36 m; budget 3 h 40 m, up to 3 h 50 m if the governor costs what it cost
#             at 8+0.08 (below). Ceiling 28800 s.
#   drift     2000 games at 2110 an hour: 57 m (the 2026-11-01 row took 52 m 56 s), plus two
#             builds of a minute or less and the wait for the load to settle. Ceiling 7200 s.
#   ltc       2000 games at 534 to 545 an hour: 3 h 40 m to 3 h 45 m (S261's took 3 h 42 m).
#             Those were read under `performance`; the governor reads `powersave` today, and
#             the 8+0.08 rate read 7 % lower under it (2110 against 2277), so up to 4 h 00 m.
#             Ceiling 27360 s (S109's, S261's).
#   Each under four hours, so each starts when ready (DEC-155); 8 h 05 m to 8 h 50 m of
#   play, about 8.5 h with the checks between. Fixed rounds, no bounds: DEC-143's worst case
#   is the games themselves. Resolution: 1000 pairs read about +/-15.2 nElo; S240's five solves
#   carried ordo's +/-23 to +/-36 each.
#
# THE REGIME, checked by `check` and by each run before its first game: kernel `kernel`,
# `fastchess_version`, ordo 1.2.6 on PATH, 12 cores, `books/noob_3moves.epd` and
# `books/8moves_v3.pgn` at the sha256s below, `rating.sh`, `fastchess.sh` and the tools they
# call as committed at HEAD, the one-minute load average at or under 3.00 (the harnesses'
# quarter of the machine) at the first game, waited for up to ten minutes and refused after,
# and the governor read and printed, never set (DEC-195). The last
# fixed-rounds A/A, 2026-11-12, `7214ce5` against itself, was taken under this kernel and
# fastchess on this book; S349 changes only the candidate's name in rating.sh's command line
# (its accepts (5)). If the kernel, fastchess, a book or the machine has moved by launch, the
# 1000-game A/A comes first (DEC-143) and this script refuses until its pins are re-written.
#
# THE ABORT RULE, every run. Void, and nothing read:
#   1. a crash, disconnect, stall or illegal move -- the harness voids itself
#      (`RATING-RUN-INVALID`, `SPRT-RUN-INVALID`);
#   2. time forfeits over 1.0 % of an engine's own games: `rating.sh` voids itself (DEC-075);
#      for drift and ltc `tools/forfeit_report.py --max-pct 1.0` over the PGN, either side
#      (S101's rule, DEC-202 (4)'s);
#   3. a banner that is not the pin: `banner` prints `S267-BANNER-MISMATCH`, the run is
#      stopped at once (kill its session) and relaunched when the cause is fixed;
#   4. another load: a build, a suite, a fit, a second match or any other CPU-bound process
#      of another session seen while the run plays; the watcher logs the load average each
#      poll as the record of it. For drift and ltc DEC-363's ten-minute node-rate bins are
#      read before the figure is written (`S267_bins.py <OUT>/games.pgn`, last line `S267-BINS:
#      STANDS` or `VOID`): a dip that is asymmetric, or holds a forfeit, voids; a symmetric
#      one is recorded. The gauntlet's PGN carries no node counts, so a load seen there voids;
#   5. power lost, a hang, a reboot the owner did not command: void (DEC-362);
#   6. the watcher's ceiling: void;
#   7. the owner's stop: STOPS below.
#   Nothing else stops a run, and no run is stopped on what its figures read.
#
# STOPS AND RESUMES (DEC-362; read in fastchess `daa3ea2`'s source, not tried with games).
#   gauntlet  RESTARTS FROM ZERO. One fastchess invocation, eight engines; fastchess 1.8.1
#             drops the saved statistics of any tournament of more than two engines when it
#             resumes ("Stats will be dropped for more than 2 engines", `cli.cpp`), and its
#             round counter restarts at games played over games per pairing, which is a
#             two-engine count. A resume would play a fresh gauntlet into the same PGN. The
#             void run's games are archived and never read. Cost: the hours played.
#   drift     RESTARTS FROM ZERO: at most 57 m lost, cheaper than a two-segment reading that
#             S199_drift.py does not take.
#   ltc       resumed under DEC-362's five conditions, extended to this fixed-games run by
#             DEC-369 (5). Each run is launched from its own `$OUT`, so fastchess's
#             `config.json` is that run's and lands beside its PGN. The procedure is in the
#             step file.
#
# NO COMMIT FROM THE GAUNTLET'S LAUNCH TO THE LAST RUN'S END (DEC-369 (7)): every stage refuses
# a HEAD that is not `head`, and a new commit would also move the build stamp and with it
# `cand_sha256`. The record is committed after all three.
#
# LAUNCH (the coordinator, from `/home/max/ws/chesso`, each on its own command line, PID from $!):
#   nohup setsid -w nice -n 10 adocs/data/S267_reading.sh gauntlet > .tuning/s267_gauntlet.console 2>&1 & echo $!
#   nohup setsid -w nice -n 10 adocs/data/S267_reading.sh drift > .tuning/s267_drift.console 2>&1 & echo $!
#   nohup setsid -w nice -n 10 adocs/data/S267_reading.sh ltc > .tuning/s267_ltc.console 2>&1 & echo $!
# Markers: `RATING-RUN-(DONE|FAILED)` for the gauntlet, `SPRT-RUN-(DONE|FAILED)` for the other
# two, printed by this script's own refusals as by the harnesses. The four-exit watcher is in
# the step file.
#
# OPEN FINDINGS THE RUNS ARE TAKEN WHILE OPEN (BUGS as scoped by DEC-171), none reached by these
# runs: `2026-12-01_adversarial` F01 and F03 (S348, the SAN parser, read by
# `pgn_to_positions` and `make_book` only -- fastchess reads both books); F04 (S350, the
# gate); F05 (S351, a `position` with an unknown base -- fastchess sends `startpos` or
# `fen`); F06 (S352, datagen's label at the hundredth halfmove); F07 (S353, a fullmove number
# over 65535 -- no book position has one); F08 (S354, a tab between UCI tokens -- fastchess
# sends spaces). F02 was S349, landed. Filler filed by DEC-369: S355 (the list's client
# string and fetch-first; this script fetches first meanwhile) and S356 (`fastchess.sh`'s
# identity check; the drift stage's sha256 pins stand in). The Open list on the day: S102,
# S267, S126, S127, S343, S344, S347, S345, S346, S348, S352, S350, S351, S354, S353, S355,
# S356.
#
# THE RECORD. `S267_gauntlet_reading.py` over the gauntlet's `$OUT`, with `--head <head>`,
# `--ratings adocs/data/S267_anchor_ratings_2026-10-12.tsv` and `--console`, into
# `adocs/data/S267_gauntlet_reading.txt`; the gauntlet's report through `tools/trim_console.py`
# as `adocs/data/S267_gauntlet_report.txt`, its `anchors.tsv` and `forfeits.txt` beside it;
# `S199_drift.py <OUT> <console> --tsv adocs/data/S267_drift.tsv --verdicts S101,S122
# --conversions none` for the drift row, its console trimmed as `adocs/data/S267_drift.log`;
# the 32+0.32 console trimmed as `adocs/data/S267_ltc.log`; `S267_bins.py`'s two readings as
# `adocs/data/S267_bins.txt`; the pins file as `adocs/data/S267_pins.txt`.
# The run directories, consoles and PGNs go to the owner's archive (DEC-235). No DEC-220 block:
# none of the three is an SPRT.
#
# THE COORDINATOR'S SENTENCE, 2026-12-01, before a game is played (DEC-369). HEAD is pinned in
# `.tuning/coord/S267/pins.env` -- `head`, `bench`, `cand_sha256` -- written after the last
# commit and the clean build of `build/src/chesso`, and that file binds, not this sentence.
# At this preparation's commit the tree carries past `d10092f`: `3c91ba6` (the two audit
# reports of 2026-12-01, DEC-364 to DEC-368, steps S343 to S354, `plan.md`), `012e2f1` (S124's
# part B record), `5a3bfe4` (S349: `rating.sh` identifies its candidate), this preparation,
# and S102's phase 1 if it has landed by then, `No functional change`; none of them moves
# play, and the bench total is 4707943 at each. Kernel 7.2.15-76070215-generic, fastchess
# alpha 1.8.1 20260720-daa3ea2, governor `powersave` read and not set (DEC-195). The Open list
# on the day: S102, S267, S126, S127, S343, S344, S347, S345, S346, S348, S352, S350, S351,
# S354, S353, S355, S356. The rulings are DEC-369's: (1) h = h_t; (2) the day's list, fetched
# before the first game, the 2026-10-12 ratings printed beside; (3) the gate first, G < 232
# stops the order whatever R reads; (4) the 32+0.32 pair is HEAD against `1680439`; (5)
# DEC-362 extended to the 32+0.32 run, the gauntlet and the drift point restart from zero;
# (6) R, with h, the spread and the per-anchor line, enters `specs.md` as a dated reading that
# is not the claim, accepts (6) amended to that; (7) no commit from the gauntlet's launch
# until the last run ends. **The owner has not confirmed a four-hour window: the gauntlet
# starts at night on the coordinator's judgement, and a stop voids it** (it restarts from
# zero).

set -uo pipefail

# THE FIXED PINS, read on 2026-12-01 and checked as they stand. `head`, `bench` and
# `cand_sha256` are the pins file's, read below.
ref="1680439"          # bench 4803214; its sha256 below is the stronger pin
ref_sha256="cb95391b82372ddc44c53bd46762f79434f6608c52363c603709442c940eb3bc"
kernel="7.2.15-76070215-generic"
fastchess_version="fastchess alpha 1.8.1 20260720-daa3ea2"
cores="12"
noob_sha256="2011193b4854e9a8cfdc05312ca2dbaffa6ceae3abbdee20e2ead2a18a603347"
eightmoves_sha256="5835239f88cc2c7511b177c32392a69f3ede21819cf0616f80a7f907cd21d17e"
list_url="https://computerchess.org.uk/ccrl/404/rating_list_all.html"
load_max="3.00"

# The manifest as `adocs/data/S264_anchors.md` holds it (DEC-366 (1)): uci name, binary,
# list name, md5 -- `references.tsv`'s rows, every md5 checked on 2026-12-01.
manifest_pin="Blunder 7.1.0|/home/max/ws/engines/blunder-7.1.0.bin|Blunder 7.1.0|294d3252a337c7b3814d169227de7082
Leorik 2.1|/home/max/ws/engines/Leorik-2.1.bin|Leorik 2.1|8300612936009ae7298aa1e59e6c3c7a
Blunder 8.5.5|/home/max/ws/engines/blunder-8.5.5.bin|Blunder 8.5.5|e354234b0929cf9d8f2b42b149509065
Stash v21.0|/home/max/ws/engines/stash-21.0.bin|Stash 21.0|5117fbc26f9eb0b91480b8328985f435
Leorik 2.4|/home/max/ws/engines/Leorik-2.4.bin|Leorik 2.4|8e53f8903322383a831e1e0a8a8630bc
Weiss 1.1|/home/max/ws/engines/weiss-1.1.bin|Weiss 1.1|a7868b74724741e357ae6c3ea23f3ecf
Stash v30.0|/home/max/ws/engines/stash-30.0.bin|Stash 30.0|36cc28332b5bad10c05589d474c165cb"

stage="${1:-}"
case "$stage" in
  check) mode="check"; run="${2:-}" ;;
  banner) mode="banner"; run="${2:-}" ;;
  gauntlet | drift | ltc) mode="run"; run="$stage" ;;
  *)
    echo "usage: $0 check|banner <gauntlet|drift|ltc> ... | $0 gauntlet|drift|ltc" >&2
    exit 2
    ;;
esac
case "$run" in
  gauntlet | drift | ltc) ;;
  *) echo "usage: $0 $stage <gauntlet|drift|ltc>" >&2; exit 2 ;;
esac

# Every refusal prints the marker the run's watcher waits on, so a refused launch ends its
# watcher at once instead of at the ceiling (WATCHERS, DEC-061).
fail()
{
  local marker
  case "$mode:$run" in
    check:*) marker="S267-CHECK-FAILED" ;;
    banner:*) marker="S267-BANNER-MISMATCH" ;;
    run:gauntlet) marker="RATING-RUN-FAILED" ;;
    *) marker="SPRT-RUN-FAILED" ;;
  esac
  echo "$marker: S267 $run: $*" >&2
  exit 1
}

repo="$(cd -- "$(dirname -- "$0")/../.." && pwd)" || fail "cannot find the tree from $0"
cd "$repo" || fail "cd $repo"
self="$(cd -- "$(dirname -- "$0")" && pwd)/$(basename -- "$0")"

sha256_of() { sha256sum "$1" 2> /dev/null | cut -d' ' -f1; }

# A GUARD: no bracketed coordinator's marker may stand in this file. The marker is assembled in
# two halves so this line does not match itself.
marker='[COORD'"INATOR"
grep -qF -- "$marker" "$self"
case $? in
  0) fail "$self holds an unfilled coordinator's marker ($marker ...]); the pre-registration is unfinished" ;;
  1) ;;
  *) fail "could not read $self to check for the coordinator's marker" ;;
esac

# THE PINS FILE: three keys, each once, nothing else; read as text, never sourced.
pins_file="$repo/.tuning/coord/S267/pins.env"
[[ -f "$pins_file" ]] || fail "no pins file $pins_file; write it after the last commit and the clean build"
head=""
bench=""
cand_sha256=""
while IFS= read -r line || [[ -n "$line" ]]; do
  case "$line" in
    "" | "#"*) continue ;;
  esac
  [[ "$line" =~ ^(head|bench|cand_sha256)=([0-9a-f]+)$ ]] \
    || fail "$pins_file: '$line' is not head=, bench= or cand_sha256= with a bare value"
  key="${BASH_REMATCH[1]}"
  [[ -z "${!key}" ]] || fail "$pins_file sets $key twice"
  printf -v "$key" '%s' "${BASH_REMATCH[2]}"
done < "$pins_file"
[[ "$head" =~ ^[0-9a-f]{7,40}$ ]] || fail "$pins_file: head is '$head', not a sha of 7 to 40 hex"
[[ "$bench" =~ ^[1-9][0-9]*$ ]] || fail "$pins_file: bench is '$bench', not a node count"
[[ "$cand_sha256" =~ ^[0-9a-f]{64}$ ]] || fail "$pins_file: cand_sha256 is '$cand_sha256', not a sha256"
pins_sha256="$(sha256_of "$pins_file")"

# NOTHING FROM THE CALLER'S ENVIRONMENT SETS WHAT IS PLAYED.
for name in TC HASH ROUNDS REF CAND OUT MANIFEST CONCURRENCY FORFEIT_MAX_PCT SRAND AA \
            BARE_FEN RELAY_PYTHON SPRT_BOUNDS SPRT_ROUNDS; do
  [[ -z "${!name+set}" ]] || fail "$name is set in the environment ('${!name}'); this run is booked without it"
done

# THE COMMIT. HEAD is the pinned commit, and the engine's sources are HEAD's.
head_full="$(git rev-parse --verify --quiet "$head^{commit}")" || fail "head $head names no commit"
[[ "$(git rev-parse HEAD)" == "$head_full" ]] \
  || fail "HEAD is $(git rev-parse --short HEAD), not the pinned $head"
# fastchess.sh names a commit by `git rev-parse --short`, and so does the build stamp.
head="$(git rev-parse --short "$head_full")"
git diff --quiet HEAD -- src cmake CMakeLists.txt \
  || fail "src/, cmake/ or CMakeLists.txt differ from HEAD: $(git diff --name-only HEAD -- src cmake CMakeLists.txt | head -3 | tr '\n' ' ')"
untracked="$(git ls-files --others --exclude-standard -- src cmake | head -3)"
[[ -z "$untracked" ]] || fail "untracked files under src/ or cmake/: $untracked"
harness=(rating.sh fastchess.sh references.tsv books/8moves_v3.pgn tools/ccrl_rating.py
         tools/trim_console.py tools/forfeit_report.py)
git diff --quiet HEAD -- "${harness[@]}" \
  || fail "the harness differs from HEAD: $(git diff --name-only HEAD -- "${harness[@]}" | tr '\n' ' ')"

# THE MACHINE AND THE TOOLS.
[[ "$(uname -r)" == "$kernel" ]] || fail "kernel $(uname -r), pinned $kernel: DEC-143's A/A first"
got_fc="$(fastchess --version 2> /dev/null | head -1)"
[[ "$got_fc" == "$fastchess_version" ]] || fail "'$got_fc', pinned '$fastchess_version': DEC-143's A/A first"
[[ "$(nproc)" == "$cores" ]] || fail "$(nproc) cores, pinned $cores"
command -v ordo > /dev/null || fail "ordo not on PATH"
command -v curl > /dev/null || fail "curl not on PATH"
[[ "$(sha256_of books/noob_3moves.epd)" == "$noob_sha256" ]] || fail "books/noob_3moves.epd is not the pinned book"
[[ "$(sha256_of books/8moves_v3.pgn)" == "$eightmoves_sha256" ]] || fail "books/8moves_v3.pgn is not the pinned book"
read -r load_1min _ < /proc/loadavg || fail "cannot read /proc/loadavg"
governor="$(cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor 2> /dev/null || echo unknown)"

if [[ "$mode" == "banner" ]]; then
  out="${3:-}"
  console="${4:-}"
  [[ -d "$out" && -r "$console" ]] || fail "usage: $0 banner $run <out> <console>"
  [[ "$(sha256_of "$out/pins.env")" == "$pins_sha256" ]] \
    || fail "$out/pins.env is not the pins file this stage read ($pins_file, sha256 $pins_sha256)"
  echo "pins        head=$head bench=$bench cand_sha256=$cand_sha256 (pins.env sha256 $pins_sha256)"
  want=()
  case "$run" in
    gauntlet)
      # rating.sh's mktemp, under the same TMPDIR; the newest is this run's.
      snap="$(ls -t "${TMPDIR:-/tmp}"/chesso-rated.* 2> /dev/null | head -1)"
      [[ -n "$snap" ]] || fail "no ${TMPDIR:-/tmp}/chesso-rated.* snapshot: has rating.sh started?"
      [[ "$(sha256_of "$snap")" == "$cand_sha256" ]] || fail "the snapshot $snap is not cand_sha256"
      want=("^mode        rated$"
            "^candidate   Chesso ${head}[0-9a-f]* native$"
            "^pgn name    chesso-${head}[0-9a-f]*$"
            "^opponents   Blunder 7\\.1\\.0 Leorik 2\\.1 Blunder 8\\.5\\.5 Stash v21\\.0 Leorik 2\\.4 Weiss 1\\.1 Stash v30\\.0$"
            "^tc 10\\+0\\.2  hash 128MB  concurrency 12 of 12 cores$"
            "^rounds 334  -> 4676 games$"
            "^book        8moves_v3\\.pgn$"
            "^output      ${out}$")
      grep -qE "^Started game 1 of 4676 \\(" "$out/console.txt" 2> /dev/null \
        || fail "no 'Started game 1 of 4676' in $out/console.txt yet"
      ! grep -qE "^(diff        |uncommitted at launch: [1-9])" "$console" \
        || fail "the banner reports a candidate.diff or tracked edits: not a clean HEAD"
      ;;
    drift | ltc)
      [[ "$(sha256_of ".ref-builds/$head/build/src/chesso")" == "$cand_sha256" ]] \
        || fail ".ref-builds/$head/build/src/chesso is not cand_sha256"
      [[ "$(sha256_of ".ref-builds/$ref/build/src/chesso")" == "$ref_sha256" ]] \
        || fail ".ref-builds/$ref/build/src/chesso is not ref_sha256"
      if [[ "$run" == "drift" ]]; then tcline="tc 8\\+0\\.08  hash 16"; else tcline="tc 32\\+0\\.32  hash 64"; fi
      want=("^candidate  ${head}[0-9a-f]*  [0-9]{4}-[0-9]{2}-[0-9]{2}$"
            "^reference  ${ref}  2026-09-26$"
            "^config     arch native  tune off$"
            "^padding    cand on  ref off \\(unrecorded: before S273\\)$"
            "^${tcline}  concurrency 12 of 12 cores$"
            "^book       noob_3moves\\.epd$"
            "^bounds     none -- fixed 1000 rounds, a calibration or drift reading, NOT a verdict$"
            "^out        ${out}$"
            "^id name    cand-${head}[0-9a-f]*  Chesso ${head}[0-9a-f]* native$"
            "^id name    ref-${ref}  Chesso ${ref} native$"
            "^Started game 1 of 2000 ")
      ! grep -qE "^(A/A CALIBRATION|relay |diff  )" "$console" || fail "an A/A, relay or diff line in $console"
      ;;
  esac
  for re in "${want[@]}"; do
    grep -qE -- "$re" "$console" || fail "no line matching /$re/ in $console"
  done
  ! grep -q "^WARNING: the one-minute load average" "$console" || fail "the harness warned of load in $console"
  echo "S267-BANNER-OK $run $out head $head"
  exit 0
fi

stamp="$(date +%Y%m%d_%H%M%S)"
if [[ "$mode" == "run" ]]; then
  out="$repo/.tuning/s267_${run}_${stamp}"
  [[ ! -e "$out" ]] || fail "$out already exists"
  mkdir -p "$out" || fail "mkdir $out"
else
  out="$repo/.tuning/coord/S267/check_${run}_${stamp}"
  mkdir -p "$out" || fail "mkdir $out"
fi
record="$out/preflight.txt"
note() { echo "$*" | tee -a "$record"; }

note "S267 $run, $mode, $(date '+%Y-%m-%d %H:%M:%S %z')"
note "pins        head=$head bench=$bench cand_sha256=$cand_sha256"
note "pins file   $pins_file, sha256 $pins_sha256"
cp -p "$pins_file" "$out/pins.env" || fail "cp $pins_file $out/pins.env"
note "head        $head ($(git show -s --date=iso --format=%cd HEAD))"
note "machine     kernel $(uname -r), $(nproc) cores, governor $governor (read, not set), load $load_1min"
note "fastchess   $got_fc; $(ordo --version 2> /dev/null | head -1)"

case "$run" in
  gauntlet)
    # The candidate: build/src/chesso, clean, at HEAD, the pinned bytes; and a tracked tree
    # that is HEAD's, without which S349's rating.sh refuses a clean build.
    git diff --quiet HEAD \
      || fail "tracked files differ from HEAD: $(git diff --name-only HEAD | head -3 | tr '\n' ' ')-- rating.sh refuses a clean build then (S349); commit or revert them"
    binary="$repo/build/src/chesso"
    [[ -x "$binary" ]] || fail "no $binary; cmake --build build -j12 at HEAD first"
    newer="$(find src cmake CMakeLists.txt -type f -newer "$binary" 2> /dev/null | head -3)"
    [[ -z "$newer" ]] || fail "sources newer than $binary: $newer"
    id="$({ printf 'uci\nquit\n' | timeout -k 1 5 "$binary" 2> /dev/null | sed -n 's/^id name //p' | head -1; } || true)"
    [[ "$id" =~ ^Chesso\ ([0-9a-f]+)\ native$ ]] || fail "$binary says 'id name $id', not 'Chesso <sha> native'"
    [[ "$head" == "${BASH_REMATCH[1]}"* || "${BASH_REMATCH[1]}" == "$head"* ]] \
      || fail "$binary was built from ${BASH_REMATCH[1]}, not $head"
    got_bench="$("$binary" bench 2> /dev/null | tail -1 | awk '{ print $1 }')"
    [[ "$got_bench" == "$bench" ]] || fail "$binary benches '$got_bench', pinned $bench"
    [[ "$(sha256_of "$binary")" == "$cand_sha256" ]] || fail "$binary is not cand_sha256"
    note "candidate   $binary: id name $id, bench $got_bench, sha256 $cand_sha256"

    # The anchors: references.tsv is the pinned manifest, each binary its md5 and its name.
    got_manifest="$(grep -v '^#' references.tsv | awk -F'\t' 'NF >= 6 { print $1 "|" $2 "|" $3 "|" $6 }')"
    [[ "$got_manifest" == "$manifest_pin" ]] || fail "references.tsv is not the seven pinned rows"
    while IFS='|' read -r uci bin ccrl md5; do
      [[ -x "$bin" ]] || fail "$bin is not executable"
      [[ "$(md5sum "$bin" | cut -d' ' -f1)" == "$md5" ]] || fail "$bin is not md5 $md5"
      got_id="$({ printf 'uci\nquit\n' | timeout -k 1 5 "$bin" 2> /dev/null | sed -n 's/^id name //p' | head -1 | tr -d '\r'; } || true)"
      [[ "$got_id" == "$uci" ]] || fail "$bin says 'id name $got_id', manifest '$uci'"
      note "anchor      $uci  md5 $md5  answers its name"
    done <<< "$manifest_pin"

    # The list, fetched here so tools/ccrl_rating.py reads a cache and sends nothing.
    page="$out/ccrl_list.html"
    [[ "$mode" == "run" ]] || page="$out/ccrl_check.html"
    if ! curl -sSL --fail --max-time 120 -o "$page" "$list_url"; then
      rm -f "$page"
      fail "the list at $list_url did not answer; nothing was played -- retry later"
    fi
    names=()
    while IFS='|' read -r _ _ ccrl _; do names+=("$ccrl"); done <<< "$manifest_pin"
    ratings="$(python3 -I tools/ccrl_rating.py --cache "$page" "${names[@]}")" \
      || { rm -f "$page"; fail "an anchor is not on the list fetched now; nothing was played"; }
    computed="$(grep -o 'Computed on [A-Z][a-z]* [0-9]*, [0-9]*' "$page" | head -1)"
    note "list        $list_url, $(stat -c %s "$page") bytes, md5 $(md5sum "$page" | cut -d' ' -f1), ${computed:-no 'Computed on' line}"
    while IFS= read -r line; do note "            $line"; done <<< "$ratings"

    cmd=(env OUT="$out" "$repo/rating.sh")
    ;;
  drift | ltc)
    # Both sides built here, before the run, by build_ref's own commands, so fastchess.sh
    # finds them cached (its ref_cache_ok: a clean worktree at the commit, built native and
    # tune off) and its load guard, which it reads straight after building, does not see this
    # build's own load; and so both binaries are checked against their pins before a game.
    for side in "$head:$cand_sha256" "$ref:$ref_sha256"; do
      sha="${side%%:*}"
      dir="$repo/.ref-builds/$sha"
      cached="$dir/build/src/chesso"
      if [[ ! -x "$cached" && "$mode" == "run" ]]; then
        note "building    $sha into $dir"
        { git worktree add --detach "$dir" "$sha" \
            && cmake -S "$dir" -B "$dir/build" -G Ninja -DCMAKE_BUILD_TYPE=Release \
                 -DCMAKE_CXX_COMPILER_LAUNCHER=ccache -DCHESSO_ARCH=native -DCHESSO_TUNE=OFF \
            && cmake --build "$dir/build" --target chesso -j"$cores"; } > "$out/build_$sha.log" 2>&1 \
          || fail "building $sha failed; $out/build_$sha.log"
      fi
      if [[ -e "$cached" ]]; then
        [[ "$(sha256_of "$cached")" == "${side#*:}" ]] \
          || fail "$cached is not the pinned bytes; remove that worktree (git worktree remove --force) and rerun"
        [[ -z "$(git -C "$dir" status --porcelain 2> /dev/null)" ]] || fail "$dir is dirty"
        note "built       $cached, the pinned bytes"
      else
        note "to build    $cached (by this stage, before the run)"
      fi
    done
    if [[ "$run" == "drift" ]]; then
      cmd=(env CAND="$head" REF="$ref" ROUNDS=1000 CONCURRENCY="$cores" OUT="$out" "$repo/fastchess.sh")
    else
      cmd=(env CAND="$head" REF="$ref" ROUNDS=1000 TC=32+0.32 HASH=64 CONCURRENCY="$cores" OUT="$out" "$repo/fastchess.sh")
    fi
    ;;
esac

note "cwd         $out (fastchess's config.json lands here)"
note "command     ${cmd[*]}"
if [[ "$mode" == "check" ]]; then
  echo "S267-CHECK-OK $run (nothing played; $out holds what this check wrote)"
  exit 0
fi

# A QUIET MACHINE AT THE FIRST GAME: the one-minute load average at or under load_max, waited
# for up to ten minutes -- a build or the previous run decays in one or two -- and refused
# after that, since then something else is running.
waited=0
until awk -v l="$(cut -d' ' -f1 /proc/loadavg)" -v t="$load_max" 'BEGIN { exit !(l <= t) }'; do
  ((waited < 600)) || fail "the one-minute load average is $(cut -d' ' -f1 /proc/loadavg), over $load_max after ten minutes: another load is on the machine"
  sleep 15
  waited=$((waited + 15))
done
note "load        $(cut -d' ' -f1-3 /proc/loadavg) at launch, after ${waited} s"

cd "$out" || fail "cd $out"
shopt -s execfail
exec "${cmd[@]}"
fail "exec ${cmd[*]}"
