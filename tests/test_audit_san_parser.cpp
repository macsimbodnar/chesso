#define DOCTEST_CONFIG_IMPLEMENT_WITH_MAIN
#include <doctest.h>
#include <fstream>
#include <string>
#include <vector>
#include "bitboard.hpp"
#include "data_structures.hpp"
#include "utils.hpp"

// 2026-12-01_adversarial-F01 and -F03. Written by the audit at d10092f, before
// any fix; its two cases are the first two below, unchanged. Registered in
// tests/CMakeLists.txt by S348, which rewrote algebraic_to_move() to return the
// one generated move a token names and added the three cases after them. It
// links chesso_engine and reads two tables under tests/assets/, which
// adocs/data/S348_san_oracle.py writes with python-chess and re-derives.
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
// Every expectation in the audit's two cases is python-chess 1.11.2's reading
// of the same token on the same FEN (chess.Board.parse_san), not a judgement
// made by eye. The cases after them say where their expectations come from.

static game_t game;

struct san_parser_fixture_t
{
  san_parser_fixture_t() { initialize_game_const_data(&game); }
};


// The move in UCI, `0` for no move, for messages and for the tables.
static std::string uci_of(move_t move)
{
  if (move == 0) { return "0"; }

  static const char promotion_letter[] = {'\0', 'n', 'b', 'r', 'q'};
  std::string uci = index_to_str(MOVE_FROM(move)) + index_to_str(MOVE_TO(move));

  if (MOVE_PROMOTED(move) != TO_NONE) {
    uci += promotion_letter[MOVE_PROMOTED(move)];
  }
  return uci;
}


// A table under tests/assets/: one row a line, fields split on tabs, lines
// starting with `#` skipped.
static std::vector<std::vector<std::string>> read_table(const std::string& name)
{
  const std::string path =
      std::string(CHESSO_SOURCE_DIR) + "/tests/assets/" + name;

  std::ifstream file(path);
  REQUIRE_MESSAGE(file.good(), ("Cannot open " + path));

  std::vector<std::vector<std::string>> rows;
  std::string line;

  while (std::getline(file, line)) {
    if (line.empty() || line[0] == '#') { continue; }

    std::vector<std::string> fields(1);
    for (const char c : line) {
      if (c == '\t') {
        fields.emplace_back();
      } else {
        fields.back() += c;
      }
    }
    rows.push_back(fields);
  }

  REQUIRE_MESSAGE(!rows.empty(), ("No rows in " + path));
  return rows;
}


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


  // S348. The cases below read the two tables adocs/data/S348_san_oracle.py
  // writes. The grammar table's third column is the parser's contract, written
  // by hand in that script, and python-chess's reading beside it is the check:
  // a disagreement needs a note. The round-trip table is a golden:
  // python-chess's SAN for every legal move of each of its positions.
  // `S348_san_oracle.py --check` re-derives both files byte for byte.
  TEST_CASE_FIXTURE(san_parser_fixture_t,
                    "every token of the grammar table reads as the table says")
  {
    const std::vector<std::vector<std::string>> rows =
        read_table("san_grammar.tsv");

    size_t moves = 0;
    size_t syntax = 0;
    size_t none = 0;
    size_t many = 0;

    for (const std::vector<std::string>& row : rows) {
      REQUIRE(row.size() == 5);

      const std::string& fen = row[0];
      const std::string& token = row[1];
      const std::string& expected = row[2];
      const std::string& oracle = row[3];
      const std::string& note = row[4];

      REQUIRE_MESSAGE(load_FEN(fen, &game), fen);

      std::string reason;
      const move_t move = algebraic_to_move(token, &game, &reason);
      const std::string what = token + " in " + fen;

      if (expected.rfind("refused: ", 0) == 0) {
        CHECK_MESSAGE(move == 0, (what + " came back as " + uci_of(move)));
        CHECK_MESSAGE("refused: " + reason == expected,
                      (what + " refused with '" + reason + "'"));

        syntax += (reason == "not a SAN move");
        none += (reason == "no legal move matches it");
        many += (reason == "more than one legal move matches it");
      } else {
        CHECK_MESSAGE(uci_of(move) == expected,
                      (what + " came back as " + uci_of(move)));
        CHECK_MESSAGE(reason.empty(), (what + " set a reason, " + reason));
        ++moves;
      }

      // A reading python-chess does not share is a decision, and says so.
      const bool both_refuse = expected.rfind("refused: ", 0) == 0 &&
                               oracle.rfind("refused: ", 0) == 0;
      CHECK_MESSAGE((expected == oracle || both_refuse || note != "-"),
                    (what + ": " + expected + " here, " + oracle +
                     " in python-chess, and no note"));
    }

    // Each outcome is reached, so no branch of the table passes vacuously.
    REQUIRE(moves >= 40);
    REQUIRE(syntax >= 10);
    REQUIRE(none >= 10);
    REQUIRE(many >= 5);
  }


  TEST_CASE_FIXTURE(san_parser_fixture_t,
                    "every legal move python-chess writes reads back as that "
                    "move")
  {
    const std::vector<std::vector<std::string>> rows =
        read_table("san_round_trip.tsv");

    std::string fen;
    move_t moves[MAX_MOVES];
    size_t count = 0;
    size_t rows_of_fen = 0;
    size_t positions = 0;

    size_t file_and_rank = 0;
    size_t castling_short = 0;
    size_t castling_long = 0;
    size_t promotions = 0;
    size_t en_passant = 0;
    size_t mates = 0;

    for (size_t r = 0; r <= rows.size(); ++r) {
      // A new position, or the end: the one before must have had every one of
      // its legal moves in the table.
      if (r == rows.size() || rows[r][0] != fen) {
        if (positions > 0) {
          CHECK_MESSAGE(rows_of_fen == count,
                        (fen + ": " + std::to_string(rows_of_fen) + " rows, " +
                         std::to_string(count) + " moves"));
        }
        if (r == rows.size()) { break; }

        fen = rows[r][0];
        REQUIRE_MESSAGE(load_FEN(fen, &game), fen);
        count = generate_moves(game_tables(), &game.board, moves);
        rows_of_fen = 0;
        ++positions;
      }

      REQUIRE(rows[r].size() == 3);
      const std::string& uci = rows[r][1];
      const std::string& san = rows[r][2];
      ++rows_of_fen;

      move_t generated = 0;
      for (size_t i = 0; i < count; ++i) {
        if (uci_of(moves[i]) == uci) { generated = moves[i]; }
      }
      REQUIRE_MESSAGE(generated != 0, (uci + " is not generated in " + fen));

      const move_t back = algebraic_to_move(san, &game);
      CHECK_MESSAGE(back == generated,
                    (san + " in " + fen + ", written for " + uci +
                     ", read back as " + uci_of(back)));

      file_and_rank += san.size() >= 5 && san[1] >= 'a' && san[1] <= 'h' &&
                       san[2] >= '1' && san[2] <= '8';
      castling_short += (san.rfind("O-O", 0) == 0 && san[3] != '-');
      castling_long += (san.rfind("O-O-O", 0) == 0);
      promotions += (san.find('=') != std::string::npos);
      en_passant += (MOVE_EN_PASSANT(generated) != 0);
      mates += (san.back() == '#');
    }

    // The forms the table is there for, each present.
    REQUIRE(positions >= 15);
    REQUIRE(file_and_rank >= 10);
    REQUIRE(castling_short >= 2);
    REQUIRE(castling_long >= 2);
    REQUIRE(promotions >= 16);
    REQUIRE(en_passant >= 2);
    REQUIRE(mates >= 1);
  }


  TEST_CASE_FIXTURE(san_parser_fixture_t,
                    "every legal move the engine writes reads back as that "
                    "move")
  {
    const std::vector<std::vector<std::string>> rows =
        read_table("san_round_trip.tsv");

    std::string fen;
    size_t checked = 0;

    for (const std::vector<std::string>& row : rows) {
      if (row[0] == fen) { continue; }
      fen = row[0];

      REQUIRE_MESSAGE(load_FEN(fen, &game), fen);

      move_t moves[MAX_MOVES];
      const size_t count = generate_moves(game_tables(), &game.board, moves);

      for (size_t i = 0; i < count; ++i) {
        const std::string san =
            move_to_algebraic(&game, moves[i], moves, count);
        const move_t back = algebraic_to_move(san, &game);

        CHECK_MESSAGE(back == moves[i],
                      (san + " in " + fen + ", written for " +
                       uci_of(moves[i]) + ", read back as " + uci_of(back)));
        ++checked;
      }
    }

    REQUIRE(checked >= 400);
  }
}
