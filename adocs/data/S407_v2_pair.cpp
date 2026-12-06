// S407 v2 (2026-12-06): DEC-356's answer measured on the columns S407 names,
// not proposed. adocs/data/S124_factor_gradient_rows.cpp is included whole, so
// its rule's pieces -- eligible(), force(), labels(), case_check(), the
// candidates' source -- are the ones that run; its own TEST_CASE is compiled in
// and not run. What differs from it, and only this:
//
//   base     the case's rows as they stand: population() (placements() and
//            the landed factor_gradient_rows), the E1-zero rows dropped, which
//            is endgame_rows(true)
//   TARGET   each column of S407_TARGETS in turn (comma separated; default
//            484), not the case's worst: on 49af12c the case reads 484 red only
//            in GCC's -O0 and portable builds, and on S126's a3 tree it reads
//            green everywhere, so the rule as written would not run
//   pick     the rule's own: the first eligible pair of placements(80), in its
//            order, skipping rows held or tried, that puts |dE/d TARGET| at or
//            above 3 times the base's; one pair a TARGET
//
// It prints, before the first pick and after each: the case's worst and next
// (case_check()) and, for every TARGET, its column read as the case reads it,
// with its resolution (one ulp of the larger mean over 2 x step over |g|).
// Nothing here was written before it ran: a measurement of what the precedent
// would give, for the owner's question, not a pick for a fixture.
//
// Built by adocs/data/S407_v2.sh's pair phase with a build's own command for
// the test unit (S407_v2_xbuild.py, unit pair) and run from the tree's root:
//
//   S407_TARGETS=655,484 <scratch>/pair -tc='S407 pair'
#include "S124_factor_gradient_rows.cpp"

#include <cstdlib>
#include <sstream>

namespace
{

struct column_reading_t
{
  double error = 0.0;
  double resolution = 0.0;
  double analytic = 0.0;
};

// check_differences()'s formula for one column, as case_check() writes it.
column_reading_t read_column(const dataset_t& data,
                             std::vector<double> params,
                             size_t p)
{
  column_reading_t r;
  const std::vector<double> target = labels(data.size());
  const std::vector<uint32_t> index = every(data.size());
  std::vector<double> analytic;
  tuner_trace::gradient(data, params.data(), 1.0, index, 0, data.size(), 1,
                        target, &analytic);
  r.analytic = analytic[p];

  const auto& model = tuner_trace::engine_model();
  constexpr double slope_step = 1.0 / 1024.0;
  const double saved = params[p];
  double largest = 0.0;
  for (size_t row = 0; row < data.size(); ++row) {
    params[p] = saved + slope_step;
    const double s_up = tuner_trace::score(model, data, row, params.data());
    params[p] = saved - slope_step;
    const double s_down = tuner_trace::score(model, data, row, params.data());
    largest = std::max(largest, std::fabs(s_up - s_down) / (2.0 * slope_step));
  }
  const double h = 0.01 / std::max(1.0, largest);
  params[p] = saved + h;
  const double up = tuner_trace::error_range(model, data, params.data(), 1.0,
                                             index, 0, index.size(), 1, target);
  params[p] = saved - h;
  const double down = tuner_trace::error_range(
      model, data, params.data(), 1.0, index, 0, index.size(), 1, target);
  const double n = (up - down) / (2.0 * h);
  const double s = std::max(std::fabs(n), std::fabs(r.analytic));
  r.error = (s > 1e-12) ? std::fabs(n - r.analytic) / s
                        : std::fabs(n - r.analytic);
  const double larger = std::max(std::fabs(up), std::fabs(down));
  r.resolution = (std::nextafter(larger, INFINITY) - larger) / (2.0 * h) /
                 std::fabs(r.analytic);
  return r;
}

void report(const char* when,
            const dataset_t& data,
            const std::vector<double>& params,
            const std::vector<size_t>& targets)
{
  const case_reading_t c = case_check(data, params);
  printf("%s: %zu rows; the case's worst %.6g at %zu, next %.6g at %zu\n", when,
         data.size(), c.worst, c.at, c.second, c.second_at);
  for (const size_t p : targets) {
    const column_reading_t r = read_column(data, params, p);
    printf("  column %zu: %.6g, |g| %.4e, resolution %.4g, %.3f resolutions\n",
           p, r.error, std::fabs(r.analytic), r.resolution,
           r.error / r.resolution);
  }
}

}  // namespace


TEST_CASE("S407 pair")
{
  initialize_game_const_data(&game);
  std::vector<double> shipped(PARAM_COUNT, 0.0);
  starting_params(shipped.data());
  std::vector<double> params = shipped;
  force(&params);

  std::vector<size_t> targets;
  {
    const char* env = std::getenv("S407_TARGETS");
    std::stringstream in(env ? env : "484");
    std::string item;
    while (std::getline(in, item, ',')) {
      targets.push_back(static_cast<size_t>(std::stoul(item)));
    }
  }

  const std::vector<std::string> base_fens = test_endgame_positions::population();
  std::set<std::string> held(base_fens.begin(), base_fens.end());
  dataset_t data;
  for (const std::string& fen : base_fens) {
    tuner_trace::row_trace_t t;
    REQUIRE_MESSAGE(trace_fen(fen, &t), fen);
    if (e1_at(t, shipped.data()) == 0.0) { continue; }
    tuner_trace::append_row(t, 0.5f, 0, 0, &data);
  }
  report("base", data, params, targets);

  const std::vector<std::string> candidates =
      test_endgame_positions::placements(80);
  size_t next = 0;
  for (const size_t target_param : targets) {
    std::vector<double> g0;
    tuner_trace::gradient(data, params.data(), 1.0, every(data.size()), 0,
                          data.size(), 1, labels(data.size()), &g0);
    const double base_g = g0[target_param];
    printf("TARGET %zu: base |g| %.6e, the rule wants %.6e\n", target_param,
           std::fabs(base_g), MULTIPLE * std::fabs(base_g));

    bool found = false;
    size_t eligible_tried = 0;
    for (; next < candidates.size(); ++next) {
      const std::string& fen = candidates[next];
      const std::string mirror = mirror_fen(fen);
      if (held.count(fen) || held.count(mirror)) { continue; }
      tuner_trace::row_trace_t a, b;
      if (!eligible(fen, mirror, shipped.data(), &a, &b)) { continue; }
      eligible_tried++;

      dataset_t with = data;
      tuner_trace::append_row(a, 0.5f, 0, 0, &with);
      tuner_trace::append_row(b, 0.5f, 0, 0, &with);
      std::vector<double> g;
      tuner_trace::gradient(with, params.data(), 1.0, every(with.size()), 0,
                            with.size(), 1, labels(with.size()), &g);
      if (std::fabs(g[target_param]) >= MULTIPLE * std::fabs(base_g)) {
        printf("  PICK after %zu eligible pairs (candidate %zu of %zu): |g| "
               "%.6e\n    %s\n    %s\n",
               eligible_tried, next + 1, candidates.size(),
               std::fabs(g[target_param]), fen.c_str(), mirror.c_str());
        data = with;
        held.insert(fen);
        held.insert(mirror);
        found = true;
        ++next;
        break;
      }
    }
    if (!found) {
      printf("  NO PICK: no eligible pair of placements(80) puts the gradient "
             "at its multiple (%zu eligible tried)\n",
             eligible_tried);
      continue;
    }
    report("with the pair", data, params, targets);
  }
}
