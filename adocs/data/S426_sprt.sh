#!/usr/bin/env bash
#
# S426: THE GAME-PHASE WEIGHTS FROM THE ENGINE'S OWN FITTED VALUES -- `phase_value {0, 2, 2, 3, 6, 0}`
# and GAME_PHASE_MAX 40, derived by adocs/data/S426_phase.py from the tree's own fitted values (S426_phase.txt),
# against the tree that ships `{0, 1, 1, 2, 4, 0}` over 24: one non-regression SPRT at the harness's 8+0.08,
# Hash 16, {-5, 0} nElo, through fastchess.sh's own `--nonreg` form, as S369's adocs/data/S369_sprt.sh ran.
#
#   cd /home/max/ws/chesso-s426 && nohup setsid -w adocs/data/S426_sprt.sh > /home/max/ws/chesso/.tuning/s426_sprt.console 2>&1 & echo $!
#
# Written 2026-12-17 by S426's implementer, before any game. S426 lands in three commits (its step file): A the
# neutral change, B the documents (this script among them), C the weights. REF is `ref` below, A's commit. The
# candidate is C, staged in the worktree /home/max/ws/chesso-s426 on HEAD, B's commit, whose src/ is REF's, and
# played uncommitted, fastchess.sh's dirty-tree mode (S256, DEC-254): the run is named `cand-<HEAD>+<hex>` and
# saves C's diff as `$OUT/candidate.diff`. Two lines were filled in after writing, before any game: `ref`, A's
# commit, and `cand_bench`, part two's `chesso bench` of C's tree (p2_drive.sh's W3, the same in both builds). If
# the reference moves before the match, the diffs are rebased, part two is run again on the new base, and `ref`,
# `ref_bench`, `cand_bench` and the code lines below are the only lines rewritten, each change and its reason in
# S426's step file before any game; the shas below are all written as REF, `ref` below, or HEAD.
#
# HOW THE SCRIPT KNOWS THE CANDIDATE IS C ON B. HEAD holds this script byte for byte, so HEAD is B or a commit
# after it; REF is an ancestor of HEAD and HEAD's src/, cmake/, CMakeLists.txt and fastchess.sh are REF's, so
# HEAD's engine is A's; the staged diff against HEAD names exactly C's eleven files and nothing is unstaged or
# untracked; src/ differs from REF by C's four code lines; S426_phase.py --check passes; and build/ is built from
# this tree and benches cand_bench.
#
# THE PAIR.
#
#   CAND  HEAD plus the staged diff, C: the weights (phase_value {0, 2, 2, 3, 6, 0}, GAME_PHASE_MAX 40), with the
#         tests, goldens and tools they move (S426's step file). Checked below: REF is an ancestor of HEAD and
#         HEAD's src/, cmake/, CMakeLists.txt and fastchess.sh are REF's; outside whole-line comments src/ differs
#         from REF by exactly the four code lines written here, in two files; every endgame_scale cell reads 128;
#         the tree's phase is the derivation's (S426_phase.py --check); build/ is built from this tree and benches
#         cand_bench.
#   REF   `ref` below, A: S426's neutral change (one definition of the phase, men_in_phase_units() reading
#         phase_value, the mop-up gate and the endgame cells' column in a minor's units; INV-6, bench 4299093),
#         `{0, 1, 1, 2, 4, 0}` over 24.
#
# WHAT THE VERDICT PRICES. The phase weights alone, both trees at the same fitted tables: what changes is how much
# of each tapered pair's middlegame half every man carries. On S426_phase.txt's 20055 positions the tapered part
# the script reads moves by a mean 2.1 cp, p99 14.9, max 36.4; nothing is refitted to the new phase (S426's
# design, section 5). The neutral change is in both engines: it moves no score, and INV-6 proves it in part two.
# OFFLINE, BEFORE ANY REFIT, THE NEW WEIGHTS FIT THE PROJECT'S DATA SLIGHTLY WORSE: the tuner at zero epochs on
# S126's fixed set (part two, N5 and W4) reads the validation error 0.075122 at A and 0.075150 at C, train 0.079861
# and 0.079883. This decides nothing; the games do. It is written here so that the reader of an H0 finds it.
#
# WHY NON-REGRESSION. No argument signs the effect: the tables give up whatever they adapted to the old phase and
# nothing is fitted to the new one, so the change cannot be expected to gain, and only games can size a loss.
# The question is DEC-413's: does the derived, stated-origin vector cost play against the unstated one.
#
# WHY THESE BOUNDS AND THIS CONTROL. 8+0.08: DEC-286 keeps the harness's control for an evaluation change.
# `{-5, 0}` nElo at alpha = beta = 0.05: fastchess.sh's `--nonreg`, "a change that is not expected to gain and
# must not cost". It is the mode's pair and cap, and SPRT_BOUNDS and SPRT_ROUNDS are refused beside it.
#
# WHAT THE PAIR COSTS (DEC-143), the nElo formula's arithmetic (adocs/testing_strategy.md section 1.1: D = 1046535
# with the truth at the interval's midpoint and about 639770 on a bound, over the bounds' width squared, 25):
# **41861 games** at the midpoint, the worst case, 19.84 h at the 2110 games an hour .moltke.local.md budgets 8+0.08
# on noob_3moves.epd from (DEC-190); **25591 games** on a bound, at 0 nElo as at -5, 12.13 h. Farther outside the
# interval it is shorter.
#
# THE CAP. `--nonreg`'s own: **20000 rounds, 40000 games**, 18.96 h at 2110 an hour, short of the midpoint's
# expectation, so a truth near -2.5 nElo can end without a verdict. Four hours or more, so the run starts by
# DEC-155's night rule. Watcher ceiling 144000 s (40 h), about twice the cap, wall-clock only while the machine is
# awake. plan.md budgets S426 at 0 / 12.1 / 19.0 h.
#
# WHEN. At night, and not before the owner has answered on S457 (DEC-444 (4)). If S457 is played first and lands,
# A is rebased onto it and becomes the new REF, S426_phase.py is re-run on S457's tables, part two is run again, and
# a different vector is a new pre-registration; the same vector rewrites only `ref`, the benches and the code lines.
#
# REGIME. 8+0.08, Hash 16, one thread a side, books/noob_3moves.epd (DEC-189, sha256 2011193b...), concurrency 12
# (DEC-050), fastchess.sh's adjudication unchanged, the governor recorded and not set (DEC-195).
#
# NO A/A IS OWED (DEC-143). The last fixed-rounds A/A is 2026-11-12's (adocs/data/S124_aa_20261112.txt): kernel
# 7.2.15-76070215-generic, fastchess alpha 1.8.1 20260720-daa3ea2, noob_3moves.epd sha256 2011193b..., fastchess.sh
# as at 7214ce5. Read 2026-12-17: the same kernel (uname -r), fastchess.sh unchanged from 7214ce5 to e3d8f988 (it
# last changed at ba1cad68, 2026-11-02), the book's sha256 the same. Checked again below at launch, the fastchess
# build with them; any of them moved, the script refuses and the A/A comes first.
#
# THE ABORT RULE, in S267's form as S124's part B, S126 and S369 ran it: void, and nothing read, on (1) a crash,
# disconnect, stall or illegal move -- the harness voids itself (SPRT-RUN-INVALID, S212); (2) time forfeits over
# 1.0 % of either engine's own games, tools/forfeit_report.py --max-pct 1.0 over the run's PGN (S101's, DEC-202
# (4)); (3) a banner that is not the pin below -- stop at once, relaunch when the cause is fixed; (4) another load
# seen while the run plays -- a build, a suite, a fit, a second match or any CPU-bound process of another session
# -- DEC-363's ten-minute bins of each side's nodes per second read before the verdict is written (a dip
# asymmetric or holding a forfeit voids it, a symmetric one is recorded); (5) mains power lost (POWER), a hang, a
# reboot the owner did not command; (6) the watcher's 40 h ceiling with neither bound; (7) the owner's stop,
# resumed from fastchess's saved state under DEC-362, its five clauses read at the verdict. Nothing else stops
# the run, and none is stopped on its figures.
#
# THE BANNER, READ BEFORE THE FIRST GAME FINISHES: fastchess.sh's lines with this run's dates and out directory --
#
#   candidate  <HEAD>  <HEAD's date>  + uncommitted changes
#   diff       /home/max/ws/chesso/.tuning/sprt_s426_<stamp>/candidate.diff  blob <12 hex>
#   reference  <REF>  <REF's date>
#   config     arch native  tune off
#   tc 8+0.08  hash 16  concurrency 12 of 12 cores
#   book       noob_3moves.epd
#   bounds     elo0=-5 elo1=0 alpha=0.05 beta=0.05
#   out        /home/max/ws/chesso/.tuning/sprt_s426_<stamp>
#
# with fastchess's engine names `cand-<HEAD>+<the same 12 hex>` and `ref-<REF>`, the candidate's `id name`
# carrying `-dirty`, no `A/A CALIBRATION` line, and its first `Started game 1 of N` line reading N = 40000.
#
# OPEN FINDINGS THIS RUN IS TAKEN WHILE OPEN (BUGS as scoped by DEC-171), from plan.md's Open list at REF, the
# fillers: S371, S377 (`2026-12-03_claim-F03`), S356, S355, S451, S453, S372 (the harness batch), S409 (the
# portable arch's test path), S378 (the SPSA driver's engines), S361 (`2026-12-01_tools_methods-F01`, `-F02`),
# S363 (`-F04`), S365 (`-F09`, the tuner's numbers), S366 (`-F12`), S399 (the tuner's game split), S394, S452,
# S410 (the tuner fixture's goldens and scripts), S395 (datagen and the audit tools' numbers), S456, S463, S458,
# S430 (tests and their sandboxes), S424, S425 (the archive), S427 (the rampart fixtures), S455 (DEV_MANUAL's
# counts), S462 (`error_profile.py --from-raw` banding a file written under another total). None changes what
# the engine plays.
#
# PRE-REGISTERED INTERPRETATION, written before a game is played (DEC-063), the three outcomes as S426's step file
# and its design word them.
#
#   H1 accepted  -> **{0, 2, 2, 3, 6, 0} over 40 lands with its origin recorded**: its cost is shown under 5 nElo
#                   at 8+0.08, H1's 0 preferred to H0's -5 at alpha = beta = 0.05; the goldens a build derives are
#                   derived on the played tree (S426_goldens.txt section 2), the TESTS gate green, then the landing;
#                   the fit of the weights carried to phase three by name (accept (5)). A zero is recorded as zero.
#
#   H0           -> **nothing lands but the record**, the candidate's diff kept (DEC-254); the question returns to
#                   the owner with the reading (accept (4)). The neutral change may still land on its own, its
#                   INV-6 proof being independent of this run. Holding 24 is the obvious fallback, and it is his.
#
#   No verdict   -> the 40000-game cap, or the 40 h abort, with neither bound: **nothing lands until the owner
#                   rules**, with the reading beside it.
#
# The stopping run's Elo is biased (DEC-063) and is not the effect size. A second attempt, at another control or
# with another vector, is a new pre-registration, never this run's continuation; choosing between vectors by games
# is a fit, phase three's (DEC-413).
#
# THE COMMIT THAT CLOSES THE VERDICT -- the landing on H1, the record on H0 or no verdict, green -- carries DEC-220's
# block, `SPRT | cand <HEAD>+<hex> vs ref <REF>, 8+0.08, Hash=16, noob_3moves.epd, {-5, 0} nElo` and the Elo,
# LLR, Games, Wall and Log lines, the log trimmed into adocs/data/S426_sprt.log by tools/trim_console.py and the
# run's candidate.diff committed beside it as adocs/data/S426_candidate.diff (DEC-254).
#
# AGENTS.md WATCHERS and DEC-061: fastchess.sh prints SPRT-RUN-DONE or SPRT-RUN-FAILED on every exit path, and this
# script execs it and adds nothing after; every refusal here prints SPRT-RUN-FAILED. The watcher's four exits:
# either marker, the PID gone, 144000 s. DRY=1 runs every check and prints DRY-RUN-WOULD-EXEC with the command in
# place of the exec.

set -uo pipefail

fail()
{
  echo "SPRT-RUN-FAILED: $*" >&2
  exit 1
}

# THE BOOKED SETTINGS, AND NOTHING ELSE FROM THE CALLER'S ENVIRONMENT.
ref="eb042c43"
ref_bench="4299093"
worktree="/home/max/ws/chesso-s426"
tc="8+0.08"
hash="16"
concurrency="12"
cand_bench="5076422"
book_sha="2011193b4854e9a8cfdc05312ca2dbaffa6ceae3abbdee20e2ead2a18a603347"
aa_fastchess="fastchess alpha 1.8.1 20260720-daa3ea2"
aa_kernel="7.2.15-76070215-generic"
aa_harness="7214ce5"  # fastchess.sh as the 2026-11-12 A/A played it

[[ "$ref" =~ ^[0-9a-f]{7,40}$ ]] || fail "ref is '$ref': fill in A's commit, the neutral change, first"
[[ "$cand_bench" =~ ^[0-9]+$ ]] || fail "cand_bench is '$cand_bench': fill it in from part two's bench of the staged tree first"
[[ "$cand_bench" != "$ref_bench" ]] || fail "cand_bench equals REF's $ref_bench: the weights do not reach the search"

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

git merge-base --is-ancestor "$ref" HEAD ||
  fail "REF $ref is not an ancestor of $worktree's HEAD $(git rev-parse --short HEAD)"
git diff --quiet "$ref" HEAD -- src cmake CMakeLists.txt fastchess.sh ||
  fail "HEAD $(git rev-parse --short HEAD) changes src/, cmake/, CMakeLists.txt or fastchess.sh from REF $ref"
git diff --quiet HEAD -- adocs/data/S426_sprt.sh ||
  fail "HEAD $(git rev-parse --short HEAD) does not hold this script as it stands: commit B, the pre-registration, first"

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
staged="$(git diff --cached --name-only HEAD | tr '\n' ' ')"
want_files="DEV_MANUAL.md adocs/data/S192_anchors.py adocs/data/S385_provenance.py src/eval_tables.hpp src/evaluation.hpp tests/CMakeLists.txt tests/test_eval_model.cpp tests/test_evaluation.cpp tests/test_search.cpp tests/test_walked_counts.hpp tools/error_profile.py "
[[ "$staged" == "$want_files" ]] || fail "the staged files are not C's eleven: $staged"
git diff --quiet "$ref" -- cmake CMakeLists.txt fastchess.sh ||
  fail "cmake/, CMakeLists.txt or fastchess.sh differs between the tree and REF"

# THE CHANGE: two files under src/, and outside whole-line comments exactly S426's four code lines, sorted.
changed="$(git diff --cached --name-only "$ref" -- src | tr '\n' ' ')"
[[ "$changed" == "src/eval_tables.hpp src/evaluation.hpp " ]] ||
  fail "src/ changes other than eval_tables.hpp and evaluation.hpp: $changed"
lines="$(git diff --cached -U0 "$ref" -- src | grep -E '^[-+]' | grep -vE '^(\+\+\+|---) ' |
         grep -vE '^[-+][[:space:]]*(//.*)?$' | LC_ALL=C sort)"
want="$(LC_ALL=C sort <<'WANT'
-#define GAME_PHASE_MAX 24
+#define GAME_PHASE_MAX 40
-static constexpr int phase_value[6] = {0, 1, 1, 2, 4, 0};
+static constexpr int phase_value[6] = {0, 2, 2, 3, 6, 0};
WANT
)"
[[ "$(wc -l <<< "$want")" -eq 4 ]] || fail "the booked code lines are not 4"
[[ "$lines" == "$want" ]] ||
  fail "src/'s code lines differ from REF by more or other than S426's: $(diff <(echo "$want") <(echo "$lines") | head -c 400)"
scale="$(awk '/^constexpr int endgame_scale\[/{on=1} on{print} on && /};/{exit}' src/evaluation.cpp |
         grep -oE '[0-9]+' | tr '\n' ' ')"
[[ "$(tr ' ' '\n' <<< "$scale" | grep -cx 128)" -eq 13 && "$(wc -w <<< "$scale")" -eq 13 ]] ||
  fail "endgame_scale is not thirteen cells at F: $scale"
python3 -I -B adocs/data/S426_phase.py --check > /dev/null ||
  fail "adocs/data/S426_phase.py --check: the tree's phase is not the derivation's"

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

out="/home/max/ws/chesso/.tuning/sprt_s426_$(date +%Y%m%d_%H%M%S)"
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
