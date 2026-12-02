"""Mop-up switched off, S369.

One mutant over tests/test_conversion.cpp, which plays two won starts, rook and
two bishops against a bare king, engine against engine at 100000 nodes a move
with no adjudication, and asserts the mate inside the fifty-move rule:

  MU01  mop-up's six weights at zero, the     "the engine mates a bare king with
        tree S369 started from: no drive of   a rook inside the fifty-move
        the bare king to the edge, no pull    rule" and "... with two bishops
        of the kings together                 ...": both games run to the
                                              fifty-move rule, 100 plies

With MU01 applied the engine plays 97d86ff's games on the two starts, which is
how they were picked (adocs/data/S369_conversion_guard.py, its reading in
adocs/data/S369_guard.txt). The suite kills it elsewhere too: every anchor with
a bare king against a rook or a queen and "mop-up is live at the shipped
weights" read mop-up's share.

The list is data: `m` is bound by tools/mutation_check.py, which execs this
file. `old` must occur exactly once in `file`. `expected` is "killed" unless a
person has argued the mutant behaviourally equivalent, which no tool decides.

Ids are never reused: MU is this file's own prefix, and no file in
tools/mutants/ has used it, on any branch (`git log --all -p --
tools/mutants`).
"""

m("MU01_mopup_weights_zero", "src/evaluation.cpp", "eval",
  'mop-up\'s three linear pairs at zero, its identity: a bare king is not driven '
  'to the edge and the kings are not brought together, and the engine draws '
  'won endings by the fifty-move rule where nobody adjudicates',
  ("constexpr int mopup_mg[MOPUP_FEATURE_COUNT] = {96, 149, 0};",
   "constexpr int mopup_mg[MOPUP_FEATURE_COUNT] = {0, 0, 0};"),
  ("constexpr int mopup_eg[MOPUP_FEATURE_COUNT] = {15, 13, 6};",
   "constexpr int mopup_eg[MOPUP_FEATURE_COUNT] = {0, 0, 0};"),
  origin="S369")
