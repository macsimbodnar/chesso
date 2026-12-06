#!/usr/bin/env python3
"""The SPRT's stopping rules, replayed on the committed logs. S373.

    python3 tools/sprt_replay.py                  # check every log, then the rules
    python3 tools/sprt_replay.py --check-only     # the LLR check alone
    python3 tools/sprt_replay.py --logs DIR       # logs from DIR, not adocs/data

WHAT IT DOES, in two parts.

  1. THE CHECK. fastchess prints a block about every 20 games: `Games:`, a
     `Ptnml(0-2): [..5 counts..]` line and an `LLR: <l> (<pct>%) (<lo>, <hi>)
     [<elo0>, <elo1>]` line. For every block of every `adocs/data/S*_sprt.log`
     the LLR is recomputed from the five counts alone and held to the printed
     value: agreement means |recomputed - printed| <= 0.005, the printed two
     decimals. A log with a block that disagrees is named with its first such
     block and counted; it is never skipped, and the exit status is 1. The
     printed percentage (LLR over the upper bound, one decimal) is a finer
     reading and is reported beside it, deciding nothing.

  2. THE RULES, on the `{0, 5}` logs only: each candidate stopping rule is
     applied to the run's own path and the games, hours at RATE games an hour
     and decisions are printed per rule and per run. The candidates are fixed
     here (RULES) and S373's step file names them.

THE LLR, from its published description (Van den Bergh's notes on the GSPRT
and on normalized Elo, `adocs/methods_study.md` [L9]; `adocs/testing_strategy.md`
section 1.1). Nothing of fastchess's, fishtest's or OpenBench's source was read
(DEC-104, DEC-221). The outcome of a game pair scores a in {0, 1/4, 1/2, 3/4, 1}
for the candidate; nElo is C (mu - 1/2) / (sqrt 2 sigma) with mu and sigma the
pair score's mean and standard deviation and C = 800 / ln 10. The generalized
SPRT replaces the unknown pentanomial distribution under each hypothesis by
its maximum-likelihood estimate on that hypothesis:

    LLR = max_{p : nElo(p) = elo1} sum n_i log p_i
        - max_{p : nElo(p) = elo0} sum n_i log p_i

Each maximum is found from its Lagrange conditions (derived here, `mle`): at
the optimum p_i = phat_i / (1 + x f_i) with f_i = (a_i - 1/2) - (t/2)(sigma +
(a_i - mu)^2 / sigma), t = sqrt 2 nElo / C, mu and sigma those of p itself, and
x the root of sum phat_i f_i / (1 + x f_i) = 0. A bin with no count can still
carry mass at the maximum: the conditions then put x on the edge where
1 + x f_k = 0 for that bin, and the bin takes the remainder. Leaving such bins
at zero is a different, smaller maximum, and it disagrees with fastchess's
printed LLR on the first blocks of a run -- that is how the edge case was found.

THE RULES (RULES, `decide`). `today` is fastchess as `fastchess.sh` runs it:
Wald's bounds ln(beta / (1 - alpha)) and ln((1 - beta) / alpha) at alpha = beta
= 0.05, the cap at 40000 games read as no verdict, which the ledger reads as
zero. `cap_sign` is the same with the cap decided by the sign of the last LLR,
H1 above zero and H0 otherwise. `cut12000`, `cut16000`, `cut20000` stop a run
still inside the bounds at that many games and decide it by sign the same way.
`two_sprt` is Lorden's 2-SPRT at {0, 5}: two one-sided tests against the
midpoint E_STAR, H1 when LLR(E_STAR : elo0) reaches TWO_SPRT_A, H0 when
LLR(E_STAR : elo1) does, checked at each printed block (a rule computed
outside fastchess reads its printed pentanomial), with its own horizon at
TWO_SPRT_HORIZON_PAIRS pairs, decided there by the sign of the Wald LLR; it
runs under no 40000-game cap. TWO_SPRT_A is calibrated so that the test's
error at either bound is alpha = beta = 0.05; `tools/sprt_sim.py
--calibrate-2sprt` re-derives it and says how.

WHAT THE REPLAY CAN AND CANNOT SAY. A cut is read at the last printed block at
or before its game count, and the run is charged exactly that many games. A run
whose log ends before a rule's decision point -- a Wald verdict reached first
by a rule that would have run longer, S130's pre-registered stop at 16784 games
-- is `censored` for that rule: its decision is unknown and its games are
counted at the log's length, a lower bound. And a run's final verdict is the
same path continued, so the early sign and the final verdict share their first
N games: the replay prices hours and cannot price errors (S373's step file,
the methods study section 1). `tools/sprt_sim.py` prices the errors.
"""

import math
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(REPO, "adocs", "data")

C = 800.0 / math.log(10.0)
SQRT2 = math.sqrt(2.0)
SCORES = (0.0, 0.25, 0.5, 0.75, 1.0)

ELO0, ELO1 = 0.0, 5.0
ALPHA = BETA = 0.05
CAP_GAMES = 40000
CUTS = (12000, 16000, 20000)
RATE = 2110.0          # games an hour, the ledger's standing figure (DEV_MANUAL)

E_STAR = 2.5
# Calibrated, not chosen: the boundary at which the 2-SPRT's error at elo0
# (and, by the normal model's symmetry, at elo1) is 0.05, checked every 10
# pairs. A GOLDEN, re-derived with
#     python3 tools/sprt_sim.py --calibrate-2sprt
# which prints A = 2.29865 with an error of about 0.010 (200000 paths, seed
# 20261206); its output is in adocs/data/S373_stopping_rules.txt. Lorden's
# conservative boundary ln(1 / alpha) = 2.996 would hold the error to 0.025.
TWO_SPRT_A = 2.29865

RULES = ("today", "cap_sign", "cut12000", "cut16000", "cut20000", "two_sprt")

BLOCK_RE = {
    "games": re.compile(r"^Games: (\d+),"),
    "ptnml": re.compile(r"^Ptnml\(0-2\): \[(\d+), (\d+), (\d+), (\d+), (\d+)\]"),
    "llr": re.compile(r"^LLR: (-?\d+\.\d+) \((-?\d+\.\d+)%\) "
                      r"\((-?\d+\.\d+), (-?\d+\.\d+)\) "
                      r"\[(-?\d+\.\d+), (-?\d+\.\d+)\]"),
}


class ReplayError(Exception):
    pass


def t_of(nelo):
    """The per-pair standardized effect a nElo figure stands for."""
    return SQRT2 * nelo / C


def wald_bounds(alpha=ALPHA, beta=BETA):
    return math.log(beta / (1.0 - alpha)), math.log((1.0 - beta) / alpha)


def _solve_x(q, f, x):
    """x for p_i = q_i / (1 + x f_i), and the empty bin that takes the
    remainder when the root lies past that bin's edge (else None)."""
    lo, hi = -math.inf, math.inf
    lo_bin = hi_bin = None
    lo_obs, hi_obs = -math.inf, math.inf
    for i in range(5):
        fi = f[i]
        if fi > 0.0:
            edge = -1.0 / fi
            if edge > lo:
                lo, lo_bin = edge, i
            if q[i] > 0.0 and edge > lo_obs:
                lo_obs = edge
        elif fi < 0.0:
            edge = -1.0 / fi
            if edge < hi:
                hi, hi_bin = edge, i
            if q[i] > 0.0 and edge < hi_obs:
                hi_obs = edge

    def g_and_slope(x):
        g = slope = 0.0
        for i in range(5):
            if q[i] > 0.0:
                d = 1.0 / (1.0 + x * f[i])
                g += q[i] * f[i] * d
                slope -= q[i] * f[i] * f[i] * d * d
        return g, slope

    # g falls as x rises. An edge set by an empty bin is a real end of the
    # feasible range, and the root past it means the maximum sits on it.
    if lo > lo_obs and g_and_slope(lo)[0] <= 0.0:
        return lo, lo_bin
    if hi < hi_obs and g_and_slope(hi)[0] >= 0.0:
        return hi, hi_bin

    a = lo if math.isfinite(lo) else -1e12
    b = hi if math.isfinite(hi) else 1e12
    if not (a < x < b):
        x = 0.0 if a < 0.0 < b else 0.5 * (a + b)
    for _ in range(200):
        g, slope = g_and_slope(x)
        if g > 0.0:
            a = x
        else:
            b = x
        step = x - g / slope if slope != 0.0 else 0.5 * (a + b)
        if not (a < step < b):
            step = 0.5 * (a + b)
        if abs(step - x) <= 1e-15 * max(1.0, abs(x)):
            return step, None
        x = step
    return x, None


def mle(counts, nelo, x=0.0):
    """The maximum-likelihood pentanomial distribution whose nElo is `nelo`,
    given the five counts, and the multiplier it was found at."""
    n = float(sum(counts))
    if n <= 0:
        raise ReplayError("no pairs")
    q = [c / n for c in counts]
    observed = [i for i in range(5) if counts[i] > 0]
    if len(observed) == 1 and SCORES[observed[0]] == 0.5:
        # Every pair drawn: sigma is zero and mu is 1/2, so the counts' own
        # distribution meets every nElo constraint and is the maximum.
        return list(q), 0.0
    t = t_of(nelo)
    # Start from the counts lightly mixed toward uniform, so sigma > 0 even
    # for a block that holds one score only; the fixed point does not
    # depend on the start.
    p = [(qi + 1e-3) / 1.005 for qi in q]
    for _ in range(500):
        mu = sum(p[i] * SCORES[i] for i in range(5))
        sd = math.sqrt(sum(p[i] * (SCORES[i] - mu) ** 2 for i in range(5)))
        f = [(SCORES[i] - 0.5) - 0.5 * t * (sd + (SCORES[i] - mu) ** 2 / sd)
             for i in range(5)]
        x, edge_bin = _solve_x(q, f, x)
        new = [q[i] / (1.0 + x * f[i]) if q[i] > 0.0 else 0.0 for i in range(5)]
        if edge_bin is not None:
            new[edge_bin] = max(0.0, 1.0 - sum(new))
        if max(abs(new[i] - p[i]) for i in range(5)) < 1e-12:
            # Held to its own constraint before it is used, so an iteration
            # that wandered off (a constraint far from the counts can send
            # it there) is an error and not a number.
            mu = sum(new[i] * SCORES[i] for i in range(5))
            sd = math.sqrt(sum(new[i] * (SCORES[i] - mu) ** 2 for i in range(5)))
            if (min(new) < 0.0 or abs(sum(new) - 1.0) > 1e-9
                    or abs(mu - 0.5 - t * sd) > 1e-9):
                raise ReplayError("the constrained maximum for %s at %g left "
                                  "its constraint" % (list(counts), nelo))
            return new, x
        p = new
    raise ReplayError("the constrained maximum did not converge for %s at %g"
                      % (list(counts), nelo))


def log_likelihood(counts, p):
    return sum(counts[i] * math.log(p[i]) for i in range(5) if counts[i] > 0)


def llr(counts, elo0=ELO0, elo1=ELO1):
    """The GSPRT log-likelihood ratio of elo1 against elo0, in nElo."""
    return (log_likelihood(counts, mle(counts, elo1)[0])
            - log_likelihood(counts, mle(counts, elo0)[0]))


def two_sprt_llrs(counts, elo0=ELO0, elo1=ELO1, e_star=E_STAR):
    """The 2-SPRT's two statistics: LLR(e* : elo0), LLR(e* : elo1)."""
    star = log_likelihood(counts, mle(counts, e_star)[0])
    return (star - log_likelihood(counts, mle(counts, elo0)[0]),
            star - log_likelihood(counts, mle(counts, elo1)[0]))


def two_sprt_horizon_pairs(a, elo0=ELO0, elo1=ELO1, e_star=E_STAR, every=10):
    """Where the 2-SPRT's region closes in the normal approximation, 2A /
    delta^2 pairs with delta = t(e*) - t(elo0), rounded up to a check."""
    delta = t_of(e_star) - t_of(elo0)
    return int(math.ceil(2.0 * a / (delta * delta) / every)) * every


TWO_SPRT_HORIZON_PAIRS = two_sprt_horizon_pairs(TWO_SPRT_A)


# --- the logs -----------------------------------------------------------------

def parse_log(path):
    """A log's blocks, in order: dicts of games, counts, the printed LLR,
    percentage and bounds, and the line the LLR stood on."""
    blocks, games, counts = [], None, None
    with open(path, errors="replace") as handle:
        for number, line in enumerate(handle, 1):
            match = BLOCK_RE["games"].match(line)
            if match:
                games, counts = int(match.group(1)), None
                continue
            match = BLOCK_RE["ptnml"].match(line)
            if match:
                counts = [int(g) for g in match.groups()]
                continue
            match = BLOCK_RE["llr"].match(line)
            if match:
                if counts is None or games is None:
                    raise ReplayError("%s:%d: an LLR line with no Games and "
                                      "Ptnml lines before it" % (path, number))
                if games != 2 * sum(counts):
                    raise ReplayError("%s:%d: Games %d is not twice the %d pairs"
                                      % (path, number, games, sum(counts)))
                blocks.append({
                    "games": games, "counts": counts,
                    "llr": float(match.group(1)), "pct": float(match.group(2)),
                    "lower": float(match.group(3)),
                    "upper": float(match.group(4)),
                    "elo0": float(match.group(5)), "elo1": float(match.group(6)),
                    "line": number,
                })
                games = counts = None
    if not blocks:
        raise ReplayError("%s: no SPRT block" % path)
    first = blocks[0]
    for block in blocks:
        if (block["elo0"], block["elo1"]) != (first["elo0"], first["elo1"]):
            raise ReplayError("%s:%d: the bounds change inside the log"
                              % (path, block["line"]))
    return blocks


def exact_bounds(printed_lower, printed_upper):
    """Wald's bounds at the alpha = beta the printed pair rounds from."""
    for level in (0.05, 0.10):
        lower, upper = wald_bounds(level, level)
        if (round(lower, 2) == printed_lower and round(upper, 2) == printed_upper):
            return lower, upper
    raise ReplayError("printed bounds (%.2f, %.2f) match no alpha = beta of "
                      "0.05 or 0.10" % (printed_lower, printed_upper))


def check_blocks(blocks):
    """Recompute every block. Returns the recomputed LLRs, the first block
    that disagrees with the printed two decimals (or None), and the blocks
    whose printed percentage disagrees at its one decimal."""
    values, first_bad, pct_off = [], None, []
    for block in blocks:
        value = llr(block["counts"], block["elo0"], block["elo1"])
        values.append(value)
        if first_bad is None and abs(value - block["llr"]) > 0.005 + 1e-9:
            first_bad = (block, value)
        upper = exact_bounds(block["lower"], block["upper"])[1]
        if abs(100.0 * value / upper - block["pct"]) > 0.05 + 1e-9:
            pct_off.append((block, value))
    return values, first_bad, pct_off


def verdict_of(value, lower, upper):
    if value >= upper:
        return "H1"
    if value <= lower:
        return "H0"
    return "none"


def sign_decision(value):
    """A cut's decision: H1 above zero, H0 at zero or below."""
    return "H1" if value > 0.0 else "H0"


# --- the rules on a replayed path ----------------------------------------------

def decide(rule, path, final_verdict, two_sprt=None):
    """A rule's decision on one run, from the run's replayed path.

    `path` is the list of (games, wald_llr) at each printed block, the last
    one where the log ended; `final_verdict` is the log's own, H1, H0 or
    none. `two_sprt` is the list of (games, llr_star_vs_elo0,
    llr_star_vs_elo1) at the same blocks, needed for `two_sprt` only.
    Returns (decision, games, censored): decision H1, H0, none, or None when
    censored."""
    last_games = path[-1][0]
    if rule == "today":
        return final_verdict, last_games, False
    if rule == "cap_sign" or rule.startswith("cut"):
        limit = CAP_GAMES if rule == "cap_sign" else int(rule[3:])
        if last_games <= limit:
            if final_verdict != "none":
                return final_verdict, last_games, False
            if last_games == limit:
                return sign_decision(path[-1][1]), limit, False
            return None, last_games, True
        reached = [value for games, value in path if games <= limit]
        if not reached:
            raise ReplayError("no block at or before %d games" % limit)
        return sign_decision(reached[-1]), limit, False
    if rule == "two_sprt":
        if two_sprt is None:
            raise ReplayError("two_sprt needs the 2-SPRT statistics")
        horizon_games = 2 * TWO_SPRT_HORIZON_PAIRS
        for games, star0, star1 in two_sprt:
            hit0, hit1 = star0 >= TWO_SPRT_A, star1 >= TWO_SPRT_A
            if hit0 and hit1:
                return sign_decision(star0 - star1), games, False
            if hit0 or hit1:
                return ("H1" if hit0 else "H0"), games, False
            if games >= horizon_games:
                # star0 - star1 is the Wald LLR, exactly.
                return sign_decision(star0 - star1), games, False
        return None, last_games, True
    raise ReplayError("unknown rule %s" % rule)


def run_name(path):
    return os.path.basename(path)[:-len("_sprt.log")]


def replay(logs, rate=RATE, check_only=False, out=sys.stdout):
    failed = []
    runs = []
    write = out.write
    write("== The LLR check: every block of every log, recomputed from its "
          "pentanomial ==\n")
    write("%-18s %-14s %6s %8s  %s\n" % ("log", "bounds", "blocks", "games",
                                        "holds to the printed two decimals"))
    total_blocks = total_pct = 0
    pct_notes = []
    for path in logs:
        name = run_name(path)
        try:
            blocks = parse_log(path)
            values, first_bad, pct_off = check_blocks(blocks)
        except ReplayError as error:
            failed.append(name)
            write("%-18s CANNOT HOLD: %s\n" % (name, error))
            continue
        bounds = "{%g, %g}" % (blocks[0]["elo0"], blocks[0]["elo1"])
        total_blocks += len(blocks)
        total_pct += len(pct_off)
        if first_bad is None:
            status = "yes"
        else:
            block, value = first_bad
            failed.append(name)
            status = ("NO: first at line %d, %d games, %s printed %.2f, "
                      "recomputed %.4f" % (block["line"], block["games"],
                                           block["counts"], block["llr"], value))
        write("%-18s %-14s %6d %8d  %s\n" % (name, bounds, len(blocks),
                                            blocks[-1]["games"], status))
        for block, value in pct_off:
            upper = exact_bounds(block["lower"], block["upper"])[1]
            pct_notes.append("%s line %d, %d games, %s: printed %.1f %%, "
                             "recomputed %.4f %% (LLR %.5f, printed %.2f)"
                             % (name, block["line"], block["games"],
                                block["counts"], block["pct"],
                                100.0 * value / upper, value, block["llr"]))
        if (blocks[0]["elo0"], blocks[0]["elo1"]) == (ELO0, ELO1):
            lower, upper = exact_bounds(blocks[0]["lower"], blocks[0]["upper"])
            runs.append((name, blocks, values,
                         verdict_of(values[-1], lower, upper)))
    write("logs %d, blocks %d; logs that cannot be held: %s\n"
          % (len(logs), total_blocks, ", ".join(failed) if failed else "none"))
    write("the printed percentage, one decimal, disagrees on %d of %d blocks%s\n"
          % (total_pct, total_blocks, ":" if pct_notes else ""))
    for note in pct_notes:
        write("  %s\n" % note)
    if check_only:
        return 1 if failed else 0

    write("\n== The rules on the {0, 5} logs: games, hours at %.0f an hour, "
          "decisions ==\n" % rate)
    write("rules: %s; 2-SPRT at e* = %g, A = %.5f, horizon %d pairs (%d games), "
          "checked at each printed block\n"
          % (", ".join(RULES), E_STAR, TWO_SPRT_A, TWO_SPRT_HORIZON_PAIRS,
             2 * TWO_SPRT_HORIZON_PAIRS))
    write("'cens' is censored: the log ends before the rule decides, the "
          "decision is unknown and the games are the log's, a lower bound\n")
    header = "%-16s" % "run" + "".join(" %-15s" % rule for rule in RULES)
    write(header + "\n")
    totals = dict((rule, [0, 0]) for rule in RULES)   # games, censored runs
    changes = dict((rule, []) for rule in RULES)
    decided_none = dict((rule, []) for rule in RULES)
    for name, blocks, values, verdict in runs:
        path = [(block["games"], value) for block, value in zip(blocks, values)]
        stars = None
        cells = []
        for rule in RULES:
            if rule == "two_sprt" and stars is None:
                stars = []
                for block in blocks:
                    star0, star1 = two_sprt_llrs(block["counts"])
                    stars.append((block["games"], star0, star1))
            decision, games, censored = decide(rule, path, verdict, stars)
            totals[rule][0] += games
            totals[rule][1] += 1 if censored else 0
            cells.append("%-4s %6d%s" % ("cens" if censored else decision, games,
                                         "+" if censored else " "))
            if not censored and rule != "today":
                if verdict == "none" and decision != "none":
                    decided_none[rule].append("%s %s" % (name, decision))
                elif verdict != "none" and decision != verdict:
                    changes[rule].append("%s %s to %s" % (name, verdict, decision))
        write("%-16s" % name + "".join(" %-15s" % cell for cell in cells) + "\n")
    write("\nper rule, over %d runs:\n" % len(runs))
    today_games = totals["today"][0]
    for rule in RULES:
        games, censored = totals[rule]
        write("%-9s games %7d%s, %6.1f h, saved against today %7d games "
              "(%5.1f h, %4.1f %%); censored runs %d\n"
              % (rule, games, "+" if censored else " ", games / rate,
                 today_games - games, (today_games - games) / rate,
                 100.0 * (today_games - games) / today_games, censored))
        if rule != "today":
            write("          decided runs that change: %s\n"
                  % ("; ".join(changes[rule]) or "none"))
            write("          no-verdict runs decided: %s\n"
                  % ("; ".join(decided_none[rule]) or "none"))
    return 1 if failed else 0


def main(argv):
    args = argv[1:]
    data, check_only, rate = DATA, False, RATE
    while args:
        arg = args.pop(0)
        if arg == "--check-only":
            check_only = True
        elif arg == "--logs" and args:
            data = args.pop(0)
        elif arg == "--rate" and args:
            rate = float(args.pop(0))
        else:
            sys.stderr.write("sprt_replay.py: unknown argument %s; see the "
                             "header\n" % arg)
            return 2
    logs = sorted(os.path.join(data, name) for name in os.listdir(data)
                  if re.match(r"^S.*_sprt\.log$", name))
    if not logs:
        sys.stderr.write("sprt_replay.py: no S*_sprt.log under %s\n" % data)
        return 2
    sys.stdout.write("sprt_replay.py: %d logs under %s\n"
                     % (len(logs), os.path.relpath(data, REPO)))
    return replay(logs, rate, check_only)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
