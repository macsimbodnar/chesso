#!/usr/bin/env python3
"""How S124's SPRTs ended their games: terminations by kind and by the candidate's result.

    ~/.venv/chess/bin/python -I adocs/data/S124_adjudication.py LABEL=PGN...

`adocs/data/S124_adjudication.txt` is the reading, with the command that made it. Asked by the
plan review's `2026-12-01_plan_adversarial-F05`: `fastchess.sh` adjudicates on the engines' own
scores -- a resignation when both report 400 cp or more against one side for three moves, a draw
when both report 10 cp or less for eight moves from move 40 -- so a term that scales the
reported endgame score changes when its own games are adjudicated. A reading, not a verdict.

Per run, every game written: its kind from its Termination header and the reason fastchess
writes in its last move's comment -- adjudicated by resignation (`... wins by adjudication`), by
the draw rule (`Draw by adjudication`), or played to a normal end (mate, threefold, the
fifty-move rule, insufficient material, stalemate) -- and the candidate's result in it (the side
whose name starts `cand-`). Mean plies per kind. For each resignation, whose own report the
adjudication waited for: per side the first of its moves from which every report to the end is
past 400 cp the result's way (the PGN's score comments, the mover's own view), the later of the
two being the side the two-sided rule waited for, and by how many plies.

Then the same over the games whose final position lies in one of the cells F1 scales: the
position put on a board by python-chess from the game's FEN and moves, and each side taken as the
strong side by a port of src/evaluation.cpp's endgame_cell() (S124's thirteen cells; F1 is P=0
with d <= 0, P=0 with d = 1, and opposite bishops with P <= 2; F2 the other P <= 2 cells). The
engine scales by the cell of the side its stage-one score favours, which a PGN does not hold, so
"in F1" here is either side's cell being one of F1's: a superset of the games F1 scaled at their
end. Counts games, results and material on a board; no chess judgement.
"""
import io
import re
import sys
from collections import Counter, defaultdict

import chess
import chess.pgn

F1 = {0, 1, 9}
F2 = {2, 3, 4, 5, 6, 7, 8}
NONE = 13
PHASE = {chess.KNIGHT: 1, chess.BISHOP: 1, chess.ROOK: 2, chess.QUEEN: 4}
LIGHT = chess.BB_LIGHT_SQUARES


def cell(board, strong):
    """src/evaluation.cpp's endgame_cell() for `strong`, on a python-chess board."""
    other = not strong
    pawns = len(board.pieces(chess.PAWN, strong))
    wb, bb = board.pieces(chess.BISHOP, chess.WHITE), board.pieces(chess.BISHOP, chess.BLACK)
    bishop_each = len(wb) == 1 and len(bb) == 1
    knights_queens = any(board.pieces(t, c) for t in (chess.KNIGHT, chess.QUEEN) for c in chess.COLORS)
    if pawns > 2 and (not bishop_each or knights_queens):
        return NONE
    if board.occupied_co[chess.WHITE] == board.kings & board.occupied_co[chess.WHITE] or \
            board.occupied_co[chess.BLACK] == board.kings & board.occupied_co[chess.BLACK]:
        return NONE
    if bishop_each and bool(int(wb) & LIGHT) != bool(int(bb) & LIGHT):
        wr, br = board.pieces(chess.ROOK, chess.WHITE), board.pieces(chess.ROOK, chess.BLACK)
        if knights_queens:
            return NONE
        if not wr and not br:
            return 9 if pawns <= 2 else (10 if pawns <= 4 else 11)
        return 12 if len(wr) == 1 and len(br) == 1 else NONE
    if pawns > 2:
        return NONE

    def units(side):
        return sum(v * len(board.pieces(t, side)) for t, v in PHASE.items())

    d = units(strong) - units(other)
    return 3 * pawns + (0 if d <= 0 else (1 if d == 1 else 2))


def kind_of(termination, reason):
    if termination == "adjudication":
        return "adj. draw rule" if reason.startswith("Draw") else "adj. resignation"
    if reason.endswith("mates"):
        return "normal, mate"
    return "normal, " + {"Draw by 3-fold repetition": "threefold",
                         "Draw by fifty moves rule": "fifty-move",
                         "Draw by insufficient mating material": "insufficient",
                         "Draw by stalemate": "stalemate"}.get(reason, reason)


KINDS = ["adj. resignation", "adj. draw rule", "normal, mate", "normal, threefold",
         "normal, fifty-move", "normal, insufficient", "normal, stalemate"]


def read(path):
    raw = open(path, encoding="utf-8", errors="replace").read()
    for chunk in re.split(r"(?m)^(?=\[Event )", raw):
        if not chunk.strip():
            continue
        head = dict(re.findall(r'^\[(\w+) "([^"]*)"\]', chunk, re.M))
        body = chunk.split("\n\n", 1)[1] if "\n\n" in chunk else ""
        comments = re.findall(r"\{([^}]*)\}", body)
        m = re.search(r"n=\d+, (.*)$", comments[-1]) if comments else None
        reason = m.group(1) if m else ""
        board = chess.pgn.read_game(io.StringIO(chunk), Visitor=chess.pgn.BoardBuilder)
        cand_white = head["White"].startswith("cand-")
        white_points = {"1-0": 1.0, "0-1": 0.0, "1/2-1/2": 0.5}[head["Result"]]
        cand = white_points if cand_white else 1.0 - white_points
        cells = {cell(board, chess.WHITE), cell(board, chess.BLACK)}
        kind = kind_of(head["Termination"], reason)
        yield {"kind": kind, "cand": cand,
               "plies": int(head.get("PlyCount", "0")),
               "f1": bool(cells & F1), "f2": bool(cells & F2) and not (cells & F1),
               "held": held_out(comments, head, cand_white, cand) if kind == "adj. resignation" else None}


SCORE = re.compile(r"^([+-]?)(M?)([0-9.]+)/")


def own_score(comment):
    """The mover's own reported score in centipawns, a mate as +-100000; None if absent."""
    m = SCORE.match(comment.strip())
    if not m:
        return None
    value = 100000.0 if m.group(2) else 100.0 * float(m.group(3))
    return -value if m.group(1) == "-" else value


def held_out(comments, head, cand_white, cand):
    """Which side's own report reached the resignation threshold last, and by how many plies.

    For each side, the onset is the first of its moves from which every one of its reports to
    the game's end is past 400 cp the result's way (the winner's +400 or more, the loser's -400
    or less). The resignation fires once both have held it three moves, so the side with the
    later onset is the one the adjudication waited for. The two sides move on alternate plies,
    so the onsets always differ. Returns ("cand" | "ref", plies).
    """
    black_first = head.get("FEN", "").split()[1:2] == ["b"]
    onset = {}
    for who in ("cand", "ref"):
        wins = (cand == 1.0) == (who == "cand")
        first = None
        for k, c in enumerate(comments):
            white_move = (k % 2 == 0) != black_first
            if (white_move == cand_white) != (who == "cand"):
                continue
            s = own_score(c)
            past = s is not None and (s >= 400 if wins else s <= -400)
            if past and first is None:
                first = k
            elif not past:
                first = None
        onset[who] = first if first is not None else len(comments)
    gap = onset["cand"] - onset["ref"]
    return ("cand" if gap > 0 else "ref", abs(gap))


def table(label, games):
    n = len(games)
    print("%s: %d games" % (label, n))
    print("  %-22s %6s %6s  %6s %6s %6s  %6s" % ("kind", "games", "share", "cand W", "D", "cand L", "plies"))
    for k in KINDS:
        sel = [g for g in games if g["kind"] == k]
        if not sel:
            continue
        r = Counter(g["cand"] for g in sel)
        print("  %-22s %6d %5.1f%%  %6d %6d %6d  %6.1f" % (
            k, len(sel), 100.0 * len(sel) / n, r[1.0], r[0.5], r[0.0],
            sum(g["plies"] for g in sel) / len(sel)))
    adj = [g for g in games if g["kind"] == "adj. resignation"]
    if adj:
        w = sum(1 for g in adj if g["cand"] == 1.0)
        print("  resignations the candidate's way: %d of %d, %.1f %%; the candidate's score over every game "
              "%.4f, over games adjudicated %.4f, over games played out %.4f" % (
                  w, len(adj), 100.0 * w / len(adj),
                  sum(g["cand"] for g in games) / n,
                  sum(g["cand"] for g in games if g["kind"].startswith("adj.")) /
                  max(1, sum(1 for g in games if g["kind"].startswith("adj."))),
                  sum(g["cand"] for g in games if g["kind"].startswith("normal")) /
                  max(1, sum(1 for g in games if g["kind"].startswith("normal")))))
        # Whose report the resignation waited for, split by who won it.
        for won, name in ((1.0, "won by the candidate"), (0.0, "won by the reference")):
            sel = [g["held"] for g in adj if g["cand"] == won]
            if not sel:
                continue
            c = Counter(h[0] for h in sel)
            print("  resignations %s (%d): the last to reach 400 the candidate %d, the reference %d; "
                  "mean wait %.1f plies; the candidate's wait %.1f, the reference's %.1f" % (
                      name, len(sel), c["cand"], c["ref"],
                      sum(h[1] for h in sel) / len(sel),
                      sum(h[1] for h in sel if h[0] == "cand") / max(1, c["cand"]),
                      sum(h[1] for h in sel if h[0] == "ref") / max(1, c["ref"])))


def main(args):
    for arg in args:
        label, path = arg.split("=", 1)
        games = list(read(path))
        table(label, games)
        f1 = [g for g in games if g["f1"]]
        table(label + ", the final position in an F1 cell (either side strong)", f1)
        f2 = [g for g in games if g["f2"]]
        table(label + ", the final position in an F2 cell and none of F1's", f2)
        print()


if __name__ == "__main__":
    main(sys.argv[1:])
