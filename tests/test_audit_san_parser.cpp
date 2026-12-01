#define DOCTEST_CONFIG_IMPLEMENT_WITH_MAIN
#include <doctest.h>
#include <string>
#include "bitboard.hpp"
#include "data_structures.hpp"
#include "utils.hpp"

// 2026-12-01_adversarial-F01 and -F03. Written by the audit at d10092f, before
// any fix. Not registered in tests/CMakeLists.txt: the fix registers it and
// observes it green. It links chesso_engine and needs no dataset.
// Observed red at d10092f on 2026-12-01, Release, preconditions green.
//
// algebraic_to_move() in src/bitboard.cpp is the SAN parser tools/make_book
// and tools/pgn_to_positions read every move through, and both apply what it
// returns with make_move(), which is not a legality test.
//
// F01. The two castling tokens return before the scan of the legal list that
// every other token is matched against, so `O-O` and `O-O-O` come back as a
// castling move whether or not castling is legal. S174 made the parser fail
// closed for every other token; this is the path it left.
//
// F03. The disambiguation walk stops at the first file letter followed by a
// rank digit, so a token carrying both -- `Qh4e1`, which move_to_algebraic()
// itself writes -- records neither, and the first generated move of that piece
// to that square is returned.
//
// Every expectation below is python-chess 1.11.2's reading of the same token
// on the same FEN (chess.Board.parse_san), not a judgement made by eye.

static game_t game;

struct san_parser_fixture_t
{
  san_parser_fixture_t() { initialize_game_const_data(&game); }
};


TEST_SUITE("audit: the SAN parser")
{
  TEST_CASE_FIXTURE(san_parser_fixture_t,
                    "a castling token is a move only where castling is legal")
  {
    // The precondition: where castling is legal the token is read, and as the
    // generator's own castling move. Without this the refusals below could
    // pass on a parser that reads no castling at all.
    REQUIRE(load_FEN("r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1", &game));

    const move_t short_castle = algebraic_to_move("O-O", &game);
    const move_t long_castle = algebraic_to_move("O-O-O", &game);

    REQUIRE(short_castle != 0);
    REQUIRE(long_castle != 0);
    REQUIRE(is_move_legal(&game, short_castle));
    REQUIRE(is_move_legal(&game, long_castle));

    struct refusal_t
    {
      const char* fen;
      const char* token;
      const char* why;
    };

    const refusal_t refusals[] = {
        {DEFAULT_POSITION, "O-O", "f1 and g1 are occupied"},
        {DEFAULT_POSITION, "O-O-O", "b1, c1 and d1 are occupied"},
        {"r3k2r/8/8/8/8/8/8/R3K2R w - - 0 1", "O-O", "no castling right"},
        {"r3k2r/8/8/8/8/8/8/R3K2R w - - 0 1", "O-O-O", "no castling right"},
        {"4k3/8/8/8/8/8/8/4K3 w - - 0 1", "O-O", "no rook on the board"},
        {"r3k2r/8/8/8/8/5q2/8/R3K2R w KQkq - 0 1", "O-O",
         "f1 is attacked by the queen on f3"},
        {"r3k2r/8/8/8/8/5q2/8/R3K2R w KQkq - 0 1", "O-O-O",
         "d1 is attacked by the queen on f3"},
    };

    for (const refusal_t& refusal : refusals) {
      REQUIRE(load_FEN(refusal.fen, &game));

      const move_t move = algebraic_to_move(refusal.token, &game);

      // Not played: make_move() would assert in Debug and rewrite the board
      // in Release. The contract is the one S174 states for every other
      // token, 0 for what the position does not allow.
      CHECK_MESSAGE(move == 0,
                    (std::string(refusal.token) + " in " + refusal.fen + " (" +
                     refusal.why + ") came back as " + print_move(move)));
    }
  }


  TEST_CASE_FIXTURE(san_parser_fixture_t,
                    "a token with file and rank reads back as the move it "
                    "was written for")
  {
    // Three queens that all reach e1, placed so that the one on h4 shares its
    // file with one and its rank with the other: its move to e1 is `Qh4e1`.
    REQUIRE(load_FEN("2k5/8/8/8/4Q2Q/8/8/K6Q w - - 0 1", &game));

    move_t moves[MAX_MOVES];
    const size_t count = generate_moves(game_tables(), &game.board, moves);

    size_t with_file_and_rank = 0;

    for (size_t i = 0; i < count; ++i) {
      const std::string san = move_to_algebraic(&game, moves[i], moves, count);

      const bool file_and_rank = san.size() >= 5 && san[1] >= 'a' &&
                                 san[1] <= 'h' && san[2] >= '1' &&
                                 san[2] <= '8';

      if (file_and_rank) { ++with_file_and_rank; }

      const move_t back = algebraic_to_move(san, &game);

      CHECK_MESSAGE(back == moves[i],
                    (san + ", written for " + print_move(moves[i]) +
                     ", read back as " + print_move(back)));
    }

    // The position does produce the form under test, or the loop above proves
    // nothing about it.
    REQUIRE(with_file_and_rank >= 1);

    // And the token on its own, against python-chess: h4e1.
    const move_t named = algebraic_to_move("Qh4e1", &game);

    REQUIRE(named != 0);
    CHECK(MOVE_FROM(named) == h4);
    CHECK(MOVE_TO(named) == e1);
  }
}
