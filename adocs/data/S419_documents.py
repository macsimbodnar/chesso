#!/usr/bin/env python3
"""S419's inventory of the documents: sizes, who reads them, and what in them is history.

    python3 -I -B adocs/data/S419_documents.py [--commit SHA]            # the inventory
    python3 -I -B adocs/data/S419_documents.py --sample K SEED [--commit SHA]

Everything is read from one commit through git (`git show`, `git ls-tree`,
`git grep`), never from the working tree, so the reading is the commit's.
Standard library only; it prints the commit it read first.

What it counts, per document (the manuals, the rule files and the four shared
files under `adocs/`):

- bytes and lines; headings outside ``` fences; lines inside fences;
- `id lines`: lines naming a step (`S` and three digits) or a decision
  (`DEC-` and three digits);
- `since lines`: lines holding `since`, `until`, `before` or `after` followed by
  a step id, a decision id or a date, the form a dated clause takes;
- `shared lines`: lines inside a run of ten words, lower-cased, that occurs
  verbatim in another of the documents (a paraphrase is not counted);
- the six longest sections of `DEV_MANUAL.md`, `specs.md`, `MANUAL.md` and
  `TOOLCHAIN.md`;
- `run-directory paths`: distinct strings `.tuning/<path>` the document holds,
  which S358's archive table reads as records of the entries they name;
- the rule that sends a reader there: a phrase from `AGENTS.md` or `CLAUDE.md`,
  found in the rule file at the commit with its line, whitespace flattened;
- the files under `tests/` and `tools/` whose text names the document, each with
  the count of lines naming it and how many of those are comment lines.

For the three plan directories and `adocs/audit/`: files, bytes and lines; for
`plan_done/` the largest files and the step ids no directory holds; for
`decisions.md` its entries, sizes, explicit marks and the headings that name only
done steps; for `status.md` its dated sections and its Parked block; for the
audit reports their findings by `Status:` line.

`--sample K SEED` draws a seeded sample of checkable statements: lines outside
fences of the manuals, the rule files and `specs.md` that hold a backticked
option (`--name`), a backticked path with a `/` or a file suffix, or the word
`default`; K per document, drawn with `random.Random(SEED)` over the document's
candidate lines in order. Each is then checked against the code by hand; the
verdicts are in `S419_inventory.md`.
"""

import argparse
import collections
import random
import re
import statistics
import subprocess
import sys

DOCS = ('DEV_MANUAL.md', 'MANUAL.md', 'TOOLCHAIN.md', 'AGENTS.md', 'CLAUDE.md',
        'adocs/status.md', 'adocs/plan.md', 'adocs/specs.md', 'adocs/decisions.md')
SAMPLED = ('DEV_MANUAL.md', 'MANUAL.md', 'TOOLCHAIN.md', 'AGENTS.md', 'CLAUDE.md', 'adocs/specs.md')
DIRS = ('adocs/plan_done/', 'adocs/plan_todo/', 'adocs/plan_current/', 'adocs/audit/')

# (document, rule file, phrase): the rule that sends a reader to the document.
RULES = (
    ('adocs/status.md', 'AGENTS.md', '`adocs/status.md` — last done, in progress, next, blocked, parked.'),
    ('adocs/status.md', 'AGENTS.md', '`status.md`: rewrite by hand at the end of any turn that changed plan state.'),
    ('adocs/plan.md', 'AGENTS.md', '`adocs/plan.md` — what is being built, and the ordered open steps.'),
    ('adocs/specs.md', 'AGENTS.md', 'Read whole before changing behaviour'),
    ('adocs/decisions.md', 'AGENTS.md', 'Never read whole: grep the index by id or topic.'),
    ('adocs/decisions.md', 'AGENTS.md', 'Index on top, newest entry last, ids never reused.'),
    ('adocs/plan_done/', 'AGENTS.md', '`plan_done/` is history: never edit, rewrite, or delete anything in it.'),
    ('adocs/plan_todo/', 'AGENTS.md', '| `adocs/plan_todo/` | agreed, not started |'),
    ('adocs/plan_current/', 'AGENTS.md', '| `adocs/plan_current/` | in progress |'),
    ('adocs/audit/', 'AGENTS.md', 'Reports are evidence: never overwrite one'),
    ('DEV_MANUAL.md', 'AGENTS.md', 'The developer-facing document is `DEV_MANUAL.md`, and it and `MANUAL.md` are checked at every step completion'),
    ('MANUAL.md', 'AGENTS.md', 'refresh it only after `specs.md` and `MANUAL.md` describe the change.'),
    ('TOOLCHAIN.md', 'CLAUDE.md', "Read `TOOLCHAIN.md`'s \"The chess oracle, and the one way to ask it that lies\""),
    ('AGENTS.md', 'CLAUDE.md', '@AGENTS.md'),
    ('CLAUDE.md', 'AGENTS.md', 'Claude Code entry point: `CLAUDE.md` containing `@AGENTS.md`.'),
)

ID = re.compile(r'\b(?:S\d{3}|DEC-\d{3})\b')
TUNING = re.compile(r'\.tuning/[A-Za-z0-9_.+\-/*{]+')
SINCE = re.compile(r'\b(?:since|until|before|after)\s+`?(?:S\d{3}|DEC-\d{3}|20\d\d-\d\d-\d\d)', re.I)
WORD = re.compile(r"[a-z0-9_'`.-]+")
HEADING = re.compile(r'#{1,6} ')
DATED = re.compile(r'^## (20\d\d-\d\d-\d\d)')
CHECKABLE = re.compile(r'`--[a-z][a-z0-9-]*`|`[^`\s]*(?:/|\.(?:py|sh|md|txt|tsv|cpp|hpp|log|epd|pgn))[^`\s]*`|\bdefault\b')
DEC_HEAD = re.compile(r'^## (DEC-(\d{3}))\s+(20\d\d-\d\d-\d\d)\s+(.*)$')
STEP_REF = re.compile(r'\bS(\d{3})\b')
AMEND = re.compile(r'(?:amends|amended by|supersedes|superseded by|Supersedes:)\s*`?DEC-\d{3}', re.I)
VOID = re.compile(r'^\*\*VOID\b', re.M)
STATUS_LINE = re.compile(r'^Status:\s*(\w+)', re.M)
N = 10


def git(*args):
    return subprocess.run(('git',) + args, check=True, capture_output=True).stdout.decode('utf-8', 'replace')


def show(commit, path):
    return git('show', f'{commit}:{path}')


def ls(commit, prefix):
    out = git('ls-tree', '-r', '-l', commit, '--', prefix)
    rows = []
    for line in out.splitlines():
        meta, path = line.split('\t', 1)
        size = meta.split()[3]
        rows.append((path, int(size) if size.isdigit() else 0))
    return rows


def split_lines(text):
    lines = text.split('\n')
    if lines and lines[-1] == '':
        lines.pop()
    return lines


def fenced_flags(lines):
    """For each line, whether it lies inside a ``` fence (fence lines count as inside)."""
    inside, out = False, []
    for line in lines:
        if line.startswith('```'):
            out.append(True)
            inside = not inside
            continue
        out.append(inside)
    return out


def flat(s):
    return ' '.join(s.split())


def shared_lines(texts):
    """document -> set of line numbers inside a 10-word run that occurs in another document."""
    words, owners = {}, collections.defaultdict(set)
    for doc, text in texts.items():
        ws = [(w, i + 1) for i, line in enumerate(split_lines(text)) for w in WORD.findall(line.lower())]
        words[doc] = ws
        for k in range(len(ws) - N + 1):
            owners[' '.join(w for w, _ in ws[k:k + N])].add(doc)
    out = {}
    for doc, ws in words.items():
        hit = set()
        for k in range(len(ws) - N + 1):
            if owners[' '.join(w for w, _ in ws[k:k + N])] - {doc}:
                hit.update(i for _, i in ws[k:k + N])
        out[doc] = hit
    return out


def readers(commit, doc):
    """Files under tests/ and tools/ whose text names the document: (path, lines, comment lines).
    The name is matched with no letter, digit or `_` before it, so `DEV_MANUAL.md` is not
    `MANUAL.md`. A comment line starts, after its indent, with `#`, `//`, `/*` or `*`; a Python docstring line is
    not told apart and counts as code."""
    name = doc.rstrip('/').split('/')[-1]
    pattern = '(^|[^A-Za-z0-9_])' + re.escape(name) + ('/' if doc.endswith('/') else '')
    try:
        out = git('grep', '-n', '-E', pattern, commit, '--', 'tests', 'tools')
    except subprocess.CalledProcessError:
        return []
    count, comment = collections.Counter(), collections.Counter()
    for line in out.splitlines():
        path, _, text = line[len(commit) + 1:].split(':', 2)
        count[path] += 1
        if text.lstrip().startswith(('#', '//', '/*', '*')):
            comment[path] += 1
    return sorted((p, count[p], comment[p]) for p in count)


def decisions_stats(text, states):
    lines = split_lines(text)
    heads = [(i, DEC_HEAD.match(l)) for i, l in enumerate(lines) if DEC_HEAD.match(l)]
    entries = []
    for k, (i, m) in enumerate(heads):
        end = heads[k + 1][0] if k + 1 < len(heads) else len(lines)
        body = '\n'.join(lines[i:end])
        entries.append((int(m.group(2)), m.group(3), m.group(4), end - i, body))
    ids = [e[0] for e in entries]
    sizes = sorted(e[3] for e in entries)
    deciles = [sizes[int(len(sizes) * q / 10)] for q in range(1, 10)]
    missing = [d for d in range(min(ids), max(ids) + 1) if d not in set(ids)]
    void = [e[0] for e in entries if VOID.search(e[4])]
    void_table = len(re.findall(r'^\| DEC-\d{3} \| DEC-\d{3} \|', text, re.M))
    amenders = [e[0] for e in entries if AMEND.search(e[4])]
    named_steps, only_done = 0, 0
    for e in entries:
        steps = set(STEP_REF.findall(e[2]))
        if steps:
            named_steps += 1
            if all(states.get('S' + s) in ('done', None) for s in steps):
                only_done += 1
    short = [e[0] for e in entries if e[0] >= 406 and 'Context:' not in e[4] and 'Rejected:' not in e[4]]
    from_406 = [e[0] for e in entries if e[0] >= 406]
    months = collections.Counter(e[1][:7] for e in entries)
    month_lines = collections.Counter()
    for e in entries:
        month_lines[e[1][:7]] += e[3]
    index_rows = sum(1 for l in lines[:heads[0][0]] if re.match(r'\|\s*DEC-\d{3}', l)) if heads else 0
    return {
        'entries': len(entries), 'first': min(ids), 'last': max(ids), 'missing ids': missing,
        'lines before the first entry': heads[0][0] if heads else 0,
        'index rows before the first entry (`| DEC-nnn` rows)': index_rows,
        'entry lines median': statistics.median(sizes), 'entry lines deciles': deciles,
        'entry lines max': sizes[-1],
        'VOID banners (`**VOID` at a line start inside an entry)': void,
        'rows of the VOID table (`| DEC-nnn | DEC-nnn |`)': void_table,
        'entries holding a tight amend/supersede phrase': len(amenders),
        'headings naming a step': named_steps,
        'of them naming only steps that are done or have no file': only_done,
        'entries from DEC-406 on': len(from_406), 'of them with no Context: and no Rejected: field': len(short),
        'entries by month': dict(sorted(months.items())), 'lines by month': dict(sorted(month_lines.items())),
    }


def status_stats(text):
    lines = split_lines(text)
    secs = [i for i, l in enumerate(lines) if l.startswith('## ')]
    dated = [i for i in secs if DATED.match(lines[i])]
    parked = [i for i in secs if lines[i].startswith('## Parked')]
    out = {'sections': len(secs), 'dated sections': len(dated)}
    if dated:
        nxt = [i for i in secs if i > dated[0]]
        newest_end = nxt[0] if nxt else len(lines)
        out['newest dated section'] = lines[dated[0]][:60]
        out['lines of the newest dated section'] = newest_end - dated[0]
        out['lines of the older dated sections'] = (parked[0] if parked else len(lines)) - newest_end
        out['oldest dated section'] = lines[dated[-1]][:60]
    if parked:
        block = lines[parked[0]:]
        out['lines of the Parked block'] = len(block)
        items = [l for l in block if l.startswith('  - ')]
        out['items in Parked (lines starting `  - `)'] = len(items)
        out['of them starting struck through (`  - ~~`)'] = sum(1 for l in items if l.startswith('  - ~~'))
    out['lines before the first section'] = secs[0] if secs else len(lines)
    return out


def step_states(commit):
    states = {}
    for d, s in (('adocs/plan_done/', 'done'), ('adocs/plan_current/', 'current'), ('adocs/plan_todo/', 'todo')):
        for path, _ in ls(commit, d):
            m = re.match(r'.*/(S\d{3})_', path)
            if m:
                states[m.group(1)] = s
    return states


def inventory(commit):
    print(f'commit {commit}')
    texts = {d: show(commit, d) for d in DOCS}
    agents_claude = {f: flat(show(commit, f)) for f in ('AGENTS.md', 'CLAUDE.md')}
    shared = shared_lines({d: t for d, t in texts.items() if d != 'adocs/decisions.md'})
    print('\n## Documents\n')
    print('document\tbytes\tlines\theadings\tfenced lines\tid lines\tsince lines\tshared lines'
          '\trun-directory paths')
    for d in DOCS:
        t = texts[d]
        lines = split_lines(t)
        fence = fenced_flags(lines)
        heads = sum(1 for l, f in zip(lines, fence) if not f and HEADING.match(l))
        ids = sum(1 for l in lines if ID.search(l))
        since = sum(1 for l in lines if SINCE.search(l))
        sh = len(shared.get(d, ())) if d in shared else '-'
        paths = len({m.rstrip('.') for m in TUNING.findall(t)})
        print(f'{d}\t{len(t.encode())}\t{len(lines)}\t{heads}\t{sum(fence)}\t{ids}\t{since}\t{sh}\t{paths}')
    for d in ('DEV_MANUAL.md', 'adocs/specs.md', 'MANUAL.md', 'TOOLCHAIN.md'):
        lines = split_lines(texts[d])
        fence = fenced_flags(lines)
        heads = [(i, len(l) - len(l.lstrip('#')), l.strip()) for i, (l, f) in enumerate(zip(lines, fence))
                 if not f and HEADING.match(l)]
        secs = []
        for k, (i, lv, title) in enumerate(heads):
            end = next((j for j, lv2, _ in heads[k + 1:] if lv2 <= lv), len(lines))
            secs.append((end - i, i + 1, title))
        top = sorted((x for x in secs if not x[2].startswith('# ')), key=lambda x: (-x[0], x[1]))[:6]
        print(f'\n{d}, its six longest sections below the title (lines, a section running to the next heading of its level or higher):')
        for n, i, title in top:
            print(f'  {n}\tline {i}\t{title[:90]}')
    print('\n## The rule that sends a reader there (phrase found in the rule file at the commit)\n')
    for doc, rule, phrase in RULES:
        text = show(commit, rule)
        line = next((i + 1 for i, l in enumerate(split_lines(text)) if flat(phrase)[:40] in flat(l)), None)
        found = flat(phrase) in agents_claude[rule]
        print(f'{doc}\t{rule}\t{"line " + str(line) if line else "wrapped"}\t{"found" if found else "NOT FOUND"}\t{phrase}')
    print('\n## Files under tests/ and tools/ whose text names each document (lines; of them comment lines)\n')
    for d in DOCS + DIRS:
        rows = readers(commit, d)
        print(f'{d}: {len(rows)} files')
        for path, count, comment in rows:
            print(f'  {path}\t{count}\t{comment}')
    states = step_states(commit)
    print('\n## The plan directories and the audit reports\n')
    print('directory\tfiles\tbytes\tlines')
    for d in DIRS:
        rows = [r for r in ls(commit, d) if not r[0].endswith('.gitkeep')]
        nlines = sum(len(split_lines(show(commit, p))) for p, _ in rows)
        print(f'{d}\t{len(rows)}\t{sum(s for _, s in rows)}\t{nlines}')
    done = sorted(((s, p) for p, s in ls(commit, 'adocs/plan_done/') if p.endswith('.md')), reverse=True)
    total = sum(s for s, _ in done)
    over50 = [s for s, _ in done if s > 50000]
    print(f'plan_done/: {len(over50)} files over 50000 bytes hold {sum(over50)} of {total} bytes')
    print('plan_done/ largest ten: ' + ', '.join(f'{p.split("/")[-1][:4]} {s}' for s, p in done[:10]))
    top = max(int(k[1:]) for k in states)
    absent = [f'S{n:03d}' for n in range(1, top + 1) if f'S{n:03d}' not in states]
    print(f'step ids S001 to S{top:03d}: {len(states)} with a file, {len(absent)} without: {" ".join(absent)}')
    by_state = collections.Counter(states.values())
    print('step files by directory: ' + ', '.join(f'{k} {v}' for k, v in sorted(by_state.items())))
    statuses = collections.Counter()
    for p, _ in ls(commit, 'adocs/audit/'):
        if p.endswith('.md'):
            statuses.update(s.lower() for s in STATUS_LINE.findall(show(commit, p)))
    print('audit `Status:` lines: ' + ', '.join(f'{k} {v}' for k, v in sorted(statuses.items())))
    print('\n## adocs/decisions.md\n')
    for k, v in decisions_stats(texts['adocs/decisions.md'], states).items():
        print(f'{k}: {v}')
    print('\n## adocs/status.md\n')
    for k, v in status_stats(texts['adocs/status.md']).items():
        print(f'{k}: {v}')


def sample(commit, k, seed):
    print(f'commit {commit}')
    print(f'sample: {k} per document, random.Random({seed}), drawn in the order {", ".join(SAMPLED)}')
    rnd = random.Random(seed)
    for d in SAMPLED:
        lines = split_lines(show(commit, d))
        fence = fenced_flags(lines)
        cand = [i for i, (l, f) in enumerate(zip(lines, fence)) if not f and CHECKABLE.search(l)]
        picks = sorted(rnd.sample(cand, k))
        print(f'\n{d}: {len(cand)} candidate lines')
        for i in picks:
            print(f'  {d}:{i + 1}\t{lines[i].strip()[:300]}')


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--commit', default='HEAD')
    ap.add_argument('--sample', nargs=2, type=int, metavar=('K', 'SEED'))
    a = ap.parse_args(argv)
    commit = git('rev-parse', a.commit).strip()
    if a.sample:
        sample(commit, *a.sample)
    else:
        inventory(commit)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
