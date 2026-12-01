#!/usr/bin/env python3
"""S352: python-chess's reading of every position tests/test_datagen.cpp's
order cases load or reach, so none of them rests on the board read by eye
(CLAUDE.md, DEC-023). Needs python-chess; on the workstation:

    ~/.venv/chess/bin/python adocs/data/S352_positions.py

For each case: the FEN loaded, the move played if any, and the position the
test asks terminal_result() about -- its FEN, legal moves, check, checkmate,
stalemate, insufficient material, halfmove clock, and the outcome python-chess
gives under the laws with every draw claimed. Its output is
adocs/data/S352_positions.txt.

The mate is S162's position, the one test_audit_datagen_mate_on_hundredth
plays, and its mirror by Board.mirror(); the stalemate is test_engine's and
test_search's; the knight is test_search's "one knight"; the start position
with its clock at 96 is the last case's.
"""
import chess

S162 = "7k/6pp/8/8/8/7n/6P1/R6K w - - 99 60"

CASES = [
    ("mate by White, clock 1", "7k/6pp/8/8/8/7n/6P1/R6K w - - 0 60", "a1a8"),
    ("mate by Black, clock 1", None, "a8a1"),
    ("mate by Black, clock 100", None, "a8a1"),
    ("mate by White, clock 100 (the audit's)", S162, "a1a8"),
    ("stalemate, clock 0", "7k/5Q2/6K1/8/8/8/8/8 b - - 0 1", None),
    ("stalemate, clock 100", "7k/5Q2/6K1/8/8/8/8/8 b - - 100 60", None),
    ("the clock alone, clock 100", S162, "a1b1"),
    ("insufficient material", "7k/8/8/8/8/8/8/KN6 w - - 0 1", None),
    ("the start position, clock 96",
     "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 96 1", None),
]


def mirrored(fen):
    return chess.Board(fen).mirror().fen()


def main():
    print("python-chess", chess.__version__)

    for label, fen, uci in CASES:
        if fen is None:
            # The two Black mates are the mirrors of the White ones.
            source = (S162 if "100" in label else
                      "7k/6pp/8/8/8/7n/6P1/R6K w - - 0 60")
            fen = mirrored(source)
            print()
            print(label, "-- the mirror of", source)
        else:
            print()
            print(label)

        board = chess.Board(fen)
        print("  loaded       ", fen)

        if uci is not None:
            move = chess.Move.from_uci(uci)
            assert move in board.legal_moves, (label, uci)
            board.push(move)
            print("  played       ", uci)

        print("  position     ", board.fen())
        print("  status       ", board.status())
        print("  legal moves  ", board.legal_moves.count())
        print("  in check     ", board.is_check())
        print("  checkmate    ", board.is_checkmate())
        print("  stalemate    ", board.is_stalemate())
        print("  insufficient ", board.is_insufficient_material())
        print("  clock        ", board.halfmove_clock)
        print("  outcome      ", board.outcome(claim_draw=True))


if __name__ == "__main__":
    main()
