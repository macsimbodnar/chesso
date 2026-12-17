#pragma once
#include <optional>
#include <queue>
#include <string>
#include <vector>
#include "data_structures.hpp"

// The UCI layer lives in chesso.cpp. main() is kept in its own translation
// unit so that chesso.cpp can be linked into the test binaries without
// colliding with doctest's main.

#define MOVE_OVERHEAD_MS 50

// Used when [go] carries no limit at all, and when it carries a time control
// that has already run out. Without it the search runs to MAX_DEPTH and the
// engine never answers.
#define FALLBACK_SEARCH_TIME_MS 1000


struct uci_move_t
{
  index_t from;
  index_t to;
  promotion_t promotion;
};


struct uci_search_options_t
{
  // Modifiers
  std::vector<move_t> searchmoves;
  bool ponder = false;

  // Exclusive fixed Limit Options
  int depth = 0;
  uint64_t nodes = 0;
  int movetime_ms = 0;
  int mate_in_n_moves = 0;
  bool infinite = false;

  // Time control options
  int wtime_ms = 0;
  int btime_ms = 0;
  int winc_ms = 0;
  int binc_ms = 0;

  // 0 means the GUI sent none, which is a sudden-death control. It is not a
  // stand-in for some number of moves: there is no boundary to divide by and
  // inventing one is what S089 removed.
  int movestogo = 0;

  // The two limits for this search, in the shape S089 gave them.
  //
  // search_time_ms is the hard one. A timer is armed at it and it stops the
  // search inside an iteration; it never exceeds what the clock has.
  // search_soft_time_ms is the unscaled soft one, which decides whether to
  // begin another iteration. 0 means "same as the hard limit".
  int search_time_ms = 0;
  int search_soft_time_ms = 0;

  // Whether the soft limit may be moved by what the search finds. Set on the
  // clock path. Clear for [go movetime], where the GUI named the time and
  // scaling it would be disobeying the command, and for the no-limit fallback.
  bool scale_time = false;
};


struct uci_search_result_t
{
  uci_move_t uci_best_move;
  bool is_ponder_move = false;
  uci_move_t ponder_move;
  move_t best_move;
  uint64_t total_node_explored;
  pv_t pv;
};


//-##########################  ENGINE ENTRY POINTS  #########################-//
void uci_init();
void uci_shutdown();
bool uci_is_running();
void uci_process_line(const std::string& input);

// Every command uci_process_line() dispatches, sorted. [help] prints this and
// the surface test compares it against MANUAL.md, so a command that is added
// or renamed cannot reach a GUI undocumented. S017, DEC-024.
std::vector<std::string> uci_command_names();


//-#############################  UCI INTERNALS  ############################-//
// Exposed so the test binaries can drive them directly. Not part of any
// protocol contract, but for the white-space set the protocol defines.

// UCI.txt: "arbitrary white space between tokens is allowed". The six bytes
// std::isspace() takes in the C locale, the set trim_whitespace() strips.
inline constexpr const char* UCI_WHITE_SPACE = " \t\n\v\f\r";

std::queue<std::string> tokenize_input(std::string string,
                                       std::string delimiters);
std::string trim_whitespace(const std::string& str);

// The whole token has to be an integer, or it is refused on the UCI channel and
// the field keeps the value it had (S210, the rule S209 gave `Hash`). `where`
// is the bracket text the refusal names itself with -- `go depth`, `bench
// depth` -- so it says which command as well as which token. A whole integer
// outside [min, max] is clamped, not refused.
bool pop_int(std::queue<std::string>& args,
             const char* where,
             int& out,
             int min,
             int max);
bool pop_u64(std::queue<std::string>& args, const char* where, uint64_t& out);

std::optional<uci_move_t> algebraic_to_uci_move(const std::string& p);
std::string uci_move_to_algebraic(const uci_move_t* move);
std::string best_move_to_string(const uci_search_result_t& result);
std::string pv_to_string(const pv_t* pv);

// The two limits a clock is turned into. S089.
struct search_time_budget_t
{
  int soft_ms;  // begin another iteration only below this
  int hard_ms;  // the armed timer; never above what the clock has
};

// movestogo of 0 is a sudden-death control and is not treated as a move count.
search_time_budget_t compute_search_time_budget(int remaining_ms,
                                                int increment_ms,
                                                int movestogo);

// The percentage the soft limit is scaled by after an iteration completes.
// Pure, so the two factors can be held against their own arithmetic; what
// proves the search uses it is uci_last_time_scale_percent() below.
int search_time_scale_percent(int best_move_stability, int score_drop_cp);

// The third factor on the same soft limit, S132: what the share of the root's
// nodes the best move took is worth, the share given in percent. Pure for the
// reason the one above is pure, and 100 at TmNodeScalePct 0, which is the
// rule's off value (DEC-215). What proves the loop uses it is
// uci_last_node_factor_percent() below.
int search_time_node_factor_percent(int bestmove_node_percent);

// The root's aspiration window between two searches of one iteration, S115:
// the bounds, and what the next failure moves the failing bound by.
struct aspiration_window_t
{
  int alpha;
  int beta;
  int delta;
};

// The window iterative_deepening_search() searches the root with again after
// the root returned `score` outside `window`. Pure for the reason the two
// above are pure: a fail-low pulls beta toward alpha by AspirationFailLowPull
// quarters of the window, never while either bound is infinite, and pushes
// alpha below the score; a fail-high pushes beta above it; a mate score or a
// band past AspirationMaxDelta goes to the full window; and the band widens by
// AspirationWidenPct. What proves the loop uses it is
// uci_last_aspiration_searches() below.
aspiration_window_t aspiration_after_fail(aspiration_window_t window,
                                          int score,
                                          bool mate_found);

bool set_position(const std::string& fen);
bool check_move_legality(move_t move);
move_t first_legal_move();
move_t validate_book_move(move_t book_move);

uci_search_result_t iterative_deepening_search(
    const uci_search_options_t& conf);

// Read-only access to the UCI layer's board and table, for assertions in
// tests, plus a way to wait for a [go] to answer instead of racing it.
const game_t* uci_game();
const transposition_table_t* uci_tt();
void uci_wait_for_search();

// And the pawn correction table the UCI layer's searches learn into, S099, so
// a case can see what `ucinewgame` and uci_init() leave in it.
const pawn_correction_t* uci_pawn_correction();

// Aspiration window failures in the last iterative_deepening_search(). Test
// instrumentation, and the precondition a mate case driven through that
// function needs: without it the case cannot tell a narrow window that held
// from a window schedule that never engaged. S021.
int uci_last_aspiration_failures();

// The time manager's state after the last completed iteration of the last
// iterative_deepening_search(). Test instrumentation in the same shape and for
// the same reason: search_time_scale_percent() is pure and could be right and
// never called, so the tests need the numbers the loop actually fed it and the
// scale it actually used. S089.
int uci_last_best_move_stability();
int uci_last_score_drop_cp();

// **S089's two scalers alone**, which is what it has always been: the product
// the soft limit is actually computed from is the one below.
int uci_last_time_scale_percent();

// The node-fraction scaler's state after that same iteration, S132. Test
// instrumentation like the three above, and three numbers rather than one so
// that a case can hold the loop to the rule without recomputing the tree:
//
//   bestmove_node_percent  the share of the root's nodes the best move took,
//                          in percent. Recorded on every completed iteration,
//                          clock or no clock, because it is a property of the
//                          tree and a fixed-depth case has to be able to read
//                          it
//   node_factor_percent    what that share was worth, and 100 wherever the
//                          rule did not apply -- the depth gate, an unscaled
//                          time, the off value
//   soft_scale_percent     the three scalers multiplied and floored, which is
//                          the number soft_limit_ms was computed from
//   soft_limit_ms          the limit those three produced, after the clamp to
//                          the hard limit -- the one step of the calculation
//                          that is not a percentage, and the only way to hold
//                          the clamp to a number instead of to a stopwatch
//   root_nodes_total       the share's denominator, which the share itself
//                          cannot show: a loop that cleared the buckets
//                          between iterations reports a plausible percentage
//                          of the wrong tree
int uci_last_bestmove_node_percent();
int uci_last_node_factor_percent();
int uci_last_soft_scale_percent();
int64_t uci_last_soft_limit_ms();
uint64_t uci_last_root_nodes_total();

// Every root search the last iterative_deepening_search() made, in order, S115:
// the iteration it belongs to, which is also the depth it ran at, the window it
// ran with, and what it returned. Test instrumentation like the counters above
// -- nothing in the engine reads it -- and the only place a test can see a
// window move, since the loop prints one line per iteration and none per
// re-search.
struct aspiration_search_t
{
  int iteration;
  aspiration_window_t window;
  int score;
  bool mate_found;
  bool aborted;
  move_t best_move;
  move_t pv_move;  // the first move of its PV, 0 when it has none
  // Its PV's length as search() returned it, before the reporting layer
  // touches it: for an aborted search the line as the iteration left it, which
  // the loop may then complete, replace or cut (S295).
  size_t pv_length;
};

const std::vector<aspiration_search_t>& uci_last_aspiration_searches();

// The aborted path's line choice, S295: what iterative_deepening_search() does
// to an aborted iteration's line, after the walk, beside the last completed
// mate score `mate_in` -- `line` replaced by `last_complete`, cut, or left.
// Test instrumentation like the record above: the engine calls the function
// behind it and nothing in the engine calls this. `root` is the position both
// lines start from and is left as it was.
void uci_aborted_mate_line_probe(game_t* root,
                                 pv_t* line,
                                 const pv_t* last_complete,
                                 int mate_in);
