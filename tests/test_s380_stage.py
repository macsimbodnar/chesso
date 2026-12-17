#!/usr/bin/env python3
"""S380: adocs/data/S380_stage.sh's check paths against stub engines (review 1, F9 and the stage's refusals).

    python3 -I tests/test_s380_stage.py [checks | run | paths] [BOOK]

`run` and `paths` launch E2 and E3, which need the claim's preserved binary at CLAIM_BIN (they check its sha256 and
ask its `id name`): without it those two launches are skipped, every other check still runs, and the test exits 77
unless one failed (a partial run is never a pass); `paths` is the part of `run` that holds S380's two defects of
2026-12-04, the paths read after `run`'s change of directory (paths_path).

Needs this machine's kind: Linux with /proc, md5sum, nproc answering 12 and uname -r the pinned kernel (the stage
checks both), git, ordo on PATH, and the opening book at /home/max/ws/chesso/books/8moves_v3.pgn (or the path given);
it skips (77) without the book, without /proc or md5sum, on another core count or kernel, or while anything the
stage's orphan check matches is alive. A check whose stage refused on such a process started later, or that comes
after such a refusal, is skipped and names the process (S463); a failure before it still fails the test.

A planted git repository holds the stage, its scripts and a step file with a method; references.tsv names stub
engines (small Python scripts answering `uci` with an `id name` and the option lines given below); a stub fastchess
on PATH answers the pinned version. Exit 77 (skipped) when the book is not on this machine, or when a real engine or
fastchess is alive: the stage's orphan check would see it, and a match must not be disturbed. Nothing is played.

The option lines below are the installed binaries' own `uci` answers, captured on 2026-12-03 at 16:48 CET in
the coordinator's window, `quit` sent only after `uciok` (rating.sh's identify() form): /home/max/ws/engines/
stash-30.0.bin, fabchess-1.16.bin and weiss-1.1.bin, each answering its references.tsv name.
"""

import itertools
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

# The caller's repository stays out (S418): every variable git lists as naming
# a repository is cleared before anything here runs git. DEV_MANUAL.md, "Test".
for _name in subprocess.run(["git", "rev-parse", "--local-env-vars"], check=True,
                            stdout=subprocess.PIPE, text=True).stdout.split():
    os.environ.pop(_name, None)
# And none of the caller's git configuration (S420): no global and no system
# file, for git here and in every program this starts. DEV_MANUAL.md, "Test".
os.environ.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")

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


# The stage's refusal on a live process, `orphans()`'s list in `S380_stage.sh`: "processes of an earlier run are alive;
# end them by PID first: <list>" before anything, "before <stage>:<unit>, processes are alive: <list>" before a unit,
# the list `ps -eo pid,args` lines each ended by ';'.
REFUSED = re.compile(r'^S380-STAGE-FAILED .*?processes (?:of an earlier run )?are alive(?:; end them by PID first)?: '
                     r'(.*)$', re.M)


def skip_foreign(name, t, skipped, text=None):
    """Skips the check `name` when a stage refused on a process this test did not start, and says so (S463).
    main() checks the orphan pattern once, so a process started after it -- another agent's `chesso bench`,
    2026-12-17 -- made a later launch refuse, and the checks after it failed on a cause they did not name. The
    test's own processes run from its directory `t`. `text` is the stage's output; by default every console in `t`,
    since a refusal leaves the later checks of that run on a state it did not make."""
    if text is None:
        text = ''.join(open(os.path.join(t, f)).read() for f in sorted(os.listdir(t)) if f.endswith('.console'))
    seen = list(dict.fromkeys(p.strip() for m in REFUSED.finditer(text) for p in m.group(1).split(';')
                              if p.strip() and not p.split(None, 1)[-1].startswith(t + os.sep)))
    if seen:
        print('skip  %s: the stage refused on a process this test did not start: %s' % (name, '; '.join(seen)))
        skipped.append(name)
    return bool(seen)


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
import json, os, shutil, subprocess, sys, time
a = sys.argv[1:]
if a[:1] == ['--version']:
    print('fastchess alpha 1.8.1 20260720-daa3ea2'); sys.exit(0)
if os.environ.get('S380_STUB_ARGV'):
    open(os.environ['S380_STUB_ARGV'], 'a').write(json.dumps({'cwd': os.getcwd(), 'argv': a}) + '\n')
# Every engine's cmd= must name an executable from the directory fastchess starts in, or fastchess cannot start it:
# S380's second defect of 2026-12-04 handed it `cmd=` empty, and a stub that read only the names played on.
for i, x in enumerate(a):
    if x == '-engine':
        grp = []
        for y in a[i + 1:]:
            if y.startswith('-'):
                break
            grp.append(y)
        cmd = ([y[4:] for y in grp if y.startswith('cmd=')] or [''])[0]
        if not cmd:
            print('Option "-engine" expects key=value pairs, got "cmd="'); sys.exit(1)
        if not (os.path.isfile(cmd) and os.access(cmd, os.X_OK)):
            print('no executable %r from %s' % (cmd, os.getcwd())); sys.exit(1)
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
# How long run_path waits for a launch it does not wait on to reach S380's ledger. 30 s ran out once on a busy
# machine (S351, 2026-12-05); the row took 1.7 to 3.1 s at one-minute loads of 1.1 to 5.6 (S398). 90 s is three
# times the wait that ran out, and two waits that both run out leave the rest of the test inside ctest's 300 s.
LAUNCH_WAIT = 90


def run_path(book, fails, skipped):
    import signal
    import time as _t

    def check(name, ok, detail=''):
        if skip_foreign(name, t, skipped):
            return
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
            if out is None:   # a launch refused before its OUT; the read after it fails by name (S463)
                return
            pre = open(os.path.join(out, 'preflight.txt')).read()
            pid = int(pre.split('run pids    ')[1].split()[0])
            t0 = float(pre.split('launched    ')[1].split()[0])
            t1 = max(os.path.getmtime(os.path.join(dp, f)) for dp, _, fs in os.walk(out) for f in fs if f == 'games.pgn')
            census(con[:-len('.console')] + '.census', pid, t0, t1, foreign, mode)

        def read(stage_name, out, con, where=None, reader=()):
            """The stage's read; `reader` is what the sheet passes on to S380_causes.py after the method sha."""
            rt, st, en = (where or (root, stage, env))[:3]
            return subprocess.run([st, 'read', stage_name, out or t, con, sha if where is None else where[3]] +
                                  list(reader), capture_output=True, text=True, env=en, cwd=rt)

        def unit_cli(args, rt=None, sh=None, en=None):
            return subprocess.run(['python3', '-I', causes if rt is None else os.path.join(rt, 'adocs', 'data',
                                                                                         'S380_causes.py'),
                                   'unit', '--method', sh or sha] + args, capture_output=True, text=True,
                                  env=en or env, cwd=rt or root)

        def reached(what, ready, con):
            """Waits up to LAUNCH_WAIT for a launch not waited on to reach `ready`, and checks that it did (S398):
            a launch that never gets there fails here by name, not in a read further on."""
            start = _t.time()
            while not ready() and _t.time() - start < LAUNCH_WAIT:
                _t.sleep(0.1)
            took, ok = _t.time() - start, ready()
            check('%s within %d s (%.1f s)' % (what, LAUNCH_WAIT, took), ok, open(con).read()[-300:])
            return ok

        # SIGKILL mid-unit: nothing can write the ledger; `abandon` closes it, reading the console the launch recorded.
        p, con = launch(['run', 'e1-nine', sha], {'S380_STUB_SLEEP': '30'}, wait=False)
        killed = reached('the launch to be killed records its launch in S380\'s ledger',
                         lambda: 'launch' in ledger('e1-nine:Leorik 2.1'), con)
        _t.sleep(1.0)
        os.killpg(p.pid, signal.SIGKILL)
        p.wait()
        name = 'a killed launch is closed by abandon, from the console its launch recorded'
        if killed:   # the pending launch is read only once its row is there
            pend = [l for l in open(os.path.join(root, '.tuning', 's380', 'ledger.tsv')).read().splitlines()
                    if '\tlaunch\t' in l][-1].split('\t')[7]
            q = unit_cli(['--unit', 'e1-nine:Leorik 2.1', '--event', 'abandon', '--note', pend])
            check(name, q.returncode == 0 and ledger('e1-nine:Leorik 2.1')[-1] == 'abandon', q.stdout + q.stderr)
        else:
            check(name, False, 'not reached: the launch has no row to abandon')
        # A whole launch: every hub played, none valid; a standing census records them valid.
        p, con = launch(['run', 'e1-nine', sha])
        out = out_of(con)
        check('the launch plays every hub and records each played, none valid',
              out is not None and all(ledger('e1-nine:%s' % h)[-1] == 'played' for h in
                                      ('Leorik 2.1', 'Puffin 5.0', 'Blunder 8.5.5', 'Weiss 1.1', 'FabChess v1.16 BMI2')),
              open(con).read())
        # A launch refused leaves its units no row, so a unit's last row is read as [-1:]: an IndexError there would
        # end the test before any check could say why (S463).
        plant(out, con, mode='garbled')
        r_ = read('e1-nine', out, con)
        check('a census the reader gives no verdict on (a traceback) ends the read with an error and no event (F1)',
              r_.returncode != 0 and ledger('e1-nine:Puffin 5.0')[-1:] == ['played'], r_.stdout + r_.stderr)
        plant(out, con)
        planted_claim = os.path.join(t, 'planted_claim')
        r_ = read('e1-nine', out, con, reader=['--set', 'nine', '--run', 'claim=' + planted_claim,
                                               '--out', os.path.join(t, 'e1_nine.txt')])
        check('a standing census records every played hub valid, and the read goes on to the reader',
              ledger('e1-nine:Puffin 5.0')[-1:] == ['valid'] and 'S380-READ-PARTIAL' not in r_.stdout,
              r_.stdout + r_.stderr)
        # The read's last line hands S380_causes.py the sheet's arguments. On 2026-12-05 it was `exec causes ...`, and
        # `causes` is a shell function, so the verb died there with status 127 at e1-nine, e1-seven and e2. The planted
        # tree holds none of the ten probes, so the reader, reached, writes its intent and refuses on the fixed list.
        rows = [l.split('\t') for l in open(os.path.join(root, '.tuning', 's380', 'ledger.tsv')).read().splitlines()]
        mine = [r for r in rows if r[1] == 'e1 nine']
        check('the read runs the reader with the arguments it was given, and ends on the reader\'s status',
              r_.returncode == 1 and 'S380-E1-FAILED: the probes given are not the fixed list' in r_.stdout and
              'not found' not in r_.stderr and [r[2] for r in mine] == ['opened'] and mine[0][6] == 'planted_claim',
              '%s | ledger %s | status %d' % ((r_.stdout + r_.stderr)[-200:], [r[2:3] + r[6:7] for r in mine], r_.returncode))
        # A census void: one more launch allowed; a second void drops the unit; the last launch says so.
        p, con = launch(['run', 'e1-seven', sha])
        out = out_of(con)
        plant(out, con, mode='empty')
        r_ = read('e1-seven', out, con)
        q = unit_cli(['--unit', 'e1-seven:Stash v30.0', '--event', 'query'])
        check('an empty census records every played hub void, launchable once more (F1)',
              ledger('e1-seven:Stash v30.0')[-1:] == ['void'] and 'S380-READ-PARTIAL' in r_.stdout and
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
        s380 = os.path.join(root2, '.tuning', 's380')   # absent when the stage refused before its OUT (S463)
        runs = sorted(d for d in os.listdir(s380) if d.startswith('e1-nine_')) if os.path.isdir(s380) else []
        out = os.path.join(s380, runs[-1]) if runs else None
        r_ = read('e1-nine', out, con, two)
        check('a census never taken (its file absent) records the played hub void (F1)',
              ledger('e1-nine:Leorik 2.1', root2)[-1:] == ['void'], r_.stdout + r_.stderr)
        pidfile = os.path.join(t, 'stub.pid')
        started = _t.time()
        p, con = launch(['run', 'e1-nine', sha2], {'S380_STUB_SLEEP': '60', 'S380_STUB_PIDFILE': pidfile}, wait=False,
                        where=two[:3])
        # Without its launch row and fastchess the TERM below would meet a stage that had launched nothing, and the
        # check after it pass on the void an earlier read recorded (S398).
        termed = reached('the launch to be stopped records its launch and starts fastchess',
                         lambda: ledger('e1-nine:Leorik 2.1', root2).count('launch') >= 2 and os.path.exists(pidfile),
                         con)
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
              % took, termed and took < 10 and not stub_alive and ledger('e1-nine:Leorik 2.1', root2)[-1] == 'void',
              open(con).read()[-300:] + q.stdout + q.stderr)
        p, con = launch(['run', 'e1-nine', sha2], {'S380_STUB_SHORT': '1'}, where=two[:3])   # Leorik 2.1 void twice
        check('a short PGN is voided before played, with its reason (R5)',
              ledger('e1-nine:Puffin 5.0', root2)[-4:] == ['launch', 'opened', 'done', 'void'] and
              'the games:' in open(con).read(),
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
        # S397: a unit voided once and relaunched after a script it runs was changed and committed. Its first `counts`
        # ran under the old scripts, so without --supersede `counts` refuses once the games are played and the stage
        # records the unit void (S397's known limitation, pinned here as it stands, not fixed); with --supersede the
        # stage passes the reason through to `counts` and the unit is played.
        for k, given in enumerate(([], ['--supersede=planted: relaunched under the changed script'])):
            os.makedirs(os.path.join(t, 'super%d' % k))
            rk, shk, enk = planted_repo(os.path.join(t, 'super%d' % k), book, NINE)
            where = (rk, os.path.join(rk, 'adocs', 'data', 'S380_stage.sh'), enk)
            launch(['run', 'e1-nine', shk], {'S380_STUB_SHORT': '1'}, where=where)   # Leorik 2.1 void once, at counts
            with open(os.path.join(rk, 'adocs', 'data', 'S152_select.py'), 'a') as fh:
                fh.write('\n# a later commit of a script the modes import\n')
            subprocess.run(['git', '-C', rk, 'commit', '-q', '-am', 'script change'], check=True, env=enk,
                           capture_output=True)
            p, con = launch(['run', 'e1-nine', shk] + given, where=where)
            got, said, out = ledger('e1-nine:Leorik 2.1', rk), open(con).read(), out_of(con)
            if not given:
                check('a relaunch under changed scripts is played, then voided at counts without --supersede (S397)',
                      got == ['launch', 'opened', 'done', 'void', 'launch', 'void'] and
                      'was first run under other scripts' in said and out is not None and
                      os.path.isfile(os.path.join(out, 'unit_Leorik_2.1', 'games.pgn')), '%s | %s' % (got, said[-300:]))
            else:
                check('... and with --supersede the stage passes it to counts and the unit is played (S397)',
                      got == ['launch', 'opened', 'done', 'void', 'launch', 'supersede', 'opened', 'done', 'played'] and
                      'S380-STAGE-DONE e1-nine OK' in said, '%s | %s' % (got, said[-300:]))


# The claim's preserved binary (S380 (a)): E2 and E3 refuse any other, by its sha256, and ask it its `id name`. It is
# not in the repository; the planted tree links to it.
CLAIM_BIN = '/home/max/ws/chesso/.tuning/coord/S375/engine/chesso-0178dd8-native'

# O's python as the stage starts it (`$venv_python -I .../S380_causes.py oracle ...`), with no Stockfish: it refuses,
# as the real mode's open() and abspath() would, every path that does not resolve from the directory it starts in.
STUB_ORACLE = r"""#!/usr/bin/env python3
import json, os, sys
a = sys.argv[1:]
bad = []
def need(kind, p):
    if not (os.path.isdir(p) if kind == 'dir' else os.path.isfile(p)):
        bad.append('%s %r' % (kind, p))
need('file', a[1])
for i, x in enumerate(a[:-1]):
    if x == '--run':
        need('dir', a[i + 1].split('=', 1)[1])
    if x == '--record':
        need('file', a[i + 1].split('=', 1)[1])
    if x == '--price':
        need('file', a[i + 1])
    if x == '--out-dir':
        need('dir', a[i + 1])
if '--resume' in a:
    need('file', os.path.join(a[a.index('--out-dir') + 1], 'raw_o_part%s.tsv' % a[a.index('--part') + 1]))
open(os.environ['S380_STUB_ORACLE_LOG'], 'a').write(json.dumps({'cwd': os.getcwd(), 'argv': a, 'bad': bad}) + '\n')
if bad:
    print('FileNotFoundError: from %s: %s' % (os.getcwd(), '; '.join(bad)))
    sys.exit(1)
print('S380-O-DONE (stub)')
"""


def paths_path(book, fails, skipped):
    """S380's two defects of 2026-12-04, one class: `run` changes directory to its OUT (`cd "$out"`) before it plays
    or values, and a path read after that relative to the tree names another file; `check` reads from the tree's root
    and passed both. (1) `run o` with the sheet's relative price file: the oracle could not open it. (2) `run e1-nine`
    read references.tsv relative: every anchor's cmd= reached fastchess empty. Each stage that plays games or values
    positions is run here the way the coordinator's sheet runs it -- from the tree's root, the stage by its relative
    path, the arguments relative as the sheet gives them -- against a stub fastchess that refuses an empty or
    non-executable cmd= as fastchess does, and a stub oracle that refuses a path that does not resolve from where it
    starts. Nothing is played and no Stockfish is started; E2 and E3 ask the claim's binary its `id name`, as their
    check does, and are skipped, named in `skipped`, when it is not on this machine."""
    def check(name, ok, detail=''):
        if skip_foreign(name, t, skipped):
            return
        print('%s  %s%s' % ('ok  ' if ok else 'FAIL', name, '' if ok else ': ' + detail[-400:]))
        if not ok:
            fails.append(name)

    with tempfile.TemporaryDirectory() as t:
        root, sha, env = planted_repo(t, book, NINE + SEVEN)
        # One binary named relative to the tree, as the rule allows: it must reach fastchess absolute.
        refs = os.path.join(root, 'references.tsv')
        rel = os.path.relpath(os.path.join(t, 'eng_Blunder710'), root)
        with open(refs) as fh:
            text = fh.read().replace(os.path.join(t, 'eng_Blunder710'), rel)
        with open(refs, 'w') as fh:
            fh.write(text)
        subprocess.run(['git', '-C', root, 'commit', '-q', '-a', '-m', 'relative'], check=True, env=env,
                       capture_output=True)   # the method commit stays the first: `sha` is still it
        home = os.path.join(t, 'home')   # E2's ~/syzygy (145 WDL names) and O's ~/.venv/chess/bin/python
        os.makedirs(os.path.join(home, 'syzygy'))
        for k in range(145):
            open(os.path.join(home, 'syzygy', 'planted%03d.rtbw' % k), 'w').close()
        venv = os.path.join(home, '.venv', 'chess', 'bin', 'python')
        os.makedirs(os.path.dirname(venv))
        with open(venv, 'w') as fh:
            fh.write(STUB_ORACLE)
        os.chmod(venv, 0o755)
        claim = os.path.join(root, '.tuning', 'coord', 'S375', 'engine', 'chesso-0178dd8-native')
        os.makedirs(os.path.dirname(claim))
        os.symlink(CLAIM_BIN, claim)
        conv = os.path.join(root, 'build', 'tools', 'pgn_to_positions')   # O's check asks only that it is executable
        os.makedirs(os.path.dirname(conv))
        with open(conv, 'w') as fh:
            fh.write('#!/bin/sh\nexit 1\n')
        os.chmod(conv, 0o755)
        with open(os.path.join(root, 'adocs', 'data', 'S380_zero.txt'), 'w') as fh:   # untracked in the planted tree
            fh.write('# method %s\nS380-E3-TRIGGER: yes\n' % sha)
        argv_log, oracle_log = os.path.join(t, 'fastchess.jsonl'), os.path.join(t, 'oracle.jsonl')
        en = dict(env, HOME=home, S380_STUB_ARGV=argv_log, S380_STUB_ORACLE_LOG=oracle_log)
        n = [0]

        def launch(args):
            """The stage by its relative path from the tree's root, its output in a <name>.console file."""
            n[0] += 1
            con = os.path.join(t, 'p%d.console' % n[0])
            next_second()
            with open(con, 'w') as fh:
                subprocess.run([os.path.join('adocs', 'data', 'S380_stage.sh')] + args, stdout=fh,
                               stderr=subprocess.STDOUT, env=en, cwd=root, start_new_session=True)
            return open(con).read()

        def calls(path):
            return [json.loads(l) for l in open(path).read().splitlines()] if os.path.exists(path) else []

        def engines(call):
            """(name, cmd, executable from the call's directory) of each -engine group fastchess was handed."""
            a, got = call['argv'], []
            for i, x in enumerate(a):
                if x == '-engine':
                    grp = list(itertools.takewhile(lambda y: not y.startswith('-'), a[i + 1:]))
                    cmd = ([y[4:] for y in grp if y.startswith('cmd=')] or [''])[0]
                    name = ([y[5:] for y in grp if y.startswith('name=')] or ['?'])[0]
                    p = os.path.join(call['cwd'], cmd)
                    got.append((name, cmd, bool(cmd) and os.path.isfile(p) and os.access(p, os.X_OK)))
            return got

        # (2): every stage that plays games, each engine's cmd= an executable in every fastchess run it starts.
        for st, extra, sizes in (('e1-nine', [], [4, 4, 3, 3, 2]), ('e1-seven', [], [8, 8, 8]), ('e2', [], [7]),
                                 ('e3', ['adocs/data/S380_zero.txt'], [3])):
            if st in ('e2', 'e3') and not os.access(CLAIM_BIN, os.X_OK):
                print('skip  run %s from the root: no claim binary at %s (its check asks its sha256 and id name)'
                      % (st, CLAIM_BIN))
                skipped.append('run %s' % st)
                continue
            before = len(calls(argv_log))
            got = launch(['run', st, sha] + extra)
            mine = calls(argv_log)[before:]
            eng = [engines(c) for c in mine]
            empty = [(nm, cmd) for e in eng for nm, cmd, ok in e if not ok]
            check('run %s from the root hands fastchess an executable cmd= for every engine (%s), and ends OK '
                  '(2026-12-04, defect 2)' % (st, ' + '.join(str(s) for s in sizes)),
                  'S380-STAGE-DONE %s OK' % st in got and [len(e) for e in eng] == sizes and not empty,
                  '%s | engines a run %s, not executable %s' % (got[-250:], [len(e) for e in eng], empty[:3]))

        # (1): O, with the sheet's relative price file; O's calibration with relative runs and a record; O resumed
        # from an earlier OUT named relative.
        price = os.path.join('.tuning', 's380', 'o-calibrate_planted', 'o_price.tsv')
        os.makedirs(os.path.join(root, os.path.dirname(price)))
        with open(os.path.join(root, price), 'w') as fh:
            fh.write('# method %s\npart\tclaim\t0.01 h\t10 positions\n' % sha)
        os.makedirs(os.path.join(root, '.tuning', 'planted_claim'))
        with open(os.path.join(root, '.tuning', 'planted_reading.txt'), 'w') as fh:
            fh.write('planted\n')
        prev = os.path.join('.tuning', 's380', 'o_planted_prev')
        os.makedirs(os.path.join(root, prev))
        with open(os.path.join(root, prev, 'preflight.txt'), 'w') as fh:
            fh.write('method      %s\n' % sha)
        with open(os.path.join(root, prev, 'raw_o_part1.tsv'), 'w') as fh:
            fh.write('# planted\nkey\tv\tstm\n')
        claim_abs = os.path.join(root, '.tuning', 'planted_claim')
        for st, args, what in (
                ('o', ['--run claim=%s' % claim_abs, price, '1'], 'the sheet\'s relative price file'),
                ('o-calibrate', ['--run claim=.tuning/planted_claim --record claim=.tuning/planted_reading.txt'],
                 'relative runs and a relative record'),
                ('o', ['--run claim=.tuning/planted_claim', price, '1', prev], 'an earlier OUT named relative')):
            before = len(calls(oracle_log))
            got = launch(['run', st, sha] + args)
            mine = calls(oracle_log)[before:]
            check('run %s from the root with %s hands the oracle paths that resolve from its directory, and ends OK '
                  '(2026-12-04, defect 1)' % (st, what),
                  'S380-STAGE-DONE %s OK' % st in got and len(mine) == 1 and not mine[0]['bad'],
                  '%s | refused by the oracle %s' % (got[-250:], [c['bad'] for c in mine]))

    # The guard: an engine whose cmd= names no executable when its unit comes fails the stage before that unit's
    # launch is recorded, so a path gone wrong spends no void. Puffin 5.0 plays only in e1-nine's second hub; its stub
    # is taken away while the first hub's fastchess runs.
    with tempfile.TemporaryDirectory() as t:
        root, sha, env = planted_repo(t, book, NINE)
        led = os.path.join(root, '.tuning', 's380', 'ledger.tsv')
        con = os.path.join(t, 'g.console')
        next_second()
        with open(con, 'w') as fh:
            p = subprocess.Popen([os.path.join('adocs', 'data', 'S380_stage.sh'), 'run', 'e1-nine', sha], stdout=fh,
                                 stderr=subprocess.STDOUT, env=dict(env, S380_STUB_SLEEP='3'), cwd=root,
                                 start_new_session=True)
            for _ in range(300):
                if os.path.exists(led) and '\te1-nine:Leorik 2.1\tlaunch\t' in open(led).read():
                    break
                time.sleep(0.1)
            os.remove(os.path.join(t, 'eng_Puffin50'))
            p.wait()
        rows = [l.split('\t') for l in open(led).read().splitlines()] if os.path.exists(led) else []
        got = open(con).read()
        check('an engine with no executable at its unit fails the stage before the launch is recorded (no void spent)',
              'names no executable; nothing is launched' in got and
              [r[2] for r in rows if r[1] == 'e1-nine:Puffin 5.0'] == [] and
              [r[2] for r in rows if r[1] == 'e1-nine:Leorik 2.1'] == ['launch', 'opened', 'done', 'played'],
              '%s | ledger %s' % (got[-250:], [(r[1], r[2]) for r in rows]))


def main(argv):
    """`checks` (the refusals), `run` (the run path, review 2, N1, and the paths after `run`'s change of directory),
    or `paths` (those alone: S380's two defects of 2026-12-04); each a few CPU-seconds."""
    part = argv[1] if len(argv) > 1 and argv[1] in ('checks', 'run', 'paths') else 'checks'
    argv = [argv[0]] + [a for a in argv[1:] if a not in ('checks', 'run', 'paths')]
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
    fails, skipped = [], []
    if part in ('run', 'paths'):
        # skipped: the checks that need the claim's binary, and those a foreign process stopped (S463)
        paths_path(book, fails, skipped)
        if part == 'run':
            run_path(book, fails, skipped)
        print('%d failure(s)%s' % (len(fails), '; skipped: %s' % ', '.join(skipped) if skipped else ''))
        return 1 if fails else SKIP if skipped else 0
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
            if skip_foreign(name, t, skipped, p.stdout + p.stderr):
                return
            got = (p.stdout + p.stderr).strip().splitlines()
            hit = any(want in l for l in got)
            print('%s  %s%s' % ('ok  ' if hit else 'FAIL', name, '' if hit else ': ' + (got[-1] if got else '')))
            if not hit:
                fails.append(name)

        check_stage('E4 is refused', ['check', 'e4', sha], 'E4 is not admitted')
        # The header's usage line for `read` names the arguments the verb takes and no other: it kept a `<census>`
        # argument after the census path became the launch's own (review 4, R4), and the sheet is written from it.
        next_second()
        p = subprocess.run([stage, 'read', 'e1-nine'], capture_output=True, text=True, env=env, cwd=root)
        said = [l for l in (p.stdout + p.stderr).splitlines() if 'usage:' in l and ' read ' in l]
        takes = re.findall(r'<[^>]+>', said[0].split(' read ', 1)[1].split(' [')[0]) if said else None
        doc = [l for l in open(stage).read().splitlines() if l.startswith('#   adocs/data/S380_stage.sh read ')]
        names = re.findall(r'<[^>]+>', doc[0].split(' read ', 1)[1].split(' [')[0]) if doc else None
        hit = takes is not None and names == takes
        print('%s  %s%s' % ('ok  ' if hit else 'FAIL', 'the header\'s usage of read names the arguments the verb takes',
                            '' if hit else ': header %s, verb %s' % (names, takes)))
        if not hit:
            fails.append('read usage')
        check_stage('E2 passes the three option lines and stops at the claim\'s binary (absent here)',
                    ['check', 'e2', sha], "is not the claim's binary")
        check_stage('E2 refuses a binary whose default is not the audit\'s', ['check', 'e2', sha],
                    "has no 'Move Overhead' of type spin, default 100", {'S380_STUB_DEFAULT': '1000'})
        zero = os.path.join(t, 'zero.txt')
        with open(zero, 'w') as fh:
            fh.write('# method %s\nS380-E3-TRIGGER: no\n' % sha)
        check_stage('E3 is refused without the trigger', ['check', 'e3', sha, zero], 'does not read S380-E3-TRIGGER: yes')
        # PATHS (2026-12-05): O's runs are --run/--record pairs, each path made absolute against the root, so a word
        # that is neither is refused; and what `run` will hand the oracle is seen by `check`, so a run directory that
        # does not exist is refused there, not an hour into the stage.
        check_stage('O refuses a word of its runs that is not a --run or --record pair',
                    ['check', 'o-calibrate', sha, '--run claim=%s --workers 3' % t], "O's runs are '--run TAG=DIR'")
        home = os.path.join(t, 'home')
        os.makedirs(os.path.join(home, '.venv', 'chess', 'bin'))
        os.symlink(sys.executable, os.path.join(home, '.venv', 'chess', 'bin', 'python'))
        os.makedirs(os.path.join(root, 'build', 'tools'))
        with open(os.path.join(root, 'build', 'tools', 'pgn_to_positions'), 'w') as fh:
            fh.write('#!/bin/sh\nexit 1\n')
        os.chmod(os.path.join(root, 'build', 'tools', 'pgn_to_positions'), 0o755)
        check_stage('O\'s check refuses a run directory that does not exist, relative to the root',
                    ['check', 'o-calibrate', sha, '--run claim=.tuning/no_such_run'],
                    "O's run %s/.tuning/no_such_run is not a directory" % root, {'HOME': home})
        orphan = os.path.join(t, 'o', 'fastchess')
        os.makedirs(os.path.dirname(orphan))
        shutil.copy(shutil.which('sleep'), orphan)   # its own path is argv[0], as a real fastchess's is
        p = subprocess.Popen([orphan, '30'])
        try:
            check_stage('a live fastchess refuses the stage before anything', ['check', 'e1-nine', sha], 'processes of an earlier run are alive')
        finally:
            p.kill()
            p.wait()

    print('%d failure(s)%s' % (len(fails), '; skipped: %s' % ', '.join(skipped) if skipped else ''))
    return 1 if fails else SKIP if skipped else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
