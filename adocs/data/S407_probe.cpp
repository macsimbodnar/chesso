// S407 (2026-12-06): what test_tuner_gradient's finite-difference cases read,
// column by column, in the build this is compiled into. The test file is
// included, not copied, so each case's own fixture, labels, K, h, step_scale()
// and check_differences() are what run; the cases below rebuild a case's
// setting in its own words and print what the case keeps to itself. Nothing
// here is a timing but 'S407 timing', which says so.
//
// S407_CASE picks the case (default factor):
//   factor    "the endgame factor's gradient is the derivative, chain rule in":
//             endgame_rows(true), force_endgame_family(), the cycled labels,
//             h 0.01, the parameters the factor's product reaches
//   gradient  "gradient() is the derivative of the error it descends": the
//             fixture, the shipped constants, its labels, h 0.01, every column
//   clamp     "the clamp's derivative is exact where it binds": the same with
//             every king safety weight pushed by S407_CLAMP_PUSH (default 50,
//             the case's CLAMP_PUSH at 49af12c; 60 on S126's a3 tree), h 0.005
//   group     "a nonlinear group's gradient is the derivative of the error"
//             (added in S407 v2): danger_model(), danger_positions(), the
//             group's ten weights at 6 + i and 3 + i, the cycled labels, h
//             0.01, the group's ten columns only
//
// Built from a checkout's root against the trace library of a configured build
// directory <B>, with that build's own compile flags; adocs/data/S407_flags.sh
// (v1) and adocs/data/S407_v2.sh (v2) do this for every configuration S407
// read, by hand:
//
//   g++ $FLAGS -std=gnu++20 -DCHESSO_TRACE -DCHESSO_SOURCE_DIR=\"$PWD\"
//       -I tests -I src -I tools
//       -isystem tests/doctest/doctest -isystem tests/third_party/nlohmann
//       adocs/data/S407_probe.cpp <B>/src/libchesso_engine_trace.a
//       -o <scratch>/S407_probe
//
// The test file's own TEST_CASEs are compiled in as well; run only these, from
// the checkout's root:
//
//   <scratch>/S407_probe -tc='S407 distribution'
//       one DIST line per column the case reads: its index, a name, B1's scale
//       and step, the analytic gradient, the central difference, the two mean
//       errors it differences and the relative error the case reads, exact in
//       C99 hex beside a decimal form; then the same difference with the two
//       means summed in long double (side_sums()) and its relative error. The
//       case's own check_differences() is called for each column and the
//       reconstruction must equal it bit for bit, or this case fails.
//       Since v2 each column also prints a DIST2 line: the relative error the
//       case would read under each other way of forming the two sides' sums
//       (side_sums() says which), each one's distance from the long-double
//       difference, the column's resolution and the central difference. Each
//       side's plain double sum over n must equal error_range()'s mean bit for
//       bit, or this case fails.
//       Since v3 each column also prints a DIST4 line, every central
//       difference in C99 hex for adocs/data/S407_v3_tables.py: the analytic
//       gradient, the case's, long double's, __float128's, D(i), D(ii),
//       D(iii), the row-by-row difference three ways (difference() says
//       which), then the column's resolution.
//   S407_PARAM=484 <scratch>/S407_probe -tc='S407 column'
//       for one column: the case's error against h, at B1's step and at the
//       plain step (since v3 a SWEEP4 line beside each B1 step: the
//       __float128, D(iii) and row-by-row differences at that h, in hex),
//       and one ROW line per row: phase, label, the row's score at
//       the case's weights and at each side of the step, the score's slope in
//       the column (central differences at 2^-6 and at 2^-7),
//       each side's residual and the gradient's outer factor, all in hex for
//       adocs/data/S407_column.py.
//   <scratch>/S407_probe -tc='S407 clamp heard rows'
//       the clamp case's curve loop: per row the largest |gradient| of a curve
//       input on the unbound row, so a row "heard" through a rounding residue
//       alone is seen.
//   <scratch>/S407_probe -tc='S407 analytic'
//       (v2) one ANA line per column of the case's model: the analytic gradient
//       at the case's weights, in hex.
//   S407_EVALS=<n> <scratch>/S407_probe -tc='S407 timing'
//       (v2) error_range() over the case's rows n times (default 2000), threads
//       1, at the case's weights: one TIME line, wall seconds by steady_clock.
//       The one timing here; what it is compared with is the caller's.
#include "test_tuner_gradient.cpp"

#include <chrono>
#include <cinttypes>
#include <cstdlib>
#include <cstring>

namespace
{

// A readable name: material and psqt as feature_audit's column_name() says
// them, every other column as its tuner group and the offset in that group.
std::string s407_name(size_t p)
{
  static const char* const types[6] = {"pawn", "knight", "bishop",
                                       "rook", "queen",  "king"};
  if (p >= PARAM_COUNT) {
    return "danger[" + std::to_string(p - PARAM_COUNT) + "]";
  }
  if (p < MATERIAL_COUNT) { return std::string("material[") + types[p] + "]"; }
  if (p < MOB_MG_BASE) {
    const bool mg = p < EG_BASE;
    const size_t s = p - (mg ? tuner_layout::MG_BASE : EG_BASE);
    const size_t sq = s % 64;
    std::string name = mg ? "psqt_mg[" : "psqt_eg[";
    name += types[s / 64];
    name += "][";
    name += static_cast<char>('a' + sq % 8);
    name += static_cast<char>('8' - sq / 8);
    return name + "]";
  }
  std::string list = tuner_groups::GROUP_LIST;
  std::stringstream in(list);
  std::string group;
  while (std::getline(in, group, ',')) {
    while (!group.empty() && group.front() == ' ') {
      group.erase(group.begin());
    }
    if (group == "all" || group == "material" || group == "psqt") { continue; }
    std::vector<uint8_t> mask;
    if (!tuner_groups::free_mask(group, &mask) || !mask[p]) { continue; }
    size_t first = p;
    while (first > 0 && mask[first - 1]) {
      first--;
    }
    return group + "[" + std::to_string(p - first) + "]";
  }
  return "?";
}


// One case's setting, as its body builds it.
struct setting_t
{
  std::string which;
  tuner_trace::model_t model;
  dataset_t data;
  std::vector<uint32_t> index;
  std::vector<double> params;
  std::vector<double> target;
  std::vector<double> analytic;
  std::vector<uint8_t> reached;
  double h = 0.01;
};

setting_t make_setting()
{
  setting_t s;
  const char* env = std::getenv("S407_CASE");
  s.which = env ? env : "factor";
  s.model = tuner_trace::engine_model();
  s.params.assign(PARAM_COUNT, 0.0);
  tuner_layout::starting_params(s.params.data());

  if (s.which == "factor") {
    s.data = endgame_rows(true);
    force_endgame_family(&s.params);
    s.target.resize(s.data.size());
    for (size_t i = 0; i < s.data.size(); ++i) {
      s.target[i] = (i % 3 == 0) ? 1.0 : ((i % 3 == 1) ? 0.5 : 0.0);
    }
    s.reached.assign(PARAM_COUNT, 0);
    for (size_t p = 0; p < MATERIAL_COUNT; ++p) {
      s.reached[p] = 1;
    }
    for (const tuner_trace::feature_t& f :
         tuner_trace::feature_table().features) {
      if (f.site == tuner_trace::SITE_POSITIONAL) { s.reached[f.eg] = 1; }
    }
    for (size_t p = MOP_MG_BASE; p < tuner_layout::ENDGAME_SCALE_END; ++p) {
      s.reached[p] = 1;
    }
  } else if (s.which == "group") {
    // The case's own body: its model, its rows, its weights, its labels.
    s.model = danger_model();
    s.data = danger_positions();
    s.params.assign(s.model.param_count, 0.0);
    tuner_layout::starting_params(s.params.data());
    for (size_t i = 0; i < DANGER_INPUTS; ++i) {
      s.params[PARAM_COUNT + i] = 6.0 + i;
      s.params[PARAM_COUNT + DANGER_INPUTS + i] = 3.0 + i;
    }
    s.target.resize(s.data.size());
    for (size_t i = 0; i < s.data.size(); ++i) {
      s.target[i] = (i % 3 == 0) ? 1.0 : ((i % 3 == 1) ? 0.5 : 0.0);
    }
    s.reached.assign(s.model.param_count, 0);
    for (size_t p = PARAM_COUNT; p < s.model.param_count; ++p) {
      s.reached[p] = 1;
    }
  } else {
    REQUIRE((s.which == "gradient" || s.which == "clamp"));
    const std::string path = fixture_path();
    REQUIRE(write_fixture(path));
    REQUIRE(load_fixture(path, &s.data));
    std::filesystem::remove(path);
    s.target = results_of(s.data);
    s.reached.assign(PARAM_COUNT, 1);
    if (s.which == "clamp") {
      const char* push_env = std::getenv("S407_CLAMP_PUSH");
      const double push = push_env ? std::strtod(push_env, nullptr) : 50.0;
      for (size_t t = 0; t < KING_SAFETY_COUNT; ++t) {
        s.params[KS_MG_BASE + t] += push;
        s.params[KS_EG_BASE + t] += push;
      }
      s.h = 0.005;
      printf("SETTING clamp push %g\n", push);
    }
  }

  s.index = every_row(s.data);
  tuner_trace::gradient(s.model, s.data, s.params.data(), 1.0, s.index, 0,
                        s.data.size(), 1, s.target, &s.analytic);
  return s;
}


// One side's sum of squared residuals, formed six ways over the same
// residuals, each computed as error_range() computes it, in the same row order:
//   plain  error_range()'s own statement, as this build compiles it; over n it
//          must be error_range()'s mean bit for bit
//   wide   long double (x87 here: a 64-bit significand), over n in long double;
//          v1's reference
//   quad   __float128 (a 113-bit significand), so every square is exact and
//          the sum's rounding is under 2^-100 of it
//   nm     Neumaier's compensated sum over squares rounded to double: a sum s
//          and a compensation c
//   ex     the same over exact squares: the square's rounding error, fma(d, d,
//          -p), added into c (TwoProduct)
struct side_t
{
  double plain = 0.0;
  long double wide = 0.0L;
  __float128 quad = 0;
  double nm_s = 0.0;
  double nm_c = 0.0;
  double ex_s = 0.0;
  double ex_c = 0.0;
  // v3: the residuals themselves, for the row-by-row difference.
  std::vector<double> diffs;
};

// d * d rounded to double before any add sees it: a volatile store cannot be
// folded into a multiply-add on any target.
double rounded_square(double d)
{
  volatile double p = d * d;
  return p;
}

// v3: the same for a product of two.
double rounded_product(double a, double b)
{
  volatile double p = a * b;
  return p;
}

void neumaier(double* s, double* c, double x)
{
  const double t = *s + x;
  if (std::fabs(*s) >= std::fabs(x)) {
    *c += (*s - t) + x;
  } else {
    *c += (x - t) + *s;
  }
  *s = t;
}

side_t side_sums(const setting_t& s, const double* params)
{
  // plain is summed in the loop that scores, as error_range() does: a loop
  // over stored residuals alone is one GCC -O3 vectorizes, the squares in a
  // vector multiply and the adds in order, so no square is fused there. The
  // other forms read the stored residuals, each in a loop of its own, so no
  // square plain's add uses is shared with another statement.
  side_t out;
  std::vector<double> diffs(s.index.size());
  for (size_t i = 0; i < s.index.size(); ++i) {
    const size_t row = s.index[i];
    const double diff =
        s.target[row] -
        tuner_target::sigmoid(tuner_trace::score(s.model, s.data, row, params),
                              1.0);
    diffs[i] = diff;
    out.plain += diff * diff;
  }
  for (const double diff : diffs) {
    out.wide += static_cast<long double>(diff) * static_cast<long double>(diff);
    out.quad += static_cast<__float128>(diff) * static_cast<__float128>(diff);
  }
  for (const double diff : diffs) {
    const double p = rounded_square(diff);
    neumaier(&out.nm_s, &out.nm_c, p);
    neumaier(&out.ex_s, &out.ex_c, p);
    out.ex_c += std::fma(diff, diff, -p);
  }
  out.diffs = std::move(diffs);
  return out;
}


double relative(double numeric, double analytic)
{
  const double scale = std::max(std::fabs(numeric), std::fabs(analytic));
  return (scale > 1e-12) ? std::fabs(numeric - analytic) / scale
                         : std::fabs(numeric - analytic);
}


struct column_t
{
  double scale, step, up, down, numeric, error;
  double numeric_wide, error_wide;
  // v2: the other forms' central differences, and the column's resolution.
  double numeric_quad, numeric_d1, numeric_d2, numeric_d3, resolution;
  // v3: the row-by-row difference, three ways.
  double numeric_rd, numeric_rd_r, numeric_rd_f;
  bool plain_equal;
};

// check_differences()'s body for one column at step h / scale, its pieces kept.
column_t difference(const setting_t& s,
                    std::vector<double>* params,
                    size_t p,
                    double h,
                    bool scaled)
{
  column_t c;
  c.scale = scaled ? step_scale(s.model, s.data, params, p) : 1.0;
  c.step = h / c.scale;
  const double saved = (*params)[p];
  (*params)[p] = saved + c.step;
  c.up = tuner_trace::error_range(s.model, s.data, params->data(), 1.0,
                                  s.index, 0, s.index.size(), 1, s.target);
  const side_t up = side_sums(s, params->data());
  (*params)[p] = saved - c.step;
  c.down = tuner_trace::error_range(s.model, s.data, params->data(), 1.0,
                                    s.index, 0, s.index.size(), 1, s.target);
  const side_t down = side_sums(s, params->data());
  (*params)[p] = saved;

  const double n = static_cast<double>(s.index.size());
  const long double n_wide = static_cast<long double>(s.index.size());
  const __float128 n_quad = static_cast<__float128>(s.index.size());
  const double two_step = 2.0 * c.step;

  c.numeric = (c.up - c.down) / two_step;
  c.error = relative(c.numeric, s.analytic[p]);
  c.plain_equal = (up.plain / n == c.up) && (down.plain / n == c.down);

  // v1's reference: each side's mean in long double, differenced unrounded.
  c.numeric_wide = static_cast<double>(
      (up.wide / n_wide - down.wide / n_wide) /
      (2.0L * static_cast<long double>(c.step)));
  c.error_wide = relative(c.numeric_wide, s.analytic[p]);
  c.numeric_quad = static_cast<double>(
      (up.quad / n_quad - down.quad / n_quad) /
      (static_cast<__float128>(2.0) * static_cast<__float128>(c.step)));

  // (i) each side's compensated sum rounded to one double mean;
  // (ii) the (sum, compensation) pairs differenced before the division;
  // (iii) the same over exact squares.
  const double up_d1 = (up.nm_s + up.nm_c) / n;
  const double down_d1 = (down.nm_s + down.nm_c) / n;
  c.numeric_d1 = (up_d1 - down_d1) / two_step;
  c.numeric_d2 =
      ((up.nm_s - down.nm_s) + (up.nm_c - down.nm_c)) / n / two_step;
  c.numeric_d3 =
      ((up.ex_s - down.ex_s) + (up.ex_c - down.ex_c)) / n / two_step;

  // v3, the row-by-row difference: the sum over rows of (u - d)(u + d), u and
  // d one row's residual on each side, which is the same difference of sums
  // with every term the size of the difference rather than of a side; no fma,
  // compensation or wider type. rd as written, so the build may fuse the
  // product into the add or not; rd_r with the product rounded first; rd_f
  // with it fused by std::fma. Each in a loop of its own.
  const std::vector<double>& u = up.diffs;
  const std::vector<double>& d = down.diffs;
  double rd = 0.0;
  for (size_t i = 0; i < u.size(); ++i) {
    rd += (u[i] - d[i]) * (u[i] + d[i]);
  }
  double rd_r = 0.0;
  for (size_t i = 0; i < u.size(); ++i) {
    rd_r += rounded_product(u[i] - d[i], u[i] + d[i]);
  }
  double rd_f = 0.0;
  for (size_t i = 0; i < u.size(); ++i) {
    rd_f = std::fma(u[i] - d[i], u[i] + d[i], rd_f);
  }
  c.numeric_rd = rd / n / two_step;
  c.numeric_rd_r = rd_r / n / two_step;
  c.numeric_rd_f = rd_f / n / two_step;

  // One ulp of the larger mean, in the metric's own units.
  const double larger = std::max(std::fabs(c.up), std::fabs(c.down));
  const double ulp = std::nextafter(larger, INFINITY) - larger;
  c.resolution = (s.analytic[p] != 0.0)
                     ? ulp / two_step / std::fabs(s.analytic[p])
                     : INFINITY;
  return c;
}

}  // namespace


TEST_CASE("S407 distribution")
{
  setting_t s = make_setting();

  printf("DIST-HEAD case %s rows %zu h %g\n", s.which.c_str(), s.data.size(),
         s.h);
  size_t checked = 0;
  double worst = 0.0;
  size_t worst_param = 0;
  for (size_t p = 0; p < s.model.param_count; ++p) {
    if (!s.reached[p]) { continue; }
    const difference_check_t one =
        check_differences(s.model, s.data, s.params, 1.0, s.index, s.target,
                          s.analytic, s.h, p, p + 1);
    const column_t c = difference(s, &s.params, p, s.h, true);
    CAPTURE(p);
    CHECK(c.error == one.worst);
    CHECK(c.plain_equal);
    printf("DIST\t%zu\t%s\t%.17g\t%a\t%a\t%a\t%a\t%a\t%.6g\t%.6g\t%.6g\t%a\t%.6g\n",
           p, s407_name(p).c_str(), c.scale, c.step, s.analytic[p], c.numeric,
           c.up, c.down, s.analytic[p], c.numeric, c.error, c.numeric_wide,
           c.error_wide);
    const double a = s.analytic[p];
    printf("DIST2\t%zu\t%s\t%.6g\t%.6g\t%.6g\t%.6g\t%.6g\t%.6g\t%.6g\t%.6g\t%."
           "6g\t%.6g\t%.6g\t%.17g\t%.17g\t%.17g\n",
           p, s407_name(p).c_str(), c.error, c.error_wide,
           relative(c.numeric_quad, a), relative(c.numeric_d1, a),
           relative(c.numeric_d2, a), relative(c.numeric_d3, a),
           relative(c.numeric_d1, c.numeric_wide),
           relative(c.numeric_d2, c.numeric_wide),
           relative(c.numeric_d3, c.numeric_wide),
           relative(c.numeric_quad, c.numeric_wide), c.resolution, a, c.numeric,
           c.numeric_quad);
    printf("DIST4\t%zu\t%a\t%a\t%a\t%a\t%a\t%a\t%a\t%a\t%a\t%a\t%.6g\n", p, a,
           c.numeric, c.numeric_wide, c.numeric_quad, c.numeric_d1,
           c.numeric_d2, c.numeric_d3, c.numeric_rd, c.numeric_rd_r,
           c.numeric_rd_f, c.resolution);
    if (one.worst > worst) {
      worst = one.worst;
      worst_param = p;
    }
    checked++;
  }
  printf("DIST-TAIL worst %.6g at %zu of %zu, over %zu rows\n", worst,
         worst_param, checked, s.data.size());
}


TEST_CASE("S407 column")
{
  const char* env = std::getenv("S407_PARAM");
  const size_t p = env ? static_cast<size_t>(std::strtoul(env, nullptr, 10))
                       : 484;
  setting_t s = make_setting();
  REQUIRE(p < s.model.param_count);
  REQUIRE(s.reached[p]);

  printf("COL\t%zu\t%s\trows %zu\tanalytic %a %.17g\tcase %s\n", p,
         s407_name(p).c_str(), s.data.size(), s.analytic[p], s.analytic[p],
         s.which.c_str());
  for (const double h : {0.2, 0.1, 0.05, 0.02, 0.01, 0.005, 0.002, 0.001}) {
    for (const bool scaled : {true, false}) {
      const column_t c = difference(s, &s.params, p, h, scaled);
      printf("SWEEP\th %g\t%s\tscale %.17g\tstep %a\tup %a\tdown %a\tnumeric "
             "%a %.17g\terror %.6g\n",
             h, scaled ? "b1" : "plain", c.scale, c.step, c.up, c.down,
             c.numeric, c.numeric, c.error);
      if (scaled) {
        printf("SWEEP4\th %g\tanalytic %a\tcase %a\tquad %a\td3 %a\trd %a\n",
               h, s.analytic[p], c.numeric, c.numeric_quad, c.numeric_d3,
               c.numeric_rd);
      }
    }
  }

  // Each row at the case's step: what error_range() adds for it on each side.
  const column_t c = difference(s, &s.params, p, s.h, true);
  const double saved = s.params[p];
  printf("COL-AT\tsaved %a\tup %a\tdown %a\tstep %a\n", saved, saved + c.step,
         saved - c.step, c.step);
  for (size_t row = 0; row < s.data.size(); ++row) {
    s.params[p] = saved;
    const double mid = tuner_trace::score(s.model, s.data, row, s.params.data());
    s.params[p] = saved + c.step;
    const double up = tuner_trace::score(s.model, s.data, row, s.params.data());
    s.params[p] = saved - c.step;
    const double down =
        tuner_trace::score(s.model, s.data, row, s.params.data());
    // The slope at 2^-6 and at 2^-7, both exact in binary and both too small
    // to carry the weight across a pick or a clamp on any row whose
    // coefficient is under 64; two that disagree name a row where it does.
    constexpr double wide_delta = 1.0 / 64.0;
    constexpr double narrow_delta = 1.0 / 128.0;
    s.params[p] = saved + wide_delta;
    const double wide_up =
        tuner_trace::score(s.model, s.data, row, s.params.data());
    s.params[p] = saved - wide_delta;
    const double wide_down =
        tuner_trace::score(s.model, s.data, row, s.params.data());
    s.params[p] = saved + narrow_delta;
    const double narrow_up =
        tuner_trace::score(s.model, s.data, row, s.params.data());
    s.params[p] = saved - narrow_delta;
    const double narrow_down =
        tuner_trace::score(s.model, s.data, row, s.params.data());
    s.params[p] = saved;

    const double sig = tuner_target::sigmoid(mid, 1.0);
    const double outer = -2.0 * (s.target[row] - sig) * sig * (1.0 - sig) *
                         1.0 * tuner_target::LN10_OVER_400;
    const double diff_up = s.target[row] - tuner_target::sigmoid(up, 1.0);
    const double diff_down = s.target[row] - tuner_target::sigmoid(down, 1.0);
    printf("ROW\t%zu\t%d\t%a\t%a\t%a\t%a\t%a\t%a\t%a\t%a\t%a\n", row,
           static_cast<int>(s.data.phase[row]), s.target[row], mid, up, down,
           (wide_up - wide_down) / (2.0 * wide_delta),
           (narrow_up - narrow_down) / (2.0 * narrow_delta), diff_up, diff_down,
           outer);
  }
  printf("COL-TAIL\tstep %a\tup %a\tdown %a\tnumeric %a\terror %.6g\n", c.step,
         c.up, c.down, c.numeric, c.error);
}


TEST_CASE("S407 clamp heard rows")
{
  const std::string path = fixture_path();
  REQUIRE(write_fixture(path));
  dataset_t data;
  REQUIRE(load_fixture(path, &data));
  const std::vector<double> target = results_of(data);

  std::vector<double> off_seed(PARAM_COUNT, 0.0);
  tuner_layout::starting_params(off_seed.data());
  for (int i = 0; i < KS_CURVE_INPUTS; ++i) {
    off_seed[KSC_MG_BASE + static_cast<size_t>(i)] = 20.0 + 3.0 * i;
    off_seed[KSC_EG_BASE + static_cast<size_t>(i)] = 15.0 + 2.0 * i;
  }
  std::vector<uint8_t> curve(PARAM_COUNT, 0);
  for (const auto& [mg, eg] : tuner_trace::engine_model().groups[0].inputs) {
    curve[mg] = 1;
    curve[eg] = 1;
  }

  for (size_t row = 0; row < data.size(); ++row) {
    if (std::fabs(stage_two(data, row, off_seed.data())) >=
        LAZY_EVAL_MARGIN - 1.0) {
      continue;
    }
    const std::vector<uint32_t> one_row = {static_cast<uint32_t>(row)};
    std::vector<double> g;
    tuner_trace::gradient(data, off_seed.data(), 1.0, one_row, 0, 1, 1, target,
                          &g);
    double loudest = 0.0;
    size_t loudest_param = 0;
    size_t nonzero = 0;
    for (size_t p = 0; p < PARAM_COUNT; ++p) {
      if (!curve[p] || g[p] == 0.0) { continue; }
      nonzero++;
      if (std::fabs(g[p]) > loudest) {
        loudest = std::fabs(g[p]);
        loudest_param = p;
      }
    }
    printf("HEARD\t%zu\t%zu\t%.6g\t%zu\n", row, nonzero, loudest,
           loudest_param);
  }
  std::filesystem::remove(path);
}


TEST_CASE("S407 analytic")
{
  const setting_t s = make_setting();
  printf("ANA-HEAD case %s rows %zu\n", s.which.c_str(), s.data.size());
  for (size_t p = 0; p < s.model.param_count; ++p) {
    printf("ANA\t%zu\t%a\n", p, s.analytic[p]);
  }
}


TEST_CASE("S407 timing")
{
  const setting_t s = make_setting();
  const char* env = std::getenv("S407_EVALS");
  const long evals = env ? std::strtol(env, nullptr, 10) : 2000;
  REQUIRE(evals > 0);

  double check = 0.0;
  const auto start = std::chrono::steady_clock::now();
  for (long i = 0; i < evals; ++i) {
    check += tuner_trace::error_range(s.model, s.data, s.params.data(), 1.0,
                                      s.index, 0, s.index.size(), 1, s.target);
  }
  const auto stop = std::chrono::steady_clock::now();
  const double seconds = std::chrono::duration<double>(stop - start).count();
  printf("TIME\tcase %s\trows %zu\tevals %ld\tseconds %.4f\tns_per_row %.2f\t"
         "check %a\n",
         s.which.c_str(), s.data.size(), evals, seconds,
         1e9 * seconds / (static_cast<double>(evals) * s.data.size()), check);
}
