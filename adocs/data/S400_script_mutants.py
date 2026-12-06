#!/usr/bin/env python3
"""S400: the cuts to tools/gate.sh and tools/ledger.py that S400's tests must
be observed red under, from S400 on, and the run that writes their kill table.

tools/gate.sh, against tests/test_gate_script.sh (every part) and
tests/test_audit_gate_script.sh: S359's 102 (adocs/data/S359_script_mutants.py,
read and not edited: it is that step's evidence, and it reads S350's and
S362's the same way), every anchor where S359 left it but two. G38 and G39 cut
the untracked check S350 wrote by ref, which S400 moved out of the by-ref block
to ask in both modes, without `--exclude-standard`; they are re-cut here at
its new lines under the same names, as S350 re-cut S362's G13: G38 the check
not made, G39 every untracked file refused, not only src/'s.

S400's own, G103 to G136, cut the four rules S400 added:
  the tree under src/ (G103 to G119): an untracked or ignored file in either
    mode, and a path an index flag hides, each refusal and each part of the
    reading (cases 57 to 59);
  the deadline (G120 to G132): every run of a binary in its own process
    group, killed with it at the deadline or at an output cut short, by the
    trap on any other way out, and the production value (cases 60, 61, 63
    and 64);
  the log's spelling (G133 to G136): each of the three spellings and the
    refusal (case 62);
  and G137 to G142, the fast check's six surviving cuts (its R03, R10, R07,
    R16, R17 and R29), cut here in this file's own form and killed by the
    rows S400's second round added to cases 58, 59, 60 and 62.
G103 and G104 are the two cuts S350's table names as surviving it, an
ignored file passed (`--exclude-standard` back) and the check narrowed to
`*.cpp`: what that check covers was left to S400.

tools/ledger.py: S359's 30 (L01 to L32), unchanged, each run in a clone
against tests/test_ledger.py and the gate test's `standing` part, as S359's
script runs them; S400 does not touch ledger.py.

Not cut, and why:
  - the guard on the group id read back from `sh` (empty, not a number, 0 or
    1): `sh` prints its own PID before anything else, so no case can reach
    it; it is there because `kill -- -1` is every process this user owns.
  - the probe's first `read -t`, and the tag on the line it reads: the same
    line, printed by `sh` before it starts the binary.
  - `probe_pgid=""` after a run that ended: the trap's kill of a group that
    has already ended finds nothing.
  - the drain of the reading subshell after a kill: the subshell exits on
    its own once its job is dead, a moment later, with or without it.

Shell-script mutants, outside `tools/mutation_check.py`'s registry for the
reason S362's docstring gives; nothing is built.

    python3 adocs/data/S400_script_mutants.py <outdir>            # write them
    python3 adocs/data/S400_script_mutants.py <outdir> --run <jobs> \\
        > adocs/data/S400_script_mutants.txt                       # and run

Run from the repository root. Every substitution must appear exactly once in
its file, so a cut whose anchor has moved is a hard error rather than a
silently skipped mutant. Each S400 entry names the case meant to kill it.
`--run` also holds every row of S359's table, S350's 57 among them, to the
cases and tests that table names.
"""

import concurrent.futures
import importlib.util
import os
import re
import shutil
import sys
import time


def s359_module():
    here = os.path.dirname(os.path.abspath(__file__))
    spec = importlib.util.spec_from_file_location(
        "s359_script_mutants", os.path.join(here, "S359_script_mutants.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


S359_MODULE = s359_module()

STRAYS = 'strays="$(git ls-files --others --directory --no-empty-directory -- src/)"'
STRAYS_CHECK = '[[ -z "$strays" ]] \\\n'
HIDDEN_CHECK = '[[ -z "$hidden" ]] \\\n'
FLAGGED = 'done < <(git ls-files -z -s -v -- src/)\n'
ABSENT = '  if [[ ! -f "$path" ]]; then\n'
HASHED = '  elif [[ "$(git hash-object -- "$path")" != "$blob" ]]; then\n'
PROBE_KILL = ('    [[ -z "$probe_pgid" ]] || kill -KILL -- "-$probe_pgid" 2> /dev/null'
              ' || true\n    probe_pgid=""\n')
TRAP_KILL = ('      [[ -z "$probe_pgid" ]] || kill -KILL -- "-$probe_pgid" 2> /dev/null'
             ' || true\n      if ((marked')
LEFT = '    left=$((probe_deadline - (SECONDS - started)))\n'
READ_LEFT = '    if ((left > 0)) && IFS= read -r -t "$left" line <&3; then\n'
CUT_SHORT = '      break\n    fi\n  done\n'
ON_TIME = '    if ((SECONDS - started >= probe_deadline)); then\n'
UCI = ('    probe_of "$parent_binary" uci\n'
       '    parent_id="$(printf \'%s\' "$probe_out" | sed -n \'s/^id name //p\''
       ' | head -n 1 || true)"\n')
BENCH = ('  probe_of "$1" bench\n'
         '  bench_total="$(printf \'%s\' "$probe_out" | grep -E "$line_re" | tail -1'
         ' | cut -d\' \' -f1 || true)"\n')
SPELT = "  re_log_unspelt='/[.][.]?/|//'\n"
SPELT_CHECK = '  ! [[ "$log_path" =~ $re_log_unspelt ]] \\\n'

# S350's two, at the lines S400 moved them to.
REANCHORED = {
    # (1) untracked sources not asked about (case 39 untracked; 57, 58)
    "G38_untracked_src_unchecked": (STRAYS_CHECK, 'true \\\n'),
    # (1) any untracked file refused, not only what the glob compiles (case 39
    # elsewhere; every sandbox, which leaves gate.sh and its stubs untracked)
    "G39_untracked_anywhere": (
        STRAYS, STRAYS.replace(" -- src/)", ")")),
}

S400 = {
    # (b) an ignored file passed, S350's `--exclude-standard` back (case 58,
    # ref and message)
    "G103_ignored_passes": (
        STRAYS, STRAYS.replace("--others", "--others --exclude-standard")),
    # (b) only `*.cpp` asked about (case 58, the directory holding q.o)
    "G104_only_cpp_asked": (STRAYS, STRAYS.replace("-- src/)", "-- 'src/*.cpp')")),
    # a wholly untracked directory named file by file (case 58, the directory
    # named once)
    "G105_directory_file_by_file": (
        STRAYS, STRAYS.replace(" --directory --no-empty-directory", "")),
    # an empty directory refused (case 58, the empty directory passes)
    "G106_empty_directory_refused": (
        STRAYS, STRAYS.replace(" --no-empty-directory", "")),
    # (a) the untracked check by ref only, as S350 left it (case 57; 58
    # message)
    "G107_untracked_by_ref_only": (
        STRAYS_CHECK, '[[ -z "$strays" || -n "$message_file" ]] \\\n'),
    # (a) message mode names the ref's holder and remedy (case 57's words)
    "G108_message_named_as_a_ref": (
        '  src_holder="the staged tree"\n', '  src_holder="$ref"\n'),
    # (c) the flags not asked about (case 59, every refused row)
    "G109_hidden_unchecked": (HIDDEN_CHECK, 'true \\\n'),
    # (c) skip-worktree alone passed (case 59, b.cpp absent and edited)
    "G110_skip_worktree_passes": ('    S) flag="skip-worktree" ;;\n', ''),
    # (c) both flags passed (case 59, both flags)
    "G111_both_flags_pass": ('    s) flag="skip-worktree, assume-unchanged" ;;\n', ''),
    # (c) assume-unchanged alone passed (case 59, a.cpp edited, the link)
    "G112_assume_unchanged_passes": ('    h) flag="assume-unchanged" ;;\n', ''),
    # (c) both flags named as one (case 59, both flags, its words)
    "G113_both_named_as_one": (
        '    s) flag="skip-worktree, assume-unchanged" ;;\n',
        '    s) flag="skip-worktree" ;;\n'),
    # (c) an absent file read as missing its blob, the reason wrong (case 59,
    # b.cpp absent)
    "G114_absent_not_said": (ABSENT, '  if false; then\n'),
    # (c) a flagged file not read (case 59, every edited row and the link)
    "G115_flagged_not_read": (HASHED, '  elif false; then\n'),
    # (c) a flagged file refused whatever it holds (case 59, a.cpp untouched)
    "G116_flagged_always_refused": (HASHED, '  elif true; then\n'),
    # (c) compared with the mode, not the blob (case 59, a.cpp untouched)
    "G117_blob_misread": ('  meta="${meta#* * }"\n', '  meta="${meta#* }"\n'),
    # (c) flags asked about outside src/ as well (case 59, docs/notes.md)
    "G118_flags_everywhere": (FLAGGED, 'done < <(git ls-files -z -s -v)\n'),
    # (c) a flagged link passed unread (case 59, the link)
    "G119_link_passes": (
        HASHED,
        '  elif [[ -L "$path" ]]; then :\n' + HASHED),
    # (d) the bench run as before S400, with no deadline (case 60 bench; 61;
    # 64)
    "G120_bench_unbounded": (
        BENCH,
        '  bench_total="$(printf \'bench\\nquit\\n\' | "$1" | grep -E "$line_re"'
        ' | tail -1 | cut -d\' \' -f1 || true)"\n'),
    # (d) a cached parent's `uci` asked as before S400 (case 60 uci)
    "G121_uci_unbounded": (
        UCI,
        '    parent_id="$(printf \'uci\\nquit\\n\' | "$parent_binary" | sed -n'
        ' \'s/^id name //p\' | head -n 1 || true)"\n'),
    # (d) no deadline on the output (case 60, every row's time)
    "G122_output_unbounded": (
        READ_LEFT, '    if IFS= read -r line <&3; then\n'),
    # (d) the deadline written as 60 in the probe, not read from the constant
    # the sandboxes set to 3 (case 60, every row's time)
    "G123_deadline_not_the_constant": (
        LEFT, '    left=$((60 - (SECONDS - started)))\n'),
    # (d) the production deadline moved: every case but one runs the sandbox's
    # 3 s, so only the golden sees it (case 63)
    "G124_production_deadline_moved": (
        'probe_deadline=60\n', 'probe_deadline=59\n'),
    # (d) the hung group not killed (case 60, every row's process table)
    "G125_hang_not_killed": (PROBE_KILL, '    probe_pgid=""\n'),
    # (d) only `sh` killed, not its group (case 60, the stub and its sleep)
    "G126_shell_killed_alone": (
        PROBE_KILL, PROBE_KILL.replace('"-$probe_pgid"', '"$probe_pgid"')),
    # (d) the binary run in the gate's own group, which a group kill cannot
    # single out (case 60, the stub and its sleep)
    "G127_no_group_of_its_own": ('    set -m\n', ''),
    # (d) the trap's kill gone: an interrupted gate leaves the binary running
    # in a group a Ctrl-C does not reach (case 64)
    "G128_trap_does_not_kill": (TRAP_KILL, '      if ((marked'),
    # (d) output cut short read as an end (case 61)
    "G129_cut_short_read_as_an_end": (
        CUT_SHORT, '      ended=0\n      break\n    fi\n  done\n'),
    # (d) a cut-short output reported as the deadline (case 61's words)
    "G130_cut_short_named_the_deadline": (ON_TIME, '    if true; then\n'),
    # (d) the deadline reported as output cut short (case 60's words)
    "G131_deadline_named_cut_short": (ON_TIME, '    if false; then\n'),
    # (d) the exit status printed on the binary's last line when it lacks a
    # newline (case 61, no newline)
    "G132_status_glued_to_output": (
        "    printf '\\n%s exit %s\\n' \"$tag\" \"$status\"\n",
        "    printf '%s exit %s\\n' \"$tag\" \"$status\"\n"),
    # (e) the spelling not checked (case 62, every spelling)
    "G133_spelling_unchecked": (SPELT_CHECK, '  true \\\n'),
    # (e) a `.` component admitted (case 62, ./)
    "G134_dot_admitted": (SPELT, "  re_log_unspelt='/[.][.]/|//'\n"),
    # (e) an empty component admitted (case 62, //)
    "G135_empty_admitted": (SPELT, "  re_log_unspelt='/[.][.]?/'\n"),
    # (e) a `..` component admitted (case 62, ../data/)
    "G136_dotdot_admitted": (SPELT, "  re_log_unspelt='/[.]/|//'\n"),
    # The fast check's survivors (its R03, R10, R07, R16, R17, R29).
    # (b) only `*.cpp` and directories refused, a header passed (case 58, the
    # ignored header)
    "G137_only_cpp_and_directories": (
        STRAYS, STRAYS.replace('-- src/)"', "-- src/ | grep -E '(\\.cpp|/)$' || true)\"")),
    # (c) flags read on `*.cpp` only (case 59, the header)
    "G138_flags_on_cpp_only": (FLAGGED, "done < <(git ls-files -z -s -v -- 'src/*.cpp')\n"),
    # (a) by ref, the message mode's holder and remedy (case 58 the header by
    # ref, 59 every refused row by ref: the words)
    "G139_ref_named_as_the_staged_tree": (
        'if [[ -n "$message_file" ]]; then\n  src_holder=',
        'if true; then\n  src_holder='),
    # (d) the deadline restarted after every line, so a binary that keeps
    # printing holds the gate (case 60, the printing row)
    "G140_deadline_per_line": (LEFT, '    left=$probe_deadline\n'),
    # (d) the deadline counted from the gate's start, not the binary's, so a
    # suite longer than it turns every bench red (case 60, the slow suite)
    "G141_deadline_from_the_gate_start": ('  started=$SECONDS\n', '  started=0\n'),
    # (e) only the component after adocs/data/ checked (case 62, the
    # subdirectory's three spellings)
    "G142_first_component_only": (
        SPELT, "  re_log_unspelt='^adocs/data/[.][.]?/|^adocs/data//'\n"),
}


def gate_mutants():
    """S359's set as its own script builds it, G38 and G39 re-cut, then
    S400's: a refusal for a name S400 reuses."""
    gate = S359_MODULE.s350_mutants()
    gate.update(S359_MODULE.S359)
    gate.update(REANCHORED)
    overlap = sorted(set(gate) & set(S400))
    if overlap:
        raise SystemExit("S400 reuses earlier names %s" % overlap)
    gate.update(S400)
    return gate


def write_mutants(outdir):
    """Every cut written to `outdir`, gate.sh's as <name>.sh and ledger.py's
    as <name>.py: [(name, kind, path)], or a refusal for an anchor that is not
    found exactly once."""
    written = []
    for target, kind, mutants in (("tools/gate.sh", "gate", gate_mutants()),
                                  ("tools/ledger.py", "ledger", S359_MODULE.LEDGER)):
        src = open(target).read()
        for name, (old, new) in sorted(mutants.items()):
            found = src.count(old)
            if found != 1:
                raise SystemExit("anchor for %s appears %d times in %s, not once"
                                 % (name, found, target))
            path = os.path.abspath(os.path.join(
                outdir, name + (".sh" if kind == "gate" else ".py")))
            with open(path, "w") as handle:
                handle.write(src.replace(old, new))
            written.append((name, kind, path))
    return written


def s359_table():
    """{name: (first column, second column)} from S359_script_mutants.txt,
    each cell a set of the cases or tests it names."""
    here = os.path.dirname(os.path.abspath(__file__))
    rows = {}
    with open(os.path.join(here, "S359_script_mutants.txt")) as handle:
        for line in handle:
            match = (re.match(r"^(G\d+_\w+)\s+killed\s+test_gate_script: (.*?)"
                              r"\s+test_audit_gate_script: (.*)$", line)
                     or re.match(r"^(L\d+_\w+)\s+killed\s+test_ledger: (.*?)"
                                 r"\s+test_gate_script standing: (.*)$", line))
            if match:
                rows[match.group(1)] = tuple(
                    set(cell.split()) - {"-"} for cell in match.group(2, 3))
    return rows


HEADER = """\
# S400, %(date)s: adocs/data/S400_script_mutants.py's %(total)d cuts at the tree
# that completed S400. %(gates)d to tools/gate.sh -- S359's 102, loaded from its
# file with every anchor where S359 left it but G38 and G39, re-cut where S400
# moved the untracked check, and S400's G103 to G142 -- each run against
# tests/test_gate_script.sh, every part, and tests/test_audit_gate_script.sh;
# %(ledgers)d to tools/ledger.py, S359's, each run in a clone against
# tests/test_ledger.py and test_gate_script.sh's `standing` part. A mutant is
# killed when a test it runs against prints a FAIL or ERROR line or exits
# non-zero; the columns are the cases, or the tests, that did. The script's
# docstring and each entry say what is cut and which case is meant to kill
# it. Written whole, %(jobs)d at a time in %(minutes)d min, by
#
#   python3 adocs/data/S400_script_mutants.py <outdir> --run %(jobs)d \\
#       > adocs/data/S400_script_mutants.txt
#
# %(killed)d of %(total)d killed. S359's %(s359)d rows: %(s359_verdict)s.
#
# The four cuts S400's fast check called equivalent, not cut here, agreed:
#   R13 (`! -f` -> `! -e`): a flagged path whose working file is no regular
#     file is refused either way, `git hash-object` of a directory failing
#     ("Unable to hash"), so only the reason word changes.
#   R14 (`hash-object --no-filters`): the same blob here, with no
#     .gitattributes and core.autocrlf unset; where a filter applies, the
#     filtered blob is what `git add` would write, so the gate's form is the
#     right one.
#   R18 (`left > 0` -> `left >= 0`): `read -t 0` reads nothing, so it never
#     takes the exit line; it spins until the clock passes the deadline, at
#     most a second, and ends red in the gate's words.
#   R23 (probe kill `-KILL` -> `-TERM`): the same for chesso, whose src/
#     installs no signal handler, and for every stub; it differs only on a
#     binary that ignores TERM, which no chesso does.
"""


def run_all(written, outdir, jobs):
    started = time.time()
    ledgers = [entry for entry in written if entry[1] == "ledger"]
    trees = S359_MODULE.make_trees(outdir, min(jobs, len(ledgers))) if ledgers else None
    results = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=jobs) as pool:
        futures = {}
        for name, kind, path in written:
            if kind == "gate":
                futures[pool.submit(S359_MODULE.gate_row, path)] = (name, kind)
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
    table = s359_table()
    short = []
    for name, (first_cases, second_cases) in sorted(table.items()):
        kind = "gate" if name.startswith("G") else "ledger"
        first_now, second_now = (set(cell.split()) for cell in results[(name, kind)])
        if not first_cases <= first_now or not second_cases <= second_now:
            short.append(name)
    print(HEADER % {
        "date": time.strftime("%Y-%m-%d"), "total": len(written),
        "gates": len(gates), "ledgers": len(ledgers), "jobs": jobs,
        "minutes": round((time.time() - started) / 60.0), "killed": killed,
        "s359": len(table),
        "s359_verdict": ("each red on every case and test S359's table names"
                         if not short else "short of S359's table: %s" % ", ".join(short)),
    }, end="")
    print("\n".join(lines))
    return 0 if killed == len(written) and not short else 1


def main():
    args = sys.argv[1:]
    if len(args) not in (1, 3) or (len(args) == 3 and (
            args[1] != "--run" or not args[2].isdigit() or int(args[2]) < 1)):
        print("usage: S400_script_mutants.py <outdir> [--run <jobs>]",
              file=sys.stderr)
        return 2
    outdir = args[0]
    os.makedirs(outdir, exist_ok=True)
    written = write_mutants(outdir)
    print("wrote %d mutants to %s" % (len(written), outdir), file=sys.stderr)
    if len(args) == 3:
        return run_all(written, outdir, int(args[2]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
