#define DOCTEST_CONFIG_IMPLEMENT_WITH_MAIN
#include <doctest.h>
#include <cstdlib>
#include <set>
#include <string>
#include <vector>
#include "bitboard.hpp"
#include "data_structures.hpp"
#include "test_helpers.hpp"
#include "utils.hpp"


static game_t game;


struct movegen_fixture_t
{
  movegen_fixture_t() { initialize_game_const_data(&game); }
};


TEST_SUITE("movegen: move encoding")
{
  // The move_t bit layout is documented in a comment and used by a dozen
  // macros. Nothing else checks that the fields do not overlap.
  TEST_CASE("every field survives a round trip")
  {
    const std::vector<promotion_t> promotions = {TO_NONE, TO_KNIGHT, TO_BISHOP,
                                                 TO_ROOK, TO_QUEEN};

    for (int from = 0; from < 64; ++from) {
      for (int to = 0; to < 64; ++to) {
        for (int piece = W_PAWN; piece <= B_KING; ++piece) {
          for (const promotion_t promotion : promotions) {
            for (int flags = 0; flags < 16; ++flags) {
              const int capture = (flags >> 0) & 1;
              const int double_push = (flags >> 1) & 1;
              const int en_passant = (flags >> 2) & 1;
              const int castling = (flags >> 3) & 1;

              const move_t move = NEW_MOVE(from, to, piece, promotion, capture,
                                           double_push, en_passant, castling);

              REQUIRE_EQ(MOVE_FROM(move), from);
              REQUIRE_EQ(MOVE_TO(move), to);
              REQUIRE_EQ(MOVE_PIECE(move), piece);
              REQUIRE_EQ(MOVE_PROMOTED(move), promotion);
              REQUIRE_EQ(MOVE_CAPTURE(move) != 0, capture != 0);
              REQUIRE_EQ(MOVE_DOUBLE_PUSH(move) != 0, double_push != 0);
              REQUIRE_EQ(MOVE_EN_PASSANT(move) != 0, en_passant != 0);
              REQUIRE_EQ(MOVE_CASTLING(move) != 0, castling != 0);
            }
          }
        }
      }
    }
  }

  // score_move() indexes piece_values_abs[] with MOVE_PROMOTED(), which only
  // works because the two enums line up.
  TEST_CASE("promotion_t maps onto the white piece values")
  {
    REQUIRE_EQ(static_cast<int>(TO_KNIGHT), static_cast<int>(W_KNIGHT));
    REQUIRE_EQ(static_cast<int>(TO_BISHOP), static_cast<int>(W_BISHOP));
    REQUIRE_EQ(static_cast<int>(TO_ROOK), static_cast<int>(W_ROOK));
    REQUIRE_EQ(static_cast<int>(TO_QUEEN), static_cast<int>(W_QUEEN));
  }
}


TEST_SUITE("movegen: generation")
{
  TEST_CASE_FIXTURE(movegen_fixture_t, "never exceeds MAX_MOVES")
  {
    for (const std::string& fen : all_test_fens()) {
      REQUIRE(load_FEN(fen, &game));

      move_t moves[MAX_MOVES];
      const size_t count = generate_moves(game_tables(), &game.board, moves);

      REQUIRE_MESSAGE(count < MAX_MOVES, ("FEN: " + fen));
    }
  }

  TEST_CASE_FIXTURE(movegen_fixture_t, "castling")
  {
    struct case_t
    {
      std::string fen;
      std::string title;
      bool king_side;
      bool queen_side;
    };

    // clang-format off
    const std::vector<case_t> cases = {
      {"r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1", "both sides free",            true,  true},
      {"r3k2r/8/8/8/8/8/8/R3K2R b KQkq - 0 1", "both sides free, black",     true,  true},
      {"r3k2r/8/8/8/8/8/8/R3K2R w - - 0 1",    "no rights",                  false, false},
      {"r3k2r/8/8/8/8/8/8/R3K1NR w KQkq - 0 1","king side blocked by knight", false, true},
      {"r3k2r/8/8/8/8/8/8/RN2K2R w KQkq - 0 1","queen side blocked on b1",   true,  false},
      {"r3k2r/8/8/8/8/4r3/8/R3K2R w KQkq - 0 1","king in check",             false, false},
      {"r3k2r/8/8/8/8/5r2/8/R3K2R w KQkq - 0 1","f1 attacked",               false, true},
      {"r3k2r/8/8/8/8/3r4/8/R3K2R w KQkq - 0 1","d1 attacked",               true,  false},
      // b1 attacked is legal to castle through: only e1, d1 and c1 matter.
      {"r3k2r/8/8/8/8/1r6/8/R3K2R w KQkq - 0 1","b1 attacked is still legal",true,  true},
    };
    // clang-format on

    for (const case_t& test : cases) {
      REQUIRE(load_FEN(test.fen, &game));

      const bool white = (game.board.active_color == WHITE);
      const index_t king_from = white ? e1 : e8;
      const index_t king_to = white ? g1 : g8;
      const index_t queen_to = white ? c1 : c8;
      const piece_t king = white ? W_KING : B_KING;

      move_t moves[MAX_MOVES];
      const size_t count = legal_moves(&game, moves);

      bool found_king_side = false;
      bool found_queen_side = false;

      for (size_t i = 0; i < count; ++i) {
        if (!MOVE_CASTLING(moves[i])) { continue; }

        REQUIRE_EQ(MOVE_PIECE(moves[i]), king);
        REQUIRE_EQ(MOVE_FROM(moves[i]), king_from);

        if (MOVE_TO(moves[i]) == king_to) { found_king_side = true; }
        if (MOVE_TO(moves[i]) == queen_to) { found_queen_side = true; }
      }

      REQUIRE_MESSAGE(found_king_side == test.king_side, test.title);
      REQUIRE_MESSAGE(found_queen_side == test.queen_side, test.title);
    }
  }

  TEST_CASE_FIXTURE(movegen_fixture_t, "castling rights are lost")
  {
    // Capturing the h1 rook must clear White's king side right. The bishop
    // sits on g2 so that h1 is on its diagonal.
    REQUIRE(load_FEN("r3k2r/8/8/8/8/8/6b1/R3K2R b KQkq - 0 1", &game));

    move_t moves[MAX_MOVES];
    const size_t count = legal_moves(&game, moves);

    bool played = false;
    for (size_t i = 0; i < count; ++i) {
      if (MOVE_FROM(moves[i]) != g2 || MOVE_TO(moves[i]) != h1) { continue; }

      REQUIRE(make_move(&game, moves[i]));
      played = true;
      break;
    }

    REQUIRE(played);
    REQUIRE_EQ(game.board.castling & WK, 0);
    REQUIRE_NE(game.board.castling & WQ, 0);
  }

  TEST_CASE_FIXTURE(movegen_fixture_t, "en passant")
  {
    SUBCASE("available right after the double push")
    {
      REQUIRE(load_FEN("8/8/8/3pP3/8/8/8/4K2k w - d6 0 1", &game));

      move_t moves[MAX_MOVES];
      const size_t count = legal_moves(&game, moves);

      bool found = false;
      for (size_t i = 0; i < count; ++i) {
        if (MOVE_EN_PASSANT(moves[i])) {
          REQUIRE_EQ(MOVE_FROM(moves[i]), e5);
          REQUIRE_EQ(MOVE_TO(moves[i]), d6);
          REQUIRE(MOVE_CAPTURE(moves[i]));
          found = true;
        }
      }

      REQUIRE(found);
    }

    SUBCASE("gone once the square is not set")
    {
      REQUIRE(load_FEN("8/8/8/3pP3/8/8/8/4K2k w - - 0 1", &game));

      move_t moves[MAX_MOVES];
      const size_t count = legal_moves(&game, moves);

      // Without this the assertion below is satisfied by an empty move list.
      REQUIRE(count > 0);

      for (size_t i = 0; i < count; ++i) {
        REQUIRE_FALSE(MOVE_EN_PASSANT(moves[i]));
      }
    }

    SUBCASE("illegal when it exposes the king along the rank")
    {
      // The classic case: taking en passant removes two pawns from the fifth
      // rank at once and the black rook on h5 then hits the white king.
      REQUIRE(load_FEN("8/8/8/K1pP3r/8/8/8/7k w - c6 0 1", &game));

      move_t moves[MAX_MOVES];
      const size_t count = legal_moves(&game, moves);

      REQUIRE(count > 0);

      for (size_t i = 0; i < count; ++i) {
        REQUIRE_FALSE(MOVE_EN_PASSANT(moves[i]));
      }
    }
  }

  TEST_CASE_FIXTURE(movegen_fixture_t, "promotion emits all four pieces")
  {
    SUBCASE("quiet push")
    {
      REQUIRE(load_FEN("8/4P3/8/8/8/8/8/4K2k w - - 0 1", &game));

      move_t moves[MAX_MOVES];
      const size_t count = legal_moves(&game, moves);

      int promotions = 0;
      bool seen[5] = {};

      for (size_t i = 0; i < count; ++i) {
        if (MOVE_PROMOTED(moves[i]) == TO_NONE) { continue; }

        REQUIRE_EQ(MOVE_TO(moves[i]), e8);
        seen[MOVE_PROMOTED(moves[i])] = true;
        promotions++;
      }

      REQUIRE_EQ(promotions, 4);
      REQUIRE(seen[TO_QUEEN]);
      REQUIRE(seen[TO_ROOK]);
      REQUIRE(seen[TO_BISHOP]);
      REQUIRE(seen[TO_KNIGHT]);
    }

    SUBCASE("capture promotion, black")
    {
      // The white king is on g1, not f1: on f1 it would be attacked by the e2
      // pawn while Black is to move, which is not a legal position.
      REQUIRE(load_FEN("4k3/8/8/8/8/8/4p3/3R2K1 b - - 0 1", &game));

      move_t moves[MAX_MOVES];
      const size_t count = legal_moves(&game, moves);

      int capture_promotions = 0;

      for (size_t i = 0; i < count; ++i) {
        if (MOVE_PROMOTED(moves[i]) == TO_NONE) { continue; }
        if (!MOVE_CAPTURE(moves[i])) { continue; }

        REQUIRE_EQ(MOVE_TO(moves[i]), d1);
        capture_promotions++;
      }

      REQUIRE_EQ(capture_promotions, 4);
    }
  }

  TEST_CASE_FIXTURE(movegen_fixture_t, "a pinned piece cannot leave the ray")
  {
    // The knight on e4 is pinned by the rook on e8 against the king on e1.
    //
    // RE-PICKED by S223 (DEC-197): the board carried no black king at all
    // (python-chess NO_BLACK_KING) and the load boundary refuses that from S223
    // on. One is added on a8 -- off the pinning ray, attacked by nothing White
    // has and adjacent to neither king -- so the pin, the white king's move
    // list and this case's answers are untouched. python-chess reports
    // Status.VALID on the FEN below. The same re-pick is used by the two
    // `position fen` sites in tests/test_engine.cpp, which carried the same
    // board.
    REQUIRE(load_FEN("k3r3/8/8/8/4N3/8/8/4K3 w - - 0 1", &game));

    move_t moves[MAX_MOVES];
    const size_t count = legal_moves(&game, moves);

    // The loop below asserts an absence, so it passes over an empty list and
    // would go on passing if the generator returned nothing at all. Establish
    // that there is a list, and that it is the king's moves rather than the
    // knight's absence being read off silence. S193,
    // 2026-09-04_test_review-F05.
    REQUIRE(position_is_reachable(&game));
    REQUIRE(count > 0);

    size_t king_moves = 0;

    for (size_t i = 0; i < count; ++i) {
      REQUIRE_NE(MOVE_PIECE(moves[i]), W_KNIGHT);
      king_moves += (MOVE_PIECE(moves[i]) == W_KING) ? 1 : 0;
    }

    REQUIRE(king_moves > 0);
  }

  TEST_CASE_FIXTURE(movegen_fixture_t, "only evasions when in check")
  {
    // The rook on e2 checks along the e file. The king can take it, or step
    // off the file to d1 or f1. d2 and f2 stay on the rook's rank and e2 is
    // the only capture, so the legal reply set is exactly three moves.
    REQUIRE(load_FEN("4k3/8/8/8/8/8/4r3/4K3 w - - 0 1", &game));

    move_t moves[MAX_MOVES];
    const size_t count = legal_moves(&game, moves);

    REQUIRE_EQ(count, 3);

    bool seen[64] = {};

    for (size_t i = 0; i < count; ++i) {
      REQUIRE_EQ(MOVE_PIECE(moves[i]), W_KING);
      REQUIRE_EQ(MOVE_FROM(moves[i]), e1);
      seen[MOVE_TO(moves[i])] = true;
    }

    REQUIRE(seen[e2]);
    REQUIRE(seen[d1]);
    REQUIRE(seen[f1]);
  }
}


TEST_SUITE("movegen: staged generation")
{
  // generate_captures() and generate_quiets() exist so a search can stop after
  // the captures when one of them causes a cutoff. That is only sound if the
  // two together are exactly generate_moves(): nothing invented, nothing lost,
  // nothing counted twice. This walks a tree over every test position and
  // checks it at every node, which is the only way a gap in the split shows up
  // before it costs a game.
  static void check_split(game_t * g, int depth, size_t* nodes_checked)
  {
    move_t all[MAX_MOVES];
    move_t captures[MAX_MOVES];
    move_t quiets[MAX_MOVES];

    const size_t all_count = generate_moves(game_tables(), &g->board, all);
    const size_t capture_count =
        generate_captures(game_tables(), &g->board, captures);
    const size_t quiet_count =
        generate_quiets(game_tables(), &g->board, quiets);

    const std::string fen = generate_FEN(&g->board);

    REQUIRE_MESSAGE(
        capture_count + quiet_count == all_count,
        ("counts disagree, FEN: " + fen + " all " + std::to_string(all_count) +
         " captures " + std::to_string(capture_count) + " quiets " +
         std::to_string(quiet_count)));

    std::vector<move_t> combined(captures, captures + capture_count);
    combined.insert(combined.end(), quiets, quiets + quiet_count);

    std::vector<move_t> expected(all, all + all_count);

    std::sort(combined.begin(), combined.end());
    std::sort(expected.begin(), expected.end());

    REQUIRE_MESSAGE(
        combined == expected,
        ("captures + quiets is not the full move list, FEN: " + fen));

    // A capture list that contains a quiet move would make quiescence search
    // the whole tree, so the classification is checked and not just the union.
    for (size_t i = 0; i < capture_count; ++i) {
      const bool tactical =
          MOVE_CAPTURE(captures[i]) || MOVE_PROMOTED(captures[i]);
      REQUIRE_MESSAGE(tactical,
                      ("quiet move in the capture list, FEN: " + fen));
    }

    for (size_t i = 0; i < quiet_count; ++i) {
      const bool tactical = MOVE_CAPTURE(quiets[i]) || MOVE_PROMOTED(quiets[i]);
      REQUIRE_MESSAGE(!tactical,
                      ("tactical move in the quiet list, FEN: " + fen));
    }

    (*nodes_checked)++;

    if (depth <= 1) { return; }

    for (size_t i = 0; i < all_count; ++i) {
      REQUIRE(make_move(g, all[i]));
      check_split(g, depth - 1, nodes_checked);
      unmake_move(g);
    }
  }


  TEST_CASE_FIXTURE(movegen_fixture_t, "captures and quiets partition the list")
  {
    size_t nodes_checked = 0;

    for (const std::string& fen : all_test_fens()) {
      REQUIRE_MESSAGE(load_FEN(fen, &game), ("FEN: " + fen));
      check_split(&game, 3, &nodes_checked);
    }

    // Guards against the loop above quietly becoming a no-op.
    REQUIRE(nodes_checked > 1000);
  }
}


TEST_SUITE("movegen: gives check before the move is made")
{
  // S268. move_gives_check() answers, from the board before the move, what
  // make_move() followed by is_check() answers after it. The search skips a
  // move a pruning rule selected on that answer without ever making it, so a
  // wrong `false` prunes a checking move -- the hazard CLAUDE.md names -- and
  // a wrong `true` searches a move the rule meant to skip. The oracle is the
  // engine's own make_move() and is_check(), on every legal move of a tree
  // walk.
  enum check_kind_t
  {
    KIND_QUIET,
    KIND_CAPTURE,
    KIND_KING,
    KIND_EN_PASSANT,
    KIND_CASTLING,
    KIND_PROMOTION,
    KIND_COUNT
  };

  const char* const kind_names[KIND_COUNT] = {
      "quiet", "capture", "king", "en passant", "castling", "promotion"};

  // How often each kind of move was seen to give check, and how: `direct` is
  // a checker standing where the move put a piece (the castling rook's square
  // included), `discovered` a checker anywhere else. Read off the engine's own
  // checkers after the move, so the corpus is shown to contain each case
  // rather than assumed to.
  struct kind_tally_t
  {
    size_t checking = 0;
    size_t not_checking = 0;
    size_t direct = 0;
    size_t discovered = 0;
  };

  struct check_tally_t
  {
    kind_tally_t kinds[KIND_COUNT];
    size_t knight_promotion_checks = 0;
  };

  static check_kind_t kind_of(move_t move)
  {
    if (MOVE_CASTLING(move)) { return KIND_CASTLING; }
    if (MOVE_EN_PASSANT(move)) { return KIND_EN_PASSANT; }
    if (MOVE_PROMOTED(move) != TO_NONE) { return KIND_PROMOTION; }
    if (MOVE_PIECE(move) == W_KING || MOVE_PIECE(move) == B_KING) {
      return KIND_KING;
    }
    return MOVE_CAPTURE(move) ? KIND_CAPTURE : KIND_QUIET;
  }

  static void check_agreement(game_t * g, int depth, check_tally_t* tally)
  {
    move_t moves[MAX_MOVES];
    const size_t count = generate_moves(game_tables(), &g->board, moves);

    for (size_t i = 0; i < count; ++i) {
      const move_t move = moves[i];
      const bool predicted = move_gives_check(&g->board, move);

      REQUIRE(make_move(g, move));
      const bool actual = is_check(g);

      if (predicted != actual) {
        unmake_move(g);
        const std::string said = predicted ? "check" : "no check";
        const std::string message =
            "move_gives_check() says " + said +
            " and make_move() + is_check() disagree: " + print_move(move) +
            " in " + generate_FEN(&g->board);
        FAIL(message);
      }

      kind_tally_t* kind = &tally->kinds[kind_of(move)];

      if (actual) {
        kind->checking++;

        // The castling rook lands between the king's two squares.
        bb_t placed = BB_1 << MOVE_TO(move);
        if (MOVE_CASTLING(move)) {
          placed |= BB_1 << ((MOVE_FROM(move) + MOVE_TO(move)) / 2);
        }

        const bb_t checkers = side_to_move_checkers(game_tables(), &g->board);
        if (checkers & placed) { kind->direct++; }
        if (checkers & ~placed) { kind->discovered++; }
        if (MOVE_PROMOTED(move) == TO_KNIGHT) {
          tally->knight_promotion_checks++;
        }
      } else {
        kind->not_checking++;
      }

      if (depth > 1) { check_agreement(g, depth - 1, tally); }

      unmake_move(g);
    }
  }

  // The rare shapes, each in a position built for it, because a corpus walk
  // may hold none: an en-passant capture whose victim was the piece blocking
  // a rook's rank or a bishop's diagonal, and one whose pawn checks directly;
  // both castlings checking with the rook; a knight underpromotion that checks
  // where the queen would not; a capturing promotion that uncovers the rook
  // behind it; a king stepping off its own rook's file. That each move does
  // what it is here for is python-chess's reading (`gives_check()` and the
  // checkers after the move, 2026-10-08); the test asserts nothing about any
  // single move, only the agreement and, below, that every kind occurred.
  // Each is walked with its colour-mirrored twin.
  const char* const built_fens[] = {
      "8/8/8/R2Pp2k/8/8/8/K7 w - e6 0 1",    // d5e6: the victim blocked a rank
      "8/6k1/8/4pP2/8/2B5/8/K7 w - e6 0 1",  // f5e6: it blocked a diagonal
      "8/4k3/8/3pP3/8/8/8/K7 w - d6 0 1",    // e5d6: the pawn checks itself
      "5k2/8/8/8/8/8/8/4K2R w K - 0 1",      // e1g1: the rook checks on f1
      "3k4/8/8/8/8/8/8/R3K3 w Q - 0 1",      // e1c1: the rook checks on d1
      "8/4P3/3k4/8/8/8/8/4K3 w - - 0 1",     // e7e8n checks, e7e8q does not
      "rk6/1P6/8/8/8/8/8/1R2K3 w - - 0 1",   // b7a8n uncovers the b-file
      "4k3/8/8/8/4K3/8/8/4R3 w - - 0 1",     // the king leaves its rook's file
  };

  TEST_CASE_FIXTURE(movegen_fixture_t,
                    "move_gives_check agrees with make_move and is_check")
  {
    check_tally_t tally;

    for (const char* fen : built_fens) {
      for (const std::string& oriented : {std::string(fen), mirror_fen(fen)}) {
        REQUIRE_MESSAGE(load_FEN(oriented, &game), ("FEN: " + oriented));
        REQUIRE_MESSAGE(position_is_reachable(&game), ("FEN: " + oriented));
        check_agreement(&game, 2, &tally);
      }
    }

    // The published perft positions are built to hold the tricky moves --
    // en passant out of a pin, castling through attacked squares, promotions
    // with check -- so they are walked a ply deeper than the suites' corpus.
    for (const std::string& file :
         {std::string("assets/perft_json/perft.json"),
          std::string("assets/perft_json/talkchess_perft.json")}) {
      for (const nlohmann::json& position : load_json(file)) {
        const std::string fen = position["start_fen"].get<std::string>();
        REQUIRE_MESSAGE(load_FEN(fen, &game), ("FEN: " + fen));
        check_agreement(&game, 3, &tally);
      }
    }

    for (const std::string& fen : all_test_fens()) {
      REQUIRE_MESSAGE(load_FEN(fen, &game), ("FEN: " + fen));
      check_agreement(&game, 2, &tally);
    }

    // The precondition: every kind of move both gave check and did not, and
    // every way a kind can check was seen. A king move checks by discovery
    // only, a king never attacking a king. Castling is asked for its rook's
    // direct check only -- a king that has just castled stands on its own
    // back rank with the rook beside it, and no line through the square it
    // left reaches the enemy king in any position this corpus holds.
    for (int k = 0; k < KIND_COUNT; ++k) {
      const kind_tally_t& kind = tally.kinds[k];
      const std::string name = kind_names[k];

      REQUIRE_MESSAGE(kind.checking > 0, (name + ": no move gave check"));
      REQUIRE_MESSAGE(kind.not_checking > 0, (name + ": every move checked"));

      if (k != KIND_KING) {
        REQUIRE_MESSAGE(kind.direct > 0, (name + ": no direct check"));
      }

      if (k != KIND_CASTLING) {
        REQUIRE_MESSAGE(kind.discovered > 0, (name + ": no discovered check"));
      }
    }

    REQUIRE(tally.knight_promotion_checks > 0);
  }
}


TEST_SUITE("movegen: perft")
{
  // test_perft carries the deep runs and takes minutes, so it is labelled slow
  // and nobody runs it by hand. This is a second, independent walk of the same
  // expectations, cut off at whatever depth stays cheap, and it checks the
  // columns the deep run prints but never compares: captures, en passant,
  // castles and promotions. A generator that produces the right number of
  // moves for the wrong reasons fails here.

  struct perft_counts_t
  {
    uint64_t nodes = 0;
    uint64_t captures = 0;
    uint64_t en_passant = 0;
    uint64_t castles = 0;
    uint64_t promotions = 0;
  };

  // The counters are the ones on the leaf moves, which is the convention every
  // published perft table uses.
  static void perft(game_t * g, int depth, perft_counts_t* out)
  {
    if (depth == 0) {
      out->nodes++;
      return;
    }

    move_t moves[MAX_MOVES];
    const size_t count = generate_moves(game_tables(), &g->board, moves);

    for (size_t i = 0; i < count; ++i) {
      if (!make_move(g, moves[i])) { continue; }

      if (depth == 1) {
        out->nodes++;
        if (MOVE_CAPTURE(moves[i])) { out->captures++; }
        if (MOVE_EN_PASSANT(moves[i])) { out->en_passant++; }
        if (MOVE_CASTLING(moves[i])) { out->castles++; }
        if (MOVE_PROMOTED(moves[i]) != TO_NONE) { out->promotions++; }
      } else {
        perft(g, depth - 1, out);
      }

      unmake_move(g);
    }
  }

  TEST_CASE_FIXTURE(movegen_fixture_t, "shallow perft matches every column")
  {
    // Anything past this costs more than the fast suite is allowed to.
    const uint64_t node_ceiling = 5000000;

    size_t layers_checked = 0;
    size_t columns_checked = 0;

    for (const std::string& file :
         {std::string("assets/perft_json/perft.json"),
          std::string("assets/perft_json/talkchess_perft.json")}) {
      const nlohmann::json positions = load_json(file);

      for (const nlohmann::json& position : positions) {
        const std::string fen = position["start_fen"].get<std::string>();

        for (const nlohmann::json& layer : position["depth_layers"]) {
          const int depth = layer["depth"].get<int>();
          const uint64_t nodes = layer["nodes"].get<uint64_t>();

          if (nodes > node_ceiling) { continue; }

          REQUIRE_MESSAGE(load_FEN(fen, &game), ("FEN: " + fen));

          perft_counts_t counts;
          perft(&game, depth, &counts);

          const std::string title =
              file + "\nFEN: " + fen + "\ndepth " + std::to_string(depth);

          REQUIRE_MESSAGE(counts.nodes == nodes, (title + " nodes"));

          // Only some of the published tables carry the extra columns; the
          // rest are null and there is nothing to compare against.
          const auto compare = [&](const char* column, uint64_t actual) {
            if (layer[column].is_null()) { return; }

            REQUIRE_MESSAGE(
                actual == layer[column].get<uint64_t>(),
                (title + " " + column + ": got " + std::to_string(actual) +
                 " expected " + layer[column].dump()));
            columns_checked++;
          };

          compare("captures", counts.captures);
          compare("en_passant", counts.en_passant);
          compare("castles", counts.castles);
          compare("promotions", counts.promotions);

          // The board has to come back untouched, or every later layer is
          // measuring something else.
          REQUIRE_MESSAGE(generate_FEN(&game.board) == fen, (title + " board"));

          layers_checked++;
        }
      }
    }

    // Guards against a schema change quietly turning this into a no-op.
    REQUIRE(layers_checked > 40);
    REQUIRE(columns_checked > 80);
  }
}


// S042 moved en-passant to the X-FEN convention: load_FEN keeps a parsed
// en-passant square only when a pawn of the side to move could capture on it
// (src/bitboard.cpp's en_passant_is_capturable). The rampart fixtures
// all_test_fens() reads from record in `fen` a square after every double
// push, capturable or not -- 126 of the 138 non-"-" fourth fields across the
// eight files disagree with python-chess's xfen oracle (script run at S042's
// hand-off, not kept), 130 of 142 in upstream's files since S427
// (adocs/data/S427_fixture_cases.py), whose `x-fen` field nothing here reads.
// Three examples, confirmed uncapturable with python-chess 1.11.2
// (`chess.Board(fen).has_pseudo_legal_en_passant()` is False on all three):
//   castling.json rnbq1k1r/pp1Pbppp/2p5/8/P1B5/8/1PP1N1PP/RNBQK2n b Q a3 0 8
//     -- b4, the only square a black pawn could retake from, is empty.
//   castling.json rnbqk2N/1pp1n1pp/8/p1b5/8/2P5/PP1pBPPP/RNBQ1K1R w q a6 0 9
//     -- b5, the only square a white pawn could retake from, is empty.
//   castling.json rnbq1k1r/pp1Pbppp/2p5/8/2B3P1/8/PPP1N2P/RNBQK2n b Q g3 0 8
//     -- f4 and h4, the only squares a black pawn could retake from, are
//        both empty.
// A literal string round trip against these fixtures is therefore no longer
// defensible: load_FEN can only ever move the en-passant field in one
// direction, from a specific square to "-" (the S161 sanitiser only clears,
// per en_passant_is_capturable; it never invents a square or relocates one),
// so every field is still compared exactly except the en-passant one, which
// is checked against the only two outcomes that direction admits.
static bool matches_pre_xfen_fixture(const std::string& generated,
                                     const std::string& fixture)
{
  const std::vector<std::string> gen_parts = split_string(generated);
  const std::vector<std::string> fix_parts = split_string(fixture);

  if (gen_parts.size() != 6 || fix_parts.size() != 6) { return false; }

  for (const size_t field :
       {size_t{0}, size_t{1}, size_t{2}, size_t{4}, size_t{5}}) {
    if (gen_parts[field] != fix_parts[field]) { return false; }
  }

  return gen_parts[3] == fix_parts[3] || gen_parts[3] == "-";
}


TEST_SUITE("movegen: FEN validation")
{
  // Regressions for the out-of-bounds reads and undefined shifts that a
  // malformed FEN used to trigger. Every one of these was caught by
  // AddressSanitizer before the bounds checks went in.
  TEST_CASE_FIXTURE(movegen_fixture_t, "malformed FENs are rejected")
  {
    // clang-format off
    const std::vector<std::pair<std::string, std::string>> bad = {
      {"rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq a9 0 1",  "en passant rank 9"},
      {"rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq z3 0 1",  "en passant file z"},
      {"rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNRR w KQkq - 0 1",  "nine pieces on a rank"},
      {"rnbqkbnr/pppppppp/8/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1", "nine ranks"},
      {"rnbqkbn/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",    "short rank"},
      {"rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP w KQkq - 0 1",            "seven ranks"},
      {"rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 300 1", "halfmove clock 300"},
      {"rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 0",   "fullmove 0"},
      {"rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR x KQkq - 0 1",   "bad side to move"},
      {"rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkqX - 0 1",  "bad castling section"},
      {"rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0",     "missing section"},
    };
    // clang-format on

    for (const auto& [fen, title] : bad) {
      REQUIRE_MESSAGE(load_FEN(fen, &game) == false, title);
    }
  }

  TEST_CASE_FIXTURE(movegen_fixture_t, "well formed FENs still load")
  {
    for (const std::string& fen : all_test_fens()) {
      REQUIRE_MESSAGE(load_FEN(fen, &game), ("FEN: " + fen));

      const std::string result = generate_FEN(&game.board);
      REQUIRE_MESSAGE(matches_pre_xfen_fixture(result, fen),
                      ("FEN: " + fen + "\nGenerated: " + result));
    }
  }

  TEST_CASE_FIXTURE(movegen_fixture_t, "halfmove clock at the uint8 boundary")
  {
    REQUIRE(load_FEN("4k3/8/8/8/8/8/8/4K3 w - - 255 200", &game));
    REQUIRE_EQ(game.board.halfmove_clock, 255);

    REQUIRE_FALSE(load_FEN("4k3/8/8/8/8/8/8/4K3 w - - 256 200", &game));
  }
}


// Defined in src/bitboard.cpp and deliberately not in a header: only the table
// build, tools/magic_gen and the cases below call them. Same note as the
// declarations in tools/magic_gen.cpp.
bb_t set_occupancy(uint64_t index, int mask_bit_count, bb_t attack_mask);
bb_t precompute_pawn_attacks(color_t color, index_t square);
bb_t precompute_knight_attacks(index_t square);
bb_t precompute_king_attacks(index_t square);
bb_t precompute_bishop_attack_masks(index_t square);
bb_t precompute_rook_attack_masks(index_t square);
bb_t precompute_bishop_attacks(index_t square, bb_t blocks);
bb_t precompute_rook_attacks(index_t square, bb_t blocks);


namespace
{

// The index convention, spelled out here rather than borrowed from the header
// under test: index 0 is a8 and index 63 is h1 (bb_squares_t), so a rising row
// walks down the board from the eighth rank and a rising column walks from the
// a-file to the h-file.
int test_row(int square)
{ return square / 8; }
int test_col(int square)
{ return square % 8; }

constexpr bb_t EVERY_SQUARE = ~BB_0;

}  // namespace


// S211 rewrote the eight builders in src/bitboard.cpp from the board geometry.
// These cases say what each table *is*, as a predicate over the answer rather
// than as a second way of computing it, so they hold whatever the builder does
// inside and would have read the same before the rewrite. No case here stores
// a value, so there is no golden to re-derive (DEC-142).
TEST_SUITE("movegen: attack tables")
{
  // Both directions for each leaper, which together say the table is exactly
  // the set of legal offsets that stay on the board. A builder that lost a
  // move fails the second direction; one that let a move wrap around the edge
  // of the board fails the first.
  TEST_CASE("a leaper reaches every legal offset and nothing else")
  {
    struct case_t
    {
      const char* name;
      bb_t (*table)(index_t);
      bool (*legal_offset)(int, int);
    };

    const std::vector<case_t> cases = {
        {"knight", precompute_knight_attacks,
         [](int dr, int dc) {
           // Two along one axis and one along the other.
           return (dr != 0) && (dc != 0) &&
                  ((std::abs(dr) + std::abs(dc)) == 3);
         }},
        {"king", precompute_king_attacks, [](int dr, int dc) {
           // Every neighbour, which is every offset but standing still.
           return (std::abs(dr) <= 1) && (std::abs(dc) <= 1) &&
                  ((dr != 0) || (dc != 0));
         }}};

    for (const case_t& test : cases) {
      for (int from = 0; from < 64; ++from) {
        const bb_t attacks = test.table(static_cast<index_t>(from));

        for (int to = 0; to < 64; ++to) {
          const int dr = test_row(to) - test_row(from);
          const int dc = test_col(to) - test_col(from);
          const bool reached = (attacks & (BB_1 << to)) != BB_0;

          REQUIRE_MESSAGE(reached == test.legal_offset(dr, dc),
                          (std::string(test.name) + " " + std::to_string(from) +
                           " -> " + std::to_string(to)));
        }
      }
    }
  }

  // A pawn captures one row towards the promotion rank and one column to
  // either side, and White's promotion rank is the falling index.
  TEST_CASE("a pawn attacks the two squares diagonally ahead of it")
  {
    for (const color_t color : {WHITE, BLACK}) {
      const int forward = (color == WHITE) ? -1 : 1;

      for (int from = 0; from < 64; ++from) {
        const bb_t attacks =
            precompute_pawn_attacks(color, static_cast<index_t>(from));

        for (int to = 0; to < 64; ++to) {
          const int dr = test_row(to) - test_row(from);
          const int dc = test_col(to) - test_col(from);
          const bool reached = (attacks & (BB_1 << to)) != BB_0;

          REQUIRE_MESSAGE(reached == ((dr == forward) && (std::abs(dc) == 1)),
                          ((color == WHITE ? "white " : "black ") +
                           std::to_string(from) + " -> " + std::to_string(to)));
        }
      }
    }
  }

  // The relevant mask has one defining job: it names the squares whose
  // occupancy the answer depends on. So put a single blocker on each of the 64
  // squares in turn and see whether the attack set moves. It moves for a
  // square in the mask and stands still for every other -- a piece on the last
  // square of a ray shadows nothing behind it, which is why that square is out
  // of the mask even though the slider attacks it.
  TEST_CASE("a blocker changes a slider's attacks exactly on its relevant mask")
  {
    for (int square = 0; square < 64; ++square) {
      const index_t from = static_cast<index_t>(square);

      const bb_t open_bishop = precompute_bishop_attacks(from, BB_0);
      const bb_t open_rook = precompute_rook_attacks(from, BB_0);

      for (int blocker = 0; blocker < 64; ++blocker) {
        if (blocker == square) { continue; }

        const bb_t one = BB_1 << blocker;

        const bool bishop_moved =
            precompute_bishop_attacks(from, one) != open_bishop;
        const bool rook_moved = precompute_rook_attacks(from, one) != open_rook;

        REQUIRE_MESSAGE(
            bishop_moved == ((precompute_bishop_attack_masks(from) & one) != 0),
            ("bishop " + std::to_string(square) + " blocked on " +
             std::to_string(blocker)));
        REQUIRE_MESSAGE(
            rook_moved == ((precompute_rook_attack_masks(from) & one) != 0),
            ("rook " + std::to_string(square) + " blocked on " +
             std::to_string(blocker)));
      }
    }
  }

  // With every square occupied each ray is one square long, so the eight rays
  // of a bishop and a rook together are the eight squares around the piece --
  // which is the king's move. It ties the two builders that walk rays to the
  // one that does not, without either of them being used to check the other.
  TEST_CASE("a full board leaves a slider its neighbours, which is the king")
  {
    for (int square = 0; square < 64; ++square) {
      const index_t from = static_cast<index_t>(square);

      REQUIRE_EQ(precompute_bishop_attacks(from, EVERY_SQUARE) |
                     precompute_rook_attacks(from, EVERY_SQUARE),
                 precompute_king_attacks(from));
    }
  }

  // set_occupancy is "the index-th subset of a mask's squares". Run the index
  // over its whole range on a real mask and that is exactly what has to come
  // out: every result inside the mask, no result twice, and 2^n of them.
  TEST_CASE("set_occupancy enumerates every subset of a mask exactly once")
  {
    for (int square = 0; square < 64; ++square) {
      const index_t from = static_cast<index_t>(square);

      for (const bb_t mask : {precompute_bishop_attack_masks(from),
                              precompute_rook_attack_masks(from)}) {
        const int bits = count_bits(mask);
        const uint64_t subsets = BB_1 << bits;

        std::set<bb_t> seen;
        for (uint64_t index = 0; index < subsets; ++index) {
          const bb_t occupancy = set_occupancy(index, bits, mask);

          REQUIRE_EQ(occupancy & ~mask, BB_0);
          REQUIRE(seen.insert(occupancy).second);
        }

        REQUIRE_EQ(seen.size(), subsets);
      }
    }
  }

  // The whole point of the magics: the table lookup the search runs must give
  // the same answer as walking the rays, for every blocker arrangement that
  // can reach it. Exhaustive -- 64 squares by up to 2^12 occupancies -- so a
  // magic that collides destructively, a relevant-bit count off by one or a
  // ray that stops a square early is caught here and not by a perft mismatch.
  TEST_CASE_FIXTURE(movegen_fixture_t,
                    "the magic lookup agrees with a walked ray everywhere")
  {
    const bb_tables_t* tables = game_tables();

    for (int square = 0; square < 64; ++square) {
      const index_t from = static_cast<index_t>(square);

      const bb_t bishop_mask = precompute_bishop_attack_masks(from);
      const int bishop_bits = count_bits(bishop_mask);

      for (uint64_t index = 0; index < (BB_1 << bishop_bits); ++index) {
        const bb_t occupancy = set_occupancy(index, bishop_bits, bishop_mask);
        REQUIRE_EQ(get_bishop_attacks(tables, from, occupancy),
                   precompute_bishop_attacks(from, occupancy));
      }

      const bb_t rook_mask = precompute_rook_attack_masks(from);
      const int rook_bits = count_bits(rook_mask);

      for (uint64_t index = 0; index < (BB_1 << rook_bits); ++index) {
        const bb_t occupancy = set_occupancy(index, rook_bits, rook_mask);
        REQUIRE_EQ(get_rook_attacks(tables, from, occupancy),
                   precompute_rook_attacks(from, occupancy));
      }
    }
  }

  // The castling table is read by make_move against both the from-square and
  // the to-square of every move, so it is checked here through make_move and
  // not against a second copy of itself. Eight moves off one skeleton cover
  // all six squares that carry a right, and the two rook-takes-rook moves land
  // on a right-carrying square as well as leaving one, so they exercise both
  // lookups in a single move. "castling rights are lost" above is the same
  // idea on one capture; this is the whole set.
  TEST_CASE_FIXTURE(movegen_fixture_t, "every move that ends a right ends it")
  {
    struct case_t
    {
      const char* fen;
      index_t from;
      index_t to;
      int cleared;
    };

    const char* white = "r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1";
    const char* black = "r3k2r/8/8/8/8/8/8/R3K2R b KQkq - 0 1";

    const std::vector<case_t> cases = {
        {white, a1, b1, WQ},      {white, h1, g1, WK},
        {white, e1, d1, WK | WQ}, {white, a1, a8, WQ | BQ},
        {white, h1, h8, WK | BK}, {black, a8, b8, BQ},
        {black, h8, g8, BK},      {black, e8, d8, BK | BQ}};

    const int all = WK | WQ | BK | BQ;

    for (const case_t& test : cases) {
      REQUIRE(load_FEN(test.fen, &game));
      REQUIRE_EQ(game.board.castling, all);

      move_t moves[MAX_MOVES];
      const size_t count = legal_moves(&game, moves);

      bool played = false;
      for (size_t i = 0; i < count; ++i) {
        if (MOVE_FROM(moves[i]) != test.from || MOVE_TO(moves[i]) != test.to) {
          continue;
        }

        REQUIRE(make_move(&game, moves[i]));
        played = true;
        break;
      }

      const std::string title =
          std::to_string(test.from) + " -> " + std::to_string(test.to);
      REQUIRE_MESSAGE(played, title);
      REQUIRE_MESSAGE(game.board.castling == (all & ~test.cleared), title);
    }
  }
}


// S411 derived the five pawn masks of src/bb_tables.hpp from the geometry.
// These cases state each mask in square names (index_to_str): a file is the
// name's letter and a rank its digit, so they say what a mask is as a player
// would, and share nothing with the rows and columns the header builds from.
// Each asks every (square, other) pair once; nothing is stored, so there is no
// golden to re-derive (DEC-142).
namespace
{

// Whether `other` is in table[square], for all 4096 pairs, against `defined`,
// which is given the file and the rank step from the square's name to the
// other's: rank_step > 0 is toward the eighth rank, White's way forward. The
// table is taken by its first element so a typed array reads the same.
void require_mask_everywhere(const char* name,
                             const bb_t* table,
                             bool (*defined)(int file_step, int rank_step))
{
  for (int square = 0; square < 64; ++square) {
    const std::string from = index_to_str(static_cast<index_t>(square));

    for (int other = 0; other < 64; ++other) {
      const std::string to = index_to_str(static_cast<index_t>(other));
      const int file_step = to[0] - from[0];
      const int rank_step = to[1] - from[1];
      const bool in_mask = (table[square] & (BB_1 << other)) != BB_0;

      REQUIRE_MESSAGE(in_mask == defined(file_step, rank_step),
                      (std::string(name) + "[" + from + "] at " + to));
    }
  }
}

}  // namespace

TEST_SUITE("movegen: square masks")
{
  TEST_CASE("a file mask is the eight squares of its file")
  {
    require_mask_everywhere("file_masks", &file_masks[0],
                            [](int file_step, int) { return file_step == 0; });
  }

  TEST_CASE("a rank mask is the eight squares of its rank")
  {
    require_mask_everywhere("rank_masks", &rank_masks[0],
                            [](int, int rank_step) { return rank_step == 0; });
  }

  // A pawn is isolated when no pawn of its side stands on these squares: the
  // whole files beside its own, one file only beside the a- and h-files.
  TEST_CASE("an isolated-pawn mask is the two files beside its own")
  {
    require_mask_everywhere(
        "isolated_file_masks", &isolated_file_masks[0],
        [](int file_step, int) { return std::abs(file_step) == 1; });
  }

  // A pawn is passed when no enemy pawn stands on these squares: ahead of it,
  // up to the last rank, on its own file and the two beside it.
  TEST_CASE(
      "a white passed-pawn mask is every square ahead on its file and the two "
      "beside it")
  {
    require_mask_everywhere("passed_w_pawns_masks", &passed_w_pawns_masks[0],
                            [](int file_step, int rank_step) {
                              return (std::abs(file_step) <= 1) &&
                                     (rank_step > 0);
                            });
  }

  TEST_CASE(
      "a black passed-pawn mask is every square ahead on its file and the two "
      "beside it")
  {
    require_mask_everywhere("passed_b_pawns_masks", &passed_b_pawns_masks[0],
                            [](int file_step, int rank_step) {
                              return (std::abs(file_step) <= 1) &&
                                     (rank_step < 0);
                            });
  }
}
