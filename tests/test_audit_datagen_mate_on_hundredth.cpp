#define DOCTEST_CONFIG_IMPLEMENT_WITH_MAIN
#include <doctest.h>
#include "bitboard.hpp"
#include "data_structures.hpp"
#include "datagen_rules.hpp"

// 2026-12-01_adversarial-F06. Written by the audit at d10092f, before any fix.
// Left out of tests/CMakeLists.txt for the fix to register it. It needs
// `../tools` on the include path, as test_datagen does, and no dataset.
// Observed red at d10092f on 2026-12-01, Release, preconditions green.
// Registered by the fix, S352, which observed it red on the unfixed header,
// `CHECK( 0.5 == 1 )`, and green on the fix, both on 2026-12-01.
//
// tools/datagen_rules.hpp terminal_result() is the rule tools/datagen.cpp ends
// every self-play game by, and so the label of every row that game writes. It
// tests `halfmove_clock >= 100` first and returns a draw, before it asks
// whether the side to move has a legal move. A checkmate delivered by the
// hundredth halfmove is therefore labelled 0.5.
//
// The search holds the opposite rule and says why (src/search.cpp negamax_at,
// S162: FIDE 5.1.1 ends the game on the mate, 9.6.2 states the exception), and
// tests/test_engine.cpp "checkmate outranks the hundredth halfmove" guards it.
// So the engine plays the mating move for a win and the corpus records the
// game as drawn.
//
// The position is the one S162's own comment measures on. python-chess 1.11.2
// gives a1a8 as checkmate there, the resulting clock 100, and the outcome a
// win for White.

static game_t game;


TEST_SUITE("audit: what ends a datagen game")
{
  TEST_CASE("a mate on the hundredth halfmove is a win, not a draw")
  {
    initialize_game_const_data(&game);

    REQUIRE(load_FEN("7k/6pp/8/8/8/7n/6P1/R6K w - - 99 60", &game));

    // The precondition: one ply short of the clock the game is still on.
    REQUIRE(terminal_result(&game) < 0.0);

    move_t moves[MAX_MOVES];
    const size_t count = generate_moves(game_tables(), &game.board, moves);

    move_t mating_move = 0;

    for (size_t i = 0; i < count; ++i) {
      if (MOVE_FROM(moves[i]) == a1 && MOVE_TO(moves[i]) == a8) {
        mating_move = moves[i];
      }
    }

    REQUIRE(mating_move != 0);
    REQUIRE(make_move(&game, mating_move));

    // Checkmate with the clock at 100, by the engine's own generator: in
    // check, and no legal move.
    move_t replies[MAX_MOVES];

    REQUIRE(game.board.halfmove_clock == 100);
    REQUIRE(is_check(&game));
    REQUIRE(generate_moves(game_tables(), &game.board, replies) == 0);

    // Black is mated, so the game is White's.
    CHECK(terminal_result(&game) == 1.0);
  }
}
