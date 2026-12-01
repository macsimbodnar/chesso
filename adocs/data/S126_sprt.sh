#!/usr/bin/env bash
#
# S126: THE REFIT -- every shipped constant of the hand-crafted evaluation, 1131 columns,
# refitted by the project's tuner on S122's law-correct corpus less DEC-373's 406 games
# (adocs/data/S126_refit.sh's fit), pasted into the working tree, against the HEAD it was
# fitted from: one SPRT at the harness's 8+0.08, Hash 16, {0, 5} nElo (DEC-371 (10), DEC-259
# (b)), no bisection on H0, and on H0 or no verdict the fixed 1000-pair estimate at 32+0.32,
# Hash 64 before the step closes (DEC-368, DEC-371 (10)).
#
#   cd <WORKTREE> && nohup setsid -w adocs/data/S126_sprt.sh > /home/max/ws/chesso/.tuning/s126_sprt.console 2>&1 & echo $!
#   cd <WORKTREE> && nohup setsid -w adocs/data/S126_sprt.sh estimate > /home/max/ws/chesso/.tuning/s126_estimate.console 2>&1 & echo $!
#
# Written 2026-12-01 in S126's phase 2, before the fit has run, in adocs/data/S122_sprt.sh's
# working-tree form (DEC-334, DEC-254): the candidate is the staged paste in a worktree
# whose HEAD is REF, played uncommitted, fastchess.sh's dirty-tree mode (S256); the run is
# named `cand-<REF>+<hex>` and saves its diff as `$OUT/candidate.diff`. Nothing here was run.
# The coordinator pins REF, WORKTREE and the candidate and fills the bracketed lines below;
# until then the script refuses to start (the self-check at the bottom).
#
# THE PAIR.
#
#   CAND  the working tree of WORKTREE, uncommitted: REF plus the staged paste of the fit
#         S126_refit.sh's `fit` stage named in its candidate.txt -- every array and define
#         that fit emits, in src/eval_tables.hpp and src/evaluation.cpp, as it emits them;
#         LAZY_EVAL_MARGIN's row in src/search_params.hpp at the fit's margin if the
#         margin's fixed point moved it (DEC-371 (6)), and CorrHistMax's row if PAWN moved
#         its declared range (DEC-307 (2)); the goldens the paste moved, each re-derived by
#         its own script (DEC-142; the step file's section 5 table); the rulings. Checked
#         below: every value the candidate header emits reads in the tree as emitted, and
#         every group DEC-371 (2) and DEC-376 (1) freeze reads REF's (S126_refit.py
#         paste-check), src/eval_tables.hpp and src/evaluation.cpp are REF's with the candidate
#         applied and nothing beside it (S126_refit.py src-check, phase 4), src/search_params.hpp
#         changes as S126_refit.py params-check admits, and the tree's LazyEvalMargin is the
#         margin the candidate was fitted at.
#   REF   WORKTREE's HEAD, the engine the fit started from: its src/ and build files are
#         those of the commit the fit's frozen tuner was built at (checked, below).
#
# WHAT THE VERDICT PRICES. The refit's constants and, if the fixed point moved it, the
# margin: one change, the shipped evaluation refitted (DEC-371's Why). No term is added or
# removed, so the evaluation's cost is the parent's; a moved margin moves how often the lazy
# shortcut fires, which the verdict carries.
#
# WHY THESE BOUNDS AND THIS CONTROL. 8+0.08: DEC-286 keeps the harness's control for an
# evaluation change. `{0, 5}` nElo at alpha = beta = 0.05: DEC-259 (b), DEC-371 (10).
#
# WHAT THE PAIR COSTS (DEC-143), the nElo formula's arithmetic (adocs/testing_strategy.md
# section 1.1: D = 1046535 with the truth at the interval's midpoint and about 639770 on a
# bound, over the bounds' width squared, 25): **41861 games** at the midpoint, 19.84 h at the
# 2110 games an hour .moltke.local.md budgets 8+0.08 on noob_3moves.epd from (DEC-190);
# **25591 games** on a bound, 12.13 h. Farther from the interval it is shorter, about
# 71074 / (e - 2.5) games for a true e well above 5 (the step file's section 6, inferred).
#
# THE CAP. **20950 rounds, 41900 games**, 19.86 h at 2110 an hour, S101's rule. Four hours or
# more, so the run starts by DEC-155's night rule. Watcher ceiling 144000 s (40 h), wall-clock
# only while the machine is awake.
#
# REGIME. 8+0.08, Hash 16, one thread a side, books/noob_3moves.epd (DEC-189), concurrency 12
# (DEC-050), fastchess.sh's adjudication unchanged (DEC-371 (10): a change to it would be a
# harness change, owing an A/A), the governor recorded and not set (DEC-195). If fastchess,
# the book, the adjudication or the machine has moved since the last fixed-rounds A/A
# (2026-11-12's), that A/A of 1000 games comes first (DEC-143); the coordinator checks on
# the day.
#
# THE ABORT RULE, in S267's form (adocs/plan_done/S267_evaluation_block_checkpoint.md, "The
# abort rule, every run") as S124's part B ran it: void, and nothing read, on (1) a crash,
# disconnect, stall or illegal move -- the harness voids itself (SPRT-RUN-INVALID, S212);
# (2) time forfeits over 1.0 % of either engine's own games, tools/forfeit_report.py
# --max-pct 1.0 over the run's PGN (S101's, DEC-202 (4)); (3) a banner that is not the pin
# below -- stop at once, relaunch when the cause is fixed; (4) another load seen while the
# run plays -- a build, a suite, a fit, a second match or any CPU-bound process of another
# session -- DEC-363's ten-minute bins read before the verdict is written (a dip asymmetric
# or holding a forfeit voids it, a symmetric one is recorded); (5) mains power lost (POWER),
# a hang, a reboot the owner did not command; (6) the watcher's 40 h ceiling with neither
# bound; (7) the owner's stop, resumed from fastchess's saved state under DEC-362. Nothing
# else stops the run, and none is stopped on its figures.
#
# THE BANNER, READ BEFORE THE FIRST GAME FINISHES: fastchess.sh's lines with this run's
# shas, dates and out directory --
#
#   candidate  <REF>  <its date>  + uncommitted changes
#   diff       /home/max/ws/chesso/.tuning/sprt_s126_<stamp>/candidate.diff  blob <12 hex>
#   reference  <REF>  <its date>
#   config     arch native  tune off
#   tc 8+0.08  hash 16  concurrency 12 of 12 cores
#   book       noob_3moves.epd
#   bounds     elo0=0 elo1=5 alpha=0.05 beta=0.05
#   cap        20950 rounds, 41900 games, from SPRT_ROUNDS; no bound by then is no verdict
#   out        /home/max/ws/chesso/.tuning/sprt_s126_<stamp>
#
# with fastchess's engine names `cand-<REF, short>+<the same 12 hex>` and `ref-<REF, short>`,
# the candidate's `id name` carrying `-dirty`, and its first `Started game 1 of N` line
# reading N = 41900. The estimate's: `tc 32+0.32  hash 64`, no bounds line, 1000 rounds,
# N = 2000, out `.tuning/est_s126_<stamp>`.
#
# OPEN FINDINGS THIS RUN IS TAKEN WHILE OPEN (BUGS as scoped by DEC-171), named by id on the
# day from plan.md's Open list and the audits' open findings; at this writing: S357 (the
# ply cap's unread last position, which datagen corpora after this one carry and this
# corpus does not, its 397 capped games filtered out by DEC-373) and whatever the list says
# on the day. 2026-12-01_adversarial-F06 is closed for the corpus by DEC-373's filter.
# [COORDINATOR: the open findings at the run's HEAD, by id.]
#
# PRE-REGISTERED INTERPRETATION, written before a game is played (DEC-063, DEC-371 (10)).
#
#   H1 accepted  -> at 8+0.08 the refit is accepted as gaining: H1's 5 nElo preferred to H0's
#                   0 at alpha = beta = 0.05. **It lands** byte for byte as played: the paste,
#                   the goldens and the rulings, specs.md's evaluation row on this corpus,
#                   DEV_MANUAL.md's corpus sentence, MANUAL.md's pawn rows, the record with
#                   DEC-220's block; then S152 and S127 as plan.md orders them. On H1, S083's
#                   Stockfish check of every adjudicated decisive game's last position at
#                   depth 16 (.tuning/coord/S083/verdict/adjud_check2.py), deciding nothing.
#                   The stopping run's Elo is upward-biased (DEC-063) and is not the effect.
#
#   H0           -> not shown to gain. **Nothing lands**: the refit is recorded as zero at this
#                   control, its stopping figure beside it, the candidate's diff kept
#                   (DEC-254). **No bisection** (DEC-371 (10)): a group refit with the rest
#                   frozen is another fit. Then **the estimate**, `S126_sprt.sh estimate`, the
#                   fixed 1000-pair reading at 32+0.32, Hash 64 (about 3 h 45 m at
#                   .moltke.local.md's 534 games an hour), before the step closes as zero; an
#                   interval clear of zero on the positive side opens an SPRT there in S283's
#                   form, a new pre-registration (DEC-368).
#
#   No verdict   -> the 41900-game cap, or the 40 h abort, with neither bound: not landed, as
#                   H0 is, recorded as **unresolved**, and the estimate follows as on H0.
#
# A second attempt, on a regenerated corpus or another K, is a new pre-registration and
# never this run's continuation (DEC-063).
#
# READ BESIDE THE VERDICT, DECIDING NOTHING (DEC-371 (10)): adocs/data/S124_adjudication.py on
# the run's PGN against part A's near-null baseline; K's ratio and the five piece values
# from the fit's candidate.txt and movement.txt, recorded before the run.
#
# ON ANY OUTCOME, before any commit, the owner's stops of DEC-344 (9) (DEC-371 (9)), each in
# DEC-334's form: EXACT_FLOOR under 157, MATE_IN_THREE_FLOOR under 11, a mate-carry ceiling
# rising by more than 2, a recurrence on test_tuner_gradient's 1e-6 under DEC-361.
#
# THE COMMIT THAT CLOSES THE VERDICT -- the record commit on H0 or no verdict, on H1 the one
# that lands the tree, green -- carries DEC-220's block, `SPRT | cand <REF>+<hex> vs ref
# <REF>, 8+0.08, Hash=16, noob_3moves.epd, {0, 5} nElo` and the Elo, LLR, Games, Wall and
# Log lines, the log trimmed into adocs/data/S126_sprt.log by tools/trim_console.py and the
# run's candidate.diff committed beside it as adocs/data/S126_candidate.diff (DEC-254).
#
# AGENTS.md WATCHERS and DEC-061: fastchess.sh prints SPRT-RUN-DONE or SPRT-RUN-FAILED on
# every exit path, and this script execs it and adds nothing after; every refusal here
# prints SPRT-RUN-FAILED. DRY=1 runs every check and prints DRY-RUN-WOULD-EXEC with the
# command in place of the exec.

set -uo pipefail

fail()
{
  echo "SPRT-RUN-FAILED: $*" >&2
  exit 1
}

mode="${1:-sprt}"

# THE BOOKED SETTINGS, AND NOTHING ELSE FROM THE CALLER'S ENVIRONMENT.
ref="[COORDINATOR: REF, the short sha]"
worktree="[COORDINATOR: the worktree holding the paste]"
candidate="[COORDINATOR: the fit's candidate header, from .tuning/s126/fit/candidate.txt]"
candidate_sha="[COORDINATOR: its sha256]"
fit_tuner_sha="[COORDINATOR: .tuning/s126/fit/bin/tuner.sha256's value]"
fit_built="[COORDINATOR: the commit the fit's frozen tuner was built at, fit.txt's build line]"
case "$mode" in
  sprt)
    tc="8+0.08"; hash="16"; sprt_bounds="elo0=0 elo1=5 alpha=0.05 beta=0.05"; sprt_rounds="20950"
    rounds=""; out_name="sprt_s126" ;;
  estimate)
    tc="32+0.32"; hash="64"; sprt_bounds=""; sprt_rounds=""; rounds="1000"; out_name="est_s126" ;;
  *) fail "mode '$mode', not sprt or estimate" ;;
esac
concurrency="12"

# THE COORDINATOR'S SENTENCE AND SHAS. While the bracketed marker is anywhere in this file
# the pre-registration is unfinished and the run does not start. The marker is assembled in
# two halves so this line does not match itself.
self="${BASH_SOURCE[0]}"
marker='[COORD'"INATOR"
grep -qF -- "$marker" "$self"
case $? in
  0) fail "$self still holds the coordinator's unfilled marker ($marker" \
          "...]); pin REF, the worktree and the candidate and fill the sentence before the run" ;;
  1) ;;
  *) fail "could not read $self to check for the coordinator's marker" ;;
esac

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

if [[ "$(git rev-parse HEAD)" != "$(git rev-parse "$ref")" ]]; then
  fail "$worktree's HEAD is $(git rev-parse --short HEAD), not REF $(git rev-parse --short "$ref")"
fi

# REF IS THE ENGINE THE FIT STARTED FROM: its src/ and build files are those of the commit
# the fit's frozen tuner was built at.
[[ -f "$candidate" && "$(sha256sum "$candidate" | cut -d' ' -f1)" == "$candidate_sha" ]] ||
  fail "$candidate is missing or is not the candidate pinned, sha256 $candidate_sha"
fit_dir="$(cd "$(dirname "$candidate")/../.." && pwd)"
[[ "$(sha256sum "$fit_dir/bin/tuner" 2> /dev/null | cut -d' ' -f1)" == "$fit_tuner_sha" ]] ||
  fail "$fit_dir/bin/tuner is not the fit's frozen tuner, sha256 $fit_tuner_sha"
git diff --quiet "$fit_built" "$ref" -- src tools CMakeLists.txt cmake ||
  fail "REF's src/, tools/ or build files differ from $fit_built's, the tree the fit ran from"

# THE FIT FINISHED AND ITS OWN GUARD PASSED, OR WAS RULED (S126's phase 3, from phase 2's
# second fast check; bound to the candidate in phase 4, from phase 3's). The pinned
# candidate is the one the fit's candidate.txt names, and candidate.txt the one its
# fit.done records, written only past every check of the fit stage. The guard's reading
# lives with the fit or trial, GUARD = FIT/guard (S126_refit.sh guard), and names the
# candidate it read: its lines `candidate <the pinned header>, sha256 <the pinned sha256>`
# and `candidate.txt <path>, sha256 <the sha256 of FIT/candidate.txt>`. It says `guard:
# pass`; or else the coordinator's ruling file GUARD/ruling.txt rules on that reading for
# that candidate: its first line `S126-GUARD-RULED DEC-<nnn>`, a decision adocs/decisions.md
# holds whose Tags name both `s126` and `guard`, a line `reading <sha256 of
# GUARD/reading.txt>` and a line `candidate <the pinned sha256>`. No reading written before
# this binding is read: the main fit's first one, at s126/guard beside it with DEC-379's
# ruling, belongs to a candidate the engine cannot be built with (DEC-380), and a branch
# that read it for whatever .tuning/s126/fit held would let a later fit there play on it
# (phase 4's fast check). It stays a file and a record.
guard_dir="$fit_dir/guard"
[[ -f "$fit_dir/fit.done" && -f "$fit_dir/candidate.txt" ]] ||
  fail "$fit_dir holds no fit.done and candidate.txt: the fit has not finished, or stopped or failed"
grep -q "candidate.txt sha256 $(sha256sum "$fit_dir/candidate.txt" | cut -d' ' -f1)$" "$fit_dir/fit.done" ||
  fail "$fit_dir/candidate.txt is not the one $fit_dir/fit.done records"
grep -qxF "candidate $candidate, sha256 $candidate_sha" "$fit_dir/candidate.txt" ||
  fail "$fit_dir/candidate.txt names another candidate than $candidate, sha256 $candidate_sha"
reading="$guard_dir/reading.txt"
[[ -f "$reading" ]] || fail "no guard reading of this fit's own, $reading: run S126_refit.sh guard on $fit_dir first"
grep -qxF "candidate $candidate, sha256 $candidate_sha" "$reading" ||
  fail "$reading is not a reading of the pinned candidate (no line 'candidate $candidate, sha256 $candidate_sha')"
grep -qE "^candidate\.txt .*, sha256 $(sha256sum "$fit_dir/candidate.txt" | cut -d' ' -f1)$" "$reading" ||
  fail "$reading names another candidate.txt than $fit_dir/candidate.txt as it is"
if ! grep -qx 'guard: pass' "$reading"; then
  ruling="$guard_dir/ruling.txt"
  [[ -f "$ruling" ]] || fail "the guard did not pass ($reading) and there is no ruling file $ruling"
  dec="$(sed -nE '1s/^S126-GUARD-RULED (DEC-[0-9]+)$/\1/p' "$ruling")"
  [[ -n "$dec" ]] || fail "$ruling's first line is not 'S126-GUARD-RULED DEC-<nnn>'"
  grep -qE "^## $dec( |$)" adocs/decisions.md || fail "$ruling names $dec, which adocs/decisions.md does not hold"
  # The decision's Tags, its `Tags:` line and the indented lines that continue it.
  tags="$(awk -v h="## $dec" 'index($0, h) == 1 && (length($0) == length(h) || substr($0, length(h) + 1, 1) == " ") { e = 1; next }
                               e && /^## DEC-/ { exit }
                               e && /^Tags:/ { t = 1; print; next }
                               t && /^[A-Z][A-Za-z ]*:/ { exit }
                               t { print }' adocs/decisions.md | tr ',' '\n' | sed 's/^Tags://; s/^[[:space:]]*//; s/[[:space:]]*$//')"
  grep -qx 's126' <<< "$tags" && grep -qx 'guard' <<< "$tags" ||
    fail "$ruling names $dec, whose Tags do not name both s126 and guard: no guard ruling of S126's"
  grep -qx "reading $(sha256sum "$reading" | cut -d' ' -f1)" "$ruling" ||
    fail "$ruling does not name $reading as it is (its line 'reading <sha256>')"
  grep -qx "candidate $candidate_sha" "$ruling" ||
    fail "$ruling does not name the pinned candidate (its line 'candidate $candidate_sha')"
  echo "guard     not passed; ruled by $dec ($ruling)"
fi

# THE TREE PLAYS AT THE CANDIDATE'S MARGIN (phase 2's fast check, finding C): the
# LazyEvalMargin row of src/search_params.hpp, X(LAZY_EVAL_MARGIN, "LazyEvalMargin", <m>, ...),
# against the margin the fit recorded in the candidate header's `// margin <m>,` line.
fit_margin="$(sed -nE 's#^// margin +([0-9]+),.*#\1#p' "$candidate" | head -n 1)"
tree_margin="$(sed -nE 's/.*X\(LAZY_EVAL_MARGIN, +"LazyEvalMargin", +([0-9]+),.*/\1/p' src/search_params.hpp)"
[[ "$fit_margin" =~ ^[0-9]+$ && "$tree_margin" =~ ^[0-9]+$ ]] ||
  fail "no margin read: the candidate's '// margin' line gives '$fit_margin', src/search_params.hpp's LazyEvalMargin '$tree_margin'"
[[ "$fit_margin" == "$tree_margin" ]] ||
  fail "the tree's LazyEvalMargin is $tree_margin, the candidate was fitted at $fit_margin"

[[ -n "$(git status --porcelain)" ]] || fail "$worktree is clean: there is no candidate change to play"

# ONLY THE STAGED PASTE IS PLAYED.
git diff --quiet -- src tests cmake CMakeLists.txt ||
  fail "unstaged changes under src/, tests/, cmake/ or CMakeLists.txt:" \
       "$(git diff --name-only -- src tests cmake CMakeLists.txt | head -5 | tr '\n' ' ')"
untracked="$(git ls-files --others --exclude-standard -- src cmake | head -5)"
[[ -z "$untracked" ]] || fail "untracked files under src/ or cmake/: $untracked"
git diff --quiet "$ref" -- cmake CMakeLists.txt ||
  fail "cmake/ or CMakeLists.txt differs between the tree and REF"

# THE PASTE: three files under src/ at most, and in src/search_params.hpp only what
# S126_refit.py params-check admits (phase 4, finding 2): read as C++ tokens, the code is
# REF's but LazyEvalMargin's default and CorrHistMax's top, which must equal the tree's
# PAWN; the comments pair with REF's one for one, and one that differs is a block comment
# of CHESSO_SEARCH_PARAMS(X) whose every changed sentence names the pawn. The grep this
# replaces exempted `//` and blank lines only, so a paste restating the pawn sentences
# inside the X-macro's /* */ comments could not be played.
changed="$(git diff --name-only "$ref" -- src)"
[[ -n "$changed" ]] || fail "the tree's src/ is REF's -- not S126's paste"
while IFS= read -r file; do
  case "$file" in
    src/eval_tables.hpp|src/evaluation.cpp|src/search_params.hpp) ;;
    *) fail "the tree changes $file under src/ beyond the paste" ;;
  esac
done <<< "$changed"
python3 adocs/data/S126_refit.py params-check . --ref "$ref" ||
  fail "src/search_params.hpp changes more than LazyEvalMargin's default, CorrHistMax's top at PAWN and the pawn's sentences"

python3 adocs/data/S126_refit.py paste-check . --ref "$ref" --candidate "$candidate" ||
  fail "the tree is not the pinned candidate's paste, or moves a frozen group"
# AND NOTHING BESIDE IT (phase 4's fast check): paste-check reads values, so a code edit
# or a constant the tuner does not emit would pass it. src/eval_tables.hpp and
# src/evaluation.cpp must be REF's src/ with the candidate applied by REF's own
# .tuning/apply_fit.py, token for token and word for word in the comments, clang-format's
# layout aside; a paste differs from that in nothing.
python3 adocs/data/S126_refit.py src-check . --ref "$ref" --candidate "$candidate" ||
  fail "src/eval_tables.hpp or src/evaluation.cpp differs from REF's with the candidate pasted"

# BUILD/ WAS BUILT FROM THIS TREE.
binary="$worktree/build/src/chesso"
cmake --build "$worktree/build" -j "$concurrency" --target chesso > /dev/null ||
  fail "cmake --build $worktree/build --target chesso failed"
[[ -x "$binary" ]] || fail "no engine at $binary after the build"
newer="$(find "$worktree/src" "$worktree/cmake" "$worktree/CMakeLists.txt" -newer "$binary" -type f 2> /dev/null | head -5)"
[[ -z "$newer" ]] || fail "sources newer than $binary: $newer"

[[ -s books/noob_3moves.epd ]] || fail "no books/noob_3moves.epd in $worktree; copy the main checkout's"
[[ -x ./fastchess.sh ]] || fail "no executable ./fastchess.sh"
for name in SPRT_BOUNDS SPRT_ROUNDS ROUNDS; do
  grep -qE '\$\{?'"$name"'([^A-Za-z0-9_]|$)' ./fastchess.sh ||
    fail "./fastchess.sh does not read $name, so this run's bounds, cap or rounds would be ignored"
done

out="/home/max/ws/chesso/.tuning/${out_name}_$(date +%Y%m%d_%H%M%S)"
run=(env -u CAND -u ROUNDS -u SPRT_BOUNDS -u SPRT_ROUNDS -u BARE_FEN -u SRAND -u AA -u RELAY_PYTHON
     REF="$ref" TC="$tc" HASH="$hash" CONCURRENCY="$concurrency" OUT="$out")
if [[ "$mode" == sprt ]]; then
  run+=(SPRT_BOUNDS="$sprt_bounds" SPRT_ROUNDS="$sprt_rounds")
else
  run+=(ROUNDS="$rounds")
fi
run+=(./fastchess.sh)

if [[ "${DRY:-0}" == 1 ]]; then
  echo "DRY-RUN-WOULD-EXEC ${run[*]}"
  exit 0
fi

shopt -s execfail
exec "${run[@]}"
echo "SPRT-RUN-FAILED: exec ./fastchess.sh" >&2; exit 127
