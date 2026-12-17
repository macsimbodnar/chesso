#define DOCTEST_CONFIG_IMPLEMENT_WITH_MAIN
#include <doctest.h>
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <memory>
#include <string>
#include <vector>
#include "bitboard.hpp"
#include "data_structures.hpp"
#include "evaluation.hpp"
#include "search.hpp"
#include "test_endgame_positions.hpp"
#include "test_eval_positions.hpp"
#include "test_helpers.hpp"
#include "test_walked_counts.hpp"
#include "tuner_trace.hpp"

// The trace build's contract, S262. The tuner fits a sum over what evaluate()
// recorded (src/eval_trace.hpp, tools/tuner_trace.hpp), and that sum is only
// evaluate() while two things hold, which this file checks on the positions
// it can carry -- tools/tuner checks the first on every corpus row it loads:
//
//   the identity  the trace, scored with the engine's integer tapers and
//                 clamp at the weights the engine was built with, is
//                 evaluate() exactly;
//   the meaning   every recorded coefficient is the count its index names,
//                 against counts taken outside the trace -- the engine's own
//                 per-colour accessors, the board's bitboards, and for
//                 mobility, which has no accessor, the ray walk in
//                 tests/test_walked_counts.hpp (the mirror's until S276),
//                 cell by cell of S121's table.
//
// The second is not implied by the first. A coefficient recorded against the
// wrong index is invisible to the identity wherever the two weights involved
// are equal, as backward's flat and isolated_backward are since S125's close,
// and tempo and piece placement's two bad bishop columns ship at zero, where
// any coefficient at all satisfies it, as S123's whole family did until its fit
// shipped on its SPRT's H1, as S125's whole family did at its landing, and as
// its doubled pawns by file and backward pawns by rank do since its H1.

namespace
{

using tuner_trace::dataset_t;
using tuner_trace::row_trace_t;

game_t game;


struct trace_fixture_t
{
  trace_fixture_t() { initialize_game_const_data(&game); }
};


// Every position the cases below run over: the curated list, each mirrored so
// both sides are to move on every feature, and every position of the JSON
// suites -- which is where the clamp binds: their promotion and tactics cases
// put more pieces on a king than a game does.
std::vector<std::string> all_positions()
{
  std::vector<std::string> out;

  for (const std::string& fen : test_eval_positions::positions) {
    out.push_back(fen);
    out.push_back(mirror_fen(fen));
  }

  for (const std::string& fen : all_test_fens()) {
    out.push_back(fen);
  }

  return out;
}


// One position traced into a one-row dataset.
dataset_t trace_of(const std::string& fen, row_trace_t* trace)
{
  REQUIRE_MESSAGE(load_FEN(fen, &game), ("FEN: " + fen));

  std::string error;
  REQUIRE_MESSAGE(tuner_trace::trace_board(&game.board, trace, &error),
                  (fen + ": " + error));

  dataset_t data;
  tuner_trace::append_row(*trace, 0.5f, 0, 0, &data);
  return data;
}


// A trace's coefficient for one (term, index), 0 when the row has none.
int coefficient(const dataset_t& data, eval_trace::term_t term, size_t index)
{
  const uint32_t feature =
      tuner_trace::feature_table().base[term] + static_cast<uint32_t>(index);

  for (uint32_t j = data.offsets[0]; j < data.offsets[1]; ++j) {
    if (data.entries[j].feature == feature) { return data.entries[j].coef; }
  }

  return 0;
}


// The four rows pinned for the truncation bound rather than for a feature
// count. Named separately because "the pinned positions reach the truncation
// bound" has to be able to fail when *these* stop reaching it, which is a
// different statement from every position keeping inside it. S038,
// re-measured at S065 and at S076; in tests/test_eval_model.cpp against the
// mirror's score until S276 moved them here, against the smooth score the
// mirror's sum became. Until S083 they were also the four truncation rows of
// test_eval_positions, in the order listed there; S083's four live here
// alone, and the exact-reconstruction and within-bound cases below add them,
// mirrored, to their loops through positions_with_truncation_rows() (the
// within-bound case says why).
//
// GOLDEN (DEC-142): the four positions themselves, drawn from the rows that
// reach the maximum a chain of truncating divisions can produce. A residual
// belongs to the weights and not to the position (DEC-057), so a refit is
// expected to stop these four qualifying.
// Re-derive: build/tools/truncation_scan --data <corpus> --min 2.8, which
// prints `difference, phase, side to move, fen` per hit; the four are chosen
// from the hits at the maximum to span the taper with both sides to move, by
// adocs/data/S083_truncation_pick.py over the scan since S083.
// Measured 2026-09-10 on .tuning/selfplay_v2_dedup.tsv at the shipped weights,
// with the mirror's scan: 10795695 rows, 138331 past 2.0, 105 past 2.8, 33 at
// the maximum 2.875, and all four below are among them. Re-derived at S276
// (2026-10-13) with the trace's scan on the same corpus: 10795695 rows, 105
// past 2.8, 33 at 2.875, the 105 hit lines byte-identical to the mirror's, and
// all four below still among the 33 at phases 5, 11, 19 and 23 -- the four
// stand. The 2.0 column read 137108, which is ulp noise on the 60996 rows
// sitting at exactly 48/24 and asserts nothing here
// (adocs/data/S276_truncation_scan.txt). Re-derived at S083 on its corpus
// (6226944 rows, `.tuning/s083/curve/s0/cand_6226944_s1.tsv`) at its weights:
// 64 rows past 2.8, 15 at 2.875, 14 distinct positions; S076's four read
// 1.875, 1.708, 2.000 and 1.500 there and stopped qualifying, and
// adocs/data/S083_truncation_pick.py, the sentence above as a rule, took the
// four below at phases 5, 11, 17 and 23 (adocs/data/S083s_eval_only.txt, whose
// hits are adocs/data/S083r_truncation_scan.txt's line for line). Re-derived
// at S135 on the same corpus at its piece placement fit: 65 rows past 2.8, 13
// distinct positions at 2.875, phases 5 to 19; three of S083's four fell under
// 2.8 and the pick kept its phase 11 row and took three more, at phases 5, 17
// and 19 (adocs/data/S135_goldens.txt). Re-derived at S121 on the same corpus
// at its mobility table over its count: 77 rows past 2.8, 18 at 2.875 and 16
// distinct positions there, phases 5 to 23, the worst still 2.875 = 69/24, so
// three divisions still round (tempo zero; the table is one taper, as the
// linear term was); all four of S135's read under 2.8 (one at 1.958) and the
// pick took four new rows at phases 5, 11, 19 and 17
// (adocs/data/S121_goldens.txt). Re-derived at S123 on the same corpus at
// its passed pawn family's fit: 89 rows past 2.8, 18 at 2.875 and 16
// distinct positions there, phases 5 to 17, the worst still 2.875 = 69/24,
// so three divisions still round (tempo zero; the family is summed into the
// pawn terms' pair and shares their one taper); S121's four read 2.333,
// 2.625, 2.792 and 2.875 there, still green but three of them off the
// maximum, and the pick kept the phase 17 row and took three new ones at
// phases 5, 7 and 13 (adocs/data/S123_goldens.txt). Re-derived at S125 on the
// same corpus at its pawn structure family's fit: 111 rows past 2.8, 35 at
// 2.875 and 31 distinct positions there, phases 5 to 23, the worst still
// 2.875 = 69/24, so three divisions still round (tempo zero, so DEC-322's
// fourth does not arise; the family is summed into the pawn terms' pair and
// shares their one taper); of S123's four, two read 1.917 and 1.958 there,
// under 2.0, and the worst 2.75, under 2.8, and the pick took four new rows at
// phases 5, 11, 17 and 23 (adocs/data/S125_goldens.txt). Re-derived at S101 on
// the same corpus at its threat family's fit: 99 rows past 2.8, 27 at 2.875 and
// 26 distinct positions there, phases 5 to 23, the worst still 2.875 = 69/24,
// so three divisions still round (tempo zero, so DEC-322's fourth does not
// arise; the family is summed into mobility's pair and shares its one taper);
// of S125's four, three still read 2.875 and phase 23's 1.958, under 2.0, and
// the pick took four new rows at phases 5, 11, 17 and 17, the top target 23's
// White row at phase 17 because no White row at the maximum stands higher
// (adocs/data/S101_goldens.txt). Re-derived at S122 on the same corpus at
// its king safety family's fit, DEC-353's 1245 with LAZY_EVAL_MARGIN 275:
// 10411 rows past 2.8, the worst 3.690, past 69/24. The curve's four
// truncating divisions, T per king and per half, lose under one unit between
// them in each half and come off the 1/24 lattice, so the bound is 69/24 + 1
// = 3.875 while the curve is live (curve_is_live(), removed by DEC-355) and
// the scan's maximum is one row; S083_truncation_pick.py's dated amendment,
// written before it ran, then picks from the 3131 distinct positions past
// 72/24 = 3.0, a residual two taperings and the curve cannot reach. Of S101's
// four, one reads 3.252 and the others 1.891, 0.905 and under 2.8, and the
// pick took four new rows at phases 1, 9, 15 and 23, from 3.006 to 3.672
// (adocs/data/S122_goldens.txt). AMENDED 2026-11-06, DEC-355, written before
// the script ran: the scan reads each row less its own curve residual,
// tuner_trace::curve_residual() then |C| -- a lower bound on the taperings'
// loss only, the next amendment says why -- and S083_truncation_pick.py keeps
// the hits at the scan's
// largest reading as S083's rule wrote it, S122's branch past 3.0 unable to
// fire; the command is unchanged, and the clauses below read the same per-row
// quantity. Re-derived so (2026-11-06) on the same corpus at S122's constants,
// S124 at its identity: 6226944 rows, 88743 past 2.0, 66 past 2.8, 16 distinct
// positions at 2.875 = 69/24, phases 5 to 23, none past its own bound, the
// largest raw difference still 3.690. S122's four read 2.667, 2.625, 2.625 and
// 2.750 that way, past 2.0 and none past 2.8, and the pick took four new rows
// at phases 5, 11, 13 and 23, each at 2.875
// (adocs/data/S124_rebase_goldens.txt). AMENDED again 2026-11-06, the fast
// check's findings, written before the script ran: the residual is signed,
// and the scan reads |smooth - exact - C|, exactly the taperings' loss and on
// the 1/24 lattice wherever stage two's clamp does not bind, bounded by the
// same where it does; the pick keeps the hits at the scan's largest reading as
// above, the command unchanged. Re-derived so (2026-11-06) on the same corpus
// at the same constants: 108768 past 2.0, 105 past 2.8, 28 distinct positions
// at 2.875, phases 5 to 23, none past its own bound. The previous four still
// read 2.875, and the pick kept the phase 11 row and took three new ones at
// phases 5, 17 and 23, each at 2.875 (adocs/data/S124_rebase_goldens.txt).
// Re-derived at S126's refit, every constant at T0's fit with LAZY_EVAL_MARGIN
// 300, on the same corpus by the same command: 6226944 rows, 112042 past 2.0,
// 102 past 2.8, 24 distinct positions at 2.875, phases 5 to 23, none past its
// own bound, the largest raw difference 3.736. The previous four read 0.333,
// 1.292, 0.583 and 1.542 there, and the pick took four new rows at phases 5,
// 11, 19 and 19, each at 2.875 (adocs/data/S126_goldens.txt).
// Moves legitimately on: a refit, and a move of LAZY_EVAL_MARGIN -- the smooth
// score and evaluate() both clamp the tapered mobility-plus-king-safety sum at
// that margin, so while the clamp binds the two agree exactly and the residual
// this pins is not there to be measured. S085 raising it from 150 to 184 took
// the corpus from 99 rows past 2.8 to 105 at unmoved weights, which is half of
// what S206 bisected. Margin: each of the four is asserted past 2.0 and the
// worst of them past 2.8, against a maximum of 2.875 -- so the tightest of the
// two clauses has 0.075 of room, which is the point, and re-choosing four from
// a fresh scan is the re-derivation. Each row is read as its taperings' loss,
// |smooth - exact - C|, since DEC-355, the clauses and the maximum as
// written; from S122's
// landing to 2026-11-06 they read the raw difference, 3.0 and 3.6 against a
// flat 3.875, the four picked past 3.0.
// Property beside it: "the smooth score is within the truncation bound of the
// exact one", which holds over every position here rather than over four
// chosen rows -- but not at any weights: its bound is a function of how many
// taperings truncate, and a fitted tempo takes it from 3 x 23/24 to
// 4 x 23/24 = 3.833, which this case's precondition reports.
const std::vector<std::string> truncation_positions = {
    "2B5/1pp5/p5kp/n3p3/2PnP3/3P2P1/PP1K4/1R6 b - - 7 40",
    "4r2k/7p/BR1n4/3p4/PK1Ppq2/1N5P/5P2/8 w - - 0 38",
    "r1b2rk1/6pp/p3p3/1p1pPp1Q/5N2/PPqB4/2P3PP/R3R2K b - - 3 21",
    "r1b4r/pp3k2/2p5/P1Ppq3/4pN1p/4P2P/4BPP1/R2Q1RK1 w - - 0 22",
};


// all_positions() and the four pinned rows, each mirrored as that list's rows
// are. Since S083 the four live here and not in test_eval_positions, so the
// two cases that tie the trace to evaluate() -- exactly, and within the
// truncation bound -- take them from here, and the rows at the arithmetic
// maximum stay in both.
std::vector<std::string> positions_with_truncation_rows()
{
  std::vector<std::string> out = all_positions();

  for (const std::string& fen : truncation_positions) {
    out.push_back(fen);
    out.push_back(mirror_fen(fen));
  }

  return out;
}


// The bound the cases here hold a row to is tuner_trace::truncation_bound(),
// per row, the one definition tools/truncation_scan reads too, so the scan
// and these cases cannot disagree on a row's bound. S124, DEC-350 (1): a row
// whose cell is off F divides stage one once by M F, M = GAME_PHASE_MAX, which
// loses up to (M F - 1) / (M F) where taper()'s M lost (M - 1) / M, so its
// smooth and exact scores part by at most 2 (M - 1) / M + (M F - 1) / (M F)
// with tempo at zero; a row at F, every row of a landing at the identity,
// keeps 3 (M - 1) / M. Fitted tempo adds (M - 1) / M to either. DEC-355: S122's
// curve is read off the row's own difference, tuner_trace::curve_residual() C,
// the two kings' rounding losses in T(x) through king safety's taper with their
// sign -- under 1, and exactly 0 at the curve's seed -- so every row is held as
// |smooth - exact - C|, tuner_trace::taperings_loss(), to the taperings' bound
// alone. Until 2026-11-06 the curve added a flat 1 to the bound on every row
// while it was live, looser than the error it bounds on every row and blind to
// a residual under it (plants 9 and 10, the S124 step file); for a few hours
// that day it added |C|, a bound that held but left 2|C| unused where C and the
// taperings' loss part in sign (the fast check's finding 2).
//
// That reading is exactly the taperings' loss, on the 1/M lattice at F,
// wherever stage two's clamp does not bind, and the difference itself at the
// curve's seed.
double taperings_loss(const dataset_t& data,
                      const std::vector<int64_t>& weights,
                      double smooth,
                      double exact)
{ return tuner_trace::taperings_loss(data, 0, weights.data(), smooth - exact); }


// The row that shows the per-row bound is needed: S083's corpus at the forced
// build's cells, S124_FORCED's and the forced-cell case's below, has one row
// past 3 x 23/24 and none past DEC-350 (1)'s bound, this one, at 2.891927
// (adocs/data/S124_phase1_guards.txt, `truncation_scan` on that build). At F
// it is an ordinary row under 2.875. GOLDEN (DEC-142): re-derive by
// `truncation_scan --data <corpus> --min 2.875` on a build whose cells are
// those forced values, when they or the weights move.
// AMENDED 2026-11-06, DEC-355, written before the script ran: the scan reads
// each row less its own curve residual, so `--min 2.875` on the forced build
// prints the rows past the bound a row at F would have in their place, which
// only a row whose cell is off F can pass by more than an ulp (the next
// amendment); the golden is the hit with the
// largest reading, ties to the scan's first, and the cases add its mirror.
// With no hit there is no golden and the forced-cell precondition is red.
// AMENDED again 2026-11-06, the fast check's findings, written before the
// script ran: the scan reads |smooth - exact - C|, C the curve's signed
// residual, and prints a row only where that passes --min by more than 1e-6,
// so a row exactly at 69/24 is not printed and `--min 2.875` on the forced
// build prints only rows whose cell is off F; the golden is the hit with the
// largest reading, ties to the scan's first; with no hit there is no golden
// and the precondition, read past 2.875 + 1e-6, is red.
// Re-derived so (2026-11-06) on S083's corpus at S122's constants: one hit,
// this row, the same row the DEC-355 amendment's scan had picked (its first
// reading, |C| off |smooth - exact|, gave it 2.882772 among four rows at 69/24
// by an ulp). It reads 2.906576, 0.0316 past a row at F's 2.875 and 0.0098
// under its own 2.9163, raw difference 2.894674 with its curve residual
// -0.011902; 2.208333 at F. The phase-1 row, 8/5k2/8/5K2/5NRP/8/8/5r2 b,
// reads 1.9336 so (adocs/data/S124_rebase_goldens.txt).
// Re-derived at S126's refit on the same corpus by the same forced build (the
// plants patch placed by context, as S369 did): one hit past 2.875, this
// row, at 2.882812, phase 5; S124's row, "1k2r3/1pp5/p7/5q2/3Q4/2N3P1/5P2/
// 3R2K1 w", no longer passes 2.875 there and a revert of S126's paste puts it
// back (adocs/data/S126_goldens.txt).
const std::vector<std::string> cell_truncation_positions = {
    "8/8/7k/1r5P/6K1/1P1R2N1/8/8 b - - 10 54",
};

}  // namespace


// S278's minimized case: one position, the sink written by trace_board() from
// this translation unit and not from evaluation.cpp, which defines it. Until
// the sink was declared constinit (src/eval_trace.hpp says why) the sanitizer
// build stopped here with UBSan's "store to null pointer of type 'struct
// record_t *'" at an address that was not null. Only that build can fail it:
// no other build checks the address. Whether a write site shows it depends on
// the registers GCC picks there; trace_of() showed it on GCC 13.3, so the case
// goes through trace_of().
TEST_CASE_FIXTURE(trace_fixture_t,
                  "one position traced from outside evaluation.cpp")
{
  row_trace_t trace;
  const dataset_t data = trace_of(DEFAULT_POSITION, &trace);

  CHECK(data.offsets[1] > data.offsets[0]);
  CHECK(eval_trace::sink == nullptr);
}


// Every parameter is some feature's middlegame or endgame half, or since S122
// some engine group's input's, exactly once, and nothing else is. A parameter
// nothing reaches is one the fit can never move -- the silent failure the old
// per-term gradient blocks had -- and one two reach is a parameter two terms
// think they own.
TEST_CASE("the trace's features cover the parameter vector exactly once")
{
  const std::vector<tuner_trace::feature_t>& features =
      tuner_trace::feature_table().features;

  std::vector<int> owners(tuner_layout::PARAM_COUNT, 0);
  size_t untapered = 0;

  // S122's curve: its inputs are its own, and no feature reaches them.
  size_t group_inputs = 0;
  for (const tuner_trace::group_t& group : tuner_trace::engine_model().groups) {
    for (const auto& [mg, eg] : group.inputs) {
      REQUIRE(mg < tuner_layout::PARAM_COUNT);
      REQUIRE(eg < tuner_layout::PARAM_COUNT);
      owners[mg]++;
      owners[eg]++;
      group_inputs++;
    }
  }
  CHECK(group_inputs == tuner_layout::KS_CURVE_COUNT);

  // S124's factors: a product's, no feature's and no group's.
  for (size_t c = 0; c < tuner_layout::ENDGAME_SCALE_COUNT; ++c) {
    owners[tuner_layout::EGS_BASE + c]++;
  }

  for (const tuner_trace::feature_t& f : features) {
    REQUIRE(f.mg < tuner_layout::PARAM_COUNT);
    owners[f.mg]++;

    if (f.eg == tuner_trace::NO_PARAM) {
      untapered++;
      CHECK(f.site == tuner_trace::SITE_MATERIAL);
      continue;
    }

    REQUIRE(f.eg < tuner_layout::PARAM_COUNT);
    owners[f.eg]++;
    CHECK(f.site != tuner_trace::SITE_MATERIAL);
  }

  for (size_t p = 0; p < owners.size(); ++p) {
    CAPTURE(p);
    CHECK(owners[p] == 1);
  }

  // Only the piece values are untapered, and every term has a base.
  CHECK(untapered == tuner_layout::MATERIAL_COUNT);
  CHECK(tuner_trace::feature_table().base[eval_trace::TERM_COUNT] ==
        features.size());
}


TEST_CASE_FIXTURE(trace_fixture_t,
                  "the trace reconstructs evaluate() exactly, clamp included")
{
  const std::vector<int64_t> weights = tuner_trace::engine_weights();
  const int64_t margin = LAZY_EVAL_MARGIN;

  size_t checked = 0;
  size_t clamped_high = 0;
  size_t clamped_low = 0;

  // The pinned truncation rows with their mirrors as well, since S083: the
  // rows where the smooth and exact scores part most are where exact_score()
  // most needs to be evaluate().
  for (const std::string& fen : positions_with_truncation_rows()) {
    CAPTURE(fen);

    row_trace_t trace;
    const dataset_t data = trace_of(fen, &trace);

    const int engine = evaluate(&game.board);
    const int stm = (game.board.active_color == WHITE) ? 1 : -1;

    CHECK(tuner_trace::exact_score(data, 0, weights.data()) == stm * engine);
    CHECK(trace.engine_white == stm * engine);

    const tuner_trace::exact_parts_t parts =
        tuner_trace::exact_parts(data, 0, weights.data());
    const int64_t two = parts.mobility + parts.safety;
    if (two > margin) { clamped_high++; }
    if (two < -margin) { clamped_low++; }

    checked++;
  }

  // The precondition that makes the clamp part of the claim: it binds here,
  // from both sides. At f57b92f's weights and margin on 478 of the 2764
  // positions; a precondition and not a golden, since any count above zero
  // each way makes the point.
  CAPTURE(checked);
  CAPTURE(clamped_high);
  CAPTURE(clamped_low);
  CHECK(checked > 2000);
  CHECK(clamped_high > 0);
  CHECK(clamped_low > 0);
}


// S122's curve at weights that move it, which the case above cannot reach:
// at the seed both kings' x are the constant and the curve scores nothing, so
// exact_parts() could read the group's entries wrongly -- a count off by one,
// the wrong divisor or sign, a half or a side swapped -- and still equal
// evaluate() on every row. Here the curve's weights are forced, and the king
// safety part exact_parts() returns is held to the same arithmetic written
// again: the linear king safety halves summed from the row's features, and
// each king's T from the engine's own per-king counts (king_danger_counts(),
// the collecting instantiation, not the trace), divided and signed as
// src/evaluation.hpp states. The engine's search instantiation at such
// weights is a build of its own; the S122 step file records that one, read in
// a scratch build at forced weights.
TEST_CASE_FIXTURE(trace_fixture_t,
                  "the curve's integer arithmetic is reconstructed at weights "
                  "that move it")
{
  std::vector<int64_t> weights = tuner_trace::engine_weights();

  // Written here and derived from nothing outside this file: a curve whose
  // halves differ and whose x crosses zero on some sides (the negative
  // defenders' weight), so the max() is exercised as well.
  static const int64_t forced_mg[KS_CURVE_INPUTS] = {12, 37, 21, 29, 45, 11,
                                                     33, 27, 31, 41, 17, -60};
  static const int64_t forced_eg[KS_CURVE_INPUTS] = {-9, 13, 25, 19, 31, 7,
                                                     15, 23, 17, 29, 21, -35};
  for (int i = 0; i < KS_CURVE_INPUTS; ++i) {
    weights[tuner_layout::KSC_MG_BASE + static_cast<size_t>(i)] = forced_mg[i];
    weights[tuner_layout::KSC_EG_BASE + static_cast<size_t>(i)] = forced_eg[i];
  }

  const std::vector<tuner_trace::feature_t>& features =
      tuner_trace::feature_table().features;

  size_t checked = 0;
  size_t moved = 0;
  size_t flat_side = 0;
  size_t each_sign[2] = {0, 0};

  for (const std::string& fen : positions_with_truncation_rows()) {
    CAPTURE(fen);

    row_trace_t trace;
    const dataset_t data = trace_of(fen, &trace);

    king_danger_t danger;
    king_danger_counts(&game.board, &danger);

    int64_t mg = 0;
    int64_t eg = 0;
    for (uint32_t j = data.offsets[0]; j < data.offsets[1]; ++j) {
      const tuner_trace::entry_t e = data.entries[j];
      const tuner_trace::feature_t& f = features[e.feature];
      if (f.site != tuner_trace::SITE_KING_SAFETY) { continue; }
      mg += e.coef * weights[f.mg];
      eg += e.coef * weights[f.eg];
    }

    int64_t t_mg = 0;
    int64_t t_eg = 0;
    for (int king = 0; king < 2; ++king) {
      int64_t x_mg = 0;
      int64_t x_eg = 0;
      for (int i = 0; i < KS_CURVE_INPUTS; ++i) {
        x_mg += danger.curve[king][i] * forced_mg[i];
        x_eg += danger.curve[king][i] * forced_eg[i];
      }
      if (x_mg <= 0 || x_eg <= 0) { flat_side++; }

      // A king's T is taken off its own side: White's off White's score.
      const int64_t own = (king == WHITE) ? -1 : 1;
      const int64_t m = std::max<int64_t>(x_mg, 0);
      const int64_t n = std::max<int64_t>(x_eg, 0);
      t_mg += own * (m * m / KS_CURVE_DIVISOR);
      t_eg += own * (n * n / KS_CURVE_DIVISOR);
    }

    const int phase = game_phase(&game.board);
    const int64_t expected =
        ((mg + t_mg) * phase + (eg + t_eg) * (GAME_PHASE_MAX - phase)) /
        GAME_PHASE_MAX;

    const tuner_trace::exact_parts_t parts =
        tuner_trace::exact_parts(data, 0, weights.data());
    CHECK(parts.safety == expected);

    if (t_mg != 0 || t_eg != 0) {
      moved++;
      each_sign[(t_mg + t_eg > 0) ? 0 : 1]++;
    }
    checked++;
  }

  // The precondition: the curve moves the score here, both ways, and some
  // side sits on its flat part.
  CAPTURE(checked);
  CAPTURE(moved);
  CAPTURE(flat_side);
  CHECK(checked > 2000);
  CHECK(moved > 1000);
  CHECK(each_sign[0] > 100);
  CHECK(each_sign[1] > 100);
  CHECK(flat_side > 0);
}


// S124's factor at cells that move it, which the identity case cannot reach:
// at F every cell's term is zero, so exact_parts() could pick the wrong
// candidate, leave the material out of E1 or divide by 24 and still equal
// evaluate() on every row. Here every cell is forced off F, and the positional
// part exact_parts() returns is held to src/evaluation.hpp's arithmetic
// written again: the positional halves and the material summed from the
// row's features, and the cell from the engine's own counts
// (endgame_family_counts(), not the trace), picked by E1's sign. The engine's
// instantiation at such cells is a build of its own, read in a scratch build
// (the S124 step file, adocs/data/S124_phase1_plants.sh).
//
// Beside it, the smooth score against the exact one at those cells, inside
// DEC-350 (1)'s bound: a row in a cell divides once by T F, T =
// GAME_PHASE_MAX, losing up to (T F - 1) / (T F) where taper()'s T lost
// (T - 1) / T, so with tempo at zero the arithmetic maximum is 2 (T - 1) / T +
// (T F - 1) / (T F) on such a row and 3 (T - 1) / T on any other, each with
// the row's own curve residual on top (DEC-355,
// tuner_trace::truncation_bound()).
TEST_CASE_FIXTURE(trace_fixture_t,
                  "the factor's integer arithmetic is reconstructed at cells "
                  "that move it")
{
  std::vector<int64_t> weights = tuner_trace::engine_weights();
  std::vector<double> params(tuner_layout::PARAM_COUNT, 0.0);
  tuner_layout::starting_params(params.data());

  // Written here and derived from nothing outside this file: every cell off
  // F and no two alike, 0 among them, so a cell read for another shows.
  static const int64_t forced[ENDGAME_CELL_COUNT] = {
      64, 0, 24, 28, 68, 116, 96, 127, 120, 4, 40, 76, 92};
  for (int c = 0; c < ENDGAME_CELL_COUNT; ++c) {
    weights[tuner_layout::EGS_BASE + static_cast<size_t>(c)] = forced[c];
    params[tuner_layout::EGS_BASE + static_cast<size_t>(c)] =
        static_cast<double>(forced[c]);
  }

  const std::vector<tuner_trace::feature_t>& features =
      tuner_trace::feature_table().features;

  // A row at F's bound, truncation_bound()'s other branch: read against
  // worst_scaled, each cell row's taperings_loss(), so a cell row passes it
  // exactly where it passes the bound a row at F would have in its place
  // (DEC-355), and by more than tuner_trace::LATTICE_MARGIN, which a row
  // exactly at 3 (T - 1) / T does not (the fast check's finding 1).
  const bool tempo_unfitted = (tempo_mg == 0) && (tempo_eg == 0);
  const double t = GAME_PHASE_MAX;
  const double plain_bound =
      3.0 * (t - 1.0) / t + (tempo_unfitted ? 0.0 : (t - 1.0) / t);
  double worst_scaled = 0.0;

  size_t checked = 0;
  size_t moved = 0;
  size_t each_sign[2] = {0, 0};
  size_t per_cell[ENDGAME_CELL_COUNT] = {};
  double worst = 0.0;

  std::vector<std::string> fens = positions_with_truncation_rows();
  for (const std::string& fen : test_endgame_positions::population()) {
    fens.push_back(fen);
  }
  for (const std::string& fen : cell_truncation_positions) {
    fens.push_back(fen);
    fens.push_back(mirror_fen(fen));
  }

  for (const std::string& fen : fens) {
    CAPTURE(fen);

    row_trace_t trace;
    const dataset_t data = trace_of(fen, &trace);

    endgame_family_t family;
    endgame_family_counts(&game.board, &family);

    int64_t material = 0;
    int64_t mg = 0;
    int64_t eg = 0;
    for (uint32_t j = data.offsets[0]; j < data.offsets[1]; ++j) {
      const tuner_trace::entry_t e = data.entries[j];
      const tuner_trace::feature_t& f = features[e.feature];
      if (f.site == tuner_trace::SITE_MATERIAL) {
        material += e.coef * weights[f.mg];
      } else if (f.site == tuner_trace::SITE_POSITIONAL) {
        mg += e.coef * weights[f.mg];
        eg += e.coef * weights[f.eg];
      }
    }

    const int phase = game_phase(&game.board);
    const int64_t e1 = material + eg;
    const int cell = (e1 > 0)   ? family.cell[WHITE]
                     : (e1 < 0) ? family.cell[BLACK]
                                : ENDGAME_CELL_NONE;
    const int64_t x = mg * phase + eg * (GAME_PHASE_MAX - phase);
    const int64_t one = ENDGAME_SCALE_ONE;
    const int64_t expected =
        (cell == ENDGAME_CELL_NONE)
            ? x / GAME_PHASE_MAX
            : (one * x + (forced[cell] - one) * e1 * (GAME_PHASE_MAX - phase)) /
                  (GAME_PHASE_MAX * one);

    const tuner_trace::exact_parts_t parts =
        tuner_trace::exact_parts(data, 0, weights.data());
    CHECK(parts.positional == expected);
    CHECK(parts.e1 == e1);

    const double smooth = tuner_trace::score(data, 0, params.data());
    const double exact =
        static_cast<double>(tuner_trace::exact_score(data, 0, weights.data()));
    const double gap = taperings_loss(data, weights, smooth, exact);
    worst = std::max(worst, gap);
    CHECK(gap <= tuner_trace::truncation_bound(data, 0, weights.data()) + 1e-9);
    if (cell != ENDGAME_CELL_NONE) {
      worst_scaled = std::max(worst_scaled, gap);
    }

    if (cell != ENDGAME_CELL_NONE) {
      per_cell[cell]++;
      if (expected != x / GAME_PHASE_MAX) {
        moved++;
        each_sign[(e1 > 0) ? 0 : 1]++;
      }
    }
    checked++;
  }

  // The precondition: every cell is picked, and the factor moves the score
  // with each sign of E1.
  CAPTURE(checked);
  CAPTURE(moved);
  CAPTURE(worst);
  CAPTURE(worst_scaled);
  CHECK(checked > 8000);
  // DEC-350 (1)'s bound is needed: a row in a cell off F passes the bound of a
  // row at F, each read as its taperings' loss (DEC-355) and by more than
  // the lattice margin, cell_truncation_positions' row at 2.882812 against
  // 2.875 (2.906576 until S126's refit).
  CHECK(worst_scaled > plain_bound + tuner_trace::LATTICE_MARGIN);
  CHECK(moved > 1000);
  CHECK(each_sign[0] > 100);
  CHECK(each_sign[1] > 100);
  for (int c = 0; c < ENDGAME_CELL_COUNT; ++c) {
    CAPTURE(c);
    CHECK(per_cell[c] > 20);
  }
}


// The trace is a side channel: with the sink set, evaluate() returns what it
// returns without one, and trace_board() leaves the sink cleared.
// S118, DEC-332. The search's form reads pawn terms from its table, and a hit
// records no coefficient for them: a row traced through it would fit the tuner
// to a position with half its terms missing, whichever call came second. So in
// this build that form is the pure one, whatever the sink, and the table is not
// touched. What makes it bite is a position whose pawn pass records something:
// the pass's own terms are in the first trace, or nothing here could go
// missing.
TEST_CASE_FIXTURE(trace_fixture_t,
                  "the search's form records what the pure form records, twice")
{
  static eval_trace::record_t record;
  auto table = std::make_unique<pawn_table_t>();

  enum form_t
  {
    PURE,
    FULL,
    LAZY
  };

  const auto traced = [&](form_t form, row_trace_t* out) {
    std::string error;
    bool exact = false;

    record.clear();
    eval_trace::sink = &record;
    if (form == FULL) {
      evaluate(&game.board, table.get());
    } else if (form == LAZY) {
      // A window nothing is outside, so stage two runs and records.
      evaluate_lazy(&game.board, -SEARCH_SCORE_INF, SEARCH_SCORE_INF, &exact,
                    table.get());
    } else {
      evaluate(&game.board);
    }
    eval_trace::sink = nullptr;

    REQUIRE_MESSAGE(tuner_trace::sum_record(record, out, &error), error);
  };

  const auto same = [](const row_trace_t& a, const row_trace_t& b) {
    return a.phase == b.phase && a.entries.size() == b.entries.size() &&
           std::equal(a.entries.begin(), a.entries.end(), b.entries.begin(),
                      [](const auto& x, const auto& y) {
                        return x.feature == y.feature && x.coef == y.coef;
                      });
  };

  size_t with_pawn_terms = 0;

  for (const std::string& fen : all_positions()) {
    CAPTURE(fen);
    REQUIRE(load_FEN(fen, &game));

    row_trace_t pure, first, second, lazy_first, lazy_second;

    traced(PURE, &pure);
    traced(FULL, &first);
    traced(FULL, &second);
    traced(LAZY, &lazy_first);
    traced(LAZY, &lazy_second);

    REQUIRE(same(pure, first));
    REQUIRE(same(pure, second));
    REQUIRE(same(pure, lazy_first));
    REQUIRE(same(pure, lazy_second));

    const pawn_entry_t& entry =
        table->entries[game.board.pawn_hash & (PAWN_TABLE_ENTRIES - 1)];

    // The table is not written here, so an entry stays what it was made.
    REQUIRE_EQ(entry.white_pawns, bb_t{0});
    REQUIRE_EQ(entry.black_pawns, bb_t{0});

    const pawn_shelter_t& slot =
        table->shelter[game.board.pawn_hash & (PAWN_TABLE_ENTRIES - 1)];

    REQUIRE_EQ(slot.king[WHITE], 0);
    REQUIRE_EQ(slot.king[BLACK], 0);

    if (game.board.bitboards[W_PAWN] != 0) { with_pawn_terms++; }
  }

  REQUIRE(with_pawn_terms > 0);
}


TEST_CASE_FIXTURE(trace_fixture_t, "tracing changes nothing evaluate() returns")
{
  for (const std::string& fen : all_positions()) {
    CAPTURE(fen);
    REQUIRE(load_FEN(fen, &game));

    const int plain = evaluate(&game.board);

    row_trace_t trace;
    std::string error;
    REQUIRE(tuner_trace::trace_board(&game.board, &trace, &error));

    CHECK(eval_trace::sink == nullptr);
    CHECK(evaluate(&game.board) == plain);
    CHECK(trace.engine_white ==
          ((game.board.active_color == WHITE) ? plain : -plain));
  }
}


// FEN with one more man on `square`, index 0 a8, or "" where one stands.
static std::string with_man(const std::string& fen, int square, char man)
{
  const size_t space = fen.find(' ');
  std::string board;

  for (size_t i = 0; i < space; ++i) {
    const char c = fen[i];
    if (c == '/') { continue; }
    if (c >= '1' && c <= '8') {
      board.append(static_cast<size_t>(c - '0'), '.');
    } else {
      board += c;
    }
  }

  if (board[static_cast<size_t>(square)] != '.') { return ""; }
  board[static_cast<size_t>(square)] = man;

  std::string placement;
  for (int row = 0; row < 8; ++row) {
    int empty = 0;
    for (int file = 0; file < 8; ++file) {
      const char c = board[static_cast<size_t>(row * 8 + file)];
      if (c == '.') {
        ++empty;
        continue;
      }
      if (empty > 0) { placement += static_cast<char>('0' + empty); }
      empty = 0;
      placement += c;
    }
    if (empty > 0) { placement += static_cast<char>('0' + empty); }
    if (row < 7) { placement += '/'; }
  }

  return placement + fen.substr(space);
}


// S368. stage_one_with_mopup (src/evaluation.cpp) bounds mop-up beside
// pieces_half() alone, the stage-one terms that are not a cell or a count a
// pawn, because mop-up adds only to a board with no pawn on it: mopup_counts()
// fires only when one side is a lone king and the other has no pawn. That is
// a run-time condition the static_assert cannot see, so this case is what
// guards it. It reads the term itself: mopup_terms() records TERM_MOPUP
// exactly where it adds into stage one's pair. Each start is in mop-up's
// domain, seen first; then every pawn of either colour load_FEN accepts on it,
// one at a time, and mop-up records nothing. A mop-up that fired with a pawn
// on the board would make the proof's pawn-free branch unsound, and is red
// here.
TEST_CASE_FIXTURE(trace_fixture_t,
                  "mop-up adds nothing to a board that holds a pawn")
{
  static eval_trace::record_t record;

  const auto mopup_entries = [&]() {
    record.clear();
    eval_trace::sink = &record;
    evaluate(&game.board);
    eval_trace::sink = nullptr;
    REQUIRE_FALSE(record.overflow);

    int entries = 0;
    for (size_t i = 0; i < record.count; ++i) {
      if (record.entries[i].term == eval_trace::TERM_MOPUP) { entries++; }
    }
    return entries;
  };

  // Mop-up's domain with each side strong and each to move: a rook, a queen,
  // two bishops, and bishop and knight, the corner count's case.
  const char* const starts[] = {
      "8/8/8/3k4/8/8/8/R3K3 w - - 0 1",   "8/8/8/3k4/8/8/8/Q3K3 b - - 0 1",
      "4k3/8/8/8/8/8/8/2B1KB2 w - - 0 1", "4k3/8/8/8/8/8/8/1N2KB2 b - - 0 1",
      "r3k3/8/8/8/3K4/8/8/8 b - - 0 1",   "q3k3/8/8/8/3K4/8/8/8 w - - 0 1",
      "2b1kb2/8/8/8/8/8/8/4K3 b - - 0 1", "1n2kb2/8/8/8/8/8/8/4K3 w - - 0 1"};

  for (const char* start : starts) {
    CAPTURE(start);
    REQUIRE(load_FEN(start, &game));

    // The precondition: the same men without a pawn are mop-up's.
    REQUIRE(mopup_entries() > 0);

    int boards[2] = {0, 0};

    // Ranks 7 to 2, the squares a pawn can stand on.
    for (int square = 8; square < 56; ++square) {
      for (const char pawn : {'P', 'p'}) {
        const std::string fen = with_man(start, square, pawn);
        if (fen.empty() || !load_FEN(fen, &game)) { continue; }

        CAPTURE(fen);
        CHECK(mopup_entries() == 0);
        boards[(pawn == 'P') ? WHITE : BLACK]++;
      }
    }

    // Not vacuous: each colour's pawn was read on some board.
    REQUIRE(boards[WHITE] > 0);
    REQUIRE(boards[BLACK] > 0);
  }
}


TEST_CASE_FIXTURE(trace_fixture_t,
                  "every coefficient is the count its index names")
{
  for (const std::string& fen : all_positions()) {
    CAPTURE(fen);

    row_trace_t trace;
    const dataset_t data = trace_of(fen, &trace);
    const board_t& board = game.board;

    // Material and the tables, from the bitboards: White's pieces minus
    // Black's, Black's squares mirrored as eval_add_piece() mirrors them.
    for (int type = 0; type < 6; ++type) {
      const bb_t white = board.bitboards[W_PAWN + type];
      const bb_t black = board.bitboards[B_PAWN + type];

      if (type < 5) {
        CAPTURE(type);
        CHECK(coefficient(data, eval_trace::TERM_MATERIAL, type) ==
              count_bits(white) - count_bits(black));
      }

      for (int square = 0; square < 64; ++square) {
        const int expected = ((white >> square) & 1) -
                             static_cast<int>((black >> (square ^ 56)) & 1);
        CAPTURE(type);
        CAPTURE(square);
        CHECK(coefficient(data, eval_trace::TERM_PSQT, type * 64 + square) ==
              expected);
      }
    }

    int passed[2][5];
    passed_pawn_counts(&board, passed);
    for (size_t b = 0; b < 5; ++b) {
      CAPTURE(b);
      CHECK(coefficient(data, eval_trace::TERM_PASSED_PAWN, b) ==
            passed[WHITE][b] - passed[BLACK][b]);
    }

    int structure[2][3];
    pawn_structure_counts(&board, structure);
    for (size_t f = 0; f < 3; ++f) {
      CAPTURE(f);
      CHECK(coefficient(data, eval_trace::TERM_PAWN_STRUCTURE, f) ==
            structure[WHITE][f] - structure[BLACK][f]);
    }

    int placement[2][walked_counts::PIECE_PLACEMENT_COUNT];
    piece_placement_counts(&board, placement);
    for (size_t f = 0; f < walked_counts::PIECE_PLACEMENT_COUNT; ++f) {
      CAPTURE(f);
      CHECK(coefficient(data, eval_trace::TERM_PIECE_PLACEMENT, f) ==
            placement[WHITE][f] - placement[BLACK][f]);
    }

    int safety[2][KS_FEATURE_COUNT];
    king_safety_features(&board, safety);
    for (size_t f = 0; f < KS_FEATURE_COUNT; ++f) {
      CAPTURE(f);
      CHECK(coefficient(data, eval_trace::TERM_KING_SAFETY, f) ==
            safety[WHITE][f] - safety[BLACK][f]);
    }

    // Mobility has no engine accessor; the hand walk, the mirror's until
    // S276, is an implementation the trace shares nothing with. Per cell of
    // S121's table: White's pieces with that count minus Black's.
    int mobility[2][MOBILITY_CELLS] = {};
    REQUIRE(
        walked_counts::mobility_cells(fen.substr(0, fen.find(' ')), mobility));
    for (int cell = 0; cell < MOBILITY_CELLS; ++cell) {
      CAPTURE(cell);
      CHECK(coefficient(data, eval_trace::TERM_MOBILITY,
                        static_cast<size_t>(cell)) ==
            mobility[WHITE][cell] - mobility[BLACK][cell]);
    }

    CHECK(coefficient(data, eval_trace::TERM_TEMPO, 0) ==
          ((board.active_color == WHITE) ? 1 : -1));

    // S123's family against the engine's per-colour counts, which
    // tests/test_eval_model.cpp holds to the walk in
    // tests/test_walked_counts.hpp.
    passer_family_t family;
    passer_family_counts(&board, &family);
    for (size_t rank = 0; rank < 6; ++rank) {
      CAPTURE(rank);
      CHECK(coefficient(data, eval_trace::TERM_PASSED_FREE, rank) ==
            family.free[WHITE][rank] - family.free[BLACK][rank]);
      CHECK(coefficient(data, eval_trace::TERM_PASSED_SAFE, rank) ==
            family.safe[WHITE][rank] - family.safe[BLACK][rank]);
      CHECK(coefficient(data, eval_trace::TERM_PASSED_KING_OWN, rank) ==
            family.king_own[WHITE][rank] - family.king_own[BLACK][rank]);
      CHECK(coefficient(data, eval_trace::TERM_PASSED_KING_ENEMY, rank) ==
            family.king_enemy[WHITE][rank] - family.king_enemy[BLACK][rank]);
    }
    for (size_t rank = 0; rank < 5; ++rank) {
      CAPTURE(rank);
      CHECK(coefficient(data, eval_trace::TERM_CANDIDATE_PASSER, rank) ==
            family.candidate[WHITE][rank] - family.candidate[BLACK][rank]);
    }

    // S125's family the same way, cell by cell.
    structure_family_t structure_family;
    structure_family_counts(&board, &structure_family);
    const auto cells = [&](eval_trace::term_t term, const auto& counts,
                           size_t width) {
      for (size_t cell = 0; cell < width; ++cell) {
        CAPTURE(term);
        CAPTURE(cell);
        CHECK(coefficient(data, term, cell) ==
              counts[WHITE][cell] - counts[BLACK][cell]);
      }
    };
    cells(eval_trace::TERM_ISOLATED_BACKWARD,
          structure_family.isolated_backward, 1);
    cells(eval_trace::TERM_ISOLATED_FILE, structure_family.isolated_file, 7);
    cells(eval_trace::TERM_DOUBLED_FILE, structure_family.doubled_file, 7);
    cells(eval_trace::TERM_BACKWARD_RANK, structure_family.backward_rank, 3);
    cells(eval_trace::TERM_PHALANX, structure_family.phalanx, 6);
    cells(eval_trace::TERM_SUPPORTED, structure_family.supported, 5);
    cells(eval_trace::TERM_WEAK_UNOPPOSED, structure_family.weak_unopposed, 1);

    // S101's family the same way.
    threat_family_t threat_family;
    threat_family_counts(&board, &threat_family);
    cells(eval_trace::TERM_THREAT_PAWN, threat_family.threat_pawn, 4);
    cells(eval_trace::TERM_THREAT_PIECE, threat_family.threat_piece, 5);
    cells(eval_trace::TERM_THREAT_MINOR, threat_family.threat_minor, 2);
    cells(eval_trace::TERM_HANGING_PIECE, threat_family.hanging_piece, 4);
    cells(eval_trace::TERM_HANGING_PAWN, threat_family.hanging_pawn, 1);
    cells(eval_trace::TERM_THREAT_KING, threat_family.threat_king, 4);
    cells(eval_trace::TERM_THREAT_PUSH, threat_family.threat_push, 4);

    // S122's family the same way, each a king's own count, and the curve's
    // inputs against the same counts per king, each side's own entry.
    king_danger_t danger;
    king_danger_counts(&board, &danger);
    cells(eval_trace::TERM_KS_CHECKS, danger.checks, 4);
    cells(eval_trace::TERM_KS_WEAK, danger.weak, 1);
    cells(eval_trace::TERM_KS_DEFENDERS, danger.defenders, 1);
    cells(eval_trace::TERM_KS_STORM, danger.storm, KST_CELL_COUNT);

    int curve[2][KS_CURVE_INPUTS] = {};
    for (uint32_t j = data.side_offsets[0]; j < data.side_offsets[1]; ++j) {
      const tuner_trace::side_entry_t e = data.side_entries[j];
      REQUIRE(e.group == 0);
      REQUIRE(e.side < 2);
      REQUIRE(e.input < KS_CURVE_INPUTS);
      curve[e.side][e.input] += e.coef;
    }
    for (int king = 0; king < 2; ++king) {
      for (int input = 0; input < KS_CURVE_INPUTS; ++input) {
        CAPTURE(king);
        CAPTURE(input);
        CHECK(curve[king][input] == danger.curve[king][input]);
      }
    }

    // S124's family: mop-up's counts as the other linear terms are, and the
    // two candidate cells the record carries beside its entries.
    endgame_family_t endgame;
    endgame_family_counts(&board, &endgame);
    cells(eval_trace::TERM_MOPUP, endgame.mopup, MOPUP_FEATURE_COUNT);
    for (int side = 0; side < 2; ++side) {
      CAPTURE(side);
      const int expected = (endgame.cell[side] == ENDGAME_CELL_NONE)
                               ? eval_trace::NO_CELL
                               : endgame.cell[side];
      CHECK(static_cast<int>(trace.cells[side]) == expected);
      CHECK(static_cast<int>(data.cells[static_cast<size_t>(side)]) ==
            expected);
    }

    // S102's outposts and space the same way, against the engine's per-side
    // counts, which tests/test_eval_model.cpp holds to the walk: space's
    // count and its two products each White's less Black's.
    outpost_space_t outposts;
    outpost_space_counts(&board, &outposts);
    cells(eval_trace::TERM_OUTPOST, outposts.outpost, OUTPOST_FEATURE_COUNT);
    cells(eval_trace::TERM_SPACE, outposts.space, SPACE_FEATURE_COUNT);

    CHECK(trace.phase == game_phase(&board));
  }
}


// Non-vacuity for the case above: a feature zero on every position is one the
// comparison agrees about for free. Every feature outside the tables is
// reached in both directions.
TEST_CASE_FIXTURE(trace_fixture_t, "the positions move every term both ways")
{
  const tuner_trace::feature_table_t& table = tuner_trace::feature_table();
  std::vector<int> positive(table.features.size(), 0);
  std::vector<int> negative(table.features.size(), 0);

  for (const std::string& fen : all_positions()) {
    row_trace_t trace;
    const dataset_t data = trace_of(fen, &trace);

    for (uint32_t j = data.offsets[0]; j < data.offsets[1]; ++j) {
      const tuner_trace::entry_t e = data.entries[j];
      if (e.coef > 0) { positive[e.feature]++; }
      if (e.coef < 0) { negative[e.feature]++; }
    }
  }

  for (int t = 0; t < eval_trace::TERM_COUNT; ++t) {
    if (t == eval_trace::TERM_PSQT) { continue; }

    for (uint32_t f = table.base[t]; f < table.base[t + 1]; ++f) {
      CAPTURE(t);
      CAPTURE(f - table.base[t]);
      CHECK(positive[f] > 0);
      CHECK(negative[f] > 0);
    }
  }
}


// The same for S122's curve, which has no feature: each input is reached on
// each king's side, and on some row with each sign of White's count less
// Black's -- the constant excepted, 1 on every side of every row.
TEST_CASE_FIXTURE(trace_fixture_t, "the positions reach every curve input")
{
  int on_side[2][KS_CURVE_INPUTS] = {};
  int white_more[KS_CURVE_INPUTS] = {};
  int black_more[KS_CURVE_INPUTS] = {};

  for (const std::string& fen : all_positions()) {
    row_trace_t trace;
    const dataset_t data = trace_of(fen, &trace);

    int counts[2][KS_CURVE_INPUTS] = {};
    for (uint32_t j = data.side_offsets[0]; j < data.side_offsets[1]; ++j) {
      const tuner_trace::side_entry_t e = data.side_entries[j];
      counts[e.side][e.input] += e.coef;
    }

    for (int input = 0; input < KS_CURVE_INPUTS; ++input) {
      for (int side = 0; side < 2; ++side) {
        if (counts[side][input] != 0) { on_side[side][input]++; }
      }
      if (counts[0][input] > counts[1][input]) { white_more[input]++; }
      if (counts[0][input] < counts[1][input]) { black_more[input]++; }
    }
  }

  for (int input = 0; input < KS_CURVE_INPUTS; ++input) {
    CAPTURE(input);
    CHECK(on_side[0][input] > 0);
    CHECK(on_side[1][input] > 0);
    if (input == KSC_CONSTANT) {
      CHECK(white_more[input] == 0);
      CHECK(black_more[input] == 0);
    } else {
      CHECK(white_more[input] > 0);
      CHECK(black_more[input] > 0);
    }
  }
}


// What the fit descends against what the engine computes. The smooth score
// drops the four truncating divisions, each of which loses under one
// centipawn, so the two can part by at most (M - 1) / M per division that
// rounds, M = GAME_PHASE_MAX: three while tempo ships at zero, whose division
// then truncates 0 / M exactly. Clamping is 1-Lipschitz and only narrows the
// gap. S122's curve adds what its own truncations lose: each king's T truncates
// in each half, and the two kings' losses in one half, one taken off and one
// added, go through king safety's taper as that row's curve residual, under 1.
// The bound is the one tests/test_eval_model.cpp held the mirror to until S276
// (DEC-053), which is the point: the trace's smooth score is the function the
// mirror computed. Since S124 it is taken per row: a row whose scale factor is
// off F trades taper()'s (M - 1) / M for (M F - 1) / (M F), DEC-350 (1)'s
// arithmetic; and since DEC-355 (2026-11-06) the curve's share is the row's own
// residual, not a flat 1 on every row while the curve is live --
// tuner_trace::truncation_bound(), the definition tools/truncation_scan reads.
TEST_CASE_FIXTURE(trace_fixture_t,
                  "the smooth score is within the truncation bound of the "
                  "exact one")
{
  std::vector<double> params(tuner_layout::PARAM_COUNT, 0.0);
  tuner_layout::starting_params(params.data());
  const std::vector<int64_t> weights = tuner_trace::engine_weights();

  double worst = 0.0;

  // Every position of the shared list, and since S083 the four pinned rows and
  // their mirrors, which no longer live in that list (below); since S124 the
  // row that reaches past three taperings' loss when its cell is off F, and
  // its mirror. The bound is per row since S124 (truncation_bound(), DEC-350
  // (1)): at the identity every row is at F and the bound is 3 (T - 1) / T
  // throughout, T = GAME_PHASE_MAX, with the row's curve residual on top since
  // DEC-355.
  std::vector<std::string> fens = positions_with_truncation_rows();
  for (const std::string& fen : cell_truncation_positions) {
    fens.push_back(fen);
    fens.push_back(mirror_fen(fen));
  }

  for (const std::string& fen : fens) {
    CAPTURE(fen);

    row_trace_t trace;
    const dataset_t data = trace_of(fen, &trace);

    const double smooth = tuner_trace::score(data, 0, params.data());
    const double exact =
        static_cast<double>(tuner_trace::exact_score(data, 0, weights.data()));
    const double gap = taperings_loss(data, weights, smooth, exact);

    worst = std::max(worst, gap);
    CHECK(gap <= tuner_trace::truncation_bound(data, 0, weights.data()) + 1e-9);
  }

  // The bound is reached, not merely respected: `truncation_positions` carries
  // four rows pinned at 69/24 (DEC-057, DEC-169), and they reach it here --
  // each row's taperings' loss, |smooth - exact - C|, since DEC-355, so the
  // clause reads every row against its own bound.
  // Until S083 the pinned four were also rows of test_eval_positions, and this
  // loop reached them through all_positions(). S083's refit moved S076's four
  // off the bound, and its own four were kept out of that list, which is
  // test_tuner_gradient's fixture too: putting them there moved what that
  // file measured -- swapped in, they took the only middlegame row for the
  // passed pawn's bucket-1 weight out of the list (the gradient check red at
  // parameter 800); appended, they moved the nonlinear group's recovery off
  // its planted numbers at its measured step (S083's record). So this loop
  // takes them from positions_with_truncation_rows(), and S076's four stay in
  // the list as the coverage rows they had become.
  //
  // GOLDEN (DEC-142): those four rows, the same golden `truncation_positions`
  // and "the pinned positions reach the truncation bound" below pin, with the
  // same re-derivation -- build/tools/truncation_scan --data <corpus> --min
  // 2.8, after a refit or a move of LAZY_EVAL_MARGIN; the scan has read this
  // smooth score from the trace since S276, the mirror's before, and the two
  // are the same function. Margin: 2.8 against the maximum 2.875, each row
  // read as its taperings' loss (DEC-355); 3.6 against a flat 3.875 while
  // S122's curve was live, from S122's landing to 2026-11-06.
  CAPTURE(worst);
  CHECK(worst > 2.8);
}


// Non-vacuous by construction, and the reason the bound above is a bound
// rather than a number someone widened until the suite went green. Each pinned
// position has to disagree by more than 2.0, or the fixture has stopped
// exercising the bound and the tolerance is untested again.
//
// 2.0 is the threshold the arithmetic gives and not a round number. Each of
// the three divisions loses less than one unit, at most (T - 1) / T with
// T = GAME_PHASE_MAX, so two of them together cannot reach 2.0. A residual
// over 2.0 is therefore proof that all three divisions truncated on that
// position, which is what "this position exercises the bound" means; a
// position below it may be exercising only two. Every position pinned sits at
// 3 (T - 1) / T, all three losing their maximum at once.
//
// The precondition is the tempo weights, because the count of *effective*
// truncations depends on them: at tempo_mg == tempo_eg == 0 the tempo
// division truncates 0 / T exactly and three of the four divisions can round,
// bounding the gap at 3 (T - 1) / T. Fit tempo to anything non-zero and the
// fourth division starts rounding too, the bound becomes 4 (T - 1) / T, and
// the four pinned here have to be re-derived against it. S038; in
// tests/test_eval_model.cpp against the mirror's score until S276.
//
// **S122's curve is read per row (DEC-355, 2026-11-06).** Its four
// truncations add that row's own curve residual, tuner_trace::curve_residual(),
// so the difference less it is what the three taperings lost, and the numbers
// are 2.0, 2.8 and 3 (T - 1) / T as written above, read on that: two
// taperings reach under 2.0 past the row's residual, and a row past 2.0 has
// all three truncated. At the curve's seed the residual is zero and nothing is
// read differently. From S122's landing to 2026-11-06 the curve took a flat 1
// on every row while live, so the proof read past 72/24 = 3.0 and the top
// clause 3.6 against 3.875, the four picked past 3.0 by
// adocs/data/S083_truncation_pick.py's S122 amendment.
TEST_CASE_FIXTURE(trace_fixture_t,
                  "the pinned positions reach the truncation bound")
{
  // As a variable because doctest decomposes the expression it is handed and
  // refuses a `&&` inside one.
  const bool tempo_unfitted = (tempo_mg == 0) && (tempo_eg == 0);

  CHECK_MESSAGE(tempo_unfitted,
                "tempo is fitted, so all four taperings can truncate: the "
                "bound is now four taperings' loss and the four pinned "
                "positions have to be re-derived against it");

  std::vector<double> params(tuner_layout::PARAM_COUNT, 0.0);
  tuner_layout::starting_params(params.data());
  const std::vector<int64_t> weights = tuner_trace::engine_weights();

  const double past = 2.0;
  const double top = 2.8;

  double worst = 0.0;

  for (const std::string& fen : truncation_positions) {
    CAPTURE(fen);

    row_trace_t trace;
    const dataset_t data = trace_of(fen, &trace);

    const double smooth = tuner_trace::score(data, 0, params.data());
    const double exact =
        static_cast<double>(tuner_trace::exact_score(data, 0, weights.data()));
    const double difference = taperings_loss(data, weights, smooth, exact);

    worst = std::max(worst, difference);

    CHECK_MESSAGE(difference > past,
                  (fen + ": taperings' loss " + std::to_string(difference) +
                   ", no longer past " + std::to_string(past)));
  }

  // And one of them has to sit at the top of the range, not merely past 2.0,
  // so the bound is pinned against the arithmetic it claims rather than
  // against whatever the mildest of these four happens to be.
  CHECK_MESSAGE(worst > top,
                ("worst pinned difference " + std::to_string(worst) +
                 ", short of " + std::to_string(top)));
}


// The refusals no legal board reaches. evaluate() writes at most two entries a
// piece, beside S122's curve's 24 a row at most, and load_FEN() accepts at
// most 32 pieces, so a record from the engine never comes near the 1024-entry
// capacity, never carries an index outside its term, never a per-side entry
// but its curve's and never a White-minus-Black one for it; sum_record() is
// handed synthetic records instead. Each refusal must leave the thread-local
// summing buffer clear: the valid record summed after it comes out exactly as
// it does alone.
TEST_CASE("a record the dataset cannot hold is refused and leaves nothing")
{
  static eval_trace::record_t record;

  // A small valid record, and what it sums to on its own.
  const auto valid = [&]() {
    record.clear();
    eval_trace::sink = &record;
    eval_trace::set_phase(12);
    eval_trace::add(eval_trace::TERM_MATERIAL, eval_trace::SIDE_BOTH, 1, 2);
    eval_trace::add(eval_trace::TERM_MOBILITY, eval_trace::SIDE_BOTH, 3, 5);
    eval_trace::add(eval_trace::TERM_MOBILITY, eval_trace::SIDE_BOTH, 3, -1);
    eval_trace::sink = nullptr;
  };

  valid();
  row_trace_t alone;
  std::string error;
  REQUIRE(tuner_trace::sum_record(record, &alone, &error));
  REQUIRE(alone.entries.size() == 2);
  CHECK(alone.entries[0].coef == 2);
  CHECK(alone.entries[1].coef == 4);

  // Each bad record leaves a coefficient in the buffer before it is refused,
  // so a refusal that skipped the clearing would show in the sum after it.
  const auto refused_then_clean = [&](const std::string& what) {
    CAPTURE(what);

    row_trace_t out;
    std::string why;
    CHECK_FALSE(tuner_trace::sum_record(record, &out, &why));
    CHECK(!why.empty());

    valid();
    row_trace_t after;
    REQUIRE(tuner_trace::sum_record(record, &after, &why));
    REQUIRE(after.entries.size() == alone.entries.size());
    for (size_t i = 0; i < after.entries.size(); ++i) {
      CHECK(after.entries[i].feature == alone.entries[i].feature);
      CHECK(after.entries[i].coef == alone.entries[i].coef);
    }
  };

  // One past the capacity: the record keeps 1024 entries and says it lost one.
  record.clear();
  eval_trace::sink = &record;
  eval_trace::set_phase(12);
  for (size_t i = 0; i <= eval_trace::record_t::CAPACITY; ++i) {
    eval_trace::add(eval_trace::TERM_TEMPO, eval_trace::SIDE_BOTH, 0, 1);
  }
  eval_trace::sink = nullptr;
  CHECK(record.count == eval_trace::record_t::CAPACITY);
  CHECK(record.overflow);
  refused_then_clean("overflow");

  // An index past its term's width, after a coefficient already summed.
  record.clear();
  eval_trace::sink = &record;
  eval_trace::set_phase(12);
  eval_trace::add(eval_trace::TERM_MOBILITY, eval_trace::SIDE_BOTH, 3, 7);
  eval_trace::add(eval_trace::TERM_TEMPO, eval_trace::SIDE_BOTH, 1, 1);
  eval_trace::sink = nullptr;
  refused_then_clean("index outside its term");

  // A per-side entry for a term no group is declared for.
  record.clear();
  eval_trace::sink = &record;
  eval_trace::set_phase(12);
  eval_trace::add(eval_trace::TERM_MOBILITY, eval_trace::SIDE_BOTH, 3, 7);
  eval_trace::add(eval_trace::TERM_KING_SAFETY, eval_trace::SIDE_WHITE, 0, 1);
  eval_trace::sink = nullptr;
  refused_then_clean("per-side entry without a group");

  // A White-minus-Black entry for a group's term, which has no feature.
  record.clear();
  eval_trace::sink = &record;
  eval_trace::set_phase(12);
  eval_trace::add(eval_trace::TERM_MOBILITY, eval_trace::SIDE_BOTH, 3, 7);
  eval_trace::add(eval_trace::TERM_KS_CURVE, eval_trace::SIDE_BOTH, 1, 1);
  eval_trace::sink = nullptr;
  refused_then_clean("both-sides entry for a group's term");

  // A summed coefficient past int16, refused while the buffer is emitted.
  record.clear();
  eval_trace::sink = &record;
  eval_trace::set_phase(12);
  eval_trace::add(eval_trace::TERM_MATERIAL, eval_trace::SIDE_BOTH, 0, 30000);
  eval_trace::add(eval_trace::TERM_MATERIAL, eval_trace::SIDE_BOTH, 0, 30000);
  eval_trace::add(eval_trace::TERM_MOBILITY, eval_trace::SIDE_BOTH, 3, 7);
  eval_trace::sink = nullptr;
  refused_then_clean("coefficient outside int16");

  // No phase recorded.
  record.clear();
  refused_then_clean("no phase");

  // S124: a candidate cell past the factor's thirteen.
  record.clear();
  eval_trace::sink = &record;
  eval_trace::set_phase(12);
  eval_trace::add(eval_trace::TERM_MOBILITY, eval_trace::SIDE_BOTH, 3, 7);
  eval_trace::set_cells(ENDGAME_CELL_COUNT, -1);
  eval_trace::sink = nullptr;
  refused_then_clean("a cell outside the factor's");
}


// S464. `fen result score phase game ply distance`, datagen's row. atof() read
// the result's longest prefix and passed `nan` through the range test; atoi()
// read the phase's. Each of the three is refused now, by a reason naming its
// column.
TEST_CASE("parse_line refuses a result or phase it cannot read whole")
{
  const std::string fen =
      "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1";
  const auto refused = [&](const std::string& result, const std::string& phase,
                           const std::string& column) {
    const std::string row =
        fen + "\t" + result + "\t17\t" + phase + "\t7\t12\t0";
    tuner_trace::line_t out;
    std::string error;
    CHECK_MESSAGE(!tuner_trace::parse_line(row, &out, &error),
                  "taken: result '" << result << "', phase '" << phase << "'");
    CHECK_MESSAGE(error.find(column + " column") != std::string::npos,
                  "result '" << result << "', phase '" << phase << "': error '"
                             << error << "'");
  };

  refused("nan", "18", "result");
  refused("1.0x", "18", "result");
  refused("1.0", "18x", "phase");
}


// S464. The rest of what the two columns refuse. atof() took an empty result as
// 0 and atoi() a phase of `+18` as 18; the phase's range is GAME_PHASE_MAX's.
TEST_CASE("parse_line refuses a result or a phase out of range")
{
  const std::string fen =
      "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1";
  tuner_trace::line_t out;
  std::string error;

  for (const std::string bad : {"", "inf", "1.5", "-0.5"}) {
    error.clear();
    CHECK_MESSAGE(!tuner_trace::parse_line(
                      fen + "\t" + bad + "\t17\t18\t7\t12\t0", &out, &error),
                  "taken: '" << bad << "'");
    CHECK_MESSAGE(error.find("result column") != std::string::npos,
                  "result '" << bad << "': error '" << error << "'");
  }

  for (const std::string& bad : std::vector<std::string>{
           "", "-1", "+18", std::to_string(GAME_PHASE_MAX + 1)}) {
    error.clear();
    CHECK_MESSAGE(!tuner_trace::parse_line(
                      fen + "\t0.5\t17\t" + bad + "\t7\t12\t0", &out, &error),
                  "taken: '" << bad << "'");
    CHECK_MESSAGE(error.find("phase column") != std::string::npos,
                  "phase '" << bad << "': error '" << error << "'");
  }
}


// S464. Datagen writes the result as `%.1f` and the phase as `%d`, so its rows
// read as they did before: every field of the line, the phase at both ends of
// its range.
TEST_CASE("parse_line reads datagen's rows as before")
{
  const std::string fen =
      "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1";
  struct case_t
  {
    std::string result;
    float value;
    int phase;
  };

  for (const case_t& c : {case_t{"1.0", 1.0f, GAME_PHASE_MAX},
                          case_t{"0.5", 0.5f, 18}, case_t{"0.0", 0.0f, 0}}) {
    CAPTURE(c.result);
    CAPTURE(c.phase);
    tuner_trace::line_t out;
    std::string error;
    const bool parsed =
        tuner_trace::parse_line(fen + "\t" + c.result + "\t17\t" +
                                    std::to_string(c.phase) + "\t7\t12\t0",
                                &out, &error);
    CHECK_MESSAGE(parsed, "refused: '" << error << "'");
    if (!parsed) { continue; }

    CHECK(out.fen == fen);
    CHECK(out.result == c.value);
    CHECK(out.score == 17);
    CHECK(out.ply == 12);
    CHECK(out.game == 7);
  }
}
