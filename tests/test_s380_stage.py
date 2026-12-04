#!/usr/bin/env python3
"""S380: adocs/data/S380_stage.sh's check paths against stub engines (review 1, F9 and the stage's refusals).

    python3 -I tests/test_s380_stage.py [BOOK]

Needs this machine's kind: Linux with /proc, md5sum, nproc answering 12 and uname -r the pinned kernel (the stage
checks both), git, ordo on PATH, and the opening book at /home/max/ws/chesso/books/8moves_v3.pgn (or the path given);
it skips (77) without the book, without /proc or md5sum, on another core count or kernel, or while anything the
stage's orphan check matches is alive.

A planted git repository holds the stage, its scripts and a step file with a method; references.tsv names stub
engines (small Python scripts answering `uci` with an `id name` and the option lines given below); a stub fastchess
on PATH answers the pinned version. Exit 77 (skipped) when the book is not on this machine, or when a real engine or
fastchess is alive: the stage's orphan check would see it, and a match must not be disturbed. Nothing is played.

The option lines below are the installed binaries' own `uci` answers, captured on 2026-12-03 at 16:48 CET in
the coordinator's window, `quit` sent only after `uciok` (rating.sh's identify() form): /home/max/ws/engines/
stash-30.0.bin, fabchess-1.16.bin and weiss-1.1.bin, each answering its references.tsv name.
"""

import os
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SKIP = 77
OPTIONS = {
    'Stash v30.0': 'option name Move Overhead type spin default 100 min 0 max 30000',
    'FabChess v1.16 BMI2': 'option name MoveOverhead type spin default 25 min 0 max 20000',
    'Weiss 1.1': 'option name SyzygyPath type string default <empty>',
}
COPY = ('rating.sh', 'adocs/data/S380_causes.py', 'adocs/data/S380_stage.sh', 'adocs/data/S379_census.py',
        'adocs/data/S379_oracle.py', 'adocs/data/S152_load_census.py', 'adocs/data/S152_gauntlet_reading.py',
        'adocs/data/S267_gauntlet_reading.py', 'adocs/data/S152_select.py', 'tools/error_profile.py',
        'tools/ccrl_rating.py', 'tools/forfeit_report.py', 'adocs/data/S380_probes.tsv',
        'adocs/data/S152_anchor_ratings_2026-11-28.tsv',
        'adocs/data/S375_ccrl_window_2026-11-28.tsv')


def next_second():
    """The stage names its directory by the second it takes its stamp (`date +%Y%m%d_%H%M%S`) and refuses one that
    exists, so two of its runs inside one second collide ("... already exists"): the flake of 2026-12-03's stage pass,
    two E2 checks back to back. Every invocation here starts once the one before has ended, so waiting for the next
    wall-clock second puts its stamp past every earlier one."""
    t = int(time.time())
    while int(time.time()) == t:
        time.sleep(0.02)


def stub(path, name, option):
    """A stub engine; its option line's default can be changed by S380_STUB_DEFAULT without changing its bytes."""
    line = ('        print(%r.replace("default 100 ", "default " + os.environ.get("S380_STUB_DEFAULT", "100") + " "))\n'
            % option) if option else ''
    with open(path, 'w') as fh:
        fh.write('#!/usr/bin/env python3\nimport os, sys\nfor l in sys.stdin:\n'
                 '    if l.strip() == "uci":\n'
                 '        print("id name %s")\n%s        print("uciok", flush=True)\n'
                 '    if l.strip() == "quit":\n        break\n' % (name, line))
    os.chmod(path, 0o755)



STUB_FASTCHESS = r"""#!/usr/bin/env python3
import os, shutil, subprocess, sys, time
a = sys.argv[1:]
if a[:1] == ['--version']:
    print('fastchess alpha 1.8.1 20260720-daa3ea2'); sys.exit(0)
if os.environ.get('S380_STUB_LINGER') and not os.path.exists(os.environ['S380_STUB_LINGER'] + '.done'):
    open(os.environ['S380_STUB_LINGER'] + '.done', 'w').close()
    q = subprocess.Popen([os.environ['S380_STUB_LINGER'], '30'], start_new_session=True)
    open(os.environ['S380_STUB_LINGER'] + '.pid', 'w').write(str(q.pid))
if os.environ.get('S380_STUB_PIDFILE'):
    open(os.environ['S380_STUB_PIDFILE'], 'w').write(str(os.getpid()))
if os.environ.get('S380_STUB_SLEEP'):
    time.sleep(float(os.environ['S380_STUB_SLEEP']))
val = lambda k: [x.split('=', 1)[1] for x in a if x.startswith(k + '=')]
names = val('name')
pgn, log, rounds = val('file')[1], val('file')[2], int(a[a.index('-rounds') + 1])
out, n = [], 0
for opp in names[1:]:
    for r in range(rounds):
        n += 1
        for w, b in ((names[0], opp), (opp, names[0])):
            out.append('[Event "?"]\n[Round "%d"]\n[White "%s"]\n[Black "%s"]\n[Result "1/2-1/2"]\n[PlyCount "6"]\n'
                       '[Termination "normal"]\n[TimeControl "10+0.2"]\n\n1. e4 {book} e5 {book} 2. Nf3 {+0.10/10 0.150s} '
                       'Nc6 {+0.10/10 0.150s} 3. Bb5 {+0.10/10 0.150s} a6 {+0.10/10 0.150s, Draw by 3-fold repetition} '
                       '1/2-1/2\n\n' % (n, w, b))
if os.environ.get('S380_STUB_SHORT'):
    out = out[:-1]                          # one game short (review 3, R5)
open(pgn, 'w').write(''.join(out))
open(log, 'w').write('planted log\n')
"""


def census(path, run_pid, t0, t1, foreign=False, mode=''):
    """Two blocks around a run, the run's own process only, or a foreign process 200 CPU-s heavier (S152's VOID);
    `mode` 'empty' writes nothing, 'truncated' a row cut short (both REFUSED by the reader), 'garbled' a pid that is
    no number (the reader's traceback, no verdict)."""
    if mode == 'empty':
        open(path, 'w').close()
        return
    blocks = []
    for k, t in enumerate((t0 - 1, t1 + 1)):
        rows = ['%d\t1\t100\t10\t0\t0\t0\tbash\tbash stage' % run_pid]
        if foreign:
            rows.append('999999\t1\t50\t%d\t0\t0\t0\tburner\tburner' % (100 + 20000 * k))
        blocks.append('# S152-CENSUS %.3f run %d watcher 424242 self 424243 tick 100\n# CPU 0 0 0 0 0 0 0 0\n%s\n' % (
            t, run_pid, '\n'.join(rows)))
    text = ''.join(blocks)
    if mode == 'truncated':
        text += '12345\t1\t100\n'
    if mode == 'garbled':
        text = text.replace('%d\t1\t100\t10' % run_pid, 'x%d\t1\t100\t10' % run_pid, 1)
    with open(path, 'w') as fh:
        fh.write(text)


def planted_repo(t, book, names):
    root = os.path.join(t, 'root')
    for rel in COPY:
        os.makedirs(os.path.dirname(os.path.join(root, rel)) or root, exist_ok=True)
        shutil.copy(os.path.join(ROOT, rel), os.path.join(root, rel))
    os.makedirs(os.path.join(root, 'books'))
    shutil.copy(book, os.path.join(root, 'books', '8moves_v3.pgn'))
    rows = []
    for name in names:
        path = os.path.join(t, 'eng_' + ''.join(c for c in name if c.isalnum()))
        stub(path, name, OPTIONS.get(name))
        md5 = subprocess.run(['md5sum', path], capture_output=True, text=True).stdout.split()[0]
        rows.append('\t'.join((name, path, name, 'x', 'x', md5)))
    with open(os.path.join(root, 'references.tsv'), 'w') as fh:
        fh.write('\n'.join(rows) + '\n')
    step = os.path.join(root, 'adocs', 'plan_todo', 'S380_planted.md')
    os.makedirs(os.path.dirname(step))
    with open(step, 'w') as fh:
        fh.write('id: S380\naccepts:    a\nexcludes:   e\ntouches:    x\n\n## Method, fixed before any game file is opened\n\nm\n\n'
                 '<!-- S380: end of the method. -->\n')
    with open(os.path.join(root, '.gitignore'), 'w') as fh:
        fh.write('books/\n.tuning/\n.s380-test\n')
    open(os.path.join(root, '.s380-test'), 'w').close()
    bins = os.path.join(t, 'bin')
    os.makedirs(bins)
    with open(os.path.join(bins, 'fastchess'), 'w') as fh:
        fh.write(STUB_FASTCHESS)
    os.chmod(os.path.join(bins, 'fastchess'), 0o755)
    env = dict(os.environ, GIT_AUTHOR_NAME='t', GIT_AUTHOR_EMAIL='t@t', GIT_COMMITTER_NAME='t', GIT_COMMITTER_EMAIL='t@t',
               PATH=bins + os.pathsep + os.environ['PATH'], S380_LOAD_MAX='999')
    for cmd in (['init', '-q'], ['add', '-A'], ['commit', '-q', '-m', 'm']):
        subprocess.run(['git', '-C', root] + cmd, check=True, env=env, capture_output=True)
    sha = subprocess.run(['git', '-C', root, 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
    return root, sha, env


NINE = ('Blunder 7.1.0', 'Leorik 2.1', 'Blunder 8.5.5', 'Nawito-22.07', 'Leorik 2.4', 'Puffin 5.0', 'Weiss 1.1',
        'FabChess v1.16 BMI2', 'Stash v30.0')
SEVEN = ('Inanis 1.5.0', 'Drofa 3.1.0', 'Marvin 3.5.0', 'Altair', 'Counter 3.7', 'Topple 0.7.5', 'Bread Engine 1.6.0')


def run_path(book, fails):
    import signal
    import time as _t

    def check(name, ok, detail=''):
        print('%s  %s%s' % ('ok  ' if ok else 'FAIL', name, '' if ok else ': ' + detail[-300:]))
        if not ok:
            fails.append(name)

    with tempfile.TemporaryDirectory() as t:
        root, sha, env = planted_repo(t, book, NINE + SEVEN)
        stage = os.path.join(root, 'adocs', 'data', 'S380_stage.sh')
        causes = os.path.join(root, 'adocs', 'data', 'S380_causes.py')
        n = [0]

        def launch(args, extra=None, wait=True, where=None):
            """The stage with its output in a <name>.console file, as the sheet runs it; (process, console)."""
            rt, st, en = where or (root, stage, env)
            n[0] += 1
            con = os.path.join(t, 'l%d.console' % n[0])
            fh = open(con, 'w')
            next_second()
            p = subprocess.Popen([st] + args, stdout=fh, stderr=subprocess.STDOUT, env=dict(en, **(extra or {})), cwd=rt,
                                 start_new_session=True)
            if wait:
                p.wait()
            return p, con

        def ledger(unit, rt=None):
            path = os.path.join(rt or root, '.tuning', 's380', 'ledger.tsv')
            return [l.split('\t')[2] for l in open(path).read().splitlines() if l.split('\t')[1] == unit] \
                if os.path.exists(path) else []

        def out_of(con):
            """The OUT of `S380-STAGE-DONE <stage> VOID <unit> <out>` (last word: a unit's name holds spaces) or of
            `... OK|INVALID <out>[; void twice, not played: <units>]` (fourth word)."""
            got = [l.split() for l in open(con).read().splitlines() if l.startswith('S380-STAGE-DONE')]
            return (got[-1][-1] if got[-1][2] == 'VOID' else got[-1][3].rstrip(';')) if got else None

        def plant(out, con, foreign=False, mode=''):
            pre = open(os.path.join(out, 'preflight.txt')).read()
            pid = int(pre.split('run pids    ')[1].split()[0])
            t0 = float(pre.split('launched    ')[1].split()[0])
            t1 = max(os.path.getmtime(os.path.join(dp, f)) for dp, _, fs in os.walk(out) for f in fs if f == 'games.pgn')
            census(con[:-len('.console')] + '.census', pid, t0, t1, foreign, mode)

        def read(stage_name, out, con, where=None):
            rt, st, en = (where or (root, stage, env))[:3]
            return subprocess.run([st, 'read', stage_name, out, con, sha if where is None else where[3]],
                                  capture_output=True, text=True, env=en, cwd=rt)

        def unit_cli(args, rt=None, sh=None, en=None):
            return subprocess.run(['python3', '-I', causes if rt is None else os.path.join(rt, 'adocs', 'data',
                                                                                         'S380_causes.py'),
                                   'unit', '--method', sh or sha] + args, capture_output=True, text=True,
                                  env=en or env, cwd=rt or root)

        # SIGKILL mid-unit: nothing can write the ledger; `abandon` closes it, reading the console the launch recorded.
        p, con = launch(['run', 'e1-nine', sha], {'S380_STUB_SLEEP': '30'}, wait=False)
        for _ in range(300):
            if 'launch' in ledger('e1-nine:Leorik 2.1'):
                break
            _t.sleep(0.1)
        _t.sleep(1.0)
        os.killpg(p.pid, signal.SIGKILL)
        p.wait()
        pend = [l for l in open(os.path.join(root, '.tuning', 's380', 'ledger.tsv')).read().splitlines()
                if '\tlaunch\t' in l][-1].split('\t')[7]
        q = unit_cli(['--unit', 'e1-nine:Leorik 2.1', '--event', 'abandon', '--note', pend])
        check('a killed launch is closed by abandon, from the console its launch recorded',
              q.returncode == 0 and ledger('e1-nine:Leorik 2.1')[-1] == 'abandon', q.stdout + q.stderr)
        # A whole launch: every hub played, none valid; a standing census records them valid.
        p, con = launch(['run', 'e1-nine', sha])
        out = out_of(con)
        check('the launch plays every hub and records each played, none valid',
              out is not None and all(ledger('e1-nine:%s' % h)[-1] == 'played' for h in
                                      ('Leorik 2.1', 'Puffin 5.0', 'Blunder 8.5.5', 'Weiss 1.1', 'FabChess v1.16 BMI2')),
              open(con).read())
        plant(out, con, mode='garbled')
        r_ = read('e1-nine', out, con)
        check('a census the reader gives no verdict on (a traceback) ends the read with an error and no event (F1)',
              r_.returncode != 0 and ledger('e1-nine:Puffin 5.0')[-1] == 'played', r_.stdout + r_.stderr)
        plant(out, con)
        r_ = read('e1-nine', out, con)
        check('a standing census records every played hub valid, and the read goes on to the reader',
              ledger('e1-nine:Puffin 5.0')[-1] == 'valid' and 'S380-READ-PARTIAL' not in r_.stdout, r_.stdout + r_.stderr)
        # A census void: one more launch allowed; a second void drops the unit; the last launch says so.
        p, con = launch(['run', 'e1-seven', sha])
        out = out_of(con)
        plant(out, con, mode='empty')
        r_ = read('e1-seven', out, con)
        q = unit_cli(['--unit', 'e1-seven:Stash v30.0', '--event', 'query'])
        check('an empty census records every played hub void, launchable once more (F1)',
              ledger('e1-seven:Stash v30.0')[-1] == 'void' and 'S380-READ-PARTIAL' in r_.stdout and
              'may be launched' in q.stdout, r_.stdout + r_.stderr + q.stdout)
        p, con = launch(['run', 'e1-seven', sha])
        out = out_of(con)
        plant(out, con, mode='truncated')
        r_ = read('e1-seven', out, con)
        check('a census with a row cut short records every played hub void (F1)',
              ledger('e1-seven:Stash v30.0').count('void') == 2, r_.stdout + r_.stderr)
        p, con = launch(['run', 'e1-seven', sha])
        check('a unit void twice is not launched again, and the stage says so',
              'void twice, not played' in open(con).read() and ledger('e1-seven:Stash v30.0').count('void') == 2,
              open(con).read())
        # A second tree: a process left alive stops the next hub; SIGTERM mid-unit; a short PGN.
        os.makedirs(os.path.join(t, 'two'))
        root2, sha2, env2 = planted_repo(os.path.join(t, 'two'), book, NINE)
        stage2 = os.path.join(root2, 'adocs', 'data', 'S380_stage.sh')
        two = (root2, stage2, env2, sha2)
        linger = os.path.join(t, 'o', 'fastchess')
        os.makedirs(os.path.dirname(linger))
        shutil.copy(shutil.which('sleep'), linger)
        p, con = launch(['run', 'e1-nine', sha2], {'S380_STUB_LINGER': linger}, where=two[:3])
        try:   # the lingering process by its own pid, never by name (a real fastchess could share it)
            os.kill(int(open(linger + '.pid').read()), 9)
        except (OSError, ValueError):
            pass
        check('a process left alive by one hub stops the stage before the next', 'processes are alive' in open(con).read(),
              open(con).read()[-400:])
        out = os.path.join(root2, '.tuning', 's380', sorted(d for d in os.listdir(os.path.join(root2, '.tuning', 's380'))
                                                           if d.startswith('e1-nine_'))[-1])
        r_ = read('e1-nine', out, con, two)
        check('a census never taken (its file absent) records the played hub void (F1)',
              ledger('e1-nine:Leorik 2.1', root2)[-1] == 'void', r_.stdout + r_.stderr)
        pidfile = os.path.join(t, 'stub.pid')
        started = _t.time()
        p, con = launch(['run', 'e1-nine', sha2], {'S380_STUB_SLEEP': '60', 'S380_STUB_PIDFILE': pidfile}, wait=False,
                        where=two[:3])
        for _ in range(300):
            if ledger('e1-nine:Leorik 2.1', root2).count('launch') >= 2 and os.path.exists(pidfile):
                break
            _t.sleep(0.1)
        _t.sleep(1.0)
        hit = _t.time()
        os.killpg(p.pid, signal.SIGTERM)      # the ruled stop: TERM to the stage's process group (review 4)
        p.wait()
        took = _t.time() - hit
        stub_alive = False
        try:
            os.kill(int(open(pidfile).read()), 0)
            stub_alive = True
        except (OSError, ValueError):
            pass
        q = unit_cli(['--unit', 'e1-nine:Leorik 2.1', '--event', 'query'], root2, sha2, env2)
        check('a group TERM ends the stage within seconds (%.1f s), no child left, the unit void from the trap (R2)'
              % took, took < 10 and not stub_alive and ledger('e1-nine:Leorik 2.1', root2)[-1] == 'void',
              open(con).read()[-300:] + q.stdout + q.stderr)
        p, con = launch(['run', 'e1-nine', sha2], {'S380_STUB_SHORT': '1'}, where=two[:3])   # Leorik 2.1 void twice
        check('a short PGN is voided before played, with its reason (R5)',
              ledger('e1-nine:Puffin 5.0', root2)[-2:] == ['launch', 'void'] and 'the games:' in open(con).read(),
              open(con).read()[-400:])
        # A foreign load (the census reader's VOID, abort clause (4)) beside the REFUSED cases above: the hubs left,
        # Puffin 5.0's second launch among them, all played, then all void.
        p, con = launch(['run', 'e1-nine', sha2], where=two[:3])
        out = out_of(con)
        played = out is not None and ledger('e1-nine:Weiss 1.1', root2)[-1] == 'played'
        if played:
            plant(out, con, foreign=True)
        r_ = read('e1-nine', out or t, con, two)
        check('a census of a foreign load (VOID) records every played hub void, Puffin 5.0 now twice (F1)',
              played and 'S152-LOAD: VOID' in r_.stdout and ledger('e1-nine:Weiss 1.1', root2)[-1] == 'void' and
              ledger('e1-nine:Puffin 5.0', root2).count('void') == 2, open(con).read()[-300:] + r_.stdout + r_.stderr)


def main(argv):
    """`checks` (the refusals) or `run` (the run path, review 2, N1); each its own test, each a few CPU-seconds."""
    part = argv[1] if len(argv) > 1 and argv[1] in ('checks', 'run') else 'checks'
    argv = [argv[0]] + [a for a in argv[1:] if a not in ('checks', 'run')]
    book = argv[1] if len(argv) > 1 else '/home/max/ws/chesso/books/8moves_v3.pgn'
    if not os.path.exists(book):
        print('skip: no book at %s' % book)
        return SKIP
    kernel = '7.2.15-76070215-generic'
    if (not os.path.isdir('/proc/self') or shutil.which('md5sum') is None or os.cpu_count() != 12 or
            os.uname().release != kernel):
        print('skip: not this machine (/proc, md5sum, 12 cores, kernel %s): the stage pins them' % kernel)
        return SKIP
    # The stage's own orphan pattern: anything it would refuse on makes every check below read the wrong refusal.
    alive = subprocess.run(['sh', '-c', "ps -eo pid,args | awk '$2 ~ /^\\/home\\/max\\/ws\\/engines\\// || "
                            "$2 ~ /chesso$/ || $2 ~ /\\/chesso-rated\\./ || $2 ~ /chesso-0178dd8-native$/ || "
                            "$2 ~ /(^|\\/)stockfish$/ || $2 ~ /(^|\\/)fastchess$/'"],
                           capture_output=True, text=True).stdout.strip()
    if alive:
        print('skip: a real engine, Stockfish or fastchess is alive; the stage\'s orphan check would refuse first')
        return SKIP
    fails = []
    if part == 'run':
        run_path(book, fails)
        print('%d failure(s)' % len(fails))
        return 1 if fails else 0
    with tempfile.TemporaryDirectory() as t:
        root = os.path.join(t, 'root')
        for rel in COPY:
            os.makedirs(os.path.dirname(os.path.join(root, rel)) or root, exist_ok=True)
            shutil.copy(os.path.join(ROOT, rel), os.path.join(root, rel))
        os.makedirs(os.path.join(root, 'books'))
        shutil.copy(book, os.path.join(root, 'books', '8moves_v3.pgn'))
        bins = os.path.join(t, 'bin')
        os.makedirs(bins)
        rows = []
        for name in ('Stash v30.0', 'FabChess v1.16 BMI2', 'Weiss 1.1', 'Leorik 2.1', 'Leorik 2.4'):
            path = os.path.join(t, 'eng_' + name.split()[0])
            stub(path, name, OPTIONS.get(name))
            md5 = subprocess.run(['md5sum', path], capture_output=True, text=True).stdout.split()[0]
            rows.append('\t'.join((name, path, name, 'x', 'x', md5)))
        with open(os.path.join(root, 'references.tsv'), 'w') as fh:
            fh.write('\n'.join(rows) + '\n')
        with open(os.path.join(bins, 'fastchess'), 'w') as fh:
            fh.write('#!/bin/sh\necho "fastchess alpha 1.8.1 20260720-daa3ea2"\n')
        os.chmod(os.path.join(bins, 'fastchess'), 0o755)
        step = os.path.join(root, 'adocs', 'plan_todo', 'S380_planted.md')
        os.makedirs(os.path.dirname(step))
        with open(step, 'w') as fh:
            fh.write('id: S380\naccepts:    a\nexcludes:   e\ntouches:    x\n\n## Method, fixed before any game file is opened\n\nm\n\n'
                     '<!-- S380: end of the method. -->\n')
        env = dict(os.environ, GIT_AUTHOR_NAME='t', GIT_AUTHOR_EMAIL='t@t', GIT_COMMITTER_NAME='t',
                   GIT_COMMITTER_EMAIL='t@t', PATH=bins + os.pathsep + os.environ['PATH'])
        with open(os.path.join(root, '.gitignore'), 'w') as fh:
            fh.write('books/\n.tuning/\n')
        for cmd in (['init', '-q'], ['add', '-A'], ['commit', '-q', '-m', 'm']):
            subprocess.run(['git', '-C', root] + cmd, check=True, env=env, capture_output=True)
        sha = subprocess.run(['git', '-C', root, 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
        stage = os.path.join(root, 'adocs', 'data', 'S380_stage.sh')

        def check_stage(name, args, want, extra=None):
            next_second()
            p = subprocess.run([stage] + args, capture_output=True, text=True, env=dict(env, **(extra or {})), cwd=root)
            got = (p.stdout + p.stderr).strip().splitlines()
            hit = any(want in l for l in got)
            print('%s  %s%s' % ('ok  ' if hit else 'FAIL', name, '' if hit else ': ' + (got[-1] if got else '')))
            if not hit:
                fails.append(name)

        check_stage('E4 is refused', ['check', 'e4', sha], 'E4 is not admitted')
        check_stage('E2 passes the three option lines and stops at the claim\'s binary (absent here)',
                    ['check', 'e2', sha], "is not the claim's binary")
        check_stage('E2 refuses a binary whose default is not the audit\'s', ['check', 'e2', sha],
                    "has no 'Move Overhead' of type spin, default 100", {'S380_STUB_DEFAULT': '1000'})
        zero = os.path.join(t, 'zero.txt')
        with open(zero, 'w') as fh:
            fh.write('# method %s\nS380-E3-TRIGGER: no\n' % sha)
        check_stage('E3 is refused without the trigger', ['check', 'e3', sha, zero], 'does not read S380-E3-TRIGGER: yes')
        orphan = os.path.join(t, 'o', 'fastchess')
        os.makedirs(os.path.dirname(orphan))
        shutil.copy(shutil.which('sleep'), orphan)   # its own path is argv[0], as a real fastchess's is
        p = subprocess.Popen([orphan, '30'])
        try:
            check_stage('a live fastchess refuses the stage before anything', ['check', 'e1-nine', sha], 'processes of an earlier run are alive')
        finally:
            p.kill()
            p.wait()

    print('%d failure(s)' % len(fails))
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
