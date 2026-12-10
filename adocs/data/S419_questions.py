#!/usr/bin/env python3
"""S419's reading of the questions `adocs/status.md` puts to the owner, against the decisions that answer them.

    python3 -I -B adocs/data/S419_questions.py [--commit SHA] [--from N] [--to N]

Reads `adocs/status.md` and `adocs/decisions.md` from one commit through git
and prints the commit first. Standard library only.

A BLOCK is a bullet (a line starting `- ` after its indent) or a paragraph (lines
between blank lines) of a dated `## ` section or of the Parked block. A block
ASKS THE OWNER when it holds one of the phrases in `ASKS`. For each such block
the script prints its section, its first line number, the step ids and
decision ids it names, and the decisions from DEC-`--from` to DEC-`--to`
(default 406 to 421) whose text names one of those step ids or decision ids:
a candidate answer, read by hand, never taken as one by the script. A block
whose ids no decision in the range names is printed as `no decision in range`.

The block's own text is not printed: status.md names run directories, and an
output tied to this script that named one would hold it in S358's table. Read
the block at its line.

A second list reads `adocs/decisions.md` whole for the clauses that leave
something WITH THE OWNER, by the pattern `LEFT` (a verb such as `stays`,
`left`, `put`, `asked`, `is`, up to two words, then `with`, `to`, `of` or `for`
`the owner`; or `still`, `stays`, `is` ... `the owner's` or `his`). For each it
prints the decision, the line and the matched phrase, never the line's text.
Which of them are still open is read by hand, against the later decisions.

It answers nothing itself. Which question a decision closes is read by a person,
and the verdicts are in `S419_inventory.md`.
"""

import argparse
import re
import subprocess
import sys

ASKS = re.compile(r"for the owner|to the owner|owner's to|the owner's eye|still his|waiting on the owner|"
                  r"wait on the owner|asked of the owner|put to him|for his word|questions? (?:for|to) him|"
                  r"the owner, not blocking|not yet ruled|has not answered", re.I)
SECTION = re.compile(r'^## (.*)$')
STEP = re.compile(r'\bS\d{3}\b')
LEFT = re.compile(r"\b(?:still|stays?|remains?|left|kept|keeps?|is|are|goes?|asked|put|reserved)(?: [a-z]+){0,2} "
                  r"(?:with|to|of|for) the owner\b"
                  r"|\b(?:still|stays?|remains?|left|is|are) (?:the owner's|his)"
                  r"(?: (?:call|decision|choice|question|ruling))?\b", re.I)
DEC = re.compile(r'\bDEC-(\d{3})\b')
DEC_HEAD = re.compile(r'^## DEC-(\d{3})\s')


def git(*args):
    return subprocess.run(('git',) + args, check=True, capture_output=True).stdout.decode('utf-8', 'replace')


def blocks(lines):
    """(section title, first line number, text) for every block under a `## ` heading."""
    out, title, cur, start = [], None, [], 0

    def flush():
        if cur and title is not None:
            out.append((title, start + 1, ' '.join(l.strip() for l in cur)))

    for i, line in enumerate(lines):
        m = SECTION.match(line)
        if m:
            flush()
            title, cur = m.group(1), []
            continue
        if not line.strip() or re.match(r'\s*- ', line):
            flush()
            cur = [line] if line.strip() else []
            start = i
            continue
        if not cur:
            start = i
        cur.append(line)
    flush()
    return out


def decision_texts(text, lo, hi):
    out, cur, did = {}, [], None
    for line in text.split('\n'):
        m = DEC_HEAD.match(line)
        if m:
            if did is not None:
                out[did] = '\n'.join(cur)
            did, cur = int(m.group(1)), [line]
        elif did is not None:
            cur.append(line)
    if did is not None:
        out[did] = '\n'.join(cur)
    return {d: t for d, t in out.items() if lo <= d <= hi}


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--commit', default='HEAD')
    ap.add_argument('--from', dest='lo', type=int, default=406)
    ap.add_argument('--to', dest='hi', type=int, default=421)
    a = ap.parse_args(argv)
    commit = git('rev-parse', a.commit).strip()
    print(f'commit {commit}')
    status = git('show', f'{commit}:adocs/status.md').split('\n')
    decs = decision_texts(git('show', f'{commit}:adocs/decisions.md'), a.lo, a.hi)
    print(f'decisions read: DEC-{a.lo:03d} to DEC-{a.hi:03d}, {len(decs)} entries')
    found = [(t, n, b) for t, n, b in blocks(status) if ASKS.search(b)]
    sections = sorted({t for t, _, _ in found}, key=lambda t: -[n for tt, n, _ in found if tt == t][0])
    print(f'blocks asking the owner: {len(found)}, in {len(sections)} sections\n')
    print('line\tsection\tids named\tdecisions in range naming one of them')
    unanswered = 0
    for title, n, b in found:
        ids = sorted(set(STEP.findall(b)) | {'DEC-' + d for d in DEC.findall(b)})
        hits = sorted(d for d, txt in decs.items()
                      if any(re.search(r'\b' + re.escape(i) + r'\b', txt, re.I) for i in ids))
        hit = ', '.join(f'DEC-{d:03d}' for d in hits) if hits else 'no decision in range'
        unanswered += not hits
        print(f'{n}\t{title[:16]}\t{" ".join(ids) or "-"}\t{hit}')
    print(f'\nblocks whose ids no decision in range names: {unanswered} of {len(found)}')
    cur, left = None, []
    for n, line in enumerate(git('show', f'{commit}:adocs/decisions.md').split('\n'), 1):
        m = DEC_HEAD.match(line)
        if m:
            cur = 'DEC-' + m.group(1)
        left += [(cur, n, h.group(0)) for h in LEFT.finditer(line)]
    print(f'\n## Clauses of decisions.md leaving something with the owner: {len(left)} '
          f'in {len({d for d, _, _ in left})} decisions\n')
    print('decision\tline\tphrase')
    for d, n, ph in left:
        print(f'{d}\t{n}\t{ph}')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
