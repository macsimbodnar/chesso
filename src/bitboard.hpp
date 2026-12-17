#pragma once
#include <bit>
#include <cassert>
#include <cstdint>
#include "bb_tables.hpp"
#include "data_structures.hpp"

void initialize_game_const_data(game_t* game);

// The attack tables, which are read-only once built and the same for every
// game. initialize_game_const_data() fills them on the first call and does
// nothing on later ones, so calling it per game_t is cheap.
const bb_tables_t* game_tables();

// FEN
// Loads a FEN, or returns false having written part of the board -- a caller
// that has to survive a refusal saves the game first, as src/chesso.cpp
// set_position() does (S176). `reason` is filled in with a short phrase for the
// UCI channel when the refusal is a semantic one the loader names; it is left
// untouched on success and on a syntax failure, whose caller says "does not
// load". S208.
bool load_FEN(const std::string& FEN,
              game_t* game,
              std::string* reason = nullptr);
std::string generate_FEN(const board_t* board);

// Board manipulation
piece_t get_piece(const board_t* board, index_t square);


inline int count_bits(bb_t board)
{ return std::popcount(board); }


inline index_t get_lsb_index(bb_t board)
{
  // If 64 then invalid
  return static_cast<index_t>(std::countr_zero(board));
}


// Attacks
inline bb_t get_bishop_attacks(const bb_tables_t* tables,
                               index_t index,
                               bb_t occupancy)
{
  assert(tables != nullptr);
  assert(index < 64);

  occupancy &= tables->bishop_masks[index];
  occupancy *= bishop_magic_numbers[index];
  occupancy >>= 64 - bishop_relevant_bits_count[index];
  return tables->bishop_attacks[index][occupancy];
}


inline bb_t get_rook_attacks(const bb_tables_t* tables,
                             index_t index,
                             bb_t occupancy)
{
  assert(tables != nullptr);
  assert(index < 64);

  occupancy &= tables->rook_masks[index];
  occupancy *= rook_magic_numbers[index];
  occupancy >>= 64 - rook_relevant_bits_count[index];
  return tables->rook_attacks[index][occupancy];
}


inline bb_t get_queen_attacks(const bb_tables_t* tables,
                              index_t index,
                              bb_t occupancy)
{
  return get_bishop_attacks(tables, index, occupancy) |
         get_rook_attacks(tables, index, occupancy);
}


bool is_attacked(const bb_tables_t* tables,
                 const board_t* board,
                 index_t index,
                 color_t color);

// Moves
bool is_move_legal(game_t* game, move_t move);  // NOTE: only for debug

bool move_belongs_to_side_to_move(const board_t* board, move_t move);

// Legal moves only: every move returned can be played and none is missing.
size_t generate_moves(const bb_tables_t* tables,
                      const board_t* board,
                      move_t moves[]);

// The same list, split in two. Captures carries every capture, en passant and
// every promotion; quiets carries everything else, including castling. The two
// partition generate_moves() exactly: concatenated they are the same set, and
// no move appears in both.
size_t generate_captures(const bb_tables_t* tables,
                         const board_t* board,
                         move_t moves[]);

size_t generate_quiets(const bb_tables_t* tables,
                       const board_t* board,
                       move_t moves[]);

// What constrains the side to move's move list, computed once per position so
// a caller generating more than once there -- the search's two staged calls --
// pays for it once (S020). `checkers` is every enemy piece attacking the king,
// so `checkers != 0` is exactly is_check(); `pinned` is our pieces pinned to
// it. Valid at the position it was computed on and nowhere else: Debug
// recomputes it at every generator call that receives it.
struct gen_masks_t
{
  bb_t checkers;
  bb_t pinned;
  index_t king_square;
};

bb_t side_to_move_checkers(const bb_tables_t* tables, const board_t* board);

// The pieces of `colour` pinned to its own king: standing alone between it and
// an enemy slider that would otherwise attack it. Either colour, not only the
// side to move, for S121's P3 -- a pinned piece's mobility counts only the
// squares on its pin line. The generator's own pins, in gen_masks_t, are the
// side to move's and computed where it generates.
bb_t pinned_pieces(const bb_tables_t* tables, const board_t* board, int colour);

// The pin half, for a caller that already holds the checkers -- the search
// needs them at node entry and the pins only once it generates.
gen_masks_t gen_masks_with_checkers(const bb_tables_t* tables,
                                    const board_t* board,
                                    bb_t checkers);

gen_masks_t gen_masks(const bb_tables_t* tables, const board_t* board);

bool masks_match(const bb_tables_t* tables,
                 const board_t* board,
                 const gen_masks_t* masks);

// The three generators above, from masks the caller computed at this position.
// Same lists, move for move.
size_t generate_moves(const bb_tables_t* tables,
                      const board_t* board,
                      const gen_masks_t* masks,
                      move_t moves[]);

size_t generate_captures(const bb_tables_t* tables,
                         const board_t* board,
                         const gen_masks_t* masks,
                         move_t moves[]);

size_t generate_quiets(const bb_tables_t* tables,
                       const board_t* board,
                       const gen_masks_t* masks,
                       move_t moves[]);

bool make_move(game_t* game, move_t move);
void unmake_move(game_t* game);

// The two INV-2 / INV-4 oracles: rebuild the evaluation accumulators, and
// squares[], from scratch and compare against what make_move/unmake_move
// maintained incrementally. The search calls neither, in any build -- they are
// asserted inside make_move_impl and unmake_move_impl in Debug, and called by
// tests/test_invariants.cpp in every build (S190). Both are O(64) per call and
// eval_accumulators_match() copies the board, so neither belongs on a hot path.
bool eval_accumulators_match(const board_t* board);
bool squares_match_bitboards(const board_t* board);

// The pawn key rebuilt from the two pawn bitboards: what board_t::pawn_hash
// must equal at every node (INV-2). In the header, unlike compute_full_hash(),
// because it is an oracle like the two above: asserted inside make_move_impl
// and unmake_move_impl in Debug, called by the tests in every build, and by
// load_FEN() once per load. Not for a hot path. S099.
hash_t compute_full_pawn_hash(const game_t* game);

// Pass the turn without moving, for null move pruning. Must be undone with
// unmake_null_move(), not unmake_move(): the history entry it pushes carries no
// move to reverse.
void make_null_move(game_t* game);
void unmake_null_move(game_t* game);
bool is_capturing_king(const board_t* board, move_t move);

// Utils that can be slow
move_t fix_weirdo_castling(const board_t* board, move_t move);
void fix_weirdo_castling(const board_t* board, unpacked_move_t* move);
std::string move_to_algebraic(game_t* game,
                              move_t encoded_move,
                              const move_t moves[],
                              size_t moves_size);
// The one legal move a SAN token names, or 0 when the token is not SAN or names
// no legal move or more than one; `reason` then says which.
move_t algebraic_to_move(const std::string& notation,
                         game_t* game,
                         std::string* reason = nullptr);
bool is_pv_legal(game_t* game, const pv_t* pv);

// Utils that must run fast

// How the position on the board recurs in the history behind it, relative to
// the search that is looking at it. `root_history_size` is history_t::size at
// the moment the search began -- search_state_t::root_history_size -- so the
// entry at that index is the root position and an entry above it was pushed by
// the search.
enum class repetition_kind_t : uint8_t
{
  NONE,           // no earlier occurrence inside the halfmove window
  ONCE_PRE_ROOT,  // exactly one, at or below the root: the game, not the tree
  DRAW,           // one strictly inside the tree, or two occurrences anywhere
};

repetition_kind_t classify_repetition(const history_t* history,
                                      const board_t* board,
                                      size_t root_history_size);

// True on a two-fold anywhere in the window. Until S331 that was datagen's
// draw adjudication in self-play, called the game-level contract here; since
// S331 datagen ends a game on the third occurrence (tools/datagen_rules.hpp)
// and only tests call this. A search wants classify_repetition() instead.
bool is_position_repeated(const history_t* history, const board_t* board);

// True when neither side can force mate with what is left on the board.
bool is_insufficient_material(const board_t* board);

// Static exchange evaluation: what a capture is worth in material once both
// sides have finished taking on the target square, cheapest piece first.
// Negative means the exchange loses material for the side to move.
int see(const board_t* board, move_t move);

// Whether the exchange is worth at least `threshold`, which is all any caller
// in the search actually asks. Stops as soon as the comparison is settled
// instead of resolving the sequence, so it is much cheaper than see().
bool see_ge(const board_t* board, move_t move, int threshold);

// True when a capture cannot lose material without working the exchange out:
// the victim is worth at least as much as the piece taking it. Answers most
// captures worth making without touching an attack table.
bool capture_cannot_lose(const board_t* board, move_t move);

bool is_check(const game_t* game);

// Whether `move`, legal in this position, leaves the opponent in check: what
// make_move() followed by is_check() answers, without making the move. Every
// move kind, en passant, castling and promotion included. S268.
bool move_gives_check(const board_t* board, move_t move);
