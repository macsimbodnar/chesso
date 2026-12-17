#define DOCTEST_CONFIG_IMPLEMENT_WITH_MAIN
#include <doctest.h>
#include <algorithm>
#include <array>
#include <cctype>
#include <cmath>
#include <cstdint>
#include <cstdlib>
#include <cstring>
#include <memory>
#include <random>
#include <string>
#include <utility>
#include <vector>
#include "bitboard.hpp"
#include "correction_history.hpp"
#include "data_structures.hpp"
#include "eval_tables.hpp"
#include "evaluation.hpp"
#include "search.hpp"
#include "search_params.hpp"
#include "test_helpers.hpp"
#include "transposition_table.hpp"


static game_t game;
static game_t mirrored;

// S099's mirror case: a correction table and the search state that carries it
// into search_corrected_eval_probe(). Static because the state is 1.4 MiB; the
// table keeps it company.
static pawn_correction_t mirror_correction;
static search_state_t mirror_state;


// A board as 64 characters in board-index order -- 0 is a8 and 63 is h1, which
// is the order a FEN writes its ranks -- turned into a FEN with the four
// trailing fields at their neutral settings: no castling rights, no en passant
// square, and two clocks a load will accept. '\0' is an empty square.
//
// Only the placement and the side to move are varied by the caller, because
// those are the two fields evaluate() reads.
static std::string placement_to_fen(const std::array<char, 64>& squares,
                                    char side_to_move)
{
  std::string fen;
  int empty = 0;

  for (index_t square = 0; square < 64; ++square) {
    if (squares[square] == '\0') {
      empty++;
    } else {
      if (empty > 0) {
        fen += static_cast<char>('0' + empty);
        empty = 0;
      }

      fen += squares[square];
    }

    if ((square % 8) == 7) {
      if (empty > 0) {
        fen += static_cast<char>('0' + empty);
        empty = 0;
      }

      if (square != 63) { fen += '/'; }
    }
  }

  fen += ' ';
  fen += side_to_move;
  fen += " - - 0 1";

  return fen;
}


struct eval_fixture_t
{
  eval_fixture_t()
  {
    initialize_game_const_data(&game);
    initialize_game_const_data(&mirrored);
  }
};


// NOTE ON STYLE
//
// These are written as invariants - symmetry and ordering - rather than as
// expected score values, so that they keep their meaning when evaluate() grows
// piece-square tables or is replaced by a network. The only two assertions
// pinned to today's material-only numbers are marked ANCHOR and have to be
// revisited whenever the evaluation changes.


TEST_SUITE("evaluation: score")
{
  // search.cpp's `#define MATE_MIN 48000`, which is not exported. Pinned here
  // rather than shared, the way tests/test_search.cpp pins this bound and
  // MATE_MAX beside it, so that moving it is a visible disagreement instead of
  // a silent agreement.
  static constexpr int MATE_MIN_LOCAL = 48000;

  // The strongest property an evaluation has: mirroring the board and swapping
  // both colours must negate the score exactly. A one-sided term, a wrong
  // sign, or a table indexed from the wrong side all show up here.
  TEST_CASE_FIXTURE(eval_fixture_t, "colour symmetry over every test position")
  {
    size_t checked = 0;

    for (const std::string& fen : all_test_fens()) {
      const std::string flipped = mirror_fen(fen);

      REQUIRE_MESSAGE(load_FEN(fen, &game), ("FEN: " + fen));
      REQUIRE_MESSAGE(load_FEN(flipped, &mirrored),
                      ("mirrored FEN: " + flipped + " from " + fen));

      const int score = evaluate(&game.board);
      const int mirrored_score = evaluate(&mirrored.board);

      // evaluate() answers from the side to move's point of view, and
      // mirror_fen() swaps the side to move along with the colours. The two
      // therefore agree rather than negate: the same player, looking at the
      // same position, has to reach the same number.
      REQUIRE_MESSAGE(score == mirrored_score,
                      ("FEN: " + fen + "\nmirror: " + flipped));
      checked++;
    }

    REQUIRE(checked > 100);
  }

  // INV-5 through S099's pawn correction: the corrected score of a mirrored
  // position agrees with the original's and does not negate. A search scores
  // a position and its mirror from the side to move's point of view, so it
  // hands the table the same difference for both; each goes into its own side
  // to move's slot for its own pawn key, and each comes back as the same
  // number added to the same raw score. A correction applied or learned from
  // White's point of view -- negated for Black anywhere on the way -- makes
  // the two disagree by twice the correction.
  //
  // The differences are mechanical, a sign and a size that vary by position,
  // so both signs are exercised; the floor below is what says the correction
  // was not 0 throughout, which would make agreement vacuous.
  //
  // Mutation: CH11_read_negated_for_black.
  TEST_CASE_FIXTURE(eval_fixture_t,
                    "a mirrored position reads the same corrected score")
  {
    mirror_state.pawn_correction = &mirror_correction;

    size_t checked = 0;
    size_t moved = 0;

    for (const std::string& fen : all_test_fens()) {
      const std::string flipped = mirror_fen(fen);

      REQUIRE_MESSAGE(load_FEN(fen, &game), ("FEN: " + fen));
      REQUIRE_MESSAGE(load_FEN(flipped, &mirrored),
                      ("mirrored FEN: " + flipped + " from " + fen));

      // Different sides to move, so the two never share a slot.
      REQUIRE(game.board.active_color != mirrored.board.active_color);

      const int raw = evaluate(&game.board);
      const int mirrored_raw = evaluate(&mirrored.board);

      // The case above, restated as this one's precondition.
      REQUIRE_MESSAGE(raw == mirrored_raw, ("FEN: " + fen));

      const int sign = (checked % 2 == 0) ? 1 : -1;
      const int diff = sign * (30 + static_cast<int>(checked % 40));

      correction_reset(&mirror_correction);

      for (int i = 0; i < 4; ++i) {
        correction_update(&mirror_correction, game.board.active_color,
                          game.board.pawn_hash, diff, 6);
        correction_update(&mirror_correction, mirrored.board.active_color,
                          mirrored.board.pawn_hash, diff, 6);
      }

      const int corrected =
          search_corrected_eval_probe(&mirror_state, &game.board, raw);
      const int mirrored_corrected = search_corrected_eval_probe(
          &mirror_state, &mirrored.board, mirrored_raw);

      REQUIRE_MESSAGE(corrected == mirrored_corrected,
                      ("FEN: " + fen + "\nmirror: " + flipped));

      if (corrected != raw) { moved++; }
      checked++;
    }

    REQUIRE(checked > 100);
    REQUIRE(moved == checked);
  }

  // Both cases below asserted exactly 0 until S027 added the tempo term, and
  // that number stopped being the right one the moment the engine started
  // believing the move is worth something. The start position is symmetric in
  // material, in structure and in every square either side stands on -- but not
  // in whose turn it is, so a term about the turn is precisely the term that
  // does not cancel here.
  //
  // What the pair was protecting is that *nothing else* separates the two
  // sides, and that is what they assert now: each side, on move, gets the same
  // number, and that number is the tempo bonus alone. Re-targeted rather than
  // deleted or special-cased -- the assertion is still exact, and a term that
  // unbalanced a symmetric position would fail it as loudly as before.
  //
  // With a full set of pieces the phase is GAME_PHASE_MAX, so the taper is the
  // middlegame weight exactly and no arithmetic is restated here. The phase is
  // asserted rather than assumed, because if it were anything else the expected
  // value would be wrong in a way that reads as right.
  TEST_CASE_FIXTURE(eval_fixture_t, "the start position is balanced")
  {
    REQUIRE(load_FEN(DEFAULT_POSITION, &game));
    REQUIRE_EQ(game_phase(&game.board), GAME_PHASE_MAX);
    REQUIRE_EQ(evaluate(&game.board), tempo_mg);
  }

  TEST_CASE_FIXTURE(eval_fixture_t, "a mirrored start position is balanced")
  {
    // Same material, black to move. Still symmetric, so still worth exactly
    // what it was worth to White above: the two cases together are the
    // property, that a symmetric position is the same number to whoever is on
    // move.
    REQUIRE(load_FEN("rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR b KQkq - 0 1",
                     &game));
    REQUIRE_EQ(game_phase(&game.board), GAME_PHASE_MAX);
    REQUIRE_EQ(evaluate(&game.board), tempo_mg);
  }

  TEST_CASE_FIXTURE(eval_fixture_t,
                    "score is from the side to move's point of view")
  {
    // The same position, read by each side in turn. White is a whole queen up,
    // so it is winning for White and losing for Black, and the number has to
    // change sign with the side to move rather than stay put.
    REQUIRE(load_FEN("4k3/8/8/8/8/8/8/3QK3 w - - 0 1", &game));
    const int white_to_move = evaluate(&game.board);
    const int phase = game_phase(&game.board);

    REQUIRE(load_FEN("4k3/8/8/8/8/8/8/3QK3 b - - 0 1", &game));
    const int black_to_move = evaluate(&game.board);

    REQUIRE(white_to_move > 0);
    REQUIRE(black_to_move < 0);

    // This was `white_to_move == -black_to_move` until S027 added the tempo
    // term, and that stopped being true of the evaluation rather than of this
    // position: every term that reads the board negates with the side to move,
    // and the bonus for having the move is added to whoever has it, so the two
    // scores are P + tempo and -P + tempo. Their *sum* is what the old equality
    // was really claiming, and it is what is claimed now -- everything that
    // reads the board cancels in it and twice the bonus is left.
    //
    // The queen alone is a small share of GAME_PHASE_MAX, so the taper is
    // mostly the endgame weight and neither weight can be read off this on its
    // own.
    const int tempo =
        ((tempo_mg * phase) + (tempo_eg * (GAME_PHASE_MAX - phase))) /
        GAME_PHASE_MAX;

    REQUIRE_EQ(white_to_move + black_to_move, 2 * tempo);

    // And the mirror image, so a sign error that happens to be symmetric does
    // not slip through.
    REQUIRE(load_FEN("3qk3/8/8/8/8/8/8/4K3 w - - 0 1", &game));
    REQUIRE(evaluate(&game.board) < 0);

    REQUIRE(load_FEN("3qk3/8/8/8/8/8/8/4K3 b - - 0 1", &game));
    REQUIRE(evaluate(&game.board) > 0);
  }

  TEST_CASE_FIXTURE(eval_fixture_t, "removing a piece moves the score")
  {
    struct case_t
    {
      std::string with;
      std::string without;
      int material;
      bool mopup;  // Black's bare king against the piece, mop-up's domain
      std::string title;
    };

    // clang-format off
    const std::vector<case_t> cases = {
      {"4k3/8/8/8/8/8/8/3QK3 w - - 0 1", "4k3/8/8/8/8/8/8/4K3 w - - 0 1", piece_value[4], true,  "white queen"},
      {"4k3/8/8/8/8/8/8/3RK3 w - - 0 1", "4k3/8/8/8/8/8/8/4K3 w - - 0 1", piece_value[3], true,  "white rook"},
      {"4k3/8/8/8/8/8/4P3/4K3 w - - 0 1","4k3/8/8/8/8/8/8/4K3 w - - 0 1", piece_value[0], false, "white pawn"},
    };
    // clang-format on

    // Against the piece's own fitted value, not against a round number. This
    // used to require the delta to clear 100 and that was a proxy for "material
    // is priced": it passed while a pawn happened to evaluate above a hundred
    // and failed at 89 the moment S027's passed pawn term took some of it back,
    // which says nothing about whether material is priced.
    //
    // Bounding the delta on both sides is the stronger statement, and it is the
    // one the case is for. A piece has to be worth its material to within what
    // the positional terms can say about one square, so a term that quietly
    // doubled a queen fails here as loudly as one that zeroed it. The old form
    // caught neither.
    constexpr int POSITIONAL_ROOM = 150;

    // S124's mop-up, shipped by S369, adds a share of its own wherever a bare
    // king faces men and no pawn: the queen's and the rook's positions here.
    // That share is neither the piece's material nor what the positional terms
    // make of its square, so it is taken out before the bound is read,
    // computed from endgame_family_counts() and the shipped arrays as "mop-up
    // is live at the shipped weights" computes it, and that case holds it.
    // Before S369 it was zero and the subtraction changed nothing. The
    // precondition is that the share is there exactly where the case says
    // mop-up's domain is.
    for (const case_t& test : cases) {
      REQUIRE(load_FEN(test.with, &game));
      const int with = evaluate(&game.board);

      endgame_family_t family;
      endgame_family_counts(&game.board, &family);
      int mopup_mg_sum = 0;
      int mopup_eg_sum = 0;
      bool in_domain = false;
      for (int f = 0; f < MOPUP_FEATURE_COUNT; ++f) {
        REQUIRE_MESSAGE(family.mopup[BLACK][f] == 0, test.title);
        in_domain = in_domain || (family.mopup[WHITE][f] != 0);
        mopup_mg_sum += family.mopup[WHITE][f] * mopup_mg[f];
        mopup_eg_sum += family.mopup[WHITE][f] * mopup_eg[f];
      }
      REQUIRE_MESSAGE(in_domain == test.mopup, test.title);
      const int phase = game_phase(&game.board);
      const int share = static_cast<int>(std::lround(
          (static_cast<double>(mopup_mg_sum) * phase +
           static_cast<double>(mopup_eg_sum) * (GAME_PHASE_MAX - phase)) /
          GAME_PHASE_MAX));

      REQUIRE(load_FEN(test.without, &game));
      const int without = evaluate(&game.board);

      REQUIRE_MESSAGE(
          std::abs((with - without - share) - test.material) <= POSITIONAL_ROOM,
          test.title);
    }
  }

  // S124's mop-up, shipped by S369: the shipped weights reach
  // evaluate_cheap(), signed for the side with men. Each pair moves the lone
  // king and nothing else, the same side to move, so stage one's pair moves by
  // that king's table entry and mop-up's share alone -- no pawn is on the
  // board, LONE picks no cell, and material and tempo are the same -- and the
  // expectation is computed here from endgame_family_counts() and the shipped
  // arrays, not read off a run. Two truncating divisions separate the
  // measured difference from that real number by under 2. The precondition
  // is that mop-up's share outruns them: at 4 or more it does, and then a
  // mop-up left out, or signed for the lone king, reads at least 2 from the
  // expectation and fails. Each pair is played for both colours, so a sign
  // read White-relative where it should be the side with men's fails on one
  // of them. The KBN pair moves the corner count too.
  TEST_CASE_FIXTURE(eval_fixture_t,
                    "mop-up is live at the shipped weights, signed for the "
                    "side with men")
  {
    struct case_t
    {
      std::string from;
      std::string to;
      int side;  // the side with men
      std::string title;
    };

    // clang-format off
    const std::vector<case_t> cases = {
      {"4k3/8/8/8/8/8/8/3RK3 w - - 0 1", "8/8/8/4k3/8/8/8/3RK3 w - - 0 1", WHITE, "KRvK, e8 to e5"},
      {"3rk3/8/8/8/8/8/8/4K3 b - - 0 1", "3rk3/8/8/8/4K3/8/8/8 b - - 0 1", BLACK, "KvKR, e1 to e4"},
      {"4k3/8/8/8/8/8/8/3QK3 w - - 0 1", "8/8/8/4k3/8/8/8/3QK3 w - - 0 1", WHITE, "KQvK, e8 to e5"},
      {"3qk3/8/8/8/8/8/8/4K3 b - - 0 1", "3qk3/8/8/8/4K3/8/8/8 b - - 0 1", BLACK, "KvKQ, e1 to e4"},
      {"8/8/8/8/8/4K3/6k1/2NB4 w - - 0 1", "8/8/8/4k3/8/4K3/8/2NB4 w - - 0 1", WHITE, "KBNvK, g2 to e5"},
      {"2nb4/6K1/4k3/8/8/8/8/8 b - - 0 1", "2nb4/8/4k3/8/4K3/8/8/8 b - - 0 1", BLACK, "KvKBN, g7 to e4"},
    };
    // clang-format on

    for (const case_t& test : cases) {
      const int lone = 1 - test.side;
      int squares[2];
      int counts[2][MOPUP_FEATURE_COUNT];
      int white_relative[2];
      int phase = 0;

      for (int i = 0; i < 2; ++i) {
        REQUIRE_MESSAGE(load_FEN(i == 0 ? test.from : test.to, &game),
                        test.title);
        endgame_family_t family;
        endgame_family_counts(&game.board, &family);
        for (int f = 0; f < MOPUP_FEATURE_COUNT; ++f) {
          counts[i][f] = family.mopup[test.side][f];
          REQUIRE_MESSAGE(family.mopup[lone][f] == 0, test.title);
        }
        squares[i] = get_lsb_index(
            game.board.bitboards[(lone == WHITE) ? W_KING : B_KING]);
        const int stm = (game.board.active_color == WHITE) ? 1 : -1;
        white_relative[i] = stm * evaluate_cheap(&game.board);
        phase = game_phase(&game.board);
      }

      // The lone king's table entry, mirrored and negated for Black as the
      // accumulators read it, and mop-up's share, signed for the side with men.
      const int lone_sign = (lone == WHITE) ? 1 : -1;
      const int men_sign = (test.side == WHITE) ? 1 : -1;
      auto table = [&](const int (&psqt)[6][64], int square) {
        return psqt[W_KING][(lone == WHITE) ? square : (square ^ 56)];
      };
      const int psqt_mg_delta =
          lone_sign * (table(psqt_mg, squares[1]) - table(psqt_mg, squares[0]));
      const int psqt_eg_delta =
          lone_sign * (table(psqt_eg, squares[1]) - table(psqt_eg, squares[0]));
      int mopup_mg_delta = 0;
      int mopup_eg_delta = 0;
      bool moved = false;
      for (int f = 0; f < MOPUP_FEATURE_COUNT; ++f) {
        const int delta = counts[1][f] - counts[0][f];
        moved = moved || (delta != 0);
        mopup_mg_delta += men_sign * delta * mopup_mg[f];
        mopup_eg_delta += men_sign * delta * mopup_eg[f];
      }

      const auto tapered = [&](int mg, int eg) {
        return (static_cast<double>(mg) * phase +
                static_cast<double>(eg) * (GAME_PHASE_MAX - phase)) /
               GAME_PHASE_MAX;
      };
      const double expected = tapered(psqt_mg_delta + mopup_mg_delta,
                                      psqt_eg_delta + mopup_eg_delta);
      const double share = tapered(mopup_mg_delta, mopup_eg_delta);

      // The preconditions: the pair moves a mop-up count, and its share
      // outruns the two truncations.
      REQUIRE_MESSAGE(moved, test.title);
      REQUIRE_MESSAGE(std::abs(share) >= 4.0, test.title);

      const int measured = white_relative[1] - white_relative[0];
      CHECK_MESSAGE(std::abs(measured - expected) < 2.0, test.title);
    }
  }

  // ANCHOR: pinned to today's numbers. Every value here is material plus what
  // the positional terms make of the one square the piece is standing on, so
  // editing any constant they read moves them and this test is what makes that
  // deliberate rather than accidental.
  //
  // It did its job at S028: the tuned tables moved all five and the suite said
  // so. It did it again at S034, when mobility became part of the score, and
  // again at S027 when the fitted king safety weights landed -- the pawn, the
  // rook and the queen moved and the knight, the bishop and the bare kings did
  // not. S027's passed pawn weights then moved the pawn alone, 104 to 89: it is
  // the only case here with a pawn on the board, that pawn is passed because
  // there are no enemy pawns anywhere, and at phase 0 it collects
  // passed_pawn_eg[0] = -15 and nothing else. The pawn structure weights then
  // moved the same case alone again, 89 to 88: that pawn is also isolated, with
  // no own pawn on the d or the f file, and nothing attacks e3, which would not
  // make it backward since S125's close but isolated_backward, so it collects
  // pawn_structure_eg[isolated] = -1 once. Those
  // three are positions where king_safety_features() reports the same nine
  // counts for both colours, so the term cancels in the difference the score is
  // built from rather than being absent from it.
  //
  // The values below were recomputed by a second implementation of evaluate()
  // written for the purpose -- one that walks the rays by hand rather than
  // through the magic tables -- and not read off the engine, because an anchor
  // copied from the thing it anchors asserts nothing.
  //
  // S065's fit then moved five of the six at once, which is what a fit over 827
  // constants does. The queen is the one to read carefully: 1101 to 715 is not
  // a claim that she lost 386 centipawns of value. DEC-059 re-anchored her,
  // subtracting 432 from QUEEN and adding it back to all 128 of her squares,
  // which tuner.cpp documents as the same evaluation ("degenerate on purpose")
  // -- six of these seven positions came out identical either way and this one
  // moved by one centipawn, 716 to 715, on a truncation that crosses zero. A
  // fitted material value only means anything together with its own tables.
  //
  // S076's refit on the deduplicated corpus moved five of the six again -- 125,
  // 211, 279, 509, 715 to 135, 244, 325, 563, 787, the bare kings still
  // cancelling -- and every one of the five went **up** while `PAWN` fell by 1
  // and `BISHOP` rose by 2. That is the same degeneracy read from the other
  // side: what moved is the piece-square tables these pieces stand on, not the
  // material defines. Each value below was re-derived by the second
  // implementation, and matched the engine on all ten of its cases before any
  // of them was pasted here. Re-targeted, not relaxed: the assertion is the
  // same exact equality it always was.
  //
  // S083's refit on S082's pool moved five of the six once more -- to 99, 276,
  // 355, 585 and 984 -- with the queen re-anchored by DEC-059's form before the
  // paste (DEC-307): the fit's queen on d1 read 983 against its own `QUEEN` of
  // 710, a residual of 273 past POSITIONAL_ROOM, so 273 was moved from her 128
  // squares into `QUEEN` (983), and the same position reads 984, the one
  // centipawn of a tapered sum crossing zero. Re-derived by the script on the
  // header that was pasted, after it reproduced all ten at S076's weights.
  //
  // S135's piece placement fit, an `--only piece_placement` paste, moved one:
  // the rook on d1, 585 to 583, through the rook on an open file alone (mg 23,
  // eg -4, at the position's phase 2); the other five positions carry none of
  // the placement counts. Re-derived by the script on the pasted header after
  // it reproduced all ten at S083's weights.
  //
  // S121's mobility table, an `--only mobility` paste over its count (enemy
  // pawn attacks excluded, the pin rule), moved four: the knight on b1 276 to
  // 283, the bishop on c1 355 to 353, the rook on d1 583 to 590 and the queen
  // on d1 984 to 1021, each through its own cell of the fitted table; the
  // pawn and the bare kings carry no mobility. Re-derived by the script on the
  // pasted header after it reproduced all ten at the identity table
  // (adocs/data/S121_goldens.txt).
  //
  // S123's passed pawn family, the screen's ABC fit pasted over arrays that
  // landed at zero, moved one: the pawn on e2, 99 to 109, the one case here
  // with a pawn -- a passer on its own second rank, free and safe, its own
  // king two from e3 and the enemy king five. Re-derived by the script on the
  // pasted header after it reproduced all ten at the landing
  // (adocs/data/S123_goldens.txt).
  //
  // S125's pawn structure family, the screen's 02567 fit pasted over the three
  // flats and arrays that landed at zero, moved one: the pawn on e2, 109 to
  // 107, the one case here with a pawn -- isolated, on the e file, weak and
  // unopposed. Re-derived by the script on the pasted header after it
  // reproduced all ten at the landing (adocs/data/S125_goldens.txt).
  //
  // S122's king safety family, DEC-353's 1245 fit pasted over arrays that
  // landed at zero and a curve at its seed, moved two: the rook on d1, 590 to
  // 585, and the queen on d1, 1021 to 1023. Each white piece bears on e8's
  // zone, d7 and d8, which no black man defends, so Black's king has two weak
  // squares and its curve reads the attacker and the incidences; the queen
  // also has three safe checks, a4, h5 and e2. The other four positions give
  // both kings the same curve input, the constant alone, so the two T cancel.
  // Re-derived by the script on the pasted header after it reproduced all ten
  // at the landing (adocs/data/S122_goldens.txt).
  //
  // S124's mop-up, shipped by S369 with every cell at F, moved two: the rook
  // on d1, 585 to 820, and the queen on d1, 1023 to 1358. Black's king stands
  // alone on e8 against two and four phase units and no pawn, mop-up's
  // domain, its centre count 3 and the kings' 7. The script models S124's
  // family since S369 and reproduced all ten at 97d86ff's weights first
  // (adocs/data/S369_goldens.txt).
  //
  // S126's refit, every shipped constant fitted at once (the T0 fit, DEC-387),
  // moved five: the pawn on e2 107 to 106, the knight on b1 283 to 254, the
  // bishop on c1 353 to 314, the rook on d1 820 to 777 and the queen on d1
  // 1358 to 1347; the bare kings stay 0. Re-derived by the script on the
  // pasted tree after it reproduced all ten at 20a120a's weights
  // (adocs/data/S126_goldens.txt).
  //
  // Symmetry and ordering say nothing about what a piece is actually worth:
  // every one of these values can be changed without moving any other
  // assertion in this file, and a wrong one costs games rather than crashes.
  //
  // GOLDEN (DEC-142): evaluate() of six one-piece positions, White to move, at
  // the shipped weights -- what one piece plus its tables is worth.
  // Re-derive: python3 adocs/data/S192_anchors.py. Moves legitimately on: a
  // refit; an evaluation term added or changed, which is a new field in every
  // case of the script and in its score(), written from src/evaluation.cpp's
  // prose and never by calling the engine.
  // Margin: exact. Property beside it: "the lazy shortcut cannot change a
  // decision", which holds over the whole corpus and does not move with a fit.
  TEST_CASE_FIXTURE(eval_fixture_t, "each piece is worth what the tables say")
  {
    struct case_t
    {
      std::string fen;
      int score;
      std::string title;
    };

    // clang-format off
    const std::vector<case_t> cases = {
      {"4k3/8/8/8/8/8/4P3/4K3 w - - 0 1", 106, "pawn on e2"},
      {"4k3/8/8/8/8/8/8/1N2K3 w - - 0 1", 254, "knight on b1"},
      {"4k3/8/8/8/8/8/8/2B1K3 w - - 0 1", 314, "bishop on c1"},
      {"4k3/8/8/8/8/8/8/3RK3 w - - 0 1", 777, "rook on d1"},
      {"4k3/8/8/8/8/8/8/3QK3 w - - 0 1", 1347, "queen on d1"},
      {"4k3/8/8/8/8/8/8/4K3 w - - 0 1",     0, "bare kings cancel"},
    };
    // clang-format on

    for (const case_t& test : cases) {
      REQUIRE_MESSAGE(load_FEN(test.fen, &game), test.title);
      REQUIRE_MESSAGE(evaluate(&game.board) == test.score, test.title);
    }
  }

  // The lazy shortcut is sound only while the expensive terms cannot move the
  // score by more than LAZY_EVAL_MARGIN. That is a claim about every position,
  // not about the ten someone thought of, so it is asserted over the whole
  // corpus. S034.
  //
  // The margin is a bound on the sum of those terms and not on each of them,
  // which is why evaluate_expensive() clamps once over the total. Two terms
  // each bounded by the margin can correct by twice it between them, and the
  // shortcut is unsound the moment that happens.
  //
  // 150 was chosen from mobility's distribution alone -- 149084 self-play
  // positions, p99 81, maximum 143 -- before king safety existed. King safety
  // shares that budget now and its weights are fitted, so the number is no
  // longer the one it was chosen against: tools/eval_spread over all 1490839
  // positions reports the combined correction at p99 128, p99.9 178 and a
  // maximum of 330, clamped on 0.365 % of them against mobility's own 0.104 %.
  //
  // That is truncation, not unsoundness. The clamp is what makes the bound true
  // by construction, so the shortcut stays sound at any margin and what a small
  // one costs is evaluation accuracy on those positions. Moving it is its own
  // change with its own SPRT -- a larger margin truncates less and fires the
  // shortcut less often, which is two effects in opposite directions. S027.
  TEST_CASE_FIXTURE(eval_fixture_t,
                    "the lazy shortcut cannot change a decision")
  {
    size_t checked = 0;
    int worst = 0;

    for (const std::string& fen : all_test_fens()) {
      REQUIRE_MESSAGE(load_FEN(fen, &game), ("FEN: " + fen));

      const int full = evaluate(&game.board);
      const int cheap = evaluate_cheap(&game.board);
      const int correction = std::abs(full - cheap);

      if (correction > worst) { worst = correction; }

      // A window that contains the score: no shortcut, the exact number.
      REQUIRE_MESSAGE(
          evaluate_lazy(&game.board, full - 1000, full + 1000) == full,
          ("FEN: " + fen));

      // A beta the cheap score already clears by the margin: the shortcut
      // fires. The two things that have to hold of what comes back are that it
      // is still above beta, so the caller takes the same cutoff it would have
      // taken from the exact score, and that it is not above the exact score,
      // because fail-soft propagates it upward as a lower bound on it. Those
      // are the soundness claim; which number the shortcut picks to satisfy
      // them is not. `full >= beta` follows and is not asserted separately.
      const int beta = cheap - LAZY_EVAL_MARGIN;
      const int at_beta = evaluate_lazy(&game.board, beta - 1000, beta);

      REQUIRE_MESSAGE(at_beta >= beta,
                      ("FEN: " + fen + " returned " + std::to_string(at_beta) +
                       " at beta " + std::to_string(beta)));
      REQUIRE_MESSAGE(at_beta <= full,
                      ("FEN: " + fen + " returned " + std::to_string(at_beta) +
                       " against a true " + std::to_string(full)));

      // The same mirrored at alpha, where the number is an upper bound instead.
      const int alpha = cheap + LAZY_EVAL_MARGIN;
      const int at_alpha = evaluate_lazy(&game.board, alpha, alpha + 1000);

      REQUIRE_MESSAGE(at_alpha <= alpha,
                      ("FEN: " + fen + " returned " + std::to_string(at_alpha) +
                       " at alpha " + std::to_string(alpha)));
      REQUIRE_MESSAGE(at_alpha >= full,
                      ("FEN: " + fen + " returned " + std::to_string(at_alpha) +
                       " against a true " + std::to_string(full)));

      checked++;
    }

    REQUIRE(checked > 100);

    // Non-vacuous by construction: if the expensive terms never moved the score
    // at all, every assertion above would hold for a reason that has nothing to
    // do with the margin being right.
    REQUIRE(worst > 0);

    // The widest gap between the exact score and the cheap one over the set,
    // reported and not asserted. `correction <= LAZY_EVAL_MARGIN` used to stand
    // here as a REQUIRE and could not fail: evaluate_expensive() clamps stage
    // two to +/-LAZY_EVAL_MARGIN, so the bound is the clamp restated rather
    // than a property of the terms. The soundness claim is the four
    // evaluate_lazy() assertions above, which do read the shortcut's answers.
    // S193, 2026-09-04_test_review-F05.
    MESSAGE("widest correction over " << checked << " positions: " << worst
                                      << " (clamp " << LAZY_EVAL_MARGIN << ")");
  }

  // A caller that keeps the number instead of only comparing it has to know
  // which of the two it got, because a bound is true on one side of one window
  // and a stored number is read back from other windows. The transposition
  // entry's static evaluation is that caller. S094.
  TEST_CASE_FIXTURE(eval_fixture_t, "the shortcut says when it took one")
  {
    size_t checked = 0;
    size_t exact_runs = 0;
    size_t bound_runs = 0;

    for (const std::string& fen : all_test_fens()) {
      REQUIRE_MESSAGE(load_FEN(fen, &game), ("FEN: " + fen));

      const int full = evaluate(&game.board);
      const int cheap = evaluate_cheap(&game.board);

      // A window that contains the score. The flag says exact and the number
      // is the one evaluate() returns, which is what makes it worth storing.
      bool exact = false;
      const int inside =
          evaluate_lazy(&game.board, full - 1000, full + 1000, &exact);

      REQUIRE_MESSAGE(exact, ("FEN: " + fen));
      REQUIRE_MESSAGE(inside == full, ("FEN: " + fen));
      exact_runs++;

      // Both shortcut branches, and the flag has to be false on each. It is
      // initialised true here on purpose: a function that never wrote it would
      // pass on a variable that happened to start out right.
      const int beta = cheap - LAZY_EVAL_MARGIN;
      exact = true;
      evaluate_lazy(&game.board, beta - 1000, beta, &exact);
      REQUIRE_MESSAGE(!exact, ("FEN: " + fen + " at beta"));

      const int alpha = cheap + LAZY_EVAL_MARGIN;
      exact = true;
      evaluate_lazy(&game.board, alpha, alpha + 1000, &exact);
      REQUIRE_MESSAGE(!exact, ("FEN: " + fen + " at alpha"));
      bound_runs++;

      checked++;
    }

    REQUIRE(checked > 100);

    // Non-vacuous by construction: both answers have to occur, or the case
    // would pass on a flag stuck at either value.
    REQUIRE(exact_runs > 0);
    REQUIRE(bound_runs > 0);
  }

  // The case above is about the decision the caller takes. This one is about
  // the number it carries away, and a shortcut can be right about the first and
  // wrong about the second.
  //
  // The search is fail-soft: quiescence() does `if (stand_pat >= beta) { return
  // stand_pat; }`, so whatever the shortcut returned reaches the parent and the
  // transposition table as a lower bound on the true score, and a later search
  // reads it back as one. What is actually known at that branch is only
  // `full >= cheap - LAZY_EVAL_MARGIN`; the true score can be anywhere up to
  // `cheap + LAZY_EVAL_MARGIN`. Returning `cheap` therefore claims a bound up
  // to LAZY_EVAL_MARGIN centipawns better than anything the shortcut has
  // established -- 184 since S085, 150 before it, and stated symbolically here
  // so the prose cannot go stale behind the constant again, and
  // nothing downstream can tell the difference. Mirrored at alpha, where the
  // number is an upper bound and the error runs the other way. S027.
  TEST_CASE_FIXTURE(eval_fixture_t,
                    "a shortcut return is never better than the truth")
  {
    size_t checked = 0;
    size_t optimistic_at_beta = 0;
    size_t optimistic_at_alpha = 0;

    for (const std::string& fen : all_test_fens()) {
      REQUIRE_MESSAGE(load_FEN(fen, &game), ("FEN: " + fen));

      const int full = evaluate(&game.board);
      const int cheap = evaluate_cheap(&game.board);

      const int beta = cheap - LAZY_EVAL_MARGIN;
      const int lower = evaluate_lazy(&game.board, beta - 1000, beta);

      REQUIRE_MESSAGE(lower <= full,
                      ("FEN: " + fen + " claimed " + std::to_string(lower) +
                       " as a lower bound on " + std::to_string(full)));

      const int alpha = cheap + LAZY_EVAL_MARGIN;
      const int upper = evaluate_lazy(&game.board, alpha, alpha + 1000);

      REQUIRE_MESSAGE(upper >= full,
                      ("FEN: " + fen + " claimed " + std::to_string(upper) +
                       " as an upper bound on " + std::to_string(full)));

      // The positions where returning the cheap score was wrong rather than
      // merely unproven: the expensive terms move the score against the side of
      // the window being answered, so `cheap` sits above the truth at beta and
      // below it at alpha.
      if (full < cheap) { optimistic_at_beta++; }
      if (full > cheap) { optimistic_at_alpha++; }

      checked++;
    }

    REQUIRE(checked > 100);

    // Non-vacuous by construction, and on both sides separately. Every
    // assertion above holds trivially on a corpus where the expensive terms
    // never take the score the wrong way, and it was exactly such a corpus this
    // case was written to rule out -- the counts below are what make it fail on
    // the behaviour it exists to catch rather than merely pass on the fix.
    REQUIRE(optimistic_at_beta > 0);
    REQUIRE(optimistic_at_alpha > 0);
  }

  // evaluate_expensive_terms() is what tools/eval_spread measures the margin
  // from, and a number nobody can check is how a margin gets re-decided from
  // the wrong distribution. Clamping the pair it reports has to reproduce
  // exactly what evaluate() applied on top of evaluate_cheap(), which is the
  // one part of it the shipping path also computes. S034.
  TEST_CASE_FIXTURE(eval_fixture_t, "the unclamped terms are the engine's own")
  {
    size_t checked = 0;
    size_t clamped = 0;

    for (const std::string& fen : all_test_fens()) {
      REQUIRE_MESSAGE(load_FEN(fen, &game), ("FEN: " + fen));

      int mobility = 0;
      int safety = 0;
      int threats = 0;
      evaluate_expensive_terms(&game.board, &mobility, &safety, &threats);

      const int applied = evaluate(&game.board) - evaluate_cheap(&game.board);
      const int raw = mobility + threats + safety;

      if (std::abs(raw) > LAZY_EVAL_MARGIN) { clamped++; }

      REQUIRE_MESSAGE(
          std::clamp(raw, -LAZY_EVAL_MARGIN, LAZY_EVAL_MARGIN) == applied,
          ("FEN: " + fen + " raw " + std::to_string(raw) + " applied " +
           std::to_string(applied)));

      checked++;
    }

    REQUIRE(checked > 100);

    // Non-vacuous by construction. Every equality above would also hold for a
    // function that returned the clamped number, which is the one thing this
    // accessor must not do, unless some position in the corpus is outside the
    // margin. One is: the nine-bishop promotion pile-up S034 found.
    REQUIRE(clamped > 0);
  }

  // The piece-square tables have to actually prefer the squares they are meant
  // to. These are the two clearest cases and they pull in opposite directions,
  // so a table pasted in upside down fails one of them.
  TEST_CASE_FIXTURE(eval_fixture_t, "the tables prefer the right squares")
  {
    REQUIRE(load_FEN("4k3/8/8/8/8/8/8/N3K3 w - - 0 1", &game));
    const int knight_corner = evaluate(&game.board);

    REQUIRE(load_FEN("4k3/8/8/3N4/8/8/8/4K3 w - - 0 1", &game));
    const int knight_centre = evaluate(&game.board);

    REQUIRE_MESSAGE(knight_centre > knight_corner,
                    "a centralised knight must beat one in the corner");

    // With a full board the king belongs at home; with nothing left it belongs
    // in the middle. Same two squares, opposite verdicts. The middlegame case
    // needs an actual full board: with one queen each the phase is already
    // under half of GAME_PHASE_MAX, which is mostly endgame and the tables
    // correctly say so.
    REQUIRE(load_FEN(DEFAULT_POSITION, &game));
    const int home_mg = evaluate(&game.board);

    REQUIRE(load_FEN("rnbqkbnr/pppppppp/8/8/3K4/8/PPPPPPPP/RNBQ1BNR w kq - 0 1",
                     &game));
    const int centre_mg = evaluate(&game.board);

    REQUIRE_MESSAGE(home_mg > centre_mg,
                    "with a full board, the king is safer at home");

    REQUIRE(load_FEN("4k3/8/8/8/8/8/8/4K3 w - - 0 1", &game));
    const int home_eg = evaluate(&game.board);

    REQUIRE(load_FEN("4k3/8/8/8/3K4/8/8/8 w - - 0 1", &game));
    const int centre_eg = evaluate(&game.board);

    REQUIRE_MESSAGE(centre_eg > home_eg,
                    "with the board bare, the king wants the centre");
  }

  // The king carries no material. Both sides always have exactly one in a legal
  // position, so the term could only ever cancel, and pricing it meant an
  // illegal position with an unbalanced king count scored above every mate -
  // which search() then had to guard against when deciding whether a result was
  // a mate at all.
  TEST_CASE_FIXTURE(eval_fixture_t, "a king is not worth anything")
  {
    // A bare king still moves the score, because it stands on a square the
    // positional terms have an opinion about, and since S027 they price its
    // shelter as well. What it must not do is carry material, so material is
    // what is asserted: `material` is the White-relative accumulator make_move
    // maintains and evaluate_cheap() reads, and a king given a piece value
    // would move it while no positional term can.
    //
    // The proxy this replaces was |evaluate()| under 100, standing in for a
    // pawn. It measured material plus every positional term, so it held only
    // while those were small: it failed at 102 once king safety started scoring
    // a bare king's three open files, which says nothing about what a king is
    // worth. Pinned to the accumulator, the assertion cannot be broken again by
    // a term that is not about material at all.
    // RE-PICKED by S223 (DEC-197): this was two loads, one lone black king and
    // one lone white king, and the load boundary refuses either from S223 on
    // (python-chess NO_WHITE_KING and NO_BLACK_KING). The two-king board
    // asserts the same thing about both kings at once -- a board whose only
    // pieces are kings has material 0 only if neither is priced -- and it is a
    // position a game really reaches. python-chess reports Status.VALID.
    REQUIRE(load_FEN("4k3/8/8/8/8/8/8/4K3 w - - 0 1", &game));
    REQUIRE_EQ(game.board.material, 0);

    // Non-vacuous by construction: the accumulator does move for a piece that
    // is priced, so a zero above is a king worth nothing rather than an
    // accumulator that never moves.
    REQUIRE(load_FEN("4k3/8/8/8/8/8/4P3/4K3 w - - 0 1", &game));
    REQUIRE(game.board.material > 0);

    // The score has to stay well inside the mate band, or search() reports a
    // material imbalance as a mate. One position here; the case below is the
    // general statement.
    REQUIRE(load_FEN("4k3/8/8/8/8/8/8/3QK3 w - - 0 1", &game));
    REQUIRE(std::abs(evaluate(&game.board)) < MATE_MIN_LOCAL);
  }

  // `2026-09-10_adversarial-F27`, and the test the reverse futility argument
  // never had. That rule returns `static_eval - margin` as a lower bound on the
  // node, and a static score that reached the mate band would make it claim a
  // mate nothing proved. The comment at the site used to say the score
  // "provably cannot approach one, because evaluate_expensive() clamps the
  // whole king-safety correction to +/-LAZY_EVAL_MARGIN". That clamp bounds one
  // of the two stages. What bounds the other is the arithmetic of
  // evaluate_cheap(): material, the two tapered piece-square sums and the pawn
  // terms, every constant in them a two- or three-digit number and every sum
  // taken over at most sixteen men a side. The conclusion held; the reason
  // given did not establish it, and nothing asserted either. S213.
  //
  // Two populations, because they fail differently. The corpus is what ordinary
  // play looks like and would catch a term that runs away on a normal board.
  // The placements below are the other end of the range the load boundary
  // admits, where a piece value or a table entry multiplied by fifteen is the
  // thing that could reach 48000.
  //
  // Since S383 cheap_score() clamps stage one, so the score cannot reach the
  // band at all; what a refit can still do is push a board into that clamp,
  // where it would be flattened in silence. So both populations are also held
  // under the clamp at LazyEvalMargin's declared top, the lowest it reaches.
  TEST_CASE_FIXTURE(eval_fixture_t,
                    "the static score never reaches the mate band")
  {
    int margin_top = -1;

    for (size_t i = 0; i < search_param_count(); ++i) {
      if (std::string("LazyEvalMargin") == search_param_info(i).name) {
        margin_top = search_param_info(i).max_value;
      }
    }

    REQUIRE(margin_top >= LAZY_EVAL_MARGIN);

    const int clamp_floor = INT16_MAX - margin_top;
    const std::string at_clamp =
        "evaluate_cheap() at the clamp in cheap_score(): a refit has pushed "
        "this board past what the clamp may hold silently. FEN: ";

    int corpus_max = 0;
    size_t corpus_checked = 0;

    for (const std::string& fen : all_test_fens()) {
      REQUIRE_MESSAGE(load_FEN(fen, &game), ("FEN: " + fen));

      const int score = std::abs(evaluate(&game.board));

      REQUIRE_MESSAGE(score < MATE_MIN_LOCAL, ("FEN: " + fen));
      REQUIRE_MESSAGE(std::abs(evaluate_cheap(&game.board)) < clamp_floor,
                      (at_clamp + fen));

      corpus_max = std::max(corpus_max, score);
      corpus_checked++;
    }

    REQUIRE(corpus_checked > 100);

    // The pathological half. The rule is mechanical on purpose and is not a
    // chess one: squares come from a fixed seed, the piece mix is the largest
    // the refusals in load_FEN() leave standing -- sixteen men of a colour, one
    // king each, no pawn on rank 1 or rank 8 -- and whether a placement is a
    // position at all is load_FEN()'s answer rather than this loop's. Nothing
    // here is required to be reachable in a game; the point is the opposite,
    // that the bound holds on boards no game reaches.
    //
    // Family "maximal" is one side at sixteen men with fifteen of them queens
    // against a lone king, which is the largest material sum the boundary
    // permits and larger than promotions could ever deliver. Family "mixed"
    // draws both counts and every piece type, so the tables are exercised over
    // combinations the first family never produces.
    std::mt19937 rng(20260913U);

    int pathological_max = 0;
    size_t accepted = 0;
    size_t maximal_accepted = 0;
    std::string worst_fen;

    for (size_t trial = 0; trial < 80000; ++trial) {
      const bool maximal = (trial % 2) == 0;

      std::array<char, 64> squares{};
      squares.fill('\0');

      std::vector<index_t> order(64);
      for (index_t square = 0; square < 64; ++square) {
        order[square] = square;
      }
      std::shuffle(order.begin(), order.end(), rng);

      size_t next = 0;
      squares[order[next++]] = 'K';
      squares[order[next++]] = 'k';

      // The two men counts, kings included, so 16 is the cap the boundary
      // states.
      std::uniform_int_distribution<int> men(1, 16);
      const int white_men = maximal ? 16 : men(rng);
      const int black_men = maximal ? 1 : men(rng);

      // Queens only for "maximal"; the whole non-king set for "mixed". The
      // king is not in either list: a second one of a colour is refused.
      static const char white_mixed[] = {'P', 'N', 'B', 'R', 'Q'};
      std::uniform_int_distribution<size_t> pick(0, sizeof(white_mixed) - 1);

      const auto place = [&](int count, bool white) {
        for (int i = 1; i < count; ++i) {
          const index_t square = order[next++];
          char piece = maximal ? 'Q' : white_mixed[pick(rng)];

          // Rank 1 and rank 8 in board indices, where 0 is a8 and 63 is h1.
          const bool back_rank = (square / 8) == 0 || (square / 8) == 7;

          if (piece == 'P' && back_rank) { piece = 'Q'; }

          squares[square] = white ? piece
                                  : static_cast<char>(std::tolower(
                                        static_cast<unsigned char>(piece)));
        }
      };

      place(white_men, true);
      place(black_men, false);

      // Both sides to move are offered and load_FEN() takes whichever it will:
      // the boundary refuses a board where the side not to move stands in
      // check, and on a board this full that refuses most of one orientation.
      for (const char side : {'w', 'b'}) {
        const std::string fen = placement_to_fen(squares, side);

        if (!load_FEN(fen, &game)) { continue; }

        const int score = std::abs(evaluate(&game.board));

        REQUIRE_MESSAGE(score < MATE_MIN_LOCAL, ("FEN: " + fen));
        REQUIRE_MESSAGE(std::abs(evaluate_cheap(&game.board)) < clamp_floor,
                        (at_clamp + fen));

        if (score > pathological_max) {
          pathological_max = score;
          worst_fen = fen;
        }

        accepted++;
        if (maximal) { maximal_accepted++; }
      }
    }

    // Non-vacuity, both halves. A boundary change that started refusing these
    // boards, or a generator that stopped producing one-sided ones, would
    // otherwise leave the case green while asserting nothing.
    REQUIRE_MESSAGE(accepted > 1000,
                    ("load_FEN accepted only " + std::to_string(accepted) +
                     " of the placements; the generator or the load boundary "
                     "moved and this case has stopped covering anything"));
    REQUIRE(maximal_accepted > 0);
    REQUIRE_MESSAGE(pathological_max > corpus_max,
                    "the placements are supposed to be the extreme end; they "
                    "are not separating from ordinary positions");

    MESSAGE("corpus: " << corpus_checked << " positions, max |evaluate()| "
                       << corpus_max << "; placements: " << accepted
                       << " accepted, max |evaluate()| " << pathological_max
                       << " on " << worst_fen << "; MATE_MIN "
                       << MATE_MIN_LOCAL);
  }

  // S383: the clamp at the end of cheap_score(), on a board pushed past it. No
  // board load_FEN accepts reaches it at the shipped weights, so the material
  // accumulator is planted, 100000 either way, which moves stage one by that
  // much: fifteen queens hold the phase at its top, where material enters
  // whole whatever the endgame factor. Every form of the score must then sit
  // inside tt_entry_t::eval's int16, the cheap one on the clamp itself, and the
  // table must store what evaluate() returned. The tune build runs it at the
  // margin's floor, its shipped value and its declared top.
  TEST_CASE_FIXTURE(eval_fixture_t, "a static score is held inside int16")
  {
    const std::string fen =
        "8/1QQQQQ2/1Q3Q2/1Q1k1Q2/1Q3Q2/1QQQQ3/8/7K b - - 0 1";
    auto table = std::make_unique<pawn_table_t>();
    size_t planted_boards = 0;

    const auto held = [&](int planted) {
      REQUIRE(load_FEN(fen, &game));
      REQUIRE_EQ(game_phase(&game.board), GAME_PHASE_MAX);

      // Unplanted the board is inside the clamp, so the plant is what takes
      // it past.
      const int limit = INT16_MAX - LAZY_EVAL_MARGIN;
      REQUIRE(std::abs(evaluate_cheap(&game.board)) < limit);

      game.board.material += planted;
      planted_boards++;

      // Black to move: White's planted material is Black's loss.
      const int cheap = evaluate_cheap(&game.board);
      CHECK_EQ(cheap, (planted > 0) ? -limit : limit);

      const int full = evaluate(&game.board);
      CHECK(std::abs(full) <= INT16_MAX);
      CHECK(std::abs(full - cheap) <= LAZY_EVAL_MARGIN);
      CHECK_EQ(evaluate(&game.board, table.get()), full);

      bool exact = false;
      CHECK_EQ(evaluate_lazy(&game.board, -SEARCH_SCORE_INF, SEARCH_SCORE_INF,
                             &exact, table.get()),
               full);
      CHECK(exact);

      // Both shortcuts, which hand back the cheap score moved by the margin.
      const int beta = cheap - LAZY_EVAL_MARGIN;
      const int at_beta = evaluate_lazy(&game.board, beta - 1, beta, &exact);
      CHECK_FALSE(exact);
      CHECK_EQ(at_beta, beta);
      CHECK(std::abs(at_beta) <= INT16_MAX);

      const int alpha = cheap + LAZY_EVAL_MARGIN;
      const int at_alpha =
          evaluate_lazy(&game.board, alpha, alpha + 1, &exact, table.get());
      CHECK_FALSE(exact);
      CHECK_EQ(at_alpha, alpha);
      CHECK(std::abs(at_alpha) <= INT16_MAX);

      tt_entry_t entry{};
      CHECK_EQ(tt_eval_to_store(&entry, game.board.hash, full), full);
    };

#ifdef CHESSO_TUNE
    int margin_top = -1;

    for (size_t i = 0; i < search_param_count(); ++i) {
      if (std::string("LazyEvalMargin") == search_param_info(i).name) {
        margin_top = search_param_info(i).max_value;
      }
    }

    REQUIRE(margin_top > 0);

    // Put back on every exit, so a failure here moves no later case.
    struct margin_restore_t
    {
      int shipped = LAZY_EVAL_MARGIN;
      ~margin_restore_t() { search_param_set("LazyEvalMargin", shipped); }
    } restore;

    for (const int margin : {0, restore.shipped, margin_top}) {
      REQUIRE(search_param_set("LazyEvalMargin", margin));
      held(100000);
      held(-100000);
    }
#else
    held(100000);
    held(-100000);
#endif

    REQUIRE(planted_boards >= 2);
  }
}


// evaluation.hpp's passed pawn and pawn structure definitions, applied one pawn
// at a time with file and row arithmetic and no bitboard set algebra at all.
// Rows run 0 (rank 8) to 7 (rank 1), the board's own index order, so White
// advances to a lower row and Black to a higher one.
struct pawn_counts_t
{
  int passed[2][5];
  int structure[2][3];  // isolated, doubled, backward
};

static pawn_counts_t pawn_counts_by_definition(const board_t* board)
{
  pawn_counts_t counts{};

  const auto pawn_at = [board](int colour, int row, int file) {
    if (row < 0 || row > 7 || file < 0 || file > 7) { return false; }

    const bb_t pawns = board->bitboards[(colour == WHITE) ? W_PAWN : B_PAWN];
    return ((pawns >> (row * 8 + file)) & 1) != 0;
  };

  for (int colour = 0; colour < 2; ++colour) {
    const int enemy = 1 - colour;
    const int forward = (colour == WHITE) ? -1 : 1;

    for (int row = 0; row < 8; ++row) {
      for (int file = 0; file < 8; ++file) {
        if (!pawn_at(colour, row, file)) { continue; }

        bool enemy_ahead = false;
        bool own_ahead = false;

        for (int r = row + forward; r >= 0 && r < 8; r += forward) {
          for (int f = file - 1; f <= file + 1; ++f) {
            if (pawn_at(enemy, r, f)) { enemy_ahead = true; }
          }

          if (pawn_at(colour, r, file)) { own_ahead = true; }
        }

        // Ranks advanced from the side's own second rank; 5 is its own seventh,
        // which no bucket counts (S134).
        const int advanced = (colour == WHITE) ? 6 - row : row - 1;

        if (!enemy_ahead && advanced < 5) { counts.passed[colour][advanced]++; }

        bool neighbour = false;
        bool neighbour_at_or_behind = false;

        for (int r = 0; r < 8; ++r) {
          for (const int f : {file - 1, file + 1}) {
            if (!pawn_at(colour, r, f)) { continue; }

            neighbour = true;
            if ((r - row) * forward <= 0) { neighbour_at_or_behind = true; }
          }
        }

        // An enemy pawn attacks the stop square from one row beyond it, on a
        // neighbouring file.
        const int beyond_stop = row + 2 * forward;
        const bool stop_attacked = pawn_at(enemy, beyond_stop, file - 1) ||
                                   pawn_at(enemy, beyond_stop, file + 1);

        if (!neighbour) { counts.structure[colour][0]++; }
        if (own_ahead) { counts.structure[colour][1]++; }
        if (neighbour && !neighbour_at_or_behind && stop_attacked) {
          counts.structure[colour][2]++;
        }
      }
    }
  }

  return counts;
}


TEST_SUITE("evaluation: shared pawn sets")
{
  // S263 builds the pawn attack sets once and shares them: backward's
  // stop-square test reads the enemy pawns' attacks, its neighbour test the
  // squares beside its own pawns and their attack span together, and passed
  // pawns the enemy's attack span beside the enemy's front span. A set built
  // one rank off, or a span that keeps the pawn's own rank, moves a count on
  // some positions and not on others, so every count is held to the definitions
  // read square by square. Per colour, for the reason over
  // passed_pawn_counts(): a miscount that hits both sides equally cancels in a
  // difference.
  //
  // Two populations: the test positions and their mirrors, which are what play
  // looks like, and seeded random pawn placements, which put pawns on the a and
  // h files and against each other far more often -- the edges are where a
  // neighbour_files() identity would fail if it failed anywhere.
  TEST_CASE_FIXTURE(eval_fixture_t,
                    "the shared pawn sets count what the definitions say")
  {
    std::vector<std::string> fens;

    for (const std::string& fen : all_test_fens()) {
      fens.push_back(fen);
      fens.push_back(mirror_fen(fen));
    }

    const size_t test_positions = fens.size();

    std::mt19937 rng(20261012U);
    std::uniform_int_distribution<int> pawns_a_side(0, 8);

    for (size_t trial = 0; trial < 20000; ++trial) {
      std::array<char, 64> squares{};
      squares.fill('\0');

      // Kings first, anywhere; then pawns on rows 1 to 6, ranks 7 to 2, the
      // only rows load_FEN() lets a pawn stand on.
      std::vector<index_t> order(64);
      for (index_t square = 0; square < 64; ++square) {
        order[square] = square;
      }
      std::shuffle(order.begin(), order.end(), rng);

      size_t next = 0;
      squares[order[next++]] = 'K';
      squares[order[next++]] = 'k';

      for (const char pawn : {'P', 'p'}) {
        int placed = 0;
        const int wanted = pawns_a_side(rng);

        while (placed < wanted && next < 64) {
          const index_t square = order[next++];

          if ((square / 8) == 0 || (square / 8) == 7) { continue; }

          squares[square] = pawn;
          placed++;
        }
      }

      // Each placement twice, once with each side to move: load_FEN() refuses
      // a position whose side not to move is in check, so a placement refused
      // with one side to move is still checked with the other.
      for (const char side : {'w', 'b'}) {
        fens.push_back(placement_to_fen(squares, side));
      }
    }

    // Positions and placements are counted apart. The pawn counts do not read
    // the side to move, so a placement that loads with both checks nothing new
    // the second time: the positions guard counts it twice, the placements
    // guard once.
    pawn_counts_t seen{};
    size_t positions_checked = 0;
    size_t random_positions_checked = 0;
    size_t placements_checked = 0;
    size_t last_placement = SIZE_MAX;

    for (size_t i = 0; i < fens.size(); ++i) {
      // The test positions must all load; a placement load_FEN() refuses (the
      // side not to move in check from a pawn) is skipped.
      if (i < test_positions) {
        REQUIRE_MESSAGE(load_FEN(fens[i], &game), ("FEN: " + fens[i]));
      } else if (!load_FEN(fens[i], &game)) {
        continue;
      }

      const pawn_counts_t expected = pawn_counts_by_definition(&game.board);

      int passed[2][5];
      int structure[2][3];
      passed_pawn_counts(&game.board, passed);
      pawn_structure_counts(&game.board, structure);

      for (int colour = 0; colour < 2; ++colour) {
        for (int bucket = 0; bucket < 5; ++bucket) {
          REQUIRE_MESSAGE(
              passed[colour][bucket] == expected.passed[colour][bucket],
              ("FEN: " + fens[i] + " colour " + std::to_string(colour) +
               " passer bucket " + std::to_string(bucket)));
          seen.passed[colour][bucket] += expected.passed[colour][bucket];
        }

        for (int f = 0; f < 3; ++f) {
          REQUIRE_MESSAGE(
              structure[colour][f] == expected.structure[colour][f],
              ("FEN: " + fens[i] + " colour " + std::to_string(colour) +
               " structure feature " + std::to_string(f)));
          seen.structure[colour][f] += expected.structure[colour][f];
        }
      }

      positions_checked++;

      if (i >= test_positions) {
        random_positions_checked++;

        const size_t placement = (i - test_positions) / 2;
        if (placement != last_placement) {
          placements_checked++;
          last_placement = placement;
        }
      }
    }

    // Non-vacuity: every count, for each colour, is non-zero somewhere, so no
    // set can be wrong in a way that only shows on a feature nobody had. The
    // first two guards count positions, a random placement once per side to
    // move it loaded with; the third counts distinct random placements, each
    // once. Of the 20000 placements 17587 load with libstdc++ (2026-10-13,
    // read with a print added to this test and removed); the floor sits below
    // it because the sequence a seed gives is the standard library's and not
    // the standard's, while the share that loads is the generator's.
    REQUIRE(positions_checked > 20000);
    REQUIRE(random_positions_checked > 10000);
    REQUIRE(placements_checked > 17000);

    for (int colour = 0; colour < 2; ++colour) {
      for (int bucket = 0; bucket < 5; ++bucket) {
        CAPTURE(colour);
        CAPTURE(bucket);
        REQUIRE(seen.passed[colour][bucket] > 0);
      }

      for (int f = 0; f < 3; ++f) {
        CAPTURE(colour);
        CAPTURE(f);
        REQUIRE(seen.structure[colour][f] > 0);
      }
    }
  }
}


// S123's population for the mirror cases below: the test positions, then
// seeded random placements of two kings and up to eight pawns a side on rows 1
// to 6, which put passers on the a and h files for both colours far more often
// than play does -- the edges are where a one-sided mask or shift shows. Each
// placement with both sides to move, kept when load_FEN() accepts it and its
// mirror; the mirror is checked in the case, never assumed.
static std::vector<std::string> passer_mirror_population()
{
  std::vector<std::string> fens = all_test_fens();

  std::mt19937 rng(20261030U);
  std::uniform_int_distribution<int> pawns_a_side(0, 8);

  for (size_t trial = 0; trial < 20000; ++trial) {
    std::array<char, 64> squares{};
    squares.fill('\0');

    std::vector<index_t> order(64);
    for (index_t square = 0; square < 64; ++square) {
      order[square] = square;
    }
    std::shuffle(order.begin(), order.end(), rng);

    size_t next = 0;
    squares[order[next++]] = 'K';
    squares[order[next++]] = 'k';

    for (const char pawn : {'P', 'p'}) {
      int placed = 0;
      const int wanted = pawns_a_side(rng);

      while (placed < wanted && next < 64) {
        const index_t square = order[next++];

        if ((square / 8) == 0 || (square / 8) == 7) { continue; }

        squares[square] = pawn;
        placed++;
      }
    }

    for (const char side : {'w', 'b'}) {
      fens.push_back(placement_to_fen(squares, side));
    }
  }

  return fens;
}


// A bitboard with every rank mirrored, rank r to 9 - r and the file kept:
// square ^ 56 in this indexing, which is the byte order reversed.
static bb_t mirror_ranks(bb_t squares)
{ return __builtin_bswap64(squares); }


TEST_SUITE("evaluation: passer symmetry")
{
  // DEC-329 (6), written before any of S123's terms. A position's colour
  // mirror must hold Black's passers exactly where the original held White's,
  // rank mirrored, and White's where it held Black's. The existing cases check
  // each colour's counts against a square-by-square walk and the score against
  // its mirror; neither compares the two colours' *sets*, and a set wrong for
  // one colour only -- a missing edge mask on one side's span, a Black shift
  // one rank off -- moved no score while the weights it feeds were zero, as
  // they were when this was written; fitted, as they ship since S123's H1, it
  // moves one, which the score's mirror case sees only on a position that
  // reaches the cell it gets wrong. Two published passed-pawn bugs were of
  // that shape (the S123 step file).
  //
  // Observed red on a planted one-colour defect before it was trusted: the
  // edge masks dropped from Black's attack span alone (the S123 step file,
  // 2026-10-30, records both runs).
  TEST_CASE_FIXTURE(eval_fixture_t,
                    "the passer sets mirror exactly under board mirroring")
  {
    // Positions whose sets put a passer on each edge file, per colour, and on
    // its own seventh rank: the precondition that makes the mirror able to
    // fail where a one-sided mask or rank would.
    size_t edge[2][2] = {};
    size_t seventh[2] = {};
    size_t checked = 0;

    for (const std::string& fen : passer_mirror_population()) {
      const std::string flipped = mirror_fen(fen);

      if (!load_FEN(fen, &game) || !load_FEN(flipped, &mirrored)) { continue; }

      bb_t sets[2];
      bb_t mirror_sets[2];
      passed_pawn_sets(&game.board, sets);
      passed_pawn_sets(&mirrored.board, mirror_sets);

      CAPTURE(fen);
      REQUIRE(mirror_sets[BLACK] == mirror_ranks(sets[WHITE]));
      REQUIRE(mirror_sets[WHITE] == mirror_ranks(sets[BLACK]));

      for (int colour = 0; colour < 2; ++colour) {
        if ((sets[colour] & file_masks[0]) != 0) { edge[colour][0]++; }
        if ((sets[colour] & file_masks[7]) != 0) { edge[colour][1]++; }
        if ((sets[colour] & rank_masks[(colour == WHITE) ? a7 : a2]) != 0) {
          seventh[colour]++;
        }
      }

      checked++;
    }

    MESSAGE("passer sets: " << checked << " positions; White a/h-file "
                            << edge[WHITE][0] << "/" << edge[WHITE][1]
                            << ", Black " << edge[BLACK][0] << "/"
                            << edge[BLACK][1] << "; own seventh "
                            << seventh[WHITE] << " and " << seventh[BLACK]);
    REQUIRE(checked > 20000);

    for (int colour = 0; colour < 2; ++colour) {
      CAPTURE(colour);
      REQUIRE(edge[colour][0] > 100);
      REQUIRE(edge[colour][1] > 100);
      REQUIRE(seventh[colour] > 100);
    }
  }
}


// The family's per-colour counts under the same mirror, each array cell by
// cell: Black's in the mirror are White's in the original and the other way
// round, rank for rank, since each is indexed by the pawn's own rank. DEC-329
// (6): states, distances and candidates, each observed red on a planted
// one-colour defect before it was trusted (the S123 step file, 2026-10-30).
TEST_SUITE("evaluation: passer symmetry")
{
  TEST_CASE_FIXTURE(eval_fixture_t, "the passer family's counts mirror exactly")
  {
    // How often each cell is non-zero, per colour, over the population: the
    // precondition that the mirror compares something on every cell.
    passer_family_t seen{};
    size_t checked = 0;

    const auto mirrors = [](const std::string& what,
                            const int (&original)[2][6],
                            const int (&mirror)[2][6], int width) {
      for (int rank = 0; rank < width; ++rank) {
        CAPTURE(what);
        CAPTURE(rank);
        REQUIRE(mirror[BLACK][rank] == original[WHITE][rank]);
        REQUIRE(mirror[WHITE][rank] == original[BLACK][rank]);
      }
    };

    for (const std::string& fen : passer_mirror_population()) {
      const std::string flipped = mirror_fen(fen);

      if (!load_FEN(fen, &game) || !load_FEN(flipped, &mirrored)) { continue; }

      passer_family_t family;
      passer_family_t mirror;
      passer_family_counts(&game.board, &family);
      passer_family_counts(&mirrored.board, &mirror);

      CAPTURE(fen);
      mirrors("free", family.free, mirror.free, 6);
      mirrors("safe", family.safe, mirror.safe, 6);
      mirrors("king_own", family.king_own, mirror.king_own, 6);
      mirrors("king_enemy", family.king_enemy, mirror.king_enemy, 6);

      for (int rank = 0; rank < 5; ++rank) {
        CAPTURE(rank);
        REQUIRE(mirror.candidate[BLACK][rank] == family.candidate[WHITE][rank]);
        REQUIRE(mirror.candidate[WHITE][rank] == family.candidate[BLACK][rank]);
      }

      for (int colour = 0; colour < 2; ++colour) {
        for (int rank = 0; rank < 6; ++rank) {
          seen.free[colour][rank] += (family.free[colour][rank] != 0);
          seen.safe[colour][rank] += (family.safe[colour][rank] != 0);
          seen.king_own[colour][rank] += (family.king_own[colour][rank] != 0);
          seen.king_enemy[colour][rank] +=
              (family.king_enemy[colour][rank] != 0);
        }

        for (int rank = 0; rank < 5; ++rank) {
          seen.candidate[colour][rank] += (family.candidate[colour][rank] != 0);
        }
      }

      checked++;
    }

    REQUIRE(checked > 20000);

    int fewest = INT32_MAX;
    for (int colour = 0; colour < 2; ++colour) {
      for (int rank = 0; rank < 6; ++rank) {
        fewest = std::min({fewest, seen.free[colour][rank],
                           seen.safe[colour][rank], seen.king_own[colour][rank],
                           seen.king_enemy[colour][rank]});
      }
      for (int rank = 0; rank < 5; ++rank) {
        fewest = std::min(fewest, seen.candidate[colour][rank]);
      }
    }

    MESSAGE("passer family: " << checked
                              << " positions; the rarest cell is "
                                 "non-zero on "
                              << fewest);
    REQUIRE(fewest > 50);
  }
}


// S125's pawn structure family under the same mirror, DEC-331 (10), written
// before any of its terms scored: the six sets its terms read, and then each
// count cell by cell. A file keeps its letter under the mirror and an own rank
// its number, so Black's sets in the mirror are White's in the original with
// the ranks mirrored, and Black's cells are White's. A set wrong for one
// colour only -- an edge mask missing on one side's shift, a stop square one
// rank off for Black -- moves no score in a group at zero, and moves one fitted
// only on a position that reaches the cell it gets wrong. Each observed red on
// a planted one-colour defect before it was trusted (the S125 step file,
// 2026-10-30, records both runs). An isolated pawn let into backward reads red
// here in one colour only; in both it still mirrors, so "an isolated pawn with
// its stop attacked is not backward" (tests/test_eval_model.cpp) is that guard.
TEST_SUITE("evaluation: structure family symmetry")
{
  TEST_CASE_FIXTURE(eval_fixture_t,
                    "the structure family's sets mirror exactly")
  {
    // Positions whose set holds a pawn on each edge file, per set and
    // colour: the precondition that the mirror can fail where a one-sided
    // mask would.
    const auto sets = [](const structure_family_t& family, int index,
                         int colour) {
      const bb_t* rows[6] = {family.isolated_backward_set,
                             family.backward_only_set,
                             family.phalanx_set,
                             family.supported_set,
                             family.weak_set,
                             family.open_set};
      return rows[index][colour];
    };
    static const char* const names[6] = {
        "isolated_backward", "backward_only", "phalanx",
        "supported",         "weak",          "open"};

    size_t edge[6][2][2] = {};
    size_t checked = 0;

    for (const std::string& fen : passer_mirror_population()) {
      const std::string flipped = mirror_fen(fen);

      if (!load_FEN(fen, &game) || !load_FEN(flipped, &mirrored)) { continue; }

      structure_family_t family;
      structure_family_t mirror;
      structure_family_counts(&game.board, &family);
      structure_family_counts(&mirrored.board, &mirror);

      CAPTURE(fen);
      for (int s = 0; s < 6; ++s) {
        const std::string name = names[s];
        CAPTURE(name);
        REQUIRE(sets(mirror, s, BLACK) == mirror_ranks(sets(family, s, WHITE)));
        REQUIRE(sets(mirror, s, WHITE) == mirror_ranks(sets(family, s, BLACK)));

        for (int colour = 0; colour < 2; ++colour) {
          const bb_t set = sets(family, s, colour);
          if ((set & file_masks[0]) != 0) { edge[s][colour][0]++; }
          if ((set & file_masks[7]) != 0) { edge[s][colour][1]++; }
        }
      }

      checked++;
    }

    REQUIRE(checked > 20000);

    size_t fewest = SIZE_MAX;
    for (int s = 0; s < 6; ++s) {
      for (int colour = 0; colour < 2; ++colour) {
        const std::string name = names[s];
        CAPTURE(name);
        CAPTURE(colour);
        REQUIRE(edge[s][colour][0] > 100);
        REQUIRE(edge[s][colour][1] > 100);
        fewest = std::min({fewest, edge[s][colour][0], edge[s][colour][1]});
      }
    }

    MESSAGE("structure family sets: " << checked
                                      << " positions; the rarest set and edge "
                                         "file is held on "
                                      << fewest);
  }

  TEST_CASE_FIXTURE(eval_fixture_t,
                    "the structure family's counts mirror exactly")
  {
    // How often each cell is non-zero, per colour, over the population: the
    // precondition that the mirror compares something on every cell.
    structure_family_t seen{};
    size_t checked = 0;

    const auto mirrors = [](const std::string& what, const auto& original,
                            const auto& mirror, int width) {
      for (int cell = 0; cell < width; ++cell) {
        CAPTURE(what);
        CAPTURE(cell);
        REQUIRE(mirror[BLACK][cell] == original[WHITE][cell]);
        REQUIRE(mirror[WHITE][cell] == original[BLACK][cell]);
      }
    };

    const auto tally = [](auto& count, const auto& family, int width) {
      for (int colour = 0; colour < 2; ++colour) {
        for (int cell = 0; cell < width; ++cell) {
          count[colour][cell] += (family[colour][cell] != 0);
        }
      }
    };

    for (const std::string& fen : passer_mirror_population()) {
      const std::string flipped = mirror_fen(fen);

      if (!load_FEN(fen, &game) || !load_FEN(flipped, &mirrored)) { continue; }

      structure_family_t family;
      structure_family_t mirror;
      structure_family_counts(&game.board, &family);
      structure_family_counts(&mirrored.board, &mirror);

      CAPTURE(fen);
      mirrors("isolated_backward", family.isolated_backward,
              mirror.isolated_backward, 1);
      mirrors("isolated_file", family.isolated_file, mirror.isolated_file, 7);
      mirrors("doubled_file", family.doubled_file, mirror.doubled_file, 7);
      mirrors("backward_rank", family.backward_rank, mirror.backward_rank, 3);
      mirrors("phalanx", family.phalanx, mirror.phalanx, 6);
      mirrors("supported", family.supported, mirror.supported, 5);
      mirrors("weak_unopposed", family.weak_unopposed, mirror.weak_unopposed,
              1);

      tally(seen.isolated_backward, family.isolated_backward, 1);
      tally(seen.isolated_file, family.isolated_file, 7);
      tally(seen.doubled_file, family.doubled_file, 7);
      tally(seen.backward_rank, family.backward_rank, 3);
      tally(seen.phalanx, family.phalanx, 6);
      tally(seen.supported, family.supported, 5);
      tally(seen.weak_unopposed, family.weak_unopposed, 1);

      checked++;
    }

    REQUIRE(checked > 20000);

    int fewest = INT32_MAX;
    const auto least = [&fewest](const auto& count, int width) {
      for (int colour = 0; colour < 2; ++colour) {
        for (int cell = 0; cell < width; ++cell) {
          fewest = std::min(fewest, count[colour][cell]);
        }
      }
    };
    least(seen.isolated_backward, 1);
    least(seen.isolated_file, 7);
    least(seen.doubled_file, 7);
    least(seen.backward_rank, 3);
    least(seen.phalanx, 6);
    least(seen.supported, 5);
    least(seen.weak_unopposed, 1);

    MESSAGE("structure family counts: " << checked
                                        << " positions; the rarest cell is "
                                           "non-zero on "
                                        << fewest);
    REQUIRE(fewest > 50);
  }
}


// S117 packs every mg/eg pair into one score_t. The evaluation is only
// behaviour-neutral if every half reads back exactly, and the half most likely
// not to is the high one whenever the low one is negative: the low half borrows
// one from it, so a bare `score >> 16` reads one too small. That is the
// sign-extension bug these cases exist for, and it is routine here -- rook
// middlegame tables are mostly negative.
// S101's population for the mirror cases below: the test positions, then seeded
// random placements of two kings, pawns on rows 1 to 6 and a handful of pieces
// a side, which put each attacker against each victim on every edge far more
// often than play does. Each placement with both sides to move, kept when
// load_FEN() accepts it and its mirror; the mirror is checked in the case,
// never assumed.
static std::vector<std::string> threat_mirror_population()
{
  std::vector<std::string> fens = all_test_fens();

  std::mt19937 rng(20261101U);
  std::uniform_int_distribution<int> pawns_a_side(0, 8);
  std::uniform_int_distribution<int> pieces_of_a_kind(0, 2);

  for (size_t trial = 0; trial < 30000; ++trial) {
    std::array<char, 64> squares{};
    squares.fill('\0');

    std::vector<index_t> order(64);
    for (index_t square = 0; square < 64; ++square) {
      order[square] = square;
    }
    std::shuffle(order.begin(), order.end(), rng);

    size_t next = 0;
    squares[order[next++]] = 'K';
    squares[order[next++]] = 'k';

    for (const char pawn : {'P', 'p'}) {
      int placed = 0;
      const int wanted = pawns_a_side(rng);

      while (placed < wanted && next < 64) {
        const index_t square = order[next++];

        if ((square / 8) == 0 || (square / 8) == 7) { continue; }

        squares[square] = pawn;
        placed++;
      }
    }

    for (const char piece : {'N', 'B', 'R', 'Q', 'n', 'b', 'r', 'q'}) {
      const int wanted = pieces_of_a_kind(rng);

      for (int placed = 0; placed < wanted && next < 64; ++placed) {
        squares[order[next++]] = piece;
      }
    }

    for (const char side : {'w', 'b'}) {
      fens.push_back(placement_to_fen(squares, side));
    }
  }

  return fens;
}


// S101's threat family under the same mirror, DEC-329 (6), written before any
// of its terms scored: the sets it reads, and then each count cell by cell.
// White's attacks in the original are Black's in the mirror with the ranks
// mirrored, and a cell keeps its index. A set wrong for one colour only -- the
// double push on the wrong rank for Black, a push shifted the wrong way, one
// side's king or pawns missing from its defence -- moves no score in a group at
// zero, and moves one fitted only on a position that reaches the cell it gets
// wrong. Each observed red on a planted one-colour defect before it was trusted
// (the S101 step file, 2026-11-01, records both runs).
TEST_SUITE("evaluation: threat family symmetry")
{
  TEST_CASE_FIXTURE(eval_fixture_t, "the threat family's sets mirror exactly")
  {
    const auto sets = [](const threat_family_t& family, int index, int colour) {
      const bb_t* rows[12] = {family.pawn_attacks,   family.knight_attacks,
                              family.bishop_attacks, family.rook_attacks,
                              family.queen_attacks,  family.king_attacks,
                              family.nonking,        family.all,
                              family.hanging_set,    family.king_only_set,
                              family.push_targets,   family.push_hits};
      return rows[index][colour];
    };
    static const char* const names[12] = {
        "pawn_attacks",  "knight_attacks", "bishop_attacks", "rook_attacks",
        "queen_attacks", "king_attacks",   "nonking",        "all",
        "hanging_set",   "king_only_set",  "push_targets",   "push_hits"};

    // Positions whose set holds a square on each edge file, per set and colour:
    // the precondition that the mirror can fail where a one-sided mask would.
    size_t edge[12][2][2] = {};
    size_t checked = 0;

    for (const std::string& fen : threat_mirror_population()) {
      const std::string flipped = mirror_fen(fen);

      if (!load_FEN(fen, &game) || !load_FEN(flipped, &mirrored)) { continue; }

      threat_family_t family;
      threat_family_t mirror;
      threat_family_counts(&game.board, &family);
      threat_family_counts(&mirrored.board, &mirror);

      CAPTURE(fen);
      for (int s = 0; s < 12; ++s) {
        const std::string name = names[s];
        CAPTURE(name);
        REQUIRE(sets(mirror, s, BLACK) == mirror_ranks(sets(family, s, WHITE)));
        REQUIRE(sets(mirror, s, WHITE) == mirror_ranks(sets(family, s, BLACK)));

        for (int colour = 0; colour < 2; ++colour) {
          const bb_t set = sets(family, s, colour);
          if ((set & file_masks[0]) != 0) { edge[s][colour][0]++; }
          if ((set & file_masks[7]) != 0) { edge[s][colour][1]++; }
        }
      }

      checked++;
    }

    REQUIRE(checked > 20000);

    size_t fewest = SIZE_MAX;
    for (int s = 0; s < 12; ++s) {
      for (int colour = 0; colour < 2; ++colour) {
        const std::string name = names[s];
        CAPTURE(name);
        CAPTURE(colour);
        REQUIRE(edge[s][colour][0] > 100);
        REQUIRE(edge[s][colour][1] > 100);
        fewest = std::min({fewest, edge[s][colour][0], edge[s][colour][1]});
      }
    }

    MESSAGE("threat family sets: "
            << checked
            << " positions; the rarest set and edge file "
               "is held on "
            << fewest);
  }

  TEST_CASE_FIXTURE(eval_fixture_t, "the threat family's counts mirror exactly")
  {
    // How often each cell is non-zero, per colour, over the population: the
    // precondition that the mirror compares something on every cell.
    threat_family_t seen{};
    size_t checked = 0;

    const auto mirrors = [](const std::string& what, const auto& original,
                            const auto& mirror, int width) {
      for (int cell = 0; cell < width; ++cell) {
        CAPTURE(what);
        CAPTURE(cell);
        REQUIRE(mirror[BLACK][cell] == original[WHITE][cell]);
        REQUIRE(mirror[WHITE][cell] == original[BLACK][cell]);
      }
    };

    const auto tally = [](auto& count, const auto& family, int width) {
      for (int colour = 0; colour < 2; ++colour) {
        for (int cell = 0; cell < width; ++cell) {
          count[colour][cell] += (family[colour][cell] != 0);
        }
      }
    };

    for (const std::string& fen : threat_mirror_population()) {
      const std::string flipped = mirror_fen(fen);

      if (!load_FEN(fen, &game) || !load_FEN(flipped, &mirrored)) { continue; }

      threat_family_t family;
      threat_family_t mirror;
      threat_family_counts(&game.board, &family);
      threat_family_counts(&mirrored.board, &mirror);

      CAPTURE(fen);
      mirrors("threat_pawn", family.threat_pawn, mirror.threat_pawn, 4);
      mirrors("threat_piece", family.threat_piece, mirror.threat_piece, 5);
      mirrors("threat_minor", family.threat_minor, mirror.threat_minor, 2);
      mirrors("hanging_piece", family.hanging_piece, mirror.hanging_piece, 4);
      mirrors("hanging_pawn", family.hanging_pawn, mirror.hanging_pawn, 1);
      mirrors("threat_king", family.threat_king, mirror.threat_king, 4);
      mirrors("threat_push", family.threat_push, mirror.threat_push, 4);

      tally(seen.threat_pawn, family.threat_pawn, 4);
      tally(seen.threat_piece, family.threat_piece, 5);
      tally(seen.threat_minor, family.threat_minor, 2);
      tally(seen.hanging_piece, family.hanging_piece, 4);
      tally(seen.hanging_pawn, family.hanging_pawn, 1);
      tally(seen.threat_king, family.threat_king, 4);
      tally(seen.threat_push, family.threat_push, 4);

      checked++;
    }

    REQUIRE(checked > 20000);

    int fewest = INT32_MAX;
    const auto least = [&fewest](const auto& count, int width) {
      for (int colour = 0; colour < 2; ++colour) {
        for (int cell = 0; cell < width; ++cell) {
          fewest = std::min(fewest, count[colour][cell]);
        }
      }
    };
    least(seen.threat_pawn, 4);
    least(seen.threat_piece, 5);
    least(seen.threat_minor, 2);
    least(seen.hanging_piece, 4);
    least(seen.hanging_pawn, 1);
    least(seen.threat_king, 4);
    least(seen.threat_push, 4);

    MESSAGE("threat family counts: " << checked
                                     << " positions; the rarest cell is "
                                        "non-zero on "
                                     << fewest);
    REQUIRE(fewest > 50);
  }
}

// S122's king safety family under the same mirror, DEC-329 (6), written first
// (DEC-344 (5)): each king's sets, then each count cell by cell, the curve's
// inputs among them. White's king in the original is Black's in the mirror
// with the ranks mirrored, and a cell keeps its index. A count wrong for one
// colour only -- the storm walked the wrong way for Black, one side's pawns
// missing from a check's guard -- moves no score at the landing's zeros, and
// one fitted only on a position that reaches the cell. Each observed red on a
// planted one-colour defect before it was trusted (the S122 step file,
// 2026-11-02, phase 1, records the runs).
TEST_SUITE("evaluation: king safety family symmetry")
{
  TEST_CASE_FIXTURE(eval_fixture_t,
                    "the king safety family's sets mirror exactly")
  {
    const auto sets = [](const king_danger_t& family, int index, int king) {
      if (index < 4) { return family.check_targets[king][index]; }
      return (index == 4) ? family.weak_set[king] : family.defended_set[king];
    };
    static const char* const names[6] = {
        "knight check targets", "bishop check targets", "rook check targets",
        "queen check targets",  "weak squares",         "defended squares"};

    size_t edge[6][2][2] = {};
    size_t checked = 0;

    for (const std::string& fen : threat_mirror_population()) {
      const std::string flipped = mirror_fen(fen);

      if (!load_FEN(fen, &game) || !load_FEN(flipped, &mirrored)) { continue; }

      king_danger_t family;
      king_danger_t mirror;
      king_danger_counts(&game.board, &family);
      king_danger_counts(&mirrored.board, &mirror);

      CAPTURE(fen);
      for (int s = 0; s < 6; ++s) {
        const std::string name = names[s];
        CAPTURE(name);
        REQUIRE(sets(mirror, s, BLACK) == mirror_ranks(sets(family, s, WHITE)));
        REQUIRE(sets(mirror, s, WHITE) == mirror_ranks(sets(family, s, BLACK)));

        for (int king = 0; king < 2; ++king) {
          const bb_t set = sets(family, s, king);
          if ((set & file_masks[0]) != 0) { edge[s][king][0]++; }
          if ((set & file_masks[7]) != 0) { edge[s][king][1]++; }
        }
      }

      checked++;
    }

    REQUIRE(checked > 20000);

    size_t fewest = SIZE_MAX;
    for (int s = 0; s < 6; ++s) {
      for (int king = 0; king < 2; ++king) {
        const std::string name = names[s];
        CAPTURE(name);
        CAPTURE(king);
        REQUIRE(edge[s][king][0] > 100);
        REQUIRE(edge[s][king][1] > 100);
        fewest = std::min({fewest, edge[s][king][0], edge[s][king][1]});
      }
    }

    MESSAGE("king safety family sets: "
            << checked << " positions; the rarest set and edge file is held on "
            << fewest);
  }

  TEST_CASE_FIXTURE(eval_fixture_t,
                    "the king safety family's counts mirror exactly")
  {
    king_danger_t seen{};
    size_t checked = 0;

    const auto mirrors = [](const std::string& what, const auto& original,
                            const auto& mirror, int width) {
      for (int cell = 0; cell < width; ++cell) {
        CAPTURE(what);
        CAPTURE(cell);
        REQUIRE(mirror[BLACK][cell] == original[WHITE][cell]);
        REQUIRE(mirror[WHITE][cell] == original[BLACK][cell]);
      }
    };

    const auto tally = [](auto& count, const auto& family, int width) {
      for (int king = 0; king < 2; ++king) {
        for (int cell = 0; cell < width; ++cell) {
          count[king][cell] += (family[king][cell] != 0);
        }
      }
    };

    for (const std::string& fen : threat_mirror_population()) {
      const std::string flipped = mirror_fen(fen);

      if (!load_FEN(fen, &game) || !load_FEN(flipped, &mirrored)) { continue; }

      king_danger_t family;
      king_danger_t mirror;
      king_danger_counts(&game.board, &family);
      king_danger_counts(&mirrored.board, &mirror);

      CAPTURE(fen);
      mirrors("checks", family.checks, mirror.checks, 4);
      mirrors("checks_any", family.checks_any, mirror.checks_any, 4);
      mirrors("weak", family.weak, mirror.weak, 1);
      mirrors("defenders", family.defenders, mirror.defenders, 1);
      mirrors("storm", family.storm, mirror.storm, KST_CELL_COUNT);
      mirrors("curve", family.curve, mirror.curve, KS_CURVE_INPUTS);

      tally(seen.checks, family.checks, 4);
      tally(seen.checks_any, family.checks_any, 4);
      tally(seen.weak, family.weak, 1);
      tally(seen.defenders, family.defenders, 1);
      tally(seen.storm, family.storm, KST_CELL_COUNT);
      tally(seen.curve, family.curve, KS_CURVE_INPUTS);

      checked++;
    }

    REQUIRE(checked > 20000);

    int fewest = INT32_MAX;
    const auto least = [&fewest](const auto& count, int width) {
      for (int king = 0; king < 2; ++king) {
        for (int cell = 0; cell < width; ++cell) {
          fewest = std::min(fewest, count[king][cell]);
        }
      }
    };
    least(seen.checks, 4);
    least(seen.checks_any, 4);
    least(seen.weak, 1);
    least(seen.defenders, 1);
    least(seen.storm, KST_CELL_COUNT);
    least(seen.curve, KS_CURVE_INPUTS);

    MESSAGE("king safety family counts: "
            << checked << " positions; the rarest cell is non-zero on "
            << fewest);
    REQUIRE(fewest > 50);
  }

  // The curve's inputs are the engine's own counts: the attackers and
  // incidences king_safety_features() counts, and the four arrays above. The
  // curve reads no count of its own, so a count the curve and the linear
  // term disagree about is a second count where there should be one.
  TEST_CASE_FIXTURE(eval_fixture_t, "the curve reads the family's own counts")
  {
    size_t checked = 0;

    for (const std::string& fen : threat_mirror_population()) {
      if (!load_FEN(fen, &game)) { continue; }

      king_danger_t family;
      int safety[2][KS_FEATURE_COUNT];
      king_danger_counts(&game.board, &family);
      king_safety_features(&game.board, safety);

      CAPTURE(fen);
      for (int king = 0; king < 2; ++king) {
        CAPTURE(king);
        REQUIRE(family.curve[king][KSC_CONSTANT] == 1);
        for (int type = 0; type < 4; ++type) {
          REQUIRE(family.curve[king][KSC_KNIGHT_ATTACKERS + type] ==
                  safety[king][KS_KNIGHT_ATTACKERS + type]);
          REQUIRE(family.curve[king][KSC_KNIGHT_CHECKS + type] ==
                  family.checks[king][type]);
        }
        REQUIRE(family.curve[king][KSC_ZONE_ATTACKS] ==
                safety[king][KS_ZONE_ATTACKS]);
        REQUIRE(family.curve[king][KSC_WEAK] == family.weak[king][0]);
        REQUIRE(family.curve[king][KSC_DEFENDERS] == family.defenders[king][0]);
      }

      checked++;
    }

    REQUIRE(checked > 20000);
  }
}

// S102's outposts and space under the same mirror (DEC-351 (8)): each side's
// holes and outposts, then every count, White's in the original being
// Black's in the mirror with the ranks mirrored. A count wrong for one colour
// only -- Black's span or rear fill shifted the wrong way, one side's region
// mask or area another's -- moves no score at the landing's zeros, and one
// fitted only on a position that reaches the cell. Each observed red on a
// planted one-colour defect before it was trusted (the S102 step file,
// phase 1).
TEST_SUITE("evaluation: outpost and space symmetry")
{
  TEST_CASE_FIXTURE(eval_fixture_t,
                    "the outpost family's counts mirror exactly")
  {
    // Positions whose sets hold a square on each edge file, per set and
    // colour, and how often each cell is non-zero per colour: the
    // preconditions that the mirror compares something everywhere.
    size_t edge[2][2][2] = {};
    int seen[2][OUTPOST_FEATURE_COUNT] = {};
    size_t checked = 0;

    for (const std::string& fen : threat_mirror_population()) {
      const std::string flipped = mirror_fen(fen);

      if (!load_FEN(fen, &game) || !load_FEN(flipped, &mirrored)) { continue; }

      outpost_space_t family;
      outpost_space_t mirror;
      outpost_space_counts(&game.board, &family);
      outpost_space_counts(&mirrored.board, &mirror);

      CAPTURE(fen);
      REQUIRE(mirror.holes[BLACK] == mirror_ranks(family.holes[WHITE]));
      REQUIRE(mirror.holes[WHITE] == mirror_ranks(family.holes[BLACK]));
      REQUIRE(mirror.outposts[BLACK] == mirror_ranks(family.outposts[WHITE]));
      REQUIRE(mirror.outposts[WHITE] == mirror_ranks(family.outposts[BLACK]));

      for (int f = 0; f < OUTPOST_FEATURE_COUNT; ++f) {
        CAPTURE(f);
        REQUIRE(mirror.outpost[BLACK][f] == family.outpost[WHITE][f]);
        REQUIRE(mirror.outpost[WHITE][f] == family.outpost[BLACK][f]);
      }

      for (int colour = 0; colour < 2; ++colour) {
        const bb_t sets[2] = {family.holes[colour], family.outposts[colour]};
        for (int s = 0; s < 2; ++s) {
          if ((sets[s] & file_masks[0]) != 0) { edge[s][colour][0]++; }
          if ((sets[s] & file_masks[7]) != 0) { edge[s][colour][1]++; }
        }
        for (int f = 0; f < OUTPOST_FEATURE_COUNT; ++f) {
          seen[colour][f] += (family.outpost[colour][f] != 0);
        }
      }

      checked++;
    }

    REQUIRE(checked > 20000);

    size_t fewest_edge = SIZE_MAX;
    int fewest = INT32_MAX;
    for (int colour = 0; colour < 2; ++colour) {
      CAPTURE(colour);
      for (int s = 0; s < 2; ++s) {
        CAPTURE(s);
        REQUIRE(edge[s][colour][0] > 100);
        REQUIRE(edge[s][colour][1] > 100);
        fewest_edge =
            std::min({fewest_edge, edge[s][colour][0], edge[s][colour][1]});
      }
      for (int f = 0; f < OUTPOST_FEATURE_COUNT; ++f) {
        CAPTURE(f);
        REQUIRE(seen[colour][f] > 50);
        fewest = std::min(fewest, seen[colour][f]);
      }
    }

    MESSAGE("outpost family: " << checked
                               << " positions; the rarest set and edge file "
                                  "is held on "
                               << fewest_edge
                               << ", the rarest cell non-zero on " << fewest);
  }

  TEST_CASE_FIXTURE(eval_fixture_t, "the space family's counts mirror exactly")
  {
    // Each side's count and its two products, and how often each differs
    // between the two sides: a count that mirrors only because both sides
    // read the same number compares nothing.
    int apart[SPACE_FEATURE_COUNT] = {};
    size_t checked = 0;

    for (const std::string& fen : threat_mirror_population()) {
      const std::string flipped = mirror_fen(fen);

      if (!load_FEN(fen, &game) || !load_FEN(flipped, &mirrored)) { continue; }

      outpost_space_t family;
      outpost_space_t mirror;
      outpost_space_counts(&game.board, &family);
      outpost_space_counts(&mirrored.board, &mirror);

      CAPTURE(fen);
      for (int f = 0; f < SPACE_FEATURE_COUNT; ++f) {
        CAPTURE(f);
        REQUIRE(mirror.space[BLACK][f] == family.space[WHITE][f]);
        REQUIRE(mirror.space[WHITE][f] == family.space[BLACK][f]);
        apart[f] += (family.space[WHITE][f] != family.space[BLACK][f]);
      }

      checked++;
    }

    REQUIRE(checked > 20000);

    int fewest = INT32_MAX;
    for (int f = 0; f < SPACE_FEATURE_COUNT; ++f) {
      CAPTURE(f);
      REQUIRE(apart[f] > 50);
      fewest = std::min(fewest, apart[f]);
    }

    MESSAGE("space family: " << checked
                             << " positions; the two sides differ on at "
                                "least "
                             << fewest);
  }
}

TEST_SUITE("evaluation: packed score")
{
  TEST_CASE("each half reads back in all four sign quadrants")
  {
    // The negative low half is the borrow case; the negative high half is the
    // one the int16 reading of the low half and the arithmetic shift of the
    // high half have to get right on their own.
    const int values[4][2] = {{37, 52}, {-37, 52}, {37, -52}, {-37, -52}};

    for (const auto& pair : values) {
      const score_t packed = make_score(pair[0], pair[1]);
      CAPTURE(pair[0]);
      CAPTURE(pair[1]);
      CHECK(mg_value(packed) == pair[0]);
      CHECK(eg_value(packed) == pair[1]);
    }
  }

  TEST_CASE("each half reads back at the extremes of its range")
  {
    const int extremes[] = {-32768, -32767, -1, 0, 1, 32766, 32767};

    for (const int mg : extremes) {
      for (const int eg : extremes) {
        const score_t packed = make_score(mg, eg);
        CAPTURE(mg);
        CAPTURE(eg);
        CHECK(mg_value(packed) == mg);
        CHECK(eg_value(packed) == eg);
      }
    }
  }

  TEST_CASE("a negative endgame half survives accumulation")
  {
    // The accumulators reach a negative endgame half by adding and subtracting
    // entries, not by packing one directly, so build it that way: every pawn
    // and king endgame entry is subtracted from an empty sum and the halves
    // must match the two sums kept apart.
    score_t packed = 0;
    int mg = 0;
    int eg = 0;

    for (const int type : {0, 5}) {
      for (int square = 0; square < 64; ++square) {
        packed -= psqt_score[type][square];
        mg -= psqt_mg[type][square];
        eg -= psqt_eg[type][square];
      }
    }

    REQUIRE(eg < 0);
    CHECK(mg_value(packed) == mg);
    CHECK(eg_value(packed) == eg);
  }

  TEST_CASE("psqt_reach is what fifteen men a side on distinct squares reach")
  {
    // S368: psqt_reach() (src/eval_tables.hpp) bounds board->psqt by the
    // kings' spread and the fifteen largest per-square highest entries and
    // lowest negated. The same quantity found another way: a dynamic programme
    // over the squares, each holding one man of any of the five types or
    // none, at most fifteen men, the largest and the smallest sum. The two
    // must agree on the shipped tables and on random ones whose signs and
    // sizes vary; a square read twice, a negative read as positive, fourteen
    // or sixteen men moves one and not the other.
    const auto by_squares = [](const int (&table)[6][64]) {
      std::array<bool, 16> placed{};
      std::array<int, 16> best{};
      std::array<int, 16> worst{};
      placed[0] = true;

      for (int square = 0; square < 64; ++square) {
        int high = table[0][square];
        int low = table[0][square];
        for (int type = 1; type < 5; ++type) {
          high = std::max(high, table[type][square]);
          low = std::min(low, table[type][square]);
        }

        // Downward, so a square takes one man at most.
        for (int k = 15; k >= 1; --k) {
          if (!placed[k - 1]) { continue; }
          const int with_high = best[k - 1] + high;
          const int with_low = worst[k - 1] + low;
          best[k] = placed[k] ? std::max(best[k], with_high) : with_high;
          worst[k] = placed[k] ? std::min(worst[k], with_low) : with_low;
          placed[k] = true;
        }
      }

      int most = 0;
      int least = 0;
      for (int k = 0; k <= 15; ++k) {
        if (placed[k]) {
          most = std::max(most, best[k]);
          least = std::min(least, worst[k]);
        }
      }

      int king_high = 0;
      int king_low = 0;
      for (int square = 0; square < 64; ++square) {
        king_high = std::max(king_high, table[5][square]);
        king_low = std::min(king_low, table[5][square]);
      }

      return (king_high - king_low) + (most - least);
    };

    CHECK(psqt_reach(psqt_mg) == by_squares(psqt_mg));
    CHECK(psqt_reach(psqt_eg) == by_squares(psqt_eg));
    CHECK(psqt_bound == std::max(by_squares(psqt_mg), by_squares(psqt_eg)));

    std::mt19937 rng(368);
    static int table[6][64];
    const int tops[4] = {0, 3, 40, 900};

    for (int i = 0; i < 600; ++i) {
      const int top = tops[i % 4];
      const int shape = (i / 4) % 3;  // mixed, none negative, none positive
      std::uniform_int_distribution<int> entry((shape == 1) ? 0 : -top,
                                               (shape == 2) ? 0 : top);
      for (auto& row : table) {
        for (int& value : row) {
          value = entry(rng);
        }
      }

      CAPTURE(i);
      REQUIRE(psqt_reach(table) == by_squares(table));
    }
  }

  // S382, beside psqt_reach's case, the other overflow proof read against
  // what load_FEN accepts: fifteen men of one type beside a king, all fifteen
  // counted by the curve as attackers of that type, where a game from the
  // start holds at most ten knights, bishops or rooks and nine queens. This is
  // the count `ks_curve_reach` in src/evaluation.cpp bounds the curve's x by.
  // Counting constructions, each a black king on d5 and fifteen white men of
  // one type round it whose attacks meet its zone; the incidences are a
  // geometric count of the attacked zone squares, one piece at a time.
  TEST_CASE_FIXTURE(eval_fixture_t,
                    "fifteen men of one type are fifteen curve attackers")
  {
    const struct
    {
      const char* fen;
      int type;
      int incidences;
    } rings[] = {
        {"8/1NNNNN2/1N3N2/1N1k1N2/1N3N2/1NNNN3/8/7K b - - 0 1", 0, 30},
        {"8/1BBBBB2/1B3B2/1B1k1B2/1B3B2/1BBBB3/8/7K b - - 0 1", 1, 30},
        {"8/8/1RRRRR2/1RRkRR2/1RRRRR2/3R4/8/7K b - - 0 1", 2, 27},
        {"8/1QQQQQ2/1Q3Q2/1Q1k1Q2/1Q3Q2/1QQQQ3/8/7K b - - 0 1", 3, 62}};

    for (const auto& ring : rings) {
      CAPTURE(ring.fen);
      REQUIRE(load_FEN(ring.fen, &game));

      king_danger_t family;
      king_danger_counts(&game.board, &family);

      for (int type = 0; type < 4; ++type) {
        CAPTURE(type);
        CHECK(family.curve[BLACK][KSC_KNIGHT_ATTACKERS + type] ==
              ((type == ring.type) ? 15 : 0));
        CHECK(family.curve[WHITE][KSC_KNIGHT_ATTACKERS + type] == 0);
      }
      CHECK(family.curve[BLACK][KSC_ZONE_ATTACKS] == ring.incidences);
    }
  }

  TEST_CASE(
      "addition and multiplication by a signed integer act on both halves")
  {
    std::mt19937 rng(117);
    std::uniform_int_distribution<int> half(-2000, 2000);
    std::uniform_int_distribution<int> scalar(-9, 9);

    for (int i = 0; i < 10000; ++i) {
      const int m1 = half(rng), e1 = half(rng);
      const int m2 = half(rng), e2 = half(rng);
      const int k = scalar(rng);

      const score_t sum = make_score(m1, e1) + make_score(m2, e2);
      const score_t difference = make_score(m1, e1) - make_score(m2, e2);
      const score_t product = k * make_score(m1, e1);

      REQUIRE(mg_value(sum) == m1 + m2);
      REQUIRE(eg_value(sum) == e1 + e2);
      REQUIRE(mg_value(difference) == m1 - m2);
      REQUIRE(eg_value(difference) == e1 - e2);
      REQUIRE(mg_value(product) == k * m1);
      REQUIRE(eg_value(product) == k * e1);
    }
  }

  TEST_CASE("every packed weight the evaluation reads matches its plain pair")
  {
    for (int type = 0; type < 6; ++type) {
      for (int square = 0; square < 64; ++square) {
        CAPTURE(type);
        CAPTURE(square);
        REQUIRE(mg_value(psqt_score[type][square]) == psqt_mg[type][square]);
        REQUIRE(eg_value(psqt_score[type][square]) == psqt_eg[type][square]);
      }
    }

    // The copies the evaluation reads, not fresh packings of the plain arrays:
    // a pair packed the wrong way round where the copy is defined is what this
    // guards, and the bench stops guarding it the moment a refit moves the
    // bench anyway -- for tempo and placement's two bad bishop columns, whose
    // weights are zero, it never could.
    const auto halves_match = [](const std::string& table,
                                 const score_t* packed, const int* mg,
                                 const int* eg, int n) {
      for (int i = 0; i < n; ++i) {
        CAPTURE(table);
        CAPTURE(i);
        CHECK(mg_value(packed[i]) == mg[i]);
        CHECK(eg_value(packed[i]) == eg[i]);
      }
    };

    // S121's four tables, each against its own run of the one packed table,
    // and the runs laid end to end over the whole of it.
    halves_match("mobility knight", mobility_score.data() + MOBILITY_OFFSET[0],
                 mobility_knight_mg, mobility_knight_eg, MOBILITY_WIDTH[0]);
    halves_match("mobility bishop", mobility_score.data() + MOBILITY_OFFSET[1],
                 mobility_bishop_mg, mobility_bishop_eg, MOBILITY_WIDTH[1]);
    halves_match("mobility rook", mobility_score.data() + MOBILITY_OFFSET[2],
                 mobility_rook_mg, mobility_rook_eg, MOBILITY_WIDTH[2]);
    halves_match("mobility queen", mobility_score.data() + MOBILITY_OFFSET[3],
                 mobility_queen_mg, mobility_queen_eg, MOBILITY_WIDTH[3]);
    CHECK(static_cast<int>(mobility_score.size()) ==
          MOBILITY_OFFSET[3] + MOBILITY_WIDTH[3]);
    // The two widths below come from the packed arrays rather than literals:
    // S134 narrowed both, and a literal left behind reads past the end of the
    // array without a compiler word about it.
    halves_match("passed_pawn", passed_pawn_score.data(), passed_pawn_mg,
                 passed_pawn_eg, static_cast<int>(passed_pawn_score.size()));
    halves_match("pawn_structure", pawn_structure_score.data(),
                 pawn_structure_mg, pawn_structure_eg, 3);
    halves_match("piece_placement", piece_placement_score.data(),
                 piece_placement_mg, piece_placement_eg,
                 static_cast<int>(piece_placement_score.size()));
    halves_match("king_safety", king_safety_score.data(), king_safety_mg,
                 king_safety_eg, KS_FEATURE_COUNT);
    halves_match("tempo", &tempo_score, &tempo_mg, &tempo_eg, 1);

    // S123's family: at its zero landing the bench could not see a pair packed
    // the wrong way round here at all, and fitted it sees one only as a moved
    // total with no array named.
    halves_match("passed_free", passed_free_score.data(), passed_free_mg,
                 passed_free_eg, static_cast<int>(passed_free_score.size()));
    halves_match("passed_safe", passed_safe_score.data(), passed_safe_mg,
                 passed_safe_eg, static_cast<int>(passed_safe_score.size()));
    halves_match("passed_king_own", passed_king_own_score.data(),
                 passed_king_own_mg, passed_king_own_eg,
                 static_cast<int>(passed_king_own_score.size()));
    halves_match("passed_king_enemy", passed_king_enemy_score.data(),
                 passed_king_enemy_mg, passed_king_enemy_eg,
                 static_cast<int>(passed_king_enemy_score.size()));
    halves_match("candidate_passer", candidate_passer_score.data(),
                 candidate_passer_mg, candidate_passer_eg,
                 static_cast<int>(candidate_passer_score.size()));

    // S125's family, the same way: at its zero landing no bench saw these, and
    // no bench sees a group at zero now.
    halves_match("isolated_backward", isolated_backward_score.data(),
                 isolated_backward_mg, isolated_backward_eg,
                 static_cast<int>(isolated_backward_score.size()));
    halves_match("isolated_file", isolated_file_score.data(), isolated_file_mg,
                 isolated_file_eg,
                 static_cast<int>(isolated_file_score.size()));
    halves_match("doubled_file", doubled_file_score.data(), doubled_file_mg,
                 doubled_file_eg, static_cast<int>(doubled_file_score.size()));
    halves_match("backward_rank", backward_rank_score.data(), backward_rank_mg,
                 backward_rank_eg,
                 static_cast<int>(backward_rank_score.size()));
    halves_match("phalanx", phalanx_score.data(), phalanx_mg, phalanx_eg,
                 static_cast<int>(phalanx_score.size()));
    halves_match("supported", supported_score.data(), supported_mg,
                 supported_eg, static_cast<int>(supported_score.size()));
    halves_match("weak_unopposed", weak_unopposed_score.data(),
                 weak_unopposed_mg, weak_unopposed_eg,
                 static_cast<int>(weak_unopposed_score.size()));
    // S124's mop-up, at zero since its landing, where no bench sees a pair
    // packed the wrong way round.
    halves_match("mopup", mopup_score.data(), mopup_mg, mopup_eg,
                 static_cast<int>(mopup_score.size()));
    // S102's outposts and space, the same at their landing's zeros.
    halves_match("outpost", outpost_score.data(), outpost_mg, outpost_eg,
                 static_cast<int>(outpost_score.size()));
    halves_match("space", space_score.data(), space_mg, space_eg,
                 static_cast<int>(space_score.size()));
  }

  TEST_CASE("taper truncates exactly as the unpacked formula does")
  {
    // The packing must not move a truncation (S117's accepts): taper() of a
    // packed pair is the pair's own interpolation, truncated towards zero,
    // for negative sums too, where floor and truncation part company.
    std::mt19937 rng(55);
    std::uniform_int_distribution<int> half(-3000, 3000);

    for (int i = 0; i < 10000; ++i) {
      const int mg = half(rng);
      const int eg = half(rng);

      for (int phase = 0; phase <= GAME_PHASE_MAX; ++phase) {
        const int expected =
            (mg * phase + eg * (GAME_PHASE_MAX - phase)) / GAME_PHASE_MAX;
        REQUIRE(taper(make_score(mg, eg), phase) == expected);
      }
    }
  }
}


TEST_SUITE("evaluation: game phase")
{
  TEST_CASE_FIXTURE(eval_fixture_t, "runs from a full board down to bare kings")
  {
    REQUIRE(load_FEN(DEFAULT_POSITION, &game));
    REQUIRE_EQ(game_phase(&game.board), GAME_PHASE_MAX);

    REQUIRE(load_FEN("4k3/8/8/8/8/8/8/4K3 w - - 0 1", &game));
    REQUIRE_EQ(game_phase(&game.board), 0);

    // Pawns are not part of it, so a pawn endgame is still phase 0.
    REQUIRE(load_FEN("4k3/pppppppp/8/8/8/8/PPPPPPPP/4K3 w - - 0 1", &game));
    REQUIRE_EQ(game_phase(&game.board), 0);
  }

  TEST_CASE_FIXTURE(eval_fixture_t, "weights the pieces the tables expect")
  {
    struct case_t
    {
      std::string fen;
      int phase;
      std::string title;
    };

    // clang-format off
    const std::vector<case_t> cases = {
      {"4k3/8/8/8/8/8/8/1N2K3 w - - 0 1", 1, "knight"},
      {"4k3/8/8/8/8/8/8/2B1K3 w - - 0 1", 1, "bishop"},
      {"4k3/8/8/8/8/8/8/3RK3 w - - 0 1", 2, "rook"},
      {"4k3/8/8/8/8/8/8/3QK3 w - - 0 1", 4, "queen"},
      {"3qk3/8/8/8/8/8/8/3QK3 w - - 0 1", 8, "a queen each"},
    };
    // clang-format on

    for (const case_t& test : cases) {
      REQUIRE_MESSAGE(load_FEN(test.fen, &game), test.title);
      REQUIRE_MESSAGE(game_phase(&game.board) == test.phase, test.title);
    }
  }

  // Promotions can put more material on the board than the opening had, and a
  // tapered term that interpolates on an out-of-range phase reads off the end
  // of its own tables.
  TEST_CASE_FIXTURE(eval_fixture_t, "never exceeds the maximum")
  {
    REQUIRE(load_FEN("qqqqkqqq/qqqqqqqq/8/8/8/8/QQQQQQQQ/QQQQKQQQ w - - 0 1",
                     &game));
    REQUIRE_EQ(game_phase(&game.board), GAME_PHASE_MAX);
  }
}


TEST_SUITE("evaluation: capture_score")
{
  // Finds the move matching from/to in the current position, so the tests can
  // name moves without hand-encoding move_t.
  static move_t find_move(game_t * g, index_t from, index_t to)
  {
    move_t moves[MAX_MOVES];
    const size_t count = legal_moves(g, moves);

    for (size_t i = 0; i < count; ++i) {
      if (MOVE_FROM(moves[i]) == from && MOVE_TO(moves[i]) == to) {
        return moves[i];
      }
    }

    return 0;
  }

  // One position, one victim, two attackers. Comparing two positions with
  // different victims instead would be satisfied by a score that ignores the
  // attacker entirely, which is exactly the half of MVV-LVA under test here.
  TEST_CASE_FIXTURE(eval_fixture_t, "MVV-LVA prefers a cheap attacker")
  {
    // The rook on d5 is attacked by the pawn on c4 and by the queen on d1.
    REQUIRE(load_FEN("4k3/8/8/3r4/2P5/8/8/3QK3 w - - 0 1", &game));

    const move_t pawn_takes = find_move(&game, c4, d5);
    const move_t queen_takes = find_move(&game, d1, d5);

    REQUIRE(pawn_takes != 0);
    REQUIRE(queen_takes != 0);
    REQUIRE(MOVE_PIECE(pawn_takes) == W_PAWN);
    REQUIRE(MOVE_PIECE(queen_takes) == W_QUEEN);

    REQUIRE(capture_score(&game.board, pawn_takes) >
            capture_score(&game.board, queen_takes));
  }

  TEST_CASE_FIXTURE(eval_fixture_t, "a richer victim scores higher")
  {
    // Same attacker, different victim: rook must beat knight.
    REQUIRE(load_FEN("4k3/8/8/3r4/4P3/8/8/4K3 w - - 0 1", &game));
    const int pxr = capture_score(&game.board, find_move(&game, e4, d5));

    REQUIRE(load_FEN("4k3/8/8/3n4/4P3/8/8/4K3 w - - 0 1", &game));
    const int pxn = capture_score(&game.board, find_move(&game, e4, d5));

    REQUIRE(pxr > pxn);
  }

  TEST_CASE_FIXTURE(eval_fixture_t, "en passant victim is priced as a pawn")
  {
    // The captured pawn does not sit on the target square, so capture_score
    // has a dedicated branch for it. It must agree with an ordinary pawn take.
    REQUIRE(load_FEN("4k3/8/8/3pP3/8/8/8/4K3 w - d6 0 1", &game));
    const move_t en_passant = find_move(&game, e5, d6);
    REQUIRE(en_passant != 0);
    REQUIRE(MOVE_EN_PASSANT(en_passant));
    const int ep_score = capture_score(&game.board, en_passant);

    REQUIRE(load_FEN("4k3/8/3p4/4P3/8/8/8/4K3 w - - 0 1", &game));
    const move_t ordinary = find_move(&game, e5, d6);
    REQUIRE(ordinary != 0);
    const int ordinary_score = capture_score(&game.board, ordinary);

    REQUIRE_EQ(ep_score, ordinary_score);
  }

  TEST_CASE_FIXTURE(eval_fixture_t, "a quiet move ranks below every capture")
  {
    REQUIRE(load_FEN("4k3/8/8/3q4/4P3/8/8/4K3 w - - 0 1", &game));

    const int capture = capture_score(&game.board, find_move(&game, e4, d5));
    const int quiet = capture_score(&game.board, find_move(&game, e1, d1));

    REQUIRE(capture > quiet);
  }
}


TEST_SUITE("evaluation: score_move ordering")
{
  // The ordering bands are private to evaluation.cpp, so these assert the
  // relative order rather than the constants. That is what the search relies
  // on anyway.
  TEST_CASE_FIXTURE(eval_fixture_t, "bands are strictly ordered")
  {
    REQUIRE(
        load_FEN("r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/"
                 "R3K2R w KQkq - 0 1",
                 &game));

    move_t moves[MAX_MOVES];
    const size_t count = legal_moves(&game, moves);
    REQUIRE(count > 8);

    move_t a_capture = 0;
    move_t quiets[4] = {};
    size_t quiet_count = 0;

    for (size_t i = 0; i < count; ++i) {
      if (MOVE_CAPTURE(moves[i]) && a_capture == 0) {
        a_capture = moves[i];
      } else if (!MOVE_CAPTURE(moves[i]) &&
                 MOVE_PROMOTED(moves[i]) == TO_NONE && quiet_count < 4) {
        quiets[quiet_count++] = moves[i];
      }
    }

    REQUIRE(a_capture != 0);
    REQUIRE_EQ(quiet_count, 4);

    const size_t ply = 3;

    search_state_t state = {};
    state.killer_moves[0][ply] = quiets[0];
    state.killer_moves[1][ply] = quiets[1];

    // The counter move is keyed on the previous move, so it needs one.
    const move_t prev_move = quiets[3];
    state.counter_moves[MOVE_PIECE(prev_move)][MOVE_TO(prev_move)] = quiets[2];

    // A plain quiet move only carries its history score.
    const move_t plain = quiets[3];
    state.quiet_history[game.board.active_color][MOVE_FROM(plain)]
                       [MOVE_TO(plain)] = 42;

    const move_t tt_move = a_capture;

    const int s_tt =
        score_move(&game, &state, tt_move, tt_move, ply, prev_move);
    const int s_capture =
        score_move(&game, &state, a_capture, 0, ply, prev_move);
    const int s_killer0 =
        score_move(&game, &state, quiets[0], 0, ply, prev_move);
    const int s_killer1 =
        score_move(&game, &state, quiets[1], 0, ply, prev_move);
    const int s_counter =
        score_move(&game, &state, quiets[2], 0, ply, prev_move);
    const int s_history = score_move(&game, &state, plain, 0, ply, prev_move);

    REQUIRE(s_tt > s_capture);
    REQUIRE(s_capture > s_killer0);
    REQUIRE(s_killer0 > s_killer1);
    REQUIRE(s_killer1 > s_counter);
    REQUIRE(s_counter > s_history);
    REQUIRE_EQ(s_history, 42);
  }


  // S142. The case above orders the bands at one history value; this one orders
  // them at the two extreme values the parameter table admits, which is a
  // different question and the one `QuietHistoryMax`'s upper bound exists to
  // answer. It was `OrderHistoryMax` and read 899999 until S142 -- above the
  // countermove band and above the second killer slot, and settable over UCI on
  // the tune build -- so the sentence beside it ("from ever outranking a
  // killer") held for one of the two killers and for neither countermove.
  // CLAUDE.md lists this as a one-way door: the symptom of getting it wrong is
  // a strength regression, not a wrong node count, so nothing in the tree would
  // say so out loud.
  //
  // **Both edges since S093.** The malus makes a quiet's history negative, so
  // the band is the closed interval [-max, +max] and not [0, max]. Nothing in
  // score_move() returns a value below a quiet's today, which is exactly why
  // the floor is pinned here: S025 would put losing captures under this band,
  // and the arrival has to fail loudly rather than silently overlap the
  // malused half.
  //
  // The bound is read from search_param_info() rather than written here, so the
  // case follows the declared range instead of restating it, and the clearance
  // it demands is derived from the bands in this position rather than quoted
  // from the comment that states it. 2026-08-20_plan_review-F14.
  //
  // **Two tables since S222, and the widest band the ranges admit.** The quiet
  // score is plain history plus ContHistWeight per cent of a continuation
  // entry, each bounded by its own table's bound, so the band is no longer one
  // declared maximum but a sum -- and the weight is settable over UCI on the
  // tune build, which means the clearance has to hold at the *declared
  // maximum* of the weight and not only at the value this build compiled. Both
  // are asserted: the compiled band is what the driven entries have to produce
  // exactly, which is what catches a score_move() that stopped adding the
  // second term, and the widest band is what has to clear the countermove
  // band. The arithmetic at the ceilings is 32767 + 2000 * 32767 / 100 =
  // 688107 against 700000, a clearance of 11893.
  TEST_CASE_FIXTURE(eval_fixture_t,
                    "the declared history ceiling clears the band above it")
  {
    // A rook for quiet moves and a king that can take a pawn. The cheapest
    // capture there is is the dearest attacker taking the cheapest victim, and
    // the whole band layout is spaced by the gap between that capture and the
    // first killer -- so the position has to contain one, or the 100 below is a
    // number copied out of a comment.
    REQUIRE(load_FEN("4k3/8/8/8/8/8/4p3/R3K3 w - - 0 1", &game));

    move_t moves[MAX_MOVES];
    const size_t count = legal_moves(&game, moves);

    move_t king_takes_pawn = 0;
    move_t quiets[4] = {};
    size_t quiet_count = 0;

    for (size_t i = 0; i < count; ++i) {
      if (MOVE_CAPTURE(moves[i])) {
        if (MOVE_PIECE(moves[i]) == W_KING) { king_takes_pawn = moves[i]; }
      } else if (MOVE_PROMOTED(moves[i]) == TO_NONE && quiet_count < 4) {
        quiets[quiet_count++] = moves[i];
      }
    }

    REQUIRE(king_takes_pawn != 0);
    REQUIRE_EQ(quiet_count, 4);

    int declared_max = -1;
    int declared_weight_max = -1;
    int live_weight = -1;

    for (size_t i = 0; i < search_param_count(); ++i) {
      if (std::string("QuietHistoryMax") == search_param_info(i).name) {
        declared_max = search_param_info(i).max_value;
      }

      if (std::string("ContHistWeight") == search_param_info(i).name) {
        declared_weight_max = search_param_info(i).max_value;
        live_weight = search_param_value(i);
      }
    }

    REQUIRE(declared_max > 0);
    REQUIRE(declared_weight_max > 0);
    REQUIRE(live_weight >= 0);

    // S222. The quiet band is a sum of two tables now, each with a bound of
    // its own, and the second one is weighted on the way in. These are the two
    // widths: what the band can be at the values this build compiled, and what
    // it can be at the widest the declared ranges admit -- which is the number
    // the clearance has to hold against, because the tune build can set the
    // weight anywhere inside its range and no value there may reach the band
    // above.
    const int live_span = declared_max + (live_weight * CONT_HIST_BOUND) / 100;
    const int widest_span =
        declared_max + (declared_weight_max * CONT_HIST_BOUND) / 100;

    REQUIRE(widest_span >= live_span);

    const size_t ply = 3;

    search_state_t state = {};
    state.killer_moves[0][ply] = quiets[0];
    state.killer_moves[1][ply] = quiets[1];

    const move_t prev_move = quiets[3];
    state.counter_moves[MOVE_PIECE(prev_move)][MOVE_TO(prev_move)] = quiets[2];

    // The declared ceiling and not the shipping default. history_gravity_update
    // holds every entry inside whatever QuietHistoryMax is set to, so the two
    // worst cases the range admits are an entry sitting exactly on each bound.
    const move_t plain = quiets[3];
    int16_t& entry = state.quiet_history[game.board.active_color]
                                        [MOVE_FROM(plain)][MOVE_TO(plain)];

    // Both tables at once, which is the worst case the sum admits and the only
    // one worth pinning: the continuation cell is the self-referencing one,
    // `plain` being the previous move here as well as the move being scored,
    // and CONT_HIST_BOUND is a definition rather than a range so the entry has
    // exactly one extreme to be driven to. S222.
    int16_t& cont_entry = continuation_entry(&state, prev_move, plain);

    entry = static_cast<int16_t>(declared_max);
    cont_entry = static_cast<int16_t>(CONT_HIST_BOUND);

    const int s_capture =
        score_move(&game, &state, king_takes_pawn, 0, ply, prev_move);
    const int s_killer0 =
        score_move(&game, &state, quiets[0], 0, ply, prev_move);
    const int s_killer1 =
        score_move(&game, &state, quiets[1], 0, ply, prev_move);
    const int s_counter =
        score_move(&game, &state, quiets[2], 0, ply, prev_move);
    const int s_history = score_move(&game, &state, plain, 0, ply, prev_move);

    entry = static_cast<int16_t>(-declared_max);
    cont_entry = static_cast<int16_t>(-CONT_HIST_BOUND);
    const int s_history_malused =
        score_move(&game, &state, plain, 0, ply, prev_move);

    // Precondition 1. The clearance the bands are built on, read off this
    // position: the cheapest capture stands exactly 100 above the first killer.
    // Everything below asks history for the same 100, so if this ever stops
    // being the spacing the case fails here rather than measuring against a
    // number the code no longer uses.
    REQUIRE_EQ(s_capture - s_killer0, 100);

    // Precondition 2. The countermove band is the band immediately above
    // history -- it is the last branch score_move() takes before returning the
    // raw table entry -- and it is below both killers. Without this the
    // clearance below could be measured against the wrong neighbour.
    REQUIRE(s_killer0 > s_killer1);
    REQUIRE(s_killer1 > s_counter);

    // Precondition 3. Both bounds are what reach the score, at both edges. A
    // history entry is returned unmodified, so a case that asserted the
    // clearance without this would pass on a score_move() that quietly capped
    // the value itself -- or that clamped the malused half back to zero, which
    // would make the floor assertion below vacuous. Since S222 it is also what
    // holds the second term in the sum: without it a score_move() that stopped
    // adding the continuation term would pass every clearance below, because
    // dropping a term only ever makes the band narrower.
    REQUIRE_EQ(s_history, live_span);
    REQUIRE_EQ(s_history_malused, -live_span);

    // And the sum has to be carried in `int`. Two entries at their own bounds
    // already exceed the type they are stored in, and the weight multiplies
    // one of them by up to twenty on top -- so an accumulation in int16_t
    // would wrap negative and every clearance below would pass for the wrong
    // reason. S222.
    CHECK(widest_span > 32767);

    CHECK_MESSAGE(
        s_counter - widest_span >= 100,
        ("The widest quiet band the declared ranges admit, QuietHistoryMax's " +
         std::to_string(declared_max) + " plus ContHistWeight's " +
         std::to_string(declared_weight_max) + " per cent of " +
         std::to_string(CONT_HIST_BOUND) + ", is " +
         std::to_string(widest_span) + " against the countermove band's " +
         std::to_string(s_counter) + ", a clearance of " +
         std::to_string(s_counter - widest_span) +
         " and not the 100 the ordering bands are spaced by."));

    CHECK_MESSAGE(
        s_counter - s_history >= 100,
        ("The quiet band this build compiled scores " +
         std::to_string(s_history) + " against the countermove band's " +
         std::to_string(s_counter) + ", a clearance of " +
         std::to_string(s_counter - s_history) +
         " and not the 100 the ordering bands are spaced by."));

    // The floor. Every branch score_move() can take other than the history one
    // returns a band constant or a capture score, and the lowest of those is
    // the countermove's -- so the malused half of the quiet band has to stand
    // clear of it too, and by the same 100. This is the edge that did not exist
    // before S093 and the edge S025 would arrive at.
    CHECK_MESSAGE(
        s_counter - s_history_malused >= 100,
        ("The malused edge of the quiet band scores " +
         std::to_string(s_history_malused) +
         " against the countermove band's " + std::to_string(s_counter) +
         ", a clearance of " + std::to_string(s_counter - s_history_malused) +
         " and not the 100 the ordering bands are spaced by."));

    // And nothing occupies the malused half. Every other band this position can
    // produce stands above the whole closed interval, so a maximally malused
    // quiet is the lowest score the ordering can hand out. A band added below
    // history fails here. Measured against the widest span the ranges admit and
    // not against the compiled one, for the reason the ceiling above is.
    const int lowest_other_band =
        std::min({s_capture, s_killer0, s_killer1, s_counter});

    CHECK_MESSAGE(
        lowest_other_band - widest_span >= 100,
        ("The lowest non-history band scores " +
         std::to_string(lowest_other_band) +
         ", which does not stand 100 clear of the whole quiet band [" +
         std::to_string(-widest_span) + ", " + std::to_string(widest_span) +
         "]."));
  }

  // S023's accepts, written before any score changed, as the step file's
  // Promoted section asks: the ordering bands stay disjoint, discharged by a
  // case ctest runs and not by reading a diff (2026-08-13_plan_review.2-F06).
  // The cheapest capture there is -- the king taking a pawn -- is scored
  // against a killer at the same ply, and the capture has to win. CLAUDE.md's
  // hazard: the bands clear each other by 100, a term added to a capture's
  // score can invert this, and the symptom is lost rating and not a wrong node
  // count.
  //
  // Kept when S023's first verdict was reverted, with its capture-history
  // record loop taken out: the table it planted left with the verdict, and
  // the bands the case guards did not.
  TEST_CASE_FIXTURE(eval_fixture_t,
                    "a king capturing a pawn outranks a killer at the same ply")
  {
    // The rook gives the side to move quiet moves, and the black pawn on e2 is
    // the king's to take: the same board the case above reads its 100 from.
    REQUIRE(load_FEN("4k3/8/8/8/8/8/4p3/R3K3 w - - 0 1", &game));

    move_t moves[MAX_MOVES];
    const size_t count = legal_moves(&game, moves);

    move_t king_takes_pawn = 0;
    move_t killer = 0;

    for (size_t i = 0; i < count; ++i) {
      if (MOVE_CAPTURE(moves[i])) {
        if (MOVE_PIECE(moves[i]) == W_KING) { king_takes_pawn = moves[i]; }
      } else if (MOVE_PROMOTED(moves[i]) == TO_NONE && killer == 0) {
        killer = moves[i];
      }
    }

    // The capture this case is about, and nothing that would make it a
    // different band: the dearest attacker taking the cheapest victim, with no
    // promotion bonus on top.
    REQUIRE(king_takes_pawn != 0);
    REQUIRE(killer != 0);
    REQUIRE_EQ(game.board.squares[MOVE_TO(king_takes_pawn)], B_PAWN);
    REQUIRE_EQ(MOVE_PROMOTED(king_takes_pawn), TO_NONE);

    const size_t ply = 3;

    search_state_t state = {};
    state.killer_moves[0][ply] = killer;

    // The killer is scored as a killer at this ply: the same quiet one ply
    // away, where no slot holds it, scores below it. Without this the case
    // could be comparing the capture against a plain quiet.
    REQUIRE(score_move(&game, &state, killer, 0, ply, 0) >
            score_move(&game, &state, killer, 0, ply + 1, 0));

    const int s_capture = score_move(&game, &state, king_takes_pawn, 0, ply, 0);
    const int s_killer = score_move(&game, &state, killer, 0, ply, 0);

    CHECK_MESSAGE(
        s_capture > s_killer,
        ("The king taking a pawn scores " + std::to_string(s_capture) +
         " against the killer's " + std::to_string(s_killer) +
         " at the same ply: the capture band no longer clears the "
         "killer band."));
  }

  TEST_CASE_FIXTURE(eval_fixture_t, "a promotion outranks a plain quiet move")
  {
    REQUIRE(load_FEN("6k1/4P3/8/8/8/8/8/4K3 w - - 0 1", &game));

    move_t moves[MAX_MOVES];
    const size_t count = legal_moves(&game, moves);

    move_t promotion = 0;
    move_t quiet = 0;

    for (size_t i = 0; i < count; ++i) {
      if (MOVE_PROMOTED(moves[i]) == TO_QUEEN) { promotion = moves[i]; }
      if (MOVE_PROMOTED(moves[i]) == TO_NONE && quiet == 0) {
        quiet = moves[i];
      }
    }

    REQUIRE(promotion != 0);
    REQUIRE(quiet != 0);

    const search_state_t state = {};

    REQUIRE(score_move(&game, &state, promotion, 0, 0, 0) >
            score_move(&game, &state, quiet, 0, 0, 0));
  }

  TEST_CASE_FIXTURE(eval_fixture_t, "queen promotion outranks knight promotion")
  {
    REQUIRE(load_FEN("6k1/4P3/8/8/8/8/8/4K3 w - - 0 1", &game));

    move_t moves[MAX_MOVES];
    const size_t count = legal_moves(&game, moves);

    move_t to_queen = 0;
    move_t to_knight = 0;

    for (size_t i = 0; i < count; ++i) {
      if (MOVE_PROMOTED(moves[i]) == TO_QUEEN) { to_queen = moves[i]; }
      if (MOVE_PROMOTED(moves[i]) == TO_KNIGHT) { to_knight = moves[i]; }
    }

    REQUIRE(to_queen != 0);
    REQUIRE(to_knight != 0);

    const search_state_t state = {};

    REQUIRE(score_move(&game, &state, to_queen, 0, 0, 0) >
            score_move(&game, &state, to_knight, 0, 0, 0));
  }
}


// S118's pawn table, DEC-332. A cached evaluation has one way of being wrong
// that nothing else here can see: it answers, and the answer belongs to some
// other position. So every case holds the two forms equal on a table that has
// demonstrably been read -- each states the slot's contents the read depends
// on, because a table nobody reads agrees with the pure form on everything.
//
// Mutations: tools/mutants/S118_pawn_cache.py.
namespace
{

game_t pawn_table_other;

struct pawn_table_fixture_t : eval_fixture_t
{
  pawn_table_fixture_t() { initialize_game_const_data(&pawn_table_other); }
};

// Zeroed, on the heap: 128 KiB, and these cases want one each.
std::unique_ptr<pawn_table_t> fresh_pawn_table()
{ return std::make_unique<pawn_table_t>(); }

const pawn_entry_t& pawn_slot(const pawn_table_t& table, const game_t& g)
{ return table.entries[g.board.pawn_hash & (PAWN_TABLE_ENTRIES - 1)]; }

const pawn_shelter_t& pawn_slot_shelter(const pawn_table_t& table,
                                        const game_t& g)
{ return table.shelter[g.board.pawn_hash & (PAWN_TABLE_ENTRIES - 1)]; }

bool pawn_slot_holds(const pawn_table_t& table, const game_t& g)
{
  const pawn_entry_t& entry = pawn_slot(table, g);

  return entry.white_pawns == g.board.bitboards[W_PAWN] &&
         entry.black_pawns == g.board.bitboards[B_PAWN];
}

// Two positions with one pawn structure whose difference is one term outside
// the entry, each named by what differs. Pieces and kings only, so the pass
// cannot tell them apart and the second call of a pair is a hit.
struct same_pawns_t
{
  const char* what;
  const char* first;
  const char* second;
};

constexpr same_pawns_t same_pawns[] = {
    {"own king's distance to a passer's push square",
     "4k3/8/8/8/8/P7/8/4K3 w - - 0 1", "4k3/8/8/8/8/P7/8/K7 w - - 0 1"},
    {"enemy king's distance to a passer's push square",
     "4k3/8/8/8/8/P7/8/4K3 w - - 0 1", "8/8/8/k7/8/P7/8/4K3 w - - 0 1"},
    {"a piece on a passer's push square", "4k3/8/8/8/8/P7/8/4K3 w - - 0 1",
     "4k3/8/8/8/n7/P7/8/4K3 w - - 0 1"},
    {"an enemy rook on a passer's push square's rank",
     "4k3/8/8/8/8/P7/8/4K3 w - - 0 1", "4k3/8/8/8/7r/P7/8/4K3 w - - 0 1"},
    {"a rook on an open file", "4k3/8/8/8/8/P7/8/R3K3 w - - 0 1",
     "4k3/8/8/8/8/P7/8/4K2R w - - 0 1"},
    {"a rook on a half open file", "4k3/7p/8/8/8/P7/8/R3K3 w - - 0 1",
     "4k3/7p/8/8/8/P7/8/4K2R w - - 0 1"},
    {"the bishop pair", "4k3/8/8/8/8/P7/8/2N1KB2 w - - 0 1",
     "4k3/8/8/8/8/P7/8/2B1KB2 w - - 0 1"},
    {"a knight in a trap", "k7/5p2/8/8/7N/P7/8/4K3 w - - 0 1",
     "k6N/5p2/8/8/8/P7/8/4K3 w - - 0 1"},
    {"a rook hemmed in by its own king", "4k3/8/8/8/8/P7/8/4K2R w - - 0 1",
     "4k3/8/8/8/8/P7/8/5K1R w - - 0 1"},
    // S102's: an outpost cell and the pieces product read pieces, so they
    // sit outside the entry; the product's count is the entry's byte.
    {"a knight on an outpost", "4k3/8/8/8/3P4/8/8/4K1N1 w - - 0 1",
     "4k3/8/8/4N3/3P4/8/8/4K3 w - - 0 1"},
    {"one piece more over the same space count",
     "4k3/8/8/8/3P4/8/8/4K3 w - - 0 1", "4k3/8/8/8/3P4/8/8/N3K3 w - - 0 1"},
};

bool outside_counts_differ(const board_t* a, const board_t* b)
{
  passer_family_t family_a, family_b;
  passer_family_counts(a, &family_a);
  passer_family_counts(b, &family_b);

  int placement_a[2][7];
  int placement_b[2][7];
  piece_placement_counts(a, placement_a);
  piece_placement_counts(b, placement_b);

  outpost_space_t outposts_a;
  outpost_space_t outposts_b;
  outpost_space_counts(a, &outposts_a);
  outpost_space_counts(b, &outposts_b);

  return std::memcmp(&family_a.free, &family_b.free, sizeof(family_a.free)) ||
         std::memcmp(&family_a.safe, &family_b.safe, sizeof(family_a.safe)) ||
         std::memcmp(&family_a.king_own, &family_b.king_own,
                     sizeof(family_a.king_own)) ||
         std::memcmp(&family_a.king_enemy, &family_b.king_enemy,
                     sizeof(family_a.king_enemy)) ||
         std::memcmp(placement_a, placement_b, sizeof(placement_a)) ||
         std::memcmp(outposts_a.outpost, outposts_b.outpost,
                     sizeof(outposts_a.outpost)) ||
         std::memcmp(outposts_a.space, outposts_b.space,
                     sizeof(outposts_a.space));
}

}  // namespace


TEST_SUITE("evaluation: pawn table")
{
  // The accepts' test. Two structures in one slot under one 64-bit key, which
  // no search can arrange and a planted key can: a verifier of anything less
  // than both bitboards answers the second with the first's entry. Each pair
  // shares one colour's pawns, so a verifier reading only the other is caught
  // too, and each runs in both orders.
  TEST_CASE_FIXTURE(pawn_table_fixture_t,
                    "a forced collision recomputes and never answers for "
                    "another structure")
  {
    const char* const passers_both = "4k3/pppp4/8/8/8/8/4PPPP/4K3 w - - 0 1";
    const char* const black_differs = "4k3/4pppp/8/8/8/8/4PPPP/4K3 w - - 0 1";
    const char* const white_differs = "4k3/pppp4/8/8/8/8/PPPP4/4K3 w - - 0 1";

    const std::pair<const char*, const char*> pairs[] = {
        {passers_both, black_differs},
        {black_differs, passers_both},
        {passers_both, white_differs},
        {white_differs, passers_both},
    };

    for (const auto& pair : pairs) {
      const std::string first = pair.first;
      const std::string second = pair.second;
      CAPTURE(first);
      CAPTURE(second);
      REQUIRE(load_FEN(first, &game));
      REQUIRE(load_FEN(second, &pawn_table_other));

      // The collision: not two keys that share a slot, the same key.
      pawn_table_other.board.pawn_hash = game.board.pawn_hash;

      auto table = fresh_pawn_table();

      CHECK_EQ(evaluate(&game.board, table.get()), evaluate(&game.board));
      REQUIRE(pawn_slot_holds(*table, game));

      const pawn_entry_t held = pawn_slot(*table, game);

      // What makes the case bite: the slot, read for the second position,
      // holds something the second position's pass does not produce.
      REQUIRE_FALSE(pawn_slot_holds(*table, pawn_table_other));

      CHECK_EQ(evaluate(&pawn_table_other.board, table.get()),
               evaluate(&pawn_table_other.board));
      CHECK(pawn_slot_holds(*table, pawn_table_other));

      const pawn_entry_t& replaced = pawn_slot(*table, pawn_table_other);
      REQUIRE(
          (held.passers != replaced.passers || held.score != replaced.score));

      CHECK_EQ(evaluate(&game.board, table.get()), evaluate(&game.board));
      CHECK(pawn_slot_holds(*table, game));
    }
  }

  // The whole list twice through one table, which a real slot collision is
  // free to hit in the second pass, and each position twice in a row, whose
  // second call is a hit by construction: the slot was just written. A hit that
  // moved a score by anything shows here; what cannot be told from a recompute
  // is the next case's.
  TEST_CASE_FIXTURE(pawn_table_fixture_t,
                    "every test position reads the same through the table")
  {
    auto table = fresh_pawn_table();
    size_t checked = 0;
    size_t still_held = 0;

    for (int pass = 0; pass < 2; ++pass) {
      for (const std::string& fen : all_test_fens()) {
        CAPTURE(fen);
        REQUIRE(load_FEN(fen, &game));

        if (pass == 1 && pawn_slot_holds(*table, game)) { still_held++; }

        const int pure = evaluate(&game.board);

        REQUIRE_EQ(evaluate(&game.board, table.get()), pure);
        REQUIRE(pawn_slot_holds(*table, game));
        REQUIRE_EQ(evaluate(&game.board, table.get()), pure);
        checked++;
      }
    }

    REQUIRE(checked > 100);
    REQUIRE(still_held > 0);
  }

#ifdef NDEBUG
  // That a hit answers from the entry at all, which agreement cannot show: a
  // table that recomputed on every call would pass every other case here and
  // be slower than none. The planted score is what the entry says and the pass
  // does not. Release only: the Debug build asserts every hit against a fresh
  // pass, and this one is planted to fail that.
  TEST_CASE_FIXTURE(pawn_table_fixture_t, "a hit answers from the entry")
  {
    REQUIRE(load_FEN("4k3/pppp4/8/8/8/8/4PPPP/4K3 w - - 0 1", &game));

    auto table = fresh_pawn_table();
    const int pure = evaluate(&game.board, table.get());

    REQUIRE(pawn_slot_holds(*table, game));

    table->entries[game.board.pawn_hash & (PAWN_TABLE_ENTRIES - 1)].score +=
        make_score(48, 48);

    CHECK_NE(evaluate(&game.board, table.get()), pure);
  }

  // The same for S102's byte, the space count the pieces product decodes
  // (src/data_structures.hpp): a planted count must move the score wherever
  // the product weighs, and nothing reads the byte where it does not -- at
  // the family's identity the product is compiled out (DEC-351 (6)).
  TEST_CASE_FIXTURE(pawn_table_fixture_t,
                    "a hit answers the space count from the entry's byte")
  {
    REQUIRE(load_FEN("4k3/pppp4/8/8/8/8/4PPPP/R3K3 w - - 0 1", &game));

    outpost_space_t counts;
    outpost_space_counts(&game.board, &counts);
    REQUIRE(counts.space[WHITE][SPACE_PIECES] != 0);

    auto table = fresh_pawn_table();
    const int pure = evaluate(&game.board, table.get());

    REQUIRE(pawn_slot_holds(*table, game));

    pawn_entry_t& entry =
        table->entries[game.board.pawn_hash & (PAWN_TABLE_ENTRIES - 1)];
    entry.white_space_less = static_cast<int8_t>(entry.white_space_less - 3);

    if (space_score[SPACE_PIECES] != 0) {
      CHECK_NE(evaluate(&game.board, table.get()), pure);
    } else {
      CHECK_EQ(evaluate(&game.board, table.get()), pure);
    }
  }
#endif

  // What the entry must not hold. Piece placement and S123's increments and
  // king distances read pieces and kings, so one structure has many values of
  // them: stored, the second position of a pair would read the first's. Each
  // pair is checked to differ in a count outside the entry, in both orders and
  // in both colours.
  TEST_CASE_FIXTURE(pawn_table_fixture_t,
                    "the same pawns with other pieces read their own terms")
  {
    for (const same_pawns_t& pair : same_pawns) {
      const std::string what = pair.what;
      CAPTURE(what);

      const std::string fens[][2] = {
          {pair.first, pair.second},
          {pair.second, pair.first},
          {mirror_fen(pair.first), mirror_fen(pair.second)},
          {mirror_fen(pair.second), mirror_fen(pair.first)},
      };

      for (const auto& fen : fens) {
        CAPTURE(fen[0]);
        CAPTURE(fen[1]);
        REQUIRE(load_FEN(fen[0], &game));
        REQUIRE(load_FEN(fen[1], &pawn_table_other));

        REQUIRE_EQ(game.board.pawn_hash, pawn_table_other.board.pawn_hash);
        REQUIRE_EQ(game.board.bitboards[W_PAWN],
                   pawn_table_other.board.bitboards[W_PAWN]);
        REQUIRE_EQ(game.board.bitboards[B_PAWN],
                   pawn_table_other.board.bitboards[B_PAWN]);
        REQUIRE(outside_counts_differ(&game.board, &pawn_table_other.board));

        auto table = fresh_pawn_table();

        CHECK_EQ(evaluate(&game.board, table.get()), evaluate(&game.board));
        REQUIRE(pawn_slot_holds(*table, pawn_table_other));

        CHECK_EQ(evaluate(&pawn_table_other.board, table.get()),
                 evaluate(&pawn_table_other.board));
      }
    }
  }

  // INV-5 through the table: a position and its mirror agree, each read through
  // one shared table, and a second pass reads the entries the first left. The
  // entry is White relative and the sign is resolved after it, so a colour
  // dropped or swapped anywhere in it breaks here and nowhere near as often in
  // the case above, whose second call is the same position.
  TEST_CASE_FIXTURE(pawn_table_fixture_t,
                    "a mirrored position reads the same through one table")
  {
    auto table = fresh_pawn_table();
    size_t checked = 0;

    for (int pass = 0; pass < 2; ++pass) {
      for (const std::string& fen : all_test_fens()) {
        const std::string flipped = mirror_fen(fen);

        CAPTURE(fen);
        REQUIRE(load_FEN(fen, &game));
        REQUIRE(load_FEN(flipped, &mirrored));

        const int score = evaluate(&game.board, table.get());
        REQUIRE(pawn_slot_holds(*table, game));

        const int mirrored_score = evaluate(&mirrored.board, table.get());
        REQUIRE(pawn_slot_holds(*table, mirrored));

        REQUIRE_EQ(score, mirrored_score);
        REQUIRE_EQ(score, evaluate(&game.board));
        checked++;
      }
    }

    REQUIRE(checked > 100);
  }

  // No side to move in the key, none in the entry: one structure, one entry,
  // and the sign is applied to the sum after the read.
  TEST_CASE_FIXTURE(pawn_table_fixture_t, "both sides to move read one entry")
  {
    REQUIRE(load_FEN("4k3/ppp5/8/8/8/8/5PP1/4K3 w - - 0 1", &game));
    REQUIRE(load_FEN("4k3/ppp5/8/8/8/8/5PP1/4K3 b - - 0 1", &pawn_table_other));
    REQUIRE_EQ(game.board.pawn_hash, pawn_table_other.board.pawn_hash);

    auto table = fresh_pawn_table();

    CHECK_EQ(evaluate(&game.board, table.get()), evaluate(&game.board));
    REQUIRE(pawn_slot_holds(*table, pawn_table_other));

    const pawn_entry_t held = pawn_slot(*table, game);

    CHECK_EQ(evaluate(&pawn_table_other.board, table.get()),
             evaluate(&pawn_table_other.board));
    CHECK_EQ(pawn_slot(*table, game).score, held.score);
  }

  // Key 0, the slot every pawnless position shares, and an empty table's every
  // entry reads as that structure's. The zeros have to be true: no pawn term,
  // no passer and no file. The rooks are there because those file sets are what
  // they read: a position this empty tells the two apart only through them.
  TEST_CASE_FIXTURE(pawn_table_fixture_t,
                    "an empty entry is the pawnless board's own")
  {
    REQUIRE(load_FEN("4k3/8/8/8/8/8/8/R3K2R w - - 0 1", &game));
    REQUIRE_EQ(game.board.pawn_hash, hash_t{0});

    auto table = fresh_pawn_table();

    REQUIRE(pawn_slot_holds(*table, game));

    CHECK_EQ(evaluate(&game.board, table.get()), evaluate(&game.board));

    const pawn_entry_t& entry = pawn_slot(*table, game);

    CHECK_EQ(entry.score, 0);
    CHECK_EQ(entry.passers, bb_t{0});
    CHECK_EQ(entry.white_files, 0);
    CHECK_EQ(entry.black_files, 0);
  }

  // The zero-slot rule (src/data_structures.hpp, DEC-351 (5)) field by field
  // and byte for byte: the pass's entry for no pawns is all zeros. The entry
  // is filled with another pattern first, so a field the pass leaves
  // unwritten shows as that pattern, and every field the entry gains is held
  // here with no edit.
  TEST_CASE("a pawnless structure's entry is the zero slot")
  {
    pawn_entry_t entry;
    std::memset(&entry, 0xA5, sizeof(entry));
    pawn_entry_collected(bb_t{0}, bb_t{0}, &entry);

    CHECK_EQ(entry.white_pawns, bb_t{0});
    CHECK_EQ(entry.black_pawns, bb_t{0});
    CHECK_EQ(entry.passers, bb_t{0});
    CHECK_EQ(entry.score, 0);
    CHECK_EQ(entry.white_files, 0);
    CHECK_EQ(entry.black_files, 0);
    CHECK_EQ(entry.white_space_less, 0);
    CHECK_EQ(entry.black_space_less, 0);

    const pawn_entry_t zero{};
    CHECK(std::memcmp(&entry, &zero, sizeof(entry)) == 0);
  }

  // The rule's reason (DEC-351): every pawnless board reads the zero slot
  // as a hit, and the pieces product reads its space count from it. Where
  // the two sides' knights to queens differ in number their products differ,
  // so a count the slot reads wrongly scores the board wrongly. KRvK, KQvKR
  // and KQRvKR, each as written and mirrored, through a fresh table: the slot
  // is read and never filled, and its count is the one the collecting pass
  // decodes from the entry it writes, which tests/test_eval_model.cpp holds
  // to the walk. KQvKR has one piece a side, so it holds the count and not
  // the product.
  TEST_CASE_FIXTURE(pawn_table_fixture_t,
                    "a pawnless board with unequal pieces reads its space "
                    "from the zero slot")
  {
    const std::string fens[] = {"4k3/8/8/8/8/8/8/R3K3 w - - 0 1",
                                "4k2r/8/8/8/8/8/8/Q3K3 w - - 0 1",
                                "4k2r/8/8/8/8/8/8/Q3K2R w - - 0 1"};
    const pawn_entry_t zero{};
    int products_differ = 0;

    for (const std::string& written : fens) {
      for (const std::string& fen : {written, mirror_fen(written)}) {
        CAPTURE(fen);
        REQUIRE(load_FEN(fen, &game));
        REQUIRE_EQ(game.board.pawn_hash, hash_t{0});

        outpost_space_t counts;
        outpost_space_counts(&game.board, &counts);
        products_differ += (counts.space[WHITE][SPACE_PIECES] !=
                            counts.space[BLACK][SPACE_PIECES]);

        auto table = fresh_pawn_table();

        CHECK_EQ(evaluate(&game.board, table.get()), evaluate(&game.board));

        // Read as a hit and left as it was: the zero slot answered.
        const pawn_entry_t& slot = pawn_slot(*table, game);
        REQUIRE(std::memcmp(&slot, &zero, sizeof(slot)) == 0);

        for (int colour = 0; colour < 2; ++colour) {
          CAPTURE(colour);
          CHECK_EQ(pawn_entry_space(&slot, colour),
                   counts.space[colour][SPACE_AREA]);
        }
      }
    }

    // The precondition: KRvK and KQRvKR, both ways round.
    CHECK_EQ(products_differ, 4);
  }

  // The shelter slot, DEC-332 (5). Filled by stage two and by nothing else: a
  // shortcut node leaves it empty, which is the whole reason it is apart from
  // the entry and the reason its line is not paid for there.
  TEST_CASE_FIXTURE(pawn_table_fixture_t,
                    "only stage two fills the shelter slot")
  {
    REQUIRE(load_FEN("4k3/ppp5/8/8/8/8/5PP1/4K3 w - - 0 1", &game));

    auto table = fresh_pawn_table();
    const int cheap = evaluate_cheap(&game.board);
    const pawn_shelter_t& slot = pawn_slot_shelter(*table, game);

    bool exact = true;
    const int beyond_beta = cheap - LAZY_EVAL_MARGIN;
    evaluate_lazy(&game.board, beyond_beta - 1000, beyond_beta, &exact,
                  table.get());

    REQUIRE_FALSE(exact);
    REQUIRE(pawn_slot_holds(*table, game));
    CHECK_EQ(slot.king[WHITE], 0);
    CHECK_EQ(slot.king[BLACK], 0);

    const int full = evaluate(&game.board);
    evaluate_lazy(&game.board, full - 1000, full + 1000, &exact, table.get());

    REQUIRE(exact);
    CHECK_EQ(slot.king[WHITE], e1 + 1);
    CHECK_EQ(slot.king[BLACK], e8 + 1);
  }

  // A king moved over the same pawns: the entry is a hit and the slot is not,
  // for that king, and only for that king. Each side moves its king in turn.
  // What makes this bite is the shelter having changed: the two positions'
  // features are checked to differ.
  TEST_CASE_FIXTURE(pawn_table_fixture_t,
                    "a king that moved reads its own shelter")
  {
    const char* const home = "4k3/5ppp/8/8/8/8/PPP5/1K6 w - - 0 1";
    const char* const pairs[][2] = {
        {home, "4k3/5ppp/8/8/8/8/PPP5/7K w - - 0 1"},
        {home, "k7/5ppp/8/8/8/8/PPP5/1K6 w - - 0 1"},
    };

    for (const auto& pair : pairs) {
      const std::string first = pair[0];
      const std::string second = pair[1];
      CAPTURE(first);
      CAPTURE(second);
      REQUIRE(load_FEN(first, &game));
      REQUIRE(load_FEN(second, &pawn_table_other));
      REQUIRE_EQ(game.board.pawn_hash, pawn_table_other.board.pawn_hash);

      int features_a[2][KS_FEATURE_COUNT];
      int features_b[2][KS_FEATURE_COUNT];
      king_safety_features(&game.board, features_a);
      king_safety_features(&pawn_table_other.board, features_b);
      REQUIRE(std::memcmp(features_a, features_b, sizeof(features_a)) != 0);

      auto table = fresh_pawn_table();

      CHECK_EQ(evaluate(&game.board, table.get()), evaluate(&game.board));
      CHECK_EQ(evaluate(&pawn_table_other.board, table.get()),
               evaluate(&pawn_table_other.board));
      CHECK_EQ(evaluate(&game.board, table.get()), evaluate(&game.board));
    }
  }

  // The slot answers for the structure its entry holds, so a replaced entry
  // takes the slot's tags with it. Same kings, same 64 bits of key, other
  // pawns: tags that survived would answer the second structure with the
  // first's shelter.
  TEST_CASE_FIXTURE(pawn_table_fixture_t,
                    "a replaced structure takes its shelter with it")
  {
    REQUIRE(load_FEN("4k3/5ppp/8/8/8/8/5PPP/6K1 w - - 0 1", &game));
    REQUIRE(load_FEN("4k3/5ppp/8/8/8/8/PPP5/6K1 w - - 0 1", &pawn_table_other));
    pawn_table_other.board.pawn_hash = game.board.pawn_hash;

    int features_a[2][KS_FEATURE_COUNT];
    int features_b[2][KS_FEATURE_COUNT];
    king_safety_features(&game.board, features_a);
    king_safety_features(&pawn_table_other.board, features_b);
    REQUIRE(std::memcmp(features_a, features_b, sizeof(features_a)) != 0);

    auto table = fresh_pawn_table();

    CHECK_EQ(evaluate(&game.board, table.get()), evaluate(&game.board));
    REQUIRE_EQ(pawn_slot_shelter(*table, game).king[WHITE], g1 + 1);

    CHECK_EQ(evaluate(&pawn_table_other.board, table.get()),
             evaluate(&pawn_table_other.board));
    CHECK_EQ(evaluate(&game.board, table.get()), evaluate(&game.board));
  }

  // A king on a8, square 0, against an empty slot. A tag that was the square
  // itself would read the empty slot's zeros as this king's shelter, and a king
  // with open files around it does not have a shelter of zero.
  TEST_CASE_FIXTURE(pawn_table_fixture_t, "an empty slot is not a king's on a8")
  {
    const char* const fens[] = {"k7/8/8/8/8/8/8/1R2K2R w - - 0 1",
                                "K7/8/8/8/8/8/8/1r2k2r b - - 0 1"};

    for (const std::string fen : fens) {
      CAPTURE(fen);
      REQUIRE(load_FEN(fen, &game));

      int features[2][KS_FEATURE_COUNT];
      king_safety_features(&game.board, features);

      const int on_a8 =
          (game.board.bitboards[W_KING] == (BB_1 << a8)) ? WHITE : BLACK;
      REQUIRE_EQ(game.board.bitboards[on_a8 == WHITE ? W_KING : B_KING],
                 BB_1 << a8);
      REQUIRE(features[on_a8][KS_OPEN_FILE] > 0);

      auto table = fresh_pawn_table();

      CHECK_EQ(evaluate(&game.board, table.get()), evaluate(&game.board));
      CHECK_EQ(pawn_slot_shelter(*table, game).king[on_a8], a8 + 1);
    }
  }

#ifdef NDEBUG
  // As "a hit answers from the entry", for the slot, and Release only for the
  // same reason.
  TEST_CASE_FIXTURE(pawn_table_fixture_t, "a slot's hit answers from the slot")
  {
    REQUIRE(load_FEN("4k3/ppp5/8/8/8/8/5PP1/4K3 w - - 0 1", &game));

    auto table = fresh_pawn_table();
    const int pure = evaluate(&game.board, table.get());

    table->shelter[game.board.pawn_hash & (PAWN_TABLE_ENTRIES - 1)]
        .score[WHITE] += make_score(48, 48);

    CHECK_NE(evaluate(&game.board, table.get()), pure);
  }
#endif

  // The lazy form through the table: both shortcuts and the exact path, value
  // and flag, against the pure form. Windows set off the cheap score so that
  // each path is the one taken, as "the lazy shortcut cannot change a decision"
  // does it.
  TEST_CASE_FIXTURE(pawn_table_fixture_t,
                    "the lazy form reads the same through the table")
  {
    auto table = fresh_pawn_table();
    size_t checked = 0;

    for (const std::string& fen : all_test_fens()) {
      CAPTURE(fen);
      REQUIRE(load_FEN(fen, &game));

      const int cheap = evaluate_cheap(&game.board);
      const int full = evaluate(&game.board);

      const int windows[][2] = {
          {full - 1000, full + 1000},
          {cheap - LAZY_EVAL_MARGIN - 1000, cheap - LAZY_EVAL_MARGIN},
          {cheap + LAZY_EVAL_MARGIN, cheap + LAZY_EVAL_MARGIN + 1000},
      };

      for (const auto& window : windows) {
        bool pure_exact = false;
        bool table_exact = false;

        const int pure =
            evaluate_lazy(&game.board, window[0], window[1], &pure_exact);
        const int read = evaluate_lazy(&game.board, window[0], window[1],
                                       &table_exact, table.get());

        REQUIRE(pawn_slot_holds(*table, game));
        REQUIRE_EQ(read, pure);
        REQUIRE_EQ(table_exact, pure_exact);
      }

      checked++;
    }

    REQUIRE(checked > 100);
  }
}
