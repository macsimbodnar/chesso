#!/usr/bin/env python3
"""The gate on tools/spsa_driver.py. S084.

WHY A SYNTHETIC OBJECTIVE AND NOT GAMES. A driver tested by playing games cannot
tell a bug in itself from noise in the objective at any budget this machine can
afford: a sign error, a decayed-to-nothing step and a parameter that does not
matter all produce the same flat trajectory. A quadratic with a known optimum
costs a second, and every one of those three fails it loudly.

WHAT THE SYNTHETIC OBJECTIVE IS NOT. It is deliberately steeper than a real
search parameter -- 225 Elo between the start point and the optimum, where a
real parameter is worth a few. That is a property of the gate, not a claim about
the engine: the point is to resolve the iteration's correctness in a second of
CPU, and a realistic Elo scale would need fishtest's budget to resolve anything
at all. S085's budget is set from the real objective, and nothing here predicts
it.

THE CONSTANTS ARE MEASURED, NOT INHERITED (DEC-084). The convergence run below
uses r_end = 0.008 because 0.002 -- the seed value from OpenBench and the
fishtest era -- moves this objective 2 % of the way to its optimum in 20000
pairs and would pass no criterion worth writing:

    r_end 0.002  max axis error 293 of 300   final strength -21.8 Elo
    r_end 0.008  max axis error  28 of 300   final strength  -0.9 Elo
    r_end 0.050  max axis error 221 of 300   final strength  -6.2 Elo

The last row is fishtest RFC #535's operational complaint measured here: an
oversized end value does not decay away, because the end-value parametrisation
means the step size only shrinks by about 1.6x across the whole run.

The tolerances are the distribution's, not this seed's. Over seeds 1 to 10 the
worst axis error was 65.9 against the 75 the criterion allows, and the worst
final strength -3.96 Elo against the 5 allowed. A tolerance that only held for
one seed would break the day anything changes how many random numbers an
iteration draws.
"""

import contextlib
import hashlib
import io
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import spsa_driver as sd  # noqa: E402

DRIVER = os.path.join(ROOT, "tools", "spsa_driver.py")

# One objective, used by every convergence case here. Five parameters on [0,
# 1000] starting at 500, with the optimum 300 off in alternating directions so a
# driver that moves every axis the same way cannot pass.
RANGE_HI = 1000.0
START = 500.0
OFFSETS = [300.0, -300.0, 300.0, -300.0, 300.0]
OPTIMUM = [START + o for o in OFFSETS]
INITIAL_ERROR = 300.0

SIM = {"optimum": OPTIMUM, "weights": [500.0] * 5, "sigmas": [1000.0] * 5,
       "draw_rate": 0.5}


def config(iterations=5000, pairs=4, r_end=0.008, c_end=50.0, seed=1,
           hi=RANGE_HI, count=5):
    return sd.Config({
        "iterations": iterations, "pairs_per_iter": pairs, "seed": seed,
        "r_end": r_end,
        "params": [{"name": f"P{i}", "start": START, "min": 0, "max": hi,
                    "c_end": c_end} for i in range(count)]})


def tail_mean(rundir, count, fraction=0.1):
    """Mean of each parameter column over the last `fraction` of iterations.

    A single final value is one draw from a random walk; SPSA's answer is the
    neighbourhood it settled in, which is what fishtest reads too."""
    with open(os.path.join(rundir, "trajectory.tsv")) as fh:
        rows = fh.read().splitlines()[1:]
    tail = rows[-max(1, int(len(rows) * fraction)):]
    cols = [[float(r.split("\t")[-count + i]) for r in tail] for i in range(count)]
    return [sum(c) / len(c) for c in cols]


class TestSchedule(unittest.TestCase):
    def test_end_values_are_reached_exactly(self):
        """The whole point of the end-value parametrisation: c_end and r_end are
        what the schedule holds at the last iteration, so they mean something
        without re-deriving Spall's constants per iteration count."""
        for iterations in (1, 2, 100, 5000):
            cfg = config(iterations=iterations)
            c_scale, r_k = sd.schedule(iterations - 1, cfg)
            self.assertAlmostEqual(c_scale, 1.0, places=12)
            self.assertAlmostEqual(r_k, cfg.r_end, places=12)

    def test_c_decays_and_r_grows(self):
        """c_k falls with gamma = 0.101 and r_k rises, because a_k decays faster
        than c_k squared. A driver whose step size collapsed early would look
        converged; this is the shape that keeps it moving."""
        cfg = config(iterations=5000)
        first_c, first_r = sd.schedule(0, cfg)
        last_c, last_r = sd.schedule(4999, cfg)
        self.assertGreater(first_c, last_c)
        self.assertLess(first_r, last_r)


class TestConfigRefusals(unittest.TestCase):
    def test_integer_c_end_below_half_is_refused(self):
        """round(x + 0.4) == round(x - 0.4) for most x, so the axis would be
        perturbed and never move. OpenBench enforces the same floor."""
        with self.assertRaises(sd.ConfigError) as ctx:
            config(c_end=0.4)
        self.assertIn("0.5", str(ctx.exception))
        config(c_end=0.5)  # the boundary itself is allowed

    def test_start_outside_bounds_is_refused(self):
        with self.assertRaises(sd.ConfigError):
            sd.Config({"iterations": 10, "pairs_per_iter": 1, "params": [
                {"name": "P", "start": 2000, "min": 0, "max": 1000, "c_end": 8}]})

    def test_inverted_bounds_are_refused(self):
        with self.assertRaises(sd.ConfigError):
            sd.Config({"iterations": 10, "pairs_per_iter": 1, "params": [
                {"name": "P", "start": 5, "min": 10, "max": 1, "c_end": 8}]})

    def test_duplicate_parameter_is_refused(self):
        with self.assertRaises(sd.ConfigError):
            sd.Config({"iterations": 10, "pairs_per_iter": 1, "params": [
                {"name": "P", "start": 5, "min": 0, "max": 10, "c_end": 8},
                {"name": "P", "start": 5, "min": 0, "max": 10, "c_end": 8}]})

    def test_narrow_range_warns(self):
        """Not fatal, but the early gradient is noise: theta+c and theta-c both
        clamp to the same bound, so the pair measures the same engine twice."""
        cfg = sd.Config({"iterations": 5000, "pairs_per_iter": 1, "params": [
            {"name": "P", "start": 500, "min": 460, "max": 540, "c_end": 50}]})
        self.assertTrue(any("narrower" in w for w in cfg.warnings()))
        self.assertEqual(config().warnings(), [])


class TestConvergence(unittest.TestCase):
    def test_converges_to_the_known_optimum(self):
        with tempfile.TemporaryDirectory() as d:
            cfg = config()
            sd.run(cfg, d, sim_spec=SIM)
            means = tail_mean(d, len(cfg.params))
            errors = [abs(m - o) for m, o in zip(means, OPTIMUM)]
            obj = sd.SimObjective(SIM, cfg.params, None)
            for i, err in enumerate(errors):
                self.assertLess(err, 0.25 * INITIAL_ERROR,
                                f"axis {i} ended {err:.1f} from the optimum, "
                                f"having started {INITIAL_ERROR:.0f} away")
            self.assertGreater(obj.strength(means), -5.0)
            self.assertAlmostEqual(obj.strength(OPTIMUM), 0.0, places=12)

    def test_flipped_sign_fails_the_same_criterion(self):
        """The reason the gate exists. A downhill run looks exactly like a run:
        same trajectory file, same schedules, same pair scores. Only the
        objective knows, so the same criterion is asserted to FAIL here -- a
        driver that passed both would be measuring nothing."""
        with tempfile.TemporaryDirectory() as d:
            cfg = config()
            sd.run(cfg, d, sim_spec=SIM, flip_sign=True)
            means = tail_mean(d, len(cfg.params))
            errors = [abs(m - o) for m, o in zip(means, OPTIMUM)]
            obj = sd.SimObjective(SIM, cfg.params, None)
            self.assertTrue(all(e > 0.25 * INITIAL_ERROR for e in errors),
                            f"a flipped update still converged: {errors}")
            self.assertLess(obj.strength(means), obj.strength([START] * 5),
                            "a flipped update ended no worse than it started")


class TestClamp(unittest.TestCase):
    def test_optimum_outside_a_bound_pins_at_the_bound(self):
        """An out-of-range setoption is refused rather than clamped by the
        engine. S137 makes the refusal audible over UCI, but only after the value
        was sent, so an unclamped driver still plays its games against a
        silently-default parameter. Every recorded value stays in range and the
        axis whose optimum is unreachable sits on its bound."""
        sim = dict(SIM)
        sim["optimum"] = [1400.0] + OPTIMUM[1:]
        with tempfile.TemporaryDirectory() as d:
            cfg = config(iterations=2000)
            theta = sd.run(cfg, d, sim_spec=sim)
            # The float theta and not only what was sent. A clamp applied at the
            # UCI boundary alone lets the internal value wind up thousands
            # outside its range while the trajectory prints a tidy bound, and
            # the axis then sits unresponsive for as many iterations as it took
            # to drift out.
            for i, p in enumerate(cfg.params):
                self.assertGreaterEqual(theta[i], p.lo)
                self.assertLessEqual(theta[i], p.hi)
            with open(os.path.join(d, "trajectory.tsv")) as fh:
                rows = fh.read().splitlines()[1:]
            count = len(cfg.params)
            for row in rows:
                for i, cell in enumerate(row.split("\t")[-count:]):
                    self.assertGreaterEqual(float(cell), cfg.params[i].lo)
                    self.assertLessEqual(float(cell), cfg.params[i].hi)
            self.assertGreater(tail_mean(d, count)[0], 0.95 * RANGE_HI)

    def test_perturbations_are_clamped_too(self):
        """theta can sit inside its range while theta+c does not. Both sides of
        the pair are what gets sent, so both are what has to be legal."""
        p = sd.Param({"name": "P", "start": 1000, "min": 0, "max": 1000,
                      "c_end": 50})
        self.assertEqual(p.uci_value(1000 + 136.0), 1000)
        self.assertEqual(p.uci_value(-4.0), 0)
        self.assertEqual(p.uci_value(74.6), 75)


class TestMatchParsing(unittest.TestCase):
    # Verbatim from `fastchess alpha 1.8.2 20260729-74deac2`, the installed
    # build, playing build-tune against itself at tc=1+0.01 on 2026-08-20. A
    # parser tested against a hand-written string tests the hand.
    OUTPUT = """Started game 1 of 4 (plus vs minus)
Finished game 2 (minus vs plus): 0-1 {Black mates}
--------------------------------------------------
Results of plus vs minus (1+0.01, 1t, 16MB, 8moves_v3.pgn):
Elo: -0.00 +/- 296.58, nElo: 0.00 +/- 340.48
LOS: 50.00 %, DrawRatio: 0.00 %, PairsRatio: 1.00
Games: 4, Wins: 1, Losses: 1, Draws: 2, Points: 2.0 (50.00 %)
Ptnml(0-2): [0, 1, 0, 1, 0], WL/DD Ratio: -nan
--------------------------------------------------
Finished match
"""

    def test_parses_wins_losses_and_pentanomial(self):
        res = sd.parse_match(self.OUTPUT)
        self.assertEqual((res.wins, res.losses, res.draws), (1, 1, 2))
        self.assertEqual(res.ptnml, [0, 1, 0, 1, 0])
        self.assertEqual(res.y, 0)
        res.check(pairs=2)

    def test_missing_games_are_refused(self):
        """A crashed game comes back as a smaller match, which shrinks the
        gradient rather than announcing itself."""
        with self.assertRaises(sd.RunError):
            sd.parse_match(self.OUTPUT).check(pairs=3)

    def test_no_result_block_is_refused(self):
        with self.assertRaises(sd.RunError):
            sd.parse_match("Started game 1 of 4\nsomething went wrong\n")

    def test_sign_is_the_first_engine(self):
        """theta+ is the first -engine, so Wins is theta+'s. Swapping these two
        is the same bug as flipping the update and is invisible in the same
        way."""
        text = self.OUTPUT.replace("Wins: 1, Losses: 1", "Wins: 3, Losses: 0")
        res = sd.parse_match(text)
        self.assertEqual(res.y, 3)


class TestPairScoreDistribution(unittest.TestCase):
    def test_pentanomial_accounts_for_every_pair(self):
        cfg = config()
        rng = __import__("random").Random(7)
        obj = sd.SimObjective(SIM, cfg.params, rng)
        res = obj.play([500] * 5, [500] * 5, 500, 0)
        self.assertEqual(sum(res.ptnml), 500)
        self.assertEqual(res.wins + res.losses + res.draws, 1000)

    def test_a_stronger_plus_scores_more(self):
        """Non-vacuous by construction: the simulator has to be able to tell the
        two sides apart before any convergence result means anything."""
        cfg = config()
        rng = __import__("random").Random(7)
        obj = sd.SimObjective(SIM, cfg.params, rng)
        at_optimum = obj.play([int(x) for x in OPTIMUM], [500] * 5, 2000, 0)
        self.assertGreater(at_optimum.y, 0)


class TestResume(unittest.TestCase):
    """A run of thousands of pairs cannot start over because it was interrupted.

    Both interruption points are covered. An iteration appends its trajectory
    row and then writes its checkpoint, so a kill in between leaves a row the
    checkpoint does not know about -- resume drops it, which is what makes the
    resumed file byte-identical rather than merely correct.
    """

    ITERATIONS = 200

    def _write(self, d, **kw):
        cfg = config(iterations=self.ITERATIONS, pairs=1, **kw)
        cfg_path = os.path.join(d, "config.json")
        sim_path = os.path.join(d, "sim.json")
        with open(cfg_path, "w") as fh:
            json.dump(cfg.raw, fh)
        with open(sim_path, "w") as fh:
            json.dump(SIM, fh)
        return cfg_path, sim_path

    def _run(self, args, expect=0):
        proc = subprocess.run([sys.executable, DRIVER] + args,
                              capture_output=True, text=True, timeout=300)
        self.assertEqual(proc.returncode, expect,
                         f"{args}\n{proc.stdout}\n{proc.stderr}")
        return proc

    def _reference(self, d):
        cfg_path, sim_path = self._write(d)
        out = os.path.join(d, "whole")
        proc = self._run(["run", cfg_path, "--out", out, "--sim", sim_path])
        self.assertTrue(proc.stdout.strip().endswith("SPSA-DONE"))
        with open(os.path.join(out, "trajectory.tsv"), "rb") as fh:
            return cfg_path, sim_path, fh.read()

    def _resumed(self, d, phase):
        cfg_path, sim_path, whole = self._reference(d)
        out = os.path.join(d, "killed_" + phase)
        # os._exit inside the driver, so the exit status is the kill's.
        self._run(["run", cfg_path, "--out", out, "--sim", sim_path,
                   "--crash-after", "77", "--crash-phase", phase], expect=9)
        with open(os.path.join(out, "checkpoint.json")) as fh:
            self.assertEqual(json.load(fh)["k"], 78 if phase == "checkpoint" else 77)
        self._run(["run", cfg_path, "--out", out, "--sim", sim_path, "--resume"])
        with open(os.path.join(out, "trajectory.tsv"), "rb") as fh:
            self.assertEqual(fh.read(), whole,
                             f"resume after a {phase} kill diverged")

    def test_resume_after_checkpoint_kill(self):
        with tempfile.TemporaryDirectory() as d:
            self._resumed(d, "checkpoint")

    def test_resume_after_trajectory_kill(self):
        with tempfile.TemporaryDirectory() as d:
            self._resumed(d, "trajectory")

    def test_resume_under_a_changed_config_is_refused(self):
        """Continuing a checkpoint under different bounds or a different
        schedule would splice two runs into one trajectory and the file would
        not say so."""
        with tempfile.TemporaryDirectory() as d:
            cfg_path, sim_path = self._write(d)
            out = os.path.join(d, "run")
            self._run(["run", cfg_path, "--out", out, "--sim", sim_path,
                       "--crash-after", "20"], expect=9)
            with open(cfg_path) as fh:
                raw = json.load(fh)
            raw["params"][0]["max"] = 900
            with open(cfg_path, "w") as fh:
                json.dump(raw, fh)
            proc = self._run(["run", cfg_path, "--out", out, "--sim", sim_path,
                              "--resume"], expect=1)
            self.assertIn("different config", proc.stdout)
            self.assertTrue(proc.stdout.strip().endswith("SPSA-FAILED"))

    def test_resume_under_a_changed_objective_is_refused(self):
        """The objective is as much the run as the bounds are, and a flipped sign
        halfway through is the one corruption whose trajectory looks normal."""
        with tempfile.TemporaryDirectory() as d:
            cfg_path, sim_path = self._write(d)
            for out, mutate in (("changed_sim", "sim"), ("changed_sign", "sign")):
                out = os.path.join(d, out)
                self._run(["run", cfg_path, "--out", out, "--sim", sim_path,
                           "--crash-after", "20"], expect=9)
                args = ["run", cfg_path, "--out", out, "--sim", sim_path,
                        "--resume"]
                if mutate == "sim":
                    other = os.path.join(d, "other_sim.json")
                    spec = dict(SIM)
                    spec["optimum"] = [600.0] * 5
                    with open(other, "w") as fh:
                        json.dump(spec, fh)
                    args[args.index(sim_path)] = other
                else:
                    args.append("--flip-sign")
                proc = self._run(args, expect=1)
                self.assertIn("different config", proc.stdout)
                self.assertTrue(proc.stdout.strip().endswith("SPSA-FAILED"))

    def test_an_unloadable_config_still_prints_the_marker(self):
        """A detached run whose config will not parse must end in a line the
        watcher exits on, not in a traceback it waits out to its ceiling."""
        with tempfile.TemporaryDirectory() as d:
            bad = os.path.join(d, "bad.json")
            with open(bad, "w") as fh:
                fh.write("{ not json")
            proc = self._run(["run", bad, "--out", os.path.join(d, "x")],
                             expect=1)
            self.assertTrue(proc.stdout.strip().endswith("SPSA-FAILED"))
            missing = os.path.join(d, "absent.json")
            proc = self._run(["run", missing, "--out", os.path.join(d, "y")],
                             expect=1)
            self.assertTrue(proc.stdout.strip().endswith("SPSA-FAILED"))
            with open(bad, "w") as fh:
                json.dump({"iterations": 5, "pairs_per_iter": 1, "params": [
                    {"name": "P", "start": 5, "min": 0, "max": 10,
                     "c_end": 0.1}]}, fh)
            proc = self._run(["run", bad, "--out", os.path.join(d, "z")],
                             expect=1)
            self.assertIn("0.5", proc.stdout)
            self.assertTrue(proc.stdout.strip().endswith("SPSA-FAILED"))

    def test_resume_without_a_checkpoint_is_refused(self):
        with tempfile.TemporaryDirectory() as d:
            cfg_path, sim_path = self._write(d)
            proc = self._run(["run", cfg_path, "--out", os.path.join(d, "nothing"),
                              "--sim", sim_path, "--resume"], expect=1)
            self.assertTrue(proc.stdout.strip().endswith("SPSA-FAILED"))

    def test_run_json_is_frozen_before_the_run(self):
        with tempfile.TemporaryDirectory() as d:
            cfg_path, sim_path = self._write(d)
            out = os.path.join(d, "run")
            self._run(["run", cfg_path, "--out", out, "--sim", sim_path])
            with open(os.path.join(out, "run.json")) as fh:
                frozen = json.load(fh)
            self.assertEqual(frozen["config"]["iterations"], self.ITERATIONS)
            self.assertEqual(frozen["sim"]["optimum"], OPTIMUM)
            self.assertFalse(frozen["flip_sign"])


# ---------------------------------------------------------------------- S364
#
# 2026-12-01_tools_methods-F05 and -F06, and the audit's unconfirmed point.
# tests/test_audit_spsa_run_directory.py is the audit's own five cases; these
# are the rest of the step's contract. The match-mode cases put a fake
# `fastchess` first on PATH, so no game is played and no engine runs: the fake
# either prints a deterministic result block computed from the options it was
# handed, or replays, verbatim, what the installed fastchess printed and wrote
# in S364's experiment.

# The installed fastchess (alpha 1.8.1 20260720-daa3ea2) running the driver's
# own command line, -recover included, at tc 2+0.02, 2 pairs, concurrency 2,
# with theta+ a stub that kills itself with SIGSEGV at its sixth `go` and
# theta- build/src/chesso, 2026-12-05. Its stdout and the four games it
# appended to games.pgn, verbatim. fastchess exited 0; the crashes are losses
# in the Games: line, so before S364 they entered the gradient as y = -4.
CRASH_STDOUT = """Started game 1 of 4 (plus vs minus)
Started game 2 of 4 (minus vs plus)
Finished game 1 (plus vs minus): 0-1 {White disconnects}
Started game 3 of 4 (plus vs minus)
Warning; Engine plus is not responsive
Finished game 2 (minus vs plus): 1-0 {Black disconnects}
Started game 4 of 4 (minus vs plus)
Finished game 3 (plus vs minus): 0-1 {White disconnects}
Finished game 4 (minus vs plus): 1-0 {Black disconnects}
--------------------------------------------------
Results of plus vs minus (2+0.02, NULL - 1t, NULL - 16MB, book.epd):
Elo: -inf +/- -nan, nElo: -inf +/- -nan
LOS: 0.00 %, DrawRatio: 0.00 %, PairsRatio: 0.00
Games: 4, Wins: 0, Losses: 4, Draws: 0, Points: 0.0 (0.00 %)
Ptnml(0-2): [2, 0, 0, 0, 0], WL/DD Ratio: -nan
--------------------------------------------------

Player: plus
  Timeouts: 0
  Crashed: 4

Finished match
Total Time: 00:00:05 (hours:minutes:seconds)

"""

CRASH_PGN = """[Event "Fastchess Tournament"]
[Site "?"]
[Date "2026.12.05"]
[Round "1"]
[White "plus"]
[Black "minus"]
[Result "0-1"]
[SetUp "1"]
[FEN "r1bq1rk1/ppp2ppp/5n2/2bp4/2NPP3/2P5/PP3PPP/RNBQK2R w KQ - 0 9"]
[GameDuration "00:00:01"]
[GameStartTime "2026-12-05T21:26:32 +0100"]
[GameEndTime "2026-12-05T21:26:34 +0100"]
[PlyCount "10"]
[Termination "abandoned"]
[TimeControl "2+0.02"]

9. Ne3 {+0.69/11 0.038s} Bb6 {-0.86/11 0.088s} 10. e5 {+0.36/11 0.036s}
Ne4 {-0.76/11 0.050s} 11. O-O {+0.60/12 0.092s} c5 {-0.58/11 0.069s}
12. a3 {+0.69/11 0.054s} a5 {-0.51/12 0.096s} 13. f3 {+0.37/12 0.237s}
Ng5 {-0.60/12 0.034s, White disconnects} 0-1

[Event "Fastchess Tournament"]
[Site "?"]
[Date "2026.12.05"]
[Round "1"]
[White "minus"]
[Black "plus"]
[Result "1-0"]
[SetUp "1"]
[FEN "r1bq1rk1/ppp2ppp/5n2/2bp4/2NPP3/2P5/PP3PPP/RNBQK2R w KQ - 0 9"]
[GameDuration "00:00:02"]
[GameStartTime "2026-12-05T21:26:32 +0100"]
[GameEndTime "2026-12-05T21:26:35 +0100"]
[PlyCount "11"]
[Termination "abandoned"]
[TimeControl "2+0.02"]

9. Ne3 {+0.69/11 0.038s} Bb6 {-0.86/11 0.088s} 10. e5 {+0.36/11 0.035s}
Ne4 {-0.76/11 0.050s} 11. O-O {+0.60/12 0.091s} c5 {-0.58/11 0.069s}
12. a3 {+0.69/11 0.055s} a5 {-0.51/12 0.096s} 13. f3 {+0.37/12 0.236s}
Ng5 {-0.60/12 0.034s} 14. f4 {+0.48/12 0.084s, Black disconnects} 1-0

[Event "Fastchess Tournament"]
[Site "?"]
[Date "2026.12.05"]
[Round "2"]
[White "plus"]
[Black "minus"]
[Result "0-1"]
[SetUp "1"]
[FEN "r2q1rk1/ppp1ppbp/2np1npB/8/2PP4/2N2P2/PP1Q1PPP/R3KB1R w KQ - 6 9"]
[GameDuration "00:00:02"]
[GameStartTime "2026-12-05T21:26:34 +0100"]
[GameEndTime "2026-12-05T21:26:36 +0100"]
[PlyCount "10"]
[Termination "abandoned"]
[TimeControl "2+0.02"]

9. Bxg7 {+0.99/11 0.038s} Kxg7 {-1.07/10 0.026s} 10. d5 {+1.02/12 0.047s}
Ne5 {-0.99/12 0.062s} 11. f4 {+1.04/11 0.033s} Ned7 {-0.87/12 0.039s}
12. Be2 {+0.85/11 0.058s} e6 {-0.96/11 0.040s} 13. O-O {+1.01/12 0.134s}
exd5 {-1.10/12 0.201s, White disconnects} 0-1

[Event "Fastchess Tournament"]
[Site "?"]
[Date "2026.12.05"]
[Round "2"]
[White "minus"]
[Black "plus"]
[Result "1-0"]
[SetUp "1"]
[FEN "r2q1rk1/ppp1ppbp/2np1npB/8/2PP4/2N2P2/PP1Q1PPP/R3KB1R w KQ - 6 9"]
[GameDuration "00:00:02"]
[GameStartTime "2026-12-05T21:26:35 +0100"]
[GameEndTime "2026-12-05T21:26:37 +0100"]
[PlyCount "11"]
[Termination "abandoned"]
[TimeControl "2+0.02"]

9. Bxg7 {+0.99/11 0.037s} Kxg7 {-1.07/10 0.027s} 10. d5 {+1.02/12 0.047s}
Ne5 {-0.99/12 0.062s} 11. f4 {+1.04/11 0.033s} Ned7 {-0.87/12 0.039s}
12. Be2 {+0.85/11 0.056s} e6 {-0.96/11 0.042s} 13. O-O {+1.01/12 0.133s}
exd5 {-1.10/12 0.203s} 14. cxd5 {+1.11/10 0.038s, Black disconnects} 1-0

"""

# The other Termination values the same experiment produced, for the cases
# derived from the crash run by substituting the tag (as TestMatchParsing
# derives its sign case): an exit 0 and a closed stdout mid-game were
# "abandoned" too, an illegal move "illegal move", a stall past the clock
# "time forfeit". normal and adjudication are the two every recorded lane's
# 60000 games ended in.
ABANDONED = '[Termination "abandoned"]'

FAKE_FASTCHESS = r'''#!/usr/bin/env python3
import os, sys
args = sys.argv[1:]
pgn = args[args.index("-pgnout") + 1][len("file="):]
stdout, games = os.environ.get("FAKE_FC_STDOUT"), os.environ.get("FAKE_FC_PGN")
if stdout:
    sys.stdout.write(open(stdout).read())
    with open(pgn, "a") as fh:
        fh.write(open(games).read())
    sys.exit(0)
first, second = [i for i, a in enumerate(args) if a == "-engine"]
def total(lo, hi):
    return sum(int(a.split("=", 1)[1]) for a in args[lo:hi] if a.startswith("option."))
d = total(first, second) - total(second, args.index("-openings"))
pairs = int(args[args.index("-rounds") + 1])
wins, losses = ((pairs + 1, pairs - 1) if d > 0 else
                (pairs - 1, pairs + 1) if d < 0 else (0, 0))
draws = 2 * pairs - wins - losses
print(f"Games: {2 * pairs}, Wins: {wins}, Losses: {losses}, Draws: {draws}, "
      f"Points: {wins + draws / 2}")
print(f"Ptnml(0-2): [0, 0, {pairs}, 0, 0], WL/DD Ratio: 1.00")
with open(pgn, "a") as fh:
    for _ in range(2 * pairs):
        fh.write('[Result "1/2-1/2"]\n[Termination "normal"]\n\n1/2-1/2\n\n')
'''


def drive(args, env=None, timeout=300):
    """The driver as a detached run sees it: stdout and stderr in one stream,
    in the order they were written, as `> log 2>&1` keeps them."""
    return subprocess.run([sys.executable, DRIVER] + args, env=env,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                          text=True, timeout=timeout)


class MarkerCase(unittest.TestCase):
    def assert_ends_on(self, proc, marker, status):
        """Exactly one marker, and it is the last line (DEC-061)."""
        lines = proc.stdout.strip().splitlines()
        self.assertEqual(proc.returncode, status, proc.stdout)
        self.assertTrue(lines, "no output at all")
        self.assertEqual(lines[-1], marker, proc.stdout)
        markers = [x for x in lines if x in ("SPSA-DONE", "SPSA-FAILED")]
        self.assertEqual(markers, [marker], proc.stdout)
        return lines

    def assert_failed_with(self, proc, kind, status=1):
        lines = self.assert_ends_on(proc, "SPSA-FAILED", status)
        errors = [x for x in lines if x.startswith("ERROR: ")]
        self.assertEqual(len(errors), 1, proc.stdout)
        self.assertTrue(errors[0].startswith(f"ERROR: {kind}"), proc.stdout)
        return errors[0]


class FakeMatch(MarkerCase):
    """A run directory, a match config and a fake fastchess first on PATH."""

    PAIRS = 2

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="chesso-s364-")
        self.dir = self._tmp.name
        bindir = os.path.join(self.dir, "bin")
        os.makedirs(bindir)
        fake = os.path.join(bindir, "fastchess")
        with open(fake, "w") as fh:
            fh.write(FAKE_FASTCHESS)
        os.chmod(fake, 0o755)
        self.engine = os.path.join(self.dir, "engine")
        with open(self.engine, "w") as fh:
            fh.write("#!/bin/sh\necho engine one\n")
        os.chmod(self.engine, 0o755)
        self.book = os.path.join(self.dir, "book.epd")
        open(self.book, "w").close()
        self.env = dict(os.environ, PATH=bindir + os.pathsep + os.environ["PATH"])
        self._path = os.environ["PATH"]
        os.environ["PATH"] = self.env["PATH"]
        self.cfg = os.path.join(self.dir, "cfg.json")
        with open(self.cfg, "w") as fh:
            json.dump(self.match_config(), fh)
        self.out = os.path.join(self.dir, "run")

    def tearDown(self):
        os.environ["PATH"] = self._path
        self._tmp.cleanup()

    def match_config(self, iterations=6):
        return {"iterations": iterations, "pairs_per_iter": self.PAIRS, "seed": 5,
                "match": {"engine": self.engine, "book": self.book,
                          "book_size": 4, "tc": "1+0.01", "concurrency": 2},
                "params": [{"name": "A", "start": 50, "min": 0, "max": 100,
                            "c_end": 4},
                           {"name": "B", "start": 20, "min": 0, "max": 40,
                            "c_end": 2}]}

    def read(self, name, mode="r"):
        with open(os.path.join(self.out, name), mode) as fh:
            return fh.read()


class TestRunDirectory(FakeMatch):
    """F05 beyond the audit's two cases: each of the three files alone is
    enough to refuse a fresh run, and a resume continues only the engine its
    checkpoint was written against."""

    def sim_files(self):
        sim = os.path.join(self.dir, "sim.json")
        with open(sim, "w") as fh:
            json.dump({"optimum": [70, 30], "weights": [10, 10],
                       "sigmas": [20, 20]}, fh)
        return sim

    def test_a_fresh_run_refuses_each_run_file_by_name(self):
        sim = self.sim_files()
        # Precondition: an existing empty directory, which is what the lane
        # runners make with mkdir before the driver starts, is not refused.
        os.makedirs(self.out)
        self.assert_ends_on(drive(["run", self.cfg, "--out", self.out,
                                   "--sim", sim]), "SPSA-DONE", 0)
        # Named here and not read from sd.RUN_FILES, so a name dropped from
        # the driver's tuple fails this case instead of shrinking it.
        for name in ("checkpoint.json", "trajectory.tsv", "engine.snapshot"):
            out = os.path.join(self.dir, "holds_" + name)
            os.makedirs(out)
            with open(os.path.join(out, name), "w") as fh:
                fh.write("left by an earlier run\n")
            with open(os.path.join(out, "run.json"), "w") as fh:
                fh.write("the earlier run's frozen config\n")
            error = self.assert_failed_with(
                drive(["run", self.cfg, "--out", out, "--sim", sim]), "RunError")
            self.assertIn(name, error)
            # Refused before anything is written: the earlier run's frozen
            # config still describes the earlier run.
            with open(os.path.join(out, "run.json")) as fh:
                self.assertEqual(fh.read(), "the earlier run's frozen config\n")
            self.assertEqual(sorted(os.listdir(out)), sorted([name, "run.json"]))

    def test_a_match_checkpoint_stores_the_snapshot_digest(self):
        self.assert_ends_on(drive(["run", self.cfg, "--out", self.out],
                                  env=self.env), "SPSA-DONE", 0)
        point = json.loads(self.read("checkpoint.json"))
        self.assertIn("engine_sha256", sorted(point))
        with open(self.engine, "rb") as fh:
            want = hashlib.sha256(fh.read()).hexdigest()
        self.assertEqual(point["engine_sha256"], want)
        self.assertEqual(hashlib.sha256(self.read("engine.snapshot", "rb"))
                         .hexdigest(), want)

    def interrupted(self, out, phase="checkpoint"):
        proc = drive(["run", self.cfg, "--out", out, "--crash-after", "2",
                      "--crash-phase", phase], env=self.env)
        self.assertEqual(proc.returncode, 9, proc.stdout)

    def test_resume_refuses_a_snapshot_that_changed(self):
        honest = os.path.join(self.dir, "honest")
        self.interrupted(honest)
        # Precondition: the snapshot as the run left it resumes.
        self.assert_ends_on(drive(["run", self.cfg, "--out", honest, "--resume"],
                                  env=self.env), "SPSA-DONE", 0)

        # Killed between the row and the checkpoint, so the trajectory holds a
        # row a resume would drop: the refusal must come before that drop.
        self.interrupted(self.out, phase="trajectory")
        with open(os.path.join(self.out, "engine.snapshot"), "w") as fh:
            fh.write("#!/bin/sh\necho a rebuild copied in since\n")
        before = self.read("trajectory.tsv")
        self.assertEqual(before.count("\n"), 4)  # the header and rows 0 to 2
        error = self.assert_failed_with(
            drive(["run", self.cfg, "--out", self.out, "--resume"], env=self.env),
            "ConfigError")
        self.assertIn("sha256", error)
        self.assertEqual(self.read("trajectory.tsv"), before)

    def test_resume_refuses_a_missing_snapshot(self):
        self.interrupted(self.out)
        os.remove(os.path.join(self.out, "engine.snapshot"))
        error = self.assert_failed_with(
            drive(["run", self.cfg, "--out", self.out, "--resume"], env=self.env),
            "ConfigError")
        self.assertIn("engine.snapshot", error)
        self.assertFalse(os.path.exists(os.path.join(self.out, "engine.snapshot")))

    def test_a_dangling_snapshot_link_is_refused(self):
        """os.path.exists() is False for a link whose target is gone, and a
        copy through it would write the build wherever it points."""
        os.makedirs(self.out)
        target = os.path.join(self.dir, "gone", "chesso")
        os.symlink(target, os.path.join(self.out, "engine.snapshot"))
        error = self.assert_failed_with(
            drive(["run", self.cfg, "--out", self.out, "--sim", self.sim_files()]),
            "RunError")
        self.assertIn("engine.snapshot", error)
        self.assertFalse(os.path.lexists(target))
        self.assertEqual(os.listdir(self.out), ["engine.snapshot"])

    def test_resume_refuses_a_checkpoint_without_a_digest(self):
        """A checkpoint written before S364 stores no engine digest. It is
        refused, not trusted: nothing else could tell the engine its trajectory
        was played with from a build copied in since."""
        self.interrupted(self.out)
        path = os.path.join(self.out, "checkpoint.json")
        point = json.loads(self.read("checkpoint.json"))
        point.pop("engine_sha256", None)
        with open(path, "w") as fh:
            fh.write(json.dumps(point) + "\n")
        error = self.assert_failed_with(
            drive(["run", self.cfg, "--out", self.out, "--resume"], env=self.env),
            "RunError")
        self.assertIn("engine_sha256", error)
        # What to do, not only why (the fast check of 2026-12-05).
        self.assertIn("start a fresh one with a new --out", error)


class TestEveryExitEndsOnTheMarker(FakeMatch):
    """F06: every exit of `run` and of the --sim load. The config load, a
    refused resume and a changed config already ended on the marker and are
    held by TestResume; the audit's file holds an unparsable checkpoint, a
    missing --sim file and a trajectory.tsv that is a directory."""

    def sim(self, spec):
        path = os.path.join(self.dir, "sim.json")
        with open(path, "w") as fh:
            fh.write(spec if isinstance(spec, str) else json.dumps(spec))
        return path

    def test_success_prints_one_marker_last(self):
        sim = self.sim({"optimum": [70, 30], "weights": [10, 10],
                        "sigmas": [20, 20]})
        self.assert_ends_on(drive(["run", self.cfg, "--out", self.out,
                                   "--sim", sim]), "SPSA-DONE", 0)

    def test_an_unloadable_config_names_its_type(self):
        bad = os.path.join(self.dir, "bad.json")
        with open(bad, "w") as fh:
            fh.write("{ not json")
        lines = self.assert_ends_on(drive(["run", bad, "--out", self.out]),
                                    "SPSA-FAILED", 1)
        self.assertTrue(lines[-2].startswith(f"ERROR: {bad}: JSONDecodeError: "),
                        lines)

    def test_a_sim_spec_that_is_not_json(self):
        self.assert_failed_with(
            drive(["run", self.cfg, "--out", self.out, "--sim", self.sim("{ x")]),
            "JSONDecodeError")

    def test_a_sim_spec_of_the_wrong_shape(self):
        self.assert_failed_with(
            drive(["run", self.cfg, "--out", self.out, "--sim",
                   self.sim({"weights": [1, 1], "sigmas": [1, 1]})]),
            "KeyError")

    def test_a_sim_spec_that_does_not_match_the_parameters(self):
        # A ConfigError, which ended on the marker before S364 too.
        self.assert_failed_with(
            drive(["run", self.cfg, "--out", self.out, "--sim",
                   self.sim({"optimum": [1], "weights": [1], "sigmas": [1]})]),
            "ConfigError")

    def test_warnings_that_cannot_be_computed(self):
        # An iteration count no float holds: Config takes it, schedule() in
        # warnings() raises OverflowError, and warnings() ran outside any try.
        with open(self.cfg, "w") as fh:
            json.dump(dict(self.match_config(), iterations=10 ** 400), fh)
        self.assert_failed_with(
            drive(["run", self.cfg, "--out", self.out, "--sim",
                   self.sim({"optimum": [1, 1], "weights": [1, 1],
                             "sigmas": [1, 1]})]),
            "OverflowError")

    def test_a_run_json_that_cannot_be_written(self):
        # Not one of the three run files, so it is no refusal: an OSError from
        # inside run(), the class of a full disk under trajectory.tsv.
        os.makedirs(os.path.join(self.out, "run.json", "occupied"))
        self.assert_failed_with(
            drive(["run", self.cfg, "--out", self.out, "--sim",
                   self.sim({"optimum": [1, 1], "weights": [1, 1],
                             "sigmas": [1, 1]})]),
            "IsADirectoryError")

    def test_a_match_objective_that_cannot_start(self):
        with open(self.cfg, "w") as fh:
            cfg = self.match_config()
            cfg["match"]["book"] = os.path.join(self.dir, "no_book.epd")
            json.dump(cfg, fh)
        self.assert_failed_with(drive(["run", self.cfg, "--out", self.out],
                                      env=self.env), "ConfigError")

    def planted(self, raised, status):
        """main() with run() replaced by one that raises, in a child process:
        a KeyboardInterrupt let loose in this one would stop the suite."""
        code = (f"import sys; sys.path.insert(0, {os.path.join(ROOT, 'tools')!r})\n"
                "import spsa_driver as sd\n"
                "def planted(*args, **kwargs):\n"
                f"    raise {raised}\n"
                "sd.run = planted\n"
                f"sys.exit(sd.main(['run', {self.cfg!r}, '--out', {self.out!r}]))\n")
        # -B, or the import above caches spsa_driver under tools/__pycache__/ (S418)
        proc = subprocess.run([sys.executable, "-B", "-c", code], stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT, text=True, timeout=60)
        return proc

    def test_an_arbitrary_exception(self):
        error = self.assert_failed_with(
            self.planted("ZeroDivisionError('planted')", 1), "ZeroDivisionError")
        self.assertEqual(error, "ERROR: ZeroDivisionError: planted")

    def test_keyboard_interrupt(self):
        self.assert_failed_with(self.planted("KeyboardInterrupt", 130),
                                "KeyboardInterrupt", status=130)

    def test_sigterm(self):
        """SIGTERM mid-run: the marker, the shell's status for the signal, and
        a checkpoint that still resumes. SIGKILL cannot be caught; nothing here
        claims it prints anything."""
        sim = self.sim({"optimum": [70, 30], "weights": [10, 10],
                        "sigmas": [20, 20]})
        with open(self.cfg, "w") as fh:
            json.dump(dict(self.match_config(), iterations=10 ** 7), fh)
        child = subprocess.Popen(
            [sys.executable, DRIVER, "run", self.cfg, "--out", self.out,
             "--sim", sim], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        try:
            ck = os.path.join(self.out, "checkpoint.json")
            deadline = time.time() + 30
            while not os.path.exists(ck) and time.time() < deadline:
                time.sleep(0.01)
            self.assertTrue(os.path.exists(ck), "no checkpoint within 30 s")
            child.send_signal(signal.SIGTERM)
            out, _ = child.communicate(timeout=30)
        finally:
            if child.poll() is None:
                child.kill()
                child.communicate()
        proc = subprocess.CompletedProcess(child.args, child.returncode, out)
        error = self.assert_failed_with(proc, "Terminated", status=143)
        self.assertIn("SIGTERM", error)
        with open(ck) as fh:
            self.assertGreater(json.load(fh)["k"], 0)

    def signalled(self, signums, hup_ignored=False):
        """A long --sim run, sent `signums` in order once its first checkpoint
        is down. `hup_ignored` starts it as nohup does, SIGHUP ignored, and
        otherwise SIGHUP is set to its default, so a test file run by hand
        under nohup does not hand the child an ignored SIGHUP it rightly keeps.
        Each signal after the first waits until the run has written a
        checkpoint since the one before, or has ended: two signals sent back to
        back are handled in no fixed order, which let a mutant that took SIGHUP
        back pass on some runs and not others."""
        sim = self.sim({"optimum": [70, 30], "weights": [10, 10],
                        "sigmas": [20, 20]})
        with open(self.cfg, "w") as fh:
            json.dump(dict(self.match_config(), iterations=10 ** 7), fh)
        hup = signal.SIG_IGN if hup_ignored else signal.SIG_DFL

        def preexec():
            signal.signal(signal.SIGHUP, hup)

        child = subprocess.Popen(
            [sys.executable, DRIVER, "run", self.cfg, "--out", self.out,
             "--sim", sim], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, preexec_fn=preexec)
        try:
            ck = os.path.join(self.out, "checkpoint.json")
            deadline = time.time() + 30
            while not os.path.exists(ck) and time.time() < deadline:
                time.sleep(0.01)
            self.assertTrue(os.path.exists(ck), "no checkpoint within 30 s")
            for i, signum in enumerate(signums):
                if i:
                    deadline = time.time() + 30
                    while (child.poll() is None and self.k(ck) <= sent_at
                           and time.time() < deadline):
                        time.sleep(0.01)
                    if child.poll() is not None:
                        break
                    self.assertGreater(self.k(ck), sent_at,
                                       "no checkpoint within 30 s of a signal")
                child.send_signal(signum)
                sent_at = self.k(ck)
            out, _ = child.communicate(timeout=30)
        finally:
            if child.poll() is None:
                child.kill()
                child.communicate()
        self.assertGreater(self.k(ck), 0)
        return subprocess.CompletedProcess(child.args, child.returncode, out)

    @staticmethod
    def k(ck):
        # atomic_write replaces the file whole, so a read never sees half of one.
        with open(ck) as fh:
            return json.load(fh)["k"]

    def test_sighup(self):
        """A run started without nohup whose terminal goes away: the marker
        and status 129, where it used to die unmarked."""
        error = self.assert_failed_with(self.signalled([signal.SIGHUP]),
                                        "Terminated", status=129)
        self.assertIn("SIGHUP", error)

    def test_an_ignored_sighup_stays_ignored(self):
        """Under nohup SIGHUP is ignored and the run must not take it back: the
        hangup passes, and the SIGTERM after it is what stops the run."""
        error = self.assert_failed_with(
            self.signalled([signal.SIGHUP, signal.SIGTERM], hup_ignored=True),
            "Terminated", status=143)
        self.assertIn("SIGTERM", error)
        self.assertNotIn("SIGHUP", error)

    def test_main_leaves_an_ignored_sighup_ignored(self):
        """The same in the test's own process, where no delivery order can
        decide it: a run started with SIGHUP ignored has it ignored throughout,
        while SIGTERM is the run's handler."""
        sim = self.sim({"optimum": [70, 30], "weights": [10, 10],
                        "sigmas": [20, 20]})
        seen = {}

        def planted_run(*args, **kwargs):
            seen.update({s: signal.getsignal(s) for s in sd.STOP_SIGNALS})
            raise sd.RunError("planted")

        before = {s: signal.getsignal(s) for s in sd.STOP_SIGNALS}
        real_run = sd.run
        try:
            signal.signal(signal.SIGHUP, signal.SIG_IGN)
            sd.run = planted_run
            with contextlib.redirect_stdout(io.StringIO()):
                status = sd.main(["run", self.cfg, "--out", self.out, "--sim",
                                  sim])
            after = signal.getsignal(signal.SIGHUP)
        finally:
            sd.run = real_run
            for s, handler in before.items():
                signal.signal(s, handler)
        self.assertEqual(status, 1)
        self.assertIs(seen[signal.SIGHUP], signal.SIG_IGN)
        self.assertIs(seen[signal.SIGTERM], sd.stop_on_signal)
        self.assertIs(after, signal.SIG_IGN)

    def test_the_signal_handlers_are_put_back(self):
        """main() installs its handler for the run and puts back what it found,
        on success and on failure, so a caller is left as it was."""
        sim = self.sim({"optimum": [70, 30], "weights": [10, 10],
                        "sigmas": [20, 20]})
        before = {s: signal.getsignal(s) for s in sd.STOP_SIGNALS}
        for args in (["run", self.cfg, "--out", self.out, "--sim", sim],
                     ["run", self.cfg, "--out", self.out + "_x", "--sim",
                      os.path.join(self.dir, "no_such_sim.json")]):
            with contextlib.redirect_stdout(io.StringIO()):
                sd.main(args)
            self.assertEqual({s: signal.getsignal(s) for s in sd.STOP_SIGNALS},
                             before, args)

    def test_a_second_signal_is_ignored(self):
        """The handler's first act: every stop signal it holds is ignored, so a
        second one cannot land in the middle of the marker the first is
        printing. Called directly, so no race decides the case."""
        before = {s: signal.getsignal(s) for s in sd.STOP_SIGNALS}
        try:
            for s in sd.STOP_SIGNALS:
                signal.signal(s, sd.stop_on_signal)
            with self.assertRaises(sd.Terminated) as ctx:
                sd.stop_on_signal(signal.SIGTERM, None)
            self.assertEqual(ctx.exception.signum, signal.SIGTERM)
            for s in sd.STOP_SIGNALS:
                self.assertIs(signal.getsignal(s), signal.SIG_IGN, s)
        finally:
            for s, handler in before.items():
                signal.signal(s, handler)


class TestCrashVoid(FakeMatch):
    """The audit's unconfirmed point, settled by S364's experiment: fastchess
    under -recover scores a crashed, exited or disconnected engine's game as a
    loss, tags it [Termination "abandoned"], and exits 0, so the gradient read
    it. A game outside normal, adjudication and time forfeit now voids the
    iteration: the run stops on SPSA-FAILED before the trajectory row and the
    checkpoint, which stay at the iteration before. fastchess.sh keeps the
    same three endings and voids a run on any other (S212); the count check is
    the driver's own."""

    def replay(self, pgn, name="run"):
        """MatchObjective.play() against the fake replaying the crash run's
        stdout with `pgn` as the games it appends."""
        stdout = os.path.join(self.dir, "fc_stdout.txt")
        games = os.path.join(self.dir, "fc_games.pgn")
        with open(stdout, "w") as fh:
            fh.write(CRASH_STDOUT)
        with open(games, "w") as fh:
            fh.write(pgn)
        out = os.path.join(self.dir, name)
        os.makedirs(out)
        os.environ["FAKE_FC_STDOUT"], os.environ["FAKE_FC_PGN"] = stdout, games
        try:
            obj = sd.MatchObjective(self.match_config()["match"], [], out)
            return obj.play([], [], self.PAIRS, 0)
        finally:
            del os.environ["FAKE_FC_STDOUT"], os.environ["FAKE_FC_PGN"]

    def test_the_crash_run_reads_as_four_losses(self):
        # Precondition: the parser reads the crash run exactly as fastchess
        # scored it, which is what made it a gradient before S364.
        res = sd.parse_match(CRASH_STDOUT)
        self.assertEqual((res.wins, res.losses, res.draws, res.y), (0, 4, 0, -4))
        res.check(self.PAIRS)

    def test_a_crashed_game_voids_the_iteration(self):
        with self.assertRaises(sd.RunError) as ctx:
            self.replay(CRASH_PGN)
        self.assertIn("abandoned", str(ctx.exception))

    def test_an_illegal_move_voids_the_iteration(self):
        with self.assertRaises(sd.RunError) as ctx:
            self.replay(CRASH_PGN.replace(ABANDONED,
                                          '[Termination "illegal move"]'))
        self.assertIn("illegal move", str(ctx.exception))

    def test_a_time_forfeit_is_a_result(self):
        """Not void: the clock ran out on an engine that was there, the points
        are real, and both sides are the same binary (fastchess.sh's reading)."""
        for kept in ("time forfeit", "normal", "adjudication"):
            res = self.replay(CRASH_PGN.replace(ABANDONED,
                                                f'[Termination "{kept}"]'),
                              name=kept.replace(" ", "_"))
            self.assertEqual(res.y, -4)

    def test_every_ending_fastchess_does_not_count_voids(self):
        """The installed fastchess 1.8.1 holds as whole strings normal, time
        forfeit and these three; adjudication, which every lane's PGN carries,
        is not among its whole strings. unterminated is the one no run of the
        experiment produced, pinned here so it cannot slip into the kept set."""
        for ending in ("abandoned", "illegal move", "unterminated"):
            with self.assertRaises(sd.RunError, msg=ending) as ctx:
                self.replay(CRASH_PGN.replace(ABANDONED,
                                              f'[Termination "{ending}"]'),
                            name=ending.replace(" ", "_"))
            self.assertIn(f'"{ending}"', str(ctx.exception))

    def test_games_beyond_the_iterations_void_it(self):
        # Five games where four are owed, all of them normal: the part read is
        # not this iteration's, and nothing says which game is extra.
        five = CRASH_PGN + CRASH_PGN[:CRASH_PGN.index("[Event ", 1)]
        with self.assertRaises(sd.RunError) as ctx:
            self.replay(five.replace(ABANDONED, '[Termination "normal"]'))
        self.assertIn("5 game endings", str(ctx.exception))

    def test_games_missing_from_the_pgn_void_the_iteration(self):
        # Three of the four games: a crash cannot be ruled out on the PGN alone.
        three = CRASH_PGN[:CRASH_PGN.rindex("[Event ")]
        with self.assertRaises(sd.RunError):
            self.replay(three.replace(ABANDONED, '[Termination "normal"]'))

    def test_a_void_stops_the_run_before_the_row_and_the_checkpoint(self):
        stdout = os.path.join(self.dir, "fc_stdout.txt")
        games = os.path.join(self.dir, "fc_games.pgn")
        with open(stdout, "w") as fh:
            fh.write(CRASH_STDOUT)
        with open(games, "w") as fh:
            fh.write(CRASH_PGN)
        env = dict(self.env, FAKE_FC_STDOUT=stdout, FAKE_FC_PGN=games)
        error = self.assert_failed_with(
            drive(["run", self.cfg, "--out", self.out], env=env), "RunError")
        self.assertIn("abandoned", error)
        self.assertEqual(self.read("trajectory.tsv").count("\n"), 1)
        self.assertFalse(os.path.exists(os.path.join(self.out, "checkpoint.json")))

    def test_a_void_at_the_first_iteration_needs_a_new_out(self):
        """What DEV_MANUAL tells the reader to do after a void at k = 0: no
        checkpoint, so --resume has nothing to replay, and the directory holds
        the run's files, so a fresh run there is refused; a new --out runs."""
        stdout = os.path.join(self.dir, "fc_stdout.txt")
        games = os.path.join(self.dir, "fc_games.pgn")
        with open(stdout, "w") as fh:
            fh.write(CRASH_STDOUT)
        with open(games, "w") as fh:
            fh.write(CRASH_PGN)
        self.assert_failed_with(
            drive(["run", self.cfg, "--out", self.out],
                  env=dict(self.env, FAKE_FC_STDOUT=stdout, FAKE_FC_PGN=games)),
            "RunError")
        error = self.assert_failed_with(
            drive(["run", self.cfg, "--out", self.out, "--resume"]), "RunError")
        self.assertIn("no checkpoint", error)
        error = self.assert_failed_with(
            drive(["run", self.cfg, "--out", self.out]), "RunError")
        self.assertIn("trajectory.tsv, engine.snapshot", error)
        self.assert_ends_on(
            drive(["run", self.cfg, "--out", self.out + "_new"]), "SPSA-DONE", 0)


# ---------------------------------------------------------------------- S378
#
# fastchess ends its engines when it finishes, fails or catches SIGINT, and on
# nothing else (S371). This fastchess starts two engines, copies of `sleep`
# named s378-engine, the second deaf to INT, TERM and HUP, then waits to be
# stopped. It notes every INT, TERM and HUP it gets, and dies of each but an
# INT under S378_DEAF_INT. Its engines write to /dev/null, as a real engine's
# stderr goes to fastchess under -log and not to the driver's pipe.
STUB_FASTCHESS = r'''#!/usr/bin/env python3
import os, signal, subprocess, time
rec = os.environ["S378_REC"]
signal.signal(signal.SIGPIPE, signal.SIG_DFL)
def note(signum, frame):
    with open(os.path.join(rec, "signals"), "a") as fh:
        fh.write(signal.Signals(signum).name + "\n")
    if signum == signal.SIGINT and os.environ.get("S378_DEAF_INT"):
        return
    signal.signal(signum, signal.SIG_DFL)
    os.kill(os.getpid(), signum)
def deaf():
    for s in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
        signal.signal(s, signal.SIG_IGN)
for s in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
    signal.signal(s, note)
engines = [subprocess.Popen([os.environ["S378_ENGINE"], "300"],
                            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL, preexec_fn=f)
           for f in (None, deaf)]
with open(os.path.join(rec, "pids.tmp"), "w") as fh:
    fh.write(" ".join(str(p) for p in [os.getpid()] + [e.pid for e in engines]))
os.replace(os.path.join(rec, "pids.tmp"), os.path.join(rec, "pids"))
while True:
    time.sleep(1)
'''

ENGINE = "s378-engine"


def ps_field(pid, field):
    return subprocess.run(["ps", "-o", f"{field}=", "-p", str(pid)],
                          stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                          text=True).stdout.strip()


def running_as(pid, name):
    """Alive, no zombie, and still the program `name`, not a PID reused since.
    The kernel's name for it and not its arguments, which any process sets."""
    state = ps_field(pid, "stat")
    return (bool(state) and not state.startswith("Z")
            and os.path.basename(ps_field(pid, "comm")) == name)


class TestTheIterationEndsItsEngines(FakeMatch):
    """No engine of an iteration's match outlives the driver's marker: not when
    fastchess dies of a signal, not when the driver is stopped, not when the
    iteration ends in an error. Each run has a bystander, an s378-engine the
    test starts in the driver's own process group, deaf to the Ctrl-C that
    group is sent: it outlives every run, so nothing outside fastchess's group
    is signalled and nothing is found by its name."""

    def setUp(self):
        super().setUp()
        with open(os.path.join(self.dir, "bin", "fastchess"), "w") as fh:
            fh.write(STUB_FASTCHESS)
        self.engine_bin = os.path.join(self.dir, "engines", ENGINE)
        os.makedirs(os.path.dirname(self.engine_bin))
        shutil.copy(shutil.which("sleep"), self.engine_bin)
        self.started = []
        self.children = []
        self.runs = 0

    def tearDown(self):
        # What a failing case leaves, by the PIDs it recorded and its name.
        for pid in self.started:
            if running_as(pid, ENGINE) or self.stub_runs(pid):
                os.kill(pid, signal.SIGKILL)
        for proc in self.children:
            if proc.poll() is None:
                proc.kill()
            proc.wait(timeout=30)
            if proc.stdout:
                proc.stdout.close()
        super().tearDown()

    def stub_runs(self, pid):
        state = ps_field(pid, "stat")
        return (bool(state) and not state.startswith("Z")
                and os.path.join(self.dir, "bin", "fastchess") in ps_field(pid, "args"))

    def start(self, timeout_s=None, **env):
        """The driver, its fastchess's two engines seen running, a bystander."""
        self.runs += 1
        self.out = os.path.join(self.dir, f"run{self.runs}")
        self.rec = os.path.join(self.dir, f"rec{self.runs}")
        os.makedirs(self.rec)
        cfg = self.match_config()
        if timeout_s:
            cfg["match"]["timeout_s"] = timeout_s
        with open(self.cfg, "w") as fh:
            json.dump(cfg, fh)

        def own_group():
            os.setpgrp()
            signal.signal(signal.SIGHUP, signal.SIG_DFL)

        driver = subprocess.Popen(
            [sys.executable, DRIVER, "run", self.cfg, "--out", self.out],
            env=dict(self.env, S378_REC=self.rec, S378_ENGINE=self.engine_bin,
                     **env),
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
            preexec_fn=own_group)

        def join_driver():
            signal.signal(signal.SIGINT, signal.SIG_IGN)
            os.setpgid(0, driver.pid)

        bystander = subprocess.Popen(
            [self.engine_bin, "300"], stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            preexec_fn=join_driver)
        self.children += [driver, bystander]
        self.started.append(bystander.pid)

        pids = os.path.join(self.rec, "pids")
        deadline = time.time() + 30
        while not os.path.exists(pids) and driver.poll() is None \
                and time.time() < deadline:
            time.sleep(0.01)
        self.assertTrue(os.path.exists(pids), "the stub fastchess never started "
                        "its engines: " + (driver.communicate()[0]
                                           if driver.poll() is not None else ""))
        with open(pids) as fh:
            stub, *engines = [int(x) for x in fh.read().split()]
        self.started += [stub] + engines
        # The precondition: S371's first cases passed on engines that never ran.
        deadline = time.time() + 5
        while time.time() < deadline and not all(
                running_as(p, ENGINE) for p in engines + [bystander.pid]):
            time.sleep(0.05)
        seen = [p for p in engines + [bystander.pid] if running_as(p, ENGINE)]
        self.assertEqual(seen, engines + [bystander.pid],
                         f"not all of {engines} and the bystander {bystander.pid} "
                         f"were seen running as {ENGINE}, so the case shows nothing")
        return driver, stub, engines, bystander

    def finish(self, driver):
        out, _ = driver.communicate(timeout=60)
        return subprocess.CompletedProcess(driver.args, driver.returncode, out)

    def assert_nothing_left(self, stub, engines, bystander):
        left = [p for p in engines if running_as(p, ENGINE)]
        self.assertEqual(left, [], f"engine(s) {left} started by the iteration's "
                         "fastchess still run after the driver's marker")
        self.assertFalse(self.stub_runs(stub),
                         f"fastchess {stub} still runs after the driver's marker")
        self.assertTrue(running_as(bystander.pid, ENGINE),
                        f"the bystander {ENGINE} {bystander.pid}, outside the "
                        "match, did not survive it")

    def signals(self):
        path = os.path.join(self.rec, "signals")
        if not os.path.exists(path):
            return []
        with open(path) as fh:
            return fh.read().split()

    def assert_int_first(self):
        """SIGINT is the one stop on which a real fastchess ends its own
        engines and saves its state, so a stop of the driver sends it first."""
        self.assertEqual(self.signals()[:1], ["SIGINT"], self.signals())

    def test_fastchess_dead_of_a_signal(self):
        for signum in (signal.SIGPIPE, signal.SIGTERM):
            with self.subTest(signal.Signals(signum).name):
                driver, stub, engines, bystander = self.start()
                os.kill(stub, signum)
                error = self.assert_failed_with(self.finish(driver), "RunError")
                self.assertIn(f"fastchess exited {-signum}", error)
                self.assert_nothing_left(stub, engines, bystander)

    def test_the_driver_stopped_by_term_or_hup(self):
        for signum in (signal.SIGTERM, signal.SIGHUP):
            with self.subTest(signal.Signals(signum).name):
                driver, stub, engines, bystander = self.start()
                os.kill(driver.pid, signum)
                error = self.assert_failed_with(self.finish(driver), "Terminated",
                                                status=128 + signum)
                self.assertIn(signal.Signals(signum).name, error)
                self.assert_nothing_left(stub, engines, bystander)
                self.assert_int_first()

    def test_the_driver_stopped_by_ctrl_c(self):
        # A terminal's Ctrl-C goes to its foreground process group, which is
        # the driver's.
        driver, stub, engines, bystander = self.start()
        os.killpg(driver.pid, signal.SIGINT)
        self.assert_failed_with(self.finish(driver), "KeyboardInterrupt",
                                status=130)
        self.assert_nothing_left(stub, engines, bystander)
        self.assert_int_first()

    def test_a_second_ctrl_c_does_not_cut_the_ending_short(self):
        """A fastchess that does not stop on the first SIGINT keeps the driver
        ending the group for seconds; a second Ctrl-C in them must not leave
        the group running, now that the terminal's Ctrl-C reaches the driver
        and no longer fastchess."""
        driver, stub, engines, bystander = self.start(S378_DEAF_INT="1")
        os.killpg(driver.pid, signal.SIGINT)
        deadline = time.time() + 10
        while "SIGINT" not in self.signals() and time.time() < deadline:
            time.sleep(0.01)
        self.assertIn("SIGINT", self.signals(), "fastchess got no SIGINT")
        os.killpg(driver.pid, signal.SIGINT)
        self.assert_failed_with(self.finish(driver), "KeyboardInterrupt",
                                status=130)
        self.assert_nothing_left(stub, engines, bystander)

    def test_an_iteration_over_its_timeout(self):
        driver, stub, engines, bystander = self.start(timeout_s=2)
        error = self.assert_failed_with(self.finish(driver), "RunError")
        self.assertIn("did not finish inside 2 s", error)
        self.assert_nothing_left(stub, engines, bystander)
        self.assert_int_first()


if __name__ == "__main__":
    unittest.main(verbosity=2)
