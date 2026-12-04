#!/usr/bin/env bash
# S126's refit of every shipped evaluation constant (DEC-371, its item (8) amended by
# DEC-373): the stages the coordinator launches, each detached under a four-exit
# watcher (WATCHERS), each ending on one terminal marker line, success and failure
# both, as its last action.
#
#   adocs/data/S126_refit.sh seeds    # the sample's seeds against every recorded range; writes nothing
#   DATAGEN=<build>/tools/datagen adocs/data/S126_refit.sh sample
#                                     # DEC-371 (1)'s guard games, 12000 of HEAD's
#   adocs/data/S126_refit.sh filter   # DEC-373's training corpus, S122's less 406 games
#   POOL_GAMES=<file> SIDE_GAMES=<file> adocs/data/S126_refit.sh l2
#                                     # DEC-381 (4)'s labels: DEC-373's corpus, the fixed set's
#                                     # qs view and S122's side sample, each less rule H's games
#   adocs/data/S126_refit.sh audit    # feature_audit's identity reading on it (DEC-373 (4))
#   adocs/data/S126_refit.sh k        # K at HEAD's constants on it, held (DEC-371 (4))
#   adocs/data/S126_refit.sh ties     # DEC-371 (13)'s tie list
#   adocs/data/S126_refit.sh ksr2     # DEC-371 (14)'s R^2 of the linear five on the curve
#   adocs/data/S126_refit.sh fit      # the refit, its margin's fixed point, its readings
#   adocs/data/S126_refit.sh guard    # DEC-371 (1)'s side reading on the guard games, into FIT_OUT/guard
#   adocs/data/S126_refit.sh guard-record
#                                     # the second sample's read record, once, from a reading taken
#                                     # before the stage kept one (S126_bind)
#   adocs/data/S126_refit.sh feasible <fit dir | decided fit dir | header>
#                                     # DEC-380: can the engine be built with it; no build, about 10 s
#
# Markers: S126-<STAGE>-DONE [what], S126-<STAGE>-FAILED <reason>, and for a stage
# with a pre-registered stop S126-<STAGE>-STOPPED <which stop>, the coordinator's.
# Run it from any checkout of the repository: the runs' files live in the main
# checkout's .tuning (DEC-235), found through git's common directory, so a worktree
# reads and writes the same place; TUNING overrides it. No stage writes over an
# output it finds; a stage stopped or failed is re-run into an output moved aside.
#
# ============================================================================
# THE SAMPLE -- written 2026-12-01 in S126's phase 2, before any of it ran.
# DEC-371 (1): before the fit, 12000 games of HEAD's datagen at the corpus's settings,
# `--leaf qs`, fresh worker seeds checked against every recorded range (S122's `seeds`
# form). The step file's section 8, step 0: "S122's `sample` stage with a frozen HEAD
# `datagen` and fresh seeds through `S122_corpus.sh seeds`' check". The guard reading
# that reads these games is a later stage; this one plays and records them.
#
# THE SECOND SAMPLE -- DEC-387 (5), written 2026-12-03 at S126's restart, before any of it
# ran. The 2026-12-01 sample (seed 2027126000, .tuning/s126/sample) was played by a HEAD
# without mop-up and read for the first candidate; it stays bound to that candidate alone.
# The guard games are played again, by the same recipe, from today's HEAD (f75e546's
# engine, mop-up shipped, bench 4586026), before the first fit on the filtered labels
# (DEC-371 (1)'s "before the fit"), and are read by no stage before the chosen candidate's
# final guard: seed 2027140000, games [2027140000, 2027152000), workers [2027140000,
# 2027140012), into SAMPLE_OUT, default .tuning/s126/l2/sample. The first sample's range
# stays reserved beside its own log (FIRST_SAMPLE_SEED, below), and this one's is reserved
# as DEC-376 (4) asks.
# ============================================================================
#
# THE SETTINGS, each with its source. "The corpus's" is the `command` line of
# .tuning/s122/corpus/generate.log, S122's regenerated corpus (DEC-349), which `sample`
# reads and refuses to start without, byte for byte the CORPUS_COMMAND below:
#
#   --out pool.tsv        the corpus's; with one leaf datagen writes pool.tsv itself
#   --leaf qs             DEC-371 (1). The corpus's is root,qs,pv: the guard reads the qs
#                         view only, as the fixed set's qs view and S122's side sample
#                         (adocs/data/S122_screen.sh sample_run, `--leaf qs`) are read
#   --games 12000         DEC-371 (1), the size of S122's side sample. The corpus's 150000
#   --nodes 100000        the corpus's
#   --threads 12          the corpus's; it is also every hardware thread this machine has
#                         (the MACHINE rule; `nproc` printed beside it), so the two agree
#   --seed 2027140000     fresh, below (the first sample's 2027126000). The corpus's 2026500349
#   --quiet-limit 30000   the corpus's
#   --games-out games.tsv the corpus's, recording only
#   everything else       datagen's defaults, as the corpus's: --random-plies 8,
#                         --max-plies 400, --opening-limit 400, --resign-score 2000,
#                         --resign-plies 6, --hash 16 (`datagen --help`). Held by
#                         `sample`, which refuses unless tools/datagen.cpp, where every
#                         option and its default is parsed, is byte for byte the file at
#                         the commit the corpus's frozen datagen was built at (its
#                         datagen.built, 7fe9f89). Since then only tools/datagen_rules.hpp
#                         moved, S352's order of mate before the fifty-move clock
#                         (a49c562), which is HEAD's datagen being HEAD's.
#
# THE SEED, 2027140000 (DEC-387 (5); the first sample's was 2027126000): S126's numbers in a
# block no other run has used. The ranges a run takes are [seed, seed + games) games-wide
# and [seed, seed + threads) per worker: datagen seeds worker w from seed + w
# (tools/datagen.cpp, play_games()). This one's, [2027140000, 2027152000) and workers
# [2027140000, 2027140012), sit above the first sample's [2027126000, 2027138000), below
# the nearest other recorded run, S352's compare at 2027352000 (adocs/data/S352_compare.sh),
# and above every 2026 range. `seeds`, and `sample` before it writes anything, check it as
# S122_corpus.sh seeds does: every datagen settings line, `datagen: G games, N nodes per
# move, T threads, seed S, ...`, in any text file under 20 MB and not a *.tsv* under
# SEED_LOGS (default the main checkout's .tuning and adocs/data, and this checkout's
# adocs/data if it is another), the sample's own output directory left out; and,
# beside them, the ranges a script reserves that no log names: S122_corpus.sh's
# CORPUS_SEED, TOPUP_SEED and SAMPLE_SEED with GAMES and SAMPLE_GAMES (the top-up never
# ran), and S331_measure.sh's premise (24 games, 2 threads, its log not on disk), each
# read from that script's own assignment line; since DEC-376 (4) also S352's compare seeds
# from adocs/data/S352_compare.txt's command lines, and this script's own guard games --
# both samples, the first (FIRST_SAMPLE_SEED) and this one (SAMPLE_SEED) -- which a run
# other than themselves must not meet; the first sample's range is also named by its own
# log under .tuning/s126/sample, read as every other. Refused when no settings line is read,
# when S122's corpus's own line is not among them (SEED_LOGS then misses the main
# checkout's .tuning), when a reservation cannot be read, and when the sample's ranges
# meet any of them. SEED and GAMES are overridable for a smoke and for nothing else;
# a smoke takes a seed of the 990... block the smokes before it took, so the line it
# leaves under .tuning never meets this run's range.
#
# THE ENGINE. `sample` builds nothing. It takes DATAGEN, a datagen of a CMake build
# directory B (B/tools/datagen), and refuses it unless:
#   - B is configured Release and not the tune build (B/CMakeCache.txt; S122_generate.sh
#     freeze's check);
#   - B/src/chesso, the engine of the same build, answers `id name Chesso <sha> <arch>`
#     with no ` tune` and no `-dirty`, the stamp cmake/build_info.cmake writes on every
#     build, parsed as fastchess.sh check_identity and rating.sh parse it (S212, S349).
#     datagen links the same engine library and carries no stamp of its own, so the
#     stamp is read from chesso;
#   - <sha> is a commit of this repository whose src/, tools/, CMakeLists.txt and cmake/
#     are HEAD's (`git diff --quiet <sha> HEAD -- ...`, the paths S122_generate.sh
#     freeze holds to HEAD): the engine is HEAD's, and a commit since that touched only
#     documents does not make the binary another's;
#   - neither B/src/chesso nor DATAGEN is older than B/src/libchesso_engine.a, the
#     library both link, which holds chesso.cpp and so the stamp. A rebuild of datagen
#     alone from edited tracked sources regenerates the stamp as -dirty, recompiles
#     chesso.o into the library and leaves chesso older than it; refused;
#   - `chesso bench` prints HEAD's bench total: the first `Bench: <n>` line at or below
#     HEAD in `git log`, tools/gate.sh's rule for a parent (DEC-140): 4707943 at
#     f7c703f for the first sample, 4586026 since b5948dd (mop-up) for the second.
# Then it copies DATAGEN into the output directory, frozen, its sha256 recorded and
# checked before the run, and runs the copy.
#
# THE OUTPUT, SAMPLE_OUT, default .tuning/s126/l2/sample (the first sample's was
# .tuning/s126/sample): refused if it exists and is not
# empty; never written over, never resumed. It holds datagen (the frozen copy) and
# datagen.sha256, run.sh (this script as it ran), generate.log (the frame: the start
# time, HEAD, the engine's stamp and bench, both sha256, the invocation, the seed
# reading, the command line; then datagen's own output; then `ended ..., exit N` and,
# on exit 0, S126-SAMPLE-RUN-DONE), datagen.pid, pool.tsv, games.tsv, and sample.txt
# (the run's rows, games, results and sha256, written last). The console takes the
# script's stdout and never datagen's settings line, which the seed check of a later
# run would read as a range; so the console must not be inside SAMPLE_OUT, which would
# then not be empty.
#
# MACHINE TIME: the first sample, 12000 games at these settings by f7c703f's datagen,
# took 6280 s (.tuning/s126/sample/generate.log, 2026-12-01 15:22:19 to 17:06:59), 6879
# games an hour; HEAD's search since mop-up is 2.18 % slower in nodes a second (S369's
# interleaved bench, adocs/plan_done/S369_engine_wins_the_elementary_won_endings.md, "The
# cost"), and the nodes a move are fixed, so about 6280 / 0.978 s, 1 h 47 m, for 12000
# games (inferred). Printed before the run for its GAMES. Ceiling for a watcher: 3 h 30 m.
# Fixed nodes: contention slows the run and moves no row. (Written 2026-12-01 from S122's
# side sample, 5646 s at 7fe9f89, and S122's 4.80 %: 1 h 39 m; the first sample took 1 h 45 m.)
#
# DISK: S122's side sample wrote pool.tsv 108.9 MB and games.tsv 0.2 MB; about 115 MB
# with the frozen datagen. `sample` refuses under FREE_GB_FLOOR, 1 GB, free.
#
# ============================================================================
# THE FIT -- PRE-REGISTRATION, written 2026-12-01 in S126's phase 2, before the
# filter, the readings or the fit ran. DEC-371 and DEC-373 are the rulings it
# carries, item by item; a change is a dated section in the step file and a decision.
# ============================================================================
#
# THE CORPUS (DEC-371 (1), DEC-373 (2)). `filter`: S122's prepared corpus.tsv (6307294
# rows, sha256 04c596de...) less every row of 406 games by game id -- the 9 S352 could not
# clear (adocs/data/S352_count.txt) and the 397 stopped at the 400-ply cap, S352_count.py's
# rule -- written as CORPUS_OUT/corpus.tsv, ids and digests recorded
# (adocs/data/S126_filter.py). S122's files are read, never written. The fixed set's three
# views are not touched (DEC-373 (3)); what they hold of the 406 is counted. Every later
# stage reads the corpus through filter.txt's sha256 and the views through S122's
# prepared.txt.
#
# BEFORE THE FIT, each a stage, each recorded in PRE_OUT, each refusing to write over:
#   audit  tools/feature_audit with the refit's free names, `--no-columns`, judged by
#          adocs/data/S126_audit_check.py, the rule phase 1 wrote as DEC-376 (1) restates it:
#          the whole design 1166 of 1214, the free set 1131 columns at rank 1084 (1141 and
#          1094 before the five were frozen), nullity 47 = 32 dead + 7 gauges + 8 levels, no
#          collinearity at 0.99. A different reading STOPS (DEC-373 (4)).
#   k      the tuner at the refit's mask, `--hold-levels --margin 275 --epochs 0`: K at HEAD's
#          constants on the training rows, expected near phase 1's 1.2171; first the same
#          command without --hold-levels, which must be refused before any load.
#   ties   adocs/data/S126_ties.py (DEC-376 (2)): every tie that ships -- S121's four queen
#          ties and S125's phalanx 5 to 4 in both halves, enumerated from the families' own
#          records -- each under its own step's rule applied to the audit's support lines
#          (S121_screen.py and S125_screen.py `ties`, 1000 games a half); a free cell under
#          1000 games no shipped tie covers refuses. S124's `endgame_scale 11 10` sits on a
#          frozen group, held at F by the freeze. The fit refuses any other list.
#   ksr2   adocs/data/S126_ks_r2.cpp: R^2 of each of the linear five, each half, on the
#          curve's 22 free columns at HEAD's weights over every training row. 0.99 or more
#          STOPS (DEC-371 (14)) for a member of the five that is free; with the five frozen
#          (FREEZE holds king_safety.attackers, DEC-376 (1)) the ten readings are recorded
#          and the stage passes on the freeze.
#
# THE FIT (`fit`), DEC-371's method, refused unless all four readings above pass on this
# corpus's sha256 and the two tie-order and level-hold cases of the test binary built in
# the tuner's own build directory pass (run at the stage's start):
#   --only all --freeze FREEZE    (2), DEC-376 (1): 1131 free, the 73 that do not ship and
#                                 the linear five (king_safety.attackers) frozen
#   --hold-levels                 (3), (12): the eight mobility levels held by projection
#   --tie PRE_OUT/ties/ties.txt   (13)
#   --k K                         (4): PRE_OUT/k's K, fitted once at HEAD's constants and
#                                 HEAD's margin, 275, on the filtered training rows, and held
#                                 through every margin round: no K rounds (DEC-376 (3))
#   --optimiser adam --lr 1       (5): full-batch Adam, lr 1
#   --lambda 0                    (5)
#   --epochs 20000 --report 100 --patience 20 --threads 12   (5)
#   --holdout                     (1), (5): the fixed set's qs view, early stopping on it
#   --margin 275                  (6): the build-tune tuner, whose margin the flag sets
# Converged means stopped by patience before the cap. A stop on the cap is run again at
# 80000 from the same start and read there; a stop on the cap at 80000 STOPS. Then
# tools/margin_census at the fit's vector and S122_screen.py margin-read, DEC-344 (4)'s
# fixed point: 275 passes if at most 0.5 % of rows bind and the graded set's bound rows
# hold at most 10 % of its gradient mass; otherwise the smallest multiple of 25 that
# passes, never below 275 (DEC-371 (6)), refit from the same start at the same K; a third
# round that does not settle STOPS. At the decided round: the movement of every group against the start
# (adocs/data/S126_refit.py movement), a free group every column of which is 0 at the
# candidate while one was not at HEAD STOPS (DEC-371 (7)); DEC-333 (6)'s clamp share past
# 1.0 % at the candidate's margin STOPS; the fixed set's gain at the rounded vector, by game.
# The tuner, margin_census and the test binary are frozen into FIT_OUT/bin with their
# sha256 before the first fit.
#
# THE SECOND SAMPLE IS READ FOR ONE FIT (S126_bind, the fast check over fbae561, 2026-12-04).
# The guard's checks follow the sample, not the corpus record: a sample whose sample.txt
# names seed SAMPLE_SEED is read on DEC-381 (4)'s labels only, for the fit that
# $TUNING/s126/l2/select/select.txt itself chose (SELECT_OUT may not point elsewhere), every fit
# of these labels ($TUNING/s126/l2/fit and each trial_* beside it) among that selection's
# candidates and its `files` line carrying the candidate's header and vector sha256 as they
# are; and its read record, SAMPLE_OUT/reads.txt, written by this stage beside the sample (a
# `read` line before any set is read, a `done` line with the reading's sha256 after), names
# one fit only: another fit is refused. The same fit may be read again, its earlier output
# moved aside first; the reading then says it is a re-read and the record gains the lines.
# S126_sprt.sh plays only a reading whose sha256 a `done` line carries. `guard-record` writes
# that record once from a reading taken before the stage kept one (T0's of 2026-12-04, at
# fbae561), and refuses when a record exists.
#
# THE GUARD READING (`guard`, DEC-371 (1)): the guard games split at |column 3| < 1000; K on
# them at HEAD's constants at the candidate's margin (the tuner's own split, S122's side
# reading's form); the start's and the candidate's losses by game (tools/margin_census
# --games); the gain jackknifed by game. It must be positive past 1.645 errors and agree
# with the fixed set's gain within 2.58 errors of the difference, or it STOPS. S122's side
# sample is read beside it and decides nothing. THE POPULATION, fixed before any reading
# since S126's phase 4 (DEC-379 (1)): rows not on a training position -- every row whose
# position the training corpus holds dropped by S122_screen.py sample-prep -- in every set,
# the fixed set included; the every-row figures of the three sets are read beside and
# decide nothing. Phase 3 found the first reading's sets prepared unlike one another (the
# samples less the corpus's and the fixed set's positions, the fixed set whole). The
# reading lives with the fit or trial it reads (FIT_OUT/guard) and names its candidate by
# sha256, header and candidate.txt both; adocs/data/S126_sprt.sh plays no candidate on
# another's reading. A candidate the engine cannot hold (`feasible`) is refused first.
#
# THE BUILDS. BUILD (feature_audit, the R^2 reading's library) and TUNE_BUILD (the tuner,
# margin_census, the test binary) are held to HEAD's engine as `sample` holds its datagen
# (check_build): Release, a clean stamp whose src/, tools/, tests/ and build files are
# HEAD's, HEAD's bench. DIRTY_OK=1 lets audit, k and ksr2 alone read on a -dirty build whose
# tree differs from the stamp's commit in nothing under src/ or the build files, the files
# it does differ in named in the record; never the fit.
#
# THE STOPS, each `S126-<STAGE>-STOPPED <which>` for the coordinator: the audit rule; the
# R^2 at 0.99; the epoch cap at 80000; three margin rounds; a zeroed group; the clamp share;
# the side reading. A near-collinear pair moved apart at flat gain (DEC-371 (5)) is read by
# the coordinator from movement.txt and decides by ruling; no script judges it.
#
# NOT HERE, the paste's (the step file's section 8, step 4): K re-read at the candidate
# (`kcheck`), the engine's exact score census, truncation_scan, eval_spread and
# feature_audit at the candidate, every golden by its script. Nor the density reading of
# DEC-371 (1), every qs row of the training games: unbuilt.
#
# MACHINE TIME, inferred: audit about 1 to 2 min (phase 1's 97 s at 12 threads); K about
# 40 s (phase 1's 38 s); R^2 one load and a pass, about the same; per fit 40 s to load and
# 0.30 s an epoch (S102's research pass, from S122's margin fit): a patience stop like
# S083's and S122's (4400 and 5300 epochs) 22 to 27 min, the 20000 cap 1 h 40 m, 80000
# 6 h 40 m; a margin round the same again; the guard reading minutes. Worst case, three
# rounds each run to 80000: about 25 h; DEC-155's night. A watcher's ceiling is twice the
# expected figure, `fit` 4 h unless the coordinator expects escalation.
#
# TRIAL FITS (S126's phase 3, written 2026-12-01 after the fit's two stops, before any trial
# ran). `TRIAL=<name> TRIAL_ARGS="<option> <value>" adocs/data/S126_refit.sh fit` runs this
# stage as it ran the fit, every reading before it held as the fit held them, with one tuner
# option and its value added after the fit's own (the tuner takes the last of a repeated
# option, so `--lambda 0.5` replaces the fit's `--lambda 0`), into FIT_OUT, default
# .tuning/s126/trial_<name>, starting at the margin MAIN_FIT's finished fit decided (default
# .tuning/s126/fit, 325 tonight) and never below 275; its own margin rounds, epochs,
# escalation, stops and readings are the fit's. Refused: TRIAL_ARGS without TRIAL, a name
# outside [a-z0-9_], anything but one option and its value, an option the frozen tuner's
# usage does not name, an option that sets the fit's frame (--data, --holdout, --only,
# --freeze, --tie, --hold-levels, --k, --margin, --epochs, --report, --patience,
# --threads, --out, --vector, --validation, --seed), FIT_OUT equal to MAIN_FIT, and a
# MAIN_FIT without fit.done. Every check runs before FIT_OUT is written. The step file's
# "Phase 3" has the trials proposed and the rule that selects among them
# (adocs/data/S126_phase3.py scale on the side sample, the candidate as A).
#
# THE LABELS ON DEC-381 (4)'s FILTER BRANCH (S126's restart, 2026-12-03, written before the
# stage ran). Mop-up shipped (S369's H1, b5948dd) and the corpus is not regenerated now
# (DEC-386 (5)), so every game whose result rule H would change leaves every fit and every
# reading, whole: phase 5's option L2, the rule written in the step file before it was
# applied (adocs/data/S126_l2_filter.py has it, its inputs and the counts it must
# reproduce). `l2` reads DEC-373's corpus (DEC373_OUT, the `filter` stage's output) and
# writes into CORPUS_OUT, default .tuning/s126/l2/corpus, three new files: the training
# corpus, the fixed set's qs view and S122's side sample's band rows, each less H's games;
# S122's, S083's and DEC-373's files are read and never written. H's results are read from
# two adocs/data/S126_phase5.py `games` files the caller names, POOL_GAMES (S122's root
# view, `--view root --order s331`) and SIDE_GAMES (S122's side sample, `--view qs --order
# s331`); the record copies both and names their sha256. Every stage after it reads
# CORPUS_OUT, and PRE_OUT, MAIN_FIT and FIT_OUT default under .tuning/s126/l2/, so no L2
# reading is ever written beside DEC-373's.
#
# EARLY STOPPING ON THE FIXED SET LESS H's GAMES (the coordinator's ruling r3): where
# CORPUS_OUT's record names a `holdout`, the fit's --holdout is that file, the fixed set's
# qs view less H's games, and the fixed file S122's prepared.txt records is read beside it
# at the decided round, its gain at the training K printed and written to
# gain_fixed_whole.txt, deciding nothing.
#
# A TRIAL FROM A FIT THE ENGINE CANNOT HOLD. The fit writes decided.txt (its decided round's
# margin and directory) before the feasibility check; a trial may start from a MAIN_FIT that
# finished (fit.done) or that was stopped by that check and by nothing else (decided.txt,
# and feasible.txt ending on `feasible  over: ...`), at that fit's decided margin.
#
# AFTER LANDING (DEC-376 (6)): the four readings again on the landed tree's clean builds,
# the dirty ones moved aside first, then the fit and the guard, each from the main checkout:
#
#   cd /home/max/ws/chesso && mv .tuning/s126/pre .tuning/s126/pre_phase2_dirty
#   cd /home/max/ws/chesso && BUILD=/home/max/ws/chesso/build adocs/data/S126_refit.sh audit > .tuning/s126/audit_landed.console 2>&1
#   cd /home/max/ws/chesso && TUNE_BUILD=/home/max/ws/chesso/build-tune adocs/data/S126_refit.sh k > .tuning/s126/k_landed.console 2>&1
#   cd /home/max/ws/chesso && adocs/data/S126_refit.sh ties > .tuning/s126/ties_landed.console 2>&1
#   cd /home/max/ws/chesso && BUILD=/home/max/ws/chesso/build adocs/data/S126_refit.sh ksr2 > .tuning/s126/ksr2_landed.console 2>&1
#   cd /home/max/ws/chesso && nohup setsid -w env TUNE_BUILD=/home/max/ws/chesso/build-tune adocs/data/S126_refit.sh fit > .tuning/s126/fit_console.txt 2>&1 & echo $!
#   cd /home/max/ws/chesso && nohup setsid -w env TUNE_BUILD=/home/max/ws/chesso/build-tune adocs/data/S126_refit.sh guard > .tuning/s126/guard_console.txt 2>&1 & echo $!
#
# BUILD needs src/chesso, tools/feature_audit and both engine libraries; TUNE_BUILD
# src/chesso, tools/tuner, tools/margin_census and tests/test_tuner_gradient, all built
# clean at the landed HEAD (`cmake --build <dir> -j12 --target chesso feature_audit` and
# `--target chesso tuner margin_census test_tuner_gradient`).
set -uo pipefail

# The whole body is one brace group, read before any of it runs: bash reads a script as
# it goes, and S331's measurement failed once on an edit made to its script mid-run.
{

stage="${1:-}"
CANDIDATE_ARG="${2:-}"   # `feasible`'s candidate, and no other stage's
root="$(cd "$(dirname "$0")/../.." && pwd)"
self="$root/adocs/data/S126_refit.sh"
# The main checkout, whose .tuning holds every run (DEC-235); a worktree has none.
main="$(dirname "$(git -C "$root" rev-parse --path-format=absolute --git-common-dir)")"
TUNING="${TUNING:-$main/.tuning}"
S122_POOL="$TUNING/s122/corpus"
SAMPLE_OUT="${SAMPLE_OUT:-$TUNING/s126/l2/sample}"

# DEC-387 (5): the second sample's seed; the first sample's, played 2026-12-01 and bound to the
# first candidate alone, stays reserved.
SAMPLE_SEED=2027140000
FIRST_SAMPLE_SEED=2027126000
SAMPLE_GAMES=12000
SEED="${SEED:-$SAMPLE_SEED}"     # overridable for a smoke and nothing else
GAMES="${GAMES:-$SAMPLE_GAMES}"  # overridable for a smoke and nothing else
NODES=100000
THREADS=12
QUIET=30000
LEAF=qs
CORPUS_COMMAND="datagen --out pool.tsv --leaf root,qs,pv --games 150000 --nodes 100000 --threads 12 --seed 2026500349 --quiet-limit 30000 --games-out games.tsv"
FREE_GB_FLOOR=1
# The first sample's seconds for its games (f7c703f), and HEAD's nps against that engine's (S369).
RATE_SECONDS=6280
RATE_GAMES=12000
NPS_RATIO=0.978
SETTINGS_RE='datagen: [0-9]+ games, [0-9]+ nodes per move, [0-9]+ threads, seed [0-9]+.*'
BENCH_RE='^[0-9]+ nodes [0-9]+ nps$'

# Part B's stages (phase 2): their files, all under the main checkout's .tuning.
S122_PREPARED="$TUNING/s122/prepared/prepared.txt"
DEC373_OUT="${DEC373_OUT:-$TUNING/s126/corpus}"
# DEC-381 (4)'s labels (S126's restart): every stage after `l2` reads and writes under s126/l2.
CORPUS_OUT="${CORPUS_OUT:-$TUNING/s126/l2/corpus}"
PRE_OUT="${PRE_OUT:-$TUNING/s126/l2/pre}"
# S126's phase 3: TRIAL=<name> runs the fit stage as one trial fit, TRIAL_ARGS (one tuner
# option and its value) added to the fit's command, into its own FIT_OUT, starting at the
# margin MAIN_FIT's finished fit decided; see "TRIAL FITS" above.
TRIAL="${TRIAL:-}"
TRIAL_ARGS="${TRIAL_ARGS:-}"
MAIN_FIT="${MAIN_FIT:-$TUNING/s126/l2/fit}"
if [[ -n "$TRIAL" ]]; then
  FIT_OUT="${FIT_OUT:-$TUNING/s126/l2/trial_$TRIAL}"
else
  FIT_OUT="${FIT_OUT:-$TUNING/s126/l2/fit}"
fi
# A fit's or a trial's guard reading lives with it, in FIT_OUT/guard, so no reading is ever
# read for another candidate (S126's phase 4, from phase 3's fast check); `guard` refuses a
# GUARD_OUT the caller sets anywhere else. The main fit's first reading, at s126/guard
# beside it, stays where it is, a file and a record; S126_sprt.sh reads no reading
# written before this binding (phase 4's fast check).
GUARD_ENV="${GUARD_OUT:-}"
GUARD_OUT="$FIT_OUT/guard"
# A stage's own processes: 0, the machine's, when the coordinator launches it; 19 and
# fewer threads when a reading shares the machine with a run (FIT_THREADS, below).
NICE="${NICE:-0}"

marker="S126-$(tr '[:lower:]' '[:upper:]' <<< "${stage:-none}")"
finished=0
done_note=""
reason="the stage stopped before its last check"
stopped=""
dpid=""
trap 'if [[ -n "$stopped" ]]; then echo "$marker-STOPPED $stopped"; elif (( finished )); then echo "$marker-DONE${done_note:+ $done_note}"; else echo "$marker-FAILED $reason"; fi' EXIT
trap 'reason="stopped by a signal"; [[ -n "$dpid" ]] && kill -TERM "$dpid" 2> /dev/null; exit 143' TERM INT HUP

say() { echo "$*"; }
fail() { reason="$*"; say "$*"; exit 1; }
# One of a stage's pre-registered stops: the coordinator's, before anything later.
stop() { stopped="$*"; say "STOP: $*"; exit 2; }

timeout_cmd=timeout
command -v timeout > /dev/null 2>&1 || timeout_cmd=gtimeout

# --- the seeds --------------------------------------------------------------------

# The files a seed check reads: text under 20 MB, no *.tsv*, the sample's output left out.
seed_files() {
  find "$@" -path "$SAMPLE_OUT" -prune -o -type f -size -20M ! -name '*.tsv*' -print0 2> /dev/null
}

# A script's default for NAME, from its own assignment line, `NAME=n` or
# `NAME="${NAME:-n}"`; empty when it has none.
script_default() {
  sed -nE "s/^$2=(\"\\\$\\{$2:-)?([0-9]+)(\\}\")?\$/\\2/p" "$1" | head -n 1
}

# The ranges scripts reserve that no log names, one `seed games threads source` line
# each: S122's corpus, top-up and side sample, and S331's premise.
reserved() {
  local s122="$root/adocs/data/S122_corpus.sh" s331="$root/adocs/data/S331_measure.sh"
  local games sgames threads cseed tseed sseed pline pgames pthreads pseed
  games=$(script_default "$s122" GAMES)
  sgames=$(script_default "$s122" SAMPLE_GAMES)
  threads=$(script_default "$s122" THREADS)
  cseed=$(script_default "$s122" CORPUS_SEED)
  tseed=$(script_default "$s122" TOPUP_SEED)
  sseed=$(script_default "$s122" SAMPLE_SEED)
  pline=$(grep -E '^ +GAMES=[0-9]+ NODES=[0-9]+ THREADS=[0-9]+ SEED=[0-9]+ NICE=[0-9]+$' "$s331" | head -n 1)
  pgames=$(sed -nE 's/.*GAMES=([0-9]+) .*/\1/p' <<< "$pline")
  pthreads=$(sed -nE 's/.*THREADS=([0-9]+) .*/\1/p' <<< "$pline")
  pseed=$(sed -nE 's/.*SEED=([0-9]+) .*/\1/p' <<< "$pline")
  [[ -n "$games" && -n "$sgames" && -n "$threads" && -n "$cseed" && -n "$tseed" && -n "$sseed" ]] ||
    { say "refused: $s122 gives no GAMES, SAMPLE_GAMES, THREADS, CORPUS_SEED, TOPUP_SEED and SAMPLE_SEED"; return 1; }
  [[ -n "$pgames" && -n "$pthreads" && -n "$pseed" ]] ||
    { say "refused: $s331 gives no premise GAMES, THREADS and SEED"; return 1; }
  echo "$cseed $games $threads S122_corpus.sh CORPUS_SEED"
  echo "$tseed $games $threads S122_corpus.sh TOPUP_SEED"
  echo "$sseed $sgames $threads S122_corpus.sh SAMPLE_SEED"
  echo "$pseed $pgames $pthreads S331_measure.sh premise"
  # DEC-376 (4). S352's compare runs, whose settings lines left .tuning/ with their run
  # directories after this sample was checked against them: their `command` lines in the
  # tracked record, each seed at the most games any of its runs played.
  local s352="$root/adocs/data/S352_compare.txt" lines
  lines=$(sed -nE 's/^command +datagen .*--games ([0-9]+) .*--threads ([0-9]+) --seed ([0-9]+) .*/\3 \1 \2/p' "$s352" |
          sort -k1,1n -k2,2nr | awk '!seen[$1]++')
  [[ "$(grep -c . <<< "$lines")" == 2 ]] || { say "refused: $s352 gives not the two compare seeds"; return 1; }
  while read -r pseed pgames pthreads; do
    echo "$pseed $pgames $pthreads S352_compare.txt"
  done <<< "$lines"
  # And this script's own guard games, from their log once they exist; checked against
  # any run but themselves (seeds_check).
  echo "$FIRST_SAMPLE_SEED $SAMPLE_GAMES $THREADS S126_refit.sh first sample (.tuning/s126/sample/generate.log, DEC-371 (1))"
  echo "$SAMPLE_SEED $SAMPLE_GAMES $THREADS S126_refit.sh sample (.tuning/s126/l2/sample/generate.log, DEC-387 (5))"
}

# The sample's [SEED, SEED + GAMES) and workers [SEED, SEED + THREADS) against every
# range above. Writes nothing; non-zero on any meeting or on a check that read nothing.
seeds_check() {
  local dirs=() d found logged reserve n met oseed ogames othreads source failed=0
  read -ra dirs <<< "${SEED_LOGS:-$TUNING $main/adocs/data}"
  [[ "$root" == "$main" || -n "${SEED_LOGS:-}" ]] || dirs+=("$root/adocs/data")
  for d in "${dirs[@]}"; do [[ -d "$d" ]] || { say "refused: no directory $d to read logs from"; return 1; }; done
  found=$(seed_files "${dirs[@]}" | xargs -0 -r grep -IhoE "$SETTINGS_RE" | sed -E 's/[[:space:]]+$//' | LC_ALL=C sort -u)
  [[ -n "$found" ]] || { say "refused: no datagen settings line under ${dirs[*]}, so no range was checked"; return 1; }
  grep -qE '^datagen: 150000 games, 100000 nodes per move, 12 threads, seed 2026500349, ' <<< "$found" ||
    { say "refused: S122's corpus's own settings line is not under ${dirs[*]}: SEED_LOGS misses the main checkout's .tuning"; return 1; }
  logged=$(sed -E 's/^datagen: ([0-9]+) games, [0-9]+ nodes per move, ([0-9]+) threads, seed ([0-9]+).*/\3 \1 \2/' <<< "$found" |
           sort -u -k1,1n -k2,2n -k3,3n)
  reserve=$(reserved) || { echo "$reserve"; return 1; }
  n=$(grep -c . <<< "$logged")
  say "seeds     $n runs named by datagen's settings line under ${dirs[*]}, $SAMPLE_OUT left out:"
  while read -r oseed ogames othreads; do
    say "seeds       seed $oseed, $ogames games, $othreads threads: [$oseed, $(( oseed + ogames ))), workers [$oseed, $(( oseed + othreads )))"
  done <<< "$logged"
  say "seeds     $(grep -c . <<< "$reserve") ranges reserved by a script, beside them:"
  while read -r oseed ogames othreads source; do
    say "seeds       $source: seed $oseed, $ogames games, $othreads threads: [$oseed, $(( oseed + ogames ))), workers [$oseed, $(( oseed + othreads )))"
  done <<< "$reserve"
  met=""
  while read -r oseed ogames othreads source; do
    [[ -n "$oseed" ]] || continue
    # The guard games' own reservation is not a run this run meets: it is this run.
    [[ "$source" == "S126_refit.sh sample"* && "$SEED" == "$SAMPLE_SEED" && "$GAMES" == "$SAMPLE_GAMES" ]] && continue
    (( SEED < oseed + ogames && oseed < SEED + GAMES )) && met+=" [$oseed, $(( oseed + ogames )))"
    (( SEED < oseed + othreads && oseed < SEED + THREADS )) && met+=" workers [$oseed, $(( oseed + othreads )))"
  done <<< "$logged"$'\n'"$reserve"
  if [[ -n "$met" ]]; then
    say "seeds     refused: the sample's [$SEED, $(( SEED + GAMES ))) or its workers [$SEED, $(( SEED + THREADS ))) meet$met"
    failed=1
  else
    say "seeds     sample [$SEED, $(( SEED + GAMES ))), workers [$SEED, $(( SEED + THREADS ))): meets none of the $n, nor the $(grep -c . <<< "$reserve") reserved"
  fi
  return "$failed"
}

seeds() {
  [[ "$SEED" == "$SAMPLE_SEED" && "$GAMES" == "$SAMPLE_GAMES" ]] ||
    say "seeds     SEED $SEED and GAMES $GAMES overridden, a smoke's: the run's are $SAMPLE_SEED and $SAMPLE_GAMES"
  seeds_check || fail "the seeds meet a recorded range, or no range was read"
}

# --- the engine -------------------------------------------------------------------

engine_id() {
  { printf 'uci\nquit\n' | "$timeout_cmd" -k 1 5 "$1" 2> /dev/null | sed -n 's/^id name //p' | head -1 | tr -d '\r'; } || true
}

bench_of() {
  printf 'bench\nquit\n' | "$1" 2> /dev/null | grep -E "$BENCH_RE" | tail -1 | cut -d' ' -f1
}

# HEAD's bench by tools/gate.sh's rule for a parent: the first `Bench: <n>` at or
# below it (DEC-140).
head_bench() {
  git -C "$root" log --format=%B -n 100 HEAD | grep -E '^Bench: [0-9]+$' | head -1 | cut -d' ' -f2 || true
}

# DATAGEN's engine is HEAD's, or a refusal naming why; sets engine_line, chesso_bin.
engine_line=""
chesso_bin=""
check_engine() {
  local dg="$1" build cache lib got name rest token bare head bench want
  [[ -x "$dg" ]] || { say "refused: DATAGEN '$dg' is not an executable"; return 1; }
  [[ "$(basename "$dg")" == datagen && "$(basename "$(dirname "$dg")")" == tools ]] ||
    { say "refused: $dg is not <build>/tools/datagen, so its build's engine cannot be found"; return 1; }
  build="$(dirname "$(dirname "$dg")")"
  cache="$build/CMakeCache.txt"
  lib="$build/src/libchesso_engine.a"
  chesso_bin="$build/src/chesso"
  [[ -f "$cache" && -f "$lib" && -x "$chesso_bin" ]] ||
    { say "refused: $build holds no CMakeCache.txt, src/libchesso_engine.a and src/chesso: not a build of this engine"; return 1; }
  grep -qx 'CMAKE_BUILD_TYPE:STRING=Release' "$cache" || { say "refused: $build is not configured Release"; return 1; }
  ! grep -qx 'CHESSO_TUNE:BOOL=ON' "$cache" || { say "refused: $build is the tune build (DEC-118)"; return 1; }
  [[ ! "$chesso_bin" -ot "$lib" ]] ||
    { say "refused: $chesso_bin is older than $lib, so its stamp does not describe the library datagen links; rebuild $build"; return 1; }
  [[ ! "$dg" -ot "$lib" ]] ||
    { say "refused: $dg is older than $lib, the library the stamp is in; rebuild $build"; return 1; }
  got=$(engine_id "$chesso_bin")
  [[ -n "$got" ]] || { say "refused: $chesso_bin printed no 'id name' line within 5 s of 'uci'"; return 1; }
  name="${got%% *}"
  [[ "$name" == Chesso ]] || { say "refused: $chesso_bin says 'id name $got', which is not this engine"; return 1; }
  rest="${got#"$name"}"; rest="${rest# }"; token="${rest%% *}"
  [[ -n "$token" ]] || { say "refused: $chesso_bin says 'id name $got', with no build stamp (before S212)"; return 1; }
  [[ "$got" != *" tune" ]] || { say "refused: $chesso_bin says 'id name $got': the tune build (DEC-118)"; return 1; }
  bare="${token%-dirty}"
  [[ "$bare" == "$token" ]] ||
    { say "refused: $chesso_bin says '$token': built from uncommitted tracked edits, so what it holds is unknown; rebuild $build from a clean tree"; return 1; }
  (( ${#bare} >= 7 )) || { say "refused: the stamp '$bare' is under 7 characters, too short to name a commit"; return 1; }
  git -C "$root" rev-parse --verify --quiet "$bare^{commit}" > /dev/null ||
    { say "refused: the stamp '$bare' names no commit of $root"; return 1; }
  head=$(git -C "$root" rev-parse --short HEAD) || { say "refused: git cannot read HEAD in $root"; return 1; }
  git -C "$root" diff --quiet "$bare" HEAD -- src tools CMakeLists.txt cmake ||
    { say "refused: $chesso_bin was built at $bare, whose src/, tools/ or build files are not HEAD $head's: not HEAD's engine"; return 1; }
  want=$(head_bench)
  [[ "$want" =~ ^[0-9]+$ ]] || { say "refused: no 'Bench: <n>' line in the 100 commits at or below HEAD"; return 1; }
  bench=$(bench_of "$chesso_bin")
  [[ "$bench" =~ ^[0-9]+$ ]] || { say "refused: $chesso_bin bench printed no '<nodes> nodes <nps> nps' line"; return 1; }
  [[ "$bench" == "$want" ]] ||
    { say "refused: $chesso_bin benches $bench, HEAD $head's Bench: line $want: not HEAD's engine"; return 1; }
  engine_line="id '$got', built at $bare (src/, tools/ and build files HEAD $head's), bench $bench (HEAD's Bench: $want)"
  say "engine    $engine_line"
}

# The corpus's record: its command line is CORPUS_COMMAND, and tools/datagen.cpp at the
# commit its frozen datagen was built at is HEAD's, so every option and default is the corpus's.
check_corpus_settings() {
  local log="$S122_POOL/generate.log" built command
  [[ -f "$log" && -f "$S122_POOL/datagen.built" ]] ||
    { say "refused: no $log and $S122_POOL/datagen.built, the corpus's record"; return 1; }
  command=$(sed -n 's/^command  *//p' "$log" | head -n 1)
  [[ "$command" == "$CORPUS_COMMAND" ]] ||
    { say "refused: $log's command line is '$command', not the one this script's settings are read from"; return 1; }
  built=$(cut -d, -f1 "$S122_POOL/datagen.built")
  git -C "$root" rev-parse --verify --quiet "$built^{commit}" > /dev/null ||
    { say "refused: $S122_POOL/datagen.built names '$built', no commit of $root"; return 1; }
  git -C "$root" diff --quiet "$built" HEAD -- tools/datagen.cpp ||
    { say "refused: tools/datagen.cpp differs between $built, the corpus's datagen, and HEAD: an option or default may have moved"; return 1; }
  say "corpus    $log: $command"
  say "corpus    tools/datagen.cpp at $built, the corpus's datagen, is HEAD's; since then: $(git -C "$root" log --format='%h %s' "$built"..HEAD -- tools/datagen.cpp tools/datagen_rules.hpp | paste -sd ';')"
}

enough_disk() {
  local free_gb
  free_gb=$(df --output=avail -BG "$1" | tail -n 1 | tr -dc '0-9')
  (( free_gb >= FREE_GB_FLOOR )) ||
    { say "refused: $free_gb GB free under $1, under the $FREE_GB_FLOOR GB floor (the sample needs about 115 MB)"; return 1; }
  say "disk      $free_gb GB free under $1; the sample needs about 115 MB"
}

# --- the sample -------------------------------------------------------------------

sample() {
  local dg="${DATAGEN:-}" out="$SAMPLE_OUT" log seeds_text frozen sha secs started rc rows games bad
  [[ -n "$dg" ]] || fail "refused: DATAGEN names no datagen; this stage builds nothing"
  dg="$(realpath "$dg")"
  say "S126 sample, DEC-371 (1), $(date -Is)"
  [[ "$SEED" == "$SAMPLE_SEED" && "$GAMES" == "$SAMPLE_GAMES" ]] ||
    say "sample    SEED $SEED and GAMES $GAMES overridden, a smoke's: the run's are $SAMPLE_SEED and $SAMPLE_GAMES"
  if [[ -e "$out" ]]; then
    [[ -d "$out" && -z "$(ls -A "$out")" ]] ||
      fail "refused: $out exists and is not empty; a sample is never written over or resumed"
  fi
  say "threads   $THREADS, the corpus's; nproc $(nproc 2> /dev/null || sysctl -n hw.ncpu)"
  check_corpus_settings || fail "refused: the corpus's record"
  check_engine "$dg" || fail "refused: DATAGEN's engine is not HEAD's"
  seeds_text=$(seeds_check) || { echo "$seeds_text"; fail "refused: the seeds"; }
  echo "$seeds_text"
  mkdir -p "$out" || fail "cannot make $out"
  enough_disk "$out" || fail "refused: the disk"

  frozen="$out/datagen"
  cp "$dg" "$frozen.tmp" && chmod +x "$frozen.tmp" || fail "cannot copy $dg into $out"
  sha=$(sha256sum "$frozen.tmp" | cut -d' ' -f1)
  [[ "$sha" == "$(sha256sum "$dg" | cut -d' ' -f1)" ]] || fail "the copy of $dg is not its bytes"
  echo "$sha" > "$out/datagen.sha256" && mv "$frozen.tmp" "$frozen" || fail "cannot freeze $frozen"
  cp "$self" "$out/run.sh" || fail "cannot copy this script into $out"
  [[ "$(sha256sum "$frozen" | cut -d' ' -f1)" == "$(cat "$out/datagen.sha256")" ]] ||
    fail "$frozen is not the datagen frozen"

  secs=$(awk -v g="$GAMES" -v s="$RATE_SECONDS" -v n="$RATE_GAMES" -v r="$NPS_RATIO" 'BEGIN { printf "%d", g * s / n / r + 30 }')
  say "expected  about $(( secs / 3600 )) h $(( secs % 3600 / 60 )) m for $GAMES games: the first sample, $RATE_GAMES games in $RATE_SECONDS s at f7c703f, HEAD's nps x $NPS_RATIO since mop-up (inferred)"

  log="$out/generate.log"
  started=$(date -Is)
  {
    echo "S126 sample, DEC-371 (1)"
    echo "started   $started"
    echo "head      $(git -C "$root" rev-parse HEAD), $root"
    echo "engine    $engine_line"
    echo "chesso    sha256 $(sha256sum "$chesso_bin" | cut -d' ' -f1)  $chesso_bin"
    echo "datagen   sha256 $sha  $frozen, frozen from $dg"
    echo "script    sha256 $(sha256sum "$out/run.sh" | cut -d' ' -f1), adocs/data/S126_refit.sh as it ran, copied to $out/run.sh"
    echo "invoked   DATAGEN=$dg SAMPLE_OUT=$out TUNING=$TUNING SEED=$SEED GAMES=$GAMES $self sample"
    echo "$seeds_text"
    echo "command   datagen --out pool.tsv --leaf $LEAF --games $GAMES --nodes $NODES --threads $THREADS --seed $SEED --quiet-limit $QUIET --games-out games.tsv"
  } > "$log" || fail "cannot write $log"
  say "run       $GAMES games into $out, seed $SEED, started $started; datagen's PID in $out/datagen.pid"
  ( cd "$out" && exec "$frozen" --out pool.tsv --leaf "$LEAF" --games "$GAMES" --nodes "$NODES" \
      --threads "$THREADS" --seed "$SEED" --quiet-limit "$QUIET" --games-out games.tsv ) >> "$log" 2>&1 &
  dpid=$!
  echo "$dpid" > "$out/datagen.pid"
  wait "$dpid"
  rc=$?
  dpid=""
  echo "ended     $(date -Is), exit $rc" >> "$log"
  (( rc == 0 )) || fail "datagen exited $rc; $log"
  echo "S126-SAMPLE-RUN-DONE" >> "$log"
  grep -q '^repetition: ' "$log" || fail "$log has no 'repetition:' line, datagen's closing one"

  [[ -s "$out/pool.tsv" && -s "$out/games.tsv" ]] || fail "$out holds no pool.tsv or no games.tsv"
  [[ "$(tail -c 1 "$out/pool.tsv" | wc -l)" -eq 1 ]] || fail "$out/pool.tsv does not end on a newline"
  read -r rows games bad < <(awk -F'\t' '{ if (NF != 7) bad++; seen[$5] = 1 }
      END { n = 0; for (g in seen) n++; print NR, n, bad + 0 }' "$out/pool.tsv")
  (( bad == 0 )) || fail "$out/pool.tsv has $bad rows without seven fields"
  (( games <= GAMES )) || fail "$out/pool.tsv names $games games, more than the $GAMES played"
  [[ "$(wc -l < "$out/games.tsv")" -eq "$GAMES" ]] || fail "$out/games.tsv holds $(wc -l < "$out/games.tsv") lines, not $GAMES"
  {
    echo "S126 sample $(date -Iseconds): $GAMES games, seed $SEED, datagen sha256 $sha"
    echo "pool      $rows rows, $games games, sha256 $(sha256sum "$out/pool.tsv" | cut -d' ' -f1)"
    echo "games     $(awk -F'\t' '{ r[$2]++ } END { printf "%d won by White, %d lost, %d drawn", r["1.0"], r["0.0"], r["0.5"] }' "$out/games.tsv"), sha256 $(sha256sum "$out/games.tsv" | cut -d' ' -f1)"
  } > "$out/sample.txt" || fail "cannot write $out/sample.txt"
  cat "$out/sample.txt"
  done_note="$out"
}

# --- the filter, DEC-373 (2) ----------------------------------------------------

enough_disk_for() {
  local free_gb
  free_gb=$(df --output=avail -BG "$1" | tail -n 1 | tr -dc '0-9')
  (( free_gb >= $2 )) || { say "refused: $free_gb GB free under $1, under $2 GB: $3"; return 1; }
  say "disk      $free_gb GB free under $1; $3"
}

# S122's prepared corpus less the rows of the 406 games, a new file in CORPUS_OUT;
# adocs/data/S126_filter.py says how, and refuses a CORPUS_OUT holding its outputs.
filter() {
  local out="$DEC373_OUT"
  [[ -f "$S122_PREPARED" && -f "$S122_POOL/games.tsv" ]] ||
    fail "refused: no $S122_PREPARED or $S122_POOL/games.tsv"
  mkdir -p "$out" || fail "cannot make $out"
  enough_disk_for "$out" 1 "the filtered corpus needs about 485 MB" || fail "refused: the disk"
  nice -n "$NICE" python3 "$root/adocs/data/S126_filter.py" --prepared "$S122_PREPARED" \
      --games "$S122_POOL/games.tsv" --bound "$root/adocs/data/S352_count.txt" --out "$out" ||
    fail "adocs/data/S126_filter.py refused or failed"
  done_note="$out"
}

# DEC-381 (4)'s labels: DEC-373's corpus, the fixed set's qs view and S122's side sample,
# each less the games rule H scores differently, three new files in CORPUS_OUT;
# adocs/data/S126_l2_filter.py says how, checks every input's digest and the counts phase 5
# recorded, and refuses a CORPUS_OUT holding its outputs.
l2() {
  local out="$CORPUS_OUT" pool_games="${POOL_GAMES:-}" side_games="${SIDE_GAMES:-}"
  [[ -n "$pool_games" && -f "$pool_games" && -n "$side_games" && -f "$side_games" ]] ||
    fail "refused: POOL_GAMES and SIDE_GAMES name no adocs/data/S126_phase5.py games files"
  [[ -f "$DEC373_OUT/filter.txt" && -f "$S122_PREPARED" && -f "$S122_POOL/games.tsv" && -f "$S122_SIDE/games.tsv" ]] ||
    fail "refused: no $DEC373_OUT/filter.txt, $S122_PREPARED, $S122_POOL/games.tsv or $S122_SIDE/games.tsv"
  [[ "$(real_of "$out")" != "$(real_of "$DEC373_OUT")" ]] || fail "refused: CORPUS_OUT is DEC-373's directory"
  mkdir -p "$out" || fail "cannot make $out"
  enough_disk_for "$out" 1 "the three filtered sets need about 660 MB, the two games files 30 MB" || fail "refused: the disk"
  nice -n "$NICE" python3 "$root/adocs/data/S126_l2_filter.py" --base "$DEC373_OUT/filter.txt" \
      --prepared "$S122_PREPARED" --games "$S122_POOL/games.tsv" --pool-games "$pool_games" \
      --side "$S122_SIDE/qs_inside.tsv" --side-games-tsv "$S122_SIDE/games.tsv" --side-games "$side_games" \
      --out "$out" || fail "adocs/data/S126_l2_filter.py refused or failed"
  done_note="$out"
}

# --- the readings before the fit, the fit and the guard reading -------------------

# DEC-371 (2) as DEC-376 (1) amends it: the 32 names the refit frees, as feature_audit
# takes them, and the 83 columns it freezes, as the tuner takes them -- DEC-371's 73 and
# king safety's linear five, the term king_safety.attackers, ten columns.
FREE_NAMES="material,psqt,mobility,king_safety.shield,king_safety.files,passed_pawns,pawn_structure,piece_placement.bishop_pair,piece_placement.rook_open,piece_placement.rook_half_open,piece_placement.trapped,passed_advance,passed_kings,candidate_passers,isolated_backward,isolated_files,phalanx,supported,weak_unopposed,threat_pawn,threat_piece,threat_minor,hanging_piece,hanging_pawn,threat_king,threat_push,ks_checks,ks_weak,ks_storm,ks_curve.core,ks_curve.checks,ks_curve.weak"
FREEZE="mopup,endgame_scale,outposts,space,tempo,piece_placement.bad_bishop,doubled_files,backward_ranks,ks_defenders,ks_curve.defenders,king_safety.attackers"
SHIPPED_MARGIN=275
ROUNDS=3
FIT_EPOCHS="${FIT_EPOCHS:-20000}"            # overridable under SMOKE=1 and nothing else
ESCALATE_EPOCHS="${ESCALATE_EPOCHS:-80000}"  # the same
FIT_THREADS="${FIT_THREADS:-12}"             # the fit's 12 but under SMOKE=1; a reading may share
BUILD="${BUILD:-$root/build}"                # feature_audit's and the R^2 reading's, Release
TUNE_BUILD="${TUNE_BUILD:-$root/build-tune}" # the tuner's, margin_census's and the tie test's
TASKSET_CPUS="${TASKSET_CPUS:-}"             # feature_audit takes every thread; this pins it
SMOKE="${SMOKE:-0}"
S122_SIDE="${S122_SIDE:-$TUNING/s122/sample}"
CHESS_PYTHON="${CHESS_PYTHON:-$HOME/.venv/chess/bin/python}"  # python-chess, rule H's pass (S126_phase5.py)
CORPUS="" CORPUS_SHA="" HOLDOUT="" FIXED_WHOLE=""
VIEWS=()
build_line=""
build_commit=""
dirty_names=""

sha_of() { sha256sum "$1" | cut -d' ' -f1; }
# A path with every symlink, `.` and `..` resolved and no trailing slash, whether or not it
# exists yet: two spellings of one directory compare equal only after this.
real_of() { python3 -c 'import os, sys; print(os.path.realpath(sys.argv[1]))' "$1"; }

pin() {
  if [[ -n "$TASKSET_CPUS" ]]; then taskset -c "$TASKSET_CPUS" nice -n "$NICE" "$@"; else nice -n "$NICE" "$@"; fi
}

# SMOKE=1 is a smoke's and nothing else's: its outputs only under .tuning/coord/, where it
# may run below the booked epochs and threads, on a build whose stamp is -dirty, and past
# a reading before the fit that does not pass. Without it every booked setting holds.
smoke_rules() {
  if (( SMOKE )); then
    local dir
    for dir in "$PRE_OUT" "$FIT_OUT" "$GUARD_OUT"; do
      [[ "$(real_of "$dir")" == "$(real_of "$TUNING/coord")/"* ]] || { say "refused: SMOKE=1 writes only under $TUNING/coord/, not $dir"; return 1; }
    done
    say "smoke     SMOKE=1: epochs $FIT_EPOCHS and $ESCALATE_EPOCHS, $FIT_THREADS threads, a dirty stamp and a failed reading allowed, never a run's"
  fi
}

# The filtered corpus as its record names it (DEC-373 (2)).
corpus_of() {
  local record="$CORPUS_OUT/filter.txt" want
  [[ -f "$record" ]] || { say "refused: no $record: run filter first"; return 1; }
  want=$(sed -n 's/^after .* sha256 \([0-9a-f]\{64\}\)$/\1/p' "$record")
  CORPUS="$CORPUS_OUT/corpus.tsv"
  [[ -n "$want" && -f "$CORPUS" && "$(sha_of "$CORPUS")" == "$want" ]] ||
    { say "refused: $CORPUS is not the corpus $record records"; return 1; }
  CORPUS_SHA="$want"
  say "corpus    $CORPUS, sha256 $want"
}

# The file a record names on its KEY line, `KEY <path>: <rows> rows, <games> games, sha256 <hex>`,
# as "<path><TAB><hex>": exactly one line of the record has that form, or nothing is printed
# and it returns 1. The L2 record also holds `side games <path>, <n> games, sha256 <hex>` and
# `side_in ...`, so a key alone does not name one line (S126's restart, found by the first
# real `select`: a sha256 read from every line starting `side ` was two digests).
record_file() {
  local lines
  lines=$(grep -E "^$2 +[^ ].*: [0-9]+ rows, [0-9]+ games, sha256 [0-9a-f]{64}\$" "$1" 2> /dev/null)
  [[ -n "$lines" && "$(grep -c . <<< "$lines")" == 1 ]] || return 1
  sed -E "s/^$2 +(.*): [0-9]+ rows, [0-9]+ games, sha256 ([0-9a-f]{64})\$/\1\t\2/" <<< "$lines"
}

# The fixed set's three views as S122's prepared.txt records them; it is not touched
# (DEC-373 (3)), and the qs view is the fit's --holdout.
fixed_views() {
  local v path sha
  VIEWS=()
  for v in qs root pv; do
    path=$(awk -v v="$v" '$1 == "view" && $2 == v { print $3 }' "$S122_PREPARED")
    sha=$(awk -v v="$v" '$1 == "view" && $2 == v { print $4 }' "$S122_PREPARED")
    [[ -n "$path" && -f "$path" && "$(sha_of "$path")" == "$sha" ]] ||
      { say "refused: the fixed set's $v view is not the file $S122_PREPARED records"; return 1; }
    VIEWS+=("$path")
  done
  HOLDOUT="${VIEWS[0]}"
  FIXED_WHOLE=""
  # The coordinator's ruling r3: where CORPUS_OUT's record names the fixed set's qs view less
  # H's games, early stopping reads that file, and the fixed file is read beside it.
  local record="$CORPUS_OUT/filter.txt"
  path=$(sed -n 's/^holdout  *\(.*\): [0-9]* rows, [0-9]* games, sha256 [0-9a-f]\{64\}$/\1/p' "$record" 2> /dev/null)
  sha=$(sed -n 's/^holdout  *.*, sha256 \([0-9a-f]\{64\}\)$/\1/p' "$record" 2> /dev/null)
  if [[ -n "$path$sha" ]]; then
    [[ -n "$path" && -f "$path" && "$(sha_of "$path")" == "$sha" ]] ||
      { say "refused: $record names a holdout that is not the file it records"; return 1; }
    FIXED_WHOLE="$HOLDOUT"
    HOLDOUT="$path"
    say "fixed     the three views' sha256 are $S122_PREPARED's; held out: $HOLDOUT, the qs view less H's games ($record); read beside, deciding nothing: $FIXED_WHOLE"
    return 0
  fi
  say "fixed     the three views' sha256 are $S122_PREPARED's; held out: $HOLDOUT"
}

# DIR's engine is HEAD's, the sample's check (check_engine) for a build the stages
# below read: Release, the tune build when WANT is 1 and not otherwise, its chesso's
# stamp clean at a commit whose src/, tools/, tests/ and build files are HEAD's, its
# bench HEAD's Bench: line, and each binary named no older than the trace library it
# links, nor chesso than the engine's. Sets build_line.
check_build() {
  local dir="$1" want_tune="$2" lib="$1/src/libchesso_engine_trace.a" got token bare head want bench bin
  shift 2
  [[ -f "$dir/CMakeCache.txt" && -x "$dir/src/chesso" && -f "$lib" && -f "$dir/src/libchesso_engine.a" ]] ||
    { say "refused: $dir holds no CMakeCache.txt, src/chesso and both engine libraries"; return 1; }
  grep -qx 'CMAKE_BUILD_TYPE:STRING=Release' "$dir/CMakeCache.txt" || { say "refused: $dir is not configured Release"; return 1; }
  if (( want_tune )); then
    grep -qx 'CHESSO_TUNE:BOOL=ON' "$dir/CMakeCache.txt" || { say "refused: $dir is not the tune build, which --margin needs"; return 1; }
  else
    ! grep -qx 'CHESSO_TUNE:BOOL=ON' "$dir/CMakeCache.txt" || { say "refused: $dir is the tune build"; return 1; }
  fi
  [[ ! "$dir/src/chesso" -ot "$dir/src/libchesso_engine.a" ]] || { say "refused: $dir/src/chesso is older than its library; rebuild $dir"; return 1; }
  for bin in "$@"; do
    [[ -x "$bin" ]] || { say "refused: no $bin"; return 1; }
    [[ ! "$bin" -ot "$lib" ]] || { say "refused: $bin is older than $lib; rebuild $dir"; return 1; }
  done
  got=$(engine_id "$dir/src/chesso")
  [[ "$got" == Chesso\ * ]] || { say "refused: $dir/src/chesso says 'id name $got'"; return 1; }
  token="${got#Chesso }"; token="${token%% *}"
  if (( want_tune )); then
    [[ "$got" == *" tune" ]] || { say "refused: $dir/src/chesso says 'id name $got', not the tune build"; return 1; }
  fi
  bare="${token%-dirty}"
  if [[ "$bare" != "$token" ]]; then
    if (( SMOKE )); then
      say "smoke     $dir's stamp is '$token', accepted under SMOKE=1 only"
    elif [[ "${DIRTY_OK:-0}" == 1 && " audit k ksr2 " == *" $stage "* ]]; then
      # A reading's escape, never the fit's: the tracked files the tree differs in from
      # the stamp's commit now, named in the record; under src/ or the build files none.
      dirty_names=$(git -C "$root" diff --name-only "$bare" -- src tools tests CMakeLists.txt cmake | paste -sd ' ')
      [[ -z "$(git -C "$root" diff --name-only "$bare" -- src CMakeLists.txt cmake)" ]] ||
        { say "refused: DIRTY_OK=1 and the tree's src/ or build files differ from $bare's"; return 1; }
      say "dirty     $dir's stamp is '$token', accepted under DIRTY_OK=1 for a reading: the tree differs from $bare in $dirty_names, nothing under src/ or the build files"
    else
      say "refused: $dir/src/chesso says '$token': built from uncommitted tracked edits; rebuild $dir from a clean tree"
      return 1
    fi
  fi
  git -C "$root" rev-parse --verify --quiet "$bare^{commit}" > /dev/null || { say "refused: the stamp '$bare' names no commit"; return 1; }
  head=$(git -C "$root" rev-parse --short HEAD)
  git -C "$root" diff --quiet "$bare" HEAD -- src tools tests CMakeLists.txt cmake ||
    { say "refused: $dir was built at $bare, whose src/, tools/, tests/ or build files are not HEAD $head's"; return 1; }
  want=$(head_bench)
  bench=$(bench_of "$dir/src/chesso")
  [[ "$bench" =~ ^[0-9]+$ && "$bench" == "$want" ]] || { say "refused: $dir/src/chesso benches '$bench', HEAD's Bench: line '$want'"; return 1; }
  build_commit="$bare"
  build_line="$dir: id '$got', built at $bare (sources HEAD $head's), bench $bench${dirty_names:+; DIRTY_OK, the tree then differing in $dirty_names}"
  say "build     $build_line"
}

# feature_audit over the filtered corpus with DEC-371 (2)'s free set, under the rule
# phase 1 wrote first (adocs/data/S126_audit_check.py); DEC-373 (4) reads it again here.
audit() {
  local dir="$PRE_OUT/audit" fa="$BUILD/tools/feature_audit" rc
  smoke_rules || fail "refused: SMOKE"
  corpus_of || fail "refused: the corpus"
  [[ ! -e "$dir/report.txt" ]] || fail "refused: $dir/report.txt exists; a reading is never written over"
  check_build "$BUILD" 0 "$fa" || fail "refused: the build"
  mkdir -p "$dir" || fail "cannot make $dir"
  {
    echo "S126 audit, DEC-371 (5), DEC-373 (4), $(date -Is)"
    echo "corpus    $CORPUS, sha256 $CORPUS_SHA"
    echo "build     $build_line"
    echo "audit     sha256 $(sha_of "$fa")  $fa"
    echo "command   feature_audit --data $CORPUS --free $FREE_NAMES --no-columns"
    echo "freeze    $FREEZE"
    [[ -z "$TASKSET_CPUS" ]] || echo "cpus      taskset -c $TASKSET_CPUS, nice $NICE: feature_audit runs a thread per hardware thread"
  } > "$dir/audit.log"
  cat "$dir/audit.log"
  pin "$fa" --data "$CORPUS" --free "$FREE_NAMES" --no-columns > "$dir/report.txt" 2>&1 ||
    fail "feature_audit failed; $dir/report.txt"
  python3 "$root/adocs/data/S126_audit_check.py" "$dir/report.txt" > "$dir/check.txt" 2>&1
  rc=$?
  cat "$dir/check.txt"
  grep -E '^identities: (rank over|the free set)' "$dir/report.txt"
  (( rc == 0 )) && grep -qx 'audit-check: pass' "$dir/check.txt" ||
    stop "the audit rule fails on the filtered corpus (DEC-373 (4)): $dir/check.txt"
  done_note="$dir"
}

# K at HEAD's constants on the filtered corpus's training rows, held for the fit
# (DEC-371 (4)): the refit's mask, refused first without --hold-levels as phase 1 read it.
k_stage() {
  local dir="$PRE_OUT/k" tuner="$TUNE_BUILD/tools/tuner" rc k line
  smoke_rules || fail "refused: SMOKE"
  corpus_of || fail "refused: the corpus"
  fixed_views || fail "refused: the fixed set"
  [[ ! -e "$dir/k.txt" ]] || fail "refused: $dir/k.txt exists; K is fitted once"
  check_build "$TUNE_BUILD" 1 "$tuner" || fail "refused: the build"
  mkdir -p "$dir" || fail "cannot make $dir"
  pin "$tuner" --data "$CORPUS" --holdout "$HOLDOUT" --only all --freeze "$FREEZE" \
      --margin "$SHIPPED_MARGIN" --epochs 0 --threads "$FIT_THREADS" --out "$dir/refused.hpp" > "$dir/refused.log" 2>&1
  rc=$?
  (( rc != 0 )) && grep -q -- '--hold-levels' "$dir/refused.log" && [[ ! -e "$dir/refused.hpp" ]] ||
    fail "the refit's mask without --hold-levels was not refused before the load; $dir/refused.log"
  say "refusal   without --hold-levels: exit $rc, $(head -c 160 "$dir/refused.log")..."
  {
    echo "S126 K, DEC-371 (4), DEC-373 (4), $(date -Is)"
    echo "corpus    $CORPUS, sha256 $CORPUS_SHA"
    echo "build     $build_line"
    echo "tuner     sha256 $(sha_of "$tuner")  $tuner"
    echo "command   tuner --data $CORPUS --holdout $HOLDOUT --only all --freeze $FREEZE --hold-levels --margin $SHIPPED_MARGIN --epochs 0 --threads $FIT_THREADS --out $dir/k.hpp --vector $dir/k.vector"
  } > "$dir/k.log"
  pin "$tuner" --data "$CORPUS" --holdout "$HOLDOUT" --only all --freeze "$FREEZE" --hold-levels \
      --margin "$SHIPPED_MARGIN" --epochs 0 --threads "$FIT_THREADS" --out "$dir/k.hpp" \
      --vector "$dir/k.vector" >> "$dir/k.log" 2>&1 || fail "the K run failed; $dir/k.log"
  k=$(sed -n 's/^fitted K = \([0-9.]*\)$/\1/p' "$dir/k.log")
  [[ "$k" =~ ^[0-9]+\.[0-9]+$ ]] || fail "the K run printed no K; $dir/k.log"
  for line in 'gauges held: 7 of 7' 'levels held by projection: 8 of 8'; do
    grep -q "^$line" "$dir/k.log" || fail "$dir/k.log has no '$line'"
  done
  grep -qE ', 1131 free$' "$dir/k.log" || fail "$dir/k.log does not free 1131 columns (DEC-376 (1))"
  echo "$k" > "$dir/k.txt"
  grep -E '^(engine|trace|held out|gauges held|levels held|fitted K|start:)|free$' "$dir/k.log"
  done_note="K $k, $dir"
}

# DEC-371 (13)'s list, by adocs/data/S126_ties.py over the audit's report.
ties() {
  local dir="$PRE_OUT/ties" report="$PRE_OUT/audit/report.txt"
  smoke_rules || fail "refused: SMOKE"
  [[ -f "$report" ]] || fail "refused: no $report: run audit first"
  if ! grep -qx 'audit-check: pass' "$PRE_OUT/audit/check.txt" 2> /dev/null; then
    (( SMOKE )) || fail "refused: $PRE_OUT/audit/check.txt is no pass"
    say "smoke     the audit is no pass; a smoke goes on"
  fi
  [[ ! -e "$dir/ties.txt" ]] || fail "refused: $dir/ties.txt exists; the list is written once, before the fit"
  mkdir -p "$dir" || fail "cannot make $dir"
  nice -n "$NICE" python3 "$root/adocs/data/S126_ties.py" "$report" --out "$dir/ties.txt" > "$dir/ties.log" 2>&1
  cat "$dir/ties.log"
  grep -qx 'ties: done' "$dir/ties.log" || fail "adocs/data/S126_ties.py refused; $dir/ties.log"
  echo "list      sha256 $(sha_of "$dir/ties.txt")  $dir/ties.txt" | tee -a "$dir/ties.log"
  done_note="$dir/ties.txt"
}

# DEC-371 (14)'s R^2, by adocs/data/S126_ks_r2.cpp built against BUILD's trace library.
ksr2() {
  local dir="$PRE_OUT/ksr2" bin rc
  smoke_rules || fail "refused: SMOKE"
  corpus_of || fail "refused: the corpus"
  [[ ! -e "$dir/ks_r2.txt" ]] || fail "refused: $dir/ks_r2.txt exists; a reading is never written over"
  check_build "$BUILD" 0 || fail "refused: the build"
  mkdir -p "$dir" || fail "cannot make $dir"
  bin="$dir/S126_ks_r2"
  nice -n "$NICE" g++ -O2 -DNDEBUG -std=gnu++20 -march=native -DCHESSO_TRACE -I "$root/src" -I "$root/tools" \
      "$root/adocs/data/S126_ks_r2.cpp" "$BUILD/src/libchesso_engine_trace.a" -lpthread -o "$bin" > "$dir/build.log" 2>&1 ||
    fail "adocs/data/S126_ks_r2.cpp did not build; $dir/build.log"
  {
    echo "# S126 ks R^2, $(date -Is); build $build_line; binary sha256 $(sha_of "$bin"), adocs/data/S126_ks_r2.cpp sha256 $(sha_of "$root/adocs/data/S126_ks_r2.cpp")"
    echo "# corpus sha256 $CORPUS_SHA"
    echo "# freeze $FREEZE"
  } > "$dir/ks_r2.txt"
  pin "$bin" "$CORPUS" "$FIT_THREADS" >> "$dir/ks_r2.txt" 2>&1
  rc=$?
  cat "$dir/ks_r2.txt"
  # DEC-376 (1): the bar binds a member of the five that is free. With the five frozen
  # the ten readings stay in the record and the stage passes on the freeze.
  if (( rc == 3 )) && [[ ",$FREEZE," == *",king_safety.attackers,"* || ",$FREEZE," == *",king_safety,"* ]]; then
    echo "rule      pass: the five are frozen (--freeze king_safety.attackers, DEC-376 (1)); their R^2 above is recorded and decides nothing" |
      tee -a "$dir/ks_r2.txt"
    rc=0
  fi
  (( rc == 3 )) && stop "the linear five's R^2 at or past 0.99 (DEC-371 (14)): $dir/ks_r2.txt"
  (( rc == 0 )) || fail "the R^2 reading failed; $dir/ks_r2.txt"
  done_note="$dir/ks_r2.txt"
}

# The readings the fit stands on (DEC-371 (5), (13), (14); DEC-373 (4); DEC-376), each
# bound to what it must have been read with -- this corpus, this free set and freeze list,
# this margin, this tie script's output, this R^2 source -- and to a clean build whose
# src/ and tools/ are those of TUNER_COMMIT, the commit the fit's tuner was built at.
# Every failure is named; returns 1 on any (phase 2's fast check, finding A).
reading_build() {
  local file="$1" name="$2" tuner_commit="$3" line commit
  line=$(grep -m1 -E 'build +|; build ' "$file" 2> /dev/null)
  commit=$(sed -nE 's/.*built at ([0-9a-f]{7,40}) .*/\1/p' <<< "$line" | head -n 1)
  [[ -n "$commit" ]] || { say "pre       refused: $name names no build commit"; return 1; }
  if [[ "$line" == *"-dirty"* ]]; then
    say "pre       refused: $name was read on a -dirty build ($commit-dirty): take it again on a clean one"
    return 1
  fi
  git -C "$root" diff --quiet "$commit" "$tuner_commit" -- src tools ||
    { say "pre       refused: $name was read on a build at $commit, whose src/ or tools/ differ from $tuner_commit's, the fit's tuner"; return 1; }
}

pre_check() {
  local tuner_commit="$1" ok=1 fresh verdict
  # The audit rule judged again here on the report itself, not read from the check.txt the
  # audit stage stored beside it (phase 2's second fast check): a report edited or swapped
  # since, or a rule tightened since, is judged as it is now.
  verdict=$(python3 "$root/adocs/data/S126_audit_check.py" "$PRE_OUT/audit/report.txt" 2>&1)
  if (( $? != 0 )) || ! grep -qx 'audit-check: pass' <<< "$verdict"; then
    say "pre       refused: adocs/data/S126_audit_check.py does not pass $PRE_OUT/audit/report.txt now: $(tail -n 1 <<< "$verdict")"
    ok=0
  fi
  grep -qxF "corpus    $CORPUS, sha256 $CORPUS_SHA" "$PRE_OUT/audit/audit.log" 2> /dev/null || { say "pre       refused: the audit was not read on $CORPUS as it is"; ok=0; }
  grep -qxF "command   feature_audit --data $CORPUS --free $FREE_NAMES --no-columns" "$PRE_OUT/audit/audit.log" 2> /dev/null &&
    grep -qxF "freeze    $FREEZE" "$PRE_OUT/audit/audit.log" ||
    { say "pre       refused: the audit was read with another free set or freeze list than this script's"; ok=0; }
  reading_build "$PRE_OUT/audit/audit.log" "the audit" "$tuner_commit" || ok=0
  [[ "$(cat "$PRE_OUT/k/k.txt" 2> /dev/null)" =~ ^[0-9]+\.[0-9]+$ ]] || { say "pre       refused: no K in $PRE_OUT/k/k.txt"; ok=0; }
  grep -q "corpus sha256 $CORPUS_SHA," "$PRE_OUT/k/k.log" 2> /dev/null || { say "pre       refused: K was not fitted on this corpus"; ok=0; }
  grep -qF -- "--freeze $FREEZE --hold-levels --margin $SHIPPED_MARGIN " "$PRE_OUT/k/k.log" 2> /dev/null ||
    { say "pre       refused: K was fitted with another freeze list or margin than this script's"; ok=0; }
  reading_build "$PRE_OUT/k/k.log" "K" "$tuner_commit" || ok=0
  grep -qx 'ties: done' "$PRE_OUT/ties/ties.log" 2> /dev/null && [[ -s "$PRE_OUT/ties/ties.txt" ]] || { say "pre       refused: no tie list in $PRE_OUT/ties"; ok=0; }
  # DEC-376 (2): the list is exactly every tie that ships, and the one this tie script
  # writes now from the audit's report, byte for byte.
  python3 "$root/adocs/data/S126_ties.py" --check "$PRE_OUT/ties/ties.txt" > /dev/null 2>&1 ||
    { say "pre       refused: $PRE_OUT/ties/ties.txt is not exactly the shipped ties (S126_ties.py --check)"; ok=0; }
  fresh=$(mktemp -u "${TMPDIR:-/tmp}/s126_ties.XXXXXX")
  if python3 "$root/adocs/data/S126_ties.py" "$PRE_OUT/audit/report.txt" --out "$fresh" > /dev/null 2>&1 &&
     cmp -s "$fresh" "$PRE_OUT/ties/ties.txt"; then :; else
    say "pre       refused: $PRE_OUT/ties/ties.txt is not what adocs/data/S126_ties.py writes from the audit's report now"
    ok=0
  fi
  rm -f "$fresh"
  grep -q "^# corpus sha256 $CORPUS_SHA$" "$PRE_OUT/ksr2/ks_r2.txt" 2> /dev/null &&
    grep -q '^rule      pass' "$PRE_OUT/ksr2/ks_r2.txt" || { say "pre       refused: no R^2 pass on this corpus in $PRE_OUT/ksr2/ks_r2.txt"; ok=0; }
  grep -qF "adocs/data/S126_ks_r2.cpp sha256 $(sha_of "$root/adocs/data/S126_ks_r2.cpp")" "$PRE_OUT/ksr2/ks_r2.txt" 2> /dev/null &&
    grep -qxF "# freeze $FREEZE" "$PRE_OUT/ksr2/ks_r2.txt" ||
    { say "pre       refused: the R^2 reading was taken from another adocs/data/S126_ks_r2.cpp or freeze list than this tree's"; ok=0; }
  reading_build "$PRE_OUT/ksr2/ks_r2.txt" "the R^2 reading" "$tuner_commit" || ok=0
  (( ok )) || return 1
  say "pre       the audit's pass, K $(cat "$PRE_OUT/k/k.txt"), the tie list, the R^2 pass: on sha256 $CORPUS_SHA, this free set and freeze list, clean builds at $tuner_commit's sources"
}

freeze_into() {
  cp "$1" "$2.tmp" && chmod +x "$2.tmp" && sha_of "$2.tmp" > "$2.sha256" && mv "$2.tmp" "$2" ||
    fail "cannot freeze $1 into $2"
  [[ "$(sha_of "$2")" == "$(cat "$2.sha256")" && "$(sha_of "$1")" == "$(cat "$2.sha256")" ]] ||
    fail "$2 is not $1's bytes"
}

# TRIAL and TRIAL_ARGS held to their form (phase 3): a name of lower-case letters, digits
# and underscores; one option and its value, an option the frozen tuner's usage names and
# none of those that set the fit's frame (its data, held-out set, mask, ties, K, margin,
# budget, stops, threads or outputs), so a trial changes one thing; MAIN_FIT's fit finished
# (its fit.done naming its candidate.txt), whose margin the trial starts from. Sets
# trial_words and trial_margin; with TRIAL empty, TRIAL_ARGS must be too.
trial_words=()
trial_margin=""
trial_check() {
  local tuner="$1" opt value
  if [[ -z "$TRIAL" ]]; then
    [[ -z "$TRIAL_ARGS" ]] || { say "refused: TRIAL_ARGS without TRIAL"; return 1; }
    return 0
  fi
  [[ "$TRIAL" =~ ^[a-z0-9_]+$ ]] || { say "refused: TRIAL '$TRIAL' is not a name of [a-z0-9_]"; return 1; }
  read -r -a trial_words <<< "$TRIAL_ARGS"
  (( ${#trial_words[@]} == 2 )) || { say "refused: TRIAL_ARGS '$TRIAL_ARGS' is not one option and its value"; return 1; }
  opt="${trial_words[0]}"
  value="${trial_words[1]}"
  case "$opt" in
    --data|--holdout|--only|--freeze|--tie|--hold-levels|--k|--margin|--epochs|--report|--patience|--threads|--out|--vector|--validation|--seed)
      say "refused: TRIAL_ARGS sets $opt, part of the fit's frame; a trial changes one other thing"; return 1 ;;
    --*) ;;
    *) say "refused: TRIAL_ARGS '$TRIAL_ARGS' does not start with an option"; return 1 ;;
  esac
  "$tuner" --help 2>&1 | grep -qE -- "^ +$opt( |$)" ||
    { say "refused: the frozen tuner's usage names no $opt"; return 1; }
  [[ "$value" != --* && -n "$value" ]] || { say "refused: $opt has no value"; return 1; }
  [[ "$(real_of "$FIT_OUT")" != "$(real_of "$MAIN_FIT")" ]] || { say "refused: a trial's FIT_OUT is MAIN_FIT, $MAIN_FIT"; return 1; }
  local from
  if [[ -f "$MAIN_FIT/fit.done" && -f "$MAIN_FIT/candidate.txt" ]] &&
     grep -q "candidate.txt sha256 $(sha_of "$MAIN_FIT/candidate.txt")$" "$MAIN_FIT/fit.done"; then
    from="$MAIN_FIT/candidate.txt"
  elif [[ -f "$MAIN_FIT/decided.txt" && ! -e "$MAIN_FIT/fit.done" ]] &&
       [[ "$(tail -n 1 "$MAIN_FIT/feasible.txt" 2> /dev/null)" == "feasible  over: "* ]]; then
    # S126's restart: the fit that ran was stopped by the feasibility check and by nothing
    # else, so its decided margin is the margin a trial one change from it starts at.
    from="$MAIN_FIT/decided.txt"
    say "trial     $MAIN_FIT was stopped by the engine's proofs alone ($(tail -n 1 "$MAIN_FIT/feasible.txt")); its decided margin is read from $from"
  else
    say "refused: $MAIN_FIT holds no finished fit (fit.done naming its candidate.txt) and no fit stopped by the feasibility check alone (decided.txt, feasible.txt over)"
    return 1
  fi
  trial_margin=$(sed -n 's/^margin  *\([0-9]*\)$/\1/p' "$from")
  [[ "$trial_margin" =~ ^[0-9]+$ ]] && (( trial_margin >= SHIPPED_MARGIN )) ||
    { say "refused: $from names no margin of $SHIPPED_MARGIN or more"; return 1; }
  say "trial     $TRIAL: $opt $value, from $MAIN_FIT's margin $trial_margin, into $FIT_OUT"
}

# One fit into DIR at margin M, K, EPOCHS: DEC-371 (2) to (5), (12), (13).
run_fit() {
  local dir="$1" m="$2" k="$3" epochs="$4"
  mkdir -p "$dir" || fail "cannot make $dir"
  echo "command   tuner --data $CORPUS --holdout $HOLDOUT --only all --freeze $FREEZE --hold-levels --tie $TIES --k $k --margin $m --optimiser adam --lr 1 --lambda 0 --epochs $epochs --report 100 --patience 20 --threads $FIT_THREADS --out $dir/fit.hpp --vector $dir/fit.vector${TRIAL_ARGS:+ $TRIAL_ARGS}" | tee "$dir/command.txt"
  [[ "$(sha_of "$FIT_OUT/bin/tuner")" == "$(cat "$FIT_OUT/bin/tuner.sha256")" ]] || fail "the frozen tuner changed"
  # The tuner's own lines into the console as they come, the fit's log beside them: the
  # start's losses, every report's (each new best marked `*`), the stop and the best.
  pin "$FIT_OUT/bin/tuner" --data "$CORPUS" --holdout "$HOLDOUT" --only all --freeze "$FREEZE" --hold-levels \
      --tie "$TIES" --k "$k" --margin "$m" --optimiser adam --lr 1 --lambda 0 --epochs "$epochs" \
      --report 100 --patience 20 --threads "$FIT_THREADS" --out "$dir/fit.hpp" --vector "$dir/fit.vector" \
      "${trial_words[@]}" 2>&1 | tee "$dir/fit.log" | grep --line-buffered -E '^(fitted K|start:|epoch |no improvement|best:|WARNING)'
  (( PIPESTATUS[0] == 0 )) || fail "the fit failed; $dir/fit.log"
  grep -q '^levels held by projection: 8 of 8' "$dir/fit.log" && grep -q '^gauges held: 7 of 7' "$dir/fit.log" ||
    fail "$dir/fit.log does not hold the 7 gauges and the 8 levels"
  python3 "$root/adocs/data/S126_refit.py" fit-read "$dir/fit.log" | tee "$dir/read.txt" || fail "the fit's log is unreadable"
}

fit() {
  local out="$FIT_OUT" bin="$FIT_OUT/bin" tb="$TUNE_BUILD" k0 k m round=1 dir decided verdict next secs
  smoke_rules || fail "refused: SMOKE"
  if (( ! SMOKE )); then
    [[ "$FIT_EPOCHS" == 20000 && "$ESCALATE_EPOCHS" == 80000 && "$FIT_THREADS" == 12 ]] ||
      fail "refused: FIT_EPOCHS, ESCALATE_EPOCHS or FIT_THREADS overridden outside a smoke (DEC-371 (5): 20000, 80000, 12)"
  fi
  if [[ -e "$out" ]]; then
    [[ -d "$out" && -z "$(ls -A "$out")" ]] || fail "refused: $out exists and is not empty; a fit is never written over or resumed"
  fi
  corpus_of || fail "refused: the corpus"
  fixed_views || fail "refused: the fixed set"
  check_build "$tb" 1 "$tb/tools/tuner" "$tb/tools/margin_census" "$tb/tests/test_tuner_gradient" ||
    fail "refused: the build"
  if ! pre_check "$build_commit"; then
    (( SMOKE )) || fail "refused: a reading before the fit is missing, stale or does not pass (DEC-371 (5), (13), (14); DEC-373 (4); DEC-376)"
    say "smoke     a reading before the fit does not pass; a smoke goes on"
  fi
  # Before anything is written, so a refused trial leaves no FIT_OUT behind.
  trial_check "$tb/tools/tuner" || fail "refused: the trial (TRIAL, TRIAL_ARGS)"
  # DEC-380: the feasibility check must run, and pass HEAD's own constants, before an
  # hour of fitting depends on it.
  feasible_check "$PRE_OUT/k/k.hpp" > "${TMPDIR:-/tmp}/s126_feasible_head.$$" 2>&1 ||
    { cat "${TMPDIR:-/tmp}/s126_feasible_head.$$"; rm -f "${TMPDIR:-/tmp}/s126_feasible_head.$$"
      fail "refused: the feasibility check does not pass HEAD's own constants ($PRE_OUT/k/k.hpp)"; }
  rm -f "${TMPDIR:-/tmp}/s126_feasible_head.$$"
  say "feasible  HEAD's constants pass every proof; the candidate is checked before candidate.txt"
  k0=$(cat "$PRE_OUT/k/k.txt")
  TIES="$PRE_OUT/ties/ties.txt"
  mkdir -p "$bin" || fail "cannot make $bin"
  enough_disk_for "$out" 1 "a fit writes logs, two headers and two vectors a round, a few MB" || fail "refused: the disk"
  freeze_into "$tb/tools/tuner" "$bin/tuner"
  freeze_into "$tb/tools/margin_census" "$bin/margin_census"
  freeze_into "$tb/tests/test_tuner_gradient" "$bin/test_tuner_gradient"

  # The order of the ties and the hold, and the hold itself, read by the test binary the
  # tuner's own tree built (phase 1's fast check, finding (a)): both cases, run here.
  ( cd "$root" && nice -n "$NICE" "$bin/test_tuner_gradient" \
      "--test-case=the fit copies the ties before it holds the levels,the fit holds the eight mobility levels still under --hold-levels" ) \
      > "$out/tie_order.txt" 2>&1 || fail "the tie order or the hold reads red; $out/tie_order.txt"
  grep -qE 'test cases: +2 \| +2 passed' "$out/tie_order.txt" || fail "the two cases did not both run and pass; $out/tie_order.txt"
  say "tie order $(grep -E 'test cases:' "$out/tie_order.txt")"

  secs=$(( 40 + FIT_EPOCHS * 30 / 100 ))
  {
    echo "S126 fit, DEC-371, $(date -Is)"
    echo "head      $(git -C "$root" rev-parse HEAD), $root"
    echo "build     $build_line"
    echo "tuner     sha256 $(cat "$bin/tuner.sha256"), frozen from $tb/tools/tuner"
    echo "census    sha256 $(cat "$bin/margin_census.sha256"), frozen from $tb/tools/margin_census"
    echo "test      sha256 $(cat "$bin/test_tuner_gradient.sha256"), frozen from $tb/tests/test_tuner_gradient"
    echo "corpus    $CORPUS, sha256 $CORPUS_SHA"
    echo "held out  $HOLDOUT, sha256 $(sha_of "$HOLDOUT")"
    [[ -z "$FIXED_WHOLE" ]] || echo "beside    $FIXED_WHOLE, sha256 $(sha_of "$FIXED_WHOLE"): the fixed file, read at the decided round, deciding nothing (r3)"
    echo "K         $k0, fitted once at HEAD's constants at $SHIPPED_MARGIN ($PRE_OUT/k), held (DEC-371 (4))"
    echo "ties      $TIES, sha256 $(sha_of "$TIES")"
    echo "expected  per fit about 40 s to load and fit K, 0.30 s an epoch: patience stops like S083's and S122's (4400 and 5300 epochs) 22 to 27 min; the cap $FIT_EPOCHS about $(( secs / 3600 )) h $(( secs % 3600 / 60 )) m; $ESCALATE_EPOCHS about $(( (40 + ESCALATE_EPOCHS * 30 / 100) / 3600 )) h; each margin round the same again (inferred)"
  } | tee "$out/fit.txt"

  m=$SHIPPED_MARGIN
  # A trial is one change from the fit that ran: it starts at the margin that fit decided,
  # and the fixed point runs on from there, never below what ships (DEC-371 (6)).
  if [[ -n "$TRIAL" ]]; then
    m=$trial_margin
    echo "trial     $TRIAL: TRIAL_ARGS '$TRIAL_ARGS' added to the fit's command; from $MAIN_FIT's margin $m" | tee -a "$out/fit.txt"
  fi
  while :; do
    dir="$out/r${round}_m$m"
    mkdir -p "$dir" || fail "cannot make $dir"
    # DEC-371 (4), DEC-376 (3): K fitted once, at HEAD's constants and margin, held through
    # every round; a later round re-reads only the margin's own readings.
    k=$k0
    echo "round     $round at margin $m, K $k" | tee -a "$out/fit.txt"
    run_fit "$dir/e$FIT_EPOCHS" "$m" "$k" "$FIT_EPOCHS"
    decided="$dir/e$FIT_EPOCHS"
    if grep -q 'stopped cap' "$decided/read.txt"; then
      say "cap       the fit stopped on its $FIT_EPOCHS-epoch cap; again at $ESCALATE_EPOCHS from the same start (DEC-371 (5))"
      run_fit "$dir/e$ESCALATE_EPOCHS" "$m" "$k" "$ESCALATE_EPOCHS"
      decided="$dir/e$ESCALATE_EPOCHS"
      grep -q 'stopped cap' "$decided/read.txt" && stop "the epoch cap at $ESCALATE_EPOCHS (DEC-371 (5)): $decided"
    fi
    pin "$bin/margin_census" --data "$CORPUS" --vector "$decided/fit.vector" --also "$m" --threads "$FIT_THREADS" \
        > "$decided/census.txt" 2>&1 || fail "margin_census failed; $decided/census.txt"
    verdict=$(python3 "$root/adocs/data/S122_screen.py" margin-read "$decided/census.txt" --round "$round" \
                --margin "$m" --out "$out/rounds.txt" | tail -n 1) || fail "the margin read failed"
    echo "margin    $verdict" | tee -a "$out/fit.txt"
    case "$verdict" in
      MARGIN\ *) break ;;
      NEXT\ *)
        next=${verdict#NEXT }
        # DEC-371 (6): the refit never lowers the margin below what ships.
        (( next < SHIPPED_MARGIN )) && next=$SHIPPED_MARGIN
        round=$(( round + 1 ))
        (( round <= ROUNDS )) || stop "three margin rounds (DEC-371 (6)): $verdict"
        m=$next ;;
      *) stop "three margin rounds (DEC-371 (6)): $verdict" ;;
    esac
  done

  # The candidate's readings (DEC-371 (6), (7)).
  python3 "$root/adocs/data/S126_refit.py" movement "$PRE_OUT/k/k.hpp" "$decided/fit.hpp" > "$out/movement.txt" ||
    fail "the movement reading failed; $out/movement.txt"
  cat "$out/movement.txt"
  python3 "$root/adocs/data/S122_screen.py" clamp "$decided/census.txt" --margin "$m" > "$out/clamp.txt" ||
    fail "the clamp reading failed"
  cat "$out/clamp.txt"
  pin "$bin/margin_census" --data "$HOLDOUT" --vector "$PRE_OUT/k/k.vector" --k "$k" --loss-margin "$m" \
      --games "$out/fixed_start.txt" --threads "$FIT_THREADS" > "$out/fixed_start.log" 2>&1 || fail "the fixed set's start census failed"
  pin "$bin/margin_census" --data "$HOLDOUT" --vector "$decided/fit.vector" --k "$k" --loss-margin "$m" \
      --games "$out/fixed_candidate.txt" --threads "$FIT_THREADS" > "$out/fixed_candidate.log" 2>&1 || fail "the fixed set's candidate census failed"
  python3 "$root/adocs/data/S126_refit.py" gain fixed "$out/fixed_start.txt" "$out/fixed_candidate.txt" > "$out/gain_fixed.txt" ||
    fail "the fixed set's gain is unreadable"
  echo "fixed     at the training K $k: $(cat "$out/gain_fixed.txt")"
  # r3: the fixed file whole, beside the view early stopping read; it decides nothing.
  if [[ -n "$FIXED_WHOLE" ]]; then
    pin "$bin/margin_census" --data "$FIXED_WHOLE" --vector "$PRE_OUT/k/k.vector" --k "$k" --loss-margin "$m" \
        --games "$out/fixed_whole_start.txt" --threads "$FIT_THREADS" > "$out/fixed_whole_start.log" 2>&1 ||
      fail "the whole fixed file's start census failed"
    pin "$bin/margin_census" --data "$FIXED_WHOLE" --vector "$decided/fit.vector" --k "$k" --loss-margin "$m" \
        --games "$out/fixed_whole_candidate.txt" --threads "$FIT_THREADS" > "$out/fixed_whole_candidate.log" 2>&1 ||
      fail "the whole fixed file's candidate census failed"
    python3 "$root/adocs/data/S126_refit.py" gain fixed_whole "$out/fixed_whole_start.txt" "$out/fixed_whole_candidate.txt" \
        > "$out/gain_fixed_whole.txt" || fail "the whole fixed file's gain is unreadable"
    echo "beside    the whole fixed file at the training K $k, deciding nothing: $(cat "$out/gain_fixed_whole.txt")"
  fi
  grep -q '^STOP zeroed ' "$out/movement.txt" && stop "a zeroed group (DEC-371 (7)): $(grep '^STOP zeroed ' "$out/movement.txt" | paste -sd ';')"
  grep -q '^STOP frozen moved ' "$out/movement.txt" && fail "a frozen group moved: $(grep '^STOP frozen' "$out/movement.txt" | paste -sd ';')"
  grep -q '^STOP' "$out/clamp.txt" && stop "the clamp share past 1.0 % at margin $m (DEC-333 (6))"
  # The decided round, written before the feasibility check, so a trial one change from this
  # fit can start at its margin even when the engine cannot hold its candidate.
  {
    echo "margin    $m"
    echo "round     $round"
    echo "decided   $decided"
    echo "K         $k"
  } > "$out/decided.txt"
  # DEC-380: what the engine can hold is part of the fit. A candidate past one of the
  # engine's overflow proofs stops here, with no candidate.txt and no fit.done.
  feasible_check "$decided/fit.hpp" > "$out/feasible.txt" 2>&1
  case $? in
    0) say "feasible  pass: the engine holds the candidate ($out/feasible.txt)" ;;
    2) grep -E '^(bound|bounds:|compile|feasible) ' "$out/feasible.txt"
       stop "the engine cannot hold the candidate: $feasible_verdict ($out/feasible.txt)" ;;
    *) cat "$out/feasible.txt"; fail "the feasibility check is broken; $out/feasible.txt" ;;
  esac
  # Written only past every check (phase 2's fast check, finding D): `guard` reads a fit
  # through these two files and refuses one without fit.done.
  {
    echo "candidate $decided/fit.hpp, sha256 $(sha_of "$decided/fit.hpp")"
    echo "vector    $decided/fit.vector, sha256 $(sha_of "$decided/fit.vector")"
    echo "margin    $m"
    echo "K         $k"
    echo "rounds    $round"
    cat "$decided/read.txt"
    cat "$out/gain_fixed.txt"
  } | tee "$out/candidate.txt"
  echo "S126-FIT-DONE $(date -Is), candidate.txt sha256 $(sha_of "$out/candidate.txt")" > "$out/fit.done"
  done_note="$out (candidate $decided/fit.hpp, margin $m)"
}

# The readings before the fit held to their inputs, as `fit` holds them, and nothing else:
# a refusal names the reading. Strict even under SMOKE, so a smoke shows each refusal.
precheck() {
  smoke_rules || fail "refused: SMOKE"
  corpus_of || fail "refused: the corpus"
  check_build "$TUNE_BUILD" 1 "$TUNE_BUILD/tools/tuner" || fail "refused: the build"
  pre_check "$build_commit" || fail "refused: a reading before the fit is missing, stale or does not pass"
  done_note="$PRE_OUT"
}

# A set restricted to DEC-379 (1)'s population: S122_screen.py sample-prep against the
# training corpus alone, every row on a position corpus.tsv holds dropped, into
# DIR/sample.tsv. The fixed set goes through it as the samples do; the corpus was prepared
# without the fixed set's positions, so it is expected to keep every row, and the count it
# prints is the record. Then each set's K at HEAD's constants at the candidate's margin
# and the start's and the candidate's losses by game, the samples' raw rows beside.
prepare_sample() {
  local dir="$1" inside="$2"
  mkdir -p "$dir" || fail "cannot make $dir"
  pin python3 "$root/adocs/data/S122_screen.py" sample-prep "$inside" --exclude "$CORPUS" \
      --out "$dir/sample.tsv" > "$dir/prep.txt" 2>&1 ||
    stop "sample-prep refused $inside (DEC-345 (5)): $dir/prep.txt"
  cat "$dir/prep.txt"
}

# "<kept> of <rows>" from a prep.txt and the file it read.
kept_of() {
  local kept
  kept=$(sed -n 's/^sample-prep: [0-9]* games, \([0-9]*\) rows kept, .*/\1/p' "$1")
  echo "$kept of $(grep -c . "$2")"
}

# DATA's K at HEAD's constants at margin M (a zero-epoch run, the tuner's own split by
# game: S122's side reading's probe), then the start's and the candidate's losses on it
# by game at that K, and the gain, into DIR.
read_sample() {
  local dir="$1" name="$2" m="$3" cand="$4" data="${5:-$1/sample.tsv}" k
  mkdir -p "$dir" || fail "cannot make $dir"
  pin "$FIT_OUT/bin/tuner" --data "$data" --out "$dir/k.hpp" --margin "$m" --epochs 0 --only material \
      --threads "$FIT_THREADS" > "$dir/k.log" 2>&1 || fail "the K probe on $data failed"
  k=$(sed -n 's/^fitted K = \([0-9.]*\)$/\1/p' "$dir/k.log")
  [[ "$k" =~ ^[0-9]+\.[0-9]+$ ]] || fail "no K on $data"
  echo "$k" > "$dir/k.txt"
  pin "$FIT_OUT/bin/margin_census" --data "$data" --vector "$PRE_OUT/k/k.vector" --k "$k" \
      --loss-margin "$m" --games "$dir/start.txt" --threads "$FIT_THREADS" > "$dir/start.log" 2>&1 || fail "census failed"
  pin "$FIT_OUT/bin/margin_census" --data "$data" --vector "$cand" --k "$k" \
      --loss-margin "$m" --games "$dir/candidate.txt" --threads "$FIT_THREADS" > "$dir/candidate.log" 2>&1 || fail "census failed"
  python3 "$root/adocs/data/S126_refit.py" gain "$name" "$dir/start.txt" "$dir/candidate.txt" > "$dir/gain.txt" ||
    fail "the $name gain is unreadable"
  say "$name     K $k: $(cat "$dir/gain.txt")"
}

guard() {
  local out="$GUARD_OUT" m cand want header rc from k_train l2=0 second=0 guard_set side_set h_line="" chosen
  local chosen_name reads reread="" d
  smoke_rules || fail "refused: SMOKE"
  if [[ -n "$GUARD_ENV" && "$(real_of "$GUARD_ENV")" != "$(real_of "$GUARD_OUT")" ]]; then
    fail "refused: GUARD_OUT is $GUARD_ENV; a reading lives with its fit, in $GUARD_OUT"
  fi
  [[ -x "$FIT_OUT/bin/tuner" && "$(sha_of "$FIT_OUT/bin/tuner")" == "$(cat "$FIT_OUT/bin/tuner.sha256")" ]] ||
    fail "refused: $FIT_OUT/bin/tuner is not the fit's frozen tuner"
  corpus_of || fail "refused: the corpus"
  fixed_views || fail "refused: the fixed set"
  # DEC-381 (4)'s labels: the corpus's record names the fixed set less H's games.
  [[ -n "$FIXED_WHOLE" ]] && l2=1
  [[ -f "$FIT_OUT/gain_fixed.txt" ]] || fail "refused: $FIT_OUT holds no gain_fixed.txt: the fit did not reach its readings"
  if [[ -f "$FIT_OUT/candidate.txt" && -f "$FIT_OUT/fit.done" ]]; then
    grep -q "candidate.txt sha256 $(sha_of "$FIT_OUT/candidate.txt")$" "$FIT_OUT/fit.done" ||
      fail "refused: $FIT_OUT/candidate.txt is not the one fit.done records"
    from="$FIT_OUT/candidate.txt"
    m=$(sed -n 's/^margin  *\([0-9]*\)$/\1/p' "$from")
    cand=$(sed -n 's/^vector  *\(.*\), sha256 .*/\1/p' "$from")
    want=$(sed -n 's/^vector  *.*, sha256 \([0-9a-f]*\)$/\1/p' "$from")
    [[ "$m" =~ ^[0-9]+$ && -f "$cand" && "$(sha_of "$cand")" == "$want" ]] || fail "refused: $from names no margin and vector as they are"
    header=$(feasible_header "$FIT_OUT") || fail "refused: $header"
  elif (( l2 )) && [[ -f "$FIT_OUT/decided.txt" && ! -e "$FIT_OUT/fit.done" ]] &&
       [[ "$(tail -n 1 "$FIT_OUT/feasible.txt" 2> /dev/null)" == "feasible  over: "* ]]; then
    # DEC-387 (4): a fit the engine's proofs stopped is re-read against the room a later
    # proof (S368) gives, without a new fit; the feasibility check below decides.
    from="$FIT_OUT/decided.txt"
    m=$(sed -n 's/^margin  *\([0-9]*\)$/\1/p' "$from")
    cand="$(sed -n 's/^decided  *//p' "$from")/fit.vector"
    header="$(sed -n 's/^decided  *//p' "$from")/fit.hpp"
    [[ "$m" =~ ^[0-9]+$ && -f "$cand" && -f "$header" ]] || fail "refused: $from names no margin, vector and header"
    say "guard     $FIT_OUT was stopped by the engine's proofs as they stood ($(tail -n 1 "$FIT_OUT/feasible.txt")); read from $from"
  else
    fail "refused: $FIT_OUT holds no fit.done, and no fit the feasibility check alone stopped on DEC-381 (4)'s labels"
  fi
  k_train=$(sed -n 's/^K  *//p' "$from")
  [[ "$k_train" =~ ^[0-9]+\.[0-9]+$ ]] || fail "refused: $from names no K"
  # DEC-380: no guard for a candidate the engine cannot be built with, by FEASIBLE_TREE's
  # proofs (DEC-387 (4)).
  feasible_in_tree "$header" > "${TMPDIR:-/tmp}/s126_guard_feasible.$$" 2>&1
  rc=$?
  grep -E '^(bounds:|feasible )' "${TMPDIR:-/tmp}/s126_guard_feasible.$$"
  rm -f "${TMPDIR:-/tmp}/s126_guard_feasible.$$"
  (( rc == 0 )) || fail "refused: the engine cannot hold $header, or the check broke (run the feasible stage on it)"
  grep -qx 'S126-SAMPLE-RUN-DONE' "$SAMPLE_OUT/generate.log" 2> /dev/null && [[ -f "$SAMPLE_OUT/sample.txt" ]] ||
    fail "refused: $SAMPLE_OUT holds no finished sample"
  want=$(sed -n 's/^pool .*, sha256 \([0-9a-f]\{64\}\)$/\1/p' "$SAMPLE_OUT/sample.txt")
  [[ "$(sha_of "$SAMPLE_OUT/pool.tsv")" == "$want" ]] || fail "refused: $SAMPLE_OUT/pool.tsv is not the pool sample.txt records"
  # The checks follow the SAMPLE (S126_bind, the fast check over fbae561): a sample of seed
  # SAMPLE_SEED is the second guard sample, read on DEC-381 (4)'s labels only, for the fit
  # that .tuning/s126/l2/select/select.txt chose and no other, once (its read record).
  grep -qE "^S126 sample .*: [0-9]+ games, seed $SAMPLE_SEED, " "$SAMPLE_OUT/sample.txt" && second=1
  if (( second && ! l2 )); then
    fail "refused: $SAMPLE_OUT is the second guard sample (seed $SAMPLE_SEED), read on DEC-381 (4)'s labels only, and $CORPUS_OUT/filter.txt names no holdout"
  fi
  if (( l2 && ! second )); then
    # DEC-387 (5): the first sample stays bound to the first candidate alone.
    fail "refused: $SAMPLE_OUT/sample.txt is not the sample of seed $SAMPLE_SEED (DEC-387 (5))"
  fi
  if (( second )); then
    want=$(sed -n 's/^games .*, sha256 \([0-9a-f]\{64\}\)$/\1/p' "$SAMPLE_OUT/sample.txt")
    [[ -f "$SAMPLE_OUT/games.tsv" && -n "$want" && "$(sha_of "$SAMPLE_OUT/games.tsv")" == "$want" ]] ||
      fail "refused: $SAMPLE_OUT/games.tsv, which rule H's pass reads, is not the games file sample.txt records"
    # DEC-380 (4), DEC-387 (5): the selection is .tuning/s126/l2/select itself, not one made
    # elsewhere; it chose this fit; every fit of these labels was among its candidates; and
    # its files line carries this candidate's header and vector as they are.
    [[ "$(real_of "$SELECT_OUT")" == "$(real_of "$TUNING/s126/l2/select")" ]] ||
      fail "refused: the second sample is read for the fit $TUNING/s126/l2/select/select.txt chose, and SELECT_OUT is $SELECT_OUT"
    chosen=$(sed -n 's/^chosen  *[^ ]* (\(.*\)), gain .*/\1/p' "$SELECT_OUT/select.txt" 2> /dev/null)
    chosen_name=$(sed -n 's/^chosen  *\([^ ]*\) (.*), gain .*/\1/p' "$SELECT_OUT/select.txt" 2> /dev/null)
    [[ -n "$chosen" && "$(real_of "$chosen")" == "$(real_of "$FIT_OUT")" ]] ||
      fail "refused: $SELECT_OUT/select.txt chooses '${chosen:-nothing}', not $FIT_OUT: the second sample is read for the chosen candidate alone (DEC-380 (4), DEC-387 (5))"
    for d in "$TUNING/s126/l2/fit" "$TUNING/s126/l2"/trial_*; do
      [[ -f "$d/decided.txt" || -f "$d/fit.done" ]] || continue
      grep -qE "^candidate +[^ ]+ \($(real_of "$d")[,)]" "$SELECT_OUT/select.txt" ||
        fail "refused: $SELECT_OUT/select.txt did not read $d, a fit of these labels, among its candidates"
    done
    grep -qE "^files +$chosen_name: header .*, sha256 $(sha_of "$header"); vector .*, sha256 $(sha_of "$cand")\$" "$SELECT_OUT/select.txt" ||
      fail "refused: $SELECT_OUT/select.txt's files line for $chosen_name does not carry $header's and $cand's sha256 as they are"
    # The read record beside the sample: read for one fit only. The same fit may be read
    # again, the earlier output moved aside first; the reading then says it is a re-read.
    reads="$SAMPLE_OUT/reads.txt"
    if [[ -f "$reads" ]]; then
      while read -r d; do
        [[ "$(real_of "$d")" == "$(real_of "$FIT_OUT")" ]] ||
          fail "refused: $reads records the second sample read for $d: it is read for one fit only"
      done < <(sed -nE 's/^(read|done) +[^ ]+ +fit (.*) +(selection|reading) .*/\2/p' "$reads" | sort -u)
      reread="re-read   this sample was read for this fit before, $reads: $(grep -cE '^read ' "$reads") read(s), the first $(sed -nE '0,/^read /s/^read +([^ ]+) .*/\1/p' "$reads")"
      say "guard     $reread"
    fi
    IFS=$'\t' read -r side_set want < <(record_file "$CORPUS_OUT/filter.txt" side)
    [[ -n "$side_set" && -f "$side_set" && "$(sha_of "$side_set")" == "$want" ]] ||
      fail "refused: $CORPUS_OUT/filter.txt names no side sample less H's games as it is"
    "$CHESS_PYTHON" -c 'import chess' 2> /dev/null || fail "refused: $CHESS_PYTHON has no python-chess, which rule H's pass needs"
  else
    side_set="$S122_SIDE/qs_inside.tsv"
    [[ "$(sha_of "$side_set")" == "$(cat "$S122_SIDE/qs_inside.tsv.done")" ]] ||
      fail "refused: $side_set is not the file its stage wrote"
  fi
  if [[ -e "$out" ]]; then
    [[ -d "$out" && -z "$(ls -A "$out")" ]] || fail "refused: $out exists and is not empty; a reading is never written over"
  fi
  mkdir -p "$out/guard" || fail "cannot make $out/guard"
  if (( second )); then
    [[ -f "$reads" ]] || echo "S126 guard reads of $(real_of "$SAMPLE_OUT"), seed $SAMPLE_SEED (DEC-387 (5)): read for one fit only; written by adocs/data/S126_refit.sh guard" > "$reads"
    echo "read      $(date -Is)  fit $(real_of "$FIT_OUT")  selection $(real_of "$SELECT_OUT/select.txt") sha256 $(sha_of "$SELECT_OUT/select.txt")  started" >> "$reads" ||
      fail "cannot write $reads"
  fi
  # S122_screen.sh sample_run's split of a pool into the recipe's band and the rest.
  awk -F'\t' -v d="$out/guard" '{ v = $3; if (v < 0) v = -v; print > (d "/qs_" ((v < 1000) ? "inside" : "past") ".tsv") }' \
      "$SAMPLE_OUT/pool.tsv" || fail "the split failed"
  say "guard     $(wc -l < "$out/guard/qs_inside.tsv") rows under |column 3| 1000 of $(wc -l < "$SAMPLE_OUT/pool.tsv")"
  guard_set="$out/guard/qs_inside.tsv"
  if (( l2 )); then
    # DEC-381 (4), DEC-387 (5): the guard games drop their own H games. Rule H read from the
    # games' own qs rows in HEAD's datagen's order (adocs/data/S126_phase5.py, `games --view qs
    # --order s352`); the tables are not read for it, so the pass gets an empty cache.
    : > "$out/guard/no_tables.tsv"
    pin "$CHESS_PYTHON" "$root/adocs/data/S126_phase5.py" games --view qs --data "$SAMPLE_OUT/pool.tsv" \
        --games "$SAMPLE_OUT/games.tsv" --order s352 --cache "$out/guard/no_tables.tsv" --out "$out/guard/h.games" \
        > "$out/guard/h.log" 2>&1 || fail "rule H's pass on the guard games failed; $out/guard/h.log"
    pin python3 "$root/adocs/data/S126_l2_sample.py" --data "$out/guard/qs_inside.tsv" --games "$SAMPLE_OUT/games.tsv" \
        --h-games "$out/guard/h.games" --out "$out/guard/qs_inside_l2.tsv" > "$out/guard/l2.txt" 2>&1 ||
      { cat "$out/guard/l2.txt"; fail "the guard games' H filter refused or failed"; }
    cat "$out/guard/l2.txt"
    guard_set="$out/guard/qs_inside_l2.tsv"
    h_line="less each set's own H games (DEC-381 (4), DEC-387 (5)): guard $(sed -n 's/^l2-sample: H scores \([0-9]* of [0-9]*\) games.*/\1/p' "$out/guard/l2.txt") games ($out/guard/l2.txt), side and fixed as $CORPUS_OUT/filter.txt records"
  fi
  # DEC-379 (1)'s population, fixed before any set is read: rows not on a training
  # position, in every set, the fixed set included; on DEC-381 (4)'s labels each set
  # less its own H games first.
  prepare_sample "$out/guard" "$guard_set"
  prepare_sample "$out/side" "$side_set"
  prepare_sample "$out/fixed" "$HOLDOUT"
  read_sample "$out/guard" guard "$m" "$cand"
  read_sample "$out/side" side "$m" "$cand"
  # DEC-376 (5): condition 2 reads the fixed set's gain at the fixed set's own K, by the
  # same probe; the gain at the training K stays the fit's (DEC-371 (7)) and is printed beside.
  read_sample "$out/fixed" fixed "$m" "$cand"
  # Every row of each set, deciding nothing.
  read_sample "$out/every_row/guard" guard "$m" "$cand" "$guard_set"
  read_sample "$out/every_row/side" side "$m" "$cand" "$side_set"
  read_sample "$out/every_row/fixed" fixed "$m" "$cand" "$HOLDOUT"
  python3 "$root/adocs/data/S126_refit.py" guard-read "$out/fixed/gain.txt" "$out/guard/gain.txt" \
      "$out/side/gain.txt" --k-fixed "$(cat "$out/fixed/k.txt")" --k-guard "$(cat "$out/guard/k.txt")" \
      --k-side "$(cat "$out/side/k.txt")" --fixed-train "$FIT_OUT/gain_fixed.txt" \
      --k-train "$k_train" > "$out/decided.txt" || fail "the guard reading failed"
  python3 "$root/adocs/data/S126_refit.py" guard-read "$out/every_row/fixed/gain.txt" "$out/every_row/guard/gain.txt" \
      "$out/every_row/side/gain.txt" --k-fixed "$(cat "$out/every_row/fixed/k.txt")" \
      --k-guard "$(cat "$out/every_row/guard/k.txt")" --k-side "$(cat "$out/every_row/side/k.txt")" \
      > "$out/every_row.txt" || fail "the every-row reading failed"
  {
    echo "S126 guard reading, DEC-371 (1) as DEC-376 (5) and DEC-379 (1) read it$( (( l2 )) && echo ", on DEC-381 (4)'s labels (DEC-387)"), $(date -Is)"
    echo "candidate $header, sha256 $(sha_of "$header")"
    echo "$(basename "$from") $from, sha256 $(sha_of "$from")"
    echo "sample    $SAMPLE_OUT, $(head -n 1 "$SAMPLE_OUT/sample.txt")"
    (( second )) && echo "selection $SELECT_OUT/select.txt, sha256 $(sha_of "$SELECT_OUT/select.txt"): this fit is its choice"
    [[ -z "$reread" ]] || echo "$reread"
    echo "proofs    $FEASIBLE_TREE at $(git -C "$FEASIBLE_TREE" rev-parse --short HEAD)"
    echo "population rows not on a training position, in every set, the fixed set included (DEC-379 (1)), fixed"
    echo "           before any set was read: every row whose position the training corpus holds dropped"
    echo "           ($CORPUS, sha256 $CORPUS_SHA)"
    [[ -z "$h_line" ]] || echo "           $h_line"
    echo "kept       guard $(kept_of "$out/guard/prep.txt" "$guard_set"), side $(kept_of "$out/side/prep.txt" "$side_set"), fixed $(kept_of "$out/fixed/prep.txt" "$HOLDOUT")"
    cat "$out/decided.txt"
    echo "deciding nothing -- every row of each set$( (( l2 )) && echo " less its H games"), each at its own K:"
    sed 's/^/  /' "$out/every_row.txt"
  } > "$out/reading.txt"
  cat "$out/reading.txt"
  if (( second )); then
    echo "done      $(date -Is)  fit $(real_of "$FIT_OUT")  reading $(real_of "$out/reading.txt") sha256 $(sha_of "$out/reading.txt")  $(grep -qx 'guard: pass' "$out/reading.txt" && echo pass || echo stopped)" >> "$reads" ||
      fail "cannot write $reads"
  fi
  grep -qx 'guard: pass' "$out/reading.txt" || stop "the side reading (DEC-371 (1)): $out/reading.txt"
  done_note="$out"
}

# The second sample's read record for a reading the guard stage took before it kept one
# (S126_bind): T0's of 2026-12-04, written by fbae561's stage. Written once, from the
# reading itself: it must read the second sample, name this fit's candidate and selection as
# they are, the selection choosing this fit, and no record may exist yet. The times are the
# reading's own (its first line); the line says it was written after the fact.
guard_record() {
  local reads="$SAMPLE_OUT/reads.txt" reading="$GUARD_OUT/reading.txt" when sel sel_sha header head_sha chosen
  [[ -f "$reading" ]] || fail "refused: no $reading"
  [[ ! -e "$reads" ]] || fail "refused: $reads exists; guard-record writes the record of a reading taken before records were kept, once"
  grep -qE "^S126 sample .*: [0-9]+ games, seed $SAMPLE_SEED, " "$SAMPLE_OUT/sample.txt" ||
    fail "refused: $SAMPLE_OUT is not the second guard sample (seed $SAMPLE_SEED)"
  grep -qxF "sample    $SAMPLE_OUT, $(head -n 1 "$SAMPLE_OUT/sample.txt")" "$reading" ||
    fail "refused: $reading is not a reading of $SAMPLE_OUT"
  header=$(sed -n 's/^candidate  *\(.*\), sha256 [0-9a-f]*$/\1/p' "$reading")
  head_sha=$(sed -n 's/^candidate  *.*, sha256 \([0-9a-f]*\)$/\1/p' "$reading")
  [[ -n "$header" && -f "$header" && "$(sha_of "$header")" == "$head_sha" && "$(real_of "$header")" == "$(real_of "$FIT_OUT")/"* ]] ||
    fail "refused: $reading names no candidate of $FIT_OUT as it is"
  sel=$(sed -nE 's/^selection +(.*), sha256 [0-9a-f]{64}: this fit is its choice$/\1/p' "$reading")
  sel_sha=$(sed -nE 's/^selection +.*, sha256 ([0-9a-f]{64}): this fit is its choice$/\1/p' "$reading")
  [[ -n "$sel" && "$(real_of "$sel")" == "$(real_of "$TUNING/s126/l2/select/select.txt")" && "$(sha_of "$sel")" == "$sel_sha" ]] ||
    fail "refused: $reading names no selection $TUNING/s126/l2/select/select.txt as it is"
  chosen=$(sed -n 's/^chosen  *[^ ]* (\(.*\)), gain .*/\1/p' "$sel")
  [[ -n "$chosen" && "$(real_of "$chosen")" == "$(real_of "$FIT_OUT")" ]] || fail "refused: $sel chooses '${chosen:-nothing}', not $FIT_OUT"
  when=$(head -n 1 "$reading" | sed -nE 's/.*, ([0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9:+-]+)$/\1/p')
  [[ -n "$when" ]] || fail "refused: $reading's first line carries no time"
  {
    echo "S126 guard reads of $(real_of "$SAMPLE_OUT"), seed $SAMPLE_SEED (DEC-387 (5)): read for one fit only; written by adocs/data/S126_refit.sh guard"
    echo "read      $when  fit $(real_of "$FIT_OUT")  selection $(real_of "$sel") sha256 $sel_sha  recorded after the fact at $(date -Is) by guard-record, from the reading"
    echo "done      $when  fit $(real_of "$FIT_OUT")  reading $(real_of "$reading") sha256 $(sha_of "$reading")  $(grep -qx 'guard: pass' "$reading" && echo pass || echo stopped)"
  } > "$reads.tmp" && mv "$reads.tmp" "$reads" || fail "cannot write $reads"
  cat "$reads"
  done_note="$reads"
}

# --- the selection, DEC-380 (4) under DEC-381 (4) and DEC-387 ---------------------------
#
# Written 2026-12-03 at S126's restart, before any candidate on the filtered labels existed.
# DEC-380 (4): only candidates that pass `feasible` are read; among them the one with the
# largest gain against the game result on S122's side sample, rows not on a training
# position, each vector at its own K, paired by game; HEAD's guard games stay unread until
# the chosen candidate's final guard. DEC-381 (4): the side sample less H's games, each
# vector at its own K per phase. So: CANDIDATES, fit or trial directories, each a finished
# fit (fit.done) or one the feasibility check alone stopped (decided.txt, DEC-387 (4): re-read
# against the room the proofs give now, without a new fit); each header through
# feasible_check at this tree's HEAD, and one that fails is recorded and not read; the
# population is CORPUS_OUT's record's `side` file through S122_screen.py sample-prep
# against the training corpus; per candidate adocs/data/S126_phase3_rows (built here against
# TUNE_BUILD's trace library) scores HEAD's start vector (PRE_OUT/k/k.vector) and the
# candidate at the candidate's margin, and adocs/data/S126_phase3.py scale reads the gain
# with each vector at its own K per phase bucket, jackknifed by game: the rule's figure. The
# gain at each vector's own single K is printed beside. The candidate with the largest gain
# per bucket is chosen; every pair of read candidates is also read against each other at
# the larger of their margins, deciding nothing. No candidate read is a stop for the
# coordinator: DEC-387 (4)'s order is next. Into SELECT_OUT, default .tuning/s126/l2/select,
# refused if it is not empty.
SELECT_OUT="${SELECT_OUT:-$TUNING/s126/l2/select}"
# The proofs guard and select read a candidate against: this checkout's by default; before
# S368 lands, a tree that holds S368's (DEC-387 (4)): a git repository whose HEAD's src/ and
# adocs/data readers are S368's, with .tuning/apply_fit.py, as S368's compile window built one.
# The fit's own check, before candidate.txt, reads this checkout and nothing else.
FEASIBLE_TREE="${FEASIBLE_TREE:-$root}"

feasible_in_tree() {
  local saved="$root" rc
  root="$FEASIBLE_TREE"
  feasible_check "$1"
  rc=$?
  root="$saved"
  return "$rc"
}

# "d se games rows" of the gain line `scale` prints for TAG (own_K_per_phase_bucket or
# own_single_K).
scale_gain() {
  sed -n "s/^ *gain .*each vector at its $2 \([-+][0-9.]*\) \([0-9.]*\) \([0-9]*\) \([0-9]*\)\$/\1 \2 \3 \4/p" "$1"
}

# One rows file of vectors A and B on the population at margin M, and its scale reading.
select_read() {
  local dir="$1" name="$2" a="$3" b="$4" m="$5" k="$6"
  mkdir -p "$dir" || fail "cannot make $dir"
  pin "$SELECT_BIN" --data "$out/side/sample.tsv" --a "$a" --b "$b" --k "$k" --margin "$m" \
      --threads "$FIT_THREADS" --rows "$dir/rows.tsv" > "$dir/rows.log" 2>&1 || fail "the rows reading of $name failed; $dir/rows.log"
  # A rows file holds one line a row of the population or it is not read (a write cut short).
  [[ "$(wc -l < "$dir/rows.tsv")" == "$(grep -c . "$out/side/sample.tsv")" ]] ||
    fail "$dir/rows.tsv holds $(wc -l < "$dir/rows.tsv") lines, the population $(grep -c . "$out/side/sample.tsv") rows"
  pin python3 "$root/adocs/data/S126_phase3.py" scale "$dir/rows.tsv" --name "$name" > "$dir/scale.txt" 2>&1 ||
    fail "the scale reading of $name failed; $dir/scale.txt"
  [[ -n "$(scale_gain "$dir/scale.txt" own_K_per_phase_bucket)" ]] || fail "$dir/scale.txt holds no per-bucket gain"
}

select_stage() {
  local out="$SELECT_OUT" side_set want k dir name from m vector header rc d se n best="" bestd="" i j line broken=""
  local names=() vectors=() headers=() margins=() dirs=() gains=()
  if (( SMOKE )); then
    [[ "$(real_of "$out")" == "$(real_of "$TUNING/coord")/"* ]] || fail "refused: SMOKE=1 writes only under $TUNING/coord/, not $out"
  fi
  [[ -n "${CANDIDATES:-}" ]] || fail "refused: CANDIDATES names no fit or trial directory"
  if [[ -e "$out" ]]; then
    [[ -d "$out" && -z "$(ls -A "$out")" ]] || fail "refused: $out exists and is not empty; a reading is never written over"
  fi
  corpus_of || fail "refused: the corpus"
  fixed_views || fail "refused: the fixed set"
  [[ -n "$FIXED_WHOLE" ]] || fail "refused: select reads DEC-381 (4)'s labels, and $CORPUS_OUT/filter.txt names no holdout"
  IFS=$'\t' read -r side_set want < <(record_file "$CORPUS_OUT/filter.txt" side)
  [[ -n "$side_set" && -f "$side_set" && "$(sha_of "$side_set")" == "$want" ]] ||
    fail "refused: $CORPUS_OUT/filter.txt names no side sample less H's games as it is"
  k=$(cat "$PRE_OUT/k/k.txt" 2> /dev/null)
  [[ "$k" =~ ^[0-9]+\.[0-9]+$ && -f "$PRE_OUT/k/k.vector" ]] || fail "refused: no K and start vector in $PRE_OUT/k"
  check_build "$TUNE_BUILD" 1 || fail "refused: the build"
  for dir in $CANDIDATES; do
    [[ -d "$dir" ]] || fail "refused: $dir is no directory"
    name=$(basename "$dir")
    [[ " ${names[*]} " != *" $name "* ]] || fail "refused: two candidates named $name"
    if [[ -f "$dir/fit.done" && -f "$dir/candidate.txt" ]] &&
       grep -q "candidate.txt sha256 $(sha_of "$dir/candidate.txt")$" "$dir/fit.done"; then
      from="$dir/candidate.txt"
      vector=$(sed -n 's/^vector  *\(.*\), sha256 .*/\1/p' "$from")
      header=$(sed -n 's/^candidate  *\(.*\), sha256 .*/\1/p' "$from")
      [[ -f "$vector" && -f "$header" &&
         "$(sha_of "$vector")" == "$(sed -n 's/^vector  *.*, sha256 \([0-9a-f]*\)$/\1/p' "$from")" &&
         "$(sha_of "$header")" == "$(sed -n 's/^candidate  *.*, sha256 \([0-9a-f]*\)$/\1/p' "$from")" ]] ||
        fail "refused: $from names a header or vector that is not the file it records"
    elif [[ -f "$dir/decided.txt" && ! -e "$dir/fit.done" ]] &&
         [[ "$(tail -n 1 "$dir/feasible.txt" 2> /dev/null)" == "feasible  over: "* ]]; then
      from="$dir/decided.txt"
      vector="$(sed -n 's/^decided  *//p' "$from")/fit.vector"
      header="$(sed -n 's/^decided  *//p' "$from")/fit.hpp"
    else
      fail "refused: $dir is neither a finished fit nor one the feasibility check alone stopped"
    fi
    m=$(sed -n 's/^margin  *\([0-9]*\)$/\1/p' "$from")
    [[ "$m" =~ ^[0-9]+$ && -f "$vector" && -f "$header" ]] || fail "refused: $from names no margin, vector and header as they are"
    names+=("$name"); dirs+=("$dir"); vectors+=("$vector"); headers+=("$header"); margins+=("$m")
  done
  mkdir -p "$out/bin" || fail "cannot make $out/bin"
  SELECT_BIN="$out/bin/S126_phase3_rows"
  nice -n "$NICE" g++ -O2 -DNDEBUG -std=gnu++20 -march=native -DCHESSO_TRACE -DCHESSO_TUNE -I "$root/src" -I "$root/tools" \
      -I "$TUNE_BUILD/generated" "$root/adocs/data/S126_phase3_rows.cpp" "$TUNE_BUILD/src/libchesso_engine_trace.a" -lpthread \
      -o "$SELECT_BIN" > "$out/bin/build.log" 2>&1 || fail "adocs/data/S126_phase3_rows.cpp did not build; $out/bin/build.log"
  {
    echo "S126 selection, DEC-380 (4) under DEC-381 (4) and DEC-387, $(date -Is)"
    echo "build     $build_line"
    echo "rows      sha256 $(sha_of "$SELECT_BIN"), adocs/data/S126_phase3_rows.cpp sha256 $(sha_of "$root/adocs/data/S126_phase3_rows.cpp")"
    echo "corpus    $CORPUS, sha256 $CORPUS_SHA"
    echo "side      $side_set, sha256 $want: S122's side sample's band rows less H's games ($CORPUS_OUT/filter.txt)"
    echo "start     $PRE_OUT/k/k.vector, sha256 $(sha_of "$PRE_OUT/k/k.vector"): HEAD's constants; K $k is passed and not read by --rows"
    echo "proofs    $FEASIBLE_TREE at $(git -C "$FEASIBLE_TREE" rev-parse --short HEAD), what the engine can hold is read against"
    echo "rule      among the candidates the engine holds now, the largest gain with each vector at its own K per phase"
    echo "          bucket, jackknifed by game, on rows not on a training position; HEAD's guard games unread"
  } > "$out/select.txt"
  prepare_sample "$out/side" "$side_set"
  echo "population $(kept_of "$out/side/prep.txt" "$side_set") rows kept, $out/side/sample.tsv" >> "$out/select.txt"
  for i in "${!names[@]}"; do
    name="${names[$i]}"
    mkdir -p "$out/$name" || fail "cannot make $out/$name"
    echo "files     $name: header ${headers[$i]}, sha256 $(sha_of "${headers[$i]}"); vector ${vectors[$i]}, sha256 $(sha_of "${vectors[$i]}")" >> "$out/select.txt"
    feasible_in_tree "${headers[$i]}" > "$out/$name/feasible.txt" 2>&1
    rc=$?
    case "$rc" in
      0)
        select_read "$out/$name" "$name" "$PRE_OUT/k/k.vector" "${vectors[$i]}" "${margins[$i]}" "$k"
        read -r d se n _ < <(scale_gain "$out/$name/scale.txt" own_K_per_phase_bucket)
        gains[$i]="$d"
        line="candidate $name (${dirs[$i]}, margin ${margins[$i]}): feasible; gain over HEAD, own K per phase bucket $d +/- $se over $n games; own single K $(scale_gain "$out/$name/scale.txt" own_single_K | cut -d' ' -f1,2 | sed 's/ / +\/- /')"
        if [[ -z "$best" ]] || awk -v a="$d" -v b="$bestd" 'BEGIN { exit !(a > b) }'; then best="$i"; bestd="$d"; fi ;;
      2) line="candidate $name (${dirs[$i]}): not read, the engine cannot hold it at HEAD $(git -C "$root" rev-parse --short HEAD): $(sed -n 's/^feasible  over: //p' "$out/$name/feasible.txt")" ;;
      *) line="candidate $name (${dirs[$i]}): not read, the feasibility check broke on it ($out/$name/feasible.txt)"
         broken+=" $name" ;;
    esac
    echo "$line" | tee -a "$out/select.txt"
  done
  # A broken check on one candidate leaves the others read and chooses nothing: the choice
  # among the rest could be another than the one the whole set gives.
  [[ -z "$broken" ]] || stop "the feasibility check broke on${broken}: every other candidate is read, none is chosen: $out/select.txt"
  [[ -n "$best" ]] || stop "no candidate the engine can hold (DEC-380 (4)); DEC-387 (4)'s order is next: $out/select.txt"
  for i in "${!names[@]}"; do
    [[ -n "${gains[$i]:-}" ]] || continue
    for j in "${!names[@]}"; do
      (( j > i )) && [[ -n "${gains[$j]:-}" ]] || continue
      m=$(( margins[i] > margins[j] ? margins[i] : margins[j] ))
      select_read "$out/pair_${names[$i]}_${names[$j]}" "${names[$j]} over ${names[$i]}" "${vectors[$i]}" "${vectors[$j]}" "$m" "$k"
      echo "pair      ${names[$j]} over ${names[$i]} at margin $m, own K per phase bucket, deciding nothing: $(scale_gain "$out/pair_${names[$i]}_${names[$j]}/scale.txt" own_K_per_phase_bucket)" |
        tee -a "$out/select.txt"
    done
  done
  echo "chosen    ${names[$best]} (${dirs[$best]}), gain $bestd" | tee -a "$out/select.txt"
  done_note="chosen ${dirs[$best]}, $out/select.txt"
}

# --- what the engine can hold (DEC-380) ---------------------------------------------
#
# A candidate the engine cannot be built with is not a candidate. src/evaluation.cpp and
# src/eval_tables.hpp prove at compile time that the packed sums cannot overflow at the
# weights they carry; a paste past a proof does not compile, and it is neither clipped,
# nor the packing widened, nor the proof rewritten to admit it (DEC-380, DEC-084). Every
# static_assert whose truth a weight moves -- psqt_fits_packed, stage_one_bound,
# stage_one_with_mopup, the endgame factors' range, the factor's int32 numerator,
# mobility's packed sum with the threats, king safety's packed sum, the curve's reach --
# is checked here three ways, without building the engine:
#
#   1. the screens' own readers, each where it lives, as the screens ran them before a
#      paste: adocs/data/S101_screen.py headroom (mobility with the threats),
#      S123_screen.py headroom (stage one with S123's passers), S125_screen.py headroom
#      (stage one with S123's and S125's families), and S122_screen.py headroom (king
#      safety's packed sum and the curve's x). They cover four of the eight and miss
#      psqt_fits_packed, the scale factors' range, mop-up's share of
#      stage_one_with_mopup, the factor's numerator, and S102's outposts and space in
#      stage one (zero while frozen);
#   2. adocs/data/S126_refit.py bounds --terms, the eight with each bound's arithmetic
#      by array (the breakdown), held to the source's text;
#   3. the compiler, which decides: HEAD's src/ (git archive) in a scratch directory,
#      the candidate applied by .tuning/apply_fit.py, and src/evaluation.cpp, which
#      includes src/eval_tables.hpp, compiled -fsyntax-only -Wall -Wextra -Werror under
#      the four configurations the build compiles it in (plain, CHESSO_TUNE, CHESSO_TRACE,
#      both): about a second each, one thread. Every static_assert is evaluated there.
#
# Pass needs all three to say so. A static_assert the compiler fails is a stop, named
# with its value and limit (the compiler's reduced comparison, else the reading's); the
# reading and the readers must agree with the compiler (bounds' failing set equal to its,
# S101's refusal with mobility's, S125's with stage one's, S122's with king safety's or
# the curve's), and a disagreement, or a compile failing on anything but a static_assert,
# fails the check as broken. `feasible` prints all of it and writes nothing but
# FEASIBLE_OUT, when given (a file it refuses to write over); `fit` runs the same check
# on its decided candidate into FIT_OUT/feasible.txt before candidate.txt.
FEASIBLE_CXX="${FEASIBLE_CXX:-c++}"
feasible_verdict=""

# The header a candidate argument names: a fit's or a trial's directory (its
# candidate.txt's header, held to its sha256), a decided fit's directory (its fit.hpp),
# or a header file.
feasible_header() {
  local arg="$1" header want
  if [[ -d "$arg" && -f "$arg/candidate.txt" ]]; then
    header=$(sed -n 's/^candidate  *\(.*\), sha256 [0-9a-f]*$/\1/p' "$arg/candidate.txt")
    want=$(sed -n 's/^candidate  *.*, sha256 \([0-9a-f]*\)$/\1/p' "$arg/candidate.txt")
    [[ -f "$header" && "$(sha_of "$header")" == "$want" ]] ||
      { say "refused: $arg/candidate.txt names no header as it is"; return 1; }
  elif [[ -d "$arg" && -f "$arg/fit.hpp" ]]; then
    header="$arg/fit.hpp"
  elif [[ -f "$arg" ]]; then
    header="$arg"
  else
    say "refused: '$arg' is no fit's directory (candidate.txt), no decided fit's (fit.hpp) and no header"
    return 1
  fi
  echo "$header"
}

# The compiler's reduced comparison for a failed assert NAME, "VALUE LIMIT", from the
# error and note lines of one configuration; empty where it printed none.
feasible_reduced() {
  local name="$1" text="$2" message
  case "$name" in
    psqt_fits_packed) message="a piece-square sum can overflow" ;;
    stage_one_with_mopup) message="stage one's packed sum with mop-up" ;;
    stage_one_bound) message="stage one's packed sum can overflow" ;;
    endgame_scale_range) message="a scale factor outside" ;;
    endgame_factor_numerator) message="the endgame factor's numerator" ;;
    mobility_threats) message="mobility's packed sum" ;;
    king_safety_packed) message="king safety's packed sum" ;;
    ks_curve_reach) message="the king safety curve's x" ;;
  esac
  grep -A1 -F "$message" <<< "$text" | sed -nE 's/.*comparison reduces to .\(([0-9]+) <=? ([0-9]+)\).*/\1 \2/p' | head -n 1
}

# feasible_check HEADER: 0 the engine holds it, 2 it does not (feasible_verdict names
# each bound over), 1 the check itself broke.
feasible_check() {
  local header="$1" s rc scratch conf flags log failed=() names=() over reading line i
  local rc_S101=0 rc_S123=0 rc_S125=0 rc_S122=0
  feasible_verdict=""
  command -v "$FEASIBLE_CXX" > /dev/null 2>&1 || { say "refused: no compiler $FEASIBLE_CXX"; return 1; }
  say "candidate $header, sha256 $(sha_of "$header")"
  say "tree      $root at $(git -C "$root" rev-parse --short HEAD), its HEAD's src/"
  for s in S101 S123 S125 S122; do
    say "== ${s}_screen.py headroom"
    nice -n "$NICE" python3 "$root/adocs/data/${s}_screen.py" headroom "$header" --tree "$root" 2>&1
    rc=$?
    eval "rc_$s=$rc"
  done
  say "== S126_refit.py bounds --terms"
  reading=$(nice -n "$NICE" python3 "$root/adocs/data/S126_refit.py" bounds "$header" --tree "$root" --terms) ||
    { say "$reading"; say "the bounds reading failed"; return 1; }
  say "$reading"
  over=$(sed -n 's/^bounds: //p' <<< "$reading")
  [[ -n "$over" ]] || { say "the bounds reading printed no verdict"; return 1; }

  say "== the compiler: src/evaluation.cpp at HEAD with the candidate applied, -fsyntax-only"
  scratch=$(mktemp -d "${TMPDIR:-/tmp}/s126_feasible.XXXXXX") || { say "cannot make a scratch directory"; return 1; }
  git -C "$root" archive HEAD src | tar -x -C "$scratch" ||
    { rm -rf "$scratch"; say "cannot export HEAD's src/"; return 1; }
  python3 "$root/.tuning/apply_fit.py" "$header" --root "$scratch" > "$scratch/apply.txt" 2>&1 ||
    { cat "$scratch/apply.txt"; rm -rf "$scratch"; say "apply_fit.py could not place the candidate"; return 1; }
  say "applied   $(tail -n 1 "$scratch/apply.txt")"
  for conf in plain CHESSO_TUNE CHESSO_TRACE "CHESSO_TUNE CHESSO_TRACE"; do
    flags=()
    [[ "$conf" == plain ]] || for s in $conf; do flags+=("-D$s"); done
    log="$scratch/compile_${conf// /_}.txt"
    nice -n "$NICE" "$FEASIBLE_CXX" -std=gnu++20 -fsyntax-only -Wall -Wextra -Werror ${flags[@]+"${flags[@]}"} \
        -I "$scratch/src" "$scratch/src/evaluation.cpp" > "$log" 2>&1
    rc=$?
    say "compile   $conf: exit $rc"
    if (( rc != 0 )); then
      if grep -q 'error: ' "$log" && ! grep 'error: ' "$log" | grep -qv 'error: static assertion failed'; then
        failed+=("$(grep -E 'error: static assertion failed|comparison reduces' "$log" | sed "s#$scratch/##")")
      else
        sed "s#$scratch/##" "$log" | head -n 20
        rm -rf "$scratch"
        say "the compile failed on something other than a static_assert"
        return 1
      fi
    fi
  done
  rm -rf "$scratch"

  # Which asserts the compiler failed, by the message each carries, in bounds' names.
  if (( ${#failed[@]} )); then
    printf '%s\n' "${failed[0]}" | sed 's/^/  /'
    while IFS= read -r line; do
      case "$line" in
        *"a piece-square sum can overflow"*) names+=(psqt_fits_packed) ;;
        *"stage one's packed sum with mop-up"*) names+=(stage_one_with_mopup) ;;
        *"stage one's packed sum can overflow"*) names+=(stage_one_bound) ;;
        *"a scale factor outside [0, F]"*) names+=(endgame_scale_range) ;;
        *"the endgame factor's numerator"*) names+=(endgame_factor_numerator) ;;
        *"mobility's packed sum"*) names+=(mobility_threats) ;;
        *"king safety's packed sum"*) names+=(king_safety_packed) ;;
        *"the king safety curve's x"*) names+=(ks_curve_reach) ;;
        *"static assertion failed"*) say "a static_assert this check does not name: $line"; return 1 ;;
      esac
    done < <(printf '%s\n' "${failed[@]}" | grep 'static assertion failed' | sort -u)
    (( ${#failed[@]} == 4 )) || { say "the four configurations disagree: ${#failed[@]} of 4 fail"; return 1; }
    for (( i = 1; i < ${#failed[@]}; ++i )); do
      [[ "${failed[$i]}" == "${failed[0]}" ]] || { say "the four configurations disagree"; return 1; }
    done
  fi

  # The three agree, or the check is broken.
  local compiled bounded
  compiled=$(printf '%s\n' ${names[@]+"${names[@]}"} | sort -u | paste -sd ' ')
  if [[ "$over" == pass ]]; then bounded=""; else
    bounded=$(tr ';' '\n' <<< "$over" | awk '{print $1}' | sort -u | paste -sd ' '); fi
  [[ "$compiled" == "$bounded" ]] ||
    { say "the compiler fails '${compiled:-nothing}' and the reading '${bounded:-nothing}': they disagree"; return 1; }
  [[ " $compiled " == *" mobility_threats "* ]] && (( rc_S101 == 0 )) &&
    { say "S101's reader passes what the compiler fails"; return 1; }
  [[ " $compiled " != *" mobility_threats "* ]] && (( rc_S101 != 0 )) &&
    { say "S101's reader refuses what the compiler holds"; return 1; }
  [[ " $compiled " == *" stage_one_bound "* ]] && (( rc_S125 == 0 )) &&
    { say "S125's reader passes what the compiler fails"; return 1; }
  [[ " $compiled " != *" stage_one_bound "* ]] && (( rc_S125 != 0 || rc_S123 != 0 )) &&
    { say "S123's or S125's reader refuses what the compiler holds"; return 1; }
  if [[ " $compiled " == *" king_safety_packed "* || " $compiled " == *" ks_curve_reach "* ]]; then
    (( rc_S122 != 0 )) || { say "S122's reader passes what the compiler fails"; return 1; }
  else
    (( rc_S122 == 0 )) || { say "S122's reader refuses what the compiler holds"; return 1; }
  fi

  if [[ -z "$compiled" ]]; then
    say "feasible  pass: every proof holds at the candidate's weights"
    return 0
  fi
  # Each failed bound with its value and limit, the compiler's reduced comparison where
  # it prints one, else the reading's.
  local parts=() name value limit reduced
  for name in $compiled; do
    read -r value limit < <(sed -n "s/^bound $name \([0-9]*\) \([0-9]*\) over .*/\1 \2/p" <<< "$reading")
    # Where the compiler reduced the comparison it printed the value, and the reading's
    # must be the same number.
    reduced=$(feasible_reduced "$name" "${failed[0]}")
    if [[ -n "$reduced" && "$reduced" != "$value $limit" ]]; then
      say "the compiler reduces $name to $reduced and the reading to $value $limit: they disagree"
      return 1
    fi
    parts+=("$name $value over $limit")
  done
  feasible_verdict=$(printf '%s; ' "${parts[@]}")
  feasible_verdict="${feasible_verdict%; }"
  say "feasible  over: $feasible_verdict"
  return 2
}

feasible() {
  local arg="${CANDIDATE_ARG:-}" header rc
  [[ -n "$arg" ]] || fail "usage: $0 feasible <a fit's or trial's directory | a decided fit's directory | a header>"
  header=$(feasible_header "$arg") || fail "$header"
  if [[ -n "${FEASIBLE_OUT:-}" ]]; then
    [[ ! -e "$FEASIBLE_OUT" ]] || fail "refused: $FEASIBLE_OUT exists; a reading is never written over"
    feasible_check "$header" 2>&1 | tee "$FEASIBLE_OUT"
    rc=${PIPESTATUS[0]}
    feasible_verdict=$(sed -n 's/^feasible  over: //p' "$FEASIBLE_OUT")
  else
    feasible_check "$header" 2>&1
    rc=$?
  fi
  case "$rc" in
    0) done_note="pass" ;;
    2) stop "$feasible_verdict" ;;
    *) fail "the check is broken; nothing is read from it" ;;
  esac
}

case "$stage" in
  seeds) seeds ;;
  sample) sample ;;
  filter) filter ;;
  l2) l2 ;;
  audit) audit ;;
  k) k_stage ;;
  ties) ties ;;
  ksr2) ksr2 ;;
  fit) fit ;;
  precheck) precheck ;;
  guard) guard ;;
  guard-record) guard_record ;;
  feasible) feasible ;;
  select) select_stage ;;
  *)
    reason="usage: $0 seeds | sample | filter | l2 | audit | k | ties | ksr2 | precheck | fit | guard | guard-record | select | feasible <candidate>"
    echo "$reason" >&2
    exit 2 ;;
esac
finished=1
exit 0
}
