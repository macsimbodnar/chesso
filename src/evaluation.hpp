#pragma once
#include <array>
#include "data_structures.hpp"
#include "search_params.hpp"  // LAZY_EVAL_MARGIN

// Positive means the side to move is better, whatever colour that is. Callers
// use the number as it comes; there is no sign to apply. Every form below
// stays within +/-INT16_MAX: cheap_score() in evaluation.cpp holds it there.
//
// The full score, every term, no shortcut. The tuner fits this one and not the
// lazy form below: since S262 through its own trace (src/eval_trace.hpp), and
// before that through the mirror in tools/eval_model.hpp.
int evaluate(const board_t* board);

// The terms that come straight off the accumulators make_move maintains:
// material and the tapered piece-square tables, and nothing that has to look at
// where the other pieces are standing. 1.36 ns, against 15.93 for the full
// score. Exposed because the margin below is a claim about the difference
// between the two, and a claim needs a test.
int evaluate_cheap(const board_t* board);

// The same score as evaluate(), except that the expensive terms are skipped
// when the cheap ones already put the position far enough outside the window
// that no correction they could apply would bring it back. S034.
//
// What is returned in that case is the guaranteed bound and not the cheap
// score: cheap - LAZY_EVAL_MARGIN at beta, cheap + LAZY_EVAL_MARGIN at alpha.
// Both are still on the caller's side of the window, so the cutoff is the same
// one it would have taken, and both are true statements about the real score.
//
// It returned the cheap score until S027 and that was wrong. quiesce() is fail
// soft: it returns stand_pat to the parent, which reads it as a lower bound and
// may store it. cheap is not a lower bound on anything -- the guarantee is only
// that the true score is within a margin of it, so cheap can be up to
// LAZY_EVAL_MARGIN better than the truth. Over the 2696 test positions the old
// form claimed a bound it did not have on 2613 of them.
//
// `exact`, when a caller passes one, says which of the two it got: true for the
// score, false for a bound the shortcut returned in its place. A caller that
// only compares the number against its own window does not care -- both answers
// decide the same way, which is the whole argument above. A caller that wants
// to *keep* the number does: a bound is a true statement only on the side of
// the window it was taken at, and anywhere it is read back from, the window
// will be a different one. S094.
int evaluate_lazy(const board_t* board,
                  int alpha,
                  int beta,
                  bool* exact = nullptr);

// The two the search calls, S118, DEC-332: the same numbers as the two above,
// bit for bit, with the pawn terms read from `table`. Everything else calls the
// pure forms, which see no table at all: the tests, the tools, bench_eval, and
// the trace build's every path, where these compile to the pure forms so that
// no coefficient can be skipped for a hit.
int evaluate(const board_t* board, pawn_table_t* table);
int evaluate_lazy(const board_t* board,
                  int alpha,
                  int beta,
                  bool* exact,
                  pawn_table_t* table);

// The mobility table's shape, S121: one row per piece type in knight, bishop,
// rook, queen order, one cell per count the piece can have, 0 to the most
// squares it can reach on an empty board -- 8, 13, 14 and 27, computed with
// python-chess over all 64 squares (the S121 step file, section 4) -- so the
// widths come from the rules of chess and not from any engine. Laid end to
// end, a type's cells from MOBILITY_OFFSET[type], in the packed table below,
// the trace's indices and the tuner's vector alike.
inline constexpr int MOBILITY_WIDTH[4] = {9, 14, 15, 28};
inline constexpr int MOBILITY_OFFSET[4] = {0, 9, 23, 38};
inline constexpr int MOBILITY_CELLS = 66;

static_assert(MOBILITY_OFFSET[1] == MOBILITY_OFFSET[0] + MOBILITY_WIDTH[0] &&
                  MOBILITY_OFFSET[2] ==
                      MOBILITY_OFFSET[1] + MOBILITY_WIDTH[1] &&
                  MOBILITY_OFFSET[3] ==
                      MOBILITY_OFFSET[2] + MOBILITY_WIDTH[2] &&
                  MOBILITY_CELLS == MOBILITY_OFFSET[3] + MOBILITY_WIDTH[3],
              "the mobility rows are laid end to end");

// The mobility tables, one middlegame and one endgame array per piece type,
// indexed by the count. One-dimensional so the tuner's header pastes over them
// as it pastes every other weight array. Exposed so that the tuner
// (tools/tuner_layout.hpp's starting_params()) starts from what the engine
// ships instead of from a copy of it, which could drift.
extern const int mobility_knight_mg[9];
extern const int mobility_knight_eg[9];
extern const int mobility_bishop_mg[14];
extern const int mobility_bishop_eg[14];
extern const int mobility_rook_mg[15];
extern const int mobility_rook_eg[15];
extern const int mobility_queen_mg[28];
extern const int mobility_queen_eg[28];

// The count a piece's cell is read at, since S121 (src/evaluation.cpp,
// evaluate_mobility_and_king_safety()): the squares the piece attacks that
// hold no piece of its own side, less the squares an enemy pawn attacks (P1);
// and a piece pinned to its own king -- standing alone between it and an enemy
// slider that would otherwise attack it -- counts only the squares on the line
// through the king and itself (P3), so a pinned knight counts none. Both
// colours' pins, src/bitboard.cpp pinned_pieces(). The count alone changes:
// king safety reads the raw attack set. Defined from the descriptions in the
// S121 step file (DEC-221, DEC-326 (2)). S121's screen kept these two of its
// four parts and dropped the mobility area's two own-pawn exclusions, blocked
// and low-rank pawns (P2a, P2b), whose code is not here; its one SPRT read H1
// (adocs/data/S121_sprt.log). The four as they were screened, behind a
// build-time mask, are adocs/data/S121_parts.patch, which applies to the phase
// 1 landing (12cab3c) and not to this tree.

// The passed pawn weights, indexed by how far the pawn has advanced: 0 on its
// own second rank, 4 on its own sixth. Exposed for the same reason as the
// mobility weights: the tuner (tools/tuner_layout.hpp) starts from what the
// engine ships instead of from a copy of it that would be free to drift.
//
// Fitted and shipping non-zero since S027 -- see the weights themselves and
// the fit that produced them in evaluation.cpp. They are a residual on top of
// the pawn piece-square table and not a valuation of a passed pawn, which is
// why a bucket is allowed to be negative.
//
// **A pawn on its own seventh is in no bucket.** It is a passer by definition,
// so a sixth bucket for it was exactly the signed sum of eight psqt[PAWN]
// columns; S100 read that bucket at +22, -1 and -17 across three fits, and S134
// folded its weight into psqt[PAWN][8..15] and deleted it (DEC-090). The table
// prices that pawn and this term does not see it.
//
// Buckets rather than one weight scaled by the rank because the value is not
// linear in the rank and the tuner fits only a linear function of its
// parameters -- see evaluation.cpp.
extern const int passed_pawn_mg[5];
extern const int passed_pawn_eg[5];

// The raw counts the term is built from, per colour, WHITE first. Each row is
// that side's own passed pawns in the buckets the weights above are indexed by;
// the White-minus-Black difference the term scores is one subtraction away.
//
// It exists so the engine's counts are checked on their own, not through a
// score: tests/test_eval_model holds them to the walk in
// tests/test_walked_counts.hpp, written from the specification above and
// sharing no code with the engine, and to hand-worked placements. The tuner
// fits evaluate()'s own trace since S262, so it fits whatever this counts,
// and no score says whether that is the specification as written.
//
// Per colour and not as the difference, for the same reason
// king_safety_features() is: a miscount that hits both sides equally cancels in
// the difference, so a check that sees only the difference cannot see it -- and
// that stays true at any weight, which is why the accessor outlived the zeros.
//
// Not on the hot path: it is the collecting instantiation of the same function
// evaluate_cheap() calls, so there is one extraction and no second
// implementation to drift.
void passed_pawn_counts(const board_t* board, int out[2][5]);

// Each side's passed pawns as a bitboard, WHITE first: own pawns with no enemy
// pawn strictly ahead on their own file or either neighbouring file. **The own
// seventh rank included**, unlike the buckets above, because S123's
// can-advance, safe-advance and king-distance terms read a passer there too.
//
// It exists for S123's symmetry case (tests/test_evaluation.cpp, DEC-329 (6)):
// a position's mirror must hold each side's set exactly where the original
// held the other side's, rank for rank. A set wrong for one colour only -- an
// edge mask missing on one side's span, a shift one rank off for Black -- was
// invisible to every score while the weights it feeds were zero, at the
// landing; fitted and shipping, it moves a score, which the score's own mirror
// case sees only on a position that reaches the cell it gets wrong. Two
// published passed-pawn bugs were of that shape (the S123 step file).
//
// Not on the hot path: the collecting instantiation of the same function
// evaluate_cheap() calls, like the counts above.
void passed_pawn_sets(const board_t* board, bb_t out[2]);

// S123's passed pawn family (DEC-329), three groups beside the buckets above,
// each kept by its own part of the screen, fitted together and shipped on one
// family SPRT's H1 (evaluation.cpp says so beside the weights). Indexed by the
// pawn's own rank, 0 for its second: ranks 2 to 7 for A and B, 2 to 6 for C.
// The definitions, stated exactly because the walk in
// tests/test_walked_counts.hpp is written from them and the two have to mean
// the same thing. A passer is a pawn of passed_pawn_sets() above, its own
// seventh included; its push square is the square directly ahead of it, and
// only that square is read -- not the double push. Each count is a side's own;
// the term is White's minus Black's, cell by cell.
//
//   A  passed_free    passers whose push square holds no piece of either
//                     colour.
//      passed_safe    those of them whose push square no enemy piece attacks
//                     -- pawn, knight, bishop, rook, queen or king, the
//                     board's own is_attacked() with sliders stopped by any
//                     piece, x-rays not counted. Every safe passer is a free
//                     one, so a passer is blocked, free but attacked, or free
//                     and safe, and the fit prices safe as an increment on
//                     free. Safe over enemy pawns alone would be no count at
//                     all: a pawn attacking the push square would stand in
//                     the passer's attack span and the pawn would not be
//                     passed (DEC-329's research pass).
//   B  passed_king_own    the Chebyshev distance, 0 to 7, from the side's own
//      passed_king_enemy  king, or the enemy king, to the passer's push
//                         square, summed over the side's passers of the rank.
//                         Linear in the distance per rank, the slope fitted,
//                         so "scaled by rank" is a per-rank slope and not a
//                         declared multiplier (DEC-329 (3)).
//   C  candidate_passer   pawns not passed whose own file holds no enemy pawn
//                         strictly ahead, and on no square of whose path --
//                         the squares strictly ahead on its file -- more enemy
//                         pawns than own pawns attack. CPW's *Candidate Passed
//                         Pawn* page's approximation, "no square on its path
//                         is controlled by more enemy pawns than own pawns",
//                         of its definition "a pawn on a half-open file,
//                         which, if the board had only pawns on it, would
//                         eventually become a passed pawn"
//                         (https://www.chessprogramming.org/Candidate_Passed_Pawn,
//                         fetched 2026-10-30); the file clear ahead is
//                         *Candidates (Bitboards)*'s "the intersection of the
//                         frontspan with opposing pawns is empty". Pawns only:
//                         no piece and no king is read.
//
// Counts, not booleans: two free passers on one rank count two.
extern const int passed_free_mg[6];
extern const int passed_free_eg[6];
extern const int passed_safe_mg[6];
extern const int passed_safe_eg[6];
extern const int passed_king_own_mg[6];
extern const int passed_king_own_eg[6];
extern const int passed_king_enemy_mg[6];
extern const int passed_king_enemy_eg[6];
extern const int candidate_passer_mg[5];
extern const int candidate_passer_eg[5];

// The family's raw counts per colour, WHITE first, each row a side's own and
// positive, for the reason over passed_pawn_counts(): a miscount that hits
// both sides equally cancels in a difference at any weight, and at the
// landing's zero weights no score saw these at all. tests/test_evaluation
// holds each to its mirror (DEC-329 (6)), tests/test_eval_model to the walk.
struct passer_family_t
{
  int free[2][6];
  int safe[2][6];
  int king_own[2][6];
  int king_enemy[2][6];
  int candidate[2][5];
};

// Not on the hot path: the collecting instantiation, as above.
void passer_family_counts(const board_t* board, passer_family_t* out);

// The pawn structure weights, indexed by feature: 0 isolated, 1 doubled, 2
// backward. Exposed for the same reason as the passed pawn weights above: the
// tuner (tools/tuner_layout.hpp) starts from what the engine ships instead of
// from a copy of it that would be free to drift.
//
// Fitted and shipping non-zero since S027 -- see evaluation.cpp. A residual on
// top of the pawn piece-square table like the passed pawn buckets above, which
// is why a sign here is not a chess statement.
//
// The three definitions, stated exactly, because the tuner's model is written
// from this comment and the two have to mean the same thing. Each is about one
// side's own pawns; the term is the White count minus the Black one, feature by
// feature. "Ahead" and "behind" are that side's own directions, so ahead is
// toward rank 8 for White and toward rank 1 for Black.
//
//   isolated  own pawns with no own pawn anywhere on either neighbouring file.
//             Rank does not enter it.
//   doubled   own pawns with another own pawn ahead of them on the same file.
//             Per file that is one less than the number of own pawns on it, so
//             three pawns on a file count two.
//   backward  own pawns that are not isolated and meet both of: no own pawn on
//             either neighbouring file at or behind their own rank -- the same
//             rank counts as behind, so a neighbour abreast of the pawn stops
//             it being backward -- and the square directly ahead of it is
//             attacked by an enemy pawn. Whether that square is occupied is not
//             asked, and neither is whether the pawn could be defended after
//             advancing.
//
// Counts and not booleans: three isolated pawns count three. Isolated and
// backward exclude each other since S125's close (DEC-331 (3)): an isolated
// pawn whose stop square an enemy pawn attacks is isolated_backward's, below.
// Doubled overlaps both and is meant to, and the fit splits the shared effect
// between them the way DEC-044 describes for king safety's collinear counts.
extern const int pawn_structure_mg[3];
extern const int pawn_structure_eg[3];

// The raw counts the term is built from, per colour, WHITE first, in the
// feature order above. Exists for tests/test_eval_model and per colour rather
// than as the difference, for the reason written out over passed_pawn_counts():
// a miscount that hits both sides equally cancels in a difference, so a check
// of the difference cannot see it whatever the weights are.
//
// Not on the hot path: it is the collecting instantiation of the same function
// evaluate_cheap() calls, so there is one extraction and no second
// implementation to drift.
void pawn_structure_counts(const board_t* board, int out[2][3]);

// S125's pawn structure family (DEC-331), seven groups beside the three
// features above: landed at zero, each screened on its own part, and the
// survivors fitted together and shipped on one SPRT's H1 (evaluation.cpp says
// which, and what the others hold). The definitions, stated exactly because the
// walk in tests/test_walked_counts.hpp is written from them and the two have to
// mean the same thing, each implemented from its description (DEC-221). Each is
// about one side's own pawns; "ahead" and "behind" are that side's own
// directions, as above, and a pawn's own rank counts from its side's first, so
// White's second rank is Black's seventh. Every one reads pawns and nothing
// else (DEC-331 (9)), and no set excludes passers: S123's family scores them
// beside these.
//
// The sets:
//
//   isolated_backward  isolated pawns whose stop square -- the square directly
//                      ahead -- an enemy pawn attacks. Exactly the pawns
//                      backward's two clauses would take but for its isolated
//                      rule: an isolated pawn meets the first trivially.
//   backward_only      the backward pawns above, the flat's own set: named
//                      apart at S125's landing, when the flat still counted
//                      isolated pawns as well.
//   phalanx            own pawns with an own pawn on a neighbouring file on
//                      the same rank. CPW *Duo Trio Quart (Bitboards)*: "two
//                      adjacent pawns of the same color on the same rank";
//                      every member counts, so a trio counts three.
//   supported          own pawns an own pawn attacks. CPW *Defended Pawns
//                      (Bitboards)*: "each pawn, member of the own pawn attack
//                      set"; defended twice counts once.
//   weak               own pawns with no own pawn on either neighbouring file
//                      level with them or behind them: backward's first clause
//                      alone, CPW *Weak Pawns*' "not defended and not
//                      defensible by the pawns of the same color". Every
//                      isolated and every backward pawn is weak.
//   open               own pawns with no enemy pawn ahead on their own file.
//                      CPW *Open Pawns (Bitboards)*: "no mechanical obstruction
//                      - an opponent pawn in front".
//   weak_unopposed     weak and open. The name and the composition are
//                      chesso's (DEC-331 (2)), assembled from those two pages
//                      and from CPW *Isolated Pawn* and *Backward Pawn*, which
//                      call such a pawn weaker still on a half-open file.
//
// The weights, each a middlegame and an endgame array, every cell a count of
// a side's pawns in it; the term is White's minus Black's, cell by cell:
//
//   isolated_backward[1]  isolated_backward pawns: such a pawn scores isolated
//                         and this, and not backward. It landed as an increment
//                         on top of both, and S125's close folded it into a
//                         weight of its own, the same scores (DEC-331 (3)).
//   isolated_file[7]      isolated pawns by file, b to h. The a file has no
//                         cell: its pawns score the flat isolated weight
//                         alone, which is every cell's baseline.
//   doubled_file[7]       doubled pawns by file, b to h, the same way.
//   backward_rank[3]      backward_only pawns by own rank, 3 to 5; rank 2 is
//                         the flat backward weight's. A backward pawn stands
//                         on its own rank 2 to 5 only: the enemy pawn that
//                         attacks its stop square stands two ranks ahead.
//   phalanx[6]            phalanx pawns by own rank, 2 to 7.
//   supported[5]          supported pawns by own rank, 3 to 7: the defender
//                         stands a rank behind.
//   weak_unopposed[1]     weak_unopposed pawns.
//
// A file keeps its letter under the colour mirror and an own rank its number,
// which is what tests/test_evaluation's mirror case holds them to.
extern const int isolated_backward_mg[1];
extern const int isolated_backward_eg[1];
extern const int isolated_file_mg[7];
extern const int isolated_file_eg[7];
extern const int doubled_file_mg[7];
extern const int doubled_file_eg[7];
extern const int backward_rank_mg[3];
extern const int backward_rank_eg[3];
extern const int phalanx_mg[6];
extern const int phalanx_eg[6];
extern const int supported_mg[5];
extern const int supported_eg[5];
extern const int weak_unopposed_mg[1];
extern const int weak_unopposed_eg[1];

// The family's sets and raw counts per colour, WHITE first, each a side's own
// and positive, for the reason over passed_pawn_counts(): a miscount that hits
// both sides equally cancels in a difference, and no score sees a group at zero
// at all. The counts are indexed by the weights' cells above, so
// isolated_file[colour][0] is the b file and backward_rank[colour][0] own rank
// 3. tests/test_evaluation holds each to its mirror (DEC-331 (10)),
// tests/test_eval_model to the walk.
struct structure_family_t
{
  bb_t isolated_backward_set[2];
  bb_t backward_only_set[2];
  bb_t phalanx_set[2];
  bb_t supported_set[2];
  bb_t weak_set[2];
  bb_t open_set[2];
  int isolated_backward[2][1];
  int isolated_file[2][7];
  int doubled_file[2][7];
  int backward_rank[2][3];
  int phalanx[2][6];
  int supported[2][5];
  int weak_unopposed[2][1];
};

// Not on the hot path: the collecting instantiation, as above.
void structure_family_counts(const board_t* board, structure_family_t* out);

// S101's threat family (DEC-333), seven groups scored in stage two: summed into
// mobility's pair before its taper, under the clamp, so no truncating division
// is added and the lazy shortcut cannot change a decision at any weight. Landed
// at zero, each screened on its own part (DEC-259, adocs/data/S101_screen.sh),
// and all seven survivors fitted together and shipped on one SPRT's H1
// (evaluation.cpp says what they hold). The definitions are stated exactly
// because the walk in tests/test_walked_counts.hpp is written from them and the
// two have to mean the same thing, each implemented from its description
// (DEC-221): CPW *Hanging Piece*, "an attacked piece not defended by own man",
// *Loose Piece*, and *Pawn Pushes (Bitboards)*. Each count belongs to the
// attacking side.
//
// The attack sets, per side, each the raw squares its men attack on the board
// as it stands: no x-ray through a piece and no pin is read (DEC-333 (1)).
//
//   pawn, knight, bishop, rook, queen  the squares that class attacks.
//   king      the king's zone: its square and the eight around it, the set king
//             safety already reads. No man of either side shares the king's
//             square, so the extra bit reaches no count.
//   nonking   the five above together.
//   all       nonking and king: what the side defends, king and pawns included.
//
// The cells, each a middlegame and an endgame array, every cell a count of the
// enemy's men in it; the term is White's count minus Black's, cell by cell. A
// man is `undefended` when its own side's `all` does not hold its square.
//
//   threat_pawn[4]    enemy knight, bishop, rook, queen that own pawns attack.
//   threat_piece[5]   a piece attacked by a greater piece's lesser: enemy rook
//                     and queen that own knights attack, the same for own
//                     bishops, enemy queen that own rooks attack. Per pair: a
//                     rook both a knight and a bishop attack counts in both.
//   threat_minor[2]   enemy bishops own knights attack, enemy knights own
//   bishops
//                     attack. The two are one rank: no order between a knight
//                     and a bishop can be derived, since piece_value's split
//                     against the tables is arbitrary, so these are not
//                     "lesser" and sit apart.
//   hanging_piece[4]  enemy knight, bishop, rook, queen in own `nonking`,
//                     undefended. Adds to the lesser cells above: a distinct
//                     fact, the fit pricing the sum (DEC-333 (3)).
//   hanging_pawn[1]   enemy pawns in own `nonking`, undefended.
//   threat_king[4]    enemy pawn, knight, bishop, rook in the own king's zone,
//   not
//                     in own `nonking`, undefended: the rest of hanging, what
//                     only the king attacks. A queen has no cell: beside the
//                     enemy king it gives check, so the position is one no
//                     evaluation scores.
//   threat_push[4]    enemy knight, bishop, rook, queen attacked from a safe
//   push
//                     target and not attacked by an own pawn already. A fork
//                     counts each. A king's cell is S122's, a safe check.
//
// Push targets: an empty square directly ahead of an own pawn, and the empty
// square beyond it on the double push's rank, the fourth for White and the
// fifth for Black, from a first step no enemy pawn attacks, which leaves no en
// passant capture. A target is **safe**, chesso's own word (DEC-333 (4)), when
// no enemy pawn attacks it and it is unattacked or own-defended: enemy `all`
// does not hold it, or own `all` does. An approximation, stated: it ignores the
// square the pawn leaves and counts no exchange. "Nothing enemy attacks it",
// DEC-329 (2)'s word for a passer's push, cannot serve: a bishop or queen on
// the target's diagonal is itself the victim attacking it, two exact zero
// columns.
//
// Every man read here is a piece on the board, so no group can sit in the pawn
// table (DEC-332 (3)). S122's boundary is by target (DEC-333 (9)): S101 owns
// attacks on men, S122 squares and the king.
extern const int threat_pawn_mg[4];
extern const int threat_pawn_eg[4];
extern const int threat_piece_mg[5];
extern const int threat_piece_eg[5];
extern const int threat_minor_mg[2];
extern const int threat_minor_eg[2];
extern const int hanging_piece_mg[4];
extern const int hanging_piece_eg[4];
extern const int hanging_pawn_mg[1];
extern const int hanging_pawn_eg[1];
extern const int threat_king_mg[4];
extern const int threat_king_eg[4];
extern const int threat_push_mg[4];
extern const int threat_push_eg[4];

// The family's sets and raw counts per attacking colour, WHITE first, each a
// side's own and positive, for the reason over passed_pawn_counts(). The sets
// are the attack sets above, then the enemy men each kind reaches and the safe
// push targets. tests/test_evaluation holds each to its mirror (DEC-329 (6)),
// tests/test_eval_model to the walk.
struct threat_family_t
{
  bb_t pawn_attacks[2];
  bb_t knight_attacks[2];
  bb_t bishop_attacks[2];
  bb_t rook_attacks[2];
  bb_t queen_attacks[2];
  bb_t king_attacks[2];
  bb_t nonking[2];
  bb_t all[2];
  bb_t hanging_set[2];
  bb_t king_only_set[2];
  bb_t push_targets[2];
  bb_t push_hits[2];
  int threat_pawn[2][4];
  int threat_piece[2][5];
  int threat_minor[2][2];
  int hanging_piece[2][4];
  int hanging_pawn[2][1];
  int threat_king[2][4];
  int threat_push[2][4];
};

// Not on the hot path: the collecting instantiation of stage two.
void threat_family_counts(const board_t* board, threat_family_t* out);

// S122's king safety family (DEC-344), four linear groups and one curve, all
// in king safety's pair before its one taper, so under the clamp. Landed at its
// seed, `No functional change`, each part screened offline (DEC-259,
// adocs/data/S122_screen.sh). The definitions are chesso's own and stated
// exactly, because the walk in tests/test_walked_counts.hpp is written from
// them and the two have to mean the same thing (DEC-221): CPW *King Safety*
// gives the zone, the attacker count and the words "safe queen contact check"
// and defines neither "safe", "weak" nor "defender". Each count belongs to the
// king it is about, K, the attacker A being the other side; the attack sets
// are S101's above, raw, no x-ray and no pin.
//
//   checks[4]     safe checks by A's knight, bishop, rook, queen on empty
//                 targets: an empty square a piece of that type of A's
//                 attacks, from which that type would attack K's square
//                 through the board as it stands, that no man of K's but its
//                 king attacks, and, if K's king does attack it, that another
//                 class of A's -- a pawn, the king or another piece type --
//                 attacks too. A check that captures is S101's, by target
//                 (DEC-344 (8)).
//   weak[1]       zone squares A's `nonking` holds and K's `nonking` does not:
//                 attacked by A's men, defended by no man of K's but the king.
//   defenders[1]  zone squares K's knights and bishops attack, the union.
//   storm[7]      per file of K's file and its neighbours, the closest enemy
//                 pawn in front of K at rank distance 1 to 4, free or blocked:
//                 blocked when K's pawn stands directly before it, a rank
//                 nearer K. Cells: distance 1; 2, 3, 4 free; 2, 3, 4
//                 blocked. **Distance 1 blocked maps to distance 1's cell**:
//                 K's pawn would stand beside K on its rank and the enemy pawn
//                 gives check, which no corpus row is in (DEC-344 (3)), so
//                 one cell takes both. Pawns and the king square only, so it
//                 sits in S118's slot beside the shelter.
//
// The curve, T(x) = max(0, x)^2 / KS_CURVE_DIVISOR per side and per half,
// White's king's less Black's taken off White's score, added to the pair's
// halves before the taper: x is a weighted sum of KS_CURVE_INPUTS counts of
// that king's, the constant 1 first, then the four attacker counts and the
// zone incidences king_safety_features() counts, then the four checks, weak
// and defenders above. Seeded at the constant alone, 45 in both halves:
// 45^2 / 2048 is 0, and in reals both sides' T are equal, so the term is
// exactly zero while every input's gradient is not where its counts differ
// (DEC-134 form b, DEC-344 (2)). The divisor is a gauge for reals, chosen
// from chesso's own scale, and is not 4096 for DEC-344 (2)'s reason.
extern const int ks_checks_mg[4];
extern const int ks_checks_eg[4];
extern const int ks_weak_mg[1];
extern const int ks_weak_eg[1];
extern const int ks_defenders_mg[1];
extern const int ks_defenders_eg[1];
extern const int ks_storm_mg[7];
extern const int ks_storm_eg[7];
extern const int ks_curve_mg[12];
extern const int ks_curve_eg[12];

inline constexpr int KS_CURVE_DIVISOR = 2048;
inline constexpr int KS_CURVE_INPUTS = 12;

enum ks_curve_input_t
{
  KSC_CONSTANT,
  KSC_KNIGHT_ATTACKERS,
  KSC_BISHOP_ATTACKERS,
  KSC_ROOK_ATTACKERS,
  KSC_QUEEN_ATTACKERS,
  KSC_ZONE_ATTACKS,
  KSC_KNIGHT_CHECKS,
  KSC_BISHOP_CHECKS,
  KSC_ROOK_CHECKS,
  KSC_QUEEN_CHECKS,
  KSC_WEAK,
  KSC_DEFENDERS,
  KSC_INPUT_COUNT
};

static_assert(KSC_INPUT_COUNT == KS_CURVE_INPUTS, "the curve's inputs");

enum ks_storm_cell_t
{
  KST_D1,
  KST_D2_FREE,
  KST_D3_FREE,
  KST_D4_FREE,
  KST_D2_BLOCKED,
  KST_D3_BLOCKED,
  KST_D4_BLOCKED,
  KST_CELL_COUNT
};

// The family's sets and counts per king, WHITE's first, each a side's own and
// positive, for the reason over passed_pawn_counts(). `curve` is each side's
// inputs, the constant's 1 included. `checks_any` is the census's reading 2
// without the empty-target clause, a check that captures counted too: no term
// reads it, and it is collected for tools/margin_census's graded set, the
// set DEC-344 (4)'s bar is written over. tests/test_evaluation holds each to
// its mirror, tests/test_eval_model to the walk.
struct king_danger_t
{
  bb_t check_targets[2][4];
  bb_t weak_set[2];
  bb_t defended_set[2];
  int checks[2][4];
  int checks_any[2][4];
  int weak[2][1];
  int defenders[2][1];
  int storm[2][7];
  int curve[2][12];
};

// Not on the hot path: the collecting instantiation of stage two.
void king_danger_counts(const board_t* board, king_danger_t* out);

// S124's endgame family (DEC-350): a scale factor on stage one's endgame half,
// thirteen cells by counts, and mop-up's three linear pairs. Landed at its
// identity, every cell's factor at ENDGAME_SCALE_ONE and mop-up's weights at
// zero, `No functional change`; each part is screened offline and the family
// shares one SPRT (DEC-259). Every definition is chesso's own and stated here
// exactly, because the walk in tests/test_walked_counts.hpp is written from it
// (DEC-221); mop-up's first two counts are CPW *Mop-up Evaluation*'s features,
// read 2026-11-03, whose constants are a program's and seed nothing
// (DEC-105). Nothing here reads who is winning: the cells are counts, and the
// one sign they take is E1's.
//
//   E1        stage one's endgame half with the material in it, White
//             relative: board->material plus the endgame value of stage
//             one's positional pair -- the piece-square tables, the pawn
//             families, piece placement and mop-up below -- as the engine
//             sums it before the taper. Material is inside it so that the
//             five material/table gauges stay null: c on a piece's value and
//             c off its tables moves no E1 (DEC-350 (1)).
//   strong    WHITE when E1 > 0, BLACK when E1 < 0, none at 0.
//   npm[s]    a side's men in phase units, phase_value's, so the boundaries
//             below move with phase_value and with nothing a refit fits; a
//             minor is one knight's or bishop's.
//   P, d      the strong side's pawns, and npm[strong] - npm[weak].
//
// A position's cell, the first that holds:
//
//   LONE      a side has its king and nothing else: no cell. Every position
//             is_insufficient_material() calls dead is one, and the search
//             scores those DRAW_SCORE before it asks evaluate(), so the
//             detector and the factor divide cleanly (the accepts' boundary):
//             the detector draws, the factor scales, and LONE is all this
//             reads of it.
//   OCB       one bishop a side, on squares of opposite colours (one_colour):
//             PURE, no knight, rook or queen on the board, cell by P <= 2, 3
//             to 4, >= 5; ROOK, one rook a side and no knight or queen, one
//             cell; any other: no cell (the record's removed general case).
//   PAWNS     a strong side with P <= 2: cell by P, 0 to 2, and d <= 0, d up
//             to a minor, d past a minor; P >= 3, or no strong side: no cell.
//
// Thirteen cells, numbered ENDGAME_CELL_* below; ENDGAME_CELL_NONE is f = F.
// The factor f_c, an integer in [0, F] with F = ENDGAME_SCALE_ONE = 128,
// multiplies E1 inside stage one's one taper (reading A, stage two
// untouched): stage one's integer is
//
//   material + (F X + (f_c - F) E1 (T - phase)) / (T F),  T = GAME_PHASE_MAX
//
// X being the numerator taper() divides, truncating once as taper() does, so
// at f_c = F it is taper()'s integer exactly. F is unscaled, and f >= 0 never
// flips E1's sign. 0 removes E1's share and no more: what stage one keeps is
// (material + the pair's middlegame half) phase / T, which is 0, a draw, at
// phase 0, a board of kings and pawns, and elsewhere only where the two
// cancel. F is DEC-134 form (b): a unit of f moves the score by under E1 /
// 128, under 8 cp up to E1 of 1000, and T F is one constant divisor.
// **The truncation bound moves once a cell leaves F**: T F loses up to
// (T F - 1) / (T F) where T lost (T - 1) / T; tests/test_eval_trace.cpp states
// the arithmetic.
//
// **The cell is a function of the counts and of E1's sign**, and the sign
// moves whenever a fit moves material or the tables, so the trace records
// both candidates, the cell White's being strong would select and Black's,
// and the tuner picks by the sign it computes (tools/tuner_trace.hpp).
//
// Mop-up, in stage one's positional pair, signed for the side with men. Its
// domain is a lone king against a side with no pawn and men of more phase
// units than a minor, knights alone excepted. Its three counts, the side with
// men's own:
//
//   centre    the lone king's Manhattan distance to the four centre squares,
//             0 to 6: its file's distance to the d or e file plus its rank's
//             to the fourth or fifth rank.
//   kings     14 less the Manhattan distance between the two kings, 0 to 12.
//   corner    for king, bishop and knight alone, 7 less the lone king's
//             Chebyshev distance to the nearer corner of the bishop's square
//             colour, 0 to 7; 0 for any other material (chesso's own).
inline constexpr int ENDGAME_SCALE_ONE = 128;

enum endgame_cell_t
{
  ENDGAME_CELL_P0_D0,
  ENDGAME_CELL_P0_D1,
  ENDGAME_CELL_P0_D2,
  ENDGAME_CELL_P1_D0,
  ENDGAME_CELL_P1_D1,
  ENDGAME_CELL_P1_D2,
  ENDGAME_CELL_P2_D0,
  ENDGAME_CELL_P2_D1,
  ENDGAME_CELL_P2_D2,
  ENDGAME_CELL_OCB_LOW,
  ENDGAME_CELL_OCB_MID,
  ENDGAME_CELL_OCB_HIGH,
  ENDGAME_CELL_OCB_ROOK,
  ENDGAME_CELL_COUNT,
  ENDGAME_CELL_NONE = ENDGAME_CELL_COUNT
};

enum mopup_feature_t
{
  MOPUP_CENTRE,
  MOPUP_KINGS,
  MOPUP_CORNER,
  MOPUP_FEATURE_COUNT
};

extern const int endgame_scale[ENDGAME_CELL_COUNT];
extern const int mopup_mg[MOPUP_FEATURE_COUNT];
extern const int mopup_eg[MOPUP_FEATURE_COUNT];

// The family's counts. `cell` is the candidate pair, the cell if WHITE is the
// strong side and if BLACK is, ENDGAME_CELL_NONE for none; which one the
// engine applies is E1's sign at its own weights. `mopup` is per side, WHITE
// first, the side with men's three counts and zeros for the other, all zero
// outside the domain. tests/test_eval_model holds both to the walk.
struct endgame_family_t
{
  int cell[2];
  int mopup[2][MOPUP_FEATURE_COUNT];
};

// Not on the hot path: the functions stage one calls, collected.
void endgame_family_counts(const board_t* board, endgame_family_t* out);

// S102's outposts and space (DEC-351): twelve linear cells in stage one's
// positional pair, inside S124's E1, before its one taper -- no new division
// and no clamp. Landed at its identity, every weight zero, `No functional
// change`; the nine parts are screened offline and the family shares one SPRT
// (DEC-259). From the descriptions of CPW *Outposts*, *Center* and *Space*
// (read 2026-11-04, DEC-221); every definition below is chesso's own and is
// stated exactly, because the walk in tests/test_walked_counts.hpp is written
// from it. No page gives a number and no engine's mask or constant was read
// (DEC-105, DEC-134). Nothing here reads who is winning: each count is men
// and squares picked by pawn attacks, files and ranks.
//
// White's squares are given; Black's are their mirror, rank r to 9 - r, and
// "own rank" is the side's own. A term is White's count less Black's.
//
//   span[c]     every square a pawn of c's can ever attack as it advances:
//               the files beside c's front span, src/evaluation.cpp
//               pawn_pass's attack span.
//   attacks[c]  the squares c's pawns attack now.
//   region[c]   the page's "in the center or on the opponent's half of the
//               board": CPW *Center*'s four inner squares and own ranks 5 to
//               8, so own rank 4 on files d and e and every square of own
//               ranks 5 to 8.
//   hole[c]     a square of region[c] outside span[enemy] (the page's "no
//               longer attackable by opponent pawns").
//   outpost[c]  a hole attacks[c] holds (the page's "defended by an own pawn").
//
// The outpost family, own men on those squares, each man counted once:
//
//   knight      knights on an outpost, four cells by the square's own rank:
//               rank 4 (files d and e), rank 5, rank 6, ranks 7 and 8 together
//               (P1, the page's form).
//   exchange    knights on an outpost where the enemy has no knight and no
//               bishop on the outpost square's colour (P2, the page's "no
//               minors that he can exchange for an outpost piece").
//   hole        knights on a hole attacks[c] does not hold (P3, a departure:
//               the defended clause left out, beside P1 and not instead).
//   flank       knights on own rank 4 off files d and e, outside span[enemy]
//               and in attacks[c] (P4, a departure: the region widened by the
//               rest of own rank 4).
//   bishop      bishops on an outpost (P5, the page's "diagonal outpost",
//               named and not defined: the page's clauses with a bishop).
//   reach       own knights in the knight moves of the outpost squares no
//               own man stands on, defined set-wise: a knight counts once
//               however many of them it reaches (P6, the page's "about to be
//               occupied by a knight"; the one-move rule is chesso's own).
//               A knight is in the knight moves of a set exactly when one of
//               its jumps lands in it, so the per-knight form is the same
//               number (adocs/data/S102_census.txt, 0 of 12614588 side-counts
//               apart).
//
// The space family, CPW *Space*'s area and its doubling:
//
//   area[c]     files c to f on own ranks 2 to 4, twelve squares.
//   safe[c]     a square of area[c] no own pawn stands on and attacks[enemy]
//               does not hold ("safe" is chesso's reading, pawns alone).
//   rear[c]     the squares behind an own pawn on its file, strictly (the
//               page's "rearspan").
//   count       safe squares, those on rear[c] twice, 0 to 24 (P7, "counting
//               twice if on a rearspan of an own pawn").
//   open        count times the files with no pawn of either colour, 0 to 8
//               (P8).
//   pieces      count times the side's own knights, bishops, rooks and
//               queens (P9).
//
// P8 and P9 are the page's "multiplied by a weight, determined by the number
// of own pieces minus number of open files" with its two factors apart; the
// page's own form is the tie w8 = -w9 (DEC-351, Q3 (c)).
//
// **Where each is computed, the accepts' clause.** The outposts read knights
// and bishops, so they cannot sit in the pawn entry (DEC-332 (3)): stage one's
// outside_pawn_terms() builds the span and the pawn attacks from the two pawn
// bitboards at every evaluation, behind a gate -- no knight on the board and
// no bishop in its side's region, and every outpost count is zero. Space reads
// pawns alone but for P9's factor: pawn_pass() computes the count and P7 and
// P8 on a table miss from fills it already makes, into the entry's score, and
// stores the count in the entry as SPACE_PAWNLESS less it
// (src/data_structures.hpp, pawn_entry_t); outside_pawn_terms() decodes it
// for P9. No second pawn pass and no pass over the board: the knight moves of
// a set are a fixed eight shifts and masks (DEC-351 (11)).
enum outpost_feature_t
{
  OUTPOST_KNIGHT_RANK4,
  OUTPOST_KNIGHT_RANK5,
  OUTPOST_KNIGHT_RANK6,
  OUTPOST_KNIGHT_RANK78,
  OUTPOST_EXCHANGE,
  OUTPOST_HOLE,
  OUTPOST_FLANK,
  OUTPOST_BISHOP,
  OUTPOST_REACH,
  OUTPOST_FEATURE_COUNT
};

enum space_feature_t
{
  SPACE_AREA,
  SPACE_OPEN,
  SPACE_PIECES,
  SPACE_FEATURE_COUNT
};

extern const int outpost_mg[OUTPOST_FEATURE_COUNT];
extern const int outpost_eg[OUTPOST_FEATURE_COUNT];
extern const int space_mg[SPACE_FEATURE_COUNT];
extern const int space_eg[SPACE_FEATURE_COUNT];

// The family's counts per side, WHITE first, in the feature orders above:
// `space` holds each side's own count and its two products, so a term's
// coefficient is the White row less the Black one. The sets are the ones the
// outpost counts read, for the mirror cases: `holes` and `outposts` in each
// side's region, filled whatever the board's men. tests/test_eval_model holds
// the counts to the walk.
struct outpost_space_t
{
  int outpost[2][OUTPOST_FEATURE_COUNT];
  int space[2][SPACE_FEATURE_COUNT];
  bb_t holes[2];
  bb_t outposts[2];
};

// Not on the hot path: the collecting instantiations of the two passes stage
// one makes, every count computed whatever the weights.
void outpost_space_counts(const board_t* board, outpost_space_t* out);

// The pawn entry of two pawn sets as the collecting pass writes it, every
// field the entry holds written whatever the weights, for the entry's
// zero-slot rule (src/data_structures.hpp): tests/test_evaluation.cpp holds a
// pawnless structure's entry to the zero slot byte for byte. Not on the hot
// path.
void pawn_entry_collected(bb_t white_pawns,
                          bb_t black_pawns,
                          pawn_entry_t* out);

// The piece placement weights, indexed by feature: 0 bishop pair, 1 rook on an
// open file, 2 rook on a half-open file, 3 bad bishop, 4 bad bishop rammed, 5
// trapped minor, 6 trapped rook. Exposed for the same reason as the weights
// above: the tuner (tools/tuner_layout.hpp) starts from what the engine ships
// instead of from a copy of it that would be free to drift.
//
// **Fitted since S135, five of the seven.** S027 fitted piece placement (mg
// {2, 32, 8, -26} / eg {55, -8, 12, 11}), its bundled SPRT read -5.48 +/-
// 11.46 and H0, and the weights were zeroed by hand and held there by
// `--freeze piece_placement` in every fit from S065 to S083 (DEC-057). S135's
// screen kept the bishop pair, both rook files and the two trapped counts, and
// their joint fit ships on its SPRT's H1 (DEC-259, DEC-315); the bad bishop
// and its rammed share stay at zero, dropped by the screen. evaluation.cpp
// says so beside the weights, and adocs/plan_done/S100_*.md carries the
// ledger. The passed pawn buckets, pawn structure and king safety weights
// above and below ship fitted since S027, and S123's passed pawn family above
// since its SPRT's H1; tempo is zero for its own reason, stated at its block.
//
// The seven definitions, stated exactly, because the tuner's model is written
// from this comment and the two have to mean the same thing: the first three
// here, the four S135 added further down. Each is about one side's own pieces;
// the term is the White count minus the Black one, feature by feature.
//
//   bishop_pair     1 when the side has two or more bishops, 0 otherwise. Not a
//                   count of bishops: it is the pair that is claimed to be
//                   worth something, so three bishops off a promotion still
//                   score 1. Square colour is not asked about -- two bishops on
//                   the same colour count as a pair here.
//   rook_open       own rooks standing on a file carrying no pawn of either
//                   colour. The rook's own rank does not enter it, and neither
//                   does anything else standing on the file: pieces are not
//                   pawns and do not close a file.
//   rook_half_open  own rooks standing on a file carrying no own pawn and at
//                   least one enemy pawn.
//
// Counts and not booleans for the two rook features: two rooks on open files
// count two. Only rooks are asked about, so a queen on an open file is not
// counted anywhere here.
//
// rook_open and rook_half_open exclude each other.
//
// **Rook on the seventh is not here.** Until S134 it was a fourth feature, own
// rooks on the rank the enemy's pawns start on, and that is exactly the signed
// sum of eight psqt[ROOK] columns -- the rank is squares 8..15 for both colours
// once Black is mirrored -- so it could carry no weight the table cannot. Its
// zero weight was folded into psqt[ROOK][8..15] and the feature deleted
// (DEC-090). A conditional version, one that asks about the enemy king or the
// pawns still on that rank, is a different feature and would need its own
// identity check (tools/feature_audit) as well as its own fit.
//
// **A file with an own pawn on it is neither open nor half-open**, whatever
// the enemy has there. The two features are disjoint by construction and their
// sum is not "rooks on files this side's pawns do not block" -- a rook behind
// its own pawn scores zero in both, deliberately.
//
// **The four S135 added (DEC-258)**, from CPW *Bad Bishop* ("a bishop whose
// mobility is restricted by own pawns", a situation "semi-permanent (more so
// if the position is blocked)") and CPW *Trapped Pieces* ("the extreme
// examples of poor mobility", given as a list of examples):
//
//   bad_bishop         for each own bishop, the own pawns standing on squares
//                      of that bishop's colour, summed over the side's bishops.
//                      A count: two bishops on one colour each count that
//                      colour's pawns, and a side with no bishop scores 0
//                      whatever its pawns. Where the pawns stand otherwise --
//                      in front of the bishop or behind it, inside a chain or
//                      not -- is not asked.
//   bad_bishop_rammed  the same sum over the rammed own pawns alone: a pawn is
//                      rammed when the square directly ahead of it holds an
//                      enemy pawn. Only a pawn rams; a piece in front does not.
//                      Every pawn counted here is also counted in bad_bishop,
//                      so the two overlap by construction and the fit prices
//                      the rammed share on top of the plain one.
//   trapped_minor      own knights and bishops standing on one of the patterns
//                      below, each piece counted once however many it meets.
//                      White's, with Black's pawns; the second of each pair is
//                      the first mirrored across the d and e files:
//                        bishop on h7, pawns on f7 and g6 / a7, c7 and b6
//                        bishop on h6, pawns on g5 and f6 / a6, b5 and c6
//                        knight on h8, a pawn on h7 or f7 / a8, a7 or c7
//                        knight on h7, pawns on g7 and either h6 or f6 /
//                          a7, b7 and either a6 or c6
//                      Black's are White's with every rank mirrored, rank r to
//                      9 - r, and White's pawns: a bishop on h2 with pawns on
//                      f2 and g3, and so on. Nothing else about the piece is
//                      asked -- whether it is attacked, or has a move.
//   trapped_rook       own rooks on h1, g1, h2 or g2 while the own king stands
//                      on f1 or g1, and own rooks on a1, b1, a2 or b2 while it
//                      stands on c1 or b1; for Black the ranks are mirrored, h8
//                      to b7 with the king on f8, g8, c8 or b8. A count: two
//                      rooks in the corner count two.
//
// None of the four is exclusive of the features above or of each other. Rank
// and file are a8 = index 0 throughout, as the rest of this file.
extern const int piece_placement_mg[7];
extern const int piece_placement_eg[7];

// The raw counts the term is built from, per colour, WHITE first, in the
// feature order above. Exists for tests/test_eval_model and per colour rather
// than as the difference, for the reasons written out over
// passed_pawn_counts(). Both of them apply here at full strength: the two bad
// bishop columns still weigh zero, so no score sees those counts at all, and a
// miscount that hits both sides equally stays invisible in a difference for
// the five that are fitted.
//
// Not on the hot path: it is the collecting instantiation of the same function
// evaluate_cheap() calls, so there is one extraction and no second
// implementation to drift.
void piece_placement_counts(const board_t* board, int out[2][7]);

// The tempo weights: a bonus for having the move, middlegame and endgame,
// tapered like every other term. Exposed for the same reason as the weights
// above: the tuner (tools/tuner_layout.hpp) starts from what the engine ships
// instead of from a copy of it that would be free to drift.
//
// **Zero, and not because the tuner has not reached them.** It has: `--only
// tempo` fitted mg 10, eg 0 at S027 and the SPRT that followed reached neither
// bound over 3000 games. The pair was put back to zero and the plumbing kept,
// so what ships is a measured "smaller than this instrument can see" and not a
// term still waiting for its first fit -- evaluation.cpp has the run and what
// S100 added to it.
//
// **The only term here that is not a function of the board**, which is what
// makes its placement the whole definition. evaluate() answers from the side to
// move's point of view and evaluate_cheap() resolves that sign by negating a
// White-relative sum; the bonus is added *after* that negation, so it pays
// whichever side is on move. Added before it, it would pay White -- a different
// term that agrees with this one on every position where White happens to be to
// move, and disagrees on every other.
//
// It has no count to expose and no per-colour row, unlike the four terms above.
// The feature is the same 1 for whoever is to move, so there is nothing an
// accessor could report that the side to move does not already say. What checks
// it instead is that the score of a position and the score of the same position
// with the other side to move sum to twice this bonus -- test_eval_model, "the
// move is worth the same to either side".
extern const int tempo_mg;
extern const int tempo_eg;

// What the king safety term counts, in the order its weights are indexed. The
// first four are attacker counts by piece type and share the order the mobility
// weights use.
enum king_safety_feature_t
{
  KS_KNIGHT_ATTACKERS,
  KS_BISHOP_ATTACKERS,
  KS_ROOK_ATTACKERS,
  KS_QUEEN_ATTACKERS,
  KS_ZONE_ATTACKS,
  KS_SHIELD_NEAR,
  KS_SHIELD_FAR,
  KS_OPEN_FILE,
  KS_HALF_OPEN_FILE,
  KS_FEATURE_COUNT
};

// The king safety weights, one per feature above. Exposed for the same reason
// as the mobility weights: the tuner (tools/tuner_layout.hpp) starts from what
// the engine ships instead of from a copy of it that can drift.
//
// Fitted and shipping non-zero since S027 -- see evaluation.cpp for the fit,
// for why the model is linear, and for why a sign here is not a chess
// statement: the four attacker counts and the incidence count are collinear by
// construction, so what was fitted is their sum (DEC-044).
extern const int king_safety_mg[KS_FEATURE_COUNT];
extern const int king_safety_eg[KS_FEATURE_COUNT];

// The raw counts the term is built from, per colour, WHITE first. Each side's
// row is about its own king: the attackers are the other side's pieces bearing
// on it, the shelter is its own pawns in front of it.
//
// It exists so that each of the nine counts is checked on its own:
// tests/test_eval_model holds them to the walk in tests/test_walked_counts.hpp,
// which shares no code with the engine. A score cannot: it is one weighted
// White-minus-Black sum over nine collinear counts, so a miscount in one
// feature offset by another, or one that hits both sides equally, cancels
// before it reaches the number.
//
// Not on the hot path: it is the collecting instantiation of the same function
// evaluate() calls, so there is one extraction and no second implementation to
// drift.
void king_safety_features(const board_t* board, int out[2][KS_FEATURE_COUNT]);

// The expensive terms before the clamp, in the orientation the correction is
// applied in: clamping their sum to the margin below reproduces exactly what
// evaluate() adds to evaluate_cheap().
//
// It exists because the clamp lives inside evaluate_expensive() and nothing
// outside that file can see the number it truncated, so the margin cannot be
// re-decided from data without this. tools/eval_spread reads a position corpus
// through it. Split because a large correction coming from mobility, from king
// safety or from both at once are three different answers.
//
// `threats` is S101's family, kept apart so that S122 can still read mobility's
// own spread (DEC-333 (10)). The family shares mobility's taper, so it is the
// taper of the two together less the taper of mobility alone: the three add up
// to the number the clamp reads, digit for digit.
//
// Off the hot path by construction rather than by measurement: it goes through
// the same collecting instantiation king_safety_features() uses, so the
// instantiation the search compiles keeps exactly one caller. Handing that one
// a second caller is what cost 21 % once -- see king_shelter_features() in
// evaluation.cpp.
void evaluate_expensive_terms(const board_t* board,
                              int* mobility,
                              int* safety,
                              int* threats);

// The largest correction the expensive terms are allowed to apply. The shortcut
// is only sound while that holds, so it is asserted over a position list rather
// than assumed -- see test_evaluation "the lazy shortcut cannot change a
// decision".
//
// 184 since S085's SPSA run raised it from 150. Both are above the largest
// correction observed over 149084 positions of S028 self-play, where the
// tapered mobility term ran p50 19, p95 60, p99 81, p99.9 107 and a maximum of
// 143 centipawns -- so the clamp still never binds on that corpus and the
// shortcut's soundness argument is unchanged by the move. S039 measured
// retiring the shortcut and this clamp together and read H0 (record ca578de,
// revert 74d0adf): both are kept, and this number with them.
//
// It bounds the sum of every expensive term, not each one, so king safety
// shares the same budget -- and it has shipped at fitted, non-zero weights
// since S027, so the mobility figures above are no longer the whole correction.
// The whole correction was measured at that point: tools/eval_spread over the
// same 1490839 positions put the combined number at p50 27, p95 90, p99 128,
// p99.9 178 and a maximum of 330, clamping 0.365 % of them against 0.104 % with
// king safety at zero. That was taken at the margin of 150 that shipped then,
// so on that corpus the share clamped at 184 is lower and has not been
// re-measured. tools/eval_spread measures the spread and, since S288, the
// share clamped at the shipped margin first among its candidates; the tuner's
// load report counts the same share ("the clamp binds on"), which at S262
// read 36503 of the 10795695 rows of selfplay_v2_dedup.tsv, 0.338 %.
//
// 275 since S122's phase 2, re-derived from the king safety family's own
// fitted spread under the kept clamp (DEC-324, DEC-344 (4)): the screen fitted
// every part at 184, read 275 as the smallest multiple of 25 at which at most
// 0.5 % of rows bind and the graded set's bound rows hold at most 10 % of its
// gradient mass, refitted at 275 and passed there, 0.138 % bound; at DEC-353's
// candidate the clamp binds on 0.153 % of S122's corpus. The paragraphs above
// are 184's, kept as they were measured.
//
// The value itself moved to src/search_params.hpp at S073, where it is one of
// the parameters the tune build exposes over UCI. What it means stays here,
// because it is a claim about the evaluation rather than about the search.

// How far into the game the position is: GAME_PHASE_MAX with a full set of
// pieces, 0 once only kings and pawns remain. Tapered terms interpolate on it.
// Pawns and kings do not count toward it, and promotions cannot push it past.
int game_phase(const board_t* board);

#define GAME_PHASE_MAX 24

// The interpolation every tapered term goes through: the packed score's two
// halves weighted by the phase, then one division truncating towards zero. The
// halves come apart first because a packed score cannot be divided (S117).
// Each call is one truncation, so a site that tapers two terms separately
// truncates twice -- stage two does, deliberately, see
// evaluate_mobility_and_king_safety().
inline int taper(score_t score, int phase)
{
  return (mg_value(score) * phase +
          eg_value(score) * (GAME_PHASE_MAX - phase)) /
         GAME_PHASE_MAX;
}

// The packed copies the evaluation reads in place of the plain weight arrays
// above, each derived from its mg/eg pair at compile time (S117); mobility's
// is the four tables end to end, MOBILITY_OFFSET[type] + count. Declared for
// the test that compares their halves with the plain arrays: a pair packed the
// wrong way round is invisible to the bench once a refit has moved the bench
// anyway, and invisible to it now for tempo and placement's two bad bishop
// columns, whose weights are zero. The piece-square tables' copy, psqt_score,
// is in eval_tables.hpp.
extern const std::array<score_t, MOBILITY_CELLS> mobility_score;
extern const std::array<score_t, KS_FEATURE_COUNT> king_safety_score;
extern const std::array<score_t, 5> passed_pawn_score;
extern const std::array<score_t, 3> pawn_structure_score;
extern const std::array<score_t, 7> piece_placement_score;
extern const score_t tempo_score;
extern const std::array<score_t, 6> passed_free_score;
extern const std::array<score_t, 6> passed_safe_score;
extern const std::array<score_t, 6> passed_king_own_score;
extern const std::array<score_t, 6> passed_king_enemy_score;
extern const std::array<score_t, 5> candidate_passer_score;
extern const std::array<score_t, 1> isolated_backward_score;
extern const std::array<score_t, 7> isolated_file_score;
extern const std::array<score_t, 7> doubled_file_score;
extern const std::array<score_t, 3> backward_rank_score;
extern const std::array<score_t, 6> phalanx_score;
extern const std::array<score_t, 5> supported_score;
extern const std::array<score_t, 1> weak_unopposed_score;
extern const std::array<score_t, MOPUP_FEATURE_COUNT> mopup_score;
extern const std::array<score_t, OUTPOST_FEATURE_COUNT> outpost_score;
extern const std::array<score_t, SPACE_FEATURE_COUNT> space_score;
int capture_score(const board_t* board, move_t move);

// The raw signed history a quiet move carries -- the butterfly entry plus
// S222's weighted continuation entry -- and the one path a consumer reads it
// through. Raw, never score_move's return: a killer scores 900000 there and a
// countermove 700000, and a consumer that divides one of those by a history
// divisor is reading a band constant, which is S093's own hazard. Pre-make,
// like every caller -- `active_color` indexes the table with the side that
// plays the move.
//
// **One production reader today, score_move's quiet band below** (a test case
// reads it too). It was factored out for
// S098's history-scaled reduction, which read the same number so that the
// ordering and the reduction could not disagree about it; that term measured
// zero at three scales and left the tree (DEC-213). What is left is the
// factoring, kept deliberately: it is behaviour-neutral, and a rule that wants
// a move's history -- S127's refits, a later reduction or pruning term --
// reads this rather than writing a second copy of the arithmetic that would be
// free to drift, the way continuation_entry is one index so a write and a read
// cannot disagree.
//
// **Defined here rather than in the .cpp, and that is a measurement.** There is
// no LTO in this build -- S270 measured g++ 13's 1.6 % slower here, and left it
// off -- so a definition in evaluation.cpp is a call per quiet scored: ten
// interleaved bench pairs read 3815942 nodes per second against 3632322 with
// it out of line, -4.81 %, the two groups not overlapping. Inline
// here the arithmetic folds into its call site. Behaviour-neutral by
// construction and proved by the signature: the bench total is the same number
// either way, and the removal above is what proves it again -- this tree's
// total is the reference's exactly.
inline int quiet_history_sum(const game_t* game,
                             const search_state_t* state,
                             move_t move,
                             move_t prev_move)
{
  // Signed since S093: a quiet that was tried and did not cut off carries a
  // malus, so this band runs [-QuietHistoryMax, +QuietHistoryMax] rather than
  // from zero. Gravity bounds it on the way in, so it can never reach the
  // countermove band above, and nothing sits below it -- both edges are
  // asserted in tests/test_evaluation.cpp.
  int score = state->quiet_history[game->board.active_color][MOVE_FROM(move)]
                                  [MOVE_TO(move)];

  // S222. The one-ply continuation term, on a scale of its own: its entry is
  // bounded by CONT_HIST_BOUND rather than by QuietHistoryMax, and
  // ContHistWeight is what decides how much of the quiet band it may span
  // against plain history's own. Summed in `int`, which the sum needs: two
  // int16_t entries at their bounds already exceed int16_t, and the weight
  // multiplies one of them by up to twenty.
  //
  // Guarded on there being a previous move to index at all -- the root ply and
  // the node right after a null move pass 0, and 0 is the (W_PAWN, a8) cell
  // and not an absent one.
  //
  // With both terms at their extremes the band this returns widens to
  // [-(QuietHistoryMax + ContHistWeight * CONT_HIST_BOUND / 100), +the same],
  // and the clearance against the countermove band above is asserted at both
  // declared maxima in tests/test_evaluation.cpp "the declared history ceiling
  // clears the band above it" -- the one-way door CLAUDE.md names, whose
  // symptom would be lost rating and not a wrong node count.
  if (prev_move != 0) {
    score +=
        (CONT_HIST_WEIGHT * continuation_entry(state, prev_move, move)) / 100;
  }

  return score;
}


int score_move(const game_t* game,
               const search_state_t* state,
               move_t move,
               move_t tt_move,
               size_t ply,
               move_t prev_move);
