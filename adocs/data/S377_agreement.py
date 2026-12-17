#!/usr/bin/env python3
"""S377: the decisive adjudications of a run that fired without three moves of agreement.

    python3 -I -B adocs/data/S377_agreement.py [--list] games.pgn [games.pgn ...]
    python3 -I -B adocs/data/S377_agreement.py --self-test

The installed fastchess's `twosided=true` (alpha 1.8.1 20260720-daa3ea2) does not ask the two engines to agree on
the loser. `ResignTracker::update` in `app/src/matchmaking/match/match.hpp` counts every ply whose mover's score is
400 or more in magnitude, of either sign, or a mate; `ResignTracker::resignable` waits for `movecount * 2` such
plies in a row; `Match::adjudicate` in `match.cpp` then gives the loss to the engine that just moved, as soon as its
own last score is below zero (2026-12-03_claim-F03). This reader counts the games where that differed from
agreement.

A game counts when its last comment ends `White wins by adjudication` or `Black wins by adjudication`, and some
engine's last three scored moves do not all show 400 or more against the eventual loser: the winner's own score
+4.00 or more, the loser's own -4.00 or less, a mate score counting by its sign. A scored move is one whose comment
starts with a score; `{book}` and fastchess's `{/<depth> <time>s}` for a move sent with no score are skipped. An
engine with fewer than three scored moves counts. Drawn adjudications and games ended on the board are neither
counted nor in the total.

Prints, per pairing, the decisive adjudications and how many of them fired without agreement; `--list` adds each
counted game with both engines' last three scores. The PGN is parsed by `tools/error_profile.py`'s `split_games`,
`parse_moves` and `parse_engine_eval`, imported and not edited. It counts the scores the engines printed and draws
no conclusion about any position. Stdlib only.
"""

import argparse
import importlib.util
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    'error_profile', os.path.join(HERE, '..', '..', 'tools', 'error_profile.py'))
EP = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(EP)

THRESHOLD = 400  # `score=400` in both scripts' `-resign`
MOVES = 3        # `movecount=3`
WINS = {'White wins by adjudication': 'white', 'Black wins by adjudication': 'black'}


def scored_tail(scores):
    """The last MOVES scores of one engine, oldest first; None stands for a move without a score."""
    return [s for s in scores if s is not None][-MOVES:]


def agrees(tail, sign):
    """True when an engine's last MOVES scored moves all show THRESHOLD or more the way `sign` says."""
    return len(tail) == MOVES and all(sign * s >= THRESHOLD for s in tail)


def read_game(headers, movetext):
    """(pairing, white's scores, black's scores, winner) for a decisive adjudication, else None."""
    moves = EP.parse_moves(movetext)
    if not moves:
        return None
    reason = moves[-1][1].rsplit(',', 1)[-1].strip()
    winner = WINS.get(reason)
    if winner is None:
        return None
    result = headers.get('Result')
    if result != ('1-0' if winner == 'white' else '0-1'):
        raise SystemExit('round %s: "%s" under Result %r' % (headers.get('Round', '?'), reason, result))
    black_first = headers.get('FEN', '').split()[1:2] == ['b']
    scores = {'white': [], 'black': []}
    for ply, (_, comment) in enumerate(moves):
        side = 'white' if (ply % 2 == 0) != black_first else 'black'
        scores[side].append(EP.parse_engine_eval(comment))
    pairing = ' vs '.join(sorted((headers.get('White', '?'), headers.get('Black', '?'))))
    return pairing, scores['white'], scores['black'], winner


def count(text):
    """{pairing: [decisive adjudications, without agreement]} and the counted games, in file order."""
    table, listed = {}, []
    for headers, movetext in EP.split_games(text):
        game = read_game(headers, movetext)
        if game is None:
            continue
        pairing, white, black, winner = game
        row = table.setdefault(pairing, [0, 0])
        row[0] += 1
        tails = {'white': scored_tail(white), 'black': scored_tail(black)}
        signs = {winner: 1, ('black' if winner == 'white' else 'white'): -1}
        if not all(agrees(tails[side], signs[side]) for side in tails):
            row[1] += 1
            listed.append((headers.get('Round', '?'), headers.get('White', '?'), headers.get('Black', '?'),
                           headers.get('Result'), tails['white'], tails['black']))
    return table, listed


def render(path, table, listed, show):
    lines = [path, '  %-50s %9s %17s' % ('pairing', 'decisive', 'without agreement')]
    for pairing in sorted(table):
        lines.append('  %-50s %9d %17d' % (pairing, table[pairing][0], table[pairing][1]))
    lines.append('  %-50s %9d %17d' % ('all', sum(r[0] for r in table.values()), sum(r[1] for r in table.values())))
    if show:
        for rnd, white, black, result, wt, bt in listed:
            lines.append('  round %s  %s - %s  %s  white %s  black %s' % (rnd, white, black, result, wt, bt))
    return lines


# Planted fastchess-shaped games. Each one is built so that a reader counting by another rule reads it otherwise.
PLANTED = '''[White "A"]
[Black "B"]
[Result "1-0"]
[Round "1"]
[Termination "adjudication"]

1. e4 {book} e5 {book} 2. Nf3 {+4.10/12 0.1s} Nc6 {-4.20/12 0.1s} 3. Bb5 {+4.00/12 0.1s}
a6 {-5.00/12 0.1s} 4. Ba4 {+M9/12 0.1s} Nf6 {-4.00/12 0.1s, White wins by adjudication} 1-0

[White "B"]
[Black "A"]
[Result "0-1"]
[Round "1"]
[Termination "adjudication"]

1. e4 {book} e5 {book} 2. Nf3 {+4.08/15 0.1s} Nc6 {-5.34/17 0.1s} 3. Bb5 {+4.25/16 0.1s}
a6 {-5.74/18 0.1s} 4. Ba4 {+5.57/17 0.1s} Nf6 {+15.60/23 0.1s} 5. O-O {-12.42/23 0.1s, Black wins by adjudication} 0-1

[White "A"]
[Black "C"]
[Result "0-1"]
[Round "2"]
[Termination "adjudication"]

1. d4 {book} d5 {book} 2. c4 {-4.50/12 0.1s} e6 {+4.50/12 0.1s} 3. Nc3 {-4.60/12 0.1s}
Nf6 {+4.60/12 0.1s} 4. Bg5 {-4.70/12 0.1s} Be7 {+4.70/12 0.1s} 5. e3 {/1 0.000s} O-O {+M5/12 0.1s}
6. Nf3 {-4.80/12 0.1s, Black wins by adjudication} 0-1

[White "C"]
[Black "A"]
[Result "1-0"]
[Round "2"]
[Termination "adjudication"]

1. d4 {book} d5 {book} 2. c4 {book} e6 {book} 3. Nc3 {+4.50/12 0.1s} Nf6 {book}
4. Bg5 {+4.60/12 0.1s} Be7 {-4.60/12 0.1s} 5. e3 {+4.70/12 0.1s} O-O {-4.70/12 0.1s, White wins by adjudication} 1-0

[White "A"]
[Black "C"]
[Result "1/2-1/2"]
[Round "3"]
[Termination "adjudication"]

1. c4 {book} c5 {book} 2. Nc3 {+5.00/12 0.1s} Nc6 {+5.00/12 0.1s} 3. g3 {+5.00/12 0.1s}
g6 {+5.00/12 0.1s} 4. Bg2 {+0.05/12 0.1s} Bg7 {-0.05/12 0.1s, Draw by adjudication} 1/2-1/2

[White "C"]
[Black "A"]
[Result "1-0"]
[Round "3"]
[Termination "normal"]

1. e4 {book} e5 {book} 2. Qh5 {+0.50/12 0.1s} Nc6 {+0.40/12 0.1s} 3. Bc4 {+M3/12 0.1s}
Nf6 {+0.30/12 0.1s} 4. Qxf7# {+M1/12 0.1s, White mates} 1-0

[White "B"]
[Black "A"]
[FEN "rnbqkbnr/pppp1ppp/8/4p3/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 2"]
[SetUp "1"]
[Result "1-0"]
[Round "4"]
[Termination "adjudication"]

2... Nc6 {-4.50/12 0.1s} 3. Nf3 {+4.50/12 0.1s} Nf6 {-4.60/12 0.1s} 4. Bb5 {+4.60/12 0.1s}
a6 {-4.70/12 0.1s} 5. Ba4 {+4.70/12 0.1s} b5 {-M8/12 0.1s} 6. Bb3 {+9.42/12 0.1s}
d6 {-M4/12 0.1s, White wins by adjudication} 1-0

[White "A"]
[Black "C"]
[Result "1-0"]
[Round "5"]
[Termination "adjudication"]

1. e4 {book} e5 {book} 2. Nf3 {+4.50/12 0.1s} Nc6 {-4.50/12 0.1s} 3. Bb5 {+4.60/12 0.1s}
a6 {-M8/12 0.1s} 4. Ba4 {+4.70/12 0.1s} Nf6 {+9.42/1 0.000s} 5. O-O {+M5/12 0.1s}
d6 {-M4/12 0.1s, White wins by adjudication} 1-0
'''

# What each planted game is, and what it reads as. Pairing "A vs B" holds games 1, 2 and 7; "A vs C" the others.
#   1. agreement, a mate and two scores of exactly 4.00 among the six: not counted
#   2. S152's FabChess shape: the loser B reports a win on its last two moves before -12.42: counted
#   3. White A's last ply is sent with no score; its last three scored moves agree: not counted
#   4. Black A has two scored moves, its others book: counted
#   5. a drawn adjudication on large one-sided scores: neither counted nor decisive
#   6. decisive by mate on scores that never agree: neither counted nor decisive
#   7. agreement from a FEN with Black to move, which a reader giving the first ply to White reads as none: not
#      counted
#   8. S152's Nawito shape: the loser C scores a forced reply +9.42 at depth 1 between -M8 and -M4: counted
WANT_TABLE = {'A vs B': [3, 1], 'A vs C': [3, 2]}
WANT_ROUNDS = ['1', '2', '5']


def self_test():
    failures = []

    def expect(what, got, want):
        ok = got == want
        print('%s  %s: got %r%s' % ('ok  ' if ok else 'FAIL', what, got, '' if ok else ', want %r' % (want,)))
        if not ok:
            failures.append(what)

    table, listed = count(PLANTED)
    expect('per pairing, decisive adjudications and those without agreement', table, WANT_TABLE)
    expect('the rounds of the counted games', [g[0] for g in listed], WANT_ROUNDS)
    expect("game 2's listed tails", listed[:1] and (listed[0][4], listed[0][5]),
           ([425, 557, -1242], [-534, -574, 1560]))

    tmp = tempfile.mkdtemp(prefix='s377-agreement.')
    try:
        bad = os.path.join(tmp, 'bad.pgn')
        with open(bad, 'w', encoding='utf-8') as fh:
            fh.write(PLANTED.replace('[Result "0-1"]\n[Round "2"]', '[Result "1-0"]\n[Round "2"]'))
        try:
            main([bad])
            expect('a reason the Result header contradicts is refused', 'read', 'refused')
        except SystemExit as exc:
            expect('a reason the Result header contradicts is refused', str(exc).startswith('round 2:'), True)
    finally:
        shutil.rmtree(tmp)

    print('S377 self-test: %d failure(s)' % len(failures))
    return 1 if failures else 0


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('pgn', nargs='*')
    parser.add_argument('--list', action='store_true', help='print every counted game with its scores')
    parser.add_argument('--self-test', action='store_true')
    args = parser.parse_args(argv)
    if args.self_test:
        return self_test()
    if not args.pgn:
        parser.error('give a PGN, or --self-test')
    for path in args.pgn:
        with open(path, encoding='utf-8') as fh:
            table, listed = count(fh.read())
        print('\n'.join(render(path, table, listed, args.list)))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
