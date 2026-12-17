#!/usr/bin/env python3
"""S427: the eight rampart fixtures before and after, case by case, and python-chess's reading of every case.

    ~/.venv/chess/bin/python -I -B adocs/data/S427_fixture_cases.py --repo . --base 254ea3ad

The base's files are read with `git show <base>:tests/assets/test_jsons/<name>.json`, the new ones from the
working tree under --repo. It prints, in order:

  1. per file: bytes, sha256, cases, the JSON keys only one side has, a final newline;
  2. case by case, matched by index in `testCases`: every case whose start, description, move set or a move's
     `fen` differs, every case only one side has, and the cases that differ only by upstream's `x-fen` field
     (or its one `x=fen` spelling), which no test reads;
  3. tests/test_helpers.hpp's all_test_fens() both sides -- every start and expected `fen`, sorted bytewise and
     deduplicated, as std::sort and std::unique leave them -- with each position added or gone and its index;
  4. the rows of tests/test_eval_positions.hpp that are positions of all_test_fens() at or past the first added
     index: a rule that scans that list in order and picked one of them could pick an added position first;
  5. python-chess on every case of the new files: the start loads, the legal moves' SAN set is the expected
     `move` set, each result is `fen` in the form with a square after every double push
     (en_passant="fen") and `x-fen` where it is given in the legal form (en_passant="legal"), with every
     result where the two forms differ and no `x-fen` is given listed;
  6. the en-passant fields that are not "-" over starts and results, each side, and how many python-chess finds
     no pseudo-legal en passant on (`has_pseudo_legal_en_passant()`): the count tests/test_chesso.cpp and
     tests/test_movegen.cpp quote above matches_pre_xfen_fixture.

Exit 0 when section 5 finds no disagreement but listed missing `x-fen` fields, 1 otherwise, 2 on a usage or git
failure. Section 5 needs python-chess; nothing else does.
"""

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys

NAMES = ['castling', 'checkmates', 'famous', 'pawns', 'promotions', 'stalemates', 'standard', 'taxing']
XFEN_KEYS = ('x-fen', 'x=fen')


def git_show(repo, rev, path):
    run = subprocess.run(['git', '-C', repo, 'show', '%s:%s' % (rev, path)], capture_output=True)
    if run.returncode != 0:
        sys.stderr.write(run.stderr.decode(errors='replace'))
        sys.exit(2)
    return run.stdout


def keys_of(obj, prefix=''):
    out = set()
    if isinstance(obj, dict):
        for k, v in obj.items():
            out.add(prefix + k)
            out |= keys_of(v, prefix + k + '.')
    elif isinstance(obj, list):
        for v in obj:
            out |= keys_of(v, prefix + '[].')
    return out


def without_xfen(case):
    c = json.loads(json.dumps(case))
    for k in XFEN_KEYS:
        c['start'].pop(k, None)
        for e in c['expected']:
            e.pop(k, None)
    return c


def all_test_fens(files):
    out = []
    for name in NAMES:
        for c in files[name]['testCases']:
            out.append(c['start']['fen'])
            out.extend(e['fen'] for e in c['expected'])
    return sorted(set(out))


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', default='.')
    ap.add_argument('--base', required=True)
    args = ap.parse_args(argv)
    repo = os.path.abspath(args.repo)

    old_bytes, new_bytes = {}, {}
    for name in NAMES:
        path = 'tests/assets/test_jsons/%s.json' % name
        old_bytes[name] = git_show(repo, args.base, path)
        with open(os.path.join(repo, path), 'rb') as handle:
            new_bytes[name] = handle.read()
    old = {n: json.loads(old_bytes[n]) for n in NAMES}
    new = {n: json.loads(new_bytes[n]) for n in NAMES}

    base = subprocess.run(['git', '-C', repo, 'rev-parse', '--verify', args.base + '^{commit}'],
                          capture_output=True, text=True)
    if base.returncode != 0:
        sys.stderr.write(base.stderr)
        return 2
    print('== 1. the files, base %s against the working tree' % base.stdout.strip())
    for name in NAMES:
        o, n = old_bytes[name], new_bytes[name]
        print('%-11s bytes %6d -> %6d  cases %2d -> %2d  final newline %s -> %s' % (
            name, len(o), len(n), len(old[name]['testCases']), len(new[name]['testCases']),
            o.endswith(b'\n'), n.endswith(b'\n')))
        print('            sha256 %s -> %s' % (hashlib.sha256(o).hexdigest(), hashlib.sha256(n).hexdigest()))
        ko, kn = keys_of(old[name]), keys_of(new[name])
        if kn - ko or ko - kn:
            print('            keys only after %s, only before %s' % (sorted(kn - ko), sorted(ko - kn)))

    print()
    print('== 2. case by case, by index in testCases')
    for name in NAMES:
        oc, nc = old[name]['testCases'], new[name]['testCases']
        xfen_only = []
        for i in range(max(len(oc), len(nc))):
            if i >= len(oc):
                print('%s[%d] ADDED: start %s, %d expected moves, description %r' % (
                    name, i, nc[i]['start']['fen'], len(nc[i]['expected']),
                    nc[i]['start'].get('description')))
                continue
            if i >= len(nc):
                print('%s[%d] GONE: start %s' % (name, i, oc[i]['start']['fen']))
                continue
            a, b = oc[i], without_xfen(nc[i])
            if a == b:
                if oc[i] != nc[i]:
                    fields = sum(1 for e in nc[i]['expected'] for k in XFEN_KEYS if k in e)
                    spelled = [k for e in nc[i]['expected'] for k in e if k == 'x=fen']
                    xfen_only.append('%d (%d%s)' % (i, fields, ', one spelled x=fen' if spelled else ''))
                continue
            print('%s[%d] CHANGED' % (name, i))
            if a.get('description') != b.get('description'):
                print('    description %r -> %r' % (a.get('description'), b.get('description')))
            if a['start'] != b['start']:
                print('    start %s -> %s' % (json.dumps(a['start']), json.dumps(b['start'])))
            am = {e['move']: e for e in a['expected']}
            bm = {e['move']: e for e in b['expected']}
            if set(am) != set(bm):
                print('    moves only before %s, only after %s' % (sorted(set(am) - set(bm)),
                                                                   sorted(set(bm) - set(am))))
            for m in sorted(set(am) & set(bm)):
                if am[m] != bm[m]:
                    print('    move %s: %s -> %s' % (m, json.dumps(am[m]), json.dumps(bm[m])))
            if [e['move'] for e in a['expected']] != [e['move'] for e in b['expected']]:
                print('    the expected moves\' order differs')
        if xfen_only:
            print('%s: differ by the x-fen field alone, index (fields): %s' % (name, ', '.join(xfen_only)))

    print()
    print('== 3. all_test_fens()')
    fo, fn = all_test_fens(old), all_test_fens(new)
    so, sn = set(fo), set(fn)
    added = [f for f in fn if f not in so]
    gone = [f for f in fo if f not in sn]
    print('positions %d -> %d, added %d, gone %d' % (len(fo), len(fn), len(added), len(gone)))
    for f in added:
        print('  + %4d %s' % (fn.index(f), f))
    for f in gone:
        print('  - %4d %s' % (fo.index(f), f))
    first_added = min((fn.index(f) for f in added), default=None)

    print()
    print('== 4. tests/test_eval_positions.hpp rows of all_test_fens() at or past index %s' % first_added)
    fen_re = re.compile(r'"([1-8pnbrqkPNBRQK/]{15,} [wb] [-KQkq]+ [-a-h1-8]+ \d+ \d+)"')
    if first_added is not None:
        hpp = os.path.join(repo, 'tests', 'test_eval_positions.hpp')
        with open(hpp) as handle:
            for number, line in enumerate(handle, 1):
                for f in fen_re.findall(line):
                    if f in so and fn.index(f) >= first_added:
                        print('  line %d: index %d -> %d, %d added before it: %s' % (
                            number, fo.index(f), fn.index(f), fn.index(f) - fo.index(f), f))

    print()
    print('== 5. python-chess on every case of the tree\'s files')
    import chess
    print('python-chess %s' % chess.__version__)
    bad = 0
    no_xfen = 0
    cases = moves = xfen = 0
    for name in NAMES:
        for i, case in enumerate(new[name]['testCases']):
            cases += 1
            tag = '%s[%d]' % (name, i)
            board = chess.Board(case['start']['fen'])
            if not board.is_valid() or board.fen(en_passant='fen') != case['start']['fen']:
                print('%s START %s' % (tag, case['start']['fen']))
                bad += 1
            legal = {board.san(m): m for m in board.legal_moves}
            want = {e['move']: e for e in case['expected']}
            if set(legal) != set(want) or len(want) != len(case['expected']):
                print('%s MOVES only python-chess %s, only the file %s' % (
                    tag, sorted(set(legal) - set(want)), sorted(set(want) - set(legal))))
                bad += 1
                continue
            for san, e in want.items():
                moves += 1
                after = board.copy()
                after.push(legal[san])
                if after.fen(en_passant='fen') != e['fen']:
                    print('%s %s FEN %s, python-chess %s' % (tag, san, e['fen'], after.fen(en_passant='fen')))
                    bad += 1
                given = [e[k] for k in XFEN_KEYS if k in e]
                if given:
                    xfen += 1
                    if after.fen(en_passant='legal') != given[0]:
                        print('%s %s X-FEN %s, python-chess %s' % (tag, san, given[0],
                                                                  after.fen(en_passant='legal')))
                        bad += 1
                elif after.fen(en_passant='legal') != e['fen']:
                    print('%s %s no x-fen given; legal form %s' % (tag, san, after.fen(en_passant='legal')))
                    no_xfen += 1
    print('cases %d, moves %d, x-fen fields %d: %d disagreements, %d results with no x-fen where the forms differ'
          % (cases, moves, xfen, bad, no_xfen))

    print()
    print('== 6. en-passant fields not "-", starts and results, with repeats')
    for label, files in (('base', old), ('tree', new)):
        total = uncapturable = 0
        for name in NAMES:
            for c in files[name]['testCases']:
                for f in [c['start']['fen']] + [e['fen'] for e in c['expected']]:
                    if f.split()[3] != '-':
                        total += 1
                        if not chess.Board(f).has_pseudo_legal_en_passant():
                            uncapturable += 1
        print('%s: %d, of which %d have no pseudo-legal en passant' % (label, total, uncapturable))

    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
