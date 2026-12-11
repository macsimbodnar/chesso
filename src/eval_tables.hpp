#pragma once
#include <algorithm>
#include <array>
#include <cassert>
#include "data_structures.hpp"

// Evaluation tables and the incremental accumulator.
//
// These live in a header rather than in evaluation.cpp because make_move()
// updates the accumulator on every piece it touches, and a call across a
// translation unit on that path would not inline. evaluate() was 40% of the
// search when it rebuilt these numbers from the bitboards each time it was
// asked; now it only interpolates what make_move already knows.

// clang-format off

#define PAWN   99
#define KNIGHT 376
#define BISHOP 345
#define ROOK   525
#define QUEEN  1011

// Material, White's point of view, indexed by piece type without the colour.
// The king carries no value: both sides always have exactly one in a legal
// position, so it can only cancel, and pricing it meant an illegal position
// with an unbalanced king count produced a score larger than any mate.
static constexpr int piece_value[6] = {PAWN, KNIGHT, BISHOP, ROOK, QUEEN, 0};

// Phase weights. Queens dominate, pawns and kings contribute nothing, and a
// full set on both sides comes to GAME_PHASE_MAX.
static constexpr int phase_value[6] = {0, 1, 1, 2, 4, 0};

// Piece-square tables, written from White's point of view and read for Black
// by mirroring the square vertically (sq ^ 56).
//
// Index 0 is a8 and index 63 is h1, matching bb_squares_t, so each table below
// reads like a board seen from White: the top row is the eighth rank, where
// White promotes, and the bottom row is White's own back rank.
//
// These numbers, and the five piece values above them, are fitted. Since S083
// they are its curve 0 candidate, `.tuning/s083/curve/s0/fit_6226944_s1.hpp`
// (sha256 f7ccdb7f...): tools/tuner over 6226944 qs-leaf rows of S082's pool's
// training side -- 137998 games of chesso's own self-play at 100000 nodes a
// move, 46 rows a game, not deduplicated -- minimising the squared error of
// sigmoid(K * score) against the result of the game each row came from, K =
// 0.7237 fitted from the data, tempo and piece placement frozen at 0.
// Held-out error on S082's fixed validation set 0.072864 before, 0.071838
// after (S083's step file, DEC-304). The queen was re-anchored before the
// paste, DEC-059's form: 273 moved from her 128 squares into QUEEN, 710 ->
// 983, by .tuning/reanchor.py, the same evaluation
// (`.tuning/coord/S083/reland/reanchor/fit_6226944_s1_q273.hpp`, DEC-307).
//
// Before S083: S028's fit first replaced a hand-written set chosen from
// ordinary positional principles (1490839 quiet positions from 20000 games,
// held-out error 0.113852 before, 0.108043 after); S065 refitted it on
// `.tuning/selfplay_v2.tsv` and S076 on that corpus deduplicated, and S134
// folded two columns into these tables bit-exactly (DEC-090).
//
// Do not read meaning into an individual number. The parameterisation is
// degenerate by five dimensions -- adding c to every square of psqt_mg[t] and
// psqt_eg[t] is the same evaluation as adding c to piece_value[t] -- so the
// split between a piece's value and its table is arbitrary and only the sum is
// fitted. A pawn priced at 78 does not mean the tuner thinks a pawn is worth
// less than a pawn.
//
// Nothing here is copied. The data is chesso's own self-play and no other
// engine's evaluation, search or published table went into it. DEC-016.
//
// The pawn tables' seventh rank, squares 8..15, carries what passer bucket 5
// used to: S134 added that bucket's mg -17 and eg +42 to all sixteen entries
// and deleted the bucket, because a pawn on its own seventh is a passer by
// definition and the bucket was exactly the sum of those eight columns. Rook on
// the seventh was the same sum over the rook table's squares 8..15 and its
// weight, 0, folded into them the same way. The evaluation is identical, to the
// centipawn on every position: DEC-090.

// clang-format off
static constexpr int psqt_mg[6][64] = {
  {  // pawn
       0,    0,    0,    0,    0,    0,    0,    0,
     477,  403,  430,  479,  504,  362,  350,  391,
      13,   10,   26,   38,   36,   34,   19,   12,
      -3,    2,   -2,    9,   15,    4,   11,  -13,
     -15,  -19,    2,    4,    7,    0,    4,  -21,
     -18,  -18,  -11,  -24,  -12,  -21,   25,  -13,
     -24,   -7,  -11,  -29,  -21,   -1,   38,  -19,
       0,    0,    0,    0,    0,    0,    0,    0
  },
  {  // knight
    -142,   -8,  -77,   -7,   61, -196,   88,  -84,
     -24,  -16,    4,   70,    8,   55,  -30,  -14,
       4,   28,   28,   82,   98,   77,   24,   11,
      11,   30,   43,   59,   36,   82,   31,   51,
       6,   20,   41,   40,   52,   53,   58,   31,
     -14,   15,   17,   28,   41,   34,   36,   -1,
     -22,  -11,    5,   18,   26,   16,    6,    7,
     -43,  -18,  -15,  -17,   11,    0,   -8,  -49
  },
  {  // bishop
      18,  -45,  -50,  -62,  -11, -186,  -22,   41,
      26,   18,   35,   42,   15,   47,    0,   -4,
      21,   58,   50,   79,   69,   41,   56,   44,
      43,   51,   63,   75,   71,   63,   61,   36,
      62,   51,   61,   78,   81,   67,   54,   57,
      41,   60,   65,   62,   55,   70,   77,   50,
      60,   67,   64,   55,   66,   62,   80,   59,
      29,   48,   43,   46,   55,   33,   25,   38
  },
  {  // rook
       2,    4,  -40,  -22,  -31,   -1,  -15,  -24,
     -16,  -52,    2,   18,   26,   25,  -47,   -4,
     -34,    0,  -14,   15,   49,   38,   32,  -20,
     -56,  -34,  -24,  -13,   -1,    6,  -17,  -18,
     -67,  -44,  -45,  -39,  -37,  -32,  -40,  -51,
     -57,  -45,  -63,  -59,  -36,  -41,  -35,  -41,
     -61,  -38,  -50,  -41,  -36,  -39,   -5,  -86,
     -38,  -33,  -28,  -18,  -10,  -19,  -43,  -15
  },
  {  // queen
     374,  410,  392,  389,  431,  403,  384,  372,
     405,  361,  384,  395,  370,  395,  377,  421,
     391,  409,  395,  440,  433,  454,  415,  430,
     404,  413,  410,  393,  418,  429,  431,  438,
     430,  407,  418,  412,  428,  438,  429,  429,
     432,  441,  428,  435,  431,  444,  444,  424,
     435,  437,  454,  450,  459,  461,  466,  425,
     439,  424,  436,  448,  434,  395,  424,  428
  },
  {  // king
       7,  173,  111,   87,   74,  228,  402,   81,
      67,   -8,  -10,  -67,  -24,  149,    5,   71,
       6,   28,  -53,  -82,    7,   10,   17,  -63,
    -109,   22,    2,   -1,   17,   43,    1, -129,
    -116,   -4,  -11,  -47,  -38,   17,    5,  -70,
     -58,   12,  -21,  -46,  -42,  -32,    0,  -56,
      40,   -5,  -20,  -59,  -54,  -25,   20,   14,
     -19,   32,   17,  -89,  -18,  -10,   49,   25
  }
};

static constexpr int psqt_eg[6][64] = {
  {  // pawn
       0,    0,    0,    0,    0,    0,    0,    0,
      25,   74,   60,   31,   14,   70,   82,   33,
      18,   38,   23,   19,   12,   20,   27,   13,
      16,   18,   10,   -2,   -2,    1,    8,    5,
      10,   17,   -5,   -4,   -9,   -3,    2,   -1,
       3,   12,    5,   15,   14,   13,   -6,   -5,
      12,   18,   15,   23,   28,   21,    3,   -6,
       0,    0,    0,    0,    0,    0,    0,    0
  },
  {  // knight
     -38,  -53,  -25,  -32,  -47,   -4,  -65,  -72,
     -54,  -33,  -27,  -35,  -24,  -49,  -39,  -57,
     -46,  -33,   -9,  -21,  -35,  -38,  -32,  -51,
     -37,  -28,   -5,   -5,   16,  -19,  -22,  -46,
     -55,  -38,  -15,   -7,   -8,  -20,  -42,  -43,
     -67,  -47,  -35,  -17,  -28,  -37,  -54,  -64,
     -87,  -56,  -54,  -48,  -49,  -65,  -54,  -59,
     -89,  -92,  -58,  -53,  -54,  -64,  -76,  -49
  },
  {  // bishop
      -6,    5,   21,   -4,   -7,   34,    5,  -27,
     -24,   -2,  -18,  -12,    2,  -23,  -15,  -21,
      -2,  -18,  -10,  -18,  -15,   -3,  -16,  -15,
     -31,  -11,  -16,   -8,  -11,   -8,  -19,  -17,
     -49,  -19,  -13,  -16,  -16,  -14,  -19,  -36,
     -28,  -36,  -23,  -15,   -6,  -29,  -37,  -20,
     -47,  -49,  -40,  -29,  -34,  -41,  -42,  -56,
     -42,  -38,  -39,  -34,  -45,  -27,  -41,  -33
  },
  {  // rook
      85,   89,  107,   99,  105,   95,   96,   95,
      98,  110,   99,   96,   91,   83,  102,   91,
      99,   84,   95,   85,   69,   77,   81,   85,
      97,   94,   91,   82,   79,   77,   90,   80,
      94,   85,   87,   85,   80,   84,   87,   84,
      72,   71,   84,   82,   64,   76,   72,   64,
      59,   59,   66,   66,   62,   66,   41,   71,
      66,   64,   70,   64,   57,   68,   75,   45
  },
  {  // queen
    -108, -114, -102,  -88, -102,  -93,  -94,  -83,
    -123,  -91,  -67,  -81,  -52,  -62,  -94,  -96,
    -119, -110,  -82, -106,  -85,  -92,  -85, -113,
    -129, -126,  -95,  -67,  -68,  -87,  -86, -102,
    -174, -123, -123,  -67, -119, -110, -104, -114,
    -178, -192, -144, -176, -145, -142, -156, -136,
    -243, -186, -220, -197, -220, -216, -265, -172,
    -223, -187, -212, -217, -178, -205, -212, -167
  },
  {  // king
     -25,   44,   74,   73,   82,   77,   11, -107,
     -20,  103,  117,  131,  109,   77,   70,    5,
      66,  100,  128,  123,   85,  101,  102,   71,
      89,   93,  100,   94,   94,   93,   97,   81,
      83,   84,   97,  109,  105,   88,   79,   65,
      50,   69,   84,   99,   96,   88,   69,   56,
       7,   55,   74,   83,   82,   72,   51,   22,
     -24,   14,   47,   66,   25,   33,   13,  -24
  }
};
// clang-format on


// clang-format on


// The two tables above packed into one, S117, which is what the accumulator
// hooks below read: one load and one add per piece where there were two. The
// plain tables stay the source of truth -- tools/tuner writes them and
// tools/tuner_layout.hpp reads them -- and this one is derived at compile time,
// so the two cannot disagree.
static constexpr std::array<std::array<score_t, 64>, 6> psqt_score = [] {
  std::array<std::array<score_t, 64>, 6> packed{};
  for (int type = 0; type < 6; ++type) {
    for (int square = 0; square < 64; ++square) {
      packed[type][square] =
          make_score(psqt_mg[type][square], psqt_eg[type][square]);
    }
  }
  return packed;
}();

// The sum of the fifteen largest of 64 values, none of them negative.
static constexpr int fifteen_largest(const int (&values)[64])
{
  bool taken[64] = {};
  int sum = 0;

  for (int k = 0; k < 15; ++k) {
    int best = -1;

    for (int square = 0; square < 64; ++square) {
      if (!taken[square] && (best < 0 || values[square] > values[best])) {
        best = square;
      }
    }

    taken[best] = true;
    sum += values[best];
  }

  return sum;
}


// How far board->psqt reaches in one half, over every state make_move and
// unmake_move pass it through and not only the positions evaluate() reads.
//
// load_FEN accepts one king and at most fifteen other men a colour
// (src/bitboard.cpp, its checks 6a and 6b), and no legal move adds a man. The
// hooks change the sum one man at a time: make_move_impl() takes a captured
// man off before the mover lands, every move -- the mover's and a castling
// rook's -- is the man off one square and then on another (move_piece()), and
// a promotion is the pawn off and the new piece on; unmake_move_impl()
// reverses them in the same shape. So every state holds at most one king and
// fifteen other men a colour, each colour's men on distinct squares: among
// them a pawn on its eighth rank while a promotion is made or undone, which is
// why the pawn's cells on ranks 1 and 8 are read with every other cell.
//
// White's men add their entries and Black's subtract theirs at the mirrored
// square (eval_add_piece()). For each square take the highest entry of the
// five tables, or 0, and the lowest negated, or 0. White's fifteen men at
// most, on distinct squares, add no more than the fifteen largest of the
// first and no less than minus the fifteen largest of the second; Black's, on
// distinct mirrored squares, lie in the same range and are subtracted. Each
// king adds at most its table's highest entry or 0 and at least its lowest or
// 0. Every subset of the men stays in those ranges, so the bound holds for
// every state of the sum. Until S368 it was 15 times the five tables' spread,
// every man on the one widest entry.
static constexpr int psqt_reach(const int (&table)[6][64])
{
  int king_high = 0;
  int king_low = 0;
  int highest[64] = {};
  int lowest[64] = {};

  for (int square = 0; square < 64; ++square) {
    king_high = std::max(king_high, table[5][square]);
    king_low = std::min(king_low, table[5][square]);

    for (int type = 0; type < 5; ++type) {
      highest[square] = std::max(highest[square], table[type][square]);
      lowest[square] = std::max(lowest[square], -table[type][square]);
    }
  }

  return (king_high - king_low) + fifteen_largest(highest) +
         fifteen_largest(lowest);
}

// The packed sum is exact only while each half of it fits 16 bits. A refit
// that breaks it fails here, at compile time, instead of wrapping one half
// into the other at run time. Until S368 the bound was 32 times the largest
// entry of either half, 21152 at its parent, where this reads 8781.
static constexpr int psqt_bound =
    std::max(psqt_reach(psqt_mg), psqt_reach(psqt_eg));
static_assert(psqt_bound <= 32767,
              "a piece-square sum can overflow a packed score's 16-bit half");


// A black piece is worth what the same white piece would be worth on the
// vertically mirrored square, and xor 56 is that mirror: it flips the rank bits
// of the index and leaves the file alone.
//
// The hooks come in two forms, S253. make_move's helpers know the piece's
// colour at compile time, and the `Side` form takes it from there: one branch
// fewer and half the code at each inlined copy -- make_move_impl makes eight
// hook calls and is instantiated for both colours, so sixteen copies -- which
// is what lets every copy be inlined. Forced (CHESSO_ALWAYS_INLINE) because
// src/bitboard.cpp sits at gcc 13.3's inline-unit-growth limit: on the plain
// hint gcc left eight of those copies out of line, more whenever the unit
// grew, so a generator change was timed on the inliner's budget and not on its
// own cost (S020).
template <color_t Side>
CHESSO_ALWAYS_INLINE inline void eval_add_piece(board_t* board,
                                                piece_t piece,
                                                index_t square)
{
  assert((piece < B_PAWN) == (Side == WHITE));

  if constexpr (Side == WHITE) {
    board->material += piece_value[piece];
    board->psqt += psqt_score[piece][square];
    board->phase += phase_value[piece];
  } else {
    const int type = piece - B_PAWN;
    const index_t mirrored = square ^ 56;

    board->material -= piece_value[type];
    board->psqt -= psqt_score[type][mirrored];
    board->phase += phase_value[type];
  }
}


template <color_t Side>
CHESSO_ALWAYS_INLINE inline void eval_remove_piece(board_t* board,
                                                   piece_t piece,
                                                   index_t square)
{
  assert((piece < B_PAWN) == (Side == WHITE));

  if constexpr (Side == WHITE) {
    board->material -= piece_value[piece];
    board->psqt -= psqt_score[piece][square];
    board->phase -= phase_value[piece];
  } else {
    const int type = piece - B_PAWN;
    const index_t mirrored = square ^ 56;

    board->material += piece_value[type];
    board->psqt += psqt_score[type][mirrored];
    board->phase -= phase_value[type];
  }
}


CHESSO_ALWAYS_INLINE inline void eval_add_piece(board_t* board,
                                                piece_t piece,
                                                index_t square)
{
  if (piece < B_PAWN) {
    eval_add_piece<WHITE>(board, piece, square);
  } else {
    eval_add_piece<BLACK>(board, piece, square);
  }
}


CHESSO_ALWAYS_INLINE inline void eval_remove_piece(board_t* board,
                                                   piece_t piece,
                                                   index_t square)
{
  if (piece < B_PAWN) {
    eval_remove_piece<WHITE>(board, piece, square);
  } else {
    eval_remove_piece<BLACK>(board, piece, square);
  }
}


// Rebuilds all three from the bitboards. Needed once when a position is loaded,
// and by the assertion that checks the incremental path has not drifted.
inline void eval_refresh(board_t* board)
{
  board->material = 0;
  board->psqt = 0;
  board->phase = 0;

  for (index_t square = 0; square < 64; ++square) {
    const piece_t piece = board->squares[square];
    if (piece != EMPTY) { eval_add_piece(board, piece, square); }
  }
}
