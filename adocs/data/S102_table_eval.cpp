// S102's phase 1: the pawn table read the way the search reads it, over a
// corpus. Every identity check of S102's family runs on `chesso_engine_trace`,
// which reads no table (DEC-332 (4)), so the space count's byte in the pawn
// entry (src/data_structures.hpp) is invisible to every trace tool. This
// prints `evaluate(board, table)` for every row of a corpus, one integer a
// line, through one table zeroed once, in one of two modes:
//
//   kept   the table kept across rows: every hit and every replaced slot a
//          long search could see. A pawnless row reads slot 0 as a hit only
//          until some structure has filled that slot, and from then on the
//          pawnless entry the pass wrote, so this mode is nearly blind to the
//          zero slot.
//   fresh  the row's own slot zeroed before it is read, its shelter slot with
//          it: what the first evaluation after `go` zeroes the table sees, and
//          what every evaluation of a search from a pawnless root sees, since
//          no position under it has a pawn to fill the slot. Every pawnless
//          row reads the zero slot.
//
// adocs/data/S124_engine_eval.cpp prints the pure `evaluate(board)` of the
// same library, and each mode compared with it line for line holds every hit
// to the pass it stands for. On the forced build (-DS102_FORCED, every
// outpost and space weight off zero) that is the pieces product reading the
// byte with a weight. adocs/data/S102_phase1_plants.sh runs it.
//
//   g++ -std=c++20 -O2 -march=native -DNDEBUG -I src adocs/data/S102_table_eval.cpp
//       <build>/src/libchesso_engine.a -lpthread -o table_eval
//   table_eval kept|fresh <corpus.tsv>
//
// The FEN column alone is read. Exits 1 on a FEN the engine refuses.
#include <cstdio>
#include <fstream>
#include <memory>
#include <string>
#include "bitboard.hpp"
#include "data_structures.hpp"
#include "evaluation.hpp"

int main(int argc, char** argv)
{
  const std::string mode = (argc == 3) ? argv[1] : "";
  if (mode != "kept" && mode != "fresh") {
    fprintf(stderr, "table_eval kept|fresh <corpus.tsv>\n");
    return 2;
  }

  std::ifstream in(argv[2]);
  if (!in) {
    fprintf(stderr, "cannot read %s\n", argv[2]);
    return 2;
  }

  game_t game;
  initialize_game_const_data(&game);

  // Value-initialised, as the search's table is zeroed every `go`.
  const auto table = std::make_unique<pawn_table_t>();

  std::string line;
  while (std::getline(in, line)) {
    if (line.empty()) { continue; }

    const std::string fen = line.substr(0, line.find('\t'));
    if (!load_FEN(fen, &game)) {
      fprintf(stderr, "unloadable FEN: %s\n", fen.c_str());
      return 1;
    }

    if (mode == "fresh") {
      const size_t slot = game.board.pawn_hash & (PAWN_TABLE_ENTRIES - 1);
      table->entries[slot] = pawn_entry_t{};
      table->shelter[slot] = pawn_shelter_t{};
    }

    printf("%d\n", evaluate(&game.board, table.get()));
  }

  return 0;
}
