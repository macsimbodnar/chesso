// S126's phase 3: two parameter vectors read row by row on one data set, and
// every column's support, curvature and gradient there. A reading tool, never
// a fit: no step is taken, no vector is written.
//
//   S126_phase3_rows --data FILE --a VECTOR --b VECTOR --k K --margin M
//                    [--threads N] [--rows OUT] [--columns OUT] [--pairs FILE]
//
// --rows writes one line a row, `game ply phase result score_a score_b`, the
// game a run of one id at a rising ply (tools/margin_census's rule, so a game
// here is a game of its --games file), each score the engine's exact integer
// score, White relative, at that vector's integers with the stage-two clamp at
// M (tuner_trace::exact_score, LazyEvalMargin set to M first: the score
// tools/margin_census squares). Python reads it for every slice phase 3 takes.
//
// --columns writes one line a column of the layout (tools/tuner_layout.hpp's
// order, a --vector file's), `index rows games abs_sum curvature grad_a
// grad_b`:
//   rows, games  the rows whose design column is non-zero at A, and the games
//                they come from: tools/audit_design.hpp's design, 24 times
//                d(score)/d(parameter) at A, S122's curve linearised there each
//                side at its own x (the local form), as tools/feature_audit and
//                adocs/data/S126_ks_r2.cpp read it; a row the clamp binds counts
//                its clamped columns too, as feature_audit's support does;
//   abs_sum      the sum over rows of |d(score)/d(parameter)|, the column's
//                weight in the data;
//   curvature    the Gauss-Newton diagonal of the mean squared error at A,
//                mean over rows of (sigma'(s) d(score)/d(parameter))^2, sigma'
//                the derivative of tuner_target::sigmoid at K, so that a
//                column's error is about sqrt(residual variance / (rows *
//                curvature)) in centipawns where it is alone;
//   grad_a/_b    the tuner's own full-batch gradient of the mean squared error
//                against the game result at K (tuner_trace::gradient, the clamp
//                differentiated as the fit differentiates it), at A and at B;
//   partner, cross  with --pairs FILE (lines `i j`, two columns of the
//                layout), the column paired with this one and the Gauss-Newton
//                off-diagonal between them, mean over rows of sigma'^2 times
//                both derivatives: cross / sqrt(curvature_i curvature_j) is
//                the pair's cosine in the loss's own metric, 1 for a pair the
//                data cannot tell apart (DEC-371 (5)'s "near-collinear").
//
// Built from the repository root against the tune build's trace library, which
// lets the margin be set (DEC-344 (4)):
//
//   g++ -O2 -DNDEBUG -std=gnu++20 -march=native -DCHESSO_TRACE -DCHESSO_TUNE
//       -I src -I tools -I BUILD_TUNE/generated adocs/data/S126_phase3_rows.cpp
//       BUILD_TUNE/src/libchesso_engine_trace.a -lpthread -o OUT/S126_phase3_rows
#include <algorithm>
#include <cinttypes>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <sstream>
#include <string>
#include <thread>
#include <vector>
#include "audit_design.hpp"
#include "evaluation.hpp"
#include "search_params.hpp"
#include "tuner_layout.hpp"
#include "tuner_target.hpp"
#include "tuner_trace.hpp"

namespace
{

using tuner_layout::PARAM_COUNT;

bool read_vector(const std::string& path, std::vector<int64_t>* out)
{
  std::ifstream in(path);
  if (!in) { return false; }
  out->clear();
  std::string line;
  while (std::getline(in, line)) {
    if (line.empty() || line[0] == '#') { continue; }
    char* end = nullptr;
    const long long v = strtoll(line.c_str(), &end, 10);
    if (end == line.c_str() || *end != '\0') { return false; }
    out->push_back(v);
  }
  return out->size() == PARAM_COUNT;
}

// Each row's game index, a run of one id at a rising ply, in load()'s order:
// blank lines skipped as load() skips them.
bool games_of(const std::string& path, size_t rows, std::vector<uint32_t>* game)
{
  std::ifstream in(path);
  if (!in) { return false; }
  game->clear();
  game->reserve(rows);
  std::string line;
  long long last_id = -1;
  long long last_ply = -1;
  uint32_t index = 0;
  bool first = true;
  while (std::getline(in, line)) {
    if (line.find_first_not_of(" \t\r") == std::string::npos) { continue; }
    std::istringstream fields(line);
    std::string field;
    long long id = -1;
    long long ply = -1;
    for (int column = 0; std::getline(fields, field, '\t'); ++column) {
      if (column == 4) { id = strtoll(field.c_str(), nullptr, 10); }
      if (column == 5) { ply = strtoll(field.c_str(), nullptr, 10); }
    }
    if (!first && (id != last_id || ply <= last_ply)) { ++index; }
    first = false;
    last_id = id;
    last_ply = ply;
    game->push_back(index);
  }
  return game->size() == rows;
}

}  // namespace


int main(int argc, char** argv)
{
  std::string data_path, a_path, b_path, rows_path, columns_path, pairs_path;
  double k = 0.0;
  int margin = -1;
  unsigned threads = 12;
  for (int i = 1; i + 1 < argc; i += 2) {
    const std::string arg = argv[i];
    const std::string value = argv[i + 1];
    if (arg == "--data") { data_path = value; }
    else if (arg == "--a") { a_path = value; }
    else if (arg == "--b") { b_path = value; }
    else if (arg == "--k") { k = atof(value.c_str()); }
    else if (arg == "--margin") { margin = atoi(value.c_str()); }
    else if (arg == "--threads") { threads = static_cast<unsigned>(atoi(value.c_str())); }
    else if (arg == "--rows") { rows_path = value; }
    else if (arg == "--columns") { columns_path = value; }
    else if (arg == "--pairs") { pairs_path = value; }
    else {
      fprintf(stderr, "unknown option %s\n", arg.c_str());
      return 1;
    }
  }
  if (data_path.empty() || a_path.empty() || b_path.empty() || !(k > 0.0) || margin < 0 ||
      threads == 0) {
    fprintf(stderr, "usage: S126_phase3_rows --data FILE --a VECTOR --b VECTOR --k K --margin M "
                    "[--threads N] [--rows OUT] [--columns OUT]\n");
    return 1;
  }
  if (!search_param_set("LazyEvalMargin", margin)) {
    fprintf(stderr, "margin %d refused\n", margin);
    return 1;
  }

  std::vector<int64_t> wa, wb;
  if (!read_vector(a_path, &wa) || !read_vector(b_path, &wb)) {
    fprintf(stderr, "cannot read the vectors\n");
    return 1;
  }

  tuner_trace::dataset_t data;
  tuner_trace::load_report_t report;
  std::string error;
  if (!tuner_trace::load(data_path, &data, &report, &error, threads)) {
    fprintf(stderr, "could not load %s: %s\n", data_path.c_str(), error.c_str());
    return 1;
  }
  if (report.mismatches != 0) {
    fprintf(stderr, "the trace disagrees with evaluate() on %" PRIu64 " rows\n", report.mismatches);
    return 1;
  }
  std::vector<uint32_t> game;
  if (!games_of(data_path, data.size(), &game)) {
    fprintf(stderr, "the games of %s do not line up with its rows\n", data_path.c_str());
    return 1;
  }
  const size_t n = data.size();
  fprintf(stderr, "phase3 rows: %s, %zu rows, %u games, margin %d, K %.4f, clamp binds at load on %" PRIu64 "\n",
          data_path.c_str(), n, n ? game.back() + 1 : 0, static_cast<int>(LAZY_EVAL_MARGIN), k,
          report.clamped);

  if (!rows_path.empty()) {
    std::vector<int64_t> sa(n), sb(n);
    std::vector<std::thread> workers;
    for (unsigned t = 0; t < threads; ++t) {
      workers.emplace_back([&, t]() {
        for (size_t r = t; r < n; r += threads) {
          sa[r] = tuner_trace::exact_score(data, r, wa.data());
          sb[r] = tuner_trace::exact_score(data, r, wb.data());
        }
      });
    }
    for (std::thread& w : workers) { w.join(); }
    FILE* out = fopen(rows_path.c_str(), "w");
    if (out == nullptr) { return 1; }
    for (size_t r = 0; r < n; ++r) {
      fprintf(out, "%u %u %u %.1f %" PRId64 " %" PRId64 "\n", game[r], data.ply[r],
              static_cast<unsigned>(data.phase[r]), static_cast<double>(data.result[r]), sa[r], sb[r]);
    }
    fclose(out);
  }

  if (!columns_path.empty()) {
    std::vector<int> partner(PARAM_COUNT, -1);
    if (!pairs_path.empty()) {
      std::ifstream in(pairs_path);
      long i = -1, j = -1;
      while (in >> i >> j) {
        if (i < 0 || j < 0 || i >= static_cast<long>(PARAM_COUNT) || j >= static_cast<long>(PARAM_COUNT)) {
          fprintf(stderr, "a pair outside the layout\n");
          return 1;
        }
        partner[static_cast<size_t>(i)] = static_cast<int>(j);
        partner[static_cast<size_t>(j)] = static_cast<int>(i);
      }
    }
    std::vector<double> pa(wa.begin(), wa.end()), pb(wb.begin(), wb.end());
    audit_design::group_slopes_t slopes = audit_design::group_slopes(data, pa.data());
    if (!slopes.shared) {
      if (!audit_design::local_form_exact(data, pa.data())) {
        fprintf(stderr, "the curve has no local form at A\n");
        return 1;
      }
      slopes.local = true;
    }
    struct tally_t
    {
      std::vector<uint64_t> rows;
      std::vector<uint32_t> last_game;
      std::vector<uint64_t> games;
      std::vector<double> abs_sum;
      std::vector<double> curvature;
      std::vector<double> cross;
    };
    std::vector<tally_t> part(threads);
    std::vector<std::thread> workers;
    const tuner_trace::model_t& model = tuner_trace::engine_model();
    // Rows in contiguous blocks a thread, each block's edges moved to a game's
    // first row, so a thread meets every game whole and counts it once.
    std::vector<size_t> edge(threads + 1, n);
    edge[0] = 0;
    for (unsigned t = 1; t < threads; ++t) {
      size_t e = std::max(edge[t - 1], std::min(n, t * ((n + threads - 1) / threads)));
      while (e > 0 && e < n && game[e] == game[e - 1]) { ++e; }
      edge[t] = e;
    }
    for (unsigned t = 0; t < threads; ++t) {
      workers.emplace_back([&, t]() {
        tally_t& my = part[t];
        my.rows.assign(PARAM_COUNT, 0);
        my.last_game.assign(PARAM_COUNT, UINT32_MAX);
        my.games.assign(PARAM_COUNT, 0);
        my.abs_sum.assign(PARAM_COUNT, 0.0);
        my.curvature.assign(PARAM_COUNT, 0.0);
        my.cross.assign(PARAM_COUNT, 0.0);
        audit_design::design_builder_t builder;
        audit_design::design_row_t x;
        for (size_t r = edge[t]; r < edge[t + 1]; ++r) {
          builder.build(data, r, &x, slopes, pa.data());
          const double s = tuner_trace::score(model, data, r, pa.data());
          const double sig = tuner_target::sigmoid(s, k);
          const double slope = k * tuner_target::LN10_OVER_400 * sig * (1.0 - sig);
          for (size_t e = 0; e < x.index.size(); ++e) {
            const size_t c = x.index[e];
            const double d = static_cast<double>(x.value[e]) / 24.0;
            my.rows[c]++;
            if (my.last_game[c] != game[r]) {
              my.games[c]++;
              my.last_game[c] = game[r];
            }
            my.abs_sum[c] += std::fabs(d);
            my.curvature[c] += (slope * d) * (slope * d);
            const int p = partner[c];
            if (p >= 0) {
              const auto at = std::lower_bound(x.index.begin(), x.index.end(), static_cast<uint32_t>(p));
              if (at != x.index.end() && *at == static_cast<uint32_t>(p)) {
                const double dp = static_cast<double>(x.value[static_cast<size_t>(at - x.index.begin())]) / 24.0;
                my.cross[c] += slope * slope * d * dp;
              }
            }
          }
        }
      });
    }
    for (std::thread& w : workers) { w.join(); }
    std::vector<uint64_t> rows(PARAM_COUNT, 0), games(PARAM_COUNT, 0);
    std::vector<double> abs_sum(PARAM_COUNT, 0.0), curvature(PARAM_COUNT, 0.0), cross(PARAM_COUNT, 0.0);
    for (unsigned t = 0; t < threads; ++t) {
      for (size_t c = 0; c < PARAM_COUNT; ++c) {
        rows[c] += part[t].rows[c];
        games[c] += part[t].games[c];
        abs_sum[c] += part[t].abs_sum[c];
        curvature[c] += part[t].curvature[c];
        cross[c] += part[t].cross[c];
      }
    }
    std::vector<uint32_t> index(n);
    for (size_t r = 0; r < n; ++r) { index[r] = static_cast<uint32_t>(r); }
    std::vector<double> target(data.result.begin(), data.result.end());
    std::vector<double> ga(PARAM_COUNT, 0.0), gb(PARAM_COUNT, 0.0);
    tuner_trace::gradient(model, data, pa.data(), k, index, 0, n, threads, target, &ga);
    tuner_trace::gradient(model, data, pb.data(), k, index, 0, n, threads, target, &gb);

    FILE* out = fopen(columns_path.c_str(), "w");
    if (out == nullptr) { return 1; }
    fprintf(out, "# S126 phase 3 columns: %s, %zu rows, K %.4f, margin %d; a %s; b %s\n",
            data_path.c_str(), n, k, margin, a_path.c_str(), b_path.c_str());
    fprintf(out, "# index rows games abs_sum curvature grad_a grad_b partner cross\n");
    for (size_t c = 0; c < PARAM_COUNT; ++c) {
      fprintf(out, "%zu %" PRIu64 " %" PRIu64 " %.6e %.6e %.6e %.6e %d %.6e\n", c, rows[c], games[c],
              abs_sum[c], curvature[c] / static_cast<double>(n), ga[c], gb[c], partner[c],
              cross[c] / static_cast<double>(n));
    }
    fclose(out);
  }
  fprintf(stderr, "phase3 rows: done\n");
  return 0;
}
