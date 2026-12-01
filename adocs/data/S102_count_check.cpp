// S102's phase 1, 2026-11-11: the research pass's census as a check on the
// landed engine (DEC-351 (8)). Over a corpus, read in place, every row's
// engine counts -- the nine outpost cells and space's count and two products
// per side, outpost_space_counts(), the functions stage one calls -- against
// tests/test_walked_counts.hpp's walk, which shares no code with the engine,
// and against the trace's coefficients, White's count less Black's. Beside the
// check, the census's own column: the share of rows on which the two sides'
// counts differ, per feature, which adocs/data/S102_census.txt reads with its
// own code for the research pass (its `S083 %` column, its `differs`); the
// same figures here say the landed definitions are the ones the pass read. The
// FEN column alone is read; no label, no score, no position judged.
//
//   g++ -std=c++20 -O2 -march=native -DNDEBUG -DCHESSO_TRACE -I src -I tools
//       -I tests adocs/data/S102_count_check.cpp
//       build/src/libchesso_engine_trace.a -lpthread -o S102_count_check
//   S102_count_check <corpus.tsv> [...]
//
// One block a file; a file with any disagreement prints its first five and
// the program exits 1. The last line is S102-COUNTS-OK or S102-COUNTS-FAILED.
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <string>
#include <vector>
#include "bitboard.hpp"
#include "data_structures.hpp"
#include "evaluation.hpp"
#include "test_walked_counts.hpp"
#include "tuner_layout.hpp"
#include "tuner_trace.hpp"

namespace
{

constexpr int FEATURES =
    static_cast<int>(OUTPOST_FEATURE_COUNT) + static_cast<int>(SPACE_FEATURE_COUNT);

// The research pass's names for the same twelve (adocs/data/S102_census.txt).
const char* const feature_name[FEATURES] = {
    "Q_N4 knight rank 4", "Q_N5 knight rank 5",  "Q_N6 knight rank 6",
    "Q_N78 knight 7-8",   "Q_NX exchange",       "Q_NH hole",
    "O_N4W flank",        "Q_B bishop",          "Q_RCHS reach",
    "S_PUB space count",  "S_XO times open",     "S_XP times pieces"};

int side_count(const outpost_space_t& counts, int side, int f)
{
  return (f < OUTPOST_FEATURE_COUNT)
             ? counts.outpost[side][f]
             : counts.space[side][f - OUTPOST_FEATURE_COUNT];
}

int walk_count(const walked_counts::outpost_space_walk_t& walk, int side, int f)
{
  return (f < OUTPOST_FEATURE_COUNT)
             ? walk.outpost[side][f]
             : walk.space[side][f - OUTPOST_FEATURE_COUNT];
}

}  // namespace


int main(int argc, char** argv)
{
  if (argc < 2) {
    fprintf(stderr, "S102_count_check <corpus.tsv> [...]\n");
    return 2;
  }

  game_t game;
  initialize_game_const_data(&game);

  const tuner_trace::feature_table_t& table = tuner_trace::feature_table();
  const uint32_t outpost_base = table.base[eval_trace::TERM_OUTPOST];
  const uint32_t space_base = table.base[eval_trace::TERM_SPACE];

  bool ok = true;

  for (int a = 1; a < argc; ++a) {
    std::ifstream in(argv[a]);
    if (!in) {
      fprintf(stderr, "cannot read %s\n", argv[a]);
      return 2;
    }

    uint64_t rows = 0;
    uint64_t walk_differs = 0;
    uint64_t trace_differs = 0;
    uint64_t differs[FEATURES] = {};
    uint64_t fires[FEATURES] = {};
    std::string line;

    while (std::getline(in, line)) {
      if (line.empty()) { continue; }

      const std::string fen = line.substr(0, line.find('\t'));
      if (!load_FEN(fen, &game)) {
        fprintf(stderr, "unloadable FEN: %s\n", fen.c_str());
        return 2;
      }

      outpost_space_t engine;
      outpost_space_counts(&game.board, &engine);

      walked_counts::outpost_space_walk_t walk;
      if (!walked_counts::outpost_space_features(fen.substr(0, fen.find(' ')),
                                                 &walk)) {
        fprintf(stderr, "the walk refuses: %s\n", fen.c_str());
        return 2;
      }

      bool same = true;
      for (int side = 0; side < 2; ++side) {
        for (int f = 0; f < FEATURES; ++f) {
          same = same && side_count(engine, side, f) == walk_count(walk, side, f);
        }
      }
      if (!same) {
        if (walk_differs < 5) { printf("WALK DIFFERS: %s\n", fen.c_str()); }
        walk_differs++;
      }

      tuner_trace::row_trace_t trace;
      std::string why;
      if (!tuner_trace::trace_board(&game.board, &trace, &why)) {
        fprintf(stderr, "untraceable (%s): %s\n", why.c_str(), fen.c_str());
        return 2;
      }

      int traced[FEATURES] = {};
      for (const tuner_trace::entry_t& e : trace.entries) {
        if (e.feature >= outpost_base &&
            e.feature < outpost_base + OUTPOST_FEATURE_COUNT) {
          traced[e.feature - outpost_base] += e.coef;
        } else if (e.feature >= space_base &&
                   e.feature < space_base + SPACE_FEATURE_COUNT) {
          traced[OUTPOST_FEATURE_COUNT + (e.feature - space_base)] += e.coef;
        }
      }

      bool traced_same = true;
      for (int f = 0; f < FEATURES; ++f) {
        const int white = side_count(engine, WHITE, f);
        const int black = side_count(engine, BLACK, f);
        traced_same = traced_same && traced[f] == white - black;
        differs[f] += (white != black);
        fires[f] += (white != 0 || black != 0);
      }
      if (!traced_same) {
        if (trace_differs < 5) { printf("TRACE DIFFERS: %s\n", fen.c_str()); }
        trace_differs++;
      }

      rows++;
    }

    printf("\n%s\n", argv[a]);
    printf("rows %llu; the walk differs on %llu, the trace on %llu\n",
           static_cast<unsigned long long>(rows),
           static_cast<unsigned long long>(walk_differs),
           static_cast<unsigned long long>(trace_differs));
    printf("%-20s %10s %8s %10s %8s\n", "feature", "differs", "%", "fires", "%");
    for (int f = 0; f < FEATURES; ++f) {
      const double n = static_cast<double>(rows ? rows : 1);
      printf("%-20s %10llu %8.3f %10llu %8.3f\n", feature_name[f],
             static_cast<unsigned long long>(differs[f]),
             100.0 * static_cast<double>(differs[f]) / n,
             static_cast<unsigned long long>(fires[f]),
             100.0 * static_cast<double>(fires[f]) / n);
    }

    if (walk_differs > 0 || trace_differs > 0 || rows == 0) { ok = false; }
  }

  printf("%s\n", ok ? "S102-COUNTS-OK" : "S102-COUNTS-FAILED");
  return ok ? 0 : 1;
}
