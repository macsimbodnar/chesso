// S422 (2026-12-10): what test_tuner_gradient's five finite-difference cases
// read, column by column, under the row-by-row difference, D(iv), in the
// build this is compiled into. The test file is included, not copied, so each
// case's fixture, labels, K, h, step_scale(), central_difference(),
// check_differences() and mean_ulps() are what run. Each case's setting is
// rebuilt in its own words, as adocs/data/S407_probe.cpp's make_setting() does.
//
// S422_CASE picks the setting:
//   factor    "the endgame factor's gradient is the derivative, chain rule in"
//   gradient  "gradient() is the derivative of the error it descends"; the
//             planted-error case reads two of its columns at its setting
//   clamp     "the clamp's derivative is exact where it binds", every king
//             safety weight pushed by S422_CLAMP_PUSH (default 50), h 0.005
//   group     "a nonlinear group's gradient is the derivative of the error"
//
// Built with the test's own compile command (adocs/data/S422.sh does it per
// configuration) and run from the checkout's root:
//
//   <probe> -tc='S422 distribution'
//       per column the case reads: a DIST line (index, name, B1's scale) and a
//       DIST4 line in adocs/data/S407_v3_tables.py's field order, every
//       central difference in C99 hex: the analytic gradient; "case", the
//       difference the cases took before S422 (error_range() on each side,
//       the two means differenced); long double's; __float128's; D(i), D(ii),
//       D(iii) as S407_probe.cpp forms them; "rd", the case's own
//       central_difference(); the row-by-row difference with its product
//       rounded first and fused by std::fma; the column's resolution. Then
//       FORM, the case's reading against D(iii)'s and __float128's.
//       The case's check_differences() is called for each column, and
//       relative(rd, analytic) must equal its reading bit for bit, or this
//       case fails: rd is then the case's number, not a reconstruction.
//       The probe may use fma, volatile and wider types; the test does not.
//   <probe> -tc='S422 mean'
//       MEAN: the case's mean_ulps() at the setting's weights, and the plain
//       double mean's and error_range()'s distance from the __float128 mean,
//       in ulps of error_range()'s.
#include "test_tuner_gradient.cpp"

#include <cstdlib>
#include <cstring>

namespace
{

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

std::vector<double> cycled(size_t n)
{
  std::vector<double> target(n);
  for (size_t i = 0; i < n; ++i) {
    target[i] = (i % 3 == 0) ? 1.0 : ((i % 3 == 1) ? 0.5 : 0.0);
  }
  return target;
}

setting_t make_setting()
{
  setting_t s;
  const char* env = std::getenv("S422_CASE");
  s.which = env ? env : "factor";
  s.model = tuner_trace::engine_model();
  s.params.assign(PARAM_COUNT, 0.0);
  tuner_layout::starting_params(s.params.data());

  if (s.which == "factor") {
    s.data = endgame_rows(true);
    force_endgame_family(&s.params);
    s.target = cycled(s.data.size());
    s.reached.assign(PARAM_COUNT, 0);
    for (size_t p = 0; p < MATERIAL_COUNT; ++p) { s.reached[p] = 1; }
    for (const tuner_trace::feature_t& f :
         tuner_trace::feature_table().features) {
      if (f.site == tuner_trace::SITE_POSITIONAL) { s.reached[f.eg] = 1; }
    }
    for (size_t p = MOP_MG_BASE; p < tuner_layout::ENDGAME_SCALE_END; ++p) {
      s.reached[p] = 1;
    }
  } else if (s.which == "group") {
    s.model = danger_model();
    s.data = danger_positions();
    s.params.assign(s.model.param_count, 0.0);
    tuner_layout::starting_params(s.params.data());
    for (size_t i = 0; i < DANGER_INPUTS; ++i) {
      s.params[PARAM_COUNT + i] = 6.0 + i;
      s.params[PARAM_COUNT + DANGER_INPUTS + i] = 3.0 + i;
    }
    s.target = cycled(s.data.size());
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
      const char* push_env = std::getenv("S422_CLAMP_PUSH");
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


double relative(double numeric, double analytic)
{
  const double scale = std::max(std::fabs(numeric), std::fabs(analytic));
  return (scale > 1e-12) ? std::fabs(numeric - analytic) / scale
                         : std::fabs(numeric - analytic);
}

double rounded(double a, double b)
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

// One side's sums over the case's own residuals: long double, __float128,
// Neumaier over rounded squares, and the same over exact squares.
struct side_t
{
  long double wide = 0.0L;
  __float128 quad = 0;
  double nm_s = 0.0, nm_c = 0.0, ex_s = 0.0, ex_c = 0.0;
};

side_t side_sums(const std::vector<double>& r)
{
  side_t out;
  for (const double d : r) {
    out.wide += static_cast<long double>(d) * static_cast<long double>(d);
    out.quad += static_cast<__float128>(d) * static_cast<__float128>(d);
  }
  for (const double d : r) {
    const double p = rounded(d, d);
    neumaier(&out.nm_s, &out.nm_c, p);
    neumaier(&out.ex_s, &out.ex_c, p);
    out.ex_c += std::fma(d, d, -p);
  }
  return out;
}

}  // namespace


TEST_CASE("S422 distribution")
{
  setting_t s = make_setting();
  const double n = static_cast<double>(s.index.size());
  printf("DIST-HEAD case %s rows %zu h %g\n", s.which.c_str(), s.data.size(),
         s.h);

  size_t checked = 0;
  double worst = 0.0;
  size_t worst_param = 0;
  for (size_t p = 0; p < s.model.param_count; ++p) {
    if (!s.reached[p]) { continue; }
    const double a = s.analytic[p];
    const difference_check_t one =
        check_differences(s.model, s.data, s.params, 1.0, s.index, s.target,
                          s.analytic, s.h, p, p + 1);
    const double scale = step_scale(s.model, s.data, &s.params, p);
    const double step = s.h / scale;
    const double two_step = 2.0 * step;

    const double rd = central_difference(s.model, s.data, &s.params, 1.0,
                                         s.index, s.target, p, step);
    CAPTURE(p);
    CHECK(relative(rd, a) == one.worst);

    const double saved = s.params[p];
    s.params[p] = saved + step;
    const double up_mean = tuner_trace::error_range(
        s.model, s.data, s.params.data(), 1.0, s.index, 0, s.index.size(), 1,
        s.target);
    const std::vector<double> u = residuals(s.model, s.data, s.params.data(),
                                            1.0, s.index, s.target);
    s.params[p] = saved - step;
    const double down_mean = tuner_trace::error_range(
        s.model, s.data, s.params.data(), 1.0, s.index, 0, s.index.size(), 1,
        s.target);
    const std::vector<double> d = residuals(s.model, s.data, s.params.data(),
                                            1.0, s.index, s.target);
    s.params[p] = saved;

    const side_t su = side_sums(u);
    const side_t sd = side_sums(d);
    const double today = (up_mean - down_mean) / two_step;
    const long double n_wide = static_cast<long double>(s.index.size());
    const double wide = static_cast<double>(
        (su.wide / n_wide - sd.wide / n_wide) /
        (2.0L * static_cast<long double>(step)));
    const __float128 n_quad = static_cast<__float128>(s.index.size());
    const double quad = static_cast<double>(
        (su.quad / n_quad - sd.quad / n_quad) /
        (static_cast<__float128>(2.0) * static_cast<__float128>(step)));
    const double d1 =
        ((su.nm_s + su.nm_c) / n - (sd.nm_s + sd.nm_c) / n) / two_step;
    const double d2 =
        ((su.nm_s - sd.nm_s) + (su.nm_c - sd.nm_c)) / n / two_step;
    const double d3 =
        ((su.ex_s - sd.ex_s) + (su.ex_c - sd.ex_c)) / n / two_step;
    double rd_r = 0.0;
    for (size_t i = 0; i < u.size(); ++i) {
      rd_r += rounded(u[i] - d[i], u[i] + d[i]);
    }
    double rd_f = 0.0;
    for (size_t i = 0; i < u.size(); ++i) {
      rd_f = std::fma(u[i] - d[i], u[i] + d[i], rd_f);
    }
    rd_r = rd_r / n / two_step;
    rd_f = rd_f / n / two_step;

    const double larger = std::max(std::fabs(up_mean), std::fabs(down_mean));
    const double ulp = std::nextafter(larger, INFINITY) - larger;
    const double resolution =
        (a != 0.0) ? ulp / two_step / std::fabs(a) : INFINITY;

    printf("DIST\t%zu\t-\t%.17g\n", p, scale);
    printf("DIST4\t%zu\t%a\t%a\t%a\t%a\t%a\t%a\t%a\t%a\t%a\t%a\t%.6g\n", p, a,
           today, wide, quad, d1, d2, d3, rd, rd_r, rd_f, resolution);
    printf("FORM\t%zu\tcase %.9g\td3 %.9g\tquad %.9g\t|case-d3| %.3g\t"
           "|case-quad| %.3g\trel(rd,quad) %.3g\n",
           p, one.worst, relative(d3, a), relative(quad, a),
           std::fabs(one.worst - relative(d3, a)),
           std::fabs(one.worst - relative(quad, a)), relative(rd, quad));
    if (one.worst > worst) {
      worst = one.worst;
      worst_param = p;
    }
    checked++;
  }
  printf("DIST-TAIL worst %.6g at %zu of %zu, over %zu rows\n", worst,
         worst_param, checked, s.data.size());
}


TEST_CASE("S422 mean")
{
  const setting_t s = make_setting();
  const double ulps = mean_ulps(s.model, s.data, s.params.data(), 1.0, s.index,
                                s.target);
  const double reference =
      tuner_trace::error_range(s.model, s.data, s.params.data(), 1.0, s.index,
                               0, s.index.size(), 1, s.target);
  const std::vector<double> r =
      residuals(s.model, s.data, s.params.data(), 1.0, s.index, s.target);
  double plain = 0.0;
  __float128 quad = 0;
  for (const double d : r) {
    plain += d * d;
    quad += static_cast<__float128>(d) * static_cast<__float128>(d);
  }
  const double n = static_cast<double>(r.size());
  const double exact = static_cast<double>(quad / static_cast<__float128>(n));
  const double ulp = std::nextafter(reference, INFINITY) - reference;
  printf("MEAN\tcase %s\trows %zu\terror_range %a\tmean_ulps %.17g\t"
         "plain-vs-quad %.3f\terror_range-vs-quad %.3f ulps\n",
         s.which.c_str(), r.size(), reference, ulps,
         (plain / n - exact) / ulp, (reference - exact) / ulp);
}
