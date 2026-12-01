#!/usr/bin/env python3
"""S267's gauntlet reading: one `rating.sh` rated run becomes the figures DEC-366 reads.

    python3 -I adocs/data/S267_gauntlet_reading.py <outdir> [--head SHA] [--ratings TSV] [--console LOG]
    python3 -I adocs/data/S267_gauntlet_reading.py --report REPORT --anchors TSV [--head SHA] [--ratings TSV]
    python3 -I adocs/data/S267_gauntlet_reading.py --self-test

**THESE FIGURES QUALIFY THE READING AND DO NOT MOVE DEC-258 (1)'S BAR.** The bar is the
anchor mean R, the plain arithmetic mean of the per-anchor solves, read against 3000;
DEC-366 (2) asks for the per-anchor line, the fitted line and its value at 3000, and the
mean over the anchors within 200 of the mark to be printed beside it, and says they qualify
the reading and do not move the bar. Nothing here is a verdict, and no chess judgement is
made: the tool counts games and does arithmetic on `ordo`'s solves and the list's ratings.

WHAT `rating.sh` COMPUTES, AND WHAT IT DOES NOT (read from the script at `d10092f`). It
plays one fastchess gauntlet, then for each anchor in turn runs `ordo -a <its list rating>
-A <its name> -s 1000 -F 95 -W -D` over the whole PGN and prints chesso's line from that
solve: `anchored on <name> at <rating> (CCRL <list name>): <rank> chesso : RATING ERROR
POINTS PLAYED (%)`. ERROR is ordo's 95 % margin from 1000 simulations with that anchor held
fixed, so it is one anchor's interval and carries neither the list's own error on the anchor
nor anything about the other anchors. **`rating.sh` prints no anchor mean and no interval on
one.** S240's 2765.7 was the mean of the five lines taken by hand, and `specs.md`'s "no
narrower than about +/-60" is a floor stated by the 2026-09-10 audit (Part B), not a
computation. So DEC-366's "R and its 95 % half-width h" needs h defined, and this prints the
candidates side by side rather than choosing:

  h_t     t(0.975, n-1) * s / sqrt(n), s the standard deviation of the n solves: the anchor
          mean's 95 % half-width with the anchor as the sampling unit. It carries the
          anchor-choice dispersion, the term the 2026-09-10 audit named as the largest, with
          each solve's game noise and its anchor's list error inside it. It treats the
          compression DEC-077 found -- systematic, rising with the anchor's rating -- as if it
          were scatter, so on a manifest spread over 764 Elo it is a description of how much
          the anchors disagree, not a model of where the truth is.
  h_stat  sqrt(sum ERROR_i^2 + sum LIST_i^2) / n: the games and the list's own errors alone,
          each anchor independent, every margin taken as a 95 % half-width as ordo and the
          list print them. No anchor-choice term, so it is the floor of what the mean is
          uncertain by and is narrower than the disagreement it averages.
  60      `specs.md`'s floor for one solve, carried as a constant.

and for each the outcome DEC-366 (3) writes: (a) R >= 3000, (b) 3000 - h <= R < 3000,
(c) R < 3000 - h. **DEC-369 (1), ruled before a game: h is h_t**; the other two are printed
beside it and decide nothing. The outcome lines print all three so nothing about the choice is
hidden afterwards; the one read is h_t's.

THE FITTED LINE. Ordinary least squares, unweighted, of the solved rating on the anchor's
list rating, its value at 3000 with that value's 95 % half-width (t at n - 2), and 1 - slope,
which is DEC-077's compression ratio in slope form: a solve is the anchor's rating plus the
measured difference, and the ratio is how much the measured difference falls per Elo the
anchor rises (S088 read 0.853 from its endpoints, F08 0.92 from S240's). The value at 3000 is
what an anchor rated at the mark would read chesso as. Unweighted because the bar is an
unweighted mean; a weighted fit is not printed.

THE ANCHORS WITHIN 200. Every anchor whose list rating used by the solve is within 200 of
3000, inclusive; which anchors those are is printed, because it follows the list.

THE RATINGS. By default the ones the run solved with, `anchors.tsv` and the report's lines.
`--ratings TSV` (list name, rating, error) re-reads every figure with other list ratings:
each solve is the anchor's rating plus a measured difference ordo fixed from the games, so
a solve with another rating is the old solve moved by the difference of the two ratings,
exactly. S267 passes `S267_anchor_ratings_2026-10-12.tsv`, the seven as S264 read them.

THE CANDIDATE'S NAME. Since S349 `rating.sh` names chesso by its binary's stamp,
`chesso-<sha>[-dirty][-tune]`, in the PGN, ordo's tables and the report; before it, the literal
`chesso`. Both are read, the old one only for runs recorded before S349 (S240's). Refused for
this reading: a `-dirty` or `-tune` name -- the gauntlet is rated on a clean, non-tune HEAD
(DEC-366 (1), DEC-118) -- any other name, and two names in one report. `--head SHA` (S267's
record passes the pinned commit) also refuses the legacy name and any sha that is not that
commit's, compared as prefixes.

THE CHECKS, so a reading is never half from one run. Refused: a report that holds
`RATING-RUN-INVALID` or no `anchored on` line; with an outdir, an `ordo_anchored_<i>.txt`
that names no anchor or no chesso, or whose relative ratings disagree with another's by more
than ordo's rounding (every solve is the same games anchored differently, so chesso minus any
engine is the same in each); with `games.pgn` beside them, a per-anchor count of games or of
chesso's points that is not ordo's; with `--console`, no `RATING-RUN-DONE rated OK` line.
The list's own date is read from `ccrl_list.html` ("Computed on ...") when it is there.

Stdlib only.
"""

import argparse
import math
import os
import re
import statistics
import sys
import tempfile

MARK = 3000.0
NEAR = 200.0
SPECS_FLOOR = 60.0

# Two-sided 95 % quantiles of Student's t, by degrees of freedom: the standard table.
T975 = {1: 12.7062, 2: 4.3027, 3: 3.1824, 4: 2.7764, 5: 2.5706, 6: 2.4469, 7: 2.3646,
        8: 2.3060, 9: 2.2622, 10: 2.2281, 11: 2.2010, 12: 2.1788}

ANCHORED = re.compile(
    r'^anchored on (?P<uci>.+?) at (?P<rating>\d+) \(CCRL (?P<ccrl>.+?)\):\s+\d+\s+'
    r'(?P<name>chesso\S*)\s+:\s+(?P<solve>-?[\d.]+)\s+(?P<err>[\d.]+)\s+'
    r'(?P<points>[\d.]+)\s+(?P<played>\d+)\s+\d+\s*$')
ORDO_ROW = re.compile(
    r'^\s*\d+\s+(?P<name>.+?)\s+:\s+(?P<rating>-?[\d.]+)\s+(?P<err>[\d.]+|-+)\s+'
    r'(?P<points>[\d.]+)\s+(?P<played>\d+)\s+\d+\s*$')
LIST_DATE = re.compile(r'Computed on ([A-Z][a-z]+ \d{1,2}, \d{4})')


class Refused(Exception):
    pass


CANDIDATE = re.compile(r'chesso-(?P<sha>[0-9a-f]{7,40})')


def check_name(name, head=None):
    """The candidate's name as S349 writes it, or S240's legacy `chesso`; never -dirty or -tune."""
    if name.endswith('-dirty') or name.endswith('-tune') or '-dirty-' in name:
        raise Refused('the candidate is %s: this reading is taken on a clean, non-tune HEAD' % name)
    if name == 'chesso':
        if head is not None:
            raise Refused('the candidate is the legacy name chesso, a run from before S349, '
                          'and --head %s asks for chesso-<sha>' % head)
        return
    m = CANDIDATE.fullmatch(name)
    if not m:
        raise Refused('the candidate is named %r, neither chesso-<sha> nor chesso' % name)
    if head is not None and not (m['sha'].startswith(head) or head.startswith(m['sha'])):
        raise Refused('the candidate is %s, and --head is %s' % (name, head))


def t975(df):
    if df not in T975:
        raise Refused('no t quantile tabled for %d degrees of freedom' % df)
    return T975[df]


def read_anchors_tsv(path):
    """anchors.tsv as tools/ccrl_rating.py writes it: name, rating, +err, -err, date."""
    out = {}
    with open(path, encoding='utf-8') as f:
        for line in f:
            cells = line.rstrip('\n').split('\t')
            if len(cells) < 2 or not cells[1].strip().isdigit():
                continue
            errs = []
            for c in cells[2:4]:
                c = c.strip().replace('−', '-').lstrip('+-')
                if c.isdigit():
                    errs.append(float(c))
            out[cells[0]] = {
                'rating': float(cells[1]),
                'err': sum(errs) / len(errs) if errs else None,
                'date': cells[4].strip() if len(cells) > 4 else '',
            }
    if not out:
        raise Refused('%s holds no anchor row' % path)
    return out


def read_ratings_tsv(path):
    """--ratings: list name, rating, error; '#' lines are comments."""
    out = {}
    with open(path, encoding='utf-8') as f:
        for line in f:
            if not line.strip() or line.startswith('#'):
                continue
            cells = line.rstrip('\n').split('\t')
            if cells[0] == 'ccrl_name':
                continue
            out[cells[0]] = {'rating': float(cells[1]),
                             'err': float(cells[2]) if len(cells) > 2 and cells[2] else None}
    if not out:
        raise Refused('%s holds no rating row' % path)
    return out


def read_report(path):
    with open(path, encoding='utf-8', errors='replace') as f:
        text = f.read()
    if 'RATING-RUN-INVALID' in text:
        raise Refused('%s says RATING-RUN-INVALID: a void run is not read' % path)
    rows = []
    for line in text.splitlines():
        m = ANCHORED.match(line)
        if m:
            rows.append({'uci': m['uci'], 'ccrl': m['ccrl'], 'x': float(m['rating']),
                         'y': float(m['solve']), 'e': float(m['err']), 'name': m['name'],
                         'chesso_points': float(m['points']), 'chesso_played': int(m['played'])})
    if not rows:
        raise Refused('%s has no "anchored on" line: rating.sh did not reach its solves' % path)
    census = {}
    for key, pat in (('unexpected', r'terminations outside normal/adjudication/time forfeit\s+(\d+)'),
                     ('broken', r'log lines matching disconnect, stall, illegal move or crash\s+(\d+)')):
        m = re.search(pat, text)
        census[key] = int(m.group(1)) if m else None
    return rows, census


def read_ordo(path):
    rows = []
    with open(path, encoding='utf-8') as f:
        for line in f:
            m = ORDO_ROW.match(line)
            if m:
                rows.append({'name': m['name'].strip(), 'rating': float(m['rating']),
                             'fixed': m['err'].startswith('-'), 'points': float(m['points']),
                             'played': int(m['played'])})
    anchors = [r for r in rows if r['fixed']]
    chesso = [r for r in rows if r['name'].startswith('chesso')]
    if len(anchors) != 1:
        raise Refused('%s names %d fixed engines, not one' % (path, len(anchors)))
    if len(chesso) != 1:
        raise Refused('%s names %d chesso rows, not one' % (path, len(chesso)))
    return rows, anchors[0], chesso[0]


def read_pgn_scores(path, chesso_name):
    """Per opponent: games and chesso's points, from the PGN's own headers."""
    out = {}
    game = {}
    with open(path, encoding='utf-8', errors='replace') as f:
        for line in f:
            m = re.match(r'^\[(White|Black|Result) "(.*)"\]', line)
            if not m:
                continue
            game[m.group(1)] = m.group(2)
            if m.group(1) == 'Result':
                w, b, r = game.get('White'), game.get('Black'), game.get('Result')
                game = {}
                if w == chesso_name:
                    opp, mine = b, {'1-0': 1.0, '0-1': 0.0, '1/2-1/2': 0.5}.get(r)
                elif b == chesso_name:
                    opp, mine = w, {'1-0': 0.0, '0-1': 1.0, '1/2-1/2': 0.5}.get(r)
                else:
                    raise Refused('%s holds a game without %s: %s vs %s' % (path, chesso_name, w, b))
                if mine is None:
                    raise Refused('%s holds a game with result %r' % (path, r))
                cell = out.setdefault(opp, [0, 0.0])
                cell[0] += 1
                cell[1] += mine
    return out


def list_date(outdir):
    path = os.path.join(outdir, 'ccrl_list.html')
    if not os.path.exists(path):
        return None
    with open(path, encoding='utf-8', errors='replace') as f:
        m = LIST_DATE.search(f.read())
    return m.group(1) if m else 'not found in ccrl_list.html'


def gather(outdir=None, report=None, anchors=None, console=None, head=None):
    """The per-anchor rows and the run's facts, every cross-check applied."""
    report = report or os.path.join(outdir, 'report.txt')
    anchors = anchors or os.path.join(outdir, 'anchors.tsv')
    rows, census = read_report(report)
    names = sorted({r['name'] for r in rows})
    if len(names) != 1:
        raise Refused('%s solves %s: more than one candidate' % (report, ', '.join(names)))
    check_name(names[0], head)
    listed = read_anchors_tsv(anchors)
    facts = {'report': report, 'census': census, 'list_date': None, 'fetched': set(),
             'pgn_checked': False, 'ordo_checked': False}
    for r in rows:
        if r['ccrl'] not in listed:
            raise Refused('%s is solved in the report and absent from %s' % (r['ccrl'], anchors))
        if listed[r['ccrl']]['rating'] != r['x']:
            raise Refused('%s solved at %g, %s lists %g' % (r['ccrl'], r['x'], anchors,
                                                           listed[r['ccrl']]['rating']))
        r['c'] = listed[r['ccrl']]['err']
        facts['fetched'].add(listed[r['ccrl']]['date'])
        r['score'] = None
        r['games'] = None
    if console is not None:
        with open(console, encoding='utf-8', errors='replace') as f:
            if not re.search(r'^RATING-RUN-DONE rated OK', f.read(), re.M):
                raise Refused('%s has no "RATING-RUN-DONE rated OK" line' % console)
    if outdir is None:
        return rows, facts
    facts['list_date'] = list_date(outdir)

    # The ordo tables: each anchor's own solve, and every relative rating in agreement.
    by_uci = {r['uci']: r for r in rows}
    tables = {}
    i = 0
    while os.path.exists(os.path.join(outdir, 'ordo_anchored_%d.txt' % i)):
        path = os.path.join(outdir, 'ordo_anchored_%d.txt' % i)
        table, fixed, chesso = read_ordo(path)
        if fixed['name'] not in by_uci:
            raise Refused('%s anchors %s, which the report does not solve' % (path, fixed['name']))
        r = by_uci[fixed['name']]
        if abs(fixed['rating'] - r['x']) > 0.05 or abs(chesso['rating'] - r['y']) > 0.05:
            raise Refused('%s disagrees with the report on %s' % (path, fixed['name']))
        r['games'] = fixed['played']
        r['score'] = (fixed['played'] - fixed['points']) / fixed['played']
        r['opp_points'] = fixed['points']
        tables[fixed['name']] = {t['name']: t['rating'] - chesso['rating'] for t in table}
        i += 1
    if tables:
        if set(tables) != set(by_uci):
            raise Refused('ordo tables for %s, report solves %s' % (sorted(tables), sorted(by_uci)))
        names = set.intersection(*(set(t) for t in tables.values()))
        for name in names:
            values = [t[name] for t in tables.values()]
            if max(values) - min(values) > 0.15:
                raise Refused('%s sits %s from chesso across the solves: not one set of games'
                              % (name, values))
        facts['ordo_checked'] = True

    pgn = os.path.join(outdir, 'games.pgn')
    if tables and os.path.exists(pgn):
        chesso_name = rows[0]['name']
        scores = read_pgn_scores(pgn, chesso_name)
        for r in rows:
            got = scores.get(r['uci'])
            if got is None or got[0] != r['games'] or abs(got[1] - (r['games'] - r['opp_points'])) > 1e-9:
                raise Refused('games.pgn reads %s against %s, ordo %s games and %s points'
                              % (got, r['uci'], r['games'], r['games'] - r['opp_points']))
        facts['pgn_checked'] = True
    return rows, facts


def reread(rows, ratings):
    """The same solves with other list ratings: y' = y - x + x'."""
    out = []
    for r in rows:
        if r['ccrl'] not in ratings:
            raise Refused('%s has no rating in --ratings' % r['ccrl'])
        new = dict(r)
        new['x'] = ratings[r['ccrl']]['rating']
        new['y'] = r['y'] - r['x'] + new['x']
        if ratings[r['ccrl']]['err'] is not None:
            new['c'] = ratings[r['ccrl']]['err']
        out.append(new)
    return out


def figures(rows):
    n = len(rows)
    xs = [r['x'] for r in rows]
    ys = [r['y'] for r in rows]
    f = {'n': n, 'R': statistics.fmean(ys), 'spread': max(ys) - min(ys)}
    f['sd'] = statistics.stdev(ys) if n > 1 else float('nan')
    f['h_t'] = t975(n - 1) * f['sd'] / math.sqrt(n) if n > 1 else float('nan')
    cs = [r['c'] for r in rows]
    f['h_stat'] = (math.sqrt(sum(r['e'] ** 2 for r in rows) + sum(c ** 2 for c in cs)) / n
                   if None not in cs else float('nan'))
    xbar, ybar = statistics.fmean(xs), statistics.fmean(ys)
    sxx = sum((x - xbar) ** 2 for x in xs)
    if n >= 3 and sxx > 0:
        b = sum((x - xbar) * (y - ybar) for x, y in zip(xs, ys)) / sxx
        a = ybar - b * xbar
        ssr = sum((y - a - b * x) ** 2 for x, y in zip(xs, ys))
        s_res = math.sqrt(ssr / (n - 2))
        f.update(slope=b, intercept=a, at_mark=a + b * MARK, s_res=s_res,
                 at_mark_h=t975(n - 2) * s_res * math.sqrt(1 / n + (MARK - xbar) ** 2 / sxx),
                 compression=1 - b, fitted={r['ccrl']: a + b * r['x'] for r in rows})
    near = [r for r in rows if abs(r['x'] - MARK) <= NEAR]
    f['near'] = [r['ccrl'] for r in near]
    f['near_mean'] = statistics.fmean(r['y'] for r in near) if near else None
    return f


def outcome(R, h):
    if R >= MARK:
        return '(a) R >= 3000'
    if R >= MARK - h:
        return '(b) 3000 - h <= R < 3000'
    return '(c) R < 3000 - h'


def render(rows, f, title):
    out = ['=== %s ===' % title]
    out.append('%-14s %-14s %6s %5s %6s %8s %6s %8s %8s' % (
        'anchor', 'list name', 'list', '+/-', 'games', 'score', 'solve', 'ordo95', 'off R'))
    for r in rows:
        score = '%7.1f%%' % (100 * r['score']) if r.get('score') is not None else '%8s' % '-'
        games = '%6d' % r['games'] if r.get('games') is not None else '%6s' % '-'
        c = '%5.0f' % r['c'] if r.get('c') is not None else '%5s' % '?'
        out.append('%-14s %-14s %6.0f %s %s %s %6.1f %8.1f %+8.1f' % (
            r['uci'], r['ccrl'], r['x'], c, games, score, r['y'], r['e'], r['y'] - f['R']))
    out.append('')
    out.append('anchor mean R           %.2f over %d anchors' % (f['R'], f['n']))
    out.append('spread (max - min)      %.1f' % f['spread'])
    out.append('sd of the solves        %.2f' % f['sd'])
    out.append('h_t                     %.2f   t(0.975, %d) = %.4f x sd / sqrt(%d)   h, DEC-369 (1)'
               % (f['h_t'], f['n'] - 1, T975.get(f['n'] - 1, float('nan')), f['n']))
    out.append('h_stat                  %.2f   sqrt(sum ordo95^2 + sum list^2) / %d   beside, decides nothing'
               % (f['h_stat'], f['n']))
    out.append('specs.md floor          %.0f   beside, decides nothing' % SPECS_FLOOR)
    for label, h in (('h_t', f['h_t']), ('h_stat', f['h_stat']), ('60', SPECS_FLOOR)):
        out.append('outcome with h = %-7s %s   [band %.1f to 3000]' % (label, outcome(f['R'], h),
                                                                   MARK - h))
    if 'slope' in f:
        out.append('fitted line             solve = %.2f + %.4f x list   (OLS, unweighted)'
                   % (f['intercept'], f['slope']))
        out.append('fitted value at 3000    %.1f +/- %.1f (95 %%, t at %d)'
                   % (f['at_mark'], f['at_mark_h'], f['n'] - 2))
        out.append('1 - slope               %.3f   (DEC-077 compression, slope form)' % f['compression'])
        out.append('residual sd about line  %.2f' % f['s_res'])
    if f['near']:
        out.append('within %d of 3000      %.2f over %s' % (NEAR, f['near_mean'], ', '.join(f['near'])))
    else:
        out.append('within %d of 3000      no anchor' % NEAR)
    out.append('THESE QUALIFY THE READING AND DO NOT MOVE DEC-258 (1)\'S BAR: R AGAINST 3000.')
    return out


def run(args):
    rows, facts = gather(args.outdir, args.report, args.anchors, args.console, args.head)
    out = ['S267 gauntlet reading', 'report        %s' % facts['report']]
    out.append('list fetched  %s' % ', '.join(sorted(facts['fetched'])))
    if facts['list_date'] is not None:
        out.append('list computed %s' % facts['list_date'])
    out.append('candidate     %s' % rows[0]['name'])
    census = facts['census']
    out.append('census        unexpected terminations %s, broken-instrument log lines %s'
               % (census['unexpected'], census['broken']))
    out.append('checks        ordo tables %s, PGN %s' % (
        'agree' if facts['ordo_checked'] else 'not read',
        'agrees' if facts['pgn_checked'] else 'not read'))
    out.append('')
    out += render(rows, figures(rows), 'as solved, with the ratings the run read')
    if args.ratings:
        moved = reread(rows, read_ratings_tsv(args.ratings))
        f2 = figures(moved)
        out.append('')
        out += render(moved, f2, 'the same games, ratings from %s' % os.path.basename(args.ratings))
        out.append('R moves by %+.2f' % (f2['R'] - figures(rows)['R']))
    print('\n'.join(out))
    return 0


# ------------------------------------------------------------------------------- self-test

HERE = os.path.dirname(os.path.abspath(__file__))


def self_test():
    failures = []

    def expect(what, got, want, tol=None):
        ok = (abs(got - want) <= tol) if tol is not None else (got == want)
        print('%s  %s: got %r, want %r' % ('ok  ' if ok else 'FAIL', what, got, want))
        if not ok:
            failures.append(what)

    # 1. S240's committed run, five anchors: the record's figures, re-derived. The goldens
    #    are adocs/data/rating_2026-09-27_S240_ccrl_blitz.md's (mean 2765.7, spread 94.1,
    #    per anchor 2762.0 / 2702.6 / 2794.2 / 2773.1 / 2796.7); the rest are this tool's
    #    arithmetic over the same files, re-derived by
    #      python3 -I adocs/data/S267_gauntlet_reading.py \
    #        --report adocs/data/S240_rating_report.txt --anchors adocs/data/S240_rating_anchors.tsv
    rows, _ = gather(report=os.path.join(HERE, 'S240_rating_report.txt'),
                     anchors=os.path.join(HERE, 'S240_rating_anchors.tsv'))
    f = figures(rows)
    expect('S240 anchors', [r['uci'] for r in rows],
           ['Blunder 7.1.0', 'Leorik 2.1', 'Blunder 8.5.5', 'Stash v21.0', 'Leorik 2.4'])
    expect('S240 solves', [r['y'] for r in rows], [2762.0, 2702.6, 2794.2, 2773.1, 2796.7])
    expect('S240 mean (record 2765.7)', round(f['R'], 1), 2765.7)
    expect('S240 spread (record 94.1)', round(f['spread'], 1), 94.1)
    expect('S240 sd', f['sd'], 38.1553, 0.001)
    expect('S240 h_t', f['h_t'], 47.3753, 0.001)
    expect('S240 h_stat', f['h_stat'], 13.7116, 0.001)
    expect('S240 slope', f['slope'], 0.113635, 1e-5)
    expect('S240 fitted at 3000', f['at_mark'], 2807.515, 0.01)
    expect('S240 near-mark anchors', f['near'], ['Leorik 2.4'])
    expect('S240 near-mark mean', f['near_mean'], 2796.7, 1e-9)
    expect('S240 outcome with h_t', outcome(f['R'], f['h_t']), '(c) R < 3000 - h')

    # 1b. The same run under S349's name for its candidate, the build S240 rated being
    #     `1680439`: the same figures; --head holds the name to the pinned commit; a -dirty
    #     or -tune name, two names, a wrong sha and the legacy name under --head are refused.
    with tempfile.TemporaryDirectory() as d:
        with open(os.path.join(HERE, 'S240_rating_report.txt'), encoding='utf-8') as fh:
            text = fh.read()

        def renamed(name, only_first=False):
            path = os.path.join(d, 'report_%s%s.txt' % (name, '_first' if only_first else ''))
            out = re.sub(r'(?m)^(anchored on .*?:\s+\d+ )chesso(\s)', r'\g<1>%s\2' % name, text,
                         count=1 if only_first else 0)
            with open(path, 'w', encoding='utf-8') as fh:
                fh.write(out)
            return path
        anchors_tsv = os.path.join(HERE, 'S240_rating_anchors.tsv')
        rows_r, _ = gather(report=renamed('chesso-1680439'), anchors=anchors_tsv, head='1680439')
        expect('renamed: candidate', rows_r[0]['name'], 'chesso-1680439')
        expect('renamed: same R', figures(rows_r)['R'], f['R'], 1e-9)
        expect('renamed: same h_t', figures(rows_r)['h_t'], f['h_t'], 1e-9)
        expect('refuses another head', _refuses(gather, None, renamed('chesso-1680439'),
                                                anchors_tsv, None, 'd10092f'), True)
        expect('refuses the legacy name under --head',
               _refuses(gather, None, os.path.join(HERE, 'S240_rating_report.txt'),
                        anchors_tsv, None, '1680439'), True)
        for bad in ('chesso-1680439-dirty', 'chesso-1680439-tune', 'chesso-1680439-dirty-tune'):
            expect('refuses %s' % bad, _refuses(gather, None, renamed(bad), anchors_tsv), True)
        mixed = renamed('chesso-1680439', only_first=True)
        expect('refuses two names in one report', _refuses(gather, None, mixed, anchors_tsv), True)

    # 2. The re-read with other ratings is exact: +10 on every anchor moves every solve
    #    and R by 10 and leaves the slope.
    moved = reread(rows, {r['ccrl']: {'rating': r['x'] + 10, 'err': None} for r in rows})
    f2 = figures(moved)
    expect('re-read moves R by 10', f2['R'] - f['R'], 10.0, 1e-9)
    expect('re-read keeps the slope', f2['slope'], f['slope'], 1e-9)

    # 3. A fabricated outdir: two ordo tables of one set of games, a PGN, a list page.
    with tempfile.TemporaryDirectory() as d:
        def write(name, text):
            with open(os.path.join(d, name), 'w', encoding='utf-8') as fh:
                fh.write(text)
        head = '   # PLAYER           :  RATING  ERROR  POINTS  PLAYED   (%)\n'
        write('ordo_anchored_0.txt', head +
              '   1 chesso-1a2b3c4   :  2900.0   30.0     3.0       4    75\n'
              '   2 Alpha 1          :  2800.0   ----     1.0       2    50\n'
              '   3 Beta 2           :  2750.0   40.0     0.0       2     0\n')
        write('ordo_anchored_1.txt', head +
              '   1 chesso-1a2b3c4   :  3050.0   31.0     3.0       4    75\n'
              '   2 Alpha 1          :  2950.0   41.0     1.0       2    50\n'
              '   3 Beta 2           :  2900.0   ----     0.0       2     0\n')
        line = 'anchored on %s at %d (CCRL %s):     1 chesso-1a2b3c4   :  %s   %s     3.0       4    75\n'
        write('report.txt', 'terminations outside normal/adjudication/time forfeit  0\n'
              'log lines matching disconnect, stall, illegal move or crash  0\n'
              + line % ('Alpha 1', 2800, 'Alpha 1', '2900.0', '30.0')
              + line % ('Beta 2', 2900, 'Beta 2', '3050.0', '31.0'))
        write('anchors.tsv', 'Alpha 1\t2800\t+10\t−10\t2026-12-01\n'
              'Beta 2\t2900\t+20\t−20\t2026-12-01\n')
        game = '[White "%s"]\n[Black "%s"]\n[Result "%s"]\n\n1. e4 *\n\n'
        write('games.pgn', game % ('chesso-1a2b3c4', 'Alpha 1', '1-0')
              + game % ('Alpha 1', 'chesso-1a2b3c4', '1-0')
              + game % ('chesso-1a2b3c4', 'Beta 2', '1-0')
              + game % ('Beta 2', 'chesso-1a2b3c4', '0-1'))
        write('ccrl_list.html', '<p>Computed on November 28, 2026 with Bayeselo</p>')
        rows3, facts3 = gather(outdir=d)
        expect('outdir: ordo tables agree', facts3['ordo_checked'], True)
        expect('outdir: PGN agrees', facts3['pgn_checked'], True)
        expect('outdir: scores', [r['score'] for r in rows3], [0.5, 1.0])
        expect('outdir: list date', facts3['list_date'], 'November 28, 2026')
        expect('outdir: R', figures(rows3)['R'], 2975.0, 1e-9)
        expect('outdir: outcome with h 30', outcome(2975.0, 30.0), '(b) 3000 - h <= R < 3000')

        # Refusals: two tables that are not one set of games; a PGN that disagrees;
        # an invalid run; a missing done line.
        write('ordo_anchored_1.txt', head +
              '   1 chesso-1a2b3c4   :  3050.0   31.0     3.0       4    75\n'
              '   2 Alpha 1          :  2960.0   41.0     1.0       2    50\n'
              '   3 Beta 2           :  2900.0   ----     0.0       2     0\n')
        expect('refuses tables of two game sets', _refuses(gather, d), True)
        write('ordo_anchored_1.txt', head +
              '   1 chesso-1a2b3c4   :  3050.0   31.0     3.0       4    75\n'
              '   2 Alpha 1          :  2950.0   41.0     1.0       2    50\n'
              '   3 Beta 2           :  2900.0   ----     0.0       2     0\n')
        write('games.pgn', game % ('chesso-1a2b3c4', 'Alpha 1', '0-1')
              + game % ('Alpha 1', 'chesso-1a2b3c4', '1-0')
              + game % ('chesso-1a2b3c4', 'Beta 2', '1-0')
              + game % ('Beta 2', 'chesso-1a2b3c4', '0-1'))
        expect('refuses a PGN ordo did not read', _refuses(gather, d), True)
        write('console.txt', 'RATING-RUN-FAILED: exited 1\n')
        expect('refuses a console without the done line',
               _refuses(gather, None, os.path.join(d, 'report.txt'),
                        os.path.join(d, 'anchors.tsv'), os.path.join(d, 'console.txt')), True)
        write('report.txt', 'RATING-RUN-INVALID:\n')
        expect('refuses an invalid run', _refuses(gather, d), True)

    print('%d failure(s)' % len(failures))
    return 1 if failures else 0


def _refuses(function, *arguments):
    try:
        function(*arguments)
    except Refused as e:
        print('      refused: %s' % e)
        return True
    return False


def main(argv):
    p = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    p.add_argument('outdir', nargs='?', help="rating.sh's OUT directory")
    p.add_argument('--report', help='report.txt, when no outdir is given')
    p.add_argument('--anchors', help='anchors.tsv, when no outdir is given')
    p.add_argument('--ratings', help='re-read with these list ratings: name, rating, error')
    p.add_argument('--console', help="the detached run's console, checked for its done line")
    p.add_argument('--head', help="the pinned commit: the candidate must be chesso-<that sha>")
    p.add_argument('--self-test', action='store_true')
    args = p.parse_args(argv)
    if args.self_test:
        return self_test()
    if not args.outdir and not (args.report and args.anchors):
        p.error('give an outdir, or --report and --anchors')
    try:
        return run(args)
    except Refused as e:
        print('REFUSED: %s' % e, file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
