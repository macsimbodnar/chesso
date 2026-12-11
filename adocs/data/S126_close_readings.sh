#!/usr/bin/env bash
# S126's close: the readings DEC-371 pre-registered and the refit had not taken when it
# landed, taken before the step's stamp (the coordinator's ruling, 2026-12-11). One stage
# per reading, each launched by the coordinator or on his go, detached under a four-exit
# watcher (WATCHERS), each ending on one marker line as its last action on every exit path:
#
#   S126-CLOSE-DONE <stage> [what]      the reading is taken; a FINDING is named in [what]
#   S126-CLOSE-FAILED <stage> <reason>  nothing is read; the reason says which check refused
#
#   adocs/data/S126_close_readings.sh inputs     # every pinned input against its sha256; writes nothing
#   adocs/data/S126_close_readings.sh k          # DEC-371 (4): K re-read at the candidate (`kcheck` form)
#   adocs/data/S126_close_readings.sh exact      # DEC-371 (7): the fixed set's loss at the engine's exact score
#   adocs/data/S126_close_readings.sh audit      # DEC-371 (5), (7): feature_audit at the candidate
#   adocs/data/S126_close_readings.sh collinear  # DEC-371 (5): a near-collinear pair moved apart at flat gain
#   adocs/data/S126_close_readings.sh movement   # DEC-371 (7): the per-group table, re-derived
#   adocs/data/S126_close_readings.sh density    # DEC-371 (1): the same fit on every admitted qs row of the training games
#   adocs/data/S126_close_readings.sh density80000  # DEC-371 (5): density again at 80000 epochs, after a cap stop only
#
# Written 2026-12-11, before any of it ran, in adocs/data/S126_refit.sh's form: every check
# runs before anything is written, every input is held by sha256 (the table below), outputs
# go under the main checkout's .tuning/s126/close/<stage>/ (DEC-235, found through git's
# common directory; TUNING overrides), a stage refuses an output directory that exists, and
# nothing tracked is written by a run. Readings decide nothing about the landing; what each
# outcome means is in S126's step file ("The readings at the close, pre-registered").
#
# ============================================================================
# THE CANDIDATE IS LANDED. Since d011b158 the engine's own constants are T0's decided round,
# /home/max/ws/chesso/.tuning/s126/l2/fit/r2_m300/e20000/fit.hpp (sha256 858d3a65...), so a
# build of HEAD at its own constants is the candidate. Each stage that reads a build proves it
# three ways before it reads: (1) the build's chesso answers `id name Chesso <sha> native[ tune]`
# with a clean stamp at a commit whose src/, tools/, tests/ and build files are HEAD's
# (adocs/data/S126_refit.sh check_build's rule); (2) `chesso bench` prints HEAD's Bench: line,
# 4299093 since d011b158; (3) `.tuning/verify_fit.py <fit.hpp> --root <this checkout>` finds
# all 1214 of the emitted header's values in src/ (the tree is the candidate, and (1) binds the
# build to the tree). The start, T0's own start, is f75e546's constants: pre/k/k.hpp, held to
# 162777c's src/ (REF, the SPRT's; its eval files are f75e546's) by verify_fit.py on a
# `git archive 162777c src` export.
#
#   stage      build                                        why that build
#   k          TUNE_BUILD's tools/tuner (HEAD, tune);       K at the candidate is the tuner's
#              the fit's frozen tuner beside it             zero-epoch search at its compiled
#                                                           constants, which are the candidate's;
#                                                           the frozen one (f75e546) reproduces 1.3083
#   exact      TUNE_BUILD's tools/margin_census (HEAD)      its load() holds the trace to evaluate()
#                                                           on every row at the build's constants:
#                                                           the engine's own exact score
#   audit      BUILD's tools/feature_audit (HEAD, Release)  the design at the candidate's constants
#   collinear  S126_phase3_rows compiled against            the pairs' cosine at the start, as phase 3
#              TUNE_BUILD's trace library; the fit's        read DEC-371 (5); the counterfactuals
#              frozen margin_census for the scores          scored by the census the fit used
#   movement   none (headers only)                          S126_refit.py movement, the fit's reader
#   density    the fit's frozen tuner and margin_census     the same fit: T0's tuner, start and
#              (f75e546)                                    command, only --data changed
#
# Builds needed at the go, from a clean HEAD (nice 19, behind NO_COMPILE):
#   cmake --build <BUILD> -j12 --target chesso feature_audit
#   cmake --build <TUNE_BUILD> -j12 --target chesso tuner margin_census
#
# ============================================================================
# THE READINGS, each exactly as DEC-371 words it.
#
# k (DEC-371 (4), (7); the research pass's section 4: "K is re-read at the candidate (S122's
#   and S124's `kcheck` form): K at the start over K at the candidate is the scale reading,
#   beside the five piece values, deciding nothing"). First the fit's frozen tuner, zero epochs
#   at the fit's mask and margin 275 on the training corpus, must print 1.3083, the K the fit
#   held (adocs/data/S126_l2_k.log): the same command reproduces the same K. Then TUNE_BUILD's
#   tuner, the same command at margin 300 (the candidate's margin, the one it ships at) -- K
#   at the candidate -- and beside it at margin 275, deciding nothing. Printed: K_start
#   (f75e546's constants, margin 275) / K_cand (the candidate, margin 300), the scale reading,
#   whose two sides differ in the margin as well as the constants; beside it, deciding
#   nothing, K_start / K_cand at margin 275 on both sides, which differ in the constants only;
#   K_cand / 1.3083,
#   K_cand over S122's 1.2302 (S122's corpus at 7fe9f89's constants, prepared/k.txt) and over
#   S122's candidate's 1.2171 (adocs/data/S122_kcheck.txt); the five piece values from the
#   fit's movement reading.
#
# exact (DEC-371 (7): "held-out loss on the fixed set at the start, the float best and the
#   rounded vector (the engine's exact score, `kcheck`'s census)"). TUNE_BUILD's margin_census
#   with no --vector -- the engine's own constants -- on the early stop's file (the fixed set's
#   qs view less H's games, DEC-387 (3)) at K 1.3083 and margin 300, --games; then the same
#   with --vector fit.vector, whose per-game file must be byte-identical (the vector is the
#   engine's). Printed beside: the start (the fit's fixed_start.txt), the float best and its
#   start as the fit printed them (read.txt: validation 0.081218 -> 0.079386, the decided
#   round at margin 300; 0.081219 is the start at margin 275, adocs/data/S126_l2_k.log's
#   `start:` line and round 1's), the rounded
#   vector as the fit's frozen census read it (fixed_candidate.txt), and the gain start ->
#   landed by game (adocs/data/S126_refit.py gain). At K_cand too, if `k` has run, deciding
#   nothing.
#
# audit (DEC-371 (5), (7): "feature_audit at the candidate"). BUILD's feature_audit over the
#   training corpus with the refit's free names, --no-columns, judged by
#   adocs/data/S126_audit_check.py, the rule phase 1 wrote before the fit as DEC-376 (1)
#   restates it: 1131 free columns at rank 1084, nullity 47 = 32 dead + 7 gauges + 8 levels,
#   the listed dependencies and none further, no free collinearity line at R^2 0.99 or more.
#   A different reading is a FINDING (an unlisted dependency or collinearity, DEC-371 (5)).
#   The collinearity lines and the identities lines are printed beside the pre-fit report's
#   (pre/audit/report.txt).
#
# collinear (DEC-371 (5): "after the fit, a near-collinear pair moved apart at flat gain stops
#   for the coordinator"). THE RULE, written here before any number of T0's is looked at.
#   DEC-371 (5) leaves three words open -- which pairs, "near-collinear", "flat gain" -- and
#   DEC-379 (2) answered the same clause for the first candidate in S126's phase 3 form
#   (adocs/data/S126_phase3.py, its --posthoc groups, then labelled post hoc). That form is
#   taken whole, now as the rule:
#     pair            a middlegame cell and its endgame cell (phase 3's pairing: each
#                     `<name>_mg` column with `<name>_eg` at the same cell,
#                     adocs/data/S126_phase3_columns.py's layout);
#     near-collinear  the pair's cosine in the loss's own metric over the training rows at
#                     the start, cos >= 0.80 (adocs/data/S126_phase3_rows.cpp --columns
#                     --pairs; 0.80 is group C2's threshold, the lowest any S126 rule used);
#     moved apart     |(d_mg - d_eg) - (median(row_mg) - median(row_eg))| >= 200, d the
#                     candidate's move from the start, row_mg and row_eg the moves of every
#                     cell of the pair's middlegame and endgame mobility row, or of its
#                     table half (the pawn half without ranks 1 and 8): the difference of
#                     the two row medians, not the median of the row's apart moves
#                     (S126_phase3.py pair_table and posthoc_groups). A pair in no mobility
#                     row or table half is compared against 0: 148 of the layout's 598
#                     pairs, the curve's 12 among them (450 are 384 table and 66 mobility);
#     at flat gain    collapsing every such pair onto its row (C2's counterfactual, the net
#                     move kept) leaves the fresh samples' loss within one error: |e| <= se,
#                     e = gain(counterfactual -> candidate) on the guard games and the side
#                     sample pooled by game, each set at its own K (phase 3's verdict line).
#   FINDING: C2 non-empty and |e| <= se. C2 empty is "no pair moved apart". C1, C3 and C4
#   are printed beside and decide nothing. A pair below cos 0.80 does not count (the
#   coordinator's ruling, 2026-12-11; phase 3 called the king's squares at 0.84 to 0.86
#   near-collinear, so 0.80 is the narrowest threshold that keeps every pair S126 has named).
#   The sets are the guard reading's population (DEC-379 (1)): fit/guard/{guard,side,fixed}/
#   sample.tsv at their own K (1.1431, 1.1074, 1.1239); fresh = guard + side.
#
# movement (DEC-371 (7): "per group the L2, the largest move and the columns moved by 1 or
#   more"). adocs/data/S126_refit.py movement over the start's header (pre/k/k.hpp, held to
#   162777c) and the candidate's (fit.hpp, held to this tree), checked byte for byte against
#   the fit's own fit/movement.txt; the output is the file the tree takes
#   (adocs/data/S126_movement.txt, copied by hand with its sha256).
#
# density (DEC-371 (1): "The density reading, every qs row of the same training games, is
#   read beside the candidate and decides nothing unless it beats 46 a game by more than
#   S083's m, 0.000082, a finding for the coordinator"; S083's (4) form, the research pass's
#   section 1). The rows, as DEC-443 narrows "every qs row" (the coordinator, 2026-12-11): every qs
#   row of the same training games that the corpus's own preparation admits. From S122's
#   prepared pool.tsv.qs.train (every qs row of its 138000 training games inside the recipe's
#   band, 15857005 rows): (1) every row of DEC-373's 406 games (s126/corpus/ids.tsv) and of
#   every game rule H scores differently (s126/l2/corpus/ids.tsv, its `corpus` and `pool`
#   sets) leaves; (2) every row standing on a position one of S122's three validation views
#   holds leaves (pool.tsv.{qs,root,pv}.validation, pinned by the sha256 prepared.txt records),
#   by the key both tools/tuner_split.hpp row_position() -- the check the tuner refuses an
#   overlap with --holdout by, "nothing fitted" -- and tools/corpus_split.py position(), S122's
#   sample, read: the FEN field's first four whitespace-separated fields joined by one space;
#   (3) every row of a game with no row in T0's training corpus leaves (none expected after
#   (1) and (2): of the 138000 games, 132716 are the corpus's, 4902 rule H's `corpus` set,
#   373 DEC-373's in the training side, and 9 have every row on a validation position,
#   S122's capacity.txt "137991 games with a row kept, of 138000"). Each step's rows and
#   games are printed. Refused if a listed game has a row in the corpus, if a row has no
#   position, or unless the kept games are exactly the corpus's (corpus.tsv), so "the same
#   training games" holds by count and by id. Written as a new file. The fit:
#   T0's decided round's command (r2_m300/e20000/command.txt, pinned) byte for byte but --data and
#   the outputs, by the fit's frozen tuner (f75e546: T0's start, K 1.3083 held, margin 300,
#   the freeze, the ties, --hold-levels, Adam lr 1, lambda 0, 20000 epochs, report 100,
#   patience 20, 12 threads, the same --holdout). One round: T0's margin is decided, and a
#   reading at another margin would not be the same fit. The reading: the fit's frozen
#   margin_census on the early stop's file at K 1.3083, margin 300, --games for the density
#   vector, against T0's fixed_candidate.txt, d = loss(T0) - loss(density), jackknifed by game
#   (S126_refit.py gain). FINDING: d > m = 0.000082 (the point estimate, S083's form; its
#   error printed beside). A stop on the 20000 cap is named CAP, its d printed and deciding
#   nothing: the reading is then density80000's (DEC-371 (5), the coordinator's ruling of
#   2026-12-11), the same stage with only --epochs 20000 made 80000, from the same start
#   (the frozen tuner's compiled constants), refused unless density's read.txt says it
#   stopped on the cap. A stop on the 80000 cap is named CAP too and stops for the
#   coordinator; its d decides nothing.
#
# ============================================================================
# MACHINE TIME, from recorded runs (inferred where it says so):
#   k          two zero-epoch runs at f75e546 took 28 s for one (pre/k: refusal 08:19:03, K
#              08:19:31); three runs about 1 min 30 s. Memory as the fit's (below).
#   exact      the fit's two fixed-set censuses took 2 s each (fixed_start.log 20:14:53,
#              fixed_candidate.log 20:14:55); four here, about 15 s.
#   audit      82 s at f75e546 (pre/audit: audit.log 08:17:34, report.txt 08:18:56).
#   collinear  the compile about 1 min (inferred); --columns on 6064697 rows about one census
#              of the training rows, 12 s after the fit (census.txt), and the gradient at two
#              vectors, a few minutes (inferred); 18 censuses (the candidate, the start and
#              the four groups C1 to C4, on three sets of about 1.3 M rows), 2 s a census,
#              about 1 min. About 10 min.
#   movement   seconds.
#   density    the filter: 420 MB peak and about 40 s for the whole file, the fast check's
#              reading (the views' 4085841 rows into a set, then the pool's first 1 M rows in
#              scratch, 6.4 s fixed and about 2 s a million rows, extrapolated). The fit:
#              T0's round 2 took 28 m 14 s for 5800 epochs on 6064697 rows (r2_m300/e20000:
#              command.txt 19:46:24, fit.log 20:14:38), 0.29 s an epoch, and round 1 38 m 20 s
#              for 6800, 0.34 s. The density file is about 14.5 M to 15.03 M rows: 132716
#              corpus games at 109.5 kept rows a game, the fast check's sample of the pool's
#              first million rows (the listed games run about 227 rows against 115), to 113.3
#              a game, (15857005 - 225877) / 137991 from the preparation's records (S122's
#              sample.txt); 2.40 to 2.48 times T0's, so 0.70 to 0.84 s an epoch (inferred, by
#              rows): a patience stop at 5800 to 6800 epochs 1 h 7 m to 1 h 35 m, the 20000
#              cap 3 h 51 m to 4 h 40 m. Memory: S262's tuner held 1.96 GB at 266907900 trace
#              entries (adocs/data/S262_fits.txt); about 4.4 to 4.6 GB at the density file's
#              ~600 to ~623 M (inferred, by entries). Disk: the filtered file about 1.09 to
#              1.13 GB. Ceiling for a watcher: 9 h 30 m, over twice the cap's 4 h 40 m.
#   density80000  run only after a cap stop, so past 20000 epochs (3 h 51 m to 4 h 40 m) and at
#              most 80000, 15 h 26 m to 18 h 43 m (inferred, 0.70 to 0.84 s an epoch); the
#              filter again, about 40 s and 1.09 to 1.13 GB more. Ceiling for a watcher: 38 h.
# ============================================================================
set -uo pipefail

# The whole body is one brace group, read before any of it runs (S126_refit.sh's reason).
{

stage="${1:-}"
root="$(cd "$(dirname "$0")/../.." && pwd)"
main="$(dirname "$(git -C "$root" rev-parse --path-format=absolute --git-common-dir)")"
TUNING="${TUNING:-$main/.tuning}"
OUT_ROOT="${OUT_ROOT:-$TUNING/s126/close}"
L2="$TUNING/s126/l2"
BUILD="${BUILD:-$root/build}"
TUNE_BUILD="${TUNE_BUILD:-$root/build-tune}"
THREADS=12
NICE="${NICE:-0}"

FREE_NAMES="material,psqt,mobility,king_safety.shield,king_safety.files,passed_pawns,pawn_structure,piece_placement.bishop_pair,piece_placement.rook_open,piece_placement.rook_half_open,piece_placement.trapped,passed_advance,passed_kings,candidate_passers,isolated_backward,isolated_files,phalanx,supported,weak_unopposed,threat_pawn,threat_piece,threat_minor,hanging_piece,hanging_pawn,threat_king,threat_push,ks_checks,ks_weak,ks_storm,ks_curve.core,ks_curve.checks,ks_curve.weak"
FREEZE="mopup,endgame_scale,outposts,space,tempo,piece_placement.bad_bishop,doubled_files,backward_ranks,ks_defenders,ks_curve.defenders,king_safety.attackers"
K_FIT=1.3083
K_S122=1.2302
K_S122_CAND=1.2171
MARGIN_START=275
MARGIN=300
M_S083=0.000082
REF=162777c
COS_MIN=0.80
APART_MIN=200

# Every input a stage reads, `name path sha256`. A stage refuses on any mismatch.
INPUTS="
start_hpp      $L2/pre/k/k.hpp                          c1d4e4ce52ada0f9edfc4a9cae68ab9bc1ec449c60728affd30507acc9ffe38c
start_vector   $L2/pre/k/k.vector                       04ac8b0f0a25b592a049fe8e9a06a362916117e8d4919fab59466e9c3e0610e9
fit_hpp        $L2/fit/r2_m300/e20000/fit.hpp           858d3a6527b9607faf931e39f94ac9342dcbe4c455c9366e0ac2b83cb856dcf4
fit_vector     $L2/fit/r2_m300/e20000/fit.vector        6bc174433ba19b663c36fa358df6d96c3104859df22a02a127e3ab4a80c6c9f6
fit_command    $L2/fit/r2_m300/e20000/command.txt       744aa09e047369487a99de2487cb38bf8346af394e8f3485d1566b8c65728e68
fit_read       $L2/fit/r2_m300/e20000/read.txt          616db753c131685d22dac719072630a08154dd05bb8145b61e3e9bcb95d94ea5
decided        $L2/fit/decided.txt                      1f5ae3ca1d7c3a3eafd315cf5cdc6a7b6d93dfe382d2f35022aa2db81bb1866d
movement_fit   $L2/fit/movement.txt                     a8335a25ad14b31bcccf159e685a7e2cd780f8dfb27474d88e675e67f471a243
fixed_start    $L2/fit/fixed_start.txt                  21e0a18f985bead3856517ce5d7ae3d527f52d67454c08536ab2d6990bbdf881
fixed_cand     $L2/fit/fixed_candidate.txt              95eff70add1e180e7a29fb2c58d1b1a64f3dc66cc3a853d15ea023478861f120
frozen_tuner   $L2/fit/bin/tuner                        1b42bef6c7367da47d6160787b1f86198111d50c0766ff59f0511436e77ef3e2
frozen_census  $L2/fit/bin/margin_census                9c97a62b64f214434508aa45bb43a6a5db073080a07e6633629c27928046c7e5
corpus         $L2/corpus/corpus.tsv                    8edc7167d34657c0741cee23d50b646b5123720a2662a45acb03bf33e3549387
holdout        $L2/corpus/fixed_qs.tsv                  bc41d9ae308489440deec6f1f9451aecde0102f3e0bc465f8b09ac11d7e19296
ties           $L2/pre/ties/ties.txt                    27eead627761c9f3a12f2ed54cdd3c942468ac38bd5cf84d27c21e0b06e81b87
audit_pre      $L2/pre/audit/report.txt                 300f8d5b48564f435372ca469a0819da358a469a6c5dde2d0b2248b7a2bafa01
set_guard      $L2/fit/guard/guard/sample.tsv           49995f6b6d47c886f257a6b43897cb659344ea5a2674980b40fa08c510c2cee9
set_side       $L2/fit/guard/side/sample.tsv            34fdfd605dec89a2ddf4a44c2dd0a572989adfa70d05a65bf601e632576de3d4
set_fixed      $L2/fit/guard/fixed/sample.tsv           bc41d9ae308489440deec6f1f9451aecde0102f3e0bc465f8b09ac11d7e19296
k_guard        $L2/fit/guard/guard/k.txt                2dcd5ebd8dc54f08aa6ced05bef4bd37308ca813462b5f6491bc91f737d8cbfd
k_side         $L2/fit/guard/side/k.txt                 0dbe5957e4fd12e3d1b65d38ce47767abdb7b631a4e40fcc5105f3b8454da6b6
k_fixed        $L2/fit/guard/fixed/k.txt                f3345181056e1b09ec16f36baa4570a2f4a64dda71967601628ddd8d629f3b38
qs_train       $TUNING/s122/prepared/pool.tsv.qs.train  d8107153e7bcf6637fabb3c1eaddc7fcfe153180ed55fe42c79272e8940ea760
view_qs        $TUNING/s122/prepared/pool.tsv.qs.validation   faef5cd415abfb999c77f9754d0d1fbcd81fa572d04680b2b73e1bb9508936eb
view_root      $TUNING/s122/prepared/pool.tsv.root.validation c2182a342c447b2b51310877fd981c96810a01c225335384ce753a5879aab28d
view_pv        $TUNING/s122/prepared/pool.tsv.pv.validation   9d7d4df3657f2ab28a7e34cd536217e796a13d3adeece152bb3076575da86a36
ids_dec373     $TUNING/s126/corpus/ids.tsv              1312964640a3d2ba59a5e1fc8532cf0d74064c975c81a0e53b7e58229d2b2730
ids_h          $L2/corpus/ids.tsv                       121cea5289398cd855a1e31025f7d28dad50622b5b2df35af8e996bfee258ac9
verify_fit     $main/.tuning/verify_fit.py              a92b8e0fd12809f474d7137cf79fe97cf8057e8c67af47682ad4193c1ffeb248
"

marker="S126-CLOSE"
finished=0
done_note=""
reason="the stage stopped before its last check"
trap 'if (( finished )); then echo "$marker-DONE ${stage:-none}${done_note:+ $done_note}"; else echo "$marker-FAILED ${stage:-none} $reason"; fi' EXIT
trap 'reason="stopped by a signal"; exit 143' TERM INT HUP

say() { echo "$*"; }
fail() { reason="$*"; say "$*"; exit 1; }
sha_of() { sha256sum "$1" | cut -d' ' -f1; }
timeout_cmd=timeout
command -v timeout > /dev/null 2>&1 || timeout_cmd=gtimeout

# The path of input NAME.
input() { awk -v n="$1" '$1 == n { print $2 }' <<< "$INPUTS"; }

# Every input in NAMES against its pinned sha256 ("-" pins nothing: the file is read for its
# text and printed). Prints one line each; returns 1 on the first mismatch.
check_inputs() {
  local name path want got
  for name in "$@"; do
    path=$(input "$name"); want=$(awk -v n="$name" '$1 == n { print $3 }' <<< "$INPUTS")
    [[ -n "$path" && -f "$path" ]] || { say "refused: input $name, '$path', is not a file"; return 1; }
    if [[ "$want" == - ]]; then
      say "input     $name $path (read, not pinned)"
      continue
    fi
    got=$(sha_of "$path")
    [[ "$got" == "$want" ]] || { say "refused: input $name, $path, sha256 $got, not the pinned $want"; return 1; }
    say "input     $name sha256 ${got:0:16}... $path"
  done
}

engine_id() {
  { printf 'uci\nquit\n' | "$timeout_cmd" -k 1 5 "$1" 2> /dev/null | sed -n 's/^id name //p' | head -1 | tr -d '\r'; } || true
}
bench_of() {
  printf 'bench\nquit\n' | "$1" 2> /dev/null | grep -E '^[0-9]+ nodes [0-9]+ nps$' | tail -1 | cut -d' ' -f1
}
head_bench() {
  git -C "$root" log --format=%B -n 100 HEAD | grep -E '^Bench: [0-9]+$' | head -1 | cut -d' ' -f2 || true
}

# DIR is a clean build of HEAD (tune when WANT_TUNE is 1), its chesso's stamp clean at a
# commit whose src/, tools/, tests/ and build files are HEAD's, its bench HEAD's Bench:
# line, every binary named no older than the trace library; and the tree holds the fit.
# The tools are bound to the stamp too: cmake/build_info.cmake rewrites
# generated/chesso_build_info.hpp on every build, and only when the commit or its
# -dirty mark moves, and the trace library every tool links depends on it
# (src/CMakeLists.txt). The header must name the commit chesso answers, and chesso, the
# library and every binary named must be no older than it: a binary linked before the
# stamp last moved -- a --target chesso rebuild after a commit, the tools left behind --
# is refused, and one linked after it was built by a build that saw this stamp.
build_line=""
check_build() {
  local dir="$1" want_tune="$2" lib="$1/src/libchesso_engine_trace.a" got token bare head want bench bin
  local info="$1/generated/chesso_build_info.hpp" stamp
  shift 2
  [[ -f "$dir/CMakeCache.txt" && -x "$dir/src/chesso" && -f "$lib" && -f "$info" ]] ||
    { say "refused: $dir holds no CMakeCache.txt, src/chesso, the trace library and generated/chesso_build_info.hpp"; return 1; }
  grep -qx 'CMAKE_BUILD_TYPE:STRING=Release' "$dir/CMakeCache.txt" || { say "refused: $dir is not configured Release"; return 1; }
  if (( want_tune )); then
    grep -qx 'CHESSO_TUNE:BOOL=ON' "$dir/CMakeCache.txt" || { say "refused: $dir is not the tune build"; return 1; }
  else
    ! grep -qx 'CHESSO_TUNE:BOOL=ON' "$dir/CMakeCache.txt" || { say "refused: $dir is the tune build"; return 1; }
  fi
  for bin in "$@"; do
    [[ -x "$bin" ]] || { say "refused: no $bin"; return 1; }
    [[ ! "$bin" -ot "$lib" ]] || { say "refused: $bin is older than $lib; rebuild $dir"; return 1; }
  done
  for bin in "$dir/src/chesso" "$lib" "$@"; do
    [[ ! "$bin" -ot "$info" ]] || { say "refused: $bin is older than $info, the stamp; rebuild $dir"; return 1; }
  done
  got=$(engine_id "$dir/src/chesso")
  [[ "$got" == Chesso\ * ]] || { say "refused: $dir/src/chesso says 'id name $got'"; return 1; }
  token="${got#Chesso }"; token="${token%% *}"; bare="${token%-dirty}"
  [[ "$bare" == "$token" ]] || { say "refused: $dir/src/chesso says '$token': built from uncommitted edits"; return 1; }
  stamp=$(sed -n 's/^#define CHESSO_BUILD_COMMIT "\(.*\)"$/\1/p' "$info")
  [[ "$stamp" == "$token" ]] || { say "refused: $info names '$stamp', $dir/src/chesso '$token'; rebuild $dir"; return 1; }
  if (( want_tune )); then
    [[ "$got" == *" tune" ]] || { say "refused: $dir/src/chesso says 'id name $got', not the tune build"; return 1; }
  fi
  git -C "$root" rev-parse --verify --quiet "$bare^{commit}" > /dev/null || { say "refused: the stamp '$bare' names no commit"; return 1; }
  head=$(git -C "$root" rev-parse --short HEAD)
  git -C "$root" diff --quiet "$bare" HEAD -- src tools tests CMakeLists.txt cmake ||
    { say "refused: $dir was built at $bare, whose sources are not HEAD $head's"; return 1; }
  want=$(head_bench)
  bench=$(bench_of "$dir/src/chesso")
  [[ "$bench" =~ ^[0-9]+$ && "$bench" == "$want" && "$want" == 4299093 ]] ||
    { say "refused: $dir/src/chesso benches '$bench', HEAD's Bench: line '$want', the landing's 4299093"; return 1; }
  python3 -B "$(input verify_fit)" "$(input fit_hpp)" --root "$root" > "$TMPDIR_STAGE/verify_fit.txt" 2>&1 ||
    { cat "$TMPDIR_STAGE/verify_fit.txt"; say "refused: $root does not hold T0's 1214 values"; return 1; }
  build_line="$dir: id '$got', built at $bare (sources HEAD $head's), bench $bench; verify_fit: $(tail -1 "$TMPDIR_STAGE/verify_fit.txt")"
  say "build     $build_line"
}

# The start's header is 162777c's constants (REF, whose evaluation files are f75e546's).
check_start() {
  local tree="$TMPDIR_STAGE/ref_src"
  mkdir -p "$tree" && git -C "$root" archive "$REF" src | tar -x -C "$tree" ||
    { say "refused: cannot export $REF's src/"; return 1; }
  python3 -B "$(input verify_fit)" "$(input start_hpp)" --root "$tree" > "$TMPDIR_STAGE/verify_start.txt" 2>&1 ||
    { cat "$TMPDIR_STAGE/verify_start.txt"; say "refused: pre/k/k.hpp is not $REF's constants"; return 1; }
  say "start     pre/k/k.hpp is $REF's constants: $(tail -1 "$TMPDIR_STAGE/verify_start.txt")"
}

# The frozen binary NAME, its sha256 pinned and its .sha256 sidecar agreeing.
check_frozen() {
  local path; path=$(input "$1")
  [[ -x "$path" && "$(cat "$path.sha256")" == "$(sha_of "$path")" ]] ||
    { say "refused: $path is not the binary the fit froze"; return 1; }
}

# A stage's output directory: new, under OUT_ROOT. Sets OUT and TMPDIR_STAGE.
open_out() {
  OUT="$OUT_ROOT/$stage"
  [[ ! -e "$OUT" ]] || fail "refused: $OUT exists; a reading is never written over"
  TMPDIR_STAGE="$OUT_ROOT/.$stage.checks.$$"
  mkdir -p "$TMPDIR_STAGE" || fail "cannot make $TMPDIR_STAGE"
}
commit_out() {
  mkdir -p "$OUT" || fail "cannot make $OUT"
  mv "$TMPDIR_STAGE"/* "$OUT"/ 2> /dev/null
  rmdir "$TMPDIR_STAGE"
  TMPDIR_STAGE="$OUT"
}

mse_of() { awk '!/^#/ { r += $3; s += $4 } END { if (r) printf "%.6f %d\n", s / r, r }' "$1"; }

# --- the stages -------------------------------------------------------------------

inputs_stage() {
  check_inputs $(awk 'NF == 3 { print $1 }' <<< "$INPUTS") || fail "refused: an input"
  done_note="every input holds its sha256; nothing written"
}

k_stage() {
  local tuner="$TUNE_BUILD/tools/tuner" frozen holdout corpus k_rep k_cand k_cand275
  open_out
  check_inputs corpus holdout frozen_tuner start_hpp fit_hpp movement_fit verify_fit || fail "refused: an input"
  check_frozen frozen_tuner || fail "refused: the frozen tuner"
  check_build "$TUNE_BUILD" 1 "$tuner" || fail "refused: the build"
  frozen=$(input frozen_tuner); corpus=$(input corpus); holdout=$(input holdout)
  commit_out
  k_of() {  # BIN MARGIN NAME -> K
    nice -n "$NICE" "$1" --data "$corpus" --holdout "$holdout" --only all --freeze "$FREEZE" --hold-levels \
        --margin "$2" --epochs 0 --threads "$THREADS" --out "$OUT/$3.hpp" --vector "$OUT/$3.vector" > "$OUT/$3.log" 2>&1 ||
      { echo "the K run $3 failed; $OUT/$3.log" >&2; return 1; }
    sed -n 's/^fitted K = \([0-9.]*\)$/\1/p' "$OUT/$3.log"
  }
  {
    echo "S126 close k, DEC-371 (4), $(date -Is)"
    echo "build     $build_line"
    echo "frozen    $frozen sha256 $(sha_of "$frozen") (f75e546, the fit's)"
    echo "command   <tuner> --data $corpus --holdout $holdout --only all --freeze $FREEZE --hold-levels --margin M --epochs 0 --threads $THREADS"
  } > "$OUT/k.txt"
  k_rep=$(k_of "$frozen" "$MARGIN_START" reproduce) || fail "the frozen tuner's K run failed"
  [[ "$k_rep" == "$K_FIT" ]] || fail "refused: the fit's frozen tuner reads K $k_rep at margin $MARGIN_START, not the $K_FIT it held"
  k_cand=$(k_of "$tuner" "$MARGIN" candidate) || fail "the candidate's K run failed"
  k_cand275=$(k_of "$tuner" "$MARGIN_START" candidate_m275) || fail "the candidate's K run at $MARGIN_START failed"
  [[ "$k_cand" =~ ^[0-9]+\.[0-9]+$ && "$k_cand275" =~ ^[0-9]+\.[0-9]+$ ]] || fail "a K run printed no K"
  {
    echo "K at the start, the fit's frozen tuner, margin $MARGIN_START: $k_rep (reproduces the $K_FIT held)"
    echo "K at the candidate, HEAD's tuner, margin $MARGIN: $k_cand"
    echo "K at the candidate, HEAD's tuner, margin $MARGIN_START, deciding nothing: $k_cand275"
    awk -v s="$K_FIT" -v c="$k_cand" -v c2="$k_cand275" -v a="$K_S122" -v b="$K_S122_CAND" 'BEGIN {
      printf "scale     K_start (margin 275) / K_cand (margin 300) %.4f; K_cand / K_start %.4f\n", s / c, c / s
      printf "beside    K_start / K_cand, both at margin 275, deciding nothing: %.4f\n", s / c2
      printf "S122      K_cand / %s (S122 at 7fe9f89) %.4f; K_cand / %s (S122 candidate) %.4f\n", a, c / a, b, c / b }'
    echo "pieces    $(grep '^pieces ' "$(input movement_fit)" | sed 's/^pieces *//')"
    grep -E '^(trace|start:)' "$OUT/candidate.log" | sed 's/^/candidate /'
  } | tee -a "$OUT/k.txt"
  echo "$k_cand" > "$OUT/k_cand.txt"
  done_note="K_cand $k_cand (start $K_FIT), $OUT"
  finished=1
}

exact_stage() {
  local census="$TUNE_BUILD/tools/margin_census" holdout a b gain
  open_out
  check_inputs holdout fit_vector fit_hpp fit_read fixed_start fixed_cand verify_fit || fail "refused: an input"
  check_build "$TUNE_BUILD" 1 "$census" || fail "refused: the build"
  holdout=$(input holdout)
  commit_out
  {
    echo "S126 close exact, DEC-371 (7), $(date -Is)"
    echo "build     $build_line"
    echo "census    $census sha256 $(sha_of "$census")"
    echo "set       $holdout, the early stop's file (the fixed set's qs view less H's games), K $K_FIT, margin $MARGIN"
  } > "$OUT/exact.txt"
  nice -n "$NICE" "$census" --data "$holdout" --k "$K_FIT" --loss-margin "$MARGIN" --games "$OUT/landed.games" \
      --threads "$THREADS" > "$OUT/landed.log" 2>&1 || fail "the landed census failed; $OUT/landed.log"
  nice -n "$NICE" "$census" --data "$holdout" --vector "$(input fit_vector)" --k "$K_FIT" --loss-margin "$MARGIN" \
      --games "$OUT/vector.games" --threads "$THREADS" > "$OUT/vector.log" 2>&1 || fail "the vector census failed; $OUT/vector.log"
  a=$(grep -v '^#' "$OUT/landed.games" | sha_of /dev/stdin); b=$(grep -v '^#' "$OUT/vector.games" | sha_of /dev/stdin)
  [[ "$a" == "$b" ]] || fail "refused: the engine's own constants and fit.vector read different per-game losses"
  gain=$(python3 -B "$root/adocs/data/S126_refit.py" gain landed "$(input fixed_start)" "$OUT/landed.games") ||
    fail "the gain start -> landed is unreadable"
  {
    echo "landed    the engine's exact score at its own constants: mse $(mse_of "$OUT/landed.games") rows; fit.vector reads the same, game for game"
    echo "start     the fit's fixed_start.txt (f75e546's constants, the frozen census): mse $(mse_of "$(input fixed_start)") rows"
    echo "rounded   the fit's fixed_candidate.txt (fit.vector, the frozen census): mse $(mse_of "$(input fixed_cand)") rows"
    echo "float     the fit's own print: $(sed -n 's/.*\(validation [0-9.]* -> [0-9.]*\).*/\1/p' "$(input fit_read)") (start -> float best)"
    echo "gain      start -> landed: $gain"
  } | tee -a "$OUT/exact.txt"
  if [[ -f "$OUT_ROOT/k/k_cand.txt" ]]; then
    local kc; kc=$(cat "$OUT_ROOT/k/k_cand.txt")
    nice -n "$NICE" "$census" --data "$holdout" --k "$kc" --loss-margin "$MARGIN" --games "$OUT/landed_kcand.games" \
        --threads "$THREADS" > "$OUT/landed_kcand.log" 2>&1 || fail "the census at K_cand failed"
    echo "beside    at K_cand $kc, deciding nothing: mse $(mse_of "$OUT/landed_kcand.games") rows" | tee -a "$OUT/exact.txt"
  fi
  done_note="mse $(mse_of "$OUT/landed.games" | cut -d' ' -f1), $OUT"
  finished=1
}

audit_stage() {
  local fa="$BUILD/tools/feature_audit" rc
  open_out
  check_inputs corpus audit_pre fit_hpp verify_fit || fail "refused: an input"
  check_build "$BUILD" 0 "$fa" || fail "refused: the build"
  commit_out
  {
    echo "S126 close audit, DEC-371 (5), (7), $(date -Is)"
    echo "build     $build_line"
    echo "audit     $fa sha256 $(sha_of "$fa")"
    echo "command   feature_audit --data $(input corpus) --free $FREE_NAMES --no-columns"
  } > "$OUT/audit.txt"
  nice -n "$NICE" "$fa" --data "$(input corpus)" --free "$FREE_NAMES" --no-columns > "$OUT/report.txt" 2>&1 ||
    fail "feature_audit failed; $OUT/report.txt"
  python3 -u -B "$root/adocs/data/S126_audit_check.py" "$OUT/report.txt" > "$OUT/check.txt" 2>&1
  rc=$?
  {
    cat "$OUT/check.txt"
    echo "== identities, the candidate then the pre-fit report"
    grep -E '^identities: (rank over|the free set)' "$OUT/report.txt"
    grep -E '^identities: (rank over|the free set)' "$(input audit_pre)" | sed 's/^/pre-fit   /'
    echo "== collinearity, the candidate | the pre-fit report"
    paste -d'|' <(sed -n '/^collinearity:/,$p' "$OUT/report.txt") <(sed -n '/^collinearity:/,$p' "$(input audit_pre)")
  } | tee -a "$OUT/audit.txt"
  # The checker ends `audit-check: pass` (exit 0) or raises SystemExit with `audit-check:
  # the identity rule fails: ...` (exit 1); anything else -- a traceback, another exit --
  # is a crash of the checker and reads nothing.
  if (( rc == 0 )) && grep -qx 'audit-check: pass' "$OUT/check.txt"; then
    done_note="the rule passes at the candidate, $OUT"
  elif (( rc == 1 )) && ! grep -q '^Traceback' "$OUT/check.txt" &&
       grep -q '^audit-check: the identity rule fails: ' "$OUT/check.txt"; then
    done_note="FINDING: the audit rule does not pass at the candidate (DEC-371 (5)), $OUT/check.txt"
  else
    fail "S126_audit_check.py did not run to a verdict (exit $rc); $OUT/check.txt"
  fi
  finished=1
}

collinear_stage() {
  local bin cols pairs out_cf kg ks kf verdict
  open_out
  check_inputs corpus start_vector fit_vector frozen_census set_guard set_side set_fixed k_guard k_side k_fixed fit_hpp verify_fit ||
    fail "refused: an input"
  check_frozen frozen_census || fail "refused: the frozen census"
  check_build "$TUNE_BUILD" 1 || fail "refused: the build"
  commit_out
  bin="$OUT/S126_phase3_rows"
  nice -n 19 g++ -O2 -DNDEBUG -std=gnu++20 -march=native -DCHESSO_TRACE -DCHESSO_TUNE -I "$root/src" -I "$root/tools" \
      -I "$TUNE_BUILD/generated" "$root/adocs/data/S126_phase3_rows.cpp" "$TUNE_BUILD/src/libchesso_engine_trace.a" \
      -lpthread -o "$bin" > "$OUT/build.log" 2>&1 || fail "S126_phase3_rows did not build; $OUT/build.log"
  pairs="$OUT/pairs.txt"; cols="$OUT/columns.txt"; out_cf="$OUT/cf"
  python3 -B -c '
import sys
sys.path.insert(0, sys.argv[1])
from S126_phase3_columns import COLUMNS, INDEX
for i, (name, cell) in enumerate(COLUMNS):
    if name.endswith("_mg") and (name[:-3] + "_eg", cell) in INDEX:
        print(i, INDEX[(name[:-3] + "_eg", cell)])
' "$root/adocs/data" > "$pairs" || fail "the pairs could not be listed"
  kg=$(cat "$(input k_guard)"); ks=$(cat "$(input k_side)"); kf=$(cat "$(input k_fixed)")
  {
    echo "S126 close collinear, DEC-371 (5), $(date -Is); the rule in adocs/data/S126_close_readings.sh's header"
    echo "build     $build_line"
    echo "rows      $bin sha256 $(sha_of "$bin"), adocs/data/S126_phase3_rows.cpp sha256 $(sha_of "$root/adocs/data/S126_phase3_rows.cpp")"
    echo "pairs     $(grep -c . "$pairs") middlegame-endgame pairs, $pairs"
    echo "sets      guard K $kg, side K $ks, fixed K $kf; fresh = guard + side; margin $MARGIN"
  } > "$OUT/collinear.txt"
  nice -n "$NICE" "$bin" --data "$(input corpus)" --a "$(input start_vector)" --b "$(input fit_vector)" --k "$K_FIT" \
      --margin "$MARGIN" --threads "$THREADS" --columns "$cols" --pairs "$pairs" > "$OUT/columns.log" 2>&1 ||
    fail "S126_phase3_rows failed; $OUT/columns.log"
  nice -n "$NICE" python3 -B "$root/adocs/data/S126_phase3.py" counterfactuals --census "$(input frozen_census)" \
      --start "$(input start_vector)" --cand "$(input fit_vector)" --support "$cols" --margin "$MARGIN" --out "$out_cf" \
      --set "guard=$(input set_guard):$kg" --set "side=$(input set_side):$ks" --set "fixed=$(input set_fixed):$kf" \
      --fresh guard,side --posthoc > "$OUT/counterfactuals.txt" 2>&1 || fail "the counterfactuals failed; $OUT/counterfactuals.txt"
  cat "$OUT/counterfactuals.txt" | tee -a "$OUT/collinear.txt"
  # C2's group: its pair count from the posthoc line, its fresh verdict from the group's block.
  verdict=$(awk '/^group C2 /{g=1} g && /^   fresh /{print; exit}' "$OUT/counterfactuals.txt")
  if grep -qE '^group C2 [^:]*: 0 columns' "$OUT/counterfactuals.txt"; then
    done_note="no pair at cos >= $COS_MIN moved apart from its row by $APART_MIN or more (C2 empty), $OUT"
  elif [[ -z "$verdict" ]]; then
    fail "no fresh verdict for C2 in $OUT/counterfactuals.txt"
  elif [[ "$verdict" == *"moved at flat gain"* ]]; then
    done_note="FINDING: C2's near-collinear pairs moved apart at flat gain (DEC-371 (5)): $verdict"
  else
    done_note="C2's pairs did not move apart at flat gain: $verdict"
  fi
  echo "rule      $done_note" | tee -a "$OUT/collinear.txt"
  finished=1
}

movement_stage() {
  open_out
  check_inputs start_hpp fit_hpp movement_fit verify_fit || fail "refused: an input"
  check_start || fail "refused: the start"
  python3 -B "$(input verify_fit)" "$(input fit_hpp)" --root "$root" > "$TMPDIR_STAGE/verify_fit.txt" 2>&1 ||
    fail "refused: $root does not hold T0's 1214 values"
  commit_out
  python3 -B "$root/adocs/data/S126_refit.py" movement "$(input start_hpp)" "$(input fit_hpp)" > "$OUT/movement.txt" ||
    fail "the movement reading failed"
  cmp -s "$OUT/movement.txt" "$(input movement_fit)" || fail "refused: the re-derived table differs from the fit's movement.txt"
  {
    echo "# S126's per-group movement (DEC-371 (7)), re-derived $(date -Is) by adocs/data/S126_refit.py movement"
    echo "# from pre/k/k.hpp ($REF's constants, verify_fit on its src/) to T0's fit.hpp (sha256 858d3a65..., this tree's"
    echo "# constants since d011b158, verify_fit 1214 of 1214); byte for byte the fit's own movement.txt"
    echo "# (sha256 $(sha_of "$(input movement_fit)"))."
    cat "$OUT/movement.txt"
  } > "$OUT/S126_movement.txt"
  tail -1 "$OUT/movement.txt"
  done_note="$(tail -1 "$OUT/movement.txt"); for the tree: $OUT/S126_movement.txt"
  finished=1
}

density_stage() {
  local epochs="$1" rows tuner census cmd fit_dir d se rc
  if [[ "$epochs" != 20000 ]]; then
    grep -q ': stopped cap, cap 20000,' "$OUT_ROOT/density/read.txt" 2> /dev/null ||
      fail "refused: the $epochs-epoch re-run is owed only after density stopped on the 20000 cap ($OUT_ROOT/density/read.txt)"
  fi
  open_out
  check_inputs qs_train view_qs view_root view_pv ids_dec373 ids_h corpus holdout ties frozen_tuner frozen_census fit_command \
    fixed_cand || fail "refused: an input"
  check_frozen frozen_tuner && check_frozen frozen_census || fail "refused: a frozen binary"
  [[ "$(df -Pk "$OUT_ROOT" | awk 'NR == 2 { print int($4 / 1048576) }')" -ge 5 ]] || fail "refused: under 5 GB free under $OUT_ROOT"
  commit_out
  rows="$OUT/qs_train_l2.tsv"
  # The rows: every qs row of the training games that the corpus's own preparation admits
  # (the header's (1) to (3)); the game ids must be exactly the training corpus's.
  python3 -B -c '
import os, sys
qs, dec373, h, corpus, out = sys.argv[1:6]
views = sys.argv[6:9]

def position(line, path):
    # tools/tuner_split.hpp row_position(): the FEN field (before the first tab), its
    # first four whitespace-separated fields joined by one space; corpus_split.py position().
    parts = line.split(b"\t", 1)[0].split()
    if len(parts) < 4:
        print(f"refused: no position in a row of {path}: {line[:120]!r}")
        sys.exit(1)
    return b" ".join(parts[:4])

held = set()
view_rows = 0
for path in views:
    with open(path, "rb") as source:
        for line in source:
            if not line.strip():
                continue
            held.add(position(line, path))
            view_rows += 1
leave = {line.split(b"\t")[0].strip() for line in open(dec373, "rb") if line.strip()}
leave |= {f[1] for f in (l.rstrip(b"\n").split(b"\t") for l in open(h, "rb") if l.strip()) if f[0] in (b"corpus", b"pool")}
want = set()
with open(corpus, "rb") as source:
    for line in source:
        if line.strip():
            want.add(line.split(b"\t", 5)[4])
listed_in_corpus = leave & want
if listed_in_corpus:
    print(f"refused: {len(listed_in_corpus)} listed games have a row in the corpus")
    sys.exit(1)
rows_in = on_view_all = 0
games_in = set()
n_leave = n_view = n_b = kept = 0
g_leave, g_view_seen, g_b, games = set(), set(), set(), set()
with open(qs, "rb") as source, open(out + ".tmp", "wb") as sink:
    for line in source:
        if not line.strip():
            continue
        rows_in += 1
        g = line.split(b"\t", 5)[4]
        games_in.add(g)
        on_view = position(line, qs) in held
        on_view_all += on_view
        if g in leave:
            n_leave += 1; g_leave.add(g); continue
        if on_view:
            n_view += 1; g_view_seen.add(g); continue
        if g not in want:
            n_b += 1; g_b.add(g); continue
        sink.write(line); kept += 1; games.add(g)
emptied = (games_in - g_leave) - games - g_b
print(f"views     {view_rows} rows of the three validation views, {len(held)} positions")
print(f"in        {rows_in} rows of {len(games_in)} games; {on_view_all} of them on a validation position "
      f"(S122 sample.txt dropped 225877 for one over the games its sample read)")
print(f"(1)       {n_leave} rows of {len(g_leave)} listed games leave ({len(leave)} ids listed)")
print(f"(2)       {n_view} rows of the rest on a validation position leave, from {len(g_view_seen)} games; "
      f"{len(emptied)} games keep no row")
print(f"(3)       {n_b} rows of {len(g_b)} games with no row in the corpus leave")
if games != want:
    print(f"refused: the density file holds {len(games)} games, the corpus {len(want)}; "
          f"{len(want - games)} corpus games have no row here")
    sys.exit(1)
os.rename(out + ".tmp", out)
print(f"density   {out}: {kept} rows of {len(games)} games, the corpus game set exactly")
' "$(input qs_train)" "$(input ids_dec373)" "$(input ids_h)" "$(input corpus)" "$rows" \
    "$(input view_qs)" "$(input view_root)" "$(input view_pv)" > "$OUT/rows.txt" 2>&1
  rc=$?
  cat "$OUT/rows.txt"
  (( rc == 0 )) || fail "refused: the density rows (see $OUT/rows.txt)"
  echo "rows      sha256 $(sha_of "$rows")" | tee -a "$OUT/rows.txt"
  tuner=$(input frozen_tuner); census=$(input frozen_census); fit_dir="$OUT/fit"; mkdir -p "$fit_dir"
  # T0's decided round's command, --data and the two outputs replaced, nothing else; in
  # density80000 also --epochs 20000 made 80000.
  cmd=$(sed -n 's/^command   tuner //p' "$(input fit_command)")
  [[ "$cmd" == "--data $(input corpus) --holdout $(input holdout) "*"--k $K_FIT --margin $MARGIN "*" --epochs 20000 "*"--threads 12 --out "* ]] ||
    fail "refused: the fit's command.txt is not T0's round 2 as pinned"
  cmd=${cmd/"--data $(input corpus)"/"--data $rows"}
  cmd=${cmd/" --epochs 20000 "/" --epochs $epochs "}
  cmd=${cmd% --out *}" --out $fit_dir/fit.hpp --vector $fit_dir/fit.vector"
  {
    echo "S126 close density, DEC-371 (1), $(date -Is)"
    echo "tuner     $tuner sha256 $(sha_of "$tuner") (the fit's frozen, f75e546)"
    echo "command   tuner $cmd"
  } | tee "$OUT/density.txt"
  # shellcheck disable=SC2086
  nice -n "$NICE" "$tuner" $cmd > "$fit_dir/fit.log" 2>&1 || fail "the density fit failed; $fit_dir/fit.log"
  grep -E '^(trace|best:)' "$fit_dir/fit.log" | tee -a "$OUT/density.txt"
  python3 -B "$root/adocs/data/S126_refit.py" fit-read "$fit_dir/fit.log" > "$OUT/read.txt" || fail "the density fit's log is unreadable"
  tee -a "$OUT/density.txt" < "$OUT/read.txt"
  nice -n "$NICE" "$census" --data "$(input holdout)" --vector "$fit_dir/fit.vector" --k "$K_FIT" --loss-margin "$MARGIN" \
      --games "$OUT/density.games" --threads "$THREADS" > "$OUT/density_census.log" 2>&1 || fail "the density census failed"
  python3 -B "$root/adocs/data/S126_refit.py" gain density "$(input fixed_cand)" "$OUT/density.games" > "$OUT/gain.txt" ||
    fail "the density gain is unreadable"
  read -r _ _ d se _ _ < "$OUT/gain.txt"
  {
    echo "T0        mse $(mse_of "$(input fixed_cand)") rows (fixed_candidate.txt)"
    echo "density   mse $(mse_of "$OUT/density.games") rows"
    echo "gain      T0 -> density, by game: $(cat "$OUT/gain.txt"); m $M_S083"
  } | tee -a "$OUT/density.txt"
  if grep -q ': stopped cap,' "$OUT/read.txt"; then
    if [[ "$epochs" == 20000 ]]; then
      done_note="CAP: stopped on the 20000 cap; the reading is density80000's (DEC-371 (5)); here d $d +/- $se, deciding nothing, $OUT"
    else
      done_note="CAP: stopped on the $epochs cap; stops for the coordinator (DEC-371 (5)); d $d +/- $se, deciding nothing, $OUT"
    fi
  elif awk -v d="$d" -v m="$M_S083" 'BEGIN { exit !(d > m) }'; then
    done_note="FINDING: the density reading at $epochs epochs beats 46 a game by $d, more than m $M_S083 (DEC-371 (1)), $OUT"
  else
    done_note="d $d +/- $se at $epochs epochs, not more than m $M_S083, $OUT"
  fi
  finished=1
}

TMPDIR_STAGE="${TMPDIR:-/tmp}"
case "$stage" in
  inputs) inputs_stage; finished=1 ;;
  k) k_stage ;;
  exact) exact_stage ;;
  audit) audit_stage ;;
  collinear) collinear_stage ;;
  movement) movement_stage ;;
  density) density_stage 20000 ;;
  density80000) density_stage 80000 ;;
  *) fail "usage: S126_close_readings.sh inputs|k|exact|audit|collinear|movement|density|density80000" ;;
esac
exit 0
}
