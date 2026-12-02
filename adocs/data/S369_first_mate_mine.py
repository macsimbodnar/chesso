#!/usr/bin/env python3
"""The golden's script for tests/test_engine.cpp's "a narrowed window still finds a mate that
appears mid-search", both rows, since S369 (DEC-142; the coordinator's ruling of 2026-12-01).

    ~/.venv/chess/bin/python adocs/data/S369_first_mate_mine.py --engine build/src/chesso [--jobs 10]

(python-chess for the oracle, `.moltke.local.md`'s venv; `--no-oracle` runs under any python3.)

It replaces `adocs/data/S188_repair_goldens.py first-mate` for this case: that script
re-derives `first_mate_depth` and `mate_in` for the positions the case holds and picks no
position, so when S124's mop-up shipped (S369) and the second row's position stopped
having the case's shape -- cp1586 to cp1734 through depth 10, no mate inside the case's ten
iterations -- the golden had no script that could answer it. This one re-derives the first
row and picks the second.

THE CASE'S SHAPE, its own preconditions and assertions read from outside the engine. Driven
as the case's deepen() drives it (S188's deepen(), imported: a fresh process, `ucinewgame`,
`position fen F`, `go depth 10`, every `info score` line until `bestmove`), a position has
the shape when the iteration at FIRST_MATE_DEPTH (9, the depth the case's rows name) is the
first to report a mate; the iteration below it scores cp (precondition 2); FIRST_MATE_DEPTH
is above ASPIRATION_MIN_DEPTH, 2 (precondition 1); and every iteration from it through 10
reports one mate distance, which is the row's `mate_in`. Precondition 3, that the aspiration
schedule failed and re-searched, is the engine's own counter and only the case reads it: a
pick that fails it fails the case by name.

ROW 1 is the case's first position, kept as found by the reference binary at 2b54a4f (the
case's header); this script re-derives its two numbers and requires the shape.

ROW 2, THE RULE, written before the pick. The candidates are every FEN of
tests/assets/test_jsons/*.json: the files in sorted name order, each file's FENs in the
order they are written (a test case's start, then its expected positions), each FEN once,
row 1's position left out, nothing chosen by hand. The pick is the first candidate in that
order that has the shape on the tree the engine was built from, and no other. Its row is
`{FEN, mate_in, FIRST_MATE_DEPTH}`.

WHAT THE PICK IS, by tools and not by reading a board (CHESS rule): the engine's own
iterations above; its last line at depth 10 replayed by python-chess, its plies and whether
it ends in checkmate; and Stockfish through python-chess, TOOLCHAIN.md's safe form, at
`Limit(depth=20)` and at DEC-319 (3)'s 5000000 nodes, both printed: on the S369 tree the
pick reads #+7 at depth 20 and #+5 at 5000000 nodes, the engine's own distance, so depth
20 alone can report a longer mate than the shortest.

Also printed, deciding nothing: every candidate with a mate first at some depth 3 to 9 under
the same preconditions, so a later tree's reader sees what else the set holds. Run on
97d86ff (mop-up at zero) the rule's pick is `1r6/4k3/8/8/8/8/r7/R4K2 b - - 1 1`, not the
landed `r4k2/R7/8/8/8/8/4K3/1R6 w - - 1 2`, which is the second with the shape there: the
landed row came from the reference binary at 2b54a4f, and this rule is new with S369, not
a re-derivation of it (adocs/data/S369_first_mate.txt).

History. Written first as a reading for the ruling, over each test case's start FEN alone;
that run found neither row's position among the 128 it read, both being expected positions
(castling.json, famous.json), and the reader was amended to every FEN before any pick was
taken. Both runs are in adocs/data/S369_first_mate.txt.

Exit 0 and S369-FIRST-MATE-DONE when row 1 has the shape and row 2 has a pick; else exit 1
and S369-FIRST-MATE-FAILED.
"""

import argparse
import concurrent.futures
import glob
import importlib.util
import json
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ASPIRATION_MIN_DEPTH = 2
FIRST_MATE_DEPTH = 9
DEPTH = 10
ROW_1 = "r3r1k1/pp3pbp/1qp1b1p1/1BB5/3P4/Q1n2N2/P4PPP/3R1K1R b - - 5 18"
STOCKFISH = "/usr/games/stockfish"


def s188():
    path = os.path.join(REPO, "adocs", "data", "S188_repair_goldens.py")
    spec = importlib.util.spec_from_file_location("s188", path)
    module = importlib.util.module_from_spec(spec)
    saved = sys.argv
    sys.argv = [path]
    try:
        spec.loader.exec_module(module)
    finally:
        sys.argv = saved
    return module


def fens():
    seen = []

    def walk(node):
        if isinstance(node, dict):
            for key, value in node.items():
                if key == "fen" and isinstance(value, str):
                    if value not in seen:
                        seen.append(value)
                else:
                    walk(value)
        elif isinstance(node, list):
            for value in node:
                walk(value)

    for path in sorted(glob.glob(os.path.join(REPO, "tests", "assets", "test_jsons", "*.json"))):
        with open(path) as handle:
            walk(json.load(handle))
    return seen


def shape_of(iterations):
    """(first mate depth, distance) under the case's preconditions, or None."""
    mates = [d for d, kind, _ in iterations if kind == "mate"]
    if not mates:
        return None
    first = min(mates)
    below = [kind for d, kind, _ in iterations if d == first - 1]
    distances = sorted({v for d, kind, v in iterations if kind == "mate" and d >= first})
    after = [kind for d, kind, _ in iterations if d >= first]
    if first <= ASPIRATION_MIN_DEPTH or below != ["cp"] or len(distances) != 1 or \
            any(kind != "mate" for kind in after):
        return None
    return first, distances[0]


def oracle(fen):
    """Stockfish at TOOLCHAIN.md's Limit(depth=20) and at DEC-319 (3)'s 5000000 nodes, each on a
    fresh game: at depth 20 it can report a longer mate than the shortest."""
    import chess
    import chess.engine
    out = []
    with chess.engine.SimpleEngine.popen_uci(STOCKFISH) as engine:
        for name, limit in (("depth 20", chess.engine.Limit(depth=20)),
                            ("5000000 nodes", chess.engine.Limit(nodes=5000000))):
            info = engine.analyse(chess.Board(fen), limit, game=object())
            out.append("%s: %s, depth %s, nodes %s, pv %s" % (
                name, info["score"].relative, info.get("depth"), info.get("nodes"),
                " ".join(m.uci() for m in info.get("pv", []))))
    return "; ".join(out)


def engine_line(engine, fen):
    """The last iteration's line at `go depth DEPTH`, replayed by python-chess: its plies and
    whether it ends in checkmate."""
    import subprocess
    import chess
    proc = subprocess.Popen([engine], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True,
                            bufsize=1)

    def send(text):
        proc.stdin.write(text + "\n")
        proc.stdin.flush()

    send("uci")
    send("ucinewgame")
    send("isready")
    while "readyok" not in proc.stdout.readline():
        pass
    send("position fen " + fen)
    send("go depth %d" % DEPTH)
    last = None
    while True:
        text = proc.stdout.readline()
        if not text:
            break
        if text.startswith("info score"):
            last = text.split()
        if text.startswith("bestmove"):
            break
    send("quit")
    proc.wait()
    pv = last[last.index("pv") + 1:] if last and "pv" in last else []
    board = chess.Board(fen)
    for move in pv:
        board.push_uci(move)
    return "%s, its line %s, %d plies, checkmate at its end: %s" % (
        " ".join(last[1:4]) if last else "none", " ".join(pv), len(pv), board.is_checkmate())


def line(iterations):
    return "  ".join("d%d:%s%d" % (d, kind, value) for d, kind, value in iterations)


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--engine", required=True)
    ap.add_argument("--jobs", type=int, default=1)
    ap.add_argument("--no-oracle", action="store_true")
    args = ap.parse_args(argv)
    deepen = s188().deepen
    ok = True

    first = deepen(args.engine, ROW_1, DEPTH)
    shape = shape_of(first)
    print("row 1  %s" % ROW_1)
    print("  %s" % line(first))
    if shape is None or shape[0] != FIRST_MATE_DEPTH:
        print("  NOT THE CASE'S SHAPE: first mate and distance %s" % (shape,))
        ok = False
    else:
        print("  first_mate_depth %d, mate_in %d" % shape)
        if not args.no_oracle:
            print("  the engine at depth %d: %s" % (DEPTH, engine_line(args.engine, ROW_1)))
            print("  stockfish: %s" % oracle(ROW_1))

    every = [f for f in fens() if f != ROW_1]
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.jobs) as pool:
        read = list(pool.map(lambda fen: deepen(args.engine, fen, DEPTH), every))
    pick = None
    shaped = 0
    for fen, iterations in zip(every, read):
        s = shape_of(iterations)
        if s is None or s[0] > FIRST_MATE_DEPTH:
            continue
        shaped += 1
        mark = ""
        if s[0] == FIRST_MATE_DEPTH and pick is None:
            pick = (fen, s[1], iterations)
            mark = "  <- the pick"
        print("shape  d%d  mate %-3d %s%s" % (s[0], s[1], fen, mark))
    print("%d candidates read, %d with a mate first at 3 to %d under the preconditions" % (
        len(every), shaped, FIRST_MATE_DEPTH))

    if pick is None:
        print("row 2  NO CANDIDATE has the shape at depth %d" % FIRST_MATE_DEPTH)
        ok = False
    else:
        fen, mate_in, iterations = pick
        print("row 2  %s" % fen)
        print("  %s" % line(iterations))
        print("  first_mate_depth %d, mate_in %d" % (FIRST_MATE_DEPTH, mate_in))
        if not args.no_oracle:
            print("  the engine at depth %d: %s" % (DEPTH, engine_line(args.engine, fen)))
            print("  stockfish: %s" % oracle(fen))
        print("the rows, for tests/test_engine.cpp:")
        print('  {"%s", %d, %d},' % (ROW_1, shape[1] if shape else 0, FIRST_MATE_DEPTH))
        print('  {"%s", %d, %d},' % (fen, mate_in, FIRST_MATE_DEPTH))

    print("S369-FIRST-MATE-DONE" if ok else "S369-FIRST-MATE-FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
