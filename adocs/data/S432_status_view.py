#!/usr/bin/env python3
"""S432's reading of `adocs/status.md` as it becomes the view: the open questions, and what the cut drops.

    python3 -I -B adocs/data/S432_status_view.py --commit SHA [--new REV]

Reads `adocs/status.md` at `--commit` (the step's base, `a68d02b9`), the same
file at S419's reading commit (`2f874677`), and the new `adocs/status.md` and
`adocs/decisions.md` from `--new`: `:` for the index (the default), or a
commit, so that a decision landing with the new file (DEC-446) is read. Everything is read through git, never from the working tree.
Standard library only. Prints the commits it read first.

Part 1, THE QUESTIONS. A BLOCK is a bullet or a paragraph of a `## ` section
of the old file, as `S419_questions.py` cuts them. A block ASKS when it holds
one of the phrases in `ASKS` (S419's, plus the forms a later section uses to
leave a ruling with the owner). A block whose text, whitespace flattened, is
in the file S419 read and which S419's own phrases match was ruled by S419's
inventory (`S419_inventory.md`, section 6) and is counted, not re-ruled; its
residue is `SECTION6` below. Every other asking block must match exactly one
key of `RULINGS`, the first words of its text (bold and strike marks dropped)
or `sha1:` and the first twelve hex digits of that text's sha1, and the script
refuses one that matches none or two, and a key that matches no block. A ruling is one of: `open` (Qn, asked now), `later` (Ln, asked on its
trigger), `todo` (the owner's to do, nothing to answer), `reverse` (a
coordinator's ruling, his to reverse, named on one line), `answered` (by the
decision named, whose text must hold the phrase given), `none` (the block
asks nothing that is open: the reason is given).

Every decision from DEC-406 on must have a row in `DECISIONS`, saying what it
answers or that it is the coordinator's; a decision without a row, or a row
naming no decision, is refused. Every `answered` row is checked against the
decision's text as `--new` holds it.

`RERULED` replaces S419's own ruling of a block this step judges otherwise
(its key must match exactly one of S419's blocks). `STEP_SOURCES` is the
source of a later item no block of the old file asks: a step file, held to a
phrase of its text at `--commit`.

THE LIST is `LIST`: the ids written into the new file. Each `Qn`, `Ln` and
`Tn` must open exactly one line of the new file (`**Qn.`, `- **Ln,`,
`- **Tn,`), a `Tn` inside its section "For you to do"; every `todo` ruling
names the `Tn` ids it is carried by, and every `reverse` ruling names a
decision or a phrase that must stand in the new file's section on the
coordinator's decisions, as must each decision `R` lists. A missing or doubled
id, a target the new file lacks, or an id no ruling is the source of is
refused.

Part 2, WHAT THE CUT DROPS (accept (3)). Every `adocs/data/` file name (as a
path or bare, when a file of that name is tracked there), step id, decision id
and commit sha (a hex token git resolves to a commit) that the old file names
and the new file does not; of those, the ones no other tracked text file names
at `--commit` (the old `status.md` excluded; a sha by its first seven digits;
`elsewhere` says how each kind is matched). Each is printed with its kind and the class of reason it needs
no carrying, which S432's step file states in words.

Exit 0 when everything is recognised; 2 on anything it refuses, with the
reason on stderr.
"""

import argparse
import hashlib
import re
import subprocess
import sys
import threading

S419_READ = '2f874677'
STATUS = 'adocs/status.md'
DECISIONS_MD = 'adocs/decisions.md'

S419_ASKS = (r"for the owner|to the owner|owner's to|the owner's eye|still his|waiting on the owner|"
             r"wait on the owner|asked of the owner|put to him|for his word|questions? (?:for|to) him|"
             r"the owner, not blocking|not yet ruled|has not answered")
S419_ASKED = re.compile(S419_ASKS, re.I)
ASKS = re.compile(S419_ASKS + r"|his to reverse|waits? for the owner|on his word|his yes|the owner's word"
                  r"|the owner may|on a yes", re.I)
SECTION = re.compile(r'^## (.*)$')
STEP = re.compile(r'\bS\d{3}\b')
DEC = re.compile(r'\bDEC-(\d{3})\b')
DEC_HEAD = re.compile(r'^## DEC-(\d{3})\s')
HEX = re.compile(r'(?<![0-9A-Za-z_./-])([0-9a-f]{7,40})(?![0-9A-Za-z_-])')
DATA_PATH = re.compile(r'adocs/data/([A-Za-z0-9_.+/-]*[A-Za-z0-9_+-])')
BARE = re.compile(r'(?<![A-Za-z0-9_./-])([A-Za-z0-9_+-][A-Za-z0-9_.+-]*\.[A-Za-z0-9]+)')

# The rulings of the blocks written after S419's reading, keyed by the first words of the block's text,
# whitespace flattened, the bullet's `- ` and bold marks dropped. kind, target, reason.
RULINGS = {
    'S457 is filed and not started': ('open', 'Q1', 'whether S457 is played before the release, carried or dropped'),
    "Worktrees: S126's own are removed at this close": ('open', 'Q2', "chesso-s126r's removal waits for his word"),
    'For the owner, none blocking: the S457 question above': (
        'open', 'Q1', 'Q1 and Q2; DEC-442 to DEC-445 on the line of reversible rulings; the push is his to do'),
    "DEC-444 rules it (the coordinator's, the owner's to reverse)": (
        'reverse', 'DEC-444', "the coordinator's, on the reversible line; what it leaves him is Q1"),
    'For the owner, one question, not blocking the close: whether S457': ('open', 'Q1', 'the same question'),
    "`DEV_MANUAL.md`, written here from the MacBook's tracked record": (
        'reverse', 'trap -p INT HUP', "the trap advice corrected to bash 3.2's reading by the coordinator's ruling, "
                                      "no decision"),
    "For the owner, none blocking: S403's items (13) and (14)": (
        'todo', 'T1, T2', 'the MacBook session for S403 and the push'),
    "DEC-443, by the coordinator, the owner's to reverse": ('reverse', 'DEC-443', "the coordinator's, his to reverse"),
    "The refactor's first step is S454, by DEC-442": ('reverse', 'DEC-442', "the coordinator's, his to reverse"),
    'For the owner: (1) DEC-442 is his to reverse': (
        'open', 'Q3', '(1) the reversible line; (2) Q3; (3) his to do; (4) Q4 and the points of 2026-12-11 15:00'),
    "For the owner, open from the MacBook's sections below": (
        'open', 'Q4', "the pin Q4; the trap advice corrected since (the coordinator's ruling); test_ledger by "
                      "DEC-446 (1); the Mac's local notes and its stash his to do"),
    'For the owner, open: (1) `clang-format.sh` pins 23': (
        'open', 'Q4', "(1) Q4; (2) corrected since by the coordinator's ruling; (3) DEC-446 (1); (4) and (5) his "
                      "to do"),
    'Ids: S440, DEC-440 and DEC-441 were taken on the Mac out of sequence': (
        'answered', 'DEC-440', 'while the workstation works are independent of its sequence'),
    'R9 is closed, no tree change': ('open', 'Q4', 'R9 answered by DEC-440 (5); the pin no machine runs is Q4'),
    "S440's first round, 2026-12-11 11:27 to 12:30": (
        'answered', 'DEC-446', 'still reads it above nine tenths of its limit'),
    "Ids taken on the Mac are out of sequence by the owner's word": (
        'answered', 'DEC-440', 'while the workstation works are independent of its sequence'),
    "By S199's rule both drift points read below their bands": (
        'reverse', 'DEC-423', "the coordinator's, his to reverse; the pin question it fed is DEC-424"),
    "S374 is done. The near point's half-width": ('answered', 'DEC-424', "risposta e' A ma rivalutare dopo"),
    'S126 stays open. Its close': ('none', '-', "names the owner's archive as a place; asks nothing"),
    '`plan.md`\'s "Where chesso stands" and "What this costs" are re-derived': (
        'later', 'L9', "one mutation pass instead of two, at S388's start; S447 and S448 are L7"),
    'S423 is closed (this commit)': ('none', '-', "quotes the owner's words of DEC-408; asks nothing"),
    'Eleven steps are filed, S440 to S450': ('later', 'L7', "the checkpoint at S446"),
    "Coordinator's rulings, none a recorded decision: the support library": (
        'later', 'L7', "tools/support/ is his to overturn at the checkpoint"),
    "Coordinator's rulings, none a recorded decision: S436 rests": (
        'later', 'L8', "S437's second group lands only on a yes naming each"),
    'Nothing is open to the owner now.': ('none', '-', "S419's own summary of its section 6, re-read as SECTION6"),
    'The machine, cause not found:': ('todo', 'T5', 'the I/O pressure: no cause found, only if it comes back'),
    # A block whose first words name an entry of the run directory is keyed by the sha1 of its flattened text,
    # so that no literal here names the entry (S358's archive table reads a script's literals as reads).
    'sha1:3bb91a8f4d43': ('none', '-', "a file under the run directory is left until the owner's word: the "
                                       "standing rule on removals (DEC-401 (4)), nothing asked"),
    'The owner answered on 2026-11-12, recorded uncommitted': (
        'answered', 'DEC-360', 'Asked on 2026-11-11, the owner answered on 2026-11-12'),
    'Put to the owner, blocking the step: (1) how the record is committed': (
        'answered', 'DEC-440', 'The reds are fixed first and the record is committed on the Mac after'),
}

# S419's residue (its inventory, section 6), re-read against every later decision and the tree at --commit.
# item, kind, target, check phrase (for `answered`, a phrase the decision's text holds), reason.
SECTION6 = [
    ('1', 'answered', 'DEC-360', 'Asked on 2026-11-11, the owner answered on 2026-11-12',
     "S267's early reading: he left it to the coordinator, which took it; S419 read no answer"),
    ('2 mop-up', 'answered', 'DEC-365', 'Asked on 2026-11-13 with three options',
     'he left it to the coordinator, which kept mop-up at zero; DEC-381 reopened it and S369 shipped it'),
    ('2 replay', 'answered', 'DEC-446', 'is not replayed for the speed dip DEC-363 kept',
     'never answered by him; ruled under his delegation, nothing being left to choose'),
    ('3 trainer', 'later', 'L1', '', "phase two's first question (DEC-384 (5))"),
    ('3 C6n', 'later', 'L2', '', "phase two's, beside the trainer (DEC-377 (6))"),
    ('4', 'later', 'L3', '', "money or hardware, asked once at S389's pre-registration"),
    ('5 Mac session', 'todo', 'T2', '', "S403's items (13) and (14)"),
    ('5 commit.cleanup', 'todo', 'T3', '', 'read unset on the Mac on 2026-12-10 (S403); kept unset'),
    ('5 S413', 'todo', 'T3', '', "the doctest URL check after the pull, as the developer manual describes"),
    ('5 README', 'todo', 'T4', '', 'his file clones by an SSH URL'),
    ('5 I/O', 'todo', 'T5', '', 'no cause found; only if it comes back'),
    ('6', 'answered', 'DEC-446', "S415's half-limit aim sets no rule",
     'the half-limit aim is no rule; the bar for any test or part is nine tenths of its limit'),
    ('7', 'answered', 'DEC-424', "risposta e' A ma rivalutare dopo", 'both pins kept'),
    ('7 again', 'later', 'L4', '', 'DEC-424 (2): looked at again after the next boundary that plays both'),
    ('8', 'later', 'L5', '', 'the bishop-and-knight term, with S431'),
    ('9', 'later', 'L6', '', "S127's phase, when the first network ships"),
    ('S437', 'later', 'L8', '', "the rule files' diff"),
    ('checkpoint', 'later', 'L7', '', "the refactor's checkpoint, S446"),
]

# S419's rulings this step judges otherwise, keyed as RULINGS are; each key must match exactly one block
# S419 ruled. kind, target, reason.
RERULED = {
    'Nothing is asked of the owner by S412.': (
        'later', 'L10', "S419 ruled it by DEC-411 to DEC-413, none of which rules the perft sources' terms; "
                        "S412's excludes leave them the owner's"),
}

# Later items no block of the old file asks: the step file that is their source, and a phrase of its text.
STEP_SOURCES = {
    'L11': ('S392', 'the transition decision, drafted for the owner and recorded with his word'),
}

# Every decision from DEC-406 on: what it answers, or that it is the coordinator's.
DECISIONS = {
    406: "the owner's: S407's question and the flat clause (route 4)",
    407: "the owner's: an agent's model and effort outside coding",
    408: "the owner's: the refactor; its checkpoint is L7",
    409: "the owner's: documents and data; (1) is this step",
    410: "the owner's: the gate-test series ends",
    411: "the owner's: S385's questions 1, 2, 3, 5, 6 and D-a, D-b, D-d, D-e",
    412: "the owner's: S385's D-c and question 4",
    413: "the owner's: S385's question 7",
    414: "the owner's: S406's two questions",
    415: "the owner's: S380's question, the sixteen anchors",
    416: "the owner's: DEC-394 (9)'s three",
    417: "the owner's: S345's two questions; the bishop-and-knight term's place is L5",
    418: "the owner's: S373's choice (a)",
    419: "the owner's: DEC-398 to DEC-404 ratified",
    420: "the owner's: S416's proposal (a)",
    421: "the owner's: S418's proposals",
    422: "coordinator's, his to reverse",
    423: "coordinator's, his to reverse",
    424: "the owner's: the drift pins; looked at again is L4",
    440: "the owner's: S403's two questions of 2026-12-10 and four more; the pin is left open, Q4",
    441: "the owner's: S440's R7 and R11",
    442: "coordinator's, his to reverse; the rule for two machines is Q3",
    443: "coordinator's, his to reverse",
    444: "coordinator's, his to reverse; S457's start is Q1",
    445: "coordinator's, his to reverse; S457's start is Q1",
    446: ("coordinator's, his to reverse; rules test_ledger's split, the half-limit aim and S124's part A; "
          "keeps DEC-440 to DEC-445 long"),
}

# The ids the new file carries, each once.
LIST = {
    'Q1': ('open', 'S457: played before the release, carried to phase three, or dropped; if carried, its files'),
    'Q2': ('open', 'the worktree chesso-s126r and its branch removed or kept'),
    'Q3': ('open', 'how two machines give out step and decision ids'),
    'Q4': ('open', "the format check's pinned major, 23, which no machine runs"),
    'L1': ('later', "the network's trainer and its dependency, at phase two"),
    'L2': ('later', "the generation's node budget, at phase two"),
    'L3': ('later', "money or hardware for measurement, at S389's pre-registration"),
    'L4': ('later', 'the two drift pins, after the next boundary that plays both'),
    'L5': ('later', 'the bishop-and-knight term, with S431'),
    'L6': ('later', "S127's phase, when the first network ships"),
    'L7': ('later', "the refactor's checkpoint, S446"),
    'L8': ('later', "S437's diff and its second group"),
    'L9': ('later', "one full mutation pass instead of two, at S388's start"),
    'L10': ('later', "the terms of the perft fixtures' sources, with S385 (6) before the cut"),
    'L11': ('later', "S392's transition decision, recorded with his word"),
    'T1': ('todo', 'the push'),
    'T2': ('todo', "the MacBook's day session: S403 (13), (14), S458's first reading"),
    'T3': ('todo', "the MacBook's stash, local notes, commit.cleanup and the doctest URL check"),
    'T4': ('todo', "his README's SSH URL"),
    'T5': ('todo', 'the I/O pressure, only if it comes back'),
    'R': ('reverse', 'DEC-422, DEC-423, DEC-442, DEC-443, DEC-444, DEC-445, DEC-446'),
}


def die(msg):
    print(f'S432_status_view: {msg}', file=sys.stderr)
    sys.exit(2)


def git(*args, check=True):
    r = subprocess.run(('git',) + args, capture_output=True)
    if check and r.returncode != 0:
        die(f'git {" ".join(args)} failed: {r.stderr.decode("utf-8", "replace").strip()}')
    return r


def show(rev, path):
    spec = f':{path}' if rev == ':' else f'{rev}:{path}'
    return git('show', spec).stdout.decode('utf-8', 'replace')


def norm(s):
    return re.sub(r'\s+', ' ', s).strip()


def blocks(lines):
    """(section title, first line number, text) for every block under a `## ` heading, as S419_questions.py."""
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


def key_of(text):
    t = re.sub(r'^-\s+', '', norm(text))
    return t.replace('**', '').replace('~~', '')


def decision_texts(text):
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
    return out


def check_answer(decs, target, phrase, what):
    m = re.fullmatch(r'DEC-(\d{3})', target)
    if not m or int(m.group(1)) not in decs:
        die(f'{what}: {target} is not a decision in the new tree')
    if norm(phrase) not in norm(decs[int(m.group(1))]):
        die(f'{what}: {target} does not hold the phrase "{phrase}"')


def part_questions(commit, new_rev, old, decs):
    old_s419 = norm(show(S419_READ, STATUS))
    asking = [(t, n, b) for t, n, b in blocks(old.split('\n')) if ASKS.search(b)]
    print(f'## 1. The questions\n')
    print(f'blocks asking the owner at {commit[:8]}: {len(asking)}')
    by_s419 = [x for x in asking if norm(x[2]) in old_s419 and S419_ASKED.search(x[2])]
    later = [x for x in asking if x not in by_s419]
    print(f'  read by S419 at {S419_READ} (its inventory, section 6): {len(by_s419)}')
    print(f'  ruled here: {len(later)}, written after S419 read the file or asking only by the wider pattern\n')
    used = {k: 0 for k in RULINGS}
    rows = []
    reruled = {k: 0 for k in RERULED}
    for title, n, b in by_s419:
        for k in RERULED:
            if key_of(b).startswith(k):
                reruled[k] += 1
    for k, c in reruled.items():
        if c != 1:
            die(f're-ruling "{k[:50]}" matches {c} of S419\'s blocks')
    for title, n, b in later:
        k = key_of(b)
        h = 'sha1:' + hashlib.sha1(k.encode()).hexdigest()[:12]
        hits = [r for r in RULINGS if (r == h if r.startswith('sha1:') else k.startswith(r))]
        if len(hits) != 1:
            die(f'block at line {n} ({title[:16]}) matches {len(hits)} rulings: "{k[:70]}"')
        used[hits[0]] += 1
        rows.append((n, title[:16], hits[0]))
    for k, c in used.items():
        if c != 1:
            die(f'ruling "{k[:50]}" matches {c} blocks')
    print('line\tsection\truling\ttarget\twhy')
    for n, title, k in rows:
        kind, target, why = RULINGS[k]
        if kind == 'answered':
            check_answer(decs, target, why, f'block at line {n}')
            why = 'its text holds: ' + why
        elif kind not in ('open', 'later', 'todo', 'reverse', 'none'):
            die(f'block at line {n}: unknown kind {kind}')
        print(f'{n}\t{title}\t{kind}\t{target}\t{why}')

    print(f'\nS419\'s rulings judged otherwise here:\n')
    print('key\truling\ttarget\twhy')
    for k, (kind, target, why) in RERULED.items():
        if kind not in ('open', 'later', 'todo'):
            die(f're-ruling "{k[:50]}": unknown kind {kind}')
        print(f'{k}\t{kind}\t{target}\t{why}')

    print(f'\nLater items whose source is a step file, at {commit[:8]}:\n')
    tree = git('ls-tree', '-r', '--name-only', commit, 'adocs/').stdout.decode().split('\n')
    for i, (step, phrase) in STEP_SOURCES.items():
        files = [f for f in tree if re.match(r'adocs/plan_(todo|current|done)/' + step + r'_', f)]
        if len(files) != 1:
            die(f'{i}: {step} is {len(files)} step files at the commit, not 1')
        if norm(phrase) not in norm(show(commit, files[0])):
            die(f'{i}: {files[0]} does not hold the phrase "{phrase}"')
        print(f'{i}\t{files[0]}\tholds: {phrase}')

    print(f'\nS419\'s residue (section 6), re-read at {commit[:8]}:\n')
    print('item\truling\ttarget\twhy')
    for item, kind, target, phrase, why in SECTION6:
        if kind == 'answered':
            check_answer(decs, target, phrase, f'section 6 item {item}')
        elif kind not in ('open', 'later', 'todo'):
            die(f'section 6 item {item}: unknown kind {kind}')
        print(f'{item}\t{kind}\t{target}\t{why}')

    print(f'\nDecisions from DEC-406 on, as the new tree holds them:\n')
    have = sorted(d for d in decs if d >= 406)
    for d in have:
        if d not in DECISIONS:
            die(f'DEC-{d:03d} has no row in DECISIONS')
    for d in DECISIONS:
        if d not in decs:
            die(f'DECISIONS names DEC-{d:03d}, which the commit does not hold')
    print('decision\trole')
    for d in have:
        print(f'DEC-{d:03d}\t{DECISIONS[d]}')

    new = show(new_rev, STATUS)
    print(f'\nThe list in the new file ({"the index" if new_rev == ":" else new_rev[:8]}):\n')
    def section(head):
        sect = new.split(head, 1)
        if len(sect) != 2:
            die(f'the new file has no section "{head}"')
        return sect[1].split('\n## ', 1)[0].split('\n### ', 1)[0]

    todo_body = section("### For you to do, no answer needed")
    reverse_body = norm(section("### The coordinator's decisions, yours to reverse"))
    print('id\tkind\twhat')
    for i, (kind, what) in LIST.items():
        if kind in ('open', 'later', 'todo'):
            pat = re.compile(r'^(?:- )?\*\*' + re.escape(i) + r'[.,]', re.M)
            c = len(pat.findall(new))
            if c != 1:
                die(f'{i} opens {c} lines of the new file, not 1')
            if kind == 'todo' and len(pat.findall(todo_body)) != 1:
                die(f'{i} is not in the new file\'s section "For you to do"')
        elif kind == 'reverse':
            for d in re.findall(r'DEC-\d{3}', what):
                if d not in reverse_body:
                    die(f'{d} is not named in the new file\'s section on the coordinator\'s decisions')
        else:
            die(f'{i}: unknown kind {kind}')
        print(f'{i}\t{kind}\t{what}')
    targets = ([(v[0], v[1]) for v in RULINGS.values()] + [(r[1], r[2]) for r in SECTION6]
               + [(v[0], v[1]) for v in RERULED.values()] + [('later', i) for i in STEP_SOURCES])
    sources = set()
    for kind, target in targets:
        if kind in ('open', 'later'):
            if LIST.get(target, ('',))[0] != kind:
                die(f'a ruling points at {target} as {kind}, which LIST does not hold so')
            sources.add(target)
        elif kind == 'todo':
            for t in target.split(', '):
                if LIST.get(t, ('',))[0] != 'todo':
                    die(f'a todo ruling points at {t}, which LIST does not hold as a to-do')
                sources.add(t)
        elif kind == 'reverse':
            if norm(target) not in reverse_body:
                die(f'a reverse ruling names "{target}", which the new file\'s section on the coordinator\'s '
                    f'decisions does not hold')
    for i, (kind, _) in LIST.items():
        if kind in ('open', 'later', 'todo') and i not in sources:
            die(f'{i} is in LIST and no ruling of a block, of section 6 or of a step file is its source')
    coord = {f'DEC-{d:03d}' for d, role in DECISIONS.items() if role.startswith("coordinator's")}
    if coord != set(re.findall(r'DEC-\d{3}', LIST['R'][1])):
        die("the reversible line does not name exactly the coordinator's decisions from DEC-406 on")
    return new


ID_ELSEWHERE = re.compile(r'(?<![A-Za-z0-9-])(?:S\d{3}|DEC-\d{3})(?!\d)')
HEX7 = re.compile(r'(?<![0-9a-f])[0-9a-f]{7}')
NAME = re.compile(r'[A-Za-z0-9_.+-]+')


def elsewhere(commit, needles):
    """The needles some tracked text file at the commit names, the old status.md excluded. One pass over the
    blobs through `git cat-file --batch`; a file with a NUL byte in its first 8000 is binary and skipped, as
    `git grep -I` skips it. A step or decision id counts where no letter, digit or `-` stands before it and no
    digit after; a sha by its first seven digits where no hex digit stands before them; a data file by its
    name as a whole token of letters, digits and `_.+-`, a trailing period dropped."""
    ls = git('ls-tree', '-r', commit).stdout.decode('utf-8', 'replace').split('\n')
    blobs = [l.split('\t', 1) for l in ls if l]
    shas = [meta.split()[2] for meta, path in blobs if meta.split()[1] == 'blob' and path != STATUS]
    want = set(needles)
    hex_want = {n for n in want if re.fullmatch(r'[0-9a-f]{7}', n)}
    hits = set()
    proc = subprocess.Popen(('git', 'cat-file', '--batch'), stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    feed = threading.Thread(target=lambda: (proc.stdin.write(('\n'.join(shas) + '\n').encode()),
                                            proc.stdin.close()))
    feed.start()
    out = proc.stdout
    for _ in shas:
        head = out.readline().split()
        if len(head) != 3:
            die('git cat-file --batch read a header it does not recognise')
        data = out.read(int(head[2]))
        out.read(1)
        if b'\0' in data[:8000]:
            continue
        text = data.decode('utf-8', 'replace')
        hits |= want & set(ID_ELSEWHERE.findall(text))
        if hex_want:
            hits |= hex_want & set(HEX7.findall(text))
        hits |= want & {t.rstrip('.') for t in NAME.findall(text)}
    feed.join()
    if proc.wait() != 0:
        die('git cat-file --batch failed')
    return hits


def tokens(text, data_names):
    out = {}
    for m in DATA_PATH.finditer(text):
        p = m.group(1)
        if p in data_names:
            out[('data', p)] = 1
    for m in BARE.finditer(text):
        if m.group(1) in data_names:
            out[('data', m.group(1))] = 1
    for m in STEP.finditer(text):
        out[('step', m.group(0))] = 1
    for m in DEC.finditer(text):
        out[('decision', 'DEC-' + m.group(1))] = 1
    for m in HEX.finditer(text):
        h = m.group(1)
        if re.search(r'[a-f]', h) and re.search(r'\d', h):
            out[('hex', h)] = 1
    return out


def commits_of(hexes):
    if not hexes:
        return {}
    r = subprocess.run(('git', 'cat-file', '--batch-check'), input='\n'.join(hexes).encode() + b'\n',
                       capture_output=True)
    if r.returncode != 0:
        die('git cat-file --batch-check failed')
    out = {}
    for h, line in zip(hexes, r.stdout.decode().split('\n')):
        parts = line.split()
        out[h] = len(parts) == 3 and parts[1] == 'commit'
    return out


def part_dropped(commit, old, new):
    tree = git('ls-tree', '-r', '--name-only', commit, '--', 'adocs/data').stdout.decode().split('\n')
    data_names = {p[len('adocs/data/'):] for p in tree if p}
    data_names |= {p.rsplit('/', 1)[-1] for p in data_names}
    old_t, new_t = tokens(old, data_names), tokens(new, data_names)
    dropped = [t for t in old_t if t not in new_t]
    hexes = sorted(h for k, h in dropped if k == 'hex')
    is_commit = commits_of(hexes)
    dropped = [t for t in dropped if t[0] != 'hex' or is_commit[t[1]]]
    print(f'\n## 2. What the cut drops\n')
    kinds = ('data', 'step', 'decision', 'hex')
    for k in kinds:
        print(f'{k}: named by the old file {sum(1 for t in old_t if t[0] == k)}, '
              f'not by the new {sum(1 for t in dropped if t[0] == k)}')
    needles = {v.rsplit('/', 1)[-1] if k == 'data' else v[:7] if k == 'hex' else v for k, v in dropped}
    hit = elsewhere(commit, needles)
    alone = [(k, v) for k, v in sorted(dropped)
             if (v.rsplit('/', 1)[-1] if k == 'data' else v[:7] if k == 'hex' else v) not in hit]
    print(f'\nnamed by no other tracked file at {commit[:8]}: {len(alone)}\n')
    print('kind\tname\tclass')
    for k, v in alone:
        if k == 'hex':
            date = git('log', '-1', '--format=%ad', '--date=short', v).stdout.decode().strip()
            cls = f'commit of {date}: git log holds it'
            k = 'commit'
        elif k == 'step':
            have = git('ls-tree', '--name-only', commit, '--', 'adocs/plan_done/', 'adocs/plan_current/',
                       'adocs/plan_todo/').stdout.decode()
            cls = 'step file at the commit' if re.search(r'/' + v + r'_', have) else 'no step file at the commit'
        elif k == 'decision':
            cls = 'unallocated' if not re.search(r'^## ' + v + r'\s', show(commit, DECISIONS_MD), re.M) \
                else 'decision entry'
        else:
            cls = 'tracked under adocs/data/'
        print(f'{k}\t{v}\t{cls}')
    return alone


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--commit', required=True)
    ap.add_argument('--new', default=':')
    a = ap.parse_args(argv)
    commit = git('rev-parse', '--verify', a.commit + '^{commit}').stdout.decode().strip()
    new_rev = a.new
    if new_rev != ':':
        new_rev = git('rev-parse', '--verify', new_rev + '^{commit}').stdout.decode().strip()
    print(f'commit {commit}\nS419 read {S419_READ}\nnew {new_rev if new_rev != ":" else "the index"}\n')
    old = show(commit, STATUS)
    decs = decision_texts(show(new_rev, DECISIONS_MD))
    new = part_questions(commit, new_rev, old, decs)
    part_dropped(commit, old, new)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
