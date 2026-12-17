// S426: the engine's own mobility cells, man by man, for S426_phase.py's count to be held to. Not built by the tree;
// part two builds it against a build's trace library:
//
//   g++ -std=c++20 -O2 -DCHESSO_TRACE -Isrc adocs/data/S426_mobility.cpp \
//       build/src/libchesso_engine_trace.a -pthread -o S426_mobility
//   cut -f1 POSITIONS | ./S426_mobility > cells.tsv
//   python3 -I -B adocs/data/S426_phase.py --mobility-check cells.tsv
//
// Reads one FEN a line on stdin (a tab ends it) and prints `FEN<TAB>cells`, where cells is every TERM_MOBILITY entry
// evaluate() recorded, one a man, as `cell:coef` sorted and space separated: the cell is MOBILITY_OFFSET[type] +
// count (src/evaluation.hpp) and the coefficient +1 for a white man, -1 for a black one. A FEN load_FEN refuses, or a
// record that overflowed, prints `FEN<TAB>REFUSED` and the exit status is 1.
#include <algorithm>
#include <cstdio>
#include <iostream>
#include <string>
#include <utility>
#include <vector>
#include "bitboard.hpp"
#include "eval_trace.hpp"
#include "evaluation.hpp"

static game_t game;

int main()
{
  initialize_game_const_data(&game);

  static eval_trace::record_t record;
  int status = 0;
  std::string line;

  while (std::getline(std::cin, line)) {
    const std::string fen = line.substr(0, line.find('\t'));
    if (fen.empty()) { continue; }

    if (!load_FEN(fen, &game)) {
      printf("%s\tREFUSED\n", fen.c_str());
      status = 1;
      continue;
    }

    record.clear();
    eval_trace::sink = &record;
    evaluate(&game.board);
    eval_trace::sink = nullptr;

    if (record.overflow) {
      printf("%s\tREFUSED\n", fen.c_str());
      status = 1;
      continue;
    }

    std::vector<std::pair<int, int>> cells;
    for (size_t i = 0; i < record.count; ++i) {
      const eval_trace::entry_t& e = record.entries[i];
      if (e.term == eval_trace::TERM_MOBILITY) { cells.push_back({e.index, e.coef}); }
    }
    std::sort(cells.begin(), cells.end());

    printf("%s\t", fen.c_str());
    for (size_t i = 0; i < cells.size(); ++i) {
      printf("%s%d:%d", (i == 0) ? "" : " ", cells[i].first, cells[i].second);
    }
    printf("\n");
  }

  return status;
}
