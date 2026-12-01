#define DOCTEST_CONFIG_IMPLEMENT_WITH_MAIN
#include <doctest.h>
#include <string>
#include "bitboard.hpp"
#include "data_structures.hpp"
#include "uci.hpp"

// 2026-12-01_adversarial-F05. Written by the audit at d10092f, before any fix.
// Not registered in tests/CMakeLists.txt: the fix registers it and observes it
// green. It links chesso_engine, as test_audit_go_infinite does, and needs no
// dataset and no search.
// Observed red at d10092f on 2026-12-01, Release, preconditions green.
//
// command_position() in src/chesso.cpp walks its tokens and acts on the ones
// it knows. A base token it does not know -- a misspelled `startpos`, `Fen`
// for `fen` -- is skipped without a word, and the `moves` list that follows is
// then applied to the board the engine was already standing on. S176 and S210
// made the command atomic for a FEN that does not load and for a move that
// does not play, on the stated ground that moves applied to a board they were
// not sent for leave the engine somewhere the GUI did not put it; this is the
// same outcome reached through the base token.
//
// The assertion is S176's own rule: a `position` the engine cannot read in
// full changes nothing.

TEST_SUITE("audit: a position command with an unknown base")
{
  TEST_CASE("its moves are not applied to the board the engine was on")
  {
    uci_init();

    uci_process_line("position startpos moves e2e4");

    const std::string before = generate_FEN(&uci_game()->board);

    // The precondition: the engine is one ply into a game, so a second move
    // list has a board to land on.
    REQUIRE(before != std::string(DEFAULT_POSITION));

    // `startpoz` is no base. e7e5 is legal on the board above, and on no board
    // this line named.
    uci_process_line("position startpoz moves e7e5");

    const std::string after_misspelled = generate_FEN(&uci_game()->board);

    // `Fen` is not `fen`: the six fields are skipped one by one and the list
    // lands on the same old board.
    uci_process_line("position startpos moves e2e4");
    uci_process_line("position Fen 4k3/8/8/8/8/8/8/4K3 w - - 0 1 moves e7e5");

    const std::string after_miscased = generate_FEN(&uci_game()->board);

    uci_shutdown();

    CHECK_MESSAGE(after_misspelled == before,
                  ("`position startpoz moves e7e5` left " + after_misspelled));
    CHECK_MESSAGE(after_miscased == before,
                  ("`position Fen ... moves e7e5` left " + after_miscased));
  }
}
