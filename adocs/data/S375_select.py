#!/usr/bin/env python3
"""S375's anchor window, rules R1 and R2 and the window's order applied to a saved CCRL Blitz page. Offline.

    python3 -I adocs/data/S375_select.py <ccrl_list.html> > adocs/data/S375_ccrl_window_2026-11-28.tsv

Written 2026-12-02 after S375's selection rule (its step file, "The selection rule") and before any
row was ranked. `S152_select.py` cannot apply it as it is: that script ranks four slots by R3
(family new to the set, then interval, games, centre), where S375 has one window, 2850 to 3150, ranked
by distance from 3000, ties by the firmer interval and then the name. The parse is S152's own: each
row is read by `S152_select.py`'s `entries()`, which reads `tools/ccrl_rating.py`'s `rows()`, so R1
and R2 see the same cells they saw for S152.

Every row of the page inside the window is printed, those that fail R1 or R2 with the rule, and every
row that passes both is ranked; a row of a family already in the set, or one of S152's standing
rejections, is ranked and marked `out` with the reason (the coordinator's rulings). R4 (one entry per
family among the twelve) and R5 (the practical conditions) are checked by hand, in this order, from
each engine's release page; the step file records them. Nothing is fetched; the page is data. Stdlib
only.

Columns: rank (`-` for a row that fails R1 or R2), list name (` 64-bit` stripped where it has it),
Elo, the larger of + and -, games, class (the list's colour legend: oss, free, comm, priv), distance
from 3000, status.
"""

import collections
import importlib.util
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('S152_select', os.path.join(HERE, 'S152_select.py'))
s152 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(s152)

LO, HI, CENTRE = 2850, 3150, 3000
MAX_ERR = 20
SUFFIX = ' 64-bit'
# The families in the set after S152 (references.tsv at 0178dd8): out by family.
IN_SET = ('Blunder', 'Leorik', 'Stash', 'Weiss', 'Nawito', 'Puffin', 'FabChess')
# S152's rejections, standing and not replayed (the coordinator's ruling for S375).
S152_OUT = {
    'Amoeba 3.4': "S152: voided its own probe (A1, uppercase promotions)",
    'Supernova 2.4': "S152: voided its own probe (A1, disconnects)",
    'Protector 1.9.0': "S152: does not build here (R5.2)",
    'Invictus r382': "S152: does not build here (R5.2)",
    'MinkoChess 1.3': "S152: twelve search threads by default (R5.4)",
}


def family(base):
    return base.split(' ')[0]


def window(body):
    rows = s152.entries(body)
    stripped = collections.Counter(r[0][:-len(SUFFIX)] if r[0].endswith(SUFFIX) else r[0] for r in rows)
    ranked, failed = [], []
    for name, elo, err, games, cls in rows:
        if not LO <= elo <= HI:
            continue
        base = name[:-len(SUFFIX)] if name.endswith(SUFFIX) else name
        why = None
        if re.search(r'\d+CPU$', name):
            why = 'R1: a multi-CPU entry'
        elif not name.endswith(SUFFIX):
            why = 'R1: not a 64-bit entry'
        elif stripped[base] != 1:
            why = 'R1: %d rows of this name' % stripped[base]
        elif err > MAX_ERR:
            why = 'R2: +/-%d' % err
        row = (base, elo, err, games, cls, abs(elo - CENTRE))
        if why:
            failed.append(row + (why,))
            continue
        if family(base) in IN_SET:
            status = 'out: family in the set'
        elif base in S152_OUT:
            status = 'out: ' + S152_OUT[base]
        else:
            status = 'candidate'
        ranked.append(row + (status,))
    ranked.sort(key=lambda r: (r[5], r[2], r[0]))
    failed.sort(key=lambda r: (r[5], r[2], r[0]))
    return ranked, failed


def main(argv):
    if len(argv) != 1:
        print(__doc__.split('\n\n')[1], file=sys.stderr)
        return 2
    with open(argv[0], encoding='utf-8', errors='replace') as f:
        body = f.read()
    date = re.search(r'Computed on ([A-Z][a-z]+ \d{1,2}, \d{4})', body)
    ranked, failed = window(body)
    print('# S375 window %d to %d, R1 and R2, ranked by distance from %d, the CCRL Blitz list computed %s'
          % (LO, HI, CENTRE, date.group(1) if date else 'on an unknown date'))
    print('# %d rows ranked (%d candidates, %d out), %d rows failing R1 or R2'
          % (len(ranked), sum(r[6] == 'candidate' for r in ranked),
             sum(r[6] != 'candidate' for r in ranked), len(failed)))
    print('rank\tlist_name\telo\terr\tgames\tclass\tdistance\tstatus')
    for k, r in enumerate(ranked, 1):
        print('\t'.join(str(x) for x in (k,) + r))
    for r in failed:
        print('\t'.join(str(x) for x in ('-',) + r))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
