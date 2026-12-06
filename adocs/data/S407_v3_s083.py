#!/usr/bin/env python3
"""S407 v3: a scratch copy of a tree's adocs/data/S083_tuner_preconditions.cpp
whose check_differences() can take D's forms, for the clamp push rule.

    S407_v3_s083.py <tree> <dest file>

The copy's check_differences() is the case file's (S083's header says so) and
feeds the rule's clause (3), "the worst relative error is at most 2e-7". In
the copy, S407_FORM picks how its central difference is formed, at run time:

  unset or "case"  error_range() on each side, as the program has it
  "d3"             D(iii): each side's residuals, computed as error_range()
                   computes them, summed into a (sum, compensation) pair over
                   exact squares (p = d * d kept rounded through a volatile,
                   fma(d, d, -p) into the compensation, Neumaier's sum), the
                   two pairs differenced before the division by n and 2 step
  "rd"             the row-by-row difference: the sum over rows of
                   (u - d)(u + d) over those residuals, over n and 2 step

Nothing else in the program changes: the push grid, the other clauses, the
pick and the CLAMP_PUSH it compares with, read from the tree's own test file.
The two replaced strings must each match once, or nothing is written and the
exit status is 1. <dest file> must be scratch (never under src/, tests/,
tools/ or cmake/).
"""

import sys
from pathlib import Path

HELPER = r'''// S407 v3 scratch: D's forms for check_differences(), picked by S407_FORM.
// Not in any tree.
std::vector<double> s407_residuals(const tuner_trace::model_t& model,
                                   const dataset_t& data,
                                   const double* params,
                                   double k,
                                   const std::vector<uint32_t>& index,
                                   const std::vector<double>& target)
{
  std::vector<double> out(index.size());
  for (size_t i = 0; i < index.size(); ++i) {
    const size_t row = index[i];
    out[i] = target[row] -
             tuner_target::sigmoid(tuner_trace::score(model, data, row, params), k);
  }
  return out;
}

void s407_neumaier(double* s, double* c, double x)
{
  const double t = *s + x;
  if (std::fabs(*s) >= std::fabs(x)) {
    *c += (*s - t) + x;
  } else {
    *c += (x - t) + *s;
  }
  *s = t;
}

double s407_numeric(const tuner_trace::model_t& model,
                    const dataset_t& data,
                    std::vector<double>* params,
                    double k,
                    const std::vector<uint32_t>& index,
                    const std::vector<double>& target,
                    size_t p,
                    double step)
{
  static const char* form_env = std::getenv("S407_FORM");
  static const std::string form = form_env ? form_env : "case";
  const double saved = (*params)[p];
  const double n = static_cast<double>(index.size());
  if (form == "case") {
    (*params)[p] = saved + step;
    const double up = tuner_trace::error_range(
        model, data, params->data(), k, index, 0, index.size(), 1, target);
    (*params)[p] = saved - step;
    const double down = tuner_trace::error_range(
        model, data, params->data(), k, index, 0, index.size(), 1, target);
    (*params)[p] = saved;
    return (up - down) / (2.0 * step);
  }
  (*params)[p] = saved + step;
  const std::vector<double> u = s407_residuals(model, data, params->data(), k, index, target);
  (*params)[p] = saved - step;
  const std::vector<double> d = s407_residuals(model, data, params->data(), k, index, target);
  (*params)[p] = saved;
  if (form == "d3") {
    double us = 0.0, uc = 0.0, ds = 0.0, dc = 0.0;
    for (size_t i = 0; i < u.size(); ++i) {
      volatile double pu = u[i] * u[i];
      const double qu = pu;
      s407_neumaier(&us, &uc, qu);
      uc += std::fma(u[i], u[i], -qu);
      volatile double pd = d[i] * d[i];
      const double qd = pd;
      s407_neumaier(&ds, &dc, qd);
      dc += std::fma(d[i], d[i], -qd);
    }
    return ((us - ds) + (uc - dc)) / n / (2.0 * step);
  }
  if (form == "rd") {
    double rd = 0.0;
    for (size_t i = 0; i < u.size(); ++i) {
      rd += (u[i] - d[i]) * (u[i] + d[i]);
    }
    return rd / n / (2.0 * step);
  }
  fprintf(stderr, "S407_FORM %s: not case, d3 or rd\n", form.c_str());
  std::exit(3);
}

'''

ANCHOR = "difference_check_t check_differences(const dataset_t& data,"

OLD = '''    params[p] = saved + step;
    const double up = tuner_trace::error_range(
        model, data, params.data(), k, index, 0, index.size(), 1, target);
    params[p] = saved - step;
    const double down = tuner_trace::error_range(
        model, data, params.data(), k, index, 0, index.size(), 1, target);
    params[p] = saved;

    const double numeric = (up - down) / (2.0 * step);
'''

NEW = '''    (void)saved;
    const double numeric =
        s407_numeric(model, data, &params, k, index, target, p, step);
'''


def main():
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    tree, dest = Path(sys.argv[1]), Path(sys.argv[2])
    src = (tree / "adocs/data/S083_tuner_preconditions.cpp").read_text()
    for what, n in ((ANCHOR, src.count(ANCHOR)), (OLD, src.count(OLD))):
        if n != 1:
            print(f"S407-S083-FAILED: {what.splitlines()[0]!r} matches {n} times")
            return 1
    out = src.replace(ANCHOR, HELPER + ANCHOR).replace(OLD, NEW)
    out = out.replace("#include <cstring>\n", "#include <cstring>\n#include <cstdlib>\n", 1)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(out)
    print(f"S083 copy written: {dest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
