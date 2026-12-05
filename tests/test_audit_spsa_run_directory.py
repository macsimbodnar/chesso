#!/usr/bin/env python3
"""Regression test for adocs/audit/2026-12-01_tools_methods.md, F05 and F06.

Written by the audit, which left it out of tests/CMakeLists.txt: it was red at
bbe2cec and the audit fixes nothing. S364 fixed both findings and registered it
in the fast label, its five cases seen red first on the unfixed driver (8bad4a8,
whose tools/spsa_driver.py is e6037c2's blob). Since S364 the third F06 case,
a trajectory.tsv that is a directory, ends on the marker through F05's refusal
of a used directory; tests/test_spsa_driver.py plants the arbitrary exception
that case was written for. By hand:

    python3 tests/test_audit_spsa_run_directory.py

No game is played: every run uses the driver's own synthetic objective, and the
snapshot case builds a MatchObjective and never calls its play().

F05. A `run` without `--resume` into a directory an earlier run left: the
driver appends the new trajectory after the old one, rewrites run.json, and --
for a real match -- keeps playing the engine.snapshot the earlier run copied,
whatever engine the config now names.

F06. `run` prints SPSA-FAILED for a ConfigError or a RunError and for nothing
else, so any other exception ends in a traceback with no marker, where
DEV_MANUAL.md says "The last line is SPSA-DONE or SPSA-FAILED, both of them".
"""

import json
import os
import subprocess
import sys
import tempfile
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRIVER = os.path.join(REPO, "tools", "spsa_driver.py")
sys.path.insert(0, os.path.join(REPO, "tools"))

import spsa_driver  # noqa: E402

CONFIG = {"iterations": 5, "pairs_per_iter": 4, "seed": 3,
          "params": [{"name": "A", "start": 50, "min": 0, "max": 100,
                      "c_end": 4}]}
SIM = {"optimum": [70], "weights": [10], "sigmas": [20]}


class Box(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory(prefix="chesso-audit-spsa-")
        self.dir = self._dir.name
        self.cfg = self.write("cfg.json", CONFIG)
        self.sim = self.write("sim.json", SIM)
        self.out = os.path.join(self.dir, "run")

    def tearDown(self):
        self._dir.cleanup()

    def write(self, name, value):
        path = os.path.join(self.dir, name)
        with open(path, "w") as handle:
            json.dump(value, handle)
        return path

    def drive(self, *args):
        return subprocess.run([sys.executable, DRIVER, *args],
                              capture_output=True, text=True)

    def rows(self):
        with open(os.path.join(self.out, "trajectory.tsv")) as handle:
            return handle.read().splitlines()[1:]


class FreshRunIntoAnOldDirectory(Box):
    """F05."""

    def test_a_second_run_does_not_splice_into_the_first_trajectory(self):
        first = self.drive("run", self.cfg, "--out", self.out, "--sim", self.sim)
        self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
        # Precondition: one run, one row an iteration.
        self.assertEqual([row.split("\t")[0] for row in self.rows()],
                         ["0", "1", "2", "3", "4"])

        other = dict(CONFIG, seed=4)
        other["params"] = [dict(CONFIG["params"][0], start=20)]
        cfg2 = self.write("cfg2.json", other)
        self.drive("run", cfg2, "--out", self.out, "--sim", self.sim)

        iterations = [row.split("\t")[0] for row in self.rows()]
        self.assertEqual(len(iterations), len(set(iterations)),
                         "trajectory.tsv holds two runs' rows under one "
                         f"header: iterations {iterations}")

    def test_a_second_run_plays_the_engine_its_config_names(self):
        engines = []
        for word in ("one", "two"):
            path = os.path.join(self.dir, "engine_" + word)
            with open(path, "w") as handle:
                handle.write(f"#!/bin/sh\necho {word}\n")
            os.chmod(path, 0o755)
            engines.append(path)
        book = os.path.join(self.dir, "book.epd")
        open(book, "w").close()
        os.makedirs(self.out)

        said = []
        for engine in engines:
            try:
                objective = spsa_driver.MatchObjective(
                    {"engine": engine, "book": book, "book_size": 1}, [],
                    self.out)
            except spsa_driver.ConfigError as refused:
                # A refusal of the second run is a fix too; no fastchess on
                # PATH is not, and is this machine's and not the driver's.
                if "fastchess" in str(refused):
                    self.skipTest(str(refused))
                said.append("refused")
                continue
            said.append(subprocess.run([objective.engine], capture_output=True,
                                       text=True).stdout.strip())
        self.assertEqual(said[0], "one")
        self.assertIn(said[1], ("two", "refused"),
                      "the second run's config names engine_two and the "
                      f"snapshot it would play says {said[1]!r}")


class TheMarkerOnEveryExit(Box):
    """F06."""

    def last_line(self, proc):
        lines = (proc.stdout + proc.stderr).strip().splitlines()
        return lines[-1] if lines else ""

    def test_a_checkpoint_that_does_not_parse(self):
        self.drive("run", self.cfg, "--out", self.out, "--sim", self.sim,
                   "--crash-after", "2")
        # Precondition: the honest resume ends on its marker.
        good = self.drive("run", self.cfg, "--out", self.out, "--sim",
                          self.sim, "--resume")
        self.assertEqual(good.stdout.strip().splitlines()[-1], "SPSA-DONE")

        with open(os.path.join(self.out, "checkpoint.json"), "w") as handle:
            handle.write('{"k": 3\n')
        bad = self.drive("run", self.cfg, "--out", self.out, "--sim",
                         self.sim, "--resume")
        self.assertNotEqual(bad.returncode, 0)
        self.assertIn("SPSA-FAILED", bad.stdout,
                      f"no marker; the run's last line is "
                      f"{self.last_line(bad)!r}")

    def test_a_simulator_spec_that_cannot_be_read(self):
        missing = os.path.join(self.dir, "no_such_sim.json")
        bad = self.drive("run", self.cfg, "--out", self.out, "--sim", missing)
        self.assertNotEqual(bad.returncode, 0)
        self.assertIn("SPSA-FAILED", bad.stdout,
                      f"no marker; the run's last line is "
                      f"{self.last_line(bad)!r}")

    def test_a_run_directory_that_cannot_be_written(self):
        os.makedirs(os.path.join(self.out, "trajectory.tsv"))
        bad = self.drive("run", self.cfg, "--out", self.out, "--sim", self.sim)
        self.assertNotEqual(bad.returncode, 0)
        self.assertIn("SPSA-FAILED", bad.stdout,
                      f"no marker; the run's last line is "
                      f"{self.last_line(bad)!r}")


if __name__ == "__main__":
    unittest.main()
