#!/usr/bin/env python3
"""S422: write a mutant into a scratch clone, never into a real checkout.

    S422_mutant.py <clone root> m1|m2|m3

  m1  central_difference() reverts to the difference before S422: error_range()
      on each side, the two double means differenced over 2 step
  m2  one rounded double mean per side: each side's squared residuals (each
      square rounded first) summed by Neumaier's compensated sum, rounded to
      one mean, the two means differenced (S407's D(i))
  m3  error_range() divides by count + 1 (tools/tuner_trace.hpp): an error the
      cases' differences no longer read, which mean_ulps() must

Each replaced text must match exactly once, or nothing is written and the exit
status is 1. The clone root must hold .git and lie under a .tuning directory.
"""

import sys
from pathlib import Path

CD_OLD = """  double sum = 0.0;
  for (size_t i = 0; i < u.size(); ++i) {
    sum += (u[i] - d[i]) * (u[i] + d[i]);
  }
  return sum / static_cast<double>(index.size()) / (2.0 * step);
}
"""

M1_NEW = """  (void)u;
  (void)d;
  (*params)[p] = saved + step;
  const double up = tuner_trace::error_range(
      model, data, params->data(), k, index, 0, index.size(), 1, target);
  (*params)[p] = saved - step;
  const double down = tuner_trace::error_range(
      model, data, params->data(), k, index, 0, index.size(), 1, target);
  (*params)[p] = saved;
  return (up - down) / (2.0 * step);
}
"""

M2_NEW = """  const auto mean = [](const std::vector<double>& r) {
    double s = 0.0;
    double c = 0.0;
    for (const double x : r) {
      volatile double rounded = x * x;
      const double q = rounded;
      const double t = s + q;
      c += (std::fabs(s) >= std::fabs(q)) ? (s - t) + q : (q - t) + s;
      s = t;
    }
    return (s + c) / static_cast<double>(r.size());
  };
  return (mean(u) - mean(d)) / (2.0 * step);
}
"""

M3_OLD = "  return total / static_cast<double>(count);\n"
M3_NEW = "  return total / static_cast<double>(count + 1);\n"


def main():
    if len(sys.argv) != 3 or sys.argv[2] not in ("m1", "m2", "m3"):
        raise SystemExit(__doc__)
    root, which = Path(sys.argv[1]).resolve(), sys.argv[2]
    if not (root / ".git").exists() or ".tuning" not in root.parts:
        print(f"S422-MUTANT-FAILED: {root} is not a scratch clone under .tuning")
        return 1
    if which == "m3":
        path, old, new = root / "tools/tuner_trace.hpp", M3_OLD, M3_NEW
    else:
        path, old = root / "tests/test_tuner_gradient.cpp", CD_OLD
        new = M1_NEW if which == "m1" else M2_NEW
    text = path.read_text()
    if text.count(old) != 1:
        print(f"S422-MUTANT-FAILED: {which}'s text matches {text.count(old)} times in {path}")
        return 1
    path.write_text(text.replace(old, new))
    print(f"S422 mutant {which} written into {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
