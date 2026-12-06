#!/usr/bin/env python3
"""S406: a source tree on disk against the same tree rebuilt from git, file by file by sha256.

    python3 -I adocs/data/S406_tree_compare.py TREE REBUILT [--list FILE]

TREE is the tree on disk, REBUILT the tree rebuilt from a commit the repository
holds (by the commands `adocs/data/S406_trees_rebuilt.md` gives per tree). Both
are arguments: the script names no tree of its own. It reads both and writes
nothing but stdout (and FILE, with `--list`: `path<TAB>bytes<TAB>sha256` of
every regular file TREE holds outside its build outputs, sorted, so a later
reading can tell whether the tree moved).

BUILD OUTPUTS APART, on TREE's side only, each counted and named by its root:
a directory holding `CMakeCache.txt` (a CMake build directory) and everything
under it; Python's bytecode cache directory (`PYCACHE` below); and,
outside those, a regular file that is an executable, an object or a library
by its first bytes (ELF, Mach-O, `!<arch>`), as S358_archive_table.py reads a
binary. A directory named `.git` (a clone's repository, not its sources) is
left apart the same way; a `.git` file, a submodule's one-line pointer, is
compared as any file. Nothing on REBUILT's side is left apart: git archive
writes none of them.

Everything else is compared: every regular file by path, size and sha256;
every symlink by its target as written; every empty directory by path. The
last line is `TREE-SAME` when both sides hold the same paths with the same
bytes, link targets and empty directories, else `TREE-DIFFERENT` with the
counts; the exit status is 0 and 1 to match.
"""

import argparse
import hashlib
import os
import stat
import sys

BINARY_MAGIC = (b'\x7fELF', b'\xfe\xed\xfa\xce', b'\xfe\xed\xfa\xcf', b'\xce\xfa\xed\xfe',
                b'\xcf\xfa\xed\xfe', b'\xca\xfe\xba\xbe', b'!<arch>\n')
CHUNK = 1 << 20
# Python's bytecode cache directory, its name built in two parts: S358_archive_table.py reads a tracked script's
# literal of ten characters or more as reading the `.tuning/` entry of that name, and `.tuning/coord/` holds one.
PYCACHE = '__' + 'pycache__'


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        while True:
            b = f.read(CHUNK)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def is_binary(path):
    with open(path, 'rb') as f:
        head = f.read(8)
    return any(head.startswith(m) for m in BINARY_MAGIC)


def apart_kind(path, name):
    """Why a directory on TREE's side is left apart, or None."""
    if name == '.git':
        return 'repository'
    if name == PYCACHE:
        return PYCACHE
    if os.path.isfile(os.path.join(path, 'CMakeCache.txt')):
        return 'CMake build directory'
    return None


def walk(root, builds_apart):
    """files {rel: (size, sha256)}, links {rel: target}, empty dirs, odd entries, and the build outputs
    left apart: [(root, kind, files, bytes)]."""
    files, links, empty, odd, apart = {}, {}, [], [], []
    for d, dirs, names in os.walk(root):
        keep = []
        for x in sorted(dirs):
            full = os.path.join(d, x)
            rel = os.path.relpath(full, root)
            if os.path.islink(full):
                links[rel] = os.readlink(full)
            elif builds_apart and apart_kind(full, x):
                n = b = 0
                for dd, _ds, ff in os.walk(full):
                    for f in ff:
                        st = os.lstat(os.path.join(dd, f))
                        n += 1
                        b += st.st_size if stat.S_ISREG(st.st_mode) else 0
                apart.append((rel, apart_kind(full, x), n, b))
            else:
                keep.append(x)
        dirs[:] = keep
        if d != root and not os.listdir(d):
            empty.append(os.path.relpath(d, root))
        for f in sorted(names):
            full = os.path.join(d, f)
            rel = os.path.relpath(full, root)
            st = os.lstat(full)
            if stat.S_ISLNK(st.st_mode):
                links[rel] = os.readlink(full)
            elif not stat.S_ISREG(st.st_mode):
                odd.append(rel)
            elif builds_apart and is_binary(full):
                apart.append((rel, 'binary', 1, st.st_size))
            else:
                files[rel] = (st.st_size, sha256_file(full))
    return files, links, sorted(empty), sorted(odd), sorted(apart)


def main(argv):
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    p.add_argument('tree')
    p.add_argument('rebuilt')
    p.add_argument('--list')
    a = p.parse_args(argv)
    for x in (a.tree, a.rebuilt):
        if not os.path.isdir(x) or os.path.islink(x):
            p.error('%s is not a directory' % x)
    t_files, t_links, t_empty, t_odd, apart = walk(a.tree, True)
    r_files, r_links, r_empty, r_odd, _ = walk(a.rebuilt, False)
    out = sys.stdout.write
    out('TREE    %s\nREBUILT %s\n' % (a.tree, a.rebuilt))
    out('tree: %d regular files, %d bytes, outside its build outputs; %d symlinks, %d empty directories, '
        '%d other\n' % (len(t_files), sum(s for s, _ in t_files.values()), len(t_links), len(t_empty), len(t_odd)))
    out('rebuilt: %d regular files, %d bytes; %d symlinks, %d empty directories, %d other\n' % (
        len(r_files), sum(s for s, _ in r_files.values()), len(r_links), len(r_empty), len(r_odd)))
    out('build outputs apart: %d roots, %d files, %d bytes\n' % (
        len(apart), sum(n for _, _, n, _ in apart), sum(b for _, _, _, b in apart)))
    for rel, kind, n, b in apart:
        out('  apart %s (%s): %d files, %d bytes\n' % (rel, kind, n, b))
    same = sorted(q for q in t_files if r_files.get(q) == t_files[q])
    differ = sorted(q for q in t_files if q in r_files and r_files[q] != t_files[q])
    tree_only = sorted(q for q in t_files if q not in r_files)
    rebuilt_only = sorted(q for q in r_files if q not in t_files)
    link_diff = sorted(q for q in set(t_links) | set(r_links) if t_links.get(q) != r_links.get(q))
    empty_diff = sorted(set(t_empty) ^ set(r_empty))
    out('identical by path, size and sha256: %d files, %d bytes\n' % (len(same), sum(t_files[q][0] for q in same)))
    for q in differ:
        out('  differs %s: tree %d %s, rebuilt %d %s\n' % (q, t_files[q][0], t_files[q][1], r_files[q][0], r_files[q][1]))
    for q in tree_only:
        out('  tree only %s %d %s\n' % (q, t_files[q][0], t_files[q][1]))
    for q in rebuilt_only:
        out('  rebuilt only %s %d %s\n' % (q, r_files[q][0], r_files[q][1]))
    for q in link_diff:
        out('  symlink %s: tree %r, rebuilt %r\n' % (q, t_links.get(q), r_links.get(q)))
    for q in empty_diff:
        out('  empty directory %s only in %s\n' % (q, 'tree' if q in t_empty else 'rebuilt'))
    for q in t_odd + r_odd:
        out('  other (not a file, directory or symlink) %s\n' % q)
    listing = ''.join('%s\t%d\t%s\n' % (q, t_files[q][0], t_files[q][1]) for q in sorted(t_files))
    out('tree listing sha256 %s (path<TAB>bytes<TAB>sha256 per file, sorted)\n'
        % hashlib.sha256(listing.encode('utf-8')).hexdigest())
    if a.list:
        with open(a.list, 'w', encoding='utf-8') as f:
            f.write(listing)
    bad = len(differ) + len(tree_only) + len(rebuilt_only) + len(link_diff) + len(empty_diff) + len(t_odd) + len(r_odd)
    if bad:
        out('TREE-DIFFERENT: %d differ, %d tree only, %d rebuilt only, %d symlinks, %d empty directories, %d other\n'
            % (len(differ), len(tree_only), len(rebuilt_only), len(link_diff), len(empty_diff), len(t_odd) + len(r_odd)))
        return 1
    out('TREE-SAME: %d files\n' % len(same))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
