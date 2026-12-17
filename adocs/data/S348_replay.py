#!/usr/bin/env python3
"""S348's accept (5): the recorded inputs, replayed through the old SAN parser and the new.

    ~/.venv/chess/bin/python -I -B adocs/data/S348_replay.py --old OLD --new NEW \\
        [--jobs N] --out READING PGN...

OLD and NEW are two builds of tools/pgn_to_positions: the parent's and S348's.
Every game of every PGN is split into SAN tokens the way tools/make_book.cpp's
movetext_to_san() splits it -- comments, variations, numeric annotation glyphs,
move numbers and the result dropped -- and the tokens are fed to both, one
process per game and converter, from the start position (none of the inputs
carries a FEN tag; a game that does is refused). Their exit status and standard
output are compared line by line. python-chess replays the same tokens as a
third reader, and its move and board after every ply are compared with NEW's.

READING gets a header (the script's, the converters' and each PGN's sha256,
python-chess's version), one summary line per PGN, then every game where OLD and
NEW differ -- the first differing line of each side and python-chess's reading
of the token there -- and every game where NEW and python-chess differ. Its last
line, and the script's, is `S348-REPLAY-DONE` with the totals, or
`S348-REPLAY-FAILED` and why. Exit 0 on DONE whatever the counts: the counts are
the reading.
"""

import argparse
import concurrent.futures
import datetime
import hashlib
import os
import subprocess
import sys

RESULTS = ('1-0', '0-1', '1/2-1/2', '*')


def sha256(path):
    digest = hashlib.sha256()
    with open(path, 'rb') as handle:
        for block in iter(lambda: handle.read(1 << 20), b''):
            digest.update(block)
    return digest.hexdigest()


def read_games(path):
    """(tags, movetext) per game: a game ends where the next one's tags begin."""
    games, tags, movetext = [], {}, []
    with open(path, encoding='utf-8', errors='replace') as handle:
        for line in handle:
            stripped = line.strip()
            if stripped.startswith('['):
                if movetext:
                    games.append((tags, ''.join(movetext)))
                    tags, movetext = {}, []
                name, _, value = stripped[1:].partition(' ')
                tags[name] = value.strip().rstrip(']').strip().strip('"')
            elif stripped:
                movetext.append(line)
    if movetext:
        games.append((tags, ''.join(movetext)))
    return games


def san_tokens(movetext):
    """movetext_to_san() in tools/make_book.cpp, read and written again here."""
    tokens, i, depth = [], 0, 0
    while i < len(movetext):
        c = movetext[i]
        if c == '{':
            close = movetext.find('}', i)
            i = len(movetext) if close < 0 else close + 1
            continue
        if c == ';':
            eol = movetext.find('\n', i)
            i = len(movetext) if eol < 0 else eol + 1
            continue
        if c == '(':
            depth += 1
            i += 1
            continue
        if c == ')':
            depth = max(0, depth - 1)
            i += 1
            continue
        if c.isspace():
            i += 1
            continue
        end = i
        while end < len(movetext) and not movetext[end].isspace() and movetext[end] not in '{();':
            end += 1
        token = movetext[i:end]
        i = end
        if depth > 0 or token.startswith('$') or token in RESULTS:
            continue
        dot = len(token) - len(token.lstrip('0123456789'))
        if dot == len(token):
            continue
        if token[dot] == '.':
            rest = token[dot:].lstrip('.')
            if not rest:
                continue
            token = rest
        tokens.append(token)
    return tokens


def run(converter, tokens):
    done = subprocess.run([converter], input=' '.join(tokens) + '\n', capture_output=True, text=True)
    return done.returncode, done.stdout.splitlines(), done.stderr.strip()


def oracle(tokens, upto=None):
    """python-chess over the tokens: (uci, board_fen after) per ply, and where it stopped."""
    import chess
    board, plies = chess.Board(), []
    for ply, token in enumerate(tokens if upto is None else tokens[:upto + 1]):
        try:
            move = board.parse_san(token.rstrip('!?'))
        except ValueError as exc:
            return plies, 'ply %d %s: python-chess %s' % (ply, token, type(exc).__name__)
        board.push(move)
        plies.append((move.uci(), board.board_fen()))
    return plies, None


def replay(job):
    old_path, new_path, number, tokens = job
    old = run(old_path, tokens)
    new = run(new_path, tokens)
    record = {'number': number, 'plies': len(tokens), 'old_rc': old[0], 'new_rc': new[0],
              'old_err': old[2], 'new_err': new[2], 'differs': None, 'oracle': None}
    if old[:2] != new[:2]:
        lines = max(len(old[1]), len(new[1]))
        first = next(i for i in range(lines + 1)
                     if i == lines or i >= len(old[1]) or i >= len(new[1]) or old[1][i] != new[1][i])
        plies, stop = oracle(tokens, first)
        record['differs'] = {
            'line': first, 'token': tokens[first] if first < len(tokens) else '-',
            'old': old[1][first] if first < len(old[1]) else 'exit %d: %s' % (old[0], old[2]),
            'new': new[1][first] if first < len(new[1]) else 'exit %d: %s' % (new[0], new[2]),
            'python_chess': stop or (plies[first][0] if first < len(plies) else '-')}
    # NEW's line p is the board before ply p and the move played from it, from-to with or without the promotion
    # letter (S461 adds it); the board after ply p is line p + 1's, the last line's move being `-`.
    plies, stop = oracle(tokens)
    rows = [line.split('\t') for line in new[1]]
    for ply, (uci, board_after) in enumerate(plies):
        if ply >= len(rows) or rows[ply][2] == '-':
            record['oracle'] = 'ply %d %s: python-chess %s, NEW stopped: %s' % (ply, tokens[ply], uci, new[2])
            break
        after = rows[ply + 1][3].split(' ')[0] if ply + 1 < len(rows) else board_after
        if rows[ply][2] not in (uci, uci[:4]) or after != board_after:
            record['oracle'] = 'ply %d %s: python-chess %s %s, NEW %s %s' % (
                ply, tokens[ply], uci, board_after, rows[ply][2], after)
            break
    if record['oracle'] is None and stop is not None and new[0] == 0:
        record['oracle'] = stop + ', NEW read the whole game'
    return record


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--old', required=True)
    parser.add_argument('--new', required=True)
    parser.add_argument('--jobs', type=int, default=os.cpu_count())
    parser.add_argument('--out', required=True)
    parser.add_argument('pgn', nargs='+')
    args = parser.parse_args(argv)
    out = []

    def say(line):
        print(line, flush=True)
        out.append(line)

    try:
        import chess
        say('# S348_replay.py sha256 %s, %s' % (sha256(os.path.abspath(__file__)),
                                                 datetime.datetime.now().astimezone().isoformat(timespec='seconds')))
        say('# OLD %s sha256 %s' % (args.old, sha256(args.old)))
        say('# NEW %s sha256 %s' % (args.new, sha256(args.new)))
        say('# python-chess %s' % chess.__version__)
        totals = dict(games=0, plies=0, differs=0, old_refused=0, new_refused=0, oracle=0)
        details = []
        for path in args.pgn:
            games = read_games(path)
            with_fen = [n + 1 for n, (tags, _) in enumerate(games) if 'FEN' in tags]
            if with_fen:
                raise RuntimeError('%s: game %d carries a FEN tag; the converters start from the start position'
                                   % (path, with_fen[0]))
            jobs = [(args.old, args.new, n + 1, san_tokens(movetext)) for n, (_, movetext) in enumerate(games)]
            counts = dict(games=len(jobs), plies=0, differs=0, old_refused=0, new_refused=0, oracle=0)
            with concurrent.futures.ProcessPoolExecutor(max_workers=args.jobs) as pool:
                for record in pool.map(replay, jobs, chunksize=32):
                    counts['plies'] += record['plies']
                    counts['old_refused'] += record['old_rc'] != 0
                    counts['new_refused'] += record['new_rc'] != 0
                    if record['differs']:
                        counts['differs'] += 1
                        d = record['differs']
                        details.append('DIFFERS %s game %d line %d token %s | OLD %s | NEW %s | python-chess %s' % (
                            path, record['number'], d['line'], d['token'], d['old'], d['new'], d['python_chess']))
                    if record['oracle']:
                        counts['oracle'] += 1
                        details.append('ORACLE %s game %d %s' % (path, record['number'], record['oracle']))
                    if record['new_rc'] != 0 and not record['differs']:
                        details.append('REFUSED-BOTH %s game %d | %s' % (path, record['number'], record['new_err']))
            say('PGN %s sha256 %s games %d plies %d old-refused %d new-refused %d differs %d oracle %d' % (
                path, sha256(path), counts['games'], counts['plies'], counts['old_refused'],
                counts['new_refused'], counts['differs'], counts['oracle']))
            for key in totals:
                totals[key] += counts[key]
        for line in details:
            say(line)
        say('S348-REPLAY-DONE games %d plies %d old-refused %d new-refused %d differs %d oracle %d' % (
            totals['games'], totals['plies'], totals['old_refused'], totals['new_refused'], totals['differs'],
            totals['oracle']))
        status = 0
    except BaseException as exc:  # noqa: BLE001 -- the marker is the run's last action whatever ended it
        say('S348-REPLAY-FAILED %s: %s' % (type(exc).__name__, exc))
        status = 1
    with open(args.out, 'w') as handle:
        handle.write('\n'.join(out) + '\n')
    return status


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
