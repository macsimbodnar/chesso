#!/usr/bin/env python3
"""S404: the cuts to tools/gate.sh and tools/ledger.py, and to the root's
.clang-format-ignore, that S404's tests must be observed red under, from S404
on, and the run that writes their kill table.

tools/gate.sh, against tests/test_gate_script.sh (every part) and
tests/test_audit_gate_script.sh: S400's 142 (adocs/data/S400_script_mutants.py,
read and not edited: it is that step's evidence, and it reads S359's, S350's
and S362's the same way), every anchor where S400 left it. S404 adds no line
inside S400's block: its own block repeats the flag reading in a function
under names of its own (`input_entry`, `input_flag`, ...), so each of S400's
anchors is still found exactly once.

S404's own, G143 to G234, cut the rules S404 added after S400's:
  the untracked files (G143 to G170): each pathspec dropped and narrowed to a
    suffix or a level, each `ls-files` flag dropped or swapped, each of the
    two exclusions dropped, widened or narrowed, each mode's words, each mode
    dropped, the refusal turned into a warning (cases 65 to 67);
  the index flags (G171 to G196): each tag, each reason, the blob read, each
    pathspec dropped or narrowed, each `ls-files` flag dropped, the pathspecs
    taken from the wrong argument, each mode's words, each mode dropped, the
    refusal turned into a warning (case 68, and S350's case 41 and S400's 59
    for flags asked everywhere);
  the submodule (G197 to G219, G225 to G234): the gitlink's collection, its
    prefix and its mode, the loop and its list, the test for a checkout, each
    glob and each test of the copy check and its join, the submodule's
    untracked files, their flags, prefixes, join and empty line, the flag
    reading's two uses of the repository it is asked in; and from the second
    round its own refusal: unasked, each mode dropped, said not refused, the
    list never started, merged into the superproject's, its words, its
    holder, and its remedy under --message kept as the superproject's or
    given by ref too (case 69);
  G220 to G223, the walk above the checkout and its cuts, retired with the
    walk in the second round (the coordinator's ruling on D-d); their ids are
    not reused;
  and G224, every check moved after the suite (every refused row's "nothing
    called").

S404's fast check's own cuts, under the reviewer's ids, where they still
apply after the second round: R01 to R06 over the untracked files, F01 to
F09 over the flags, W01, W03, W05 and W09 over the submodule, M01 to M04 and
M07 over the lists and the words. (S400's fast check had cuts R13, R14, R18
and R23 of its own; those are not these.)

The root's .clang-format-ignore, C01 to C04, each in a clone of this
repository at HEAD with this tree's gate, gate test, clang-format.sh and the
file staged, run against the gate test's `inputs` part: the file removed from
the index and the tree, a pattern line added, the file untracked, a pattern
line added indented (case 70).

tools/ledger.py: S359's 30 (L01 to L32), unchanged, each run in a clone
against tests/test_ledger.py and the gate test's `standing` part, as S359's
script runs them; S404 does not touch ledger.py.

Not cut, and why:
  - `! -f` -> `! -e` in the flag reading, and `git hash-object --no-filters`:
    S400's R13 and R14, agreed in its table, for the same reasons.
  - the `__pycache__` exclusion without `glob` magic (`:(exclude)`): fnmatch's
    `*` then crosses `/`, which differs only for a .pyc in a subdirectory of
    `__pycache__/`, where Python writes none.
  - the self exclusion without `literal` magic: `tools/gate.sh` holds no
    wildcard, so both forms name the one path.
  - the submodule list's head taken by `%` for `%%`, or its rest by `##` for
    `#`: the list never holds more than one entry when it is split, the one
    submodule and then its one submodule, so each form takes the same.
  - the fast check's W02 and W04, a copied directory named once per file and
    a submodule's untracked directory named file by file: the same paths
    refused in other words, which no rule here fixes; and W07, the loop left
    after a submodule not checked out, equivalent while the repository holds
    one submodule, which every tree here does.
  - two cuts that hang the gate rather than redden it, which no case can
    observe inside a run that has no deadline: the list's head never removed
    (`inputs_modules=` dropped), and `continue` dropped after a submodule not
    checked out, where git, asked in its empty directory, answers for the
    superproject and lists the gitlink again as `./`. Both observed by hand
    in S404's checks, each still running after 60 s and stopped there.
  - an empty root .clang-format-ignore: as good as the tracked one, which is
    comments only (clang-format 18 and 22 read either as no pattern).

Shell-script mutants, outside `tools/mutation_check.py`'s registry for the
reason S362's docstring gives; nothing is built.

    python3 adocs/data/S404_script_mutants.py <outdir>            # write them
    python3 adocs/data/S404_script_mutants.py <outdir> --run <jobs> \\
        > adocs/data/S404_script_mutants.txt                       # and run

Run from the repository root, with CLANG_FORMAT_MAJOR set as for the gate
(the `inputs` part looks for clang-format 18 or later among clang-format.sh's
candidates and runs clang-format.sh itself). Every substitution must appear
exactly once in its file when it is applied, so a cut whose anchor has moved
is a hard error rather than a silently skipped mutant; G201, G224 and G232
apply two each, in order. Each S404 entry names the case meant to kill it.
`--run` also holds every row of S400's table to the cases and tests that
table names.

S400's G128 (the trap's kill gone) is killed by case 64 only when the
sandbox's 3 s deadline does not end the hung binary first, so its kill
depends on load, and a table's "N of N killed" holds that row only at its
run's load. Three readings: S404's first run, six jobs at a load near 7,
let it survive, and case 64 killed it in 3 of 3 runs by hand; S404's fast
check killed it in 11 of 11, under 12 busy loops among them; its second
fast check saw it survive once more in a 20-row sample (four jobs, nice 10,
load 4.4 to 5.0), then die in 7 of 7. S405's amendment (8) owns it.
"""

import concurrent.futures
import importlib.util
import os
import re
import shutil
import subprocess
import sys
import time


def s400_module():
    here = os.path.dirname(os.path.abspath(__file__))
    spec = importlib.util.spec_from_file_location(
        "s400_script_mutants", os.path.join(here, "S400_script_mutants.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


S400_MODULE = s400_module()
S359_MODULE = S400_MODULE.S359_MODULE

STRAYS = ("inputs_strays=\"$(git ls-files --others --directory --no-empty-directory"
          " -- tests/ tools/ cmake/ .clang-format-ignore PreLoad.cmake Platform/"
          " ':(exclude,glob)**/__pycache__/*.pyc' ':(exclude,literal)tools/gate.sh')\"\n")
STRAYS_CHECK = '[[ -z "$inputs_strays" ]] \\\n'
STRAYS_FAIL = ('  || fail "untracked among what the build and the suite read outside src/,'
               ' which $src_holder does not hold, ignored or not:'
               ' [${inputs_strays//$\'\\n\'/, }]; $src_remedy"\n')
HIDDEN_CHECK = '[[ -z "$inputs_hidden" ]] \\\n'
HIDDEN_FAIL_START = '  || fail "an index flag hides from git a file outside src/'
FLAGGED_CALL = "inputs_flagged . \"\" ':(glob)*' cmake/ tests/ tools/\n"
LISTED = '  done < <(git -C "$1" ls-files -z -s -v -- "${@:3}")\n'
ABSENT = '    if [[ ! -f "$1/$input_path" ]]; then\n'
HASHED = ('    elif [[ "$(git -C "$1" hash-object -- "$input_path")" != "$input_blob" ]];'
          ' then\n')
BLOB_READ = '    input_meta="${input_meta#* }"\n    input_blob="${input_meta%% *}"\n'
COLLECT = ('    [[ "${input_meta%% *}" != 160000 ]] || inputs_modules="$inputs_modules$2'
           '$input_path"$\'\\n\'\n')
MODULE_LOOP = 'while [[ -n "$inputs_modules" ]]; do\n'
MODULE_CHECKED_OUT = '  if [[ ! -e "$input_module/.git" ]]; then\n'
MODULE_FILES_LOOP = ('    for input_file in "$input_module"/* "$input_module"/.[!.]*'
                     ' "$input_module"/..?*; do\n')
MODULE_FILE_TEST = '      if [[ -e "$input_file" || -L "$input_file" ]]; then\n'
MODULE_COPY_JOIN = ('        [[ -z "$inputs_inside" ]] || inputs_inside="$inputs_inside"$\'\\n\'\n'
                    '        inputs_inside="$inputs_inside$input_module/"\n')
MODULE_STRAYS = ('  input_module_strays="$(git -C "$input_module" ls-files --others --directory'
                 ' --no-empty-directory)"\n')
MODULE_STRAY_JOIN = ('    [[ -z "$inputs_inside" ]] || inputs_inside="$inputs_inside"$\'\\n\'\n'
                     '    inputs_inside="$inputs_inside$input_module/$input_stray"\n')
MODULE_STRAY_NAMED = '    inputs_inside="$inputs_inside$input_module/$input_stray"\n'
MODULE_FLAGS = '  inputs_flagged "$input_module" "$input_module/" .\n'
INSIDE_INIT = 'inputs_inside=""\n'
INSIDE_REMEDY = ('[[ -z "$message_file" ]] || inputs_inside_remedy="remove them, since git add'
                 ' refuses a path inside a submodule"\n')
INSIDE_CHECK = '[[ -z "$inputs_inside" ]] \\\n'
INSIDE_FAIL = ('  || fail "untracked inside a submodule the build and the suite read, which'
               ' $src_holder does not hold, ignored or not:'
               ' [${inputs_inside//$\'\\n\'/, }]; $inputs_inside_remedy"\n')
HIDDEN_REMEDY = ("[${inputs_hidden#, }]; clear each flag with its own call, 'git update-index"
                 " --no-skip-worktree <path>' and 'git update-index --no-assume-unchanged"
                 " <path>', and re-run\"\n")
HIDDEN_FAIL_END = ("  || fail \"an index flag hides from git a file outside src/ that the build"
                   " or the suite reads, so $src_holder is not what the suite would run: "
                   + HIDDEN_REMEDY)
SUITE_FAIL = '  || fail "TESTS rule command failed"\n'


def block_of(src):
    """S404's code, from its first line to the end of its last refusal."""
    start = src.index(STRAYS)
    end = src.index(HIDDEN_FAIL_END) + len(HIDDEN_FAIL_END)
    return src[start:end]


def moved_after_the_suite(src):
    block = block_of(src)
    return [(block, ""), (SUITE_FAIL, SUITE_FAIL + block)]


def strays(old, new):
    return (STRAYS, STRAYS.replace(old, new))


S404 = {
    # The untracked files.
    # every refused row of 65, 66 and 67 passes
    "G143_inputs_untracked_unchecked": (STRAYS_CHECK, 'true \\\n'),
    # an ignored file passes (65 build-x.cpp, 67 not-a-pyc)
    "G144_inputs_ignored_pass": strays("--others", "--others --exclude-standard"),
    # a wholly untracked directory named file by file (65 directory, 67
    # not-a-pyc: named once)
    "G145_inputs_directory_file_by_file": strays(" --directory --no-empty-directory", ""),
    # an empty directory refused (67, the empty directory passes)
    "G146_inputs_empty_directory_refused": strays(" --no-empty-directory", ""),
    # tracked files listed, not untracked ones (every precondition run)
    "G147_inputs_cached_not_others": strays("--others", "--cached"),
    # modified tracked files listed, not untracked ones (65, 66)
    "G148_inputs_modified_not_others": strays("--others", "--modified"),
    # tests/ not asked (65 vector, vendored, json.pyc, build-x.cpp; 67)
    "G149_tests_unasked": strays(" tests/ ", " "),
    # tools/ not asked (65 json.py, directory, gate_copy.sh)
    "G150_tools_unasked": strays(" tools/ ", " "),
    # cmake/ not asked (65 version.h.in)
    "G151_cmake_unasked": strays(" cmake/ ", " "),
    # .clang-format-ignore not asked (66)
    "G152_clang_format_ignore_unasked": strays(" .clang-format-ignore ", " "),
    # PreLoad.cmake not asked (66)
    "G153_preload_unasked": strays(" PreLoad.cmake ", " "),
    # Platform/ not asked (66)
    "G154_platform_unasked": strays(" Platform/ ", " "),
    # tests/ asked one level deep (65 vendored)
    "G155_tests_top_level_only": strays(" tests/ ", " ':(glob)tests/*' "),
    # tests/ asked for headers only (65 vector, json.pyc)
    "G156_tests_headers_only": strays(" tests/ ", " 'tests/*.hpp' "),
    # tools/ asked for Python only (65 directory, gate_copy.sh)
    "G157_tools_python_only": strays(" tools/ ", " 'tools/*.py' "),
    # cmake/ asked for *.cmake only (65 version.h.in)
    "G158_cmake_modules_only": strays(" cmake/ ", " 'cmake/*.cmake' "),
    # Platform/ asked for *.cmake only (66 Platform: CMake probes no suffix)
    "G159_platform_modules_only": strays(" Platform/ ", " 'Platform/*.cmake' "),
    # Python's cache refused (67, the second run and both modes after)
    "G160_pycache_refused": strays(" ':(exclude,glob)**/__pycache__/*.pyc'", ""),
    # everything under __pycache__/ passed (67 not-a-pyc)
    "G161_pycache_wholly_excluded": strays("**/__pycache__/*.pyc", "**/__pycache__/**"),
    # every .pyc passed, a sourceless one among them (65 json.pyc)
    "G162_every_pyc_excluded": strays("**/__pycache__/*.pyc", "**/*.pyc"),
    # only tests/'s cache passed (67, tools/__pycache__ on the second run)
    "G163_pycache_tests_only": strays("**/__pycache__/*.pyc", "tests/__pycache__/*.pyc"),
    # the gate's own untracked copy refused (every sandbox of every part)
    "G164_self_refused": strays(" ':(exclude,literal)tools/gate.sh'", ""),
    # every copy of the gate passed (65 gate_copy.sh)
    "G165_every_gate_copy_passes": strays(":(exclude,literal)tools/gate.sh",
                                          ":(exclude,glob)tools/gate*.sh"),
    # by ref, message mode's holder (65, 66, 67 by ref: the words)
    "G166_inputs_ref_named_as_the_staged_tree": (
        STRAYS_FAIL, STRAYS_FAIL.replace("which $src_holder does not hold",
                                         "which the staged tree does not hold")),
    # by ref, message mode's remedy (the words by ref)
    "G167_inputs_ref_given_the_message_remedy": (
        STRAYS_FAIL, STRAYS_FAIL.replace("; $src_remedy",
                                         "; git add what the commit holds and remove the rest")),
    # asked under --message only (every refused row by ref)
    "G168_inputs_untracked_message_only": (
        STRAYS_CHECK, '[[ -z "$inputs_strays" || -z "$message_file" ]] \\\n'),
    # asked by ref only (every refused row under --message)
    "G169_inputs_untracked_ref_only": (
        STRAYS_CHECK, '[[ -z "$inputs_strays" || -n "$message_file" ]] \\\n'),
    # said, not refused (every refused row: GATE-DONE after the suite)
    "G170_inputs_untracked_warned": (
        STRAYS_FAIL, STRAYS_FAIL.replace("  || fail ", "  || echo ")),
    # The index flags.
    # every refused row of 68 and 69's flag passes
    "G171_inputs_hidden_unchecked": (HIDDEN_CHECK, 'true \\\n'),
    # skip-worktree alone passed (68 test_a.cpp absent and edited, .clang-format)
    "G172_inputs_skip_worktree_passes": ('S) input_flag="skip-worktree" ;;\n', ''),
    # both flags passed (68 both flags)
    "G173_inputs_both_flags_pass": (
        's) input_flag="skip-worktree, assume-unchanged" ;;\n', ''),
    # assume-unchanged alone passed (68 every assume-unchanged row, the link; 69 flag)
    "G174_inputs_assume_unchanged_passes": ('h) input_flag="assume-unchanged" ;;\n', ''),
    # both flags named as one (68 both flags: the words)
    "G175_inputs_both_named_as_one": (
        's) input_flag="skip-worktree, assume-unchanged" ;;\n',
        's) input_flag="skip-worktree" ;;\n'),
    # an absent file read as missing its blob (68 test_a.cpp absent: the reason)
    "G176_inputs_absent_not_said": (ABSENT, '    if false; then\n'),
    # a flagged file not read (68 every edited row, the link; 69 flag)
    "G177_inputs_flagged_not_read": (HASHED, '    elif false; then\n'),
    # a flagged file refused whatever it holds (68 tools/x.py untouched; 69 flag blob)
    "G178_inputs_flagged_always_refused": (HASHED, '    elif true; then\n'),
    # compared with the mode, not the blob (68 tools/x.py untouched)
    "G179_inputs_blob_misread": (BLOB_READ, '    input_blob="${input_meta%% *}"\n'),
    # flags asked everywhere (68 docs/ and adocs/data/; 41; 59 elsewhere)
    "G180_inputs_flags_everywhere": (FLAGGED_CALL, 'inputs_flagged . "" .\n'),
    # the root's files not asked (68 CMakeLists.txt, .clang-format)
    "G181_inputs_root_unasked": (FLAGGED_CALL, FLAGGED_CALL.replace(" ':(glob)*'", "")),
    # the root's pathspec read without glob magic, so `*` is every path (68
    # docs/ and adocs/data/)
    "G182_inputs_root_star_everywhere": (FLAGGED_CALL, FLAGGED_CALL.replace("':(glob)*'", "'*'")),
    # the root's *.txt only (68 .clang-format)
    "G183_inputs_root_txt_only": (FLAGGED_CALL, FLAGGED_CALL.replace("':(glob)*'", "':(glob)*.txt'")),
    # cmake/ not asked (68 cmake/arch.cmake)
    "G184_inputs_cmake_flags_unasked": (FLAGGED_CALL, FLAGGED_CALL.replace(" cmake/ ", " ")),
    # tests/ not asked (68 every tests/ row; 69, whose gitlink is under tests/)
    "G185_inputs_tests_flags_unasked": (FLAGGED_CALL, FLAGGED_CALL.replace(" tests/ ", " ")),
    # tools/ not asked (68 tools/x.py edited)
    "G186_inputs_tools_flags_unasked": (FLAGGED_CALL, FLAGGED_CALL.replace(" tools/\n", "\n")),
    # flags read on *.cpp only (68 every row but test_a.cpp's and the link; 69)
    "G187_inputs_flags_on_cpp_only": (FLAGGED_CALL, "inputs_flagged . \"\" '*.cpp'\n"),
    # a flagged link passed unread (68 tests/link.cpp)
    "G188_inputs_link_passes": (
        HASHED, '    elif [[ -L "$1/$input_path" ]]; then :\n' + HASHED),
    # no tags: `-v` dropped (68 every refused row; 69 flag)
    "G189_inputs_flags_without_v": (LISTED, LISTED.replace(" -s -v ", " -s ")),
    # no blob or mode: `-s` dropped (68 the reasons; 69, no gitlink found)
    "G190_inputs_flags_without_s": (LISTED, LISTED.replace(" -s -v ", " -v ")),
    # by ref, message mode's holder (68 every refused row by ref: the words)
    "G191_inputs_flags_ref_named_as_the_staged_tree": (
        "so $src_holder is not what the suite would run",
        "so the staged tree is not what the suite would run"),
    # asked under --message only (68 every refused row by ref)
    "G192_inputs_flags_message_only": (
        HIDDEN_CHECK, '[[ -z "$inputs_hidden" || -z "$message_file" ]] \\\n'),
    # asked by ref only (68 every refused row under --message)
    "G193_inputs_flags_ref_only": (
        HIDDEN_CHECK, '[[ -z "$inputs_hidden" || -n "$message_file" ]] \\\n'),
    # said, not refused (68 every refused row: GATE-DONE after the suite)
    "G194_inputs_flags_warned": (HIDDEN_FAIL_START, HIDDEN_FAIL_START.replace(
        "  || fail ", "  || echo ")),
    # NUL-ended entries read as one (68 every row the root's first entry hides)
    "G195_inputs_flags_without_z": (LISTED, LISTED.replace(" -z -s -v ", " -s -v ")),
    # the pathspecs from the prefix on, so an empty string is one (68: git
    # refuses it and lists nothing)
    "G196_inputs_pathspecs_from_the_prefix": (LISTED, LISTED.replace('"${@:3}"', '"${@:2}"')),
    # The submodule.
    # no gitlink collected (69 every refused row)
    "G197_modules_not_collected": (COLLECT, ""),
    # a gitlink collected without its repository's prefix (69 stray.h, whose
    # submodule is the submodule's)
    "G198_modules_collected_unprefixed": (
        COLLECT, COLLECT.replace('$inputs_modules$2$input_path', '$inputs_modules$input_path')),
    # regular files collected, not gitlinks (69 every refused row)
    "G199_modules_wrong_mode": (COLLECT, COLLECT.replace("!= 160000", "!= 100644")),
    # the submodules never asked (69 every refused row)
    "G200_modules_never_asked": (MODULE_LOOP, "while false; do\n"),
    # the list asked once, not until it is empty, so a submodule's own
    # submodule is not asked (69 stray.h)
    "G201_modules_asked_once": [
        (MODULE_LOOP, 'if [[ -n "$inputs_modules" ]]; then\n'),
        (MODULE_FLAGS + "done\n", MODULE_FLAGS + "fi\n")],
    # a checkout's gitfile taken for no checkout (every 65 to 69 row with
    # tests/doctest checked out)
    "G202_modules_gitfile_not_a_checkout": (
        MODULE_CHECKED_OUT, MODULE_CHECKED_OUT.replace("! -e ", "! -d ")),
    # files where no checkout is passed (69 every copied row)
    "G203_modules_copy_unasked": (MODULE_FILES_LOOP, "    for input_file in; do\n"),
    # an empty directory refused (69 deinit)
    "G204_modules_empty_refused": (MODULE_FILE_TEST, "      if true; then\n"),
    # a dangling link not seen (69 copied link)
    "G205_modules_dangling_link_unseen": (
        MODULE_FILE_TEST, MODULE_FILE_TEST.replace(' || -L "$input_file"', "")),
    # only links seen (69 copied doctest, .gitignore, ..x)
    "G206_modules_only_links_seen": (
        MODULE_FILE_TEST, MODULE_FILE_TEST.replace('-e "$input_file" || ', "")),
    # plain names not globbed (69 copied doctest)
    "G207_modules_plain_names_unglobbed": (
        MODULE_FILES_LOOP, MODULE_FILES_LOOP.replace(' "$input_module"/* ', " ")),
    # dotfiles not globbed (69 copied .gitignore)
    "G208_modules_dotfiles_unglobbed": (
        MODULE_FILES_LOOP, MODULE_FILES_LOOP.replace(' "$input_module"/.[!.]*', "")),
    # names led by two dots not globbed (69 copied ..x)
    "G209_modules_two_dot_names_unglobbed": (
        MODULE_FILES_LOOP, MODULE_FILES_LOOP.replace(' "$input_module"/..?*', "")),
    # the copied directory's name not joined to the list (69 copied with
    # tests/vector)
    "G210_modules_copy_unjoined": (MODULE_COPY_JOIN, MODULE_COPY_JOIN.split("\n", 1)[1]),
    # a submodule's untracked files not asked (69 vector, .doctest.h.swp, two)
    "G211_modules_untracked_unasked": (
        MODULE_STRAYS, '  input_module_strays=""\n'),
    # its ignored files passed (69 .doctest.h.swp)
    "G212_modules_ignored_pass": (
        MODULE_STRAYS, MODULE_STRAYS.replace("--others", "--others --exclude-standard")),
    # its files named without its path (69 vector, .doctest.h.swp, two)
    "G213_modules_strays_unprefixed": (
        MODULE_STRAY_NAMED, MODULE_STRAY_NAMED.replace("$input_module/$input_stray", "$input_stray")),
    # the empty line of no strays named, so every clean checkout is refused
    # (every 65 to 69 row with tests/doctest checked out)
    "G214_modules_empty_line_named": ('    [[ -n "$input_stray" ]] || continue\n', ""),
    # its strays not joined to the list (69 two)
    "G215_modules_strays_unjoined": (MODULE_STRAY_JOIN, MODULE_STRAY_JOIN.split("\n", 1)[1]),
    # a submodule's flags and its own submodules not asked (69 flag, stray.h)
    "G216_modules_flags_unasked": (MODULE_FLAGS, ""),
    # its flagged files named without its path (69 flag; stray.h)
    "G217_modules_flags_unprefixed": (
        MODULE_FLAGS, '  inputs_flagged "$input_module" "" .\n'),
    # its flagged files looked for at the superproject's root (69 flag: no
    # such file)
    "G218_inputs_absent_unprefixed": (ABSENT, ABSENT.replace('"$1/$input_path"', '"$input_path"')),
    # its flagged files hashed at the superproject's root (69 flag blob)
    "G219_inputs_hashed_unprefixed": (HASHED, HASHED.replace('git -C "$1" hash-object', "git hash-object")),
    # every check after the suite (every refused row of 65 to 69: something
    # called before the refusal)
    "G224_inputs_checked_after_the_suite": moved_after_the_suite,
    # The submodule's own refusal, the second round (finding 7).
    # unasked (69 every row refused inside the submodule)
    "G225_inside_unchecked": (INSIDE_CHECK, 'true \\\n'),
    # under --message, the superproject's remedy, which git add refuses (69
    # every inside row under --message)
    "G226_inside_message_remedy_lost": (INSIDE_REMEDY, ""),
    # removal alone by ref too (69 every inside row by ref)
    "G227_inside_removal_by_ref": (
        INSIDE_REMEDY, INSIDE_REMEDY.replace('[[ -z "$message_file" ]] || ', "")),
    # in the superproject's words (69 every inside row: the rule)
    "G228_inside_in_the_untracked_words": (INSIDE_FAIL, INSIDE_FAIL.replace(
        "untracked inside a submodule the build and the suite read",
        "untracked among what the build and the suite read outside src/")),
    # asked under --message only (69 every inside row by ref)
    "G229_inside_message_only": (
        INSIDE_CHECK, '[[ -z "$inputs_inside" || -z "$message_file" ]] \\\n'),
    # asked by ref only (69 every inside row under --message)
    "G230_inside_ref_only": (
        INSIDE_CHECK, '[[ -z "$inputs_inside" || -n "$message_file" ]] \\\n'),
    # said, not refused (69 every inside row: GATE-DONE after the suite)
    "G231_inside_warned": (INSIDE_FAIL, INSIDE_FAIL.replace("  || fail ", "  || echo ")),
    # merged into the superproject's list, as before the second round (69
    # every inside row: the rule; copied with tests/vector: named with it)
    "G232_inside_joined_to_the_strays": [
        (MODULE_COPY_JOIN, MODULE_COPY_JOIN.replace("inputs_inside", "inputs_strays")),
        (MODULE_STRAY_JOIN, MODULE_STRAY_JOIN.replace("inputs_inside", "inputs_strays"))],
    # by ref, message mode's holder (69 every inside row by ref: the words)
    "G233_inside_ref_named_as_the_staged_tree": (INSIDE_FAIL, INSIDE_FAIL.replace(
        "which $src_holder does not hold", "which the staged tree does not hold")),
    # the list never started, so set -u stops the gate at its first read
    # (every sandbox run of 65 to 69)
    "G234_inside_init_dropped": (INSIDE_INIT, ""),
}


# S404's fast check's cuts (rv/S404_review_mutants.py, 2026-12-06), under its
# ids, where they still apply after the second round: the walk's six (A01,
# A02, A06, A07, M05, M09) went with the walk; W02, W04 and W07 are in the
# docstring's "Not cut".
FLAGS3 = ('      S) input_flag="skip-worktree" ;;\n'
          '      s) input_flag="skip-worktree, assume-unchanged" ;;\n'
          '      h) input_flag="assume-unchanged" ;;\n')
REVIEW = {
    # untracked rule
    # anything flat under __pycache__/ passed (67 not-a-pyc)
    "R01_pycache_any_flat_file": strays("**/__pycache__/*.pyc'", "**/__pycache__/*'"),
    # the self exclusion widened to tools/*.sh (65 gate_copy.sh)
    "R02_self_widened_to_tools_sh": strays(":(exclude,literal)tools/gate.sh",
                                           ":(exclude,glob)tools/*.sh"),
    # the cache exclusion at the root's level only (67)
    "R03_pycache_root_level_only": strays("':(exclude,glob)**/__pycache__/*.pyc'",
                                          "':(exclude,glob)__pycache__/*.pyc'"),
    # ignored files only (65, 66, 67)
    "R04_ignored_files_only": strays("--others --directory",
                                     "--others --ignored --exclude-standard --directory"),
    # cmake/ asked at its top level only (65 cmake-sub)
    "R05_cmake_top_level_only": strays(" cmake/ .clang-format-ignore",
                                       " ':(glob)cmake/*' .clang-format-ignore"),
    # tools/ asked at its top level only (65 directory)
    "R06_tools_top_level_only": strays(" tools/ cmake/ ", " ':(glob)tools/*' cmake/ "),
    # flag reading
    # the mode read as the tag (68, 69 flag)
    "F01_mode_read_from_the_tag": (
        '    input_tag="${input_meta%% *}"\n    input_meta="${input_meta#* }"\n',
        '    input_tag="${input_meta%% *}"\n'),
    # unflagged entries read too (every sandbox run)
    "F02_unflagged_entries_read": ("      *) continue ;;\n",
                                   '      *) input_flag="unflagged" ;;\n'),
    # skip-worktree and assume-unchanged named for each other (68, 69 flag)
    "F03_flag_names_swapped": (FLAGS3, FLAGS3.replace(
        'S) input_flag="skip-worktree"', 'S) input_flag="X"').replace(
        'h) input_flag="assume-unchanged"', 'h) input_flag="skip-worktree"').replace(
        'S) input_flag="X"', 'S) input_flag="assume-unchanged"')),
    # the blob refused and an edit passed (68, 69 flag)
    "F04_blob_refused_edit_passed": (
        'hash-object -- "$input_path")" != "$input_blob" ]]',
        'hash-object -- "$input_path")" == "$input_blob" ]]'),
    # a submodule's flags read under doctest/ only (69 flag)
    "F05_module_flags_doctest_dir_only": (
        MODULE_FLAGS, '  inputs_flagged "$input_module" "$input_module/" doctest/\n'),
    # the superproject's flags skipped, its gitlinks still collected (68)
    "F06_superproject_flags_skipped": (COLLECT, COLLECT + '    [[ -n "$2" ]] || continue\n'),
    # a submodule's flags skipped, its gitlinks still collected (69 flag)
    "F07_module_flags_skipped_nested_kept": (
        COLLECT, COLLECT + '    [[ -z "$2" ]] || continue\n'),
    # a submodule's own gitlinks not collected (69 stray.h, deep not checked
    # out)
    "F08_nested_modules_not_collected": (
        COLLECT, COLLECT.replace('!= 160000 ]]', '!= 160000 || -n "$2" ]]')),
    # the root's dotfiles' flags not asked (68 .clang-format,
    # .clang-format-ignore)
    "F09_root_dotfiles_unasked": (FLAGGED_CALL, FLAGGED_CALL.replace(
        "':(glob)*'", "':(glob)[!.]*'")),
    # submodule
    # only a gitfile taken for a checkout (69 .git directory)
    "W01_gitfile_only_is_a_checkout": (
        MODULE_CHECKED_OUT, MODULE_CHECKED_OUT.replace("! -e ", "! -f ")),
    # a submodule's empty directories refused (69 empty directory)
    "W03_module_empty_dirs_refused": (
        MODULE_STRAYS, MODULE_STRAYS.replace(" --no-empty-directory", "")),
    # the copy check sees regular files only (69 copied doctest, link)
    "W05_copy_regular_files_only": (
        MODULE_FILE_TEST, '      if [[ -f "$input_file" ]]; then\n'),
    # a submodule's untracked files asked by ref only (69 every inside row
    # under --message but the copied)
    "W09_module_strays_ref_only": (MODULE_STRAYS, MODULE_STRAYS.replace(
        '"$(git -C', '"$([[ -n "$message_file" ]] || git -C')),
    # lists and words
    # the superproject's list unjoined (65 two)
    "M01_strays_unjoined": (STRAYS_FAIL, STRAYS_FAIL.replace(
        "[${inputs_strays//$'\\n'/, }]", "[$inputs_strays]")),
    # the hidden list keeps its leading comma (68, 69 flag)
    "M02_hidden_leading_comma": (HIDDEN_REMEDY, HIDDEN_REMEDY.replace(
        "[${inputs_hidden#, }]", "[$inputs_hidden]")),
    # `inputs_hidden=""` dropped (every sandbox run: set -u)
    "M03_hidden_init_dropped": ('inputs_hidden=""\n', ""),
    # `inputs_modules=""` dropped (every sandbox run: set -u)
    "M04_modules_init_dropped": ('inputs_modules=""\n', ""),
    # the flag refusal's remedy dropped (68, 69 flag)
    "M07_hidden_remedy_dropped": (HIDDEN_REMEDY, '[${inputs_hidden#, }]"\n'),
}


def gate_mutants():
    """S400's set as its own script builds it, then S404's and its fast
    check's: a refusal for a name reused."""
    gate = S400_MODULE.gate_mutants()
    for more in (S404, REVIEW):
        overlap = sorted(set(gate) & set(more))
        if overlap:
            raise SystemExit("S404 reuses earlier names %s" % overlap)
        gate.update(more)
    return gate


def append(line):
    """A cut that adds a line to the working file and leaves the index."""
    def cut(tree):
        with open(os.path.join(tree, ".clang-format-ignore"), "a") as handle:
            handle.write(line)
    return cut


def git_rm(*options):
    def cut(tree):
        subprocess.run(["git", "-C", tree, "rm", "-q"] + list(options)
                       + ["--", ".clang-format-ignore"], check=True)
    return cut


# The root's .clang-format-ignore (D-d's ruling): held by the gate test's
# case 70, not by the gate, so each cut is a tree, not a script.
ROOT = {
    # gone from the index and the tree (70: not in the index)
    "C01_root_ignore_removed": git_rm("-f"),
    # a pattern line (70: a pattern; and the sandbox's check passes)
    "C02_root_ignore_pattern": append("tests/*\n"),
    # untracked, the file kept (70: not in the index)
    "C03_root_ignore_untracked": git_rm("--cached"),
    # a pattern line indented, which clang-format trims (70: a pattern)
    "C04_root_ignore_indented_pattern": append("  src/*\n"),
}
ROOT_CLONE_FILES = ("tools/gate.sh", "tests/test_gate_script.sh", "clang-format.sh",
                    ".clang-format-ignore")


def root_row(name, outdir):
    """A clone of this repository at HEAD, sharing its objects, with
    ROOT_CLONE_FILES copied from the working tree and the root file staged,
    the cut applied; the `inputs` part run in it. Removed after."""
    tree = os.path.abspath(os.path.join(outdir, name))
    head = subprocess.check_output(["git", "rev-parse", "HEAD"],
                                   universal_newlines=True).strip()
    subprocess.run(["git", "clone", "-q", "--shared", "--no-checkout", os.getcwd(), tree],
                   check=True)
    try:
        subprocess.run(["git", "-C", tree, "checkout", "-q", "--detach", head], check=True)
        for name_ in ROOT_CLONE_FILES:
            shutil.copy(name_, os.path.join(tree, name_))
        subprocess.run(["git", "-C", tree, "add", "--", ".clang-format-ignore"], check=True)
        ROOT[name](tree)
        code, out = S359_MODULE.run(
            ["bash", "tests/test_gate_script.sh", os.path.join(tree, "tools", "gate.sh"),
             "inputs"], tree)
    finally:
        shutil.rmtree(tree)
    return (S359_MODULE.red(code, S359_MODULE.case_numbers(out, r"^FAIL: (\d+)")),)


def substitutions(cut, src):
    if callable(cut):
        return cut(src)
    if isinstance(cut, list):
        return cut
    return [cut]


def write_mutants(outdir):
    """Every cut written to `outdir`, gate.sh's as <name>.sh and ledger.py's
    as <name>.py: [(name, kind, path)], or a refusal for an anchor that is not
    found exactly once when it is applied."""
    written = []
    for target, kind, mutants in (("tools/gate.sh", "gate", gate_mutants()),
                                  ("tools/ledger.py", "ledger", S359_MODULE.LEDGER)):
        src = open(target).read()
        for name, cut in sorted(mutants.items()):
            text = src
            for old, new in substitutions(cut, src):
                found = text.count(old)
                if found != 1:
                    raise SystemExit("anchor for %s appears %d times in %s, not once"
                                     % (name, found, target))
                text = text.replace(old, new)
            path = os.path.abspath(os.path.join(
                outdir, name + (".sh" if kind == "gate" else ".py")))
            with open(path, "w") as handle:
                handle.write(text)
            written.append((name, kind, path))
    for name in sorted(ROOT):
        written.append((name, "root", None))
    return written


def s400_table():
    """{name: (first column, second column)} from S400_script_mutants.txt,
    each cell a set of the cases or tests it names."""
    here = os.path.dirname(os.path.abspath(__file__))
    rows = {}
    with open(os.path.join(here, "S400_script_mutants.txt")) as handle:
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
# S404, %(date)s: adocs/data/S404_script_mutants.py's %(total)d cuts at the tree
# that completed S404. %(gates)d to tools/gate.sh -- S400's 142, loaded from its
# file with every anchor where S400 left it, S404's G143 to G234 less G220 to
# G223 (retired with the walk above the checkout), and S404's fast check's
# %(review)d under its ids -- each run against tests/test_gate_script.sh, every
# part, and tests/test_audit_gate_script.sh; %(roots)d to the root's
# .clang-format-ignore, each in a clone against the gate test's `inputs` part;
# %(ledgers)d to tools/ledger.py, S359's, each run in a clone against
# tests/test_ledger.py and test_gate_script.sh's `standing` part. A mutant is
# killed when a test it runs against prints a FAIL or ERROR line or exits
# non-zero; the columns are the cases, or the tests, that did. The script's
# docstring and each entry say what is cut and which case is meant to kill
# it. Written whole, %(jobs)d at a time in %(minutes)d min, by
#
#   CLANG_FORMAT_MAJOR=22 python3 adocs/data/S404_script_mutants.py <outdir> \\
#       --run %(jobs)d > adocs/data/S404_script_mutants.txt
#
# %(killed)d of %(total)d killed. S400's %(s400)d rows: %(s400_verdict)s.
#
# Not cut, equivalent on every tree a case or a checkout holds (the
# docstring says why): S400's R13 and R14 in S404's flag reading, the
# __pycache__ exclusion without glob magic, the self exclusion without
# literal magic, the fast check's W07 (one submodule); nor its W02 and W04,
# the same paths named in other words.
#
# S400's G128's kill depends on load (case 64's 3 s deadline can end the hung
# binary before the trap does), so "killed" holds that row only at this
# run's load: it survived S404's first run (six jobs, load near 7) and once in
# its second fast check's sample (four jobs, nice 10, load 4.4 to 5.0), and
# died in 11 of 11 and 7 of 7 runs by hand. S405's amendment (8) owns it.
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
            elif kind == "root":
                futures[pool.submit(root_row, name, outdir)] = (name, kind)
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
        if kind == "root":
            first, = results[(name, kind)]
            alive = first == "-"
            killed += not alive
            lines.append("%-42s %-9s test_gate_script inputs: %s"
                         % (name, "SURVIVED" if alive else "killed", first))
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
    table = s400_table()
    short = []
    for name, (first_cases, second_cases) in sorted(table.items()):
        kind = "gate" if name.startswith("G") else "ledger"
        first_now, second_now = (set(cell.split()) for cell in results[(name, kind)])
        if not first_cases <= first_now or not second_cases <= second_now:
            short.append(name)
    print(HEADER % {
        "date": time.strftime("%Y-%m-%d"), "total": len(written),
        "gates": len(gates), "ledgers": len(ledgers), "jobs": jobs,
        "review": len(REVIEW), "roots": len(ROOT),
        "minutes": round((time.time() - started) / 60.0), "killed": killed,
        "s400": len(table),
        "s400_verdict": ("each red on every case and test S400's table names"
                         if not short else "short of S400's table: %s" % ", ".join(short)),
    }, end="")
    print("\n".join(lines))
    return 0 if killed == len(written) and not short else 1


def main():
    args = sys.argv[1:]
    if len(args) not in (1, 3) or (len(args) == 3 and (
            args[1] != "--run" or not args[2].isdigit() or int(args[2]) < 1)):
        print("usage: S404_script_mutants.py <outdir> [--run <jobs>]",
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
