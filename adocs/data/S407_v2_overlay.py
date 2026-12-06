#!/usr/bin/env python3
"""S407 v2: a scratch copy of a tree's tools/ with named edits applied to
tools/tuner_trace.hpp, for a test unit compiled against it instead.

    S407_v2_overlay.py <tree> <dest> [edit ...]

Copies <tree>/tools to <dest>/tools and applies each named edit to the copy's
tuner_trace.hpp. <dest> must be scratch (never under src/, tests/, tools/ or
cmake/; tools/gate.sh refuses untracked files there). Every edit replaces an
exact source string inside one function's text and must match exactly the
number of times it names, or nothing is written and the exit status is 1.
No edit changes what a statement computes, only how it may be compiled:

  fma    error_range()'s sum written as std::fma(diff, diff, sum): one
         rounding per row in every build, as a fusing build already does
  unf    error_range()'s square kept rounded before the add: two roundings
         per row in every build, as GCC at -O0 does
  s1     smooth()'s linear sums (material, each site's mg and eg) unfused
  s2     group_sums()'s two per-side sums unfused
  s3     a group's score (its halves' taper weights and its sign) unfused
  s4     the stage-two and score tapers unfused
  s5     S124's factor term unfused
  g      gradient()'s own products unfused (the score it calls is s1 to s5)

"Unfused" is a product passed through s407_rounded(), an empty asm statement
that forces the product into a register before the add sees it (x86-64
GCC and clang; "+x" is an SSE register), so no multiply-add can be formed
with it; nothing else about the code changes. Prints one line per edit.
"""

import shutil
import sys
from pathlib import Path

HELPER = (
    "// S407 scratch: the product is rounded to double before any add sees it,\n"
    "// so no multiply-add is formed with it. Not in any tree.\n"
    "inline double s407_rounded(double v)\n"
    "{\n"
    '  __asm__("" : "+x"(v));\n'
    "  return v;\n"
    "}\n\n"
)

GROUP_SUMS = ("inline group_sums_t group_sums(", "struct smooth_t")
SMOOTH = ("inline smooth_t smooth(", "inline double score(const model_t& model,")
ERROR_RANGE = ("inline double error_range(const model_t& model,",
               "inline double error_range(const dataset_t& data,")
GRADIENT = ("inline void gradient(const model_t& model,",
            "inline void gradient(const dataset_t& data,")

R = "s407_rounded"

EDITS = {
    "fma": [(ERROR_RANGE, "        sum += diff * diff;",
             "        sum = std::fma(diff, diff, sum);", 1)],
    "unf": [(ERROR_RANGE, "        sum += diff * diff;",
             f"        sum += {R}(diff * diff);", 1)],
    "s1": [
        (SMOOTH, "material += e.coef * p[f.mg];",
         f"material += {R}(e.coef * p[f.mg]);", 1),
        (SMOOTH, "mg[f.site] += e.coef * p[f.mg];",
         f"mg[f.site] += {R}(e.coef * p[f.mg]);", 1),
        (SMOOTH, "eg[f.site] += e.coef * p[f.eg];",
         f"eg[f.site] += {R}(e.coef * p[f.eg]);", 1),
    ],
    "s2": [
        (GROUP_SUMS, "sums.mg[e.side] += e.coef * p[in.first];",
         f"sums.mg[e.side] += {R}(e.coef * p[in.first]);", 1),
        (GROUP_SUMS, "sums.eg[e.side] += e.coef * p[in.second];",
         f"sums.eg[e.side] += {R}(e.coef * p[in.second]);", 1),
    ],
    "s3": [
        (SMOOTH,
         "return group.sign * (half_mg * mg_weight + half_eg * eg_weight);",
         f"return {R}(group.sign * ({R}(half_mg * mg_weight) + "
         f"{R}(half_eg * eg_weight)));", 1),
    ],
    "s4": [
        (SMOOTH, "(mg[SITE_MOBILITY] + mg[SITE_KING_SAFETY]) * mg_weight",
         f"{R}((mg[SITE_MOBILITY] + mg[SITE_KING_SAFETY]) * mg_weight)", 1),
        (SMOOTH, "(eg[SITE_MOBILITY] + eg[SITE_KING_SAFETY]) * eg_weight",
         f"{R}((eg[SITE_MOBILITY] + eg[SITE_KING_SAFETY]) * eg_weight)", 1),
        (SMOOTH, "(mg[SITE_POSITIONAL] + mg[SITE_TEMPO]) * mg_weight",
         f"{R}((mg[SITE_POSITIONAL] + mg[SITE_TEMPO]) * mg_weight)", 1),
        (SMOOTH, "(eg[SITE_POSITIONAL] + eg[SITE_TEMPO]) * eg_weight",
         f"{R}((eg[SITE_POSITIONAL] + eg[SITE_TEMPO]) * eg_weight)", 1),
    ],
    "s5": [
        (SMOOTH,
         "out.score += (f / ENDGAME_SCALE_ONE - 1.0) * out.e1 * eg_weight;",
         f"out.score += {R}((f / ENDGAME_SCALE_ONE - 1.0) * out.e1 * eg_weight);",
         1),
    ],
    "g": [
        (GRADIENT, "1.0 + (ratio - 1.0) * eg_weight;",
         f"1.0 + {R}((ratio - 1.0) * eg_weight);", 1),
        (GRADIENT, "grad[f.mg] += c * material_weight;",
         f"grad[f.mg] += {R}(c * material_weight);", 1),
        (GRADIENT, "grad[f.mg] += c * mg_weight;",
         f"grad[f.mg] += {R}(c * mg_weight);", 1),
        (GRADIENT,
         "c * eg_weight * ((f.site == SITE_POSITIONAL) ? ratio : 1.0);",
         f"{R}(c * eg_weight * ((f.site == SITE_POSITIONAL) ? ratio : 1.0));",
         1),
        (GRADIENT, "grad[in.first] += c * mg_weight * slope_mg[e.side];",
         f"grad[in.first] += {R}(c * mg_weight * slope_mg[e.side]);", 1),
        (GRADIENT, "grad[in.second] += c * eg_weight * slope_eg[e.side];",
         f"grad[in.second] += {R}(c * eg_weight * slope_eg[e.side]);", 1),
    ],
}


def region(text, marks):
    """The function's text: from its one definition to the next marker."""
    if text.count(marks[0]) != 1:
        raise SystemExit(f"S407-OVERLAY-FAILED: {marks[0]!r} is not unique")
    start = text.find(marks[0])
    end = text.find(marks[1], start + 1)
    if end < 0:
        raise SystemExit(f"S407-OVERLAY-FAILED: no {marks[1]!r} after {marks[0]!r}")
    return start, end


def main():
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    tree, dest = Path(sys.argv[1]), Path(sys.argv[2])
    names = sys.argv[3:]
    for n in names:
        if n not in EDITS:
            raise SystemExit(f"S407-OVERLAY-FAILED: no edit {n!r}")
    header = tree / "tools" / "tuner_trace.hpp"
    text = header.read_text()
    lines = []
    for n in names:
        for marks, old, new, count in EDITS[n]:
            start, end = region(text, marks)
            body = text[start:end]
            found = body.count(old)
            if found != count:
                raise SystemExit(f"S407-OVERLAY-FAILED: {n}: {old!r} found {found} "
                                 f"times in {marks[0]!r}, expected {count}")
            text = text[:start] + body.replace(old, new) + text[end:]
            lines.append(f"edit {n}: {old!r} -> {new!r} in {marks[0]!r}")
    if any(n != "fma" for n in names):
        anchor = "inline group_sums_t group_sums("
        at = text.find("// A group's two per-side sums")
        if at < 0 or at > text.find(anchor):
            raise SystemExit("S407-OVERLAY-FAILED: no place for the helper")
        text = text[:at] + HELPER + text[at:]
    out = dest / "tools"
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(tree / "tools", out)
    (out / "tuner_trace.hpp").write_text(text)
    for line in lines:
        print(line)
    print(f"overlay {out} edits {','.join(names) or 'none'}")


if __name__ == "__main__":
    main()
