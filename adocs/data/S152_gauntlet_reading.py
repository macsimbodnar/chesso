#!/usr/bin/env python3
"""S152's reading: the claim's anchor mean at 10+0.2, and the second control beside it.

    python3 -I adocs/data/S152_gauntlet_reading.py <outdir> [--head SHA] [--ratings TSV] [--console LOG]
                                                   [--beside OUTDIR2] [--min-anchors 6]
    python3 -I adocs/data/S152_gauntlet_reading.py --re-table READING.txt
    python3 -I adocs/data/S152_gauntlet_reading.py --self-test

Written 2026-12-01/02 in S152's preparation, before any game. **The bar is DEC-258 (1)'s and this
tool does not move it: the mark is met when the anchor mean R at 10+0.2 reads 3000 or more.**
Everything else it prints is reported beside R and decides nothing.

WHAT IT READS. `<outdir>` is `rating.sh`'s rated OUT, or the directory `S152_gauntlet_solve.sh`
writes when the void-anchor rule drops anchors; both carry `report.txt`, `anchors.tsv`,
`ordo_anchored_<i>.txt`, `games.pgn` and `ccrl_list.html` under `rating.sh`'s names. They are
read by S267's reader, imported and not edited (`S267_gauntlet_reading.py`: `gather`, `figures`,
`render`, `reread`, every cross-check it makes -- one candidate, `chesso-<sha>` and never `-dirty`
or `-tune`, the ordo tables one set of games, the PGN's scores ordo's, the list's date).

WHAT IT ADDS TO S267's READER.
  - n anchors, refused under `--min-anchors` (6, the pre-registration's minimum: S152's step
    file, "The rule for an anchor that voids a run").
  - The control, read from the report's `tc` line. Only a run at 10+0.2 is the claim's; any
    other is the second control and is printed as a qualifier.
  - The claim's line, above every qualifier: "THE CLAIM: R <x> over <n> anchors, met|not met"
    (DEC-258 (1): R >= 3000 is met). h = t(0.975, n-1) s / sqrt(n) (DEC-369 (1)) and the rest
    are printed below it and move nothing.
  - Two refusals before anything is read: a directory whose `S152_LOAD.txt` does not end
    `S152-LOAD: STANDS` (abort clause (4), `S152_load_census.py`), and an anchor whose list name
    is on the run's page other than exactly once (`S152_select.py`'s `matches`).
  - The random-effects interval (the methods study, section 7; proposal 4), beside and deciding
    nothing: each solve's standard error is its ordo95 / 1.96; the inverse-variance mean;
    Cochran's Q on n - 1 degrees of freedom and I-squared; the DerSimonian-Laird between-anchor
    variance tau^2 = max(0, (Q - (n-1)) / (sum w - sum w^2 / sum w)); the random-effects mean
    with weights 1 / (v + tau^2); and Hartung and Knapp's half-width, t(0.975, n-1) times the
    square root of sum w* (y - mean)^2 / ((n-1) sum w*). The list's own errors are not in v: they
    reach the interval through tau, as the study computed it.
  - `--beside OUTDIR2`: the second control's directory read the same way and printed beside the
    claim's -- each control's spread, sd, h and fitted slope (DEC-077's compression), and, over
    the anchors both read, the paired difference second minus claim per anchor, its mean and its
    t half-width (S128's question, folded in by DEC-108). Beside, never the claim.
  - `--re-table READING.txt`: the random-effects line for a recorded reading's "as solved" table
    (S267's): how the study's figures are re-derived (DEC-142).

No chess judgement: it counts and does arithmetic on ordo's solves and the list's ratings.
Stdlib only.
"""

import argparse
import importlib.util
import math
import os
import re
import statistics
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('S267', os.path.join(HERE, 'S267_gauntlet_reading.py'))
S267 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S267)
_spec2 = importlib.util.spec_from_file_location('S152_select', os.path.join(HERE, 'S152_select.py'))
SELECT = importlib.util.module_from_spec(_spec2)
_spec2.loader.exec_module(SELECT)

MARK = 3000.0
CLAIM_TC = '10+0.2'
MIN_ANCHORS = 6
Refused = S267.Refused
TC_LINE = re.compile(r'^tc (\S+)  hash (\d+)MB  concurrency (\d+) of (\d+) cores$', re.M)
TABLE_ROW = re.compile(
    r'^(?P<uci>.+?)\s{2,}(?P<ccrl>.+?)\s+(?P<list>\d{4})\s+(?P<err>\d+|\?)\s+(?P<games>\d+|-)\s+'
    r'(?P<score>[\d.]+%|-)\s+(?P<solve>[\d.]+)\s+(?P<ordo95>[\d.]+)\s+(?P<off>[+-][\d.]+)$')


def t975(df):
    return S267.t975(df)


def random_effects(ys, ordo95s):
    """Inverse-variance and DerSimonian-Laird means, Q, I^2, tau, Hartung-Knapp half-width."""
    k = len(ys)
    if k < 3:
        raise Refused('a random-effects interval needs at least three solves, not %d' % k)
    v = [(e / 1.96) ** 2 for e in ordo95s]
    w = [1 / x for x in v]
    sw = sum(w)
    fe = sum(wi * y for wi, y in zip(w, ys)) / sw
    q = sum(wi * (y - fe) ** 2 for wi, y in zip(w, ys))
    df = k - 1
    c = sw - sum(wi * wi for wi in w) / sw
    tau2 = max(0.0, (q - df) / c)
    i2 = max(0.0, (q - df) / q) if q > 0 else 0.0
    ws = [1 / (x + tau2) for x in v]
    sws = sum(ws)
    re_mean = sum(wi * y for wi, y in zip(ws, ys)) / sws
    hk = sum(wi * (y - re_mean) ** 2 for wi, y in zip(ws, ys)) / (df * sws)
    return {'k': k, 'fe': fe, 'fe_h': 1.96 * math.sqrt(1 / sw), 'q': q, 'df': df, 'i2': i2,
            'tau': math.sqrt(tau2), 're': re_mean, 'hk_h': t975(df) * math.sqrt(hk),
            'weights': [wi / sws for wi in ws]}


def render_re(r):
    return [
        'inverse-variance mean   %.2f +/- %.2f (1.96 se)   heterogeneity ignored; beside, decides nothing'
        % (r['fe'], r['fe_h']),
        "Cochran's Q             %.2f on %d df   I-squared %.0f %%   tau %.2f (DerSimonian-Laird)"
        % (r['q'], r['df'], 100 * r['i2'], r['tau']),
        'random-effects mean     %.2f +/- %.2f (Hartung-Knapp, t at %d)   beside, decides nothing'
        % (r['re'], r['hk_h'], r['df']),
    ]


def control(report):
    with open(report, encoding='utf-8', errors='replace') as f:
        m = TC_LINE.search(f.read())
    if not m:
        raise Refused('%s has no "tc ... hash ... concurrency" line' % report)
    return m.group(1)


def outcome(R):
    return 'met' if R >= MARK else 'not met'


def claim_line(R, n):
    return 'THE CLAIM: R %.2f over %d anchors, %s (DEC-258 (1): R against 3000 at 10+0.2)' % (R, n, outcome(R))


def read(outdir, head=None, console=None, min_anchors=MIN_ANCHORS):
    load = os.path.join(outdir, 'S152_LOAD.txt')
    try:
        with open(load, encoding='utf-8') as f:
            last = f.read().strip().splitlines()[-1:]
    except OSError:
        last = []
    if last != ['S152-LOAD: STANDS']:
        raise Refused('%s does not end S152-LOAD: STANDS: abort clause (4) first, nothing read '
                      '(S152_reading.sh read)' % load)
    rows, facts = S267.gather(outdir, None, None, console, head)
    page = os.path.join(outdir, 'ccrl_list.html')
    with open(page, encoding='utf-8', errors='replace') as f:
        body = f.read()
    for r in rows:
        k = SELECT.matches(body, r['ccrl'])
        if k != 1:
            raise Refused('%s is on %s %d times, not once: tools/ccrl_rating.py would have taken the '
                          'first silently' % (r['ccrl'], page, k))
    names = [r['uci'] for r in rows]
    if len(set(names)) != len(names):
        raise Refused('%s solves an anchor twice: %s' % (outdir, names))
    if len(rows) < min_anchors:
        raise Refused('%s solves %d anchors, under the pre-registered minimum of %d: the reading '
                      'is void (the step file, "The rule for an anchor that voids a run")'
                      % (outdir, len(rows), min_anchors))
    facts['tc'] = control(facts['report'])
    return rows, facts


def rendered(rows, f, title):
    """S267's table and figures, without its DEC-366 (3) outcome lines, which were S267's."""
    return [line for line in S267.render(rows, f, title)
            if not line.startswith('outcome with h') and not line.startswith('THESE QUALIFY')]


def block(rows, facts, title):
    f = S267.figures(rows)
    out = rendered(rows, f, title)
    at = next(i for i, line in enumerate(out) if line.startswith('anchor mean R'))
    if facts['tc'] == CLAIM_TC:
        head = [claim_line(f['R'], f['n'])]
    else:
        head = ['SECOND CONTROL %s: R %.2f over %d anchors, not the claim; it qualifies it and decides nothing'
                % (facts['tc'], f['R'], f['n'])]
    head.append('EVERY FIGURE BELOW QUALIFIES THE READING AND MOVES NO BAR (DEC-258 (1)).')
    out = out[:at] + head + [''] + out[at:]
    out += render_re(random_effects([r['y'] for r in rows], [r['e'] for r in rows]))
    return f, out


def beside(rows1, f1, tc1, rows2, f2, tc2):
    out = ['=== the two controls side by side: %s and %s (S128, DEC-108; beside, not the claim) ==='
           % (tc1, tc2)]
    for label, f in ((tc1, f1), (tc2, f2)):
        slope = ('%.4f, 1 - slope %.3f' % (f['slope'], f['compression'])) if 'slope' in f else '-'
        out.append('%-10s n %2d  R %.2f  spread %.1f  sd %.2f  h %.2f  slope %s'
                   % (label, f['n'], f['R'], f['spread'], f['sd'], f['h_t'], slope))
    by2 = {r['uci']: r for r in rows2}
    common = [r for r in rows1 if r['uci'] in by2]
    out.append('anchors read at both controls: %d of %d and %d' % (len(common), len(rows1), len(rows2)))
    d = []
    for r in common:
        dy = by2[r['uci']]['y'] - r['y']
        d.append(dy)
        out.append('  %-16s %8.1f %8.1f   second - claim %+7.1f' % (r['uci'], r['y'], by2[r['uci']]['y'], dy))
    if len(d) >= 2:
        m = statistics.fmean(d)
        h = t975(len(d) - 1) * statistics.stdev(d) / math.sqrt(len(d))
        out.append('paired difference, second minus claim: %+.2f +/- %.2f (t at %d)' % (m, h, len(d) - 1))
    return out


def run(args):
    rows, facts = read(args.outdir, args.head, args.console, args.min_anchors)
    out = ['S152 gauntlet reading', 'report        %s' % facts['report'],
           'control       %s%s' % (facts['tc'], '  (the claim)' if facts['tc'] == CLAIM_TC else '  (second control)'),
           'list fetched  %s' % ', '.join(sorted(facts['fetched']))]
    if facts['list_date'] is not None:
        out.append('list computed %s' % facts['list_date'])
    out.append('candidate     %s' % rows[0]['name'])
    census = facts['census']
    out.append('census        unexpected terminations %s, broken-instrument log lines %s'
               % (census['unexpected'], census['broken']))
    out.append('checks        ordo tables %s, PGN %s' % (
        'agree' if facts['ordo_checked'] else 'not read', 'agrees' if facts['pgn_checked'] else 'not read'))
    out.append('anchors       %d: %s' % (len(rows), ', '.join(r['uci'] for r in rows)))
    out.append('')
    f1, lines = block(rows, facts, 'as solved, with the ratings the run read')
    out += lines
    if args.ratings:
        moved = S267.reread(rows, S267.read_ratings_tsv(args.ratings))
        f2 = S267.figures(moved)
        out.append('')
        out += rendered(moved, f2, 'the same games, ratings from %s' % os.path.basename(args.ratings))
        out.append('R moves by %+.2f' % (f2['R'] - f1['R']))
    if args.beside:
        rows2, facts2 = read(args.beside, args.head, None, args.min_anchors)
        out.append('')
        f2, lines2 = block(rows2, facts2, 'the other directory, %s' % args.beside)
        out += lines2
        out.append('')
        out += beside(rows, f1, facts['tc'], rows2, f2, facts2['tc'])
    print('\n'.join(out))
    return 0


def read_table(path):
    """The "as solved" table of a recorded reading (S267's form): uci, list, solve, ordo95."""
    rows = []
    with open(path, encoding='utf-8', errors='replace') as f:
        lines = f.read().splitlines()
    try:
        start = next(i for i, l in enumerate(lines) if l.startswith('=== as solved'))
    except StopIteration:
        raise Refused('%s has no "=== as solved" table' % path)
    for line in lines[start + 2:]:
        if not line.strip():
            break
        m = TABLE_ROW.match(line)
        if not m:
            raise Refused('%s: an unreadable row in the as-solved table: %r' % (path, line))
        rows.append({'uci': m['uci'].strip(), 'ccrl': m['ccrl'].strip(), 'x': float(m['list']),
                     'y': float(m['solve']), 'e': float(m['ordo95']),
                     'c': float(m['err']) if m['err'] != '?' else None})
    if not rows:
        raise Refused('%s: the as-solved table is empty' % path)
    return rows


def re_table(path):
    rows = read_table(path)
    f = S267.figures(rows)
    print('%s: %d solves, R %.2f, sd %.2f, h_t %.2f' % (path, f['n'], f['R'], f['sd'], f['h_t']))
    print('\n'.join(render_re(random_effects([r['y'] for r in rows], [r['e'] for r in rows]))))
    return 0


# ------------------------------------------------------------------------------- self-test

def self_test():
    failures = []

    def expect(what, got, want, tol=None):
        ok = (abs(got - want) <= tol) if tol is not None else (got == want)
        print('%s  %s: got %r, want %r' % ('ok  ' if ok else 'FAIL', what, got, want))
        if not ok:
            failures.append(what)

    # 1. S267's six solves from its committed reading. GOLDENS: R 3043.08 and h_t 29.78 are the
    #    record's (S267's step file, "The figures"); Q 19.97 on 5, I-squared 75 %, the
    #    inverse-variance 3040.33 +/- 12.27 and the random-effects 3041.48 +/- 30.75 are the methods
    #    study's (adocs/methods_study.md, section 7), and tau 27.37 is the same arithmetic's print
    #    (the study rounds it to "about 27"). Re-derived by
    #      python3 -I adocs/data/S152_gauntlet_reading.py --re-table adocs/data/S267_gauntlet_reading.txt
    rows = read_table(os.path.join(HERE, 'S267_gauntlet_reading.txt'))
    expect('S267 anchors', [r['uci'] for r in rows],
           ['Blunder 7.1.0', 'Leorik 2.1', 'Blunder 8.5.5', 'Leorik 2.4', 'Weiss 1.1', 'Stash v30.0'])
    f = S267.figures(rows)
    expect('S267 R (record 3043.08)', round(f['R'], 2), 3043.08)
    expect('S267 h_t (record 29.78)', round(f['h_t'], 2), 29.78)
    r = random_effects([x['y'] for x in rows], [x['e'] for x in rows])
    expect('S267 Q (study 19.97)', round(r['q'], 2), 19.97)
    expect('S267 df', r['df'], 5)
    expect('S267 I-squared (study 75 %)', round(100 * r['i2']), 75)
    expect('S267 tau (study about 27; 27.37)', round(r['tau'], 2), 27.37)
    expect('S267 inverse-variance mean (study 3040.33)', round(r['fe'], 2), 3040.33)
    expect('S267 inverse-variance half (study 12.27)', round(r['fe_h'], 2), 12.27)
    expect('S267 random-effects mean (study 3041.48)', round(r['re'], 2), 3041.48)
    expect('S267 Hartung-Knapp half (study 30.75)', round(r['hk_h'], 2), 30.75)
    expect('weights sum to one', sum(r['weights']), 1.0, 1e-12)

    # 2. Identities the arithmetic must keep: equal solves have Q 0 and tau 0, and then the three
    #    means agree; a shift of every solve moves every mean by it.
    flat = random_effects([3000.0] * 7, [30.0, 25.0, 40.0, 22.0, 28.0, 35.0, 24.0])
    expect('equal solves: Q 0', flat['q'], 0.0, 1e-9)
    expect('equal solves: tau 0', flat['tau'], 0.0, 1e-9)
    expect('equal solves: RE mean', flat['re'], 3000.0, 1e-9)
    shifted = random_effects([x['y'] + 50 for x in rows], [x['e'] for x in rows])
    expect('shift moves RE by 50', shifted['re'] - r['re'], 50.0, 1e-9)
    expect('shift keeps tau', shifted['tau'], r['tau'], 1e-9)

    # 3. The claim's two outcomes, at the bar and either side of it.
    expect('outcome at 3000', outcome(3000.0), 'met')
    expect('outcome at 2999.99', outcome(2999.99), 'not met')
    expect('the claim line', claim_line(2999.994, 8),
           'THE CLAIM: R 2999.99 over 8 anchors, not met (DEC-258 (1): R against 3000 at 10+0.2)')

    # 4. A fabricated run directory in rating.sh's form, seven anchors, read end to end through
    #    S267's gather: the control is read, the claim's line printed; a run at another control
    #    is the second control; under six anchors it is refused; two directories side by side.
    with tempfile.TemporaryDirectory() as d:
        def make(dirname, tc, solves, sha='1a2b3c4', load='S152-LOAD: STANDS', twin=''):
            path = os.path.join(d, dirname)
            os.mkdir(path)
            head = '   # PLAYER           :  RATING  ERROR  POINTS  PLAYED   (%)\n'
            names = ['Alpha %d' % i for i in range(len(solves))]
            lists = [2700 + 60 * i for i in range(len(solves))]
            report = ['tc %s  hash 128MB  concurrency 12 of 12 cores' % tc,
                      'terminations outside normal/adjudication/time forfeit  0',
                      'log lines matching disconnect, stall, illegal move or crash  0']
            anchors = []
            pgn = []
            game = '[White "%s"]\n[Black "%s"]\n[Result "%s"]\n\n1. e4 *\n\n'
            for i, (n, x, y) in enumerate(zip(names, lists, solves)):
                table = [head]
                table.append('   1 chesso-%s   :  %.1f   30.0     1.0       2    50\n' % (sha, y))
                for j, (n2, x2, y2) in enumerate(zip(names, lists, solves)):
                    # every anchor sits at its own list rating minus (its solve minus this one's)
                    rel = x2 - y2
                    table.append('   %d %-16s :  %.1f   %s     1.0       2    50\n'
                                 % (j + 2, n2, y + rel, '----' if j == i else '40.0'))
                with open(os.path.join(path, 'ordo_anchored_%d.txt' % i), 'w') as fh:
                    fh.write(''.join(table))
                report.append('anchored on %s at %d (CCRL %s):     1 chesso-%s   :  %.1f   30.0     1.0       2    50'
                              % (n, x, n, sha, y))
                anchors.append('%s\t%d\t+12\t−12\t2026-12-02' % (n, x))
                pgn.append(game % ('chesso-' + sha, n, '1-0') + game % (n, 'chesso-' + sha, '1-0'))
            with open(os.path.join(path, 'report.txt'), 'w') as fh:
                fh.write('\n'.join(report) + '\n')
            with open(os.path.join(path, 'anchors.tsv'), 'w') as fh:
                fh.write('\n'.join(anchors) + '\n')
            with open(os.path.join(path, 'games.pgn'), 'w') as fh:
                fh.write(''.join(pgn))
            with open(os.path.join(path, 'ccrl_list.html'), 'w') as fh:
                fh.write('<p>Computed on November 28, 2026 with Bayeselo</p>'
                         + ''.join('<tr><td>%s 64-bit</td><td>%d</td><td>+12</td><td>-12</td></tr>' % (n, x)
                                   for n, x in zip(names, lists)) + twin)
            with open(os.path.join(path, 'S152_LOAD.txt'), 'w') as fh:
                fh.write('S152 load census: fabricated\n%s\n' % load)
            return path
        claim = make('claim', '10+0.2', [3010.0, 2990.0, 3020.0, 3005.0, 2995.0, 3030.0, 2985.0])
        rows4, facts4 = read(claim, head='1a2b3c4')
        expect('fabricated: control', facts4['tc'], '10+0.2')
        expect('fabricated: ordo tables agree', facts4['ordo_checked'], True)
        expect('fabricated: PGN agrees', facts4['pgn_checked'], True)
        f4, lines4 = block(rows4, facts4, 'fabricated')
        expect('fabricated: R', f4['R'], 3005.0, 1e-9)
        claim_at = [i for i, l in enumerate(lines4) if l.startswith('THE CLAIM: R 3005.00 over 7 anchors, met')]
        mean_at = [i for i, l in enumerate(lines4) if l.startswith('anchor mean R')]
        expect('fabricated: the claim line, above every qualifier', bool(claim_at) and claim_at[0] < mean_at[0], True)
        second = make('second', '30+0.6', [3030.0, 3000.0, 3035.0, 3010.0, 3015.0, 3040.0, 2990.0])
        rows5, facts5 = read(second, head='1a2b3c4')
        f5, lines5 = block(rows5, facts5, 'fabricated second')
        expect('second: not the claim', any(l.startswith('SECOND CONTROL 30+0.6: R 3017.14 over 7') for l in lines5), True)
        expect('second: no claim line', any(l.startswith('THE CLAIM') for l in lines5), False)
        side = beside(rows4, f4, '10+0.2', rows5, f5, '30+0.6')
        # the seven differences 20, 10, 15, 5, 20, 10, 5 sum to 85: mean 85 / 7 = 12.14
        expect('beside: paired mean', any('second minus claim: +12.14' in l for l in side), True)
        five = make('five', '10+0.2', [3010.0, 2990.0, 3020.0, 3005.0, 2995.0])
        expect('refuses five anchors', _refuses(read, five), True)
        expect('refuses another head', _refuses(read, claim, 'd10092f'), True)
        dirty = make('dirty', '10+0.2', [3010.0] * 7, sha='1a2b3c4-dirty')
        expect('refuses a -dirty candidate', _refuses(read, dirty), True)
        void = make('void', '10+0.2', [3010.0] * 7, load='S152-LOAD: VOID make[9] 900.0 in a window (limit 300)')
        expect('refuses a run whose census is VOID', _refuses(read, void), True)
        noload = make('noload', '10+0.2', [3010.0] * 7)
        os.remove(os.path.join(noload, 'S152_LOAD.txt'))
        expect('refuses a run without a census', _refuses(read, noload), True)
        twin = make('twin', '10+0.2', [3010.0] * 7,
                    twin='<tr><td>Alpha 3</td><td>2800</td><td>+30</td><td>-30</td></tr>')
        expect('refuses an anchor on the list twice', _refuses(read, twin), True)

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
    p.add_argument('outdir', nargs='?', help="rating.sh's OUT, or S152_gauntlet_solve.sh's out directory")
    p.add_argument('--head', help='the pinned commit: the candidate must be chesso-<that sha>')
    p.add_argument('--ratings', help='re-read with these list ratings: name, rating, error')
    p.add_argument('--console', help="the detached run's console, checked for RATING-RUN-DONE rated OK")
    p.add_argument('--beside', help='the second control, read the same way and printed beside')
    p.add_argument('--min-anchors', type=int, default=MIN_ANCHORS)
    p.add_argument('--re-table', help="a recorded reading's as-solved table: its random-effects line")
    p.add_argument('--self-test', action='store_true')
    args = p.parse_args(argv)
    try:
        if args.self_test:
            return self_test()
        if args.re_table:
            return re_table(args.re_table)
        if not args.outdir:
            p.error('give an outdir, --re-table or --self-test')
        return run(args)
    except Refused as e:
        print('REFUSED: %s' % e, file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
