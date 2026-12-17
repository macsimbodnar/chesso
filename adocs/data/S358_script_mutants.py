#!/usr/bin/env python3
"""S358: single-site cuts of adocs/data/S358_archive_table.py, each run against
its `--self-test`, and the run that writes their kill table.

    python3 -I adocs/data/S358_script_mutants.py [--jobs N] > adocs/data/S358_script_mutants.txt

It reads the script beside it, from any directory. Each cut replaces one
anchor that must occur exactly once, so a cut whose anchor has moved is a hard
error (exit 2) rather than a silently skipped mutant; the result goes to a
temporary directory and its `--self-test` runs there; any exit but 0 is a
kill. That temporary directory is a decoy repository (a commit, a change
staged and a change not), and the cut's test runs with its working directory
and TMPDIR inside it, never the caller's, so a git call that acts where it
runs or searches upward for a repository lands in the decoy and shows. The test
runs with the caller's environment and, in the decoy, a home of its own
(HOME), an inherited repository, index and work tree (GIT_DIR, GIT_INDEX_FILE,
GIT_WORK_TREE: the trap), and a `git` first on PATH that counts the git
processes the test starts. The uncut test runs first, the same way, and must
pass, move nothing and start git through that counter, or the run stops with
exit 2: a cut's "git 0" then means no git ran, and the self-test refuses a PATH
other than its caller's, so no cut finds git past the counter. The table prints,
per cut, those git processes, `HOME MOVED`, `TRAP MOVED` or `DECOY MOVED` when
one changed (the decoy by its HEAD, its index's bytes, its status and every
name under its .git, read without writing), and the first failing check, or
the guard's words or the exception's type when the test dies; then
`S358-MUTANTS <killed>/<cuts> killed`, and the run exits 0 only when every cut
is killed and no home, trap or decoy moved.

The sets:
  M01 to M34: S358's round one, anchors carried to where the code moved.
  R01 to R25: the first fast check's, R22 and R23 being M11 and M23.
  N01 to N39: round two's new code.
  F09, F11, F15: the second fast check's three survivors, under its ids.
    F11 was an equivalent mutant on round two's code, which checked
    CONTENT_MIN a second time where `--verify` looks a file up; round three
    keeps the one check where the index is built, and its new case kills F11.
  T01 to T21: round three's new code: the fixed-list join (T01 to T08 and
    T11 to T13), a test's literals (T09, T10), the restore (T14 to T17), a
    unit's spelling (T18, T19), the self-test's git environment (T20, T21;
    T21 re-anchored in round five, where the environment is built from
    nothing: the cut keeps the caller's).
  C01 to C08: the third fast check's cuts, under its ids: the fixed-list join
    (C01 to C04), the restore (C05, C06), the git configuration (C07), a unit's
    spelling (C08). C01 and C04 read more than the rule, the safe direction;
    each is killed all the same by a case written for it.
  U01 to U11: round four's code: the planted environment's HOME,
    XDG_CONFIG_HOME, system and attribute switches (U01 to U05), each held by
    the git guard, which stops the test before git runs outside them; the
    write guard (U06, U07); a unit's real path (U08, U09); the refusal before
    any archive is read (U10); the candidates' last line (U11).
  K07, V01, V02, V04: the fourth fast check's, under its ids, re-anchored to
    round five's code: the environment built keeping the caller's variables
    but GIT_CONFIG* (K07; with T21, each dies on the guard with no git process
    started and the trap unchanged); a link to TUNING or one inside it taken
    (V01); TUNING's own path unresolved (V02); every restore by the first
    archive's roots (V04).
  W01 to W05: round five's code: round four's unit rule, which took a link
    that stays in TUNING (W01); the git guard's check of the variables
    planted (W02) and its call in the test's own git (W03, re-anchored in
    round six); a hard link's source (W04); the plan's shared views read as
    records (W05).
  D1 to D3, F2, F3: the fifth fast check's, under its ids: a test git call
    that loses its `-C` (D1 the first add, D2 the first commit) or its
    repository (D3 the first init dropped), which on round five's code acted
    on whatever repository held the working directory or TMPDIR, the decoy
    here; the views' exclusion unanchored at its end (F2); the caller's PATH
    not passed (F3), which blinded round five's counter and dies on the guard
    now.
  X01 to X13: round six's code: the test's git run in the process's working
    directory (X01); its refusal of a path outside the temporary directory,
    whole (X02) and by form, absolute, after `--option=`, climbing, an
    existing name (X03 to X06); the ceiling not planted (X07); the guard's
    checks of the ceiling and of PATH (X08, X09); the test's working
    directory left the caller's (X10); each of the script's own git calls
    without its `-C` (X11 to X13), which the working directory and the
    ceiling stop.
  Y01 to Y05: S406's rule, its step file read as no record: the exclusion
    dropped (Y01), widened to its data files (Y02), unanchored at its start
    (Y03), without the underscore that ends the step's id (Y04), and widened
    to its sibling steps' files (Y05).
  Z01 to Z03: S438's rule, its register read as no record: the exclusion
    dropped (Z01), unanchored at its start (Z02) or at its end (Z03).
  L01 to L21: S424's rulings (DEC-414): a ruling for a script that does not
    read the unit (L01), a unit with a second holder, a reader no ruling
    names (L02) or a hold-list line (L06), and a kept ruling, ignored (L03) or read as final
    (L04), each releasing; a ruling matched by a unit's prefix (L05); the
    holder of a read through a tied file (L07) or of links (L08) not
    recognised; the release not applied (L09); a line that is not one ruling
    taken (L10 to L13, L20, L21); the released lines and the header dropped
    (L14 to L18); main not passing the rulings (L19).

Not cut, and why:
  - the git guard's call where the planted environment is set up, and its
    checks of the home's and the switches' values: they act only when the
    planted environment is broken, so a cut of one alone runs exactly as the
    uncut test. T21, K07, U01 to U05, F3 and X07 break the environment and die
    on the guard; the guard's variable check is cut by W02, its ceiling and
    PATH checks by X08 and X09, each seen to act by the test's own case.
  - the planted `.gitconfig`'s path, the trap's planted variables and the
    test's other fixtures: a cut there weakens a case, it changes no rule.
  - `while` popping the candidates' trailing blank lines as against `if`, the
    fourth fast check's V05: the writer leaves one blank line at most.
  - the branches for Python before 3.12, an f-string as one STRING token in
    `code_strings` and `list_joins`: 3.12 never takes them, and their helpers
    `fstring_parts` and `field_suffixes` are checked directly.
"""

import argparse
import concurrent.futures
import hashlib
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import time

MUTANTS = [
    ('M01 split threshold not strict',
     "if b > min_bytes:\n                    units.append((name + '/' + child, b))",
     "if b >= min_bytes - 1:\n                    units.append((name + '/' + child, b))"),
    ('M02 top-level threshold not strict',
     '        if b > min_bytes:\n            units.append((name, b))',
     '        if b >= min_bytes - 4096:\n            units.append((name, b))'),
    ('M03 no split',
     'if name in split and os.path.isdir(full)',
     'if False and os.path.isdir(full)'),
    ('M04 .tuning/ prefix kept',
     "    if p.startswith('.tuning/'):\n        p = p[len('.tuning/'):]",
     '    pass'),
    ('M05 content match for short files',
     '            sizes.add(size)\n            if size >= CONTENT_MIN:\n',
     '            sizes.add(size)\n            if True:\n'),
    ('M06 no content match',
     'or by_content.get((size, digest))',
     ''),
    ('M07 size only, no digest',
     'where = by_path.get((path, size, digest)) or by_content.get((size, digest))',
     "where = by_content.get((size, digest)) or {a['name'] for a in archives for m in a['members'] if m[1] == size}"),
    ('M08 sidecar name unchecked',
     "    if m.group(2) != name:\n        return 'sidecar names %s' % m.group(2)\n",
     ''),
    ('M09 sidecar digest unchecked',
     "    if m.group(1) != digest:\n        return 'digest mismatch'\n",
     ''),
    ('M10 missing sidecar passes',
     "        return 'no sidecar'\n    with open(side",
     "        return 'ok'\n    with open(side"),
    ('M11/R22 bare right edge allows .ext',
     '            if j + 1 < len(parts) and parts[j + 1][:1].isalnum():\n                continue\n',
     ''),
    ('M12 bare left edge dropped',
     '                for c in bare_candidates(t):',
     '                for c in bare_candidates(t) + [t[k:] for k in range(len(t))]:'),
    ('M13 path ancestors without slash',
     '        p = posixpath.dirname(p)\n',
     '        p = p[:-1]\n'),
    ('M14 trailing period kept',
     "        p = p.rstrip('.')\n",
     ''),
    ('M15 bare glob names all',
     "(not p.endswith('/') and p and path.startswith(p))",
     'path.startswith(p)'),
    ('M16 no alias',
     '                out.append((alias, u))\n',
     '                pass\n'),
    ('M17 alias over a real folder',
     'if not os.path.lexists(os.path.join(tuning, alias)):',
     'if True:'),
    ('M18 own output counted',
     '        if excluded(path):\n            continue\n',
     ''),
    ('M19 commits not read',
     "            rec[u].add('commit ' + sha.strip())",
     '            pass'),
    ('M20 hold sibling prefix',
     "        if unit == p or unit.startswith(p + '/'):",
     '        if unit.startswith(p):'),
    ('M21 hold within ignored',
     "        if p.startswith(unit + '/'):\n            return 'holds %s: %s' % (p, reason)\n",
     ''),
    ('M22 hold not first',
     "    if row['hold']:\n        return 'hold'\n",
     ''),
    ('M23/R23 open plan_todo ignored',
     '(plan_current|plan_todo)',
     '(plan_current)'),
    ('M24 marker ignored',
     "    if row['marker']:\n        return 'marker'\n",
     ''),
    ('M25 sidecar status ignored',
     "    if any(row['sidecars'][a] != 'ok' for a in row['archives']):\n        return 'sidecar fails'\n",
     ''),
    ('M26 step state todo as done',
     "        if step and state in ('current', 'todo'):",
     "        if step and state in ('current',):"),
    ('M27 tree by CMakeLists alone',
     "('CMakeLists.txt' in names and 'src' in names)",
     "('CMakeLists.txt' in names)"),
    ('M28 no .git tree',
     "return '.git' in names or ",
     'return '),
    ('M29 binary magic ar dropped',
     ", b'!<arch>\\n')",
     ')'),
    ('M30 manifest takes held',
     '    held, unheld, _ = holdings(tuning, unit, archives)\n    base = os.path.join(tuning, unit)\n    left',
     '    held, unheld, _ = holdings(tuning, unit, archives)\n    unheld = unheld + held\n    base = os.path.join('
     'tuning, unit)\n    left'),
    ('M31 manifest hold ignored',
     "        if any(path == h or path.startswith(h + '/') for h, _ in hold):",
     '        if False:'),
    ('M32 step regex any digits',
     "STEP_IN_NAME = re.compile(r'(?:^|[^A-Za-z0-9])[sS](\\d{3,4})(?!\\d)')",
     "STEP_IN_NAME = re.compile(r'[sS](\\d{3,4})')"),
    ('M33 disk usage counts hard links twice',
     '    if key not in seen:\n        seen.add(key)\n        total += st.st_blocks * 512',
     '    total += st.st_blocks * 512'),
    ('M34 normalise not normpath',
     '    p = posixpath.normpath(name)\n',
     '    p = name\n'),
    ('R01 top-level threshold on apparent size',
     '        b = disk_usage(full, set())\n        if b > min_bytes:',
     '        b = sum(s for _, s in regular_files(full))\n        if b > min_bytes:'),
    ('R02 split children share no inode set',
     '                b = disk_usage(os.path.join(full, child), seen)',
     '                b = disk_usage(os.path.join(full, child), set())'),
    ("R03 split remainder drops the directory's own blocks",
     '            rest = disk_usage_self(full, seen)',
     '            rest = 0; disk_usage_self(full, seen)'),
    ('R04 split follows a symlinked directory',
     'if name in split and os.path.isdir(full) and not os.path.islink(full):',
     'if name in split and os.path.isdir(full):'),
    ('R05 same path and size, digest ignored',
     '            where = by_path.get((path, size, digest)) or by_content.get((size, digest))',
     '            where = {n for (p_, s_, d_), ns in by_path.items() if p_ == path and s_ == size for n in ns} or '
     'by_content.get((size, digest))'),
    ('R06 an empty file is never held',
     '        if size in sizes:',
     '        if size in sizes and size > 0:'),
    ('R07 content floor 1024 not inclusive',
     '            sizes.add(size)\n            if size >= CONTENT_MIN:\n',
     '            sizes.add(size)\n            if size > CONTENT_MIN:\n'),
    ('R08 loose file looked up as unit/',
     "            path = posixpath.join(unit, rel.replace(os.sep, '/')) if rel else unit\n            where",
     "            path = posixpath.join(unit, rel.replace(os.sep, '/'))\n            where"),
    ('R09 symlinked file read as a regular file',
     '            fst = os.lstat(full)\n            if stat.S_ISREG(fst.st_mode):',
     '            fst = os.stat(full)\n            if stat.S_ISREG(fst.st_mode):'),
    ('R10 sidecar of several lines judged by its first',
     '    if len(lines) != 1:',
     '    if len(lines) < 1:'),
    ('R11 sidecar digest compared on 16 hex',
     '    if m.group(1) != digest:',
     '    if m.group(1)[:16] != digest[:16]:'),
    ('R12 one failing archive among several passes',
     "    if any(row['sidecars'][a] != 'ok' for a in row['archives']):",
     "    if all(row['sidecars'][a] != 'ok' for a in row['archives']):"),
    ('R13 hold only when nothing is archived',
     "    if row['hold']:\n        return 'hold'",
     "    if row['hold'] and row['held_bytes'] == 0:\n        return 'hold'"),
    ('R14 open only when nothing is archived',
     "    if row['open']:\n        return 'open'",
     "    if row['open'] and row['held_bytes'] == 0:\n        return 'open'"),
    ('R15 marker only when nothing is archived',
     "    if row['marker']:\n        return 'marker'",
     "    if row['marker'] and row['held_bytes'] == 0:\n        return 'marker'"),
    ('R16 hold that contains: prefix without slash',
     "        if p.startswith(unit + '/'):",
     '        if p.startswith(unit):'),
    ('R17 not archived needs a file',
     "    if row['held_files'] == 0:\n        return 'not archived'",
     "    if row['held_files'] == 0 and row['files']:\n        return 'not archived'"),
    ('R18 bare names from four characters',
     'BARE_MIN = 10',
     'BARE_MIN = 4'),
    ('R19 bare names from eleven characters',
     'BARE_MIN = 10',
     'BARE_MIN = 11'),
    ('R20 S358 step file counted as a record',
     "EXCLUDE = (re.compile(r'^adocs/data/S358_'), re.compile(r'^adocs/plan_[a-z]+/S358_'),\n",
     "EXCLUDE = (re.compile(r'^adocs/data/S358_'),\n"),
    ('R21 a path without its dot',
     "TUNING_PATH = re.compile(r'\\.tuning/([A-Za-z0-9_.+\\-/]*)([*{]?)')",
     "TUNING_PATH = re.compile(r'\\.tuning/([A-Za-z0-9_+\\-/]*)([*{]?)')"),
    ('R24 table prints unit MB as held MB',
     "            len(r['records']), len(r['readers']), mb(r['held_bytes']), ', '.join(r['archives']) or '-', "
     "r['status']))",
     "            len(r['records']), len(r['readers']), mb(r['bytes']), ', '.join(r['archives']) or '-', "
     "r['status']))"),
    ('R25 --manifest ignores the hold list',
     '            taken, left, roots = manifest(args.tuning, unit, archives, hold)',
     '            taken, left, roots = manifest(args.tuning, unit, archives)'),
    ('N01 shell comment lines read as code',
     "    return [ln for ln in text.splitlines() if not ln.lstrip().startswith('#')]",
     '    return text.splitlines()'),
    ('N02 docstrings read as code',
     '                    if line and not only_strings:',
     '                    if line:'),
    ('N03 literals of a line not joined',
     "                        out.append('/'.join(line))\n",
     ''),
    ('N04 no read through an output',
     '    for ext in OUTPUT_SUFFIXES:\n        if stem + ext in tracked',
     '    for ext in ():\n        if stem + ext in tracked'),
    ('N05 relative paths in an output ignored',
     '            for u in names_in(t, index) | rel_paths_in(t, index):',
     '            for u in names_in(t, index):'),
    ('N06 a script in any directory',
     "    return path.endswith(SCRIPT_SUFFIXES) and ('/' not in path or path.startswith(SCRIPT_DIRS))",
     '    return path.endswith(SCRIPT_SUFFIXES)'),
    ('N07 no top-level script',
     "    return path.endswith(SCRIPT_SUFFIXES) and ('/' not in path or path.startswith(SCRIPT_DIRS))",
     '    return path.endswith(SCRIPT_SUFFIXES) and path.startswith(SCRIPT_DIRS)'),
    ('N08 a read holds nothing',
     "            reasons += ['read by ' + r for r in readers.get(u, [])]\n",
     ''),
    ('N09 a link holds nothing',
     "            reasons += ['linked into from %s (%d links)' % (s, n) for s, n in sorted(linked.get(u, {}).items("
     "))]\n",
     ''),
    ('N10 a relative link read from TUNING',
     '            absolute = os.path.normpath(target if os.path.isabs(target) else os.path.join(root, target))',
     '            absolute = os.path.normpath(target if os.path.isabs(target) else os.path.join(tuning, target))'),
    ('N11 a link inside its own entry holds it',
     '            if dst and dst != src:',
     '            if dst:'),
    ('N12 verify refuses a renamed copy',
     '        elif (size, digest) in by_content:',
     '        elif False:'),
    ('N13 verify: changed and differing swapped',
     "            newer = os.lstat(full).st_mtime > max(a['mtime'] for _, _, a in same)",
     "            newer = os.lstat(full).st_mtime < max(a['mtime'] for _, _, a in same)"),
    ('N14 verify ignores --allow-binaries',
     "    ok = not lost and (allow_binaries or not rep['binary'])",
     "    ok = not lost and not rep['binary']"),
    ('N15 verify passes a symlink',
     "    lost = rep['differing'] or rep['changed'] or rep['missing'] or rep['odd']",
     "    lost = rep['differing'] or rep['changed'] or rep['missing']"),
    ('N16 verify trusts a failing sidecar',
     "    good = [a for a in archives if a['sidecar'] == 'ok']",
     '    good = list(archives)'),
    ('N17 verify always exits 0',
     '        return 1 if failed else 0',
     '        return 0'),
    ('N18 a symlink does not make a unit partial',
     "    if row['unheld_other'] or row['odd']:",
     "    if row['unheld_other']:"),
    ('N19 binaries make a unit partial',
     '            other = [x for x in unheld if x not in binaries]',
     '            other = list(unheld)'),
    ('N20 any console is a run',
     '        return FASTCHESS_MARK.search(f.read(65536)) is not None',
     '        return True'),
    ('N21 a console read whole',
     '        return FASTCHESS_MARK.search(f.read(65536)) is not None',
     '        return FASTCHESS_MARK.search(f.read()) is not None'),
    ('N22 no `not a run`',
     "    if row['run'] is False:\n        return 'not a run'\n",
     ''),
    ('N23 candidates: A1 takes the binaries',
     "    a1 = [r for r in cands if not r['binaries']]",
     '    a1 = cands'),
    ('N24 split entries under the threshold dropped',
     "                    smalls.append((name + '/' + child, b))\n",
     '                    pass\n'),
    ('N25 top-level entries under the threshold dropped',
     '        else:\n            smalls.append((name, b))\n',
     '        else:\n            pass\n'),
    ('N26 empty directories not reported',
     '        if not dirs and not files:\n            empty.append(os.path.relpath(root, path))\n',
     ''),
    ('N27 a loose symlink entry is no odd entry',
     "        return [''], []",
     '        return [], []'),
    ('N28 the A2 check without --allow-binaries',
     "TUNING ARCHIVE --allow-binaries --verify '",
     "TUNING ARCHIVE --verify '"),
    ("N29 S358's own scripts read",
     '        if not is_script(path) or excluded(path):',
     '        if not is_script(path):'),
    ('N30 verify: a binary counted as missing',
     "        elif is_binary(full):\n            rep['binary'].append(path)\n",
     ''),
    ('N31 consoles beside a script read',
     "OUTPUT_SUFFIXES = ('.txt', '.tsv', '.md', '.csv', '.json')",
     "OUTPUT_SUFFIXES = ('.txt', '.tsv', '.md', '.csv', '.json', '.log', '.out')"),
    ('N32 a PGN symlink is a run',
     '        return not os.path.islink(path)',
     '        return True'),
    ('N33 verify: empty directories fail',
     "    ok = not lost and (allow_binaries or not rep['binary'])",
     "    ok = not lost and not rep['empty'] and (allow_binaries or not rep['binary'])"),
    ('N34 candidates take an in-part unit',
     "    cands = [r for r in rows if r['kind'] == 'unit' and r['status'] == 'archived whole']",
     "    cands = [r for r in rows if r['kind'] == 'unit' and r['status'].startswith('archived')]"),
    ('N35 an entry under the threshold can be a candidate',
     "    cands = [r for r in rows if r['kind'] == 'unit' and r['status'] == 'archived whole']",
     "    cands = [r for r in rows if r['status'] == 'archived whole']"),
    ('N36 the gate prefix ignored',
     '    if not under_split and os.path.basename(entry).startswith(GATE_PREFIXES):',
     '    if False:'),
    ('N37 top level: matches only',
     '    test = is_match_file if under_split else is_run_file',
     '    test = is_match_file'),
    ('N38 coord: any log a run',
     '    test = is_match_file if under_split else is_run_file',
     '    test = is_run_file'),
    ('N39 a symlinked log at the top level is a run',
     '    if os.path.islink(path) or not os.path.isfile(path):\n        return False\n    return path.endswith',
     '    if not os.path.isfile(path):\n        return False\n    return path.endswith'),
    ('F09 verify: a changed file is no loss',
     "    lost = rep['differing'] or rep['changed'] or rep['missing'] or rep['odd']",
     "    lost = rep['differing'] or rep['missing'] or rep['odd']"),
    ('F11 verify: short files matched by content',
     '            by_path.setdefault(p, []).append((size, digest, a))\n            if size >= CONTENT_MIN:',
     '            by_path.setdefault(p, []).append((size, digest, a))\n            if size >= 0:'),
    ('F15 f-string text not read',
     '                elif tok.type == FSTRING_MIDDLE:\n                    line.append(tok.string)',
     '                elif tok.type == FSTRING_MIDDLE:\n                    pass'),
    ('T01 list join: f-string text after a field not a suffix',
     "        elif tok.type == FSTRING_MIDDLE and prev is not None and prev.type == tokenize.OP and prev.string == "
     "'}':\n            suffixes.add(tok.string)",
     "        elif tok.type == FSTRING_MIDDLE and prev is not None and prev.type == tokenize.OP and prev.string == "
     "'}':\n            pass"),
    ('T02 list join: a literal after + not a suffix',
     "            if prev is not None and prev.type == tokenize.OP and prev.string == '+':\n                "
     "suffixes.add(v)",
     "            if prev is not None and prev.type == tokenize.OP and prev.string == '+':\n                pass"),
    ('T03 list join: a %s template not a suffix',
     "            if v.startswith(('%s', '{}')):\n                suffixes.add(v[2:])",
     "            if v.startswith(('%s', '{}')):\n                pass"),
    ('T04 list join: a list holding a name is fixed',
     "            if g['strings'] and g['comma'] and not g['other']:",
     "            if g['strings'] and g['comma']:"),
    ('T05 list join: any literal an element',
     '        elif tok.type == tokenize.STRING:\n            v = literal_text(tok.string)\n',
     '        elif tok.type == tokenize.STRING:\n            v = literal_text(tok.string)\n            elements.add('
     'v)\n'),
    ('T06 list join: any literal a suffix',
     '        elif tok.type == tokenize.STRING:\n            v = literal_text(tok.string)\n',
     '        elif tok.type == tokenize.STRING:\n            v = literal_text(tok.string)\n            suffixes.add('
     'v)\n'),
    ('T07 a made name tied in any directory',
     "if q != path and posixpath.dirname(q) in (here, 'adocs/data'))",
     'if q != path)'),
    ('T08 a whole literal ties its file',
     '    for name in list_joins(path, text):',
     '    for name in list_joins(path, text) | {posixpath.basename(x) for x in code_strings(path, text, '
     'joined=False)}:'),
    ("T09 a test's literals joined",
     '        for s in code_strings(path, text, joined=not is_test(path)):',
     '        for s in code_strings(path, text, joined=True):'),
    ('T10 a test reads nothing',
     '        for s in code_strings(path, text, joined=not is_test(path)):',
     '        for s in ([] if is_test(path) else code_strings(path, text)):'),
    ('T11 list join: adjacent literals not one element',
     "                if g['last_string']:\n                    g['strings'][-1] += literal_text(tok.string)",
     "                if False:\n                    g['strings'][-1] += literal_text(tok.string)"),
    ('T12 list join: a bracketed literal without a comma is a list',
     "            if g['strings'] and g['comma'] and not g['other']:",
     "            if g['strings'] and not g['other']:"),
    ('T13 f-string text before the first field a suffix',
     "re.split(r'\\{[^{}]*\\}', body)[1:] if x]",
     "re.split(r'\\{[^{}]*\\}', body) if x]"),
    ('T14 restore: a .tuning/ root restored under -C .tuning',
     "    if '.tuning/' in root:",
     '    if False:'),
    ('T15 restore: several roots, the first taken',
     "    if len(archive['roots']) != 1 or archive['roots'][0] == '?':",
     "    if archive['roots'][0] == '?':"),
    ('T16 archive roots not taken from the names',
     "            roots.add(m.name[:len(m.name) - len(n)] if m.name.endswith(n) else '?')",
     "            roots.add('')"),
    ('T17 candidates: no restore line',
     "        for a in r['archives']:\n            cmd = restore_command(",
     '        for a in []:\n            cmd = restore_command('),
    ('T18 a unit kept as spelled',
     "    u = posixpath.normpath(arg.replace(os.sep, '/'))",
     '    u = arg'),
    ('T19 a path out of TUNING accepted',
     "    if u in ('.', '..') or u.startswith('../') or u.startswith('/'):",
     '    if False:'),
    ("T20 the self-test's git reads a global configuration",
     "XDG_CONFIG_HOME=os.path.join(home, '.config'), GIT_CONFIG_GLOBAL=os.devnull,",
     "XDG_CONFIG_HOME=os.path.join(home, '.config'),"),
    ("T21 the self-test's git environment keeps the caller's variables",
     '        os.environ.clear()\n        os.environ.update(PATH=',
     '        os.environ.update(PATH='),
    ('C01 list join: a nested display does not spoil its parent',
     "            if stack:\n                stack[-1]['other'] = True\n",
     "            if stack:\n                pass\n"),
    ("C02 a made name only in the script's own directory",
     "posixpath.dirname(q) in (here, 'adocs/data'))",
     "posixpath.dirname(q) in (here,))"),
    ('C03 list join: a {} literal not a suffix',
     "            if v.startswith(('%s', '{}')):",
     "            if v.startswith('%s'):"),
    ('C04 list join: f-string text anywhere a suffix',
     "        elif tok.type == FSTRING_MIDDLE and prev is not None and prev.type == tokenize.OP and prev.string == "
     "'}':",
     '        elif tok.type == FSTRING_MIDDLE:'),
    ('C05 restore: only a bare .tuning/ root names its members whole',
     "    if '.tuning/' in root:",
     "    if root == '.tuning/':"),
    ('C06 candidates: a restore for the first archive only',
     "        for a in r['archives']:\n            cmd = restore_command(",
     "        for a in r['archives'][:1]:\n            cmd = restore_command("),
    ("C07 the self-test's git reads the planted home's configuration",
     'GIT_CONFIG_GLOBAL=os.devnull,',
     "GIT_CONFIG_GLOBAL=os.path.join(home, '.gitconfig'),"),
    ('C08 a unit: a trailing .. not normalised',
     "    u = posixpath.normpath(arg.replace(os.sep, '/'))",
     "    u = posixpath.normpath(arg.replace(os.sep, '/')) if not arg.endswith('..') else arg"),
    ("U01 the self-test's HOME not planted",
     'PATH=caller_path[-1], HOME=home,',
     'PATH=caller_path[-1],'),
    ("U02 the self-test's XDG_CONFIG_HOME not planted",
     "XDG_CONFIG_HOME=os.path.join(home, '.config'), ",
     ''),
    ("U03 the self-test's GIT_CONFIG_SYSTEM not planted",
     'GIT_CONFIG_SYSTEM=os.devnull, ',
     ''),
    ("U04 the self-test's GIT_CONFIG_NOSYSTEM not planted",
     "GIT_CONFIG_NOSYSTEM='1', ",
     ''),
    ("U05 the self-test's GIT_ATTR_NOSYSTEM not planted",
     "GIT_ATTR_NOSYSTEM='1',",
     ''),
    ('U06 the write guard lets anything through',
     '            if os.path.commonpath([temp_roots[-1], q]) != temp_roots[-1]:',
     '            if False:'),
    ('U07 the write guard reads the path as written only',
     '        for q in (os.path.realpath(path),\n',
     '        for q in (path,\n'),
    ("U08 a unit's real path not checked",
     '    if real != os.path.join(top, u):',
     '    if False:'),
    ("U09 a unit's real path read without its links",
     '    real = os.path.realpath(os.path.join(tuning, u))',
     '    real = os.path.abspath(os.path.join(tuning, u))'),
    ('U10 the archives read before the units are refused',
     '        # Every unit is refused or found before an archive is read: reading them all takes minutes.\n',
     '        index_archive(args.archive, args.cache)\n'),
    ('U11 candidates end with a blank line',
     "    while out[-1] == '':\n        out.pop()",
     "    while False:\n        out.pop()"),
    ("K07 the self-test's git environment drops GIT_CONFIG* alone",
     '        os.environ.clear()\n        os.environ.update(PATH=',
     "        for k in [k for k in os.environ if k.startswith('GIT_CONFIG')]:\n"
     '            del os.environ[k]\n'
     '        os.environ.update(PATH='),
    ('V01 a unit: a link to TUNING, or one inside it, taken',
     '    if real != os.path.join(top, u):',
     '    if os.path.commonpath([top, real]) != top:'),
    ("V02 a unit: TUNING's own path not resolved",
     '    top = os.path.realpath(tuning)',
     '    top = os.path.abspath(tuning)'),
    ("V04 candidates: every restore by the first archive's roots",
     "            cmd = restore_command(r['unit'], args.archive_by_name[a])",
     "            cmd = restore_command(r['unit'], dict(args.archive_by_name[a],\n"
     "                                  roots=args.archive_by_name[r['archives'][0]]['roots']))"),
    ('W01 a unit: a link that stays in TUNING taken (round four\'s rule)',
     '    if real != os.path.join(top, u):',
     '    if real == top or os.path.commonpath([top, real]) != top:'),
    ('W02 the git guard lets a variable not planted through',
     '        if stray:\n',
     '        if False:\n'),
    ("W03 the test's own git calls unguarded",
     '        `-C` or its repository acts on the temporary directory and nothing else."""\n        git_guard()\n',
     '        `-C` or its repository acts on the temporary directory and nothing else."""\n'),
    ("W04 a hard link's source not checked",
     '        os.link(inside(source), inside(path))',
     '        os.link(source, inside(path))'),
    ("W05 the plan's shared views read as records",
     ",\n           re.compile(r'^adocs/(plan|status|decisions)\\.md$'))",
     ')'),
    ("D1 the test's first add loses its -C",
     "        git('-C', repo, 'add', '-A')\n        git('-C', repo, 'commit', '-q', '-m', 'one",
     "        git('add', '-A')\n        git('-C', repo, 'commit', '-q', '-m', 'one"),
    ("D2 the test's first commit loses its -C",
     "        git('-C', repo, 'commit', '-q', '-m', 'one",
     "        git('commit', '-q', '-m', 'one"),
    ("D3 the test's first git init dropped",
     "        git('init', '-q', inside(repo))\n",
     ''),
    ("F2 the views' exclusion unanchored at its end",
     "re.compile(r'^adocs/(plan|status|decisions)\\.md$'))",
     "re.compile(r'^adocs/(plan|status|decisions)\\.md'))"),
    ("F3 the self-test's PATH not the caller's",
     '        os.environ.update(PATH=caller_path[-1], HOME=home,',
     '        os.environ.update(PATH=os.defpath, HOME=home,'),
    ("X01 the test's git run in the process's working directory",
     'check=True, cwd=root, **kw)',
     'check=True, **kw)'),
    ("X02 the test's git: a path outside let through",
     '                if os.path.commonpath([root, os.path.realpath(os.path.join(root, p))]) != root:',
     '                if False:'),
    ("X03 the test's git: an absolute path not read",
     "            if p.startswith('/') or '..' in p.split('/') or",
     "            if '..' in p.split('/') or"),
    ("X04 the test's git: a path after --option= not read",
     "            p = a.split('=', 1)[1] if a.startswith('--') and '=' in a else a",
     '            p = a'),
    ("X05 the test's git: a climbing path not read",
     " or '..' in p.split('/') or",
     ' or'),
    ("X06 the test's git: an existing name not resolved",
     ' or os.path.lexists(os.path.join(root, p)):',
     ':'),
    ("X07 the self-test's ceiling not planted",
     '                          GIT_CEILING_DIRECTORIES=os.path.dirname(temp_roots[-1]),\n',
     ''),
    ("X08 the git guard's ceiling check dropped",
     "        if os.environ.get('GIT_CEILING_DIRECTORIES') != os.path.dirname(temp_roots[-1]):",
     '        if False:'),
    ("X09 the git guard's PATH check dropped",
     "        if not caller_path or os.environ.get('PATH') != caller_path[-1]:",
     '        if False:'),
    ("X10 the test's working directory left the caller's",
     '        os.chdir(temp_roots[-1])\n        try:\n',
     '        try:\n'),
    ("X11 the script's ls-files loses its -C",
     "    out = subprocess.run(['git', '-C', repo, 'ls-files', '-z']",
     "    out = subprocess.run(['git', 'ls-files', '-z']"),
    ("X12 the script's log loses its -C",
     "    log = subprocess.run(['git', '-C', repo, 'log', ",
     "    log = subprocess.run(['git', 'log', "),
    ("X13 the script's HEAD read loses its -C",
     "    head = subprocess.run(['git', '-C', args.repo, 'rev-parse'",
     "    head = subprocess.run(['git', 'rev-parse'"),
    ("Y01 S406's step file read as a record",
     "EXCLUDE += (re.compile(r'^adocs/plan_[a-z]+/S406_'),)",
     "EXCLUDE += ()"),
    ("Y02 S406's data files read as no record",
     "EXCLUDE += (re.compile(r'^adocs/plan_[a-z]+/S406_'),)",
     "EXCLUDE += (re.compile(r'^adocs/(plan_[a-z]+|data)/S406_'),)"),
    ("Y03 S406's exclusion unanchored at its start",
     "EXCLUDE += (re.compile(r'^adocs/plan_[a-z]+/S406_'),)",
     "EXCLUDE += (re.compile(r'adocs/plan_[a-z]+/S406_'),)"),
    ("Y04 S406's exclusion without its underscore",
     "EXCLUDE += (re.compile(r'^adocs/plan_[a-z]+/S406_'),)",
     "EXCLUDE += (re.compile(r'^adocs/plan_[a-z]+/S406'),)"),
    ("Y05 S406's exclusion widened to its sibling steps",
     "EXCLUDE += (re.compile(r'^adocs/plan_[a-z]+/S406_'),)",
     "EXCLUDE += (re.compile(r'^adocs/plan_[a-z]+/S40[0-9]_'),)"),
    ("Z01 S438's register read as a record",
     "EXCLUDE += (re.compile(r'^adocs/register\\.md$'),)",
     "EXCLUDE += ()"),
    ("Z02 the register's exclusion unanchored at its start",
     "EXCLUDE += (re.compile(r'^adocs/register\\.md$'),)",
     "EXCLUDE += (re.compile(r'adocs/register\\.md$'),)"),
    ("Z03 the register's exclusion unanchored at its end",
     "EXCLUDE += (re.compile(r'^adocs/register\\.md$'),)",
     "EXCLUDE += (re.compile(r'^adocs/register\\.md'),)"),
    ('L01 a ruling releases a read by another script',
     '        h = holder_of(r)\n',
     '        h = holder_of(r) and next(iter(final), None)\n'),
    ('L02 one reason ruled final releases the unit',
     "        if h not in final or h in kept:\n            return reasons, []\n"
     "        released.append('%s, ruled final by %s' % (r, ', '.join(sorted(final[h]))))\n    return [], released",
     "        if h in final and h not in kept:\n"
     "            released.append('%s, ruled final by %s' % (r, ', '.join(sorted(final[h]))))\n"
     "    return ([], released) if released else (reasons, [])"),
    ('L03 a kept ruling ignored',
     "            if ruling == 'kept':\n                kept.add(holder)",
     "            if ruling == 'kept':\n                pass"),
    ('L04 a kept ruling read as final',
     "            if ruling == 'kept':\n                kept.add(holder)",
     "            if False:\n                kept.add(holder)"),
    ("L05 a ruling matched by its unit's prefix",
     '        if u == unit:\n',
     "        if unit == u or unit.startswith(u + '/'):\n"),
    ('L06 a hold-list reason passed over when the unit has a ruling',
     '        if h not in final or h in kept:\n            return reasons, []',
     '        if h is None and final:\n            continue\n        if h not in final or h in kept:\n'
     '            return reasons, []'),
    ('L07 the holder of a read through a tied file not recognised',
     "        return reason[len('read by '):].split(' (through ', 1)[0]",
     "        return reason[len('read by '):]"),
    ('L08 the holder of links not recognised',
     "    return 'links from ' + m.group(1) if m else None",
     '    return None'),
    ('L09 the release not applied',
     '            reasons, released = release(u, reasons, rulings)\n',
     '            released = []\n'),
    ('L10 a ruling neither final nor kept taken',
     "            if ruling not in ('final', 'kept'):",
     '            if False:'),
    ('L11 a decision not DEC-<n> taken',
     "            if not re.fullmatch(r'DEC-\\d+', decision):",
     '            if False:'),
    ('L12 a holder neither a script nor links taken',
     "            if not (is_script(holder) or holder.startswith('links from ')):",
     '            if False:'),
    ('L13 a line of five fields taken',
     '            if len(fields) != 4:',
     '            if len(fields) < 4:'),
    ("L14 the candidates' released lines dropped",
     "or 'nothing'))\n        for x in r['released']:\n            w('- released: %s' % x)\n",
     "or 'nothing'))\n"),
    ("L15 the released note of a unit that is no candidate dropped",
     "(' (released: ' + '; '.join(r['released']) + ')') if r['released'] else ''",
     "''"),
    ("L16 the table's released lines dropped",
     "        for x in r['released']:\n            w('- released: %s' % x)\n        if r['open']:",
     "        if r['open']:"),
    ("L17 section 2's released entries dropped",
     "    released = [r for r in smalls if r['released']]",
     '    released = []'),
    ("L18 the header's rulings line dropped",
     "            'rulings %s' % (args.rulings or '(none)'),\n",
     ''),
    ('L19 main does not pass the rulings',
     'read_rulings(args.rulings))',
     '())'),
    ('L20 a comment or a blank line in the rulings read as a ruling',
     "            if not ln.strip() or ln.startswith('#'):\n                continue\n            fields",
     '            if False:\n                continue\n            fields'),
    ("L21 a unit's trailing slash kept",
     "out.append((holder, unit.rstrip('/'), ruling, decision))",
     'out.append((holder, unit, ruling, decision))'),
]


def tree_digest(top):
    """Every name under TOP with its type, size, mtime and bytes: one changed write shows."""
    h = hashlib.sha256()
    for root, dirs, files in os.walk(top):
        dirs.sort()
        for n in sorted(dirs + files):
            q = os.path.join(root, n)
            st = os.lstat(q)
            h.update(('%s %o %d %d\n' % (os.path.relpath(q, top), st.st_mode, st.st_size, st.st_mtime_ns)).encode())
            if stat.S_ISREG(st.st_mode):
                with open(q, 'rb') as f:
                    h.update(f.read())
    return h.hexdigest()


def decoy_state(d, env, real_git):
    """The decoy repository as git sees it, read without writing (no optional locks): HEAD, the index's
    bytes, the status of its tracked files, and every name under its .git."""
    def g(*a):
        return subprocess.run([real_git, '--no-optional-locks', '-C', d] + list(a), check=True,
                              capture_output=True, env=env).stdout
    with open(os.path.join(d, '.git', 'index'), 'rb') as f:
        index = hashlib.sha256(f.read()).hexdigest()
    return g('rev-parse', 'HEAD'), index, g('status', '--porcelain'), tree_digest(os.path.join(d, '.git'))


def run_one(src, old, new, real_git):
    """One cut, its --self-test run in a temporary directory of its own, which is a decoy repository: a
    commit, a change staged and a change not, its working directory and TMPDIR inside the decoy, so a git
    call that acts where it runs or searches upward lands in the decoy. It also holds a home of its own
    (HOME), an inherited repository, index and work tree (the trap: GIT_DIR, GIT_INDEX_FILE,
    GIT_WORK_TREE) and a `git` first on PATH that counts each git process the test starts and runs the
    real one. Returns killed, why, the git processes, and which of the home, the trap and the decoy
    moved."""
    with tempfile.TemporaryDirectory() as d:
        top = os.path.realpath(d)

        def mine(path):   # every write of the runner, checked to lie in its own temporary directory
            if os.path.commonpath([top, os.path.realpath(path)]) != top:
                raise SystemExit('refused to write %s, outside %s' % (path, d))
            return path

        def put(path, data, mode=0o644):
            os.makedirs(mine(os.path.dirname(path)), exist_ok=True)
            with open(mine(path), 'w') as f:
                f.write(data)
            os.chmod(path, mode)
        home, trap, calls, cwd, tmp = (os.path.join(top, n) for n in ('home', 'trap', 'git_calls', 'cwd', 'tmp'))
        # The decoy, made by the real git in an environment built from nothing.
        denv = dict(PATH=os.environ.get('PATH', os.defpath), HOME=home, GIT_CONFIG_GLOBAL=os.devnull,
                    GIT_CONFIG_NOSYSTEM='1', GIT_AUTHOR_NAME='decoy', GIT_AUTHOR_EMAIL='decoy@decoy',
                    GIT_COMMITTER_NAME='decoy', GIT_COMMITTER_EMAIL='decoy@decoy')
        subprocess.run([real_git, 'init', '-q', top], check=True, env=denv)
        put(os.path.join(top, '.gitignore'), '/home/\n/trap/\n/bin/\n/tmp/\n/git_calls\n/S358_archive_table.py\n')
        put(os.path.join(top, 'staged.txt'), 'base\n')
        put(os.path.join(top, 'unstaged.txt'), 'base\n')
        subprocess.run([real_git, '-C', top, 'add', '-A'], check=True, env=denv)
        subprocess.run([real_git, '-C', top, 'commit', '-q', '-m', 'decoy'], check=True, env=denv)
        put(os.path.join(top, 'staged.txt'), 'staged change\n')
        subprocess.run([real_git, '-C', top, 'add', 'staged.txt'], check=True, env=denv)
        put(os.path.join(top, 'unstaged.txt'), 'unstaged change\n')
        os.makedirs(mine(cwd))
        os.makedirs(mine(tmp))
        put(os.path.join(home, '.gitconfig'), '[user]\n\tname = the runner\'s scratch home\n')
        put(os.path.join(trap, 'HEAD'), 'ref: refs/heads/main\n')
        for sub in ('objects', 'refs/heads', 'wt'):
            os.makedirs(mine(os.path.join(trap, sub)))
        put(os.path.join(top, 'bin', 'git'), '#!/bin/sh\necho x >> "%s"\nexec "%s" "$@"\n' % (calls, real_git), 0o755)
        path = os.path.join(top, 'S358_archive_table.py')
        put(path, src.replace(old, new))
        env = dict(os.environ, HOME=home, TMPDIR=tmp,
                   PATH=os.path.join(top, 'bin') + os.pathsep + os.environ.get('PATH', ''),
                   GIT_DIR=trap, GIT_INDEX_FILE=os.path.join(trap, 'index'), GIT_WORK_TREE=os.path.join(trap, 'wt'))
        before = tree_digest(home), tree_digest(trap), decoy_state(top, denv, real_git)
        r = subprocess.run([sys.executable, '-I', path, '--self-test'], capture_output=True, text=True,
                           timeout=600, env=env, cwd=cwd)
        after = tree_digest(home), tree_digest(trap), decoy_state(top, denv, real_git)
        moved = [n for n, a, b in zip(('HOME', 'TRAP', 'DECOY'), before, after) if a != b]
        gits = sum(1 for _ in open(calls)) if os.path.exists(calls) else 0
    fails = [ln for ln in r.stdout.splitlines() if ln.startswith('FAIL ')]
    if fails:
        why = 'FAIL ' + fails[0][5:].split(': got ', 1)[0]
    elif r.returncode != 0:
        last = (r.stderr.strip().splitlines() or [''])[-1]
        # A guard's refusal by its words up to the first path, value or list, which differ run to run.
        guard = re.match(r'self-test: [^=/:]*', last)
        why = 'dies: ' + (guard.group(0).rstrip() if guard else re.split(r'[:(]', last, maxsplit=1)[0]
                          or 'exit %d, nothing on stderr' % r.returncode)
    else:
        why = ''
    return r.returncode != 0, why, gits, moved


def main(argv):
    p = argparse.ArgumentParser(description=__doc__.split('\n', 1)[0])
    p.add_argument('--jobs', type=int, default=4)
    args = p.parse_args(argv)
    script = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'S358_archive_table.py')
    with open(script) as f:
        src = f.read()
    for name, old, _ in MUTANTS:
        if src.count(old) != 1:
            print('ANCHOR %s: found %d times' % (name, src.count(old)), file=sys.stderr)
            return 2
    real_git = shutil.which('git')
    if not real_git:
        print('no git on PATH', file=sys.stderr)
        return 2
    started = time.time()
    # The uncut test first, as each cut runs: it must pass, move nothing, and be seen to start git through
    # the counting `git`, so that a cut's "git 0" means no git ran and not a git the counter missed.
    killed, why, gits, moved = run_one(src, '', '', real_git)
    if killed or moved or not gits:
        print('the uncut self-test: %s, git %d, moved %s' % (why or 'passes', gits, moved or 'nothing'),
              file=sys.stderr)
        return 2
    with concurrent.futures.ThreadPoolExecutor(args.jobs) as pool:
        results = list(pool.map(lambda m: run_one(src, m[1], m[2], real_git), MUTANTS))
    print('# S358: adocs/data/S358_script_mutants.py\'s %d cuts of adocs/data/S358_archive_table.py' % len(MUTANTS))
    print('# script sha256 %s, python %s' % (hashlib.sha256(src.encode()).hexdigest(), sys.version.split()[0]))
    print('# a cut is killed when its --self-test exits non-zero; "git N": the git processes its test started;')
    print('# each ran in a decoy repository of its own, its working directory and TMPDIR inside it, with HOME')
    print('# and an inherited GIT_DIR, GIT_INDEX_FILE and GIT_WORK_TREE of its own; the uncut test passed so,')
    print('# git %d, nothing moved; the last column is the first check that failed, or the words the test' % gits)
    print('# died with')
    for (name, _, _), (killed, why, gits, moved) in zip(MUTANTS, results):
        print('%-66s %-8s git %2d %s%s' % (name, 'killed' if killed else 'SURVIVED', gits,
                                          ''.join('%s MOVED ' % m for m in moved), why))
    k = sum(r[0] for r in results)
    moved = [name for (name, _, _), r in zip(MUTANTS, results) if r[3]]
    print('S358-MUTANTS %d/%d killed; %s' % (k, len(MUTANTS), 'the home, the trap or the decoy moved in ' + ', '.join(
        n.split()[0] for n in moved) if moved else 'no cut moved its home, its trap or its decoy'))
    print('%d cuts, %d at a time, in %.0f s' % (len(MUTANTS), args.jobs, time.time() - started), file=sys.stderr)
    return 0 if k == len(MUTANTS) and not moved else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
