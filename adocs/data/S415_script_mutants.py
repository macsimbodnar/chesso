#!/usr/bin/env python3
"""S415: the cuts to tools/gate.sh, tools/ledger.py, the root's
.clang-format-ignore, tests/test_src_starts_no_process.py and the import
order of the adocs/data/ scripts the suite runs, that the tests must be
observed red under, from S415 on, and the run that writes their kill table.

Every earlier row, loaded from S408's script (adocs/data/S408_script_mutants.py,
read and not edited: it is that step's evidence, and it reads S405's, S404's,
S359's, S350's and S362's the same way), each cut as S408 wrote it, the
earlier gate cuts applied with S408's adocs rule set aside as S408 applies
them. S415 edits no line of the gate, so no anchor has moved.

S415's own, G279 to G288, each a glob class of S408's adocs rule narrowed so
that the one file case 74 planted in it before S415 is still asked and a
second name is not (S408's fast check, F1; case 74's rows since S415, a second
file in each glob class):
  the fast check's three cuts, which survived every test before S415: K09,
    every .md directly under adocs/ narrowed to adocs/plan.md (G279); K11,
    every .txt under adocs/data/ narrowed to `*_reading.txt` (G280); K17,
    every .sh there narrowed to `S*.sh` (G281);
  the step's own for the other seven glob classes, each narrowed to the
    literal name of case 74's first file in it: plan_todo/ (G282),
    plan_current/ (G283), and under adocs/data/ .py (G284), .tsv (G285), .pgn
    (G286), .json (G287) and .cpp (G288).
  The classes are read from the gate's own call, and each first file from
  case 74's read74, when the cuts are written; a class that is not there once,
  or a first file not found once, is a hard error.

How each row runs, and what counts. Since S415 the gate test has seventeen
parts, the ones tests/CMakeLists.txt registers, read from it here; a gate row
runs every one of them, each alone as ctest runs it, and the audit gate test,
where S408's ran the `all` part. A column is then the cases that failed in any
part. So every earlier row's columns, which S408 read from `all`, are held to
the cases as the suite runs them since the split: a case that lost in its new
part what it inherited in `all` would drop from a column. A ledger row runs
tests/test_ledger.py and the four parts the cases 44 to 56 run in since S415
(`standing`, `stamps`, `table`, `overrides`), its second column their union,
still labelled `test_gate_script standing`. A root row runs the gate test's
`inputs` part in a clone, as S404's; a guard row tests/test_src_starts_no_process.py
against this tree, as S405's; an import row tests/test_adocs_import_order.py in a
copy, as S408's: each prepared as that script prepares it, and run here by this
script's runner, so the four ends below hold for every row of every kind
(S415's fast check, F2).

Each run of a test ends one of four ways, told apart:
  - an assertion: a FAIL (or ERROR) line names a case or a test; the column
    takes its number. This is a kill. A gate-test line is read by
    `^FAIL: (\\d+)`, as every table since S359 has read it: a line whose label
    starts with digits is credited to the first case number it names, in a
    part where that case does not run as well -- `44-56 V2 precondition`
    credits 44 in `table` and `overrides`, and `44-49 precondition` 44 in each
    standing part (S415's fast check, N2). A label that starts with no digit
    credits no case: the gate test's replay guard is one, and it reads only
    the test file, which no row cuts.
  - a crash: a non-zero exit, or death by a signal, with no such line; the
    column takes `exit<n>@<where>` or `signal<n>@<where>`, <where> the part,
    or `audit`, `ledger`, `guard` or `imports`. Counted as a kill, as every
    earlier table counted a non-zero exit, and reported apart.
  - a timeout: still running after CEILING seconds; its process tree is
    killed and the column takes `timeout@<where>`. Not a kill: a row whose
    only tokens are timeouts is TIMEOUT, not killed, and the run exits 1. The
    tree is found by reading /proc/<pid>/task/*/children, so this path is
    Linux-only: without /proc only the direct child is killed, and the run can
    then wait on a grandchild that still holds the output pipe; a process
    whose parent died before the timeout has left the tree and is not found,
    and if it keeps the output pipe open the run waits, after the kill, until
    that process ends, with no bound. A run killed at the ceiling dies by
    SIGKILL, which skips the test's EXIT trap, so its sandbox is left under
    TMPDIR.
  - green: exit 0 and no such line.
The header counts the rows killed by an assertion and those killed by a crash
alone, and the timeouts.

Not cut, and why:
  - the S219 log's `:(literal)` magic, a class of one file, which no
    narrowing to a first name can change;
  - every cut S408's, S405's, S404's and S400's tables name as not cut, for
    their reasons (K08, the probe's deadline stretched by half, among them).

Shell-script mutants, outside `tools/mutation_check.py`'s registry for the
reason S362's docstring gives; nothing is built.

    python3 -I -B adocs/data/S415_script_mutants.py <outdir>            # write them
    python3 -I -B adocs/data/S415_script_mutants.py <outdir> --table    # S408's rows, read
    python3 -I -B adocs/data/S415_script_mutants.py <outdir> --run <jobs> \\
        > adocs/data/S415_script_mutants.txt                             # and run

Run from the root of a clone of the repository whose HEAD is the tree under
test, never of a checkout someone works in, with CLANG_FORMAT_MAJOR set as for
the gate. Every substitution must appear exactly once in its file when it is
applied, so a cut whose anchor has moved is a hard error rather than a
silently skipped mutant. `--table` reads every row of S408's table, prints
each id with its columns, and refuses when the rows read are not every row
the file holds, id by id, or when one is not among the cuts written. A run
started with SIGINT or SIGHUP ignored restores each first, as S405's and
S408's do, for the reason S405's docstring gives.
"""

import concurrent.futures
import fnmatch
import importlib.util
import os
import re
import shutil
import signal
import subprocess
import sys
import time


def s408_module():
    here = os.path.dirname(os.path.abspath(__file__))
    spec = importlib.util.spec_from_file_location(
        "s408_script_mutants", os.path.join(here, "S408_script_mutants.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


S408_MODULE = s408_module()
S405_MODULE = S408_MODULE.S405_MODULE
S404_MODULE = S408_MODULE.S404_MODULE
S359_MODULE = S408_MODULE.S359_MODULE

GATE_TEST = "tests/test_gate_script.sh"
STANDING_PARTS = ("standing", "stamps", "table", "overrides")
# A part runs in seconds near idle; ten times ctest's 60 s limit is a hang.
CEILING = 600


def registered_parts():
    """The parts tests/CMakeLists.txt registers, in its order, each once."""
    text = open("tests/CMakeLists.txt").read()
    parts = re.findall(r"test_gate_script\.sh\s+\$\{CMAKE_SOURCE_DIR\}/tools/gate\.sh (\w+)\)", text)
    if len(parts) != len(set(parts)) or not set(STANDING_PARTS) <= set(parts):
        raise SystemExit("tests/CMakeLists.txt registers the parts %s" % parts)
    return parts


def adocs_classes(src):
    """The glob classes of the adocs rule, from the gate's own call."""
    call = S408_MODULE.ADOCS_CALL
    if src.count(call) != 1:
        raise SystemExit("the adocs rule's call is not once in the gate")
    return re.findall(r"':\(glob\)([^']+)'", call)


def first_files():
    """case 74's read74, the files it planted before S415."""
    text = open(GATE_TEST).read()
    found = re.findall(r"^read74=\((.*?)\)\n", text, re.M | re.S)
    if len(found) != 1:
        raise SystemExit("read74 is not once in the gate test")
    return found[0].split()


def narrowed(spec, to):
    """The class `spec` asked as `to` alone."""
    def cut(src):
        old = "':(glob)%s'" % spec
        if src.count(old) != 1:
            raise SystemExit("%s is not once in the gate" % old)
        return [(old, "'%s'" % to)]
    return cut


def first_in(spec, files):
    """The one file of `files` the glob class `spec` covers, `*` not crossing
    `/` as under the glob magic."""
    covered = [path for path in files
               if path.count("/") == spec.count("/") and fnmatch.fnmatchcase(path, spec)]
    if len(covered) != 1:
        raise SystemExit("case 74's first files in %s are %s, not one" % (spec, covered))
    return covered[0]


# The fast check's three, by class: (number, name, the class asked as).
FAST_CHECK = {
    "adocs/*.md": (279, "G279_adocs_md_plan_md_only", ":(literal)adocs/plan.md"),
    "adocs/data/*.txt": (280, "G280_data_txt_readings_only", ":(glob)adocs/data/*_reading.txt"),
    "adocs/data/*.sh": (281, "G281_data_sh_s_only", ":(glob)adocs/data/S*.sh"),
}
# The step's own, by class, numbered in the gate's order of the classes.
OWN = {
    "adocs/plan_todo/*.md": (282, "G282_plan_todo_first_only"),
    "adocs/plan_current/*.md": (283, "G283_plan_current_first_only"),
    "adocs/data/*.py": (284, "G284_data_py_first_only"),
    "adocs/data/*.tsv": (285, "G285_data_tsv_first_only"),
    "adocs/data/*.pgn": (286, "G286_data_pgn_first_only"),
    "adocs/data/*.json": (287, "G287_data_json_first_only"),
    "adocs/data/*.cpp": (288, "G288_data_cpp_first_only"),
}


def s415_mutants(src):
    """S415's cuts: one per glob class of the gate's own call."""
    classes = adocs_classes(src)
    if sorted(classes) != sorted(set(FAST_CHECK) | set(OWN)):
        raise SystemExit("the gate's glob classes are %s" % classes)
    files = first_files()
    cuts = {}
    for spec in classes:
        first = first_in(spec, files)
        if spec in FAST_CHECK:
            _, name, to = FAST_CHECK[spec]
            if not fnmatch.fnmatchcase(first, to.split(")", 1)[1]):
                raise SystemExit("%s does not cover case 74's first file %s" % (name, first))
        else:
            _, name = OWN[spec]
            to = ":(literal)" + first
        cuts[name] = narrowed(spec, to)
    return cuts


def gate_mutants(src):
    """S408's set as its own script builds it, then S415's: a refusal for a
    name reused."""
    gate = S408_MODULE.gate_mutants()
    own = s415_mutants(src)
    overlap = sorted(set(gate) & set(own))
    if overlap:
        raise SystemExit("S415 reuses earlier names %s" % overlap)
    gate.update(own)
    return gate, own


def write_mutants(outdir):
    """Every cut written to `outdir`, as S408's script writes them: [(name,
    kind, path)]. An earlier gate cut, S408's own aside, is applied with
    S408's rule set aside; S408's and S415's, which cut the rule, are not."""
    written = []
    gate_src = open("tools/gate.sh").read()
    gate, own = gate_mutants(gate_src)
    for target, kind, mutants in (("tools/gate.sh", "gate", gate),
                                  ("tools/ledger.py", "ledger", S359_MODULE.LEDGER),
                                  (S405_MODULE.GUARD_PATH, "guard", S408_MODULE.GUARD)):
        src = open(target).read()
        for name, cut in sorted(mutants.items()):
            aside = kind == "gate" and name not in S408_MODULE.S408 and name not in own
            base = src.replace(S408_MODULE.adocs_block(src), S408_MODULE.SET_ASIDE) if aside else src
            text = base
            for old, new in S404_MODULE.substitutions(cut, base):
                found = text.count(old)
                if found != 1:
                    raise SystemExit("anchor for %s appears %d times in %s, not once"
                                     % (name, found, target))
                text = text.replace(old, new)
            if aside:
                if text.count(S408_MODULE.SET_ASIDE) != 1:
                    raise SystemExit("the cut %s moved S408's rule" % name)
                text = text.replace(S408_MODULE.SET_ASIDE, S408_MODULE.adocs_block(src))
            if text == src:
                raise SystemExit("the cut %s changes nothing in %s" % (name, target))
            path = os.path.abspath(os.path.join(
                outdir, name + (".sh" if kind == "gate" else ".py")))
            with open(path, "w") as handle:
                handle.write(text)
            written.append((name, kind, path))
    for name in sorted(S404_MODULE.ROOT):
        written.append((name, "root", None))
    for name in sorted(S408_MODULE.IMPORTS):
        target, edited, _ = S408_MODULE.IMPORTS[name]
        if open(target).read().count(edited) != 1:
            raise SystemExit("anchor for %s is not once in %s" % (name, target))
        written.append((name, "imports", None))
    return written, sorted(own)


# S408's table, read whole. Its columns as S408's script writes them.
ROW_FORMS = (
    ("gate", r"^([A-Z]\d+_\w+)\s+killed\s+test_gate_script: (.*?)\s+test_audit_gate_script: (.*)$"),
    ("ledger", r"^(L\d+_\w+)\s+killed\s+test_ledger: (.*?)\s+test_gate_script standing: (.*)$"),
    ("root", r"^(C\d+_\w+)\s+killed\s+test_gate_script inputs: (.*)$"),
    ("guard", r"^(P\d+_\w+)\s+killed\s+test_src_starts_no_process: (.*)$"),
    ("imports", r"^(I\d+_\w+)\s+killed\s+test_adocs_import_order: (.*)$"),
)


def s408_table():
    """({name: (kind, tuple of column sets)}, [every row id the file holds]):
    every row of S408_script_mutants.txt, by the form its kind writes."""
    here = os.path.dirname(os.path.abspath(__file__))
    rows, ids = {}, []
    with open(os.path.join(here, "S408_script_mutants.txt")) as handle:
        for line in handle:
            match = re.match(r"^([A-Z]\d+_\w+)\s", line)
            if not match:
                continue
            ids.append(match.group(1))
            for kind, form in ROW_FORMS:
                found = re.match(form, line.rstrip("\n"))
                if found and (kind != "gate" or found.group(1)[0] not in "LCPI"):
                    rows[found.group(1)] = (kind, tuple(
                        set(cell.split()) - {"-"} for cell in found.groups()[1:]))
                    break
    return rows, ids


def check_table(written, out):
    """S408's rows read against the rows its file holds and the cuts written:
    the lines printed to `out`, and a refusal when they differ."""
    rows, ids = s408_table()
    names = {name: kind for name, kind, _ in written}
    for name in ids:
        kind, cells = rows.get(name, ("UNREAD", ()))
        print("%-42s %-8s %s" % (name, kind, "  |  ".join(" ".join(sorted(c)) or "-" for c in cells)),
              file=out)
    unread = [name for name in ids if name not in rows]
    unwritten = [name for name in ids if names.get(name) != rows.get(name, (None,))[0]]
    header = re.search(r"^# (\d+) of (\d+) killed", open(os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "S408_script_mutants.txt")).read(), re.M)
    print("S408's table: %d row lines, %d ids distinct, %d read, header %s of %s; unread %s; "
          "not among the cuts written, or of another kind: %s"
          % (len(ids), len(set(ids)), len(rows), header.group(1), header.group(2),
             unread or "none", unwritten or "none"), file=out)
    if (unread or unwritten or len(set(ids)) != len(ids)
            or len(ids) != int(header.group(2))):
        raise SystemExit("S408's table is not read whole")
    return rows


def descendants(pid):
    """Every live descendant of `pid`, from /proc, children first."""
    out = []
    try:
        tasks = os.listdir("/proc/%d/task" % pid)
    except OSError:
        return out
    for task in tasks:
        try:
            with open("/proc/%d/task/%s/children" % (pid, task)) as handle:
                children = [int(word) for word in handle.read().split()]
        except OSError:
            continue
        for child in children:
            out.extend(descendants(child))
            out.append(child)
    return out


def run(command, cwd):
    """(outcome, code, output): outcome `timeout` when the command still ran
    after CEILING seconds, its process tree then killed; else `done`."""
    process = subprocess.Popen(command, cwd=cwd, stdout=subprocess.PIPE,
                               stderr=subprocess.STDOUT, universal_newlines=True)
    try:
        out, _ = process.communicate(timeout=CEILING)
        return "done", process.returncode, out
    except subprocess.TimeoutExpired:
        for pid in descendants(process.pid) + [process.pid]:
            try:
                os.kill(pid, signal.SIGKILL)
            except OSError:
                pass
        out, _ = process.communicate()
        return "timeout", process.returncode, out


def tokens(outcome, code, found, where):
    """A run's tokens for its column: the cases or tests that failed; else
    `exit<n>@<where>` or `signal<n>@<where>` for a crash; `timeout@<where>`."""
    if outcome == "timeout":
        return ["timeout@%s" % where]
    if found:
        return [str(item) for item in found]
    if code < 0:
        return ["signal%d@%s" % (-code, where)]
    return ["exit%d@%s" % (code, where)] if code else []


def column(items):
    """Case numbers first, in order, then the crash and timeout tokens."""
    numbers = sorted({int(item) for item in items if item.isdigit()})
    rest = sorted({item for item in items if not item.isdigit()})
    return " ".join([str(n) for n in numbers] + rest) or "-"


def root_row(name, outdir):
    """S404's root row, run by this script's runner: a clone of this
    repository at HEAD, sharing its objects, S404's ROOT_CLONE_FILES copied
    from the working tree and the root file staged, the cut applied; the gate
    test's `inputs` part run in it. Removed after."""
    tree = os.path.abspath(os.path.join(outdir, name))
    head = subprocess.check_output(["git", "rev-parse", "HEAD"],
                                   universal_newlines=True).strip()
    subprocess.run(["git", "clone", "-q", "--shared", "--no-checkout", os.getcwd(), tree],
                   check=True)
    try:
        subprocess.run(["git", "-C", tree, "checkout", "-q", "--detach", head], check=True)
        for path in S404_MODULE.ROOT_CLONE_FILES:
            shutil.copy(path, os.path.join(tree, path))
        subprocess.run(["git", "-C", tree, "add", "--", ".clang-format-ignore"], check=True)
        S404_MODULE.ROOT[name](tree)
        outcome, code, out = run(["bash", GATE_TEST, os.path.join(tree, "tools", "gate.sh"),
                                  "inputs"], tree)
    finally:
        shutil.rmtree(tree)
    return (column(tokens(outcome, code, S359_MODULE.case_numbers(out, r"^FAIL: (\d+)"),
                          "inputs")),)


def test_numbers(out):
    """The numbers of the unittest tests that failed or erred."""
    return sorted({int(n) for n in re.findall(r"^(?:FAIL|ERROR): test_(\d+)_", out, re.M)})


def guard_row(path):
    """S405's guard row, run by this script's runner: the cut guard run
    against this tree."""
    outcome, code, out = run([sys.executable, path, os.getcwd()], ".")
    return (column(tokens(outcome, code, test_numbers(out), "guard")),)


def import_row(name, outdir):
    """S408's import row, run by this script's runner: the edit undone in a
    copy, the import test run against it. Removed after."""
    target, edited, today = S408_MODULE.IMPORTS[name]
    root = S408_MODULE.import_copy(outdir, name)
    try:
        path = os.path.join(root, target)
        with open(path) as handle:
            text = handle.read()
        if text.count(edited) != 1:
            raise SystemExit("anchor for %s appears %d times in %s, not once"
                             % (name, text.count(edited), target))
        with open(path, "w") as handle:
            handle.write(text.replace(edited, today))
        outcome, code, out = run([sys.executable, "-I", "-B", S408_MODULE.IMPORT_TEST, root], ".")
    finally:
        shutil.rmtree(root)
    return (column(tokens(outcome, code, test_numbers(out), "imports")),)


def gate_parts(path, parts):
    items = []
    for part in parts:
        outcome, code, out = run(["bash", GATE_TEST, path, part], ".")
        items += tokens(outcome, code, S359_MODULE.case_numbers(out, r"^FAIL: (\d+)"), part)
    return items


def gate_row(path, parts):
    """Every registered part of the gate test, each alone, and the audit gate
    test."""
    first = gate_parts(path, parts)
    outcome, code, out = run(["bash", "tests/test_audit_gate_script.sh", path], ".")
    second = tokens(outcome, code, S359_MODULE.case_numbers(out, r"^FAIL: case (\d+)"), "audit")
    return column(first), column(second)


def ledger_row(path, trees):
    """S359's form, the four standing parts in place of the one."""
    tree = trees.get()
    try:
        shutil.copy(path, os.path.join(tree, "tools", "ledger.py"))
        outcome, code, out = run([sys.executable, "tests/test_ledger.py"], tree)
        found = sorted(set(re.findall(r"^(?:FAIL|ERROR): (test_\w+)", out, re.M)))
        first = tokens(outcome, code, found, "ledger")
        second = []
        for part in STANDING_PARTS:
            outcome, code, out = run(["bash", GATE_TEST, os.path.join(tree, "tools", "gate.sh"),
                                      part], tree)
            second += tokens(outcome, code, S359_MODULE.case_numbers(out, r"^FAIL: (\d+)"), part)
    finally:
        shutil.copy("tools/ledger.py", os.path.join(tree, "tools", "ledger.py"))
        trees.put(tree)
    return " ".join(first) or "-", column(second)


def verdict(cells):
    """killed (an assertion), crash (killed by crashes alone), TIMEOUT (no
    kill, a timeout), SURVIVED."""
    words = " ".join(cells).split()
    assertion = [w for w in words if w != "-" and "@" not in w]
    crash = [w for w in words if w.startswith(("exit", "signal"))]
    timeout = [w for w in words if w.startswith("timeout@")]
    if assertion:
        return "killed"
    if crash:
        return "crash"
    return "TIMEOUT" if timeout else "SURVIVED"


HEADER = """\
# S415, %(date)s: adocs/data/S415_script_mutants.py's %(total)d cuts at the tree
# %(tree)s, the HEAD of the clone it ran in. The tree that
# completes S415 differs from it in this file and in the words that report
# it, written after the run -- DEV_MANUAL.md, adocs/data/README.md and the
# step file -- none of them read by the table's tests. %(gates)d to
# tools/gate.sh -- S408's 298, loaded from its file, each cut as S408 wrote it,
# and S415's G279 to G288 -- each run against every part of
# tests/test_gate_script.sh that tests/CMakeLists.txt registers, each part
# alone (%(nparts)d: %(parts)s),
# and tests/test_audit_gate_script.sh; %(roots)d to the root's
# .clang-format-ignore, S404's, each in a clone against the gate test's
# `inputs` part; %(ledgers)d to tools/ledger.py, S359's, each run in a clone
# against tests/test_ledger.py and the gate test's four standing parts
# (standing, stamps, table, overrides), their union the `standing` column;
# %(guards)d to tests/test_src_starts_no_process.py, S405's P01 to P33 and
# S408's P34, each against this tree; %(imports)d to the import order, S408's
# I01 to I10, each in a copy against tests/test_adocs_import_order.py. Every
# run of every kind is read so: a column is the cases, or the tests, that
# printed a FAIL or ERROR line, an assertion, a kill; `exit<n>@<where>` or
# `signal<n>@<where>` a run that ended non-zero with no such line, a crash,
# counted as a kill and apart; `timeout@<where>` a run still going after
# %(ceiling)d s, its tree then killed, not a kill -- <where> the part, or audit,
# ledger, guard or imports. The script's docstring and each entry say what is
# cut and which case is meant to kill it. Written whole, %(jobs)d at a time in
# %(minutes)d min, at a one-minute load of %(load_start)s at the start and
# %(load_end)s at the end, from a clone whose HEAD is the tree, by
#
#   CLANG_FORMAT_MAJOR=22 python3 -I -B adocs/data/S415_script_mutants.py <outdir> \\
#       --run %(jobs)d > adocs/data/S415_script_mutants.txt
#
# %(killed)d of %(total)d killed: %(by_assertion)d by an assertion, %(by_crash)d by a crash
# alone; %(timeouts)d runs timed out, %(timeout_rows)d rows with no kill but a timeout.
# S408's %(s408)d rows: %(s408_verdict)s.
#
# Not cut (the docstring says why): the S219 log's literal magic; and every
# cut S408's, S405's, S404's and S400's tables name as not cut, for their
# reasons.
"""


def load():
    with open("/proc/loadavg") as handle:
        return handle.read().split()[0]


def run_all(written, outdir, jobs, earlier):
    started = time.time()
    tree = subprocess.check_output(["git", "rev-parse", "HEAD^{tree}"],
                                   universal_newlines=True).strip()
    load_start = load()
    parts = registered_parts()
    ledgers = [entry for entry in written if entry[1] == "ledger"]
    trees = S359_MODULE.make_trees(outdir, min(jobs, len(ledgers))) if ledgers else None
    results = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=jobs) as pool:
        futures = {}
        for name, kind, path in written:
            if kind == "gate":
                futures[pool.submit(gate_row, path, parts)] = (name, kind)
            elif kind == "root":
                futures[pool.submit(root_row, name, outdir)] = (name, kind)
            elif kind == "guard":
                futures[pool.submit(guard_row, path)] = (name, kind)
            elif kind == "imports":
                futures[pool.submit(import_row, name, outdir)] = (name, kind)
            else:
                futures[pool.submit(ledger_row, path, trees)] = (name, kind)
        for future in concurrent.futures.as_completed(futures):
            results[futures[future]] = future.result()
            print("ran %s" % futures[future][0], file=sys.stderr)
    if trees is not None:
        while not trees.empty():
            shutil.rmtree(trees.get())

    gates = [name for name, kind, _ in written if kind == "gate"]
    width = max(len(results[(name, "gate")][0]) for name in gates)
    single = {"root": "test_gate_script inputs", "guard": "test_src_starts_no_process",
              "imports": "test_adocs_import_order"}
    lines = []
    counts = {"killed": 0, "crash": 0, "TIMEOUT": 0, "SURVIVED": 0}
    timeouts = 0
    for name, kind, _ in sorted(written, key=lambda entry: S359_MODULE.order(entry[0])):
        cells = results[(name, kind)]
        state = verdict(cells)
        counts[state] += 1
        timeouts += " ".join(cells).count("timeout@")
        shown = {"killed": "killed", "crash": "killed", "TIMEOUT": "TIMEOUT",
                 "SURVIVED": "SURVIVED"}[state]
        if kind in single:
            lines.append("%-42s %-9s %s: %s" % (name, shown, single[kind], cells[0]))
        elif kind == "gate":
            lines.append("%-42s %-9s test_gate_script: %-*s  test_audit_gate_script: %s"
                         % (name, shown, width, cells[0], cells[1]))
        else:
            lines.append("%-42s %-9s test_ledger: %s  test_gate_script standing: %s"
                         % (name, shown, cells[0], cells[1]))
    short = []
    for name, (kind, cells) in sorted(earlier.items()):
        now = tuple(set(cell.split()) for cell in results[(name, kind)])
        if any(not then <= cell for then, cell in zip(cells, now)):
            short.append(name)
    killed = counts["killed"] + counts["crash"]
    print(HEADER % {
        "date": time.strftime("%Y-%m-%d %H:%M"), "total": len(written), "tree": tree,
        "gates": len(gates), "ledgers": len(ledgers), "jobs": jobs,
        "nparts": len(parts), "parts": " ".join(parts), "ceiling": CEILING,
        "roots": len(S404_MODULE.ROOT), "guards": len(S408_MODULE.GUARD),
        "imports": len(S408_MODULE.IMPORTS),
        "minutes": round((time.time() - started) / 60.0), "killed": killed,
        "by_assertion": counts["killed"], "by_crash": counts["crash"],
        "timeouts": timeouts, "timeout_rows": counts["TIMEOUT"],
        "load_start": load_start, "load_end": load(),
        "s408": len(earlier),
        "s408_verdict": ("each red on every case and test S408's table names"
                         if not short else "short of S408's table: %s" % ", ".join(short)),
    }, end="")
    print("\n".join(lines))
    return 0 if killed == len(written) and not short and not timeouts else 1


def main():
    args = sys.argv[1:]
    if not (len(args) == 1 or (len(args) == 2 and args[1] == "--table") or (
            len(args) == 3 and args[1] == "--run" and args[2].isdigit() and int(args[2]) >= 1)):
        print("usage: S415_script_mutants.py <outdir> [--table | --run <jobs>]",
              file=sys.stderr)
        return 2
    # As S405's and S408's: a handler of Python's, unlike SIG_IGN, is reset to
    # the default by each test's exec, so the INT cases 64 and 72 send reaches
    # the gate; SIGHUP, which case 72 sends too, goes back to the default
    # outright.
    if signal.getsignal(signal.SIGINT) is signal.SIG_IGN:
        signal.signal(signal.SIGINT, signal.default_int_handler)
    if signal.getsignal(signal.SIGHUP) is signal.SIG_IGN:
        signal.signal(signal.SIGHUP, signal.SIG_DFL)
    outdir = os.path.abspath(args[0])
    os.makedirs(outdir, exist_ok=True)
    written, own = write_mutants(outdir)
    print("wrote %d mutants to %s, S415's %s" % (len(written), outdir, " ".join(own)),
          file=sys.stderr)
    if len(args) == 2:
        check_table(written, sys.stdout)
        print("registered parts: %s" % " ".join(registered_parts()))
        return 0
    if len(args) == 3:
        earlier = check_table(written, sys.stderr)
        return run_all(written, outdir, int(args[2]), earlier)
    return 0


if __name__ == "__main__":
    sys.exit(main())
