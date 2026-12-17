#!/usr/bin/env python3
"""S379's census: a whole frame read with no engine, S152's records reproduced before anything new.

    python3 -I adocs/data/S379_census.py <games.pgn> --frame A|B|C [--beside OTHER.pgn]
                                         [--games-out GAMES.tsv] [--pairs-out PAIRS.tsv]
    python3 -I adocs/data/S379_census.py --self-test

Written 2026-12-03 for S379 (`adocs/plan_*/S379_where_the_gauntlet_games_are_lost.md`, method (b)), before any
game of a frame was opened; tested on planted games only, and on the committed S088 PGN for the clock.

WHAT IT READS. A fastchess PGN as `rating.sh` writes it: `-games 2 -repeat`, so the two games of a pair share
their `[Round]`; `{book}` on every book ply; `{<score>/<depth> <time>s}` on every engine ply, the score from the
mover's side in pawns or `M<n>`; the end of the game named in the last ply's comment after the time (`White wins
by adjudication`, `Draw by 3-fold repetition`, `Black loses on time (38ms overrun)`, ...). Chesso is the one name
that plays in every game.

WHAT IT CHECKS FIRST (accept (2)). For frames A and B the records S152 printed are constants below and are
reproduced before any new figure: the game count, 668 games a pairing, the terminations, the draws, each anchor's
score as the frame's reading file prints it, Stash v30.0's W/D/L at 10+0.2, the forfeits, the reconstructed clock
below zero at the forfeiting move and no chesso clock below zero. Any miss prints `RECORDS: NOT REPRODUCED` and
exits 1 before anything new is printed. Frame C has no S152 record and says so.

THE CLOCK. Reconstructed per side from fastchess's printed times, in whole milliseconds. The clock a move starts
on is the base time plus the increment of every own move after the book up to and including this one, less the
times of the own moves before it: the increment counts before the move. Counting it after the move, as method (b)
was first drafted, misses fastchess's own overruns by exactly one increment on all three forfeits of the committed
`S088_rated_c12_INVALID.pgn` (349, 1318 and 1509 ms against fastchess's 149, 1118 and 1309), and counting it before
reproduces all three to the millisecond; the self-test holds that. "Below zero" is the
clock after a move's time is taken and before the increment is added.

WHAT IT WRITES. `--games-out`: one row per game, what the sampler of `S379_oracle.py` draws from. `--pairs-out`:
one row per pair, chesso's points from its two games. Both carry a header line saying they are never a training or
tuning input (DEC-016).

No chess judgement: it counts what the PGN says. Stdlib only.
"""

import argparse
import hashlib
import os
import re
import shutil
import statistics
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))

# Accept (1): no script of S379 reads a game of a frame before the method is committed. Every mode that opens a
# frame takes the method commit's sha, finds the step file in it, requires the ruled method's last section in it,
# and prints the full sha at its head.
STEP_FILE = 'S379_where_the_gauntlet_games_are_lost.md'
METHOD_MARK = "## The method's text, as the coordinator ruled it"

# RP5: a frame is chosen by one argument and maps to fixed paths; nothing is typed by hand. C is S375's 10+0.2
# extension run started 2026-12-03 12:58; if S375's reading reads another directory, this line changes by a commit
# before frame C's census.
FRAME_PGN = {
    'A': '.tuning/s152_gauntlet_20261202_133616/games.pgn',
    'B': '.tuning/s152_second_20261202_175610/games.pgn',
    'C': '.tuning/s375_ext_10_0.2_20261203_125817/games.pgn',
}
BESIDE = {'B': 'A'}
OUT_DIR = os.path.join(ROOT, '.tuning', 's379')


def frame_dir(frame, base=None):
    return os.path.join(base or OUT_DIR, frame)


def frame_pgn(frame, root=None):
    return os.path.join(root or ROOT, FRAME_PGN[frame])


def file_sha256(path):
    digest = hashlib.sha256()
    with open(path, 'rb') as fh:
        for block in iter(lambda: fh.read(1 << 20), b''):
            digest.update(block)
    return digest.hexdigest()


SCRIPT_SHA = file_sha256(os.path.abspath(__file__))


def marked_parser(marker):
    """An ArgumentParser whose every error ends with `marker` (RP13): a watcher sees a bad command line as a
    failure, not only as a process gone."""
    class Parser(argparse.ArgumentParser):
        def error(self, message):
            self.print_usage(sys.stderr)
            print('%s: bad command line: %s' % (marker, message), flush=True)
            sys.exit(2)
    return Parser

# tools/error_profile.py's clamp: a mate score counts as this many centipawns.
CLAMP_CP = 1000

# The screen of method (a): three consecutive moves of one engine after the book.
SCREEN_CP = 150
SCREEN_RUN = 3

# S152's records, the numbers accept (2) names. Each is a fact recorded before this script existed: the counts in
# S379's step file ("Why", the census's accept), the scores in the two reading files, the forfeit in
# S152_second_forfeits.txt.
RECORDS = {
    'A': {
        'tc': '10+0.2',
        'games': 6012,
        'per_pairing': 668,
        'terminations': {'adjudication': 5053, 'normal': 959},
        'draws': 1281,
        'wdl': {'Stash v30.0': (101, 193, 374)},
        'forfeits': {},
        'reading': 'S152_gauntlet_reading.txt',
        'section': '=== as solved',
    },
    'B': {
        'tc': '30+0.6',
        'games': 6012,
        'per_pairing': 668,
        'terminations': {'adjudication': 5012, 'normal': 999, 'time forfeit': 1},
        'draws': 1390,
        'wdl': {},
        'forfeits': {'Puffin 5.0': 1},
        'reading': 'S152_second_reading.txt',
        'section': '=== the other directory',
    },
}

NOT_TRAINING = ('# S379: never a training, tuning or fitting input, now or later (DEC-016; COPYING). '
                'Text counts from a PGN, no engine.')


class Refused(Exception):
    """The frame cannot be read as this script reads it. Never a default."""


#-------------------------------------------------------------------------------------------------- parsing

HEADER = re.compile(r'^\[(\w+)\s+"(.*)"\]\s*$')
TOKEN = re.compile(r"""
      \{(?P<comment>[^}]*)\}
    | (?P<nag>\$\d+)
    | (?P<number>\d+\.(?:\.\.)?)
    | (?P<result>1-0|0-1|1/2-1/2|\*)
    | (?P<san>[A-Za-z][\w+#=\-]*)
""", re.X)
# The score may be empty: an anchor that answers a move with no score -- FabChess and Nawito, at a position with one
# legal move -- is written `{/0 0.000s}`, depth 0 and the time it took (the self-test quotes the frame's line).
EVAL = re.compile(r'^(?P<score>[+-]?M\d+|[+-]?\d+\.\d+)?/(?P<depth>\d+)\s+(?P<time>\d+(?:\.\d+)?)s$')
KEYVAL = re.compile(r'^[a-z]+=\S*$')
TC = re.compile(r'^(\d+(?:\.\d+)?)\+(\d+(?:\.\d+)?)$')
OVERRUN = re.compile(r'loses on time \((\d+)ms overrun\)')


def to_ms(seconds_text):
    """'0.173' -> 173. fastchess prints milliseconds; the arithmetic stays in integers."""
    whole, _, frac = seconds_text.partition('.')
    frac = (frac + '000')[:3]
    if len(seconds_text.partition('.')[2]) > 3:
        raise Refused('a time with more than three decimals: %r' % seconds_text)
    return int(whole) * 1000 + int(frac)


def parse_comment(text):
    """One ply's comment: book, or score/depth/time, plus whatever else fastchess appended (the reason)."""
    parts = [p.strip() for p in text.split(',')]
    if parts == ['book']:
        return {'book': True, 'cp': None, 'mate': None, 'depth': None, 'ms': None, 'reason': None}
    out = {'book': False, 'cp': None, 'mate': None, 'depth': None, 'ms': None, 'reason': None}
    rest = []
    for part in parts:
        m = EVAL.match(part)
        if m and out['ms'] is None:
            score = m.group('score')
            if score is None:
                pass
            elif 'M' in score:
                n = int(score.lstrip('+-').lstrip('M'))
                sign = -1 if score.startswith('-') else 1
                out['mate'] = sign * n
                out['cp'] = sign * CLAMP_CP
            else:
                out['cp'] = int(round(float(score) * 100))
            out['depth'] = int(m.group('depth'))
            out['ms'] = to_ms(m.group('time'))
        elif KEYVAL.match(part):
            continue
        elif part:
            rest.append(part)
    if rest:
        out['reason'] = ', '.join(rest)
    return out


def split_pgn(text):
    """Every game as (headers, movetext lines). A header outside a game is refused."""
    games, headers, lines = [], None, []
    for number, line in enumerate(text.splitlines(), 1):
        s = line.strip()
        if s.startswith('[Event '):
            if headers is not None:
                games.append((headers, lines))
            headers, lines = {}, []
        m = HEADER.match(s) if s.startswith('[') else None
        if m:
            if headers is None:
                raise Refused('line %d: a header before any [Event]' % number)
            if lines:
                raise Refused('line %d: a header inside a game\'s movetext' % number)
            headers[m.group(1)] = m.group(2)
            continue
        if s:
            if headers is None:
                raise Refused('line %d: movetext before any [Event]' % number)
            lines.append(s)
    if headers is not None:
        games.append((headers, lines))
    return games


def parse_moves(movetext):
    """(san, comment dict) per ply; a ply without a comment has an empty one."""
    moves = []
    for m in TOKEN.finditer(movetext):
        if m.group('san'):
            moves.append([m.group('san'), None])
        elif m.group('comment') is not None and moves:
            moves[-1][1] = m.group('comment')
    return [(san, parse_comment(c) if c is not None else parse_comment('')) for san, c in moves]


def draw_kind(reason):
    for pattern, kind in (('Draw by adjudication', 'adjudication'), ('Draw by 3-fold repetition', 'threefold'),
                          ('Draw by fifty moves rule', 'fifty'), ('Draw by stalemate', 'stalemate'),
                          ('Draw by insufficient mating material', 'insufficient')):
        if reason.startswith(pattern):
            return kind
    return 'other: ' + reason


def end_kind(reason):
    """What ended the game, from fastchess's words."""
    if reason is None:
        return 'none'
    if reason.startswith('Draw by'):
        return 'draw ' + draw_kind(reason)
    if re.match(r'^(White|Black) mates$', reason):
        return 'mate'
    if re.match(r'^(White|Black) wins by adjudication$', reason):
        return 'adjudication'
    if re.match(r'^(White|Black) loses on time', reason):
        return 'time forfeit'
    return 'other: ' + reason


def parse_tc(text):
    m = TC.match(text or '')
    if not m:
        raise Refused('a TimeControl this script does not read: %r' % text)
    return to_ms(m.group(1) if '.' in m.group(1) else m.group(1) + '.0'), to_ms(m.group(2))


def side_clocks(moves, colour, base_ms, inc_ms):
    """Per ply of `colour` (0 white, 1 black) after the book: (ply, clock the move starts on, clock after its time
    is taken). The move's increment is in the first figure (see THE CLOCK above: S088's overruns decide it).
    Refuses a non-book ply with no time, naming the ply."""
    out = []
    clock = base_ms
    for ply in range(colour, len(moves), 2):
        c = moves[ply][1]
        if c['book']:
            continue
        if c['ms'] is None:
            raise Refused('ply %d (%s) is not a book ply and carries no time' % (ply, moves[ply][0]))
        before = clock + inc_ms
        after = before - c['ms']
        out.append((ply, before, after))
        clock = after
    return out


def read_game(index, headers, lines, base_inc=None):
    """One game as a dict. `base_inc` is the frame's (base_ms, inc_ms) or None to take the game's own."""
    moves = parse_moves(' '.join(lines))
    if not moves:
        raise Refused('game %d: no moves' % index)
    if 'PlyCount' in headers and int(headers['PlyCount']) != len(moves):
        raise Refused('game %d: PlyCount %s but %d plies parsed' % (index, headers['PlyCount'], len(moves)))
    result = headers.get('Result')
    if result not in ('1-0', '0-1', '1/2-1/2'):
        raise Refused('game %d: result %r' % (index, result))
    reason = None
    for _, c in reversed(moves):
        if c['reason']:
            reason = c['reason']
            break
    book = [san for san, c in moves if c['book']]
    book_plies = 0
    while book_plies < len(moves) and moves[book_plies][1]['book']:
        book_plies += 1
    if book_plies != len(book):
        raise Refused('game %d: a book ply after the first engine ply' % index)
    base_ms, inc_ms = base_inc or parse_tc(headers.get('TimeControl'))
    try:
        clocks = [side_clocks(moves, 0, base_ms, inc_ms), side_clocks(moves, 1, base_ms, inc_ms)]
    except Refused as exc:
        raise Refused('game %d: %s' % (index, exc))
    overrun = OVERRUN.search(reason or '')
    return {
        'idx': index, 'headers': headers, 'moves': moves, 'result': result, 'reason': reason,
        'end': end_kind(reason), 'termination': headers.get('Termination', ''), 'round': headers.get('Round', ''),
        'white': headers.get('White', ''), 'black': headers.get('Black', ''), 'eco': headers.get('ECO', ''),
        'plies': len(moves), 'book_plies': book_plies, 'book_line': ' '.join(book), 'clocks': clocks,
        'overrun_ms': int(overrun.group(1)) if overrun else None,
    }


def screen_ply(game, chesso_colour):
    """Method (a)'s screen: the ply of the first of three consecutive moves of one engine after the book at which
    chesso's own score is +150 or more, or the anchor's own score -150 or less; -1 when none. A move whose score
    did not parse breaks a run."""
    best = -1
    moves = game['moves']
    for colour in (0, 1):
        own = colour == chesso_colour
        run = []
        for ply in range(colour, len(moves), 2):
            c = moves[ply][1]
            if c['book']:
                continue
            hit = c['cp'] is not None and (c['cp'] >= SCREEN_CP if own else c['cp'] <= -SCREEN_CP)
            run = run + [ply] if hit else []
            if len(run) == SCREEN_RUN:
                if best < 0 or run[0] < best:
                    best = run[0]
                break
    return best


#-------------------------------------------------------------------------------------------------- the frame

def load(path):
    """Every game of a frame, read with chesso's name and the frame's control. Refuses what it cannot read."""
    with open(path, encoding='utf-8') as fh:
        text = fh.read()
    raw = split_pgn(text)
    if not raw:
        raise Refused('%s holds no game' % path)
    tcs = {h.get('TimeControl') for h, _ in raw}
    if len(tcs) != 1:
        raise Refused('more than one TimeControl in the frame: %s' % sorted(t or '' for t in tcs))
    tc = tcs.pop()
    base_inc = parse_tc(tc)
    names = None
    for h, _ in raw:
        pair = {h.get('White', ''), h.get('Black', '')}
        names = pair if names is None else names & pair
    if not names or len(names) != 1:
        raise Refused('no single name plays in every game: %s' % sorted(names or []))
    chesso = names.pop()
    games = [read_game(i, h, lines, base_inc) for i, (h, lines) in enumerate(raw)]
    for g in games:
        g['colour'] = 0 if g['white'] == chesso else 1
        g['anchor'] = g['black'] if g['colour'] == 0 else g['white']
        if g['result'] == '1/2-1/2':
            g['chesso'] = 'D'
        else:
            g['chesso'] = 'W' if (g['result'] == '1-0') == (g['colour'] == 0) else 'L'
        g['screen'] = screen_ply(g, g['colour']) if g['chesso'] == 'D' else -1
        afters = [a for _, _, a in g['clocks'][g['colour']]]
        g['chesso_min_ms'] = min(afters) if afters else None
        g['first_own_ply'] = g['clocks'][g['colour']][0][0] if g['clocks'][g['colour']] else -1
    sha = hashlib.sha256(text.encode('utf-8')).hexdigest()
    return games, chesso, tc, base_inc, sha


def pairs_of(games):
    """The pairs, by Round: exactly two games, one anchor, chesso's colours swapped, one book line. Refused
    otherwise, because a pair's points would then be read from the wrong games."""
    by_round = {}
    for g in games:
        by_round.setdefault(g['round'], []).append(g)
    pairs, bad = [], []
    for rnd, gs in by_round.items():
        if (len(gs) != 2 or gs[0]['anchor'] != gs[1]['anchor'] or gs[0]['colour'] == gs[1]['colour']
                or gs[0]['book_line'] != gs[1]['book_line']):
            bad.append(rnd)
            continue
        gs = sorted(gs, key=lambda g: g['colour'])
        points = sum({'W': 1.0, 'D': 0.5, 'L': 0.0}[g['chesso']] for g in gs)
        pairs.append({'round': rnd, 'anchor': gs[0]['anchor'], 'book_line': gs[0]['book_line'], 'points': points,
                      'white_idx': gs[0]['idx'], 'black_idx': gs[1]['idx']})
    if bad:
        raise Refused('%d Round value(s) are not one pair of this frame, first %s' % (len(bad), sorted(bad)[:5]))
    return sorted(pairs, key=lambda p: min(p['white_idx'], p['black_idx']))


def score_pct(rows):
    return 100.0 * sum({'W': 1.0, 'D': 0.5, 'L': 0.0}[g['chesso']] for g in rows) / len(rows)


def reading_scores(text, section):
    """Each anchor's printed score in the reading's section: {first token run before the list name: '96.7'}.
    Returned as the row text so a caller matches its own anchor names against the row's start."""
    start = text.find(section)
    if start < 0:
        raise Refused('the reading has no section %r' % section)
    rows = []
    for line in text[start:].splitlines()[2:]:
        if not line.strip():
            break
        m = re.search(r'\s(\d+)\s+(\d+\.\d)%\s', line)
        if m:
            rows.append((line, int(m.group(1)), m.group(2)))
    return rows


def reproduce(games, chesso, tc, record, reading_text):
    """(label, got, want, ok) for every record. Nothing new is printed unless all hold."""
    checks = []

    def check(label, got, want):
        checks.append((label, got, want, got == want))

    anchors = sorted({g['anchor'] for g in games})
    check('time control', tc, record['tc'])
    check('games', len(games), record['games'])
    for a in anchors:
        check('games against %s' % a, sum(1 for g in games if g['anchor'] == a), record['per_pairing'])
    terms = {}
    for g in games:
        terms[g['termination']] = terms.get(g['termination'], 0) + 1
    check('terminations', dict(sorted(terms.items())), dict(sorted(record['terminations'].items())))
    check('draws', sum(1 for g in games if g['chesso'] == 'D'), record['draws'])
    rows = reading_scores(reading_text, record['section'])
    for a in anchors:
        mine = [g for g in games if g['anchor'] == a]
        hits = [(n, s) for line, n, s in rows if line.startswith(a + ' ')]
        want = hits[0] if len(hits) == 1 else ('%d rows' % len(hits), None)
        check('score against %s, games and %% as the reading prints them' % a,
              (len(mine), '%.1f' % score_pct(mine)), want)
    for a, wdl in record['wdl'].items():
        mine = [g for g in games if g['anchor'] == a]
        check('W/D/L against %s' % a, tuple(sum(1 for g in mine if g['chesso'] == k) for k in 'WDL'), wdl)
    forfeits = {}
    for g in games:
        if g['termination'] == 'time forfeit':
            loser = g['white'] if g['result'] == '0-1' else g['black']
            forfeits[loser] = forfeits.get(loser, 0) + 1
    check('time forfeits by engine', forfeits, record['forfeits'])
    for g in games:
        if g['termination'] != 'time forfeit':
            continue
        lost_colour = 0 if g['result'] == '0-1' else 1
        last = g['clocks'][lost_colour][-1] if g['clocks'][lost_colour] else None
        check('game %d: the loser on time below zero after its last move (reconstructed %s ms, fastchess '
              'overrun %s ms)' % (g['idx'], None if last is None else last[2], g['overrun_ms']),
              last is not None and last[2] < 0 and last[0] == g['plies'] - 1, True)
    lowest = min((g['chesso_min_ms'], g['idx']) for g in games if g['chesso_min_ms'] is not None)
    check('chesso\'s lowest reconstructed clock, %d ms in game %d, not below zero' % lowest, lowest[0] >= 0, True)
    return checks


#-------------------------------------------------------------------------------------------------- printing

def table(rows):
    widths = [max(len(str(r[i])) for r in rows) for i in range(len(rows[0]))]
    return ['  '.join(str(c).ljust(w) if i == 0 else str(c).rjust(w) for i, (c, w) in enumerate(zip(r, widths)))
            for r in rows]


def census(games, chesso, tc, base_inc, pairs, beside=None):
    out = []
    anchors = sorted({g['anchor'] for g in games})
    base_ms = base_inc[0]

    out.append('')
    out.append('=== per anchor and colour, chesso\'s results ===')
    rows = [('anchor', 'chesso', 'games', 'W', 'D', 'L', 'score', 'adjud', 'normal', 'forfeit', 'other term',
             'chesso lost on time', 'plies mean', 'median', 'min', 'max')]
    for a in anchors:
        for colour, name in ((0, 'white'), (1, 'black'), (None, 'both')):
            mine = [g for g in games if g['anchor'] == a and (colour is None or g['colour'] == colour)]
            if not mine:
                continue
            plies = [g['plies'] for g in mine]
            term = lambda t: sum(1 for g in mine if g['termination'] == t)
            other = len(mine) - term('adjudication') - term('normal') - term('time forfeit')
            lost_time = sum(1 for g in mine if g['chesso'] == 'L' and g['termination'] == 'time forfeit')
            rows.append((a, name, len(mine), *(sum(1 for g in mine if g['chesso'] == k) for k in 'WDL'),
                         '%.1f%%' % score_pct(mine), term('adjudication'), term('normal'), term('time forfeit'),
                         other, lost_time, '%.1f' % statistics.mean(plies), '%g' % statistics.median(plies),
                         min(plies), max(plies)))
    out += table(rows)

    out.append('')
    out.append('=== the kinds of draw, games ===')
    kinds = ['adjudication', 'threefold', 'fifty', 'stalemate', 'insufficient']
    others = sorted({g['end'] for g in games if g['chesso'] == 'D'} - {'draw ' + k for k in kinds})
    rows = [('anchor', 'chesso', 'draws') + tuple(kinds) + tuple(others)]
    for a in anchors:
        for colour, name in ((0, 'white'), (1, 'black')):
            mine = [g for g in games if g['anchor'] == a and g['colour'] == colour and g['chesso'] == 'D']
            rows.append((a, name, len(mine)) + tuple(sum(1 for g in mine if g['end'] == 'draw ' + k) for k in kinds)
                        + tuple(sum(1 for g in mine if g['end'] == o) for o in others))
    out += table(rows)
    ends = {}
    for g in games:
        ends[g['end']] = ends.get(g['end'], 0) + 1
    out.append('what ended each game, as fastchess wrote it: ' + ', '.join('%s %d' % kv for kv in sorted(ends.items())))

    out.append('')
    out.append('=== pairs: chesso\'s points from the two games of a book line (0 to 2) ===')
    rows = [('anchor', 'pairs', '0', '0.5', '1', '1.5', '2', 'lost with both colours')]
    for a in anchors:
        mine = [p for p in pairs if p['anchor'] == a]
        rows.append((a, len(mine)) + tuple(sum(1 for p in mine if p['points'] == v) for v in (0, 0.5, 1, 1.5, 2))
                    + (sum(1 for p in mine if p['points'] == 0),))
    out += table(rows)
    lost_both = [p for p in pairs if p['points'] == 0]
    out.append('BOOK LINES LOST WITH BOTH COLOURS: %d pairs, %d distinct lines (U6: over 2000 stops for the '
               'coordinator)' % (len(lost_both), len({p['book_line'] for p in lost_both})))

    out.append('')
    out.append('=== book lines ===')
    lines = [p['book_line'] for p in pairs]
    plies = sorted({g['book_plies'] for g in games})
    out.append('pairs %d, distinct book lines %d, lines played in more than one pair %d; book plies per game %s'
               % (len(pairs), len(set(lines)), sum(1 for l in set(lines) if lines.count(l) > 1), plies))
    if beside is not None:
        other_lines = {p['book_line'] for p in beside['pairs']}
        common = set(lines) & other_lines
        same_round = sum(1 for p in pairs
                         if any(q['round'] == p['round'] and q['book_line'] == p['book_line'] and
                                q['anchor'] == p['anchor'] for q in beside['by_round'].get(p['round'], [])))
        out.append('beside %s: its distinct lines %d, lines in both frames %d, pairs with the same line, anchor and '
                   'Round in both %d of %d' % (beside['path'], len(other_lines), len(common), same_round, len(pairs)))

    out.append('')
    out.append('=== the sample\'s populations, method (a) ===')
    rows = [('anchor', 'losses as white', 'as black', 'draws screened in', 'screened out', 'wins')]
    for a in anchors:
        mine = [g for g in games if g['anchor'] == a]
        rows.append((a, sum(1 for g in mine if g['chesso'] == 'L' and g['colour'] == 0),
                     sum(1 for g in mine if g['chesso'] == 'L' and g['colour'] == 1),
                     sum(1 for g in mine if g['chesso'] == 'D' and g['screen'] >= 0),
                     sum(1 for g in mine if g['chesso'] == 'D' and g['screen'] < 0),
                     sum(1 for g in mine if g['chesso'] == 'W')))
    out += table(rows)
    for stratum, keep in (('losses', lambda g: g['chesso'] == 'L'), ('draws', lambda g: g['chesso'] == 'D'),
                          ('wins', lambda g: g['chesso'] == 'W')):
        mine = [g for g in games if keep(g)]
        if mine:
            scored = [g['plies'] - g['first_own_ply'] + 1 for g in mine if g['first_own_ply'] >= 0]
            out.append('%-6s %5d games, positions from chesso\'s first move after the book to the end: mean %.1f, '
                       'total %d' % (stratum, len(mine), statistics.mean(scored), sum(scored)))

    out.append('')
    out.append('=== the clock, reconstructed (base %d ms, increment %d ms) ===' % base_inc)
    low = [(after, g['idx'], ply) for g in games for ply, before, after in g['clocks'][g['colour']]]
    short = [(before, g['idx'], ply) for g in games for ply, before, _ in g['clocks'][g['colour']]
             if before < base_ms // 10]
    out.append('chesso moves %d; lowest clock after a move %d ms (game %d, ply %d); moves begun under a tenth of the '
               'base %d, in %d games' % (len(low), *min(low), len(short), len({i for _, i, _ in short})))
    return out


def provenance(method, sha, frame):
    """The header lines every S379 file carries (RP4): the method commit, the writing script's sha256, the PGN's."""
    return '# method %s\n# script %s %s\n# pgn %s\n# frame %s\n' % (method, os.path.basename(__file__), SCRIPT_SHA,
                                                                     sha, frame)


def write_games(path, games, chesso, tc, sha, method='', frame=''):
    fields = ['idx', 'round', 'anchor', 'colour', 'chesso', 'termination', 'end', 'plies', 'book_plies',
              'first_own_ply', 'screen', 'eco', 'chesso_min_ms', 'overrun_ms', 'book_line']
    with open(path, 'w', encoding='utf-8') as fh:
        fh.write(NOT_TRAINING + '\n')
        fh.write(provenance(method, sha, frame))
        fh.write('# chesso %s, control %s, pgn sha256 %s\n' % (chesso, tc, sha))
        fh.write('\t'.join(fields) + '\n')
        for g in games:
            row = dict(g, colour='w' if g['colour'] == 0 else 'b')
            fh.write('\t'.join('' if row[f] is None else str(row[f]) for f in fields) + '\n')


def write_pairs(path, pairs, chesso, tc, sha, method='', frame=''):
    fields = ['round', 'anchor', 'points', 'white_idx', 'black_idx', 'book_line']
    with open(path, 'w', encoding='utf-8') as fh:
        fh.write(NOT_TRAINING + '\n')
        fh.write(provenance(method, sha, frame))
        fh.write('# chesso %s, control %s, pgn sha256 %s\n' % (chesso, tc, sha))
        fh.write('\t'.join(fields) + '\n')
        for p in pairs:
            fh.write('\t'.join(str(p[f]) for f in fields) + '\n')


def read_tsv(path):
    """A file this script wrote, as a list of dicts; '#' lines skipped."""
    with open(path, encoding='utf-8') as fh:
        lines = [l.rstrip('\n') for l in fh if not l.startswith('#')]
    head = lines[0].split('\t')
    return [dict(zip(head, l.split('\t'))) for l in lines[1:]]


def method_text(text):
    """The method as committed: from the line opening "## Method" to the end of the rulings section (the next
    level-two heading after METHOD_MARK, or the end of the file). None when either end is missing."""
    lines = text.splitlines()
    starts = [i for i, l in enumerate(lines) if l.startswith('## Method')]
    marks = [i for i, l in enumerate(lines) if l.strip() == METHOD_MARK]
    if not starts or len(marks) != 1 or marks[0] < starts[0]:
        return None
    end = next((i for i in range(marks[0] + 1, len(lines)) if lines[i].startswith('## ')), len(lines))
    # Trailing blank lines are not method: a section appended after it starts with one.
    return '\n'.join(lines[starts[0]:end]).rstrip()


F_HEADING = '## Rule (f) additions'


def f_text(text):
    """The rule (f) section (N1): from its heading to the next level-two heading or the end; None without one."""
    lines = text.splitlines()
    starts = [i for i, l in enumerate(lines) if l.strip() == F_HEADING]
    if len(starts) != 1:
        return None
    end = next((i for i in range(starts[0] + 1, len(lines)) if lines[i].startswith('## ')), len(lines))
    return '\n'.join(lines[starts[0]:end]).rstrip()


def _commit(sha, root, what):
    if not sha or not re.fullmatch(r'[0-9a-f]{7,40}', sha):
        raise Refused('give %s' % what)
    full = subprocess.run(['git', '-C', root, 'rev-parse', '--verify', '--quiet', sha + '^{commit}'],
                          capture_output=True, text=True)
    if full.returncode != 0:
        raise Refused('%s is not a commit of %s' % (sha, root))
    full = full.stdout.strip()
    if subprocess.run(['git', '-C', root, 'merge-base', '--is-ancestor', full, 'HEAD'],
                      capture_output=True).returncode != 0:
        raise Refused('commit %s is not an ancestor of HEAD' % full[:12])
    return full


def _step_at(full, root):
    for folder in ('plan_current', 'plan_todo', 'plan_done'):
        shown = subprocess.run(['git', '-C', root, 'show', '%s:adocs/%s/%s' % (full, folder, STEP_FILE)],
                               capture_output=True, text=True)
        if shown.returncode == 0:
            return shown.stdout
    raise Refused('commit %s holds no %s in plan_current/, plan_todo/ or plan_done/' % (full[:12], STEP_FILE))


def _step_here(root):
    here = [os.path.join(root, 'adocs', folder, STEP_FILE) for folder in ('plan_current', 'plan_todo', 'plan_done')]
    here = [path for path in here if os.path.exists(path)]
    if len(here) != 1:
        raise Refused('the working tree holds %d copies of %s' % (len(here), STEP_FILE))
    with open(here[0], encoding='utf-8') as fh:
        return here[0], fh.read()


F_FORMS = ('f-none:', 'f-category:')
F_LINES = F_FORMS + ('f-predicate:',)


def f_forms(section, lines=F_FORMS):
    """The decision lines a section holds, as lines that begin with them; text that only names them is none."""
    return {form for line in (section or '').splitlines() for form in lines if line.strip().startswith(form)}


def f_commit(sha, method_sha, root=ROOT):
    """(full sha, the (f) section) of the (f) commit, or Refused (N1, reviews 3 and 4). The (f) commit descends
    from the method commit and is an ancestor of HEAD; the decision is made exactly once on the way: neither the
    method commit nor any commit after it and before the (f) commit holds a decision line (`f-none:`, `f-category:`,
    `f-predicate:` at a line's start; the placeholder's wording may change); the (f) commit holds one form, `f-none:`
    or an addition; HEAD and the working tree hold the (f) commit's section; and the (f) commit's method text is the
    working tree's, so the method never changed."""
    full = _commit(sha, root, '--f-sha, the (f) commit')
    method = _commit(method_sha, root, 'the method commit')
    if full == method or subprocess.run(['git', '-C', root, 'merge-base', '--is-ancestor', method, full],
                                        capture_output=True).returncode != 0:
        raise Refused('commit %s does not come after the method commit %s' % (full[:12], method[:12]))
    if f_forms(f_text(_step_at(method, root)), F_LINES):
        raise Refused('the method commit %s already holds a rule (f) decision line' % method[:12])
    walk = subprocess.run(['git', '-C', root, 'rev-list', '--reverse', '--ancestry-path', '%s..%s' % (method, full)],
                          capture_output=True, text=True, check=True).stdout.split()
    for commit in walk[:-1]:
        if f_forms(f_text(_step_at(commit, root)), F_LINES):
            raise Refused('commit %s, before the (f) commit %s, already holds a rule (f) decision line: the decision '
                          'is made once' % (commit[:12], full[:12]))
    committed = _step_at(full, root)
    section = f_text(committed)
    if section is None or len(f_forms(section)) != 1:
        raise Refused('commit %s holds no rule (f) decision under %r: one `f-none:` line or one addition'
                      % (full[:12], F_HEADING))
    head = subprocess.run(['git', '-C', root, 'rev-parse', 'HEAD'], capture_output=True, text=True,
                          check=True).stdout.strip()
    if f_text(_step_at(head, root)) != section:
        raise Refused('HEAD\'s rule (f) section differs from the (f) commit %s\'s: the decision is made once'
                      % full[:12])
    path, here = _step_here(root)
    if f_text(here) != section:
        raise Refused('the rule (f) section in %s differs from commit %s\'s' % (path, full[:12]))
    if method_text(here) != method_text(committed):
        raise Refused('commit %s\'s method text differs from the working tree\'s' % full[:12])
    return full, section


def method_commit(sha, root=ROOT):
    """The full sha of the commit that carries S379's ruled method, or Refused (accept (1), RP4): a commit of this
    repository, an ancestor of HEAD, whose step file (plan_current/ first, where the coordinator moves the step
    with that commit, then plan_todo/) holds the ruled method, and whose method text is the working tree's to the
    byte, wherever the working tree's step file now lies."""
    full = _commit(sha, root, '--method-sha, the commit that carries the ruled method (accept (1))')
    committed = _step_at(full, root)
    if METHOD_MARK not in committed or method_text(committed) is None:
        raise Refused('commit %s holds %s without the ruled method (%r)' % (full[:12], STEP_FILE, METHOD_MARK))
    path, here = _step_here(root)
    if method_text(here) != method_text(committed):
        raise Refused('the method in %s differs from commit %s\'s' % (path, full[:12]))
    return full


def run(path, frame, beside_path=None, games_out=None, pairs_out=None, records=None, reading_dir=HERE, out=print,
        method_sha=None, root=ROOT):
    """The census of one frame. Returns the exit status: 0 printed, 1 refused or not reproduced."""
    records = RECORDS if records is None else records
    try:
        method = method_commit(method_sha, root)
        games, chesso, tc, base_inc, sha = load(path)
        pairs = pairs_of(games)
        beside = None
        if beside_path:
            other, _, _, _, _ = load(beside_path)
            by_round = {}
            for g in other:
                by_round.setdefault(g['round'], []).append(g)
            beside = {'path': beside_path, 'pairs': pairs_of(other),
                      'by_round': {r: [{'round': r, 'book_line': gs[0]['book_line'], 'anchor': gs[0]['anchor']}]
                                   for r, gs in by_round.items()}}
    except Refused as exc:
        out('REFUSED: %s' % exc)
        return 1
    out('S379 census, frame %s' % frame)
    out('method   %s' % method)
    out('pgn      %s' % path)
    out('sha256   %s' % sha)
    out('chesso   %s' % chesso)
    out('control  %s' % tc)
    out('')
    record = records.get(frame)
    if record is None:
        out('=== no S152 record to reproduce for frame %s ===' % frame)
    else:
        out('=== S152\'s records, reproduced first (accept (2)) ===')
        with open(os.path.join(reading_dir, record['reading']), encoding='utf-8') as fh:
            reading_text = fh.read()
        checks = reproduce(games, chesso, tc, record, reading_text)
        for label, got, want, ok in checks:
            out('%s  %s: %s' % ('ok  ' if ok else 'MISS', label, got if ok else '%r, record %r' % (got, want)))
        if not all(ok for _, _, _, ok in checks):
            out('RECORDS: NOT REPRODUCED -- nothing new is printed')
            return 1
        out('RECORDS: REPRODUCED')
    for line in census(games, chesso, tc, base_inc, pairs, beside):
        out(line)
    if games_out:
        write_games(games_out, games, chesso, tc, sha, method, frame)
        out('games    %s' % games_out)
    if pairs_out:
        write_pairs(pairs_out, pairs, chesso, tc, sha, method, frame)
        out('pairs    %s' % pairs_out)
    return 0


#-------------------------------------------------------------------------------------------------- self-test

def planted_game(rnd, white, black, result, termination, plies, reason, tc='10+0.2'):
    """A fastchess-shaped game from planted plies: each (san, comment-or-None). Labels only; no chess in it."""
    head = ['[Event "Fastchess Tournament"]', '[Site "?"]', '[Date "2026.12.03"]', '[Round "%s"]' % rnd,
            '[White "%s"]' % white, '[Black "%s"]' % black, '[Result "%s"]' % result,
            '[PlyCount "%d"]' % len(plies), '[Termination "%s"]' % termination, '[TimeControl "%s"]' % tc,
            '[ECO "A00"]', '[Opening "planted"]']
    body = []
    for i, (san, comment) in enumerate(plies):
        if i == len(plies) - 1 and reason:
            comment = (comment + ', ' + reason) if comment else reason
        body.append(('%d. ' % (i // 2 + 1) if i % 2 == 0 else '') + san + (' {%s}' % comment if comment else ''))
    body.append(result)
    return '\n'.join(head) + '\n\n' + ' '.join(body) + '\n\n'


BOOK = [('a3', 'book'), ('a6', 'book'), ('b3', 'book'), ('b6', 'book')]
BOOK2 = [('c3', 'book'), ('c6', 'book'), ('d3', 'book'), ('d6', 'book')]


def engine_plies(scores, ms=100, depth=10):
    """Planted engine plies after the book; `scores` are the movers' own scores as fastchess prints them."""
    return [('Nf3' if i % 2 == 0 else 'Nf6', '%s/%d %.3fs' % (s, depth, ms / 1000.0)) for i, s in enumerate(scores)]


def planted_frame():
    """Two anchors, four pairs each, every kind the census counts, and a forfeit by an anchor whose times overrun
    a 10 s clock by exactly 38 ms. C is chesso. Every result and reason is a planted label."""
    C, X, Y = 'chesso-test', 'Anchor X', 'Anchor Y'
    flat = ['+0.10'] * 6
    games = [
        # pair 1, X: chesso wins as white by adjudication, draws as black by repetition, screened in by chesso's
        # own +1.50 at three consecutive moves (its plies 5, 7, 9 as black: run starts at ply 5).
        planted_game(1, C, X, '1-0', 'adjudication', BOOK + engine_plies(flat), 'White wins by adjudication'),
        planted_game(1, X, C, '1/2-1/2', 'normal',
                     BOOK + engine_plies(['+0.10', '+1.50', '-1.00', '+1.60', '-1.00', '+M3']),
                     'Draw by 3-fold repetition'),
        # pair 2, X: chesso loses both, a book line lost with both colours.
        planted_game(2, C, X, '0-1', 'normal', BOOK2 + engine_plies(['-0.50', '+M2', '-M1', '+M1']), 'Black mates'),
        planted_game(2, X, C, '1-0', 'adjudication', BOOK2 + engine_plies(flat), 'White wins by adjudication'),
        # pair 3, X: a draw by fifty moves and a draw by adjudication screened in by the anchor's own -1.50 x3
        # (the anchor is black here: its plies 5, 7, 9).
        planted_game(3, C, X, '1/2-1/2', 'normal', BOOK + engine_plies(['+0.20', '-1.50', '+0.20', '-1.50', '+0.20',
                                                                         '-1.70']), 'Draw by fifty moves rule'),
        planted_game(3, X, C, '1/2-1/2', 'adjudication', BOOK + engine_plies(flat), 'Draw by adjudication'),
        # pair 4, X: a win as white, a draw by insufficient material as black; two screen hits only, not three.
        planted_game(4, C, X, '1-0', 'normal', BOOK2 + engine_plies(['+0.10', '-0.10', '+M1']), 'White mates'),
        planted_game(4, X, C, '1/2-1/2', 'normal', BOOK2 + engine_plies(['+0.10', '+1.50', '+0.10', '+1.50', '+0.10',
                                                                          '+0.00']),
                     'Draw by insufficient mating material'),
        # pair 5, Y: Y loses on time as white: its three moves take 3000 + 3000 + 4638 ms against 10000 + 3 x 200,
        # so its clock after the last is -38 ms; chesso's moves take 9800 ms of its 10000 at most.
        planted_game(5, Y, C, '0-1', 'time forfeit',
                     BOOK + [('e4', '+0.10/10 3.000s'), ('e5', '-0.10/10 9.800s'), ('d4', '+0.10/10 3.000s'),
                             ('d5', '-0.10/10 0.300s'), ('c4', '+0.10/10 4.638s')],
                     'White loses on time (38ms overrun)'),
        planted_game(5, C, Y, '1/2-1/2', 'normal', BOOK + engine_plies(flat), 'Draw by stalemate'),
        # pair 6, Y: a loss as white, a win as black, both by adjudication.
        planted_game(6, C, Y, '0-1', 'adjudication', BOOK2 + engine_plies(flat), 'Black wins by adjudication'),
        planted_game(6, Y, C, '0-1', 'adjudication', BOOK2 + engine_plies(flat), 'Black wins by adjudication'),
        # pairs 7 and 8, Y: a win and a loss by adjudication, two adjudicated draws; Y then has X's eight games.
        planted_game(7, C, Y, '1-0', 'adjudication', BOOK + engine_plies(flat), 'White wins by adjudication'),
        planted_game(7, Y, C, '1-0', 'adjudication', BOOK + engine_plies(flat), 'White wins by adjudication'),
        planted_game(8, C, Y, '1/2-1/2', 'adjudication', BOOK2 + engine_plies(flat), 'Draw by adjudication'),
        planted_game(8, Y, C, '1/2-1/2', 'adjudication', BOOK2 + engine_plies(flat), 'Draw by adjudication'),
    ]
    record = {
        'tc': '10+0.2', 'games': 16, 'per_pairing': 8,
        'terminations': {'adjudication': 9, 'normal': 6, 'time forfeit': 1},
        'draws': 7, 'wdl': {X: (2, 4, 2)}, 'forfeits': {Y: 1},
        'reading': 'planted_reading.txt', 'section': '=== as solved',
    }
    # X: W 2 D 4 L 2 -> 50.0 %; Y: W 3 D 3 L 2 -> 56.25 %, which '%.1f' prints as 56.2 (no such tie exists at
    # 668 games: 100 k / 1336 has a fifth in the second decimal only for k a multiple of 167).
    reading = ('=== as solved, planted ===\nanchor  list games score\nAnchor X  X  3000  10  8  50.0% 3000.0\n'
               'Anchor Y  Y  3000  10  8  56.2% 3000.0\n\n')
    return ''.join(games), record, reading


PLANTED_STEP = 'id: S379\n\n## Method, fixed before any game is opened\n\nplanted method\n\n'
PLANTED_F = ('\n' + F_HEADING + '\n\nNone yet. Rule (f) writes here once: one `f-category:` line and one '
             '`f-predicate:` line, or one `f-none:` line.\n')


def planted_method_repo(path, with_mark):
    """A throwaway git repository whose one commit holds S379's step file in plan_current/, with or without the
    ruled method's mark. For the self-tests of the scripts that open a frame; nothing leaves the directory."""
    os.makedirs(os.path.join(path, 'adocs', 'plan_current'))
    with open(os.path.join(path, 'adocs', 'plan_current', STEP_FILE), 'w', encoding='utf-8') as fh:
        fh.write(PLANTED_STEP + (METHOD_MARK + '\n\n- planted ruling\n' + PLANTED_F if with_mark else ''))
    git = planted_git(path)
    for args in (['init', '-q'], ['add', '-A'], ['commit', '-q', '-m', 'planted']):
        subprocess.run(git + args, check=True, capture_output=True)
    return path, subprocess.run(git + ['rev-parse', 'HEAD'], check=True, capture_output=True,
                                text=True).stdout.strip()


def _refusal(call):
    try:
        call()
    except Refused as exc:
        return str(exc)
    return None


def planted_f(path, body, message='rule f'):
    """Rewrites the planted step file's (f) section to `body` and commits it; the new commit's sha."""
    step = os.path.join(path, 'adocs', 'plan_current', STEP_FILE)
    with open(step, encoding='utf-8') as fh:
        text = fh.read()
    start = text.index(F_HEADING)
    with open(step, 'w', encoding='utf-8') as fh:
        fh.write(text[:start] + F_HEADING + '\n\n' + body.strip('\n') + '\n')
    git = planted_git(path)
    subprocess.run(git + ['commit', '-q', '-am', message], check=True, capture_output=True)
    return subprocess.run(git + ['rev-parse', 'HEAD'], check=True, capture_output=True, text=True).stdout.strip()


def planted_git(path):
    return ['git', '-C', path, '-c', 'user.name=s379-self-test', '-c', 'user.email=s379@self-test.invalid',
            '-c', 'commit.gpgsign=false', '-c', 'init.defaultBranch=main']


def self_test():
    # The caller's repository stays out (S418): every variable git lists as naming a
    # repository is cleared before the self-test runs git. DEV_MANUAL.md, "Test".
    for name in subprocess.run(['git', 'rev-parse', '--local-env-vars'], check=True,
                               stdout=subprocess.PIPE, text=True).stdout.split():
        os.environ.pop(name, None)
    # And none of the caller's git configuration (S420): no global and no system file, for
    # git here and in every program the self-test starts. DEV_MANUAL.md, "Test".
    os.environ.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM='1')
    failures = []

    def expect(what, got, want):
        ok = got == want
        print('%s  %s: got %r%s' % ('ok  ' if ok else 'FAIL', what, got, '' if ok else ', want %r' % (want,)))
        if not ok:
            failures.append(what)

    tmp = tempfile.mkdtemp(prefix='s379-census.')
    try:
        # 0. The method gate, accept (1), on planted repositories: a commit carrying the ruled method passes and
        #    prints its full sha; no sha, a sha that is no commit, and a commit whose step file lacks the ruled
        #    method are refused before any game is read.
        repo, sha = planted_method_repo(os.path.join(tmp, 'repo'), with_mark=True)
        M = {'method_sha': sha, 'root': repo}
        bare, bare_sha = planted_method_repo(os.path.join(tmp, 'bare'), with_mark=False)
        expect('the method commit is found', method_commit(sha[:9], repo), sha)
        expect('a section after the rulings is outside the method',
               method_text(PLANTED_STEP + METHOD_MARK + '\n- r\n## Done\nlater text\n').endswith('- r'), True)
        # A commit on a side branch, not an ancestor of HEAD; and the working tree's method edited after the
        # commit. Each is refused; restored, the commit passes again.
        git = planted_git(repo)
        branch = subprocess.run(git + ['rev-parse', '--abbrev-ref', 'HEAD'], capture_output=True,
                                text=True).stdout.strip()
        step = os.path.join(repo, 'adocs', 'plan_current', STEP_FILE)
        subprocess.run(git + ['checkout', '-q', '-b', 'side'], check=True, capture_output=True)
        with open(step, 'a', encoding='utf-8') as fh:
            fh.write('- a ruling on the side branch\n')
        subprocess.run(git + ['commit', '-q', '-am', 'side'], check=True, capture_output=True)
        side_sha = subprocess.run(git + ['rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
        subprocess.run(git + ['checkout', '-q', branch], check=True, capture_output=True)
        with open(step, encoding='utf-8') as fh:
            committed_text = fh.read()

        def edited():
            with open(step, 'w', encoding='utf-8') as fh:
                fh.write(committed_text.replace(F_HEADING, '- a ruling never committed\n' + F_HEADING))
            try:
                return method_commit(sha, repo)
            finally:
                with open(step, 'w', encoding='utf-8') as fh:
                    fh.write(committed_text)

        expect('method_text: from "## Method" to the end of the rulings section',
               [method_text(committed_text).splitlines()[i] for i in (0, 4, -1)],
               ['## Method, fixed before any game is opened', METHOD_MARK, '- planted ruling'])
        for what, call in (('no sha', lambda: method_commit(None, repo)),
                           ('not a commit', lambda: method_commit('0123456789abcdef', repo)),
                           ('a step file without the ruled method', lambda: method_commit(bare_sha, bare)),
                           ('a commit that is not an ancestor of HEAD', lambda: method_commit(side_sha, repo)),
                           ('the working tree\'s method differs from the commit\'s', edited)):
            try:
                call()
                expect('refused: %s' % what, 'passed', 'Refused')
            except Refused:
                expect('refused: %s' % what, 'Refused', 'Refused')

        # N1, review 3: rule (f)'s decision in its own section, committed once on top. The method commit still
        # passes, because the section lies outside the method text; the (f) commit passes; each refusal is seen.
        f_sha = planted_f(repo, 'f-category: X planted\nf-predicate: md_cost >= 400')
        expect('N1: the method commit passes after (f), its text untouched', method_commit(sha, repo), sha)
        got = f_commit(f_sha[:10], sha, repo)
        expect('N1: the (f) commit passes and its section is read', (got[0], got[1].splitlines()[2]),
               (f_sha, 'f-category: X planted'))
        step_path = os.path.join(repo, 'adocs', 'plan_current', STEP_FILE)
        with open(step_path, encoding='utf-8') as fh:
            with_f = fh.read()

        def f_edited():
            with open(step_path, 'a', encoding='utf-8') as fh:
                fh.write('f-predicate: md_cost >= 1\n')
            try:
                return f_commit(f_sha, sha, repo)
            finally:
                with open(step_path, 'w', encoding='utf-8') as fh:
                    fh.write(with_f)
        for what, call in (('the method commit itself as the (f) commit', lambda: f_commit(sha, sha, repo)),
                           ('the working tree\'s (f) section differs', f_edited)):
            try:
                call()
                expect('N1: refused, %s' % what, 'passed', 'Refused')
            except Refused:
                expect('N1: refused, %s' % what, 'Refused', 'Refused')
        # Review 3: the decision is made once. A second change after the (f) commit makes HEAD differ from it; the
        # second commit given as the (f) commit is refused by the walk, because a decision line came before it.
        twice = planted_f(repo, 'f-none: planted, after an addition', 'rule f again')
        for what, call in (('HEAD\'s section differs from the (f) commit\'s', lambda: f_commit(f_sha, sha, repo)),
                           ('a section changed twice, the second change given as the (f) commit',
                            lambda: f_commit(twice, sha, repo))):
            try:
                call()
                expect('review 3: refused, %s' % what, 'passed', 'Refused')
            except Refused as exc:
                expect('review 3: refused, %s' % what, 'is made once' in str(exc), True)

        # Review 4: a re-wrapped placeholder between the method commit and the (f) commit passes; a decision line
        # there, even an `f-predicate:` alone, is still refused. A third planted repository, from its method commit.
        repo3, sha3 = planted_method_repo(os.path.join(tmp, 'repo3'), with_mark=True)
        planted_f(repo3, 'None yet. The placeholder, re-wrapped; it names `f-none:` and `f-category:` only in passing.',
                  'placeholder re-wrapped')
        decided = planted_f(repo3, 'f-none: planted', 'the decision')
        expect('review 4: a re-wrapped placeholder before the (f) commit passes, refused for nothing',
               _refusal(lambda: f_commit(decided, sha3, repo3)), None)
        repo4, sha4 = planted_method_repo(os.path.join(tmp, 'repo4'), with_mark=True)
        planted_f(repo4, 'None yet.\nf-predicate: md_cost >= 400', 'an early decision line')
        decided4 = planted_f(repo4, 'f-none: planted', 'the decision')
        expect('review 4: an early decision line before the (f) commit is still refused',
               'already holds a rule (f) decision line' in (_refusal(lambda: f_commit(decided4, sha4, repo4)) or ''),
               True)

        text, record, reading = planted_frame()
        pgn = os.path.join(tmp, 'games.pgn')
        with open(pgn, 'w', encoding='utf-8') as fh:
            fh.write(text)
        with open(os.path.join(tmp, 'planted_reading.txt'), 'w', encoding='utf-8') as fh:
            fh.write(reading)

        # 1. The planted frame read back.
        games, chesso, tc, base_inc, _ = load(pgn)
        expect('chesso is the one name in every game', chesso, 'chesso-test')
        expect('control', (tc, base_inc), ('10+0.2', (10000, 200)))
        expect('results', ''.join(g['chesso'] for g in games), 'WDLLDDWDWDLWWLDD')
        expect('ends', [g['end'] for g in games],
               ['adjudication', 'draw threefold', 'mate', 'adjudication', 'draw fifty', 'draw adjudication', 'mate',
                'draw insufficient', 'time forfeit', 'draw stalemate', 'adjudication', 'adjudication', 'adjudication',
                'adjudication', 'draw adjudication', 'draw adjudication'])
        expect('screen: chesso +1.50 x3 from ply 5, the anchor -1.50 x3 from ply 5, two hits only none',
               [g['screen'] for g in games], [-1, 5, -1, -1, 5, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1])
        expect('mate score parsed as signed n and clamped', (games[1]['moves'][9][1]['mate'],
                                                             games[1]['moves'][9][1]['cp']), (3, 1000))
        expect('a reason after the time is not a score', games[0]['moves'][-1][1]['ms'], 100)
        forfeit = games[8]
        expect('the forfeit: Y\'s last move, clock it starts on and after', forfeit['clocks'][0][-1], (8, 4600, -38))
        expect('the forfeit: chesso\'s lowest clock, 10000 + 200 - 9800 + 200 - 300', forfeit['chesso_min_ms'], 300)
        expect('fastchess\'s overrun read', forfeit['overrun_ms'], 38)
        pairs = pairs_of(games)
        expect('pair points by round', [(p['round'], p['points']) for p in pairs],
               [('1', 1.5), ('2', 0.0), ('3', 1.0), ('4', 1.5), ('5', 1.5), ('6', 1.0), ('7', 1.0), ('8', 1.0)])

        # 2. The census reproduces the planted record and then prints.
        lines = []
        status = run(pgn, 'A', games_out=os.path.join(tmp, 'g.tsv'), pairs_out=os.path.join(tmp, 'p.tsv'),
                     records={'A': record}, reading_dir=tmp, out=lines.append, **M)
        whole = '\n'.join(lines)
        expect('planted record reproduced, exit 0', status, 0)
        expect('RECORDS: REPRODUCED printed', 'RECORDS: REPRODUCED' in whole, True)
        expect('no MISS line', 'MISS' in whole, False)
        expect('the forfeit check names -38 ms beside fastchess\'s 38', 'reconstructed -38 ms, fastchess overrun 38 ms'
               in whole, True)
        expect('book lines lost with both colours: one pair', 'BOOK LINES LOST WITH BOTH COLOURS: 1 pairs, 1 distinct'
               in whole, True)
        expect('the per-anchor table follows the records', whole.index('RECORDS: REPRODUCED')
               < whole.index('=== per anchor and colour'), True)
        rows = read_tsv(os.path.join(tmp, 'g.tsv'))
        expect('games.tsv: 16 rows, screen column', (len(rows), [r['screen'] for r in rows][:2]), (16, ['-1', '5']))
        with open(os.path.join(tmp, 'g.tsv'), encoding='utf-8') as fh:
            expect('games.tsv says it is never a training input', 'never a training' in fh.readline(), True)
        expect('pairs.tsv points', [r['points'] for r in read_tsv(os.path.join(tmp, 'p.tsv'))],
               ['1.5', '0.0', '1.0', '1.5', '1.5', '1.0', '1.0', '1.0'])

        # 3. One record off by one: not reproduced, exit 1, nothing new printed.
        for key, wrong in (('draws', 8), ('terminations', {'adjudication': 10, 'normal': 5, 'time forfeit': 1}),
                           ('wdl', {'Anchor X': (2, 5, 1)}), ('forfeits', {'Anchor X': 1})):
            lines = []
            status = run(pgn, 'A', records={'A': dict(record, **{key: wrong})}, reading_dir=tmp, out=lines.append, **M)
            whole = '\n'.join(lines)
            expect('record %s off: exit 1, nothing new' % key,
                   (status, 'NOT REPRODUCED' in whole, '=== per anchor' in whole), (1, True, False))
        lines = []
        bad_reading = reading.replace('56.2%', '56.3%')
        with open(os.path.join(tmp, 'planted_reading.txt'), 'w', encoding='utf-8') as fh:
            fh.write(bad_reading)
        status = run(pgn, 'A', records={'A': record}, reading_dir=tmp, out=lines.append, **M)
        expect('a reading score off by 0.1: exit 1', (status, '=== per anchor' in '\n'.join(lines)), (1, False))
        with open(os.path.join(tmp, 'planted_reading.txt'), 'w', encoding='utf-8') as fh:
            fh.write(reading)

        # 4. A chesso clock below zero is a miss: chesso's 9.800 s move made 10.300 s, 100 ms over 10000 + 200, and
        #    its next move, 300 ms on 200 more, leaves -200.
        slow = text.replace('e5 {-0.10/10 9.800s}', 'e5 {-0.10/10 10.300s}')
        with open(os.path.join(tmp, 'slow.pgn'), 'w', encoding='utf-8') as fh:
            fh.write(slow)
        lines = []
        status = run(os.path.join(tmp, 'slow.pgn'), 'A', records={'A': record}, reading_dir=tmp, out=lines.append, **M)
        whole = '\n'.join(lines)
        expect('chesso below zero: exit 1 and the miss names -200 ms',
               (status, 'lowest reconstructed clock, -200 ms' in whole), (1, True))

        # 5. Refusals, each naming what it refused.
        cases = [
            ('a non-book ply without a time', text.replace('d5 {-0.10/10 0.300s}', 'd5'),
             'ply 7 (d5) is not a book ply and carries no time'),
            ('PlyCount against the plies', text.replace('[PlyCount "9"]', '[PlyCount "10"]', 1), 'PlyCount 10'),
            ('a Round with one game', text.replace('[Round "6"]', '[Round "7"]', 1), 'not one pair'),
            ('two controls', text.replace('[TimeControl "10+0.2"]', '[TimeControl "30+0.6"]', 1),
             'more than one TimeControl'),
            ('no name in every game', text.replace('chesso-test', 'chesso-other', 1), 'no single name'),
            ('an unfinished game', text.replace('[Result "1-0"]', '[Result "*"]', 1), "result '*'"),
        ]
        for what, bad, needle in cases:
            path = os.path.join(tmp, 'bad.pgn')
            with open(path, 'w', encoding='utf-8') as fh:
                fh.write(bad)
            lines = []
            status = run(path, 'C', out=lines.append, **M)
            expect('refused: %s' % what, (status, any('REFUSED' in l and needle in l for l in lines)), (1, True))

        # 6. Frame C has no record: it says so and prints.
        lines = []
        expect('frame C prints with no record', run(pgn, 'C', out=lines.append, **M), 0)
        expect('the head names the method commit', 'method   %s' % sha in lines, True)
        expect('frame C says it has no record', 'no S152 record to reproduce for frame C' in '\n'.join(lines), True)
        lines = []
        expect('a frame is not opened without the method sha', run(pgn, 'C', out=lines.append), 1)
        # Review 2, 13: a missing PGN and a missing reading file end with the marker, not a traceback.
        for what, kw in (('a missing PGN', dict(pgn=os.path.join(tmp, 'absent.pgn'))),
                         ('a missing reading file', dict(pgn=pgn, records={'A': dict(record, reading='absent.txt')},
                                                         reading_dir=tmp))):
            echoed = []
            status = census_cli('A', sha, base=os.path.join(tmp, 'out'), root=repo, echo=echoed.append, **kw)
            expect('%s ends with S379-CENSUS-FAILED' % what, (status, echoed[-1].split(':')[0]),
                   (1, 'S379-CENSUS-FAILED'))
        echoed = []
        expect('the census command path, planted', census_cli('A', sha, base=os.path.join(tmp, 'out'), pgn=pgn,
                                                             records={'A': record}, reading_dir=tmp, root=repo,
                                                             echo=echoed.append), 0)
        expect('it ends S379-CENSUS-DONE and writes census.txt', (echoed[-1], os.path.exists(os.path.join(
            tmp, 'out', 'A', 'census.txt'))), ('S379-CENSUS-DONE', True))
        expect('and says why, before reading a game', (any('give --method-sha' in l for l in lines),
                                                        any('chesso' in l for l in lines)), (True, False))

        # 6b. A move fastchess records with no score. Frame A, game 50 (chesso-0178dd8 against FabChess v1.16 BMI2,
        #     round 26), as `games.pgn` holds it:
        #       15. Qd6+ {+1.65/15 0.296s} Kg8 {/0 0.000s} 16. Nd1 {+2.48/15 0.506s}
        #     Kg8 was the only legal move there (python-chess's count); FabChess and Nawito answer such a move with
        #     no score, and fastchess writes the empty score, depth 0 and the time it took. 310 such plies in frame A
        #     and 639 in frame B, all of those two anchors', none of chesso's. The time is real and the clock takes
        #     it; there is no score, so the move holds no screen run.
        expect('a move with no score: its depth and time read, no score', parse_comment('/0 0.000s'),
               {'book': False, 'cp': None, 'mate': None, 'depth': 0, 'ms': 0, 'reason': None})
        expect('a move with no score and a time of 2 ms', parse_comment('/0 0.002s')['ms'], 2)
        noscore = planted_game(1, 'chesso-test', 'Anchor X', '1/2-1/2', 'normal',
                               BOOK + [('Nf3', '+0.10/10 0.100s'), ('Nf6', '-1.50/10 0.100s'),
                                       ('Nc3', '+0.10/10 0.100s'), ('Nc6', '/0 0.000s'),
                                       ('Nb1', '+0.10/10 0.100s'), ('Nb8', '-1.50/10 0.100s'),
                                       ('Nf3', '+0.10/10 0.100s'), ('Nf6', '-1.60/10 0.100s')],
                               'Draw by 3-fold repetition')
        headers, body = split_pgn(noscore)[0]
        try:
            g = read_game(0, headers, body)
            expect('the game is read; the anchor\'s clock takes 0 ms at the scoreless ply',
                   [(ply, before, after) for ply, before, after in g['clocks'][1]][:2],
                   [(5, 10200, 10100), (7, 10300, 10300)])
            expect('the scoreless ply breaks the anchor\'s screen run (-1.50, none, -1.50, -1.60)',
                   screen_ply(g, 0), -1)
        except Refused as exc:
            expect('the game is read', 'Refused: %s' % exc, 'read')

        # 7. The clock on a committed record of another step, not a frame (the coordinator's yes, 2026-12-03):
        #    S088's three forfeits. GOLDEN: 1118, 149 and 1309 ms are fastchess's own overruns as the PGN prints
        #    them; re-derived by
        #      grep -o 'loses on time ([0-9]*ms overrun)' adocs/data/S088_rated_c12_INVALID.pgn
        s088 = os.path.join(HERE, 'S088_rated_c12_INVALID.pgn')
        with open(s088, encoding='utf-8') as fh:
            raw = split_pgn(fh.read())
        found = []
        for i, (h, body) in enumerate(raw):
            if h.get('Termination') != 'time forfeit':
                continue
            g = read_game(i, h, body)
            lost = 0 if g['result'] == '0-1' else 1
            ply, _, after = g['clocks'][lost][-1]
            found.append((-after, g['overrun_ms'], ply == g['plies'] - 1))
        expect('S088: reconstructed overrun, fastchess\'s, at the last ply', sorted(found),
               sorted([(1118, 1118, True), (149, 149, True), (1309, 1309, True)]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    print('%d failure(s)' % len(failures))
    return 1 if failures else 0


def main():
    p = marked_parser('S379-CENSUS-FAILED')(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--frame', choices=sorted(FRAME_PGN))
    p.add_argument('--method-sha', help='the commit carrying the ruled method; required to open a frame')
    p.add_argument('--self-test', action='store_true')
    args = p.parse_args()
    if args.self_test:
        return self_test()
    if not args.frame:
        p.error('give --frame A|B|C and --method-sha, or --self-test')
    return census_cli(args.frame, args.method_sha)


def census_cli(frame, method_sha, base=None, pgn=None, beside=None, records=None, reading_dir=HERE, root=ROOT,
               echo=print):
    """The census as the command line runs it: every path from the frame (RP5), B read beside A for the book lines,
    the output to `census.txt` too, and the marker as the last line whatever ended it (RP13, review 2)."""
    out_dir = frame_dir(frame, base)
    os.makedirs(out_dir, exist_ok=True)
    if beside is None and frame in BESIDE:
        beside = frame_pgn(BESIDE[frame], root)
    with open(os.path.join(out_dir, 'census.txt'), 'w', encoding='utf-8') as log:
        def out(line):
            echo(line)
            log.write(line + '\n')
        try:
            status = run(pgn or frame_pgn(frame, root), frame, beside, os.path.join(out_dir, 'games.tsv'),
                         os.path.join(out_dir, 'pairs.tsv'), records=records, reading_dir=reading_dir, out=out,
                         method_sha=method_sha, root=root)
        except Exception as exc:  # noqa: BLE001 -- the marker is the census's last line whatever ended it
            out('S379-CENSUS-FAILED: %s: %s' % (type(exc).__name__, exc))
            return 1
        out('S379-CENSUS-DONE' if status == 0 else 'S379-CENSUS-FAILED: see the lines above')
    return status


if __name__ == '__main__':
    sys.exit(main())
