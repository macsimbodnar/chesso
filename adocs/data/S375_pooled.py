#!/usr/bin/env python3
"""S375: the nine anchors of S152's claim and the admitted new ones, read together at one control.

    python3 -I adocs/data/S375_pooled.py gates --ref BIN --new BIN --old-sha SHA --new-sha SHA
    python3 -I adocs/data/S375_pooled.py ready30 --ext10 OUT
    python3 -I adocs/data/S375_pooled.py combine --claim-dir DIR --claim-manifest TSV --ext-dir OUT
                                                 --ext-manifest TSV --page HTML --out DIR [--drop NAME]...
    python3 -I adocs/data/S375_pooled.py read --pooled DIR --claim-dir DIR --tc TC
    python3 -I adocs/data/S375_pooled.py verdict --r10 FILE [--r30 FILE]
    python3 -I adocs/data/S375_pooled.py smoke-split --claim-dir DIR --claim-manifest TSV [--n-ext 3] --out DIR
    python3 -I adocs/data/S375_pooled.py --self-test

Written 2026-12-02 for S375 while S152's second control held the machine; nothing here was run
against a real run that night. `S375_reading.sh` calls every mode; each refuses by printing
`REFUSED: <why>` on stderr and exiting 1.

THE BAR (the owner, 2026-12-02: "Interval above 3000 at both time controls"). At each control R is
the plain mean of the per-anchor solves over S152's nine and the admitted new anchors and h =
t(0.975, n-1) s / sqrt(n) over the n solves (DEC-369 (1)); **certain at that control if and only
if R - h >= 3000.** The verdict is certain only when both 10+0.2 and 30+0.6 read yes; a no at
10+0.2 is the verdict at once, and 30+0.6 is not played. DEC-258 (1)'s claim is S152's: this tool
does not read it again.

THE MODES.
  gates    S375's fourth sameness gate: the binary rebuilt at the day's HEAD against the preserved
           copy of the claim's (`.tuning/coord/S375/engine/chesso-0178dd8-native`). Same length;
           every differing byte inside an occurrence of the old seven-character sha in the reference
           (where the new binary must hold the new sha) or inside the NT_GNU_BUILD_ID descriptor,
           located from the ELF section headers. Anything else refuses. `S375-GATE4-OK` last.
  ready30  the 30+0.6 extension may start only after a valid 10+0.2 pooled reading that printed its
           pass line: S375_VALID.txt, a census that stands, a 10+0.2 report, and S375_POOLED.txt
           ending `S375-CERTAIN-AT 10+0.2: yes`.
  combine  one PGN of the claim's games and the extension's, the extension's candidate renamed to
           the claim's -- **only when the run's `S375_gates.txt` ends `S375-GATES-OK` naming that
           very candidate and the run's pinned binary** -- then the sweep `rating.sh` issues
           (`ordo -q -p <pgn> -o ordo_anchored_<i>.txt -a <list rating> -A <anchor> -s 1000 -F 95
           -n 12 -W -D`, one per anchor) over all n anchors on the claim's own page, into a
           directory in `rating.sh`'s layout (report.txt, anchors.tsv, ordo_anchored_<i>.txt,
           games.pgn, ccrl_list.html, manifest_pooled.tsv). Refused before any ordo: a census that
           does not stand on either side; a pairing of either run that does not hold exactly
           2 x rounds games; a name in either PGN that is neither that run's candidate nor a row
           of that run's manifest; a run whose opponents are not its manifest's rows; manifests that
           share a row; the two runs at different controls, rounds, Hash or concurrency; drops other
           than S152's void-anchor rule allows (one or two extension anchors, exactly the engines
           `forfeit_report.py` put over the rate, nothing else breached).
  read     the pooled directory through S267's reader (imported, not edited: every cross-check of
           ordo's tables against each other and against the PGN) and S152's (the count of every
           pairing against the pooled manifest, the random-effects interval); R, h, n, the spread,
           the sd, the near-mark mean; S152's recorded solves for the claim's anchors beside the
           pooled ones with each difference (the coordinator's ruling: they qualify and decide
           nothing). Its last line, for a watcher's grep:
             S375-CERTAIN-AT <tc>: yes|no  R <R> - h <h> = <R-h> against 3000, n <n>
  verdict  S375-VERDICT: certain|not certain on this engine, from the readings' last lines.
  smoke-split  a smoke, never a reading: one real run's games split into a claim side and an
           extension side of its last anchors, the census verdicts, pins and gates file placed by
           hand and every file saying so. `combine` and `read` over it must give back the run's own
           solves, each difference from S152's recorded solve 0.0: the sweep is rating.sh's.

S267's t table stops at 12 degrees of freedom and a pooled reading reaches 20 or more; the missing
quantiles are added to the imported module in memory (the standard two-sided 95 % values), the
tabled ones untouched. No chess judgement: it counts games and does arithmetic on ordo's solves.
Stdlib only.
"""

import argparse
import hashlib
import importlib.util
import math
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


S152 = _load('S152_gauntlet_reading', os.path.join(HERE, 'S152_gauntlet_reading.py'))
S267 = S152.S267
SELECT = S152.SELECT
CCRL = _load('ccrl_rating', os.path.join(HERE, '..', '..', 'tools', 'ccrl_rating.py'))
Refused = S267.Refused

# Two-sided 95 % quantiles of Student's t past S267's table (which ends at 12), the standard values.
for _df, _t in {13: 2.1604, 14: 2.1448, 15: 2.1314, 16: 2.1199, 17: 2.1098, 18: 2.1009, 19: 2.0930,
                20: 2.0860, 21: 2.0796, 22: 2.0739, 23: 2.0687, 24: 2.0639, 25: 2.0595, 26: 2.0555,
                27: 2.0518, 28: 2.0484, 29: 2.0452, 30: 2.0423}.items():
    S267.T975.setdefault(_df, _t)

MARK = 3000.0
CLAIM_SHA = '0178dd8'
CLAIM_NAME = 'chesso-' + CLAIM_SHA
CONTROLS = ('10+0.2', '30+0.6')
STANDS = 'S152-LOAD: STANDS'
CERTAIN = re.compile(r'^S375-CERTAIN-AT (?P<tc>\S+): (?P<yes>yes|no)  ')
GATES_OK = re.compile(r'^S375-GATES-OK (?P<name>chesso-[0-9a-f]{7,40}) (?P<sha256>[0-9a-f]{64})$')
PGN_NAME = re.compile(r'^pgn name    (\S+)$', re.M)
BOOK_LINE = re.compile(r'^book        (\S+)$', re.M)
FORFEIT_OVER = re.compile(r'^FORFEIT-RATE-EXCEEDED: (.+)$', re.M)
UNEXPECTED = re.compile(r'^terminations outside normal/adjudication/time forfeit\s+(\d+)$', re.M)
BROKEN = re.compile(r'^log lines matching disconnect, stall, illegal move or crash\s+(\d+)$', re.M)


def text_of(path):
    try:
        with open(path, encoding='utf-8', errors='replace') as f:
            return f.read()
    except OSError:
        raise Refused('cannot read %s' % path)


def last_line(path):
    try:
        lines = text_of(path).strip().splitlines()
    except Refused:
        return None
    return lines[-1] if lines else None


# ------------------------------------------------------------------------------- gate 4

def build_id_span(data):
    """(offset, length) of the NT_GNU_BUILD_ID descriptor, from the ELF64 section headers."""
    if data[:4] != b'\x7fELF' or data[4] != 2 or data[5] != 1:
        raise Refused('not a little-endian ELF64 file')
    shoff, = struct.unpack_from('<Q', data, 0x28)
    shentsize, shnum, shstrndx = struct.unpack_from('<HHH', data, 0x3A)
    if shentsize != 64 or shoff + shnum * 64 > len(data) or shstrndx >= shnum:
        raise Refused('the ELF section header table is not where its header says')

    def section(i):
        name, _type, _flags, _addr, off, size = struct.unpack_from('<IIQQQQ', data, shoff + i * 64)
        return name, off, size
    _, str_off, str_size = section(shstrndx)
    for i in range(shnum):
        name, off, size = section(i)
        end = data.find(b'\0', str_off + name)
        if data[str_off + name:end] == b'.note.gnu.build-id':
            namesz, descsz, kind = struct.unpack_from('<III', data, off)
            if kind != 3 or data[off + 12:off + 12 + namesz] != b'GNU\0':
                raise Refused('.note.gnu.build-id is not an NT_GNU_BUILD_ID note')
            desc = off + 12 + ((namesz + 3) & ~3)
            if desc + descsz > off + size:
                raise Refused('the build-id descriptor runs past its section')
            return desc, descsz
    raise Refused('no .note.gnu.build-id section')


def gate4(ref, new, old_sha, new_sha):
    """The differing bytes of two builds, every one inside the stamp's sha or the build id."""
    if len(old_sha) != len(new_sha):
        raise Refused('the stamps are %s and %s, of different lengths: the layout moves' % (old_sha, new_sha))
    if len(ref) != len(new):
        raise Refused('the binaries are %d and %d bytes, not the same length' % (len(ref), len(new)))
    old_b, new_b = old_sha.encode(), new_sha.encode()
    allowed = []
    at = ref.find(old_b)
    while at != -1:
        allowed.append((at, at + len(old_b)))
        at = ref.find(old_b, at + 1)
    if not allowed:
        raise Refused('the reference binary holds no %s: it is not the claim\'s build' % old_sha)
    for a, b in allowed:
        if new[a:b] != new_b:
            raise Refused('at offset %d the new binary holds %r, not its stamp %s' % (a, new[a:b], new_sha))
    bid = build_id_span(ref)
    if build_id_span(new) != bid:
        raise Refused('the build-id descriptor is not at the same place in both binaries')
    allowed.append((bid[0], bid[0] + bid[1]))
    stray = []
    differing = 0
    block = 65536
    for start in range(0, len(ref), block):
        if ref[start:start + block] == new[start:start + block]:
            continue
        for i in range(start, min(start + block, len(ref))):
            if ref[i] != new[i]:
                differing += 1
                if not any(a <= i < b for a, b in allowed):
                    stray.append(i)
    if stray:
        raise Refused('%d byte(s) differ outside the stamp and the build id, the first at offset %d'
                      % (len(stray), stray[0]))
    return differing, len(allowed) - 1


def cmd_gates(args):
    with open(args.ref, 'rb') as f:
        ref = f.read()
    with open(args.new, 'rb') as f:
        new = f.read()
    differing, stamps = gate4(ref, new, args.old_sha, args.new_sha)
    print('gate 4      %s (sha256 %s) against %s (sha256 %s)' % (
        args.new, hashlib.sha256(new).hexdigest(), args.ref, hashlib.sha256(ref).hexdigest()))
    print('            %d byte(s) differ, all inside %d stamp occurrence(s) of %s -> %s and the build id'
          % (differing, stamps, args.old_sha, args.new_sha))
    print('S375-GATE4-OK')
    return 0


# ------------------------------------------------------------------------------- ready30

def ready30(ext10):
    valid = last_line(os.path.join(ext10, 'S375_VALID.txt'))
    if not valid or not valid.startswith('S375-VALID '):
        raise Refused('%s has no S375_VALID.txt: the 10+0.2 extension was not read valid' % ext10)
    if last_line(os.path.join(ext10, 'S375_LOAD.txt')) != STANDS:
        raise Refused("%s's census does not stand" % ext10)
    if not S152.TC_LINE.search(text_of(os.path.join(ext10, 'report.txt'))) or \
            S152.control(os.path.join(ext10, 'report.txt')) != '10+0.2':
        raise Refused('%s is not a 10+0.2 run' % ext10)
    line = last_line(os.path.join(ext10, 'S375_POOLED.txt'))
    m = CERTAIN.match(line or '')
    if not m or m['tc'] != '10+0.2':
        raise Refused('%s/S375_POOLED.txt does not end with the 10+0.2 pass line' % ext10)
    if m['yes'] != 'yes':
        raise Refused('the 10+0.2 pooled reading is not certain: 30+0.6 is not played (S375, (b))')
    return line


def cmd_ready30(args):
    line = ready30(args.ext10)
    print('S375-READY30 %s: %s' % (args.ext10, line))
    return 0


# ------------------------------------------------------------------------------- combine

def manifest_rows(path):
    """uci name, list name, and the whole row, for each data row of a manifest."""
    out = []
    for line in text_of(path).splitlines():
        if not line.strip() or line.startswith('#'):
            continue
        c = line.split('\t')
        if len(c) < 3:
            raise Refused('%s: a row with fewer than three cells: %r' % (path, line))
        out.append((c[0], c[2], line))
    if not out:
        raise Refused('%s names no engine' % path)
    return out


def split_games(path):
    """Each game of a PGN as (lines, white, black), split where its [Event tag begins."""
    games, cur, stray = [], None, 0
    for line in text_of(path).splitlines(keepends=True):
        if line.startswith('[Event '):
            if cur is not None:
                games.append(cur)
            cur = [line]
        elif cur is None:
            if line.strip():
                stray += 1
        else:
            cur.append(line)
    if cur is not None:
        games.append(cur)
    if stray:
        raise Refused('%s has %d line(s) before its first game' % (path, stray))
    out = []
    for g in games:
        w = [l[8:-3] for l in g if l.startswith('[White "') and l.endswith('"]\n')]
        b = [l[8:-3] for l in g if l.startswith('[Black "') and l.endswith('"]\n')]
        if len(w) != 1 or len(b) != 1:
            raise Refused('%s holds a game without one White and one Black tag' % path)
        out.append((g, w[0], b[0]))
    return out


def side(dirpath, manifest, candidate, role, drops=()):
    """One run's facts, checked against its manifest: kept games, names, rounds, tc line."""
    report_path = os.path.join(dirpath, 'report.txt')
    report = text_of(report_path)
    played = report
    left = []
    hand = S152.BY_HAND_LINE.search(report)
    if hand:
        run = S152.RUN_LINE.search(report)
        if not run:
            raise Refused('%s is a hand solve without a "run" line' % report_path)
        played = text_of(os.path.join(run.group(1).strip(), 'report.txt'))
        left = hand.group(1).split(' ')
    rows = manifest_rows(manifest)
    names = [r[0] for r in rows]
    rounds_m = S152.ROUNDS_LINE.search(report)
    tc_m = S152.TC_LINE.search(played)
    if not rounds_m or not tc_m:
        raise Refused('%s has no rounds or tc line' % report_path)
    rounds = int(rounds_m.group(1))
    pgn_name = PGN_NAME.search(played)
    if not pgn_name or pgn_name.group(1) != candidate:
        raise Refused('the %s run names its candidate %s, expected %s'
                      % (role, pgn_name.group(1) if pgn_name else '(no pgn name line)', candidate))
    keep = [n for n in names if n not in left and n not in drops]
    games = split_games(os.path.join(dirpath, 'games.pgn'))
    count = {}
    kept_games = []
    for g, w, b in games:
        if (w == candidate) == (b == candidate):
            raise Refused('the %s PGN holds a game of %s against %s: not one %s game' % (role, w, b, candidate))
        opp = b if w == candidate else w
        count[opp] = count.get(opp, 0) + 1
        if opp in keep:
            kept_games.append(g)
    return {'report': report, 'played': played, 'rows': rows, 'names': names, 'keep': keep,
            'rounds': rounds, 'tc_line': tc_m.group(0), 'count': count, 'games': kept_games,
            'book': BOOK_LINE.search(played).group(1) if BOOK_LINE.search(played) else None,
            'left': left}


def check_drops(ext_dir, ext, drops):
    """S152's void-anchor rule over the extension run alone."""
    invalid = 'RATING-RUN-INVALID' in ext['report']
    if not drops:
        if invalid:
            raise Refused('the extension run is RATING-RUN-INVALID and no anchor is dropped: void')
        return
    if not invalid:
        raise Refused('anchors dropped from a run rating.sh did not void: %s' % ', '.join(drops))
    if len(drops) > 2 or len(set(drops)) != len(drops):
        raise Refused('%d anchors dropped; at most two, each once' % len(drops))
    for d in drops:
        if d not in ext['names']:
            raise Refused('%s is dropped and is not an extension anchor' % d)
    over = FORFEIT_OVER.search(text_of(os.path.join(ext_dir, 'forfeits.txt')))
    if not over or sorted(over.group(1).split(', ')) != sorted(drops):
        raise Refused('the engines over the rate are %r, not the ones dropped %r'
                      % (over.group(1) if over else None, list(drops)))
    for pat in (UNEXPECTED, BROKEN):
        m = pat.search(ext['report'])
        if not m or int(m.group(1)) != 0:
            raise Refused('the extension run breached more than a forfeit rate: %s' % (m.group(0) if m else pat.pattern))


def gates_name(ext_dir):
    """The candidate the gates passed for, and the binary they passed: S375_gates.txt's last line."""
    line = last_line(os.path.join(ext_dir, 'S375_gates.txt'))
    m = GATES_OK.match(line or '')
    if not m:
        raise Refused('%s/S375_gates.txt does not end S375-GATES-OK: no rename before the four gates pass'
                      % ext_dir)
    pins = text_of(os.path.join(ext_dir, 'pins.env'))
    if 'cand_sha256=%s' % m['sha256'] not in pins.split('\n'):
        raise Refused('the gates passed binary %s, and the run was pinned to another' % m['sha256'])
    return m['name']


def run_ordo(pgn, out, rating, anchor, concurrency):
    subprocess.run(['ordo', '-q', '-p', pgn, '-o', out, '-a', str(rating), '-A', anchor, '-s', '1000',
                    '-F', '95', '-n', str(concurrency), '-W', '-D'], check=True)


def combine(claim_dir, claim_manifest, ext_dir, ext_manifest, page, out, drops=(), ordo=run_ordo):
    for d, role in ((claim_dir, 'claim'), (ext_dir, 'extension')):
        load = 'S152_LOAD.txt' if role == 'claim' else 'S375_LOAD.txt'
        if last_line(os.path.join(d, load)) != STANDS:
            raise Refused('the %s run %s: %s does not end %s' % (role, d, load, STANDS))
    new_name = gates_name(ext_dir)
    claim = side(claim_dir, claim_manifest, CLAIM_NAME, 'claim')
    ext = side(ext_dir, ext_manifest, new_name, 'extension', drops)
    check_drops(ext_dir, ext, list(drops))
    shared = set(claim['names']) & set(ext['names'])
    if shared:
        raise Refused('the two manifests share %s' % ', '.join(sorted(shared)))
    for s, role in ((claim, 'claim'), (ext, 'extension')):
        opp = S152.OPPONENTS_LINE.search(s['played'])
        if not opp or opp.group(1) != ' '.join(s['names']):
            raise Refused('the %s run played "%s", its manifest names "%s"'
                          % (role, opp.group(1) if opp else '(no opponents line)', ' '.join(s['names'])))
        strangers = sorted(set(s['count']) - set(s['names']))
        if strangers:
            raise Refused('the %s PGN names %s, in neither manifest' % (role, ', '.join(strangers)))
        short = ['%s %d' % (n, s['count'].get(n, 0)) for n in s['keep'] if s['count'].get(n, 0) != 2 * s['rounds']]
        if short:
            raise Refused('%s pairing(s) not holding 2 x %d games: %s' % (role, s['rounds'], ', '.join(short)))
    if claim['tc_line'] != ext['tc_line'] or claim['rounds'] != ext['rounds'] or claim['book'] != ext['book']:
        raise Refused('the runs differ: "%s" / "%s", rounds %d / %d, book %s / %s' % (
            claim['tc_line'], ext['tc_line'], claim['rounds'], ext['rounds'], claim['book'], ext['book']))
    body = text_of(page)
    pooled = [(u, c) for u, c, _ in claim['rows'] if u in claim['keep']] + \
             [(u, c) for u, c, _ in ext['rows'] if u in ext['keep']]
    for _, ccrl in pooled:
        k = SELECT.matches(body, ccrl)
        if k != 1:
            raise Refused('%s is on %s %d times, not once' % (ccrl, page, k))
    found = CCRL.find(body, {c for _, c in pooled})
    missing = [c for _, c in pooled if c not in found]
    if missing:
        raise Refused('not on %s: %s' % (page, ', '.join(missing)))

    os.makedirs(out, exist_ok=True)
    if os.listdir(out):
        raise Refused('%s is not empty' % out)
    rename = {'[White "%s"]\n' % new_name: '[White "%s"]\n' % CLAIM_NAME,
              '[Black "%s"]\n' % new_name: '[Black "%s"]\n' % CLAIM_NAME}
    renamed = 0
    with open(os.path.join(out, 'games.pgn'), 'w', encoding='utf-8') as f:
        for g in claim['games']:
            f.write(''.join(g))
        for g in ext['games']:
            for line in g:
                if line in rename:
                    renamed += 1
                    line = rename[line]
                f.write(line)
    if renamed != len(ext['games']):
        raise Refused('renamed %d tags over %d extension games' % (renamed, len(ext['games'])))
    shutil.copyfile(page, os.path.join(out, 'ccrl_list.html'))
    with open(os.path.join(out, 'manifest_pooled.tsv'), 'w', encoding='utf-8') as f:
        for s in (claim, ext):
            for u, _, row in s['rows']:
                if u in s['keep']:
                    f.write(row + '\n')
    computed = S267.LIST_DATE.search(body)
    date = 'computed %s' % (computed.group(1) if computed else 'on no stated date')
    with open(os.path.join(out, 'anchors.tsv'), 'w', encoding='utf-8') as f:
        for _, ccrl in pooled:
            rating, plus, minus = found[ccrl]
            f.write('%s\t%s\t%s\t%s\t%s\n' % (ccrl, rating, plus, minus, date))
    n_games = len(claim['games']) + len(ext['games'])
    conc = S152.TC_LINE.search(claim['tc_line']).group(3)
    head = ['S375 pooled sweep: the claim\'s games and the extension\'s, one PGN, the sweep rating.sh issues',
            'claim       %s' % claim_dir, 'extension   %s' % ext_dir,
            'renamed     %s -> %s in %d extension games, after %s/S375_gates.txt' % (new_name, CLAIM_NAME, renamed, ext_dir),
            'dropped     %s' % (', '.join(drops) if drops else 'none'),
            'pgn name    %s' % CLAIM_NAME, 'opponents   %s' % ' '.join(u for u, _ in pooled),
            claim['tc_line'], 'rounds %d  -> %d games' % (claim['rounds'], n_games),
            'book        %s' % claim['book'], 'list        %s' % page, '']
    # rating.sh's two census lines, summed over the two runs (each is 0 in a run read valid).
    for pat, label in ((UNEXPECTED, 'terminations outside normal/adjudication/time forfeit'),
                       (BROKEN, 'log lines matching disconnect, stall, illegal move or crash')):
        total = sum(int(pat.search(s['report']).group(1)) for s in (claim, ext) if pat.search(s['report']))
        head.append('%s  %d' % (label, total))
    head.append('')
    lines = []
    for i, (uci, ccrl) in enumerate(pooled):
        path = os.path.join(out, 'ordo_anchored_%d.txt' % i)
        ordo(os.path.join(out, 'games.pgn'), path, found[ccrl][0], uci, conc)
        row = [l.rstrip('\n') for l in text_of(path).splitlines() if re.match(r'^\s*\d+\s+chesso', l)]
        if len(row) != 1:
            raise Refused('%s has no single chesso row' % path)
        lines.append('anchored on %s at %s (CCRL %s):  %s' % (uci, found[ccrl][0], ccrl, row[0]))
    with open(os.path.join(out, 'report.txt'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(head + lines) + '\n')
    return out


def cmd_combine(args):
    combine(args.claim_dir, args.claim_manifest, args.ext_dir, args.ext_manifest, args.page, args.out,
            tuple(args.drop or ()))
    print('S375-COMBINED %s' % args.out)
    return 0


# ------------------------------------------------------------------------------- read

def certain_line(tc, f):
    lower = f['R'] - f['h_t']
    return 'S375-CERTAIN-AT %s: %s  R %.2f - h %.2f = %.2f against 3000, n %d' % (
        tc, 'yes' if lower >= MARK else 'no', f['R'], f['h_t'], lower, f['n'])


def read(pooled, claim_dir, tc):
    rows, facts = S267.gather(pooled, None, None, None, CLAIM_SHA)
    S152.pairings(rows, facts['report'], os.path.join(pooled, 'manifest_pooled.tsv'))
    got_tc = S152.control(facts['report'])
    if got_tc != tc:
        raise Refused('%s is a %s run, not %s' % (pooled, got_tc, tc))
    f = S267.figures(rows)
    recorded = {r['uci']: r['y'] for r in S267.read_report(os.path.join(claim_dir, 'report.txt'))[0]}
    out = ['S375 POOLED READING at %s: R %.2f over %d anchors, h %.2f, R - h %.2f against 3000'
           % (tc, f['R'], f['n'], f['h_t'], f['R'] - f['h_t']),
           "the bar: R - h >= 3000 at 10+0.2 and at 30+0.6 (the owner, 2026-12-02); DEC-258 (1)'s claim is S152's",
           'coverage: the anchors were extended because the first interval missed 3000, so this interval '
           'covers less than its nominal 95 %; no correction is applied (DEC-385 (2))',
           'EVERY FIGURE BELOW QUALIFIES THE READING AND MOVES NO BAR.', '',
           'pooled      %s' % pooled, 'list        %s' % ', '.join(sorted(facts['fetched'])),
           'list date   %s' % facts['list_date'],
           'checks      ordo tables %s, PGN %s, every pairing 2 x rounds' % (
               'agree' if facts['ordo_checked'] else 'NOT READ', 'agrees' if facts['pgn_checked'] else 'NOT READ'),
           '']
    out += S152.rendered(rows, f, 'pooled, %d anchors, on the claim\'s page' % f['n'])
    out += S152.render_re(S152.random_effects([r['y'] for r in rows], [r['e'] for r in rows]))
    out += ['', "=== S152's recorded solves beside the pooled sweep's (they qualify and decide nothing) ==="]
    diffs = []
    for r in rows:
        if r['uci'] in recorded:
            d = r['y'] - recorded[r['uci']]
            diffs.append(d)
            out.append('  %-20s pooled %7.1f  S152 %7.1f  difference %+6.2f' % (r['uci'], r['y'], recorded[r['uci']], d))
        else:
            out.append('  %-20s pooled %7.1f  new anchor' % (r['uci'], r['y']))
    if diffs:
        out.append('  largest difference %.2f over %d anchors' % (max(abs(d) for d in diffs), len(diffs)))
    out += ['', certain_line(tc, f)]
    return out


def cmd_read(args):
    print('\n'.join(read(args.pooled, args.claim_dir, args.tc)))
    return 0


def verdict(r10, r30=None):
    m10 = CERTAIN.match(last_line(r10) or '')
    if not m10 or m10['tc'] != '10+0.2':
        raise Refused('%s does not end with the 10+0.2 certain-at line' % r10)
    if m10['yes'] == 'no':
        return 'S375-VERDICT: not certain on this engine (10+0.2 no; 30+0.6 not played)'
    if r30 is None:
        raise Refused('10+0.2 reads yes: the verdict waits for 30+0.6')
    m30 = CERTAIN.match(last_line(r30) or '')
    if not m30 or m30['tc'] != '30+0.6':
        raise Refused('%s does not end with the 30+0.6 certain-at line' % r30)
    if m30['yes'] == 'yes':
        return 'S375-VERDICT: certain (R - h >= 3000 at 10+0.2 and at 30+0.6)'
    return 'S375-VERDICT: not certain on this engine (10+0.2 yes; 30+0.6 no)'


def cmd_verdict(args):
    print(verdict(args.r10, args.r30))
    return 0


# ------------------------------------------------------------------------------- smoke-split

SMOKE_NAME = 'chesso-abcdef0'


def smoke_split(claim_dir, claim_manifest, n_ext, out):
    """A smoke, not a run: one real run's games split into a 'claim' side and an 'extension' side
    of its last n_ext anchors (renamed SMOKE_NAME), with the census verdicts, pins and gates file
    the read needs placed by hand and every file saying so. Combined and read, the pooled sweep is
    rating.sh's own sweep over the same games, so each solve must equal the run's recorded one."""
    rows = manifest_rows(claim_manifest)
    if not 1 <= n_ext < len(rows):
        raise Refused('split %d of %d anchors' % (n_ext, len(rows)))
    report = text_of(os.path.join(claim_dir, 'report.txt'))
    tc = S152.TC_LINE.search(report)
    rounds = S152.ROUNDS_LINE.search(report)
    name = PGN_NAME.search(report)
    if not tc or not rounds or not name:
        raise Refused('%s/report.txt lacks its tc, rounds or pgn name line' % claim_dir)
    games = split_games(os.path.join(claim_dir, 'games.pgn'))
    if os.path.exists(out) and os.listdir(out):
        raise Refused('%s is not empty' % out)
    sides = (('claim', rows[:len(rows) - n_ext], name.group(1), 'S152_LOAD.txt'),
             ('ext', rows[len(rows) - n_ext:], SMOKE_NAME, 'S375_LOAD.txt'))
    for label, part, cand, load in sides:
        d = os.path.join(out, label)
        os.makedirs(d)
        names = [u for u, _, _ in part]
        with open(os.path.join(out, '%s_manifest.tsv' % label), 'w', encoding='utf-8') as f:
            f.write(''.join(row + '\n' for _, _, row in part))
        kept = 0
        with open(os.path.join(d, 'games.pgn'), 'w', encoding='utf-8') as f:
            for g, w, b in games:
                if w in names or b in names:
                    kept += 1
                    f.write(''.join(g).replace('"%s"]' % name.group(1), '"%s"]' % cand))
        anchored = [l for l in report.splitlines() if l.startswith('anchored on ')
                    and S267.ANCHORED.match(l) and S267.ANCHORED.match(l)['uci'] in names]
        with open(os.path.join(d, 'report.txt'), 'w', encoding='utf-8') as f:
            f.write('S375 SMOKE SPLIT of %s: not a run; its census verdict, pins and gates are placed by hand\n'
                    'pgn name    %s\nopponents   %s\n%s\nrounds %s  -> %d games\nbook        8moves_v3.pgn\n'
                    'terminations outside normal/adjudication/time forfeit  0\n'
                    'log lines matching disconnect, stall, illegal move or crash  0\n%s\n'
                    % (claim_dir, cand, ' '.join(names), tc.group(0), rounds.group(1), kept, '\n'.join(anchored)))
        with open(os.path.join(d, load), 'w', encoding='utf-8') as f:
            f.write('placed by hand for the smoke only\n%s\n' % STANDS)
    ext = os.path.join(out, 'ext')
    with open(os.path.join(ext, 'pins.env'), 'w', encoding='utf-8') as f:
        f.write('# smoke only\ncand_sha256=%s\n' % ('0' * 64))
    with open(os.path.join(ext, 'S375_gates.txt'), 'w', encoding='utf-8') as f:
        f.write('placed by hand for the smoke only\nS375-GATES-OK %s %s\n' % (SMOKE_NAME, '0' * 64))
    return out


def cmd_smoke_split(args):
    print('S375-SMOKE-SPLIT %s' % smoke_split(args.claim_dir, args.claim_manifest, args.n_ext, args.out))
    return 0


# ------------------------------------------------------------------------------- self-test

def _fake_elf(sha, build_id, filler=b''):
    """A minimal ELF64 with a .note.gnu.build-id section and an `id name` literal."""
    note = struct.pack('<III', 4, 20, 3) + b'GNU\0' + build_id
    data = b'\0' * 16 + b'id name Chesso ' + sha + b' native\0' + filler + b'\0' * 7
    strtab = b'\0.shstrtab\0.note.gnu.build-id\0'
    note_off = 64
    data_off = note_off + len(note)
    str_off = data_off + len(data)
    shoff = (str_off + len(strtab) + 7) & ~7
    head = bytearray(64)
    head[0:6] = b'\x7fELF\x02\x01'
    struct.pack_into('<Q', head, 0x28, shoff)
    struct.pack_into('<HHH', head, 0x3A, 64, 3, 2)
    body = bytes(head) + note + data + strtab
    body += b'\0' * (shoff - len(body))
    sh = bytes(64)
    sh += struct.pack('<IIQQQQ', strtab.index(b'.note.gnu.build-id'), 7, 2, 0, note_off, len(note)) + bytes(24)
    sh += struct.pack('<IIQQQQ', strtab.index(b'.shstrtab'), 3, 0, 0, str_off, len(strtab)) + bytes(24)
    return body + sh


def _stub_ordo(pgn, out, rating, anchor, concurrency):
    """ordo's table for a star: chesso's score against each opponent, the anchor fixed."""
    games = split_games(pgn)
    score = {}
    for g, w, b in games:
        res = [l[9:-3] for l in g if l.startswith('[Result "')][0]
        mine = {'1-0': 1.0, '0-1': 0.0, '1/2-1/2': 0.5}[res]
        if w.startswith('chesso'):
            opp, me = b, w
        else:
            opp, me, mine = w, b, 1.0 - mine
        cell = score.setdefault(opp, [0, 0.0])
        cell[0] += 1
        cell[1] += mine

    def diff(o):
        s = min(max(score[o][1] / score[o][0], 0.01), 0.99)
        return 400 * math.log10(s / (1 - s))
    me_rating = float(rating) + diff(anchor)
    rows = [(me_rating, me, '%.1f' % 20.0, sum(c[1] for c in score.values()), sum(c[0] for c in score.values()))]
    for o, c in score.items():
        rows.append((me_rating - diff(o), o, '----' if o == anchor else '30.0', c[0] - c[1], c[0]))
    rows.sort(key=lambda r: -r[0])
    with open(out, 'w', encoding='utf-8') as f:
        f.write('   # PLAYER           :  RATING  ERROR  POINTS  PLAYED   (%)\n')
        for i, (r, name, err, pts, played) in enumerate(rows, 1):
            f.write('%4d %-18s :  %.1f   %s   %.1f   %d   %d\n' % (i, name, r, err, pts, played, round(100 * pts / played)))


def self_test():
    failures = []

    def expect(what, got, want):
        ok = got == want
        print('%s  %s: got %r, want %r' % ('ok  ' if ok else 'FAIL', what, got, want))
        if not ok:
            failures.append(what)

    def refuses(what, fn, *a, **k):
        try:
            fn(*a, **k)
        except Refused as e:
            print('ok    refuses %s: %s' % (what, e))
            return
        print('FAIL  refuses %s: it did not refuse' % what)
        failures.append(what)

    # 1. Gate 4 on synthetic ELF files.
    old = _fake_elf(b'0178dd8', b'A' * 20)
    same = _fake_elf(b'9f3e21c', b'B' * 20)
    expect('gate 4: stamp and build id differ only', gate4(old, same, '0178dd8', '9f3e21c')[1], 1)
    expect('gate 4: identical builds', gate4(old, old, '0178dd8', '0178dd8')[0], 0)
    other = bytearray(same)
    other[20] ^= 1
    refuses('gate 4, one byte outside the stamp and the build id', gate4, old, bytes(other), '0178dd8', '9f3e21c')
    refuses('gate 4, another length', gate4, old, same + b'\0', '0178dd8', '9f3e21c')
    refuses('gate 4, a stamp of another length', gate4, old, _fake_elf(b'9f3e21c0', b'B' * 20), '0178dd8', '9f3e21c0')
    refuses('gate 4, the stamp not where the new sha should be', gate4, old, same, '0178dd8', '1111111')

    # 2. Two synthetic runs: a claim with three anchors, an extension with two.
    with tempfile.TemporaryDirectory() as d:
        def write(path, text):
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, 'w', encoding='utf-8') as fh:
                fh.write(text)

        def game(w, b, r, i):
            return '[Event "g%d"]\n[White "%s"]\n[Black "%s"]\n[Result "%s"]\n\n1. e4 *\n\n' % (i, w, b, r)

        def pgn(cand, results):
            out, i = [], 0
            for opp, res in results:
                for k, r in enumerate(res):
                    w, b = (cand, opp) if k % 2 == 0 else (opp, cand)
                    if k % 2:
                        r = {'1-0': '0-1', '0-1': '1-0'}.get(r, r)
                    out.append(game(w, b, r, i))
                    i += 1
            return ''.join(out)

        page = os.path.join(d, 'ccrl_list.html')
        rowhtml = '<tr><td class="name"><span class="oss"><a href="x">%s 64-bit</a></span></td><td>%d</td><td>+10</td><td>&#8722;10</td><td>50%%</td><td>0</td><td>40%%</td><td>900</td></tr>\n'
        listed = [('Alpha 1', 2600), ('Beta 2', 2900), ('Gamma 3', 3100), ('Delta 4', 2950), ('Eps 5', 3050)]
        write(page, '<p>Computed on November 28, 2026</p>\n' + ''.join(rowhtml % x for x in listed))

        def manifest(path, names):
            write(path, '# a manifest\n' + ''.join('%s\t/x/%s.bin\t%s\thttps://x\tt\t0\n' % (n, n[0], n) for n in names))
        claim_m, ext_m = os.path.join(d, 'claim.tsv'), os.path.join(d, 'ext.tsv')
        manifest(claim_m, ['Alpha 1', 'Beta 2', 'Gamma 3'])
        manifest(ext_m, ['Delta 4', 'Eps 5'])
        mix = ['1-0', '1/2-1/2', '0-1', '1-0', '1/2-1/2', '1-0']

        def run_dir(name, cand, opps, games, extra=''):
            p = os.path.join(d, name)
            write(os.path.join(p, 'games.pgn'), pgn(cand, [(o, games.get(o, mix)) for o in opps]) + extra)
            write(os.path.join(p, 'report.txt'),
                  'mode        rated\ncandidate   Chesso %s native\npgn name    %s\nopponents   %s\n'
                  'tc 10+0.2  hash 128MB  concurrency 12 of 12 cores\nrounds 3  -> %d games\n'
                  'book        8moves_v3.pgn\n'
                  'terminations outside normal/adjudication/time forfeit  0\n'
                  'log lines matching disconnect, stall, illegal move or crash  0\n'
                  % (cand[7:], cand, ' '.join(opps), 6 * len(opps)))
            write(os.path.join(p, 'S152_LOAD.txt' if name.startswith('claim') else 'S375_LOAD.txt'), STANDS + '\n')
            return p
        claim = run_dir('claim', CLAIM_NAME, ['Alpha 1', 'Beta 2', 'Gamma 3'], {})
        with open(os.path.join(claim, 'report.txt'), 'a', encoding='utf-8') as fh:
            for uci, x, y in (('Alpha 1', 2600, 3020.0), ('Beta 2', 2900, 3010.0), ('Gamma 3', 3100, 3030.0)):
                fh.write('anchored on %s at %d (CCRL %s):     1 %s   :  %.1f   30.0     4.0       6    67\n'
                         % (uci, x, uci, CLAIM_NAME, y))
        new = 'chesso-9f3e21c'
        ext = run_dir('ext', new, ['Delta 4', 'Eps 5'], {})
        sha = 'c' * 64
        write(os.path.join(ext, 'pins.env'), 'head=9f3e21c\ncand_sha256=%s\n' % sha)

        def fresh(name):
            return os.path.join(d, 'out_%s' % name)

        def go(name, **k):
            a = dict(claim_dir=claim, claim_manifest=claim_m, ext_dir=ext, ext_manifest=ext_m, page=page,
                     out=fresh(name), ordo=_stub_ordo)
            a.update(k)
            return combine(**a)

        # The rename refuses when a gate has not passed: no gates file, then one that failed.
        refuses('the rename with no S375_gates.txt', go, 'nogates')
        write(os.path.join(ext, 'S375_gates.txt'), 'gate 4 ...\nS375-GATE4-REFUSED: a byte\n')
        refuses('the rename after a refused gate', go, 'badgates')
        write(os.path.join(ext, 'S375_gates.txt'), 'S375-GATES-OK %s %s\n' % (new, 'd' * 64))
        refuses('the rename for a binary the run was not pinned to', go, 'otherbin')
        write(os.path.join(ext, 'S375_gates.txt'), 'S375-GATES-OK chesso-1234567 %s\n' % sha)
        refuses('the rename for another candidate than the run played', go, 'othername')
        write(os.path.join(ext, 'S375_gates.txt'), 'S375-GATES-OK %s %s\n' % (new, sha))

        out = go('ok')
        expect('combined: every game kept', len(split_games(os.path.join(out, 'games.pgn'))), 30)
        expect('combined: no new name left', new in text_of(os.path.join(out, 'games.pgn')), False)
        lines = read(out, claim, '10+0.2')
        expect('read: n', 'over 5 anchors' in lines[0], True)
        expect('read: last line is the certain-at line', CERTAIN.match(lines[-1]) is not None, True)
        expect('read: S152 beside', any('S152' in l and 'difference' in l for l in lines), True)
        write(os.path.join(d, 'r10.txt'), '\n'.join(lines) + '\n')
        r10_yes = CERTAIN.match(lines[-1])['yes']
        refuses('a 10+0.2 reading as 30+0.6', read, out, claim, '30+0.6')

        # A pairing short of its games refuses, on either side.
        short = run_dir('ext_short', new, ['Delta 4', 'Eps 5'], {'Eps 5': mix[:4]})
        write(os.path.join(short, 'pins.env'), 'cand_sha256=%s\n' % sha)
        write(os.path.join(short, 'S375_gates.txt'), 'S375-GATES-OK %s %s\n' % (new, sha))
        refuses('an extension pairing short of its games', go, 'short', ext_dir=short)
        claim_short = run_dir('claim_short', CLAIM_NAME, ['Alpha 1', 'Beta 2', 'Gamma 3'], {'Beta 2': mix[:5]})
        refuses('a claim pairing short of its games', go, 'cshort', claim_dir=claim_short)

        # A name in a PGN that is in neither manifest refuses.
        stranger = run_dir('ext_stranger', new, ['Delta 4', 'Eps 5'], {},
                           extra=game(new, 'Zeta 9', '1-0', 99) + game('Zeta 9', new, '1-0', 100))
        write(os.path.join(stranger, 'pins.env'), 'cand_sha256=%s\n' % sha)
        write(os.path.join(stranger, 'S375_gates.txt'), 'S375-GATES-OK %s %s\n' % (new, sha))
        refuses('a PGN name in neither manifest', go, 'stranger', ext_dir=stranger)

        # The 30+0.6 stage refuses without the 10+0.2 pass.
        refuses('30+0.6 with no S375_VALID.txt', ready30, ext)
        write(os.path.join(ext, 'S375_VALID.txt'), 'S375-VALID rated-ok %s\n' % ext)
        write(os.path.join(ext, 'S375_POOLED.txt'), '...\nS375-CERTAIN-AT 10+0.2: no  R 3020.00 - h 30.00 = 2990.00 against 3000, n 5\n')
        refuses('30+0.6 after a 10+0.2 no', ready30, ext)
        write(os.path.join(ext, 'S375_POOLED.txt'), '...\nthe reader stopped here\n')
        refuses('30+0.6 without the pass line', ready30, ext)
        write(os.path.join(ext, 'S375_POOLED.txt'), '...\nS375-CERTAIN-AT 10+0.2: yes  R 3050.00 - h 20.00 = 3030.00 against 3000, n 5\n')
        expect('30+0.6 after the 10+0.2 pass', ready30(ext).startswith('S375-CERTAIN-AT 10+0.2: yes'), True)

        # The verdict.
        write(os.path.join(d, 'no10.txt'), 'S375-CERTAIN-AT 10+0.2: no  R 1 - h 1 = 0 against 3000, n 5\n')
        write(os.path.join(d, 'yes10.txt'), 'S375-CERTAIN-AT 10+0.2: yes  R 1 - h 1 = 0 against 3000, n 5\n')
        write(os.path.join(d, 'yes30.txt'), 'S375-CERTAIN-AT 30+0.6: yes  R 1 - h 1 = 0 against 3000, n 5\n')
        write(os.path.join(d, 'no30.txt'), 'S375-CERTAIN-AT 30+0.6: no  R 1 - h 1 = 0 against 3000, n 5\n')
        expect('verdict, 10+0.2 no', verdict(os.path.join(d, 'no10.txt')).startswith('S375-VERDICT: not certain'), True)
        refuses('a verdict before 30+0.6 after a 10+0.2 yes', verdict, os.path.join(d, 'yes10.txt'))
        expect('verdict, both yes', verdict(os.path.join(d, 'yes10.txt'), os.path.join(d, 'yes30.txt')),
               'S375-VERDICT: certain (R - h >= 3000 at 10+0.2 and at 30+0.6)')
        expect('verdict, 30+0.6 no', verdict(os.path.join(d, 'yes10.txt'), os.path.join(d, 'no30.txt')).startswith(
            'S375-VERDICT: not certain'), True)
        print('      (the synthetic pooled reading read %s at 10+0.2)' % r10_yes)

        # The smoke split: one run's games as a claim side and an extension side, combined back.
        split = smoke_split(claim, claim_m, 1, os.path.join(d, 'split'))
        joined = combine(os.path.join(split, 'claim'), os.path.join(split, 'claim_manifest.tsv'),
                         os.path.join(split, 'ext'), os.path.join(split, 'ext_manifest.tsv'), page,
                         os.path.join(d, 'split_pooled'), (), _stub_ordo)
        expect('smoke split: the run\'s games come back whole', len(split_games(os.path.join(joined, 'games.pgn'))), 18)
        expect('smoke split: the pooled solves are the run\'s', [round(r['y'], 6) for r in S267.gather(joined, None, None, None, CLAIM_SHA)[0]],
               [round(r['y'], 6) for r in S267.gather(out, None, None, None, CLAIM_SHA)[0]][:3])

    print('%d failure(s)' % len(failures))
    return 1 if failures else 0


def main(argv):
    p = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    p.add_argument('--self-test', action='store_true')
    sub = p.add_subparsers(dest='mode')
    g = sub.add_parser('gates')
    g.add_argument('--ref', required=True)
    g.add_argument('--new', required=True)
    g.add_argument('--old-sha', required=True)
    g.add_argument('--new-sha', required=True)
    r = sub.add_parser('ready30')
    r.add_argument('--ext10', required=True)
    c = sub.add_parser('combine')
    for a in ('--claim-dir', '--claim-manifest', '--ext-dir', '--ext-manifest', '--page', '--out'):
        c.add_argument(a, required=True)
    c.add_argument('--drop', action='append')
    rd = sub.add_parser('read')
    rd.add_argument('--pooled', required=True)
    rd.add_argument('--claim-dir', required=True)
    rd.add_argument('--tc', required=True, choices=CONTROLS)
    v = sub.add_parser('verdict')
    v.add_argument('--r10', required=True)
    v.add_argument('--r30')
    s = sub.add_parser('smoke-split')
    s.add_argument('--claim-dir', required=True)
    s.add_argument('--claim-manifest', required=True)
    s.add_argument('--n-ext', type=int, default=3)
    s.add_argument('--out', required=True)
    args = p.parse_args(argv)
    if args.self_test:
        return self_test()
    modes = {'gates': cmd_gates, 'ready30': cmd_ready30, 'combine': cmd_combine, 'read': cmd_read,
             'verdict': cmd_verdict, 'smoke-split': cmd_smoke_split}
    if args.mode not in modes:
        p.error('a mode, or --self-test')
    try:
        return modes[args.mode](args)
    except Refused as e:
        print('REFUSED: %s' % e, file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
