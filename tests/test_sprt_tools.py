#!/usr/bin/env python3
"""The gate on tools/sprt_replay.py and tools/sprt_sim.py. S373.

WHAT CAN BREAK, and none of it shows anywhere else. The LLR: a recomputed
LLR that drifts from fastchess's makes every replayed decision a different
test's. The rules: a cut read one block late, a sign read the wrong way at
zero, the cap off by a pair, a 2-SPRT that confuses its two statistics --
each moves a priced hour or a decision with exit 0. The simulation: a screen
that skips the exact LLR where it matters, a seed that is not threaded, a
prior that does not fit what it was given.

So: the LLR against values derived by hand and against fastchess's own
printed blocks; each rule on fixture paths whose decision is known by
construction; the simulation's screened path held to the brute-force exact
path pair by pair; the fits on data whose answer is known by construction.
And every line whose break moves a printed figure with exit 0 that the two
fast checks of 2026-12-06 and adocs/data/S373_mutants.py found: the error
bars, the A/A's counts, the prior's assembly on stubbed fits, the mixture's
density, mass and mesh with unequal spreads, the frontier's flags, the
screen's self-check, the replay's run filter and rate through its command
line, the calls into tools/ledger.py with read_commits mocked. Standard
library only, nothing built, no git call, a few seconds.

S373_TOOLS, when set, names the directory the two tools are imported from,
so `adocs/data/S373_mutants.py` can run this file against a mutated copy
without touching the tree.
"""

import contextlib
import io
import math
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.environ.get("S373_TOOLS", os.path.join(ROOT, "tools"))
sys.path.insert(0, TOOLS)
# The tree's tools last, so a mutated copy of the two tools under
# S373_TOOLS still finds the unmutated tools/ledger.py the prior reads.
sys.path.append(os.path.join(ROOT, "tools"))
import sprt_replay as sr  # noqa: E402  (after the path is set, which is the point)
import sprt_sim as ss  # noqa: E402
import ledger  # noqa: E402

C = 800.0 / math.log(10.0)


def t_hand(nelo):
    return math.sqrt(2.0) * nelo / C


# Three blocks of adocs/data/S236_v2_sprt.log, as fastchess printed them.
# GOLDEN, all three: re-derive by reading that log's blocks at lines 73-74
# (16 games), 121-122 (36 games) and 96262-96263 (40000 games, its last):
#     grep -n -A1 '^Ptnml' adocs/data/S236_v2_sprt.log | sed -n '1,2p;4,5p'
#     grep -n -A1 '^Ptnml' adocs/data/S236_v2_sprt.log | tail -2
# The log is evidence and is never rewritten, so these never move.
S236_V2_BLOCKS = [
    (16, [0, 2, 5, 0, 1], -0.00, -0.1),
    (36, [0, 2, 10, 3, 3], 0.16, 5.4),
    (40000, [1743, 4725, 6895, 4762, 1875], 1.46, 49.4),
]


def log_text(blocks, bounds="[0.00, 5.00]"):
    lines = ["Indexing opening suite..."]
    for games, counts, printed, pct in blocks:
        lines += [
            "Started game %d of 40000 (cand-a vs ref-b)" % games,
            "--------------------------------------------------",
            "Results of cand-a vs ref-b (8+0.08, 1t, 16MB, noob_3moves.epd):",
            "Elo: 0.00 +/- 1.00, nElo: 0.00 +/- 1.00",
            "Games: %d, Wins: 1, Losses: 1, Draws: 1, Points: 1.0 (50.00 %%)" % games,
            "Ptnml(0-2): [%s], WL/DD Ratio: 1.00" % ", ".join(str(c) for c in counts),
            "LLR: %.2f (%.1f%%) (-2.94, 2.94) %s" % (printed, pct, bounds),
            "--------------------------------------------------",
        ]
    return "\n".join(lines) + "\n"


class Llr(unittest.TestCase):
    """The GSPRT LLR, against values derived by hand and fastchess's prints."""

    def test_wald_bounds_are_ln19_at_alpha_beta_005(self):
        # Hand: ln(0.05 / 0.95) = -ln 19 and ln(0.95 / 0.05) = ln 19.
        lower, upper = sr.wald_bounds(0.05, 0.05)
        self.assertAlmostEqual(lower, -math.log(19.0), places=12)
        self.assertAlmostEqual(upper, math.log(19.0), places=12)

    def test_every_pair_drawn_has_llr_zero(self):
        # Hand: sigma is 0 and mu is 1/2, so the counts' own distribution
        # meets every nElo constraint and both maxima are the same.
        self.assertEqual(sr.llr([0, 0, 8, 0, 0]), 0.0)

    def test_two_point_block_matches_its_closed_form(self):
        # Hand: on scores {0, 1} with p = P(1), mu = p and sigma =
        # sqrt(p (1 - p)), so (p - 1/2) = t sigma gives p = 1/2 +
        # t / (2 sqrt(1 + t^2)); at nElo 0, p = 1/2. With 3 losses and 5
        # wins of both games, LLR = 5 ln(2 p5) + 3 ln(2 (1 - p5)), p5 at
        # t = sqrt 2 x 5 / C. The maximum keeps the three middle bins empty.
        t = t_hand(5.0)
        p5 = 0.5 + t / (2.0 * math.sqrt(1.0 + t * t))
        hand = 5.0 * math.log(2.0 * p5) + 3.0 * math.log(2.0 * (1.0 - p5))
        self.assertAlmostEqual(sr.llr([3, 0, 0, 0, 5]), hand, places=10)
        p, _ = sr.mle([3, 0, 0, 0, 5], 5.0)
        self.assertAlmostEqual(p[4], p5, places=10)
        self.assertEqual(p[1:4], [0.0, 0.0, 0.0])

    def test_mle_at_zero_with_an_interior_root(self):
        # Hand: at nElo 0 the constraint is linear, mu = 1/2. On scores 1/4
        # and 3/4 with counts 3 and 5, p_i = q_i / (1 + x (a_i - 1/2)) and
        # the root is x = 4 (5 - 3) / 8 = 1, inside the feasible (-2, 2),
        # so p = (0, 1/2, 0, 1/2, 0).
        p, x = sr.mle([0, 3, 0, 5, 0], 0.0)
        for got, want in zip(p, [0.0, 0.5, 0.0, 0.5, 0.0]):
            self.assertAlmostEqual(got, want, places=12)
        self.assertAlmostEqual(x, 1.0, places=10)

    def test_mle_at_zero_on_the_empty_bins_edge(self):
        # Hand: counts 1 and 7 on 1/4 and 3/4 put the root at x = 4 x 6 / 8
        # = 3, past the edge x = 2 that the empty bin at score 0 sets
        # (1 + x (0 - 1/2) >= 0). The maximum sits on that edge and the
        # empty bin takes the rest: p(1/4) = (1/8) / (1 - 1/2) = 1/4,
        # p(3/4) = (7/8) / (1 + 1/2) = 7/12, p(0) = 1 - 1/4 - 7/12 = 1/6.
        # Mean 1/16 + 7/16 = 1/2. The first version left empty bins at zero
        # and disagreed with fastchess's printed blocks; this is the case.
        p, x = sr.mle([0, 1, 0, 7, 0], 0.0)
        for got, want in zip(p, [1.0 / 6.0, 0.25, 0.0, 7.0 / 12.0, 0.0]):
            self.assertAlmostEqual(got, want, places=12)
        self.assertAlmostEqual(x, 2.0, places=12)

    def test_fastchess_printed_blocks_hold_to_two_decimals(self):
        for games, counts, printed, pct in S236_V2_BLOCKS:
            value = sr.llr(counts)
            self.assertLessEqual(abs(value - printed), 0.005 + 1e-9,
                                 "%s: %.5f against printed %.2f" % (counts, value, printed))
            self.assertLessEqual(abs(100.0 * value / math.log(19.0) - pct), 0.05 + 1e-9,
                                 "%s: percentage" % counts)

    def test_the_constrained_maximum_meets_its_constraint(self):
        # Property, not a golden: the returned distribution sums to one and
        # has exactly the nElo asked for.
        for counts in ([33, 118, 192, 122, 35], [0, 2, 10, 3, 3], [7, 0, 0, 0, 1]):
            for nelo in (-5.0, 0.0, 2.5, 5.0, 40.0):
                p, _ = sr.mle(counts, nelo)
                self.assertAlmostEqual(sum(p), 1.0, places=10)
                self.assertAlmostEqual(ss.model_nelo(p), nelo, places=7)

    def test_a_maximum_that_leaves_its_constraint_is_refused(self):
        # Precondition: nElo 300 against the A/A's counts sends the
        # iteration off; the guard must refuse it rather than return it.
        with self.assertRaises(sr.ReplayError):
            sr.mle(list(ss.AA_COUNTS), 300.0)

    def test_the_two_sprt_statistics_differ_by_the_wald_llr(self):
        # Hand: LLR(e*:e0) - LLR(e*:e1) = l(e1) - l(e0), the Wald LLR.
        counts = [1743, 4725, 6895, 4762, 1875]
        star0, star1 = sr.two_sprt_llrs(counts)
        self.assertAlmostEqual(star0 - star1, sr.llr(counts), places=9)
        self.assertGreater(star0, 0.0)

    def test_the_two_sprt_horizon_is_2a_over_delta_squared(self):
        # Hand: delta = sqrt 2 x 2.5 / C = 0.0101763; 2 x 2.29865 / delta^2
        # = 44395.8 pairs, up to the next multiple of 10. GOLDEN 44400, from
        # TWO_SPRT_A, which `tools/sprt_sim.py --calibrate-2sprt` re-derives.
        delta = t_hand(2.5)
        self.assertEqual(sr.two_sprt_horizon_pairs(2.29865),
                         int(math.ceil(2 * 2.29865 / delta ** 2 / 10)) * 10)
        self.assertEqual(sr.TWO_SPRT_HORIZON_PAIRS, 44400)


class ReplayCheck(unittest.TestCase):
    """The check over a log: a log that holds, and one that does not."""

    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="s373_test_")
        self.addCleanup(shutil.rmtree, self.dir)

    def write(self, name, blocks):
        path = os.path.join(self.dir, name)
        with open(path, "w") as handle:
            handle.write(log_text(blocks))
        return path

    def test_a_log_of_fastchess_blocks_holds(self):
        path = self.write("S900_sprt.log", S236_V2_BLOCKS)
        blocks = sr.parse_log(path)
        self.assertEqual([b["games"] for b in blocks], [16, 36, 40000])
        _, first_bad, pct_off = sr.check_blocks(blocks)
        self.assertIsNone(first_bad)
        self.assertEqual(pct_off, [])

    def test_a_wrong_print_is_named_with_its_first_block(self):
        bent = [S236_V2_BLOCKS[0], (36, [0, 2, 10, 3, 3], 0.17, 5.4), S236_V2_BLOCKS[2]]
        good = self.write("S900_sprt.log", S236_V2_BLOCKS)
        bad = self.write("S901_sprt.log", bent)
        blocks = sr.parse_log(bad)
        _, first_bad, _ = sr.check_blocks(blocks)
        self.assertEqual(first_bad[0]["games"], 36)
        out = io.StringIO()
        status = sr.replay([good, bad], check_only=True, out=out)
        self.assertEqual(status, 1)
        self.assertIn("S901", out.getvalue())
        self.assertIn("NO: first at line %d, 36 games" % first_bad[0]["line"], out.getvalue())
        self.assertIn("logs that cannot be held: S901", out.getvalue())

    def test_games_that_are_not_twice_the_pairs_are_refused(self):
        path = os.path.join(self.dir, "S902_sprt.log")
        with open(path, "w") as handle:
            handle.write(log_text([S236_V2_BLOCKS[1]]).replace("Games: 36,", "Games: 38,"))
        with self.assertRaises(sr.ReplayError):
            sr.parse_log(path)

    def test_a_verdict_exactly_at_a_bound_is_the_verdict(self):
        upper = math.log(19.0)
        self.assertEqual(sr.verdict_of(upper, -upper, upper), "H1")
        self.assertEqual(sr.verdict_of(-upper, -upper, upper), "H0")
        self.assertEqual(sr.verdict_of(upper - 1e-9, -upper, upper), "none")
        # Through the replay: a {0, 5} log whose last block is just past the
        # bound. [0, 60, 59, 2, 119] recomputes to 2.94512 against ln 19 =
        # 2.94444 (found by search, the same block as the screen's case
        # below), printed 2.95 at 100.0 %; today's rule reads it H1.
        path = self.write("S904_sprt.log", [S236_V2_BLOCKS[0], (480, [0, 60, 59, 2, 119], 2.95, 100.0)])
        value = sr.llr([0, 60, 59, 2, 119])
        self.assertTrue(upper <= value < upper + 0.005, value)   # precondition
        out = io.StringIO()
        self.assertEqual(sr.replay([path], out=out), 0)
        row = [line.split() for line in out.getvalue().splitlines() if line.startswith("S904 ")]
        self.assertEqual(row[-1][1:3], ["H1", "480"])

    def test_a_log_with_no_block_cannot_be_held(self):
        path = os.path.join(self.dir, "S903_sprt.log")
        with open(path, "w") as handle:
            handle.write("Indexing opening suite...\n")
        out = io.StringIO()
        self.assertEqual(sr.replay([path], check_only=True, out=out), 1)
        self.assertIn("S903 ", out.getvalue())
        self.assertIn("CANNOT HOLD", out.getvalue())


class ReplayCli(unittest.TestCase):
    """The replay as it is run, through its command line in a subprocess:
    `replay`'s `out=sys.stdout` default is bound at import, so main() cannot
    be captured in-process. Which logs are priced, and at what rate."""

    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="s373_test_")
        self.addCleanup(shutil.rmtree, self.dir)
        with open(os.path.join(self.dir, "S900_sprt.log"), "w") as handle:
            handle.write(log_text(S236_V2_BLOCKS))
        # S905: one {0, 10} block, printed as fastchess would print it, so
        # it holds and the filter, not the check, is what leaves it out.
        counts = [3, 20, 40, 25, 12]
        value = sr.llr(counts, 0.0, 10.0)
        with open(os.path.join(self.dir, "S905_sprt.log"), "w") as handle:
            handle.write(log_text([(200, counts, value, 100.0 * value / math.log(19.0))],
                                  bounds="[0.00, 10.00]"))

    def run_cli(self, *extra):
        done = subprocess.run([sys.executable, os.path.join(TOOLS, "sprt_replay.py"),
                               "--logs", self.dir] + list(extra),
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              universal_newlines=True, timeout=60)
        self.assertEqual(done.returncode, 0, done.stdout)
        return done.stdout

    def test_only_the_0_5_logs_are_priced_at_2110_games_an_hour(self):
        out = self.run_cli()
        held = [line for line in out.splitlines() if line.startswith("S905 ")]
        self.assertEqual(len(held), 1)                                   # precondition
        self.assertIn("{0, 10}", held[0])                                # precondition
        self.assertTrue(held[0].endswith(" yes"), held[0])               # precondition
        self.assertIn("per rule, over 1 runs:", out)
        # Hand: S900's last block is at 40000 games; 40000 / 2110 = 18.96 h.
        self.assertIn("today     games   40000 ,   19.0 h", out)
        self.assertIn("hours at 2110 an hour", out)

    def test_the_rate_flag_sets_the_hours(self):
        # Hand: 40000 / 1000 = 40.0 h.
        self.assertIn("today     games   40000 ,   40.0 h", self.run_cli("--rate", "1000"))


# Fixture paths for `decide`: (games, Wald LLR) at each printed block, the
# last where the log ended. The decisions are known by construction.
H1_EARLY = [(2000, 0.5), (4000, 1.8), (5000, 2.95)]
CAPPED = [(10000, -0.2), (11990, 0.3), (12000, -0.6), (12010, 0.1),
          (15990, -0.4), (16010, 0.2), (19990, 0.7), (20010, -0.1),
          (39990, 0.5), (40000, 0.40)]
CAPPED_AT_ZERO = [(20000, 1.0), (40000, 0.0)]
STOPPED = [(11990, 0.2), (15990, -0.3), (16784, -0.71)]
H0_AT_THE_CUT = [(6000, -1.0), (11990, -2.5), (12000, -2.96)]


class ReplayRules(unittest.TestCase):
    """Each rule on paths whose decision is known by construction."""

    def test_a_verdict_before_every_cut_is_the_verdict_for_every_wald_rule(self):
        for rule in ("today", "cap_sign", "cut12000", "cut16000", "cut20000"):
            self.assertEqual(sr.decide(rule, H1_EARLY, "H1"), ("H1", 5000, False), rule)

    def test_the_cap_reads_as_no_verdict_today_and_by_sign_otherwise(self):
        self.assertEqual(sr.decide("today", CAPPED, "none"), ("none", 40000, False))
        self.assertEqual(sr.decide("cap_sign", CAPPED, "none"), ("H1", 40000, False))

    def test_a_cut_reads_the_last_block_at_or_before_it(self):
        # The block at exactly 12000 is negative, the one before it positive.
        self.assertEqual(sr.decide("cut12000", CAPPED, "none"), ("H0", 12000, False))
        self.assertEqual(sr.decide("cut16000", CAPPED, "none"), ("H0", 16000, False))
        self.assertEqual(sr.decide("cut20000", CAPPED, "none"), ("H1", 20000, False))

    def test_zero_at_the_cap_is_h0(self):
        self.assertEqual(sr.sign_decision(0.0), "H0")
        self.assertEqual(sr.sign_decision(1e-12), "H1")
        self.assertEqual(sr.decide("cap_sign", CAPPED_AT_ZERO, "none"), ("H0", 40000, False))

    def test_a_log_stopped_short_is_censored_past_its_end(self):
        self.assertEqual(sr.decide("today", STOPPED, "none"), ("none", 16784, False))
        self.assertEqual(sr.decide("cut12000", STOPPED, "none"), ("H1", 12000, False))
        self.assertEqual(sr.decide("cut16000", STOPPED, "none"), ("H0", 16000, False))
        self.assertEqual(sr.decide("cut20000", STOPPED, "none"), (None, 16784, True))
        self.assertEqual(sr.decide("cap_sign", STOPPED, "none"), (None, 16784, True))

    def test_a_verdict_at_exactly_the_cut_is_the_verdict(self):
        self.assertEqual(sr.decide("cut12000", H0_AT_THE_CUT, "H0"), ("H0", 12000, False))

    def test_the_two_sprt_reads_its_two_statistics_the_right_way(self):
        a = sr.TWO_SPRT_A
        path = [(1000, 0.0), (2000, 0.0), (3000, 0.0)]
        up = [(1000, 0.1, -0.1), (2000, a - 0.01, -1.0), (3000, a + 0.01, -2.0)]
        down = [(1000, -0.1, 0.1), (2000, -1.0, a)]
        neither = [(1000, 0.1, 0.2), (2000, 0.3, 0.1), (3000, 1.0, 1.0)]
        self.assertEqual(sr.decide("two_sprt", path, "H1", up), ("H1", 3000, False))
        self.assertEqual(sr.decide("two_sprt", path[:2], "H0", down), ("H0", 2000, False))
        self.assertEqual(sr.decide("two_sprt", path, "none", neither), (None, 3000, True))

    def test_the_two_sprt_decides_by_sign_at_its_horizon(self):
        h = 2 * sr.TWO_SPRT_HORIZON_PAIRS
        path = [(h - 20, 0.0), (h, 0.0)]
        stars = [(h - 20, 1.0, 0.9), (h, 1.2, 1.5)]
        self.assertEqual(sr.decide("two_sprt", path, "none", stars), ("H0", h, False))
        both = [(h - 20, sr.TWO_SPRT_A + 0.2, sr.TWO_SPRT_A + 0.1)]
        self.assertEqual(sr.decide("two_sprt", path[:1], "none", both), ("H1", h - 20, False))


def stub_rng(outcomes):
    """An rng whose `choices` hands out a fixed sequence of pair outcomes."""
    class Stub(object):
        def __init__(self):
            self.position = 0

        def choices(self, population, cum_weights=None, k=1):
            chunk = outcomes[self.position:self.position + k]
            self.position += k
            if len(chunk) < k:
                raise AssertionError("the stub ran out of outcomes")
            return chunk
    return Stub()


@contextlib.contextmanager
def small_scale(cap_games, cuts, frontier, safety, horizon):
    saved = (sr.CAP_GAMES, sr.CUTS, ss.FRONTIER_CUTS, ss.SAFETY_PAIRS,
             sr.TWO_SPRT_HORIZON_PAIRS)
    sr.CAP_GAMES, sr.CUTS, ss.FRONTIER_CUTS = cap_games, cuts, frontier
    ss.SAFETY_PAIRS, sr.TWO_SPRT_HORIZON_PAIRS = safety, horizon
    try:
        yield
    finally:
        (sr.CAP_GAMES, sr.CUTS, ss.FRONTIER_CUTS, ss.SAFETY_PAIRS,
         sr.TWO_SPRT_HORIZON_PAIRS) = saved


def interleave(counts):
    """The outcomes in an even order: each prefix's counts as near the
    whole's proportions as integers allow."""
    n, have, sequence = sum(counts), [0] * 5, []
    for k in range(1, n + 1):
        i = max(range(5), key=lambda j: (k * counts[j] / float(n) - have[j], -j))
        have[i] += 1
        sequence.append(i)
    return sequence


def screen_of(counts):
    """The quadratic approximation the simulation screens with, by hand:
    n (t1 - t0) (t_hat - (t0 + t1) / 2), t_hat = (mean - 1/2) / sd."""
    n = sum(counts)
    mean = sum(k * c for k, c in enumerate(counts)) / (4.0 * n)
    var = sum(k * k * c for k, c in enumerate(counts)) / (16.0 * n) - mean * mean
    that = (mean - 0.5) / math.sqrt(var)
    return n * t_hand(5.0) * (that - t_hand(5.0) / 2.0), that, n


# A pair sequence whose exact Wald LLR first reaches ln 19 at a known pair.
# The pattern's mean pair score is 0.725; the crossing pair is found by the
# test itself from the exact LLR, and asserted as a precondition.
STRONG = [4, 3, 2, 3, 4, 1, 3, 2, 4, 3] * 40


class SimPath(unittest.TestCase):
    """One simulated path: the screen, the cap, the outcomes per rule."""

    def first_crossing(self, outcomes):
        counts = [0] * 5
        upper = sr.wald_bounds()[1]
        for n, o in enumerate(outcomes, 1):
            counts[o] += 1
            if n >= 2 and sr.llr(counts) >= upper:
                return n
        return None

    def test_a_crossing_at_exactly_the_cap_is_a_verdict(self):
        crossing = self.first_crossing(STRONG)
        self.assertIsNotNone(crossing)          # precondition
        self.assertLess(crossing, 300)
        with small_scale(2 * crossing, (), (), 10 ** 6, 10 ** 6):
            got = ss.simulate_path(stub_rng(STRONG + [2] * 2000), None, False,
                                   two_sprt=False)
        self.assertEqual(got[0], crossing)
        self.assertEqual(got[1], "H1")

    def test_the_two_sprt_is_read_every_ten_pairs(self):
        # Two drawn pairs ahead of the strong pattern put the first check
        # at which a 2-SPRT statistic reaches A at an odd multiple of ten
        # (the test finds it from the exact statistics, a precondition), so
        # a cadence of twenty would stop later.
        sequence = [2, 2] + STRONG
        counts, first = [0] * 5, None
        for n, o in enumerate(sequence, 1):
            counts[o] += 1
            if n % 10 == 0 and max(sr.two_sprt_llrs(counts)) >= sr.TWO_SPRT_A:
                first = n
                break
        self.assertIsNotNone(first)
        self.assertEqual(first % 20, 10)
        with small_scale(10 ** 6, (), (), 10 ** 6, 10 ** 6):
            got = ss.simulate_path(stub_rng(sequence + [2] * 2000), None, True)
        self.assertEqual(got[3:], (first, "H1"))

    def test_the_screen_stops_where_the_exact_llr_crosses(self):
        # [0, 60, 59, 2, 119] has an exact LLR of 2.94512, past ln 19, and a
        # quadratic approximation of 2.777, short of it (found by searching
        # random count vectors). Interleaved evenly, every shorter prefix
        # stays inside the bounds (the test checks it), so the exact LLR
        # first crosses at pair 240 while the approximation alone would not.
        counts = [0, 60, 59, 2, 119]
        sequence = interleave(counts)
        self.assertEqual(self.first_crossing(sequence), 240)       # precondition
        approx, _, _ = screen_of(counts)
        self.assertLess(approx, sr.wald_bounds()[1])               # precondition
        with small_scale(2000, (), (), 10 ** 6, 10 ** 6):
            got = ss.simulate_path(stub_rng(sequence + [2] * 2000), None, False,
                                   two_sprt=False)
        self.assertEqual(got[:2], (240, "H1"))

    def test_the_screens_self_check_by_hand(self):
        # The self-check the reading prints: the largest |exact - approx| /
        # envelope over every exact evaluation. Recomputed here pair by pair
        # on STRONG up to its crossing: the approximation from the counts'
        # population variance (screen_of's), the envelope by its formula
        # |approx| (|t_hat| + 0.02) + 1/n + 0.01, an exact evaluation where
        # approx +/- envelope reaches a bound, none counted where the
        # variance is zero (the screen has no t_hat there).
        lower, upper = sr.wald_bounds()
        counts, worst, evaluations = [0] * 5, 0.0, 0
        for n, o in enumerate(STRONG, 1):
            counts[o] += 1
            mean = sum(k * c for k, c in enumerate(counts)) / (4.0 * n)
            var = sum(k * k * c for k, c in enumerate(counts)) / (16.0 * n) - mean * mean
            if var <= 1e-12:
                exact = sr.llr(counts)
            else:
                that = (mean - 0.5) / math.sqrt(var)
                approx = n * t_hand(5.0) * (that - t_hand(5.0) / 2.0)
                env = abs(approx) * (abs(that) + 0.02) + 1.0 / n + 0.01
                if not (approx + env >= upper or approx - env <= lower):
                    continue
                exact = sr.llr(counts)
                worst = max(worst, abs(exact - approx) / env)
                evaluations += 1
            if exact >= upper or exact <= lower:
                break
        self.assertGreater(evaluations, 1)                             # precondition
        self.assertGreater(worst, 0.0)                                 # precondition
        stats = {}
        with small_scale(2000, (), (), 10 ** 6, 10 ** 6):
            ss.simulate_path(stub_rng(STRONG + [2] * 2000), None, False, two_sprt=False,
                             stats=stats)
        self.assertAlmostEqual(stats["worst"], worst, places=9)

    def test_a_sign_near_zero_is_read_from_the_exact_llr(self):
        # [0, 13237, 0, 0, 6763], 20000 pairs: the approximation reads
        # +0.0022 and the exact LLR -0.0024 (found by scanning skewed shapes
        # near the midpoint, where the profile likelihood's cubic term sets
        # the sign). Inside its envelope, so the sign must come from the
        # exact LLR: H0. Interleaved, the path stays near zero throughout.
        counts = [0, 13237, 0, 0, 6763]
        approx, that, n = screen_of(counts)
        self.assertGreater(approx, 0.0)                            # precondition
        self.assertLessEqual(sr.llr(counts), 0.0)                  # precondition
        self.assertLessEqual(approx, ss.envelope(approx, that, n))  # precondition
        with small_scale(40002, (40000,), (), 10 ** 6, 10 ** 6):
            got = ss.simulate_path(stub_rng(interleave(counts) + [2] * 2000), None,
                                   False, two_sprt=False)
        self.assertIsNone(got[0])
        self.assertEqual(got[2][20000], "H0")

    def test_the_screened_path_is_the_exact_path(self):
        # Small scale so the brute force (two constrained maxima at every
        # pair) stays under a second or two: cap 1200 games, cuts at 400
        # and 800, a frontier cut at 1000, 2-SPRT horizon at 700 pairs.
        with small_scale(1200, (400, 800), (1000,), 900, 700):
            for nelo, seed in ((-100.0, 1), (-40.0, 2), (0.0, 3), (60.0, 4), (100.0, 5)):
                cum = ss.cumulative(ss.distribution_at(nelo))
                stats = {}
                screened = ss.simulate_path(random.Random(seed), cum, True, stats=stats)
                brute = ss.simulate_path(random.Random(seed), cum, True,
                                         exact_every_pair=True)
                self.assertEqual(screened, brute, "at %g nElo" % nelo)
                self.assertLess(stats.get("worst", 0.0), ss.ENVELOPE_GUARD)

    def test_rule_outcomes_from_a_path(self):
        cap = sr.CAP_GAMES // 2
        signs = dict((g // 2, "H1") for g in sr.CUTS + ss.FRONTIER_CUTS)
        signs[cap] = "H0"
        early = ss.rule_outcomes((3000, "H1", {}, 4000, "H0"), True)
        self.assertEqual(early["today"], ("H1", 6000))
        self.assertEqual(early["cut12000"], ("H1", 6000))
        self.assertEqual(early["two_sprt"], ("H0", 8000))
        self.assertEqual(early["wald_nocap"], ("H1", 6000))
        at_cap = ss.rule_outcomes((cap, "H0", signs, 100, "H1"), False)
        self.assertEqual(at_cap["today"], ("H0", 2 * cap))
        self.assertEqual(at_cap["cut12000"], ("H1", 12000))
        late = ss.rule_outcomes((cap + 1, "H1", signs, 100, "H1"), True)
        self.assertEqual(late["today"], ("none", sr.CAP_GAMES))
        self.assertEqual(late["cap_sign"], ("H0", sr.CAP_GAMES))
        self.assertEqual(late["cut20000"], ("H1", 20000))
        self.assertEqual(late["wald_nocap"], ("H1", 2 * cap + 2))
        never = ss.rule_outcomes((None, None, signs, 100, "H1"), False)
        self.assertEqual(never["today"], ("none", sr.CAP_GAMES))
        self.assertNotIn("wald_nocap", never)

    def test_a_crossing_at_exactly_a_cut_is_the_verdict(self):
        # A path that crosses at pair 6000, the 12000-game cut's own
        # checkpoint, has no sign recorded there (`simulate_path` records a
        # sign only while the path is still inside the bounds), so the cut
        # must read the verdict, not a sign.
        signs = dict((p, "H1") for p in ss.sign_checkpoints() if p != 6000)
        self.assertIn(6000, ss.sign_checkpoints())                     # precondition
        got = ss.rule_outcomes((6000, "H0", signs, 100, "H1"), False)
        self.assertEqual(got["cut12000"], ("H0", 12000))
        self.assertEqual(got["cut8000"], ("H1", 8000))

    def test_the_two_sprt_stops_at_exactly_its_horizon(self):
        # Every pair drawn: both 2-SPRT statistics stay at 0, short of A at
        # every check (precondition), so only the horizon, 700 pairs here,
        # stops it, and their difference 0 reads H0.
        for n in (690, 700):
            self.assertLess(max(sr.two_sprt_llrs([0, 0, n, 0, 0])), sr.TWO_SPRT_A)
        with small_scale(1200, (), (), 10 ** 6, 700):
            got = ss.simulate_path(stub_rng([2] * 2000), None, False)
        self.assertEqual(got[3:], (700, "H0"))

    def test_the_uncapped_wald_runs_past_the_cap(self):
        # The cap five pairs before STRONG's crossing: the capped path stops
        # there undecided (precondition), the uncapped one runs on to it.
        crossing = self.first_crossing(STRONG)
        self.assertIsNotNone(crossing)                                 # precondition
        with small_scale(2 * (crossing - 5), (), (), 10 ** 6, 10 ** 6):
            capped = ss.simulate_path(stub_rng(STRONG + [2] * 2000), None, False,
                                      two_sprt=False)
            uncapped = ss.simulate_path(stub_rng(STRONG + [2] * 2000), None, True,
                                        two_sprt=False)
        self.assertEqual(capped[:2], (None, None))                     # precondition
        self.assertEqual(uncapped[:2], (crossing, "H1"))

    def test_the_shifted_distribution_has_the_asked_nelo(self):
        for nelo in (-2.5, 0.0, 2.5, 5.0, 60.0):
            p = ss.distribution_at(nelo)
            self.assertAlmostEqual(ss.model_nelo(p), nelo, places=7)
        self.assertAlmostEqual(ss.logistic_elo(ss.distribution_at(0.0)), 0.0, places=7)
        self.assertGreater(ss.logistic_elo(ss.distribution_at(5.0)), 0.0)


class SimRuns(unittest.TestCase):
    """Seeds, batches and jobs: the same input gives the same output."""

    def test_the_seed_is_threaded(self):
        _, one, _ = ss.run_batch((60.0, 0, 6, False, 11))
        _, again, _ = ss.run_batch((60.0, 0, 6, False, 11))
        _, other, _ = ss.run_batch((60.0, 0, 6, False, 12))
        self.assertEqual(one, again)
        self.assertNotEqual(one["today"][4], other["today"][4])

    def test_every_batch_and_truth_has_its_own_seed(self):
        tasks = ss.tasks_for((0.0, 2.5, 5.0), 30, False, 7)
        seeds = [task[4] for task in tasks]
        self.assertEqual(len(seeds), len(set(seeds)))
        self.assertEqual(len(tasks), 3 * ss.BATCHES)
        self.assertTrue(all(task[2] == 3 for task in tasks))

    def test_the_output_does_not_depend_on_jobs(self):
        tasks = [(60.0, 0, 4, False, 21), (80.0, 1, 4, False, 22)]
        self.assertEqual(ss.run_tasks(tasks, 1), ss.run_tasks(tasks, 2))

    def test_summary_reads_its_sums(self):
        # Hand: four paths, H1 on two, games 10, 20, 30, 40.
        row = [4, 2, 1, 1, 100.0, 3000.0, 0.0, 0.0, 0.0]
        s = ss.summary(row)
        self.assertEqual(s["p_h1"], 0.5)
        self.assertEqual(s["games"], 25.0)
        self.assertAlmostEqual(s["se_games"], math.sqrt(125.0 / 3.0), places=12)

    def test_summary_errors_by_hand(self):
        # Hand: the same four paths, games against today's -30, -10, 0, 0
        # (sum -40, sum of squares 1000). P(H1) 0.5 over 4 paths: se
        # sqrt(0.5 x 0.5 / 4) = 0.25. Games saved: mean -10, variance
        # 1000 / 4 - 100 = 150, se sqrt(150 / 3) = sqrt(50).
        s = ss.summary([4, 2, 1, 1, 100.0, 3000.0, 2.0, -40.0, 1000.0])
        self.assertEqual(s["se_p"], 0.25)
        self.assertEqual((s["p_h0"], s["p_none"]), (0.25, 0.25))
        self.assertEqual(s["d_games"], -10.0)
        self.assertAlmostEqual(s["se_d_games"], math.sqrt(50.0), places=12)

    def test_the_paired_difference_and_its_error_by_hand(self):
        # Hand: 20 paths over 10 batches; the rule says H1 on all 20, today
        # on 10, so 10 paths differ by 1: difference 0.5, mean square 0.5,
        # variance 0.25, error sqrt(0.25 / 19).
        table = dict(((0.0, b), {"r": [2, 2, 0, 0, 0, 0, 1, 0, 0],
                                 "today": [2, 1, 1, 0, 0, 0, 0, 0, 0]})
                     for b in range(ss.BATCHES))
        diff, se = ss.paired_p_difference(table, 0.0, "r")
        self.assertAlmostEqual(diff, 0.5, places=12)
        self.assertAlmostEqual(se, math.sqrt(0.25 / 19.0), places=12)

    def test_the_batch_means_error_by_hand(self):
        # Hand: 1..10 has mean 5.5 and squared deviations summing to 82.5;
        # the error of the mean is sqrt(82.5 / 9 / 10).
        self.assertAlmostEqual(ss.batch_error([float(v) for v in range(1, 11)]),
                               math.sqrt(82.5 / 90.0), places=12)

    def test_the_aa_counts_are_the_aa_files(self):
        # AA_COUNTS is a golden read from the A/A's evidence file; hold the
        # two equal, so the model's input cannot drift from the file.
        with open(os.path.join(ROOT, ss.AA_FILE)) as handle:
            found = re.findall(r"pentanomial \[([0-9, ]*)\]", handle.read())
        self.assertEqual(len(found), 1)                                # precondition
        self.assertEqual(tuple(int(c) for c in found[0].split(",")), ss.AA_COUNTS)


class EloPerHour(unittest.TestCase):
    """The prior's arithmetic on a table whose answer is derived by hand."""

    def test_two_points_by_hand(self):
        # Hand: half the candidates at 0 (P(H1) 0.1, 20000 games), half at
        # 10 (P(H1) 0.9, 4000 games), logistic Elo 7 at 10. E[games] = 12000,
        # E[e 1{H1}] = 0.5 x 10 x 0.9 = 4.5, so 2110 x 4.5 / 12000 = 0.79125
        # nElo an hour; Elo 0.5 x 7 x 0.9 = 3.15, so 0.553875 an hour.
        table = {}
        for b in range(ss.BATCHES):
            table[(0.0, b)] = {"r": [10, 1, 9, 0, 200000.0, 0.0, 0.0, 0.0, 0.0]}
            table[(10.0, b)] = {"r": [10, 9, 1, 0, 40000.0, 0.0, 0.0, 0.0, 0.0]}
        prior = ([0.5, 0.5], [0.0, 5.0], [0.0, 3.5])
        per_hour, elo_hour, games, shipped = ss.elo_per_hour(table, "r", [0.0, 10.0], prior)
        self.assertAlmostEqual(per_hour, 0.79125, places=12)
        self.assertAlmostEqual(elo_hour, 0.553875, places=12)
        self.assertAlmostEqual(games, 12000.0, places=9)
        self.assertAlmostEqual(shipped, 4.5, places=12)
        one = ss.elo_per_hour(table, "r", [0.0, 10.0], prior, [3])
        self.assertAlmostEqual(one[0], 0.79125, places=12)


class Calibration(unittest.TestCase):
    """The 2-SPRT's boundary, read off a path's records."""

    def test_decision_at_reads_the_first_record_past_a(self):
        # Records (previous maximum, L0, L1): L1 reaches 1.8 first, then
        # L0 reaches 2.6.
        records = [(-math.inf, 0.5, 1.8), (1.8, 2.6, 0.1)]
        self.assertEqual(ss.decision_at(records, 1.7), "H0")
        self.assertEqual(ss.decision_at(records, 2.0), "H1")
        self.assertEqual(ss.decision_at([(-math.inf, 2.4, 2.2)], 2.0), "H1")
        self.assertEqual(ss.decision_at([(-math.inf, 2.2, 2.4)], 2.0), "H0")
        with self.assertRaises(ValueError):
            ss.decision_at(records, 3.0)

    def test_calibration_paths_drift_toward_h0_at_elo0(self):
        records = ss.calibration_records((5, 200, 1.6, 3.0))
        share = sum(1 for r in records if ss.decision_at(r, 2.3) == "H1") / 200.0
        self.assertLess(share, 0.2)


class PriorFits(unittest.TestCase):
    """The two prior forms on data whose answer is known by construction."""

    def test_two_class_finds_its_share_and_size(self):
        # 30 estimates at 0 and 10 at 20, all with s = 0.5: the classes do
        # not overlap, so pi = 30 / 40 and d = 20.
        data = [(0.0, 0.5)] * 30 + [(20.0, 0.5)] * 10
        (share, size), _ = ss.fit_two_class(data)
        self.assertAlmostEqual(share, 0.75, places=3)
        self.assertAlmostEqual(size, 20.0, places=3)

    def test_the_mixture_deconvolves_its_spread(self):
        # Two far clusters, -1, 0, 1 and 19, 20, 21, ten each, s = 0.1: each
        # component's ML variance is mean(x^2) - s^2 = 2/3 - 0.01, so tau =
        # sqrt(0.65667) = 0.81035, w = 1/2, means 0 and 20.
        data = [(x, 0.1) for x in (-1.0, 0.0, 1.0)] * 10 + [(x, 0.1) for x in (19.0, 20.0, 21.0)] * 10
        (w, m1, m2, tau1, tau2), _ = ss.fit_mixture(data)
        self.assertAlmostEqual(w, 0.5, places=3)
        self.assertAlmostEqual(m1, 0.0, places=3)
        self.assertAlmostEqual(m2, 20.0, places=3)
        self.assertAlmostEqual(tau1, math.sqrt(2.0 / 3.0 - 0.01), places=3)
        self.assertAlmostEqual(tau2, math.sqrt(2.0 / 3.0 - 0.01), places=3)

    def test_point_weights_interpolate_and_hold_flat_past_the_ends(self):
        grid = [0.0, 10.0, 20.0]
        self.assertEqual(ss.point_weights(grid, [(5.0, 1.0)]), [0.5, 0.5, 0.0])
        self.assertEqual(ss.point_weights(grid, [(25.0, 1.0)]), [0.0, 0.0, 1.0])
        self.assertEqual(ss.point_weights(grid, [(-5.0, 2.0)]), [2.0, 0.0, 0.0])

    def test_hat_weights_integrate_a_uniform_density(self):
        # Hand: uniform 0.1 on [0, 10) over the grid {0, 10}: each hat
        # integrates to 0.5.
        weights = ss.hat_weights([0.0, 10.0], lambda e: 0.1 if 0.0 <= e < 10.0 else 0.0,
                                 lo=-5.0, hi=15.0, step=0.01)
        self.assertAlmostEqual(weights[0], 0.5, places=2)
        self.assertAlmostEqual(weights[1], 0.5, places=2)

    def test_hat_weights_hold_flat_past_the_ends(self):
        # Hand: all the mass below the grid's bottom lands on its first
        # point, all of it above its top on its last.
        below = ss.hat_weights([0.0, 10.0], lambda e: 0.1 if -10.0 <= e < 0.0 else 0.0,
                               lo=-15.0, hi=15.0, step=0.01)
        above = ss.hat_weights([0.0, 10.0], lambda e: 0.1 if 10.0 < e <= 20.0 else 0.0,
                               lo=-5.0, hi=25.0, step=0.01)
        self.assertAlmostEqual(below[0], 1.0, places=2)
        self.assertAlmostEqual(below[1], 0.0, places=12)
        self.assertAlmostEqual(above[0], 0.0, places=12)
        self.assertAlmostEqual(above[1], 1.0, places=2)

    def test_each_fit_keeps_its_best_start(self):
        # nelder_mead stubbed: start k comes back as a theta of the stub's
        # own, valued 3, 1, 4, 2, ... in call order, so the second start
        # wins by construction whatever the starts are.
        def stub(thetas):
            calls = []

            def fake(f, start, scale, **kwargs):
                k = len(calls)
                calls.append(k)
                return list(thetas(k)), ([3.0, 1.0, 4.0, 2.0][k] if k < 4 else 5.0 + k)
            return fake, calls

        fake, calls = stub(lambda k: (0.0, -2.0 + k, 15.0, 0.0, 1.0))
        with mock.patch.object(ss, "nelder_mead", fake):
            fit, ll = ss.fit_mixture([(0.0, 1.0)])
        self.assertGreaterEqual(len(calls), 3)                         # precondition
        self.assertEqual(fit, (0.5, -1.0, 15.0, 1.0, math.e))
        self.assertEqual(ll, -1.0)
        fake, calls = stub(lambda k: (0.0, 10.0 + k))
        with mock.patch.object(ss, "nelder_mead", fake):
            fit, ll = ss.fit_two_class([(0.0, 1.0)])
        self.assertGreaterEqual(len(calls), 3)                         # precondition
        self.assertEqual((fit, ll), ((0.5, 11.0), -1.0))


class PriorStage(unittest.TestCase):
    """From the ledger's rows to the weights `elo_per_hour` reads, on
    fixture rows: the fits are stubbed, so every weight is known by hand."""

    def build(self, fit_b, fit_a, rows, grid, elo_value):
        seen = []

        def mixture(estimates):
            seen.append(("B", estimates))
            return fit_b, -1.0

        def two_class(estimates):
            seen.append(("A", estimates))
            return fit_a, -2.0
        with mock.patch.object(ss, "fit_mixture", mixture), \
                mock.patch.object(ss, "fit_two_class", two_class):
            return ss.build_prior(rows, grid, elo_value), seen

    def test_the_fits_get_each_rows_nelo_and_half_width_over_1_96(self):
        rows = [("S1", 2.0, 3.92), ("S2", -7.5, 9.8)]
        prior, seen = self.build((0.5, 0.0, 20.0, 1.0, 2.0), (0.25, 20.0), rows,
                                 [0.0, 10.0, 20.0], lambda e: e)
        self.assertEqual([form for form, _ in seen], ["B", "A"])
        for _, estimates in seen:
            self.assertEqual([x for x, _ in estimates], [2.0, -7.5])
            self.assertAlmostEqual(estimates[0][1], 2.0, places=12)
            self.assertAlmostEqual(estimates[1][1], 5.0, places=12)
        self.assertEqual((prior["ll_b"], prior["ll_a"]), (-1.0, -2.0))
        self.assertEqual(prior["fit_a"], (0.25, 20.0))

    def test_form_a_ships_only_its_effect_class(self):
        # Hand: share 0.25 at 0, 0.75 at 20, both grid points; logistic Elo
        # 3e + 1. P(e): 0.25 and 0.75. e P(e): 0 and 0.75 x 20 = 15. Elo(e)
        # P(e): 0.25 x 1 = 0.25 and 0.75 x 61 = 45.75.
        prior, _ = self.build((0.5, 0.0, 20.0, 1.0, 2.0), (0.25, 20.0), [("S1", 1.0, 1.0)],
                              [0.0, 10.0, 20.0], lambda e: 3.0 * e + 1.0)
        weights, e_weights, elo_weights = prior["priors"]["A"]
        self.assertEqual(weights, [0.25, 0.0, 0.75])
        self.assertEqual(e_weights, [0.0, 0.0, 15.0])
        self.assertEqual(elo_weights, [0.25, 0.0, 45.75])

    def test_form_b_integrates_its_mixture(self):
        # Hand: the hats sum to 1 everywhere (flat past the ends), so each
        # list sums to an integral of the mixture 0.25 N(0, 1) + 0.75 N(20,
        # 2^2) (unequal weights, so w and 1 - w cannot be swapped unseen):
        # mass 1, mean 15, and E[3e + 1] = 46. Its mesh is the default, no
        # component reaching 12 sds past [-400, 700].
        prior, _ = self.build((0.25, 0.0, 20.0, 1.0, 2.0), (0.25, 20.0), [("S1", 1.0, 1.0)],
                              [-10.0, 0.0, 10.0, 20.0, 30.0], lambda e: 3.0 * e + 1.0)
        weights, e_weights, elo_weights = prior["priors"]["B"]
        self.assertAlmostEqual(sum(weights), 1.0, places=9)
        self.assertAlmostEqual(sum(e_weights), 15.0, places=9)
        self.assertAlmostEqual(sum(elo_weights), 46.0, places=9)
        self.assertEqual(prior["mesh"], (-400.0, 700.0))

    def test_form_b_integrates_over_its_own_mesh(self):
        # Hand: 0.25 N(-300, 100^2) + 0.75 N(300, 100^2) reaches -300 - 1200
        # = -1500 below and 300 + 1200 = 1500 above, so all three lists run
        # over [-1500, 1500], past which each component holds Phi(-12),
        # about 2e-33. Sums: mass 1, mean 0.25 x -300 + 0.75 x 300 = 150,
        # E[3e + 1] = 451. On the default [-400, 700] instead, 0.25 Phi(-1),
        # about 0.04, of the mass would be cut below.
        prior, _ = self.build((0.25, -300.0, 300.0, 100.0, 100.0), (0.25, 20.0),
                              [("S1", 1.0, 1.0)], [-10.0, 0.0, 10.0],
                              lambda e: 3.0 * e + 1.0)
        weights, e_weights, elo_weights = prior["priors"]["B"]
        self.assertEqual(prior["mesh"], (-1500.0, 1500.0))
        self.assertAlmostEqual(sum(weights), 1.0, places=9)
        self.assertAlmostEqual(sum(e_weights), 150.0, places=7)
        self.assertAlmostEqual(sum(elo_weights), 451.0, places=7)

    def test_the_mixtures_density_by_hand(self):
        # Hand, each component alone at the other's far side. At 20 under
        # 0.25 N(0, 1) + 0.75 N(20, 2^2): 0.75 / (2 sqrt(2 pi)); the first
        # component adds 0.25 phi(20), about 1e-88. At 0 under 0.25 N(0,
        # 3^2) + 0.75 N(20, 2^2): 0.25 / (3 sqrt(2 pi)); the second adds
        # 0.75 phi(10) / 2, about 3e-23. Both far below places=12.
        root = math.sqrt(2.0 * math.pi)
        self.assertAlmostEqual(ss.mixture_density((0.25, 0.0, 20.0, 1.0, 2.0))(20.0),
                               0.75 / (2.0 * root), places=12)
        self.assertAlmostEqual(ss.mixture_density((0.25, 0.0, 20.0, 3.0, 2.0))(0.0),
                               0.25 / (3.0 * root), places=12)

    def test_the_mixtures_mass_with_unequal_spreads(self):
        # Hand, 0.25 N(0, 1) + 0.75 N(20, 2^2), Phi by erf. Below 1: 0.25
        # Phi(1); the second component adds 0.75 Phi(-9.5), about 8e-22.
        # Below 21: 0.25 + 0.75 Phi(0.5); the first falls short of 0.25 by
        # 0.25 Phi(-21), about 8e-99. In [-1, 1]: 0.25 (Phi(1) - Phi(-1)),
        # the second adding under 8e-22. In [19, 21]: 0.75 (Phi(0.5) -
        # Phi(-0.5)), the first adding about 2e-81. Finite lower ends, so a
        # component's lower cdf is read too.
        def phi(z):
            return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))
        fit = (0.25, 0.0, 20.0, 1.0, 2.0)
        self.assertAlmostEqual(ss.mixture_mass(fit, -math.inf, 1.0), 0.25 * phi(1.0), places=12)
        self.assertAlmostEqual(ss.mixture_mass(fit, -math.inf, 21.0), 0.25 + 0.75 * phi(0.5),
                               places=12)
        self.assertAlmostEqual(ss.mixture_mass(fit, -1.0, 1.0), 0.25 * (phi(1.0) - phi(-1.0)),
                               places=12)
        self.assertAlmostEqual(ss.mixture_mass(fit, 19.0, 21.0),
                               0.75 * (phi(0.5) - phi(-0.5)), places=12)

    def test_the_mesh_reads_each_components_own_spread(self):
        # Hand: N(300, 100^2) reaches 300 - 1200 = -900 below and 300 +
        # 1200 = 1500 above, past both defaults, whichever component it is;
        # the other, N(0, 1), reaches only 12 either side.
        self.assertEqual(ss.mixture_mesh((0.5, 0.0, 300.0, 1.0, 100.0)), (-900.0, 1500.0))
        self.assertEqual(ss.mixture_mesh((0.5, 300.0, 0.0, 100.0, 1.0)), (-900.0, 1500.0))

    def test_the_mesh_widens_to_twelve_sds(self):
        # Hand, one side widened at a time: N(300, 40^2) reaches 300 + 480
        # = 780 above and only -180 below; N(-300, 40^2) reaches -780 below
        # and only 180 above.
        self.assertEqual(ss.mixture_mesh((0.5, 0.0, 300.0, 1.0, 40.0)), (-400.0, 780.0))
        self.assertEqual(ss.mixture_mesh((0.5, -300.0, 0.0, 40.0, 1.0)), (-780.0, 700.0))

    def test_the_mixtures_mass_by_hand(self):
        # Hand: 0.25 N(0, 1) + 0.75 N(20, 1): below 10 lies 0.25 to within
        # 0.75 Phi(-10), about 6e-24; below 0 lies 0.125.
        fit = (0.25, 0.0, 20.0, 1.0, 1.0)
        self.assertAlmostEqual(ss.mixture_mass(fit, -math.inf, 10.0), 0.25, places=12)
        self.assertAlmostEqual(ss.mixture_mass(fit, -math.inf, 0.0), 0.125, places=12)
        self.assertAlmostEqual(ss.mixture_mass(fit, 10.0, math.inf), 0.75, places=12)

    def test_logistic_elo_beyond_the_grid_is_proportional(self):
        # Hand, with elo_at(e) = 2e + 0.5 on the grid [-60, 200]: at -120,
        # -120 x elo_at(-60) / -60 = -239; at 400, 400 x 400.5 / 200 = 801;
        # inside, and at the ends, elo_at itself.
        value = ss.elo_beyond_ends([-60.0, 0.0, 200.0], lambda e: 2.0 * e + 0.5)
        self.assertEqual(value(-120.0), -239.0)
        self.assertEqual(value(400.0), 801.0)
        self.assertEqual(value(10.0), 20.5)
        self.assertEqual((value(-60.0), value(200.0)), (-119.5, 400.5))


class LedgerCoupling(unittest.TestCase):
    """The prior stage's four calls into tools/ledger.py, with no git call:
    `read_commits` is replaced by a mock with its own signature (autospec),
    so a rename of it, or a required argument added to it, goes red here."""

    def estimates(self, git_rows):
        with mock.patch.object(ledger, "read_commits", autospec=True,
                               return_value=git_rows) as commits:
            rows = ss.ledger_estimates()
        commits.assert_called_once_with()
        return rows

    def test_the_seeds_0_5_rows(self):
        # GOLDEN: the seed's twelve {0, 5} rows' nElo cells, the first S093
        # v1 at 13.63 +/- 8.50 and the last S098 v3 leg 1 at 7.44 +/- 5.65.
        # Re-derive with (`python3 tools/ledger.py --no-git` prints the same
        # rows' bounds without their nElo):
        #     awk -F'\t' '$5 == "{0, 5}" {print $1 " | " $8}' adocs/data/ledger_seed.tsv
        # The seed is written once and never rewritten (DEC-220), so these
        # move only if the seed's format or ledger.py's parsing does.
        rows = self.estimates([])
        self.assertEqual(len(rows), 12)
        self.assertEqual(rows[0], ("S093 v1", 13.63, 8.5))
        self.assertEqual(rows[-1], ("S098 v3 leg 1", 7.44, 5.65))

    def test_only_the_0_5_rows_of_the_git_log_are_kept(self):
        # Fixture rows in read_commits' cell format: only S992 is {0, 5};
        # {0, 10} shares elo0 and {-5, 5} shares elo1 with it.
        git_rows = [{"run": "S990", "bounds": "{0, 10}", "nelo": "+20.00 +/- 9.00"},
                    {"run": "S991", "bounds": "{-5, 0}", "nelo": "-1.00 +/- 4.00"},
                    {"run": "S992", "bounds": "{0, 5}", "nelo": "+3.00 +/- 2.50"},
                    {"run": "S993", "bounds": "{-5, 5}", "nelo": "+0.50 +/- 3.00"}]
        rows = self.estimates(git_rows)
        self.assertEqual(len(rows), 13)
        self.assertEqual(rows[-1], ("S992", 3.0, 2.5))


class Frontier(unittest.TestCase):
    """The unread frontier's flags: dominance with ties, by hand."""

    def test_ties_on_either_axis(self):
        # b ties a's P(H1) with fewer nElo an hour, c ties a's nElo an hour
        # with a higher P(H1): both dominated by a. e equals a: neither
        # dominates the other. d has the lowest P(H1): on the frontier.
        points = [("a", 0.10, 2.0), ("b", 0.10, 1.9), ("c", 0.12, 2.0),
                  ("d", 0.05, 1.0), ("e", 0.10, 2.0)]
        self.assertEqual(ss.frontier(points), [True, False, False, True, True])


if __name__ == "__main__":
    unittest.main(verbosity=1)
