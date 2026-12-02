#!/usr/bin/env python3
"""S152's anchor probes: the thread sampler that runs beside a probe, and the admission reading after it.

    python3 -I adocs/data/S152_probe.py sample --binary PATH --watch PID --out FILE [--every 20] [--ceiling 5400]
    python3 -I adocs/data/S152_probe.py read <probe OUT> --console LOG
    python3 -I adocs/data/S152_probe.py --self-test

Written 2026-12-01/02 in S152's preparation, before any probe was played, and amended the same
night to the coordinator's ruling on the fast check's finding 2: **chesso is not in a probe.** The
first form played the candidate in a `rating.sh` gauntlet beside two bridges, and in a gauntlet
the candidate never meets the bridges, so its "rating through a bridge" was the bridge's list
rating plus chesso's result against the bridge minus chesso's result against the candidate: a test
of how chesso scores against the candidate, which must not choose anchors, and a report that
previewed chesso's figures. Now `S152_reading.sh probe` plays the candidate against the two bridges
directly -- fastchess under rating.sh's own settings (10+0.2, Hash 128, `8moves_v3.pgn`, rating.sh's
adjudication line, concurrency 12), a gauntlet with the candidate as its seed, 100 rounds of two
games against each bridge, 400 games -- and writes `manifest.tsv` (candidate, bridge, bridge),
`options.txt` (the candidate's `uci` answer) and `threads.txt` (the sampler's). The rule, as the
step file states it ("The probes"):

  A0  `S152_LOAD.txt` ends `S152-LOAD: STANDS` (abort clause (4), `S152_load_census.py`, which
      `S152_reading.sh read` runs first).
  A1  the probe ends `S152-PROBE-RUN-DONE OK`: no crash, disconnect, stall or illegal move, no
      termination outside normal, adjudication and time forfeit, every engine within DEC-075's
      1.0 %. A probe voided by a bridge is played again once; voided twice by a bridge, that bridge
      is replaced by the next in `S152_reading.sh`'s BRIDGE_ORDER.
  A2  the candidate lost no game on time.
  A3  it played 400 games, 200 against each bridge, and its `uci` answer shows no `Threads`
      option or a default of 1, and a `Hash` option whose maximum is 128 or more, or one it prints
      at run time.
  A4  no candidate process used more than 0.80 of a core over its own life: its CPU time over its
      age, read from /proc every 20 s by the sampler for every process older than 20 s. A
      single-threaded engine thinks only on its own move, about half the game, and reads near 0.5;
      two search threads read near 1.0.
  A5  its rating solved from the probe's games against the bridges -- `ordo -a <bridge's list
      rating> -A <bridge> -W -D` over the probe's PGN for each bridge in turn, the mean of its two
      solves -- lies within 100 of its own rating on the day's list.

ADMIT when A0 to A5 hold; REJECT otherwise, each failed clause named. A rejected candidate is
replaced by its slot's next reserve.

THE ERROR OF A5, AND WHAT 100 IS. At 200 games a pairing near an even score the candidate's solve
on one bridge has a standard deviation near 21 Elo from the games (S267's Weiss 1.1 pairing read
ordo95 22.7 at 668 games, so 11.6 a solve, scaled by the square root of 668 / 200); the mean of
the two, near 15; the two bridges' list errors (+/-11 and +/-18) add about 5, and the candidate's
own (+/-8 to +/-11) about 5: about 17 in all, a 95 % half-width near 33. **"Within 100" is a gate
against a broken or wrong binary, not a calibration: it admits a defect of 100 about half the
time**, and one of 50 nearly always. It is wide on purpose. The admission must not choose anchors
by how well they agree with anything chesso is measured against; it asks only whether the binary
plays near the strength the list gives that engine, against two other listed engines, under this
machine's conditions.

No chess judgement: it counts games and reads ordo's table. Stdlib only.
"""

import argparse
import importlib.util
import os
import re
import statistics
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    'ccrl_rating', os.path.join(HERE, '..', '..', 'tools', 'ccrl_rating.py'))
ccrl = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ccrl)

BRIDGES = (('Leorik 2.4', 'Leorik 2.4'), ('Weiss 1.1', 'Weiss 1.1'))   # uci_name, list name
GAMES = 200          # a pairing: 400 for the candidate
TOLERANCE = 100.0
MAX_CORE = 0.80
MIN_AGE = 20.0
ORDO_ROW = re.compile(r'^\s*\d+\s+(?P<name>.+?)\s+:\s+(?P<rating>-?[\d.]+)\s')


class Refused(Exception):
    pass


# ------------------------------------------------------------------------------- the sampler

def proc_ratio(pid, clk, uptime):
    """CPU seconds over age for one process, from /proc/<pid>/stat."""
    with open('/proc/%d/stat' % pid) as f:
        stat = f.read()
    fields = stat[stat.rindex(')') + 2:].split()
    utime, stime, start = int(fields[11]), int(fields[12]), int(fields[19])
    age = uptime - start / clk
    return (utime + stime) / clk, age


def sample(binary, watch, out, every, ceiling):
    binary = os.path.realpath(binary)
    clk = os.sysconf('SC_CLK_TCK')
    best = {}
    end = time.time() + ceiling
    with open(out, 'a') as log:
        log.write('# S152 thread sampler: %s, watching pid %d, every %d s\n' % (binary, watch, every))
        while time.time() < end:
            try:
                os.kill(watch, 0)
            except OSError:
                break
            with open('/proc/uptime') as f:
                uptime = float(f.read().split()[0])
            for name in os.listdir('/proc'):
                if not name.isdigit():
                    continue
                pid = int(name)
                try:
                    if os.path.realpath('/proc/%d/exe' % pid) != binary:
                        continue
                    cpu, age = proc_ratio(pid, clk, uptime)
                except OSError:
                    continue
                if age >= MIN_AGE:
                    ratio = cpu / age
                    if ratio > best.get(pid, (0.0, 0.0))[0]:
                        best[pid] = (ratio, age)
                        log.write('%s pid %d age %.0f s cpu %.1f s ratio %.3f\n'
                                  % (time.strftime('%H:%M:%S'), pid, age, cpu, ratio))
            log.flush()
            time.sleep(every)
        top = max((r for r, _ in best.values()), default=0.0)
        log.write('S152-THREADS processes %d max_ratio %.3f\n' % (len(best), top))
    return 0


# ------------------------------------------------------------------------------- the reading

def parse_options(path):
    """Threads default and Hash maximum from a `uci` answer; None where absent or printed late."""
    threads, hash_max, hash_seen, threads_seen = None, None, False, False
    with open(path, encoding='utf-8', errors='replace') as f:
        for line in f:
            m = re.match(r'^option name (Threads|Hash) type spin(.*)$', line.strip())
            if not m:
                continue
            rest = m.group(2)
            d = re.search(r'default (\d+)', rest)
            mx = re.search(r'max (\d+)', rest)
            if m.group(1) == 'Threads':
                threads_seen, threads = True, int(d.group(1)) if d else None
            else:
                hash_seen, hash_max = True, int(mx.group(1)) if mx else None
    return {'threads_seen': threads_seen, 'threads_default': threads,
            'hash_seen': hash_seen, 'hash_max': hash_max}


def pgn_counts(path, who):
    """Games of `who` and its losses on time, from the PGN's own tags, a game per [Event tag."""
    games = forfeits = 0

    def flush(game):
        nonlocal games, forfeits
        if not game:
            return
        if not {'White', 'Black', 'Result', 'Termination'} <= set(game):
            raise Refused('%s holds a game without White, Black, Result and Termination tags' % path)
        w, b, r, t = game['White'], game['Black'], game['Result'], game['Termination']
        if who not in (w, b):
            return
        games += 1
        lost = (w == who and r == '0-1') or (b == who and r == '1-0')
        if t == 'time forfeit' and lost:
            forfeits += 1

    game = {}
    with open(path, encoding='utf-8', errors='replace') as f:
        for line in f:
            if line.startswith('[Event '):
                flush(game)
                game = {}
            m = re.match(r'^\[(White|Black|Result|Termination) "(.*)"\]', line)
            if m:
                game[m.group(1)] = m.group(2)
    flush(game)
    return games, forfeits


def pgn_pair(path, a, b):
    """Games between a and b in the PGN."""
    n = 0
    w = bl = None
    with open(path, encoding='utf-8', errors='replace') as f:
        for line in f:
            if line.startswith('[Event '):
                w = bl = None
            m = re.match(r'^\[(White|Black) "(.*)"\]', line)
            if m:
                if m.group(1) == 'White':
                    w = m.group(2)
                else:
                    bl = m.group(2)
                if w is not None and bl is not None:
                    n += {w, bl} == {a, b}
                    w = bl = None
    return n


def ordo_rating(table, name):
    for line in table.splitlines():
        m = ORDO_ROW.match(line)
        if m and m['name'].strip() == name:
            return float(m['rating'])
    raise Refused('ordo table has no row for %s' % name)


def solve(pgn, bridge, rating):
    with tempfile.TemporaryDirectory() as d:
        out = os.path.join(d, 'ordo.txt')
        subprocess.run(['ordo', '-q', '-p', pgn, '-o', out, '-a', str(rating), '-A', bridge,
                        '-W', '-D', '-n', '1'], check=True)
        with open(out, encoding='utf-8') as f:
            return f.read()


def admit(facts):
    """The rule, A1 to A5, on gathered facts; returns (verdict, [(clause, ok, what)])."""
    c = []
    c.append(('A0', facts['load_ok'], 'census: %s' % facts['load']))
    c.append(('A1', facts['done_ok'], 'probe: %s' % facts['marker']))
    c.append(('A2', facts['forfeits'] == 0, '%d time forfeit(s) in its games' % facts['forfeits']))
    o = facts['options']
    threads_ok = (not o['threads_seen']) or o['threads_default'] == 1
    hash_ok = o['hash_seen'] and (o['hash_max'] is None or o['hash_max'] >= 128)
    c.append(('A3', facts['games'] == 2 * GAMES and facts['against'] == [GAMES, GAMES] and threads_ok and hash_ok,
              '%d games, %s against the bridges; Threads %s; Hash max %s' % (
                  facts['games'], ' and '.join(str(x) for x in facts['against']),
                  'absent' if not o['threads_seen'] else 'default %s' % o['threads_default'],
                  'absent' if not o['hash_seen'] else (o['hash_max'] if o['hash_max'] is not None
                                                        else 'printed at run time'))))
    c.append(('A4', facts['max_ratio'] is not None and facts['max_ratio'] <= MAX_CORE,
              'max CPU over age %s against %.2f' % (
                  'not sampled' if facts['max_ratio'] is None else '%.3f' % facts['max_ratio'], MAX_CORE)))
    off = facts['solved'] - facts['listed']
    c.append(('A5', abs(off) <= TOLERANCE, 'solved %.1f (%s), list %d, off %+.1f against %.0f' % (
        facts['solved'], ', '.join('%.1f on %s' % (v, b) for b, v in facts['solves']),
        facts['listed'], off, TOLERANCE)))
    return ('ADMIT' if all(ok for _, ok, _ in c) else 'REJECT'), c


def manifest(outdir):
    """The probe's three rows: candidate, bridge, bridge, as uci name and list name."""
    rows = []
    with open(os.path.join(outdir, 'manifest.tsv'), encoding='utf-8') as f:
        for line in f:
            c = line.rstrip('\n').split('\t')
            if len(c) >= 3:
                rows.append((c[0], c[2]))
    if len(rows) != 3:
        raise Refused('%s/manifest.tsv holds %d rows, not three' % (outdir, len(rows)))
    if any(u.startswith('chesso') for u, _ in rows):
        raise Refused('%s/manifest.tsv names chesso: a probe does not play it' % outdir)
    return rows


def gather(outdir, console, solver=solve):
    for f in ('games.pgn', 'ccrl_list.html', 'options.txt', 'threads.txt', 'manifest.tsv', 'S152_LOAD.txt'):
        if not os.path.exists(os.path.join(outdir, f)):
            raise Refused('no %s in %s' % (f, outdir))
    (uci, ccrl_name), (b1, l1), (b2, l2) = manifest(outdir)
    with open(os.path.join(outdir, 'S152_LOAD.txt'), encoding='utf-8') as f:
        load = (f.read().strip().splitlines() or [''])[-1]
    with open(console, encoding='utf-8', errors='replace') as f:
        markers = re.findall(r'^S152-PROBE-RUN-(?:DONE|FAILED).*$', f.read(), re.M)
    marker = markers[-1] if markers else 'no marker'
    with open(os.path.join(outdir, 'ccrl_list.html'), encoding='utf-8', errors='replace') as f:
        body = f.read()
    found = ccrl.find(body, {ccrl_name, l1, l2})
    for name in (ccrl_name, l1, l2):
        if name not in found:
            raise Refused('%s is not on the probe\'s list page' % name)
    games, forfeits = pgn_counts(os.path.join(outdir, 'games.pgn'), uci)
    against = [pgn_pair(os.path.join(outdir, 'games.pgn'), uci, b) for b in (b1, b2)]
    if pgn_pair(os.path.join(outdir, 'games.pgn'), b1, b2):
        raise Refused('the probe\'s PGN holds games between the bridges: not the probe\'s form')
    with open(os.path.join(outdir, 'threads.txt'), encoding='utf-8') as f:
        m = re.search(r'^S152-THREADS processes (\d+) max_ratio ([\d.]+)$', f.read(), re.M)
    max_ratio = float(m.group(2)) if m and int(m.group(1)) > 0 else None
    solves = []
    for bridge, list_name in ((b1, l1), (b2, l2)):
        table = solver(os.path.join(outdir, 'games.pgn'), bridge, int(found[list_name][0]))
        solves.append((bridge, ordo_rating(table, uci)))
    return {'uci': uci, 'ccrl': ccrl_name, 'load_ok': load == 'S152-LOAD: STANDS', 'load': load,
            'done_ok': marker == 'S152-PROBE-RUN-DONE OK %s' % outdir, 'marker': marker,
            'games': games, 'against': against, 'forfeits': forfeits,
            'options': parse_options(os.path.join(outdir, 'options.txt')),
            'max_ratio': max_ratio, 'solves': solves,
            'solved': statistics.fmean(v for _, v in solves), 'listed': int(found[ccrl_name][0])}


def read(args):
    facts = gather(os.path.abspath(args.outdir), args.console)
    verdict, clauses = admit(facts)
    print('S152 probe reading: %s (list %s), %s' % (facts['uci'], facts['ccrl'], args.outdir))
    for clause, ok, what in clauses:
        print('  %s %-4s %s' % (clause, 'ok' if ok else 'FAIL', what))
    print('S152-PROBE %s %s' % (verdict, facts['uci']))
    return 0 if verdict == 'ADMIT' else 1


# ------------------------------------------------------------------------------- self-test

def self_test():
    failures = []

    def expect(what, got, want):
        ok = got == want
        print('%s  %s: got %r, want %r' % ('ok  ' if ok else 'FAIL', what, got, want))
        if not ok:
            failures.append(what)

    with tempfile.TemporaryDirectory() as d:
        def write(name, text):
            with open(os.path.join(d, name), 'w', encoding='utf-8') as fh:
                fh.write(text)
        write('options.txt', 'id name Cand 1.0\noption name Hash type spin default 16 min 1 max 4096\n'
                             'option name Threads type spin default 1 min 1 max 64\nuciok\n')
        o = parse_options(os.path.join(d, 'options.txt'))
        expect('options: Threads default', o['threads_default'], 1)
        expect('options: Hash max', o['hash_max'], 4096)
        write('options2.txt', 'option name Hash type spin default \noption name Threads type spin default \n')
        o2 = parse_options(os.path.join(d, 'options2.txt'))
        expect('options printed late: Threads seen, default unknown', (o2['threads_seen'], o2['threads_default']),
               (True, None))
        game = '[Event "p"]\n[White "%s"]\n[Black "%s"]\n[Result "%s"]\n[Termination "%s"]\n\n1. e4 *\n\n'
        pgn = ''.join(game % g for g in (
            ('Leorik 2.4', 'Cand 1.0', '1-0', 'adjudication'),
            ('Cand 1.0', 'Weiss 1.1', '0-1', 'time forfeit'),
            ('Cand 1.0', 'Leorik 2.4', '1-0', 'time forfeit'),
            ('Weiss 1.1', 'Leorik 2.4', '1/2-1/2', 'normal')))
        write('games.pgn', pgn)
        expect('PGN: games and forfeits of Cand', pgn_counts(os.path.join(d, 'games.pgn'), 'Cand 1.0'), (3, 1))
        expect('PGN: games between two engines', pgn_pair(os.path.join(d, 'games.pgn'), 'Cand 1.0', 'Leorik 2.4'), 2)
        table = ('   # PLAYER           :  RATING  POINTS  PLAYED   (%)\n'
                 '   1 Weiss 1.1        :  2987.0     1.5       2    75\n'
                 '   2 Cand 1.0         :  2950.5     0.5       2    25\n')
        expect('ordo row', ordo_rating(table, 'Cand 1.0'), 2950.5)
        expect('ordo row absent refused', _refuses(ordo_rating, table, 'Other 2'), True)

        base = {'load_ok': True, 'load': 'S152-LOAD: STANDS', 'done_ok': True, 'marker': 'S152-PROBE-RUN-DONE OK x',
                'games': 400, 'against': [200, 200], 'forfeits': 0, 'options': o, 'max_ratio': 0.52,
                'solves': [('Leorik 2.4', 2960.0), ('Weiss 1.1', 2980.0)], 'solved': 2970.0, 'listed': 2941}
        expect('admit: all hold', admit(base)[0], 'ADMIT')
        for key, value, clause in (('load_ok', False, 'A0'), ('done_ok', False, 'A1'), ('forfeits', 1, 'A2'),
                                   ('games', 398, 'A3'), ('against', [210, 190], 'A3'), ('max_ratio', 0.97, 'A4'),
                                   ('max_ratio', None, 'A4'), ('solved', 2840.0, 'A5'), ('solved', 3042.0, 'A5')):
            facts = dict(base)
            facts[key] = value
            verdict, clauses = admit(facts)
            failed = [c for c, ok, _ in clauses if not ok]
            expect('reject on %s=%r' % (key, value), (verdict, failed), ('REJECT', [clause]))
        facts = dict(base)
        facts['solved'] = 3041.0
        expect('admit at exactly 100 off', admit(facts)[0], 'ADMIT')
        facts = dict(base)
        facts['options'] = {'threads_seen': True, 'threads_default': 2, 'hash_seen': True, 'hash_max': 4096}
        expect('reject Threads default 2', admit(facts)[0], 'REJECT')
        facts['options'] = {'threads_seen': False, 'threads_default': None, 'hash_seen': True, 'hash_max': 64}
        expect('reject Hash max 64', admit(facts)[0], 'REJECT')
        facts['options'] = {'threads_seen': False, 'threads_default': None, 'hash_seen': False, 'hash_max': None}
        expect('reject no Hash option', admit(facts)[0], 'REJECT')

        # gather end to end on a fabricated probe directory, ordo replaced by fixed tables.
        write('manifest.tsv', 'Cand 1.0\t/x/cand\tCand 1.0\tprobe\tprobe\t0\n'
                              'Leorik 2.4\t/x/l\tLeorik 2.4\ts\tt\t0\nWeiss 1.1\t/x/w\tWeiss 1.1\ts\tt\t0\n')
        write('S152_LOAD.txt', 'S152 load census\nS152-LOAD: STANDS\n')
        write('threads.txt', '# sampler\nS152-THREADS processes 12 max_ratio 0.531\n')
        write('ccrl_list.html', '<tr><td class="name"><a>Cand 1.0 64-bit</a></td><td>2941</td><td>+9</td>'
                                '<td>-9</td></tr><tr><td><a>Leorik 2.4 64-bit</a></td><td>2829</td><td>+11</td>'
                                '<td>-11</td></tr><tr><td><a>Weiss 1.1 64-bit</a></td><td>2987</td><td>+18</td>'
                                '<td>-18</td></tr>')
        console = os.path.join(d, 'console.txt')
        write('console.txt', 'S152-PROBE-RUN-DONE OK %s\n' % d)
        pgn = ''.join(game % ('Cand 1.0', b, '1-0', 'normal') for b in ('Leorik 2.4', 'Weiss 1.1') for _ in range(100)) + \
            ''.join(game % (b, 'Cand 1.0', '1-0', 'normal') for b in ('Leorik 2.4', 'Weiss 1.1') for _ in range(100))
        write('games.pgn', pgn)

        def fake(pgn_path, bridge, rating):
            cand = 2900.0 if bridge == 'Leorik 2.4' else 2960.0
            return ('   1 %-16s :  %.1f     1.5       2    75\n' % (bridge, rating)
                    + '   2 Cand 1.0         :  %.1f     0.5       2    25\n' % cand)
        facts = gather(d, console, solver=fake)
        expect('gather: listed', facts['listed'], 2941)
        expect('gather: solved mean', facts['solved'], 2930.0)
        expect('gather: games, 200 against each bridge', (facts['games'], facts['against']), (400, [200, 200]))
        expect('gather: max ratio', facts['max_ratio'], 0.531)
        expect('gather: verdict', admit(facts)[0], 'ADMIT')
        write('console.txt', 'S152-PROBE-RUN-DONE INVALID %s\n' % d)
        facts = gather(d, console, solver=fake)
        expect('gather: an INVALID probe rejects on A1', [c for c, ok, _ in admit(facts)[1] if not ok], ['A1'])
        write('console.txt', 'S152-PROBE-RUN-DONE OK %s\n' % d)
        write('S152_LOAD.txt', 'S152-LOAD: VOID make[9] 900.0 in a window (limit 300)\n')
        facts = gather(d, console, solver=fake)
        expect('gather: a VOID census rejects on A0', [c for c, ok, _ in admit(facts)[1] if not ok], ['A0'])
        write('S152_LOAD.txt', 'S152-LOAD: STANDS\n')
        write('games.pgn', pgn + game % ('Leorik 2.4', 'Weiss 1.1', '1-0', 'normal'))
        expect('gather: games between the bridges are refused', _refuses(gather, d, console, fake), True)
        write('games.pgn', pgn)
        write('manifest.tsv', 'chesso-1a2b3c4\t/x/c\tchesso\tp\tp\t0\n'
                              'Leorik 2.4\t/x/l\tLeorik 2.4\ts\tt\t0\nWeiss 1.1\t/x/w\tWeiss 1.1\ts\tt\t0\n')
        expect('gather: chesso in a probe is refused', _refuses(gather, d, console, fake), True)
        write('manifest.tsv', 'Cand 1.0\t/x/cand\tCand 1.0\tprobe\tprobe\t0\n'
                              'Leorik 2.4\t/x/l\tLeorik 2.4\ts\tt\t0\nWeiss 1.1\t/x/w\tWeiss 1.1\ts\tt\t0\n')
        os.remove(os.path.join(d, 'threads.txt'))
        expect('gather: no sampler file is refused', _refuses(gather, d, console, fake), True)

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
    if argv[:1] == ['--self-test']:
        return self_test()
    p = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    sub = p.add_subparsers(dest='mode', required=True)
    s = sub.add_parser('sample')
    s.add_argument('--binary', required=True)
    s.add_argument('--watch', type=int, required=True)
    s.add_argument('--out', required=True)
    s.add_argument('--every', type=int, default=20)
    s.add_argument('--ceiling', type=int, default=5400)
    r = sub.add_parser('read')
    r.add_argument('outdir')
    r.add_argument('--console', required=True)
    args = p.parse_args(argv)
    try:
        if args.mode == 'sample':
            return sample(args.binary, args.watch, args.out, args.every, args.ceiling)
        return read(args)
    except Refused as e:
        print('REFUSED: %s' % e, file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
