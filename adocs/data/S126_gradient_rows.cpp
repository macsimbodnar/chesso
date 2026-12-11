// S126, option (a) of the owner's question on H1 (DEC-371 (9), DEC-393 (1); the
// S126 step file, "The owner's question on H1"): the fixture pair
// tests/test_tuner_gradient.cpp's "gradient() is the derivative of the error it
// descends" would gain at S126's refit, picked by DEC-316's rule and not by hand.
// RULED 2026-12-10 (DEC-406, route 4): the pair lands with S126, after S422's
// row-by-row difference. adocs/data/S101_gradient_rows.cpp's program, its rule
// and its form, with TARGET 1132 and the multiple below; written 2026-12-05 for
// S126's landing, after the SPRT's H1 and the coverage block for parameter 1163
// (adocs/data/S126_coverage_rows.cpp), before this program first ran.
//
// SINCE S422. The case takes each column's difference row by row
// (central_difference() in tests/test_tuner_gradient.cpp). In that form the 132
// rows read 1132 at 8.52595e-7, green, its O(h^2) term over |g| 3.03e-9 (S407,
// U4); the owner took the pair on that column (DEC-406). The rule below reads
// the analytic gradient alone, so the form does not enter it: TARGET is the
// constant 1132, fixed from the reading under WHAT IS RED. This program's own
// difference, relative_error(), is the form before S422: error_range()'s two
// double means, differenced. It is printed after the pick and is no part of the
// rule. It is kept, as S422 kept S101_gradient_rows.cpp's, so the readings it
// prints are those that named TARGET; the case's own readings are
// test_tuner_gradient's.
//
// WHAT IS RED, in the form before S422. At S126's refit, on the 132 rows the
// coverage programs re-derive (the 130 rows before S126's coverage block and its
// one pair), the case reads its
// worst relative error 1.18548e-05 at parameter 1132, `ks_defenders_eg[0]` (shipped
// 0, frozen in the fit with the screen's dropped defenders), against its 1e-6,
// under DEC-361's per-column step (B1). Without S126's coverage pair, on the 130
// rows, it read 1.00456e-05 there. DEC-316's class: a weight nearly stationary on
// the fixture, where the central difference's truncation term is large against the
// gradient (the S126 step file: with S102's dropped pair kept by hand the case read
// 8.39744e-7, the reading following from the fixture losing that pair). DEC-344 (9)
// reserves a recurrence on this bound to the owner; this is option (a) of the
// three put to him, DEC-316's and DEC-356's answer to the class.
//
// THE MULTIPLE. S101's rule picks the first eligible pair that puts |dE/d TARGET|
// at or above MULTIPLE times the base list's. At a fixed third derivative the
// relative error goes as 1 / |gradient| (S101_gradient_rows.cpp, WHY NOT S135'S
// THRESHOLD), so the law needs 11.85 to bring 1.18548e-05 to the bound. S101 set
// its multiple at 3 against a need of 2.07, a factor of 1.45 "a single next fit
// should not be able to take back"; the same factor over 11.85 is 17.2, and
// MULTIPLE is 18, the integer above it: 6.59e-7 by the law, a factor of 1.52. Set
// from the base reading above, before any candidate was read.
//
// THE RULE, S101's, stated before this ran. Candidates: all_test_fens(), the JSON
// suites' positions, in that function's sorted order, skipping any position the
// list already holds, either way round. Eligible: S121's, as the coverage blocks
// have it: load_FEN accepts it and its colour-mirror, its phase is 1 to 23, each
// sits more than a centipawn inside the lazy clamp at the shipped constants, each
// scores within 800 cp of level there, and each loads with either side to move.
// For each eligible candidate, in order, the pair (the position, then its mirror,
// the list's convention) is appended after the first BASE_ROWS rows, with the
// fixture's cycling labels continuing, and gradient() is taken at the shipped
// constants over all rows. The pick is the first pair that puts |dE/d TARGET| at or
// above MULTIPLE times the base list's. One pair; if none qualifies the program
// says so and exits 1. A pair `eligible` passed that then fails to load, or whose
// trace mismatches, is a defect and not a pair the rule passes over: the program
// stops on it. Nothing about the finite-difference check enters the rule: it reads
// the analytic gradient alone, so the pick is not chosen by the case passing.
//
// IT RE-DERIVES ITS OWN BLOCK (DEC-142). The base is the fixture's first BASE_ROWS =
// 132 rows, every row before this pair, asserted against the pair's marker comment
// in tests/test_eval_positions.hpp when the marker is there ("DEC-316's pair at
// S126's refit"), read from S126_POSITIONS_HPP (default the source tree's, under
// CHESSO_SOURCE_DIR); with the pair landed, the pick must be the landed pair or the
// program exits 1.
//
// READINGS AFTER THE PICK, NO PART OF THE RULE: the case's relative error at TARGET
// before and after the pair, at h 0.01 over TARGET's scale (B1), as S101's prints
// it; then, over the list with the pair, the case's worst and next relative error
// over every parameter, at h 0.01 over each column's scale, as the case takes
// them; and "a planted error in the gradient reads red under the scaled step"'s
// two columns, the largest scale and the smallest |gradient| above 1e-12, with
// each one's clean reading against the case's 1e-6.
//
// Built from the repository root after `cmake --build build`, in one line:
//
//   g++ -O2 -std=gnu++20 -march=native -DCHESSO_TRACE -DCHESSO_SOURCE_DIR=\"$PWD\"
//       -I src -I tools -I tests -isystem tests/doctest/doctest -isystem
//       tests/third_party/nlohmann adocs/data/S126_gradient_rows.cpp
//       build/src/libchesso_engine_trace.a -lpthread
//       -o build/S126_gradient_rows
//
//   build/S126_gradient_rows
//
// It prints the base's reading, every eligible candidate it tried until the pick,
// the pick as two C++ lines for tests/test_eval_positions.hpp, and the readings.
#ifndef CHESSO_SOURCE_DIR
#error "build with -DCHESSO_SOURCE_DIR=\"<repository root>\", as the header says"
#endif
#define DOCTEST_CONFIG_IMPLEMENT_WITH_MAIN
#include <doctest.h>
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <string>
#include <vector>
#include "bitboard.hpp"
#include "search_params.hpp"
#include "test_eval_positions.hpp"
#include "test_helpers.hpp"
#include "tuner_layout.hpp"
#include "tuner_trace.hpp"

namespace
{

using tuner_layout::KSD_EG_BASE;
using tuner_layout::PARAM_COUNT;
using tuner_trace::dataset_t;

constexpr size_t TARGET = KSD_EG_BASE + 0;  // ks_defenders_eg[0], parameter 1132
constexpr double MULTIPLE = 18.0;
constexpr size_t BASE_ROWS = 132;
constexpr int SCORE_LIMIT = 800;  // centipawns, White relative, either way
const char* const BLOCK_MARKER = "DEC-316's pair at S126's refit";

static_assert(TARGET == 1132, "the parameter the case reads red at");

game_t game;

int engine_phase(const std::string& fen)
{
  initialize_game_const_data(&game);
  if (!load_FEN(fen, &game)) { return -1; }
  return game_phase(&game.board);
}

// tests/test_tuner_gradient.cpp's write_fixture() at phase_shift 0, over any
// list: the labels cycle 1, 0.5, 0 by index and the scores step by 41.
bool write_rows(const std::string& path, const std::vector<std::string>& fens)
{
  std::ofstream out(path);
  if (!out) { return false; }

  static const double results[3] = {1.0, 0.5, 0.0};
  int score = -280;

  for (size_t i = 0; i < fens.size(); ++i) {
    const int phase = engine_phase(fens[i]);
    if (phase < 0) { return false; }
    out << fens[i] << '\t' << results[i % 3] << '\t' << score << '\t'
        << phase % (GAME_PHASE_MAX + 1) << '\n';
    score += 41;
    if (score > 300) { score -= 600; }
  }

  return out.good();
}

bool load_rows(const std::string& path, dataset_t* data)
{
  tuner_trace::load_report_t report;
  std::string error;
  return tuner_trace::load(path, data, &report, &error, 1) &&
         report.mismatches == 0;
}

// The analytic gradient over every row, as the case takes it (K = 1).
bool gradient_of(const std::vector<std::string>& fens,
                 const std::string& path,
                 std::vector<double>* analytic)
{
  dataset_t data;
  if (!write_rows(path, fens) || !load_rows(path, &data)) { return false; }

  std::vector<double> params(PARAM_COUNT, 0.0);
  tuner_layout::starting_params(params.data());

  std::vector<uint32_t> index(data.size());
  std::vector<double> target(data.size());
  for (size_t i = 0; i < data.size(); ++i) {
    index[i] = static_cast<uint32_t>(i);
    target[i] = data.result[i];
  }

  tuner_trace::gradient(data, params.data(), 1.0, index, 0, data.size(), 1, target,
                        analytic);
  return true;
}

// The case's step_scale(), as tests/test_tuner_gradient.cpp has it (B1).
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

// The case's relative error at one column, at h over its scale. A reading, no
// part of the rule.
double relative_error(const tuner_trace::model_t& model,
                      const dataset_t& data,
                      std::vector<double>* params,
                      const std::vector<uint32_t>& index,
                      const std::vector<double>& target,
                      double analytic,
                      size_t p,
                      double* numeric_out = nullptr)
{
  const double h = 0.01 / step_scale(model, data, params, p);
  const double saved = (*params)[p];
  (*params)[p] = saved + h;
  const double up = tuner_trace::error_range(model, data, params->data(), 1.0,
                                             index, 0, index.size(), 1, target);
  (*params)[p] = saved - h;
  const double down = tuner_trace::error_range(model, data, params->data(), 1.0,
                                               index, 0, index.size(), 1, target);
  (*params)[p] = saved;

  const double numeric = (up - down) / (2.0 * h);
  if (numeric_out != nullptr) { *numeric_out = numeric; }
  const double scale = std::max(std::fabs(numeric), std::fabs(analytic));
  const double difference = std::fabs(numeric - analytic);
  return (scale > 1e-12) ? difference / scale : difference;
}

struct list_t
{
  dataset_t data;
  std::vector<uint32_t> index;
  std::vector<double> target;
  std::vector<double> params;
  std::vector<double> analytic;
};

bool read_list(const std::vector<std::string>& fens,
               const std::string& path,
               list_t* out)
{
  if (!write_rows(path, fens) || !load_rows(path, &out->data)) { return false; }
  out->params.assign(PARAM_COUNT, 0.0);
  tuner_layout::starting_params(out->params.data());
  out->index.resize(out->data.size());
  out->target.resize(out->data.size());
  for (size_t i = 0; i < out->data.size(); ++i) {
    out->index[i] = static_cast<uint32_t>(i);
    out->target[i] = out->data.result[i];
  }
  tuner_trace::gradient(out->data, out->params.data(), 1.0, out->index, 0,
                        out->data.size(), 1, out->target, &out->analytic);
  return true;
}

// S121_coverage_rows.cpp's, as it is there.
std::string canonical_castling(const std::string& fen)
{
  std::vector<std::string> parts = split_string(fen);
  if (parts.size() != 6 || parts[2] == "-") { return fen; }
  std::string rights;
  for (const char c : std::string("KQkq")) {
    if (parts[2].find(c) != std::string::npos) { rights += c; }
  }
  parts[2] = rights;
  std::string out;
  for (size_t i = 0; i < parts.size(); ++i) {
    out += (i ? " " : "") + parts[i];
  }
  return out;
}

double stage_two(const tuner_trace::row_trace_t& trace, const double* p)
{
  const std::vector<tuner_trace::feature_t>& features =
      tuner_trace::feature_table().features;
  const double mg_weight = trace.phase / static_cast<double>(GAME_PHASE_MAX);
  const double eg_weight = 1.0 - mg_weight;
  double sum = 0.0;

  for (const tuner_trace::entry_t& e : trace.entries) {
    const tuner_trace::feature_t& f = features[e.feature];
    if (!tuner_trace::clamped_site(f.site)) { continue; }
    sum += e.coef * (p[f.mg] * mg_weight + p[f.eg] * eg_weight);
  }

  // S122's curve, inside the clamp as the case's stage_two() has it: each king's
  // x per half, max(0, x)^2 / 2048 taken off its side.
  double x[2][2] = {{0.0, 0.0}, {0.0, 0.0}};
  for (const tuner_trace::side_entry_t& e : trace.side_entries) {
    if (e.group != 0) { continue; }
    x[e.side][0] += e.coef * p[tuner_layout::KSC_MG_BASE + e.input];
    x[e.side][1] += e.coef * p[tuner_layout::KSC_EG_BASE + e.input];
  }
  for (int side = 0; side < 2; ++side) {
    const double own = (side == 0) ? -1.0 : 1.0;
    const double m = std::max(x[side][0], 0.0);
    const double n = std::max(x[side][1], 0.0);
    sum += own * (m * m * mg_weight + n * n * eg_weight) / KS_CURVE_DIVISOR;
  }

  return sum;
}

std::string with_side_to_move(const std::string& fen, char side)
{
  std::string flipped = fen;
  flipped[fen.find(' ') + 1] = side;
  return flipped;
}

bool loads_either_side(const std::string& fen)
{
  return load_FEN(with_side_to_move(fen, 'w'), &game) &&
         load_FEN(with_side_to_move(fen, 'b'), &game);
}

bool trace_fen(const std::string& fen, tuner_trace::row_trace_t* trace)
{
  if (!load_FEN(fen, &game)) { return false; }
  std::string error;
  return tuner_trace::trace_board(&game.board, trace, &error);
}

bool eligible(const std::string& fen, const std::string& mirror, const double* params)
{
  tuner_trace::row_trace_t trace;
  tuner_trace::row_trace_t mirrored;
  if (!trace_fen(fen, &trace) || !trace_fen(mirror, &mirrored)) { return false; }

  return trace.phase >= 1 && trace.phase <= GAME_PHASE_MAX - 1 &&
         std::fabs(stage_two(trace, params)) < LAZY_EVAL_MARGIN - 1.0 &&
         std::fabs(stage_two(mirrored, params)) < LAZY_EVAL_MARGIN - 1.0 &&
         std::abs(trace.engine_white) <= SCORE_LIMIT &&
         std::abs(mirrored.engine_white) <= SCORE_LIMIT &&
         loads_either_side(fen) && loads_either_side(mirror);
}

// The readings after the pick: TARGET before and after, then the case over every
// parameter on the list with the pair, then the planted case's two columns.
void print_readings(const std::vector<std::string>& base,
                    const std::vector<std::string>& rows,
                    const std::string& path)
{
  const tuner_trace::model_t& model = tuner_trace::engine_model();

  printf("the case's relative error at parameter %zu, h 0.01 over its scale (B1), "
         "no part of the rule:\n",
         TARGET);
  for (const std::vector<std::string>* fens : {&base, &rows}) {
    list_t l;
    REQUIRE(read_list(*fens, path, &l));
    double numeric = 0.0;
    const double r = relative_error(model, l.data, &l.params, l.index, l.target,
                                    l.analytic[TARGET], TARGET, &numeric);
    printf("  %s: %.5e, analytic %+.6e, numeric %+.6e, difference %.3e\n",
           (fens == &base) ? "base" : "with the pair", r, l.analytic[TARGET],
           numeric, std::fabs(numeric - l.analytic[TARGET]));
  }

  list_t l;
  REQUIRE(read_list(rows, path, &l));
  double worst = 0.0;
  double next = 0.0;
  size_t worst_p = 0;
  size_t next_p = 0;
  size_t large = 0;
  double large_scale = 0.0;
  size_t small = 0;
  double small_gradient = INFINITY;
  for (size_t p = 0; p < PARAM_COUNT; ++p) {
    const double r = relative_error(model, l.data, &l.params, l.index, l.target,
                                    l.analytic[p], p);
    if (r > worst) {
      next = worst;
      next_p = worst_p;
      worst = r;
      worst_p = p;
    } else if (r > next) {
      next = r;
      next_p = p;
    }
    const double scale = step_scale(model, l.data, &l.params, p);
    if (scale > large_scale) {
      large_scale = scale;
      large = p;
    }
    const double g = std::fabs(l.analytic[p]);
    if (g > 1e-12 && g < small_gradient) {
      small_gradient = g;
      small = p;
    }
  }
  printf("the case over the %zu rows with the pair, every parameter: worst %.5e at "
         "%zu, next %.5e at %zu (bound 1e-6)\n",
         l.data.size(), worst, worst_p, next, next_p);
  for (const size_t p : {large, small}) {
    const double r = relative_error(model, l.data, &l.params, l.index, l.target,
                                    l.analytic[p], p);
    printf("the planted case's %s column: parameter %zu, scale %g, |g| %.5e, clean "
           "%.5e (bound 1e-6)\n",
           (p == large) ? "largest-scale" : "smallest-gradient", p,
           step_scale(model, l.data, &l.params, p), std::fabs(l.analytic[p]), r);
  }
}

}  // namespace


TEST_CASE("S126: pick the fixture rows DEC-316 would owe ks_defenders_eg[0]")
{
  initialize_game_const_data(&game);

  const std::string path =
      (std::filesystem::temp_directory_path() / "chesso_S126_gradient_rows.tsv")
          .string();
  const std::vector<std::string>& landed = test_eval_positions::positions;
  REQUIRE(landed.size() >= BASE_ROWS);
  const std::vector<std::string> base(landed.begin(), landed.begin() + BASE_ROWS);

  // The base, asserted against the pair's marker comment where it stands.
  {
    const char* header_path = std::getenv("S126_POSITIONS_HPP");
    std::ifstream header(header_path
                             ? header_path
                             : CHESSO_SOURCE_DIR "/tests/test_eval_positions.hpp");
    REQUIRE_MESSAGE(header.good(), "tests/test_eval_positions.hpp");
    std::string line;
    size_t fens = 0;
    size_t before_marker = 0;
    bool marker = false;
    while (std::getline(header, line)) {
      if (line.find(BLOCK_MARKER) != std::string::npos) {
        REQUIRE_MESSAGE(!marker, "the pair's marker twice");
        marker = true;
        before_marker = fens;
      }
      const size_t open_quote = line.find_first_not_of(' ');
      if (open_quote != std::string::npos && line[open_quote] == '"' &&
          line.size() >= 2 && line.compare(line.size() - 2, 2, "\",") == 0) {
        fens++;
      }
    }
    printf("tests/test_eval_positions.hpp: %zu rows, marker %s", fens,
           marker ? "found" : "absent");
    if (marker) { printf(", %zu rows before it", before_marker); }
    printf("\n");
    REQUIRE(fens == landed.size());
    if (marker) { REQUIRE(before_marker == BASE_ROWS); }
  }

  std::vector<double> params(PARAM_COUNT, 0.0);
  tuner_layout::starting_params(params.data());

  std::vector<double> g;
  REQUIRE(gradient_of(base, path, &g));

  const double wanted = MULTIPLE * std::fabs(g[TARGET]);
  printf("base, %zu rows: parameter %zu analytic %+.6e, the rule wants at least "
         "%.6e\n",
         base.size(), TARGET, g[TARGET], wanted);

  size_t tried = 0;
  for (const std::string& fen : all_test_fens()) {
    const std::string mirror = canonical_castling(mirror_fen(fen));
    bool known = false;
    for (const std::string& row : base) {
      if (row == fen || row == mirror) { known = true; }
    }
    if (known || !eligible(fen, mirror, params.data())) { continue; }

    std::vector<std::string> rows = base;
    rows.push_back(fen);
    rows.push_back(mirror);

    const bool read = gradient_of(rows, path, &g);
    REQUIRE_MESSAGE(read, "an eligible pair failed to load or to trace: " << fen);
    ++tried;

    const bool picked = std::fabs(g[TARGET]) >= wanted;
    printf("candidate %zu  |g| %.3e  %s  %s\n", tried, std::fabs(g[TARGET]),
           picked ? "PICK" : "-", fen.c_str());
    if (picked) {
      printf("%zu eligible pairs tried\n", tried);
      printf("pick, for tests/test_eval_positions.hpp:\n    \"%s\",\n    \"%s\",\n",
             fen.c_str(), mirror.c_str());

      print_readings(base, rows, path);
      if (landed.size() > BASE_ROWS) {
        const bool same = landed.size() >= BASE_ROWS + 2 &&
                          landed[BASE_ROWS] == fen && landed[BASE_ROWS + 1] == mirror;
        printf("reproduces the landed pair: %s\n", same ? "yes" : "NO");
        CHECK(same);
      }
      std::filesystem::remove(path);
      return;
    }
  }

  std::filesystem::remove(path);
  FAIL("no eligible pair of all_test_fens() puts the gradient at its multiple");
}
