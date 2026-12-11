#!/usr/bin/env python3
"""S440, R8: `S380_causes.py`'s hand-written Pearson against the figures its committed record holds.

    python3 -I -B adocs/data/S440_pearson.py

`statistics.correlation` is Python 3.10's, and the MacBook's python3 is 3.9, so S440 gave `S380_causes.py` a
`pearson()` of its own. This reproduces C1a's three correlations as `c1a()` forms them -- each pair's solves
re-centred on the anchors the two share, then correlated, then Fisher's interval -- and compares each stat with the
line `adocs/data/S380_zero.txt` printed on the workstation (Python 3.12, `statistics.correlation`), to the digits it
prints.

The inputs are the committed ones. `c1a()` correlates ordo's centres for the claim and the second run, which come
from games under the workstation's `.tuning/`; `reproduce_set()` holds those centres to within 0.051 of the
recorded readings' tables (S152_gauntlet_reading.txt, S152_second_reading.txt), so those tables, printed to 0.1,
stand in for them here; `S267_gauntlet_reading.txt` and `S240_rating_report.txt` are read as `c1a()` reads them.
Also printed: the largest gap between the record's solves and S380_zero.txt's own per-anchor lines, and each r by a
second, plain-sum formula. No chess judgement; it is arithmetic. Last line S440-PEARSON-DONE or S440-PEARSON-FAILED.
"""

import importlib.util
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def main():
    spec = importlib.util.spec_from_file_location('S380_causes', os.path.join(HERE, 'S380_causes.py'))
    c = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(c)
    print('# python %s; statistics.correlation %s' % (sys.version.split()[0],
                                                       'present' if hasattr(c.statistics, 'correlation') else 'absent'))
    data = os.path.join(ROOT, 'adocs', 'data')
    claim, _ = c.recorded_table(os.path.join(data, c.RECORDED['claim'][0]), c.RECORDED['claim'][1], c.NINE)
    second, _ = c.recorded_table(os.path.join(data, c.RECORDED['second'][0]), c.RECORDED['second'][1], c.NINE)
    claim = {k: v[0] for k, v in claim.items()}
    second = {k: v[0] for k, v in second.items()}
    with open(os.path.join(data, 'S380_zero.txt'), encoding='utf-8') as fh:
        zero = fh.read().splitlines()
    # S380_zero.txt's own per-anchor solves for the nine, in its two `solve` blocks, against the records.
    blocks = []
    cur = None
    for line in zero:
        m = re.match(r'^  (.+?) +solve +([0-9.]+) +bootstrap sd', line)
        if m:
            if cur is None:
                cur = {}
                blocks.append(cur)
            cur[m.group(1)] = float(m.group(2))
        else:
            cur = None
    gap = max(max(abs(blocks[0][a] - claim[a]) for a in c.NINE), max(abs(blocks[1][a] - second[a]) for a in c.NINE))
    print('# the records against S380_zero.txt\'s first two solve blocks: largest gap %.2f' % gap)

    rec, _ = c.recorded_table(os.path.join(data, 'S267_gauntlet_reading.txt'),
                              '=== as solved, with the ratings the run read ===', c.S267_SIX)
    rows, _ = c.S267.read_report(os.path.join(data, 'S240_rating_report.txt'))
    s240 = {r['uci']: r['y'] for r in rows}
    common = tuple(n for n in c.NINE if n in s240)
    pairs = [('S152 10+0.2 x S152 30+0.6', claim, second, c.NINE),
             ('S267 x S152 10+0.2', {k: v[0] for k, v in rec.items()}, claim, c.S267_SIX),
             ('S240 x S152 10+0.2', s240, claim, common)]
    ok = True
    for label, x, y, names in pairs:
        ox, oy = c.offsets(x, names), c.offsets(y, names)
        xs, ys = [ox[n] for n in names], [oy[n] for n in names]
        r = c.pearson(xs, ys)
        mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
        plain = (sum((a - mx) * (b - my) for a, b in zip(xs, ys))
                 / math.sqrt(sum((a - mx) ** 2 for a in xs) * sum((b - my) ** 2 for b in ys)))
        iv = c.fisher_interval(r, len(names))
        stat = '%s: r %.3f over %d anchors (%s)%s' % (label, r, len(names), ', '.join(names),
                                                      ', 95 %% [%.3f, %.3f]' % iv if iv else '')
        held = [line for line in zero if line.endswith(stat)]
        print('%s\n  r %.15f, plain-sum formula %.15f, apart %.1e\n  S380_zero.txt holds it: %s' % (
            stat, r, plain, abs(r - plain), 'yes, line %d' % (zero.index(held[0]) + 1) if held else 'NO'))
        ok = ok and len(held) == 1
    print('S440-PEARSON-DONE' if ok else 'S440-PEARSON-FAILED: a stat is not the record\'s')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
