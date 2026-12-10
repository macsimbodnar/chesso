#!/usr/bin/env python3
"""S419's inventory of the tracked data: `adocs/data/` by step, kind, size and who names each file.

    python3 -I -B adocs/data/S419_data.py [--commit SHA] [--tsv FILE]
    python3 -I -B adocs/data/S419_data.py --self-test

Reads one commit through git (`git ls-tree`, `git cat-file`, `git log`), never
the working tree, and prints the commit first. Standard library only. `--tsv`
writes one row per file: path, step, kind, bytes, class, the first file that
names it in that class. S419 keeps its outputs as `S419_data_reading.txt` and
`S419_data_files.tsv`, not under this script's stem: a file beside a script
with its stem is that script's read in S358's table, and the rows name files
whose names some run-directory entries share.

THE STEP is the file's leading `S<nnn>` or `DEC<nnn>`; otherwise its directory
under `adocs/data/`, or its name up to the first `_` or `.`. THE KIND is by suffix: log, pgn, reading
(`.txt`, `.md`), script (`.py`, `.sh`, `.awk`), table (`.tsv`, `.json`, `.csv`),
diff (`.diff`, `.patch`), source (`.cpp`, `.hpp`, `.h`), other.

A FILE IS NAMED by a text when a token of the text (a run of letters, digits,
`_`, `-`, `.`, `/` and `*`) has the file's name as one of its `/`-separated
parts, or, for a file in a subdirectory of `adocs/data/`, that subdirectory's
name; a token holding `*` and a step id names every file whose name it matches
as a pattern (`S033_rfp_*.log`). Markdown emphasis is taken off a part
first (`unemphasise`): every `**`, and a leading `*` with the trailing `*`
that closes it, so `**Since S292**` names no file. A pattern with no step id (`*.txt`,
`S*_sprt.log`) names a class of files, as the gate's flag rule does, and is
not read as naming any one of them.
A suffix abbreviation in prose (`_report.txt` after a full name) is not read.

THE CLASS, the first that applies:

1. `read`: named by a file under `tests/` or `tools/`, a `CMakeLists.txt`, a
   root script (`*.sh` at the top level) or a script under `adocs/data/` that
   the fast suite runs (the lists `SUITE_SCRIPTS` and `SUITE_SHELL` of
   `tests/test_adocs_import_order.py`, read at the commit). `read-code` when a
   naming line is not a comment line, `read-comment` when every naming line is
   one (a line starting, after its indent, with `#`, `//`, `/*` or `*`).
2. `live`: named by a live document: `AGENTS.md`, `CLAUDE.md`, `DEV_MANUAL.md`,
   `MANUAL.md`, `TOOLCHAIN.md`, a file directly under `adocs/` other than
   `decisions.md`, or a step file in `plan_todo/` or `plan_current/`.
3. `history`: named only by a done step file, `decisions.md`, an audit report
   or a commit message.
4. `sibling`: named only by another file under `adocs/data/` (its index row in
   `adocs/data/README.md` not counted).
5. `index-only`: named by nothing but its row in `adocs/data/README.md`.
"""

import argparse
import collections
import fnmatch
import re
import subprocess
import sys

TOKEN = re.compile(r'[A-Za-z0-9_.*/\-]+')
STEP = re.compile(r'^(S\d{3}|DEC\d{3})')
STEP_IN = re.compile(r'S\d{3}|DEC\d{3}')
KINDS = (('log', ('.log',)), ('pgn', ('.pgn',)), ('reading', ('.txt', '.md')),
         ('script', ('.py', '.sh', '.awk')), ('table', ('.tsv', '.json', '.csv')),
         ('diff', ('.diff', '.patch')), ('source', ('.cpp', '.hpp', '.h')))
LIVE_TOP = ('AGENTS.md', 'CLAUDE.md', 'DEV_MANUAL.md', 'MANUAL.md', 'TOOLCHAIN.md')
COMMENT = ('#', '//', '/*', '*')
CLASSES = ('read-code', 'read-comment', 'live', 'history', 'sibling', 'index-only')


def git(*args, binary=False):
    out = subprocess.run(('git',) + args, check=True, capture_output=True).stdout
    return out if binary else out.decode('utf-8', 'replace')


def tree(commit):
    rows = []
    for line in git('ls-tree', '-r', '-l', commit).splitlines():
        meta, path = line.split('\t', 1)
        _, kind, sha, size = meta.split()
        if kind == 'blob':
            rows.append((path, sha, int(size) if size.isdigit() else 0))
    return rows


def blobs(shas):
    """sha -> text (None for a binary blob), read with one `git cat-file --batch`."""
    p = subprocess.run(['git', 'cat-file', '--batch'], input=''.join(s + '\n' for s in shas).encode(),
                       check=True, capture_output=True).stdout
    out, i = {}, 0
    for s in shas:
        nl = p.index(b'\n', i)
        size = int(p[i:nl].split()[2])
        data = p[nl + 1:nl + 1 + size]
        i = nl + 1 + size + 1
        out[s] = None if b'\0' in data[:8192] else data.decode('utf-8', 'replace')
    return out


def kind_of(path):
    for k, sufs in KINDS:
        if path.endswith(sufs):
            return k
    return 'other'


def step_of(rel):
    m = STEP.match(rel)
    if m:
        return m.group(1)
    return rel.split('/')[0] if '/' in rel else re.split(r'[_.]', rel)[0]


def unemphasise(part):
    """A token part with markdown emphasis taken off.

    `**Since S292**,` splits into `**Since` and `S292**`, and `*S127*` is
    italic: read as globs, each named every file of its step. `**` never
    stands in a file pattern here, so every `**` goes; a leading `*` is an
    italic's opening and goes, with a trailing `*` that closes it. A trailing
    `*` alone stays a glob (`S138_*`, `S102*`).
    """
    part = part.replace('**', '')
    if part.startswith('*'):
        part = part[1:]
        if part.endswith('*'):
            part = part[:-1]
    return part


class Names:
    """What a set of texts names: the parts of its tokens, and its patterns."""

    def __init__(self):
        self.parts = collections.defaultdict(set)
        self.patterns = collections.defaultdict(set)

    def add(self, who, text, code_only=None):
        for line in text.split('\n'):
            if '/' not in line and '.' not in line and '*' not in line:
                continue
            comment = line.lstrip().startswith(COMMENT)
            tag = (who, comment)
            for tok in TOKEN.findall(line):
                for part in tok.split('/'):
                    part = unemphasise(part)
                    if not part:
                        continue
                    if '*' in part:
                        if STEP_IN.search(part):
                            self.patterns[part].add(tag)
                    else:
                        self.parts[part].add(tag)

    def namers(self, rel):
        name = rel.split('/')[-1]
        keys = [name]
        if '/' in rel:
            keys.append(rel.split('/')[0])
        found = set()
        for k in keys:
            found |= self.parts.get(k, set())
        for pat, tags in self.patterns.items():
            if fnmatch.fnmatchcase(name, pat):
                found |= tags
        return found


def self_test():
    """Each case: a line, a file name, whether the line names the file."""
    cases = (
        ('**Since S292**, the census moved', 'S292_census_patch.py', False),
        ('**10467 at S101**', 'S101_research_prototype.patch', False),
        ('*S127*: behind the first shipped net', 'S127_spsa.txt', False),
        ('**S119**.', 'S119_files.txt', False),
        ('see `S292_census_patch.py`', 'S292_census_patch.py', True),
        ('**`S292_census_patch.py`**', 'S292_census_patch.py', True),
        ('ls adocs/data/S033_rfp_*.log', 'S033_rfp_sweep.log', True),
        ('ls adocs/data/S138_*', 'S138_reading.txt', True),
        ('the class *.txt', 'S138_reading.txt', False),
    )
    bad = 0
    for line, name, want in cases:
        n = Names()
        n.add('case', line)
        got = bool(n.namers(name))
        if got != want:
            bad += 1
            print(f'FAIL {line!r} names {name}: {got}, want {want}')
    print(f'self-test: {len(cases)} cases, {bad} failed')
    return 1 if bad else 0


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--commit', default='HEAD')
    ap.add_argument('--tsv')
    ap.add_argument('--self-test', action='store_true')
    a = ap.parse_args(argv)
    if a.self_test:
        return self_test()
    commit = git('rev-parse', a.commit).strip()
    print(f'commit {commit}')
    files = tree(commit)
    data = [(p, s, n) for p, s, n in files if p.startswith('adocs/data/') and p != 'adocs/data/README.md']
    order = git('show', f'{commit}:tests/test_adocs_import_order.py')
    suite = set()
    for var in ('SUITE_SCRIPTS', 'SUITE_SHELL'):
        m = re.search(var + r' = \((.*?)\)', order, re.S)
        for name in re.findall(r'"([^"]+)"', m.group(1)):
            suite.add('adocs/data/' + (name if '.' in name else name + '.py'))
    groups = {'read': Names(), 'live': Names(), 'history': Names(), 'sibling': Names()}
    texts = blobs(sorted({s for p, s, _ in files}))
    for path, sha, _ in files:
        text = texts[sha]
        if text is None:
            continue
        top = '/' not in path
        if (path.startswith(('tests/', 'tools/')) or path.endswith('CMakeLists.txt')
                or (top and path.endswith('.sh')) or path in suite):
            groups['read'].add(path, text)
        elif (path in LIVE_TOP or (path.startswith('adocs/') and path.count('/') == 1
                                    and path != 'adocs/decisions.md')
              or path.startswith(('adocs/plan_todo/', 'adocs/plan_current/'))):
            groups['live'].add(path, text)
        elif path.startswith(('adocs/plan_done/', 'adocs/audit/')) or path == 'adocs/decisions.md':
            groups['history'].add(path, text)
        elif path.startswith('adocs/data/') and path != 'adocs/data/README.md':
            groups['sibling'].add(path, text)
    log = git('log', '--format=%H%n%B', commit)
    groups['history'].add('commit messages', log)
    rows = []
    for path, sha, size in data:
        rel = path[len('adocs/data/'):]
        cls, who = 'index-only', '-'
        for g in ('read', 'live', 'history', 'sibling'):
            tags = {t for t in groups[g].namers(rel) if t[0] != path}
            if tags:
                if g == 'read':
                    cls = 'read-code' if any(not c for _, c in tags) else 'read-comment'
                else:
                    cls = g
                who = sorted(t[0] for t in tags)[0]
                break
        rows.append((rel, step_of(rel), kind_of(rel), size, cls, who))
    total = sum(r[3] for r in rows)
    print(f'\nadocs/data/ at the commit, README.md apart: {len(rows)} files, {total} bytes')
    print('\n## By kind\n\nkind\tfiles\tbytes')
    for k in [k for k, _ in KINDS] + ['other']:
        sel = [r for r in rows if r[2] == k]
        print(f'{k}\t{len(sel)}\t{sum(r[3] for r in sel)}')
    print('\n## By size\n\nsize\tfiles\tbytes')
    for lo, hi, label in ((0, 10**4, 'under 10 kB'), (10**4, 10**5, '10 to 100 kB'),
                          (10**5, 10**6, '100 kB to 1 MB'), (10**6, 10**12, '1 MB and over')):
        sel = [r for r in rows if lo <= r[3] < hi]
        print(f'{label}\t{len(sel)}\t{sum(r[3] for r in sel)}')
    print('\n## By class\n\nclass\tfiles\tbytes')
    for c in CLASSES:
        sel = [r for r in rows if r[4] == c]
        print(f'{c}\t{len(sel)}\t{sum(r[3] for r in sel)}')
    print('\n## Class by kind (files)\n\nkind\t' + '\t'.join(CLASSES))
    for k in [k for k, _ in KINDS] + ['other']:
        print(k + '\t' + '\t'.join(str(sum(1 for r in rows if r[2] == k and r[4] == c)) for c in CLASSES))
    steps = collections.Counter()
    step_bytes = collections.Counter()
    for r in rows:
        steps[r[1]] += 1
        step_bytes[r[1]] += r[3]
    print(f'\n## By step: {len(steps)} prefixes; the twenty largest by bytes\n\nstep\tfiles\tbytes')
    for s, b in step_bytes.most_common(20):
        print(f'{s}\t{steps[s]}\t{b}')
    print('\n## The twenty largest files\n\nfile\tkind\tbytes\tclass')
    for r in sorted(rows, key=lambda r: -r[3])[:20]:
        print(f'{r[0]}\t{r[2]}\t{r[3]}\t{r[4]}')
    print('\n## index-only files\n')
    for r in sorted(rows):
        if r[4] == 'index-only':
            print(f'{r[0]}\t{r[3]}')
    if a.tsv:
        with open(a.tsv, 'w') as f:
            f.write(f'# S419_data.py --commit {commit}\n')
            f.write('file\tstep\tkind\tbytes\tclass\tfirst namer\n')
            for r in sorted(rows):
                f.write('\t'.join(str(x) for x in r) + '\n')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
