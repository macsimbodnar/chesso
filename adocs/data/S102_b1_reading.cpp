// S102 phase 1, 2026-11-11: option B1 read on the tree that carries it, for the
// owner's ruling (the S102 step file, "2026-11-11: option B1, built for the
// owner's ruling (not landed)"). B1 is the rule adocs/data/S102_clamp_options.cpp
// wrote before it ran: each column's central difference at h / s_p, s_p the
// largest |d score / d p| over the fixture's rows at the case's parameters,
// floored at 1; the metric, each case's h and every bound unchanged. This
// program includes tests/test_tuner_gradient.cpp, so check_differences() and
// step_scale() are the cases' own, B1 in them, and it reads:
//
//   1. each finite-difference case of that file as the case is written -- the
//      gradient case, the endgame factor case over its reached set, the
//      nonlinear group case, the clamp case at +40 and at +50 -- its worst, the
//      worst's scale and step, and the five worst;
//   2. the power the scaled step leaves the relative check: the analytic
//      gradient times (1 + e), e 1e-5 then 1e-4, at one parameter at a time --
//      (i) the smallest |analytic| above 1e-12, (ii) 1213, space_eg[2], the
//      pieces product, (iii) the median |analytic| among those above 1e-12 (the
//      lower middle one, ties to the smaller index), S102_clamp_options.txt's
//      three -- in the gradient case and in the clamp case at +40 and at +50, each the
//      case's whole check run with the planted vector, red or green at 1e-6.
//
// A reading: it asserts nothing about B1 and changes no test.
//
// Built from the repository root after `cmake --build build`, in one line:
//
//   g++ -O3 -DNDEBUG -std=gnu++20 -march=native -DCHESSO_TRACE
//       -DCHESSO_SOURCE_DIR=\"$PWD\" -I src -I tools -I tests
//       -isystem tests/doctest/doctest -isystem tests/third_party/nlohmann
//       adocs/data/S102_b1_reading.cpp build/src/libchesso_engine_trace.a
//       -lpthread -o build/S102_b1_reading
//
// The test target's own flags, so that its numbers reproduce the cases';
// CHESSO_SOURCE_DIR is where the group case's JSON suites are read from.
//
//   build/S102_b1_reading -tc='S102 B1*'
//
// The output is adocs/data/S102_b1_reading.txt.
#include "test_tuner_gradient.cpp"

namespace s102_b1
{

constexpr size_t SPACE_PIECES_EG = tuner_layout::SPC_EG_BASE + 2;

struct setting_t
{
  const char* name;
  tuner_trace::model_t model;
  dataset_t data;
  std::vector<double> params;
  std::vector<double> target;
  std::vector<uint32_t> index;
  std::vector<size_t> cols;
  double h;
};


std::vector<double> cycling(size_t n)
{
  std::vector<double> t(n);
  for (size_t i = 0; i < n; ++i) {
    t[i] = (i % 3 == 0) ? 1.0 : ((i % 3 == 1) ? 0.5 : 0.0);
  }
  return t;
}


dataset_t fixture()
{
  const std::string path = fixture_path();
  REQUIRE(write_fixture(path));
  dataset_t data;
  REQUIRE(load_fixture(path, &data));
  std::filesystem::remove(path);
  return data;
}


setting_t gradient_case()
{
  setting_t s{"gradient case", tuner_trace::engine_model(), fixture(), {}, {},
              {}, {}, 0.01};
  s.params.assign(PARAM_COUNT, 0.0);
  tuner_layout::starting_params(s.params.data());
  s.target = results_of(s.data);
  s.index = every_row(s.data);
  for (size_t p = 0; p < PARAM_COUNT; ++p) { s.cols.push_back(p); }
  return s;
}


setting_t clamp_case(double push, const char* name)
{
  setting_t s = gradient_case();
  s.name = name;
  for (size_t t = 0; t < KING_SAFETY_COUNT; ++t) {
    s.params[KS_MG_BASE + t] += push;
    s.params[KS_EG_BASE + t] += push;
  }
  s.h = 0.005;
  return s;
}


// The factor case's rows, parameters, labels and reached set, as it is written.
setting_t factor_case()
{
  setting_t s{"endgame factor case", tuner_trace::engine_model(),
              endgame_rows(true), {}, {}, {}, {}, 0.01};
  s.params.assign(PARAM_COUNT, 0.0);
  tuner_layout::starting_params(s.params.data());
  force_endgame_family(&s.params);
  s.target = cycling(s.data.size());
  s.index = every_row(s.data);
  std::vector<uint8_t> reached(PARAM_COUNT, 0);
  for (size_t p = 0; p < MATERIAL_COUNT; ++p) { reached[p] = 1; }
  for (const tuner_trace::feature_t& f :
       tuner_trace::feature_table().features) {
    if (f.site == tuner_trace::SITE_POSITIONAL) { reached[f.eg] = 1; }
  }
  for (size_t p = MOP_MG_BASE; p < tuner_layout::ENDGAME_SCALE_END; ++p) {
    reached[p] = 1;
  }
  for (size_t p = 0; p < PARAM_COUNT; ++p) {
    if (reached[p]) { s.cols.push_back(p); }
  }
  return s;
}


setting_t group_case()
{
  setting_t s{"nonlinear group case", danger_model(), danger_positions(), {},
              {}, {}, {}, 0.01};
  s.params.assign(s.model.param_count, 0.0);
  tuner_layout::starting_params(s.params.data());
  for (size_t i = 0; i < DANGER_INPUTS; ++i) {
    s.params[PARAM_COUNT + i] = 6.0 + i;
    s.params[PARAM_COUNT + DANGER_INPUTS + i] = 3.0 + i;
  }
  s.target = cycling(s.data.size());
  s.index = every_row(s.data);
  for (size_t p = PARAM_COUNT; p < s.model.param_count; ++p) {
    s.cols.push_back(p);
  }
  return s;
}


std::vector<double> analytic_of(const setting_t& s)
{
  std::vector<double> g;
  tuner_trace::gradient(s.model, s.data, s.params.data(), 1.0, s.index, 0,
                        s.index.size(), 1, s.target, &g);
  return g;
}


// One column's check, the case's check_differences() over [p, p + 1).
double one(const setting_t& s, const std::vector<double>& analytic, size_t p)
{
  return check_differences(s.model, s.data, s.params, 1.0, s.index, s.target,
                           analytic, s.h, p, p + 1)
      .worst;
}


struct reading_t
{
  std::vector<std::pair<double, size_t>> errors;  // sorted, worst first
  double worst = 0.0;
  size_t worst_param = 0;
};


// The case's whole check, column by column, as the factor case writes it and
// the others are equal to (a column's step depends on that column alone).
reading_t read(const setting_t& s, const std::vector<double>& analytic)
{
  reading_t r;
  for (const size_t p : s.cols) { r.errors.push_back({one(s, analytic, p), p}); }
  std::sort(r.errors.rbegin(), r.errors.rend());
  r.worst = r.errors.front().first;
  r.worst_param = r.errors.front().second;
  return r;
}


double scale_of(const setting_t& s, size_t p)
{
  std::vector<double> params = s.params;
  return step_scale(s.model, s.data, &params, p);
}


void report(const setting_t& s)
{
  const std::vector<double> analytic = analytic_of(s);
  const reading_t r = read(s, analytic);
  // The case's own call, to show the column-by-column read is the case's.
  difference_check_t whole;
  if (std::string(s.name) != "endgame factor case") {
    whole = check_differences(s.model, s.data, s.params, 1.0, s.index,
                              s.target, analytic, s.h, s.cols.front(),
                              s.cols.back() + 1);
  }
  printf("%s, %zu rows, %zu parameters, h %.3g: worst %.6g at %zu (%.2fx under "
         "1e-6)",
         s.name, s.data.size(), s.cols.size(), s.h, r.worst, r.worst_param,
         1e-6 / r.worst);
  if (whole.checked) {
    printf("; check_differences() over the range %.6g at %zu", whole.worst,
           whole.worst_param);
  }
  printf("\n");
  for (size_t i = 0; i < 5 && i < r.errors.size(); ++i) {
    const size_t p = r.errors[i].second;
    const double sp = scale_of(s, p);
    printf("  %zu. %5zu rel %9.3g |g| %9.3e s %8.3f h_p %.4e\n", i + 1, p,
           r.errors[i].first, std::fabs(analytic[p]), sp, s.h / sp);
  }
}


void plants(const setting_t& s)
{
  const std::vector<double> analytic = analytic_of(s);
  const reading_t unplanted = read(s, analytic);

  std::vector<std::pair<double, size_t>> live;
  for (const size_t p : s.cols) {
    if (std::fabs(analytic[p]) > 1e-12) {
      live.push_back({std::fabs(analytic[p]), p});
    }
  }
  std::sort(live.begin(), live.end());
  const size_t smallest = live.front().second;
  const size_t median = live[(live.size() - 1) / 2].second;

  struct target_t
  {
    const char* label;
    size_t param;
  };
  const target_t targets[3] = {{"(i) smallest |g|", smallest},
                               {"(ii) 1213", SPACE_PIECES_EG},
                               {"(iii) median |g|", median}};
  printf("%s, unplanted worst %.6g at %zu\n", s.name, unplanted.worst,
         unplanted.worst_param);
  size_t red = 0;
  size_t planted_count = 0;
  for (const target_t& t : targets) {
    for (const double e : {1e-5, 1e-4}) {
      std::vector<double> planted = analytic;
      planted[t.param] *= 1.0 + e;
      // The case's whole check with the planted vector.
      const difference_check_t c = check_differences(
          s.model, s.data, s.params, 1.0, s.index, s.target, planted, s.h);
      const double at = one(s, planted, t.param);
      const bool is_red = !(c.worst < 1e-6);
      red += is_red;
      planted_count++;
      printf("  %-17s %5zu |g| %9.3e s %7.3f e %.0e: the parameter %9.3g "
             "(unplanted %9.3g); the case %9.3g at %zu -> %s at 1e-6\n",
             t.label, t.param, std::fabs(analytic[t.param]),
             scale_of(s, t.param), e, at, one(s, analytic, t.param), c.worst,
             c.worst_param, is_red ? "RED" : "green");
    }
  }
  printf("  %zu of %zu planted read red\n", red, planted_count);
}

}  // namespace s102_b1


TEST_CASE("S102 B1 1: each finite-difference case under the scaled step")
{
  s102_b1::report(s102_b1::gradient_case());
  s102_b1::report(s102_b1::factor_case());
  s102_b1::report(s102_b1::group_case());
  s102_b1::report(s102_b1::clamp_case(40.0, "clamp case at +40"));
  s102_b1::report(s102_b1::clamp_case(50.0, "clamp case at +50"));
}


TEST_CASE("S102 B1 2: plants in the analytic gradient under the scaled step")
{
  s102_b1::plants(s102_b1::gradient_case());
  s102_b1::plants(s102_b1::clamp_case(40.0, "clamp case at +40"));
  s102_b1::plants(s102_b1::clamp_case(50.0, "clamp case at +50"));
}
