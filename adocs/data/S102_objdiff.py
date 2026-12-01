#!/usr/bin/env python3
"""S102's object-code half of INV-6: two builds of src/evaluation.cpp.o, the
parent's and the landing's, compared function by function once the padding is
taken out. adocs/data/S124_objdiff.py's form and normalisation, unchanged but
for the names S102 adds. Standard library and binutils' objdump only.

    S102_objdiff.py PARENT.o LANDING.o

Normalised away, and nothing else: the `cs`/`ds`/`ss`/`es` prefixes and the
alignment nops the padding adds, each instruction's own address, the addresses
and offsets of branch and call targets, and runs of whitespace.

Exit 0 when every function the search reaches is identical. Exempted, every
one a collecting instantiation or an accessor no search path calls (each is
defined in src/evaluation.cpp and called from no other file under src/; the
tests and tools read them), with the reason each moves at S102's landing:

  S124's list, unchanged: evaluate_mobility_and_king_safety<true>,
    threat_terms<true>, king_safety_features, evaluate_expensive_terms,
    threat_family_counts, king_danger_counts, endgame_family_counts,
    endgame_cell, mopup_counts.
  pawn_pass<true> and outside_pawn_terms<true>: the collecting pass and the
    collecting outside terms compute S102's counts whatever the weights, so
    they grow by them; g++ emitted both out of line once they did.
  evaluate_pawns: the collecting passes' shared helper, which g++ then inlined
    into its six callers, so it is gone and they differ: passed_pawn_counts,
    pawn_structure_counts, piece_placement_counts, passed_pawn_sets,
    passer_family_counts, structure_family_counts.
  outpost_space_counts and pawn_entry_collected: S102's two new accessors.

The search's pawn_pass<false>, outside_pawn_terms<false> (inlined where it is
called), evaluate(), evaluate_lazy() and evaluate_cheap() are not exempted.
"""

import re
import subprocess
import sys

COLLECTING = re.compile(r"^(int evaluate_mobility_and_king_safety<true>|"
                        r"void threat_terms<true>|king_safety_features|"
                        r"evaluate_expensive_terms|threat_family_counts|"
                        r"king_danger_counts|endgame_family_counts|"
                        r"endgame_cell|mopup_counts|"
                        r"void pawn_pass<true>|void outside_pawn_terms<true>|"
                        r"evaluate_pawns|passed_pawn_counts|"
                        r"pawn_structure_counts|piece_placement_counts|"
                        r"passed_pawn_sets|passer_family_counts|"
                        r"structure_family_counts|outpost_space_counts|"
                        r"pawn_entry_collected)\(")


def functions(obj):
    text = subprocess.run(["objdump", "-d", "--no-show-raw-insn", "-C", obj],
                          capture_output=True, text=True, check=True).stdout
    name = None
    out = {}
    for line in text.splitlines():
        m = re.match(r"^[0-9a-f]+ <(.*)>:$", line)
        if m:
            name = m.group(1)
            out[name] = []
            continue
        m = re.match(r"^\s+[0-9a-f]+:\s+(.*)$", line)
        if not m or name is None:
            continue
        ins = re.sub(r"\s+#.*$", "", m.group(1).strip())
        ins = re.sub(r"^((cs|ds|ss|es) )+", "", ins)
        if re.match(r"^(nop|xchg\s+%ax,%ax|data16)", ins):
            continue
        ins = re.sub(r"\b[0-9a-f]+ <", "<", ins)
        ins = re.sub(r"\+0x[0-9a-f]+>", ">", ins)
        ins = re.sub(r"\s+", " ", ins)
        out[name].append(ins)
    return out


def main(argv):
    if len(argv) != 2:
        print(__doc__.strip().splitlines()[5].strip())
        return 2
    parent, landing = functions(argv[0]), functions(argv[1])
    bad = []
    for name in sorted(set(parent) | set(landing)):
        a, b = parent.get(name), landing.get(name)
        if a is None:
            verdict = "new"
        elif b is None:
            verdict = "gone"
        else:
            verdict = "identical" if a == b else "differs"
        print("  %-10s %5s %5s  %s" % (verdict, "-" if a is None else len(a),
                                        "-" if b is None else len(b), name))
        if verdict != "identical" and not COLLECTING.match(name):
            bad.append(name)
    if bad:
        print("NOT INV-6: a function the search reaches differs: " +
              "; ".join(bad))
        return 1
    print("every function the search reaches is identical modulo padding")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
