#!/usr/bin/env python3
"""S350: the cuts to tools/gate.sh that tests/test_gate_script.sh and
tests/test_audit_gate_script.sh must be observed red under, from S350 on.

S362's 35 (adocs/data/S362_script_mutants.py, read and not edited: it is that
step's evidence), with G13's anchor moved to the line S350 gave it -- the last
`Results of` line is now found through `log_read`, which reads the log out of
the ref's tree by ref and out of the working tree in message mode, so S362's
text of that line is gone -- and S350's own G36 to G57, which cut what S350
added: the refusal of a checkout that is not the ref's tree, the ref's log read
from the commit, and the identification of a cached `--build-parent` binary.
G52 to G57 are the cuts S350's fast check found cases 38 to 41 did not kill,
which cases 42 and 43 were written for.
Shell-script mutants, outside `tools/mutation_check.py`'s registry for the
reason S362's docstring gives; nothing is built.

    python3 adocs/data/S350_script_mutants.py <outdir>
    for m in <outdir>/*.sh; do
        bash tests/test_gate_script.sh "$m" > /dev/null 2>&1 \\
            && bash tests/test_audit_gate_script.sh "$m" > /dev/null 2>&1 \\
            && echo "SURVIVED $m"
    done

Run from the repository root. Every substitution must appear exactly once in
`tools/gate.sh`, so a cut whose anchor has moved is a hard error rather than a
silently skipped mutant. Each S350 entry names the case meant to kill it; the
kill table of the completing tree is S350_script_mutants.txt beside this.
"""

import importlib.util
import os
import sys


def s362_mutants():
    here = os.path.dirname(os.path.abspath(__file__))
    spec = importlib.util.spec_from_file_location(
        "s362_script_mutants", os.path.join(here, "S362_script_mutants.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return dict(module.MUTANTS)


RESULTS_LINE = ('''results_n="$(log_read grep -n '^Results of ' | tail -n 1'''
                ''' | cut -d: -f1 || true)"''')
TREE_CHECK = '  git diff --quiet "$ref" -- \\\n'
PARENT_RE = "    re_parent_id='^Chesso ([0-9a-f]+) [^ ]+$'"
PARENT_CHECK = ('    [[ -n "$id_commit" && "$id_commit" == "$(git rev-parse'
                ' --verify "$parent^{commit}")" ]] \\\n')

PARENT_ID_COMMIT = ('      id_commit="$(git rev-parse --verify -q'
                    ' "${BASH_REMATCH[1]}^{commit}" || true)"\n')

S350 = {
    # S362's G13 at its new anchor: the first result block read instead of
    # the last (cases 30, 32)
    "G13_first_result_block": (
        RESULTS_LINE, RESULTS_LINE.replace("tail -n 1", "head -n 1")),
    # (1) the checkout not compared with the ref at all, the gate before S350
    # (cases 38, 39 unstaged and staged, 41 later and unstaged)
    "G36_no_tree_check": (TREE_CHECK, '  true \\\n'),
    # (1) the checkout compared with the index, message mode's question, and
    # not with the ref (case 38 P from Q, case 39 staged)
    "G37_tree_against_index": (TREE_CHECK, '  git diff --quiet -- \\\n'),
    # (1) untracked sources not asked about (case 39 untracked)
    "G38_untracked_src_unchecked": (
        '  [[ -z "$strays" ]] \\\n', '  true \\\n'),
    # (1) any untracked file refused, not only what the glob compiles (case 39
    # elsewhere)
    "G39_untracked_anywhere": (
        'strays="$(git ls-files --others --exclude-standard -- src/)"',
        'strays="$(git ls-files --others --exclude-standard)"'),
    # (iii) by ref, the log's presence asked of the checkout and the index
    # again, as before S350 (case 41 skip-worktree)
    "G40_ref_log_present_in_checkout": (
        '    [[ "$(git cat-file -t "$ref:$log_path" 2> /dev/null || true)"'
        ' == "blob" ]] \\\n'
        '      || fail "the log [$log_path] is not tracked in $ref\'s tree; a'
        ' verdict\'s evidence is committed with it"\n',
        '    [[ -f "$log_path" ]] \\\n'
        '      || fail "the \'Log |\' line names [$log_path], which is not a'
        ' file in this repository"\n'
        '    git ls-files --error-unmatch "$log_path" > /dev/null 2>&1 \\\n'
        '      || fail "the log [$log_path] is not tracked; a verdict\'s'
        ' evidence is committed with it"\n'),
    # (iii) by ref, the log read from the checkout, both reads (case 41
    # skip-worktree and assume-unchanged)
    "G41_ref_log_read_from_checkout": (
        '      git cat-file blob "$ref:$log_path" | "$@"\n',
        '      "$@" "$log_path"\n'),
    # (iii) one read at a time: the last `Results of` line found in the
    # checkout's file (case 41 skip-worktree)
    "G42_results_line_from_checkout": (
        RESULTS_LINE,
        '''results_n="$(grep -n '^Results of ' "$log_path" | tail -n 1'''
        ''' | cut -d: -f1 || true)"'''),
    # (iii) and the last result read from it (case 41 skip-worktree)
    "G43_last_result_from_checkout": (
        'final="$(log_read sed -n "${results_n},\\$p")"',
        'final="$(sed -n "${results_n},\\$p" "$log_path")"'),
    # (2) a cached parent benched unidentified, the gate before S350 (case 40,
    # every refused row)
    "G44_parent_unidentified": (PARENT_CHECK, '    true \\\n'),
    # (2) the tune build taken for the parent (case 40 tune)
    "G45_parent_tune_accepted": (
        PARENT_RE, PARENT_RE.replace("[^ ]+$", "[^ ]+( tune)?$")),
    # (2) a dirty build taken for the parent (case 40 -dirty)
    "G46_parent_dirty_accepted": (
        PARENT_RE, PARENT_RE.replace("([0-9a-f]+) ", "([0-9a-f]+)(-dirty)? ")),
    # (2) any engine naming the sha taken for chesso (case 40 Stockfish)
    "G47_parent_any_engine": (
        PARENT_RE, PARENT_RE.replace("^Chesso ", "^[^ ]+ ")),
    # (2) any commit the repository knows taken for the parent (case 40, the
    # row naming P)
    "G48_parent_any_commit": (PARENT_CHECK, '    [[ -n "$id_commit" ]] \\\n'),
    # (2) the sha compared as a string with the gate's own abbreviation, so a
    # cache stamped with an abbreviation of another length is refused (case
    # 40, the ten-digit row)
    "G49_parent_by_string": (
        PARENT_ID_COMMIT,
        '      [[ "${BASH_REMATCH[1]}" != "$parent_sha" ]] || id_commit="$(git'
        ' rev-parse --verify -q "${BASH_REMATCH[1]}^{commit}" || true)"\n'),
    # (2) a build from before S212, answering the bare name, played as
    # fastchess.sh plays one (case 40 bare)
    "G50_parent_bare_name_accepted": (
        '    id_commit=""\n',
        '    id_commit=""\n'
        '    [[ "$parent_id" != "Chesso" ]] || id_commit="$(git rev-parse'
        ' --verify "$parent^{commit}")"\n'),
    # (2) a binary that answers no `id name` at all played (case 40 `-`)
    "G51_parent_no_answer_accepted": (
        '    id_commit=""\n',
        '    id_commit=""\n'
        '    [[ -n "$parent_id" ]] || id_commit="$(git rev-parse --verify'
        ' "$parent^{commit}")"\n'),
    # After S350's fast check, 2026-12-05: the four its reviewer planted that
    # cases 38 to 41 did not kill, and one more of the same kind.
    # (iii) by ref, the log read from the index, not from the ref (case 42
    # staged, case 42 conflicted)
    "G52_ref_log_read_from_index": (
        '      git cat-file blob "$ref:$log_path" | "$@"\n',
        '      git cat-file blob ":$log_path" | "$@"\n'),
    # (iii) by ref, the log's presence asked of the index's stage 0 (case 42
    # conflicted)
    "G53_ref_log_present_in_index": (
        '    [[ "$(git cat-file -t "$ref:$log_path" 2> /dev/null || true)"'
        ' == "blob" ]] \\\n',
        '    [[ "$(git cat-file -t ":$log_path" 2> /dev/null || true)"'
        ' == "blob" ]] \\\n'),
    # (iii) by ref, the log's presence asked of the index as message mode asks
    # it, a pathspec, which a tracked directory matches (case 42 directory)
    "G54_ref_log_present_by_pathspec": (
        '    [[ "$(git cat-file -t "$ref:$log_path" 2> /dev/null || true)"'
        ' == "blob" ]] \\\n',
        '    git ls-files --error-unmatch "$log_path" > /dev/null 2>&1 \\\n'),
    # (2) the commit the id names compared with the parent on its first four
    # digits (case 43, the row naming X7)
    "G55_parent_commit_first_four": (
        PARENT_CHECK,
        '    [[ -n "$id_commit" && "${id_commit:0:4}" == "$(git rev-parse'
        ' --verify "$parent^{commit}" | cut -c1-4)" ]] \\\n'),
    # (2) the id's sha taken for the parent when its first seven digits are
    # the parent's abbreviation's, inside the match so BASH_REMATCH is the
    # id's (case 43, X7 and the ambiguous seven-digit row)
    "G56_parent_string_first_seven": (
        PARENT_ID_COMMIT,
        '      [[ "${BASH_REMATCH[1]:0:7}" != "${parent_sha:0:7}" ]] ||'
        ' id_commit="$(git rev-parse --verify "$parent^{commit}")"\n'),
    # (2) the same on four digits (case 43, X7 and the ambiguous row)
    "G57_parent_string_first_four": (
        PARENT_ID_COMMIT,
        '      [[ "${BASH_REMATCH[1]:0:4}" != "${parent_sha:0:4}" ]] ||'
        ' id_commit="$(git rev-parse --verify "$parent^{commit}")"\n'),
}


def main():
    if len(sys.argv) != 2:
        print("usage: S350_script_mutants.py <outdir>", file=sys.stderr)
        return 2
    outdir = sys.argv[1]
    os.makedirs(outdir, exist_ok=True)
    mutants = s362_mutants()
    mutants.update(S350)
    src = open("tools/gate.sh").read()
    for name, (old, new) in sorted(mutants.items()):
        found = src.count(old)
        if found != 1:
            print("anchor for %s appears %d times, not once" % (name, found),
                  file=sys.stderr)
            return 1
        path = os.path.join(outdir, name + ".sh")
        with open(path, "w") as handle:
            handle.write(src.replace(old, new))
    print("wrote %d mutants to %s" % (len(mutants), outdir))
    return 0


if __name__ == "__main__":
    sys.exit(main())
