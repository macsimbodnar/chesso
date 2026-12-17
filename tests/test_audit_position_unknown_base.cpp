#define DOCTEST_CONFIG_IMPLEMENT_WITH_MAIN
#include <doctest.h>
#include <string>
#include <vector>
#include "bitboard.hpp"
#include "data_structures.hpp"
#include "test_helpers.hpp"
#include "uci.hpp"

// 2026-12-01_adversarial-F05. Written by the audit at d10092f, before any fix.
// Registered in tests/CMakeLists.txt by S351, which observed the first case red
// at f77fd16 -- command_position() unchanged since d10092f -- with both checks
// failing on the board after 1. e4 e5, and green after the fix; and again at
// a68d02b9 on 2026-12-17, the file then seven cases: five red, the refused-fen
// and accepted-form cases green, as they were at f77fd16. It links
// chesso_engine, as test_audit_go_infinite does, and needs no dataset; one case
// runs a `go depth 1`, and one runs two `go infinite` searches, each stopped
// at once.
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

// S351. Everything a `position` writes into the game, as one string: the FEN
// the engine prints, the board's key, and every history entry -- the keys
// classify_repetition() compares and what unmake_move() restores from. Two
// equal strings are the same game as far as the next `go` can tell.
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


static std::vector<std::string> info_strings(const stdout_capture_t& capture)
{
  std::vector<std::string> found;

  for (const std::string& line : capture.lines()) {
    if (line.rfind("info string", 0) == 0) { found.push_back(line); }
  }

  return found;
}


// The indices of the captured lines that start with `prefix`, in order.
static std::vector<size_t> lines_starting(const std::vector<std::string>& lines,
                                          const std::string& prefix)
{
  std::vector<size_t> found;

  for (size_t i = 0; i < lines.size(); ++i) {
    if (lines[i].rfind(prefix, 0) == 0) { found.push_back(i); }
  }

  return found;
}


// Sends `line` while a `go infinite` runs on the start position, then `stop`,
// and returns everything printed. Nothing is read before the search is joined:
// until then its thread may still be writing into the capture.
static std::vector<std::string> during_go_infinite(const std::string& line)
{
  stdout_capture_t capture;
  uci_process_line("position startpos");
  uci_process_line("go infinite");
  uci_process_line(line);
  uci_process_line("stop");
  uci_wait_for_search();

  return capture.lines();
}


// S351. The board every case refuses from: one ply into a game, with a history
// entry for the refusal to keep, and the board on which e7e5 -- the list every
// refused line carries -- is legal, which the control below establishes rather
// than assumes.
static const char* const after_e4 = "position startpos moves e2e4";

// The precondition for every "the moves are not applied" assertion here: the
// same list, sent with a base that names the board after 1. e4, plays and
// moves the game. A refused line that applied its moves to the old board would
// therefore leave a state other than `before`.
static void require_the_list_plays_on(const std::string& before)
{
  stdout_capture_t capture;
  uci_process_line("position startpos moves e2e4 e7e5");

  REQUIRE_MESSAGE(info_strings(capture).empty(), capture.str());
  REQUIRE(game_state() != before);
}


struct refusal_case_t
{
  std::string line;
  std::string refusal;
  std::string title;
};


// Sends `test.line` from the board after 1. e4 and requires exactly the one
// refusal line and the game exactly as it was.
static void check_refused(const refusal_case_t& test)
{
  uci_init();

  std::string before;

  {
    stdout_capture_t capture;
    uci_process_line(after_e4);
    before = game_state();
  }

  REQUIRE_MESSAGE(
      generate_FEN(&uci_game()->board) != std::string(DEFAULT_POSITION),
      test.title);

  require_the_list_plays_on(before);

  {
    stdout_capture_t capture;
    uci_process_line(after_e4);
    REQUIRE_MESSAGE(game_state() == before, test.title);
  }

  std::vector<std::string> said;

  {
    stdout_capture_t capture;
    uci_process_line(test.line);
    said = info_strings(capture);
  }

  CHECK_MESSAGE(said == std::vector<std::string>{test.refusal},
                (test.title + ": printed " + std::to_string(said.size()) +
                 " info string lines" +
                 (said.empty() ? std::string() : ", the first " + said[0])));

  CHECK_MESSAGE(game_state() == before,
                (test.title + ": left " + generate_FEN(&uci_game()->board)));

  uci_shutdown();
}


struct accepted_case_t
{
  std::string line;
  // The same position named the plain way, so the expected game is the
  // engine's own reading of an accepted form, never a FEN written here.
  std::string reference;
  std::string title;
};


// Sends `test.line` from the board after 1. e4 and requires it silent and on
// the game `test.reference` leaves -- which is first required to play silently
// and to move the game, so a refusal that kept the old board cannot pass.
static void check_accepted(const accepted_case_t& test)
{
  uci_init();

  std::string before;
  std::string expected;

  {
    stdout_capture_t capture;
    uci_process_line(after_e4);
    before = game_state();
  }

  {
    stdout_capture_t capture;
    uci_process_line(test.reference);

    REQUIRE_MESSAGE(
        info_strings(capture).empty(),
        (test.title + ": the reference was refused: " + capture.str()));
    expected = game_state();
  }

  REQUIRE_MESSAGE(expected != before, test.title);

  std::vector<std::string> said;

  {
    stdout_capture_t capture;
    uci_process_line(after_e4);
    REQUIRE_MESSAGE(game_state() == before, test.title);

    uci_process_line(test.line);
    said = info_strings(capture);
  }

  CHECK_MESSAGE(said.empty(), (test.title + ": printed " +
                               (said.empty() ? std::string() : said[0])));

  CHECK_MESSAGE(game_state() == expected,
                (test.title + ": left " + generate_FEN(&uci_game()->board)));

  uci_shutdown();
}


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


  // S351, accept (1) in full: one `info string` naming the token, and the
  // history and the key kept as well as the board. The refusal is for a line
  // that loads no base -- a token that is no base is otherwise ignored, as the
  // case after the next pins -- and it names the first such token, the one the
  // line most likely meant as its base.
  TEST_CASE("an unknown base is refused in one line naming it")
  {
    const std::vector<refusal_case_t> cases = {
        {"position startpoz moves e7e5",
         "info string refused [position] startpoz, not a base",
         "a misspelled startpos"},
        {"position Fen 4k3/8/8/8/8/8/8/4K3 w - - 0 1 moves e7e5",
         "info string refused [position] Fen, not a base", "a miscased fen"},
        // No `moves`: nothing would have been played, and the line still
        // loaded nothing, which until S351 it did in silence.
        {"position startpoz",
         "info string refused [position] startpoz, not a base",
         "a misspelled startpos and nothing after it"},
    };

    for (const refusal_case_t& test : cases) {
      check_refused(test);
    }
  }


  // S351, accept (2), the first form. A bare `position moves ...` is not the
  // protocol's -- `position [fen <fenstring> | startpos] moves ...` -- and
  // until S351 it played its list on the board the engine was on, F05 with no
  // token to misspell. A `position` with nothing at all after it already left
  // the game alone, and said nothing.
  TEST_CASE("a position with no base at all is refused and changes nothing")
  {
    const std::vector<refusal_case_t> cases = {
        {"position moves e7e5",
         "info string refused [position] moves, no base given",
         "a moves list with no base"},
        {"position", "info string refused [position] (none), no base given",
         "a bare position"},
    };

    for (const refusal_case_t& test : cases) {
      check_refused(test);
    }
  }


  // S351, accept (2), the second form: already safe at f77fd16 and a68d02b9 by
  // S176's and S223's refusals, and pinned here so that the base check cannot
  // add a second line to them or let their moves through. Observed at f77fd16
  // on the binary: each printed its one `[position fen]` line and `fen` then
  // printed the board after 1. e4.
  TEST_CASE("a refused fen followed by moves was already safe")
  {
    const std::vector<refusal_case_t> cases = {
        {"position fen 4k3/8/8/8/8/8/8/4K3 x - - 0 1 moves e7e5",
         "info string refused [position fen] 4k3/8/8/8/8/8/8/4K3 x - - 0 1, "
         "does not load",
         "a fen that does not load"},
        {"position fen 4k3/8/8 moves e7e5",
         "info string refused [position fen] 4k3/8/8, fewer than four fields",
         "a fen with fewer than four fields"},
        {"position fen 8/8/8/4k3/8/8/8/8 w - - 0 1 moves e7e5",
         "info string refused [position fen] 8/8/8/4k3/8/8/8/8 w - - 0 1, "
         "other than one king of each colour (0 white, 1 black)",
         "a fen the placement rules refuse"},
    };

    for (const refusal_case_t& test : cases) {
      check_refused(test);
    }
  }


  // S351, the coordinator's ruling of 2026-12-05 on the fast check. The first
  // version of the fix refused every line with a token before `moves` that was
  // no base, which also refused lines that load a base and that the engine has
  // always played -- a stray token after a FEN among them, the UCI text's own
  // "ignore it and try to parse the rest". The rule is narrower: only a line
  // that loads no base is refused. These are the accepted forms, each on the
  // game the plain form of the same position leaves, and each green at f77fd16
  // and a68d02b9 as well: they pin what the engine already did. The first
  // version turned three of them red.
  TEST_CASE("a line that loads a base plays as it always did")
  {
    const std::string fen = "4k3/8/8/8/8/8/8/4K3 w - - 0 1";

    const std::vector<accepted_case_t> cases = {
        {"position startpos moves", "position startpos",
         "startpos with an empty moves list"},
        {"position fen " + fen + " moves", "position fen " + fen,
         "a fen with an empty moves list"},
        {"position kiwipete moves e2a6",
         std::string("position fen ") + KIWIPETE_POS + " moves e2a6",
         "a shortcut followed by a move"},
        // Two bases: the last one is the board, as `load_base` says.
        {"position startpos fen " + fen, "position fen " + fen,
         "two bases in one line"},
        {"position fen " + fen + " junk moves e1d2",
         "position fen " + fen + " moves e1d2",
         "a stray token after a loaded fen"},
        {"position startpos junk", "position startpos",
         "a stray token after startpos"},
        {"position junk startpos moves e2e4 e7e5",
         "position startpos moves e2e4 e7e5",
         "an unknown token before the base"},
        {"position startpos moves e2e4 e7e5\r",
         "position startpos moves e2e4 e7e5", "a trailing carriage return"},
    };

    for (const accepted_case_t& test : cases) {
      check_accepted(test);
    }
  }


  // S351. What the next command sees, through the engine's own surface: `fen`
  // prints the board after 1. e4, and the move `go` then answers is one the
  // engine plays after 1. e4 and refuses after 1. e4 e5, the board the old
  // code left. The legality is the engine's verdict, not this file's.
  TEST_CASE("the next go answers from the board before the refusal")
  {
    uci_init();

    std::string printed_before;

    {
      stdout_capture_t capture;
      uci_process_line(after_e4);
      uci_process_line("fen");
      printed_before = capture.lines().back();
    }

    std::string printed_after;
    std::string bestmove;

    {
      stdout_capture_t capture;
      uci_process_line("position startpoz moves e7e5");
      uci_process_line("fen");
      printed_after = capture.lines().back();

      uci_process_line("go depth 1");
      uci_wait_for_search();

      for (const std::string& line : capture.lines()) {
        if (line.rfind("bestmove ", 0) == 0) {
          bestmove = line.substr(9, line.find(' ', 9) - 9);
        }
      }
    }

    CHECK_EQ(printed_after, printed_before);
    REQUIRE_MESSAGE(!bestmove.empty(), "`go depth 1` printed no bestmove");

    {
      stdout_capture_t capture;
      uci_process_line("position startpos moves e2e4 " + bestmove);
      CHECK_MESSAGE(
          info_strings(capture).empty(),
          ("`" + bestmove + "` is refused after 1. e4: " + capture.str()));
    }

    {
      stdout_capture_t capture;
      uci_process_line("position startpos moves e2e4 e7e5 " + bestmove);
      CHECK_MESSAGE(capture.contains("info string refused [position moves] " +
                                     bestmove + ", not a legal move here"),
                    ("`" + bestmove +
                     "` is not refused after 1. e4 e5: " + capture.str()));
    }

    uci_shutdown();
  }


  // S351, the fast check of 2026-12-16. A bare `position` is refused before the
  // command stops the search, so a `go infinite` keeps running until `stop`;
  // any other refused line stops it first, as every `position` does. Each half
  // reads the output only after `stop` has been joined, and decides by order:
  // a line that stops the search prints its `bestmove` before its refusal, and
  // a bare `position` prints its refusal and the `bestmove` comes at `stop`.
  // The first half is the precondition that the order shows a stop at all.
  // No clock decides either: `position` joins the search it stops before it
  // returns, and `go infinite` never answers before `stop`
  // (test_audit_go_infinite.cpp).
  TEST_CASE("a refused position stops a running search unless it is bare")
  {
    uci_init();

    {
      const std::vector<std::string> lines =
          during_go_infinite("position startpoz");
      const std::vector<size_t> refused =
          lines_starting(lines, "info string refused");
      const std::vector<size_t> answered = lines_starting(lines, "bestmove");

      REQUIRE_MESSAGE(refused.size() == 1u, lines.size());
      REQUIRE_EQ(lines[refused[0]],
                 "info string refused [position] startpoz, not a base");
      REQUIRE_MESSAGE(answered.size() == 1u, lines.size());
      REQUIRE_MESSAGE(answered[0] < refused[0],
                      "`position startpoz` did not stop the search first: "
                      "its refusal came before the bestmove");
    }

    uci_shutdown();
    uci_init();

    {
      const std::vector<std::string> lines = during_go_infinite("position");
      const std::vector<size_t> refused =
          lines_starting(lines, "info string refused");
      const std::vector<size_t> answered = lines_starting(lines, "bestmove");

      REQUIRE_MESSAGE(refused.size() == 1u, lines.size());
      CHECK_EQ(lines[refused[0]],
               "info string refused [position] (none), no base given");
      REQUIRE_MESSAGE(answered.size() == 1u, lines.size());
      CHECK_MESSAGE(refused[0] < answered[0],
                    "a bare `position` stopped the search: the bestmove came "
                    "before its refusal");
    }

    uci_shutdown();
  }
}
