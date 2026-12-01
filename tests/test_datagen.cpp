#define DOCTEST_CONFIG_IMPLEMENT_WITH_MAIN
#include <doctest.h>
#include "bitboard.hpp"
#include "data_structures.hpp"
#include "datagen_rules.hpp"
#include "test_helpers.hpp"

// What ends a datagen self-play game, tools/datagen_rules.hpp's
// terminal_result(), the function tools/datagen.cpp plays every game by. S331.
//
// Until S331 it drew a game on is_position_repeated(), a two-fold anywhere,
// while the search since S207 (DEC-173) reads one earlier occurrence in the
// game as no draw. So the engine repeated a position once when it saw no
// reason not to, and datagen scored the game a draw the laws do not: FIDE 9.2
// and the match harness end a game on the third occurrence.
//
//   1. a position on the board for the second time does not end the game.
//      Precondition: it is the second occurrence, read from the engine's own
//      classify_repetition(), and is_position_repeated(), the rule before
//      S331, fires on it. Observed red before the fix: 0.5. Twice: the start
//      position, whose first occurrence is history entry 0, and the position
//      after 1.e4 e5, whose first is entry 2. The second kills the root-0
//      form, classify_repetition(..., 0), which draws any match above entry
//      0 and so is the two-fold rule again everywhere but at the start.
//   2. the third occurrence still ends it, as a draw.
//
// S352: the order the rules are read in, the laws'. FIDE 5.1.1 and 5.2.1 end
// the game the moment mate or stalemate is on the board, 9.6.2 puts a mate
// above the move-count rule, then a dead position (5.2.2), then the two draws
// of Article 9. Until S352 the fifty-move clock was read first, and a mate
// whose move took it to 100 was scored 0.5 (2026-12-01_adversarial-F06; White's
// mate there is test_audit_datagen_mate_on_hundredth). One case a kind:
//
//   3. a mate before the hundredth halfmove is the mating side's, either side.
//   4. a mate on the hundredth halfmove is too: Black's, the mirror of the
//      audit's. Precondition: the clock at 100, where the clock rule fires.
//   5. a stalemate is a draw, at clock 0 and at 100. Precondition: no legal
//      move, so the branch that scores a mate is the one reached.
//   6. the clock alone ends the game, drawn: the audit's position with the
//      rook played to b1 and not a8, so the pair differs only in the mate.
//   7. material that cannot mate ends it, drawn.
//   8. the clock is read before the repetition, so `recurred` stays false
//      where the clock decides, as S331's counts were taken. Precondition: the
//      position on the board recurred, and the flag says so at a lower clock.
//
// Mate before the clock is the only one of these the order before S352 got
// wrong, case 4. The others hold under both orders and pin the order from
// here on.
//
// Every position is a tool's and not the board read by eye. The mate is
// S162's position, the one the audit's file plays, and its mirror by
// python-chess's Board.mirror(); the stalemate is test_engine's and
// test_search's, read there by Stockfish and python-chess; the knight is
// test_search's "one knight". adocs/data/S352_positions.py prints
// python-chess's reading of each (adocs/data/S352_positions.txt):
//
//   R6k/6pp/8/8/8/7n/6P1/7K b - - 1 60     checkmate, White wins
//   7k/6p1/7N/8/8/8/6PP/r6K w - - 1 61     checkmate, Black wins
//   7k/6p1/7N/8/8/8/6PP/r6K w - - 100 61   checkmate, Black wins
//   7k/5Q2/6K1/8/8/8/8/8 b - - 100 60      stalemate
//   7k/6pp/8/8/8/7n/6P1/1R5K b - - 100 60  9 legal moves, the fifty-move rule
//   7k/8/8/8/8/8/8/KN6 w - - 0 1           5 legal moves, insufficient material

namespace
{

struct datagen_fixture_t
{
  game_t game;
  datagen_fixture_t() { initialize_game_const_data(&game); }

  // Ng1-f3, Ng8-f6, Nf3-g1, Nf6-g8: the start position again, White to move,
  // with the same castling rights and no en passant square.
  void shuffle_knights()
  {
    REQUIRE(play_move(&game, g1, f3));
    REQUIRE(play_move(&game, g8, f6));
    REQUIRE(play_move(&game, f3, g1));
    REQUIRE(play_move(&game, f6, g8));
  }

  repetition_kind_t kind() const
  { return classify_repetition(&game.history, &game.board, game.history.size); }

  // An int, so a failure prints the number and not the character a uint8_t
  // stringifies as.
  int halfmoves() const { return game.board.halfmove_clock; }

  size_t legal_count()
  {
    move_t moves[MAX_MOVES];
    return legal_moves(&game, moves);
  }
};

}  // namespace


TEST_SUITE("datagen: what ends a game")
{
  TEST_CASE_FIXTURE(datagen_fixture_t,
                    "a position occurring a second time does not end the game")
  {
    REQUIRE(load_FEN(DEFAULT_POSITION, &game));
    size_t first_entry = 0;

    SUBCASE("the start position") {}

    SUBCASE("the position after 1.e4 e5")
    {
      REQUIRE(play_move(&game, e2, e4));
      REQUIRE(play_move(&game, e7, e5));
      first_entry = 2;
    }

    REQUIRE_LT(terminal_result(&game), 0.0);
    const uint64_t first = game.board.hash;
    REQUIRE_EQ(game.history.size, first_entry);

    shuffle_knights();

    // Precondition: the position is on the board for the second time, its
    // first occurrence at history entry `first_entry`, and the two-fold rule
    // before S331 would have ended the game here.
    REQUIRE_EQ(game.board.hash, first);
    REQUIRE_EQ(game.history.entries[first_entry].hash, first);
    REQUIRE_EQ(kind(), repetition_kind_t::ONCE_PRE_ROOT);
    REQUIRE(is_position_repeated(&game.history, &game.board));

    CHECK_LT(terminal_result(&game), 0.0);
  }

  TEST_CASE_FIXTURE(datagen_fixture_t, "the third occurrence ends it, drawn")
  {
    REQUIRE(load_FEN(DEFAULT_POSITION, &game));
    const uint64_t start = game.board.hash;

    shuffle_knights();
    REQUIRE_EQ(kind(), repetition_kind_t::ONCE_PRE_ROOT);

    shuffle_knights();

    // Precondition: the third occurrence, the one the laws end a game on.
    REQUIRE_EQ(game.board.hash, start);
    REQUIRE_EQ(kind(), repetition_kind_t::DRAW);

    CHECK_EQ(terminal_result(&game), 0.5);
  }
}


TEST_SUITE("datagen: the order the rules are read in")
{
  TEST_CASE_FIXTURE(datagen_fixture_t,
                    "a mate before the hundredth halfmove is the mating side's")
  {
    double white_result = -1.0;

    SUBCASE("White mates")
    {
      REQUIRE(load_FEN("7k/6pp/8/8/8/7n/6P1/R6K w - - 0 60", &game));
      REQUIRE_LT(terminal_result(&game), 0.0);
      REQUIRE(play_move(&game, a1, a8));
      white_result = 1.0;
    }

    SUBCASE("Black mates")
    {
      REQUIRE(load_FEN("r6k/6p1/7N/8/8/8/6PP/7K b - - 0 60", &game));
      REQUIRE_LT(terminal_result(&game), 0.0);
      REQUIRE(play_move(&game, a8, a1));
      white_result = 0.0;
    }

    // Mate by the engine's own generator, the clock nowhere near 100.
    REQUIRE_EQ(halfmoves(), 1);
    REQUIRE(is_check(&game));
    REQUIRE_EQ(legal_count(), size_t{0});

    CHECK_EQ(terminal_result(&game), white_result);
  }

  TEST_CASE_FIXTURE(datagen_fixture_t,
                    "a mate on the hundredth halfmove is the mating side's too")
  {
    REQUIRE(load_FEN("r6k/6p1/7N/8/8/8/6PP/7K b - - 99 60", &game));

    // One ply short of the clock the game is still on.
    REQUIRE_LT(terminal_result(&game), 0.0);
    REQUIRE(play_move(&game, a8, a1));

    // Precondition: the clock at 100, where the clock rule fires. Mate by the
    // engine's own generator.
    REQUIRE_EQ(halfmoves(), 100);
    REQUIRE(is_check(&game));
    REQUIRE_EQ(legal_count(), size_t{0});

    CHECK_EQ(terminal_result(&game), 0.0);
  }

  TEST_CASE_FIXTURE(datagen_fixture_t, "a stalemate is a draw, at any clock")
  {
    SUBCASE("clock 0")
    {
      REQUIRE(load_FEN("7k/5Q2/6K1/8/8/8/8/8 b - - 0 1", &game));
      REQUIRE_EQ(halfmoves(), 0);
    }

    SUBCASE("clock 100")
    {
      REQUIRE(load_FEN("7k/5Q2/6K1/8/8/8/8/8 b - - 100 60", &game));
      REQUIRE_EQ(halfmoves(), 100);
    }

    REQUIRE(position_is_reachable(&game));

    // Precondition: no legal move, so the branch that scores a mate is the
    // one reached; only the check is missing.
    REQUIRE_EQ(legal_count(), size_t{0});
    REQUIRE_FALSE(is_check(&game));

    CHECK_EQ(terminal_result(&game), 0.5);
  }

  TEST_CASE_FIXTURE(datagen_fixture_t,
                    "the hundredth halfmove alone ends the game, drawn")
  {
    REQUIRE(load_FEN("7k/6pp/8/8/8/7n/6P1/R6K w - - 99 60", &game));
    REQUIRE_LT(terminal_result(&game), 0.0);
    REQUIRE(play_move(&game, a1, b1));

    // Precondition: the clock at 100 and nothing else to end the game -- moves
    // to play, material that can mate, no earlier occurrence.
    REQUIRE_EQ(halfmoves(), 100);
    REQUIRE_FALSE(is_check(&game));
    REQUIRE_GT(legal_count(), size_t{0});
    REQUIRE_FALSE(is_insufficient_material(&game.board));
    REQUIRE_EQ(kind(), repetition_kind_t::NONE);

    CHECK_EQ(terminal_result(&game), 0.5);
  }

  TEST_CASE_FIXTURE(datagen_fixture_t,
                    "material that cannot mate ends the game, drawn")
  {
    REQUIRE(load_FEN("7k/8/8/8/8/8/8/KN6 w - - 0 1", &game));

    // Precondition: the material test is all that ends it.
    REQUIRE(is_insufficient_material(&game.board));
    REQUIRE_GT(legal_count(), size_t{0});
    REQUIRE_LT(halfmoves(), 100);
    REQUIRE_EQ(kind(), repetition_kind_t::NONE);

    CHECK_EQ(terminal_result(&game), 0.5);
  }

  TEST_CASE_FIXTURE(datagen_fixture_t,
                    "the clock is read before the repetition")
  {
    // Precondition: the knights' shuffle from the start position, the clock
    // at 4. The position recurs, the game goes on, and the flag says so.
    bool recurred = false;

    REQUIRE(load_FEN(DEFAULT_POSITION, &game));
    shuffle_knights();
    REQUIRE_EQ(kind(), repetition_kind_t::ONCE_PRE_ROOT);
    REQUIRE_LT(terminal_result(&game, &recurred), 0.0);
    REQUIRE(recurred);

    // The same shuffle taking the clock to 100.
    REQUIRE(load_FEN(
        "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 96 1", &game));
    REQUIRE_LT(terminal_result(&game), 0.0);
    const uint64_t start = game.board.hash;

    shuffle_knights();

    REQUIRE_EQ(game.board.hash, start);
    REQUIRE_EQ(kind(), repetition_kind_t::ONCE_PRE_ROOT);
    REQUIRE_EQ(halfmoves(), 100);
    REQUIRE_GT(legal_count(), size_t{0});

    recurred = true;
    CHECK_EQ(terminal_result(&game, &recurred), 0.5);
    CHECK_FALSE(recurred);
  }
}
