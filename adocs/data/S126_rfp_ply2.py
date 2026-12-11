#!/usr/bin/env python3
"""S126, DEC-393 (5). The ply-2 case of tests/test_engine.cpp, "reverse futility at
ply 2 does not hide a mate from the side to move": its row picked again, and its
`first_exact` read, on a tree whose constants moved the row S252 found.

    python3 adocs/data/S126_rfp_ply2.py profile SHIPPED M06A   # the pick
    python3 adocs/data/S126_rfp_ply2.py first SHIPPED ROOT      # first_exact at ROOT

WHY. At S126's refit the case's root of S252, `rbrb2R1/p1p1p2p/P1P1P2P/8/8/6K1/8/7k b`,
still reports its mate on the shipped build, and on a build carrying M06a
(tools/mutants/search.py `M06a_rfp_ply_floor_minus1`) it reports it too: the case
stopped killing the mutant it was found for. S252 found that row with a scratch
profile under .tuning/coord/S252/ (gitignored), over a defender list it did not
keep; this file is that profile, tracked, with the list rebuilt from the tracked
mate set, and S083s_rfp_ply2.py's reader with the root as an argument rather than
a constant (adocs/data/ is append-only, so S083s's file is not edited).

THE LIST. Every defender node of adocs/data/S145_mate_set.tsv, in file order: a row
of distance m lists its defender nodes at plies 1, 3, ...; node j is mated in
m - 1 - j, so the engine's report of it is `mate -(m - 1 - j)`. 186 nodes.

THE PROFILE, S252's (`profile.py` and `cmp.py` there, read 2026-12-04): each node in
a fresh `ucinewgame`, `go depth d` for d = 3 to 12, the last score line's score; a
node's profile is the depths at which that score is its own `mate` distance. A
node is printed when the two builds' profiles differ.

THE PICK, the shape S252's comment names for its row: the shipped build reports the
mate at every depth from 4 to 12 and the mutant at none. The ply-2 node is the
picked row's next defender node in the mate set. The case's own preconditions --
the rule firing at the floor's ply, the PV search at ply 2 mated, the root's report
-- are what the case asserts; this file does not repeat them.

FIRST is S083s_rfp_ply2.py's reading at the root given, over UCI by
adocs/data/S154_floor_margin_sweep.py's `engine_t`, `go depth 8`: the first
iteration reporting `mate -2`, and whether the last holds it.

The engine's own reports, read back; nothing here asks a chess question
(CLAUDE.md). Standard library only.
"""

import importlib.util
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
MATE_SET = os.path.join(HERE, "S145_mate_set.tsv")
DEPTHS = range(3, 13)
FIRST_DEPTH = 8
FIRST_DISTANCE = -2
SHAPE = "." + "#" * 9  # d3 none, d4..d12 the mate


def defenders():
    """(fen, distance, row, next node or None) over every defender node; a row is
    numbered by its line in the file, as S252's comment numbers it (row 70)."""
    out = []
    rows = [(number, line.rstrip("\n").split("\t"))
            for number, line in enumerate(open(MATE_SET), 1) if not line.startswith("#")]
    header, rows = rows[0][1], rows[1:]
    nodes_at = header.index("defender_nodes")
    distance_at = header.index("distance")
    for number, row in rows:
        m = int(row[distance_at])
        nodes = [x for x in row[nodes_at].split("|") if x.strip()]
        for j, fen in enumerate(nodes):
            nxt = nodes[j + 1] if j + 1 < len(nodes) else None
            out.append((fen, -(m - 1 - j), number, nxt))
    return out


def run(engine, rows, depth):
    p = subprocess.Popen([engine], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                         text=True, bufsize=1)

    def send(line):
        p.stdin.write(line + "\n")
        p.stdin.flush()

    send("uci")
    while "uciok" not in p.stdout.readline():
        pass
    out = []
    for fen, _distance, _row, _next in rows:
        send("ucinewgame")
        send("position fen " + fen)
        send("go depth %d" % depth)
        last = None
        while True:
            line = p.stdout.readline()
            if not line:
                raise SystemExit("%s exited during a search" % engine)
            if line.startswith("info") and " score " in line:
                t = line.split()
                last = (t[t.index("score") + 1], int(t[t.index("score") + 2]))
            if line.startswith("bestmove"):
                break
        out.append(last)
    send("quit")
    p.wait()
    return out


def profile_of(engine, rows):
    with ThreadPoolExecutor(10) as ex:
        by_depth = list(ex.map(lambda d: run(engine, rows, d), DEPTHS))
    return ["".join("#" if by_depth[k][i] == ("mate", rows[i][1]) else "."
                    for k in range(len(DEPTHS))) for i in range(len(rows))]


def profile(shipped, mutant):
    rows = defenders()
    a, b = profile_of(shipped, rows), profile_of(mutant, rows)
    print("%d defender nodes of %s, go depth %d to %d" %
          (len(rows), os.path.basename(MATE_SET), DEPTHS[0], DEPTHS[-1]))
    picks = []
    for i, (fen, distance, number, nxt) in enumerate(rows):
        if a[i] == b[i]:
            continue
        print("%3d  row %2d  mate %d  ship %s  mut %s  %s" % (i, number, distance, a[i], b[i], fen))
        if distance == FIRST_DISTANCE and a[i] == SHAPE and "#" not in b[i]:
            picks.append((i, fen, nxt))
    separating = sum(1 for i in range(len(rows)) if a[i] != b[i])
    print("%d separate" % separating)
    if len(picks) != 1:
        print("%d nodes have the shape (mate %d, shipped %s, the mutant none): no pick" %
              (len(picks), FIRST_DISTANCE, SHAPE))
        return 1
    i, fen, nxt = picks[0]
    print("pick %d: root %s" % (i, fen))
    print("        ply_two %s" % nxt)
    return 0 if nxt else 1


def load_sweep():
    spec = importlib.util.spec_from_file_location(
        "S154_floor_margin_sweep", os.path.join(HERE, "S154_floor_margin_sweep.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def first(shipped, root):
    engine = load_sweep().engine_t(shipped, {})
    iterations, nodes = engine.iterations(root, FIRST_DEPTH)
    engine.close()
    first_exact = 0
    for depth, is_mate, value in iterations:
        print("  depth %2d  %s %d" % (depth, "mate" if is_mate else "cp", value))
        if is_mate and value == FIRST_DISTANCE and first_exact == 0:
            first_exact = depth
    last = iterations[-1] if iterations else None
    held = last is not None and last[1] and last[2] == FIRST_DISTANCE
    print("iterations %d, nodes %d" % (len(iterations), nodes))
    print("first_exact %d" % first_exact)
    print("mate %d at the last iteration: %s" % (FIRST_DISTANCE, "yes" if held else "no"))
    return 0 if len(iterations) == FIRST_DEPTH and first_exact and held else 1


def main(argv):
    if len(argv) == 3 and argv[0] == "profile":
        return profile(argv[1], argv[2])
    if len(argv) == 3 and argv[0] == "first":
        return first(argv[1], argv[2])
    raise SystemExit("usage: S126_rfp_ply2.py profile SHIPPED M06A | first SHIPPED ROOT")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
