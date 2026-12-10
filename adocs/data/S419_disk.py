#!/usr/bin/env python3
"""S419's inventory of what lies apart from the tracked tree: a checkout's run directory, its
reference builds, the worktrees beside the repository, other untracked builds and books, and the
owner's archive.

    python3 -I -B adocs/data/S419_disk.py --repo MAIN --tuning DIR --archive DIR
        --table FILE [--split NAME] [--records CLONE] [--listing FILE]
    python3 -I -B adocs/data/S419_disk.py --check --tuning DIR [--split NAME] FILE...

Every path is an argument; the script names no place on any machine. It reads
and changes nothing: sizes come from `ionice -c3 nice -n 19 du -s -B1`, one
call per entry, so a hard link inside an entry is counted once, as S358's table
counts it; `git` runs with `--no-optional-locks` and only reads. Standard
library, plus S358's own record rules imported from beside this script. It
prints the commit of `--records` (or of MAIN) first.

ENTRIES are S358's: the top-level entries of `--tuning`, except the `--split`
directory (default `coord`), whose own entries are entries instead.

THE STATUS of an entry is the one S358's committed reading `--table`
(`adocs/data/S358_archive_table.txt`, a dated reading) gives it, joined by name
with today's sizes; an entry the reading does not list is `new since the
reading`. Nothing is hashed here: whether an archive still holds an entry is
the reading's, and S358's `--verify` is what re-derives it.

RECORDS: with `--records CLONE` (a clean clone at the commit to read), the
tracked files and commit messages that name each entry, by S358's own rules
(`name_index`, `records_of`, `step_states`): an entry is named by an open
step's file (`open`), by a done step's file (`done step`), by another tracked
file (`other file`), by commit messages only (`commit only`), or by nothing
(`none`).

THE OUTPUT names no entry: a tracked output that named one would be a record of
it, and, tied to this script by its stem, a read that holds it (S358's rules).
Entries are counted by class; `--listing FILE` writes the per-entry rows to a
file the caller keeps outside the tree.

`--elf --tuning DIR --records CLONE` reads the `--split` directory's entries
whose name starts with a step id that `step_states` reads done in CLONE (the
closed steps' scratch, as the table "by the state of the step in their name"
counts it) and prints, as totals only, how many hold ELF binaries (a regular
file, symlinks not followed, whose first four bytes are `\x7fELF`), how many
such files and their bytes, and the bytes of those entries whole. It reads
four bytes per file and names no entry; `--listing FILE` writes the per-entry
rows outside the tree.

`--check FILE...` prints, for each file, the entries of `--tuning` its text
names by S358's rules, and exits 1 if any file names one.
"""

import argparse
import collections
import datetime
import os
import re
import subprocess
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import S358_archive_table as t358  # noqa: E402  (after the standard library, S408)

KIND_RULES = (('gate or mutation log', re.compile(r'^(gate|mutation)', re.I)),
              ('match', re.compile(r'^(sprt|aa|ltc|drift|match|nonreg|smoke)', re.I)),
              ('rating or gauntlet', re.compile(r'(rating|gauntlet|anchor)', re.I)),
              ('SPSA or fit', re.compile(r'^(spsa|fit|tune)', re.I)),
              ('step working directory', re.compile(r'^s\d{3}', re.I)))


def run(*args, cwd=None):
    return subprocess.run(args, check=True, capture_output=True, cwd=cwd).stdout.decode('utf-8', 'replace')


def du(path):
    out = run('ionice', '-c3', 'nice', '-n', '19', 'du', '-s', '-B1', '--', path)
    return int(out.split()[0])


def entries(tuning, split):
    out = []
    for name in sorted(os.listdir(tuning)):
        if name in split and os.path.isdir(os.path.join(tuning, name)) \
                and not os.path.islink(os.path.join(tuning, name)):
            out += [name + '/' + sub for sub in sorted(os.listdir(os.path.join(tuning, name)))]
        else:
            out.append(name)
    return out


def table_status(path):
    status = {}
    for line in open(path, encoding='utf-8'):
        if not line.startswith('| ') or line.startswith(('| unit', '| entry', '| archive', '|---')):
            continue
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if len(cells) >= 10 and not cells[0].endswith('.tar.xz') and re.fullmatch(r'[\d.]+', cells[1]) and cells[-1]:
            status[cells[0]] = cells[-1]
    return status


def kind_of(tuning, entry, split):
    name = entry.split('/', 1)[1] if entry.split('/')[0] in split else entry
    if entry.split('/')[0] in split:
        return 'under ' + entry.split('/')[0] + '/'
    if not os.path.isdir(os.path.join(tuning, entry)):
        return 'loose file'
    for k, rx in KIND_RULES:
        if rx.search(name):
            return k
    return 'other directory'


def gb(b):
    return f'{b / 1e9:.2f}'


def worktrees(repo):
    rows, cur = [], {}
    for line in run('git', '-C', repo, 'worktree', 'list', '--porcelain').splitlines() + ['']:
        if not line:
            if cur:
                rows.append(cur)
            cur = {}
            continue
        k, _, v = line.partition(' ')
        cur[k] = v or True
    return rows


def elf_files(path):
    """(count, bytes) of the regular files under `path` that start with the ELF magic; links not followed."""
    n = size = 0
    paths = [path] if os.path.isfile(path) and not os.path.islink(path) else []
    for root, dirs, files in os.walk(path):
        paths += [os.path.join(root, f) for f in files]
    for f in paths:
        if os.path.islink(f) or not os.path.isfile(f):
            continue
        with open(f, 'rb') as fh:
            if fh.read(4) == b'\x7fELF':
                n += 1
                size += os.path.getsize(f)
    return n, size


def elf_census(a, ents):
    print('commit ' + run('git', '-C', a.records, 'rev-parse', 'HEAD').strip())
    print('read ' + datetime.datetime.now().strftime('%Y-%m-%d %H:%M %Z').strip())
    states = t358.step_states(a.records)
    closed = [e for e in ents if '/' in e and re.match(r'S(\d{3})', e.split('/', 1)[1])
              and states.get('S' + re.match(r'S(\d{3})', e.split('/', 1)[1]).group(1)) == 'done']
    rows = []
    for e in closed:
        n, b = elf_files(os.path.join(a.tuning, e))
        if n:
            rows.append((e, n, b, du(os.path.join(a.tuning, e))))
    print(f'closed steps\' scratch entries read: {len(closed)}')
    print(f'entries holding ELF binaries: {len(rows)}')
    print(f'ELF files: {sum(r[1] for r in rows)}, {sum(r[2] for r in rows)} bytes ({gb(sum(r[2] for r in rows))} GB)')
    print(f'those entries whole (du): {sum(r[3] for r in rows)} bytes ({gb(sum(r[3] for r in rows))} GB)')
    print('ELF files per entry, sorted: ' + ' '.join(str(r[1]) for r in sorted(rows, key=lambda r: -r[1])))
    if a.listing:
        with open(a.listing, 'w') as f:
            f.write('entry\telf files\telf bytes\tentry bytes\n')
            for r in rows:
                f.write('\t'.join(str(x) for x in r) + '\n')
    return 0


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--repo')
    ap.add_argument('--tuning', required=True)
    ap.add_argument('--archive')
    ap.add_argument('--table')
    ap.add_argument('--split', action='append')
    ap.add_argument('--records')
    ap.add_argument('--listing')
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--elf', action='store_true')
    ap.add_argument('files', nargs='*')
    a = ap.parse_args(argv)
    split = tuple(a.split or ('coord',))
    ents = entries(a.tuning, split)
    index = t358.name_index(a.tuning, ents, split)
    if a.check:
        bad = 0
        for f in a.files:
            named = sorted(t358.names_in(open(f, encoding='utf-8', errors='replace').read(), index))
            bad += bool(named)
            print(f'{f}\t{len(named)} entries named' + (': ' + ' '.join(named) if named else ''))
        print(f'{len(a.files)} files read against {len(ents)} entries; {bad} name an entry')
        return 1 if bad else 0
    if a.elf:
        return elf_census(a, ents)
    src = a.records or a.repo
    print('commit ' + run('git', '-C', src, 'rev-parse', 'HEAD').strip())
    print('read ' + datetime.datetime.now().strftime('%Y-%m-%d %H:%M %Z').strip())
    size = {e: du(os.path.join(a.tuning, e)) for e in ents}
    status = table_status(a.table)
    rec_class = {}
    if a.records:
        files = [p for p in t358.tracked_files(a.records)]
        recs = t358.records_of(a.records, files, ents, index)
        states = t358.step_states(a.records)
        for e in ents:
            r = recs[e]
            if t358.open_namers(r, states):
                rec_class[e] = 'open'
            elif any(re.match(r'adocs/plan_done/', x) for x in r):
                rec_class[e] = 'done step'
            elif any(not x.startswith('commit ') for x in r):
                rec_class[e] = 'other file'
            elif r:
                rec_class[e] = 'commit only'
            else:
                rec_class[e] = 'none'
    total = sum(size.values())
    print(f'\n## The run directory: {len(ents)} entries ({sum(1 for e in ents if "/" not in e)} at the top, '
          f'{sum(1 for e in ents if "/" in e)} under {", ".join(s + "/" for s in split)}), {gb(total)} GB\n')
    print('kind\tentries\tGB')
    kinds = collections.defaultdict(list)
    for e in ents:
        kinds[kind_of(a.tuning, e, split)].append(e)
    for k, es in sorted(kinds.items(), key=lambda kv: -sum(size[e] for e in kv[1])):
        print(f'{k}\t{len(es)}\t{gb(sum(size[e] for e in es))}')
    print('\nmonth of the entry\'s own mtime\tentries\tGB')
    months = collections.defaultdict(list)
    for e in ents:
        months[datetime.datetime.fromtimestamp(os.lstat(os.path.join(a.tuning, e)).st_mtime)
               .strftime('%Y-%m')].append(e)
    for m in sorted(months):
        print(f'{m}\t{len(months[m])}\t{gb(sum(size[e] for e in months[m]))}')
    print('\nS358 status (committed reading)\tentries\tGB')
    by = collections.defaultdict(list)
    for e in ents:
        by[status.get(e, 'new since the reading')].append(e)
    for s, es in sorted(by.items(), key=lambda kv: -sum(size[e] for e in kv[1])):
        print(f'{s}\t{len(es)}\t{gb(sum(size[e] for e in es))}')
    gone = [e for e in status if e not in size]
    print(f'listed by the reading and absent today\t{len(gone)}\t-')
    whole = by.get('archived whole', [])
    print(f'\n`archived whole` entries today: {len(whole)}, {gb(sum(size[e] for e in whole))} GB; '
          f'of them over 100000000 bytes: {sum(1 for e in whole if size[e] > 100_000_000)}, '
          f'{gb(sum(size[e] for e in whole if size[e] > 100_000_000))} GB; '
          f'under {split[0]}/: {sum(1 for e in whole if "/" in e)}, {gb(sum(size[e] for e in whole if "/" in e))} GB')
    if rec_class:
        print('\nwhat a record names (S358 rules, at the commit above)\tentries\tGB')
        rb = collections.defaultdict(list)
        for e in ents:
            rb[rec_class[e]].append(e)
        for s in ('open', 'done step', 'other file', 'commit only', 'none'):
            es = rb.get(s, [])
            print(f'{s}\t{len(es)}\t{gb(sum(size[e] for e in es))}')
        print('\nS358 status by record class (entries)')
        cols = ('open', 'done step', 'other file', 'commit only', 'none')
        print('status\t' + '\t'.join(cols))
        for s in sorted(by):
            print(s + '\t' + '\t'.join(str(sum(1 for e in by[s] if rec_class[e] == c)) for c in cols))
    under = collections.defaultdict(list)
    for e in ents:
        if '/' in e:
            m = re.match(r'S(\d{3})', e.split('/', 1)[1])
            st = 'no step id'
            if m and a.records:
                st = t358.step_states(a.records).get('S' + m.group(1), 'no step file')
            under[st].append(e)
    print(f'\n{split[0]}/ entries by the state of the step in their name\tentries\tGB')
    for s, es in sorted(under.items()):
        print(f'{s}\t{len(es)}\t{gb(sum(size[x] for x in es))}')
    if a.repo:
        print('\n## Worktrees of the repository (git worktree list), the main checkout apart\n')
        print('worktree\tGB\tbranch\thead\tancestor of the main HEAD\tdirty paths')
        main_head = run('git', '-C', a.repo, 'rev-parse', 'HEAD').strip()
        for w in worktrees(a.repo):
            p = w['worktree']
            if os.path.realpath(p) == os.path.realpath(a.repo):
                continue
            head = w.get('HEAD', '')
            anc = subprocess.run(['git', '-C', a.repo, 'merge-base', '--is-ancestor', head, main_head]).returncode == 0
            dirty = len(run('git', '--no-optional-locks', '-C', p, 'status', '--porcelain').splitlines()) \
                if os.path.isdir(p) else '-'
            where = 'reference build' if os.sep + '.ref-builds' + os.sep in p else 'beside the repository'
            br = w.get('branch', 'detached').replace('refs/heads/', '')
            print(f'{where}: {os.path.basename(p)}\t{gb(du(p)) if os.path.isdir(p) else "-"}\t{br}\t{head[:8]}\t'
                  f'{"yes" if anc else "no"}\t{dirty}')
        print('\n## Untracked builds and books in the main checkout\n')
        print('path\tGB\tmtime')
        for name in sorted(os.listdir(a.repo)):
            p = os.path.join(a.repo, name)
            if name.startswith('build') and os.path.isdir(p):
                mt = datetime.datetime.fromtimestamp(os.lstat(p).st_mtime).strftime('%Y-%m-%d')
                print(f'{name}/\t{gb(du(p))}\t{mt}')
        tracked = set(run('git', '-C', a.repo, 'ls-files', '--', 'books').split())
        books = os.path.join(a.repo, 'books')
        for name in sorted(os.listdir(books)):
            rel = 'books/' + name
            mt = datetime.datetime.fromtimestamp(os.lstat(os.path.join(books, name)).st_mtime).strftime('%Y-%m-%d')
            print(f'{rel}{" (tracked)" if rel in tracked else ""}\t{du(os.path.join(books, name)) / 1e9:.3f}\t{mt}')
    if a.archive:
        names = os.listdir(a.archive)
        kinds = collections.Counter('tar.xz' if n.endswith('.tar.xz') else 'sha256' if n.endswith('.sha256')
                                    else 'other' for n in names)
        total_a = sum(os.lstat(os.path.join(a.archive, n)).st_size for n in names)
        newest = max(os.lstat(os.path.join(a.archive, n)).st_mtime for n in names)
        print('\n## The owner\'s archive (its path is machine-local and not printed)\n')
        print(f'files {len(names)}: ' + ', '.join(f'{k} {v}' for k, v in sorted(kinds.items())) +
              f'; {total_a / 1e6:.1f} MB; newest mtime '
              f'{datetime.datetime.fromtimestamp(newest).strftime("%Y-%m-%d %H:%M")}')
        print('sidecars not checked here: S358\'s `--verify` and `sha256sum -c` are what read them')
    if a.listing:
        with open(a.listing, 'w') as f:
            f.write('entry\tbytes\tkind\tS358 status\trecord class\n')
            for e in ents:
                f.write(f'{e}\t{size[e]}\t{kind_of(a.tuning, e, split)}\t{status.get(e, "new since the reading")}'
                        f'\t{rec_class.get(e, "-")}\n')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
