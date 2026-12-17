#define DOCTEST_CONFIG_IMPLEMENT_WITH_MAIN
#include <doctest.h>
#include <algorithm>
#include <chrono>
#include <condition_variable>
#include <mutex>
#include <queue>
#include <string>
#include <thread>
#include <vector>
#include "bitboard.hpp"
#include "data_structures.hpp"
#include "test_helpers.hpp"
#include "uci.hpp"

// 2026-12-01_adversarial-F08. Written by the audit at d10092f, before any fix.
// Registered in tests/CMakeLists.txt by S354, which fixed it; its step file
// has the red re-observed at 59377168, where uci_process_line() and
// tokenize_input() are as they were at d10092f, and the green after the fix.
// It links chesso_engine, as test_audit_go_infinite does, and needs no
// dataset.
// Observed red at d10092f on 2026-12-01, Release, preconditions green.
//
// UCI.txt, the copy of the protocol this repository ships, lines 23 to 25:
// "arbitrary white space between tokens is allowed", with the example
// "\t  debug \t  \t\ton\t  \n". At d10092f uci_process_line() in
// src/chesso.cpp split the line with tokenize_input(input, " "), on the space
// character and nothing else, so two tokens joined by a tab were one token: it
// named no command and the whole line was dropped without a word.
//
// The audit's case runs no search. The command under test is `position`, whose
// effect is read off the board.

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


// S354, accept (2), below the audit's case. Every command line is sent in
// three forms -- single spaces, tabs, and runs of mixed white space with a run
// at each end -- and what each form reads as is compared with the single-space
// form. Two levels: the tokens uci_process_line() dispatches on, for every
// command, and what the engine then prints and changes, for every command
// where either is visible. The searches are a `go depth 1`, a `go nodes 2000`,
// a `go depth 6`, a `test 1`, a `bench 1` and a `go infinite` stopped at once,
// each run once per form.

static std::string join(const std::vector<std::string>& words,
                        const std::string& lead,
                        const std::string& separator,
                        const std::string& trail)
{
  std::string line = lead;

  for (size_t i = 0; i < words.size(); ++i) {
    if (i > 0) { line += separator; }
    line += words[i];
  }

  return line + trail;
}


static std::string spaced(const std::vector<std::string>& words)
{ return join(words, "", " ", ""); }


// A tab at each end as well, so a line of one token is read with tabs too.
static std::string tabbed(const std::vector<std::string>& words)
{ return join(words, "\t", "\t", "\t"); }


// Every byte of UCI_WHITE_SPACE appears, so a set that lost one is seen: \v in
// the leading run, \f between tokens, and \r and \n in the trailing run, the
// end a line from a GUI on Windows line ends carries.
static std::string mixed(const std::vector<std::string>& words)
{ return join(words, " \t\v ", "\t \f \t", " \t\r\n"); }


static std::vector<std::string> tokens_of(const std::string& line)
{
  std::queue<std::string> queue = tokenize_input(line, UCI_WHITE_SPACE);
  std::vector<std::string> tokens;

  while (!queue.empty()) {
    tokens.push_back(queue.front());
    queue.pop();
  }

  return tokens;
}


// One line for every command the engine dispatches, which the case below
// requires, so a command added to the dispatch table and not here fails. A FEN
// with every field set, a four-field FEN, an option name of two words and a
// value holding a space are the lines whose tokens are put back together.
// clang-format off
static const std::vector<std::vector<std::string>> command_lines = {
  {"uci"},
  {"debug", "on"},
  {"isready"},
  {"setoption", "name", "Hash", "value", "2"},
  {"setoption", "name", "Book", "File", "value", "/nonexistent/My", "Books/x.bin"},
  {"register", "later"},
  {"ucinewgame"},
  {"position", "startpos", "moves", "e2e4", "e7e5", "g1f3"},
  {"position", "fen", "rnbqkbnr/pppp1ppp/8/4p3/4P3/8/PPPP1PPP/RNBQKBNR", "w",
   "KQkq", "e6", "0", "2", "moves", "g1f3"},
  {"position", "fen", "4k3/8/8/8/8/8/8/4K3", "w", "-", "-", "moves", "e1d2"},
  {"position", "kiwipete", "moves", "e2a6"},
  {"go", "depth", "1"},
  {"go", "nodes", "2000"},
  {"stop"},
  {"ponderhit"},
  {"quit"},
  {"pb"},
  {"fen"},
  {"help"},
  {"test", "1"},
  {"bench", "1"},
  {"clean-tt"},
};
// clang-format on


TEST_SUITE("white space between tokens: the tokens")
{
  // UCI.txt's own three lines, each said to "set the debug mode of the engine
  // on". `debug` prints nothing and nothing in the engine reads the mode, so
  // its tokens are the whole of what can be checked.
  TEST_CASE("the protocol's three examples are one line")
  {
    const std::vector<std::string> expected = {"debug", "on"};

    CHECK(tokens_of("debug on\n") == expected);
    CHECK(tokens_of("   debug     on  \n") == expected);
    CHECK(tokens_of("\t  debug \t  \t\ton\t  \n") == expected);

    CHECK(tokens_of("").empty());
    CHECK(tokens_of(" \t\n\v\f\r").empty());
  }


  TEST_CASE("every command reads the same tokens in all three forms")
  {
    for (const std::string& name : uci_command_names()) {
      const bool listed =
          std::any_of(command_lines.begin(), command_lines.end(),
                      [&name](const std::vector<std::string>& words) {
                        return words.front() == name;
                      });

      CHECK_MESSAGE(listed, ("no line in command_lines for " + name));
    }

    for (const std::vector<std::string>& words : command_lines) {
      // The precondition: the single-space form reads as the words, so the two
      // comparisons below are against the tokens the sender meant.
      REQUIRE_MESSAGE(tokens_of(spaced(words)) == words, spaced(words));

      CHECK_MESSAGE(tokens_of(tabbed(words)) == words, spaced(words));
      CHECK_MESSAGE(tokens_of(mixed(words)) == words, spaced(words));
    }
  }
}


// What is read after a line: always what it printed, without the clock, and
// for the commands that change something they print nothing about, that too.
enum reading_t
{
  PRINTED,
  GAME,
  HASH_SIZE,
  TABLE_USED,
  RUNNING,
  STOPPED,
};


struct answer_case_t
{
  std::vector<std::string> setup;
  std::vector<std::string> words;
  reading_t reading;
};


// An `info` line without its `time` and `nps` values, `bench`'s closing total
// without its rate (the one line that ends in `nps`), and no `Search time:`
// line from `test`: those move with the clock.
// Everything else a search prints is the tree, the same from the same state.
static std::string without_clock(const std::vector<std::string>& lines)
{
  std::string kept;

  for (const std::string& line : lines) {
    if (line.rfind("Search time:", 0) == 0) { continue; }

    const std::vector<std::string> words = tokens_of(line);

    for (size_t i = 0; i < words.size(); ++i) {
      const bool clock_value =
          (i > 0 && (words[i - 1] == "time" || words[i - 1] == "nps")) ||
          (i + 2 == words.size() && words[i + 1] == "nps");

      kept += clock_value ? "<clock> " : words[i] + " ";
    }

    kept += "\n";
  }

  return kept;
}


static std::string game_state()
{
  const game_t* game = uci_game();

  std::string state = generate_FEN(&game->board) + " key " +
                      std::to_string(game->board.hash) + " plies " +
                      std::to_string(game->history.size);

  for (size_t i = 0; i < game->history.size; ++i) {
    state += " " + std::to_string(game->history.entries[i].hash);
  }

  return state;
}


// A written entry has a generation; a key may be 0.
static size_t table_entries_used()
{
  const transposition_table_t* tt = uci_tt();
  size_t used = 0;

  for (size_t i = 0; i < tt->cluster_count; ++i) {
    for (size_t j = 0; j < TT_CLUSTER_ENTRIES; ++j) {
      if (tt->clusters[i].entries[j].generation != 0) { ++used; }
    }
  }

  return used;
}


// A `go infinite` is running when `line` arrives. A line not read as `stop`
// leaves it running, and the rescue sends a plain `stop` after a deadline so
// the case reads "rescued" instead of hanging. A `go infinite` never answers
// before `stop`, so on the green path the deadline decides nothing.
static std::string stop_reading(const std::string& line,
                                const stdout_capture_t& capture)
{
  std::mutex mutex;
  std::condition_variable joined;
  bool done = false;
  bool rescued = false;

  uci_process_line(line);

  std::thread rescue([&]() {
    std::unique_lock<std::mutex> lock(mutex);

    if (!joined.wait_for(lock, std::chrono::seconds(3),
                         [&done]() { return done; })) {
      rescued = true;
      lock.unlock();
      uci_process_line("stop");
    }
  });

  uci_wait_for_search();

  {
    const std::lock_guard<std::mutex> lock(mutex);
    done = true;
  }

  joined.notify_one();
  rescue.join();

  // Read only now: until the search is joined its thread may still be writing
  // into the capture.
  const std::vector<std::string> lines = capture.lines();
  const auto answers =
      std::count_if(lines.begin(), lines.end(), [](const std::string& printed) {
        return printed.rfind("bestmove ", 0) == 0;
      });

  return std::to_string(answers) + " bestmove" +
         (rescued ? ", rescued" : ", without help");
}


// Each form from a fresh engine on a new game, so two readings of a search are
// the same tree and differ only where the line was read differently.
static std::string answer(const answer_case_t& test, const std::string& line)
{
  uci_init();

  std::string reading;

  if (test.reading == STOPPED) {
    // The search starts inside the capture it prints into, and nothing swaps
    // the capture while it runs.
    stdout_capture_t capture;

    uci_process_line("ucinewgame");

    for (const std::string& setup_line : test.setup) {
      uci_process_line(setup_line);
    }

    reading = stop_reading(line, capture);
  } else {
    {
      stdout_capture_t discarded;
      uci_process_line("ucinewgame");

      for (const std::string& setup_line : test.setup) {
        uci_process_line(setup_line);
      }

      uci_wait_for_search();
    }

    stdout_capture_t capture;
    uci_process_line(line);
    uci_wait_for_search();
    reading = without_clock(capture.lines());
  }

  if (test.reading == GAME) { reading += "game " + game_state(); }
  if (test.reading == HASH_SIZE) {
    reading += "entries " + std::to_string(uci_tt()->entry_count);
  }
  if (test.reading == TABLE_USED) {
    reading += "used " + std::to_string(table_entries_used());
  }
  if (test.reading == RUNNING) {
    reading += uci_is_running() ? "running" : "not running";
  }

  // `Book File` outlives uci_init(), so every case puts it back.
  {
    stdout_capture_t discarded;
    uci_process_line("setoption name Book File value <embedded>");
  }

  uci_shutdown();

  return reading;
}


TEST_SUITE("white space between tokens: the answers")
{
  // `debug`, `register` and `ponderhit` are not here: each prints nothing and
  // changes nothing a later command reads, so their tokens, above, are what
  // can be checked of them.
  TEST_CASE("every command answers in all three forms as with single spaces")
  {
    const std::vector<std::string> tokens_only = {"debug", "register",
                                                  "ponderhit"};
    const std::string after_e4 = "position startpos moves e2e4";

    // clang-format off
    const std::vector<answer_case_t> cases = {
      {{}, {"uci"}, PRINTED},
      {{}, {"isready"}, PRINTED},
      {{}, {"setoption", "name", "Hash", "value", "2"}, HASH_SIZE},
      // The refusal names the path as read. In the two other forms a tab or a
      // run sits inside the value, and each reads back as one space.
      {{}, {"setoption", "name", "Book", "File", "value", "/nonexistent/My",
            "Books/x.bin"}, PRINTED},
      {{after_e4}, {"ucinewgame"}, GAME},
      {{after_e4}, {"position", "startpos", "moves", "e2e4", "e7e5", "g1f3"},
       GAME},
      // A FEN's fields arrive as tokens and are joined with one space, so a
      // tab between two fields leaves each field what it was.
      {{after_e4}, {"position", "fen",
                    "rnbqkbnr/pppp1ppp/8/4p3/4P3/8/PPPP1PPP/RNBQKBNR", "w",
                    "KQkq", "e6", "0", "2", "moves", "g1f3"}, GAME},
      {{after_e4}, {"position", "fen", "4k3/8/8/8/8/8/8/4K3", "w", "-", "-",
                    "moves", "e1d2"}, GAME},
      {{after_e4}, {"position", "kiwipete", "moves", "e2a6"}, GAME},
      {{}, {"go", "depth", "1"}, PRINTED},
      {{}, {"go", "nodes", "2000"}, PRINTED},
      {{"position startpos", "go infinite"}, {"stop"}, STOPPED},
      {{}, {"quit"}, RUNNING},
      {{after_e4}, {"pb"}, PRINTED},
      {{after_e4}, {"fen"}, PRINTED},
      {{}, {"help"}, PRINTED},
      {{}, {"test", "1"}, PRINTED},
      {{}, {"bench", "1"}, PRINTED},
      {{"go depth 6"}, {"clean-tt"}, TABLE_USED},
    };
    // clang-format on

    // Every command the engine dispatches has a row, or is one of the three
    // whose tokens are all there is to check.
    for (const std::string& name : uci_command_names()) {
      const bool listed = std::any_of(cases.begin(), cases.end(),
                                      [&name](const answer_case_t& test) {
                                        return test.words.front() == name;
                                      }) ||
                          std::find(tokens_only.begin(), tokens_only.end(),
                                    name) != tokens_only.end();

      CHECK_MESSAGE(listed, ("no answer row for " + name));
    }

    for (const answer_case_t& test : cases) {
      const std::string expected = answer(test, spaced(test.words));

      // The precondition: the single-space line is read in full and changes
      // what is read, so a form that dropped it or read it otherwise shows.
      REQUIRE_MESSAGE(expected.find("info string refused") == std::string::npos,
                      (spaced(test.words) + ": " + expected));
      REQUIRE_MESSAGE(expected != answer(test, ""),
                      (spaced(test.words) + ": the same as no line"));

      CHECK_MESSAGE(answer(test, tabbed(test.words)) == expected,
                    ("tabs: " + spaced(test.words)));
      CHECK_MESSAGE(answer(test, mixed(test.words)) == expected,
                    ("mixed: " + spaced(test.words)));
    }
  }
}
