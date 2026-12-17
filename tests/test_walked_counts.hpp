#pragma once
// The evaluation's counts walked by hand from a FEN's placement -- mobility,
// king safety, passed pawns, pawn structure, piece placement, since S123 the
// passed pawn family, since S125 the pawn structure family, since S101 the
// threat family, since S122 the king safety family, since S124 the endgame
// family's cells and mop-up and since S102 the outposts and space -- a second
// implementation the engine's own counts are checked against. S276.
//
// These walks are the feature half of tools/eval_model.hpp, the hand-written
// mirror of evaluate() the tuner fitted from S028 to S262 and
// tools/feature_audit and tools/truncation_scan read until S276. S276 deleted
// the mirror -- its sum, its phase, its piece list and its loader -- because
// both tools read the engine's own trace now (tools/tuner_trace.hpp), and
// moved these here unchanged but for the namespace and the comments that named
// the deleted parts. They stay because they are the one implementation of each
// count that shares no code with the engine: the trace records the engine's
// counts and the engine's accessors are the same code collecting, so without
// these tests/test_eval_model.cpp could hold the engine only to itself and to
// hand-worked placements, and tests/test_eval_trace.cpp would have nothing to
// hold mobility to. They are not a model of evaluate(): nothing here weighs,
// tapers or sums a score.
//
// The definitions they are written from are src/evaluation.hpp's, stated
// there so that the two implementations mean the same thing. Squares here are
// true board squares, index 0 = a8 to index 63 = h1, the order a FEN is
// written in.
#include <cstddef>
#include <string>
#include "evaluation.hpp"
#include "tuner_layout.hpp"

namespace walked_counts
{

// The widths, from tools/tuner_layout.hpp, which takes each from the engine's
// own weight array or enum.
using tuner_layout::KING_SAFETY_COUNT;
using tuner_layout::PASSED_PAWN_COUNT;
using tuner_layout::PAWN_STRUCTURE_COUNT;
using tuner_layout::PIECE_PLACEMENT_COUNT;

// What the three counts are, in the order the weights are indexed. Named here
// because the engine names them only in that prose, and an index nobody can
// read is an index a caller gets wrong.
enum pawn_structure_feature_t
{
  PS_ISOLATED,
  PS_DOUBLED,
  PS_BACKWARD
};

// What the seven counts are, in the order the weights are indexed. Named here
// because the engine names them only in the prose over those arrays, and an
// index nobody can read is an index a caller gets wrong. The last four are
// S135's.
enum piece_placement_feature_t
{
  PL_BISHOP_PAIR,
  PL_ROOK_OPEN,
  PL_ROOK_HALF_OPEN,
  PL_BAD_BISHOP,
  PL_BAD_BISHOP_RAMMED,
  PL_TRAPPED_MINOR,
  PL_TRAPPED_ROOK
};

static_assert(static_cast<size_t>(PL_TRAPPED_ROOK) + 1 == PIECE_PLACEMENT_COUNT,
              "the engine's piece placement arrays changed width: name the "
              "features here again");


inline int piece_from_char(char c, bool* black)
{
  *black = (c >= 'a' && c <= 'z');

  switch (c) {
    case 'P':
    case 'p':
      return 0;
    case 'N':
    case 'n':
      return 1;
    case 'B':
    case 'b':
      return 2;
    case 'R':
    case 'r':
      return 3;
    case 'Q':
    case 'q':
      return 4;
    case 'K':
    case 'k':
      return 5;
    default:
      return -1;
  }
}


// Mobility, as S121's table reads it: per side, WHITE first, how many of the
// side's pieces have each count, the cell MOBILITY_OFFSET[type] + count for a
// piece of type knight, bishop, rook or queen (src/evaluation.hpp). A piece's
// count is the squares it attacks that do not hold one of its own side's
// pieces, less the squares an enemy pawn attacks, and a pinned piece keeps
// only its pin line. Walked ray by ray from the placement
// rather than read out of the engine's magic tables, deliberately: this file
// exists to disagree with the engine when the two stop computing the same
// thing, and a shared implementation cannot do that. The width is the engine's,
// and a count past its row is refused rather than written past it.
//
// S121's two shipped parts, walked from the descriptions src/evaluation.hpp
// states, each by its own rule here and none read from the engine's
// bitboards: P1 drops a square an enemy pawn attacks; P3 keeps, for a piece
// pinned to its own king, only the squares on the line through the king and
// the piece, the pin found by walking out from the king.
inline bool mobility_cells(const std::string& placement,
                           int out[2][MOBILITY_CELLS])
{
  int kind_at[64];
  bool white_at[64];

  for (int i = 0; i < 64; ++i) {
    kind_at[i] = -1;
  }

  int square = 0;
  for (const char c : placement) {
    if (c == '/') { continue; }

    if (c >= '1' && c <= '8') {
      square += c - '0';
      continue;
    }

    bool black = false;
    const int type = piece_from_char(c, &black);

    if (type < 0 || square > 63) { return false; }

    kind_at[square] = type;
    white_at[square] = !black;
    square++;
  }

  if (square != 64) { return false; }

  static const int knight_steps[8][2] = {{-2, -1}, {-2, 1}, {-1, -2}, {-1, 2},
                                         {1, -2},  {1, 2},  {2, -1},  {2, 1}};
  static const int bishop_rays[4][2] = {{-1, -1}, {-1, 1}, {1, -1}, {1, 1}};
  static const int rook_rays[4][2] = {{-1, 0}, {1, 0}, {0, -1}, {0, 1}};

  const auto inside = [](int r, int f) {
    return r >= 0 && r <= 7 && f >= 0 && f <= 7;
  };
  const auto holds = [&](int r, int f, int type, bool white) {
    return inside(r, f) && kind_at[r * 8 + f] == type &&
           white_at[r * 8 + f] == white;
  };

  // P3: each piece pinned to its own king, and the direction from that king
  // to it. Row 0 is rank 8, so White's pawns advance towards row 0.
  int pin_dr[64] = {};
  int pin_df[64] = {};
  bool is_pinned[64] = {};
  int king_r[2] = {-1, -1};
  int king_f[2] = {-1, -1};

  for (int s = 0; s < 64; ++s) {
    if (kind_at[s] == 5) {
      king_r[white_at[s] ? 0 : 1] = s / 8;
      king_f[white_at[s] ? 0 : 1] = s % 8;
    }
  }

  for (int side = 0; side < 2; ++side) {
    const bool white = (side == 0);
    if (king_r[side] < 0) { return false; }

    for (int d = 0; d < 8; ++d) {
      const int* step = (d < 4) ? rook_rays[d] : bishop_rays[d - 4];
      const int slider = (d < 4) ? 3 : 2;  // rook or bishop, and the queen
      int r = king_r[side] + step[0];
      int f = king_f[side] + step[1];
      int first = -1;

      while (inside(r, f)) {
        const int at = r * 8 + f;
        if (kind_at[at] >= 0) {
          if (first < 0) {
            if (white_at[at] != white) { break; }
            first = at;
          } else {
            if (white_at[at] != white &&
                (kind_at[at] == slider || kind_at[at] == 4)) {
              is_pinned[first] = true;
              pin_dr[first] = step[0];
              pin_df[first] = step[1];
            }
            break;
          }
        }
        r += step[0];
        f += step[1];
      }
    }
  }

  // Whether the piece on `from`, of side `white`, counts the square `to` it
  // attacks.
  const auto counted = [&](int from, int to, bool white) {
    const int r = to / 8;
    const int f = to % 8;
    const int side = white ? 0 : 1;

    if (is_pinned[from]) {
      // On the pin line when (to - king) is parallel to the pin direction.
      const int dr = r - king_r[side];
      const int df = f - king_f[side];
      if (dr * pin_df[from] - df * pin_dr[from] != 0) { return false; }
    }

    // An enemy pawn attacks `to` from the row behind it as the enemy
    // advances: a Black pawn from row r - 1, a White one from row r + 1.
    const int pr = white ? r - 1 : r + 1;
    if (holds(pr, f - 1, 0, !white) || holds(pr, f + 1, 0, !white)) {
      return false;
    }

    return !(kind_at[to] >= 0 && white_at[to] == white);
  };

  for (int side = 0; side < 2; ++side) {
    for (int i = 0; i < MOBILITY_CELLS; ++i) {
      out[side][i] = 0;
    }
  }

  for (int from = 0; from < 64; ++from) {
    const int type = kind_at[from];

    // Types 1..4 are knight, bishop, rook, queen. Pawns and kings contribute
    // nothing, exactly as evaluate_mobility() skips them.
    if (type < 1 || type > 4) { continue; }

    const bool white = white_at[from];
    const int rank = from / 8;
    const int file = from % 8;
    int targets = 0;

    if (type == 1) {
      for (const auto& step : knight_steps) {
        const int r = rank + step[0];
        const int f = file + step[1];

        if (r < 0 || r > 7 || f < 0 || f > 7) { continue; }

        const int to = r * 8 + f;
        if (counted(from, to, white)) { targets++; }
      }
    } else {
      const int (*rays)[2] = (type == 3) ? rook_rays : bishop_rays;
      const int ray_count = (type == 4) ? 8 : 4;

      for (int i = 0; i < ray_count; ++i) {
        // The queen walks both sets, so the second four come from the rook
        // table once the bishop's are exhausted.
        const int* step = (type == 4 && i >= 4) ? rook_rays[i - 4] : rays[i];

        int r = rank + step[0];
        int f = file + step[1];

        while (r >= 0 && r <= 7 && f >= 0 && f <= 7) {
          const int to = r * 8 + f;

          // The ray stops on the first piece, whoever's, and attacks it.
          if (counted(from, to, white)) { targets++; }
          if (kind_at[to] >= 0) { break; }

          r += step[0];
          f += step[1];
        }
      }
    }

    if (targets >= MOBILITY_WIDTH[type - 1]) { return false; }

    out[white ? 0 : 1][MOBILITY_OFFSET[type - 1] + targets]++;
  }

  return true;
}


// King safety counts per side, WHITE first, in king_safety_feature_t order.
// Each side's row is about its own king with the other side attacking.
//
// Walked by hand from the placement for the same reason mobility_features() is:
// this file has to be able to disagree with the engine, and code shared with it
// cannot.
//
// Per side rather than as a White-minus-Black difference, because a difference
// is not what a test can check: White gaining a count and Black gaining the
// same one cancels in it, and the engine's own counts are per side, so this is
// the form the two implementations are compared in -- tests/test_eval_model,
// "the walk counts what the engine counts".
//
// "Ahead" is toward the enemy, so a white king's shield sits on lower indices
// and a black king's on higher ones.
inline bool king_safety_features_by_colour(const std::string& placement,
                                           int out[2][KING_SAFETY_COUNT])
{
  int kind_at[64];
  bool white_at[64];

  for (int i = 0; i < 64; ++i) {
    kind_at[i] = -1;
  }

  int square = 0;
  for (const char c : placement) {
    if (c == '/') { continue; }

    if (c >= '1' && c <= '8') {
      square += c - '0';
      continue;
    }

    bool black = false;
    const int type = piece_from_char(c, &black);

    if (type < 0 || square > 63) { return false; }

    kind_at[square] = type;
    white_at[square] = !black;
    square++;
  }

  if (square != 64) { return false; }

  static const int knight_steps[8][2] = {{-2, -1}, {-2, 1}, {-1, -2}, {-1, 2},
                                         {1, -2},  {1, 2},  {2, -1},  {2, 1}};
  static const int bishop_rays[4][2] = {{-1, -1}, {-1, 1}, {1, -1}, {1, 1}};
  static const int rook_rays[4][2] = {{-1, 0}, {1, 0}, {0, -1}, {0, 1}};

  for (int side = 0; side < 2; ++side) {
    for (size_t i = 0; i < KING_SAFETY_COUNT; ++i) {
      out[side][i] = 0;
    }
  }

  for (int side = 0; side < 2; ++side) {
    const bool white = (side == 0);
    int king = -1;

    for (int sq = 0; sq < 64 && king < 0; ++sq) {
      if (kind_at[sq] == 5 && white_at[sq] == white) { king = sq; }
    }

    // The tuning corpus is real self-play and always has both kings, but
    // nothing on the way in enforces that, and a missing king would otherwise
    // index a zone that was never built.
    if (king < 0) { continue; }

    const int king_rank = king / 8;
    const int king_file = king % 8;

    bool zone[64] = {false};

    for (int dr = -1; dr <= 1; ++dr) {
      for (int df = -1; df <= 1; ++df) {
        const int r = king_rank + dr;
        const int f = king_file + df;

        if (r < 0 || r > 7 || f < 0 || f > 7) { continue; }

        zone[r * 8 + f] = true;
      }
    }

    int feature[KING_SAFETY_COUNT] = {0};

    for (int from = 0; from < 64; ++from) {
      const int type = kind_at[from];

      // Types 1..4 are knight, bishop, rook, queen, and only the enemy's count
      // as attackers. Pawns and the kings themselves are not part of the term.
      if (type < 1 || type > 4) { continue; }
      if (white_at[from] == white) { continue; }

      const int rank = from / 8;
      const int file = from % 8;
      int hits = 0;

      if (type == 1) {
        for (const auto& step : knight_steps) {
          const int r = rank + step[0];
          const int f = file + step[1];

          if (r < 0 || r > 7 || f < 0 || f > 7) { continue; }

          if (zone[r * 8 + f]) { hits++; }
        }
      } else {
        const int (*rays)[2] = (type == 3) ? rook_rays : bishop_rays;
        const int ray_count = (type == 4) ? 8 : 4;

        for (int i = 0; i < ray_count; ++i) {
          // The queen walks both sets, so the second four come from the rook
          // table once the bishop's are exhausted.
          const int* step = (type == 4 && i >= 4) ? rook_rays[i - 4] : rays[i];

          int r = rank + step[0];
          int f = file + step[1];

          while (r >= 0 && r <= 7 && f >= 0 && f <= 7) {
            const int to = r * 8 + f;

            if (zone[to]) { hits++; }

            // The blocker is attacked whatever colour it is, and the defending
            // king is a blocker like any other: a rook bearing down on it still
            // counts the square it stands on.
            if (kind_at[to] >= 0) { break; }

            r += step[0];
            f += step[1];
          }
        }
      }

      if (hits > 0) {
        feature[type - 1]++;
        feature[KS_ZONE_ATTACKS] += hits;
      }
    }

    const int ahead = white ? -1 : 1;

    for (int df = -1; df <= 1; ++df) {
      const int f = king_file + df;

      if (f < 0 || f > 7) { continue; }

      for (int distance = 1; distance <= 2; ++distance) {
        const int r = king_rank + ahead * distance;

        if (r < 0 || r > 7) { continue; }

        const int sq = r * 8 + f;

        if (kind_at[sq] == 0 && white_at[sq] == white) {
          feature[(distance == 1) ? KS_SHIELD_NEAR : KS_SHIELD_FAR]++;
        }
      }

      bool own_pawn = false;
      bool enemy_pawn = false;

      for (int r = 0; r < 8; ++r) {
        if (kind_at[r * 8 + f] != 0) { continue; }

        if (white_at[r * 8 + f] == white) {
          own_pawn = true;
        } else {
          enemy_pawn = true;
        }
      }

      if (!own_pawn && !enemy_pawn) { feature[KS_OPEN_FILE]++; }
      if (!own_pawn && enemy_pawn) { feature[KS_HALF_OPEN_FILE]++; }
    }

    for (size_t i = 0; i < KING_SAFETY_COUNT; ++i) {
      out[side][i] = feature[i];
    }
  }

  return true;
}


// Passed pawn counts, White minus Black, one per advancement bucket. A pawn is
// passed when no enemy pawn stands strictly ahead of it on its own file or on
// either neighbouring file; "ahead" is toward the enemy, so for White a lower
// index and for Black a higher one, and an enemy pawn level with the pawn or
// behind it does not block. Own pawns never block, so both halves of a doubled
// pair can be passed at once. A pawn on its own seventh rank is counted in no
// bucket: the piece-square table prices it alone since S134.
//
// Walked by hand from the placement for the same reason mobility_features() is:
// this file has to be able to disagree with the engine, and code shared with it
// cannot.
//
// In this indexing a white pawn's home rank is 6 and a black pawn's is 1, which
// is why the two colours count their buckets in opposite directions.
inline bool passed_pawn_features(const std::string& placement,
                                 int out[PASSED_PAWN_COUNT])
{
  int kind_at[64];
  bool white_at[64];

  for (int i = 0; i < 64; ++i) {
    kind_at[i] = -1;
  }

  int square = 0;
  for (const char c : placement) {
    if (c == '/') { continue; }

    if (c >= '1' && c <= '8') {
      square += c - '0';
      continue;
    }

    bool black = false;
    const int type = piece_from_char(c, &black);

    if (type < 0 || square > 63) { return false; }

    kind_at[square] = type;
    white_at[square] = !black;
    square++;
  }

  if (square != 64) { return false; }

  for (size_t i = 0; i < PASSED_PAWN_COUNT; ++i) {
    out[i] = 0;
  }

  for (int from = 0; from < 64; ++from) {
    if (kind_at[from] != 0) { continue; }

    const bool white = white_at[from];
    const int rank = from / 8;
    const int file = from % 8;

    // A pawn on a back rank is not a position the engine can reach, and it
    // would index outside the buckets. Refusing the placement is louder
    // than clamping it and the caller already reports a refusal.
    if (rank == 0 || rank == 7) { return false; }

    const int ahead = white ? -1 : 1;
    bool blocked = false;

    for (int df = -1; df <= 1 && !blocked; ++df) {
      const int f = file + df;

      if (f < 0 || f > 7) { continue; }

      for (int r = rank + ahead; r >= 0 && r <= 7; r += ahead) {
        const int sq = r * 8 + f;

        if (kind_at[sq] == 0 && white_at[sq] != white) {
          blocked = true;
          break;
        }
      }
    }

    if (blocked) { continue; }

    // Its own seventh: row 1 for White, row 6 for Black. A passer by
    // definition, folded into the table at S134, so it counts nowhere here --
    // and left in, it would index a sixth bucket that no longer exists.
    if (rank == (white ? 1 : 6)) { continue; }

    const int bucket = white ? (6 - rank) : (rank - 1);

    out[bucket] += white ? 1 : -1;
  }

  return true;
}


// Pawn structure counts, White minus Black, in isolated, doubled, backward
// order. Each is about a side's own pawns. Doubled overlaps the other two, and
// isolated and backward exclude each other (DEC-331 (3)).
//
// The definitions are src/evaluation.hpp's, stated there because this file is
// written from that comment and the two have to mean the same thing:
//
//   isolated  no own pawn anywhere on either neighbouring file, rank ignored.
//   doubled   another own pawn ahead on the same file, so a file with n own
//             pawns contributes n - 1.
//   backward  not isolated, no own pawn on either neighbouring file at or
//             behind its own rank, the pawn's own rank counting as behind, and
//             the square directly ahead attacked by an enemy pawn. Whether that
//             square is occupied is not asked.
//
// Walked by hand from the placement for the same reason mobility_features() is:
// this file has to be able to disagree with the engine, and code shared with it
// cannot.
//
// "Ahead" is toward the enemy, so a lower index for White and a higher one for
// Black, and "behind" is the opposite -- which is why the two colours compare
// ranks in opposite directions.
inline bool pawn_structure_features(const std::string& placement,
                                    int out[PAWN_STRUCTURE_COUNT])
{
  int kind_at[64];
  bool white_at[64];

  for (int i = 0; i < 64; ++i) {
    kind_at[i] = -1;
  }

  int square = 0;
  for (const char c : placement) {
    if (c == '/') { continue; }

    if (c >= '1' && c <= '8') {
      square += c - '0';
      continue;
    }

    bool black = false;
    const int type = piece_from_char(c, &black);

    if (type < 0 || square > 63) { return false; }

    kind_at[square] = type;
    white_at[square] = !black;
    square++;
  }

  if (square != 64) { return false; }

  for (size_t i = 0; i < PAWN_STRUCTURE_COUNT; ++i) {
    out[i] = 0;
  }

  for (int from = 0; from < 64; ++from) {
    if (kind_at[from] != 0) { continue; }

    const bool white = white_at[from];
    const int rank = from / 8;
    const int file = from % 8;
    const int ahead = white ? -1 : 1;
    const int sign = white ? 1 : -1;

    // The two neighbouring files answer both the isolated question and the
    // first half of the backward one, so they are walked once.
    bool neighbour_anywhere = false;
    bool neighbour_at_or_behind = false;

    for (int df = -1; df <= 1; df += 2) {
      const int f = file + df;

      if (f < 0 || f > 7) { continue; }

      for (int r = 0; r < 8; ++r) {
        const int sq = r * 8 + f;

        if (kind_at[sq] != 0 || white_at[sq] != white) { continue; }

        neighbour_anywhere = true;

        if (white ? (r >= rank) : (r <= rank)) {
          neighbour_at_or_behind = true;
        }
      }
    }

    if (!neighbour_anywhere) { out[PS_ISOLATED] += sign; }

    for (int r = rank + ahead; r >= 0 && r <= 7; r += ahead) {
      const int sq = r * 8 + file;

      if (kind_at[sq] == 0 && white_at[sq] == white) {
        out[PS_DOUBLED] += sign;
        break;
      }
    }

    // Not isolated, so an own pawn stands on a neighbouring file, and all of
    // them are ahead.
    if (!neighbour_anywhere || neighbour_at_or_behind) { continue; }

    // An enemy pawn attacking the stop square stands one square further ahead
    // again, on a neighbouring file. Both bounds hold for any pawn a legal
    // position can have; they are here so a pawn on a back rank walks off the
    // board the way the engine's shifts do rather than reading past the array.
    const int stop = rank + ahead;
    const int attacker_rank = stop + ahead;

    if (stop < 0 || stop > 7 || attacker_rank < 0 || attacker_rank > 7) {
      continue;
    }

    for (int df = -1; df <= 1; df += 2) {
      const int f = file + df;

      if (f < 0 || f > 7) { continue; }

      const int sq = attacker_rank * 8 + f;

      if (kind_at[sq] == 0 && white_at[sq] != white) {
        out[PS_BACKWARD] += sign;
        break;
      }
    }
  }

  return true;
}


// Piece placement counts, White minus Black, in bishop pair, rook on an open
// file, rook on a half-open file, bad bishop, bad bishop rammed, trapped minor,
// trapped rook order. Each is about a side's own pieces.
//
// The definitions are src/evaluation.hpp's, stated there because this file is
// written from that comment and the two have to mean the same thing:
//
//   bishop_pair     1 when the side has two or more bishops, 0 otherwise. Not a
//                   count: three bishops off a promotion still score 1, and
//                   square colour is not asked about.
//   rook_open       own rooks standing on a file carrying no pawn of either
//                   colour. The rook's rank does not enter it, and a piece is
//                   not a pawn and does not close a file.
//   rook_half_open  own rooks standing on a file carrying no own pawn and at
//                   least one enemy pawn.
//
// The two rook features exclude each other. A file with an own pawn on it is
// neither open nor half-open, whatever the enemy has there. Rook on the
// seventh was a fourth until S134 folded it into the rook table (DEC-090).
//
// S135's four, walked here square by square from evaluation.hpp's statement
// of them, which has them in full: own pawns on each own bishop's colour,
// summed over the bishops; the same over the rammed own pawns, those with an
// enemy pawn directly ahead; own knights and bishops on one of the listed
// trap patterns, each once; own rooks in the corner beside their own king.
//
// Walked by hand from the placement for the same reason mobility_features() is:
// this file has to be able to disagree with the engine, and code shared with it
// cannot.
inline bool piece_placement_features(const std::string& placement,
                                     int out[PIECE_PLACEMENT_COUNT])
{
  int kind_at[64];
  bool white_at[64];

  for (int i = 0; i < 64; ++i) {
    kind_at[i] = -1;
  }

  int square = 0;
  for (const char c : placement) {
    if (c == '/') { continue; }

    if (c >= '1' && c <= '8') {
      square += c - '0';
      continue;
    }

    bool black = false;
    const int type = piece_from_char(c, &black);

    if (type < 0 || square > 63) { return false; }

    kind_at[square] = type;
    white_at[square] = !black;
    square++;
  }

  if (square != 64) { return false; }

  for (size_t i = 0; i < PIECE_PLACEMENT_COUNT; ++i) {
    out[i] = 0;
  }

  // Row 0 is White's, row 1 is Black's. Both rook file questions are about the
  // pawns on a file and nothing else on it, so the pawns are collected once.
  bool pawn_on[2][8] = {};

  for (int sq = 0; sq < 64; ++sq) {
    if (kind_at[sq] != 0) { continue; }

    pawn_on[white_at[sq] ? 0 : 1][sq % 8] = true;
  }

  int bishops[2] = {0, 0};

  for (int sq = 0; sq < 64; ++sq) {
    const int type = kind_at[sq];

    if (type < 0) { continue; }

    const int side = white_at[sq] ? 0 : 1;
    const int sign = white_at[sq] ? 1 : -1;

    if (type == 2) {
      bishops[side]++;
      continue;
    }

    if (type != 3) { continue; }

    const int file = sq % 8;
    const bool own = pawn_on[side][file];
    const bool enemy = pawn_on[1 - side][file];

    if (!own && !enemy) { out[PL_ROOK_OPEN] += sign; }
    if (!own && enemy) { out[PL_ROOK_HALF_OPEN] += sign; }
  }

  // The one feature that is not a count. Two bishops are a pair and so are
  // three, which is why this is a comparison and not an accumulation.
  out[PL_BISHOP_PAIR] =
      ((bishops[0] >= 2) ? 1 : 0) - ((bishops[1] >= 2) ? 1 : 0);

  // S135. A square's colour by its row and file, both counted from a8; only
  // whether two squares share one is asked.
  const auto colour_of = [](int sq) { return (sq / 8 + sq % 8) % 2; };

  // A square named the way evaluation.hpp names White's patterns, "h7", for
  // the side `side` -- for Black the rank is mirrored, rank r to 9 - r.
  const auto named = [](const char* name, int side) {
    const int file = name[0] - 'a';
    const int rank = (side == 0) ? (name[1] - '0') : (9 - (name[1] - '0'));

    return (8 - rank) * 8 + file;
  };

  const auto is = [&](int sq, int type, int side) {
    return kind_at[sq] == type && white_at[sq] == (side == 0);
  };

  for (int side = 0; side < 2; ++side) {
    const int sign = (side == 0) ? 1 : -1;

    // Bad bishop and its rammed share: every own bishop against every own pawn
    // of its colour, the rammed ones being those whose square ahead -- one rank
    // up the board for White, one down for Black -- holds an enemy pawn.
    for (int b = 0; b < 64; ++b) {
      if (!is(b, 2, side)) { continue; }

      for (int p = 0; p < 64; ++p) {
        if (!is(p, 0, side) || colour_of(p) != colour_of(b)) { continue; }

        out[PL_BAD_BISHOP] += sign;

        const int ahead = (side == 0) ? p - 8 : p + 8;

        if (ahead >= 0 && ahead < 64 && is(ahead, 0, 1 - side)) {
          out[PL_BAD_BISHOP_RAMMED] += sign;
        }
      }
    }

    // Trapped minors: White's patterns as evaluation.hpp lists them, a piece
    // type, its square, and the alternatives of enemy pawn squares any one of
    // which traps it. An alternative with no first square is no alternative.
    struct trap_t
    {
      int type;  // 1 knight, 2 bishop
      const char* where;
      const char* need[2][2];
    };

    static const trap_t traps[] = {
        {2, "h7", {{"f7", "g6"}, {nullptr, nullptr}}},
        {2, "a7", {{"c7", "b6"}, {nullptr, nullptr}}},
        {2, "h6", {{"g5", "f6"}, {nullptr, nullptr}}},
        {2, "a6", {{"b5", "c6"}, {nullptr, nullptr}}},
        {1, "h8", {{"h7", nullptr}, {"f7", nullptr}}},
        {1, "a8", {{"a7", nullptr}, {"c7", nullptr}}},
        {1, "h7", {{"g7", "h6"}, {"g7", "f6"}}},
        {1, "a7", {{"b7", "a6"}, {"b7", "c6"}}},
    };

    // A piece once, however many of its patterns it meets.
    bool trapped[64] = {};

    for (const trap_t& trap : traps) {
      const int where = named(trap.where, side);

      if (!is(where, trap.type, side)) { continue; }

      for (const auto& alternative : trap.need) {
        if (alternative[0] == nullptr) { continue; }

        bool met = true;

        for (const char* pawn : alternative) {
          if (pawn != nullptr && !is(named(pawn, side), 0, 1 - side)) {
            met = false;
          }
        }

        if (met) { trapped[where] = true; }
      }
    }

    for (int sq = 0; sq < 64; ++sq) {
      if (trapped[sq]) { out[PL_TRAPPED_MINOR] += sign; }
    }

    // Trapped rooks: the king on f1 or g1 shuts in h1, g1, h2 and g2; on c1 or
    // b1, a1, b1, a2 and b2. White's squares; Black's mirrored.
    struct corner_t
    {
      const char* kings[2];
      const char* rooks[4];
    };

    static const corner_t corners[] = {
        {{"f1", "g1"}, {"h1", "g1", "h2", "g2"}},
        {{"c1", "b1"}, {"a1", "b1", "a2", "b2"}},
    };

    for (const corner_t& corner : corners) {
      if (!is(named(corner.kings[0], side), 5, side) &&
          !is(named(corner.kings[1], side), 5, side)) {
        continue;
      }

      for (const char* rook : corner.rooks) {
        if (is(named(rook, side), 3, side)) { out[PL_TRAPPED_ROOK] += sign; }
      }
    }
  }

  return true;
}


// S123's passed pawn family, per side, WHITE first, each a side's own count
// and positive: src/evaluation.hpp's definitions walked square by square from
// the placement, sharing no code with the engine -- no bitboard, no attack
// table, no fill. Indexed by the pawn's own rank from its second, 0 to 5 for
// the first four, 0 to 4 for candidates.
//
//   free        passers (no enemy pawn strictly ahead on the file or either
//               neighbouring file, the own seventh included) whose push
//               square, the square directly ahead, is empty;
//   safe        free passers whose push square no enemy piece attacks, the
//               rays walked outward and stopped at the first piece;
//   king_own    the Chebyshev distance from the side's own king to the push
//   king_enemy  square, or from the enemy king, summed over the rank's
//               passers;
//   candidate   pawns not passed with no enemy pawn strictly ahead on their
//               file, and no square strictly ahead on that file attacked by
//               more enemy pawns than own pawns.
struct passer_family_walk_t
{
  int free[2][6];
  int safe[2][6];
  int king_own[2][6];
  int king_enemy[2][6];
  int candidate[2][5];
};


inline bool passer_family_features(const std::string& placement,
                                   passer_family_walk_t* out)
{
  int kind_at[64];
  bool white_at[64];

  for (int i = 0; i < 64; ++i) {
    kind_at[i] = -1;
    white_at[i] = false;
  }

  int square = 0;
  for (const char c : placement) {
    if (c == '/') { continue; }

    if (c >= '1' && c <= '8') {
      square += c - '0';
      continue;
    }

    bool black = false;
    const int type = piece_from_char(c, &black);

    if (type < 0 || square > 63) { return false; }

    kind_at[square] = type;
    white_at[square] = !black;
    square++;
  }

  if (square != 64) { return false; }

  *out = passer_family_walk_t{};

  const auto on_board = [](int row, int file) {
    return row >= 0 && row <= 7 && file >= 0 && file <= 7;
  };
  const auto piece = [&](int row, int file, int type, bool white) {
    const int sq = row * 8 + file;
    return on_board(row, file) && kind_at[sq] == type && white_at[sq] == white;
  };

  // Whether a piece of colour `white` attacks (row, file).
  const auto attacked_by = [&](int row, int file, bool white) {
    // A pawn attacks one row toward its enemy, one file to each side: White's
    // from the row below in this indexing, Black's from the row above.
    const int pawn_row = white ? row + 1 : row - 1;
    if (piece(pawn_row, file - 1, 0, white) ||
        piece(pawn_row, file + 1, 0, white)) {
      return true;
    }

    static const int knight[8][2] = {{1, 2},   {2, 1},   {2, -1}, {1, -2},
                                     {-1, -2}, {-2, -1}, {-2, 1}, {-1, 2}};
    for (const auto& d : knight) {
      if (piece(row + d[0], file + d[1], 1, white)) { return true; }
    }

    for (int dr = -1; dr <= 1; ++dr) {
      for (int df = -1; df <= 1; ++df) {
        if ((dr != 0 || df != 0) && piece(row + dr, file + df, 5, white)) {
          return true;
        }
      }
    }

    // Sliders: out along each ray to the first piece of either colour.
    for (int dr = -1; dr <= 1; ++dr) {
      for (int df = -1; df <= 1; ++df) {
        if (dr == 0 && df == 0) { continue; }

        const bool diagonal = (dr != 0 && df != 0);

        for (int r = row + dr, f = file + df; on_board(r, f);
             r += dr, f += df) {
          const int sq = r * 8 + f;
          if (kind_at[sq] < 0) { continue; }

          if (white_at[sq] == white &&
              (kind_at[sq] == 4 || kind_at[sq] == (diagonal ? 2 : 3))) {
            return true;
          }

          break;
        }
      }
    }

    return false;
  };

  // How many pawns of colour `white` attack (row, file): 0 to 2.
  const auto pawn_attackers = [&](int row, int file, bool white) {
    const int pawn_row = white ? row + 1 : row - 1;
    return (piece(pawn_row, file - 1, 0, white) ? 1 : 0) +
           (piece(pawn_row, file + 1, 0, white) ? 1 : 0);
  };

  int king_square[2] = {-1, -1};
  for (int sq = 0; sq < 64; ++sq) {
    if (kind_at[sq] == 5) { king_square[white_at[sq] ? 0 : 1] = sq; }
  }

  if (king_square[0] < 0 || king_square[1] < 0) { return false; }

  const auto distance = [](int a, int b) {
    const int ranks = (a / 8 > b / 8) ? a / 8 - b / 8 : b / 8 - a / 8;
    const int files = (a % 8 > b % 8) ? a % 8 - b % 8 : b % 8 - a % 8;
    return (ranks > files) ? ranks : files;
  };

  for (int from = 0; from < 64; ++from) {
    if (kind_at[from] != 0) { continue; }

    const bool white = white_at[from];
    const int side = white ? 0 : 1;
    const int row = from / 8;
    const int file = from % 8;

    if (row == 0 || row == 7) { return false; }

    const int ahead = white ? -1 : 1;
    const int rank = white ? 6 - row : row - 1;

    bool passed = true;
    bool file_clear = true;

    for (int r = row + ahead; r >= 0 && r <= 7; r += ahead) {
      for (int df = -1; df <= 1; ++df) {
        if (piece(r, file + df, 0, !white)) {
          passed = false;
          if (df == 0) { file_clear = false; }
        }
      }
    }

    if (passed) {
      const int push_row = row + ahead;
      const int push = push_row * 8 + file;

      if (kind_at[push] < 0) {
        out->free[side][rank]++;
        if (!attacked_by(push_row, file, !white)) { out->safe[side][rank]++; }
      }

      out->king_own[side][rank] += distance(king_square[side], push);
      out->king_enemy[side][rank] += distance(king_square[1 - side], push);
      continue;
    }

    if (!file_clear) { continue; }

    bool contested = false;
    for (int r = row + ahead; r >= 0 && r <= 7; r += ahead) {
      if (pawn_attackers(r, file, !white) > pawn_attackers(r, file, white)) {
        contested = true;
      }
    }

    // A pawn on its own seventh is always passed, so this is ranks 2 to 6.
    if (!contested) {
      if (rank > 4) { return false; }
      out->candidate[side][rank]++;
    }
  }

  return true;
}


// S125's pawn structure family, per side, WHITE first, each a side's own count
// and positive: src/evaluation.hpp's definitions walked square by square from
// the placement, sharing no code with the engine -- no bitboard algebra, no
// fill, no shift. The sets are returned as well, a bit per square in the
// board's own index order (0 = a8), so the engine's sets can be compared bit
// for bit. Cells are the weights' cells: files b to h from 0, own ranks from
// each table's first.
//
//   isolated_backward  no own pawn on either neighbouring file, and an enemy
//                      pawn on a neighbouring file two squares ahead, which is
//                      what attacks the square directly ahead;
//   backward_only      no own pawn on either neighbouring file level with or
//                      behind, that enemy pawn, and an own pawn on a
//                      neighbouring file somewhere (so not isolated);
//   phalanx            an own pawn on a neighbouring file on the same rank;
//   supported          an own pawn on a neighbouring file one rank behind;
//   weak               no own pawn on a neighbouring file level with or
//                      behind;
//   open               no enemy pawn ahead on the pawn's own file;
//   weak_unopposed     weak and open.
//
// isolated_file and doubled_file count isolated pawns and doubled pawns (an
// own pawn ahead on the file) by file, the a file in no cell.
struct structure_family_walk_t
{
  unsigned long long isolated_backward_set[2];
  unsigned long long backward_only_set[2];
  unsigned long long phalanx_set[2];
  unsigned long long supported_set[2];
  unsigned long long weak_set[2];
  unsigned long long open_set[2];
  int isolated_backward[2][1];
  int isolated_file[2][7];
  int doubled_file[2][7];
  int backward_rank[2][3];
  int phalanx[2][6];
  int supported[2][5];
  int weak_unopposed[2][1];
};


inline bool structure_family_features(const std::string& placement,
                                      structure_family_walk_t* out)
{
  int kind_at[64];
  bool white_at[64];

  for (int i = 0; i < 64; ++i) {
    kind_at[i] = -1;
    white_at[i] = false;
  }

  int square = 0;
  for (const char c : placement) {
    if (c == '/') { continue; }

    if (c >= '1' && c <= '8') {
      square += c - '0';
      continue;
    }

    bool black = false;
    const int type = piece_from_char(c, &black);

    if (type < 0 || square > 63) { return false; }

    kind_at[square] = type;
    white_at[square] = !black;
    square++;
  }

  if (square != 64) { return false; }

  *out = structure_family_walk_t{};

  // A pawn of colour `white` on (row, file), false off the board.
  const auto pawn = [&](int row, int file, bool white) {
    if (row < 0 || row > 7 || file < 0 || file > 7) { return false; }
    const int sq = row * 8 + file;
    return kind_at[sq] == 0 && white_at[sq] == white;
  };

  for (int from = 0; from < 64; ++from) {
    if (kind_at[from] != 0) { continue; }

    const bool white = white_at[from];
    const int side = white ? 0 : 1;
    const int row = from / 8;
    const int file = from % 8;

    if (row == 0 || row == 7) { return false; }

    // Rows run 0 (rank 8) to 7 (rank 1): White's ahead is a lower row.
    const int ahead = white ? -1 : 1;
    const int rank = white ? 8 - row : row + 1;  // the side's own rank

    bool neighbour_anywhere = false;
    bool neighbour_level_or_behind = false;
    bool beside = false;
    bool defender = false;

    for (const int f : {file - 1, file + 1}) {
      for (int r = 0; r < 8; ++r) {
        if (!pawn(r, f, white)) { continue; }

        neighbour_anywhere = true;
        // Behind is the other way from ahead; level is the same row.
        if ((r - row) * ahead <= 0) { neighbour_level_or_behind = true; }
        if (r == row) { beside = true; }
        if (r == row - ahead) { defender = true; }
      }
    }

    const bool stop_attacked = pawn(row + 2 * ahead, file - 1, !white) ||
                               pawn(row + 2 * ahead, file + 1, !white);

    bool own_ahead = false;
    bool enemy_ahead = false;
    for (int r = row + ahead; r >= 0 && r <= 7; r += ahead) {
      if (pawn(r, file, white)) { own_ahead = true; }
      if (pawn(r, file, !white)) { enemy_ahead = true; }
    }

    const bool isolated = !neighbour_anywhere;
    const bool weak = !neighbour_level_or_behind;
    const bool backward = !isolated && weak && stop_attacked;
    const unsigned long long bit = 1ULL << from;

    if (isolated && stop_attacked) {
      out->isolated_backward_set[side] |= bit;
      out->isolated_backward[side][0]++;
    }

    if (isolated && file > 0) { out->isolated_file[side][file - 1]++; }
    if (own_ahead && file > 0) { out->doubled_file[side][file - 1]++; }

    if (backward) {
      out->backward_only_set[side] |= bit;
      if (rank < 2 || rank > 5) { return false; }
      if (rank >= 3) { out->backward_rank[side][rank - 3]++; }
    }

    if (beside) {
      out->phalanx_set[side] |= bit;
      out->phalanx[side][rank - 2]++;
    }

    if (defender) {
      out->supported_set[side] |= bit;
      if (rank < 3) { return false; }
      out->supported[side][rank - 3]++;
    }

    if (weak) { out->weak_set[side] |= bit; }
    if (!enemy_ahead) { out->open_set[side] |= bit; }
    if (weak && !enemy_ahead) { out->weak_unopposed[side][0]++; }
  }

  return true;
}


// S101's threat family, per attacking side, WHITE first, each a side's own
// count and positive: src/evaluation.hpp's definitions walked square by square
// from the placement, sharing no code with the engine: no magic table, no
// shift, every ray followed to the first man. The sets come back as well, a bit
// per square in the board's own index order (0 = a8), so the engine's can be
// compared bit for bit; attacks[side][class] is pawn, knight, bishop, rook,
// queen, king, the king's with its own square.
struct threat_family_walk_t
{
  unsigned long long attacks[2][6];
  unsigned long long nonking[2];
  unsigned long long all[2];
  unsigned long long hanging_set[2];
  unsigned long long king_only_set[2];
  unsigned long long push_targets[2];
  unsigned long long push_hits[2];
  int threat_pawn[2][4];
  int threat_piece[2][5];
  int threat_minor[2][2];
  int hanging_piece[2][4];
  int hanging_pawn[2][1];
  int threat_king[2][4];
  int threat_push[2][4];
};


inline bool threat_family_features(const std::string& placement,
                                   threat_family_walk_t* out)
{
  int kind_at[64];
  bool white_at[64];

  for (int i = 0; i < 64; ++i) {
    kind_at[i] = -1;
    white_at[i] = false;
  }

  int square = 0;
  for (const char c : placement) {
    if (c == '/') { continue; }

    if (c >= '1' && c <= '8') {
      square += c - '0';
      continue;
    }

    bool black = false;
    const int type = piece_from_char(c, &black);

    if (type < 0 || square > 63) { return false; }

    kind_at[square] = type;
    white_at[square] = !black;
    square++;
  }

  if (square != 64) { return false; }

  *out = threat_family_walk_t{};

  const auto on_board = [](int row, int file) {
    return row >= 0 && row <= 7 && file >= 0 && file <= 7;
  };

  // What each man attacks. Rows run 0 (rank 8) to 7 (rank 1): White's ahead is
  // a lower row.
  for (int from = 0; from < 64; ++from) {
    const int type = kind_at[from];

    if (type < 0) { continue; }

    const int side = white_at[from] ? 0 : 1;
    const int row = from / 8;
    const int file = from % 8;

    const auto mark = [&](int r, int f) {
      if (on_board(r, f)) { out->attacks[side][type] |= 1ULL << (r * 8 + f); }
    };

    const auto rays = [&](const int (*steps)[2], int count) {
      for (int i = 0; i < count; ++i) {
        int r = row + steps[i][0];
        int f = file + steps[i][1];

        while (on_board(r, f)) {
          out->attacks[side][type] |= 1ULL << (r * 8 + f);

          if (kind_at[r * 8 + f] >= 0) { break; }

          r += steps[i][0];
          f += steps[i][1];
        }
      }
    };

    static const int diagonal[4][2] = {{-1, -1}, {-1, 1}, {1, -1}, {1, 1}};
    static const int straight[4][2] = {{-1, 0}, {1, 0}, {0, -1}, {0, 1}};
    static const int leaps[8][2] = {{-2, -1}, {-2, 1}, {-1, -2}, {-1, 2},
                                    {1, -2},  {1, 2},  {2, -1},  {2, 1}};

    switch (type) {
      case 0: {
        const int ahead = white_at[from] ? -1 : 1;
        mark(row + ahead, file - 1);
        mark(row + ahead, file + 1);
        break;
      }
      case 1:
        for (const auto& leap : leaps) {
          mark(row + leap[0], file + leap[1]);
        }
        break;
      case 2:
        rays(diagonal, 4);
        break;
      case 3:
        rays(straight, 4);
        break;
      case 4:
        rays(diagonal, 4);
        rays(straight, 4);
        break;
      default:
        for (int r = row - 1; r <= row + 1; ++r) {
          for (int f = file - 1; f <= file + 1; ++f) {
            mark(r, f);
          }
        }
        break;
    }
  }

  for (int side = 0; side < 2; ++side) {
    for (int type = 0; type < 5; ++type) {
      out->nonking[side] |= out->attacks[side][type];
    }
    out->all[side] = out->nonking[side] | out->attacks[side][5];
  }

  const auto held = [](unsigned long long set, int sq) {
    return ((set >> sq) & 1) != 0;
  };

  // Each enemy man, against the attacking side.
  for (int sq = 0; sq < 64; ++sq) {
    const int type = kind_at[sq];

    if (type < 0 || type == 5) { continue; }

    const int side = white_at[sq] ? 1 : 0;  // the side attacking it
    const int enemy = 1 - side;
    const bool undefended = !held(out->all[enemy], sq);
    const bool by_nonking = held(out->nonking[side], sq);
    const unsigned long long bit = 1ULL << sq;
    const auto* by = out->attacks[side];

    if (type >= 1 && held(by[0], sq)) { out->threat_pawn[side][type - 1]++; }

    if (type == 3 && held(by[1], sq)) { out->threat_piece[side][0]++; }
    if (type == 4 && held(by[1], sq)) { out->threat_piece[side][1]++; }
    if (type == 3 && held(by[2], sq)) { out->threat_piece[side][2]++; }
    if (type == 4 && held(by[2], sq)) { out->threat_piece[side][3]++; }
    if (type == 4 && held(by[3], sq)) { out->threat_piece[side][4]++; }

    if (type == 2 && held(by[1], sq)) { out->threat_minor[side][0]++; }
    if (type == 1 && held(by[2], sq)) { out->threat_minor[side][1]++; }

    if (by_nonking && undefended) {
      out->hanging_set[side] |= bit;
      if (type == 0) {
        out->hanging_pawn[side][0]++;
      } else {
        out->hanging_piece[side][type - 1]++;
      }
    }

    if (!by_nonking && undefended && type != 4 && held(by[5], sq)) {
      out->king_only_set[side] |= bit;
      out->threat_king[side][type]++;
    }
  }

  // Each own pawn's pushes, then the men a safe target reaches.
  for (int from = 0; from < 64; ++from) {
    if (kind_at[from] != 0) { continue; }

    const int side = white_at[from] ? 0 : 1;
    const int enemy = 1 - side;
    const int ahead = white_at[from] ? -1 : 1;
    const int row = from / 8;
    const int file = from % 8;

    if (!on_board(row + ahead, file)) { continue; }

    const int first = (row + ahead) * 8 + file;

    if (kind_at[first] >= 0) { continue; }

    const auto safe = [&](int sq) {
      return !held(out->attacks[enemy][0], sq) &&
             (!held(out->all[enemy], sq) || held(out->all[side], sq));
    };

    if (safe(first)) { out->push_targets[side] |= 1ULL << first; }

    // The double push's rank, from a first step no enemy pawn attacks.
    const int double_from = white_at[from] ? 6 : 1;

    if (row == double_from && !held(out->attacks[enemy][0], first)) {
      const int second = (row + 2 * ahead) * 8 + file;

      if (kind_at[second] < 0 && safe(second)) {
        out->push_targets[side] |= 1ULL << second;
      }
    }
  }

  for (int side = 0; side < 2; ++side) {
    const int ahead = (side == 0) ? -1 : 1;

    for (int target = 0; target < 64; ++target) {
      if (!held(out->push_targets[side], target)) { continue; }

      for (const int f : {target % 8 - 1, target % 8 + 1}) {
        const int r = target / 8 + ahead;

        if (!on_board(r, f)) { continue; }

        const int sq = r * 8 + f;
        const int type = kind_at[sq];
        const bool enemy_man =
            type >= 1 && type <= 4 && white_at[sq] == (side == 1);

        if (enemy_man && !held(out->attacks[side][0], sq)) {
          out->push_hits[side] |= 1ULL << sq;
        }
      }
    }

    for (int sq = 0; sq < 64; ++sq) {
      if (held(out->push_hits[side], sq)) {
        out->threat_push[side][kind_at[sq] - 1]++;
      }
    }
  }

  return true;
}


// S122's king safety family, per king, WHITE's first, each a side's own count
// and positive: src/evaluation.hpp's definitions walked square by square from
// the placement, sharing no code with the engine. The attack sets are
// threat_family_features()'s walk above; what a piece would attack from a
// target is walked out from the king's square, ray by ray to the first man;
// each attacker's own zone squares by its own walk. The sets come back as
// bits in the board's index order (0 = a8). `checks_any` drops the empty
// target clause, as the engine's collecting copy does.
struct king_danger_walk_t
{
  unsigned long long check_targets[2][4];
  unsigned long long weak_set[2];
  unsigned long long defended_set[2];
  int checks[2][4];
  int checks_any[2][4];
  int weak[2][1];
  int defenders[2][1];
  int storm[2][7];
  int curve[2][12];
};


inline bool king_danger_features(const std::string& placement,
                                 king_danger_walk_t* out)
{
  threat_family_walk_t sets;
  if (!threat_family_features(placement, &sets)) { return false; }

  int kind_at[64];
  bool white_at[64];

  for (int i = 0; i < 64; ++i) {
    kind_at[i] = -1;
    white_at[i] = false;
  }

  int square = 0;
  for (const char c : placement) {
    if (c == '/') { continue; }

    if (c >= '1' && c <= '8') {
      square += c - '0';
      continue;
    }

    bool black = false;
    kind_at[square] = piece_from_char(c, &black);
    white_at[square] = !black;
    square++;
  }

  *out = king_danger_walk_t{};

  const auto on_board = [](int row, int file) {
    return row >= 0 && row <= 7 && file >= 0 && file <= 7;
  };
  const auto held = [](unsigned long long set, int sq) {
    return ((set >> sq) & 1) != 0;
  };

  static const int diagonal[4][2] = {{-1, -1}, {-1, 1}, {1, -1}, {1, 1}};
  static const int straight[4][2] = {{-1, 0}, {1, 0}, {0, -1}, {0, 1}};
  static const int leaps[8][2] = {{-2, -1}, {-2, 1}, {-1, -2}, {-1, 2},
                                  {1, -2},  {1, 2},  {2, -1},  {2, 1}};

  // What a knight, bishop, rook or queen standing on `from` attacks, each ray
  // to the first man, that man's square included.
  const auto reach = [&](int type, int from) {
    unsigned long long set = 0;
    const int row = from / 8;
    const int file = from % 8;

    const auto rays = [&](const int (*steps)[2]) {
      for (int i = 0; i < 4; ++i) {
        int r = row + steps[i][0];
        int f = file + steps[i][1];

        while (on_board(r, f)) {
          set |= 1ULL << (r * 8 + f);
          if (kind_at[r * 8 + f] >= 0) { break; }
          r += steps[i][0];
          f += steps[i][1];
        }
      }
    };

    if (type == 1) {
      for (const auto& leap : leaps) {
        if (on_board(row + leap[0], file + leap[1])) {
          set |= 1ULL << ((row + leap[0]) * 8 + file + leap[1]);
        }
      }
    }
    if (type == 2 || type == 4) { rays(diagonal); }
    if (type == 3 || type == 4) { rays(straight); }

    return set;
  };

  for (int king = 0; king < 2; ++king) {
    const int attacker = 1 - king;
    int king_square = -1;

    for (int sq = 0; sq < 64; ++sq) {
      if (kind_at[sq] == 5 && white_at[sq] == (king == 0)) { king_square = sq; }
    }

    if (king_square < 0) { return false; }

    const int king_row = king_square / 8;
    const int king_file = king_square % 8;

    unsigned long long zone = 0;
    for (int r = king_row - 1; r <= king_row + 1; ++r) {
      for (int f = king_file - 1; f <= king_file + 1; ++f) {
        if (on_board(r, f)) { zone |= 1ULL << (r * 8 + f); }
      }
    }
    const unsigned long long ring = zone & ~(1ULL << king_square);

    out->curve[king][KSC_CONSTANT] = 1;

    // The attackers and their zone squares, piece by piece.
    for (int sq = 0; sq < 64; ++sq) {
      const int type = kind_at[sq];
      if (type < 1 || type > 4 || white_at[sq] != (attacker == 0)) { continue; }

      const unsigned long long hits = reach(type, sq) & zone;
      if (hits == 0) { continue; }

      out->curve[king][KSC_KNIGHT_ATTACKERS + type - 1]++;
      out->curve[king][KSC_ZONE_ATTACKS] += __builtin_popcountll(hits);
    }

    // The checks: a target a piece of the type attacks and from which that
    // type would attack the king, which is the king's own reach walked as if
    // it were that piece.
    for (int type = 1; type <= 4; ++type) {
      const unsigned long long from = reach(type, king_square);

      for (int sq = 0; sq < 64; ++sq) {
        if (!held(from, sq) || !held(sets.attacks[attacker][type], sq)) {
          continue;
        }
        if (kind_at[sq] >= 0 && white_at[sq] == (attacker == 0)) { continue; }
        if (held(sets.nonking[king], sq)) { continue; }

        if (held(ring, sq)) {
          bool another = held(sets.attacks[attacker][0], sq) ||
                         held(sets.attacks[attacker][5], sq);
          for (int other = 1; other <= 4; ++other) {
            if (other != type && held(sets.attacks[attacker][other], sq)) {
              another = true;
            }
          }
          if (!another) { continue; }
        }

        out->checks_any[king][type - 1]++;

        if (kind_at[sq] < 0) {
          out->checks[king][type - 1]++;
          out->check_targets[king][type - 1] |= 1ULL << sq;
        }
      }

      out->curve[king][KSC_KNIGHT_CHECKS + type - 1] =
          out->checks[king][type - 1];
    }

    for (int sq = 0; sq < 64; ++sq) {
      if (!held(zone, sq)) { continue; }

      if (held(sets.nonking[attacker], sq) && !held(sets.nonking[king], sq)) {
        out->weak_set[king] |= 1ULL << sq;
        out->weak[king][0]++;
      }

      if (held(sets.attacks[king][1], sq) || held(sets.attacks[king][2], sq)) {
        out->defended_set[king] |= 1ULL << sq;
        out->defenders[king][0]++;
      }
    }

    out->curve[king][KSC_WEAK] = out->weak[king][0];
    out->curve[king][KSC_DEFENDERS] = out->defenders[king][0];

    // The storm: in front of the king is toward the enemy, a lower row for
    // White; blocked when the king's own pawn stands one row nearer the king
    // on that file; distance 1 is one cell, blocked or not.
    const int ahead = (king == 0) ? -1 : 1;

    for (int file = king_file - 1; file <= king_file + 1; ++file) {
      if (file < 0 || file > 7) { continue; }

      for (int distance = 1; distance <= 4; ++distance) {
        const int row = king_row + ahead * distance;
        if (row < 0 || row > 7) { break; }

        const int sq = row * 8 + file;
        if (kind_at[sq] != 0 || white_at[sq] == (king == 0)) { continue; }

        const int before = (row - ahead) * 8 + file;
        const bool blocked =
            kind_at[before] == 0 && white_at[before] == (king == 0);

        if (distance == 1) {
          out->storm[king][KST_D1]++;
        } else if (blocked) {
          out->storm[king][KST_D2_BLOCKED + distance - 2]++;
        } else {
          out->storm[king][KST_D2_FREE + distance - 2]++;
        }
        break;
      }
    }
  }

  return true;
}


// S124's endgame family, src/evaluation.hpp's definitions walked square by
// square from the placement, sharing no code with the engine: the men counted
// by walking the placement, a bishop's square colour from its rank and file,
// each distance from the squares themselves -- the centre's as the nearest of
// its four squares, a corner's as the nearer of the two of the bishop's
// colour, found by asking all four. `cell` is the candidate pair, WHITE's
// being strong first, ENDGAME_CELL_NONE for none; `mopup` per side, WHITE
// first, the side with men's counts and the other's zero; `units` per side,
// the men in this walk's own phase units.
struct endgame_family_walk_t
{
  int cell[2];
  int mopup[2][MOPUP_FEATURE_COUNT];
  int units[2];
};


// The phase units, pawn to queen, written here and not read from the engine:
// the definition npm[s] states, so a change to phase_value that this walk
// does not make shows. A minor is one knight's.
inline constexpr int PHASE_UNITS[5] = {0, 1, 1, 2, 4};


inline bool endgame_family_features(const std::string& placement,
                                    endgame_family_walk_t* out)
{
  // Per side: pawns, knights, bishops, rooks, queens; a bishop's square
  // colour, the last one seen; the king's square.
  int men[2][5] = {};
  int bishop_parity[2] = {-1, -1};
  int king_square[2] = {-1, -1};

  int square = 0;
  for (const char c : placement) {
    if (c == '/') { continue; }

    if (c >= '1' && c <= '8') {
      square += c - '0';
      continue;
    }

    bool black = false;
    const int kind = piece_from_char(c, &black);
    if (kind < 0 || square > 63) { return false; }

    const int side = black ? 1 : 0;

    if (kind == 5) {
      king_square[side] = square;
    } else {
      men[side][kind]++;
      if (kind == 2) {
        bishop_parity[side] = ((square / 8) + (square % 8)) % 2;
      }
    }

    square++;
  }

  if (square != 64 || king_square[0] < 0 || king_square[1] < 0) {
    return false;
  }

  *out = endgame_family_walk_t{};

  int units[2];
  int all_men[2];
  for (int side = 0; side < 2; ++side) {
    units[side] = 0;
    for (int kind = 0; kind < 5; ++kind) {
      units[side] += PHASE_UNITS[kind] * men[side][kind];
    }
    all_men[side] = men[side][0] + men[side][1] + men[side][2] + men[side][3] +
                    men[side][4];
    out->units[side] = units[side];
  }

  const bool lone[2] = {all_men[0] == 0, all_men[1] == 0};
  const bool dead =
      men[0][0] + men[1][0] + men[0][3] + men[1][3] + men[0][4] + men[1][4] ==
          0 &&
      men[0][1] + men[0][2] + men[1][1] + men[1][2] <= 1;
  const bool ocb =
      men[0][2] == 1 && men[1][2] == 1 && bishop_parity[0] != bishop_parity[1];

  for (int strong = 0; strong < 2; ++strong) {
    const int weak = 1 - strong;
    const int p = men[strong][0];
    int cell = ENDGAME_CELL_NONE;

    if (dead || lone[0] || lone[1]) {
      cell = ENDGAME_CELL_NONE;
    } else if (ocb) {
      const int knights = men[0][1] + men[1][1];
      const int queens = men[0][4] + men[1][4];
      const int rooks = men[0][3] + men[1][3];

      if (knights == 0 && queens == 0 && rooks == 0) {
        cell = (p <= 2)   ? ENDGAME_CELL_OCB_LOW
               : (p <= 4) ? ENDGAME_CELL_OCB_MID
                          : ENDGAME_CELL_OCB_HIGH;
      } else if (knights == 0 && queens == 0 && men[0][3] == 1 &&
                 men[1][3] == 1) {
        cell = ENDGAME_CELL_OCB_ROOK;
      }
    } else if (p <= 2) {
      const int d = units[strong] - units[weak];
      cell = 3 * p + ((d <= 0) ? 0 : ((d <= PHASE_UNITS[1]) ? 1 : 2));
    }

    out->cell[strong] = cell;
  }

  // Mop-up: exactly one side lone, the other with no pawn, more phase units
  // than a minor, and not knights alone.
  if (lone[0] != lone[1]) {
    const int side = lone[0] ? 1 : 0;
    const int other = 1 - side;

    if (men[side][0] == 0 && units[side] > PHASE_UNITS[1] &&
        units[side] != PHASE_UNITS[1] * men[side][1]) {
      const int lone_square = king_square[other];
      const int row = lone_square / 8;
      const int file = lone_square % 8;

      const auto distance = [](int a_row, int a_file, int b_row, int b_file,
                               bool chebyshev) {
        const int rows = (a_row > b_row) ? a_row - b_row : b_row - a_row;
        const int files = (a_file > b_file) ? a_file - b_file : b_file - a_file;
        return chebyshev ? ((rows > files) ? rows : files) : rows + files;
      };

      int centre = 99;
      for (const int r : {3, 4}) {
        for (const int f : {3, 4}) {
          const int dist = distance(row, file, r, f, false);
          if (dist < centre) { centre = dist; }
        }
      }

      const int own = king_square[side];
      int corner = 0;

      if (men[side][1] == 1 && men[side][2] == 1 && men[side][3] == 0 &&
          men[side][4] == 0) {
        int nearest = 99;
        for (const int r : {0, 7}) {
          for (const int f : {0, 7}) {
            if ((r + f) % 2 != bishop_parity[side]) { continue; }
            const int dist = distance(row, file, r, f, true);
            if (dist < nearest) { nearest = dist; }
          }
        }
        corner = 7 - nearest;
      }

      out->mopup[side][MOPUP_CENTRE] = centre;
      out->mopup[side][MOPUP_KINGS] =
          14 - distance(row, file, own / 8, own % 8, false);
      out->mopup[side][MOPUP_CORNER] = corner;
    }
  }

  return true;
}


// S102's outposts and space, src/evaluation.hpp's definitions walked square
// by square from the placement, sharing no code with the engine: no fill, no
// shift and no mask. Whether an enemy pawn can ever attack a square is asked
// of every enemy pawn on the two files beside it; whether an own pawn defends
// it, of the two squares one rank behind it diagonally; a rear square, of the
// file ahead of it. Reach is walked knight by knight, each of its eight jumps
// asked whether it lands on an outpost square no own man holds -- the
// per-knight form, where the engine computes the set-wise one, so the two
// forms the research pass showed equal are held equal here on every position.
// Per side, WHITE first, in outpost_feature_t's and space_feature_t's orders;
// `space` is each side's count and its two products, as the engine's
// outpost_space_t holds them.
struct outpost_space_walk_t
{
  int outpost[2][OUTPOST_FEATURE_COUNT];
  int space[2][SPACE_FEATURE_COUNT];
};


inline bool outpost_space_features(const std::string& placement,
                                   outpost_space_walk_t* out)
{
  // kind_at[row][file]: the piece kind, 0 pawn to 5 king, -1 for empty;
  // side_at: 0 White, 1 Black.
  int kind_at[8][8];
  int side_at[8][8];

  int square = 0;
  for (const char c : placement) {
    if (c == '/') { continue; }

    if (c >= '1' && c <= '8') {
      for (int k = 0; k < c - '0'; ++k, ++square) {
        if (square > 63) { return false; }
        kind_at[square / 8][square % 8] = -1;
        side_at[square / 8][square % 8] = -1;
      }
      continue;
    }

    bool black = false;
    const int kind = piece_from_char(c, &black);
    if (kind < 0 || square > 63) { return false; }

    kind_at[square / 8][square % 8] = kind;
    side_at[square / 8][square % 8] = black ? 1 : 0;
    square++;
  }

  if (square != 64) { return false; }

  *out = outpost_space_walk_t{};

  const auto at = [&](int row, int file, int side, int kind) {
    return row >= 0 && row < 8 && file >= 0 && file < 8 &&
           kind_at[row][file] == kind && side_at[row][file] == side;
  };

  int open = 0;
  for (int file = 0; file < 8; ++file) {
    bool pawn = false;
    for (int row = 0; row < 8; ++row) {
      pawn = pawn || at(row, file, 0, 0) || at(row, file, 1, 0);
    }
    if (!pawn) { open++; }
  }

  for (int side = 0; side < 2; ++side) {
    const int enemy = 1 - side;
    // The row step toward this side's promotion: up the board for White,
    // whose eighth rank is row 0.
    const int forward = (side == 0) ? -1 : 1;
    const auto own_rank = [&](int row) {
      return (side == 0) ? 8 - row : row + 1;
    };

    // An enemy pawn on a file beside the square, on the far side of it from
    // this side's point of view: it can advance to the rank in front of the
    // square and attack it.
    const auto attackable = [&](int row, int file) {
      for (const int df : {-1, 1}) {
        for (int r = 0; r < 8; ++r) {
          if (!at(r, file + df, enemy, 0)) { continue; }
          if ((side == 0) ? (r < row) : (r > row)) { return true; }
        }
      }
      return false;
    };
    const auto defended = [&](int row, int file) {
      return at(row - forward, file - 1, side, 0) ||
             at(row - forward, file + 1, side, 0);
    };
    const auto enemy_attacks = [&](int row, int file) {
      return at(row + forward, file - 1, enemy, 0) ||
             at(row + forward, file + 1, enemy, 0);
    };
    const auto behind_own = [&](int row, int file) {
      for (int r = row + forward; r >= 0 && r < 8; r += forward) {
        if (at(r, file, side, 0)) { return true; }
      }
      return false;
    };
    const auto in_region = [&](int row, int file) {
      const int rank = own_rank(row);
      return (rank == 4 && (file == 3 || file == 4)) || rank >= 5;
    };
    const auto outpost = [&](int row, int file) {
      return in_region(row, file) && !attackable(row, file) &&
             defended(row, file);
    };

    // A square's colour from its row and file; the enemy can exchange a
    // minor for a man there if it has any knight, or a bishop on that colour.
    bool enemy_knight = false;
    bool enemy_bishop_on[2] = {false, false};
    for (int row = 0; row < 8; ++row) {
      for (int file = 0; file < 8; ++file) {
        if (at(row, file, enemy, 1)) { enemy_knight = true; }
        if (at(row, file, enemy, 2)) {
          enemy_bishop_on[(row + file) % 2] = true;
        }
      }
    }

    int* o = out->outpost[side];
    int count = 0;
    int pieces = 0;

    for (int row = 0; row < 8; ++row) {
      for (int file = 0; file < 8; ++file) {
        const int rank = own_rank(row);
        const bool knight = at(row, file, side, 1);
        const bool bishop = at(row, file, side, 2);

        if (side_at[row][file] == side && kind_at[row][file] >= 1 &&
            kind_at[row][file] <= 4) {
          pieces++;
        }

        if (in_region(row, file) && !attackable(row, file)) {
          if (defended(row, file)) {
            if (knight) {
              o[OUTPOST_KNIGHT_RANK4 + ((rank == 4)   ? 0
                                        : (rank == 5) ? 1
                                        : (rank == 6) ? 2
                                                      : 3)]++;
              if (!enemy_knight && !enemy_bishop_on[(row + file) % 2]) {
                o[OUTPOST_EXCHANGE]++;
              }
            }
            if (bishop) { o[OUTPOST_BISHOP]++; }
          } else if (knight) {
            o[OUTPOST_HOLE]++;
          }
        }

        if (knight && rank == 4 && file != 3 && file != 4 &&
            !attackable(row, file) && defended(row, file)) {
          o[OUTPOST_FLANK]++;
        }

        if (rank >= 2 && rank <= 4 && file >= 2 && file <= 5 &&
            !at(row, file, side, 0) && !enemy_attacks(row, file)) {
          count += behind_own(row, file) ? 2 : 1;
        }
      }
    }

    // Reach, knight by knight: a jump onto an outpost square no own man
    // stands on, the knight counted once whatever else it reaches.
    static constexpr int jumps[8][2] = {{1, 2},  {2, 1},  {-1, 2},  {-2, 1},
                                        {1, -2}, {2, -1}, {-1, -2}, {-2, -1}};
    for (int row = 0; row < 8; ++row) {
      for (int file = 0; file < 8; ++file) {
        if (!at(row, file, side, 1)) { continue; }

        bool reaches = false;
        for (const auto& jump : jumps) {
          const int r = row + jump[0];
          const int f = file + jump[1];
          if (r < 0 || r > 7 || f < 0 || f > 7) { continue; }
          if (side_at[r][f] == side) { continue; }
          if (outpost(r, f)) { reaches = true; }
        }
        if (reaches) { o[OUTPOST_REACH]++; }
      }
    }

    out->space[side][SPACE_AREA] = count;
    out->space[side][SPACE_OPEN] = count * open;
    out->space[side][SPACE_PIECES] = count * pieces;
  }

  return true;
}

}  // namespace walked_counts
