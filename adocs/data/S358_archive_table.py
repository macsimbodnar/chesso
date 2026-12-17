#!/usr/bin/env python3
"""What under `.tuning/` is large, who names and reads it, and whether the owner's archive holds it.

    python3 -I adocs/data/S358_archive_table.py TUNING ARCHIVE [--repo DIR] [--hold FILE]
        [--rulings FILE] [--split NAME]... [--min-bytes N] [--cache FILE]
        [--candidates | --manifest ENTRY... | --verify UNIT... [--allow-binaries]]
    python3 -I adocs/data/S358_archive_table.py --self-test

TUNING is a checkout's `.tuning/` directory and ARCHIVE the owner's archive
folder (DEC-235; its path on a machine is in `.moltke.local.md`). Both are
arguments, so the table is taken on either machine. Output goes to stdout;
nothing is written anywhere but the cache, and nothing is moved or deleted.
MB is 1000000 bytes, throughout.

THE ENTRY AND THE UNIT. An entry is a top-level entry of TUNING, a directory
or a loose file, except a directory named by `--split` (default `coord`), whose
own entries are entries instead: it holds the hand-backs and runs of many steps.
An entry's size is du's: allocated blocks, every inode once, no symlink
followed, which is what removing it frees. An entry over `--min-bytes`
(100000000) is a unit, in the table's first section, and only a unit can be a
removal candidate; the others are the second section.

THE RECORD. A tracked file of `--repo` or a commit message on its HEAD that
names the entry: `.tuning/<entry>`, a path under it or a glob over it
(`.tuning/*` and `.tuning/coord/*` name nothing), for `<split>/S<nnn>_files`
the `.tuning/<split>/S<nnn>/` its records were written with in a worktree
(`aliases_of`), or the entry's own name alone, when ten characters or more, as
a token (`bare_candidates`). S358's own outputs and step file are not records,
nor S406's step file (S406's records under `adocs/data/` are), nor
`adocs/plan.md`, `adocs/status.md` and `adocs/decisions.md`, which the
coordinator rewrites at every close with lists copied from the step files, nor
`adocs/register.md`, which `tools/register.py` writes from them (S438).

THE READ. A tracked script, `*.py` or `*.sh` at the top level or under
`adocs/data/`, `tools/` or `tests/`, reads an entry when its code names it by
the record's rules: in Python every string literal outside a docstring or an
expression statement, each alone and those of one logical line joined by `/`
(so `os.path.join(root, '.tuning', 's380', 'ledger.tsv')` names `s380`); in
shell every line that is not a comment line. A test, under `tests/`, joins its
paths under a planted root, so in a test a literal names an entry only alone.
A comment or a docstring is a mention, a record and no more. A script also
reads what a tracked `.txt`, `.tsv`, `.md`, `.csv` or `.json` file tied to it
by name names, by the record's rules or as a relative path that runs through
the entry (`coord/S263_files/run_s263`). Two ties (`tied_files`): the file
beside it with its stem, its output, which names what it read
(`S347_machine_hours.txt` beside `S347_machine_hours.py`, `S124_adjudication.txt`
beside `S124_adjudication.py`); and, in Python, a name it makes by joining an
element of a fixed list of string literals to a suffix (`list_joins`:
`RUNS = ('S097_v1', ...)` and `f'{run}_sprt_pairs.txt'` make
`S097_v1_sprt_pairs.txt`, whose `out` line S258_reread.py opens), found in the
script's own directory or directly in `adocs/data/`. A file named by one whole
literal is not tied: a script names its own output so to skip it
(`OWN_OUTPUT`), and names like `README.md` recur. A `.log` or `.out` beside a
script is the console of the run it started (`S236_v2_sprt.log` beside
`S236_v2_sprt.sh`, whose banner names the run directory it wrote): a copy of
the run's own output, not a reading drawn from it, so not a read. Not seen: a
path given at run time, as an argument (S380_causes.py's `--run`,
S105_pairs.py's PGN), from the environment or from a walk whose output is not
tied to the script; scripts elsewhere or in another language; untracked
scripts. `--candidates` lists, per candidate, the tracked files that name it,
which is where such a reading shows. A read entry is held, the script named as
the reason.

THE LINK. A symlink anywhere under TUNING whose target, as the link reads it,
lies in another entry holds that entry: removing it would leave the link
dangling. A unit that holds a symlink is never `archived whole` (below), so a
link always sits in an entry that stays.

THE RULINGS. `--rulings FILE` is the owner's rulings on finished readings,
one line each, `holder<TAB>unit<TAB>ruling<TAB>decision`: the holder a
script's tracked path or `links from <entry>`, the unit as the table names it,
`final` or `kept`, and the decision's id (`adocs/data/S424_rulings.tsv`,
DEC-414). A unit's hold is dropped only when every reason is a read or a link
that a `final` line names for that unit and no `kept` line names the same
pair (`release`); one reason left keeps every reason. A hold-list line is no
reading, and `open` and `marker` stand whatever the rulings say. A line that
is not four fields, or names another ruling, a decision not `DEC-<n>` or a
holder that is neither, stops the table.

HELD. A regular file is held when an archive in ARCHIVE holds a regular member
with its size and sha256 at its own path, rooted at `.tuning/` or bare, or,
from 1024 bytes up, at any path (some archives hold renamed copies; short files
recur, 608 members of 13 bytes share one digest). Each archive's sidecar is
checked as `sha256sum -c` reads it inside the folder: one line, the file named
bare, its digest. An archive holds files: empty directories are not restored.

THE STATUS, the first that applies: `hold` (the `--hold` list, a read, a
link, unless released by `--rulings`), `open` (the step in its name is not
done, or a step file in `plan_current/` or `plan_todo/` names it), `marker` (a
`RUNNING.md` or `NO_COMPILE` inside), `not a run` (second section only, `is_run`: under `coord/`
no `.pgn` and no console fastchess wrote, so hand-back material, gate, suite,
bench and mutation logs; at the top level no `.pgn`, `.log`, `.console` or
`.out`, or a name starting `gate` or `mutation`), `no record`, `not archived`
(no file held), `sidecar fails` (an archive holding its files fails), `archived
in part` (a regular file no archive holds that is not a binary, or a symlink
or special file), `archived whole` (every regular file held, binaries apart:
an executable or library by its first bytes, ELF, Mach-O or ar).

THE MODES. The table, by default. `--candidates`: the units that read
`archived whole`, every file held (A1) and binaries apart (A2), each with its
archives and their sha256, the check to run before a removal, and per unit the
tracked files that name it, the rulings that released it and its restore
(`restore_command`): from the checkout's root, `tar -xJf "$ARCHIVE/NAME" -C
.tuning UNIT` for an archive whose members are named from `.tuning/`'s top,
`tar -xJf "$ARCHIVE/NAME" .tuning/UNIT` for one that names them
`.tuning/...` (`./.tuning/UNIT` for `./.tuning/...`); tar takes a directory's
name for every member under it, and a unit held across several archives gets
one restore from each. A restore puts back files only. `--manifest ENTRY`: what an archive of the entry takes, for
`tar -T`. `--verify UNIT` (`./UNIT` and `UNIT/` are the same unit; a path out
of TUNING, or one that passes through a symlink at all, is refused with exit 2,
as by `--manifest`, and every unit is refused or found before any archive is
read): every entry of the unit against the archives whose sidecars pass, each
file hashed whole; it exits 1 on a file no archive holds (a binary
too, unless `--allow-binaries`), a differing or changed file, or a symlink or
special file. Run it on every unit just before removing it.
"""

import argparse
import ast
import contextlib
import datetime
import hashlib
import io
import json
import os
import posixpath
import re
import stat
import subprocess
import sys
import tarfile
import tempfile
import tokenize

MIN_BYTES = 100_000_000
SPLIT = ('coord',)
MARKERS = ('RUNNING.md', 'NO_COMPILE')
# Not records: S358's own outputs and step file; and the plan's shared views, which the coordinator
# rewrites at every close with lists copied from step files, so a reading taken before the commit that
# rewrites them would be stale at that commit. What they copy, the step files hold.
EXCLUDE = (re.compile(r'^adocs/data/S358_'), re.compile(r'^adocs/plan_[a-z]+/S358_'),
           re.compile(r'^adocs/(plan|status|decisions)\.md$'))
# S406's step file, which settles what S358 left held or unnamed and names the entries it settles: an open
# step's record would keep a unit off the list, and its sections name runs it classes. Its records under
# `adocs/data/` (the runs it names and archives, the trees it rebuilds, its rulings) stay records.
EXCLUDE += (re.compile(r'^adocs/plan_[a-z]+/S406_'),)
# S438's register, a view generated from `decisions.md` and the step files whose goals it copies, rewritten at
# every decision and step move: what it copies, the step files hold (DEC-403 (3)). Its script stays a read.
EXCLUDE += (re.compile(r'^adocs/register\.md$'),)
BARE_MIN = 10
CONTENT_MIN = 1024
PLAN_DIRS = (('plan_done', 'done'), ('plan_current', 'current'), ('plan_todo', 'todo'))
STEP_IN_NAME = re.compile(r'(?:^|[^A-Za-z0-9])[sS](\d{3,4})(?!\d)')
TUNING_PATH = re.compile(r'\.tuning/([A-Za-z0-9_.+\-/]*)([*{]?)')
TOKEN = re.compile(r'[A-Za-z0-9_.\-]+')
REL_PATH = re.compile(r'(?<![A-Za-z0-9_.\-/])[A-Za-z0-9_.\-]+(?:/[A-Za-z0-9_.\-]+)+')
SCRIPT_DIRS = ('adocs/data/', 'tools/', 'tests/')
SCRIPT_SUFFIXES = ('.py', '.sh')
OUTPUT_SUFFIXES = ('.txt', '.tsv', '.md', '.csv', '.json')
CONSOLE_SUFFIXES = ('.log', '.console', '.out')
FASTCHESS_MARK = re.compile(rb'Started game|Finished game|fastchess --- ')
GATE_PREFIXES = ('gate', 'mutation')
FSTRING_PARTS = tuple(getattr(tokenize, n) for n in ('FSTRING_START', 'FSTRING_END') if hasattr(tokenize, n))
FSTRING_MIDDLE = getattr(tokenize, 'FSTRING_MIDDLE', -1)
CHUNK = 1 << 20


# ------------------------------------------------------------------------------- the disk

def disk_usage(path, seen):
    """du's figure for path: allocated bytes of every inode not yet in seen, no symlink followed."""
    total = 0
    st = os.lstat(path)
    key = (st.st_dev, st.st_ino)
    if key not in seen:
        seen.add(key)
        total += st.st_blocks * 512
    if stat.S_ISDIR(st.st_mode):
        with os.scandir(path) as it:
            for entry in it:
                total += disk_usage(entry.path, seen)
    return total


def regular_files(path):
    """(relative path, apparent size) of every regular file under path, or path itself if it is one."""
    st = os.lstat(path)
    if stat.S_ISREG(st.st_mode):
        return [('', st.st_size)]
    out = []
    if not stat.S_ISDIR(st.st_mode):
        return out
    for root, dirs, files in os.walk(path):
        dirs.sort()
        for name in sorted(files):
            full = os.path.join(root, name)
            fst = os.lstat(full)
            if stat.S_ISREG(fst.st_mode):
                out.append((os.path.relpath(full, path), fst.st_size))
    return out


def odd_entries(path):
    """What an archive of regular files does not hold: symlinks and special files (path itself, as '',
    if it is one), and empty directories ('.' for path itself)."""
    st = os.lstat(path)
    if not (stat.S_ISREG(st.st_mode) or stat.S_ISDIR(st.st_mode)):
        return [''], []
    odd, empty = [], []
    if stat.S_ISREG(st.st_mode):
        return odd, empty
    for root, dirs, files in os.walk(path):
        for name in dirs + files:
            full = os.path.join(root, name)
            fst = os.lstat(full)
            if not (stat.S_ISREG(fst.st_mode) or stat.S_ISDIR(fst.st_mode)):
                odd.append(os.path.relpath(full, path))
        if not dirs and not files:
            empty.append(os.path.relpath(root, path))
    return sorted(odd), sorted(empty)


def has_marker(path):
    if not os.path.isdir(path) or os.path.islink(path):
        return None
    for _root, _dirs, files in os.walk(path):
        for m in MARKERS:
            if m in files:
                return m
    return None


def entries_of(tuning, min_bytes, split):
    """The units and the entries under the threshold, each (relative name, disk bytes), largest first,
    and each split directory's remainder: its own blocks and its entries under the threshold."""
    units, smalls, rests = [], [], []
    for name in sorted(os.listdir(tuning)):
        full = os.path.join(tuning, name)
        if name in split and os.path.isdir(full) and not os.path.islink(full):
            seen = set()
            rest = disk_usage_self(full, seen)
            for child in sorted(os.listdir(full)):
                b = disk_usage(os.path.join(full, child), seen)
                if b > min_bytes:
                    units.append((name + '/' + child, b))
                else:
                    smalls.append((name + '/' + child, b))
                    rest += b
            rests.append((name, rest))
            continue
        b = disk_usage(full, set())
        if b > min_bytes:
            units.append((name, b))
        else:
            smalls.append((name, b))
    units.sort(key=lambda u: (-u[1], u[0]))
    smalls.sort(key=lambda u: (-u[1], u[0]))
    return units, smalls, rests


def units_of(tuning, min_bytes, split):
    units, _smalls, rests = entries_of(tuning, min_bytes, split)
    return units, rests


def disk_usage_self(path, seen):
    st = os.lstat(path)
    seen.add((st.st_dev, st.st_ino))
    return st.st_blocks * 512


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        while True:
            b = f.read(CHUNK)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def is_run(tuning, entry, split):
    """Whether an entry under the threshold is a run's output. Under a split directory (`coord/`, the
    coordinator's hand-back area: diffs, reviews, gate, suite, bench and mutation logs) only a match is: the
    entry is or holds a `.pgn`, or a `.log`, `.console` or `.out` that fastchess wrote (its first 64 KiB hold
    `Started game`, `Finished game` or fastchess's own `fastchess --- ` prefix). At the top level any `.pgn`,
    `.log`, `.console` or `.out` makes a run (a match, a fit, a screen, a generation), unless the entry's name
    starts with `gate` or `mutation` (the gate's logs, DEC-141). A symlink is no file."""
    full = os.path.join(tuning, entry)
    if os.path.islink(full):
        return False
    under_split = '/' in entry and entry.split('/')[0] in split
    if not under_split and os.path.basename(entry).startswith(GATE_PREFIXES):
        return False
    test = is_match_file if under_split else is_run_file
    if not os.path.isdir(full):
        return test(full)
    for root, _dirs, files in os.walk(full):
        for f in files:
            if test(os.path.join(root, f)):
                return True
    return False


def is_run_file(path):
    if os.path.islink(path) or not os.path.isfile(path):
        return False
    return path.endswith(('.pgn',) + CONSOLE_SUFFIXES)


def is_match_file(path):
    if path.endswith('.pgn'):
        return not os.path.islink(path)
    if not path.endswith(CONSOLE_SUFFIXES) or os.path.islink(path) or not os.path.isfile(path):
        return False
    with open(path, 'rb') as f:
        return FASTCHESS_MARK.search(f.read(65536)) is not None


# ------------------------------------------------------------------------------- the archive

def normalise_member(name):
    p = posixpath.normpath(name)
    while p.startswith('./'):
        p = p[2:]
    if p.startswith('.tuning/'):
        p = p[len('.tuning/'):]
    return p


def check_sidecar(folder, name, digest):
    """'ok', or why `sha256sum -c` run inside the folder would not pass."""
    side = os.path.join(folder, name + '.sha256')
    if not os.path.isfile(side):
        return 'no sidecar'
    with open(side, 'r', encoding='utf-8', errors='replace') as f:
        lines = [ln for ln in f.read().splitlines() if ln.strip()]
    if len(lines) != 1:
        return 'sidecar has %d lines' % len(lines)
    m = re.fullmatch(r'([0-9a-f]{64}) [ *](.+)', lines[0])
    if not m:
        return 'sidecar unreadable'
    if m.group(2) != name:
        return 'sidecar names %s' % m.group(2)
    if m.group(1) != digest:
        return 'digest mismatch'
    return 'ok'


def members_of(path):
    """(members, roots): (normalised path, size, sha256) of every regular member of a tar.xz, read as one
    stream, and the prefixes normalising took off their names: '' for a member named from `.tuning/`'s
    top, as every S358 archive names them, `.tuning/` or `./.tuning/` for one named from the checkout's
    root. A restore names a member as the archive does (restore_command)."""
    out, roots = [], set()
    with tarfile.open(path, 'r|xz') as tf:
        for m in tf:
            if not m.isreg():
                continue
            f = tf.extractfile(m)
            h = hashlib.sha256()
            while True:
                b = f.read(CHUNK)
                if not b:
                    break
                h.update(b)
            n = normalise_member(m.name)
            out.append((n, m.size, h.hexdigest()))
            roots.add(m.name[:len(m.name) - len(n)] if m.name.endswith(n) else '?')
    return out, sorted(roots)


def restore_command(unit, archive):
    """The command, run from the checkout's root with ARCHIVE the folder, that puts the unit's files
    back from one archive: GNU tar extracts every member under the name given. Files only: an empty
    directory or a symlink was never archived, and a file held at another path (`content` in --verify)
    comes back under that path."""
    if len(archive['roots']) != 1 or archive['roots'][0] == '?':
        return None
    root = archive['roots'][0]
    if '.tuning/' in root:
        return 'tar -xJf "$ARCHIVE/%s" %s%s' % (archive['name'], root, unit)
    return 'tar -xJf "$ARCHIVE/%s" -C .tuning %s%s' % (archive['name'], root, unit)


def index_archive(folder, cache_path):
    """Every archive: name, bytes, mtime, sha256, sidecar status, members. Members are cached by the
    archive's own digest, which is taken afresh on every run."""
    cache = {}
    if cache_path and os.path.isfile(cache_path):
        with open(cache_path, 'r', encoding='utf-8') as f:
            cache = json.load(f)
    archives = []
    for name in sorted(os.listdir(folder)):
        full = os.path.join(folder, name)
        if not name.endswith('.tar.xz') or not os.path.isfile(full):
            continue
        digest = sha256_file(full)
        if not isinstance(cache.get(digest), dict):
            members, roots = members_of(full)
            cache[digest] = {'members': members, 'roots': roots}
        archives.append({
            'name': name,
            'bytes': os.path.getsize(full),
            'mtime': os.path.getmtime(full),
            'sha256': digest,
            'sidecar': check_sidecar(folder, name, digest),
            'members': [tuple(m) for m in cache[digest]['members']],
            'roots': list(cache[digest]['roots']),
        })
    others = []
    for name in sorted(os.listdir(folder)):
        full = os.path.join(folder, name)
        if name.endswith('.tar.xz') or name.endswith('.sha256') or not os.path.isfile(full):
            continue
        if os.path.isfile(full + '.sha256'):
            others.append((name, check_sidecar(folder, name, sha256_file(full))))
        else:
            others.append((name, 'no sidecar'))
    if cache_path:
        keep = {a['sha256']: {'members': [list(m) for m in a['members']], 'roots': a['roots']} for a in archives}
        tmp = cache_path + '.tmp'
        with open(tmp, 'w', encoding='utf-8') as f:
            json.dump(keep, f)
        os.replace(tmp, cache_path)
    return archives, others


def holdings(tuning, unit, archives):
    """Which files of the unit some archive holds by size and sha256, and in which archives.

    A file is held by a member at its own path under any root, or, from CONTENT_MIN bytes up, by a
    member at any path: a short file's bytes recur in unrelated runs (608 members of 13 bytes share
    one digest), so a match on content alone says nothing about where a short file went."""
    by_path, by_content = {}, {}
    sizes = set()
    for a in archives:
        for p, size, digest in a['members']:
            by_path.setdefault((p, size, digest), set()).add(a['name'])
            sizes.add(size)
            if size >= CONTENT_MIN:
                by_content.setdefault((size, digest), set()).add(a['name'])
    base = os.path.join(tuning, unit)
    held, unheld, names = [], [], {}
    for rel, size in regular_files(base):
        full = os.path.join(base, rel) if rel else base
        where = None
        if size in sizes:
            digest = sha256_file(full)
            path = posixpath.join(unit, rel.replace(os.sep, '/')) if rel else unit
            where = by_path.get((path, size, digest)) or by_content.get((size, digest))
        if where:
            held.append((rel, size))
            for n in where:
                names[n] = names.get(n, 0) + size
        else:
            unheld.append((rel, size))
    return held, unheld, names


def verify(tuning, unit, archives, allow_binaries=False):
    """Every entry of the unit against the archives whose sidecars pass, every regular file hashed whole.

    A file is matched by path (an archive holds its path, size and sha256), matched by content (from
    CONTENT_MIN bytes, those bytes at another path), differing (an archive holds its path with other
    bytes and the file is not newer than that archive), changed (the same, the file newer), or missing
    (`binary` when it is one). Symlinks and special files are not held; empty directories are reported
    and are no failure, since an archive holds files. Returns the report and whether removal loses
    nothing (binaries apart when allow_binaries)."""
    good = [a for a in archives if a['sidecar'] == 'ok']
    by_path, by_content = {}, {}
    for a in good:
        for p, size, digest in a['members']:
            by_path.setdefault(p, []).append((size, digest, a))
            if size >= CONTENT_MIN:
                by_content.setdefault((size, digest), set()).add(a['name'])
    base = os.path.join(tuning, unit)
    rep = {k: [] for k in ('path', 'content', 'differing', 'changed', 'missing', 'binary', 'odd', 'empty')}
    used = set()
    for rel, size in regular_files(base):
        full = os.path.join(base, rel) if rel else base
        path = posixpath.join(unit, rel.replace(os.sep, '/')) if rel else unit
        digest = sha256_file(full)
        same = by_path.get(path, [])
        exact = [a['name'] for s, d, a in same if s == size and d == digest]
        if exact:
            rep['path'].append(path)
            used.update(exact)
        elif (size, digest) in by_content:   # only members of CONTENT_MIN bytes or more are in it
            rep['content'].append(path)
            used.update(by_content[(size, digest)])
        elif same:
            newer = os.lstat(full).st_mtime > max(a['mtime'] for _, _, a in same)
            rep['changed' if newer else 'differing'].append(path)
        elif is_binary(full):
            rep['binary'].append(path)
        else:
            rep['missing'].append(path)
    odd, empty = odd_entries(base)
    rep['odd'] = [posixpath.join(unit, o) if o else unit for o in odd]
    rep['empty'] = [posixpath.join(unit, e) if e != '.' else unit for e in empty]
    rep['archives'] = sorted(used)
    lost = rep['differing'] or rep['changed'] or rep['missing'] or rep['odd']
    ok = not lost and (allow_binaries or not rep['binary'])
    return rep, ok


BINARY_MAGIC = (b'\x7fELF', b'\xfe\xed\xfa\xce', b'\xfe\xed\xfa\xcf', b'\xce\xfa\xed\xfe',
                b'\xcf\xfa\xed\xfe', b'\xca\xfe\xba\xbe', b'!<arch>\n')


def is_tree(path):
    """A checkout, an export or a build: it holds `.git`, `CMakeCache.txt`, or `CMakeLists.txt` beside
    `src`. An archive of a run's outputs does not take it; whether it can be rebuilt is not shown here."""
    try:
        names = set(os.listdir(path))
    except OSError:
        return False
    return '.git' in names or 'CMakeCache.txt' in names or ('CMakeLists.txt' in names and 'src' in names)


def is_binary(path):
    with open(path, 'rb') as f:
        head = f.read(8)
    return any(head.startswith(m) for m in BINARY_MAGIC)


def manifest(tuning, unit, archives, hold=()):
    """What an archive of the unit takes, as paths relative to TUNING, and what it leaves and why.

    Taken: every regular file no archive holds yet, not on the hold list, outside a tree (`is_tree`),
    that is not an executable or a library by its first bytes. Left: `held`, `hold`, `tree` and
    `binary`, files and bytes each, and the tree roots."""
    held, unheld, _ = holdings(tuning, unit, archives)
    base = os.path.join(tuning, unit)
    left = {'held': [len(held), sum(s for _, s in held)], 'hold': [0, 0], 'tree': [0, 0], 'binary': [0, 0]}
    roots, taken = [], []
    tree_dirs = set()
    if os.path.isdir(base) and not os.path.islink(base):
        for root, dirs, _files in os.walk(base):
            dirs.sort()
            keep = []
            for d in dirs:
                full = os.path.join(root, d)
                if os.path.islink(full):
                    continue
                if is_tree(full):
                    tree_dirs.add(os.path.relpath(full, base))
                    roots.append(posixpath.join(unit, os.path.relpath(full, base).replace(os.sep, '/')))
                else:
                    keep.append(d)
            dirs[:] = keep
        if is_tree(base):
            tree_dirs.add('.')
            roots.append(unit)
    for rel, size in unheld:
        parts = rel.split(os.sep)
        inside = '.' in tree_dirs or any(os.sep.join(parts[:i]) in tree_dirs for i in range(1, len(parts)))
        full = os.path.join(base, rel) if rel else base
        path = posixpath.join(unit, rel.replace(os.sep, '/')) if rel else unit
        if any(path == h or path.startswith(h + '/') for h, _ in hold):
            left['hold'][0] += 1
            left['hold'][1] += size
        elif inside:
            left['tree'][0] += 1
            left['tree'][1] += size
        elif is_binary(full):
            left['binary'][0] += 1
            left['binary'][1] += size
        else:
            taken.append((path, size))
    return sorted(taken), left, sorted(roots)


# ------------------------------------------------------------------------------- the records

def step_of(unit):
    m = STEP_IN_NAME.search(posixpath.basename(unit))
    return 'S' + m.group(1) if m else None


def step_states(repo):
    states = {}
    for d, state in PLAN_DIRS:
        full = os.path.join(repo, 'adocs', d)
        if not os.path.isdir(full):
            continue
        for name in os.listdir(full):
            m = re.match(r'(S\d{3,4})_.*\.md$', name)
            if m:
                states[m.group(1)] = state
    return states


def excluded(path):
    return any(rx.search(path) for rx in EXCLUDE)


def bare_candidates(token):
    """The strings in a token a bare name can be: whole runs of its period-separated parts, ending at
    the token's end or before a period not followed by a letter or digit (`name.log` is another file,
    `name.` ends a sentence). A token is a maximal run of letters, digits, `_`, `-` and `.`."""
    parts = token.split('.')
    out = []
    for i in range(len(parts)):
        for j in range(i, len(parts)):
            if j + 1 < len(parts) and parts[j + 1][:1].isalnum():
                continue
            c = '.'.join(parts[i:j + 1])
            if len(c) >= BARE_MIN:
                out.append(c)
    return out


def ancestors_in(p, paths):
    """The entries p is or lies under, by the path index."""
    found = set()
    while p:
        found |= paths.get(p, set())
        p = posixpath.dirname(p)
    return found


def names_in(text, index):
    """The entries text names: through a `.tuning/` path, a glob over one, or a long enough name alone."""
    found = set()
    for m in TUNING_PATH.finditer(text):
        p = m.group(1)
        if m.group(2):
            # `.tuning/coord/s210_debug_selfplay*.log` names every entry its prefix starts, and a glob
            # inside an entry names it; a glob over a bare directory (`.tuning/*`) names nothing.
            for path, u in index['pairs']:
                if p.startswith(path + '/') or (not p.endswith('/') and p and path.startswith(p)):
                    found.add(u)
            continue
        p = p.rstrip('.')
        found |= ancestors_in(p, index['paths'])
    if index['bare']:
        for m in TOKEN.finditer(text):
            t = m.group(0)
            if len(t) >= BARE_MIN:
                for c in bare_candidates(t):
                    found |= index['bare'].get(c, set())
    return found


def rel_paths_in(text, index):
    """The entries a relative path runs through: `coord/S263_files/run_s263` names `coord/S263_files`."""
    found = set()
    for m in REL_PATH.finditer(text):
        found |= ancestors_in(posixpath.dirname(m.group(0)), index['paths'])
    return found


def aliases_of(tuning, units, split):
    """(path, unit) pairs: every unit's own path, and `<split>/<name>` for a unit `<split>/<name>_files`
    when TUNING has no `<split>/<name>`: a worktree's `.tuning/coord/S119/`, which its records name, was
    copied into the main tree as `coord/S119_files`."""
    out = []
    for u in units:
        out.append((u, u))
        head, _, name = u.partition('/')
        if head in split and name.endswith('_files') and len(name) > len('_files'):
            alias = head + '/' + name[:-len('_files')]
            if not os.path.lexists(os.path.join(tuning, alias)):
                out.append((alias, u))
    return out


def name_index(tuning, entries, split):
    pairs = aliases_of(tuning, entries, split)
    paths, bare = {}, {}
    for path, u in pairs:
        paths.setdefault(path, set()).add(u)
    for u in entries:
        b = posixpath.basename(u)
        if len(b) >= BARE_MIN:
            bare.setdefault(b, set()).add(u)
    return {'pairs': pairs, 'paths': paths, 'bare': bare}


def tracked_files(repo):
    out = subprocess.run(['git', '-C', repo, 'ls-files', '-z'], check=True, capture_output=True).stdout
    return [p for p in out.decode('utf-8', 'replace').split('\0') if p]


def read_text(repo, path):
    """The tracked file's text, or None for a binary, a symlink or a file missing from the work tree."""
    full = os.path.join(repo, path)
    if not os.path.isfile(full) or os.path.islink(full):
        return None
    with open(full, 'rb') as f:
        data = f.read()
    if b'\0' in data[:8192]:
        return None
    return data.decode('utf-8', 'replace')


def records_of(repo, files, entries, index):
    """entry -> sorted records: tracked files, then commits as `commit <sha>`."""
    rec = {u: set() for u in entries}
    for path in files:
        if excluded(path):
            continue
        text = read_text(repo, path)
        if text is None:
            continue
        for u in names_in(text, index):
            rec[u].add(path)
    log = subprocess.run(['git', '-C', repo, 'log', '--format=%h%x1f%B%x1e'], check=True,
                         capture_output=True).stdout.decode('utf-8', 'replace')
    for entry in log.split('\x1e'):
        if '\x1f' not in entry:
            continue
        sha, body = entry.split('\x1f', 1)
        for u in names_in(body, index):
            rec[u].add('commit ' + sha.strip())
    return {u: sorted(rec[u], key=record_order) for u in entries}


def record_order(r):
    if r.startswith('adocs/plan_'):
        rank = 0
    elif r.startswith('adocs/data/'):
        rank = 1
    elif r.startswith('commit '):
        rank = 3
    else:
        rank = 2
    return (rank, r)


def open_namers(records, states):
    out = []
    for r in records:
        m = re.match(r'adocs/(plan_current|plan_todo)/(S\d{3,4})_', r)
        if m:
            out.append(m.group(2))
    return sorted(set(out))


def is_script(path):
    return path.endswith(SCRIPT_SUFFIXES) and ('/' not in path or path.startswith(SCRIPT_DIRS))


def literal_text(s):
    try:
        v = ast.literal_eval(s)
    except (ValueError, SyntaxError):
        return s.lstrip('rRbBuUfF').strip('\'"')
    return v.decode('utf-8', 'replace') if isinstance(v, bytes) else str(v)


def fstring_parts(s):
    """The literal parts of an f-string as Python before 3.12 tokenises it, one STRING token: the text
    between its replacement fields, `{{` and `}}` read as braces (3.12 gives them as FSTRING_MIDDLE). A
    field nested in a format spec (`{x:{w}}`) is not split right, which matters only before 3.12."""
    m = re.match(r'([A-Za-z]*)("""|\'\'\'|"|\')(.*)\2\Z', s, re.S)
    if not m:
        return [s]
    body = m.group(3).replace('{{', '\0').replace('}}', '\1')
    return [x.replace('\0', '{').replace('\1', '}') for x in re.split(r'\{[^{}]*\}', body) if x]


def code_strings(path, text, joined=True):
    """What of a script is code. Shell: every line that is not a comment line. Python: every string
    literal outside a docstring or another statement made of strings alone, each alone, and (joined)
    those of one logical line joined by '/'. A script Python cannot tokenise is read as shell."""
    if path.endswith('.py'):
        try:
            toks = list(tokenize.generate_tokens(io.StringIO(text).readline))
        except (tokenize.TokenError, SyntaxError):
            toks = None
        if toks is not None:
            out, line, only_strings = [], [], True
            for tok in toks:
                if tok.type in (tokenize.NEWLINE, tokenize.ENDMARKER):
                    if line and not only_strings:
                        out.extend(line)
                        if joined:
                            out.append('/'.join(line))
                    line, only_strings = [], True
                elif tok.type == tokenize.STRING and 'f' in re.match(r'[A-Za-z]*', tok.string).group(0).lower():
                    line.extend(fstring_parts(tok.string))
                    only_strings = only_strings and '{' not in tok.string.replace('{{', '')
                elif tok.type == tokenize.STRING:
                    line.append(literal_text(tok.string))
                elif tok.type == FSTRING_MIDDLE:
                    line.append(tok.string)
                elif tok.type in FSTRING_PARTS or tok.type in (tokenize.NL, tokenize.COMMENT, tokenize.INDENT,
                                                                tokenize.DEDENT, tokenize.ENCODING):
                    pass
                else:
                    only_strings = False
            return out
    return [ln for ln in text.splitlines() if not ln.lstrip().startswith('#')]


def is_test(path):
    return path.startswith('tests/')


def field_suffixes(s):
    """The text after each replacement field of an f-string written as one STRING token (Python before
    3.12; 3.12 gives it as an FSTRING_MIDDLE after a `}`): `f'{run}_sprt_pairs.txt'` gives
    `_sprt_pairs.txt`."""
    m = re.match(r'([A-Za-z]*)("""|\'\'\'|"|\')(.*)\2\Z', s, re.S)
    if not m:
        return []
    body = m.group(3).replace('{{', '\0').replace('}}', '\1')
    return [x.replace('\0', '{').replace('\1', '}') for x in re.split(r'\{[^{}]*\}', body)[1:] if x]


def list_joins(path, text):
    """The names a Python script makes by joining an element of a fixed list to a suffix: an element is
    a string literal of a bracketed display holding string literals and commas alone (`RUNS = ('S097_v1',
    'S236_v2')`), a suffix the text after a replacement field of an f-string (`f'{run}_sprt_pairs.txt'`),
    a literal right after `+` (`run + '_sprt_pairs.txt'`) or the rest of a literal that starts with `%s`
    or `{}`. Every element is joined to every suffix; a name holding `/` is dropped. Shell is not read
    this way: no tracked shell script joins a list to a tracked file's name."""
    if not path.endswith('.py'):
        return set()
    try:
        toks = list(tokenize.generate_tokens(io.StringIO(text).readline))
    except (tokenize.TokenError, SyntaxError):
        return set()
    elements, suffixes, stack, prev = set(), set(), [], None
    for tok in toks:
        is_f = tok.type == tokenize.STRING and 'f' in re.match(r'[A-Za-z]*', tok.string).group(0).lower()
        if tok.type == tokenize.STRING and is_f:
            suffixes.update(field_suffixes(tok.string))
        elif tok.type == tokenize.STRING:
            v = literal_text(tok.string)
            if prev is not None and prev.type == tokenize.OP and prev.string == '+':
                suffixes.add(v)
            if v.startswith(('%s', '{}')):
                suffixes.add(v[2:])
        elif tok.type == FSTRING_MIDDLE and prev is not None and prev.type == tokenize.OP and prev.string == '}':
            suffixes.add(tok.string)
        if tok.type == tokenize.OP and tok.string in '([{':
            stack.append({'strings': [], 'other': False, 'comma': False, 'last_string': False})
        elif tok.type == tokenize.OP and tok.string in ')]}' and stack:
            g = stack.pop()
            if g['strings'] and g['comma'] and not g['other']:
                elements.update(g['strings'])
            if stack:
                stack[-1]['other'] = True
                stack[-1]['last_string'] = False
        elif stack and tok.type not in (tokenize.NL, tokenize.NEWLINE, tokenize.COMMENT):
            g = stack[-1]
            if tok.type == tokenize.STRING and not is_f:
                if g['last_string']:
                    g['strings'][-1] += literal_text(tok.string)
                else:
                    g['strings'].append(literal_text(tok.string))
                g['last_string'] = True
            elif tok.type == tokenize.OP and tok.string == ',':
                g['comma'], g['last_string'] = True, False
            else:
                g['other'], g['last_string'] = True, False
        if tok.type not in (tokenize.NL, tokenize.COMMENT):
            prev = tok
    return {e + x for e in elements for x in suffixes if e and x and '/' not in e + x}


def tied_files(path, text, by_base, tracked):
    """Tracked text files a script is tied to by name, the script itself and S358's outputs apart: the
    file beside it with its stem (its output, `S347_machine_hours.txt`, which names what it read), and a
    file whose name it makes from a fixed list (list_joins; `S097_v1_sprt_pairs.txt`, whose `out` line
    S258_reread.py opens), in the script's own directory or directly in `adocs/data/`. A file whose whole
    name is one literal is not tied: a script names its own output that way to skip it
    (`OWN_OUTPUT = 'S258_reread_pairs.txt'`), and a name like `README.md` recurs."""
    out = set()
    stem = path.rsplit('.', 1)[0]
    for ext in OUTPUT_SUFFIXES:
        if stem + ext in tracked and stem + ext != path:
            out.add(stem + ext)
    here = posixpath.dirname(path)
    for name in list_joins(path, text):
        out.update(q for q in by_base.get(name, ()) if q != path and posixpath.dirname(q) in (here, 'adocs/data'))
    return sorted(q for q in out if not excluded(q))


def readers_of(repo, files, index):
    """entry -> sorted readers: a tracked script whose code names it, and `<script> (through <file>)`
    when a tracked text file the script is tied to by name (tied_files) names it or a path inside it.
    A test, under `tests/`, builds its paths under a planted root, so in a test only a literal alone
    names an entry, never the literals of a line joined."""
    reads = {}
    tracked = set(files)
    by_base = {}
    for q in files:
        if q.endswith(OUTPUT_SUFFIXES) and not is_script(q):
            by_base.setdefault(posixpath.basename(q), []).append(q)
    for path in files:
        if not is_script(path) or excluded(path):
            continue
        text = read_text(repo, path)
        if text is None:
            continue
        for s in code_strings(path, text, joined=not is_test(path)):
            for u in names_in(s, index):
                reads.setdefault(u, set()).add(path)
        for out in tied_files(path, text, by_base, tracked):
            t = read_text(repo, out)
            if t is None:
                continue
            for u in names_in(t, index) | rel_paths_in(t, index):
                reads.setdefault(u, set()).add('%s (through %s)' % (path, out))
    return {u: sorted(v) for u, v in reads.items()}


def links_of(tuning, entry_of):
    """(source entry, link path, target entry) for every symlink under TUNING whose target, read as the
    link reads it (relative to the link's directory unless absolute), lies in another entry."""
    roots = sorted({os.path.abspath(tuning), os.path.realpath(tuning)})
    out = []
    for root, dirs, files in os.walk(tuning):
        dirs.sort()
        for name in sorted(dirs + files):
            full = os.path.join(root, name)
            if not os.path.islink(full):
                continue
            target = os.readlink(full)
            absolute = os.path.normpath(target if os.path.isabs(target) else os.path.join(root, target))
            rel = next((os.path.relpath(absolute, r) for r in roots if absolute.startswith(r + os.sep)), None)
            if rel is None:
                continue
            here = os.path.relpath(full, tuning).replace(os.sep, '/')
            src, dst = entry_of(here), entry_of(rel.replace(os.sep, '/'))
            if dst and dst != src:
                out.append((src, here, dst))
    return out


# ------------------------------------------------------------------------------- the hold list

def read_hold(path):
    """(path, reason) per line, `path<TAB>reason`; `#` lines and blanks skipped."""
    out = []
    if not path:
        return out
    with open(path, 'r', encoding='utf-8') as f:
        for n, ln in enumerate(f, 1):
            ln = ln.rstrip('\n')
            if not ln.strip() or ln.startswith('#'):
                continue
            if '\t' not in ln:
                raise SystemExit('%s:%d: no tab between the path and the reason' % (path, n))
            p, reason = ln.split('\t', 1)
            out.append((p.strip().rstrip('/'), reason.strip()))
    return out


def hold_of(unit, hold):
    """The reason a unit is held: it is a held path, lies under one, or contains one."""
    for p, reason in hold:
        if unit == p or unit.startswith(p + '/'):
            return reason
        if p.startswith(unit + '/'):
            return 'holds %s: %s' % (p, reason)
    return None


# ------------------------------------------------------------------------------- the rulings

def read_rulings(path):
    """(holder, unit, ruling, decision) per line, `#` lines and blanks skipped; a line that is not one
    ruling stops the table, so a typo never reads as no ruling at all."""
    out = []
    if not path:
        return out
    with open(path, 'r', encoding='utf-8') as f:
        for n, ln in enumerate(f, 1):
            ln = ln.rstrip('\n')
            if not ln.strip() or ln.startswith('#'):
                continue
            fields = [x.strip() for x in ln.split('\t')]
            if len(fields) != 4:
                raise SystemExit('%s:%d: not holder<TAB>unit<TAB>ruling<TAB>decision' % (path, n))
            holder, unit, ruling, decision = fields
            if not (is_script(holder) or holder.startswith('links from ')):
                raise SystemExit('%s:%d: the holder %s is neither a script nor `links from <entry>`'
                                 % (path, n, holder))
            if ruling not in ('final', 'kept'):
                raise SystemExit('%s:%d: the ruling %s is neither final nor kept' % (path, n, ruling))
            if not re.fullmatch(r'DEC-\d+', decision):
                raise SystemExit('%s:%d: the decision %s is not DEC-<n>' % (path, n, decision))
            out.append((holder, unit.rstrip('/'), ruling, decision))
    return out


def holder_of(reason):
    """The holder a hold's reason names, as a ruling names it: the script of a read, through a tied file
    or not, or `links from <entry>`; None for a hold-list reason."""
    if reason.startswith('read by '):
        return reason[len('read by '):].split(' (through ', 1)[0]
    m = re.fullmatch(r'linked into from (.+) \(\d+ links\)', reason)
    return 'links from ' + m.group(1) if m else None


def release(unit, reasons, rulings):
    """(the reasons that hold the unit, the reasons released with their decisions). Whole or not at all:
    released only when every reason is a read or a link a `final` ruling names for this unit, and no
    `kept` ruling names the same pair."""
    final, kept = {}, set()
    for holder, u, ruling, decision in rulings:
        if u == unit:
            if ruling == 'kept':
                kept.add(holder)
            else:
                final.setdefault(holder, set()).add(decision)
    released = []
    for r in reasons:
        h = holder_of(r)
        if h not in final or h in kept:
            return reasons, []
        released.append('%s, ruled final by %s' % (r, ', '.join(sorted(final[h]))))
    return [], released


# ------------------------------------------------------------------------------- the table

def status_of(row):
    if row['hold']:
        return 'hold'
    if row['open']:
        return 'open'
    if row['marker']:
        return 'marker'
    if row['run'] is False:
        return 'not a run'
    if not row['records']:
        return 'no record'
    if row['held_files'] == 0:
        return 'not archived'
    if any(row['sidecars'][a] != 'ok' for a in row['archives']):
        return 'sidecar fails'
    if row['unheld_other'] or row['odd']:
        return 'archived in part'
    return 'archived whole'


def build_rows(tuning, archive_folder, repo, hold, split, min_bytes, cache, rulings=()):
    units, smalls, rests = entries_of(tuning, min_bytes, split)
    archives, others = index_archive(archive_folder, cache)
    sidecars = {a['name']: a['sidecar'] for a in archives}
    names = [u for u, _ in units] + [s for s, _ in smalls]
    index = name_index(tuning, names, split)
    files = tracked_files(repo)
    records = records_of(repo, files, names, index)
    readers = readers_of(repo, files, index)
    states = step_states(repo)
    known = set(names)

    def entry_of(rel):
        parts = rel.split('/')
        e = parts[0] + '/' + parts[1] if parts[0] in split and len(parts) > 1 else parts[0]
        return e if e in known else None

    linked = {}
    for src, _here, dst in links_of(tuning, entry_of):
        linked.setdefault(dst, {}).setdefault(src, 0)
        linked[dst][src] += 1
    rows = []
    for kind, entries in (('unit', units), ('small', smalls)):
        for u, b in entries:
            full = os.path.join(tuning, u)
            held, unheld, where = holdings(tuning, u, archives)
            odd, empty = odd_entries(full)
            binaries = [(rel, s) for rel, s in unheld if is_binary(os.path.join(full, rel) if rel else full)]
            other = [x for x in unheld if x not in binaries]
            step = step_of(u)
            state = states.get(step, 'none') if step else None
            openers = open_namers(records[u], states)
            opened = []
            if step and state in ('current', 'todo'):
                opened.append('%s is %s' % (step, state))
            if openers:
                opened.append('named by open ' + ', '.join(openers))
            reasons = []
            listed = hold_of(u, hold)
            if listed:
                reasons.append(listed)
            reasons += ['read by ' + r for r in readers.get(u, [])]
            reasons += ['linked into from %s (%d links)' % (s, n) for s, n in sorted(linked.get(u, {}).items())]
            reasons, released = release(u, reasons, rulings)
            row = {
                'unit': u, 'kind': kind, 'bytes': b,
                'files': len(held) + len(unheld),
                'step': step, 'state': state,
                'records': records[u],
                'readers': readers.get(u, []),
                'hold': reasons,
                'released': released,
                'open': '; '.join(opened),
                'marker': has_marker(full),
                'run': None if kind == 'unit' else is_run(tuning, u, split),
                'held_bytes': sum(s for _, s in held), 'held_files': len(held),
                'unheld': sorted(unheld, key=lambda x: (-x[1], x[0])),
                'unheld_bytes': sum(s for _, s in unheld),
                'binaries': binaries, 'unheld_other': sorted(other, key=lambda x: (-x[1], x[0])),
                'odd': odd, 'empty': empty,
                'archives': sorted(where), 'archive_bytes': where, 'sidecars': sidecars,
            }
            row['status'] = status_of(row)
            rows.append(row)
    return rows, rests, archives, others


def mb(b):
    return '%.1f' % (b / 1e6)


def header(args, head, what):
    return ['# %s' % what, '',
            'Written by `adocs/data/S358_archive_table.py`; nothing moved or deleted. MB is 1000000 bytes.',
            'TUNING  %s' % args.tuning,
            'ARCHIVE %s' % args.archive,
            'repo    %s at %s' % (args.repo, head),
            'hold    %s' % (args.hold or '(none)'),
            'rulings %s' % (args.rulings or '(none)'),
            'split   %s; threshold %d bytes' % (', '.join(args.split), args.min_bytes),
            'read    %s' % datetime.datetime.now().astimezone().strftime('%Y-%m-%d %H:%M %Z'), '']


def totals(rows):
    tot = {}
    for r in rows:
        n, b = tot.get(r['status'], (0, 0))
        tot[r['status']] = (n + 1, b + r['bytes'])
    return '; '.join('%s %d, %s MB' % (k, n, mb(b)) for k, (n, b) in sorted(tot.items()))


def render(rows, rests, archives, others, args, head):
    out = header(args, head, "`.tuning/`: what is large, who names and reads it, what the owner's archive holds")
    w = out.append
    w('## The archive folder: %d archives, %s MB' % (len(archives), mb(sum(a['bytes'] for a in archives))))
    w('')
    w('| archive | MB | members | sidecar | sha256 |')
    w('|---|---:|---:|---|---|')
    for a in archives:
        w('| %s | %s | %d | %s | %s |' % (a['name'], mb(a['bytes']), len(a['members']), a['sidecar'], a['sha256']))
    for name, st in others:
        w('| %s | | | %s | |' % (name, st))
    bad = [a['name'] for a in archives if a['sidecar'] != 'ok'] + [n for n, s in others if s != 'ok']
    w('')
    w('Sidecars that fail: %s' % (', '.join(bad) if bad else 'none'))
    w('')
    units = [r for r in rows if r['kind'] == 'unit']
    smalls = [r for r in rows if r['kind'] == 'small']
    w('## Section 1, the units: %d over the threshold, %s MB' % (len(units), mb(sum(r['bytes'] for r in units))))
    w('')
    w('| unit | MB | files | step | state | records | read by | held MB | archives | status |')
    w('|---|---:|---:|---|---|---:|---:|---:|---|---|')
    for r in units:
        w('| %s | %s | %d | %s | %s | %d | %d | %s | %s | %s |' % (
            r['unit'], mb(r['bytes']), r['files'], r['step'] or '-', r['state'] or '-',
            len(r['records']), len(r['readers']), mb(r['held_bytes']), ', '.join(r['archives']) or '-', r['status']))
    for name, rest in rests:
        w('| %s/ under the threshold, in section 2 | %s | | | | | | | | |' % (name, mb(rest)))
    w('')
    w('By status: ' + totals(units))
    w('')
    w('### Each unit')
    for r in units:
        w('')
        w('#### %s' % r['unit'])
        w('')
        w('- %s bytes on disk, %d regular files; step %s (%s); status **%s**' % (
            r['bytes'], r['files'], r['step'] or '-', r['state'] or '-', r['status']))
        for h in r['hold']:
            w('- hold: %s' % h)
        for x in r['released']:
            w('- released: %s' % x)
        if r['open']:
            w('- open: %s' % r['open'])
        if r['marker']:
            w('- marker: %s' % r['marker'])
        w('- records (%d): %s' % (len(r['records']), ', '.join(r['records']) or 'none'))
        for a in r['archives']:
            w('- held in %s: %s MB (sidecar %s)' % (a, mb(r['archive_bytes'][a]), r['sidecars'][a]))
        w('- held %d of %d regular files, %d of %d apparent bytes' % (
            r['held_files'], r['files'], r['held_bytes'], r['held_bytes'] + r['unheld_bytes']))
        if r['binaries']:
            w('- binaries no archive holds: %d files, %d bytes' % (
                len(r['binaries']), sum(s for _, s in r['binaries'])))
        if r['unheld_other']:
            shown = r['unheld_other'][:8]
            w('- other files no archive holds, %d, %d bytes; the largest %d: ' % (
                len(r['unheld_other']), sum(s for _, s in r['unheld_other']), len(shown)) + ', '.join(
                '%s %s' % (rel or posixpath.basename(r['unit']), s) for rel, s in shown))
        if r['odd']:
            w('- symlinks or special files, which no archive holds: %d (%s)' % (
                len(r['odd']), ', '.join(r['odd'][:5]) + (' and more' if len(r['odd']) > 5 else '')))
        if r['empty']:
            w('- empty directories, which an archive of files does not restore: %d' % len(r['empty']))
    w('')
    w('## Section 2, the entries under the threshold: %d, %s MB' % (len(smalls), mb(sum(r['bytes'] for r in smalls))))
    w('')
    w('Never a removal candidate. `not a run`: under `coord/` no `.pgn` and no fastchess console (hand-back material); '
      'at the top level no `.pgn` or log, or a gate or mutation log.')
    w('')
    w('| entry | MB | files | step | state | records | first record | read by | held MB | status |')
    w('|---|---:|---:|---|---|---:|---|---:|---:|---|')
    for r in smalls:
        w('| %s | %s | %d | %s | %s | %d | %s | %d | %s | %s |' % (
            r['unit'], mb(r['bytes']), r['files'], r['step'] or '-', r['state'] or '-', len(r['records']),
            r['records'][0] if r['records'] else '-', len(r['readers']), mb(r['held_bytes']), r['status']))
    w('')
    w('By status: ' + totals(smalls))
    held = [r for r in smalls if r['hold']]
    if held:
        w('')
        w('Held, and why:')
        for r in held:
            w('- %s: %s' % (r['unit'], '; '.join(r['hold'])))
    released = [r for r in smalls if r['released']]
    if released:
        w('')
        w('Released by a ruling, and by which:')
        for r in released:
            w('- %s: %s' % (r['unit'], '; '.join(r['released'])))
    return '\n'.join(out) + '\n'


def count(n, what):
    return '%d %s%s' % (n, what, '' if n == 1 else 's')


def render_candidates(rows, args, head):
    out = header(args, head, 'Removal candidates: the units of `.tuning/` that read `archived whole`')
    w = out.append
    cands = [r for r in rows if r['kind'] == 'unit' and r['status'] == 'archived whole']
    a1 = [r for r in cands if not r['binaries']]
    a2 = [r for r in cands if r['binaries']]
    for title, group, extra in (('A1, every regular file held', a1, False),
                                ('A2, every regular file held but its binaries', a2, True)):
        w('## %s: %d units, %d bytes' % (title, len(group), sum(r['bytes'] for r in group)))
        w('')
        w('| unit | bytes | files held | archives, sha256 |' + (' binaries no archive holds |' if extra else ''))
        w('|---|---:|---:|---|' + ('---|' if extra else ''))
        for r in group:
            arcs = '; '.join('`%s` `%s`' % (a, args.archive_sha[a]) for a in r['archives'])
            line = '| `%s` | %d | %d of %d | %s |' % (r['unit'], r['bytes'], r['held_files'], r['files'], arcs)
            if extra:
                line += ' %s |' % ', '.join('`%s` %d' % (rel or posixpath.basename(r['unit']), s)
                                           for rel, s in r['binaries'])
            w(line)
        w('')
    w('## The units over the threshold that are not candidates')
    w('')
    for r in rows:
        if r['kind'] == 'unit' and r['status'] != 'archived whole':
            w('- `%s`, %d bytes: %s%s%s' % (r['unit'], r['bytes'], r['status'],
                                           (' (' + '; '.join(r['hold']) + ')') if r['hold'] else '',
                                           (' (released: ' + '; '.join(r['released']) + ')') if r['released'] else ''))
    w('')
    w('## The check just before a removal, on exactly the units to be removed')
    w('')
    w('```')
    if a1:
        w('python3 -I adocs/data/S358_archive_table.py TUNING ARCHIVE --verify ' + ' '.join(r['unit'] for r in a1))
    if a2:
        w('python3 -I adocs/data/S358_archive_table.py TUNING ARCHIVE --allow-binaries --verify '
          + ' '.join(r['unit'] for r in a2))
    w('```')
    w('')
    w('It reads every archive whole (no `--cache`), hashes every file, and exits 1 on anything no archive holds.')
    w('')
    w('## Each candidate: the tracked files that name it, and its restore')
    w('')
    w('A reading that takes its run directory as an argument is found by no search of the tree (S380\'s')
    w('`--run`, `S105_pairs.py`, `S267_bins.py`): the files below are the readings and records that name each')
    w('unit, and re-running any of them over a removed unit needs the unit restored first. Each restore runs')
    w('from the checkout\'s root, ARCHIVE the folder, and puts back files only.')
    w('')
    for r in a1 + a2:
        files = [x for x in r['records'] if not x.startswith('commit ')]
        commits = [x for x in r['records'] if x.startswith('commit ')]
        w('### `%s`' % r['unit'])
        w('')
        w('- named by %s%s: %s' % (count(len(files), 'tracked file'),
                                   (' and ' + count(len(commits), 'commit message')) if commits else '',
                                   ', '.join('`%s`' % x for x in files + commits) or 'nothing'))
        for x in r['released']:
            w('- released: %s' % x)
        for a in r['archives']:
            cmd = restore_command(r['unit'], args.archive_by_name[a])
            roots = ' and '.join('`%s`' % (x or '(top)') for x in args.archive_by_name[a]['roots'])
            w('- restore: `%s`' % cmd if cmd else
              '- restore: `%s` names its members from several roots (%s); list it with `tar -tJf`' % (a, roots))
        w('')
    while out[-1] == '':
        out.pop()   # the last block's blank line would end the file with an empty line (`git diff --check`)
    return '\n'.join(out) + '\n'


def render_verify(unit, rep, ok):
    counts = ', '.join('%s %d' % (k, len(rep[k])) for k in
                       ('path', 'content', 'differing', 'changed', 'missing', 'binary', 'odd', 'empty'))
    lines = ['VERIFY %s: %s; archives %s -> %s' % (unit, counts, ', '.join(rep['archives']) or '-',
                                                    'OK' if ok else 'FAIL')]
    for k in ('differing', 'changed', 'missing', 'binary', 'odd'):
        for p in rep[k]:
            lines.append('  %s %s' % (k, p))
    return '\n'.join(lines) + '\n'


def unit_name(arg, tuning, parser):
    """An entry as the table names it: `./unit`, `unit/` and `unit` are one unit. Its real path must be
    its own path under TUNING's real path: a symlink anywhere on the way is refused as `../x` is. One
    that leaves TUNING (`link/dir`) would have `--verify` hash a file outside it; one that stays
    (`B/sub`, B a link to A) would have the report name `B/sub` and removing it delete part of A."""
    u = posixpath.normpath(arg.replace(os.sep, '/'))
    if u in ('.', '..') or u.startswith('../') or u.startswith('/'):
        parser.error('%s is not an entry of TUNING' % arg)
    top = os.path.realpath(tuning)
    real = os.path.realpath(os.path.join(tuning, u))
    if real != os.path.join(top, u):
        parser.error('%s is not an entry of TUNING: it passes through a symlink, its real path is %s'
                     % (arg, real))
    return u


def main(argv):
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    p.add_argument('tuning', nargs='?')
    p.add_argument('archive', nargs='?')
    p.add_argument('--repo', default=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    p.add_argument('--hold')
    p.add_argument('--rulings', help="the owner's rulings on readings: holder<TAB>unit<TAB>ruling<TAB>decision")
    p.add_argument('--split', action='append')
    p.add_argument('--min-bytes', type=int, default=MIN_BYTES)
    p.add_argument('--cache')
    mode = p.add_mutually_exclusive_group()
    mode.add_argument('--candidates', action='store_true', help='print the removal candidates, not the table')
    mode.add_argument('--manifest', action='extend', nargs='+', metavar='ENTRY',
                      help='print the paths an archive of ENTRY takes, one a line, and what it leaves to stderr')
    mode.add_argument('--verify', action='extend', nargs='+', metavar='UNIT',
                      help='hash every file of UNIT against the archives; exit 1 on anything no archive holds')
    p.add_argument('--allow-binaries', action='store_true',
                   help='with --verify: a binary no archive holds is no failure')
    p.add_argument('--self-test', action='store_true')
    args = p.parse_args(argv)
    if args.self_test:
        return self_test()
    if not args.tuning or not args.archive:
        p.error('TUNING and ARCHIVE are required')
    args.split = tuple(args.split) if args.split else SPLIT
    if args.manifest or args.verify:
        # Every unit is refused or found before an archive is read: reading them all takes minutes.
        units = [unit_name(u, args.tuning, p) for u in (args.manifest or args.verify)]
        for unit in units:
            if not os.path.lexists(os.path.join(args.tuning, unit)):
                raise SystemExit('no %s under %s' % (unit, args.tuning))
        archives, _ = index_archive(args.archive, args.cache)
        failed = 0
        for unit in units:
            if args.verify:
                rep, ok = verify(args.tuning, unit, archives, args.allow_binaries)
                sys.stdout.write(render_verify(unit, rep, ok))
                failed += not ok
                continue
            hold = read_hold(args.hold)
            taken, left, roots = manifest(args.tuning, unit, archives, hold)
            for path, _size in taken:
                print(path)
            sys.stderr.write('%s: takes %d files, %d bytes; leaves %s\n' % (
                unit, len(taken), sum(z for _, z in taken),
                ', '.join('%s %d files %d bytes' % (k, left[k][0], left[k][1])
                          for k in ('held', 'hold', 'tree', 'binary'))))
            for r in roots:
                sys.stderr.write('%s: tree %s\n' % (unit, r))
        if args.verify:
            sys.stdout.write('VERIFY-%s %d of %d units\n' % ('FAILED' if failed else 'OK',
                                                            len(units) - failed, len(units)))
        return 1 if failed else 0
    head = subprocess.run(['git', '-C', args.repo, 'rev-parse', '--short', 'HEAD'], check=True,
                          capture_output=True, text=True).stdout.strip()
    rows, rests, archives, others = build_rows(args.tuning, args.archive, args.repo,
                                               read_hold(args.hold), args.split, args.min_bytes, args.cache,
                                               read_rulings(args.rulings))
    if args.candidates:
        args.archive_sha = {a['name']: a['sha256'] for a in archives}
        args.archive_by_name = {a['name']: a for a in archives}
        sys.stdout.write(render_candidates(rows, args, head))
    else:
        sys.stdout.write(render(rows, rests, archives, others, args, head))
    return 0


# ------------------------------------------------------------------------------- self-test

def self_test():
    failures = []
    checks = []

    def check(name, got, want):
        checks.append(name)
        if got != want:
            failures.append('%s: got %r, want %r' % (name, got, want))

    temp_roots = []   # not `roots`: the test binds that name to manifest()'s

    @contextlib.contextmanager
    def confined(tmp):
        """The one directory the test writes in, from before its first write to after its last, and its
        working directory meanwhile: a program it starts, or a relative path, then acts in it and not in
        the caller's directory, which may be a checkout (ctest runs in build/tests)."""
        temp_roots.append(os.path.realpath(tmp))
        here = os.getcwd()
        os.chdir(temp_roots[-1])
        try:
            yield
        finally:
            os.chdir(here)
            temp_roots.pop()

    def inside(path):
        """Every path the test's own helpers write, a link's name and a hard link's source included, is
        checked here before the write: it must lie under the temporary directory as written and with
        every link resolved, or the test stops. What git writes is not checked here: git() runs it in the
        temporary directory and refuses a path argument outside it in four forms (absolute, after
        `--option=`, climbing with `..`, an existing name such as a link; a new name under the test's
        link `up`, such as `up/x`, gets through, which only an added call can make, no cut, and which
        reaches TMPDIR's top), the planted ceiling stops its search for a repository there, and
        git_guard holds its environment. The planted `.gitconfig` once went to `$HOME`, which is the
        temporary home only while planted_git holds."""
        if not temp_roots:
            raise SystemExit('self-test: refused to write %s: no temporary directory' % path)
        for q in (os.path.realpath(path),
                  os.path.join(os.path.realpath(os.path.dirname(path)), os.path.basename(path))):
            if os.path.commonpath([temp_roots[-1], q]) != temp_roots[-1]:
                raise SystemExit('self-test: refused to write %s, outside %s' % (path, temp_roots[-1]))
        return path

    def write(path, data):
        os.makedirs(os.path.dirname(inside(path)), exist_ok=True)
        with open(path, 'wb') as f:
            f.write(data)

    def mkdirs(path):
        os.makedirs(inside(path))

    def link(target, path):
        os.symlink(target, inside(path))

    def hard_link(source, path):
        # The source too: a file outside linked in here would be written through by write().
        os.link(inside(source), inside(path))

    def touch(path, t):
        os.utime(inside(path), (t, t))

    # The whole environment git runs in: the caller's PATH to find it, the planted home, the switches that
    # shut the user's and the system's configuration out, the ceiling that stops git's search for a
    # repository at the temporary directory, and a name to commit under. Nothing else.
    planted_names = ('PATH', 'HOME', 'XDG_CONFIG_HOME', 'GIT_CONFIG_GLOBAL', 'GIT_CONFIG_SYSTEM',
                     'GIT_CONFIG_NOSYSTEM', 'GIT_ATTR_NOSYSTEM', 'GIT_CEILING_DIRECTORIES', 'GIT_AUTHOR_NAME',
                     'GIT_AUTHOR_EMAIL', 'GIT_COMMITTER_NAME', 'GIT_COMMITTER_EMAIL')
    caller_path = []   # the PATH the test was started with, while planted_git holds

    def git_guard():
        """Stops the test before git runs in anything but the planted environment: a variable not planted
        (an inherited GIT_DIR, GIT_INDEX_FILE or GIT_WORK_TREE would take git's writes out of the
        temporary directory), a home outside it, a git configuration not shut out, a ceiling other than
        the temporary directory's parent, or a PATH other than the caller's (the mutant runner counts
        git processes by a `git` it puts first on that PATH)."""
        stray = sorted(k for k in os.environ if k not in planted_names)
        if stray:
            raise SystemExit('self-test: refused to run git with a variable not planted: %s' % ', '.join(stray))
        for k in ('HOME', 'XDG_CONFIG_HOME'):
            v = os.environ.get(k, '')
            if not v or os.path.commonpath([temp_roots[-1], os.path.realpath(v)]) != temp_roots[-1]:
                raise SystemExit('self-test: refused to run git with %s=%s, outside %s' % (k, v, temp_roots[-1]))
        for k, v in (('GIT_CONFIG_GLOBAL', os.devnull), ('GIT_CONFIG_SYSTEM', os.devnull),
                     ('GIT_CONFIG_NOSYSTEM', '1'), ('GIT_ATTR_NOSYSTEM', '1')):
            if os.environ.get(k) != v:
                raise SystemExit('self-test: refused to run git with %s=%s' % (k, os.environ.get(k)))
        if os.environ.get('GIT_CEILING_DIRECTORIES') != os.path.dirname(temp_roots[-1]):
            raise SystemExit('self-test: refused to run git with GIT_CEILING_DIRECTORIES=%s, not %s'
                             % (os.environ.get('GIT_CEILING_DIRECTORIES'), os.path.dirname(temp_roots[-1])))
        if not caller_path or os.environ.get('PATH') != caller_path[-1]:
            raise SystemExit('self-test: refused to run git with PATH=%s, not the caller\'s'
                             % os.environ.get('PATH'))

    def git(*args, **kw):
        """The test's own git: guarded, run in the temporary directory whatever the process's working
        directory, and refused an argument naming a path outside it in four forms: absolute, after
        `--option=`, climbing with `..`, or an existing name such as a link. A new name under an existing
        link (`up/x`, under the test's link `up`) is not resolved and not refused: no cut makes one, only
        an added call, and it reaches TMPDIR's top, where `up` points. A call that loses its
        `-C` or its repository acts on the temporary directory and nothing else."""
        git_guard()
        root = temp_roots[-1]
        for a in args:
            p = a.split('=', 1)[1] if a.startswith('--') and '=' in a else a
            if p.startswith('/') or '..' in p.split('/') or os.path.lexists(os.path.join(root, p)):
                if os.path.commonpath([root, os.path.realpath(os.path.join(root, p))]) != root:
                    raise SystemExit('self-test: refused to run git on %s, outside %s' % (a, root))
        return subprocess.run(['git'] + list(args), check=True, cwd=root, **kw)

    def pack(path, members):
        with tarfile.open(inside(path), 'w:xz') as tf:
            for arcname, data in members:
                ti = tarfile.TarInfo(arcname)
                ti.size = len(data)
                tf.addfile(ti, io.BytesIO(data))
        return sha256_file(path)

    def run_main(argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = main(argv)
        return rc, out.getvalue()

    @contextlib.contextmanager
    def planted_git(tmp):
        """Every git call of the test, its own and the script's, in an environment built from nothing:
        the planted names alone, never the caller's environment less a list, so no inherited variable
        reaches git and it reads the same on any machine. The script's own git calls take the process
        environment as it is, so the guard runs here, before the first of them, and not only in git()."""
        saved = dict(os.environ)
        home = os.path.join(tmp, 'home')
        mkdirs(os.path.join(home, '.config'))
        caller_path.append(saved.get('PATH', os.defpath))
        os.environ.clear()
        os.environ.update(PATH=caller_path[-1], HOME=home,
                          XDG_CONFIG_HOME=os.path.join(home, '.config'), GIT_CONFIG_GLOBAL=os.devnull,
                          GIT_CONFIG_SYSTEM=os.devnull, GIT_CONFIG_NOSYSTEM='1', GIT_ATTR_NOSYSTEM='1',
                          GIT_CEILING_DIRECTORIES=os.path.dirname(temp_roots[-1]),
                          GIT_AUTHOR_NAME='t', GIT_AUTHOR_EMAIL='t@t',
                          GIT_COMMITTER_NAME='t', GIT_COMMITTER_EMAIL='t@t')
        try:
            git_guard()
            yield
        finally:
            os.environ.clear()
            os.environ.update(saved)
            caller_path.pop()

    @contextlib.contextmanager
    def inherited_git(tmp):
        """What a caller's shell or a git hook may carry, which planted_git must not pass on: a
        repository, an index and a work tree of its own, all in the trap, a repository written here by
        hand so no git process has touched it, and configuration given on git's command line."""
        trap = os.path.join(tmp, 'trap')
        write(os.path.join(trap, 'HEAD'), b'ref: refs/heads/main\n')
        mkdirs(os.path.join(trap, 'objects'))
        mkdirs(os.path.join(trap, 'refs', 'heads'))
        mkdirs(os.path.join(trap, 'wt'))
        saved = dict(os.environ)
        os.environ.update(GIT_DIR=trap, GIT_INDEX_FILE=os.path.join(trap, 'index'),
                          GIT_WORK_TREE=os.path.join(trap, 'wt'), GIT_CONFIG_COUNT='1',
                          GIT_CONFIG_KEY_0='user.planted', GIT_CONFIG_VALUE_0='inherited',
                          GIT_CONFIG_PARAMETERS="'user.param'='inherited'")
        try:
            yield trap
        finally:
            os.environ.clear()
            os.environ.update(saved)

    def tree_digest(top):
        """Every name under TOP with its type, size, mtime and bytes: one changed write shows."""
        h = hashlib.sha256()
        for root, dirs, files in os.walk(top):
            dirs.sort()
            for n in sorted(dirs + files):
                q = os.path.join(root, n)
                st = os.lstat(q)
                h.update(('%s %o %d %d\n' % (os.path.relpath(q, top), st.st_mode, st.st_size,
                                             st.st_mtime_ns)).encode())
                if stat.S_ISREG(st.st_mode):
                    with open(q, 'rb') as f:
                        h.update(f.read())
        return h.hexdigest()

    with tempfile.TemporaryDirectory() as tmp, confined(tmp), inherited_git(tmp) as trap, planted_git(tmp):
        trap_before = tree_digest(trap)
        check('the test runs in its temporary directory', os.path.realpath(os.getcwd()), temp_roots[-1])
        tun = os.path.join(tmp, 'tuning')
        # A folder of its own for the unit of empty directories (S440), read below at a line it clears on
        # any filesystem.
        tun_e = os.path.join(tmp, 'tuning_empty')
        arc = os.path.join(tmp, 'archive')
        repo = os.path.join(tmp, 'repo')
        mkdirs(arc)
        pgn = b'[Event "a"]\n' * 4000
        log = b'log line\n' * 3000
        # 11000 bytes, three 4 kB blocks: the run it is the only file of clears the 10000-byte line by that
        # file alone, as it did on ext4 with its directory's 4 kB beside 8 kB; APFS gives a directory no
        # blocks, and at 5500 bytes the run fell under the line there (S440).
        diff = b'diff --git\n' * 1000
        # A run held by path under a `.tuning/` root, one binary left out.
        write(os.path.join(tun, 'sprt_s900_20260101_000000', 'games.pgn'), pgn)
        write(os.path.join(tun, 'sprt_s900_20260101_000000', 'fastchess.log'), log)
        write(os.path.join(tun, 'sprt_s900_20260101_000000', 'engine.bin'), b'\x7fELF' + b'x' * 9000)
        # A run held under a renamed copy, by content alone.
        write(os.path.join(tun, 'sprt_s901_20260102_000000', 'games.pgn'), pgn + b'1')
        # A run whose file changed after it was archived elsewhere: same size, other bytes.
        write(os.path.join(tun, 'sprt_s902_20260103_000000', 'games.pgn'), log[:-1] + b'X')
        # Under the split directory: one unit, one remainder too small to list.
        write(os.path.join(tun, 'coord', 'S903', 'big.log'), b'c' * 20000)
        write(os.path.join(tun, 'coord', 'tiny.txt'), b't')
        # A corpus on the hold list, a run with a marker, a run nobody names, a run of an open step.
        write(os.path.join(tun, 's904', 'corpus.tsv'), b'r' * 20000)
        write(os.path.join(tun, 'sprt_s905_20260105_000000', 'RUNNING.md'), b'm' * 20000)
        write(os.path.join(tun, 'sprt_s906_20260106_000000', 'games.pgn'), b'u' * 20000)
        write(os.path.join(tun, 'sprt_s907_20260107_000000', 'games.pgn'), b'o' * 20000)
        # A loose file at the top level, and one too small, archived at its own path.
        write(os.path.join(tun, 'pool_v9.tsv'), b'p' * 20000)
        write(os.path.join(tun, 'small'), b's')
        # A run whose only archive's sidecar names another file.
        write(os.path.join(tun, 'sprt_s908_20260108_000000', 'games.pgn'), diff)
        # Short files: one at its own archived path, one whose bytes an archive holds elsewhere only.
        write(os.path.join(tun, 'sprt_s900_20260101_000000', 'q1.done'), b'done\n')
        write(os.path.join(tun, 'sprt_s901_20260102_000000', 'q1.done'), b'done\n')
        # Held, open and marker units that an archive holds whole; a whole unit with an empty file and a
        # 1024-byte file held by content; a symlink; a unit in a passing and a failing archive; files
        # changed in place at their archived paths, one newer than the archive and one not.
        g = {n: bytes([48 + n % 70]) * 20000 for n in range(920, 945)}
        write(os.path.join(tun, 's920', 'run.log'), g[920])
        write(os.path.join(tun, 'sprt_s922_20260122_000000', 'games.pgn'), g[922])
        write(os.path.join(tun, 'sprt_s923_20260123_000000', 'games.pgn'), g[923])
        write(os.path.join(tun, 'sprt_s923_20260123_000000', 'RUNNING.md'), b'm2')
        write(os.path.join(tun, 'sprt_s925_20260125_000000', 'games.pgn'), g[925])
        write(os.path.join(tun, 'sprt_s925_20260125_000000', 'empty.done'), b'')
        write(os.path.join(tun, 'sprt_s925_20260125_000000', 'k1024.txt'), b'k' * 1024)
        write(os.path.join(tun, 'sprt_s926_20260126_000000', 'games.pgn'), g[926])
        link('games.pgn', os.path.join(tun, 'sprt_s926_20260126_000000', 'alias.pgn'))
        write(os.path.join(tun, 'sprt_s927_20260127_000000', 'games.pgn'), g[927])
        write(os.path.join(tun, 'sprt_s924_20260124_000000', 'games.pgn'), b'#' * 20000)
        write(os.path.join(tun, 'sprt_s924_20260124_000000', 'old.log'), b'$' * 20000)
        # Read by scripts, mentioned only, linked into; a ten-character name; hard links across two split
        # entries; a unit of empty directories (in a folder of its own); hand-back material and runs under the
        # threshold.
        for n, name in ((930, 'sprt_s930_20260130_000000'), (931, 'sprt_s931_20260131_000000'),
                        (932, 'sprt_s932_20260201_000000'), (933, 'sprt_s933_20260202_000000'),
                        (935, 'sprt_s935_20260204_000000'), (937, 'sprt_s937_20260206_000000'),
                        (941, 'sprt_s941_20260208_000000')):
            write(os.path.join(tun, name, 'games.pgn'), g[n])
        write(os.path.join(tun, 's938', 'x.log'), g[938])
        write(os.path.join(tun, 'coord', 'S934_run', 'pid.log'), b'8' * 500)
        mkdirs(os.path.join(tun, 'coord', 'S936_keep'))
        link(os.path.join(tun, 'sprt_s937_20260206_000000', 'games.pgn'),
                   os.path.join(tun, 'coord', 'S936_keep', 'link.log'))
        mkdirs(os.path.join(tun, 's939'))
        link(os.path.join('..', 'sprt_s941_20260208_000000', 'games.pgn'), os.path.join(tun, 's939', 'rel.log'))
        link('rel.log', os.path.join(tun, 's939', 'self.log'))
        link('/nowhere/at/all', os.path.join(tun, 's939', 'out.log'))
        write(os.path.join(tun, 'coord', 'S928_files', 'run.log'), b'q' * 20000)
        write(os.path.join(tun, 'coord', 'S929a', 'f.log'), b'h' * 20000)
        mkdirs(os.path.join(tun, 'coord', 'S929b'))
        hard_link(os.path.join(tun, 'coord', 'S929a', 'f.log'), os.path.join(tun, 'coord', 'S929b', 'f.log'))
        for d in ('a', 'b', 'c'):
            mkdirs(os.path.join(tun_e, 'emptyish', d))
        write(os.path.join(tun, 'coord', 'S940', 'gate.log'), b'g')
        write(os.path.join(tun, 'coord', 'S941_x.log'), b'Started game 1 of 2\n')
        write(os.path.join(tun, 'coord', 'S946_fit.log'), b'iteration 1 loss 0.08\n')
        write(os.path.join(tun, 'coord', 'S945', 'games.pgn'), b'[Event "b"]\n')
        write(os.path.join(tun, 's942', 'notes.txt'), b'n')
        write(os.path.join(tun, 's943', 'run.log'), b'iteration 1 loss 0.08\n')
        write(os.path.join(tun, 'gate_extra_2026-01-01_s948', '01_prose.log'), b'prose ok\n')
        write(os.path.join(tun, 'mutation_s949.log'), b'killed 3 of 3\n')
        write(os.path.join(tun, 'coord', 'S950', 'notes.txt'), b'n')
        link('notes.txt', os.path.join(tun, 'coord', 'S950', 'link.pgn'))
        link('/nowhere/at/all', os.path.join(tun, 'looselink'))
        link('notes.txt', os.path.join(tun, 's942', 'link.pgn'))
        write(os.path.join(tun, 'sprt_s947_20260210_000000', 'games.pgn'), b'\x07' * 60000)

        a1 = 'chesso_S900_sprt_2026-01-01.tar.xz'
        d1 = pack(os.path.join(arc, a1), [
            ('.tuning/sprt_s900_20260101_000000/games.pgn', pgn),
            ('.tuning/sprt_s900_20260101_000000/fastchess.log', log),
            ('.tuning/sprt_s900_20260101_000000/q1.done', b'done\n')])
        write(os.path.join(arc, a1 + '.sha256'), ('%s  %s\n' % (d1, a1)).encode())
        a2 = 'chesso_S901_sprt_2026-01-02.tar.xz'
        d2 = pack(os.path.join(arc, a2), [('S901_arch/games.pgn', pgn + b'1'),
                                           ('S902_arch/games.pgn', b'q' * len(log))])
        write(os.path.join(arc, a2 + '.sha256'), ('%s  %s\n' % (d2, a2)).encode())
        a3 = 'chesso_S908_sprt_2026-01-08.tar.xz'
        d3 = pack(os.path.join(arc, a3), [('sprt_s908_20260108_000000/games.pgn', diff)])
        write(os.path.join(arc, a3 + '.sha256'), ('%s  /old/place/%s\n' % (d3, a3)).encode())
        a4 = 'chesso_S909_x_2026-01-09.tar.xz'
        d4 = pack(os.path.join(arc, a4), [('x/y', b'y')])
        write(os.path.join(arc, a4 + '.sha256'), ('%s  %s\n' % ('0' * 64, a4)).encode())
        a5 = 'chesso_S910_x_2026-01-10.tar.xz'
        pack(os.path.join(arc, a5), [('x/z', b'z')])
        write(os.path.join(arc, 'README.md'), b'r')
        a6 = 'chesso_S920_x_2026-01-20.tar.xz'
        d6 = pack(os.path.join(arc, a6), [
            ('.tuning/s920/run.log', g[920]),
            ('.tuning/sprt_s922_20260122_000000/games.pgn', g[922]),
            ('.tuning/sprt_s923_20260123_000000/games.pgn', g[923]),
            ('.tuning/sprt_s923_20260123_000000/RUNNING.md', b'm2'),
            ('.tuning/sprt_s925_20260125_000000/games.pgn', g[925]),
            ('.tuning/sprt_s925_20260125_000000/empty.done', b''),
            ('renamed/k1024.txt', b'k' * 1024),
            ('.tuning/small', b's'),
            ('.tuning/sprt_s926_20260126_000000/games.pgn', g[926]),
            ('.tuning/sprt_s927_20260127_000000/games.pgn', g[927]),
            ('.tuning/sprt_s924_20260124_000000/games.pgn', b'%' * 20000),
            ('.tuning/sprt_s924_20260124_000000/old.log', b'&' * 20000),
            ('.tuning/sprt_s930_20260130_000000/games.pgn', g[930]),
            ('.tuning/sprt_s931_20260131_000000/games.pgn', g[931]),
            ('.tuning/sprt_s932_20260201_000000/games.pgn', g[932]),
            ('.tuning/sprt_s933_20260202_000000/games.pgn', g[933]),
            ('.tuning/sprt_s935_20260204_000000/games.pgn', g[935]),
            ('.tuning/sprt_s937_20260206_000000/games.pgn', g[937]),
            ('.tuning/sprt_s941_20260208_000000/games.pgn', g[941]),
            ('.tuning/s938/x.log', g[938]),
            ('.tuning/coord/S928_files/run.log', b'q' * 20000),
            ('.tuning/coord/S945/games.pgn', b'[Event "b"]\n'),
            ('.tuning/sprt_s958_20260308_000000/games.pgn', b'1' * 2000),
            ('elsewhere/q.done', b'done\n')])
        write(os.path.join(arc, a6 + '.sha256'), ('%s  %s\n' % (d6, a6)).encode())
        a7 = 'chesso_S921_x_2026-01-21.tar.xz'
        d7 = pack(os.path.join(arc, a7), [('.tuning/sprt_s927_20260127_000000/games.pgn', g[927])])
        write(os.path.join(arc, a7 + '.sha256'), ('%s  %s\n%s  %s\n' % (d7, a7, d7, a7)).encode())
        a8 = 'chesso_S929_x_2026-01-29.tar.xz'
        d8 = pack(os.path.join(arc, a8), [('x/w', b'w')])
        write(os.path.join(arc, a8 + '.sha256'),
              ('%s  %s\n' % (d8[:63] + ('1' if d8[63] == '0' else '0'), a8)).encode())
        now = os.path.getmtime(os.path.join(arc, a6))
        touch(os.path.join(arc, a6), now - 1000)
        touch(os.path.join(tun, 'sprt_s924_20260124_000000', 'old.log'), now - 5000)
        touch(os.path.join(tun, 'sprt_s924_20260124_000000', 'games.pgn'), now)

        mkdirs(repo)
        for d in ('plan_done', 'plan_current', 'plan_todo'):
            mkdirs(os.path.join(repo, 'adocs', d))
        write(os.path.join(repo, 'adocs', 'plan_done', 'S900_a.md'),
              b'the run: `.tuning/sprt_s900_20260101_000000/games.pgn`.\n')
        write(os.path.join(repo, 'adocs', 'plan_done', 'S901_a.md'), b'sprt_s901_20260102_000000\n')
        write(os.path.join(repo, 'adocs', 'plan_done', 'S902_a.md'), b'(.tuning/sprt_s902_20260103_000000)\n')
        write(os.path.join(repo, 'adocs', 'plan_done', 'S903_a.md'), b'x\n')
        write(os.path.join(repo, 'adocs', 'plan_done', 'S905_a.md'), b'x\n')
        write(os.path.join(repo, 'adocs', 'plan_done', 'S906_a.md'), b'x\n')
        write(os.path.join(repo, 'adocs', 'plan_done', 'S908_a.md'), b'.tuning/sprt_s908_20260108_000000\n')
        write(os.path.join(repo, 'adocs', 'plan_current', 'S907_a.md'), b'x\n')
        write(os.path.join(repo, 'adocs', 'plan_current', 'S922_a.md'), b'x\n')
        write(os.path.join(repo, 'adocs', 'plan_todo', 'S911_a.md'), b'reads .tuning/coord/S903/big.log\n')
        # Near misses that name no unit: a longer stamp, a sibling with a suffix, the bare short name.
        write(os.path.join(repo, 'adocs', 'data', 'S906_near.txt'),
              b'.tuning/sprt_s906_20260106_0000001 sprt_s906_20260106_000000_old '
              b'.tuning/sprt_s906_20260106_000000.log x_sprt_s906_20260106_000000 s904 '
              b'sprt_s906_20260106_000000.log\n')
        write(os.path.join(repo, 'adocs', 'data', 'S905_names.txt'), b'.tuning/sprt_s905_20260105_000000.\n')
        write(os.path.join(repo, 'adocs', 'data', 'S358_self.txt'), b'.tuning/sprt_s906_20260106_000000\n')
        write(os.path.join(repo, 'adocs', 'data', 'S358_self.py'), b'P = ".tuning/sprt_s906_20260106_000000"\n')
        write(os.path.join(repo, 'adocs', 'plan_done', 'S358_x.md'), b'.tuning/sprt_s906_20260106_000000\n')
        # S406's step file, open, names the same run: no record, so no `named by open S406` either.
        write(os.path.join(repo, 'adocs', 'plan_todo', 'S406_x.md'), b'.tuning/sprt_s906_20260106_000000\n')
        for view in ('plan.md', 'status.md', 'decisions.md'):
            write(os.path.join(repo, 'adocs', view),
                  b'- .tuning/sprt_s906_20260106_000000, sprt_s906_20260106_000000\n')
        write(os.path.join(repo, 'adocs', 'data', 'S904_corpus.txt'), b'.tuning/s904/corpus.tsv\n')
        write(os.path.join(repo, 'notes.txt'), b'.tuning/pool_v9.tsv and .tuning/sprt_s907_20260107_000000\n')
        write(os.path.join(repo, 'adocs', 'data', 'S920_names.txt'), (' '.join(
            '.tuning/' + n for n in ('s920', 'sprt_s922_20260122_000000', 'sprt_s923_20260123_000000',
                                     'sprt_s924_20260124_000000', 'sprt_s925_20260125_000000', 'small',
                                     'sprt_s926_20260126_000000', 'sprt_s927_20260127_000000', 's938',
                                     'sprt_s932_20260201_000000', 'sprt_s937_20260206_000000', 'emptyish',
                                     'sprt_s941_20260208_000000', 'coord/S945')) + '\n').encode())
        write(os.path.join(repo, 'adocs', 'data', 'S928.txt'), b'see S928_files/run.log.\n')
        # Scripts: a read in Python code and one through joined literals, a docstring and a comment that
        # only mention, a read in shell code and a comment, a script outside the script directories, a
        # walk whose committed output names what it read.
        write(os.path.join(repo, 'adocs', 'data', 'S930_reader.py'),
              b'"""Reads `.tuning/sprt_s931_20260131_000000/games.pgn`, a docstring: a mention."""\n'
              b'import os\n'
              b'# .tuning/sprt_s931_20260131_000000/games.pgn in a comment is a mention too\n'
              b'P = os.path.join("/x", ".tuning/sprt_s930_20260130_000000/games.pgn")\n'
              b'Q = os.path.join(ROOT, ".tuning", "s938", "x.log")\n')
        write(os.path.join(repo, 'tools', 's932.sh'),
              b'#!/bin/bash\n# reads .tuning/sprt_s933_20260202_000000, a comment\n'
              b'out="/abs/.tuning/sprt_s932_20260201_000000/games.pgn"\n')
        write(os.path.join(repo, 'adocs', 'notes', 'S935.py'), b'P = ".tuning/sprt_s935_20260204_000000/games.pgn"\n')
        write(os.path.join(repo, 'adocs', 'data', 'S933_names.txt'), b'.tuning/sprt_s933_20260202_000000\n')
        # A pre-registered run's script and its console beside it: the console names the run it wrote.
        write(os.path.join(repo, 'adocs', 'data', 'S933_sprt.sh'), b'#!/bin/bash\nOUT="$1" ./fastchess.sh\n')
        write(os.path.join(repo, 'adocs', 'data', 'S933_sprt.log'), b'out: .tuning/sprt_s933_20260202_000000\n')
        write(os.path.join(repo, 'adocs', 'data', 'S934_walk.py'), b'import os\nfor r, d, f in os.walk(T):\n    pass\n')
        write(os.path.join(repo, 'adocs', 'data', 'S934_walk.txt'), b'timing  coord/S934_run/pid.log  [pid]\n')
        # A script tied to data files by name: a fixed list joined to an f-string suffix, its output named
        # by a literal; a name the list does not make; the made name in another directory; the same in shell.
        write(os.path.join(repo, 'adocs', 'data', 'S951_reread.py'),
              b'import os\nHERE = os.path.dirname(__file__)\nRUNS = ("S951_a", "S951_c")\n'
              b'OWN_OUTPUT = "S951_reread_pairs.txt"\n\n\n'
              b'def recorded(run):\n    return open(os.path.join(HERE, f"{run}_sprt_pairs.txt")).read()\n')
        write(os.path.join(repo, 'adocs', 'data', 'S951_a_sprt_pairs.txt'),
              b'out /home/x/.tuning/sprt_s951_20260301_000000\n')
        write(os.path.join(repo, 'adocs', 'data', 'S951_b_sprt_pairs.txt'),
              b'out /home/x/.tuning/sprt_s952_20260302_000000\n')
        write(os.path.join(repo, 'adocs', 'data', 'S951_reread_pairs.txt'),
              b'PGN /home/x/.tuning/sprt_s955_20260305_000000/games.pgn\n')
        write(os.path.join(repo, 'adocs', 'notes', 'S951_a_sprt_pairs.txt'), b'out .tuning/sprt_s956_20260306_000000\n')
        write(os.path.join(repo, 'adocs', 'data', 'S960_loop.sh'),
              b'#!/bin/bash\nfor run in S960_a; do\n  grep out "adocs/data/${run}_sprt_pairs.txt"\ndone\n')
        write(os.path.join(repo, 'adocs', 'data', 'S960_a_sprt_pairs.txt'), b'out .tuning/sprt_s960_20260310_000000\n')
        # The other two joins; two near misses: literals that only concatenate to a name, a list that holds
        # a name as well as literals.
        write(os.path.join(repo, 'adocs', 'data', 'S961_plus.py'),
              b'NAMES = [\n    "S961_a",  # the first\n    "S961_b",\n]\nP = [n + "_rows.tsv" for n in NAMES]\n'
              b'KEYS = ("S962_k",)\nQ = ["%s_cfg.json" % k for k in KEYS]\n')
        write(os.path.join(repo, 'adocs', 'data', 'S961_a_rows.tsv'), b'.tuning/sprt_s961_20260311_000000\n')
        write(os.path.join(repo, 'adocs', 'data', 'S962_k_cfg.json'), b'{"out": ".tuning/sprt_s962_20260312_000000"}\n')
        write(os.path.join(repo, 'adocs', 'data', 'S963_near.py'),
              b'import os\nother = "x"\nRUNS = ("S964_q", other)\nA = [f"{r}_pairs.txt" for r in RUNS]\n'
              b'B = [n for n in os.listdir(".") if n.startswith("S963_")]\nC = [f"{n}zero.txt" for n in B]\n'
              b'KEEP = ("S966_a", "S966_b")\nD = os.path.join("/tmp", "_plain.txt")\n')
        write(os.path.join(repo, 'adocs', 'data', 'S963_zero.txt'), b'.tuning/sprt_s963_20260313_000000\n')
        write(os.path.join(repo, 'adocs', 'data', 'S964_q_pairs.txt'), b'.tuning/sprt_s964_20260314_000000\n')
        write(os.path.join(repo, 'adocs', 'data', 'S966_a_plain.txt'), b'.tuning/sprt_s966_20260316_000000\n')
        # An f-string path; a test's path joined under its planted root, the same code in a tool, a test's
        # whole literal.
        write(os.path.join(repo, 'adocs', 'data', 'S954_f.py'), b'name = "x"\nP = f".tuning/s954_fstring_run/{name}"\n')
        write(os.path.join(repo, 'tests', 'test_s953.py'),
              b'import os\n\n\ndef ledger(root):\n    return os.path.join(root, ".tuning", "s953", "ledger.tsv")\n')
        write(os.path.join(repo, 'tools', 's953_reader.py'),
              b'import os\n\n\ndef ledger(root):\n    return os.path.join(root, ".tuning", "s953", "ledger.tsv")\n')
        write(os.path.join(repo, 'tests', 'test_s957.py'), b'P = ".tuning/s957_whole/x"\n')
        for n in ('sprt_s951_20260301_000000', 'sprt_s952_20260302_000000', 'sprt_s955_20260305_000000',
                  'sprt_s956_20260306_000000', 'sprt_s960_20260310_000000', 's954_fstring_run', 's953', 's957_whole',
                  'sprt_s961_20260311_000000', 'sprt_s962_20260312_000000', 'sprt_s963_20260313_000000',
                  'sprt_s964_20260314_000000', 'sprt_s966_20260316_000000'):
            write(os.path.join(tun, n, 'games.pgn'), b'[Event "r3"]\n')
        # --verify: a file changed at its archived path and nothing else; a short file whose bytes an archive
        # holds only at another path.
        write(os.path.join(tun, 'sprt_s958_20260308_000000', 'games.pgn'), b'2' * 2000)
        touch(os.path.join(tun, 'sprt_s958_20260308_000000', 'games.pgn'), now)
        write(os.path.join(tun, 's959', 'q.done'), b'done\n')
        # A copied hand-back named by its worktree path, one whose alias exists, globs.
        write(os.path.join(tun, 'coord', 'S912_files', 'run.log'), b'k' * 20000)
        write(os.path.join(tun, 'coord', 'S913_files', 'run.log'), b'l' * 20000)
        write(os.path.join(tun, 'coord', 'S913', 'x'), b'x')
        write(os.path.join(tun, 'coord', 's914_debug_selfplay40.log'), b'd' * 20000)
        write(os.path.join(repo, 'adocs', 'plan_done', 'S912_a.md'),
              b'`.tuning/coord/S912/run.log`; logs `.tuning/coord/s914_debug_selfplay*.{log,pgn}`\n'
              b'and everything `.tuning/*`, `.tuning/coord/*`, `.tuning/coord/S913_files/*`\n')
        write(os.path.join(repo, 'adocs', 'data', 'S913_real.txt'), b'the real folder .tuning/coord/S913/x\n')
        # A short name at the end of a sentence; a run of a step not started; a hard link counted once.
        write(os.path.join(tun, 's916', 'a.log'), b'e' * 20000)
        write(os.path.join(repo, 'adocs', 'data', 'S916.txt'), b'Scratch in .tuning/s916.\n')
        write(os.path.join(tun, 'sprt_s917_20260117_000000', 'games.pgn'), b'f' * 20000)
        write(os.path.join(repo, 'adocs', 'plan_todo', 'S917_a.md'), b'x\n')
        write(os.path.join(repo, 'adocs', 'data', 'S917.txt'), b'.tuning/sprt_s917_20260117_000000\n')
        write(os.path.join(tun, 'linked', 'one.log'), b'h' * 20000)
        hard_link(os.path.join(tun, 'linked', 'one.log'), os.path.join(tun, 'linked', 'two.log'))
        # The planted home's file by its own path, never through $HOME: a git that read it would show here.
        write(os.path.join(tmp, 'home', '.gitconfig'), b'[user]\n\tplanted = home\n')
        git('init', '-q', inside(repo))
        git('-C', repo, 'add', '-A')
        git('-C', repo, 'commit', '-q', '-m', 'one\n\nLog | .tuning/coord/S903')
        origins = git('-C', repo, 'config', '--list', '--show-origin', capture_output=True,
                      text=True).stdout.splitlines()
        check('git reads the repository\'s own configuration alone', sorted({o.split('\t')[0] for o in origins}),
              ['file:.git/config'])
        where = git('-C', repo, 'rev-parse', '--absolute-git-dir', '--show-toplevel', '--git-path', 'index',
                    capture_output=True, text=True).stdout.splitlines()
        check('git takes the repository it is pointed at, its index and its work tree, none inherited', where,
              [os.path.join(os.path.realpath(repo), '.git'), os.path.realpath(repo), '.git/index'])
        # From inside the test's own repository, a git call that names none finds none: git runs in the
        # temporary directory whatever the process's working directory, and the ceiling stops its search.
        os.chdir(repo)
        try:
            git('rev-parse', '--git-dir', capture_output=True)
            pinned = 'found the repository of the working directory'
        except subprocess.CalledProcessError:
            pinned = 'found no repository'
        finally:
            os.chdir(temp_roots[-1])
        check('git runs in the temporary directory, whatever the working directory', pinned, 'found no repository')
        hold = os.path.join(tmp, 'hold.tsv')
        write(hold, b'# a comment\n\ns904\tcorpus, DEC-372 (4)\ns920\tkept\ncoord/S936_keep\tkept here\n')

        cache = inside(os.path.join(tmp, 'cache.json'))   # index_archive writes it and its .tmp
        rows, rests, archives, others = build_rows(tun, arc, repo, read_hold(hold), SPLIT, 10000, cache)
        by = {r['unit']: r for r in rows}
        # The unit of empty directories holds no regular file, so its size is its directories' blocks alone:
        # 16384 bytes on ext4, where it was a unit at the 10000 above, and 0 on APFS, where it was an entry
        # under it. Read in its own folder at a line of -1 bytes, it is a unit on both (S440).
        rows_e, _, _, _ = build_rows(tun_e, arc, repo, read_hold(hold), SPLIT, -1, cache)
        by_e = {r['unit']: r for r in rows_e}
        check('a unit of empty directories, at a line every size clears', sorted((u, by_e[u]['kind']) for u in by_e),
              [('emptyish', 'unit')])

        check('units', sorted(u for u in by if by[u]['kind'] == 'unit'), sorted([
            'coord/S903', 'pool_v9.tsv', 's904', 'sprt_s905_20260105_000000', 'sprt_s906_20260106_000000',
            'sprt_s907_20260107_000000', 'sprt_s900_20260101_000000', 'sprt_s901_20260102_000000',
            'sprt_s902_20260103_000000', 'sprt_s908_20260108_000000', 'coord/S912_files', 'coord/S913_files',
            'coord/s914_debug_selfplay40.log', 's916', 'sprt_s917_20260117_000000', 'linked',
            's920', 'sprt_s922_20260122_000000', 'sprt_s923_20260123_000000', 'sprt_s924_20260124_000000',
            'sprt_s925_20260125_000000', 'sprt_s926_20260126_000000', 'sprt_s927_20260127_000000',
            'sprt_s930_20260130_000000', 'sprt_s931_20260131_000000', 'sprt_s932_20260201_000000',
            'sprt_s933_20260202_000000', 'sprt_s935_20260204_000000', 'sprt_s937_20260206_000000',
            'sprt_s941_20260208_000000', 's938', 'coord/S928_files', 'coord/S929a',
            'sprt_s947_20260210_000000']))
        check('entries under the threshold', sorted(u for u in by if by[u]['kind'] == 'small'), sorted([
            'coord/tiny.txt', 'small', 'coord/S913', 'coord/S934_run', 'coord/S936_keep', 's939',
            'coord/S929b', 'coord/S940', 'coord/S941_x.log', 's942', 's943', 'coord/S945', 'coord/S946_fit.log',
            'looselink', 'gate_extra_2026-01-01_s948', 'mutation_s949.log', 'coord/S950',
            'sprt_s951_20260301_000000', 'sprt_s952_20260302_000000', 'sprt_s955_20260305_000000',
            'sprt_s956_20260306_000000', 'sprt_s960_20260310_000000', 's954_fstring_run', 's953', 's957_whole',
            'sprt_s958_20260308_000000', 's959', 'sprt_s961_20260311_000000', 'sprt_s962_20260312_000000',
            'sprt_s963_20260313_000000', 'sprt_s964_20260314_000000', 'sprt_s966_20260316_000000']))
        check('read through a data file a fixed list and an f-string name', by['sprt_s951_20260301_000000']['readers'],
              ['adocs/data/S951_reread.py (through adocs/data/S951_a_sprt_pairs.txt)'])
        check('read through a fixed list joined by +, and by a %s template',
              (by['sprt_s961_20260311_000000']['readers'], by['sprt_s962_20260312_000000']['readers']),
              (['adocs/data/S961_plus.py (through adocs/data/S961_a_rows.tsv)'],
               ['adocs/data/S961_plus.py (through adocs/data/S962_k_cfg.json)']))
        check('no read: a name the list does not make, the made name in another directory',
              (by['sprt_s952_20260302_000000']['readers'], by['sprt_s956_20260306_000000']['readers']), ([], []))
        check('no read: a whole literal names a file (its own output), shell is not joined',
              (by['sprt_s955_20260305_000000']['readers'], by['sprt_s960_20260310_000000']['readers']), ([], []))
        check('no read: a literal outside a list, a list holding a name, a literal not in a suffix\'s place',
              [by[u]['readers'] for u in ('sprt_s963_20260313_000000', 'sprt_s964_20260314_000000',
                                          'sprt_s966_20260316_000000')], [[], [], []])
        check('list joins', sorted(list_joins('a.py', 'X = ("p", "q" "r")\nY = [f"{x}_s.txt" + "_t", "%s_u" % x]\n'
                                                       'Z = ("w")\nV = ("v", g())\n')),
              ['p_s.txt', 'p_t', 'p_u', 'qr_s.txt', 'qr_t', 'qr_u'])
        check('a read through a data file holds',
              (by['sprt_s951_20260301_000000']['status'], by['sprt_s952_20260302_000000']['status']),
              ('hold', 'not archived'))
        check('read through an f-string path', by['s954_fstring_run']['readers'], ['adocs/data/S954_f.py'])
        check('a test joins under a planted root, a tool does not, a whole literal in a test reads',
              (by['s953']['readers'], by['s957_whole']['readers']), (['tools/s953_reader.py'], ['tests/test_s957.py']))
        check('f-string parts before Python 3.12', [fstring_parts('f"{run}_sprt_pairs.txt"'),
                                                    fstring_parts("rf'a{{b}}{c!r:>8}d'"),
                                                    field_suffixes('f"{run}_sprt_pairs.txt"'),
                                                    field_suffixes("rf'a{{b}}{c!r:>8}d'")],
              [['_sprt_pairs.txt'], ['a{b}', 'd'], ['_sprt_pairs.txt'], ['d']])
        check('a loose symlink entry', (by['looselink']['files'], by['looselink']['odd'], by['looselink']['run']),
              (0, [''], False))
        check('trailing period, short name', by['s916']['records'], ['adocs/data/S916.txt'])
        check('step not started', (by['sprt_s917_20260117_000000']['open'],
                                   by['sprt_s917_20260117_000000']['status']), ('S917 is todo', 'open'))
        lk = [os.lstat(os.path.join(tun, 'linked', n)).st_blocks * 512 for n in ('', 'one.log')]
        check('hard link once', by['linked']['bytes'], sum(lk))
        check('hard link across split entries once', (by['coord/S929b']['kind'], by['coord/S929b']['bytes']),
              ('small', os.lstat(os.path.join(tun, 'coord', 'S929b')).st_blocks * 512))
        child = disk_usage(os.path.join(tun, 'coord', 'S903'), set())
        check('split threshold is strict', [any(u == 'coord/S903' for u, _ in units_of(tun, m, SPLIT)[0])
                                            for m in (child, child - 1)], [False, True])
        check('alias', by['coord/S912_files']['records'], ['adocs/plan_done/S912_a.md'])
        check('glob inside a unit, no alias over a real folder', by['coord/S913_files']['records'],
              ['adocs/plan_done/S912_a.md'])
        check('the real folder is not the copy', by['coord/S913']['kind'], 'small')
        check('glob prefix', by['coord/s914_debug_selfplay40.log']['records'], ['adocs/plan_done/S912_a.md'])
        bare_ix = {'pairs': [('coord/S903', 'coord/S903')], 'paths': {'coord/S903': {'coord/S903'}}, 'bare': {}}
        check('bare globs', names_in('`.tuning/*` and `.tuning/coord/*`', bare_ix), set())
        exact = disk_usage(os.path.join(tun, 'sprt_s906_20260106_000000'), set())
        check('threshold is strict', [any(u == 'sprt_s906_20260106_000000' for u, _ in units_of(tun, m, SPLIT)[0])
                                      for m in (exact, exact - 1)], [False, True])
        check('split remainder', rests, [('coord', disk_usage(os.path.join(tun, 'coord'), set())
                                          - sum(r['bytes'] for r in rows if r['unit'].startswith('coord/')
                                                and r['kind'] == 'unit'))])
        check('order', rows[0]['unit'], 'sprt_s900_20260101_000000')
        check('loose file counted', by['pool_v9.tsv']['files'], 1)
        check('ten-character bare name', by['coord/S928_files']['records'], ['adocs/data/S928.txt'])
        check('short bare name is no record', by['s904']['records'], ['adocs/data/S904_corpus.txt'])

        sc = {a['name']: a['sidecar'] for a in archives}
        check('sidecar ok', sc[a1], 'ok')
        check('sidecar path', sc[a3], 'sidecar names /old/place/' + a3)
        check('sidecar digest', sc[a4], 'digest mismatch')
        check('sidecar digest, last digit', sc[a8], 'digest mismatch')
        check('sidecar missing', sc[a5], 'no sidecar')
        check('sidecar of two lines', sc[a7], 'sidecar has 2 lines')
        check('other file', others, [('README.md', 'no sidecar')])
        check('members rooted', sorted(m[0] for m in archives[0]['members']),
              ['sprt_s900_20260101_000000/fastchess.log', 'sprt_s900_20260101_000000/games.pgn',
               'sprt_s900_20260101_000000/q1.done'])

        r = by['sprt_s900_20260101_000000']
        check('s900 held', (r['held_files'], r['files'], r['archives']), (3, 4, [a1]))
        check('s900 binary apart', ([u for u, _ in r['binaries']], r['unheld_other']), (['engine.bin'], []))
        check('s900 status', r['status'], 'archived whole')
        check('s900 step', (r['step'], r['state']), ('S900', 'done'))
        check('s900 record', r['records'], ['adocs/plan_done/S900_a.md'])
        r = by['sprt_s901_20260102_000000']
        check('s901 by content', (r['held_files'], r['archives'], r['status']), (1, [a2], 'archived in part'))
        check('short file by content alone', [u for u, _ in r['unheld_other']], ['q1.done'])
        check('s901 bare name', r['records'], ['adocs/plan_done/S901_a.md'])
        r = by['sprt_s902_20260103_000000']
        check('changed file not held', (r['held_files'], r['files'], r['status']), (0, 1, 'not archived'))
        r = by['coord/S903']
        check('coord open', r['open'], 'named by open S911')
        check('coord records', (len(r['records']), r['records'][0], r['records'][-1][:7]),
              (2, 'adocs/plan_todo/S911_a.md', 'commit '))
        check('coord status', r['status'], 'open')
        r = by['s904']
        check('hold', (r['hold'], r['status']), (['corpus, DEC-372 (4)'], 'hold'))
        check('hold under', hold_of('s904/corpus', read_hold(hold)), 'corpus, DEC-372 (4)')
        check('hold within', hold_of('coord', [('coord/S126', 'open')]), 'holds coord/S126: open')
        check('hold sibling', hold_of('s9041', read_hold(hold)), None)
        check('hold within, sibling', hold_of('s918', [('s9180/x', 'r')]), None)
        r = by['sprt_s905_20260105_000000']
        check('marker', (r['marker'], r['status']), ('RUNNING.md', 'marker'))
        check('trailing period names', r['records'], ['adocs/data/S905_names.txt'])
        r = by['sprt_s906_20260106_000000']
        check('near misses and own output', r['records'], [])
        check('the plan, status and decisions views are no record', [excluded('adocs/' + v) for v in (
            'plan.md', 'status.md', 'decisions.md', 'plan_done/plan.md', 'data/status.md', 'status.md.orig')],
            [True, True, True, False, False, False])
        check("S406's step file is no record, its data files and near names are", [excluded(q) for q in (
            'adocs/plan_todo/S406_x.md', 'adocs/plan_current/S406_x.md', 'adocs/plan_done/S406_x.md',
            'adocs/data/S406_unnamed_runs.tsv', 'adocs/plan_todo/S4060_x.md', 'tests/adocs/plan_todo/S406_x.md',
            'adocs/plan_todo/S405_x.md', 'adocs/plan_todo/S407_x.md')],
            [True, True, True, False, False, False, False, False])
        check("S438's register is no record, its script and near names are", [excluded(q) for q in (
            'adocs/register.md', 'adocs/register.md.orig', 'tests/adocs/register.md', 'adocs/data/register.md',
            'tools/register.py', 'adocs/specs.md')],
            [True, False, False, False, False, False])
        check('no record', r['status'], 'no record')
        r = by['sprt_s907_20260107_000000']
        check('open step', (r['open'], r['status']), ('S907 is current', 'open'))
        r = by['pool_v9.tsv']
        check('loose file', (r['step'], r['records'], r['status']), (None, ['notes.txt'], 'not archived'))

        # hold, open and marker win over a whole archive; whole and in part; the sidecar of a second archive.
        check('held and archived', (by['s920']['held_files'], by['s920']['status']), (1, 'hold'))
        check('open and archived', (by['sprt_s922_20260122_000000']['held_files'],
                                    by['sprt_s922_20260122_000000']['status']), (1, 'open'))
        check('marker and archived', (by['sprt_s923_20260123_000000']['held_files'],
                                      by['sprt_s923_20260123_000000']['status']), (2, 'marker'))
        r = by['sprt_s925_20260125_000000']
        check('whole: an empty file, 1024 bytes by content', (r['held_files'], r['files'], r['status']),
              (3, 3, 'archived whole'))
        r = by['sprt_s926_20260126_000000']
        check('a symlink is not a file and not held', (r['files'], r['odd'], r['status']),
              (1, ['alias.pgn'], 'archived in part'))
        r = by['sprt_s927_20260127_000000']
        check('one failing archive among two', (r['archives'], r['status']), ([a6, a7], 'sidecar fails'))
        r = by['sprt_s924_20260124_000000']
        check('changed in place, same path and size', (r['held_files'], r['status']), (0, 'not archived'))
        check('small loose file held at its own path', by['small']['held_files'], 1)
        r = by_e['emptyish']
        check('no regular file', (r['files'], r['empty'], r['status']), (0, ['a', 'b', 'c'], 'not archived'))

        # Reads, mentions and links.
        check('read in Python code', by['sprt_s930_20260130_000000']['hold'], ['read by adocs/data/S930_reader.py'])
        check('read through joined literals', (by['s938']['hold'], by['s938']['status']),
              (['read by adocs/data/S930_reader.py'], 'hold'))
        r = by['sprt_s931_20260131_000000']
        check('docstring and comment only mention', (r['hold'], r['records'], r['status']),
              ([], ['adocs/data/S930_reader.py'], 'archived whole'))
        check('read in shell code', by['sprt_s932_20260201_000000']['hold'], ['read by tools/s932.sh'])
        r = by['sprt_s933_20260202_000000']
        check('shell comment only mentions', (r['hold'], r['status']), ([], 'archived whole'))
        check('a console beside its script is no read',
              (r['readers'], 'adocs/data/S933_sprt.log' in r['records']), ([], True))
        r = by['sprt_s935_20260204_000000']
        check('script outside the script directories', (r['hold'], r['records'], r['status']),
              ([], ['adocs/notes/S935.py'], 'archived whole'))
        check('read through its output', by['coord/S934_run']['hold'],
              ['read by adocs/data/S934_walk.py (through adocs/data/S934_walk.txt)'])
        check('linked into, absolute',
              (by['sprt_s937_20260206_000000']['hold'], by['sprt_s937_20260206_000000']['status']),
              (['linked into from coord/S936_keep (1 links)'], 'hold'))
        check('linked into, relative', by['sprt_s941_20260208_000000']['hold'], ['linked into from s939 (1 links)'])
        check('a link inside its own entry or out of TUNING holds nothing', (by['s939']['hold'], by['s939']['status']),
              ([], 'not a run'))
        check('runs and hand-back material', [(u, by[u]['run'], by[u]['status']) for u in
                                              ('coord/S940', 'coord/S941_x.log', 's942', 's943', 'coord/tiny.txt',
                                               'coord/S945', 'coord/S946_fit.log', 'gate_extra_2026-01-01_s948',
                                               'mutation_s949.log', 'coord/S950')],
              [('coord/S940', False, 'not a run'), ('coord/S941_x.log', True, 'no record'),
               ('s942', False, 'not a run'), ('s943', True, 'no record'), ('coord/tiny.txt', False, 'not a run'),
               ('coord/S945', True, 'archived whole'), ('coord/S946_fit.log', False, 'not a run'),
               ('gate_extra_2026-01-01_s948', False, 'not a run'), ('mutation_s949.log', False, 'not a run'),
               ('coord/S950', False, 'not a run')])
        check('units are not classed', by['coord/S903']['run'], None)
        write(os.path.join(tmp, 'late.log'), b'x' * 65536 + b'Started game 1 of 2\n')
        write(os.path.join(tmp, 'early.out'), b'x' * 65000 + b'Finished game 1\n')
        check('a console is read for its first 64 KiB',
              [is_match_file(os.path.join(tmp, n)) for n in ('late.log', 'early.out')], [False, True])
        check('bare candidates', [bare_candidates(t) for t in ('sprt_s906_20260106_000000.log',
                                                                's375_ext_10_0.2_20261203_125817.',
                                                                'x.selfplay_v2.tsv', 'short.name')],
              [['sprt_s906_20260106_000000.log'],
               ['s375_ext_10_0.2_20261203_125817', 's375_ext_10_0.2_20261203_125817.', '2_20261203_125817',
                '2_20261203_125817.'],
               ['x.selfplay_v2.tsv', 'selfplay_v2.tsv'], ['short.name']])
        check('code strings', code_strings('a.py', '"""doc .tuning/x"""\n# c .tuning/y\nP = f(".tuning", "z")\n'),
              ['.tuning', 'z', '.tuning/z'])
        check('code strings, shell', code_strings('a.sh', '# .tuning/y\n  # .tuning/w\nx=.tuning/z\n'), ['x=.tuning/z'])
        check('script places', [is_script(p) for p in ('fastchess.sh', 'tools/a.py', 'tests/b.sh', 'adocs/data/c.py',
                                                       'adocs/notes/d.py', 'tools/e.txt', 'src/f.py')],
              [True, True, True, True, False, False, False])

        # The second tree: a split directory that is a symlink is a loose link, not split.
        tun2 = os.path.join(tmp, 'tuning2')
        write(os.path.join(tun2, 'realcoord', 'S1', 'big.log'), b'b' * 20000)
        link('realcoord', os.path.join(tun2, 'coord'))
        u2, s2, _ = entries_of(tun2, 10000, SPLIT)
        check('split directory as a symlink', ([u for u, _ in u2], [s for s, _ in s2]), (['realcoord'], ['coord']))

        # verify: every file hashed; only passing archives count.
        rep, ok = verify(tun, 'sprt_s924_20260124_000000', archives)
        check('verify changed and differing', (rep['changed'], rep['differing'], ok),
              (['sprt_s924_20260124_000000/games.pgn'], ['sprt_s924_20260124_000000/old.log'], False))
        rep, ok = verify(tun, 'sprt_s925_20260125_000000', archives)
        check('verify whole', (rep['path'], rep['content'], ok),
              (['sprt_s925_20260125_000000/empty.done', 'sprt_s925_20260125_000000/games.pgn'],
               ['sprt_s925_20260125_000000/k1024.txt'], True))
        rep, ok = verify(tun, 'sprt_s926_20260126_000000', archives)
        check('verify symlink', (rep['odd'], ok), (['sprt_s926_20260126_000000/alias.pgn'], False))
        rep, ok = verify(tun, 'sprt_s908_20260108_000000', archives)
        check('verify failing sidecar only', (rep['missing'], ok), (['sprt_s908_20260108_000000/games.pgn'], False))
        rep, ok = verify(tun, 'sprt_s927_20260127_000000', archives)
        check('verify passing archive only', (rep['archives'], ok), ([a6], True))
        check('verify binary', [(verify(tun, 'sprt_s900_20260101_000000', archives, allow)[0]['binary'],
                                 verify(tun, 'sprt_s900_20260101_000000', archives, allow)[1])
                                for allow in (False, True)],
              [(['sprt_s900_20260101_000000/engine.bin'], False), (['sprt_s900_20260101_000000/engine.bin'], True)])
        rep, ok = verify(tun_e, 'emptyish', archives)
        check('verify empty directories', (rep['empty'], ok), (['emptyish/a', 'emptyish/b', 'emptyish/c'], True))
        rep, ok = verify(tun, 'small', archives)
        check('verify a loose file', (rep['path'], ok), (['small'], True))
        rep, ok = verify(tun, 'sprt_s958_20260308_000000', archives)
        check('verify, changed and nothing else', (rep['changed'], rep['differing'], rep['missing'], ok),
              (['sprt_s958_20260308_000000/games.pgn'], [], [], False))
        rep, ok = verify(tun, 's959', archives)
        check('verify, a short file held only at another path', (rep['content'], rep['missing'], ok),
              ([], ['s959/q.done'], False))
        idx = {a['name']: a for a in archives}
        check('archive roots', (idx[a6]['roots'], idx[a5]['roots'], idx[a7]['roots']),
              (['', '.tuning/'], [''], ['.tuning/']))
        check('restore commands', [restore_command('sprt_s927_20260127_000000', idx[a7]), restore_command('x', idx[a5]),
                                   restore_command('sprt_s925_20260125_000000', idx[a6])],
              ['tar -xJf "$ARCHIVE/%s" .tuning/sprt_s927_20260127_000000' % a7,
               'tar -xJf "$ARCHIVE/%s" -C .tuning x' % a5, None])

        # The manifest: a log taken; a held file, a checkout, a build, an export and binaries left.
        mu = os.path.join(tun, 'coord', 'S915')
        write(os.path.join(mu, 'run.log'), b'taken\n')
        write(os.path.join(mu, 'sub', 'games.pgn'), b'taken too\n')
        write(os.path.join(mu, 'games.pgn'), pgn)
        write(os.path.join(mu, 'clone', '.git', 'HEAD'), b'ref\n')
        write(os.path.join(mu, 'clone', 'adocs', 'x.txt'), b'in a clone\n')
        write(os.path.join(mu, 'b', 'CMakeCache.txt'), b'c\n')
        write(os.path.join(mu, 'b', 'deep', 'out.log'), b'in a build\n')
        write(os.path.join(mu, 'export', 'CMakeLists.txt'), b'c\n')
        write(os.path.join(mu, 'export', 'src', 'a.cpp'), b'int a;\n')
        write(os.path.join(mu, 'cmake_only', 'CMakeLists.txt'), b'not a tree without src\n')
        write(os.path.join(mu, 'bin', 'engine'), b'\x7fELF' + b'\0' * 100)
        write(os.path.join(mu, 'bin', 'lib.a'), b'!<arch>\n' + b'\0' * 100)
        write(os.path.join(mu, 'bin', 'mac'), b'\xcf\xfa\xed\xfe' + b'\0' * 100)
        write(os.path.join(mu, 'bin', 'data.bin'), b'\x00\x01scores')
        taken, left, roots = manifest(tun, 'coord/S915', archives)
        check('manifest takes', [t for t, _ in taken],
              ['coord/S915/bin/data.bin', 'coord/S915/cmake_only/CMakeLists.txt',
               'coord/S915/run.log', 'coord/S915/sub/games.pgn'])
        check('manifest leaves', (left['held'][0], left['tree'][0], left['binary'][0]), (1, 6, 3))
        taken, left, _ = manifest(tun, 'coord/S915', archives, [('coord/S915/sub', 'rows'), ('coord/S91', 'no')])
        check('manifest hold', ([t for t, _ in taken][-1], left['hold']), ('coord/S915/run.log', [1, 10]))
        check('manifest roots', roots, ['coord/S915/b', 'coord/S915/clone', 'coord/S915/export'])
        taken, left, roots = manifest(tun, 'coord/S915/export', archives)
        check('manifest of a tree', (taken, left['tree'][0], roots), ([], 2, ['coord/S915/export']))
        taken, _, _ = manifest(tun, 'pool_v9.tsv', archives)
        check('manifest of a loose file', taken, [('pool_v9.tsv', 20000)])

        r = by['sprt_s908_20260108_000000']
        check('sidecar fails', (r['held_files'], r['archives'], r['status']), (1, [a3], 'sidecar fails'))
        check('step in name', [step_of(n) for n in ('rating_S240r2_x', 'spsa_s098v1_x', 's210b_debug.log',
                                                     'selfplay_v2.tsv', 'S119_files', 'xs1234', 'coord/S1234')],
              ['S240', 'S098', 'S210', None, 'S119', None, 'S1234'])
        check('normalise', [normalise_member(n) for n in ('./.tuning/a/b', '.tuning/a//b', 'S023_arch//x')],
              ['a/b', 'a/b', 'S023_arch/x'])
        with open(cache) as f:
            check('cache keyed by digest', sorted(json.load(f)),
                  sorted([d1, d2, d3, d4, sha256_file(os.path.join(arc, a5)), d6, d7, d8]))
        rows2, _, _, _ = build_rows(tun, arc, repo, read_hold(hold), SPLIT, 10000, cache)
        check('cache rerun', [(x['unit'], x['status'], x['held_bytes']) for x in rows2 if x['unit'] in by],
              [(x['unit'], x['status'], x['held_bytes']) for x in rows])

        # The table, the candidates and the three modes through main(), on the planted folders only.
        ns = argparse.Namespace(tuning=tun, archive=arc, repo=repo, hold=hold, rulings=None, split=SPLIT,
                                min_bytes=10000)
        text = render(rows, rests, archives, others, ns, 'abc')
        r = by['sprt_s900_20260101_000000']
        check('render, a unit row',
              ('| sprt_s900_20260101_000000 | %s | 4 | S900 | done | 1 | 0 | %s | %s | archived whole |'
               % (mb(r['bytes']), mb(r['held_bytes']), a1)) in text.splitlines(), True)
        r = by['sprt_s947_20260210_000000']
        check('render, held MB apart from MB',
              ('| sprt_s947_20260210_000000 | %s | 1 | S947 | none | 0 | 0 | 0.0 | - | no record |'
               % mb(r['bytes'])) in text.splitlines(), True)
        r = by['coord/S940']
        check('render, an entry row', ('| coord/S940 | %s | 1 | S940 | none | 0 | - | 0 | 0.0 | not a run |'
                                       % mb(r['bytes'])) in text.splitlines(), True)
        hold2 = os.path.join(tmp, 'hold2.tsv')
        write(hold2, b'coord/S915/sub\trows\n')
        rc, out = run_main([tun, arc, '--repo', repo, '--hold', hold2, '--manifest', 'coord/S915'])
        check('main, manifest with the hold list', (rc, out.split()),
              (0, ['coord/S915/bin/data.bin', 'coord/S915/cmake_only/CMakeLists.txt', 'coord/S915/run.log']))
        rc, out = run_main([tun, arc, '--repo', repo, '--verify', 'sprt_s924_20260124_000000',
                            'sprt_s925_20260125_000000'])
        check('main, verify', (rc, [ln for ln in out.splitlines() if not ln.startswith('VERIFY sprt')]),
              (1, ['  differing sprt_s924_20260124_000000/old.log', '  changed sprt_s924_20260124_000000/games.pgn',
                   'VERIFY-FAILED 1 of 2 units']))
        def outcome(argv):   # main's output, or the exit code of a refusal
            try:
                return run_main(argv)
            except SystemExit as e:
                return e.code
        outs = [outcome([tun, arc, '--repo', repo, '--verify', u]) for u in
                ('sprt_s925_20260125_000000', './sprt_s925_20260125_000000', 'sprt_s925_20260125_000000/')]
        check('main, verify: ./unit, unit/ and unit are one', [o == outs[0] for o in outs] + [outs[0][0]],
              [True, True, True, 0])
        rc, out = run_main([tun, arc, '--repo', repo, '--verify', 'sprt_s900_20260101_000000', '--allow-binaries'])
        check('main, verify allowing binaries', (rc, out.splitlines()[-1]), (0, 'VERIFY-OK 1 of 1 units'))
        refused = []
        for u in ('../x', '/abs', '.', 'a/../..'):
            try:
                run_main([tun, arc, '--repo', repo, '--verify', u])
            except SystemExit as e:
                refused.append(e.code)
        check('main, verify: a path out of TUNING is refused', refused, [2, 2, 2, 2])
        rc, out = run_main([tun, arc, '--repo', repo, '--hold', hold, '--min-bytes', '10000', '--candidates'])
        lines = out.splitlines()
        check('main, candidates, the checks before removal', [ln.split(' TUNING ARCHIVE ')[-1] for ln in lines
                                                              if ' TUNING ARCHIVE ' in ln],
              ['--verify sprt_s925_20260125_000000 coord/S928_files sprt_s931_20260131_000000 '
               'sprt_s933_20260202_000000 sprt_s935_20260204_000000',
               '--allow-binaries --verify sprt_s900_20260101_000000'])
        check('main, candidates', (rc, [ln for ln in lines if ln.startswith('## A')],
                                   ('| `sprt_s925_20260125_000000` | %d | 3 of 3 | `%s` `%s` |'
                                    % (by['sprt_s925_20260125_000000']['bytes'], a6, d6)) in lines,
                                   ('| `sprt_s900_20260101_000000` | %d | 3 of 4 | `%s` `%s` | `engine.bin` 9004 |'
                                    % (by['sprt_s900_20260101_000000']['bytes'], a1, d1)) in lines),
              (0, ['## A1, every regular file held: 5 units, %d bytes' % sum(
                  by[u]['bytes'] for u in ('sprt_s925_20260125_000000', 'sprt_s931_20260131_000000',
                                           'sprt_s933_20260202_000000', 'sprt_s935_20260204_000000',
                                           'coord/S928_files')),
                   '## A2, every regular file held but its binaries: 1 units, %d bytes'
                   % by['sprt_s900_20260101_000000']['bytes']], True, True))
        i = lines.index('### `sprt_s925_20260125_000000`')
        r = by['sprt_s925_20260125_000000']
        check('main, candidates, who names a unit and its restore', lines[i + 2:i + 4], [
            '- named by %s: %s' % (count(len(r['records']), 'tracked file'),
                                   ', '.join('`%s`' % x for x in r['records'])),
            '- restore: `%s` names its members from several roots (`(top)` and `.tuning/`); list it with `tar -tJf`'
            % a6])
        i = lines.index('### `sprt_s900_20260101_000000`')
        check('main, candidates, a restore', lines[i + 3:i + 4], ['- restore: `%s`' % restore_command(
            'sprt_s900_20260101_000000', idx[a1])])
        check('main, candidates: one newline ends the output, no blank line',
              (out.endswith('\n'), out.endswith('\n\n')), (True, False))

        # The third tree: a unit reached through a link out of TUNING, a unit held across two archives,
        # an archive named from `./.tuning/`, a unit across a top-rooted and a `./.tuning/`-rooted
        # archive, and four near misses of the fixed-list join.
        w3 = os.path.join(tmp, 'w3')
        tun3, arc3, repo3 = (os.path.join(w3, d) for d in ('tuning', 'archive', 'repo'))
        two, dot, mix = 'sprt_s975_20260325_000000', 'sprt_s976_20260326_000000', 'sprt_s978_20260328_000000'
        held3 = [(two + '/games.pgn', b'[Event "two"]\n' * 1500),
                 (two + '/fastchess.log', b'Started game 1 of 2\n' * 1000),
                 (dot + '/games.pgn', b'[Event "dot"]\n' * 1500),
                 (mix + '/games.pgn', b'[Event "mix"]\n' * 1500),
                 (mix + '/fastchess.log', b'Started game 2 of 2\n' * 1000)]
        for rel, data in held3:
            write(os.path.join(tun3, rel), data)
        write(os.path.join(w3, 'outside', 'dir', 'f.log'), b'v' * 4096)
        link(os.path.join(w3, 'outside'), os.path.join(tun3, 'outlink'))
        b1, b2, b3, b4, b5, b6 = ('chesso_S975_a_2026-03-25.tar.xz', 'chesso_S975_b_2026-03-25.tar.xz',
                                  'chesso_S976_2026-03-26.tar.xz', 'chesso_S977_2026-03-27.tar.xz',
                                  'chesso_S978_a_2026-03-28.tar.xz', 'chesso_S978_b_2026-03-28.tar.xz')
        mkdirs(arc3)
        for name, members in ((b1, [held3[0]]), (b2, [held3[1]]), (b3, [('./.tuning/' + held3[2][0], held3[2][1])]),
                              (b4, [('elsewhere/f.log', b'v' * 4096)]),   # the outside file's bytes, by content
                              (b5, [held3[3]]), (b6, [('./.tuning/' + held3[4][0], held3[4][1])])):
            write(os.path.join(arc3, name + '.sha256'),
                  ('%s  %s\n' % (pack(os.path.join(arc3, name), members), name)).encode())
        for name, text in (
                ('adocs/plan_done/S975_a.md', '.tuning/%s\n' % two),
                ('adocs/plan_done/S976_a.md', '.tuning/%s\n' % dot),
                ('adocs/plan_done/S978_a.md', '.tuning/%s\n' % mix),
                ('adocs/data/S970_nest.py', "import os\nRUNS = ('S970_a', ('S970_b', 'S970_c'))\n\n\ndef rows(r):\n"
                 "    return open(os.path.join(os.path.dirname(__file__), f'{r}_nest.txt')).read()\n"),
                ('adocs/data/S970_a_nest.txt', '.tuning/sprt_s970_20260320_000000\n'),
                ('adocs/data/S970_b_nest.txt', '.tuning/sprt_s971_20260321_000000\n'),
                ('tools/s972_reader.py',
                 "import os\nDATA = os.path.join(os.path.dirname(__file__), '..', 'adocs', 'data')\n"
                 "for k in ['S972_a', 'S972_b']:\n    print(open(os.path.join(DATA, k + '_tool.txt')).read())\n"),
                ('adocs/data/S972_a_tool.txt', '.tuning/sprt_s972_20260322_000000\n'),
                ('adocs/data/S973_fmt.py', "KEYS = ['S973_a', 'S973_b']\nfor k in KEYS:\n"
                 "    print(open('{}_fmt.txt'.format(k)).read())\n"),
                ('adocs/data/S973_a_fmt.txt', '.tuning/sprt_s973_20260323_000000\n'),
                ('adocs/data/S974_pre.py',
                 "RUNS = ('S974_a', 'S974_b')\nn = 1\nfor r in RUNS:\n    print(r, f'_pre.txt{n}')\n"),
                ('adocs/data/S974_a_pre.txt', '.tuning/sprt_s974_20260324_000000\n')):
            write(os.path.join(repo3, name), text.encode())
        git('init', '-q', inside(repo3))
        git('-C', repo3, 'add', '-A')
        git('-C', repo3, 'commit', '-q', '-m', 'three')

        names3 = ['sprt_s97%d_2026032%d_000000' % (k, k) for k in range(5)]
        reads3 = readers_of(repo3, tracked_files(repo3), name_index(tun3, names3, SPLIT))
        got = [reads3.get(n, []) for n in names3]
        check('a nested display spoils its list: the inner one ties, the outer does not', got[0:2],
              [[], ['adocs/data/S970_nest.py (through adocs/data/S970_b_nest.txt)']])
        check('a tools/ script ties a name it makes in adocs/data/', got[2],
              ['tools/s972_reader.py (through adocs/data/S972_a_tool.txt)'])
        check('a literal starting {} is a suffix', got[3],
              ['adocs/data/S973_fmt.py (through adocs/data/S973_a_fmt.txt)'])
        check('f-string text before its first field is no suffix', got[4], [])

        rc, out = run_main([tun3, arc3, '--repo', repo3, '--min-bytes', '10000', '--candidates'])
        lines = out.splitlines()

        def restores(unit):
            i = lines.index('### `%s`' % unit)
            block = lines[i + 1:]
            end = next((k for k, ln in enumerate(block) if ln.startswith('### ')), len(block))
            return [ln for ln in block[:end] if ln.startswith('- restore')]
        check('candidates, a unit held across two archives: a restore from each', (rc, restores(two)),
              (0, ['- restore: `tar -xJf "$ARCHIVE/%s" -C .tuning %s`' % (b, two) for b in (b1, b2)]))
        check('candidates, an archive named from ./.tuning/: its members named as it names them', restores(dot),
              ['- restore: `tar -xJf "$ARCHIVE/%s" ./.tuning/%s`' % (b3, dot)])
        check('candidates, a unit across a top-rooted and a ./.tuning/-rooted archive: each by its own roots',
              restores(mix), ['- restore: `tar -xJf "$ARCHIVE/%s" -C .tuning %s`' % (b5, mix),
                              '- restore: `tar -xJf "$ARCHIVE/%s" ./.tuning/%s`' % (b6, mix)])

        # Links that stay in TUNING, made after the candidates were read: one to a unit, one to TUNING
        # itself; and TUNING reached through a link of its own.
        link(two, os.path.join(tun3, 'in3'))
        link('.', os.path.join(tun3, 'loop'))
        tunlink = os.path.join(w3, 'tunlink')
        link(tun3, tunlink)

        # A unit is refused before any archive is read. index_archive is watched, and seen to be called
        # for a unit that is taken, so that its silence for the refused ones means something.
        opened, refused, refused_in = [], [], []
        real_index = globals()['index_archive']
        globals()['index_archive'] = lambda *a: opened.append(a[0]) or real_index(*a)
        try:
            rc, out = run_main([tun3, arc3, '--repo', repo3, '--verify', two])
            check('main, verify: a unit under TUNING, its archives read', (rc, out.splitlines()[-1], opened),
                  (0, 'VERIFY-OK 1 of 1 units', [arc3]))
            del opened[:]
            for mode, u in (('--verify', 'outlink/dir'), ('--manifest', 'outlink/dir'), ('--verify', 'outlink'),
                            ('--verify', '../tuning/' + two), ('--verify', os.path.join(tun3, two)),
                            ('--verify', 'no_such_unit')):
                try:
                    refused.append(run_main([tun3, arc3, '--repo', repo3, mode, u])[0])
                except SystemExit as e:
                    refused.append(e.code if isinstance(e.code, int) else 'missing')
            for mode in ('--verify', '--manifest'):
                for u in ('in3', 'in3/games.pgn', 'loop', 'loop/' + two):
                    try:
                        refused_in.append(run_main([tun3, arc3, '--repo', repo3, mode, u])[0])
                    except SystemExit as e:
                        refused_in.append(e.code if isinstance(e.code, int) else 'missing')
        finally:
            globals()['index_archive'] = real_index
        check('main: a unit whose real path leaves TUNING is refused', refused, [2, 2, 2, 2, 2, 'missing'])
        check('main: a unit through a link that stays in TUNING, or a link to TUNING, is refused', refused_in,
              [2] * 8)
        check('main: a refused or missing unit, no archive read', opened, [])
        try:
            rc, out = run_main([tunlink, arc3, '--repo', repo3, '--verify', two])
            got = (rc, out.splitlines()[-1])
        except SystemExit as e:
            got = e.code
        check('main, verify: TUNING reached through a link of its own takes its units', got,
              (0, 'VERIFY-OK 1 of 1 units'))

        def verify_out(u):
            try:
                return run_main([tun3, arc3, '--repo', repo3, '--verify', u])
            except SystemExit as e:
                return e.code
        check('main, verify: a unit spelt with a trailing x/.. is the unit', verify_out(two + '/x/..'), verify_out(two))

        # The rulings (S424). A hold is released whole when every reason is a read or a link that a `final`
        # ruling names for that unit: two reads, one through a tied file; a link; a unit archived in part, which
        # only loses its hold; an entry under the threshold. Three plants release nothing: a ruling for a script
        # that does not read the unit, a unit with a second holder (a reader no ruling names, a hold-list line),
        # and `S124_adjudication.py`, kept, under a planted `final` line for the same pair, as DEC-414 rules it.
        w4 = os.path.join(tmp, 'w4')
        tun4, arc4, repo4 = (os.path.join(w4, d) for d in ('tuning', 'archive', 'repo'))
        runs4 = {k: 'sprt_s%d_202604%02d_000000' % (k, k - 970) for k in (980, 981, 983, 984, 985, 986, 987)}
        for k, name in runs4.items():
            write(os.path.join(tun4, name, 'games.pgn'), bytes([k % 256]) * 20000)
        write(os.path.join(tun4, runs4[987], 'unheld.log'), b'u' * 20000)
        write(os.path.join(tun4, 'coord', 'S988_small', 'games.pgn'), b'[Event "s988"]\n')
        mkdirs(os.path.join(tun4, 'coord', 'S982_keep'))
        link(os.path.join('..', '..', runs4[981], 'games.pgn'), os.path.join(tun4, 'coord', 'S982_keep', 'link.log'))
        mkdirs(arc4)
        c1 = 'chesso_S980_x_2026-04-10.tar.xz'
        write(os.path.join(arc4, c1 + '.sha256'), ('%s  %s\n' % (pack(os.path.join(arc4, c1), [
            (runs4[k] + '/games.pgn', bytes([k % 256]) * 20000) for k in runs4]), c1)).encode())
        for name, text in (
                ('adocs/plan_done/S980_a.md', ' '.join('.tuning/' + n for n in runs4.values()) + '\n'),
                ('adocs/data/S980_a.py', 'P = ".tuning/%s/games.pgn"\n' % runs4[980]),
                ('adocs/data/S980_b.py', 'import os\n'),
                ('adocs/data/S980_b.txt', 'PGN .tuning/%s/games.pgn\n' % runs4[980]),
                ('adocs/data/S983_r.py', 'P = ".tuning/%s"\n' % runs4[983]),
                ('adocs/data/S984_a.py', 'P = ".tuning/%s"\n' % runs4[984]),
                ('adocs/data/S984_b.py', 'P = ".tuning/%s"\n' % runs4[984]),
                ('adocs/data/S985_r.py', 'P = ".tuning/%s"\n' % runs4[985]),
                ('adocs/data/S124_adjudication.py', 'import sys\n'),
                ('adocs/data/S124_adjudication.txt', 'PGN .tuning/%s/games.pgn\n' % runs4[986]),
                ('adocs/data/S124_partA_segments.py', 'import sys\n'),
                ('adocs/data/S124_partA_segments.txt', 'PGN .tuning/%s/games.pgn\n' % runs4[986]),
                ('adocs/data/S987_r.py', 'P = ".tuning/%s"\n' % runs4[987]),
                ('adocs/data/S988_r.py', 'P = ".tuning/coord/S988_small"\n')):
            write(os.path.join(repo4, name), text.encode())
        git('init', '-q', inside(repo4))
        git('-C', repo4, 'add', '-A')
        git('-C', repo4, 'commit', '-q', '-m', 'four')
        hold4, rul4 = os.path.join(w4, 'hold.tsv'), os.path.join(w4, 'rulings.tsv')
        write(hold4, ('%s\tcorpus, DEC-372 (4)\n' % runs4[985]).encode())
        write(rul4, ''.join('%s\t%s\t%s\t%s\n' % x for x in (
            ('adocs/data/S980_a.py', runs4[980], 'final', 'DEC-414'),
            ('adocs/data/S980_b.py', runs4[980], 'final', 'DEC-414'),
            ('links from coord/S982_keep', runs4[981], 'final', 'DEC-414'),
            ('adocs/data/S983_other.py', runs4[983], 'final', 'DEC-414'),
            ('adocs/data/S984_a.py', runs4[984], 'final', 'DEC-414'),
            ('adocs/data/S985_r.py', runs4[985], 'final', 'DEC-414'),
            ('adocs/data/S124_partA_segments.py', runs4[986], 'final', 'DEC-414'),
            ('adocs/data/S124_adjudication.py', runs4[986], 'final', 'DEC-999'),
            ('adocs/data/S124_adjudication.py', runs4[986], 'kept', 'DEC-414'),
            ('adocs/data/S987_r.py', runs4[987], 'final', 'DEC-414'),
            ('adocs/data/S988_r.py', 'coord/S988_small', 'final', 'DEC-414'))).encode())
        rows4, _, _, _ = build_rows(tun4, arc4, repo4, read_hold(hold4), SPLIT, 10000, None, read_rulings(rul4))
        by4 = {r['unit']: r for r in rows4}
        got = [(by4[runs4[k]]['hold'], by4[runs4[k]]['released'], by4[runs4[k]]['status']) for k in (980, 981, 987)]
        check('rulings: every reason ruled final releases the hold, and says by which ruling', got, [
            ([], ['read by adocs/data/S980_a.py, ruled final by DEC-414',
                  'read by adocs/data/S980_b.py (through adocs/data/S980_b.txt), ruled final by DEC-414'],
             'archived whole'),
            ([], ['linked into from coord/S982_keep (1 links), ruled final by DEC-414'], 'archived whole'),
            ([], ['read by adocs/data/S987_r.py, ruled final by DEC-414'], 'archived in part')])
        check('rulings: a ruling for a script that does not read the unit releases nothing',
              (by4[runs4[983]]['hold'], by4[runs4[983]]['released'], by4[runs4[983]]['status']),
              (['read by adocs/data/S983_r.py'], [], 'hold'))
        check('rulings: a unit with a second holder, a reader no ruling names or a hold-list line, releases nothing',
              [(by4[runs4[k]]['hold'], by4[runs4[k]]['released']) for k in (984, 985)],
              [(['read by adocs/data/S984_a.py', 'read by adocs/data/S984_b.py'], []),
               (['corpus, DEC-372 (4)', 'read by adocs/data/S985_r.py'], [])])
        check('rulings: S124_adjudication.py kept, under a planted final line for the same pair, releases nothing',
              (by4[runs4[986]]['hold'], by4[runs4[986]]['released'], by4[runs4[986]]['status']),
              (['read by adocs/data/S124_adjudication.py (through adocs/data/S124_adjudication.txt)',
                'read by adocs/data/S124_partA_segments.py (through adocs/data/S124_partA_segments.txt)'], [], 'hold'))
        fin, kep = ('a.py', 's99', 'final', 'DEC-1'), ('a.py', 's99', 'kept', 'DEC-2')
        check('rulings: kept wins in either order; a ruling names its unit exactly, not one under it',
              [release('s99', ['read by a.py'], r) for r in ([fin, kep], [kep, fin])]
              + [release('s99/x', ['read by a.py'], [fin]), release('s99', ['read by a.py'], [fin])],
              [(['read by a.py'], [])] * 3 + [([], ['read by a.py, ruled final by DEC-1'])])
        verdicts = []
        for n, ln in enumerate((b'a.py\ts99\tfinal\n', b'a.py\ts99\tfinal\tDEC-1\tx\n', b'a.py\ts99\tmaybe\tDEC-1\n',
                                b'a.py\ts99\tfinal\tdec-1\n', b'notes.txt\ts99\tfinal\tDEC-1\n',
                                b'# a comment\n\nadocs/data/a.py\ts99/\tfinal\tDEC-1\n')):
            bad = os.path.join(w4, 'bad%d.tsv' % n)
            write(bad, ln)
            try:
                verdicts.append(read_rulings(bad))
            except SystemExit:
                verdicts.append('stops')
        check('rulings: a line that is not one ruling stops the table', verdicts,
              ['stops'] * 5 + [[('adocs/data/a.py', 's99', 'final', 'DEC-1')]])
        rc, out = run_main([tun4, arc4, '--repo', repo4, '--hold', hold4, '--rulings', rul4, '--min-bytes', '10000',
                            '--candidates'])
        lines = out.splitlines()
        a1_4 = [r['unit'] for r in rows4 if r['unit'] in (runs4[980], runs4[981])]
        check('main, candidates with rulings: the released units, each with the rulings that released it',
              (rc, 'rulings ' + rul4 in lines,
               [ln.split(' TUNING ARCHIVE ')[-1] for ln in lines if ' TUNING ARCHIVE ' in ln],
               [lines[lines.index('### `%s`' % u) + 3] if '### `%s`' % u in lines else None for u in a1_4]),
              (0, True, ['--verify ' + ' '.join(a1_4)],
               [{runs4[980]: '- released: read by adocs/data/S980_a.py, ruled final by DEC-414',
                 runs4[981]: '- released: linked into from coord/S982_keep (1 links), ruled final by DEC-414'}[u]
                for u in a1_4]))
        check('main, candidates with rulings: a unit archived in part only loses its hold',
              ['- `%s`, %d bytes: archived in part (released: read by adocs/data/S987_r.py, ruled final by DEC-414)'
               % (runs4[987], by4[runs4[987]]['bytes']) in lines], [True])
        rc, out = run_main([tun4, arc4, '--repo', repo4, '--hold', hold4, '--rulings', rul4, '--min-bytes', '10000'])
        lines = out.splitlines()
        check('main, the table with rulings: a unit released, an entry released',
              (rc, '- released: read by adocs/data/S980_a.py, ruled final by DEC-414' in lines,
               '- coord/S988_small: read by adocs/data/S988_r.py, ruled final by DEC-414' in lines), (0, True, True))
        rc, out = run_main([tun4, arc4, '--repo', repo4, '--hold', hold4, '--min-bytes', '10000', '--candidates'])
        lines = out.splitlines()
        check('main, without rulings nothing is released', (rc, 'rulings (none)' in lines, any(
            ln.startswith('- released') or ' TUNING ARCHIVE --verify' in ln for ln in lines)), (0, True, False))

        # The write guard itself: outside the temporary directory, as written or through a link, refused.
        link(os.path.dirname(tmp), os.path.join(tmp, 'up'))
        verdicts = []
        for q in (os.path.join(tmp, 'fine'), os.path.join(os.path.dirname(tmp), 'S358_never_written'),
                  os.path.join(tmp, 'up', 'S358_never_written'), os.path.join(tmp, 'up')):
            try:
                inside(q)
                verdicts.append('allowed')
            except SystemExit:
                verdicts.append('refused')
        check('the self-test writes only under its temporary directory', verdicts,
              ['allowed', 'refused', 'refused', 'refused'])
        try:   # a source outside: nothing exists there, so even an unguarded link writes nothing
            hard_link(os.path.join(tmp, 'up', 'S358_never_written'), os.path.join(tmp, 'linked_from_outside'))
            verdict = 'allowed'
        except SystemExit:
            verdict = 'refused'
        except OSError:
            verdict = 'linked, and failed'
        check('the self-test hard-links only from under its temporary directory', verdict, 'refused')

        # The git guard itself: each variable an inherited environment could carry stops git before it
        # runs (`git --version` reads no repository, so even an unguarded call leaves the trap alone);
        # the planted environment alone lets it run.
        verdicts = []
        for k, v in (('GIT_DIR', trap), ('GIT_INDEX_FILE', os.path.join(trap, 'index')),
                     ('GIT_WORK_TREE', os.path.join(trap, 'wt')), ('GIT_CONFIG_PARAMETERS', "'a.b'='c'"),
                     ('LANG', 'C'), (None, None)):
            if k:
                os.environ[k] = v
            try:
                git('--version', capture_output=True)
                verdicts.append('ran')
            except SystemExit:
                verdicts.append('refused')
            finally:
                if k:
                    del os.environ[k]
        check('the git guard: a variable not planted stops git, the planted environment runs it', verdicts,
              ['refused'] * 5 + ['ran'])
        verdicts = []
        for k, v in (('GIT_CEILING_DIRECTORIES', ''), ('GIT_CEILING_DIRECTORIES', '/'),
                     ('PATH', os.environ['PATH'] + os.pathsep + tmp)):
            planted = os.environ[k]
            os.environ[k] = v
            try:
                git('--version', capture_output=True)
                verdicts.append('ran')
            except SystemExit:
                verdicts.append('refused')
            finally:
                os.environ[k] = planted
        check('the git guard: a ceiling other than the temporary directory\'s parent, or a PATH other than the '
              'caller\'s, stops git', verdicts, ['refused'] * 3)

        # A path argument outside the temporary directory stops git before it runs: absolute (and not there
        # yet, as `git init` would make it), after `--option=`, climbing, or through the test's link `up`;
        # none of the four writes even unguarded. Inside, absolute or relative, git runs.
        verdicts = []
        for args in (('-C', os.path.join(os.path.dirname(tmp), 'S358_never_written'), '--version'),
                     ('--git-dir=' + os.path.join(os.path.dirname(tmp), 'S358_never_written'), '--version'),
                     ('-C', '../S358_never_written', '--version'), ('-C', 'up', '--version'),
                     ('-C', repo, 'rev-parse', '--git-dir'), ('-C', 'repo', 'rev-parse', '--git-dir')):
            try:
                git(*args, capture_output=True)
                verdicts.append('ran')
            except SystemExit:
                verdicts.append('refused')
            except subprocess.CalledProcessError:
                verdicts.append('failed')
        check('git refuses a path outside its temporary directory, as written or through a link', verdicts,
              ['refused'] * 4 + ['ran'] * 2)
        check('no inherited variable reaches git: the trap repository is as it was written',
              tree_digest(trap), trap_before)

    for f in failures:
        print('FAIL ' + f)
    print('S358-SELF-TEST: %d checks, %d failures' % (len(checks), len(failures)))
    return 1 if failures else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
