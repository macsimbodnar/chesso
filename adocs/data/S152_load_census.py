#!/usr/bin/env python3
"""S152's abort clause (4), "another load seen while it plays", as a test fixed before any game.

    python3 -I adocs/data/S152_load_census.py log --out FILE --run PID --watcher PID
    python3 -I adocs/data/S152_load_census.py read FILE --run-start T --run-end T --run-pid PID
                                              [--run-pid PID] [--detail]
    python3 -I adocs/data/S152_load_census.py --self-test

Written 2026-12-02 in S152's preparation, on the coordinator's ruling after the fast check (finding
1, high): S267 applied this clause by judgement after its figures could be seen, and `rating.sh`
prints every per-anchor solve before its marker. So the clause is now arithmetic on a census the
watcher takes each minute, read BEFORE anything that shows R is opened, and its verdict is the
last line: `S152-LOAD: STANDS` or `S152-LOAD: VOID <process> <seconds> <over the run|in a window>`.

`log` appends one block to FILE: the time, the machine's `cpu` line from /proc/stat, and for
every process its pid, parent, start time, CPU time (utime, stime) and the CPU time of the
children it has reaped (cutime, cstime), all in clock ticks, its `comm` and the start of its
command line. It reads /proc directly, because `ps`'s CPU time leaves out reaped children, and a
build is many short compilers whose time lands in `make`'s or `ninja`'s reaped total. About 30
ms of one core a block.

`read` decides. A process is THE RUN'S OWN when, in the block, its chain of parents reaches the
run's PID (`$!` of the launch: the stage script, `rating.sh`, fastchess, `tee`, the trimmer,
every engine, the thread sampler) or the watcher's PID (its `bash`, `sleep`, `grep`, this logger);
by ancestry and not by name, because a second fastchess is exactly what the clause is about. It
is THE KERNEL's when it is pid 2 or a child of it. It is A DAEMON when its `comm` is in DAEMONS,
the list fixed below from the baseline. Every other process is FOREIGN, and its accrual is its
CPU time plus its reaped children's since the census first saw it (all of it, if it started
after the census began), less the CPU of any run-own process it reaped (the run's root is reaped
by `systemd --user` when it ends).

THE TEST. The run is VOID if and only if a foreign process accrues more than RUN_PER_HOUR CPU
seconds for each hour of the run (one hour at least) over the run, or more than WINDOW_SECONDS
inside any ten minutes of it; otherwise it STANDS. Both numbers and DAEMONS were fixed on
2026-12-02 from an hour of this machine's census under S369's match
(`adocs/data/S152_load_baseline.txt`), with the margins the step file states. A census that
starts more than two minutes after the run or has a gap of more than three minutes between blocks
is REFUSED (exit 2), not read as standing: the clause cannot be tested on it.

THE RUN IT IS READ FOR (S376, 2026-12-03_claim-F02). `read` takes the run's first game
(`--run-start`), its end (`--run-end`) and the PIDs of its root (`--run-pid`, once each), and the
reading stage takes all three from the run's own files: `launched` and `run pids` in preflight.txt,
which the stage writes just before it starts the run -- its own PID (which `rating.sh` keeps
through the exec; a probe stage does not exec, its fastchess is its child), and the `setsid` that
forked it, when one did, since that is then `$!` of the launch and the watcher's `--run` -- and
games.pgn's last write. Blocks up to the first game logged against another process are an earlier
run's on a reused census path and are dropped first; the start trim and its two-minute allowance
then apply to what is left. Also REFUSED: a census with no block of the run's, one whose last
block is more than three minutes before the run's end (a watcher that died while the run played
on), and one any kept block of which -- the last at or before the first game, and every one after
it -- is logged against another process (a wrong census path, another run's census). Without the
three there is no verdict.

No chess judgement; it counts CPU ticks. Stdlib only.
"""

import argparse
import contextlib
import io
import os
import sys
import tempfile
import time

WINDOW = 600.0
# FIXED 2026-12-02 FROM THE BASELINE (`adocs/data/S152_load_baseline.txt`: 61 blocks, 00:26:34 to
# 01:26:39, under S369's match, the match's tree as the run). Its largest foreign accrual in any
# ten minutes was 14.9 CPU-s (claude[12449]) and over the hour 43.1 (ghostty[2835]). The window
# threshold is about eight times the first: 120 CPU-s is a fifth of one core held for ten minutes,
# which a build at -j12 crosses in about ten seconds, a single-threaded fit or test in two minutes
# and a second match at once. The run threshold is about 5.6 times the second, per hour of the run:
# 1080 CPU-s over a 4.5-hour claim, 3600 over a 15-hour second control. Changed only by a decision,
# never after a run's census has been read.
WINDOW_SECONDS = 120.0
RUN_PER_HOUR = 240.0
MAX_GAP = 180.0
MAX_LATE = 120.0
# The system and desktop services the baseline saw accrue CPU, by `comm` (15 characters). User
# programs -- terminals, editors, process viewers, agents (`claude`), sync tools (`synckeeper`),
# shells -- are foreign and are held to the thresholds.
DAEMONS = frozenset((
    'NetworkManager', 'Xwayland', 'accounts-daemon', 'avahi-daemon', 'bluetoothd', 'chronyd',
    'cosmic-app-libr', 'cosmic-applet-b', 'cosmic-applet-n', 'cosmic-applet-t', 'cosmic-bg',
    'cosmic-comp', 'cosmic-files-ap', 'cosmic-greeter', 'cosmic-idle', 'cosmic-launcher',
    'cosmic-notifica', 'cosmic-osd', 'cosmic-osk', 'cosmic-panel', 'cosmic-settings', 'cron',
    'dbus-broker', 'fwupd', 'fwupdmgr', 'gvfs-afc-volume', 'gvfs-udisks2-vo', 'pipewire-pulse',
    'polkitd', 'pop-system-upda', 'sd_dummy', 'system76-power', 'system76-schedu', 'systemd',
    'systemd-journal', 'systemd-resolve', 'thermald', 'udisksd', 'upowerd', 'wpa_supplicant',
    'xdg-desktop-por'))


class Refused(Exception):
    pass


# ------------------------------------------------------------------------------- the log

def log(out, run, watcher):
    tick = os.sysconf('SC_CLK_TCK')
    me = os.getpid()
    lines = []
    with open('/proc/stat') as f:
        cpu = f.readline().split()[1:9]
    lines.append('# S152-CENSUS %.3f run %d watcher %d self %d tick %d\n' % (time.time(), run, watcher, me, tick))
    lines.append('# CPU %s\n' % ' '.join(cpu))
    for name in os.listdir('/proc'):
        if not name.isdigit():
            continue
        try:
            with open('/proc/%s/stat' % name) as f:
                stat = f.read()
            with open('/proc/%s/cmdline' % name, 'rb') as f:
                cmd = f.read(160).replace(b'\0', b' ').decode('utf-8', 'replace').strip()
            cmd = ' '.join(cmd.split())   # a `bash -c` script's newlines would break the row
        except OSError:
            continue
        comm = stat[stat.index('(') + 1:stat.rindex(')')]
        fields = stat[stat.rindex(')') + 2:].split()
        ppid, utime, stime, cutime, cstime, start = (fields[1], fields[11], fields[12], fields[13],
                                                     fields[14], fields[19])
        lines.append('%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' % (
            name, ppid, start, utime, stime, cutime, cstime, comm.replace('\t', ' '),
            cmd.replace('\t', ' ')))
    with open(out, 'a') as f:
        f.write(''.join(lines))
    return 0


# ------------------------------------------------------------------------------- the reading

def blocks(path):
    """[(time, run, watcher, self, tick, {pid: proc})] from a census file."""
    out = []
    cur = None
    with open(path, encoding='utf-8', errors='replace') as f:
        for line in f:
            if line.startswith('# S152-CENSUS '):
                w = line.split()
                cur = {'t': float(w[2]), 'run': int(w[4]), 'watcher': int(w[6]), 'self': int(w[8]),
                       'tick': int(w[10]), 'procs': {}}
                out.append(cur)
            elif line.startswith('#') or not line.strip():
                continue
            elif cur is not None:
                c = line.rstrip('\n').split('\t')
                if len(c) == 1:
                    continue   # the rest of a command line that held a newline (a logger before the fix)
                if len(c) < 8:
                    raise Refused('%s: a malformed census row: %r' % (path, line[:80]))
                cur['procs'][int(c[0])] = {
                    'ppid': int(c[1]), 'start': int(c[2]),
                    'cpu': int(c[3]) + int(c[4]), 'cum': int(c[3]) + int(c[4]) + int(c[5]) + int(c[6]),
                    'comm': c[7], 'cmd': c[8] if len(c) > 8 else ''}
    if not out:
        raise Refused('%s holds no census block' % path)
    return out


def classify(block):
    """pid -> 'run', 'watcher', 'kernel', 'daemon' or 'foreign'. The first three by ancestry within
    the block; a process outside them is a daemon by its own `comm`, else foreign."""
    procs = block['procs']
    roots = {block['run']: 'run', block['watcher']: 'watcher', block['self']: 'watcher'}
    memo = {}

    def lineage(pid):
        path = []
        p = pid
        found = None
        while True:
            if p in memo:
                found = memo[p]
                break
            if p in roots:
                found = roots[p]
                break
            if p == 2 or (p in procs and procs[p]['ppid'] == 2):
                found = 'kernel'
                break
            if p not in procs or procs[p]['ppid'] <= 0 or p == 1:
                break
            path.append(p)
            p = procs[p]['ppid']
        for q in path:
            memo[q] = found
        if p in procs and p not in memo:
            memo[p] = found
        return found

    out = {}
    for pid, p in procs.items():
        line = lineage(pid)
        if line in ('run', 'watcher', 'kernel'):
            out[pid] = line
        else:
            out[pid] = 'daemon' if p['comm'] in DAEMONS else 'foreign'
    return out


def census(path, window_seconds=None, run_per_hour=None, daemons=None, run_start=None, run_end=None,
           run_pids=None):
    window_seconds = WINDOW_SECONDS if window_seconds is None else window_seconds
    run_per_hour = RUN_PER_HOUR if run_per_hour is None else run_per_hour
    global DAEMONS
    saved = DAEMONS
    if daemons is not None:
        DAEMONS = frozenset(daemons)
    try:
        bs = blocks(path)
        if run_start is not None and run_pids is not None:
            # A restart, or a re-probe under the same name, appends to the earlier run's census: its
            # blocks up to the first game name the earlier process and are not this run's. Dropped
            # before the trim, so a restart's watcher that logs first after the first game is held
            # to the same 120 s as a first launch's (S376's fast check). Blocks after the first game
            # are not dropped: one naming another process is refused below.
            bs = [x for x in bs if x['t'] > run_start or x['run'] in run_pids]
            if not bs:
                raise Refused("%s holds no block logged against the run's process (%s): another run's census, "
                              "the clause cannot be tested" % (path, ' '.join(str(p) for p in sorted(run_pids))))
        if run_start is not None:
            # The watcher is armed at launch, before the stage's checks and its wait for a quiet
            # machine: the run is the census from the last block at or before its first game.
            before = [i for i, x in enumerate(bs) if x['t'] <= run_start]
            if not before and bs[0]['t'] - run_start > MAX_LATE:
                raise Refused('%s starts %.0f s after the run, over %.0f: the clause cannot be tested'
                              % (path, bs[0]['t'] - run_start, MAX_LATE))
            bs = bs[before[-1]:] if before else bs
        # S376 (2026-12-03_claim-F02): the census is this run's and reaches its end, or the clause
        # cannot be tested on it -- a watcher that died while the run played on, or another run's
        # census, read STANDS over what it saw. Every block kept: the last at or before the first
        # game and all after it.
        if run_pids is not None:
            for x in bs:
                if x['run'] not in run_pids:
                    raise Refused("%s: its block at %.0f is logged against process %d, not the run's (%s): "
                                  "another run's census, the clause cannot be tested"
                                  % (path, x['t'], x['run'], ' '.join(str(p) for p in sorted(run_pids))))
        if run_end is not None and run_end - bs[-1]['t'] > MAX_GAP:
            raise Refused("%s ends %.0f s before the run's end, over %.0f: the clause cannot be tested"
                          % (path, run_end - bs[-1]['t'], MAX_GAP))
        tick = bs[0]['tick']
        for a, b in zip(bs, bs[1:]):
            if b['t'] - a['t'] > MAX_GAP:
                raise Refused('%s: a gap of %.0f s between census blocks, over %.0f: the clause cannot be tested'
                              % (path, b['t'] - a['t'], MAX_GAP))
        base = {}       # (pid, start) -> cum at first sight, or 0 for a process that started after the census began
        series = {}     # (pid, start) -> [(t, accrued ticks)]
        names = {}
        credit = {}     # (pid, start) -> ticks of the run's or watcher's processes it reaped
        prev = None     # the last block's own processes and the keys of their roots' parents
        first_t = bs[0]['t']
        for i, b in enumerate(bs):
            kinds = classify(b)
            procs = b['procs']
            keys = {pid: (pid, p['start']) for pid, p in procs.items()}
            if prev is not None:
                # A root (the run's or the watcher's) gone since the last block was reaped by its parent,
                # whose reaped total then holds every own process that vanished with it: credit it back.
                for root, parent in prev['parents'].items():
                    if root not in keys.values() and parent is not None and parent in keys.values():
                        gone = sum(cum for key, cum in prev['own'].items() if key not in keys.values())
                        credit[parent] = credit.get(parent, 0) + gone
            own = {}
            parents = {}
            for pid, p in procs.items():
                key = keys[pid]
                k = kinds[pid]
                if k in ('run', 'watcher'):
                    own[key] = p['cum']
                    if pid in (b['run'], b['watcher']):
                        pk = keys.get(p['ppid'])
                        parents[key] = pk if pk is not None and kinds.get(p['ppid']) == 'foreign' else None
                    continue
                if k != 'foreign':
                    continue
                if key not in base:
                    base[key] = p['cum'] if i == 0 else 0
                names[key] = '%s[%d]' % (p['comm'], pid)
                series.setdefault(key, []).append((b['t'], p['cum'] - base[key] - credit.get(key, 0)))
            prev = {'own': own, 'parents': parents}
        worst_run = (0.0, None)
        worst_win = (0.0, None)
        for key, pts in series.items():
            total = max(v for _, v in pts) / tick
            if total > worst_run[0]:
                worst_run = (total, key)
            j = 0
            for i in range(len(pts)):
                while pts[i][0] - pts[j][0] > WINDOW:
                    j += 1
                lo = min(v for _, v in pts[j:i + 1])
                if pts[0][0] > first_t and pts[0][0] >= pts[i][0] - WINDOW:
                    lo = min(lo, 0)  # it appeared inside the window: its whole accrual is the window's
                inc = (pts[i][1] - lo) / tick
                if inc > worst_win[0]:
                    worst_win = (inc, key)
        return {'blocks': len(bs), 'span': bs[-1]['t'] - bs[0]['t'], 'start': bs[0]['t'], 'end': bs[-1]['t'],
                'runs': sorted({x['run'] for x in bs}),
                'worst_run': (worst_run[0], names.get(worst_run[1])),
                'worst_window': (worst_win[0], names.get(worst_win[1])),
                'window_seconds': window_seconds,
                'run_seconds': (None if run_per_hour is None
                                else run_per_hour * max(1.0, (bs[-1]['t'] - bs[0]['t']) / 3600.0)),
                'series': series, 'names': names, 'tick': tick}
    finally:
        DAEMONS = saved


def verdict(c):
    if c['window_seconds'] is None or c['run_seconds'] is None:
        raise Refused('the thresholds are not fixed in this file: no verdict')
    if c['worst_run'][0] > c['run_seconds']:
        return 'S152-LOAD: VOID %s %.1f over the run (limit %.0f)' % (c['worst_run'][1], c['worst_run'][0], c['run_seconds'])
    if c['worst_window'][0] > c['window_seconds']:
        return 'S152-LOAD: VOID %s %.1f in a window (limit %.0f)' % (c['worst_window'][1], c['worst_window'][0], c['window_seconds'])
    return 'S152-LOAD: STANDS'


def _from(seconds, what):
    return '%.0f s %s %s' % (abs(seconds), 'before' if round(seconds) >= 0 else 'after', what)


def read(args):
    c = census(args.file, run_start=args.run_start, run_end=args.run_end, run_pids=set(args.run_pid))
    print('S152 load census: %s, %d blocks over %.0f s' % (args.file, c['blocks'], c['span']))
    print('  largest foreign accrual over the census: %s %.1f CPU-s (limit %.0f, %.0f an hour)'
          % (c['worst_run'][1], c['worst_run'][0], c['run_seconds'], RUN_PER_HOUR))
    print('  largest foreign accrual in ten minutes:  %s %.1f CPU-s (limit %.0f)'
          % (c['worst_window'][1], c['worst_window'][0], c['window_seconds']))
    if args.detail:
        rows = sorted(((max(v for _, v in pts) / c['tick'], c['names'][k]) for k, pts in c['series'].items()),
                      reverse=True)
        for total, name in [r for r in rows if r[0] >= 0.05][:25]:
            print('    %8.1f  %s' % (total, name))
    print('  covers the run: first block %s, last block %s, every block logged against process %s'
          % (_from(args.run_start - c['start'], 'its first game'), _from(args.run_end - c['end'], 'its end'),
             ' '.join(str(p) for p in c['runs'])))
    v = verdict(c)
    print(v)
    return 0 if v.endswith('STANDS') else 1


# ------------------------------------------------------------------------------- self-test

def self_test():
    failures = []

    def expect(what, got, want):
        ok = got == want
        print('%s  %s: got %r, want %r' % ('ok  ' if ok else 'FAIL', what, got, want))
        if not ok:
            failures.append(what)

    def block(t, procs, run=100, watcher=200, me=201):
        out = ['# S152-CENSUS %.3f run %d watcher %d self %d tick 100\n' % (t, run, watcher, me),
               '# CPU 0 0 0 0 0 0 0 0\n']
        for pid, ppid, start, cpu, cum, comm in procs:
            out.append('%d\t%d\t%d\t%d\t0\t%d\t0\t%s\t%s\n' % (pid, ppid, start, cpu, cum - cpu, comm, comm))
        return ''.join(out)

    with tempfile.TemporaryDirectory() as d:
        def census_file(name, blocks_):
            path = os.path.join(d, name)
            with open(path, 'w') as f:
                f.write(''.join(blocks_))
            return path

        # The run's tree (100 -> 101 fastchess -> 102 engine), the watcher (200 -> 202 sleep), the
        # kernel (2 -> 3), a daemon (300), and foreign: an editor (400) and, from minute 3, a build
        # (500 ninja whose reaped compilers land in its cutime).
        def procs(minute, build=False, second_match=False, setsid=False):
            p = [(1, 0, 1, 50, 50, 'systemd'), (2, 0, 1, 0, 0, 'kthreadd'), (3, 2, 1, 100 * minute, 100 * minute, 'kworker'),
                 (100, 99 if setsid else 1, 10, 1, 1, 'bash'), (101, 100, 11, 6000 * minute, 6000 * minute, 'fastchess'),
                 (102, 101, 12, 3000 * minute, 3000 * minute, 'engine'), (200, 1, 20, 1, 1, 'bash'),
                 (202, 200, 21, 0, 0, 'sleep'), (300, 1, 5, 200 * minute, 200 * minute, 'cosmic-comp'),
                 (400, 1, 6, 1000 + 50 * minute, 1000 + 50 * minute, 'editor')]
            if build and minute >= 3:
                p.append((500, 400, 1000, 10, 10 + 60000 * (minute - 2), 'ninja'))
            if second_match and minute >= 2:
                p.append((600, 1, 2000, 60000 * (minute - 1), 60000 * (minute - 1), 'fastchess'))
            if setsid:
                p.append((99, 1, 9, 0, 0, 'setsid'))   # `nohup setsid -w ...` forked the stage, 100
            return p
        quiet = census_file('quiet', [block(60 * m, procs(m)) for m in range(12)])
        c = census(quiet, window_seconds=120, run_per_hour=600, daemons={'cosmic-comp'})
        expect('quiet: the editor is the worst foreign', c['worst_run'][1], 'editor[400]')
        expect('quiet: editor 11 minutes at 0.5 s a minute', round(c['worst_run'][0], 1), 5.5)
        expect('quiet: STANDS', verdict(c), 'S152-LOAD: STANDS')
        expect('quiet: the run, the watcher, the kernel and the daemon are not foreign; systemd is',
               sorted(c['names'].values()), ['editor[400]', 'systemd[1]'])
        build = census_file('build', [block(60 * m, procs(m, build=True)) for m in range(12)])
        c = census(build, window_seconds=120, run_per_hour=6000, daemons={'cosmic-comp'})
        expect('build: VOID on ninja in a window', verdict(c).startswith('S152-LOAD: VOID ninja[500]'), True)
        second = census_file('second', [block(60 * m, procs(m, second_match=True)) for m in range(12)])
        c = census(second, window_seconds=120, run_per_hour=600, daemons={'cosmic-comp'})
        expect('a second fastchess is foreign and VOID', verdict(c).startswith('S152-LOAD: VOID fastchess[600]'), True)
        # The run's root reaped by systemd at the end: systemd's cutime jumps, credited back.
        end = [block(60 * m, procs(m)) for m in range(5)]
        reaped = [p for p in procs(5) if p[0] not in (100, 101, 102)]
        reaped = [(1, 0, 1, 50, 50 + 9000 * 4 + 1, 'systemd') if p[0] == 1 else p for p in reaped]
        end.append(block(300, reaped))
        c = census(census_file('end', end), window_seconds=120, run_per_hour=600, daemons={'cosmic-comp'})
        expect('the run reaped by systemd is credited', verdict(c), 'S152-LOAD: STANDS')
        # A build before the run's first game (the stage's checks, its wait) is not the run's.
        pre = [block(60 * m, procs(m + 3, build=True)) for m in range(3)] + \
              [block(180 + 60 * m, procs(m)) for m in range(6)]
        c = census(census_file('pre', pre), window_seconds=120, run_per_hour=600, daemons={'cosmic-comp'},
                   run_start=190)
        expect('a load before the first game is not counted', verdict(c), 'S152-LOAD: STANDS')
        expect('a census starting late is refused',
               _refuses(census, quiet, 120, 600, set(), -500.0), True)
        gap = census_file('gap', [block(0, procs(0)), block(400, procs(6))])
        expect('a gap over three minutes is refused', _refuses(census, gap, 120, 600, set()), True)
        expect('no thresholds, no verdict', _refuses(verdict, dict(census(quiet, daemons=set()), window_seconds=None)), True)
        # S376 (2026-12-03_claim-F02): the census is read for one run, from its first game (30) to its
        # end (games.pgn's last write, 1150), every block logged against the PIDs its stage recorded
        # at launch -- the stage, 100, and the `setsid` that forked it, 99, when one did.
        span = [block(60 * m, procs(m)) for m in range(20)]
        cover = census_file('cover', span)
        c = census(cover, window_seconds=120, run_per_hour=600, daemons={'cosmic-comp'},
                   run_start=30, run_end=1150, run_pids={100})
        expect('a census covering the run, logged against its process, stands', verdict(c), 'S152-LOAD: STANDS')
        expect('the same census cut after its first fifteen blocks is refused',
               _refuses(census, census_file('cut', span[:15]), 120, 600, {'cosmic-comp'}, 30, 1150, {100}), True)
        expect('another run\'s census that ended 35 minutes before the launch is refused',
               _refuses(census, census_file('before', [block(-2100, procs(0), run=800)]), 120, 600, {'cosmic-comp'},
                        30, 1150, {100}), True)
        expect('a census covering the span, logged against another process, is refused',
               _refuses(census, cover, 120, 600, {'cosmic-comp'}, 30, 1150, {800}), True)
        forked = census_file('forked', [block(60 * m, procs(m, setsid=True), run=99) for m in range(20)])
        c = census(forked, window_seconds=120, run_per_hour=600, daemons={'cosmic-comp'},
                   run_start=30, run_end=1150, run_pids={100, 99})
        expect('a census logged against the setsid that forked the stage, recorded beside it, stands',
               verdict(c), 'S152-LOAD: STANDS')
        # A void run's census path reused by its restart, whose watcher logged before the first game:
        # the earlier run's blocks end before this run's first game and are not read, so they name
        # another process unrefused.
        reused = census_file('reused', [block(-3000 + 60 * m, procs(m), run=800) for m in range(5)] + span)
        c = census(reused, window_seconds=120, run_per_hour=600, daemons={'cosmic-comp'},
                   run_start=30, run_end=1150, run_pids={100})
        expect('an earlier run\'s blocks before this run\'s first game are not read', verdict(c), 'S152-LOAD: STANDS')
        # The same restart whose watcher logged its first block only after the first game (the fast
        # check of S376, as its reviewer built it): the earlier run's blocks to -100 against 800, the
        # restart's from 70, the first game at 30. The earlier run's are dropped before the trim, so
        # the late-start allowance applies to a restart as to a first launch.
        earlier = [block(-340 + 60 * m, procs(m), run=800) for m in range(5)]
        late = census_file('restart_late', earlier + [block(70 + 60 * m, procs(m)) for m in range(19)])
        expect('a restart whose watcher logs first after the first game stands',
               _read_verdict(late, 30, 1160, {100}), 'S152-LOAD: STANDS')
        expect('read: the same, exit 0',
               _exit(['read', late, '--run-start', '30', '--run-end', '1160', '--run-pid', '100']), 0)
        # What that must not open: the late start is still held to 120 s; another process's block after
        # the first game is still refused, overlapping run or interleaved watcher; and a census with
        # no block of the run's is still refused.
        expect('a restart whose watcher logs first 170 s after the first game is refused',
               _read_verdict(census_file('restart_later', earlier + [block(200 + 60 * m, procs(m)) for m in range(16)]),
                             30, 1150, {100}).startswith('REFUSED'), True)
        expect('another run\'s census overlapping this run, from before its first game to its end, is refused',
               _read_verdict(census_file('overlap', [block(-340 + 60 * m, procs(m), run=800) for m in range(25)]),
                             30, 1150, {100}).startswith('REFUSED'), True)
        mixed = earlier + [block(70 + 60 * m, procs(m), run=800 if m == 9 else 100) for m in range(19)]
        expect('a block of another process among the restart\'s, after the first game, is refused',
               _read_verdict(census_file('interleaved', mixed), 30, 1160, {100}).startswith('REFUSED'), True)
        expect('the earlier run\'s blocks alone, nothing of this run\'s, are refused',
               _read_verdict(census_file('earlier_only', earlier), 30, 1160, {100}).startswith('REFUSED'), True)
        # The command line: the three values are required, and a refusal is the Refused path's.
        expect('read: a covering census of the run stands, exit 0',
               _exit(['read', cover, '--run-start', '30', '--run-end', '1150', '--run-pid', '100']), 0)
        expect('read: another run\'s census prints S152-LOAD: REFUSED, exit 2',
               _exit(['read', cover, '--run-start', '30', '--run-end', '1150', '--run-pid', '800']), 2)
        expect('read: no verdict without the run\'s end and process',
               _exit(['read', cover, '--run-start', '30']), 2)
        expect('read: no verdict without the run\'s first game',
               _exit(['read', cover, '--run-end', '1150', '--run-pid', '100']), 2)
        # The fixed numbers are the ones the step file and S152_load_baseline.txt state.
        expect('the fixed thresholds', (WINDOW_SECONDS, RUN_PER_HOUR), (120.0, 240.0))
        expect('systemd is a daemon, an agent is not', ('systemd' in DAEMONS, 'claude' in DAEMONS), (True, False))
        c = census(quiet)
        expect('the run limit is per hour, one hour at least', c['run_seconds'], 240.0)
    print('%d failure(s)' % len(failures))
    return 1 if failures else 0


def _refuses(function, *arguments):
    try:
        function(*arguments)
    except Refused as e:
        print('      refused: %s' % e)
        return True
    return False


def _read_verdict(path, run_start, run_end, run_pids):
    """The verdict on path under the fixed thresholds and daemons, or 'REFUSED: <why>'."""
    try:
        return verdict(census(path, run_start=run_start, run_end=run_end, run_pids=run_pids))
    except Refused as e:
        print('      refused: %s' % e)
        return 'REFUSED: %s' % e


def _exit(argv):
    """main's status over argv; argparse's refusal of a missing argument is its own exit 2."""
    err = io.StringIO()
    try:
        with contextlib.redirect_stderr(err):
            return main(argv)
    except SystemExit as e:
        print('      argparse: %s' % (err.getvalue().strip().splitlines() or [''])[-1])
        return e.code


def main(argv):
    if argv[:1] == ['--self-test']:
        return self_test()
    p = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    sub = p.add_subparsers(dest='mode', required=True)
    lg = sub.add_parser('log')
    lg.add_argument('--out', required=True)
    lg.add_argument('--run', type=int, required=True)
    lg.add_argument('--watcher', type=int, required=True)
    rd = sub.add_parser('read')
    rd.add_argument('file')
    # The three are required (S376): a census not tied to its run gives no verdict.
    rd.add_argument('--run-start', type=float, required=True,
                    help="the run's first game, epoch seconds (preflight.txt's `launched`): a census starting later is refused")
    rd.add_argument('--run-end', type=float, required=True,
                    help="the run's end, epoch seconds (games.pgn's last write): a census ending earlier is refused")
    rd.add_argument('--run-pid', type=int, action='append', required=True,
                    help="a PID of the run's root as its stage recorded it (preflight.txt's `run pids`), once for "
                         "each: a block logged against another process is refused")
    rd.add_argument('--detail', action='store_true')
    args = p.parse_args(argv)
    try:
        if args.mode == 'log':
            return log(args.out, args.run, args.watcher)
        return read(args)
    except Refused as e:
        print('S152-LOAD: REFUSED %s' % e)
        return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
