#!/usr/bin/env python3
"""S414's check: every file under adocs/data/ is named by a first cell of its README.

Reads the files under `adocs/data/` and `adocs/data/README.md` from one source,
either a commit (`--commit <sha>`, read with `git ls-tree` and `git show`) or the
index (the default, read with `git ls-files` and `git show :path`, so a scratch
index set by `GIT_INDEX_FILE` is read too). It never reads the working tree.

How it reads the README:

- A line inside a ``` fence is skipped. A table row is a line that starts with
  `|`; a separator row (`|---|---|`) is skipped; cells are split on a `|` that
  no backslash escapes, so `\\|` inside a cell does not split it.
- A header is a row directly followed by a separator row. Its first cell sets
  the kind of the rows below it, until the next header. A block of rows after
  a blank line with no header of its own keeps the last header's kind (the
  README had one such block at 15a29c9, after the S100 rows; S414 gave it a
  header row, because a renderer shows such a block as a paragraph).
- An index row is a row under a header whose first cell is `file`. Rows under
  any other header (at 15a29c9: an empty one, `column`, `floor`, `run`,
  `schedule`) are tables of settings or readings, not of files, and are not
  read.

The forms of an index row's first cell it reads, each found in the README at
15a29c9; every backquoted span in the cell is a name:

- one file name, relative to `adocs/data/`: `S018_match.pgn`;
- several names separated by commas, each read alone:
  `S087_combined_solve.txt`, `S087_combined_h2h.txt`;
- a suffix after the first name in the same cell, a name that starts with `_`:
  the first name less its last extension, then the suffix, so
  `S087_rated1.pgn`, `_h2h.txt`, `_report.txt` names `S087_rated1_h2h.txt` and
  `S087_rated1_report.txt`;
- a directory, written with a trailing `/`: `S076_fits/`, `comment_study/`,
  `comment_study/literature/`; it names every file under it;
- a pattern with `*` (or `?`), matched against names in the same directory, a
  `*` never crossing a `/`: `S033_rfp_*.sh`;
- a cell with no backquoted span (`the S236 files above, after the removal`):
  it names nothing and is listed, not counted as an error.

A name that matches no file is an error: a row whose file is gone, or whose
name is misspelt, says what a file is for a file the reader cannot find.

What it prints: every file no index row names (`README.md` itself excepted),
then every name that matches no file, then every first cell that names
nothing, each with its README line, then one marker per failure
(`S414-INDEX-UNNAMED`, `S414-INDEX-DANGLING`) or `S414-INDEX-OK`. It exits 1
when a file is unnamed or a name matches no file, 0 when neither holds (a
first cell that names nothing is listed only), and 2 when git or the arguments
fail. At 15a29c9 no name matched no file, and S414 added none. Stdlib only;
it runs git and nothing else, and writes nothing.

    python3 -I -B adocs/data/S414_index_check.py --commit 15a29c9
    python3 -I -B adocs/data/S414_index_check.py            # the index
"""

import argparse
import os
import re
import subprocess
import sys

DATA = 'adocs/data/'
README = DATA + 'README.md'
SEPARATOR = re.compile(r'^\|[-| :]+\|\s*$')
CELL_SPLIT = re.compile(r'(?<!\\)\|')
SPAN = re.compile(r'`([^`]*)`')


def git(repo, *args):
    env = dict(os.environ)
    env.setdefault('GIT_ALLOW_PROTOCOL', 'file')
    result = subprocess.run(['git', '-C', repo] + list(args), env=env,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if result.returncode != 0:
        sys.stderr.write('S414: git %s failed: %s\n'
                         % (' '.join(args), result.stderr.decode('utf-8', 'replace').strip()))
        sys.exit(2)
    return result.stdout.decode('utf-8')


def read_source(repo, commit):
    if commit:
        listing = git(repo, 'ls-tree', '-r', '--name-only', commit, '--', DATA)
        text = git(repo, 'show', '%s:%s' % (commit, README))
    else:
        listing = git(repo, 'ls-files', '--', DATA)
        text = git(repo, 'show', ':' + README)
    files = sorted(line[len(DATA):] for line in listing.splitlines()
                   if line.startswith(DATA))
    return files, text


def first_cell(line):
    return CELL_SPLIT.split(line)[1].strip()


def index_rows(text):
    """(README line number, first cell) of every index row, in order."""
    lines = text.split('\n')
    rows = []
    kind = None
    fence = False
    for i, line in enumerate(lines):
        if line.startswith('```'):
            fence = not fence
            continue
        if fence or not line.startswith('|') or SEPARATOR.match(line):
            continue
        following = lines[i + 1] if i + 1 < len(lines) else ''
        if SEPARATOR.match(following):
            kind = first_cell(line)
            continue
        if kind == 'file':
            rows.append((i + 1, first_cell(line)))
    return rows


def names_of(cell):
    spans = SPAN.findall(cell)
    names = []
    for span in spans:
        if span.startswith('_') and names:
            stem = names[0].rsplit('.', 1)[0] if '.' in names[0] else names[0]
            names.append(stem + span)
        else:
            names.append(span)
    return names


def matcher(name):
    if name.endswith('/'):
        return lambda path: path.startswith(name)
    if '*' in name or '?' in name:
        pattern = ''.join('[^/]*' if c == '*' else '[^/]' if c == '?' else re.escape(c)
                          for c in name)
        compiled = re.compile('^' + pattern + '$')
        return lambda path: compiled.match(path) is not None
    return lambda path: path == name


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--commit', help='read this commit; the default is the index')
    parser.add_argument('--repo', default=os.path.dirname(os.path.dirname(
        os.path.dirname(os.path.abspath(__file__)))),
        help='the repository, by default the one this file is in')
    args = parser.parse_args()

    files, text = read_source(args.repo, args.commit)
    rows = index_rows(text)
    named = set()
    dangling = []
    empty = []
    for line_no, cell in rows:
        names = names_of(cell)
        if not names:
            empty.append((line_no, cell))
        for name in names:
            hits = [path for path in files if matcher(name)(path)]
            if not hits:
                dangling.append((line_no, name))
            named.update(hits)
    unnamed = [path for path in files if path not in named and path != 'README.md']

    print('S414 index check: %s, %d files under %s, %d index rows'
          % ('commit ' + args.commit if args.commit else 'the index', len(files), DATA,
             len(rows)))
    print('unnamed files: %d' % len(unnamed))
    for path in unnamed:
        print('  ' + path)
    print('names matching no file: %d' % len(dangling))
    for line_no, name in dangling:
        print('  README line %d: `%s`' % (line_no, name))
    print('first cells naming nothing: %d' % len(empty))
    for line_no, cell in empty:
        print('  README line %d: %s' % (line_no, cell))
    markers = []
    if unnamed:
        markers.append('S414-INDEX-UNNAMED')
    if dangling:
        markers.append('S414-INDEX-DANGLING')
    print('\n'.join(markers) if markers else 'S414-INDEX-OK')
    return 1 if markers else 0


if __name__ == '__main__':
    sys.exit(main())
