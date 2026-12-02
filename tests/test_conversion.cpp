#define DOCTEST_CONFIG_IMPLEMENT_WITH_MAIN
#include <doctest.h>
#include <cstdint>
#include <optional>
#include <sstream>
#include <string>
#include <vector>
#include "bitboard.hpp"
#include "data_structures.hpp"
#include "datagen_rules.hpp"
#include "test_helpers.hpp"
#include "uci.hpp"

// S369: the engine wins the elementary won endings when nobody adjudicates.
//
// Self-play from a position the tables call won, the engine playing both
// sides, to the end the laws give and nothing else: no adjudication, no
// resignation. At 100000 nodes a move -- the budget tools/datagen plays the
// corpus at -- the engine at 97d86ff drew rook against bare king in 30 % of
// the corpus games that reached it, and two bishops in 22 %, by the
// fifty-move rule (S369's step file). S124's mop-up, live since S369, drives
// the bare king to the edge and brings the kings together; this file holds
// the engine to two of the conversions it buys.
//
// The protocol is one process for both sides, as datagen plays: `setoption
// name Hash value 16`, `ucinewgame`, then a ply at a time `position fen START
// moves ...` with every move so far and `go nodes 100000`, the move being the
// `bestmove`. A node budget and one thread make it deterministic: no clock is
// read, and the search arms no timer when `go` names nodes. The game ends at
// tools/datagen_rules.hpp's terminal_result(), the laws in their order, the
// function datagen ends its games by. The start's halfmove clock is 0 and in
// these classes no move resets it but a capture by the bare king, which ends
// the game on material, so the fifty-move rule is the bound: mate on the
// hundredth halfmove or before.
//
// GOLDEN (DEC-142): the two positions. Each is a start of S124's P1 instrument
// (adocs/data/S124_p1_head_fresh.tsv, S124_p1_head_kbb.tsv), won for the side
// with men at a zeroed clock by the Syzygy tables. The rule, fixed before the
// scan: of the starts 97d86ff does not convert and mop-up's build does under
// this protocol, the one mop-up's build mates in the fewest plies, the lower
// id on a tie.
// Re-derive: adocs/data/S369_conversion_guard.py scan, pick and verify (its
// header); the reading is adocs/data/S369_guard.txt. verify holds what this
// binary plays, the two games one after the other in one process, to the
// scan's move lists.
// Moves legitimately on: any change to the evaluation or the search, which
// moves the games. Re-derived by the script then, never re-read from a failing
// run.
// Margin, verify's reading of each pick at the budgets beside 100000 (80000,
// 90000, 110000, 120000), a fresh process a game: mop-up's build mates in 14,
// 14, 16 and 16 plies from the rook's start and 17, 25, 21 and 19 from the
// bishops', against 14 and 21 at 100000. The red is narrower: 97d86ff
// converts the rook's start at 80000, 90000 and 110000 (plies 58, 88, 46) and
// fails at 120000, and the bishops' at 80000 and 90000 and fails at 110000 and
// 120000. Its failures are where its play happens to fall, which is why the
// green is the claim and the red is this tree's.
//
// The tables' verdicts, read by the script from ~/syzygy: the rook's start
// WDL -2, DTZ -16 for White to move, the bare king; the bishops' WDL 2, DTZ 20
// for Black to move, the bishops' side. At 97d86ff, mop-up at zero, both games
// run to the fifty-move rule, 100 plies; mop-up's build mates in 14 and 21.
// The mutant that zeroes mop-up's weights,
// tools/mutants/S369_mopup_conversion.py, plays 97d86ff's games here.

static constexpr uint64_t NODES = 100000;

// The game the moves are played on, apart from the one the UCI layer searches,
// so that replaying cannot disturb the engine's state.
static game_t played;


struct conversion_t
{
  double result;  // terminal_result(): 1.0 White won, 0.0 Black won, 0.5 drawn
  bool mate;      // no legal move and in check
  int plies;
  int halfmove_clock;
  std::string moves;
};


static std::string bestmove_of(const std::vector<std::string>& lines)
{
  std::string found;

  for (const std::string& line : lines) {
    std::istringstream stream(line);
    std::string head;
    std::string move;
    stream >> head >> move;
    if (head == "bestmove") { found = move; }
  }

  return found;
}


static conversion_t self_play(const std::string& fen)
{
  REQUIRE(load_FEN(fen, &played));

  {
    stdout_capture_t capture;
    uci_process_line("setoption name Hash value 16");
    uci_process_line("ucinewgame");
  }

  conversion_t out = {-1.0, false, 0, 0, ""};
  std::vector<std::string> moves;

  // The clock bounds the game at 100 plies; this only stops a defect from
  // looping.
  for (int ply = 0; ply < 400; ++ply) {
    out.result = terminal_result(&played);
    if (out.result >= 0.0) { break; }

    std::string position = "position fen " + fen;
    if (!moves.empty()) {
      position += " moves";
      for (const std::string& move : moves) {
        position += " " + move;
      }
    }

    std::string best;
    {
      stdout_capture_t capture;
      uci_process_line(position);
      uci_process_line("go nodes " + std::to_string(NODES));
      uci_wait_for_search();
      best = bestmove_of(capture.lines());
    }

    const std::optional<uci_move_t> parsed = algebraic_to_uci_move(best);
    REQUIRE_MESSAGE(parsed.has_value(), "no bestmove at ply " << ply);

    move_t generated[MAX_MOVES];
    const size_t count =
        generate_moves(game_tables(), &played.board, generated);
    move_t chosen = 0;
    for (size_t i = 0; i < count; ++i) {
      if (MOVE_FROM(generated[i]) == parsed->from &&
          MOVE_TO(generated[i]) == parsed->to &&
          MOVE_PROMOTED(generated[i]) == parsed->promotion) {
        chosen = generated[i];
      }
    }
    REQUIRE_MESSAGE(chosen != 0, "bestmove " << best << " is not legal");
    REQUIRE(make_move(&played, chosen));

    moves.push_back(best);
  }

  REQUIRE_MESSAGE(out.result >= 0.0, "the game did not end in 400 plies");

  out.mate = !has_legal_move(&played) && is_check(&played);
  out.plies = static_cast<int>(moves.size());
  out.halfmove_clock = played.board.halfmove_clock;
  for (const std::string& move : moves) {
    out.moves += (out.moves.empty() ? "" : " ") + move;
  }

  return out;
}


struct start_t
{
  std::string title;
  std::string fen;
  int side;  // the side with men
  int men;   // its men besides the king, a count
};


// The precondition: a bare king against men of one side and no pawn, the
// halfmove clock at 0, and the game not over at the start.
static void require_start(const start_t& start)
{
  REQUIRE(load_FEN(start.fen, &played));
  const int lone = 1 - start.side;
  const int base = (start.side == WHITE) ? W_PAWN : B_PAWN;
  const int lone_king = (lone == WHITE) ? W_KING : B_KING;

  REQUIRE(played.board.occupancies[lone] == played.board.bitboards[lone_king]);
  REQUIRE(played.board.bitboards[base + W_PAWN] == 0);
  REQUIRE(count_bits(played.board.occupancies[start.side]) == start.men + 1);
  REQUIRE(played.board.halfmove_clock == 0);
  REQUIRE(terminal_result(&played) < 0.0);
}


static void check_converted(const start_t& start)
{
  require_start(start);

  const conversion_t game = self_play(start.fen);
  const double win = (start.side == WHITE) ? 1.0 : 0.0;

  INFO(start.title << ": " << game.plies << " plies, halfmove clock "
                   << game.halfmove_clock << ", moves " << game.moves);
  CHECK(game.mate);
  CHECK(game.result == win);
  CHECK(game.halfmove_clock <= 100);
}


TEST_SUITE("conversion: elementary won endings, no adjudication")
{
  TEST_CASE(
      "the engine mates a bare king with a rook inside the fifty-move "
      "rule")
  {
    uci_init();
    initialize_game_const_data(&played);
    check_converted(
        {"KRvK:136496", "5K2/8/4r3/8/3k4/8/8/8 w - - 0 91", BLACK, 1});
  }

  TEST_CASE(
      "the engine mates a bare king with two bishops inside the "
      "fifty-move rule")
  {
    uci_init();
    initialize_game_const_data(&played);
    check_converted(
        {"KBBvK:4267", "8/8/5K2/8/2k5/3b4/8/2b5 b - - 0 59", BLACK, 2});
  }
}
