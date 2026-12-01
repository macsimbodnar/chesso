// S126's phase 3, question 3: what the tuner's own optimiser step does on a
// pair of columns the data can barely tell apart. A small experiment, never a
// fit: no corpus row is read.
//
// The model is the quadratic the loss is near the start, over three columns:
// a dense one and the pair S126's fit moved apart furthest, queen mobility 25
// middlegame and endgame. Each column's curvature (the Gauss-Newton diagonal,
// times 2 for the mean squared error's Hessian), the pair's cosine and the
// start gradient are the training rows' own, read by S126_phase3_rows
// --columns --pairs (adocs/data/S126_phase3_columns.txt); the dense column is
// the pawn's value. Two optimisers descend it for the fit's 4000 epochs to its
// best report:
//   adam  tools/tuner_optimiser.hpp adam_update(), the tuner's step, at lr 1;
//   gd    plain gradient descent, its step lr_gd * gradient, lr_gd chosen so
//         the dense column covers the same share of its own way to the
//         optimum in 4000 epochs as Adam's does.
// It prints, at epochs 1, 10, 100, 1000 and 4000, each column's move from
// the start, the per-epoch step of the last epoch, and the optimum.
//
//   g++ -O2 -std=gnu++20 -DCHESSO_TRACE -DCHESSO_TUNE -I src -I tools
//       -I BUILD_TUNE/generated adocs/data/S126_phase3_adam.cpp -o OUT/S126_phase3_adam
//   OUT/S126_phase3_adam C_DENSE G_DENSE C_MG C_EG COS G_MG G_EG
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <vector>
#include "tuner_optimiser.hpp"

namespace
{

struct problem_t
{
  double h[3][3];
  double g0[3];
};

void gradient(const problem_t& p, const std::vector<double>& x, std::vector<double>* g)
{
  for (int i = 0; i < 3; ++i) {
    double v = p.g0[i];
    for (int j = 0; j < 3; ++j) { v += p.h[i][j] * x[static_cast<size_t>(j)]; }
    (*g)[static_cast<size_t>(i)] = v;
  }
}

// The optimum: H x = -g0, the dense column apart, the pair by its 2 x 2 inverse.
void optimum(const problem_t& p, double out[3])
{
  out[0] = -p.g0[0] / p.h[0][0];
  const double a = p.h[1][1], b = p.h[2][2], c = p.h[1][2];
  const double det = a * b - c * c;
  out[1] = -(b * p.g0[1] - c * p.g0[2]) / det;
  out[2] = -(-c * p.g0[1] + a * p.g0[2]) / det;
}

void run(const char* name, const problem_t& p, bool adam, double lr, const double best[3])
{
  std::vector<double> x(3, 0.0), g(3, 0.0);
  std::vector<uint8_t> mask(3, 1);
  tuner_optimiser::state_t state(3, tuner_optimiser::ADAM);
  int report = 1;
  std::vector<double> last(3, 0.0);
  for (int epoch = 1; epoch <= 4000; ++epoch) {
    last = x;
    gradient(p, x, &g);
    if (adam) {
      tuner_optimiser::adam_update(g, mask, lr, &state, x.data());
    } else {
      for (size_t i = 0; i < 3; ++i) { x[i] -= lr * g[i]; }
    }
    if (epoch == report) {
      printf("%-4s epoch %5d  dense %+9.2f (%5.1f %% of its way, step %+.3g)  queen25 mg %+9.2f eg %+9.2f"
             " (steps %+.3g, %+.3g)  apart %+9.2f\n",
             name, epoch, x[0], 100.0 * x[0] / best[0], x[0] - last[0], x[1], x[2], x[1] - last[1],
             x[2] - last[2], x[1] - x[2]);
      report *= 10;
      if (report > 4000) { report = 4000; }
    }
  }
}

}  // namespace

int main(int argc, char** argv)
{
  if (argc != 8) {
    fprintf(stderr, "usage: S126_phase3_adam C_DENSE G_DENSE C_MG C_EG COS G_MG G_EG\n");
    return 1;
  }
  const double c0 = atof(argv[1]), g0 = atof(argv[2]), c1 = atof(argv[3]), c2 = atof(argv[4]);
  const double cosine = atof(argv[5]), g1 = atof(argv[6]), g2 = atof(argv[7]);
  problem_t p{};
  // The mean squared error's Hessian is twice the Gauss-Newton matrix the
  // --columns reading prints.
  p.h[0][0] = 2.0 * c0;
  p.h[1][1] = 2.0 * c1;
  p.h[2][2] = 2.0 * c2;
  p.h[1][2] = p.h[2][1] = 2.0 * cosine * std::sqrt(c1 * c2);
  p.g0[0] = g0;
  p.g0[1] = g1;
  p.g0[2] = g2;
  double best[3];
  optimum(p, best);
  printf("model: dense curvature %.3g gradient %+.3g; pair curvatures %.3g %.3g, cosine %.4f, gradients %+.3g %+.3g\n",
         c0, g0, c1, c2, cosine, g1, g2);
  printf("optimum from the start: dense %+.2f; queen25 mg %+.2f eg %+.2f, apart %+.2f "
         "(each half alone: %+.2f, %+.2f)\n",
         best[0], best[1], best[2], best[1] - best[2], -g1 / p.h[1][1], -g2 / p.h[2][2]);
  printf("the pair's eigen-curvatures: %.3g and %.3g, their ratio %.1f\n",
         0.5 * (p.h[1][1] + p.h[2][2]) + std::sqrt(0.25 * std::pow(p.h[1][1] - p.h[2][2], 2) + p.h[1][2] * p.h[1][2]),
         0.5 * (p.h[1][1] + p.h[2][2]) - std::sqrt(0.25 * std::pow(p.h[1][1] - p.h[2][2], 2) + p.h[1][2] * p.h[1][2]),
         (0.5 * (p.h[1][1] + p.h[2][2]) + std::sqrt(0.25 * std::pow(p.h[1][1] - p.h[2][2], 2) + p.h[1][2] * p.h[1][2])) /
             (0.5 * (p.h[1][1] + p.h[2][2]) - std::sqrt(0.25 * std::pow(p.h[1][1] - p.h[2][2], 2) + p.h[1][2] * p.h[1][2])));
  run("adam", p, true, 1.0, best);
  // GD's rate: the dense column's own contraction a step is 1 - lr h; pick lr so
  // that after 4000 steps it has covered the share Adam's covered.
  std::vector<double> x(3, 0.0), g(3, 0.0);
  std::vector<uint8_t> mask(3, 1);
  tuner_optimiser::state_t state(3, tuner_optimiser::ADAM);
  for (int e = 0; e < 4000; ++e) {
    gradient(p, x, &g);
    tuner_optimiser::adam_update(g, mask, 1.0, &state, x.data());
  }
  const double share = std::min(0.999999, std::fabs(x[0] / best[0]));
  const double lr_gd = (1.0 - std::pow(1.0 - share, 1.0 / 4000.0)) / p.h[0][0];
  printf("gd's lr %.4g matches Adam's dense share %.4f at epoch 4000\n", lr_gd, share);
  run("gd", p, false, lr_gd, best);
  return 0;
}
