#include <algorithm>
#include <array>
#include <atomic>
#include <cassert>
#include <cctype>
#include <charconv>
#include <chrono>
#include <cstdlib>
#include <future>
#include <iostream>
#include <limits>
#include <memory>
#include <mutex>
#include <optional>
#include <queue>
#include <random>
#include <sstream>
#include <thread>
#include <unordered_map>
#include <vector>
#include "bitboard.hpp"
#include "chesso_build_info.hpp"
#include "correction_history.hpp"
#include "evaluation.hpp"
#include "log.hpp"
#include "openings.hpp"
#include "search.hpp"
#include "search_params.hpp"
#include "transposition_table.hpp"
#include "uci.hpp"
#include "utils.hpp"


//-##############################    GLOBALS    #############################-//
static game_t game = {};
static std::string initial_position = DEFAULT_POSITION;
static bool opening_book_loaded = false;
static bool opening_book_enabled = false;                   // `OwnBook`
static bool opening_book_best_move = false;                 // `Best Book Move`
static std::string opening_book_file = BOOK_FILE_EMBEDDED;  // `Book File`
static bool still_in_opening = true;  // Finish the opening line
static book_t opening_book;

static std::atomic_bool stop_search_signal = false;
static std::atomic_int session_id = 0;

// stop_search_signal and session_id are one piece of state and are read and
// written as one under this. Atomics on each separately are not enough: a
// hard-limit timer that loads session_id, is preempted, and stores the stop
// flag after the next [go] has bumped the session and cleared the flag kills a
// search it was never armed for, and that search dies at its first poll -
// depth 1, an instant reply for no reason. Stale timers are the normal case,
// not the exceptional one: a move ends at its soft limit, so its hard timer is
// still sleeping when the next [go] arrives, every move of every game. Held for
// a compare and a store, never across a join or a search. S163.
static std::mutex session_mutex;
static transposition_table_t tt = {};

// The last mate line the engine was shown to deliver, kept here because it has
// to outlive a `go` and search_state_t does not: that struct is built fresh in
// iterative_deepening_search() for every search, which is exactly why a mate
// score read back from the table arrived with no line behind it. Reporting
// state only -- nothing reads it to decide, order or prune a move. S170.
static proven_mate_line_t proven_mate_line = {};

// S099's pawn correction table, beside the transposition table for the same
// reason the mate line is: it learns across every `go` of a game and
// search_state_t does not outlive one. Cleared where a game begins --
// reset_for_new_game(), so `ucinewgame` and every `bench` position -- by
// uci_init(), and by `test` wherever it clears the transposition table. Static:
// no option sizes it, and at the census's size it is 32 KiB.
static pawn_correction_t pawn_correction = {};

static std::thread search_thread;
static std::mutex output_mutex;

static std::random_device rd;
static std::mt19937_64 gen(rd());

static bool is_debug = false;
static bool running = true;

// How many times the last iterative_deepening_search() had to widen an
// aspiration window and repeat an iteration. Nothing in the engine reads it:
// it exists so a test can assert that the window schedule was actually in
// force, which a mate case driven through this function otherwise cannot tell
// from a search that never narrowed anything. S021.
static int last_aspiration_failures = 0;

// The time manager's state after the last completed iteration of the last
// iterative_deepening_search(). Read by nothing in the engine, for the same
// reason as above: the scale is a pure function and a loop that computed it
// and ignored it would satisfy every test written against the function alone.
// S089.
static int last_best_move_stability = 0;
static int last_score_drop_cp = 0;
static int last_time_scale_percent = 100;

// The node-fraction scaler's half of the same state, S132. Read by nothing in
// the engine either, and three numbers because the rule has three observable
// parts: the share the tree produced, what that share was worth, and the
// product the soft limit was taken from. A test that saw only the product
// could not tell a fraction computed wrongly from a factor applied wrongly.
static int last_bestmove_node_percent = 0;
static int last_node_factor_percent = 100;
static int last_soft_scale_percent = 100;

// The fraction's denominator, kept beside the percentage because the
// percentage cannot show what it was taken over: a loop that cleared the
// buckets between iterations, or one that missed the aspiration re-searches,
// reports a plausible percentage of the wrong tree. With this a test holds the
// loop to an exact identity instead -- the nodes it reported are the buckets
// plus one per search() call, and the loop makes one call per iteration and
// one per widening.
static uint64_t last_root_nodes_total = 0;

// And the limit those three produced, in milliseconds, after the clamp to the
// hard limit. The percentages above cannot show the clamp -- it is the one
// step of the calculation that is not a percentage -- and the clamp is the
// promise compute_search_time_budget() makes about the clock, so it gets a
// number a test can read instead of a duration a test has to measure. S132.
static int64_t last_soft_limit_ms = 0;

// Every root search of the last iterative_deepening_search(), S115. Read by
// nothing in the engine either: the loop prints one line per iteration and none
// per re-search, so without it a test cannot see a window move, and the
// schedule could be computed right by aspiration_after_fail() and never used.
static std::vector<aspiration_search_t> last_aspiration_searches;


//-#############################   DECLARATIONS  ############################-//
typedef bool (*process_func)(std::queue<std::string>&);


const game_t* uci_game()
{ return &game; }


const transposition_table_t* uci_tt()
{ return &tt; }


const pawn_correction_t* uci_pawn_correction()
{ return &pawn_correction; }


int uci_last_aspiration_failures()
{ return last_aspiration_failures; }


int uci_last_best_move_stability()
{ return last_best_move_stability; }


int uci_last_score_drop_cp()
{ return last_score_drop_cp; }


int uci_last_time_scale_percent()
{ return last_time_scale_percent; }


int uci_last_bestmove_node_percent()
{ return last_bestmove_node_percent; }


int uci_last_node_factor_percent()
{ return last_node_factor_percent; }


int uci_last_soft_scale_percent()
{ return last_soft_scale_percent; }


int64_t uci_last_soft_limit_ms()
{ return last_soft_limit_ms; }


uint64_t uci_last_root_nodes_total()
{ return last_root_nodes_total; }


const std::vector<aspiration_search_t>& uci_last_aspiration_searches()
{ return last_aspiration_searches; }


void uci_reply(const std::string& response)
{
  const std::lock_guard<std::mutex> lock(output_mutex);
  std::cout << (response + "\n") << std::flush;
}


// Every path that mutates the board or the transposition table, or that ends
// the process, must call this first.
void stop_and_join_search()
{
  stop_search_signal = true;

  if (search_thread.joinable()) { search_thread.join(); }
}


// Opens a new search session: a fresh id and a cleared stop flag, published as
// one. Every timer armed for an earlier search is disarmed by the id, and the
// two stores are under session_mutex so a timer's check cannot straddle them.
// Call after stop_and_join_search(), before arming a timer of your own. S163.
void begin_search_session()
{
  const std::lock_guard<std::mutex> lock(session_mutex);

  session_id++;
  stop_search_signal = false;
}


// Waits for a running [go] to finish on its own, without cutting it short. A
// GUI never needs this - it just reads bestmove off stdout - but a test has to
// know when the reply has been written.
void uci_wait_for_search()
{
  if (search_thread.joinable()) { search_thread.join(); }
}


//-###########################  COMMAND DECLARATIONS  #######################-//
bool command_uci(std::queue<std::string>& args);
bool command_debug(std::queue<std::string>& args);
bool command_isready(std::queue<std::string>& args);
bool command_setoption(std::queue<std::string>& args);
bool command_register(std::queue<std::string>& args);
bool command_ucinewgame(std::queue<std::string>& args);
bool command_position(std::queue<std::string>& args);
bool command_go(std::queue<std::string>& args);
bool command_stop(std::queue<std::string>& args);
bool command_ponderhit(std::queue<std::string>& args);
bool command_quit(std::queue<std::string>& args);

bool command_print_board(std::queue<std::string>& args);
bool command_fen(std::queue<std::string>& args);
bool command_help(std::queue<std::string>& args);
bool command_test(std::queue<std::string>& args);
bool command_bench(std::queue<std::string>& args);
bool command_clean_TT(std::queue<std::string>& args);

// clang-format off
static const std::unordered_map<std::string, process_func> commands = {
  {"uci", command_uci},
  {"debug", command_debug},
  {"isready", command_isready},
  {"setoption", command_setoption},
  {"register", command_register},
  {"ucinewgame", command_ucinewgame},
  {"position", command_position},
  {"go", command_go},
  {"stop", command_stop},
  {"ponderhit", command_ponderhit},
  {"quit", command_quit},
  // custom commands
  {"pb", command_print_board},
  {"fen", command_fen},
  {"help", command_help},
  {"test", command_test},
  {"bench", command_bench},
  {"clean-tt", command_clean_TT},
};
// clang-format on


//-############################  UTILS FUNCTIONS  ###########################-//
std::ostream& operator<<(std::ostream& os, std::queue<std::string> q)
{
  os << "[";
  while (!q.empty()) {
    os << "\"" << q.front() << "\"";
    q.pop();
    if (!q.empty()) { os << ", "; }
  }
  os << "]";
  return os;
}


// The predicate takes an unsigned char: std::isspace() on a negative char is
// undefined, and text from a GUI or a file may hold bytes above 127.
std::string trim_whitespace(const std::string& str)
{
  const auto is_space = [](unsigned char c) { return std::isspace(c) != 0; };

  // Find the first non-whitespace character
  auto start = std::find_if_not(str.begin(), str.end(), is_space);
  // Find the last non-whitespace character
  auto end = std::find_if_not(str.rbegin(), str.rend(), is_space).base();

  // If the string is all whitespace, return an empty string
  return (start < end) ? std::string(start, end) : std::string();
}


// `UCI.txt`, the copy of the protocol this repository ships: "The name and
// value of the option in <id> should not be case sensitive". Folded with an
// unsigned char because std::tolower() on a negative char is undefined, and an
// option name arrives from a GUI. S209.
static std::string fold_case(const std::string& text)
{
  std::string folded = text;

  std::transform(folded.begin(), folded.end(), folded.begin(), [](char c) {
    return static_cast<char>(std::tolower(static_cast<unsigned char>(c)));
  });

  return folded;
}


std::optional<uci_move_t> algebraic_to_uci_move(const std::string& p)
{
  if (p.length() < 4 || p.length() > 5) { return {}; }

  uint8_t from_file = p[0];
  uint8_t from_rank = p[1];
  uint8_t to_file = p[2];
  uint8_t to_rank = p[3];

  if (from_file < 'a' || from_file > 'h' || from_rank < '1' ||
      from_rank > '8') {
    return {};
  }

  if (to_file < 'a' || to_file > 'h' || to_rank < '1' || to_rank > '8') {
    return {};
  }

  from_file = from_file - 'a';
  from_rank = from_rank - '1';

  to_file = to_file - 'a';
  to_rank = to_rank - '1';

  const index_t from = position_to_index(from_file, from_rank);
  const index_t to = position_to_index(to_file, to_rank);

  uci_move_t move;
  move.from = from;
  move.to = to;
  move.promotion = TO_NONE;

  if (p.length() == 5) {
    // Handle promotion
    switch (p[4]) {
      case 'Q':
      case 'q':
        move.promotion = TO_QUEEN;
        break;
      case 'N':
      case 'n':
        move.promotion = TO_KNIGHT;
        break;
      case 'R':
      case 'r':
        move.promotion = TO_ROOK;
        break;
      case 'B':
      case 'b':
        move.promotion = TO_BISHOP;
        break;

      default:
        return {};
        break;
    }
  }

  return move;
}


std::string promotion_to_string(const promotion_t promotion)
{
  switch (promotion) {
    case TO_QUEEN:
      return "q";
      break;
    case TO_KNIGHT:
      return "n";
      break;
    case TO_ROOK:
      return "r";
      break;
    case TO_BISHOP:
      return "b";
      break;

    default:
      assert(false);
      break;
  }

  assert(false);
  return "ERROR";
}


std::string uci_move_to_algebraic(const uci_move_t* move)
{
  assert(move != nullptr);
  std::string result;
  result += index_to_str(move->from);
  result += index_to_str(move->to);

  if (move->promotion != TO_NONE) {
    result += promotion_to_string(move->promotion);
  }

  return result;
}


std::string best_move_to_string(const uci_search_result_t& result)
{
  // UCI null move is 0000
  if (result.best_move == 0) { return "0000"; }
  return uci_move_to_algebraic(&result.uci_best_move);
}


std::string pv_to_string(const pv_t* pv)
{
  assert(pv != nullptr);

  std::stringstream ss;

  for (size_t i = 0; i < pv->length; ++i) {
    const uci_move_t move = {MOVE_FROM(pv->table[i]), MOVE_TO(pv->table[i]),
                             MOVE_PROMOTED(pv->table[i])};

    ss << uci_move_to_algebraic(&move) << " ";
  }

  return ss.str();
}


bool check_move_legality(move_t move)
{
  move_t moves[MAX_MOVES];
  const size_t moves_size = generate_moves(game_tables(), &game.board, moves);

  if (moves_size < 1) {
    LOG_E << print_move(move) << " ILLEGAL. No move available in this position"
          << END_E;
    return false;
  }

  bool found = false;
  for (size_t i = 0; i < moves_size; ++i) {
    // NOTE: Here the check must be wick. Only from, to and promotion
    if (unpacked_move_t(move) == unpacked_move_t(moves[i])) {
      found = true;
      break;
    }
  }

  if (!found) {
    LOG_E << print_move(move) << " ILLEGAL. Is not in the legal move list"
          << END_E;
    return false;
  }

  // Attempt to make the move
  const bool res = make_move(&game, move);

  if (!res) {
    LOG_E << print_move(move) << " ILLEGAL. Failed to make the move" << END_E;
    return false;
  }

  unmake_move(&game);

  return true;
}


//-#############################    FUNCTIONS    ############################-//

// The load half of set_position(), and all of it that command_position() may
// run before it knows the whole command succeeds. Puts `fen` on the board or
// leaves the game exactly as it was, and touches neither piece of state a *new
// base* owns -- `initial_position` and `still_in_opening`. S210, raised by the
// fast check over its first half: the moves loop's refusal restored `game` and
// none of what a new base then owned, so `position <a different base> moves
// zzzz` wiped a table the GUI had paid a search for and re-armed the book for a
// command that never took effect. The table stopped being a new base's in S271.
static bool load_position(const std::string& fen)
{
  // S176 (2026-09-03_adversarial-F04). A FEN that does not load leaves the
  // engine exactly where it was, moves included: the whole game -- board,
  // history, hash randoms -- is saved before the load and put back after a
  // failure, since load_FEN() may have written part of the board before it
  // rejected the rest. Reloading `initial_position` here was reloading the
  // last *FEN*, not the last *position*, so every move applied since was lost
  // and one malformed FEN after `startpos moves e2e4` put the engine on the
  // start position. The copy is about 100 KB and `position` is not on any
  // search path. The refusal goes on the UCI channel in every build: LOG_E is
  // silent in the binary that ships (the S137 pattern).
  const game_t previous = game;

  // S208, extended by S223: the loader names a semantic refusal -- more than 16
  // pieces of a colour, a pawn on a back rank, other than one king of each
  // colour, the side not to move in check -- and a syntax failure names
  // nothing, which is what "does not load" covers. Same shape either way, so a
  // harness reading the channel sees one message class.
  std::string reason;

  if (!load_FEN(fen, &game, &reason)) {
    game = previous;
    uci_reply("info string refused [position fen] " + fen + ", " +
              (reason.empty() ? "does not load" : reason));
    return false;
  }

  return true;
}


// The commit half: a base the engine was not already standing on gets a
// re-armed book, and `initial_position` remembers which base that is so the
// next command can tell. Idempotent on the same FEN, which is what keeps a
// repeated `position startpos moves ...` from re-arming the book between a
// GUI's moves.
//
// It does not clear the table. Until S271 it did, so a client that sends the
// board as a bare FEN, or moves its base after a capture, searched every move
// cold: +21.8 to +26.8 % nodes to the same depth for a bare FEN each move,
// adocs/data/S271_replay.md. New-game signalling is `ucinewgame`'s (UCI.txt),
// and an entry kept from another game holds its place no longer than one from
// earlier in the same game: tt_store_entry() weighs every entry by depth less
// two plies per search of age, and a store of a position its cluster does not
// hold always lands. Until S119 the slot was one entry, and one the 8-bit
// generation had come round to -- every 255 searches -- refused shallower
// stores as this search's own. DEC-264.
static void commit_position_base(const std::string& fen)
{
  if (initial_position == fen) { return; }

  initial_position = fen;

  still_in_opening = true;
}


bool set_position(const std::string& fen)
{
  if (!load_position(fen)) { return false; }

  commit_position_base(fen);

  return true;
}


// Loads whatever `Book File` currently names. A failure leaves the engine with
// no book rather than falling back to the built-in one: a harness that asked
// for a particular book and silently got a different one is measuring something
// nobody configured. S172.
void try_load_opening_book()
{
  opening_book = book_t{};

  const bool embedded =
      opening_book_file.empty() || opening_book_file == BOOK_FILE_EMBEDDED;

  std::string reason;

  opening_book_loaded =
      embedded ? load_book_embedded(&opening_book)
               : load_book_from_file(opening_book_file, &opening_book, &reason);

  if (opening_book_loaded) {
    LOG_I << "Opening book loaded correctly! " << opening_book.num_of_positions
          << " entries." << END_I;
    return;
  }

  if (embedded) {
    LOG_E << "Failed to load the built-in opening book." << END_E;
    return;
  }

  // On the UCI channel and not only in the log. LOG_E compiles to
  // `if (false) std::clog` under NDEBUG and the shipping binary is a Release
  // build, so a mistyped path would otherwise be answered by silence -- the
  // failure S137 removed for a refused search parameter, one option along.
  uci_reply("info string book [" + opening_book_file +
            "] not loaded: " + reason + ". Playing without a book");
}


// Every character of `delimiters` separates, and a run of them is one
// separator, at either end of the line as between two tokens.
std::queue<std::string> tokenize_input(const std::string string,
                                       const std::string delimiters)
{
  std::queue<std::string> tokens;
  size_t start = string.find_first_not_of(delimiters);

  while (start != std::string::npos) {
    const size_t end = string.find_first_of(delimiters, start);
    tokens.push(string.substr(start, end - start));
    start = string.find_first_not_of(delimiters, end);
  }

  return tokens;
}


void stop_search_after_ms(uint64_t ms)
{
  std::thread job([ms, session = session_id.load()]() {
    std::chrono::milliseconds time_to_sleep(ms);
    std::this_thread::sleep_for(time_to_sleep);

    // Check and store as one decision, so no [go] can slip between them.
    const std::lock_guard<std::mutex> lock(session_mutex);

    if (session_id == session) { stop_search_signal = true; }
  });

  // Left the timer be, we return! Adios
  job.detach();
}


search_time_budget_t compute_search_time_budget(int remaining_ms,
                                                int increment_ms,
                                                int movestogo)
{
  assert(movestogo >= 0);
  assert(remaining_ms > 0);
  assert(increment_ms >= 0);

  // The allocation this move is measured against, before either limit is taken
  // from it. int64 throughout: remaining_ms is whatever the GUI sent, up to
  // INT_MAX, and TM_HARD_PERCENT multiplies it.
  //
  // With a movestogo the clock has a boundary and the share is the obvious
  // one. Without, there is no boundary, and the number that used to be divided
  // by was a fabricated 20 - so a sudden-death game was played as though a
  // control sat twenty moves out, at move 3 and at move 90 alike. A percentage
  // of what is actually left claims nothing about the move count. S089.
  const int64_t clock_part =
      (movestogo > 0)
          ? (static_cast<int64_t>(remaining_ms) / movestogo)
          : ((static_cast<int64_t>(remaining_ms) * TM_SUDDEN_DEATH_PERCENT) /
             100);

  const int64_t base_ms =
      clock_part +
      ((static_cast<int64_t>(increment_ms) * TM_INCREMENT_PERCENT) / 100);

  int64_t hard_ms = (base_ms * TM_HARD_PERCENT) / 100;
  int64_t soft_ms = (base_ms * TM_SOFT_PERCENT) / 100;

  // Never budget more than is actually left. This is the line between a late
  // move and a lost game, so it is applied to the hard limit - the one a timer
  // is armed at - and nothing downstream is allowed to raise it again: the
  // scaling in iterative_deepening_search() moves the soft limit only.
  hard_ms = std::min(hard_ms, static_cast<int64_t>(remaining_ms) -
                                  static_cast<int64_t>(MOVE_OVERHEAD_MS));

  // The floor is half the clock, capped at 50ms, and below 2 * MOVE_OVERHEAD_MS
  // it is the only thing left holding the budget up - the cap above has already
  // gone negative. At remaining_ms == 1 that halving lands on zero as well, and
  // a zero budget arms no timer, so with no depth and no node limit nothing at
  // all bounds the search and the engine never answers. One millisecond loses
  // on time; silence hangs the match. S036.
  const int64_t floor_ms = std::max(1, std::min(50, remaining_ms / 2));

  hard_ms = std::max(hard_ms, floor_ms);

  // The soft limit is the smaller of the two by construction. On a clock short
  // enough for the floor to be the whole budget the two meet, which is right:
  // there is no second iteration to decide about.
  soft_ms = std::max<int64_t>(std::min(soft_ms, hard_ms), 1);

  return {static_cast<int>(soft_ms), static_cast<int>(hard_ms)};
}


int search_time_scale_percent(int best_move_stability, int score_drop_cp)
{
  assert(best_move_stability >= 0);
  assert(score_drop_cp >= 0);

  int scale = 100;

  // A best move that has survived several iterations is unlikely to fall in
  // the next one, so each unchanged iteration takes a slice off. Capped,
  // because the confidence stops growing long before the iterations do.
  const int stability = std::min(best_move_stability, TM_STABILITY_MAX);
  scale -= stability * TM_STABILITY_PERCENT;

  // A score that fell means the position is turning out worse than the
  // previous iteration thought, which is exactly when the next iteration is
  // worth beginning. Linear in the fall up to TM_FALLING_MAX_CP, flat above.
  const int drop = std::min(score_drop_cp, TM_FALLING_MAX_CP);
  scale += (drop * TM_FALLING_PERCENT) / TM_FALLING_MAX_CP;

  // The two are independent settings and their product is not bounded by
  // either range, so the floor is what keeps the soft limit off zero. Without
  // it a stability discount large enough to go negative would end every search
  // at depth one.
  //
  // S132 adds a third factor on top of this one and floors the **product** of
  // the three at the same TM_SCALE_MIN_PERCENT, in
  // iterative_deepening_search(). Flooring here as well costs nothing and is
  // kept: this function is the pure answer to "what are the last iterations
  // worth", it has callers of its own in the tests, and a floor applied twice
  // to a value that is already above it is the identity.
  return std::max(scale, TM_SCALE_MIN_PERCENT);
}


int search_time_node_factor_percent(int bestmove_node_percent)
{
  assert(bestmove_node_percent >= 0);
  assert(bestmove_node_percent <= 100);

  // THE OFF VALUE, DEC-215, and it is a switch and not a range end that
  // happens to look inert. The formula below reads 0 at TM_NODE_SCALE_PCT 0 --
  // every soft limit crushed onto the floor, which is the opposite of off --
  // so the neutral answer is returned before any arithmetic runs. In the
  // release build the constant folds and the whole rule disappears with it,
  // which is what makes the SPRT's H0 reading one default flip rather than a
  // revert of the commit.
  if (TM_NODE_SCALE_PCT == 0) { return 100; }

  // More of the root's nodes under the best move is less doubt about it, so
  // the factor falls as the share rises -- linearly, in the percent units the
  // rest of the time manager works in. Both ends are bounded by the declared
  // ranges rather than by a clamp: the share is at most 100 and
  // TM_NODE_BASE_PCT is at least 100, so the product is never negative, and at
  // the range tops it reaches 400 * 300 / 100 = 1200, four orders inside int.
  return ((TM_NODE_BASE_PCT - bestmove_node_percent) * TM_NODE_SCALE_PCT) / 100;
}


aspiration_window_t aspiration_after_fail(aspiration_window_t window,
                                          int score,
                                          bool mate_found)
{
  assert(window.alpha < window.beta);
  assert(window.delta >= 1);
  assert(score <= window.alpha || score >= window.beta);

  const bool fail_low = (score <= window.alpha);

  if (mate_found || window.delta > ASPIRATION_MAX_DELTA) {
    // The escape. A mate score is tens of thousands of centipawns away and a
    // band widening towards it would pay several full searches to arrive where
    // one gets to now; past ASPIRATION_MAX_DELTA the band has stopped earning
    // its cut-offs. Both bounds are replaced, so the pull below is never
    // computed on this path.
    window.alpha = -SEARCH_SCORE_INF;
    window.beta = SEARCH_SCORE_INF;
  } else if (fail_low) {
    // THE PULL, S115. The failed search proved the root worth no more than
    // alpha, so beta comes down toward it by AspirationFailLowPull quarters of
    // the window before alpha is pushed below the returned score. Only between
    // two finite bounds: the loop's own windows never reach here with an
    // infinite one -- the escape above replaces both -- but a top already at
    // SEARCH_SCORE_INF would be pulled to about a billion, which is neither the
    // open window nor a band around anything. The width is taken in 64 bits so
    // the product is defined for any window this is handed.
    if (window.alpha > -SEARCH_SCORE_INF && window.beta < SEARCH_SCORE_INF) {
      const int64_t width = static_cast<int64_t>(window.beta) - window.alpha;

      window.beta -= static_cast<int>((width * ASPIRATION_FAIL_LOW_PULL) / 4);
    }

    window.alpha = std::max(score - window.delta, -SEARCH_SCORE_INF);
  } else {
    window.beta = std::min(score + window.delta, SEARCH_SCORE_INF);
  }

  // Never by less than a centipawn, so the escape is reached at every
  // AspirationWidenPct in range, its floor of 100 included. At the shipped 200
  // the product is the larger and this is the doubling S021 shipped.
  window.delta =
      std::max(window.delta + 1, (window.delta * ASPIRATION_WIDEN_PCT) / 100);

  return window;
}


bool is_command(const std::string& command)
{
  auto it = commands.find(command);
  if (it != commands.end()) { return true; }
  return false;
}


bool try_move(unpacked_move_t* move_candidate)
{
  assert(move_candidate != nullptr);

  move_t moves[MAX_MOVES];
  const size_t moves_count = generate_moves(game_tables(), &game.board, moves);

  // Fix the possible weirdo move notation for castling
  fix_weirdo_castling(&game.board, move_candidate);

  // Search the move in the list of legal moves
  for (size_t i = 0; i < moves_count; ++i) {
    const unpacked_move_t move(moves[i]);

    // Set this so we can perform the comparison
    move_candidate->piece = move.piece;

    if (move == *move_candidate) {
      // Apply the found move
      bool move_result = make_move(&game, moves[i]);

      if (move_result) { return true; }

      break;
    }
  }

  return false;
}


// Matches a book entry against the real move list and returns the generated
// encoding of that move, or 0 when it is not legal here. Only from, to and the
// promotion piece are compared: the book carries its own flags and they are
// not necessarily the ones generate_moves() produces.
move_t validate_book_move(move_t book_move)
{
  move_t moves[MAX_MOVES];
  const size_t count = generate_moves(game_tables(), &game.board, moves);

  for (size_t i = 0; i < count; ++i) {
    if (MOVE_FROM(moves[i]) != MOVE_FROM(book_move) ||
        MOVE_TO(moves[i]) != MOVE_TO(book_move) ||
        MOVE_PROMOTED(moves[i]) != MOVE_PROMOTED(book_move)) {
      continue;
    }

    if (make_move(&game, moves[i])) {
      unmake_move(&game);
      return moves[i];
    }
  }

  return 0;
}


// The weighted draw below is the engine's one deliberate use of randomness in
// a reply, which is why the UCI book path had never been in a deterministic
// test: every process drew a different legal move for the same position.
// `CHESSO_BOOK_SEED` is the hook that pins it, and nothing else in the engine
// reads the variable. A non-empty whole base-10 unsigned number seeds `gen`;
// anything else -- letters, a sign, trailing text, an empty value, a number no
// uint64_t holds -- is refused on the channel and the std::random_device
// seeding stands, so a harness that sets nothing still gets a different opening
// every game and one that sets nonsense is told rather than quietly pinned.
//
// The refusal goes to uci_reply() and not to LOG_W: LOG_W compiles to
// `if (false)` under NDEBUG and the shipping binary is a Release build, so a
// mistyped seed would otherwise be answered by silence in the only build that
// plays. DEC-184, the S172 and S176 pattern -- what the engine drops, it says
// so on the channel.
//
// Read from uci_init() rather than from `gen`'s initialiser, which runs before
// any main() and therefore before a test could set the variable at all. The one
// getenv() call happens before any search thread exists, so POSIX leaving
// getenv() free to be thread-unsafe costs nothing here. S194.
static void seed_book_draw_from_environment()
{
  const char* const text = std::getenv("CHESSO_BOOK_SEED");

  if (text == nullptr) { return; }

  const std::string value = text;
  const char* const last = value.data() + value.size();

  uint64_t seed = 0;
  const std::from_chars_result parsed =
      std::from_chars(value.data(), last, seed);

  // An empty value lands here too: from_chars() reports invalid_argument when
  // it is given nothing to read.
  if (parsed.ec != std::errc() || parsed.ptr != last) {
    uci_reply("info string refused [CHESSO_BOOK_SEED] " + value +
              ", not an unsigned 64-bit decimal integer. Seeding the book "
              "draw from std::random_device");
    return;
  }

  gen.seed(static_cast<std::mt19937_64::result_type>(seed));
}


// Picks a book move for the current position, or 0 when the book has nothing
// playable here.
//
// Selection follows the Polyglot format's own semantics, which is what
// Stockfish did while it had a book: an entry's `weight` is how often the book
// wants that move played, so the default draws in proportion to weight and
// `Best Book Move` takes the heaviest entry instead. Until S172 this drew
// uniformly and never read the weight field at all, so a line the book gave one
// game of weight was played as often as one it gave two hundred.
move_t search_book_move()
{
  move_t result = {};

  if (!opening_book_loaded || !opening_book_enabled || !still_in_opening) {
    return result;
  }

  move_t moves[MAX_MOVES];
  uint16_t weights[MAX_MOVES];
  const size_t moves_cout =
      get_book_moves_for_key(&opening_book, &game.board, moves, weights);

  // A book move is reported to the GUI as the best move without ever being
  // searched or played, so nothing else would catch a bad one. A polyglot
  // key collision or a malformed book used to forfeit the game outright.
  move_t legal_moves[MAX_MOVES];
  uint16_t legal_weights[MAX_MOVES];
  size_t legal_count = 0;

  for (size_t i = 0; i < moves_cout; ++i) {
    const move_t validated = validate_book_move(moves[i]);

    if (validated != 0) {
      legal_weights[legal_count] = weights[i];
      legal_moves[legal_count++] = validated;
    }
  }

  if (legal_count != moves_cout) {
    LOG_W << "Opening book returned " << (moves_cout - legal_count)
          << " illegal move(s) for this position, discarded" << END_W;
  }

  if (legal_count == 0) {
    // We finish the move lines or move not found, disabling it
    still_in_opening = false;
    return result;
  }

  size_t index = 0;

  if (opening_book_best_move) {
    for (size_t i = 1; i < legal_count; ++i) {
      if (legal_weights[i] > legal_weights[index]) { index = i; }
    }
  } else {
    uint64_t total = 0;

    for (size_t i = 0; i < legal_count; ++i) {
      total += legal_weights[i];
    }

    if (total == 0) {
      // Every entry here is weightless, which a hand-made book can be. There is
      // no preference to honour, so the uniform draw is the whole distribution
      // rather than a fallback that loses information.
      std::uniform_int_distribution<size_t> dist(0, legal_count - 1);
      index = dist(gen);
    } else {
      // Extreme excluded: `total` itself must land on no entry.
      std::uniform_int_distribution<uint64_t> dist(0, total - 1);

      uint64_t ticket = dist(gen);

      for (size_t i = 0; i < legal_count; ++i) {
        if (ticket < legal_weights[i]) {
          index = i;
          break;
        }

        ticket -= legal_weights[i];
      }
    }
  }

  assert(index < legal_count);
  result = legal_moves[index];

  LOG_I << "Found position in the opening book." << END_I;

  return result;
}


// A search cut off before it finishes even one root move still owes the GUI a
// move. Only a position with no legal move at all may answer with the UCI null
// move.
move_t first_legal_move()
{
  move_t moves[MAX_MOVES];
  const size_t count = generate_moves(game_tables(), &game.board, moves);

  for (size_t i = 0; i < count; ++i) {
    if (make_move(&game, moves[i])) {
      unmake_move(&game);
      return moves[i];
    }
  }

  return 0;
}


// One root search of the aspiration loop, recorded for the tests (S115). The
// record is written after the search and read by nothing in the engine, so the
// search is the one the loop would have made without it.
static search_t aspiration_root_search(int depth,
                                       const aspiration_window_t& window,
                                       search_state_t* state)
{
  aspiration_search_t record = {};
  record.iteration = depth;
  record.window = window;

  search_t result = search(depth, &game, state, window.alpha, window.beta);

  record.score = result.score;
  record.mate_found = result.mate_found;
  record.aborted = state->aborted;
  record.best_move = result.best_move;
  record.pv_move = (result.pv.length > 0) ? result.pv.table[0] : 0;
  record.pv_length = result.pv.length;

  last_aspiration_searches.push_back(record);

  return result;
}


// The aborted path's line choice, after the walk has had the line: what
// iterative_deepening_search() prints beside `mate_in`, the last completed
// iteration's score, and its comment there says why. The line stands only if
// mate_pv_reaches() it; short or wrong, it gives way to `last_complete` when
// that starts with the same move and reaches the mate; otherwise a wrong one
// is cut below the distance and a short one stays short. `root` is the
// position both lines start from and is left as it was. Its own function so a
// test can hand it a constructed position and lines -- no search measured
// reaches the cut (adocs/data/S295_census.txt) -- through
// uci_aborted_mate_line_probe(). S295.
static void choose_aborted_mate_line(game_t* root,
                                     pv_t* line,
                                     const pv_t* last_complete,
                                     int mate_in)
{
  const size_t needed = plies_to_deliver(mate_in);

  // DEC-122's refusal: shorter than the mate needs.
  const bool short_line = line->length < needed;

  // Long enough to claim the mate, and not checkmate at its distance.
  const bool wrong_line = !short_line && !mate_pv_reaches(root, line, mate_in);

  const bool same_choice = last_complete->length > 0 &&
                           last_complete->table[0] == line->table[0] &&
                           mate_pv_reaches(root, last_complete, mate_in);

  if ((short_line || wrong_line) && same_choice) {
    *line = *last_complete;
  } else if (wrong_line) {
    cut_unreached_mate_pv(root, line, mate_in);
  }
}


void uci_aborted_mate_line_probe(game_t* root,
                                 pv_t* line,
                                 const pv_t* last_complete,
                                 int mate_in)
{ choose_aborted_mate_line(root, line, last_complete, mate_in); }


uci_search_result_t iterative_deepening_search(const uci_search_options_t& conf)
{
  uci_search_result_t result = {};
  result.total_node_explored = 0;

  // If no move found in the book search by engine
  // NOTE: stop_search_signal is cleared by the caller before the timer is
  // armed. Clearing it here would race with the timer and with "stop".
  // Heap-owned, not a local: search_state_t is 1.4 MiB and this runs on
  // search_thread, where a macOS std::thread's default 512 KiB stack would not
  // hold it. Value-initialised exactly as `= {}` was. S222.
  auto state_owner = std::make_unique<search_state_t>();
  search_state_t& state = *state_owner;
  state.tt = &tt;
  state.proven_mate = &proven_mate_line;
  state.pawn_correction = &pawn_correction;
  assert(state.tt != nullptr);

  tt_new_search(state.tt);

  // S210, 2026-09-10_adversarial-F21. The real signal, from the first
  // iteration on. It used to be a local `never_stop` that the loop swapped out
  // only after the first search() had returned, so depth 1 answered neither
  // `stop` nor the hard timer.
  //
  // Nothing noticed because depth 1 is short: over 400 corpus positions,
  // round-tripped through the UCI pipe, the median is 1.36 ms and the p99
  // 3.16 ms, and the same measurement on the binary that could not be stopped
  // reads 1.33 and 2.99 -- the same engine (adocs/data/S210_depth1_latency.py;
  // the audit's own 0.56 / 1.04 was taken without the pipe). On a pathological
  // board the reviewer measured 254 ms burned against a 100 ms clock, which is
  // a forfeit with no rule broken above it, and the board the repository's
  // case was written on, eight queens a side
  // (q1q1q1q1/1q1q1q1k/8/8/8/8/1Q1Q1Q1K/Q1Q1Q1Q1 w - - 0 1), spent 13.5 ms and
  // 42371 nodes finishing a depth-1 iteration that was told to stop before it
  // began. `go depth 1` there read 48840 nodes at S319, on `046c3dd`. It is the
  // board tests/test_engine.cpp "a stop inside the first iteration cuts it and
  // the hard timer ends the search within its bound" stops -- again since
  // S022's second verdict left, whose early-out had cut it to 10187 nodes --
  // and the case times its hard limit on a board of its own.
  //
  // A depth-1 iteration that is cut still owes a move and still produces one:
  // it publishes no PV, so the first_legal_move() fallback below answers.
  state.stop = &stop_search_signal;

  const auto beguine_of_the_search = std::chrono::steady_clock::now();

  // Carried across iterations so an aborted one can report the last score and
  // depth that actually mean something alongside the line it will play.
  std::string last_score = "cp 0";
  int last_complete_depth = 0;

  // The mate distance behind last_score, when it is a mate. Carried because the
  // score printed and the line printed can come from different iterations, and
  // the line then has to be completed against the score it is printed beside.
  // S170.
  bool last_score_is_mate = false;
  int last_mate_in = 0;

  // The line the last completed iteration printed, already completed against
  // its own score. Kept for the aborted iteration whose line the walk cannot
  // complete against that same score, below. S202, DEC-251.
  pv_t last_complete_pv = {};

  // The centre of the next iteration's aspiration window, and whether there is
  // one to use. Set only from an iteration that finished inside its window: an
  // aborted iteration's score is meaningless and a fail-high or fail-low one is
  // a bound, so neither is a position estimate to build a band around. S021.
  int aspiration_score = 0;
  bool aspiration_ready = false;

  last_aspiration_failures = 0;
  last_aspiration_searches.clear();
  last_best_move_stability = 0;
  last_score_drop_cp = 0;
  last_time_scale_percent = 100;
  last_bestmove_node_percent = 0;
  last_node_factor_percent = 100;
  last_soft_scale_percent = 100;
  last_soft_limit_ms = 0;
  last_root_nodes_total = 0;

  // The hard limit is armed as a timer by the caller, and it is what stops the
  // search inside an iteration. What is decided down here is the other half:
  // whether to begin another iteration at all. S089.
  //
  // A caller that fills in only the hard limit gets soft == hard, which is
  // what the fixed-limit paths ([go movetime], the no-limit fallback) want.
  const int64_t hard_limit_ms = conf.search_time_ms;
  const int64_t soft_base_ms = (conf.search_soft_time_ms > 0)
                                   ? conf.search_soft_time_ms
                                   : conf.search_time_ms;

  int64_t soft_limit_ms = soft_base_ms;

  // The scale's two inputs: how many completed iterations in a row returned
  // the same best move, and how far the score fell in the last one.
  move_t previous_best_move = 0;
  int best_move_stability = 0;
  int previous_score = 0;
  bool previous_score_ready = false;

  for (int current_depth = 1; current_depth <= conf.depth; ++current_depth) {
    // Iterative deepening

    // Reset the explored nodes in the previous iteration
    state.explored_nodes = 0;

    // What the root falls back to when the table no longer holds its entry,
    // which is what makes the "first move searched is the previous iteration's
    // best" sentence below true by construction rather than by luck. Carried
    // from the last iteration that *completed*: an aborted one's best move is
    // the partial answer this is protecting against. 0 before the first
    // completed iteration, which is the root's ordering as it always was.
    // 2026-09-04_adversarial-F03, S210.
    state.root_move_hint = previous_best_move;

    // Cap this iteration at whatever is left of the overall budget, so the
    // limit is honoured inside the search instead of only being noticed after
    // an iteration has already blown past it.
    if (conf.nodes != 0) {
      if (result.total_node_explored >= conf.nodes) { break; }
      state.node_limit = conf.nodes - result.total_node_explored;
    }

    // Aspiration windows. The previous iteration already answered "what is
    // this position worth", and the answer rarely moves much in one ply, so
    // the root is searched in a band around it instead of from -inf to +inf. A
    // narrower window at the root is a narrower window at every node below it,
    // and alpha-beta cuts off sooner the narrower the window is.
    //
    // The bet loses when the score does move. A score outside the band is only
    // a bound - the search proved "at most alpha" or "at least beta" and
    // nothing more - so the iteration is repeated with the failing side pushed
    // out. Only the failing side: a fail-low says nothing about beta, and
    // widening both would give back the cut-offs the other half is still
    // earning.
    //
    // Widening multiplies the band by AspirationWidenPct, and past
    // ASPIRATION_MAX_DELTA it stops and goes to the full window in one move. At
    // the shipping defaults a failure moves its bound 21, 42, 84, 168 and then
    // 336 past the returned score and the sixth goes to the full window, so the
    // worst case is seven searches at one depth whichever way each failure
    // goes, and each is rarer than the last.
    //
    // A mate score ends the schedule immediately. The band is centipawns wide
    // and a mate score is tens of thousands away, so widening towards it would
    // pay several full searches to arrive where one gets to now.
    //
    // One thing more since S115, in aspiration_after_fail(): a fail-low pulls
    // beta toward alpha by AspirationFailLowPull quarters of the window before
    // alpha is pushed down. The failed search proved the root worth no more
    // than alpha, so the top of the band has no reason to stay where it was.
    // Every re-search still runs at the iteration's own depth. S115 also built
    // the published companion, a ply off the re-search for each consecutive
    // root fail-high, and it did not ship: it settled iterations with
    // shallower trees and three of the fast suite's mate guards read their
    // mates one to three iterations late (DEC-245).
    //
    // What this costs on the mate cases, which is the reason S074 put them in
    // this step's gate: every node below the root inherits these bounds, and
    // DEC-060 measured that a pruning rule's mate exposure is a property of
    // the bound the parent passes down rather than of the static score. A mate
    // appearing mid-iteration is a guaranteed fail-high here - that is what
    // the re-search is for - and the fail-high path is what
    // tests/test_engine.cpp holds the three fast-suite mate positions against.
    aspiration_window_t window = {-SEARCH_SCORE_INF, SEARCH_SCORE_INF,
                                  ASPIRATION_DELTA};

    if (aspiration_ready && current_depth >= ASPIRATION_MIN_DEPTH) {
      window.alpha = aspiration_score - window.delta;
      window.beta = aspiration_score + window.delta;
    }

    search_t search_result =
        aspiration_root_search(current_depth, window, &state);

    while (
        !state.aborted &&
        (window.alpha > -SEARCH_SCORE_INF || window.beta < SEARCH_SCORE_INF) &&
        (search_result.score <= window.alpha ||
         search_result.score >= window.beta)) {
      ++last_aspiration_failures;

      window = aspiration_after_fail(window, search_result.score,
                                     search_result.mate_found);

      search_result = aspiration_root_search(current_depth, window, &state);
    }

    // Timed from the start of the whole search, not of this iteration: it is
    // the number a GUI divides the node count below by. S037.
    const auto elapsed =
        std::chrono::steady_clock::now() - beguine_of_the_search;

    result.total_node_explored += search_result.explored_nodes;

    // An aborted iteration is still worth to evaluate. The root replaces its
    // move only when that move beats every move searched before it at this
    // depth, and the first move it searches is the previous iteration's best
    // so a non-empty PV means the partial iteration knows something the
    // completed one did not. Its *score* is meaningless, which is why nothing
    // is reported for it.
    //
    // **That second clause is now enforced rather than asserted in prose.**
    // Nothing orders the root except the table: score_move() puts the tt_move
    // first and the root reads it from tt_get_entry(), with no root move list
    // behind it. tt_store_entry() gives way to a store of another position in
    // the root's cluster when the root's entry is the one worth least there,
    // and the generation is per `go` rather than per iteration, so a node of
    // this iteration whose key indexes the root's cluster can evict the
    // root's entry (one entry a slot until S119, when any unreduced ply-1 node
    // landing on it did) -- and an aspiration re-search then probes a miss,
    // orders by captures, killers and history, and can publish the first move
    // to beat `previous score - delta` before the previous best has been
    // searched at this depth. An abort at that moment played it.
    // state.root_move_hint carries the last completed iteration's best move
    // into the root and is used exactly where the table has nothing, so the
    // sentence above is true whether the entry survived or not.
    // 2026-09-04_adversarial-F03, S210.
    const bool has_result = search_result.pv.length > 0;

    if (has_result) {
      result.best_move = search_result.best_move;
      result.uci_best_move = {MOVE_FROM(search_result.best_move),
                              MOVE_TO(search_result.best_move),
                              MOVE_PROMOTED(search_result.best_move)};

      result.is_ponder_move = false;
      if (search_result.pv.length > 1) {
        result.is_ponder_move = true;
        result.ponder_move = {MOVE_FROM(search_result.pv.table[1]),
                              MOVE_TO(search_result.pv.table[1]),
                              MOVE_PROMOTED(search_result.pv.table[1])};
      }

      result.pv = search_result.pv;
    }

    if (!state.aborted) {
      last_score = search_result.mate_found
                       ? ("mate " + STR(search_result.mate_in))
                       : ("cp " + STR(search_result.score));
      last_score_is_mate = search_result.mate_found;
      last_mate_in = search_result.mate_in;
      last_complete_depth = current_depth;

      // The loop above only exits without an abort once the score is inside
      // the window, so this is a score and not a bound. A mate score is not a
      // centre to build a centipawn-wide band around, so it disarms the next
      // iteration's window rather than being used as one.
      aspiration_score = search_result.score;
      aspiration_ready = !search_result.mate_found;

      // The time manager reads the iteration that just finished. An aborted
      // one supplies nothing: its score is a bound at best and the loop is
      // about to break on it anyway.
      if (search_result.best_move != 0 &&
          search_result.best_move == previous_best_move) {
        ++best_move_stability;
      } else {
        best_move_stability = 0;
      }

      previous_best_move = search_result.best_move;

      const int score_drop =
          previous_score_ready
              ? std::max(0, previous_score - search_result.score)
              : 0;

      previous_score = search_result.score;
      previous_score_ready = true;

      const int scale = conf.scale_time ? search_time_scale_percent(
                                              best_move_stability, score_drop)
                                        : 100;

      // THE THIRD SCALER, S132, AND THE ONE PLACE ALL THREE MEET. The share of
      // this search's root nodes that went under the move it is about to play:
      // near 100 % the choice was never in doubt and the next iteration is
      // worth little, spread out and the position is unclear and worth more.
      //
      // The denominator is every root move's nodes since this `go` began --
      // buckets live in search_state_t and accumulate across iterations and
      // across aspiration re-searches -- and not this iteration's alone, which
      // is the reading the published record settled on. It excludes the root's
      // own node by construction (src/data_structures.hpp root_nodes_total),
      // so max(1, ...) is the divide-by-zero guard for a root that searched
      // nothing rather than a correction. A root with no legal move at all
      // reads 0 % and is granted time it has nothing to spend on; its
      // iterations are one node each and it is not worth a branch.
      const uint64_t root_nodes = root_nodes_total(&state);
      const uint64_t best_nodes =
          root_nodes_of(&state, search_result.best_move);

      last_bestmove_node_percent = static_cast<int>(
          (100 * best_nodes) / std::max<uint64_t>(1, root_nodes));
      last_root_nodes_total = root_nodes;

      // Gated on depth for the reason TM_NODE_MIN_DEPTH exists: a shallow
      // iteration's distribution is noise. Gated on scale_time for the reason
      // the whole block is -- a time the GUI named with `go movetime` is never
      // moved by anything the search thinks.
      const int node_factor =
          (conf.scale_time && current_depth >= TM_NODE_MIN_DEPTH)
              ? search_time_node_factor_percent(last_bestmove_node_percent)
              : 100;

      // **The floor belongs to the product and not to either factor.** A
      // stability discount already at the floor times a node factor at a
      // fraction near 100 % craters it -- 30 % of 30 % is 9 % of the
      // allocation, which is a search that stops after its second iteration --
      // and each factor on its own is inside its own bounds while the product
      // is not. search_time_scale_percent() floors its own answer as well;
      // that is the identity here and is kept so the pure function stays
      // meaningful on its own.
      const int combined_scale =
          std::max((scale * node_factor) / 100, TM_SCALE_MIN_PERCENT);

      soft_limit_ms = (soft_base_ms * combined_scale) / 100;

      // The hard limit is the ceiling on both. Scaling may bring the soft
      // limit up to it and never past it, which is what keeps every promise
      // compute_search_time_budget() made about the clock.
      if (hard_limit_ms > 0) {
        soft_limit_ms = std::min(soft_limit_ms, hard_limit_ms);
      }

      last_best_move_stability = best_move_stability;
      last_score_drop_cp = score_drop;
      last_time_scale_percent = scale;
      last_node_factor_percent = node_factor;
      last_soft_scale_percent = combined_scale;
      last_soft_limit_ms = soft_limit_ms;
    }

    // Reported whenever there is a line to report, aborted iteration included.
    // An aborted iteration that produced a PV supplies the move that will be
    // played, so staying silent about it leaves the GUI holding a principal
    // variation from the previous depth and a bestmove that does not start it.
    // The score and depth of an unfinished iteration mean nothing - its window
    // never closed - so the last completed ones are repeated instead, and the
    // line printed is the one that will actually be played.
    // [nodes] is the whole search's count, which is how the protocol is read
    // everywhere and what makes it non-decreasing between depths. It used to be
    // this iteration's, so a GUI watched the count fall and
    // tools/search_bench.py - which keeps the last info line and is how INV-6
    // is discharged - compared only the final iteration. The per-iteration
    // figure is the difference between two successive lines, so printing it as
    // well would add nothing. S037.
    // An aborted iteration supplies the line that will be played while the
    // score stays the last completed one's, so the two can describe different
    // trees. That costs nothing while the score is centipawns and everything
    // while it is a mate: the pair then claims a distance the line does not
    // reach, which is the third of the three ways S170 measured a mate line
    // going short. The line is completed against the score it is about to be
    // printed beside, by the same all-or-nothing rule the search itself used
    // (DEC-122), so a pair that cannot be made consistent stays visibly short
    // rather than being papered over. S170.
    //
    // Where that walk refuses, the pair is not left short if it need not be.
    // The last completed iteration's line reaches the same mate -- it was
    // completed against this very score -- and when it starts with the move
    // about to be played it is a line of the same choice that the engine can
    // stand behind. It replaces the aborted one, ponder move included, so
    // `bestmove`, `ponder` and the printed line still agree. The move played
    // and every node are unchanged; only the line printed beside it is.
    // S202's phase 1 found this on F_mate6_inherited_no_line at its own cell:
    // the aborted depth-8 line was a 13-ply mate printed beside the depth-7
    // `mate 6`, which no walk can complete to 11 plies. DEC-251.
    //
    // A walk that does not refuse has not thereby completed the line. The walk
    // extends a short line only to a checkmate and leaves one already as long
    // as the mate needs as it is, so an aborted line that runs to a *longer*
    // mate, or past the distance without one, came out of it unchanged and was
    // printed: S294's cell, a 9-ply line beside the completed `mate 4`,
    // checkmate only at ply 9, `ponder` its second move
    // (adocs/data/S294_aborted_long_line.txt). Such a line is wrong rather than
    // short, so it takes the same fallback, and where there is none -- the
    // aborted iteration chose another move, which is the move played and does
    // not change, or the completed line does not reach its own mate -- it is
    // cut below the claimed distance: left short, the failure DEC-122 allows,
    // never wrong. Cut to one ply under the distance, the longest line that
    // claims no mate, so it reads as the short line DEC-122 already leaves
    // where the walk refuses a line of another move.
    // The move played is never cut, so beside `mate 1` the line keeps it. The
    // last completed line is held to the same test before it stands in.
    // `ponder` is the second move of whatever is printed. Reporting only, no
    // node moves (INV-6). S295, DEC-317.
    if (state.aborted && has_result && last_score_is_mate) {
      complete_mate_pv(&game, &state, &result.pv, last_mate_in);

      choose_aborted_mate_line(&game, &result.pv, &last_complete_pv,
                               last_mate_in);

      result.is_ponder_move = result.pv.length > 1;
      if (result.is_ponder_move) {
        result.ponder_move = {MOVE_FROM(result.pv.table[1]),
                              MOVE_TO(result.pv.table[1]),
                              MOVE_PROMOTED(result.pv.table[1])};
      }
    }

    if (!state.aborted && has_result) { last_complete_pv = result.pv; }

    if (has_result || !state.aborted) {
      const auto elapsed_ms =
          std::chrono::duration_cast<std::chrono::milliseconds>(elapsed);
      const int64_t elapsed_us =
          std::chrono::duration_cast<std::chrono::microseconds>(elapsed)
              .count();

      // Floored at a microsecond so the first iteration of a trivial position
      // cannot divide by zero. A real iteration never lands under it.
      const uint64_t nps =
          (result.total_node_explored * 1000000ULL) /
          ((elapsed_us > 0) ? static_cast<uint64_t>(elapsed_us) : 1ULL);

      // `hashfull` is the table's, read after the iteration: permille of it
      // this `go` has written (tt_hashfull()). Reporting only. S119.
      uci_reply("info score " + last_score + " time " +
                STR(elapsed_ms.count()) + " depth " + STR(last_complete_depth) +
                " nodes " + STR(result.total_node_explored) + " nps " +
                STR(nps) + " hashfull " + STR(tt_hashfull(state.tt)) + " pv " +
                pv_to_string(&result.pv));
    }

    if (state.aborted) { break; }

    if (stop_search_signal) { break; }
    if (conf.nodes != 0 && result.total_node_explored >= conf.nodes) { break; }

    if (conf.search_time_ms > 0) {
      const double elapsed_ms =
          std::chrono::duration<double, std::milli>(
              std::chrono::steady_clock::now() - beguine_of_the_search)
              .count();

      if (elapsed_ms >= static_cast<double>(soft_limit_ms)) { break; }
    }
  }

  // UCI.txt: "infinite -- search until the stop command. Do not exit the search
  // without being told so in this mode!" The depth loop above ends on its own
  // at MAX_DEPTH, and on a root whose tree collapses -- insufficient material,
  // a stalemate, a checkmate -- it gets there in under a millisecond: 126
  // iterations, 1134 nodes, `bestmove f1e3` a full second before the `stop` the
  // GUI was going to send. The GUI then has an answer it did not ask for and a
  // `stop` for a search that no longer exists. Command_go clears every finite
  // limit for this mode; this is what holds the search open once they are gone.
  //
  // A poll and not a condition variable: stop_search_signal is raised from a
  // timer thread, from `stop`, and from every stop_and_join_search() caller,
  // and a millisecond of latency on a command that has been waiting for the
  // user is not worth a second synchronisation object on the search path.
  // 2026-09-04_adversarial-F01, 2026-09-10_adversarial-F19, S210.
  while (conf.infinite && !stop_search_signal) {
    std::this_thread::sleep_for(std::chrono::milliseconds(1));
  }

  // A node or time budget small enough to abort before the first root move
  // completes used to leave this at zero and report "bestmove 0000".
  if (result.best_move == 0) {
    const move_t fallback = first_legal_move();

    if (fallback != 0) {
      result.best_move = fallback;
      result.uci_best_move = {MOVE_FROM(fallback), MOVE_TO(fallback),
                              MOVE_PROMOTED(fallback)};
      result.is_ponder_move = false;

      LOG_W << "Search returned no move, answering with "
            << print_move(fallback) << END_W;
    }
  }

  return result;
}


//-################################  COMMANDS  ##############################-//
bool command_uci(std::queue<std::string>& args)
{
  LOG_I << "Command [uci]. Args: " << args << END_I;

  // S212. `id name` says which build this is: the short commit it was compiled
  // from, `-dirty` when tracked files were modified, the CHESSO_ARCH target,
  // and ` tune` in the tuning build. All three come from a header cmake
  // regenerates on every build, so a rebuild after a commit moves it with no
  // reconfigure, and the whole line is one string literal at compile time.
  //
  // It is here because the project refuses an *opponent* whose `id name`
  // disagrees with its manifest (DEC-068) and could not ask the same question
  // of itself: a PGN's engine names were the harness's assertion about what it
  // meant to build, not a property of what played, which is the class DEC-020's
  // +301 Elo belongs to. `fastchess.sh` now compares this against the sha it
  // labelled each side with. 2026-09-10 adversarial F05.
  uci_reply("id name Chesso " CHESSO_BUILD_COMMIT
            " " CHESSO_BUILD_ARCH CHESSO_BUILD_TUNE);
  uci_reply("id author MazerFaker");
  uci_reply("option name OwnBook type check default false");
  uci_reply("option name Book File type string default " BOOK_FILE_EMBEDDED);
  uci_reply("option name Best Book Move type check default false");
  uci_reply("option name Hash type spin default " + STR(TT_DEFAULT_MB) +
            " min " + STR(TT_MIN_MB) + " max " + STR(TT_MAX_MB));
  uci_reply("option name Threads type spin default 1 min 1 max 1");

#ifdef CHESSO_TUNE
  // Tune build only. The release binary's surface is the three lines above and
  // S073 does not move it. tests/test_uci_surface.cpp holds both shapes.
  for (size_t i = 0; i < search_param_count(); ++i) {
    const search_param_t& param = search_param_info(i);

    uci_reply("option name " + std::string(param.name) + " type spin default " +
              STR(param.default_value) + " min " + STR(param.min_value) +
              " max " + STR(param.max_value));
  }
#endif

  uci_reply("uciok");

  return true;
}


bool command_debug(std::queue<std::string>& args)
{
  LOG_I << "Command [debug]. Args: " << args << END_I;

  if (args.size() == 0) { return false; }

  while (!args.empty()) {
    const std::string token = args.front();
    args.pop();

    if (token == "on") {
      LOG_I << "Debug mode ON" << END_I;
      is_debug = true;
    } else if (token == "off") {
      LOG_I << "Debug mode OFF" << END_I;
      is_debug = false;
    }
  }

  return true;
}


bool command_isready(std::queue<std::string>& args)
{
  LOG_I << "Command [is_ready]. Args: " << args << END_I;

  uci_reply("readyok");

  return true;
}


bool command_setoption(std::queue<std::string>& args)
{
  LOG_I << "Command [setoption]. Args: " << args << END_I;
  if (args.size() == 0) { return false; }

  std::string option_name;
  std::string option_value;

  while (!args.empty()) {
    const std::string token = args.front();
    args.pop();

    if (token == "name") {
      // Read the full option name (can contain spaces)
      while (!args.empty() && args.front() != "value") {
        option_name += args.front() + " ";
        args.pop();
      }
      option_name = trim_whitespace(option_name);
    }

    if (!args.empty() && args.front() == "value") {
      args.pop();  // remove "value"

      // A value runs to the end of the line and a path may hold a space. Each
      // run of white space between its tokens reads back as one space.
      while (!args.empty()) {
        if (!option_value.empty()) { option_value += " "; }

        option_value += args.front();
        args.pop();
      }
    }
  }

  // The protocol's case rule, S209 and 2026-09-10_adversarial-F12. `==` was
  // compared here, so `hash` and `ownbook` -- both of them legal UCI -- came
  // back unknown and `True` was ignored for a check option, and the release
  // build printed nothing about either: a harness that wrote `hash` measured
  // the default and never learned, the failure class DEC-093 and S137 exist
  // for.
  //
  // Folded once, before every comparison below, and `option_name` itself is
  // left as it arrived so a refusal quotes back what was sent. A *value* is
  // folded only where the option is a check: `Book File` is a path, a search
  // parameter is a number, and neither of those is case-insensitive.
  const std::string folded_name = fold_case(option_name);
  const std::string folded_value = fold_case(option_value);

  // Handle specific options
  if (folded_name == "ownbook" && folded_value == "true") {
    opening_book_enabled = true;
    LOG_I << "OwnBook ON" << END_I;
  }

  if (folded_name == "ownbook" && folded_value == "false") {
    opening_book_enabled = false;
    LOG_I << "OwnBook OFF" << END_I;
  }

  if (folded_name == "best book move" && folded_value == "true") {
    opening_book_best_move = true;
    LOG_I << "Best Book Move ON" << END_I;
  }

  if (folded_name == "best book move" && folded_value == "false") {
    opening_book_best_move = false;
    LOG_I << "Best Book Move OFF" << END_I;
  }

  if (folded_name == "book file") {
    // Reloading under a live search would free the bytes that search is
    // probing, for the same reason resizing the hash would.
    stop_and_join_search();

    opening_book_file = option_value;
    try_load_opening_book();

    // A new book is a new set of lines, so a game that walked out of the old
    // one is not out of this one.
    still_in_opening = true;
  }

  if (folded_name == "hash") {
    // The whole token has to be consumed, and the refusal has to be audible.
    // std::stoll() was here and it stops at the first character it cannot use:
    // `0x40` bought 1 MB (0, clamped to the minimum) and `64abc` bought 64,
    // each of them silently, while the `abc` it did throw on was reported
    // through LOG_W, which is `if (false)` under NDEBUG. DEC-088 pins the
    // harness's hash deliberately and a typo that buys 1 MB measures an engine
    // nobody configured. This is the from_chars form the search parameters
    // below have used since S137, on the channel that is legal UCI in every
    // build state. S209, 2026-09-10_adversarial-F13.
    long long megabytes = 0;
    const char* const last = option_value.data() + option_value.size();
    const std::from_chars_result parsed =
        std::from_chars(option_value.data(), last, megabytes);

    if (parsed.ec == std::errc::result_out_of_range) {
      // A well-formed integer that no long long can hold is out of range, not
      // malformed, whichever end it ran off -- the distinction stoll()'s single
      // catch could not make.
      uci_reply("info string refused [Hash] " + option_value +
                ", out of range");
    } else if (parsed.ec != std::errc() || parsed.ptr != last) {
      uci_reply("info string refused [Hash] " + option_value +
                ", not an integer");
    } else {
      // A whole integer outside the range is still clamped rather than
      // refused: what `Hash` clamps to is not what this changes.
      //
      // Reallocating under a live search would free the table it is probing.
      stop_and_join_search();

      const size_t asked = static_cast<size_t>(
          std::clamp<long long>(megabytes, TT_MIN_MB, TT_MAX_MB));
      const size_t granted = tt_resize(&tt, asked);
      const std::string refused = "info string refused [Hash] " + option_value +
                                  ", " + STR(asked) +
                                  " MB could not be allocated. ";

      if (granted == 0) {
        uci_reply(refused + "Playing without a transposition table");
      } else if (granted < asked) {
        uci_reply(refused + "Using " + STR(granted) + " MB");
      }
    }
  }

  if (folded_name == "threads" && option_value != "1") {
    LOG_W << "Only one search thread is supported, ignoring Threads="
          << option_value << END_W;
  }

#ifdef CHESSO_TUNE
  // Tune build only, S073. A value outside a parameter's declared range is
  // refused rather than clamped, because a tuner that asked for something
  // impossible should hear about it.
  //
  // S137 is what makes it hear. The refusal used to go to LOG_W, which is
  // `if (false) std::clog` under NDEBUG, and `build-tune` is a Release build --
  // so both ways a tuner can be wrong, an impossible value and a misspelled
  // name, were indistinguishable from success and a run could spend a night
  // against a compiled default. One `info string` per refusal, on the channel
  // that is legal UCI in every build state. DEC-093.
  bool is_search_param = false;

  for (size_t i = 0; i < search_param_count(); ++i) {
    // Folded on both sides: a parameter's name is an option name like any
    // other, so `rfpmargin` is `RfpMargin` and not an unknown option. S209.
    if (folded_name != fold_case(search_param_info(i).name)) { continue; }

    is_search_param = true;

    const search_param_t& param = search_param_info(i);
    const std::string range =
        "[" + STR(param.min_value) + ", " + STR(param.max_value) + "]";

    // Changing a parameter under a live search would move the ground that
    // search is standing on, for the same reason resizing the hash would.
    stop_and_join_search();

    // The canonical spelling from the table, never the folded one: the setter
    // compares the name it is given against the same table.
    const char* const canonical_name = param.name;

    // The whole token has to be consumed. std::stoi() was here and it stops at
    // the first character it cannot use without complaining, so `0x50` set 0,
    // `120.9` set 120 and `12x` set 12, each of them silently -- the same
    // failure this step exists to remove, one layer down. Found reviewing
    // S137's own diff.
    int value = 0;
    const char* const last = option_value.data() + option_value.size();
    const std::from_chars_result parsed =
        std::from_chars(option_value.data(), last, value);

    if (parsed.ec == std::errc::result_out_of_range) {
      // A well-formed integer that no int can hold is out of range, not
      // malformed, whichever end it ran off.
      uci_reply("info string refused [" + option_name + "] value " +
                option_value + ", outside " + range);
    } else if (parsed.ec != std::errc() || parsed.ptr != last) {
      uci_reply("info string refused [" + option_name + "] value " +
                option_value + ", not an integer, range " + range);
    } else if (!search_param_set(canonical_name, value)) {
      // The raw token rather than the parsed value, so the line quotes back
      // exactly what was sent.
      uci_reply("info string refused [" + option_name + "] value " +
                option_value + ", outside " + range);
    }

    break;
  }

  // The other half: a name nothing above recognised. Kept as its own list
  // rather than derived, because the five options that are not parameters are
  // an if-chain with nothing to enumerate -- tests/test_uci_surface.cpp drives
  // every name the `uci` reply advertises through here and fails if one of them
  // comes back unknown.
  if (!is_search_param && folded_name != "ownbook" &&
      folded_name != "book file" && folded_name != "best book move" &&
      folded_name != "hash" && folded_name != "threads") {
    uci_reply("info string refused [" + option_name + "], unknown option");
  }
#endif

  return true;
}


bool command_register(std::queue<std::string>& args)
{
  LOG_I << "Command [register]. Args: " << args << END_I;
  if (args.size() == 0) { return false; }
  return true;
}


// Everything `ucinewgame` clears. `bench` calls it between positions so each
// one is searched cold: `set_position` never clears the table since S271
// (DEC-264), and it never clears the proven mate line, which outlives a search
// by design (S170). S189. The pawn correction table is a game's too, S099:
// what one game taught it about a structure is not carried into the next.
static void reset_for_new_game()
{
  stop_and_join_search();

#ifdef CHESSO_TUNE
  // S099's census: the game that ends here is one line of its file.
  search_pawn_key_census_flush();
#endif

  set_position(DEFAULT_POSITION);
  tt_reset(&tt);
  correction_reset(&pawn_correction);
  proven_mate_line.length = 0;
  still_in_opening = true;
}


bool command_ucinewgame(std::queue<std::string>& args)
{
  LOG_I << "Command [ucinewgame]. Args: " << args << END_I;

  reset_for_new_game();

  LOG_I << print_nice_board(&game.board) << END_I;

  return true;
}


bool command_position(std::queue<std::string>& args)
{
  LOG_I << "Command [position]. Args: " << args << END_I;

  // Refused here, before stop_and_join_search(): a bare position must leave a
  // running search alone, which the refusal after the loop would not.
  if (args.size() == 0) {
    uci_reply("info string refused [position] (none), no base given");
    return false;
  }

  stop_and_join_search();

  // S210, 2026-09-04_adversarial-F02 and 2026-09-10_adversarial-F18. The whole
  // command is atomic: anything it refuses puts the engine back on the state it
  // had before the command, moves included. set_position() already did this for
  // the board (S176) and the reason it gave holds word for word for the moves
  // half -- applying the rest of a list after a token that did not play puts
  // the engine somewhere the GUI did not send it, and every later `bestmove` is
  // judged against a board it did not compute on. The copy is about 100 KB and
  // `position` is on no search path.
  //
  // The fast check over the first half found the same command atomic for
  // `game` and for nothing else, which is why the base is committed at the
  // bottom instead of inside the loop: the three pieces of state a new base
  // then owned -- `initial_position`, the cleared table and `still_in_opening`
  // -- were written before the moves were applied and no refusal took them
  // back. Two remain since S271, which took the table off a new base.
  // Nothing but the board is touched until the command has succeeded, so there
  // is nothing to restore; `pending_base` is the base the line asked for and
  // only a whole command that played gets to install it.
  const game_t previous = game;
  std::string pending_base = initial_position;

  // One line, in the S176 shape, on the UCI channel in every build: LOG_W is
  // `if (false)` under NDEBUG, which is what made the old skip invisible in the
  // binary that ships.
  const auto refuse_moves = [&previous](const std::string& token,
                                        const std::string& why) {
    game = previous;
    uci_reply("info string refused [position moves] " + token + ", " + why);
    return false;
  };

  // A token that is no base is ignored, as UCI says, but a line that loads no
  // base is refused: its moves would land on the board the engine was on.
  // The refusal names the first such token, most likely the misspelled base.
  bool base_given = false;
  std::string first_unknown;
  std::string unbased_at = "(none)";

  // A shortcut token that loads is the line's base so far. A later token in the
  // same line replaces it, and only the last one survives to the commit.
  const auto load_base = [&pending_base, &base_given](const std::string& fen) {
    if (!load_position(fen)) { return false; }

    pending_base = fen;
    base_given = true;

    return true;
  };

  while (!args.empty()) {
    const std::string token = args.front();
    args.pop();

    // `empty` was here until S223, loading a bare board. The load boundary
    // requires one king of each colour from that step on, so the shortcut
    // named a position the engine no longer accepts. DEC-197.
    if (token == "startpos") {
      load_base(DEFAULT_POSITION);
    } else if (token == "mate2w") {
      load_base(MATE_IN_2_W_POS);
    } else if (token == "mate2b") {
      load_base(MATE_IN_2_B_POS);
    } else if (token == "3frep") {
      load_base(THREE_FOLD_REP_POS);
    } else if (token == "kiwipete") {
      load_base(KIWIPETE_POS);
    } else if (token == "killer") {
      load_base(KILLER_POS);
    } else if (token == "blocked") {
      load_base(BLOCKED_CENTRE_POS);
    } else if (token == "fine70") {
      load_base(FINE_70_POS);
    } else if (token == "fen") {
      // S176. Four to six fields. The clocks are optional in practice --
      // Stockfish, cutechess and python-chess all accept the short form -- and
      // default to `0 1`. Reading stops at `moves`, which used to be swallowed
      // as the fifth field of a four-field FEN so that the load failed and the
      // moves were never applied. Fewer than four fields is refused and, like a
      // FEN that does not load, ends the whole command with the position
      // unchanged: applying the moves that follow to the old board would put
      // the engine somewhere the GUI did not send it.
      std::vector<std::string> fields;

      while (!args.empty() && fields.size() < 6 && args.front() != "moves") {
        fields.push_back(args.front());
        args.pop();
      }

      std::string fen;

      for (const std::string& field : fields) {
        fen += field + " ";
      }

      fen = trim_whitespace(fen);

      if (fields.size() < 4) {
        game = previous;
        uci_reply("info string refused [position fen] " +
                  (fen.empty() ? std::string("(none)") : fen) +
                  ", fewer than four fields");
        return false;
      }

      if (fields.size() == 4) { fen += " 0"; }
      if (fields.size() <= 5) { fen += " 1"; }

      // The refusal, if any, has already been reported by load_position(),
      // which restores the board it was given. `previous` is the board this
      // command started from, which is the same one unless the line carried a
      // shortcut or a second position token before the FEN.
      if (!load_base(fen)) {
        game = previous;
        return false;
      }

      LOG_I << "Set fen " << fen << END_I;
    } else if (token == "moves") {
      if (!base_given) {
        unbased_at = token;
        break;
      }

      // Every token from here is a move and every one of them has to play. A
      // token that does not parse, one that is not legal on the board it
      // arrives at, one the history has no room for, and one that would take
      // the fullmove number past 65535 each end the command with the engine
      // where it started.
      while (!args.empty()) {
        const std::string move_str = args.front();
        args.pop();

        const auto parsing_result = algebraic_to_uci_move(move_str);

        if (!parsing_result.has_value()) {
          return refuse_moves(move_str, "does not parse");
        }

        // Checked before the move rather than after make_move() refuses it, and
        // against a bound that leaves the search MAX_PLY of the stack: a
        // position make_move() merely tolerates is one the search cannot push a
        // single ply from. POSITION_MAX_PLIES carries the arithmetic. S210.
        if (game.history.size >= POSITION_MAX_PLIES) {
          return refuse_moves(move_str, "the move stack is full at " +
                                            STR(POSITION_MAX_PLIES) + " plies");
        }

        // The fullmove number is 16 bits and Black's move raises it: from 65535
        // it would wrap to 0, a number load_FEN() refuses.
        if (game.board.active_color == BLACK &&
            game.board.fullmove_counter == UINT16_MAX) {
          return refuse_moves(
              move_str, "the fullmove number would pass " + STR(UINT16_MAX));
        }

        const uci_move_t move_candidate = parsing_result.value();

        unpacked_move_t move(0);
        move.from = move_candidate.from;
        move.to = move_candidate.to;
        move.promoted_to = move_candidate.promotion;

        // The stack guard above is what makes this unambiguous: make_move()'s
        // only refusal is the full stack, so a false here means the move is not
        // in this board's legal list.
        if (!try_move(&move)) {
          return refuse_moves(move_str, "not a legal move here");
        }

        LOG_I << "Applied move [" << move_str << "]" << END_I;
      }
    } else if (first_unknown.empty()) {
      first_unknown = token;
    }
  }

  // Nothing to restore: with no base loaded no move has played, and a shortcut
  // that fails to load puts the game back itself.
  if (!base_given) {
    uci_reply("info string refused [position] " +
              (first_unknown.empty() ? unbased_at + ", no base given"
                                     : first_unknown + ", not a base"));
    return false;
  }

  // The commit. Every refusal above returned before reaching it, so a command
  // that did not play in full leaves the book flag and the remembered base
  // exactly as they were. Ordering against the moves loop costs nothing:
  // try_move() reads neither.
  commit_position_base(pending_base);

  LOG_I << print_nice_board(&game.board) << END_I;

  return true;
}


// S210, and the decision S209 left to this step. The `go` numbers were read
// with std::stoll(), which stops at the first character it cannot use and
// reports nothing: `wtime 0x1000` was a clock of 0 and dropped the search onto
// the no-limit fallback, `movetime 100abc` was 100 ms, `depth 5.5` was 5, and
// the only token that said anything was one stoll() threw on -- through LOG_W,
// which is `if (false)` under NDEBUG. That is the same silent misparse S209
// removed from `Hash`, on a line that decides how much clock a move gets, so
// the whole-token rule reaches here in the same two shapes and on the same
// channel, legal UCI in every build state.
//
// `where` is the whole bracket text, `go depth` or `bench depth`, so the
// message names the command as well as the token.
//
// A refused token is not applied and the rest of the line still is: UCI says to
// ignore what cannot be used, and a `go` that answers nothing is worse than a
// `go` that answers on a default. A well-formed integer outside [min, max] is
// still clamped rather than refused, which is what it always was.
static bool pop_whole_integer(std::queue<std::string>& args,
                              const char* where,
                              long long& out)
{
  if (args.empty()) {
    LOG_W << where << " is missing its value" << END_W;
    return false;
  }

  const std::string token = args.front();
  args.pop();

  const char* const last = token.data() + token.size();
  const std::from_chars_result parsed =
      std::from_chars(token.data(), last, out);

  if (parsed.ec == std::errc::result_out_of_range) {
    uci_reply("info string refused [" + std::string(where) + "] " + token +
              ", out of range");
    return false;
  }

  if (parsed.ec != std::errc() || parsed.ptr != last) {
    uci_reply("info string refused [" + std::string(where) + "] " + token +
              ", not an integer");
    return false;
  }

  return true;
}


bool pop_int(std::queue<std::string>& args,
             const char* where,
             int& out,
             int min,
             int max)
{
  long long value = 0;

  if (!pop_whole_integer(args, where, value)) { return false; }

  out = static_cast<int>(std::clamp<long long>(value, min, max));

  return true;
}


bool pop_u64(std::queue<std::string>& args, const char* where, uint64_t& out)
{
  // Read as signed on purpose: an unsigned parse turns a negative literal into
  // an enormous budget instead of no budget.
  long long value = 0;

  if (!pop_whole_integer(args, where, value)) { return false; }

  out = static_cast<uint64_t>(std::max<long long>(value, 0));

  return true;
}


bool command_go(std::queue<std::string>& args)
{
  LOG_I << "Command [go]. Args: " << args << END_I;

  uci_search_options_t search_options = {};
  search_options.infinite = false;
  search_options.depth = MAX_DEPTH;
  search_options.nodes = 0;
  // Not seeded with a move count. No [movestogo] on the line means sudden
  // death, and compute_search_time_budget() allocates a share of the clock
  // instead of dividing by a number nobody sent. S089.
  search_options.movestogo = 0;
  search_options.winc_ms = 0;
  search_options.binc_ms = 0;
  search_options.search_time_ms = 0;
  search_options.search_soft_time_ms = 0;
  search_options.scale_time = false;

  const int int_max = std::numeric_limits<int>::max();

  // `depth` cannot be inspected for this, it is pre-seeded with MAX_DEPTH so
  // that an unconstrained search still terminates somewhere.
  bool depth_given = false;

  while (!args.empty()) {
    const std::string token = args.front();
    args.pop();

    if (token == "depth") {
      depth_given =
          pop_int(args, "go depth", search_options.depth, 1, MAX_DEPTH);
    } else if (token == "movetime") {
      pop_int(args, "go movetime", search_options.movetime_ms, 0, int_max);
    } else if (token == "nodes") {
      pop_u64(args, "go nodes", search_options.nodes);
    } else if (token == "wtime") {
      pop_int(args, "go wtime", search_options.wtime_ms, 0, int_max);
    } else if (token == "btime") {
      pop_int(args, "go btime", search_options.btime_ms, 0, int_max);
    } else if (token == "winc") {
      pop_int(args, "go winc", search_options.winc_ms, 0, int_max);
    } else if (token == "binc") {
      pop_int(args, "go binc", search_options.binc_ms, 0, int_max);
    } else if (token == "movestogo") {
      // S210, 2026-09-10_adversarial-F20. Clamped to 1 here until this step,
      // which made `movestogo 0` the tightest control a GUI can name -- 46 % of
      // the clock on one move, 4.64 s of 10 s measured, identical to
      // `movestogo 1`. 0 is what a GUI sends for sudden death and uci.hpp says
      // so at the field: it is not a stand-in for some number of moves, and
      // compute_search_time_budget() has a branch for exactly it (S089). A
      // negative count is not a control either, so it clamps to the same 0.
      pop_int(args, "go movestogo", search_options.movestogo, 0, int_max);
    } else if (token == "infinite") {
      search_options.infinite = true;
    } else if (token == "mate" || token == "searchmoves" || token == "ponder") {
      // Not supported. UCI says to ignore what we do not implement, and the
      // rest of the line still carries the time control we need.
      LOG_W << "[go " << token << "] not implemented, ignored" << END_W;
    }
  }

  stop_and_join_search();
  begin_search_session();

  // Book is searched only if the command make sense
  if (!search_options.infinite && search_options.nodes == 0) {
    const move_t book_move = search_book_move();

    if (book_move) {
      // We got book move, print and return straight away
      const uci_move_t uci_book_move = {
          MOVE_FROM(book_move), MOVE_TO(book_move), MOVE_PROMOTED(book_move)};

      const std::string best_move_str = uci_move_to_algebraic(&uci_book_move);

      // uci_reply("info score 0 depth 1 nodes 1 pv " + best_move_str);

      uci_reply("bestmove " + best_move_str);

      return true;
    }
  }

  // These three cases are mutually exclusive.
  if (search_options.infinite) {
    // UCI.txt: "infinite -- search until the stop command. Do not exit the
    // search without being told so in this mode!" Until S210 this branch
    // cleared the clock and nothing else, so every other limit on the line
    // survived and answered: `go infinite depth 1` and `go infinite nodes 1`
    // both printed `bestmove` before any `stop`, measured 2026-09-12 on the
    // Release binary (2026-09-10_adversarial-F19, re-triggered by the
    // 2026-09-12 audit, DEC-197). `movetime` and the clock tokens already
    // yielded to this branch and are cleared here too, so what holds is the
    // rule and not the order of the chain.
    //
    // Clearing the limits is half the fix. The other half is in
    // iterative_deepening_search(), which must not return when its depth loop
    // ends: MAX_DEPTH is reached in under a millisecond on a root whose tree
    // collapses. 2026-09-04_adversarial-F01.
    search_options.depth = MAX_DEPTH;
    search_options.nodes = 0;
    search_options.movetime_ms = 0;
    search_options.wtime_ms = 0;
    search_options.btime_ms = 0;
    search_options.winc_ms = 0;
    search_options.binc_ms = 0;
    search_options.search_time_ms = 0;
    search_options.search_soft_time_ms = 0;
    search_options.scale_time = false;

    LOG_I << "Infinite search. Only [stop] ends it" << END_I;

  } else if (search_options.movetime_ms > 0) {
    // The GUI named the time. Both limits are it, and nothing scales them.
    search_options.search_time_ms = search_options.movetime_ms;
    search_options.search_soft_time_ms = search_options.movetime_ms;
    stop_search_after_ms(search_options.search_time_ms);

    LOG_I << "Movetime set. Search will stop in "
          << search_options.search_time_ms << "ms" << END_I;

  } else {
    const bool is_white = (game.board.active_color == WHITE);
    const int remaining_ms =
        is_white ? search_options.wtime_ms : search_options.btime_ms;
    const int increment_ms =
        is_white ? search_options.winc_ms : search_options.binc_ms;

    if (remaining_ms > 0) {
      const search_time_budget_t budget = compute_search_time_budget(
          remaining_ms, increment_ms, search_options.movestogo);

      search_options.search_time_ms = budget.hard_ms;
      search_options.search_soft_time_ms = budget.soft_ms;
      search_options.scale_time = true;

      LOG_I << "Time budget " << budget.soft_ms << "ms soft, " << budget.hard_ms
            << "ms hard, out of " << remaining_ms << "ms remaining" << END_I;

    } else if (!depth_given && search_options.nodes == 0) {
      // Nothing bounds this search: no clock (or a clock already at zero), no
      // depth, no node budget. Answering late is bad, never answering is worse.
      search_options.search_time_ms = FALLBACK_SEARCH_TIME_MS;

      // The same soft share the clock path takes, so this path keeps the shape
      // it had before S089 split the limits: it is a safety net, not a control
      // to react to, and it is not scaled.
      search_options.search_soft_time_ms =
          (FALLBACK_SEARCH_TIME_MS * TM_SOFT_PERCENT) / 100;

      LOG_W << "[go] carries no usable limit, falling back to "
            << search_options.search_time_ms << "ms" << END_W;
    }

    if (search_options.search_time_ms > 0) {
      stop_search_after_ms(search_options.search_time_ms);
    }
  }

  // Start search in a thread
  search_thread = std::thread([search_options]() {
    stopwatch_t timer;
    const uci_search_result_t res = iterative_deepening_search(search_options);

    const std::string best_move_str = best_move_to_string(res);

    std::string ponder_move;
    if (res.is_ponder_move) {
      ponder_move = " ponder " + uci_move_to_algebraic(&res.ponder_move);
    }

    uci_reply("bestmove " + best_move_str + ponder_move);
    LOG_I << "Search time: " << timer.duration_str() << END_I;
  });

  return true;
}


bool command_stop(std::queue<std::string>& args)
{
  LOG_I << "Command [stop]. Args: " << args << END_I;

  stop_search_signal = true;

  return true;
}


bool command_ponderhit(std::queue<std::string>& args)
{
  LOG_I << "Command [ponderhit]. Args: " << args << END_I;

  // TODO

  return true;
}


bool command_quit(std::queue<std::string>& args)
{
  LOG_I << "Command [quit]. Args: " << args << END_I;

  stop_and_join_search();

  running = false;
  return true;
}


bool command_print_board(std::queue<std::string>& args)
{
  LOG_I << "Command [print_board]. Args: " << args << END_I;

  // The search thread mutates game.board as it walks the tree. Reading it from
  // here without joining is a data race that prints a board belonging to no
  // real position.
  stop_and_join_search();

  LOG_I << print_nice_board(&game.board) << END_I;

  uci_reply(print_nice_board(&game.board));

  return true;
}


bool command_fen(std::queue<std::string>& args)
{
  LOG_I << "Command [command_fen]. Args: " << args << END_I;

  // Same race as command_print_board().
  stop_and_join_search();

  LOG_I << "position fen " << generate_FEN(&game.board) << END_I;

  uci_reply(generate_FEN(&game.board));

  return true;
}


bool command_help(std::queue<std::string>& args)
{
  LOG_I << "Command [command_help]. Args: " << args << END_I;

  uci_reply("--- Help: available commands ---");
  for (const std::string& name : uci_command_names()) {
    uci_reply(name);
  }
  uci_reply("--------------------------------");

  return true;
}


bool command_test(std::queue<std::string>& args)
{
  // LOG_I << "Command [command_help]. Args: " << args << END_I;

  struct test_entry_t
  {
    std::string FEN;
    std::string title;
  };

  // The title is the position's name and nothing else. It carried an expected
  // `bestmove ... ponder ...` beside the name until S213, printed next to the
  // line the engine had just produced -- and nothing asserted the two agreed.
  // Three of the seven had gone stale without a test noticing: KIWIPETE_POS's
  // and FINE_70_POS's ponder move, and BLOCKED_CENTRE_POS's best move as well.
  // Every change that moves the tree moves these, which is most of them, so the
  // choice was to re-derive them at every such step or to stop claiming them.
  // A label nobody checks that disagrees with the output beside it is worse
  // than no label, so they are gone; what the search actually plays is printed
  // one line below, and the assertions that do have to hold live in the test
  // suite.
  // clang-format off
  std::array<test_entry_t, 7> entries = {{
      {DEFAULT_POSITION,    "DEFAULT_POSITION"},
      {KIWIPETE_POS,        "KIWIPETE_POS"},
      {KILLER_POS,          "KILLER_POS"},
      {BLOCKED_CENTRE_POS,  "BLOCKED_CENTRE_POS"},
      {FINE_70_POS,         "FINE_70_POS"},
      {MATE_IN_2_W_POS,     "MATE_IN_2_W_POS"},
      {MATE_IN_2_B_POS,     "MATE_IN_2_B_POS"}
    }};
  // clang-format on

  uint64_t total_nodes = 0;
  uci_search_options_t search_options = {};
  search_options.infinite = false;
  search_options.depth = 6;

  if (!args.empty()) {
    pop_int(args, "test depth", search_options.depth, 1, MAX_DEPTH);
  }

#ifdef NDEBUG
  std::string build_type = "Release";
#else
  std::string build_type = "Debug  ";
#endif


  uci_reply("\nTESTS START ----------------------\nDepth: " +
            STR(search_options.depth) + "\nBuild type: " + build_type +
            "\nDescription:");

  stopwatch_t total_timer;
  total_timer.stop();

  stop_and_join_search();
  begin_search_session();

  for (auto const& entry : entries) {
    uci_reply("");

    // Each entry gets the table state it had before S271. set_position()
    // cleared the table then, on a FEN differing from the remembered base, and
    // S271 took that clear off every `position` (DEC-264); without it a second
    // `test` in one process ran warm on what the first left.
    // The correction table with it, S099, so a second `test` reads the first
    // one's total on that table too.
    if (initial_position != entry.FEN) {
      tt_reset(&tt);
      correction_reset(&pawn_correction);
    }

    set_position(entry.FEN);
    uci_reply(entry.title + "\n" + generate_FEN(&game.board));

    uci_search_result_t res;

    total_timer.start();
    stopwatch_t timer;
    res = iterative_deepening_search(search_options);
    timer.stop();
    total_timer.stop();

    const std::string best_move_str = best_move_to_string(res);

    std::string ponder_move;
    if (res.is_ponder_move) {
      ponder_move = " ponder " + uci_move_to_algebraic(&res.ponder_move);
    }

    uci_reply("bestmove " + best_move_str + ponder_move);
    total_nodes += res.total_node_explored;

    if (!check_move_legality(res.best_move)) {
      uci_reply("!!! ----- Best move is ILLEGAL ----- !!!");
    }

    if (!is_pv_legal(&game, &res.pv)) {
      uci_reply("!!! ----- PV move is ILLEGAL   ----- !!!");
    }

    uci_reply("Search time: " + timer.duration_str());
  }

  uci_reply("\nTESTS END ------------------------");
  uci_reply("Total explored nodes: " + STR(total_nodes));
  uci_reply("Search time: " + total_timer.duration_str());

  return true;
}


// The node signature. One number over a fixed position set at a fixed depth,
// the form OpenBench asks a public engine for -- "a final node count, and a
// final nodes-per second count, and then exit", format `4712710 nodes 1323423
// nps" -- and the number every commit touching src/ carries in its message
// (DEC-140). `tools/gate.sh` reads it back off this binary. S189.
//
// BENCH_DEPTH is deliberately not a CHESSO_SEARCH_PARAMS row: a depth that
// setoption could move would make the signature session state. Changing it, or
// the set below, changes the signature and is itself a `Bench:` commit.
// 14 is the largest depth whose mean is at most five seconds on the i7-8700K
// workstation, the rule this step set itself. Measured 2026-09-08, idle, on
// mains, governor `performance`, `hyperfine -w 1 -r 5`: depth 9 0.208 s,
// 10 0.344, 11 0.583, 12 0.997, 13 1.754, **14 3.445 s +/- 0.028**.
constexpr int BENCH_DEPTH = 14;

// The eight positions, verified on this workstation 2026-09-08 with
// python-chess 1.11.2 (~/.venv/chess) and stockfish dev-20260810-5062aee5 at
// `go depth 20` through the safe invocation (TOOLCHAIN.md, "The chess oracle"):
//
//   position            legal  en passant  castling      promo  valid
//   midgame                46   -           -                 0  yes
//   kiwipete               48   -           e1g1, e1c1        0  yes
//   tactical               44   -           e1g1              4  yes
//   KILLER_POS             48   f5e6        -                12  yes
//   BLOCKED_CENTRE_POS     43   -           -                 0  yes
//   FINE_70_POS             3   -           -                 0  yes
//   MATE_IN_2_W_POS        29   -           -                 0  yes, #+2
//   MATE_IN_2_B_POS        29   -           -                 0  yes, #-2
//
// Eight distinct FENs, **all eight legal since 2026-09-11**; the accepts asks
// for quiescence mates, promotions, en passant and castling and every one of
// the four is present. KILLER_POS used to be knowingly illegal by FIDE piece
// count -- nine white pawns, 17 pieces -- and was kept on the grounds that
// "the engine loads it". S208 made that false: the load boundary now refuses
// more than 16 pieces of a colour, because 17 is one step from the placement
// that overran the move buffer. So the pawn on h3 is gone and the position is
// `Status.VALID` to python-chess, keeping the twelve promotions and the f5e6
// en-passant capture it was kept for; its legal move count went 42 -> 48,
// because removing that pawn opens lines rather than closing them, and the
// bench signature moved once as the price. DEC-177.
// The first three are `tools/search_bench.py`'s POSITIONS, so
// the two instruments cover the same ground; the second is the same FEN under
// the same name in both since S211 renamed the macro to it.
// clang-format off
static const std::array<std::string, 8> bench_positions = {{
    "r4rk1/1pp1qppp/p1np1n2/2b1p1B1/2B1P1b1/P1NP1N2/1PP1QPPP/R4RK1 w - - 0 10",  // midgame
    KIWIPETE_POS,                                                                // kiwipete
    "rnbq1k1r/pp1Pbppp/2p5/8/2B5/8/PPP1NnPP/RNBQK2R w KQ - 1 8",                 // tactical
    KILLER_POS,
    BLOCKED_CENTRE_POS,
    FINE_70_POS,
    MATE_IN_2_W_POS,
    MATE_IN_2_B_POS
  }};
// clang-format on


bool command_bench(std::queue<std::string>& args)
{
  LOG_I << "Command [bench]. Args: " << args << END_I;

  uci_search_options_t search_options = {};
  search_options.infinite = false;
  search_options.depth = BENCH_DEPTH;

  // `bench <depth>` is for exploring the cost curve; the signature is the bare
  // form, which is what the gate runs.
  if (!args.empty()) {
    pop_int(args, "bench depth", search_options.depth, 1, MAX_DEPTH);
  }

  uint64_t total_nodes = 0;
  std::chrono::nanoseconds total_elapsed = std::chrono::nanoseconds::zero();

  for (const std::string& fen : bench_positions) {
    // Cold table and no mate line carried in from the position before, so the
    // total does not depend on the order the set is searched in.
    reset_for_new_game();
    begin_search_session();
    set_position(fen);

    const auto started = std::chrono::steady_clock::now();
    const uci_search_result_t res = iterative_deepening_search(search_options);
    total_elapsed += std::chrono::steady_clock::now() - started;

    uci_reply("bestmove " + best_move_to_string(res));
    total_nodes += res.total_node_explored;
  }

  const int64_t elapsed_us =
      std::chrono::duration_cast<std::chrono::microseconds>(total_elapsed)
          .count();

  // Floored at a microsecond, as the info line's nps is, so a stubbed or
  // trivial run cannot divide by zero.
  const uint64_t nps =
      (total_nodes * 1000000ULL) /
      ((elapsed_us > 0) ? static_cast<uint64_t>(elapsed_us) : 1ULL);

  uci_reply(STR(total_nodes) + " nodes " + STR(nps) + " nps");

  return true;
}


bool command_clean_TT(std::queue<std::string>& args)
{
  LOG_I << "Command [command_clean_TT]. Args: " << args << END_I;

  // Every path that mutates the table calls this first, the rule stated at
  // stop_and_join_search() and the only one this command broke. Measured on
  // `013600d` under a TSan build driving `go infinite` and 40 `clean-tt`:
  // 38, 41 and 36 reports over three runs, tt_reset()'s memset against
  // tt_store_entry() and tt_get_entry() in the search thread, against 0 with
  // this line in the same build tree. memset clears low to high, so a probe
  // can match a key not yet cleared and read a zeroed score under an
  // un-zeroed type. The audit that found it reported 11 without re-running
  // the harness; the figures here are this step's own. S209, DEC-178,
  // 2026-09-10_adversarial-F11.
  stop_and_join_search();
  tt_reset(&tt);

  return true;
}


//-###########################  ENGINE ENTRY POINTS  ########################-//
// main() lives in main.cpp so that this translation unit can be linked into
// the test binaries. Everything below is what main() used to do inline.

void uci_init()
{
  LOG_I << "Engine started" << END_I;

  initialize_game_const_data(&game);

  load_FEN(DEFAULT_POSITION, &game);
  try_load_opening_book();
  seed_book_draw_from_environment();

  tt_resize(&tt, TT_DEFAULT_MB);

  // The table tt_resize() just handed back is empty, and so is this one: a
  // process that runs uci_init() more than once -- every test binary linking
  // this file -- starts each engine on a cold correction as well. S099.
  correction_reset(&pawn_correction);

  running = true;
}


void uci_shutdown()
{
  stop_and_join_search();
  tt_free(&tt);

  LOG_I << "Engine closed gracefully" << END_I;
}


bool uci_is_running()
{ return running; }


// Sorted so that the order is the dispatch table's contents and not
// unordered_map's bucket layout, which changes with the key set.
std::vector<std::string> uci_command_names()
{
  std::vector<std::string> names;
  names.reserve(commands.size());

  for (const auto& pair : commands) {
    names.push_back(pair.first);
  }

  std::sort(names.begin(), names.end());

  return names;
}


void uci_process_line(const std::string& input)
{
  std::queue<std::string> tokens = tokenize_input(input, UCI_WHITE_SPACE);

  if (tokens.size() == 0) {
    LOG_W << "No tokens in string" << END_W;
    return;
  }

  // Try to find the command
  while (!tokens.empty()) {
    const std::string current_token = tokens.front();
    tokens.pop();

    if (is_command(current_token)) {
      const bool result = commands.at(current_token)(tokens);

      // UCI requires malformed or unsupported input to be ignored.
      if (!result) {
        LOG_W << "Command [" << current_token << "] error" << END_W;
      }

      // We found and executed the command for this input. So jump to next
      return;
    }
  }
}