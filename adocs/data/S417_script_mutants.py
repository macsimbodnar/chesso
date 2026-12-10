#!/usr/bin/env python3
"""S417: the cuts to tools/gate.sh, tools/ledger.py, the root's
.clang-format-ignore, tests/test_src_starts_no_process.py and the import
order of the adocs/data/ scripts the suite runs, that the tests must be
observed red under, from S417 on, and the run that writes their kill table.

Every earlier row, loaded from S415's script (adocs/data/S415_script_mutants.py,
read and not edited: it is that step's evidence, and it loads S408's, which
reads S405's, S404's, S359's, S350's and S362's the same way), each cut as
S415 writes it. S417 edits no line of the gate, so no anchor has moved.

S417's own, G289 to G308. G289 to G301, the thirteen cuts S415's fast check
left alive (its note N1): each glob class of S408's adocs rule cut down to the
two files case 74 plants in it, so that both are still asked and no other name
is:
  G289 to G298, family D: each of the ten glob classes, in the gate's order,
    asked as the literal names of its two planted files, the first from case
    74's read74 and the second from its second74;
  G299 to G301, family E: one pattern covering both planted files of a class,
    `[ps]*.md` for every .md directly under adocs/, `*[gs].txt` for every
    .txt under adocs/data/, `[St]*.tsv` for every .tsv there.
  The classes are read from the gate's own call and the planted files from
  the test when the cuts are written; a class or a planted file not found
  once, or a family E pattern that does not cover both planted files of its
  class, is a hard error. Case 74's rows by the tree's names, since S417, are
  meant to kill each: the tree holds names in each class beyond the two.
G302 to G308: a cut in one mode and with one flag, a line before
inputs_flagged's `case "$input_tag"` that skips what it names when the gate
runs by ref (`-z "$message_file"`) or under --message (`-n`) and the entry's
tag is `h` (assume-unchanged) or `S` (skip-worktree):
  G302 to G306, family F: one real file the suite reads left unasked in one
    pair. G302 to G304 are S417's fast check's B1 cuts (its K01, K07, K08):
    S219_aa_calibration.log under --message with skip-worktree,
    S122_goldens.txt under --message with skip-worktree, ledger_seed.tsv by
    ref with skip-worktree. G305 and G306 are the step's own, one in each
    pair that check did not cut: S124_aa_20261112.txt under --message with
    assume-unchanged, S240_rating_report.txt by ref with assume-unchanged;
  G307 and G308, family G: that check's K02 and K03, already killed on
    S417's first form: the .cpp class cut down to its two planted files in
    one pair, under --message with skip-worktree and by ref with
    assume-unchanged.
  A named file the index does not track, the anchor not once, or a planted
  .cpp not found once is a hard error. Case 74's row by the tree's names in
  that pair is meant to kill each: `names` by ref with assume-unchanged,
  `names2` under --message with skip-worktree, `names3` by ref with
  skip-worktree, `names4` under --message with assume-unchanged.

How each row runs, what counts and how a run ends: as S415's script says, by
its runner, with the parts tests/CMakeLists.txt registers read from it (since
S417 twenty-one, `names` to `names4` holding case 74's rows by the tree's
names). A gate row runs every part, each alone, and the audit gate test.

Not cut, and why:
  - a cut that still asks every name the tree holds today, in a class or in
    one pair: a list of them beside the two planted files, a pattern that
    happens to cover them, a bound above their count. Case 74's rows take
    their names from the tree, so such a cut passes them; S417 shows three
    passing (its step file) and no row here holds the kind (DEV_MANUAL.md);
  - a cut that tells a planted file from the tree's by its bytes: the rows
    plant names, not contents (DEV_MANUAL.md);
  - two kinds older than S417 that S417's second fast check found passing
    every part, left to S421: a gate skipping a file under adocs/ with both
    flags set, and one skipping a flagged file absent under adocs/data/;
  - the S219 log's `:(literal)` magic, a class of one file, as S415 says;
  - every cut S415's, S408's, S405's, S404's and S400's tables name as not
    cut, for their reasons.

    python3 -I -B adocs/data/S417_script_mutants.py <outdir>            # write them
    python3 -I -B adocs/data/S417_script_mutants.py <outdir> --table    # S415's rows, read
    python3 -I -B adocs/data/S417_script_mutants.py <outdir> --run <jobs> \\
        > adocs/data/S417_script_mutants.txt                             # and run

Run from the root of a clone of the repository whose HEAD is the tree under
test, never of a checkout someone works in, with CLANG_FORMAT_MAJOR set as for
the gate. Every substitution must appear exactly once in its file when it is
applied. `--table` reads every row of S415's table, prints each id with its
columns, and refuses when the rows read are not every row the file holds, id
by id, or when one is not among the cuts written. A run started with SIGINT
or SIGHUP ignored restores each first, as S415's does.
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


def s415_module():
    here = os.path.dirname(os.path.abspath(__file__))
    spec = importlib.util.spec_from_file_location(
        "s415_script_mutants", os.path.join(here, "S415_script_mutants.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


S415_MODULE = s415_module()
S408_MODULE = S415_MODULE.S408_MODULE
S405_MODULE = S415_MODULE.S405_MODULE
S404_MODULE = S415_MODULE.S404_MODULE
S359_MODULE = S415_MODULE.S359_MODULE

GATE_TEST = S415_MODULE.GATE_TEST

# Family D, by class: (number, name).
BOTH_LITERAL = {
    "adocs/*.md": (289, "G289_adocs_md_both_planted"),
    "adocs/plan_todo/*.md": (290, "G290_plan_todo_both_planted"),
    "adocs/plan_current/*.md": (291, "G291_plan_current_both_planted"),
    "adocs/data/*.py": (292, "G292_data_py_both_planted"),
    "adocs/data/*.sh": (293, "G293_data_sh_both_planted"),
    "adocs/data/*.tsv": (294, "G294_data_tsv_both_planted"),
    "adocs/data/*.txt": (295, "G295_data_txt_both_planted"),
    "adocs/data/*.pgn": (296, "G296_data_pgn_both_planted"),
    "adocs/data/*.json": (297, "G297_data_json_both_planted"),
    "adocs/data/*.cpp": (298, "G298_data_cpp_both_planted"),
}
# Family E, by class: (number, name, the class asked as).
ONE_PATTERN = {
    "adocs/*.md": (299, "G299_adocs_md_ps_pattern", "adocs/[ps]*.md"),
    "adocs/data/*.txt": (300, "G300_data_txt_gs_pattern", "adocs/data/*[gs].txt"),
    "adocs/data/*.tsv": (301, "G301_data_tsv_st_pattern", "adocs/data/[St]*.tsv"),
}
# Family F: (name, the file left unasked, mode, tag).
ONE_FILE_PAIR = (
    ("G302_s219_message_sw_unasked", "adocs/data/S219_aa_calibration.log", "message", "S"),
    ("G303_s122_goldens_message_sw_unasked", "adocs/data/S122_goldens.txt", "message", "S"),
    ("G304_ledger_seed_ref_sw_unasked", "adocs/data/ledger_seed.tsv", "ref", "S"),
    ("G305_s124_aa_message_au_unasked", "adocs/data/S124_aa_20261112.txt", "message", "h"),
    ("G306_s240_report_ref_au_unasked", "adocs/data/S240_rating_report.txt", "ref", "h"),
)
# Family G: (name, class, mode, tag).
CLASS_PAIR = (
    ("G307_cpp_message_sw_planted_only", "adocs/data/*.cpp", "message", "S"),
    ("G308_cpp_ref_au_planted_only", "adocs/data/*.cpp", "ref", "h"),
)
# inputs_flagged's switch on the entry's tag; a family F or G line goes first.
TAG_CASE = '    case "$input_tag" in\n      S) input_flag="skip-worktree" ;;\n'


def planted(array):
    """A bash array of case 74's, by its name, from the gate test."""
    text = open(GATE_TEST).read()
    found = re.findall(r"^%s=\((.*?)\)\n" % array, text, re.M | re.S)
    if len(found) != 1:
        raise SystemExit("%s is not once in the gate test" % array)
    return found[0].split()


def replaced(spec, new):
    """The class `spec` asked as the pathspecs `new` in its place."""
    def cut(src):
        old = "':(glob)%s'" % spec
        if src.count(old) != 1:
            raise SystemExit("%s is not once in the gate" % old)
        return [(old, " ".join("'%s'" % item for item in new))]
    return cut


def covers(pattern, path):
    """Whether the glob `pattern` covers `path`, `*` not crossing `/`."""
    return path.count("/") == pattern.count("/") and fnmatch.fnmatchcase(path, pattern)


def in_pair(mode, tag, test):
    """A line before the tag switch skipping the entries `test` names in one
    mode and with one tag."""
    line = '    [[ %s "$message_file" && "$input_tag" == %s && %s ]] && continue\n' % (
        "-n" if mode == "message" else "-z", tag, test)

    def cut(src):
        if src.count(TAG_CASE) != 1:
            raise SystemExit("the tag switch is not once in the gate")
        return [(TAG_CASE, line + TAG_CASE)]
    return cut


def pair_mutants():
    """Families F and G: {name: cut}."""
    cuts = {}
    for name, path, mode, tag in ONE_FILE_PAIR:
        if subprocess.run(["git", "ls-files", "--error-unmatch", "--", path],
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode:
            raise SystemExit("%s is not tracked" % path)
        cuts[name] = in_pair(mode, tag, '"$input_path" == %s' % path)
    first, second = planted("read74"), planted("second74")
    for name, spec, mode, tag in CLASS_PAIR:
        a = S415_MODULE.first_in(spec, first)
        b = S415_MODULE.first_in(spec, second)
        cuts[name] = in_pair(mode, tag, '"$input_path" == %s && "$input_path" != %s && "$input_path" != %s'
                             % (spec, a, b))
    return cuts


def s417_mutants(src):
    """S417's twenty cuts: {name: cut}."""
    classes = S415_MODULE.adocs_classes(src)
    if sorted(classes) != sorted(BOTH_LITERAL):
        raise SystemExit("the gate's glob classes are %s" % classes)
    if not set(ONE_PATTERN) <= set(classes):
        raise SystemExit("a family E class is not in the gate: %s" % sorted(ONE_PATTERN))
    first, second = planted("read74"), planted("second74")
    cuts = {}
    for spec in classes:
        a = S415_MODULE.first_in(spec, first)
        b = S415_MODULE.first_in(spec, second)
        _, name = BOTH_LITERAL[spec]
        cuts[name] = replaced(spec, [":(literal)" + a, ":(literal)" + b])
        if spec in ONE_PATTERN:
            _, name, pattern = ONE_PATTERN[spec]
            if not (covers(pattern, a) and covers(pattern, b)):
                raise SystemExit("%s does not cover both %s and %s" % (pattern, a, b))
            cuts[name] = replaced(spec, [":(glob)" + pattern])
    if len(cuts) != 13:
        raise SystemExit("S417 wrote %d of families D and E, not 13" % len(cuts))
    cuts.update(pair_mutants())
    if len(cuts) != 20:
        raise SystemExit("S417 wrote %d cuts, not 20" % len(cuts))
    return cuts


def gate_mutants(src):
    """S415's set as its script builds it, then S417's: a refusal for a name
    reused. Returns (every gate cut, the names that cut S408's rule)."""
    gate, own415 = S415_MODULE.gate_mutants(src)
    own = s417_mutants(src)
    overlap = sorted(set(gate) & set(own))
    if overlap:
        raise SystemExit("S417 reuses earlier names %s" % overlap)
    gate.update(own)
    return gate, set(own415) | set(own), sorted(own)


def write_mutants(outdir):
    """Every cut written to `outdir`, as S415's script writes them: [(name,
    kind, path)]. An earlier gate cut, S408's, S415's and S417's aside, is
    applied with S408's rule set aside, as S415's script applies it."""
    written = []
    gate_src = open("tools/gate.sh").read()
    gate, rule_cuts, own = gate_mutants(gate_src)
    for target, kind, mutants in (("tools/gate.sh", "gate", gate),
                                  ("tools/ledger.py", "ledger", S359_MODULE.LEDGER),
                                  (S405_MODULE.GUARD_PATH, "guard", S408_MODULE.GUARD)):
        src = open(target).read()
        for name, cut in sorted(mutants.items()):
            aside = kind == "gate" and name not in S408_MODULE.S408 and name not in rule_cuts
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
    return written, own


# S415's table, read whole, by the forms its kinds write (S415's ROW_FORMS).
S415_TABLE = "S415_script_mutants.txt"


def s415_table():
    """({name: (kind, tuple of column sets)}, [every row id the file holds])."""
    here = os.path.dirname(os.path.abspath(__file__))
    rows, ids = {}, []
    with open(os.path.join(here, S415_TABLE)) as handle:
        for line in handle:
            match = re.match(r"^([A-Z]\d+_\w+)\s", line)
            if not match:
                continue
            ids.append(match.group(1))
            for kind, form in S415_MODULE.ROW_FORMS:
                found = re.match(form, line.rstrip("\n"))
                if found and (kind != "gate" or found.group(1)[0] not in "LCPI"):
                    rows[found.group(1)] = (kind, tuple(
                        set(cell.split()) - {"-"} for cell in found.groups()[1:]))
                    break
    return rows, ids


def check_table(written, out):
    """S415's rows read against the rows its file holds and the cuts written:
    the lines printed to `out`, and a refusal when they differ."""
    rows, ids = s415_table()
    names = {name: kind for name, kind, _ in written}
    for name in ids:
        kind, cells = rows.get(name, ("UNREAD", ()))
        print("%-42s %-8s %s" % (name, kind, "  |  ".join(" ".join(sorted(c)) or "-" for c in cells)),
              file=out)
    unread = [name for name in ids if name not in rows]
    unwritten = [name for name in ids if names.get(name) != rows.get(name, (None,))[0]]
    header = re.search(r"^# (\d+) of (\d+) killed", open(os.path.join(
        os.path.dirname(os.path.abspath(__file__)), S415_TABLE)).read(), re.M)
    print("S415's table: %d row lines, %d ids distinct, %d read, header %s of %s; unread %s; "
          "not among the cuts written, or of another kind: %s"
          % (len(ids), len(set(ids)), len(rows), header.group(1), header.group(2),
             unread or "none", unwritten or "none"), file=out)
    if (unread or unwritten or len(set(ids)) != len(ids)
            or len(ids) != int(header.group(2))):
        raise SystemExit("S415's table is not read whole")
    return rows


HEADER = """\
# S417, %(date)s: adocs/data/S417_script_mutants.py's %(total)d cuts at the tree
# %(tree)s, the HEAD of the clone it ran in. The tree that
# completes S417 is meant to differ from it in the contents of this file and
# of the words written after the run that report it -- DEV_MANUAL.md,
# adocs/data/README.md and the step file -- and in nothing else, the paths
# the same; the step file says whether it does. None of the four is run by
# a test of this table, and case 74's rows by the tree's names read the
# names under adocs/, not the contents. %(gates)d to
# tools/gate.sh -- S415's 308, loaded from its file, each cut as S415 writes
# it, and S417's G289 to G308 -- each run against every part of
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
# run of every kind is read as S415's script reads it: a column is the cases,
# or the tests, that printed a FAIL or ERROR line, an assertion, a kill;
# `exit<n>@<where>` or `signal<n>@<where>` a run that ended non-zero with no
# such line, a crash, counted as a kill and apart; `timeout@<where>` a run
# still going after %(ceiling)d s, its tree then killed, not a kill -- <where>
# the part, or audit, ledger, guard or imports. The script's docstring says
# what is cut and which case is meant to kill it. Written whole, %(jobs)d at a
# time in %(minutes)d min, at a one-minute load of %(load_start)s at the start
# and %(load_end)s at the end, from a clone whose HEAD is the tree, by
#
#   CLANG_FORMAT_MAJOR=22 python3 -I -B adocs/data/S417_script_mutants.py <outdir> \\
#       --run %(jobs)d > adocs/data/S417_script_mutants.txt
#
# %(killed)d of %(total)d killed: %(by_assertion)d by an assertion, %(by_crash)d by a crash
# alone; %(timeouts)d runs timed out, %(timeout_rows)d rows with no kill but a timeout.
# S415's %(s415)d rows: %(s415_verdict)s.
#
# Not cut (the docstring says why): a cut that still asks every name the
# tree holds today, as a list, a pattern or a bound; the S219 log's literal
# magic; and every cut S415's, S408's, S405's, S404's and S400's tables name
# as not cut, for their reasons.
"""


def run_all(written, outdir, jobs, earlier):
    """S415's run_all, the header S417's and the earlier table S415's."""
    started = time.time()
    tree = subprocess.check_output(["git", "rev-parse", "HEAD^{tree}"],
                                   universal_newlines=True).strip()
    load_start = S415_MODULE.load()
    parts = S415_MODULE.registered_parts()
    ledgers = [entry for entry in written if entry[1] == "ledger"]
    trees = S359_MODULE.make_trees(outdir, min(jobs, len(ledgers))) if ledgers else None
    results = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=jobs) as pool:
        futures = {}
        for name, kind, path in written:
            if kind == "gate":
                futures[pool.submit(S415_MODULE.gate_row, path, parts)] = (name, kind)
            elif kind == "root":
                futures[pool.submit(S415_MODULE.root_row, name, outdir)] = (name, kind)
            elif kind == "guard":
                futures[pool.submit(S415_MODULE.guard_row, path)] = (name, kind)
            elif kind == "imports":
                futures[pool.submit(S415_MODULE.import_row, name, outdir)] = (name, kind)
            else:
                futures[pool.submit(S415_MODULE.ledger_row, path, trees)] = (name, kind)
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
        state = S415_MODULE.verdict(cells)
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
        "nparts": len(parts), "parts": " ".join(parts), "ceiling": S415_MODULE.CEILING,
        "roots": len(S404_MODULE.ROOT), "guards": len(S408_MODULE.GUARD),
        "imports": len(S408_MODULE.IMPORTS),
        "minutes": round((time.time() - started) / 60.0), "killed": killed,
        "by_assertion": counts["killed"], "by_crash": counts["crash"],
        "timeouts": timeouts, "timeout_rows": counts["TIMEOUT"],
        "load_start": load_start, "load_end": S415_MODULE.load(),
        "s415": len(earlier),
        "s415_verdict": ("each red on every case and test S415's table names"
                         if not short else "short of S415's table: %s" % ", ".join(short)),
    }, end="")
    print("\n".join(lines))
    return 0 if killed == len(written) and not short and not timeouts else 1


def main():
    args = sys.argv[1:]
    if not (len(args) == 1 or (len(args) == 2 and args[1] == "--table") or (
            len(args) == 3 and args[1] == "--run" and args[2].isdigit() and int(args[2]) >= 1)):
        print("usage: S417_script_mutants.py <outdir> [--table | --run <jobs>]",
              file=sys.stderr)
        return 2
    # As S415's: a handler of Python's, unlike SIG_IGN, is reset to the
    # default by each test's exec, so the INT cases 64 and 72 send reaches the
    # gate; SIGHUP, which case 72 sends too, goes back to the default outright.
    if signal.getsignal(signal.SIGINT) is signal.SIG_IGN:
        signal.signal(signal.SIGINT, signal.default_int_handler)
    if signal.getsignal(signal.SIGHUP) is signal.SIG_IGN:
        signal.signal(signal.SIGHUP, signal.SIG_DFL)
    outdir = os.path.abspath(args[0])
    os.makedirs(outdir, exist_ok=True)
    written, own = write_mutants(outdir)
    print("wrote %d mutants to %s, S417's %s" % (len(written), outdir, " ".join(own)),
          file=sys.stderr)
    if len(args) == 2:
        check_table(written, sys.stdout)
        print("registered parts: %s" % " ".join(S415_MODULE.registered_parts()))
        return 0
    if len(args) == 3:
        earlier = check_table(written, sys.stderr)
        return run_all(written, outdir, int(args[2]), earlier)
    return 0


if __name__ == "__main__":
    sys.exit(main())
