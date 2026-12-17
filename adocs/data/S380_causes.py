#!/usr/bin/env python3
"""S380: why the anchors disagree -- the method's gate, its zero-cost analyses, O's driver and the readings of O,
E1, E2 and E3. Every figure it prints is a diagnostic and never R.

    python3 -I adocs/data/S380_causes.py gate   --method SHA
    python3 -I adocs/data/S380_causes.py zero   --method SHA --run claim=DIR --run second=DIR [--run pooled10=DIR]
                                                [--run pooled30=DIR] [--probe DIR=RECORD]... --out FILE
    ~/.venv/chess/bin/python -I adocs/data/S380_causes.py oracle --method SHA --run TAG=DIR... --out-dir DIR
                                                [--workers 6] [--resume] (--calibrate 60 | --price TSV --part K)
    python3 -I adocs/data/S380_causes.py o-read --method SHA --run TAG=DIR... --raw TSV... [--s379-raw TSV...] --out FILE
    python3 -I adocs/data/S380_causes.py e1     --method SHA --probe DIR=RECORD... --run claim=DIR [--run second=DIR]
                                                [--run pooled10=DIR] [--run pooled30=DIR] --set nine|sixteen --out FILE
    python3 -I adocs/data/S380_causes.py e2     --method SHA --run claim=DIR --out FILE
    python3 -I adocs/data/S380_causes.py e3     --method SHA --run claim=DIR --zero FILE --out FILE
    python3 -I adocs/data/S380_causes.py count  --method SHA FILE... --out FILE
    python3 -I adocs/data/S380_causes.py counts --method SHA --unit STAGE:UNIT --pgn PGN --rounds N --pairings N
    python3 -I adocs/data/S380_causes.py unit   --method SHA --unit STAGE:UNIT --event query|launch|valid|void [--note X]
    python3 -I adocs/data/S380_causes.py option-check --name N --type T --default D   < an engine's uci answer
  Every data-opening mode takes --supersede "<the coordinator's reason>" (review 1, F2 (ii)); E1, E2 and E3 read
  their units' first valid runs from .tuning/s380/ledger.tsv.
    python3 -I adocs/data/S380_causes.py --self-test

Written 2026-12-03 for S380 (`S380_why_the_anchors_disagree.md`, its method (a) to (f)) while S375's extension held
the machine; tested on planted games only. Nothing here opens a game file before its mode has proved the method
commit (`gate`, method (e)): an ancestor of HEAD whose step file holds the method, and whose method text, from
"## Method, fixed before any game file is opened" to the end marker, is the working tree's to the byte.

WHAT IT COMPUTES (method (c)). Every game is read by S379's census parser (`S379_census.py`, imported, never edited);
each game's book line is its `{book}` moves. Before any statistic each run's pairings are grouped by identical line
sets (P1); a run whose sets overlap only in part is resampled within each pairing and flagged first. The bootstrap
draws each group's lines with replacement, B = 2000 replicates, seeds fixed below. Point solves are ordo's (`ordo -q
-p <pgn> -o <out> -a <list> -A <anchor> -W -D`, no `-s`); each replicate's solves come from this file's fit: ratings
and a white advantage set so that every player's expected score is its actual one and White's is White's, the
expected score of one game the logistic at ordo's scale (76 % at 202) of the difference plus the white advantage --
ordo's default solve, which the fit reproduces within FORMULA_TOLERANCE or the run's intervals read "not separated
(solver)". Q and tau squared are DerSimonian and Laird's (S152's reader, imported); an adjustment's verdict is
Delta tau squared = tau squared before less after, its percentile interval over the replicates, the variances the
bootstrap's. Verdict words by kind are VERDICT_WORDS; every verdict line has the form
`VERDICT | part | set | control | kind | word | statistic`, and `count` counts them.

O (method (c) C4c, C5b) is S379's oracle module, imported and never edited (`S379_oracle.py`: `value_of`, its
tablebase and no-legal-move rules, its refusals, `run_items`, `positions_of`, `book_exit`), every position cold
(`ucinewgame` before each, S379's `per_position`). It needs python-chess: run it with `~/.venv/chess/bin/python`.

No chess judgement: every value comes from ordo's arithmetic, Stockfish, the tablebase or python-chess's rules.
Stdlib only, but for O.
"""

import argparse
import contextlib
import functools
import hashlib
import importlib.util
import itertools
import math
import os
import random
import re
import statistics
import subprocess
import sys
import tempfile
import time

# No __pycache__/ left by the suite (S418): the self-test re-runs this file
# under CHESSO_CHESS_PYTHON for its oracle section, without the -B ctest
# starts it with, and the stage's tests start it with -I alone.
sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def _load(name, path):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


CENSUS = _load('S379_census', os.path.join(HERE, 'S379_census.py'))
S152 = _load('S152_gauntlet_reading', os.path.join(HERE, 'S152_gauntlet_reading.py'))
S267 = S152.S267

# ------------------------------------------------------------------------------------------- fixed by the method

STEP_ID = 'S380'
STEP_GLOB = re.compile(r'^adocs/plan_(?:todo|current|done)/S380_[^/]*\.md$')
METHOD_START = '## Method, fixed before any game file is opened'
METHOD_END = '<!-- S380: end of the method.'
B = 2000                       # replicates (c); the covariance of C6 rests on the same
SEED = 380                     # every random draw below starts from SEED and a fixed label
FORMULA_TOLERANCE = 0.15       # P12: the fit against ordo's printed solve
PERM_DRAWS = 20000             # P3: permutations drawn above n = 9; all of them at 9 or under
PERM_ALL_MAX = 9
Z76 = 202.0                    # ordo's scale: 76 % at 202 (`ordo -h`, `-z`)
K_LOG = Z76 / math.log10(0.76 / 0.24)
SIGMA_NORMAL = Z76 / statistics.NormalDist().inv_cdf(0.76)
DISPUTE_RESIGN = -100          # C4c: a resignation with v from the loser's side at -100 or better
DISPUTE_DRAW = 200             # C4c: a draw with |v| at 200 or more
FORFEIT_PCT = 1.0              # DEC-075, per arm's own games (ruling 4)
LEFT, RIGHT = 'Leorik 2.4', 'Weiss 1.1'   # the bridges (C1b)
C5C_ANCHORS = (('Leorik 2.1', -82.8), ('Leorik 2.4', 58.1))   # the claim's two largest offsets (C5c)
CLAIM_NAME = 'chesso-0178dd8'
CLAIM_BINARY_SHA256 = 'e2841017c47c8fd7b9f35bfc3c09751e0bfbea4dc7df275a7ae0fc52bb9af4ca'
CLAIM_R = 3034.87              # S152's R at 10+0.2 (E3's offsets)
CLAIM_SPREAD_L24_L21 = 140.9
# E2's twins (C1d): uci name in the stage's PGN for the default and the changed arm, the anchor's list name.
E2_TWINS = (('Stash v30.0', 'Stash v30.0 MO20', 'Stash 30.0'),
            ('FabChess v1.16 BMI2', 'FabChess v1.16 BMI2 MO5', 'FabChess 1.16'),
            ('Weiss 1.1', 'Weiss 1.1 TB345', 'Weiss 1.1'))
VERDICT_WORDS = {
    'adjustment': ('shown to remove', 'shown to add', 'not shown', 'not separated'),
    'paired experiment': ('shown', 'not shown', 'not playable here', 'not separated'),
    'test': ('shown', 'not shown', 'not separated'),
    'replay': ('persists', 'regresses', 'not separated'),
}
COUNTED_KINDS = ('adjustment', 'paired experiment', 'test', 'replay')
NOT_R = ('# S380: DIAGNOSTIC, NOT R. No figure in this file is chesso\'s rating; every re-solve, re-anchored mean '
         'and share is a diagnostic (S380 (a)).')
NOT_TRAINING = '# Never a training, tuning or fitting input, now or later (DEC-016).'


Refused = CENSUS.Refused   # one refusal for this file and the parser it reads games with


def file_sha256(path):
    return CENSUS.file_sha256(path)


# Every script a data-opening mode runs or imports, as paths in the tree (F2 (i)): each must be HEAD's blob.
SCRIPT_PATHS = ('adocs/data/S380_causes.py', 'adocs/data/S380_stage.sh', 'adocs/data/S379_census.py',
                'adocs/data/S379_oracle.py', 'adocs/data/S152_gauntlet_reading.py', 'adocs/data/S267_gauntlet_reading.py',
                'adocs/data/S152_select.py', 'adocs/data/S152_load_census.py', 'tools/ccrl_rating.py',
                'tools/error_profile.py', 'tools/forfeit_report.py', 'adocs/data/S380_probes.tsv')
SCRIPTS = {os.path.basename(p): file_sha256(os.path.join(ROOT, p)) for p in SCRIPT_PATHS
           if os.path.exists(os.path.join(ROOT, p))}


_MEMO = {}


def scripts_at_head(root=ROOT):
    """F2 (i): every script this mode runs or imports is HEAD's blob, byte for byte, or Refused. Asked again within
    one process for the same HEAD and the same files, the answer is the one given (the checks are many git calls)."""
    memo = ('blobs', root, _git(root, 'rev-parse', 'HEAD')[1], tuple(file_sha256(os.path.join(ROOT, p_))
                                                                   if os.path.exists(os.path.join(ROOT, p_)) else ''
                                                                   for p_ in SCRIPT_PATHS))
    if memo in _MEMO:
        return
    _scripts_at_head(root)
    _MEMO[memo] = True


def _scripts_at_head(root):
    for rel in SCRIPT_PATHS:
        p = subprocess.run(['git', '-C', root, 'show', 'HEAD:' + rel], capture_output=True)
        here = os.path.join(ROOT, rel)
        if p.returncode != 0:
            raise Refused('%s is not committed at HEAD: the code is part of the pre-registration' % rel)
        if not os.path.exists(here) or hashlib.sha256(p.stdout).hexdigest() != file_sha256(here):
            raise Refused('%s differs from HEAD\'s blob: commit it, or run the committed one' % rel)


def list_inputs(root):
    return [os.path.join(root, 'references.tsv')] + [os.path.join(root, 'adocs', 'data', f) for f in (
        'S152_anchor_ratings_2026-11-28.tsv', 'S375_ccrl_window_2026-11-28.tsv')]


# ------------------------------------------------------------------------------------------- the ledger (F2 (ii))

def ledger_path(root):
    return os.path.join(root, '.tuning', 's380', 'ledger.tsv')


LEDGER_FIELDS = ('time', 'unit', 'event', 'key', 'head', 'scripts', 'inputs', 'note', 'extra')


def ledger_rows(root):
    path = ledger_path(root)
    if not os.path.exists(path):
        return []
    with open(path, encoding='utf-8') as fh:
        return [dict(zip(LEDGER_FIELDS, l.rstrip('\n').split('\t'))) for l in fh if l.strip() and not l.startswith('#')]


def ledger_append(root, unit, event, method=None, inputs=(), note='', hashed=False, extra=''):
    """One row, keyed by the sha256 of the gated method text (N3), never by a sha a caller passes. `hashed` adds each
    input's sha256; an intent row names its inputs only, before any is opened (N4)."""
    path = ledger_path(root)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    _, head = _git(root, 'rev-parse', 'HEAD')
    scripts = ','.join('%s=%s' % kv for kv in sorted(SCRIPTS.items()))
    ins = ','.join(('%s=%s' % (os.path.basename(p), file_sha256(p)[:16])) if hashed and os.path.isfile(p) else
                   os.path.basename(p) for p in inputs)
    with open(path, 'a', encoding='utf-8') as fh:
        fh.write('\t'.join((time.strftime('%Y-%m-%dT%H:%M:%S'), unit, event, method_key(root), head.strip(), scripts,
                            ins, note.replace('\t', ' ').replace('\n', ' '),
                            extra.replace('\t', ' ').replace('\n', ' '))) + '\n')


def ledger_open(args, method, unit, inputs):
    """A data-opening run's intent, written before any data is opened: refused when the unit's first run under this
    method ran other scripts, unless --supersede gives the coordinator's reason. A run that ended without an outcome
    may be run again under the same scripts (N4)."""
    key = method_key(args.root)
    mine = ','.join('%s=%s' % kv for kv in sorted(SCRIPTS.items()))
    first = [r_ for r_ in ledger_rows(args.root) if r_['unit'] == unit and r_['key'] == key and r_['event'] == 'opened']
    reason = getattr(args, 'supersede', None)
    if first and first[0]['scripts'] != mine:
        if not reason:
            raise Refused('%s was first run under other scripts (%s): run again only with --supersede "<the '
                          'coordinator\'s reason>"' % (unit, first[0]['time']))
        ledger_append(args.root, unit, 'supersede', method, inputs, reason)
    ledger_append(args.root, unit, 'opened', method, inputs)


def ledger_close(args, method, unit, note, inputs=()):
    ledger_append(args.root, unit, 'done', method, inputs, note, hashed=True)


def ledger_history(root, method=None):
    """Every rerun under other scripts and every void by ruling (review 4, F1), for the reading."""
    key = method_key(root)
    out = []
    for r_ in ledger_rows(root):
        if r_['key'] == key and r_['event'] == 'supersede':
            out.append('%s %s superseded: %s' % (r_['time'], r_['unit'], r_['note']))
        if r_['key'] == key and r_['event'] == 'void' and r_.get('extra', '').startswith('ruling: '):
            out.append('%s %s void by ruling (%s): %s' % (r_['time'], r_['unit'], r_['note'], r_['extra'][8:]))
    return out


OUTCOMES = ('valid', 'void', 'abandon')


def unit_state(root, method, unit):
    """A stage's unit (N1): (its valid runs' directories, its voids -- an abandoned launch counts as one --, its
    launches with no outcome yet) under this method's text."""
    key = method_key(root)
    rows = [r_ for r_ in ledger_rows(root) if r_['unit'] == unit and r_['key'] == key]
    done = {r_['note'] for r_ in rows if r_['event'] in OUTCOMES}
    pending = [r_['note'] for r_ in rows if r_['event'] == 'launch' and r_['note'] not in done]
    return ([r_['note'] for r_ in rows if r_['event'] == 'valid'],
            sum(1 for r_ in rows if r_['event'] in ('void', 'abandon')), pending)


# ------------------------------------------------------------------------------------------- the method's gate

def _git(root, *args):
    p = subprocess.run(['git', '-C', root] + list(args), capture_output=True, text=True)
    return p.returncode, p.stdout


def method_text(text):
    """The method's text: from METHOD_START to the line that starts METHOD_END, both included; None without both."""
    i = text.find('\n' + METHOD_START + '\n')
    if i < 0:
        return None
    j = text.find('\n' + METHOD_END, i)
    if j < 0:
        return None
    k = text.find('\n', j + 1)
    return text[i + 1:(k if k >= 0 else len(text))]


def accepts_text(text):
    """The `accepts:` field, from its line to the next header field (review 1, F2 (v))."""
    m = re.search(r'^accepts:.*?(?=^[a-z_]+:)', text, re.M | re.S)
    return m.group(0) if m else None


def step_here(root):
    here = []
    for d in ('plan_todo', 'plan_current', 'plan_done'):
        base = os.path.join(root, 'adocs', d)
        if os.path.isdir(base):
            here += [os.path.join(base, n) for n in os.listdir(base) if n.startswith('S380_') and n.endswith('.md')]
    if len(here) != 1:
        raise Refused('the working tree holds %d S380 step files, not one' % len(here))
    with open(here[0], encoding='utf-8') as fh:
        return here[0], fh.read()


def excludes_text(text):
    m = re.search(r'^excludes:.*?(?=^[a-z_]+:)', text, re.M | re.S)
    return m.group(0) if m else None


def gated(text):
    """The text the method commit fixes (review 3, R1): the method between its marks, the accepts and the excludes."""
    m, a, x = method_text(text), accepts_text(text), excludes_text(text)
    return None if m is None or a is None or x is None else m + '\n' + a + '\n' + x


def method_key(root):
    """R1: the ledger is one history for the step, whatever the method's text; the column holds this constant."""
    return 'S380'


def method_commit(sha, root=ROOT):
    """R1: the method commit is the earliest ancestor of HEAD whose step file carries the end-of-method marker. The
    working tree's gated text (the method, the accepts block, the excludes block) must equal that commit's, and no
    later commit may have changed it; a --method that is not that commit is refused, and so is a run outside the
    repository's main worktree. A revision of the method after its commit needs the coordinator's ruling and a change
    to this rule in the open, not a flag."""
    if not sha or not re.fullmatch(r'[0-9a-f]{7,40}', sha):
        raise Refused('--method %r is not a commit sha' % sha)
    _, gd = _git(root, 'rev-parse', '--absolute-git-dir')
    _, cd = _git(root, 'rev-parse', '--git-common-dir')
    if os.path.realpath(os.path.join(root, cd.strip())) != os.path.realpath(gd.strip()):
        raise Refused('%s is a linked worktree: stages and readers run only from the main worktree' % root)
    rc, full = _git(root, 'rev-parse', '--verify', '--quiet', sha + '^{commit}')
    if rc != 0:
        raise Refused('--method %s names no commit of %s' % (sha, root))
    full = full.strip()
    path, text = step_here(root)
    mine = gated(text)
    if mine is None:
        raise Refused('%s holds no method between its marks, or no accepts or excludes block' % path)
    memo = ('gate', root, full, _git(root, 'rev-parse', 'HEAD')[1], mine)
    if memo in _MEMO:
        return _MEMO[memo]
    _, log = _git(root, 'log', '--reverse', '--format=%H', 'HEAD', '--', ':(glob)adocs/plan_*/S380_*.md')
    marked, fixed = None, None
    for c in log.split():
        _, names = _git(root, 'ls-tree', '-r', '--name-only', c, 'adocs')
        paths = [n for n in names.splitlines() if STEP_GLOB.match(n)]
        got = gated(_git(root, 'show', '%s:%s' % (c, paths[0]))[1]) if len(paths) == 1 else None
        if marked is None:
            if got is not None:
                marked, fixed = c, got
            continue
        if got != fixed:
            raise Refused('the method was changed after its commit %s, in %s: a revision needs the coordinator\'s '
                          'ruling and a change to the rule, not a flag' % (marked[:12], c[:12]))
    if marked is None:
        raise Refused('no ancestor of HEAD carries the end-of-method marker')
    if mine != fixed:
        raise Refused('the working tree\'s method differs from its commit %s\'s' % marked[:12])
    if full != marked:
        raise Refused('--method %s is not the method commit %s, the earliest that carries the marker'
                      % (full[:12], marked[:12]))
    _MEMO[memo] = full
    return full


# ------------------------------------------------------------------------------------------- distributions

def _gammainc_lower(a, x):
    """The regularized lower incomplete gamma P(a, x): its series below a + 1, its continued fraction above."""
    if x <= 0:
        return 0.0
    lg = math.lgamma(a)
    if x < a + 1:
        term = total = 1.0 / a
        n = a
        for _ in range(10000):
            n += 1
            term *= x / n
            total += term
            if abs(term) < abs(total) * 1e-15:
                break
        return total * math.exp(-x + a * math.log(x) - lg)
    tiny = 1e-300
    b = x + 1 - a
    c = 1 / tiny
    d = 1 / b
    h = d
    for i in range(1, 10000):
        an = -i * (i - a)
        b += 2
        d = an * d + b
        d = tiny if abs(d) < tiny else d
        c = b + an / c
        c = tiny if abs(c) < tiny else c
        d = 1 / d
        delta = d * c
        h *= delta
        if abs(delta - 1) < 1e-15:
            break
    return 1.0 - math.exp(-x + a * math.log(x) - lg) * h


def chi2_cdf(x, df):
    return _gammainc_lower(df / 2.0, x / 2.0)


def _betainc(a, b, x):
    """The regularized incomplete beta I_x(a, b), by its continued fraction."""
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    if x > (a + 1) / (a + b + 2):
        return 1.0 - _betainc(b, a, 1 - x)
    front = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1 - x)) / a
    tiny = 1e-300
    f, c, d = 1.0, 1.0, 0.0
    for i in range(0, 10000):
        m = i // 2
        if i == 0:
            num = 1.0
        elif i % 2 == 0:
            num = m * (b - m) * x / ((a + 2 * m - 1) * (a + 2 * m))
        else:
            num = -((a + m) * (a + b + m) * x) / ((a + 2 * m) * (a + 2 * m + 1))
        d = 1 + num * d
        d = tiny if abs(d) < tiny else d
        d = 1 / d
        c = 1 + num / c
        c = tiny if abs(c) < tiny else c
        f *= c * d
        if abs(1 - c * d) < 1e-15:
            break
    return front * (f - 1)


def t_cdf(t, df):
    x = df / (df + t * t)
    tail = 0.5 * _betainc(df / 2.0, 0.5, x)
    return 1 - tail if t > 0 else tail


def _bisect(f, target, lo, hi):
    for _ in range(200):
        mid = (lo + hi) / 2
        if f(mid) < target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


@functools.lru_cache(maxsize=None)
def chi2_ppf(p, df):
    return _bisect(lambda x: chi2_cdf(x, df), p, 0.0, 1000.0 + 50 * df)


@functools.lru_cache(maxsize=None)
def t_ppf(p, df):
    return _bisect(lambda t: t_cdf(t, df), p, -1000.0, 1000.0)


# ------------------------------------------------------------------------------------------- the fit

def expected(d, link='logistic'):
    if link == 'logistic':
        return 1.0 / (1.0 + 10.0 ** (-d / K_LOG))
    return statistics.NormalDist().cdf(d / SIGMA_NORMAL)


def slope_of(d, link='logistic'):
    if link == 'logistic':
        e = expected(d)
        return math.log(10) / K_LOG * e * (1 - e)
    return statistics.NormalDist().pdf(d / SIGMA_NORMAL) / SIGMA_NORMAL


def _solve_linear(a, y):
    """Gaussian elimination with partial pivoting; Refused on a singular system."""
    n = len(y)
    m = [row[:] + [y[i]] for i, row in enumerate(a)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(m[r][col]))
        if abs(m[piv][col]) < 1e-14:
            raise Refused('a singular system in the fit: the games do not connect every player')
        m[col], m[piv] = m[piv], m[col]
        for r in range(n):
            if r != col and m[r][col] != 0:
                f = m[r][col] / m[col][col]
                for c in range(col, n + 1):
                    m[r][c] -= f * m[col][c]
    return [m[i][n] / m[i][i] for i in range(n)]


def invert(a):
    n = len(a)
    cols = [_solve_linear(a, [1.0 if i == j else 0.0 for i in range(n)]) for j in range(n)]
    return [[cols[j][i] for j in range(n)] for i in range(n)]


def fit(cells, link='logistic', white=True):
    """Ratings (the first player's 0) and the white advantage from {(white, black): [games, white's points]}:
    every player's expected score equal to its actual, and White's to White's when `white`. Refused when a player
    scored nothing or everything, or the fit does not converge."""
    cells = {k: v for k, v in cells.items() if v[0] > 0}
    players = sorted({w for w, _ in cells} | {b for _, b in cells})
    if len(players) < 2:
        raise Refused('a fit needs two players')
    actual = {p: 0.0 for p in players}
    games = {p: 0 for p in players}
    white_actual = 0.0
    for (w, b), (n, wp) in cells.items():
        actual[w] += wp
        actual[b] += n - wp
        games[w] += n
        games[b] += n
        white_actual += wp
    for p in players:
        if actual[p] <= 0 or actual[p] >= games[p]:
            raise Refused('%s scored %g of %d: no finite rating' % (p, actual[p], games[p]))
    idx = {p: i for i, p in enumerate(players)}
    free = players[1:]
    nv = len(free) + (1 if white else 0)
    x = [0.0] * nv

    def unpack(x):
        r = {players[0]: 0.0}
        for i, p in enumerate(free):
            r[p] = x[i]
        return r, (x[-1] if white else 0.0)

    for _ in range(200):
        r, wa = unpack(x)
        exp_p = {p: 0.0 for p in players}
        jac = {p: [0.0] * nv for p in players}
        exp_w = 0.0
        jac_w = [0.0] * nv
        for (w, b), (n, wp) in cells.items():
            d = r[w] - r[b] + wa
            e = expected(d, link)
            g = n * slope_of(d, link)
            exp_p[w] += n * e
            exp_p[b] += n * (1 - e)
            exp_w += n * e
            grads = []
            if idx[w] > 0:
                grads.append((idx[w] - 1, g))
            if idx[b] > 0:
                grads.append((idx[b] - 1, -g))
            if white:
                grads.append((nv - 1, g))
            for j, gv in grads:
                jac[w][j] += gv
                jac[b][j] -= gv
                jac_w[j] += gv
        f = [exp_p[p] - actual[p] for p in free] + ([exp_w - white_actual] if white else [])
        if max(abs(v) for v in f) < 1e-10 * max(1, sum(games.values())):
            return r, wa
        a = [jac[p] for p in free] + ([jac_w] if white else [])
        step = _solve_linear(a, [-v for v in f])
        big = max(abs(s) for s in step)
        scale = 1.0 if big <= 300 else 300.0 / big
        x = [xi + scale * si for xi, si in zip(x, step)]
    raise Refused('the fit did not converge')


def star_solves(cells, cand, lists, link='logistic', white=True):
    """{anchor: list rating + candidate's rating - anchor's}, from one fit over every cell."""
    r, _ = fit(cells, link, white)
    gone = [a for a in lists if a not in r]
    if gone or cand not in r:
        raise Refused('no game of %s in this set of games' % ', '.join(gone or [cand]))
    return {a: lists[a] + r[cand] - r[a] for a in lists}


# ------------------------------------------------------------------------------------------- statistics

def dl(ys, vs, truncate=True):
    """Cochran's Q and DerSimonian-Laird's tau squared from solves and their variances: S152's reader's formula, and
    with `truncate=False` the moment estimator before its truncation at 0 (review 1, F4)."""
    if min(vs) <= 0:
        raise Refused('a solve with no bootstrap variance: Q cannot be weighted')
    w = [1.0 / v for v in vs]
    sw = sum(w)
    m = sum(wi * y for wi, y in zip(w, ys)) / sw
    q = sum(wi * (y - m) ** 2 for wi, y in zip(w, ys))
    t2 = (q - (len(ys) - 1)) / (sw - sum(wi * wi for wi in w) / sw)
    return q, (max(0.0, t2) if truncate else t2)


def centred_interval(point, reps):
    """The replicates' percentiles re-centred on the point: each replicate less their mean plus the point (F4)."""
    mu = statistics.fmean(reps)
    return interval([x - mu + point for x in reps])


def basis(failed, solver_ok, partial=False):
    """F12: the one rule for every part. A reason the part reads "not separated", or None; and the flag that goes
    beside every interval of a run resampled within each pairing (P1)."""
    if not solver_ok:
        return 'not separated (solver)'
    if failed:
        return 'not separated: %d replicate fit(s) failed' % failed
    return None


def percentile(xs, q):
    s = sorted(xs)
    if not s:
        raise Refused('no replicate to take a percentile of')
    pos = q * (len(s) - 1)
    lo = int(math.floor(pos))
    hi = min(lo + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (pos - lo)


def interval(xs):
    return percentile(xs, 0.025), percentile(xs, 0.975)


def variance(xs):
    return statistics.variance(xs) if len(xs) > 1 else float('nan')


def generalised_q(ys, reps):
    """(Q, df, GLS mean) with the covariance of the replicates (one row of solves a replicate)."""
    n = len(ys)
    means = [statistics.fmean(r[i] for r in reps) for i in range(n)]
    cov = [[sum((r[i] - means[i]) * (r[j] - means[j]) for r in reps) / (len(reps) - 1) for j in range(n)]
           for i in range(n)]
    inv = invert(cov)
    one = [sum(inv[i][j] for j in range(n)) for i in range(n)]
    mu = sum(one[i] * ys[i] for i in range(n)) / sum(one)
    dev = [y - mu for y in ys]
    q = sum(dev[i] * inv[i][j] * dev[j] for i in range(n) for j in range(n))
    return q, n - 1, mu


def pearson(xs, ys):
    """Pearson's r, as Python 3.10's statistics.correlation computes it (S440): the MacBook's python3 is 3.9,
    which has no statistics.correlation. Deviations from fsum means, their products and squares summed by
    fsum; the same refusals, fewer than two points or a constant input."""
    n = len(xs)
    if len(ys) != n:
        raise statistics.StatisticsError('pearson: the two series differ in length')
    if n < 2:
        raise statistics.StatisticsError('pearson: fewer than two points')
    mx = math.fsum(xs) / n
    my = math.fsum(ys) / n
    sxy = math.fsum((x - mx) * (y - my) for x, y in zip(xs, ys))
    sxx = math.fsum((x - mx) * (x - mx) for x in xs)
    syy = math.fsum((y - my) * (y - my) for y in ys)
    try:
        return sxy / math.sqrt(sxx * syy)
    except ZeroDivisionError:
        raise statistics.StatisticsError('pearson: a constant series has no correlation')


def fisher_interval(r, n):
    if n <= 3 or abs(r) >= 1:
        return None
    z = math.atanh(r)
    h = 1.959964 / math.sqrt(n - 3)
    return math.tanh(z - h), math.tanh(z + h)


def ols(xs, ys):
    n = len(xs)
    mx, my = statistics.fmean(xs), statistics.fmean(ys)
    sxx = sum((x - mx) ** 2 for x in xs)
    if sxx == 0:
        raise Refused('a slope over one value of the regressor')
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
    a = my - b * mx
    res = [y - a - b * x for x, y in zip(xs, ys)]
    se = math.sqrt(sum(e * e for e in res) / (n - 2) / sxx) if n > 2 else float('nan')
    return a, b, se


def permutation_p(xs, ys, label):
    """The share of permutations of the regressor across the anchors whose |slope| is at least the observed one."""
    _, b0, _ = ols(xs, ys)
    if len(xs) <= PERM_ALL_MAX:
        perms = itertools.permutations(xs)
        total = math.factorial(len(xs))
    else:
        rng = random.Random('%d:%s' % (SEED, label))
        perms = (rng.sample(xs, len(xs)) for _ in range(PERM_DRAWS))
        total = PERM_DRAWS
    my = statistics.fmean(ys)
    hits = 0
    for p in perms:
        mx = statistics.fmean(p)
        sxx = sum((x - mx) ** 2 for x in p)
        b = sum((x - mx) * (y - my) for x, y in zip(p, ys)) / sxx
        hits += abs(b) >= abs(b0) - 1e-12
    return hits / total, total


def adjustment_word(lo, hi):
    if lo > 0:
        return 'shown to remove'
    if hi < 0:
        return 'shown to add'
    return 'not shown'


def excludes(lo, hi, value=0.0):
    return lo > value or hi < value


def over_word(q, crit):
    """A heterogeneity test: shown when the statistic passes its 95 % point."""
    return 'shown' if q > crit else 'not shown'


def c3a_word(lo, hi, null):
    """C3a: the scale shown only when the slope's interval lies wholly above the slope list error alone gives, or
    wholly below 0 (review 1, F1)."""
    return 'shown' if lo > null or hi < 0 else 'not shown'


def interval_word(lo, hi, null=0.0):
    return 'shown' if excludes(lo, hi, null) else 'not shown'


def replay_word(lo, hi, first):
    """C5c: persists when the interval excludes 0 with the first offset's sign; regresses otherwise (a reversed
    sign is not a persistence, and is said beside)."""
    return 'persists' if excludes(lo, hi) and (lo > 0) == (first > 0) else 'regresses'


# ------------------------------------------------------------------------------------------- output

class Out:
    """One section file: the provenance header first, then lines; every verdict through `verdict`."""

    def __init__(self, path, mode, method, inputs, echo=True):
        self.path, self.lines, self.echo = path, [], echo
        self.head = [NOT_R, NOT_TRAINING, '# S380 %s' % mode, '# method %s' % method]
        self.head += ['# script %s %s' % kv for kv in sorted(SCRIPTS.items())]
        self.head += ['# input %s %s' % (p, file_sha256(p)) for p in inputs]
        for line in self.head:
            self._say(line)

    def _say(self, line):
        if self.echo:
            print(line)

    def __call__(self, line=''):
        self.lines.append(line)
        self._say(line)

    def verdict(self, part, setname, control, kind, word, statistic):
        if word not in VERDICT_WORDS.get(kind, ()) and word != 'described, no verdict':
            raise Refused('%s: the word %r is not one of %s\'s' % (part, word, kind))
        self('VERDICT | %s | %s | %s | %s | %s | %s' % (part, setname, control, kind, word, statistic))

    def write(self):
        with open(self.path, 'w', encoding='utf-8') as fh:
            fh.write('\n'.join(self.head + self.lines) + '\n')


def read_header(path):
    with open(path, encoding='utf-8') as fh:
        return [l.rstrip('\n') for l in fh if l.startswith('# ')]


def check_header(path, method, mode=None):
    """An input this step wrote: its method and this file's own script sha must be the reader's (method (a))."""
    head = read_header(path)
    if '# method %s' % method not in head:
        raise Refused('%s was written under another method commit, not %s' % (path, method[:12]))
    if '# script S380_causes.py %s' % SCRIPTS['S380_causes.py'] not in head:
        raise Refused('%s was written by another S380_causes.py' % path)
    if mode is not None and '# S380 %s' % mode not in head:
        raise Refused('%s is not an S380 %s file' % (path, mode))
    return head


# ------------------------------------------------------------------------------------------- the list, the games

def list_ratings(root=ROOT):
    """{uci name: (list name, rating, error)} for every row of references.tsv, rated on the claim's page of
    2026-11-28: the nine from S152_anchor_ratings_2026-11-28.tsv, the seven from S375_ccrl_window_2026-11-28.tsv."""
    page, window = {}, {}
    with open(os.path.join(root, 'adocs', 'data', 'S152_anchor_ratings_2026-11-28.tsv'), encoding='utf-8') as fh:
        for line in fh:
            c = line.rstrip('\n').split('\t')
            if line.startswith('#') or c[0] == 'ccrl_name' or len(c) < 3:
                continue
            page[c[0]] = (float(c[1]), float(c[2]))
    with open(os.path.join(root, 'adocs', 'data', 'S375_ccrl_window_2026-11-28.tsv'), encoding='utf-8') as fh:
        for line in fh:
            c = line.rstrip('\n').split('\t')
            if line.startswith('#') or c[0] == 'rank' or len(c) < 4:
                continue
            window.setdefault(c[1], set()).add((float(c[2]), float(c[3])))
    for name, got in window.items():
        if name in page and got != {page[name]}:
            raise Refused('%s is %s in one table and %s in the other' % (name, page[name], sorted(got)))
    out = {}
    with open(os.path.join(root, 'references.tsv'), encoding='utf-8') as fh:
        for line in fh:
            c = line.rstrip('\n').split('\t')
            if line.startswith('#') or len(c) < 6:
                continue
            if c[2] in page:
                rating = page[c[2]]
            elif len(window.get(c[2], ())) == 1:
                rating = next(iter(window[c[2]]))
            else:
                raise Refused('references.tsv names %s, rated once on neither table of the claim\'s page: %s'
                              % (c[2], sorted(window.get(c[2], ()))))
            out[c[0]] = (c[2], rating[0], rating[1])
    return out


def result_points(result):
    return {'1-0': 1.0, '0-1': 0.0, '1/2-1/2': 0.5}[result]


def load_games(pgn, expect_name=None):
    """S379's census parser: (games, the name in every game, control, sha256). `expect_name` refuses another."""
    games, cand, tc, _, sha = CENSUS.load(pgn)
    if expect_name is not None and cand != expect_name:
        raise Refused('%s is played by %s, not %s' % (pgn, cand, expect_name))
    for g in games:
        g['wp'] = result_points(g['result'])
    return games, cand, tc, sha


def load_pool_games(pgn):
    """Games among anchors (E1's hubs, the probes), read by S379's game reader without its one-name rule, which a
    hub with one opponent cannot meet: each game's pairing is its two names, sorted."""
    with open(pgn, encoding='utf-8') as fh:
        text = fh.read()
    raw = CENSUS.split_pgn(text)
    tcs = {h.get('TimeControl') for h, _ in raw}
    if len(tcs) != 1:
        raise Refused('%s: more than one TimeControl, or no game' % pgn)
    base_inc = CENSUS.parse_tc(tcs.pop())
    games = [CENSUS.read_game(i, h, lines, base_inc) for i, (h, lines) in enumerate(raw)]
    for g in games:
        g['wp'] = result_points(g['result'])
        g['anchor'] = ' vs '.join(sorted((g['white'], g['black'])))
    return games


class Source:
    """One run's games and its line groups (P1): pairings with identical line sets form a group; a run whose sets
    overlap in part has every pairing a group of its own and is flagged."""

    def __init__(self, label, games):
        self.label, self.games = label, games
        by_pair = {}
        for g in games:
            by_pair.setdefault(g['anchor'], {}).setdefault(g['book_line'], []).append(g)
        sets = {}
        for opp, lines in by_pair.items():
            sets.setdefault(frozenset(lines), []).append(opp)
        keys = list(sets)
        self.partial = any(a & b and a != b for a, b in itertools.combinations(keys, 2))
        self.groups = []
        if self.partial:
            for opp in sorted(by_pair):
                self.groups.append(([opp], [by_pair[opp][line] for line in sorted(by_pair[opp])]))
        else:
            for key in sorted(keys, key=lambda k: sorted(sets[k])):
                opps = sorted(sets[key])
                self.groups.append((opps, [[g for o in opps for g in by_pair[o][line]] for line in sorted(key)]))
        self.per_line = sorted({len(gs) for opps, lines in self.groups for gs in lines})

    def describe(self):
        out = ['line structure, %s: %d game(s), %d group(s)%s' % (
            self.label, len(self.games), len(self.groups),
            '; LINE SETS OVERLAP IN PART: resampled within each pairing, flagged beside every interval (P1)'
            if self.partial else '')]
        for opps, lines in self.groups:
            out.append('  %d line(s) shared by %d pairing(s): %s' % (len(lines), len(opps), ', '.join(opps)))
        out.append('  games a line within a group: %s' % ', '.join(str(n) for n in self.per_line))
        return out

    def lines(self):
        return {g['book_line'] for g in self.games}


def cells_of(games, keep=None):
    cells = {}
    for g in games:
        if keep is not None and not keep(g):
            continue
        c = cells.setdefault((g['white'], g['black']), [0, 0.0])
        c[0] += 1
        c[1] += g['wp']
    return cells


def replicate(sources, rng):
    """One bootstrap draw: every group's lines with replacement, the same draw for every pairing of a group."""
    out = []
    for s in sources:
        for _, lines in s.groups:
            n = len(lines)
            for _ in range(n):
                out.extend(lines[rng.randrange(n)])
    return out


def replicates(sources, label, count=None):
    rng = random.Random('%d:%s' % (SEED, label))
    for _ in range(count or B):
        yield replicate(sources, rng)


# ------------------------------------------------------------------------------------------- ordo

# A row of ordo's table without `-s`: rank, name, ':', rating, points, played, percent (no error column).
ORDO_ROW = re.compile(r'^\s*\d+\s+(?P<name>.+?)\s+:\s+(?P<rating>-?[\d.]+)\s+[\d.]+\s+\d+\s+\d+\s*$')


def write_min_pgn(games, path, rename=None):
    rename = rename or {}
    with open(path, 'w', encoding='utf-8') as fh:
        for g in games:
            fh.write('[White "%s"]\n[Black "%s"]\n[Result "%s"]\n\n%s\n\n' % (
                rename.get(g['white'], g['white']), rename.get(g['black'], g['black']), g['result'], g['result']))


def run_ordo(pgn, out, average, anchor=None):
    cmd = ['ordo', '-q', '-p', pgn, '-o', out, '-a', '%g' % average, '-W', '-D']
    if anchor is not None:
        cmd += ['-A', anchor]
    subprocess.run(cmd, check=True, capture_output=True)


def read_ordo_table(path):
    out = {}
    with open(path, encoding='utf-8') as fh:
        for line in fh:
            m = ORDO_ROW.match(line)
            if m:
                out[m['name'].strip()] = float(m['rating'])
    if not out:
        raise Refused('%s holds no ordo row' % path)
    return out


def ordo_star(games, cand, lists, ordo=None):
    """ordo's solve for each anchor, the anchor fixed at its list rating: {anchor: candidate's rating}."""
    ordo = ordo or run_ordo
    with tempfile.TemporaryDirectory() as tmp:
        pgn = os.path.join(tmp, 'g.pgn')
        write_min_pgn(games, pgn)
        out = {}
        for a in sorted(lists):
            table = os.path.join(tmp, 'o.txt')
            ordo(pgn, table, lists[a], a)
            got = read_ordo_table(table)
            if cand not in got:
                raise Refused('ordo\'s table names no %s' % cand)
            out[a] = got[cand]
        return out


def ordo_pool(games, average, ordo=None):
    ordo = ordo or run_ordo
    with tempfile.TemporaryDirectory() as tmp:
        pgn = os.path.join(tmp, 'g.pgn')
        write_min_pgn(games, pgn)
        table = os.path.join(tmp, 'o.txt')
        ordo(pgn, table, average)
        return read_ordo_table(table)


_STUB_FITS = {}


def stub_ordo(pgn, out, average, anchor=None):
    """The self-test's ordo: this file's own fit, printed to 0.1 in ordo's row form."""
    text = open(pgn, encoding='utf-8').read()
    key = hashlib.sha256(text.encode('utf-8')).hexdigest()
    if key not in _STUB_FITS:
        games = [{'white': w, 'black': b, 'wp': result_points(x)} for w, b, x in
                 re.findall(r'\[White "(.*)"\]\n\[Black "(.*)"\]\n\[Result "(.*)"\]', text)]
        _STUB_FITS[key] = fit(cells_of(games))
    r, _ = _STUB_FITS[key]
    shift = average - (r[anchor] if anchor else statistics.fmean(r.values()))
    with open(out, 'w', encoding='utf-8') as fh:
        for i, (name, v) in enumerate(sorted(r.items(), key=lambda kv: -kv[1])):
            fh.write('%4d %-20s :  %7.1f  %6.1f  %6d  %3d\n' % (i + 1, name, v + shift, 1.0, 2, 50))


def solver_check(games, cand, lists, ordo, label):
    """(ordo's solves, the fit's solves, worst difference, within FORMULA_TOLERANCE)."""
    o = ordo_star(games, cand, lists, ordo)
    f = star_solves(cells_of(games), cand, lists)
    worst = max(abs(o[a] - f[a]) for a in lists)
    return o, f, worst, worst <= FORMULA_TOLERANCE


# ------------------------------------------------------------------------------------------- recorded readings

TAIL = re.compile(r'(?P<list>\d{4})\s+(?P<err>\d+|\?)\s+(?P<games>\d+|-)\s+(?P<score>[\d.]+%|-)\s+'
                  r'(?P<solve>[\d.]+)\s+(?P<ordo95>[\d.]+)\s+(?P<off>[+-][\d.]+)\s*$')
QLINE = re.compile(r"^Cochran's Q\s+(?P<q>[\d.]+) on (?P<df>\d+) df.*tau (?P<tau>[\d.]+)")
RECORDED = {   # set tag: (file under adocs/data, the section's first line)
    'claim': ('S152_gauntlet_reading.txt', '=== as solved, with the ratings the run read ==='),
    'second': ('S152_second_reading.txt', '=== the other directory, '),
}


def recorded_table(path, title, names):
    """{uci: (solve, ordo95)} from a recorded reading's section, and its (Q, tau) after the table."""
    with open(path, encoding='utf-8') as fh:
        return recorded_table_text(fh.read(), title, names, path)


def recorded_table_text(text, title, names, path='the text'):
    lines = text.splitlines()
    starts = [i for i, l in enumerate(lines) if l.startswith(title)]
    if len(starts) != 1:
        raise Refused('%s: %d sections start %r, not one' % (path, len(starts), title))
    rows, q = {}, None
    for line in lines[starts[0] + 1:]:
        if line.startswith('===') and rows:
            break
        m = QLINE.match(line)
        if m and q is None:
            q = (float(m['q']), float(m['tau']))
            continue
        hit = [n for n in names if line.startswith(n + ' ')]
        m = TAIL.search(line)
        if hit and m:
            name = max(hit, key=len)
            rows[name] = (float(m['solve']), float(m['ordo95']))
    if set(rows) != set(names):
        raise Refused('%s: the section reads %s, the set is %s' % (path, sorted(rows), sorted(names)))
    return rows, q


# ------------------------------------------------------------------------------------------- one set

SETS = {'claim': ('nine', '10+0.2'), 'second': ('nine', '30+0.6'),
        'pooled10': ('sixteen', '10+0.2'), 'pooled30': ('sixteen', '30+0.6')}


class Dataset:
    """A set read at one control: its games (S379's parser), its line sources, the anchors' list ratings."""

    def __init__(self, tag, path, lists, nine, record=None):
        self.tag, self.path = tag, path
        self.name, self.control = SETS[tag]
        self.pgn = os.path.join(path, 'games.pgn')
        games, cand, tc, self.sha = load_games(self.pgn)
        if tc != self.control:
            raise Refused('%s is a %s run, %s asks for %s' % (path, tc, tag, self.control))
        if cand != CLAIM_NAME:
            raise Refused('%s is played by %s, not the claim\'s %s' % (path, cand, CLAIM_NAME))
        self.cand, self.games = cand, games
        anchors = sorted({g['anchor'] for g in games})
        unknown = [a for a in anchors if a not in lists]
        if unknown:
            raise Refused('%s plays %s, not in references.tsv' % (path, unknown))
        if self.name == 'nine' and set(anchors) != set(nine):
            raise Refused('%s plays %s, not the nine' % (path, anchors))
        self.anchors = anchors
        self.lists = {a: lists[a][1] for a in anchors}
        self.list_err = {a: lists[a][2] for a in anchors}
        if self.name == 'sixteen':
            self.sources = [Source(tag + ' (the nine)', [g for g in games if g['anchor'] in nine]),
                            Source(tag + ' (the new)', [g for g in games if g['anchor'] not in nine])]
        else:
            self.sources = [Source(tag, games)]
        self.partial = any(s.partial for s in self.sources)
        self.record = record

    def flag(self):
        return ' [LINE SETS OVERLAP IN PART: per-pairing resampling]' if self.partial else ''


def own_solves(games, cand, lists):
    """C4b: each anchor solved on its own pairing's games, its own white advantage."""
    out = {}
    for a in lists:
        mine = [g for g in games if g['anchor'] == a]
        out.update(star_solves(cells_of(mine), cand, {a: lists[a]}))
    return out


def boot(ds, funcs, label, count=None):
    """{name: [solves of each replicate]} and {name: failed fits}, every function over the same draws."""
    out = {k: [] for k in funcs}
    failed = {k: 0 for k in funcs}
    for draw in replicates(ds.sources, '%s:%s' % (ds.tag, label), count):
        for k, f in funcs.items():
            try:
                out[k].append(f(draw))
            except Refused:
                out[k].append(None)
                failed[k] += 1
    return out, failed


def variances(reps, names):
    good = [r for r in reps if r is not None]
    return {a: variance([r[a] for r in good]) for a in names}


def tau2_of(solves, vs, names):
    return dl([solves[a] for a in names], [vs[a] for a in names])


def adjustment(out, part, ds, before, after, reps_b, reps_a, names=None, failed=0, solver_ok=True, note=''):
    """Delta tau squared, before less after, both untruncated, its interval the paired replicates' percentiles
    re-centred on the point (F4), and the verdict. A failed replicate fit or the solver reads "not separated" (F12)."""
    names = names or ds.anchors
    vb, va = variances(reps_b, names), variances(reps_a, names)
    if min(list(vb.values()) + list(va.values())) <= 0 or any(math.isnan(v) for v in list(vb.values()) + list(va.values())):
        out.verdict(part, ds.name, ds.control, 'adjustment', 'not separated', 'a solve with no bootstrap variance')
        return None, None
    qb, tb = dl([before[a] for a in names], [vb[a] for a in names], truncate=False)
    qa, ta = dl([after[a] for a in names], [va[a] for a in names], truncate=False)
    tb0, ta0 = max(0.0, tb), max(0.0, ta)
    delta = tb - ta
    stat = ('errors from the line bootstrap: Q %.2f -> %.2f on %d df, tau^2 %.1f -> %.1f untruncated (%.1f -> %.1f '
            'truncated), Delta %.1f, share %s' % (qb, qa, len(names) - 1, tb, ta, tb0, ta0, delta,
                                                 ('%.2f' % (delta / tb)) if tb > 0 else 'n/a (tau^2 before not above 0)'))
    why = basis(failed, solver_ok)
    if why:
        out.verdict(part, ds.name, ds.control, 'adjustment', 'not separated', stat + '; ' + why)
        return delta, None
    ds_ = [dl([rb[a] for a in names], [vb[a] for a in names], truncate=False)[1] -
           dl([ra[a] for a in names], [va[a] for a in names], truncate=False)[1] for rb, ra in zip(reps_b, reps_a)]
    lo, hi = centred_interval(delta, ds_)
    out.verdict(part, ds.name, ds.control, 'adjustment', adjustment_word(lo, hi),
                stat + ', 95 %% [%.1f, %.1f] re-centred, over %d replicates%s%s' % (lo, hi, len(ds_), ds.flag(), note))
    return delta, (lo, hi)


# ------------------------------------------------------------------------------------------- the zero-cost analyses

NINE = ('Blunder 7.1.0', 'Leorik 2.1', 'Blunder 8.5.5', 'Nawito-22.07', 'Leorik 2.4', 'Puffin 5.0', 'Weiss 1.1',
        'FabChess v1.16 BMI2', 'Stash v30.0')
S267_SIX = ('Blunder 7.1.0', 'Leorik 2.1', 'Blunder 8.5.5', 'Leorik 2.4', 'Weiss 1.1', 'Stash v30.0')
A5_LINE = re.compile(r'A5 ok\s+solved [\d.]+ \((?P<l>[\d.]+) on Leorik 2\.4, (?P<r>[\d.]+) on Weiss 1\.1\)')


def pentanomial(games):
    """Per pairing: the pairs' points as counts of 0, 0.5, 1, 1.5 and 2, from S379's pairs (by Round)."""
    out = {}
    for p in CENSUS.pairs_of(games):
        row = out.setdefault(p['anchor'], [0, 0, 0, 0, 0])
        row[int(round(2 * p['points']))] += 1
    return out


def reproduce_set(out, ds, ordo):
    """Accept (2), before anything new reaches the console (F15): ordo's centres to the recorded table, Q and tau from
    the run's own ordo errors, and the fit against ordo. Returns the base figures."""
    names = ds.anchors
    point = ordo_star(ds.games, ds.cand, ds.lists, ordo)
    fitted = star_solves(cells_of(ds.games), ds.cand, ds.lists)
    worst = max(abs(point[a] - fitted[a]) for a in names)
    if ds.record is None:
        raise Refused('%s has no recorded reading to reproduce first' % ds.tag)
    path, title = ds.record
    rec, recq = recorded_table(path, title, names)
    bad = ['%s %.1f against %.1f' % (a, point[a], rec[a][0]) for a in names if abs(point[a] - rec[a][0]) > 0.051]
    if bad:
        raise Refused('%s: ordo does not reproduce the recorded solves: %s' % (ds.tag, '; '.join(bad)))
    rows, _ = S267.read_report(os.path.join(ds.path, 'report.txt'))
    e = {r['uci']: r['e'] for r in rows}
    q, tau = dl([rec[a][0] for a in names], [(e[a] / 1.96) ** 2 for a in names])
    if recq is None or abs(q - recq[0]) > 0.006 or abs(math.sqrt(tau) - recq[1]) > 0.006:
        raise Refused('%s: Q %.2f and tau %.2f from the run\'s ordo errors, the record %s' % (
            ds.tag, q, math.sqrt(tau), recq))
    out('reproduced %s at %s: %d solves to 0.1 against %s; Q %.2f and tau %.2f from the run\'s ordo errors; the fit '
        'within %.3f of ordo (tolerance %.2f)' % (ds.name, ds.control, len(names), os.path.basename(path), q,
                                                   math.sqrt(tau), worst, FORMULA_TOLERANCE))
    return {'point': point, 'solver_ok': worst <= FORMULA_TOLERANCE, 'ordo95': {a: e[a] for a in names}}


def analyse_set(out, ds, base, ordo):
    """C6, C3a, C3c, C4a, C4b and C5a on one set at one control, after every base figure is reproduced."""
    out('')
    out('=== %s at %s: %s ===' % (ds.name, ds.control, ds.path))
    names, point, solver_ok, ordo95 = ds.anchors, base['point'], base['solver_ok'], base['ordo95']
    reps, failed = boot(ds, {'all': lambda d: star_solves(cells_of(d), ds.cand, ds.lists),
                             'own': lambda d: own_solves(d, ds.cand, ds.lists)}, 'zero')
    good = [r for r in reps['all'] if r is not None]
    vb = variances(reps['all'], names)
    why = basis(failed['all'], solver_ok)
    # C6.
    out('C6: each solve\'s error from the line bootstrap (sd over %d replicates), against ordo95 / 1.96:' % len(good))
    for a in names:
        out('  %-20s solve %7.1f  bootstrap sd %5.1f  ordo95/1.96 %5.1f' % (a, point[a], math.sqrt(vb[a]),
                                                                          ordo95[a] / 1.96))
    ys = [point[a] for a in names]
    for label, vs in (('ordo95 alone', [(ordo95[a] / 1.96) ** 2 for a in names]),
                      ('ordo95 and the list', [(ordo95[a] / 1.96) ** 2 + (ds.list_err[a] / 1.96) ** 2 for a in names]),
                      ('the bootstrap and the list', [vb[a] + (ds.list_err[a] / 1.96) ** 2 for a in names])):
        q, _ = dl(ys, vs)
        out('  Q with %-27s %.2f on %d df, 95 %% point %.2f (described)' % (label, q, len(names) - 1,
                                                                          chi2_ppf(0.95, len(names) - 1)))
    if why:
        out.verdict('C6', ds.name, ds.control, 'test', 'not separated', why)
    else:
        gq, df, mu = generalised_q(ys, [[r[a] for a in names] for r in good])
        crit = chi2_ppf(0.95, df)
        out.verdict('C6', ds.name, ds.control, 'test', over_word(gq, crit),
                    'heterogeneity beyond sampling: generalised Q %.2f on %d df against %.2f (B = %d), GLS mean %.1f%s'
                    % (gq, df, crit, len(good), mu, ds.flag()))
    # C3a: the slope list error alone gives is tau squared over the list's variance (F1).
    xs = [ds.lists[a] for a in names]
    _, b0, se = ols(xs, ys)
    h = t_ppf(0.975, len(names) - 2) * se
    _, t2 = dl(ys, [vb[a] for a in names])
    null = t2 / statistics.variance(xs)
    p, total = permutation_p(xs, ys, 'C3a:%s' % ds.tag)
    out.verdict('C3a', ds.name, ds.control, 'test', c3a_word(b0 - h, b0 + h, null),
                'slope of solve on list %.4f, 95 %% [%.4f, %.4f] (t at %d); list error alone gives %.4f (tau^2 %.1f over '
                'the list\'s variance %.0f, an upper figure); shown only above it or below 0; permutation p %.4f over %d'
                % (b0, b0 - h, b0 + h, len(names) - 2, null, t2, statistics.variance(xs), p, total))
    if ds.name == 'sixteen':
        new = [a for a in names if a not in NINE]
        if why:
            out.verdict('C3a (the seven)', ds.name, ds.control, 'test', 'not separated', why)
        else:
            gq, df, _ = generalised_q([point[a] for a in new], [[r[a] for a in new] for r in good])
            crit = chi2_ppf(0.95, df)
            out.verdict('C3a (the seven)', ds.name, ds.control, 'test', over_word(gq, crit),
                        'disagreement without large differences: generalised Q %.2f on %d df against %.2f%s' % (
                            gq, df, crit, ds.flag()))
    # C3c, described.
    normal = star_solves(cells_of(ds.games), ds.cand, ds.lists, link='normal')
    _, t_log = tau2_of(point, vb, names)
    _, t_nor = tau2_of(normal, vb, names)
    out('C3c (described, no verdict): under the normal link tau^2 %.1f against %.1f under the logistic, Delta %.1f'
        % (t_nor, t_log, t_log - t_nor))
    out('C4a (described, no verdict), per pairing: games, drawn, resign adj., draw adj., normal, time forfeit, '
        'White\'s score, draw rate')
    for a in names:
        mine = [g for g in ds.games if g['anchor'] == a]
        drawn = sum(g['result'] == '1/2-1/2' for g in mine)
        adj_d = sum(g['termination'] == 'adjudication' and g['result'] == '1/2-1/2' for g in mine)
        adj_r = sum(g['termination'] == 'adjudication' and g['result'] != '1/2-1/2' for g in mine)
        out('  %-20s %4d %4d %4d %4d %4d %3d  %5.1f %%  %5.1f %%' % (
            a, len(mine), drawn, adj_r, adj_d, sum(g['termination'] == 'normal' for g in mine),
            sum(g['termination'] == 'time forfeit' for g in mine), 100.0 * sum(g['wp'] for g in mine) / len(mine),
            100.0 * drawn / len(mine)))
    # C4b, with the shift per anchor (F16).
    own_point = {}
    for a in names:
        own_point.update(ordo_star([g for g in ds.games if g['anchor'] == a], ds.cand, {a: ds.lists[a]}, ordo))
    out('C4b (described): each anchor on its own pairing\'s white advantage and draw rate, the shift per anchor: ' +
        ', '.join('%s %+.1f' % (a, own_point[a] - point[a]) for a in names))
    adjustment(out, 'C4b', ds, point, own_point, reps['all'], reps['own'], names,
               failed['all'] + failed['own'], solver_ok)
    out('C5a (described, no verdict), per pairing: pairs scoring 0, 1/2, 1, 3/2, 2 for chesso; pairs scored one each')
    for src in ds.sources:
        for a, row in sorted(pentanomial(src.games).items()):
            out('  %-20s %s  %5.1f %%' % (a, ' '.join('%4d' % x for x in row), 100.0 * row[2] / sum(row)))
    return {'point': point, 'reps': reps['all'], 'failed': failed['all'], 'solver_ok': solver_ok, 'vb': vb,
            'flag': ds.flag()}


def offsets(solves, names):
    m = statistics.fmean(solves[a] for a in names)
    return {a: solves[a] - m for a in names}


def c1a(out, facts, root):
    """Persistence: offsets re-centred on the anchors two readings share, correlated (Fisher's z)."""
    a = facts.get('claim')
    pairs = []
    if a and 'second' in facts:
        pairs.append(('S152 10+0.2 x S152 30+0.6', a['point'], facts['second']['point'], NINE, True))
    if a:
        rec, _ = recorded_table(os.path.join(root, 'adocs', 'data', 'S267_gauntlet_reading.txt'),
                                '=== as solved, with the ratings the run read ===', S267_SIX)
        pairs.append(('S267 x S152 10+0.2', {k: v[0] for k, v in rec.items()}, a['point'], S267_SIX, True))
        rows, _ = S267.read_report(os.path.join(root, 'adocs', 'data', 'S240_rating_report.txt'))
        s240 = {r['uci']: r['y'] for r in rows}
        common = tuple(n for n in NINE if n in s240)
        pairs.append(('S240 x S152 10+0.2', s240, a['point'], common, False))
    for label, x, y, names, counted in pairs:
        ox, oy = offsets(x, names), offsets(y, names)
        r = pearson([ox[n] for n in names], [oy[n] for n in names])
        iv = fisher_interval(r, len(names))
        stat = '%s: r %.3f over %d anchors (%s)%s' % (label, r, len(names), ', '.join(names),
                                                      ', 95 %% [%.3f, %.3f]' % iv if iv else '')
        if counted:
            out.verdict('C1a', 'nine', '10+0.2' if 'S152 30+0.6' not in label else 'both', 'test',
                        interval_word(*iv) if iv else 'not shown', stat)
        else:
            out('C1a (described, no verdict): ' + stat)


def probe_binary(outdir, root=ROOT):
    """The probe's candidate, refused unless the probe's manifest.tsv names the binary references.tsv holds now
    (the md5 its install read): the probe's games are then the anchor's games."""
    rows = {}
    with open(os.path.join(root, 'references.tsv'), encoding='utf-8') as fh:
        for line in fh:
            c = line.rstrip('\n').split('\t')
            if not line.startswith('#') and len(c) >= 6:
                rows[c[0]] = c[5]
    with open(os.path.join(outdir, 'manifest.tsv'), encoding='utf-8') as fh:
        first = fh.readline().rstrip('\n').split('\t')
    if len(first) < 6 or rows.get(first[0]) != first[5]:
        raise Refused('%s/manifest.tsv plays %s md5 %s, references.tsv holds %s' % (
            outdir, first[0], first[5] if len(first) > 5 else '?', rows.get(first[0])))
    return first[0]


PROBES_TSV = os.path.join(HERE, 'S380_probes.tsv')


def fixed_probes(given, path=PROBES_TSV):
    """F13: the ten admitted probes are a fixed list -- directory name, record, the PGN's sha256 -- and the reader
    takes that set and no other. `given` is the --probe pairs; their directory names and records must be the list's,
    once each."""
    want = {}
    with open(path, encoding='utf-8') as fh:
        for line in fh:
            c = line.rstrip('\n').split('\t')
            if line.startswith('#') or len(c) < 3 or c[0] == 'directory':
                continue
            if not re.fullmatch(r'[0-9a-f]{64}', c[2]):
                raise Refused('%s: %s has no PGN sha256 yet (%s): filled when the games may be read' % (path, c[0], c[2]))
            want[c[0]] = (c[1], c[2])
    got = {}
    for d, rec in given:
        name = os.path.basename(d.rstrip('/'))
        if name in got:
            raise Refused('the probe %s is given twice' % name)
        got[name] = (d, rec)
    if set(got) != set(want):
        raise Refused('the probes given are not the fixed list: missing %s, not on it %s' % (
            sorted(set(want) - set(got)), sorted(set(got) - set(want))))
    for name, (d, rec) in got.items():
        if os.path.basename(rec) != want[name][0]:
            raise Refused('%s is read with %s, the list names %s' % (name, rec, want[name][0]))
    return [(got[n][0], got[n][1], want[n][1]) for n in sorted(got)]


def reproduce_probes(out, probes, lists, ordo, root=ROOT):
    """Accept (2) for the probes: each A5 solve reproduced on its own day's page, before anything new (F15)."""
    ccrl = _load('ccrl_rating', os.path.join(ROOT, 'tools', 'ccrl_rating.py'))
    got = []
    for outdir, record, sha in probes:
        games, cand, tc, gsha = load_games(os.path.join(outdir, 'games.pgn'), probe_binary(outdir, root))
        if gsha != sha:
            raise Refused('%s/games.pgn has sha256 %s, the fixed list %s' % (outdir, gsha, sha))
        if tc != '10+0.2' or {g['anchor'] for g in games} != {LEFT, RIGHT}:
            raise Refused('%s is not a probe against %s and %s at 10+0.2' % (outdir, LEFT, RIGHT))
        with open(record, encoding='utf-8') as fh:
            text = fh.read()
        m = A5_LINE.search(text)
        if not m or ('S152-PROBE ADMIT %s' % cand) not in text:
            raise Refused('%s is not an admitted probe record of %s with an A5 line' % (record, cand))
        with open(os.path.join(outdir, 'ccrl_list.html'), encoding='utf-8', errors='replace') as fh:
            found = ccrl.find(fh.read(), {lists[LEFT][0], lists[RIGHT][0]})
        day = {LEFT: float(found[lists[LEFT][0]][0]), RIGHT: float(found[lists[RIGHT][0]][0])}
        o = ordo_star(games, cand, day, ordo)
        if abs(o[LEFT] - float(m['l'])) > 0.051 or abs(o[RIGHT] - float(m['r'])) > 0.051:
            raise Refused('%s: A5 not reproduced: %.1f and %.1f against %s and %s' % (
                record, o[LEFT], o[RIGHT], m['l'], m['r']))
        out('reproduced the A5 solves of %s: %.1f on %s, %.1f on %s, on its own day\'s page' % (
            cand, o[LEFT], LEFT, o[RIGHT], RIGHT))
        got.append((cand, games))
    return got


def probe_diffs(out, probes, lists, ordo, count=None):
    """C1b: each probe's two solves on the claim's page and their difference's line-bootstrap replicates."""
    claim_page = {LEFT: lists[LEFT][1], RIGHT: lists[RIGHT][1]}
    got = []
    for cand, games in probes:
        o = ordo_star(games, cand, claim_page, ordo)
        f = star_solves(cells_of(games), cand, claim_page)
        ok = max(abs(o[a] - f[a]) for a in claim_page) <= FORMULA_TOLERANCE
        src = Source(cand, games)
        reps, failed = [], 0
        for draw in replicates([src], 'C1b:%s' % cand, count):
            try:
                sv = star_solves(cells_of(draw), cand, claim_page)
            except Refused:
                failed += 1
                continue
            reps.append(sv[LEFT] - sv[RIGHT])
        got.append({'cand': cand, 'd': o[LEFT] - o[RIGHT], 'reps': reps, 'why': basis(failed, ok),
                    'flag': ' [line sets overlap in part]' if src.partial else ''})
        out('C1b: %-20s on the claim\'s page %+.1f, bootstrap sd %.1f%s' % (
            cand, o[LEFT] - o[RIGHT], statistics.stdev(reps) if len(reps) > 1 else float('nan'), got[-1]['flag']))
    return got


def c1b(out, diffs, facts):
    """F5: the random-effects mean with the Hartung-Knapp interval; chesso against the prediction interval."""
    whys = [d['why'] for d in diffs if d['why']]
    ys = [d['d'] for d in diffs]
    vs = [variance(d['reps']) for d in diffs]
    n = len(diffs)
    re_ = S152.random_effects(ys, [1.96 * math.sqrt(v) for v in vs])
    q, _ = dl(ys, vs)
    crit = chi2_ppf(0.95, n - 1)
    flags = ''.join(sorted({d['flag'] for d in diffs}))
    if whys:
        out.verdict('C1b', 'the ten probes', '10+0.2', 'test', 'not separated', '; '.join(whys))
        out.verdict('C2 (zero cost)', 'the ten probes', '10+0.2', 'test', 'not separated', '; '.join(whys))
        if 'claim' in facts:
            out.verdict('C1b', 'nine', '10+0.2', 'test', 'not separated', 'the probes\' basis: ' + '; '.join(whys))
        return
    lo, hi = re_['re'] - re_['hk_h'], re_['re'] + re_['hk_h']
    out.verdict('C1b', 'the ten probes', '10+0.2', 'test', interval_word(lo, hi),
                'the bridges\' gap not holding here: random-effects mean of %d differences %+.1f, 95 %% [%.1f, %.1f] '
                '(Hartung-Knapp, t at %d), tau %.1f; fixed-effect %+.1f +/- %.1f beside%s' % (
                    n, re_['re'], lo, hi, n - 1, re_['tau'], re_['fe'], re_['fe_h'], flags))
    out.verdict('C2 (zero cost)', 'the ten probes', '10+0.2', 'test', over_word(q, crit),
                'triangles: Q over the %d differences %.2f on %d df against %.2f' % (n, q, n - 1, crit))
    t = t_ppf(0.975, n - 1)
    for tag in ('claim', 'second'):
        f = facts.get(tag)
        if not f:
            continue
        cd = f['point'][LEFT] - f['point'][RIGHT]
        good = [r for r in f['reps'] if r is not None]
        vc = variance([r[LEFT] - r[RIGHT] for r in good])
        half = t * math.sqrt(re_['tau'] ** 2 + (re_['hk_h'] / t) ** 2 + vc)
        stat = ('chesso\'s %s less %s %+.1f against the prediction interval for one more engine %+.1f +/- %.1f (tau, '
                'the mean\'s error and chesso\'s own, t at %d)%s' % (LEFT, RIGHT, cd, re_['re'], half, n - 1,
                                                                      f.get('flag', '')))
        if tag == 'second':
            out('C1b (described, no verdict; the probes played at 10+0.2), 30+0.6: ' + stat)
            continue
        why = basis(f['failed'], f['solver_ok'])
        out.verdict('C1b', 'nine', '10+0.2', 'test', 'not separated' if why else
                    ('shown' if abs(cd - re_['re']) > half else 'not shown'), stat + ('; ' + why if why else ''))


def c5c(out, second):
    """The replay read on the second control first (P10): offset with its interval against the claim's sign."""
    names = NINE
    why = basis(second.get('failed', 0), second.get('solver_ok', True))
    off = offsets(second['point'], names)
    reps = [offsets(r, names) for r in second['reps'] if r is not None]
    trigger = False
    for anchor, first in C5C_ANCHORS:
        lo, hi = interval([r[anchor] for r in reps])
        stat = '%s: first offset %+.1f at 10+0.2; on the second control %+.1f, 95 %% [%.1f, %.1f]%s' % (
            anchor, first, off[anchor], lo, hi, second.get('flag', ''))
        if why:
            out.verdict('C5c', 'nine', '30+0.6', 'replay', 'not separated', stat + '; ' + why)
            continue
        word = replay_word(lo, hi, first)
        trigger = trigger or word == 'regresses'
        out.verdict('C5c', 'nine', '30+0.6', 'replay', word,
                    stat + (' (the sign reversed)' if word == 'regresses' and excludes(lo, hi) else ''))
    out('S380-E3-TRIGGER: %s' % ('yes' if trigger else 'no'))
    return trigger


def parse_runs(items):
    out = {}
    for item in items or []:
        tag, _, path = item.partition('=')
        if tag not in SETS or not path:
            raise Refused('--run %r: TAG=DIR with TAG one of %s' % (item, ', '.join(SETS)))
        if tag in out:
            raise Refused('--run %s twice' % tag)
        out[tag] = os.path.abspath(path)
    return out


def parse_probes(items):
    out = []
    for item in items or []:
        d, _, rec = item.partition('=')
        if not d or not rec:
            raise Refused('--probe %r: DIR=RECORD' % item)
        out.append((os.path.abspath(d), os.path.abspath(rec)))
    return out


def datasets(runs, records, root):
    lists = list_ratings(root)
    out = {}
    for tag in ('claim', 'second', 'pooled10', 'pooled30'):
        if tag not in runs:
            continue
        if tag in RECORDED:
            rec = (os.path.join(root, 'adocs', 'data', RECORDED[tag][0]), RECORDED[tag][1])
        elif tag in records:
            rec = (records[tag], '=== pooled, ')
        else:
            rec = None
        out[tag] = Dataset(tag, runs[tag], lists, NINE, rec)
    return out, lists


def cmd_zero(args):
    method = method_commit(args.method, args.root)
    scripts_at_head(args.root)
    ledger_open(args, method, 'zero', [p_.split('=', 1)[-1] for p_ in (args.run or [])] +
                [p_.split('=', 1)[0] for p_ in (getattr(args, 'probe', None) or [])])
    runs = parse_runs(args.run)
    if 'claim' not in runs or 'second' not in runs:
        raise Refused('zero needs --run claim=DIR and --run second=DIR')
    records = dict(r.split('=', 1) for r in (args.record or []))
    probes = fixed_probes(parse_probes(args.probe), getattr(args, 'probes_tsv', PROBES_TSV))
    for d, _, _ in probes:
        probe_binary(d, args.root)
    sets, lists = datasets(runs, records, args.root)
    inputs = ([d.pgn for d in sets.values()] + [os.path.join(d.path, 'report.txt') for d in sets.values()] +
              [d.record[0] for d in sets.values() if d.record] +
              [os.path.join(p, f) for p, _, _ in probes for f in ('games.pgn', 'ccrl_list.html', 'manifest.tsv')] +
              [r for _, r, _ in probes] + list_inputs(args.root) +
              [os.path.join(args.root, 'adocs', 'data', f) for f in ('S267_gauntlet_reading.txt',
                                                                    'S240_rating_report.txt')])
    out = Out(args.out, 'zero', method, inputs)
    out('S380 zero-cost analyses; B = %d, seed %d, formula tolerance %.2f' % (B, SEED, FORMULA_TOLERANCE))
    out('')
    out('=== the base figures, reproduced before anything new (accept (2), F15) ===')
    bases = {tag: reproduce_set(out, d, args.ordo) for tag, d in sets.items()}
    probe_games = reproduce_probes(out, probes, lists, args.ordo, args.root)
    out('')
    out('=== the line structure (P1) ===')
    for d in sets.values():
        for src in d.sources:
            for line in src.describe():
                out(line)
    tags = list(sets)
    for x, y in itertools.combinations(tags, 2):
        out('lines shared by %s and %s: %d' % (x, y, len(set().union(*(s_.lines() for s_ in sets[x].sources)) &
                                                      set().union(*(s_.lines() for s_ in sets[y].sources)))))
    facts = {tag: analyse_set(out, d, bases[tag], args.ordo) for tag, d in sets.items()}
    out('')
    out('=== C1a, C1b, C2 (zero cost), C5c ===')
    c1a(out, facts, args.root)
    c1b(out, probe_diffs(out, probe_games, lists, args.ordo), facts)
    c5c(out, facts['second'])
    out.write()
    ledger_close(args, method, 'zero', 'written %s' % args.out, inputs)
    return 0


# ------------------------------------------------------------------------------------------- O's reading

def exit_key(book_line):
    return 'exit:' + hashlib.sha256(book_line.encode('utf-8')).hexdigest()[:16]


def final_key(g):
    """A game's final position by the game itself -- names, result and moves -- so the claim's games inside S375's
    pooled file are the same positions and are valued once (review 1, F11)."""
    text = '%s|%s|%s|%s' % (g['white'], g['black'], g['result'], ' '.join(san for san, _ in g['moves']))
    return 'final:' + hashlib.sha256(text.encode('utf-8')).hexdigest()[:16]


def read_raw(paths, method, wanted_keys=None, shas=()):
    """O's values, refused unless every raw file has its done sidecar (the file's sha256, written by O as its last
    act), names this method and every set's PGN, and together with its listed refusals holds every position the
    sets ask for (review 1, F6)."""
    values, refused = {}, set()
    for p in paths:
        done = p[:-4] + '.done'
        if not os.path.exists(done) or open(done, encoding='utf-8').read().split()[:1] != [file_sha256(p)]:
            raise Refused('%s has no done marker of its own bytes: O did not finish it' % p)
        head = read_header(p)
        for sha in shas:
            if '# pgn %s' % sha not in head:
                raise Refused('%s was not made from the PGN %s' % (p, sha[:12]))
        values.update(_read_raw_one(p, method))
        ref = p[:-4] + '.refused'
        if os.path.exists(ref):
            refused |= {l.split()[0] for l in open(ref, encoding='utf-8') if l.strip() and not l.startswith('#')}
    if wanted_keys is not None:
        missing = set(wanted_keys) - set(values) - refused
        if missing:
            raise Refused('O holds no value and no listed refusal for %d position(s), e.g. %s: not a whole O' % (
                len(missing), sorted(missing)[:3]))
    return values, refused


def _read_raw_one(p, method):
    """{key: (v from the side to move, side to move)} from O's raw files, each checked for this method."""
    out = {}
    head = read_header(p)
    if '# method %s' % method not in head or '# script S380_causes.py %s' % SCRIPTS['S380_causes.py'] not in head:
        raise Refused('%s was not written by this S380_causes.py under method %s' % (p, method[:12]))
    with open(p, encoding='utf-8') as fh:
        rows = [l.rstrip('\n').split('\t') for l in fh if not l.startswith('#')]
    cols = rows[0]
    for r in rows[1:]:
        rec = dict(zip(cols, r))
        out[rec['key']] = (float(rec['v']), rec['stm'])
    return out


def balanced_lines(vs):
    """C5b: the lines whose |v| is at or under the run's median |v| over its lines."""
    med = statistics.median(vs.values())
    return {line for line, v in vs.items() if v <= med}


def disputed(g, values):
    """C4c: an adjudicated game the oracle disputes; None when it is not adjudicated or was not valued."""
    if g['termination'] != 'adjudication':
        return None
    got = values.get(final_key(g))
    if got is None:
        return None
    v, stm = got
    if g['result'] == '1/2-1/2':
        return abs(v) >= DISPUTE_DRAW
    loser = 'w' if g['result'] == '0-1' else 'b'
    v_loser = v if stm == loser else -v
    return v_loser >= DISPUTE_RESIGN


def cmd_o_read(args):
    method = method_commit(args.method, args.root)
    scripts_at_head(args.root)
    ledger_open(args, method, 'o-read', [p_.split('=', 1)[-1] for p_ in (args.run or [])] +
                [p_.split('=', 1)[0] for p_ in (getattr(args, 'probe', None) or [])])
    runs = parse_runs(args.run)
    records = dict(r.split('=', 1) for r in (args.record or []))
    sets, _ = datasets(runs, records, args.root)
    wanted = [w[0] for w in oracle_wanted(sets)]
    values, refused = read_raw(args.raw, method, wanted, [d.sha for d in sets.values()])
    inputs = [d.pgn for d in sets.values()] + list(args.raw)
    out = Out(args.out, 'o-read', method, inputs)
    out('O: %d positions asked, %d valued, %d refused by the two replays (listed by O)' % (
        len(wanted), len(set(wanted) & set(values)), len(set(wanted) & refused)))
    if getattr(args, 's379_raw', None):
        mine = {}
        for p in args.raw:
            with open(p, encoding='utf-8') as fh:
                rows = [l.rstrip('\n').split('\t') for l in fh if not l.startswith('#')]
            mine.update({x[rows[0].index('fen')]: float(x[rows[0].index('v')]) for x in rows[1:]})
        both = []
        for p in args.s379_raw:
            with open(p, encoding='utf-8') as fh:
                rows = [l.rstrip('\n').split('\t') for l in fh if not l.startswith('#')]
            for x in rows[1:]:
                fen = x[rows[0].index('fen')]
                if fen in mine:
                    both.append(abs(mine[fen] - float(x[rows[0].index('v')])))
        out('agreement with S379\'s in-game scores (described, P16): %d positions in both, |difference| mean %s, max %s'
            % (len(both), '%.1f' % statistics.fmean(both) if both else '-', '%.0f' % max(both) if both else '-'))
    for tag, ds in sets.items():
        out('')
        out('=== O: %s at %s ===' % (ds.name, ds.control))
        names = ds.anchors
        point = ordo_star(ds.games, ds.cand, ds.lists, args.ordo)
        # C4c.
        flags = {g['idx']: disputed(g, values) for g in ds.games}
        missing = sum(1 for g in ds.games if g['termination'] == 'adjudication' and flags[g['idx']] is None)
        out('C4c (described, no verdict): adjudicated games whose final position O\'s two replays refused, as O '
            'listed them: %d, kept in every solve' % missing)
        for a in names:
            mine = [g for g in ds.games if g['anchor'] == a and g['termination'] == 'adjudication']
            res = [g for g in mine if g['result'] != '1/2-1/2']
            drw = [g for g in mine if g['result'] == '1/2-1/2']
            out('  %-20s resignations disputed %d of %d; draws disputed %d of %d' % (
                a, sum(bool(flags[g['idx']]) for g in res), len(res), sum(bool(flags[g['idx']]) for g in drw),
                len(drw)))
        keep = lambda g: not flags.get(g['idx'])
        def subset_point(f):
            try:
                return ordo_star([g for g in ds.games if f(g)], ds.cand, ds.lists, args.ordo)
            except Refused as exc:      # a subset no solve can be taken on: its parts read not separated
                return 'the subset cannot be solved: %s' % exc
        kept_point = subset_point(keep)
        # C5b: |v| at each line's exit, the run's median over its lines.
        balanced = set()
        unvalued = set()
        for s in ds.sources:
            vs = {}
            for line in s.lines():
                got = values.get(exit_key(line))
                if got is None:          # O's replays refused it, as O listed (read_raw holds the rest whole)
                    unvalued.add(line)
                    continue
                vs[line] = abs(got[0])
            med = statistics.median(vs.values())
            balanced |= balanced_lines(vs)
            out('C5b: %s, %d lines, median |v| %.1f; balanced half %d lines' % (
                s.label, len(vs), med, sum(1 for v in vs.values() if v <= med)))
        if unvalued:
            out('C5b: %d book line(s) O\'s replays refused, in neither half, counted' % len(unvalued))
        bal = lambda g: g['book_line'] in balanced
        bal_point = subset_point(bal)
        unb = lambda g: g['book_line'] not in balanced and g['book_line'] not in unvalued
        unb_point = subset_point(unb)
        solve = lambda d, f=None: star_solves(cells_of(d, f), ds.cand, ds.lists)
        reps, failed = boot(ds, {'all': lambda d: solve(d), 'kept': lambda d: solve(d, keep),
                                 'bal': lambda d: solve(d, bal),
                                 'unb': lambda d: solve(d, unb)}, 'o')
        ok = max(abs(point[a] - star_solves(cells_of(ds.games), ds.cand, ds.lists)[a]) for a in names) \
            <= FORMULA_TOLERANCE
        for part, sub, k_, note_ in (('C4c', kept_point, 'kept', ''), ('C5b', bal_point, 'bal', ' (the balanced half alone)')):
            if isinstance(sub, str):
                out.verdict(part, ds.name, ds.control, 'adjustment', 'not separated', sub)
            else:
                adjustment(out, part, ds, point, sub, reps['all'], reps[k_], names, failed['all'] + failed[k_], ok, note_)
        if isinstance(bal_point, str) or isinstance(unb_point, str):
            out.verdict('C5b (interaction)', ds.name, ds.control, 'test', 'not separated',
                        bal_point if isinstance(bal_point, str) else unb_point)
        elif failed['bal'] or failed['unb'] or not ok:
            out.verdict('C5b (interaction)', ds.name, ds.control, 'test', 'not separated', 'the bootstrap or the solver')
        else:
            diff = {a: bal_point[a] - unb_point[a] for a in names}
            vd = {a: variance([rb[a] - ru[a] for rb, ru in zip(reps['bal'], reps['unb'])]) for a in names}
            q, _ = dl([diff[a] for a in names], [vd[a] for a in names])
            crit = chi2_ppf(0.95, len(names) - 1)
            out.verdict('C5b (interaction)', ds.name, ds.control, 'test', over_word(q, crit),
                        'line by anchor: Q over the anchors\' balanced-less-unbalanced differences %.2f on %d df '
                        'against %.2f' % (q, len(names) - 1, crit))
    out.write()
    ledger_close(args, method, 'o-read', 'written %s' % args.out, inputs)
    return 0


# ------------------------------------------------------------------------------------------- E1, E2, E3

SEVEN = ('Inanis 1.5.0', 'Drofa 3.1.0', 'Marvin 3.5.0', 'Altair', 'Counter 3.7', 'Topple 0.7.5',
         'Bread Engine 1.6.0')


# The stage's units (S380_stage.sh holds the same lists): E1's hubs, hub first; E2 and E3 one run each.
E1_HUBS = {
    'e1-nine': (('Leorik 2.1', 'Blunder 7.1.0', 'Blunder 8.5.5', 'Nawito-22.07'),
                ('Puffin 5.0', 'Nawito-22.07', 'FabChess v1.16 BMI2', 'Stash v30.0'),
                ('Blunder 8.5.5', 'Nawito-22.07', 'Leorik 2.4'), ('Weiss 1.1', 'Leorik 2.4', 'Stash v30.0'),
                ('FabChess v1.16 BMI2', 'Stash v30.0')),
    'e1-seven': tuple((hub,) + ('Inanis 1.5.0', 'Drofa 3.1.0', 'Marvin 3.5.0', 'Altair', 'Counter 3.7', 'Topple 0.7.5',
                                'Bread Engine 1.6.0') for hub in ('Puffin 5.0', 'FabChess v1.16 BMI2', 'Stash v30.0'))}
ROUNDS = {'e1-nine': 100, 'e1-seven': 100, 'e2': 335, 'e3': 335}


def unit_name(stage, hub=None):
    return '%s:%s' % (stage, hub or 'run')


def stage_units(root, method, stage, units):
    """F2 (iii), F8: each unit's first valid run from the ledger, its directory checked (this method, this stage,
    2 x rounds games a pairing); a unit void twice is returned as dropped; a unit neither is refused (the stage is
    not finished)."""
    read, dropped = {}, []
    for u in units:
        valid, voids, pending = unit_state(root, method, u)
        if valid:
            d = valid[0]
            with open(os.path.join(d, '..', 'preflight.txt'), encoding='utf-8') as fh:
                text = fh.read()
            if 'method      %s' % method not in text or not re.search(r'^S380 %s,' % re.escape(u.split(':')[0]),
                                                                       text, re.M):
                raise Refused('%s is not an S380 %s run under method %s' % (d, u, method[:12]))
            read[u] = os.path.join(d, 'games.pgn')
        elif voids >= 2:
            dropped.append(u)
        else:
            raise Refused('%s has no valid run and %d void(s) in the ledger: the stage is not finished' % (u, voids))
    return read, dropped


def check_counts(games, rounds, label):
    per = {}
    for g in games:
        k = frozenset((g['white'], g['black']))
        per[k] = per.get(k, 0) + 1
    bad = ['%s %d' % (' vs '.join(sorted(k)), n) for k, n in per.items() if n != 2 * rounds]
    if bad:
        raise Refused('%s: pairings not at %d games: %s' % (label, 2 * rounds, '; '.join(bad)))


def void_twice_lines(out, parts, setname, units):
    for part, kind in parts:
        out.verdict(part, setname, '10+0.2', kind, 'not separated', 'not separated (void twice): %s' % ', '.join(units))


def pool_ratings(r, names, lists):
    shift = statistics.fmean(lists[a] for a in names) - statistics.fmean(r[a] for a in names)
    return {a: r[a] + shift for a in names}


def residual_chi2(games, r, wa, names):
    """C2: E1's own fit, each pair's observed score against the fit's, its variance from the pair's lines."""
    pairs = {}
    for g in games:
        pairs.setdefault(frozenset((g['white'], g['black'])), []).append(g)
    chi2 = 0.0
    for key, gs in pairs.items():
        a = sorted(key)[0]
        obs = sum(g['wp'] if g['white'] == a else 1 - g['wp'] for g in gs)
        exp = sum(expected(r[g['white']] - r[g['black']] + wa) if g['white'] == a
                  else 1 - expected(r[g['white']] - r[g['black']] + wa) for g in gs)
        lines = {}
        for g in gs:
            lines.setdefault(g['book_line'], []).append(g['wp'] if g['white'] == a else 1 - g['wp'])
        per = [sum(v) for v in lines.values()]
        var = statistics.variance(per) * len(per) if len(per) > 1 else float('nan')
        chi2 += (obs - exp) ** 2 / var
    df = len(pairs) - (len(names) - 1)
    return chi2, df, len(pairs)


def cmd_e1(args):
    method = method_commit(args.method, args.root)
    scripts_at_head(args.root)
    ledger_open(args, method, 'e1 %s' % args.set, [p_.split('=', 1)[-1] for p_ in (args.run or [])] +
                [p_.split('=', 1)[0] for p_ in (getattr(args, 'probe', None) or [])])
    names = NINE if args.set == 'nine' else NINE + SEVEN
    runs = parse_runs(args.run)
    want = 'claim' if args.set == 'nine' else 'pooled10'
    if want not in runs:
        raise Refused('e1 --set %s needs --run %s=DIR' % (args.set, want))
    records = dict(r.split('=', 1) for r in (args.record or []))
    probes = fixed_probes(parse_probes(args.probe), getattr(args, 'probes_tsv', PROBES_TSV))
    sets, lists = datasets({want: runs[want]}, records, args.root)
    ds = sets[want]
    stages = ('e1-nine',) if args.set == 'nine' else ('e1-nine', 'e1-seven')
    pgns, dropped = {}, []
    for st in stages:
        got, gone = stage_units(args.root, method, st, [unit_name(st, h[0]) for h in E1_HUBS[st]])
        pgns.update(got)
        dropped += gone
    pool_sources, pool_games = [], []
    for d, _, sha in probes:
        probe_binary(d, args.root)
    shas = {os.path.join(d, 'games.pgn'): sha for d, _, sha in probes}
    for label, p in sorted(pgns.items()) + [(os.path.basename(d), os.path.join(d, 'games.pgn')) for d, _, _ in probes]:
        if p in shas and file_sha256(p) != shas[p]:
            raise Refused('%s has sha256 %s, the fixed list %s' % (p, file_sha256(p), shas[p]))
        games = load_pool_games(p)
        if label in pgns:
            check_counts(games, ROUNDS[label.split(':')[0]], label)
        games = [g for g in games if g['white'] in names and g['black'] in names]
        if games:
            pool_sources.append(Source('pool %s' % label, games))
            pool_games += games
    inputs = [ds.pgn] + list(pgns.values()) + [os.path.join(d, 'games.pgn') for d, _, _ in probes] + list_inputs(args.root)
    out = Out(args.out, 'e1 %s' % args.set, method, inputs)
    players = sorted({g['white'] for g in pool_games} | {g['black'] for g in pool_games})
    parts = [('C1c', 'adjustment'), ('C2', 'test'), ("C2 (E1's fit)", 'test'), ('C3b', 'test')]
    if dropped:
        out('not played (void twice): %s; their pairs are dropped and the degrees of freedom below change' %
            ', '.join(dropped))
    if players != sorted(names):
        void_twice_lines(out, parts, ds.name, dropped or ['the pool lacks %s' % sorted(set(names) - set(players))])
        out.write()
        ledger_close(args, method, 'e1 %s' % args.set, 'not separated (void twice)')
        return 0
    pl = {a: lists[a][1] for a in names}
    out('=== E1, %s: %d pool games over %d pairs ===' % (args.set, len(pool_games),
                                                       len({frozenset((g['white'], g['black'])) for g in pool_games})))
    for src in pool_sources:
        for line in src.describe():
            out(line)
    r, wa = fit(cells_of(pool_games))
    here_fit = pool_ratings(r, names, pl)
    o = ordo_pool(pool_games, statistics.fmean(pl.values()), args.ordo)
    worst = max(abs(o[a] - here_fit[a]) for a in names)
    point = ordo_star(ds.games, ds.cand, {a: ds.lists[a] for a in names}, args.ordo)
    cfit = star_solves(cells_of(ds.games), ds.cand, {a: ds.lists[a] for a in names})
    ok = worst <= FORMULA_TOLERANCE and max(abs(point[a] - cfit[a]) for a in names) <= FORMULA_TOLERANCE
    out('the pool fit against ordo -a %.2f: worst %.3f; chesso\'s fit against ordo: %s' % (
        statistics.fmean(pl.values()), worst, 'within' if ok else 'OVER'))
    here = {a: o[a] for a in names}
    delta = {a: pl[a] - here[a] for a in names}
    after = {a: point[a] - delta[a] for a in names}
    every = ds.sources + pool_sources
    reps_b, reps_a, reps_h, failed = [], [], [], 0
    for draw in replicates(every, 'e1:%s' % args.set):
        chesso = [g for g in draw if CLAIM_NAME in (g['white'], g['black'])]
        pool = [g for g in draw if CLAIM_NAME not in (g['white'], g['black'])]
        try:
            sv = star_solves(cells_of(chesso), ds.cand, {a: ds.lists[a] for a in names})
            h = pool_ratings(fit(cells_of(pool))[0], names, pl)
        except Refused:
            failed += 1
            reps_b.append(None), reps_a.append(None), reps_h.append(None)
            continue
        reps_b.append(sv)
        reps_a.append({a: sv[a] - (pl[a] - h[a]) for a in names})
        reps_h.append(h)
    why = basis(failed, ok)
    good_h = [h for h in reps_h if h is not None]
    vd = {a: variance([h[a] for h in good_h]) for a in names}
    out('C1c (described, no verdict): list less here, per anchor, with its bootstrap sd:')
    for a in names:
        out('  %-20s list %6.0f  here %7.1f  delta %+6.1f  sd %5.1f' % (a, pl[a], here[a], delta[a], math.sqrt(vd[a])))
    qd, _ = dl([delta[a] for a in names], [vd[a] for a in names])
    out('  Q of the deltas %.2f on %d df (described)' % (qd, len(names) - 1))
    adjustment(out, 'C1c', ds, point, after, reps_b, reps_a, list(names), failed, ok,
               ' (re-anchored on the ratings here; the mean is unchanged, never R)')
    off = offsets(point, names)
    xs, ys = [delta[a] for a in names], [off[a] for a in names]
    _, b, _ = ols(xs, ys)
    lam = (statistics.variance(xs) - statistics.fmean(vd.values())) / statistics.variance(xs)
    pp, total = permutation_p(xs, ys, 'C1c:%s' % args.set)
    share = 1 - sum((y - b * (x - statistics.fmean(xs)) - statistics.fmean(ys)) ** 2 for x, y in zip(xs, ys)) / \
        sum((y - statistics.fmean(ys)) ** 2 for y in ys)
    out('C1c (described, no verdict): slope of offsets on deltas %.3f, share of fit %.2f, permutation p %.4f over %d; '
        'reliability of the deltas %.3f; corrected %s' % (b, share, pp, total, lam,
                                                          ('%.3f' % (b / lam)) if lam > 0 else 'n/a'))
    good = [x for x in reps_a if x is not None]
    va = variances(reps_a, names)
    qdiag, _ = dl([after[a] for a in names], [va[a] for a in names])
    if why:
        out.verdict('C2', ds.name, ds.control, 'test', 'not separated', why)
    else:
        gq, df, _ = generalised_q([after[a] for a in names], [[x[a] for a in names] for x in good])
        crit = chi2_ppf(0.95, df)
        out.verdict('C2', ds.name, ds.control, 'test', over_word(gq, crit),
                    'non-transitivity after re-anchoring: generalised Q %.2f on %d df against %.2f (B = %d); diagonal '
                    'Q %.2f with the combined errors beside, described%s' % (gq, df, crit, len(good), qdiag, ds.flag()))
    chi2, df, npairs = residual_chi2(pool_games, r, wa, names)
    crit = chi2_ppf(0.95, df)
    out.verdict("C2 (E1's fit)", ds.name, ds.control, 'test', over_word(chi2, crit),
                'the anchors among themselves: residual chi-squared %.2f over %d pairs on %d df against %.2f' % (
                    chi2, npairs, df, crit))
    xs = [pl[a] for a in names]
    _, b0, se = ols(xs, [here[a] for a in names])
    h = t_ppf(0.975, len(names) - 2) * se
    blo, bhi = interval([ols(xs, [hh[a] for a in names])[1] for hh in good_h])
    out.verdict('C3b', ds.name, ds.control, 'test', 'not separated' if why else interval_word(b0 - h, b0 + h, 1.0),
                'slope of the ratings here on the list %.3f, 95 %% [%.3f, %.3f] (t at %d, from the residuals), against '
                '1; the pool bootstrap\'s [%.3f, %.3f] beside, game noise alone%s' % (
                    b0, b0 - h, b0 + h, len(names) - 2, blo, bhi, ('; ' + why) if why else ''))
    # (c): the set's other control, where its data exist -- S152's second run for the nine, S375's pooled 30+0.6
    # for the sixteen -- described only.
    other = 'second' if args.set == 'nine' else 'pooled30'
    if other in runs:
        sec = datasets({other: runs[other]}, records, args.root)[0][other]
        sp = ordo_star(sec.games, sec.cand, sec.lists, args.ordo)
        re30 = {a: sp[a] - delta[a] for a in names}
        q30, t30 = dl([re30[a] for a in names], [va[a] for a in names])
        out('C1c and C2 at 30+0.6 (described, no verdict; 10+0.2 measurements applied across controls): re-anchored '
            'Q %.2f, tau^2 %.1f, against list-anchored tau^2 %.1f' % (
                q30, t30, dl([sp[a] for a in names], [va[a] for a in names])[1]))
    out.write()
    ledger_close(args, method, 'e1 %s' % args.set, 'written %s' % args.out, inputs)
    return 0


def forfeits_of(games, engine):
    return sum(1 for g in games if g['termination'] == 'time forfeit' and
               ((g['white'] == engine and g['result'] == '0-1') or (g['black'] == engine and g['result'] == '1-0')))


E2_PARTS = [('C1d', 'paired experiment')] * 3 + [('C1d', 'adjustment')] + [('E2 replay', 'test')] * 3


def cmd_e2(args):
    method = method_commit(args.method, args.root)
    scripts_at_head(args.root)
    ledger_open(args, method, 'e2', [p_.split('=', 1)[-1] for p_ in (args.run or [])] +
                [p_.split('=', 1)[0] for p_ in (getattr(args, 'probe', None) or [])])
    runs = parse_runs(args.run)
    sets, lists = datasets({'claim': runs['claim']}, {}, args.root)
    claim = sets['claim']
    got, dropped = stage_units(args.root, method, 'e2', [unit_name('e2')])
    inputs = [claim.pgn] + list(got.values()) + list_inputs(args.root)
    out = Out(args.out, 'e2', method, inputs)
    if dropped:
        for part, kind in E2_PARTS:
            out.verdict(part, 'E2', '10+0.2', kind, 'not separated', 'not separated (void twice)')
        out.write()
        ledger_close(args, method, 'e2', 'not separated (void twice)')
        return 0
    pgn = got[unit_name('e2')]
    games, cand, tc, _ = load_games(pgn, CLAIM_NAME)
    arms = {g['anchor'] for g in games}
    want = {x for t in E2_TWINS for x in t[:2]}
    if arms != want or tc != '10+0.2':
        raise Refused('E2\'s PGN plays %s at %s, not the six arms at 10+0.2' % (sorted(arms), tc))
    check_counts(games, ROUNDS['e2'], 'E2')
    n_c = forfeits_of(games, cand)
    if 100.0 * n_c / len(games) > FORFEIT_PCT:
        raise Refused('chesso lost %d of %d games on time, over %.1f %%: the stage is void (S152 clause (2))' % (
            n_c, len(games), FORFEIT_PCT))
    src = Source('E2', games)
    for line in src.describe():
        out(line)
    alist = {arm: lists[t[0]][1] for t in E2_TWINS for arm in t[:2]}
    point = ordo_star(games, cand, alist, args.ordo)
    fitted = star_solves(cells_of(games), cand, alist)
    ok = max(abs(point[a] - fitted[a]) for a in alist) <= FORMULA_TOLERANCE
    reps, failed = [], 0
    for d in replicates([src], 'e2'):
        try:
            reps.append(star_solves(cells_of(d), cand, alist))
        except Refused:
            failed += 1
            reps.append(None)
    cpoint = ordo_star(claim.games, claim.cand, claim.lists, args.ordo)
    creps, cfailed = boot(claim, {'all': lambda d: star_solves(cells_of(d), claim.cand, claim.lists)}, 'zero')
    creps = creps['all']
    why = basis(failed + cfailed['all'], ok)
    playable = {}
    for arm in alist:
        mine = [g for g in games if g['anchor'] == arm]
        n = forfeits_of(games, arm)
        playable[arm] = 100.0 * n / len(mine) <= FORFEIT_PCT
        out('arm %-26s %4d games, %d time forfeit(s), %.2f %% against %.1f %%: %s (described)' % (
            arm, len(mine), n, 100.0 * n / len(mine), FORFEIT_PCT, 'playable' if playable[arm] else 'not playable here'))
    moved = dict(cpoint)
    moved_reps = [dict(c) if c is not None else None for c in creps]
    pairs = [(i, r) for i, r in enumerate(reps) if r is not None]
    for default, changed, _ in E2_TWINS:
        if not (playable[changed] and playable[default]):
            gone = [a for a in (default, changed) if not playable[a]]
            out.verdict('C1d', default, '10+0.2', 'paired experiment', 'not separated',
                        'not separated (arm not playable): %s not playable here' % ', '.join(gone))
            continue
        d = point[changed] - point[default]
        ds_ = [r[changed] - r[default] for _, r in pairs]
        lo, hi = interval(ds_)
        out.verdict('C1d', default, '10+0.2', 'paired experiment', 'not separated' if why else interval_word(lo, hi),
                    'chesso\'s solve against %s less against %s %+.1f, 95 %% [%.1f, %.1f]%s%s' % (
                        changed, default, d, lo, hi, src.partial and ' [line sets overlap in part]' or '',
                        ('; ' + why) if why else ''))
        moved[default] = cpoint[default] + d
        for k, c in enumerate(moved_reps):
            if c is not None:
                c[default] = c[default] + ds_[k % len(ds_)]
    if all(moved[a] == cpoint[a] for a in NINE):
        out.verdict('C1d', claim.name, claim.control, 'adjustment', 'not separated',
                    'the adjustment cannot be computed: no twin pair is playable')
    else:
        adjustment(out, 'C1d', claim, cpoint, moved, creps, moved_reps, list(NINE), failed + cfailed['all'], ok,
                   ' (the nine moved by the playable differences)')
    for default, _, _ in E2_TWINS:
        if not playable[default]:
            out.verdict('E2 replay', default, '10+0.2', 'test', 'not separated',
                        'not separated (arm not playable): %s not playable here' % default)
            continue
        d = point[default] - cpoint[default]
        dd = [r[default] - c[default] for r, c in zip(reps, creps) if c is not None and r is not None]
        lo, hi = interval(dd)
        out.verdict('E2 replay', default, '10+0.2', 'test', 'not separated' if why else interval_word(lo, hi),
                    'the default arm played again less S152\'s solve %+.1f, 95 %% [%.1f, %.1f]%s' % (
                        d, lo, hi, ('; ' + why) if why else ''))
    out.write()
    ledger_close(args, method, 'e2', 'written %s' % args.out, inputs)
    return 0


def cmd_e3(args):
    method = method_commit(args.method, args.root)
    scripts_at_head(args.root)
    ledger_open(args, method, 'e3', [p_.split('=', 1)[-1] for p_ in (args.run or [])] +
                [p_.split('=', 1)[0] for p_ in (getattr(args, 'probe', None) or [])])
    check_header(args.zero, method, 'zero')
    with open(args.zero, encoding='utf-8') as fh:
        if 'S380-E3-TRIGGER: yes' not in fh.read().splitlines():
            raise Refused('%s does not read S380-E3-TRIGGER: yes: E3 is not played (C5c)' % args.zero)
    runs = parse_runs(args.run)
    sets, lists = datasets({'claim': runs['claim']}, {}, args.root)
    claim = sets['claim']
    got, dropped = stage_units(args.root, method, 'e3', [unit_name('e3')])
    inputs = [claim.pgn, args.zero] + list(got.values()) + list_inputs(args.root)
    out = Out(args.out, 'e3', method, inputs)
    two = [a for a, _ in C5C_ANCHORS]
    # The expectation under a pure draw effect, from the claim's own games, before the replay's are read (F16).
    cpoint = ordo_star(claim.games, claim.cand, claim.lists, args.ordo)
    claim_r = statistics.fmean(cpoint.values())
    creps, cfailed = boot(claim, {'all': lambda d: star_solves(cells_of(d), claim.cand, claim.lists)}, 'zero')
    coff = [offsets(c, NINE) for c in creps['all'] if c is not None]
    out('under a pure draw effect each replay offset is centred on 0 with the pairing\'s error, from the claim\'s own '
        'bootstrap: sd %s; S152\'s R from its own solves %.2f (recorded %.2f)' % (
            ', '.join('%s %.1f' % (a, statistics.stdev([c[a] for c in coff])) for a in two), claim_r, CLAIM_R))
    if dropped:
        for _ in two:
            out.verdict('C5c (E3)', 'nine', '10+0.2', 'replay', 'not separated', 'not separated (void twice)')
        out.write()
        ledger_close(args, method, 'e3', 'not separated (void twice)')
        return 0
    games, cand, tc, _ = load_games(got[unit_name('e3')], CLAIM_NAME)
    if {g['anchor'] for g in games} != set(two) or tc != '10+0.2':
        raise Refused('E3 plays %s at %s' % (sorted({g['anchor'] for g in games}), tc))
    check_counts(games, ROUNDS['e3'], 'E3')
    src = Source('E3', games)
    alist = {a: lists[a][1] for a in two}
    point = ordo_star(games, cand, alist, args.ordo)
    ok = max(abs(point[a] - star_solves(cells_of(games), cand, alist)[a]) for a in two) <= FORMULA_TOLERANCE
    reps, failed = [], 0
    for d in replicates([src], 'e3'):
        try:
            reps.append(star_solves(cells_of(d), cand, alist))
        except Refused:
            failed += 1
    why = basis(failed + cfailed['all'], ok)
    rmeans = [statistics.fmean(c.values()) for c in creps['all'] if c is not None]
    for anchor, first in C5C_ANCHORS:
        off = point[anchor] - claim_r
        xs = [r[anchor] - m for r, m in zip(reps, rmeans)]
        lo, hi = interval(xs)
        word = 'not separated' if why else replay_word(lo, hi, first)
        out.verdict('C5c (E3)', 'nine', '10+0.2', 'replay', word,
                    '%s: replay offset %+.1f against the claim\'s %+.1f, 95 %% [%.1f, %.1f]%s%s' % (
                        anchor, off, first, lo, hi, '' if word != 'regresses' or not excludes(lo, hi)
                        else ' (the sign reversed)', ('; ' + why) if why else (src.partial and ' [partial]' or '')))
    out('beside: the replay\'s Leorik 2.4 less Leorik 2.1 %.1f against the claim\'s %.1f' % (
        point['Leorik 2.4'] - point['Leorik 2.1'], CLAIM_SPREAD_L24_L21))
    out.write()
    ledger_close(args, method, 'e3', 'written %s' % args.out, inputs)
    return 0


def null_rate(kind, word):
    """F3: a line's chance of reading "shown" if its null held; None for a line that cannot read "shown"."""
    if word in ('not separated', 'not playable here', 'described, no verdict'):
        return None
    return {'test': 0.05, 'adjustment': 0.05, 'paired experiment': 0.05, 'replay': 0.025}.get(kind)


def cmd_count(args):
    method = method_commit(args.method, args.root)
    scripts_at_head(args.root)
    led = ledger_path(args.root)
    # The ledger is read too (its sha256, its history): an input, named in the intent row and hashed in the outcome.
    ledger_open(args, method, 'count', list(args.files) + [led])
    out = Out(args.out, 'count', method, list(args.files))
    kinds, rates, left = {}, {}, 0
    for p in args.files:
        check_header(p, method)
        with open(p, encoding='utf-8') as fh:
            for line in fh:
                if line.startswith('VERDICT | '):
                    cells = line.split(' | ')
                    kind, word = cells[4], cells[5]
                    kinds[kind] = kinds.get(kind, 0) + 1
                    rate = null_rate(kind, word)
                    if rate is None:
                        left += 1
                    else:
                        rates[rate] = rates.get(rate, 0) + 1
    counted = sum(n for k, n in kinds.items() if k in COUNTED_KINDS)
    expected = sum(r * n for r, n in rates.items())
    out('verdict lines: %d (%s)' % (counted, ', '.join('%s %d' % kv for kv in sorted(kinds.items()))))
    out('expected to read "shown" by chance if every null held: at most %.2f = %s; %d line(s) that cannot read '
        '"shown" left out; the adjustments\' share is an upper figure, their re-centred interval erring toward "not '
        'shown" (simulated 0.021 and 0.034 in all, against 0.05; review 2, N7)'
        % (expected, ' + '.join('%d x %.3f' % (n, r) for r, n in sorted(rates.items())), left))
    out('ledger %s sha256 %s through this count\'s intent row, its outcome row next (copied to adocs/data/ with the '
        'reading)' % (led, file_sha256(led) if os.path.exists(led) else 'none'))
    out('no correction for multiplicity is applied; no line is read as more than itself (S380 (f))')
    for line in ledger_history(args.root, method):
        out('ledger: ' + line)
    out.write()
    ledger_close(args, method, 'count', 'written %s' % args.out, list(args.files) + [led])
    return 0


# ------------------------------------------------------------------------------------------- O, the oracle stage

def oracle_wanted(sets):
    """O's positions before any replay, in a fixed order, each distinct position once across the sets (F11):
    (key, kind, set tag, game)."""
    wanted, seen = [], set()
    for tag, ds in sets.items():
        for g in ds.games:
            for key, kind in ((exit_key(g['book_line']), 'bookexit'),
                              (final_key(g), 'final') if g['termination'] == 'adjudication' else (None, None)):
                if key and key not in seen:
                    seen.add(key)
                    wanted.append((key, kind, tag, g))
    return wanted


O_HOURS_MAX = 4.0


def o_parts(wanted, per_position, workers):
    """F2 (iv): O split by run, by code, from the calibration's seconds a position a worker: runs in order, a part
    closed before it would pass four hours; a single run over four hours is refused (no split below a run)."""
    by_run = {}
    for key, _, tag, _ in wanted:
        by_run.setdefault(tag, []).append(key)
    parts, cur, hours = [], [], 0.0
    for tag, keys in by_run.items():
        h = len(keys) * per_position / workers / 3600.0
        if h > O_HOURS_MAX:
            raise Refused('%s alone is %.2f h of O, over four hours: for the coordinator' % (tag, h))
        if cur and hours + h > O_HOURS_MAX:
            parts.append(cur)
            cur, hours = [], 0.0
        cur.append(tag)
        hours += h
    parts.append(cur)
    return parts, {tag: len(k) for tag, k in by_run.items()}


def oracle_items(wanted, converter, out):
    """O's items, each one position scored cold: every distinct book exit of every set's games, and the final
    position of every adjudicated game, built by S379's two replays; a game they disagree on is dropped and counted,
    and O stops when the drops pass S379's REFUSAL_STOP of the positions asked."""
    oracle = _load('S379_oracle', os.path.join(HERE, 'S379_oracle.py'))
    items, refused = [], []
    for key, kind, tag, g in wanted:
        try:
            if kind == 'bookexit':
                fen, phase = oracle.book_exit(converter, g['book_line'])
                ply, idx = len(g['book_line'].split()), ''
            else:
                fen, phase = oracle.positions_of(converter, [san for san, _ in g['moves']])[-1]
                ply, idx = g['plies'], g['idx']
        except oracle.ReplayMismatch as exc:
            refused.append((key, '%s %s: ply %s, %s' % (tag, kind, exc.ply, exc.reason)))
            continue
        items.append({'key': key, 'name': '%s %s' % (tag, key), 'per_position': True, 'positions': [
            {'idx': idx, 'ply': ply, 'stm': fen.split()[1], 'phase': phase, 'fen': fen, 'san': '-', 'role': kind}]})
    for key, detail in refused:
        out('  REFUSED %s %s' % (key, detail))
    out('items %d of %d asked; the two replays refused %d' % (len(items), len(wanted), len(refused)))
    if len(refused) > oracle.REFUSAL_STOP * max(1, len(wanted)):
        raise Refused('the two replays refuse %d of %d, over %.0f %%: for the coordinator (S379 RP1)' % (
            len(refused), len(wanted), 100 * oracle.REFUSAL_STOP))
    return items, refused   # N2: the refused positions themselves, key first, which O writes and o-read reads


def cmd_oracle(args):
    oracle = _load('S379_oracle', os.path.join(HERE, 'S379_oracle.py'))
    method = method_commit(args.method, args.root)
    unit = 'o-calibrate' if args.calibrate else 'o part %s' % (args.part or 'all')
    scripts_at_head(args.root)
    ledger_open(args, method, unit, [p_.split('=', 1)[-1] for p_ in (args.run or [])] +
                [p_.split('=', 1)[0] for p_ in (getattr(args, 'probe', None) or [])])
    runs = parse_runs(args.run)
    sets, _ = datasets(runs, dict(r.split('=', 1) for r in (args.record or [])), args.root)
    os.makedirs(args.out_dir, exist_ok=True)
    out = Out(os.path.join(args.out_dir, 'o_log.txt'), 'oracle', method, [d.pgn for d in sets.values()])
    fixed = oracle.FIXED
    ns = argparse.Namespace(workers=args.workers, engine=fixed['engine'], syzygy=fixed['syzygy'], chesso=None,
                            base_nodes=fixed['base_nodes'], deep_nodes=fixed['deep_nodes'])
    wanted = oracle_wanted(sets)
    whole = len(wanted)
    if args.calibrate:   # every k-th position, k fixed by the count: the same sample from the same runs
        wanted = wanted[::max(1, whole // args.calibrate)][:args.calibrate]
    elif args.part:
        price = os.path.join(args.price)
        check_header(price, method, 'o-price')
        parts = [l.split('\t')[1].strip().split(',') for l in open(price, encoding='utf-8')
                 if l.startswith('part\t')]
        if not 1 <= args.part <= len(parts):
            raise Refused('the price file names %d part(s), not %d' % (len(parts), args.part))
        mine = set(parts[args.part - 1])
        wanted = [w for w in wanted if w[2] in mine]
    items, refused = oracle_items(wanted, fixed['converter'], out)
    sf = oracle.stockfish_id(ns.engine)
    head = (['method %s' % method] + ['pgn %s' % d.sha for d in sets.values()] +
            ['script %s %s' % kv for kv in sorted(SCRIPTS.items())] +
            ['script %s %s' % kv for kv in sorted(oracle.SCRIPTS.items())] +
            ['stage o part %s' % ('calibration' if args.calibrate else (args.part or 'all')),
             'nodes %d' % fixed['nodes'], 'tablebase %s' % (ns.syzygy or 'none'), 'oracle %s' % sf,
             'cold ucinewgame before every position'])
    name = 'raw_calibration' if args.calibrate else 'raw_o' + ('_part%d' % args.part if args.part else '')
    raw = os.path.join(args.out_dir, name + '.tsv')
    with open(os.path.join(args.out_dir, name + '.refused'), 'w', encoding='utf-8') as fh:
        fh.write('# positions O\'s two replays refused: key, then why (S379 RP1)\n' +
                 ''.join('%s\t%s\n' % (k, why) for k, why in refused))
    started = time.time()
    oracle.run_items(items, ns, 'nodes %d' % fixed['nodes'], raw, head, out, args.resume)
    took = time.time() - started
    with open(os.path.join(args.out_dir, name + '.done'), 'w', encoding='utf-8') as fh:
        fh.write('%s %d positions valued\n' % (file_sha256(raw), len(items)))
    if args.calibrate:
        per = took * args.workers / max(1, len(items))
        parts, counts = o_parts(oracle_wanted(sets), per, args.workers)
        po = Out(os.path.join(args.out_dir, 'o_price.tsv'), 'o-price', method, [d.pgn for d in sets.values()],
                 echo=False)
        po('per_position\t%.4f\t%d workers\t%d positions\t%.2f h' % (per, args.workers, whole,
                                                                     whole * per / args.workers / 3600))
        for k, part in enumerate(parts, 1):
            po('part\t%s\t%.2f h\t%d positions' % (','.join(part), sum(counts[t] for t in part) * per / args.workers
                                                       / 3600, sum(counts[t] for t in part)))
        po.write()
        out('calibration: %d positions in %.0f s on %d workers: %.2f s a position a worker; O is %d positions, '
            '%.2f h, in %d part(s): %s' % (len(items), took, args.workers, per, whole, whole * per / args.workers / 3600,
                                           len(parts), ' | '.join(','.join(p) for p in parts)))
    out.write()
    ledger_close(args, method, unit, 'raw %s' % raw)
    print('S380-O-DONE %s' % raw)
    return 0


ORPHAN_RE = re.compile(r'^/home/max/ws/engines/|chesso$|/chesso-rated\.|chesso-0178dd8-native$|(^|/)stockfish$|'
                       r'(^|/)fastchess$')


def process_list():
    """`ps -eo pid=,args=` of this machine; the self-test plants its own (review 4, F2)."""
    return subprocess.run(['ps', '-eo', 'pid=,args='], capture_output=True, text=True).stdout


def orphans_alive(listing=None):
    out = process_list() if listing is None else listing
    return [l.strip() for l in out.splitlines() if len(l.split()) > 1 and ORPHAN_RE.search(l.split()[1])]


def unit_rows(root, unit):
    return [r_ for r_ in ledger_rows(root) if r_['unit'] == unit]


def cmd_unit(args):
    """The stage's ledger of its units (N1, review 3). `query` and `launch`: refused after a valid run, after two voids
    (an abandoned launch is one), and while a launch has no outcome, the refusal saying whether it is "launched, not
    played" (closed by `abandon`, or by the stage's own trap) or "played, unread" (closed by `read`). `launch` records
    the unit's directory and the stage's console. `played` needs that launch; `valid` needs a `played`; `void` needs a
    launch with no outcome; `abandon` needs a launch with no `played`, and reads the console the launch recorded: it is
    refused while anything the stage would see is alive or while that console holds a marker."""
    method = method_commit(args.method, args.root)
    valid, voids, pending = unit_state(args.root, method, args.unit)
    note = args.note or ''
    rows = unit_rows(args.root, args.unit)
    played = {r_['note'] for r_ in rows if r_['event'] == 'played'}
    if args.event in ('query', 'launch'):
        if valid:
            raise Refused('%s already has a valid run (%s): not launched again' % (args.unit, valid[0]))
        if voids >= 2:
            raise Refused('%s is void twice: not launched again (method (e))' % args.unit)
        if pending:
            state = 'played, unread: run the stage\'s read' if pending[0] in played else \
                'launched, not played: abandon it once nothing of it is alive'
            raise Refused('%s has a launch with no outcome (%s), %s' % (args.unit, pending[0], state))
        scripts_at_head(args.root)
        if args.event == 'query':
            print('S380-UNIT %s may be launched (valid %d, voids %d)' % (args.unit, len(valid), voids))
            return 0
    elif note not in pending:
        raise Refused('%s %s: no launch of %s without an outcome in the ledger' % (args.unit, args.event, note))
    elif args.event == 'played' and note in played:
        raise Refused('%s played: %s is played already' % (args.unit, note))
    elif args.event == 'valid' and note not in played:
        raise Refused('%s valid: %s was launched and never played' % (args.unit, note))
    elif args.event == 'abandon':
        if note in played:
            raise Refused('%s abandon: %s has played; only the stage\'s read closes it' % (args.unit, note))
        console = [r_.get('extra', '') for r_ in rows if r_['event'] == 'launch' and r_['note'] == note][-1]
        alive = orphans_alive()
        if alive:
            raise Refused('%s abandon: processes are alive: %s' % (args.unit, '; '.join(alive[:3])))
        if not console or not os.path.exists(console):
            raise Refused('%s abandon: the launch recorded no console that exists (%r)' % (args.unit, console))
        with open(console, encoding='utf-8', errors='replace') as fh:
            if re.search(r'^S380-STAGE-(DONE|FAILED)', fh.read(), re.M):
                raise Refused('%s abandon: %s holds a marker; the stage ended and recorded its units' % (
                    args.unit, console))
    extra = getattr(args, 'console', '') if args.event == 'launch' else getattr(args, 'why', '')
    if args.event == 'void' and getattr(args, 'ruling', False):
        if not extra:
            raise Refused('a void by ruling needs its reason (--why)')
        extra = 'ruling: ' + extra
    ledger_append(args.root, args.unit, args.event, method, (), note, extra=extra or '')
    print('S380-UNIT %s %s' % (args.unit, args.event))
    return 0


def cmd_counts(args):
    """R5: every pairing of a unit's PGN at 2 x rounds games, its pairings the ones asked, before `played`. Its intent
    and its outcome are rows of the stage's unit (S397): the PGN's sha256 and the count printed, or the refusal."""
    method = method_commit(args.method, args.root)
    scripts_at_head(args.root)
    ledger_open(args, method, args.unit, [args.pgn])
    sha = file_sha256(args.pgn)
    try:
        games = load_pool_games(args.pgn)
        per = {}
        for g in games:
            k = ' vs '.join(sorted((g['white'], g['black'])))
            per[k] = per.get(k, 0) + 1
        bad = ['%s %d' % kv for kv in sorted(per.items()) if kv[1] != 2 * args.rounds]
        if len(per) != args.pairings or bad:
            raise Refused('%d pairing(s) where %d were asked; not at %d games: %s' % (
                len(per), args.pairings, 2 * args.rounds, '; '.join(bad) or 'none'))
    except Refused as exc:
        ledger_close(args, method, args.unit, 'refused %s sha256 %s: %s' % (args.pgn, sha, exc), [args.pgn])
        raise
    line = 'S380-COUNTS %d pairings at %d games' % (len(per), 2 * args.rounds)
    print(line)
    ledger_close(args, method, args.unit, 'counted %s sha256 %s: %s' % (args.pgn, sha, line), [args.pgn])
    return 0


def stage_unit_names(stage):
    if stage in E1_HUBS:
        return [unit_name(stage, h[0]) for h in E1_HUBS[stage]]
    return [unit_name(stage)]


def cmd_pending(args):
    """The stage's read (N1): each unit this launch played and the ledger holds no outcome of, as `unit<TAB>dir`."""
    method = method_commit(args.method, args.root)
    key = method_key(args.root)
    rows = [r_ for r_ in ledger_rows(args.root) if r_['key'] == key]
    done = {(r_['unit'], r_['note']) for r_ in rows if r_['event'] in OUTCOMES}
    for r_ in rows:
        if (r_['event'] == 'played' and r_['note'].startswith(os.path.abspath(args.out) + os.sep)
                and (r_['unit'], r_['note']) not in done):
            print('%s\t%s' % (r_['unit'], r_['note']))
    return 0


def cmd_complete(args):
    """Exit 0 when every unit of the stage holds a valid run or two voids (its reader may run), 1 otherwise."""
    method = method_commit(args.method, args.root)
    left = []
    for u in stage_unit_names(args.stage):
        valid, voids, pending = unit_state(args.root, method, u)
        if not valid and voids < 2:
            left.append(u)
    if left:
        print('S380-INCOMPLETE %s: %s' % (args.stage, ', '.join(left)))
        return 1
    print('S380-COMPLETE %s' % args.stage)
    return 0


def option_line_ok(answer, name, kind, default):
    """F9: an option line by name, type and default, whatever follows the default (bounds, vars)."""
    want = 'option name %s type %s default %s' % (name, kind, default)
    return any(l == want or l.startswith(want + ' ') for l in answer.splitlines())


def cmd_option_check(args):
    if not option_line_ok(sys.stdin.read(), args.name, args.type, args.default):
        raise Refused('no option line "option name %s type %s default %s"' % (args.name, args.type, args.default))
    print('S380-OPTION-OK %s' % args.name)
    return 0


# ------------------------------------------------------------------------------------------- the command line

def parser():
    P = CENSUS.marked_parser('S380-CAUSES-FAILED')
    p = P(prog='S380_causes.py')
    p.add_argument('--self-test', action='store_true')
    sub = p.add_subparsers(dest='mode')
    g = sub.add_parser('gate')
    g.add_argument('--method', required=True)
    for name in ('zero', 'o-read', 'e1', 'e2', 'e3', 'oracle'):
        q = sub.add_parser(name)
        q.add_argument('--method', required=True)
        q.add_argument('--run', action='append')
        q.add_argument('--record', action='append', help='pooled10=FILE: S375\'s recorded pooled reading')
        q.add_argument('--supersede', help='the coordinator\'s reason to run under other scripts (F2 (ii))')
        if name in ('zero', 'e1'):
            q.add_argument('--probe', action='append')
        if name == 'e1':
            q.add_argument('--set', choices=('nine', 'sixteen'), required=True)
        if name == 'e3':
            q.add_argument('--zero', required=True)
        if name == 'o-read':
            q.add_argument('--raw', action='append', required=True)
            q.add_argument('--s379-raw', action='append')
        if name == 'oracle':
            q.add_argument('--out-dir', required=True)
            q.add_argument('--workers', type=int, default=6)
            q.add_argument('--resume', action='store_true')
            q.add_argument('--calibrate', type=int, default=0)
            q.add_argument('--price')
            q.add_argument('--part', type=int, default=0)
        else:
            q.add_argument('--out', required=True)
    u = sub.add_parser('unit')
    u.add_argument('--method', required=True)
    u.add_argument('--unit', required=True)
    u.add_argument('--event', choices=('query', 'launch', 'played', 'valid', 'void', 'abandon'), required=True)
    u.add_argument('--note', default='')
    u.add_argument('--console', default='', help='launch only: the stage\'s console, recorded for abandon')
    u.add_argument('--why', default='', help='void only: the reason, recorded')
    u.add_argument('--ruling', action='store_true', help='void only: the coordinator\'s void by ruling (review 4, F1)')
    q = sub.add_parser('counts')
    q.add_argument('--method', required=True)
    q.add_argument('--unit', required=True, help='the stage\'s unit whose games.pgn this counts, STAGE:UNIT')
    q.add_argument('--pgn', required=True)
    q.add_argument('--rounds', type=int, required=True)
    q.add_argument('--pairings', type=int, required=True)
    q.add_argument('--supersede', help='the coordinator\'s reason to run under other scripts (F2 (ii))')
    q = sub.add_parser('pending')
    q.add_argument('--method', required=True)
    q.add_argument('--out', required=True)
    q = sub.add_parser('complete')
    q.add_argument('--method', required=True)
    q.add_argument('--stage', required=True)
    o = sub.add_parser('option-check')
    o.add_argument('--name', required=True)
    o.add_argument('--type', required=True)
    o.add_argument('--default', required=True)
    c = sub.add_parser('count')
    c.add_argument('--method', required=True)
    c.add_argument('--out', required=True)
    c.add_argument('--supersede', help='the coordinator\'s reason to run under other scripts (F2 (ii))')
    c.add_argument('files', nargs='+')
    return p


MODES = {'zero': cmd_zero, 'o-read': cmd_o_read, 'e1': cmd_e1, 'e2': cmd_e2, 'e3': cmd_e3, 'count': cmd_count,
         'oracle': cmd_oracle, 'unit': cmd_unit, 'option-check': cmd_option_check, 'pending': cmd_pending,
         'complete': cmd_complete, 'counts': cmd_counts}


def main(argv):
    if argv[:1] == ['--self-test-oracle']:
        fails = []
        oracle_self_test(lambda name, ok, detail='': (print('%s  %s%s' % ('ok  ' if ok else 'FAIL', name,
                                                                          (': ' + detail) if detail and not ok else '')),
                                                      fails.append(name) if not ok else None))
        print('%d failure(s)' % len(fails))
        return 1 if fails else 0
    if argv[:1] == ['--self-test']:
        return self_test(argv[1] if len(argv) > 1 else None)
    args = parser().parse_args(argv)
    if not args.mode:
        print('S380-CAUSES-FAILED: no mode', flush=True)
        return 2
    args.root = ROOT
    args.ordo = run_ordo
    marker = 'S380-%s' % args.mode.upper()
    try:
        if args.mode == 'gate':
            print('S380-GATE-OK %s' % method_commit(args.method, args.root))
            return 0
        rc = MODES[args.mode](args)
    except Refused as exc:
        print('REFUSED: %s' % exc, file=sys.stderr)
        print('%s-FAILED: %s' % (marker, exc), flush=True)
        return 1
    except Exception as exc:   # every failure ends on the marker its watcher waits for (WATCHERS)
        print('%s-FAILED: %s: %s' % (marker, type(exc).__name__, exc), flush=True)
        raise
    print('%s-DONE' % marker, flush=True)
    return rc


# ------------------------------------------------------------------------------------------- the self-test

TOK = ['%s%s%d' % (p, f, r) for p in 'QR' for f in 'abcdefgh' for r in range(1, 9)]


def planted_line(i):
    return '%s %s Kc3 Kd4' % (TOK[i % len(TOK)], TOK[i // len(TOK)])


def planted_star(cand, anchors, rounds, seed, tc='10+0.2', line_base=0, white_adv=25.0, round_base=0,
                 forfeits=None):
    """fastchess's form, as the scheduler draws lines (P1): {anchor: (chesso's true difference, draw rate)}."""
    rng = random.Random(seed)
    names = list(anchors)
    forfeits = forfeits or {}
    out, pair = [], round_base
    for r in range(1, rounds + 1):
        for k, a in enumerate(names):
            pair += 1
            line = planted_line(line_base + (len(names) * (r - 1) + k) % rounds)
            diff, draw = anchors[a]
            for cand_white in (True, False):
                w, b = (cand, a) if cand_white else (a, cand)
                d = (diff if cand_white else -diff) + white_adv
                pw = expected(d)
                dr = min(draw, 1.8 * min(pw, 1 - pw))   # the expected score is then exactly the model's
                x = rng.random()
                if x < dr:
                    res = '1/2-1/2'
                elif x < dr + pw - dr / 2:
                    res = '1-0'
                else:
                    res = '0-1'
                term = 'adjudication' if rng.random() < 0.8 else 'normal'
                if res == '1/2-1/2':
                    reason = 'Draw by adjudication' if term == 'adjudication' else 'Draw by 3-fold repetition'
                else:
                    winner = 'White' if res == '1-0' else 'Black'
                    reason = '%s wins by adjudication' % winner if term == 'adjudication' else '%s mates' % winner
                if a in forfeits and rng.random() < forfeits[a]:
                    res = '0-1' if w == a else '1-0'
                    term, reason = 'time forfeit', '%s loses on time (12ms overrun)' % ('White' if w == a else 'Black')
                book = line.split()
                plies = book + ['Kb1', 'Kb2', 'Kb3', 'Kb4']
                text = []
                for i, san in enumerate(plies):
                    if i % 2 == 0:
                        text.append('%d.' % (i // 2 + 1))
                    if i < len(book):
                        text.append('%s {book}' % san)
                    else:
                        score = '/0 0.000s' if (pair == 1 and i == len(book)) else '+0.10/10 0.150s'
                        c = score + (', ' + reason if i == len(plies) - 1 else '')
                        text.append('%s {%s}' % (san, c))
                text.append(res)
                out.append('[Event "?"]\n[Site "?"]\n[Round "%d"]\n[White "%s"]\n[Black "%s"]\n[Result "%s"]\n'
                           '[PlyCount "%d"]\n[Termination "%s"]\n[TimeControl "%s"]\n\n%s\n\n' % (
                               pair, w, b, res, len(plies), term, tc, ' '.join(text)))
    return ''.join(out)


def _write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as fh:
        fh.write(text)


def planted_record(path, title, solves, ordo95, lists, q_tau):
    rows = ['$ planted', title, 'anchor         list name        list   +/-  games    score  solve   ordo95    off R']
    m = statistics.fmean(solves.values())
    for a in solves:
        rows.append('%-14s %-14s %6.0f %5.0f %6d %7.1f%% %6.1f %8.1f %+8.1f' % (
            a, lists[a][0], lists[a][1], lists[a][2], 60, 50.0, solves[a], ordo95[a], solves[a] - m))
    rows += ['', "Cochran's Q             %.2f on %d df   I-squared 50 %%   tau %.2f (DerSimonian-Laird)" % (
        q_tau[0], len(solves) - 1, q_tau[1]), '=== next ===']
    _write(path, '\n'.join(rows) + '\n')


def planted_report(path, solves, ordo95, lists):
    rows = ['anchored on %s at %d (CCRL %s):     1 %s    :  %.1f   %.1f  30.0    60    50' % (
        a, lists[a][1], lists[a][0], CLAIM_NAME, solves[a], ordo95[a]) for a in solves]
    _write(path, '\n'.join(rows) + '\n')


def planted_tree(tmp):
    """A git repository holding the step file with its method, the rating tables and planted recorded readings."""
    root = os.path.join(tmp, 'root')
    for rel in ('references.tsv', 'adocs/data/S152_anchor_ratings_2026-11-28.tsv',
                'adocs/data/S375_ccrl_window_2026-11-28.tsv') + SCRIPT_PATHS:
        with open(os.path.join(ROOT, rel), 'rb') as fh:
            data = fh.read()
        os.makedirs(os.path.dirname(os.path.join(root, rel)), exist_ok=True)
        with open(os.path.join(root, rel), 'wb') as fh:
            fh.write(data)
    step = ('id: S380\naccepts:    the planted accepts\nexcludes:   the planted excludes\ntouches:    x\n\n## Why\n\nplanted\n\n' + METHOD_START + '\n\nthe planted method\n\n' + METHOD_END +
            ' Nothing above this line is edited after the method commit. -->\n')
    _write(os.path.join(root, 'adocs', 'plan_todo', 'S380_planted.md'), step)
    env = dict(os.environ, GIT_AUTHOR_NAME='t', GIT_AUTHOR_EMAIL='t@t', GIT_COMMITTER_NAME='t',
               GIT_COMMITTER_EMAIL='t@t')
    for cmd in (['init', '-q'], ['add', '-A'], ['commit', '-q', '-m', 'method']):
        subprocess.run(['git', '-C', root] + cmd, check=True, env=env, capture_output=True)
    sha = subprocess.run(['git', '-C', root, 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
    return root, sha, env


def load_games_text(text, tmp):
    path = os.path.join(tmp, 'scratch.pgn')
    _write(path, text)
    return load_games(path)[0]


def null_sims(check):
    """Seeded simulations of three decision rules under their nulls (review 1, F1 and F4), a few CPU-tenths."""
    rng = random.Random(SEED)
    lists9 = [2388.0, 2567.0, 2662.0, 2743.0, 2829.0, 2978.0, 2987.0, 3053.0, 3153.0]
    se = [e / 1.96 for e in (58.2, 34.1, 37.0, 29.3, 27.7, 21.5, 21.7, 22.0, 24.2)]
    n, a_shown, b_shown, b_boot = 800, 0, 0, 0
    varl = statistics.variance(lists9)
    sxx = varl * 8
    for _ in range(n):
        d = [rng.gauss(0, 39.3) for _ in lists9]
        ys = [3040 + dk + rng.gauss(0, s_) for dk, s_ in zip(d, se)]
        _, b, sb = ols(lists9, ys)
        h = t_ppf(0.975, 7) * sb
        null = dl(ys, [x * x for x in se])[1] / varl
        a_shown += c3a_word(b - h, b + h, null) == 'shown'
        here = [l - dk + rng.gauss(0, 15) for l, dk in zip(lists9, d)]
        _, b, sb = ols(lists9, here)
        h = t_ppf(0.975, 7) * sb
        b_shown += interval_word(b - h, b + h, 1.0) == 'shown'
        hb = 1.96 * 15 / math.sqrt(sxx)
        b_boot += interval_word(b - hb, b + hb, 1.0) == 'shown'
    check('C3a under list error alone (tau 39): false "shown" %.3f, near 5 %%' % (a_shown / n), a_shown / n <= 0.065)
    check('C3b under list error alone (tau 39): false "shown" %.3f with the t interval, near 5 %%' % (b_shown / n),
          b_shown / n <= 0.065)
    check('C3b with game noise alone would read "shown" %.3f: the rule must not' % (b_boot / n), b_boot / n > 0.3)
    # F4: Delta tau squared under its null at C5b's sizes (after = half the games), the interval re-centred.
    vb = [x * x for x in se]
    rem = add = 0
    n = 300
    for _ in range(n):
        th = [rng.gauss(0, math.sqrt(1546.0)) for _ in vb]
        ea = [rng.gauss(0, math.sqrt(2 * v)) for v in vb]
        ec = [rng.gauss(0, math.sqrt(2 * v)) for v in vb]
        ya = [t + a for t, a in zip(th, ea)]
        yb = [t + (a + c) / 2 for t, a, c in zip(th, ea, ec)]
        point = dl(yb, vb, truncate=False)[1] - dl(ya, [2 * v for v in vb], truncate=False)[1]
        reps = []
        for _ in range(150):
            a2 = [rng.gauss(0, math.sqrt(2 * v)) for v in vb]
            c2 = [rng.gauss(0, math.sqrt(2 * v)) for v in vb]
            reps.append(dl([y + (a + c) / 2 for y, a, c in zip(yb, a2, c2)], vb, truncate=False)[1] -
                        dl([y + a for y, a in zip(ya, a2)], [2 * v for v in vb], truncate=False)[1])
        word = adjustment_word(*centred_interval(point, reps))
        rem += word == 'shown to remove'
        add += word == 'shown to add'
    # N7: the re-centred interval errs toward "not shown"; each side at most 2.5 % plus a tolerance of 1.0 point for
    # the simulation's own error, and the un-centred form must exceed it on one side (asserted below by its mutant).
    check('Delta tau^2 under its null at C5b\'s sizes: remove %.3f, add %.3f, each at most 0.025 + 0.010, the two '
          'within 0.015 of each other (the un-centred form reads 0.003 and 0.030 here)' % (rem / n, add / n),
          rem / n <= 0.035 and add / n <= 0.035 and abs(rem - add) / n <= 0.015)


def oracle_self_test(check):
    """N2: cmd_oracle end to end under python-chess -- S379's stub engine and stub converter, legal planted games,
    one game the two replays disagree on -- and o-read reading what it wrote."""
    import chess
    import io
    oracle = _load('S379_oracle', os.path.join(HERE, 'S379_oracle.py'))
    rng = random.Random(SEED)
    with tempfile.TemporaryDirectory() as tmp:
        root, sha, _ = planted_tree(tmp)

        def legal(board, n):
            sans = []
            for _ in range(n):
                moves = sorted(board.legal_moves, key=lambda m_: m_.uci())   # the tool's list, sorted; not a choice
                m_ = moves[rng.randrange(len(moves))]
                sans.append(board.san(m_))
                board.push(m_)
            return sans
        lines = [legal(chess.Board(), 4) for _ in range(4)]
        text, pair, all_sans = [], 0, [l for l in lines]
        for rnd in range(1, 9):
            for k, a in enumerate(NINE):
                pair += 1
                book = lines[(9 * (rnd - 1) + k) % 4]
                for cand_white in (True, False):
                    b = chess.Board()
                    for san in book:
                        b.push_san(san)
                    tail = legal(b, 4)
                    sans = book + tail
                    all_sans.append(sans)
                    w, bl = (CLAIM_NAME, a) if cand_white else (a, CLAIM_NAME)
                    res = ('1-0', '0-1', '1/2-1/2', '1-0')[(pair + 2 * cand_white + rng.randrange(2)) % 4]
                    reason = {'1-0': 'White wins by adjudication', '0-1': 'Black wins by adjudication',
                              '1/2-1/2': 'Draw by adjudication'}[res]
                    mv = []
                    for i_, san in enumerate(sans):
                        if i_ % 2 == 0:
                            mv.append('%d.' % (i_ // 2 + 1))
                        mv.append('%s {%s}' % (san, 'book' if i_ < 4 else '+0.10/10 0.150s' +
                                                  (', ' + reason if i_ == len(sans) - 1 else '')))
                    text.append('[Event "?"]\n[Round "%d"]\n[White "%s"]\n[Black "%s"]\n[Result "%s"]\n'
                                '[PlyCount "%d"]\n[Termination "adjudication"]\n[TimeControl "10+0.2"]\n\n%s %s\n\n'
                                % (pair, w, bl, res, len(sans), ' '.join(mv), res))
        _write(os.path.join(tmp, 'claim', 'games.pgn'), ''.join(text))
        conv = oracle.fast_converter(os.path.join(tmp, 'conv'), all_sans)
        # One game's final position bumped in the converter's rows: the two replays must refuse it.
        key = hashlib.md5(' '.join(all_sans[4]).encode()).hexdigest()
        rows = open(os.path.join(tmp, 'conv.rows', key)).read().splitlines()
        f = rows[-1].split('\t')
        fen = f[3].split()
        fen[4] = str(int(fen[4]) + 1)
        f[3] = ' '.join(fen)
        _write(os.path.join(tmp, 'conv.rows', key), '\n'.join(rows[:-1] + ['\t'.join(f)]) + '\n')
        eng = oracle.stub_engine(os.path.join(tmp, 'eng'), {}, sys.executable)
        saved = dict(oracle.FIXED)
        oracle.FIXED.update(engine=eng, converter=conv, syzygy=None)
        out_dir = os.path.join(tmp, 'o')
        try:
            ns = argparse.Namespace(method=sha, root=root, run=['claim=' + os.path.join(tmp, 'claim')], record=None,
                                    supersede=None, out_dir=out_dir, workers=1, resume=False, calibrate=0, price=None,
                                    part=0, ordo=stub_ordo)
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    cmd_oracle(ns)
                ran = True
            except Exception as exc:
                check('cmd_oracle runs end to end (%s: %s)' % (type(exc).__name__, exc), False)
                ran = False
            if ran:
                ref = open(os.path.join(out_dir, 'raw_o.refused')).read().splitlines()
                check('cmd_oracle runs end to end and lists its one refusal by key',
                      len([l for l in ref if not l.startswith('#')]) == 1 and ref[-1].split('\t')[0].startswith('final:'))
                nso = argparse.Namespace(method=sha, root=root, ordo=stub_ordo, out=os.path.join(tmp, 'o.txt'),
                                         run=ns.run, record=None, raw=[os.path.join(out_dir, 'raw_o.tsv')], supersede=None,
                                         s379_raw=None)
                try:
                    with contextlib.redirect_stdout(io.StringIO()):
                        cmd_o_read(nso)
                    got = open(nso.out).read()
                    check('o-read reads what O wrote, the refusal counted', '1 refused by the two replays' in got and
                          'VERDICT | C4c | nine | 10+0.2 |' in got, got[-300:])
                    # Method (a): intent before the data, outcome after. o-read wrote no outcome until 2026-12-05
                    # (DEC-395 (3)): S380's ledger holds `o-read opened` of 2026-12-04 17:58:27 and nothing after.
                    rows = [r_ for r_ in ledger_rows(root) if r_['unit'] == 'o-read']
                    want = 'games.pgn=%s,raw_o.tsv=%s' % (file_sha256(os.path.join(tmp, 'claim', 'games.pgn'))[:16],
                                                          file_sha256(nso.raw[0])[:16])
                    check('o-read records its outcome in the ledger: the reading it wrote, each input\'s sha256',
                          [r_['event'] for r_ in rows] == ['opened', 'done'] and rows[-1]['note'] == 'written %s' % nso.out
                          and rows[-1]['inputs'] == want, str([(r_['event'], r_['note'], r_['inputs']) for r_ in rows]))
                except Exception as exc:
                    check('o-read reads what O wrote (%s: %s)' % (type(exc).__name__, exc), False)
        finally:
            oracle.FIXED.clear()
            oracle.FIXED.update(saved)


def self_test(keep=None):
    global B, PERM_DRAWS, PERM_ALL_MAX
    # The caller's repository stays out (S418): every variable git lists as naming a
    # repository is cleared before the self-test runs git. DEV_MANUAL.md, "Test".
    for name in subprocess.run(['git', 'rev-parse', '--local-env-vars'], check=True,
                               stdout=subprocess.PIPE, text=True).stdout.split():
        os.environ.pop(name, None)
    # And none of the caller's git configuration (S420): no global and no system file, for
    # git here and in every program the self-test starts. DEV_MANUAL.md, "Test".
    os.environ.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM='1')
    saved = (B, PERM_DRAWS, PERM_ALL_MAX, dict(ROUNDS))
    B = 40
    ROUNDS.update({'e1-nine': 20, 'e1-seven': 20, 'e2': 25, 'e3': 25})   # planted stages, small
    fails = []

    def check(name, ok, detail=''):
        # To the process's own stdout: a check inside a redirected mode's call must still be seen.
        print('%s  %s%s' % ('ok  ' if ok else 'FAIL', name, (': ' + detail) if detail and not ok else ''),
              file=sys.__stdout__, flush=True)
        if not ok:
            fails.append(name)

    def passes(name, fn, *a):
        try:
            return check(name, fn(*a) is not False)
        except Refused as exc:
            check(name, False, 'refused: %s' % exc)

    def refuses(name, fn, *a, **k):
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                fn(*a, **k)
        except Refused as exc:
            check(name, True)
            return str(exc)
        except Exception as exc:   # a mutant that crashes where a refusal was due reads as a failure, not a crash
            check(name, False, 'raised %s: %s' % (type(exc).__name__, exc))
            return ''
        check(name, False, 'did not refuse')
        return ''

    def run(fn, ns):
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                fn(ns)
        except Exception as exc:   # a mode that crashes or refuses where it should read is a failure, seen as one
            check('%s ran to its end' % fn.__name__, False, '%s: %s' % (type(exc).__name__, exc))
            return ''
        with open(ns.out, encoding='utf-8') as fh:
            return fh.read()

    import io
    # F2: the self-test reads no process list of this machine; each check that needs one plants it here.
    planted_ps = ['']
    saved_ps = globals()['process_list']
    globals()['process_list'] = lambda: planted_ps[0]
    try:
        check('chi2 95 % at 8 df is 15.507', abs(chi2_ppf(0.95, 8) - 15.507) < 0.001)
        check('t 97.5 % at 8 df is 2.3060 and at 14 df 2.1448',
              abs(t_ppf(0.975, 8) - 2.3060) < 0.0005 and abs(t_ppf(0.975, 14) - 2.1448) < 0.0005)
        ys = [2981.1, 2952.1, 3083.5, 3040.9, 3093.0, 3036.9, 3045.9, 3079.9, 3000.5]
        e95 = [58.2, 34.1, 37.0, 29.3, 27.7, 21.5, 21.7, 22.0, 24.2]
        q, t2 = dl(ys, [(e / 1.96) ** 2 for e in e95])
        check('S152 Q 71.80 and tau 39.32 from its table', abs(q - 71.80) < 0.005 and abs(math.sqrt(t2) - 39.32) < 0.005)
        check('DL untruncated goes below 0 where the truncated one stops at 0',
              dl([1.0, 1.1, 0.9], [100.0] * 3, truncate=False)[1] < 0 == dl([1.0, 1.1, 0.9], [100.0] * 3)[1])
        cells = {}
        for (w, b), d in ((('C', 'A'), 120), (('A', 'C'), -120), (('C', 'B'), -60), (('B', 'C'), 60)):
            cells[(w, b)] = [1000, 1000 * expected(d + 30)]
        r, wa = fit(cells)
        check('the fit recovers differences and the white advantage',
              abs(r['C'] - r['A'] - 120) < 1e-6 and abs(r['C'] - r['B'] + 60) < 1e-6 and abs(wa - 30) < 1e-6)
        refuses('the fit refuses a player who scored everything', fit, {('C', 'A'): [10, 10.0], ('A', 'C'): [10, 0.0]})
        check('Delta: above 0 remove, below 0 add, holding 0 not shown',
              (adjustment_word(0.5, 3.0), adjustment_word(-3.0, -0.5), adjustment_word(-1.0, 1.0)) ==
              ('shown to remove', 'shown to add', 'not shown'))
        check('the Delta interval is re-centred on the point',
              centred_interval(5.0, [-10.0, 0.0, 10.0] * 20) == interval([-5.0, 5.0, 15.0] * 20))
        check('a heterogeneity Q past its point: shown; under it: not shown',
              (over_word(16.0, 15.5), over_word(15.0, 15.5)) == ('shown', 'not shown'))
        check('an interval excluding the null: shown; holding it: not shown',
              (interval_word(0.2, 0.9, 1.0), interval_word(0.8, 1.2, 1.0), interval_word(-2.0, -1.0),
               interval_word(-1.0, 1.0)) == ('shown', 'not shown', 'shown', 'not shown'))
        check('C3a: shown above the list-error slope or below 0, not between',
              (c3a_word(0.03, 0.09, 0.025), c3a_word(0.01, 0.09, 0.025), c3a_word(-0.2, -0.01, 0.025)) ==
              ('shown', 'not shown', 'shown'))
        check('C5c: persists with the sign; regresses holding 0 or reversed',
              (replay_word(-90, -20, -82.8), replay_word(-30, 20, -82.8), replay_word(20, 90, -82.8)) ==
              ('persists', 'regresses', 'regresses'))
        check('F12: the solver and failed fits read not separated, a sound basis none',
              (basis(0, False), (basis(3, True) or '')[:13], basis(0, True)) == ('not separated (solver)', 'not separated', None))
        check('C1a: Fisher\'s interval on n - 3', fisher_interval(0.5, 9) is not None and
              abs(fisher_interval(0.5, 9)[0] + 0.2458) < 0.001 and abs(fisher_interval(0.5, 9)[1] - 0.8741) < 0.001)
        rng = random.Random(5)
        reps = [[rng.gauss(0, s_) for s_ in (10, 20, 15)] for _ in range(4000)]
        gq, _, _ = generalised_q([5.0, -10.0, 20.0], reps)
        dq, _ = dl([5.0, -10.0, 20.0], [100.0, 400.0, 225.0])
        check('generalised Q near the diagonal one without covariance', abs(gq - dq) / dq < 0.1)
        reps = []
        for _ in range(4000):
            z = rng.gauss(0, 1)
            reps.append([10 * z, 10 * (0.8 * z + 0.6 * rng.gauss(0, 1))])
        gq, _, _ = generalised_q([10.0, -10.0], reps)
        check('generalised Q with correlation 0.8: d S^-1 d = (100 + 160 + 100) / 36 = 10, near it',
              abs(gq - 10.0) < 1.0, '%.2f' % gq)
        p, total = permutation_p([1, 2, 3, 4, 5], [2, 4, 6, 8, 10], 'test')
        check('permutation p of a perfect line is 2 / 5!', abs(p - 2.0 / 120) < 1e-12 and total == 120)
        check('C5b: a line at the median is balanced, one above is not',
              balanced_lines({'a': 10.0, 'b': 20.0, 'c': 30.0}) == {'a', 'b'})
        check('F9: an option line by name, type and default, whatever follows',
              option_line_ok('option name Move Overhead type spin default 100 min 0 max 30000', 'Move Overhead', 'spin',
                             '100') and option_line_ok('option name SyzygyPath type string default <empty>',
                                                       'SyzygyPath', 'string', '<empty>') and
              not option_line_ok('option name Move Overhead type spin default 1000 min 0 max 30000', 'Move Overhead',
                                 'spin', '100') and not option_line_ok('option name MoveOverhead type spin default 25',
                                                                       'Move Overhead', 'spin', '25'))
        lines = {0.05: 39, 0.025: 2}
        check('F3: the expected count sums each line\'s null rate (41 lines: 2.00)',
              abs(sum(r_ * n_ for r_, n_ in lines.items()) - 2.0) < 1e-9 and null_rate('replay', 'persists') == 0.025
              and null_rate('test', 'not separated') is None and null_rate('test', 'shown') == 0.05)
        diffs = [{'d': v, 'reps': [v + rng.gauss(0, 10) for _ in range(200)], 'why': None, 'flag': ''}
                 for v in (40, -40, 45, -35, 50, -30, 42, -38, 48, 38)]
        o = Out(os.devnull, 'test', '0' * 40, [], echo=False)
        c1b(o, diffs, {})
        word = [l.split(' | ')[5] for l in o.lines if l.startswith('VERDICT | C1b')]
        check('C1b: scattered probes (Q far past its point) do not read the gap as shown', word == ['not shown'], str(word))
        o = Out(os.devnull, 'test', '0' * 40, [], echo=False)
        c1b(o, [dict(d_, why='not separated (solver)') for d_ in diffs], {'claim': {}})
        check('N9: a probe\'s failed basis still writes chesso\'s C1b line, not separated',
              any(l.startswith('VERDICT | C1b | nine | 10+0.2 | test | not separated') for l in o.lines))
        null_sims(check)
        PERM_DRAWS, PERM_ALL_MAX = 300, 5

        with (contextlib.nullcontext(keep) if keep else tempfile.TemporaryDirectory()) as tmp:
            root, sha, env = planted_tree(tmp)
            git = lambda *a: subprocess.run(['git', '-C', root] + list(a), check=True, env=env, capture_output=True)
            passes('the gate passes its own commit', lambda: method_commit(sha, root) == sha)
            passes('the scripts are HEAD\'s blobs in the planted tree', lambda: scripts_at_head(root) is None)
            step = os.path.join(root, 'adocs', 'plan_todo', 'S380_planted.md')
            moved = os.path.join(root, 'adocs', 'plan_current', 'S380_planted.md')
            os.makedirs(os.path.dirname(moved))
            os.rename(step, moved)
            with open(moved, 'a', encoding='utf-8') as fh:
                fh.write('\n## Record, after the method\n\nanything\n')
            passes('the gate passes a moved step file with records after the marker', lambda: method_commit(sha, root) == sha)
            text = open(moved, encoding='utf-8').read()
            _write(moved, text.replace('the planted method', 'the planted method, edited'))
            refuses('the gate refuses a method edited after its commit', method_commit, sha, root)
            _write(moved, text.replace('the planted accepts', 'other accepts'))
            refuses('the gate refuses an accepts block edited after its commit', method_commit, sha, root)
            _write(moved, text.replace('the planted excludes', 'other excludes'))
            refuses('the gate refuses an excludes block edited after its commit (R1)', method_commit, sha, root)
            _write(moved, text)
            git('checkout', '-q', '-b', 'side')
            _write(os.path.join(root, 'x.txt'), 'x')
            git('add', 'x.txt')
            git('commit', '-q', '-m', 'side')
            side = subprocess.run(['git', '-C', root, 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
            git('checkout', '-q', '-')
            refuses('the gate refuses a commit that is not an ancestor of HEAD', method_commit, side, root)
            refuses('the gate refuses a malformed sha', method_commit, 'xyz', root)
            _write(os.path.join(root, 'later.txt'), 'a code commit after the method')
            git('add', 'later.txt')
            git('commit', '-q', '-m', 'code')
            later = subprocess.run(['git', '-C', root, 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
            why = refuses('the gate refuses a later commit carrying the same method (N3)', method_commit, later, root)
            check('... naming the method commit', sha[:12] in why, why)
            passes('the gate still passes the method commit itself', lambda: method_commit(sha, root) == sha)
            # R1 in a tree of its own: once its method's history holds a change, every gate there refuses.
            r1root, r1sha, r1env = planted_tree(os.path.join(tmp, 't3'))
            g1 = lambda *a: subprocess.run(['git', '-C', r1root] + list(a), check=True, env=r1env, capture_output=True)
            ledger_append(r1root, 'r1:run', 'valid', r1sha, (), '/x/before')
            step_now = os.path.join(r1root, 'adocs', 'plan_todo', 'S380_planted.md')
            kept_step = open(step_now, encoding='utf-8').read()
            _write(step_now, kept_step.replace('the planted method', 'the planted method, revised'))
            g1('commit', '-q', '-am', 'revise the method')
            revised = subprocess.run(['git', '-C', r1root, 'rev-parse', 'HEAD'], capture_output=True,
                                     text=True).stdout.strip()
            why = refuses('the gate refuses a method revised and committed after its commit (R1)', method_commit,
                          revised, r1root)
            check('... naming the commit that changed it', revised[:12] in why, why)
            check('the ledger is one history: the earlier rows are still read', unit_state(r1root, r1sha, 'r1:run')[0] ==
                  ['/x/before'])
            _write(step_now, kept_step)
            g1('commit', '-q', '-am', 'put the method back')
            refuses('... and still refuses once the text is put back: the history holds the change', method_commit,
                    r1sha, r1root)
            lists = list_ratings(root)
            nine = {a: (d, 0.3) for a, d in zip(NINE, (150, 120, 60, 40, -20, -60, 30, -40, -100))}
            _write(os.path.join(tmp, 'claim', 'games.pgn'), planted_star(CLAIM_NAME, nine, 20, 1))
            games, cand, _, _ = load_games(os.path.join(tmp, 'claim', 'games.pgn'))
            s_ = Source('claim', games)
            check('a gauntlet of nine at 20 rounds: one group of 20 lines',
                  len(s_.groups) == 1 and len(s_.groups[0][1]) == 20 and not s_.partial)
            bent = [dict(g) for g in games]
            for g in bent:
                if g['anchor'] == NINE[0] and g['book_line'] == planted_line(0):
                    g['book_line'] = 'Qh8 Qh8 Kc3 Kd4'
            check('a partial overlap is resampled within each pairing and flagged',
                  Source('bent', bent).partial and len(Source('bent', bent).groups) == 9)
            per = {}
            for g in replicate([s_], random.Random(3)):
                per.setdefault(g['anchor'], []).append(g['book_line'])
            check('one draw gives every pairing of a group the same lines', len({tuple(sorted(v)) for v in per.values()}) == 1)
            if subprocess.run(['sh', '-c', 'command -v ordo'], capture_output=True).returncode == 0:
                o_, f_, worst, ok = solver_check(games, cand, {a: lists[a][1] for a in NINE}, run_ordo, 'planted')
                check('ordo and the fit agree within %.2f on planted games' % FORMULA_TOLERANCE, ok, '%.3f' % worst)
            # The zero mode on planted runs and records.
            nine_lists = {a: lists[a][1] for a in NINE}
            _write(os.path.join(tmp, 'second', 'games.pgn'), planted_star(CLAIM_NAME, nine, 20, 7, tc='30+0.6',
                                                                          line_base=500))
            for tag, title in (('claim', RECORDED['claim'][1]), ('second', RECORDED['second'][1] + 'x ===')):
                gs = load_games(os.path.join(tmp, tag, 'games.pgn'))[0]
                pt = ordo_star(gs, CLAIM_NAME, nine_lists, stub_ordo)
                e = {a: 20.0 + i for i, a in enumerate(NINE)}
                q, t2 = dl([pt[a] for a in NINE], [(e[a] / 1.96) ** 2 for a in NINE])
                planted_record(os.path.join(root, 'adocs', 'data', RECORDED[tag][0]), title, pt, e, lists, (q, math.sqrt(t2)))
                planted_report(os.path.join(tmp, tag, 'report.txt'), pt, e, lists)
            # S375's pooled sets, sixteen at each control, as its combine writes them: the claim's (the second's)
            # games and the seven's new pairings, each with its recorded reading's "=== pooled, " section.
            sixteen = NINE + SEVEN
            sixteen_lists = {a: lists[a][1] for a in sixteen}
            seven = {a: (d, 0.3) for a, d in zip(SEVEN, (20, -10, 50, -40, 10, 30, -20))}
            pooled_args, pooled_recs = [], []
            for tag, base, tc, seed, lb in (('pooled10', 'claim', '10+0.2', 11, 0), ('pooled30', 'second', '30+0.6', 13, 500)):
                _write(os.path.join(tmp, tag, 'games.pgn'), open(os.path.join(tmp, base, 'games.pgn'), encoding='utf-8').read() +
                       planted_star(CLAIM_NAME, seven, 20, seed, tc=tc, line_base=lb, round_base=1000))
                gs = load_games(os.path.join(tmp, tag, 'games.pgn'))[0]
                pt = ordo_star(gs, CLAIM_NAME, sixteen_lists, stub_ordo)
                e = {a: 20.0 + i for i, a in enumerate(sixteen)}
                q, t2 = dl([pt[a] for a in sixteen], [(e[a] / 1.96) ** 2 for a in sixteen])
                rec_p = os.path.join(tmp, tag + '_reading.txt')
                planted_record(rec_p, '=== pooled, 16 anchors, planted ===', pt, e, lists, (q, math.sqrt(t2)))
                planted_report(os.path.join(tmp, tag, 'report.txt'), pt, e, lists)
                pooled_args.append('%s=%s' % (tag, os.path.join(tmp, tag)))
                pooled_recs.append('%s=%s' % (tag, rec_p))
            planted_record(os.path.join(root, 'adocs', 'data', 'S267_gauntlet_reading.txt'),
                           '=== as solved, with the ratings the run read ===', {a: 3000.0 + 10 * i for i, a in
                                                                                  enumerate(S267_SIX)},
                           {a: 25.0 for a in S267_SIX}, lists, (10.0, 5.0))
            planted_report(os.path.join(root, 'adocs', 'data', 'S240_rating_report.txt'),
                           {a: 3010.0 + 5 * i for i, a in enumerate(NINE[:5])}, {a: 30.0 for a in NINE[:5]}, lists)
            md5 = {c[0]: c[5] for c in (l.rstrip('\n').split('\t') for l in open(os.path.join(root, 'references.tsv'))
                                        if not l.startswith('#')) if len(c) >= 6}
            page = ('<tr><td><a>Leorik 2.4 64-bit</a></td><td>2830</td><td>+11</td><td>-11</td></tr>'
                    '<tr><td><a>Weiss 1.1 64-bit</a></td><td>2986</td><td>+18</td><td>-18</td></tr>')
            tsv = ['directory\trecord\tpgn_sha256']
            for d, who, diffs_, seed in (('probe', 'FabChess v1.16 BMI2', (30, 10), 2), ('probe2', 'Puffin 5.0', (-10, 20), 4),
                                         ('probe3', 'Nawito-22.07', (60, 0), 6)):
                _write(os.path.join(tmp, d, 'games.pgn'), planted_star(who, {LEFT: (diffs_[0], 0.3), RIGHT: (diffs_[1], 0.3)}, 20, seed))
                _write(os.path.join(tmp, d, 'manifest.tsv'), '%s\tbin\tlist\tprobe\tprobe\t%s\n' % (who, md5[who]))
                _write(os.path.join(tmp, d, 'ccrl_list.html'), page)
                pg = load_games(os.path.join(tmp, d, 'games.pgn'))
                day = ordo_star(pg[0], who, {LEFT: 2830.0, RIGHT: 2986.0}, stub_ordo)
                _write(os.path.join(tmp, d + '.txt'), '  A5 ok   solved 1 (%.1f on Leorik 2.4, %.1f on Weiss 1.1)\n'
                       'S152-PROBE ADMIT %s\n' % (day[LEFT], day[RIGHT], who))
                tsv.append('%s\t%s\t%s' % (d, d + '.txt', pg[3]))
            _write(os.path.join(tmp, 'probes.tsv'), '\n'.join(tsv) + '\n')
            probe_args = ['%s=%s' % (os.path.join(tmp, d), os.path.join(tmp, d + '.txt')) for d in ('probe', 'probe2', 'probe3')]
            ns = argparse.Namespace(method=sha, root=root, ordo=stub_ordo, out=os.path.join(tmp, 'zero.txt'),
                                    run=['claim=' + os.path.join(tmp, 'claim'), 'second=' + os.path.join(tmp, 'second')] +
                                    pooled_args, record=pooled_recs, probe=probe_args,
                                    probes_tsv=os.path.join(tmp, 'probes.tsv'), supersede=None)
            zero = run(cmd_zero, ns)
            verdicts = [l for l in zero.splitlines() if l.startswith('VERDICT | ')]
            # The sixteen at both controls: C6, C3a, C3a (the seven) and C4b each (method (f): S375's 30+0.6 adds
            # C3a 2 and C6 1 and C4b 1 here, the rest in O's reading).
            for ctl in ('10+0.2', '30+0.6'):
                got = sorted(l.split(' | ')[1] for l in verdicts if l.split(' | ')[2:4] == ['sixteen', ctl])
                check('zero reads the pooled sixteen at %s: C3a, C3a (the seven), C4b, C6' % ctl,
                      got == ['C3a', 'C3a (the seven)', 'C4b', 'C6'], str(got))
            check('zero writes its file under the method', '# method %s' % sha in zero)
            check('zero reproduces every base figure before anything new',
                  zero.index('reproduced the A5 solves of Puffin') < zero.index('=== the line structure') <
                  zero.index('VERDICT | '))
            parts = sorted({l.split(' | ')[1] for l in verdicts})
            check('zero gives C1a, C1b, C2, C3a, C4b, C5c and C6 verdicts', all(any(p_.startswith(x) for p_ in parts)
                  for x in ('C1a', 'C1b', 'C2', 'C3a', 'C4b', 'C5c', 'C6')), str(parts))
            check('C1b at 30+0.6 is described, not a verdict', 'C1b (described, no verdict' in zero and
                  not any(l.split(' | ')[1] == 'C1b' and l.split(' | ')[3] == '30+0.6' for l in verdicts))
            check('C6 reads heterogeneity beyond sampling', 'heterogeneity beyond sampling' in zero)
            check('every verdict word is its kind\'s', all(l.split(' | ')[5] in VERDICT_WORDS[l.split(' | ')[4]]
                                                          for l in verdicts))
            check('zero ends with the E3 trigger line', re.search(r'^S380-E3-TRIGGER: (yes|no)$', zero, re.M) is not None)
            saved_sha = SCRIPTS['S380_causes.py']
            SCRIPTS['S380_causes.py'] = '1' * 64
            nsl = argparse.Namespace(root=root, supersede=None)
            refuses('zero run again under other scripts is refused without --supersede', ledger_open, nsl, sha, 'zero', [])
            nsl.supersede = 'planted reason'
            passes('with --supersede it is recorded', lambda: ledger_open(nsl, sha, 'zero', []))
            SCRIPTS['S380_causes.py'] = saved_sha
            check('the ledger keeps the reason', any('planted reason' in h for h in ledger_history(root, sha)))
            rec = os.path.join(root, 'adocs', 'data', RECORDED['claim'][0])
            text = open(rec, encoding='utf-8').read()
            first = [l for l in text.splitlines() if l.startswith(NINE[0] + ' ')][0]
            m = TAIL.search(first)
            bent = text.replace(first, first[:m.start('solve')] + '%6.1f' % (float(m['solve']) + 0.2) +
                                first[m.end('solve'):])
            # Q and tau re-derived for the bent solve, so that only the solves' own check can refuse it.
            got_rows, _ = recorded_table_text(bent, RECORDED['claim'][1], NINE)
            q_b, t_b = dl([got_rows[a][0] for a in NINE], [((20.0 + i) / 1.96) ** 2 for i, a in enumerate(NINE)])
            bent = re.sub(r"Cochran's Q\s+[\d.]+ on 8 df   I-squared 50 %   tau [\d.]+",
                          "Cochran's Q             %.2f on 8 df   I-squared 50 %%   tau %.2f" % (q_b, math.sqrt(t_b)), bent)
            _write(rec, bent)
            why = refuses('zero refuses a recorded solve it does not reproduce', cmd_zero, ns)
            check('... and by the solves\' check', 'does not reproduce the recorded solves' in why, why)
            _write(rec, text)
            man = open(os.path.join(tmp, 'probe', 'manifest.tsv')).read()
            _write(os.path.join(tmp, 'probe', 'manifest.tsv'), man.replace(md5['FabChess v1.16 BMI2'], '0' * 32))
            refuses('zero refuses a probe played by another binary', cmd_zero, ns)
            _write(os.path.join(tmp, 'probe', 'manifest.tsv'), man)
            ns.probe = probe_args[:1]
            refuses('zero refuses a probe set other than the fixed list', cmd_zero, ns)
            ns.probe = probe_args + probe_args[:1]
            refuses('zero refuses a probe given twice', cmd_zero, ns)
            ns.probe = probe_args
            tsvp = os.path.join(tmp, 'probes.tsv')
            good = open(tsvp).read()
            _write(tsvp, good.replace(good.splitlines()[1].split('\t')[2], 'PENDING'))
            why = refuses('zero refuses a probe list whose sha256 is still pending', cmd_zero, ns)
            check('... as pending, before any game is read', 'no PGN sha256 yet' in why, why)
            _write(tsvp, good)
            git_blob = os.path.join(root, 'adocs', 'data', 'S152_select.py')
            orig = open(git_blob, 'rb').read()
            with open(git_blob, 'ab') as fh:
                fh.write(b'\n# planted\n')
            git('commit', '-q', '-m', 'planted change', '--', 'adocs/data/S152_select.py')
            refuses('a data mode refuses a script that is not HEAD\'s blob', scripts_at_head, root)
            with open(git_blob, 'wb') as fh:
                fh.write(orig)
            git('commit', '-q', '-m', 'back', '--', 'adocs/data/S152_select.py')
            # F12's wiring: a run whose solver is off reads every interval of the set not separated.
            o_s = Out(os.devnull, 'test', sha, [], echo=False)
            d_s = datasets({'claim': os.path.join(tmp, 'claim')}, {}, root)[0]['claim']
            analyse_set(o_s, d_s, {'point': ordo_star(d_s.games, CLAIM_NAME, d_s.lists, stub_ordo), 'solver_ok': False,
                                   'ordo95': {a: 20.0 for a in NINE}}, stub_ordo)
            # C3a's interval is the regression's own, from ordo's points: the solver does not touch it.
            words = [l.split(' | ')[5] for l in o_s.lines if l.startswith('VERDICT') and l.split(' | ')[1] != 'C3a']
            check('a set whose solver is off reads every bootstrap interval not separated (solver)',
                  words and all(w == 'not separated' for w in words), str(words))
            # The count.
            ns_c = argparse.Namespace(method=sha, root=root, out=os.path.join(tmp, 'count.txt'), files=[ns.out])
            got = run(cmd_count, ns_c)
            rate = sum(null_rate(l.split(' | ')[4], l.split(' | ')[5]) or 0 for l in verdicts)
            check('count sums each line\'s own null rate (%.3f) and says no correction is applied' % rate,
                  ('expected to read "shown" by chance if every null held: at most %.2f' % rate) in got and
                  'no correction for multiplicity' in got and 'planted reason' in got)
            # S397, method (a): count writes its intent before it reads and its outcome after. The ledger is one of
            # its inputs: the sha256 it prints is the ledger through its intent row, and its outcome is the next row.
            rows_c = [r_ for r_ in ledger_rows(root) if r_['unit'] == 'count']
            led_c = re.search(r'^ledger \S+ sha256 ([0-9a-f]{64})', got, re.M)
            with open(ledger_path(root), encoding='utf-8') as fh:
                led_lines = fh.readlines()
            want_c = 'zero.txt=%s,ledger.tsv=%s' % (file_sha256(ns.out)[:16], led_c.group(1)[:16] if led_c else '?')
            check('count records its intent, then its outcome: the reading it wrote, each input\'s sha256 (S397)',
                  [r_['event'] for r_ in rows_c] == ['opened', 'done'] and rows_c[0]['inputs'] == 'zero.txt,ledger.tsv'
                  and rows_c[1]['note'] == 'written %s' % ns_c.out and rows_c[1]['inputs'] == want_c,
                  str([(r_['event'], r_['note'], r_['inputs']) for r_ in rows_c]))
            check('... the ledger\'s sha256 it prints is the ledger through its intent row, its outcome the row after',
                  led_c is not None and led_lines[-1].split('\t')[1:3] == ['count', 'done'] and
                  hashlib.sha256(''.join(led_lines[:-1]).encode('utf-8')).hexdigest() == led_c.group(1))
            alien = os.path.join(tmp, 'alien.txt')
            _write(alien, zero.replace('# method %s' % sha, '# method %s' % ('0' * 40)))
            refuses('count refuses a file of another method', check_header, alien, sha)
            n_c = len(ledger_rows(root))
            refuses('count refuses a file of another method among its files', cmd_count, argparse.Namespace(
                method=sha, root=root, out=os.path.join(tmp, 'count_alien.txt'), files=[ns.out, alien], supersede=None))
            check('... after its intent row, with no outcome: the intent comes before the files are read (S397)',
                  [(r_['unit'], r_['event']) for r_ in ledger_rows(root)[n_c:]] == [('count', 'opened')])

            def unopened(fn, ns_):
                """The rows a mode writes when its input cannot be opened: its intent alone, if it names it first."""
                n_ = len(ledger_rows(root))
                try:
                    with contextlib.redirect_stdout(io.StringIO()):
                        fn(ns_)
                except (OSError, Refused):
                    pass
                return [(r_['unit'], r_['event']) for r_ in ledger_rows(root)[n_:]]
            check('count names a file it cannot open in its intent row before it opens any (S397)',
                  unopened(cmd_count, argparse.Namespace(method=sha, root=root, out=os.path.join(tmp, 'count_x.txt'),
                                                         files=[ns.out, os.path.join(tmp, 'no_such.txt')],
                                                         supersede=None)) == [('count', 'opened')])
            # S397: counts writes its intent before it reads the unit's games.pgn and its outcome after, naming the
            # PGN's sha256 and the count it printed or the refusal; the unit is the stage's, as the stage passes it.
            upgn = os.path.join(tmp, 'counts_unit', 'games.pgn')
            _write(upgn, planted_star(CLAIM_NAME, {a: (0, 0.3) for a in NINE[:3]}, 4, 17))
            nsk = argparse.Namespace(method=sha, root=root, unit='e1-nine:Planted', pgn=upgn, rounds=4, pairings=3,
                                     supersede=None)
            said = io.StringIO()
            try:
                with contextlib.redirect_stdout(said):
                    cmd_counts(nsk)
            except Exception as exc:
                said.write('raised %s: %s' % (type(exc).__name__, exc))
            rows_k = [r_ for r_ in ledger_rows(root) if r_['unit'] == nsk.unit]
            sha_k = file_sha256(upgn)
            check('counts records its intent, then its outcome: the PGN\'s sha256 and the count it printed (S397)',
                  'S380-COUNTS 3 pairings at 8 games' in said.getvalue() and
                  [r_['event'] for r_ in rows_k] == ['opened', 'done'] and rows_k[0]['inputs'] == 'games.pgn' and
                  rows_k[1]['note'] == 'counted %s sha256 %s: S380-COUNTS 3 pairings at 8 games' % (upgn, sha_k) and
                  rows_k[1]['inputs'] == 'games.pgn=%s' % sha_k[:16],
                  said.getvalue()[-200:] + str([(r_['event'], r_['note'], r_['inputs']) for r_ in rows_k]))
            spgn = os.path.join(tmp, 'counts_short', 'games.pgn')
            whole = open(upgn, encoding='utf-8').read()
            _write(spgn, whole[:whole.rindex('[Event ')])            # one game short (R5)
            nss = argparse.Namespace(**dict(vars(nsk), unit='e1-nine:Short', pgn=spgn))
            why = refuses('counts refuses a pairing short of 2 x rounds games', cmd_counts, nss)
            rows_k = [r_ for r_ in ledger_rows(root) if r_['unit'] == nss.unit]
            check('... and records the refusal as its outcome, with the PGN\'s sha256 (S397)',
                  [r_['event'] for r_ in rows_k] == ['opened', 'done'] and
                  rows_k[1]['note'] == 'refused %s sha256 %s: %s' % (spgn, file_sha256(spgn), why) and
                  rows_k[1]['inputs'] == 'games.pgn=%s' % file_sha256(spgn)[:16],
                  str([(r_['event'], r_['note'], r_['inputs']) for r_ in rows_k]))
            check('counts names a PGN it cannot open in its intent row before it opens it (S397)',
                  unopened(cmd_counts, argparse.Namespace(**dict(vars(nsk), unit='e1-nine:Absent', pgn=os.path.join(
                      tmp, 'counts_absent', 'games.pgn')))) == [('e1-nine:Absent', 'opened')])
            n_k = len(ledger_rows(root))
            why = refuses('counts proves the method commit first (S397)', cmd_counts,
                          argparse.Namespace(**dict(vars(nsk), method=later)))
            check('... refusing a commit that is not the method commit, before any row',
                  'is not the method commit' in why and len(ledger_rows(root)) == n_k, why)
            # S397: a rerun under other scripts, in a tree of its own. Each mode runs first under a planted sha of this
            # file (SCRIPTS), counts on the PGN one game short as a voided launch would; run again under the real
            # one, each is refused without --supersede, and with it writes its `supersede` row before its intent.
            r4, s4, _ = planted_tree(os.path.join(tmp, 't4'))
            zero_at = {}
            first_said = io.StringIO()
            for tag in ('other', 'real'):
                SCRIPTS['S380_causes.py'] = '4' * 64 if tag == 'other' else saved_sha
                zero_at[tag] = os.path.join(tmp, 't4_zero_%s.txt' % tag)
                o4 = Out(zero_at[tag], 'zero', s4, [], echo=False)   # a reading under this tag's scripts
                o4.verdict('C6', 'nine', '10+0.2', 'test', 'not shown', 'planted')
                o4.write()
                if tag == 'other':
                    try:
                        with contextlib.redirect_stdout(first_said):
                            cmd_count(argparse.Namespace(method=s4, root=r4, out=os.path.join(tmp, 't4_count0.txt'),
                                                         files=[zero_at[tag]], supersede=None))
                            try:
                                cmd_counts(argparse.Namespace(**dict(vars(nss), method=s4, root=r4)))
                            except Refused:
                                pass                                      # one game short: refused, its outcome written
                    except Exception as exc:
                        first_said.write('raised %s: %s' % (type(exc).__name__, exc))
                    finally:
                        SCRIPTS['S380_causes.py'] = saved_sha
            got4 = [(r_['unit'], r_['event'], '4' * 64 in r_['scripts']) for r_ in ledger_rows(r4)]
            check('the first runs of count and counts, under a planted sha of this file, wrote their rows (S397)',
                  got4 == [('count', 'opened', True), ('count', 'done', True), (nss.unit, 'opened', True),
                           (nss.unit, 'done', True)], first_said.getvalue()[-200:] + str(got4))
            for name, fn, ns_ in (
                    ('count', cmd_count, argparse.Namespace(method=s4, root=r4, out=os.path.join(tmp, 't4_count1.txt'),
                                                            files=[zero_at['real']], supersede=None)),
                    ('counts', cmd_counts, argparse.Namespace(**dict(vars(nsk), method=s4, root=r4, unit=nss.unit)))):
                unit_ = 'count' if name == 'count' else nss.unit
                n4 = len(ledger_rows(r4))
                why = refuses('%s run again under other scripts is refused without --supersede (S397)' % name, fn, ns_)
                check('... naming the rule, before any row', '%s was first run under other scripts' % unit_ in why and
                      'run again only with --supersede' in why and len(ledger_rows(r4)) == n4, why)
                ns_.supersede = 'planted reason (%s)' % name
                said = io.StringIO()
                try:
                    with contextlib.redirect_stdout(said):
                        fn(ns_)
                except Exception as exc:
                    said.write('raised %s: %s' % (type(exc).__name__, exc))
                got4 = [(r_['unit'], r_['event'], r_['note']) for r_ in ledger_rows(r4)[n4:]]
                check('with --supersede %s runs, its supersede row, with the reason, before its intent and outcome '
                      '(S397)' % name, [(u_, e_) for u_, e_, _ in got4] == [(unit_, 'supersede'), (unit_, 'opened'),
                                                                           (unit_, 'done')]
                      and got4[0][2] == ns_.supersede, said.getvalue()[-200:] + str(got4))
            # S397: count and counts refuse a script that is not HEAD's blob, before any row or file is written.
            with open(git_blob, 'ab') as fh:
                fh.write(b'\n# planted\n')
            git('commit', '-q', '-m', 'planted change', '--', 'adocs/data/S152_select.py')
            off = argparse.Namespace(method=sha, root=root, out=os.path.join(tmp, 'count_off.txt'), files=[ns.out],
                                     supersede=None)
            why = refuses('count refuses a script that is not HEAD\'s blob (S397)', cmd_count, off)
            check('... by the blob check, before its intent row and its file',
                  'differs from HEAD\'s blob' in why and len(ledger_rows(root)) == n_k and not os.path.exists(off.out),
                  why)
            why = refuses('counts refuses a script that is not HEAD\'s blob (S397)', cmd_counts, nsk)
            check('... by the blob check, before its intent row', 'differs from HEAD\'s blob' in why and
                  len(ledger_rows(root)) == n_k, why)
            with open(git_blob, 'wb') as fh:
                fh.write(orig)
            git('commit', '-q', '-m', 'back', '--', 'adocs/data/S152_select.py')
            # The ledger's units (F2 (iii)): launch refused after a valid run and after two voids.
            def unit(u, event, note, console='', where=None, why=''):
                rt, sh = where or (root, sha)
                with contextlib.redirect_stdout(io.StringIO()):
                    cmd_unit(argparse.Namespace(method=sh, root=rt, unit=u, event=event, note=note, console=console,
                                                why=why, ruling=bool(why)))

            # A second planted tree holds the E2 that voids twice; the first keeps one that is played.
            root2, sha2, _ = planted_tree(os.path.join(tmp, 't2'))
            two = (root2, sha2)

            # N1: launch, played, then the census decides; one void allows one more launch, two drop the unit.
            unit('e2:run', 'launch', '/x/e2a/run', where=two)
            refuses('a unit with a launch and no outcome is not launched again', unit, 'e2:run', 'launch', '/x/e2b/run',
                    '', two)
            refuses('a valid with no played is refused', unit, 'e2:run', 'valid', '/x/e2a/run', '', two)
            refuses('a played with no launch is refused', unit, 'e2:run', 'played', '/x/other/run', '', two)
            unit('e2:run', 'played', '/x/e2a/run', where=two)
            unit('e2:run', 'void', '/x/e2a/run', where=two)                       # the census voided it
            passes('one void allows one more launch', lambda: unit('e2:run', 'query', '', where=two))
            con = os.path.join(tmp, 'killed.console')
            _write(con, 'S380 e2, run\n')                              # killed: no marker
            unit('e2:run', 'launch', '/x/e2b/run', con, two)             # the launch records its console
            why = refuses('query names a launched, unplayed unit\'s state', unit, 'e2:run', 'query', '', '', two)
            check('... "launched, not played"', 'launched, not played' in why, why)
            marked_con = os.path.join(tmp, 'marked.console')
            _write(marked_con, 'S380-STAGE-DONE e2 OK /x\n')
            passes('abandon reads the console its launch recorded, not a caller\'s (R3)',
                   lambda: unit('e2:run', 'abandon', '/x/e2b/run', marked_con, two) is None)
            refuses('an abandoned launch counts as a void: two drop the unit', unit, 'e2:run', 'query', '', '', two)
            unit('e3:run', 'launch', '/x/e3a/run', marked_con)
            refuses('abandon is refused on the recorded console holding a marker', unit, 'e3:run', 'abandon', '/x/e3a/run',
                    con)
            unit('e4:run', 'launch', '/x/e4a/run', con)
            unit('e4:run', 'played', '/x/e4a/run')
            refuses('abandon is refused on a unit that has played (R3)', unit, 'e4:run', 'abandon', '/x/e4a/run', con)
            why = refuses('query names a played, unread unit\'s state', unit, 'e4:run', 'query', '')
            check('... "played, unread"', 'played, unread' in why, why)
            # F2: a process the stage would see, in the planted list only, refuses abandon.
            unit('e5:run', 'launch', '/x/e5a/run', con)
            planted_ps[0] = '4242 /home/max/ws/engines/planted.bin\n'
            why_ = refuses('abandon is refused while the (planted) process list holds an engine (F2)', unit, 'e5:run',
                           'abandon', '/x/e5a/run')
            check('... by that list', 'planted.bin' in why_, why_)
            planted_ps[0] = ''
            # F1: the coordinator's void by ruling, recorded and printed as such.
            refuses('a void by ruling needs its reason', lambda: cmd_unit(argparse.Namespace(
                method=sha, root=root, unit='e5:run', event='void', note='/x/e5a/run', console='', why='', ruling=True)))
            unit('e5:run', 'void', '/x/e5a/run', why='planted ruling: the census reader crashed')
            check('a void by ruling is in the ledger\'s history as such (F1)',
                  any('void by ruling' in h and 'planted ruling' in h for h in ledger_history(root, sha)))
            got = run(cmd_count, argparse.Namespace(method=sha, root=root, out=os.path.join(tmp, 'count2.txt'),
                                                    files=[ns.out]))
            check('... and the reading\'s count prints it', 'void by ruling' in got and 'planted ruling' in got)
            # E2 void twice: every line it owes reads not separated (void twice), so the count is whole.
            ns2 = argparse.Namespace(method=sha2, root=root2, ordo=stub_ordo, out=os.path.join(tmp, 'e2.txt'),
                                     run=['claim=' + os.path.join(tmp, 'claim')], supersede=None)
            e2v = run(cmd_e2, ns2)
            ns2.method, ns2.root = sha, root
            check('E2 void twice writes its seven lines as not separated (void twice)',
                  e2v.count('not separated (void twice)') == 7)
            # E2 played: the changed arm much weaker reads shown, equal twins not shown, forfeits not playable.
            arms = {t[i]: (20, 0.3) for t in E2_TWINS for i in (0, 1)}
            arms['FabChess v1.16 BMI2 MO5'] = (400, 0.1)
            os.makedirs(os.path.join(tmp, 'e2out', 'run'))
            _write(os.path.join(tmp, 'e2out', 'run', 'games.pgn'),
                   planted_star(CLAIM_NAME, arms, 25, 13, forfeits={'Stash v30.0 MO20': 0.08}))
            _write(os.path.join(tmp, 'e2out', 'preflight.txt'), 'S380 e2, run\nmethod      %s\n' % sha)
            dvalid = os.path.join(tmp, 'e2out', 'run')
            for ev in ('launch', 'played', 'valid'):
                unit('e2:run', ev, dvalid)
            ns2.out = os.path.join(tmp, 'e2b.txt')
            e2o = run(cmd_e2, ns2)
            check('E2: the changed arm over the forfeit rate is not playable here, its pair not separated',
                  'Stash v30.0 MO20' in e2o and 'not playable here (described)' in e2o and
                  'VERDICT | C1d | Stash v30.0 | 10+0.2 | paired experiment | not separated | not separated (arm not playable)'
                  in e2o)
            check('E2: a much weaker changed arm reads shown',
                  'VERDICT | C1d | FabChess v1.16 BMI2 | 10+0.2 | paired experiment | shown |' in e2o)
            check('E2: three replay lines', e2o.count('VERDICT | E2 replay |') == 3)
            refuses('a unit with a valid run is not launched again', unit, 'e2:run', 'launch', '/x/again')
            # E3 is refused on a trigger line reading no.
            notrig = os.path.join(tmp, 'zero_no.txt')
            _write(notrig, re.sub(r'S380-E3-TRIGGER: \w+', 'S380-E3-TRIGGER: no', zero))
            why = refuses('E3 is refused on a trigger line reading no', cmd_e3, argparse.Namespace(
                method=sha, root=root, ordo=stub_ordo, out=os.path.join(tmp, 'e3.txt'),
                run=['claim=' + os.path.join(tmp, 'claim')], zero=notrig, supersede=None))
            check('... and by the trigger, not by anything after it', 'S380-E3-TRIGGER: yes' in why, why)
            # E1 for the nine through the ledger's hubs.
            os.makedirs(os.path.join(tmp, 'e1'))
            _write(os.path.join(tmp, 'e1', 'preflight.txt'), 'S380 e1-nine, run\nmethod      %s\n' % sha)
            # The anchors here follow the list tilted by 0.92 and scattered by 50 each (planted): C3b's t interval,
            # which holds the scatter, holds 1; the pool bootstrap's, game noise alone, does not (F1, red-tested).
            mean_l = statistics.fmean(lists[a][1] for a in NINE)
            here_p = {a: lists[a][1] - 0.08 * (lists[a][1] - mean_l) + (50 if k % 2 else -50) for k, a in enumerate(NINE)}
            ROUNDS['e1-nine'] = 100
            for i, hub in enumerate(E1_HUBS['e1-nine']):
                d = os.path.join(tmp, 'e1', 'hub_%d' % i)
                _write(os.path.join(d, 'games.pgn'), planted_star(hub[0], {o_: (here_p[hub[0]] - here_p[o_], 0.3)
                                                                           for o_ in hub[1:]}, 100, 30 + i, white_adv=0))
                for ev in ('launch', 'played', 'valid'):
                    unit(unit_name('e1-nine', hub[0]), ev, d)
            ns1 = argparse.Namespace(method=sha, root=root, ordo=stub_ordo, out=os.path.join(tmp, 'e1.txt'),
                                     run=['claim=' + os.path.join(tmp, 'claim'), 'second=' + os.path.join(tmp, 'second')],
                                     probe=probe_args, record=None, set='nine', probes_tsv=tsvp, supersede=None)
            pgn3 = os.path.join(tmp, 'probe3', 'games.pgn')
            kept = open(pgn3, encoding='utf-8').read()
            _write(pgn3, kept + '\n')
            why = refuses('e1 refuses a probe PGN whose sha256 is not the fixed list\'s (N5)', cmd_e1, ns1)
            check('... by its sha256', 'the fixed list' in why, why)
            _write(pgn3, kept)
            e1o = run(cmd_e1, ns1)
            for part in ('C1c', 'C2', "C2 (E1's fit)", 'C3b'):
                check('E1 reads %s' % part, re.search(r'^VERDICT \| %s \| nine \| 10\+0\.2 \| ' % re.escape(part),
                                                       e1o, re.M) is not None)
            m3 = re.search(r'VERDICT \| C3b \| nine \| 10\+0\.2 \| test \| (?P<w>[a-z ]+) \| .*?95 % \[(?P<lo>[-\d.]+), '
                           r'(?P<hi>[-\d.]+)\] \(t at 7, from the residuals\).*?bootstrap\'s \[(?P<blo>[-\d.]+), '
                           r'(?P<bhi>[-\d.]+)\]', e1o)
            check('C3b reads the residual t interval (holding 1 here) and not the bootstrap\'s (excluding 1 here)',
                  m3 is not None and m3['w'] == 'not shown' and float(m3['lo']) < 1 < float(m3['hi']) and
                  not float(m3['blo']) < 1 < float(m3['bhi']), m3.group(0)[-160:] if m3 else 'no C3b line')
            check('E1\'s fit: 17 pairs on 9 df', 'over 17 pairs on 9 df' in e1o)
            check('E1 for the nine describes C1c and C2 at 30+0.6 from S152\'s second run ((c), described only)',
                  'C1c and C2 at 30+0.6 (described, no verdict' in e1o and not re.search(
                      r'^VERDICT \| [^|]+ \| nine \| 30\+0\.6 \| ', e1o, re.M))
            # E1 for the sixteen: the seven's three hubs beside the nine's, on S375's pooled sets.
            os.makedirs(os.path.join(tmp, 'e1s'))
            _write(os.path.join(tmp, 'e1s', 'preflight.txt'), 'S380 e1-seven, run\nmethod      %s\n' % sha)
            mean_s = statistics.fmean(lists[a][1] for a in sixteen)
            here_s = dict(here_p, **{a: lists[a][1] - 0.08 * (lists[a][1] - mean_s) + (40 if k % 2 else -40)
                                     for k, a in enumerate(SEVEN)})
            for i, hub in enumerate(E1_HUBS['e1-seven']):
                d = os.path.join(tmp, 'e1s', 'hub_%d' % i)
                _write(os.path.join(d, 'games.pgn'), planted_star(hub[0], {o_: (here_s[hub[0]] - here_s[o_], 0.3)
                                                                           for o_ in hub[1:]}, ROUNDS['e1-seven'], 60 + i,
                                                                  white_adv=0))
                for ev in ('launch', 'played', 'valid'):
                    unit(unit_name('e1-seven', hub[0]), ev, d)
            ns16 = argparse.Namespace(method=sha, root=root, ordo=stub_ordo, out=os.path.join(tmp, 'e1_16.txt'),
                                      run=pooled_args, probe=probe_args, record=pooled_recs, set='sixteen',
                                      probes_tsv=tsvp, supersede=None)
            e16 = run(cmd_e1, ns16)
            for part in ('C1c', 'C2', "C2 (E1's fit)", 'C3b'):
                check('E1 for the sixteen reads %s' % part, re.search(
                    r'^VERDICT \| %s \| sixteen \| 10\+0\.2 \| ' % re.escape(part), e16, re.M) is not None)
            check('E1\'s fit for the sixteen: the 17 pairs and the seven\'s 21, 38 on 23 df', 'over 38 pairs on 23 df' in e16
                  and 'void twice' not in e16, str(re.findall(r'over \d+ pairs on \d+ df', e16)))
            check('E1 for the sixteen describes C1c and C2 at 30+0.6 from S375\'s pooled run ((c), described only)',
                  'C1c and C2 at 30+0.6 (described, no verdict' in e16 and not re.search(
                      r'^VERDICT \| [^|]+ \| sixteen \| 30\+0\.6 \| ', e16, re.M))
            # O's reading: whole files only (F6).
            sets_o, _ = datasets(parse_runs(ns.run), {}, root)   # the pooled sets hold the claim's and the second's games
            wanted = oracle_wanted(sets_o)
            nlines = len({g['book_line'] for d in sets_o.values() for g in d.games})
            nadj = len({final_key(g) for d in sets_o.values() for g in d.games if g['termination'] == 'adjudication'})
            check('O asks each distinct position once', len(wanted) == nlines + nadj)
            twice = oracle_wanted({'a': sets_o['claim'], 'b': sets_o['claim']})
            check('O values the same games in two sets once (F11)', len(twice) == len(oracle_wanted({'a': sets_o['claim']})))
            rng = random.Random(23)
            rows = [(w[0], rng.choice((-40, 10, 60, 120, -300, 250)), rng.choice('wb')) for w in wanted]
            raw = os.path.join(tmp, 'raw_o.tsv')
            body = ('# method %s\n# script S380_causes.py %s\n' % (sha, SCRIPTS['S380_causes.py']) +
                    ''.join('# pgn %s\n' % d.sha for d in sets_o.values()) + 'key\tv\tstm\tfen\n')
            _write(raw, body + ''.join('%s\t%s\t%s\tfen%d\n' % (r_ + (i,)) for i, r_ in enumerate(rows[1:])))
            _write(raw[:-4] + '.refused', '# planted\n%s\n' % rows[0][0])   # a book exit the replays refused
            nso = argparse.Namespace(method=sha, root=root, ordo=stub_ordo, out=os.path.join(tmp, 'o.txt'),
                                     run=ns.run, record=None, raw=[raw], supersede=None, s379_raw=None)
            refuses('o-read refuses a raw file without its done marker', cmd_o_read, nso)
            _write(raw[:-4] + '.done', '%s planted\n' % file_sha256(raw))
            oout = run(cmd_o_read, nso)
            for part in ('C4c', 'C5b', 'C5b (interaction)'):
                for set_ in ('nine', 'sixteen'):
                    check('O reads %s at both controls on the %s' % (part, set_), len(re.findall(
                        r'^VERDICT \| %s \| %s \| (10\+0\.2|30\+0\.6) \| ' % (re.escape(part), set_), oout, re.M)) == 2)
            _write(raw[:-4] + '.refused', '# planted\n')
            refuses('o-read refuses a position neither valued nor listed as refused', cmd_o_read, nso)
            g0 = {'termination': 'adjudication', 'result': '1-0', 'white': 'a', 'black': 'b', 'moves': []}
            k0 = final_key(g0)
            for v, stm, want in ((-150, 'b', False), (-100, 'b', True), (150, 'w', False), (90, 'w', True)):
                check('C4c: a resignation, v %+d from %s (the loser black), disputed %s' % (v, stm, want),
                      disputed(g0, {k0: (v, stm)}) == want)
            d0 = dict(g0, result='1/2-1/2')
            for v, want in ((199, False), (200, True), (-200, True)):
                check('C4c: a draw at |v| %d disputed %s' % (abs(v), want), disputed(d0, {final_key(d0): (v, 'w')}) == want)
            # O's 5 % stop on the two replays' refusals, S379's module stubbed.
            oracle = _load('S379_oracle', os.path.join(HERE, 'S379_oracle.py'))
            saved_be = oracle.book_exit

            def lying(conv, line):
                raise oracle.ReplayMismatch(1, 'x', 'y', 'planted')
            oracle.book_exit = lying
            try:
                refuses('O stops when its replays refuse over 5 %', oracle_items,
                        [w for w in wanted if w[1] == 'bookexit'][:20], 'conv', lambda *_: None)
            finally:
                oracle.book_exit = saved_be
            parts_, counts = o_parts([w for w in wanted if w[2] in ('claim', 'second')], 3.06, 6)
            check('O\'s parts by run under four hours', parts_ == [['claim', 'second']])
            parts_, _ = o_parts(wanted, 3.06, 6)
            check('... and with S375\'s pooled sets, which add only their new positions',
                  parts_ == [['claim', 'second', 'pooled10', 'pooled30']], str(parts_))
            refuses('O refuses a run alone over four hours', o_parts, wanted, 3.06 * 4000, 6)
        venv = os.path.expanduser('~/.venv/chess/bin/python')
        if os.path.exists(venv):
            p_ = subprocess.run([venv, '-I', os.path.abspath(__file__), '--self-test-oracle'], capture_output=True, text=True)
            for line in p_.stdout.splitlines():
                if line.startswith(('ok  ', 'FAIL')):
                    check(line[6:].split(': ')[0] + ' (under ' + venv + ')', line.startswith('ok'), line[6:])
            if p_.returncode not in (0, 1) or not p_.stdout:
                check('the oracle self-test ran under %s' % venv, False, p_.stderr[-300:])
        else:
            print('skip  no python-chess interpreter at %s: cmd_oracle end to end not run' % venv)
    finally:
        globals()['process_list'] = saved_ps
        B, PERM_DRAWS, PERM_ALL_MAX = saved[:3]
        ROUNDS.update(saved[3])
    print('%d failure(s)' % len(fails))
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
