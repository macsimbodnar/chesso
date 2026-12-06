#!/usr/bin/env python3
"""S405: the cuts to tools/gate.sh and tools/ledger.py, and to the root's
.clang-format-ignore, that S405's tests must be observed red under, from S405
on, and the run that writes their kill table.

tools/gate.sh, against tests/test_gate_script.sh (every part) and
tests/test_audit_gate_script.sh: S404's 254 (adocs/data/S404_script_mutants.py,
read and not edited: it is that step's evidence, and it reads S400's, S359's,
S350's and S362's the same way), every anchor where S404 left it. S405 adds
its lines beside S400's and S404's without moving any: the exit trap keeps
its first two lines, the kill of a recorded group and the `if ((marked` that
G128 cuts between, and its signal branch is a branch of its own inside that
`if`; the log's link check sits between the spelling check and the
existence checks, which keep their text.

S405's own, G235 to G257, cut every line S405 added to the gate and the two
clock rules S400's rows missed:
  the log that is a link (G235 to G243, G257): the check dropped, each mode's
    reading dropped, the mode compared, the path's equality dropped, the
    holder's words, the check moved after the existence checks, the refusal
    turned into a warning, the two modes' readings swapped (case 71);
  the signals (G244 to G251, G254 to G256): each trap dropped, the name and
    the status of each, the marker's words, the shell not killed by the
    signal after the marker, the trap left on the signal before that kill,
    the name left unset, the marker's branch and the kill's never taken
    (case 72);
  the probe's clock (G252 and G253): the start cached at the gate's first
    probe, and the deadline doubled (case 73).
And S400's G128, the trap's kill gone, held by case 64 at any load since
S405's edit to it: its gate's deadline is 30 s, past any wait before the INT,
and a run its deadline ended is a failure by name; read 10 of 10 by hand
under load in S405's checks, not only at this table's.

The root's .clang-format-ignore, S404's C01 to C04, each in a clone of this
repository at HEAD against the gate test's `inputs` part, as S404 runs them;
and tools/ledger.py, S359's 30, each in a clone against tests/test_ledger.py
and the gate test's `standing` part. S405 touches neither.

tests/test_src_starts_no_process.py, the guard on the premise S405's
decision on a probed binary's children rests on (chesso starts no process),
P01 to P33, each run against this tree: P01 to P19 each name dropped from the
list; P20 to P33 the reading -- the word, member and arrow guards, the blank
before `(`, each kind of comment and literal no longer blanked, the digit
separator read as a quote, a header suffix, untracked files read, the line
number, the blanking dropped whole. Killed when the guard exits non-zero; the
column names its tests that failed, by number.

Not cut, and why:
  - the guard's assertion on this tree, and its count of sources: this tree
    starts no process, so either cut passes here; the guard red on a tracked
    `fork()` planted in a clone of the tree is shown by hand (S405's checks).
  - the guard's sandbox adding its copies to its index: the planted files are
    added either way, and the copies hold no call.
  - the signal marker printed only while no other has been (`marked == 0`):
    reached only by a signal landing after fail() has spoken and before the
    shell exits, which no case can time.
  - the status a stopped gate falls back to when the shell outlives the kill
    it sends itself (`exit $status` after it): reached only where the signal
    is ignored, and an ignored signal is never trapped.
  - the first `read -t` of the probe doubled: it reads the line `sh` prints
    before it starts the binary, at once, so its own deadline is never met.

Shell-script mutants, outside `tools/mutation_check.py`'s registry for the
reason S362's docstring gives; nothing is built.

    python3 adocs/data/S405_script_mutants.py <outdir>            # write them
    python3 adocs/data/S405_script_mutants.py <outdir> --run <jobs> \\
        > adocs/data/S405_script_mutants.txt                       # and run

Run from the repository root, with CLANG_FORMAT_MAJOR set as for the gate.
Every substitution must appear exactly once in its file when it is applied,
so a cut whose anchor has moved is a hard error rather than a silently
skipped mutant. Each S405 entry names the case meant to kill it. `--run` also
holds every row of S404's table to the cases and tests that table names.
A run started with SIGINT ignored -- a background command of a script without
job control -- or SIGHUP ignored, as `nohup` leaves it, restores each first:
every test would inherit it ignored, the gate cannot trap a signal ignored at
entry, and cases 64 and 72 would read red on every cut, as S405's first table,
started so, did.
"""

import concurrent.futures
import importlib.util
import os
import re
import shutil
import signal
import sys
import time


def s404_module():
    here = os.path.dirname(os.path.abspath(__file__))
    spec = importlib.util.spec_from_file_location(
        "s404_script_mutants", os.path.join(here, "S404_script_mutants.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


S404_MODULE = s404_module()
S359_MODULE = S404_MODULE.S359_MODULE

LINK_ENTRY_MESSAGE = '    log_entry="$(git ls-files -s -- "$log_path")"\n'
LINK_ENTRY_REF = '    log_entry="$(git ls-tree "$ref" -- "$log_path")"\n'
LINK_CHECK = ("  [[ \"${log_entry%% *}\" != 120000 || \"${log_entry#*$'\\t'}\" != \"$log_path\" ]]"
              " \\\n")
LINK_FAIL = ("    || fail \"the 'Log |' line names [$log_path], which $src_holder holds as a"
             " symbolic link, not a file; commit the log itself at that path\"\n")
EXISTS = ('  if [[ -n "$message_file" ]]; then\n'
          '    [[ -f "$log_path" ]] \\\n')
TRAP_INT = "trap 'stopped_by=INT; exit 130' INT\n"
TRAP_TERM = "trap 'stopped_by=TERM; exit 143' TERM\n"
TRAP_HUP = "trap 'stopped_by=HUP; exit 129' HUP\n"
STOPPED_MARKER = '          echo "GATE-FAILED: stopped by SIG$stopped_by, exit $status" >&2\n'
RERAISE = '        kill -"$stopped_by" $$\n'
UNTRAP = '        trap - EXIT "$stopped_by"\n'
STOPPED_INIT = 'stopped_by=""\n'
MARKER_BRANCH = ('        if [[ -n "$stopped_by" ]]; then\n'
                 '          echo "GATE-FAILED: stopped by')
KILL_BRANCH = '      fi\n      if [[ -n "$stopped_by" ]]; then\n'
LINK_MODES = '  if [[ -n "$message_file" ]]; then\n' + LINK_ENTRY_MESSAGE
STARTED = '  started=$SECONDS\n'
LEFT = '    left=$((probe_deadline - (SECONDS - started)))\n'


def link_block(src):
    """The link check whole: from the `if` that reads the entry to its
    refusal."""
    start = src.index('  if [[ -n "$message_file" ]]; then\n' + LINK_ENTRY_MESSAGE)
    end = src.index(LINK_FAIL) + len(LINK_FAIL)
    return src[start:end]


def link_after_the_existence_checks(src):
    """The check moved below the two modes' existence questions, so a
    dangling link is no file under --message, as before S405."""
    block = link_block(src)
    reads = "  log_read()\n"
    return [(block, ""), (reads, block + reads)]


S405 = {
    # The log that is a link.
    # every link passes as before S405 (71, every link row both ways)
    "G235_link_unchecked": (LINK_CHECK, "  true \\\n"),
    # by ref the tree's entry not read, so the link's blob is read as a log
    # (71, both link rows by ref)
    "G236_link_ref_unread": (LINK_ENTRY_REF, '    log_entry=""\n'),
    # under --message the index's entry not read, so the link is followed (71,
    # both link rows under --message)
    "G237_link_message_unread": (LINK_ENTRY_MESSAGE, '    log_entry=""\n'),
    # under --message HEAD's entry read, not the index's, so a link staged and
    # not committed passes (71, both link rows under --message)
    "G238_link_message_reads_head": (
        LINK_ENTRY_MESSAGE, '    log_entry="$(git ls-tree HEAD -- "$log_path")"\n'),
    # a regular file's mode refused and a link's passed (71; every block case)
    "G239_link_mode_wrong": (LINK_CHECK, LINK_CHECK.replace("120000", "100644")),
    # the entry's path not asked, so a directory whose first entry is a link
    # is refused as a link under --message (71, the directory)
    "G240_link_path_unasked": (
        LINK_CHECK, "  [[ \"${log_entry%% *}\" != 120000 ]] \\\n"),
    # by ref, message mode's holder (71, both link rows by ref: the words)
    "G241_link_ref_named_as_the_staged_tree": (
        LINK_FAIL, LINK_FAIL.replace("which $src_holder holds", "which the staged tree holds")),
    # the check after the existence questions (71, the dangling link under
    # --message: no file)
    "G242_link_after_the_existence_checks": link_after_the_existence_checks,
    # said, not refused (71, every link row: the block read on)
    "G243_link_warned": (LINK_FAIL, LINK_FAIL.replace("    || fail ", "    || echo ")),
    # the two modes' readings swapped: --message reads <ref>'s tree, HEAD,
    # where a staged link is not yet (71, both link rows under --message)
    "G257_link_modes_swapped": (
        LINK_MODES, LINK_MODES.replace('[[ -n "$message_file" ]]', '[[ -z "$message_file" ]]')),
    # The signals.
    # INT not trapped, as before S405 (72 INT: `exited 0`)
    "G244_int_untrapped": (TRAP_INT, ""),
    # TERM not trapped (72 TERM, both rows)
    "G245_term_untrapped": (TRAP_TERM, ""),
    # HUP not trapped (72 HUP)
    "G246_hup_untrapped": (TRAP_HUP, ""),
    # INT named as TERM (72 INT: the marker's words)
    "G247_int_named_term": (TRAP_INT, TRAP_INT.replace("stopped_by=INT", "stopped_by=TERM")),
    # TERM's status as INT's (72 TERM: the marker's status)
    "G248_term_status_wrong": (TRAP_TERM, TRAP_TERM.replace("exit 143", "exit 130")),
    # the marker as before S405, no signal named (72 every row)
    "G249_marker_unnamed": (STOPPED_MARKER, '          echo "GATE-FAILED: exited $status" >&2\n'),
    # the shell exits 128 + n and does not die of the signal, so a script
    # that ran it goes on after a Ctrl-C (72 INT: the caller's line)
    "G250_not_killed_by_the_signal": (RERAISE, ""),
    # the trap left on the signal the shell sends itself, so the trap runs
    # again inside the exit trap (72 every row: one marker, the status)
    "G251_trap_kept_for_the_kill": (UNTRAP, '        trap - EXIT\n'),
    # the name left unset, which the exit trap reads under `set -u` on every
    # way out (every case that runs a gate: a green gate exits 1)
    "G254_stopped_by_unset": (STOPPED_INIT, ""),
    # the marker's branch never taken, so a stopped gate prints `exited
    # <status>` as before S405 (72 every row: the marker's words)
    "G255_marker_branch_never_taken": (
        MARKER_BRANCH, MARKER_BRANCH.replace('[[ -n "$stopped_by" ]]', "false")),
    # the kill's branch never taken, so the gate exits 128 + n and does not
    # die of the signal (72 INT: the caller's line)
    "G256_kill_branch_never_taken": (
        KILL_BRANCH, KILL_BRANCH.replace('[[ -n "$stopped_by" ]]', "false")),
    # The probe's clock.
    # the start cached at the gate's first probe, so the parent's bench after
    # a fresh build counts from the bench's start (73, the fresh parent)
    "G252_start_cached_at_the_first_probe": (
        STARTED, '  started=${probe_started:=$SECONDS}\n'),
    # the deadline doubled, which case 60's 10 s allowance admits (73, the
    # binary answering 5 s into its bench)
    "G253_deadline_doubled": (
        LEFT, '    left=$((2 * probe_deadline - (SECONDS - started)))\n'),
}


GUARD_PATH = "tests/test_src_starts_no_process.py"
GUARD_NAMES = ("fork", "vfork", "execl", "execlp", "execle", "execv", "execvp", "execvpe",
               "execve", "fexecve", "execveat", "posix_spawn", "posix_spawnp", "popen",
               "system", "setsid", "daemon", "clone", "clone3")


def name_dropped(name):
    """The guard's list without `name`, the rest in their order."""
    def cut(src):
        start = src.index("NAMES = (")
        end = src.index(")\n", start) + 2
        block = src[start:end]
        listed = re.findall(r'"(\w+)"', block)
        if tuple(listed) != GUARD_NAMES:
            raise SystemExit("the guard's NAMES are %s, not the cuts' list" % listed)
        kept = ", ".join('"%s"' % other for other in listed if other != name)
        return [(block, "NAMES = (%s)\n" % kept)]
    return cut


def guard_line(src, start):
    """The one line of the guard whose text, indent stripped, begins with
    `start`, its newline kept; a refusal unless exactly one does."""
    lines = [line for line in src.splitlines(True) if line.lstrip().startswith(start)]
    if len(lines) != 1:
        raise SystemExit("%d lines of the guard begin with %r, not one" % (len(lines), start))
    return lines[0]


def on_line(start, old, new):
    """`old` replaced by `new` on the guard's line that begins with `start`."""
    def cut(src):
        line = guard_line(src, start)
        if line.count(old) != 1:
            raise SystemExit("%r is not once on the guard's line %r" % (old, line))
        return [(line, line.replace(old, new))]
    return cut


def alternative_never_taken(start):
    """One alternative of LITERAL turned into `(?!)`, which never matches, the
    line's closing text kept, so the pattern still compiles."""
    def cut(src):
        line = guard_line(src, start)
        indent = line[:len(line) - len(line.lstrip())]
        close = ", re.S)" if line.rstrip().endswith(", re.S)") else ""
        lead = 'LITERAL = re.compile(r"' if start.startswith("LITERAL") else 'r"|'
        return [(line, indent + lead + '(?!)"' + close + "\n")]
    return cut


CALL_LINE = "CALL = re.compile("
GUARD = {"P%02d_%s_dropped" % (number, name): name_dropped(name)
         for number, name in enumerate(GUARD_NAMES, 1)}
GUARD.update({
    # `my_fork(` read as `fork(` (test 3)
    "P20_word_guard_dropped": on_line(CALL_LINE, "(?<![\\w.])", "(?<![.])"),
    # `obj.system(` read as `system(` (test 3)
    "P21_member_guard_dropped": on_line(CALL_LINE, "(?<![\\w.])", "(?<![\\w])"),
    # `p->fork(` read as `fork(` (test 3)
    "P22_arrow_guard_dropped": on_line(CALL_LINE, "(?<!->)", ""),
    # `::fork ()` and `vfork`, a line break, `()` missed (test 2)
    "P23_blank_before_paren_refused": on_line(CALL_LINE, ")\\s*\\(", ")\\("),
    # a `//` comment read as code (test 3)
    "P24_line_comments_read": alternative_never_taken('LITERAL = re.compile(r"//'),
    # a block comment read as code (test 3)
    "P25_block_comments_read": alternative_never_taken('r"|/\\*'),
    # a raw string read as plain ones, a quote in its body exposing a call
    # (test 3)
    "P26_raw_strings_read": alternative_never_taken('r"|(?<!\\w)(?:u8'),
    # a string read as code (test 3)
    "P27_strings_read": alternative_never_taken('r"|\\"('),
    # a character literal read as code, the quote it holds opening a string
    # that exposes a call (test 3)
    "P28_char_literals_read": alternative_never_taken("r\"|(?<!\\w)'"),
    # a digit separator read as a quote, hiding the code up to the next one
    # (test 2)
    "P29_digit_separator_read_as_a_quote": on_line("r\"|(?<!\\w)'", "(?<!\\w)", ""),
    # headers not read (test 1)
    "P30_headers_unread": on_line("SUFFIXES = (", '".hpp", ', ""),
    # untracked files read too (test 4)
    "P31_untracked_read": on_line("listed = git(", '"-z", "--", "src/"',
                                  '"-z", "--cached", "--others", "--", "src/"'),
    # the line number one short (tests 1 and 2)
    "P32_line_one_short": on_line("return tuple((code.count(", ") + 1, match.group(1))",
                                  "), match.group(1))"),
    # nothing blanked (test 3)
    "P33_nothing_blanked": on_line("return LITERAL.sub(",
                                   'LITERAL.sub(lambda match: re.sub(r"[^\\n]", " ", match.group(0)), text)',
                                   "text"),
})


def guard_row(path):
    """The cut guard run against this tree: the numbers of its tests that
    failed or erred."""
    code, out = S359_MODULE.run([sys.executable, path, os.getcwd()], ".")
    return (S359_MODULE.red(code, sorted({int(n) for n in re.findall(
        r"^(?:FAIL|ERROR): test_(\d+)_", out, re.M)})),)


def gate_mutants():
    """S404's set as its own script builds it, then S405's: a refusal for a
    name reused."""
    gate = S404_MODULE.gate_mutants()
    overlap = sorted(set(gate) & set(S405))
    if overlap:
        raise SystemExit("S405 reuses earlier names %s" % overlap)
    gate.update(S405)
    return gate


def write_mutants(outdir):
    """Every cut written to `outdir`, gate.sh's as <name>.sh and ledger.py's
    as <name>.py: [(name, kind, path)], or a refusal for an anchor that is not
    found exactly once when it is applied."""
    written = []
    for target, kind, mutants in (("tools/gate.sh", "gate", gate_mutants()),
                                  ("tools/ledger.py", "ledger", S359_MODULE.LEDGER),
                                  (GUARD_PATH, "guard", GUARD)):
        src = open(target).read()
        for name, cut in sorted(mutants.items()):
            text = src
            for old, new in S404_MODULE.substitutions(cut, src):
                found = text.count(old)
                if found != 1:
                    raise SystemExit("anchor for %s appears %d times in %s, not once"
                                     % (name, found, target))
                text = text.replace(old, new)
            path = os.path.abspath(os.path.join(
                outdir, name + (".sh" if kind == "gate" else ".py")))
            if text == src:
                raise SystemExit("the cut %s changes nothing in %s" % (name, target))
            with open(path, "w") as handle:
                handle.write(text)
            written.append((name, kind, path))
    for name in sorted(S404_MODULE.ROOT):
        written.append((name, "root", None))
    return written


def s404_table():
    """{name: tuple of column sets} from S404_script_mutants.txt: two for a
    gate or ledger row, one for a root row."""
    here = os.path.dirname(os.path.abspath(__file__))
    rows = {}
    with open(os.path.join(here, "S404_script_mutants.txt")) as handle:
        for line in handle:
            match = (re.match(r"^([A-Z]\d+_\w+)\s+killed\s+test_gate_script: (.*?)"
                              r"\s+test_audit_gate_script: (.*)$", line)
                     or re.match(r"^(L\d+_\w+)\s+killed\s+test_ledger: (.*?)"
                                 r"\s+test_gate_script standing: (.*)$", line))
            if match:
                rows[match.group(1)] = tuple(
                    set(cell.split()) - {"-"} for cell in match.group(2, 3))
                continue
            match = re.match(r"^(C\d+_\w+)\s+killed\s+test_gate_script inputs: (.*)$", line)
            if match:
                rows[match.group(1)] = (set(match.group(2).split()) - {"-"},)
    return rows


HEADER = """\
# S405, %(date)s: adocs/data/S405_script_mutants.py's %(total)d cuts at the tree
# that completed S405. %(gates)d to tools/gate.sh -- S404's 254, loaded from its
# file with every anchor where S404 left it, and S405's G235 to G257 -- each run
# against tests/test_gate_script.sh, every part, and
# tests/test_audit_gate_script.sh; %(roots)d to the root's .clang-format-ignore,
# S404's, each in a clone against the gate test's `inputs` part; %(ledgers)d to
# tools/ledger.py, S359's, each run in a clone against tests/test_ledger.py and
# test_gate_script.sh's `standing` part; %(guards)d to
# tests/test_src_starts_no_process.py, S405's P01 to P33, each run against this
# tree. A mutant is killed when a test it runs
# against prints a FAIL or ERROR line or exits non-zero; the columns are the
# cases, or the tests, that did. The script's docstring and each entry say
# what is cut and which case is meant to kill it. Written whole, %(jobs)d at a
# time in %(minutes)d min, at a one-minute load of %(load_start)s at the start
# and %(load_end)s at the end, by
#
#   CLANG_FORMAT_MAJOR=22 python3 adocs/data/S405_script_mutants.py <outdir> \\
#       --run %(jobs)d > adocs/data/S405_script_mutants.txt
#
# %(killed)d of %(total)d killed. S404's %(s404)d rows: %(s404_verdict)s.
#
# Not cut (the docstring says why): the signal marker's `marked == 0`, the
# status after the shell's kill of itself, the probe's first read doubled; the
# guard's assertion on this tree, its count of sources and its sandbox's index;
# and every cut S404's and S400's tables name as not cut, for their reasons.
#
# S400's G128, the trap's kill gone, no longer depends on load: case 64 runs
# its gate with a 30 s deadline, so the INT lands first, and fails by name
# when a deadline ended the run (S405's amendment (8)).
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
                futures[pool.submit(guard_row, path)] = (name, kind)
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
    lines, killed = [], 0
    for name, kind, _ in sorted(written, key=lambda entry: S359_MODULE.order(entry[0])):
        if kind in ("root", "guard"):
            first, = results[(name, kind)]
            alive = first == "-"
            killed += not alive
            lines.append("%-42s %-9s %s: %s"
                         % (name, "SURVIVED" if alive else "killed",
                            "test_gate_script inputs" if kind == "root"
                            else "test_src_starts_no_process", first))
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
    table = s404_table()
    short = []
    for name, cells in sorted(table.items()):
        kind = {"G": "gate", "L": "ledger", "C": "root"}.get(name[0], "gate")
        now = tuple(set(cell.split()) for cell in results[(name, kind)])
        if any(not then <= cell for then, cell in zip(cells, now)):
            short.append(name)
    print(HEADER % {
        "date": time.strftime("%Y-%m-%d %H:%M"), "total": len(written),
        "gates": len(gates), "ledgers": len(ledgers), "jobs": jobs,
        "roots": len(S404_MODULE.ROOT), "guards": len(GUARD),
        "minutes": round((time.time() - started) / 60.0), "killed": killed,
        "load_start": load_start, "load_end": load(),
        "s404": len(table),
        "s404_verdict": ("each red on every case and test S404's table names"
                         if not short else "short of S404's table: %s" % ", ".join(short)),
    }, end="")
    print("\n".join(lines))
    return 0 if killed == len(written) and not short else 1


def main():
    args = sys.argv[1:]
    if len(args) not in (1, 3) or (len(args) == 3 and (
            args[1] != "--run" or not args[2].isdigit() or int(args[2]) < 1)):
        print("usage: S405_script_mutants.py <outdir> [--run <jobs>]",
              file=sys.stderr)
        return 2
    # A handler of Python's, unlike SIG_IGN, is reset to the default by each
    # test's exec, so the INT cases 64 and 72 send reaches the gate; SIGHUP,
    # which case 72 sends too, goes back to the default outright.
    if signal.getsignal(signal.SIGINT) is signal.SIG_IGN:
        signal.signal(signal.SIGINT, signal.default_int_handler)
    if signal.getsignal(signal.SIGHUP) is signal.SIG_IGN:
        signal.signal(signal.SIGHUP, signal.SIG_DFL)
    outdir = args[0]
    os.makedirs(outdir, exist_ok=True)
    written = write_mutants(outdir)
    print("wrote %d mutants to %s" % (len(written), outdir), file=sys.stderr)
    if len(args) == 3:
        return run_all(written, outdir, int(args[2]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
