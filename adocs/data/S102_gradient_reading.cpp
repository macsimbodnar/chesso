// S102 phase 1, the coordinator's ruling on the factor case's loop end
// (2026-11-11): tests/test_tuner_gradient.cpp's "the endgame factor's gradient
// is the derivative, chain rule in" ends its two loops from MOP_MG_BASE at
// ENDGAME_SCALE_END and no longer at PARAM_COUNT, on condition that every one
// of S102's 24 parameters keeps a non-vacuity and a finite-difference check of
// equal strength elsewhere. This reads where: the gradient case, "gradient() is
// the derivative of the error it descends", over OUT_MG_BASE to SPACE_END,
// with that case's own fixture, labels, K, h and helpers -- the test file is
// included, not copied -- and prints the worst relative error and the smallest
// |analytic gradient| over the block, against the case's bounds (1e-6 and
// 1e-12). It also reads the factor case's two loops over S102's block, which
// is what the old end read: the zeros there are the red the ruling answers.
//
// Built from the repository root after `cmake --build build`, in one line:
//
//   g++ -O2 -std=gnu++20 -march=native -DCHESSO_TRACE -I src -I tools -I tests
//       -isystem tests/doctest/doctest -isystem tests/third_party/nlohmann
//       adocs/data/S102_gradient_reading.cpp build/src/libchesso_engine_trace.a
//       -lpthread -o build/S102_gradient_reading
//
//   build/S102_gradient_reading -tc='S102*'
//
// Exit 0 when both bounds hold over the block in the gradient case.
//
// Under option B1 (2026-11-11, landed with S102's phase 1 by DEC-361; the S102
// step file) check_differences() takes each column at h / s_p, so the readings that
// call it read the scaled step; the Richardson lines are this program's own
// differences at the plain h and read the same either way. Its output before
// B1 is in adocs/data/S102_preconditions.txt, after it in
// adocs/data/S102_b1_reading.txt.
#include "test_tuner_gradient.cpp"

TEST_CASE("S102: the gradient case and the factor case over S102's block")
{
  const size_t first = tuner_layout::OUT_MG_BASE;
  const size_t last = tuner_layout::SPACE_END;

  // The gradient case, as it is written.
  {
    const std::string path = fixture_path();
    REQUIRE(write_fixture(path));
    dataset_t data;
    REQUIRE(load_fixture(path, &data));

    std::vector<double> params(PARAM_COUNT, 0.0);
    tuner_layout::starting_params(params.data());
    const std::vector<uint32_t> index = every_row(data);
    const std::vector<double> target = results_of(data);

    std::vector<double> analytic;
    tuner_trace::gradient(data, params.data(), 1.0, index, 0, data.size(), 1,
                          target, &analytic);

    const difference_check_t check =
        check_differences(tuner_trace::engine_model(), data, params, 1.0,
                          index, target, analytic, 0.01, first, last);

    double smallest = INFINITY;
    size_t smallest_param = 0;
    for (size_t p = first; p < last; ++p) {
      if (std::fabs(analytic[p]) < smallest) {
        smallest = std::fabs(analytic[p]);
        smallest_param = p;
      }
    }

    printf("gradient case, %zu rows: parameters %zu to %zu, %zu checked; worst "
           "relative error %.6g at %zu (bound 1e-6); smallest |gradient| "
           "%.6g at %zu (floor 1e-12)\n",
           data.size(), first, last - 1, check.checked, check.worst,
           check.worst_param, smallest, smallest_param);
    CHECK(check.checked == last - first);
    CHECK(check.worst < 1e-6);
    CHECK(smallest > 1e-12);
    std::filesystem::remove(path);
  }

  // The factor case's setting, over the same block: what its loops read
  // when they ran to PARAM_COUNT.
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
    std::vector<double> analytic;
    tuner_trace::gradient(data, params.data(), 1.0, index, 0, data.size(), 1,
                          target, &analytic);

    size_t zero = 0;
    for (size_t p = first; p < last; ++p) {
      if (!(std::fabs(analytic[p]) > 1e-12)) {
        zero++;
        printf("factor case, %zu rows: parameter %zu |gradient| %.3g\n",
               data.size(), p, std::fabs(analytic[p]));
      }
    }
    const difference_check_t check =
        check_differences(tuner_trace::engine_model(), data, params, 1.0,
                          index, target, analytic, 0.01, first, last);
    printf("factor case over the block: %zu of %zu at or under 1e-12; worst "
           "relative error %.6g at %zu\n",
           zero, last - first, check.worst, check.worst_param);
  }
}

// The clamp case's finite differences parameter by parameter, at the pushes
// adocs/data/S083_tuner_preconditions.cpp `clamp` sweeps, h 0.005, the case's
// fixture and labels: the five worst at each push, with both derivatives, so
// that what fails the script's 2e-7 is named. A reading for the coordinator,
// asserting nothing.
TEST_CASE("S102: the clamp case's worst parameters by push")
{
  const std::string path = fixture_path();
  REQUIRE(write_fixture(path));
  dataset_t data;
  REQUIRE(load_fixture(path, &data));
  const std::vector<uint32_t> index = every_row(data);
  const std::vector<double> target = results_of(data);

  for (int push = 10; push <= 200; push += 10) {
    std::vector<double> params(PARAM_COUNT, 0.0);
    tuner_layout::starting_params(params.data());
    for (size_t t = 0; t < KING_SAFETY_COUNT; ++t) {
      params[KS_MG_BASE + t] += push;
      params[KS_EG_BASE + t] += push;
    }

    std::vector<double> analytic;
    tuner_trace::gradient(data, params.data(), 1.0, index, 0, data.size(), 1,
                          target, &analytic);

    std::vector<std::pair<double, size_t>> errors;
    for (size_t p = 0; p < PARAM_COUNT; ++p) {
      const difference_check_t one =
          check_differences(tuner_trace::engine_model(), data, params, 1.0,
                            index, target, analytic, 0.005, p, p + 1);
      errors.push_back({one.worst, p});
    }
    std::sort(errors.rbegin(), errors.rend());

    printf("+%d:", push);
    for (size_t i = 0; i < 5; ++i) {
      printf(" %zu %.3g (|g| %.3g)", errors[i].second, errors[i].first,
             std::fabs(analytic[errors[i].second]));
    }
    printf("\n");

    // Richardson's difference on the worst three, (4 D(h/2) - D(h)) / 3 at
    // h 0.005: an O(h^4) error, so a wrong derivative stays wrong and an
    // O(h^2) term from the sigmoid's curvature falls away.
    if (push == 40 || push == 50) {
      for (size_t i = 0; i < 3; ++i) {
        const size_t p = errors[i].second;
        const auto central = [&](double h) {
          std::vector<double> moved = params;
          moved[p] = params[p] + h;
          const double up = tuner_trace::error_range(
              tuner_trace::engine_model(), data, moved.data(), 1.0, index, 0,
              index.size(), 1, target);
          moved[p] = params[p] - h;
          const double down = tuner_trace::error_range(
              tuner_trace::engine_model(), data, moved.data(), 1.0, index, 0,
              index.size(), 1, target);
          return (up - down) / (2.0 * h);
        };
        const double coarse = central(0.005);
        const double fine = central(0.0025);
        const double richardson = (4.0 * fine - coarse) / 3.0;
        printf("  +%d parameter %zu: analytic %.10g, central h 0.005 %.10g "
               "(%.3g), h 0.0025 %.10g (%.3g), Richardson %.10g (%.3g)\n",
               push, p, analytic[p], coarse,
               std::fabs(coarse - analytic[p]) / std::fabs(analytic[p]), fine,
               std::fabs(fine - analytic[p]) / std::fabs(analytic[p]),
               richardson,
               std::fabs(richardson - analytic[p]) / std::fabs(analytic[p]));
      }
    }
  }
  std::filesystem::remove(path);
}

// The clamp case's check read with Richardson's difference in place of the
// central one, at the same h 0.005, over every parameter at each push the
// script sweeps: what a case whose metric were Richardson's would read, for
// the coordinator's question (the S102 step file, phase 1). A reading,
// asserting nothing; the script's other clauses (binding, kink distance,
// silence) are its own and are not read here.
TEST_CASE("S102: the clamp case under Richardson's difference by push")
{
  const std::string path = fixture_path();
  REQUIRE(write_fixture(path));
  dataset_t data;
  REQUIRE(load_fixture(path, &data));
  const std::vector<uint32_t> index = every_row(data);
  const std::vector<double> target = results_of(data);

  for (int push = 10; push <= 200; push += 10) {
    std::vector<double> params(PARAM_COUNT, 0.0);
    tuner_layout::starting_params(params.data());
    for (size_t t = 0; t < KING_SAFETY_COUNT; ++t) {
      params[KS_MG_BASE + t] += push;
      params[KS_EG_BASE + t] += push;
    }

    std::vector<double> analytic;
    tuner_trace::gradient(data, params.data(), 1.0, index, 0, data.size(), 1,
                          target, &analytic);

    double worst = 0.0;
    size_t worst_param = 0;
    std::vector<double> moved = params;
    for (size_t p = 0; p < PARAM_COUNT; ++p) {
      const auto central = [&](double h) {
        moved[p] = params[p] + h;
        const double up = tuner_trace::error_range(
            tuner_trace::engine_model(), data, moved.data(), 1.0, index, 0,
            index.size(), 1, target);
        moved[p] = params[p] - h;
        const double down = tuner_trace::error_range(
            tuner_trace::engine_model(), data, moved.data(), 1.0, index, 0,
            index.size(), 1, target);
        moved[p] = params[p];
        return (up - down) / (2.0 * h);
      };
      const double richardson = (4.0 * central(0.0025) - central(0.005)) / 3.0;
      const double scale = std::max(std::fabs(richardson), std::fabs(analytic[p]));
      const double error = (scale > 1e-12)
                               ? std::fabs(richardson - analytic[p]) / scale
                               : std::fabs(richardson - analytic[p]);
      if (error > worst) {
        worst = error;
        worst_param = p;
      }
    }
    printf("Richardson +%d: worst %.3g at %zu\n", push, worst, worst_param);
  }
  std::filesystem::remove(path);
}
