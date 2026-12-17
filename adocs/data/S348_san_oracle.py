#!/usr/bin/env python3
"""S348: the two SAN tables tests/test_audit_san_parser.cpp reads.

    ~/.venv/chess/bin/python adocs/data/S348_san_oracle.py write
    python3 -I -B adocs/data/S348_san_oracle.py --check [CHESS_PYTHON]

tests/assets/san_round_trip.tsv: every legal move of each position in
POSITIONS, one line a move: the FEN, the move in UCI and python-chess's SAN for
it (`Board.san`). The positions hold three and four like pieces on one square's
lines, a pin that takes a knight out of the disambiguation, castling on both
wings for both colours, en passant for both colours, promotions with and
without a capture, a check and a mate.

tests/assets/san_grammar.tsv: GRAMMAR's rows, one token each: the FEN, the
token, what algebraic_to_move() returns -- the move in UCI, or `refused: ` and
its reason -- written by hand below as the parser's contract, python-chess's
reading of the same token (`Board.parse_san`: the move in UCI, `0000` for its
null move, or `refused: ` and the exception's name), and a note, `-` for none.
Every row on which the two readers disagree carries a note saying why.

`write` rewrites both files. `--check` builds both in memory and compares them
with the files byte for byte: exit 0 when both match, 1 naming each file that
differs or a row whose disagreement has no note, 77 when neither this python nor
CHESS_PYTHON (default ~/.venv/chess/bin/python) imports python-chess, which
tests/CMakeLists.txt registers as a skip. Written with python-chess 1.11.2.
"""

import os
import subprocess
import sys

SKIP = 77
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ROUND_TRIP = os.path.join(ROOT, 'tests', 'assets', 'san_round_trip.tsv')
GRAMMAR_FILE = os.path.join(ROOT, 'tests', 'assets', 'san_grammar.tsv')

START = 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1'
CASTLE_W = 'r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1'
CASTLE_B = 'r3k2r/8/8/8/8/8/8/R3K2R b KQkq - 0 1'
PROMOTE_W = '1n2k3/P7/8/8/8/8/8/4K3 w - - 0 1'
PROMOTE_B = '4k3/8/8/8/8/8/p7/1N2K3 b - - 0 1'
PASSANT_W = '4k3/8/8/3pP3/8/8/8/4K3 w - d6 0 1'
PASSANT_B = '4k3/8/8/8/3Pp3/8/8/4K3 b - d3 0 1'
TWO_KNIGHTS = '4k3/8/8/8/8/8/8/1N2KN2 w - - 0 1'
PINNED_KNIGHT = '4k3/8/8/b7/8/2N3N1/8/4K3 w - - 0 1'
THREE_QUEENS = '2k5/8/8/8/4Q2Q/8/8/K6Q w - - 0 1'
FOUR_QUEENS = 'k7/8/1Q3Q2/8/8/8/1Q3Q2/7K w - - 0 1'
THREE_BISHOPS = 'k7/8/1B6/8/8/8/1B3B2/7K w - - 0 1'
FOUR_KNIGHTS = 'k7/8/3n3n/8/3n3n/8/8/K7 b - - 0 1'
THREE_ROOKS = '2k5/8/8/8/R6R/8/8/K3R3 w - - 0 1'
CAPTURE = 'rnbqkbnr/ppp1pppp/8/3p4/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2'
MATE = '6k1/5ppp/8/8/8/8/8/R5K1 w - - 0 1'
KIWIPETE = 'r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq - 0 1'

POSITIONS = [START, CASTLE_W, CASTLE_B, PROMOTE_W, PROMOTE_B, PASSANT_W, PASSANT_B, TWO_KNIGHTS,
             PINNED_KNIGHT, THREE_QUEENS, FOUR_QUEENS, THREE_BISHOPS, FOUR_KNIGHTS, THREE_ROOKS, CAPTURE,
             MATE, KIWIPETE]

SYNTAX = 'refused: not a SAN move'
NONE = 'refused: no legal move matches it'
MANY = 'refused: more than one legal move matches it'

SKIPPED = 'after the first character, what is not a file, a rank or `x` before the destination is skipped (DEC-148)'
MARK = 'the capture mark must match the move; python-chess ignores it'
NULL = 'a null move; the tools cannot apply one'
PROMOTION = 'a promotion is read after `=` only; python-chess reads it without'

# (FEN, token, algebraic_to_move(), note). The note is required where python-chess reads it otherwise.
GRAMMAR = [
    (START, 'Nf3', 'g1f3', ''),
    (START, 'Ngf3', 'g1f3', ''),
    (START, 'N1f3', 'g1f3', ''),
    (START, 'Ng1f3', 'g1f3', ''),
    (START, 'Ng1-f3', 'g1f3', ''),
    (START, 'N.f3', 'g1f3', SKIPPED),
    (START, 'N*f3', 'g1f3', SKIPPED),
    (START, 'e4', 'e2e4', ''),
    (START, 'e2e4', 'e2e4', ''),
    (START, 'e2-e4', 'e2e4', ''),
    (START, 'e4!?', 'e2e4', 'annotation marks are dropped; python-chess refuses them'),
    (START, 'e4+', 'e2e4', ''),
    (START, 'e4#', 'e2e4', ''),
    (START, 'Nxf3', NONE, MARK),
    (START, 'O-O', NONE, ''),
    (START, 'O-O-O', NONE, ''),
    (START, '0-0', SYNTAX, ''),
    (START, 'g1f3', NONE, 'a UCI move is not SAN; python-chess reads it'),
    (START, 'e4e5', NONE, ''),
    (START, 'Pe4', SYNTAX, ''),
    (START, 'nf3', SYNTAX, ''),
    (START, '.Nf3', SYNTAX, ''),
    (START, '-e4', SYNTAX, 'a first character that is not a piece or file letter, DEC-148'),
    (START, 'NNf3', 'g1f3', SKIPPED),
    (START, 'NQf3', 'g1f3', SKIPPED),
    (START, 'N0f3', 'g1f3', SKIPPED),
    (START, 'Nf3.', SYNTAX, ''),
    (START, '--', SYNTAX, NULL),
    (START, 'Z0', SYNTAX, NULL),
    (START, '0000', SYNTAX, NULL),
    (CASTLE_W, 'O-O', 'e1g1', ''),
    (CASTLE_W, 'O-O-O', 'e1c1', ''),
    (CASTLE_W, '0-0', SYNTAX, 'castling is read with letters only; python-chess reads zeros too'),
    (CASTLE_W, '0-0-0', SYNTAX, 'castling is read with letters only; python-chess reads zeros too'),
    (CASTLE_W, 'O-O+', 'e1g1', ''),
    (CASTLE_W, 'O-O-O#', 'e1c1', ''),
    (CASTLE_W, 'Kg1', NONE, ''),
    (CASTLE_W, 'OO', SYNTAX, ''),
    (CASTLE_W, 'O-O-O-O', SYNTAX, ''),
    (CASTLE_B, 'O-O', 'e8g8', ''),
    (CASTLE_B, 'O-O-O', 'e8c8', ''),
    (PROMOTE_W, 'a8=Q', 'a7a8q', ''),
    (PROMOTE_W, 'a8Q', SYNTAX, PROMOTION),
    (PROMOTE_W, 'a8=N', 'a7a8n', ''),
    (PROMOTE_W, 'a8=Q+', 'a7a8q', ''),
    (PROMOTE_W, 'axb8=N', 'a7b8n', ''),
    (PROMOTE_W, 'axb8N', SYNTAX, PROMOTION),
    (PROMOTE_W, 'a8(Q)', SYNTAX, ''),
    (PROMOTE_W, 'a8', NONE, ''),
    (PROMOTE_W, 'ab8=Q', NONE, MARK),
    (PROMOTE_W, 'a8=K', NONE, ''),
    (PROMOTE_W, 'a8=q', NONE, 'a promotion letter is upper case; python-chess reads lower case too'),
    (PROMOTE_B, 'a1=Q', 'a2a1q', ''),
    (PROMOTE_B, 'axb1=R', 'a2b1r', ''),
    (PASSANT_W, 'exd6', 'e5d6', ''),
    (PASSANT_W, 'exd6+', 'e5d6', ''),
    (PASSANT_W, 'ed6', NONE, MARK),
    (PASSANT_W, 'xd6', SYNTAX, ''),
    (PASSANT_W, 'exd6e.p.', SYNTAX, ''),
    (PASSANT_W, 'e.p.', SYNTAX, ''),
    (PASSANT_B, 'exd3', 'e4d3', ''),
    (TWO_KNIGHTS, 'Nd2', MANY, ''),
    (TWO_KNIGHTS, 'N1d2', MANY, ''),
    (TWO_KNIGHTS, 'Nbd2', 'b1d2', ''),
    (TWO_KNIGHTS, 'Nfd2', 'f1d2', ''),
    (TWO_KNIGHTS, 'Nb1d2', 'b1d2', ''),
    (TWO_KNIGHTS, 'Nfbd2', 'b1d2', SKIPPED + ': the file nearest the destination counts'),
    (PINNED_KNIGHT, 'Ne4', 'g3e4', ''),
    (PINNED_KNIGHT, 'Nge4', 'g3e4', ''),
    (PINNED_KNIGHT, 'Ng3e4', 'g3e4', ''),
    (PINNED_KNIGHT, 'Nce4', NONE, ''),
    (THREE_QUEENS, 'Qh4e1', 'h4e1', ''),
    (THREE_QUEENS, 'Qh4-e1', 'h4e1', ''),
    (THREE_QUEENS, 'Qee1', 'e4e1', ''),
    (THREE_QUEENS, 'Q1e1', 'h1e1', ''),
    (THREE_QUEENS, 'Qe1', MANY, ''),
    (THREE_QUEENS, 'Qhe1', MANY, ''),
    (THREE_QUEENS, 'Q4e1', MANY, ''),
    (THREE_QUEENS, 'Qh4xe1', NONE, MARK),
    (FOUR_QUEENS, 'Qb2d4', 'b2d4', ''),
    (FOUR_QUEENS, 'Q1b2d4', 'b2d4', SKIPPED + ': the rank nearest the destination counts'),
    (FOUR_QUEENS, 'Qfb2d4', 'b2d4', SKIPPED + ': the file nearest the destination counts'),
    (FOUR_KNIGHTS, 'Nd4f5', 'd4f5', ''),
    (FOUR_KNIGHTS, 'Nd46f5', 'd6f5', SKIPPED + ': the rank nearest the destination counts'),
    (FOUR_KNIGHTS, 'Nh6f5', 'h6f5', ''),
    (FOUR_KNIGHTS, 'Nf5', MANY, ''),
    (FOUR_KNIGHTS, 'Ndf5', MANY, ''),
    (FOUR_KNIGHTS, 'N4f5', MANY, ''),
    (CAPTURE, 'exd5', 'e4d5', ''),
    (CAPTURE, 'exd5+', 'e4d5', ''),
    (CAPTURE, 'ed5', NONE, MARK),
    (CAPTURE, 'ed5x', 'e4d5', '`x` after the first character marks a capture wherever it stands (DEC-148)'),
    (CAPTURE, 'xd5', SYNTAX, ''),
    (CAPTURE, 'Exd5', SYNTAX, ''),
]


def header(lines, what):
    lines.append('# %s Written by adocs/data/S348_san_oracle.py write; --check re-derives it.' % what)


def round_trip_text(chess):
    lines = []
    header(lines, 'Every legal move of each position: FEN, UCI, python-chess\'s SAN.')
    for fen in POSITIONS:
        board = chess.Board(fen)
        if not board.is_valid():
            raise SystemExit('S348_san_oracle: not a valid position: %s' % fen)
        for move in sorted(board.legal_moves, key=lambda m: m.uci()):
            lines.append('%s\t%s\t%s' % (fen, move.uci(), board.san(move)))
    return '\n'.join(lines) + '\n'


def python_chess_reading(chess, fen, token):
    try:
        return chess.Board(fen).parse_san(token).uci()
    except ValueError as exc:
        return 'refused: %s' % type(exc).__name__


def grammar_text(chess):
    lines, unexplained = [], []
    header(lines, 'FEN, token, algebraic_to_move() by hand, python-chess\'s reading, note.')
    for fen, token, ours, note in GRAMMAR:
        theirs = python_chess_reading(chess, fen, token)
        both_refuse = ours.startswith('refused') and theirs.startswith('refused')
        if ours != theirs and not both_refuse and not note:
            unexplained.append('%s in %s: %s here, %s in python-chess' % (token, fen, ours, theirs))
        lines.append('\t'.join((fen, token, ours, theirs, note or '-')))
    return '\n'.join(lines) + '\n', unexplained


def import_chess(mode, argv):
    try:
        import chess
        return chess
    except ImportError:
        python = argv[0] if argv else os.path.expanduser('~/.venv/chess/bin/python')
        ok = os.path.exists(python) and subprocess.run([python, '-I', '-c', 'import chess'],
                                                       capture_output=True).returncode == 0
        if not ok:
            print('S348_san_oracle: SKIPPED -- [%s] cannot import python-chess' % python)
            sys.exit(SKIP)
        os.execv(python, [python, '-I', '-B', os.path.abspath(__file__), mode])


def main(argv):
    if argv[:1] not in (['write'], ['--check']):
        print(__doc__, file=sys.stderr)
        return 2
    chess = import_chess(argv[0], argv[1:])
    trip = round_trip_text(chess)
    grammar, unexplained = grammar_text(chess)
    for line in unexplained:
        print('S348_san_oracle: no note for a disagreement: ' + line)
    if argv[0] == 'write':
        for path, text in ((ROUND_TRIP, trip), (GRAMMAR_FILE, grammar)):
            with open(path, 'w') as handle:
                handle.write(text)
        return 1 if unexplained else 0
    failed = bool(unexplained)
    for path, text in ((ROUND_TRIP, trip), (GRAMMAR_FILE, grammar)):
        with open(path) as handle:
            if handle.read() != text:
                print('S348_san_oracle: %s differs from what python-chess writes now' % os.path.relpath(path, ROOT))
                failed = True
    print('S348_san_oracle: %s' % ('FAILED' if failed else 'both tables match'))
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
