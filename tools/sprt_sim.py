#!/usr/bin/env python3
"""The SPRT's stopping rules, simulated on the latest A/A's pentanomial. S373.

    python3 tools/sprt_sim.py                    # the whole reading
    python3 tools/sprt_sim.py --calibrate-2sprt  # re-derive the 2-SPRT's A
    python3 tools/sprt_sim.py --paths N --grid-paths M --jobs J --seed S

Standard-library Python; `tools/sprt_replay.py` supplies the LLR, the rules'
constants and the 2-SPRT's boundary. Deterministic: every batch of paths is
drawn from its own `random.Random` seeded from --seed, the truth's index and
the batch's index, and the batches are summed in a fixed order, so the output
is the same for any --jobs. Nothing leaves the machine and nothing is played.

THE MODEL. Each game pair is drawn independently from a pentanomial
distribution over the candidate's pair score {0, 1/4, 1/2, 3/4, 1}. At a true
effect of e nElo the distribution is the maximum-likelihood distribution with
nElo exactly e given the latest A/A's counts (AA_COUNTS, from
`adocs/data/S124_aa_20261112.txt`): the same constrained maximum the GSPRT
fits under each hypothesis (`sprt_replay.mle`), so the shift moves mass
between the A/A's own bins the way the test's own model does, and e = 0 is the
A/A with its +2.78 Elo removed. The table prints each shifted distribution
with its nElo, logistic Elo and draw share.

THE RULES are `sprt_replay.RULES` and, as a check, `wald_nocap`: Wald's test
with no cap at all. fastchess checks its bounds after every completed pair --
a run's last block lands between the 20-game reports, which is how the logs
show it -- so the Wald rules are checked at every pair. The 2-SPRT is a rule
computed outside fastchess on its printed pentanomial, so it is checked every
10 pairs, the report's cadence. Each path is drawn once and every rule is read
off the same pairs (common random numbers), so a difference between two rules
is measured more tightly than either rule alone, and its error is printed.

THE LLR ON A PATH, exactly and cheaply. The exact GSPRT LLR costs two
constrained maxima. Its normal approximation, n (t1 - t0)(that - (t0 + t1)/2)
with that = (mean - 1/2) / sd over the n pairs so far, costs a square root.
At each check the approximation is taken first; the exact LLR is computed
whenever the approximation is within ENVELOPE of a bound (or, for a sign, of
zero), so every decision is the exact LLR's. ENVELOPE = |approx| (|that| +
0.02) + 1 / n + 0.01 was set from the approximation's measured error over
sampled count vectors at -40 to +200 nElo, where the error never passed 0.37
of its first two terms; the 0.01 floor is for an LLR near zero at large n,
where those two terms shrink faster than the error does;
every exact evaluation records its own error against the envelope, the
largest ratio is printed, and the run fails if it passes ENVELOPE_GUARD.
`tests/test_sprt_tools.py` holds the screened path to the brute-force
exact path pair by pair.

THE PRIOR (S373 accept (4), choice (b), written in the step file before any
rule's figure under it was printed). The `{0, 5}` rows of `tools/ledger.py`'s
ledger, each an nElo estimate x_i with its printed 95 % half-width h_i, s_i =
h_i / 1.96. Reading: form B, a two-component normal mixture over true effects,
deconvolved, x_i ~ w N(m1, tau1^2 + s_i^2) + (1 - w) N(m2, tau2^2 + s_i^2),
fitted by maximum marginal likelihood. Sensitivity: form A, the two-class
form, a share pi at exactly 0 and the rest at one size d, x_i ~ pi N(0, s_i^2)
+ (1 - pi) N(d, s_i^2). Each row's likelihood is the fixed-sample one: a
stopping rule that depends only on the data leaves the likelihood of the
true effect unchanged, so fitting by marginal likelihood over every run, H1,
H0 and no verdict alike, needs no correction for the upward bias DEC-063
names in the stopping estimate read alone. The rules' P(H1) and mean games
are simulated on GRID and interpolated linearly between its points, flat
beyond its ends. GRID stops at +200 because the shifted A/A has no
constrained maximum past about +250 nElo; for the same reason logistic Elo
past either end is taken in proportion to nElo at the nearer end, and the
prior's mass out there is printed. Each rule's expected summed true Elo
shipped per machine-hour is RATE x E[e 1{H1}] / E[games] under the prior, in
nElo and in the model's logistic Elo. Errors are batch means over BATCHES
independent batches, paired across rules.

THE 2-SPRT'S BOUNDARY (--calibrate-2sprt). In the normal model, per pair in
units of the pair score's standard deviation, the 2-SPRT at e* = 2.5 checks
L0 = delta S + n delta^2 / 2 against A for H1 and L1 = -delta S + n delta^2 / 2
for H0, S the centred sum and delta = t(2.5) - t(0), every 10 pairs. A is
found by bisection so that P(H1) at e = 0 is ALPHA; the model is symmetric,
so P(H0) at e = 5 is BETA at the same A. Each calibration path is walked until
max(L0, L1) passes the bracket's top and its records are kept, so the decision
at any A in the bracket is read off one draw of the paths.
"""

import math
import multiprocessing
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sprt_replay as sr  # noqa: E402  (after the path is set)

# GOLDEN: the A/A's pentanomial, read from AA_FILE's line 18 ("pentanomial
# [33, 118, 192, 122, 35]"); re-derive with
#     grep -n -o 'pentanomial \[[0-9, ]*\]' adocs/data/S124_aa_20261112.txt
# The file is evidence and is never rewritten, so this never moves;
# tests/test_sprt_tools.py reads the file and holds the two equal.
AA_COUNTS = (33, 118, 192, 122, 35)
AA_FILE = "adocs/data/S124_aa_20261112.txt"

NAMED = (-2.5, 0.0, 2.5, 5.0)
GRID = (-60.0, -40.0, -30.0, -20.0, -15.0, -10.0, -7.5, -5.0, -2.5, 0.0, 1.25,
        2.5, 3.75, 5.0, 6.25, 7.5, 10.0, 12.5, 15.0, 20.0, 25.0, 30.0, 40.0,
        50.0, 60.0, 80.0, 100.0, 120.0, 160.0, 200.0)
FRONTIER_CUTS = (8000, 24000, 28000, 32000, 36000)
BATCHES = 10
SEED = 20261206
PATHS_NAMED = 20000
PATHS_GRID = 4000
JOBS = 4
SAFETY_PAIRS = 1000000      # an uncapped Wald path past this is counted, not run on

ENVELOPE_GUARD = 0.8
OUTCOMES = (0, 1, 2, 3, 4)  # 4 x the pair score
DRAW_BLOCK = 1000


def envelope(approx, that, n):
    return abs(approx) * (abs(that) + 0.02) + 1.0 / n + 0.01


def distribution_at(nelo, base=AA_COUNTS):
    return sr.mle(list(base), nelo)[0]


def logistic_elo(p):
    mu = sum(p[i] * sr.SCORES[i] for i in range(5))
    return -400.0 * math.log10(1.0 / mu - 1.0)


def model_nelo(p):
    mu = sum(p[i] * sr.SCORES[i] for i in range(5))
    sd = math.sqrt(sum(p[i] * (sr.SCORES[i] - mu) ** 2 for i in range(5)))
    return sr.C * (mu - 0.5) / (sr.SQRT2 * sd)


def cumulative(p):
    out, total = [], 0.0
    for value in p:
        total += value
        out.append(total)
    out[-1] = 1.0
    return out


# --- one path ------------------------------------------------------------------

def sign_checkpoints():
    """The pairs at which a path still inside Wald's bounds has its sign
    read: every cut's and the cap's."""
    return sorted(set([games // 2 for games in sr.CUTS + FRONTIER_CUTS]
                      + [sr.CAP_GAMES // 2]))


def simulate_path(rng, cum, uncapped, two_sprt=True, stats=None, exact_every_pair=False):
    """Draw pairs until every rule on the path has decided.

    Returns (wald_t, wald_decision, signs, two_t, two_decision): the pair at
    which the exact Wald LLR first leaves its bounds (None if not by the
    cap, or by SAFETY_PAIRS when uncapped), the sign decision at each
    checkpoint the path reached still inside the bounds, and the 2-SPRT's
    stopping pair and decision. `stats` collects the screen's self-check.
    `exact_every_pair` computes the exact LLR at every check instead of
    screening, for the test that holds the two equal."""
    lower, upper = sr.wald_bounds()
    t0, t1, ts = sr.t_of(sr.ELO0), sr.t_of(sr.ELO1), sr.t_of(sr.E_STAR)
    dw, mw = t1 - t0, 0.5 * (t0 + t1)
    d0, m0 = ts - t0, 0.5 * (t0 + ts)
    d1, m1 = ts - t1, 0.5 * (t1 + ts)
    a2 = sr.TWO_SPRT_A
    horizon = sr.TWO_SPRT_HORIZON_PAIRS
    checkpoints = sign_checkpoints()
    cap_pairs = sr.CAP_GAMES // 2
    wald_limit = SAFETY_PAIRS if uncapped else cap_pairs
    counts = [0, 0, 0, 0, 0]
    n = s1 = s2 = 0
    wald_open, two_open = True, two_sprt
    wald_t = wald_decision = two_t = two_decision = None
    signs = {}
    next_index = 0
    next_check = checkpoints[0]
    worst = 0.0
    sqrt = math.sqrt
    while wald_open or two_open:
        for o in rng.choices(OUTCOMES, cum_weights=cum, k=DRAW_BLOCK):
            n += 1
            counts[o] += 1
            s1 += o
            s2 += o * o
            mean = s1 / (4.0 * n)
            var = s2 / (16.0 * n) - mean * mean
            if var > 1e-12:
                that = (mean - 0.5) / sqrt(var)
            else:
                that = None
            if wald_open:
                if that is None:
                    approx, env = 0.0, math.inf
                else:
                    approx = n * dw * (that - mw)
                    env = envelope(approx, that, n)
                if exact_every_pair or approx + env >= upper or approx - env <= lower:
                    exact = sr.llr(counts)
                    if that is not None and not exact_every_pair:
                        worst = max(worst, abs(exact - approx) / env)
                    if exact >= upper:
                        wald_open, wald_t, wald_decision = False, n, "H1"
                    elif exact <= lower:
                        wald_open, wald_t, wald_decision = False, n, "H0"
                if wald_open and n == next_check:
                    if not exact_every_pair and approx > env:
                        signs[n] = "H1"
                    elif not exact_every_pair and approx < -env:
                        signs[n] = "H0"
                    else:
                        signs[n] = sr.sign_decision(sr.llr(counts))
                    next_index += 1
                    next_check = (checkpoints[next_index]
                                  if next_index < len(checkpoints) else None)
                if wald_open and n >= wald_limit:
                    wald_open = False
            if two_open and n % 10 == 0:
                at_horizon = n >= horizon
                if that is None:
                    near = True
                    l0 = l1 = 0.0
                    e0 = e1 = math.inf
                else:
                    l0 = n * d0 * (that - m0)
                    l1 = n * d1 * (that - m1)
                    e0 = envelope(l0, that, n)
                    e1 = envelope(l1, that, n)
                    near = l0 + e0 >= a2 or l1 + e1 >= a2
                if exact_every_pair or at_horizon or near:
                    star0, star1 = sr.two_sprt_llrs(counts)
                    if that is not None and not exact_every_pair:
                        worst = max(worst, abs(star0 - l0) / e0,
                                    abs(star1 - l1) / e1)
                    hit0, hit1 = star0 >= a2, star1 >= a2
                    if hit0 or hit1 or at_horizon:
                        two_open, two_t = False, n
                        if hit0 and hit1 or not (hit0 or hit1):
                            two_decision = sr.sign_decision(star0 - star1)
                        else:
                            two_decision = "H1" if hit0 else "H0"
            if not (wald_open or two_open):
                break
    if stats is not None:
        stats["worst"] = max(stats.get("worst", 0.0), worst)
    return wald_t, wald_decision, signs, two_t, two_decision


def rule_outcomes(path, uncapped):
    """Each rule's (decision, games) on one path."""
    wald_t, wald_decision, signs, two_t, two_decision = path
    cap_pairs = sr.CAP_GAMES // 2
    out = {}
    if wald_t is not None and wald_t <= cap_pairs:
        out["today"] = (wald_decision, 2 * wald_t)
        out["cap_sign"] = (wald_decision, 2 * wald_t)
    else:
        out["today"] = ("none", sr.CAP_GAMES)
        out["cap_sign"] = (signs[cap_pairs], sr.CAP_GAMES)
    for games in sr.CUTS + FRONTIER_CUTS:
        pairs = games // 2
        name = "cut%d" % games
        if wald_t is not None and wald_t <= pairs:
            out[name] = (wald_decision, 2 * wald_t)
        else:
            out[name] = (signs[pairs], games)
    if two_t is not None:
        out["two_sprt"] = (two_decision, 2 * two_t)
    if uncapped:
        if wald_t is None:
            out["wald_nocap"] = ("none", 2 * SAFETY_PAIRS)
        else:
            out["wald_nocap"] = (wald_decision, 2 * wald_t)
    return out


ALL_RULES = sr.RULES + tuple("cut%d" % g for g in FRONTIER_CUTS) + ("wald_nocap",)


def run_batch(task):
    """One batch: (nelo, batch, paths, uncapped, seed) -> sums per rule."""
    nelo, batch, paths, uncapped, seed = task
    rng = random.Random(seed)
    cum = cumulative(distribution_at(nelo))
    sums = {}
    stats = {}
    for _ in range(paths):
        out = rule_outcomes(simulate_path(rng, cum, uncapped, stats=stats), uncapped)
        today_h1 = 1.0 if out["today"][0] == "H1" else 0.0
        today_games = out["today"][1]
        for rule, (decision, games) in out.items():
            row = sums.setdefault(rule, [0, 0, 0, 0, 0.0, 0.0, 0.0, 0.0, 0.0])
            h1 = 1.0 if decision == "H1" else 0.0
            row[0] += 1
            row[1] += h1
            row[2] += 1 if decision == "H0" else 0
            row[3] += 1 if decision == "none" else 0
            row[4] += games
            row[5] += games * games
            row[6] += (h1 - today_h1) ** 2
            row[7] += games - today_games
            row[8] += (games - today_games) ** 2
    return (nelo, batch), sums, stats.get("worst", 0.0)


def seed_for(base, nelo, batch):
    """A fixed seed per (truth, batch): the truth enters by its value in
    quarter-nElo, so adding a grid point moves no other point's draws."""
    return base * 1000003 + int(round(nelo * 4)) * 1009 + batch


def tasks_for(points, paths, uncapped, base):
    per = paths // BATCHES
    return [(nelo, batch, per, uncapped, seed_for(base, nelo, batch))
            for nelo in points for batch in range(BATCHES)]


def run_tasks(tasks, jobs):
    if jobs <= 1:
        results = [run_batch(task) for task in tasks]
    else:
        with multiprocessing.Pool(jobs) as pool:
            results = pool.map(run_batch, tasks, chunksize=1)
    table, worst = {}, 0.0
    for key, sums, w in results:
        table[key] = sums
        worst = max(worst, w)
    return table, worst


# --- the 2-SPRT's boundary -----------------------------------------------------

def calibration_records(task):
    """Gaussian-walk paths at e = elo0 for --calibrate-2sprt: each path's
    record list of (previous maximum, L0, L1) whenever max(L0, L1) set a
    new record at or above the bracket's bottom."""
    seed, paths, a_lo, a_hi = task
    rng = random.Random(seed)
    delta = sr.t_of(sr.E_STAR) - sr.t_of(sr.ELO0)
    drift = 10.0 * (sr.t_of(sr.ELO0) - sr.t_of(sr.E_STAR))
    sd = math.sqrt(10.0)
    gauss = rng.gauss
    half = 0.5 * delta * delta
    out = []
    for _ in range(paths):
        s = 0.0
        n = 0
        best = -math.inf
        records = []
        while best < a_hi:
            n += 10
            s += gauss(drift, sd)
            u = delta * s + n * half
            v = -delta * s + n * half
            top = u if u > v else v
            if top > best:
                if top >= a_lo:
                    records.append((best, u, v))
                best = top
        out.append(records)
    return out


def decision_at(records, a):
    for previous, u, v in records:
        if previous < a <= max(u, v):
            if u >= a and v >= a:
                return "H1" if u > v else "H0"
            return "H1" if u >= a else "H0"
    raise ValueError("A outside the calibrated bracket")


def calibrate(paths=200000, jobs=JOBS, seed=SEED, a_lo=1.6, a_hi=3.0, out=sys.stdout):
    chunks = 40
    tasks = [(seed * 1000003 + 777000 + k, paths // chunks, a_lo, a_hi)
             for k in range(chunks)]
    if jobs <= 1:
        parts = [calibration_records(task) for task in tasks]
    else:
        with multiprocessing.Pool(jobs) as pool:
            parts = pool.map(calibration_records, tasks, chunksize=1)
    all_records = [records for part in parts for records in part]
    total = len(all_records)

    def p_h1(a):
        return sum(1 for r in all_records if decision_at(r, a) == "H1") / float(total)

    lo, hi = a_lo, a_hi
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        if p_h1(mid) > sr.ALPHA:
            lo = mid
        else:
            hi = mid
    a = 0.5 * (lo + hi)
    p = p_h1(a)
    step = 0.05
    slope = (p_h1(a + step) - p_h1(a - step)) / (2 * step)
    se_p = math.sqrt(sr.ALPHA * (1 - sr.ALPHA) / total)
    out.write("2-SPRT calibration, normal model, e* = %g, checks every 10 pairs, "
              "%d paths at e = %g, seed %d\n" % (sr.E_STAR, total, sr.ELO0, seed))
    out.write("A = %.5f: P(H1) %.5f (target %.2f, simulation error %.5f); "
              "dP/dA %.4f, so A's error is about %.4f\n"
              % (a, p, sr.ALPHA, se_p, slope, se_p / abs(slope)))
    out.write("for reference: P(H1) at A = ln(1/alpha) = %.4f, Lorden's "
              "conservative boundary, is %.5f\n"
              % (math.log(1 / sr.ALPHA), p_h1(min(a_hi, math.log(1 / sr.ALPHA)))))
    out.write("horizon at A: %d pairs, %d games\n"
              % (sr.two_sprt_horizon_pairs(a), 2 * sr.two_sprt_horizon_pairs(a)))
    return a


# --- the prior -----------------------------------------------------------------

def nelder_mead(f, start, scale, iterations=4000, tolerance=1e-11):
    dim = len(start)
    simplex = [list(start)]
    for i in range(dim):
        point = list(start)
        point[i] += scale[i]
        simplex.append(point)
    values = [f(point) for point in simplex]
    for _ in range(iterations):
        order = sorted(range(dim + 1), key=lambda k: values[k])
        simplex = [simplex[k] for k in order]
        values = [values[k] for k in order]
        if abs(values[-1] - values[0]) <= tolerance * (1 + abs(values[0])):
            break
        centre = [sum(simplex[k][i] for k in range(dim)) / dim for i in range(dim)]
        worst = simplex[-1]
        reflected = [centre[i] + (centre[i] - worst[i]) for i in range(dim)]
        fr = f(reflected)
        if fr < values[0]:
            expanded = [centre[i] + 2 * (centre[i] - worst[i]) for i in range(dim)]
            fe = f(expanded)
            if fe < fr:
                simplex[-1], values[-1] = expanded, fe
            else:
                simplex[-1], values[-1] = reflected, fr
        elif fr < values[-2]:
            simplex[-1], values[-1] = reflected, fr
        else:
            contracted = [centre[i] + 0.5 * (worst[i] - centre[i]) for i in range(dim)]
            fc = f(contracted)
            if fc < values[-1]:
                simplex[-1], values[-1] = contracted, fc
            else:
                best = simplex[0]
                simplex = [best] + [[best[i] + 0.5 * (p[i] - best[i]) for i in range(dim)]
                                    for p in simplex[1:]]
                values = [values[0]] + [f(p) for p in simplex[1:]]
    k = min(range(dim + 1), key=lambda j: values[j])
    return simplex[k], values[k]


def normal_pdf(x, mean, var):
    return math.exp(-0.5 * (x - mean) ** 2 / var) / math.sqrt(2 * math.pi * var)


def normal_cdf(x, mean, sd):
    if x == math.inf:
        return 1.0
    if x == -math.inf:
        return 0.0
    return 0.5 * (1.0 + math.erf((x - mean) / (sd * math.sqrt(2.0))))


def logistic(z):
    return 1.0 / (1.0 + math.exp(-z))


TAU_LOG_RANGE = (-7.0, 6.0)


def unpack_mixture(theta):
    zw, m1, m2, l1, l2 = theta
    l1 = min(max(l1, TAU_LOG_RANGE[0]), TAU_LOG_RANGE[1])
    l2 = min(max(l2, TAU_LOG_RANGE[0]), TAU_LOG_RANGE[1])
    return logistic(zw), m1, m2, math.exp(l1), math.exp(l2)


def mixture_loglik(params, estimates):
    w, m1, m2, tau1, tau2 = params
    total = 0.0
    for x, s in estimates:
        density = (w * normal_pdf(x, m1, tau1 * tau1 + s * s)
                   + (1 - w) * normal_pdf(x, m2, tau2 * tau2 + s * s))
        total += math.log(max(density, 1e-300))
    return total


def two_class_loglik(params, estimates):
    share, size = params
    total = 0.0
    for x, s in estimates:
        density = (share * normal_pdf(x, 0.0, s * s)
                   + (1 - share) * normal_pdf(x, size, s * s))
        total += math.log(max(density, 1e-300))
    return total


def fit_mixture(estimates):
    starts = [(0.4, 0.0, 30.0, 1.0, 3.4), (0.0, -2.0, 15.0, 0.0, 3.7),
              (0.8, 2.0, 50.0, 1.6, 3.7), (1.5, 0.0, 40.0, -2.0, 3.0)]
    best = None
    for start in starts:
        theta, value = nelder_mead(
            lambda th: -mixture_loglik(unpack_mixture(th), estimates),
            start, [0.5, 2.0, 10.0, 0.5, 0.5])
        if best is None or value < best[1]:
            best = (theta, value)
    w, m1, m2, tau1, tau2 = unpack_mixture(best[0])
    if m1 > m2:
        w, m1, m2, tau1, tau2 = 1 - w, m2, m1, tau2, tau1
    return (w, m1, m2, tau1, tau2), -best[1]


def fit_two_class(estimates):
    starts = [(0.0, 20.0), (0.8, 40.0), (-0.8, 10.0)]
    best = None
    for start in starts:
        theta, value = nelder_mead(
            lambda th: -two_class_loglik((logistic(th[0]), th[1]), estimates),
            start, [0.5, 5.0])
        if best is None or value < best[1]:
            best = (theta, value)
    return (logistic(best[0][0]), best[0][1]), -best[1]


def ledger_estimates():
    """The `{0, 5}` rows of the ledger: (run, nElo, its 95 % half-width)."""
    import ledger
    rows = ledger.read_seed(ledger.SEED) + ledger.read_commits()
    out = []
    for row in rows:
        elo0, elo1 = ledger.parse_bounds(row["bounds"])
        if (elo0, elo1) != (sr.ELO0, sr.ELO1):
            continue
        nelo, half = ledger.parse_nelo(row["nelo"])
        out.append((row["run"], nelo, half))
    return out


def estimates_of(rows):
    """Each row's (nElo, s): s is its printed 95 % half-width over 1.96."""
    return [(nelo, half / 1.96) for _, nelo, half in rows]


def mixture_density(fit):
    w, m1, m2, tau1, tau2 = fit

    def density(e):
        return w * normal_pdf(e, m1, tau1 * tau1) + (1 - w) * normal_pdf(e, m2, tau2 * tau2)
    return density


def mixture_mass(fit, lo, hi):
    w, m1, m2, tau1, tau2 = fit
    return (w * (normal_cdf(hi, m1, tau1) - normal_cdf(lo, m1, tau1))
            + (1 - w) * (normal_cdf(hi, m2, tau2) - normal_cdf(lo, m2, tau2)))


def mixture_mesh(fit):
    """Where form B's integrals run: [-400, 700] nElo, wider where a
    component reaches past it by 12 of its sds."""
    _, m1, m2, tau1, tau2 = fit
    return (min(-400.0, m1 - 12 * tau1, m2 - 12 * tau2),
            max(700.0, m1 + 12 * tau1, m2 + 12 * tau2))


def elo_beyond_ends(grid, elo_at):
    """Logistic Elo at a true nElo: `elo_at` inside the grid, and in
    proportion to nElo at the nearer end past it, because the shifted A/A
    has no constrained maximum past about 250 nElo."""
    def elo_value(e):
        if e < grid[0]:
            return e * elo_at(grid[0]) / grid[0]
        if e > grid[-1]:
            return e * elo_at(grid[-1]) / grid[-1]
        return elo_at(e)
    return elo_value


def build_prior(rows, grid, elo_value):
    """The prior stage on the ledger's rows (`ledger_estimates`' form):
    both forms fitted, and each form's three weight lists over `grid` for
    `elo_per_hour`, of P(e), e P(e) and elo_value(e) P(e). Form A ships
    only its effect class, so its second and third lists hold nothing at 0."""
    estimates = estimates_of(rows)
    fit_b, ll_b = fit_mixture(estimates)
    (share, size), ll_a = fit_two_class(estimates)
    density_b = mixture_density(fit_b)
    lo, hi = mixture_mesh(fit_b)
    priors = {
        "B": (hat_weights(grid, density_b, lo=lo, hi=hi),
              hat_weights(grid, density_b, lambda e: e, lo=lo, hi=hi),
              hat_weights(grid, density_b, elo_value, lo=lo, hi=hi)),
        "A": (point_weights(grid, [(0.0, share), (size, 1 - share)]),
              point_weights(grid, [(0.0, 0.0), (size, (1 - share) * size)]),
              point_weights(grid, [(0.0, share * elo_value(0.0)),
                                   (size, (1 - share) * elo_value(size))])),
    }
    return {"fit_b": fit_b, "ll_b": ll_b, "fit_a": (share, size), "ll_a": ll_a,
            "mesh": (lo, hi), "priors": priors}


def frontier(points):
    """For each (rule, P(H1) at 0, nElo per hour), whether it is on the
    frontier: no other point has a P(H1) at 0 no higher and an nElo per hour
    no lower. Equal points do not dominate each other."""
    return [not any(q0 <= p0 and qh >= eh and (q0, qh) != (p0, eh)
                    for _, q0, qh in points)
            for _, p0, eh in points]


def hat_weights(grid, density, values=None, lo=-400.0, hi=700.0, step=0.05):
    """sum_j w_j phi_j = integral of value(e) phi(e) density(e) de for phi
    linear between grid points and flat beyond its ends; value(e) defaults
    to 1. Trapezoid on a fine mesh."""
    weights = [0.0] * len(grid)
    count = int(round((hi - lo) / step))
    for k in range(count + 1):
        e = lo + k * step
        w = density(e) * step * (0.5 if k in (0, count) else 1.0)
        if w == 0.0:
            continue
        if values is not None:
            w *= values(e)
        if e <= grid[0]:
            weights[0] += w
        elif e >= grid[-1]:
            weights[-1] += w
        else:
            j = 0
            while grid[j + 1] < e:
                j += 1
            frac = (e - grid[j]) / (grid[j + 1] - grid[j])
            weights[j] += w * (1 - frac)
            weights[j + 1] += w * frac
    return weights


def point_weights(grid, points):
    """The same for a prior of point masses [(e, mass)]."""
    weights = [0.0] * len(grid)
    for e, mass in points:
        if e <= grid[0]:
            weights[0] += mass
        elif e >= grid[-1]:
            weights[-1] += mass
        else:
            j = 0
            while grid[j + 1] < e:
                j += 1
            frac = (e - grid[j]) / (grid[j + 1] - grid[j])
            weights[j] += mass * (1 - frac)
            weights[j + 1] += mass * frac
    return weights


# --- the reading ----------------------------------------------------------------

def merge(table, nelo, rule, batches=None):
    keys = [(nelo, b) for b in range(BATCHES)] if batches is None else [(nelo, b) for b in batches]
    total = [0.0] * 9
    for key in keys:
        row = table[key].get(rule)
        if row is None:
            return None
        for i in range(9):
            total[i] += row[i]
    return total


def elo_per_hour(table, rule, grid, prior, batches=None):
    """A rule's expected true effect shipped per machine-hour under a prior.

    `prior` is three weight lists over `grid` (`hat_weights` or
    `point_weights`): of P(e), of e P(e), of logistic Elo(e) P(e). Returns
    (nElo per hour, logistic Elo per hour, expected games, expected nElo
    shipped per candidate): RATE x E[e 1{H1}] / E[games]."""
    weights, e_weights, elo_weights = prior
    games = shipped = shipped_elo = 0.0
    for j, e in enumerate(grid):
        row = merge(table, e, rule, batches)
        p = row[1] / row[0]
        g = row[4] / row[0]
        games += weights[j] * g
        shipped += e_weights[j] * p
        shipped_elo += elo_weights[j] * p
    return sr.RATE * shipped / games, sr.RATE * shipped_elo / games, games, shipped


def summary(row):
    """P(H1) and mean games from a rule's sums, with their errors; games
    saved against today on the same paths, with its error."""
    n = row[0]
    p = row[1] / n
    mean = row[4] / n
    var = max(0.0, row[5] / n - mean * mean)
    d_mean = row[7] / n
    return {
        "n": n, "p_h1": p, "se_p": math.sqrt(p * (1 - p) / n),
        "p_h0": row[2] / n, "p_none": row[3] / n,
        "games": mean, "se_games": math.sqrt(var / (n - 1)),
        "d_games": d_mean,
        "se_d_games": math.sqrt(max(0.0, row[8] / n - d_mean * d_mean) / (n - 1)),
    }


def paired_p_difference(table, nelo, rule):
    """P(H1) of `rule` minus today's on the same paths, and its error."""
    a, b = merge(table, nelo, rule), merge(table, nelo, "today")
    n = a[0]
    diff = (a[1] - b[1]) / n
    second = a[6] / n
    return diff, math.sqrt(max(0.0, second - diff * diff) / (n - 1))


def main(argv):
    args = argv[1:]
    paths, grid_paths, jobs, seed = PATHS_NAMED, PATHS_GRID, JOBS, SEED
    mode = "reading"
    while args:
        arg = args.pop(0)
        if arg == "--calibrate-2sprt":
            mode = "calibrate"
        elif arg == "--paths" and args:
            paths = int(args.pop(0))
        elif arg == "--grid-paths" and args:
            grid_paths = int(args.pop(0))
        elif arg == "--jobs" and args:
            jobs = int(args.pop(0))
        elif arg == "--seed" and args:
            seed = int(args.pop(0))
        elif arg == "--named-only":
            mode = "named"
        else:
            sys.stderr.write("sprt_sim.py: unknown argument %s; see the header\n" % arg)
            return 2
    if jobs < 1 or jobs > 4:
        sys.stderr.write("sprt_sim.py: --jobs is 1 to 4 on this machine\n")
        return 2
    if paths % BATCHES or grid_paths % BATCHES:
        sys.stderr.write("sprt_sim.py: path counts must be multiples of %d\n" % BATCHES)
        return 2
    out = sys.stdout
    if mode == "calibrate":
        calibrate(jobs=jobs, seed=seed, out=out)
        return 0
    return reading(paths, grid_paths, jobs, seed, mode == "named", out)


def reading(paths, grid_paths, jobs, seed, named_only, out):
    write = out.write
    write("sprt_sim.py: seed %d, %d paths at each named truth, %d at each other "
          "grid point, %d batches, %d jobs\n" % (seed, paths, grid_paths, BATCHES, jobs))
    write("\n== The model: the A/A's pentanomial, shifted ==\n")
    write("A/A counts %s (%s), %d pairs\n" % (list(AA_COUNTS), AA_FILE, sum(AA_COUNTS)))
    write("shift: at e nElo, the maximum-likelihood pentanomial with nElo exactly e "
          "given the A/A's counts (the GSPRT's own constrained fit)\n")
    write("%8s  %-44s %8s %9s %7s\n" % ("e", "p(0, 1/4, 1/2, 3/4, 1)", "nElo",
                                       "log. Elo", "draws*"))
    for e in NAMED:
        p = distribution_at(e)
        write("%8.2f  %-44s %8.3f %9.3f %7.4f\n"
              % (e, "[" + ", ".join("%.5f" % v for v in p) + "]",
                 model_nelo(p), logistic_elo(p), p[2]))
    write("(* the share of pairs scoring 1/2, which holds both drawn pairs and "
          "split pairs; the A/A's own read %.4f)\n" % (AA_COUNTS[2] / float(sum(AA_COUNTS))))

    write("\n== The rules at four true effects ==\n")
    write("rules checked: today, cap_sign, cut12000, cut16000, cut20000, two_sprt "
          "(A = %.5f, horizon %d pairs), wald_nocap (no cap; the check against "
          "DEC-143)\n" % (sr.TWO_SPRT_A, sr.TWO_SPRT_HORIZON_PAIRS))
    table, worst = run_tasks(tasks_for(NAMED, paths, True, seed), jobs)
    write("%-10s" % "rule" + "".join("  %-34s" % ("e = %+.1f: P(H1), mean games" % e)
                                     for e in NAMED) + "\n")
    for rule in sr.RULES + ("wald_nocap",):
        cells = []
        for e in NAMED:
            s = summary(merge(table, e, rule))
            cells.append("%.4f +/- %.4f, %6.0f +/- %3.0f"
                         % (s["p_h1"], s["se_p"], s["games"], s["se_games"]))
        write("%-10s" % rule + "".join("  %-34s" % c for c in cells) + "\n")
    write("\nP(H1) against today's on the same paths (paired difference +/- its "
          "error), and mean games saved against today:\n")
    for rule in sr.RULES[1:]:
        cells = []
        for e in NAMED:
            d, se = paired_p_difference(table, e, rule)
            s = summary(merge(table, e, rule))
            cells.append("%+.4f +/- %.4f, %+6.0f +/- %3.0f" % (d, se, -s["d_games"], s["se_d_games"]))
        write("%-10s" % rule + "".join("  %-34s" % c for c in cells) + "\n")
    write("\nWald with no cap against DEC-143's formula figures:\n")
    # GOLDEN, DEC-143's table (DEV_MANUAL.md, "What each pair costs"; the
    # derivation in adocs/testing_strategy.md section 1.1). Re-derive with
    # Wald's Brownian ASN in pairs, delta = t(5) - t(0), a = ln 19, doubled
    # to games: a^2 / delta^2 at the midpoint, 41861.4; (1 - 2 alpha) a /
    # (delta^2 / 2) on a bound, 25590.8:
    #   python3 -c "import math; d=5*2**.5*math.log(10)/800; a=math.log(19); print(2*a*a/d/d, 3.6*a/d/d)"
    for e, target, label in ((0.0, 25591, "expected games at e = 0"),
                             (2.5, 41861, "expected games at e = 2.5")):
        s = summary(merge(table, e, "wald_nocap"))
        write("  %-28s %8.0f +/- %4.0f against %d: %+.1f %%, %+.1f errors\n"
              % (label, s["games"], s["se_games"], target,
                 100 * (s["games"] - target) / target, (s["games"] - target) / s["se_games"]))
    for e, target in ((0.0, 0.05), (5.0, 0.95)):
        s = summary(merge(table, e, "wald_nocap"))
        write("  %-28s %8.4f +/- %.4f against %.2f: %+.1f errors\n"
              % ("P(H1) at e = %g" % e, s["p_h1"], s["se_p"], target,
                 (s["p_h1"] - target) / s["se_p"]))
    hits = sum(merge(table, e, "wald_nocap")[3] for e in NAMED)
    write("  uncapped paths stopped at the %d-pair safety limit: %d\n" % (SAFETY_PAIRS, hits))
    write("the screen's largest error against its envelope over every exact "
          "evaluation: %.3f of the envelope (guard %.2f)\n" % (worst, ENVELOPE_GUARD))
    if worst > ENVELOPE_GUARD:
        write("SPRT-SIM-FAILED: the screen's envelope was approached\n")
        return 1
    if named_only:
        write("SPRT-SIM-DONE named\n")
        return 0

    grid_rest = [e for e in GRID if e not in NAMED]
    more, worst2 = run_tasks(tasks_for(grid_rest, grid_paths, False, seed), jobs)
    table.update(more)
    worst = max(worst, worst2)
    write("\n== The prior: the {0, 5} rows' estimates, deconvolved ==\n")
    rows = ledger_estimates()
    grid = list(GRID)
    elo_cache = {}

    def elo_at(e):
        key = round(e * 4) / 4.0
        if key not in elo_cache:
            elo_cache[key] = logistic_elo(distribution_at(key))
        return elo_cache[key]

    prior = build_prior(rows, grid, elo_beyond_ends(grid, elo_at))
    w, m1, m2, tau1, tau2 = fit_b = prior["fit_b"]
    share, size = prior["fit_a"]
    mesh, priors = prior["mesh"], prior["priors"]
    write("%d rows from tools/ledger.py (seed and git log), each nElo x_i with "
          "s_i = its printed half-width / 1.96\n" % len(rows))
    write("  " + "; ".join("%s %+.2f +/- %.2f" % row for row in rows) + "\n")
    write("form B, the reading: w %.4f at N(%.3f, %.3f^2), %.4f at N(%.3f, %.3f^2); "
          "log-likelihood %.3f\n" % (w, m1, tau1, 1 - w, m2, tau2, prior["ll_b"]))
    write("form A, the sensitivity: %.4f at 0, %.4f at %.3f; log-likelihood %.3f\n"
          % (share, 1 - share, size, prior["ll_a"]))

    def mass_b(lo, hi):
        return mixture_mass(fit_b, lo, hi)

    write("form B's mass below 0: %.4f, in [0, 5): %.4f, at 5 or more: %.4f; "
          "beyond the grid's ends: %.2e\n"
          % (mass_b(-math.inf, 0.0), mass_b(0.0, 5.0), mass_b(5.0, math.inf),
             mass_b(-math.inf, grid[0]) + mass_b(grid[-1], math.inf)))
    write("the integrals run over [%.1f, %.1f] nElo in steps of 0.05; form B's "
          "mass outside it: %.2e\n" % (mesh[0], mesh[1],
                                         mass_b(-math.inf, mesh[0]) + mass_b(mesh[1], math.inf)))
    rules = sr.RULES + tuple("cut%d" % g for g in FRONTIER_CUTS)

    def per_hour(rule, form, batches):
        return elo_per_hour(table, rule, grid, priors[form], batches)

    write("\n== Expected true Elo shipped per machine-hour, at %.0f games an hour ==\n" % sr.RATE)
    write("each rule's E[e 1{H1}] / E[games] under the prior, times the rate; "
          "+/- is the batch-means error over %d batches; 'vs today' is paired\n" % BATCHES)
    results = {}
    for form in ("B", "A"):
        write("form %s:\n" % form)
        write("%-10s %18s %18s %10s %10s %24s\n" % ("rule", "nElo per hour", "Elo per hour",
                                                    "games", "nElo/cand", "nElo/h vs today"))
        base = [per_hour("today", form, [b])[0] for b in range(BATCHES)]
        for rule in rules:
            full = per_hour(rule, form, None)
            per_batch = [per_hour(rule, form, [b]) for b in range(BATCHES)]
            se = batch_error([x[0] for x in per_batch])
            se_elo = batch_error([x[1] for x in per_batch])
            diff = [per_batch[b][0] - base[b] for b in range(BATCHES)]
            d_full = full[0] - per_hour("today", form, None)[0]
            results[(form, rule)] = (full[0], se, d_full, batch_error(diff))
            write("%-10s %10.4f +/- %.4f %10.4f +/- %.4f %10.0f %10.3f %+12.4f +/- %.4f\n"
                  % (rule, full[0], se, full[1], se_elo, full[2], full[3], d_full,
                     batch_error(diff)))

    write("\n== The frontier for the second branch of accept (5): UNREAD ==\n")
    write("choice (a), the false-accept rate, is the owner's and was not answered "
          "when the step ran, so this table is printed and not read (S373)\n")
    write("%-10s %18s %18s %18s %s\n" % ("rule", "P(H1) at e = 0", "nElo/h, form B",
                                         "nElo/h, form A", "on form B's frontier"))
    points = []
    zero = [(rule, summary(merge(table, 0.0, rule)) if merge(table, 0.0, rule) else None)
            for rule in rules]
    for rule, s in zero:
        if s is None:
            continue
        points.append((rule, s["p_h1"], results[("B", rule)][0]))
    for (rule, p0, eh), on_frontier in zip(points, frontier(points)):
        s = summary(merge(table, 0.0, rule))
        write("%-10s %10.4f +/- %.4f %10.4f +/- %.4f %10.4f +/- %.4f %s\n"
              % (rule, p0, s["se_p"], results[("B", rule)][0], results[("B", rule)][1],
                 results[("A", rule)][0], results[("A", rule)][1],
                 "yes" if on_frontier else "no"))
    write("(P(H1) at e = 0 for cut8000 and the 24000 to 36000 cuts is read on the "
          "named truth's paths; those cuts are frontier support, not candidates)\n")
    write("the screen's largest error against its envelope, all points: %.3f "
          "(guard %.2f)\n" % (worst, ENVELOPE_GUARD))
    if worst > ENVELOPE_GUARD:
        write("SPRT-SIM-FAILED: the screen's envelope was approached\n")
        return 1
    write("SPRT-SIM-DONE\n")
    return 0


def batch_error(values):
    k = len(values)
    mean = sum(values) / k
    return math.sqrt(sum((v - mean) ** 2 for v in values) / (k - 1) / k)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
