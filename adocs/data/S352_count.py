#!/usr/bin/env python3
"""S352: how many games of a recorded corpus can have ended on a mate whose
move took the halfmove clock to 100 -- the games terminal_result() scored 0.5
while it read the fifty-move clock before mate (2026-12-01_adversarial-F06) --
and how many rows they hold. Needs python-chess; on the workstation:

    ~/.venv/chess/bin/python adocs/data/S352_count.py --root POOL.root \\
        [--games GAMES.tsv] [--rows FILE ...] [--max-plies 400] [--depth 3] \\
        [--ids FILE]

--root is a pool's root leaf, `fen result score phase game ply distance`, the
FEN being the position the game stood on. --games is datagen's --games-out
file, `game result first_ply recurred_ply end_ply` (S331). Each --rows file is
any file of datagen's seven columns -- a corpus sampled from the pool, a
held-out view -- whose rows are counted by game.

NO CORPUS KEEPS ITS FINAL POSITIONS. datagen writes no row for a position the
rules end the game on, nor for one whose search found a mate, nor, under the
default --quiet-limit, past 1000; and no move list. So the final positions
cannot be replayed through the two orders as they stand. What is replayed is
every final position the records leave possible, from the last root row of
each game and its end ply:

  - a game scored 1 or 0 was not scored 0.5 by the clock: not counted.
  - a game whose end_ply is first_ply + --max-plies ran out of plies: the
    position it stopped on was never asked of terminal_result(), so neither
    order labelled it. Counted apart: a mate there is scored 0.5 under both.
  - the clock at the end, read from the last root row's clock h at ply p, is
    h + (end_ply - p) if no capture or pawn move came after p. A game the
    clock ended stopped on its first position with the clock at 100, so it
    holds exactly when that sum is 100. When the sum is not 100 the end was
    not on the clock, unless more than 100 plies passed after p with no row,
    which is left unresolved rather than argued away.
  - for a game whose sum is 100: every line of end_ply - p legal moves from
    the last row's FEN, none a capture or a pawn move, through positions the
    rules do not end, is played out with python-chess, and its final
    position read through both orders: S331's (clock, material, repetition,
    no legal move) and S352's (no legal move, material, clock, repetition).
    A game is POSSIBLE when some final position reads differently, which is
    a checkmate with the clock at 100; EXCLUDED when none does. Past --depth
    plies the line is not enumerated and the game is UNRESOLVED.

The repetition is not read: the records do not hold the history, and a
position no line reaches twice cannot be a third occurrence. Material that
cannot mate is the engine's rule, is_insufficient_material() in
src/bitboard.cpp -- no pawn, rook or queen and at most one minor -- which
calls no checkmate a draw (S162's enumeration). So the bound is an upper one:
POSSIBLE and UNRESOLVED games are every game the records cannot clear.
Without --games no end ply is known and no game can be cleared; the bound is
then every game scored 0.5. --ids writes the bound's games, each with the
reason it is not cleared -- for a possible game, `possible` and the result
S352's order gives its mate -- for adocs/data/S352_compare.py to hold the
games a fixed-seed run's fix changed against.

A gap of 1 is printed apart: there the last row is the position the mating
move would have been played from, and a row is only written for a completed
search that found no mate (tools/datagen.cpp).
"""
import argparse
import sys

import chess

ROWS_FIELDS = 7


def fail(message):
    print("S352 count: " + message, file=sys.stderr)
    sys.exit(1)


def engine_insufficient(board):
    """is_insufficient_material() in src/bitboard.cpp, restated."""
    if board.pawns or board.rooks or board.queens:
        return False
    return chess.popcount(board.knights | board.bishops) <= 1


def order_before(board):
    """terminal_result() before S352, the repetition left out (see above)."""
    if board.halfmove_clock >= 100:
        return 0.5
    if engine_insufficient(board):
        return 0.5
    if not any(board.generate_legal_moves()):
        if not board.is_check():
            return 0.5
        return 0.0 if board.turn == chess.WHITE else 1.0
    return -1.0


def order_after(board):
    """terminal_result() since S352, the repetition left out (see above)."""
    if not any(board.generate_legal_moves()):
        if not board.is_check():
            return 0.5
        return 0.0 if board.turn == chess.WHITE else 1.0
    if engine_insufficient(board):
        return 0.5
    if board.halfmove_clock >= 100:
        return 0.5
    return -1.0


def mislabelled_line(board, plies, line):
    """A line of `plies` reversible moves to a final position the two orders
    read differently, as UCI strings, with S352's reading of it, or None."""
    if plies == 0:
        before = order_before(board)
        after = order_after(board)
        return (list(line), after) if before != after else None

    for move in list(board.generate_legal_moves()):
        if board.is_zeroing(move):
            continue
        # The last move has to give check to end on a mate; skip the rest
        # cheaply.
        if plies == 1 and not board.gives_check(move):
            continue

        board.push(move)
        # A position on the way that the rules end would have ended the game.
        on_the_way = plies > 1 and order_after(board) >= 0.0
        found = None if on_the_way else mislabelled_line(
            board, plies - 1, line + [move.uci()])
        board.pop()

        if found is not None:
            return found

    return None


def read_root(path):
    """Per game: [rows, last ply, last FEN, result]."""
    games = {}

    with open(path, encoding="ascii") as handle:
        for number, text in enumerate(handle, 1):
            fields = text.rstrip("\n").split("\t")
            if len(fields) != ROWS_FIELDS:
                fail("%s:%d: %d fields, not %d" %
                     (path, number, len(fields), ROWS_FIELDS))
            try:
                game = int(fields[4])
                ply = int(fields[5])
                distance = int(fields[6])
                result = float(fields[1])
            except ValueError:
                fail("%s:%d: a field datagen writes as a number is not one" %
                     (path, number))
            if distance != 0:
                fail("%s:%d: distance %d: not a root leaf" %
                     (path, number, distance))

            entry = games.get(game)
            if entry is None:
                games[game] = [1, ply, fields[0], result]
                continue
            if entry[3] != result:
                fail("%s:%d: game %d carries two results" % (path, number, game))
            entry[0] += 1
            if ply > entry[1]:
                entry[1] = ply
                entry[2] = fields[0]

    return games


def read_games(path):
    """Per game: (result, first ply, end ply)."""
    games = {}

    with open(path, encoding="ascii") as handle:
        for number, text in enumerate(handle, 1):
            fields = text.rstrip("\n").split("\t")
            if len(fields) != 5:
                fail("%s:%d: %d fields, not 5" % (path, number, len(fields)))
            try:
                game = int(fields[0])
                games[game] = (float(fields[1]), int(fields[2]), int(fields[4]))
            except ValueError:
                fail("%s:%d: a field datagen writes as a number is not one" %
                     (path, number))

    return games


def rows_by_game(path, wanted):
    """Rows in all, and rows whose game is in `wanted`."""
    total = 0
    hit = 0

    with open(path, encoding="ascii") as handle:
        for number, text in enumerate(handle, 1):
            fields = text.split("\t", 5)
            if len(fields) < 6:
                fail("%s:%d: fewer than %d fields" % (path, number, ROWS_FIELDS))
            total += 1
            try:
                if int(fields[4]) in wanted:
                    hit += 1
            except ValueError:
                fail("%s:%d: the game field is not a number" % (path, number))

    return total, hit


def share(part, whole):
    return 100.0 * part / whole if whole else 0.0


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--root", required=True)
    parser.add_argument("--games")
    parser.add_argument("--rows", nargs="*", default=[])
    parser.add_argument("--max-plies", type=int, default=400)
    parser.add_argument("--depth", type=int, default=3)
    parser.add_argument("--ids", help="write the bound's games, one a line: "
                        "game, why it is not cleared")
    args = parser.parse_args()

    print("S352 count, python-chess %s" % chess.__version__)
    print("root    %s" % args.root)
    print("games   %s" % (args.games or "none"))
    print("rows    %s" % (" ".join(args.rows) or "none"))
    print("max-plies %d, depth %d" % (args.max_plies, args.depth))

    root = read_root(args.root)
    root_rows = sum(entry[0] for entry in root.values())
    print("root: %d rows from %d games" % (root_rows, len(root)))

    drawn = [game for game, entry in root.items() if entry[3] == 0.5]
    # Every game the records cannot clear, and why.
    bound = {}

    if args.games is None:
        print("result 0.5: %d games with a root row; no end ply is known, so "
              "none can be cleared" % len(drawn))
        bound.update((game, "end unknown") for game in drawn)
    else:
        games = read_games(args.games)
        print("games: %d lines" % len(games))

        for game, entry in root.items():
            if game not in games:
                fail("game %d has root rows and no games line" % game)
            if games[game][0] != entry[3]:
                fail("game %d: its rows say %.1f, its games line %.1f" %
                     (game, entry[3], games[game][0]))

        classes = {
            "max plies": [],
            "no root row": [],
            "not on the clock": [],
            "past 100 plies": [],
            "past depth": [],
            "excluded": [],
            "possible": [],
        }
        lines = {}

        for game, (result, first_ply, end_ply) in sorted(games.items()):
            if result != 0.5:
                continue
            if end_ply - first_ply >= args.max_plies:
                classes["max plies"].append(game)
                continue
            entry = root.get(game)
            if entry is None:
                classes["no root row"].append(game)
                continue

            last_ply, fen = entry[1], entry[2]
            gap = end_ply - last_ply
            if gap < 1:
                fail("game %d ends at ply %d, its last row is at %d" %
                     (game, end_ply, last_ply))

            board = chess.Board(fen)
            if gap > 100:
                classes["past 100 plies"].append(game)
            elif board.halfmove_clock + gap != 100:
                classes["not on the clock"].append(game)
            elif gap > args.depth:
                classes["past depth"].append(game)
            else:
                line = mislabelled_line(board, gap, [])
                if line is None:
                    classes["excluded"].append(game)
                else:
                    classes["possible"].append(game)
                    lines[game] = (gap, end_ply, fen) + line

        print("result 0.5: %d games" % sum(len(v) for v in classes.values()))
        print("  ended at --max-plies, the stop never read by terminal_result: "
              "%d" % len(classes["max plies"]))
        print("  no root row, unresolved: %d" % len(classes["no root row"]))
        print("  the clock not at 100 at the end, cleared: %d" %
              len(classes["not on the clock"]))
        print("  the clock at 100 at the end:")
        print("    more than 100 plies after the last row, unresolved: %d" %
              len(classes["past 100 plies"]))
        print("    more than %d plies after the last row, unresolved: %d" %
              (args.depth, len(classes["past depth"])))
        print("    no line of reversible moves ends on a mate, cleared: %d" %
              len(classes["excluded"]))
        print("    a line ends on a mate, possible: %d" %
              len(classes["possible"]))

        by_gap = {}
        for game in classes["possible"]:
            by_gap[lines[game][0]] = by_gap.get(lines[game][0], 0) + 1
        print("      by plies after the last row: %s" %
              (", ".join("%d: %d" % item for item in sorted(by_gap.items()))
               or "none"))

        for game in classes["possible"]:
            gap, end_ply, fen, line, after = lines[game]
            print("      game %d, end ply %d, %d after %s: %s, %.1f" %
                  (game, end_ply, gap, fen, " ".join(line), after))

        for name in ("no root row", "past 100 plies", "past depth"):
            bound.update((game, name) for game in classes[name])
        # A possible game's result under S352 is the mate's, whichever line:
        # the side to move at the end ply is fixed by the gap's parity.
        bound.update((game, "possible %.1f" % lines[game][4])
                     for game in classes["possible"])

        # The stops never asked of terminal_result(), apart: not this step's
        # order, and the same under both.
        print("  of the --max-plies games, ending with the clock at 100 by "
              "the same reading: %d" % sum(
                  1 for game in classes["max plies"] if game in root and
                  chess.Board(root[game][2]).halfmove_clock +
                  games[game][2] - root[game][1] == 100))

    print("bound: %d games the records cannot clear" % len(bound))
    print("  %s: %d of %d rows, %.4f %%" %
          (args.root, sum(root[g][0] for g in bound if g in root), root_rows,
           share(sum(root[g][0] for g in bound if g in root), root_rows)))

    for path in args.rows:
        total, hit = rows_by_game(path, bound)
        print("  %s: %d of %d rows, %.4f %%" %
              (path, hit, total, share(hit, total)))

    if args.ids is not None:
        with open(args.ids, "w", encoding="ascii") as handle:
            for game in sorted(bound):
                handle.write("%d\t%s\n" % (game, bound[game]))
        print("ids     %s, %d lines" % (args.ids, len(bound)))

    print("S352-COUNT-DONE")


if __name__ == "__main__":
    main()
