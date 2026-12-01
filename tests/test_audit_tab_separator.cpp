#define DOCTEST_CONFIG_IMPLEMENT_WITH_MAIN
#include <doctest.h>
#include <string>
#include "bitboard.hpp"
#include "data_structures.hpp"
#include "uci.hpp"

// 2026-12-01_adversarial-F08. Written by the audit at d10092f, before any fix.
// Not registered in tests/CMakeLists.txt: the fix registers it and observes it
// green. It links chesso_engine, as test_audit_go_infinite does, and needs no
// dataset and no search.
// Observed red at d10092f on 2026-12-01, Release, preconditions green.
//
// UCI.txt, the copy of the protocol this repository ships, lines 23 to 25:
// "arbitrary white space between tokens is allowed", with the example
// "\t  debug \t  \t\ton\t  \n". uci_process_line() in src/chesso.cpp splits
// the line with tokenize_input(input, " "), on the space character and nothing
// else, so two tokens joined by a tab are one token: it names no command and
// the whole line is dropped without a word.
//
// No search is run. The command under test is `position`, whose effect is read
// off the board.

TEST_SUITE("audit: white space between tokens")
{
  TEST_CASE("a tab separates two tokens as a space does")
  {
    uci_init();

    uci_process_line("position startpos moves e2e4");

    // The precondition: the engine is off the start position, so a `position
    // startpos` that is read has something to change.
    REQUIRE(generate_FEN(&uci_game()->board) != std::string(DEFAULT_POSITION));

    uci_process_line("position\tstartpos");

    const std::string after = generate_FEN(&uci_game()->board);

    uci_shutdown();

    CHECK_MESSAGE(after == std::string(DEFAULT_POSITION),
                  ("`position<TAB>startpos` left " + after));
  }
}
