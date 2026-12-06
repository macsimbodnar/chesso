#!/usr/bin/env python3
"""S359: the cuts to tools/gate.sh and tools/ledger.py that S359's tests must
be observed red under, from S359 on, and the run that writes their kill table.

tools/gate.sh, against tests/test_gate_script.sh (every part) and
tests/test_audit_gate_script.sh: S350's 57 (adocs/data/S350_script_mutants.py,
read and not edited: it is that step's evidence, and it reads S362's 35 the
same way), every anchor still where S350 left it, and S359's own. G58 to G90
cut the fourth rule as S359 first closed it: the standing and the cost held to
the ledger at the parent (DEC-136); G89 and G90 put back the heading lookup
S359's sweep of the real history found broken. G91 to G102 cut what S359's
fast check (.tuning/coord/S359/S359_review.md) asked for: the ledger the
commit itself leaves (F1), the production start and the line naming it (F2),
the remedy naming `--rev` (F3), and the reviewer's survivors R06, R08, R14,
R01 and R02, which cases 50 and 54 to 56 were written for.

tools/ledger.py, against tests/test_ledger.py and the gate test's `standing`
part, which runs the script it finds beside itself: L01 to L13 are the
reviewer's cuts to `--rev` and `--stamp`, re-cut here under the same numbers
(L10 and L12, which it found equivalent, left out); L14 to L27 cut
`--pending`; L28 to L32 cut what S359's second fast check
(.tuning/coord/S359/S359_review2.md) asked for: its survivor Q07, a line of
blanks no longer ending the subject (G1), and the refusal of a `#` line in a
verdict's first paragraph (G2). These run in a clone, since both tests read the script from the
tree they sit in: `--run` makes one per job, `git clone --shared` of this
repository, which writes nothing into it, with the six files the tests read
copied over from the working tree.

Not cut, and why: the `|| fail` after the `--stamp` call and the parse of its
output, reached only when the block call has passed and the stamp alone fails,
which needs a ledger whose last row is a seed row, and no commit at or after
the start has one.

Shell-script mutants, outside `tools/mutation_check.py`'s registry for the
reason S362's docstring gives; nothing is built.

    python3 adocs/data/S359_script_mutants.py <outdir>            # write them
    python3 adocs/data/S359_script_mutants.py <outdir> --run <jobs> \
        > adocs/data/S359_script_mutants.txt                       # and run

Run from the repository root. Every substitution must appear exactly once in
its file, so a cut whose anchor has moved is a hard error rather than a
silently skipped mutant. Each S359 entry names the case meant to kill it.
`--run` also holds every S350 row to the cases S350's table names.
"""

import concurrent.futures
import importlib.util
import os
import queue
import re
import shutil
import subprocess
import sys
import time


def s350_mutants():
    """S350's set as its own main builds it: S362's, then S350's over them."""
    here = os.path.dirname(os.path.abspath(__file__))
    spec = importlib.util.spec_from_file_location(
        "s350_script_mutants", os.path.join(here, "S350_script_mutants.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    mutants = module.s362_mutants()
    mutants.update(module.S350)
    return mutants


BINDS = ('if git merge-base --is-ancestor "$standing_start" "$standing_tip"'
         ' 2> /dev/null; then\n')
PLAN_READ = ('  standing_plan="$(git cat-file blob "${standing_tree}adocs/plan.md"'
             ' 2> /dev/null)" \\\n')
BLOCK_CALL = '  ledger_block="$(python3 tools/ledger.py --rev "$standing_parent")" \\\n'
STAMP_CALL = ('  ledger_stamp="$(python3 tools/ledger.py --rev "$standing_parent"'
              ' --stamp)" \\\n')
NO_STAMP = ('      standing_problems="$standing_problems; \\"$2\\" carries no stamp,'
            ' and owes \\"$ledger_stamp\\""\n')
TWO_STAMPS = ('    elif ((found != 1)); then\n'
              '      standing_problems="$standing_problems; \\"$2\\" carries $found'
              ' stamps, and owes one"\n')
COUNT = ('''    found="$(printf '%s\\n' "$text" | grep -o 'from the ledger at' | wc -l'''
         ''' | tr -d ' ' || true)"\n''')
MALFORMED_HEAD = '      standing_problems="$standing_problems; \\"$2\\"\'s stamp is malformed: ['
BEHIND_TEST = '    elif ((BASH_REMATCH[1] < ledger_rows)); then\n'
BEHIND = ('      standing_problems="$standing_problems; \\"$2\\" is stamped at'
          ' ${BASH_REMATCH[1]} rows, behind the $ledger_rows the ledger at'
          ' $standing_parent holds: re-derive it (DEC-136) and stamp it'
          ' \\"$ledger_stamp\\""\n')
NOT_THE_LEDGERS = ('      standing_problems="$standing_problems; \\"$2\\" is stamped'
                   ' \\"${BASH_REMATCH[0]}\\", and the ledger at $standing_parent'
                   ' stamps \\"$ledger_stamp\\""\n')
RE_STAMP_COUNT = 'from the ledger at ([1-9][0-9]*) rows'
RE_STAMP_SHA = '[(]`([0-9a-f]{7})`[)]'
JOIN = '''    text="$(section_of "$1" | tr '\\n' ' ' | tr -s ' ')"\n'''
SECTION = '''    printf '%s\\n' "$standing_plan" | sed -n "/^$1/,/^#/p" | grep -v '^#' || true\n'''
COMPARE = '    if [[ "$plan_block" != "$ledger_block" ]]; then\n'
NO_SECTION = '      standing_problems="$standing_problems; plan.md has no \\"$2\\" section"\n'
NO_LEDGER_SECTION = ('    standing_problems="$standing_problems; plan.md has no'
                     ' \\"The ledger\\" section"\n')

OWN_CALL = ('  standing_own_error="$(python3 tools/ledger.py "$standing_own"'
            ' "$standing_own_of" 2>&1 > /dev/null)" \\\n')
OWN_FAIL = '    || fail "the ledger this commit leaves does not print'
START = 'standing_start=d6eaeb0899236ecf1409e1d4caed2d7855b5a0fb\n'

S359 = {
    # the rule never binds (cases 44 to 49, every refusal and every line)
    "G58_standing_never_binds": (BINDS, "if false; then\n"),
    # the rule binds every commit, the start ignored (case 48 V1; and every
    # sandbox of cases 1 to 43, which holds no plan.md)
    "G59_standing_always_binds": (BINDS, "if true; then\n"),
    # by ref, bound from the ref's parent, so the start itself goes unjudged
    # (case 48, S0)
    "G60_ref_bound_from_its_parent": (
        '  standing_tip="$ref"\n', '  standing_tip="$ref^"\n'),
    # in message mode, bound from HEAD's parent, so the commit right after the
    # start goes unjudged (case 45, staged on S0)
    "G61_message_bound_from_heads_parent": (
        '  standing_tip="HEAD"\n', '  standing_tip="HEAD^"\n'),
    # by ref, judged at the ref and not its parent, so a recording commit is
    # refused for its own row (cases 45 and 49 by ref)
    "G62_ref_judged_at_itself": (
        '  standing_parent="$ref^"\n', '  standing_parent="$ref"\n'),
    # the block read from the plain run, HEAD's git log and the working tree's
    # files (cases 45 by ref, 49)
    "G63_block_from_the_plain_run": (
        BLOCK_CALL, '  ledger_block="$(python3 tools/ledger.py)" \\\n'),
    # the stamp read from the plain run (cases 45 by ref, 49)
    "G64_stamp_from_the_plain_run": (
        STAMP_CALL, '  ledger_stamp="$(python3 tools/ledger.py --stamp)" \\\n'),
    # plan.md read from the working tree, not the tree under test (case 46,
    # unstaged stale and staged stale)
    "G65_plan_from_the_working_tree": (
        PLAN_READ, '  standing_plan="$(cat adocs/plan.md)" \\\n'),
    # in message mode, plan.md read from HEAD, not the index (case 46)
    "G66_plan_from_head_in_message_mode": (
        '  standing_tree=":"\n', '  standing_tree="HEAD:"\n'),
    # "Where chesso stands" not checked (case 44, its rows)
    "G67_where_unchecked": (
        "  stamp_check '## Where chesso stands' 'Where chesso stands'\n", ""),
    # "What this costs" not checked (case 44, its rows)
    "G68_costs_unchecked": (
        "  stamp_check '## What this costs' 'What this costs'\n", ""),
    # a section with no stamp passes (case 44, missing)
    "G69_missing_stamp_passes": (
        NO_STAMP, '      standing_problems="$standing_problems"\n'),
    # two stamps: the first taken (case 44, twice)
    "G70_two_stamps_take_the_first": (TWO_STAMPS, ""),
    # stamps counted by line, so two on one line are one (case 44, twice)
    "G71_stamps_counted_by_line": (
        COUNT, COUNT.replace("grep -o 'from the ledger at' | wc -l",
                             "grep -c 'from the ledger at'")),
    # a malformed stamp passes (case 44, the three malformed rows)
    "G72_malformed_passes": (
        MALFORMED_HEAD, MALFORMED_HEAD.replace("standing_problems=",
                                               "malformed_unread=")),
    # a stamp behind passes (case 44, the first commit and each behind row;
    # case 49, T)
    "G73_behind_passes": (BEHIND, '      standing_problems="$standing_problems"\n'),
    # only fewer rows refused, as accept (3) words it: a stamp ahead, or naming
    # another run or commit, passes (case 44, ahead, another run, another
    # commit)
    "G74_only_fewer_refused": (
        NOT_THE_LEDGERS, '      standing_problems="$standing_problems"\n'),
    # the stamp at the ledger's count read as behind (cases 45, 46, 48, 49:
    # every pass)
    "G75_equal_read_as_behind": (
        BEHIND_TEST, '    elif ((BASH_REMATCH[1] <= ledger_rows)); then\n'),
    # the sha of any length, so eight hex digits are a stamp, not malformed
    # (case 44, eight hex digits)
    "G76_sha_any_length": (
        RE_STAMP_SHA, '[(]`([0-9a-f]{7,40})`[)]'),
    # a leading zero read as a count, octal under (( )) (case 44, a leading
    # zero)
    "G77_count_with_a_leading_zero": (
        RE_STAMP_COUNT, 'from the ledger at ([0-9]+) rows'),
    # line breaks not read as spaces, so a re-wrapped stamp is malformed
    # (cases 45, 46, 48, 49: the cost stamp is wrapped in every plan)
    "G78_stamp_lines_not_joined": (JOIN, '    text="$(section_of "$1")"\n'),
    # a section read to the next level-two heading, so "What this costs" takes
    # in "Priced by class" and its quoted form (every pass)
    "G79_section_to_the_next_level_two": (
        SECTION, SECTION.replace('/^#/p', '/^## /p')),
    # the table and figures not compared (case 47)
    "G80_ledger_block_unchecked": (COMPARE, "    if false; then\n"),
    # the table compared and the figures not (case 47, the figures row)
    "G81_ledger_table_alone": (
        COMPARE,
        '''    if [[ "${plan_block%%$'\\n\\n'*}" != "${ledger_block%%$'\\n\\n'*}" ]]; then\n'''),
    # a plan.md with no "The ledger" section passes (case 47, section gone)
    "G82_ledger_section_missing_passes": (
        NO_LEDGER_SECTION, '    standing_problems="$standing_problems"\n'),
    # a plan.md with a stamped section missing passes (case 44, renamed)
    "G83_section_missing_passes": (
        NO_SECTION, '      standing_problems="$standing_problems"\n'),
    # the problems found and not refused (cases 44, 47, 49 T)
    "G84_standing_not_refused": (
        '  [[ -z "$standing_problems" ]] \\\n', '  true \\\n'),
    # a tree with no plan.md read as an empty one (case 44, plan.md gone)
    "G85_plan_missing_read_as_empty": (
        PLAN_READ + '    || fail "adocs/plan.md is not in the tree under test,'
        ' and S359\'s rule holds its standing and cost to the ledger"\n',
        PLAN_READ + '    || true\n'),
    # a ledger that does not print read as an empty one (case 44, no ledger)
    "G86_ledger_failure_read_as_empty": (
        BLOCK_CALL + '    || fail "tools/ledger.py --rev $standing_parent failed,'
        ' so plan.md cannot be held to the ledger at $standing_parent"\n',
        BLOCK_CALL + '    || true\n'),
    # the pass not said (cases 45, 46, 48, 49)
    "G87_pass_not_said": (
        '  echo "Standing checked: ', '  : "Standing checked: '),
    # the rule's not binding not said (case 48, V1)
    "G88_not_binding_not_said": (
        '  echo "Standing not checked: ', '  : "Standing not checked: '),
    # a stamped section's heading looked up through a pipe under pipefail, the
    # form the history sweep found reading every section of the real plan.md
    # as missing: grep -q exits on its first match and printf takes SIGPIPE
    # (every case that passes; the sandbox's plan.md is padded past a pipe)
    "G89_heading_through_a_pipe": (
        '''    if ! grep -q "^$1" <<< "$standing_plan"; then\n''',
        '''    if ! printf '%s\\n' "$standing_plan" | grep -q "^$1"; then\n'''),
    # the same for "The ledger"'s heading
    "G90_ledger_heading_through_a_pipe": (
        '''  if ! grep -q "^$ledger_heading" <<< "$standing_plan"; then\n''',
        '''  if ! printf '%s\\n' "$standing_plan" | grep -q "^$ledger_heading"; then\n'''),
    # --- after S359's fast check (.tuning/coord/S359/S359_review.md) ---
    # the ledger the commit leaves not held (F1; cases 51 and 52, staged and
    # by ref)
    "G91_own_ledger_unchecked": (
        OWN_CALL + OWN_FAIL,
        OWN_CALL + OWN_FAIL.replace("|| fail", "|| true || fail")),
    # in message mode the commit's own ledger read at HEAD, so the staged
    # files and the message's block go unread (cases 51 and 52, staged)
    "G92_message_own_ledger_at_head": (
        '  standing_own="--pending"\n  standing_own_of="$message_file"\n',
        '  standing_own="--rev"\n  standing_own_of="HEAD"\n'),
    # by ref the commit's own ledger read at its parent (cases 51 and 52, by
    # ref)
    "G93_ref_own_ledger_at_its_parent": (
        '  standing_own_of="$ref"\n', '  standing_own_of="$ref^"\n'),
    # the refusal without ledger.py's words (cases 51 and 52)
    "G94_own_refusal_without_its_words": (
        'says [${standing_own_error}]"', 'says []"'),
    # ledger.py's words left on stderr and not in the refusal (cases 51, 52)
    "G95_own_words_not_captured": (
        OWN_CALL, OWN_CALL.replace(' 2>&1 > /dev/null)', ' > /dev/null)')),
    # the line saying the rule does not bind names the start by seven digits,
    # whatever the rest holds (F2; cases 48 and 55)
    "G96_not_checked_names_seven_digits": (
        'is not $standing_start or a descendant',
        'is not ${standing_start:0:7} or a descendant'),
    # the table's remedy names the plain run, which reads the working tree's
    # files and not the parent's (F3; cases 53 and 56)
    "G97_remedy_names_the_plain_run": (
        'run python3 tools/ledger.py --rev $standing_parent and replace both',
        'run python3 tools/ledger.py and replace both'),
    # by ref, plan.md read from HEAD and not from the ref (R08, F4; case 54)
    "G98_ref_plan_from_head": (
        '  standing_tree="$ref:"\n', '  standing_tree="HEAD:"\n'),
    # the binding asks about HEAD and not the commit under test (R06, F4;
    # case 55)
    "G99_binding_asks_head": (BINDS, BINDS.replace('"$standing_tip"', 'HEAD')),
    # the production start one hex digit off, a typo: the rule never binds
    # (R01, F2; case 50)
    "G100_start_one_digit_off": (
        START, START.replace("b5a0fb\n", "b5a0fc\n")),
    # the production start another real commit, 08afa89 (R02, F2; case 50)
    "G101_start_another_commit": (
        START, "standing_start=08afa898775822678b453eb7e79a3f91c3e4df91\n"),
    # the table's header line not compared, each block's first line dropped
    # (R14; case 56)
    "G102_header_line_uncompared": (
        COMPARE,
        """    if [[ "${plan_block#*$'\\n'}" != "${ledger_block#*$'\\n'}" ]]; then\n"""),
}

# tools/ledger.py, against tests/test_ledger.py and the gate test's `standing`
# part. The test meant to kill each is named after it.
LEDGER = {
    # `--rev` reads the override file from the working tree
    # (test_it_reads_the_two_files_as_committed_not_as_the_working_tree)
    "L01_rev_overrides_from_the_working_tree": (
        "    text = commit_file(sha, OVERRIDES_PATH)\n",
        "    text = open(OVERRIDES).read()\n"),
    # `--rev` reads the seed from the working tree (the same)
    "L02_rev_seed_from_the_working_tree": (
        "    rows = parse_seed(io.StringIO(commit_file(sha, SEED_PATH)), label, label)\n",
        "    rows = parse_seed(io.StringIO(open(SEED).read()), label, label)\n"),
    # `--rev` reads `git log` from HEAD
    # (test_each_commit_prints_the_ledger_as_it_stood_there; cases 45, 49)
    "L03_rev_log_from_head": (
        "    return rows + read_commits(rev=sha, overrides=overrides)\n",
        "    return rows + read_commits(overrides=overrides)\n"),
    # `--rev` applies no override (test_each_commit_prints_...)
    "L04_rev_no_override_applied": (
        "    return rows + read_commits(rev=sha, overrides=overrides)\n",
        "    return rows + read_commits(rev=sha, overrides={})\n"),
    # `--rev` applies the working tree's overrides to the commit's log
    # (test_it_reads_the_two_files_as_committed_not_as_the_working_tree)
    "L05_rev_working_tree_overrides_applied": (
        "    return rows + read_commits(rev=sha, overrides=overrides)\n",
        "    return rows + read_commits(rev=sha)\n"),
    # the stamp's sha eight digits (test_the_stamp_names_...; cases 44 on)
    "L06_stamp_sha_eight_digits": (
        'last["commit"][:STAMP_SHA]))', 'last["commit"][:STAMP_SHA + 1]))'),
    # the stamp's count off by one (the same)
    "L07_stamp_count_off_by_one": (
        '% (len(rows), last["run"]', '% (len(rows) + 1, last["run"]'),
    # the stamp counts the git rows alone (the same)
    "L08_stamp_counts_git_rows": (
        '% (len(rows), last["run"]',
        '% (len([row for row in rows if row.get("commit")]), last["run"]'),
    # `--rev` takes a tree for a commit
    # (test_a_revision_that_is_no_commit_is_refused)
    "L09_rev_takes_a_tree": ('"%s^{commit}" % rev]', 'rev]'),
    # `--stamp` over a seed row last not refused
    # (test_a_stamp_over_the_seed_alone_is_refused)
    "L11_stamp_seed_guard_dropped": (
        '    if last is None or not last.get("commit"):\n',
        '    if last is None:\n'),
    # `--rev`'s value ignored, HEAD read
    # (test_each_commit_prints_...; cases 45, 49)
    "L13_rev_value_ignored": (
        "        rows = read_at(resolve_commit(rev), git_rows)\n",
        '        rows = read_at(resolve_commit("HEAD"), git_rows)\n'),
    # `--pending` reads the override file from the working tree
    # (test_it_reads_both_files_as_staged_...; case 51)
    "L14_pending_overrides_from_the_working_tree": (
        "    text = staged_file(OVERRIDES_PATH)\n",
        "    text = open(OVERRIDES).read()\n"),
    # `--pending` reads the seed from the working tree (the same test)
    "L15_pending_seed_from_the_working_tree": (
        "    rows = parse_seed(io.StringIO(staged_file(SEED_PATH)), label, label)\n",
        "    rows = parse_seed(io.StringIO(open(SEED).read()), label, label)\n"),
    # the message's block not read (test_the_message_block_adds_its_row_last;
    # case 52)
    "L16_pending_message_unread": (
        "                               pending=pending_row(message_path))\n",
        "                               pending=None)\n"),
    # a working-tree candidate's diff not asked for
    # (test_a_working_tree_candidate_needs_its_diff_in_the_index)
    "L17_pending_diff_unchecked": (
        '            diff_in_index(PENDING, row["diff_blob"], repo)\n',
        "            pass\n"),
    # the diff looked for in HEAD's tree and not the index (the same)
    "L18_pending_diff_from_head": (
        '            diff_in_index(PENDING, row["diff_blob"], repo)\n',
        '            diff_in_commit("HEAD", row["diff_blob"], repo)\n'),
    # the subject the first line, not git's first paragraph
    # (test_it_is_the_row_git_log_gives_once_the_commit_is_made)
    "L19_pending_subject_first_line": (
        '    subject = " ".join(first)\n',
        '    subject = lines[0] if lines else ""\n'),
    # the blank lines before the subject kept (the same)
    "L20_pending_leading_blanks_kept": (
        "    while lines and not lines[0]:\n        lines.pop(0)\n", ""),
    # the pending row put first, so a verdict it carries again is its row
    # (test_a_verdict_carried_again_adds_no_row)
    "L21_pending_row_first": (
        "        rows.append(pending)\n", "        rows.insert(0, pending)\n"),
    # `--stamp` over the pending row refused as a seed row
    # (test_a_stamp_over_the_pending_row_is_refused)
    "L22_pending_stamp_guard_dropped": (
        '    if last is not None and last.get("pending"):\n', "    if False:\n"),
    # `--rev` and `--pending` together, `--rev` read
    # (test_pending_needs_one_readable_message_file_and_no_rev)
    "L23_pending_and_rev_together": (
        "    if rev is not None and pending is not None:\n", "    if False:\n"),
    # `--pending` read as the plain run, the working tree's files and no
    # message (test_it_reads_both_files_as_staged_...; cases 51, 52)
    "L24_pending_read_as_the_plain_run": (
        "        rows = read_pending(pending, git_rows)\n",
        "        rows = read_seed(SEED) + (read_commits() if git_rows else [])\n"),
    # the pending row not marked, so `--stamp` over it is refused as a seed
    # row's (test_a_stamp_over_the_pending_row_is_refused)
    "L25_pending_row_unmarked": (
        '    row["pending"] = True\n', '    row["pending"] = False\n'),
    # a staged file read from HEAD (test_it_reads_both_files_as_staged_...;
    # case 51)
    "L26_staged_file_from_head": (
        '"cat-file", "blob", ":%s" % path]', '"cat-file", "blob", "HEAD:%s" % path]'),
    # the index listing's mode read for its blob id
    # (test_a_working_tree_candidate_needs_its_diff_in_the_index)
    "L27_index_blob_column": (
        "        if meta.split()[1].startswith(diff_blob):\n",
        "        if meta.split()[0].startswith(diff_blob):\n"),
    # the second fast check's Q07: lines not stripped, so a line of blanks no
    # longer ends the subject (test_a_line_of_blanks_ends_the_subject_as_it_does_for_git)
    "L28_pending_lines_unstripped": (
        'lines = [line.rstrip() for line in text.split("\\n")]',
        'lines = [line for line in text.split("\\n")]'),
    # a `#` line in a verdict's first paragraph let through
    # (test_a_hash_line_in_a_verdicts_first_paragraph_is_refused)
    "L29_pending_hash_line_allowed": (
        "    if hashed:\n", "    if False:\n"),
    # a `#` line refused wherever it is
    # (test_a_hash_line_past_the_first_paragraph_passes_under_either_cleanup)
    "L30_pending_hash_line_anywhere": (
        'hashed = [line for line in first if line.startswith("#")]',
        'hashed = [line for line in lines if line.startswith("#")]'),
    # a `#` line refused in a message with no block
    # (test_a_hash_line_in_a_message_with_no_block_is_not_refused)
    "L31_pending_hash_line_refused_with_no_block": (
        '    if not re.search(r"^SPRT \\|", message, re.M):\n        return None\n',
        '    if not re.search(r"^SPRT \\|", message, re.M) and not any(\n'
        '            line.startswith("#")\n'
        '            for line in (lines[:lines.index("")] if "" in lines else lines)):\n'
        '        return None\n'),
    # the refusal without its reason
    # (test_a_hash_line_in_a_verdicts_first_paragraph_is_refused)
    "L32_pending_hash_refusal_without_why": (
        '"only under git\'s default cleanup for `git commit -F`, and "',
        '"only under one cleanup, and "'),
}


# The files the two tests read from the tree they sit in, copied over a clone's
# checkout of HEAD so a ledger.py mutant runs against the working tree's tests.
CLONE_FILES = ("tools/gate.sh", "tools/ledger.py", "tools/ledger_overrides.tsv",
               "adocs/data/ledger_seed.tsv", "tests/test_ledger.py",
               "tests/test_gate_script.sh")


def write_mutants(outdir):
    """Every cut written to `outdir`, gate.sh's as <name>.sh and ledger.py's
    as <name>.py: [(name, kind, path)], or a refusal for a name reused or an
    anchor that is not found exactly once."""
    gate = s350_mutants()
    overlap = sorted(set(gate) & set(S359))
    if overlap:
        raise SystemExit("S359 reuses S350's names %s" % overlap)
    gate.update(S359)
    written = []
    for target, kind, mutants in (("tools/gate.sh", "gate", gate),
                                  ("tools/ledger.py", "ledger", LEDGER)):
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


def run(command, cwd):
    done = subprocess.run(command, cwd=cwd, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, universal_newlines=True)
    return done.returncode, done.stdout


def red(code, found):
    """A column: the cases or tests that failed, `exit <n>` for a non-zero
    exit that named none, `-` for none."""
    if found:
        return " ".join(str(item) for item in found)
    return "exit %d" % code if code else "-"


def case_numbers(output, pattern):
    return sorted({int(number) for number in re.findall(pattern, output, re.M)})


def gate_row(path):
    code_g, out_g = run(["bash", "tests/test_gate_script.sh", path], ".")
    code_a, out_a = run(["bash", "tests/test_audit_gate_script.sh", path], ".")
    return (red(code_g, case_numbers(out_g, r"^FAIL: (\d+)")),
            red(code_a, case_numbers(out_a, r"^FAIL: case (\d+)")))


def ledger_row(path, trees):
    tree = trees.get()
    try:
        shutil.copy(path, os.path.join(tree, "tools", "ledger.py"))
        code_l, out_l = run([sys.executable, "tests/test_ledger.py"], tree)
        code_g, out_g = run(["bash", "tests/test_gate_script.sh",
                             os.path.join(tree, "tools", "gate.sh"), "standing"],
                            tree)
    finally:
        shutil.copy("tools/ledger.py", os.path.join(tree, "tools", "ledger.py"))
        trees.put(tree)
    tests = sorted(set(re.findall(r"^(?:FAIL|ERROR): (test_\w+)", out_l, re.M)))
    return (red(code_l, tests),
            red(code_g, case_numbers(out_g, r"^FAIL: (\d+)")))


def make_trees(outdir, count):
    """`count` clones of this repository at HEAD, sharing its objects, which
    writes nothing into it, with CLONE_FILES copied from the working tree."""
    head = subprocess.check_output(["git", "rev-parse", "HEAD"],
                                   universal_newlines=True).strip()
    trees = queue.Queue()
    for number in range(count):
        tree = os.path.abspath(os.path.join(outdir, "tree%d" % number))
        subprocess.run(["git", "clone", "-q", "--shared", "--no-checkout",
                        os.getcwd(), tree], check=True)
        subprocess.run(["git", "-C", tree, "checkout", "-q", "--detach", head],
                       check=True)
        for name in CLONE_FILES:
            shutil.copy(name, os.path.join(tree, name))
        trees.put(tree)
    return trees


def s350_table():
    """{name: (gate cases, audit cases)} from S350_script_mutants.txt."""
    here = os.path.dirname(os.path.abspath(__file__))
    rows = {}
    with open(os.path.join(here, "S350_script_mutants.txt")) as handle:
        for line in handle:
            match = re.match(r"^(G\d+_\w+)\s+killed\s+test_gate_script: (.*?)"
                             r"\s+test_audit_gate_script: (.*)$", line)
            if match:
                rows[match.group(1)] = tuple(
                    set(cell.split()) - {"-"} for cell in match.group(2, 3))
    return rows


def order(name):
    match = re.match(r"^([A-Z])(\d+)_", name)
    return match.group(1), int(match.group(2))


HEADER = """\
# S359, %(date)s: adocs/data/S359_script_mutants.py's %(total)d cuts at the tree
# that completed S359. %(gates)d to tools/gate.sh -- S350's 57, loaded from its
# file with every anchor where S350 left it, and S359's G58 to G102 -- each run
# against tests/test_gate_script.sh, every part, and
# tests/test_audit_gate_script.sh; %(ledgers)d to tools/ledger.py, each run in
# a clone against tests/test_ledger.py and test_gate_script.sh's `standing`
# part. A mutant is killed when a test it runs against prints a FAIL or ERROR
# line or exits non-zero; the columns are the cases, or the tests, that did.
# The script's docstring and each entry say what is cut and which case is
# meant to kill it. Written whole, %(jobs)d at a time in %(minutes)d min, by
#
#   python3 adocs/data/S359_script_mutants.py <outdir> --run %(jobs)d \\
#       > adocs/data/S359_script_mutants.txt
#
# %(killed)d of %(total)d killed. S350's %(s350)d rows: %(s350_verdict)s.
"""


def run_all(written, outdir, jobs):
    started = time.time()
    ledgers = [entry for entry in written if entry[1] == "ledger"]
    trees = make_trees(outdir, min(jobs, len(ledgers))) if ledgers else None
    results = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=jobs) as pool:
        futures = {}
        for name, kind, path in written:
            if kind == "gate":
                futures[pool.submit(gate_row, path)] = (name, kind)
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
    lines, killed = [], 0
    for name, kind, _ in sorted(written, key=lambda entry: order(entry[0])):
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
    short = []
    for name, (gate_cases, audit_cases) in sorted(s350_table().items()):
        gate_now, audit_now = (set(cell.split()) for cell in results[(name, "gate")])
        if not gate_cases <= gate_now or not audit_cases <= audit_now:
            short.append(name)
    print(HEADER % {
        "date": time.strftime("%Y-%m-%d"), "total": len(written),
        "gates": len(gates), "ledgers": len(ledgers), "jobs": jobs,
        "minutes": round((time.time() - started) / 60.0), "killed": killed,
        "s350": len(s350_table()),
        "s350_verdict": ("each red on every case S350's table names" if not short
                         else "short of S350's table: %s" % ", ".join(short)),
    }, end="")
    print("\n".join(lines))
    return 0 if killed == len(written) and not short else 1


def main():
    args = sys.argv[1:]
    if len(args) not in (1, 3) or (len(args) == 3 and (
            args[1] != "--run" or not args[2].isdigit() or int(args[2]) < 1)):
        print("usage: S359_script_mutants.py <outdir> [--run <jobs>]",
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
