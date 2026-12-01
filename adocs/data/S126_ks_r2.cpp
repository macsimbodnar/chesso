// S126, DEC-371 (14): the linear king-safety five against the curve, read
// before the fit under the rule written first. The five are king_safety's
// knight, bishop, rook and queen attacker counts and its zone attacks, each
// half; the curve's columns are S122's ks_curve inputs the refit frees --
// ks_curve.core (the constant, the four attacker counts, the zone attacks),
// .checks (four) and .weak (one), each half, 22 columns; .defenders is frozen
// (DEC-371 (2)) and left out. It reads the five alone (king_safety_feature_t
// up to KS_ZONE_ATTACKS): its pass says nothing of the group's shield and file
// columns, which nothing here regresses.
//
// What a column is: the design tools/feature_audit's identity report reads
// (tools/audit_design.hpp design_builder_t), 24 times d(score)/d(parameter) at
// HEAD's shipped weights, the curve linearised there each side at its own x
// (the local form, feature_audit's whenever the sides do not share one x).
// That is the Jacobian the fit starts from, so a five column the curve's
// columns nearly span is the ridge DEC-170 reopens on (DEC-371 (5), (14)).
// The curve's inputs themselves are no column of the design: a five column is
// a difference of two sides' counts, which the raw counts would span exactly,
// so the reading is taken against the columns the fit moves. Every row of the
// corpus is read, the clamp's bound rows among them (0.153 % at 275 on
// S122's corpus), as feature_audit's design reads them.
//
// Each R^2 is ordinary least squares of the five column on the 22 and an
// intercept, from the moments of every row summed in long double, the columns
// centred and scaled to unit variance, solved by Gauss-Jordan with partial
// pivoting and a 1e-12 ridge on the correlation matrix's diagonal; a column
// constant over the corpus is dropped and named. Beside each, the one curve
// column with the largest r^2 alone, which decides nothing. The rule: any R^2
// of 0.99 or more prints `rule      STOP` and exits 3, the fit then stopping
// for a ruling; otherwise `rule      pass`, exit 0. A trace that disagrees with
// evaluate() on any row, or a design the local form cannot read, exits 1.
//
// Built from the repository root against a Release build's trace library, in
// one line:
//
//   g++ -O2 -DNDEBUG -std=gnu++20 -march=native -DCHESSO_TRACE -I src -I tools
//       adocs/data/S126_ks_r2.cpp build/src/libchesso_engine_trace.a -lpthread
//       -o build/S126_ks_r2
//
//   build/S126_ks_r2 CORPUS [THREADS]
//
// adocs/data/S126_refit.sh ksr2 builds and runs it; its reading is
// adocs/data/S126_ks_r2.txt.
#include <cinttypes>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <string>
#include <vector>
#include "audit_design.hpp"
#include "evaluation.hpp"
#include "tuner_layout.hpp"
#include "tuner_trace.hpp"

namespace
{

using tuner_layout::KS_EG_BASE;
using tuner_layout::KS_MG_BASE;
using tuner_layout::KSC_EG_BASE;
using tuner_layout::KSC_MG_BASE;
using tuner_layout::PARAM_COUNT;

constexpr double R2_STOP = 0.99;
constexpr double RIDGE = 1e-12;

const char* const FIVE_NAMES[5] = {"knight attackers", "bishop attackers",
                                   "rook attackers", "queen attackers",
                                   "zone attacks"};
const char* const CURVE_NAMES[KSC_DEFENDERS] = {
    "constant",      "knight attackers", "bishop attackers", "rook attackers",
    "queen attackers", "zone attacks",   "knight checks",    "bishop checks",
    "rook checks",   "queen checks",     "weak"};

struct column_t
{
  std::string name;
  size_t param;
};

}  // namespace


int main(int argc, char** argv)
{
  if (argc < 2 || argc > 3) {
    fprintf(stderr, "usage: S126_ks_r2 CORPUS [THREADS]\n");
    return 1;
  }

  const std::string path = argv[1];
  const unsigned threads = (argc == 3) ? static_cast<unsigned>(atoi(argv[2])) : 4;
  static_assert(KSC_DEFENDERS == 11 && KS_ZONE_ATTACKS == 4,
                "the curve's or the five's order changed: name them here again");

  tuner_trace::dataset_t data;
  tuner_trace::load_report_t report;
  std::string error;
  if (!tuner_trace::load(path, &data, &report, &error, threads == 0 ? 1 : threads)) {
    fprintf(stderr, "could not load %s: %s\n", path.c_str(), error.c_str());
    return 1;
  }

  printf("S126 ks R^2, DEC-371 (14): the linear five on the curve's 22 free columns\n");
  printf("corpus    %s, %zu rows\n", path.c_str(), data.size());
  printf("trace     %" PRIu64 " rows, %" PRIu64 " differ from evaluate(), the clamp binds on %" PRIu64 "\n",
         report.rows, report.mismatches, report.clamped);
  if (report.mismatches != 0) {
    printf("refused: the trace is not evaluate() on every row\n");
    return 1;
  }

  std::vector<double> params(PARAM_COUNT, 0.0);
  tuner_layout::starting_params(params.data());

  audit_design::group_slopes_t slopes = audit_design::group_slopes(data, params.data());
  if (!slopes.shared) {
    if (!audit_design::local_form_exact(data, params.data()) ||
        !audit_design::local_form_refusal(tuner_trace::engine_model()).empty()) {
      printf("refused: the curve's columns have no local form at HEAD's weights\n");
      return 1;
    }
    slopes.local = true;
  }
  printf("design    feature_audit's, at HEAD's weights, the curve %s\n",
         slopes.local ? "linearised each side at its own x (the local form)"
                      : "at the x every side shares");

  std::vector<column_t> columns;  // the 22, then the 10
  for (const bool mg : {true, false}) {
    for (int i = 0; i < KSC_DEFENDERS; ++i) {
      columns.push_back({std::string("ks_curve_") + (mg ? "mg" : "eg") + "[" + CURVE_NAMES[i] + "]",
                         (mg ? KSC_MG_BASE : KSC_EG_BASE) + static_cast<size_t>(i)});
    }
  }
  const size_t curve_count = columns.size();
  for (const bool mg : {true, false}) {
    for (int i = 0; i <= KS_ZONE_ATTACKS; ++i) {
      columns.push_back({std::string("king_safety_") + (mg ? "mg" : "eg") + "[" + FIVE_NAMES[i] + "]",
                         (mg ? KS_MG_BASE : KS_EG_BASE) + static_cast<size_t>(i)});
    }
  }
  const size_t width = columns.size();

  std::vector<int> slot(PARAM_COUNT, -1);
  for (size_t c = 0; c < width; ++c) {
    slot[columns[c].param] = static_cast<int>(c);
  }

  std::vector<long double> sum(width, 0.0L);
  std::vector<long double> cross(width * width, 0.0L);
  std::vector<uint64_t> nonzero(width, 0);
  std::vector<double> v(width, 0.0);
  audit_design::design_builder_t builder;
  audit_design::design_row_t x;

  for (size_t row = 0; row < data.size(); ++row) {
    builder.build(data, row, &x, slopes, params.data());
    std::fill(v.begin(), v.end(), 0.0);
    for (size_t a = 0; a < x.index.size(); ++a) {
      const int s = slot[x.index[a]];
      if (s >= 0) { v[static_cast<size_t>(s)] = static_cast<double>(x.value[a]); }
    }
    for (size_t a = 0; a < width; ++a) {
      if (v[a] == 0.0) { continue; }
      nonzero[a]++;
      sum[a] += v[a];
      for (size_t b = 0; b < width; ++b) {
        if (v[b] != 0.0) { cross[a * width + b] += static_cast<long double>(v[a]) * v[b]; }
      }
    }
  }

  const long double n = static_cast<long double>(data.size());
  std::vector<long double> mean(width);
  std::vector<long double> sd(width);
  for (size_t a = 0; a < width; ++a) {
    mean[a] = sum[a] / n;
    const long double var = cross[a * width + a] / n - mean[a] * mean[a];
    sd[a] = var > 0.0L ? std::sqrt(var) : 0.0L;
  }

  // The curve's columns that vary, as a correlation matrix.
  std::vector<size_t> kept;
  for (size_t a = 0; a < curve_count; ++a) {
    printf("column    %-36s non-zero on %" PRIu64 " rows%s\n", columns[a].name.c_str(),
           nonzero[a], sd[a] > 0.0L ? "" : ", constant: dropped");
    if (sd[a] > 0.0L) { kept.push_back(a); }
  }
  const size_t k = kept.size();
  const auto corr = [&](size_t a, size_t b) {
    const long double cov = cross[a * width + b] / n - mean[a] * mean[b];
    return static_cast<double>(cov / (sd[a] * sd[b]));
  };

  // Its inverse, once, Gauss-Jordan with partial pivoting.
  std::vector<double> m(k * k);
  std::vector<double> inv(k * k, 0.0);
  for (size_t i = 0; i < k; ++i) {
    for (size_t j = 0; j < k; ++j) {
      m[i * k + j] = corr(kept[i], kept[j]) + (i == j ? RIDGE : 0.0);
    }
    inv[i * k + i] = 1.0;
  }
  for (size_t col = 0; col < k; ++col) {
    size_t pivot = col;
    for (size_t r = col + 1; r < k; ++r) {
      if (std::fabs(m[r * k + col]) > std::fabs(m[pivot * k + col])) { pivot = r; }
    }
    if (std::fabs(m[pivot * k + col]) < 1e-300) {
      printf("refused: the curve's correlation matrix is singular\n");
      return 1;
    }
    for (size_t j = 0; j < k; ++j) {
      std::swap(m[pivot * k + j], m[col * k + j]);
      std::swap(inv[pivot * k + j], inv[col * k + j]);
    }
    const double p = m[col * k + col];
    for (size_t j = 0; j < k; ++j) {
      m[col * k + j] /= p;
      inv[col * k + j] /= p;
    }
    for (size_t r = 0; r < k; ++r) {
      const double f = m[r * k + col];
      if (r == col || f == 0.0) { continue; }
      for (size_t j = 0; j < k; ++j) {
        m[r * k + j] -= f * m[col * k + j];
        inv[r * k + j] -= f * inv[col * k + j];
      }
    }
  }

  double largest = -1.0;
  std::string largest_name;
  for (size_t t = curve_count; t < width; ++t) {
    if (sd[t] <= 0.0L) {
      printf("R^2       %-36s constant over the corpus: no reading\n", columns[t].name.c_str());
      continue;
    }
    std::vector<double> r(k);
    for (size_t i = 0; i < k; ++i) {
      r[i] = corr(t, kept[i]);
    }
    double r2 = 0.0;
    for (size_t i = 0; i < k; ++i) {
      for (size_t j = 0; j < k; ++j) {
        r2 += r[i] * inv[i * k + j] * r[j];
      }
    }
    // Beside it, the one curve column that explains the most alone, r^2: a reading
    // of where the dependence sits, deciding nothing.
    size_t single = 0;
    for (size_t i = 1; i < k; ++i) {
      if (r[i] * r[i] > r[single] * r[single]) { single = i; }
    }
    printf("R^2       %-36s %.6f  on %zu columns, non-zero on %" PRIu64
           " rows; alone, %s r^2 %.6f\n",
           columns[t].name.c_str(), r2, k, nonzero[t],
           columns[kept[single]].name.c_str(), r[single] * r[single]);
    if (r2 > largest) {
      largest = r2;
      largest_name = columns[t].name;
    }
  }

  printf("largest   %s %.6f\n", largest_name.c_str(), largest);
  if (largest >= R2_STOP) {
    printf("rule      STOP: an R^2 of %.2f or more, DEC-371 (14); the fit stops for a ruling\n", R2_STOP);
    return 3;
  }
  printf("rule      pass: every R^2 under %.2f, DEC-371 (14)\n", R2_STOP);
  return 0;
}
