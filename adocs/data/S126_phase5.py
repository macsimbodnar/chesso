#!/usr/bin/env python3
"""S126's phase 5: the labels. How the corpus's game results differ from what the
match harness would have scored from the engine's own scores, and from what the
Syzygy tables say the positions were worth. A reading, never a fit, never a label
written into a corpus: every output goes to a scratch directory and S122's and
S126's files are only read. Needs python-chess (~/.venv/chess/bin/python) and the
Syzygy 3-4-5 tables at ~/syzygy; the tables are a measuring tool here (the CHESS
rule), never a label (DEC-016, DEC-350 (9)).

    S126_phase5.py probe --tb DIR --out CACHE [--workers 2] FILE [FILE ...]
    S126_phase5.py games --view root|qs --data FILE --games GAMES --order s331|s352
                         --cache CACHE --out GAMES_OUT
    S126_phase5.py rows --data FILE --cache CACHE --out CLASSES
    S126_phase5.py read --set NAME=GAMES_OUT [--set ...] [--rows NAME=DATA:CLASSES ...]
    S126_phase5.py compare --root GAMES_OUT --qs GAMES_OUT

THE RECORDS. A datagen row is `fen result score phase game ply distance`
(tools/datagen.cpp's header): `score` is the root search's score at the sampled
ply, White relative, `ply` the sampled (root) ply, `fen` the root (the root view,
or a qs row at distance 0) or the qs leaf. A game's rows are contiguous and rise
in ply. A searched ply has no row when the side to move is in check, when the
search found a mate (every run here has --quiet-limit 30000, so no other score
is dropped), or, in a qs view, when the walk refused the leaf (0.1 %). The games
file is `game result first_ply recurred_ply end_ply`; the game's moves are made
from first_ply to end_ply - 1, and end_ply is the position it stopped on.

PROBE collects every position with five men or fewer and no castling right in
the FILEs (key: the FEN's first four fields), and writes one line a position:
`key wdl dtz`, wdl and dtz python-chess's probe_wdl and, where |wdl| = 2,
probe_dtz, both for the side to move; `-` where no table answers.

THE TABLES' VERDICT AT A ROW'S OWN CLOCK, White relative (adocs/data/S124_tb_probe.py's
law_verdict, imported, not copied): with c the row's halfmove clock and n = |dtz|,
  W / L   |wdl| = 2 and c + n + 1 <= 100: won (lost) for White inside the
          fifty-move rule from this row, whoever plays
  S       |wdl| = 2 and c + n > 100: spoiled, a draw under the rule
  E       |wdl| = 2 and c + n = 100: the DTZ rounding decides; counted apart
  D       wdl 0, 1 or -1: drawn under the rule
  -       more than five men, a castling right, or no table.
`raw2` below is |wdl| = 2 at a zeroed clock, the clock ignored.

RULE H, THE HARNESS'S ADJUDICATION, written before any game was read. fastchess
alpha 1.8.1 20260720-daa3ea2 as fastchess.sh and rating.sh run it, `-draw
movenumber=40 movecount=8 score=10 -resign movecount=3 score=400 twosided=true`,
read from its source at that commit (app/src/matchmaking/match/match.hpp
ResignTracker and DrawTracker; match.cpp playMove() and adjudicate()):
  - after each move, the mover's own last score s updates two counters.
    Resign, two-sided: |s| >= 400 cp (or any mate score) adds one, anything
    else resets; the sign is not read, so with one engine playing both sides
    "both agree" is six consecutive plies at |s| >= 400, three by each side.
    Draw: the counter resets when the move left the halfmove clock at 0, then
    |s| <= 10 cp adds one and anything else resets.
  - before the next move, after the rules' own ends: if the resign counter is
    6 or more and the last mover's own score is below zero, the last mover
    loses; else if the board's fullmove number less one is 40 or more and the
    draw counter is 16 or more, a draw.
  On a datagen game: s at ply p is the row's score turned to the side to move
  at p (White moves at even plies); the counters update after the move from p
  and the checks run at q = p + 1, for q < end_ply, and at q = end_ply only when
  the rules did not end the game there (datagen's own resignation, or the ply
  cap; an end the classifier below leaves ambiguous counts as the rules'). The
  clock after the move from p is the clock of the position at p + 1: a root
  row's own; for a ply without one, c - (q - p - 1) from the next row at q
  holding the root with clock c >= q - p - 1, and unknown otherwise, which
  resets nothing. The fullmove number is the datagen game's own (8 random
  plies from the start position; the harness's book is 3 moves deep, so its
  move 40 is about 3 moves later in the game than here).
  A ply without a row has no score; three policies, the first the reading and
  the other two its bounds: `hold` (it neither adds nor resets: the run is
  read across it), `low` (it resets both counters) and `high` (it adds to both;
  a check at a ply whose score is unknown waits a ply).
  H's result is the first event's (resign: 1 or 0 by the loser; draw: 0.5);
  with no event the recorded result stands. A game is SCORED DIFFERENTLY when
  H's result is not the recorded one.

THE GRID, fixed before any game was read: for T in 200, 300, 400, 600, 1000,
2000 cp, the longest run of consecutive searched plies (`hold` across a ply
with no row) whose White-relative score is >= T, and the longest <= -T. A drawn
game is flagged at (T, N) when either run reaches N plies, N in 6, 12, 20, 40;
a decisive game is counted by direction, the winner's or the loser's.

THE END, from the last row holding the game's own position (the last root row;
in a qs view the last row at distance 0) at ply L, to end_ply E: every line of
E - L legal moves (python-chess) through positions the rules do not end is
played out (a drawn game at most 3 plies, a decisive one 2; beyond,
UNRESOLVED) and its final position X read by the order of the datagen that
played the game -- s331 (S122's corpus and side sample, datagen 730f827a): the
clock at 100, material that cannot mate (the engine's rule, src/bitboard.cpp:
no pawn, rook or queen and at most one minor), the third occurrence, no legal
move; s352 (HEAD's guard games): no legal move, material, clock, third
occurrence. The third occurrence counts X's key (board, side, castling; the en
passant field left out) among the game's earlier root positions and the
line's own; an X in check whose earlier occurrences, also in check, have no
rows is a repetition it cannot verify (REPETITION?). A game scored 1 or 0
ended by MATE or by datagen's RESIGN (2000 cp for 6 plies): RESIGN when a row
stands at E (a searched position) or at E - 1 (a row is written only for a
search that found no mate, so the move from E - 1 did not mate); beyond 2
plies, MATE when a row in E-5..E-1 reads under 2000 cp (the six searches a
resignation at E needs were not all decisive), else MATE|RESIGN. A game scored
0.5 with E - first_ply = 400 ended at the CAP. When the lines leave more than
one end, the classes are joined with `|`.

GAMES writes one line a game, tab separated, named in its header line:
`game result first recurred end rows last_ply last_men last_sig last_clock
last_score end_class h_hold h_low h_high h_hold_ply h_hold_kind grid tb_rows
tb_first_w tb_first_l tb_counts raw2_drawn tail`, where h_* is H's result under
each policy, grid twelve longest runs (White >= T then Black <= -T for each T),
tb_first_w (_l) `ply:sig:clock:n` at the first root row the tables call W (L),
tb_counts `W,L,S,E,D` over the game's root rows, tail the last 12 searched
plies' scores (`.` for no row), tb_sigs every material the game's root rows
stand on while the tables call them W or L, winner first, at its first such row
(`sig@ply:clock:W|L`), and tb_after_h the `W,L,S,E,D` counts over the root rows
at or after H's (hold) event, `-` without one.

ROWS writes one line a row of a qs data file, in its order (blank lines skipped,
as tools/tuner_trace.hpp load() does, so line i is an S126_phase3_rows --rows
file's line i): `game result search men tb sig clock`, `search` the row's
datagen score (the root search's, White relative), `sig` the material with the
side holding more first, `-` for a row with more than five men.

READ prints items 1 to 3 of the phase from the GAMES files and, with --rows,
the row-level table of item 2 against each row's game result.

    S126_phase5.py compare --root GAMES_OUT --qs GAMES_OUT

COMPARE holds the qs method (the side sample and the guard games have only a qs
view) to the root method on the same games: the fixed set's 12000 pool games
read once through their root rows and once through their qs rows.
"""
import argparse
import collections
import multiprocessing
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import chess  # noqa: E402
import chess.syzygy  # noqa: E402

from S124_tb_probe import law_verdict  # noqa: E402

DELETE = str.maketrans("", "", "/12345678")
GRID_T = (200, 300, 400, 600, 1000, 2000)
GRID_N = (6, 12, 20, 40)
POLICIES = ("hold", "low", "high")
VALUE = {"Q": 9, "R": 5, "B": 3, "N": 3, "P": 1}
ORDER = "QRBNP"
MAX_LINE = 4


def men_of(board_field):
    return len(board_field.translate(DELETE))


def side_string(board_field, upper):
    letters = [ch.upper() for ch in board_field if ch.isalpha() and ch.isupper() == upper and ch.upper() != "K"]
    return "K" + "".join(sorted(letters, key=ORDER.index))


def signature(board_field, winner=None):
    """Material as `KRvK`. winner 'w' or 'b' puts that side first; otherwise the side
    with more material (Q9 R5 B3 N3 P1) first, ties by the string."""
    w = side_string(board_field, True)
    b = side_string(board_field, False)
    if winner == "w":
        return w + "v" + b
    if winner == "b":
        return b + "v" + w
    vw = sum(VALUE[c] for c in w[1:])
    vb = sum(VALUE[c] for c in b[1:])
    if (vw, w) >= (vb, b):
        return w + "v" + b
    return b + "v" + w


def probe_key(fen):
    """The cache key of a row's position when it is a table position, else None."""
    fields = fen.split(" ")
    if fields[2] != "-" or men_of(fields[0]) > 5:
        return None
    return " ".join(fields[:4])


def tb_class(probe, white_to_move, clock):
    """W, L, S, E, D or '-' at the row's own clock, White relative."""
    if probe is None:
        return "-"
    wdl, n = probe
    if wdl is None:
        return "-"
    white = wdl if white_to_move else -wdl
    verdict = law_verdict(white, n if n is not None else 0, clock)
    if verdict == 2:
        return "W"
    if verdict == -2:
        return "L"
    if verdict == "SPOILED":
        return "S"
    if verdict == "EDGE":
        return "E"
    return "D"


# ---------------------------------------------------------------- probe

_TB = None


def _init(tb_dir):
    global _TB
    _TB = chess.syzygy.open_tablebase(tb_dir)


def _probe_chunk(keys):
    out = []
    for key in keys:
        try:
            board = chess.Board(key + " 0 1")
            wdl = _TB.probe_wdl(board)
            dtz = _TB.probe_dtz(board) if abs(wdl) == 2 else None
            out.append((key, wdl, dtz))
        except (KeyError, ValueError, chess.syzygy.MissingTableError):
            out.append((key, None, None))
    return out


def probe(args):
    keys = set()
    for path in args.files:
        n = 0
        with open(path, encoding="ascii") as f:
            for line in f:
                fen = line.split("\t", 1)[0]
                if not fen.strip():
                    continue
                n += 1
                key = probe_key(fen)
                if key is not None:
                    keys.add(key)
        print(f"probe: {path}: {n} rows, {len(keys)} distinct table positions so far", flush=True)
    keys = sorted(keys)
    chunks = [keys[i:i + 2000] for i in range(0, len(keys), 2000)]
    done = 0
    with open(args.out + ".part", "w", encoding="ascii") as out, \
            multiprocessing.Pool(args.workers, initializer=_init, initargs=(args.tb,)) as pool:
        for part in pool.imap(_probe_chunk, chunks):
            for key, wdl, dtz in part:
                out.write(f"{key}\t{'-' if wdl is None else wdl}\t{'-' if dtz is None else dtz}\n")
            done += len(part)
            if done % 100000 < 2000:
                print(f"probe: {done} of {len(keys)}", flush=True)
    os.replace(args.out + ".part", args.out)
    print(f"probe: {len(keys)} positions written to {args.out}")
    return 0


def load_cache(path):
    cache = {}
    with open(path, encoding="ascii") as f:
        for line in f:
            key, wdl, dtz = line.rstrip("\n").split("\t")
            cache[key] = (None if wdl == "-" else int(wdl), None if dtz == "-" else abs(int(dtz)))
    return cache


# ---------------------------------------------------------------- the end of a game

def insufficient(board):
    """src/bitboard.cpp is_insufficient_material(): no pawn, rook or queen, at most one minor."""
    if board.pawns or board.rooks or board.queens:
        return False
    return chess.popcount(board.knights | board.bishops) <= 1


def pos_key(board):
    """Board, side to move and castling: the en passant field is left out, because
    datagen's FEN and python-chess's may write it differently."""
    return board.board_fen() + (" w " if board.turn else " b ") + board.castling_xfen()


def fen_key(fen):
    f = fen.split(" ")
    return f[0] + " " + f[1] + " " + f[2]


def terminal(board, order, history, final=False):
    """The datagen rules' class of `board`, or None when the game goes on.
    history: Counter of earlier position keys (the board's own excluded). At the
    final position of a line, an X in check that no row can show repeated (its
    earlier occurrences, in check too, have no rows) is REPETITION?."""
    def no_move():
        if any(True for _ in board.legal_moves):
            return None
        return "MATE" if board.is_check() else "STALEMATE"

    def third():
        k = pos_key(board)
        if history.get(k, 0) >= 2:
            return "REPETITION"
        # a third occurrence needs at least 8 reversible plies behind it
        if final and board.is_check() and board.halfmove_clock >= 8:
            return "REPETITION?"
        return None

    if order == "s331":
        if board.halfmove_clock >= 100:
            return "FIFTY"
        if insufficient(board):
            return "MATERIAL"
        r = third()
        if r == "REPETITION":
            return r
        nm = no_move()
        if nm:
            return nm
        return r
    nm = no_move()
    if nm:
        return nm
    if insufficient(board):
        return "MATERIAL"
    if board.halfmove_clock >= 100:
        return "FIFTY"
    return third()


def end_classes(fen, depth, order, history):
    """The set of end classes reachable in exactly `depth` plies from `fen` through
    positions the rules do not end; 'GOES_ON' for a line ending on a live position."""
    board = chess.Board(fen)
    found = set()

    def walk(d, hist):
        if d == 0:
            t = terminal(board, order, hist, final=True)
            found.add(t if t else "GOES_ON")
            return
        for move in list(board.legal_moves):
            k = pos_key(board)
            hist[k] = hist.get(k, 0) + 1
            board.push(move)
            if d > 1 and terminal(board, order, hist):
                board.pop()
                hist[k] -= 1
                continue
            walk(d - 1, hist)
            board.pop()
            hist[k] -= 1

    walk(depth, dict(history))
    return found


def classify_end(result, first, end, last_root, row_at_end, order, history, scores):
    if result == 0.5 and end - first >= 400:
        return "CAP"
    if result != 0.5 and row_at_end:
        return "RESIGN"
    if last_root is None:
        return "UNRESOLVED"
    lply, lfen = last_root
    gap = end - lply
    if result != 0.5 and end - max(scores) == 1:
        return "RESIGN"
    if result != 0.5 and gap > 2:
        # datagen resigns at E only when the six searches E-5..E were all decisive
        # (a mate found, or 2000 cp or more for one side); a row is a search that
        # found no mate, so a row inside E-5..E-1 below 2000 rules RESIGN out.
        for p in range(end - 5, end):
            s = scores.get(p)
            if s is not None and abs(s) < 2000:
                return "MATE"
        return "MATE|RESIGN"
    if gap <= 0 or gap > (2 if result != 0.5 else MAX_LINE - 1):
        return "UNRESOLVED"
    found = end_classes(lfen, gap, order, history)
    if result != 0.5:
        keep = {("RESIGN" if f == "GOES_ON" else f) for f in found if f in ("GOES_ON", "MATE")}
    else:
        keep = {f for f in found if f not in ("GOES_ON", "MATE")}
        if len(keep) > 1:
            keep.discard("REPETITION?")
    if not keep:
        return "UNRESOLVED"
    return "|".join(sorted(keep))


# ---------------------------------------------------------------- rule H and the grid

def rule_h(scores, zero_after, first, end, check_at_end, policy):
    """(result or None, ply of the check, kind) under the policy."""
    rc = dc = 0
    for p in range(first, end):
        s = scores.get(p)
        if s is None:
            if policy == "low":
                rc = 0
            elif policy == "high":
                rc += 1
        else:
            rc = rc + 1 if abs(s) >= 400 else 0
        if zero_after.get(p) is True:
            dc = 0
        if s is None:
            if policy == "low":
                dc = 0
            elif policy == "high":
                dc += 1
        else:
            dc = dc + 1 if abs(s) <= 10 else 0
        q = p + 1
        if q < end or (q == end and check_at_end):
            white_moved = (p % 2 == 0)
            if rc >= 6 and s is not None:
                mover = s if white_moved else -s
                if mover < 0:
                    return (0.0 if white_moved else 1.0), q, "resign"
            if q // 2 >= 40 and dc >= 16:
                return 0.5, q, "draw"
    return None, -1, "none"


def grid_runs(scores, first, end):
    best = [0] * (2 * len(GRID_T))
    run = [0] * (2 * len(GRID_T))
    for p in range(first, end + 1):
        s = scores.get(p)
        if s is None:
            continue
        for i, t in enumerate(GRID_T):
            j = 2 * i
            run[j] = run[j] + 1 if s >= t else 0
            run[j + 1] = run[j + 1] + 1 if s <= -t else 0
            if run[j] > best[j]:
                best[j] = run[j]
            if run[j + 1] > best[j + 1]:
                best[j + 1] = run[j + 1]
    return best


# ---------------------------------------------------------------- games

HEADER = ("game result first recurred end rows last_ply last_men last_sig last_clock last_score end_class "
          "h_hold h_low h_high h_hold_ply h_hold_kind grid tb_rows tb_first_w tb_first_l tb_counts raw2_drawn tail "
          "tb_sigs tb_after_h")


def game_blocks(path):
    rows = []
    gid = None
    with open(path, encoding="ascii") as f:
        for line in f:
            fields = line.rstrip("\n").split("\t")
            if len(fields) < 7:
                continue
            g = int(fields[4])
            if g != gid and rows:
                yield gid, rows
                rows = []
            gid = g
            rows.append((int(fields[5]), int(fields[2]), fields[0], int(fields[6])))
    if rows:
        yield gid, rows


def analyse(gid, rows, info, view, order, cache):
    result, first, recurred, end = info
    scores = {}
    roots = []  # (ply, fen) of rows holding the game's own position
    for ply, score, fen, dist in rows:
        scores[ply] = score
        if view == "root" or dist == 0:
            roots.append((ply, fen))
    clocks = {}
    for ply, fen in roots:
        clocks[ply] = int(fen.split(" ")[4])
    # zero_after[p]: the move from p left the clock at 0 (True), did not (False), unknown (absent)
    zero_after = {}
    known = sorted(clocks)
    nxt = 0
    for p in range(first, end):
        q = p + 1
        while nxt < len(known) and known[nxt] < q:
            nxt += 1
        if nxt < len(known):
            r = known[nxt]
            c = clocks[r]
            if c >= r - q:
                zero_after[p] = (c - (r - q) == 0)
    # the end
    history = collections.Counter()
    for ply, fen in roots:
        history[fen_key(fen)] += 1
    last_root = roots[-1] if roots else None
    if last_root is not None:
        k = fen_key(last_root[1])
        history[k] -= 1
        if history[k] <= 0:
            del history[k]
    row_at_end = end in scores
    end_class = classify_end(result, first, end, last_root, row_at_end, order, history, scores)
    check_at_end = end_class in ("RESIGN", "CAP")
    hs = [rule_h(scores, zero_after, first, end, check_at_end, pol) for pol in POLICIES]
    grid = grid_runs(scores, first, end)
    # the tables on the game's own positions
    counts = collections.Counter()
    after_h = collections.Counter()
    h_ply = hs[0][1] if hs[0][0] is not None else None
    first_w = first_l = "-"
    sigs = {}
    raw2_drawn = 0
    tb_rows = 0
    for ply, fen in roots:
        key = probe_key(fen)
        if key is None:
            continue
        probe_ = cache.get(key)
        f = fen.split(" ")
        cls = tb_class(probe_, f[1] == "w", int(f[4]))
        if cls == "-":
            continue
        tb_rows += 1
        counts[cls] += 1
        if h_ply is not None and ply >= h_ply:
            after_h[cls] += 1
        if cls in ("W", "L"):
            sg = signature(f[0], "w" if cls == "W" else "b")
            if sg not in sigs:
                sigs[sg] = f"{sg}@{ply}:{f[4]}:{cls}"
        if probe_[0] is not None and abs(probe_[0]) == 2 and result == 0.5:
            raw2_drawn += 1
        if cls == "W" and first_w == "-":
            first_w = f"{ply}:{signature(f[0], 'w')}:{f[4]}:{probe_[1]}"
        if cls == "L" and first_l == "-":
            first_l = f"{ply}:{signature(f[0], 'b')}:{f[4]}:{probe_[1]}"
    if last_root is not None:
        lf = last_root[1].split(" ")
        last = (last_root[0], men_of(lf[0]), signature(lf[0]), lf[4], scores.get(last_root[0], "-"))
    else:
        last = (-1, -1, "-", "-", "-")
    tail = []
    for p in range(max(first, end - 12), end):
        tail.append(str(scores[p]) if p in scores else ".")
    hval = ["-" if h[0] is None else f"{h[0]:.1f}" for h in hs]
    return "\t".join(str(x) for x in (
        gid, f"{result:.1f}", first, recurred, end, len(rows), *last, end_class,
        *hval, hs[0][1], hs[0][2], ",".join(map(str, grid)), tb_rows, first_w, first_l,
        ",".join(str(counts[c]) for c in "WLSED"), raw2_drawn, ",".join(tail),
        ",".join(sigs.values()) if sigs else "-",
        ",".join(str(after_h[c]) for c in "WLSED") if h_ply is not None else "-"))


def read_games_file(path):
    info = {}
    with open(path, encoding="ascii") as f:
        for line in f:
            g, result, first, recurred, end = line.split()
            info[int(g)] = (float(result), int(first), int(recurred), int(end))
    return info


def games(args):
    info = read_games_file(args.games)
    cache = load_cache(args.cache)
    seen = set()
    n = 0
    with open(args.out + ".part", "w", encoding="ascii") as out:
        out.write("# " + HEADER + "\n")
        for gid, rows in game_blocks(args.data):
            if gid in seen:
                raise SystemExit(f"games: game {gid} is not contiguous in {args.data}")
            seen.add(gid)
            out.write(analyse(gid, rows, info[gid], args.view, args.order, cache) + "\n")
            n += 1
            if n % 10000 == 0:
                print(f"games: {n}", flush=True)
        for gid in sorted(set(info) - seen):
            out.write(analyse(gid, [], info[gid], args.view, args.order, cache) + "\n")
            n += 1
    os.replace(args.out + ".part", args.out)
    print(f"games: {n} games written to {args.out} ({len(info)} in {args.games}, {len(seen)} with a row)")
    return 0


# ---------------------------------------------------------------- rows

def rows_cmd(args):
    cache = load_cache(args.cache)
    n = 0
    with open(args.data, encoding="ascii") as f, open(args.out + ".part", "w", encoding="ascii") as out:
        for line in f:
            if not line.strip():
                continue
            fields = line.rstrip("\n").split("\t")
            fen = fields[0]
            parts = fen.split(" ")
            men = men_of(parts[0])
            key = probe_key(fen)
            head = f"{fields[4]}\t{fields[1]}\t{fields[2]}\t{men}"
            if key is None:
                out.write(f"{head}\t-\t-\t{parts[4]}\n")
            else:
                cls = tb_class(cache.get(key), parts[1] == "w", int(parts[4]))
                out.write(f"{head}\t{cls}\t{signature(parts[0])}\t{parts[4]}\n")
            n += 1
    os.replace(args.out + ".part", args.out)
    print(f"rows: {n} rows of {args.data} written to {args.out}")
    return 0


# ---------------------------------------------------------------- read

def load_games_out(path):
    out = []
    with open(path, encoding="ascii") as f:
        header = f.readline()[2:].split()
        for line in f:
            v = line.rstrip("\n").split("\t")
            d = dict(zip(header, v))
            d["result"] = float(d["result"])
            for k in ("game", "first", "end", "rows", "tb_rows", "raw2_drawn", "h_hold_ply"):
                d[k] = int(d[k])
            d["grid"] = [int(x) for x in d["grid"].split(",")]
            d["tb_counts"] = dict(zip("WLSED", (int(x) for x in d["tb_counts"].split(","))))
            out.append(d)
    return out


def h_of(d, pol):
    v = d["h_" + pol]
    return d["result"] if v == "-" else float(v)


def pct(a, b):
    return f"{100.0 * a / b:6.2f} %" if b else "     - "


def read_set(name, gs):
    n = len(gs)
    by_res = collections.Counter(d["result"] for d in gs)
    print(f"\n== {name}: {n} games; White won {by_res[1.0]}, drawn {by_res[0.5]}, Black won {by_res[0.0]}")
    # item 1: how the games ended
    print("-- the end, by class and result (THE END in the header)")
    ends = collections.Counter((d["end_class"], d["result"]) for d in gs)
    for cls in sorted({c for c, _ in ends}, key=lambda c: -sum(v for (k, _), v in ends.items() if k == c)):
        print(f"   {cls:28s} 1-0 {ends[(cls, 1.0)]:7d}  draw {ends[(cls, 0.5)]:7d}  0-1 {ends[(cls, 0.0)]:7d}")
    lengths = sorted(d["end"] - d["first"] for d in gs)
    print(f"   length in plies: median {lengths[n // 2]}, p10 {lengths[n // 10]}, p90 {lengths[9 * n // 10]}")
    # material at the last row
    men = collections.Counter()
    for d in gs:
        m = int(d["last_men"])
        men[(min(m, 7) if m >= 0 else -1, d["result"] == 0.5)] += 1
    print("   men at the last root row (7 = 7 or more):",
          ", ".join(f"{m}: {men[(m, False)]} decisive / {men[(m, True)]} drawn" for m in range(2, 8)))
    # rule H
    print("-- rule H (the harness's adjudication on the game's own scores), recorded -> H, per policy")
    for pol in POLICIES:
        trans = collections.Counter((d["result"], h_of(d, pol)) for d in gs)
        diff = sum(v for (a, b), v in trans.items() if a != b)
        rows_diff = sum(d["rows"] for d in gs if h_of(d, pol) != d["result"])
        print(f"   {pol:5s}: scored differently {diff} games ({pct(diff, n)}), {rows_diff} rows of the view; "
              f"draw->1-0 {trans[(0.5, 1.0)]}, draw->0-1 {trans[(0.5, 0.0)]}, 1-0->draw {trans[(1.0, 0.5)]}, "
              f"0-1->draw {trans[(0.0, 0.5)]}, 1-0->0-1 {trans[(1.0, 0.0)]}, 0-1->1-0 {trans[(0.0, 1.0)]}")
    drawn = [d for d in gs if d["result"] == 0.5]
    flagged = [d for d in drawn if h_of(d, "hold") != 0.5]
    print(f"   drawn games H (hold) scores decisive: {len(flagged)} of {len(drawn)} ({pct(len(flagged), len(drawn))}); "
          f"by end class: " + ", ".join(f"{k} {v}" for k, v in collections.Counter(d['end_class'] for d in flagged).most_common()))
    plies = sorted(d["end"] - d["h_hold_ply"] for d in flagged)
    if plies:
        print(f"   plies from H's resignation to the recorded draw: median {plies[len(plies) // 2]}, "
              f"p10 {plies[len(plies) // 10]}, p90 {plies[9 * len(plies) // 10]}")
    sig = collections.Counter(d["last_sig"] for d in flagged)
    print("   their material at the last root row: " + ", ".join(f"{k} {v}" for k, v in sig.most_common(15)))
    dec = [d for d in gs if d["result"] != 0.5]
    drawn_h = [d for d in dec if h_of(d, "hold") == 0.5]
    print(f"   decisive games H (hold) scores a draw: {len(drawn_h)} of {len(dec)} ({pct(len(drawn_h), len(dec))}); "
          f"reversed: {sum(1 for d in dec if h_of(d, 'hold') == 1.0 - d['result'])}")
    # the grid
    print("-- the grid: drawn games with a run of N plies at >= T for one side (hold); decisive games by direction")
    print("   T \\ N     " + "".join(f"{'drawn':>9s}{'win dir':>9s}{'loss dir':>9s} |" for _ in GRID_N) + "  N = " + ", ".join(map(str, GRID_N)))
    for i, t in enumerate(GRID_T):
        cells = []
        for nn in GRID_N:
            fd = sum(1 for d in drawn if max(d["grid"][2 * i], d["grid"][2 * i + 1]) >= nn)
            win = sum(1 for d in dec if d["grid"][2 * i + (0 if d["result"] == 1.0 else 1)] >= nn)
            loss = sum(1 for d in dec if d["grid"][2 * i + (1 if d["result"] == 1.0 else 0)] >= nn)
            cells.append(f"{fd:9d}{win:9d}{loss:9d} |")
        print(f"   {t:5d}     " + "".join(cells))
    # item 2 at the game level and the cross-table
    reached = [d for d in drawn if d["tb_first_w"] != "-" or d["tb_first_l"] != "-"]
    print("-- the tables on the game's own positions (root rows, or qs rows at distance 0)")
    print(f"   games with a table row {sum(1 for d in gs if d['tb_rows'])}; drawn games reaching a position the tables "
          f"call won inside the fifty-move rule at its clock (W or L): {len(reached)} of {len(drawn)}")
    a = sum(1 for d in reached if h_of(d, "hold") != 0.5)
    b = len(reached) - a
    reached_ids = {d["game"] for d in reached}
    c = sum(1 for d in flagged if d["game"] not in reached_ids)
    print("   cross-table, drawn games:            H scores decisive   H leaves drawn")
    print(f"     reached a table win (W or L)       {a:12d}   {b:14d}")
    print(f"     reached none                       {c:12d}   {len(drawn) - len(reached) - c:14d}")
    agree = sum(1 for d in reached if h_of(d, "hold") != 0.5 and
                ((h_of(d, "hold") == 1.0 and d["tb_first_w"] != "-") or (h_of(d, "hold") == 0.0 and d["tb_first_l"] != "-")))
    print(f"   of the {a} in both, H's winner is a side the tables call winning at some row: {agree}")
    for pol in ("low", "high"):
        fl = sum(1 for d in reached if h_of(d, pol) != 0.5)
        print(f"   ({pol}: H catches {fl} of the {len(reached)})")
    # the tables' word on the drawn games H scores decisive, from H's event on
    print("   the drawn games H scores decisive, by the tables' word on their root rows at or after H's event:")
    kinds = collections.Counter()
    kind_sig = collections.defaultdict(collections.Counter)
    for d in flagged:
        after = d.get("tb_after_h", "-")
        cnt = dict(zip("WLSED", (int(x) for x in after.split(",")))) if after != "-" else {}
        hw = "W" if h_of(d, "hold") == 1.0 else "L"
        hl = "L" if hw == "W" else "W"
        if cnt.get(hw, 0):
            k = "a table win for H's winner (inside the fifty-move rule at its clock)"
        elif cnt.get(hl, 0):
            k = "a table win for H's loser only"
        elif sum(cnt.values()):
            k = "table rows, every one drawn (D, S or E): the tables contradict H"
        else:
            k = "no table row (more than five men to the end)"
        kinds[k] += 1
        kind_sig[k][d["last_sig"]] += 1
    for k, v in kinds.most_common():
        print(f"     {k:72s} {v:6d}  last material: " + ", ".join(f"{a} {b}" for a, b in kind_sig[k].most_common(8)))
    # item 3: conversion
    print("-- item 3: games whose root rows reach a table win inside the fifty-move rule, by the first such row's "
          "material (winner first), and their results")
    conv = collections.defaultdict(collections.Counter)
    for d in gs:
        for col, side in (("tb_first_w", 1.0), ("tb_first_l", 0.0)):
            if d[col] == "-":
                continue
            ply, sig_, clock, _n = d[col].split(":")
            if d["tb_first_w"] != "-" and d["tb_first_l"] != "-":
                other = d["tb_first_l"] if col == "tb_first_w" else d["tb_first_w"]
                if int(other.split(":")[0]) < int(ply):
                    continue  # the other side's win came first; counted there
            out = "won" if d["result"] == side else ("drawn" if d["result"] == 0.5 else "lost")
            conv[sig_][out] += 1
            conv[sig_]["n"] += 1
            if out == "won":
                conv[sig_]["won_" + d["end_class"]] += 1
            if out == "drawn":
                conv[sig_]["drawn_" + d["end_class"]] += 1
    tot = collections.Counter()
    for s, c in sorted(conv.items(), key=lambda kv: -kv[1]["n"]):
        for k, v in c.items():
            tot[k] += v
    print(f"   all: {tot['n']} games, won {tot['won']}, drawn {tot['drawn']}, lost {tot['lost']} "
          f"(not converted {pct(tot['drawn'] + tot['lost'], tot['n'])})")
    elementary = ("KQvK", "KRvK", "KBBvK", "KBNvK", "KQQvK", "KQRvK", "KRRvK", "KQBvK", "KQNvK", "KRBvK", "KRNvK",
                  "KQvKR", "KRPvKR")
    for s, c in sorted(conv.items(), key=lambda kv: -kv[1]["n"])[:25] + [
            (e, conv[e]) for e in elementary if e in conv and e not in
            [k for k, _ in sorted(conv.items(), key=lambda kv: -kv[1]["n"])[:25]]]:
        ends_w = ", ".join(f"{k[4:]} {v}" for k, v in sorted(c.items()) if k.startswith("won_"))
        ends_d = ", ".join(f"{k[6:]} {v}" for k, v in sorted(c.items()) if k.startswith("drawn_"))
        print(f"   {s:10s} {c['n']:6d} games: won {c['won']:6d}, drawn {c['drawn']:5d}, lost {c['lost']:4d}, "
              f"not converted {pct(c['drawn'] + c['lost'], c['n'])}; won by [{ends_w}]; drawn by [{ends_d}]")
    print("-- item 3, by every material a game's root rows stand on while the tables call them won inside the "
          "fifty-move rule at the row's clock (winner first; a game counts once a material), and the game's result")
    entered = collections.defaultdict(collections.Counter)
    for d in gs:
        if d.get("tb_sigs", "-") == "-":
            continue
        for item in d["tb_sigs"].split(","):
            sg, rest = item.split("@")
            ply, clock, cls = rest.split(":")
            side = 1.0 if cls == "W" else 0.0
            out = "won" if d["result"] == side else ("drawn" if d["result"] == 0.5 else "lost")
            c = entered[sg]
            c["n"] += 1
            c[out] += 1
            c["clock_sum"] += int(clock)
            if out != "won":
                c["end_" + d["end_class"]] += 1
                c["plies_left_sum"] += d["end"] - int(ply)
    shown = [k for k, _ in sorted(entered.items(), key=lambda kv: -kv[1]["n"])[:20]]
    shown += [e for e in elementary if e in entered and e not in shown]
    for sg in shown:
        c = entered[sg]
        bad = c["drawn"] + c["lost"]
        ends = ", ".join(f"{k[4:]} {v}" for k, v in sorted(c.items()) if k.startswith("end_"))
        left = f", plies from entry to the end when not won: mean {c['plies_left_sum'] / bad:.0f}" if bad else ""
        print(f"   {sg:10s} {c['n']:6d} games: won {c['won']:6d}, drawn {c['drawn']:5d}, lost {c['lost']:4d}, "
              f"not converted {pct(bad, c['n'])}; mean clock at entry {c['clock_sum'] / c['n']:.1f}{left}; "
              f"not won by [{ends}]")
    return 0


def read_rows(name, data, classes, results_of):
    """Item 2 at the row level: each table row's verdict against its game's result."""
    tab = collections.Counter()
    sig_tab = collections.defaultdict(collections.Counter)
    n = 0
    with open(data, encoding="ascii") as fd, open(classes, encoding="ascii") as fc:
        for line in fd:
            if not line.strip():
                continue
            fields = line.split("\t")
            cl = fc.readline().rstrip("\n").split("\t")
            n += 1
            result = float(fields[1])
            if cl[0] != fields[4] or float(cl[1]) != result:
                raise SystemExit(f"read: {classes} line {n} is not {data}'s row")
            tb = cl[4]
            if tb == "-":
                continue
            if tb in ("W", "L"):
                match = (tb == "W" and result == 1.0) or (tb == "L" and result == 0.0)
                kind = "decisive, game drawn" if result == 0.5 else ("decisive, result matches" if match else "decisive, result opposite")
            elif tb in ("S", "E"):
                kind = ("spoiled/edge, game drawn" if result == 0.5 else "spoiled/edge, game decisive")
            else:
                kind = "drawn, game drawn" if result == 0.5 else "drawn, game decisive"
            tab[kind] += 1
            sig_tab[cl[5]][kind] += 1
    total = sum(tab.values())
    print(f"\n== rows of {name}: {n} rows, {total} table rows ({pct(total, n)})")
    for k in ("decisive, game drawn", "decisive, result matches", "decisive, result opposite",
              "spoiled/edge, game drawn", "spoiled/edge, game decisive", "drawn, game drawn", "drawn, game decisive"):
        print(f"   {k:28s} {tab[k]:8d} ({pct(tab[k], n)} of the rows)")
    print("   by material (most rows first): rows, decisive & drawn game, decisive & matching, table draw & drawn game")
    for s, c in sorted(sig_tab.items(), key=lambda kv: -sum(kv[1].values()))[:25]:
        print(f"   {s:10s} {sum(c.values()):8d} {c['decisive, game drawn']:8d} {c['decisive, result matches']:8d} "
              f"{c['drawn, game drawn']:8d}")
    return 0


def read(args):
    for item in args.set:
        name, path = item.split("=", 1)
        read_set(name, load_games_out(path))
    for item in args.rows or []:
        name, rest = item.split("=", 1)
        data, classes = rest.split(":")
        read_rows(name, data, classes, None)
    return 0


def compare(args):
    """The qs method held to the root method on the same games: H's result, H's ply,
    the end class and whether a table win is reached, game for game."""
    def load(path):
        out = {}
        with open(path, encoding="ascii") as f:
            header = f.readline()[2:].split()
            for line in f:
                d = dict(zip(header, line.rstrip("\n").split("\t")))
                out[int(d["game"])] = d
        return out
    root = load(args.root)
    qs = load(args.qs)
    c = collections.Counter()
    for g, q in qs.items():
        r = root[g]
        for pol in POLICIES:
            hr = r["result"] if r["h_" + pol] == "-" else r["h_" + pol]
            hq = q["result"] if q["h_" + pol] == "-" else q["h_" + pol]
            c[("H's result, " + pol, hr == hq)] += 1
            c[("H's event, " + pol, r["h_" + pol] == q["h_" + pol])] += 1
        c[("H's ply, hold", r["h_hold_ply"] == q["h_hold_ply"])] += 1
        c[("end class", r["end_class"] == q["end_class"])] += 1
        reach_r = r["tb_first_w"] != "-" or r["tb_first_l"] != "-"
        reach_q = q["tb_first_w"] != "-" or q["tb_first_l"] != "-"
        c[("a table win reached", reach_r == reach_q)] += 1
    print(f"compare: {len(qs)} games of {args.qs} against {args.root}")
    for key in sorted({k for k, _ in c}):
        print(f"   {key:28s} same {c[(key, True)]:7d}, different {c[(key, False)]:5d}")
    return 0


def main(argv):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("probe")
    a.add_argument("--tb", default=os.path.expanduser("~/syzygy"))
    a.add_argument("--out", required=True)
    a.add_argument("--workers", type=int, default=2)
    a.add_argument("files", nargs="+")
    a = sub.add_parser("games")
    a.add_argument("--view", choices=("root", "qs"), required=True)
    a.add_argument("--data", required=True)
    a.add_argument("--games", required=True)
    a.add_argument("--order", choices=("s331", "s352"), required=True)
    a.add_argument("--cache", required=True)
    a.add_argument("--out", required=True)
    a = sub.add_parser("rows")
    a.add_argument("--data", required=True)
    a.add_argument("--cache", required=True)
    a.add_argument("--out", required=True)
    a = sub.add_parser("compare")
    a.add_argument("--root", required=True)
    a.add_argument("--qs", required=True)
    a = sub.add_parser("read")
    a.add_argument("--set", action="append", default=[])
    a.add_argument("--rows", action="append")
    args = p.parse_args(argv)
    return {"probe": probe, "games": games, "rows": rows_cmd, "read": read, "compare": compare}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
