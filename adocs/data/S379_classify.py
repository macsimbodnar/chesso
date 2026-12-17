#!/usr/bin/env python3
"""S379's classifier and reading: the decisive move by rule, the classes by precedence, the reading, no engine.

    PY=~/.venv/chess/bin/python
    $PY -I adocs/data/S379_classify.py events --frame A
    $PY -I adocs/data/S379_classify.py read   --frame A [--f-sha FSHA]
    $PY -I adocs/data/S379_classify.py f-dry  --frame A
    $PY -I adocs/data/S379_classify.py side
    python3 -I adocs/data/S379_classify.py --self-test [CHESS_PYTHON]

Written 2026-12-03 for S379 (`S379_where_the_gauntlet_games_are_lost.md`, method (d) to (h)), before any game of a
frame was opened, and tested on planted records only: every value in the self-test is a planted label.

It reads the files `S379_census.py` and `S379_oracle.py` wrote under `.tuning/s379/<frame>/`, by their fixed names
(RP5), and nothing else: no engine, no PGN. Every raw file's header must name one method commit, the census's PGN,
the ruled node count and the tablebase, and each game must start where the sample says (RP7).

`events` finds each event's window and decisive move at 1000000 nodes and writes `confirm.tsv`, the positions the
confirmation asks again at 10000000 (W1, W2; not those the tablebase or the rules value, U8, W3). `read` classes
every event by (e)'s precedence H, B, R, U, T, K, M, S, V, L, O, prints the flag matrix whole, the control's
per-game indicators against the sampled losses' and against the screened-in draws' (U1, RP15) with Wilson 95 %
intervals on Kish's effective n and Newcombe's hybrid score interval for each difference (U2), the destinations of
(g), and (h)'s WHEN, HOW and AGAINST WHOM; it writes `events.tsv` and `reading.txt`. With `--f-sha`, rule (f)'s
decision, from its one committed section outside the method text, is applied -- `f-none:`, or a category above O
that must hold on 10 of frame A's events classed O, audit events excluded, and goes to (ii) by count -- and the
outputs name both commits
(N1, review 3). Frames B and C are read only with it; frame A first without it, then with it. `side` reads every
frame's `events.tsv` and prints them side by side, never pooled, only when every frame names one method commit and
one (f) commit. A game the two replays refused is dropped and its cell re-weighted (RP1); the reading names it.

v is from chesso's side throughout; the raw records hold it from the side to move. Chess statements here are the
oracle's (Stockfish at the stated nodes), the tablebase's, or python-chess's rules for a position with no move.
"""

import argparse
import importlib.util
import math
import os
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import traceback

# No __pycache__/ left by the suite (S418): the self-test re-runs this file
# under CHESSO_CHESS_PYTHON, without the -B ctest starts it with.
sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SKIP = 77


def _load(name, path):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


CENSUS = _load('S379_census', os.path.join(HERE, 'S379_census.py'))
EP = _load('error_profile', os.path.join(ROOT, 'tools', 'error_profile.py'))
ORACLE = _load('S379_oracle', os.path.join(HERE, 'S379_oracle.py'))
Refused = CENSUS.Refused
header_values = ORACLE.header_values
SCRIPT_SHA = CENSUS.file_sha256(os.path.abspath(__file__))


def provenance(method, pgn, frame):
    """The oracle's header lines (RP4) and this script's own sha256 beside them."""
    return ORACLE.provenance(method, pgn, frame) + ['script S379_classify.py %s' % SCRIPT_SHA]

# The method's thresholds, centipawns from chesso's side. (d) and (e).
LOSS_HIGH, LOSS_LOW = -100, -300        # P_h: v >= -100; P_l: v <= -300
DRAW_HIGH, DRAW_LOW = 200, 50           # P_w: v >= +200; P_d: v <= +50
ONE_ERROR = 150                         # m_d's cost for one error, and half the drop
CONFIRM_COST = 100                      # one error confirmed at 10M
COSTLY = 150                            # U1
S_GAP, S_FALL = 200, 150
V_GAP, V_RUN, V_BAND = 150, 4, 300
R_OWN = 100                             # (g)(i): R with chesso's own score this high at its last move
F_THRESHOLD = 10                        # (f): an addition holds on this many of frame A's O events
TB_PIECES = 5
MOVE_BANDS = [(9, 20, '9-20'), (21, 40, '21-40'), (41, 60, '41-60'), (61, 80, '61-80'), (81, 10 ** 6, 'over 80')]
PRECEDENCE = ['H', 'B', 'R', 'U', 'T', 'K', 'M', 'S', 'V', 'L', 'O']
CONTROL = ['T', 'K', 'M', 'S', 'V']
Z = 1.959963984540054
STAGE_FILE = re.compile(r'raw_(losses|draws|wins)(?:_(\d+)of(\d+))?\.tsv')
STAGE_STRATA = {'losses': ('loss',), 'draws': ('draw', 'audit'), 'wins': ('win',)}


#-------------------------------------------------------------------------------------------------- statistics

def wilson(p, n):
    """Wilson's 95 % score interval for a proportion p over n (n may be an effective, fractional n)."""
    if n <= 0:
        return 0.0, 1.0
    denom = 1 + Z * Z / n
    centre = (p + Z * Z / (2 * n)) / denom
    half = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / denom
    return max(0.0, centre - half), min(1.0, centre + half)


def weighted(flags, weights):
    """(weighted proportion, Kish's effective n, Wilson interval on it)."""
    total = sum(weights)
    if not weights or total == 0:
        return 0.0, 0.0, (0.0, 1.0)
    p = sum(w for f, w in zip(flags, weights) if f) / total
    n_eff = total * total / sum(w * w for w in weights)
    return p, n_eff, wilson(p, n_eff)


def newcombe(p1, ci1, p2, ci2):
    """Newcombe's hybrid score interval (1998, method 10) for p1 - p2 from each side's Wilson limits."""
    (l1, u1), (l2, u2) = ci1, ci2
    d = p1 - p2
    return d, d - math.sqrt((p1 - l1) ** 2 + (u2 - p2) ** 2), d + math.sqrt((u1 - p1) ** 2 + (p2 - l2) ** 2)


def route(d, lo):
    """(g)'s rule for S, V, K and T against the control (U2): phase three only when the lower end is above zero."""
    if lo > 0:
        return '(ii) phase three: the difference\'s interval is above zero'
    return '(iii) noise: the difference\'s interval reaches zero; the difference is %s zero' % (
        'above' if d > 0 else 'at or below')


#-------------------------------------------------------------------------------------------------- records

def num(text):
    return None if text in ('', None) else int(text)


class Game:
    """One sampled game's positions from its start to its final one, from chesso's side."""

    def __init__(self, row, census_row, records, weight):
        self.row, self.census = row, census_row
        self.idx = int(row['idx'])
        self.stratum = row['stratum']
        self.colour = row['colour']
        self.anchor = row['anchor']
        self.weight = weight
        recs = sorted(records, key=lambda r: int(r['ply']))
        self.start = int(recs[0]['ply'])
        self.final = int(recs[-1]['ply'])
        if [int(r['ply']) for r in recs] != list(range(self.start, self.final + 1)):
            raise Refused('game %d: its raw records are not one run of plies' % self.idx)
        if self.start != int(row['start_ply']):
            raise Refused('game %d: raw records start at ply %d, the sample at %s' % (self.idx, self.start,
                                                                                     row['start_ply']))
        if self.final != int(census_row['plies']):
            raise Refused('game %d: raw records end at ply %d, the census has %s plies'
                          % (self.idx, self.final, census_row['plies']))
        self.pos = {int(r['ply']): r for r in recs}

    def stm_is_chesso(self, p):
        return self.pos[p]['stm'] == self.colour

    def v(self, p):
        value = int(self.pos[p]['v'])
        return value if self.stm_is_chesso(p) else -value

    def own(self, p):
        return num(self.pos[p]['own_cp'])

    def chesso_plies(self, lo=None, hi=None):
        """Chesso-to-move plies in [lo, hi), the final position excluded unless asked for by hi."""
        lo = self.start if lo is None else lo
        hi = self.final if hi is None else hi
        return [p for p in range(lo, hi) if self.stm_is_chesso(p)]

    def cost(self, p):
        return self.v(p) - self.v(p + 1)

    def tb_value_c(self, p):
        """The tablebase's value (or the rules' for a position with no move) from chesso's side, else None."""
        r = self.pos[p]
        if r['terminal']:
            value = int(r['v'])
        elif r['tb_value'] != '':
            value = int(r['tb_value'])
        else:
            return None
        return value if self.stm_is_chesso(p) else -value

    def at_fault(self):
        """RP11: chesso is the side at fault in a game ended by time, an illegal move, a crash or a disconnect --
        a termination outside normal and adjudication that chesso lost (fastchess gives the game to the other)."""
        return self.census['termination'] not in ('normal', 'adjudication') and self.census['chesso'] == 'L'

    def odd_termination(self):
        """RP11: any other termination outside normal and adjudication: flagged, counted, printed, never H."""
        return self.census['termination'] not in ('normal', 'adjudication') and not self.at_fault()


#-------------------------------------------------------------------------------------------------- (d) events

def find_event(g, kind):
    """The window, m_d and what the confirmation asks, for a loss or a draw; or the reason there is none."""
    e = {'idx': g.idx, 'kind': kind, 'anchor': g.anchor, 'colour': g.colour, 'stratum': g.stratum,
         'weight': g.weight, 'termination': g.census['termination'], 'end': g.census['end'],
         'eco': g.census['eco'], 'book_line': g.census['book_line'], 'v_final': g.v(g.final),
         'P_high': None, 'P_low': None, 'md': None, 'shape': None, 'confirm': [], 'ended_early': False}
    # P_h, P_l, P_w and P_d are chesso-to-move positions, the final one included (a mated chesso's last position
    # is its P_l); the window's moves are the chesso moves among them, which the final position has none of.
    ours = g.chesso_plies(hi=g.final + 1)
    high, low = (LOSS_HIGH, LOSS_LOW) if kind == 'loss' else (DRAW_HIGH, DRAW_LOW)
    above = [p for p in ours if g.v(p) >= high]
    if not above:
        e['shape'] = 'no P_h' if kind == 'loss' else 'no P_w'
        return e
    e['P_high'] = above[-1]
    if kind == 'draw' and e['v_final'] >= DRAW_HIGH:
        e['shape'] = 'final still won'
        moves = g.chesso_plies()
        e['md'] = max(moves) if moves else None
        e['confirm'] = [('final', g.final)]
        return e
    below = [p for p in ours if p > e['P_high'] and g.v(p) <= low]
    if below:
        e['P_low'] = below[0]
    elif kind == 'draw':
        e['P_low'] = g.final
        # RP15: the game ended before v fell to +50.
        e['ended_early'] = e['v_final'] > DRAW_LOW
    else:
        e['shape'] = 'no P_l'
        return e
    window = g.chesso_plies(e['P_high'], e['P_low'])
    # Of equal costs the earliest move is m_d (RP15): the larger -p wins the tie.
    costs = [(g.cost(p), -p) for p in window]
    best = max(costs)
    e['md'] = -best[1]
    e['md_cost'] = best[0]
    e['drop'] = g.v(e['P_high']) - g.v(e['P_low'])
    e['window'] = window
    e['shape'] = 'one error' if (best[0] >= ONE_ERROR and 2 * best[0] >= e['drop']) else 'slide'
    if e['shape'] == 'one error':
        e['confirm'] = [('before', e['md']), ('after', e['md'] + 1)]
    else:
        e['confirm'] = [('P_high', e['P_high']), ('P_low', e['P_low'])]
    return e


def exact(g, p):
    """A position whose value the confirmation does not ask again: the rules' or the table's (W3, U8)."""
    r = g.pos[p]
    return bool(r['terminal']) or r['tb_value'] != ''


#-------------------------------------------------------------------------------------------------- (e) classes

def harness(g, e):
    """H's two halves: chesso at fault in a game ended by time, an illegal move, a crash or a disconnect (RP11),
    or an adjudicated result the oracle's final position disputes."""
    if g.at_fault():
        return 'harness termination: %s' % e['termination']
    if e['termination'] == 'adjudication':
        if e['kind'] == 'loss' and e['v_final'] >= LOSS_HIGH:
            return 'adjudication disputed'
        if e['kind'] == 'draw' and e['v_final'] >= DRAW_HIGH:
            return 'adjudication disputed'
    return None


def flags_of(g, e, v10, base_ms):
    """Every predicate of (e) that holds, and the confirmation's verdict. v10: {ply: value from chesso's side at
    10000000 nodes, or the exact value}."""
    f = {}
    h = harness(g, e)
    f['H'] = h is not None
    e['harness'] = h or ''
    f['B'] = e['kind'] == 'loss' and e['shape'] == 'no P_h'
    f['R'] = False
    confirmed = None
    if e['shape'] == 'final still won':
        confirmed = v10.get(g.final) is not None and v10[g.final] >= DRAW_HIGH
        f['R'] = e['end'] in ('draw threefold', 'draw fifty') and confirmed
    elif e['shape'] == 'one error':
        confirmed = v10[e['md']] - v10[e['md'] + 1] >= CONFIRM_COST
        e['md_cost10'] = v10[e['md']] - v10[e['md'] + 1]
    elif e['shape'] == 'slide' and e['ended_early']:
        # RP15: P_d is the final position, which never fell to +50; the slide holds while P_w is still won and
        # the final position still under +200 at 10000000 nodes.
        confirmed = v10[e['P_high']] >= DRAW_HIGH and v10[e['P_low']] < DRAW_HIGH
    elif e['shape'] == 'slide':
        high, low = (LOSS_HIGH, LOSS_LOW) if e['kind'] == 'loss' else (DRAW_HIGH, DRAW_LOW)
        confirmed = v10[e['P_high']] >= high and v10[e['P_low']] <= low
    e['confirmed'] = confirmed
    f['U'] = (confirmed is False) or e['shape'] == 'no P_l' or (e['shape'] == 'final still won' and not f['R'])
    md = e['md'] if e['shape'] in ('one error', 'slide') else None
    f['T'] = md is not None and num(g.pos[md]['clock_ms']) is not None and int(g.pos[md]['clock_ms']) < base_ms // 10
    f['K'] = False
    if md is not None and int(g.pos[md]['pieces']) <= TB_PIECES:
        before, after = g.tb_value_c(md), g.tb_value_c(md + 1)
        f['K'] = before is not None and after is not None and before > after
    f['M'] = e['P_high'] is not None and mate_inside(g, e['P_high'])
    f['S'] = e['shape'] == 'one error' and unseen_then_seen(g, md)
    if e['shape'] == 'one error':
        f['V'] = held_run(g, g.chesso_plies(), end=md)
    elif e['shape'] == 'slide':
        f['V'] = held_run(g, e['window'])
    else:
        f['V'] = False
    f['L'] = e['shape'] == 'slide'
    return f


def mate_inside(g, p):
    """M at a chesso-to-move position: Stockfish's raw score gives chesso a mate in n, 2n - 1 at most chesso's
    reported depth for its move there, and chesso's own score there not a mate score (W4)."""
    r = g.pos[p]
    n, depth = num(r['sf_mate']), num(r['own_depth'])
    return (g.stm_is_chesso(p) and n is not None and n > 0 and depth is not None and 2 * n - 1 <= depth
            and num(r['own_mate']) is None)


def unseen_then_seen(g, p):
    own = g.own(p)
    if own is None or own - g.v(p + 1) < S_GAP:
        return False
    later = [q for q in g.chesso_plies(p + 1, g.final) if g.own(q) is not None][:2]
    return any(own - g.own(q) >= S_FALL for q in later)


def held(g, p):
    own = g.own(p)
    return own is not None and own - g.v(p) >= V_GAP and abs(g.v(p)) <= V_BAND


def held_run(g, plies, end=None):
    """Four or more consecutive chesso moves held over v; ending at `end` when it is given."""
    if end is not None:
        i = plies.index(end)
        return i + 1 >= V_RUN and all(held(g, p) for p in plies[i + 1 - V_RUN:i + 1])
    run = 0
    for p in plies:
        run = run + 1 if held(g, p) else 0
        if run >= V_RUN:
            return True
    return False


def classify(f, added=None):
    """The first class that holds in (e)'s precedence; rule (f)'s `added` class, when there is one, directly
    above O."""
    for c in precedence(added)[:-1]:
        if f.get(c):
            return c
    return 'O'


def precedence(added=None):
    return PRECEDENCE[:-1] + ([added] if added else []) + ['O']


def indicators(g, base_ms):
    """U1's per-game indicators over the whole scored range."""
    ours = g.chesso_plies()
    costly = [p for p in ours if g.cost(p) >= COSTLY]
    ind = {}
    ind['T'] = any(num(g.pos[p]['clock_ms']) is not None and int(g.pos[p]['clock_ms']) < base_ms // 10
                   for p in costly)
    ind['K'] = False
    for p in ours:
        if int(g.pos[p]['pieces']) <= TB_PIECES:
            before, after = g.tb_value_c(p), g.tb_value_c(p + 1)
            if before is not None and after is not None and after < before:
                ind['K'] = True
    ind['M'] = any(mate_inside(g, p) for p in ours)
    ind['S'] = any(unseen_then_seen(g, p) for p in costly)
    ind['V'] = held_run(g, ours)
    return ind


#-------------------------------------------------------------------------------------------------- loading

def expected(args):
    """What every header must say: the ruled node counts and the tablebase, as the oracle fixes them."""
    syzygy = args.syzygy if getattr(args, 'syzygy', None) is not None else ORACLE.FIXED['syzygy']
    return {'nodes': str(getattr(args, 'nodes', None) or ORACLE.FIXED['nodes']),
            'confirm_nodes': str(getattr(args, 'confirm_nodes', None) or ORACLE.FIXED['confirm_nodes']),
            'tablebase': syzygy or 'none'}


def check_header(path, want):
    """Refused unless every key in `want` appears once in `path`'s header with that value (RP7)."""
    for key, value in want.items():
        got = header_values(path, key)
        if got != [value]:
            raise Refused('%s: header %s is %s, not %r' % (path, key, got or 'missing', value))


def refusal_path(raw_path):
    head, name = os.path.split(raw_path)
    return os.path.join(head, name.replace('raw_', 'refused_', 1))


def stage_files(fdir, sample):
    """{stage: [raw paths]} by the fixed names, each split stage complete, every stage the sample needs present,
    each with the refusal list its run wrote."""
    found = {}
    for name in sorted(os.listdir(fdir)):
        m = STAGE_FILE.fullmatch(name)
        if m:
            found.setdefault(m.group(1), []).append((m.group(2), m.group(3), os.path.join(fdir, name)))
    out = {}
    for stage, strata in STAGE_STRATA.items():
        if not any(r['stratum'] in strata for r in sample):
            continue
        files = found.get(stage, [])
        if not files:
            raise Refused('stage %s has no raw file in %s; every stage of the frame must have run' % (stage, fdir))
        whole = [f for f in files if f[0] is None]
        split = [f for f in files if f[0] is not None]
        if whole and split:
            raise Refused('stage %s has both an unsplit and a split raw file in %s' % (stage, fdir))
        if split:
            totals = {int(n) for _, n, _ in split}
            if len(totals) != 1 or sorted(int(k) for k, _, _ in split) != list(range(1, totals.pop() + 1)):
                raise Refused('stage %s: the split runs are not one complete set: %s' % (
                    stage, [os.path.basename(p) for _, _, p in split]))
        out[stage] = [p for _, _, p in whole + split]
        for p in out[stage]:
            if not os.path.exists(refusal_path(p)):
                raise Refused('%s has no refusal list beside it' % p)
    return out


def load_frame(args):
    """Everything `events` and `read` read, checked (RP1, RP7)."""
    fdir = CENSUS.frame_dir(args.frame, getattr(args, 'base', None))
    games_path, sample_path = os.path.join(fdir, 'games.tsv'), os.path.join(fdir, 'sample.tsv')
    census = {r['idx']: r for r in CENSUS.read_tsv(games_path)}
    sample = CENSUS.read_tsv(sample_path)
    methods = set(header_values(games_path, 'method'))
    pgn = header_values(games_path, 'pgn')
    if len(methods) != 1 or len(pgn) != 1:
        raise Refused('%s does not name one method commit and one PGN' % games_path)
    method, pgn = methods.pop(), pgn[0]
    want = dict(expected(args))
    check_header(sample_path, {'method': method, 'pgn': pgn})
    stages = stage_files(fdir, sample)
    by_key, refused_rows, frame_refused = {}, [], set()
    for stage, paths in stages.items():
        for path in paths:
            check_header(path, {'method': method, 'pgn': pgn, 'nodes': want['nodes'],
                                'tablebase': want['tablebase']})
            frame_refused.update(header_values(path, 'frame_refused'))
            refused_path = refusal_path(path)
            check_header(refused_path, {'method': method, 'pgn': pgn})
            refused_rows += [r for r in CENSUS.read_tsv(refused_path) if r['stratum'] != 'bookexit']
            for r in CENSUS.read_tsv(path):
                by_key.setdefault(r['key'], []).append(r)
    if len(frame_refused) > 1:
        raise Refused('the raw files count the frame\'s refusals differently: %s' % sorted(frame_refused))
    refused_ids = {r['idx'] for r in refused_rows}
    if len(refused_ids) > ORACLE.REFUSAL_STOP * len(sample):
        raise Refused('the two replays refused %d of %d sampled games, over 5 %%: for the coordinator (RP1)'
                      % (len(refused_ids), len(sample)))
    # RP1: a refused game is dropped, never replaced; its cell weighted by population over the games scored.
    scored_rows = [r for r in sample if r['idx'] not in refused_ids]
    missing = [r['idx'] for r in scored_rows if 'g' + r['idx'] not in by_key]
    if missing:
        raise Refused('%d sampled games neither scored nor refused, first %s: a stage did not finish'
                      % (len(missing), missing[:10]))
    scored_in = {}
    for r in scored_rows:
        scored_in[(r['stratum'], r['cell'])] = scored_in.get((r['stratum'], r['cell']), 0) + 1
    games = [Game(r, census[r['idx']], by_key['g' + r['idx']],
                  int(r['population']) / scored_in[(r['stratum'], r['cell'])]) for r in scored_rows]
    empty = sorted({(r['stratum'], r['cell']) for r in sample} - set(scored_in))
    head = header_values(games_path, 'chesso')
    if len(head) != 1 or 'control ' not in head[0]:
        raise Refused('%s carries no census header naming the control' % games_path)
    base_ms = CENSUS.parse_tc(head[0].split('control ')[1].split(',')[0])[0]
    return {'dir': fdir, 'games': games, 'method': method, 'pgn': pgn, 'refused': refused_rows, 'empty': empty,
            'base_ms': base_ms, 'census': census, 'sample': sample, 'by_key': by_key, 'want': want,
            'raw_paths': [p for ps in stages.values() for p in ps]}


def events_of(games):
    events = []
    for g in games:
        if g.stratum == 'loss':
            events.append((g, find_event(g, 'loss')))
        elif g.stratum in ('draw', 'audit'):
            e = find_event(g, 'draw')
            if e['shape'] != 'no P_w':
                events.append((g, e))
    return events


CONFIRM_FIELDS = ['key', 'idx', 'ply', 'role', 'phase', 'fen']


def confirm_rows(events):
    """The positions the confirmation asks again, and the count valued exactly and not asked."""
    rows, exact_n = [], 0
    for g, e in events:
        for role, p in e['confirm']:
            if exact(g, p):
                exact_n += 1
                continue
            rows.append({'key': 'g%d/%s' % (g.idx, role), 'idx': g.idx, 'ply': p, 'role': role,
                         'phase': g.pos[p]['phase'], 'fen': g.pos[p]['fen']})
    return rows, exact_n


F_LINE = re.compile(r'^(f-category|f-predicate|f-none):\s*(.*?)\s*$')
F_CLAUSE = re.compile(r'^\s*([a-z_0-9]+)\s*(==|!=|<=|>=|<|>)\s*("([^"]*)"|-?\d+(?:\.\d+)?)\s*$')
F_FIELDS_OUT = ('key', 'idx', 'class', 'destination', 'flags', 'class_before')


def parse_f(section):
    """(letter, name, clauses) from the rule (f) section (N1, review 3): one `f-none:` line, which adds no category
    and gives (None, its text, None), or one `f-category: <letter> <name>` line and one `f-predicate:` line of
    `field op value` clauses joined by `and`. Refused on anything else."""
    found = {}
    for line in section.splitlines():
        m = F_LINE.match(line.strip())
        if m:
            if m.group(1) in found:
                raise Refused('the rule (f) section holds two %s lines' % m.group(1))
            found[m.group(1)] = m.group(2)
    if set(found) == {'f-none'}:
        return None, found['f-none'], None
    if set(found) != {'f-category', 'f-predicate'}:
        raise Refused('the rule (f) section needs one f-category and one f-predicate line, holds %s' % sorted(found))
    parts = found['f-category'].split(None, 1)
    letter = parts[0]
    if not re.fullmatch(r'[A-Z]', letter) or letter in PRECEDENCE:
        raise Refused('rule (f)\'s category letter %r is not a new capital letter' % letter)
    clauses = []
    for text in found['f-predicate'].split(' and '):
        m = F_CLAUSE.match(text)
        if not m or m.group(1) not in EVENT_FIELDS or m.group(1) in F_FIELDS_OUT:
            raise Refused('rule (f)\'s clause %r is not `field op value` over the events file\'s fields' % text)
        field, op, raw, quoted = m.groups()
        if quoted is not None and op not in ('==', '!='):
            raise Refused('rule (f)\'s clause %r compares a string by order' % text)
        clauses.append((field, op, quoted if quoted is not None else float(raw)))
    return letter, parts[1] if len(parts) > 1 else '', clauses


def f_holds(row, clauses):
    """Every clause holds on the event's row; an empty field holds no clause."""
    ops = {'==': lambda a, b: a == b, '!=': lambda a, b: a != b, '<': lambda a, b: a < b,
           '<=': lambda a, b: a <= b, '>': lambda a, b: a > b, '>=': lambda a, b: a >= b}
    for field, op, value in clauses:
        got = row.get(field)
        if got in (None, ''):
            return False
        if isinstance(value, float):
            try:
                got = float(got)
            except ValueError:
                return False
        else:
            got = str(got)
        if not ops[op](got, value):
            return False
    return True


def cmd_events(args, out):
    frame = load_frame(args)
    out('S379 events, frame %s' % args.frame)
    out('method   %s' % frame['method'])
    out('sampled games scored %d, refused by the two replays and dropped %d' % (len(frame['games']),
                                                                               len(frame['refused'])))
    events = events_of(frame['games'])
    rows, exact_n = confirm_rows(events)
    shapes = {}
    for _, e in events:
        shapes[e['shape']] = shapes.get(e['shape'], 0) + 1
    out('events %d: %s' % (len(events), ', '.join('%s %d' % kv for kv in sorted(shapes.items()))))
    out('positions for the confirmation at 10000000 nodes: %d (and %d valued exactly, not asked again)'
        % (len(rows), exact_n))
    path = os.path.join(frame['dir'], 'confirm.tsv')
    ORACLE.write_rows(path, CONFIRM_FIELDS, rows, provenance(frame['method'], frame['pgn'], args.frame))
    out('confirm  %s' % path)


#-------------------------------------------------------------------------------------------------- the reading

def material_class(fen):
    """(d): QQ, Q1, RR, R1, MM, PP, and the imbalanced flag, counted by python-chess from the FEN."""
    import chess
    b = chess.Board(fen)
    count = {(c, t): len(b.pieces(t, c)) for c in (chess.WHITE, chess.BLACK)
             for t in (chess.QUEEN, chess.ROOK, chess.BISHOP, chess.KNIGHT)}
    q = [count[(c, chess.QUEEN)] > 0 for c in (chess.WHITE, chess.BLACK)]
    r = [count[(c, chess.ROOK)] > 0 for c in (chess.WHITE, chess.BLACK)]
    minor = any(count[(c, t)] for c in (chess.WHITE, chess.BLACK) for t in (chess.BISHOP, chess.KNIGHT))
    if all(q):
        cls = 'QQ'
    elif any(q):
        cls = 'Q1'
    elif all(r):
        cls = 'RR'
    elif any(r):
        cls = 'R1'
    elif minor:
        cls = 'MM'
    else:
        cls = 'PP'
    white = [count[(chess.WHITE, t)] for t in (chess.QUEEN, chess.ROOK, chess.BISHOP, chess.KNIGHT)]
    black = [count[(chess.BLACK, t)] for t in (chess.QUEEN, chess.ROOK, chess.BISHOP, chess.KNIGHT)]
    return cls, white != black


def material_label(ge):
    cls, imbalanced = material_class(ge[0].pos[ge[1]['md']]['fen'])
    return cls + (' imbalanced' if imbalanced else '')


def band(move):
    for lo, hi, name in MOVE_BANDS:
        if lo <= move <= hi:
            return name
    return 'under 9'


def pct(x):
    return '%5.1f%%' % (100 * x)


def interval(p, ci):
    return '%s [%s, %s]' % (pct(p), pct(ci[0]).strip(), pct(ci[1]).strip())


def weighted_table(out, title, items, key):
    """Weighted counts of `key(item)` over (weight, item)."""
    total = sum(w for w, _ in items)
    counts = {}
    for w, it in items:
        counts.setdefault(key(it), [0, 0.0])
        counts[key(it)][0] += 1
        counts[key(it)][1] += w
    out('%s (events, weighted share)' % title)
    for k in sorted(counts):
        n, w = counts[k]
        out('  %-14s %5d  %s' % (k, n, pct(w / total) if total else '-'))


def confirmed_frame(args):
    """`load_frame` and the confirmation, checked against the list the raw files give now (N5)."""
    frame = load_frame(args)
    fdir, method, pgn = frame['dir'], frame['method'], frame['pgn']
    confirm_path = os.path.join(fdir, 'raw_confirm.tsv')
    if not os.path.exists(confirm_path):
        raise Refused('%s is missing: the confirmation has not run' % confirm_path)
    check_header(confirm_path, {'method': method, 'pgn': pgn, 'nodes': frame['want']['confirm_nodes'],
                                'tablebase': frame['want']['tablebase']})
    list_path = os.path.join(fdir, 'confirm.tsv')
    events = events_of(frame['games'])
    now, _ = confirm_rows(events)
    listed = CENSUS.read_tsv(list_path)
    if [(r['key'], str(r['ply']), r['fen']) for r in now] != [(r['key'], r['ply'], r['fen']) for r in listed]:
        raise Refused('%s is not the list these raw files give: run `events` again, then the confirmation' % list_path)
    check_header(confirm_path, {'confirm_list': CENSUS.file_sha256(list_path)})
    return frame, events, {r['key']: r for r in CENSUS.read_tsv(confirm_path)}


def classify_rows(frame, events, v10_raw, rule_f):
    """Every event classed by (e)'s precedence, `class_before` without rule (f), and with its addition when
    `rule_f` carries one."""
    rows = []
    for g, e in events:
        v10 = {}
        for role, p in e['confirm']:
            if exact(g, p):
                v10[p] = g.v(p)
                continue
            r = v10_raw.get('g%d/%s' % (g.idx, role))
            if r is None:
                raise Refused('game %d: no confirmation of %s (ply %d)' % (g.idx, role, p))
            if r['fen'] != g.pos[p]['fen'] or int(r['ply']) != p:
                raise Refused('game %d: the confirmation of %s holds ply %s, not ply %d\'s position (N5)'
                              % (g.idx, role, r['ply'], p))
            value = int(r['v'])
            v10[p] = value if r['fen'].split()[1] == g.colour else -value
        f = flags_of(g, e, v10, frame['base_ms'])
        e['flags'] = f
        e['class'] = e['class_before'] = classify(f)
        if rule_f and rule_f[1]:
            # (f): the new predicate over the event's own fields, recorded for every event; its class enters the
            # precedence directly above O.
            letter, clauses = rule_f[1], rule_f[3]
            f[letter] = f_holds(event_fields(g, e), clauses)
            e['class'] = classify(f, letter)
            e['f_added'] = letter
        rows.append((g, e))
    return rows


def f_count(records, clauses):
    """Rule (f)'s own condition (reviews 3 and 4): how many of frame A's events classed O without the addition the
    predicate holds on, audit events excluded -- never pooled with the others (U5), so the threshold is the
    stricter. `records` are rows of the events file's fields, in memory or read back from frame A's events.tsv."""
    return sum(1 for r in records if r['stratum'] != 'audit' and r['class_before'] == 'O' and f_holds(r, clauses))


def f_count_line(held):
    return ('rule (f): the predicate holds on %d of frame A\'s events classed O without it, audit events excluded; '
            '%d needed' % (held, F_THRESHOLD))


def frame_a_records(args, method):
    """Frame A's own records as classed without the addition, for a read of frame B or C (review 4): frame A's
    events.tsv, written under the same method commit, with its `class_before` column."""
    path = os.path.join(CENSUS.frame_dir('A', getattr(args, 'base', None)), 'events.tsv')
    if not os.path.exists(path):
        raise Refused('%s is missing: frame A is classified before rule (f), and its count is read from it' % path)
    if header_values(path, 'method') != [method]:
        raise Refused('%s was written under another method commit than %s' % (path, method))
    rows = CENSUS.read_tsv(path)
    if rows and 'class_before' not in rows[0]:
        raise Refused('%s holds no class_before column' % path)
    return rows


def cmd_read(args, out):
    frame, events, v10_raw = confirmed_frame(args)
    fdir, method, pgn = frame['dir'], frame['method'], frame['pgn']
    path = os.path.join(fdir, 'events.tsv')
    # Review 3: frames B and C are never classified before the (f) decision is committed.
    rule_f = None
    f_sha = getattr(args, 'f_sha', None)
    if args.frame != 'A' and not f_sha:
        raise Refused('frame %s is classified only under the (f) commit: give --f-sha (rule (f), review 3)'
                      % args.frame)
    if f_sha:
        root = getattr(args, 'root', None) or ROOT
        CENSUS.method_commit(method, root)
        f_full, section = CENSUS.f_commit(f_sha, method, root)
        rule_f = (f_full,) + parse_f(section)
    # Review 4: a frame read under one (f) commit is never rewritten under another, nor without it.
    if os.path.exists(path):
        named = header_values(path, 'f_commit')
        named = named[0] if named else 'none'
        if named != 'none' and (rule_f is None or rule_f[0] != named):
            raise Refused('%s names the (f) commit %s; this read gives %s: a frame is read under one (f) commit'
                          % (path, named, rule_f[0] if rule_f else 'none'))
    frame['rule_f'] = rule_f
    out('S379 reading, frame %s' % args.frame)
    out('METHOD COMMIT %s' % method)
    if rule_f and rule_f[1]:
        out('RULE (f) COMMIT %s: category %s, %s, applied to every event (N1)' % (rule_f[0], rule_f[1], rule_f[2]))
    elif rule_f:
        out('RULE (f) COMMIT %s: no category added (f-none: %s)' % (rule_f[0], rule_f[2]))
    else:
        out('RULE (f): not decided yet; frame A only, with no addition (review 3)')
    out('PGN sha256 %s' % pgn)
    for line in provenance(method, pgn, args.frame):
        if line.startswith('script '):
            out(line)
    out('Every chess statement below is Stockfish\'s at the nodes stated, the Syzygy tablebase\'s, or python-chess\'s '
        'rules for a position with no legal move. tools/error_profile.py\'s Engine refuses since S379 (ruling 1); '
        'S018\'s figures (DEC-032, DEC-033) were taken with the old code, which did not.')
    out('Never a training, tuning or fitting input (DEC-016).')
    out('')
    rows = classify_rows(frame, events, v10_raw, rule_f)
    if rule_f and rule_f[1]:
        # Reviews 3 and 4: every read under an addition counts it on frame A's events classed O without it --
        # frame A's own, in memory; frame B's or C's, read back from frame A's events.tsv.
        records = ([event_fields(g, e) for g, e in rows] if args.frame == 'A'
                   else frame_a_records(args, method))
        held = f_count(records, rule_f[3])
        out(f_count_line(held))
        if held < F_THRESHOLD:
            raise Refused('rule (f)\'s predicate holds on %d of frame A\'s events classed O, fewer than %d'
                          % (held, F_THRESHOLD))
    reask = None
    reask_path = os.path.join(fdir, 'raw_reask.tsv')
    if os.path.exists(reask_path):
        check_header(reask_path, {'method': method, 'pgn': pgn, 'nodes': frame['want']['nodes'],
                                  'tablebase': frame['want']['tablebase']})
        reask = CENSUS.read_tsv(reask_path)
    comparisons = describe(out, args, frame, rows, reask)
    write_events(path, rows, frame, args.frame, comparisons)
    out('events   %s' % path)


def cmd_f_dry(args, out):
    """Review 4's dry run: frame A alone, the working tree's uncommitted (f) section, the count the real read would
    print by the same code -- and nothing written, no commit needed."""
    if args.frame != 'A':
        raise Refused('the rule (f) dry run reads frame A alone, not frame %s (review 4)' % args.frame)
    frame, events, v10_raw = confirmed_frame(args)
    root = getattr(args, 'root', None) or ROOT
    CENSUS.method_commit(frame['method'], root)
    path, text = CENSUS._step_here(root)
    section = CENSUS.f_text(text)
    if section is None:
        raise Refused('%s holds no %r section' % (path, CENSUS.F_HEADING))
    out('S379 rule (f) dry run, frame A: the section in %s as it stands, uncommitted; nothing is written' % path)
    out('METHOD COMMIT %s' % frame['method'])
    if not CENSUS.f_forms(section, CENSUS.F_LINES):
        out('the section holds no decision line yet: nothing to count')
        return
    letter, name, clauses = parse_f(section)
    if letter is None:
        out('f-none: no category added (%s); nothing to count' % name)
        return
    rows = classify_rows(frame, events, v10_raw, (None, letter, name, clauses))
    held = f_count([event_fields(g, e) for g, e in rows], clauses)
    out(f_count_line(held))
    out('the read under this decision, committed, would %s' % ('pass' if held >= F_THRESHOLD else 'be refused'))


EVENT_FIELDS = ['key', 'idx', 'kind', 'stratum', 'anchor', 'colour', 'weight', 'class', 'class_before',
                'destination', 'flags',
                'shape', 'ended_early', 'harness', 'confirmed', 'termination', 'end', 'eco', 'P_high', 'P_low',
                'md_ply', 'md_move', 'md_band', 'md_phase', 'md_phase_band', 'md_material', 'md_imbalanced',
                'md_cost', 'md_cost10', 'v_P_high', 'own_P_high', 'depth_P_high', 'md_v_stm', 'v_md', 'own_md',
                'depth_md', 'reply_own', 'md_ms', 'md_clock_ms', 'median_depth', 'median_ms', 'sf_raw_md',
                'tb_before', 'tb_after', 'v_final', 'own_last', 'book_line', 'md_fen']


def tb_detail(g, p):
    """RP6: the table's WDL, DTZ, counter and flag beside the ruled value, or the rules' value; '' elsewhere."""
    r = g.pos[p]
    if r['terminal']:
        return '%s, value %s' % (r['terminal'], r['v'])
    if r['tb_value'] == '':
        return ''
    return 'wdl %s dtz %s counter %s flag %s value %s' % (r['tb_wdl'], r['tb_dtz'], r['tb_counter'], r['tb_flag'],
                                                         r['tb_value'])


def event_fields(g, e):
    md = e['md']
    row = {'key': 'g%d' % g.idx, 'idx': g.idx, 'kind': e['kind'], 'stratum': e['stratum'], 'anchor': g.anchor,
           'colour': g.colour, 'weight': '%.4f' % g.weight, 'class': e.get('class', ''),
           'class_before': e.get('class_before', ''), 'destination': e.get('destination', ''),
           'flags': ''.join(c for c in e.get('flags', {}) if c != 'O' and e['flags'][c]), 'shape': e['shape'],
           'ended_early': int(e['ended_early']), 'harness': e.get('harness', ''), 'confirmed': e.get('confirmed'),
           'termination': e['termination'], 'end': e['end'], 'eco': e['eco'], 'P_high': e['P_high'],
           'P_low': e['P_low'], 'md_ply': md, 'md_cost': e.get('md_cost'), 'md_cost10': e.get('md_cost10'),
           'v_final': e['v_final'], 'own_last': e.get('own_last'), 'book_line': e['book_line']}
    ours = g.chesso_plies()
    depths = [num(g.pos[p]['own_depth']) for p in ours if num(g.pos[p]['own_depth']) is not None]
    times = [num(g.pos[p]['own_ms']) for p in ours if num(g.pos[p]['own_ms']) is not None]
    row['median_depth'] = statistics.median(depths) if depths else None
    row['median_ms'] = statistics.median(times) if times else None
    if e['P_high'] is not None:
        p = e['P_high']
        row.update(v_P_high=g.v(p), own_P_high=g.own(p), depth_P_high=g.pos[p]['own_depth'])
    if md is not None and md < g.final:
        r = g.pos[md]
        cls, imb = material_class(r['fen'])
        row.update(md_move=int(r['fen'].split()[5]), md_phase=r['phase'],
                   md_phase_band=EP.phase_band(int(r['phase'])), md_material=cls, md_imbalanced=int(imb),
                   md_v_stm=r['v'], v_md=g.v(md), own_md=g.own(md), depth_md=r['own_depth'],
                   reply_own=g.pos[md + 1]['own_cp'] if md + 1 < g.final else '', md_ms=r['own_ms'],
                   md_clock_ms=r['clock_ms'], md_fen=r['fen'], sf_raw_md=r['sf_raw'],
                   tb_before=tb_detail(g, md), tb_after=tb_detail(g, md + 1))
        row['md_band'] = band(row['md_move'])
    return row


def write_events(path, rows, frame, name, comparisons):
    rule_f = frame.get('rule_f')
    ORACLE.write_rows(path, EVENT_FIELDS, [event_fields(g, e) for g, e in rows],
                      provenance(frame['method'], frame['pgn'], name) + [
                          'comparisons %d' % comparisons,
                          'f_commit %s' % (rule_f[0] if rule_f else 'none'),
                          'f_category %s' % ('%s %s' % rule_f[1:3] if rule_f and rule_f[1] else 'none')])


def compare(out, title, group, controls, base_ms):
    """U1, U2: the five per-game indicators over `group`'s games against the control wins. {class: (d, lo, hi)}."""
    out('=== %s AGAINST THE CONTROL WINS: per-game indicators (U1, U2%s) ===' % (
        title, ', RP15' if 'DRAWS' in title else ''))
    gw, cw = [g.weight for g in group], [g.weight for g in controls]
    gind = [indicators(g, base_ms) for g in group]
    cind = [indicators(g, base_ms) for g in controls]
    result = {}
    for c in CONTROL:
        p1, n1, ci1 = weighted([i[c] for i in gind], gw)
        p2, n2, ci2 = weighted([i[c] for i in cind], cw)
        d, lo, hi = newcombe(p1, ci1, p2, ci2)
        result[c] = (d, lo, hi)
        verdict = ('printed beside; reproduction decides (i), not this comparison' if c == 'M'
                   else route(d, lo))
        out('  %s  %s %s n_eff %.1f   control %s n_eff %.1f   difference %+.1f%% [%+.1f%%, %+.1f%%]  %s'
            % (c, title.split()[-1].lower(), interval(p1, ci1), n1, interval(p2, ci2), n2, 100 * d, 100 * lo,
               100 * hi, verdict))
    return result


def describe(out, args, frame, rows, reask):
    """Prints the reading; returns the number of comparisons made."""
    games, base_ms = frame['games'], frame['base_ms']
    losses = [(g, e) for g, e in rows if e['kind'] == 'loss']
    draws_in = [(g, e) for g, e in rows if e['kind'] == 'draw' and e['stratum'] == 'draw']
    audit = [(g, e) for g, e in rows if e['kind'] == 'draw' and e['stratum'] == 'audit']
    controls = [g for g in games if g.stratum == 'win']
    out('=== the sample ===')
    for stratum in ('loss', 'draw', 'audit', 'win'):
        gs = [g for g in games if g.stratum == stratum]
        if gs:
            out('%-6s games scored %4d, weights (population over games scored) %s' % (
                stratum, len(gs), ', '.join(sorted({'%s %.3f' % (g.row['cell'], g.weight) for g in gs}))))
    out('')
    out('=== GAMES THE TWO REPLAYS REFUSED (RP1): %d, dropped from the sample and never replaced ===' %
        len(frame['refused']))
    if frame['refused']:
        out('Such games are not a random subset of their cell: whatever made the two replays differ may go with how '
            'the game was played. Each is evidence for S348 and goes to the coordinator.')
        for r in frame['refused']:
            out('  game %s, %s, %s, chesso %s, round %s, first difference at ply %s: %s' % (
                r['idx'], r['stratum'], r['anchor'], r['colour'], r['round'], r['ply'], r['reason']))
            out('      converter    %s' % r['converter_fen'])
            out('      python-chess %s' % r['pychess_fen'])
    for stratum, cell in frame['empty']:
        out('  cell %s %s: every sampled game refused; its population is in no rate' % (stratum, cell))
    odd = [g for g in games if g.odd_termination()]
    out('')
    out('=== TERMINATIONS NEITHER NORMAL NOR ADJUDICATION, chesso not at fault (RP11): %d, flagged, never H ===' %
        len(odd))
    for g in odd:
        out('  game %d, %s, %s, chesso %s, %s, chesso %s' % (g.idx, g.stratum, g.anchor, g.colour,
                                                              g.census['termination'], g.census['chesso']))
    terminal = sum(1 for g in games for r in g.pos.values() if r['terminal'])
    flagged = [(g.idx, p) for g in games for p, r in g.pos.items() if r['tb_flag'] == '1']
    touched = sum(1 for g, e in rows if e['md'] is not None and any(g.idx == i and p in (e['md'], e['md'] + 1)
                                                                    for i, p in flagged))
    out('positions with no legal move, valued by the rules (W3): %d' % terminal)
    out('tablebase positions flagged uncertain by the counter (U3): %d, events whose m_d they touch: %d'
        % (len(flagged), touched))
    screened = [g for g in games if g.stratum == 'draw']
    out('screened-in draws %d: events %d, the screen\'s false positives (no P_w) %d; events that ended before v '
        'fell to +50 (RP15) %d' % (len(screened), len(draws_in), len(screened) - len(draws_in),
                                   sum(1 for _, e in rows if e['ended_early'])))
    out('')

    added = frame['rule_f'][1] if frame.get('rule_f') else None
    order = precedence(added)
    for title, group in (('LOSSES', losses), ('DRAWS FROM A WON POSITION, screened in', draws_in),
                         ('DRAWS FROM A WON POSITION, the audit (beside, never pooled; U5)', audit)):
        if not group:
            continue
        out('=== %s: %d events ===' % (title, len(group)))
        if group is audit:
            out('The audit exists to measure what the screen missed; its classes are shown for comparison only and '
                'take no destination (N7).')
        out('flag matrix (every predicate that holds; class by precedence %s)' % ' '.join(order))
        out('  %-6s %-14s %-3s %-5s %-10s %-15s %s' % ('game', 'anchor', 'col', 'class', 'flags', 'shape',
                                                          'harness / termination'))
        for g, e in group:
            out('  %-6d %-14s %-3s %-5s %-10s %-15s %s' % (
                g.idx, g.anchor[:14], g.colour, e['class'],
                ''.join(c for c in order[:-1] if e['flags'].get(c)) or '-',
                e['shape'] + (' (ended)' if e['ended_early'] else ''), e.get('harness') or e['termination']))
        weights = [g.weight for g, _ in group]
        out('classes (count; weighted share, Wilson 95 % on Kish\'s effective n)')
        for c in order:
            flags = [e['class'] == c for _, e in group]
            p, n_eff, ci = weighted(flags, weights)
            out('  %s %4d  %s  n_eff %.1f' % (c, sum(flags), interval(p, ci), n_eff))
        if added:
            out('rule (f), the counts before and after it: %s' % ', '.join(
                '%s %d -> %d' % (c, sum(1 for _, e in group if e['class_before'] == c),
                                 sum(1 for _, e in group if e['class'] == c)) for c in order))
        other = sum(1 for _, e in group if e['class'] == 'O') / len(group)
        out('share in O: %s%s' % (pct(other).strip(), '  -- OVER A QUARTER: the categories do not describe these '
                                                       'events (f)' if other > 0.25 else ''))
        items = [(g.weight, (g, e)) for g, e in group]
        md_items = [(w, ge) for w, ge in items if ge[1]['md'] is not None and ge[1]['md'] < ge[0].final]
        out('WHEN')
        weighted_table(out, '  decisive moves by move number', md_items,
                       lambda ge: band(int(ge[0].pos[ge[1]['md']]['fen'].split()[5])))
        weighted_table(out, '  by phase band (the engine\'s own phase)', md_items,
                       lambda ge: EP.phase_band(int(ge[0].pos[ge[1]['md']]['phase'])))
        weighted_table(out, '  by material class before m_d', md_items, material_label)
        out('HOW')
        weighted_table(out, '  one error against slide', items, lambda ge: ge[1]['shape'])
        gaps_h = [ge[0].own(ge[1]['P_high']) - ge[0].v(ge[1]['P_high']) for _, ge in items
                  if ge[1]['P_high'] is not None and ge[0].own(ge[1]['P_high']) is not None]
        gaps_m = [ge[0].own(ge[1]['md']) - ge[0].v(ge[1]['md']) for _, ge in md_items
                  if ge[0].own(ge[1]['md']) is not None]
        for name, gaps in (('at P_h/P_w', gaps_h), ('at m_d', gaps_m)):
            if gaps:
                out('  chesso\'s own score less v %s: median %+d, mean %+.1f over %d' % (
                    name, statistics.median(gaps), statistics.mean(gaps), len(gaps)))
        dd = [num(ge[0].pos[ge[1]['md']]['own_depth']) - statistics.median(
            [num(ge[0].pos[p]['own_depth']) for p in ge[0].chesso_plies() if num(ge[0].pos[p]['own_depth'])
             is not None]) for _, ge in md_items if num(ge[0].pos[ge[1]['md']]['own_depth']) is not None]
        if dd:
            out('  depth at m_d less the game\'s median depth: median %+g over %d' % (statistics.median(dd), len(dd)))
        ms = [num(ge[0].pos[ge[1]['md']]['own_ms']) for _, ge in md_items if num(ge[0].pos[ge[1]['md']]['own_ms'])]
        clk = [num(ge[0].pos[ge[1]['md']]['clock_ms']) for _, ge in md_items
               if num(ge[0].pos[ge[1]['md']]['clock_ms']) is not None]
        if ms and clk:
            out('  time on m_d: median %d ms; clock before it: median %d ms, lowest %d ms' % (
                statistics.median(ms), statistics.median(clk), min(clk)))
        replies = [num(ge[0].pos[ge[1]['md'] + 1]['own_cp']) for _, ge in md_items
                   if ge[1]['md'] + 1 < ge[0].final and num(ge[0].pos[ge[1]['md'] + 1]['own_cp']) is not None]
        if replies:
            out('  the anchor\'s own score at its reply (its side): median %+d over %d' % (statistics.median(replies),
                                                                                          len(replies)))
        out('AGAINST WHOM (class mix per anchor and colour: count, weighted share, Wilson 95 % on Kish\'s n)')
        for a in sorted({g.anchor for g, _ in group}):
            for col in ('w', 'b'):
                sub = [(g, e) for g, e in group if g.anchor == a and g.colour == col]
                if not sub:
                    continue
                parts = []
                for c in order:
                    flags = [e['class'] == c for _, e in sub]
                    if any(flags):
                        p, _, ci = weighted(flags, [g.weight for g, _ in sub])
                        parts.append('%s %d %s' % (c, sum(flags), interval(p, ci).strip()))
                out('  %-20s %s  n %d: %s' % (a, col, len(sub), '; '.join(parts)))
        out('')

    comparisons = 0
    loss_cmp, draw_cmp = {}, {}
    if losses and controls:
        loss_cmp = compare(out, 'THE SAMPLED LOSSES', [g for g, _ in losses], controls, base_ms)
        comparisons += len(loss_cmp)
        for c in ('B', 'L'):
            p, _, ci = weighted([e['class'] == c for _, e in losses], [g.weight for g, _ in losses])
            out('  %s  no control predicate (U1): (ii) by count and interval, no control test: %d events, %s'
                % (c, sum(1 for _, e in losses if e['class'] == c), interval(p, ci)))
        out('')
    if draws_in and controls:
        draw_cmp = compare(out, 'THE SCREENED-IN DRAWS WITH AN EVENT', [g for g, _ in draws_in], controls, base_ms)
        comparisons += len(draw_cmp)
        out('')
    if (losses or draws_in) and not controls:
        out('=== NO CONTROL WINS READ: no event of S, V, K or T can be sent to (ii) or (iii) by (g) ===')
        out('')
    out('comparisons made in frame %s: %d (losses %d, draws %d), each at 95 %%; no correction for multiplicity is '
        'applied (U2, RP15)' % (args.frame, comparisons, len(loss_cmp), len(draw_cmp)))
    out('')

    out('=== WHERE EACH CLASS GOES, (g) ===')
    for g, e in rows:
        e['own_last'] = g.own(e['md']) if e['class'] == 'R' and e['md'] is not None else None
        e['destination'] = destination(e, loss_cmp, draw_cmp)
    for g, e in rows:
        if e['destination'].startswith('(i)'):
            out('  game %d, %s, chesso %s, class %s: %s' % (g.idx, g.anchor, g.colour, e['class'], e['destination']))
    counts = {}
    for _, e in rows:
        key = '%s, %s: %s' % (e['class'], e['kind'], e['destination'])
        counts[key] = counts.get(key, 0) + 1
    for k in sorted(counts):
        out('  %-110s %d' % (k, counts[k]))
    out('')
    out('=== ADJUDICATION DISPUTES PER PAIRING, for S380 beside S377\'s count ((g)(iii), RP10) ===')
    for label, group, stratum in (('losses', losses, 'loss'), ('screened-in draws', draws_in, 'draw')):
        sampled = [g for g in games if g.stratum == stratum]
        for a in sorted({g.anchor for g in sampled}):
            mine = [g for g in sampled if g.anchor == a]
            disputed = {g.idx for g, e in group if g.anchor == a and e['harness'] == 'adjudication disputed'}
            p, _, ci = weighted([g.idx in disputed for g in mine], [g.weight for g in mine])
            out('  %-18s %-20s %3d of %3d sampled  %s' % (label, a, len(disputed), len(mine), interval(p, ci)))
    if audit or any(g.stratum == 'audit' for g in games):
        out('')
        audited = [g for g in games if g.stratum == 'audit']
        misses = [any(ge[0].idx == g.idx for ge in audit) for g in audited]
        p, _, ci = weighted(misses, [g.weight for g in audited])
        # RP2: the frame's whole screened-out population, from the census, every anchor.
        out_pop = {}
        for r in frame['census'].values():
            if r['chesso'] == 'D' and int(r['screen']) < 0:
                out_pop[r['anchor']] = out_pop.get(r['anchor'], 0) + 1
        whole = sum(out_pop.values())
        out('the audit: %d of %d screened-out draws hold a P_w; miss rate %s; times the frame\'s whole screened-out '
            'population %d: %.0f [%.0f, %.0f] won draws the screen left (U5, RP2)' % (
                sum(misses), len(audited), interval(p, ci), whole, p * whole, ci[0] * whole, ci[1] * whole))
        unsampled = sorted(a for a in out_pop if a not in {g.anchor for g in audited})
        if unsampled:
            out('  anchors whose %d screened-out draws drew no audit game: %s; the sampled anchors\' rate is extended '
                'to them' % (sum(out_pop[a] for a in unsampled), ', '.join(unsampled)))
    if reask is not None:
        by_key = {r['key']: r for r in reask}
        out('')
        out('=== SEARCH OR EVALUATION: chesso asked again at 4000000 and 64000000 nodes, each answer costed by this '
            'step\'s own value function at 1000000 nodes, the tablebase first (DEC-033, RP8) ===')
        for c in ('S', 'V', 'L'):
            mine = [by_key['g%d' % g.idx] for g, e in rows if e['class'] == c and 'g%d' % g.idx in by_key]
            if mine:
                base = sum(max(0, int(r['base_cost'])) for r in mine) / len(mine)
                deep = sum(max(0, int(r['deep_cost'])) for r in mine) / len(mine)
                share = (base - deep) / base if base > 0 else 0.0
                out('  %s  %d asked: cost %.1f -> %.1f cp a move, %s removed by the deeper search; describes a '
                    'phase-three item and changes no class' % (c, len(mine), base, deep, pct(share).strip()))
    else:
        out('')
        out('the re-ask has not run: no search-or-evaluation share is printed')
    against_whom_census(out, frame)
    return comparisons


def against_whom_census(out, frame):
    """(h)'s frame-level half: the census's results per anchor and colour, the pair results, the book lines lost
    with both colours with the oracle's v at their book exit, and results by ECO group (letter and first digit)."""
    games = list(frame['census'].values())
    fdir = frame['dir']
    out('')
    out('=== AGAINST WHOM, the whole frame (the census, no engine) ===')
    for a in sorted({g['anchor'] for g in games}):
        for col in ('w', 'b'):
            mine = [g['chesso'] for g in games if g['anchor'] == a and g['colour'] == col]
            if mine:
                out('  %-20s %s  games %4d  W %4d D %4d L %4d  score %s' % (
                    a, col, len(mine), mine.count('W'), mine.count('D'), mine.count('L'),
                    pct((mine.count('W') + mine.count('D') / 2) / len(mine)).strip()))
    pairs_path = os.path.join(fdir, 'pairs.tsv')
    if os.path.exists(pairs_path):
        pairs = CENSUS.read_tsv(pairs_path)
        out('pairs: chesso\'s points from the two games of a book line')
        for a in sorted({p['anchor'] for p in pairs}):
            pts = [float(p['points']) for p in pairs if p['anchor'] == a]
            out('  %-20s pairs %4d  0: %d  0.5: %d  1: %d  1.5: %d  2: %d' % (
                a, len(pts), *(pts.count(v) for v in (0.0, 0.5, 1.0, 1.5, 2.0))))
    bookexit_path = os.path.join(fdir, 'bookexit.tsv')
    if os.path.exists(bookexit_path):
        lines = {r['key']: r for r in CENSUS.read_tsv(bookexit_path)}
        values = {}
        for path in frame['raw_paths']:
            for r in CENSUS.read_tsv(path):
                if r['role'] == 'bookexit':
                    values[r['key']] = r
        out('book lines lost with both colours: %d; v at the book exit, Stockfish at 1000000 nodes or the table, '
            'from the side to move (U6)' % len(lines))
        for key, line in lines.items():
            r = values.get(key)
            out('  %-5s %-40s %s  v %s (%s to move)' % (key, line['anchors'][:40], line['book_line'],
                                                       r['v'] if r else 'NOT SCORED', r['stm'] if r else '-'))
    groups = {}
    for g in games:
        groups.setdefault(g['eco'][:2], []).append(g['chesso'])
    out('results by ECO group (letter and first digit)')
    for k in sorted(groups):
        mine = groups[k]
        out('  %-3s games %4d  W %4d D %4d L %4d  score %s' % (
            k, len(mine), mine.count('W'), mine.count('D'), mine.count('L'),
            pct((mine.count('W') + mine.count('D') / 2) / len(mine)).strip()))


def destination(e, loss_cmp, draw_cmp):
    c = e['class']
    if e['stratum'] == 'audit':
        return 'none: an audit event, classed and shown for comparison only (N7)'
    if e.get('f_added') and c == e['f_added']:
        return ('(ii) phase three by count and interval, no control test: a class added under rule (f), its '
                'destination fixed before the class existed (review 3)')
    if c == 'H':
        if e['harness'].startswith('harness termination'):
            return '(i) candidate: %s' % e['harness']
        return '(iii) noise: adjudication dispute, its rate per pairing to S380 beside S377\'s count'
    if c == 'R':
        own = e.get('own_last')
        if own is not None and own >= R_OWN:
            return '(i) candidate: chesso\'s own score at its last move %+d, its search called the game won' % own
        return ('(ii) phase three by count and interval, no control test: chesso\'s own score at its last move %s, '
                'under +100 (RP15)' % ('none' if own is None else '%+d' % own))
    if c == 'M':
        return '(i) candidate: mate inside the horizon'
    if c == 'U':
        return '(iii) noise: not confirmed'
    if c in ('B', 'L'):
        return '(ii) phase three by count and interval, no control test'
    if c in ('S', 'V', 'K', 'T'):
        table = loss_cmp if e['kind'] == 'loss' else draw_cmp
        if c not in table:
            return 'no control read for this comparison'
        d, lo, _ = table[c]
        return route(d, lo) + (' (draws against the control, RP15)' if e['kind'] == 'draw' else '')
    return 'other, counted for rule (f)'


def cmd_side(args, out):
    """(h)'s "then the frames side by side": each frame's events file, class by class, never pooled."""
    frames = []
    for name in sorted(CENSUS.FRAME_PGN):
        path = os.path.join(CENSUS.frame_dir(name, getattr(args, 'base', None)), 'events.tsv')
        if os.path.exists(path):
            frames.append((name, header_values(path, 'method'), header_values(path, 'comparisons'),
                           CENSUS.read_tsv(path), header_values(path, 'f_commit')))
    if not frames:
        raise Refused('no frame has an events.tsv yet')
    methods = {m[0] if m else '?' for _, m, _, _, _ in frames}
    if len(methods) != 1:
        raise Refused('the events files name different method commits: %s' % ', '.join(
            'frame %s %s' % (name, m[0] if m else '?') for name, m, _, _, _ in frames))
    states = {name: (f[0] if f else 'none') for name, _, _, _, f in frames}
    if 'none' in states.values() or len(set(states.values())) != 1:
        # N1, review 3: one (f) commit in every frame, and "none applied" is no state; the frames behind it named.
        decided = [v for v in states.values() if v != 'none']
        target = decided[-1] if decided else '<the (f) commit>'
        behind = [name for name, v in sorted(states.items()) if v != target]
        raise Refused('the frames side by side need one (f) commit in every frame: %s; classify frame%s %s again '
                      'with --f-sha %s' % (', '.join('frame %s %s' % kv for kv in sorted(states.items())),
                                           's' if len(behind) > 1 else '', ', '.join(behind), target))
    category = header_values(os.path.join(CENSUS.frame_dir(frames[0][0], getattr(args, 'base', None)),
                                          'events.tsv'), 'f_category')
    added = category[0].split()[0] if category and category[0] != 'none' else None
    frames = [f[:4] for f in frames]
    out('S379 reading, the frames side by side, never pooled')
    out('METHOD COMMIT %s' % methods.pop())
    state = set(states.values()).pop()
    out('RULE (f) COMMIT %s' % state)
    total = 0
    for name, _, comparisons, _ in frames:
        n = int(comparisons[0]) if comparisons else 0
        total += n
        out('comparisons made in frame %s: %d' % (name, n))
    out('comparisons made in all: %d, each at 95 %%; no correction for multiplicity is applied (U2, RP14)' % total)
    for kind, title in (('loss', 'losses'), ('draw', 'draws from a won position, screened in')):
        out('')
        out('=== %s: count, weighted share [Wilson 95 %% on Kish\'s n] ===' % title)
        out('%-6s' % '' + ''.join('%-34s' % ('frame ' + name) for name, _, _, _ in frames))
        sets = [[e for e in evs if e['kind'] == kind and e['stratum'] != 'audit'] for _, _, _, evs in frames]
        out('%-6s' % 'n' + ''.join('%-34d' % len(evs) for evs in sets))
        for c in precedence(added):
            cells = []
            for evs in sets:
                flags = [e['class'] == c for e in evs]
                p, _, ci = weighted(flags, [float(e['weight']) for e in evs])
                cells.append('%-34s' % ('%d %s' % (sum(flags), interval(p, ci))) if evs else '%-34s' % '-')
            out('%-6s' % c + ''.join(cells))
        for label, field in (('shape', 'shape'), ('move', 'md_band')):
            values = sorted({e[field] for evs in sets for e in evs if e[field]})
            for v in values:
                cells = []
                for evs in sets:
                    flags = [e[field] == v for e in evs]
                    p, _, ci = weighted(flags, [float(e['weight']) for e in evs]) if evs else (0, 0, (0, 1))
                    cells.append('%-34s' % ('%d %s' % (sum(flags), interval(p, ci))))
                out('%-6s' % label + ''.join(cells) + v)


#-------------------------------------------------------------------------------------------------- self-test

def planted_records(idx, colour, values, own=None, depth=12, clock=None, sf_mate=None, pieces=None, tb=None,
                    start=None):
    """Raw records for one planted game: `values` are v from chesso's side at plies `start`.. in order (planted
    labels); chesso is white (even plies) or black. Returns (records, final ply)."""
    start = (4 if colour == 'w' else 5) if start is None else start
    recs = []
    for i, vc in enumerate(values):
        ply = start + i
        stm = 'w' if ply % 2 == 0 else 'b'
        chesso_moves = stm == colour
        v_stm = vc if chesso_moves else -vc
        fen = '4k3/8/8/8/8/8/8/4K3 %s - - 0 %d' % (stm, ply // 2 + 1)
        last = i == len(values) - 1
        rec = {'key': 'g%d' % idx, 'idx': str(idx), 'ply': str(ply), 'role': 'game', 'stm': stm, 'phase': '20',
               'pieces': str((pieces or {}).get(ply, 32)), 'castling': '0', 'terminal': '',
               'sf_raw': 'cp %d' % v_stm, 'sf_cp': str(v_stm), 'sf_mate': str((sf_mate or {}).get(ply, '')),
               'tb_wdl': '', 'tb_dtz': '', 'tb_counter': '', 'tb_flag': '', 'tb_value': '', 'v': str(v_stm),
               'nodes': '1000000', 'san': '-' if last else 'Kd1',
               'own_cp': '' if last else str((own or {}).get(ply, v_stm)), 'own_mate': '',
               'own_depth': '' if last else str(depth), 'own_ms': '' if last else '100',
               'clock_ms': '' if last else str((clock or {}).get(ply, 9000)), 'fen': fen}
        if tb and ply in tb:
            rec['tb_value'] = str(tb[ply] if chesso_moves else -tb[ply])
            rec.update(v=rec['tb_value'], tb_flag='0', tb_wdl='2', tb_dtz='5', tb_counter='0')
        recs.append(rec)
    return recs, start + len(values) - 1


class Planted:
    """A planted frame directory: census, sample, raw, refusal and confirmation files under the fixed names."""

    def __init__(self, base, frame, sha='a' * 40, pgn='b' * 64):
        self.dir = CENSUS.frame_dir(frame, base)
        os.makedirs(self.dir)
        self.sha, self.pgn, self.frame = sha, pgn, frame
        self.census, self.sample, self.raw, self.refused = [], [], [], []

    def plant(self, idx, stratum, colour, values, termination='adjudication', end='adjudication', cell=None,
              population=40, anchor='Anchor X', result=None, screen=None, **kw):
        recs, final = planted_records(idx, colour, values, **kw)
        self.raw.extend(recs)
        cell = cell or (anchor + '|' + colour if stratum == 'loss' else anchor)
        self.sample.append({'idx': str(idx), 'round': str(idx), 'stratum': stratum, 'cell': cell, 'anchor': anchor,
                            'colour': colour, 'population': str(population), 'sampled': '0',
                            'start_ply': recs[0]['ply']})
        self.census.append({'idx': str(idx), 'plies': str(final), 'termination': termination, 'end': end,
                            'eco': 'B12', 'book_line': 'a3 a6 b3 b6', 'anchor': anchor, 'colour': colour,
                            'chesso': result or {'loss': 'L', 'win': 'W'}.get(stratum, 'D'),
                            'screen': str(screen if screen is not None else (10 if stratum == 'draw' else -1))})

    def write(self, refused=(), confirm_answers=None, census_only=()):
        head = ORACLE.provenance(self.sha, self.pgn, self.frame)
        with open(os.path.join(self.dir, 'games.tsv'), 'w') as fh:
            fh.write(CENSUS.NOT_TRAINING + '\n' + ''.join('# %s\n' % h for h in head))
            fh.write('# chesso chesso-test, control 10+0.2, pgn sha256 %s\n' % self.pgn)
            fields = ['idx', 'plies', 'termination', 'end', 'eco', 'book_line', 'anchor', 'colour', 'chesso',
                      'screen']
            fh.write('\t'.join(fields) + '\n')
            for r in self.census + list(census_only):
                fh.write('\t'.join(r[f] for f in fields) + '\n')
        for r in self.sample:
            r['sampled'] = str(sum(1 for q in self.sample if q['cell'] == r['cell'] and q['stratum'] == r['stratum']))
        ORACLE.write_rows(os.path.join(self.dir, 'sample.tsv'), ['idx', 'round', 'stratum', 'cell', 'anchor',
                                                                 'colour', 'population', 'sampled', 'start_ply'],
                          self.sample, head)
        raw_head = head + ['nodes 1000000', 'tablebase none', 'frame_refused %d of %d' % (len(refused),
                                                                                          len(self.sample))]
        for stage, strata in STAGE_STRATA.items():
            ids = {r['idx'] for r in self.sample if r['stratum'] in strata}
            if not ids:
                continue
            ORACLE.write_rows(os.path.join(self.dir, 'raw_%s.tsv' % stage), ORACLE.RAW_FIELDS,
                              [r for r in self.raw if (r['idx'] in ids and r['idx'] not in refused) or
                               (stage == 'losses' and r['role'] == 'bookexit')], raw_head)
            ORACLE.write_rows(os.path.join(self.dir, 'refused_%s.tsv' % stage), ORACLE.REFUSAL_FIELDS,
                              [{'idx': i, 'stratum': 'loss', 'cell': 'Anchor X|w', 'anchor': 'Anchor X',
                                'colour': 'w', 'round': i, 'ply': 7, 'reason': 'the two FENs differ',
                                'converter_fen': 'planted one', 'pychess_fen': 'planted two'}
                               for i in refused if i in ids], head)

    def confirm(self, change=None):
        """The 10M answers: every asked position as at 1M, except those `change` maps (key -> v from the side to
        move)."""
        rows = []
        for r in CENSUS.read_tsv(os.path.join(self.dir, 'confirm.tsv')):
            v = next(x['v'] for x in self.raw if x['idx'] == r['idx'] and x['ply'] == r['ply'])
            rows.append(dict(r, v=(change or {}).get(r['key'], v), stm=r['fen'].split()[1], nodes='10000000'))
        ORACLE.write_rows(os.path.join(self.dir, 'raw_confirm.tsv'), ORACLE.RAW_FIELDS, rows,
                          ORACLE.provenance(self.sha, self.pgn, self.frame) + [
                              'nodes 10000000', 'tablebase none', 'confirm_list %s' % CENSUS.file_sha256(
                                  os.path.join(self.dir, 'confirm.tsv'))])


def self_test(argv):
    # The caller's repository stays out (S418): every variable git lists as naming a
    # repository is cleared before the self-test runs git. DEV_MANUAL.md, "Test".
    for name in subprocess.run(['git', 'rev-parse', '--local-env-vars'], check=True,
                               stdout=subprocess.PIPE, text=True).stdout.split():
        os.environ.pop(name, None)
    # And none of the caller's git configuration (S420): no global and no system file, for
    # git here and in every program the self-test starts. DEV_MANUAL.md, "Test".
    os.environ.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM='1')
    try:
        import chess  # noqa: F401
    except ImportError:
        python = argv[0] if argv else os.path.expanduser('~/.venv/chess/bin/python')
        ok = os.path.exists(python) and subprocess.run([python, '-I', '-c', 'import chess'],
                                                       capture_output=True).returncode == 0
        if not ok:
            print('S379_classify self-test: SKIPPED -- [%s] cannot import python-chess' % python)
            return SKIP
        os.execv(python, [python, '-I', os.path.abspath(__file__), '--self-test'] + argv)
    failures = []

    def expect(what, got, want):
        ok = got == want
        print('%s  %s: got %r%s' % ('ok  ' if ok else 'FAIL', what, got, '' if ok else ', want %r' % (want,)))
        if not ok:
            failures.append(what)

    # 1. The statistics. GOLDENS, arithmetic and not chess: Wilson for 0 of 10 has upper limit z^2 / (n + z^2)
    #    = 0.2775; Newcombe (1998), Statistics in Medicine 17:873, example (a), 56/70 against 48/80, method 10:
    #    0.0524 to 0.3339; Kish's n for weights 1, 1, 2 is 16 / 6.
    expect('Wilson 0/10', tuple(round(x, 4) for x in wilson(0.0, 10)), (0.0, 0.2775))
    p1, p2 = 56 / 70, 48 / 80
    d, lo, hi = newcombe(p1, wilson(p1, 70), p2, wilson(p2, 80))
    expect('Newcombe 56/70 - 48/80, method 10', (round(d, 4), round(lo, 4), round(hi, 4)), (0.2, 0.0524, 0.3339))
    expect('Kish n for 1, 1, 2', round(weighted([True, False, True], [1, 1, 2])[1], 4), round(16 / 6, 4))
    expect('weighted proportion', weighted([True, False, True], [1, 1, 2])[0], 0.75)

    tmp = tempfile.mkdtemp(prefix='s379-classify.')
    lines = []
    try:
        base = os.path.join(tmp, 's379')
        repo, msha = CENSUS.planted_method_repo(os.path.join(tmp, 'repo'), with_mark=True)
        F = Planted(base, 'A', sha=msha)
        plant = F.plant
        # 2. Planted games, one per class. Each list is v from chesso's side at chesso's and the anchor's plies in
        #    turn, from ply 4 (chesso white) -- planted labels, not positions. Chesso moves at even indices.
        plant(1, 'loss', 'w', [-150, -150, -200, -200, -400])                                    # B
        plant(2, 'loss', 'w', [0, 0, 0, 0, 0, -400, -400, -400, -400], own={8: -300})            # O: own saw it
        plant(3, 'loss', 'w', [0, 0, 0, 0, 0, -400, -400, -400, -400], clock={8: 900})           # T
        slide = [0, 0, -100, -150, -150, -200, -200, -250, -250, -300, -300, -300]
        plant(4, 'loss', 'w', slide)                                                             # L
        plant(5, 'loss', 'w', slide, own={6: 100, 8: 50, 10: 0, 12: -50})                        # V (and L)
        plant(6, 'loss', 'w', [0, 0, 0, 0, 0, -400, -400, -400, -400], own={8: 300, 10: 100})   # S
        plant(7, 'loss', 'w', [0, 0, 0, 0, 1000, -400, -400, -400, -400], sf_mate={8: 3})        # M
        plant(8, 'loss', 'w', [0, 0, 0, 0, -50])                                                 # H dispute
        plant(9, 'loss', 'w', [0, 0, 0, 0, 0, -400, -400], termination='time forfeit',
              end='time forfeit')                                                                # H at fault
        plant(10, 'loss', 'w', [0, 0, -200, -200, -250], termination='normal', end='mate')       # U: no P_l
        plant(11, 'loss', 'w', [0, 0, 0, 0, 0, -400, -400, -400, -400])                          # U at 10M
        plant(12, 'loss', 'w', [0, 0, 0, 0, 1000, 0, 0, -1000, -1000],                           # K
              pieces={8: 5, 9: 5, 10: 5, 11: 5, 12: 5}, tb={8: 1000, 9: 0, 10: 0, 11: -1000, 12: -1000})
        plant(13, 'draw', 'w', [300, 300, 300, 300, 300], termination='normal', end='draw threefold')  # R (i)
        plant(14, 'draw', 'w', [300, 300, 300, 300, 300], termination='normal', end='draw threefold')  # U at 10M
        plant(15, 'draw', 'w', [300, 300, 300, 0, 0, 0, 0], own={6: 100}, termination='normal',
              end='draw fifty')                                                                  # O
        plant(16, 'draw', 'w', [100, 100, 100], termination='adjudication', end='draw adjudication')  # no P_w
        # RP15: a draw whose final position, +150, never fell to +50: the slide confirmed by P_w >= 200 and the
        # final under 200 at 10M, so L, not U.
        plant(17, 'draw', 'w', [300, 300, 250, 250, 200, 200, 150], termination='adjudication',
              end='draw adjudication')
        # RP15: R whose own score at chesso's last move is +50: (ii) by count and interval.
        plant(18, 'draw', 'w', [300, 300, 300, 300, 300], own={6: 50}, termination='normal', end='draw threefold')
        # RP11: a screened-in draw ended by a time forfeit: not H, flagged; the same values as 15, so O.
        plant(19, 'draw', 'w', [300, 300, 300, 0, 0, 0, 0], own={6: 100}, termination='time forfeit',
              end='draw insufficient')
        # Control wins: one with a held run of four (V), one with nothing, one an anchor's forfeit (RP11).
        plant(20, 'win', 'w', [0, 0, 0, 0, 0, 0, 0, 0, 500], own={4: 200, 6: 200, 8: 200, 10: 200}, population=10)
        plant(21, 'win', 'w', [0, 0, 0, 0, 500], population=10)
        plant(22, 'win', 'w', [0, 0, 0, 0, 500], population=10, termination='time forfeit', end='time forfeit')
        # Audit draws, two of anchor X's: one holds a P_w (O), one does not.
        plant(23, 'audit', 'w', [300, 300, 300, 0, 0], population=20)
        plant(24, 'audit', 'w', [0, 0, 0], population=20)
        # RP1: a sampled loss the two replays refused: dropped, its cell weighted by 40 over the 12 scored.
        plant(25, 'loss', 'w', [0, 0, 0, 0, 0, -400, -400, -400, -400])
        # A book line lost with both colours, its exit scored in the losses stage (U6): a planted v of 35.
        F.raw.append(dict(F.raw[0], key='b0', idx='', ply='16', role='bookexit', stm='w', v='35', sf_cp='35'))
        # RP2: anchor Y's 30 screened-out draws drew no audit game; X has 20 in the census besides its two.
        census_only = [{'idx': str(100 + i), 'plies': '50', 'termination': 'adjudication',
                        'end': 'draw adjudication', 'eco': 'C2', 'book_line': 'x', 'anchor': 'Anchor Y',
                        'colour': 'b', 'chesso': 'D', 'screen': '-1'} for i in range(30)]
        census_only += [{'idx': str(200 + i), 'plies': '50', 'termination': 'adjudication',
                         'end': 'draw adjudication', 'eco': 'C2', 'book_line': 'x', 'anchor': 'Anchor X',
                         'colour': 'b', 'chesso': 'D', 'screen': '-1'} for i in range(18)]
        F.write(refused=['25'], census_only=census_only)
        ORACLE.write_rows(os.path.join(F.dir, 'pairs.tsv'), ['round', 'anchor', 'points', 'book_line'],
                          [{'round': '1', 'anchor': 'Anchor X', 'points': '0.0', 'book_line': 'a3 a6 b3 b6'}])
        ORACLE.write_rows(os.path.join(F.dir, 'bookexit.tsv'), ['key', 'pairs', 'anchors', 'book_line'],
                          [{'key': 'b0', 'pairs': '1', 'anchors': 'Anchor X', 'book_line': 'a3 a6 b3 b6'}])

        ns = lambda **kw: argparse.Namespace(**dict(dict(frame='A', base=base, syzygy=''), **kw))
        cmd_events(ns(), lines.append)
        confirm = CENSUS.read_tsv(os.path.join(F.dir, 'confirm.tsv'))
        roles = {}
        for r in confirm:
            roles.setdefault(r['idx'], []).append((r['role'], r['ply']))
        expect('confirmation of one error: before and after m_d (W1)', roles['2'], [('before', '8'), ('after', '9')])
        expect('confirmation of a slide: P_h and P_l (W1)', roles['4'], [('P_high', '6'), ('P_low', '14')])
        expect('confirmation of a draw still won at its end: the final position (W2)', roles['13'], [('final', '8')])
        expect('confirmation of a draw that ended above +50: P_w and the final position (RP15)', roles['17'],
               [('P_high', '8'), ('P_low', '10')])
        expect('tablebase positions are not asked again (U8)', '12' in roles, False)
        expect('the refused game is dropped, not asked (RP1)', '25' in roles, False)
        # The 10M answers: as at 1M, except game 11's after-m_d (cost 400 -> 50) and game 14's final (100).
        F.confirm({'g11/after': '50', 'g14/final': '100'})
        cmd_read(ns(), lines.append)
        events = {r['idx']: r for r in CENSUS.read_tsv(os.path.join(F.dir, 'events.tsv'))}
        want = {'1': 'B', '2': 'O', '3': 'T', '4': 'L', '5': 'V', '6': 'S', '7': 'M', '8': 'H', '9': 'H', '10': 'U',
                '11': 'U', '12': 'K', '13': 'R', '14': 'U', '15': 'O', '17': 'L', '18': 'R', '19': 'O', '23': 'O'}
        expect('each planted event takes its planted class', {k: v['class'] for k, v in events.items()}, want)
        expect('the screen\'s false positive is no event', '16' in events, False)
        expect('the flag matrix keeps the predicate the precedence hides: L beside V', events['5']['flags'], 'VL')
        expect('RP15: the draw that ended above +50 is flagged', events['17']['ended_early'], '1')
        expect('RP15: R under +100 goes to (ii) by count and interval', events['18']['destination'].startswith(
            '(ii) phase three by count and interval, no control test'), True)
        expect('R at +300 goes to (i)', events['13']['destination'].startswith('(i) candidate'), True)
        expect('RP11: a draw ended by a forfeit is not H', events['19']['harness'], '')
        expect('review 2, 3 (c): an interval that reaches zero goes to (iii): T in these losses',
               events['3']['destination'].startswith('(iii) noise: the difference\'s interval reaches zero'), True)
        expect('N7: an audit event is classed and takes no destination', (events['23']['class'],
                                                                          events['23']['destination'][:5]),
               ('O', 'none:'))
        expect('RP1: the refused game\'s cell weighted 40 over the 12 losses scored in it, not the 13 sampled',
               events['2']['weight'], '%.4f' % (40 / 12))
        expect('RP6: m_d\'s raw Stockfish answer and the table\'s detail', (
            events['2']['sf_raw_md'], events['12']['tb_before'], events['12']['tb_after']),
            ('cp 0', 'wdl 2 dtz 5 counter 0 flag 0 value 0', 'wdl 2 dtz 5 counter 0 flag 0 value 1000'))
        whole = '\n'.join(lines)
        for what, text in (
                ('the reading heads with the method commit', 'METHOD COMMIT %s' % F.sha),
                ('the reading says S018 used the old Engine', 'S018\'s figures'),
                ('RP1: the refused game is named with its ply and both FENs',
                 'game 25, loss, Anchor X, chesso w, round 25, first difference at ply 7'),
                ('RP1: refused games are not a random subset', 'not a random subset'),
                ('RP11: the anchor\'s forfeit in a control win is flagged, by name',
                 'game 22, win, Anchor X, chesso w, time forfeit, chesso W'),
                ('RP2: the whole screened-out population, 50', 'times the frame\'s whole screened-out population 50'),
                ('RP2: the anchor with no audit game is named', 'drew no audit game: Anchor Y'),
                ('RP15: the draws compared too, and the comparisons counted', 'comparisons made in frame A: 10'),
                ('no correction for multiplicity', 'no correction for multiplicity'),
                ('the book exit\'s v is printed', 'v 35 (w to move)'),
                ('(g) routes the forfeit to (i)', 'class H: (i) candidate: harness termination: time forfeit'),
                ('N7: the audit is said to be for comparison only', 'its classes are shown for comparison only'),
                ('rule (f) not decided yet: frame A alone, no addition', 'RULE (f): not decided yet')):
            expect(what, text in whole, True)
        expect('RP10: adjudication disputes per pairing, X\'s losses 1 of 12', any(
            l.startswith('  losses') and 'Anchor X' in l and '1 of  12 sampled' in l for l in lines), True)

        # 3. RP3 (c): a class whose Newcombe lower end is above zero goes to (ii). Twelve losses, each T (one error
        #    begun under a tenth of the clock), against four control wins with no T.
        G = Planted(base, 'B', sha=msha)
        for i in range(12):
            G.plant(i, 'loss', 'w', [0, 0, 0, 0, 0, -400, -400, -400, -400], clock={8: 900}, population=12)
        for i in range(12, 16):
            G.plant(i, 'win', 'w', [0, 0, 0, 0, 500], population=4)
        G.write()
        cmd_events(ns(frame='B'), lines.append)
        G.confirm()
        # Review 3: frame B is never classified before the (f) decision is committed.
        expect('review 3: frame B read with no --f-sha is refused', _last_refusal(
            lambda: cmd_read(ns(frame='B'), lines.append)).startswith('frame B is classified only under the (f)'),
            True)
        # The (f) decision, committed once after frame A's reading: here no category is added.
        f_none = CENSUS.planted_f(repo, 'planted at 14:40\n\nf-none: no ten O events share a predicate')
        routed = []
        cmd_read(ns(frame='B', f_sha=f_none, root=repo), routed.append)
        t_line = [l for l in routed if l.startswith('  T  losses')]
        expect('RP3 (c): T in losses against the control, lower end above zero, goes to (ii)',
               (len(t_line), t_line[0].endswith('(ii) phase three: the difference\'s interval is above zero')
                if t_line else None), (1, True))
        events_b = CENSUS.read_tsv(os.path.join(G.dir, 'events.tsv'))
        expect('RP3 (c): and every T event\'s destination says (ii)',
               {e['destination'] for e in events_b}, {'(ii) phase three: the difference\'s interval is above zero'})

        # 4. The headers decide what is read (RP7): another node count, another PGN, a start ply the sample does not
        #    hold, a missing stage and a game neither scored nor refused are each refused.
        def refused_with(mutate, what):
            path = os.path.join(F.dir, 'raw_losses.tsv')
            with open(path) as fh:
                kept = fh.read()
            with open(path, 'w') as fh:
                fh.write(mutate(kept))
            try:
                expect('RP7: refused, %s' % what, _refused(lambda: cmd_events(ns(), lines.append)), True)
            finally:
                with open(path, 'w') as fh:
                    fh.write(kept)
        refused_with(lambda t: t.replace('# nodes 1000000', '# nodes 500000'), 'another node count')
        refused_with(lambda t: t.replace('# pgn ' + F.pgn, '# pgn ' + 'c' * 64), 'another PGN')
        refused_with(lambda t: t.replace('# tablebase none', '# tablebase /elsewhere'), 'another tablebase')
        refused_with(lambda t: '\n'.join(l for l in t.splitlines() if not l.startswith('g2\t2\t4\t')) + '\n',
                     'a game whose first ply is not the sample\'s')
        refused_with(lambda t: '\n'.join(l for l in t.splitlines() if not l.startswith('g3\t')) + '\n',
                     'a game neither scored nor refused')
        os.rename(os.path.join(F.dir, 'raw_wins.tsv'), os.path.join(F.dir, 'raw_wins_1of2.tsv'))
        expect('RP5: a split stage missing a part is refused', _refused(lambda: cmd_events(ns(), lines.append)), True)
        os.rename(os.path.join(F.dir, 'raw_wins_1of2.tsv'), os.path.join(F.dir, 'raw_wins.tsv'))
        os.rename(os.path.join(G.dir, 'raw_confirm.tsv'), os.path.join(G.dir, 'kept.tsv'))
        expect('a missing confirmation is refused', 'confirmation has not run' in _last_refusal(
            lambda: cmd_read(ns(frame='B', f_sha=f_none, root=repo), lines.append)), True)
        os.rename(os.path.join(G.dir, 'kept.tsv'), os.path.join(G.dir, 'raw_confirm.tsv'))

        # 5. N5: a confirmation list the raw files no longer give, or a confirmation made from another list, or
        #    one whose record holds another position, is refused.
        list_path = os.path.join(F.dir, 'confirm.tsv')
        with open(list_path) as fh:
            kept_list = fh.read()
        listed = CENSUS.read_tsv(list_path)
        head_l = [l[2:] for l in kept_list.splitlines() if l.startswith('# ') and not l.startswith('# S379')]
        ORACLE.write_rows(list_path, CONFIRM_FIELDS, [dict(r, ply=int(r['ply']) + 2) if i == 0 else r
                                                      for i, r in enumerate(listed)], head_l)
        stale = []
        expect('N5: a confirmation list the raw files no longer give (a ply moved) is refused, as stale',
               (_refused(lambda: cmd_read(ns(), stale.append)), 'run `events` again' in (
                   _last_refusal(lambda: cmd_read(ns(), stale.append)))), (True, True))
        with open(list_path, 'w') as fh:
            fh.write(kept_list.replace('\n', '\n# the same rows, another file\n', 1))
        expect('N5: a confirmation made from another list (the same rows, another sha256) is refused',
               _refused(lambda: cmd_read(ns(), lines.append)), True)
        with open(list_path, 'w') as fh:
            fh.write(kept_list)
        confirm_path = os.path.join(F.dir, 'raw_confirm.tsv')
        with open(confirm_path) as fh:
            kept_confirm = fh.read()
        rows_c = CENSUS.read_tsv(confirm_path)
        swapped = [dict(r, fen=rows_c[1]['fen']) if r['key'] == rows_c[0]['key'] else r for r in rows_c]
        head_c = [l[2:].rstrip('\n') for l in kept_confirm.splitlines(True) if l.startswith('# ') and
                  not l.startswith('# S379')]
        ORACLE.write_rows(confirm_path, ORACLE.RAW_FIELDS, swapped, head_c)
        expect('N5: a confirmation record holding another position is refused',
               _refused(lambda: cmd_read(ns(), lines.append)), True)
        with open(confirm_path, 'w') as fh:
            fh.write(kept_confirm)

        # 6. N1, review 3: frame A was read before the (f) commit, frame B under it; the frames side by side refuse
        #    and name frame A. Frame A's final reading takes the (f) commit too, and names both commits.
        try:
            cmd_side(ns(), [].append)
            expect('N1: side refuses frames in two (f) states', 'read', 'Refused')
        except Refused as exc:
            expect('N1: side refuses frames in two (f) states, naming frame A to classify again',
                   'classify frame A again with --f-sha %s' % f_none in str(exc), True)
        expect('N1: the method commit is no (f) commit', _refused(lambda: cmd_read(ns(f_sha=msha, root=repo),
                                                                                   lines.append)), True)
        final_a = []
        cmd_read(ns(f_sha=f_none, root=repo), final_a.append)
        events_a = {r['idx']: r for r in CENSUS.read_tsv(os.path.join(F.dir, 'events.tsv'))}
        expect('N1: frame A\'s final reading names both commits, f-none adding nothing', (
            'METHOD COMMIT %s' % msha in final_a, any(l.startswith('RULE (f) COMMIT %s: no category added' % f_none)
                                                    for l in final_a)), (True, True))
        expect('N1: the events file records both; the classes unchanged by f-none', (
            header_values(os.path.join(F.dir, 'events.tsv'), 'f_commit'),
            {k: v['class'] for k, v in events_a.items()} == want), ([f_none], True))

        # 7. The frames side by side, with the comparisons in all (RP14), now under one (f) commit.
        side = []
        cmd_side(ns(), side.append)
        expect('side by side: both frames, one column each, 12 losses in each', any(
            l.startswith('n     12') and l.split()[1:] == ['12', '12'] for l in side), True)
        expect('side by side: the comparisons in all (RP14)', 'comparisons made in all: 15, each at 95 %; no '
               'correction for multiplicity is applied (U2, RP14)' in side, True)
        expect('side by side: the one (f) commit named', 'RULE (f) COMMIT %s' % f_none in side, True)

        # 8. Review 3: an addition. A second planted repository, its method commit, and alternative (f) commits on
        #    branches -- test machinery only: the method forbids a trial on a side branch, and the dry run below is
        #    how the count is seen before the one commit. A predicate that holds on 9 of frame A's events classed
        #    O, and one that holds on 10. Frame A: ten losses classed O (one error of 400 that chesso's own -300
        #    had seen), one of them begun on 8000 ms where the others had 9000, and two control wins; frame B: two
        #    losses, one alike.
        repo2, msha2 = CENSUS.planted_method_repo(os.path.join(tmp, 'repo2'), with_mark=True)
        base2 = os.path.join(tmp, 's379b')
        A2, B2 = Planted(base2, 'A', sha=msha2), Planted(base2, 'B', sha=msha2)
        for i in range(10):
            A2.plant(i, 'loss', 'w', [0, 0, 0, 0, 0, -400, -400, -400, -400], own={8: -300},
                     clock={8: 8000 if i == 0 else 9000}, population=10)
        for i in range(10, 12):
            A2.plant(i, 'win', 'w', [0, 0, 0, 0, 500], population=2)
        # One audit draw in O on which both predicates hold: it is never counted, so 9 stay 9 (U5).
        A2.plant(12, 'audit', 'w', [300, 300, 300, -100, -100, -100, -100], own={6: -300}, population=5)
        B2.plant(0, 'loss', 'w', [0, 0, 0, 0, 0, -400, -400, -400, -400], own={8: -300}, population=2)
        B2.plant(1, 'loss', 'w', [0, 0, 0, 0, 0, -400, -400, -400, -400], own={8: 300, 10: 100}, population=2)
        B2.plant(2, 'win', 'w', [0, 0, 0, 0, 500], population=1)
        for P in (A2, B2):
            P.write()
            cmd_events(ns(frame=P.frame, base=base2), lines.append)
            P.confirm()
        cmd_read(ns(base=base2), lines.append)
        git2 = CENSUS.planted_git(repo2)
        subprocess.run(git2 + ['checkout', '-q', '-b', 'nine'], check=True, capture_output=True)
        f9 = CENSUS.planted_f(repo2, 'f-category: X seen and lost\n'
                                     'f-predicate: md_cost >= 400 and own_md <= -300 and md_clock_ms >= 8500')
        nine = []
        expect('review 3: a predicate on 9 of frame A\'s O events, and on one audit event in O, is refused', _refused(
            lambda: cmd_read(ns(base=base2, f_sha=f9, root=repo2), nine.append)), True)
        expect('review 3: and the count printed is 9, the audit event not counted', any(
            'holds on 9 of frame A\'s events classed O without it, audit events excluded' in l for l in nine), True)
        # Review 4: frame B under that addition is refused too, its count read from frame A's records.
        nine_b = []
        expect('review 4: frame B read under an addition on 9 of frame A\'s O events is refused, counted on A',
               ('fewer than 10' in _last_refusal(lambda: cmd_read(ns(frame='B', base=base2, f_sha=f9, root=repo2),
                                                                   nine_b.append)),
                any(l.startswith('rule (f): the predicate holds on 9 of frame A') for l in nine_b)), (True, True))
        subprocess.run(git2 + ['checkout', '-q', 'main'], check=True, capture_output=True)
        subprocess.run(git2 + ['checkout', '-q', '-b', 'ten'], check=True, capture_output=True)
        # Review 4: the dry run, before the one commit, on the working tree's uncommitted section: the same count
        # line the committed read prints, and nothing written in the tree or the output directory.
        ten_text = 'f-category: X seen and lost\nf-predicate: md_cost >= 400 and own_md <= -300'
        step2 = os.path.join(repo2, 'adocs', 'plan_current', CENSUS.STEP_FILE)
        with open(step2) as fh:
            committed = fh.read()
        with open(step2, 'w') as fh:
            fh.write(committed[:committed.index(CENSUS.F_HEADING)] + CENSUS.F_HEADING + '\n\n' + ten_text + '\n')

        def snapshot():
            out = {}
            for top in (base2, repo2):
                for folder, dirs, files in os.walk(top):
                    dirs[:] = [d for d in dirs if d != '.git']
                    for name in files:
                        full = os.path.join(folder, name)
                        out[full] = CENSUS.file_sha256(full)
            return out
        before = snapshot()
        dry = []
        cmd_f_dry(ns(base=base2, root=repo2), dry.append)
        expect('review 4: the dry run writes nothing, in the tree or the output directory', snapshot() == before,
               True)
        expect('review 4: the dry run is frame A\'s alone', 'frame A alone' in _last_refusal(
            lambda: cmd_f_dry(ns(frame='B', base=base2, root=repo2), lines.append)), True)
        f10 = CENSUS.planted_f(repo2, ten_text)
        ten = []
        cmd_read(ns(base=base2, f_sha=f10, root=repo2), ten.append)
        expect('review 4: the dry run printed the count line the committed read prints', [
            l for l in dry if l.startswith('rule (f):')], [l for l in ten if l.startswith('rule (f):')])
        events_a2 = CENSUS.read_tsv(os.path.join(A2.dir, 'events.tsv'))
        expect('review 3: a predicate on 10 passes, and the count is printed', (
            any('holds on 10 of frame A' in l for l in ten), sorted({e['class'] for e in events_a2})), (True, ['X']))
        expect('the audit event is classed O before (f) and X after, and takes no destination (N7)', [
            (e['class_before'], e['class'], e['destination'][:5]) for e in events_a2 if e['stratum'] == 'audit'],
            [('O', 'X', 'none:')])
        events_a2 = [e for e in events_a2 if e['stratum'] != 'audit']
        fixed = ('(ii) phase three by count and interval, no control test: a class added under rule (f), its '
                 'destination fixed before the class existed (review 3)')
        cmd_read(ns(frame='B', base=base2, f_sha=f10, root=repo2), lines.append)
        events_b2 = {e['idx']: e for e in CENSUS.read_tsv(os.path.join(B2.dir, 'events.tsv'))}
        expect('review 3: an added class\'s events carry the (ii) destination fixed before it existed', (
            {e['destination'] for e in events_a2}, events_b2['0']['class'], events_b2['0']['destination'],
            events_b2['1']['class']), ({fixed}, 'X', fixed, 'S'))
        # Review 4: a frame read under one (f) commit refuses another, naming the file and both commits. A second
        #    (f) commit with the same decision, on its own branch from the method commit.
        subprocess.run(git2 + ['checkout', '-q', 'main'], check=True, capture_output=True)
        subprocess.run(git2 + ['checkout', '-q', '-b', 'again'], check=True, capture_output=True)
        f10b = CENSUS.planted_f(repo2, 'the same decision, committed again\n\n' + ten_text)
        other = _last_refusal(lambda: cmd_read(ns(base=base2, f_sha=f10b, root=repo2), lines.append))
        expect('review 4: frame A, read under one (f) commit, refuses another, naming the file and both commits', (
            os.path.join(A2.dir, 'events.tsv') in other, f10 in other, f10b in other), (True, True, True))
        expect('review 4: nor is it read again with no (f) commit', 'a frame is read under one (f) commit' in
               _last_refusal(lambda: cmd_read(ns(base=base2), lines.append)), True)
        subprocess.run(git2 + ['checkout', '-q', 'ten'], check=True, capture_output=True)
        side2 = []
        cmd_side(ns(base=base2), side2.append)
        expect('review 3: the frames side by side under the one (f) commit, its class in the table', (
            'RULE (f) COMMIT %s' % f10 in side2, any(l.startswith('X ') for l in side2)), (True, True))
        if os.environ.get('S379_SHOW'):
            print('\n'.join(lines + side + side2))
    except Exception:  # noqa: BLE001 -- printed whole and counted
        traceback.print_exc()
        failures.append('an exception')
        print('\n'.join(lines[-40:]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print('%d failure(s)' % len(failures))
    return 1 if failures else 0


def _last_refusal(call):
    try:
        call()
    except Refused as exc:
        return str(exc)
    return ''


def _refused(call):
    try:
        call()
    except Refused:
        return True
    return False


def main(argv):
    if argv[:1] == ['--self-test']:
        return self_test(argv[1:])
    p = CENSUS.marked_parser('S379-CLASSIFY-FAILED')(description=__doc__,
                                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest='mode', required=True)
    sub.add_parser('side')
    for mode in ('events', 'read', 'f-dry'):
        q = sub.add_parser(mode)
        q.add_argument('--frame', choices=sorted(CENSUS.FRAME_PGN), required=True)
        if mode == 'read':
            q.add_argument('--f-sha', help='the (f) commit: required for frames B and C, and for frame A\'s final read')
    args = p.parse_args(argv)
    lines = []

    def sink(line):
        print(line, flush=True)
        lines.append(line)
    try:
        {'events': cmd_events, 'read': cmd_read, 'side': cmd_side, 'f-dry': cmd_f_dry}[args.mode](args, sink)
    except Refused as exc:
        print('S379-CLASSIFY-FAILED %s: %s' % (args.mode, exc), flush=True)
        return 1
    except BaseException as exc:  # noqa: BLE001 -- the marker is the run's last action whatever ended it
        traceback.print_exc()
        print('S379-CLASSIFY-FAILED %s: %s: %s' % (args.mode, type(exc).__name__, exc), flush=True)
        return 1
    if args.mode in ('read', 'side'):
        target = (os.path.join(CENSUS.frame_dir(args.frame), 'reading.txt') if args.mode == 'read'
                  else os.path.join(CENSUS.OUT_DIR, 'side.txt'))
        with open(target, 'w', encoding='utf-8') as fh:
            fh.write('\n'.join(lines) + '\n')
    print('S379-CLASSIFY-DONE %s' % args.mode, flush=True)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
