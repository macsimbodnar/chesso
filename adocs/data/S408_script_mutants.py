#!/usr/bin/env python3
"""S408: the cuts to tools/gate.sh, tools/ledger.py, the root's
.clang-format-ignore, tests/test_src_starts_no_process.py and the import
order of the adocs/data/ scripts the suite runs, that S408's tests must be
observed red under, from S408 on, and the run that writes their kill table.

Every earlier row, loaded from S405's script (adocs/data/S405_script_mutants.py,
read and not edited: it is that step's evidence, and it reads S404's, S359's,
S350's and S362's the same way) with every anchor where S405 left it but one:
S408 put `|| true` after the exit trap's two markers (S405-e), so S405's
G249, which replaced the signal marker's whole line, is re-anchored on the
line as it stands, its cut the same, as S350 re-anchored a moved one. S408's
adocs rule sits after S404's refusal of a flag outside src/ and repeats two of
its lines, the `[[ -z "$inputs_hidden" ]]` test and the remedy, on which
S404's cuts anchor; so every earlier cut is applied to the gate with S408's
rule set aside, from its call to its refusal's line, and the rule put back
after: each anchor is found once, in the lines it was written for, and each
cut is the same.

S408's own, G258 to G278:
  the flag rule under adocs/ (G258 to G275): the call dropped; each of its
    eleven classes dropped; adocs/ asked whole; the top level's .md asked at
    any depth (the `:(glob)` magic dropped, so `*` crosses `/`); the refusal
    turned into a warning; its words S404's; its holder message mode's; the
    rule moved after the suite (case 74);
  S405's fast check's cuts, which survived S405's tests and which S408's rows
    are written to kill: K01, the link's entry read from HEAD and not from
    <ref> (G276, case 71's row with HEAD elsewhere); K06, the signal marker on
    stdout (G277, case 72's row reading stderr apart); and S405-e's defect put
    back, both markers without `|| true` (G278, case 72's row with stderr
    closed).
tests/test_src_starts_no_process.py: S405's P01 to P33, and P34, K24, the
  guard reading only src/*.cpp and src/*.hpp (test 1, which plants a .c and a
  .h since S408).
The import order, I01 to I10, each of S408's one-line edits undone in a copy
  of the files tests/test_adocs_import_order.py reads -- adocs/data/'s .py
  files, the four shell scripts the suite runs there, tools/'s .py files and
  tests/CMakeLists.txt -- and that test run against the copy: the two CMake
  commands without -I (test 1), the five scripts inserting their own
  directory first (test 2), S331_measure.sh's two calls without -I and
  S380_stage.sh's causes() inserting first (test 3).

Not cut, and why:
  - K08, the probe's deadline stretched by half, 4 s of the sandbox's 3 in
    bash's integer arithmetic: `SECONDS` counts whole seconds, so a probe's
    measured wait is the floor or the ceiling of the true one by the phase of
    the clock, and an answer between 3 and 4 s is read by a 4 s deadline in
    some phases and refused in others; no row kills K08 every run. Case 73's
    row answering at 5 s holds the deadline at 5 s or less, 5/3 of the
    sandbox's 3, and says so.
  - the "exited" marker's `|| true` alone: when the gate's status is 0 or 1
    the failed `echo` ends the trap with the 1 it would exit anyway; it
    differs only for another status with no marker and stderr closed, a
    command failing under `set -e` with that status, which no row builds.
    G278 undoes both and is killed.
  - the S219 log's `:(literal)` magic: the path holds no glob character.
  - every cut S405's, S404's and S400's tables name as not cut, for their
    reasons.

Shell-script mutants, outside `tools/mutation_check.py`'s registry for the
reason S362's docstring gives; nothing is built.

    python3 -I -B adocs/data/S408_script_mutants.py <outdir>         # write them
    python3 -I -B adocs/data/S408_script_mutants.py <outdir> --run <jobs> \\
        > adocs/data/S408_script_mutants.txt                          # and run

Run from the root of a clone of the repository, never of a checkout someone
works in, with CLANG_FORMAT_MAJOR set as for the gate. Every substitution
must appear exactly once in its file when it is applied, so a cut whose
anchor has moved is a hard error rather than a silently skipped mutant. Each
S408 entry names the case meant to kill it. `--run` also holds every row of
S405's table to the cases and tests that table names. A run started with
SIGINT or SIGHUP ignored restores each first, as S405's does, for the reason
its docstring gives.
"""

import concurrent.futures
import importlib.util
import os
import re
import shutil
import signal
import sys
import tempfile
import time


def s405_module():
    here = os.path.dirname(os.path.abspath(__file__))
    spec = importlib.util.spec_from_file_location(
        "s405_script_mutants", os.path.join(here, "S405_script_mutants.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


S405_MODULE = s405_module()
S404_MODULE = S405_MODULE.S404_MODULE
S359_MODULE = S405_MODULE.S359_MODULE

STOPPED_MARKER = ('          echo "GATE-FAILED: stopped by SIG$stopped_by, exit $status"'
                  ' >&2 || true\n')
EXITED_MARKER = '          echo "GATE-FAILED: exited $status" >&2 || true\n'
ADOCS_CALL = (
    "inputs_flagged . \"\" ':(glob)adocs/*.md' ':(glob)adocs/plan_todo/*.md'"
    " ':(glob)adocs/plan_current/*.md' \\\n"
    "  ':(glob)adocs/data/*.py' ':(glob)adocs/data/*.sh' ':(glob)adocs/data/*.tsv'"
    " ':(glob)adocs/data/*.txt' \\\n"
    "  ':(glob)adocs/data/*.pgn' ':(glob)adocs/data/*.json' ':(glob)adocs/data/*.cpp' \\\n"
    "  ':(literal)adocs/data/S219_aa_calibration.log'\n")
ADOCS_FAIL = ("  || fail \"an index flag hides from git a file under adocs/ that the suite"
              " reads or imports, so $src_holder is not what the suite would run:")
ADOCS_TEST = '[[ -z "$inputs_hidden" ]] \\\n' + ADOCS_FAIL
SUITE_FAIL = '  || fail "TESTS rule command failed"\n'


def adocs_block(src):
    """The rule whole: its call, its test and its refusal's line."""
    start = src.index(ADOCS_CALL)
    end = src.index("\n", src.index(ADOCS_FAIL)) + 1
    return src[start:end]


def class_dropped(spec):
    """The call without the pathspec `spec`, and the blank that set it apart."""
    def cut(src):
        quoted = "'%s'" % spec
        if src.count(quoted) != 1:
            raise SystemExit("%s is not once in the gate" % quoted)
        if quoted + " " in ADOCS_CALL:
            return [(quoted + " ", "")]
        return [(" " + quoted, "")]
    return cut


def adocs_after_the_suite(src):
    """The rule moved below the suite, so a flagged file is refused only after
    the suite has run on it."""
    block = adocs_block(src)
    return [(block, ""), (SUITE_FAIL, SUITE_FAIL + block)]


CLASSES = ("adocs/*.md", "adocs/plan_todo/*.md", "adocs/plan_current/*.md", "adocs/data/*.py",
           "adocs/data/*.sh", "adocs/data/*.tsv", "adocs/data/*.txt", "adocs/data/*.pgn",
           "adocs/data/*.json", "adocs/data/*.cpp")
CLASS_NAMES = ("adocs_md", "plan_todo", "plan_current", "data_py", "data_sh", "data_tsv",
               "data_txt", "data_pgn", "data_json", "data_cpp")

S408 = {
    # The flag rule under adocs/.
    # nothing under adocs/ asked, as before S408 (74, both refused rows both
    # ways)
    "G258_adocs_unasked": (ADOCS_CALL, "true\n"),
    # the one log the suite reads not asked (74, every class: its name missing)
    "G269_calibration_log_unasked": class_dropped(
        ":(literal)adocs/data/S219_aa_calibration.log"),
    # adocs/ asked whole, so a run's log, a patch, a done step are refused
    # (74, flagged outside the classes; 68, adocs/data/S999_runs.log)
    "G270_adocs_asked_whole": (ADOCS_CALL, 'inputs_flagged . "" adocs/\n'),
    # the top level's .md read at any depth, `*` crossing `/` without the glob
    # magic, so a done step and a .md under adocs/data/ are refused (74,
    # flagged outside the classes)
    "G271_adocs_md_at_any_depth": ("':(glob)adocs/*.md'", "'adocs/*.md'"),
    # said, not refused (74, both refused rows: the suite run, GATE-DONE)
    "G272_adocs_warned": (ADOCS_FAIL, ADOCS_FAIL.replace("  || fail ", "  || echo ")),
    # S404's words, a file outside src/ the build or the suite reads (74, both
    # refused rows: the words)
    "G273_adocs_in_s404s_words": (
        ADOCS_FAIL, ADOCS_FAIL.replace("under adocs/ that the suite reads or imports",
                                       "outside src/ that the build or the suite reads")),
    # by ref, message mode's holder (74, both refused rows by ref: the words)
    "G274_adocs_ref_named_as_the_staged_tree": (
        ADOCS_FAIL, ADOCS_FAIL.replace("so $src_holder is", "so the staged tree is")),
    # asked after the suite, which has run on the hidden edit (74, both
    # refused rows: the suite called)
    "G275_adocs_after_the_suite": adocs_after_the_suite,
    # S405's fast check's cuts.
    # K01: by ref the link's entry read from HEAD, so a link committed at
    # <ref> with HEAD elsewhere passes the link check (71, HEAD elsewhere)
    "G276_link_entry_read_from_head": (
        S405_MODULE.LINK_ENTRY_REF, '    log_entry="$(git ls-tree HEAD -- "$log_path")"\n'),
    # K06: the signal marker on stdout (72, TERM read apart)
    "G277_stopped_marker_on_stdout": (STOPPED_MARKER, STOPPED_MARKER.replace(" >&2", "")),
    # S405-e's defect back: with stderr closed a marker's `echo` fails and
    # ends the trap under `set -e`, status 1, before the kill (72, INT with
    # stderr closed)
    "G278_markers_fail_the_trap": [(STOPPED_MARKER, STOPPED_MARKER.replace(" || true", "")),
                                   (EXITED_MARKER, EXITED_MARKER.replace(" || true", ""))],
}
for number, spec, name in zip(range(259, 269), CLASSES, CLASS_NAMES):
    # one class not asked (74, every class: its file's name missing)
    S408["G%d_%s_unasked" % (number, name)] = class_dropped(":(glob)" + spec)

# S405's G249, the signal marker's line as before S405, re-anchored on the line
# as S408 left it; the cut is the same.
REANCHORED = {
    "G249_marker_unnamed": (STOPPED_MARKER, '          echo "GATE-FAILED: exited $status" >&2\n'),
}

GUARD = dict(S405_MODULE.GUARD)
GUARD.update({
    # K24: only the C++ suffixes listed, so a .c or .h planted is not read
    # (test 1)
    "P34_c_sources_unread": S405_MODULE.on_line("listed = git(", '"-z", "--", "src/"',
                                                '"-z", "--", "src/*.cpp", "src/*.hpp"'),
})

IMPORT_TEST = "tests/test_adocs_import_order.py"
SUITE_SHELL = ("S152_gauntlet_solve.sh", "S152_reading.sh", "S331_measure.sh", "S380_stage.sh")
# name: (file, the edited text, today's)
IMPORTS = {
    "I01_s105_cmake_without_I": (
        "tests/CMakeLists.txt", "python3 -I ${CMAKE_SOURCE_DIR}/adocs/data/S105_pairs.py",
        "python3 ${CMAKE_SOURCE_DIR}/adocs/data/S105_pairs.py"),
    "I02_s198_cmake_without_I": (
        "tests/CMakeLists.txt", "python3 -I ${CMAKE_SOURCE_DIR}/adocs/data/S198_pairs.py",
        "python3 ${CMAKE_SOURCE_DIR}/adocs/data/S198_pairs.py"),
    "I03_s105_inserts_first": (
        "adocs/data/S105_pairs.py", "sys.path.append(HERE)\n", "sys.path.insert(0, HERE)\n"),
    "I04_s198_inserts_first": (
        "adocs/data/S198_pairs.py", "sys.path.append(HERE)\n", "sys.path.insert(0, HERE)\n"),
    "I05_s122_inserts_first": (
        "adocs/data/S122_screen.py", "sys.path.append(HERE)\n", "sys.path.insert(0, HERE)\n"),
    "I06_s126_inserts_first": (
        "adocs/data/S126_refit.py", "sys.path.append(os.path.dirname(",
        "sys.path.insert(0, os.path.dirname("),
    "I07_s368_inserts_first": (
        "adocs/data/S368_bounds.py", "sys.path.append(HERE)\n", "sys.path.insert(0, HERE)\n"),
    "I08_s331_premise_without_I": (
        "adocs/data/S331_measure.sh", 'python3 -I "$reader" premise', 'python3 "$reader" premise'),
    "I09_s331_read_without_I": (
        "adocs/data/S331_measure.sh", 'python3 -I "$reader" read', 'python3 "$reader" read'),
    "I10_s380_causes_inserts_first": (
        "adocs/data/S380_stage.sh", "sys.path.append(sys.argv[1]);",
        "sys.path.insert(0, sys.argv[1]);"),
}


def import_copy(outdir, name):
    """A directory holding what the import test reads from a source root,
    copied from this tree: adocs/data/'s .py and SUITE_SHELL, tools/'s .py,
    tests/CMakeLists.txt."""
    root = tempfile.mkdtemp(prefix=name + ".", dir=outdir)
    for directory, keep in (("adocs/data", lambda n: n.endswith(".py") or n in SUITE_SHELL),
                            ("tools", lambda n: n.endswith(".py"))):
        os.makedirs(os.path.join(root, directory))
        for entry in os.listdir(directory):
            if keep(entry) and os.path.isfile(os.path.join(directory, entry)):
                shutil.copyfile(os.path.join(directory, entry), os.path.join(root, directory, entry))
    os.makedirs(os.path.join(root, "tests"))
    shutil.copyfile("tests/CMakeLists.txt", os.path.join(root, "tests", "CMakeLists.txt"))
    return root


def import_row(name, outdir):
    """The edit undone in a copy, the import test run against it: the numbers
    of its tests that failed or erred. Removed after."""
    target, edited, today = IMPORTS[name]
    root = import_copy(outdir, name)
    try:
        path = os.path.join(root, target)
        text = open(path).read()
        if text.count(edited) != 1:
            raise SystemExit("anchor for %s appears %d times in %s, not once"
                             % (name, text.count(edited), target))
        with open(path, "w") as handle:
            handle.write(text.replace(edited, today))
        code, out = S359_MODULE.run([sys.executable, "-I", "-B", IMPORT_TEST, root], ".")
    finally:
        shutil.rmtree(root)
    return (S359_MODULE.red(code, sorted({int(n) for n in re.findall(
        r"^(?:FAIL|ERROR): test_(\d+)_", out, re.M)})),)


def gate_mutants():
    """S405's set as its own script builds it, G249 re-anchored, then S408's:
    a refusal for a name reused."""
    gate = S405_MODULE.gate_mutants()
    for name in REANCHORED:
        if name not in gate:
            raise SystemExit("%s is not among S405's cuts" % name)
    gate.update(REANCHORED)
    overlap = sorted(set(gate) & set(S408))
    if overlap:
        raise SystemExit("S408 reuses earlier names %s" % overlap)
    gate.update(S408)
    return gate


# What stands in for S408's rule while an earlier cut is applied.
SET_ASIDE = "\0S408's adocs rule, set aside\0\n"


def write_mutants(outdir):
    """Every cut written to `outdir`, gate.sh's as <name>.sh, ledger.py's and
    the guard's as <name>.py: [(name, kind, path)], or a refusal for an anchor
    that is not found exactly once when it is applied. An earlier gate cut is
    applied with S408's rule set aside (the docstring says why)."""
    written = []
    for target, kind, mutants in (("tools/gate.sh", "gate", gate_mutants()),
                                  ("tools/ledger.py", "ledger", S359_MODULE.LEDGER),
                                  (S405_MODULE.GUARD_PATH, "guard", GUARD)):
        src = open(target).read()
        for name, cut in sorted(mutants.items()):
            aside = kind == "gate" and name not in S408
            base = src.replace(adocs_block(src), SET_ASIDE) if aside else src
            text = base
            for old, new in S404_MODULE.substitutions(cut, base):
                found = text.count(old)
                if found != 1:
                    raise SystemExit("anchor for %s appears %d times in %s, not once"
                                     % (name, found, target))
                text = text.replace(old, new)
            if aside:
                if text.count(SET_ASIDE) != 1:
                    raise SystemExit("the cut %s moved S408's rule" % name)
                text = text.replace(SET_ASIDE, adocs_block(src))
            path = os.path.abspath(os.path.join(
                outdir, name + (".sh" if kind == "gate" else ".py")))
            if text == src:
                raise SystemExit("the cut %s changes nothing in %s" % (name, target))
            with open(path, "w") as handle:
                handle.write(text)
            written.append((name, kind, path))
    for name in sorted(S404_MODULE.ROOT):
        written.append((name, "root", None))
    for name in sorted(IMPORTS):
        target, edited, _ = IMPORTS[name]
        if open(target).read().count(edited) != 1:
            raise SystemExit("anchor for %s is not once in %s" % (name, target))
        written.append((name, "imports", None))
    return written


def s405_table():
    """{name: tuple of column sets} from S405_script_mutants.txt: two for a
    gate or ledger row, one for a root or guard row. A gate row is any letter
    and number before `test_gate_script:`, S404's fast check's F, M, R and W
    rows among them, as S405's script reads S404's table."""
    here = os.path.dirname(os.path.abspath(__file__))
    rows = {}
    with open(os.path.join(here, "S405_script_mutants.txt")) as handle:
        for line in handle:
            match = (re.match(r"^([A-Z]\d+_\w+)\s+killed\s+test_gate_script: (.*?)"
                              r"\s+test_audit_gate_script: (.*)$", line)
                     or re.match(r"^(L\d+_\w+)\s+killed\s+test_ledger: (.*?)"
                                 r"\s+test_gate_script standing: (.*)$", line))
            if match:
                rows[match.group(1)] = tuple(
                    set(cell.split()) - {"-"} for cell in match.group(2, 3))
                continue
            match = (re.match(r"^(C\d+_\w+)\s+killed\s+test_gate_script inputs: (.*)$", line)
                     or re.match(r"^(P\d+_\w+)\s+killed\s+test_src_starts_no_process: (.*)$",
                                 line))
            if match:
                rows[match.group(1)] = (set(match.group(2).split()) - {"-"},)
    return rows


HEADER = """\
# S408, %(date)s: adocs/data/S408_script_mutants.py's %(total)d cuts at the tree
# that completed S408. %(gates)d to tools/gate.sh -- S405's 277, loaded from its
# file with every anchor where S405 left it but G249's, re-anchored on the line
# S408 left, and S408's G258 to G278 -- each run against
# tests/test_gate_script.sh, every part, and tests/test_audit_gate_script.sh;
# %(roots)d to the root's .clang-format-ignore, S404's, each in a clone against
# the gate test's `inputs` part; %(ledgers)d to tools/ledger.py, S359's, each
# run in a clone against tests/test_ledger.py and test_gate_script.sh's
# `standing` part; %(guards)d to tests/test_src_starts_no_process.py, S405's
# P01 to P33 and S408's P34, each run against this tree; %(imports)d to the
# import order, S408's I01 to I10, each in a copy against
# tests/test_adocs_import_order.py. A mutant is killed when a test it runs
# against prints a FAIL or ERROR line or exits non-zero; the columns are the
# cases, or the tests, that did. The script's docstring and each entry say
# what is cut and which case is meant to kill it. Written whole, %(jobs)d at a
# time in %(minutes)d min, at a one-minute load of %(load_start)s at the start
# and %(load_end)s at the end, from a clone of the tree, by
#
#   CLANG_FORMAT_MAJOR=22 python3 -I -B adocs/data/S408_script_mutants.py <outdir> \\
#       --run %(jobs)d > adocs/data/S408_script_mutants.txt
#
# %(killed)d of %(total)d killed. S405's %(s405)d rows: %(s405_verdict)s.
#
# Not cut (the docstring says why): K08, the probe's deadline stretched by
# half; the "exited" marker's `|| true` alone; the S219 log's literal magic;
# and every cut S405's, S404's and S400's tables name as not cut, for their
# reasons.
"""


def load():
    with open("/proc/loadavg") as handle:
        return handle.read().split()[0]


def run_all(written, outdir, jobs):
    started = time.time()
    load_start = load()
    ledgers = [entry for entry in written if entry[1] == "ledger"]
    trees = S359_MODULE.make_trees(outdir, min(jobs, len(ledgers))) if ledgers else None
    results = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=jobs) as pool:
        futures = {}
        for name, kind, path in written:
            if kind == "gate":
                futures[pool.submit(S359_MODULE.gate_row, path)] = (name, kind)
            elif kind == "root":
                futures[pool.submit(S404_MODULE.root_row, name, outdir)] = (name, kind)
            elif kind == "guard":
                futures[pool.submit(S405_MODULE.guard_row, path)] = (name, kind)
            elif kind == "imports":
                futures[pool.submit(import_row, name, outdir)] = (name, kind)
            else:
                futures[pool.submit(S359_MODULE.ledger_row, path, trees)] = (name, kind)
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
    lines, killed = [], 0
    for name, kind, _ in sorted(written, key=lambda entry: S359_MODULE.order(entry[0])):
        if kind in single:
            first, = results[(name, kind)]
            alive = first == "-"
            killed += not alive
            lines.append("%-42s %-9s %s: %s"
                         % (name, "SURVIVED" if alive else "killed", single[kind], first))
            continue
        first, second = results[(name, kind)]
        alive = first == "-" and second == "-"
        killed += not alive
        verdict = "SURVIVED" if alive else "killed"
        if kind == "gate":
            lines.append("%-42s %-9s test_gate_script: %-*s  test_audit_gate_script: %s"
                         % (name, verdict, width, first, second))
        else:
            lines.append("%-42s %-9s test_ledger: %s  test_gate_script standing: %s"
                         % (name, verdict, first, second))
    table = s405_table()
    short = []
    for name, cells in sorted(table.items()):
        kind = {"L": "ledger", "C": "root", "P": "guard"}.get(name[0], "gate")
        now = tuple(set(cell.split()) for cell in results[(name, kind)])
        if any(not then <= cell for then, cell in zip(cells, now)):
            short.append(name)
    print(HEADER % {
        "date": time.strftime("%Y-%m-%d %H:%M"), "total": len(written),
        "gates": len(gates), "ledgers": len(ledgers), "jobs": jobs,
        "roots": len(S404_MODULE.ROOT), "guards": len(GUARD), "imports": len(IMPORTS),
        "minutes": round((time.time() - started) / 60.0), "killed": killed,
        "load_start": load_start, "load_end": load(),
        "s405": len(table),
        "s405_verdict": ("each red on every case and test S405's table names"
                         if not short else "short of S405's table: %s" % ", ".join(short)),
    }, end="")
    print("\n".join(lines))
    return 0 if killed == len(written) and not short else 1


def main():
    args = sys.argv[1:]
    if len(args) not in (1, 3) or (len(args) == 3 and (
            args[1] != "--run" or not args[2].isdigit() or int(args[2]) < 1)):
        print("usage: S408_script_mutants.py <outdir> [--run <jobs>]",
              file=sys.stderr)
        return 2
    # As S405's: a handler of Python's, unlike SIG_IGN, is reset to the
    # default by each test's exec, so the INT cases 64 and 72 send reaches the
    # gate; SIGHUP, which case 72 sends too, goes back to the default outright.
    if signal.getsignal(signal.SIGINT) is signal.SIG_IGN:
        signal.signal(signal.SIGINT, signal.default_int_handler)
    if signal.getsignal(signal.SIGHUP) is signal.SIG_IGN:
        signal.signal(signal.SIGHUP, signal.SIG_DFL)
    outdir = os.path.abspath(args[0])
    os.makedirs(outdir, exist_ok=True)
    written = write_mutants(outdir)
    print("wrote %d mutants to %s" % (len(written), outdir), file=sys.stderr)
    if len(args) == 3:
        return run_all(written, outdir, int(args[2]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
