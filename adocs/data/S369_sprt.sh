#!/usr/bin/env bash
#
# S369: MOP-UP SHIPS -- S124's mop-up at the weights its P1 fitted by SPSA on conversion
# (`mopup_mg {96, 149, 0}`, `mopup_eg {15, 13, 6}`, adocs/data/S124_p1_final.txt, the values of
# adocs/data/S124_partA_candidate.diff), every endgame_scale cell at F, against the tree that
# ships mop-up at zero: one non-regression SPRT at the harness's 8+0.08, Hash 16, {-5, 0} nElo,
# through fastchess.sh's own `--nonreg` form (DEC-381).
#
#   cd /home/max/ws/chesso-s369 && nohup setsid -w adocs/data/S369_sprt.sh > /home/max/ws/chesso/.tuning/s369_sprt.console 2>&1 & echo $!
#
# Written 2026-12-01 by S369's implementer, before any game. The candidate is the staged tree
# of the worktree /home/max/ws/chesso-s369, played uncommitted against its HEAD, REF 97d86ff,
# fastchess.sh's dirty-tree mode (S256, DEC-254): the run is named `cand-97d86ff+<hex>` and
# saves its diff as `$OUT/candidate.diff`, which holds this script. Nothing here was run but
# its DRY=1 form.
#
# THE PAIR.
#
#   CAND  97d86ff plus the staged diff: in src/ the two mop-up arrays of src/evaluation.cpp and
#         the comment over them, nothing else; the tests, goldens and scripts the change moves
#         (S369's step file). Checked below: outside whole-line comments src/ differs from REF
#         by exactly those two lines, each reading as S124_p1_final.txt writes it; every
#         endgame_scale cell reads 128; build/ is built from this tree and benches 4586026.
#   REF   97d86ff, the worktree's HEAD, mop-up at zero, bench 4707943.
#
# WHAT THE VERDICT PRICES. Mop-up alone, at P1's weights, against the engine without it. Its
# cost is +0.970 % instructions on `bench` (S124's adocs/data/S124_cost_masks.sh, the same tree
# both sides); S369's own reading, twelve interleaved `bench` pairs on the two trees, read the
# candidate's nodes per second 2.18 % below REF's (paired sd 0.41 %), one reading of two
# different trees (4586026 against 4707943 nodes), so not a per-node cost.
#
# WHAT IT CANNOT SEE, AND WHY IT IS RUN ANYWAY. fastchess.sh resigns a game for both sides at
# 400 cp held three moves (`-resign movecount=3 score=400 twosided=true`, S212). A bare king
# against a rook reads |E1| about 620, so most of the endings mop-up exists for are
# adjudicated before mop-up plays a move in them: **this run can show a loss and cannot show
# the gain.** The gain is P1's (S124: 759 -> 862 of 984 tablebase-won starts at 100000 nodes a
# move, no adjudication), and S369's reading of the same instrument at this tree reproduces it
# game for game: 759 -> 862 of 984 fresh starts, KBBvK 102 -> 126 of 126
# (adocs/data/S369_conversion.txt). The question here is DEC-381 (2)'s: does shipping it cost
# play where the harness does adjudicate. Hence the non-regression pair, not a gainer's.
# DEC-365 is reopened and decided by this run (DEC-381 (2)).
#
# WHY THESE BOUNDS AND THIS CONTROL. 8+0.08: DEC-286 keeps the harness's control for an
# evaluation change. `{-5, 0}` nElo at alpha = beta = 0.05: fastchess.sh's `--nonreg`, "a
# change that is not expected to gain and must not cost". It is the mode's pair and cap, and
# SPRT_BOUNDS and SPRT_ROUNDS are refused beside it.
#
# WHAT THE PAIR COSTS (DEC-143), the nElo formula's arithmetic (adocs/testing_strategy.md
# section 1.1: D = 1046535 with the truth at the interval's midpoint and about 639770 on a
# bound, over the bounds' width squared, 25; plan.md's table): **41861 games** at the midpoint,
# 19.84 h at the 2110 games an hour .moltke.local.md budgets 8+0.08 on noob_3moves.epd from
# (DEC-190); **25591 games** on a bound, 12.13 h. Farther outside the interval it is shorter.
#
# THE CAP. `--nonreg`'s own: **20000 rounds, 40000 games**, 18.96 h at 2110 an hour, short of
# the midpoint's expectation, so a truth near -2.5 nElo can end without a verdict. Four hours
# or more, so the run starts by DEC-155's night rule. Watcher ceiling 144000 s (40 h), about
# twice the cap, wall-clock only while the machine is awake.
#
# REGIME. 8+0.08, Hash 16, one thread a side, books/noob_3moves.epd (DEC-189, sha256
# 2011193b...), concurrency 12 (DEC-050), fastchess.sh's adjudication unchanged, the governor
# recorded and not set (DEC-195).
#
# NO A/A IS OWED (DEC-143). The last fixed-rounds A/A is 2026-11-12's
# (adocs/data/S124_aa_20261112.txt): kernel 7.2.15-76070215-generic, fastchess alpha 1.8.1
# 20260720-daa3ea2, noob_3moves.epd sha256 2011193b..., fastchess.sh as at 7214ce5. Read
# 2026-12-01: the same kernel, the same fastchess build, the same book, fastchess.sh unchanged
# from 7214ce5 to 97d86ff, the same machine. Checked again below at launch; any of them moved,
# the script refuses and the A/A comes first.
#
# THE ABORT RULE, in S267's form as S124's part B and S126 ran it: void, and nothing read, on
# (1) a crash, disconnect, stall or illegal move -- the harness voids itself (SPRT-RUN-INVALID,
# S212); (2) time forfeits over 1.0 % of either engine's own games, tools/forfeit_report.py
# --max-pct 1.0 over the run's PGN (S101's, DEC-202 (4)); (3) a banner that is not the pin
# below -- stop at once, relaunch when the cause is fixed; (4) another load seen while the run
# plays -- a build, a suite, a fit, a second match or any CPU-bound process of another session
# -- DEC-363's ten-minute bins of each side's nodes per second read before the verdict is
# written (a dip asymmetric or holding a forfeit voids it, a symmetric one is recorded); (5)
# mains power lost (POWER), a hang, a reboot the owner did not command; (6) the watcher's 40 h
# ceiling with neither bound; (7) the owner's stop, resumed from fastchess's saved state under
# DEC-362, its five clauses read at the verdict. Nothing else stops the run, and none is
# stopped on its figures.
#
# THE BANNER, READ BEFORE THE FIRST GAME FINISHES: fastchess.sh's lines with this run's dates
# and out directory --
#
#   candidate  97d86ff  2026-12-01  + uncommitted changes
#   diff       /home/max/ws/chesso/.tuning/sprt_s369_<stamp>/candidate.diff  blob <12 hex>
#   reference  97d86ff  2026-12-01
#   config     arch native  tune off
#   tc 8+0.08  hash 16  concurrency 12 of 12 cores
#   book       noob_3moves.epd
#   bounds     elo0=-5 elo1=0 alpha=0.05 beta=0.05
#   out        /home/max/ws/chesso/.tuning/sprt_s369_<stamp>
#
# with fastchess's engine names `cand-97d86ff+<the same 12 hex>` and `ref-97d86ff`, the
# candidate's `id name` carrying `-dirty`, no `A/A CALIBRATION` line, and its first `Started
# game 1 of N` line reading N = 40000.
#
# OPEN FINDINGS THIS RUN IS TAKEN WHILE OPEN (BUGS as scoped by DEC-171), from plan.md's Open
# list at 97d86ff, none in the evaluation or the search: S348 (`2026-12-01_adversarial-F01`,
# `-F03`, the SAN parser), S350 (`-F04`, gate.sh's ref), S351 (`-F05`, a `position` with an
# unknown base), S353 (`-F07`, a FEN's fullmove number), S354 (`-F08`, tabs on the UCI
# line), S355 (the rating tool's fetch), S356 (fastchess.sh's identity stamp), S357 (datagen
# at its ply cap), S359 (the gate after a verdict), S364 (`2026-12-01_tools_methods-F05`,
# `-F06`, the SPSA driver), S365 (`-F09`, the tuner's numbers), S366 (`-F12`, the release
# script).
#
# PRE-REGISTERED INTERPRETATION, written before a game is played (DEC-063), the three outcomes
# as DEC-381 (2) words them.
#
#   H1 accepted  -> **mop-up ships, kept for its conversions with the zero in adjudicated play
#                   stated** (the MEASUREMENT rule's own clause: "a verdict of zero is recorded
#                   as zero, and the feature may still be kept with the reason stated"). At
#                   8+0.08 its cost is shown under 5 nElo, H1's 0 preferred to H0's -5 at alpha =
#                   beta = 0.05; S124's part A zero at {0, 5} stands beside it. The tree lands as
#                   played. The refit's labels then follow DEC-381 (4) for a shipped mop-up.
#
#   H0           -> **it stays at zero and the labels are handled by a filter alone**
#                   (DEC-381 (4)): nothing lands but the record, the candidate's diff kept
#                   (DEC-254), and the conversions stay findings.
#
#   No verdict   -> the 40000-game cap, or the 40 h abort, with neither bound: **the coordinator
#                   rules, with part A's games beside it** (adocs/data/S124_partA_sprt.log, Elo
#                   -0.27 +/- 2.95 over 24760 games at {0, 5}, and their LLR at this pair, below).
#                   Nothing lands before that ruling.
#
# The stopping run's Elo is biased (DEC-063) and is not the effect size. A second attempt, at
# another control or with resignation off, is a new pre-registration (and resignation off is
# a harness change, owing an A/A first), never this run's continuation.
#
# READ BESIDE, DECIDING NOTHING. S124's part A games re-read under this pair: their final
# pentanomial [696, 3000, 5004, 2987, 693] (24760 games, 7214ce5 + 361ef1a30802 against
# 7214ce5, the same engines as this pair by bench, 4586026 and 4707943) gives LLR +2.16 at
# {-5, 0} by fastchess's normalized model as adocs/data/S124_partA_segments.py ports it
# (fastchess_llr), inside (-2.94, 2.94); that run stopped on {0, 5}'s lower bound, so this is
# a reading of a stopped sample and no verdict.
#
# THE COMMIT THAT CLOSES THE VERDICT -- the landing on H1, the record on H0 or no verdict,
# green -- carries DEC-220's block, `SPRT | cand 97d86ff+<hex> vs ref 97d86ff, 8+0.08, Hash=16,
# noob_3moves.epd, {-5, 0} nElo` and the Elo, LLR, Games, Wall and Log lines, the log trimmed
# into adocs/data/S369_sprt.log by tools/trim_console.py and the run's candidate.diff committed
# beside it as adocs/data/S369_candidate.diff (DEC-254).
#
# AGENTS.md WATCHERS and DEC-061: fastchess.sh prints SPRT-RUN-DONE or SPRT-RUN-FAILED on every
# exit path, and this script execs it and adds nothing after; every refusal here prints
# SPRT-RUN-FAILED. The watcher's four exits: either marker, the PID gone, 144000 s. DRY=1 runs
# every check and prints DRY-RUN-WOULD-EXEC with the command in place of the exec.

set -uo pipefail

fail()
{
  echo "SPRT-RUN-FAILED: $*" >&2
  exit 1
}

# THE BOOKED SETTINGS, AND NOTHING ELSE FROM THE CALLER'S ENVIRONMENT.
ref="97d86ff"
worktree="/home/max/ws/chesso-s369"
tc="8+0.08"
hash="16"
concurrency="12"
cand_bench="4586026"
book_sha="2011193b4854e9a8cfdc05312ca2dbaffa6ceae3abbdee20e2ead2a18a603347"
aa_fastchess="fastchess alpha 1.8.1 20260720-daa3ea2"
aa_kernel="7.2.15-76070215-generic"
aa_harness="7214ce5"  # fastchess.sh as the 2026-11-12 A/A played it

for pair in "REF=$ref" "TC=$tc" "HASH=$hash" "CONCURRENCY=$concurrency"; do
  name="${pair%%=*}"
  want="${pair#*=}"
  if [[ -n "${!name+set}" && "${!name}" != "$want" ]]; then
    fail "$name is '${!name}' in the environment, and this run is booked at $name=$want; unset it"
  fi
done
for name in CAND ROUNDS SPRT_BOUNDS SPRT_ROUNDS BARE_FEN SRAND AA; do
  if [[ -n "${!name+set}" ]]; then
    fail "$name is set in the environment ('${!name}'), and this run is booked without it; unset it"
  fi
done

cd "$worktree" || fail "cd $worktree"

[[ "$(git rev-parse HEAD)" == "$(git rev-parse "$ref")" ]] ||
  fail "$worktree's HEAD is $(git rev-parse --short HEAD), not REF $ref"

# THE HARNESS IS THE ONE THE LAST A/A CALIBRATED (DEC-143).
[[ "$(fastchess --version 2> /dev/null | head -n 1)" == "$aa_fastchess" ]] ||
  fail "fastchess is '$(fastchess --version 2> /dev/null | head -n 1)', not the A/A's '$aa_fastchess': an A/A is owed first"
[[ "$(uname -r)" == "$aa_kernel" ]] ||
  fail "the kernel is $(uname -r), not the A/A's $aa_kernel: an A/A is owed first"
git diff --quiet "$aa_harness" "$ref" -- fastchess.sh ||
  fail "fastchess.sh at REF differs from $aa_harness's, the A/A's: an A/A is owed first"
[[ -s books/noob_3moves.epd && "$(sha256sum books/noob_3moves.epd | cut -d' ' -f1)" == "$book_sha" ]] ||
  fail "books/noob_3moves.epd is missing or not the A/A's book, sha256 $book_sha; copy the main checkout's"

# THE TREE IS EXACTLY WHAT IS PLAYED: everything staged, nothing unstaged, nothing untracked.
[[ -n "$(git status --porcelain)" ]] || fail "$worktree is clean: there is no candidate change to play"
git diff --quiet || fail "unstaged changes: $(git diff --name-only | head -5 | tr '\n' ' ')"
untracked="$(git ls-files --others --exclude-standard | head -5)"
[[ -z "$untracked" ]] || fail "untracked files: $untracked"
git diff --quiet "$ref" -- cmake CMakeLists.txt fastchess.sh ||
  fail "cmake/, CMakeLists.txt or fastchess.sh differs between the tree and REF"

# THE PASTE: src/evaluation.cpp alone under src/, and outside whole-line comments exactly the
# two mop-up arrays, REF's zeros out and P1's fitted values in, as S124_p1_final.txt writes them.
changed="$(git diff --cached --name-only "$ref" -- src)"
[[ "$changed" == "src/evaluation.cpp" ]] || fail "src/ changes other than src/evaluation.cpp alone: $(tr '\n' ' ' <<< "$changed")"
lines="$(git diff --cached -U0 "$ref" -- src/evaluation.cpp | grep -E '^[-+]' | grep -vE '^(\+\+\+|---) ' |
         grep -vE '^[-+][[:space:]]*(//.*)?$' | sort)"
want="$( (grep -E '^constexpr int mopup_(mg|eg)\[' adocs/data/S124_p1_final.txt | sed 's/^/+/'
          printf '%s\n' '-constexpr int mopup_mg[MOPUP_FEATURE_COUNT] = {0, 0, 0};' \
                        '-constexpr int mopup_eg[MOPUP_FEATURE_COUNT] = {0, 0, 0};') | sort)"
[[ "$(wc -l <<< "$want")" -eq 4 ]] || fail "adocs/data/S124_p1_final.txt does not hold P1's two lines"
[[ "$lines" == "$want" ]] ||
  fail "src/evaluation.cpp's code lines differ from REF by more or other than P1's two mop-up arrays: $(head -c 300 <<< "$lines")"
scale="$(awk '/^constexpr int endgame_scale\[/{on=1} on{print} on && /};/{exit}' src/evaluation.cpp |
         grep -oE '[0-9]+' | grep -vxE 'ENDGAME_CELL_COUNT' | tr '\n' ' ')"
[[ "$(tr ' ' '\n' <<< "$scale" | grep -cx 128)" -eq 13 && "$(wc -w <<< "$scale")" -eq 13 ]] ||
  fail "endgame_scale is not thirteen cells at F: $scale"

# BUILD/ WAS BUILT FROM THIS TREE, AND IS THE CANDIDATE.
binary="$worktree/build/src/chesso"
cmake --build "$worktree/build" -j "$concurrency" --target chesso > /dev/null ||
  fail "cmake --build $worktree/build --target chesso failed"
[[ -x "$binary" ]] || fail "no engine at $binary after the build"
newer="$(find "$worktree/src" "$worktree/cmake" "$worktree/CMakeLists.txt" -newer "$binary" -type f 2> /dev/null | head -5)"
[[ -z "$newer" ]] || fail "sources newer than $binary: $newer"
got="$("$binary" bench 2> /dev/null | awk '/ nodes .* nps/ {print $1}' | tail -n 1)"
[[ "$got" == "$cand_bench" ]] || fail "$binary benches '$got', not the candidate's $cand_bench"

[[ -x ./fastchess.sh ]] || fail "no executable ./fastchess.sh"

out="/home/max/ws/chesso/.tuning/sprt_s369_$(date +%Y%m%d_%H%M%S)"
run=(env -u CAND -u ROUNDS -u SPRT_BOUNDS -u SPRT_ROUNDS -u BARE_FEN -u SRAND -u AA -u RELAY_PYTHON
     REF="$ref" TC="$tc" HASH="$hash" CONCURRENCY="$concurrency" OUT="$out" ./fastchess.sh --nonreg)

if [[ "${DRY:-0}" == 1 ]]; then
  echo "DRY-RUN-WOULD-EXEC ${run[*]}"
  exit 0
fi

shopt -s execfail
exec "${run[@]}"
echo "SPRT-RUN-FAILED: exec ./fastchess.sh" >&2
exit 127
