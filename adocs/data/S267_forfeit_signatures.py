#!/usr/bin/env python3
"""Each time-forfeited game of a run, with what the forfeiting side last reported.

    python3 -I adocs/data/S267_forfeit_signatures.py LABEL=games.pgn [LABEL=games.pgn ...]

S267's record (DEC-370): the gauntlet's forfeits are listed one per game with
the round, the colours, the plies, the start time, the forfeiting side's last reported
score, depth and move time, and the overrun fastchess printed. Every number is the one an
engine or fastchess wrote into the PGN, quoted; nothing here judges a position or a move.

How the forfeiting side's last report is found. fastchess ends a forfeited game with
`<side> loses on time (<n>ms overrun)` inside the last move's comment. When that last
move is the forfeiting side's own (its move arrived after its clock ran out), the comment
is its report for that move. When the last move is the opponent's, the forfeiting side
sent no move at all, and its last report is its own move before that. The ply's side is
counted from the start (White first; a `[FEN]` header sets it), and a game whose
commented plies do not match `[PlyCount]` is refused rather than guessed at.

Reads only the forfeited games and their headers. Stdlib only.
"""

import re
import sys

GAME_SPLIT = re.compile(r'\n(?=\[Event )')
TAG = re.compile(r'^\[(\w+) "(.*)"\]\s*$', re.M)
TOKEN = re.compile(r'\{[^}]*\}|[^\s{}]+')
MOVE_NUMBER = re.compile(r'^\d+\.(\.\.)?$')
RESULTS = {'1-0', '0-1', '1/2-1/2', '*'}
REPORT = re.compile(r'^(?P<score>[+-]?(?:\d+\.\d+|M\d+))/(?P<depth>\d+) (?P<time>[\d.]+)s')
LOSES = re.compile(r'(?P<side>White|Black) loses on time \((?P<ms>\d+)ms overrun\)')


class Refused(Exception):
    pass


def plies(movetext):
    """[(san, comment)] in order; a move without a comment gets ''."""
    out = []
    for tok in TOKEN.findall(movetext):
        if tok.startswith('{'):
            if not out or out[-1][1] != '':
                raise Refused('a comment with no move before it: %s' % tok[:60])
            out[-1] = (out[-1][0], tok[1:-1])
        elif MOVE_NUMBER.match(tok) or tok in RESULTS:
            continue
        else:
            out.append((tok, ''))
    return out


def signature(game):
    tags = dict(TAG.findall(game))
    parts = game.split('\n\n', 1)
    if len(parts) != 2:
        raise Refused('round %s: no blank line between the tags and the moves' % tags.get('Round'))
    moves = plies(parts[1])
    if str(len(moves)) != tags.get('PlyCount'):
        raise Refused('round %s: %d moves read, PlyCount %s' % (tags.get('Round'), len(moves),
                                                              tags.get('PlyCount')))
    first_black = 'FEN' in tags and tags['FEN'].split()[1] == 'b'

    def side(i):
        return 'Black' if (i % 2 == 0) == first_black else 'White'

    last = LOSES.search(moves[-1][1])
    if not last:
        raise Refused('round %s: no "loses on time" in the last comment' % tags.get('Round'))
    loser = last['side']
    want = {'White': '0-1', 'Black': '1-0'}[loser]
    if tags.get('Result') != want:
        raise Refused('round %s: %s loses on time, result %s' % (tags.get('Round'), loser,
                                                                tags.get('Result')))
    own = [i for i in range(len(moves)) if side(i) == loser]
    late_move = side(len(moves) - 1) == loser
    at = own[-1]
    rep = REPORT.match(moves[at][1])
    return {
        'round': tags.get('Round'), 'white': tags.get('White'), 'black': tags.get('Black'),
        'loser': loser, 'plies': len(moves),
        'start': tags.get('GameStartTime'), 'duration': tags.get('GameDuration'),
        'late_move': late_move, 'ply': at + 1, 'san': moves[at][0],
        'score': rep['score'] if rep else '?', 'depth': rep['depth'] if rep else '?',
        'time': rep['time'] if rep else '?', 'overrun': int(last['ms']),
    }


def main(argv):
    if not argv or any('=' not in a for a in argv):
        print(__doc__.split('\n\n')[1].strip(), file=sys.stderr)
        return 2
    print('# Time-forfeited games, one line each. Engine-reported and fastchess-reported numbers,')
    print('# quoted from the PGN; no chess judgement. "report" is the forfeiting side\'s last')
    print('# comment: "late" when its forfeited move itself carries it (the move arrived after its')
    print('# flag fell), "before" when it sent no move and the report is its previous one.')
    print('run\tround\twhite\tblack\tforfeits\tplies\tstart\tduration\treport\tply\tscore\tdepth'
          '\tmove_time_s\toverrun_ms')
    try:
        for arg in argv:
            label, path = arg.split('=', 1)
            with open(path, encoding='utf-8', errors='replace') as f:
                text = f.read()
            n = 0
            for game in GAME_SPLIT.split(text):
                if '[Termination "time forfeit"]' not in game:
                    continue
                s = signature(game)
                n += 1
                print('\t'.join(str(x) for x in (
                    label, s['round'], s['white'], s['black'], s['loser'], s['plies'], s['start'],
                    s['duration'], 'late' if s['late_move'] else 'before', s['ply'], s['score'],
                    s['depth'], s['time'], s['overrun'])))
            print('# %s: %d forfeited game(s) in %s' % (label, n, path))
    except Refused as e:
        print('REFUSED: %s' % e, file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
