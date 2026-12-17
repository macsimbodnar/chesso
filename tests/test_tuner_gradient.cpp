#define DOCTEST_CONFIG_IMPLEMENT_WITH_MAIN
#include <doctest.h>
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <filesystem>
#include <fstream>
#include <sstream>
#include <string>
#include <vector>
#include "bitboard.hpp"
#include "test_endgame_positions.hpp"
#include "test_eval_positions.hpp"
#include "test_helpers.hpp"
#include "test_temp_file.hpp"
#include "tuner_groups.hpp"
#include "tuner_layout.hpp"
#include "tuner_optimiser.hpp"
#include "tuner_trace.hpp"

// The fit's own path, end to end: what load() stores, that gradient() is the
// derivative of the error it descends, that the step holds the gauges, and
// that a planted vector comes back. S100 wrote the first two over the tuner's
// mirror model (tools/tuner_model.hpp), S275 the gauges; S262 moved the tuner
// onto the engine's trace (tools/tuner_trace.hpp) and every case here with it.
// The mirror's own loader kept its cases in tests/test_eval_model.cpp for
// tools/feature_audit until S276 moved that tool to the trace and deleted the
// mirror and those cases with it.
//
// Why the gradient is checked at all. gradient()'s old per-term blocks
// recorded the same failure three times -- "the forward model was extended
// first and a 20-epoch smoke run returned the eight weights exactly as they
// started, because nothing was pushing them" -- each caught by a human reading
// a log. The trace path has one loop for every linear term, so that failure
// has nowhere left to happen for them; it has not gone for a nonlinear group,
// which needs its own derivative, and the case for the synthetic group below
// is the check for that. Jon Dart's prescription, from the thread on Grant's
// tuning paper: compare the tuner's gradient with finite differences.
//
// What this file does NOT check: that a coefficient is the count its index
// names, or that a trace scored the engine's way is evaluate().
// tests/test_eval_trace.cpp holds both, against the engine.

namespace
{

using tuner_layout::BKR_EG_BASE;
using tuner_layout::BKR_MG_BASE;
using tuner_layout::EG_BASE;
using tuner_layout::EGS_BASE;
using tuner_layout::ENDGAME_SCALE_COUNT;
using tuner_layout::HGP_EG_BASE;
using tuner_layout::HGP_MG_BASE;
using tuner_layout::HGW_EG_BASE;
using tuner_layout::HGW_MG_BASE;
using tuner_layout::IB_EG_BASE;
using tuner_layout::IB_MG_BASE;
using tuner_layout::ISF_EG_BASE;
using tuner_layout::ISF_MG_BASE;
using tuner_layout::KING_SAFETY_COUNT;
using tuner_layout::KS_CURVE_END;
using tuner_layout::KS_EG_BASE;
using tuner_layout::KS_MG_BASE;
using tuner_layout::KSC_EG_BASE;
using tuner_layout::KSC_MG_BASE;
using tuner_layout::KSD_EG_BASE;
using tuner_layout::KSD_MG_BASE;
using tuner_layout::KSK_EG_BASE;
using tuner_layout::KSK_MG_BASE;
using tuner_layout::KSS_EG_BASE;
using tuner_layout::KSS_MG_BASE;
using tuner_layout::KSW_EG_BASE;
using tuner_layout::KSW_MG_BASE;
using tuner_layout::MATERIAL_COUNT;
using tuner_layout::MG_BASE;
using tuner_layout::MOB_EG_BASE;
using tuner_layout::MOB_MG_BASE;
using tuner_layout::MOBILITY_COUNT;
using tuner_layout::MOP_EG_BASE;
using tuner_layout::MOP_MG_BASE;
using tuner_layout::MOPUP_COUNT;
using tuner_layout::PARAM_COUNT;
using tuner_layout::PASSED_PAWN_COUNT;
using tuner_layout::PIECE_PLACEMENT_COUNT;
using tuner_layout::PL_EG_BASE;
using tuner_layout::PL_MG_BASE;
using tuner_layout::PP_EG_BASE;
using tuner_layout::PP_MG_BASE;
using tuner_layout::PS_EG_BASE;
using tuner_layout::PS_MG_BASE;
using tuner_layout::SUP_EG_BASE;
using tuner_layout::SUP_MG_BASE;
using tuner_layout::TEMPO_EG_BASE;
using tuner_layout::TEMPO_MG_BASE;
using tuner_layout::THREAT_PUSH_END;
using tuner_layout::TKG_EG_BASE;
using tuner_layout::TKG_MG_BASE;
using tuner_layout::TMN_EG_BASE;
using tuner_layout::TMN_MG_BASE;
using tuner_layout::TPC_EG_BASE;
using tuner_layout::TPC_MG_BASE;
using tuner_layout::TPU_EG_BASE;
using tuner_layout::TPU_MG_BASE;
using tuner_layout::TPW_EG_BASE;
using tuner_layout::TPW_MG_BASE;
using tuner_layout::WKU_EG_BASE;
using tuner_layout::WKU_MG_BASE;

using test_eval_positions::positions;
using tuner_trace::dataset_t;


// One unique name per binary, not per call: several cases below write and
// then read the same path. S193.
std::string fixture_path()
{
  static const std::string path =
      unique_fixture_path("chesso_test_tuner_gradient.tsv");
  return path;
}


// The phase evaluate() tapers on, from the engine.
int engine_phase(const std::string& fen)
{
  game_t game;
  initialize_game_const_data(&game);
  REQUIRE(load_FEN(fen, &game));
  return game_phase(&game.board);
}


// `fen result score phase`, datagen's format, over the curated corpus.
//
// The three labels cycle rather than being constant, and the scores span both
// signs. A constant result column would make (target - sigma) the same factor
// on every row, which is a residual a wrong per-row feature could still fit; a
// zero score column would make --lambda untestable for the same reason S075's
// parser refuses one.
//
// `phase_shift` writes a phase column that is wrong on purpose, the true phase
// plus the shift wrapped into 0..GAME_PHASE_MAX, so it still passes load()'s
// range check -- the corpus a change to phase_value would leave behind.
bool write_fixture(const std::string& path, int phase_shift = 0)
{
  std::ofstream out(path);

  if (!out) { return false; }

  static const double results[3] = {1.0, 0.5, 0.0};
  int score = -280;

  for (size_t i = 0; i < positions.size(); ++i) {
    const std::string& fen = positions[i];
    const int phase = (engine_phase(fen) + phase_shift) % (GAME_PHASE_MAX + 1);

    out << fen << '\t' << results[i % 3] << '\t' << score << '\t' << phase
        << '\n';

    score += 41;
    if (score > 300) { score -= 600; }
  }

  return out.good();
}


bool load_fixture(const std::string& path,
                  dataset_t* data,
                  unsigned threads = 1)
{
  tuner_trace::load_report_t report;
  std::string error;
  const bool ok = tuner_trace::load(path, data, &report, &error, threads);

  if (ok) { CHECK(report.mismatches == 0); }
  return ok;
}


std::vector<uint32_t> every_row(const dataset_t& data)
{
  std::vector<uint32_t> index(data.size());
  for (size_t i = 0; i < index.size(); ++i) {
    index[i] = static_cast<uint32_t>(i);
  }
  return index;
}


std::vector<double> results_of(const dataset_t& data)
{
  std::vector<double> target(data.size());
  for (size_t i = 0; i < data.size(); ++i) {
    target[i] = data.result[i];
  }
  return target;
}


// Central differences of error_range() for the parameters [first, last) of
// `model` -- every one, by default -- against `analytic`. Scale-free: the
// absolute gradients span many orders of magnitude -- an empty square's column
// is exactly zero, tempo's is the whole corpus -- so the error is relative to
// the larger of the pair, with an absolute floor for the ones that are
// legitimately zero.
//
// Each column's step is h / step_scale() since option B1 (DEC-361, landed
// with S102's phase 1; the S102 step file). A column whose coefficients run
// to the hundreds -- S102's space products, 360 a side -- has a curvature
// that many times a plain weight's, and at the plain step its O(h^2) term
// took the clamp case past its bound with the derivative right (Richardson's
// difference read 1.3e-10 there). Over its scale, each column's truncation
// sits where a plain weight's does. h, the metric and every bound are
// unchanged, and a planted error still reads red (the case after the gradient
// case's).
struct difference_check_t
{
  double worst = 0.0;
  size_t worst_param = 0;
  size_t checked = 0;
};


// Option B1's scale, the rule adocs/data/S102_clamp_options.cpp wrote on
// 2026-11-11 before it ran: the largest |d score / d p| over the fixture's
// rows at the case's parameters, each the central difference of the row's
// score at 2^-10, floored at 1 so that no step grows past h. Every term is
// linear, bilinear (the factor) or quadratic (the curve) in one parameter
// between kinks, so that difference is the derivative; for a plain linear
// weight it is its coefficient times its taper weight.
double step_scale(const tuner_trace::model_t& model,
                  const dataset_t& data,
                  std::vector<double>* params,
                  size_t p)
{
  constexpr double slope_step = 1.0 / 1024.0;
  const double saved = (*params)[p];
  double largest = 0.0;

  for (size_t row = 0; row < data.size(); ++row) {
    (*params)[p] = saved + slope_step;
    const double up = tuner_trace::score(model, data, row, params->data());
    (*params)[p] = saved - slope_step;
    const double down = tuner_trace::score(model, data, row, params->data());
    largest = std::max(largest, std::fabs(up - down) / (2.0 * slope_step));
  }

  (*params)[p] = saved;
  return std::max(1.0, largest);
}

// error_range()'s residual, target - sigmoid(score), for each row in index
// order: its own statement for one row.
std::vector<double> residuals(const tuner_trace::model_t& model,
                              const dataset_t& data,
                              const double* params,
                              double k,
                              const std::vector<uint32_t>& index,
                              const std::vector<double>& target)
{
  std::vector<double> out(index.size());
  for (size_t i = 0; i < index.size(); ++i) {
    const size_t row = index[i];
    out[i] = target[row] - tuner_trace::sigmoid(
                               tuner_trace::score(model, data, row, params), k);
  }
  return out;
}

// The central difference of error_range() in column p. Taken row by row, as
// the sum of (u - d)(u + d) and not as the difference of two rounded means:
// each term is the size of the difference rather than of a side, so a column
// with a tiny gradient does not read one rounding of a whole side's sum.
double central_difference(const tuner_trace::model_t& model,
                          const dataset_t& data,
                          std::vector<double>* params,
                          double k,
                          const std::vector<uint32_t>& index,
                          const std::vector<double>& target,
                          size_t p,
                          double step)
{
  const double saved = (*params)[p];
  (*params)[p] = saved + step;
  const std::vector<double> u =
      residuals(model, data, params->data(), k, index, target);
  (*params)[p] = saved - step;
  const std::vector<double> d =
      residuals(model, data, params->data(), k, index, target);
  (*params)[p] = saved;

  double sum = 0.0;
  for (size_t i = 0; i < u.size(); ++i) {
    sum += (u[i] - d[i]) * (u[i] + d[i]);
  }
  return sum / static_cast<double>(index.size()) / (2.0 * step);
}

difference_check_t check_differences(const tuner_trace::model_t& model,
                                     const dataset_t& data,
                                     std::vector<double> params,
                                     double k,
                                     const std::vector<uint32_t>& index,
                                     const std::vector<double>& target,
                                     const std::vector<double>& analytic,
                                     double h,
                                     size_t first = 0,
                                     size_t last = SIZE_MAX)
{
  difference_check_t out;

  for (size_t p = first; p < std::min(last, model.param_count); ++p) {
    const double step = h / step_scale(model, data, &params, p);
    const double numeric =
        central_difference(model, data, &params, k, index, target, p, step);
    const double scale = std::max(std::fabs(numeric), std::fabs(analytic[p]));
    const double error = (scale > 1e-12)
                             ? std::fabs(numeric - analytic[p]) / scale
                             : std::fabs(numeric - analytic[p]);

    if (error > out.worst) {
      out.worst = error;
      out.worst_param = p;
    }

    out.checked++;
  }

  return out;
}


// central_difference() reads residuals() and not error_range(), which is the
// error the fit reports and stops on. So each case holds the mean of the
// squared residuals at its weights within MEAN_ULPS of error_range()'s, which
// ties the two at those weights only. In GCC Release, Debug and portable and
// clang Release and Debug the two means read at most 1 ulp apart and each at
// most 11 from the exact mean; an error_range() dividing by n + 1, read in GCC
// Release only, read 9.2e11 ulps or more in each case
// (adocs/data/S422_tables.txt).
constexpr double MEAN_ULPS = 64.0;

double mean_ulps(const tuner_trace::model_t& model,
                 const dataset_t& data,
                 const double* params,
                 double k,
                 const std::vector<uint32_t>& index,
                 const std::vector<double>& target)
{
  const std::vector<double> r =
      residuals(model, data, params, k, index, target);
  double sum = 0.0;
  for (const double d : r) {
    sum += d * d;
  }
  const double mean = sum / static_cast<double>(r.size());
  const double reference = tuner_trace::error_range(
      model, data, params, k, index, 0, index.size(), 1, target);
  const double ulp = std::nextafter(reference, INFINITY) - reference;
  return std::fabs(mean - reference) / ulp;
}


// The tapered mobility-plus-king-safety sum the clamp is applied to, in the
// smooth model: the stage-two half of tuner_trace::smooth(), S122's curve in
// it. Written out again rather than read from smooth(), so that a curve
// smooth() moved outside the clamp would disagree with this.
double stage_two(const dataset_t& data, size_t row, const double* p)
{
  const std::vector<tuner_trace::feature_t>& features =
      tuner_trace::feature_table().features;
  const double mg_weight =
      data.phase[row] / static_cast<double>(GAME_PHASE_MAX);
  const double eg_weight = 1.0 - mg_weight;

  double sum = 0.0;

  for (uint32_t j = data.offsets[row]; j < data.offsets[row + 1]; ++j) {
    const tuner_trace::entry_t e = data.entries[j];
    const tuner_trace::feature_t& f = features[e.feature];

    if (!tuner_trace::clamped_site(f.site)) { continue; }

    sum += e.coef * (p[f.mg] * mg_weight + p[f.eg] * eg_weight);
  }

  // Each king's x per half, and max(0, x)^2 / 2048 taken off its side.
  double x[2][2] = {{0.0, 0.0}, {0.0, 0.0}};
  for (uint32_t j = data.side_offsets[row]; j < data.side_offsets[row + 1];
       ++j) {
    const tuner_trace::side_entry_t e = data.side_entries[j];
    if (e.group != 0) { continue; }
    x[e.side][0] += e.coef * p[KSC_MG_BASE + e.input];
    x[e.side][1] += e.coef * p[KSC_EG_BASE + e.input];
  }
  for (int side = 0; side < 2; ++side) {
    const double own = (side == 0) ? -1.0 : 1.0;
    const double m = std::max(x[side][0], 0.0);
    const double n = std::max(x[side][1], 0.0);
    sum += own * (m * m * mg_weight + n * n * eg_weight) / KS_CURVE_DIVISOR;
  }

  return sum;
}


// The positions of tests/test_eval_trace.cpp's all_positions(), 2908 at S319 --
// the curated list both ways round, and every position of the JSON suites --
// traced into one dataset with a neutral label. The recovery cases replace the
// labels.
dataset_t trace_positions()
{
  game_t game;
  initialize_game_const_data(&game);

  std::vector<std::string> fens;
  for (const std::string& fen : positions) {
    fens.push_back(fen);
    fens.push_back(mirror_fen(fen));
  }
  for (const std::string& fen : all_test_fens()) {
    fens.push_back(fen);
  }

  dataset_t data;

  for (const std::string& fen : fens) {
    REQUIRE(load_FEN(fen, &game));

    tuner_trace::row_trace_t trace;
    std::string error;
    REQUIRE(tuner_trace::trace_board(&game.board, &trace, &error));

    tuner_trace::append_row(trace, 0.5f, 0, 0, &data);
  }

  return data;
}


// S124's rows: tests/test_endgame_positions.hpp's population traced, a
// neutral label, every cell and mop-up count among them for each colour.
// `drop_level` drops the rows whose E1 is zero at the shipped weights, the
// one place the factor's derivative does not exist: the pick switches there
// between two cells, and the score's slope in a piece value with it.
dataset_t endgame_rows(bool drop_level)
{
  game_t game;
  initialize_game_const_data(&game);

  std::vector<double> shipped(PARAM_COUNT, 0.0);
  tuner_layout::starting_params(shipped.data());

  dataset_t data;

  for (const std::string& fen : test_endgame_positions::population()) {
    REQUIRE(load_FEN(fen, &game));

    tuner_trace::row_trace_t trace;
    std::string error;
    REQUIRE(tuner_trace::trace_board(&game.board, &trace, &error));

    dataset_t one;
    tuner_trace::append_row(trace, 0.5f, 0, 0, &one);
    if (drop_level &&
        tuner_trace::smooth(tuner_trace::engine_model(), one, 0, shipped.data())
                .e1 == 0.0) {
      continue;
    }

    tuner_trace::append_row(trace, 0.5f, 0, 0, &data);
  }

  return data;
}


// Every cell off F and no two alike, 0 among them, and mop-up's six off zero:
// written here and derived from nothing outside this file.
void force_endgame_family(std::vector<double>* params)
{
  static const double cells[ENDGAME_SCALE_COUNT] = {
      64, 0, 24, 28, 68, 116, 96, 127, 120, 4, 40, 76, 92};
  static const double mopup[2][MOPUP_COUNT] = {{7, 11, 5}, {13, 9, 17}};

  for (size_t c = 0; c < ENDGAME_SCALE_COUNT; ++c) {
    (*params)[EGS_BASE + c] = cells[c];
  }
  for (size_t i = 0; i < MOPUP_COUNT; ++i) {
    (*params)[MOP_MG_BASE + i] = mopup[0][i];
    (*params)[MOP_EG_BASE + i] = mopup[1][i];
  }
}


// Fits `mask`'s parameters from `params` to `target` with the tuner's own step
// and returns after `epochs`. Every row trains.
void fit(const tuner_trace::model_t& model,
         const dataset_t& data,
         const std::vector<double>& target,
         const std::vector<uint8_t>& mask,
         double k,
         double lr,
         int epochs,
         std::vector<double>* params)
{
  const std::vector<uint32_t> index = every_row(data);
  const std::vector<double> start = *params;
  tuner_optimiser::state_t state(model.param_count);
  std::vector<double> grad;

  for (int epoch = 0; epoch < epochs; ++epoch) {
    tuner_trace::gradient(model, data, params->data(), k, index, 0, data.size(),
                          4, target, &grad);
    tuner_optimiser::descend(grad, mask, start.data(), lr, &state,
                             params->data());
  }
}

}  // namespace


TEST_CASE("the fixture corpus loads through the tuner's trace")
{
  const std::string path = fixture_path();
  REQUIRE(write_fixture(path));

  dataset_t data;
  REQUIRE(load_fixture(path, &data));
  CHECK(data.size() == positions.size());

  std::filesystem::remove(path);
}


// 2026-09-10_adversarial-F36: the mirror's load() trusted the corpus's phase
// column, range checked only; S134 made it recompute the phase from the
// placement. The trace takes it from evaluate() itself, which is the one
// phase that matters, and the stored column is read for its range alone.
TEST_CASE("load() tapers on the engine's phase, not the stored column")
{
  const std::string path = fixture_path();
  REQUIRE(write_fixture(path, 7));

  // Precondition, read back from the file rather than recomputed: every phase
  // column the fixture wrote disagrees with the engine's phase, or the check
  // below holds for a load() that trusts the column too.
  {
    std::ifstream in(path);
    std::string line;
    size_t rows = 0;
    size_t column_wrong = 0;

    while (std::getline(in, line)) {
      std::istringstream fields(line);
      std::string fen, result, score, phase_text;
      REQUIRE(std::getline(fields, fen, '\t'));
      REQUIRE(std::getline(fields, result, '\t'));
      REQUIRE(std::getline(fields, score, '\t'));
      REQUIRE(std::getline(fields, phase_text, '\t'));

      if (std::stoi(phase_text) != engine_phase(fen)) { column_wrong++; }
      rows++;
    }

    REQUIRE(rows == positions.size());
    REQUIRE(column_wrong == rows);
  }

  dataset_t data;
  REQUIRE(load_fixture(path, &data));
  REQUIRE(data.size() == positions.size());

  for (size_t row = 0; row < data.size(); ++row) {
    CAPTURE(positions[row]);
    CHECK(static_cast<int>(data.phase[row]) == engine_phase(positions[row]));
  }

  std::filesystem::remove(path);
}


// S275, re-targeted at S262. The two king gauges tools/tuner_groups.hpp holds
// are null only on a row with one king a side: + c on every king square
// cancels between the White king and the Black one and nowhere else. The
// trace's load() reads every row through load_FEN(), which refuses any other
// position, so a hold can never move a row's score. Each row below is appended
// alone to the legal fixture, and the fixture is refused.
TEST_CASE("load() refuses a row without one king a side")
{
  const std::string path = fixture_path();

  const auto load_with = [&](const std::string& placement) {
    REQUIRE(write_fixture(path));
    {
      std::ofstream out(path, std::ios::app);
      out << placement << " w - - 0 40\t0.5\t0\t0\n";
    }

    dataset_t data;
    tuner_trace::load_report_t report;
    std::string error;
    return tuner_trace::load(path, &data, &report, &error);
  };

  // Precondition: a legal row in the same format loads, so a refusal below is
  // the king count and not the row's shape.
  CHECK(load_with("4k3/8/8/8/8/8/8/4K3"));

  static const char* const unbalanced[] = {
      "4k3/8/8/8/8/8/8/8",      // no White king
      "8/8/8/8/8/8/8/4K3",      // no Black king
      "4k3/8/8/8/8/8/8/3KK3",   // two White kings
      "3kk3/8/8/8/8/8/8/4K3",   // two Black kings
      "3kk3/8/8/8/8/8/8/3KK3",  // two a side: balanced, still not chess
      "8/8/8/8/8/8/8/8",        // none at all
  };

  for (const std::string placement : unbalanced) {
    CAPTURE(placement);
    CHECK_FALSE(load_with(placement));
  }

  std::filesystem::remove(path);
}


// The dataset path, end to end: every row load() stored is the trace of its
// FEN as trace_board() takes it, in file order, whatever the thread count. A
// row appended to the wrong slot, an offset off by one, or blocks put back in
// the wrong order show up here -- tests/test_eval_trace.cpp checks the trace
// against the engine and never sees what the loader did with it.
TEST_CASE("every stored row is its FEN's trace, at any thread count")
{
  const std::string path = fixture_path();
  REQUIRE(write_fixture(path));

  dataset_t one;
  dataset_t four;
  REQUIRE(load_fixture(path, &one, 1));
  REQUIRE(load_fixture(path, &four, 4));
  REQUIRE(one.size() == positions.size());

  CHECK(one.entries.size() == four.entries.size());
  CHECK(one.offsets == four.offsets);
  CHECK(one.phase == four.phase);

  game_t game;
  initialize_game_const_data(&game);

  for (size_t row = 0; row < one.size(); ++row) {
    const std::string& fen = positions[row];
    CAPTURE(fen);

    REQUIRE(load_FEN(fen, &game));
    tuner_trace::row_trace_t trace;
    std::string error;
    REQUIRE(tuner_trace::trace_board(&game.board, &trace, &error));

    REQUIRE(one.offsets[row + 1] - one.offsets[row] == trace.entries.size());

    for (size_t i = 0; i < trace.entries.size(); ++i) {
      const tuner_trace::entry_t a = one.entries[one.offsets[row] + i];
      const tuner_trace::entry_t b = four.entries[four.offsets[row] + i];

      CHECK(a.feature == trace.entries[i].feature);
      CHECK(a.coef == trace.entries[i].coef);
      CHECK(b.feature == a.feature);
      CHECK(b.coef == a.coef);
    }

    CHECK(static_cast<int>(one.phase[row]) == trace.phase);
    CHECK(static_cast<int>(one.stm[row]) == trace.stm);
  }

  std::filesystem::remove(path);
}


// The finite-difference case below perturbs each weight by h, and a row whose
// stage-two sum sits within that perturbation of the margin straddles the
// clamp's kink, where the two one-sided derivatives differ and no central
// difference agrees with either. So it has a precondition, established here:
// at the shipped constants no fixture row binds the clamp or comes within a
// centipawn of it -- far more than h times any coefficient moves the sum.
TEST_CASE("the fixture sits clear of the clamp at the shipped constants")
{
  const std::string path = fixture_path();
  REQUIRE(write_fixture(path));

  dataset_t data;
  REQUIRE(load_fixture(path, &data));

  std::vector<double> params(PARAM_COUNT, 0.0);
  tuner_layout::starting_params(params.data());

  for (size_t row = 0; row < data.size(); ++row) {
    CAPTURE(positions[row]);
    const double two = stage_two(data, row, params.data());
    CAPTURE(two);
    CHECK(std::fabs(two) < LAZY_EVAL_MARGIN - 1.0);
  }

  std::filesystem::remove(path);
}


// Jon Dart's check. gradient() against the central difference of the error it
// descends, for every parameter at once -- all 823 until S135, 831 since.
//
// h = 0.01 is S100's measurement over this fixture, worst relative error
// across all 827 parameters of the layout before S134:
//
//   h        0.5       0.1       0.05      0.01      0.005     0.001
//   worst    1.2e-04   4.9e-06   1.2e-06   4.9e-08   1.5e-08   2.3e-07
//
// the O(h^2) truncation law down to about 0.005, where the subtraction's
// cancellation takes over. On the trace path at S262, all 823: 4.87e-08, at
// parameter 774, the bishop's middlegame mobility weight; 5.87e-08 there at
// S083's constants, and 3.99e-07, the same weight, all 831, since S135's six
// fixture rows (adocs/data/S135_preconditions.txt). `-s` prints it.
//
// **S135's piece placement fit turned it red, and two rows were added for it
// (DEC-316, the owner's ruling).** At the fit's constants the forty rows left
// the error all but stationary in parameter 774: its analytic gradient
// -1.342036e-06 against 6e-5 to 5e-4 for the other seven mobility weights,
// the central difference -1.342040e-06, so the relative error was an O(h^2)
// truncation term over almost nothing -- 2.91e-6 at h = 0.01, and 7.3e-5,
// 1.2e-5, 7.3e-7 and 9.6e-8 at h 0.05, 0.02, 0.005 and 0.002. The gradient was
// right and the fixture had stopped asking about that weight, S100's gap in
// another form. The pair at rows 41 and 42 of tests/test_eval_positions.hpp is
// the fix, picked by adocs/data/S135_gradient_rows.cpp's stated rule and not by
// this case passing; h, the metric and the 1e-6 are unchanged. With it the
// gradient there is 1.87e-5 and the worst 2.00e-07, still at 774; at the
// parent's zero placement weights the same rows read 5.01e-07 there. S121 made
// mobility a table (955 parameters) and added 38 rows so every cell has a
// gradient here (tests/test_eval_positions.hpp says by what rule): at the
// identity table the worst is 5.46e-08, at parameter 141, psqt_mg[bishop][a7].
// S123 appended its passed pawn family (1013 parameters) and eight rows so
// that each of its 58 has a gradient here: at the family's zero landing the
// worst is 6.94e-07, at parameter 869, mobility_eg[rook][7]; 9.50e-07 at 849,
// mobility_eg[bishop][1], over the 80 rows before them
// (adocs/data/S123_preconditions.txt). At the family's fit, which ships since
// S123's H1, it is 2.79e-07, at parameter 985, passed_king_own_eg[0]
// (adocs/data/S123_goldens.txt). S125 appended its pawn structure family
// (1073 parameters) and four rows so that each of its 60 has a gradient here:
// at the family's zero landing the worst is 3.45e-07, at parameter 857,
// mobility_eg[bishop][9]; 2.79e-07 at 985 over the 88 rows before them
// (adocs/data/S125_preconditions.txt). At the family's fit with S121's block
// re-derived, its candidate, it is 9.22e-07, at parameter 800,
// mobility_mg[rook][4], green by a factor of 1.08; DEC-316's rows are the
// answer if a later fit passes the bound (adocs/data/S125_goldens.txt). S125's
// close left it at that: the same scores, and only the columns of backward's
// flat and isolated_backward moved (adocs/data/S125_close_inv6.txt).
// S101 appended its threat family (1121 parameters) and twelve rows so that
// each of its 48 has a gradient here: at the family's zero landing the worst is
// 4.98e-07, at parameter 990, passed_king_own_eg[5]
// (adocs/data/S101_preconditions.txt). **S101's fit turned it red, and two rows
// were added for it: DEC-316's answer, on a weight its text does not name,
// which DEC-343 records.** At the fit's constants the 104 rows
// read 2.07e-06 at parameter 984, passed_king_own_mg[5]: its gradient
// +7.507e-05 and the central difference 1.55e-10 from it, the relative error
// again O(h^2) (5.17e-5, 8.26e-6, 5.17e-7 and 8.22e-8 at h 0.05, 0.02, 0.005
// and 0.002). That weight is not stationary, as S135's was, its gradient
// standing among its siblings', so the pair is picked by
// adocs/data/S101_gradient_rows.cpp's rule, the first eligible pair that
// triples it, and not by this case passing; h, the metric and the 1e-6 are
// unchanged. With it the worst is 2.68e-07, at parameter 985,
// passed_king_own_eg[0], a factor of 3.7, and 984 reads 1.11e-07, under the
// 2.5e-07 the 1/|gradient| law gives because the pair moves the truncation term
// as well (adocs/data/S101_gradient_rows.cpp prints it,
// adocs/data/S101_goldens.txt). S122's king safety family, DEC-353's 1245 fit,
// read 3.53e-07 at 985 with S101's pair and 2.95e-06 at 984 on the 104 rows
// alone; the same rule then re-picked the pair at that candidate (DEC-354),
// and with it the case reads 8.61e-07 at 984, under the bound by 1.16
// (adocs/data/S122_goldens.txt, adocs/data/S122_gradient_options.txt).
// Under option B1 (DEC-361; the S102 step file), each column's step over
// its scale (check_differences() says why), at S102's identity on its 132
// rows the case reads 1.44054e-07 at 992, passed_king_enemy_mg[1], whose
// scale is 1.75, a factor of 6.94, where the plain step read 8.58509e-07 at
// 984 there (adocs/data/S102_b1_reading.txt). DEC-316's pairs stay: without
// S101's, re-picked at S122, B1 reads 2.11e-06 at 1171, red
// (adocs/data/S102_clamp_options.txt).
TEST_CASE("gradient() is the derivative of the error it descends")
{
  const std::string path = fixture_path();
  REQUIRE(write_fixture(path));

  dataset_t data;
  REQUIRE(load_fixture(path, &data));
  REQUIRE(data.size() == positions.size());

  std::vector<double> params(PARAM_COUNT, 0.0);
  tuner_layout::starting_params(params.data());

  // Every row trains, none is held out: the gradient this checks is the one the
  // fit takes over its training range.
  const std::vector<uint32_t> index = every_row(data);
  const std::vector<double> target = results_of(data);

  // The K a fit would use is fitted from the data; here it only has to be the
  // same K on both sides of the comparison.
  const double k = 1.0;

  std::vector<double> analytic;
  tuner_trace::gradient(data, params.data(), k, index, 0, data.size(), 1,
                        target, &analytic);
  REQUIRE(analytic.size() == PARAM_COUNT);
  CHECK(mean_ulps(tuner_trace::engine_model(), data, params.data(), k, index,
                  target) <= MEAN_ULPS);

  const difference_check_t check =
      check_differences(tuner_trace::engine_model(), data, params, k, index,
                        target, analytic, 0.01);

  CAPTURE(check.worst);
  CAPTURE(check.worst_param);
  MESSAGE("worst relative error " << check.worst << " at parameter "
                                  << check.worst_param);
  CHECK(check.checked == PARAM_COUNT);
  CHECK(check.worst < 1e-6);

  // Non-vacuity, and S100 found a real gap with it: a parameter whose analytic
  // gradient is zero is one the finite difference confirms for free. Every
  // parameter outside the tables has a gradient here -- three passed pawn
  // middlegame weights had none until S100 added four positions to the list --
  // but S122's curve's constant, whose gradient is exactly zero at the seed by
  // construction: both kings' x are the constant there, so their slopes are
  // equal and the constant's 1 on each side cancels (DEC-344 (3), "the
  // constant's two zeros"). Zero but for the sum's rounding -- each row adds
  // a term and takes the same term away again, into a total other rows have
  // already moved, which read -7.8e-23 and -1.3e-22 at the seed -- so it is
  // asserted under 1e-15, three orders below the floor every other parameter
  // clears, and a seed that stopped being one shows here. Off the seed the
  // kings' x differ and the constant is heard like any weight: at S122's
  // candidate, DEC-353's 1245 fit, it reads 7.74e-06 and 3.84e-07 here, so
  // there it clears the same 1e-12 as the rest (adocs/data/S122_goldens.txt).
  const bool curve_seed =
      std::all_of(ks_curve_mg + KSC_KNIGHT_ATTACKERS,
                  ks_curve_mg + KS_CURVE_INPUTS,
                  [](int w) { return w == 0; }) &&
      std::all_of(ks_curve_eg + KSC_KNIGHT_ATTACKERS,
                  ks_curve_eg + KS_CURVE_INPUTS, [](int w) { return w == 0; });
  for (size_t p = MOB_MG_BASE; p < PARAM_COUNT; ++p) {
    CAPTURE(p);
    if (curve_seed &&
        (p == KSC_MG_BASE + KSC_CONSTANT || p == KSC_EG_BASE + KSC_CONSTANT)) {
      CHECK(std::fabs(analytic[p]) < 1e-15);
      continue;
    }
    CHECK(std::fabs(analytic[p]) > 1e-12);
  }

  for (size_t p = 0; p < MATERIAL_COUNT; ++p) {
    CAPTURE(p);
    CHECK(std::fabs(analytic[p]) > 1e-12);
  }

  // The piece-square side, where an empty square legitimately contributes
  // nothing. 281 of the 768 columns have a gradient over this corpus since
  // S121's 38 rows, 173 over the 42 before them (the 158 this said had gone
  // stale; both counted at S121's phase 1b with the case's labels and K); the
  // floor is under that and fails if the corpus is ever emptied out.
  size_t psqt_nonzero = 0;
  for (size_t p = MG_BASE; p < MOB_MG_BASE; ++p) {
    if (std::fabs(analytic[p]) > 1e-12) { psqt_nonzero++; }
  }

  CAPTURE(psqt_nonzero);
  CHECK(psqt_nonzero > 120);

  std::filesystem::remove(path);
}


// Option B1's price, held: a smaller step must not blind the relative check.
// Over the case above's fixture and setting, two columns' analytic gradients
// are planted wrong by 1e-5 relative, ten times the bound, and each must read
// red: the column of the largest scale, whose step B1 shrinks most and whose
// difference sits nearest the cancellation floor, and the column of the
// smallest gradient above 1e-12, where that floor is largest against the
// gradient. The precondition first: unplanted, each reads green, and the
// large column's scale is past 10, so the scaled step is the one under test.
TEST_CASE("a planted error in the gradient reads red under the scaled step")
{
  const std::string path = fixture_path();
  REQUIRE(write_fixture(path));

  dataset_t data;
  REQUIRE(load_fixture(path, &data));

  std::vector<double> params(PARAM_COUNT, 0.0);
  tuner_layout::starting_params(params.data());

  const std::vector<uint32_t> index = every_row(data);
  const std::vector<double> target = results_of(data);
  const double k = 1.0;
  const tuner_trace::model_t& model = tuner_trace::engine_model();

  std::vector<double> analytic;
  tuner_trace::gradient(data, params.data(), k, index, 0, data.size(), 1,
                        target, &analytic);
  REQUIRE(analytic.size() == PARAM_COUNT);
  CHECK(mean_ulps(model, data, params.data(), k, index, target) <= MEAN_ULPS);

  size_t large = 0;
  double large_scale = 0.0;
  size_t small = 0;
  double small_gradient = INFINITY;
  for (size_t p = 0; p < PARAM_COUNT; ++p) {
    const double scale = step_scale(model, data, &params, p);
    if (scale > large_scale) {
      large_scale = scale;
      large = p;
    }
    const double g = std::fabs(analytic[p]);
    if (g > 1e-12 && g < small_gradient) {
      small_gradient = g;
      small = p;
    }
  }

  CAPTURE(large);
  CAPTURE(large_scale);
  CAPTURE(small);
  CAPTURE(small_gradient);
  REQUIRE(large_scale > 10.0);

  for (const size_t p : {large, small}) {
    CAPTURE(p);
    const difference_check_t clean = check_differences(
        model, data, params, k, index, target, analytic, 0.01, p, p + 1);
    CAPTURE(clean.worst);
    REQUIRE(clean.worst < 1e-6);

    std::vector<double> planted = analytic;
    planted[p] *= 1.0 + 1e-5;
    const difference_check_t red = check_differences(
        model, data, params, k, index, target, planted, 0.01, p, p + 1);
    CAPTURE(red.worst);
    MESSAGE("planted at " << p << ", scale "
                          << step_scale(model, data, &params, p) << ", |g| "
                          << std::fabs(analytic[p]) << ": " << clean.worst
                          << " clean, " << red.worst << " planted");
    CHECK(red.worst >= 1e-6);
  }

  std::filesystem::remove(path);
}


// S124's product, DEC-350 (5): the factor f_c times E1, its derivative in the
// cell and its chain rule into every piece value and every positional
// endgame weight, checked against central differences at cells that move
// it -- every cell off F, where the chain rule's terms are not zero -- and
// mop-up's weights off zero. The case above reads the same derivative at F,
// where the factor's term and its chain rule are zero, and every other
// parameter's on the fixture. The rows are S124's population with E1 non-zero
// (endgame_rows()), DEC-356's pair among them since 2026-11-06, its rule's two
// pairs since S341 (2026-11-13, DEC-359).
//
// Read over the parameters the product reaches: the five piece values, every
// positional endgame weight -- the tables', the pawn families', placement's
// and mop-up's -- the thirteen cells and mop-up's middlegame half. A
// middlegame or stage-two weight is untouched by the factor, and over these
// endgame rows its gradient can cancel to 1e-11, where a central difference
// reads the summation's rounding and not the derivative: at the landing the
// worst over all 1190 was 2.4e-5 at backward_rank_mg[0], an
// analytic 8.39669e-11 against 8.39689e-11, and over the product's
// parameters 3.0e-7 at h 0.01 (the S124 step file). Every cell and mop-up
// weight has a gradient here. At S122's constants the case read 3.4757e-6 at
// 726, psqt_eg[king][b6], a weight nearly stationary on the generator's rows
// (DEC-316's class); the owner ruled DEC-316's answer (DEC-356), the pair
// tests/test_endgame_positions.hpp's factor_gradient_rows appends to the
// population, and with it the case read 6.27485e-7 at 739,
// psqt_eg[king][g5], over 5717 rows, a factor of 1.59 under its 1e-6, on the
// rows libstdc++'s std::shuffle drew. Under clang with libc++ the same seed
// drew other rows and the case read 4.70154e-6 at 541 over 5696 (S340's
// finding). S341 (2026-11-13, DEC-359): the population is drawn with the
// fixture's own shuffle, one under both libraries; on it the pair read
// 8.99624e-6 at 646, psqt_eg[queen][b8], the same rule picks two pairs, and
// the case reads 8.30801e-7 at 435, psqt_eg[pawn][g3], over 5721 rows, a
// factor of 1.20, under GCC and clang alike.
// S102 (2026-11-13), its outposts and space at their identity, its loops
// ending at ENDGAME_SCALE_END and its step option B1's (DEC-361): on S341's
// rows the case reads 8.30801e-7 at 435 over the same 5721 rows and 494
// parameters, a factor of 1.20, 636 next at 3.76149e-7, and the script, its
// reached set and its step the case's, picks S341's two pairs again
// (adocs/data/S102_rebase_goldens.txt). On libstdc++'s draw with DEC-356's
// pair the same S102 tree read 7.23043e-7 at 1202, outpost_eg[3], a factor of
// 1.38, with B1 and without (the S102 step file).
TEST_CASE("the endgame factor's gradient is the derivative, chain rule in")
{
  const dataset_t data = endgame_rows(true);
  const std::vector<uint32_t> index = every_row(data);

  std::vector<double> params(PARAM_COUNT, 0.0);
  tuner_layout::starting_params(params.data());
  force_endgame_family(&params);

  std::vector<double> target(data.size());
  for (size_t i = 0; i < data.size(); ++i) {
    target[i] = (i % 3 == 0) ? 1.0 : ((i % 3 == 1) ? 0.5 : 0.0);
  }

  // The precondition: every cell is picked on rows that weigh it, and some
  // rows sit in no cell.
  size_t per_cell[ENDGAME_SCALE_COUNT + 1] = {};
  for (size_t row = 0; row < data.size(); ++row) {
    const tuner_trace::smooth_t s = tuner_trace::smooth(
        tuner_trace::engine_model(), data, row, params.data());
    const size_t slot =
        (s.cell == eval_trace::NO_CELL) ? ENDGAME_SCALE_COUNT : s.cell;
    if (data.phase[row] < GAME_PHASE_MAX) { per_cell[slot]++; }
  }
  for (size_t c = 0; c <= ENDGAME_SCALE_COUNT; ++c) {
    CAPTURE(c);
    CHECK(per_cell[c] > 20);
  }

  const double k = 1.0;
  std::vector<double> analytic;
  tuner_trace::gradient(data, params.data(), k, index, 0, data.size(), 1,
                        target, &analytic);
  REQUIRE(analytic.size() == PARAM_COUNT);
  CHECK(mean_ulps(tuner_trace::engine_model(), data, params.data(), k, index,
                  target) <= MEAN_ULPS);

  // The product's parameters, as the layout and the feature table say.
  std::vector<uint8_t> reached(PARAM_COUNT, 0);
  for (size_t p = 0; p < MATERIAL_COUNT; ++p) {
    reached[p] = 1;
  }
  for (const tuner_trace::feature_t& f :
       tuner_trace::feature_table().features) {
    if (f.site == tuner_trace::SITE_POSITIONAL) { reached[f.eg] = 1; }
  }
  // S124's block alone: later blocks follow it by order only, held above.
  const size_t s124_end = tuner_layout::ENDGAME_SCALE_END;
  for (size_t p = MOP_MG_BASE; p < s124_end; ++p) {
    reached[p] = 1;
  }

  difference_check_t check;
  for (size_t p = 0; p < PARAM_COUNT; ++p) {
    if (!reached[p]) { continue; }

    const difference_check_t one =
        check_differences(tuner_trace::engine_model(), data, params, k, index,
                          target, analytic, 0.01, p, p + 1);
    if (one.worst > check.worst) {
      check.worst = one.worst;
      check.worst_param = p;
    }
    check.checked += one.checked;
  }

  CAPTURE(check.worst);
  CAPTURE(check.worst_param);
  MESSAGE("endgame factor: worst relative error "
          << check.worst << " at parameter " << check.worst_param << " of "
          << check.checked << ", over " << data.size() << " rows");
  CHECK(check.checked > 400);
  CHECK(check.worst < 1e-6);

  for (size_t p = 0; p < MATERIAL_COUNT; ++p) {
    CAPTURE(p);
    CHECK(std::fabs(analytic[p]) > 1e-12);
  }
  for (size_t p = MOP_MG_BASE; p < s124_end; ++p) {
    CAPTURE(p);
    CHECK(std::fabs(analytic[p]) > 1e-12);
  }
}


// DEC-350 (6): a stale pick is invisible to tools/truncation_scan, which reads
// at the engine's own weights, where the shipped and the current sign of E1
// agree. Here one piece value moves until a row's E1 changes sign, and the
// cell exact_parts() and smooth() pick -- the gradient's is smooth()'s -- is
// held to the candidate the recomputed sign selects, with the factor's
// arithmetic at that cell. The position is KRP against KB: White's candidate
// is P 1 d 1 and Black's P 0 d <= 0 (tests/test_eval_model.cpp, by hand).
TEST_CASE("the factor's cell follows E1's sign when a fit moves it")
{
  game_t game;
  initialize_game_const_data(&game);
  REQUIRE(load_FEN("4k3/8/8/8/3b4/8/4P3/R3K3 w - - 0 1", &game));

  tuner_trace::row_trace_t trace;
  std::string error;
  REQUIRE(tuner_trace::trace_board(&game.board, &trace, &error));
  dataset_t data;
  tuner_trace::append_row(trace, 0.5f, 0, 0, &data);

  REQUIRE(data.cells[0] == ENDGAME_CELL_P1_D1);
  REQUIRE(data.cells[1] == ENDGAME_CELL_P0_D0);

  std::vector<double> params(PARAM_COUNT, 0.0);
  tuner_layout::starting_params(params.data());
  force_endgame_family(&params);

  std::vector<int64_t> weights(PARAM_COUNT);
  for (size_t p = 0; p < PARAM_COUNT; ++p) {
    weights[p] = std::llround(params[p]);
  }

  // At the shipped values E1 is positive: White's candidate.
  const tuner_trace::exact_parts_t before =
      tuner_trace::exact_parts(data, 0, weights.data());
  REQUIRE(before.e1 > 0);
  CHECK(before.cell == data.cells[0]);

  // The rook's value, the row's one White rook, lowered until E1 is -1.
  constexpr size_t rook = 3;
  weights[rook] -= before.e1 + 1;
  params[rook] = static_cast<double>(weights[rook]);

  const tuner_trace::exact_parts_t after =
      tuner_trace::exact_parts(data, 0, weights.data());
  REQUIRE(after.e1 == -1);
  CHECK(after.cell == data.cells[1]);

  const tuner_trace::smooth_t s =
      tuner_trace::smooth(tuner_trace::engine_model(), data, 0, params.data());
  CHECK(s.e1 == -1.0);
  CHECK(s.cell == data.cells[1]);

  // And the arithmetic at that cell: the factor's share is Black's cell's.
  const int phase = data.phase[0];
  const double eg_weight =
      (GAME_PHASE_MAX - phase) / static_cast<double>(GAME_PHASE_MAX);
  const double f = params[EGS_BASE + data.cells[1]];
  std::vector<double> unscaled = params;
  unscaled[EGS_BASE + data.cells[1]] = ENDGAME_SCALE_ONE;
  const double plain =
      tuner_trace::score(tuner_trace::engine_model(), data, 0, unscaled.data());
  CHECK(s.score - plain ==
        doctest::Approx((f / ENDGAME_SCALE_ONE - 1.0) * -1.0 * eg_weight));
}


// DEC-350 (5)'s box, as tools/tuner.cpp applies it after each step: a step
// that carried a factor past F or below zero leaves it at the edge, and one
// inside the box, every frozen one among them, is not touched.
TEST_CASE("a step boxes the scale factors to [0, F]")
{
  std::vector<double> params(PARAM_COUNT, 0.0);
  tuner_layout::starting_params(params.data());
  const std::vector<double> start = params;

  std::vector<uint8_t> mask;
  REQUIRE(tuner_groups::free_mask("endgame_scale", &mask));

  // Adam's first step is the learning rate itself, against the gradient's
  // sign: cell 0 pushed up from F, cell 1 down by more than F, the rest not.
  std::vector<double> grad(PARAM_COUNT, 0.0);
  grad[EGS_BASE + 0] = -1.0;
  grad[EGS_BASE + 1] = 1.0;

  tuner_optimiser::state_t state(PARAM_COUNT);
  tuner_optimiser::descend(grad, mask, start.data(), 200.0, &state,
                           params.data());

  // The precondition: the step left the box both ways.
  REQUIRE(params[EGS_BASE + 0] > ENDGAME_SCALE_ONE);
  REQUIRE(params[EGS_BASE + 1] < 0.0);

  tuner_groups::box_scales(params.data());

  CHECK(params[EGS_BASE + 0] == ENDGAME_SCALE_ONE);
  CHECK(params[EGS_BASE + 1] == 0.0);
  for (size_t c = 2; c < ENDGAME_SCALE_COUNT; ++c) {
    CAPTURE(c);
    CHECK(params[EGS_BASE + c] == start[EGS_BASE + c]);
  }
  for (size_t p = 0; p < EGS_BASE; ++p) {
    CHECK(params[p] == start[p]);
  }

  // A factor inside the box comes out bit-identical.
  params[EGS_BASE + 2] = 63.25;
  tuner_groups::box_scales(params.data());
  CHECK(params[EGS_BASE + 2] == 63.25);
}


// The clamp, where the trace path and the mirror's differ on purpose. The
// mirror's gradient ignored the clamp and pushed the mobility and king safety
// weights on rows where they could not move the score; S100 pinned that as
// "the clamp is where gradient() and the error part company". The trace path
// differentiates the clamp: a row on which it binds gives those weights
// nothing. Push the king safety weights until it binds on some rows, and the
// gradient still matches finite differences on every parameter, including
// the clamped block -- and on the binding rows alone it is exactly zero there
// while it is not zero elsewhere. Then every row is bound in turn on each side
// of the clamp, so that each weight of the block is silenced on a row that
// reads it.
TEST_CASE("the clamp's derivative is exact where it binds")
{
  const std::string path = fixture_path();
  REQUIRE(write_fixture(path));

  dataset_t data;
  REQUIRE(load_fixture(path, &data));

  std::vector<double> params(PARAM_COUNT, 0.0);
  tuner_layout::starting_params(params.data());

  // GOLDEN (DEC-142): CLAMP_PUSH, an input this case re-establishes below
  // rather than a figure it asserts. Moving the constants or the fixture moves
  // it, and the script below exits 2 until it follows. S262's +40 on each of
  // the eighteen king safety weights bound the clamp on one row of the 34, at
  // 263.7 against 184, the nearest other at 150, but at S083's refit it binds
  // on none. Re-derived by adocs/data/S083_tuner_preconditions.cpp `clamp`
  // (built as its header says), which sweeps +10 to +200 and picks by a rule
  // stated there -- the clamp binding on some rows and not all, every row more
  // than a centipawn from the kink, the finite difference at most 2e-7 and the
  // bound rows' clamped block silent -- the push whose nearest row to the kink
  // is farthest from it; at S076's weights it answers S262's +40.
  // At S083's weights: +100, eight rows bound, the farthest at 434.5, the
  // nearest other at 161.0, every row 23 from the kink, finite differences
  // 1.09e-7. On S135's fixture, six rows more (40) and 831 parameters, it
  // answers +100 again with the same eight rows, 434.5, 161.0 and 23, finite
  // differences 6.0e-8 (adocs/data/S135_preconditions.txt). At S135's piece
  // placement fit with the two rows DEC-316 added (42), +100 again, the same
  // eight rows, 434.5, 161.0 and 23, finite differences 1.14e-7. With S121's
  // coverage rows (80) at the identity table it answers +140: 34 rows bound,
  // the farthest at 1066.7, the nearest other at 174.7, every row 9.33 from
  // the kink, finite differences 1.58e-7; +100 there reads 7.93e-7, past the
  // rule's 2e-7 (adocs/data/S121_preconditions.txt). At S121's candidate,
  // the fitted table over its count (enemy pawn attacks excluded, the pin
  // rule) and the coverage block re-derived there
  // (80 rows), it answers +30: two rows bound, the farthest at 197.3, the
  // nearest other at 158.8, every row 13.33 from the kink, finite differences
  // 9.3e-8; +140 there leaves a row 0.75 from the kink
  // (adocs/data/S121_goldens.txt). With S123's eight coverage rows (88) at
  // its zero-weight landing it answers +80: 22 rows bound, the farthest at
  // 597.3, the nearest other at 178.4, every row 3.71 from the kink, finite
  // differences 1.97e-7; +30 there reads 2.28e-7, past the rule's 2e-7
  // (adocs/data/S123_preconditions.txt). At S123's candidate, the screen's
  // ABC fit with the same 88 rows, it answers +30 again: two rows bound, the
  // farthest at 197.3, the nearest other at 158.8, every row 13.33 from the
  // kink, finite differences 6.61e-8; +80 still passes the rule's checks
  // there, but its nearest row is 3.71 from the kink and the rule takes the
  // farthest (adocs/data/S123_goldens.txt). With S125's four coverage rows
  // (92) at its zero-weight landing it answers +30 still: two rows bound, the
  // farthest at 197.3, the nearest other at 158.8, every row 13.33 from the
  // kink, finite differences 8.75e-8 (adocs/data/S125_preconditions.txt). At
  // S125's candidate, the 02567 fit with S121's block re-derived, it answers
  // +30 again: four rows bound, the farthest at 197.3, the nearest other at
  // 158.8, every row 13.25 from the kink, finite differences 1.01e-7
  // (adocs/data/S125_goldens.txt); S125's close reads the same
  // (adocs/data/S125_close_inv6.txt).
  // With S101's twelve coverage rows (104) at its zero-weight landing it
  // answers +30 again: the same four rows bound and the same distances, finite
  // differences 1.53e-7 (adocs/data/S101_preconditions.txt). At S101's
  // candidate, the screen's 1234567 fit with DEC-316's pair (106), it answers
  // +30 again: two rows bound, the farthest at 198.7, the nearest other at
  // 158.8, every row 14.67 from the kink, finite differences 1.52e-7; on the
  // 104 rows it answered +50 (adocs/data/S101_goldens.txt). At S122's
  // candidate, DEC-353's 1245 fit with LAZY_EVAL_MARGIN 275, +30 bound no row,
  // and on S101's pair no push met the rule
  // (adocs/data/S122_clamp_reading.txt); with DEC-316's pair re-derived there
  // (DEC-354) it answers +50: four rows bound, the farthest at 360.4, the
  // nearest other at 225.4, every row 49.64 from the kink, finite
  // differences 1.03e-7 (adocs/data/S122_goldens.txt). With S124's nine
  // coverage pairs (124) at its identity, on S122's landing, it answers +40:
  // four rows bound, the farthest at 280.4, the nearest other at 253.3, every
  // row 2.18 from the kink, finite differences 1.12e-7; +50 there reads
  // 2.05e-7, past the rule's 2e-7 (adocs/data/S124_rebase_goldens.txt). On
  // d83d6c0, before S122 landed, the same rows had left no push meeting the
  // rule (the S124 step file). With S102's four coverage pairs (132) at its
  // identity no push met the rule, S102's products putting an O(h^2) term of
  // their coefficients' size into the plain step, and +40 read 1.29173e-6 at
  // 1211, red (adocs/data/S102_clamp_options.txt). Under option B1, each
  // column's step over its scale (check_differences() says why; DEC-361, the
  // S102 step file), it answers +50: six rows bound, the farthest at 360.4,
  // the nearest other at 225.4, every row 38.29 from the kink, finite
  // differences 1.72e-7; +40 also meets the rule there, every row 2.18 from
  // the kink. At S126's refit, LAZY_EVAL_MARGIN 300, on the 130 rows its
  // coverage blocks re-derived, it answers +40: four rows bound, the farthest
  // at 316.9, the nearest other at 284.7, every row 9.92 from the kink, finite
  // differences 1.91e-7; +50 also meets the rule there, every row 9.25 from
  // the kink (adocs/data/S126_goldens.txt). At S126's landing, on the 134
  // rows with S126's coverage pair and DEC-316's pair for 1132, and with
  // clause (3) in S422's row-by-row form (DEC-406), it answers +80: 19 rows
  // bound, the farthest at 592.9, the nearest other at 256.8, every row 28.74
  // from the kink, finite differences 8.46e-8; every other push that meets
  // the rule there leaves a row nearer the kink, at most 16.04 from it
  // (adocs/data/S126_goldens.txt section 15). Re-run it
  // whenever the constants or the fixture move; the precondition below
  // re-establishes the binding either way. A much larger push saturates the
  // sigmoid everywhere, which makes the finite difference itself unreliable.
  constexpr double CLAMP_PUSH = 80.0;

  for (size_t t = 0; t < KING_SAFETY_COUNT; ++t) {
    params[KS_MG_BASE + t] += CLAMP_PUSH;
    params[KS_EG_BASE + t] += CLAMP_PUSH;
  }

  std::vector<uint32_t> binding;
  for (size_t row = 0; row < data.size(); ++row) {
    const double two = std::fabs(stage_two(data, row, params.data()));
    CAPTURE(positions[row]);
    CAPTURE(two);
    CHECK(std::fabs(two - LAZY_EVAL_MARGIN) > 1.0);
    if (two > LAZY_EVAL_MARGIN) {
      binding.push_back(static_cast<uint32_t>(row));
    }
  }

  // The precondition, established and not assumed: the clamp binds on some
  // rows and not on all of them.
  CAPTURE(binding.size());
  REQUIRE(!binding.empty());
  REQUIRE(binding.size() < data.size());

  const std::vector<uint32_t> index = every_row(data);
  const std::vector<double> target = results_of(data);
  const double k = 1.0;

  std::vector<double> analytic;
  tuner_trace::gradient(data, params.data(), k, index, 0, data.size(), 1,
                        target, &analytic);
  CHECK(mean_ulps(tuner_trace::engine_model(), data, params.data(), k, index,
                  target) <= MEAN_ULPS);

  // h = 0.005, half the case above's: the push makes some scores large, so
  // the sigmoid's curvature -- the O(h^2) term -- is larger here, and at 0.01
  // the worst read 6.8e-7, too near the tolerance to survive a refit. S100's
  // sweep puts 0.005 still above the cancellation floor. Since option B1 it is
  // the step of a column whose scale is 1 and a column of scale s takes 0.005 /
  // s: the pieces product, 1213, s 64 on these rows, read 5.27e-7 at +40 at the
  // plain step and 1.44e-9 over its scale (adocs/data/S102_clamp_options.txt).
  const difference_check_t check =
      check_differences(tuner_trace::engine_model(), data, params, k, index,
                        target, analytic, 0.005);

  CAPTURE(check.worst);
  CAPTURE(check.worst_param);
  MESSAGE("clamp case: worst relative error " << check.worst << " at parameter "
                                              << check.worst_param);
  CHECK(check.worst < 1e-6);

  // The block is every weight the trace scores on a clamped site, so a family
  // declared on one is in it with no edit here. The floor is the families that
  // ship there today, so that one moved off its site by mistake is named here.
  const std::vector<tuner_trace::feature_t>& features =
      tuner_trace::feature_table().features;

  std::vector<uint8_t> clamped(PARAM_COUNT, 0);
  for (const tuner_trace::feature_t& f : features) {
    if (tuner_trace::clamped_site(f.site)) {
      clamped[f.mg] = 1;
      clamped[f.eg] = 1;
    }
  }

  for (size_t p = 0; p < PARAM_COUNT; ++p) {
    const bool mobility_or_king =
        p >= MOB_MG_BASE && p < KS_EG_BASE + KING_SAFETY_COUNT;
    const bool threat = p >= TPW_MG_BASE && p < THREAT_PUSH_END;
    const bool king_family = p >= KSK_MG_BASE && p < KSC_MG_BASE;
    if (mobility_or_king || threat || king_family) {
      CAPTURE(p);
      CHECK(clamped[p] == 1);
    }
  }

  // S122's curve is inside the clamp as well (DEC-344 (2)), a group and not
  // a feature: its inputs join the block the clamp silences.
  std::vector<uint8_t> curve(PARAM_COUNT, 0);
  for (const auto& [mg, eg] : tuner_trace::engine_model().groups[0].inputs) {
    REQUIRE(tuner_trace::engine_model().groups[0].clamped);
    curve[mg] = 1;
    curve[eg] = 1;
    clamped[mg] = 1;
    clamped[eg] = 1;
  }

  // On the binding rows alone, the clamped block's gradient is exactly zero
  // and something else's is not -- the rows are in the sum, and only the
  // clamped weights are silent there.
  std::vector<double> on_binding;
  tuner_trace::gradient(data, params.data(), k, binding, 0, binding.size(), 1,
                        target, &on_binding);

  double clamped_block = 0.0;
  double elsewhere = 0.0;
  for (size_t p = 0; p < PARAM_COUNT; ++p) {
    if (clamped[p]) {
      clamped_block = std::max(clamped_block, std::fabs(on_binding[p]));
    } else {
      elsewhere = std::max(elsewhere, std::fabs(on_binding[p]));
    }
  }

  CAPTURE(clamped_block);
  CAPTURE(elsewhere);
  CHECK(clamped_block == 0.0);
  CHECK(elsewhere > 1e-9);

  // The push binds few rows and they read few of the block's weights, and a
  // weight a row does not read is zero there whatever the clamp does. So each
  // row is bound alone, by moving only the clamped weights it reads, each the
  // way its coefficient counts, until they move its sum by twice the margin:
  // past the margin from anywhere inside it, once on each side, since the clamp
  // has a branch for each. No row binds at the shipped constants, so a weight
  // counts as silenced on a row only if that row gives it a gradient there, and
  // every weight of the block has to be silenced on one. Whether a family's
  // weights are live or zero changes none of this.
  std::vector<double> shipped(PARAM_COUNT, 0.0);
  tuner_layout::starting_params(shipped.data());

  std::vector<uint8_t> silenced(PARAM_COUNT, 0);

  for (size_t row = 0; row < data.size(); ++row) {
    CAPTURE(positions[row]);

    double reach = 0.0;
    for (uint32_t j = data.offsets[row]; j < data.offsets[row + 1]; ++j) {
      const tuner_trace::entry_t e = data.entries[j];
      if (clamped[features[e.feature].mg]) { reach += std::abs(e.coef); }
    }

    // Stage two is empty on this row, so the clamp has nothing to silence.
    if (reach == 0.0) { continue; }

    REQUIRE(std::fabs(stage_two(data, row, shipped.data())) < LAZY_EVAL_MARGIN);

    const std::vector<uint32_t> one_row = {static_cast<uint32_t>(row)};
    std::vector<double> unbound_gradient;
    tuner_trace::gradient(data, shipped.data(), k, one_row, 0, 1, 1, target,
                          &unbound_gradient);

    for (size_t p = 0; p < PARAM_COUNT; ++p) {
      if (clamped[p] && unbound_gradient[p] != 0.0) { silenced[p] = 1; }
    }

    for (const double side : {1.0, -1.0}) {
      CAPTURE(side);

      std::vector<double> bound = shipped;
      for (uint32_t j = data.offsets[row]; j < data.offsets[row + 1]; ++j) {
        const tuner_trace::entry_t e = data.entries[j];
        const tuner_trace::feature_t& f = features[e.feature];
        if (!clamped[f.mg]) { continue; }

        const double push =
            side * std::copysign(2.0 * LAZY_EVAL_MARGIN / reach, e.coef);
        bound[f.mg] += push;
        bound[f.eg] += push;
      }

      REQUIRE(side * stage_two(data, row, bound.data()) >
              LAZY_EVAL_MARGIN + 1.0);

      std::vector<double> bound_gradient;
      tuner_trace::gradient(data, bound.data(), k, one_row, 0, 1, 1, target,
                            &bound_gradient);

      size_t loudest_param = 0;
      double loudest = 0.0;
      double rest = 0.0;
      for (size_t p = 0; p < PARAM_COUNT; ++p) {
        if (!clamped[p]) {
          rest = std::max(rest, std::fabs(bound_gradient[p]));
        } else if (std::fabs(bound_gradient[p]) > loudest) {
          loudest = std::fabs(bound_gradient[p]);
          loudest_param = p;
        }
      }

      CAPTURE(loudest_param);
      CHECK(loudest == 0.0);
      CHECK(rest > 0.0);

      // The other end of the derivative: the score itself does not move.
      const double bound_score = tuner_trace::score(data, row, bound.data());
      for (uint32_t j = data.offsets[row]; j < data.offsets[row + 1]; ++j) {
        const tuner_trace::feature_t& f = features[data.entries[j].feature];
        if (!clamped[f.mg]) { continue; }

        for (const uint32_t half : {f.mg, f.eg}) {
          std::vector<double> moved = bound;
          moved[half] += 0.005;
          CAPTURE(half);
          CHECK(tuner_trace::score(data, row, moved.data()) == bound_score);
        }
      }
    }
  }

  for (size_t p = 0; p < PARAM_COUNT; ++p) {
    if (clamped[p] && !curve[p]) {
      CAPTURE(p);
      CHECK(silenced[p] == 1);
    }
  }

  // The curve, silent on a bound row (S310's note, DEC-344 (5)). At its seed
  // both kings' x are the constant, so the constant's gradient is zero on
  // every row, bound or not, and the loop above could not tell a silenced
  // curve from a seeded one. So the curve is moved off its seed -- weights
  // written here, derived from nothing -- where every input reads a gradient
  // on some unbound row, and each such row is bound as above, by the linear
  // clamped weights it reads: there the curve's whole gradient is exactly
  // zero, and moving any of its weights moves no score.
  std::vector<double> off_seed = shipped;
  for (int i = 0; i < KS_CURVE_INPUTS; ++i) {
    off_seed[KSC_MG_BASE + static_cast<size_t>(i)] = 20.0 + 3.0 * i;
    off_seed[KSC_EG_BASE + static_cast<size_t>(i)] = 15.0 + 2.0 * i;
  }

  std::vector<uint8_t> curve_heard(PARAM_COUNT, 0);
  std::vector<uint8_t> curve_silenced(PARAM_COUNT, 0);
  size_t curve_rows = 0;

  for (size_t row = 0; row < data.size(); ++row) {
    CAPTURE(positions[row]);

    if (std::fabs(stage_two(data, row, off_seed.data())) >=
        LAZY_EVAL_MARGIN - 1.0) {
      continue;
    }

    const std::vector<uint32_t> one_row = {static_cast<uint32_t>(row)};
    std::vector<double> unbound_gradient;
    tuner_trace::gradient(data, off_seed.data(), k, one_row, 0, 1, 1, target,
                          &unbound_gradient);

    bool heard = false;
    for (size_t p = 0; p < PARAM_COUNT; ++p) {
      if (curve[p] && unbound_gradient[p] != 0.0) {
        curve_heard[p] = 1;
        heard = true;
      }
    }

    double reach = 0.0;
    for (uint32_t j = data.offsets[row]; j < data.offsets[row + 1]; ++j) {
      const tuner_trace::entry_t e = data.entries[j];
      if (clamped[features[e.feature].mg]) { reach += std::abs(e.coef); }
    }

    if (!heard || reach == 0.0) { continue; }

    for (const double side : {1.0, -1.0}) {
      CAPTURE(side);

      // Far enough that the curve, which the push leaves where it is, cannot
      // bring the sum back inside the margin.
      const double room = 2.0 * LAZY_EVAL_MARGIN +
                          std::fabs(stage_two(data, row, off_seed.data()));
      std::vector<double> bound = off_seed;
      for (uint32_t j = data.offsets[row]; j < data.offsets[row + 1]; ++j) {
        const tuner_trace::entry_t e = data.entries[j];
        const tuner_trace::feature_t& f = features[e.feature];
        if (!clamped[f.mg]) { continue; }

        const double push = side * std::copysign(room / reach, e.coef);
        bound[f.mg] += push;
        bound[f.eg] += push;
      }

      REQUIRE(side * stage_two(data, row, bound.data()) >
              LAZY_EVAL_MARGIN + 1.0);

      std::vector<double> bound_gradient;
      tuner_trace::gradient(data, bound.data(), k, one_row, 0, 1, 1, target,
                            &bound_gradient);

      for (size_t p = 0; p < PARAM_COUNT; ++p) {
        if (!curve[p]) { continue; }
        CAPTURE(p);
        CHECK(bound_gradient[p] == 0.0);
        if (unbound_gradient[p] != 0.0) { curve_silenced[p] = 1; }
      }

      const double bound_score = tuner_trace::score(data, row, bound.data());
      for (size_t p = 0; p < PARAM_COUNT; ++p) {
        if (!curve[p]) { continue; }
        std::vector<double> moved = bound;
        moved[p] += 0.5;
        CAPTURE(p);
        CHECK(tuner_trace::score(data, row, moved.data()) == bound_score);
      }
    }

    curve_rows++;
  }

  CAPTURE(curve_rows);
  CHECK(curve_rows > 0);
  for (size_t p = 0; p < PARAM_COUNT; ++p) {
    if (curve[p]) {
      CAPTURE(p);
      CHECK(curve_heard[p] == 1);
      CHECK(curve_silenced[p] == 1);
    }
  }

  std::filesystem::remove(path);
}


namespace
{

// The fixture with four rows appended whose kings stand apart, mirrored, at a
// phase above zero. The curated list's kings mostly sit on squares that cancel
// -- Ke1 against ke8 reads one column, +1 and -1 -- and the few middlegame
// columns it leaves read the same gradient with opposite signs, which Adam
// steps in exact opposition: on that list alone the plain update does not walk
// along psqt_mg[king] at all, so the case below could not show the hold doing
// anything there. Measured, not assumed, when S275 wrote the case.
bool write_gauge_fixture(const std::string& path)
{
  if (!write_fixture(path)) { return false; }

  std::ofstream out(path, std::ios::app);

  out << "2kr1b1r/ppp2ppp/2n5/3q4/3P4/2N2N2/PP3PPP/R2Q1RK1 w - - 0 "
         "12\t1\t40\t0\n"
      << "r4rk1/pp3ppp/2n5/8/8/2N5/PP2KPPP/R6R w - - 0 20\t0.5\t-15\t0\n"
      << "8/pp3p2/3k4/8/8/5K2/PP3P2/2R5 b - - 0 35\t1\t120\t0\n"
      << "r4r2/pp3ppk/8/8/8/8/PP3PPP/1K1R3R w - - 0 25\t0\t-60\t0\n";

  return out.good();
}


// The gauge fixture with three rows appended in which a lone queen stands in
// the middle of a bare board, one of them Black's: the curated list's queens
// never reach their row's last cells, so S121's tied queen cells and their
// anchor would take no step there, and an order of the ties and the hold that
// mishandles a tied cell would read as one that does not. S126's tie-order
// case below establishes the reach from the trace rather than from this
// comment.
bool write_queen_fixture(const std::string& path)
{
  if (!write_gauge_fixture(path)) { return false; }

  std::ofstream out(path, std::ios::app);

  out << "4k3/8/8/8/3Q4/8/8/4K3 w - - 0 40\t1\t250\t0\n"
      << "k7/8/8/8/3Q4/8/8/6K1 w - - 0 40\t0.5\t180\t0\n"
      << "4k3/8/8/3q4/8/8/8/4K3 b - - 0 40\t0\t-250\t0\n";

  return out.good();
}

}  // namespace


// S275, re-targeted at S262. Each gauge tools/tuner_groups.hpp holds is a
// direction the model cannot see: its level down by c and the piece's value up
// by c, or a king table moved whole, leaves every row's smooth score -- the one
// the fit descends -- where it was.
//
// The engine's own integer score is not quite as blind, and S262 measured it:
// a king table moved whole cancels before the taper, but a piece's c moves
// from inside the positional taper's truncation to outside it, and truncation
// towards zero is not translation invariant where the tapered sum crosses
// zero: for a non-integer 0 < y < n, trunc(y - n) = trunc(y) - n + 1, one more
// than the shift alone (y = 0.5, n = 1 gives 0, not -1). So along a material
// gauge the exact score moves by at most one centipawn, on the rows where that
// sum changes sign; DEC-059's hand re-anchor of the queen saw exactly that
// (one centipawn on one of seven pinned positions). The hold runs on the
// smooth vector, and an emitted table rounds it either way.
TEST_CASE("moving along a gauge moves no fixture row's score")
{
  const std::string path = fixture_path();
  REQUIRE(write_gauge_fixture(path));

  dataset_t data;
  REQUIRE(load_fixture(path, &data));
  REQUIRE(data.size() == positions.size() + 4);

  std::vector<double> params(PARAM_COUNT, 0.0);
  tuner_layout::starting_params(params.data());
  const std::vector<int64_t> weights = tuner_trace::engine_weights();

  const auto worst_move = [&](const std::vector<double>& moved) {
    double worst = 0.0;
    for (size_t row = 0; row < data.size(); ++row) {
      worst = std::max(worst,
                       std::fabs(tuner_trace::score(data, row, moved.data()) -
                                 tuner_trace::score(data, row, params.data())));
    }
    return worst;
  };

  const auto worst_exact_move = [&](const std::vector<int64_t>& moved) {
    int64_t worst = 0;
    for (size_t row = 0; row < data.size(); ++row) {
      worst = std::max(
          worst, std::abs(tuner_trace::exact_score(data, row, moved.data()) -
                          tuner_trace::exact_score(data, row, weights.data())));
    }
    return worst;
  };

  const std::vector<tuner_groups::gauge_t> gauges = tuner_groups::gauges();
  REQUIRE(gauges.size() == 7);

  const int c = 37;

  for (const tuner_groups::gauge_t& gauge : gauges) {
    CAPTURE(gauge.name);

    std::vector<double> along = params;
    std::vector<int64_t> along_exact = weights;
    for (const size_t column : gauge.level) {
      along[column] -= c;
      along_exact[column] -= c;
    }
    if (gauge.absorb < PARAM_COUNT) {
      along[gauge.absorb] += c;
      along_exact[gauge.absorb] += c;
    }

    // Non-vacuity: one of the level's columns moved alone does move a row, so
    // the fixture reads this gauge and the zero below is not a direction
    // nothing touches.
    double one_column = 0.0;
    for (const size_t column : gauge.level) {
      std::vector<double> single = params;
      single[column] -= c;
      one_column = std::max(one_column, worst_move(single));
    }

    CHECK(one_column > 1.0);
    CHECK(worst_move(along) < 1e-9);
    CHECK(worst_exact_move(along_exact) <= 1);
  }

  std::filesystem::remove(path);
}


// S275, re-targeted at S262. The fit's own descent, run twice from the shipped
// constants: once as the tuner runs it, descend(), and once as the optimiser
// alone. The plain update walks along every one of the seven gauges -- the
// precondition, established here rather than assumed, without which a hold
// that did nothing would pass -- and the tuner's step leaves all seven at the
// level it started from, while no row's score differs between the two runs.
// The 32 pawn columns no row reaches are measured rather than held: a gradient
// of exactly zero is a step of exactly zero, so they come out bit-identical
// from both runs. Under both optimisers.
TEST_CASE("the fit holds every gauge still and no score sees the hold")
{
  const std::string path = fixture_path();
  REQUIRE(write_gauge_fixture(path));

  dataset_t data;
  REQUIRE(load_fixture(path, &data));

  std::vector<double> start(PARAM_COUNT, 0.0);
  tuner_layout::starting_params(start.data());

  const std::vector<uint32_t> index = every_row(data);
  const std::vector<double> target = results_of(data);

  std::vector<uint8_t> mask;
  REQUIRE(tuner_groups::free_mask("all", &mask));

  // The seven written out here from the layout rather than read from
  // tuner_groups::gauges(), so a direction dropped from that list is still
  // checked: this is the test's own statement of what the fit has to hold. A
  // pawn stands on squares 8..55 of its table, the model's index mirrored for
  // Black.
  struct direction_t
  {
    std::string name;
    std::vector<size_t> level;
  };

  static const char* const names[6] = {"pawn", "knight", "bishop",
                                       "rook", "queen",  "king"};
  std::vector<direction_t> directions;

  for (size_t type = 0; type < MATERIAL_COUNT; ++type) {
    direction_t d{std::string("material/table ") + names[type], {}};
    for (const size_t base : {MG_BASE, EG_BASE}) {
      for (size_t square = 0; square < 64; ++square) {
        if (type == 0 && (square < 8 || square >= 56)) { continue; }
        d.level.push_back(base + type * 64 + square);
      }
    }
    directions.push_back(d);
  }

  for (const size_t base : {MG_BASE, EG_BASE}) {
    direction_t d{(base == MG_BASE) ? "psqt_mg[king]" : "psqt_eg[king]", {}};
    for (size_t square = 0; square < 64; ++square) {
      d.level.push_back(base + 5 * 64 + square);
    }
    directions.push_back(d);
  }

  const auto level_shift = [&](const direction_t& direction,
                               const std::vector<double>& params) {
    double sum = 0.0;
    for (const size_t column : direction.level) {
      sum += params[column] - start[column];
    }
    return sum / static_cast<double>(direction.level.size());
  };

  // K at the scale the sigmoid was written around, as in the gradient case
  // above. Adam at its default step. AdaGrad at ADAGRAD_HOLD_STEP and not its
  // default 30, because the two runs differ by rounding alone, and where the
  // descent is chaotic that rounding grows until it passes any bound with every
  // level still held within 1e-9: the comparison would then measure the chaos
  // and not the hold. The full-corpus fit at 30 has 9716070 training rows and
  // descended smoothly (S262_fits.txt); these rows do not. How large a step
  // stays quiet moves with the constants and the rows.
  //
  // GOLDEN (DEC-142): ADAGRAD_HOLD_STEP, the largest step on a ladder at most
  // half the smallest one at which any of 98 nearby starts passes 1e-9 by four
  // times these epochs, not a step this case happened to pass at. At S310
  // that smallest one was 5, `apart` here read 2.84e-12 and never passed
  // 6.68e-11 by then, and the shipped constants themselves went chaotic at 10
  // (adocs/data/S310_adagrad_step.txt); since S122 (2026-11-05) it is 5 again,
  // and since S124's coverage rows 6, with the readings below. Re-derived by
  // adocs/data/S310_adagrad_step.cpp, whose header states the rule and which
  // exits 2 until this follows it, whenever the constants or the fixture move.
  // The bound below does not follow it. A smaller step shows a small error in
  // the hold less than a larger one does; S310's step file has what that costs.
  // S122's candidate, DEC-353's 1245 fit, on S101's pair moved the onset
  // 5 -> 7 and the rule answered 3. With DEC-316's pair re-derived there
  // (DEC-354) the onset is 5 again and it answers 2: `apart` reads 1.02e-12
  // at epoch 300, every read of the 98 starts at most 4.68e-11, the smallest
  // plain walk 0.3832 (adocs/data/S122_goldens.txt). S124's nine coverage
  // pairs on that landing (124 rows, 128 with the gauge rows), the script's
  // second member found by identity since S124 -- the fixture less DEC-316's
  // pair, no longer its last -- move the onset 5 -> 6, four members' at 6, and
  // the rule answers 3: `apart` reads 5.68e-13 at epoch 300 and at most
  // 2.96e-12 through 1200 on the case's fixture, every read of the 98 starts at
  // most 7.5e-12, the smallest plain walk 1.3259
  // (adocs/data/S124_rebase_goldens.txt). Built on d83d6c0, before S122
  // landed, the same rows had moved the onset to 6 and the rule to 3 as well.
  // S102's four coverage pairs at its identity (132 rows, 136 with the gauge
  // rows) move the onset 6 -> 5, the rule answers 2: `apart` reads 9.09e-13
  // at epoch 300 and at most 1.48e-12 through 1200 on the case's fixture,
  // every read of the 98 starts at most 1.09e-11, the smallest plain walk
  // 0.1133, 11 times its floor (adocs/data/S102_preconditions.txt). S369's
  // mop-up at P1's weights, with S124's corner pair the coverage rule re-picked
  // for it, keeps the onset at 5 (members 7 5 5 5 8 6 6 6) and the rule answers
  // 1: `apart` reads 6.25e-13 at epoch 300 and at most 2.27e-12 through 1200 on
  // the case's fixture, every read of the 98 starts at most 1.85e-10, the
  // smallest plain walk 0.4626, 46 times its floor
  // (adocs/data/S369_goldens.txt). At S126's landing, the refit's constants on
  // the 134 rows with DEC-316's pair for 1132 (138 with the gauge rows), the
  // onset is 4 (members 30 5 5 4 8 6 6 6) and the rule answers 2: `apart`
  // reads 2.05e-12 at epoch 300 and at most 9.14e-11 through 1200 on the
  // case's fixture, every read of the 98 starts at most 5.65e-10, the smallest
  // plain walk 0.2148, 21 times its floor (adocs/data/S126_goldens.txt
  // section 15).
  constexpr double ADAGRAD_HOLD_STEP = 2.0;
  const double k = 1.0;
  const int epochs = 300;

  for (const tuner_optimiser::kind_t kind :
       {tuner_optimiser::ADAM, tuner_optimiser::ADAGRAD}) {
    // A string and not kind_name()'s const char*, which doctest prints as an
    // address.
    const std::string optimiser = tuner_optimiser::kind_name(kind);
    CAPTURE(optimiser);

    const double lr = (kind == tuner_optimiser::ADAM) ? 1.0 : ADAGRAD_HOLD_STEP;

    std::vector<double> held = start;
    std::vector<double> plain = start;
    tuner_optimiser::state_t held_state(PARAM_COUNT, kind);
    tuner_optimiser::state_t plain_state(PARAM_COUNT, kind);
    std::vector<double> grad;

    for (int epoch = 0; epoch < epochs; ++epoch) {
      tuner_trace::gradient(data, held.data(), k, index, 0, data.size(), 1,
                            target, &grad);
      tuner_optimiser::descend(grad, mask, start.data(), lr, &held_state,
                               held.data());

      tuner_trace::gradient(data, plain.data(), k, index, 0, data.size(), 1,
                            target, &grad);
      tuner_optimiser::update(grad, mask, lr, &plain_state, plain.data());
    }

    // The walk's floor is a precondition, not a golden: it says the plain run
    // moved every gauge, so that the hold below is a hold and not two runs
    // that never left the start.
    //
    // **0.01 since S083, by the owner (DEC-313 (5)).** At S083's constants
    // the smallest of the seven plain-update shifts is 0.1178 a square under
    // Adam, the rook's, and 0.0587 under AdaGrad, psqt_eg[king]'s; the largest
    // 4.0181, the knight's, and 4.5680, the pawn's. Every held shift is at
    // most 1.13e-14 (`adocs/data/S083s_gauge_walk.txt`). On S135's fixture,
    // six rows more (44 with the four gauge rows), the smallest is 0.3663
    // under Adam and 0.0437 under AdaGrad, both the rook's, the largest 4.4905,
    // the bishop's, and 5.0396, the pawn's, every hold at most 1.38e-14
    // (`adocs/data/S135_preconditions.txt`). At S135's piece placement fit
    // with DEC-316's two rows (46 with the gauge rows) the smallest is 0.2263
    // under Adam and **0.0135** under AdaGrad, both the rook's, every hold at
    // most 5.22e-15: still over the floor, now by a factor of 1.35 and no
    // longer four (0.0672 under AdaGrad at the fit without the two rows). With
    // S121's 38 coverage rows (84 with the gauge rows) at the identity table
    // the smallest is 0.6177 under Adam and 0.9240 under AdaGrad, both the
    // rook's, the largest 6.1937, the bishop's, and 6.5836, the pawn's, every
    // hold at most 5.66e-15 (`adocs/data/S121_preconditions.txt`). At S121's
    // candidate, the fitted table and the re-derived block, the smallest is
    // 0.1552 under Adam and 0.0671 under AdaGrad, both the rook's, the largest
    // 8.2585 and 6.9883, both the queen's, every hold at most 1.35e-14
    // (`adocs/data/S121_goldens.txt`). With S123's eight coverage rows (92
    // with the gauge rows) at its zero-weight landing the smallest is
    // **0.0235** under Adam, the bishop's, and 0.2272 under AdaGrad, the
    // bishop's again, the largest 4.9580, the queen's, and 4.4351, the
    // pawn's, every hold at most 8.88e-15: over the floor by a factor of
    // 2.35 (`adocs/data/S123_preconditions.txt`). With S125's four coverage
    // rows (96 with the gauge rows) at its zero-weight landing the smallest is
    // 0.0666 under Adam and 0.0760 under AdaGrad, both the bishop's, the
    // largest 3.8879 and 3.5522, both the queen's, every hold at most 1.22e-14
    // (`adocs/data/S125_preconditions.txt`). At S125's candidate, the 02567 fit
    // with S121's block re-derived, the smallest is **0.0124** under Adam, the
    // pawn's, and 0.0538 under AdaGrad, the bishop's, the largest 3.0976 and
    // 3.4942, both the knight's, every hold at most 1.35e-14: over the floor by
    // a factor of 1.24 (`adocs/data/S125_goldens.txt`). At S125's close, the
    // same scores with isolated pawns out of backward's column and in
    // isolated_backward's, the smallest is **0.0882** under Adam and 0.1165
    // under AdaGrad, both the bishop's, the largest 3.1452 and 3.5837, both the
    // knight's, every hold at most 6.88e-15: over the floor by a factor of 8.82
    // (`adocs/data/S125_close_inv6.txt`). With S101's twelve coverage rows (108
    // with the gauge rows) at its zero-weight landing the smallest is 0.9618
    // under Adam and 1.2480 under AdaGrad, both the bishop's, the
    // largest 4.0138, the knight's, and 4.1944, the pawn's, every hold at
    // most 8.22e-15
    // (`adocs/data/S101_preconditions.txt`). At S101's candidate, the 1234567
    // fit with DEC-316's pair (110 with the gauge rows), the smallest is 0.7951
    // under Adam, the knight's, and 0.6157 under AdaGrad, the bishop's, every
    // hold at most 1.13e-14 (`adocs/data/S101_goldens.txt`). Those AdaGrad
    // figures are at the step of 10 the case ran then; at ADAGRAD_HOLD_STEP on
    // the same constants the smallest is 0.7369, psqt_eg[king]'s, every hold at
    // most 6.66e-15 (`adocs/data/S310_adagrad_step.txt`). At S122's candidate,
    // DEC-353's 1245 fit with DEC-316's pair re-derived there (DEC-354), the
    // smallest is 1.2516 under Adam, the bishop's, and 0.3832 under AdaGrad at
    // the step of 2, psqt_eg[king]'s, apart 4.77e-12 and 1.02e-12
    // (`adocs/data/S122_goldens.txt`). With S124's nine coverage pairs (128
    // with the gauge rows) at its identity on that landing the smallest is
    // 0.6927 under Adam and 1.3259 under AdaGrad at its step of 3, both the
    // rook's, every hold at most 1.04e-14 (built on d83d6c0, 2.3017 and
    // 1.7570; `adocs/data/S124_rebase_goldens.txt`). The 0.1 of before
    // was set at f57b92f's constants, where the smallest walk was 0.32 and
    // 0.20, both the rook's (S275 read 0.22 on the mirror's path, which
    // ignored the clamp), and S083's AdaGrad walk falls under it. 0.01 sits
    // seven orders of magnitude above the hold's 1e-9 and under the smallest
    // walk (a factor of four or more at S083, 1.35 at S135), so the two runs
    // stay told apart. Re-read
    // with adocs/data/S083_tuner_preconditions.cpp `walk`, which runs this
    // case's descent and prints every direction's two shifts against this
    // floor, if the constants or the fixture move. A revert of S083 puts 0.1
    // back.
    for (const direction_t& direction : directions) {
      CAPTURE(direction.name);
      CAPTURE(level_shift(direction, plain));
      CAPTURE(level_shift(direction, held));

      CHECK(std::fabs(level_shift(direction, plain)) > 0.01);
      CHECK(std::fabs(level_shift(direction, held)) < 1e-9);
    }

    // No score sees the hold, and the fit did move: the agreement is between
    // two runs that changed the evaluation, not two copies of the start.
    double apart = 0.0;
    double travelled = 0.0;

    for (size_t row = 0; row < data.size(); ++row) {
      const double h = tuner_trace::score(data, row, held.data());
      const double p = tuner_trace::score(data, row, plain.data());
      const double s = tuner_trace::score(data, row, start.data());

      apart = std::max(apart, std::fabs(h - p));
      travelled = std::max(travelled, std::fabs(p - s));
    }

    CAPTURE(apart);
    CAPTURE(travelled);
    MESSAGE(std::string(tuner_optimiser::kind_name(kind))
            << " hold: runs apart " << apart << ", travelled " << travelled);
    CHECK(travelled > 50.0);
    CHECK(apart < 1e-6);

    // The 32 columns no pawn can stand on, both tables, both runs.
    size_t unreachable = 0;

    for (const size_t base : {MG_BASE, EG_BASE}) {
      for (size_t square = 0; square < 64; ++square) {
        if (square >= 8 && square < 56) { continue; }

        CAPTURE(square);
        CHECK(held[base + square] == start[base + square]);
        CHECK(plain[base + square] == start[base + square]);
        unreachable++;
      }
    }

    CHECK(unreachable == 32);
  }

  std::filesystem::remove(path);
}


// S126, DEC-371 (3). S121's eight mobility levels held by projection, on the
// tuner's own step, fit_step(), run twice from the shipped constants over the
// gauge fixture with every group free but S124's factors, frozen at F as the
// refit freezes them (an endgame level is null only at F): once with the hold
// `--hold-levels` builds and once without it, the step the tuner takes
// wherever a side of each level is frozen. The plain run walks along every
// level -- the precondition, established here rather than assumed, without
// which a hold that did nothing would pass -- and the held run keeps each
// level's sum, its row's cells less its table half's squares, within 1e-9 of
// the start, every gauge held with it. Then the hold's own move, made from the
// plain run's last vector, moves no score on a row the clamp binds at neither
// end: it moves along null directions alone.
//
// The two runs are not compared row for row, as the gauge case's are: a level
// is null only where the clamp does not bind, so once a fixture row's
// stage-two sum reaches the margin in either run the two descents part by the
// level's walk, which is what the hold is for. Adam alone, the refit's
// optimiser (DEC-371 (5)); the hold comes after whichever optimiser stepped,
// and AdaGrad's step in the gauge case is a golden derived for that case.
TEST_CASE("the fit holds the eight mobility levels still under --hold-levels")
{
  const std::string path = fixture_path();
  REQUIRE(write_gauge_fixture(path));

  dataset_t data;
  REQUIRE(load_fixture(path, &data));

  std::vector<double> start(PARAM_COUNT, 0.0);
  tuner_layout::starting_params(start.data());

  const std::vector<uint32_t> index = every_row(data);
  const std::vector<double> target = results_of(data);

  std::vector<uint8_t> mask;
  REQUIRE(tuner_groups::free_mask("all", &mask));
  REQUIRE(tuner_groups::freeze_mask("endgame_scale", &mask));

  // The eight written out here from the layout rather than read from
  // tuner_groups::levels(), so a level dropped from that list is still
  // checked: this is the test's own statement of what the hold has to hold.
  struct level_sum_t
  {
    std::string name;
    std::vector<size_t> cells;
    std::vector<size_t> squares;
    bool middlegame;
  };

  static const char* const pieces[4] = {"knight", "bishop", "rook", "queen"};
  std::vector<level_sum_t> levels;

  for (int type = 0; type < 4; ++type) {
    for (const bool middlegame : {true, false}) {
      level_sum_t level{
          std::string(pieces[type]) + (middlegame ? " middlegame" : " endgame"),
          {},
          {},
          middlegame};

      const size_t cells = (middlegame ? MOB_MG_BASE : MOB_EG_BASE) +
                           static_cast<size_t>(MOBILITY_OFFSET[type]);
      for (int c = 0; c < MOBILITY_WIDTH[type]; ++c) {
        level.cells.push_back(cells + static_cast<size_t>(c));
      }

      const size_t table =
          (middlegame ? MG_BASE : EG_BASE) + static_cast<size_t>(type + 1) * 64;
      for (size_t square = 0; square < 64; ++square) {
        level.squares.push_back(table + square);
      }

      levels.push_back(level);
    }
  }

  const auto level_shift = [&](const level_sum_t& level,
                               const std::vector<double>& params) {
    double sum = 0.0;
    for (const size_t cell : level.cells) {
      sum += params[cell] - start[cell];
    }
    for (const size_t square : level.squares) {
      sum -= params[square] - start[square];
    }
    return sum;
  };

  const std::vector<tuner_groups::gauge_t> gauges =
      tuner_groups::held_gauges(mask);
  REQUIRE(gauges.size() == 7);

  const std::vector<tuner_groups::tie_t> no_ties;
  const tuner_groups::level_hold_t hold = tuner_groups::level_hold(
      tuner_groups::held_levels(mask, no_ties, start.data()), gauges);
  const tuner_groups::level_hold_t unheld =
      tuner_groups::level_hold({}, gauges);
  REQUIRE(hold.levels.size() == 8);
  REQUIRE(unheld.kept.empty());

  // K and the step as the gauge case has them, and its 300 epochs.
  const double k = 1.0;
  const double lr = 1.0;
  const int epochs = 300;

  std::vector<double> held = start;
  std::vector<double> plain = start;
  tuner_optimiser::state_t held_state(PARAM_COUNT);
  tuner_optimiser::state_t plain_state(PARAM_COUNT);
  std::vector<double> grad;

  for (int epoch = 0; epoch < epochs; ++epoch) {
    tuner_trace::gradient(data, held.data(), k, index, 0, data.size(), 1,
                          target, &grad);
    tuner_optimiser::fit_step(&grad, mask, no_ties, hold, start.data(), lr,
                              &held_state, held.data());

    tuner_trace::gradient(data, plain.data(), k, index, 0, data.size(), 1,
                          target, &grad);
    tuner_optimiser::fit_step(&grad, mask, no_ties, unheld, start.data(), lr,
                              &plain_state, plain.data());
  }

  // The plain walk's floor is a precondition, not a golden: per column along
  // the level, the sum over W + 64, it is the gauge case's 0.01 a square.
  double smallest_walk = 1e300;
  double largest_held = 0.0;

  for (const level_sum_t& level : levels) {
    const double columns =
        static_cast<double>(level.cells.size() + level.squares.size());
    CAPTURE(level.name);
    CAPTURE(level_shift(level, plain) / columns);
    CAPTURE(level_shift(level, held));

    CHECK(std::fabs(level_shift(level, plain)) / columns > 0.01);
    CHECK(std::fabs(level_shift(level, held)) < 1e-9);

    smallest_walk =
        std::min(smallest_walk, std::fabs(level_shift(level, plain)) / columns);
    largest_held = std::max(largest_held, std::fabs(level_shift(level, held)));
  }

  MESSAGE("level hold: smallest plain walk "
          << smallest_walk << " a column, largest held sum " << largest_held);

  for (const tuner_groups::gauge_t& gauge : gauges) {
    double sum = 0.0;
    for (const size_t column : gauge.level) {
      sum += held[column] - start[column];
    }
    CAPTURE(gauge.name);
    CAPTURE(sum);
    CHECK(std::fabs(sum) < 1e-9);
  }

  // The hold's own move, from the plain run's last vector: every level back
  // at the start's sum, and no score moved on a row the clamp binds at neither
  // end. A row counts only for the levels it reads, a cell of the level's row
  // at a phase whose taper weights that half, so the zero below is not read
  // over rows the move cannot reach.
  std::vector<double> moved = plain;
  tuner_groups::hold_levels(hold, start.data(), moved.data());

  for (const level_sum_t& level : levels) {
    CAPTURE(level.name);
    CHECK(std::fabs(level_shift(level, moved)) < 1e-9);
  }

  const std::vector<tuner_trace::feature_t>& features =
      tuner_trace::feature_table().features;
  std::vector<uint8_t> read(levels.size(), 0);
  size_t compared = 0;
  double apart = 0.0;

  for (size_t row = 0; row < data.size(); ++row) {
    const double clear = LAZY_EVAL_MARGIN - 1.0;
    if (std::fabs(stage_two(data, row, plain.data())) >= clear ||
        std::fabs(stage_two(data, row, moved.data())) >= clear) {
      continue;
    }

    compared++;
    apart =
        std::max(apart, std::fabs(tuner_trace::score(data, row, moved.data()) -
                                  tuner_trace::score(data, row, plain.data())));

    for (uint32_t j = data.offsets[row]; j < data.offsets[row + 1]; ++j) {
      const tuner_trace::feature_t& f = features[data.entries[j].feature];

      for (size_t l = 0; l < levels.size(); ++l) {
        const bool weighted = levels[l].middlegame
                                  ? data.phase[row] > 0
                                  : data.phase[row] < GAME_PHASE_MAX;
        const uint32_t column = levels[l].middlegame ? f.mg : f.eg;
        if (weighted && column >= levels[l].cells.front() &&
            column <= levels[l].cells.back()) {
          read[l] = 1;
        }
      }
    }
  }

  CAPTURE(compared);
  CAPTURE(apart);
  MESSAGE("level hold: " << compared << " of " << data.size()
                         << " rows clear of the clamp at both ends, apart "
                         << apart);

  for (size_t l = 0; l < levels.size(); ++l) {
    CAPTURE(levels[l].name);
    CHECK(read[l] == 1);
  }
  CHECK(apart < 1e-9);

  std::filesystem::remove(path);
}


// S126, phase 2 (phase 1's fast check, finding (a)). fit_step() copies the
// ties and then holds the levels, because a level's sum counts its tied cells
// and they hold their anchor's value only once copied. The other way round the
// hold reads each tied cell at the anchor's value from before this step's
// move, and the copy after it puts the move back into the row: each queen
// sum ends off by the anchor's step once per tied cell, every step. The level
// case above runs with no tie, so it cannot see the order; this is its held
// run again with S121's shipped ties, mobility_queen_mg and _eg 26 and 27 tied
// to 25 (DEC-371 (13)), each tied cell out of the mask as tools/tuner.cpp
// takes it, the ties copied once before the first step as the tuner copies
// them. The preconditions first: the fixture's rows read a queen cell from 25
// up at both halves, and at the last epoch each anchor still takes a step of
// its own -- descend() alone, from a copy of the run's state -- which is what
// the wrong order would leave in its sum. Then the level case's bound on every
// level's sum and every gauge's, and each tied cell bit-equal to its anchor.
// Red with the two calls swapped (adocs/data/S126_phase2_plants.patch).
TEST_CASE("the fit copies the ties before it holds the levels")
{
  const std::string path = fixture_path();
  REQUIRE(write_queen_fixture(path));

  dataset_t data;
  REQUIRE(load_fixture(path, &data));

  std::vector<double> start(PARAM_COUNT, 0.0);
  tuner_layout::starting_params(start.data());

  const std::vector<uint32_t> index = every_row(data);
  const std::vector<double> target = results_of(data);

  std::vector<uint8_t> mask;
  REQUIRE(tuner_groups::free_mask("all", &mask));
  REQUIRE(tuner_groups::freeze_mask("endgame_scale", &mask));

  std::vector<tuner_groups::tie_t> ties;
  std::string why;
  REQUIRE(tuner_groups::parse_ties(
      "mobility_queen_mg 26 25\nmobility_queen_mg 27 25\n"
      "mobility_queen_eg 26 25\nmobility_queen_eg 27 25\n",
      &ties, &why));
  REQUIRE(ties.size() == 4);
  REQUIRE(tuner_groups::ties_fit_mask(ties, mask, &why));
  for (const tuner_groups::tie_t& tie : ties) {
    mask[tie.tied] = 0;
  }

  const std::vector<tuner_groups::gauge_t> gauges =
      tuner_groups::held_gauges(mask);
  REQUIRE(gauges.size() == 7);
  const tuner_groups::level_hold_t hold = tuner_groups::level_hold(
      tuner_groups::held_levels(mask, ties, start.data()), gauges);
  REQUIRE(hold.levels.size() == 8);

  // The queen's two rows, from the layout: table index 3, cells 25 to 27.
  const size_t queen_mg = MOB_MG_BASE + static_cast<size_t>(MOBILITY_OFFSET[3]);
  const size_t queen_eg = MOB_EG_BASE + static_cast<size_t>(MOBILITY_OFFSET[3]);
  REQUIRE(MOBILITY_WIDTH[3] == 28);

  bool reach_mg = false;
  bool reach_eg = false;
  const std::vector<tuner_trace::feature_t>& features =
      tuner_trace::feature_table().features;

  for (size_t row = 0; row < data.size(); ++row) {
    for (uint32_t j = data.offsets[row]; j < data.offsets[row + 1]; ++j) {
      const tuner_trace::entry_t e = data.entries[j];
      if (e.coef == 0) { continue; }

      const tuner_trace::feature_t& f = features[e.feature];
      reach_mg = reach_mg || (data.phase[row] > 0 && f.mg >= queen_mg + 25 &&
                              f.mg <= queen_mg + 27);
      reach_eg = reach_eg || (data.phase[row] < GAME_PHASE_MAX &&
                              f.eg >= queen_eg + 25 && f.eg <= queen_eg + 27);
    }
  }

  CHECK(reach_mg);
  CHECK(reach_eg);

  // The level case's K, step and epochs.
  const double k = 1.0;
  const double lr = 1.0;
  const int epochs = 300;

  std::vector<double> params = start;
  tuner_groups::copy_ties(ties, params.data());
  tuner_optimiser::state_t state(PARAM_COUNT);
  std::vector<double> grad;

  for (int epoch = 0; epoch < epochs; ++epoch) {
    tuner_trace::gradient(data, params.data(), k, index, 0, data.size(), 1,
                          target, &grad);

    if (epoch == epochs - 1) {
      std::vector<double> own = grad;
      tuner_groups::fold_ties(ties, &own);
      std::vector<double> stepped = params;
      tuner_optimiser::state_t copy = state;
      tuner_optimiser::descend(own, mask, start.data(), lr, &copy,
                               stepped.data());

      for (const tuner_groups::tie_t& tie : ties) {
        const double step = stepped[tie.anchor] - params[tie.anchor];
        CAPTURE(tie.anchor);
        CAPTURE(step);
        CHECK(std::fabs(step) > 1e-6);
      }
    }

    tuner_optimiser::fit_step(&grad, mask, ties, hold, start.data(), lr, &state,
                              params.data());
  }

  // Every level's sum, from the layout as the level case writes them.
  static const char* const pieces[4] = {"knight", "bishop", "rook", "queen"};
  double largest = 0.0;

  for (int type = 0; type < 4; ++type) {
    for (const bool middlegame : {true, false}) {
      const size_t cells = (middlegame ? MOB_MG_BASE : MOB_EG_BASE) +
                           static_cast<size_t>(MOBILITY_OFFSET[type]);
      const size_t table =
          (middlegame ? MG_BASE : EG_BASE) + static_cast<size_t>(type + 1) * 64;

      double sum = 0.0;
      for (int c = 0; c < MOBILITY_WIDTH[type]; ++c) {
        const size_t cell = cells + static_cast<size_t>(c);
        sum += params[cell] - start[cell];
      }
      for (size_t square = 0; square < 64; ++square) {
        sum -= params[table + square] - start[table + square];
      }

      const std::string piece = pieces[type];
      CAPTURE(piece);
      CAPTURE(middlegame);
      CAPTURE(sum);
      CHECK(std::fabs(sum) < 1e-9);
      largest = std::max(largest, std::fabs(sum));
    }
  }

  for (const tuner_groups::gauge_t& gauge : gauges) {
    double sum = 0.0;
    for (const size_t column : gauge.level) {
      sum += params[column] - start[column];
    }
    CAPTURE(gauge.name);
    CAPTURE(sum);
    CHECK(std::fabs(sum) < 1e-9);
  }

  for (const tuner_groups::tie_t& tie : ties) {
    CAPTURE(tie.tied);
    CHECK(params[tie.tied] == params[tie.anchor]);
  }

  MESSAGE("tie order: largest held level sum " << largest);

  std::filesystem::remove(path);
}


// S100's planted-vector recovery, on the trace path and in the fast suite. The
// labels are sigmoid(K * score) at a vector that differs from the shipped one
// in one group -- feature_audit's `--plant` numbers, S100's less the two S134
// folded -- and that group alone is fitted from the shipped constants, so the
// only answer that drives the error to zero is the planted one. A frozen base
// is the shape S100 found exact for every group; the joint fit is the run the
// step file records over a corpus slice.
namespace
{

struct plant_t
{
  const char* group;
  std::vector<std::pair<size_t, double>> values;
  int epochs = 6000;
  // Where the free group starts when that is not what ships: S122's curve is
  // recovered from its seed, which shipped until S122's fit and no longer does.
  std::vector<std::pair<size_t, double>> start = {};
};

void check_recovery(const std::vector<plant_t>& plants,
                    const dataset_t& data = trace_positions())
{
  const tuner_trace::model_t& model = tuner_trace::engine_model();

  std::vector<double> shipped(PARAM_COUNT, 0.0);
  tuner_layout::starting_params(shipped.data());

  const double k = 1.0;

  for (const plant_t& plant : plants) {
    const std::string group = plant.group;
    CAPTURE(group);

    std::vector<double> planted = shipped;
    for (const auto& [param, value] : plant.values) {
      planted[param] = value;
    }

    std::vector<double> target(data.size());
    for (size_t row = 0; row < data.size(); ++row) {
      target[row] = tuner_target::sigmoid(
          tuner_trace::score(model, data, row, planted.data()), k);
    }

    std::vector<uint8_t> mask;
    REQUIRE(tuner_groups::free_mask(plant.group, &mask));

    // The tuner's own step, 1.0. Passed pawn bucket 1's middlegame weight is
    // the slowest to come back: few of these positions put a passer there at
    // a non-zero phase, and at 3000 epochs it read 13.02 against 14 planted,
    // at 6000 13.95. Supported's own seventh is the slowest since S125's fit,
    // from the distance and not the reach: it starts at 187 and -29 against 11
    // and 12 planted, and read 16.735 and 8.870 at 6000 epochs, red, 11.206 and
    // 11.887 at 12000, 11.022 and 11.988 at 16000, and both exact at 24000
    // (adocs/data/S125_goldens.txt), so that plant runs 16000 and the bound
    // below does not move. The 16000 is a budget and not a golden (DEC-331
    // (15)): this case reads the recovery within the half centipawn below, and
    // a budget too small goes red, as 6000 does.
    std::vector<double> fitted = shipped;
    for (const auto& [param, value] : plant.start) {
      fitted[param] = value;
    }
    fit(model, data, target, mask, k, 1.0, plant.epochs, &fitted);

    // Within half a centipawn is what the emitted integer needs to be the
    // planted one.
    for (const auto& [param, value] : plant.values) {
      CAPTURE(param);
      CAPTURE(fitted[param]);
      CHECK(std::fabs(fitted[param] - value) < 0.5);
    }

    // And the frozen rest came out bit-identical.
    for (size_t p = 0; p < PARAM_COUNT; ++p) {
      if (!mask[p]) { CHECK(fitted[p] == shipped[p]); }
    }
  }
}

}  // namespace


// One case per family, because the fits are nearly all of this binary's time
// and each ctest entry gets one clock: tests/CMakeLists.txt holds the split,
// and a new family is a case here and a word there.
TEST_CASE("a planted vector comes back: base")
{
  const std::vector<plant_t> plants = {
      {"passed_pawns",
       {{PP_MG_BASE + 0, 7},
        {PP_MG_BASE + 1, 14},
        {PP_MG_BASE + 2, 21},
        {PP_MG_BASE + 3, 33},
        {PP_MG_BASE + 4, 48},
        {PP_EG_BASE + 0, 11},
        {PP_EG_BASE + 1, 19},
        {PP_EG_BASE + 2, 30},
        {PP_EG_BASE + 3, 45},
        {PP_EG_BASE + 4, 70}}},
      // S135's four columns planted beside S100's three, feature_audit's
      // numbers for them: the group the fit frees is seven wide now, and a
      // column freed and not planted is one whose recovery nothing checks.
      {"piece_placement",
       {{PL_MG_BASE + 0, 28},
        {PL_MG_BASE + 1, 17},
        {PL_MG_BASE + 2, 9},
        {PL_MG_BASE + 3, -3},
        {PL_MG_BASE + 4, -6},
        {PL_MG_BASE + 5, -31},
        {PL_MG_BASE + 6, -14},
        {PL_EG_BASE + 0, 41},
        {PL_EG_BASE + 1, 8},
        {PL_EG_BASE + 2, 5},
        {PL_EG_BASE + 3, -7},
        {PL_EG_BASE + 4, -4},
        {PL_EG_BASE + 5, -26},
        {PL_EG_BASE + 6, -9}}},
      {"tempo", {{TEMPO_MG_BASE, 23}, {TEMPO_EG_BASE, 12}}},
  };

  check_recovery(plants);
}


TEST_CASE("a planted vector comes back: pawns")
{
  const std::vector<plant_t> plants = {
      // S125's (DEC-331 (11)): the three flats P0 refits, and five of its
      // seven groups, with numbers written here and derived from nothing
      // outside this repository. Doubled pawns by file and phalanx pawns by
      // rank are not planted: on these rows the fit returned none of
      // doubled_files' 14 halves and 5 of phalanx's 12 within half a
      // centipawn of a plant (2026-10-30) -- inferred, not measured: the
      // rows reach their cells at too few phases, or in too few independent
      // combinations, to tell a cell's halves or its neighbours apart,
      // S123's reason for its family -- so their recovery is unmeasured
      // here, and `feature_audit --plant` over a corpus slice is where it
      // would go (adocs/data/S125_preconditions.txt).
      {"pawn_structure",
       {{PS_MG_BASE + 0, -14},
        {PS_MG_BASE + 1, -6},
        {PS_MG_BASE + 2, -9},
        {PS_EG_BASE + 0, -21},
        {PS_EG_BASE + 1, -27},
        {PS_EG_BASE + 2, -5}}},
      {"isolated_backward", {{IB_MG_BASE, -8}, {IB_EG_BASE, 6}}},
      {"isolated_files",
       {{ISF_MG_BASE + 0, -3},
        {ISF_MG_BASE + 1, 4},
        {ISF_MG_BASE + 2, -5},
        {ISF_MG_BASE + 3, 6},
        {ISF_MG_BASE + 4, -7},
        {ISF_MG_BASE + 5, 8},
        {ISF_MG_BASE + 6, -9},
        {ISF_EG_BASE + 0, 5},
        {ISF_EG_BASE + 1, -6},
        {ISF_EG_BASE + 2, 7},
        {ISF_EG_BASE + 3, -8},
        {ISF_EG_BASE + 4, 9},
        {ISF_EG_BASE + 5, -10},
        {ISF_EG_BASE + 6, 11}}},
      {"backward_ranks",
       {{BKR_MG_BASE + 0, -4},
        {BKR_MG_BASE + 1, 5},
        {BKR_MG_BASE + 2, -6},
        {BKR_EG_BASE + 0, 7},
        {BKR_EG_BASE + 1, -8},
        {BKR_EG_BASE + 2, 9}}},
      {"supported",
       {{SUP_MG_BASE + 0, 3},
        {SUP_MG_BASE + 1, 5},
        {SUP_MG_BASE + 2, 7},
        {SUP_MG_BASE + 3, 9},
        {SUP_MG_BASE + 4, 11},
        {SUP_EG_BASE + 0, 4},
        {SUP_EG_BASE + 1, 6},
        {SUP_EG_BASE + 2, 8},
        {SUP_EG_BASE + 3, 10},
        {SUP_EG_BASE + 4, 12}},
       16000},
      {"weak_unopposed", {{WKU_MG_BASE, -7}, {WKU_EG_BASE, -11}}},
  };

  check_recovery(plants);
}


TEST_CASE("a planted vector comes back: threats")
{
  const std::vector<plant_t> plants = {
      // S101's, each with numbers written here and derived from nothing outside
      // this repository. threat_king runs 96000 epochs: its pawn cell's one
      // middlegame row stands at phase 2, so that half's gradient is scaled
      // twice by 2/24, and it read 0.70 at 6000 epochs and 2.39 at 24000
      // against 3 planted. Since S126's refit that cell starts at 95 rather
      // than 12, and at the 32000 it ran until then it read 10.73 against 3,
      // red; 64000 read 3.598, red, and 96000 and 128000 recover every cell
      // within the half centipawn, so it runs 96000, the smallest measured
      // green (S125's precedent; the bound and the planted values do not move;
      // adocs/data/S126_goldens.txt). A budget and not a golden (DEC-331 (15)):
      // a budget too small goes red.
      {"threat_pawn",
       {{TPW_MG_BASE + 0, 5},
        {TPW_MG_BASE + 1, -6},
        {TPW_MG_BASE + 2, 7},
        {TPW_MG_BASE + 3, -8},
        {TPW_EG_BASE + 0, -4},
        {TPW_EG_BASE + 1, 9},
        {TPW_EG_BASE + 2, -5},
        {TPW_EG_BASE + 3, 6}}},
      {"threat_piece",
       {{TPC_MG_BASE + 0, 5},
        {TPC_MG_BASE + 1, -6},
        {TPC_MG_BASE + 2, 7},
        {TPC_MG_BASE + 3, -8},
        {TPC_MG_BASE + 4, 9},
        {TPC_EG_BASE + 0, -4},
        {TPC_EG_BASE + 1, 6},
        {TPC_EG_BASE + 2, -7},
        {TPC_EG_BASE + 3, 8},
        {TPC_EG_BASE + 4, -9}}},
      {"threat_minor",
       {{TMN_MG_BASE + 0, 4},
        {TMN_MG_BASE + 1, -5},
        {TMN_EG_BASE + 0, -6},
        {TMN_EG_BASE + 1, 7}}},
      {"hanging_piece",
       {{HGP_MG_BASE + 0, -5},
        {HGP_MG_BASE + 1, 6},
        {HGP_MG_BASE + 2, -7},
        {HGP_MG_BASE + 3, 8},
        {HGP_EG_BASE + 0, 4},
        {HGP_EG_BASE + 1, -9},
        {HGP_EG_BASE + 2, 5},
        {HGP_EG_BASE + 3, -6}}},
      {"hanging_pawn", {{HGW_MG_BASE, 6}, {HGW_EG_BASE, -8}}},
      {"threat_king",
       {{TKG_MG_BASE + 0, 3},
        {TKG_MG_BASE + 1, -4},
        {TKG_MG_BASE + 2, 5},
        {TKG_MG_BASE + 3, -6},
        {TKG_EG_BASE + 0, -7},
        {TKG_EG_BASE + 1, 8},
        {TKG_EG_BASE + 2, -9},
        {TKG_EG_BASE + 3, 10}},
       96000},
      {"threat_push",
       {{TPU_MG_BASE + 0, -3},
        {TPU_MG_BASE + 1, 4},
        {TPU_MG_BASE + 2, -5},
        {TPU_MG_BASE + 3, 6},
        {TPU_EG_BASE + 0, 7},
        {TPU_EG_BASE + 1, -8},
        {TPU_EG_BASE + 2, 9},
        {TPU_EG_BASE + 3, -10}}},
  };

  check_recovery(plants);
}


TEST_CASE("a planted vector comes back: king_safety")
{
  const std::vector<plant_t> plants = {
      // S122's four linear groups (DEC-344 (3), (5)) from their zero landing,
      // each with numbers written here and derived from nothing outside this
      // repository. The curve is the next case's.
      {"ks_checks",
       {{KSK_MG_BASE + 0, -9},
        {KSK_MG_BASE + 1, -7},
        {KSK_MG_BASE + 2, -11},
        {KSK_MG_BASE + 3, -13},
        {KSK_EG_BASE + 0, -5},
        {KSK_EG_BASE + 1, -6},
        {KSK_EG_BASE + 2, -4},
        {KSK_EG_BASE + 3, -8}}},
      {"ks_weak", {{KSW_MG_BASE, -6}, {KSW_EG_BASE, -3}}},
      {"ks_defenders", {{KSD_MG_BASE, 5}, {KSD_EG_BASE, 2}}},
      {"ks_storm",
       {{KSS_MG_BASE + 0, -12},
        {KSS_MG_BASE + 1, -9},
        {KSS_MG_BASE + 2, -7},
        {KSS_MG_BASE + 3, -4},
        {KSS_MG_BASE + 4, -5},
        {KSS_MG_BASE + 5, -3},
        {KSS_MG_BASE + 6, -2},
        {KSS_EG_BASE + 0, -6},
        {KSS_EG_BASE + 1, -5},
        {KSS_EG_BASE + 2, -3},
        {KSS_EG_BASE + 3, -2},
        {KSS_EG_BASE + 4, -4},
        {KSS_EG_BASE + 5, -2},
        {KSS_EG_BASE + 6, -1}}},
  };

  check_recovery(plants);
}


// S124's family (DEC-350), on its own rows, S124's population: the cells from
// F and mop-up from zero, each fitted alone against labels its plant wrote.
// With every other constant frozen both are linear in their parameters, the
// factor in f_c because E1 is then fixed, so this is the screen's frozen fit
// in miniature; S126's joint refit is the chain rule's, which the gradient
// case above checks. Numbers written here and derived from nothing outside
// this file; the cells' inside [0, F], the box's. Each fit reads only the rows
// its parameters move -- a row in some cell, a row in mop-up's domain -- the
// rest giving those parameters nothing.
//
// **Mop-up's corner pair is one direction, not two.** The corner count is
// non-zero on king, bishop and knight against a king alone, whose phase p is
// always a knight's and a bishop's weight, so its middlegame and endgame
// columns are p and GAME_PHASE_MAX - p times one count on every row: the score
// sees that one combination and nothing else (feature_audit lists the
// dependency). The fit returns that sum and an arbitrary split --
// 12.348 and 14.696 against the 9 and 15 planted, 348.0 either way -- so the
// pair is held to its sum here and each of the other four halves to its
// plant. The middlegame halves come back slowly, phases of 2 to 6 giving them
// a twelfth of the endgame halves' weight: 6.715 against 6 at 12000 epochs,
// 6.124 at 24000, 6.038 at 32000 (the S124 step file), so mop-up runs 32000.
// A budget, not a golden.
TEST_CASE("a planted vector comes back: endgame")
{
  const dataset_t population = endgame_rows(false);

  const auto rows_where = [&](const auto& keep) {
    dataset_t out;
    for (size_t row = 0; row < population.size(); ++row) {
      if (!keep(row)) { continue; }
      tuner_trace::row_trace_t trace;
      trace.entries.assign(
          population.entries.begin() + population.offsets[row],
          population.entries.begin() + population.offsets[row + 1]);
      trace.side_entries.assign(
          population.side_entries.begin() + population.side_offsets[row],
          population.side_entries.begin() + population.side_offsets[row + 1]);
      trace.cells[0] = population.cells[2 * row];
      trace.cells[1] = population.cells[2 * row + 1];
      trace.phase = population.phase[row];
      trace.stm = population.stm[row];
      tuner_trace::append_row(trace, population.result[row],
                              population.score[row], population.ply[row], &out);
    }
    return out;
  };

  const dataset_t in_cells = rows_where([&](size_t row) {
    return population.cells[2 * row] != eval_trace::NO_CELL ||
           population.cells[2 * row + 1] != eval_trace::NO_CELL;
  });
  const uint32_t mopup_first =
      tuner_trace::feature_table().base[eval_trace::TERM_MOPUP];
  const uint32_t mopup_last =
      tuner_trace::feature_table().base[eval_trace::TERM_MOPUP + 1];
  const dataset_t in_domain = rows_where([&](size_t row) {
    for (uint32_t j = population.offsets[row]; j < population.offsets[row + 1];
         ++j) {
      const uint16_t f = population.entries[j].feature;
      if (f >= mopup_first && f < mopup_last) { return true; }
    }
    return false;
  });

  CAPTURE(in_cells.size());
  CAPTURE(in_domain.size());
  REQUIRE(in_cells.size() > 1000);
  REQUIRE(in_domain.size() > 500);

  check_recovery({{"endgame_scale",
                   {{EGS_BASE + 0, 40},
                    {EGS_BASE + 1, 9},
                    {EGS_BASE + 2, 33},
                    {EGS_BASE + 3, 51},
                    {EGS_BASE + 4, 77},
                    {EGS_BASE + 5, 110},
                    {EGS_BASE + 6, 90},
                    {EGS_BASE + 7, 120},
                    {EGS_BASE + 8, 125},
                    {EGS_BASE + 9, 30},
                    {EGS_BASE + 10, 70},
                    {EGS_BASE + 11, 85},
                    {EGS_BASE + 12, 100}}}},
                 in_cells);

  // Mop-up, fitted as check_recovery() fits, its corner pair read as its sum.
  const tuner_trace::model_t& model = tuner_trace::engine_model();
  std::vector<double> shipped(PARAM_COUNT, 0.0);
  tuner_layout::starting_params(shipped.data());

  std::vector<double> planted = shipped;
  const double plant[2][MOPUP_COUNT] = {{6, 4, 9}, {12, 7, 15}};
  for (size_t i = 0; i < MOPUP_COUNT; ++i) {
    planted[MOP_MG_BASE + i] = plant[0][i];
    planted[MOP_EG_BASE + i] = plant[1][i];
  }

  const double k = 1.0;
  std::vector<double> target(in_domain.size());
  for (size_t row = 0; row < in_domain.size(); ++row) {
    target[row] = tuner_target::sigmoid(
        tuner_trace::score(model, in_domain, row, planted.data()), k);
  }

  std::vector<uint8_t> mask;
  REQUIRE(tuner_groups::free_mask("mopup", &mask));

  std::vector<double> fitted = shipped;
  fit(model, in_domain, target, mask, k, 1.0, 32000, &fitted);

  for (const size_t i : {MOPUP_CENTRE, MOPUP_KINGS}) {
    CAPTURE(i);
    CAPTURE(fitted[MOP_MG_BASE + i]);
    CAPTURE(fitted[MOP_EG_BASE + i]);
    CHECK(std::fabs(fitted[MOP_MG_BASE + i] - plant[0][i]) < 0.5);
    CHECK(std::fabs(fitted[MOP_EG_BASE + i] - plant[1][i]) < 0.5);
  }

  // The corner at king, bishop and knight's phase p: p mg + (T - p) eg, over T
  // = GAME_PHASE_MAX so it is in centipawns.
  const double t = GAME_PHASE_MAX;
  const double kbn = phase_value[W_KNIGHT] + phase_value[W_BISHOP];
  const double corner_planted =
      (kbn * plant[0][MOPUP_CORNER] + (t - kbn) * plant[1][MOPUP_CORNER]) / t;
  const double corner_fitted =
      (kbn * fitted[MOP_MG_BASE + MOPUP_CORNER] +
       (t - kbn) * fitted[MOP_EG_BASE + MOPUP_CORNER]) /
      t;
  CAPTURE(fitted[MOP_MG_BASE + MOPUP_CORNER]);
  CAPTURE(fitted[MOP_EG_BASE + MOPUP_CORNER]);
  CHECK(std::fabs(corner_fitted - corner_planted) < 0.5);

  for (size_t p = 0; p < PARAM_COUNT; ++p) {
    if (!mask[p]) { CHECK(fitted[p] == shipped[p]); }
  }
}


// S122's curve from its seed, d 2048, at the tuner's own step, 1.0: run before
// any fit, because whether Adam leaves the curve's linear regime from the seed
// was unmeasured (DEC-344 (2)). The second is planted at c 0, where a side with
// no other input sits at x = 0 and has no slope, S262's flat part. Numbers
// written here and derived from nothing.
//
// **It leaves the linear regime, and slowly along one direction: a slow case,
// not a fast one.** Measured on these rows at phase 1 (2026-11-02, the S122
// step file): at the 6000 epochs the other families take, the error to the
// planted labels had fallen three orders and the middlegame half was within
// about a centipawn, but the endgame constant stood 15 from the first plant and
// 39 from the second -- a constant moves every king's x and is read only where
// the two kings' x differ, which in the endgame half these rows rarely put
// apart. The first plant came back within half a centipawn by 28000 epochs
// (0.478 there, 0.232 at 32000), the second by 76000 (0.520 at 72000, 0.324 at
// 80000, its last slow input the knight checks' endgame half). So the budgets
// are 32000 and 80000, budgets and not goldens, and the case runs in its own
// entry under the `slow` label: it cannot meet S309's bar of 30 s at -j12, and
// tests/CMakeLists.txt says so beside it.
//
// **From the seed, said since S122's fit ships.** Until then the shipped curve
// was the seed and the fit started there by default; DEC-353's 1245 curve
// ships now, its weights tens of centipawns from either plant, and from there
// the 32000 and 80000 epochs read 2.87 and 1.01 off. The question this case
// asks is the seed's, so both plants start there: the constant 45 in each
// half and every other input 0 (adocs/data/S122_goldens.txt).
TEST_CASE("a planted vector comes back: king_curve")
{
  std::vector<std::pair<size_t, double>> seed;
  for (size_t input = 0; input < KS_CURVE_INPUTS; ++input) {
    seed.push_back({KSC_MG_BASE + input, input == 0 ? 45.0 : 0.0});
    seed.push_back({KSC_EG_BASE + input, input == 0 ? 45.0 : 0.0});
  }

  const std::vector<plant_t> plants = {
      {"ks_curve",
       {{KSC_MG_BASE + 0, 30}, {KSC_MG_BASE + 1, 14},  {KSC_MG_BASE + 2, 11},
        {KSC_MG_BASE + 3, 9},  {KSC_MG_BASE + 4, 22},  {KSC_MG_BASE + 5, 7},
        {KSC_MG_BASE + 6, 16}, {KSC_MG_BASE + 7, 13},  {KSC_MG_BASE + 8, 15},
        {KSC_MG_BASE + 9, 19}, {KSC_MG_BASE + 10, 10}, {KSC_MG_BASE + 11, -8},
        {KSC_EG_BASE + 0, 20}, {KSC_EG_BASE + 1, 7},   {KSC_EG_BASE + 2, 6},
        {KSC_EG_BASE + 3, 5},  {KSC_EG_BASE + 4, 12},  {KSC_EG_BASE + 5, 4},
        {KSC_EG_BASE + 6, 9},  {KSC_EG_BASE + 7, 7},   {KSC_EG_BASE + 8, 8},
        {KSC_EG_BASE + 9, 10}, {KSC_EG_BASE + 10, 6},  {KSC_EG_BASE + 11, -5}},
       32000,
       seed},
      {"ks_curve",
       {{KSC_MG_BASE + 0, 0},  {KSC_MG_BASE + 1, 14},  {KSC_MG_BASE + 2, 11},
        {KSC_MG_BASE + 3, 9},  {KSC_MG_BASE + 4, 22},  {KSC_MG_BASE + 5, 7},
        {KSC_MG_BASE + 6, 16}, {KSC_MG_BASE + 7, 13},  {KSC_MG_BASE + 8, 15},
        {KSC_MG_BASE + 9, 19}, {KSC_MG_BASE + 10, 10}, {KSC_MG_BASE + 11, -8},
        {KSC_EG_BASE + 0, 0},  {KSC_EG_BASE + 1, 7},   {KSC_EG_BASE + 2, 6},
        {KSC_EG_BASE + 3, 5},  {KSC_EG_BASE + 4, 12},  {KSC_EG_BASE + 5, 4},
        {KSC_EG_BASE + 6, 9},  {KSC_EG_BASE + 7, 7},   {KSC_EG_BASE + 8, 8},
        {KSC_EG_BASE + 9, 10}, {KSC_EG_BASE + 10, 6},  {KSC_EG_BASE + 11, -5}},
       80000,
       seed},
  };

  check_recovery(plants);
}


namespace
{

// A synthetic nonlinear group over chesso's own counts: each side's king
// danger, the four attacker counts and the zone incidences the engine already
// counts per colour (king_safety_features()), weighted and squared above zero
// -- the shape S122's curve is written for -- and subtracted from that side's
// score, outside the clamp. Its per-side entries come from the engine's
// accessor and not from a trace call; everything after that is the path a
// traced group takes: the dataset's per-side entries, the model's group, the
// smooth score, the gradient and the seed. Since S122 the engine's own curve
// is group 0 of the model, at its seed, where it scores nothing, so this one
// is group 1.
constexpr size_t DANGER_INPUTS = 5;
constexpr double DANGER_DIVISOR = 64.0;
constexpr uint8_t DANGER_GROUP = 1;

tuner_trace::model_t danger_model()
{
  tuner_trace::model_t model = tuner_trace::engine_model();
  REQUIRE(model.groups.size() == DANGER_GROUP);
  model.param_count = PARAM_COUNT + 2 * DANGER_INPUTS;

  tuner_trace::group_t group;
  group.name = "king danger";
  group.divisor = DANGER_DIVISOR;
  group.sign = -1.0;

  for (size_t i = 0; i < DANGER_INPUTS; ++i) {
    group.inputs.push_back(
        {static_cast<uint32_t>(PARAM_COUNT + i),
         static_cast<uint32_t>(PARAM_COUNT + DANGER_INPUTS + i)});
  }

  model.groups.push_back(group);
  return model;
}


// trace_positions() with each row's per-side danger inputs attached.
dataset_t danger_positions()
{
  game_t game;
  initialize_game_const_data(&game);

  std::vector<std::string> fens;
  for (const std::string& fen : positions) {
    fens.push_back(fen);
    fens.push_back(mirror_fen(fen));
  }
  for (const std::string& fen : all_test_fens()) {
    fens.push_back(fen);
  }

  dataset_t data;

  for (const std::string& fen : fens) {
    REQUIRE(load_FEN(fen, &game));

    tuner_trace::row_trace_t trace;
    std::string error;
    REQUIRE(tuner_trace::trace_board(&game.board, &trace, &error));

    int counts[2][KS_FEATURE_COUNT];
    king_safety_features(&game.board, counts);

    for (int side = 0; side < 2; ++side) {
      for (size_t input = 0; input < DANGER_INPUTS; ++input) {
        if (counts[side][input] == 0) { continue; }
        trace.side_entries.push_back(
            {DANGER_GROUP, static_cast<uint8_t>(side),
             static_cast<uint16_t>(input),
             static_cast<int16_t>(counts[side][input])});
      }
    }

    tuner_trace::append_row(trace, 0.5f, 0, 0, &data);
  }

  return data;
}

}  // namespace


// The nonlinear group's derivative, checked as the linear terms' is: by
// central differences, over each of the group's ten parameters, at weights
// where every side the group reads sits on the transform's rising part. The
// linear parameters' derivative is the case above's; over these positions some
// table columns' gradients nearly cancel across rows, and a relative error
// there measures the sigmoid's curvature, not the derivative. Under option B1
// the danger inputs' scales are large, so their steps sit nearer the
// cancellation floor: the case reads 9.97809e-8 at 1217, danger_mg[3], scale
// 37.7, a factor of 10.0, where the plain step read 2.9167e-8 at 1222, a
// factor of 34 (adocs/data/S102_b1_reading.txt).
TEST_CASE("a nonlinear group's gradient is the derivative of the error")
{
  const tuner_trace::model_t model = danger_model();
  const dataset_t data = danger_positions();
  const std::vector<uint32_t> index = every_row(data);

  std::vector<double> params(model.param_count, 0.0);
  tuner_layout::starting_params(params.data());
  for (size_t i = 0; i < DANGER_INPUTS; ++i) {
    params[PARAM_COUNT + i] = 6.0 + i;
    params[PARAM_COUNT + DANGER_INPUTS + i] = 3.0 + i;
  }

  // The precondition: the group moves scores here, on both colours' kings,
  // and no side's sum is near the transform's kink at zero, where the two
  // one-sided second derivatives differ.
  size_t white_danger = 0;
  size_t black_danger = 0;
  double nearest_kink = 1e9;

  for (size_t row = 0; row < data.size(); ++row) {
    const tuner_trace::group_sums_t x = tuner_trace::group_sums(
        model.groups[DANGER_GROUP], DANGER_GROUP, data, row, params.data());

    for (int side = 0; side < 2; ++side) {
      for (const double sum : {x.mg[side], x.eg[side]}) {
        if (sum != 0.0) { nearest_kink = std::min(nearest_kink, sum); }
      }
      if (x.mg[side] > 0.0) { (side == 0 ? white_danger : black_danger)++; }
    }
  }

  CAPTURE(white_danger);
  CAPTURE(black_danger);
  CAPTURE(nearest_kink);
  CHECK(white_danger > 100);
  CHECK(black_danger > 100);
  CHECK(nearest_kink > 1.0);

  std::vector<double> target(data.size());
  for (size_t i = 0; i < data.size(); ++i) {
    target[i] = (i % 3 == 0) ? 1.0 : ((i % 3 == 1) ? 0.5 : 0.0);
  }

  const double k = 1.0;
  std::vector<double> analytic;
  tuner_trace::gradient(model, data, params.data(), k, index, 0, index.size(),
                        1, target, &analytic);
  REQUIRE(analytic.size() == model.param_count);
  CHECK(mean_ulps(model, data, params.data(), k, index, target) <= MEAN_ULPS);

  const difference_check_t check =
      check_differences(model, data, params, k, index, target, analytic, 0.01,
                        PARAM_COUNT, model.param_count);

  CAPTURE(check.worst);
  CAPTURE(check.worst_param);
  MESSAGE("group: worst relative error " << check.worst << " at parameter "
                                         << check.worst_param);
  CHECK(check.checked == 2 * DANGER_INPUTS);
  CHECK(check.worst < 1e-6);

  for (size_t p = PARAM_COUNT; p < model.param_count; ++p) {
    CAPTURE(p);
    CHECK(std::fabs(analytic[p]) > 1e-12);
  }
}


// (5) of S262: max(0, x)^2 has slope exactly zero at x = 0, so a group seeded
// at zero weights has a gradient of exactly zero and a fit never moves it.
// derive_seed() puts each side's mean sum at the transform's unit over this
// data (DEC-134 form b), and from there the fit recovers a planted group --
// with the shipped linear terms frozen, so the group is the only thing that
// can move.
TEST_CASE("a nonlinear group stuck at zero is recovered from its derived seed")
{
  const tuner_trace::model_t model = danger_model();
  const dataset_t data = danger_positions();
  const std::vector<uint32_t> index = every_row(data);

  std::vector<double> base(model.param_count, 0.0);
  tuner_layout::starting_params(base.data());

  // The planted group, written here and derived from nothing outside this
  // file; its only job is to be a vector a correct fit gets back.
  static const double planted_mg[DANGER_INPUTS] = {14, 9, 11, 18, 4};
  static const double planted_eg[DANGER_INPUTS] = {6, 4, 5, 8, 2};

  std::vector<double> planted = base;
  for (size_t i = 0; i < DANGER_INPUTS; ++i) {
    planted[PARAM_COUNT + i] = planted_mg[i];
    planted[PARAM_COUNT + DANGER_INPUTS + i] = planted_eg[i];
  }

  const double k = 1.0;
  std::vector<double> target(data.size());
  for (size_t row = 0; row < data.size(); ++row) {
    target[row] = tuner_target::sigmoid(
        tuner_trace::score(model, data, row, planted.data()), k);
  }

  // The group alone is free.
  std::vector<uint8_t> mask(model.param_count, 0);
  for (size_t p = PARAM_COUNT; p < model.param_count; ++p) {
    mask[p] = 1;
  }

  // From zero: the planted labels are not met, and still the gradient over the
  // group is exactly zero and the fit does not move it.
  {
    std::vector<double> grad;
    tuner_trace::gradient(model, data, base.data(), k, index, 0, data.size(), 4,
                          target, &grad);

    const double start_error = tuner_trace::error_range(
        model, data, base.data(), k, index, 0, data.size(), 4, target);
    CAPTURE(start_error);
    CHECK(start_error > 1e-6);

    for (size_t p = PARAM_COUNT; p < model.param_count; ++p) {
      CAPTURE(p);
      CHECK(grad[p] == 0.0);
    }

    std::vector<double> stuck = base;
    fit(model, data, target, mask, k, 1.0, 50, &stuck);
    for (size_t p = PARAM_COUNT; p < model.param_count; ++p) {
      CHECK(stuck[p] == 0.0);
    }
  }

  // From the derived seed: every input seeded positive, and the fit recovers
  // the planted group.
  std::vector<double> seeded = base;
  tuner_trace::derive_seed(model, DANGER_GROUP, data, index, 0, data.size(),
                           seeded.data());

  for (size_t p = PARAM_COUNT; p < model.param_count; ++p) {
    CAPTURE(p);
    CHECK(seeded[p] > 0.0);
  }

  // A fifth of the linear terms' step. Measured at S262 from this seed: at
  // 1.0 and at 0.3 the fit stalls at an error of 9.2e-8 and 8.8e-8, short of
  // the planted group -- on these positions without their mirrored half it
  // stalled at 7.2e-8 with two endgame weights negative, their sides pushed
  // onto the transform's flat part where nothing pulls them back -- and at 0.2
  // and 0.1 it comes back to the planted numbers. A curve's step is its own,
  // and S122 inherits that.
  std::vector<double> fitted = seeded;
  fit(model, data, target, mask, k, 0.2, 5000, &fitted);

  const double final_error = tuner_trace::error_range(
      model, data, fitted.data(), k, index, 0, data.size(), 4, target);
  CAPTURE(final_error);

  for (size_t i = 0; i < DANGER_INPUTS; ++i) {
    CAPTURE(i);
    CAPTURE(fitted[PARAM_COUNT + i]);
    CAPTURE(fitted[PARAM_COUNT + DANGER_INPUTS + i]);
    CHECK(std::fabs(fitted[PARAM_COUNT + i] - planted_mg[i]) < 0.5);
    CHECK(std::fabs(fitted[PARAM_COUNT + DANGER_INPUTS + i] - planted_eg[i]) <
          0.5);
  }
}


// AdaGrad keeps the two promises Adam's step makes: a frozen parameter comes
// out bit-identical, and so does one whose gradient has always been zero.
TEST_CASE("adagrad leaves frozen and unreached parameters bit-identical")
{
  const std::string path = fixture_path();
  REQUIRE(write_fixture(path));

  dataset_t data;
  REQUIRE(load_fixture(path, &data));

  std::vector<double> start(PARAM_COUNT, 0.0);
  tuner_layout::starting_params(start.data());

  std::vector<uint8_t> mask;
  REQUIRE(tuner_groups::free_mask("all", &mask));
  REQUIRE(tuner_groups::freeze_mask("material", &mask));

  std::vector<double> params = start;
  fit(tuner_trace::engine_model(), data, results_of(data), mask, 1.0,
      tuner_optimiser::ADAGRAD_DEFAULT_LR, 100, &params);

  size_t moved = 0;
  for (size_t p = 0; p < PARAM_COUNT; ++p) {
    if (!mask[p]) { CHECK(params[p] == start[p]); }
    if (params[p] != start[p]) { moved++; }
  }

  for (const size_t base : {MG_BASE, EG_BASE}) {
    for (size_t square = 0; square < 64; ++square) {
      if (square >= 8 && square < 56) { continue; }
      CHECK(params[base + square] == start[base + square]);
    }
  }

  // Non-vacuity: the fit did move the free parameters.
  CAPTURE(moved);
  CHECK(moved > 100);

  std::filesystem::remove(path);
}
