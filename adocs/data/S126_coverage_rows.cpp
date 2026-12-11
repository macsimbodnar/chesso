// S126, DEC-393 (2). The rows tests/test_eval_positions.hpp gains so that
// every parameter of S122's king safety curve is moved by the fixture, found by
// the rule below and never by hand. Written 2026-12-05 for S126's landing, after
// its SPRT's H1 and before its first run, adocs/data/S102_coverage_rows.cpp's
// program with S121's rule over the curve's 24 parameters; it runs on the tree
// the refit lands in, and again on any later tree whose counts or constants
// move what it reads. S122's family had no coverage program: its curve sat at
// its seed, where every input has a gradient wherever the two kings' counts
// differ (DEC-344 (2)).
//
// WHAT IT ANSWERS. At S126's refit the case below reads one parameter flat on
// the fixture's 130 rows: 1163, ks_curve_eg[KSC_QUEEN_ATTACKERS] (-512 ->
// -546). Every row that counts a queen attacker has the curve's endgame x at
// or under 0, or a phase that gives the endgame half no weight, so
// max(x, 0)^2 is flat in that weight there (adocs/data/S126_goldens.txt).
//
//   tests/test_tuner_gradient.cpp "gradient() is the derivative of the error
//     it descends": every parameter from MOB_MG_BASE to PARAM_COUNT with
//     |analytic gradient| > 1e-12 over the list alone, the case's labels (the
//     curve's constant exempt at the seed alone, as the case has it);
//   tests/test_eval_trace.cpp "the positions move every term both ways": every
//     feature outside the piece-square tables non-zero both ways over
//     all_positions() (the list, each row's colour-mirror, all_test_fens()).
//
// Neither case changes. The answer is rows, S100's, DEC-316's, S121's, S123's,
// S125's, S101's, S124's and S102's precedent, and the coordinator's ruling
// (DEC-393 (2)): S121's rule, the block appended after S102's; since S126's
// landing DEC-316's pair for 1132 follows it (DEC-406).
//
// IT RE-DERIVES ITS OWN BLOCK (DEC-142). The list it starts from is the
// fixture's first BASE_ROWS = 130 rows, every row before this block, and not
// the landed list: the count is asserted against the block's marker comment in
// tests/test_eval_positions.hpp ("S126's king safety curve, added at S126's"),
// read from S126_POSITIONS_HPP (default the source tree's, under
// CHESSO_SOURCE_DIR). The block ends at the next marker, "DEC-316's pair at
// S126's refit", if that pair lands, or at the list's end. Every row of the
// landed block is held to `eligible` again, each pair as the position and its
// mirror; and the picks made from the base must be the landed block, pair for
// pair and in order, or the program exits 1.
//
// THE RULE, S121's (DEC-326 (6)) over the curve's parameters.
//   needs      a parameter of the curve, ks_curve_mg[i] or ks_curve_eg[i] for
//              the 12 inputs, is open when no row of the list has a non-zero
//              derivative of its score in it at the shipped constants. The
//              curve is max(0, x)^2 / KS_CURVE_DIVISOR per side and per half,
//              so the coefficient S121's needs read is, here, that derivative:
//              the sum over the two kings of own * 2 max(x, 0) c_i w_half /
//              KS_CURVE_DIVISOR, c_i the king's count of input i, w_half the
//              half's taper weight (phase / 24 for the middlegame half, 1 -
//              phase / 24 for the endgame one). A half whose x is at or under
//              0, an input the king does not count, or a phase that weights
//              the half 0 gives none. 24 needs, one per parameter; the
//              constant's two are not needs at the curve's seed, where the
//              case exempts them.
//   candidates all_test_fens() in that function's sorted order; then, only for
//              the needs still open, the rows of the file named by
//              S126_COVERAGE_DATA (the coordinator names S083's corpus), in
//              file order, the first 64 eligible rows per open need kept; then,
//              only for what is still open, S101's constructive fallback:
//              CONSTRUCT_DRAWS placements drawn by std::mt19937 seeded
//              20261205, its raw output, of two kings, 0 to 8 pawns a side on
//              their legal rows and 0 to 2 pieces a kind a side, White to move.
//              A candidate the list already holds, either way round, is
//              skipped. A stage stops reading once every open need has its 64,
//              since no later row could then be kept.
//   eligible   S121's, unchanged: load_FEN accepts it and its colour-mirror;
//              its phase is 1 to 23; it and its mirror each sit more than a
//              centipawn inside the lazy clamp at the shipped constants; each
//              scores within SCORE_LIMIT = 800 cp of level there; and each
//              loads with either side to move. Unlike a linear feature, a curve
//              input can close one half and not the other, since the two
//              halves' x differ; the needs are counted per half.
//   pick       greedy, stage by stage: the eligible candidate closing the most
//              open needs, the earliest on a tie, appended as the list's
//              convention has it -- the position, then its colour-mirror --
//              until no need is open. A need no candidate closes is printed
//              UNCLOSED and the program exits 1: that stops the landing for a
//              ruling, never a row made up to close it.
//   checks     over the list with the picks appended: the gradient case's
//              non-vacuity, every parameter from MOB_MG_BASE to PARAM_COUNT
//              above 1e-12 at the shipped constants with the case's cycling
//              labels and K = 1; and the trace case's, every feature outside
//              the tables non-zero both ways over the extended
//              all_positions(). Either failing exits 1. Nothing about the
//              finite-difference check enters the rule (DEC-316's separation).
//
// WHAT IT DOES NOT CHECK, AND THE LANDING DOES BY ITS OWN READING. New rows
// move what every precondition over the fixture reads: the clamp derivative's
// push and the gauge walk, the fixture clear of the clamp, the gradient case's
// worst relative error at h 0.01, AdaGrad's hold step, and the planted
// recoveries of tests/test_tuner_gradient.cpp, whose positions are the list
// both ways round and the JSON suites; adocs/data/S126_goldens.txt records each.
//
// Built from the repository root after `cmake --build build`, in one line:
//
//   g++ -O2 -std=gnu++20 -march=native -DCHESSO_TRACE -DCHESSO_SOURCE_DIR=\"$PWD\"
//       -I src -I tools -I tests -isystem tests/doctest/doctest -isystem
//       tests/third_party/nlohmann adocs/data/S126_coverage_rows.cpp
//       build/src/libchesso_engine_trace.a -lpthread
//       -o build/S126_coverage_rows
//
//   S126_COVERAGE_DATA=<corpus> build/S126_coverage_rows
//
// It prints the open needs, each pick with the needs it closes, the checks,
// and the picks as C++ lines for tests/test_eval_positions.hpp.
#ifndef CHESSO_SOURCE_DIR
#error "build with -DCHESSO_SOURCE_DIR=\"<repository root>\", as the header says"
#endif
#define DOCTEST_CONFIG_IMPLEMENT_WITH_MAIN
#include <doctest.h>
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <filesystem>
#include <functional>
#include <fstream>
#include <random>
#include <string>
#include <vector>
#include "bitboard.hpp"
#include "search_params.hpp"
#include "test_eval_positions.hpp"
#include "test_helpers.hpp"
#include "tuner_layout.hpp"
#include "tuner_trace.hpp"

namespace
{

using tuner_layout::KSC_EG_BASE;
using tuner_layout::KSC_MG_BASE;
using tuner_layout::MOB_MG_BASE;
using tuner_layout::PARAM_COUNT;
using tuner_trace::dataset_t;

constexpr size_t PER_NEED = 64;
constexpr int SCORE_LIMIT = 800;  // centipawns, White relative, either way
constexpr size_t BASE_ROWS = 130;  // the fixture before S126's block
constexpr size_t CONSTRUCT_DRAWS = 400000;
constexpr uint32_t CONSTRUCT_SEED = 20261205U;
constexpr size_t INPUTS = static_cast<size_t>(KS_CURVE_INPUTS);
const char* const BLOCK_MARKER = "S126's king safety curve, added at S126's";
// Where this block ends: the pair DEC-316's rule picks for parameter 1132 at
// S126's refit, if it lands, or the list's end.
const char* const NEXT_MARKER = "DEC-316's pair at S126's refit";

game_t game;

// What one position offers: its phase, whether it and its mirror are
// eligible, and the curve's needs its score moves.
struct offer_t
{
  std::string fen;
  std::string mirror;
  int phase = -1;
  bool eligible = false;
  std::vector<size_t> needs;  // 0..11 the middlegame inputs, 12..23 the endgame
};

// S121_coverage_rows.cpp's, as S101's has it.
std::string canonical_castling(const std::string& fen)
{
  std::vector<std::string> parts = split_string(fen);
  if (parts.size() != 6 || parts[2] == "-") { return fen; }
  std::string rights;
  for (const char c : std::string("KQkq")) {
    if (parts[2].find(c) != std::string::npos) { rights += c; }
  }
  parts[2] = rights;
  std::string out;
  for (size_t i = 0; i < parts.size(); ++i) {
    out += (i ? " " : "") + parts[i];
  }
  return out;
}

// Each king's x per half at `p`, from the trace's curve entries (group 0),
// and each king's count of each input.
struct curve_t
{
  double x[2][2] = {{0.0, 0.0}, {0.0, 0.0}};  // [side][half]
  double count[2][KS_CURVE_INPUTS] = {};      // [side][input]
};

curve_t curve_of(const tuner_trace::row_trace_t& trace, const double* p)
{
  curve_t out;
  for (const tuner_trace::side_entry_t& e : trace.side_entries) {
    if (e.group != 0) { continue; }
    out.x[e.side][0] += e.coef * p[KSC_MG_BASE + e.input];
    out.x[e.side][1] += e.coef * p[KSC_EG_BASE + e.input];
    out.count[e.side][e.input] += e.coef;
  }
  return out;
}

// The tapered mobility-plus-king-safety sum at the shipped constants, as
// tests/test_tuner_gradient.cpp's stage_two() takes it, S122's curve in it.
double stage_two(const tuner_trace::row_trace_t& trace, const double* p)
{
  const std::vector<tuner_trace::feature_t>& features =
      tuner_trace::feature_table().features;
  const double mg_weight = trace.phase / static_cast<double>(GAME_PHASE_MAX);
  const double eg_weight = 1.0 - mg_weight;
  double sum = 0.0;

  for (const tuner_trace::entry_t& e : trace.entries) {
    const tuner_trace::feature_t& f = features[e.feature];
    if (!tuner_trace::clamped_site(f.site)) { continue; }
    sum += e.coef * (p[f.mg] * mg_weight + p[f.eg] * eg_weight);
  }

  const curve_t c = curve_of(trace, p);
  for (int side = 0; side < 2; ++side) {
    const double own = (side == 0) ? -1.0 : 1.0;
    const double m = std::max(c.x[side][0], 0.0);
    const double n = std::max(c.x[side][1], 0.0);
    sum += own * (m * m * mg_weight + n * n * eg_weight) / KS_CURVE_DIVISOR;
  }

  return sum;
}

// The derivative of the row's score in each of the curve's 24 parameters at
// `p`, the rule's coefficient: d/dw of own * max(0, x)^2 w_half / divisor,
// summed over the two kings.
std::vector<double> curve_slopes(const tuner_trace::row_trace_t& trace,
                                 const double* p)
{
  const double mg_weight = trace.phase / static_cast<double>(GAME_PHASE_MAX);
  const double weight[2] = {mg_weight, 1.0 - mg_weight};
  const curve_t c = curve_of(trace, p);
  std::vector<double> out(2 * INPUTS, 0.0);

  for (size_t half = 0; half < 2; ++half) {
    for (size_t i = 0; i < INPUTS; ++i) {
      double slope = 0.0;
      for (int side = 0; side < 2; ++side) {
        const double own = (side == 0) ? -1.0 : 1.0;
        const double x = std::max(c.x[side][half], 0.0);
        slope += own * 2.0 * x * c.count[side][i] * weight[half] /
                 KS_CURVE_DIVISOR;
      }
      out[half * INPUTS + i] = slope;
    }
  }
  return out;
}

std::vector<size_t> moved_needs(const tuner_trace::row_trace_t& trace,
                                const double* p)
{
  const std::vector<double> slopes = curve_slopes(trace, p);
  std::vector<size_t> out;
  for (size_t need = 0; need < slopes.size(); ++need) {
    if (slopes[need] != 0.0) { out.push_back(need); }
  }
  return out;
}

std::string with_side_to_move(const std::string& fen, char side)
{
  std::string flipped = fen;
  flipped[fen.find(' ') + 1] = side;
  return flipped;
}

bool loads_either_side(const std::string& fen)
{
  return load_FEN(with_side_to_move(fen, 'w'), &game) &&
         load_FEN(with_side_to_move(fen, 'b'), &game);
}

bool trace_fen(const std::string& fen, tuner_trace::row_trace_t* trace)
{
  if (!load_FEN(fen, &game)) { return false; }
  std::string error;
  return tuner_trace::trace_board(&game.board, trace, &error);
}

offer_t offer_of(const std::string& fen, const double* params)
{
  offer_t out;
  out.fen = fen;
  out.mirror = canonical_castling(mirror_fen(fen));

  tuner_trace::row_trace_t trace;
  tuner_trace::row_trace_t mirrored;
  if (!trace_fen(fen, &trace) || !trace_fen(out.mirror, &mirrored)) {
    return out;
  }

  out.phase = trace.phase;
  out.needs = moved_needs(trace, params);

  out.eligible = out.phase >= 1 && out.phase <= GAME_PHASE_MAX - 1 &&
                 std::fabs(stage_two(trace, params)) < LAZY_EVAL_MARGIN - 1.0 &&
                 std::fabs(stage_two(mirrored, params)) < LAZY_EVAL_MARGIN - 1.0 &&
                 std::abs(trace.engine_white) <= SCORE_LIMIT &&
                 std::abs(mirrored.engine_white) <= SCORE_LIMIT &&
                 loads_either_side(fen) && loads_either_side(out.mirror);
  return out;
}

// The needs one offer closes among the open ones.
size_t closes(const offer_t& offer, const std::vector<uint8_t>& open)
{
  size_t n = 0;
  for (const size_t need : offer.needs) {
    n += open[need];
  }
  return n;
}

// The parameter a need is, by name and by index.
size_t need_parameter(size_t need)
{
  return (need < INPUTS) ? KSC_MG_BASE + need : KSC_EG_BASE + need - INPUTS;
}

std::string need_name(size_t need)
{
  const bool mg = need < INPUTS;
  return std::string(mg ? "ks_curve_mg[" : "ks_curve_eg[") +
         std::to_string(mg ? need : need - INPUTS) + "]";
}

// Greedy over `pool`: the offer closing the most open needs, the earliest on
// a tie, until none closes any. Appends each pick and its mirror to `rows`.
void pick(const std::vector<offer_t>& pool,
          std::vector<uint8_t>* open,
          std::vector<std::string>* rows,
          std::vector<std::string>* lines)
{
  std::vector<uint8_t> used(pool.size(), 0);

  for (;;) {
    size_t best = pool.size();
    size_t best_n = 0;
    for (size_t i = 0; i < pool.size(); ++i) {
      if (used[i]) { continue; }
      const size_t n = closes(pool[i], *open);
      if (n > best_n) {
        best_n = n;
        best = i;
      }
    }
    if (best == pool.size()) { return; }

    used[best] = 1;
    std::string closed;
    for (const size_t need : pool[best].needs) {
      if ((*open)[need]) {
        closed += " " + need_name(need);
        (*open)[need] = 0;
      }
    }

    printf("pick, phase %d, closes %zu:%s\n  %s\n", pool[best].phase, best_n,
           closed.c_str(), pool[best].fen.c_str());
    rows->push_back(pool[best].fen);
    rows->push_back(pool[best].mirror);
    lines->push_back("    // S126 coverage, closes" + closed);
    lines->push_back("    \"" + pool[best].fen + "\",");
    lines->push_back("    \"" + pool[best].mirror + "\",");
  }
}

// S121_coverage_rows.cpp's write_rows(), as it is there: the gradient case's
// fixture at phase_shift 0, labels cycling 1, 0.5, 0 and scores stepping by 41.
bool write_rows(const std::string& path, const std::vector<std::string>& fens)
{
  std::ofstream out(path);
  if (!out) { return false; }

  static const double results[3] = {1.0, 0.5, 0.0};
  int score = -280;

  for (size_t i = 0; i < fens.size(); ++i) {
    if (!load_FEN(fens[i], &game)) { return false; }
    out << fens[i] << '\t' << results[i % 3] << '\t' << score << '\t'
        << game_phase(&game.board) << '\n';
    score += 41;
    if (score > 300) { score -= 600; }
  }

  return out.good();
}

// The constructive fallback's draws, S102_coverage_rows.cpp's, in draw order:
// two kings, 0 to 8 pawns a side and 0 to 2 pieces a kind a side, squares
// chosen by the generator's raw output modulo what is left, White to move.
// Placements load_FEN refuses are dropped here; the rest are offers like any
// other and pass `eligible` or not.
std::vector<std::string> constructed_draws()
{
  std::mt19937 rng(CONSTRUCT_SEED);
  std::vector<std::string> out;

  for (size_t draw = 0; draw < CONSTRUCT_DRAWS; ++draw) {
    std::vector<int> free_squares(64);
    for (int s = 0; s < 64; ++s) {
      free_squares[static_cast<size_t>(s)] = s;
    }
    char board[64] = {};

    const auto take = [&](bool pawn) {
      for (;;) {
        const size_t i = rng() % free_squares.size();
        const int s = free_squares[i];
        if (pawn && (s / 8 == 0 || s / 8 == 7)) { continue; }
        free_squares.erase(free_squares.begin() + static_cast<long>(i));
        return s;
      }
    };

    board[take(false)] = 'K';
    board[take(false)] = 'k';
    const int white_pawns = static_cast<int>(rng() % 9);
    const int black_pawns = static_cast<int>(rng() % 9);
    for (int i = 0; i < white_pawns; ++i) {
      board[take(true)] = 'P';
    }
    for (int i = 0; i < black_pawns; ++i) {
      board[take(true)] = 'p';
    }
    for (const char piece : {'N', 'B', 'R', 'Q', 'n', 'b', 'r', 'q'}) {
      const int wanted = static_cast<int>(rng() % 3);
      for (int i = 0; i < wanted; ++i) {
        board[take(false)] = piece;
      }
    }

    std::string fen;
    for (int row = 0; row < 8; ++row) {
      int empty = 0;
      for (int file = 0; file < 8; ++file) {
        const char c = board[row * 8 + file];
        if (c == '\0') {
          empty++;
          continue;
        }
        if (empty > 0) { fen += static_cast<char>('0' + empty); }
        empty = 0;
        fen += c;
      }
      if (empty > 0) { fen += static_cast<char>('0' + empty); }
      if (row < 7) { fen += '/'; }
    }
    fen += " w - - 0 1";

    if (load_FEN(fen, &game)) { out.push_back(fen); }
  }

  return out;
}

}  // namespace


TEST_CASE("S126: the fixture rows that move every parameter of the curve")
{
  initialize_game_const_data(&game);

  std::vector<double> params(PARAM_COUNT, 0.0);
  tuner_layout::starting_params(params.data());

  const size_t needs = 2 * INPUTS;

  // The case's seed clause: at the seed the constant's two are exempt there,
  // and so are not needs here.
  const bool curve_seed =
      std::all_of(ks_curve_mg + KSC_KNIGHT_ATTACKERS,
                  ks_curve_mg + KS_CURVE_INPUTS, [](int w) { return w == 0; }) &&
      std::all_of(ks_curve_eg + KSC_KNIGHT_ATTACKERS,
                  ks_curve_eg + KS_CURVE_INPUTS, [](int w) { return w == 0; });
  printf("the curve %s its seed\n", curve_seed ? "is at" : "is off");

  // The base, asserted against the block's marker comment: the FEN lines
  // before it are BASE_ROWS, and the file's FEN lines are the list.
  const std::vector<std::string>& landed = test_eval_positions::positions;
  size_t block_end = 0;  // one past S126's block: the next marker, or the end
  {
    const char* path = std::getenv("S126_POSITIONS_HPP");
    std::ifstream header(path ? path
                              : CHESSO_SOURCE_DIR "/tests/test_eval_positions.hpp");
    REQUIRE_MESSAGE(header.good(), "tests/test_eval_positions.hpp");
    std::string line;
    size_t fens = 0;
    size_t before_marker = 0;
    bool marker = false;
    while (std::getline(header, line)) {
      if (line.find(BLOCK_MARKER) != std::string::npos) {
        REQUIRE_MESSAGE(!marker, "the block's marker twice");
        marker = true;
        before_marker = fens;
      }
      if (line.find(NEXT_MARKER) != std::string::npos) {
        REQUIRE_MESSAGE(block_end == 0, "the next rows' marker twice");
        block_end = fens;
      }
      const size_t open_quote = line.find_first_not_of(' ');
      if (open_quote != std::string::npos && line[open_quote] == '"' &&
          line.size() >= 2 && line.compare(line.size() - 2, 2, "\",") == 0) {
        fens++;
      }
    }
    if (!marker) { before_marker = fens; }
    if (block_end == 0) { block_end = fens; }
    printf("tests/test_eval_positions.hpp: %zu rows, %zu before S126's block "
           "(marker %s), the block ends at row %zu\n",
           fens, before_marker, marker ? "found" : "absent", block_end);
    REQUIRE(fens == landed.size());
    REQUIRE(before_marker == BASE_ROWS);
  }

  // Every landed row of the block held to `eligible` again, pair by pair.
  size_t ineligible = 0;
  for (size_t i = BASE_ROWS; i + 1 < block_end; i += 2) {
    const offer_t offer = offer_of(landed[i], params.data());
    if (!offer.eligible || offer.mirror != landed[i + 1]) {
      ineligible++;
      printf("INELIGIBLE landed pair %zu: %s\n", (i - BASE_ROWS) / 2 + 1,
             landed[i].c_str());
    }
  }
  REQUIRE((block_end - BASE_ROWS) % 2 == 0);
  printf("landed block: %zu pairs, %zu not eligible\n",
         (block_end - BASE_ROWS) / 2, ineligible);

  std::vector<std::string> rows(landed.begin(), landed.begin() + BASE_ROWS);
  std::vector<uint8_t> open(needs, 1);
  if (curve_seed) {
    open[KSC_CONSTANT] = 0;
    open[INPUTS + KSC_CONSTANT] = 0;
  }

  for (const std::string& fen : rows) {
    tuner_trace::row_trace_t trace;
    REQUIRE_MESSAGE(trace_fen(fen, &trace), fen);
    for (const size_t need : moved_needs(trace, params.data())) {
      open[need] = 0;
    }
  }

  const auto count_open = [&]() {
    size_t n = 0;
    for (const uint8_t o : open) {
      n += o;
    }
    return n;
  };

  printf("the list, %zu rows: %zu of %zu needs open\n", rows.size(),
         count_open(), needs);
  for (size_t need = 0; need < needs; ++need) {
    if (open[need]) {
      printf("  open %s, parameter %zu\n", need_name(need).c_str(),
             need_parameter(need));
    }
  }

  const auto known = [&](const std::string& fen, const std::string& mirror) {
    for (const std::string& row : rows) {
      if (row == fen || row == mirror) { return true; }
    }
    return false;
  };

  std::vector<std::string> lines;

  // Stage one: the JSON suites' positions.
  {
    std::vector<offer_t> pool;
    for (const std::string& fen : all_test_fens()) {
      offer_t offer = offer_of(fen, params.data());
      if (!offer.eligible || known(offer.fen, offer.mirror)) { continue; }
      if (closes(offer, open) > 0) { pool.push_back(offer); }
    }
    printf("all_test_fens(): %zu eligible candidates close an open need\n",
           pool.size());
    pick(pool, &open, &rows, &lines);
  }

  // Stages two and three: the corpus, then the constructed draws, each for
  // what the stages before it left open, the first PER_NEED eligible
  // candidates per open need kept. Each reads its source in order and stops
  // once every open need has its PER_NEED candidates, after which no later row
  // could be kept; a row is traced alone first, and its mirror and
  // eligibility read only when it holds a need still wanted. Neither changes
  // what is kept: the rule's.
  const auto from_source = [&](const std::function<bool(std::string*)>& next,
                               const char* what) {
    std::vector<size_t> kept(needs, 0);
    std::vector<offer_t> pool_here;
    size_t read = 0;
    std::string fen;

    const auto satisfied = [&]() {
      for (size_t need = 0; need < needs; ++need) {
        if (open[need] && kept[need] < PER_NEED) { return false; }
      }
      return true;
    };

    while (!satisfied() && next(&fen)) {
      read++;

      tuner_trace::row_trace_t trace;
      if (!trace_fen(fen, &trace)) { continue; }
      bool wanted = false;
      for (const size_t need : moved_needs(trace, params.data())) {
        if (open[need] && kept[need] < PER_NEED) { wanted = true; }
      }
      if (!wanted) { continue; }

      offer_t offer = offer_of(fen, params.data());
      if (!offer.eligible || closes(offer, open) == 0) { continue; }
      if (known(offer.fen, offer.mirror)) { continue; }

      for (const size_t need : offer.needs) {
        if (open[need]) { kept[need]++; }
      }
      pool_here.push_back(offer);
    }

    printf("%s: %zu read, %zu candidates kept\n", what, read,
           pool_here.size());
    pick(pool_here, &open, &rows, &lines);
  };

  const char* data = std::getenv("S126_COVERAGE_DATA");
  if (count_open() > 0 && data != nullptr) {
    std::ifstream file(data);
    REQUIRE_MESSAGE(file.good(), data);
    from_source(
        [&](std::string* out) {
          std::string line;
          if (!std::getline(file, line)) { return false; }
          *out = line.substr(0, line.find('\t'));
          return true;
        },
        data);
  }

  if (count_open() > 0) {
    const std::vector<std::string> draws = constructed_draws();
    size_t at = 0;
    from_source(
        [&](std::string* out) {
          if (at >= draws.size()) { return false; }
          *out = draws[at++];
          return true;
        },
        "the constructive fallback");
  }

  bool ok = true;
  if (count_open() > 0) {
    ok = false;
    for (size_t need = 0; need < needs; ++need) {
      if (open[need]) {
        printf("UNCLOSED %s: no eligible candidate moves it; the landing stops "
               "for a ruling\n",
               need_name(need).c_str());
      }
    }
  }

  // Check one: the gradient case's non-vacuity over the extended list, its
  // span, MOB_MG_BASE to PARAM_COUNT, the constant exempt at the seed alone.
  const std::string path =
      (std::filesystem::temp_directory_path() / "chesso_S126_coverage.tsv")
          .string();
  dataset_t fixture;
  tuner_trace::load_report_t report;
  std::string error;
  REQUIRE(write_rows(path, rows));
  REQUIRE(tuner_trace::load(path, &fixture, &report, &error, 1));
  REQUIRE(report.mismatches == 0);
  std::filesystem::remove(path);

  std::vector<uint32_t> index(fixture.size());
  std::vector<double> target(fixture.size());
  for (size_t i = 0; i < fixture.size(); ++i) {
    index[i] = static_cast<uint32_t>(i);
    target[i] = fixture.result[i];
  }
  std::vector<double> analytic;
  tuner_trace::gradient(fixture, params.data(), 1.0, index, 0, fixture.size(),
                        1, target, &analytic);

  size_t flat = 0;
  double smallest = INFINITY;
  double smallest_family = INFINITY;
  for (size_t p = MOB_MG_BASE; p < PARAM_COUNT; ++p) {
    if (curve_seed &&
        (p == KSC_MG_BASE + KSC_CONSTANT || p == KSC_EG_BASE + KSC_CONSTANT)) {
      continue;
    }
    smallest = std::min(smallest, std::fabs(analytic[p]));
    if (p >= KSC_MG_BASE && p < tuner_layout::KS_CURVE_END) {
      smallest_family = std::min(smallest_family, std::fabs(analytic[p]));
    }
    if (!(std::fabs(analytic[p]) > 1e-12)) {
      flat++;
      printf("FLAT parameter %zu: |gradient| %.3e\n", p, std::fabs(analytic[p]));
    }
  }
  printf("check gradient: %zu rows, %zu parameters at or under 1e-12, the "
         "smallest |gradient| from MOB_MG_BASE on %.3e, over the curve %.3e\n",
         fixture.size(), flat, smallest, smallest_family);
  if (flat > 0) { ok = false; }

  // Check two: the trace case's both-ways coverage over all_positions(),
  // every term but the tables.
  const tuner_trace::feature_table_t& table = tuner_trace::feature_table();
  std::vector<int> positive(table.features.size(), 0);
  std::vector<int> negative(table.features.size(), 0);
  std::vector<std::string> everything;
  for (const std::string& fen : rows) {
    everything.push_back(fen);
    everything.push_back(mirror_fen(fen));
  }
  for (const std::string& fen : all_test_fens()) {
    everything.push_back(fen);
  }
  for (const std::string& fen : everything) {
    tuner_trace::row_trace_t trace;
    REQUIRE_MESSAGE(trace_fen(fen, &trace), fen);
    for (const tuner_trace::entry_t& e : trace.entries) {
      if (e.coef > 0) { positive[e.feature]++; }
      if (e.coef < 0) { negative[e.feature]++; }
    }
  }
  size_t one_way = 0;
  for (int t = 0; t < eval_trace::TERM_COUNT; ++t) {
    if (t == eval_trace::TERM_PSQT) { continue; }
    for (uint32_t f = table.base[t]; f < table.base[t + 1]; ++f) {
      if (positive[f] == 0 || negative[f] == 0) {
        one_way++;
        printf("ONE-WAY term %d index %u: %d positive, %d negative\n", t,
               f - table.base[t], positive[f], negative[f]);
      }
    }
  }
  printf("check both ways: %zu positions, %zu features not moved both ways\n",
         everything.size(), one_way);
  if (one_way > 0) { ok = false; }

  // The picks against the landed block: the same pairs in the same order.
  const std::vector<std::string> block(landed.begin() + BASE_ROWS,
                                       landed.begin() + block_end);
  const std::vector<std::string> picks(rows.begin() + BASE_ROWS, rows.end());
  const bool reproduces = (block == picks);
  printf("reproduces the landed block: %s (%zu picked rows, %zu landed)\n",
         reproduces ? "yes, pair for pair and in order" : "NO", picks.size(),
         block.size());
  if (!block.empty() && !reproduces) { ok = false; }
  if (ineligible > 0) { ok = false; }

  printf("\n%zu rows the rule picks, for tests/test_eval_positions.hpp:\n",
         rows.size() - BASE_ROWS);
  for (const std::string& l : lines) {
    printf("%s\n", l.c_str());
  }

  CHECK(ok);
}
