#!/usr/bin/env python3
"""S373's mutants: single-line breaks of tools/sprt_replay.py and
tools/sprt_sim.py that tests/test_sprt_tools.py must be observed red under.

    python3 adocs/data/S373_mutants.py            # every mutant
    python3 adocs/data/S373_mutants.py --only R05 # one

Nothing in the tree is touched: each mutant is applied to a copy of the two
tools in a temporary directory, and the test file is run against that copy
through S373_TOOLS (it imports tools/ledger.py from the tree, unmutated).
The unmutated copy runs first and must pass. A mutant is killed when the
test file exits non-zero (a timeout counts, as ctest would count it); its
failing cases are listed. Each mutant's text must occur exactly once in its
file, or the script stops: a mutant that no longer applies is a finding, not
a skip. The EQUIVALENT list's breaks are run and reported with their one-line
argument, and not counted. Prints `S373-MUTANTS-DONE killed/total` last, or
`S373-MUTANTS-FAILED` with the reason.
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TEST = os.path.join(ROOT, "tests", "test_sprt_tools.py")
FILES = ("sprt_replay.py", "sprt_sim.py")

R, S = "sprt_replay.py", "sprt_sim.py"
MUTANTS = [
    ("R01", R, "empty bins never bound x: the first version's bug",
     "                lo, lo_bin = edge, i\n",
     "                lo, lo_bin = (edge, i) if q[i] > 0.0 else (lo, lo_bin)\n"),
    ("R02", R, "the LLR's sign flipped",
     "            - log_likelihood(counts, mle(counts, elo0)[0]))\n",
     "            + log_likelihood(counts, mle(counts, elo0)[0]))\n"),
    ("R03", R, "the pentanomial's sqrt 2 dropped: the trinomial scale",
     "    return SQRT2 * nelo / C\n",
     "    return nelo / C\n"),
    ("R04", R, "Wald's two bounds swapped",
     "    return math.log(beta / (1.0 - alpha)), math.log((1.0 - beta) / alpha)\n",
     "    return math.log((1.0 - beta) / alpha), math.log(beta / (1.0 - alpha))\n"),
    ("R05", R, "a cut read before its game count, < for <=",
     "        reached = [value for games, value in path if games <= limit]\n",
     "        reached = [value for games, value in path if games < limit]\n"),
    ("R06", R, "a zero LLR read as H1, >= for >",
     '    return "H1" if value > 0.0 else "H0"\n',
     '    return "H1" if value >= 0.0 else "H0"\n'),
    ("R07", R, "the 2-SPRT's two statistics read the wrong way",
     '                return ("H1" if hit0 else "H0"), games, False\n',
     '                return ("H0" if hit0 else "H1"), games, False\n'),
    ("R08", R, "the 2-SPRT's horizon one block late, > for >=",
     "            if games >= horizon_games:\n",
     "            if games > horizon_games:\n"),
    ("R09", R, "a short log decided as no verdict instead of censored",
     "            return None, last_games, True\n        reached",
     "            return \"none\", last_games, False\n        reached"),
    ("R10", R, "a log's verdict read at the bound's wrong side",
     "    if value >= upper:\n",
     "    if value > upper + 0.01:\n"),
    ("S01", S, "the cap off by one pair",
     "                if wald_open and n >= wald_limit:\n",
     "                if wald_open and n >= wald_limit - 1:\n"),
    ("S02", S, "the seed not threaded",
     "    rng = random.Random(seed)\n    cum = cumulative(",
     "    rng = random.Random(SEED)\n    cum = cumulative("),
    ("S03", S, "the shift applied to the wrong tail",
     "    return sr.mle(list(base), nelo)[0]\n",
     "    return sr.mle(list(base), -nelo)[0]\n"),
    ("S04", S, "the screen without its envelope",
     "                if exact_every_pair or approx + env >= upper or approx - env <= lower:\n",
     "                if exact_every_pair or approx >= upper or approx <= lower:\n"),
    ("S05", S, "the 2-SPRT read every 20 pairs, not 10",
     "            if two_open and n % 10 == 0:\n",
     "            if two_open and n % 20 == 0:\n"),
    ("S06", S, "a crossing at the cap read as no verdict, < for <=",
     "    if wald_t is not None and wald_t <= cap_pairs:\n",
     "    if wald_t is not None and wald_t < cap_pairs:\n"),
    ("S07", S, "the 2-SPRT's decision in the simulation swapped",
     '                            two_decision = "H1" if hit0 else "H0"\n',
     '                            two_decision = "H0" if hit0 else "H1"\n'),
    ("S08", S, "the two-class form's second class weighted by the first's share",
     "                   + (1 - share) * normal_pdf(x, size, s * s))\n",
     "                   + share * normal_pdf(x, size, s * s))\n"),
    ("S09", S, "the mixture not deconvolved",
     "        density = (w * normal_pdf(x, m1, tau1 * tau1 + s * s)\n",
     "        density = (w * normal_pdf(x, m1, tau1 * tau1)\n"),
    ("S10", S, "a point mass past the grid's top put at its bottom",
     "            weights[-1] += mass\n",
     "            weights[0] += mass\n"),
    ("S11", S, "Elo per hour counting P(H1) without the effect",
     "        shipped += e_weights[j] * p\n",
     "        shipped += weights[j] * p\n"),
    ("S12", S, "a sign checkpoint read by the approximation alone",
     "                    if not exact_every_pair and approx > env:\n",
     "                    if not exact_every_pair and approx > 0.0:\n"),
    ("S13", S, "the cap's sign read at the wrong checkpoint",
     '        out["cap_sign"] = (signs[cap_pairs], sr.CAP_GAMES)\n',
     '        out["cap_sign"] = (signs[sr.CUTS[-1] // 2], sr.CAP_GAMES)\n'),
    # From here on, the fix round after the fast check: its X-numbered
    # survivors (S373_review.md in the coordinator's hand-back folder), each
    # with the case that now kills it, and further breaks of the same lines.
    ("R11", R, "X12: the {0, 5} filter widened to elo0 alone",
     '        if (blocks[0]["elo0"], blocks[0]["elo1"]) == (ELO0, ELO1):\n',
     '        if blocks[0]["elo0"] == ELO0:\n'),
    ("R12", R, "X13: the command line's default rate 2000",
     "    data, check_only, rate = DATA, False, RATE\n",
     "    data, check_only, rate = DATA, False, 2000.0\n"),
    ("R13", R, "the --rate flag read and dropped",
     "            rate = float(args.pop(0))\n",
     "            float(args.pop(0))\n"),
    ("S14", S, "X16: the A/A's counts reversed",
     "AA_COUNTS = (33, 118, 192, 122, 35)\n",
     "AA_COUNTS = (35, 122, 192, 118, 33)\n"),
    ("S15", S, "X18: P(H1)'s error over n, not sqrt n",
     '        "n": n, "p_h1": p, "se_p": math.sqrt(p * (1 - p) / n),\n',
     '        "n": n, "p_h1": p, "se_p": math.sqrt(p * (1 - p)) / n,\n'),
    ("S16", S, "X19: the paired difference's error without / (n - 1)",
     "    return diff, math.sqrt(max(0.0, second - diff * diff) / (n - 1))\n",
     "    return diff, math.sqrt(max(0.0, second - diff * diff))\n"),
    ("S17", S, "X22: the batch-means error is the sd, not the se",
     "    return math.sqrt(sum((v - mean) ** 2 for v in values) / (k - 1) / k)\n",
     "    return math.sqrt(sum((v - mean) ** 2 for v in values) / (k - 1))\n"),
    ("S18", S, "X23: a hat weight below the grid put on its second point",
     "            weights[0] += w\n",
     "            weights[1] += w\n"),
    ("S19", S, "a hat weight above the grid put on its first point",
     "            weights[-1] += w\n",
     "            weights[0] += w\n"),
    ("S20", S, "X24: form A's shipped weight uses share",
     "              point_weights(grid, [(0.0, 0.0), (size, (1 - share) * size)]),\n",
     "              point_weights(grid, [(0.0, 0.0), (size, share * size)]),\n"),
    ("S21", S, "X25: a crossing at a cut's checkpoint read as a sign, < for <=",
     "        if wald_t is not None and wald_t <= pairs:\n",
     "        if wald_t is not None and wald_t < pairs:\n"),
    ("S22", S, "X26: the half-width not divided by 1.96",
     "    return [(nelo, half / 1.96) for _, nelo, half in rows]\n",
     "    return [(nelo, half) for _, nelo, half in rows]\n"),
    ("S23", S, "X27: the prior's row filter widened to elo0 alone",
     "        if (elo0, elo1) != (sr.ELO0, sr.ELO1):\n",
     "        if elo0 != sr.ELO0:\n"),
    ("S24", S, "X28: the simulation's 2-SPRT horizon one check late, > for >=",
     "                at_horizon = n >= horizon\n",
     "                at_horizon = n > horizon\n"),
    ("S25", S, "X29: the uncapped Wald capped too",
     "    wald_limit = SAFETY_PAIRS if uncapped else cap_pairs\n",
     "    wald_limit = cap_pairs\n"),
    ("S26", S, "X32: the frontier's P(H1) tie dominates no more, < for <=",
     "    return [not any(q0 <= p0 and qh >= eh and (q0, qh) != (p0, eh)\n",
     "    return [not any(q0 < p0 and qh >= eh and (q0, qh) != (p0, eh)\n"),
    ("S27", S, "the frontier's nElo-per-hour tie dominates no more, > for >=",
     "    return [not any(q0 <= p0 and qh >= eh and (q0, qh) != (p0, eh)\n",
     "    return [not any(q0 <= p0 and qh > eh and (q0, qh) != (p0, eh)\n"),
    ("S28", S, "equal frontier points dominate each other",
     "    return [not any(q0 <= p0 and qh >= eh and (q0, qh) != (p0, eh)\n",
     "    return [not any(q0 <= p0 and qh >= eh\n"),
    ("S29", S, "X33: the mixture keeps its worst start",
     "        if best is None or value < best[1]:\n            best = (theta, value)\n"
     "    w, m1, m2",
     "        if best is None or value > best[1]:\n            best = (theta, value)\n"
     "    w, m1, m2"),
    ("S30", S, "the two-class form keeps its worst start",
     "        if best is None or value < best[1]:\n            best = (theta, value)\n"
     "    return (logistic",
     "        if best is None or value > best[1]:\n            best = (theta, value)\n"
     "    return (logistic"),
    ("S31", S, "form A's zero class given no Elo weight",
     "              point_weights(grid, [(0.0, share * elo_value(0.0)),\n",
     "              point_weights(grid, [(0.0, 0.0),\n"),
    ("S32", S, "form B's e P(e) list without its e",
     "              hat_weights(grid, density_b, lambda e: e, lo=lo, hi=hi),\n",
     "              hat_weights(grid, density_b, lo=lo, hi=hi),\n"),
    ("S33", S, "form B's Elo list read with nElo",
     "              hat_weights(grid, density_b, elo_value, lo=lo, hi=hi)),\n",
     "              hat_weights(grid, density_b, lambda e: e, lo=lo, hi=hi)),\n"),
    ("S34", S, "the mesh not widened for the second component",
     "            max(700.0, m1 + 12 * tau1, m2 + 12 * tau2))\n",
     "            max(700.0, m1 + 12 * tau1))\n"),
    ("S35", S, "the mesh's lower end not widened for the first component",
     "    return (min(-400.0, m1 - 12 * tau1, m2 - 12 * tau2),\n",
     "    return (min(-400.0, m2 - 12 * tau2),\n"),
    ("S36", S, "logistic Elo held flat past the grid's top",
     "            return e * elo_at(grid[-1]) / grid[-1]\n",
     "            return elo_at(grid[-1])\n"),
    ("S37", S, "logistic Elo past the grid's bottom scaled by the top",
     "            return e * elo_at(grid[0]) / grid[0]\n",
     "            return e * elo_at(grid[-1]) / grid[-1]\n"),
    ("S38", S, "games saved: its error without / (n - 1)",
     '        "se_d_games": math.sqrt(max(0.0, row[8] / n - d_mean * d_mean) / (n - 1)),\n',
     '        "se_d_games": math.sqrt(max(0.0, row[8] / n - d_mean * d_mean)),\n'),
    ("S39", S, "form B's mass: the second component weighted by w",
     "            + (1 - w) * (normal_cdf(hi, m2, tau2) - normal_cdf(lo, m2, tau2)))\n",
     "            + w * (normal_cdf(hi, m2, tau2) - normal_cdf(lo, m2, tau2)))\n"),
    ("S40", S, "form B's density: the second component weighted by w",
     "        return w * normal_pdf(e, m1, tau1 * tau1) + (1 - w) * normal_pdf(e, m2, tau2 * tau2)\n",
     "        return w * normal_pdf(e, m1, tau1 * tau1) + w * normal_pdf(e, m2, tau2 * tau2)\n"),
    # The second fast check's N1 to N3, in the helpers v2 added, and the same
    # class swept line by line: a component's parameter where the other's
    # is due, each side of each component's reach, w against 1 - w, and the
    # mesh each of form B's lists runs over. Then the first fast check's X31.
    ("S41", S, "N1: form B's density: the second component's variance read as its sd",
     "        return w * normal_pdf(e, m1, tau1 * tau1) + (1 - w) * normal_pdf(e, m2, tau2 * tau2)\n",
     "        return w * normal_pdf(e, m1, tau1 * tau1) + (1 - w) * normal_pdf(e, m2, tau2)\n"),
    ("S42", S, "form B's density: the first component's variance read as its sd",
     "        return w * normal_pdf(e, m1, tau1 * tau1) + (1 - w) * normal_pdf(e, m2, tau2 * tau2)\n",
     "        return w * normal_pdf(e, m1, tau1) + (1 - w) * normal_pdf(e, m2, tau2 * tau2)\n"),
    ("S43", S, "form B's density: the first component's spread from the second",
     "        return w * normal_pdf(e, m1, tau1 * tau1) + (1 - w) * normal_pdf(e, m2, tau2 * tau2)\n",
     "        return w * normal_pdf(e, m1, tau2 * tau2) + (1 - w) * normal_pdf(e, m2, tau2 * tau2)\n"),
    ("S44", S, "form B's density: the second component's spread from the first",
     "        return w * normal_pdf(e, m1, tau1 * tau1) + (1 - w) * normal_pdf(e, m2, tau2 * tau2)\n",
     "        return w * normal_pdf(e, m1, tau1 * tau1) + (1 - w) * normal_pdf(e, m2, tau1 * tau1)\n"),
    ("S45", S, "form B's density: the first component's mean from the second",
     "        return w * normal_pdf(e, m1, tau1 * tau1) + (1 - w) * normal_pdf(e, m2, tau2 * tau2)\n",
     "        return w * normal_pdf(e, m2, tau1 * tau1) + (1 - w) * normal_pdf(e, m2, tau2 * tau2)\n"),
    ("S46", S, "form B's density: the second component's mean from the first",
     "        return w * normal_pdf(e, m1, tau1 * tau1) + (1 - w) * normal_pdf(e, m2, tau2 * tau2)\n",
     "        return w * normal_pdf(e, m1, tau1 * tau1) + (1 - w) * normal_pdf(e, m1, tau2 * tau2)\n"),
    ("S47", S, "form B's density: the first component weighted by 1 - w",
     "        return w * normal_pdf(e, m1, tau1 * tau1) + (1 - w) * normal_pdf(e, m2, tau2 * tau2)\n",
     "        return (1 - w) * normal_pdf(e, m1, tau1 * tau1) + (1 - w) * normal_pdf(e, m2, tau2 * tau2)\n"),
    ("S48", S, "N2: form B's mass: the first component's upper cdf with tau2",
     "    return (w * (normal_cdf(hi, m1, tau1) - normal_cdf(lo, m1, tau1))\n",
     "    return (w * (normal_cdf(hi, m1, tau2) - normal_cdf(lo, m1, tau1))\n"),
    ("S49", S, "form B's mass: the first component's lower cdf with tau2",
     "    return (w * (normal_cdf(hi, m1, tau1) - normal_cdf(lo, m1, tau1))\n",
     "    return (w * (normal_cdf(hi, m1, tau1) - normal_cdf(lo, m1, tau2))\n"),
    ("S50", S, "form B's mass: the second component's upper cdf with tau1",
     "            + (1 - w) * (normal_cdf(hi, m2, tau2) - normal_cdf(lo, m2, tau2)))\n",
     "            + (1 - w) * (normal_cdf(hi, m2, tau1) - normal_cdf(lo, m2, tau2)))\n"),
    ("S51", S, "form B's mass: the second component's lower cdf with tau1",
     "            + (1 - w) * (normal_cdf(hi, m2, tau2) - normal_cdf(lo, m2, tau2)))\n",
     "            + (1 - w) * (normal_cdf(hi, m2, tau2) - normal_cdf(lo, m2, tau1)))\n"),
    ("S52", S, "form B's mass: the first component centred on m2",
     "    return (w * (normal_cdf(hi, m1, tau1) - normal_cdf(lo, m1, tau1))\n",
     "    return (w * (normal_cdf(hi, m2, tau1) - normal_cdf(lo, m2, tau1))\n"),
    ("S53", S, "form B's mass: the second component centred on m1",
     "            + (1 - w) * (normal_cdf(hi, m2, tau2) - normal_cdf(lo, m2, tau2)))\n",
     "            + (1 - w) * (normal_cdf(hi, m1, tau2) - normal_cdf(lo, m1, tau2)))\n"),
    ("S54", S, "form B's mass: the first component weighted by 1 - w",
     "    return (w * (normal_cdf(hi, m1, tau1) - normal_cdf(lo, m1, tau1))\n",
     "    return ((1 - w) * (normal_cdf(hi, m1, tau1) - normal_cdf(lo, m1, tau1))\n"),
    ("S55", S, "N3: the mesh's lower reach of the second component with tau1",
     "    return (min(-400.0, m1 - 12 * tau1, m2 - 12 * tau2),\n",
     "    return (min(-400.0, m1 - 12 * tau1, m2 - 12 * tau1),\n"),
    ("S56", S, "the mesh's lower reach of the first component with tau2",
     "    return (min(-400.0, m1 - 12 * tau1, m2 - 12 * tau2),\n",
     "    return (min(-400.0, m1 - 12 * tau2, m2 - 12 * tau2),\n"),
    ("S57", S, "the mesh's upper reach of the first component with tau2",
     "            max(700.0, m1 + 12 * tau1, m2 + 12 * tau2))\n",
     "            max(700.0, m1 + 12 * tau2, m2 + 12 * tau2))\n"),
    ("S58", S, "the mesh's upper reach of the second component with tau1",
     "            max(700.0, m1 + 12 * tau1, m2 + 12 * tau2))\n",
     "            max(700.0, m1 + 12 * tau1, m2 + 12 * tau1))\n"),
    ("S59", S, "the mesh's lower end not widened for the second component",
     "    return (min(-400.0, m1 - 12 * tau1, m2 - 12 * tau2),\n",
     "    return (min(-400.0, m1 - 12 * tau1),\n"),
    ("S60", S, "the mesh's upper end not widened for the first component",
     "            max(700.0, m1 + 12 * tau1, m2 + 12 * tau2))\n",
     "            max(700.0, m2 + 12 * tau2))\n"),
    ("S61", S, "the mesh's lower reach of the first component from m2",
     "    return (min(-400.0, m1 - 12 * tau1, m2 - 12 * tau2),\n",
     "    return (min(-400.0, m2 - 12 * tau1, m2 - 12 * tau2),\n"),
    ("S62", S, "the mesh's upper reach of the second component from m1",
     "            max(700.0, m1 + 12 * tau1, m2 + 12 * tau2))\n",
     "            max(700.0, m1 + 12 * tau1, m1 + 12 * tau2))\n"),
    ("S63", S, "form B's P(e) list on the default mesh",
     "        \"B\": (hat_weights(grid, density_b, lo=lo, hi=hi),\n",
     "        \"B\": (hat_weights(grid, density_b),\n"),
    ("S64", S, "form B's e P(e) list on the default mesh",
     "              hat_weights(grid, density_b, lambda e: e, lo=lo, hi=hi),\n",
     "              hat_weights(grid, density_b, lambda e: e),\n"),
    ("S65", S, "form B's Elo list on the default mesh",
     "              hat_weights(grid, density_b, elo_value, lo=lo, hi=hi)),\n",
     "              hat_weights(grid, density_b, elo_value)),\n"),
    ("S66", S, "form A's two classes' shares swapped",
     "        \"A\": (point_weights(grid, [(0.0, share), (size, 1 - share)]),\n",
     "        \"A\": (point_weights(grid, [(0.0, 1 - share), (size, share)]),\n"),
    ("S67", S, "form A's effect class weighted by share in the Elo list",
     "                                   (size, (1 - share) * elo_value(size))])),\n",
     "                                   (size, share * elo_value(size))])),\n"),
    ("S68", S, "X31: the screen's variance with n - 1 (moves the self-check lines)",
     "            var = s2 / (16.0 * n) - mean * mean\n",
     "            var = (s2 / (16.0 * n) - mean * mean) * n / max(n - 1, 1)\n"),
]

# Breaks no test can see, each argued in one line. They are run and
# reported, and not counted: a kill here is welcome, a survival expected.
EQUIVALENT = [
    ("E01", R, "X09: a cut's own game count read by the reached-block branch, < for <=",
     "        if last_games <= limit:\n",
     "        if last_games < limit:\n",
     "a log ending exactly at the cut with a verdict has its last LLR past a bound, "
     "whose sign is that verdict, at the same games; without one both branches read "
     "the sign of the same last block"),
]


def run_tests(tools_dir):
    env = dict(os.environ, S373_TOOLS=tools_dir)
    try:
        done = subprocess.run([sys.executable, TEST], env=env, cwd=ROOT,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              universal_newlines=True, timeout=120)
    except subprocess.TimeoutExpired:
        return None, ["timeout"]
    failing = re.findall(r"^(?:FAIL|ERROR): (\w+) \(", done.stdout, re.M)
    return done.returncode, failing


def main(argv):
    only = None
    if len(argv) == 3 and argv[1] == "--only":
        only = argv[2]
    elif len(argv) != 1:
        print("S373-MUTANTS-FAILED usage: S373_mutants.py [--only ID]")
        return 2
    work = tempfile.mkdtemp(prefix="s373_mutants_")
    try:
        for name in FILES:
            shutil.copy(os.path.join(ROOT, "tools", name), work)
        code, failing = run_tests(work)
        if code != 0:
            print("S373-MUTANTS-FAILED the unmutated copy is red: %s" % failing)
            return 1
        print("baseline: the unmutated copy passes")
        killed = total = 0
        for entry in MUTANTS + EQUIVALENT:
            mid, name, what, old, new = entry[:5]
            if only and mid != only:
                continue
            path = os.path.join(work, name)
            shutil.copy(os.path.join(ROOT, "tools", name), path)
            text = open(path).read()
            if text.count(old) != 1:
                print("S373-MUTANTS-FAILED %s does not apply: its text occurs %d "
                      "times in %s" % (mid, text.count(old), name))
                return 1
            with open(path, "w") as handle:
                handle.write(text.replace(old, new))
            code, failing = run_tests(work)
            shutil.copy(os.path.join(ROOT, "tools", name), path)
            dead = code != 0
            if len(entry) == 6:
                print("%s %-8s %-62s %s; equivalent: %s"
                      % (mid, "killed" if dead else "survived", what,
                         ", ".join(failing) if failing else "-", entry[5]))
                continue
            total += 1
            killed += 1 if dead else 0
            print("%s %-8s %-62s %s" % (mid, "killed" if dead else "SURVIVED", what,
                                        ", ".join(failing) if failing else "-"))
        print("S373-MUTANTS-DONE %d/%d" % (killed, total))
        return 0 if killed == total else 1
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
