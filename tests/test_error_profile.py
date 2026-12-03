#!/usr/bin/env python3
"""The gate on tools/error_profile.py's `Engine`. S379, ruling 1 (option A).

WHY. S379 scores every sampled position of S152's games through this `Engine`,
and `tools/depth_vs_eval.py` imports the same class. Before S379 it returned a
score of 0 for a position answered with no score line, and it read a
`lowerbound` or `upperbound` line, or a score with no pv, as a value: the shapes
S214 removed from `tools/analyse_game.py` (2026-09-10_adversarial-F28). A silent
0 is a dead draw, and a cost table built on it looks exactly like a real one.
S018's figures (DEC-032, DEC-033) were taken with that older code.

THE LINE IT DRAWS. A position is answered by one `info` line carrying a score
and a pv, never a bound; anything else stops the run, exit non-zero, naming the
game and the ply. One exception, on purpose: a position with no legal move is
answered with a score and no pv beside `bestmove (none)` (S018's first run
charged 20 delivered mates as 1000 cp blunders until the tool accepted it), so
that answer, and only that one, is a value. Both sides of that line are cases
here.

WHY STUBS. Same reason as tests/test_analyse_game.py: the answers under test
are ones no correct engine gives on demand. The converter is a stub too, so
nothing is built: it prints three fixed rows, the start, after 1.e4 and after
1...e5, and the FENs matter only as text a message can name. Stdlib only.
"""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOL = os.path.join(ROOT, "tools", "error_profile.py")

START = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
AFTER_E4 = "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq e3 0 1"
AFTER_E5 = "rnbqkbnr/pppp1ppp/8/4p3/4P3/8/PPPP1PPP/RNBQKBNR w KQkq e6 0 2"

ROWS = "".join("\t".join(r) + "\n" for r in (
    ("0", "e4", "e2e4", START, "24"),
    ("1", "e5", "e7e5", AFTER_E4, "24"),
    ("2", "-", "-", AFTER_E5, "24")))

# One game, chesso as White, two engine plies: scored at positions 0, 1, 2.
PGN = """[Event "planted"]
[White "achesso"]
[Black "other"]
[Result "1/2-1/2"]

1. e4 {+0.10/5 0.100s} e5 {-0.10/5 0.100s} 1/2-1/2
"""


def stub(go_reply):
    """A UCI engine that answers the handshake and then `go_reply`."""
    return (
        "#!/bin/sh\n"
        "while read -r line; do\n"
        "  case \"$line\" in\n"
        "    uci) echo 'id name stub'; echo uciok ;;\n"
        "    isready) echo readyok ;;\n"
        "    go*)\n"
        + go_reply +
        "      ;;\n"
        "    quit) exit 0 ;;\n"
        "  esac\n"
        "done\n")


SILENT = stub("      echo 'bestmove e2e4'\n")
BOUNDS_ONLY = stub(
    "      echo 'info depth 5 score cp 300 lowerbound nodes 100 pv e2e4'\n"
    "      echo 'info depth 6 score cp -400 upperbound nodes 200 pv e2e4'\n"
    "      echo 'bestmove e2e4'\n")
SCORE_THEN_BOUND = stub(
    "      echo 'info depth 5 score cp 12 nodes 100 pv e2e4 e7e5'\n"
    "      echo 'info depth 6 score cp 999 lowerbound nodes 200 pv e2e4'\n"
    "      echo 'bestmove e2e4'\n")
# A score with no pv beside a real move: not the terminal answer, so not a value.
NO_PV_REAL_MOVE = stub(
    "      echo 'info depth 5 score cp 40 nodes 100'\n"
    "      echo 'bestmove e2e4'\n")
# The two terminal answers: mated, and stalemate. Every position answered so.
MATED = stub(
    "      echo 'info depth 0 score mate 0'\n"
    "      echo 'bestmove (none)'\n")
STALEMATE = stub(
    "      echo 'info depth 0 score cp 0'\n"
    "      echo 'bestmove (none)'\n")
# `bestmove (none)` with no score at all is still no answer.
NONE_SILENT = stub("      echo 'bestmove (none)'\n")
GOOD = stub(
    "      echo 'info depth 5 score cp 12 nodes 100 pv e2e4 e7e5'\n"
    "      echo 'bestmove e2e4'\n")


class ErrorProfileEngine(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="chesso-error-profile.")
        self.addCleanup(shutil.rmtree, self.dir, ignore_errors=True)
        self.pgn = os.path.join(self.dir, "match.pgn")
        with open(self.pgn, "w") as handle:
            handle.write(PGN)
        self.converter = os.path.join(self.dir, "converter.sh")
        rows = os.path.join(self.dir, "rows.tsv")
        with open(rows, "w") as handle:
            handle.write(ROWS)
        with open(self.converter, "w") as handle:
            handle.write("#!/bin/sh\ncat > /dev/null\ncat '%s'\n" % rows)
        os.chmod(self.converter, 0o755)
        self.raw = os.path.join(self.dir, "raw.tsv")

    def run_tool(self, engine_text):
        engine = os.path.join(self.dir, "engine.sh")
        with open(engine, "w") as handle:
            handle.write(engine_text)
        os.chmod(engine, 0o755)
        return subprocess.run(
            [sys.executable, TOOL, self.pgn, "--player", "achesso", "--engine", engine,
             "--converter", self.converter, "--nodes", "1", "--workers", "1",
             "--raw-out", self.raw],
            capture_output=True, text=True, timeout=60)

    def records(self):
        with open(self.raw) as handle:
            lines = handle.read().splitlines()
        head = lines[0].split("\t")
        return [dict(zip(head, line.split("\t"))) for line in lines[1:]]

    def refused(self, engine_text):
        done = self.run_tool(engine_text)
        self.assertNotEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("game 0, ply 0", done.stderr)
        self.assertIn(START, done.stderr)
        self.assertEqual(self.records(), [])

    def test_no_info_line_is_refused_naming_game_and_ply(self):
        """F28's shape: `bestmove` alone must not read as 0."""
        self.refused(SILENT)

    def test_bound_lines_alone_are_refused(self):
        self.refused(BOUNDS_ONLY)

    def test_a_score_without_pv_beside_a_real_move_is_refused(self):
        """The near side of the terminal exception: a move was found, so a score
        with no pv is not the answer to a position without one."""
        self.refused(NO_PV_REAL_MOVE)

    def test_bestmove_none_without_a_score_is_refused(self):
        self.refused(NONE_SILENT)

    def test_a_bound_does_not_overwrite_the_score_before_it(self):
        """Every position scores 12 from the side to move, so chesso's one move is
        ref 12 and cost 24; reading the bound would give 999."""
        done = self.run_tool(SCORE_THEN_BOUND)
        self.assertEqual(done.returncode, 0, done.stderr)
        got = [(r["ply"], r["ref"], r["cost"]) for r in self.records()]
        self.assertEqual(got, [("0", "12", "24")])

    def test_a_position_with_no_legal_move_is_a_value(self):
        """The far side of the line: `score mate 0` and `score cp 0` beside
        `bestmove (none)` are the two terminal answers and are read, as mated
        (clamped to -1000 from the side to move) and as 0."""
        done = self.run_tool(MATED)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual([(r["ref"], r["cost"], r["mate"]) for r in self.records()],
                         [("-1000", "-2000", "1")])
        done = self.run_tool(STALEMATE)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual([(r["ref"], r["cost"], r["mate"]) for r in self.records()],
                         [("0", "0", "0")])

    def test_a_scoring_run_still_works(self):
        """The control: a pv line and a move, read as before."""
        done = self.run_tool(GOOD)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual([(r["ref"], r["cost"]) for r in self.records()], [("12", "24")])


if __name__ == "__main__":
    unittest.main(verbosity=2)
