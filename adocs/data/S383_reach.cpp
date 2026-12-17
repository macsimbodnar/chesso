// S383: an aimed search for the largest |evaluate()| and |evaluate_cheap()| on boards load_FEN
// accepts, held against the clamp in cheap_score(). Not built by the tree; part two builds it
// against a build's engine library:
//
//   g++ -std=c++20 -O2 -march=native -Isrc adocs/data/S383_reach.cpp \
//       build/src/libchesso_engine.a -pthread -o S383_reach && ./S383_reach [restarts] [steps]
//
// Seeds, from a fixed generator: for each piece type and each colour, one king and fifteen men of
// that type against a lone king, and boards of both colours' men mixed at random. From each seed a
// hill climb on one of four objectives -- +cheap, -cheap, +evaluate, -evaluate, the side to move's
// score -- moves a man to an empty square, changes a man's type, moves a king, adds or removes a
// man or flips the side to move, and keeps the board when load_FEN accepts it and the objective
// does not fall. Prints the four extremes with their boards, then one verdict line:
// `S383-REACH max |cheap| <c> max |evaluate| <e> floor <f> holds|BINDS`, where the floor is
// INT16_MAX less LazyEvalMargin's declared top, the lowest the clamp sits; `holds` when the
// largest |cheap| is under it, so the clamp binds on none of these boards at any margin.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <random>
#include <string>
#include "bitboard.hpp"
#include "evaluation.hpp"
#include "search_params.hpp"

static game_t game;

struct placement_t
{
  std::array<char, 64> squares{};
  char side = 'w';
};

static std::string fen_of(const placement_t& b)
{
  std::string fen;
  int empty = 0;
  for (int square = 0; square < 64; ++square) {
    if (b.squares[square] == 0) {
      empty++;
    } else {
      if (empty > 0) { fen += static_cast<char>('0' + empty); }
      empty = 0;
      fen += b.squares[square];
    }
    if (square % 8 == 7) {
      if (empty > 0) { fen += static_cast<char>('0' + empty); }
      empty = 0;
      if (square != 63) { fen += '/'; }
    }
  }
  fen += ' ';
  fen += b.side;
  fen += " - - 0 1";
  return fen;
}

struct reading_t
{
  bool accepted = false;
  int cheap = 0;
  int full = 0;
};

static reading_t read(const placement_t& b)
{
  reading_t r;
  r.accepted = load_FEN(fen_of(b), &game);
  if (r.accepted) {
    r.cheap = evaluate_cheap(&game.board);
    r.full = evaluate(&game.board);
  }
  return r;
}

static int objective(const reading_t& r, int which)
{
  switch (which) {
    case 0: return r.cheap;
    case 1: return -r.cheap;
    case 2: return r.full;
    default: return -r.full;
  }
}

static bool white(char c) { return c >= 'A' && c <= 'Z'; }

static int count_men(const placement_t& b, bool of_white)
{
  int n = 0;
  for (char c : b.squares) {
    if (c != 0 && white(c) == of_white) { n++; }
  }
  return n;
}

static char piece_of(int type, bool of_white)
{
  static const char names[] = {'P', 'N', 'B', 'R', 'Q'};
  const char c = names[type];
  return of_white ? c : static_cast<char>(c + ('a' - 'A'));
}

static bool pawn_rank_ok(char c, int square)
{
  const bool back = square / 8 == 0 || square / 8 == 7;
  return !((c == 'P' || c == 'p') && back);
}

static int random_empty(const placement_t& b, std::mt19937& rng)
{
  std::uniform_int_distribution<int> sq(0, 63);
  for (int tries = 0; tries < 256; ++tries) {
    const int s = sq(rng);
    if (b.squares[s] == 0) { return s; }
  }
  return -1;
}

// One random change; returns false when it made none.
static bool mutate(placement_t* b, std::mt19937& rng)
{
  std::uniform_int_distribution<int> kind(0, 5);
  std::uniform_int_distribution<int> sq(0, 63);
  std::uniform_int_distribution<int> type(0, 4);
  const int k = kind(rng);

  if (k == 5) {
    b->side = (b->side == 'w') ? 'b' : 'w';
    return true;
  }

  int from = -1;
  for (int tries = 0; tries < 256 && from < 0; ++tries) {
    const int s = sq(rng);
    if (b->squares[s] != 0) { from = s; }
  }
  if (from < 0) { return false; }

  const char c = b->squares[from];
  const bool is_king = c == 'K' || c == 'k';

  if (k <= 1) {  // move a man or a king
    const int to = random_empty(*b, rng);
    if (to < 0 || !pawn_rank_ok(c, to)) { return false; }
    b->squares[to] = c;
    b->squares[from] = 0;
    return true;
  }
  if (k == 2) {  // change a man's type
    if (is_king) { return false; }
    const char n = piece_of(type(rng), white(c));
    if (!pawn_rank_ok(n, from)) { return false; }
    b->squares[from] = n;
    return true;
  }
  if (k == 3) {  // add a man to the side of this one
    if (count_men(*b, white(c)) >= 16) { return false; }
    const int to = random_empty(*b, rng);
    const char n = piece_of(type(rng), white(c));
    if (to < 0 || !pawn_rank_ok(n, to)) { return false; }
    b->squares[to] = n;
    return true;
  }
  if (is_king) { return false; }  // k == 4: remove a man
  b->squares[from] = 0;
  return true;
}

static placement_t seed(int index, std::mt19937& rng)
{
  placement_t b;
  std::uniform_int_distribution<int> sq(0, 63);
  std::uniform_int_distribution<int> type(0, 4);
  std::uniform_int_distribution<int> men(0, 15);

  const auto place = [&](char c) {
    for (int tries = 0; tries < 256; ++tries) {
      const int s = sq(rng);
      if (b.squares[s] == 0 && pawn_rank_ok(c, s)) {
        b.squares[s] = c;
        return;
      }
    }
  };

  place('K');
  place('k');
  const int mode = index % 12;
  if (mode < 10) {  // fifteen of one type for one colour against a lone king
    const bool of_white = mode < 5;
    for (int i = 0; i < 15; ++i) { place(piece_of(mode % 5, of_white)); }
  } else {  // both colours mixed
    const int w = men(rng);
    const int k = men(rng);
    for (int i = 0; i < w; ++i) { place(piece_of(type(rng), true)); }
    for (int i = 0; i < k; ++i) { place(piece_of(type(rng), false)); }
  }
  b.side = (index / 12) % 2 == 0 ? 'w' : 'b';
  return b;
}

int main(int argc, char** argv)
{
  const int restarts = (argc > 1) ? std::atoi(argv[1]) : 2400;
  const int steps = (argc > 2) ? std::atoi(argv[2]) : 3000;

  initialize_game_const_data(&game);
  std::mt19937 rng(383U);

  int margin_top = -1;
  for (size_t i = 0; i < search_param_count(); ++i) {
    if (std::string("LazyEvalMargin") == search_param_info(i).name) {
      margin_top = search_param_info(i).max_value;
    }
  }
  if (margin_top < 0) {
    std::puts("S383-REACH no LazyEvalMargin row");
    return 2;
  }

  int best[4] = {INT32_MIN, INT32_MIN, INT32_MIN, INT32_MIN};
  std::string best_fen[4];
  long accepted = 0;

  for (int r = 0; r < restarts; ++r) {
    const int which = r % 4;
    placement_t b = seed(r / 4, rng);
    reading_t now = read(b);
    for (int tries = 0; tries < 64 && !now.accepted; ++tries) {
      b = seed(r / 4 + 7919 * (tries + 1), rng);
      now = read(b);
    }
    if (!now.accepted) { continue; }
    accepted++;

    for (int s = 0; s < steps; ++s) {
      placement_t next = b;
      if (!mutate(&next, rng)) { continue; }
      const reading_t then = read(next);
      if (!then.accepted) { continue; }
      accepted++;
      if (objective(then, which) >= objective(now, which)) {
        b = next;
        now = then;
      }
    }

    if (objective(now, which) > best[which]) {
      best[which] = objective(now, which);
      best_fen[which] = fen_of(b);
    }
  }

  static const char* names[4] = {"max cheap", "min cheap", "max evaluate", "min evaluate"};
  for (int i = 0; i < 4; ++i) {
    const int value = (i % 2 == 0) ? best[i] : -best[i];
    std::printf("%-13s %6d  %s\n", names[i], value, best_fen[i].c_str());
  }

  const int max_cheap = std::max(best[0], best[1]);
  const int max_full = std::max(best[2], best[3]);
  const int floor = INT16_MAX - margin_top;
  std::printf("boards accepted %ld, restarts %d, steps %d, margin %d, declared top %d\n", accepted,
              restarts, steps, LAZY_EVAL_MARGIN, margin_top);
  std::printf("S383-REACH max |cheap| %d max |evaluate| %d floor %d %s\n", max_cheap, max_full, floor,
              (max_cheap < floor) ? "holds" : "BINDS");
  return (max_cheap < floor) ? 0 : 1;
}
