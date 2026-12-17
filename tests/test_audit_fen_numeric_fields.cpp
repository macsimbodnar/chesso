#define DOCTEST_CONFIG_IMPLEMENT_WITH_MAIN
#include <doctest.h>
#include <string>
#include <vector>
#include "bitboard.hpp"
#include "data_structures.hpp"
#include "test_helpers.hpp"
#include "uci.hpp"

// 2026-12-01_adversarial-F07. Written by S353 at 59377168, before the fix, and
// observed red there on 2026-12-17: 2 of 3 cases, 15 assertions, the audit's
// case and the four fullmove rows the cast cut down.
//
// load_FEN() read the fullmove number with std::stoul() and stored it through a
// cast into board_t's 16-bit field, so 70000 loaded as 4464, 65537 as 1 and
// 18446744073709551615 as 65535, all without a word. The halfmove clock beside
// it was already range-checked and refused above 255. The rule both fields now
// follow is S176's: a FEN the engine cannot hold whole is refused, and the
// refusal changes nothing.
//
// The first case is the audit's reproduction. The table after it reads every
// numeric field of the loader -- the fullmove number, the halfmove clock, the
// digits of the piece placement and the en passant rank -- and each row states
// the verdict and the state it leaves, through load_FEN() and through
// `position fen`. No golden: an expected FEN is the row's input as written, or
// the loader's canonical form of it (leading zeros dropped, adjacent placement
// digits summed, an en passant square no pawn can take cleared), so nothing
// here is read off a run.
//
// No search and no dataset, so a fast test like the rest.

// S351's helper. Everything a `position` writes into the game, as one string:
// the FEN, the board's key, and every history entry.
static std::string game_state()
{
  const game_t* game = uci_game();

  std::string state = generate_FEN(&game->board) + " key " +
                      std::to_string(game->board.hash) + " plies " +
                      std::to_string(game->history.size);

  for (size_t i = 0; i < game->history.size; ++i) {
    const history_entry_t& entry = game->history.entries[i];

    state += " | " + std::to_string(entry.hash) + " " +
             std::to_string(entry.move) + " " +
             std::to_string(int(entry.captured)) + " " +
             std::to_string(int(entry.castling)) + " " +
             std::to_string(int(entry.en_passant)) + " " +
             std::to_string(int(entry.halfmove_clock));
  }

  return state;
}


// Every `info string` line printed, one per line, so a refusal is checked by
// one CHECK and a red row does not stop the rows after it.
static std::string info_strings(const stdout_capture_t& capture)
{
  std::string found;

  for (const std::string& line : capture.lines()) {
    if (line.rfind("info string", 0) == 0) {
      found += (found.empty() ? "" : "\n") + line;
    }
  }

  return found;
}


// The board every refusal here must leave alone: one ply into a game, so the
// history holds an entry a careless restore would drop.
static std::string put_engine_after_e4()
{
  stdout_capture_t capture;
  uci_process_line("position startpos moves e2e4");

  REQUIRE_EQ(info_strings(capture), "");

  return game_state();
}


static const std::string KINGS = "4k3/8/8/8/8/8/8/4K3";


TEST_SUITE("audit: FEN numeric fields (2026-12-01_adversarial-F07)")
{
  TEST_CASE("a fullmove number of 70000 is refused, not loaded as 4464")
  {
    uci_init();

    // The precondition: a fullmove number the field holds loads whole and moves
    // the game, so a refusal that kept the board is a real outcome below.
    const std::string before = put_engine_after_e4();

    {
      stdout_capture_t capture;
      uci_process_line("position fen " + KINGS + " w - - 0 7000");

      REQUIRE_EQ(info_strings(capture), "");
    }

    REQUIRE_EQ(generate_FEN(&uci_game()->board), KINGS + " w - - 0 7000");
    REQUIRE(game_state() != before);

    const std::string again = put_engine_after_e4();
    REQUIRE_EQ(again, before);

    std::string said;

    {
      stdout_capture_t capture;
      uci_process_line("position fen " + KINGS + " w - - 0 70000");
      said = info_strings(capture);
    }

    // 70000 - 65536 = 4464, the low 16 bits the cast kept.
    CHECK_NE(generate_FEN(&uci_game()->board), KINGS + " w - - 0 4464");

    CHECK_EQ(said, "info string refused [position fen] " + KINGS +
                       " w - - 0 70000, does not load");
    CHECK_EQ(game_state(), before);

    uci_shutdown();
  }

  TEST_CASE("every numeric field is read whole or refused")
  {
    struct row_t
    {
      std::string fen;
      std::string loads_as;  // empty: refused
      std::string title;
    };

    const std::string P = KINGS + " w - - ";

    // clang-format off
    const std::vector<row_t> rows = {
      // The fullmove number: digits only, 1 to 65535, the field's width.
      {P + "0 1",                    P + "0 1",     "fullmove 1"},
      {P + "0 0001",                 P + "0 1",     "fullmove with leading zeros"},
      {P + "0 7000",                 P + "0 7000",  "fullmove 7000"},
      {P + "0 65535",                P + "0 65535", "fullmove 65535, the field's largest"},
      {P + "0 0",                    "",            "fullmove 0"},
      {P + "0 00",                   "",            "fullmove 00"},
      {P + "0 65536",                "",            "fullmove 65536, was refused as 0"},
      {P + "0 65537",                "",            "fullmove 65537, was loaded as 1"},
      {P + "0 70000",                "",            "fullmove 70000, was loaded as 4464"},
      {P + "0 4294967297",           "",            "fullmove 2^32 + 1, was loaded as 1"},
      {P + "0 18446744073709551615", "",            "fullmove 2^64 - 1, was loaded as 65535"},
      {P + "0 18446744073709551616", "",            "fullmove 2^64, past stoul"},
      {P + "0 -1",                   "",            "fullmove -1"},
      {P + "0 +1",                   "",            "fullmove +1"},
      {P + "0 1e3",                  "",            "fullmove 1e3"},
      {P + "0 12abc",                "",            "fullmove 12abc"},
      {P + "0 0x10",                 "",            "fullmove 0x10"},

      // The halfmove clock: digits only, 0 to 255, the field's width.
      {P + "0 9",                    P + "0 9",     "halfmove 0"},
      {P + "255 9",                  P + "255 9",   "halfmove 255, the field's largest"},
      {P + "00255 9",                P + "255 9",   "halfmove with leading zeros"},
      {P + "256 9",                  "",            "halfmove 256"},
      {P + "4294967296 9",           "",            "halfmove 2^32"},
      {P + "18446744073709551615 9", "",            "halfmove 2^64 - 1"},
      {P + "18446744073709551616 9", "",            "halfmove 2^64, past stoul"},
      {P + "-1 9",                   "",            "halfmove -1"},
      {P + "+1 9",                   "",            "halfmove +1"},
      {P + "1e3 9",                  "",            "halfmove 1e3"},
      {P + "12abc 9",                "",            "halfmove 12abc"},

      // The placement digits: one character each, 1 to 8, a rank adding to 8.
      {"4k3/8/8/8/8/8/44/4K3 w - - 0 1", P + "0 1", "placement 44, summed to 8"},
      {"4k3/8/8/8/8/8/17/4K3 w - - 0 1", P + "0 1", "placement 17, summed to 8"},
      {"4k3/8/8/8/8/8/08/4K3 w - - 0 1", "",        "placement digit 0"},
      {"4k3/8/8/8/8/8/9/4K3 w - - 0 1",  "",        "placement digit 9"},
      {"4k3/8/8/8/8/8/-8/4K3 w - - 0 1", "",        "placement sign"},
      {"4k3/8/8/8/8/8/88/4K3 w - - 0 1", "",        "placement rank of 16"},
      {"4k4/8/8/8/8/8/8/4K3 w - - 0 1",  "",        "placement rank of 9"},
      {"4k3/8/8/8/8/8/7/4K3 w - - 0 1",  "",        "placement rank of 7"},

      // The en passant rank: one digit, 1 to 8.
      {"4k3/8/8/3Pp3/8/8/8/4K3 w - e6 0 1",
       "4k3/8/8/3Pp3/8/8/8/4K3 w - e6 0 1",           "en passant e6, capturable"},
      {KINGS + " w - e3 0 1",        P + "0 1",     "en passant e3, cleared"},
      {KINGS + " w - e0 0 1",        "",            "en passant rank 0"},
      {KINGS + " w - e9 0 1",        "",            "en passant rank 9"},
      {KINGS + " w - e10 0 1",       "",            "en passant rank 10"},
      {KINGS + " w - e- 0 1",        "",            "en passant rank sign"},
      {KINGS + " w - -3 0 1",        "",            "en passant no file"},
    };
    // clang-format on

    game_t game = {};
    initialize_game_const_data(&game);

    uci_init();

    for (const row_t& row : rows) {
      INFO(row.title << ": " << row.fen);

      const bool loaded = load_FEN(row.fen, &game);

      CHECK_EQ(loaded, !row.loads_as.empty());

      if (loaded && !row.loads_as.empty()) {
        CHECK_EQ(generate_FEN(&game.board), row.loads_as);
      }

      // The same FEN over UCI. A refusal leaves the game as it was: board,
      // key and history.
      const std::string before = put_engine_after_e4();
      std::string said;

      {
        stdout_capture_t capture;
        uci_process_line("position fen " + row.fen);
        said = info_strings(capture);
      }

      if (row.loads_as.empty()) {
        CHECK_EQ(said, "info string refused [position fen] " + row.fen +
                           ", does not load");
        CHECK_EQ(game_state(), before);
      } else {
        CHECK_EQ(said, "");
        CHECK_EQ(generate_FEN(&uci_game()->board), row.loads_as);
        CHECK_NE(game_state(), before);
      }
    }

    uci_shutdown();
  }

  // A field cannot be empty or start with a space: the loader splits on runs
  // of whitespace, so a missing field is a FEN of five, and `position fen`
  // supplies S176's default clocks for one of four or five.
  TEST_CASE("an empty field is a missing field")
  {
    game_t game = {};
    initialize_game_const_data(&game);

    CHECK_FALSE(load_FEN(KINGS + " w - - 0", &game));
    CHECK_FALSE(load_FEN(KINGS + " w - - 0 ", &game));

    REQUIRE(load_FEN(KINGS + "  w - -  0   7", &game));
    CHECK_EQ(generate_FEN(&game.board), KINGS + " w - - 0 7");

    uci_init();

    {
      stdout_capture_t capture;
      uci_process_line("position fen " + KINGS + " w - - 0");

      CHECK_EQ(info_strings(capture), "");
    }

    CHECK_EQ(generate_FEN(&uci_game()->board), KINGS + " w - - 0 1");

    uci_shutdown();
  }
}
