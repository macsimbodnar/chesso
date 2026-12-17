#!/usr/bin/env python3
"""Recompute the suite's absolute evaluation anchors from a weight set, by hand.

A second implementation of evaluate() for the pinned positions, written from the
specification in src/evaluation.cpp rather than by calling the engine: an anchor
copied from the thing it anchors asserts nothing (S028).

The feature vectors below are hand-derived and do not depend on the weights, so
running this against the weights the engine ships must reproduce every value the
suite asserts today. That is the check that the derivation is right; the same run
against a fitted header then gives the new anchors.

Usage: S192_anchors.py [emitted.hpp]     no argument means the shipped weights

With no argument it reads the shipped weights and exits 1 on any mismatch, so
"10 of 10 reproduced" is the statement that the derivation is still right. With
a fitted header it prints "got (was old)" and exits 0: that run is what supplies
the new anchors after a refit.

Was .tuning/anchors.py until S192, which moved it here, computed the repository
root from __file__ instead of hard-coding it, and named each anchor by the
TEST_CASE that asserts it instead of by a line number (DEC-135, DEC-142).
"""
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# index 0 is a8, 63 is h1
def sq(name):
    return (8 - int(name[1])) * 8 + "abcdefgh".index(name[0])


PAWN, KNIGHT, BISHOP, ROOK, QUEEN, KING = range(6)

# The mobility tables by the type index the `mobility` entries carry, knight 0
# to queen 3 (src/evaluation.cpp, S121).
MOBILITY_TABLES = ("knight", "bishop", "rook", "queen")

# S121's count (src/evaluation.hpp): a `mobility` count below is the squares
# the piece attacks that hold no own piece and that no enemy pawn attacks (P1),
# and for a pinned piece only those on its pin line (P3). The pin rule moves
# none of these counts: no piece stands alone between its own king and an
# enemy slider, walked by hand. Until S121's close these counts were keyed by
# the screen's parts mask, read from src/evaluation.hpp's `#define
# S121_PARTS`; the fold kept mask 5's (adocs/data/S121_parts.patch is the
# masked form).

KS = {  # king_safety_feature_t's order
    "KNIGHT_ATT": 0,
    "BISHOP_ATT": 1,
    "ROOK_ATT": 2,
    "QUEEN_ATT": 3,
    "ZONE_ATTACKS": 4,
    "SHIELD_NEAR": 5,
    "SHIELD_FAR": 6,
    "OPEN_FILE": 7,
    "HALF_OPEN_FILE": 8,
}

# Every count below was derived by hand from the position and is White relative
# where a sign appears:
#
#  men        both sides' knights, bishops, rooks and queens; the phase is
#             their sum in src/eval_tables.hpp's phase_value, clamped to
#             src/evaluation.hpp's GAME_PHASE_MAX, read from the tree like the
#             weights
#  psqt       (type, square, sign); Black's pieces read the mirrored square
#  material   (name, signed count)
#  passed     bucket -> signed count
#  structure  isolated, doubled, backward, White minus Black; since S125's close
#             backward holds no isolated pawn, which moves no anchor here: no
#             case has a pawn whose stop an enemy pawn attacks
#  placement  pair, rook open, rook half open, White minus Black (rook seventh was
#             a fourth until S134 folded it into the rook table, DEC-090)
#  family     S123's passed pawn family (src/evaluation.hpp): array name ->
#             {own-rank index: signed count}, White minus Black; a king
#             distance's count is the summed distance. Every case states it,
#             an empty dict where no pawn stands; at S123's landing every weight
#             was zero, so these counts moved no anchor; at its candidate, the
#             screen's ABC fit, they move the two cases with pawns, the pawn on
#             e2 99 -> 109 and Re8 181 -> 196 (adocs/data/S123_goldens.txt)
#  structure_family  S125's pawn structure family (src/evaluation.hpp): array
#             name -> {cell: signed count}, White minus Black, the cells the
#             weights' (a file cell is the file less one, a rank cell the own
#             rank less the table's first). Every case states it, an empty
#             dict where no pawn stands; at S125's landing every weight was
#             zero, so these counts moved no anchor; at its candidate, the
#             screen's 02567 fit, they and the three flats' refit move the two
#             cases with pawns, the pawn on e2 109 -> 107 and Re8 196 -> 199
#             (adocs/data/S125_goldens.txt). isolated_backward, weighted by
#             S125's close, counts no pawn in any case here
#  threats    S101's threat family (src/evaluation.hpp): array name -> {cell:
#             signed count}, White minus Black, summed into mobility's pair. Every
#             case states it, and every case's is empty: no case here holds a man
#             any cell counts, read off the engine's threat_family_counts() and the
#             walk on all twelve FENs at S101's landing, so no anchor moves with the
#             family's weights
#  mobility   (type, attacked squares not occupied by own pieces nor attacked
#             by an enemy pawn, sign); since S121 the count picks the piece's
#             cell of its type's table, which is what the piece scores, and is
#             no longer multiplied by anything
#  attackers  (type, zone-attack incidences, sign of the *defender*)
#  shelter    per colour: the shield and file counts of that king
#  danger     S122's king safety family (src/evaluation.hpp), per colour, each
#             count that king's own and positive, the attacker the other side:
#             checks by knight, bishop, rook and queen on empty targets, weak
#             zone squares, zone squares its knights and bishops attack, and
#             the storm's cells. The linear groups score White's king's count
#             less Black's; the curve reads each king's counts with the
#             attackers and incidences above, and T(x) = max(0, x)^2 / 2048,
#             truncating, of White's king comes off White's score, Black's
#             onto it, in each half before the one taper. Every case states
#             it; at S122's landing every weight but the curve's constant was
#             zero and both kings' x the constant, so no anchor moved; at
#             DEC-353's 1245 fit the cases with a piece bearing on a king move:
#             the rook on d1 590 -> 585, the queen 1021 -> 1023, Re8 199 -> 247,
#             Kh7 -603 -> -573 and the quiet evasion -541 -> -521
#             (adocs/data/S122_goldens.txt)
#  mopup      S124's mop-up (src/evaluation.hpp): None outside its domain, else
#             (the side with men, centre, kings, corner), that side's own
#             counts, signed for it into stage one's pair
#  cells      S124's scale factor: the cell White's being the strong side
#             selects and Black's, None for no cell, read off the counts by
#             src/evaluation.hpp's definitions in their order; score() picks
#             by E1's sign at the weights read. Every case states both; at
#             S124's landing every cell was at F and mop-up at zero, so no
#             anchor moved. Taken into the tree by S369 from S124's part A
#             (adocs/data/S124_partA_candidate.diff), it reproduced all ten at
#             97d86ff's weights first; with mop-up shipped by S369, every cell
#             at F, mop-up moves every case with a lone king against a rook or
#             a queen: the rook on d1 585 -> 820 (cheap 578 -> 813), the queen
#             1023 -> 1358, Kh7 -573 -> -706 and the quiet evasion -521 -> -710,
#             no case's E1 picking a cell (adocs/data/S369_goldens.txt). S126's
#             refit, every shipped constant fitted at once, reproduced all ten at
#             20a120a's weights first and moved nine on the pasted tree: the pawn
#             on e2 107 -> 106, the knight 283 -> 254, the bishop 353 -> 314, the
#             rook on d1 820 -> 777 (cheap 813 -> 814), the queen 1358 -> 1347,
#             Re8 247 -> 271, Kh7 -706 -> -628 and the quiet evasion -710 -> -679
#             (adocs/data/S126_goldens.txt section 1); the anchors here moved to
#             them at S126's landing, 2026-12-11 (section 15)
CASES = [
    dict(
        title="pawn on e2",
        fen="4k3/8/8/8/8/8/4P3/4K3 w - - 0 1",
        anchors={"evaluate": 106},   # test_evaluation.cpp "each piece is worth what the tables say"
        stm="w",
        men=(0, 0, 0, 0),
        material=[("PAWN", 1)],
        psqt=[(PAWN, sq("e2"), 1), (KING, sq("e1"), 1), (KING, sq("e1"), -1)],
        passed={0: 1},  # no black pawns at all, so e2 passes: 6 - (52 >> 3) = 0
        # S123: e2 is a passer on its own second rank (index 0); e3 is empty
        # and no black piece but the king on e8 stands, so it is free and safe;
        # e1 is two from e3, e8 five
        family={"passed_free": {0: 1}, "passed_safe": {0: 1},
                "passed_king_own": {0: 2}, "passed_king_enemy": {0: 5}},
        # S125: e2 is isolated on the e file (cell 3), so weak, and no black
        # pawn stands ahead on its file, so unopposed; nothing attacks e3
        structure_family={"isolated_file": {3: 1}, "weak_unopposed": {0: 1}},
        threats={},  # S101's family: no man attacked
        structure=(1, 0, 0),  # isolated: no white pawn on d or f
        placement=(0, 0, 0),
        mobility=[],
        attackers=[],
        # White's own pawn closes the e file, so d and f are open for him; for
        # Black the same file holds an enemy pawn, so it is half open
        shelter={"w": {"SHIELD_NEAR": 1, "OPEN_FILE": 2},
                 "b": {"OPEN_FILE": 2, "HALF_OPEN_FILE": 1}},
        # S122: no piece of either side, so no check and no defender; White's
        # pawn attacks d3 and f3, outside e8's zone; no black pawn, and e2 is
        # six ranks from e8, past the storm's four
        danger={"w": dict(checks=[0, 0, 0, 0], weak=0, defenders=0, storm={}), "b": dict(checks=[0, 0, 0, 0], weak=0, defenders=0, storm={})},
        mopup=None,  # S124: White has a pawn, so outside mop-up's domain
        cells={"w": None, "b": None},  # LONE: Black has his king alone
    ),
    dict(
        title="knight on b1",
        fen="4k3/8/8/8/8/8/8/1N2K3 w - - 0 1",
        anchors={"evaluate": 254},   # test_evaluation.cpp "each piece is worth what the tables say"
        stm="w",
        men=(1, 0, 0, 0),
        material=[("KNIGHT", 1)],
        psqt=[(KNIGHT, sq("b1"), 1), (KING, sq("e1"), 1), (KING, sq("e1"), -1)],
        passed={},
        family={},  # S123's family: no pawn, so no passer and no candidate
        structure_family={},  # S125's family: no pawn
        threats={},  # S101's family: no man attacked
        structure=(0, 0, 0),
        placement=(0, 0, 0),
        mobility=[(KNIGHT - 1, 3, 1)],  # a3, c3, d2
        attackers=[],
        shelter={"w": {"OPEN_FILE": 3}, "b": {"OPEN_FILE": 3}},  # no pawns
        # S122: b1 attacks a3, c3 and d2. None is a knight check on e8 (c7,
        # d6, f6, g7) or in its zone; d2 is in e1's zone, one defender
        danger={"w": dict(checks=[0, 0, 0, 0], weak=0, defenders=1, storm={}), "b": dict(checks=[0, 0, 0, 0], weak=0, defenders=0, storm={})},
        mopup=None,  # S124: knights alone, excepted from the domain
        cells={"w": None, "b": None},  # LONE
    ),
    dict(
        title="bishop on c1",
        fen="4k3/8/8/8/8/8/8/2B1K3 w - - 0 1",
        anchors={"evaluate": 314},   # test_evaluation.cpp "each piece is worth what the tables say"
        stm="w",
        men=(0, 1, 0, 0),
        material=[("BISHOP", 1)],
        psqt=[(BISHOP, sq("c1"), 1), (KING, sq("e1"), 1), (KING, sq("e1"), -1)],
        passed={},
        family={},  # S123's family: no pawn, so no passer and no candidate
        structure_family={},  # S125's family: no pawn
        threats={},  # S101's family: no man attacked
        structure=(0, 0, 0),
        placement=(0, 0, 0),  # one bishop is not a pair
        mobility=[(BISHOP - 1, 7, 1)],  # d2 e3 f4 g5 h6, b2 a3
        attackers=[],  # the long ray stops at h6, clear of Black's king zone
        shelter={"w": {"OPEN_FILE": 3}, "b": {"OPEN_FILE": 3}},
        # S122: c1 attacks b2, a3, d2, e3, f4, g5, h6. None is on e8's
        # diagonals (d7 c6 b5 a4, f7 g6 h5) or in its zone; d2 is in e1's
        # zone, one defender
        danger={"w": dict(checks=[0, 0, 0, 0], weak=0, defenders=1, storm={}), "b": dict(checks=[0, 0, 0, 0], weak=0, defenders=0, storm={})},
        mopup=None,  # S124: one minor, not past it as the domain needs
        cells={"w": None, "b": None},  # LONE
    ),
    dict(
        title="rook on d1",
        fen="4k3/8/8/8/8/8/8/3RK3 w - - 0 1",
        anchors={"evaluate": 777, "cheap": 814},   # test_evaluation.cpp "each piece is worth what the tables say";
        # test_search.cpp "a quiet position stands pat" and eight more sites
        stm="w",
        men=(0, 0, 1, 0),
        material=[("ROOK", 1)],
        psqt=[(ROOK, sq("d1"), 1), (KING, sq("e1"), 1), (KING, sq("e1"), -1)],
        passed={},
        family={},  # S123's family: no pawn, so no passer and no candidate
        structure_family={},  # S125's family: no pawn
        threats={},  # S101's family: no man attacked
        structure=(0, 0, 0),
        placement=(0, 1, 0),  # no pawn of either colour on the d file
        # a1 b1 c1, d2..d8; e1 is own-occupied
        mobility=[(ROOK - 1, 10, 1)],
        attackers=[(ROOK - 1, 2, -1)],  # d7 and d8 are in Black's king zone
        shelter={"w": {"OPEN_FILE": 3}, "b": {"OPEN_FILE": 3}},
        # S122: the rook attacks d2 to d8, c1 b1 a1 and e1. Of e8's rook
        # check squares it reaches d8, in the king's ring with no other
        # white class on it, and e1, White's own: no safe check. d7 and d8,
        # in e8's zone, no black man defends: two weak squares
        danger={"w": dict(checks=[0, 0, 0, 0], weak=0, defenders=0, storm={}), "b": dict(checks=[0, 0, 0, 0], weak=2, defenders=0, storm={})},
        # S124: Black lone on e8 against a rook, past a minor, and no pawn; e8 is 0
        # files from the e file and 3 ranks from the fifth, so centre 3; e1 to e8
        # is 7, so kings 14 - 7 = 7; no knight, so corner 0
        mopup=("w", 3, 7, 0),
        cells={"w": None, "b": None},  # LONE
    ),
    dict(
        title="queen on d1",
        fen="4k3/8/8/8/8/8/8/3QK3 w - - 0 1",
        anchors={"evaluate": 1347},  # test_evaluation.cpp "each piece is worth what the tables say"
        stm="w",
        men=(0, 0, 0, 1),
        material=[("QUEEN", 1)],
        psqt=[(QUEEN, sq("d1"), 1), (KING, sq("e1"), 1), (KING, sq("e1"), -1)],
        passed={},
        family={},  # S123's family: no pawn, so no passer and no candidate
        structure_family={},  # S125's family: no pawn
        threats={},  # S101's family: no man attacked
        structure=(0, 0, 0),
        placement=(0, 0, 0),  # the open-file feature counts rooks only
        # the rook's 10 plus e2 f3 g4 h5, c2 b3 a4
        mobility=[(QUEEN - 1, 17, 1)],
        attackers=[(QUEEN - 1, 2, -1)],
        shelter={"w": {"OPEN_FILE": 3}, "b": {"OPEN_FILE": 3}},
        # S122: the queen attacks d2 to d8, c1 b1 a1 e1, c2 b3 a4 and e2 f3
        # g4 h5. Of e8's queen check squares it reaches d7 and d8, in the
        # ring with no other white class on them, e1, White's own, and a4,
        # h5 and e2, empty, outside the ring and unguarded: three safe queen
        # checks. d7 and d8 are weak, as for the rook
        danger={"w": dict(checks=[0, 0, 0, 0], weak=0, defenders=0, storm={}), "b": dict(checks=[0, 0, 0, 3], weak=2, defenders=0, storm={})},
        mopup=("w", 3, 7, 0),  # S124: as the rook's, a queen past a minor
        cells={"w": None, "b": None},  # LONE
    ),
    dict(
        title="bare kings cancel",
        fen="4k3/8/8/8/8/8/8/4K3 w - - 0 1",
        anchors={"evaluate": 0},
        stm="w",
        men=(0, 0, 0, 0),
        material=[],
        psqt=[(KING, sq("e1"), 1), (KING, sq("e1"), -1)],
        passed={},
        family={},  # S123's family: no pawn, so no passer and no candidate
        structure_family={},  # S125's family: no pawn
        threats={},  # S101's family: no man attacked
        structure=(0, 0, 0),
        placement=(0, 0, 0),
        mobility=[],
        attackers=[],
        shelter={"w": {"OPEN_FILE": 3}, "b": {"OPEN_FILE": 3}},
        # S122: nothing but the kings
        danger={"w": dict(checks=[0, 0, 0, 0], weak=0, defenders=0, storm={}), "b": dict(checks=[0, 0, 0, 0], weak=0, defenders=0, storm={})},
        mopup=None,  # S124: both lone, so neither is the side with men
        cells={"w": None, "b": None},  # LONE
    ),
    # test_search, "a side in check may not stand pat". White Re8 Re1 Kg1,
    # Black Kg8 Qa4 pawns f7 g7 h7, Black to move.
    dict(
        title="black in check, Re8",
        fen="4R1k1/5ppp/8/8/q7/8/8/4R1K1 b - - 0 1",
        anchors={"evaluate": 271},   # test_search.cpp "a side in check may not stand pat"
        stm="b",
        men=(0, 0, 2, 1),  # two white rooks and one black queen
        material=[("ROOK", 2), ("QUEEN", -1), ("PAWN", -3)],
        psqt=[
            (ROOK, sq("e8"), 1),
            (ROOK, sq("e1"), 1),
            (KING, sq("g1"), 1),
            (KING, sq("g1"), -1),  # Black's king on g8 mirrors onto g1
            (QUEEN, sq("a5"), -1),  # a4 mirrored
            (PAWN, sq("f2"), -1),  # f7 mirrored
            (PAWN, sq("g2"), -1),
            (PAWN, sq("h2"), -1),
        ],
        passed={0: -3},  # White has no pawns, so all three of Black's pass
        # S123: f7 g7 h7 on Black's own second rank (index 0), push squares f6
        # g6 h6 all empty and none attacked -- Re8's rank stops at the king on
        # g8, Re1's file and rank never reach the sixth, Kg1 is far -- so three
        # free and safe; Kg8 is two from each push square (6), Kg1 five (15)
        family={"passed_free": {0: -3}, "passed_safe": {0: -3},
                "passed_king_own": {0: -6}, "passed_king_enemy": {0: -15}},
        # S125: f7 g7 h7 stand level with a neighbour each, Black's own second
        # rank (cell 0), so three phalanx pawns and none weak; no pawn stands
        # behind them, so none is supported
        structure_family={"phalanx": {0: -3}},
        threats={},  # S101's family: no man attacked
        structure=(0, 0, 0),  # f g h are mutual neighbours; nothing is backward
        placement=(0, 2, 0),  # both white rooks on the open e file
        # Re8: a8..d8, f8 and the king on g8, e7..e2; Re1: a1..d1, f1, e2..e7.
        # Black's f7 pawn attacks e6, on both rooks' file (P1). Qa4 has no own
        # piece on its lines and White has no pawn.
        mobility=[(ROOK - 1, 11, 1),
                  (ROOK - 1, 10, 1),
                  (QUEEN - 1, 21, -1)],
        attackers=[(ROOK - 1, 2, -1)],  # Re8 bears on f8 and g8
        shelter={"w": {"HALF_OPEN_FILE": 3},  # f g h each hold a black pawn only
                 "b": {"SHIELD_NEAR": 3}},  # f7 g7 h7 in front of the king
        # S122: on g8 Black's rook check squares are f8, e8 and h8 along the
        # rank and g7, his own pawn. White reaches f8, in the ring with no
        # other white class, and e8, his own rook: no safe check. f8 and
        # g8, the zone squares Re8 attacks, no black man defends: two weak.
        # On g1 the queen's check squares are f2 e3 d4 c5 b6 a7, h2, f1 e1
        # h1 and g2 to g7; a4 attacks d4, g4 and a7, each empty, outside
        # the ring and unguarded by the rooks: three safe queen checks.
        # Nothing black attacks g1's zone. No pawn within four ranks of
        # either king on its files
        danger={"w": dict(checks=[0, 0, 0, 3], weak=0, defenders=0, storm={}),
                "b": dict(checks=[0, 0, 0, 0], weak=2, defenders=0, storm={})},
        mopup=None,  # S124: no lone king
        # S124: White strong would read P 0 (no white pawn) and d = 0, two
        # rooks weighing a queen in phase_value: P=0 d<=0, cell 0. Black strong reads P 3,
        # past two with no bishop a side: no cell. E1's sign picks
        cells={"w": 0, "b": None},
    ),
    # test_search, "the losing side takes an available repetition", after
    # Ra2-b2 Kh8-h7 Rb2-a2. White Ra2 Ka1, Black Kh7, Black to move.
    dict(
        title="black a rook down, Kh7",
        fen="8/7k/8/8/8/8/R7/K7 b - - 3 2",
        anchors={"evaluate": -628},  # test_search.cpp "the losing side takes an available repetition"
        stm="b",
        men=(0, 0, 1, 0),
        material=[("ROOK", 1)],
        psqt=[(ROOK, sq("a2"), 1), (KING, sq("a1"), 1), (KING, sq("h2"), -1)],
        passed={},
        family={},  # S123's family: no pawn, so no passer and no candidate
        structure_family={},  # S125's family: no pawn
        threats={},  # S101's family: no man attacked
        structure=(0, 0, 0),
        placement=(0, 1, 0),  # the a file holds no pawn of either colour
        # a3..a8 is 6 and b2..h2 is 7; a1 is in the attack set and own-occupied
        mobility=[(ROOK - 1, 13, 1)],
        attackers=[],  # the a file and the second rank miss h7's zone entirely
        # a1 sees files a and b, h7 sees g and h: the edge clips both to two
        shelter={"w": {"OPEN_FILE": 2}, "b": {"OPEN_FILE": 2}},
        # S122: from h7 a rook checks along the seventh rank and the h file;
        # a2 attacks a7 and h2, both empty, outside the ring, and Black has
        # no man: two safe rook checks. Nothing of Black's reaches a1
        danger={"w": dict(checks=[0, 0, 0, 0], weak=0, defenders=0, storm={}), "b": dict(checks=[0, 0, 2, 0], weak=0, defenders=0, storm={})},
        # S124: Black lone on h7 against the rook; h7 is 3 files from the e file
        # and 2 ranks from the fifth, so centre 5; a1 to h7 is 7 + 6 = 13, so
        # kings 1; corner 0
        mopup=("w", 5, 1, 0),
        cells={"w": None, "b": None},  # LONE
    ),
]

# test_search, "a quiet evasion is a legal answer to a check": quiesce() on
# 4rk2/8/8/8/8/8/8/4K3 w - - 0 1, White to move and in check from Re8.
#
# Not an evaluation anchor and not derivable as one. In check, quiescence
# searches evasions rather than standing pat, so the number the test pins is a
# one-ply negamax and not a call to evaluate(). White has four king moves, none
# of them a capture; after each, Black is to move, is not in check, and has no
# capture either, so every leaf returns its own stand pat. The root is therefore
# max over the four of -evaluate(leaf), and each leaf is an ordinary anchor.
#
# The e file is clear from e7 down to e1 in all four, so Black's rook reaches
# whichever of e1, e2, e3 lies in White's king zone.
LEAVES = [
    dict(
        title="after Ke1-d1",
        fen="4rk2/8/8/8/8/8/8/3K4 b - - 1 1",
        anchors={},
        stm="b",
        men=(0, 0, 1, 0),
        material=[("ROOK", -1)],
        psqt=[(ROOK, sq("e1"), -1), (KING, sq("f1"), -1), (KING, sq("d1"), 1)],
        passed={},
        family={},  # S123's family: no pawn, so no passer and no candidate
        structure_family={},  # S125's family: no pawn
        threats={},  # S101's family: no man attacked
        structure=(0, 0, 0),
        placement=(0, -1, 0),  # Black's rook, on the open e file
        # a8..d8 is 4 and e1..e7 is 7; f8 is in the attack set and own-occupied
        mobility=[(ROOK - 1, 11, -1)],
        attackers=[(ROOK - 1, 2, 1)],  # d1's zone holds e1 and e2
        shelter={"w": {"OPEN_FILE": 3}, "b": {"OPEN_FILE": 3}},
        # S122: e8 attacks e7 to e1 and the eighth rank to a8 and f8. Of
        # d1's rook check squares it reaches e1, in the ring with no other
        # black class, and d8, empty and outside it: one safe rook check;
        # e1 and e2 are weak. White has no man, so nothing for f8
        danger={"w": dict(checks=[0, 0, 1, 0], weak=2, defenders=0, storm={}), "b": dict(checks=[0, 0, 0, 0], weak=0, defenders=0, storm={})},
        # S124: White lone on d1 against Black's rook; d1 is 0 files from the d
        # file and 3 ranks from the fourth, centre 3; d1 to f8 is 2 + 7 = 9,
        # kings 5
        mopup=("b", 3, 5, 0),
        cells={"w": None, "b": None},  # LONE
    ),
    dict(
        title="after Ke1-d2",
        fen="4rk2/8/8/8/8/8/3K4/8 b - - 1 1",
        anchors={},
        stm="b",
        men=(0, 0, 1, 0),
        material=[("ROOK", -1)],
        psqt=[(ROOK, sq("e1"), -1), (KING, sq("f1"), -1), (KING, sq("d2"), 1)],
        passed={},
        family={},  # S123's family: no pawn, so no passer and no candidate
        structure_family={},  # S125's family: no pawn
        threats={},  # S101's family: no man attacked
        structure=(0, 0, 0),
        placement=(0, -1, 0),
        mobility=[(ROOK - 1, 11, -1)],  # as d1's
        attackers=[(ROOK - 1, 3, 1)],  # d2's zone holds e1, e2 and e3
        shelter={"w": {"OPEN_FILE": 3}, "b": {"OPEN_FILE": 3}},
        # S122: of d2's rook check squares e8 reaches e2, in the ring, and
        # d8, empty and outside it: one safe rook check; e1, e2 and e3 are
        # weak
        danger={"w": dict(checks=[0, 0, 1, 0], weak=3, defenders=0, storm={}), "b": dict(checks=[0, 0, 0, 0], weak=0, defenders=0, storm={})},
        mopup=("b", 2, 6, 0),  # S124: d2 centre 0 + 2; d2 to f8 2 + 6 = 8, kings 6
        cells={"w": None, "b": None},  # LONE
    ),
    dict(
        title="after Ke1-f1",
        fen="4rk2/8/8/8/8/8/8/5K2 b - - 1 1",
        anchors={},
        stm="b",
        men=(0, 0, 1, 0),
        material=[("ROOK", -1)],
        psqt=[(ROOK, sq("e1"), -1), (KING, sq("f1"), -1), (KING, sq("f1"), 1)],
        passed={},
        family={},  # S123's family: no pawn, so no passer and no candidate
        structure_family={},  # S125's family: no pawn
        threats={},  # S101's family: no man attacked
        structure=(0, 0, 0),
        placement=(0, -1, 0),
        mobility=[(ROOK - 1, 11, -1)],  # as d1's
        attackers=[(ROOK - 1, 2, 1)],  # f1's zone holds e1 and e2
        shelter={"w": {"OPEN_FILE": 3}, "b": {"OPEN_FILE": 3}},
        # S122: of f1's rook check squares e8 reaches e1, in the ring, and
        # f8, its own king: no safe check; e1 and e2 are weak
        danger={"w": dict(checks=[0, 0, 0, 0], weak=2, defenders=0, storm={}), "b": dict(checks=[0, 0, 0, 0], weak=0, defenders=0, storm={})},
        mopup=("b", 4, 7, 0),  # S124: f1 centre 1 + 3; f1 to f8 7, kings 7
        cells={"w": None, "b": None},  # LONE
    ),
    dict(
        title="after Ke1-f2",
        fen="4rk2/8/8/8/8/8/5K2/8 b - - 1 1",
        anchors={},
        stm="b",
        men=(0, 0, 1, 0),
        material=[("ROOK", -1)],
        psqt=[(ROOK, sq("e1"), -1), (KING, sq("f1"), -1), (KING, sq("f2"), 1)],
        passed={},
        family={},  # S123's family: no pawn, so no passer and no candidate
        structure_family={},  # S125's family: no pawn
        threats={},  # S101's family: no man attacked
        structure=(0, 0, 0),
        placement=(0, -1, 0),
        mobility=[(ROOK - 1, 11, -1)],  # as d1's
        attackers=[(ROOK - 1, 3, 1)],  # f2's zone holds e1, e2 and e3
        shelter={"w": {"OPEN_FILE": 3}, "b": {"OPEN_FILE": 3}},
        # S122: of f2's rook check squares e8 reaches e2, in the ring, and
        # f8, its own king: no safe check; e1, e2 and e3 are weak
        danger={"w": dict(checks=[0, 0, 0, 0], weak=3, defenders=0, storm={}), "b": dict(checks=[0, 0, 0, 0], weak=0, defenders=0, storm={})},
        mopup=("b", 3, 8, 0),  # S124: f2 centre 1 + 2; f2 to f8 6, kings 8
        cells={"w": None, "b": None},  # LONE
    ),
]

QUIESCE_IN_CHECK = -679  # test_search.cpp
# "a quiet evasion is a legal answer to a check", on the shipped weights


def weights(source):
    if source is None:
        text = open(os.path.join(REPO, "src", "eval_tables.hpp")).read() + open(
            os.path.join(REPO, "src", "evaluation.cpp")
        ).read()
    else:
        text = open(source).read()

    def strip(s):
        return re.sub(r"//[^\n]*", "", s)

    w = {}
    w.update(
        (n, int(v)) for n, v in re.findall(r"^#define (\w+)\s+(-?\d+)$", text, re.M)
    )
    for name in ("psqt_mg", "psqt_eg"):
        m = re.search(
            r"static constexpr int %s\[6\]\[64\] = \{(.*?)\n\};" % name, text, re.S
        )
        values = [int(v) for v in re.findall(r"-?\d+", strip(m.group(1)))]
        assert len(values) == 384, (name, len(values))
        w[name] = values
    for n, body in re.findall(r"^(?:constexpr|const) int (\w+)\[\w+\] = \{([^}]*)\};", text, re.M):
        w[n] = [int(v) for v in re.findall(r"-?\d+", strip(body))]
    for n, v in re.findall(r"^(?:constexpr|const) int (\w+) = (-?\d+);", text, re.M):
        w[n] = int(v)
    return w


def phase_constants():
    # The phase weights and their total, from the tree: the weights header a
    # refit emits carries neither, and the phase is not fitted with the tables.
    tables = open(os.path.join(REPO, "src", "eval_tables.hpp")).read()
    found = re.findall(r"^static constexpr int phase_value\[6\] = \{([^}]*)\};", tables, re.M)
    header = open(os.path.join(REPO, "src", "evaluation.hpp")).read()
    total = re.findall(r"^#define GAME_PHASE_MAX (\d+)$", header, re.M)
    if len(found) != 1 or len(total) != 1:
        sys.exit("src/: expected one phase_value and one GAME_PHASE_MAX, found %d and %d"
                 % (len(found), len(total)))
    return [int(v) for v in found[0].split(",")], int(total[0])


def lazy_eval_margin():
    # The engine clamps stage two at this parameter's shipped default; reading it
    # here keeps the script from clamping at a number the engine no longer uses
    # (150 was written here while the engine clamped at 184, S255). The weights
    # header a refit emits does not carry it, so it always comes from the source.
    text = open(os.path.join(REPO, "src", "search_params.hpp")).read()
    found = re.findall(
        r'^\s*X\(\s*LAZY_EVAL_MARGIN\s*,\s*"LazyEvalMargin"\s*,\s*(-?\d+)\s*,', text, re.M
    )
    if len(found) != 1:
        sys.exit(
            "src/search_params.hpp: expected one X(LAZY_EVAL_MARGIN, ...) row, found %d"
            % len(found)
        )
    return int(found[0])


def trunc_div(numerator, denominator):
    # C integer division truncates towards zero; Python's // floors.
    q = abs(numerator) // denominator
    return q if numerator >= 0 else -q


def score(case, w, margin):
    MAX = w["GAME_PHASE_MAX"]
    phase = min(MAX, sum(n * v for n, v in zip(case["men"], w["phase_value"][1:5])))
    endgame = MAX - phase
    stm = 1 if case["stm"] == "w" else -1

    material = sum(w[name] * count for name, count in case["material"])

    psqt_mg = sum(sign * w["psqt_mg"][t * 64 + s] for t, s, sign in case["psqt"])
    psqt_eg = sum(sign * w["psqt_eg"][t * 64 + s] for t, s, sign in case["psqt"])

    pawn_mg = pawn_eg = 0
    for bucket, count in case["passed"].items():
        pawn_mg += count * w["passed_pawn_mg"][bucket]
        pawn_eg += count * w["passed_pawn_eg"][bucket]
    for f, count in enumerate(case["structure"]):
        pawn_mg += count * w["pawn_structure_mg"][f]
        pawn_eg += count * w["pawn_structure_eg"][f]
    for f, count in enumerate(case["placement"]):
        pawn_mg += count * w["piece_placement_mg"][f]
        pawn_eg += count * w["piece_placement_eg"][f]
    # S123: summed into the same pair as the pawn terms, one taper
    for name, cells in case["family"].items():
        for rank, count in cells.items():
            pawn_mg += count * w[name + "_mg"][rank]
            pawn_eg += count * w[name + "_eg"][rank]
    # S125: the same pair again
    for name, cells in case["structure_family"].items():
        for cell, count in cells.items():
            pawn_mg += count * w[name + "_mg"][cell]
            pawn_eg += count * w[name + "_eg"][cell]

    # S124: mop-up joins the same pair, signed for the side with men, and the
    # factor scales E1, the material and the pair's endgame half, inside the
    # one division: (F X + (f - F) E1 (MAX - phase)) / (MAX F), the cell the one
    # E1's sign picks, none at E1 = 0
    mop_mg = mop_eg = 0
    if case["mopup"] is not None:
        side, centre, kings, corner = case["mopup"]
        sign = 1 if side == "w" else -1
        for i, count in enumerate((centre, kings, corner)):
            mop_mg += sign * count * w["mopup_mg"][i]
            mop_eg += sign * count * w["mopup_eg"][i]
    x = (psqt_mg + pawn_mg + mop_mg) * phase + (psqt_eg + pawn_eg + mop_eg) * endgame
    e1 = material + psqt_eg + pawn_eg + mop_eg
    cell = None if e1 == 0 else case["cells"]["w" if e1 > 0 else "b"]
    if cell is None:
        positional = trunc_div(x, MAX)
    else:
        F = 128
        positional = trunc_div(F * x + (w["endgame_scale"][cell] - F) * e1 * endgame, MAX * F)
    tempo = trunc_div(w["tempo_mg"] * phase + w["tempo_eg"] * endgame, MAX)
    cheap = stm * (material + positional) + tempo

    # S121: one cell per piece, its type's table read at its count.
    mob_mg = mob_eg = 0
    for t, count, sign in case["mobility"]:
        mob_mg += sign * w["mobility_%s_mg" % MOBILITY_TABLES[t]][count]
        mob_eg += sign * w["mobility_%s_eg" % MOBILITY_TABLES[t]][count]

    # S101: summed into mobility's pair, one taper.
    for name, cells in case["threats"].items():
        for cell, count in cells.items():
            mob_mg += count * w[name + "_mg"][cell]
            mob_eg += count * w[name + "_eg"][cell]

    # An attack on a king zone is worth its weight to the king under fire, so it
    # enters the White-relative sum with the defender's sign.
    ks_mg = ks_eg = 0
    for t, incidences, sign in case["attackers"]:
        ks_mg += sign * (
            w["king_safety_mg"][KS["KNIGHT_ATT"] + t]
            + incidences * w["king_safety_mg"][KS["ZONE_ATTACKS"]]
        )
        ks_eg += sign * (
            w["king_safety_eg"][KS["KNIGHT_ATT"] + t]
            + incidences * w["king_safety_eg"][KS["ZONE_ATTACKS"]]
        )
    for colour, sign in (("w", 1), ("b", -1)):
        for name, count in case["shelter"][colour].items():
            ks_mg += sign * count * w["king_safety_mg"][KS[name]]
            ks_eg += sign * count * w["king_safety_eg"][KS[name]]

    # S122: the four linear groups, White's king's counts less Black's, in
    # king safety's pair; the storm rides in the shelter's slot, the same sign
    for colour, sign in (("w", 1), ("b", -1)):
        d = case["danger"][colour]
        for t, count in enumerate(d["checks"]):
            ks_mg += sign * count * w["ks_checks_mg"][t]
            ks_eg += sign * count * w["ks_checks_eg"][t]
        ks_mg += sign * (d["weak"] * w["ks_weak_mg"][0] + d["defenders"] * w["ks_defenders_mg"][0])
        ks_eg += sign * (d["weak"] * w["ks_weak_eg"][0] + d["defenders"] * w["ks_defenders_eg"][0])
        for cell, count in d["storm"].items():
            ks_mg += sign * count * w["ks_storm_mg"][cell]
            ks_eg += sign * count * w["ks_storm_eg"][cell]

    # S122's curve: each king's twelve inputs, ks_curve_input_t's order, the
    # attackers and incidences being the pieces bearing on that king's zone
    # (`attackers`, the defender's sign telling whose); White's king's T comes
    # off White's score, in each half, before the taper
    for colour, sign in (("w", -1), ("b", 1)):
        d = case["danger"][colour]
        defender = 1 if colour == "w" else -1
        attackers = [0, 0, 0, 0]
        incidences = 0
        for t, count, side in case["attackers"]:
            if side == defender:
                attackers[t] += 1
                incidences += count
        inputs = [1] + attackers + [incidences] + list(d["checks"]) + [d["weak"], d["defenders"]]
        for half in ("mg", "eg"):
            x = sum(i * c for i, c in zip(inputs, w["ks_curve_" + half]))
            t = max(x, 0) * max(x, 0) // 2048
            if half == "mg":
                ks_mg += sign * t
            else:
                ks_eg += sign * t

    mobility = trunc_div(mob_mg * phase + mob_eg * endgame, MAX)
    safety = trunc_div(ks_mg * phase + ks_eg * endgame, MAX)
    # evaluate_expensive(): std::clamp of the White-relative sum, then the side's sign
    expensive = stm * max(-margin, min(margin, mobility + safety))

    return dict(
        evaluate=cheap + expensive,
        cheap=cheap,
        cell=cell,
        e1=e1,
        positional=positional,
        tempo=tempo,
        mobility=mobility,
        safety=safety,
        expensive=expensive,
    )


def main():
    source = sys.argv[1] if len(sys.argv) > 1 else None
    w = weights(source)
    w["phase_value"], w["GAME_PHASE_MAX"] = phase_constants()
    margin = lazy_eval_margin()
    print("weights from %s" % (source or "src/eval_tables.hpp + src/evaluation.cpp"))
    print("stage two clamped at +/-%d, LAZY_EVAL_MARGIN in src/search_params.hpp" % margin)
    bad = 0
    for case in CASES:
        parts = score(case, w, margin)
        checks = []
        for name, shipped in case["anchors"].items():
            got = parts[name]
            if source is None:
                checks.append(
                    "%s %d vs %d %s" % (name, got, shipped, "OK" if got == shipped else "MISMATCH")
                )
                bad += got != shipped
            else:
                checks.append("%s %d (was %d)" % (name, got, shipped))
        print(
            "%-22s %-34s positional %5d tempo %4d mobility %4d safety %5d  E1 %5d cell %s"
            % (
                case["title"],
                ", ".join(checks),
                parts["positional"],
                parts["tempo"],
                parts["mobility"],
                parts["safety"],
                parts["e1"],
                "-" if parts["cell"] is None else parts["cell"],
            )
        )
    print()
    best = None
    for leaf in LEAVES:
        leaf_score = score(leaf, w, margin)["evaluate"]
        print(
            "  %-22s evaluate %5d  -> root %5d"
            % (leaf["title"], leaf_score, -leaf_score)
        )
        best = -leaf_score if best is None else max(best, -leaf_score)

    if source is None:
        checks = "%d vs %d %s" % (
            best,
            QUIESCE_IN_CHECK,
            "OK" if best == QUIESCE_IN_CHECK else "MISMATCH",
        )
        bad += best != QUIESCE_IN_CHECK
    else:
        checks = "%d (was %d)" % (best, QUIESCE_IN_CHECK)
    print("%-22s quiesce %s" % ("white in check, Re8", checks))

    if source is None:
        total = sum(len(c["anchors"]) for c in CASES) + 1
        print("\n%d of %d reproduced" % (total - bad, total))
        sys.exit(1 if bad else 0)


main()
