#pragma once
// The tuner's parameter vector: which number sits at which index, and the
// values the engine ships at each. S262 moved it out of tools/eval_model.hpp,
// where it was written at S028 beside the hand-written mirror of evaluate()
// the tuner fitted until then. The tuner now reads the evaluation's own trace
// (tools/tuner_trace.hpp), and so since S276 do tools/feature_audit and
// tools/truncation_scan, which kept the mirror until S276 deleted it; the
// layout lives here, where the trace's term table, those tools and
// tools/tuner_groups.hpp read it. Nothing in it changed in the move: the
// indices, the order and the 823 are the ones every fit from S134 to S135
// emitted. S135 widened the piece placement block from three to seven, 831;
// S121 made mobility a table, 66 cells a half where it had four, 955; S123
// appended its passed pawn family after tempo, 1013; S125 its pawn structure
// family after S123's, 1073; S101 its threat family after S125's, 1121; S122
// its king safety family after S101's, 1171; S124 its endgame family after
// S122's, 1190; S102 its outposts and space after S124's, 1214.
#include <cstddef>
#include <cstdint>
#include "eval_tables.hpp"
#include "evaluation.hpp"

namespace tuner_layout
{

// piece_value[0..4], then psqt_mg[6][64], then psqt_eg[6][64]. The king's
// material value is not a parameter: both sides always have exactly one in a
// legal position, so it can only cancel.
constexpr size_t MATERIAL_COUNT = 5;
constexpr size_t SQUARE_COUNT = 6 * 64;

// Mobility, added at S034, a table since S121: one cell per count a piece can
// have, knight 0..8, bishop 0..13, rook 0..14, queen 0..27, laid end to end in
// that order (src/evaluation.hpp, MOBILITY_OFFSET), 66 for the middlegame and
// 66 for the endgame. Four weights a half, one per type times the count, until
// S121. Pawns and kings have no mobility term.
//
// A cell's coefficient is how many White pieces of its type have its count
// minus how many Black ones do, a property of the position and not of the
// parameters, so the model stays linear -- which is what keeps a pass over a
// million positions cheap and the gradient closed form. Taken from the
// engine's own width, as the counts below are.
constexpr size_t MOBILITY_COUNT = static_cast<size_t>(MOBILITY_CELLS);

// King safety, added at S027: nine counts about a side's own king, weighted for
// the middlegame and for the endgame and tapered the way mobility is. Linear in
// its weights for the same reason, so the counts enter as features too.
//
// Taken from the engine's enum rather than written as 9, so that a feature
// added there cannot leave the model fitting a shorter vector than the engine
// reads.
constexpr size_t KING_SAFETY_COUNT = KS_FEATURE_COUNT;

// Passed pawns, added at S035: five weights for the middlegame and five for the
// endgame, indexed by how far the pawn has advanced rather than by anything
// about the pawn itself. Bucket 0 is a pawn on its own second rank and bucket 4
// one on its own sixth. A pawn cannot stand on its own first or eighth rank,
// and one on its own seventh is in no bucket: it is a passer by definition, so
// a bucket for it was exactly the signed sum of eight psqt[pawn] columns, and
// S134 folded that bucket into them and deleted it (DEC-090). Six until then.
//
// Buckets rather than one weight scaled by the rank because the value of a
// passed pawn is not linear in how far it has come, and because the model is
// only allowed to be linear in its own parameters -- a rank multiplier would be
// a feature, not a parameter.
//
// Taken from the width of the engine's own weight array, as the two counts
// below are, so the model cannot fit a different number of buckets than the
// engine reads.
constexpr size_t PASSED_PAWN_COUNT =
    sizeof(passed_pawn_mg) / sizeof(passed_pawn_mg[0]);

// Pawn structure, added at S027: three counts per side -- isolated, doubled,
// backward, in that order -- weighted for the middlegame and for the endgame.
// The counts are a property of the position, so they enter as features and the
// model stays linear, exactly like the three terms above.
//
// Taken from the width of the engine's own weight array rather than written as
// 3, so that a feature added there cannot leave the model fitting a shorter
// vector than the engine reads. King safety takes the same guarantee from
// KS_FEATURE_COUNT; this term has no enum to take it from, because its index
// order is stated in prose over the arrays in src/evaluation.hpp instead.
constexpr size_t PAWN_STRUCTURE_COUNT =
    sizeof(pawn_structure_mg) / sizeof(pawn_structure_mg[0]);

// Piece placement, added at S027: seven counts per side since S135 -- bishop
// pair, rook on an open file, rook on a half-open file, then S135's bad bishop,
// bad bishop rammed, trapped minor and trapped rook, in that order -- weighted
// for the middlegame and for the endgame. The counts are a property of the
// position, so they enter as features and the model stays linear, exactly like
// the four terms above. Four until S134 deleted rook on the seventh, the signed
// sum of eight psqt[rook] columns (DEC-090); three from S134 to S135.
//
// Taken from the width of the engine's own weight array rather than written as
// 3, for the reason the pawn structure count is: a feature added there cannot
// then leave the model fitting a shorter vector than the engine reads.
constexpr size_t PIECE_PLACEMENT_COUNT =
    sizeof(piece_placement_mg) / sizeof(piece_placement_mg[0]);

// Tempo, added at S027: one weight for the middlegame and one for the endgame,
// tapered the way everything above is.
//
// The odd one out, and in the one way that matters here. Every other feature is
// a count of something on the board and is read out of the placement field;
// this one is not read from the board at all. The engine adds the bonus to the
// side to move's score, so in this White-relative model the feature is +1 with
// White to move and -1 with Black -- which means the model needs the FEN's
// *second* field, the only term here that does.
constexpr size_t TEMPO_COUNT = 1;

// S123's passed pawn family (DEC-329), appended after tempo so that every
// index before it, and every comment that pins one, keeps its meaning. Five
// arrays, each a middlegame and an endgame half, each indexed by the pawn's
// own rank from its second (src/evaluation.hpp defines the counts):
//
//   A  passed_free, passed_safe              ranks 2 to 7, 6 entries each
//   B  passed_king_own, passed_king_enemy    ranks 2 to 7, 6 entries each
//   C  candidate_passer                      ranks 2 to 6, 5 entries
//
// 58 parameters. Widths from the engine's own arrays, as above.
constexpr size_t PASSED_FREE_COUNT =
    sizeof(passed_free_mg) / sizeof(passed_free_mg[0]);
constexpr size_t PASSED_SAFE_COUNT =
    sizeof(passed_safe_mg) / sizeof(passed_safe_mg[0]);
constexpr size_t PASSED_KING_COUNT =
    sizeof(passed_king_own_mg) / sizeof(passed_king_own_mg[0]);
constexpr size_t CANDIDATE_PASSER_COUNT =
    sizeof(candidate_passer_mg) / sizeof(candidate_passer_mg[0]);

static_assert(sizeof(passed_king_enemy_mg) == sizeof(passed_king_own_mg) &&
                  PASSED_SAFE_COUNT == PASSED_FREE_COUNT,
              "A's two arrays and B's two are per rank 2 to 7");

// S125's pawn structure family (DEC-331), appended after S123's for the same
// reason S123's was appended after tempo. Seven arrays, each a middlegame and
// an endgame half (src/evaluation.hpp defines the counts and the cells):
//
//   isolated_backward   isolated pawns with their stop attacked, 1
//   isolated_file       isolated pawns by file b to h, 7
//   doubled_file        doubled pawns by file b to h, 7
//   backward_rank       backward pawns not isolated by own rank 3 to 5, 3
//   phalanx             phalanx pawns by own rank 2 to 7, 6
//   supported           supported pawns by own rank 3 to 7, 5
//   weak_unopposed      weak pawns with no enemy pawn ahead on the file, 1
//
// 60 parameters, each block a group of its own in tools/tuner_groups.hpp.
// Widths from the engine's own arrays, as above.
constexpr size_t ISOLATED_BACKWARD_COUNT =
    sizeof(isolated_backward_mg) / sizeof(isolated_backward_mg[0]);
constexpr size_t ISOLATED_FILE_COUNT =
    sizeof(isolated_file_mg) / sizeof(isolated_file_mg[0]);
constexpr size_t DOUBLED_FILE_COUNT =
    sizeof(doubled_file_mg) / sizeof(doubled_file_mg[0]);
constexpr size_t BACKWARD_RANK_COUNT =
    sizeof(backward_rank_mg) / sizeof(backward_rank_mg[0]);
constexpr size_t PHALANX_COUNT = sizeof(phalanx_mg) / sizeof(phalanx_mg[0]);
constexpr size_t SUPPORTED_COUNT =
    sizeof(supported_mg) / sizeof(supported_mg[0]);
constexpr size_t WEAK_UNOPPOSED_COUNT =
    sizeof(weak_unopposed_mg) / sizeof(weak_unopposed_mg[0]);

// S101's threat family (DEC-333), appended after S125's for the same reason.
// Seven arrays, each a middlegame and an endgame half (src/evaluation.hpp
// defines the sets and the cells), summed into mobility's pair in stage two:
//
//   threat_pawn    enemy N, B, R, Q an own pawn attacks, 4
//   threat_piece   N>R, N>Q, B>R, B>Q, R>Q, 5
//   threat_minor   N>B, B>N, 2
//   hanging_piece  enemy N, B, R, Q attacked and undefended, 4
//   hanging_pawn   enemy pawns attacked and undefended, 1
//   threat_king    enemy P, N, B, R only the king attacks, undefended, 4
//   threat_push    enemy N, B, R, Q a safe push would attack, 4
//
// 48 parameters, each block a group of its own in tools/tuner_groups.hpp.
// Widths from the engine's own arrays, as above.
constexpr size_t THREAT_PAWN_COUNT =
    sizeof(threat_pawn_mg) / sizeof(threat_pawn_mg[0]);
constexpr size_t THREAT_PIECE_COUNT =
    sizeof(threat_piece_mg) / sizeof(threat_piece_mg[0]);
constexpr size_t THREAT_MINOR_COUNT =
    sizeof(threat_minor_mg) / sizeof(threat_minor_mg[0]);
constexpr size_t HANGING_PIECE_COUNT =
    sizeof(hanging_piece_mg) / sizeof(hanging_piece_mg[0]);
constexpr size_t HANGING_PAWN_COUNT =
    sizeof(hanging_pawn_mg) / sizeof(hanging_pawn_mg[0]);
constexpr size_t THREAT_KING_COUNT =
    sizeof(threat_king_mg) / sizeof(threat_king_mg[0]);
constexpr size_t THREAT_PUSH_COUNT =
    sizeof(threat_push_mg) / sizeof(threat_push_mg[0]);

// S122's king safety family (DEC-344), appended after S101's for the same
// reason. Four linear arrays in king safety's pair and one curve, each a
// middlegame and an endgame half (src/evaluation.hpp defines the counts):
//
//   ks_checks     safe checks on empty targets by N, B, R, Q, 4
//   ks_weak       weak zone squares, 1
//   ks_defenders  zone squares own knights and bishops attack, 1
//   ks_storm      the closest enemy pawn per file by distance, free or
//                 blocked, 7
//   ks_curve      the curve's inputs, the constant first, 12: not a linear
//                 term. Its parameters are a nonlinear group's
//                 (tools/tuner_trace.hpp, engine_model()) and no trace
//                 feature reaches them.
//
// 50 parameters, each block a group of its own in tools/tuner_groups.hpp.
// Widths from the engine's own arrays, as above.
constexpr size_t KS_CHECKS_COUNT =
    sizeof(ks_checks_mg) / sizeof(ks_checks_mg[0]);
constexpr size_t KS_WEAK_COUNT = sizeof(ks_weak_mg) / sizeof(ks_weak_mg[0]);
constexpr size_t KS_DEFENDERS_COUNT =
    sizeof(ks_defenders_mg) / sizeof(ks_defenders_mg[0]);
constexpr size_t KS_STORM_COUNT = sizeof(ks_storm_mg) / sizeof(ks_storm_mg[0]);
constexpr size_t KS_CURVE_COUNT = sizeof(ks_curve_mg) / sizeof(ks_curve_mg[0]);

static_assert(KS_CURVE_COUNT == static_cast<size_t>(KS_CURVE_INPUTS) &&
                  KS_STORM_COUNT == static_cast<size_t>(KST_CELL_COUNT),
              "S122's arrays are the engine's inputs and cells");

// S124's endgame family (DEC-350), appended after S122's for the same reason
// (src/evaluation.hpp defines the counts, the cells and the factor):
//
//   mopup          the side with men's centre, kings and corner counts in
//                  mop-up's domain, a middlegame and an endgame half each, 3:
//                  a linear term of stage one's positional pair.
//   endgame_scale  the factor f_c of each of the thirteen cells, one half
//                  each, as a piece value is: not a linear term. Each
//                  multiplies E1, a sum of other parameters' terms, so no
//                  trace feature reaches it and tools/tuner_trace.hpp carries
//                  the product -- picked by E1's sign, differentiated by the
//                  chain rule into material and the positional endgame
//                  weights, boxed to [0, ENDGAME_SCALE_ONE] after each step.
//
// 19 parameters, each block a group of its own in tools/tuner_groups.hpp.
// Widths from the engine's own arrays, as above.
constexpr size_t MOPUP_COUNT = sizeof(mopup_mg) / sizeof(mopup_mg[0]);
constexpr size_t ENDGAME_SCALE_COUNT =
    sizeof(endgame_scale) / sizeof(endgame_scale[0]);

static_assert(MOPUP_COUNT == static_cast<size_t>(MOPUP_FEATURE_COUNT) &&
                  ENDGAME_SCALE_COUNT ==
                      static_cast<size_t>(ENDGAME_CELL_COUNT),
              "S124's arrays are the engine's counts and cells");

// S102's outposts and space (DEC-351), appended after S124's for the same
// reason (src/evaluation.hpp defines the counts), both linear terms of stage
// one's positional pair, a middlegame and an endgame half each:
//
//   outpost  knights on an outpost by own rank 4 (d and e), 5, 6, 7 and 8;
//            the no-exchange knights; knights on a hole; the flank's knights;
//            bishops on an outpost; knights one move from an open outpost, 9
//   space    the count, the count times open files, the count times own
//            knights to queens, 3
//
// 24 parameters, each family a group of its own in tools/tuner_groups.hpp and
// each of DEC-351's nine parts a term of its group. Widths from the engine's
// own arrays, as above.
constexpr size_t OUTPOST_COUNT = sizeof(outpost_mg) / sizeof(outpost_mg[0]);
constexpr size_t SPACE_COUNT = sizeof(space_mg) / sizeof(space_mg[0]);

static_assert(OUTPOST_COUNT == static_cast<size_t>(OUTPOST_FEATURE_COUNT) &&
                  SPACE_COUNT == static_cast<size_t>(SPACE_FEATURE_COUNT),
              "S102's arrays are the engine's counts");

constexpr size_t MG_BASE = MATERIAL_COUNT;
constexpr size_t EG_BASE = MATERIAL_COUNT + SQUARE_COUNT;
constexpr size_t MOB_MG_BASE = EG_BASE + SQUARE_COUNT;
constexpr size_t MOB_EG_BASE = MOB_MG_BASE + MOBILITY_COUNT;
constexpr size_t KS_MG_BASE = MOB_EG_BASE + MOBILITY_COUNT;
constexpr size_t KS_EG_BASE = KS_MG_BASE + KING_SAFETY_COUNT;
constexpr size_t PP_MG_BASE = KS_EG_BASE + KING_SAFETY_COUNT;
constexpr size_t PP_EG_BASE = PP_MG_BASE + PASSED_PAWN_COUNT;
constexpr size_t PS_MG_BASE = PP_EG_BASE + PASSED_PAWN_COUNT;
constexpr size_t PS_EG_BASE = PS_MG_BASE + PAWN_STRUCTURE_COUNT;
constexpr size_t PL_MG_BASE = PS_EG_BASE + PAWN_STRUCTURE_COUNT;
constexpr size_t PL_EG_BASE = PL_MG_BASE + PIECE_PLACEMENT_COUNT;
constexpr size_t TEMPO_MG_BASE = PL_EG_BASE + PIECE_PLACEMENT_COUNT;
constexpr size_t TEMPO_EG_BASE = TEMPO_MG_BASE + TEMPO_COUNT;
constexpr size_t PF_MG_BASE = TEMPO_EG_BASE + TEMPO_COUNT;
constexpr size_t PF_EG_BASE = PF_MG_BASE + PASSED_FREE_COUNT;
constexpr size_t PSF_MG_BASE = PF_EG_BASE + PASSED_FREE_COUNT;
constexpr size_t PSF_EG_BASE = PSF_MG_BASE + PASSED_SAFE_COUNT;
constexpr size_t PKO_MG_BASE = PSF_EG_BASE + PASSED_SAFE_COUNT;
constexpr size_t PKO_EG_BASE = PKO_MG_BASE + PASSED_KING_COUNT;
constexpr size_t PKE_MG_BASE = PKO_EG_BASE + PASSED_KING_COUNT;
constexpr size_t PKE_EG_BASE = PKE_MG_BASE + PASSED_KING_COUNT;
constexpr size_t CP_MG_BASE = PKE_EG_BASE + PASSED_KING_COUNT;
constexpr size_t CP_EG_BASE = CP_MG_BASE + CANDIDATE_PASSER_COUNT;
constexpr size_t IB_MG_BASE = CP_EG_BASE + CANDIDATE_PASSER_COUNT;
constexpr size_t IB_EG_BASE = IB_MG_BASE + ISOLATED_BACKWARD_COUNT;
constexpr size_t ISF_MG_BASE = IB_EG_BASE + ISOLATED_BACKWARD_COUNT;
constexpr size_t ISF_EG_BASE = ISF_MG_BASE + ISOLATED_FILE_COUNT;
constexpr size_t DBF_MG_BASE = ISF_EG_BASE + ISOLATED_FILE_COUNT;
constexpr size_t DBF_EG_BASE = DBF_MG_BASE + DOUBLED_FILE_COUNT;
constexpr size_t BKR_MG_BASE = DBF_EG_BASE + DOUBLED_FILE_COUNT;
constexpr size_t BKR_EG_BASE = BKR_MG_BASE + BACKWARD_RANK_COUNT;
constexpr size_t PHX_MG_BASE = BKR_EG_BASE + BACKWARD_RANK_COUNT;
constexpr size_t PHX_EG_BASE = PHX_MG_BASE + PHALANX_COUNT;
constexpr size_t SUP_MG_BASE = PHX_EG_BASE + PHALANX_COUNT;
constexpr size_t SUP_EG_BASE = SUP_MG_BASE + SUPPORTED_COUNT;
constexpr size_t WKU_MG_BASE = SUP_EG_BASE + SUPPORTED_COUNT;
constexpr size_t WKU_EG_BASE = WKU_MG_BASE + WEAK_UNOPPOSED_COUNT;
constexpr size_t TPW_MG_BASE = WKU_EG_BASE + WEAK_UNOPPOSED_COUNT;
constexpr size_t TPW_EG_BASE = TPW_MG_BASE + THREAT_PAWN_COUNT;
constexpr size_t TPC_MG_BASE = TPW_EG_BASE + THREAT_PAWN_COUNT;
constexpr size_t TPC_EG_BASE = TPC_MG_BASE + THREAT_PIECE_COUNT;
constexpr size_t TMN_MG_BASE = TPC_EG_BASE + THREAT_PIECE_COUNT;
constexpr size_t TMN_EG_BASE = TMN_MG_BASE + THREAT_MINOR_COUNT;
constexpr size_t HGP_MG_BASE = TMN_EG_BASE + THREAT_MINOR_COUNT;
constexpr size_t HGP_EG_BASE = HGP_MG_BASE + HANGING_PIECE_COUNT;
constexpr size_t HGW_MG_BASE = HGP_EG_BASE + HANGING_PIECE_COUNT;
constexpr size_t HGW_EG_BASE = HGW_MG_BASE + HANGING_PAWN_COUNT;
constexpr size_t TKG_MG_BASE = HGW_EG_BASE + HANGING_PAWN_COUNT;
constexpr size_t TKG_EG_BASE = TKG_MG_BASE + THREAT_KING_COUNT;
constexpr size_t TPU_MG_BASE = TKG_EG_BASE + THREAT_KING_COUNT;
constexpr size_t TPU_EG_BASE = TPU_MG_BASE + THREAT_PUSH_COUNT;
constexpr size_t KSK_MG_BASE = TPU_EG_BASE + THREAT_PUSH_COUNT;
constexpr size_t KSK_EG_BASE = KSK_MG_BASE + KS_CHECKS_COUNT;
constexpr size_t KSW_MG_BASE = KSK_EG_BASE + KS_CHECKS_COUNT;
constexpr size_t KSW_EG_BASE = KSW_MG_BASE + KS_WEAK_COUNT;
constexpr size_t KSD_MG_BASE = KSW_EG_BASE + KS_WEAK_COUNT;
constexpr size_t KSD_EG_BASE = KSD_MG_BASE + KS_DEFENDERS_COUNT;
constexpr size_t KSS_MG_BASE = KSD_EG_BASE + KS_DEFENDERS_COUNT;
constexpr size_t KSS_EG_BASE = KSS_MG_BASE + KS_STORM_COUNT;
constexpr size_t KSC_MG_BASE = KSS_EG_BASE + KS_STORM_COUNT;
constexpr size_t KSC_EG_BASE = KSC_MG_BASE + KS_CURVE_COUNT;
constexpr size_t MOP_MG_BASE = KSC_EG_BASE + KS_CURVE_COUNT;
constexpr size_t MOP_EG_BASE = MOP_MG_BASE + MOPUP_COUNT;
constexpr size_t EGS_BASE = MOP_EG_BASE + MOPUP_COUNT;
constexpr size_t OUT_MG_BASE = EGS_BASE + ENDGAME_SCALE_COUNT;
constexpr size_t OUT_EG_BASE = OUT_MG_BASE + OUTPOST_COUNT;
constexpr size_t SPC_MG_BASE = OUT_EG_BASE + OUTPOST_COUNT;
constexpr size_t SPC_EG_BASE = SPC_MG_BASE + SPACE_COUNT;

// Where each block ends, so that no group has to run to PARAM_COUNT: every
// `--only` group in tools/tuner_groups.hpp ends at its own block's end, and
// tests/test_tuner_groups.cpp holds each to exactly its block.
constexpr size_t TEMPO_END = TEMPO_EG_BASE + TEMPO_COUNT;
constexpr size_t PASSER_ADVANCE_END = PSF_EG_BASE + PASSED_SAFE_COUNT;
constexpr size_t PASSER_KINGS_END = PKE_EG_BASE + PASSED_KING_COUNT;
constexpr size_t CANDIDATE_PASSER_END = CP_EG_BASE + CANDIDATE_PASSER_COUNT;
constexpr size_t ISOLATED_BACKWARD_END = IB_EG_BASE + ISOLATED_BACKWARD_COUNT;
constexpr size_t ISOLATED_FILE_END = ISF_EG_BASE + ISOLATED_FILE_COUNT;
constexpr size_t DOUBLED_FILE_END = DBF_EG_BASE + DOUBLED_FILE_COUNT;
constexpr size_t BACKWARD_RANK_END = BKR_EG_BASE + BACKWARD_RANK_COUNT;
constexpr size_t PHALANX_END = PHX_EG_BASE + PHALANX_COUNT;
constexpr size_t SUPPORTED_END = SUP_EG_BASE + SUPPORTED_COUNT;
constexpr size_t WEAK_UNOPPOSED_END = WKU_EG_BASE + WEAK_UNOPPOSED_COUNT;
constexpr size_t THREAT_PAWN_END = TPW_EG_BASE + THREAT_PAWN_COUNT;
constexpr size_t THREAT_PIECE_END = TPC_EG_BASE + THREAT_PIECE_COUNT;
constexpr size_t THREAT_MINOR_END = TMN_EG_BASE + THREAT_MINOR_COUNT;
constexpr size_t HANGING_PIECE_END = HGP_EG_BASE + HANGING_PIECE_COUNT;
constexpr size_t HANGING_PAWN_END = HGW_EG_BASE + HANGING_PAWN_COUNT;
constexpr size_t THREAT_KING_END = TKG_EG_BASE + THREAT_KING_COUNT;
constexpr size_t THREAT_PUSH_END = TPU_EG_BASE + THREAT_PUSH_COUNT;
constexpr size_t KS_CHECKS_END = KSK_EG_BASE + KS_CHECKS_COUNT;
constexpr size_t KS_WEAK_END = KSW_EG_BASE + KS_WEAK_COUNT;
constexpr size_t KS_DEFENDERS_END = KSD_EG_BASE + KS_DEFENDERS_COUNT;
constexpr size_t KS_STORM_END = KSS_EG_BASE + KS_STORM_COUNT;
constexpr size_t KS_CURVE_END = KSC_EG_BASE + KS_CURVE_COUNT;
constexpr size_t MOPUP_END = MOP_EG_BASE + MOPUP_COUNT;
constexpr size_t ENDGAME_SCALE_END = EGS_BASE + ENDGAME_SCALE_COUNT;
constexpr size_t OUTPOST_END = OUT_EG_BASE + OUTPOST_COUNT;
constexpr size_t SPACE_END = SPC_EG_BASE + SPACE_COUNT;

constexpr size_t PARAM_COUNT =
    MATERIAL_COUNT + 2 * SQUARE_COUNT + 2 * MOBILITY_COUNT +
    2 * KING_SAFETY_COUNT + 2 * PASSED_PAWN_COUNT + 2 * PAWN_STRUCTURE_COUNT +
    2 * PIECE_PLACEMENT_COUNT + 2 * TEMPO_COUNT + 2 * PASSED_FREE_COUNT +
    2 * PASSED_SAFE_COUNT + 4 * PASSED_KING_COUNT + 2 * CANDIDATE_PASSER_COUNT +
    2 * ISOLATED_BACKWARD_COUNT + 2 * ISOLATED_FILE_COUNT +
    2 * DOUBLED_FILE_COUNT + 2 * BACKWARD_RANK_COUNT + 2 * PHALANX_COUNT +
    2 * SUPPORTED_COUNT + 2 * WEAK_UNOPPOSED_COUNT + 2 * THREAT_PAWN_COUNT +
    2 * THREAT_PIECE_COUNT + 2 * THREAT_MINOR_COUNT + 2 * HANGING_PIECE_COUNT +
    2 * HANGING_PAWN_COUNT + 2 * THREAT_KING_COUNT + 2 * THREAT_PUSH_COUNT +
    2 * KS_CHECKS_COUNT + 2 * KS_WEAK_COUNT + 2 * KS_DEFENDERS_COUNT +
    2 * KS_STORM_COUNT + 2 * KS_CURVE_COUNT + 2 * MOPUP_COUNT +
    ENDGAME_SCALE_COUNT + 2 * OUTPOST_COUNT + 2 * SPACE_COUNT;

static_assert(SPACE_END == PARAM_COUNT,
              "a block was appended after S102's space: give it an end "
              "constant and a group of its own");


// The constants the engine currently ships, as the parameter vector. This is
// the tuner's starting point, so a fit that finds nothing reports the error of
// the hand-written numbers rather than the error of noise.
inline void starting_params(double* params)
{
  for (size_t i = 0; i < MATERIAL_COUNT; ++i) {
    params[i] = piece_value[i];
  }

  for (size_t type = 0; type < 6; ++type) {
    for (size_t square = 0; square < 64; ++square) {
      params[MG_BASE + type * 64 + square] = psqt_mg[type][square];
      params[EG_BASE + type * 64 + square] = psqt_eg[type][square];
    }
  }

  const int* const mobility_mg[4] = {mobility_knight_mg, mobility_bishop_mg,
                                     mobility_rook_mg, mobility_queen_mg};
  const int* const mobility_eg[4] = {mobility_knight_eg, mobility_bishop_eg,
                                     mobility_rook_eg, mobility_queen_eg};

  for (int type = 0; type < 4; ++type) {
    for (int c = 0; c < MOBILITY_WIDTH[type]; ++c) {
      const size_t cell = static_cast<size_t>(MOBILITY_OFFSET[type] + c);
      params[MOB_MG_BASE + cell] = mobility_mg[type][c];
      params[MOB_EG_BASE + cell] = mobility_eg[type][c];
    }
  }

  for (size_t t = 0; t < KING_SAFETY_COUNT; ++t) {
    params[KS_MG_BASE + t] = king_safety_mg[t];
    params[KS_EG_BASE + t] = king_safety_eg[t];
  }

  for (size_t t = 0; t < PASSED_PAWN_COUNT; ++t) {
    params[PP_MG_BASE + t] = passed_pawn_mg[t];
    params[PP_EG_BASE + t] = passed_pawn_eg[t];
  }

  for (size_t t = 0; t < PAWN_STRUCTURE_COUNT; ++t) {
    params[PS_MG_BASE + t] = pawn_structure_mg[t];
    params[PS_EG_BASE + t] = pawn_structure_eg[t];
  }

  for (size_t t = 0; t < PIECE_PLACEMENT_COUNT; ++t) {
    params[PL_MG_BASE + t] = piece_placement_mg[t];
    params[PL_EG_BASE + t] = piece_placement_eg[t];
  }

  // No loop: TEMPO_COUNT is 1 and writing it as one would suggest there is a
  // vector here to index, which is exactly the thing this term does not have.
  params[TEMPO_MG_BASE] = tempo_mg;
  params[TEMPO_EG_BASE] = tempo_eg;

  for (size_t r = 0; r < PASSED_FREE_COUNT; ++r) {
    params[PF_MG_BASE + r] = passed_free_mg[r];
    params[PF_EG_BASE + r] = passed_free_eg[r];
    params[PSF_MG_BASE + r] = passed_safe_mg[r];
    params[PSF_EG_BASE + r] = passed_safe_eg[r];
  }

  for (size_t r = 0; r < PASSED_KING_COUNT; ++r) {
    params[PKO_MG_BASE + r] = passed_king_own_mg[r];
    params[PKO_EG_BASE + r] = passed_king_own_eg[r];
    params[PKE_MG_BASE + r] = passed_king_enemy_mg[r];
    params[PKE_EG_BASE + r] = passed_king_enemy_eg[r];
  }

  for (size_t r = 0; r < CANDIDATE_PASSER_COUNT; ++r) {
    params[CP_MG_BASE + r] = candidate_passer_mg[r];
    params[CP_EG_BASE + r] = candidate_passer_eg[r];
  }

  // S125's family, block by block.
  const auto block = [params](size_t mg_base, size_t eg_base, size_t width,
                              const int* mg, const int* eg) {
    for (size_t i = 0; i < width; ++i) {
      params[mg_base + i] = mg[i];
      params[eg_base + i] = eg[i];
    }
  };

  block(IB_MG_BASE, IB_EG_BASE, ISOLATED_BACKWARD_COUNT, isolated_backward_mg,
        isolated_backward_eg);
  block(ISF_MG_BASE, ISF_EG_BASE, ISOLATED_FILE_COUNT, isolated_file_mg,
        isolated_file_eg);
  block(DBF_MG_BASE, DBF_EG_BASE, DOUBLED_FILE_COUNT, doubled_file_mg,
        doubled_file_eg);
  block(BKR_MG_BASE, BKR_EG_BASE, BACKWARD_RANK_COUNT, backward_rank_mg,
        backward_rank_eg);
  block(PHX_MG_BASE, PHX_EG_BASE, PHALANX_COUNT, phalanx_mg, phalanx_eg);
  block(SUP_MG_BASE, SUP_EG_BASE, SUPPORTED_COUNT, supported_mg, supported_eg);
  block(WKU_MG_BASE, WKU_EG_BASE, WEAK_UNOPPOSED_COUNT, weak_unopposed_mg,
        weak_unopposed_eg);

  // S101's family, the same way.
  block(TPW_MG_BASE, TPW_EG_BASE, THREAT_PAWN_COUNT, threat_pawn_mg,
        threat_pawn_eg);
  block(TPC_MG_BASE, TPC_EG_BASE, THREAT_PIECE_COUNT, threat_piece_mg,
        threat_piece_eg);
  block(TMN_MG_BASE, TMN_EG_BASE, THREAT_MINOR_COUNT, threat_minor_mg,
        threat_minor_eg);
  block(HGP_MG_BASE, HGP_EG_BASE, HANGING_PIECE_COUNT, hanging_piece_mg,
        hanging_piece_eg);
  block(HGW_MG_BASE, HGW_EG_BASE, HANGING_PAWN_COUNT, hanging_pawn_mg,
        hanging_pawn_eg);
  block(TKG_MG_BASE, TKG_EG_BASE, THREAT_KING_COUNT, threat_king_mg,
        threat_king_eg);
  block(TPU_MG_BASE, TPU_EG_BASE, THREAT_PUSH_COUNT, threat_push_mg,
        threat_push_eg);

  // S122's family, the same way, the curve's seed included.
  block(KSK_MG_BASE, KSK_EG_BASE, KS_CHECKS_COUNT, ks_checks_mg, ks_checks_eg);
  block(KSW_MG_BASE, KSW_EG_BASE, KS_WEAK_COUNT, ks_weak_mg, ks_weak_eg);
  block(KSD_MG_BASE, KSD_EG_BASE, KS_DEFENDERS_COUNT, ks_defenders_mg,
        ks_defenders_eg);
  block(KSS_MG_BASE, KSS_EG_BASE, KS_STORM_COUNT, ks_storm_mg, ks_storm_eg);
  block(KSC_MG_BASE, KSC_EG_BASE, KS_CURVE_COUNT, ks_curve_mg, ks_curve_eg);

  // S124's family: mop-up's pairs, and each cell's factor, its one half.
  block(MOP_MG_BASE, MOP_EG_BASE, MOPUP_COUNT, mopup_mg, mopup_eg);

  for (size_t c = 0; c < ENDGAME_SCALE_COUNT; ++c) {
    params[EGS_BASE + c] = endgame_scale[c];
  }

  // S102's two families, the same way.
  block(OUT_MG_BASE, OUT_EG_BASE, OUTPOST_COUNT, outpost_mg, outpost_eg);
  block(SPC_MG_BASE, SPC_EG_BASE, SPACE_COUNT, space_mg, space_eg);
}
}  // namespace tuner_layout
