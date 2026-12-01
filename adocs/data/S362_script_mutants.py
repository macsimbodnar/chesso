#!/usr/bin/env python3
"""S362: the cuts to tools/gate.sh that tests/test_gate_script.sh and
tests/test_audit_gate_script.sh must be observed red under. G01 to G27 are the
step's own; G28 to G30 are the three of nine the coordinator's fast check
planted that survived them, and G31 to G35 cut what the step added after it.

Shell-script mutants of `tools/gate.sh`, not `src/` ones, so they are outside
the `tools/mutants/` registry `tools/mutation_check.py` drives -- that tool
refuses a mutant whose file is outside src/ and judges one by the C++ fast
suite and the bench signature, neither of which reads gate.sh -- and nothing
is built. adocs/data/S197_script_mutants.py and S298_script_mutants.py are the
same form for tools/gate_extra.sh.

    python3 adocs/data/S362_script_mutants.py <outdir>
    for m in <outdir>/*.sh; do
        bash tests/test_gate_script.sh "$m" > /dev/null 2>&1 \\
            && bash tests/test_audit_gate_script.sh "$m" > /dev/null 2>&1 \\
            || echo "killed $m"
    done

Run from the repository root. Every substitution must appear exactly once in
`tools/gate.sh`, so a cut whose anchor has moved is a hard error rather than
a silently skipped mutant. G01 is 2026-12-01_tools_methods-F03's own cut, the
audit's `sed '158,163d'`, anchored on the text of those lines rather than on
their numbers, which S362 moved. Each entry names the case meant to kill it;
the kill table of the completing tree is S362_script_mutants.txt beside this.
"""

import os
import sys

SUITE = (
    'cmake --build build -j8 \\\n'
    '  && ctest --test-dir build -L fast --output-on-failure --no-tests=error \\\n'
    '  && cmake --build build-tune -j8 \\\n'
    '  && ctest --test-dir build-tune -L fast --output-on-failure --no-tests=error \\\n'
    '  && ./clang-format.sh --check \\\n'
    '  || fail "TESTS rule command failed"\n')

MUTANTS = {
    # F03: the TESTS rule's whole command deleted, the audit's cut (cases 25,
    # 26, 27 here; case 1 of the audit test)
    "G01_no_suite": (SUITE, ''),
    # the suite run but its status thrown away (case 26)
    "G02_suite_unchecked": (
        '  || fail "TESTS rule command failed"\n',
        '  || true\n'),
    # one directory lost: the tune build not built (cases 25, 26)
    "G03_no_tune_build": (
        '  && cmake --build build-tune -j8 \\\n', ''),
    # the tune build's suite not run (cases 25, 26; audit case 1)
    "G04_no_tune_suite": (
        '  && ctest --test-dir build-tune -L fast --output-on-failure'
        ' --no-tests=error \\\n', ''),
    # the shipping build's suite not run (cases 25, 26)
    "G05_no_build_suite": (
        '  && ctest --test-dir build -L fast --output-on-failure'
        ' --no-tests=error \\\n', ''),
    # the format check dropped (cases 25, 26)
    "G06_no_format": ('  && ./clang-format.sh --check \\\n', ''),
    # F10: an empty label green again, in each directory (cases 25, 27)
    "G07_build_no_tests_pass": (
        'ctest --test-dir build -L fast --output-on-failure --no-tests=error',
        'ctest --test-dir build -L fast --output-on-failure'),
    "G08_tune_no_tests_pass": (
        'ctest --test-dir build-tune -L fast --output-on-failure --no-tests=error',
        'ctest --test-dir build-tune -L fast --output-on-failure'),
    # F10: the caches not read at all (case 28)
    "G09_no_cache_check": (
        'cache_or_fail build OFF\ncache_or_fail build-tune ON\n', ''),
    # F10: the build type not compared (case 28, the Debug and RelWithDebInfo
    # rows)
    "G10_build_type_unchecked": (
        '  [[ "$type" == "Release" ]] \\\n', '  true \\\n'),
    # F10: CHESSO_TUNE not compared (case 28, the `build Release ON` and
    # `build-tune Release OFF` rows)
    "G11_tune_unchecked": (
        '  [[ "$tune" == "$want" ]] \\\n', '  true \\\n'),
    # F07: message mode detects renames again (case 29; audit case 2)
    "G12_renames_in_message_mode": (
        'added="$(git diff --cached --raw --no-abbrev --no-renames --diff-filter=AMT)"',
        'added="$(git diff --cached --raw --no-abbrev --diff-filter=AMT)"'),
    # F08: the first result block read instead of the last (cases 30, 32)
    "G13_first_result_block": (
        '''results_n="$(grep -n '^Results of ' "$log_path" | tail -n 1 | cut -d: -f1 || true)"''',
        '''results_n="$(grep -n '^Results of ' "$log_path" | head -n 1 | cut -d: -f1 || true)"'''),
    # F08: each comparison dropped in turn (case 31, the field named; audit
    # case 4 for the Elo, the LLR and the verdict)
    "G14_no_elo": ('  agree "Elo" "$b_elo" "$l_elo"\n', ''),
    "G15_no_elo_error": ('  agree "Elo error" "$b_elo_err" "$l_elo_err"\n', ''),
    "G16_no_nelo": ('  agree "nElo" "$b_nelo" "$l_nelo"\n', ''),
    "G17_no_nelo_error": ('  agree "nElo error" "$b_nelo_err" "$l_nelo_err"\n', ''),
    "G18_no_llr": ('  agree "LLR" "$b_llr" "$l_llr"\n', ''),
    "G19_no_llr_lower": ('  agree "LLR lower bound" "$b_llr_lo" "$l_llr_lo"\n', ''),
    "G20_no_llr_upper": ('  agree "LLR upper bound" "$b_llr_hi" "$l_llr_hi"\n', ''),
    "G21_no_verdict": (
        '  [[ "$b_verdict" == "$l_verdict" ]] \\\n', '  true \\\n'),
    "G22_no_n": ('  agree "N" "$b_n" "$l_n"\n', ''),
    "G23_no_w": ('  agree "W" "$b_w" "$l_w"\n', ''),
    "G24_no_l": ('  agree "L" "$b_l" "$l_l"\n', ''),
    "G25_no_d": ('  agree "D" "$b_d" "$l_d"\n', ''),
    "G26_no_pentanomial": (
        '  [[ "${b_ptnml// /}" == "${l_ptnml// /}" ]] \\\n', '  true \\\n'),
    # F08: an H0 log read as no verdict, so a true H0 block is refused (case 33
    # does not reach it; audit case 3, the precondition, is the one that does)
    "G27_verdict_h1_only": (
        "  re_log_verdict='completed - (H[01]) was accepted'",
        "  re_log_verdict='completed - (H1) was accepted'"),
    # The three the coordinator's fast check planted that survived G01 to G27.
    # F08: the shas looked for anywhere in the log, not on its last result's
    # line (case 35)
    "G28_shas_anywhere_in_log": (
        'vs ref-$ref_sha( |\\$)" <<< "$results_line" \\\n',
        'vs ref-$ref_sha( |\\$)" "$log_path" \\\n'),
    # F08: the verdict searched over the whole log, not below the last result
    # (case 34)
    "G29_verdict_anywhere_in_log": (
        'line="$(grep -m 1 -E "$re_log_verdict" <<< "$final" || true)"',
        'line="$(grep -m 1 -E "$re_log_verdict" "$log_path" || true)"'),
    # F10: an unreadable CHESSO_TUNE, empty or IGNORE, read as on (case 28,
    # its two rows)
    "G30_unreadable_tune_is_on": (
        '    *) fail "$dir/ carries CHESSO_TUNE=[$tune] in $cache, which is neither'
        ' on nor off; remove $dir/ and configure it as DEV_MANUAL.md\'s Build'
        ' section gives" ;;',
        '    *) tune=ON ;;'),
    # What the fast check asked for next, each cut once.
    # F08: the `{e0, e1}` pair not compared (case 31, its two rows)
    "G31_no_elo0": ('  agree "elo0" "$b_elo0" "$l_elo0"\n', ''),
    "G32_no_elo1": ('  agree "elo1" "$b_elo1" "$l_elo1"\n', ''),
    # a submodule pointer sized like a blob again (case 36)
    "G33_gitlink_sized": ('  [[ "$mode" != "160000" ]] || continue\n', ''),
    # a type change dropped again in message mode (case 37)
    "G34_type_change_dropped": (
        'added="$(git diff --cached --raw --no-abbrev --no-renames --diff-filter=AMT)"',
        'added="$(git diff --cached --raw --no-abbrev --no-renames --diff-filter=AM)"'),
    # F10: the cache's source directory not compared (case 28, the `other`
    # and `gone` rows)
    "G35_any_source_directory": (
        '  [[ -n "$home_physical" && "$home_physical" == "$repo_physical" ]] \\\n',
        '  true \\\n'),
}


def main():
    if len(sys.argv) != 2:
        print("usage: S362_script_mutants.py <outdir>", file=sys.stderr)
        return 2
    outdir = sys.argv[1]
    os.makedirs(outdir, exist_ok=True)
    src = open("tools/gate.sh").read()
    for name, (old, new) in sorted(MUTANTS.items()):
        found = src.count(old)
        if found != 1:
            print("anchor for %s appears %d times, not once" % (name, found),
                  file=sys.stderr)
            return 1
        path = os.path.join(outdir, name + ".sh")
        with open(path, "w") as handle:
            handle.write(src.replace(old, new))
    print("wrote %d mutants to %s" % (len(MUTANTS), outdir))
    return 0


if __name__ == "__main__":
    sys.exit(main())
