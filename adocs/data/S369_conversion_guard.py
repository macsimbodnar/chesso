#!/usr/bin/env python3
"""S369: the positions tests/test_conversion.cpp plays, picked by a rule, never by a reading
of a board (CHESS rule), and re-derived by this script whenever either end moves (DEC-142).

    PY=~/.venv/chess/bin/python
    $PY adocs/data/S369_conversion_guard.py scan --head HEAD_CHESSO --candidate CAND_CHESSO \
        --out adocs/data/S369_guard_scan.tsv [--nodes 100000] [--workers 10]
    $PY adocs/data/S369_conversion_guard.py pick adocs/data/S369_guard_scan.tsv
    $PY adocs/data/S369_conversion_guard.py verify --head HEAD_CHESSO --candidate CAND_CHESSO \
        adocs/data/S369_guard_scan.tsv [--nodes 100000]

THE STARTS are S124's P1 starts (`adocs/data/S124_p1_head_fresh.tsv`'s 200 KRvK rows and
`S124_p1_head_kbb.tsv`'s 126 KBBvK rows): positions of the project's own self-play that the
Syzygy 3-4-5 tables, read through python-chess, call won for the side with men at a zeroed
halfmove clock, which is a win inside the fifty-move rule by the tables' definition. Only
the id, class and FEN columns are read; the records' outcomes are P1's two-process protocol
and play no part here.

THE PROTOCOL is the test's, exactly, and it is not P1's. One engine process plays both
sides, as tools/datagen plays the corpus (one table for the game, cleared at its start):
`uci`, `setoption name Hash value 16`, `ucinewgame`, `isready`, then a ply at a time
`position fen START moves ...` with every move so far and `go nodes NODES`, the move being
the `bestmove`. Threads is fixed at 1 by the engine and OwnBook is off by default. The
game ends under the laws, in tools/datagen_rules.hpp's order: no legal move (checkmate or
stalemate), insufficient material, the halfmove clock at 100, the third occurrence of a
position. No adjudication, no resignation and no other bound: the start's clock is 0 and
neither side can capture or move a pawn without changing the class, so the fifty-move rule
is the 100-ply bound P1 used. Converted is checkmate of the lone king.

SCAN plays every start with both engines, a fresh process a game, and writes one row an
engine a start: id class fen engine converted plies end moves.

PICK applies the rule, fixed before the scan was run (2026-12-01): for each class in
CLASSES, the starts HEAD does not convert and the candidate does; of those, the one the
candidate mates in the fewest plies, ties to the lower id in the file's order; the most
margin to the fifty-move rule a candidate game can have, and the shortest green test. It
prints how many starts qualify per class, the pick, both games, and the tables' verdict
(WDL and DTZ for the side to move) read from ~/syzygy, and refuses a pick the tables do not
call won for the side with men.

VERIFY replays the two picks in the test's own order in ONE process per engine (the test
binary plays them one after the other, `ucinewgame` between), and holds each game to the
scan's move list: what the test plays is what the scan recorded. It also reads each pick at
the budgets either side of NODES (a reading of the margin, deciding nothing).

Markers: S369-GUARD-SCAN-DONE, S369-GUARD-PICK-DONE, S369-GUARD-VERIFY-DONE, and
S369-GUARD-FAILED on any exit that is not a success.
"""

import argparse
import concurrent.futures
import hashlib
import os
import subprocess
import sys
import time

import chess
import chess.syzygy

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TB = os.path.expanduser("~/syzygy")
CLASSES = ("KRvK", "KBBvK")
SOURCES = {
    "KRvK": os.path.join(REPO, "adocs", "data", "S124_p1_head_fresh.tsv"),
    "KBBvK": os.path.join(REPO, "adocs", "data", "S124_p1_head_kbb.tsv"),
}
FIELDS = ("id", "class", "fen", "engine", "converted", "plies", "end", "moves")
MARGIN_BUDGETS = (80000, 90000, 110000, 120000)


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def read_starts():
    starts = []
    for name in CLASSES:
        with open(SOURCES[name]) as handle:
            for line in handle:
                if line.startswith("#") or line.startswith("id\t"):
                    continue
                fields = line.rstrip("\n").split("\t")
                if fields[1] == name:
                    starts.append(dict(id=fields[0], cls=fields[1], fen=fields[4]))
    return starts


class Engine:
    """The UCI exchange the test makes through uci_process_line(), over a pipe."""

    def __init__(self, path):
        self.proc = subprocess.Popen([path], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                     stderr=subprocess.DEVNULL, text=True, bufsize=1)
        self.send("uci")
        self.until("uciok")
        self.send("setoption name Hash value 16")

    def send(self, line):
        self.proc.stdin.write(line + "\n")
        self.proc.stdin.flush()

    def until(self, token):
        while True:
            line = self.proc.stdout.readline()
            if not line:
                raise RuntimeError("the engine closed its output waiting for %s" % token)
            words = line.split()
            if words and words[0] == token:
                return words

    def new_game(self):
        self.send("ucinewgame")
        self.send("isready")
        self.until("readyok")

    def best(self, fen, moves, nodes):
        self.send("position fen %s%s" % (fen, (" moves " + " ".join(moves)) if moves else ""))
        self.send("go nodes %d" % nodes)
        return self.until("bestmove")[1]

    def close(self):
        try:
            self.send("quit")
            self.proc.wait(timeout=10)
        except Exception:
            self.proc.kill()


def end_of(board):
    """The laws in tools/datagen_rules.hpp's order, or None while the game goes on."""
    if not any(board.legal_moves):
        return "mate" if board.is_check() else "stalemate"
    if board.is_insufficient_material():
        return "material"
    if board.halfmove_clock >= 100:
        return "fifty"
    if board.is_repetition(3):
        return "threefold"
    return None


def play(engine, fen, nodes):
    board = chess.Board(fen)
    men = chess.WHITE if any(c in "QRBN" for c in fen.split()[0]) else chess.BLACK
    engine.new_game()
    moves = []
    while True:
        end = end_of(board)
        if end is not None:
            break
        move = engine.best(fen, moves, nodes)
        board.push_uci(move)
        moves.append(move)
    converted = int(end == "mate" and board.turn != men)
    return converted, len(moves), end, moves


def play_fresh(path, start, nodes):
    engine = Engine(path)
    try:
        return play(engine, start["fen"], nodes)
    finally:
        engine.close()


def scan(args):
    starts = read_starts()
    began = time.time()
    rows = {}
    engines = (("head", args.head), ("candidate", args.candidate))
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {}
        for label, path in engines:
            for s in starts:
                futures[pool.submit(play_fresh, path, s, args.nodes)] = (label, s)
        for future in concurrent.futures.as_completed(futures):
            label, s = futures[future]
            rows[(s["id"], label)] = future.result()
    with open(args.out, "w") as out:
        out.write("# S369 guard scan: nodes %d, head %s sha256 %s, candidate %s sha256 %s, "
                  "starts %s sha256 %s and %s sha256 %s, %d starts, %.0f s\n" % (
                      args.nodes, args.head, sha256(args.head), args.candidate,
                      sha256(args.candidate), os.path.relpath(SOURCES["KRvK"], REPO),
                      sha256(SOURCES["KRvK"]), os.path.relpath(SOURCES["KBBvK"], REPO),
                      sha256(SOURCES["KBBvK"]), len(starts), time.time() - began))
        out.write("\t".join(FIELDS) + "\n")
        for s in starts:
            for label, _ in engines:
                converted, plies, end, moves = rows[(s["id"], label)]
                out.write("\t".join((s["id"], s["cls"], s["fen"], label, str(converted),
                                     str(plies), end, " ".join(moves))) + "\n")
    print("scan: %d starts, two engines, %.0f s, records %s" % (len(starts),
                                                                time.time() - began, args.out))
    print("S369-GUARD-SCAN-DONE")
    return 0


def read_scan(path):
    header = ""
    rows = []
    with open(path) as handle:
        for line in handle:
            if line.startswith("#"):
                header = line.strip()
                continue
            if line.startswith("id\t"):
                continue
            rows.append(dict(zip(FIELDS, line.rstrip("\n").split("\t"))))
    return header, rows


def picks_of(rows):
    by = {}
    order = []
    for r in rows:
        if r["id"] not in by:
            order.append(r["id"])
            by[r["id"]] = {}
        by[r["id"]][r["engine"]] = r
    out = {}
    for name in CLASSES:
        ids = [i for i in order if by[i]["head"]["class"] == name]
        qualify = [i for i in ids
                   if by[i]["head"]["converted"] == "0" and by[i]["candidate"]["converted"] == "1"]
        counts = dict(
            starts=len(ids),
            head=sum(by[i]["head"]["converted"] == "1" for i in ids),
            candidate=sum(by[i]["candidate"]["converted"] == "1" for i in ids),
            head_alone=sum(by[i]["head"]["converted"] == "1" and
                           by[i]["candidate"]["converted"] == "0" for i in ids),
            qualify=len(qualify))
        pick = min(qualify, key=lambda i: (int(by[i]["candidate"]["plies"]), ids.index(i))) \
            if qualify else None
        out[name] = (counts, pick, by.get(pick))
    return out


def pick(args):
    header, rows = read_scan(args.scan)
    print("scan %s sha256 %s" % (args.scan, sha256(args.scan)))
    print(header)
    ok = True
    with chess.syzygy.open_tablebase(TB) as tb:
        for name, (counts, chosen, pair) in picks_of(rows).items():
            print("%-6s starts %d; converted: head %d, candidate %d; head alone %d; "
                  "qualify (head draws, the candidate mates) %d" % (
                      name, counts["starts"], counts["head"], counts["candidate"],
                      counts["head_alone"], counts["qualify"]))
            if chosen is None:
                print("  no start qualifies: no pick")
                ok = False
                continue
            fen = pair["head"]["fen"]
            board = chess.Board(fen)
            wdl = tb.probe_wdl(board)
            dtz = tb.probe_dtz(board)
            men = chess.WHITE if any(c in "QRBN" for c in fen.split()[0]) else chess.BLACK
            view = wdl if board.turn == men else -wdl
            print("  pick %s  %s" % (chosen, fen))
            print("  tables: WDL %d and DTZ %d for the side to move; for the side with men WDL %d%s"
                  % (wdl, dtz, view, "" if view == 2 else "  NOT A WIN: refused"))
            ok = ok and view == 2
            for label in ("head", "candidate"):
                r = pair[label]
                print("  %-9s converted %s, %s plies, ends %s: %s" % (
                    label, r["converted"], r["plies"], r["end"], r["moves"]))
    if not ok:
        print("S369-GUARD-FAILED")
        return 1
    print("S369-GUARD-PICK-DONE")
    return 0


def verify(args):
    header, rows = read_scan(args.scan)
    picks = picks_of(rows)
    ok = True
    for label, path in (("head", args.head), ("candidate", args.candidate)):
        engine = Engine(path)
        try:
            for name in CLASSES:
                counts, chosen, pair = picks[name]
                expect = pair[label]
                got = play(engine, expect["fen"], args.nodes)
                same = (" ".join(got[3]) == expect["moves"])
                ok = ok and same and str(got[0]) == expect["converted"]
                print("%-9s %-6s %s: converted %d, %d plies, ends %s; the scan's move list %s" % (
                    label, name, chosen, got[0], got[1], got[2], "equal" if same else "DIFFERS"))
        finally:
            engine.close()
    print("margin, a reading deciding nothing: each pick at the budgets beside %d, a fresh "
          "process a game" % args.nodes)
    for name in CLASSES:
        counts, chosen, pair = picks[name]
        for label, path in (("head", args.head), ("candidate", args.candidate)):
            cells = []
            for nodes in MARGIN_BUDGETS:
                converted, plies, end, _ = play_fresh(path, dict(fen=pair[label]["fen"]), nodes)
                cells.append("%d: %s %d" % (nodes, end, plies))
            print("  %-6s %-9s %s" % (name, label, "; ".join(cells)))
    if not ok:
        print("S369-GUARD-FAILED")
        return 1
    print("S369-GUARD-VERIFY-DONE")
    return 0


def main(argv):
    ap = argparse.ArgumentParser(description="S369's conversion guard positions.")
    sub = ap.add_subparsers(dest="command", required=True)
    c = sub.add_parser("scan")
    c.add_argument("--head", required=True)
    c.add_argument("--candidate", required=True)
    c.add_argument("--out", required=True)
    c.add_argument("--nodes", type=int, default=100000)
    c.add_argument("--workers", type=int, default=10)
    c = sub.add_parser("pick")
    c.add_argument("scan")
    c = sub.add_parser("verify")
    c.add_argument("--head", required=True)
    c.add_argument("--candidate", required=True)
    c.add_argument("--nodes", type=int, default=100000)
    c.add_argument("scan")
    args = ap.parse_args(argv)
    try:
        return {"scan": scan, "pick": pick, "verify": verify}[args.command](args)
    except Exception as error:  # the marker on every exit, WATCHERS
        print("error: %r" % (error,))
        print("S369-GUARD-FAILED")
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
