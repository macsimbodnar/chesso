#!/usr/bin/env bash
#
# S126: THE REFIT -- every shipped constant of the hand-crafted evaluation, 1131 columns,
# refitted by the project's tuner on S122's law-correct corpus less DEC-373's 406 games and
# less every game the harness's adjudication would score differently (DEC-381 (4), DEC-387
# (1)), mop-up frozen at its shipped weights (DEC-387 (2)), the vector `S126_refit.sh select`
# chose (DEC-380 (4)), pasted into the working tree, against HEAD: one SPRT at the harness's
# 8+0.08, Hash 16, {0, 5} nElo (DEC-371 (10), DEC-259 (b)), no bisection on H0, and on H0 or
# no verdict the fixed 1000-pair estimate at 32+0.32, Hash 64 before the step closes
# (DEC-368, DEC-371 (10)).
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
# AMENDED 2026-12-04, S126's restart, to the coordinator's three rulings of that day,
# recorded with this pre-registration (DEC-387's sequel): (1) the candidate is the vector
# `select` names, the chosen fit's decided round (its decided.txt), which the feasibility
# check stopped under the proofs of its day and REF's proofs (S368) hold, the guard passed and
# select.txt names; (2) REF's src/ is S368's, 5c695bf's src/ tree, the fits' engine with
# tighter compile-time proofs; (3) this header names what DEC-387 (6) lists. Nothing here
# was run but its refusals, DRY (adocs/data/S126_sprt_amend_smoke.txt).
#
# THE PAIR.
#
#   CAND  the working tree of WORKTREE, uncommitted: REF plus the staged paste of the vector
#         S126_refit.sh's `select` chose -- the chosen fit's decided round, named by its
#         decided.txt (or, for a fit that finished, its candidate.txt) -- every array and define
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
#   REF   WORKTREE's HEAD, the engine the fit started from: its src/ is S368's (5c695bf's src/
#         tree, by tree id), and between the fits' tuner commit (f75e546) and 5c695bf only S368
#         touches src/: constexpr helpers, static_asserts and comments, No functional change,
#         bench 4586026 at both, `evaluation.cpp.o` and `bitboard.cpp.o` disassembling the same
#         (S368's record). So REF builds the engine the tuner's trace modelled, and
#         .tuning/verify_fit.py's 1214 of 1214 is the proof that the paste is the tuner's
#         evaluation. Any other difference from f75e546's src/ is refused. REF's CMakeLists.txt
#         and cmake/ are f75e546's; tools/ is not compared, the tuner being held by its sha256
#         and tools/ having moved since without touching the engine (S379's error_profile.py).
#
# WHAT IS PLAYED, AND WHY (DEC-387 (6)).
#
#   The labels. S122's corpus less DEC-373's 406 games and less every game rule H -- the
#     harness's resign and draw adjudication applied to the game's own scores -- would score
#     differently (DEC-381 (4), DEC-387 (1)): 4902 of 137618 games and 225439 of 6290136 rows
#     (3.58 %) out, 6064697 rows of 132716 games left (sha256 8edc7167...,
#     adocs/data/S126_l2_filter.txt); the fixed set's qs view less 452 of its games (100687
#     rows) as the early stop's file, the fixed file itself untouched (DEC-387 (3)). K 1.3083,
#     fitted once at HEAD's constants and held (adocs/data/S126_l2_k.log).
#   Mop-up on both sides. mopup_mg {96, 149, 0} and mopup_eg {15, 13, 6}, shipped since
#     b5948dd: in REF, and in the candidate frozen at those values (DEC-387 (2)).
#   The trials and the one played. T0, the fit as designed on these labels (lambda 0,
#     margins 275 then 300, best epoch 3800; fixed set less H's games +0.00182498 +/-
#     0.00011482, the whole file beside +0.00203970; pieces 84 99, 371 376, 352 345, 519 525,
#     983 1011); T1, `--lambda 0.5` from T0's margin (margin 300, best epoch 2600;
#     +0.00131649 +/- 0.00007785, beside +0.00142604; pieces 84 90, 371 363, 352 333, 519 502,
#     983 963). Both were stopped by the proofs of their day (T0's stage one 40759, T1's
#     stage_one_with_mopup 34243) and both hold under S368's (29612 and 24079 of 32767). No
#     third lambda (DEC-387 (4)). Played: **T0**, the fit select.txt chose
#     (/home/max/ws/chesso/.tuning/s126/l2/select/select.txt, sha256 420a8d78...): its gain
#     over HEAD on the side sample, each vector at its own K per phase bucket, jackknifed by
#     game, +0.00096203 +/- 0.00009033 over 11568 games (T1 +0.00091147 +/- 0.00006824; T1
#     over T0 -0.00005056 +/- 0.00003594, deciding nothing).
#   Why the first candidate was not played. The 2026-12-01 fit's vector (418c9103...) could
#     not be built under the proofs of its day, stage one 41756 of 32767 (DEC-380), and was
#     fitted on labels the conversion defect bent (DEC-381) by an engine without mop-up; the
#     restart replaced it (DEC-387).
#   The fresh guard. 12000 games of f75e546's datagen (REF's engine), seeds [2027140000,
#     2027152000), played 2026-12-03 17:21 to 19:07 and read once, for the chosen fit, at its
#     final guard (DEC-387 (5)): /home/max/ws/chesso/.tuning/s126/l2/fit/guard/reading.txt
#     (sha256 57e90da5...), `guard: pass` -- d_guard +0.00157327 +/- 0.00009970 by game at
#     the guard games' own K 1.1431 over 11690 games, condition 1 against 0.00016401,
#     condition 2 |+0.00157327 - +0.00169046| = 0.00011719 against 0.00037094; the sample's
#     read record /home/max/ws/chesso/.tuning/s126/l2/sample/reads.txt names this fit alone.
#   The scale by phase (DEC-379 (3)), the risk this run carries. A fit against one K tilts
#     the evaluation's scale by phase, the endgame's scores falling and the middlegame's
#     rising against search margins set on the old scale; the filtered labels leave the tilt
#     smaller and not gone (phase 5, item 4). Read before the run, deciding nothing: the
#     selection's `scale` reading of the chosen vector (K per phase bucket at HEAD and at
#     the candidate, the slope of the candidate's score on HEAD's by bucket), select's
#     `<candidate>/scale.txt`.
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
# the day. AS IT STANDS ON 2026-12-04: the last A/A is S124's of 2026-11-12
# (adocs/data/S124_aa_20261112.txt: 1000 games in 29 m 05 s, 2063 an hour, pair-score
# variance 0.2559 +/- 0.0162, z -1.41 against S219's, every clause held). Since it:
# fastchess.sh unchanged (its last commit 2026-11-02), fastchess alpha 1.8.1 20260720-daa3ea2,
# noob_3moves.epd sha256 2011193b..., kernel 7.2.15, tools/forfeit_report.py unchanged; S370
# (2026-12-03) changed rating.sh's identify() alone, the fastchess argument list byte for
# byte the same, and the coordinator ruled that DEC-143 owes no A/A for it; S371, which
# changes the process tree the games run under, has not landed and lands after S380's
# games, after this run. No harness change stands between that A/A and this run: none is
# owed.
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
# day from plan.md's Open list and the audits' open findings. At 2026-12-04 (plan.md's Open
# list at f243861; no audit report holds a finding still `open`, each open one is planned in
# a step): S364 (2026-12-01_tools_methods-F05, -F06), S381 (gate_extra.sh passes OUT to its
# stages), S361 (2026-12-01_tools_methods-F01, -F02), S356 (fastchess.sh's identity check),
# S363 (2026-12-01_tools_methods-F04), S345 (2026-12-01_plan_adversarial-F12), S348
# (2026-12-01_adversarial-F01, -F03), S350 (2026-12-01_adversarial-F04), S351
# (2026-12-01_adversarial-F05), S354 (2026-12-01_adversarial-F08), S353
# (2026-12-01_adversarial-F07), S355 (the rating tool's request), S357 (the ply cap's unread
# last position, which this corpus does not carry, its 397 capped games filtered out by
# DEC-373), S358 (the archive pass), S359 (gate.sh after a verdict), S365
# (2026-12-01_tools_methods-F09), S366 (2026-12-01_tools_methods-F12), S371 (runs reap their
# engines), S377 (2026-12-03_claim-F03), S378 (spsa_driver.py's engines), S372 (every run
# leaves its hours), S373 (the stopping rule priced); and two filed 2026-12-04 by the review
# of S368's proofs (DEC-391 (3)), neither binding at HEAD or at either fit: S382
# (ks_curve_reach counts ten attackers of a type where a loaded board holds fifteen; at
# fifteen the reach is 14709 at HEAD, 14848 at T0, 13099 at T1, of 46340) and S383
# (evaluate()'s own width unproved; the largest value on 1.8 million aimed boards is 24693
# with T0 pasted). 2026-12-01_adversarial-F06 is closed
# for the corpus by DEC-373's filter; 2026-09-10_adversarial-F24 and
# 2026-12-01_plan_adversarial-F04 close with this step.
# And S384, filed 2026-12-04 by S126's paste chain (DEC-393 (4)): `S368_bounds.py --self-test`
# plants its `between` headers on the tree's own constants, which T0's paste puts past the
# form before S368 (stage one 40759, with mop-up 43123, of 32767), so `test_s368_bounds` is
# red on the staged tree; closed before an H1 lands. At the run's HEAD, the REF commit on
# 00433ae: plan.md's Open list is f243861's with S382, S383 and S384 added, all three named
# here; the coordinator re-reads it on the day.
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
# READ ON THE STAGED TREE BEFORE THE RUN (adocs/data/S126_goldens.txt, every golden by its
# script): EXACT_FLOOR 162 shipping and 156 weakened against 157, held; MATE_IN_THREE_FLOOR
# 12 and 12 against 11, held, the gate at RfpMinPly 1 red on mate-in-two exactness; the
# ceilings 2 13 4 1 3 3 with S126's grid added, none rising; the 1e-6 **recurred**.
# THE REDS THIS RUN PLAYS OVER, exactly three, both builds (DEC-393):
#   test_tuner_gradient -- "gradient() is the derivative of the error it descends" reads
#     1.00456e-5 at 1132 (ks_defenders_eg) on the fixture its scripts re-derived, and "a
#     planted error in the gradient reads red under the scaled step" 1.293e-6 at 74; its
#     non-vacuity reads parameter 1163 (the curve's endgame queen-attacker weight) flat. The
#     owner's, on H1 (DEC-371 (9), DEC-393 (1), (2)); S126's step file states the question.
#   test_tuner_gradient_plants_threats -- ruling 3 (DEC-393 (3)) sets threat_king's budget to
#     96000 epochs, which recovers every cell (63 s standalone); under ctest's 60 s Release
#     ceiling it reads Timeout (60.06 s, the machine loaded), so the ruling does not turn it
#     green in either gated build, both Release; the 32000 before it read 10.73 against 3.
#     Green before an H1 lands by the coordinator's choice at the landing: the entry's ctest
#     TIMEOUT raised with the case kept under `fast`, or threat_king a family of its own
#     under `slow`, S122's king_curve form (adocs/data/S126_goldens.txt section 12 has both,
#     with their times: 63 s standalone, 381 s under gate_extra's sanitizer, where it passes).
#   test_s368_bounds -- S384, above.
# OWED BEFORE AN H1 LANDS, none a red mate-safety property (DEC-305's form does not apply):
# S384; S126_coverage_rows.cpp for parameter 1163 (DEC-393 (2)); the threats plant made green
# one of the two ways above (DEC-393 (3)); the owner's ruling on the 1e-6 (DEC-371 (9),
# DEC-393 (1)). Done before the run, in the record: the ply-2 case re-picked by
# adocs/data/S126_rfp_ply2.py, so that it kills M06a again (green shipped, red under M06a);
# the mutation pass's second phase, B04, C02, C05, C07, R02 and MW02 each killed in the fast
# suite by its re-mined row's own case (adocs/data/S126_goldens.txt sections 8 and 13).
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
worktree="/home/max/ws/chesso-s126r"
# REF is the commit that carries this script, so it cannot name its own sha: it is read from
# the worktree's HEAD and pinned by its parent, 00433ae, and by every check of REF below.
ref="$(git -C "$worktree" rev-parse --short HEAD)"
ref_parent="00433ae"
candidate="/home/max/ws/chesso/.tuning/s126/l2/fit/r2_m300/e20000/fit.hpp"
candidate_sha="858d3a6527b9607faf931e39f94ac9342dcbe4c455c9366e0ac2b83cb856dcf4"
fit_tuner_sha="1b42bef6c7367da47d6160787b1f86198111d50c0766ff59f0511436e77ef3e2"
# The commit the fits' frozen tuner was built at (fit.txt's build line, T0's and T1's both),
# and S368's, whose src/ REF must hold (the coordinator's ruling 2 of 2026-12-04).
fit_built="f75e546"
s368_commit="5c695bf"
# The tree the candidate's fit, its selection and its guard sample's read record live in
# (S126_bind, the fast check over fbae561): nothing outside it is played.
l2_root="/home/max/ws/chesso/.tuning/s126/l2"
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
if [[ "$(git rev-parse "$ref^")" != "$(git rev-parse "$ref_parent")" ]]; then
  fail "REF $ref's parent is $(git rev-parse --short "$ref^"), not $ref_parent: the REF commit is the one on $ref_parent"
fi

# REF IS THE ENGINE THE FIT STARTED FROM: its src/ and build files are those of the commit
# the fit's frozen tuner was built at.
[[ -f "$candidate" && "$(sha256sum "$candidate" | cut -d' ' -f1)" == "$candidate_sha" ]] ||
  fail "$candidate is missing or is not the candidate pinned, sha256 $candidate_sha"
fit_dir="$(cd "$(dirname "$candidate")/../.." && pwd)"
[[ "$(sha256sum "$fit_dir/bin/tuner" 2> /dev/null | cut -d' ' -f1)" == "$fit_tuner_sha" ]] ||
  fail "$fit_dir/bin/tuner is not the fit's frozen tuner, sha256 $fit_tuner_sha"
# Ruling 2: REF's src/ is S368's src/ tree, by tree id; S368 is the one commit that touches
# src/ between the tuner's commit and S368's; the build files are the tuner's commit's.
git merge-base --is-ancestor "$fit_built" "$s368_commit" ||
  fail "$fit_built, the fits' tuner commit, is not an ancestor of S368's $s368_commit"
[[ "$(git rev-parse "$ref:src")" == "$(git rev-parse "$s368_commit:src")" ]] ||
  fail "REF's src/ tree is not $s368_commit's (S368's), the fits' engine with S368's proofs"
src_commits="$(git rev-list "$fit_built..$s368_commit" -- src | paste -sd ' ')"
[[ "$src_commits" == "$(git rev-parse "$s368_commit")" ]] ||
  fail "between $fit_built and $s368_commit src/ is touched by '$src_commits', not by S368 alone"
git diff --quiet "$fit_built" "$ref" -- CMakeLists.txt cmake ||
  fail "REF's CMakeLists.txt or cmake/ differ from $fit_built's, the tree the fit ran from"

# THE FIT, ITS SELECTION AND ITS GUARD (DEC-391 (1); bound to the tree the fits live in by
# S126_bind, the fast check over fbae561). One set of requirements, whichever way the fit
# ended:
#   - the fit lives under L2_ROOT (.tuning/s126/l2, DEC-381 (4)'s labels), its frozen tuner
#     is the one pinned, and its own fit.txt says that tuner was built at fit_built;
#   - its round is the pinned candidate: a finished fit's candidate.txt (recorded by its
#     fit.done) names it, or a stopped fit's decided.txt names its decided round, the fit
#     stopped by the feasibility check alone at a commit whose src/ is not REF's (a fit
#     REF's own proofs stop is refused);
#   - REF's proofs hold it now (S126_refit.sh feasible, a compile of seconds);
#   - its guard reading says `guard: pass` -- no ruling stands in for it, on either path --
#     taken under REF's proofs, on the second sample (seed 2027140000, DEC-387 (5)), naming
#     L2_ROOT/select/select.txt itself, as it is, which chose this fit and recorded the
#     candidate's sha256 on its `files` line under REF's proofs;
#   - the second sample's read record (L2_ROOT/sample/reads.txt, written by the guard stage
#     itself) names this fit and no other, and its `done` line for this fit carries the
#     reading's sha256 as it is: a reading written by hand, or edited after the stage
#     wrote it, is refused.
# The main fit's first reading of 2026-12-01 (s126/guard, DEC-379's ruling) belongs to a
# candidate the engine could not be built with (DEC-380) and lives outside L2_ROOT; it
# stays a file and a record.
l2_root_real="$(realpath "$l2_root")"
[[ "$(realpath "$fit_dir")" == "$l2_root_real/"* ]] ||
  fail "$fit_dir is not a fit of DEC-381 (4)'s labels: it is not under $l2_root"
built_line="$(grep -m1 -E '^build +' "$fit_dir/fit.txt" 2> /dev/null)"
built_at="$(sed -nE 's/.* built at ([0-9a-f]{7,40}) .*/\1/p' <<< "$built_line")"
[[ -n "$built_at" && "$(git rev-parse --quiet --verify "$built_at^{commit}" 2> /dev/null)" == "$(git rev-parse "$fit_built^{commit}")" ]] ||
  fail "$fit_dir/fit.txt says its tuner was built at '${built_at:-nothing}', not $fit_built"
[[ "$built_line" != *"-dirty"* ]] || fail "$fit_dir/fit.txt says its tuner was built from a -dirty tree"
guard_dir="$fit_dir/guard"
reading="$guard_dir/reading.txt"
if [[ -f "$fit_dir/fit.done" && -f "$fit_dir/candidate.txt" ]]; then
  from="$fit_dir/candidate.txt"
  grep -q "candidate.txt sha256 $(sha256sum "$from" | cut -d' ' -f1)$" "$fit_dir/fit.done" ||
    fail "$from is not the one $fit_dir/fit.done records"
  grep -qxF "candidate $candidate, sha256 $candidate_sha" "$from" ||
    fail "$from names another candidate than $candidate, sha256 $candidate_sha"
elif [[ -f "$fit_dir/decided.txt" && ! -e "$fit_dir/fit.done" ]]; then
  from="$fit_dir/decided.txt"
  decided="$(sed -n 's/^decided  *//p' "$from")"
  [[ -n "$decided" && -f "$decided/fit.hpp" && "$(realpath "$decided/fit.hpp")" == "$(realpath "$candidate")" ]] ||
    fail "$from names another decided round than the pinned candidate's ($candidate)"
  [[ "$(tail -n 1 "$fit_dir/feasible.txt" 2> /dev/null)" == "feasible  over: "* ]] ||
    fail "$fit_dir has no fit.done and its feasible.txt does not end on the check's stop: it did not stop on the engine's proofs alone"
  stopped_at="$(sed -nE 's/^tree +.* at ([0-9a-f]{7,40}), its HEAD.s src\/$/\1/p' "$fit_dir/feasible.txt" | head -n 1)"
  [[ -n "$stopped_at" ]] && git rev-parse --verify --quiet "$stopped_at^{commit}" > /dev/null ||
    fail "$fit_dir/feasible.txt names no commit of this repository its proofs were read at"
  [[ "$(git rev-parse "$stopped_at:src")" != "$(git rev-parse "$ref:src")" ]] ||
    fail "$fit_dir was stopped by REF's own proofs ($stopped_at): the engine cannot hold it"
else
  fail "$fit_dir holds neither a finished fit (fit.done, candidate.txt) nor one the feasibility check alone stopped (decided.txt): the fit has not finished, or stopped or failed"
fi
feasible_out="$(adocs/data/S126_refit.sh feasible "$candidate" 2>&1)"
[[ "$(tail -n 1 <<< "$feasible_out")" == "S126-FEASIBLE-DONE pass" ]] ||
  fail "REF's proofs do not hold $candidate: $(tail -n 1 <<< "$feasible_out")"
echo "feasible  $candidate held by REF's proofs ($(grep -E '^bound stage_one_bound ' <<< "$feasible_out" | cut -d' ' -f3,4))${stopped_at:+, stopped under the proofs of $stopped_at}"
[[ -f "$reading" ]] || fail "no guard reading of this fit's own, $reading: run S126_refit.sh guard on $fit_dir first"
grep -qxF "candidate $candidate, sha256 $candidate_sha" "$reading" ||
  fail "$reading is not a reading of the pinned candidate (no line 'candidate $candidate, sha256 $candidate_sha')"
grep -qE "^$(basename "$from" | sed 's/\./\\./g') .*, sha256 $(sha256sum "$from" | cut -d' ' -f1)$" "$reading" ||
  fail "$reading names another $(basename "$from") than $from as it is"
grep -qx 'guard: pass' "$reading" ||
  fail "the guard did not pass on $candidate ($reading); no ruling stands in for it (DEC-391 (1))"
proofs="$(sed -nE 's/^proofs +.* at ([0-9a-f]{7,40})$/\1/p' "$reading" | head -n 1)"
[[ -n "$proofs" && "$(git rev-parse --quiet --verify "$proofs:src" 2> /dev/null)" == "$(git rev-parse "$ref:src")" ]] ||
  fail "$reading was not taken under REF's proofs (its proofs line names '${proofs:-nothing}')"
grep -qE '^sample +.*: [0-9]+ games, seed 2027140000, ' "$reading" ||
  fail "$reading did not read the second guard sample, seed 2027140000 (DEC-387 (5))"
selection="$(sed -nE 's/^selection +(.*), sha256 [0-9a-f]{64}: this fit is its choice$/\1/p' "$reading")"
selection_sha="$(sed -nE 's/^selection +.*, sha256 ([0-9a-f]{64}): this fit is its choice$/\1/p' "$reading")"
[[ -n "$selection" && "$(realpath "$selection" 2> /dev/null)" == "$l2_root_real/select/select.txt" ]] ||
  fail "$reading names the selection '${selection:-nothing}', not $l2_root/select/select.txt"
[[ "$(sha256sum "$selection" | cut -d' ' -f1)" == "$selection_sha" ]] ||
  fail "$selection is not the file $reading names (sha256 $selection_sha)"
chosen="$(sed -nE 's/^chosen +([^ ]+) \((.*)\), gain .*/\2/p' "$selection")"
chosen_name="$(sed -nE 's/^chosen +([^ ]+) \((.*)\), gain .*/\1/p' "$selection")"
[[ -n "$chosen" && "$(realpath "$chosen")" == "$(realpath "$fit_dir")" ]] ||
  fail "$selection chooses '${chosen:-nothing}', not $fit_dir"
grep -qE "^files +$chosen_name: header .*, sha256 $candidate_sha; " "$selection" ||
  fail "$selection's files line for $chosen_name does not carry the pinned candidate's sha256 $candidate_sha"
selected_at="$(sed -nE 's/^proofs +.* at ([0-9a-f]{7,40}), what the engine can hold is read against$/\1/p' "$selection")"
[[ -n "$selected_at" && "$(git rev-parse --quiet --verify "$selected_at:src" 2> /dev/null)" == "$(git rev-parse "$ref:src")" ]] ||
  fail "$selection was not read under REF's proofs (its proofs line names '${selected_at:-nothing}')"
reads="$l2_root/sample/reads.txt"
[[ -f "$reads" ]] || fail "no read record $reads: the second sample's reading was not written by the guard stage"
others="$(sed -nE 's/^(read|done) +[^ ]+ +fit (.*) +(selection|reading) .*/\2/p' "$reads" | sort -u | while read -r f; do [[ "$(realpath "$f")" == "$(realpath "$fit_dir")" ]] || echo "$f"; done)"
[[ -z "$others" ]] || fail "$reads records the second sample read for another fit too: $others"
grep -qE "^done +[^ ]+ +fit $(realpath "$fit_dir") +reading $(realpath "$reading") sha256 $(sha256sum "$reading" | cut -d' ' -f1)( |$)" "$reads" ||
  fail "$reads holds no done line for $fit_dir with $reading's sha256 as it is: a reading the stage did not write, or edited since"
echo "guard     passed ($reading), recorded in $reads, for the fit $selection chose, under REF's proofs"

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
