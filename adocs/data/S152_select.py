#!/usr/bin/env python3
"""S152's anchor selection, rules R1 to R3 applied to a saved CCRL Blitz list page. Offline.

    python3 -I adocs/data/S152_select.py <ccrl_list.html> > adocs/data/S152_ccrl_windows_2026-11-28.tsv

Written 2026-12-01 in S152's preparation, after the rule (the step file's "The selection rule,
written before the list was filtered") and before any row was ranked. It does the mechanical
part only: every 1CPU ` 64-bit` entry whose name, ` 64-bit` stripped, is unique on the list
(R1), with an interval of +/-20 or tighter (R2), inside one of the four windows, ranked inside
its slot by R3 -- a family not in the set first, then the smaller interval, then more games,
then nearer the slot's centre. R4 (one entry per family) and R5 (the practical conditions) are
checked by hand from each engine's release page and recorded in `S152_candidates.tsv`.

Each row is parsed by `tools/ccrl_rating.py`'s own `rows()` -- the cells rating.sh's anchors
are read from -- and the name cell's class (`oss`, `free`, `comm`, `priv`, the list's colour
legend) is read beside it from the raw row. Nothing is fetched; the page is data.

Columns: slot, rank in slot, list name (` 64-bit` stripped, as `ccrl_rating.py` matches it),
Elo, the larger of + and -, games, class, `new` or `incumbent` family. Stdlib only.

    python3 -I adocs/data/S152_select.py --unique <page> <list name>...

exits 1, naming each, when a name matches no row or more than one -- `tools/ccrl_rating.py`
takes the first match silently -- and is what `S152_reading.sh` and `S152_gauntlet_reading.py`
refuse an ambiguous or missing anchor on (the fast check's finding 5).
"""

import collections
import html
import importlib.util
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    'ccrl_rating', os.path.join(HERE, '..', '..', 'tools', 'ccrl_rating.py'))
ccrl = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ccrl)

# The slots, filled in this order (R4): their centres' distance from S267's R, 3043.
SLOTS = (('B2', 2950, 3049, 3000), ('B3', 3050, 3150, 3100), ('B1', 2850, 2949, 2900),
         ('A', 2663, 2763, 2713))
INCUMBENT = ('Blunder ', 'Leorik ', 'Stash ', 'Weiss ')
MAX_ERR = 20
SUFFIX = ' 64-bit'


def classes(body):
    """The list's class of each name cell, from the raw rows."""
    out = {}
    for raw in re.split(r'<tr[^>]*>', body):
        m = re.search(r'class="name"><span class="([a-z]+)">.*?<a [^>]*>([^<]+)</a>', raw)
        if m:
            out.setdefault(html.unescape(m.group(2)), m.group(1))
    return out


def entries(body):
    """(name, elo, err, games, class) for every rated row, as ccrl_rating.rows() reads it."""
    cls = classes(body)
    out = []
    for cells in ccrl.rows(body):
        names = [k for k, c in enumerate(cells) if c in cls]
        if not names:
            continue
        i = names[0]
        rest = cells[i + 1:]
        if len(rest) < 7 or not ccrl.RATING.match(rest[0]):
            continue
        try:
            elo = int(rest[0])
            err = max(abs(int(rest[1].replace('−', '-'))), abs(int(rest[2].replace('−', '-'))))
            games = int(rest[6])
        except ValueError:
            continue
        out.append((cells[i], elo, err, games, cls[cells[i]]))
    return out


def select(body):
    rows = entries(body)
    stripped = collections.Counter(r[0][:-len(SUFFIX)] if r[0].endswith(SUFFIX) else r[0] for r in rows)
    out = []
    for slot, lo, hi, centre in SLOTS:
        sel = []
        for name, elo, err, games, cls in rows:
            if re.search(r'\d+CPU$', name) or not name.endswith(SUFFIX):
                continue
            base = name[:-len(SUFFIX)]
            if not lo <= elo <= hi or stripped[base] != 1 or err > MAX_ERR:
                continue
            incumbent = base.startswith(INCUMBENT)
            sel.append(((incumbent, err, -games, abs(elo - centre)), base, elo, err, games, cls,
                        'incumbent' if incumbent else 'new'))
        sel.sort(key=lambda s: s[0])
        out += [(slot, k) + s[1:] for k, s in enumerate(sel, 1)]
    return out


def matches(body, name):
    """Every rated row tools/ccrl_rating.py's find() would take for `name`: the cell equal to it
    with ' 64-bit' stripped, followed by a rating. find() keeps the first and says nothing."""
    n = 0
    for cells in ccrl.rows(body):
        for i, cell in enumerate(cells):
            base = cell[:-len(SUFFIX)] if cell.endswith(SUFFIX) else cell
            if base == name and i + 1 < len(cells) and ccrl.RATING.match(cells[i + 1]):
                n += 1
                break
    return n


def unique(path, names):
    """--unique: 0 when every name matches exactly one row of the page; 1, naming each, otherwise."""
    with open(path, encoding='utf-8', errors='replace') as f:
        body = f.read()
    bad = ['%s (%d rows)' % (n, k) for n, k in ((n, matches(body, n)) for n in names) if k != 1]
    if bad:
        print('not exactly once on %s: %s' % (path, ', '.join(bad)), file=sys.stderr)
        return 1
    print('each of %d names once on %s' % (len(names), path))
    return 0


def main(argv):
    if argv[:1] == ['--unique']:
        if len(argv) < 3:
            print('usage: S152_select.py --unique <page> <list name>...', file=sys.stderr)
            return 2
        return unique(argv[1], argv[2:])
    if len(argv) != 1:
        print(__doc__.split('\n\n')[1], file=sys.stderr)
        return 2
    with open(argv[0], encoding='utf-8', errors='replace') as f:
        body = f.read()
    date = re.search(r'Computed on ([A-Z][a-z]+ \d{1,2}, \d{4})', body)
    print('# S152 windows, rules R1 to R3, the CCRL Blitz list computed %s'
          % (date.group(1) if date else 'on an unknown date'))
    print('slot\trank\tlist_name\telo\terr\tgames\tclass\tfamily')
    for row in select(body):
        print('\t'.join(str(x) for x in row))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
