#define DOCTEST_CONFIG_IMPLEMENT_WITH_MAIN
#include <doctest.h>
#include <algorithm>
#include <bit>
// S236: the reduction table's own formula, restated in the case that pins the
// accumulator's unit so the engine cannot supply its own expectation.
#include <cmath>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <limits>
#include <memory>  // std::make_unique, the heap-owned search_state_t
#include <sstream>
#include <string>
#include <vector>
#include "bitboard.hpp"
#include "correction_history.hpp"
#include "data_structures.hpp"
#include "evaluation.hpp"
#include "search.hpp"
#include "search_params.hpp"
#include "test_helpers.hpp"
#include "transposition_table.hpp"


static game_t game;
static transposition_table_t tt;

// S099: pawn correction tables, for the cases that attach one. Module-level,
// as the transposition table is, and two because a case may want both: the
// one the search learns into and a reference the case computes its
// expectation in.
// Every case that attaches one clears it first; nothing here is attached by
// default, so every other case searches the tree before S099.
static pawn_correction_t correction_table;
static pawn_correction_t reference_table;


// GOLDEN (DEC-142): evaluate() and evaluate_cheap() of the quiet rook position
// "4k3/8/8/8/8/8/8/3RK3 w - - 0 1", White to move, at the shipped weights. Nine
// cases in this file assert one or both, so they are named once here and a
// refit edits these two lines rather than eleven. A third line moves with them:
// the written-out 514 of "a stand pat that is itself a bound is still capped",
// which is this pair's cheap score less LAZY_EVAL_MARGIN (S192).
// Re-derive: python3 adocs/data/S192_anchors.py, case "rook on d1", which
// computes both from src/evaluation.cpp's specification rather than from the
// engine -- an anchor copied from the thing it anchors asserts nothing (S028).
// Moves legitimately on: a refit. Margin: exact.
// Property beside it: "the lazy shortcut cannot change a decision" in
// tests/test_evaluation.cpp, which holds over the whole corpus and does not
// move with a fit. S121's mobility table moved the first, 583 to 590, and not
// the second: mobility is stage two, so the cheap score and the 394 hold
// (adocs/data/S121_goldens.txt). S122's king safety family moved the first
// again, 590 to 585, and LAZY_EVAL_MARGIN 184 to 275 the third, 394 to 303;
// king safety is stage two too, so the cheap score holds
// (adocs/data/S122_goldens.txt). S124's mop-up, shipped by S369, moved both,
// 585 to 820 and 578 to 813, and the third with them, 303 to 538: Black's king
// stands alone on e8 against the rook, mop-up's domain, and mop-up is stage
// one (adocs/data/S369_goldens.txt). S126's refit moved all three, 820 to
// 777, 813 to 814, and with LAZY_EVAL_MARGIN 275 to 300 the third 538 to 514
// (adocs/data/S126_goldens.txt).
static constexpr int QUIET_ROOK_EVAL = 777;
static constexpr int QUIET_ROOK_EVAL_CHEAP = 814;


struct search_fixture_t
{
  search_fixture_t()
  {
    initialize_game_const_data(&game);

    // 4MB is plenty for the shallow searches here and keeps the binary cheap
    // to start up.
    if (tt.clusters == nullptr) { tt_resize(&tt, 4); }
    tt_reset(&tt);
  }
};


// Runs one fixed depth search from a fresh state, so every case is
// reproducible and independent of whatever ran before it.
static search_t search_fen(const std::string& fen,
                           int depth,
                           uint64_t node_limit = NODE_BUDGET_UNLIMITED)
{
  REQUIRE_MESSAGE(load_FEN(fen, &game), ("FEN: " + fen));

  static std::atomic_bool never_stop = false;
  never_stop = false;

  tt_reset(&tt);
  tt_new_search(&tt);

  search_state_t state = {};
  state.tt = &tt;
  state.stop = &never_stop;
  state.node_limit = node_limit;

  return search(depth, &game, &state);
}


// Same thing, but the caller supplies the table and decides whether to wipe it
// first. Used by the transposition table suite, which needs a cold run, a warm
// run and a run against a table that was never allocated.
static search_t search_fen_with(const std::string& fen,
                                int depth,
                                transposition_table_t* table,
                                bool reset)
{
  REQUIRE_MESSAGE(load_FEN(fen, &game), ("FEN: " + fen));

  static std::atomic_bool never_stop = false;
  never_stop = false;

  if (reset) { tt_reset(table); }
  tt_new_search(table);

  search_state_t state = {};
  state.tt = table;
  state.stop = &never_stop;

  return search(depth, &game, &state);
}


// S118, DEC-332. What the pawn table holds cannot move a search: its verifier
// is the whole input of what it stores, so a slot that holds anything else is a
// miss and only a miss. Every slot here starts out claiming a structure no
// position has, with a score no pass produces, against a table that starts
// empty; a verifier that let any of them answer moves the tree. The other half
// is that the table was read at all, or the two searches agree for nothing.
//
// Mutations: tools/mutants/S118_pawn_cache.py.
TEST_SUITE("search: pawn table")
{
  TEST_CASE_FIXTURE(
      search_fixture_t,
      "a search's tree does not depend on what its pawn table holds")
  {
    static std::atomic_bool never_stop = false;
    never_stop = false;

    REQUIRE(load_FEN(KIWIPETE_POS, &game));

    const auto run = [&](search_state_t* state) {
      tt_reset(&tt);
      tt_new_search(&tt);
      state->tt = &tt;
      state->stop = &never_stop;
      return search(7, &game, state);
    };

    auto empty = std::make_unique<search_state_t>();
    auto stale = std::make_unique<search_state_t>();

    for (pawn_entry_t& entry : stale->pawn_table.entries) {
      entry.white_pawns = ~bb_t{0};
      entry.black_pawns = ~bb_t{0};
      entry.passers = ~bb_t{0};
      entry.score = make_score(999, -999);
      entry.white_files = 0xff;
      entry.black_files = 0xff;
    }

    // Tags for the kings this position has, on scores no count produces: only
    // emptying a slot with its entry stops these from answering.
    for (pawn_shelter_t& slot : stale->pawn_table.shelter) {
      slot.king[WHITE] = e1 + 1;
      slot.king[BLACK] = e8 + 1;
      slot.score[WHITE] = make_score(999, -999);
      slot.score[BLACK] = make_score(-999, 999);
    }

    const search_t from_empty = run(empty.get());
    const search_t from_stale = run(stale.get());

    REQUIRE(from_empty.explored_nodes > 0);
    CHECK_EQ(from_stale.explored_nodes, from_empty.explored_nodes);
    CHECK_EQ(from_stale.best_move, from_empty.best_move);
    CHECK_EQ(from_stale.score, from_empty.score);

    size_t written = 0;
    for (const pawn_entry_t& entry : stale->pawn_table.entries) {
      if (entry.white_pawns != ~bb_t{0}) { written++; }
    }

    REQUIRE(written > 0);
  }

  // Each of the search's two sites reads the table, one at a time, because a
  // site that calls the pure form scores the same and nothing else notices.
  // Nothing but the root can have written the root's pawns into its slot: no
  // capture exists here at all for the first, and for the second every move
  // the root has moves a pawn, so no child reads that structure.
  TEST_CASE_FIXTURE(search_fixture_t, "a quiescence node reads the pawn table")
  {
    static std::atomic_bool never_stop = false;
    never_stop = false;

    REQUIRE(load_FEN("4k3/8/8/8/8/P7/8/4K3 w - - 0 1", &game));

    const bb_t white_pawns = game.board.bitboards[W_PAWN];
    auto state = std::make_unique<search_state_t>();
    state->tt = &tt;
    state->stop = &never_stop;

    quiescence(-SEARCH_SCORE_INF, SEARCH_SCORE_INF, 0, 0, &game, state.get());

    CHECK_EQ(state->pawn_table
                 .entries[game.board.pawn_hash & (PAWN_TABLE_ENTRIES - 1)]
                 .white_pawns,
             white_pawns);
  }

  TEST_CASE_FIXTURE(search_fixture_t, "a main search node reads the pawn table")
  {
    static std::atomic_bool never_stop = false;
    never_stop = false;

    REQUIRE(load_FEN("1r2k3/8/8/8/8/8/P7/K7 w - - 0 1", &game));

    move_t moves[MAX_MOVES];
    const size_t count = generate_moves(game_tables(), &game.board, moves);

    REQUIRE(count > 0);
    for (size_t i = 0; i < count; ++i) {
      REQUIRE_EQ(MOVE_PIECE(moves[i]), W_PAWN);
    }

    const bb_t white_pawns = game.board.bitboards[W_PAWN];
    auto state = std::make_unique<search_state_t>();
    state->tt = &tt;
    state->stop = &never_stop;

    search(1, &game, state.get());

    CHECK_EQ(state->pawn_table
                 .entries[game.board.pawn_hash & (PAWN_TABLE_ENTRIES - 1)]
                 .white_pawns,
             white_pawns);
  }
}


TEST_SUITE("search: mate detection")
{
  TEST_CASE_FIXTURE(search_fixture_t, "mate in one")
  {
    struct case_t
    {
      std::string fen;
      std::string best_move;
      int mate_in;
    };

    // mate_in follows the UCI convention: it is relative to the side to move,
    // so a mate delivered by Black while Black is on move is still positive.
    // clang-format off
    const std::vector<case_t> cases = {
      {"6k1/5ppp/8/8/8/8/8/R3K2R w KQ - 0 1",  "a1a8", 1},
      {"r3k2r/8/8/8/8/8/5PPP/6K1 b kq - 0 1",  "a8a1", 1},
      {"7k/6pp/8/8/8/8/8/R6K w - - 0 1",       "a1a8", 1},
    };
    // clang-format on

    for (const case_t& test : cases) {
      const search_t result = search_fen(test.fen, 3);

      REQUIRE_MESSAGE(result.mate_found, ("FEN: " + test.fen));
      REQUIRE_MESSAGE(result.mate_in == test.mate_in,
                      ("FEN: " + test.fen + " got mate in " +
                       std::to_string(result.mate_in)));

      REQUIRE(load_FEN(test.fen, &game));
      REQUIRE_MESSAGE(move_is_legal(&game, result.best_move),
                      ("FEN: " + test.fen));

      const std::string played = index_to_str(MOVE_FROM(result.best_move)) +
                                 index_to_str(MOVE_TO(result.best_move));
      REQUIRE_MESSAGE(played == test.best_move,
                      ("FEN: " + test.fen + " played " + played));
    }
  }

  // The distance is asserted exactly. A range would pass with the mate score
  // normalised by the wrong number of plies on its way through the
  // transposition table, which is the whole thing worth checking here.
  TEST_CASE_FIXTURE(search_fixture_t,
                    "mate in two is found at the right distance")
  {
    // Needs depth 3 at least: white move, black reply, white mate.
    for (int depth = 3; depth <= 6; ++depth) {
      const std::string title = "depth " + std::to_string(depth);

      const search_t white = search_fen(MATE_IN_2_W_POS, depth);
      REQUIRE_MESSAGE(white.mate_found, title);
      REQUIRE_MESSAGE(white.mate_in == 2, title);

      // Black to move and mating: still positive, the score is relative to the
      // side to move.
      const search_t black = search_fen(MATE_IN_2_B_POS, depth);
      REQUIRE_MESSAGE(black.mate_found, title);
      REQUIRE_MESSAGE(black.mate_in == 2, title);
    }
  }

  // The mate and the stalemate below are a matched pair: same bare material,
  // same side with no move, and the only difference is whether that side is in
  // check. Both positions have to be reachable or the pair separates nothing.
  //
  // The mate half used 7k/5Q1K/8/8/8/8/8/8 b until S067, where the *only*
  // attacker of the black king was the white king on h7 - adjacent kings, which
  // no legal game reaches, and a "check" delivered by a king rather than by a
  // checking piece. It asserted mate in zero and passed, and would have gone on
  // passing through a regression that only broke checks from real pieces.
  // 2026-08-14_test_review-F02.
  TEST_CASE_FIXTURE(search_fixture_t, "a mated side reports mate in zero")
  {
    const std::string fen = "7k/6Q1/6K1/8/8/8/8/8 b - - 0 1";

    REQUIRE(load_FEN(fen, &game));
    REQUIRE_MESSAGE(position_is_reachable(&game),
                    (fen + " is not a position a legal game can reach"));
    REQUIRE(is_check(&game));

    const search_t result = search_fen(fen, 3);

    REQUIRE(result.mate_found);
    REQUIRE_EQ(result.mate_in, 0);
    REQUIRE_EQ(result.best_move, 0);
    REQUIRE_EQ(result.pv.length, 0);
  }

  TEST_CASE_FIXTURE(search_fixture_t, "stalemate scores zero, not mate")
  {
    const std::string fen = "7k/5Q2/6K1/8/8/8/8/8 b - - 0 1";

    REQUIRE(load_FEN(fen, &game));
    REQUIRE_MESSAGE(position_is_reachable(&game),
                    (fen + " is not a position a legal game can reach"));
    REQUIRE_FALSE(is_check(&game));

    const search_t result = search_fen(fen, 3);

    REQUIRE_FALSE(result.mate_found);
    REQUIRE_EQ(result.score, 0);
    REQUIRE_EQ(result.best_move, 0);
  }

  TEST_CASE_FIXTURE(search_fixture_t, "a balanced position is not a mate")
  {
    const search_t result = search_fen(DEFAULT_POSITION, 5);

    REQUIRE_FALSE(result.mate_found);
    REQUIRE(result.best_move != 0);
  }
}


TEST_SUITE("search: invariants")
{
  // Every result invariant is checked in one pass: a search over the whole
  // JSON corpus is the expensive part, so running it once and asserting four
  // properties keeps this suite inside the "fast" label.
  TEST_CASE_FIXTURE(search_fixture_t,
                    "search results are well formed everywhere")
  {
    size_t checked = 0;

    for (const std::string& fen : all_test_fens()) {
      const search_t result = search_fen(fen, 3);

      REQUIRE(load_FEN(fen, &game));

      move_t moves[MAX_MOVES];
      const size_t legal = legal_moves(&game, moves);

      // Whatever comes back must be playable. This is the property that
      // matters most: an illegal best move forfeits the game.
      if (legal == 0) {
        // Terminal position: no move to report is the correct answer.
        REQUIRE_MESSAGE(result.best_move == 0, ("FEN: " + fen));
      } else {
        REQUIRE_MESSAGE(result.best_move != 0, ("FEN: " + fen));
        REQUIRE_MESSAGE(
            move_is_legal(&game, result.best_move),
            ("FEN: " + fen + " returned " + print_move(result.best_move)));
      }

      REQUIRE_MESSAGE(result.pv.length <= MAX_PLY, ("FEN: " + fen));

      if (result.pv.length > 0) {
        // A reported line has to be playable end to end, and it has to start
        // with the move the caller is being told to make.
        REQUIRE_MESSAGE(result.pv.table[0] == result.best_move,
                        ("FEN: " + fen));

        REQUIRE(load_FEN(fen, &game));
        REQUIRE_MESSAGE(is_pv_legal(&game, &result.pv), ("FEN: " + fen));
      }

      checked++;
    }

    REQUIRE(checked > 100);
  }

  TEST_CASE_FIXTURE(search_fixture_t,
                    "the same search twice gives the same answer")
  {
    // A fresh state and a fresh table must make the search a pure function of
    // position and depth. Anything else means state is leaking between runs.
    const std::vector<std::string> positions = {
        DEFAULT_POSITION,
        "r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq - 0 1",
        "8/2p5/3p4/KP5r/1R3p1k/8/4P1P1/8 w - - 0 1",
    };

    for (const std::string& fen : positions) {
      const search_t first = search_fen(fen, 5);
      const search_t second = search_fen(fen, 5);

      REQUIRE_MESSAGE(first.best_move == second.best_move, ("FEN: " + fen));
      REQUIRE_MESSAGE(first.score == second.score, ("FEN: " + fen));
      REQUIRE_MESSAGE(first.explored_nodes == second.explored_nodes,
                      ("FEN: " + fen));
    }
  }

  TEST_CASE_FIXTURE(search_fixture_t, "deeper search never loses the move")
  {
    for (int depth = 1; depth <= 6; ++depth) {
      const search_t result = search_fen(DEFAULT_POSITION, depth);

      REQUIRE_MESSAGE(result.best_move != 0,
                      ("depth " + std::to_string(depth)));

      REQUIRE(load_FEN(DEFAULT_POSITION, &game));
      REQUIRE(move_is_legal(&game, result.best_move));
    }
  }
}


TEST_SUITE("search: budgets")
{
  TEST_CASE_FIXTURE(search_fixture_t, "the node budget is never exceeded")
  {
    for (const uint64_t budget : {uint64_t(1), uint64_t(64), uint64_t(4096)}) {
      const search_t result = search_fen(DEFAULT_POSITION, 12, budget);

      REQUIRE_MESSAGE(result.explored_nodes <= budget,
                      ("budget " + std::to_string(budget) + " explored " +
                       std::to_string(result.explored_nodes)));
    }
  }

  // A budget this small is spent inside the first root move, so the search
  // never finishes one and has nothing to report. Reporting nothing is the
  // contract the UCI layer is built on: it substitutes first_legal_move(),
  // covered by "a one node search still answers with a legal move" in
  // test_engine. What must never happen is a non-zero move that is not
  // playable, which is what used to reach the GUI as "bestmove 0000".
  TEST_CASE_FIXTURE(search_fixture_t,
                    "an aborted search reports no move at all")
  {
    for (const uint64_t budget :
         {uint64_t(1), uint64_t(2), uint64_t(8), uint64_t(64), uint64_t(512),
          uint64_t(4096)}) {
      const search_t result = search_fen(DEFAULT_POSITION, 12, budget);
      const std::string title = "budget " + std::to_string(budget);

      REQUIRE_MESSAGE(result.explored_nodes <= budget, title);
      REQUIRE_MESSAGE(result.best_move == 0, title);
      REQUIRE_MESSAGE(result.pv.length == 0, title);
    }
  }

  // The other side of the same contract, and what keeps the assertion above
  // from being satisfied by a search that never answers anything.
  TEST_CASE_FIXTURE(search_fixture_t, "a budget large enough to finish answers")
  {
    // Depth 2 from the start position costs a few hundred nodes, so this
    // budget cannot be what stops it.
    const search_t result = search_fen(DEFAULT_POSITION, 2, 1000000);

    REQUIRE(result.best_move != 0);
    REQUIRE(result.pv.length > 0);
    REQUIRE_EQ(result.pv.table[0], result.best_move);

    REQUIRE(load_FEN(DEFAULT_POSITION, &game));
    REQUIRE(move_is_legal(&game, result.best_move));
  }

  TEST_CASE_FIXTURE(search_fixture_t, "the stop flag ends the search")
  {
    REQUIRE(load_FEN(DEFAULT_POSITION, &game));

    std::atomic_bool stop = true;

    tt_reset(&tt);

    search_state_t state = {};
    state.tt = &tt;
    state.stop = &stop;

    // Already set on entry, so this must come back rather than run to depth 30.
    const search_t result = search(30, &game, &state);

    REQUIRE(state.aborted);
    REQUIRE(result.explored_nodes < 100000);
  }

  // S279's position: White's e4 pawn and two loose black pawns to take, so
  // quiescence at the root generates those two captures and no other move.
  static const char* const QS_CUTOFF_FEN =
      "4k3/8/8/3p1p2/4P3/8/8/4K3 w - - 0 1";
  static const index_t QS_CUTOFF_VICTIMS[] = {d5, f5};

  // What each child's entry claims, from the side to move there. Any number
  // the child's own search does not produce, which both cases check.
  static constexpr int QS_CUTOFF_STORED = -150;

  // An empty table but for an exact quiescence entry on each child of the
  // root, which makes each child a table cutoff. Leaves the root on the board.
  static void prepare_qs_cutoff_table()
  {
    tt_reset(&tt);
    tt_new_search(&tt);

    for (const index_t victim : QS_CUTOFF_VICTIMS) {
      REQUIRE(load_FEN(QS_CUTOFF_FEN, &game));
      REQUIRE(play_move(&game, e4, victim));
      tt_store_entry(&tt, &game.board, TT_DEPTH_QS, QS_CUTOFF_STORED,
                     TT_PV_NODE, 0);
    }

    REQUIRE(load_FEN(QS_CUTOFF_FEN, &game));
  }

  // Heap-owned and fresh per search: the struct is 1.4 MiB (S222), and a case
  // holding several on its own frame comes close to the 8 MiB stack.
  static std::unique_ptr<search_state_t> budget_state(uint64_t node_limit)
  {
    static std::atomic_bool never_stop = false;
    never_stop = false;

    auto state = std::make_unique<search_state_t>();
    state->tt = &tt;
    state->stop = &never_stop;
    state->node_limit = node_limit;
    return state;
  }

  // S279. Quiescence counted its node and then probed the table, and a hit
  // returned before check_limits() ran, so the node that spent the budget
  // could be a table cutoff that nothing stopped on: the search went on to
  // the next node, or the next several. Found by S261 as `go nodes N`
  // reporting N + 1 on 30 of 1028 budgets, up to N + 3.
  //
  // The smallest tree that shows it, with the table prepared by hand so the
  // precondition is established here rather than assumed: a root with two
  // captures and no entry of its own, and an exact entry on each child. A
  // budget of two is spent on the first child, which is a table cutoff, and
  // the second child is the node past the budget. Red before the fix: budget
  // 2 explored 3, and the search never aborted.
  //
  // Mutation: tools/mutants/S279_qs_node_budget.py NB01, the check moved back
  // below the probe, which is the tree before S279.
  //
  //   search: budgets
  //    a table cutoff that spends the node budget stops the search
  //   REQUIRE( bounded->explored_nodes <= 2 )
  //   values: REQUIRE( 3 <= 2 )
  TEST_CASE_FIXTURE(
      search_fixture_t,
      "a table cutoff that spends the node budget stops the search")
  {
    REQUIRE(load_FEN(QS_CUTOFF_FEN, &game));
    REQUIRE(position_is_reachable(&game));

    // Precondition: each child, at the ply the root reaches it from, is a
    // table cutoff -- one node, and the stored number rather than its own.
    for (const index_t victim : QS_CUTOFF_VICTIMS) {
      const std::string title = "child " + std::to_string(victim);

      tt_reset(&tt);
      REQUIRE(load_FEN(QS_CUTOFF_FEN, &game));
      REQUIRE(play_move(&game, e4, victim));
      const auto cold = budget_state(NODE_BUDGET_UNLIMITED);
      REQUIRE_MESSAGE(quiescence(-SEARCH_SCORE_INF, SEARCH_SCORE_INF, 1, 1,
                                 &game, cold.get()) != QS_CUTOFF_STORED,
                      title);

      prepare_qs_cutoff_table();
      REQUIRE(play_move(&game, e4, victim));
      const auto warm = budget_state(NODE_BUDGET_UNLIMITED);
      REQUIRE_MESSAGE(quiescence(-SEARCH_SCORE_INF, SEARCH_SCORE_INF, 1, 1,
                                 &game, warm.get()) == QS_CUTOFF_STORED,
                      title);
      REQUIRE_MESSAGE(warm->explored_nodes == 1, title);
    }

    // Precondition: unbounded, the root reaches both children and reads both
    // from the table, so a budget of two is spent before the search is over.
    prepare_qs_cutoff_table();
    const auto whole = budget_state(NODE_BUDGET_UNLIMITED);
    REQUIRE_EQ(quiescence(-SEARCH_SCORE_INF, SEARCH_SCORE_INF, 0, 0, &game,
                          whole.get()),
               -QS_CUTOFF_STORED);
    REQUIRE_FALSE(whole->aborted);
    REQUIRE_EQ(whole->explored_nodes, 3);

    prepare_qs_cutoff_table();
    const auto bounded = budget_state(2);
    quiescence(-SEARCH_SCORE_INF, SEARCH_SCORE_INF, 0, 0, &game, bounded.get());

    REQUIRE_MESSAGE(
        bounded->explored_nodes <= 2,
        ("budget 2 explored " + std::to_string(bounded->explored_nodes)));
    REQUIRE(bounded->aborted);
  }

  // The same contract through search(), at every budget a tree can spend.
  // With a check after every count, a search its budget stops ends on exactly
  // that node, whichever kind of node it is.
  //
  // First the tree of the case above at depth 1, where the precondition is
  // asserted: the root scores the stored number, which only a quiescence table
  // cutoff can hand it -- each child's depth-0 node asks the table for depth
  // 0, which a TT_DEPTH_QS entry does not answer, and hands the position to
  // quiescence -- and the sweep is exhaustive over the tree's node numbers,
  // so one budget lands on that cutoff. Then startpos at depth 2, a tree no
  // hand prepared, swept as a supplement that claims no cutoff inside it: red
  // before S279 at 21 of its 302 budgets, the first at 100 explored 101.
  //
  // Mutation: tools/mutants/S279_qs_node_budget.py NB01, as above.
  TEST_CASE_FIXTURE(search_fixture_t, "every node budget stops on its own node")
  {
    // Precondition: from an empty table the root scores something else.
    tt_reset(&tt);
    tt_new_search(&tt);
    REQUIRE(load_FEN(QS_CUTOFF_FEN, &game));
    const auto cold = budget_state(NODE_BUDGET_UNLIMITED);
    REQUIRE(search(1, &game, cold.get()).score != -QS_CUTOFF_STORED);

    // Precondition: on the prepared table it scores the stored number.
    prepare_qs_cutoff_table();
    const auto whole = budget_state(NODE_BUDGET_UNLIMITED);
    const search_t prepared = search(1, &game, whole.get());
    REQUIRE_EQ(prepared.score, -QS_CUTOFF_STORED);
    REQUIRE_FALSE(whole->aborted);

    for (uint64_t budget = 1; budget <= prepared.explored_nodes; ++budget) {
      prepare_qs_cutoff_table();
      const auto state = budget_state(budget);
      const search_t result = search(1, &game, state.get());

      REQUIRE_MESSAGE(result.explored_nodes == budget,
                      ("prepared tree, budget " + std::to_string(budget) +
                       " explored " + std::to_string(result.explored_nodes)));
    }

    const search_t natural = search_fen(DEFAULT_POSITION, 2);

    for (uint64_t budget = 1; budget <= natural.explored_nodes; ++budget) {
      const search_t result = search_fen(DEFAULT_POSITION, 2, budget);

      REQUIRE_MESSAGE(result.explored_nodes == budget,
                      ("startpos, budget " + std::to_string(budget) +
                       " explored " + std::to_string(result.explored_nodes)));
    }
  }
}


TEST_SUITE("search: tactics")
{
  // Positions where one move is objectively best and the reason is material,
  // which is all this evaluation understands. Every other test in this file
  // checks that the search is well formed; these check that it is any good.
  TEST_CASE_FIXTURE(search_fixture_t, "the winning move is found")
  {
    struct case_t
    {
      std::string fen;
      index_t from;
      index_t to;
      promotion_t promotion;
      std::string title;
    };

    // clang-format off
    const std::vector<case_t> cases = {
      {"4k3/8/8/3q4/8/8/8/3RK3 w - - 0 1",       d1, d5, TO_NONE,  "take the hanging queen"},
      {"4k3/8/q7/1N6/8/8/8/4K3 w - - 0 1",       b5, c7, TO_NONE,  "fork the king and the queen"},
      {"4k3/8/8/8/8/8/4r3/4K1R1 w - - 0 1",      e1, e2, TO_NONE,  "the king takes the loose rook"},
      // The white king stands on e4 in the open on purpose. The position this
      // case used to hold, 2k5/8/8/8/8/8/1q6/K1R5 w, had **one legal move** --
      // and was not a legal position either: stockfish refused the FEN with
      // "Unsupported position. King can be captured" and python-chess reported
      // OPPOSITE_CHECK. It passed for the same reason any engine would.
      //
      // Here the king has somewhere to run, so taking the queen is chosen
      // rather than forced: python-chess reports 3 legal moves and stockfish at
      // depth 20 MultiPV 3 gives e4e3 mate 20, e4d5 mate -12, e4f5 mate -11.
      // The rook on h1 is why: the same position without it is e4e3 cp 0 by the
      // same measurement.
      {"4k3/8/8/8/4K3/4q3/8/7R w - - 0 1",       e4, e3, TO_NONE,  "the king takes the loose queen"},
      // The black king stands on d8 rather than e8 on purpose. With the king on
      // e8 the queen is pinned to it by the rook on e2 and cannot leave the
      // file, so every white move wins it and the position has no unique
      // answer - it passed only because captures happen to be ordered first.
      // On d8 the queen is free to run, so Rxe7 has to be played at once.
      {"3k4/4q3/8/8/8/8/4R3/4KR2 w - - 0 1",     e2, e7, TO_NONE,  "the doubled rooks win the queen"},
      // The kings are parked out of the way on purpose. With them on e1 and e8
      // the black king walks back and wins the pawn again, so the position is
      // drawn whatever White plays and the case is not about a free pawn at
      // all - it passed only because captures are ordered first.
      {"k7/8/8/3p4/4P3/8/8/6K1 w - - 0 1",       e4, d5, TO_NONE,  "take the free pawn"},
      // The black king stands on c7 on purpose. The position this case used to
      // hold, with the black king on h7 and nothing else near, has four moves
      // that all mate in ten by Stockfish at depth 20 -- a8=Q, Kd2, Ke2 and Kf2
      // -- so it asserted a preference among equals and passed only because the
      // promotion happened to be ordered first. S028's tuned tables order them
      // differently and it failed. On c7 the black king is close enough that
      // dawdling throws the win away: a8=Q is mate in 14, a8=R is +387, a8=B is
      // +10 and Ke2 is 0.
      {"8/P1k5/8/8/8/8/8/4K3 w - - 0 1",         a7, a8, TO_QUEEN, "promote to a queen"},
      {"6k1/5ppp/8/8/8/8/8/R5K1 w - - 0 1",      a1, a8, TO_NONE,  "mate on the back rank"},
      {"r5k1/8/8/8/8/8/5PPP/6K1 b - - 0 1",      a8, a1, TO_NONE,  "mate on the back rank, black"},
    };
    // clang-format on

    for (const case_t& test : cases) {
      // Preconditions, asserted before any search runs. A case whose position
      // is unreachable is not about the search, and a case with one legal move
      // is passed by any engine that returns a legal move at all - which is
      // what "the king takes the loose queen" did on
      // 2k5/8/8/8/8/8/1q6/K1R5 w - - 0 1 until S067. The class is what is
      // closed here; the one instance was the symptom.
      // 2026-08-14_test_review-F01.
      REQUIRE_MESSAGE(load_FEN(test.fen, &game), test.title);

      REQUIRE_MESSAGE(position_is_reachable(&game),
                      (test.title + ": " + test.fen +
                       " is not a position a legal game can reach"));

      move_t precondition_moves[MAX_MOVES];
      const size_t choices = legal_moves(&game, precondition_moves);

      REQUIRE_MESSAGE(
          choices > 1,
          (test.title + ": " + test.fen + " has " + std::to_string(choices) +
           " legal move(s); a forced move asserts nothing about "
           "which move the search prefers"));

      // Stable across depths, so a change of search depth cannot quietly turn
      // a solved position into an unsolved one.
      for (int depth = 4; depth <= 6; ++depth) {
        const search_t result = search_fen(test.fen, depth);

        const std::string title = test.title + " at depth " +
                                  std::to_string(depth) + ", played " +
                                  print_move(result.best_move);

        REQUIRE_MESSAGE(MOVE_FROM(result.best_move) == test.from, title);
        REQUIRE_MESSAGE(MOVE_TO(result.best_move) == test.to, title);
        REQUIRE_MESSAGE(MOVE_PROMOTED(result.best_move) == test.promotion,
                        title);
      }
    }
  }
}


TEST_SUITE("search: move ordering state")
{
  // How many cells of the one-ply continuation table hold something. S222's
  // sentinels are all of the form "nothing was written anywhere", which a
  // check on one cell cannot say: the failure being guarded against is a write
  // to the *wrong* cell, so the whole table has to be read.
  static size_t continuation_entries(const search_state_t& state)
  {
    size_t used = 0;

    for (int prev_piece = W_PAWN; prev_piece <= B_KING; ++prev_piece) {
      for (int prev_to = 0; prev_to < 64; ++prev_to) {
        for (int piece = W_PAWN; piece <= B_KING; ++piece) {
          for (int to = 0; to < 64; ++to) {
            if (state.cont_hist[prev_piece][prev_to][piece][to] != 0) {
              used++;
            }
          }
        }
      }
    }

    return used;
  }

  // test_evaluation checks that score_move ranks a killer above a counter
  // above a history entry. Nothing there checks that the search ever writes
  // one, and a search that fills none of these tables plays the same moves,
  // only slower.
  TEST_CASE_FIXTURE(search_fixture_t, "a search fills the ordering tables")
  {
    REQUIRE(load_FEN(KIWIPETE_POS, &game));

    static std::atomic_bool never_stop = false;
    never_stop = false;

    tt_reset(&tt);
    tt_new_search(&tt);

    // Owned here rather than by search_fen(), so the tables survive the call.
    search_state_t state = {};
    state.tt = &tt;
    state.stop = &never_stop;

    // Depth 8 rather than the 6 this ran at before S149. The duplication
    // assertion below is only as good as the number of second slots the search
    // fills: depth 6 fills 3 and duplicates 1 of them, depth 8 fills 5 and
    // duplicates 3, and it still costs 53 ms.
    //
    // Depth 9 since S122. By S122's parent depth 8 filled 4 and duplicated 1,
    // and on S122's king safety family at DEC-353's fit it fills 4 and
    // duplicates none, so the assertion went red with the shift as unguarded as
    // ever. Depth 9 fills 6 and duplicates 4 there (3 of 6 at the parent), and
    // S149's guard on the shift duplicates none at any depth from 6 to 12, so
    // depth 9 still tells the two apart. The rule: the lowest depth from 8 at
    // which the shipped library duplicates a second slot and the guard none;
    // re-derive by adocs/data/S122_killer_slots.cpp, built per its header,
    // after any change that moves the search tree here
    // (adocs/data/S122_goldens.txt).
    //
    // Depth 8 again since S126. On S126's refit depth 8 fills 4 and duplicates
    // 1, depth 9 fills 6 and duplicates 1, and S149's guard duplicates none
    // at any depth from 6 to 12, so the rule answers 8
    // (adocs/data/S126_goldens.txt). A revert of S126's paste puts 9 back.
    const search_t result = search(8, &game, &state);
    REQUIRE(result.best_move != 0);

    size_t killers_0 = 0;
    size_t killers_1 = 0;
    size_t killers_1_duplicated = 0;

    for (size_t ply = 0; ply < MAX_PLY; ++ply) {
      if (state.killer_moves[0][ply] != 0) { killers_0++; }

      if (state.killer_moves[1][ply] != 0) {
        killers_1++;

        if (state.killer_moves[1][ply] == state.killer_moves[0][ply]) {
          killers_1_duplicated++;
        }
      }
    }

    size_t history_entries = 0;
    size_t counters = 0;
    size_t cont_hist_entries = 0;

    for (int piece = W_PAWN; piece <= B_KING; ++piece) {
      for (int square = 0; square < 64; ++square) {
        if (state.counter_moves[piece][square] != 0) { counters++; }
      }
    }

    for (int prev_piece = W_PAWN; prev_piece <= B_KING; ++prev_piece) {
      for (int prev_to = 0; prev_to < 64; ++prev_to) {
        for (int piece = W_PAWN; piece <= B_KING; ++piece) {
          for (int to = 0; to < 64; ++to) {
            if (state.cont_hist[prev_piece][prev_to][piece][to] != 0) {
              cont_hist_entries++;
            }
          }
        }
      }
    }

    for (int side = WHITE; side <= BLACK; ++side) {
      for (int from = 0; from < 64; ++from) {
        for (int to = 0; to < 64; ++to) {
          if (state.quiet_history[side][from][to] != 0) { history_entries++; }
        }
      }
    }

    REQUIRE(killers_0 > 0);

    // The second slot only fills once a ply produces a second killer, which
    // is what the shift down from slot 0 is for. This is the precondition for
    // the assertion below and not a property being tested: it says a second
    // killer was written somewhere, so the next line cannot pass on a table
    // that is simply empty.
    REQUIRE(killers_1 > 0);

    // AND THE SECOND SLOT IS OFTEN A COPY OF THE FIRST, ON PURPOSE. This is a
    // fence, not an endorsement, and it is here so the next agent to notice the
    // duplication finds the measurement instead of repeating the night that
    // produced it.
    //
    // The shift in negamax is unguarded, so a quiet that fails high twice at
    // one ply copies slot 0 onto itself. Killers survive every iteration of one
    // `go`, so the repeat is the common case: 2026-08-21_adversarial-F01
    // counted 351422 of 532133 stores, 66.0 %, leaving both slots equal on
    // 5115505 of 11531069 negamax nodes, 44.4 %. score_move tests slot 0 first,
    // so on those nodes no distinct move can reach ORDER_KILLER_1 at all.
    //
    // CPW's Killer Heuristic replacement rule says the slots ought to hold
    // different moves. S149 implemented exactly that -- two lines, guarding the
    // shift -- and measured it: -11.02 +/- 10.53 Elo, nElo -14.21, over 2522
    // games in 1 h 05 m against ac4c588, LLR -2.97 at [-5, 5], H0 accepted, 0
    // forfeits. It cost about 3 % of the nodes and 11 Elo. The published rule
    // does not transfer to this search (DEC-019), so the duplication is kept
    // and the guard is not. Change this and the number is what you must beat.
    REQUIRE(killers_1_duplicated > 0);
    REQUIRE(history_entries > 0);
    REQUIRE(counters > 0);

    // S222. The continuation table is filled by real play and not only by a
    // driven call: every node below the root has a previous move, so a table
    // still empty after a depth-8 search is a table nothing writes.
    REQUIRE(cont_hist_entries > 0);
  }

  // A quiet move that gives check was excluded from all three tables until
  // S107 -- the same class of quiet the engine's own late move reduction
  // refuses to reduce, on the grounds that those lines are forcing. Driven at
  // a node rather than through search() because a countermove needs a non-zero
  // prev_move and search() passes 0 at the root.
  TEST_CASE_FIXTURE(search_fixture_t,
                    "a quiet move that gives check enters the ordering tables")
  {
    // Smothered mate: Black's own rook and pawns take every flight square, so
    // the knight's quiet check is mate. Nf7 is the only mate in one here and
    // it is not a capture -- from a tool, not from the board (CLAUDE.md).
    // python-chess over the legal moves reported the whole mating set as
    // `[('Nf7#', 'h6f7', False)]`, and /usr/games/stockfish on the position
    // after `h6f7` answers `info depth 0 score mate 0` / `bestmove (none)`.
    const std::string fen = "6rk/6pp/7N/8/8/8/8/6K1 w - - 0 1";

    // The move that reached the position, so the countermove slot has an index
    // to be written under. python-chess: legal in
    // "5r1k/6pp/7N/8/8/8/8/6K1 b - - 0 1" and it lands on the FEN above.
    const move_t prev_move = NEW_MOVE(f8, g8, B_ROOK, 0, 0, 0, 0, 0);

    // Only a mate score clears this bound, so the move that fails high is the
    // mate rather than whichever move the ordering tried first -- the case
    // does not depend on move order and later ordering steps cannot move it.
    // It also sits above search.cpp's MATE_MIN, which is what switches reverse
    // futility and null move pruning off: neither may answer for this node.
    constexpr int BETA = 48500;
    constexpr int DEPTH = 1;
    constexpr size_t PLY = 1;

    REQUIRE(load_FEN(fen, &game));
    REQUIRE(position_is_reachable(&game));

    static std::atomic_bool never_stop = false;
    never_stop = false;

    tt_reset(&tt);
    tt_new_search(&tt);

    search_state_t state = {};
    state.tt = &tt;
    state.stop = &never_stop;

    const int score =
        negamax(BETA - 1, BETA, DEPTH, PLY, &game, &state, prev_move, false);

    // Precondition, not the property under test: with no fail-high there is no
    // update site at all, and every assertion below would pass or fail for a
    // reason that has nothing to do with the check condition.
    REQUIRE(score >= BETA);

    const move_t killer = state.killer_moves[0][PLY];
    REQUIRE(killer != 0);

    // What the move is, rather than a literal it equals, so the case still
    // states its own subject.
    REQUIRE_FALSE(MOVE_CAPTURE(killer));
    REQUIRE(MOVE_PROMOTED(killer) == TO_NONE);

    REQUIRE(make_move(&game, killer));
    const bool gives_check = is_check(&game);
    unmake_move(&game);
    REQUIRE(gives_check);

    // Presence, never magnitude or formula: S093 replaced the bonus, the
    // indexing and the ageing, and only the index moved here.
    REQUIRE(state.quiet_history[game.board.active_color][MOVE_FROM(killer)]
                               [MOVE_TO(killer)] != 0);
    REQUIRE_EQ(state.counter_moves[MOVE_PIECE(prev_move)][MOVE_TO(prev_move)],
               killer);

    // S222. The same cutoff, through the same call, with a real previous move:
    // the continuation cell for (prev_move, killer) has to have moved. This is
    // the positive half of the sentinel pair -- the two cases below drive the
    // same update with no previous move and require the table untouched.
    REQUIRE(continuation_entry(&state, prev_move, killer) != 0);
  }


  // S093. Gravity is what bounds the table now. The `std::min` saturation the
  // old accumulator needed is gone, so the closed interval the ordering band
  // rests on is a property of the update itself and not of a clamp at one call
  // site. CLAUDE.md lists that band as a one-way door -- the symptom of getting
  // it wrong is a strength regression, not a wrong node count -- so the entry
  // is driven to each asymptote through the helper rather than assigned there.
  // An assertion on a value the case wrote itself would pass on an update that
  // cannot reach it.
  TEST_CASE("gravity holds a history entry inside the bound at both asymptotes")
  {
    const int max = QUIET_HISTORY_MAX;
    REQUIRE(max > 0);

    // The precondition, non-vacuous by construction: a bonus small against the
    // bound, applied often enough that the accumulator this replaced would be
    // far outside it. 5000 cutoffs at depth 12 sum to 720000, 87 times the
    // shipping bound.
    const int bonus = 12 * 12;
    REQUIRE(bonus * 5000 > 8 * max);

    int16_t rising = 0;

    for (int i = 0; i < 5000; ++i) {
      history_gravity_update(rising, bonus);
      REQUIRE(rising <= max);
      REQUIRE(rising >= -max);
    }

    // Converged, not merely bounded. `entry + b - entry*b/MAX` has its fixed
    // point at exactly MAX and integer truncation does not stop it arriving,
    // so an asymptote that came out short would mean the decay term is being
    // over-applied and the band is narrower than it is declared to be.
    CHECK_EQ(rising, max);

    int16_t falling = 0;

    for (int i = 0; i < 5000; ++i) {
      history_gravity_update(falling, -bonus);
      REQUIRE(falling >= -max);
      REQUIRE(falling <= max);
    }

    CHECK_EQ(falling, -max);

    // The clamp is what closes the interval. Without it one deep cutoff puts
    // an entry outside the band in a single update.
    int16_t clamped = 0;
    history_gravity_update(clamped, 100 * max);
    CHECK_EQ(clamped, max);

    // The two properties CPW states, which are one piece of algebra read
    // twice: an unexpected cutoff moves the entry by the whole bonus, an
    // expected one by nothing at all.
    int16_t cold = 0;
    history_gravity_update(cold, bonus);
    CHECK_EQ(cold, bonus);

    int16_t hot = static_cast<int16_t>(max);
    history_gravity_update(hot, bonus);
    CHECK_EQ(hot, max);
  }


  // S093. What the malus is charged to, held directly against the table rather
  // than inferred from a game -- which is what this step's accepts demands.
  TEST_CASE_FIXTURE(search_fixture_t,
                    "a quiet cutoff maluses the quiets tried before it")
  {
    REQUIRE(load_FEN(DEFAULT_POSITION, &game));

    move_t moves[MAX_MOVES];
    const size_t count = legal_moves(&game, moves);

    move_t quiets[4] = {};
    size_t quiet_count = 0;

    for (size_t i = 0; i < count && quiet_count < 4; ++i) {
      if (!MOVE_CAPTURE(moves[i]) && MOVE_PROMOTED(moves[i]) == TO_NONE) {
        quiets[quiet_count++] = moves[i];
      }
    }

    REQUIRE_EQ(quiet_count, 4);

    const color_t side = game.board.active_color;

    // Precondition: four distinct butterfly cells. Two quiets sharing a
    // from-to pair share an entry, and the bonus and the malus would then be
    // arguing over one number rather than over four.
    for (size_t a = 0; a < 4; ++a) {
      for (size_t b = a + 1; b < 4; ++b) {
        const bool same_cell = MOVE_FROM(quiets[a]) == MOVE_FROM(quiets[b]) &&
                               MOVE_TO(quiets[a]) == MOVE_TO(quiets[b]);
        REQUIRE_FALSE(same_cell);
      }
    }

    search_state_t state = {};

    const move_t cutoff = quiets[0];
    const move_t tried[3] = {quiets[1], quiets[2], quiets[3]};

    history_on_quiet_cutoff(&state, side, cutoff, tried, 3, 8, 0);

    CHECK(state.quiet_history[side][MOVE_FROM(cutoff)][MOVE_TO(cutoff)] > 0);

    // S222, the sentinel at the root ply: the call above passed no previous
    // move, and 0 indexes the legitimate (W_PAWN, a8) cell rather than an
    // absent one, so the guard is what keeps the table alone. Dropping it
    // writes four cells here and crashes nothing, which is why this is a scan
    // of the whole table and not a look at one entry.
    CHECK_EQ(continuation_entries(state), 0);

    // Every quiet tried before the cutoff, not all but the last one. Lynx
    // shipped exactly that off-by-one -- sparing the last tried quiet to
    // protect a cutoff move that was never in the span -- and removing it
    // measured +12.89 +/- 5.46 on its own (PR #1756).
    for (const move_t move : tried) {
      CHECK_MESSAGE(
          state.quiet_history[side][MOVE_FROM(move)][MOVE_TO(move)] < 0,
          ("A quiet tried before the cutoff scores " +
           std::to_string(
               state.quiet_history[side][MOVE_FROM(move)][MOVE_TO(move)]) +
           " and not a malus."));
    }

    // The mover indexes the table, so the other colour's half of the same
    // from-to pairs is untouched. A butterfly board that dropped the colour
    // axis would let White's cutoffs order Black's moves.
    CHECK_EQ(state.quiet_history[!side][MOVE_FROM(cutoff)][MOVE_TO(cutoff)], 0);
  }


  // S222. The same fail-high with a previous move to index: what the
  // continuation table gets out of one cutoff, held directly against the table
  // the way the case above holds plain history. Driven by the call rather than
  // through a search because the two spans and the guard are all decided here.
  TEST_CASE_FIXTURE(search_fixture_t,
                    "a quiet cutoff with a previous move grades the "
                    "continuation table")
  {
    REQUIRE(load_FEN(DEFAULT_POSITION, &game));

    move_t moves[MAX_MOVES];
    const size_t count = legal_moves(&game, moves);

    move_t quiets[4] = {};
    size_t quiet_count = 0;

    for (size_t i = 0; i < count && quiet_count < 4; ++i) {
      if (!MOVE_CAPTURE(moves[i]) && MOVE_PROMOTED(moves[i]) == TO_NONE) {
        quiets[quiet_count++] = moves[i];
      }
    }

    REQUIRE_EQ(quiet_count, 4);

    const color_t side = game.board.active_color;

    // The move this node is replying to. A Black move, so the (piece, to) pair
    // it indexes with cannot collide with any of the four White quiets below
    // -- the case would otherwise be reading one cell and calling it two.
    const move_t prev_move = NEW_MOVE(e7, e5, B_PAWN, TO_NONE, 0, 1, 0, 0);

    // Precondition: four distinct continuation cells under that previous move.
    // Two quiets sharing a (piece, to) pair share a cell, and the bonus and
    // the malus would then be arguing over one number.
    for (size_t a = 0; a < 4; ++a) {
      for (size_t b = a + 1; b < 4; ++b) {
        const bool same_cell = MOVE_PIECE(quiets[a]) == MOVE_PIECE(quiets[b]) &&
                               MOVE_TO(quiets[a]) == MOVE_TO(quiets[b]);
        REQUIRE_FALSE(same_cell);
      }
    }

    search_state_t state = {};

    const move_t cutoff = quiets[0];
    const move_t tried[3] = {quiets[1], quiets[2], quiets[3]};

    history_on_quiet_cutoff(&state, side, cutoff, tried, 3, 8, prev_move);

    // The cutoff move is credited in its own cell.
    CHECK(continuation_entry(&state, prev_move, cutoff) > 0);

    // And every quiet tried before it is charged in its own, the same span the
    // butterfly malus is charged over.
    for (const move_t move : tried) {
      CHECK_MESSAGE(
          continuation_entry(&state, prev_move, move) < 0,
          ("A quiet tried before the cutoff scores " +
           std::to_string(continuation_entry(&state, prev_move, move)) +
           " in the continuation table and not a malus."));
    }

    // A different previous move's row is untouched. The table is indexed by
    // the pair and not by the reply alone: an index that dropped the previous
    // move would make every row the same row.
    const move_t other_prev = NEW_MOVE(d7, d5, B_PAWN, TO_NONE, 0, 1, 0, 0);
    REQUIRE(MOVE_TO(other_prev) != MOVE_TO(prev_move));
    CHECK_EQ(continuation_entry(&state, other_prev, cutoff), 0);

    // Exactly four cells moved, and they are the four this case names. A
    // whole-table count rather than four reads, so an update that also wrote
    // somewhere nobody looked fails here.
    CHECK_EQ(continuation_entries(state), 4);
  }


  // S093. The malus span is built at the call site and not by the helper, so
  // the case above cannot see the two things the call site decides: which moves
  // enter the span, and whether the move that cut off is one of them. Driven
  // through negamax for that reason.
  //
  // Lynx's other published bug in this list does not exist here and is
  // deliberately not asserted. It charged the malus to moves whose make_move
  // had failed (PR #610), which needs a pseudo-legal generator; chesso's
  // generate_moves() emits legal moves only (INV-1) and
  // make_move refuses only on a full game-history stack, which the search
  // cannot reach. Building the span after a successful make_move is still the
  // right shape and costs nothing, but a case asserting that no illegal move
  // was malused would hold over an empty set and is not written.
  TEST_CASE_FIXTURE(search_fixture_t,
                    "the cutoff move is credited and the quiets before it are "
                    "charged")
  {
    // Nf7 is mate, so the move that fails high is fixed and no later ordering
    // change can move it. From a tool and not from the board (CLAUDE.md):
    // python-chess over this FEN reports `is_valid() True`, `is_check() False`,
    // and the whole mating set as `[('Nf7#', 'h6f7')]`. The knight on g8 is
    // takeable, which is the second thing the position is for -- a capture is
    // ordered ahead of every quiet and is tried before the cutoff without ever
    // being eligible for the table.
    const std::string fen = "6rk/b5pp/7N/8/3N4/8/8/6K1 w - - 0 1";

    REQUIRE(load_FEN(fen, &game));
    REQUIRE(position_is_reachable(&game));

    move_t captures[MAX_MOVES];
    const size_t captures_count =
        generate_captures(game_tables(), &game.board, captures);

    // Precondition. Without a capture the node searches before the cutoff, the
    // eligibility assertion below holds over an empty set.
    REQUIRE_EQ(captures_count, 1);
    REQUIRE_EQ(MOVE_FROM(captures[0]), h6);
    REQUIRE_EQ(MOVE_TO(captures[0]), g8);

    move_t moves[MAX_MOVES];
    const size_t count = legal_moves(&game, moves);

    move_t king_to_g2 = 0;
    move_t king_to_h2 = 0;

    for (size_t i = 0; i < count; ++i) {
      if (MOVE_FROM(moves[i]) != g1) { continue; }
      if (MOVE_TO(moves[i]) == g2) { king_to_g2 = moves[i]; }
      if (MOVE_TO(moves[i]) == h2) { king_to_h2 = moves[i]; }
    }

    REQUIRE(king_to_g2 != 0);
    REQUIRE(king_to_h2 != 0);

    // Only a mate score clears this bound, so the move that fails high is the
    // mate and not whichever move the ordering happened to try first.
    constexpr int BETA = 48500;
    constexpr int DEPTH = 1;
    constexpr size_t PLY = 1;

    static std::atomic_bool never_stop = false;
    never_stop = false;

    tt_reset(&tt);
    tt_new_search(&tt);

    search_state_t state = {};
    state.tt = &tt;
    state.stop = &never_stop;

    // The second precondition, and the reason this is not the S107 position.
    // Nf7 is the first quiet the generator emits, so with a cold table it is
    // also the first quiet searched and the malus span would be empty. Two
    // killers put two king moves in front of it; neither can cut off, because
    // neither is mate.
    state.killer_moves[0][PLY] = king_to_g2;
    state.killer_moves[1][PLY] = king_to_h2;

    const int score =
        negamax(BETA - 1, BETA, DEPTH, PLY, &game, &state, 0, false);

    // Precondition: with no fail-high there is no update site at all.
    REQUIRE(score >= BETA);

    const move_t cutoff = state.killer_moves[0][PLY];
    REQUIRE(cutoff != 0);
    REQUIRE_EQ(MOVE_FROM(cutoff), h6);
    REQUIRE_EQ(MOVE_TO(cutoff), f7);

    // The cutoff move is credited and never charged. It is searched after two
    // quiets that were, so an implementation that appended to the span before
    // the cutoff test rather than after it would credit and charge this one
    // cell and land it at or below zero.
    CHECK(state.quiet_history[WHITE][h6][f7] > 0);

    // The two quiets tried before it, both of them. Lynx spared the last tried
    // quiet to protect a cutoff move that was never in the span, and removing
    // that off-by-one measured +12.89 +/- 5.46 on its own (PR #1756).
    CHECK(state.quiet_history[WHITE][g1][g2] < 0);
    CHECK(state.quiet_history[WHITE][g1][h2] < 0);

    // The capture searched before both of them earns neither. The span mirrors
    // the bonus gate exactly -- `!is_capture` and nothing else -- because an
    // asymmetry between what can earn the bonus and what can earn the malus is
    // a bias with no symptom.
    CHECK_EQ(state.quiet_history[WHITE][h6][g8], 0);

    // Every child of this node is quiescence, which writes no history, so the
    // whole table belongs to the side that moved here. A butterfly board that
    // dropped the colour axis would fail here.
    size_t black_entries = 0;

    for (int from = 0; from < 64; ++from) {
      for (int to = 0; to < 64; ++to) {
        if (state.quiet_history[BLACK][from][to] != 0) { black_entries++; }
      }
    }

    CHECK_EQ(black_entries, 0);

    // S222, the same sentinel through the search rather than through the call:
    // this node was driven with no previous move, every child of it is
    // quiescence, and quiescence writes no history -- so the continuation
    // table has to be empty. A guard dropped inside history_on_quiet_cutoff
    // shows up here as three cells written under the (W_PAWN, a8) index that
    // move 0 decodes to.
    CHECK_EQ(continuation_entries(state), 0);
  }

  // Filling the tables is not the point: searching a smaller tree is. A
  // budget rather than a plain node count assertion, so a search that has
  // stopped ordering anything fails here instead of running until the test
  // times out.
  //
  // The budget was 1000000 until S067, when the search cost 109575, so ordering
  // had to get nine times worse before the case could fire. Measured rather
  // than guessed: `CHECK(result.explored_nodes == 0)` in this case on
  // 2026-08-14 reported `CHECK( 109575 == 0 )`, cold table, depth 5, this
  // position. The budget is **4x** the count the GOLDEN block below derives it
  // from, which fires on the kind of regression the case exists for while
  // leaving room for the tree to move when the evaluation constants change -
  // they order the moves, and S065 was then a pending 827-constant paste, which
  // has since landed. When the budget moves now is the GOLDEN block's rule
  // below, not a fit's landing. 2026-08-14_test_review-F06.
  //
  // **Read at S286 and unmoved, by construction.** This case builds its own
  // search state, which carries no pawn correction table, and drives no UCI
  // path, so S099's relanded correction cannot reach it.
  // Confirmed: `adocs/data/S192_node_budget.py` reads 13446, the parent's
  // count, inside the middle half (`adocs/data/S286_rows.log`).
  // GOLDEN (DEC-142): the pair 65024 and 3251, a band around the depth-5
  // node count of KIWIPETE_POS from a cold table, held inside
  // [count / 5, 4 x count]. Both ratios are the band this case has always
  // carried and neither is a new constant (DEC-105 (b)).
  // Re-derive: python3 adocs/data/S192_node_budget.py, which runs this case
  // through build/tests/test_search --success, reads the count off the MESSAGE
  // below and prints both bounds by those ratios, then the count against the
  // shipping pair's own count and middle half.
  // History, because the band has now moved twice and the readings are what a
  // future red is judged against: 109575 when the band was placed 2026-08-14,
  // 179851 re-taken 2026-09-10 by S192 with the pair left at 440000 and 20000,
  // **17451 at S091**, which is the first reading to leave the band outright
  // -- below the floor, the capture skip and the extra reduction having taken
  // the tree down by an order of magnitude in one step -- and **16256 on
  // 2026-09-20**, S231's H0 revert, the first re-derivation taken by running
  // the script rather than reading the band by eye. It fired on the script's
  // old middle half, the band's own quartiles, which start above the count a
  // band is derived from: every count read against the S091 pair -- 17451 at
  // S091 itself, 17332 and 17321 at S222, 16256 and 16246 at S231 -- sat below
  // its quartiles, [20068, 53226], and inside its middle half, [7805, 34902],
  // where the two step files that recorded the trigger as not fired had it.
  // The re-derivation was done correctly, 65024 and 3251 from 16256 by the two
  // ratios above, which is what DEC-142 asks when either end moves; but by the
  // middle half, the trigger that governs since S282, it would not have fired.
  // **13446 on S261's engine**, `7e36271`, read by the script at S282: 0.83 of
  // the 16256 the pair was derived from and inside its middle half, so the
  // pair stays. S023 verdict 1's candidate read the same 13446 and kept the
  // pair against the band's own quartiles, [18694, 49581], which read it as
  // outside; it read H0 and was reverted. **7783 at S083's refit** and
  // **7366 at S135's piece placement fit**, 0.45 of 16256 and 96 nodes above
  // the middle half's lower end, so the pair stays
  // (`adocs/data/S135_goldens.txt`). **7366 again at S296's rule**, unmoved
  // (`adocs/data/S296_goldens.txt`); then, each candidate's count inside the
  // middle half so the pair stays, **8367 at S121**, 0.51 of 16256
  // (`adocs/data/S121_goldens.txt`), **12104 at S123**, 0.74
  // (`adocs/data/S123_goldens.txt`), **10306 at S125**, 0.63
  // (`adocs/data/S125_goldens.txt`), and **10467 at S101**, 0.64
  // (`adocs/data/S101_goldens.txt`), which the script read again at S319 on
  // `046c3dd`, and **10287 at S126's refit**, 0.63
  // (`adocs/data/S126_goldens.txt`).
  // Moves legitimately on: any ordering or search change -- re-derive when the
  // count leaves the middle half of the band, [c / sqrt 5, c x sqrt 4] around
  // the count c the pair was derived from, half of the factor from c to either
  // end, [7270, 32512] for this pair; a pair not [c // 5, 4c] of one count was
  // not derived by the script and reads OUTSIDE, so re-derive it by the two
  // ratios; and never widen the budget to clear a red without taking the count
  // again.
  // Margin: at the re-derived pair the budget is 4x the count and the floor a
  // fifth of it, so the tree has to grow by 4 or shrink by 5 before either end
  // fires.
  // An in-process search(5, ...) on a cold table
  // with no aspiration is what is counted; a UCI `go depth 5` of the same FEN
  // gives a different number and is not this golden.
  // Property beside it: "a search fills the ordering tables" and the rest of
  // this suite, which assert what ordering does rather than what it costs.
  TEST_CASE_FIXTURE(search_fixture_t, "ordering keeps the tree small")
  {
    REQUIRE(load_FEN(KIWIPETE_POS, &game));

    static std::atomic_bool never_stop = false;
    never_stop = false;

    tt_reset(&tt);
    tt_new_search(&tt);

    search_state_t state = {};
    state.tt = &tt;
    state.stop = &never_stop;
    state.node_limit = 65024;

    const search_t result = search(5, &game, &state);

    REQUIRE_FALSE(state.aborted);
    REQUIRE(result.best_move != 0);

    // What S192_node_budget.py reads. Printed rather than returned because the
    // re-derivation runs the binary and does not link against it.
    MESSAGE("ordering node count: " << result.explored_nodes);

    // The budget has to stay a bound on something, not a number nothing
    // approaches: if the tree ever shrinks far below it the case has stopped
    // discriminating and the budget wants re-measuring rather than leaving.
    REQUIRE_MESSAGE(result.explored_nodes > 3251,
                    ("depth 5 on KIWIPETE_POS cost " +
                     std::to_string(result.explored_nodes) +
                     " nodes; the 65024 budget was derived from 16256 and no "
                     "longer bounds anything - re-measure it"));
  }
}


TEST_SUITE("search: quiescence")
{
  // quiescence() is where every leaf score comes from, and none of the
  // assertions elsewhere in this file can tell a working one from a stub.
  static int quiesce(const std::string& fen, int alpha, int beta)
  {
    REQUIRE_MESSAGE(load_FEN(fen, &game), ("FEN: " + fen));

    static std::atomic_bool never_stop = false;
    never_stop = false;

    tt_reset(&tt);

    search_state_t state = {};
    state.tt = &tt;
    state.stop = &never_stop;

    return quiescence(alpha, beta, 0, 0, &game, &state);
  }

  // Standing pat means "I do not have to do anything here". A side that is
  // already above beta stops at once and reports a score above beta.
  //
  // Since S034 that score is not always the exact one. When the cheap terms
  // alone are a margin clear of beta, quiescence never computes the expensive
  // ones and what it returns is a bound instead of a score. It has to be a
  // bound on the right side of both beta and the truth: this is fail-soft, so
  // the number is stored as a lower bound and read back as one. The exact score
  // is what comes back when the window contains it, and that is asserted below
  // too.
  TEST_CASE_FIXTURE(search_fixture_t, "a quiet position stands pat")
  {
    // White is a rook up with nothing to capture.
    const std::string fen = "4k3/8/8/8/8/8/8/3RK3 w - - 0 1";

    REQUIRE(load_FEN(fen, &game));
    const int static_score = evaluate(&game.board);
    const int cheap_score = evaluate_cheap(&game.board);
    // S065's fit, DEC-059: 530 to 509. The cheap score does not move -- the
    // fit changed what the tables say, not the two terms evaluate_cheap() adds.
    // S076's refit on the deduplicated corpus moved both: 509 to 563 and 524 to
    // 567; S083's refit on S082's pool to 585 and 580; S135's piece placement
    // fit to 583 and 578, the rook on the open d file; S121's mobility table
    // the first to 590, the rook's own cell; S122's king safety family the
    // first to 585, the two weak squares the rook makes of d7 and d8; S124's
    // mop-up both, to 820 and 813, Black's king alone on e8; S126's refit both,
    // to 777 and 814. Both are the file-scope goldens above.
    REQUIRE_EQ(static_score, QUIET_ROOK_EVAL);
    REQUIRE_EQ(cheap_score, QUIET_ROOK_EVAL_CHEAP);

    // The precondition for the shortcut. Without it the assertions below would
    // pass on a build where the shortcut never fires at all.
    REQUIRE(cheap_score - LAZY_EVAL_MARGIN >= 100);

    // Beta far enough below: the cutoff is immediate and the expensive terms
    // are never computed, so what comes back is a lower bound rather than the
    // score.
    const int cut = quiesce(fen, 0, 100);

    // The cutoff it reports is a real one: the number returned and the exact
    // score are both above beta, so nothing was cut that should not have been.
    REQUIRE(cut >= 100);
    REQUIRE(static_score >= 100);

    // And the number is one the parent can keep. This is fail-soft, so it is
    // propagated and stored as a lower bound on the true score and must not be
    // above it. Which number the shortcut picks to satisfy that is the
    // implementation's business and is deliberately not pinned here.
    //
    // Strictly below, and that is what shows the shortcut fired at all: the
    // expensive terms are worth +6 between them here, mobility +16 and king
    // safety -10 since S027 fitted it, so a quiescence that had computed them
    // would have answered 530 on the nose. The witness is thinner than it was
    // when mobility had the stage to itself and the gap was the whole +16.
    REQUIRE(cut < static_score);

    // A window that contains it: still the static score, there are no
    // captures to change it.
    REQUIRE_EQ(quiesce(fen, -10000, 10000), static_score);
  }

  // The one case where standing pat is not on offer: the side to move is in
  // check and has to reply, so every evasion is searched instead.
  //
  // GOLDEN (DEC-142): 271, evaluate() of "4R1k1/5ppp/8/8/q7/8/8/4R1K1 b - - 0
  // 1" with Black to move and in check -- the number the case needs a stand pat
  // to be compared against (199 until S122's king safety family, 247 until
  // S126's refit, each re-derived by the same script,
  // adocs/data/S122_goldens.txt, adocs/data/S126_goldens.txt). Re-derive:
  // python3 adocs/data/S192_anchors.py, case "black in check, Re8". Moves
  // legitimately on: a refit. Margin: exact -- the assertions that carry the
  // property are the two inequalities below it, which have the whole gap
  // between 271 and a mate score of slack. Property beside it: "a quiet evasion
  // is a legal answer to a check".
  TEST_CASE_FIXTURE(search_fixture_t, "a side in check may not stand pat")
  {
    // Black is ahead on material, so standing pat would report a comfortable
    // score. Black is also in check from the rook on e8 with exactly one
    // legal reply, Qxe8, and after Rxe8 it is mate on the back rank.
    const std::string fen = "4R1k1/5ppp/8/8/q7/8/8/4R1K1 b - - 0 1";

    REQUIRE(load_FEN(fen, &game));

    // evaluate() and quiescence both answer from the side to move's point of
    // view, so Black's static score is what evaluate() returns.
    // Two pawns up, plus whatever the positional terms make of the squares
    // everything happens to be standing on.
    //
    // S027's passed pawn term moved this from 292: White has no pawns at all,
    // so all three of Black's are passed and all three sit on Black's own
    // second rank, bucket 0. Three of them at phase 8 -- two rooks and a queen
    // -- come to 27 centipawns White-relative, which is 27 off Black's score,
    // and the last centipawn is the single truncating division evaluate_cheap()
    // does over the summed pair.
    // S065's fit, DEC-059, then moved it again: 266 to 224, and S076's refit on
    // the deduplicated corpus to 198 -- the one anchor of the five that went
    // down -- and S083's refit on S082's pool to 209, and S135's piece
    // placement fit to 199: White's two rooks on the open e file; and S121's
    // mobility table to 181, the three pieces' cells at P1's count; and
    // S123's passed pawn family, the screen's ABC fit, to 196: Black's three
    // passers on its own second rank, each free and safe, its king two from
    // each push square and White's five (adocs/data/S123_goldens.txt); and
    // S125's pawn structure family, the screen's 02567 fit, to 199: Black's f7,
    // g7 and h7, three phalanx pawns on its own second rank
    // (adocs/data/S125_goldens.txt); and S122's king safety family, DEC-353's
    // 1245 fit, to 247: White's king on g1 faces three safe queen checks, d4,
    // g4 and a7, and Black's has two weak squares, f8 and g8, under the
    // rook (adocs/data/S122_goldens.txt); and S126's refit, every constant at
    // once, to 271 (adocs/data/S126_goldens.txt).
    const int black_static = evaluate(&game.board);
    REQUIRE_EQ(black_static, 271);

    const int score = quiesce(fen, -10000000, 10000000);

    REQUIRE_MESSAGE(score < black_static,
                    ("stood pat on " + std::to_string(score)));

    // Not just worse: the line is forced all the way to mate, and only a
    // quiescence that searches evasions can see it.
    REQUIRE(score < -10000);
  }

  // Being in check is not the same as being mated, and the reply need not be
  // a capture. A quiescence that only ever looks at captures finds no move
  // here and calls a perfectly ordinary position a mate.
  //
  // GOLDEN (DEC-142): -679, quiescence() of "4rk2/8/8/8/8/8/8/4K3 w - - 0 1" in
  // check -- a one-ply negamax, the best of four leaves' -evaluate(), not an
  // evaluation call.
  // Re-derive: python3 adocs/data/S192_anchors.py, LEAVES and QUIESCE_IN_CHECK.
  // Moves legitimately on: a refit; **and** any change to how quiescence treats
  // a checked side. That second end is the property under test, so before
  // re-deriving after a search change, confirm the four leaves are still the
  // four king moves each standing pat -- if they are not, the case has caught
  // something and the number is not the thing to fix.
  // Margin: exact. Property beside it: the loop inside this case, which asserts
  // that no legal reply here is a capture, and "a side in check may not stand
  // pat".
  TEST_CASE_FIXTURE(search_fixture_t,
                    "a quiet evasion is a legal answer to a check")
  {
    // The rook on e8 checks down the open e file. White has four king moves
    // and not one of them takes anything.
    const std::string fen = "4rk2/8/8/8/8/8/8/4K3 w - - 0 1";

    REQUIRE(load_FEN(fen, &game));
    REQUIRE(is_check(&game));

    move_t moves[MAX_MOVES];
    const size_t count = legal_moves(&game, moves);
    REQUIRE(count > 0);

    for (size_t i = 0; i < count; ++i) {
      REQUIRE_FALSE(MOVE_CAPTURE(moves[i]));
    }

    // A rook down, give or take what the positional terms make of where the
    // kings end up. Not a call to evaluate() and not an evaluation anchor: in
    // check, quiescence searches the evasions instead of standing pat, so this
    // is a one-ply negamax. Each of the four leaves has Black to move, not in
    // check and with no capture, so each returns its own stand pat, and the
    // root is the best of them. S065's fit, DEC-059: -491 to -446, and S076's
    // refit on the deduplicated corpus to -505, S083's refit on S082's pool to
    // -534, S135's piece placement fit to -533 (Black's rook on the open e
    // file), and S121's mobility table to -541 (the rook's cell), derived leaf
    // by leaf from the specification rather than read off the engine every
    // time. Ke1-d2 is still the evasion that survives: the four leaves are
    // -572, -541, -590 and -551 from the root's side, so it is the best by 10
    // (by 10 at S135's weights, by 11 at S083's, by 17 at S076's, by 1 before).
    // S122's king safety family, DEC-353's 1245 fit, moved it to -521: each
    // leaf's White king has the rook's e-file squares in its zone as weak
    // squares, and from d1 and d2 a safe rook check on d8. The leaves are now
    // -552, -521, -585 and -545, Ke1-d2 the best by 24, each still the king
    // move standing pat (adocs/data/S122_goldens.txt). S124's mop-up moved it
    // to -710: in each leaf White's king stands alone against Black's rook,
    // and the leaves are -739, -710, -842 and -805, Ke1-d2 the best by 29,
    // each still the king move standing pat (S369,
    // adocs/data/S369_goldens.txt). S126's refit moved it to -679: the leaves
    // -699, -679, -800 and -763, Ke1-d2 the best by 20, each still the king
    // move standing pat (adocs/data/S126_goldens.txt).
    REQUIRE_EQ(quiesce(fen, -10000000, 10000000), -679);
  }

  // No legal reply to a check is mate, and quiescence has to say so on its
  // own: at depth zero it is the only thing that runs. Same position as
  // "a mated side reports mate in zero" and the same precondition on it, for
  // the same reason. 2026-08-14_test_review-F02.
  TEST_CASE_FIXTURE(search_fixture_t, "mate is recognised at depth zero")
  {
    const std::string fen = "7k/6Q1/6K1/8/8/8/8/8 b - - 0 1";

    REQUIRE(load_FEN(fen, &game));
    REQUIRE_MESSAGE(position_is_reachable(&game),
                    (fen + " is not a position a legal game can reach"));

    const search_t result = search_fen(fen, 0);

    REQUIRE(result.mate_found);
    REQUIRE_EQ(result.mate_in, 0);
  }

  // "No captures available" is not mate. Without the check test guarding it,
  // a quiet position with nothing to take would be scored as one.
  TEST_CASE_FIXTURE(search_fixture_t,
                    "a quiet position at depth zero is not mate")
  {
    const search_t result = search_fen("4k3/8/8/8/8/8/8/3RK3 w - - 0 1", 0);

    REQUIRE_FALSE(result.mate_found);
  }

  // Evasions are searched as well as captures, so a long forced sequence of
  // checks is bounded only by the quiescence depth limit. This says nothing
  // about the value, only that the recursion ends and stays cheap.
  TEST_CASE_FIXTURE(search_fixture_t, "quiescence stays bounded")
  {
    const std::vector<std::string> busy = {
        "4R1k1/5ppp/8/8/q7/8/8/4R1K1 b - - 0 1",
        "r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq - 0 1",
        "rnbq1k1r/pp1Pbppp/2p5/8/2B5/8/PPP1NnPP/RNBQK2R w KQ - 1 8",
    };

    for (const std::string& fen : busy) {
      REQUIRE(load_FEN(fen, &game));

      static std::atomic_bool never_stop = false;
      never_stop = false;

      tt_reset(&tt);

      search_state_t state = {};
      state.tt = &tt;
      state.stop = &never_stop;

      quiescence(-10000000, 10000000, 0, 0, &game, &state);

      REQUIRE_MESSAGE(state.explored_nodes > 0, ("FEN: " + fen));
      REQUIRE_MESSAGE(
          state.explored_nodes < 100000,
          ("FEN: " + fen + " nodes " + std::to_string(state.explored_nodes)));
    }
  }

  static move_t find_move(const std::string& from, const std::string& to)
  {
    move_t moves[MAX_MOVES];
    const size_t count = generate_moves(game_tables(), &game.board, moves);

    for (size_t i = 0; i < count; ++i) {
      if (MOVE_FROM(moves[i]) == str_to_index(from) &&
          MOVE_TO(moves[i]) == str_to_index(to)) {
        return moves[i];
      }
    }

    return 0;
  }


  // 2026-09-10_adversarial-F22, S210. is_insufficient_material() had exactly
  // one call site -- negamax_at, guarded by `ply > 0` -- and quiescence had
  // none. So a capture that took the last piece able to force anything was
  // handed to evaluate(), which scored the material left standing in a
  // position where the laws had already ended the game: measured -103, +190
  // and +235 on the reviewer's three, and 65, 361 and 407 on the three below.
  // The interior node catches it one ply later, which is why the reach was
  // counted before the fix rather than argued about
  // (adocs/data/S210_f22_census.py).
  //
  // Driven through quiescence() directly and not through search(), because
  // that is the node the rule is about: from the root, negamax_at's own test
  // answers the position one ply higher and the case could pass on a
  // quiescence that still had no rule at all.
  TEST_CASE_FIXTURE(search_fixture_t,
                    "a quiescence capture into a dead position is a draw")
  {
    struct case_t
    {
      std::string fen;
      std::string from;
      std::string to;
      std::string title;
    };

    // One per family the function calls dead. Each is a bare king and one
    // undefended rook against a king and at most one minor, so the capture is
    // the only thing quiescence has to look at and the position it leaves is
    // the family named. The capturing side is a rook down before it, which is
    // what makes the assertion separable: see the third precondition.
    // clang-format off
    const std::vector<case_t> cases = {
      {"7k/8/8/8/8/8/1r6/K7 w - - 0 1",     "a1", "b2", "the king takes the last rook: king against king"},
      {"7k/8/8/8/8/8/4r3/K5N1 w - - 0 1",   "g1", "e2", "the knight takes the last rook: knight against a bare king"},
      {"7k/8/8/8/3r4/8/8/K5B1 w - - 0 1",   "g1", "d4", "the bishop takes the last rook: bishop against a bare king"},
    };
    // clang-format on

    for (const case_t& test : cases) {
      REQUIRE_MESSAGE(load_FEN(test.fen, &game), test.title);

      // Three preconditions, every one of them the engine's own answer about
      // the position rather than a reading of the board (the CHESS rule), and
      // each one establishing a thing that would have to be true for the
      // assertion below to be about anything.
      //
      // One: the node quiescence starts from is not itself dead, so a draw
      // score can only have come from below it.
      REQUIRE_FALSE_MESSAGE(is_insufficient_material(&game.board), test.title);

      // Two: the capture exists, is legal, and leaves a position the engine
      // does call dead.
      const move_t capture = find_move(test.from, test.to);

      REQUIRE_MESSAGE(capture != 0, test.title);
      REQUIRE_MESSAGE(MOVE_CAPTURE(capture) != 0, test.title);
      REQUIRE_MESSAGE(make_move(&game, capture), test.title);
      REQUIRE_MESSAGE(is_insufficient_material(&game.board), test.title);
      unmake_move(&game);

      // Three: standing pat is worth strictly less than a draw. Without this
      // the case would pass on any tree at all where the floor happened to be
      // zero, and with it a return of exactly DRAW_SCORE can only be the
      // capture's score.
      REQUIRE_MESSAGE(evaluate(&game.board) < 0, test.title);

      // The rule. Not "near zero": no sequence of legal moves mates from the
      // position that capture leaves, so the position is drawn and a draw is
      // zero.
      CHECK_MESSAGE(quiesce(test.fen, -10000000, 10000000) == 0, test.title);
    }
  }
}


// Per-move futility in quiescence, S112. Out of check, a capture whose best
// case -- the stand pat, a margin, and the victim -- cannot reach alpha is
// skipped before the exchange evaluation is asked, and the skipped best case
// is folded into the node's fail-soft value instead of being dropped.
//
// Every window below is built from the engine's own numbers and never from a
// judgement of the position (DEC-023): evaluate_cheap(), LAZY_EVAL_MARGIN, the
// margin parameter, and the victim table's own probe. Each alpha is placed at
// least LAZY_EVAL_MARGIN above the cheap score, so evaluate_lazy() takes its
// alpha-side shortcut and the stand pat is `cheap + LAZY_EVAL_MARGIN` exactly
// -- which each case re-reads from evaluate_lazy() itself rather than assumes.
//
// The exemption cases are green on a tree without the rule, because nothing
// is pruned there; what makes each one bite is its mutant under
// tools/mutants/S112_qs_futility.py, which drops exactly that exemption and
// turns exactly that case red.
TEST_SUITE("search: quiescence futility")
{
  static constexpr int QS_MATE_MIN_LOCAL = 48000;

  struct qs_run_t
  {
    int score;
    uint64_t nodes;
  };

  // The suite's quiesce() with the node count kept: `explored_nodes` counts
  // quiescence entries, so 1 is "the root and no child", and a skip is the
  // only way a node with a legal capture that survives the exchange gate can
  // report it. A count above 1 is some move searched -- a capture, or since
  // S131 a promotion to a queen that takes nothing -- so a case that reads it
  // as a searched capture first establishes, on its own board, that no such
  // promotion gets past the exchange gate.
  static qs_run_t qs_run(const std::string& fen, int alpha, int beta)
  {
    REQUIRE_MESSAGE(load_FEN(fen, &game), ("FEN: " + fen));

    static std::atomic_bool never_stop = false;
    never_stop = false;

    tt_reset(&tt);
    tt_new_search(&tt);

    search_state_t state = {};
    state.tt = &tt;
    state.stop = &never_stop;

    const int score = quiescence(alpha, beta, 0, 0, &game, &state);
    return {score, state.explored_nodes};
  }

  // The stand pat quiescence computes for this window with an empty table,
  // read from the engine's own lazy evaluation.
  static int lazy_stand_pat(const std::string& fen, int alpha, int beta)
  {
    REQUIRE(load_FEN(fen, &game));
    bool exact = true;
    const int value = evaluate_lazy(&game.board, alpha, beta, &exact);

    // The shortcut every window here is built to take. Were it not taken the
    // stand pat would be the full score and every threshold below would move.
    REQUIRE_FALSE(exact);
    REQUIRE_EQ(value, evaluate_cheap(&game.board) + LAZY_EVAL_MARGIN);
    return value;
  }

  // The legal captures of this position. Not everything quiescence's filter
  // loop keeps out of check: since S131 it keeps a promotion to a queen that
  // takes nothing as well, which legal_quiet_promotions() below lists.
  static std::vector<move_t> legal_captures(const std::string& fen)
  {
    REQUIRE(load_FEN(fen, &game));

    move_t moves[MAX_MOVES];
    const size_t count = legal_moves(&game, moves);

    std::vector<move_t> out;
    for (size_t i = 0; i < count; ++i) {
      if (MOVE_CAPTURE(moves[i])) { out.push_back(moves[i]); }
    }
    return out;
  }

  // The legal promotions of this position that take nothing, all four pieces
  // of each: the moves S131's filter keeps the queen of.
  static std::vector<move_t> legal_quiet_promotions(const std::string& fen)
  {
    REQUIRE(load_FEN(fen, &game));

    move_t moves[MAX_MOVES];
    const size_t count = legal_moves(&game, moves);

    std::vector<move_t> out;
    for (size_t i = 0; i < count; ++i) {
      if (MOVE_PROMOTED(moves[i]) && !MOVE_CAPTURE(moves[i])) {
        out.push_back(moves[i]);
      }
    }
    return out;
  }

  // Whether the move checks, asked the way negamax_at asks it: after the
  // move is made.
  static bool gives_check(move_t move)
  {
    REQUIRE(make_move(&game, move));
    const bool check = is_check(&game);
    unmake_move(&game);
    return check;
  }

  // Whether S015's exchange gate would let the capture through. A case that
  // asserts "searched" is only about futility if the gate would not have
  // dropped the move on its own.
  static bool survives_see_gate(move_t move)
  {
    return capture_cannot_lose(&game.board, move) ||
           see_ge(&game.board, move, 0);
  }

  // One pawn capture, not a check, surviving the exchange gate.
  static const char* PAWN_TAKES_PAWN = "4k3/8/8/3p4/4P3/8/8/4K3 w - - 0 1";

  static void require_pawn_takes_pawn_premise()
  {
    const std::vector<move_t> captures = legal_captures(PAWN_TAKES_PAWN);
    REQUIRE_EQ(captures.size(), 1);
    REQUIRE_FALSE(MOVE_PROMOTED(captures[0]));
    REQUIRE_FALSE(MOVE_EN_PASSANT(captures[0]));
    REQUIRE_FALSE(is_check(&game));
    REQUIRE_FALSE(gives_check(captures[0]));
    REQUIRE(survives_see_gate(captures[0]));
  }

  TEST_CASE_FIXTURE(search_fixture_t,
                    "a capture that cannot reach alpha is skipped and its best "
                    "case is the node's value")
  {
    REQUIRE_EQ(QS_FUTILITY, 1);
    require_pawn_takes_pawn_premise();

    const int margin = QS_FUTILITY_MARGIN;
    const int victim = search_qs_futility_value_probe(B_PAWN);
    REQUIRE(victim > 0);

    REQUIRE(load_FEN(PAWN_TAKES_PAWN, &game));
    const int cheap = evaluate_cheap(&game.board);

    // One above the capture's best case.
    const int alpha = cheap + LAZY_EVAL_MARGIN + margin + victim + 1;
    const int beta = alpha + 1000;
    const int stand_pat = lazy_stand_pat(PAWN_TAKES_PAWN, alpha, beta);
    const int futility_value = stand_pat + margin + victim;
    REQUIRE(futility_value < alpha);

    const qs_run_t run = qs_run(PAWN_TAKES_PAWN, alpha, beta);

    // The capture was never made: the root is the only node entered.
    CHECK_EQ(run.nodes, 1);

    // And the fail-soft raise. Quiescence is fail-soft, so a skipped move's
    // best case is a claim about what the node could have reached; dropping it
    // returns the stand pat, a bound lower than the node has any right to
    // report. margin + victim is not zero, so the two are told apart.
    CHECK_EQ(run.score, futility_value);
    CHECK(run.score > stand_pat);
  }

  TEST_CASE_FIXTURE(search_fixture_t,
                    "a capture that can reach alpha is searched")
  {
    require_pawn_takes_pawn_premise();

    const int margin = QS_FUTILITY_MARGIN;
    const int victim = search_qs_futility_value_probe(B_PAWN);

    REQUIRE(load_FEN(PAWN_TAKES_PAWN, &game));
    const int cheap = evaluate_cheap(&game.board);

    // One below the capture's best case: the test is `<= alpha`, so this is
    // the nearest window at which the move must still be searched.
    const int alpha = cheap + LAZY_EVAL_MARGIN + margin + victim - 1;
    const int beta = alpha + 1000;
    const int stand_pat = lazy_stand_pat(PAWN_TAKES_PAWN, alpha, beta);
    REQUIRE(stand_pat + margin + victim > alpha);

    CHECK(qs_run(PAWN_TAKES_PAWN, alpha, beta).nodes >= 2);
  }

  // A capturing promotion is priced by far more than its victim: the pawn
  // becomes a queen. Victim-only arithmetic would under-price it by
  // queen-minus-pawn, and a promotion is the published bug site of this very
  // rule (the step file's section 1). So it is exempt, before any arithmetic.
  TEST_CASE_FIXTURE(search_fixture_t,
                    "a capturing promotion below the threshold is searched")
  {
    const std::string fen = "r7/1P5k/8/8/8/8/8/4K3 w - - 0 1";

    const std::vector<move_t> captures = legal_captures(fen);
    REQUIRE_FALSE(captures.empty());
    for (const move_t move : captures) {
      REQUIRE(MOVE_PROMOTED(move));
      REQUIRE_EQ(game.board.squares[MOVE_TO(move)], B_ROOK);
      REQUIRE_FALSE(gives_check(move));
      REQUIRE(survives_see_gate(move));
    }

    // Since S131 quiescence also searches a promotion to a queen that takes
    // nothing, and one the exchange gate let through would be a child of its
    // own: the count below would then hold with every capturing promotion
    // skipped. The engine's answer on this board: the pawn's push, b7b8, is
    // four promotions that take nothing, and the gate declines every one of
    // them -- the a8 rook takes whatever arrives on b8, see -100 -- so a child
    // here is a capturing promotion's.
    const std::vector<move_t> quiet = legal_quiet_promotions(fen);
    REQUIRE_EQ(quiet.size(), 4);
    for (const move_t move : quiet) {
      REQUIRE_FALSE(survives_see_gate(move));
    }

    const int margin = QS_FUTILITY_MARGIN;
    const int victim = search_qs_futility_value_probe(B_ROOK);

    REQUIRE(load_FEN(fen, &game));
    const int cheap = evaluate_cheap(&game.board);

    // Above every capture's victim-only best case, so without the exemption
    // every one of them would be skipped.
    const int alpha = cheap + LAZY_EVAL_MARGIN + margin + victim + 1;
    const int beta = alpha + 1000;
    const int stand_pat = lazy_stand_pat(fen, alpha, beta);
    REQUIRE(stand_pat + margin + victim < alpha);

    const qs_run_t run = qs_run(fen, alpha, beta);
    CHECK(run.nodes >= 2);

    // And the move the node settled on is a capturing promotion: the root's
    // own entry names it, whatever else the filter kept.
    const tt_entry_t* entry = tt_get_entry(&tt, &game.board);
    REQUIRE(entry != nullptr);
    CHECK(MOVE_CAPTURE(entry->best_move));
    CHECK(MOVE_PROMOTED(entry->best_move));
  }

  // In check the side to move may not stand pat and every evasion is
  // searched. Here the one legal evasion is a capture far below alpha, so a
  // futility test run in check would skip it, leave `legal_moves` at zero and
  // report a mate in a position with a legal reply.
  TEST_CASE_FIXTURE(search_fixture_t,
                    "futility does not skip an evasion while in check")
  {
    const std::string fen = "4k3/8/8/8/8/8/4q3/4K3 w - - 0 1";

    REQUIRE(load_FEN(fen, &game));
    REQUIRE(is_check(&game));

    move_t moves[MAX_MOVES];
    const size_t count = legal_moves(&game, moves);
    REQUIRE_EQ(count, 1);
    REQUIRE(MOVE_CAPTURE(moves[0]));
    REQUIRE_FALSE(MOVE_PROMOTED(moves[0]));
    REQUIRE_FALSE(gives_check(moves[0]));

    const int margin = QS_FUTILITY_MARGIN;
    const int victim = search_qs_futility_value_probe(B_QUEEN);
    const int cheap = evaluate_cheap(&game.board);

    const int alpha = cheap + LAZY_EVAL_MARGIN + margin + victim + 1;
    const int beta = alpha + 1000;
    const int stand_pat = lazy_stand_pat(fen, alpha, beta);
    REQUIRE(stand_pat + margin + victim < alpha);

    const qs_run_t run = qs_run(fen, alpha, beta);

    // Not a mate: a legal evasion exists. The engine's own dead-position rule
    // scores the one it leads to, which is why the node count cannot carry
    // this case and the score does.
    CHECK(run.score > -QS_MATE_MIN_LOCAL);
  }

  // A capture that gives check is forcing, and a stand pat says nothing about
  // a line the opponent has no choice in -- the same exemption S091 put on
  // the main search's capture rule. Asked by make / is_check / unmake, and
  // only of a capture the test would otherwise skip.
  TEST_CASE_FIXTURE(search_fixture_t,
                    "a capture that gives check below the threshold is "
                    "searched")
  {
    const std::string fen = "4k3/8/8/4p3/8/8/8/K3R3 w - - 0 1";

    const std::vector<move_t> captures = legal_captures(fen);
    REQUIRE_EQ(captures.size(), 1);
    REQUIRE_FALSE(MOVE_PROMOTED(captures[0]));
    REQUIRE_EQ(game.board.squares[MOVE_TO(captures[0])], B_PAWN);
    REQUIRE(gives_check(captures[0]));
    REQUIRE(survives_see_gate(captures[0]));

    const int margin = QS_FUTILITY_MARGIN;
    const int victim = search_qs_futility_value_probe(B_PAWN);

    REQUIRE(load_FEN(fen, &game));
    const int cheap = evaluate_cheap(&game.board);

    const int alpha = cheap + LAZY_EVAL_MARGIN + margin + victim + 1;
    const int beta = alpha + 1000;
    const int stand_pat = lazy_stand_pat(fen, alpha, beta);
    REQUIRE(stand_pat + margin + victim < alpha);

    CHECK(qs_run(fen, alpha, beta).nodes >= 2);
  }

  // En passant lands on an empty square: the pawn it takes is beside it. A
  // victim read from the target square prices the capture at nothing, and
  // with alpha between the futility base and base plus a pawn that prunes a
  // capture the rule must search.
  TEST_CASE_FIXTURE(search_fixture_t,
                    "an en passant capture is priced at the pawn it takes")
  {
    const std::string fen = "4k3/8/8/3pP3/8/8/8/4K3 w - d6 0 1";

    const std::vector<move_t> captures = legal_captures(fen);
    REQUIRE_EQ(captures.size(), 1);
    REQUIRE(MOVE_EN_PASSANT(captures[0]));
    REQUIRE_EQ(game.board.squares[MOVE_TO(captures[0])], EMPTY);
    REQUIRE_FALSE(gives_check(captures[0]));
    REQUIRE(survives_see_gate(captures[0]));

    const int margin = QS_FUTILITY_MARGIN;
    const int victim = search_qs_futility_value_probe(B_PAWN);
    REQUIRE_EQ(search_qs_futility_value_probe(EMPTY), 0);

    REQUIRE(load_FEN(fen, &game));
    const int cheap = evaluate_cheap(&game.board);

    const int alpha = cheap + LAZY_EVAL_MARGIN + margin + victim / 2;
    const int beta = alpha + 1000;
    const int stand_pat = lazy_stand_pat(fen, alpha, beta);
    const int futility_base = stand_pat + margin;
    REQUIRE(futility_base <= alpha);
    REQUIRE(futility_base + victim > alpha);

    CHECK(qs_run(fen, alpha, beta).nodes >= 2);
  }

  // The fold is an upper-bound claim, never a lower one. Where the stand pat
  // was raised by a planted lower bound (S130), the floor's claim is "at
  // least this"; a skipped capture's best case above it is not a line anyone
  // searched, so storing it with the floor's lower-bound type would certify a
  // value nothing established. The node fails low, so what it stores is an
  // upper bound.
  TEST_CASE_FIXTURE(search_fixture_t,
                    "a folded futility value is stored as an upper bound")
  {
    require_pawn_takes_pawn_premise();

    const int margin = QS_FUTILITY_MARGIN;
    const int victim = search_qs_futility_value_probe(B_PAWN);

    REQUIRE(load_FEN(PAWN_TAKES_PAWN, &game));
    const int cheap = evaluate_cheap(&game.board);

    // A lower bound one above the stand pat the window gives, so it raises
    // the stand pat and does not answer the node (it is below beta).
    const int planted = cheap + LAZY_EVAL_MARGIN + 1;
    const int alpha = planted + margin + victim + 1;
    const int beta = alpha + 1000;
    REQUIRE_EQ(lazy_stand_pat(PAWN_TAKES_PAWN, alpha, beta), planted - 1);

    static std::atomic_bool never_stop = false;
    never_stop = false;

    tt_reset(&tt);
    tt_new_search(&tt);
    REQUIRE(load_FEN(PAWN_TAKES_PAWN, &game));
    tt_store_entry(&tt, &game.board, TT_DEPTH_QS, planted, TT_BETA_NODE, 0,
                   TT_EVAL_NONE);

    search_state_t state = {};
    state.tt = &tt;
    state.stop = &never_stop;

    const int score = quiescence(alpha, beta, 0, 0, &game, &state);

    // The capture was skipped and its best case, from the raised stand pat,
    // is the value.
    REQUIRE_EQ(state.explored_nodes, 1);
    REQUIRE_EQ(score, planted + margin + victim);

    const tt_entry_t* entry = tt_get_entry(&tt, &game.board);
    REQUIRE(entry != nullptr);
    CHECK_EQ(entry->score, score);
    CHECK_EQ(entry->type, TT_ALPHA_NODE);
  }
}


// Quiet queen promotions in quiescence, S131. Out of check quiescence searches
// every capture and every promotion to a queen, the ones that take nothing
// included; the three underpromotions that take nothing stay out, and a
// promotion that takes something is searched as the capture it is.
//
// Every move list, check status, exchange value and evaluation below is the
// engine's own answer (the CHESS rule), and every node count is derived from
// them rather than read off a run: `explored_nodes` counts quiescence entries,
// so 1 is the root alone, and each move searched adds exactly one when the
// position it leaves is a leaf -- not in check, not a dead board, nothing to
// capture -- which each case asserts before it counts. Which move was
// searched is read from the table: every child these boards enter writes an
// entry of its own (`entered` below), so a case names the move it means
// rather than inferring it from a count.
//
// Mutants: tools/mutants/S131_quiet_queen_promotions.py, each killed by the
// case its row names.
TEST_SUITE("search: quiescence promotions")
{
  static constexpr int QP_INF = 10000000;

  // A pawn a step from queening, with nothing for either side to take. The
  // second white pawn is there so that no promotion leaves a dead board: with
  // it gone, a7a8b and a7a8n would leave a lone minor against a bare king, and
  // quiescence scores such a move a draw without entering its child (S210), so
  // the four promotions would not each cost one node when searched.
  static const char* QUIET_QUEENING = "8/P6k/8/8/8/8/7P/K7 w - - 0 1";

  // A pawn whose square ahead is blocked, so every promotion it has captures.
  static const char* CAPTURE_QUEENING = "rn5k/1P6/8/8/8/8/8/2K5 w - - 0 1";

  struct qp_run_t
  {
    int score;
    uint64_t nodes;
    move_t stored_move;  // the root's own entry's move, 0 if it stored none
  };

  // quiescence() from a cold table with the node count and the move the root
  // stored, which is the move that beat its stand pat.
  static qp_run_t qp_run(const std::string& fen, int alpha, int beta)
  {
    REQUIRE_MESSAGE(load_FEN(fen, &game), ("FEN: " + fen));

    static std::atomic_bool never_stop = false;
    never_stop = false;

    tt_reset(&tt);
    tt_new_search(&tt);

    search_state_t state = {};
    state.tt = &tt;
    state.stop = &never_stop;

    const int score = quiescence(alpha, beta, 0, 0, &game, &state);
    const tt_entry_t* entry = tt_get_entry(&tt, &game.board);
    return {score, state.explored_nodes,
            (entry != nullptr) ? entry->best_move : 0};
  }

  // The legal promotions of the position loaded in `game` that take nothing,
  // in generator order.
  static std::vector<move_t> quiet_promotions()
  {
    move_t moves[MAX_MOVES];
    const size_t count = legal_moves(&game, moves);

    std::vector<move_t> out;
    for (size_t i = 0; i < count; ++i) {
      if (MOVE_PROMOTED(moves[i]) && !MOVE_CAPTURE(moves[i])) {
        out.push_back(moves[i]);
      }
    }
    return out;
  }

  static size_t count_legal_captures()
  {
    move_t moves[MAX_MOVES];
    const size_t count = legal_moves(&game, moves);

    size_t captures = 0;
    for (size_t i = 0; i < count; ++i) {
      if (MOVE_CAPTURE(moves[i])) { captures++; }
    }
    return captures;
  }

  // Whether S015's exchange gate lets the move through, asked the way the
  // filter loop asks it.
  static bool survives_see_gate(move_t move)
  {
    return capture_cannot_lose(&game.board, move) ||
           see_ge(&game.board, move, 0);
  }

  // Quiescence enters the position the move leaves at all: it is not a dead
  // board, which the search loop would score a draw without a child (S210).
  static void require_entered_after(move_t move)
  {
    REQUIRE(make_move(&game, move));
    const bool dead = is_insufficient_material(&game.board);
    unmake_move(&game);

    REQUIRE_FALSE(dead);
  }

  // And is one quiescence node there and no more: the side to move is not in
  // check and has nothing to capture or promote, so it stands pat.
  static void require_leaf_after(move_t move)
  {
    require_entered_after(move);

    move_t moves[MAX_MOVES];

    REQUIRE(make_move(&game, move));
    const bool check = is_check(&game);
    const size_t noisy = generate_captures(game_tables(), &game.board, moves);
    unmake_move(&game);

    REQUIRE_FALSE(check);
    REQUIRE_EQ(noisy, 0);
  }

  static move_t promotion_to(const std::vector<move_t>& moves,
                             promotion_t piece)
  {
    for (const move_t move : moves) {
      if (MOVE_PROMOTED(move) == piece) { return move; }
    }
    return 0;
  }

  // Whether the run just made entered the position `move` leaves, asked with
  // the root loaded. Every node quiescence enters on these boards writes its
  // own entry before it returns -- at a stand-pat cutoff, at a move's cutoff
  // or at the end -- none aborts or reaches the depth cap, and qp_run()
  // clears the table first: so an entry for that position is its child's, and
  // no entry is a child never entered.
  static bool entered(move_t move)
  {
    REQUIRE(make_move(&game, move));
    const bool found = tt_get_entry(&tt, &game.board) != nullptr;
    unmake_move(&game);
    return found;
  }

  // QUIET_QUEENING's four promotions, each asserted to be a legal move that
  // takes nothing, gives no check, passes the exchange gate and leaves a leaf:
  // so the filter is the only thing that decides whether each one is searched,
  // and each one it admits costs exactly one node.
  static std::vector<move_t> require_quiet_queening_premise()
  {
    REQUIRE(load_FEN(QUIET_QUEENING, &game));
    REQUIRE_FALSE(is_check(&game));
    REQUIRE_EQ(count_legal_captures(), 0);

    const std::vector<move_t> promotions = quiet_promotions();
    REQUIRE_EQ(promotions.size(), 4);

    for (const move_t move : promotions) {
      REQUIRE(survives_see_gate(move));
      require_leaf_after(move);
    }
    return promotions;
  }

  // The class this step admits. White has nothing to capture and a pawn a
  // step from queening, on a square nothing of Black's attacks, so the
  // exchange gate has nothing to decline. Before S131 the filter dropped all
  // four promotions here and quiescence stood pat on evaluate(): one node,
  // the static score, no move stored.
  //
  // Not read off the board (CLAUDE.md): python-chess reports `is_valid()
  // True`, `is_check() False`, 9 legal moves, no capture and the promotions
  // a7a8q, a7a8r, a7a8b and a7a8n; stockfish at depth 22 through python-chess
  // answers a7a8q, mate in 9, and the Syzygy tablebase calls the root a win
  // for White that a7a8q keeps. Recorded so nobody reads more into the case
  // than it asserts: what quiescence searches, never which move is best.
  TEST_CASE_FIXTURE(search_fixture_t,
                    "a queen promotion that takes nothing is searched")
  {
    REQUIRE_EQ(QS_QUEEN_PROMOTIONS, 1);

    const std::vector<move_t> promotions = require_quiet_queening_premise();
    const move_t queen = promotion_to(promotions, TO_QUEEN);
    REQUIRE(queen != 0);

    REQUIRE(load_FEN(QUIET_QUEENING, &game));
    const int static_score = evaluate(&game.board);

    const qp_run_t run = qp_run(QUIET_QUEENING, -QP_INF, QP_INF);

    // The queen's child was entered: the table holds the entry it wrote. Only
    // the queen is asked about here. That nothing else was searched is the
    // next case's claim, so the exact count this case used to carry is split
    // between the two: at least the root and this child here, at most that
    // there.
    CHECK(entered(queen));
    CHECK(run.nodes >= 1 + 1);

    // The promotion beat the stand pat, so the node reports more than the
    // static score and stores the move that did it.
    CHECK(run.score > static_score);
    CHECK_EQ(run.stored_move, queen);
  }

  // The other three stay out, and the premise is what makes that separable:
  // each is legal, takes nothing, passes the exchange gate and leaves a leaf,
  // so a filter that admitted one would enter its child, which would write
  // its entry, and would count a node more than the root and the queen's
  // child. Asked of the three and of nothing else: a filter that dropped the
  // queen as well leaves this case green, and is the admission case's to see.
  //
  // The separation is by each move's own child and not by the exchange gate,
  // because the gate does not tell the pieces apart: see_ge()'s answer for an
  // underpromotion that takes nothing equalled its queen twin's on every one
  // of the 149334 that reached the filter loop over the bench positions at
  // depths 12 and 14 and the search_bench positions at 12
  // (.tuning/coord/S131_underpromotion_gate.txt), so no board was found on
  // which the gate declines the queen and passes an underpromotion.
  TEST_CASE_FIXTURE(search_fixture_t,
                    "an underpromotion that takes nothing is not searched")
  {
    REQUIRE_EQ(QS_QUEEN_PROMOTIONS, 1);

    const std::vector<move_t> promotions = require_quiet_queening_premise();
    const std::vector<move_t> under = {promotion_to(promotions, TO_ROOK),
                                       promotion_to(promotions, TO_BISHOP),
                                       promotion_to(promotions, TO_KNIGHT)};
    for (const move_t move : under) {
      REQUIRE(move != 0);
    }

    const qp_run_t run = qp_run(QUIET_QUEENING, -QP_INF, QP_INF);

    for (const move_t move : under) {
      CHECK_FALSE_MESSAGE(entered(move), print_move(move));
    }

    // And the count agrees: every move this board generates is one of the
    // four promotions, so at most the root and the queen's child.
    CHECK(run.nodes <= 1 + 1);
  }

  // A promotion that takes something passes the filter as a capture, all four
  // pieces, and the queen test must not become a second condition on it.
  // Every promotion CAPTURE_QUEENING has is a capture: four of them, each
  // passing the exchange gate and leaving a leaf.
  //
  // Not read off the board (CLAUDE.md): python-chess reports `is_valid()
  // True`, `is_check() False`, 9 legal moves of which 4 are captures, the four
  // b7a8 promotions; stockfish at depth 22 answers b7a8q, mate in 12.
  TEST_CASE_FIXTURE(search_fixture_t,
                    "a promotion that takes something is searched as a "
                    "capture")
  {
    REQUIRE(load_FEN(CAPTURE_QUEENING, &game));
    REQUIRE_FALSE(is_check(&game));

    move_t moves[MAX_MOVES];
    const size_t count = legal_moves(&game, moves);

    size_t captures = 0;
    for (size_t i = 0; i < count; ++i) {
      if (!MOVE_CAPTURE(moves[i])) {
        REQUIRE_FALSE(MOVE_PROMOTED(moves[i]));
        continue;
      }
      REQUIRE(MOVE_PROMOTED(moves[i]));
      REQUIRE(survives_see_gate(moves[i]));
      require_leaf_after(moves[i]);
      captures++;
    }
    REQUIRE_EQ(captures, 4);

    // The root and one child per capturing promotion, whatever the switch
    // says about the promotions that take nothing: there are none here.
    CHECK_EQ(qp_run(CAPTURE_QUEENING, -QP_INF, QP_INF).nodes, 1 + captures);
  }

  // A queen promotion that takes nothing meets S015's exchange gate as a
  // capture does and reaches see_ge(), capture_cannot_lose() answering false
  // on an empty target; this pins the gate's reach and not the position's
  // verdict. The e8 rook defends a8, so the engine's own exchange evaluation
  // prices a7a8q below zero -- the promotion's +800 on see_value's scale, less
  // the queen the rook takes, is -100 -- and the gate declines it: one node,
  // the static score. Whether the gate should decline it is S022's question
  // and is excluded from this step.
  //
  // Not read off the board (CLAUDE.md): python-chess reports `is_valid()
  // True`, `is_check() False`, 7 legal moves, no capture and the same four
  // promotions. The Syzygy tablebase calls the root lost for White whatever
  // it plays, and stockfish at depth 22 through python-chess answers a1b2,
  // or mate in 15 against White with a7a8q as its only root move -- the step
  // file's reading on 2026-08-19 was a7a8q. None of that is asserted.
  TEST_CASE_FIXTURE(search_fixture_t,
                    "the exchange gate declines a queen promotion onto a "
                    "defended square")
  {
    REQUIRE_EQ(QS_QUEEN_PROMOTIONS, 1);

    const std::string fen = "4r3/P6k/8/8/8/8/8/K7 w - - 0 1";

    REQUIRE(load_FEN(fen, &game));
    REQUIRE_FALSE(is_check(&game));
    REQUIRE_EQ(count_legal_captures(), 0);

    const move_t queen = promotion_to(quiet_promotions(), TO_QUEEN);
    REQUIRE(queen != 0);

    // The filter admits it, and were the gate to let it through its child
    // would be entered and the count would be at least 2: so a count of one is
    // the gate's decision and nothing else's.
    require_entered_after(queen);
    REQUIRE_FALSE(capture_cannot_lose(&game.board, queen));
    REQUIRE(see(&game.board, queen) < 0);
    REQUIRE_FALSE(see_ge(&game.board, queen, 0));

    const int static_score = evaluate(&game.board);
    const qp_run_t run = qp_run(fen, -QP_INF, QP_INF);

    CHECK_EQ(run.nodes, 1);
    CHECK_EQ(run.score, static_score);
  }

  // S112's futility test exempts every promotion before it prices a victim,
  // and this is the class that exemption was written for: a queen promotion
  // that takes nothing arrives with no victim at all, so priced as a capture
  // its best case is the futility base alone, and an alpha above that base
  // would skip it. The window is built the way S112's own cases build theirs,
  // from the engine's numbers: an alpha far enough above the cheap score that
  // evaluate_lazy() takes its alpha-side shortcut, so the stand pat is `cheap
  // + LAZY_EVAL_MARGIN` exactly, and one above that plus the margin.
  //
  // S112's "a capturing promotion below the threshold is searched" holds the
  // same exemption for a promotion that takes something, and a narrower
  // exemption -- promotions that capture -- would leave it green; this case is
  // the one that sees the class S131 admits.
  TEST_CASE_FIXTURE(search_fixture_t,
                    "futility does not skip a queen promotion that takes "
                    "nothing")
  {
    REQUIRE_EQ(QS_FUTILITY, 1);
    REQUIRE_EQ(QS_QUEEN_PROMOTIONS, 1);

    const std::vector<move_t> promotions = require_quiet_queening_premise();
    const move_t queen = promotion_to(promotions, TO_QUEEN);
    REQUIRE(queen != 0);

    REQUIRE(load_FEN(QUIET_QUEENING, &game));
    const int cheap = evaluate_cheap(&game.board);

    const int alpha = cheap + LAZY_EVAL_MARGIN + QS_FUTILITY_MARGIN + 1;
    const int beta = alpha + 1000;

    bool exact = true;
    const int stand_pat = evaluate_lazy(&game.board, alpha, beta, &exact);
    REQUIRE_FALSE(exact);
    REQUIRE_EQ(stand_pat, cheap + LAZY_EVAL_MARGIN);

    // Priced as a capture of the empty square it lands on, its best case is
    // at or below alpha: absent the exemption the test would skip it.
    const int as_a_capture =
        stand_pat + QS_FUTILITY_MARGIN + search_qs_futility_value_probe(EMPTY);
    REQUIRE(as_a_capture <= alpha);

    // And the skip would not be rescued by the gives-check exemption: the
    // leaf premise above has the side to move there not in check. So the
    // queen's child being entered is the promotion exemption's doing.
    const qp_run_t run = qp_run(QUIET_QUEENING, alpha, beta);
    CHECK(entered(queen));
    CHECK(run.nodes >= 1 + 1);
  }


#ifdef CHESSO_TUNE
  // THE SWITCH'S OWN OFF VALUE, DEC-215, and the only build that can drive it.
  // `QsQueenPromotions` is a compiled constant in the release build, so a case
  // there cannot turn the class off; in the tune build it is a variable and
  // `search_param_set` is the setter the tuner uses. Both builds run this file
  // and the gate runs both (DEC-118), so the off value is held by a case in
  // the build that can hold it and by a bench equality in the build that
  // cannot: the tune build at 0 prints the parent commit's total with all
  // eight `bestmove` replies identical.
  //
  // The restorer is not decoration: doctest runs a binary's cases in one
  // process, so a parameter left at 0 by a failing assertion would switch the
  // class off for every case after this one. It puts back the value it found
  // and not a literal 1, S132's pattern: were the shipped default ever to
  // move, a restorer writing 1 would turn the class on for every tune case
  // after this one instead.
  //
  // Mutation: V04_switch_inverted is killed in the release build by "a queen
  // promotion that takes nothing is searched"; V05_switch_ignored is
  // equivalent there at the shipped 1 and killed here.
  TEST_CASE_FIXTURE(search_fixture_t,
                    "no promotion that takes nothing is searched at the "
                    "switch's off value")
  {
    const int found = QS_QUEEN_PROMOTIONS;

    struct restore_t
    {
      int value;
      ~restore_t() { search_param_set("QsQueenPromotions", value); }
    } restore{found};

    const std::vector<move_t> promotions = require_quiet_queening_premise();
    const move_t queen = promotion_to(promotions, TO_QUEEN);
    REQUIRE(queen != 0);

    // The control: at the shipped value this exact drive searches the queen.
    REQUIRE_EQ(QS_QUEEN_PROMOTIONS, 1);
    const qp_run_t on = qp_run(QUIET_QUEENING, -QP_INF, QP_INF);
    REQUIRE(entered(queen));
    REQUIRE(on.nodes >= 1 + 1);

    REQUIRE(search_param_set("QsQueenPromotions", 0));
    REQUIRE_EQ(QS_QUEEN_PROMOTIONS, 0);

    REQUIRE(load_FEN(QUIET_QUEENING, &game));
    const int static_score = evaluate(&game.board);
    const qp_run_t off = qp_run(QUIET_QUEENING, -QP_INF, QP_INF);

    // What the tree before S131 does: nothing searched, the static score, no
    // move stored.
    CHECK_EQ(off.nodes, 1);
    CHECK_FALSE(entered(queen));
    CHECK_EQ(off.score, static_score);
    CHECK_EQ(off.stored_move, 0);

    // And a promotion that takes something is still a capture at 0.
    CHECK_EQ(qp_run(CAPTURE_QUEENING, -QP_INF, QP_INF).nodes, 1 + 4);

    // Put back and the putting back checked; the restorer covers the paths a
    // failed REQUIRE leaves by.
    REQUIRE(search_param_set("QsQueenPromotions", found));
    REQUIRE_EQ(QS_QUEEN_PROMOTIONS, found);
  }
#endif
}


// The rule that lets quiescence share one table with the main search: an
// entry written by quiescence is stored below every depth the main search can
// ask for, so it answers quiescence and nothing else. S094.
TEST_SUITE("search: quiescence transposition entries")
{
  // MATE_MAX and MATE_MIN are search.cpp's, not exported, and the numbers are
  // pinned here rather than shared so that a change to either is a visible
  // disagreement instead of a silent agreement.
  static constexpr int MATE_MAX_LOCAL = 49000;
  static constexpr int MATE_MIN_LOCAL = 48000;

  TEST_CASE("a main-search node at depth 1 does not cut on a quiescence entry")
  {
    tt_entry_t entry = {};
    entry.key = 0x1234ULL;
    entry.type = TT_PV_NODE;
    entry.score = 321;
    entry.generation = 1;

    int score = 0;

    // Precondition, and the whole reason the rest is not vacuous: the same
    // score in an entry the main search did write answers a depth 1 node. A
    // probe that answered nothing at all would satisfy the assertions below
    // without the depth rule existing.
    entry.depth = 1;
    REQUIRE(tt_entry_answers(&entry, 1, 3, -100, 100, &score));
    REQUIRE_EQ(score, 321);

    // The same entry, stored the way quiescence stores it. Depth 1 and depth
    // 0 are both main-search nodes: negamax probes before it decides to fall
    // into quiescence, so depth 0 is a probe the main search really makes.
    entry.depth = TT_DEPTH_QS;
    score = 0;
    REQUIRE_FALSE(tt_entry_answers(&entry, 1, 3, -100, 100, &score));
    REQUIRE_FALSE(tt_entry_answers(&entry, 0, 3, -100, 100, &score));
    REQUIRE_EQ(score, 0);

    // And quiescence, which asks for TT_DEPTH_QS, still reads it.
    REQUIRE(tt_entry_answers(&entry, TT_DEPTH_QS, 3, -100, 100, &score));
    REQUIRE_EQ(score, 321);
  }


  // Regression, S094. A mate with no legal reply is stored normalised as
  // exactly -MATE_MAX, "mated here", and the de-normalisation that turns it
  // back into a distance excluded that endpoint. Nothing reached it before
  // quiescence started storing, because the main search returns from a mated
  // node without storing anything.
  TEST_CASE("a mate stored at its own position reads back at the right ply")
  {
    tt_entry_t entry = {};
    entry.key = 0x2345ULL;
    entry.type = TT_PV_NODE;
    entry.depth = TT_DEPTH_QS;
    entry.generation = 1;

    // Precondition: one ply short of the endpoint is adjusted, so the case is
    // about the endpoint and not about de-normalisation being absent.
    entry.score = -(MATE_MAX_LOCAL - 1);
    int score = 0;
    REQUIRE(tt_entry_answers(&entry, TT_DEPTH_QS, 3, -100000, 100000, &score));
    REQUIRE_EQ(score, -(MATE_MAX_LOCAL - 1) + 3);

    entry.score = -MATE_MAX_LOCAL;
    score = 0;
    REQUIRE(tt_entry_answers(&entry, TT_DEPTH_QS, 3, -100000, 100000, &score));
    REQUIRE_EQ(score, -MATE_MAX_LOCAL + 3);

    entry.score = MATE_MAX_LOCAL;
    score = 0;
    REQUIRE(tt_entry_answers(&entry, TT_DEPTH_QS, 3, -100000, 100000, &score));
    REQUIRE_EQ(score, MATE_MAX_LOCAL - 3);
  }


  // The entry carries the static evaluation the node was scored with, and
  // carries it only where that number is the score rather than the bound the
  // lazy shortcut returns in its place. A bound is true on one side of one
  // window; the entry outlives the window. S094.
  TEST_CASE_FIXTURE(
      search_fixture_t,
      "a quiescence entry carries the static score, never a bound")
  {
    // White is a rook up with nothing to capture, so quiescence stands pat and
    // the number stored is the static evaluation of this position and nothing
    // else. The two anchors are the file-scope goldens, named there with the
    // script that re-derives them from the specification rather than reading
    // them off the engine.
    const std::string fen = "4k3/8/8/8/8/8/8/3RK3 w - - 0 1";

    REQUIRE(load_FEN(fen, &game));
    const int static_score = evaluate(&game.board);
    const int cheap_score = evaluate_cheap(&game.board);
    REQUIRE_EQ(static_score, QUIET_ROOK_EVAL);
    REQUIRE_EQ(cheap_score, QUIET_ROOK_EVAL_CHEAP);

    static std::atomic_bool never_stop = false;

    auto run = [&](int alpha, int beta) -> const tt_entry_t* {
      REQUIRE(load_FEN(fen, &game));
      never_stop = false;
      tt_reset(&tt);

      search_state_t state = {};
      state.tt = &tt;
      state.stop = &never_stop;

      quiescence(alpha, beta, 0, 0, &game, &state);

      return tt_get_entry(&tt, &game.board);
    };

    // A window wide enough that the shortcut cannot fire: the score is the
    // score, and it is what the entry holds.
    const tt_entry_t* wide = run(-10000, 10000);
    REQUIRE(wide != nullptr);
    REQUIRE_EQ(wide->eval, static_score);

    // The precondition for the other half, and without it the assertion below
    // would pass on a build where the shortcut never fires at all.
    REQUIRE(cheap_score - LAZY_EVAL_MARGIN >= 100);

    // Beta far enough below that the expensive terms are never computed. What
    // quiescence returned is a lower bound and not this position's score, so
    // there is nothing here worth recording.
    const tt_entry_t* narrow = run(0, 100);
    REQUIRE(narrow != nullptr);
    REQUIRE_EQ(narrow->type, TT_BETA_NODE);
    REQUIRE_EQ(narrow->eval, TT_EVAL_NONE);
  }


  // And the field is read rather than only written: quiescence stands pat on
  // the number the entry carries instead of computing one of its own. S094.
  TEST_CASE_FIXTURE(search_fixture_t,
                    "quiescence stands pat on the stored static score")
  {
    // Nothing to capture, so the value quiescence returns is the stand pat and
    // nothing else. Same anchor as the case above.
    const std::string fen = "4k3/8/8/8/8/8/8/3RK3 w - - 0 1";

    static std::atomic_bool never_stop = false;

    auto run = [&]() -> int {
      REQUIRE(load_FEN(fen, &game));
      never_stop = false;

      search_state_t state = {};
      state.tt = &tt;
      state.stop = &never_stop;

      return quiescence(-10000, 10000, 0, 0, &game, &state);
    };

    REQUIRE(load_FEN(fen, &game));
    const int static_score = evaluate(&game.board);
    REQUIRE_EQ(static_score, QUIET_ROOK_EVAL);

    // Precondition: with nothing in the table quiescence works the number out
    // for itself. Without this the assertion below would pass on an engine
    // that answered 363 for some unrelated reason.
    tt_reset(&tt);
    tt_new_search(&tt);
    REQUIRE_EQ(run(), static_score);

    // Now an entry for this position carrying a static evaluation that is not
    // this position's. The stored *score* is different again and has to be
    // inert twice over, so that anything but 777 coming back has to have come
    // from the eval field: a lower bound of -9999 does not answer the node
    // against a beta of 10000, and it may not raise a stand pat of 777 either.
    //
    // It was an upper bound of -9999 until S130, which is inert on the first
    // count and not on the second: an upper bound below the static score is
    // exactly what the new substitution consumes, and this case answered -9999
    // instead of 363. Re-targeted rather than relaxed -- the assertion is the
    // same one, on an entry that still isolates the eval field.
    tt_reset(&tt);
    tt_new_search(&tt);

    REQUIRE(load_FEN(fen, &game));
    const int planted = static_score - 200;
    tt_store_entry(&tt, &game.board, TT_DEPTH_QS, -9999, TT_BETA_NODE, 0,
                   planted);

    REQUIRE_EQ(run(), planted);
  }


  // The score field is read too, and only in the direction its bound
  // certifies. A lower bound says the value is at least this, so it may raise
  // the stand pat and never lower it; an upper bound says at most, so it may
  // lower it and never raise it; an exact score is the value. Any other use
  // consumes a claim the entry never made. S130.
  //
  // The two cases that hold the wrong direction shut are the point of the
  // case, not padding: an inverted comparison leaves every node count and
  // every other suite green and leaks nothing but strength.
  TEST_CASE_FIXTURE(search_fixture_t,
                    "quiescence stands pat on the stored score where the bound "
                    "allows it")
  {
    // Nothing to capture and not in check, so what quiescence returns is the
    // stand pat and nothing else. Same anchor as the cases above.
    const std::string fen = "4k3/8/8/8/8/8/8/3RK3 w - - 0 1";

    static std::atomic_bool never_stop = false;

    // Planted after the wipe, which is why this is not the suite's quiesce()
    // helper: that one clears the table on the way in.
    auto plant = [&](int score, node_type_t type) {
      tt_reset(&tt);
      tt_new_search(&tt);
      REQUIRE(load_FEN(fen, &game));
      tt_store_entry(&tt, &game.board, TT_DEPTH_QS, score, type, 0,
                     TT_EVAL_NONE);
    };

    auto run = [&](int alpha, int beta) -> int {
      REQUIRE(load_FEN(fen, &game));
      never_stop = false;

      search_state_t state = {};
      state.tt = &tt;
      state.stop = &never_stop;

      return quiescence(alpha, beta, 0, 0, &game, &state);
    };

    REQUIRE(load_FEN(fen, &game));
    const int static_score = evaluate(&game.board);
    REQUIRE_EQ(static_score, QUIET_ROOK_EVAL);

    // The planted bounds, 15 above the stand pat and 85 below it. They were
    // written as 600 and 500 when the anchor read 585, and S124's mop-up,
    // shipped by S369, took the anchor past both to 820 (S369), and S126's
    // refit to 777; written from
    // the anchor, they move with it at every refit, the anchor being the golden
    // adocs/data/S192_anchors.py re-derives. Preconditions: one above the stand
    // pat, one below it and above the alpha of 0 the upper-bound legs use.
    const int above = QUIET_ROOK_EVAL + 15;
    const int below = QUIET_ROOK_EVAL - 85;
    REQUIRE(above > static_score);
    REQUIRE(below < static_score);
    REQUIRE(below > 0);

    // Precondition for every case below. With nothing planted the node works
    // the number out for itself, so any other answer came from the entry and
    // not from some unrelated property of the position.
    tt_reset(&tt);
    tt_new_search(&tt);
    REQUIRE_EQ(run(-10000, 10000), static_score);

    // A lower bound raises it. `above` is below beta, so the entry does not
    // answer the node outright and the number has to arrive through the stand
    // pat.
    plant(above, TT_BETA_NODE);
    CHECK_EQ(run(-10000, 10000), above);

    // And the raised number did not leak into the entry's static field. That
    // field is this position's static score; an improved stand pat is not one,
    // because it exists only where a bound held against this node's window and
    // the entry outlives the window. S094's semantics, unchanged by S130.
    const tt_entry_t* raised = tt_get_entry(&tt, &game.board);
    REQUIRE(raised != nullptr);
    CHECK_EQ(raised->score, above);
    CHECK_EQ(raised->eval, static_score);

    // And never the other way. A lower bound of `below` says the value is at
    // least that, which is no reason to believe it is only that.
    plant(below, TT_BETA_NODE);
    CHECK_EQ(run(-10000, 10000), static_score);

    // An upper bound lowers it. alpha is 0, so `below` is above it and the
    // entry again does not answer the node outright.
    plant(below, TT_ALPHA_NODE);
    CHECK_EQ(run(0, 10000), below);

    // And never the other way.
    plant(above, TT_ALPHA_NODE);
    CHECK_EQ(run(0, 10000), static_score);

    // An exact score is the value and replaces it. Today the probe answers
    // this node before a stand pat is ever computed, so the assertion is on
    // what comes back and not on which path served it -- it holds unchanged if
    // a later PV guard sends an exact entry down the stand-pat path instead.
    plant(above, TT_PV_NODE);
    CHECK_EQ(run(-10000, 10000), above);
  }


  // A stand pat is a positional claim, and the fail-soft paths below it hand
  // the number to the parent and store it. A mate distance entering there is a
  // mate no search ever found: this project's recurring bug, seen from the
  // side that invents one rather than the side that hides one. S130.
  TEST_CASE_FIXTURE(search_fixture_t,
                    "a mate score is never used as a stand pat")
  {
    const std::string fen = "4k3/8/8/8/8/8/8/3RK3 w - - 0 1";

    static std::atomic_bool never_stop = false;

    auto plant = [&](int score, node_type_t type) {
      tt_reset(&tt);
      tt_new_search(&tt);
      REQUIRE(load_FEN(fen, &game));
      tt_store_entry(&tt, &game.board, TT_DEPTH_QS, score, type, 0,
                     TT_EVAL_NONE);
    };

    auto run = [&]() -> int {
      REQUIRE(load_FEN(fen, &game));
      never_stop = false;

      search_state_t state = {};
      state.tt = &tt;
      state.stop = &never_stop;

      // Wide enough that neither planted score answers the node outright, so
      // each one reaches the stand pat and the band exclusion is the only
      // thing that can stop it.
      return quiescence(-100000, 100000, 0, 0, &game, &state);
    };

    REQUIRE(load_FEN(fen, &game));
    const int static_score = evaluate(&game.board);
    REQUIRE_EQ(static_score, QUIET_ROOK_EVAL);

    // A mating lower bound would raise the stand pat all the way to it, and
    // this node would report a mate it never searched for. Without the band
    // exclusion the answer here is 48995.
    plant(MATE_MAX_LOCAL - 5, TT_BETA_NODE);
    const int mating = run();
    CHECK_EQ(mating, static_score);
    CHECK(mating < MATE_MIN_LOCAL);

    // And the mirror: a mated upper bound would drag it down to -48995.
    plant(-(MATE_MAX_LOCAL - 5), TT_ALPHA_NODE);
    const int mated = run();
    CHECK_EQ(mated, static_score);
    CHECK(mated > -MATE_MIN_LOCAL);
  }


  // A node must never store a claim stronger than the weakest thing that
  // produced its value. Consuming a bound as the stand pat puts that bound
  // into the maximum the node takes, and the entry it writes has to carry the
  // bound out again -- otherwise a lower bound that only says `value >= s` is
  // written back as `value == s`, at the same key, over the entry that
  // certified it. S130, found by the coordinator before the first SPRT
  // finished, DEC-102.
  TEST_CASE_FIXTURE(search_fixture_t,
                    "a substituted stand pat is stored as the bound it is")
  {
    // Nothing to capture and not in check, so the value the node stores is the
    // stand pat and nothing else. Same anchor as the cases above.
    const std::string fen = "4k3/8/8/8/8/8/8/3RK3 w - - 0 1";

    static std::atomic_bool never_stop = false;

    auto plant = [&](int score, node_type_t type) {
      tt_reset(&tt);
      tt_new_search(&tt);
      REQUIRE(load_FEN(fen, &game));
      tt_store_entry(&tt, &game.board, TT_DEPTH_QS, score, type, 0,
                     TT_EVAL_NONE);
    };

    auto run = [&](int alpha, int beta) -> const tt_entry_t* {
      REQUIRE(load_FEN(fen, &game));
      never_stop = false;

      search_state_t state = {};
      state.tt = &tt;
      state.stop = &never_stop;

      quiescence(alpha, beta, 0, 0, &game, &state);

      return tt_get_entry(&tt, &game.board);
    };

    REQUIRE(load_FEN(fen, &game));
    const int static_score = evaluate(&game.board);
    REQUIRE_EQ(static_score, QUIET_ROOK_EVAL);

    // The planted bounds, from the anchor as in the case above (600 and 500
    // when it read 585; S369), with the same preconditions.
    const int above = QUIET_ROOK_EVAL + 15;
    const int below = QUIET_ROOK_EVAL - 85;
    REQUIRE(above > static_score);
    REQUIRE(below < static_score);
    REQUIRE(below > 0);

    // Precondition, and the whole reason the two assertions below are not
    // vacuous: with nothing planted this node stores its stand pat **exact**,
    // and that is correct -- the value of a quiescence node no capture
    // improves is the static score, by quiescence's own definition. So the
    // cases below are about the substitution and not about this site having
    // stopped storing exact scores.
    tt_reset(&tt);
    tt_new_search(&tt);
    const tt_entry_t* plain = run(-10000, 10000);
    REQUIRE(plain != nullptr);
    REQUIRE_EQ(plain->score, static_score);
    REQUIRE_EQ(plain->type, TT_PV_NODE);

    // A lower bound raised the stand pat, so all the node knows is that the
    // value is at least `above`. Storing exact would replace the very entry
    // that certified `>= above` with a flatter claim, at the same key and the
    // same depth, where every later quiescence probe answers from it outright.
    plant(above, TT_BETA_NODE);
    const tt_entry_t* raised = run(-10000, 10000);
    REQUIRE(raised != nullptr);
    CHECK_EQ(raised->score, above);
    CHECK_EQ(raised->type, TT_BETA_NODE);

    // The mirror, and this one is unconditional rather than incidental. An
    // upper-bound entry only reaches the stand pat when its score is above
    // alpha -- `tt_entry_answers()` would have answered the node otherwise --
    // so the value it caps the stand pat to is always above `alpha0`, and the
    // store's `best_value > alpha0` test therefore always chose exact.
    plant(below, TT_ALPHA_NODE);
    const tt_entry_t* capped = run(0, 10000);
    REQUIRE(capped != nullptr);
    CHECK_EQ(capped->score, below);
    CHECK_EQ(capped->type, TT_ALPHA_NODE);
  }


  // The third arm, and the one that is not symmetric. When a searched move
  // beats the substituted stand pat, the stand pat drops out of the maximum --
  // but only a *raised* one leaves nothing behind. A *lowered* one displaced a
  // static score that was higher than it, and that static score may be higher
  // than the winning move too, so the node's value is only bounded below.
  TEST_CASE_FIXTURE(search_fixture_t,
                    "a capped stand pat beaten by a capture is still a bound")
  {
    // One capture available, and it is what the engine plays here at depth 6.
    // The case asserts the shape of the store and never the worth of the move:
    // that a move produced the value, that it beat the planted cap, and what
    // the node is therefore allowed to claim.
    const std::string fen = "4k3/8/8/8/3q4/8/8/3RK3 w - - 0 1";

    static std::atomic_bool never_stop = false;

    REQUIRE(load_FEN(fen, &game));
    const int static_score = evaluate(&game.board);

    // Below the static score, so it caps, and above alpha, so the entry does
    // not answer the node outright. Derived from the position rather than
    // pinned, since nothing here depends on what the number is.
    const int planted = static_score - 1000;

    tt_reset(&tt);
    tt_new_search(&tt);
    REQUIRE(load_FEN(fen, &game));
    tt_store_entry(&tt, &game.board, TT_DEPTH_QS, planted, TT_ALPHA_NODE, 0,
                   TT_EVAL_NONE);

    never_stop = false;
    search_state_t state = {};
    state.tt = &tt;
    state.stop = &never_stop;
    quiescence(-100000, 100000, 0, 0, &game, &state);

    const tt_entry_t* entry = tt_get_entry(&tt, &game.board);
    REQUIRE(entry != nullptr);

    // Two preconditions. A move produced the value -- the store records one
    // only where a move beat the stand pat -- and that value is above the cap,
    // so the node really did take the maximum over a searched line rather than
    // over the planted number.
    REQUIRE_NE(entry->best_move, 0);
    REQUIRE(entry->score > planted);

    // The static score the cap displaced may still be higher than the line
    // that won, so the value is a lower bound and not the node's value.
    CHECK_EQ(entry->type, TT_BETA_NODE);
  }


  // Every case above searches a window wide enough that the lazy shortcut
  // cannot fire, so `static_eval` is the exact 777 in all of them and the
  // substitution is only ever measured against a static score. It is not
  // always one: where the probe carries no eval and the cheap score is already
  // a margin clear of the window, evaluate_lazy() returns `cheap +/-
  // LAZY_EVAL_MARGIN`, a bound. The audit verified the soundness argument for
  // substituting against that bound case by case and found nothing wrong with
  // it -- what it found was that no test reaches the input class, so a future
  // edit that reorders the lazy call and the substitution, or flips one
  // comparison on the bound path, stays green. The S106 failure class.
  // 2026-08-22_adversarial-F07, S164.
  TEST_CASE_FIXTURE(search_fixture_t,
                    "a stand pat that is itself a bound is still capped")
  {
    // Nothing to capture and not in check, so the value the node returns is
    // the stand pat and nothing else. Same anchor as the cases above.
    const std::string fen = "4k3/8/8/8/8/8/8/3RK3 w - - 0 1";

    static std::atomic_bool never_stop = false;

    // Narrow, and on the beta side: cheap is 814, so 814 - 300 = 514 is
    // already clear of a beta of 100 and the shortcut fires with a lower
    // bound. That is the whole point of the window -- every case above uses
    // (-10000, 10000), where neither test in evaluate_lazy() can pass.
    constexpr int ALPHA = 0;
    constexpr int BETA = 100;

    // Above alpha, so tt_entry_answers() does not answer the node outright and
    // the number has to arrive through the stand pat; below the lazy bound, so
    // the cap fires.
    constexpr int PLANTED = 200;

    auto run = [&]() -> int {
      REQUIRE(load_FEN(fen, &game));
      never_stop = false;

      search_state_t state = {};
      state.tt = &tt;
      state.stop = &never_stop;

      return quiescence(ALPHA, BETA, 0, 0, &game, &state);
    };

    REQUIRE(load_FEN(fen, &game));

    // The preconditions, and without them the assertions below are vacuous:
    // this window really does reach the shortcut, the number it hands back is
    // a bound and not the static score, and the planted score sits between
    // alpha and that bound.
    bool exact = true;
    const int lazy = evaluate_lazy(&game.board, ALPHA, BETA, &exact);
    REQUIRE_FALSE(exact);
    REQUIRE_EQ(evaluate_cheap(&game.board), QUIET_ROOK_EVAL_CHEAP);
    REQUIRE_EQ(lazy, QUIET_ROOK_EVAL_CHEAP - LAZY_EVAL_MARGIN);

    // GOLDEN (DEC-142): 514, the same number written out, so the line above
    // cannot pass by both sides moving together -- an assertion spelled only in
    // the symbols it is about asserts nothing (S028).
    // Re-derive: QUIET_ROOK_EVAL_CHEAP - LAZY_EVAL_MARGIN, today 814 - 300
    // (538, 813 - 275, until S126's refit moved both;
    // 303, 578 - 275, until S124's mop-up moved the cheap score;
    // 394, 578 - 184, until S122's margin moved it);
    // the first from python3 adocs/data/S192_anchors.py, case "rook on d1", the
    // second from src/search_params.hpp.
    // Moves legitimately on: a refit, and **also** an SPSA run or any step that
    // moves LAZY_EVAL_MARGIN. S039, which would have retired it with the
    // shortcut and the clamp, read H0 (record ca578de, revert 74d0adf), so it
    // stays.
    // Margin: exact. Property beside it: the REQUIRE_FALSE(exact) above, which
    // says the shortcut fired at all and carries no number.
    REQUIRE_EQ(lazy, 514);
    REQUIRE_NE(lazy, evaluate(&game.board));
    REQUIRE(PLANTED > ALPHA);
    REQUIRE(PLANTED < lazy);
    REQUIRE(PLANTED >= BETA);

    // Precondition: with nothing planted the node stands pat on the bound
    // itself, so anything other than 514 below came from the entry.
    tt_reset(&tt);
    tt_new_search(&tt);
    REQUIRE_EQ(run(), lazy);

    // An upper bound of 200 says the value is at most 200, which is less than
    // the 514 the shortcut established as a lower bound on the static score --
    // the two claims are about different things and both hold, the entry's
    // being the tighter one. So the cap applies to a stand pat that is itself
    // a bound, exactly as it applies to a static score.
    tt_reset(&tt);
    tt_new_search(&tt);
    REQUIRE(load_FEN(fen, &game));
    tt_store_entry(&tt, &game.board, TT_DEPTH_QS, PLANTED, TT_ALPHA_NODE, 0,
                   TT_EVAL_NONE);

    CHECK_EQ(run(), PLANTED);

    const tt_entry_t* entry = tt_get_entry(&tt, &game.board);
    REQUIRE(entry != nullptr);

    // 200 is still at or above beta, so the node fails high and stores a lower
    // bound. It is sound on this path for the same reason as on the static
    // one, and the reason is worth stating because `static_eval` is not exact
    // here: the shortcut certified `value >= 514`, the cap only lowered the
    // number to 200, and `value >= 200` follows. The eval field stays empty --
    // no exact static score was ever computed at this node, and S094's
    // semantics say only an exact one may be stored.
    CHECK_EQ(entry->score, PLANTED);
    CHECK_EQ(entry->type, TT_BETA_NODE);
    CHECK_EQ(entry->eval, TT_EVAL_NONE);
  }


  // The main search reads the same field. Reverse futility asked evaluate()
  // for a number the entry was already carrying on 9.8 % of the calls it made,
  // and none of them disagreed; it now reads the entry. S103.
  TEST_CASE_FIXTURE(search_fixture_t,
                    "reverse futility prunes on the stored static score")
  {
    // Nothing to capture and nothing in check, so what the node returns when
    // reverse futility fires is the static score minus the margin and nothing
    // else. Same anchor as the two cases above.
    const std::string fen = "4k3/8/8/8/8/8/8/3RK3 w - - 0 1";

    static std::atomic_bool never_stop = false;

    // Below beta by more than the margin at every value the case plants, so
    // the fail-high is never the thing under test. The node is not the root,
    // is not on the PV, is at RFP_MIN_PLY and is within RFP_MAX_DEPTH, which
    // is every guard the site carries.
    constexpr int DEPTH = 1;
    constexpr int BETA = 100;

    auto run = [&](bool is_pv) -> int {
      REQUIRE(load_FEN(fen, &game));
      never_stop = false;

      search_state_t state = {};
      state.tt = &tt;
      state.stop = &never_stop;

      return negamax(BETA - 1, BETA, DEPTH, RFP_MIN_PLY, &game, &state, 0,
                     is_pv);
    };

    REQUIRE(load_FEN(fen, &game));
    const int static_score = evaluate(&game.board);
    REQUIRE_EQ(static_score, QUIET_ROOK_EVAL);

    const int pruned = static_score - RFP_MARGIN * DEPTH;
    REQUIRE(pruned >= BETA);

    // Precondition: with nothing in the table the site works the number out
    // for itself, and the node returns the bound reverse futility argues for.
    tt_reset(&tt);
    tt_new_search(&tt);
    REQUIRE_EQ(run(false), pruned);

    // Second precondition, and the one that makes the number above reverse
    // futility's rather than the search's. The same node as a PV node is the
    // one place the site is not allowed to fire, and it does not return this.
    tt_reset(&tt);
    tt_new_search(&tt);
    REQUIRE_NE(run(true), pruned);

    // Now an entry for this position carrying a static evaluation that is not
    // this position's. Stored at TT_DEPTH_QS, which a depth 1 node may not cut
    // on, so anything but 777 - margin coming back has to have come from the
    // eval field.
    //
    // **S234 made the entry's score load-bearing here and the plant moved with
    // it.** This leg is about the eval field, and until that step the score
    // beside it was filler -- a TT_DEPTH_QS entry answers no depth-1 node
    // whatever it says -- so it read `-9999` under a `TT_ALPHA_NODE` bound.
    // Reverse futility is now decided on the node's estimate, and an upper
    // bound **below** the static score is one of the two entries that replace
    // it, so the old filler would have put -9999 into the margin and suppressed
    // the cutoff this leg exists to observe. Observed, not reasoned about: with
    // the old plant the leg returns 0 against the 300 asserted below.
    //
    // The score is now one point **above** the planted evaluation, which is an
    // upper bound the estimate rule refuses -- "an upper-bound entry above the
    // static score changes nothing" in tests/test_search.cpp's guards suite is
    // that branch's own case -- so this leg reads the eval field alone, as it
    // always did, and its assertion is unchanged.
    tt_reset(&tt);
    tt_new_search(&tt);

    REQUIRE(load_FEN(fen, &game));
    const int planted = static_score - 200;
    tt_store_entry(&tt, &game.board, TT_DEPTH_QS, planted + 1, TT_ALPHA_NODE, 0,
                   planted);

    const int planted_pruned = planted - RFP_MARGIN * DEPTH;
    REQUIRE(planted_pruned >= BETA);
    REQUIRE_EQ(run(false), planted_pruned);
  }


  // The main search now records the number it computed, and the field is no
  // longer overwritten with the sentinel by a node that has one. Both halves
  // were observed red: before S108 the main search passed TT_EVAL_NONE at
  // every node but a reverse futility one, and tt_store_entry() wrote it over
  // whatever the entry held.
  TEST_CASE_FIXTURE(search_fixture_t,
                    "a main-search store records this node's evaluation")
  {
    const std::string fen = "4k3/8/8/8/8/8/8/3RK3 w - - 0 1";

    static std::atomic_bool never_stop = false;

    REQUIRE(load_FEN(fen, &game));
    const int static_score = evaluate(&game.board);
    REQUIRE_EQ(static_score, QUIET_ROOK_EVAL);

    tt_reset(&tt);
    tt_new_search(&tt);

    // A PV node, which is the one place reverse futility may not fire, so the
    // node searches its moves and reaches the store at the bottom instead of
    // returning a bound from the top.
    auto run = [&]() {
      REQUIRE(load_FEN(fen, &game));
      never_stop = false;

      search_state_t state = {};
      state.tt = &tt;
      state.stop = &never_stop;

      negamax(-100000, 100000, 1, 1, &game, &state, 0, true);
    };

    run();

    const tt_entry_t* entry = tt_get_entry(&tt, &game.board);
    REQUIRE(entry != nullptr);
    CHECK_EQ(entry->eval, static_score);
  }


  // And it records it once. A node that recomputed instead of reading the
  // entry it already probed would store evaluate()'s number, so planting an
  // evaluation this position does not have is what tells the two apart -- the
  // same trick the reverse futility case above uses to prove the read.
  TEST_CASE_FIXTURE(search_fixture_t,
                    "a main-search node evaluates once and stores what it read")
  {
    const std::string fen = "4k3/8/8/8/8/8/8/3RK3 w - - 0 1";

    static std::atomic_bool never_stop = false;

    REQUIRE(load_FEN(fen, &game));
    const int static_score = evaluate(&game.board);

    tt_reset(&tt);
    tt_new_search(&tt);

    // Stored at TT_DEPTH_QS with a score that answers nothing, so the entry
    // reaches the node as an evaluation and never as a cutoff.
    const int planted = static_score - 200;
    REQUIRE_NE(planted, static_score);
    tt_store_entry(&tt, &game.board, TT_DEPTH_QS, -9999, TT_ALPHA_NODE, 0,
                   planted);

    REQUIRE(load_FEN(fen, &game));
    never_stop = false;

    search_state_t state = {};
    state.tt = &tt;
    state.stop = &never_stop;

    negamax(-100000, 100000, 1, 1, &game, &state, 0, true);

    const tt_entry_t* entry = tt_get_entry(&tt, &game.board);
    REQUIRE(entry != nullptr);

    // Depth 1 replaced the depth -1 entry, so this is the main search's own
    // store and not the planted one surviving.
    REQUIRE_EQ(entry->depth, 1);
    CHECK_EQ(entry->eval, planted);
  }


  // A store that carries no evaluation leaves the one already there alone. The
  // main search stores the sentinel at every node it was in check at, and
  // TT_DEPTH_QS sits below every main depth, so without this a check node
  // wipes the number quiescence recorded for the same position.
  TEST_CASE_FIXTURE(search_fixture_t,
                    "a store with no evaluation keeps the one on the entry")
  {
    const std::string fen = "4k3/8/8/8/8/8/8/3RK3 w - - 0 1";

    REQUIRE(load_FEN(fen, &game));
    tt_reset(&tt);
    tt_new_search(&tt);

    tt_store_entry(&tt, &game.board, TT_DEPTH_QS, 300, TT_PV_NODE, 0, 300);

    const tt_entry_t* entry = tt_get_entry(&tt, &game.board);
    REQUIRE(entry != nullptr);
    REQUIRE_EQ(entry->eval, 300);

    // Deeper, so replacement fires and every other field is overwritten.
    tt_store_entry(&tt, &game.board, 7, -50, TT_ALPHA_NODE, 0, TT_EVAL_NONE);

    entry = tt_get_entry(&tt, &game.board);
    REQUIRE(entry != nullptr);
    REQUIRE_EQ(entry->depth, 7);
    REQUIRE_EQ(entry->score, -50);
    CHECK_EQ(entry->eval, 300);
  }


  // The rule that keeps the line above from handing one position's evaluation
  // to another. Held on the decision itself rather than through a store,
  // because the collision it guards against -- two keys landing on one slot --
  // is not constructible from a FEN on demand, and a rule that cannot be
  // exercised is a rule that is not tested.
  TEST_CASE_FIXTURE(search_fixture_t,
                    "an evaluation never survives a key change")
  {
    tt_entry_t entry = {};
    entry.key = tt_key_of(0xfeedfacecafebeefULL);  // the 32 bits kept, S119
    entry.eval = 300;
    entry.generation = 1;

    // Same position, nothing to record: the number stays.
    CHECK_EQ(tt_eval_to_store(&entry, entry.key, TT_EVAL_NONE), 300);

    // A different position landing on this slot: the number is that other
    // position's business and this one has none to offer.
    CHECK_EQ(tt_eval_to_store(&entry, entry.key ^ 1ULL, TT_EVAL_NONE),
             TT_EVAL_NONE);

    // A real evaluation always wins, whichever position was here before.
    CHECK_EQ(tt_eval_to_store(&entry, entry.key, -42), -42);
    CHECK_EQ(tt_eval_to_store(&entry, entry.key ^ 1ULL, -42), -42);

    // A slot that was never written has key 0 and eval 0, and 0 is an ordinary
    // evaluation. Only the generation tells the two apart, so the preserve
    // tests it: without that, a hash of 0 would inherit a zero that nothing
    // ever computed.
    tt_entry_t fresh = {};
    CHECK_EQ(tt_eval_to_store(&fresh, 0, TT_EVAL_NONE), TT_EVAL_NONE);
  }


  // Without this, a quiescence that never stored anything would pass every
  // other case in this file.
  TEST_CASE_FIXTURE(search_fixture_t, "quiescence writes entries of its own")
  {
    const std::string fen =
        "r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq - 0 1";

    search_fen_with(fen, 5, &tt, true);

    size_t quiescence_entries = 0;
    size_t main_entries = 0;

    for (size_t c = 0; c < tt.cluster_count; ++c) {
      for (const tt_entry_t& entry : tt.clusters[c].entries) {
        if (entry.generation == 0) { continue; }

        if (entry.depth == TT_DEPTH_QS) {
          quiescence_entries++;
        } else {
          main_entries++;
        }
      }
    }

    // Precondition: the search wrote to the table at all. A table that was
    // never allocated, or a search that stored nothing, would otherwise leave
    // both counts at zero and the assertion below would be about nothing.
    REQUIRE(main_entries > 0);
    REQUIRE(quiescence_entries > 0);

    // Every entry the main search wrote is at a depth that could not have come
    // from quiescence, which is the storage half of the rule the first case in
    // this suite holds on the reading side.
    //
    // `>= TT_DEPTH_QS` was the whole assertion until S193, and TT_DEPTH_QS is
    // -1, the lowest depth any writer can produce: it held for every entry
    // whatever the search did. The two bands are disjoint instead - a store is
    // quiescence's own sentinel, or it is depth 1 or more. Depth 0 is the gap
    // and it is unreachable by construction: negamax hands `depth < 1` to
    // quiescence before it can store. S193, 2026-09-04_test_review-F05.
    for (size_t c = 0; c < tt.cluster_count; ++c) {
      for (const tt_entry_t& entry : tt.clusters[c].entries) {
        if (entry.generation == 0) { continue; }
        REQUIRE((entry.depth == TT_DEPTH_QS || entry.depth >= 1));
      }
    }
  }
}


// The improving flag has no consumer until S109, so nothing in a game reads it
// and nothing in a benchmark would notice it being wrong. A wrong improving
// calculation is a pure strength loss: it never crashes, never changes a node
// count on its own, and only shows up as a worse margin at every site that
// eventually reads it. So every branch of the definition is held directly.
//
// The definition (CPW "Improving"): compare this node's static evaluation with
// the one two plies up; if that node was in check and recorded none, with the
// one four plies up; false while in check; true when there is nothing to
// compare against. S108.
TEST_SUITE("search: improving")
{
  // The array is what the search writes and the helper reads, so the cases
  // plant it directly. A fresh state zeroes it, and 0 is an ordinary
  // evaluation -- which is exactly why the helper may never treat an unwritten
  // slot as absent data, and why every case below states each slot it depends
  // on, including the ones it wants left at zero.
  struct improving_fixture_t
  {
    search_state_t state = {};

    void plant(size_t ply, int eval) { state.static_evals[ply] = eval; }
  };


  // No ancestor to compare against, so the flag is true by definition rather
  // than by comparison. Plies 0 and 1 are the only two plies where this holds
  // for the ply-2 reason; deeper nodes reach it only through the sentinels.
  TEST_CASE_FIXTURE(improving_fixture_t, "no earlier node defaults to true")
  {
    plant(0, -400);
    CHECK(improving_at(&state, 0, false));

    plant(1, -400);
    CHECK(improving_at(&state, 1, false));
  }


  // Strictly greater. An evaluation that has not moved has not improved, and
  // the difference matters at exactly the nodes where it is easiest to get
  // wrong: a shuffling line evaluates to the same number ply after ply.
  TEST_CASE_FIXTURE(improving_fixture_t, "equal is not improving")
  {
    plant(2, 50);
    plant(0, 49);
    CHECK(improving_at(&state, 2, false));

    plant(0, 50);
    CHECK_FALSE(improving_at(&state, 2, false));

    plant(0, 51);
    CHECK_FALSE(improving_at(&state, 2, false));
  }


  // The fallback, and the case that fails against the obvious implementation.
  // A node in check writes TT_EVAL_NONE, which is INT16_MIN, so a comparison
  // that does not test for the sentinel answers "improving" for any real
  // evaluation at all -- the flag would read true at every node two plies
  // under a check. Observed red against exactly that form.
  //
  // So the case is built the only way that can tell the two apart: the ply-4
  // evaluation is *above* this node's, which makes the correct answer false,
  // while the sentinel comparison the broken form makes answers true.
  TEST_CASE_FIXTURE(improving_fixture_t,
                    "a checked node two plies up falls back four")
  {
    plant(4, 20);
    plant(2, TT_EVAL_NONE);
    plant(0, 300);

    CHECK_FALSE(improving_at(&state, 4, false));

    // And the fallback compares rather than defaulting: same shape, an
    // ancestor this node has improved on.
    plant(0, -300);
    CHECK(improving_at(&state, 4, false));
  }


  // Both ancestors in check. There is no number in reach, which is the
  // no-data case again and not a comparison against a sentinel.
  TEST_CASE_FIXTURE(improving_fixture_t,
                    "two checked ancestors default to true")
  {
    plant(4, -900);
    plant(2, TT_EVAL_NONE);
    plant(0, TT_EVAL_NONE);

    CHECK(improving_at(&state, 4, false));
  }


  // In check the node has no static score of its own to have improved, and
  // the answer is false rather than the default. The slot is planted with a
  // number the ply-2 comparison would call improving, so the case fails on any
  // implementation that reaches the comparison at all.
  TEST_CASE_FIXTURE(improving_fixture_t, "in check is never improving")
  {
    plant(2, 500);
    plant(0, -500);

    REQUIRE(improving_at(&state, 2, false));
    CHECK_FALSE(improving_at(&state, 2, true));
  }
}


// The two things a transposition table gets wrong without any test noticing:
// which side of the window a bound is allowed to answer on, and whether a mate
// score carries the ply it was seen at. Neither shows up as a wrong node count
// or a crash -- a swapped bound condition is a pure strength loss, and a
// dropped ply term is the published "announces mate and then shuffles"
// symptom. S106 is the sweep; these are the tests it leaves behind, and each
// one was observed red under a stated mutation of the code it covers.
TEST_SUITE("search: transposition bounds and mate distance")
{
  // search.cpp's, pinned here rather than shared, for the reason the suite
  // above pins them: a change to either should read as a disagreement.
  static constexpr int MATE_MAX_LOCAL = 49000;
  static constexpr int MATE_MIN_LOCAL = 48000;

  // A mate delivered at ply 1 of a position, seen from that position. What
  // negamax stores for a node one ply above a mate, once normalised.
  static constexpr int MATE_IN_ONE_PLY = MATE_MAX_LOCAL - 1;

  // Drives one node of the search directly at an arbitrary ply. Neither
  // function is reachable at ply 3 through search(), and the ply is the whole
  // subject here.
  struct node_fixture_t : search_fixture_t
  {
    std::atomic_bool never_stop{false};
    search_state_t state = {};

    void load(const std::string& fen)
    {
      REQUIRE_MESSAGE(load_FEN(fen, &game), ("FEN: " + fen));
      REQUIRE_MESSAGE(position_is_reachable(&game),
                      (fen + " is not a position a legal game can reach"));

      // Wiped every time, and that is what keeps the ply-0 precondition in
      // each case below from answering the ply-3 drive out of the table
      // instead of searching it. It does not: the entry the precondition
      // writes is an exact one, every probe accepts it, and the second drive
      // returns the de-normalised score without storing anything. The whole
      // case then passes with the store arm never executed.
      tt_reset(&tt);

      never_stop = false;
      state = {};
      state.tt = &tt;
      state.stop = &never_stop;
    }

    // The entry the node just wrote for the position it was called on. The
    // board is back where it started: make_move and unmake_move balance.
    const tt_entry_t* stored() const { return tt_get_entry(&tt, &game.board); }
  };


  // Mutation: swap the two bound conditions in tt_entry_answers(), so a
  // TT_BETA_NODE is tested against alpha and a TT_ALPHA_NODE against beta.
  //
  //   search: transposition bounds and mate distance
  //    the bound conditions decide which side of the window may answer
  //   REQUIRE( tt_entry_answers(&entry, 1, 3, -100, 100, &score) )
  //   values: REQUIRE( false )
  TEST_CASE("the bound conditions decide which side of the window may answer")
  {
    tt_entry_t entry = {};
    entry.key = 0x3456ULL;
    entry.depth = 1;
    entry.generation = 1;

    int score = 0;

    // Precondition, and what stops the refusals below from being vacuous: an
    // exact entry answers whatever the window is, so the probe is reaching
    // these entries at all and the depth gate is not what is deciding.
    entry.type = TT_PV_NODE;
    entry.score = 50;
    REQUIRE(tt_entry_answers(&entry, 1, 3, -100, 100, &score));
    REQUIRE_EQ(score, 50);
    entry.score = 500;
    REQUIRE(tt_entry_answers(&entry, 1, 3, -100, 100, &score));
    REQUIRE_EQ(score, 500);

    // A lower bound answers a node whose beta it already clears, and the score
    // comes back unclamped: this is a fail-soft engine and a stored value
    // above the window is the normal case, not a corruption.
    entry.type = TT_BETA_NODE;
    entry.score = 500;
    score = 0;
    REQUIRE(tt_entry_answers(&entry, 1, 3, -100, 100, &score));
    REQUIRE_EQ(score, 500);

    // Equality is a cutoff. "At least beta" is what a fail-high proved.
    entry.score = 100;
    score = 0;
    REQUIRE(tt_entry_answers(&entry, 1, 3, -100, 100, &score));
    REQUIRE_EQ(score, 100);

    // Inside the window it proves nothing this node can use: the true value is
    // somewhere at or above 50 and may still be under beta.
    entry.score = 50;
    score = 0;
    REQUIRE_FALSE(tt_entry_answers(&entry, 1, 3, -100, 100, &score));
    REQUIRE_EQ(score, 0);

    // A lower bound is never an answer at the alpha end, which is the half a
    // swapped condition gets wrong in the direction that still looks plausible.
    entry.score = -500;
    score = 0;
    REQUIRE_FALSE(tt_entry_answers(&entry, 1, 3, -100, 100, &score));
    REQUIRE_EQ(score, 0);

    // And the mirror image for a ceiling.
    entry.type = TT_ALPHA_NODE;
    entry.score = -500;
    score = 0;
    REQUIRE(tt_entry_answers(&entry, 1, 3, -100, 100, &score));
    REQUIRE_EQ(score, -500);

    entry.score = -100;
    score = 0;
    REQUIRE(tt_entry_answers(&entry, 1, 3, -100, 100, &score));
    REQUIRE_EQ(score, -100);

    entry.score = 50;
    score = 0;
    REQUIRE_FALSE(tt_entry_answers(&entry, 1, 3, -100, 100, &score));
    REQUIRE_EQ(score, 0);

    entry.score = 500;
    score = 0;
    REQUIRE_FALSE(tt_entry_answers(&entry, 1, 3, -100, 100, &score));
    REQUIRE_EQ(score, 0);
  }


  // The order of the two operations in tt_entry_answers() is load bearing and
  // only a mate score can show it: for an ordinary score the ply term is zero
  // and comparing before or after adjusting is the same comparison.
  //
  // Mutation: compare entry->score against the window and de-normalise the
  // value afterwards.
  //
  //   search: transposition bounds and mate distance
  //    a mate bound is compared after the ply adjustment, not before
  //   REQUIRE_FALSE( tt_entry_answers(&entry, 1, 3, -100000, MATE_MAX_LOCAL -
  //   3, &score) ) values: REQUIRE_FALSE( true )
  TEST_CASE("a mate bound is compared after the ply adjustment, not before")
  {
    tt_entry_t entry = {};
    entry.key = 0x4567ULL;
    entry.depth = 1;
    entry.generation = 1;
    entry.type = TT_BETA_NODE;

    // "At least a mate one ply from here". Read at ply 3 that is a mate at ply
    // 4 of the search, worth MATE_MAX - 4.
    entry.score = MATE_IN_ONE_PLY;

    int score = 0;

    // Precondition: the entry does answer a node it clears, and the value that
    // comes back is the re-based one. Without this the refusal below would
    // hold for an entry that answers nothing.
    REQUIRE(
        tt_entry_answers(&entry, 1, 3, -100000, MATE_MAX_LOCAL - 8, &score));
    REQUIRE_EQ(score, MATE_MAX_LOCAL - 4);

    // Against a beta that only a mate at ply 3 would clear, the entry must
    // refuse: what it holds is a mate one ply further away. The raw stored
    // number clears that beta, so a probe that compares first takes a cutoff
    // it did not prove and claims a mate one ply sooner than exists.
    score = 0;
    REQUIRE_FALSE(
        tt_entry_answers(&entry, 1, 3, -100000, MATE_MAX_LOCAL - 3, &score));
    REQUIRE_EQ(score, 0);

    // The mirror image on the ceiling: "at worst mated one ply from here".
    entry.type = TT_ALPHA_NODE;
    entry.score = -MATE_IN_ONE_PLY;

    score = 0;
    REQUIRE(
        tt_entry_answers(&entry, 1, 3, -(MATE_MAX_LOCAL - 8), 100000, &score));
    REQUIRE_EQ(score, -(MATE_MAX_LOCAL - 4));

    score = 0;
    REQUIRE_FALSE(
        tt_entry_answers(&entry, 1, 3, -(MATE_MAX_LOCAL - 3), 100000, &score));
    REQUIRE_EQ(score, 0);
  }


  // The store arm of the pair, in quiescence, which is the only writer that
  // reaches the endpoint: a mate with no legal reply is stored as exactly
  // -MATE_MAX, "mated here", whatever ply the node sits at. The score the node
  // returns is the ply-relative one and the score it writes down is not, and
  // that difference is the whole of normalize_score().
  //
  // Mutation: drop the `- ply` from normalize_score()'s negative arm.
  //
  //   search: transposition bounds and mate distance
  //    quiescence stores a mate at its own position, not at the searching ply
  //   REQUIRE( entry->score == -MATE_MAX_LOCAL )
  //   values: REQUIRE( -48997 == -49000 )
  TEST_CASE_FIXTURE(
      node_fixture_t,
      "quiescence stores a mate at its own position, not at the searching ply")
  {
    // In check with no legal reply. The same position the suite above uses for
    // the reading half of this rule.
    const std::string fen = "7k/6Q1/6K1/8/8/8/8/8 b - - 0 1";

    // Precondition: at the root the two numbers coincide, so the case below is
    // about the ply term and not about the store happening at all.
    load(fen);
    REQUIRE_EQ(
        quiescence(-SEARCH_SCORE_INF, SEARCH_SCORE_INF, 0, 0, &game, &state),
        -MATE_MAX_LOCAL);

    const tt_entry_t* root_entry = stored();
    REQUIRE(root_entry != nullptr);
    REQUIRE_EQ(root_entry->score, -MATE_MAX_LOCAL);
    REQUIRE_EQ(root_entry->type, TT_PV_NODE);
    REQUIRE_EQ(root_entry->depth, TT_DEPTH_QS);

    // The same node three plies down. What it returns moves with the ply and
    // what it stores does not.
    load(fen);
    REQUIRE_EQ(
        quiescence(-SEARCH_SCORE_INF, SEARCH_SCORE_INF, 3, 0, &game, &state),
        -(MATE_MAX_LOCAL - 3));

    const tt_entry_t* entry = stored();
    REQUIRE(entry != nullptr);
    REQUIRE_EQ(entry->score, -MATE_MAX_LOCAL);
    REQUIRE_EQ(entry->type, TT_PV_NODE);
    REQUIRE_EQ(entry->depth, TT_DEPTH_QS);
  }


  // The same store arm in the main search, on the positive side: a node one
  // ply above a mate stores "mate in one ply from here" and not the distance
  // it happened to see it from.
  //
  // Mutation: drop the `+ ply` from normalize_score()'s positive arm.
  //
  //   search: transposition bounds and mate distance
  //    the main search stores a mate below it at the mate's own distance
  //   REQUIRE( entry->score == MATE_IN_ONE_PLY )
  //   values: REQUIRE( 48996 == 48999 )
  TEST_CASE_FIXTURE(node_fixture_t,
                    "the main search stores a mate below it at the mate's own "
                    "distance")
  {
    // Qxg7 is mate. Verified with /usr/games/stockfish, depth 20: score mate 1,
    // pv a7g7. A capture, so the main search reaches the mate at depth 1 and
    // the ordinary mated-node return happens one ply below this one.
    const std::string fen = "7k/Q5b1/6K1/8/8/8/8/8 w - - 0 1";

    // Precondition: at the root the stored number and the returned number
    // coincide, so the case below is about the ply term.
    load(fen);
    REQUIRE_EQ(negamax(-SEARCH_SCORE_INF, SEARCH_SCORE_INF, 1, 0, &game, &state,
                       0, false),
               MATE_IN_ONE_PLY);

    const tt_entry_t* root_entry = stored();
    REQUIRE(root_entry != nullptr);
    REQUIRE_EQ(root_entry->score, MATE_IN_ONE_PLY);

    load(fen);
    REQUIRE_EQ(negamax(-SEARCH_SCORE_INF, SEARCH_SCORE_INF, 1, 3, &game, &state,
                       0, false),
               MATE_MAX_LOCAL - 4);

    const tt_entry_t* entry = stored();
    REQUIRE(entry != nullptr);
    REQUIRE_EQ(entry->score, MATE_IN_ONE_PLY);
    REQUIRE_EQ(entry->type, TT_PV_NODE);
    REQUIRE_EQ(entry->depth, 1);
  }


  // And the negative side in the main search, which quiescence cannot produce:
  // a node that has legal moves and loses to a mate anyway. negamax returns
  // from a mated node before it stores anything, so this is the only way the
  // main search ever writes a negative mate score.
  //
  // Mutation: drop the `- ply` from normalize_score()'s negative arm.
  //
  //   search: transposition bounds and mate distance
  //    the main search stores a mate against it at the mate's own distance
  //   REQUIRE( entry->score == -(MATE_MAX_LOCAL - 2) )
  //   values: REQUIRE( -48995 == -48998 )
  TEST_CASE_FIXTURE(node_fixture_t,
                    "the main search stores a mate against it at the mate's "
                    "own distance")
  {
    // MATE_IN_2_W_POS after e5e6, derived with python-chess rather than read
    // off a board. Black is not in check, has exactly two legal moves, and
    // both lose to a mate on the next ply: /usr/games/stockfish at depth 24
    // gives the parent position mate 2 with pv e5e6 e8f8 a7f7.
    const std::string fen = "4k3/Q7/4K3/8/8/8/8/8 b - - 1 1";

    load(fen);
    REQUIRE_EQ(negamax(-SEARCH_SCORE_INF, SEARCH_SCORE_INF, 2, 0, &game, &state,
                       0, false),
               -(MATE_MAX_LOCAL - 2));

    const tt_entry_t* root_entry = stored();
    REQUIRE(root_entry != nullptr);
    REQUIRE_EQ(root_entry->score, -(MATE_MAX_LOCAL - 2));

    load(fen);
    REQUIRE_EQ(negamax(-SEARCH_SCORE_INF, SEARCH_SCORE_INF, 2, 3, &game, &state,
                       0, false),
               -(MATE_MAX_LOCAL - 5));

    const tt_entry_t* entry = stored();
    REQUIRE(entry != nullptr);
    REQUIRE_EQ(entry->score, -(MATE_MAX_LOCAL - 2));
    REQUIRE_EQ(entry->type, TT_PV_NODE);
    REQUIRE_EQ(entry->depth, 2);
  }


  // The round trip the two arms exist for, end to end and through a real
  // store: the same position written by a node at one ply and read by a node
  // at another has to describe the same mate. The distance to the mate from
  // the reading node is what must agree; the score does not, and cannot.
  //
  // Fails under any of the four mutations above.
  TEST_CASE_FIXTURE(node_fixture_t,
                    "a mate stored at one ply reads the same distance at "
                    "another")
  {
    const std::string fen = "7k/Q5b1/6K1/8/8/8/8/8 w - - 0 1";

    load(fen);
    REQUIRE_EQ(negamax(-SEARCH_SCORE_INF, SEARCH_SCORE_INF, 1, 3, &game, &state,
                       0, false),
               MATE_MAX_LOCAL - 4);

    const tt_entry_t* entry = stored();
    REQUIRE(entry != nullptr);

    // Read back at every ply a search could reach this position at, including
    // the one that wrote it. The distance to mate is measured from the reading
    // node, which is what makes it the invariant.
    for (size_t q = 0; q < 32; ++q) {
      int score = 0;
      REQUIRE_MESSAGE(tt_entry_answers(entry, 1, q, -SEARCH_SCORE_INF,
                                       SEARCH_SCORE_INF, &score),
                      ("ply " + std::to_string(q)));
      REQUIRE_MESSAGE(
          MATE_MAX_LOCAL - score - static_cast<int>(q) == 1,
          ("ply " + std::to_string(q) + " score " + std::to_string(score)));
    }
  }


  // The published symptom in miniature: an engine whose mate scores are not
  // ply-adjusted in both directions announces a mate and then never converts
  // it, because every position it reaches reports the distance the entry was
  // written at. Here the table is warm and shared across the three searches,
  // so every score after the first is read back at a ply it was not written
  // at, and the distance has to fall by exactly the plies played.
  TEST_CASE_FIXTURE(search_fixture_t,
                    "the announced mate distance falls by one for every ply "
                    "played")
  {
    // Mate in 2. /usr/games/stockfish at depth 24: score mate 2, pv e5e6 e8f8
    // a7f7 -- three plies.
    search_t result = search_fen_with(MATE_IN_2_W_POS, 5, &tt, true);

    // Precondition: the mate is found at all. Everything below is about the
    // distance and says nothing if there is no mate score to carry.
    REQUIRE(result.mate_found);
    REQUIRE_EQ(MATE_MAX_LOCAL - std::abs(result.score), 3);

    static std::atomic_bool never_stop = false;

    for (int played = 1; played <= 2; ++played) {
      REQUIRE(result.pv.length >= 1);
      REQUIRE(make_move(&game, result.pv.table[0]));

      // Same table, no reset: a new search in the same game, which is the
      // only condition under which the stale-distance bug is visible.
      never_stop = false;
      tt_new_search(&tt);

      search_state_t state = {};
      state.tt = &tt;
      state.stop = &never_stop;

      result = search(5, &game, &state);

      REQUIRE_MESSAGE(result.mate_found,
                      ("after " + std::to_string(played) + " plies"));
      REQUIRE_MESSAGE(MATE_MAX_LOCAL - std::abs(result.score) == 3 - played,
                      ("after " + std::to_string(played) + " plies the score " +
                       std::to_string(result.score) + " is " +
                       std::to_string(MATE_MAX_LOCAL - std::abs(result.score)) +
                       " plies from mate"));
    }
  }


  // The ordering property the table depends on and no test held: a draw is a
  // property of the path and the Zobrist key does not carry the path, so a
  // position that has just repeated must be answered as a draw before the
  // table is allowed to answer it as a win. The entry is not wrong -- the same
  // position really is worth what it says down another path -- which is what
  // makes probe-first a silent defect rather than a crash.
  //
  // Mutation: move the three draw tests in negamax below the probe.
  //
  //   search: transposition bounds and mate distance
  //    a repetition is answered before the table is
  //   REQUIRE_EQ( repeated, DRAW_SCORE_LOCAL )
  //   values: REQUIRE_EQ( 664, 0 )
  TEST_CASE_FIXTURE(search_fixture_t,
                    "a repetition is answered before the "
                    "table is")
  {
    static constexpr int DRAW_SCORE_LOCAL = 0;

    // Rook and king against a bare king: material that can still mate, so
    // is_insufficient_material() does not answer this position and the draw
    // that fires below is the repetition one.
    REQUIRE(load_FEN("4k3/8/8/8/8/8/8/R3K3 w - - 0 1", &game));

    static std::atomic_bool never_stop = false;
    never_stop = false;

    search_state_t state = {};
    state.tt = &tt;
    state.stop = &never_stop;

    // Ply 1 rather than the root: the draw tests and the probe are both
    // guarded on ply > 0, so the root would exercise neither.
    const int fresh = negamax(-SEARCH_SCORE_INF, SEARCH_SCORE_INF, 3, 1, &game,
                              &state, 0, false);

    // Preconditions, and what stops the assertion below from holding for a
    // position that is worth nothing anyway or for an entry that answers
    // nobody: the position is not a draw on its own, and the entry it wrote
    // does answer the probe this node makes.
    REQUIRE_NE(fresh, DRAW_SCORE_LOCAL);

    const tt_entry_t* entry = tt_get_entry(&tt, &game.board);
    REQUIRE(entry != nullptr);

    int answered = 0;
    REQUIRE(tt_entry_answers(entry, 3, 1, -SEARCH_SCORE_INF, SEARCH_SCORE_INF,
                             &answered));
    REQUIRE_EQ(answered, fresh);

    // Ra1-a3-a1 around Ke8-d8-e8 puts the same position back on the board with
    // the same side to move, and nothing irreversible happened in between.
    // Twice over since S207: one earlier occurrence lies before the root and
    // is no longer a draw on its own, so the shuffle is repeated to make the
    // final position a third occurrence. What the case measures -- that the
    // draw is answered before the table gets to -- is unchanged, and so is the
    // mutation that kills it. DEC-173.
    const std::vector<std::pair<index_t, index_t>> line = {
        {a1, a3}, {e8, d8}, {a3, a1}, {d8, e8},
        {a1, a3}, {e8, d8}, {a3, a1}, {d8, e8}};

    for (const auto& [from, to] : line) {
      move_t moves[MAX_MOVES];
      const size_t count = legal_moves(&game, moves);

      bool played = false;

      for (size_t i = 0; i < count; ++i) {
        if (MOVE_FROM(moves[i]) == from && MOVE_TO(moves[i]) == to) {
          REQUIRE(make_move(&game, moves[i]));
          played = true;
          break;
        }
      }

      REQUIRE(played);
    }

    REQUIRE(is_position_repeated(&game.history, &game.board));

    // Same table, deliberately not reset: the entry written above is still
    // there and still answers, and the draw has to be decided first anyway.
    never_stop = false;
    state = {};
    state.tt = &tt;
    state.stop = &never_stop;

    const int repeated = negamax(-SEARCH_SCORE_INF, SEARCH_SCORE_INF, 3, 1,
                                 &game, &state, 0, false);

    REQUIRE_EQ(repeated, DRAW_SCORE_LOCAL);
  }


  // The store side of the round trip, over a real search rather than one node:
  // normalize_score() adds the ply to a score already inside the mate band, so
  // a value that leaves the band on the way in is one de_normalize_score()
  // will not touch on the way out, and the mate distance stops being adjusted
  // at all. The argument that it cannot happen is that a mate seen from ply p
  // is worth at most MATE_MAX - (p + 1) -- a mated node returns before it
  // stores anything, so the nearest a stored mate can be is one ply below the
  // node storing it. This holds that argument against the table instead of
  // against the reasoning, which is where S094's defect was hiding.
  TEST_CASE_FIXTURE(search_fixture_t, "no stored score leaves the mate band")
  {
    // Two forced mates and two ordinary positions: the mates are what put
    // scores in the band at all, the rest is volume.
    const std::vector<std::pair<std::string, int>> positions = {
        {MATE_IN_2_W_POS, 6},
        {"7k/Q5b1/6K1/8/8/8/8/8 w - - 0 1", 6},
        {DEFAULT_POSITION, 6},
        {KIWIPETE_POS, 5},
    };

    size_t written = 0;
    size_t in_band = 0;

    for (const auto& [fen, depth] : positions) {
      search_fen_with(fen, depth, &tt, /*reset=*/false);

      for (size_t c = 0; c < tt.cluster_count; ++c) {
        for (const tt_entry_t& entry : tt.clusters[c].entries) {
          if (entry.generation == 0) { continue; }

          written++;

          if (std::abs(entry.score) > MATE_MIN_LOCAL) { in_band++; }

          REQUIRE_MESSAGE(
              std::abs(entry.score) <= MATE_MAX_LOCAL,
              ("FEN: " + fen + " stored " + std::to_string(entry.score)));
        }
      }
    }

    // Preconditions. The sweep says nothing unless entries were written, and
    // the band assertion says nothing unless something landed in the band.
    REQUIRE(written > 0);
    REQUIRE(in_band > 0);
  }
}


TEST_SUITE("search: transposition table")
{
  // Quiet middlegame and endgame positions with no forced mate inside the
  // depths used here, so every line runs the full depth and the assertions
  // below are about the table rather than about a terminal position.
  // clang-format off
  static const std::vector<std::string> tt_positions = {
    DEFAULT_POSITION,
    KIWIPETE_POS,
    BLOCKED_CENTRE_POS,
    KILLER_POS,
    FINE_70_POS,
    CLOSED_POSITION,
    "8/2p5/3p4/KP5r/1R3p1k/8/4P1P1/8 w - - 0 1",
    "r3k2r/Pppp1ppp/1b3nbN/nP6/BBP1P3/q4N2/Pp1P2PP/R2Q1RK1 w kq - 0 1",
    "rnbq1k1r/pp1Pbppp/2p5/8/2B5/8/PPP1NnPP/RNBQK2R w KQ - 1 8",
    "4k3/8/8/3q4/8/8/8/3RK3 w - - 0 1",
  };
  // clang-format on

  // The strongest property the table has: it is an accelerator, not part of
  // the answer. A wrong bound test, a cutoff taken at the wrong depth or a
  // score stored without its mate normalisation all show up as a search that
  // answers differently depending on what happens to be in the table.
  //
  // Only holds while the search is a pure function of position and depth.
  // Reductions break that - the table supplies a move, which changes the
  // ordering, which changes which moves are late enough to be reduced - so this
  // runs below the depth where any of them engage. Late move reduction needs
  // ply > 0 and depth >= 3, so a root search of depth 3 or less has none
  // anywhere in its tree, and null move pruning needs more depth still.
  //
  // The lazy evaluation shortcut breaks it too, and unlike the reductions there
  // is no depth below which it does not. Whether the expensive terms are
  // computed at a leaf depends on the window, the table changes the windows the
  // search arrives with, so a leaf can be scored exactly on one run and by a
  // bound on the next. It caught the shortcut returning the cheap score, which
  // is not a bound at all: the same position answered 110 or 59 depending on
  // what was cached. That is fixed - the shortcut returns the guaranteed bound
  // now - and this case is green again, but green here means only that the
  // corpus and the depths below do not expose the difference. It is not the
  // purity the case claims, and a position where a bound and the exact score
  // land on opposite sides of a cutoff would fail here without anything being
  // wrong with the table. Read a failure as "one of these two things changed"
  // and not as "the table is broken". S027.
  //
  // Two more paths break the stated purity and are already in the tree.
  // S130: quiescence() in src/search.cpp raises or lowers `stand_pat` from a
  // table entry's bound -- `stand_pat_type` carries which -- so a warm table
  // changes the stand pat. S094 and S130: tt_entry_answers() accepts a
  // main-search entry at TT_DEPTH_QS, so quiescence can answer from a node the
  // main search stored. Depth 2 to 3 over this corpus exposes neither; a
  // failure here reads as "one of three things changed".
  //
  // The table's own logic is pinned directly by "transposition table: storage"
  // below, which does not care what the search does.
  TEST_CASE_FIXTURE(search_fixture_t, "the table never changes the answer")
  {
    // Never allocated, so every probe misses and every store is dropped. That
    // makes it a reference search with the table taken out of the picture.
    transposition_table_t inert = {};

    for (int depth = 2; depth <= 3; ++depth) {
      for (const std::string& fen : tt_positions) {
        const std::string title =
            "depth " + std::to_string(depth) + " FEN: " + fen;

        const search_t cold = search_fen_with(fen, depth, &tt, true);
        const search_t without = search_fen_with(fen, depth, &inert, false);
        const search_t warm = search_fen_with(fen, depth, &tt, false);

        REQUIRE_MESSAGE(cold.score == without.score, title);
        REQUIRE_MESSAGE(warm.score == without.score, title);

        REQUIRE(load_FEN(fen, &game));
        REQUIRE_MESSAGE(move_is_legal(&game, warm.best_move), title);
      }
    }

    REQUIRE(inert.clusters == nullptr);
  }

  // And the reason it is worth having at all. Without this, a search that
  // never stores or never probes passes every other assertion in this file.
  TEST_CASE_FIXTURE(search_fixture_t, "a warm table costs fewer nodes")
  {
    for (const std::string& fen : tt_positions) {
      const search_t cold = search_fen_with(fen, 5, &tt, true);
      const search_t warm = search_fen_with(fen, 5, &tt, false);

      REQUIRE_MESSAGE(
          warm.explored_nodes < cold.explored_nodes,
          ("FEN: " + fen + " cold " + std::to_string(cold.explored_nodes) +
           " warm " + std::to_string(warm.explored_nodes)));
    }
  }

  // A mate score in the table has to mean "mate in N from here", not "mate in
  // N from wherever the search happened to start". The distance is folded in
  // on the way in and taken back out on the way out, and the whole point of
  // that is visible on the stored line: one ply closer at every step, sign
  // alternating with the side to move. Without it the same entry read from a
  // different distance reports the wrong mate.
  TEST_CASE_FIXTURE(search_fixture_t,
                    "a stored mate score counts from its own position")
  {
    for (const char* fen : {MATE_IN_2_W_POS, MATE_IN_2_B_POS}) {
      const search_t result = search_fen_with(fen, 4, &tt, true);

      REQUIRE_MESSAGE(result.mate_found, fen);
      REQUIRE_MESSAGE(result.pv.length >= 3, fen);

      REQUIRE(load_FEN(fen, &game));

      const tt_entry_t* root = tt_get_entry(&tt, &game.board);
      REQUIRE(root != nullptr);
      REQUIRE_EQ(root->score, result.score);

      int previous = root->score;

      // The last move of the line delivers mate, and a position with no legal
      // move returns before it stores anything. Everything before it is in.
      for (size_t i = 0; i + 1 < result.pv.length; ++i) {
        REQUIRE(make_move(&game, result.pv.table[i]));

        const tt_entry_t* entry = tt_get_entry(&tt, &game.board);
        const std::string title =
            std::string(fen) + " ply " + std::to_string(i + 1);

        REQUIRE_MESSAGE(entry != nullptr, title);
        REQUIRE_MESSAGE(std::abs(entry->score) == std::abs(previous) + 1,
                        (title + " stored " + std::to_string(entry->score) +
                         " after " + std::to_string(previous)));
        REQUIRE_MESSAGE((entry->score > 0) != (previous > 0), title);

        previous = entry->score;
      }
    }
  }

  TEST_CASE_FIXTURE(search_fixture_t,
                    "the root is stored with the move it played")
  {
    for (const std::string& fen : tt_positions) {
      const search_t result = search_fen_with(fen, 4, &tt, true);

      REQUIRE(load_FEN(fen, &game));
      const tt_entry_t* root = tt_get_entry(&tt, &game.board);

      REQUIRE_MESSAGE(root != nullptr, ("FEN: " + fen));
      REQUIRE_MESSAGE(root->best_move == result.best_move, ("FEN: " + fen));
      REQUIRE_MESSAGE(root->depth == 4, ("FEN: " + fen));
    }
  }

  // A table cutoff hands back a score without a move sequence, so taking one
  // on the principal variation chops the reported line short. Outside of a
  // mate the line is exactly as long as the search was deep.
  //
  // The equality held again when S188's check extension left the tree on its
  // own H0 (`adocs/plan_done/S188_check_extension_in_loop.md`): an extension
  // is what makes a reported line longer than the search that started it, and
  // with none in the tree the line is the search's own depth. An extension
  // that comes back takes this to `>=` with a specs sentence, which is what
  // that step did and undid.
  TEST_CASE_FIXTURE(search_fixture_t, "the reported line runs the full depth")
  {
    for (int depth = 4; depth <= 5; ++depth) {
      for (const std::string& fen : tt_positions) {
        const std::string title =
            "depth " + std::to_string(depth) + " FEN: " + fen;

        // Cold first, then warm: the warm run is the one that can take
        // cutoffs on the way down.
        search_fen_with(fen, depth, &tt, true);
        const search_t warm = search_fen_with(fen, depth, &tt, false);

        if (warm.mate_found) { continue; }

        REQUIRE_MESSAGE(warm.pv.length == static_cast<size_t>(depth), title);

        REQUIRE(load_FEN(fen, &game));
        REQUIRE_MESSAGE(is_pv_legal(&game, &warm.pv), title);
      }
    }
  }
}


TEST_SUITE("search: draws")
{
  TEST_CASE_FIXTURE(search_fixture_t, "a bare king endgame is a draw")
  {
    // Nothing left to do for either side, so every line is a draw. This holds
    // because the search knows the material is insufficient; without that it
    // would report the small advantage the piece-square tables see in walking
    // one king toward the middle.
    const search_t result = search_fen("7k/8/8/8/8/8/8/K7 w - - 0 1", 6);

    REQUIRE(result.best_move != 0);
    REQUIRE_EQ(result.score, 0);
    REQUIRE_FALSE(result.mate_found);
  }

  // Null move pruning leans on make_null_move leaving the position exactly as
  // it found it. A hash that does not come back poisons the transposition
  // table with entries filed under the wrong position, which shows up much
  // later as a wrong move in a position that has nothing to do with the bug.
  TEST_CASE_FIXTURE(search_fixture_t, "a null move undoes itself exactly")
  {
    for (const std::string& fen : all_test_fens()) {
      REQUIRE_MESSAGE(load_FEN(fen, &game), ("FEN: " + fen));

      const board_t before = game.board;
      const size_t history_before = game.history.size;

      make_null_move(&game);

      // The passed position must be a different position: the side to move
      // changed, so the key has to change with it.
      REQUIRE_MESSAGE(game.board.hash != before.hash, ("FEN: " + fen));
      REQUIRE_MESSAGE(game.board.active_color != before.active_color,
                      ("FEN: " + fen));
      REQUIRE_MESSAGE(game.board.en_passant == INVALID_INDEX, ("FEN: " + fen));

      unmake_null_move(&game);

      REQUIRE_MESSAGE(std::memcmp(&before, &game.board, sizeof(board_t)) == 0,
                      ("FEN: " + fen));
      REQUIRE_MESSAGE(game.history.size == history_before, ("FEN: " + fen));
    }
  }

  // The reduced search a null move runs must keep at least one real ply. At
  // zero it is quiescence, which only looks at captures, cannot see a mate two
  // plies away, and answers with the static score - so the pass looks safe and
  // the mating line is pruned. This caught exactly that at depth 4.
  TEST_CASE_FIXTURE(search_fixture_t, "pruning does not hide a forced mate")
  {
    for (int depth = 3; depth <= 6; ++depth) {
      const search_t white = search_fen(MATE_IN_2_W_POS, depth);

      REQUIRE_MESSAGE(white.mate_found,
                      ("white, depth " + std::to_string(depth)));
      REQUIRE_MESSAGE(white.mate_in == 2,
                      ("white, depth " + std::to_string(depth)));

      const search_t black = search_fen(MATE_IN_2_B_POS, depth);

      REQUIRE_MESSAGE(black.mate_found,
                      ("black, depth " + std::to_string(depth)));
      REQUIRE_MESSAGE(black.mate_in == 2,
                      ("black, depth " + std::to_string(depth)));
    }

    // S109's own case, and the accepts' own clause. The two positions above
    // are answered by a checking key, which the shallow-depth block exempts
    // from three of its four rules; this one is answered by the class the
    // block was built to throw away.
    //
    // The mating key is **a late, quiet, hanging rook move**: Re8, onto a
    // square the black queen attacks, with nothing defending it, giving no
    // check. Every rule of the block has a reason to skip it -- quiet SEE
    // because it loses a rook outright, futility because a rook down is below
    // any alpha this node meets, history because the table has never seen it,
    // and late move pruning because it is one of 36 legal moves and only one
    // of them is a capture.
    //
    // Not read off the board (CLAUDE.md). Found by filtering the S145 mate and
    // mined sets with python-chess for "the mating key is a quiet move onto a
    // square the opponent attacks", and confirmed by the oracle: stockfish at
    // depth 20 reports `#+2`, 1918 nodes, pv e5e8 g8e8 g4g7. python-chess
    // reports `is_valid() True`, `is_check() False`, 36 legal moves of which 1
    // is a capture and none a promotion, and Re8 in its list of quiet moves
    // onto an attacked square and not in its list of quiet moves that give
    // check.
    const std::string mate_by_a_hanging_quiet =
        "6qk/7p/2p2p1B/4R2P/4P1Q1/1p4P1/5P2/6K1 w - - 1 43";

    for (int depth = 3; depth <= 6; ++depth) {
      const std::string title =
          "mate by a hanging quiet, depth " + std::to_string(depth);
      const search_t result = search_fen(mate_by_a_hanging_quiet, depth);

      REQUIRE_MESSAGE(result.mate_found, title);
      REQUIRE_MESSAGE(result.mate_in == 2, title);
    }

    // S095's own row: a forced mate the **unguarded** no-table-move reduction
    // hides. That term adds a ply of reduction at every node whose table entry
    // carries no move, which is the whole of a cold fixed-depth search, and
    // more reduction on a late quiet is this repository's recurring way of
    // hiding a mate -- null move pruning hid a mate in two at depth 0, late
    // move reduction reduced the mating move at the root, and both were caught
    // by a case like this one and by no benchmark.
    //
    // **Read at S286 and unmoved, by construction.** This case builds its own
    // search state, which carries no pawn correction table, and drives no UCI
    // path, so S099's relanded correction cannot reach it.
    // Confirmed: S230's depths give the parent's mate distances on S286's
    // library at 3 to 12, distance for distance, and J01 and J02 still fail
    // this row (`adocs/data/S286_rows.log`).
    // GOLDEN (DEC-142): the position, the depth 8 and the distance 4 below.
    // Re-derive: `~/.venv/chess/bin/python adocs/data/S095_mine_mate_row.py
    // candidates` then `adocs/data/S230_mine_r01_row.py depths` over depths 3
    // to 12 on the shipped tree and again with the guard opened, then
    // `S095_mine_mate_row.py pick`. No separator in 3..12 re-mines one band
    // deeper by the same scripts, never by hand (DEC-288).
    // Moves legitimately on: any change to ordering, pruning or reduction.
    // Margin: exact -- the row asserts the distance too.
    //
    // **RE-MINED AT S285, BECAUSE THE ROW HAD STOPPED SEPARATING (DEC-142,
    // DEC-288).** The row before it, depth 8 and distance 2,
    //     4brbr/p2p1p1p/P2P1P1P/6R1/8/K7/8/1k6 w - - 0 1
    // reports its mate at 8 with the guard opened as well on `fd33954`, S261's
    // engine as S023's revert left it. Its cells at depths 3 to 12:
    //     shipped        2 2 2 2 - 2 2 - 2 -
    //     guard opened   2 2 2 2 - 2 - 2 2 2
    // so it held nothing at its own depth. S023 found it so on its parent and
    // re-mined it on its candidate; that row left with the revert, and the one
    // below is the script's pick on the reverted tree. S095's procedure as
    // S234 and S023 ran it: the 141 candidates of
    // `adocs/data/S095_candidates.tsv` (the pool and the oracle did not move)
    // swept 3 to 12 on both builds of a clean fixture, then `pick`. 22
    // separate; the rule takes the longest shipped run, six depths, and the
    // lowest depth lost in it: the row below at **8**, shipped `d7-d12`
    // against the guard-opened build's `d7 d9-d12`, distance 4 at every one
    // (`adocs/data/S285_remine_extra_ply.log`). It is the position S023's
    // re-mine took on its candidate, reached here by the script alone. Not
    // read off the board: stockfish through python-chess at depth 20 answers
    // `#+4`, `Kc6 Rc3+ Qxc3 d2 Qg7 d1=R Qb7#`, and the candidates file lists
    // Kc6 and Qg7 as the mating side's quiets on that line, the class this
    // term reduces.
    //
    // **RE-MINED AT S234, AND ONLY THE DEPTH MOVED: 11 -> 8.** That step
    // decides reverse futility on the table-tightened estimate, which prunes
    // more where an entry carries a certified lower bound. On its tree the row
    // before S285 kept its mate in 2 at every swept depth **but 11** -- d3 to
    // d10 and d12 all report 2 -- so the old depth stopped being true of the
    // shipped build while the position did not. The script's own pick rule,
    // re-run whole on that tree, returned **this same position** at depth 8,
    // where the shipped build reports the mate and the unguarded one does not
    // (`adocs/data/S234_remine.log`). The old depth was kept in this block for
    // the same reason S236's old row was: an H0 on S234 would have flipped
    // `RfpTtEstimate` to 0, which restores the parent's tree to the node, and
    // 11 would have come back as a revert rather than a second re-mine. S234
    // read H1 and `RfpTtEstimate` ships at 1, so the 11 stays as history.
    //
    // **RE-MINED AT S236 AND RESTORED WHEN THAT STEP'S TERM LEFT, AND BOTH
    // FACTS ARE HISTORY THIS BLOCK KEEPS.** S236 gave a late quiet's reduction
    // a fraction of a ply of the move's own history. On that tree the row
    // before S285 stopped being true of the shipped build -- it reported the
    // mate as a 3 at depth 11 and no mate at all at 12 -- so it was re-derived
    // by the script above, and the row the pick rule returned was
    // `8/8/8/4k3/6q1/p1p1p3/P1P1P3/RBRB1K2 b - - 0 1` at depth 9, distance 2,
    // whose shipped profile was every depth from 3 to 12 with the unguarded
    // build losing 9 alone (`adocs/data/S236_remine.log`). That step's two
    // verdicts then read a walk and a zero, the term left the tree (DEC-231),
    // and **the row before S285 came back with it** -- a revert of one line,
    // which is why the replacement was recorded here rather than the old row
    // deleted. The lesson is S188's and this is its third instance: a mined
    // row is a property of the tree it was mined on.
    //
    // **Mined, not chosen** (CHESS): 297 labelled mates from this project's own
    // positions, 141 of them keeping a quiet, non-checking, non-promotion move
    // of the mating side on the oracle's line -- the only class late move
    // reduction can touch -- swept over depths 3 to 12 on the shipped tree and
    // again with the site's `const bool no_tt_move = tt_move == 0;` made
    // `= true`, so the ply lands whether or not the entry has a move. At S095
    // 28 of the 141 separated the two builds somewhere and the row before S285
    // was the one the rule pre-registered in the script's header returned: the
    // lowest depth the shipped build reports the mate at and the unguarded
    // build does not, tie-broken by the longest run of consecutive shipped
    // depths. S285 ran the same rule over the same 141 on its own tree.
    //
    // What that rule bought and what it cost, stated rather than hidden: on the
    // tree S095 mined it on, that row's shipped profile was **every depth from
    // 3 to 12** and the unguarded build lost exactly one of them, 11, finding
    // the mate again at 12; on S234's tree the shipped profile was d3 to d10
    // and d12, and the unguarded build lost 8. Rows
    // with a wider separation are in the same recorded sweep -- one loses the
    // two lowest depths of its profile, three lose their profile outright --
    // and each has a shipped run of one or two depths, which is what the
    // tie-break was written to avoid. One of them was read and rejected on a
    // second ground the rule does not cover: the engine reports its distance as
    // 5, 5, 6, 5 over its four depths, and a row whose distance moves cannot
    // carry `mate_in`.
    //
    // The row before S285, not read off the board (CLAUDE.md): row 19 of
    // `adocs/data/S145_mate_set.tsv`, motif `rook0_flip`, proved mate in 2 by
    // that file's exhaustive AND/OR search with `g5c5` -- a **quiet** rook
    // move, the class this term reduces -- as its key, and stockfish through
    // python-chess agrees at depth 20 with `Rc5 Ka1 Rc1#`.
    // **Observed red, then green, and this is that observation**: with the
    // guard opened, `./test_search --test-case="pruning does not hide a forced
    // mate"` fails here at `REQUIRE( result.mate_found )`, `values:
    // REQUIRE( false )`, a fatal REQUIRE, and passes with the guard in place.
    // The mutation was applied by hand, observed and reverted -- the S033
    // protocol -- and the log is `.tuning/coord/S095_observe_red.log`, re-taken
    // at the new depth in `.tuning/coord/S234_observe_red.log` and for S285's
    // row at the end of `adocs/data/S285_remine_extra_ply.log`.
    const std::string mate_the_extra_ply_hides =
        "k7/6Q1/3K4/pp6/1P6/r2p4/8/8 w - - 2 80";

    {
      const std::string title = "mate the extra ply hides, depth 8";
      const search_t result = search_fen(mate_the_extra_ply_hides, 8);

      REQUIRE_MESSAGE(result.mate_found, title);
      REQUIRE_MESSAGE(result.mate_in == 4, title);
    }

    // **Retired at S083 (DEC-313 (4)); the note where the row stood says
    // why, and what follows down to it is the row's history.**
    //
    // S097 verdict 2's own row, and the accepts' clause for the multicut: a
    // forced mate **inside the depth the multicut prunes**. The rule lets the
    // verification search end the node on its own fail-soft score wherever
    // that score reaches the node's beta, and the guard this row holds is the
    // one that keeps a mate-range value from being what it hands back -- a
    // half-depth search under a window below the entry's score is the
    // instrument that misses a mate, so a mate distance out of one is a
    // distance nothing proved.
    //
    // **Read at S286 and unmoved, by construction.** This case builds its own
    // search state, which carries no pawn correction table, and drives no UCI
    // path, so S099's relanded correction cannot reach it.
    // Confirmed: S097's sweep gives the parent's distances and node counts on
    // S286's library at 7 to 14, and E21 still fails this row
    // (`adocs/data/S286_rows.log`).
    // GOLDEN (DEC-142) until its retirement: the depth 10, and the position
    // with it. Re-derived with the six commands in
    // `adocs/data/S097_mine_mate_row.py`'s own header, which are the ones
    // that were run and are written out there
    // with every input named -- candidates, the shipped sweep, the same sweep
    // against a library built with `E21_multicut_mate_band_gate_dropped`
    // applied, the derived separator set, the firing witness over it, and the
    // pick. Every stage takes `--fens` explicitly: a stage defaulting to a
    // file a later stage writes is a recipe that cannot be followed, which is
    // what this block said until the fast check read it. **Since S131 the
    // witness and the pick run in the script's guard mode**, `--mode guard`
    // (DEC-238): this row witnesses a guard, so the firing witness is taken
    // on a tune library built with E21 applied, and the header's guard-mode
    // stages 5 and 6 are the ones that derived the row below.
    // Moves legitimately on: any change to the singular block, to pruning or
    // to ordering. Margin: exact -- the row asserts the distance too.
    //
    // **Mined, not chosen** (CHESS): 269 candidates, every labelled mate of
    // S230's own pool that stockfish at depth 20 in a fresh process still
    // calls a forced mate in 2 to 6, swept over depths 11 to 14 -- the range
    // starts there because the block wants `ply > 0` at a remaining depth of
    // at least `SeMinDepth` and a `search_fen()` root is at ply 0 -- on the
    // shipped build and again with the mate guard dropped. **Three of the 269
    // separate the guard anywhere in that range and only this one loses the
    // mate**: the other two report a different distance instead, #7 read as
    // #6 and #6 read as #7, which is a red case the rule in the script's
    // header deliberately does not take. That the rule is live here is the
    // engine's word and not an argument -- the tune build at `SeMultiCut` 0
    // against 1 gives different node counts on this position at depths 13 and
    // 14 and identical ones at 11 and 12.
    //
    // Not read off the board (CLAUDE.md): python-chess reports `is_valid()
    // True`, `is_check() False`, 23 legal moves of which 2 are captures and
    // none a promotion, and stockfish at depth 20 through python-chess reports
    // **`#+5` in 7918 nodes, pv Qa7 Qf3+ Kg1 Qd1+ Kh2 Qh1+ Kxh1 g5 Qg7#**.
    // **Observed red, then green**: with the guard dropped,
    // `./test_search --test-case="pruning does not hide a forced mate"` fails
    // here at `REQUIRE( result.mate_found )`, a fatal REQUIRE, and passes with
    // the guard in place. The mutation was applied by hand, observed and
    // reverted -- the S033 protocol -- and the log is
    // `.tuning/coord/S097_v2_mate_row_red.log`.
    //
    // **RE-MINED AT S236 v2 AND RESTORED WHEN THAT STEP'S TERM LEFT.** S236 v2
    // halved the fractional history term's reach -- `LmrHistClamp` 2048 to
    // 1024, DEC-231's one pre-registered follow-up -- and on that tree S097's
    // row stopped being true of the shipped build: `mate_found` was false at
    // its own depth 14, where the same row had held at 2048. It was re-derived
    // by its own script (DEC-142) and **exactly one of the 269 candidates
    // separated there**, `2r4r/kq3pb1/N3p1p1/QPp1Pn1p/2PPRP2/7P/5BP1/R5K1
    // w - - 1 31` at depth 14, mate in 6, a cell costing 38927874 nodes and
    // 4.5 s against S097's row's 0.65 s (`adocs/data/S236_v2_remine.log`).
    // That verdict then read a zero, the term left the tree and **S097's row
    // came back with it** -- a revert of one line and one distance, which is
    // why the replacement was recorded rather than that row deleted. The cost
    // came back too: the case is a second and a half shorter for it.
    //
    // **RE-MINED AT S113, AND THE POSITION MOVED.** Everything above this
    // paragraph describes S097's own row,
    // `4N3/8/3P1ppk/4p2p/4P2P/1n1P2P1/Q4PK1/3q4 w - - 5 46`; its successor is
    // S113's re-mine. ProbCut (S113) ends a non-PV node on a good capture
    // whose shallow search clears `beta + ProbCutMargin`, which is "any change
    // to pruning", and on its tree -- rebased onto S112's per-move futility in
    // the quiescence the preliminary calls (DEC-236) -- S097's row stopped
    // being true of the shipped build: no mate at its depth 14, and over 11 to
    // 14 the shipped build reads it `- - m5 -`, the mate at 13 alone. The row
    // held on each change alone: on `308b388` (S112 without ProbCut) and on
    // `1e9827d` with ProbCut (without S112). Re-derived by its own script
    // (DEC-142, DEC-233), stages 2 to 6 on the rebased tree, stage 1 not re-run
    // because the 269 candidates and their oracle did not move: **three of the
    // 269 separate E21 there**, and the rule takes
    // `1r2r2k/8/p2pp1Q1/8/1PppP3/P2q3P/6P1/1R3RK1 w - - 0 35` at depth 14, mate
    // in 4 -- shipped `d13 d14`, guard dropped `d13`, the only shipped run of
    // two; S097's row separates at 13 and the third candidate at 14, each on a
    // run of one. The multicut changes the tree on it at 12, 13 and 14
    // (`SeMultiCut` 0 against 1 in the tune build). Its cell costs 16599756
    // nodes and about 2.4 s where S097's row cost 1434773 nodes at the same
    // depth on this tree (`adocs/data/S113_remine_s097.log`, the whole pick).
    // Not read off the board (CLAUDE.md): python-chess reports `is_valid()`
    // True, `is_check()` False, 38 legal moves of which 2 are captures and none
    // a promotion, and stockfish at depth 20 in a fresh process through
    // python-chess reports **`#+4` for White in 332147 nodes, pv Rf7 Qe3+ Kh1
    // Qh6 Qxh6+ Kg8 Qg7#**, the label `adocs/data/S097_candidates.tsv` already
    // held. **Observed red, then green**: with E21 applied, `./test_search
    // --test-case="pruning does not hide a forced mate"` fails here at
    // `REQUIRE( result.mate_found )` and passes with the guard in place --
    // `.tuning/coord/S113_rb_red.log`, where B04, ProbCut's own defender-gate
    // mutant, is red here as well. S097's row is the row of the tree
    // without ProbCut: `ProbCut` 0 is `308b388`'s engine to the node, so an H0
    // on S113 restores it as a revert of one line and one distance.
    //
    // **RE-MINED AT S131, IN THE SCRIPT'S GUARD MODE (DEC-238), AND THE
    // POSITION MOVED AGAIN.** S131 lets quiescence search a queen promotion
    // that takes nothing, which is "any change to pruning or to ordering",
    // and on its tree -- rebased onto S113's `3c7cf84` -- S113's row,
    // `1r2r2k/8/p2pp1Q1/8/1PppP3/P2q3P/6P1/1R3RK1 w - - 0 35` at depth 14,
    // mate in 4, stayed green and stopped separating: the shipped and the
    // guard-dropped builds both report its mate at 12, 13 and 14, and a
    // targeted `tools/mutation_check.py --only
    // E21_multicut_mate_band_gate_dropped` scored E21 a survivor of the whole
    // fast suite. The script re-run in its default mode found one candidate
    // separating the two builds and refused it, because its first condition
    // asks the shipped build whether the multicut fires on the row, and on a
    // row that witnesses a guard the guard is what keeps the shipped rule
    // still. DEC-238 takes that witness on the mutant's build instead, and
    // stages 2 to 6 re-run with `--mode guard` take
    // `7k/5p1p/p2p1N2/2p2P2/4P3/1r3n1P/3K2R1/6R1 w - - 2 42` at depth 14,
    // mate in 6 -- shipped `d11 d12 d13 d14`, guard dropped `d11 d12 d13`,
    // the mutant's multicut changing the tree at 14 and the shipped one at no
    // depth -- the only candidate that separates. Its cell costs 1688502
    // nodes and about 0.26 s, where S113's row cost 13206867 and about 2.0 s
    // at the same depth on this tree (`adocs/data/S131_remine_s097.log`,
    // both modes' picks and every cell).
    // Not read off the board (CLAUDE.md): python-chess reports `is_valid()`
    // True, `is_check()` **True** -- the root is in check and at ply 0, which
    // the block never reaches -- 4 legal moves, no capture and no promotion,
    // and stockfish at depth 20 in a fresh process through python-chess
    // reports **`#+6` for White, the side to move, in 8285 nodes, pv Kc1
    // Rc3+ Kb2 Ng5 Rxg5 Rb3+ Kxb3 c4+ Kc3 a5 Rg8#**, the label
    // `adocs/data/S097_candidates.tsv` already held. **Observed red, then
    // green**: with E21 applied, `./test_search --test-case="pruning does not
    // hide a forced mate"` fails here at `REQUIRE( result.mate_found )` and
    // passes with the guard in place (`.tuning/coord/S131_rbg_red.log`).
    // S113's row is the row of the tree without S131, and on an H0 it has to
    // come back: `QsQueenPromotions` 0 is `3c7cf84`'s engine to the node, on
    // which this row reports no mate at 14 and S113's separates E21 again --
    // a revert of one line and one distance.
    //
    // **RE-MINED AT S022'S SECOND VERDICT, IN THE SCRIPT'S GUARD MODE, AND
    // RESTORED WHEN THE EARLY-OUT LEFT.** That verdict added a node-level
    // delta early-out to quiescence, which is "any change to pruning", and on
    // its tree -- `58585f8` with the early-out in -- the row below stayed
    // green and stopped separating: the shipped and the guard-dropped builds
    // both reported its mate at every depth from 11 to 14, and
    // `tools/mutation_check.py --only E21` on a fixture of the candidate
    // scored E21 killed by S243's direct case alone, the sign
    // `DEV_MANUAL.md`'s row for this golden names. Stages 2 to 6 re-run with
    // `--mode guard` (DEC-238), stage 1 not re-run, took S097's own row,
    // `4N3/8/3P1ppk/4p2p/4P2P/1n1P2P1/Q4PK1/3q4 w - - 5 46` at depth 14, mate
    // in 5 -- shipped `d13 d14`, guard dropped `d13`, a cell of 6580581 nodes
    // and about 0.8 s -- observed red under E21 and green shipped
    // (`adocs/data/S022_v2_remine_s097.log`). The verdict's reading took the
    // early-out out and **this row came back with it, byte for byte** -- a
    // revert of one line and one distance. On the tree it came back to,
    // S244's screen in it, E21 applied by hand turns it red again at
    // `REQUIRE( result.mate_found )` (`.tuning/coord/S022_rm/e21_case.log`).
    //
    // **RE-MINED AT S114'S FIRST VERDICT, IN THE SCRIPT'S GUARD MODE, AND
    // RESTORED WHEN THE TERM LEFT.** That verdict added a static-score term
    // to the null move's reduction, which is "any change to pruning", and on
    // its tree -- the term at `NullMoveEvalCap` 8 and the gate at 0 (DEC-243),
    // on the tree S022 verdict 2's removal leaves -- the row below stayed
    // green and stopped separating: with E21 applied the case passed, the
    // shipped and the guard-dropped builds both reporting its mate in 6 at 13
    // and 14 and neither at 11 or 12 (`.tuning/coord/S114b_logs/e21_case.log`).
    // Stages 2 to 6 re-run with `--mode guard` (DEC-238), stage 1 not re-run,
    // took `R2Q1bk1/5q2/4bP1p/2p1P3/3pB3/7P/2P3PK/8 w - - 3 50` at depth 13,
    // mate in 5 -- shipped `d11 d12 d13 d14`, guard dropped `d11 d12 d14`, a
    // cell of 6637574 nodes and about 2.2 s -- observed red under E21 and
    // green shipped; stockfish's own mate search, `go mate 5` in a fresh
    // process, read the distance that row asserted where its depth-20 label
    // read #6 (`adocs/data/S114_rb_remine_s097.log`). The verdict's reading
    // took the term out and **this row came back with it, byte for byte**,
    // its depth 14 and its distance 6 with it -- a revert of one line, one
    // depth and one distance. On the tree it came back to, E21 applied by hand
    // turns it red again at `REQUIRE( result.mate_found )`, after 40 of the
    // case's assertions passed (`.tuning/coord/S114_rm/hand_checks.log`). The
    // first build, on S022 verdict 2's tree `6e8bc63`, had re-mined S097's row
    // to S188's `1R6/8/2p3p1/P5P1/1p2b2P/4k3/6pK/8 b - - 1 54` at depth 14,
    // mate in 5 (`adocs/data/S114_remine_s097.log`), a tree S114 never landed
    // on.
    //
    // **RE-MINED AT S114'S SECOND VERDICT, IN THE SCRIPT'S GUARD MODE, AND
    // RESTORED WHEN THE GATE LEFT.** That verdict turned on the null move's
    // entry gate, `NullMoveEvalGate` 1, which is "any change to pruning", and
    // on its tree -- the tree S115 leaves --
    // S131's row stayed green and stopped separating: with E21 applied the
    // case passed (`.tuning/coord/S114_v2/e21_multicut_row.log`). Stages 2 to 6
    // re-run with `--mode guard` (DEC-238) and in the default mode for the
    // record, stage 1 not re-run -- the 269 candidates, byte-identical to the
    // S114 rebase's list -- and **two of the 269 separate**; both modes take
    // `4Q3/p7/2p2p2/P3n2k/7P/2P3P1/5q2/7K b - - 4 42` at depth 14, mate in 6
    // -- shipped `d13 d14`, guard dropped `d13`, the longer shipped run, the
    // mutant's multicut changing the tree at 11 to 14 -- a cell of 1242164
    // nodes and about 0.22 s; the other, S188's `1R6/8/2p3p1/P5P1/1p2b2P/4k3/
    // 6pK/8 b - - 1 54`, separates on a run of one (`adocs/data/
    // S114_v2_remine_s097.log`, every stage and both picks). Not read off the
    // board (CLAUDE.md): python-chess reports `is_valid()` True, `is_check()`
    // **True** -- the root is in check at ply 0, which the block never reaches
    // -- 4 legal moves, no capture and no promotion, Black to move, and
    // stockfish at depth 20 and at depth 30, each in a fresh process through
    // python-chess, reports **`#+6` for Black, the side to move, pv Kg4 Qe6+
    // Kxg3 Qg8+ Ng4 Qxg4+ Kxg4 h5 Kg3 c4 Qf1#**, a line python-chess reads as
    // ending in checkmate, and the label `adocs/data/S097_candidates.tsv`
    // already held. **Observed red, then green**: with E21 applied the case
    // fails here at `REQUIRE( result.mate_found )` and passes with the guard
    // in place (`.tuning/coord/S114_v2/e21_multicut_row_new.log`). The
    // verdict's reading -- no verdict at the cap, a zero -- took the gate out
    // with its switch and **S131's row came back, byte for byte**, a revert of
    // one line: the reverted tree is `465b43b`'s engine to the node. On it, E21
    // applied by hand turns the row red again at `REQUIRE( result.mate_found )`
    // (`.tuning/coord/S114_v2rm/e21_case.log`).
    //
    // **RE-MINED AT S259, IN THE SCRIPT'S GUARD MODE, AND S114 VERDICT 2'S
    // ROW CAME BACK.** No verdict moved it this time: the tree did, between
    // S114's reading and S120, and S120's finding 9 read the row silent on
    // `1eaa776`. On `338705e`, the tree S119's H1 left, S131's row stayed
    // green and did not separate -- the shipped and the guard-dropped builds
    // both report its mate in 6 at 11, 13 and 14 -- and a targeted
    // `tools/mutation_check.py --only E21` on a fixture of that tree scored
    // E21 killed by S243's direct case alone, the sign `DEV_MANUAL.md`'s row
    // for this golden names. Stages 2 to 6 re-run with `--mode guard`
    // (DEC-238) and in the default mode for the record, stage 1 not re-run --
    // the 269 candidates, byte-identical to S114 verdict 2's list -- and
    // **two of the 269 separate**; both modes take
    // `4Q3/p7/2p2p2/P3n2k/7P/2P3P1/5q2/7K b - - 4 42` at depth 14, mate in 6
    // -- shipped `d12 d13 d14`, guard dropped `d12 d13`, the longer shipped
    // run, the mutant's multicut changing the tree at 13 and 14 -- a cell of
    // 2191754 nodes and about 0.31 s; the other,
    // `5R2/2p2R1p/7k/n7/8/1p1B4/3q2PP/7K w - - 6 42`, separates at 13 on a
    // run of two (`adocs/data/S259_remine.log`, every stage and both picks).
    // Not read off the board (CLAUDE.md): python-chess and stockfish at depth
    // 20 in a fresh process read it as S114 verdict 2's paragraph above
    // records -- `#+6` for Black, the side to move, the same pv, the root in
    // check with 4 legal moves -- re-taken in the same log. **Observed red,
    // then green**: with E21 applied the case fails here at `REQUIRE(
    // result.mate_found )` and passes with the guard in place (the same log).
    //
    // The rows this case has carried, and the tree each belongs to:
    //
    //     pre-S236, again after S236 v2, and on `308b388`, S097's row:
    //         "4N3/8/3P1ppk/4p2p/4P2P/1n1P2P1/Q4PK1/3q4 w - - 5 46"
    //         depth 14, mate_in 5
    //     S236 v1, the term at LmrHistClamp 2048: S097's row still held
    //     S236 v2, the term at 1024:
    //         "2r4r/kq3pb1/N3p1p1/QPp1Pn1p/2PPRP2/7P/5BP1/R5K1 w - - 1 31"
    //         depth 14, mate_in 6, 38927874 nodes, about 4.5 s
    //     S113, ProbCut on S112's tree, and on `3c7cf84`:
    //         "1r2r2k/8/p2pp1Q1/8/1PppP3/P2q3P/6P1/1R3RK1 w - - 0 35"
    //         depth 14, mate_in 4, 16599756 nodes, about 2.4 s
    //     S131, quiet queen promotions on `3c7cf84`, guard mode (DEC-238),
    //     on `58585f8`, again after S022 verdict 2's reading, and again
    //     after S114 verdict 1's, through S115, and again after S114
    //     verdict 2's reading, until S120's finding 9 read it silent on
    //     `1eaa776`:
    //         "7k/5p1p/p2p1N2/2p2P2/4P3/1r3n1P/3K2R1/6R1 w - - 2 42"
    //         depth 14, mate_in 6, 1688502 nodes, about 0.26 s
    //     S022 verdict 2, the delta early-out on `58585f8`, guard mode:
    //         S097's row, depth 14, mate_in 5, 6580581 nodes, about 0.8 s
    //     S114 verdict 1, the static-score term on the tree S022 verdict 2's
    //     removal leaves, guard mode:
    //         "R2Q1bk1/5q2/4bP1p/2p1P3/3pB3/7P/2P3PK/8 w - - 3 50"
    //         depth 13, mate_in 5, 6637574 nodes, about 2.2 s
    //     S114 verdict 2, the null move's entry gate on S115's tree, guard
    //     mode:
    //         "4Q3/p7/2p2p2/P3n2k/7P/2P3P1/5q2/7K b - - 4 42"
    //         depth 14, mate_in 6, 1242164 nodes, about 0.22 s
    //     S259, `338705e`, the tree S119's H1 left, guard mode, the same
    //     position again:
    //         "4Q3/p7/2p2p2/P3n2k/7P/2P3P1/5q2/7K b - - 4 42"
    //         depth 14, mate_in 6, 2191754 nodes, about 0.31 s
    //     S261, the lane's vector on `870d210`, guard mode (DEC-278,
    //     482cbbe), into the sweep's own range on that tree -- `SeMinDepth` 6,
    //     so 7 to 10 -- where S259's row is found at 11, 12 and 14 and nowhere
    //     inside it; two of the 269 candidates separate, and the rule takes
    //         the row below, depth 10, mate_in 5, 1023029 nodes, about 0.14 s
    //     shipped `d8 d9 d10` against the guard-dropped build's `d8 d9`, the
    //     mutant's multicut firing at 8, 9 and 10; stockfish at depth 20 in a
    //     fresh process through python-chess reads **`#+5`** for Black, the
    //     side to move, pv g6f4 b2d4 e5d4 b4b2 f4h3 g1h2 f3g3 h2h1 g3g1, a line
    //     python-chess reads as ending in checkmate; python-chess reports
    //     `is_valid()` True, `is_check()` False, 35 legal moves, 4 captures.
    //     The six commands are `adocs/data/S097_mine_mate_row.py`'s own, run
    //     by the S261 worktree's `.tuning/coord/S261/remine.sh`, evidence in
    //     its `.tuning/coord/S261/remine/`.
    //
    //         "6k1/5pp1/6np/1PP1p3/1Q2P1P1/3r1q1P/1B1R4/6K1 b - - 0 42"
    //         depth 10, mate_in 5, until S083 retired it (DEC-313 (4))

    // **S188 re-mined S097's row and its H0 put that row back.** While the
    // check extension was in the tree S097's row stopped separating -- the
    // guard-dropped build found its mate at depth 14 too -- and the re-mine
    // picked `1R6/8/2p3p1/P5P1/1p2b2P/4k3/6pK/8 b - - 1 54`, which separated
    // there. On the reverted tree that row does not: a targeted
    // `tools/mutation_check.py --only E21` on a fixture of this `src/` scored
    // **E21 a survivor** under it and S097's row killed it again, so the
    // golden that separates on the tree that ships is the one that stays. The
    // re-mine and both runs are recorded in `adocs/data/S188_remine.log`,
    // `adocs/data/S188_mutation_pass.tsv` and
    // `adocs/data/S188_mutation_targeted.tsv`, and the lesson is in the step
    // file: a mined row is a property of the tree it was mined on.
    //
    // **RETIRED AT S083, BY THE OWNER (DEC-313 (4)).** S261's row, the last
    // in the list above, stood here as "mate the multicut hides, depth 10".
    // At S083's constants the shipped build reports its mate at 9, 11 and 12
    // and not at 10 (`adocs/data/S083s_rows.txt`), and on `cd50178`'s tree,
    // with the same constants, its six commands over 7..10 found no
    // separating candidate among the 269 to replace it
    // (`adocs/data/S083r_remine_multicut.log`). S291 traced the loss by tool to
    // reverse futility at the mated side's ply-3 node, DEC-158's measured
    // price, and not to the multicut: `SeMultiCut` 0 does not bring the mate
    // back and E21 loses it the same way
    // (`adocs/plan_done/S291_multicut_row_lost_under_s083_paste.md`, section
    // 3). The owner took S291's option (b): retire the row with S083's
    // landing rather than buy it back with `RfpMaxDepth` 4, which DEC-158's
    // H0 priced. The guard the row stood for keeps S243's direct case, "the
    // multicut never ends a node on a mate from its verification", which
    // kills `E21_multicut_mate_band_gate_dropped` on its own
    // (`adocs/data/S291_e21_direct.log`; this tree's pass,
    // `adocs/data/S083s_mutation.tsv`). A revert of S083 brings the row back
    // with its constants. The ProbCut row below no longer sits behind this
    // row's fatal REQUIRE.

    // S113's own row, and the accepts' clause for ProbCut: a forced mate
    // **inside the depth ProbCut prunes**. The block ends a node on a good
    // capture whose shallow search clears `beta + ProbCutMargin`, and the
    // guard this row holds is the defender's mate-band edge, `beta >
    // -MATE_MIN`: at a node losing to a forced mate, beta is a mate bound
    // against the side to move, every shallow score clears the bar, and the
    // shallow search is exactly the instrument that misses the mate -- S165's
    // hazard, and the once-per-thousand miss the origin paper itself reports.
    //
    // **Read at S286 and unmoved, by construction.** This case builds its own
    // search state, which carries no pawn correction table, and drives no UCI
    // path, so S099's relanded correction cannot reach it.
    // Confirmed: S277's sweep gives the parent's distances and node counts on
    // S286's library at 7 to 12, and B04 still fails this row
    // (`adocs/data/S286_rows.log`).
    // GOLDEN (DEC-142): the position, the depth 10 and the distance 6 below
    // (depth 9 and distance 5 from S125 to S101, depth 10 and distance 4 from
    // S121 to S125, 5 from S261 to S121, the re-mines at the end of this
    // block). Re-derive with the six commands in
    // `adocs/data/S277_mine_mate_row.py`'s own header: the candidate list, the
    // shipped sweep, the same sweep against a library built with
    // `B04_probcut_defender_gate_dropped` applied, the separator set, the
    // firing witness over it, and the pick. **Since S277 the witness and the
    // pick run in guard mode**, `--mode guard` (DEC-238): this row witnesses a
    // guard, so the witness is taken on a tune library built with B04 applied.
    // The script is S113's miner, `adocs/data/S113_mine_mate_row.py`, with
    // S097's `--mode` passed through; S113's script has no mode and derived
    // every row below in what is now the default one. On `338705e` S277's
    // guard-mode stages reproduce S259's guard witness cell for cell and take
    // this row
    // (`adocs/data/S277_repro.log`).
    // Moves legitimately on: any change to ProbCut, to pruning or to ordering.
    // Margin: exact -- the row asserts the distance too.
    //
    // **Mined, not chosen** (CHESS): S097's own 269 candidates, every labelled
    // mate of S230's pool that stockfish at depth 20 in a fresh process calls
    // a forced mate in 2 to 6, swept over depths 9 to 12 -- the block wants
    // `ply > 0` at a remaining depth of at least `ProbCutMinDepth` and a
    // `search_fen()` root is at ply 0 -- on the shipped build and again with
    // the guard dropped. On the tree this row belongs to -- S113 rebased onto
    // S112's per-move futility in quiescence, `308b388` (DEC-236) -- **six of
    // the 269 separate the two builds, two lose the mate and four move its
    // distance** (the four are a red case the pick rule deliberately does not
    // take); the `ProbCut` switch moves the tree on all six. This row is the
    // pick: shipped `d11 d12`, guard dropped `d12`, a shipped run of two tied
    // with the other and taken on the cheaper cell, 351428 nodes and 50 ms at
    // its depth against 10748080 and 1792. `adocs/data/S113_mine.log` holds
    // the whole pick table.
    //
    // **RE-MINED AT S113's FAST CHECK, AND THE POSITION MOVED.** The first
    // landing searched the capture's child at `depth - 4`, a node-level pair
    // of (5, 8) against a margin fitted on (4, 8); the offset went to 5 and
    // the row was re-derived by its script rather than carried. The row mined
    // on the offset-4 tree, `1R6/8/2p3p1/P5P1/1p2b2P/4k3/6pK/8 b - - 1 54` at
    // depth 12, mate in 5, no longer separates -- both builds report its mate
    // at every depth from 9 to 12 (`adocs/data/S113_mine_offset4.log`).
    // Kept here as history, the way S097's rows keep theirs.
    //
    // **RE-MINED AGAIN AT S113's REBASE, AND THE POSITION MOVED AGAIN.** The
    // step was built on `1e9827d` while S112's SPRT ran; S112 read a zero and
    // its code stayed (DEC-236), so ProbCut landed on a tree whose quiescence
    // -- the one its preliminary calls -- skips futile captures, and the row
    // was re-derived there by its script rather than carried (DEC-233). The
    // row mined at the fast check, `8/8/1P6/P7/5k2/4p2P/2r5/6K1 b - - 0 60`
    // at depth 11, mate in 4 -- shipped `d9 d10 d11`, guard dropped
    // `d9 d10 d12` on `1e9827d` -- no longer separates: on the rebased tree
    // the shipped build reports its mate at 10 and 12 and not at 11, and the
    // guard-dropped build at 10, 11 and 12 (`adocs/data/S113_mine_1e9827d.log`
    // is that tree's pick). Kept here as history too.
    //
    // Not read off the board (CLAUDE.md): python-chess reports `is_valid()
    // True`, `is_check()` **True** -- the root is in check, where the block
    // never runs, and the firing witness has the switch moving the tree below
    // it at every depth from 9 to 12 -- 7 legal moves, no capture and no
    // promotion, and stockfish at depth 20 in a fresh process through
    // python-chess reports **`#+5` for Black, the side to move, in 6947
    // nodes, pv Kg8 Qc4+ d5 Qxd5+ Qxd5 Kxh3 Rxf2 c4 Qg2#**, the label
    // `adocs/data/S097_candidates.tsv` already held. **Observed red, then
    // green**: with B04 applied, `./test_search --test-case="pruning does not
    // hide a forced mate"` fails first at the multicut row above -- on this
    // tree B04 hides that mate too -- and, with that row's two requirements
    // made non-fatal in a throwaway copy so the case runs on, fails here at
    // `REQUIRE( result.mate_found )`; it passes with the guard in place --
    // `.tuning/coord/S113_rb_red.log` (the two earlier rows' observations are
    // `S113_mate_row_red.log` and `S113_mate_row_red_offset4.log` beside it).
    // On S131's tree, where the multicut row above is DEC-238's, B04 fails
    // first at this row: `.tuning/coord/S131_rbg_mutation.log`.
    //
    // **RE-MINED AT S259, AND THE POSITION MOVED.** Everything above this
    // paragraph describes S113's row,
    // `5r2/2Q3k1/3p2p1/7p/p6P/P1P2q1b/5B1K/8 b - - 0 44` at depth 11, mate in
    // 5; its successor is S259's re-mine. No verdict moved it: the tree did,
    // and S120's finding 9 read the row silent on `1eaa776` -- B04 reading
    // it exactly as shipped. On `338705e`, the tree S119's H1 left, both
    // builds report its mate at 9, 11 and 12 and neither at 10, and a
    // targeted `tools/mutation_check.py --only B04` on a fixture of that tree
    // scored B04 killed by "probcut does not run with beta in the mate band"
    // alone. Re-derived by its own script (DEC-142), stages 2 to 6 of its
    // header, stage 1 its `fens` over the committed 269: **four of the 269
    // separate**, one moves only the distance (a red case the rule does not
    // take), and the rule takes `4rk2/1R6/6PP/2pR4/3n4/1p4K1/8/8 w - - 3 73`
    // at depth 11, mate in 6 -- shipped `d11 d12`, B04 `d12`, a shipped run
    // of two tied with one other and taken on the cheaper cell, 768752 nodes
    // and about 0.09 s against 6913112 and 0.9 s. The script's witness is
    // its default mode, as its header has it, and moves the tree at 9, 10
    // and 12 and not at 11, the row's own depth, where the shipped ProbCut
    // leaves the tree as it is and B04's loses the mate; the
    // same witness in guard mode (DEC-238), taken for the record on a tune
    // library built with B04 applied by `adocs/data/S259_b04_fires_guard.py`
    // (S113's script has no mode), moves it at every depth from 9 to 12
    // (`adocs/data/S259_remine.log`, both witnesses and the pick).
    // Not read off the board (CLAUDE.md): python-chess reports `is_valid()`
    // True, `is_check()` False, 30 legal moves of which 3 are captures and
    // none a promotion, and stockfish at depth 20 in a fresh process through
    // python-chess reports **`#+6` for White, the side to move, pv h7 Re3+
    // Kg4 Re4+ Kh5 Rh4+ Kxh4 Nf3+ Kg3 Nd2 h8=Q#**, a line python-chess reads
    // as ending in checkmate, the label `adocs/data/S097_candidates.tsv`
    // already held. **Observed red, then green**: with B04 applied the case
    // fails here at `REQUIRE( result.mate_found )` and passes with the guard
    // in place (the same log).
    //
    // **Re-mined at S261 in guard mode, DEC-278 (482cbbe).** The lane's vector
    // moves `ProbCutMinDepth` 8 -> 6, so the script's own range on that tree is
    // 7 to 10, and the row above -- `4rk2/1R6/6PP/2pR4/3n4/1p4K1/8/8 w - - 3
    // 73`, depth 11, mate in 6 -- is found at 11 and 13 and nowhere inside it.
    // `adocs/data/S277_mine_mate_row.py`'s six commands, run by the S261
    // worktree's `.tuning/coord/S261/remine.sh` (evidence in its
    // `.tuning/coord/S261/remine/`): six of the 269 candidates separate the
    // shipped build from B04's, four by the rule, and the pick takes the row
    // below at **depth 10, mate in 5**, shipped `d9 d10` against B04's `d9`,
    // the mutant's ProbCut firing at 7 to 10, 110157 nodes, about 14 ms.
    // python-chess reports `is_valid()` True and `is_check()` **True** --
    // Black to move in check, 3 legal moves, 1 capture -- and stockfish at
    // depth 20 in a fresh process through python-chess reads **`#+5`** for
    // Black, pv g7f7 g1f2 g5g2 f2e3 b1e1 e3f4 f3f2 f4f5 f2f1q, a line
    // python-chess reads as ending in checkmate. The root in check is the
    // drive's and not the block's: ProbCut is asked below it, where the
    // witness shows it firing.
    //
    // **Re-mined at S121, guard mode (DEC-142, DEC-238).** S121's mobility
    // table moved the tree: S261's row above,
    // `8/5Qk1/p2p4/2pP2q1/2P5/p4p2/6N1/1r2R1K1 b - - 0 61`, reports its mate in
    // 5 at 9, 11 and 12 and not at 10, the row's depth, on the candidate. The
    // six commands of adocs/data/S277_mine_mate_row.py's header, on the
    // candidate's libraries and B04's built from the candidate's tree: five of
    // the 269 separate, two by distance only, and the pick takes the row below
    // at **depth 10, mate in 4**, shipped `d9 d10` against B04's `d9`, the
    // mutant's ProbCut firing at 8 to 10, 67009 nodes, about 9 ms. Not read
    // off the board: python-chess reports `is_valid()` True, `is_check()`
    // False, 21 legal moves, no capture and no promotion; Stockfish at
    // 5000000 nodes through python-chess (DEC-319 (3)) reads **`#+4`** for
    // Black, the side to move, pv f4f3 h3h4 e3e2 g1h2 e2e1q h2h3 e1h1, a line
    // python-chess reads as ending in checkmate, the label
    // `adocs/data/S097_candidates.tsv` already held. **Observed red, then
    // green**: with B04 applied the case fails here at `REQUIRE(
    // result.mate_found )` and passes with the guard in place
    // (adocs/data/S121_goldens.txt).
    //
    // **Re-mined at S125, guard mode (DEC-142, DEC-238).** Its pawn structure
    // family moved the tree: S121's row above,
    // `8/8/1P6/P7/5k2/4p2P/2r5/6K1 b - - 0 60`, reports no mate at any depth
    // from 3 to 12 on the candidate. The six commands of
    // adocs/data/S277_mine_mate_row.py's header, on the candidate's libraries
    // and B04's built from the candidate's tree: three of the 269 separate, two
    // by distance only, and the pick takes the row below at **depth 9, mate in
    // 5**, shipped `d9` against B04's `d10` in the range 7 to 10 (`d9 d11 d12`
    // shipped over 3 to 12), the mutant's ProbCut firing at 7 to 10, 279892
    // nodes, about 45 ms. Not read off the board: python-chess reports
    // `is_valid()` True, `is_check()` False, 37 legal moves, 1 capture and no
    // promotion; Stockfish at 5000000 nodes through python-chess (DEC-319 (3))
    // reads **`#+5`** for White, the side to move, pv c4d5 f8g8 d6f5 b8b7 d7b7
    // g8f8 b7g7 f8e8 g7e7, a line python-chess reads as ending in checkmate,
    // the label `adocs/data/S097_candidates.tsv` already held. **Observed red,
    // then green**: with B04 applied the case fails here at `REQUIRE(
    // result.mate_found )` and passes with the guard in place
    // (adocs/data/S125_goldens.txt).
    //
    // **Re-mined at S101, guard mode (DEC-142, DEC-238).** Its threat family
    // left S125's row above still separating, shipped `d9` against B04's `d10`,
    // and the script's pick moved: the six commands of
    // adocs/data/S277_mine_mate_row.py's header, on the candidate's libraries
    // and B04's built from the candidate's tree: three of the 269 separate, one
    // by distance only, and the pick takes the row below, the cheaper cell of
    // the two runs of one, at **depth 10, mate in 6**, shipped `d10` against
    // B04's none in the range 7 to 10 (`d10 d11` shipped and `d11` under B04
    // over 3 to 12), the mutant's ProbCut firing at 7 to 10, 111261 nodes,
    // about 33 ms. Not read off the board: python-chess reports `is_valid()`
    // True, `is_check()` True, 4 legal moves, no capture and no promotion;
    // Stockfish at 5000000 nodes through python-chess (DEC-319 (3)) reads
    // **`#+6`** for White, the side to move, pv d2c1 b3c3 c1b2 f3g5 g2g5 c3b3
    // b2b3 c5c4 b3c3 a6a5 g5g8, a line python-chess reads as ending in
    // checkmate, the label `adocs/data/S097_candidates.tsv` already held.
    // **Observed red, then green**: with B04 applied the case fails here at
    // `REQUIRE( result.mate_found )` and passes with the guard in place
    // (adocs/data/S101_goldens.txt).
    //
    // **Re-mined at S126, guard mode (DEC-142, DEC-238).** At S126's refit the
    // row above reports no mate at depth 10 on the shipped build, and the six
    // commands of adocs/data/S277_mine_mate_row.py's header, on the paste's
    // libraries and B04's built from the same tree: six of the 269 separate,
    // and the pick takes the lowest depth, **depth 9, mate in 5**, shipped
    // `d8 d9 d10` against B04's `d8 d10`, the mutant's ProbCut firing at 7 to
    // 10, 136702 nodes, about 33 ms. Not read off the board: python-chess
    // reports `is_valid()` True, `is_check()` False, 35 legal moves, 1 capture
    // and no promotion; Stockfish at 5000000 nodes through python-chess
    // (DEC-319 (3)) reads **`#+5`** for Black, the side to move, pv c8c4 f7f4
    // g6g5 e5g5 g2g5 h4h3 c4f4 b4b5 f4h4, a line python-chess reads as ending
    // in checkmate
    // (adocs/data/S126_goldens.txt). S101's row, which a revert of S126's
    // paste puts back: "7k/5p1p/p2p1N2/2p2P2/4P3/1r3n1P/3K2R1/6R1 w - - 2 42"
    // at depth 10, mate in 6.
    const std::string mate_probcut_hides =
        "2r5/1p3R2/p5pk/3PQ3/1P5K/P7/6q1/8 b - - 0 65";

    {
      const std::string title = "mate probcut hides, depth 9";
      const search_t result = search_fen(mate_probcut_hides, 9);

      REQUIRE_MESSAGE(result.mate_found, title);
      REQUIRE_MESSAGE(result.mate_in == 5, title);
    }

    // S091's own cases, for the two rules that act on a **capture**. The one
    // above is answered by a quiet the block throws away; each of these is a
    // forced mate whose line runs through a capture, and each is lost when one
    // named guard of S091 is removed. Mutants and the depths they were
    // observed red at are in the table below; the mutant file is
    // tools/mutants/S091_capture_see.py.
    //
    // **Each row is read at one depth, and that is the position's own profile
    // rather than a depth chosen to pass.** Under this case's own search --
    // search_fen() calls search(), one fixed-depth negamax_at from a cold
    // table, not iterative deepening -- the mate distance is not monotone in
    // depth: the first two are reported at 7, not at 8, and again at 9, 10 and
    // 11, which is what reverse futility's ceiling does to a deep mate class
    // (S148, DEC-158). The shipped engine's `go depth N` reads these positions
    // as centipawn scores at those depths; the case is the guard, not a claim
    // about the UCI reply. The depth in the table
    // is where the shipped build reports the mate and the mutant does not; a
    // wider loop would assert a distance this engine does not claim.
    //
    // Not read off the board (CLAUDE.md). Every position comes from this
    // engine's own games -- the first three are rows of
    // `adocs/data/S145_mined_set.tsv`, one per game and labelled by stockfish
    // there, and the fourth is a position S230 mined out of
    // `adocs/data/S219_aa_calibration.pgn`; the oracle line beside each is
    // stockfish at depth 20 through python-chess, re-taken here, with
    // python-chess's own reading of the root.
    struct capture_mate_t
    {
      std::string fen;
      int depth;
      int mate_in;
      const char* mutant;
    };

    // **Re-derived at S222, rows and labels together, because the tree moved
    // under them.** S222 sums a continuation table into the quiet ordering
    // score, so every quiet is ordered differently, so what the reduction
    // rules reach is different -- and a row of this table is a measurement of
    // that, not a constant: "the depth where the shipped build reports the
    // mate and the mutant does not". The derivation was run rather than
    // reasoned about: search_fen() over depths 3 to 12 on S222's four rows --
    // three distinct positions, the third of them read at two depths --
    // in this tree and in a worktree at the parent commit f4f70c4, on the
    // shipped build and under each of the six mutants of
    // tools/mutants/S091_capture_see.py.
    //
    // What moved. The third position lost its depth 8 reading outright --
    // `d8 d9 d10 d11 d12` at the parent, `d9 d10 d11 d12` here -- and under
    // S222's ordering no S091 mutant separates it at any depth from 3 to 12,
    // so its row is kept as a mate this engine must still find and its mutant
    // column says so. The first position reads `d7 d9 d10 d11 d12` in both
    // trees and still separates C02 and C05 at depth 7; it no longer separates
    // R02 there. The second reads `d7 d9 d10 d11 d12` in both and separates
    // C02, C05 and R02 at depth 7, so R02's kill stays inside this case.
    //
    // **R01 was separated by none of S222's four rows at any depth from 3
    // to 12 under S222's ordering, where the second position separated it at
    // depth 7 before** -- measured both ways, in this tree and at the parent.
    // It is stated rather than papered over, and it is not a hole: R01 is
    // still killed by its own direct guard, "a capture that gives check is not
    // reduced", which reads `probe.reduction[k]` and does not care what order
    // the moves arrived in. Run under R01 at S222, the whole fast suite failed
    // there and nowhere else. What this case lost is a second, incidental
    // kill, and finding a position that restores it is a mining job and a step
    // of its own, not a depth moved here. Nothing else in the mate suites moved
    // -- test_mate_carry's ceilings and test_engine's 48-position mate safety
    // are both unchanged. Every label below was observed, by running the
    // position at its own depth under its own mutant.
    //
    // **S230 did that mining job, and the fourth row below is what it
    // returned**: R01's incidental kill is back, at depth 11, and C02's with
    // it. The row was not chosen, it was the survivor of a measurement --
    // 39987 positions of this project's own games through
    // adocs/data/S230_mine_r01_row.py, the mates among them filtered for a
    // capture on the oracle's line that gives check, and the survivors swept
    // over depths 3 to 12 on the shipped build and again under R01. **Two of
    // 281 separated R01 at any depth and both by a single depth**, which is
    // the honest measure of how thin this kill is in the tree S222 left; the
    // one taken is the one whose shipped profile is four consecutive depths
    // rather than one.
    //
    // **Read at S286 and unmoved, by construction.** This case builds its own
    // search state, which carries no pawn correction table, and drives no UCI
    // path, so S099's relanded correction cannot reach it.
    // Confirmed: S230's depths over the table's FENs give the parent's mate
    // distances on S286's library at 3 to 12, distance for distance, and R02
    // still fails row 3 (`adocs/data/S286_rows.log`).
    // GOLDEN (DEC-142): every `depth` below is a measured number and so is
    // every mutant in a label -- S222 re-derived both by hand and S230 turned
    // the procedure into a script, which is what DEC-142 asks to stand beside
    // a golden. The four FENs below are `adocs/data/S230_table_fens.txt` in
    // this order, so the re-derivation is a command and not a description --
    // a row added here is added there in the same commit. One line, and the
    // formatter is turned off around it so it stays one line:
    //
    // clang-format off
    //   ~/.venv/chess/bin/python adocs/data/S230_mine_r01_row.py depths --fens adocs/data/S230_table_fens.txt --out .tuning/coord/S230_table_shipped.txt --lo 3 --hi 12
    // clang-format on
    //
    // Run it once on the shipped build and once per mutant of
    // tools/mutants/S091_capture_see.py applied to the working tree; a row's
    // depth is one the shipped sweep reports the mate at and its labelled
    // mutants do not. Moves legitimately on: any change to ordering, pruning
    // or reduction. Margin: exact -- the case asserts the distance too. All
    // four were re-derived at S230 -- `d7 d9 d10 d11 d12`, `d7 d9 d10 d11
    // d12`, `d9 d10 d11 d12`, `d9 d10 d11 d12` -- and the first three came
    // back unchanged.
    //
    // **Re-derived five times at S098, and the fifth is the one these rows
    // carry.** Verdict 1 scaled the reduction by the move's history, which is
    // "any change to reduction", so each of its three settings owed a
    // re-derivation and got one; that term then measured zero at all three
    // scales and left the tree (DEC-213). Verdict 2 adjusted the reduction by
    // the node's type and the seven sweeps ran again. **Verdict 3 changes the
    // depth the reduced move's re-search runs at**, which is the same rule
    // read from the other end -- a re-search a ply deeper or shallower is a
    // different tree below every reduced move -- so the seven sweeps ran once
    // more. **Verdict 3's SPRT then read H0 and its pre-registered bisection's
    // leg 1 switched the shallower path off**, which moves the same rule again
    // and owes the same seven sweeps: the shipped tree and all six S091
    // mutants, and these four rows are that pass
    // (`.tuning/coord/S230_v3_leg1/`).
    //
    // **The leg then read H1 and the shallower path was removed outright, and
    // these rows were not re-swept.** DEC-142 asks for a re-derivation when
    // either end of a golden moves, and neither end did: the removal deletes a
    // branch no input reached at the value the leg shipped, so the tree is the
    // one these depths were mined on -- `bench` 4646334 and every
    // `tools/search_bench.py` count and best move identical at depths 9 and 12,
    // which is INV-6's own proof and not an argument. Seven rebuilds that
    // cannot change an answer are not evidence. The labels stay leg 1's because
    // leg 1's sweep is where they were measured.
    //
    // **The rule that picks each row**, applied uniformly rather than by eye:
    // take the lowest depth in the shipped profile at which some mutant loses
    // the mate; if no depth separates any mutant, take the lowest depth in the
    // profile and say so in the label. What it must never be is a depth picked
    // because the row passes there -- DEC-209 clause 4 is that ruling.
    //
    // Shipped profiles here: `d9 d10 d11 d12`, `d8 d9 d10 d11 d12`,
    // `d11 d12`, `d9 d10 d11 d12`, which put the four depths at 9, 8, 11 and
    // 10. Three of the four moved and no mate distance did: row 2 back from 9
    // to 8, because the shipped build reports that mate at 8 again and four
    // mutants lose it there; row 3 from 10 to 11, because its profile is
    // `d11 d12` on this tree; row 4 from 9 to 10, because R02 keeps the mate
    // at 9 here and loses it at 10. Switching the shallower path off gives
    // back the ply of verification it was taking away below every reduced
    // move, so mates that had slipped an iteration arrive earlier again; that
    // is what the sweep is for and it is not the hazard. The hazard is a mate
    // that never arrives, and every row still reports its own inside the swept
    // range, as do both dedicated mate cases, `test_mate_carry` and
    // `test_mate_breadth`.
    //
    // **R01's incidental kill is still gone**, and stated rather than papered
    // over: no row of this pass separates it at any depth its shipped profile
    // covers, so no label names it. Row 2 is the one that came back from
    // nothing to four mutants, and rows 3 and 4 keep two and one.
    //
    // **Re-derived again at S095, the seven sweeps taken once more.** That
    // step adds a ply of reduction at every node whose table entry carries no
    // move, which is "any change to reduction", and row 2 at depth 8 is the
    // row this case went red on. The whole pass was re-taken rather than that
    // row re-picked -- shipped plus all six S091 mutants, depths 3 to 12, over
    // `adocs/data/S230_table_fens.txt` and driven by
    // `adocs/data/S230_mine_r01_row.py depths`, evidence in
    // `.tuning/coord/S095_capmates_*.txt` -- and the same rule applied by the
    // same script rather than by eye. Shipped profiles here: `d9 d10 d11 d12`,
    // `d9 d10 d11 d12`, `d10 d11 d12`, `d9 d10 d11 d12`, which put the four
    // depths at 9, 9, 10 and 10. **Three of the four moved and no mate
    // distance did.** Row 2 loses its depth 8 reading, so it is now a row no
    // S091 mutant separates and its label says so; row 3 comes back from 11 to
    // 10 and keeps R02 alone, C05 and C07 no longer losing it there; row 4
    // stays at 10 with R02. Rows 1 and 2 are the two that separate nothing in
    // this pass: C05 and R02 *gain* a depth 7 reading on row 1 and R02 a depth
    // 8 on row 2, which is a mutant finding a mate earlier than the shipped
    // build and not a separation. R01 is separated by no row at any depth of
    // this pass either, the fifth consecutive pass reading that way.
    //
    // **Re-derived at S112, the seven sweeps taken once more (DEC-233).**
    // S112 adds per-move futility to quiescence, which is "any change to
    // pruning", and row 3 at depth 10 is the row this case went red on: the
    // candidate reports that mate at 11 and 12 and no longer at 10. The whole
    // pass was re-taken rather than that row re-picked -- shipped plus all six
    // S091 mutants, depths 3 to 12, over `adocs/data/S230_table_fens.txt`,
    // driven by `adocs/data/S230_mine_r01_row.py depths`, evidence in
    // `.tuning/coord/S112_capmates/` and the driver
    // `.tuning/coord/S112_capmates.sh` -- and the same rule applied. Shipped
    // profiles here: `d7 d9 d10 d11 d12`, `d9 d10 d11 d12`, `d11 d12`,
    // `d9 d10 d11 d12`, which put the four depths at **7, 9, 11 and 9**.
    // **Three of the four moved and no mate distance did.** Row 1 comes back
    // to 7, where C02, C05 and R02 lose it; row 2 stays at 9 and no S091
    // mutant separates it at any depth; row 3 goes to 11 and keeps R02 alone;
    // row 4 comes back to 9, where C05 and C07 lose it and R02 -- which now
    // reports that mate from depth 8 -- no longer does. R01 is separated by
    // no row at any depth, the sixth consecutive pass reading that way. The
    // rows as S095's pass left them, which an H0 on S112 restores byte for
    // byte: `{row 1, 9, 5, "no S091 mutant, since S095"}`,
    // `{row 2, 9, 5, "no S091 mutant, since S095"}`, `{row 3, 10, 4, "R02"}`,
    // `{row 4, 10, 5, "R02"}`.
    //
    // **Re-derived at S113, the seven sweeps taken once more (DEC-233).**
    // ProbCut ends a non-PV node on a good capture whose shallow search
    // clears `beta + ProbCutMargin`, which is "any change to pruning", and on
    // its tree -- rebased onto S112's -- row 4 at depth 9 is the row this case
    // went red on: the shipped build reports that mate at 10, 11 and 12 and no
    // longer at 9. The whole pass was re-taken rather than that row re-picked
    // -- shipped plus all six S091 mutants, depths 3 to 12, over
    // `adocs/data/S230_table_fens.txt`, driven by
    // `adocs/data/S230_mine_r01_row.py depths` on a clean worktree of the
    // rebased commit, evidence in `.tuning/coord/S113_rb_capmates/` and the
    // driver `.tuning/coord/S113_rb_capmates.sh` -- and the same rule applied.
    // Shipped profiles here: `d7 d9 d10 d11 d12`, `d9 d10 d11 d12`,
    // `d11 d12`, `d10 d11 d12`, which put the four depths at **7, 9, 11 and
    // 10**. **One of the four moved and no mate distance did.** Rows 1 to 3
    // read as S112's pass left them, labels included: row 1 at 7, where C02,
    // C05 and R02 lose it; row 2 at 9, where no S091 mutant separates it at
    // any depth; row 3 at 11, R02 alone. Row 4 goes to 10 and **no S091
    // mutant separates it at any depth of its profile**: C05 and C07, which
    // lost it at 9, report it at 10, 11 and 12 as the shipped build does, and
    // C02 and R02 report it from 9 and from 8. So no row of this pass
    // separates C07, as none did in S095's, and C05 keeps row 1. R01 is
    // separated by no row at any depth, the seventh consecutive pass reading
    // that way. The rows as S112's pass left them, which an H0 on S113
    // restores byte for byte: rows 1 to 3 as below and
    // `{row 4, 9, 5, "C05, C07, since S112"}`.
    //
    // **Re-derived at S114, and restored when its term left.** S114's first
    // verdict added a static-score term to the null move's reduction, which is
    // "any change to pruning", and the seven sweeps on its tree put the four
    // depths at 7, 7, 10 and 9, rows 3 and 4 labelled "C05, R02, since S114"
    // and "C02, C05, C07, since S114", with no row red and no mate distance
    // moving (`.tuning/coord/S114b_logs/capmates/`). Its SPRT accepted H0, the
    // term left, and the rows went back to S113's byte for byte with it --
    // `{row 1, 7, 5, "C02, C05, R02, since S112"}`,
    // `{row 2, 9, 5, "no S091 mutant, since S095"}`, `{row 3, 11, 4, "R02"}`,
    // `{row 4, 10, 5, "no S091 mutant, since S113"}` -- a table the same seven
    // sweeps on S114's parent had already read as not the rule's answer
    // there (`capmates/parent_*`), so the restore brought a stale table back.
    //
    // **Re-derived at S248, on the tree S114's removal leaves, the seven
    // sweeps taken once more (DEC-142, DEC-233).** The staleness is older than
    // S114 and was never red: every row still read its mate at its own depth,
    // and what had moved was the rule's answer. The whole pass was re-taken on
    // the reverted tree, whose engine is `d946b6f`'s node for node on the
    // bench positions (INV-6) -- shipped plus all six S091 mutants, depths 3
    // to 12, over `adocs/data/S230_table_fens.txt`, driven by
    // `adocs/data/S230_mine_r01_row.py depths` on a throwaway worktree holding
    // a copy of the reverted `src/`, evidence in
    // `.tuning/coord/S114_rm/capmates/` and the driver
    // `.tuning/coord/S114_rm/capmates.sh` -- and the same rule applied.
    // Shipped profiles here: `d7 d9 d10 d11 d12`, `d7 d8 d9 d10 d11 d12`,
    // `d10 d11 d12`, `d10 d11 d12`, which put the four depths at **7, 7, 10
    // and 10**. **Two of the four moved and no mate distance did.** Row 1
    // reads as S113's pass left it: at 7, where C02, C05 and R02 lose it. Row
    // 2 reads from 7 and no S091 mutant separates it at any depth, so the rule
    // takes the lowest, 7, and the label stays. Row 3 goes to 10, where C02
    // and R02 (`d12` each) lose it. Row 4 stays at 10, where R02 (`d8 d9 d11
    // d12`) loses it and no other S091 mutant does; C02 gains the depth 9
    // reading, a mutant finding the mate earlier and not a separation. C06,
    // C07 and R01 are separated by no row at any depth, R01 the ninth
    // consecutive pass reading that way. All seven sweeps are byte for byte
    // the ones S114's rebase took on its parent
    // (`.tuning/coord/S114b_logs/capmates/parent_*`). The rows as S113's pass
    // left them, restored with S114's removal and replaced here:
    // `{row 1, 7, 5, "C02, C05, R02, since S112"}`,
    // `{row 2, 9, 5, "no S091 mutant, since S095"}`, `{row 3, 11, 4, "R02"}`,
    // `{row 4, 10, 5, "no S091 mutant, since S113"}`.
    //
    // **Re-derived at S114's second verdict, the seven sweeps taken once more
    // (DEC-142, DEC-233).** The null move's entry gate at `NullMoveEvalGate` 1
    // was "any change to pruning". Shipped plus all six S091 mutants, depths 3
    // to 12, over `adocs/data/S230_table_fens.txt`, driven by
    // `adocs/data/S230_mine_r01_row.py depths` on a throwaway worktree holding
    // a copy of the candidate's `src/`, evidence in
    // `.tuning/coord/S114_v2/capmates/` and the driver
    // `.tuning/coord/S114_v2/capmates.sh`, and the same rule applied. Shipped
    // profiles here: `d7 d9 d10 d11 d12`, `d7 d8 d9 d10 d11 d12`,
    // `d10 d11 d12`, `d10 d11 d12` -- S248's, row for row -- so the four depths
    // stay **7, 7, 10 and 10**, no row red and no mate distance moving. **One
    // label moved**: row 4 at 10 was R02's, and R02 now reports that mate from
    // 8 to 12 without a gap, so no S091 mutant separates row 4 at any depth of
    // its profile and the rule takes the lowest, 10. Rows 1 to 3 read as
    // S248's pass left them: C02, C05 and R02 lose row 1 at 7; row 2 is
    // separated by no S091 mutant; C02 and R02 lose row 3 at 10. C06, C07 and
    // R01 are separated by no row at any depth. The rows as S248 left them:
    // rows 1 to 3 as below and `{row 4, 10, 5, "R02, since S248"}`. **The
    // verdict's reading took the gate out, and row 4's label came back byte for
    // byte**, `"no S091 mutant, since S114"` -> `"R02, since S248"`: the
    // reverted tree is `465b43b`'s engine to the node, the tree S248's label
    // was read on.
    //
    // **Re-derived at S116, the seven sweeps taken once more (DEC-142,
    // DEC-233, DEC-248).** Razoring drops a hopeless node to quiescence a ply
    // from the leaves, which is "any change to pruning", and row 1 at depth 7
    // is the row this case went red on: the shipped build reports that mate
    // from 9 and no longer at 7. The whole pass was re-taken rather than that
    // row re-picked -- shipped plus all six S091 mutants, depths 3 to 12, over
    // `adocs/data/S230_table_fens.txt`, driven by
    // `adocs/data/S230_mine_r01_row.py depths` on a throwaway copy of the
    // candidate's `src/`, evidence in the S116 worktree's
    // `.tuning/coord/S116/capmates/` and its driver
    // `.tuning/coord/S116/capmates.sh` -- and the same rule applied. Shipped
    // profiles here: `d9 d10 d11 d12`, `d8 d9 d10 d11 d12`, `d10 d11 d12`,
    // `d10 d12`, which put the four depths at **9, 8, 10 and 10**. **Two of
    // the four moved and no mate distance did.** Row 1 goes to 9, where every
    // S091 mutant reports it too, so no mutant separates it at any depth of
    // its profile and the rule takes the lowest; row 2 goes to 8, separated by
    // none as before; row 3 stays at 10, where C02, C05 and R02 lose it (R02
    // reads only `d12`); row 4 stays at 10, which every mutant reports, so its
    // label moves to none -- R02 reads it from 8. C02, C05 and R02 keep their
    // kill in row 3; C06, C07 and R01 are separated by no row at any depth, as
    // before. The rows as S248 left them, which an H0 or a zero on S116
    // restores byte for byte: `{row 1, 7, 5, "C02, C05, R02, since S112"}`,
    // `{row 2, 7, 5, "no S091 mutant, since S095"}`,
    // `{row 3, 10, 4, "C02, R02, since S248"}`,
    // `{row 4, 10, 5, "R02, since S248"}`.
    //
    // **Re-derived at S261, the seven sweeps taken once more (DEC-277,
    // DEC-281).** The lane's vector moves the reduction table, the capture
    // rule's cap and both late-move-pruning settings, which is "any change to
    // pruning or reduction", and rows 3 and 4 at depth 10 are the rows this
    // case went red on. The whole pass was re-taken rather than those rows
    // re-picked -- shipped plus all six S091 mutants, depths 3 to 12, over
    // `adocs/data/S230_table_fens.txt`, driven by
    // `adocs/data/S230_mine_r01_row.py depths` on a clean worktree of the
    // candidate's tree, evidence in the S261 worktree's
    // `.tuning/coord/S261/capmates/` and its driver
    // `.tuning/coord/S261/capmates.sh` -- and the same rule applied. Shipped
    // profiles here: `d9 d10 d11 d12`, `d8 d9 d10 d11 d12`, `d11 d12`, `d12`,
    // which put the four depths at **9, 8, 11 and 12**. **Two of the four
    // moved and no mate distance did.** Rows 1 and 2 read as before, every
    // mutant reporting them at the same depths; row 3 goes to 11, where C02,
    // C05 and R02 lose it -- the same three mutants it carried at 10; row 4
    // goes to 12, the one depth its shipped profile holds, which every mutant
    // reports too, so it stays a row no S091 mutant separates. The family
    // reading that cleared the move is DEC-277's F4 (the S261 step file):
    // every row's mate is found inside 3..12 on the candidate. The rows as
    // S116 left them, which an H0 on S261 restores byte for byte:
    // `{row 3, 10, 4, "C02, C05, R02, since S116"}`,
    // `{row 4, 10, 5, "no S091 mutant, since S116"}`.
    //
    // **Re-derived at S122, the seven sweeps taken once more (DEC-142).**
    // S122's king safety family at DEC-353's 1245 fit, with LAZY_EVAL_MARGIN
    // 184 -> 275, moves every static score near a king and the lazy bound, so
    // the tree under every row moved, and row 3 at depth 11 is the row this
    // case went red on. The whole pass was re-taken: shipped plus all six
    // S091 mutants, depths 3 to 12, over `adocs/data/S230_table_fens.txt` by
    // `adocs/data/S230_mine_r01_row.py depths`, each mutant applied to
    // src/search.cpp of a throwaway worktree of the candidate and its library
    // rebuilt (adocs/data/S122_goldens.txt has the seven profiles). Shipped:
    // `d8 d9 d10 d11 d12`, `d8 d9 d10 d11 d12`, `d10 d12`, `d12`. **Three of
    // the four moved, no mate distance did.** Row 1 goes to 8, which C02, C05
    // and C07 lose; row 2 stays at 8, which every mutant reports; row 3 goes
    // to 10, which R02 alone loses (no longer C02 or C05, which now read
    // `d10 d11 d12` and `d10 d12`); row 4 stays at 12, which R02 now loses,
    // reading `d10 d11`. C06 and R01 are separated by no row at any depth.
    // The rows as S261 left them, which a revert of S122's paste restores
    // byte for byte: `{row 1, 9, 5, "no S091 mutant, since S116"}`,
    // `{row 3, 11, 4, "C02, C05, R02, since S116"}`,
    // `{row 4, 12, 5, "no S091 mutant, since S116"}`.
    //
    // **Re-derived at S126, the seven sweeps taken once more (DEC-142).**
    // S126's refit moves every constant at once, and row 1 at depth 8 is the
    // row this case went red on. The same pass over the same four rows,
    // shipped on the paste's library and each S091 mutant applied by
    // tools/mutation_check.py's own applier to an export of the paste
    // (adocs/data/S126_goldens.txt has the seven profiles). Shipped:
    // `d9 d10 d11 d12`, `d8 d9 d10 d11 d12`, `d10 d11 d12`, `d10 d11 d12`.
    // **Two of the four moved, no mate distance did.** Row 1 goes to 9, which
    // R02 alone loses; row 2 stays at 8, which every mutant reports; row 3
    // stays at 10, which R02 alone loses; row 4 goes to 10, which C02, C05
    // and C07 lose. C06 and R01 are separated by no row at any depth. The rows
    // as S122 left them, which a revert of S126's paste restores byte for
    // byte: `{row 1, 8, 5, "C02, C05, C07, since S122"}`,
    // `{row 4, 12, 5, "R02, since S122"}`.
    //
    // A row's label is an incidental second kill measured in a tree that moves
    // under every ordering change; the direct guards are what the rules rest
    // on, and all six S091 mutants were run through the **whole fast suite**
    // at verdict 1 with every one killed by its own named case.
    const std::vector<capture_mate_t> capture_mates = {
        // #+5 in 17073 nodes, pv a4a5 d8d7 a5b5 d7d8 b5b6 d8d7 b6b7 d7e6 e2d4
        // -- `Qxb7+` is the capture on the line. python-chess: is_valid True,
        // is_check False, 49 legal moves, 4 captures, no promotion.
        {"3krb1r/Np2pppp/3q1n2/8/Q4Bb1/2P3P1/P3NPBP/3RR1K1 w - - 3 18", 9, 5,
         "R02, since S126"},
        // #+5 in 7205 nodes, pv a5c7 c8d7 c7d7 e7f8 d7e8 f8g7 e8g8 g7h6 h7h8q
        // -- `Qxd7+` is the capture. python-chess: is_valid True, is_check
        // False, 40 legal moves, 7 captures, 4 promotions.
        {"2b5/4k2P/2Bp1r2/Q3p3/ppp4q/P1P5/1P4P1/3R2K1 w - - 2 55", 8, 5,
         "no S091 mutant, since S095"},
        // #+4 in 8868 nodes, pv e5b2 f8d6 d7d6 h5f4 d6d7 g8f8 d7f7 -- the key
        // `Bxb2` and `Qxd6` are both captures. python-chess: is_valid True,
        // is_check **True** -- an evasion node, where the block is off at the
        // root and live in every child. 3 legal moves, 1 capture.
        {"3N1bk1/3Q3p/6p1/p3Bp1n/1p6/3P1P1P/1q5K/8 w - - 0 33", 10, 4,
         "R02, since S122"},
        // S230's row, and the only one here not from the two S145 sets: ply 37
        // of game 64 of adocs/data/S219_aa_calibration.pgn, this engine
        // playing itself. #+5 in 16769 nodes, pv f8f6 a3d6 f6d6 g1h1 d6g6
        // c4f1 h3f3 f1g2 f3g2 -- `Qxg2#` is the capture on the line, and it is
        // the mate. python-chess: is_valid True, is_check False, 45 legal
        // moves, 5 captures, no promotion.
        //
        // **The class R01 reduces is everywhere in this position and not on
        // its line**, which is why the row is a measurement and not an
        // argument: `see_ge` clears both captures the oracle plays, and the
        // root's own `Qxh2+` is a capture that gives check which the same
        // `see_ge` writes off. Plies 0 to 2 hold 1367 nodes, of which **1358
        // are not in check** -- the only ones the rule can fire at -- and over
        // those 1358, 1487 captures give check and **1478 of them lose
        // material by the engine's own exchange evaluation**, so R01's extra
        // ply lands on the class wholesale here.
        //
        // The depth is the measurement DEC-209 clause 4 defines, over 3 to 12.
        // At S230 it read shipped `d9 d10 d11 d12`, under R01 `d9 d10 d12`,
        // under C02 no mate at 11, and the row was taken at 11. On the tree
        // verdict 1's removal left, the profile was `d10 d11 d12` and the rule
        // took 11. At verdict 2 the depth 9 reading came back and R02 was what
        // it separated. Verdict 3 left both where they were: shipped
        // `d9 d10 d11 d12` again, and 9 was still the lowest depth that
        // separated anything -- R02 read `d10 d11 d12` and had no mate at 9.
        // **Leg 1 moves the depth and keeps the mutant**: the shipped profile
        // is `d9 d10 d11 d12` still, R02 now reads `d9 d11 d12` and loses the
        // mate at **10** rather than at 9, so the rule takes 10 and the label
        // is R02 as before. Nothing else separates this row at any of its
        // depths. **S112 moves it back to 9**: R02 reports the mate from 8 on
        // that tree and separates nothing, while C05 and C07 lose it at 9 --
        // the S112 paragraph above has the pass. **S113 moves it to 10**: the
        // shipped build loses the depth 9 reading, and no S091 mutant loses
        // the mate at 10, 11 or 12 -- the S113 paragraph above has the pass.
        // **S114 moved it to 9 and its removal put it back**, and **S248 keeps
        // it at 10** on the tree that removal leaves: R02 loses the mate there
        // and no other S091 mutant does -- the S248 paragraph above has the
        // pass. **S114's second verdict kept the depth and moved the label**,
        // and its reading put the label back with the gate's removal -- the
        // paragraph above has both.
        {"1r3r1k/2p1n1pp/8/p2n1p2/2BPp3/Q1B1P2q/1P3P1P/2R1R1K1 b - - 1 22", 10,
         5, "C02, C05, C07, since S126"},
    };

    for (const capture_mate_t& row : capture_mates) {
      const std::string title = "capture mate, " + row.fen + ", depth " +
                                std::to_string(row.depth) + ", red under " +
                                row.mutant;
      const search_t result = search_fen(row.fen, row.depth);

      REQUIRE_MESSAGE(result.mate_found, title);
      REQUIRE_MESSAGE(result.mate_in == row.mate_in, title);
    }
  }

  // The same hazard from the other side, and the one reverse futility pruning
  // walks into. That rule returns a static score instead of searching whenever
  // the score clears beta by its margin, and a static score is never a mate
  // score - so a node whose true value is "mated in one" can fail high on
  // material and take its whole subtree with it. S033.
  //
  // Three properties make the position bite, and the first two are asserted
  // below rather than assumed:
  //
  //   the mated side is ahead   White leads by 500 cp after the key, which is
  //                             what puts the node above beta
  //   the key is quiet          a checking key would leave White in check,
  //                             where the pruning is already forbidden and the
  //                             case would prove nothing
  //   the mate is inside the pruned depth   two moves, against a depth bound of
  //                             several plies
  //
  // Built by adding White material to MATE_IN_2_B_POS until White led, keeping
  // a mate in two that no checking move also forces. python-chess enumerated it
  // exhaustively and Stockfish at depth 18 agrees: mate 2, key e5e6.
  TEST_CASE_FIXTURE(search_fixture_t,
                    "pruning does not hide a mate against the material leader")
  {
    const std::string root = "4K1R1/q7/5P2/4k3/8/1P6/2P5/1B2N3 b - - 0 1";
    const std::string after_key = "4K1R1/q7/4kP2/8/8/1P6/2P5/1B2N3 w - - 1 2";

    // Precondition. Without these two the case would pass on an engine that
    // never comes near the rule: the node has to be quiet, and its static score
    // has to be high enough for a static cutoff to be possible at all.
    REQUIRE(load_FEN(after_key, &game));
    REQUIRE_FALSE(is_check(&game));
    REQUIRE(evaluate(&game.board) > 300);

    for (int depth = 3; depth <= 6; ++depth) {
      const std::string title = "depth " + std::to_string(depth);
      const search_t result = search_fen(root, depth);

      REQUIRE_MESSAGE(result.mate_found, title);
      REQUIRE_MESSAGE(result.mate_in == 2, title);
    }
  }

  TEST_CASE_FIXTURE(search_fixture_t, "which material can still mate")
  {
    struct case_t
    {
      std::string fen;
      bool dead;
      std::string title;
    };

    // clang-format off
    const std::vector<case_t> cases = {
      {"7k/8/8/8/8/8/8/K7 w - - 0 1",        true,  "king against king"},
      {"7k/8/8/8/8/8/8/KN6 w - - 0 1",       true,  "one knight"},
      {"7k/8/8/8/8/8/8/KB6 w - - 0 1",       true,  "one bishop"},
      {"6nk/8/8/8/8/8/8/KN6 w - - 0 1",      false, "a knight each is not dead by rule"},
      {"7k/8/8/8/8/8/8/KNN5 w - - 0 1",      false, "two knights"},
      {"7k/8/8/8/8/8/8/KR6 w - - 0 1",       false, "a rook mates"},
      {"7k/8/8/8/8/8/8/KQ6 w - - 0 1",       false, "a queen mates"},
      {"7k/8/8/8/8/8/P7/K7 w - - 0 1",       false, "a pawn can promote"},

      // The boundary. is_insufficient_material() is count_bits(minors) <= 1
      // once pawns, rooks and queens are excluded, so it answers false for
      // every two-minor ending, and until S067 the case list had no
      // bishop-against-bishop entry at all and no bishop-against-knight one.
      // Both answers are pinned here in the direction the code takes today.
      //
      // The first of the three is the one where that is not the rule-following
      // answer. Measured, not reasoned about: `python-chess`
      // `Board.is_insufficient_material()` over these three FENs returns
      // **True**, False, False, and its bishops are b1 and g2, both light.
      // negamax_at() in src/search.cpp returns DRAW_SCORE off this function
      // at every node above the root, so agreeing with the rule would change
      // what the search scores and is an SPRT, not a test edit. S067 pins the
      // disagreement rather than resolving it. 2026-08-14_test_review-F05.
      {"7k/8/8/8/8/8/6b1/KB6 w - - 0 1",     false, "two bishops, same square colour: chesso says a mate is still possible, python-chess says dead"},
      {"7k/8/8/8/8/8/7b/KB6 w - - 0 1",      false, "two bishops, opposite square colours"},
      {"6nk/8/8/8/8/8/8/KB6 w - - 0 1",      false, "a bishop against a knight"},
    };
    // clang-format on

    for (const case_t& test : cases) {
      REQUIRE_MESSAGE(load_FEN(test.fen, &game), test.title);
      REQUIRE_MESSAGE(is_insufficient_material(&game.board) == test.dead,
                      test.title);
    }
  }

  // RE-STATED by S223 (DEC-197), not relaxed. These two were "a position with a
  // capturable king is survivable" and "a board with no kings is survivable":
  // S067 wrote them because such a position arrived through `position fen` and
  // the search had to survive it, and the survival was real -- the square array
  // and the bitboards agreed afterwards, which is why
  // `2026-09-12_adversarial-F01` is a refusal and not a corruption.
  //
  // S223 removes the premise instead. Neither board loads now, so "the search
  // survives it" is not a statement about anything: what replaces it is that
  // the boundary is where they stop, which is the stronger claim and the one
  // the three hot-path assertions rest on (is_check(), generate_moves_impl(),
  // king_shelter_features()). The refusal reasons themselves are pinned in
  // tests/test_audit_fen_semantics.cpp; this is the search's end of it.
  TEST_CASE_FIXTURE(
      search_fixture_t,
      "a position with a capturable king never reaches the search")
  {
    // The finding's own board: Black is in check with White to move, so Rxh8
    // would take the black king. python-chess reports OPPOSITE_CHECK.
    REQUIRE_FALSE(load_FEN("7k/8/8/8/8/8/8/K6R w - - 0 1", &game));
  }

  TEST_CASE_FIXTURE(search_fixture_t,
                    "a board with no kings never reaches the search")
  {
    // python-chess reports NO_WHITE_KING,NO_BLACK_KING.
    REQUIRE_FALSE(load_FEN("8/3p4/8/8/8/8/3P4/8 w - - 0 1", &game));
  }

  // A repetition is a property of the path, not of the position, so it has to
  // be seen through the moves played before the search started. The losing
  // side takes the draw over the loss, which is the only way the rule shows
  // up in a score.
  //
  // Re-stated by S207, not relaxed (DEC-173). The property asserted is
  // unchanged -- a draw score beats a lost position, and the losing side
  // steers into it -- but its precondition is now a position that has already
  // occurred **twice** before the root, which is the draw FIDE 9.2 lets a
  // player claim. It used to be a single pre-root occurrence, which the
  // engine's own oracles say is no draw at all: python-chess on the position
  // after one shuffle, `is_repetition(3) False`,
  // `can_claim_threefold_repetition() False`, `outcome(claim_draw=True) None`.
  // That input is now the red-first case "one occurrence before the root is
  // not a draw" below. 2026-09-10_adversarial-F08.
  TEST_CASE_FIXTURE(search_fixture_t,
                    "the losing side takes an available repetition")
  {
    REQUIRE(load_FEN("7k/8/8/8/8/8/R7/K7 w - - 0 1", &game));

    // The shuffle twice over: Ra2-b2 Kh8-h7 Rb2-a2 Kh7-h8 Ra2-b2 Kh8-h7
    // Rb2-a2 puts the starting position on the board a second time on the way
    // through and leaves Black to move with Kh7-h8 reaching it a third time.
    for (int pass = 0; pass < 2; ++pass) {
      REQUIRE(play_move(&game, a2, b2));
      REQUIRE(play_move(&game, h8, h7));
      REQUIRE(play_move(&game, b2, a2));

      if (pass == 0) { REQUIRE(play_move(&game, h7, h8)); }
    }

    REQUIRE_EQ(game.board.active_color, BLACK);

    // Preconditions of the re-stated case: seven reversible plies behind the
    // root, all of them inside the halfmove window, and the position Kh7-h8
    // reaches already on the board twice. So what the search answers below is
    // a third occurrence and not a two-fold.
    REQUIRE_EQ(game.history.size, 7);
    REQUIRE_EQ(game.board.halfmove_clock, 7);

    {
      game_t probe = game;
      REQUIRE(play_move(&probe, h7, h8));
      REQUIRE_EQ(classify_repetition(&probe.history, &probe.board,
                                     probe.history.size - 1),
                 repetition_kind_t::DRAW);
    }

    // Black is a rook down and Black is to move, and evaluate() answers from
    // the side to move's point of view, so anything other than the repetition
    // is losing by about that much - the rest is where the tables put the
    // kings and the rook. S065's fit, DEC-059: -491 to -537, S076's refit on
    // the deduplicated corpus to -569, S083's refit on S082's pool to -599, and
    // S135's piece placement fit to -597 (White's rook on the open a file), and
    // S121's mobility table to -603 (the rook's cell), and S122's king safety
    // family, DEC-353's 1245 fit, to -573: a2 gives two safe rook checks on h7,
    // from a7 and h2 (adocs/data/S122_goldens.txt), and S124's mop-up, shipped
    // by S369, to -706: Black's king stands alone on h7 against the rook,
    // centre count 5 and the kings' 1 (adocs/data/S369_goldens.txt), and
    // S126's refit to -628 (adocs/data/S126_goldens.txt).
    //
    // GOLDEN (DEC-142): -628, evaluate() with Black to move a rook down, after
    // the three moves above. It is the precondition, not the property: what the
    // case asserts is that a draw score beats it.
    // Re-derive: python3 adocs/data/S192_anchors.py, case
    // "black a rook down, Kh7". Moves legitimately on: a refit.
    // Margin: exact -- but the assertion it feeds needs only that the number is
    // below zero, so a refit that moves it changes nothing else here.
    // Property beside it: the repetition assertion below, which compares
    // against 0 and not against this value.
    REQUIRE_EQ(evaluate(&game.board), -628);

    static std::atomic_bool never_stop = false;
    never_stop = false;

    tt_reset(&tt);
    tt_new_search(&tt);

    search_state_t state = {};
    state.tt = &tt;
    state.stop = &never_stop;

    const search_t result = search(4, &game, &state);

    REQUIRE_EQ(result.score, 0);
    REQUIRE_EQ(MOVE_FROM(result.best_move), h7);
    REQUIRE_EQ(MOVE_TO(result.best_move), h8);
  }

  // The F08 shape, and the reason the rule above is not the one this engine
  // shipped until S207. The knight retreat recreates the position the game
  // started from -- one earlier occurrence, before the root -- and the engine
  // scored it a dead draw while a queen down.
  //
  // Red first, on the tree before S207: `score 0`, best move `f6g8`, against
  // the `-9xx` every other move is worth. Reproduced outside the suite the way
  // the audit did it, through python-chess's chess.engine at `go depth 10`:
  // `score 0, nodes 4249, pv f6g8` with the history, `score -900,
  // nodes 325965` without it, and the tree behind the false draw is a factor
  // of 77 smaller. python-chess on the position after `f6g8`:
  // `is_repetition(3) False`, `can_claim_threefold_repetition() False`;
  // stockfish at depth 18 with the same board and history, `-687`.
  // 2026-09-10_adversarial-F08.
  TEST_CASE_FIXTURE(search_fixture_t,
                    "one occurrence before the root is not a draw")
  {
    // The start position less Black's queen: the three moves below are legal
    // from it, and the side that can repeat is the losing one, which is the
    // only way the rule shows up in a score.
    REQUIRE(load_FEN("rnb1kbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
                     &game));

    // Ng1-f3 Ng8-f6 Nf3-g1 leaves Black to move with Nf6-g8 recreating the
    // position the game started from: one occurrence, at history index 0,
    // below the root's own entry at index 3.
    REQUIRE(play_move(&game, g1, f3));
    REQUIRE(play_move(&game, g8, f6));
    REQUIRE(play_move(&game, f3, g1));

    REQUIRE_EQ(game.board.active_color, BLACK);
    REQUIRE_EQ(game.history.size, 3);

    // Preconditions, asserted against zero rather than against a golden (S192):
    // Black is a queen down with Black to move and evaluate() answers from the
    // side to move, so the position is losing; and the repetition really is
    // available, so what the assertions below measure is how it is scored and
    // not whether it exists.
    REQUIRE_LT(evaluate(&game.board), 0);

    {
      game_t probe = game;
      REQUIRE(play_move(&probe, f6, g8));
      REQUIRE(is_position_repeated(&probe.history, &probe.board));
    }

    static std::atomic_bool never_stop = false;
    never_stop = false;

    tt_reset(&tt);
    tt_new_search(&tt);

    search_state_t state = {};
    state.tt = &tt;
    state.stop = &never_stop;

    const search_t result = search(5, &game, &state);

    // The property: a single pre-root occurrence is not a draw. The bound is
    // not a golden -- it separates the two answers, `0` before S207 and the
    // material deficit after it, with the whole queen as margin.
    REQUIRE_LT(result.score, -300);
  }


  // The boundary itself, on one board and one match, at the two adjacent
  // values that can be given for the root: the published rule is that a
  // position repeating once is a draw when that occurrence lies **strictly**
  // after the root, and the root's own entry is not strictly after it. This is
  // the control for the case above and it is what separates `>` from `>=`.
  TEST_CASE_FIXTURE(search_fixture_t,
                    "the root's own occurrence is the boundary")
  {
    REQUIRE(load_FEN("4k3/8/8/8/8/8/8/R3K3 w - - 0 1", &game));

    // Ra1-a2 Ke8-d8 Ra2-a1 Kd8-e8 Ra1-a2 Ke8-d8 leaves the position after the
    // first two moves back on the board: entries 0..5 hold the positions those
    // six moves were played from, and the only one whose key matches the board
    // is entry 2.
    const std::vector<std::pair<index_t, index_t>> line = {
        {a1, a2}, {e8, d8}, {a2, a1}, {d8, e8}, {a1, a2}, {e8, d8}};

    for (const auto& [from, to] : line) {
      REQUIRE(play_move(&game, from, to));
    }

    // Preconditions: the window is open over the whole history, and exactly
    // one entry inside it matches -- so what the two readings below differ on
    // is where that entry sits relative to the root and nothing else.
    REQUIRE_EQ(game.history.size, 6);
    REQUIRE_EQ(game.board.halfmove_clock, 6);

    size_t matches = 0;
    size_t match_index = 0;

    for (size_t i = 0; i < game.history.size; ++i) {
      if (game.history.entries[i].hash == game.board.hash) {
        ++matches;
        match_index = i;
      }
    }

    REQUIRE_EQ(matches, 1);
    REQUIRE_EQ(match_index, 2);

    // A search whose root is entry 2 is looking at its own root position for
    // the second time: one occurrence, at the root, not a draw.
    REQUIRE_EQ(classify_repetition(&game.history, &game.board, 2),
               repetition_kind_t::ONCE_PRE_ROOT);

    // A search whose root is entry 1 walked through this position at ply 1 and
    // is back at ply 5: one occurrence strictly inside the tree, a draw.
    REQUIRE_EQ(classify_repetition(&game.history, &game.board, 1),
               repetition_kind_t::DRAW);

    static std::atomic_bool never_stop = false;
    never_stop = false;

    // And the search answers on that class. Ply matches the boundary in each
    // call -- history size less the root's index -- so each is the node the
    // classification above describes.
    search_state_t in_tree = {};
    in_tree.tt = &tt;
    in_tree.stop = &never_stop;
    in_tree.root_history_size = 1;

    REQUIRE_EQ(negamax(-SEARCH_SCORE_INF, SEARCH_SCORE_INF, 3, 5, &game,
                       &in_tree, 0, false),
               0);

    tt_reset(&tt);
    tt_new_search(&tt);

    search_state_t at_root = {};
    at_root.tt = &tt;
    at_root.stop = &never_stop;
    at_root.root_history_size = 2;

    // White is a rook up with White to move and no draw to answer, so the
    // score is not zero. Asserted against zero and not against a value: what
    // the case is about is the class, and DRAW_SCORE is zero.
    REQUIRE_GT(negamax(-SEARCH_SCORE_INF, SEARCH_SCORE_INF, 3, 4, &game,
                       &at_root, 0, false),
               0);
  }

  // The case above sets `root_history_size` by hand and calls negamax(), so
  // the one line that hands the rule its boundary -- `search()`'s
  // `state->root_history_size = game->history.size` -- is never executed by
  // it, and no other case in the suite reads it either: mutated to
  // `game->history.size - 1` the whole fast suite stayed green while `bench`
  // moved 13 %. Found by the Tier-1 fast check over S207's completing commit
  // `23f926d`, 2026-09-11, S215.
  //
  // This case reaches the assignment through `search()` and separates
  // `history.size` from both of its neighbours. One board, three searches:
  //
  //   1. root P, nothing like it behind the root, at the drive depth the case
  //      derives below. The cycle comes back to the root's own entry, which is
  //      not inside the tree, so there is no draw. `- 1` calls it one and
  //      answers `0`.
  //   2. the same board and history, one ply deeper. The position at ply 1
  //      comes back at ply 5, strictly above the root's entry, which is a
  //      draw. `+ 1` calls it pre-root and answers the material instead.
  //   3. the same board with the cycle played *before* the root, at the drive
  //      depth.
  //      Two occurrences at or below the root are a draw wherever they lie,
  //      which is S207's rule from the other side: same position as 1, other
  //      history, other score. Both neighbours agree with the engine here,
  //      which is the point -- it is the pair with 1 that shows the rule
  //      reading the path and not the board.
  //
  // Scores are asserted against zero and a material bound, not against a
  // golden (S192): what separates the two answers is `0` against the whole
  // rook and three pawns.
  TEST_CASE_FIXTURE(search_fixture_t,
                    "search() hands the rule the root's own index")
  {
    // White is a rook and three pawns down with a perpetual: every check
    // below leaves Black exactly one legal reply, so the cycle needs no
    // cooperation from the winning side and nothing but the boundary decides
    // what it scores. Verified with python-chess -- `Status.VALID`, one legal
    // move in each of the two checked positions, no capture available
    // anywhere in the cycle, and the fourth ply back on the starting board.
    // Stockfish at depth 22 answers `0` with `Qd8+ Kh7 Qh4+ Kg8 Qd8+` as its
    // principal variation.
    const std::string root_fen = "6k1/r4pp1/6p1/8/7Q/8/6K1/q7 w - - 10 40";

    // The same position one ply earlier, Black in check with `Kg8` its only
    // legal move. It is what gives searches 1 and 2 a history that is not
    // empty and does not hold the root: at size 0 the `- 1` above underflows
    // to `SIZE_MAX`, which reads every entry as pre-root and survives.
    const std::string one_ply_before = "8/r4ppk/6p1/8/7Q/8/6K1/q7 b - - 9 39";

    static std::atomic_bool never_stop = false;

    const auto search_after =
        [](const std::string& fen,
           const std::vector<std::pair<index_t, index_t>>& line, int depth) {
          REQUIRE(load_FEN(fen, &game));

          for (const auto& [from, to] : line) {
            REQUIRE(play_move(&game, from, to));
          }

          never_stop = false;

          tt_reset(&tt);
          tt_new_search(&tt);

          search_state_t state = {};
          state.tt = &tt;
          state.stop = &never_stop;

          return search(depth, &game, &state);
        };

    const std::vector<std::pair<index_t, index_t>> forced_reply = {{h7, g8}};
    const std::vector<std::pair<index_t, index_t>> cycle = {
        {h4, d8}, {g8, h7}, {d8, h4}, {h7, g8}};

    // Preconditions of 1 and 2, asserted on the structure the three scores
    // hang on rather than on the scores. The root has one entry behind it and
    // it is not the root position; the cycle inside the tree returns to the
    // root's own entry at ply 4, which is not a draw, and to the ply-1
    // position at ply 5, which is.
    {
      REQUIRE(load_FEN(one_ply_before, &game));
      REQUIRE(play_move(&game, h7, g8));
      REQUIRE_EQ(game.history.size, 1);
      REQUIRE_NE(game.history.entries[0].hash, game.board.hash);

      // White to move a rook and three pawns down, and evaluate() answers
      // from the side to move, so the position is losing: what the searches
      // measure is how the repetition is scored and not whether it beats the
      // alternative.
      REQUIRE_LT(evaluate(&game.board), 0);

      game_t probe = game;

      for (const auto& [from, to] : cycle) {
        REQUIRE(play_move(&probe, from, to));
      }

      REQUIRE_EQ(classify_repetition(&probe.history, &probe.board, 1),
                 repetition_kind_t::ONCE_PRE_ROOT);

      REQUIRE(play_move(&probe, h4, d8));

      REQUIRE_EQ(classify_repetition(&probe.history, &probe.board, 1),
                 repetition_kind_t::DRAW);
    }

    // THE DRIVE DEPTH, AND IT IS A MEASURED CONSTANT (GOLDEN, DEC-142). The
    // three searches need a depth at which the cycle's return to the **root's
    // own** entry is inside the tree and its return to the **ply-1** position
    // is not, and the case cannot derive that for itself: nothing in the
    // fixture can see which ply a search reached. It was written out as 4 and
    // had no re-derivation until S188 gave it one.
    //
    // **S188 moved it to 3 and its H0 moved it back**: an extension makes a
    // search reach past its nominal depth, so while the check extension was in
    // the tree the separating depth was one lower; the rule left on a measured
    // loss and the sweep answers 4 again. The script is what says so either
    // way, which is the point of having it.
    //
    // Moves legitimately on: any change to extensions, pruning or reduction
    // that alters how far a search of a given depth reaches.
    // Margin: exact, and the whole sweep is what says so. On this tree
    // (S126's refit, adocs/data/S126_goldens.txt)
    //   depth 2  -992  -968  -992      the tree is too short for any draw
    //   depth 3  -968  -983  -968      the in-tree draw is out of reach of both
    //   depth 4  -983     0     0      <- the separating depth, and the case
    //   depth 5     0     0     0      the in-tree draw is inside both
    // Re-derive with `adocs/data/S188_repair_goldens.py s207`, and with
    // `--lib` at another tree's engine library to compare two trees. The
    // driver is `search_after()` below, line for line.
    static constexpr int DRIVE_DEPTH = 4;

    // 1. The root's own occurrence, reached through search(). No draw, so the
    // score is the material. The bound is not a golden: it separates `0` from
    // a rook and three pawns with most of the rook as margin.
    const search_t root_recurrence =
        search_after(one_ply_before, forced_reply, DRIVE_DEPTH);
    const uint64_t root_board = game.board.hash;
    const size_t shallow_history = game.history.size;

    REQUIRE_LT(root_recurrence.score, -300);

    // 2. One ply deeper on the same board and the same history: the draw is
    // an in-tree one and it is the only one available.
    const search_t in_tree =
        search_after(one_ply_before, forced_reply, DRIVE_DEPTH + 1);

    REQUIRE_EQ(in_tree.score, 0);

    // 3. The same board, the cycle played before the root instead of inside
    // it: a draw at the same depth that answered the material above.
    //
    // **This is the pair that makes 1 non-vacuous**, and the reason it is
    // asserted at the same depth: 1 and 3 are the same position searched to
    // the same depth, and 3 finds a draw where 1 does not. So 1's material
    // score is the boundary classifying that occurrence and not a tree too
    // short to have reached it -- which is what a case reading "no draw here"
    // has to rule out, and what the depth sweep above rules out for the
    // sweep's own row.
    const search_t pre_root = search_after(root_fen, cycle, DRIVE_DEPTH);

    REQUIRE_EQ(pre_root.score, 0);

    // And 1 and 3 really are the same position, differing in the history
    // behind it and in nothing else.
    REQUIRE_EQ(game.board.hash, root_board);
    REQUIRE_EQ(shallow_history, 1);
    REQUIRE_EQ(game.history.size, 4);
  }

  TEST_CASE_FIXTURE(search_fixture_t, "the fifty move rule is a draw")
  {
    // Halfmove clock already at 100: every node below the root is a draw.
    const search_t result = search_fen("4k3/8/8/8/8/8/8/3QK3 w - - 100 200", 4);

    REQUIRE_EQ(result.score, 0);
  }

  // The case above cannot see the boundary. Its root is at 100 and the root is
  // exempt from the draw test, so every node it reaches is at 101 or more and a
  // rule that read `>= 101` would pass it unchanged - which is exactly what
  // mutant M19 of the 2026-09-04 test review does, surviving all 27 binaries.
  // The boundary needs a root one halfmove below it, so the children land on
  // exactly 100. S193, 2026-09-04_test_review-F04.
  TEST_CASE_FIXTURE(search_fixture_t,
                    "the fifty-move boundary lands on the hundredth halfmove")
  {
    const char* at_99 = "4k3/8/8/8/8/8/8/3QK3 w - - 99 200";
    const char* at_98 = "4k3/8/8/8/8/8/8/3QK3 w - - 98 200";

    // Preconditions, from the engine's own generator rather than from a claim
    // about the position: a reachable root, material that is not an
    // insufficient-material draw, at least one reply, and every reply quiet -
    // no capture, no pawn move - landing on clock exactly 100 without mating.
    // So at ply 1 the fifty-move rule applies to every child, and neither of
    // the two things that outrank it does: not the mate exception S162 added,
    // and not the insufficient-material return below it.
    //
    // The mate test is spelled the way negamax spells it, in check with no
    // reply, and not as "is the child in check": several of the queen's moves
    // do give check, and a check that is not mate still draws.
    REQUIRE(load_FEN(at_99, &game));
    REQUIRE(position_is_reachable(&game));
    REQUIRE_FALSE(is_insufficient_material(&game.board));

    move_t replies[MAX_MOVES];
    const size_t count = generate_moves(game_tables(), &game.board, replies);
    REQUIRE(count > 0);

    for (size_t i = 0; i < count; ++i) {
      REQUIRE_FALSE(MOVE_CAPTURE(replies[i]));
      REQUIRE_NE(MOVE_PIECE(replies[i]), W_PAWN);
      REQUIRE(make_move(&game, replies[i]));
      REQUIRE_EQ(int(game.board.halfmove_clock), 100);

      move_t escapes[MAX_MOVES];
      const bool child_is_mated =
          is_check(&game) &&
          generate_moves(game_tables(), &game.board, escapes) == 0;
      REQUIRE_FALSE(child_is_mated);
      REQUIRE_FALSE(is_insufficient_material(&game.board));

      unmake_move(&game);
    }

    // Each probe resets the table (search_fen does), which matters here: the
    // Zobrist key does not carry the halfmove clock, so a warm entry from the
    // clock-98 probe would answer the clock-99 child.
    REQUIRE_EQ(search_fen(at_99, 1).score, 0);  // every reply draws at ply 1
    REQUIRE_NE(search_fen(at_98, 1).score, 0);  // one halfmove earlier, not
  }
}


// The table's own behaviour, pinned without going through a search. The
// whole-search comparison above can only infer these, and only while the
// search has no reductions in it; these hold whatever the search does.
TEST_SUITE("transposition table: storage")
{
  static board_t board_keyed(hash_t key)
  {
    board_t board = {};
    board.hash = key;
    return board;
  }


  TEST_CASE("a stored entry comes back with every field intact")
  {
    transposition_table_t table = {};
    tt_resize(&table, 1);
    tt_new_search(&table);

    const board_t board = board_keyed(0x0123456789abcdefULL);
    tt_store_entry(&table, &board, 7, -1234, TT_BETA_NODE, 0xabcd, 77);

    const tt_entry_t* entry = tt_get_entry(&table, &board);

    REQUIRE(entry != nullptr);
    REQUIRE_EQ(entry->key, tt_key_of(board.hash));  // the 32 bits kept, S119
    REQUIRE_EQ(entry->generation, table.generation);
    REQUIRE_EQ(entry->depth, 7);
    REQUIRE_EQ(entry->score, -1234);
    REQUIRE_EQ(entry->type, TT_BETA_NODE);
    REQUIRE_EQ(entry->best_move, 0xabcd);
    REQUIRE_EQ(entry->eval, 77);

    // A caller that never had a static score says so, and the sentinel is not
    // a score anything could have produced. S094.
    const board_t plain = board_keyed(0x0123456789abcdeeULL);
    tt_store_entry(&table, &plain, 7, -1234, TT_BETA_NODE, 0xabcd);
    REQUIRE_EQ(tt_get_entry(&table, &plain)->eval, TT_EVAL_NONE);

    tt_free(&table);
  }


  // The hazard S094 names: the entry layout is shared with the main search, so
  // widening it could change how many entries a given Hash buys and with them
  // the replacement behaviour, which alters play on its own. It does not, and
  // this is the measurement rather than the argument.
  //
  // Re-stated by S119 for the cluster, which is the layout now: until then the
  // entry was 24 bytes and the count was floored to a power of two, which is
  // what absorbed the field (131072 entries out of 4 MB either way).
  TEST_CASE("the static evaluation field costs no table entries")
  {
    // 17 bytes of content without the field -- 4 key, 4 score, 4 move, 2
    // depth, 2 generation, 1 type -- and 19 with it, each rounded to 20 by
    // the 4-byte alignment. Either way three to a 64-byte line: four would
    // need 16 bytes an entry, which 17 already exceeds.
    REQUIRE_EQ(sizeof(tt_entry_t), 20u);
    REQUIRE_EQ(sizeof(tt_cluster_t), 64u);
    REQUIRE_EQ(TT_CLUSTER_ENTRIES, 64u / sizeof(tt_entry_t));
    REQUIRE(sizeof(tt_entry_t) - sizeof(int16_t) > 64u / 4);

    // And the count is the request's whole: 4 MB is 65536 lines of three.
    transposition_table_t table = {};
    tt_resize(&table, 4);

    REQUIRE_EQ(table.cluster_count, 65536u);
    REQUIRE_EQ(table.entry_count, 196608u);

    tt_free(&table);
  }


  // Two positions sharing a cluster must not be confused for one another. The
  // whole point of storing the key is that a collision reads as a miss, and a
  // probe that skipped the comparison would return a score belonging to an
  // unrelated position. Since S119 the key is the hash's low 32 bits, so the
  // two here share the cluster and differ in those bits; the case where they
  // agree in all 32 is the partial key's own, below.
  TEST_CASE("a colliding key is a miss, not somebody else's entry")
  {
    transposition_table_t table = {};
    tt_resize(&table, 1);
    tt_new_search(&table);

    const board_t stored = board_keyed(0x1000ULL);
    tt_store_entry(&table, &stored, 5, 42, TT_PV_NODE, 0x1111);

    const board_t colliding = board_keyed(0x1000ULL + table.cluster_count);

    REQUIRE_EQ(tt_cluster_index(&table, stored.hash),
               tt_cluster_index(&table, colliding.hash));
    REQUIRE_NE(tt_key_of(stored.hash), tt_key_of(colliding.hash));
    REQUIRE(tt_get_entry(&table, &colliding) == nullptr);
    REQUIRE(tt_get_entry(&table, &stored) != nullptr);

    tt_free(&table);
  }


  TEST_CASE("within one search the deeper entry keeps the slot")
  {
    transposition_table_t table = {};
    tt_resize(&table, 1);
    tt_new_search(&table);

    const board_t board = board_keyed(0x2000ULL);

    tt_store_entry(&table, &board, 9, 100, TT_PV_NODE, 0x1111);
    tt_store_entry(&table, &board, 4, 200, TT_PV_NODE, 0x2222);

    const tt_entry_t* entry = tt_get_entry(&table, &board);
    REQUIRE(entry != nullptr);
    REQUIRE_MESSAGE(entry->depth == 9, "a shallower result overwrote a deeper");
    REQUIRE_EQ(entry->score, 100);

    // Equal depth is allowed to replace: the later result is the more recent.
    tt_store_entry(&table, &board, 9, 300, TT_PV_NODE, 0x3333);
    REQUIRE_EQ(tt_get_entry(&table, &board)->score, 300);

    tt_free(&table);
  }


  // Across searches the depth rule is dropped, or a deep entry from an early
  // iteration would hold a slot for the rest of the game.
  TEST_CASE("a new search may replace at any depth")
  {
    transposition_table_t table = {};
    tt_resize(&table, 1);
    tt_new_search(&table);

    const board_t board = board_keyed(0x3000ULL);
    tt_store_entry(&table, &board, 12, 100, TT_PV_NODE, 0x1111);

    tt_new_search(&table);
    tt_store_entry(&table, &board, 2, 500, TT_ALPHA_NODE, 0x2222);

    const tt_entry_t* entry = tt_get_entry(&table, &board);
    REQUIRE(entry != nullptr);
    REQUIRE_EQ(entry->depth, 2);
    REQUIRE_EQ(entry->score, 500);

    tt_free(&table);
  }


  // Generation zero marks a slot that was never written, so the counter must
  // skip it when it wraps - otherwise every entry in the table suddenly looks
  // like it belongs to the current search. 16 bits since S119, so the loop
  // runs past one wrap and counts it.
  TEST_CASE("the generation counter never wraps to zero")
  {
    transposition_table_t table = {};
    tt_resize(&table, 1);

    bool wrapped = false;

    for (int i = 0; i < 65535 + 600; ++i) {
      const uint16_t before = table.generation;
      tt_new_search(&table);
      REQUIRE_MESSAGE(table.generation != 0, ("after " + std::to_string(i)));

      if (table.generation < before) { wrapped = true; }
    }

    REQUIRE(wrapped);

    tt_free(&table);
  }


  // Every caller has to tolerate a table that could not be allocated, because
  // tt_resize() gives up rather than refusing to play.
  TEST_CASE("an unallocated table stores nothing and answers nothing")
  {
    transposition_table_t table = {};
    const board_t board = board_keyed(0x4000ULL);

    tt_store_entry(&table, &board, 5, 100, TT_PV_NODE, 0x1111);
    REQUIRE(tt_get_entry(&table, &board) == nullptr);
  }


  TEST_CASE("reset clears the entries but keeps the allocation")
  {
    transposition_table_t table = {};
    tt_resize(&table, 1);
    tt_new_search(&table);

    const board_t board = board_keyed(0x5000ULL);
    tt_store_entry(&table, &board, 5, 100, TT_PV_NODE, 0x1111);
    REQUIRE(tt_get_entry(&table, &board) != nullptr);

    const size_t entries_before = table.entry_count;
    tt_reset(&table);

    REQUIRE(tt_get_entry(&table, &board) == nullptr);
    REQUIRE_EQ(table.entry_count, entries_before);
    REQUIRE(table.clusters != nullptr);

    tt_free(&table);
  }


  // S119: the table as clusters of three, replacement by depth and age, the
  // index by multiply, `hashfull`. The helpers place positions by their hash
  // alone, which is all the table reads off a board.

  // The first hash the table maps to cluster `c`. The index is a
  // nondecreasing function of the hash, so a bisection finds it.
  static uint64_t first_hash_of(const transposition_table_t& table, size_t c)
  {
    uint64_t lo = 0;
    uint64_t hi = UINT64_MAX;

    while (lo < hi) {
      const uint64_t mid = lo + (hi - lo) / 2;

      if (tt_cluster_index(&table, mid) >= c) {
        hi = mid;
      } else {
        lo = mid + 1;
      }
    }

    return lo;
  }

  // `count` hashes in cluster `c` with distinct low 32 bits: as many
  // positions, as far as the table can tell. A cluster spans 2^64 /
  // cluster_count hashes, 2^50 at 1 MB, so the offset keeps them clear of its
  // edges; each case still requires the cluster it was given.
  static std::vector<uint64_t> hashes_in(const transposition_table_t& table,
                                         size_t c, size_t count)
  {
    const uint64_t base = first_hash_of(table, c) + (1ULL << 33);
    std::vector<uint64_t> hashes;

    for (size_t i = 0; i < count; ++i) {
      hashes.push_back(base + 0x101 * (i + 1));
      REQUIRE_EQ(tt_cluster_index(&table, hashes.back()), c);
    }

    return hashes;
  }

  static void put(transposition_table_t * table, uint64_t hash, int depth)
  {
    const board_t board = board_keyed(hash);
    tt_store_entry(table, &board, depth, depth * 10, TT_PV_NODE, 0x1111);
  }

  static const tt_entry_t* find(const transposition_table_t* table,
                                uint64_t hash)
  {
    const board_t board = board_keyed(hash);
    return tt_get_entry(table, &board);
  }


  TEST_CASE("a cluster holds three positions and a fourth replaces one")
  {
    transposition_table_t table = {};
    tt_resize(&table, 1);
    tt_new_search(&table);

    const std::vector<uint64_t> h = hashes_in(table, 7, 4);

    put(&table, h[0], 3);
    put(&table, h[1], 4);
    put(&table, h[2], 5);

    REQUIRE(find(&table, h[0]) != nullptr);
    REQUIRE(find(&table, h[1]) != nullptr);
    REQUIRE(find(&table, h[2]) != nullptr);

    // Same position again: its own entry is updated, not a second one made.
    put(&table, h[2], 6);
    REQUIRE_EQ(find(&table, h[2])->depth, 6);

    // The fourth takes the way worth least, the shallowest of this search.
    put(&table, h[3], 1);

    CHECK(find(&table, h[0]) == nullptr);
    CHECK(find(&table, h[1]) != nullptr);
    CHECK(find(&table, h[2]) != nullptr);
    CHECK(find(&table, h[3]) != nullptr);

    tt_free(&table);
  }


  // Depth and age together, each case built so the other half of the rule
  // alone would pick a different way. The weight is two plies a search
  // (TT_AGE_PLIES); the arithmetic for each way is beside it. Killed here:
  // TC01 (age ignored) by the first half, TC02 (depth ignored) by the second.
  TEST_CASE("replacement weighs depth and age together")
  {
    transposition_table_t table = {};
    tt_resize(&table, 1);

    {
      // Age decides: depth alone would replace B, the shallowest.
      tt_new_search(&table);
      const std::vector<uint64_t> h = hashes_in(table, 11, 4);

      put(&table, h[0], 5);  // A: 5 - 2 * 3 = -1
      tt_new_search(&table);
      tt_new_search(&table);
      tt_new_search(&table);
      put(&table, h[1], 3);  // B: 3
      put(&table, h[2], 8);  // C: 8

      REQUIRE(find(&table, h[0]) != nullptr);
      REQUIRE_EQ(tt_age(table.generation, find(&table, h[0])->generation), 3u);

      put(&table, h[3], 1);

      CHECK_MESSAGE(find(&table, h[0]) == nullptr, "age was not weighed");
      CHECK(find(&table, h[1]) != nullptr);
      CHECK(find(&table, h[2]) != nullptr);
      CHECK(find(&table, h[3]) != nullptr);
    }

    {
      // Depth decides: age alone would replace A, the oldest.
      tt_new_search(&table);
      const std::vector<uint64_t> h = hashes_in(table, 12, 4);

      put(&table, h[0], 12);  // A: 12 - 2 * 1 = 10
      tt_new_search(&table);
      put(&table, h[1], 2);  // B: 2
      put(&table, h[2], 9);  // C: 9

      REQUIRE_EQ(tt_age(table.generation, find(&table, h[0])->generation), 1u);

      put(&table, h[3], 1);

      CHECK(find(&table, h[0]) != nullptr);
      CHECK_MESSAGE(find(&table, h[1]) == nullptr, "depth was not weighed");
      CHECK(find(&table, h[2]) != nullptr);
      CHECK(find(&table, h[3]) != nullptr);
    }

    tt_free(&table);
  }


  // The counter runs 1 to 65535 and comes round. An entry written at 65535
  // is one search old at 1, not current and not 65534 searches in the future.
  // S271 found the 8-bit counter's wrap making an old entry read as current;
  // here the reading is a distance on the cycle. TC03 reads it as a plain
  // difference floored at 0, which is the wrap read as current.
  TEST_CASE("age is a distance on the counter's cycle")
  {
    CHECK_EQ(tt_age(7, 7), 0u);
    CHECK_EQ(tt_age(9, 7), 2u);
    CHECK_EQ(tt_age(1, 65535), 1u);
    CHECK_EQ(tt_age(3, 65534), 4u);
    CHECK_EQ(tt_age(65535, 1), 65534u);

    transposition_table_t table = {};
    tt_resize(&table, 1);

    table.generation = 65534;
    tt_new_search(&table);
    REQUIRE_EQ(table.generation, 65535);

    const std::vector<uint64_t> h = hashes_in(table, 13, 4);

    put(&table, h[0], 6);  // A: 6 - 2 * 1 = 4 once the counter has come round

    tt_new_search(&table);
    REQUIRE_EQ(table.generation, 1);

    put(&table, h[1], 5);  // B: 5
    put(&table, h[2], 7);  // C: 7

    put(&table, h[3], 1);

    CHECK_MESSAGE(find(&table, h[0]) == nullptr,
                  "an entry from before the wrap was weighed as current");
    CHECK(find(&table, h[1]) != nullptr);
    CHECK(find(&table, h[2]) != nullptr);

    tt_free(&table);
  }


  // S271's finding, structurally: a direct-mapped slot whose entry read as
  // current refused every shallower store for the rest of the search. Now a
  // position the cluster does not hold always gets a way, however deep and
  // current the three it finds. TC04 puts the refusal back.
  TEST_CASE("a full cluster never refuses a new position")
  {
    transposition_table_t table = {};
    tt_resize(&table, 1);
    tt_new_search(&table);

    const std::vector<uint64_t> h = hashes_in(table, 21, 4);

    put(&table, h[0], 20);
    put(&table, h[1], 30);
    put(&table, h[2], 40);

    // Precondition: three current entries, each deeper than the store below.
    for (size_t i = 0; i < 3; ++i) {
      REQUIRE(find(&table, h[i]) != nullptr);
      REQUIRE_EQ(find(&table, h[i])->generation, table.generation);
      REQUIRE(find(&table, h[i])->depth > 1);
    }

    put(&table, h[3], 1);
    CHECK(find(&table, h[3]) != nullptr);

    tt_free(&table);
  }


  // The residual aliasing tt_age() states: entries untouched for exactly one
  // full cycle of the counter read as current (age 0) for that one search.
  // They must still give way to another position, however deep. The three
  // are written deep, the counter is taken round once, and the store comes
  // in below every one of them -- the precondition the refusal needs, so
  // TC04 (a current, deeper way refuses a new position) turns this red on
  // its own.
  TEST_CASE("an entry aliased to current never refuses a new position")
  {
    transposition_table_t table = {};
    tt_resize(&table, 1);
    tt_new_search(&table);

    const std::vector<uint64_t> h = hashes_in(table, 22, 4);

    put(&table, h[0], 30);
    put(&table, h[1], 40);
    put(&table, h[2], 50);

    const uint16_t written = table.generation;

    for (unsigned i = 0; i < TT_GENERATION_CYCLE; ++i) {
      tt_new_search(&table);
    }

    // Precondition: the counter has come round to the very value the three
    // were written at, so each reads as this search's own and deeper than
    // the store below.
    REQUIRE_EQ(table.generation, written);

    for (size_t i = 0; i < 3; ++i) {
      const tt_entry_t* entry = find(&table, h[i]);
      REQUIRE(entry != nullptr);
      REQUIRE_EQ(tt_age(table.generation, entry->generation), 0u);
      REQUIRE(entry->depth > TT_DEPTH_QS);
    }

    put(&table, h[3], TT_DEPTH_QS);
    CHECK(find(&table, h[3]) != nullptr);

    tt_free(&table);
  }


  // THE PARTIAL KEY'S COLLISION PATH, documented rather than prevented (S119,
  // DEC-258): two hashes in one cluster that agree in their low 32 bits are
  // one position to the table, so a probe for the second returns the first's
  // entry. tt_get_entry() states the rate and what guards each reader; "a
  // colliding table entry cannot extend a mate line" in the mate line suite is
  // the guard on the reader that publishes a line.
  TEST_CASE("a partial-key collision reads the other position's entry")
  {
    transposition_table_t table = {};
    tt_resize(&table, 1);
    tt_new_search(&table);

    const uint64_t stored = hashes_in(table, 30, 1)[0];
    const uint64_t other = stored + (1ULL << 32);

    REQUIRE_EQ(tt_cluster_index(&table, stored),
               tt_cluster_index(&table, other));
    REQUIRE_EQ(tt_key_of(stored), tt_key_of(other));
    REQUIRE(find(&table, other) == nullptr);

    put(&table, stored, 9);

    const tt_entry_t* read = find(&table, other);
    REQUIRE(read != nullptr);
    CHECK_EQ(read->depth, 9);
    CHECK_EQ(read->score, 90);

    // And a never-written entry, key 0, does not match a hash whose low 32
    // bits are 0. TC05 drops the written test from the probe.
    const uint64_t zero_low = first_hash_of(table, 40) + (1ULL << 40);
    REQUIRE_EQ(tt_key_of(zero_low), 0u);
    REQUIRE_EQ(tt_cluster_index(&table, zero_low), 40u);
    CHECK(find(&table, zero_low) == nullptr);

    tt_free(&table);
  }


  // Hash 3 is 49152 clusters, not a power of two. Until S119 the count was
  // floored to one; now the index multiplies, the last cluster is reachable,
  // and the third of the table above the old floor is used in proportion.
  TEST_CASE("a Hash that is not a power of two is indexed whole")
  {
    transposition_table_t table = {};
    tt_resize(&table, 3);
    tt_new_search(&table);

    REQUIRE_EQ(table.cluster_count, 49152u);
    REQUIRE_FALSE(std::has_single_bit(table.cluster_count));

    const size_t floor = std::bit_floor(table.cluster_count);

    CHECK_EQ(tt_cluster_index(&table, 0), 0u);
    CHECK_EQ(tt_cluster_index(&table, UINT64_MAX), table.cluster_count - 1);

    // An entry in the last cluster round-trips.
    put(&table, UINT64_MAX, 4);
    REQUIRE(find(&table, UINT64_MAX) != nullptr);
    CHECK_EQ(find(&table, UINT64_MAX)->depth, 4);

    // A fixed splitmix64 stream: about a third of it lands above the old
    // floor, 16384 / 49152.
    uint64_t state = 0x5119;
    size_t above = 0;
    const size_t samples = 120000;

    for (size_t i = 0; i < samples; ++i) {
      state += 0x9e3779b97f4a7c15ULL;
      uint64_t z = state;
      z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL;
      z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL;
      z ^= z >> 31;

      const size_t index = tt_cluster_index(&table, z);
      REQUIRE(index < table.cluster_count);

      if (index >= floor) { above++; }
    }

    CHECK(above > samples * 30 / 100);
    CHECK(above < samples * 37 / 100);

    tt_free(&table);
  }


  // The index's fallback for a compiler without a 128-bit type, held to the
  // 128-bit product wherever that type exists.
  TEST_CASE("the multiply's two forms agree")
  {
#if defined(__SIZEOF_INT128__)
    uint64_t state = 0x119;

    const auto next = [&state]() {
      state += 0x9e3779b97f4a7c15ULL;
      uint64_t z = state;
      z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL;
      z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL;
      return z ^ (z >> 31);
    };

    const auto wide = [](uint64_t a, uint64_t b) {
      return static_cast<uint64_t>((static_cast<unsigned __int128>(a) * b) >>
                                   64);
    };

    const uint64_t edges[] = {0ULL, 1ULL, 0xffffffffULL, UINT64_MAX};

    for (const uint64_t a : edges) {
      for (const uint64_t b : edges) {
        REQUIRE_EQ(tt_mul_hi64_halves(a, b), wide(a, b));
      }
    }

    for (int i = 0; i < 20000; ++i) {
      const uint64_t a = next();
      const uint64_t b = (i % 2 == 0) ? next() : (next() >> 20);
      REQUIRE_EQ(tt_mul_hi64_halves(a, b), wide(a, b));
    }
#else
    MESSAGE("no 128-bit type: the fallback is the index and nothing checks it");
#endif
  }


  // `hashfull` is permille of the first 1002 entries the current search
  // wrote. TC06 counts every written entry, which reads 1000 after the first
  // few searches and says nothing.
  TEST_CASE("hashfull counts the current search's entries")
  {
    transposition_table_t table = {};
    tt_resize(&table, 1);
    tt_new_search(&table);

    CHECK_EQ(tt_hashfull(&table), 0);

    // One way in each sampled cluster: 334 of 1002.
    for (size_t c = 0; c < 334; ++c) {
      put(&table, hashes_in(table, c, 1)[0], 1);
    }

    CHECK_EQ(tt_hashfull(&table), 333);

    // Outside the sample: no change.
    put(&table, hashes_in(table, 5000, 1)[0], 1);
    CHECK_EQ(tt_hashfull(&table), 333);

    // Every way: the whole of it.
    for (size_t c = 0; c < 334; ++c) {
      for (const uint64_t hash : hashes_in(table, c, 3)) {
        put(&table, hash, 1);
      }
    }

    CHECK_EQ(tt_hashfull(&table), 1000);

    // A new search has written nothing yet.
    tt_new_search(&table);
    CHECK_EQ(tt_hashfull(&table), 0);

    tt_free(&table);
  }
}


// Static exchange evaluation, checked against positions where the answer can
// be worked out by hand. This is the kind of function that looks right, passes
// a search, and quietly throws away a piece a hundred games later.
TEST_SUITE("search: static exchange evaluation")
{
  static move_t find_move(game_t * g, index_t from, index_t to)
  {
    move_t moves[MAX_MOVES];
    const size_t count = generate_moves(game_tables(), &g->board, moves);

    for (size_t i = 0; i < count; ++i) {
      if (MOVE_FROM(moves[i]) == from && MOVE_TO(moves[i]) == to) {
        return moves[i];
      }
    }

    return 0;
  }


  TEST_CASE_FIXTURE(search_fixture_t,
                    "the exchange comes out at the right value")
  {
    struct case_t
    {
      std::string fen;
      index_t from;
      index_t to;
      int value;
      std::string title;
    };

    // clang-format off
    const std::vector<case_t> cases = {
      // Nothing defends the pawn: a clean win of one pawn.
      {"4k3/8/8/3p4/4P3/8/8/4K3 w - - 0 1",        e4, d5,  100, "free pawn"},

      // The pawn on c6 recaptures, so it is pawn for pawn.
      {"4k3/8/2p5/3p4/4P3/8/8/4K3 w - - 0 1",      e4, d5,    0, "pawn takes pawn, defended by a pawn"},

      // Queen takes a defended pawn: wins 100, loses a 900 queen.
      {"4k3/8/2p5/3p4/8/8/8/3QK3 w - - 0 1",       d1, d5, -800, "queen grabs a pawn a pawn defends"},

      // Rook takes an undefended rook.
      {"4k3/8/8/3r4/8/8/8/3RK3 w - - 0 1",         d1, d5,  500, "rook takes a loose rook"},

      // Rook takes a rook that a pawn defends: 500 for a 500 rook, then the
      // pawn takes, so the exchange is a rook down.
      {"4k3/8/2p5/3r4/8/8/8/3RK3 w - - 0 1",       d1, d5,    0, "rook takes rook, pawn recaptures"},

      // Both sides pile on: pawn takes pawn, knight recaptures, bishop takes
      // the knight, and nothing is left to answer.
      {"4k3/8/2n5/3p4/4P3/5B2/8/4K3 w - - 0 1",    e4, d5,  100, "the exchange runs and White comes out ahead"},
    };
    // clang-format on

    for (const case_t& test : cases) {
      REQUIRE_MESSAGE(load_FEN(test.fen, &game), test.title);

      const move_t move = find_move(&game, test.from, test.to);
      REQUIRE_MESSAGE(move != 0, (test.title + ": move is not legal here"));

      const int value = see(&game.board, move);
      REQUIRE_MESSAGE(value == test.value,
                      (test.title + ": got " + std::to_string(value) +
                       " expected " + std::to_string(test.value)));
    }
  }


  // A quiet move takes nothing, so the exchange starts from zero and can only
  // be negative if the destination is attacked.
  TEST_CASE_FIXTURE(search_fixture_t,
                    "a quiet move into an attack loses material")
  {
    REQUIRE(load_FEN("4k3/8/2p5/8/8/8/8/3QK3 w - - 0 1", &game));

    const move_t safe = find_move(&game, d1, d4);
    REQUIRE(safe != 0);
    REQUIRE_EQ(see(&game.board, safe), 0);

    // d5 is attacked by the pawn on c6 and defended by nothing.
    const move_t hangs = find_move(&game, d1, d5);
    REQUIRE(hangs != 0);
    REQUIRE_MESSAGE(
        see(&game.board, hangs) < 0,
        "moving a queen onto a square a pawn covers must be losing");
  }
}


// see_ge() answers the comparison that see() would, but stops early. The two
// are separate implementations of the same idea, so the only way to trust the
// fast one is to check it against the exact one everywhere the search could
// call it.
TEST_SUITE("search: see_ge agrees with see")
{
  TEST_CASE_FIXTURE(search_fixture_t,
                    "over every legal move of every test position")
  {
    const std::vector<int> thresholds = {-900, -500, -100, -1, 0, 1, 100, 500};
    size_t checked = 0;

    for (const std::string& fen : all_test_fens()) {
      REQUIRE_MESSAGE(load_FEN(fen, &game), ("FEN: " + fen));

      move_t moves[MAX_MOVES];
      const size_t count = generate_moves(game_tables(), &game.board, moves);

      for (size_t i = 0; i < count; ++i) {
        const int exact = see(&game.board, moves[i]);

        for (const int threshold : thresholds) {
          const bool fast = see_ge(&game.board, moves[i], threshold);

          REQUIRE_MESSAGE(fast == (exact >= threshold),
                          ("FEN: " + fen + " move " + print_move(moves[i]) +
                           " see " + std::to_string(exact) + " threshold " +
                           std::to_string(threshold) + " see_ge said " +
                           (fast ? "yes" : "no")));
          checked++;
        }
      }
    }

    REQUIRE(checked > 10000);
  }
}


TEST_SUITE("search: windowed root")
{
  // Regression, S021. search() now takes a window, so the root can fail high --
  // with beta = MAX it never could. The cutoff `break` in negamax() jumps out
  // before the block that maintains the principal variation, so a root that
  // failed high published the move that caused the cutoff while the PV row
  // still described whatever earlier move last beat alpha.
  //
  // Found by the Debug build's assert at the bottom of search(), which is the
  // only thing that said so: the step-completion gate runs `ctest -L fast`
  // against the Release build, where the assertion is compiled out. Reproduced
  // there as `best=b1c3 pv0=d2d4 pvlen=5` at depth 5, alpha -32, beta 68,
  // score 68, from `position startpos moves e2e4 e7e5` and `go nodes 20000`.
  //
  // The aspiration loop discards a failed-high result and re-searches, so
  // nothing ever reached a GUI. This pins search()'s postcondition rather than
  // any UCI output: the next caller to keep a windowed result is the one it
  // protects, and the assert cannot protect it in the build the gate runs.
  //
  // The loop below is the engine's own, deliberately: one search_state_t and
  // one warm transposition table across deepening iterations, with a window
  // around the previous iteration's score. A single windowed search cannot
  // produce the shape -- move ordering searches the best root move first, so it
  // causes the cutoff before anything has beaten alpha, and the PV is empty.
  // It takes an ordering that is good but not perfect, which is what a warm
  // table across depths gives.
  //
  // Non-vacuous by construction: the case REQUIREs that the run actually
  // reached a root that failed high while holding a non-empty PV. A run that
  // never reaches it proves nothing and says so.
  TEST_CASE_FIXTURE(search_fixture_t,
                    "a root that fails high still starts its own pv")
  {
    // clang-format off
    const std::vector<std::string> fens = {
      DEFAULT_POSITION,
      "rnbqkbnr/pppp1ppp/8/4p3/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2",
      "r4rk1/1pp1qppp/p1np1n2/2b1p1B1/2B1P1b1/P1NP1N2/1PP1QPPP/R4RK1 w - - 0 10",
      "r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq - 0 1",
    };
    // clang-format on

    static std::atomic_bool never_stop = false;
    int fail_highs_with_a_pv = 0;

    for (const std::string& fen : fens) {
      REQUIRE(load_FEN(fen, &game));

      never_stop = false;
      tt_reset(&tt);
      tt_new_search(&tt);

      search_state_t state = {};
      state.tt = &tt;
      state.stop = &never_stop;

      int previous = 0;

      for (int depth = 1; depth <= 8; ++depth) {
        int alpha = -SEARCH_SCORE_INF;
        int beta = SEARCH_SCORE_INF;

        if (depth >= ASPIRATION_MIN_DEPTH) {
          alpha = previous - ASPIRATION_DELTA;
          beta = previous + ASPIRATION_DELTA;
        }

        const search_t result = search(depth, &game, &state, alpha, beta);

        const std::string title = fen + " depth " + std::to_string(depth) +
                                  " window [" + std::to_string(alpha) + ", " +
                                  std::to_string(beta) + "]";

        if (result.pv.length > 0) {
          REQUIRE_MESSAGE(result.best_move == result.pv.table[0], title);

          if (result.score >= beta) { fail_highs_with_a_pv++; }
        }

        // Only a score inside the window is a score; a bound is not a centre to
        // build the next window around. Same rule the engine follows.
        if (result.score > alpha && result.score < beta) {
          previous = result.score;
        }
      }
    }

    // The precondition. Without it every assertion above is skippable by a run
    // that never failed high at the root at all.
    REQUIRE(fail_highs_with_a_pv > 0);
  }


  // S210, 2026-09-04_adversarial-F03. iterative_deepening_search() keeps an
  // aborted iteration's move on this argument: "the root replaces its move only
  // when that move beats every move searched before it at this depth, and the
  // first move it searches is the previous iteration's best". Nothing ordered
  // the root that way except the table. score_move() puts one move first, the
  // tt_move, and the root read it from tt_get_entry(); there is no root move
  // list carrying the previous iteration's result. tt_store_entry() lets a
  // store of another position replace the way worth least in its cluster, and
  // the generation is per `go` rather than per iteration, so a node of the
  // next iteration whose key lands in the root's cluster evicts the root's
  // entry whenever that entry is the least worth there (until S119 the slot
  // was one entry and any unreduced ply-1 node landing on it did), and the
  // aspiration re-search that follows probes a miss and orders the root by
  // captures, killers and history instead. Under the aspiration window the
  // first move to beat `score - delta` is then published before the previous
  // best has been searched at this depth, and an abort right there played it.
  //
  // The mechanism was read off the code and never reproduced, which is why the
  // repair is a premise made true rather than a bug fixed: search_state_t
  // carries root_move_hint, the last completed iteration's best move, and the
  // root falls back to it exactly where the table has nothing.
  //
  // A missing entry is what the table cannot be made to guarantee, so the case
  // takes it directly: the table is wiped between the two drives, which is the
  // same thing an eviction leaves behind.
  TEST_CASE_FIXTURE(search_fixture_t,
                    "the root's first move survives a lost table entry")
  {
    const std::string fen =
        "r4rk1/1pp1qppp/p1np1n2/2b1p1B1/2B1P1b1/P1NP1N2/1PP1QPPP/R4RK1 w - - "
        "0 10";

    static std::atomic_bool never_stop = false;

    // One drive of ply 0 against a table that holds nothing, with the hint the
    // caller supplies. Returns the first move the root searched.
    auto first_root_move = [&fen](move_t hint) {
      REQUIRE(load_FEN(fen, &game));

      never_stop = false;
      tt_reset(&tt);
      tt_new_search(&tt);

      search_state_t state = {};
      state.tt = &tt;
      state.stop = &never_stop;
      state.root_move_hint = hint;

      search_node_probe_t probe = {};
      probe.ply = 0;
      state.probe = &probe;

      negamax_probed(-SEARCH_SCORE_INF, SEARCH_SCORE_INF, 2, 0, &game, &state,
                     0, true);

      REQUIRE(probe.move_count > 0);

      return probe.moves[0];
    };

    // What the root does with nothing to go on: captures, killers and history.
    const move_t without_a_hint = first_root_move(0);

    REQUIRE(without_a_hint != 0);

    // A legal quiet that the ordering above does not put first, so the hint has
    // something to change. Taken from the position's own move list rather than
    // written down, so a change to the generator or to score_move() moves it
    // with them.
    move_t hint = 0;
    {
      REQUIRE(load_FEN(fen, &game));

      move_t moves[MAX_MOVES];
      const size_t count = legal_moves(&game, moves);

      for (size_t i = 0; i < count; ++i) {
        if (moves[i] == without_a_hint || MOVE_CAPTURE(moves[i])) { continue; }

        hint = moves[i];
        break;
      }
    }

    REQUIRE(hint != 0);
    REQUIRE(hint != without_a_hint);

    // The claim: with the table empty the root searches the hint first anyway,
    // which is exactly the sentence the iterative deepening loop relies on.
    CHECK_EQ(first_root_move(hint), hint);

    // And the hint reaches the root and nowhere else. A node below ply 0 orders
    // itself from the table and from its own history, so the same drive one ply
    // in must be untouched by it.
    auto first_move_at_ply_one = [&fen](move_t root_hint) {
      REQUIRE(load_FEN(fen, &game));

      never_stop = false;
      tt_reset(&tt);
      tt_new_search(&tt);

      search_state_t state = {};
      state.tt = &tt;
      state.stop = &never_stop;
      state.root_move_hint = root_hint;

      search_node_probe_t probe = {};
      probe.ply = 1;
      state.probe = &probe;

      negamax_probed(-SEARCH_SCORE_INF, SEARCH_SCORE_INF, 2, 1, &game, &state,
                     0, true);

      REQUIRE(probe.move_count > 0);

      return probe.moves[0];
    };

    CHECK_EQ(first_move_at_ply_one(hint), first_move_at_ply_one(0));
  }
}


// Every guard on null move pruning, reverse futility and late move reduction,
// one case each, with the guard's own condition established before the search
// so the guard is the only thing between the node and the rule. S191.
//
// The 2026-09-04 test review removed five of these guards one at a time and
// found each removal caught by a single golden count in test_mate_carry.cpp
// and by nothing else, three of the five leaving the depth-9 bench identical
// as well -- so INV-6 would have passed them too (F02). What the cases here
// read is `search_node_probe_t`, which records the pruning decisions of
// exactly one node and is written by negamax and never read by it.
TEST_SUITE("search: pruning and reduction guards")
{
  // search.cpp's, pinned here rather than shared, for the reason the two
  // suites above pin them: a change to either should read as a disagreement.
  static constexpr int MATE_MAX_LOCAL = 49000;
  static constexpr int MATE_MIN_LOCAL = 48000;

  // search.cpp's DRAW_SCORE, pinned here for the same reason: what a node with
  // no legal move returns when it is not in check, and therefore the number a
  // false stalemate would come back as.
  static constexpr int DRAW_SCORE_LOCAL = 0;

  // The drive depth for every null-move case. The only depth at which the
  // block's own `depth - 1 - null_reduction >= 1` clears by exactly one ply,
  // which each case asserts rather than assumes: a ply shallower the reduced
  // search is zero plies deep and the pass is never made, so a case
  // driven there would pass with the guard removed.
  //
  // **Derived from `NULL_MOVE_BASE` and `NULL_MOVE_DIVISOR` since S114**, so a
  // refit of either cannot strand the cases at a depth the null move never
  // runs at: at a divisor of 5 the reduction at depth 5 is 4, and a literal 5
  // left every one of them red at its own precondition (DEC-244). At the
  // shipped 3 and 6 it is 5, the literal it replaces, and every assertion is
  // the one it was. -1 where no depth clears by exactly one ply, which each
  // case's precondition then reports. Taken once, at the build's defaults; a
  // tune case that moves either parameter derives its own. It stayed when
  // S114's static-score term left, by its pre-registration's H0 row: the
  // reduction is the base and the depth share again, which is all this reads.
  static constexpr int null_drive_depth_for(int base, int divisor)
  {
    for (int depth = 1; depth < 64; ++depth) {
      if (depth - 1 - (base + depth / divisor) == 1) { return depth; }
    }

    return -1;
  }

  static const int NULL_DRIVE_DEPTH =
      null_drive_depth_for(NULL_MOVE_BASE, NULL_MOVE_DIVISOR);

  // An ordinary beta, inside the mate band by three orders of magnitude. Cases
  // that are about a band edge set their own.
  //
  // **Not the null-move drives' beta since S114's second verdict**: 100 stands
  // above the static score of every board those drives search (the castled
  // pawn wall reads 0 for the side to move, the Italian -55), so that
  // verdict's entry gate refused the pass before the guard each case is about
  // decided. Those drives took the node's own static score, `evaluate()` on
  // the wiped table, as the reverse-futility cases already set theirs
  // (DEC-233's second repair), and kept it when the gate left on its reading:
  // a beta at the static score is an ordinary window, so each premise holds
  // without the gate as well, and every assertion is the one it was.
  //
  // No code reads it; it stays because five later comments cite it (S260).
  [[maybe_unused]] static constexpr int ORDINARY_BETA = 100;

  // A well-formed previous move, which is all the null-move guard reads of it
  // -- `prev_move != 0` -- and all score_move needs to index counter_moves
  // with. 1.e4, so the piece and both squares are real.
  static const move_t PREV_MOVE = NEW_MOVE(e2, e4, W_PAWN, TO_NONE, 0, 1, 0, 0);

  // Drives one node with a probe attached to it.
  //
  // The table is wiped and a new search started before every drive, which is
  // what keeps a case from reading an entry an earlier one wrote and, more
  // to the point here, keeps `static_eval` equal to `evaluate()`: negamax
  // takes the stored evaluation where the probe found one (S103), and the
  // reverse-futility cases below set beta from a fresh `evaluate()` call.
  struct guard_fixture_t : search_fixture_t
  {
    std::atomic_bool never_stop{false};
    search_state_t state = {};
    search_node_probe_t probe = {};

    void load(const std::string& fen, int ply)
    {
      REQUIRE_MESSAGE(load_FEN(fen, &game), ("FEN: " + fen));
      REQUIRE_MESSAGE(position_is_reachable(&game),
                      (fen + " is not a position a legal game can reach"));

      tt_reset(&tt);
      tt_new_search(&tt);

      never_stop = false;
      state = {};
      state.tt = &tt;
      state.stop = &never_stop;

      probe = {};
      probe.ply = ply;
      state.probe = &probe;
    }

    // Everything the null-move block tests except the one guard the case is
    // about, asserted before the drive. Without this a case saying "no null
    // move here" passes for the wrong reason -- some other condition of the
    // block was false and the guard under test never decided anything.
    //
    // `!is_pv` and `ply > 0` are properties of the drive and are asserted at
    // the call site; the rest are properties of the position and the window.
    void require_null_move_preconditions(int depth, int beta, move_t prev)
    {
      REQUIRE_EQ(depth - 1 - (NULL_MOVE_BASE + (depth / NULL_MOVE_DIVISOR)), 1);
      REQUIRE(prev != 0);
      REQUIRE(beta < MATE_MIN_LOCAL);
      REQUIRE(beta > -MATE_MIN_LOCAL);
      REQUIRE(game_phase(&game.board) > 0);
      REQUIRE(!is_check(&game));
    }

    // The node ran far enough to have made a null move. The block sits above
    // the move loop, so a node that searched a move is a node that passed the
    // block, and "no null move was made" is then a decision and not an early
    // return from somewhere higher up.
    void require_the_node_reached_its_move_loop() const
    {
      REQUIRE_MESSAGE(probe.move_count > 0,
                      "the drive returned before its move loop, so nothing "
                      "here is evidence about the null-move block");
    }
  };


  // One row of adocs/data/S165_defender_set.tsv.
  struct defender_row_t
  {
    std::string fen;
    int mated_in;
    int ply;
  };


  // The S165 defender set: 104 nodes proved to be losing to a forced mate,
  // built to measure the negative mate-band guard and read by nothing in
  // tests/ until now.
  //
  // Same reader as test_mate_carry.cpp's read_cases(): skip blanks, comments
  // and the header row, split on tabs.
  static std::vector<defender_row_t> read_defender_set()
  {
#ifndef CHESSO_SOURCE_DIR
#error "CHESSO_SOURCE_DIR is not defined; see tests/CMakeLists.txt"
#endif

    const std::string path =
        std::string(CHESSO_SOURCE_DIR) + "/adocs/data/S165_defender_set.tsv";

    std::ifstream file(path);
    REQUIRE_MESSAGE(file.good(), ("Cannot open " + path));

    std::vector<defender_row_t> rows;
    std::string line;

    while (std::getline(file, line)) {
      if (line.empty() || line[0] == '#') { continue; }

      std::vector<std::string> field;
      std::istringstream stream(line);
      std::string cell;

      while (std::getline(stream, cell, '\t')) {
        field.push_back(cell);
      }

      if (field.size() < 6 || field[0] == "fen") { continue; }

      rows.push_back({field[0], std::stoi(field[1]), std::stoi(field[2])});
    }

    return rows;
  }


  // Mutation: M01_nmp_in_check -- drop `!is_in_check &&` from the null-move
  // condition.
  //
  //   search: pruning and reduction guards
  //    an in-check node makes no null move
  //   REQUIRE( !probe.null_move_made )
  //   values: REQUIRE( false )
  TEST_CASE_FIXTURE(guard_fixture_t, "an in-check node makes no null move")
  {
    // 1.e4 c5 2.Nf3 d6 3.Bb5+. From a tool and not from the board (CLAUDE.md):
    // python-chess reports `is_valid() True`, `is_check() True`,
    // `is_checkmate() False`, 4 legal replies and 24 points of phase, so the
    // only null-move condition this position denies is the one under test.
    const std::string fen =
        "rnbqkbnr/pp2pppp/3p4/1Bp5/4P3/5N2/PPPP1PPP/RNBQK2R b KQkq - 1 3";

    load(fen, 1);

    // The precondition the case is named for, and it is the inverse of the
    // guard: the node is in check, and it has somewhere to go, so the search
    // below is a real one.
    REQUIRE(is_check(&game));

    move_t buffer[MAX_MOVES];
    REQUIRE(legal_moves(&game, buffer) > 0);

    // Beta is the sentinel itself since S114's second verdict. In check
    // `negamax_at` puts `TT_EVAL_NONE` in `static_eval`, under every ordinary
    // beta, so that verdict's entry gate would have refused the pass first and
    // the case would have passed with `!is_in_check` gone; at this beta the
    // gate admitted the sentinel, which `TT_EVAL_NONE >= beta` below asserts.
    // The gate left on the verdict's reading and the drive stayed: an ordinary
    // window, and `!is_in_check` is still the only thing between this node and
    // a pass.
    const int beta = TT_EVAL_NONE;

    // Everything else the block wants, except `!is_in_check` itself. The
    // fixture helper asserts that the node is not in check, which is exactly
    // what this case denies, so the remaining conditions are asserted here.
    REQUIRE_EQ(NULL_DRIVE_DEPTH - 1 -
                   (NULL_MOVE_BASE + (NULL_DRIVE_DEPTH / NULL_MOVE_DIVISOR)),
               1);
    REQUIRE(PREV_MOVE != 0);
    REQUIRE(beta < MATE_MIN_LOCAL);
    REQUIRE(beta > -MATE_MIN_LOCAL);
    REQUIRE(game_phase(&game.board) > 0);
    REQUIRE(TT_EVAL_NONE >= beta);

    // Reverse futility cannot pre-empt the block at ply 1, which is what makes
    // the move loop below evidence about the null move and nothing else.
    REQUIRE(RFP_MIN_PLY > 1);

    negamax_probed(beta - 1, beta, NULL_DRIVE_DEPTH, 1, &game, &state,
                   PREV_MOVE, false);

    require_the_node_reached_its_move_loop();
    REQUIRE(!probe.null_move_made);
  }


  // S222. The other sentinel of the continuation table, and the one only the
  // null-move block can produce: the node it searches after the pass has no
  // previous move, so `negamax_at` hands its null child the literal 0 and not
  // its own `prev_move`. It lives in this suite because the fixture here is
  // what drives one node's null-move block and confirms the pass happened;
  // the ply-0 half of the pair is in "search: move ordering state".
  //
  // What makes the assertion possible is the colour. Under the pass the side
  // to move is White again, the side that played PREV_MOVE, so a cell the null
  // child writes is keyed on a White mover under a White previous move. No
  // ordinary node can write that pair: a node whose previous move is White's
  // has Black to move, always, and the only thing that breaks the alternation
  // is the pass itself. So the whole White half of PREV_MOVE's row has to be
  // zero, and the node's own updates -- Black movers under the same row -- are
  // left out of the scan rather than being confused with the bug.
  //
  // Mutation: H03_null_child_keeps_prev -- the null-move child is handed
  // `prev_move` instead of 0.
  TEST_CASE_FIXTURE(guard_fixture_t,
                    "the node after a null move has no previous move to index")
  {
    // Both sides castled behind an untouched pawn wall: no capture exists for
    // either colour, so the fail-high in the null child can only come from a
    // quiet and the continuation table is the thing that records it. Rooks
    // keep the phase off zero, which the null-move block requires.
    const std::string fen = "r4rk1/pppppppp/8/8/8/8/PPPPPPPP/R4RK1 b - - 4 5";

    load(fen, 1);

    // The node's own static score since S114's second verdict; ORDINARY_BETA's
    // comment has why, and why it stayed.
    const int beta = evaluate(&game.board);
    require_null_move_preconditions(NULL_DRIVE_DEPTH, beta, PREV_MOVE);

    // Precondition: no capture for the side that moves after the pass, so the
    // cutoff there has to be a quiet. A capture cutoff writes no history at
    // all and the case would pass on a mutant.
    move_t captures[MAX_MOVES];
    make_null_move(&game);
    const size_t white_captures =
        generate_captures(game_tables(), &game.board, captures);
    unmake_null_move(&game);
    REQUIRE_EQ(white_captures, 0);

    negamax_probed(beta - 1, beta, NULL_DRIVE_DEPTH, 1, &game, &state,
                   PREV_MOVE, false);

    // Precondition, and the whole reason this case is about the null move: the
    // pass was made. Without it nothing below is evidence.
    REQUIRE(probe.null_move_made);

    size_t white_movers_under_prev = 0;

    for (int piece = W_PAWN; piece <= W_KING; ++piece) {
      for (int to = 0; to < 64; ++to) {
        if (state.cont_hist[MOVE_PIECE(PREV_MOVE)][MOVE_TO(PREV_MOVE)][piece]
                           [to] != 0) {
          white_movers_under_prev++;
        }
      }
    }

    CHECK_EQ(white_movers_under_prev, 0);
  }


  // Mutation: M03_nmp_zugzwang -- `game_phase(&game->board) > 0` becomes
  // `true`.
  //
  //   search: pruning and reduction guards
  //    a node with only kings and pawns makes no null move
  //   REQUIRE( !probe.null_move_made )
  //   values: REQUIRE( false )
  TEST_CASE_FIXTURE(guard_fixture_t,
                    "a node with only kings and pawns makes no null move")
  {
    // python-chess: `is_valid() True`, `is_check() False`, 8 legal moves, and
    // the only piece types on the board are kings and pawns -- phase_value in
    // src/eval_tables.hpp scores both 0, which is the zugzwang case the guard
    // exists for.
    const std::string fen = "6k1/5ppp/8/8/8/8/5PPP/6K1 w - - 0 1";

    load(fen, 1);

    // The inverse of the guard.
    REQUIRE_EQ(game_phase(&game.board), 0);

    move_t buffer[MAX_MOVES];
    REQUIRE(legal_moves(&game, buffer) > 0);

    // The node's own static score since S114's second verdict, whose entry
    // gate took the premise from a drive at ORDINARY_BETA; the comment there
    // has why it stayed.
    const int beta = evaluate(&game.board);

    REQUIRE_EQ(NULL_DRIVE_DEPTH - 1 -
                   (NULL_MOVE_BASE + (NULL_DRIVE_DEPTH / NULL_MOVE_DIVISOR)),
               1);
    REQUIRE(PREV_MOVE != 0);
    REQUIRE(beta < MATE_MIN_LOCAL);
    REQUIRE(beta > -MATE_MIN_LOCAL);
    REQUIRE(!is_check(&game));
    REQUIRE(RFP_MIN_PLY > 1);

    negamax_probed(beta - 1, beta, NULL_DRIVE_DEPTH, 1, &game, &state,
                   PREV_MOVE, false);

    require_the_node_reached_its_move_loop();
    REQUIRE(!probe.null_move_made);
  }


  // Mutation: S191-N01 -- drop `prev_move != 0 &&` from the null-move
  // condition.
  //
  //   search: pruning and reduction guards
  //    a node whose parent already passed makes no null move
  //   REQUIRE( !probe.null_move_made )
  //   values: REQUIRE( false )
  TEST_CASE_FIXTURE(guard_fixture_t,
                    "a node whose parent already passed makes no null move")
  {
    // The Italian after 3...Bc5. python-chess: `is_valid() True`,
    // `is_check() False`, 31 legal moves, 24 points of phase.
    const std::string fen =
        "r1bqkbnr/pppp1ppp/2n5/4p3/2B1P3/5N2/PPPP1PPP/RNBQK2R b KQkq - 4 3";

    load(fen, 1);

    // Zero is what negamax passes its own null child, so this drive is the
    // node one pass below another. Every other condition holds; beta is the
    // node's own static score since S114's second verdict, kept after it.
    const int beta = evaluate(&game.board);
    require_null_move_preconditions(NULL_DRIVE_DEPTH, beta, PREV_MOVE);
    REQUIRE(RFP_MIN_PLY > 1);

    negamax_probed(beta - 1, beta, NULL_DRIVE_DEPTH, 1, &game, &state, 0,
                   false);

    require_the_node_reached_its_move_loop();
    REQUIRE(!probe.null_move_made);
  }


  // Mutation: S191-N02 -- drop `beta < MATE_MIN &&` from the null-move
  // condition.
  //
  //   search: pruning and reduction guards
  //    a node at the positive edge of the mate band makes no null move
  //   REQUIRE( !probe.null_move_made )
  //   values: REQUIRE( false )
  TEST_CASE_FIXTURE(
      guard_fixture_t,
      "a node at the positive edge of the mate band makes no null move")
  {
    const std::string fen =
        "r1bqkbnr/pppp1ppp/2n5/4p3/2B1P3/5N2/PPPP1PPP/RNBQK2R b KQkq - 4 3";

    load(fen, 1);

    // MATE_MIN itself, the first beta the guard excludes: `beta < MATE_MIN` is
    // false here and true one point below. A fail-high against a bound this
    // high is a claim about a mate, and a pass never proves one.
    const int beta = MATE_MIN_LOCAL;

    REQUIRE_EQ(NULL_DRIVE_DEPTH - 1 -
                   (NULL_MOVE_BASE + (NULL_DRIVE_DEPTH / NULL_MOVE_DIVISOR)),
               1);
    REQUIRE(PREV_MOVE != 0);
    REQUIRE(beta > -MATE_MIN_LOCAL);
    REQUIRE(game_phase(&game.board) > 0);
    REQUIRE(!is_check(&game));
    REQUIRE(RFP_MIN_PLY > 1);

    negamax_probed(beta - 1, beta, NULL_DRIVE_DEPTH, 1, &game, &state,
                   PREV_MOVE, false);

    require_the_node_reached_its_move_loop();
    REQUIRE(!probe.null_move_made);
  }


  // Mutation: M02_nmp_mate_band_neg -- drop `beta > -MATE_MIN` from the
  // null-move condition, which is the S165 guard.
  //
  //   search: pruning and reduction guards
  //    no defender node inside the mate band makes a null move
  //   REQUIRE( violations.empty() )
  //   values: REQUIRE( false )
  TEST_CASE_FIXTURE(guard_fixture_t,
                    "no defender node inside the mate band makes a null move")
  {
    const std::vector<defender_row_t> rows = read_defender_set();

    // Golden, DEC-142. Re-derive with
    //   grep -vc '^#' adocs/data/S165_defender_set.tsv
    // which counts the header row as well, or by regenerating the file with
    //   ~/.venv/chess/bin/python adocs/data/S165_nmp_defender_sweep.py generate
    REQUIRE_MESSAGE(rows.size() == 104,
                    ("adocs/data/S165_defender_set.tsv is not the tracked set "
                     "any more: " +
                     std::to_string(rows.size()) + " rows, expected 104"));

    std::string violations;
    size_t scored = 0;

    for (const defender_row_t& row : rows) {
      load(row.fen, row.ply);

      // A mate against the side to move in k is 2k plies away, which is what
      // adocs/data/S165_nmp_defender_sweep.py's docstring states and what the
      // mated_in column counts. `s` is that score seen from this node, and
      // beta one point above it is the bound a search proving the mate would
      // pass down.
      const int s = -(MATE_MAX_LOCAL - row.ply - 2 * row.mated_in);
      const int beta = s + 1;

      REQUIRE_MESSAGE(beta <= -MATE_MIN_LOCAL,
                      (row.fen + ": beta " + std::to_string(beta) +
                       " is not inside the mate band"));
      REQUIRE_MESSAGE(row.ply > 0, (row.fen + ": ply 0 has no null move"));
      REQUIRE_MESSAGE(!is_check(&game),
                      (row.fen + " is in check, so the block stops on the "
                                 "wrong guard"));
      REQUIRE_MESSAGE(game_phase(&game.board) > 0,
                      (row.fen + " has no phase, so the block stops on the "
                                 "wrong guard"));

      negamax_probed(beta - 1, beta, NULL_DRIVE_DEPTH,
                     static_cast<size_t>(row.ply), &game, &state, PREV_MOVE,
                     false);

      scored++;

      if (probe.null_move_made) { violations += row.fen + "\n"; }
    }

    REQUIRE_EQ(scored, rows.size());

    // Zero tolerance. One pass at a node already proved lost is one mate the
    // engine can talk itself out of seeing, which is what S165 measured.
    REQUIRE_MESSAGE(
        violations.empty(),
        ("defender nodes that passed inside the mate band:\n" + violations));
  }


  // Mutations, tools/mutants/S292_null_move_full_search_guard.py:
  //   NF01_nmp_full_search_guard_dropped -- the guard removed, the engine
  //     before S292: both guarded legs are red on every row
  //   NF02_nmp_guard_trusts_a_pruned_bound -- the guard reads a mated bound
  //     whatever the search behind it skipped, which is S289's guard as it
  //     read H0 (DEC-309): the pruned-bound leg is red
  //   NF07_nmp_guard_any_bound -- a lower bound in the band also stops the
  //     pass: the lower-bound leg is red
  //   NF08_nmp_guard_band_dropped -- any upper bound or exact score from a
  //     whole search stops the pass, the band dropped: the out-of-band legs
  //     are red
  //   NF09_nmp_guard_exact_dropped -- an exact score in the band no longer
  //     stops the pass: the mated-exact leg is red
  //
  //   search: pruning and reduction guards
  //    a node a whole search found mated makes no null move
  //   REQUIRE( violations.empty() )
  //   values: REQUIRE( false )
  //
  // S165's guard reads the mate off the window: a beta inside the mated band.
  // This one reads it off the table, where the window says nothing -- the
  // case S289 traced: a reduced search finds the node mated by every move it
  // has and leaves that as an upper bound, late move reduction re-searches the
  // move at full depth with an ordinary window, and the pass made there fails
  // high (tests/test_engine.cpp, "a root mated in two reports the mate even
  // where its node could pass", has the mechanism and the reach).
  //
  // **Only from a search of every move, S292.** A mated upper bound stored by
  // a node at which a shallow-depth rule skipped a move is the best of the
  // moves it searched, not of the moves it has, and S289's guard read those
  // too: 452 of the 456 bounds it fired on over 3000 positions of its own
  // run's games at depth 14, and every root best move it moved there was moved
  // by them (adocs/data/S292_cost.txt). The entry now says which it is
  // (`no_move_skipped`), and the seeds here set it by hand.
  //
  // Seven legs a row, so the guard and not some other condition is what stops
  // the pass: with no entry the pass is made (the premise), and it is made
  // again with the same mated score from a search that skipped a move, held as
  // a lower bound, which says nothing about this node's moves, and as an upper
  // bound or an exact score outside the band, which are estimates a deeper
  // search may overturn. Only the mated upper bound and the mated exact score
  // of a whole search stop it.
  TEST_CASE_FIXTURE(guard_fixture_t,
                    "a node a whole search found mated makes no null move")
  {
    const std::vector<defender_row_t> rows = read_defender_set();

    // Golden, DEC-142, the sibling case's: re-derive with
    //   grep -vc '^#' adocs/data/S165_defender_set.tsv
    // which counts the header row as well.
    REQUIRE_MESSAGE(rows.size() == 104,
                    ("adocs/data/S165_defender_set.tsv is not the tracked set "
                     "any more: " +
                     std::to_string(rows.size()) + " rows, expected 104"));

    // A shallower search's entry: below the drive's depth, so the table does
    // not answer the node and the null-move block is reached.
    static constexpr int ENTRY_DEPTH = 1;
    REQUIRE(ENTRY_DEPTH < NULL_DRIVE_DEPTH);

    enum class seed_t
    {
      NONE,
      MATED_UPPER,
      MATED_EXACT,
      MATED_UPPER_PRUNED,
      MATED_LOWER,
      PLAIN_UPPER,
      PLAIN_EXACT
    };

    std::string violations;
    size_t scored = 0;

    for (const defender_row_t& row : rows) {
      // The mate against the side to move in k, as this node sees it, and
      // as the table holds it: normalize_score() counts a mated score from
      // the root, so the node's ply comes back out of it on the way in.
      const int mated_here = -(MATE_MAX_LOCAL - row.ply - 2 * row.mated_in);
      const int mated_stored = mated_here - row.ply;

      REQUIRE_MESSAGE(mated_here <= -MATE_MIN_LOCAL,
                      (row.fen + ": the proof is not inside the mated band"));

      const auto drive = [&](seed_t seed) -> bool {
        load(row.fen, row.ply);

        // The node's own static score, an ordinary window, as the sibling
        // drives set it since S114's second verdict.
        const int beta = evaluate(&game.board);
        require_null_move_preconditions(NULL_DRIVE_DEPTH, beta, PREV_MOVE);
        REQUIRE(row.ply > 0);

        // `true` is a node that searched every legal move, `false` one at
        // which a shallow-depth rule skipped a move.
        const auto seed_entry = [&](int score, node_type_t type, bool all) {
          tt_store_entry(&tt, &game.board, ENTRY_DEPTH, score, type, 0,
                         TT_EVAL_NONE, all);
        };

        if (seed == seed_t::MATED_UPPER) {
          seed_entry(mated_stored, TT_ALPHA_NODE, true);
        } else if (seed == seed_t::MATED_EXACT) {
          seed_entry(mated_stored, TT_PV_NODE, true);
        } else if (seed == seed_t::MATED_UPPER_PRUNED) {
          seed_entry(mated_stored, TT_ALPHA_NODE, false);
        } else if (seed == seed_t::MATED_LOWER) {
          seed_entry(mated_stored, TT_BETA_NODE, true);
        } else if (seed == seed_t::PLAIN_UPPER) {
          REQUIRE(beta - 1 > -MATE_MIN_LOCAL);
          seed_entry(beta - 1, TT_ALPHA_NODE, true);
        } else if (seed == seed_t::PLAIN_EXACT) {
          REQUIRE(beta - 1 > -MATE_MIN_LOCAL);
          seed_entry(beta - 1, TT_PV_NODE, true);
        }

        negamax_probed(beta - 1, beta, NULL_DRIVE_DEPTH,
                       static_cast<size_t>(row.ply), &game, &state, PREV_MOVE,
                       false);

        // A pass that fails high returns before the move loop; one that was
        // never made has to have come from the block deciding, not from an
        // early exit above it.
        if (!probe.null_move_made) { require_the_node_reached_its_move_loop(); }

        return probe.null_move_made;
      };

      if (!drive(seed_t::NONE)) {
        violations += row.fen + ": no entry, and no pass either\n";
      }
      if (drive(seed_t::MATED_UPPER)) {
        violations += row.fen + ": passed against a mated upper bound\n";
      }
      if (drive(seed_t::MATED_EXACT)) {
        violations += row.fen + ": passed against a mated exact score\n";
      }
      if (!drive(seed_t::MATED_UPPER_PRUNED)) {
        violations += row.fen +
                      ": a mated bound from a search that skipped a move "
                      "stopped the pass\n";
      }
      if (!drive(seed_t::MATED_LOWER)) {
        violations += row.fen + ": a lower bound stopped the pass\n";
      }
      if (!drive(seed_t::PLAIN_UPPER)) {
        violations += row.fen +
                      ": an upper bound outside the band stopped "
                      "the pass\n";
      }
      if (!drive(seed_t::PLAIN_EXACT)) {
        violations += row.fen +
                      ": an exact score outside the band stopped "
                      "the pass\n";
      }

      scored++;
    }

    REQUIRE_EQ(scored, rows.size());
    REQUIRE_MESSAGE(violations.empty(), violations);
  }


  // Mutation: M04_nmp_mate_artifact -- the fail-high returns `null_score`
  // instead of the bound.
  //
  //   search: pruning and reduction guards
  //    a null-move fail-high against a mate returns the bound
  //   REQUIRE( score == 100 )
  //   values: REQUIRE( 48998 == 100 )
  TEST_CASE_FIXTURE(guard_fixture_t,
                    "a null-move fail-high against a mate returns the bound")
  {
    // White mates in one whatever Black replies, so the pass still fails high
    // on a mate score. From a tool (CLAUDE.md): python-chess reports
    // `is_valid() True`, `is_check() False`, and after a null move Black's
    // only legal moves are h6 and h5, each of which is followed by four mates
    // in one -- so the child of the pass reaches a mate at any depth that
    // holds two plies.
    const std::string fen = "k7/2Q4p/K7/8/8/8/8/8 w - - 0 1";

    // Reduction 4 and a child two plies deep: the mating move lands at depth 0
    // on quiescence's in-check-with-no-moves return, which the case "mate is
    // recognised at depth zero" already holds. NULL_DRIVE_DEPTH's child is one
    // ply and cannot see it.
    const int depth = 7;
    const int reduction = NULL_MOVE_BASE + (depth / NULL_MOVE_DIVISOR);

    // Not ORDINARY_BETA, and the reason is a measurement rather than a
    // preference. The mating node sits three plies below this one, which is
    // exactly RFP_MIN_PLY, and it inherits this beta: at 100 reverse futility
    // fires there on a static score a queen up, and 837 came back in place of
    // a mate -- the precondition below read `REQUIRE( 742 >= 48000 )`. So the
    // case drove 40000 until S114's second verdict, whose entry gate refused
    // the pass wherever the node's static score was under beta, and 40000 was.
    //
    // So it drives the node's own static score, `evaluate()` on the wiped
    // table, 835 when this was written: the gate admitted the pass, and the
    // hand-driven precondition below is what says reverse futility at the
    // mating node does not fire at it -- measured, the null search returned
    // 48996 at that beta. Same board, same depth, every assertion the one it
    // was; DEC-233's second repair. The gate left on that verdict's reading
    // and the drive stayed, its premise holding without the gate as well.
    load(fen, 1);
    const int beta = evaluate(&game.board);

    REQUIRE_EQ(depth - 1 - reduction, 2);
    REQUIRE(PREV_MOVE != 0);
    REQUIRE(beta < MATE_MIN_LOCAL);
    REQUIRE(beta > -MATE_MIN_LOCAL);
    REQUIRE(game_phase(&game.board) > 0);
    REQUIRE(!is_check(&game));
    REQUIRE(RFP_MIN_PLY > 1);

    // The precondition, taken from the engine and not assumed: the search the
    // block is about to run really does come back with a mate score. Driven
    // by hand here, so what the case asserts below is what the block does with
    // that score and not whether the score turns up.
    make_null_move(&game);

    const int null_score = -negamax(-beta, -beta + 1, depth - 1 - reduction, 2,
                                    &game, &state, 0, false);

    unmake_null_move(&game);

    REQUIRE(null_score >= MATE_MIN_LOCAL);
    REQUIRE(null_score >= beta);

    // The table now holds the hand-driven subtree; wipe it and start again so
    // the drive below searches rather than reads.
    load(fen, 1);

    const int score = negamax_probed(beta - 1, beta, depth, 1, &game, &state,
                                     PREV_MOVE, false);

    REQUIRE(probe.null_move_made);

    // The bound, not the mate. A mate out of a pass is an artefact of the
    // pass: nobody forced it, and publishing it puts a mate score into a
    // parent's window that no line reaches.
    REQUIRE_EQ(score, beta);
  }


  // Mutation: S191-N03 -- drop `!is_in_check &&` from the reverse-futility
  // condition.
  //
  //   search: pruning and reduction guards
  //    reverse futility does not fire at a node in check
  //   REQUIRE( !probe.rfp_cutoff )
  //   values: REQUIRE( false )
  TEST_CASE_FIXTURE(guard_fixture_t,
                    "reverse futility does not fire at a node in check")
  {
    const std::string fen =
        "rnbqkbnr/pp2pppp/3p4/1Bp5/4P3/5N2/PPPP1PPP/RNBQK2R b KQkq - 1 3";

    const int depth = 3;

    load(fen, RFP_MIN_PLY);

    REQUIRE(is_check(&game));

    // In check there is no static score: negamax puts TT_EVAL_NONE in the slot
    // rather than pricing a position whose king is attacked. That sentinel is
    // what makes the guard removable without effect at an ordinary beta -- the
    // comparison the mutant would then run is
    // `TT_EVAL_NONE - RFP_MARGIN * depth >= beta`, and it is false for every
    // beta above -32957. This beta is below it, which is what gives the case
    // something to kill.
    const int beta = -40000;

    REQUIRE(TT_EVAL_NONE - (RFP_MARGIN * depth) >= beta);

    // The rest of the reverse-futility condition, so the guard under test is
    // the only one that can stop it.
    REQUIRE(static_cast<int>(RFP_MIN_PLY) >= RFP_MIN_PLY);
    REQUIRE(depth <= RFP_MAX_DEPTH);
    REQUIRE(beta < MATE_MIN_LOCAL);
    REQUIRE(beta > -MATE_MIN_LOCAL);

    negamax_probed(beta - 1, beta, depth, static_cast<size_t>(RFP_MIN_PLY),
                   &game, &state, 0, false);

    REQUIRE(!probe.rfp_cutoff);

    // The same fact from the other side: reverse futility returns before the
    // node searches anything, so a node that searched a child did not take it.
    REQUIRE(state.explored_nodes > 1);
  }


  // Mutation: S191-N04 -- drop `!is_pv &&` from the reverse-futility
  // condition.
  //
  //   search: pruning and reduction guards
  //    reverse futility does not fire at a PV node
  //   REQUIRE( !probe.rfp_cutoff )
  //   values: REQUIRE( false )
  TEST_CASE_FIXTURE(guard_fixture_t,
                    "reverse futility does not fire at a PV node")
  {
    const std::string fen =
        "r1bqkbnr/pppp1ppp/2n5/4p3/2B1P3/5N2/PPPP1PPP/RNBQK2R b KQkq - 4 3";

    const int depth = 3;

    load(fen, RFP_MIN_PLY);

    REQUIRE(!is_check(&game));

    // The table was just wiped, so negamax has no stored evaluation to reuse
    // and its static_eval is this call. Beta is set to the exact value that
    // makes `static_eval - margin >= beta` true by equality, so the only thing
    // between this node and a cutoff is the PV guard.
    const int beta = evaluate(&game.board) - (RFP_MARGIN * depth);

    REQUIRE(depth <= RFP_MAX_DEPTH);
    REQUIRE(beta < MATE_MIN_LOCAL);
    REQUIRE(beta > -MATE_MIN_LOCAL);

    negamax_probed(beta - 1, beta, depth, static_cast<size_t>(RFP_MIN_PLY),
                   &game, &state, 0, true);

    REQUIRE(!probe.rfp_cutoff);
    REQUIRE(state.explored_nodes > 1);
  }


  // Mutation: S191-N05 -- drop `depth <= RFP_MAX_DEPTH &&` from the
  // reverse-futility condition.
  //
  //   search: pruning and reduction guards
  //    reverse futility does not fire above its depth bound
  //   REQUIRE( !probe.rfp_cutoff )
  //   values: REQUIRE( false )
  TEST_CASE_FIXTURE(guard_fixture_t,
                    "reverse futility does not fire above its depth bound")
  {
    // Four blocked pawn pairs two files apart, so no pawn can advance and none
    // can capture: python-chess reports `is_valid() True`, `is_check() False`
    // and 5 legal moves, all of them king moves. A position this narrow is
    // what makes a search one ply past the bound affordable.
    const std::string fen = "4k3/8/8/p1p1p1p1/P1P1P1P1/8/8/4K3 w - - 0 1";

    const int depth = RFP_MAX_DEPTH + 1;

    load(fen, RFP_MIN_PLY);

    REQUIRE(!is_check(&game));

    const int beta = evaluate(&game.board) - (RFP_MARGIN * depth);

    REQUIRE(beta < MATE_MIN_LOCAL);
    REQUIRE(beta > -MATE_MIN_LOCAL);

    // The cutoff is decided before the node searches anything, so a budget
    // bounds the cost of the guarded run without touching what is observed.
    // It has to be more than one node, or the limit rather than the guard is
    // what ends the drive.
    state.node_limit = 200000;

    negamax_probed(beta - 1, beta, depth, static_cast<size_t>(RFP_MIN_PLY),
                   &game, &state, 0, false);

    REQUIRE(!probe.rfp_cutoff);
    REQUIRE(state.explored_nodes > 1);
  }


  // Mutation: S191-N06 -- drop `beta > -MATE_MIN` from the reverse-futility
  // condition.
  //
  //   search: pruning and reduction guards
  //    reverse futility does not fire inside the mate band
  //   REQUIRE( !probe.rfp_cutoff )
  //   values: REQUIRE( false )
  TEST_CASE_FIXTURE(guard_fixture_t,
                    "reverse futility does not fire inside the mate band")
  {
    const std::string fen =
        "r1bqkbnr/pppp1ppp/2n5/4p3/2B1P3/5N2/PPPP1PPP/RNBQK2R b KQkq - 4 3";

    const int depth = 3;

    load(fen, RFP_MIN_PLY);

    REQUIRE(!is_check(&game));

    // -MATE_MIN itself, the first beta the guard excludes. Only the negative
    // edge is constructible: the positive one needs a static score near 48000,
    // and evaluate_expensive() clamps the whole king-safety correction to
    // LAZY_EVAL_MARGIN, which is why src/search_params.hpp records that half of
    // the guard as one S145 measured inert.
    const int beta = -MATE_MIN_LOCAL;

    REQUIRE(evaluate(&game.board) - (RFP_MARGIN * depth) >= beta);
    REQUIRE(depth <= RFP_MAX_DEPTH);
    REQUIRE(beta < MATE_MIN_LOCAL);

    negamax_probed(beta - 1, beta, depth, static_cast<size_t>(RFP_MIN_PLY),
                   &game, &state, 0, false);

    REQUIRE(!probe.rfp_cutoff);
    REQUIRE(state.explored_nodes > 1);
  }


  // Mutations, tools/mutants/S293_reverse_futility_whole_search_guard.py:
  //   RW01_rfp_whole_search_guard_dropped -- the guard removed, the engine
  //     before S293: both guarded legs are red on every row
  //   RW02_rfp_guard_trusts_a_pruned_bound -- the guard reads a mated bound
  //     whatever the search behind it skipped: the pruned-bound leg is red
  //   RW03_rfp_guard_any_bound -- a lower bound in the band also stops the
  //     rule: the lower-bound leg is red
  //   RW04_rfp_guard_band_dropped -- any upper bound or exact score from a
  //     whole search stops the rule, the band dropped: the out-of-band legs
  //     are red
  //   RW05_rfp_guard_exact_dropped -- an exact score in the band no longer
  //     stops the rule: the mated-exact leg is red
  //
  //   search: pruning and reduction guards
  //    reverse futility does not fire at a node a whole search found mated
  //   REQUIRE( violations.empty() )
  //   values: REQUIRE( false )
  //
  // S292's null-move guard, asked of the null move's static form. Where the
  // node's entry is an upper bound or an exact score inside the mated band
  // from a node that searched every legal move, a shallower search of every
  // one of its moves found the side to move mated, and reverse futility's
  // "the opponent cannot win the margin back" is that search's opposite. S291
  // found it firing there, beta outside the band: 90 returns over S289's four
  // mate sets, moving eight reported scores and two best moves, and none in
  // 11503 ordinary-play positions at depth 10 (adocs/data/S291_reach.txt,
  // S291_census.txt).
  //
  // Seven legs a row, so the guard and not some other condition is what stops
  // the rule. Beta sits at the node's static score less the margin, so the
  // comparison holds by equality: with no entry the rule fires (the premise),
  // and it fires again with the same mated score from a search that skipped a
  // move, held as a lower bound, and as an upper bound or an exact score
  // outside the band. Those two sit at the static score, where S234's estimate
  // leaves the number the margin is subtracted from unmoved: it takes an upper
  // bound only below the static score and never takes an exact score. Only
  // the mated upper bound and the mated exact score of a whole search stop
  // the rule.
  //
  // The rows are S165's defender nodes, every one proved mated; driven at
  // their own ply where it clears RFP_MIN_PLY, and at RFP_MIN_PLY where it does
  // not, since the ply only places the mated score in the table.
  TEST_CASE_FIXTURE(
      guard_fixture_t,
      "reverse futility does not fire at a node a whole search found mated")
  {
    const std::vector<defender_row_t> rows = read_defender_set();

    // Golden, DEC-142, the sibling cases': re-derive with
    //   grep -vc '^#' adocs/data/S165_defender_set.tsv
    // which counts the header row as well.
    REQUIRE_MESSAGE(rows.size() == 104,
                    ("adocs/data/S165_defender_set.tsv is not the tracked set "
                     "any more: " +
                     std::to_string(rows.size()) + " rows, expected 104"));

    // A shallower search's entry: below the drive's depth, so the table does
    // not answer the node and reverse futility's block is reached.
    static constexpr int DRIVE_DEPTH = 3;
    static constexpr int ENTRY_DEPTH = 2;
    REQUIRE(ENTRY_DEPTH < DRIVE_DEPTH);
    REQUIRE(DRIVE_DEPTH <= RFP_MAX_DEPTH);

    enum class seed_t
    {
      NONE,
      MATED_UPPER,
      MATED_EXACT,
      MATED_UPPER_PRUNED,
      MATED_LOWER,
      PLAIN_UPPER,
      PLAIN_EXACT
    };

    std::string violations;
    size_t scored = 0;

    for (const defender_row_t& row : rows) {
      const int ply = (row.ply >= static_cast<int>(RFP_MIN_PLY))
                          ? row.ply
                          : static_cast<int>(RFP_MIN_PLY);

      // As the null-move case places it: the mate against the side to move
      // in k, seen from this node, and stored counted from the root.
      const int mated_here = -(MATE_MAX_LOCAL - ply - 2 * row.mated_in);
      const int mated_stored = mated_here - ply;

      REQUIRE_MESSAGE(mated_here <= -MATE_MIN_LOCAL,
                      (row.fen + ": the proof is not inside the mated band"));

      const auto drive = [&](seed_t seed) -> bool {
        load(row.fen, ply);

        REQUIRE(!is_check(&game));

        // The table was just wiped and the seeds carry no evaluation, so the
        // node's static score is this call, and the margin clears beta by
        // equality.
        const int static_score = evaluate(&game.board);
        const int beta = static_score - (RFP_MARGIN * DRIVE_DEPTH);
        REQUIRE(beta < MATE_MIN_LOCAL);
        REQUIRE(beta > -MATE_MIN_LOCAL);

        // `true` is a node that searched every legal move, `false` one at
        // which a shallow-depth rule skipped a move.
        const auto seed_entry = [&](int score, node_type_t type, bool all) {
          tt_store_entry(&tt, &game.board, ENTRY_DEPTH, score, type, 0,
                         TT_EVAL_NONE, all);
        };

        if (seed == seed_t::MATED_UPPER) {
          seed_entry(mated_stored, TT_ALPHA_NODE, true);
        } else if (seed == seed_t::MATED_EXACT) {
          seed_entry(mated_stored, TT_PV_NODE, true);
        } else if (seed == seed_t::MATED_UPPER_PRUNED) {
          seed_entry(mated_stored, TT_ALPHA_NODE, false);
        } else if (seed == seed_t::MATED_LOWER) {
          seed_entry(mated_stored, TT_BETA_NODE, true);
        } else if (seed == seed_t::PLAIN_UPPER) {
          REQUIRE(static_score > -MATE_MIN_LOCAL);
          seed_entry(static_score, TT_ALPHA_NODE, true);
        } else if (seed == seed_t::PLAIN_EXACT) {
          REQUIRE(static_score > -MATE_MIN_LOCAL);
          seed_entry(static_score, TT_PV_NODE, true);
        }

        negamax_probed(beta - 1, beta, DRIVE_DEPTH, static_cast<size_t>(ply),
                       &game, &state, 0, false);

        // A rule that did not fire has to have been decided, not skipped by
        // an early exit above it: the node then searched its moves.
        if (!probe.rfp_cutoff) { require_the_node_reached_its_move_loop(); }

        return probe.rfp_cutoff;
      };

      if (!drive(seed_t::NONE)) {
        violations += row.fen + ": no entry, and no cut either\n";
      }
      if (drive(seed_t::MATED_UPPER)) {
        violations += row.fen + ": cut against a mated upper bound\n";
      }
      if (drive(seed_t::MATED_EXACT)) {
        violations += row.fen + ": cut against a mated exact score\n";
      }
      if (!drive(seed_t::MATED_UPPER_PRUNED)) {
        violations += row.fen +
                      ": a mated bound from a search that skipped a move "
                      "stopped the cut\n";
      }
      if (!drive(seed_t::MATED_LOWER)) {
        violations += row.fen + ": a lower bound stopped the cut\n";
      }
      if (!drive(seed_t::PLAIN_UPPER)) {
        violations +=
            row.fen + ": an upper bound outside the band stopped the cut\n";
      }
      if (!drive(seed_t::PLAIN_EXACT)) {
        violations +=
            row.fen + ": an exact score outside the band stopped the cut\n";
      }

      scored++;
    }

    REQUIRE_EQ(scored, rows.size());
    REQUIRE_MESSAGE(violations.empty(), violations);
  }


  // WHICH NUMBER REVERSE FUTILITY IS DECIDED ON, S234. The node's estimate --
  // `pruning_eval` in negamax_at, the table's own score where the entry's bound
  // certifies which way that score has moved from the static one -- instead of
  // the static score, at `RfpTtEstimate` 1.
  //
  // Every case below plants an entry and moves the *decision*, which is the
  // only thing that can be observed from outside: the substitution has no probe
  // field of its own and deliberately gets none, because a field would let a
  // case pass by reading the number the site computed rather than the choice
  // the site made with it. So the drive puts beta exactly where the two numbers
  // disagree, and each case asserts which way the site went and, where the site
  // returned, what value it returned.
  //
  // WHAT MUST NOT MOVE, and where a case can see it. The eval field of the
  // entry this node stores and `state.static_evals[ply]`, the improving flag's
  // input, are the whole of the observable set: **no history update in this
  // engine reads a static evaluation at all** -- `history_on_quiet_cutoff` and
  // the continuation update take the move, the depth and the previous move and
  // nothing else -- so the accepts clause about history updates is satisfied by
  // there being no such reader, not by a case. The two that do exist are
  // asserted: the stack slot in every case, and the stored field in the three
  // cases whose node reaches its store. A node that takes the cutoff returns
  // before the store, which is why the field is read where the estimate
  // *suppresses* the cutoff rather than where it causes one.
  struct rfp_plant_t
  {
    int entry_depth;
    ::node_type_t type;

    // As stored. The node de-normalises it by the ply it reads it at, so a
    // case that wants a mate-band score at the node plants that score plus the
    // ply -- the arithmetic is done at the case, as everywhere else in this
    // file, because normalize_score() is internal to src/search.cpp.
    int score;
  };


  struct rfp_estimate_drive_t : guard_fixture_t
  {
    // The position the reverse-futility guard cases above already drive. From
    // a tool and not from the board (CLAUDE.md), python-chess reports
    // `is_valid() True`, `is_check() False`, black to move and 31 legal
    // replies, so nothing but the rules under test decides anything here, and
    // a depth-3 search of it is cheap enough for six drives.
    static const std::string& position()
    {
      static const std::string fen =
          "r1bqkbnr/pppp1ppp/2n5/4p3/2B1P3/5N2/PPPP1PPP/RNBQK2R b KQkq - 4 3";
      return fen;
    }

    // Inside RfpMaxDepth and above the shallowest depth the block admits.
    static constexpr int NODE_DEPTH = 3;

    static int margin() { return RFP_MARGIN * NODE_DEPTH; }

    // What evaluate() says about the drive position, read before the drive so
    // a case can put beta on either side of it. It is the number negamax_at
    // computes for itself: the table is wiped by load() and the plant carries
    // no eval field, so the node has nothing stored to reuse (S103).
    int raw_eval = 0;

    // What the drive's node returned. The bound reverse futility hands back is
    // the estimate less the margin since this step, and the probe cannot see a
    // return value.
    int last_score = 0;

    search_node_probe_t run(const rfp_plant_t& plant, int beta)
    {
      load(position(), RFP_MIN_PLY);

      REQUIRE(!is_check(&game));

      raw_eval = evaluate(&game.board);

      // No move on the entry. A moveless entry is what quiescence writes
      // (S094) and it keeps the plant from injecting an ordering move that
      // would decide something other than the rule under test.
      tt_store_entry(&tt, &game.board, plant.entry_depth, plant.score,
                     plant.type, 0);

      const tt_entry_t* planted = tt_get_entry(&tt, &game.board);

      REQUIRE_MESSAGE(planted != nullptr,
                      "the planted entry is not in the table, so this drive is "
                      "about a node the table has nothing for");
      REQUIRE_EQ(planted->depth, plant.entry_depth);
      REQUIRE_EQ(planted->type, plant.type);
      REQUIRE_EQ(planted->score, plant.score);

      // The entry carries no evaluation, so `static_eval` at the node is a
      // fresh evaluate() and equals `raw_eval` above. Without this the case
      // would be comparing its own number against one the node never had.
      REQUIRE_EQ(planted->eval, TT_EVAL_NONE);

      // The entry orders this node and never answers it: tt_entry_answers
      // wants `entry->depth >= depth`, so a shallower plant cannot cut off
      // whatever its score says, and what the drive observes is the estimate
      // and not the table cutoff.
      REQUIRE(plant.entry_depth < NODE_DEPTH);

      // The rest of the block's conditions, so each case denies or satisfies
      // exactly the one it is named for. `!is_pv`, `ply` and `excluded_move`
      // are properties of the drive below.
      REQUIRE(NODE_DEPTH <= RFP_MAX_DEPTH);
      REQUIRE(beta < MATE_MIN_LOCAL);
      REQUIRE(beta > -MATE_MIN_LOCAL);

      // The switch is at the value the engine ships, so a case that reads a
      // tightened decision is reading the shipped rule. doctest runs a
      // binary's cases in one process and the off-value case below sets this
      // to 0, so an escaped restore fails here rather than silently turning
      // every case after it into a test of the parent.
      REQUIRE_EQ(RFP_TT_ESTIMATE, 1);

      // What search() does at the root, written here because a drive that
      // calls negamax_probed() directly does not go through it: `load_FEN`
      // leaves the history empty, so this is 0 either way and the drive is
      // unchanged by it, but the repetition rule this node searches under is
      // then the engine's.
      state.root_history_size = game.history.size;

      // A ceiling and not a setting. A depth-3 search of this position is a
      // few thousand nodes and nothing here comes near this; it bounds a drive
      // that goes wrong rather than hanging the suite, and the assertion below
      // is what says it never bound.
      state.node_limit = 2000000;

      last_score = negamax_probed(beta - 1, beta, NODE_DEPTH,
                                  static_cast<size_t>(RFP_MIN_PLY), &game,
                                  &state, 0, false);

      REQUIRE_MESSAGE(!state.aborted,
                      "the drive hit its node ceiling, so nothing it recorded "
                      "is evidence about the block");

      return probe;
    }

    // The node's own static evaluation, read back off the search stack. The
    // improving flag compares this slot across plies and must never see a
    // search score in it.
    void require_the_stack_kept_the_raw_static_score() const
    {
      REQUIRE_EQ(state.static_evals[static_cast<size_t>(RFP_MIN_PLY)],
                 raw_eval);
    }

    // And the entry this node wrote on its way out. Only reachable where the
    // node did not return from the reverse-futility block.
    void require_the_store_kept_the_raw_static_score()
    {
      const tt_entry_t* stored = tt_get_entry(&tt, &game.board);

      REQUIRE_MESSAGE(stored != nullptr,
                      "the node stored no entry, so there is nothing here to "
                      "read the evaluation field off");
      REQUIRE_EQ(stored->depth, NODE_DEPTH);
      REQUIRE_EQ(stored->eval, raw_eval);
    }
  };

  // How far the plant sits from the static evaluation: two pawns in the scale
  // evaluate() returns, src/eval_tables.hpp's `piece_value`, where a pawn is
  // 94. All any case below needs of it is that it is **positive** -- each puts
  // beta exactly on one of the two numbers and asks whether the other reaches
  // it, so the margin cancels and the separation is the gap itself. Two pawns
  // rather than one point because a gap has to survive a refit of the tables
  // it is measured against.
  static constexpr int RFP_PLANT_GAP = 188;


  // Mutation: G01_estimate_bound_direction (the bound test inverted), and the
  // control for G02_estimate_switch_inverted.
  //
  //   search: pruning and reduction guards
  //    a lower-bound entry above the static score moves reverse futility
  //   REQUIRE( record.rfp_cutoff )
  //   values: REQUIRE( false )
  TEST_CASE_FIXTURE(
      rfp_estimate_drive_t,
      "a lower-bound entry above the static score moves reverse futility")
  {
    load(position(), RFP_MIN_PLY);

    // The entry's score, chosen against the position's own evaluation: a lower
    // bound two pawns above what standing still is worth. A search of this
    // position came back at or above that, so the margin has a better number
    // to be subtracted from than the static one.
    const int tt_score = evaluate(&game.board) + RFP_PLANT_GAP;
    const int beta = tt_score - margin();

    const search_node_probe_t record =
        run({NODE_DEPTH - 1, TT_BETA_NODE, tt_score}, beta);

    // The preconditions, in the two directions that make this case an
    // experiment rather than an observation: the estimate meets beta exactly,
    // and the static score does not reach it. So the cutoff below is the
    // substitution's and nothing else's.
    REQUIRE_EQ(tt_score, raw_eval + RFP_PLANT_GAP);
    REQUIRE(tt_score - margin() >= beta);
    REQUIRE(raw_eval - margin() < beta);

    REQUIRE(record.rfp_cutoff);

    // The bound handed back is the one the site argued for: the estimate less
    // the margin, and not the static score less the margin, which is the
    // smaller of the two and the claim the entry did not certify.
    REQUIRE_EQ(last_score, tt_score - margin());
    REQUIRE(last_score != raw_eval - margin());

    // The node returned from the block, so it searched nothing.
    REQUIRE_EQ(record.move_count, 0);

    // And what the substitution must not have touched.
    require_the_stack_kept_the_raw_static_score();
  }


  // Mutation: G01_estimate_bound_direction, from the other side, and
  // G04_estimate_stored_as_eval.
  //
  //   search: pruning and reduction guards
  //    an upper-bound entry below the static score moves reverse futility
  //   REQUIRE( !record.rfp_cutoff )
  //   values: REQUIRE( false )
  TEST_CASE_FIXTURE(
      rfp_estimate_drive_t,
      "an upper-bound entry below the static score moves reverse futility")
  {
    load(position(), RFP_MIN_PLY);

    // The mirror of the case above: an upper bound two pawns below the static
    // score, so a search of this position came back at or below that number
    // and the margin must be subtracted from the lower one. Beta is where the
    // *static* score would have cut off, so the estimate is what stops it.
    const int tt_score = evaluate(&game.board) - RFP_PLANT_GAP;
    const int beta = evaluate(&game.board) - margin();

    const search_node_probe_t record =
        run({NODE_DEPTH - 1, TT_ALPHA_NODE, tt_score}, beta);

    REQUIRE_EQ(tt_score, raw_eval - RFP_PLANT_GAP);
    REQUIRE(raw_eval - margin() >= beta);
    REQUIRE(tt_score - margin() < beta);

    // The decision moved the other way: the node that would have cut off on
    // its static score searched instead.
    REQUIRE(!record.rfp_cutoff);
    REQUIRE(record.move_count > 0);

    // This node reached its store, which is where the raw static evaluation
    // has to be -- the entry a later node reads, and what a correction table
    // would learn from (S099's rule). The estimate is a pruning input and
    // never a stored one.
    require_the_stack_kept_the_raw_static_score();
    require_the_store_kept_the_raw_static_score();
  }


  // Mutation: G01_estimate_bound_direction.
  //
  //   search: pruning and reduction guards
  //    a lower-bound entry below the static score changes nothing
  //   REQUIRE( record.rfp_cutoff )
  //   values: REQUIRE( false )
  TEST_CASE_FIXTURE(
      rfp_estimate_drive_t,
      "a lower-bound entry below the static score changes nothing")
  {
    load(position(), RFP_MIN_PLY);

    // A lower bound may raise the input and never lower it: "worth at least
    // this much" says nothing against a static score that is already higher.
    const int tt_score = evaluate(&game.board) - RFP_PLANT_GAP;
    const int beta = evaluate(&game.board) - margin();

    const search_node_probe_t record =
        run({NODE_DEPTH - 1, TT_BETA_NODE, tt_score}, beta);

    // The precondition is the counterfactual: taking this entry would have
    // suppressed a cutoff the static score earns, so the case separates the
    // rule from a rule that takes every entry.
    REQUIRE_EQ(tt_score, raw_eval - RFP_PLANT_GAP);
    REQUIRE(raw_eval - margin() >= beta);
    REQUIRE(tt_score - margin() < beta);

    REQUIRE(record.rfp_cutoff);
    REQUIRE_EQ(last_score, raw_eval - margin());
    REQUIRE_EQ(record.move_count, 0);

    require_the_stack_kept_the_raw_static_score();
  }


  // Mutation: G01_estimate_bound_direction.
  //
  //   search: pruning and reduction guards
  //    an upper-bound entry above the static score changes nothing
  //   REQUIRE( !record.rfp_cutoff )
  //   values: REQUIRE( false )
  TEST_CASE_FIXTURE(rfp_estimate_drive_t,
                    "an upper-bound entry above the static score changes "
                    "nothing")
  {
    load(position(), RFP_MIN_PLY);

    // An upper bound may lower the input and never raise it: "worth at most
    // this much" is no licence to prune against a number above the static one.
    const int tt_score = evaluate(&game.board) + RFP_PLANT_GAP;
    const int beta = tt_score - margin();

    const search_node_probe_t record =
        run({NODE_DEPTH - 1, TT_ALPHA_NODE, tt_score}, beta);

    REQUIRE_EQ(tt_score, raw_eval + RFP_PLANT_GAP);
    REQUIRE(tt_score - margin() >= beta);
    REQUIRE(raw_eval - margin() < beta);

    REQUIRE(!record.rfp_cutoff);
    REQUIRE(record.move_count > 0);

    require_the_stack_kept_the_raw_static_score();
    require_the_store_kept_the_raw_static_score();
  }


  // Mutation: G03_estimate_mate_band_dropped.
  //
  //   search: pruning and reduction guards
  //    a mate score in the entry never becomes the estimate
  //   REQUIRE( !inside.rfp_cutoff )
  //   values: REQUIRE( false )
  TEST_CASE_FIXTURE(rfp_estimate_drive_t,
                    "a mate score in the entry never becomes the estimate")
  {
    // A mate score is a distance and not a value: a margin subtracted from one
    // means nothing, and a decision taken on one prunes against a number in
    // the wrong unit. The band is excluded outright, and it is the one guard
    // here that no bound-direction case can see -- both plants below are lower
    // bounds far above the static score, which is exactly what the direction
    // test admits.
    //
    // Two legs, because the guard has an inside and an edge.

    // LEG 1, well inside the band. The node de-normalises the stored score by
    // the ply it reads it at, so the plant carries that ply and the assertions
    // below are written against what the node reads. Beta is the largest value
    // the block itself admits, one below the band, which is what leaves room
    // for a score this far inside it.
    load(position(), RFP_MIN_PLY);

    const int inside_score = MATE_MIN_LOCAL + 500;
    const int inside_beta = MATE_MIN_LOCAL - 1;

    const search_node_probe_t inside =
        run({NODE_DEPTH - 1, TT_BETA_NODE, inside_score + RFP_MIN_PLY},
            inside_beta);

    // The plant is in the band at the value the node reads, and the value
    // stored is inside the range de_normalize_score() treats as a mate score.
    REQUIRE(inside_score > MATE_MIN_LOCAL);
    REQUIRE(inside_score + RFP_MIN_PLY <= MATE_MAX_LOCAL);

    // The block's own guard on beta is satisfied, so what refuses the plant is
    // the mate-band test on the **entry's** score and not the one on beta.
    REQUIRE(inside_beta < MATE_MIN_LOCAL);

    // And the counterfactual: taken, this score would have cut the node off.
    REQUIRE(inside_score - margin() >= inside_beta);
    REQUIRE(raw_eval - margin() < inside_beta);

    REQUIRE(!inside.rfp_cutoff);
    REQUIRE(inside.move_count > 0);

    require_the_stack_kept_the_raw_static_score();
    require_the_store_kept_the_raw_static_score();

    // LEG 2, the edge. The guard admits `tt_score < MATE_MIN`, so MATE_MIN
    // itself is the first score it excludes and the edge is the value that
    // denies it. No ply term on this plant, and that is not an oversight:
    // de_normalize_score()'s own band starts strictly above MATE_MIN, so this
    // value is stored and read as itself -- which is the same asymmetry the
    // guard has, at the same number.
    load(position(), RFP_MIN_PLY);

    const int edge_beta = MATE_MIN_LOCAL - margin();

    const search_node_probe_t edge =
        run({NODE_DEPTH - 1, TT_BETA_NODE, MATE_MIN_LOCAL}, edge_beta);

    REQUIRE(edge_beta < MATE_MIN_LOCAL);
    REQUIRE(MATE_MIN_LOCAL - margin() >= edge_beta);
    REQUIRE(raw_eval - margin() < edge_beta);

    REQUIRE(!edge.rfp_cutoff);
    REQUIRE(edge.move_count > 0);

    require_the_stack_kept_the_raw_static_score();
    require_the_store_kept_the_raw_static_score();
  }


#ifdef CHESSO_TUNE
  // THE SWITCH'S OWN OFF VALUE, DEC-215, and the only build that can drive it.
  // `RfpTtEstimate` is a compiled constant in the release build, so a case
  // there cannot turn the substitution off; in the tune build it is a variable
  // and `search_param_set` is the setter the tuner uses. Both builds run this
  // file and the gate runs both (DEC-118), so the off value is held by a case
  // in the build that can hold it and by a bench equality in the build that
  // cannot: a release build with the default forced to 0 prints the parent
  // commit's total with all eight `bestmove` replies identical.
  //
  // The restorer is not decoration. doctest runs a binary's cases in one
  // process, so a parameter left at 0 by a failing assertion would switch the
  // rule off for every case after this one; `run()` asserts the shipped value
  // for the same reason, from the other end.
  //
  // Mutation: G02_estimate_switch_inverted -- the site reads the estimate at 0
  // and the static score at 1. Killed in the release build by the first case
  // above, which is why the mutant is written against the switch and not
  // against this case.
  TEST_CASE_FIXTURE(rfp_estimate_drive_t,
                    "the estimate is not read at its off value")
  {
    struct restore_t
    {
      ~restore_t() { search_param_set("RfpTtEstimate", 1); }
    } restore;

    load(position(), RFP_MIN_PLY);

    const int tt_score = evaluate(&game.board) + RFP_PLANT_GAP;
    const int beta = tt_score - margin();
    const rfp_plant_t plant = {NODE_DEPTH - 1, TT_BETA_NODE, tt_score};

    // The control: at the shipped value this exact drive cuts off, so what the
    // drive below denies is the switch and nothing else.
    const search_node_probe_t on = run(plant, beta);

    REQUIRE(on.rfp_cutoff);
    REQUIRE_EQ(last_score, tt_score - margin());

    REQUIRE(search_param_set("RfpTtEstimate", 0));
    REQUIRE_EQ(RFP_TT_ESTIMATE, 0);

    // run() asserts the shipped value, so the off drive is written out here.
    load(position(), RFP_MIN_PLY);
    tt_store_entry(&tt, &game.board, plant.entry_depth, plant.score, plant.type,
                   0);

    state.root_history_size = game.history.size;
    state.node_limit = 2000000;

    negamax_probed(beta - 1, beta, NODE_DEPTH, static_cast<size_t>(RFP_MIN_PLY),
                   &game, &state, 0, false);

    REQUIRE(!state.aborted);

    // The parent's decision: the static score does not clear this beta, so the
    // node searches, and the estimate the entry offers is not consulted.
    REQUIRE(raw_eval - margin() < beta);
    REQUIRE(!probe.rfp_cutoff);
    REQUIRE(probe.move_count > 0);

    REQUIRE_EQ(state.static_evals[static_cast<size_t>(RFP_MIN_PLY)], raw_eval);
  }
#endif


  // RAZORING, S116. The node-level drop to quiescence between reverse futility
  // and the null move: at a non-PV node out of check, at most `RazorDepth`
  // plies from the leaves and at least `RfpMinPly` from the root, outside
  // S097's verification, with alpha outside the mate band, a raw static score
  // `RazorMargin` or more below alpha sends the node to quiescence on its own
  // window, and that score ends the node only if it is itself at or below
  // alpha.
  //
  // Every case drives one node through the probe and reads `razor_tried` --
  // every guard held and quiescence was asked -- or `razor_cutoff`, the
  // verified return. A guard case first establishes everything else the block
  // wants, so the guard it is named for is the only condition between the node
  // and the rule; the shared drive is `fire()`'s, which cuts.
  struct razor_drive_t : guard_fixture_t
  {
    // The reverse-futility drives' position. From a tool and not from the
    // board (CLAUDE.md): python-chess reports `is_valid() True`,
    // `is_check() False`, 31 legal moves and **no capture**, so quiescence
    // here can only stand pat, and with alpha above the static score it fails
    // low. That is what makes the window alone fire the rule: no material
    // has to be out of balance.
    static const std::string& quiet_position()
    {
      static const std::string fen =
          "r1bqkbnr/pppp1ppp/2n5/4p3/2B1P3/5N2/PPPP1PPP/RNBQK2R b KQkq - 4 3";
      return fen;
    }

    // White to move with a queen less and the queen en prise to the e-pawn.
    // python-chess: `is_valid() True`, `is_check() False`, 5 legal moves, one
    // capture, exd5. The static score is the queen down; quiescence takes it
    // back, so the verification lifts the node above an alpha the static score
    // stood far below.
    static const std::string& recovering_position()
    {
      static const std::string fen = "4k3/8/8/3q4/4P3/8/8/4K3 w - - 0 1";
      return fen;
    }

    // The drive depth: the one depth `RazorDepth` admits at its default.
    static constexpr int NODE_DEPTH = 1;

    // The node's own static score, read before the drive. The table is wiped
    // by load() and nothing is planted, so this is the number negamax_at
    // computes for itself (S103).
    int raw_eval = 0;

    // What the drive's node returned. The probe cannot see a return value.
    int last_score = 0;

    // Everything the block tests except the window, which the caller sets.
    // `!is_pv`, the ply, the depth and the exclusion are properties of the
    // drive and asserted at the call.
    void require_razor_preconditions(int alpha)
    {
      REQUIRE(!is_check(&game));
      REQUIRE(alpha < MATE_MIN_LOCAL);
      REQUIRE(alpha > -MATE_MIN_LOCAL);
      REQUIRE(raw_eval + RAZOR_MARGIN <= alpha);
    }

    search_node_probe_t drive(const std::string& fen,
                              int alpha,
                              int depth,
                              int ply,
                              bool is_pv,
                              move_t excluded = 0,
                              int beta_above = 1)
    {
      load(fen, ply);

      raw_eval = is_check(&game) ? TT_EVAL_NONE : evaluate(&game.board);

      // What search() does at the root, as the reverse-futility drives write
      // it: `load_FEN` leaves the history empty either way.
      state.root_history_size = game.history.size;

      // A ceiling and not a setting, as the reverse-futility drives carry.
      state.node_limit = 2000000;

      last_score = negamax_probed(alpha, alpha + beta_above, depth,
                                  static_cast<size_t>(ply), &game, &state, 0,
                                  is_pv, false, excluded);

      REQUIRE_MESSAGE(!state.aborted,
                      "the drive hit its node ceiling, so nothing it recorded "
                      "is evidence about the block");

      return probe;
    }

    // The window every guard case below drives: alpha exactly the static score
    // plus the margin, the first alpha the rule admits.
    int firing_alpha(const std::string& fen)
    {
      load(fen, RFP_MIN_PLY);
      return evaluate(&game.board) + RAZOR_MARGIN;
    }
  };


  // Mutations: RZ09_razor_margin_strict (the boundary moved off the first
  // alpha the rule admits), RZ10_razor_margin_dropped (the margin not
  // added) and RZ11_razor_fail_hard (alpha returned in place of the
  // verification's score).
  //
  //   search: pruning and reduction guards
  //    razoring drops a hopeless node to quiescence and returns its score
  //   REQUIRE( record.razor_cutoff )
  //   values: REQUIRE( false )
  TEST_CASE_FIXTURE(
      razor_drive_t,
      "razoring drops a hopeless node to quiescence and returns its score")
  {
    const int alpha = firing_alpha(quiet_position());

    // At the boundary: the static score plus the margin meets alpha exactly.
    {
      const search_node_probe_t record =
          drive(quiet_position(), alpha, NODE_DEPTH, RFP_MIN_PLY, false);

      require_razor_preconditions(alpha);
      REQUIRE(NODE_DEPTH <= RAZOR_DEPTH);
      REQUIRE_EQ(raw_eval + RAZOR_MARGIN, alpha);

      REQUIRE(record.razor_tried);
      REQUIRE(record.razor_cutoff);

      // Fail soft: the verification's own score, which here is quiescence's
      // stand pat -- no capture exists -- and lies below alpha, so it is not
      // the bound alpha either.
      REQUIRE(record.razor_score <= alpha);
      REQUIRE_EQ(last_score, record.razor_score);
      REQUIRE(last_score < alpha);

      // The node returned from the block, so it searched nothing.
      REQUIRE_EQ(record.move_count, 0);
    }

    // One point lower, alpha sits less than the margin above the static score,
    // so the rule is not asked.
    {
      const search_node_probe_t record =
          drive(quiet_position(), alpha - 1, NODE_DEPTH, RFP_MIN_PLY, false);

      REQUIRE(raw_eval + RAZOR_MARGIN > alpha - 1);
      REQUIRE(!record.razor_tried);
      REQUIRE(record.move_count > 0);
    }
  }


  // Mutation: RZ01_razor_verification_dropped -- the score returned whatever
  // it is, the unverified drop.
  //
  //   search: pruning and reduction guards
  //    razoring falls through where quiescence lifts the node above alpha
  //   REQUIRE( !record.razor_cutoff )
  //   values: REQUIRE( false )
  TEST_CASE_FIXTURE(
      razor_drive_t,
      "razoring falls through where quiescence lifts the node above alpha")
  {
    const int alpha = firing_alpha(recovering_position());

    const search_node_probe_t record =
        drive(recovering_position(), alpha, NODE_DEPTH, RFP_MIN_PLY, false);

    require_razor_preconditions(alpha);

    // The rule was asked, and the answer came back above alpha: the queen the
    // static score counts against the side to move is taken back.
    REQUIRE(record.razor_tried);
    REQUIRE(record.razor_score > alpha);

    // So the node did not end there. It searched its moves.
    REQUIRE(!record.razor_cutoff);
    REQUIRE(record.move_count > 0);
  }


  // THE MATE INSIDE THE RAZORED DEPTH, built the S033 way (DEC-023): the
  // razoring side far behind on material and mating with a quiet move at a
  // node the rule admits. Quiescence cannot see a quiet move, so the
  // verification is blind to the mate; what keeps it is that a capture lifts
  // the verification above alpha, the node falls through, and its own move
  // loop plays the mate. The unverified drop returns the capture's score in
  // its place, and the mate is gone from the node's value.
  //
  // The mate is the node's table move, planted the way an earlier iteration
  // leaves it: that is how a mate reaches a fail-soft value at a zero window,
  // where the first move to clear beta ends the node -- without it the capture
  // is searched first and ends the node on material either way. The entry is
  // a ply shallower than the node, so it orders and never answers.
  //
  // **Which guard's removal reddens it: the verification arm only.** The node
  // meets every other guard, so dropping any of them changes nothing here;
  // each has its own case below.
  //
  // From tools and not from the board: python-chess reports `is_valid()
  // True`, `is_check() False`, 19 legal moves, three captures (gxh5, hxg3,
  // fxg3) and exactly one mate in one, Ra8#, which takes nothing; Stockfish at
  // depth 20 through python-chess reads `#+1`, pv Ra8#
  // (`.tuning/coord/S116/mate_case_stockfish.txt`). White is a queen and two
  // rooks down, and gxh5 takes the queen back.
  //
  // Mutation: RZ01_razor_verification_dropped, observed red here by hand
  // (`.tuning/coord/S116/rz01_mate_case_red.log`).
  //
  //   search: pruning and reduction guards
  //    razoring does not hide a quiet mate the verification lifts
  //   REQUIRE( last_score > MATE_MIN_LOCAL )
  TEST_CASE_FIXTURE(
      razor_drive_t,
      "razoring does not hide a quiet mate the verification lifts")
  {
    const std::string fen = "6k1/5ppp/8/7q/6P1/6rr/5P1P/R4K2 w - - 0 1";

    const int alpha = firing_alpha(fen);

    load(fen, RFP_MIN_PLY);
    raw_eval = evaluate(&game.board);

    // Ra8, through the engine's own generator so its flags are the ones the
    // search sees: a1 to a8, and no capture.
    move_t moves[MAX_MOVES];
    const size_t count = legal_moves(&game, moves);
    move_t mate = 0;

    for (size_t k = 0; k < count; ++k) {
      if (MOVE_FROM(moves[k]) == a1 && MOVE_TO(moves[k]) == a8) {
        mate = moves[k];
      }
    }

    REQUIRE(mate != 0);
    REQUIRE(!MOVE_CAPTURE(mate));

    tt_store_entry(&tt, &game.board, NODE_DEPTH - 1, 0, TT_ALPHA_NODE, mate);

    state.root_history_size = game.history.size;
    state.node_limit = 2000000;

    last_score = negamax_probed(alpha, alpha + 1, NODE_DEPTH,
                                static_cast<size_t>(RFP_MIN_PLY), &game, &state,
                                0, false);

    REQUIRE(!state.aborted);
    require_razor_preconditions(alpha);
    REQUIRE(NODE_DEPTH <= RAZOR_DEPTH);

    // The rule was asked, and quiescence answered with material and not with
    // the mate: above alpha, below the mate band.
    REQUIRE(probe.razor_tried);
    REQUIRE(probe.razor_score > alpha);
    REQUIRE(probe.razor_score < MATE_MIN_LOCAL);

    // The mate, first: what the node returned is the thing the rule must not
    // hide. Then how it got there -- the node searched its moves, the mate
    // first.
    REQUIRE(last_score > MATE_MIN_LOCAL);
    REQUIRE(!probe.razor_cutoff);
    REQUIRE(probe.move_count > 0);
    REQUIRE_EQ(probe.moves[0], mate);
  }


  // Mutation: RZ02_razor_in_check_gate_dropped.
  //
  //   search: pruning and reduction guards
  //    razoring never runs in check
  //   REQUIRE( !record.razor_tried )
  //   values: REQUIRE( false )
  TEST_CASE_FIXTURE(razor_drive_t, "razoring never runs in check")
  {
    // 1.e4 c5 2.Nf3 d6 3.Bb5+, the null-move in-check case's board: from a
    // tool, python-chess reports `is_check() True` and 4 legal replies.
    const std::string fen =
        "rnbqkbnr/pp2pppp/3p4/1Bp5/4P3/5N2/PPPP1PPP/RNBQK2R b KQkq - 1 3";

    // An ordinary alpha. In check the node's static score is the sentinel,
    // `TT_EVAL_NONE`, far under every alpha, so without the guard the margin
    // test admits the node -- which the precondition below asserts rather
    // than assumes, so the case is not vacuous.
    const int alpha = 0;

    const search_node_probe_t record =
        drive(fen, alpha, NODE_DEPTH, RFP_MIN_PLY, false);

    REQUIRE(is_check(&game));
    REQUIRE_EQ(raw_eval, TT_EVAL_NONE);
    REQUIRE(TT_EVAL_NONE + RAZOR_MARGIN <= alpha);
    REQUIRE(alpha < MATE_MIN_LOCAL);
    REQUIRE(alpha > -MATE_MIN_LOCAL);

    REQUIRE(!record.razor_tried);
    REQUIRE(record.move_count > 0);
  }


  // Mutation: RZ03_razor_pv_gate_dropped.
  //
  //   search: pruning and reduction guards
  //    razoring never runs at a PV node
  //   REQUIRE( !record.razor_tried )
  //   values: REQUIRE( false )
  TEST_CASE_FIXTURE(razor_drive_t, "razoring never runs at a PV node")
  {
    const int alpha = firing_alpha(quiet_position());

    // A real PV window, wider than one point, at the firing alpha.
    const search_node_probe_t record =
        drive(quiet_position(), alpha, NODE_DEPTH, RFP_MIN_PLY, true, 0, 100);

    require_razor_preconditions(alpha);
    REQUIRE(!record.razor_tried);
    REQUIRE(record.move_count > 0);
  }


  // Mutation: RZ04_razor_mate_band_gate_dropped (the positive edge).
  //
  //   search: pruning and reduction guards
  //    razoring does not run with alpha in the mate band
  //   REQUIRE( !record.razor_tried )
  //   values: REQUIRE( false )
  //
  // Only the positive edge is constructible: the negative one needs a static
  // score within the margin of -MATE_MIN, and test_evaluation "the static
  // score never reaches the mate band" bounds it by thousands. Its mutant,
  // RZ05, is declared equivalent for that reason.
  TEST_CASE_FIXTURE(razor_drive_t,
                    "razoring does not run with alpha in the mate band")
  {
    // MATE_MIN itself, the first alpha the guard excludes.
    const int alpha = MATE_MIN_LOCAL;

    const search_node_probe_t record =
        drive(quiet_position(), alpha, NODE_DEPTH, RFP_MIN_PLY, false);

    REQUIRE(!is_check(&game));
    REQUIRE(raw_eval + RAZOR_MARGIN <= alpha);
    REQUIRE(alpha > -MATE_MIN_LOCAL);

    REQUIRE(!record.razor_tried);
    REQUIRE(record.move_count > 0);
  }


  // Mutation: RZ06_razor_depth_gate_widened.
  //
  //   search: pruning and reduction guards
  //    razoring does not run above its depth
  //   REQUIRE( !record.razor_tried )
  //   values: REQUIRE( false )
  TEST_CASE_FIXTURE(razor_drive_t, "razoring does not run above its depth")
  {
    const int alpha = firing_alpha(quiet_position());

    // The control: one ply shallower, at the gate, the same window fires.
    const search_node_probe_t at_gate =
        drive(quiet_position(), alpha, RAZOR_DEPTH, RFP_MIN_PLY, false);

    REQUIRE(at_gate.razor_tried);

    const search_node_probe_t above =
        drive(quiet_position(), alpha, RAZOR_DEPTH + 1, RFP_MIN_PLY, false);

    require_razor_preconditions(alpha);
    REQUIRE(!above.razor_tried);
    REQUIRE(above.move_count > 0);
  }


  // Mutation: RZ07_razor_ply_gate_dropped. Also killed by test_engine's
  // "every mate in two is found on time" and by "pruning does not hide a mate
  // against the material leader", the two cases the floor was added for
  // (DEC-248).
  //
  //   search: pruning and reduction guards
  //    razoring does not run near the root
  //   REQUIRE( !record.razor_tried )
  //   values: REQUIRE( false )
  TEST_CASE_FIXTURE(razor_drive_t, "razoring does not run near the root")
  {
    const int alpha = firing_alpha(quiet_position());

    // The control at the floor.
    const search_node_probe_t at_floor =
        drive(quiet_position(), alpha, NODE_DEPTH, RFP_MIN_PLY, false);

    REQUIRE(at_floor.razor_tried);

    // One ply above it. Reverse futility shares the floor and cannot fire on
    // this window -- it wants a score above beta -- so the node reaching its
    // move loop is the floor's decision.
    REQUIRE(RFP_MIN_PLY > 1);

    const search_node_probe_t above =
        drive(quiet_position(), alpha, NODE_DEPTH, RFP_MIN_PLY - 1, false);

    require_razor_preconditions(alpha);
    REQUIRE(!above.razor_tried);
    REQUIRE(above.move_count > 0);
  }


  // Mutation: RZ08_razor_excluded_gate_dropped. Inert at the shipped
  // `SeMinDepth`, where no verification runs at depth 1, and live inside its
  // declared range; the node is driven with a move excluded directly, as
  // "an excluded node makes no null move" is.
  //
  //   search: pruning and reduction guards
  //    razoring does not run while a move is excluded
  //   REQUIRE( !record.razor_tried )
  //   values: REQUIRE( false )
  TEST_CASE_FIXTURE(razor_drive_t,
                    "razoring does not run while a move is excluded")
  {
    const int alpha = firing_alpha(quiet_position());

    move_t buffer[MAX_MOVES];
    REQUIRE(legal_moves(&game, buffer) > 0);
    const move_t excluded = buffer[0];

    const search_node_probe_t record = drive(
        quiet_position(), alpha, NODE_DEPTH, RFP_MIN_PLY, false, excluded);

    require_razor_preconditions(alpha);
    REQUIRE(!record.razor_tried);
    REQUIRE(record.move_count > 0);
  }


#ifdef CHESSO_TUNE
  // THE OFF VALUE, DEC-215: `RazorDepth` 0 and the block is never reached --
  // the leaf test above it takes every node below depth 1. What the release
  // build holds instead is the bench signature: at 0 the tune build prints the
  // parent's total, stream for stream. The restorer keeps a failed assertion
  // from leaving the rule off for every later case in the process.
  //
  // Mutation: none of its own.
  TEST_CASE_FIXTURE(razor_drive_t, "razoring does not run at its off value")
  {
    struct restore_t
    {
      ~restore_t() { search_param_set("RazorDepth", 1); }
    } restore;

    REQUIRE_EQ(RAZOR_DEPTH, 1);

    const int alpha = firing_alpha(quiet_position());
    const search_node_probe_t on =
        drive(quiet_position(), alpha, NODE_DEPTH, RFP_MIN_PLY, false);

    REQUIRE(on.razor_cutoff);

    REQUIRE(search_param_set("RazorDepth", 0));
    REQUIRE_EQ(RAZOR_DEPTH, 0);

    const search_node_probe_t off =
        drive(quiet_position(), alpha, NODE_DEPTH, RFP_MIN_PLY, false);

    REQUIRE(!off.razor_tried);
    REQUIRE(off.move_count > 0);
  }
#endif


  // A window no move can beat without a forced mate. Every legal move then
  // fails low, the node runs its whole move loop, and the reduction each move
  // was searched with is the reduction the guards decided on -- nothing is cut
  // short and nothing is re-searched.
  //
  // **The three reduction cases below drive a PV node since S109**, and the
  // premise above is why. A fail-low window is exactly the window the
  // shallow-depth block's futility rule fires on -- a static score plus a
  // margin that cannot reach an alpha of 5000 is every quiet at this node --
  // so at a non-PV node the loop no longer runs to its end and
  // `move_count == legal_count` read 8 of 48. The block exempts PV nodes
  // outright and late move reduction does not read `is_pv` at all, so the
  // guard each case is about decides exactly what it decided before. The
  // assertions are unchanged; what moved is the node the drive asks them at.
  static constexpr int FAIL_LOW_BETA = 5001;


  // The position the S091 capture cases drive, and the one "a capture is not
  // reduced" moved to. A row of `adocs/data/S018_raw.tsv`, this engine's own
  // self-play corpus: python-chess reports `is_valid() True`,
  // `is_check() False`, 27 legal moves of which 4 are captures and none a
  // promotion, and `Qxg6+` in its list of captures that give check. It is here
  // because its captures are spread through the order rather than bunched at
  // the front -- one loses material and is skipped, one loses material and
  // gives check and is not, and one the exchange evaluation clears sits past
  // the third move where a reduction is possible.
  static const std::string CAPTURE_POS =
      "1B6/4P2k/2qQ2p1/3p1p2/1p6/1P6/P6P/6K1 w - - 0 50";

  // The drive depth for the two reduction cases. The block's own bound is
  // `depth >= 3`, and one ply above it the reduction is clamped to
  // `child_depth - 1`, which is 1.
  static constexpr int LMR_DRIVE_DEPTH = 3;


  // Mutation: M07_lmr_captures -- drop `!is_capture &&` from the reduction
  // condition.
  //
  //   search: pruning and reduction guards
  //    a capture is not reduced
  //   REQUIRE( probe.reduction[k] == 0 )
  //   values: REQUIRE( 1 == 0 )
  TEST_CASE_FIXTURE(guard_fixture_t, "a capture is not reduced")
  {
    // **The position moved at S091 and the reason is the case's own second
    // comment below.** It was the standard perft position 2, whose eight
    // captures the ordering sorts so that every one past the third is a capture
    // the exchange evaluation writes off -- and those are reduced now, by the
    // extra ply, so that node has nothing left for this case to read. This one
    // is a row of `adocs/data/S018_raw.tsv`, the engine's own self-play corpus,
    // found by scanning it for a capture the exchange evaluation clears sitting
    // past the third move at a node the reduction table would reduce.
    // python-chess reports `is_valid() True`, `is_check() False`, 27 legal
    // moves of which 4 are captures and none a promotion.
    const std::string fen = CAPTURE_POS;

    load(fen, 1);

    REQUIRE(!is_check(&game));

    move_t buffer[MAX_MOVES];
    const size_t legal_count = legal_moves(&game, buffer);

    negamax_probed(FAIL_LOW_BETA - 1, FAIL_LOW_BETA, LMR_DRIVE_DEPTH, 1, &game,
                   &state, 0, true);

    // The whole loop ran, so no move was skipped and no cutoff hid one.
    REQUIRE_EQ(static_cast<size_t>(probe.move_count), legal_count);

    // The first capture the ordering put past the reduction block's own
    // `legal_moves_counter > 3`, **and that the exchange evaluation does not
    // write off**. The second clause is S091's and it re-states this case
    // rather than relaxing it: a capture whose SEE is negative is reduced by
    // that step's extra ply, so a case reading a losing capture here would be
    // asserting the absence of a rule that ships. What is under test is
    // unchanged -- late move reduction does not reduce a capture -- and the
    // precondition below is what says so.
    int k = -1;

    for (int i = 3; i < probe.move_count; ++i) {
      if (MOVE_CAPTURE(probe.moves[i]) == 0) { continue; }
      if (!see_ge(&game.board, probe.moves[i], 0)) { continue; }

      k = i;
      break;
    }

    REQUIRE_MESSAGE(k >= 3,
                    "no capture the exchange evaluation clears was ordered "
                    "past the first three moves, so the guard decided "
                    "nothing here");

    // The S091 clause, asserted rather than assumed: this capture is not one
    // the extra ply would reduce, so a reduction of zero below is late move
    // reduction's guard and nothing else.
    REQUIRE(see_ge(&game.board, probe.moves[k], 0));

    // A promotion is refused by its own clause of the same condition, which
    // would make the observation below ambiguous.
    REQUIRE_EQ(MOVE_PROMOTED(probe.moves[k]), TO_NONE);

    // The table would have reduced this move number at this depth. Without
    // this a reduction of zero says nothing: it could be the guard, or it
    // could be a reduction table that returns zero here.
    REQUIRE(search_lmr_reduction_probe(LMR_DRIVE_DEPTH, k + 1) > 0);

    REQUIRE_EQ(probe.reduction[k], 0);
  }


  // Mutation: M08_lmr_checks -- drop `!is_check_move` from the reduction
  // condition.
  //
  //   search: pruning and reduction guards
  //    a quiet move that gives check is not reduced
  //   REQUIRE( probe.reduction[k] == 0 )
  //   values: REQUIRE( 1 == 0 )
  TEST_CASE_FIXTURE(guard_fixture_t,
                    "a quiet move that gives check is not reduced")
  {
    // python-chess: `is_valid() True`, `is_check() False`, 45 legal moves, 4
    // of them captures and none a promotion, and exactly one quiet move that
    // gives check -- Bd7+, which is not mate. Four captures ahead of every
    // quiet is what puts the checking move past the block's own move-number
    // bound.
    const std::string fen =
        "1r2kb1r/pbn1pp1p/1q1p1n1p/1pP3Q1/4P3/P1P2NPB/RP3P1P/1N2K2R w Kk - 6 "
        "17";

    load(fen, 1);

    REQUIRE(!is_check(&game));

    move_t buffer[MAX_MOVES];
    const size_t legal_count = legal_moves(&game, buffer);

    negamax_probed(FAIL_LOW_BETA - 1, FAIL_LOW_BETA, LMR_DRIVE_DEPTH, 1, &game,
                   &state, 0, true);

    REQUIRE_EQ(static_cast<size_t>(probe.move_count), legal_count);

    // Which move gives check comes from the engine's own is_check() after its
    // own make_move(), the way the guard itself decides it -- never from a
    // move list read by eye (CLAUDE.md).
    int k = -1;

    for (int i = 0; i < probe.move_count; ++i) {
      const move_t move = probe.moves[i];

      if (MOVE_CAPTURE(move) != 0) { continue; }
      if (MOVE_PROMOTED(move) != TO_NONE) { continue; }

      REQUIRE(make_move(&game, move));
      const bool gives_check = is_check(&game);
      unmake_move(&game);

      if (gives_check) {
        k = i;
        break;
      }
    }

    REQUIRE_MESSAGE(k >= 0, "no quiet move here gives check");
    REQUIRE_MESSAGE(k >= 3,
                    "the checking move was ordered inside the first "
                    "three, where the move-number bound refuses the "
                    "reduction anyway");

    REQUIRE(search_lmr_reduction_probe(LMR_DRIVE_DEPTH, k + 1) > 0);

    REQUIRE_EQ(probe.reduction[k], 0);
  }


  // Mutation: M09_lmr_no_research -- the re-search is never run.
  //
  //   search: pruning and reduction guards
  //    a reduced move that beats alpha is searched again
  //   REQUIRE( researched > 0 )
  //   values: REQUIRE( 0 > 0 )
  TEST_CASE_FIXTURE(guard_fixture_t,
                    "a reduced move that beats alpha is searched again")
  {
    // A middlegame-into-endgame position from this engine's own self-play,
    // row 234 of adocs/data/S024_census_positions.txt. **It replaced perft
    // position 2 at S109**, and the reason is the case's own second comment
    // below: with the shallow-depth block live in the children, no late quiet
    // at that node comes back from its reduced search worth more than the
    // ordering thought, so `reduced` read 40 and `researched` read 0 at every
    // depth from 4 to 8. This one re-searches at every one of those depths --
    // 3 to 5 of its 26 reduced moves -- and it was found by scanning the 400
    // committed census positions rather than picked. python-chess reports
    // `is_valid() True` and `is_check() False`.
    const std::string fen =
        "6k1/1p1b1pb1/1r1p2p1/3Pp2p/1B1p4/3P1BP1/2P2PKP/1R6 w - - 2 28";

    // Wide enough that a move beating alpha does not also reach beta, so the
    // loop keeps running past the first one that does. A null window would end
    // the node on it instead.
    const int alpha = -30000;
    const int beta = 30000;

    // Deep enough for the reduction table to return more than zero on a late
    // move and for a late move to be worth more than the ordering thought.
    const int depth = 6;

    load(fen, 1);

    REQUIRE(!is_check(&game));

    // Zero as the previous move keeps the null-move block out of the drive,
    // so what the probe records below is the move loop's own arithmetic. A PV
    // node for the reason FAIL_LOW_BETA's comment gives: the shallow-depth
    // block skips the late quiets this case is about at a non-PV node, and
    // `researched` then reads 0 because there is nothing left to re-search.
    negamax_probed(alpha, beta, depth, 1, &game, &state, 0, true);

    size_t reduced = 0;
    size_t researched = 0;

    for (int i = 0; i < probe.move_count; ++i) {
      if (probe.reduction[i] <= 0) { continue; }

      reduced++;

      if (probe.researched[i]) { researched++; }
    }

    // The precondition. With nothing reduced there is no re-search to owe and
    // the assertion below would hold over an empty set.
    REQUIRE_MESSAGE(reduced > 0,
                    "no move at this node was reduced, so the re-search rule "
                    "decided nothing here");

    // This case asserts that the re-search happens at all, which is what M09
    // removes; the depth it runs at is held by the rule's own cases at the end
    // of this suite.
    REQUIRE(researched > 0);
  }


  // --------------------------------------------------------------------
  // S109, the shallow-depth pruning block: late move pruning, futility,
  // history pruning and quiet SEE.
  //
  // Four rules sharing one guard list -- not a PV node, not in check, not
  // ply 0, alpha and beta outside the mate band, never the first legal move --
  // and one exemption that binds three of them, the move that gives check
  // (DEC-180). Every case below establishes the condition that would make its
  // rule fire and then asserts the guard refused it, which is the shape the
  // six cases above take. The probe is what is read: `skip_quiets_set` for the
  // stage late move pruning ends, `pruned_moves` and `pruned_rule` for the
  // three per-move rules.

  // Perft position 2. 48 legal moves, 8 of them captures and none a promotion
  // (python-chess), so it has enough quiets for a count to reach its threshold
  // and enough hanging ones for the exchange evaluation to have something to
  // say.
  static const std::string PRUNE_POS =
      "r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq - 0 1";

  // The drive depth for the block's cases. Deep enough that the reduction
  // table returns more than zero on a late move -- which is what makes the
  // lmr-depth gate a gate -- and shallow enough that a 48-move node is cheap.
  static constexpr int PRUNE_DRIVE_DEPTH = 3;

  // A window no move can beat, so the node runs its whole loop, and an alpha
  // far enough above any static score here that the futility margin cannot
  // reach it: `static + FutBase + FutSlope * lmr_depth <= alpha` holds for
  // every quiet at every lmr depth in range. Asserted per case rather than
  // assumed, against the node's own `evaluate()`.
  static constexpr int FUTILE_ALPHA = 5000;

  // A window wide enough that nothing fails high and nothing fails low, so the
  // loop runs with alpha at the node's own score rather than at a bound the
  // caller invented. What history pruning and quiet SEE are read under.
  static constexpr int WIDE_ALPHA = -30000;
  static constexpr int WIDE_BETA = 30000;

  // Was this move skipped by one of the three per-move rules, and by which?
  static int rule_that_pruned(const search_node_probe_t& probe, move_t move)
  {
    for (int i = 0; i < probe.pruned_count; ++i) {
      if (probe.pruned_moves[i] == move) { return probe.pruned_rule[i]; }
    }

    return PRUNE_NONE;
  }


  static bool probe_searched(const search_node_probe_t& probe, move_t move)
  {
    for (int i = 0; i < probe.move_count; ++i) {
      if (probe.moves[i] == move) { return true; }
    }

    return false;
  }


  // The quiet move from `from` to `to` at this position, through the engine's
  // own generator. A move is never built by hand here: the flags decide which
  // rules apply to it.
  static move_t quiet_move(game_t * board_game, index_t from, index_t to)
  {
    move_t moves[MAX_MOVES];
    const size_t count = legal_moves(board_game, moves);

    for (size_t i = 0; i < count; ++i) {
      if (MOVE_FROM(moves[i]) != from || MOVE_TO(moves[i]) != to) { continue; }
      if (MOVE_CAPTURE(moves[i]) || MOVE_PROMOTED(moves[i])) { continue; }

      return moves[i];
    }

    return 0;
  }


  // The capture from `from` to `to` at this position, through the engine's own
  // generator, for the reason quiet_move() exists: the flags decide which rules
  // apply to a move and a move built by hand carries the flags the test
  // expected rather than the ones the generator emits. S091.
  static move_t capture_move(game_t * board_game, index_t from, index_t to)
  {
    move_t moves[MAX_MOVES];
    const size_t count = legal_moves(board_game, moves);

    for (size_t i = 0; i < count; ++i) {
      if (MOVE_FROM(moves[i]) != from || MOVE_TO(moves[i]) != to) { continue; }
      if (!MOVE_CAPTURE(moves[i]) || MOVE_PROMOTED(moves[i])) { continue; }

      return moves[i];
    }

    return 0;
  }


  // Where the node searched this move, or -1. The move number the reduction
  // table and the lmr-depth gate are read at is this index plus one.
  static int searched_index(const search_node_probe_t& probe, move_t move)
  {
    for (int i = 0; i < probe.move_count; ++i) {
      if (probe.moves[i] == move) { return i; }
    }

    return -1;
  }


  // How many moves one rule skipped at this node.
  static int skipped_by(const search_node_probe_t& probe, int rule)
  {
    int count = 0;

    for (int i = 0; i < probe.pruned_count; ++i) {
      if (probe.pruned_rule[i] == rule) { count++; }
    }

    return count;
  }


  // src/search.cpp's own lmr_depth, which is not exported: the two reduction
  // probes are, and this is the one line built on them.
  //
  // `node_adjustment` is defaulted to what every call site below drives and
  // each of them says why: an ALL node at ply 1 with an empty table. Four of
  // the five terms are false there -- `cut_node` by the drive, `improving`
  // true because ply 1 has no ancestor two plies up, no capturing table move
  // because there is no entry, and not a PV node -- and **S095's fifth is
  // true, because an empty table is exactly "the entry carries no move"**, so
  // the default is LMR_NO_TT_MOVE and not 0. It was 0 until S095 and that was
  // right until this term existed. A case that drove any other node type here
  // would have to pass its own adjustment; the engine's own gate would
  // otherwise disagree with this line silently, which is what a default of 0
  // would now do at every one of these sites.
  //
  // **The adjustment is given here in plies and scaled into the accumulator's
  // ticks at the call**, which is how the engine's own `lmr_node_adjustment`
  // hands it over. A third argument carried a move's history sum while S236's
  // term was in the tree; the term left at its second verdict and the argument
  // with it (DEC-231).
  static int lmr_depth_of(int depth, int move_number,
                          int node_adjustment = LMR_NO_TT_MOVE)
  {
    const int left = depth - search_lmr_adjusted_reduction_probe(
                                 depth, move_number,
                                 node_adjustment * search_lmr_scale_probe());

    return (left > 0) ? left : 0;
  }


  // Mutation: P06_lmp_improving_halves -- improving divides the count instead
  // of doubling it.
  //
  //   search: pruning and reduction guards
  //    the late move pruning count doubles exactly when improving
  //   REQUIRE_EQ( doubled, 2 * flat )
  //   values: REQUIRE_EQ( 366, 1466 )
  TEST_CASE("the late move pruning count doubles exactly when improving")
  {
    for (int lmr_depth = 0; lmr_depth <= 16; ++lmr_depth) {
      const int flat = search_lmp_threshold_probe(lmr_depth, false);
      const int doubled = search_lmp_threshold_probe(lmr_depth, true);

      // The rule reads the two parameters and nothing else, so a coefficient
      // moved without the threshold moving would be invisible from outside.
      REQUIRE_EQ(flat, LMP_BASE + LMP_DEPTH_COEFF * lmr_depth);

      // The whole of S108's flag in this rule: exactly twice, at every depth.
      REQUIRE_EQ(doubled, 2 * flat);
    }

    // The off value is off. The comparison is `100 * move_number > threshold`
    // and a move list holds at most MAX_MOVES moves, so at LmpBase's declared
    // maximum no move number can clear it -- which is what makes a release
    // rebuild with the rule disabled possible at all (the bisection protocol,
    // S109 section 6).
    int lmp_base_max = -1;

    for (size_t i = 0; i < search_param_count(); ++i) {
      if (std::string(search_param_info(i).name) == "LmpBase") {
        lmp_base_max = search_param_info(i).max_value;
      }
    }

    REQUIRE(lmp_base_max > 0);
    REQUIRE(100 * MAX_MOVES <= lmp_base_max);
  }


  // The positive control for the whole block, and the precondition every
  // exemption case below is measured against: at an ordinary non-PV node the
  // rules do fire. Without this, "nothing was pruned" would be evidence about
  // the guards in a build where the block does nothing at all.
  //
  // Mutation: P07_history_sign -- the history threshold's sign is flipped, so
  // the rule prunes the quiets with the best history instead of the worst.
  // (Killed by the second half, which plants an entry at the bottom of the
  // band and asserts the move it belongs to is skipped for it.)
  //
  //   search: pruning and reduction guards
  //    history pruning skips the quiet the table has written off
  //   REQUIRE_EQ( rule_that_pruned(probe, planted), PRUNE_HISTORY )
  //   values: REQUIRE_EQ( 0, 2 )
  TEST_CASE_FIXTURE(guard_fixture_t,
                    "history pruning skips the quiet the table has written off")
  {
    // Four blocked pawn pairs two files apart and the two kings: python-chess
    // reports `is_valid() True`, `is_check() False` and 5 legal moves, all of
    // them king moves. Five is what this case needs and it is not incidental
    // -- late move pruning ends the quiet stage past its count, and a node
    // with five moves never reaches one, so what the probe records below is
    // this rule and no other. It is also why the case cannot be asked of a
    // busy position: history pruning's targets are the quiets the ordering
    // puts last, which is exactly where the stage has already ended.
    const std::string fen = "4k3/8/8/p1p1p1p1/P1P1P1P1/8/8/4K3 w - - 0 1";

    load(fen, 1);

    REQUIRE(!is_check(&game));

    move_t buffer[MAX_MOVES];
    const size_t legal_count = legal_moves(&game, buffer);

    REQUIRE_EQ(legal_count, 5u);

    // A king step onto an empty square nothing attacks -- generation is
    // legal-only, so a king move that exists is a king move to a safe square
    // -- so the exchange evaluation has no reason to skip it and the only rule
    // that can is the one this case plants for. From the generator, never
    // built by hand.
    const move_t planted = quiet_move(&game, e1, e2);

    REQUIRE(planted != 0);
    REQUIRE(see_ge(&game.board, planted, 0));

    // First without the plant, so the second drive's difference is the plant's
    // and not the position's.
    negamax_probed(WIDE_ALPHA, WIDE_BETA, PRUNE_DRIVE_DEPTH, 1, &game, &state,
                   0, false);

    REQUIRE_EQ(static_cast<size_t>(probe.move_count), legal_count);
    REQUIRE_EQ(probe.pruned_count, 0);
    REQUIRE(!probe.skip_quiets_set);

    // Now the same node with one history entry driven to the bottom of the
    // band. Nothing else about the drive changes -- and the entry is at the
    // bottom, so the move also sorts last of the five, which is the move
    // number the threshold below is read at.
    load(fen, 1);
    state.quiet_history[game.board.active_color][e1][e2] =
        static_cast<int16_t>(-QUIET_HISTORY_MAX);

    const int lmr_depth =
        lmr_depth_of(PRUNE_DRIVE_DEPTH, static_cast<int>(legal_count));

    REQUIRE(lmr_depth < HP_MAX_LMRDEPTH);
    REQUIRE(-QUIET_HISTORY_MAX < -HP_COEFF * lmr_depth);

    negamax_probed(WIDE_ALPHA, WIDE_BETA, PRUNE_DRIVE_DEPTH, 1, &game, &state,
                   0, false);

    // The differential is the whole case: the same move, the same window, the
    // same node, skipped only once the table says it has failed before.
    REQUIRE_EQ(rule_that_pruned(probe, planted), PRUNE_HISTORY);
  }


  // S269. Once late move pruning has set its flag, a quiet is skipped unless
  // it gives check whatever futility, history pruning and quiet SEE say, so
  // the three are not asked of it and the probe records late move pruning's
  // own mark. Until S269 it recorded the first of the three that fired.
  //
  // The case above, turned round: the same plant at the bottom of the band,
  // in the busy position, where the stage has already ended by the time the
  // ordering reaches the move. The plant is the precondition that would make
  // the old record appear, since history pruning selects the move at every
  // move number this node can reach it at; and it sorts the move last of the
  // node's moves, so it is reached after the flag if the flag is set at all.
  //
  // Mutation: LQ01_late_quiet_rules_asked -- the three rules are asked of a
  // quiet past the count again. That is S269's parent and it searches the
  // same tree node for node, so the bench signature cannot see it and this
  // case is the only guard.
  //
  //   search: pruning and reduction guards
  //    a quiet past late move pruning's count carries the late move mark
  //   REQUIRE_EQ( rule_that_pruned(probe, planted), PRUNE_LATE_MOVE )
  //   values: REQUIRE_EQ( 2, 4 )
  TEST_CASE_FIXTURE(
      guard_fixture_t,
      "a quiet past late move pruning's count carries the late move mark")
  {
    load(PRUNE_POS, 1);

    REQUIRE(!is_check(&game));

    move_t buffer[MAX_MOVES];
    const size_t legal_count = legal_moves(&game, buffer);

    // A pawn step, from the generator. It gives no check, asked of the engine's
    // own make_move() and is_check(), so the exemption cannot be what decides
    // it.
    const move_t planted = quiet_move(&game, a2, a3);

    REQUIRE(planted != 0);

    REQUIRE(make_move(&game, planted));
    const bool gives_check = is_check(&game);
    unmake_move(&game);

    REQUIRE(!gives_check);

    state.quiet_history[game.board.active_color][a2][a3] =
        static_cast<int16_t>(-QUIET_HISTORY_MAX);

    for (size_t n = 1; n <= legal_count; ++n) {
      const int lmr_depth =
          lmr_depth_of(PRUNE_DRIVE_DEPTH, static_cast<int>(n));

      REQUIRE(lmr_depth < HP_MAX_LMRDEPTH);
      REQUIRE(-QUIET_HISTORY_MAX < -HP_COEFF * lmr_depth);
    }

    negamax_probed(WIDE_ALPHA, WIDE_BETA, PRUNE_DRIVE_DEPTH, 1, &game, &state,
                   0, false);

    // The flag was set, and the move was skipped rather than searched.
    REQUIRE(probe.skip_quiets_set);
    REQUIRE(!probe_searched(probe, planted));

    REQUIRE_EQ(rule_that_pruned(probe, planted), PRUNE_LATE_MOVE);
  }


  // Mutation: P08_see_threshold_sign -- the quiet SEE threshold is passed
  // positive, so the rule asks whether the move *gains* the margin and skips
  // every quiet that does not.
  //
  //   search: pruning and reduction guards
  //    quiet SEE pruning skips the quiets that lose material and no others
  //   REQUIRE_NE( rule_that_pruned(probe, safe), PRUNE_SEE )
  //   values: REQUIRE_NE( 3, 3 )
  TEST_CASE_FIXTURE(
      guard_fixture_t,
      "quiet SEE pruning skips the quiets that lose material and no others")
  {
    load(PRUNE_POS, 1);

    REQUIRE(!is_check(&game));

    // From the engine's own exchange evaluation, which is the thing under
    // test, and not from a reading of the board: a2a3 is safe and d2h6 hangs
    // a bishop on a square only Black defends.
    const move_t safe = quiet_move(&game, a2, a3);
    const move_t hangs = quiet_move(&game, d2, h6);

    REQUIRE(safe != 0);
    REQUIRE(hangs != 0);
    REQUIRE(see_ge(&game.board, safe, 0));
    REQUIRE(!see_ge(&game.board, hangs, 0));

    // Both are ordered to the top of the quiet stage, because otherwise late
    // move pruning ends that stage before either is reached -- 8 captures and
    // 6 quiets at this node, against a count of 14. The plant moves where the
    // two sit in the order and nothing else: the exchange evaluation does not
    // read the history table.
    //
    // **Two and one, and they are the band's edge on purpose no longer.** The
    // plant was `QuietHistoryMax` and one below it until S098 made this rule's
    // gate read history as well as its order: the reduced depth every rule of
    // the block is priced at became `clamp(hist_sum / LmrHistDiv, ...)` plies
    // shallower than the table alone, a saturated entry moved this case's
    // *margin* as much as its order, and the case went red on a rule that had
    // not changed. That term measured zero at three scales and left the tree
    // (DEC-213), so the gate reads the raw table again and either plant would
    // work -- but two and one are kept, because they order these two moves
    // exactly as the band's edge did (every other quiet here sits at zero)
    // while being too small for any threshold to notice. The sentence above is
    // then true by construction and not by the current rule set: the plant
    // moves where the two sit and nothing else.
    state.quiet_history[game.board.active_color][d2][h6] =
        static_cast<int16_t>(2);
    state.quiet_history[game.board.active_color][a2][a3] =
        static_cast<int16_t>(1);

    negamax_probed(WIDE_ALPHA, WIDE_BETA, PRUNE_DRIVE_DEPTH, 1, &game, &state,
                   0, false);

    // The rule fires, and on the move that loses material.
    REQUIRE_EQ(rule_that_pruned(probe, hangs), PRUNE_SEE);

    // And not on the one that does not. A move may still be skipped here by
    // futility once alpha has risen -- that is a different rule and a
    // different clause -- so what is asserted is the rule and not the skip.
    REQUIRE_NE(rule_that_pruned(probe, safe), PRUNE_SEE);
  }


  // Mutation: P09_futility_against_beta -- the futility comparison is made
  // against beta instead of alpha, so a node whose window is wide open prunes
  // on a bound no move was measured against.
  //
  // **The second half is what kills it, and only the second half can.** The
  // first drive's window is `FUTILE_ALPHA, FUTILE_ALPHA + 1`, so a comparison
  // against beta is the same comparison one point wider, and the precondition
  // the case asserts -- no margin reaches alpha -- makes the mutated form true
  // as well, so `futile > 0` still holds there. The wide window is the one
  // that separates the two comparisons.
  //
  //   search: pruning and reduction guards
  //    futility pruning skips a quiet that cannot reach alpha
  //   REQUIRE_EQ( futile, 0 )
  //   values: REQUIRE_EQ( 40, 0 )
  TEST_CASE_FIXTURE(guard_fixture_t,
                    "futility pruning skips a quiet that cannot reach alpha")
  {
    load(PRUNE_POS, 1);

    REQUIRE(!is_check(&game));

    // The precondition, against the node's own number: the table was wiped, so
    // negamax's static score is this call, and the margin cannot reach alpha
    // at any lmr depth the rule covers.
    const int static_eval = evaluate(&game.board);

    for (int lmr_depth = 0; lmr_depth < FUT_MAX_LMRDEPTH; ++lmr_depth) {
      REQUIRE(static_eval + FUT_BASE + FUT_SLOPE * lmr_depth <= FUTILE_ALPHA);
    }

    negamax_probed(FUTILE_ALPHA, FUTILE_ALPHA + 1, PRUNE_DRIVE_DEPTH, 1, &game,
                   &state, 0, false);

    int futile = 0;

    for (int i = 0; i < probe.pruned_count; ++i) {
      if (probe.pruned_rule[i] == PRUNE_FUTILITY) { futile++; }
    }

    REQUIRE(futile > 0);

    // And the other half, which is what says the comparison is against alpha
    // and not against the other end of the window: the same node with a window
    // whose beta is far above every margin and whose alpha is far below one.
    // A rule reading beta would skip every quiet here; the rule reading alpha
    // skips none for being futile.
    REQUIRE(static_eval + FUT_BASE > WIDE_ALPHA);
    REQUIRE(static_eval + FUT_BASE + FUT_SLOPE * (FUT_MAX_LMRDEPTH - 1) <=
            WIDE_BETA);

    load(PRUNE_POS, 1);
    negamax_probed(WIDE_ALPHA, WIDE_BETA, PRUNE_DRIVE_DEPTH, 1, &game, &state,
                   0, false);

    futile = 0;

    for (int i = 0; i < probe.pruned_count; ++i) {
      if (probe.pruned_rule[i] == PRUNE_FUTILITY) { futile++; }
    }

    REQUIRE_EQ(futile, 0);
  }


  // Mutations, tools/mutants/S292_null_move_full_search_guard.py:
  //   NF03_tt_store_marks_every_node -- negamax's store says every move was
  //     searched whatever was skipped, which hands S289's guard its pruned
  //     bounds back: the two pruned drives are red
  //   NF05_engine_skip_not_marked -- the skip the engine's own node takes
  //     before make_move no longer marks the entry: the unprobed pruned drive
  //     is red
  //   NF06_probe_skip_not_marked -- the probed node's skip, after make_move,
  //     no longer marks it: the probed pruned drive is red
  //
  //   search: pruning and reduction guards
  //    a node that skips a move says so in its entry
  //   REQUIRE_EQ( entry->no_move_skipped, 0 )
  //   values: REQUIRE_EQ( 1, 0 )
  //
  // The guard above reads `no_move_skipped` off seeds; this is the write those
  // seeds stand for. The node is the block's own futility drive -- a window no
  // quiet's margin reaches, so moves are skipped -- and the same node as a PV
  // node, where no rule fires. Both instantiations, because the skip is taken
  // at two sites: before make_move in the engine's own node since S268, and
  // after it in the probed one. The unprobed drive cannot see its own skips,
  // so it rests on the probed one's, made with the same inputs on the same
  // wiped table, and on the two instantiations deciding alike, which
  // move_gives_check()'s cases hold.
  TEST_CASE_FIXTURE(guard_fixture_t,
                    "a node that skips a move says so in its entry")
  {
    const auto entry_after = [&]() -> const tt_entry_t* {
      const tt_entry_t* entry = tt_get_entry(&tt, &game.board);

      // The node's own store, at the node's own depth, and nothing else's.
      REQUIRE(entry != nullptr);
      REQUIRE_EQ(static_cast<int>(entry->depth), PRUNE_DRIVE_DEPTH);
      return entry;
    };

    move_t buffer[MAX_MOVES];

    // Moves skipped, probed: the precondition is the probe's own count.
    load(PRUNE_POS, 1);
    REQUIRE(!is_check(&game));
    const size_t legal_count = legal_moves(&game, buffer);

    negamax_probed(FUTILE_ALPHA, FUTILE_ALPHA + 1, PRUNE_DRIVE_DEPTH, 1, &game,
                   &state, 0, false);

    REQUIRE(probe.pruned_count > 0);
    REQUIRE_EQ(static_cast<int>(entry_after()->no_move_skipped), 0);

    // The same node in the engine's own instantiation.
    load(PRUNE_POS, 1);
    negamax(FUTILE_ALPHA, FUTILE_ALPHA + 1, PRUNE_DRIVE_DEPTH, 1, &game, &state,
            0, false);

    REQUIRE_EQ(static_cast<int>(entry_after()->no_move_skipped), 0);

    // Every move searched: a PV node, where no rule fires, and the probe says
    // so move by move.
    load(PRUNE_POS, 1);
    negamax_probed(FUTILE_ALPHA, FUTILE_ALPHA + 1, PRUNE_DRIVE_DEPTH, 1, &game,
                   &state, 0, true);

    REQUIRE_EQ(probe.pruned_count, 0);
    REQUIRE_EQ(static_cast<size_t>(probe.move_count), legal_count);
    REQUIRE_EQ(static_cast<int>(entry_after()->no_move_skipped), 1);

    load(PRUNE_POS, 1);
    negamax(FUTILE_ALPHA, FUTILE_ALPHA + 1, PRUNE_DRIVE_DEPTH, 1, &game, &state,
            0, true);

    REQUIRE_EQ(static_cast<int>(entry_after()->no_move_skipped), 1);
  }


  // Mutation: SK01_skipped_mated_fail_soft_kept, in
  // tools/mutants/S296_skipped_mated_fail_low.py -- the engine before S296, a
  // node that skipped a move returning its fail-soft mated best:
  //
  //   search: pruning and reduction guards
  //    a node that skipped moves claims no mate it did not search
  //   CHECK( value > -MATE_MIN_LOCAL )
  //   values: CHECK( -48993 > -48000 )
  //
  // S296, DEC-318. The node S295 traced (adocs/data/S295_trace.txt): ply 5 of
  // S145 mined line 168 after h3f2 h1g1 f2e4 d1d2 e4d2, White to move, a
  // non-PV node at depth 3. In this case's drive, on a wiped table, quiet SEE
  // pruning skips b2b3, g2g3, g2g4, a1b1 and a1f1 and late move pruning g1h1
  // (adocs/data/S296_forms.txt section 6; in the traced search, with its
  // tables, SEE skipped g2g3, g2g4 and a1b1 and late move pruning a1f1, b2b3
  // and a4a5); every move it searches is answered by g7g2 mate, so its
  // fail-soft best is "mated at ply 7". Before S296 it returned
  // that best as its bound and the table carried it to the root as `mate 4`
  // where the position is mate in 5. Since S296 a node that skipped a move and
  // found every searched move mated returns its own alpha.
  //
  // The position is not a chess judgement: python-chess applied the five
  // moves and reports 15 legal moves, g2g3 and g2g4 the only two after which
  // Black has no checkmating reply; Stockfish reads it #-2. The case
  // re-asserts the second fact through the engine's own generator before the
  // drive, so "mated in one" is shown false here and not quoted.
  //
  // GOLDEN (DEC-142): the window, alpha -2108 at depth 3 -- the node's own
  // window and depth in the trace, iteration 7's aspiration search [1608,
  // 2108] at ply 5. Re-derive: adocs/data/S295_trace_patch.py on the tree,
  // `go depth 8` on line 168 (the commands in S295_trace.txt), node 4342 of
  // its log. Margin: 21 below and 203 above. On the wiped table the shipped
  // tree returns the mated best at depth 3 for every alpha from -2129 to
  // -1905 (and again from -1804 to -1761); below -2129 the node fails high at
  // -2129 and elsewhere above it the node is not mated (the sweep, every alpha
  // from -47999 to 0, in adocs/data/S296_forms.txt section 6). Moves on:
  // anything that moves this node's ordering, its pruning or its static
  // score -- re-derive the window, never re-read it from a run.
  //
  // Re-derived at S121's mobility table, both halves. The sweep is now
  // adocs/data/S121_alpha_window.cpp (S296 ran it from a scratch driver; this
  // one reproduces its -2129 to -1905 and -1804 to -1761 on the parent): on
  // the candidate the shape this case REQUIREs holds for every alpha from
  // -2163 to -1932 and from -1838 to -1788, so -2108 stays, 55 below and 176
  // above. The trace (adocs/data/S136_trace_patch.py, S295's patch at S296's
  // loop return, since S295's own no longer applies) visits the node at depth
  // 3 in iteration 7's searches 18 to 21 at alphas -2011, -2086, -2202 and
  // -2381, S296's rule firing at each, so -2108 is S295's window and no
  // longer one this tree's trace shows (adocs/data/S121_goldens.txt).
  //
  // Re-derived at S123's passed pawn family, the screen's ABC fit, both
  // halves. The same sweep (it reproduces S121's -2163 to -1932 and -1838 to
  // -1788 on the parent) reads the shape on the candidate for every alpha
  // from -2153 to -1923 and from -1828 to -1790, so -2108 stays, 45 below and
  // 185 above. The trace, by the same patch, visits the node at depth 3 in
  // iteration 7's searches 20 to 22 at alphas -2039, -2155 and -2334, S296's
  // rule firing at each (adocs/data/S123_goldens.txt).
  //
  // Re-derived at S125's pawn structure family, the screen's 02567 fit, both
  // halves. The same sweep (it reproduces S123's -2153 to -1923 and -1828 to
  // -1790 on the parent) reads the shape on the candidate for every alpha
  // from -2165 to -1935 and from -1840 to -1802, so -2108 stays, 57 below and
  // 173 above. The trace, by the same patch, visits the node at depth 3 at
  // alphas -2013, -2088, -2204 and -2383, S296's rule firing at each
  // (adocs/data/S125_goldens.txt).
  TEST_CASE_FIXTURE(
      guard_fixture_t,
      "a node that skipped moves claims no mate it did not search")
  {
    const std::string fen = "6rk/5rqp/p7/2P1p3/P7/8/1P1n2P1/R5K1 w - - 0 35";
    static constexpr int PLY = 5;
    static constexpr int DEPTH = 3;
    static constexpr int ALPHA = -2108;

    load(fen, PLY);
    REQUIRE(!is_check(&game));

    // The engine's own generator: the replies after which Black has no
    // checkmating move are exactly g2g3 and g2g4, so the node is not mated in
    // one and a bound of "mated at ply 7" is false.
    move_t moves[MAX_MOVES];
    const size_t count = legal_moves(&game, moves);
    REQUIRE_EQ(count, 15);

    const auto uci = [](move_t m) {
      return index_to_str(MOVE_FROM(m)) + index_to_str(MOVE_TO(m));
    };

    std::vector<std::string> escapes;
    for (size_t i = 0; i < count; ++i) {
      REQUIRE(make_move(&game, moves[i]));
      move_t replies[MAX_MOVES];
      const size_t reply_count = legal_moves(&game, replies);
      bool mated = false;

      for (size_t j = 0; j < reply_count && !mated; ++j) {
        REQUIRE(make_move(&game, replies[j]));
        move_t answers[MAX_MOVES];
        mated = is_check(&game) && legal_moves(&game, answers) == 0;
        unmake_move(&game);
      }

      unmake_move(&game);
      if (!mated) { escapes.push_back(uci(moves[i])); }
    }

    REQUIRE(escapes == std::vector<std::string>{"g2g3", "g2g4"});

    // The drive, probed: the node reaches its loop, skips both escapes, and
    // every move it searches is mated -- the shape, before any rule acts.
    load(fen, PLY);
    const int value =
        negamax_probed(ALPHA, ALPHA + 1, DEPTH, PLY, &game, &state, 0, false);

    REQUIRE(!state.aborted);
    REQUIRE(probe.loop_ended);
    REQUIRE(probe.move_count > 0);

    std::vector<std::string> pruned;
    for (int k = 0; k < probe.pruned_count; ++k) {
      pruned.push_back(uci(probe.pruned_moves[k]));
    }

    const auto was_pruned = [&](const std::string& move) {
      return std::find(pruned.begin(), pruned.end(), move) != pruned.end();
    };

    REQUIRE(was_pruned("g2g3"));
    REQUIRE(was_pruned("g2g4"));
    REQUIRE(probe.loop_best <= -MATE_MIN_LOCAL);

    // The property: the node claims no mate, and the bound it gives is its
    // own window's edge, stored as an upper bound that says a move was
    // skipped.
    CHECK(value > -MATE_MIN_LOCAL);
    CHECK(value == ALPHA);

    const tt_entry_t* entry = tt_get_entry(&tt, &game.board);
    REQUIRE(entry != nullptr);
    CHECK(static_cast<int>(entry->type) == static_cast<int>(TT_ALPHA_NODE));
    CHECK(entry->score > -MATE_MIN_LOCAL);
    CHECK(static_cast<int>(entry->no_move_skipped) == 0);

    // The engine's own instantiation decides the same node alike.
    load(fen, PLY);
    CHECK(negamax(ALPHA, ALPHA + 1, DEPTH, PLY, &game, &state, 0, false) ==
          value);
  }


  // Mutation: P0A_prune_mate_band_neg -- `alpha > -MATE_MIN` is dropped from
  // the block's guard. That is the edge a node inside a mate proof actually
  // meets: its alpha is the mate bound its parent passed down, and a rule that
  // skips a quiet there is a rule that can talk the search out of the defence.
  //
  // The whole-loop assertion is what goes red, and it is written first: a move
  // a rule skips is a move the node never searches, so the mutant's one
  // skipped quiet costs the move list its fifth entry before `pruned_count` is
  // read at all.
  //
  //   search: pruning and reduction guards
  //    no quiet is pruned against an alpha inside the mate band
  //   REQUIRE_EQ( static_cast<size_t>(probe.move_count), legal_count )
  //   values: REQUIRE_EQ( 4, 5 )
  TEST_CASE_FIXTURE(guard_fixture_t,
                    "no quiet is pruned against an alpha inside the mate band")
  {
    // The defender node of the mate case in "pruning does not hide a forced
    // mate": the position after Re8, the hanging quiet key. python-chess
    // reports `is_valid() True`, `is_check() False`, 5 legal moves, the side
    // not to move not in check, and -- enumerated rather than argued -- **every
    // one of the five replies is mated in one**. That is what makes the drive
    // below run its whole loop against a mate bound: no move can fail high on a
    // window whose beta is above every mate score.
    const std::string fen = "4R1qk/7p/2p2p1B/7P/4P1Q1/1p4P1/5P2/6K1 b - - 2 43";

    load(fen, 1);

    REQUIRE(!is_check(&game));

    move_t buffer[MAX_MOVES];
    const size_t legal_count = legal_moves(&game, buffer);

    REQUIRE_EQ(legal_count, 5u);

    // -MATE_MIN itself, the first alpha the guard excludes, with beta one point
    // above it -- **inside** the band `pruning_node` admits, so the beta clause
    // is not what stops this drive and the alpha clause is the only thing left.
    const int alpha = -MATE_MIN_LOCAL;
    const int beta = alpha + 1;

    REQUIRE(beta > -MATE_MIN_LOCAL);
    REQUIRE(beta < MATE_MIN_LOCAL);

    // The precondition: a quiet at this node that the exchange evaluation would
    // skip. Qf8 walks the queen onto the square the rook on e8 attacks.
    const move_t hangs = quiet_move(&game, g8, f8);

    REQUIRE(hangs != 0);
    REQUIRE(!see_ge(&game.board, hangs, 0));

    negamax_probed(alpha, beta, PRUNE_DRIVE_DEPTH, 1, &game, &state, 0, false);

    // The whole loop ran: nothing failed high, so every move was a candidate
    // and "nothing was pruned" is a decision rather than an early exit.
    REQUIRE_EQ(static_cast<size_t>(probe.move_count), legal_count);
    REQUIRE_EQ(probe.pruned_count, 0);
  }


  // Mutation: P05_prune_gives_check -- the gives-check exemption is dropped
  // from the three per-move rules.
  //
  //   search: pruning and reduction guards
  //    a quiet move that gives check is not pruned
  //   REQUIRE_EQ( rule_that_pruned(probe, checking), PRUNE_NONE )
  //   values: REQUIRE_EQ( 1, 0 )
  TEST_CASE_FIXTURE(guard_fixture_t,
                    "a quiet move that gives check is not pruned")
  {
    // The position the reduction cases above use, for the same reason: it has
    // exactly one quiet move that gives check, Bd7+, and four captures ahead
    // of every quiet. python-chess reports `is_valid() True`,
    // `is_check() False`, 45 legal moves, 4 captures, no promotions, and
    // `Bd7+` as the one quiet move in its gives-check list.
    const std::string fen =
        "1r2kb1r/pbn1pp1p/1q1p1n1p/1pP3Q1/4P3/P1P2NPB/RP3P1P/1N2K2R w Kk - 6 "
        "17";

    load(fen, 1);

    REQUIRE(!is_check(&game));

    const move_t checking = quiet_move(&game, h3, d7);

    REQUIRE(checking != 0);

    // That it gives check comes from the engine's own is_check() after its own
    // make_move(), the way the exemption itself decides it.
    REQUIRE(make_move(&game, checking));
    const bool gives_check = is_check(&game);
    unmake_move(&game);

    REQUIRE(gives_check);

    // Two of the three rules would otherwise skip it: it hangs a bishop, and
    // at this alpha no quiet's margin reaches the window.
    REQUIRE(!see_ge(&game.board, checking, 0));

    const int static_eval = evaluate(&game.board);

    REQUIRE(static_eval + FUT_BASE <= FUTILE_ALPHA);

    negamax_probed(FUTILE_ALPHA, FUTILE_ALPHA + 1, PRUNE_DRIVE_DEPTH, 1, &game,
                   &state, 0, false);

    // The precondition: other quiets at this node were skipped, so the rules
    // were live and this move's survival is the exemption and not an inert
    // block.
    REQUIRE_MESSAGE(probe.pruned_count > 0,
                    "nothing was skipped at this node, so the exemption "
                    "decided nothing here");

    REQUIRE_EQ(rule_that_pruned(probe, checking), PRUNE_NONE);
    REQUIRE(probe_searched(probe, checking));
  }


  // Mutation: P01_prune_pv -- `!is_pv` is dropped from the block's guard.
  //
  //   search: pruning and reduction guards
  //    no quiet is pruned at a PV node
  //   REQUIRE_EQ( probe.pruned_count, 0 )
  //   values: REQUIRE_EQ( 40, 0 )
  TEST_CASE_FIXTURE(guard_fixture_t, "no quiet is pruned at a PV node")
  {
    load(PRUNE_POS, 1);

    REQUIRE(!is_check(&game));

    move_t buffer[MAX_MOVES];
    const size_t legal_count = legal_moves(&game, buffer);

    // Two drives, one window each, because the two halves of the block are
    // reached by different windows: futility fires when alpha is out of a
    // quiet's reach, and late move pruning counts the moves that were
    // *searched*, so at a futile alpha the count never climbs to its
    // threshold. Both are the precondition -- this position and these windows
    // do prune when the guard admits them.
    negamax_probed(FUTILE_ALPHA, FUTILE_ALPHA + 1, PRUNE_DRIVE_DEPTH, 1, &game,
                   &state, 0, false);

    REQUIRE(probe.pruned_count > 0);

    load(PRUNE_POS, 1);
    negamax_probed(WIDE_ALPHA, WIDE_BETA, PRUNE_DRIVE_DEPTH, 1, &game, &state,
                   0, false);

    REQUIRE(probe.skip_quiets_set);
    REQUIRE(static_cast<size_t>(probe.move_count) < legal_count);

    // And now the same two with nothing changed but the one flag under test.
    load(PRUNE_POS, 1);
    negamax_probed(FUTILE_ALPHA, FUTILE_ALPHA + 1, PRUNE_DRIVE_DEPTH, 1, &game,
                   &state, 0, true);

    REQUIRE_EQ(probe.pruned_count, 0);

    load(PRUNE_POS, 1);
    negamax_probed(WIDE_ALPHA, WIDE_BETA, PRUNE_DRIVE_DEPTH, 1, &game, &state,
                   0, true);

    REQUIRE_EQ(probe.pruned_count, 0);
    REQUIRE(!probe.skip_quiets_set);
    REQUIRE_EQ(static_cast<size_t>(probe.move_count), legal_count);
  }


  // Mutation: P02_prune_in_check -- `!is_in_check` is dropped from the same
  // guard, which lets the futility margin read the TT_EVAL_NONE sentinel an
  // in-check node leaves in the stack.
  //
  // Its own precondition is what goes red: without the guard the node prunes
  // every quiet past the first, so the move list never reaches a second entry
  // and the `REQUIRE_MESSAGE` above `pruned_count` fails first.
  //
  //   search: pruning and reduction guards
  //    no quiet is pruned at a node in check
  //   REQUIRE( probe.move_count > 1 )
  //   values: REQUIRE( 1 >  1 )
  TEST_CASE_FIXTURE(guard_fixture_t, "no quiet is pruned at a node in check")
  {
    // 1.e4 c5 2.Nf3 d6 3.Bb5+, the position the null-move and reverse-futility
    // in-check cases use. python-chess: `is_valid() True`, `is_check() True`,
    // 4 legal replies.
    const std::string fen =
        "rnbqkbnr/pp2pppp/3p4/1Bp5/4P3/5N2/PPPP1PPP/RNBQK2R b KQkq - 1 3";

    load(fen, 1);

    REQUIRE(is_check(&game));

    move_t buffer[MAX_MOVES];
    const size_t legal_count = legal_moves(&game, buffer);

    REQUIRE(legal_count > 1);

    // What makes the guard removable-and-detectable here, the way the
    // reverse-futility in-check case is built: in check the node's static
    // score is the TT_EVAL_NONE sentinel, and a futility margin added to that
    // sentinel is below any ordinary alpha, so a mutant without the guard
    // prunes every quiet past the first.
    REQUIRE(TT_EVAL_NONE + FUT_BASE <= WIDE_ALPHA);

    negamax_probed(WIDE_ALPHA, WIDE_BETA, PRUNE_DRIVE_DEPTH, 1, &game, &state,
                   0, false);

    REQUIRE_MESSAGE(probe.move_count > 1,
                    "the node searched at most one move, so nothing here is "
                    "evidence about a rule that never reaches a second");
    REQUIRE_EQ(probe.pruned_count, 0);
  }


  // Mutation: P03_prune_first_move -- `legal_moves_counter >= 1` is dropped,
  // so a node's only legal move can be skipped and the no-legal-moves return
  // below reports a stalemate that is not there.
  //
  //   search: pruning and reduction guards
  //    a node's only legal move is never pruned
  //   REQUIRE_EQ( probe.move_count, 1 )
  //   values: REQUIRE_EQ( 0, 1 )
  TEST_CASE_FIXTURE(guard_fixture_t, "a node's only legal move is never pruned")
  {
    // Black has exactly one legal move, Kb8: a7 is taken by the white pawn on
    // b6 and b7 by its own pawn. python-chess reports `is_valid() True`,
    // `is_check() False`, 1 legal move, and the rook on h1 -- far from
    // everything Black can reach -- is there so that the node's true score is
    // nowhere near the draw score a false stalemate would return.
    const std::string fen = "k7/1p6/1P6/8/8/8/8/K6R b - - 0 1";

    load(fen, 1);

    REQUIRE(!is_check(&game));

    move_t buffer[MAX_MOVES];

    REQUIRE_EQ(legal_moves(&game, buffer), 1u);

    // The precondition: at this alpha the one move on offer is futile, so the
    // first-move guard is the only thing between it and a skip.
    const int static_eval = evaluate(&game.board);
    const int lmr_depth = lmr_depth_of(PRUNE_DRIVE_DEPTH, 1);

    REQUIRE(lmr_depth < FUT_MAX_LMRDEPTH);
    REQUIRE(static_eval + FUT_BASE + FUT_SLOPE * lmr_depth <= FUTILE_ALPHA);

    const int score =
        negamax_probed(FUTILE_ALPHA, FUTILE_ALPHA + 1, PRUNE_DRIVE_DEPTH, 1,
                       &game, &state, 0, false);

    // The move was searched rather than skipped...
    REQUIRE_EQ(probe.move_count, 1);
    REQUIRE_EQ(probe.pruned_count, 0);

    // ...and the node therefore did not fall through to its no-legal-moves
    // return, which at a node that is not in check is the draw score. Black is
    // a rook down here, so the two are not the same number and the false
    // stalemate is visible rather than argued about.
    REQUIRE(score < DRAW_SCORE_LOCAL);
  }


  // Mutation: P04_prune_mate_band_pos -- `beta < MATE_MIN` is dropped from the
  // block's guard.
  //
  //   search: pruning and reduction guards
  //    no quiet is pruned against a beta inside the mate band
  //   REQUIRE_EQ( probe.pruned_count, 0 )
  //   values: REQUIRE_EQ( 40, 0 )
  TEST_CASE_FIXTURE(guard_fixture_t,
                    "no quiet is pruned against a beta inside the mate band")
  {
    load(PRUNE_POS, 1);

    REQUIRE(!is_check(&game));

    // MATE_MIN itself, the first beta the guard excludes, with alpha one point
    // below it -- inside the band the guard admits, so the alpha clause is not
    // what stops this drive. A window this high fails low on every move, so
    // the node runs its whole loop either way.
    const int beta = MATE_MIN_LOCAL;

    REQUIRE(beta - 1 < MATE_MIN_LOCAL);
    REQUIRE(beta - 1 > -MATE_MIN_LOCAL);

    negamax_probed(beta - 1, beta, PRUNE_DRIVE_DEPTH, 1, &game, &state, 0,
                   false);

    REQUIRE_MESSAGE(probe.move_count > 1,
                    "the node searched at most one move, so the guard decided "
                    "nothing here");
    REQUIRE_EQ(probe.pruned_count, 0);
    REQUIRE(!probe.skip_quiets_set);
  }


  // Breadth, and not a mutant kill: **all ten mutants of
  // `tools/mutants/S109_shallow_pruning.py` leave this case green**, measured
  // one release rebuild each. Every drive below passes `beta = alpha + 1` and
  // this set's alpha runs -48997 to -48991, so beta never climbs above -48990
  // and `pruning_node`'s own `beta > -MATE_MIN` refuses the node before
  // `may_prune`'s alpha clause is read at all. Dropping that clause (P0A) can
  // therefore change nothing here; the single-node case above is what kills
  // it. What this case adds is reach -- 104 defender positions against the
  // whole guard list -- and not a guard of its own.
  TEST_CASE_FIXTURE(guard_fixture_t,
                    "no defender node inside the mate band prunes a quiet")
  {
    const std::vector<defender_row_t> rows = read_defender_set();

    // Golden, DEC-142. Re-derive with
    //   grep -vc '^#' adocs/data/S165_defender_set.tsv
    // which counts the header row as well, or by regenerating the file with
    //   ~/.venv/chess/bin/python adocs/data/S165_nmp_defender_sweep.py generate
    REQUIRE_MESSAGE(rows.size() == 104,
                    ("adocs/data/S165_defender_set.tsv is not the tracked set "
                     "any more: " +
                     std::to_string(rows.size()) + " rows, expected 104"));

    std::string violations;
    size_t with_a_loop = 0;

    for (const defender_row_t& row : rows) {
      load(row.fen, row.ply);

      // The same arithmetic the null-move case above uses: a mate against the
      // side to move in k is 2k plies away, and alpha is that score seen from
      // this node -- the bound a search proving the mate passes down.
      const int alpha = -(MATE_MAX_LOCAL - row.ply - 2 * row.mated_in);

      REQUIRE_MESSAGE(alpha <= -MATE_MIN_LOCAL,
                      (row.fen + ": alpha " + std::to_string(alpha) +
                       " is not inside the mate band"));
      REQUIRE_MESSAGE(!is_check(&game),
                      (row.fen + " is in check, so the block stops on the "
                                 "wrong guard"));

      negamax_probed(alpha, alpha + 1, PRUNE_DRIVE_DEPTH,
                     static_cast<size_t>(row.ply), &game, &state, PREV_MOVE,
                     false);

      if (probe.move_count > 1) { with_a_loop++; }

      if (probe.pruned_count > 0 || probe.skip_quiets_set) {
        violations += row.fen + "\n";
      }
    }

    // The precondition. A set whose every drive returned before its move loop
    // would satisfy the assertion below by never deciding anything.
    REQUIRE(with_a_loop > 0);

    REQUIRE_MESSAGE(
        violations.empty(),
        ("defender nodes that pruned a quiet inside the mate band:\n" +
         violations));
  }


  // --------------------------------------------------------------------
  // S091: capture SEE pruning and the extra reduction.
  //
  // Two rules, one over captures and one over both move classes. The first
  // reads the same node guards as the four above -- `may_prune` -- so the five
  // cases that hold those guards hold it too; what is new here is the rule
  // itself, its depth cap, the gives-check exemption it needs a scan of its own
  // for, and the ply the second rule adds. Mutants:
  // tools/mutants/S091_capture_see.py.

  // The drive depth for the depth-cap case: deep enough that the reduced depth
  // of the fourth move clears the cap the rule ships with. The case asserts
  // that against the engine's own reduction table rather than trusting this
  // number.
  //
  // **12 since S095, where it was 10.** That term adds a ply of reduction at
  // every node whose table entry carries no move, which is every node of a
  // cold-table drive, so the reduced depth at the same drive depth is one
  // shallower and the capture this case needs *past* the cap fell back inside
  // it -- `searched_index` read -1, the move having been skipped. The new
  // value is measured and not stepped until green: driven at 3, 4, 5, 10, 11
  // and 12, `f3f6` is skipped by the rule at every depth up to 11 and searched
  // at 12, where it sits at index 6 with a reduced depth of 8 -- the cap
  // itself, which is what "past the cap" means for a rule reading
  // `lmr_depth < SeeCaptureMaxLmrDepth`. The two assertions below are
  // unchanged and still read that off the engine's own table rather than off
  // this number.
  //
  // **13 since S261, where it was 12.** The lane's vector raised the cap
  // itself, `SeeCaptureMaxLmrDepth` 8 -> 9, and moved the reduction table
  // under it (`LmrBase` 52 -> 113), so at 12 `f3f6` was skipped again and
  // `searched_index` read -1. Measured the same way: driven at 12 it is
  // skipped and at 13 it is searched, at index 6 with a reduced depth of 9 --
  // the new cap itself, the shape the case has always read.
  static constexpr int CAP_DRIVE_DEPTH = 13;

  // The drive depth for the margin case below, and it is its own number for
  // the same reason. That case needs the rule's own bar at the reduced depth
  // to sit **above** the safe capture's exchange value, or a threshold of the
  // wrong sign would clear it too and the case would stop separating C05.
  // `g2h3` is worth between 100 and 150 by the engine's own `see_ge`, the bar
  // is `SeeCaptureCoeff * lmr_depth` = 50 per ply, so the case needs a reduced
  // depth of 3. With S095's ply that is drive depth 5, where it was 3 -- the
  // same reduced depth the case has always read, one ply of reduction later.
  static constexpr int SEE_MARGIN_DRIVE_DEPTH = 5;


  // Mutation: C05_capture_threshold_sign -- the capture margin is passed
  // positive, so the rule asks whether the capture *gains* the margin and skips
  // every capture that does not.
  //
  //   search: pruning and reduction guards
  //    capture SEE pruning skips the captures that lose material and no others
  //   REQUIRE_NE( rule_that_pruned(probe, safe), PRUNE_SEE_CAPTURE )
  //   values: REQUIRE_NE( 5, 5 )
  //
  // It took the first row of "pruning does not hide a forced mate"'s capture
  // table with it until S095's extra ply moved that row's depth; since then
  // rows 1 and 2 of that table separate no S091 mutant and this case is the
  // guard.
  TEST_CASE_FIXTURE(
      guard_fixture_t,
      "capture SEE pruning skips the captures that lose material and no others")
  {
    load(PRUNE_POS, 1);

    REQUIRE(!is_check(&game));

    // From the engine's own exchange evaluation, which is the thing under test,
    // and not from a reading of the board: f3f6 takes a knight the black king's
    // side defends twice over, and g2h3 takes a pawn and keeps one pawn of it.
    // **The pair is chosen for the second number as much as the first**: a
    // capture that clears the margin by a long way clears a threshold of the
    // wrong sign as well, so the safe half of this case is a capture whose
    // exchange value sits between zero and the margin.
    const move_t hangs = capture_move(&game, f3, f6);
    const move_t safe = capture_move(&game, g2, h3);

    REQUIRE(hangs != 0);
    REQUIRE(safe != 0);
    REQUIRE(!see_ge(&game.board, hangs, 0));
    REQUIRE(see_ge(&game.board, safe, 0));

    negamax_probed(WIDE_ALPHA, WIDE_BETA, SEE_MARGIN_DRIVE_DEPTH, 1, &game,
                   &state, 0, false);

    // The rule fires, and on the capture that loses material.
    REQUIRE_EQ(rule_that_pruned(probe, hangs), PRUNE_SEE_CAPTURE);

    // And not on the one that does not. No other rule of the block can reach a
    // capture -- the four S109 rules are quiet-only -- so for a capture "not
    // skipped by this rule" and "searched" are the same statement, and both are
    // asserted.
    REQUIRE_NE(rule_that_pruned(probe, safe), PRUNE_SEE_CAPTURE);
    REQUIRE(probe_searched(probe, safe));

    // What makes the row above a statement about this rule's threshold rather
    // than about an inert rule: the safe capture was a candidate -- past the
    // first legal move, inside the cap -- and the margin is what cleared it. A
    // threshold of the wrong sign is a bar this capture does not clear.
    const int k = searched_index(probe, safe);

    REQUIRE(k >= 1);

    const int lmr_depth = lmr_depth_of(SEE_MARGIN_DRIVE_DEPTH, k + 1);

    REQUIRE(lmr_depth < SEE_CAPT_MAX_LMRDEPTH);
    REQUIRE(see_ge(&game.board, safe, -(SEE_CAPT_COEFF * lmr_depth)));
    REQUIRE(!see_ge(&game.board, safe, SEE_CAPT_COEFF * lmr_depth));

    // The PV exemption, which the capture rule inherits from `pruning_node`
    // along with the other four: the same node and the same window with nothing
    // changed but the flag skips nothing at all.
    load(PRUNE_POS, 1);
    negamax_probed(WIDE_ALPHA, WIDE_BETA, SEE_MARGIN_DRIVE_DEPTH, 1, &game,
                   &state, 0, true);

    REQUIRE_EQ(skipped_by(probe, PRUNE_SEE_CAPTURE), 0);
    REQUIRE(probe_searched(probe, hangs));
  }


  // Mutation: C02_capture_gives_check -- the gives-check exemption stops
  // binding the capture rule, which it reaches through `capture_gives_check`
  // and not through `is_check_move`: that flag is hardcoded false on a capture
  // so the attack scan is not paid on every one of them (S107).
  //
  // The precondition is what goes red, and that is a property of the case
  // rather than an accident -- the same one S109 recorded for P02 and P0A. A
  // move this rule skips is a move the node never searches, so the move's index
  // is read as -1 before the rule it was skipped by is read at all.
  //
  //   search: pruning and reduction guards
  //    a capture that gives check is not pruned
  //   REQUIRE( k >= 1 )
  //   values: REQUIRE( -1 >= 1 )
  //
  // It took the first row of "pruning does not hide a forced mate"'s capture
  // table with it until S095's extra ply moved that row's depth; since then
  // rows 1 and 2 of that table separate no S091 mutant and this case is the
  // guard.
  TEST_CASE_FIXTURE(guard_fixture_t, "a capture that gives check is not pruned")
  {
    load(CAPTURE_POS, 1);

    REQUIRE(!is_check(&game));

    // Qxg6+, the queen taking a pawn the black king defends.
    const move_t checking = capture_move(&game, d6, g6);

    REQUIRE(checking != 0);

    // That it gives check comes from the engine's own is_check() after its own
    // make_move(), the way the exemption itself decides it.
    REQUIRE(make_move(&game, checking));
    const bool gives_check = is_check(&game);
    unmake_move(&game);

    REQUIRE(gives_check);
    REQUIRE(!see_ge(&game.board, checking, 0));

    negamax_probed(WIDE_ALPHA, WIDE_BETA, PRUNE_DRIVE_DEPTH, 1, &game, &state,
                   0, false);

    // The precondition, in three parts. The rule was live at this node -- it
    // skipped another capture; this move was not the first legal one, which is
    // exempt for a different reason; and at the move number it was searched at
    // the margin does not clear it, so the exemption is the only thing between
    // it and a skip.
    REQUIRE(skipped_by(probe, PRUNE_SEE_CAPTURE) > 0);

    const int k = searched_index(probe, checking);

    REQUIRE(k >= 1);

    const int lmr_depth = lmr_depth_of(PRUNE_DRIVE_DEPTH, k + 1);

    REQUIRE(lmr_depth < SEE_CAPT_MAX_LMRDEPTH);
    REQUIRE(!see_ge(&game.board, checking, -(SEE_CAPT_COEFF * lmr_depth)));

    REQUIRE_EQ(rule_that_pruned(probe, checking), PRUNE_NONE);
  }


  // Mutation: C07_capture_first_move -- the capture rule reads `pruning_node`
  // and its own alpha band instead of `may_prune`, so it loses the first-move
  // guard alone. The same clause CPW states as "requires the existence of at
  // least one legal move", and the mate case in "pruning does not hide a forced
  // mate" is what it costs over a whole mating line.
  //
  //   search: pruning and reduction guards
  //    a node whose only legal move is a losing capture is never pruned
  //   REQUIRE_EQ( probe.move_count, 1 )
  //   values: REQUIRE_EQ( 0, 1 )
  TEST_CASE_FIXTURE(guard_fixture_t,
                    "a node whose only legal move is a losing capture is never "
                    "pruned")
  {
    // Constructed for the shape and then verified, never read off the board:
    // python-chess reports `is_valid() True`, `is_check() False` and exactly 1
    // legal move, `Qxa6`, which is a capture -- the black queen is pinned on
    // the a-file and the king has no square. The white queen on a1 defends a6,
    // so the exchange evaluation calls it a loser, and Black is a whole queen
    // down afterwards, which is what makes the false stalemate below visible.
    const std::string fen = "k7/q7/R7/1R6/8/8/8/Q1K5 b - - 0 1";

    load(fen, 1);

    REQUIRE(!is_check(&game));

    move_t buffer[MAX_MOVES];

    REQUIRE_EQ(legal_moves(&game, buffer), 1u);

    const move_t only = capture_move(&game, a7, a6);

    REQUIRE(only != 0);

    // The precondition: at this move number the margin does not clear it, so
    // the first-move guard is the only thing between it and a skip.
    const int lmr_depth = lmr_depth_of(PRUNE_DRIVE_DEPTH, 1);

    REQUIRE(lmr_depth < SEE_CAPT_MAX_LMRDEPTH);
    REQUIRE(!see_ge(&game.board, only, -(SEE_CAPT_COEFF * lmr_depth)));

    const int score = negamax_probed(WIDE_ALPHA, WIDE_BETA, PRUNE_DRIVE_DEPTH,
                                     1, &game, &state, 0, false);

    // The move was searched rather than skipped...
    REQUIRE_EQ(probe.move_count, 1);
    REQUIRE_EQ(probe.pruned_count, 0);

    // ...and the node therefore did not fall through to its no-legal-moves
    // return, which at a node that is not in check is the draw score. Black is
    // a queen and more down here, so the two are not the same number.
    REQUIRE(score < DRAW_SCORE_LOCAL);
  }


  // Mutation: C06_capture_no_cap -- the capture rule loses its depth cap, so it
  // skips at every reduced depth instead of the shallow ones its margin is
  // sized for.
  //
  // Its precondition goes red for the reason the gives-check case's does: the
  // move is skipped, so it has no index to read.
  //
  //   search: pruning and reduction guards
  //    capture SEE pruning stops at its depth cap
  //   REQUIRE( k >= 1 )
  //   values: REQUIRE( -1 >= 1 )
  TEST_CASE_FIXTURE(guard_fixture_t,
                    "capture SEE pruning stops at its depth cap")
  {
    load(PRUNE_POS, 1);

    REQUIRE(!is_check(&game));

    // The queen taking a knight, six hundred points of exchange down. The size
    // is why this case does not take one of the node's cheaper losers: at the
    // reduced depth the cap refuses, the margin alone would still skip a
    // capture this far under water, and that is what makes the second drive
    // below evidence about the cap and not about the margin.
    const move_t hangs = capture_move(&game, f3, f6);

    REQUIRE(hangs != 0);
    REQUIRE(!see_ge(&game.board, hangs, 0));

    // Inside the cap the rule skips it. This is the precondition and not the
    // assertion: without it the drive below would be evidence about a rule that
    // never fires at this node at all.
    negamax_probed(WIDE_ALPHA, WIDE_BETA, PRUNE_DRIVE_DEPTH, 1, &game, &state,
                   0, false);

    REQUIRE_EQ(rule_that_pruned(probe, hangs), PRUNE_SEE_CAPTURE);

    // And past it the same move at the same node is searched. The reduced depth
    // is what moved, and the two lines below are what say so -- read from the
    // engine's own reduction table rather than from a number written here.
    load(PRUNE_POS, 1);
    negamax_probed(WIDE_ALPHA, WIDE_BETA, CAP_DRIVE_DEPTH, 1, &game, &state, 0,
                   false);

    const int k = searched_index(probe, hangs);

    REQUIRE(k >= 1);

    const int lmr_depth = lmr_depth_of(CAP_DRIVE_DEPTH, k + 1);

    REQUIRE(lmr_depth >= SEE_CAPT_MAX_LMRDEPTH);

    // And the margin is not what saved it: at this reduced depth the bar still
    // sits above the capture's exchange value, so the cap is the only thing
    // between the two.
    REQUIRE(!see_ge(&game.board, hangs, -(SEE_CAPT_COEFF * lmr_depth)));

    REQUIRE_EQ(rule_that_pruned(probe, hangs), PRUNE_NONE);
  }


  // S269 stops asking the exchange evaluation of a quiet past late move
  // pruning's count, and the two cases below hold that it stops at the quiets:
  // a capture ordered past the count still meets both of S091's rules.
  //
  // **Read at S286 and unmoved, by construction.** These cases build their own
  // search state, which carries no pawn correction table, and drive no UCI
  // path, so S099's relanded correction cannot reach them.
  // Confirmed: the mutation pass still kills LQ02 and LQ03 by these cases
  // (`adocs/data/S286_mutation_pass.tsv`, `adocs/data/S286_rows.log`).
  // GOLDEN (DEC-142): the position, both drive depths and both captures below,
  // **re-mined at S261** because the lane's vector moved the count twice --
  // `LmpBase` 733 -> 935 puts the flag at move 10, one past the eight captures
  // castling.json's `rnb1qk1r/pp1Pbppp/2p5/8/2B5/8/PPP1NnPP/RNBQK2R w KQ - 2 9`
  // searched ahead of its Bxf7, and `LmpMaxLmrDepth` 8 -> 3 sets the flag only
  // below reduced depth 3, so no depth gave that position the extra-ply shape.
  // Re-derive, in this order, with every input named (DEC-281):
  //
  // clang-format off
  //   python3 adocs/data/S261_mine_late_capture.py fens --out <pool.fen>
  //   python3 adocs/data/S261_mine_late_capture.py walk --fens <pool.fen> --walks 10 --seed 261 --out <walked.fen>
  //   python3 adocs/data/S261_mine_late_capture.py sweep --fens <walked.fen> --lo 3 --hi 9 --out <cells.tsv>
  //   python3 adocs/data/S261_mine_late_capture.py pick --cells <cells.tsv>
  // clang-format on
  //
  // The pool is every FEN the repository carries as data; it gave no cell for
  // either case, so the script walks it at random through the engine's own
  // generator and keeps positions with ten or more captures. 258 LQ02 cells
  // and 9589 LQ03 cells came back over 20405 walked positions, and the pick
  // rule -- one position for both, then the lowest depth -- took this one.
  // Moves legitimately on: a change to late move pruning's count or cap, to
  // the capture rule's margin or cap, to the reduction table, or to the
  // capture order. Margin: exact.
  //
  // python-chess reports `is_valid() True`, `is_check() False`, 39 legal
  // moves, 12 captures, no promotion, and `gives_check() False` for both Rxe4
  // and Rxa4; c3 is White's one attacker of e4, b3 and c3 of a4. What each
  // capture is worth is the engine's own see_ge(), asserted in each case.
  static const std::string LATE_CAPTURE_POS =
      "4k2r/1p3pb1/B6B/2p1pn1p/Pr2PP2/1PN3P1/n1b3N1/R5K1 b - - 0 35";

  // Driven at ply 2 with the slot two plies up planted above any static score,
  // so the node is not improving and late move pruning's count is the
  // undoubled one. At ply 1 the count doubles, and this node does not search
  // enough captures to reach it.
  static constexpr size_t LATE_CAPTURE_PLY = 2;
  static constexpr int NOT_IMPROVING_PLANT = 20000;

  // An ALL node with no table move that is not improving: the adjustment both
  // cases read the reduction table with, in plies. A function, because both
  // terms are settable variables in the tune build (DEC-118).
  static int late_capture_adjustment()
  { return LMR_NO_TT_MOVE + LMR_NOT_IMPROVING; }

  // The drive depths, the lowest the mining script found for each case. 3 for
  // the skip, where nine captures are searched ahead of Rxa4 and the capture
  // margin writes it off. 7 for the extra ply, where Rxe4 is searched past the
  // count at reduced depth 2 -- the deepest the flag leaves a move, one under
  // `LmpMaxLmrDepth` -- and the margin there, `SeeCaptureCoeff` * 2 = 100,
  // clears a capture that loses exactly 100. Both are checked against the
  // engine's own tables in the cases, never trusted from here.
  static constexpr int LATE_CAPTURE_SKIP_DEPTH = 3;
  static constexpr int LATE_CAPTURE_REDUCE_DEPTH = 7;

  // The move number at which late move pruning sets its flag at such a node:
  // the first one past the first legal move whose reduced depth is inside the
  // rule's cap and whose count clears its threshold. src/search.cpp's own test,
  // read through the probes. Every move number up to the one a move is
  // searched at is visited, so a move at this number or later is reached with
  // the flag set.
  static int lmp_flag_move_number(int depth, bool improving,
                                  int node_adjustment)
  {
    for (int move_number = 2; move_number <= MAX_MOVES; ++move_number) {
      const int lmr_depth = lmr_depth_of(depth, move_number, node_adjustment);

      if (lmr_depth < LMP_MAX_LMRDEPTH &&
          100 * move_number >
              search_lmp_threshold_probe(lmr_depth, improving)) {
        return move_number;
      }
    }

    return MAX_MOVES + 1;
  }


  // Load the position at ply 2, not improving, and return the capture from
  // `from` to `to`, checked to be one the exchange evaluation writes off that
  // gives no check.
  static move_t load_late_capture(guard_fixture_t & fixture, index_t from,
                                  index_t to)
  {
    fixture.load(LATE_CAPTURE_POS, static_cast<int>(LATE_CAPTURE_PLY));
    fixture.state.static_evals[LATE_CAPTURE_PLY - 2] = NOT_IMPROVING_PLANT;

    REQUIRE(!is_check(&game));

    const move_t late = capture_move(&game, from, to);

    REQUIRE(late != 0);
    REQUIRE(!see_ge(&game.board, late, 0));

    REQUIRE(make_move(&game, late));
    const bool gives_check = is_check(&game);
    unmake_move(&game);

    REQUIRE(!gives_check);

    return late;
  }


  // Mutation: LQ03_late_skip_reaches_capture_rule -- the capture rule is not
  // asked once late move pruning has set its flag either, so a capture past
  // the count that loses more than the margin is searched.
  //
  //   search: pruning and reduction guards
  //    a capture past late move pruning's count is still skipped by the
  //    capture rule
  //   REQUIRE_EQ( rule_that_pruned(probe, late), PRUNE_SEE_CAPTURE )
  //   values: REQUIRE_EQ( 0, 5 )
  TEST_CASE_FIXTURE(guard_fixture_t,
                    "a capture past late move pruning's count is still skipped "
                    "by the capture rule")
  {
    // Rxa4, which loses 400 by the engine's exchange evaluation.
    const move_t late = load_late_capture(*this, b4, a4);
    const int depth = LATE_CAPTURE_SKIP_DEPTH;

    negamax_probed(WIDE_ALPHA, WIDE_BETA, depth, LATE_CAPTURE_PLY, &game,
                   &state, 0, false);

    REQUIRE(!improving_at(&state, LATE_CAPTURE_PLY, false));
    REQUIRE(probe.skip_quiets_set);

    // The precondition: Rxa4 was reached with the flag set. A pruned move has
    // no index, so its move number is bounded from below by the captures
    // searched ahead of it -- every capture score_move ranks above it is
    // picked before it, and a move searched counts once. That bound is at or
    // past the flag's number.
    const int late_score =
        score_move(&game, &state, late, 0, LATE_CAPTURE_PLY, 0);

    move_t buffer[MAX_MOVES];
    const size_t legal_count = legal_moves(&game, buffer);
    int ahead = 0;

    for (size_t i = 0; i < legal_count; ++i) {
      if (!MOVE_CAPTURE(buffer[i]) || buffer[i] == late) { continue; }

      if (score_move(&game, &state, buffer[i], 0, LATE_CAPTURE_PLY, 0) >
              late_score &&
          probe_searched(probe, buffer[i])) {
        ahead++;
      }
    }

    REQUIRE(ahead + 1 >=
            lmp_flag_move_number(depth, false, late_capture_adjustment()));

    // And the margin writes it off at that bound. The reduced depth only falls
    // as the move number rises and the margin with it, so it does at the
    // move's true number as well.
    const int lmr_depth =
        lmr_depth_of(depth, ahead + 1, late_capture_adjustment());

    REQUIRE(lmr_depth < SEE_CAPT_MAX_LMRDEPTH);
    REQUIRE(!see_ge(&game.board, late, -(SEE_CAPT_COEFF * lmr_depth)));

    REQUIRE_EQ(rule_that_pruned(probe, late), PRUNE_SEE_CAPTURE);
  }


  // Mutation: LQ02_late_skip_reaches_extra_ply -- the exchange test behind the
  // extra ply is skipped for every move past late move pruning's count, so a
  // capture there that loses material is searched without its extra ply.
  //
  //   search: pruning and reduction guards
  //    a capture past late move pruning's count still takes the extra ply
  //   REQUIRE_EQ( probe.reduction[k], SEE_LMR_EXTRA )
  //   values: REQUIRE_EQ( 0, 1 )
  TEST_CASE_FIXTURE(guard_fixture_t,
                    "a capture past late move pruning's count still takes the "
                    "extra ply")
  {
    // Rxe4, which loses exactly 100 by the engine's exchange evaluation: the
    // one size of loss the capture margin can clear past the count, where the
    // reduced depth is at most `LmpMaxLmrDepth` - 1 and the margin at most
    // `SeeCaptureCoeff` times that (DEC-281).
    const move_t late = load_late_capture(*this, b4, e4);

    REQUIRE(see_ge(&game.board, late, -100));
    REQUIRE(!see_ge(&game.board, late, -99));
    const int depth = LATE_CAPTURE_REDUCE_DEPTH;

    negamax_probed(WIDE_ALPHA, WIDE_BETA, depth, LATE_CAPTURE_PLY, &game,
                   &state, 0, false);

    REQUIRE(!improving_at(&state, LATE_CAPTURE_PLY, false));
    REQUIRE(probe.skip_quiets_set);

    // The precondition: searched, at or past the flag's number, past the
    // reduction's own first three moves, and clearing the capture margin at
    // its reduced depth, so the capture rule let it through and the extra ply
    // is the only reduction a capture can take.
    const int k = searched_index(probe, late);

    REQUIRE(k >= 3);
    REQUIRE(k + 1 >=
            lmp_flag_move_number(depth, false, late_capture_adjustment()));

    const int lmr_depth = lmr_depth_of(depth, k + 1, late_capture_adjustment());

    REQUIRE(lmr_depth < SEE_CAPT_MAX_LMRDEPTH);
    REQUIRE_EQ(lmr_depth, 2);
    REQUIRE(lmr_depth < LMP_MAX_LMRDEPTH);
    REQUIRE(see_ge(&game.board, late, -(SEE_CAPT_COEFF * lmr_depth)));
    REQUIRE_EQ(rule_that_pruned(probe, late), PRUNE_NONE);
    REQUIRE(SEE_LMR_EXTRA > 0);
    REQUIRE(probe.child_depth[k] - 1 >= SEE_LMR_EXTRA);

    REQUIRE_EQ(probe.reduction[k], SEE_LMR_EXTRA);
  }


  // Mutation: R02_extra_reduction_sign -- the extra ply reads the exchange
  // evaluation the wrong way round, so the moves it reduces are the ones that
  // win material.
  //
  //   search: pruning and reduction guards
  //    a capture that loses material is reduced by the extra ply
  //   REQUIRE_EQ( probe.reduction[losing], SEE_LMR_EXTRA )
  //   values: REQUIRE_EQ( 0, 1 )
  //
  // It also reddens "a capture is not reduced" -- whose capture then gets a ply
  // it should not -- and rows 3 and 4 of the capture mate table, the ones
  // labelled with R02: S222's ordering moved the depths once (DEC-209) and
  // S095's extra ply moved them again, the labels re-derived each time.
  TEST_CASE_FIXTURE(guard_fixture_t,
                    "a capture that loses material is reduced by the extra ply")
  {
    // A PV node, for the reason the three reduction cases above give: at a
    // non-PV node the capture rule skips exactly the moves this case is about,
    // and a move that was skipped has no reduction to read. The block is off at
    // a PV node and late move reduction does not read `is_pv` at all, so what
    // is measured here is the extra ply and nothing else.
    load(CAPTURE_POS, 1);

    REQUIRE(!is_check(&game));

    const move_t hangs = capture_move(&game, d6, d5);
    const move_t safe = capture_move(&game, d6, c6);

    REQUIRE(hangs != 0);
    REQUIRE(safe != 0);
    REQUIRE(!see_ge(&game.board, hangs, 0));
    REQUIRE(see_ge(&game.board, safe, 0));

    negamax_probed(FAIL_LOW_BETA - 1, FAIL_LOW_BETA, LMR_DRIVE_DEPTH, 1, &game,
                   &state, 0, true);

    const int losing = searched_index(probe, hangs);
    const int clear = searched_index(probe, safe);

    // Both are past the reduction block's own `legal_moves_counter > 3`, which
    // is where a reduction becomes possible at all, and neither gives check --
    // the exemption below has its own case.
    REQUIRE(losing >= 3);
    REQUIRE(clear >= 3);

    REQUIRE(make_move(&game, hangs));
    const bool hangs_gives_check = is_check(&game);
    unmake_move(&game);

    REQUIRE(!hangs_gives_check);

    // The whole of the reduction on a capture is the extra ply: late move
    // reduction refuses a capture outright, so the table's own value never
    // reaches it and a reduction of SEE_LMR_EXTRA is this rule's alone.
    REQUIRE(SEE_LMR_EXTRA > 0);
    REQUIRE_EQ(probe.reduction[losing], SEE_LMR_EXTRA);

    // And the capture the exchange evaluation clears keeps the reduction late
    // move reduction gives a capture, which is none.
    REQUIRE_EQ(probe.reduction[clear], 0);
  }


  // Mutation: R01_extra_reduction_gives_check -- the extra ply stops exempting
  // a capture that gives check, which it reaches through `capture_gives_check`
  // for the reason the skip does.
  //
  //   search: pruning and reduction guards
  //    a capture that gives check is not reduced
  //   REQUIRE_EQ( probe.reduction[k], 0 )
  //   values: REQUIRE_EQ( 1, 0 )
  //
  // "pruning does not hide a forced mate"'s capture table takes it again,
  // through the row S230 mined for it (DEC-209): S222's ordering moved the
  // depth of the row that used to, the table's own rule removed that row
  // rather than re-pick its depth, and the replacement separates R01 at depth
  // 11. That kill is incidental -- it reads a mate distance and infers the
  // reduction -- and this case is the direct one, which reads
  // `probe.reduction[k]` and does not care what order the moves arrived in.
  TEST_CASE_FIXTURE(guard_fixture_t,
                    "a capture that gives check is not reduced")
  {
    load(CAPTURE_POS, 1);

    REQUIRE(!is_check(&game));

    const move_t checking = capture_move(&game, d6, g6);

    REQUIRE(checking != 0);

    REQUIRE(make_move(&game, checking));
    const bool gives_check = is_check(&game);
    unmake_move(&game);

    REQUIRE(gives_check);

    // The precondition: the extra ply would otherwise reduce it, the exchange
    // evaluation having written it off.
    REQUIRE(!see_ge(&game.board, checking, 0));
    REQUIRE(SEE_LMR_EXTRA > 0);

    negamax_probed(FAIL_LOW_BETA - 1, FAIL_LOW_BETA, LMR_DRIVE_DEPTH, 1, &game,
                   &state, 0, true);

    const int k = searched_index(probe, checking);

    REQUIRE(k >= 3);
    REQUIRE_EQ(probe.reduction[k], 0);
  }


  // The accepts' own clause, and S013's bug from the other side: "a mate found
  // at the root is never reduced, asserted with the precondition that would
  // otherwise reduce it". The precondition is the whole case -- the root
  // exemption is `ply > 0` in `may_reduce` and nothing else, so what has to be
  // shown is that every other condition of that expression is satisfied and
  // the reduction is still zero.
  //
  // Not read off the board (CLAUDE.md). The position is the one "pruning does
  // not hide a forced mate" mines for the same class -- the mating key is a
  // late, quiet, hanging rook move, Re8, onto a square the black queen attacks
  // with nothing defending it and giving no check.
  //
  // **The term S098 verdict 1 built is gone (DEC-213) and this case is not**:
  // what it holds is the root exemption itself, `ply > 0` in `may_reduce`,
  // which is S013's bug and predates that term by the whole of this search's
  // history. The case was written beside it and outlives it.
  //
  // Re-confirmed here by the
  // oracle at S098, re-run and not quoted: stockfish depth 20 through
  // `chess.engine.SimpleEngine` (TOOLCHAIN.md's safe form, never a printf
  // pipe) reports `#+2` in 1918 nodes, pv e5e8 g8e8 g4g7; python-chess reports
  // `is_valid() True`, `is_check() False`, 36 legal moves of which 1 is a
  // capture and none a promotion, `is_attacked_by(BLACK, E8) True` for the
  // square the key goes to, and the only two quiet moves that give check are
  // Bg7+ and Qg7+ -- not the key.
  //
  // Mutation: L06_lmr_root, which lives in tools/mutants/search.py since
  // DEC-213 deleted the file it was written in -- `ply > 0` dropped from
  // `may_reduce`.
  //
  //   search: pruning and reduction guards
  //    a mate found at the root is never reduced
  //   REQUIRE( probe.reduction[k] == 0 )
  //   values: REQUIRE( 1 == 0 )
  TEST_CASE_FIXTURE(guard_fixture_t,
                    "a mate found at the root is never reduced")
  {
    const std::string mate_by_a_hanging_quiet =
        "6qk/7p/2p2p1B/4R2P/4P1Q1/1p4P1/5P2/6K1 w - - 1 43";

    // How many of the four drives established the precondition that would
    // otherwise reduce the key. Asserted non-zero below.
    int meaningful = 0;

    for (int depth = 3; depth <= 6; ++depth) {
      const std::string title = "depth " + std::to_string(depth);

      load(mate_by_a_hanging_quiet, 0);

      REQUIRE_MESSAGE(!is_check(&game), title);

      // The key, from the engine's own generator and not from the FEN read by
      // eye. Found before the drive, because the properties asserted of it are
      // properties of the position this node starts from.
      move_t buffer[MAX_MOVES];
      const size_t legal_count = legal_moves(&game, buffer);
      move_t key = 0;

      for (size_t i = 0; i < legal_count; ++i) {
        if (MOVE_FROM(buffer[i]) == e5 && MOVE_TO(buffer[i]) == e8) {
          key = buffer[i];
          break;
        }
      }

      REQUIRE_MESSAGE(key != 0, title);

      // Quiet, so the table's own reduction is the one that applies to it:
      REQUIRE_MESSAGE(MOVE_CAPTURE(key) == 0, title);
      REQUIRE_MESSAGE(MOVE_PROMOTED(key) == TO_NONE, title);

      // Giving no check, which is an exemption of its own and would refuse the
      // reduction for a reason that is not the root:
      REQUIRE_MESSAGE(make_move(&game, key), title);
      const bool gives_check = is_check(&game);
      unmake_move(&game);
      REQUIRE_MESSAGE(!gives_check, title);

      // Low-history, which is the class the reduction is hardest on: the key
      // is a move the ordering has no reason to promote. The tables are cold
      // here, so the sum is zero. No reduction reads that sum any more
      // (DEC-213); the assertion stays as what it always was, a statement that
      // this key is the hard case and not one the ordering rescues.
      REQUIRE_MESSAGE(quiet_history_sum(&game, &state, key, 0) == 0, title);

      // The root's own window and the root's own ply: `search()` enters
      // negamax_at() at ply 0 with is_pv true and the full window, and the
      // reduction block's exemption is about that ply.
      const int score = negamax_probed(-SEARCH_SCORE_INF, SEARCH_SCORE_INF,
                                       depth, 0, &game, &state, 0, true);

      // The node found the mate. Without this the case would pass on a search
      // that never saw the key at all.
      REQUIRE_MESSAGE(score > MATE_MIN_LOCAL, title);

      const int k = searched_index(probe, key);

      REQUIRE_MESSAGE(k >= 0, (title + ": the root never searched the key"));
      REQUIRE_MESSAGE(depth >= 3, title);

      // Late enough, and deep enough: the last two conditions of `may_reduce`
      // that are not `ply > 0`.
      //
      // The index is read and not assumed, and it is not a constant of the
      // position either: the quiet stage is generated and scored only once the
      // captures run out, so the order the root searches its quiets in depends
      // on what the first capture's subtree wrote into the history table --
      // which every change to the search moves. It was 10 at all four depths
      // until S098 verdict 3; on the tree that verdict leaves it is 10 at
      // depths 3, 4 and 5 and **2 at depth 6**, where `legal_moves_counter > 3`
      // refuses the reduction for a reason that is not the root.
      //
      // So the drive is counted rather than asserted through: a depth whose
      // key is not both late enough and reduced by the table proves nothing
      // about the root exemption, and passing it through the assertion below
      // would be the case passing for the wrong reason -- which is exactly
      // what the `k >= 3` here was written to prevent. It is reported, and the
      // case refuses to go vacuous at every depth at once.
      const bool the_bound_would_reduce_it =
          k >= 3 && search_lmr_reduction_probe(depth, k + 1) > 0;

      if (the_bound_would_reduce_it) {
        meaningful++;
      } else {
        MESSAGE(title << ": the key is at index " << k
                      << ", where the move-number bound and not the root "
                         "exemption is what refuses the reduction");
      }

      REQUIRE_MESSAGE(probe.reduction[k] == 0, title);
    }

    // Without this the case is a tautology the day the ordering promotes the
    // key at every depth: every drive would assert a zero the move-number
    // bound already guarantees, and the root exemption would stop being
    // tested at all.
    REQUIRE_MESSAGE(meaningful > 0,
                    "the key was ordered inside the first three moves at every "
                    "depth, so no drive here establishes the precondition that "
                    "would otherwise reduce it");
  }


  // ------------------------------------------------------------------
  // S098 verdict 2: the node type, its prediction, and the four terms.
  // ------------------------------------------------------------------

  // The three labels of CPW Node Types as the search carries them, named here
  // so the walk below reads as the published rules and not as two booleans.
  struct node_type_t
  {
    bool is_pv;
    bool cut_node;
  };

  static constexpr node_type_t PV_NODE = {true, false};
  static constexpr node_type_t CUT_NODE = {false, true};
  static constexpr node_type_t ALL_NODE = {false, false};

  static node_type_t child_of(int kind, node_type_t parent)
  {
    node_type_t child = {false, false};

    search_child_label_probe(kind, parent.is_pv, parent.cut_node, &child.is_pv,
                             &child.cut_node);

    return child;
  }

  static bool same_type(node_type_t a, node_type_t b)
  { return a.is_pv == b.is_pv && a.cut_node == b.cut_node; }


  // Mutation: T01_first_child_label -- the first child of an ALL node is
  // labelled ALL instead of CUT, which is the alternation broken.
  //
  //   search: pruning and reduction guards
  //    the node type of every child is the one the published rules predict
  //   CHECK( same_type(child_of(CHILD_FIRST, ALL_NODE), CUT_NODE) )
  //   values: CHECK( false )
  //
  // Mutation: T09_pv_and_cut_together -- the full-window re-search labels its
  // child both PV and CUT, which is the pair no node type names and the one
  // the Debug assert in negamax_at exists for.
  //
  //   search: pruning and reduction guards
  //    the node type of every child is the one the published rules predict
  //   CHECK( same_type(child_of(CHILD_FULL_RESEARCH, PV_NODE), PV_NODE) )
  //   values: CHECK( false )
  TEST_CASE_FIXTURE(
      guard_fixture_t,
      "the node type of every child is the one the published rules predict")
  {
    // The walk is Onno Garms's list on
    // https://www.chessprogramming.org/Node_Types, with Pradu Kannan's summary
    // beside it there; the two agree on everything below except the child after
    // a null move, where this engine follows Kannan and src/search.cpp
    // `null_move_child` says why. Nothing here is reasoned about from the
    // search: each line is one published rule.
    //
    // "The first child of a PV-node is a PV-node."
    CHECK(same_type(child_of(CHILD_FIRST, PV_NODE), PV_NODE));

    // "The first child of a CUT-node is an ALL-node."
    CHECK(same_type(child_of(CHILD_FIRST, CUT_NODE), ALL_NODE));

    // "Children of ALL-nodes are CUT-nodes", the first child included.
    CHECK(same_type(child_of(CHILD_FIRST, ALL_NODE), CUT_NODE));

    // "The further children are searched by a scout search as CUT-nodes";
    // "Further children of a CUT-node are CUT-nodes"; "Children of ALL-nodes
    // are CUT-nodes". Every parent, one answer.
    CHECK(same_type(child_of(CHILD_SCOUT, PV_NODE), CUT_NODE));
    CHECK(same_type(child_of(CHILD_SCOUT, CUT_NODE), CUT_NODE));
    CHECK(same_type(child_of(CHILD_SCOUT, ALL_NODE), CUT_NODE));

    // The zero-window repeat a reduced move that beat alpha is owed is still a
    // scout, so it is still a CUT node. This is the one line the two lists
    // could be read to disagree on -- Kannan's "re-searched because the scout
    // search failed high, are PV-nodes" is the full-window re-search below --
    // and the window is what settles it: a zero window cannot produce a PV.
    CHECK(same_type(child_of(CHILD_ZW_RESEARCH, PV_NODE), CUT_NODE));
    CHECK(same_type(child_of(CHILD_ZW_RESEARCH, CUT_NODE), CUT_NODE));
    CHECK(same_type(child_of(CHILD_ZW_RESEARCH, ALL_NODE), CUT_NODE));

    // "PVS re-search is done as PV-node." At any other parent -- which only a
    // probe driving a non-PV node with a full window reaches -- it is the ALL
    // label a node about to raise alpha has.
    CHECK(same_type(child_of(CHILD_FULL_RESEARCH, PV_NODE), PV_NODE));
    CHECK(same_type(child_of(CHILD_FULL_RESEARCH, CUT_NODE), ALL_NODE));
    CHECK(same_type(child_of(CHILD_FULL_RESEARCH, ALL_NODE), ALL_NODE));

    // The null-move child, Kannan: the pass is one of a Cut-node's "candidate
    // cutoff moves" and those children are All-nodes; a child of an All-node
    // is a Cut-node. The block never runs at a PV node, so that row is what
    // the function answers and not a node this engine searches.
    CHECK(same_type(child_of(CHILD_NULL_MOVE, CUT_NODE), ALL_NODE));
    CHECK(same_type(child_of(CHILD_NULL_MOVE, ALL_NODE), CUT_NODE));

    // And no rule ever produces the fourth pair, which is not a node type and
    // which negamax_at asserts against in the Debug build.
    for (int kind = CHILD_FIRST; kind <= CHILD_NULL_MOVE; ++kind) {
      for (node_type_t parent : {PV_NODE, CUT_NODE, ALL_NODE}) {
        const node_type_t child = child_of(kind, parent);
        const bool is_the_fourth_pair = child.is_pv && child.cut_node;

        CHECK_FALSE(is_the_fourth_pair);
      }
    }
  }


  // A node with no capture and no promotion among its legal moves, from this
  // project's own self-play: row 1 of adocs/data/S024_census_positions.txt,
  // game 72 at ply 64. python-chess reports `is_valid() True`,
  // `is_check() False`, 34 legal moves, **0 captures and 0 promotions**, and
  // 2 quiet moves that give check.
  //
  // The no-capture property is what the four term cases below are built on and
  // it is not decoration. With no capture to generate, `negamax_at` generates
  // and scores the whole quiet stage **before it searches anything**, so the
  // order this node searches its moves in cannot depend on what a child wrote
  // into the history table -- and two drives of it that differ only in the
  // node's type therefore search the same moves at the same indices. Each case
  // asserts that rather than trusting it, and the reduction difference is then
  // the term and nothing else.
  static const std::string QUIET_NODE_POS =
      "3r2k1/5pb1/7p/p4B1P/2r3P1/8/1P1n1B2/1R2R1K1 w - - 3 36";

  // Deep enough that the clamp to `child_depth - 1` is 5 and a one-ply term
  // has room above the table's own reduction at the index each case reads,
  // shallow enough that the drive is milliseconds with the whole shallow-depth
  // block switched off by the window below.
  //
  // **7 since S261, where it was 6.** The lane's vector moved `LmrBase` 52 ->
  // 113, a ply more of table reduction at these indices, and at 6 the table
  // plus the one-ply term reached the clamp of 4: each case's own precondition
  // `reduction[k] < NODE_TYPE_DEPTH - 2` read 4 < 4 for the cut-node,
  // not-improving, capturing-table-move and no-move cases. 7 is the next depth
  // and every one of the five cases holds its precondition there; the depth is
  // the one thing moved, and no assertion is.
  static constexpr int NODE_TYPE_DEPTH = 7;

  // A well-formed **quiet** move that QUIET_NODE_POS does not contain: there
  // is no white knight on the board there, so no generated move can equal this
  // encoding and planting it as a table move changes no index -- a table move
  // the list holds would be ordered first and move every index after it.
  //
  // It exists because of S095. Before that term, a drive that planted nothing
  // and a drive that planted an entry differed only in what the entry's move
  // was; now they differ in whether there is one at all, and a case about any
  // of the other four terms has to hold that fifth condition equal. Planting
  // this in both drives does it, and at the same reduction level S098 verdict
  // 2's cases were written at: quiet, so LmrTtCapture stays out too.
  static constexpr move_t QUIET_ENTRY =
      NEW_MOVE(b1, c3, W_KNIGHT, TO_NONE, 0, 0, 0, 0);

  // A window inside the mate band, which switches the shallow-depth block,
  // null move pruning and reverse futility off at this node and in its whole
  // subtree: `pruning_node` and both blocks require `beta < MATE_MIN`. That is
  // the second half of what makes two drives comparable -- a pruned quiet is
  // not counted as a legal move, so a rule that fired in one drive and not the
  // other would move every index after it. Nothing beats an alpha of MATE_MIN
  // short of a forced mate, so the node runs its whole move loop and every
  // reduction recorded is the one the guards decided on.
  static constexpr int BAND_ALPHA = MATE_MIN_LOCAL;
  static constexpr int BAND_BETA = MATE_MIN_LOCAL + 1;


  // One drive of QUIET_NODE_POS as one node type, with the probe's record
  // copied out so two of them can be compared.
  //
  // `plant_moveless_entry` is S095's: an entry with `best_move == 0`, which is
  // what quiescence stores and the second half of "the table has no move here".
  // It is a separate argument rather than a zero `table_move` because a zero
  // there already means "plant nothing", and the two are different nodes.
  //
  // A sixth argument filled the side to move's whole butterfly table flat,
  // while S236's history term was in the tree and a case needed two drives that
  // differ only in what the term reads. The term left at its second verdict
  // (DEC-231) and the argument with it; the fill was flat rather than a bonus
  // on one move because score_move adds the same entry to every quiet's order,
  // so a flat fill moves the whole quiet band together and cannot reorder it --
  // worth keeping on the record for whoever needs the same trick next.
  struct node_type_drive_t : guard_fixture_t
  {
    search_node_probe_t run(node_type_t type,
                            size_t ply,
                            move_t table_move,
                            const int* improving_anchor,
                            bool plant_moveless_entry = false)
    {
      load(QUIET_NODE_POS, static_cast<int>(ply));

      REQUIRE(!is_check(&game));

      if (table_move != 0 || plant_moveless_entry) {
        // Shallower than the node, so the entry orders and never answers:
        // `tt_entry_answers` wants `entry->depth >= depth`. The evaluation
        // field is left at TT_EVAL_NONE so the node computes its own.
        tt_store_entry(&tt, &game.board, 1, 0, TT_ALPHA_NODE, table_move);

        // The precondition every case that plants one rests on, established in
        // the same call as the drive and not in a separate sequence that might
        // not be the one the node reads: the entry is there and carries the
        // move that was planted -- the move itself, or none where the case is
        // about an entry that has none. S095.
        const tt_entry_t* planted = tt_get_entry(&tt, &game.board);

        REQUIRE_MESSAGE(planted != nullptr,
                        "the planted entry is not in the table, so this drive "
                        "is about a node with no entry rather than the one the "
                        "case means to drive");
        REQUIRE_EQ(planted->best_move, table_move);
      } else {
        // The other half of the same precondition: a drive that plants nothing
        // is a drive at a node the table has nothing for, which is what makes
        // it the comparison the term cases read.
        REQUIRE(tt_get_entry(&tt, &game.board) == nullptr);
      }

      if (improving_anchor != nullptr) {
        REQUIRE(ply >= 2);
        state.static_evals[ply - 2] = *improving_anchor;
      }

      negamax_probed(BAND_ALPHA, BAND_BETA, NODE_TYPE_DEPTH, ply, &game, &state,
                     0, type.is_pv, type.cut_node);

      REQUIRE(probe.move_count > 3);

      return probe;
    }
  };


  // The two drives searched the same moves in the same order, which is the
  // precondition every term case rests on. Returns the first index past the
  // move-number bound whose move is quiet, gives no check, and which the raw
  // table reduces by at least `floor` -- the index the term is then read at.
  static int aligned_reduced_index(const search_node_probe_t& a,
                                   const search_node_probe_t& b, int floor)
  {
    REQUIRE_EQ(a.move_count, b.move_count);

    for (int i = 0; i < a.move_count; ++i) {
      REQUIRE_EQ(a.moves[i], b.moves[i]);
    }

    for (int i = 3; i < a.move_count; ++i) {
      if (MOVE_CAPTURE(a.moves[i]) != 0) { continue; }
      if (MOVE_PROMOTED(a.moves[i]) != TO_NONE) { continue; }
      if (search_lmr_reduction_probe(NODE_TYPE_DEPTH, i + 1) < floor) {
        continue;
      }

      // A checking move is exempt by its own guard and would read 0 whatever
      // the terms hold; a move the exchange evaluation writes off carries
      // S091's extra ply, which is the same in both drives but eats the
      // headroom the clamp leaves.
      REQUIRE(make_move(&game, a.moves[i]));
      const bool gives_check = is_check(&game);
      unmake_move(&game);

      if (gives_check) { continue; }
      if (!see_ge(&game.board, a.moves[i], 0)) { continue; }

      return i;
    }

    return -1;
  }


  // Mutation: T02_cutnode_inverted -- the cut-node term is added at every node
  // that is **not** a cut node.
  //
  //   search: pruning and reduction guards
  //    a node expected to fail high reduces its late quiets by LmrCutNode more
  //   REQUIRE_EQ( cut.reduction[k], all.reduction[k] + LMR_CUTNODE )
  //   values: REQUIRE_EQ( 2, 4 )
  TEST_CASE_FIXTURE(
      node_type_drive_t,
      "a node expected to fail high reduces its late quiets by LmrCutNode more")
  {
    // Without this the case asserts nothing: at the off value the two drives
    // agree by construction and a wiring that read no condition at all would
    // pass. It is also the red-first observation this case was written from.
    REQUIRE(LMR_CUTNODE > 0);

    const search_node_probe_t all = run(ALL_NODE, 1, QUIET_ENTRY, nullptr);
    const search_node_probe_t cut = run(CUT_NODE, 1, QUIET_ENTRY, nullptr);

    const int k = aligned_reduced_index(all, cut, 1);

    REQUIRE_MESSAGE(k >= 3,
                    "no late quiet here is reduced by the table at all");

    // The other four conditions are false in both drives, so the difference is
    // this term alone: ply 1 has no ancestor two plies up and `improving_at`
    // is true there, the planted entry's move is quiet so it is no capturing
    // table move, neither drive is a PV node, and **the entry carries a move,
    // so S095's term is off in both** -- which is also what keeps this node's
    // reductions at the level S098 verdict 2 wrote the case at, one ply below
    // the clamp asserted below.
    REQUIRE(improving_at(&state, 1, false));

    // Inside the clamp at both settings -- `child_depth - 1` is 5 here -- so a
    // difference of one ply is a difference and not a ceiling.
    REQUIRE(cut.reduction[k] < NODE_TYPE_DEPTH - 2);

    REQUIRE_EQ(cut.reduction[k], all.reduction[k] + LMR_CUTNODE);
  }


  // Mutation: T03_improving_inverted -- the term is added when the side to
  // move **is** improving, which is the direction the published record tried
  // first and closed.
  //
  //   search: pruning and reduction guards
  //    a node that is not improving reduces its late quiets by LmrNotImproving
  //    more
  //   REQUIRE_EQ( worse.reduction[k], better.reduction[k] + LMR_NOT_IMPROVING )
  //   values: REQUIRE_EQ( 2, 4 )
  TEST_CASE_FIXTURE(node_type_drive_t,
                    "a node that is not improving reduces its late quiets by "
                    "LmrNotImproving more")
  {
    REQUIRE(LMR_NOT_IMPROVING > 0);

    // Ply 2, because `improving_at` compares against the static evaluation two
    // plies up and ply 1 has none. The anchor is planted on either side of
    // this node's own static score, which is what the flag compares against.
    REQUIRE(load_FEN(QUIET_NODE_POS, &game));

    const int here = evaluate(&game.board);
    const int worse_before = here - 1;
    const int better_before = here + 1;

    // The quiet entry is planted in both for the reason T02 states: S095's
    // term has to be off on both sides of a difference that is about this
    // term. It changes no index and carries no capture.
    const search_node_probe_t better =
        run(ALL_NODE, 2, QUIET_ENTRY, &worse_before);
    const search_node_probe_t worse =
        run(ALL_NODE, 2, QUIET_ENTRY, &better_before);

    const int k = aligned_reduced_index(better, worse, 1);

    REQUIRE_MESSAGE(k >= 3,
                    "no late quiet here is reduced by the table at all");

    REQUIRE(worse.reduction[k] < NODE_TYPE_DEPTH - 2);

    REQUIRE_EQ(worse.reduction[k], better.reduction[k] + LMR_NOT_IMPROVING);
  }


  // Mutation: T04_ttcapture_inverted -- the term is added where the table move
  // is **not** a capture, which includes every node that has no entry at all.
  //
  //   search: pruning and reduction guards
  //    a node whose table move is a capture reduces its late quiets by
  //    LmrTtCapture more
  //   REQUIRE_EQ( tactical.reduction[k], plain.reduction[k] + LMR_TT_CAPTURE )
  //   values: REQUIRE_EQ( 2, 4 )
  TEST_CASE_FIXTURE(node_type_drive_t,
                    "a node whose table move is a capture reduces its late "
                    "quiets by LmrTtCapture more")
  {
    REQUIRE(LMR_TT_CAPTURE > 0);

    // A well-formed capture that **this position does not contain**: there is
    // no knight on b1 here, and the point of choosing one is the case's own
    // precondition -- a table move the list holds would be ordered first and
    // move every index after it, and then the difference read below would be
    // the ordering and not the term. The term asks what class the entry's move
    // is and nothing else, so a move no list here matches isolates it exactly.
    const move_t tactical_entry =
        NEW_MOVE(b1, c3, W_KNIGHT, TO_NONE, 1, 0, 0, 0);

    REQUIRE(MOVE_CAPTURE(tactical_entry) != 0);

    REQUIRE(load_FEN(QUIET_NODE_POS, &game));
    {
      move_t buffer[MAX_MOVES];
      const size_t count = legal_moves(&game, buffer);

      for (size_t i = 0; i < count; ++i) {
        REQUIRE(buffer[i] != tactical_entry);
      }
    }

    // Both drives plant an entry, and that is S095's doing: the comparison is
    // a capturing table move against a **quiet** one, where until that term
    // existed it could be against no entry at all. With no entry the two
    // drives would now differ in two terms at once -- this one on and S095's
    // off against S095's on and this one off -- and the difference would be
    // their sum, which is 0 at the shipped values and asserts nothing.
    const search_node_probe_t plain = run(ALL_NODE, 1, QUIET_ENTRY, nullptr);
    const search_node_probe_t tactical =
        run(ALL_NODE, 1, tactical_entry, nullptr);

    const int k = aligned_reduced_index(plain, tactical, 1);

    REQUIRE_MESSAGE(k >= 3,
                    "no late quiet here is reduced by the table at all");

    REQUIRE(tactical.reduction[k] < NODE_TYPE_DEPTH - 2);

    REQUIRE_EQ(tactical.reduction[k], plain.reduction[k] + LMR_TT_CAPTURE);
  }


  // Mutation: T05_pv_added -- the PV term is added instead of subtracted, so
  // the lines that get reported are the ones searched shallowest.
  //
  //   search: pruning and reduction guards
  //    a principal variation node reduces its late quiets by LmrPv less
  //   REQUIRE_EQ( pv.reduction[k], all.reduction[k] - LMR_PV )
  //   values: REQUIRE_EQ( 3, 1 )
  TEST_CASE_FIXTURE(
      node_type_drive_t,
      "a principal variation node reduces its late quiets by LmrPv less")
  {
    REQUIRE(LMR_PV > 0);

    // The quiet entry in both, for T02's reason: S095's term is off on both
    // sides, so the difference is this term and the drives sit a ply below the
    // clamp rather than against it.
    const search_node_probe_t all = run(ALL_NODE, 1, QUIET_ENTRY, nullptr);
    const search_node_probe_t pv = run(PV_NODE, 1, QUIET_ENTRY, nullptr);

    // The floor is the term itself: a move the table reduces by less than
    // LmrPv would be clamped at zero and the difference would be the clamp.
    const int k = aligned_reduced_index(all, pv, LMR_PV);

    REQUIRE_MESSAGE(k >= 3,
                    "no late quiet here is reduced by at least LmrPv, so the "
                    "clamp and not the term would decide");

    REQUIRE_EQ(pv.reduction[k], all.reduction[k] - LMR_PV);
  }


  // Mutation: T06_adjusted_reduction_ignores_node -- the shared helper drops
  // the adjustment, so both consumers read the raw table again and the four
  // terms reach nothing; W06_node_terms_unscaled -- the five terms are summed
  // as whole plies into a tick accumulator, so each is worth a thousandth of
  // the ply it names and the node type reaches nothing.
  //
  //   search: pruning and reduction guards
  //    the node-type adjustment is the sum of its four terms
  //   CHECK_EQ( search_lmr_adjusted_reduction_probe(depth, move_number,
  //   2 * scale), raw + 2 )
  //   values: CHECK_EQ( 1, 3 )
  TEST_CASE("the node-type adjustment is the sum of its four terms")
  {
    // The unit the five terms are returned in since S236: whole plies scaled
    // into the accumulator's ticks. The constants themselves did not move, so
    // every expectation below is one of them times this.
    const int scale = search_lmr_scale_probe();

    // S095 appended a fifth input, `no_tt_move`, and it is false in every call
    // below: this case is verdict 2's four terms and the fifth has its own,
    // beside it. What the four gain from the append is the line directly
    // under, which now says "no condition of five".
    //
    // No condition true is no adjustment, whatever the constants hold. This is
    // the property the bisection protocol rests on: at the off values every
    // node looks like this one and the engine is the one before the step.
    CHECK_EQ(search_lmr_node_adjustment_probe(false, true, false, false, false),
             0);

    // One condition at a time, each with its own sign. Three lengthen the
    // reduction and the PV term shortens it; a sign slip on the last would
    // search the reported lines shallowest and has no symptom but rating.
    CHECK_EQ(search_lmr_node_adjustment_probe(true, true, false, false, false),
             LMR_CUTNODE * scale);
    CHECK_EQ(
        search_lmr_node_adjustment_probe(false, false, false, false, false),
        LMR_NOT_IMPROVING * scale);
    CHECK_EQ(search_lmr_node_adjustment_probe(false, true, true, false, false),
             LMR_TT_CAPTURE * scale);
    CHECK_EQ(search_lmr_node_adjustment_probe(false, true, false, true, false),
             -LMR_PV * scale);

    // And they sum rather than override each other.
    CHECK_EQ(search_lmr_node_adjustment_probe(true, false, true, false, false),
             (LMR_CUTNODE + LMR_NOT_IMPROVING + LMR_TT_CAPTURE) * scale);

    // The adjusted reduction is the table plus that sum, unclamped, over the
    // whole region the reduction is consulted in. A whole number of plies
    // survives the rounding of S236 exactly -- it is a multiple of the scale,
    // so it moves the sum and never the fraction -- which is why this reads
    // `raw + 2` in plies and not a rounded quantity.
    for (int depth = 3; depth <= 20; ++depth) {
      for (int move_number = 4; move_number <= 40; ++move_number) {
        const int raw = search_lmr_reduction_probe(depth, move_number);

        CHECK_EQ(search_lmr_adjusted_reduction_probe(depth, move_number, 0),
                 raw);
        CHECK_EQ(
            search_lmr_adjusted_reduction_probe(depth, move_number, 2 * scale),
            raw + 2);
        CHECK_EQ(
            search_lmr_adjusted_reduction_probe(depth, move_number, -scale),
            raw - 1);
      }
    }
  }


  // ---- S095: one more ply where the entry carries no move ----------------
  //
  // The fifth term of the same sum, and its two halves are held apart on
  // purpose. The case below is the rule **as a function** -- an addend of
  // LMR_NO_TT_MOVE and nothing else, at every setting of the four inputs
  // around it -- and the case after it is the **site**, which is where "the
  // entry carries no move" is decided, and where a node whose entry does carry
  // one has to get no extra ply at all.

  // The range a parameter declares, read from the rows both builds compile
  // (`search_param_info`, generated from src/search_params.hpp's X-macro), so
  // a case can say "at its declared maximum" without writing the number a
  // second time and letting the two drift.
  static int declared_max(const std::string& name)
  {
    for (size_t i = 0; i < search_param_count(); ++i) {
      if (name == search_param_info(i).name) {
        return search_param_info(i).max_value;
      }
    }

    REQUIRE_MESSAGE(false, ("no search parameter is named " + name));
    return 0;
  }


  // The other two columns of the same row, for the same reason and added by
  // S236: the accumulator's scale is a compile-time constant in
  // src/search.cpp and LmrRoundBias's range and default are stated in terms of
  // it, so a case has to be able to read all three without writing 1024
  // anywhere.
  static int declared_min(const std::string& name)
  {
    for (size_t i = 0; i < search_param_count(); ++i) {
      if (name == search_param_info(i).name) {
        return search_param_info(i).min_value;
      }
    }

    REQUIRE_MESSAGE(false, ("no search parameter is named " + name));
    return 0;
  }


  static int declared_default(const std::string& name)
  {
    for (size_t i = 0; i < search_param_count(); ++i) {
      if (name == search_param_info(i).name) {
        return search_param_info(i).default_value;
      }
    }

    REQUIRE_MESSAGE(false, ("no search parameter is named " + name));
    return 0;
  }


  // Mutation: J01_no_tt_move_inverted -- the ply is added where the entry
  // **does** carry a move, the inverse of the published condition: it then
  // reduces hardest exactly at the nodes an earlier search has already
  // resolved, and not at all at the ones nothing has looked at.
  // Mutation: J02_no_tt_move_dropped -- the term is dropped and the input
  // reaches nothing, which is the step wired up and switched off in one line.
  //
  //   search: pruning and reduction guards
  //    the no-table-move term is one ply of its own on top of the other four
  //   CHECK_EQ( search_lmr_node_adjustment_probe(false, true, false, false,
  //   true), LMR_NO_TT_MOVE )
  //   values: CHECK_EQ( 0, 1 )        J02
  //
  //   CHECK_EQ( carries_none, has_move + LMR_NO_TT_MOVE )
  //   values: CHECK_EQ( 0, 1 )        J01, at the first pair it reaches
  //
  // Both also take "pruning does not hide a forced mate" with them, and J01
  // the four-term case beside this one; the kills above are the direct ones.
  TEST_CASE(
      "the no-table-move term is one ply of its own on top of the other "
      "four")
  {
    // Without this the case asserts nothing: at the off value the two calls
    // agree by construction and a term wired to no condition at all would
    // pass. It is also the red-first observation this case was written from.
    REQUIRE(LMR_NO_TT_MOVE > 0);

    // The accepts' own sentence at the quietest inputs there are: an entry
    // that carries a move gets no adjustment at all here, and one that carries
    // none gets exactly this term.
    CHECK_EQ(search_lmr_node_adjustment_probe(false, true, false, false, false),
             0);
    CHECK_EQ(search_lmr_node_adjustment_probe(false, true, false, false, true),
             LMR_NO_TT_MOVE * search_lmr_scale_probe());

    // And it is additive against every other setting of the four rather than
    // replacing one or being swallowed by one: the three pairs that name a
    // node type, both ways on improving and both ways on the class of the
    // entry's move. The fourth pair of (is_pv, cut_node) is not a node type
    // and negamax_at asserts it never happens.
    for (bool cut_node : {false, true}) {
      for (bool is_pv : {false, true}) {
        if (is_pv && cut_node) { continue; }

        for (bool improving : {false, true}) {
          for (bool tt_capture : {false, true}) {
            const int has_move = search_lmr_node_adjustment_probe(
                cut_node, improving, tt_capture, is_pv, false);
            const int carries_none = search_lmr_node_adjustment_probe(
                cut_node, improving, tt_capture, is_pv, true);

            CHECK_EQ(carries_none,
                     has_move + LMR_NO_TT_MOVE * search_lmr_scale_probe());
          }
        }
      }
    }

    // At the declared maxima -- 2 for this term, the same 2 as the three
    // additive terms beside it -- the sum is the largest this rule can ever
    // hand its two consumers, and the shared helper still does not clamp it.
    // Clamping is the call sites' job and they do it differently, which is why
    // the helper cannot (`lmr_adjusted_reduction` in src/search.cpp). The two
    // clamps: the reduction against `child_depth - 1` in the move loop, and
    // `lmr_depth_of` at zero from below. The case after this one reads the
    // first of them off a real node's own recorded reductions.
    CHECK_EQ(declared_max("LmrNoTtMove"), 2);

    const int worst =
        declared_max("LmrCutNode") + declared_max("LmrNotImproving") +
        declared_max("LmrTtCapture") + declared_max("LmrNoTtMove");

    for (int depth = 3; depth <= 20; ++depth) {
      for (int move_number = 4; move_number <= 40; ++move_number) {
        const int raw = search_lmr_reduction_probe(depth, move_number);

        CHECK_EQ(search_lmr_adjusted_reduction_probe(
                     depth, move_number, worst * search_lmr_scale_probe()),
                 raw + worst);
      }
    }
  }


  // Mutation: J03_site_entry_absent_only -- the site asks whether there is an
  // **entry** instead of whether there is a **move**, which is the narrower of
  // the two published conditions: every entry quiescence wrote without a move
  // then counts as resolved and gets no extra ply.
  //
  //   search: pruning and reduction guards
  //    a node whose table entry carries no move reduces its late quiets by
  //    LmrNoTtMove more
  //   REQUIRE_EQ( moveless.reduction[k], nothing.reduction[k] )
  //   values: REQUIRE_EQ( 2, 3 )      J03
  //
  //   REQUIRE_EQ( nothing.reduction[k], with_move.reduction[k] +
  //   LMR_NO_TT_MOVE )
  //   values: REQUIRE_EQ( 2, 3 )      J01
  //
  // J03 also takes "pruning does not hide a forced mate" with it, and that
  // sentence is a property of the tree rather than of the mutant: while
  // S188's check extension was in, a targeted re-run had the mate case red
  // under J01 and J02 and **green under J03**, and on the reverted tree it
  // is red under all three again. Recorded here because it is the smaller
  // instance of what made S097's multicut row need re-mining at that step
  // and un-mining at its H0 (`adocs/data/S188_mutation_targeted.tsv`).
  TEST_CASE_FIXTURE(node_type_drive_t,
                    "a node whose table entry carries no move reduces its late "
                    "quiets by LmrNoTtMove more")
  {
    REQUIRE(LMR_NO_TT_MOVE > 0);

    // The block's own table move, and this case is why it exists: quiet, so
    // LmrTtCapture stays out of the comparison, and absent from this
    // position's move list, so planting it moves no index -- a table move the
    // list holds would be ordered first and the difference read below would
    // be the ordering and not the term. Both properties are asserted here
    // rather than taken from the comment.
    const move_t quiet_entry = QUIET_ENTRY;

    REQUIRE(MOVE_CAPTURE(quiet_entry) == 0);
    REQUIRE(MOVE_PROMOTED(quiet_entry) == TO_NONE);

    REQUIRE(load_FEN(QUIET_NODE_POS, &game));
    {
      move_t buffer[MAX_MOVES];
      const size_t count = legal_moves(&game, buffer);

      for (size_t i = 0; i < count; ++i) {
        REQUIRE(buffer[i] != quiet_entry);
      }
    }

    // Three drives of the same node, and the precondition of each is asserted
    // inside `run` in the same call as the drive: no entry at all, an entry
    // that carries a move, and an entry that carries none -- which is what
    // quiescence stores and since S094 the only thing that does (`quiescence`
    // in src/search.cpp). A drive whose plant did not land fails there rather
    // than reading as a node of the other kind.
    //
    // Everything else is equal by construction at ply 1: `improving_at` has no
    // ancestor two plies up and is true in all three, neither entry's move is
    // a capture, and none of the three is a PV node.
    const search_node_probe_t nothing = run(ALL_NODE, 1, 0, nullptr);
    const search_node_probe_t with_move =
        run(ALL_NODE, 1, quiet_entry, nullptr);
    const search_node_probe_t moveless = run(ALL_NODE, 1, 0, nullptr, true);

    REQUIRE(improving_at(&state, 1, false));

    const int k = aligned_reduced_index(with_move, nothing, 1);

    REQUIRE_MESSAGE(k >= 3,
                    "no late quiet here is reduced by the table at all");

    // Inside the clamp at both settings -- `child_depth - 1` is 5 here -- so a
    // difference of one ply is a difference and not a ceiling.
    REQUIRE(nothing.reduction[k] < NODE_TYPE_DEPTH - 2);

    // The accepts, from both sides. A node the table has nothing for is
    // reduced by this term more than the same node with a move in its entry;
    // and the node **with** a move gets no extra ply, which is what the whole
    // guard is for.
    REQUIRE_EQ(nothing.reduction[k], with_move.reduction[k] + LMR_NO_TT_MOVE);

    // And the union the condition is written as: an entry that exists but
    // carries no move is the same node to this rule as no entry at all. This
    // is the half a site asking `tt_entry == nullptr` would get wrong, and it
    // is the half quiescence actually produces in play.
    REQUIRE_EQ(aligned_reduced_index(nothing, moveless, 1), k);
    REQUIRE_EQ(moveless.reduction[k], nothing.reduction[k]);

    // The move loop's own clamp, read off the node rather than argued: no
    // recorded reduction is negative and none reaches the child's depth, at
    // the setting that reduces hardest of the three.
    for (int i = 0; i < nothing.move_count; ++i) {
      CHECK(nothing.reduction[i] >= 0);
      CHECK(nothing.reduction[i] <= NODE_TYPE_DEPTH - 2);
    }
  }


  // ---- S236: the accumulator and its rounding ----------------------------
  //
  // Two things, held apart on purpose. The rounding rule is a function of one
  // integer and is asserted as one, at both sides of its own boundary and at
  // both signs. And the table's own unit is pinned against the scale, because a
  // mutant that scales the table and the terms differently is invisible to
  // every case that reads both through the probes: the expectation is computed
  // from src/search.cpp's own formula here rather than read off the engine, the
  // way tests/test_search_params.cpp computes it for the same reason.
  //
  // **A third thing was here and is gone.** S236's own candidate was a history
  // term carried in these ticks -- its sign, its scale and its clamp as a
  // function, and a node driven twice to show it moving a real reduction by
  // less than a ply, which S098 verdict 1's whole-ply form could not do. Two
  // verdicts read a walk and then a zero, the term left the tree and its cases
  // with it (DEC-231, DEC-213). What stays is the unit, which plays as the
  // whole-ply engine did. S237 and S238, the two steps that were to express a
  // fraction in it, both left on their H0s having moved whole plies.


  // Mutation: W01_round_bias_dropped -- the bias is not added before the shift,
  // so the accumulator floors at every setting and the parameter decides
  // nothing.
  //
  //   search: pruning and reduction guards
  //    the reduction's rounding is the bias added before the shift
  //   CHECK_EQ( plies_at(2 * scale + (scale - bias)), 3 )
  //   values: written at this step's own mutation pass, from the observed
  //   red and not from a prediction
  TEST_CASE("the reduction's rounding is the bias added before the shift")
  {
    const int scale = search_lmr_scale_probe();

    // A power of two, which is what lets the accumulator divide by shifting --
    // an exact floor at both signs where C's `/` truncates a negative sum
    // toward zero instead.
    REQUIRE(scale > 1);
    REQUIRE((scale & (scale - 1)) == 0);

    // The declared range is the scale's own at both ends: a scale that moved
    // without src/search_params.hpp moving fails here rather than in play.
    CHECK_EQ(declared_min("LmrRoundBias"), 0);
    CHECK_EQ(declared_max("LmrRoundBias"), scale - 1);

    // The default is inside it, and that is all this case says about the
    // default. Which value ships is pinned by `golden_defaults` in
    // tests/test_search_params.cpp, where every default is pinned (DEC-142),
    // and it is **not** the midpoint: round-to-nearest loses the mate in
    // "pruning does not hide a forced mate", so S236 ships the parent's
    // truncation and the step file records the six builds that decided it. An
    // assertion here that the default is scale / 2 would have been this case
    // pinning a seed it does not own.
    CHECK(declared_default("LmrRoundBias") >= declared_min("LmrRoundBias"));
    CHECK(declared_default("LmrRoundBias") <= declared_max("LmrRoundBias"));

    // The live value, which a tune build may have moved: every assertion below
    // is written against it, so the case is the rule and not the seed.
    const int bias = LMR_ROUND_BIAS;

    REQUIRE(bias >= 0);
    REQUIRE(bias < scale);

    // The probe sums the table and the node adjustment in ticks, so a node
    // adjustment of `-table` puts the sum exactly where this case wants it and
    // the table cell itself decides nothing.
    const int depth = 8;
    const int move_number = 8;
    const int table = search_lmr_reduction_ticks_probe(depth, move_number);

    auto plies_at = [&](int ticks) {
      return search_lmr_adjusted_reduction_probe(depth, move_number,
                                                 ticks - table);
    };

    // A whole number of plies is a whole number of plies at every bias in the
    // range, which is what makes the node terms survive the rounding.
    CHECK_EQ(plies_at(0), 0);
    CHECK_EQ(plies_at(2 * scale), 2);

    // The boundary itself. The sum the bias carries up to the next whole ply
    // sits `scale - bias` ticks above it, and one tick below that is still the
    // ply it started in.
    CHECK_EQ(plies_at(2 * scale + (scale - bias) - 1), 2);
    CHECK_EQ(plies_at(2 * scale + (scale - bias)), 3);

    // Negative sums floor and do not truncate toward zero. A PV node whose
    // table value is under LmrPv is the site that produces one, and a division
    // would answer 0 a tick below zero where the accumulator answers -1.
    CHECK_EQ(plies_at(-bias), 0);
    CHECK_EQ(plies_at(-bias - 1), -1);
    CHECK_EQ(plies_at(-bias - scale), -1);
    CHECK_EQ(plies_at(-bias - scale - 1), -2);

    // The table holds ticks of this same scale, computed here from
    // `build_lmr_table`'s own formula rather than read back through the probe:
    // a table built in one unit and summed in another is invisible to every
    // assertion above, since both ends of them come from the same table.
    for (int d = 1; d < 64; d += 7) {
      for (int m = 1; m < 64; m += 7) {
        const double r = (LMR_BASE / 100.0) +
                         (std::log(d) * std::log(m)) / (LMR_DIVISOR / 100.0);

        CHECK_EQ(search_lmr_reduction_ticks_probe(d, m),
                 static_cast<int>(r * scale));
      }
    }

    // And the ply-valued probe is that cell under this rule and nothing else,
    // which is what every older case in this suite reads.
    for (int d = 3; d <= 20; ++d) {
      for (int m = 4; m <= 40; ++m) {
        CHECK_EQ(search_lmr_reduction_probe(d, m),
                 (search_lmr_reduction_ticks_probe(d, m) + bias) / scale);
      }
    }
  }


  // Mutation: T07_site_first_child -- the first child is labelled the way
  // every later child is, so a PV node's own line is scouted as a CUT node.
  //
  //   search: pruning and reduction guards
  //    the node labels its first child by the first-child rule and the rest by
  //    the scout rule
  //   CHECK_EQ( node.child_is_pv[0], first.is_pv )
  //   values: CHECK_EQ( false, true )
  TEST_CASE_FIXTURE(node_type_drive_t,
                    "the node labels its first child by the first-child rule "
                    "and the rest by the scout rule")
  {
    // The rules as functions are held by the walk above; this is the other
    // half, that the three recursion sites apply them to the right children.
    // A site that used the wrong rule would be silent everywhere else -- the
    // suite would stay green and only the rating would move.
    for (node_type_t parent : {PV_NODE, CUT_NODE, ALL_NODE}) {
      const search_node_probe_t node = run(parent, 1, 0, nullptr);
      const node_type_t first = child_of(CHILD_FIRST, parent);
      const node_type_t later = child_of(CHILD_SCOUT, parent);

      CHECK_EQ(node.child_is_pv[0], first.is_pv);
      CHECK_EQ(node.child_cut_node[0], first.cut_node);

      for (int i = 1; i < node.move_count; ++i) {
        CHECK_EQ(node.child_is_pv[i], later.is_pv);
        CHECK_EQ(node.child_cut_node[i], later.cut_node);
      }
    }
  }


  // Mutation: T08_null_child_label -- the child after a null move keeps the
  // parent's own type instead of the opposite one.
  //
  //   search: pruning and reduction guards
  //    the child after a null move is labelled the type the parent is not
  //   CHECK_EQ( probe.null_child_cut_node, !parent_cut )
  //   values: CHECK_EQ( true, false )
  TEST_CASE_FIXTURE(guard_fixture_t,
                    "the child after a null move is labelled the type the "
                    "parent is not")
  {
    // The position "the node after a null move has no previous move to index"
    // drives -- both sides castled behind an untouched pawn wall, which is a
    // node the block passes at -- and the drive depth of every null-move case
    // above: the one depth at which the block's own
    // `depth - 1 - null_reduction >= 1` clears by exactly one ply.
    const std::string fen = "r4rk1/pppppppp/8/8/8/8/PPPPPPPP/R4RK1 b - - 4 5";

    // A CUT parent passes the move hoping to fail high, so the child is the
    // node it hopes will fail low -- an ALL node, which is Kannan's own
    // "candidate cutoff moves ... is an All-node". An ALL parent's null child
    // is a CUT node by "Children of All-nodes are Cut-nodes".
    for (bool parent_cut : {true, false}) {
      load(fen, 1);

      // The node's own static score since S114's second verdict;
      // ORDINARY_BETA's comment has why, and why it stayed.
      const int beta = evaluate(&game.board);

      require_null_move_preconditions(NULL_DRIVE_DEPTH, beta, PREV_MOVE);

      negamax_probed(beta - 1, beta, NULL_DRIVE_DEPTH, 1, &game, &state,
                     PREV_MOVE, false, parent_cut);

      REQUIRE(probe.null_move_made);

      CHECK_FALSE(probe.null_child_is_pv);
      CHECK_EQ(probe.null_child_cut_node, !parent_cut);
    }
  }
  // ---- S098 verdict 3: the depth the re-search runs at -------------------
  //
  // The rule is `lmr_research_depth` in src/search.cpp and it is a pure
  // function of five numbers the site has, so the five cases below hold it
  // through `search_lmr_research_depth_probe` before any of them looks at a
  // search: the one path it still has, the region that path actually fires in,
  // the base the margin is measured from, what it answers everywhere else, and
  // the strict inequality and the cap. The four cases after them hold the
  // **site**, and they are separate on purpose -- a recursion that stopped
  // consulting the rule would leave every function case green.
  //
  // **The shallower path left after the bisection's leg 1 read H1**
  // (`Elo 5.75 +/- 4.37` over 14510 games, against `Elo -9.97 +/- 7.56` for
  // the pair), so the arms these cases carried for it are gone and each one
  // now asserts a single configuration. Nothing was relaxed in the removal:
  // the arm that stayed is the arm this tree was already compiling.

  // A child depth with room above it: the deeper path lands on 7, the
  // reductions the census measured at real sites (1 to 6) all fit inside it,
  // and it is far enough from 1 that the lower bound is never what a check
  // here reads.
  static constexpr int RESEARCH_CHILD_DEPTH = 6;


  // Mutation: D01_deeper_inverted -- the deeper path fires where the reduced
  // score is *below* the fail-soft best by the margin.
  // Mutation: D03_deeper_guard_dropped -- the path fires at any reduction, the
  // bare form the published record measured negative.
  // Mutation: D06_deeper_two_plies -- the cap is raised and the path becomes
  // an even-deeper search.
  // Mutation: D11_cap_one_ply_low -- the cap is a ply low, so the path is
  // clamped away.
  //
  // Re-observed on the tree the shallower path left; the logs are under
  // .tuning/coord/S098v3_removal_mutlogs/.
  //
  //   search: pruning and reduction guards
  //    a re-search whose score clears the fail-soft best goes a ply deeper
  //   CHECK_EQ( search_lmr_research_depth_probe(RESEARCH_CHILD_DEPTH, 3,
  //   score, alpha, best), RESEARCH_CHILD_DEPTH + 1 )
  //   values: CHECK_EQ( 6, 7 )        D01, and D11 reads the same
  //   values: CHECK_EQ( 8, 7 )        D06
  //
  //   CHECK_EQ( search_lmr_research_depth_probe(RESEARCH_CHILD_DEPTH,
  //   LMR_DEEPER_MIN_REDUCTION - 1, score, alpha, best),
  //   RESEARCH_CHILD_DEPTH )
  //   values: CHECK_EQ( 7, 6 )        D03
  TEST_CASE(
      "a re-search whose score clears the fail-soft best goes a ply "
      "deeper")
  {
    // The rule's off value is `LmrDeeperMinReduction` at its range top -- above
    // every reduction the clamp to `[0, child_depth - 1]` admits -- and **not**
    // the margin at its own top, which the census measured still firing on
    // 2.86 % of sites. Without this guard the case asserts nothing there: the
    // rule returns `child_depth` and so would a wiring that read no condition
    // at all. It is also the red-first observation this case was written from.
    REQUIRE(LMR_DEEPER_MIN_REDUCTION <= 3);

    const int best = 0;
    const int alpha = 0;

    // One point over the deeper margin measured from the fail-soft best, which
    // is the whole of what the surviving path asks for.
    const int score = LMR_DEEPER_MARGIN + 1;

    REQUIRE(score > alpha);
    REQUIRE(score > best + LMR_DEEPER_MARGIN);

    CHECK_EQ(search_lmr_research_depth_probe(RESEARCH_CHILD_DEPTH, 3, score,
                                             alpha, best),
             RESEARCH_CHILD_DEPTH + 1);

    // The guard is the whole of what the published record separates -- the
    // bare form measured negative where the guarded form measured positive --
    // so a reduction below it re-searches at `child_depth` and no deeper on
    // the same numbers.
    REQUIRE(LMR_DEEPER_MIN_REDUCTION >= 2);

    CHECK_EQ(search_lmr_research_depth_probe(RESEARCH_CHILD_DEPTH,
                                             LMR_DEEPER_MIN_REDUCTION - 1,
                                             score, alpha, best),
             RESEARCH_CHILD_DEPTH);

    // And the margin is a threshold rather than a direction: a score exactly
    // on it does not clear it. The `if` is the rule's own precondition and not
    // a configuration guard -- a score at or below alpha is not a site.
    const int on_the_margin = best + LMR_DEEPER_MARGIN;

    if (on_the_margin > alpha) {
      CHECK_EQ(search_lmr_research_depth_probe(RESEARCH_CHILD_DEPTH, 3,
                                               on_the_margin, alpha, best),
               RESEARCH_CHILD_DEPTH);
    }
  }


  // Mutation: D01_deeper_inverted -- the deeper path fires where the score is
  // *below* the fail-soft best by the margin, which is every input this case
  // sweeps, so a rule that deepens here is exactly the inverted one.
  //
  // **This case is what the shallower path's own case became.** Until the
  // removal it carried two arms, one per configuration of `LmrShallowerMargin`;
  // the arm that survived is the arm this tree was already compiling, and it
  // says what the rule does with a score that does not clear the fail-soft
  // best -- **nothing**. The three mutants the other arm killed left with the
  // branch they broke (`D02`, `D04`, `D07`).
  //
  //   search: pruning and reduction guards
  //    a re-search that did not clear the fail-soft best is left at its own
  //    depth
  //   CHECK_EQ( search_lmr_research_depth_probe(RESEARCH_CHILD_DEPTH, 2,
  //   score, alpha, best), RESEARCH_CHILD_DEPTH )
  //   values: CHECK_EQ( 7, 6 )        D01
  //
  //   CHECK_EQ( search_lmr_research_depth_probe(RESEARCH_CHILD_DEPTH,
  //   reduction, swept, alpha, best), RESEARCH_CHILD_DEPTH )
  //   values: CHECK_EQ( 7, 6 )        D01
  TEST_CASE(
      "a re-search that did not clear the fail-soft best is left at its own "
      "depth")
  {
    // The margin has to be able to separate the two outcomes for this case to
    // read one of them; at 0 every score above the best clears it and there is
    // nothing left over to assert about.
    REQUIRE(LMR_DEEPER_MARGIN > 0);

    const int alpha = 0;
    const int score = alpha + 1;
    const int best = alpha;

    REQUIRE(score > alpha);
    REQUIRE_FALSE(score > best + LMR_DEEPER_MARGIN);

    CHECK_EQ(search_lmr_research_depth_probe(RESEARCH_CHILD_DEPTH, 2, score,
                                             alpha, best),
             RESEARCH_CHILD_DEPTH);

    // Swept over the reductions the census saw at real sites and over scores
    // from one point above alpha up to the margin itself, and **counted**, so
    // a sweep that stopped examining anything fails here rather than passing
    // quietly. The rule has one path left and it does not take any of these.
    int examined = 0;

    for (int reduction = 2; reduction <= 6; ++reduction) {
      for (int over_alpha : {1, 2, LMR_DEEPER_MARGIN, 200}) {
        const int swept = alpha + over_alpha;

        // Only where the deeper path does not take the site, so what is read
        // is the rule declining rather than the rule firing.
        if (swept > best + LMR_DEEPER_MARGIN) { continue; }

        CHECK_EQ(search_lmr_research_depth_probe(RESEARCH_CHILD_DEPTH,
                                                 reduction, swept, alpha, best),
                 RESEARCH_CHILD_DEPTH);
        examined++;
      }
    }

    REQUIRE(examined > 0);
  }


  // Mutation: D09_deeper_margin_off_alpha -- the deeper margin is measured
  // from the window instead of from the node's own best score so far, which is
  // the published re-basing undone.
  // Mutation: D01_deeper_inverted, D06_deeper_two_plies and
  // D11_cap_one_ply_low, which move the same answer for their own reasons.
  //
  //   search: pruning and reduction guards
  //    the deeper margin is measured from the fail-soft best and not from the
  //    window
  //   CHECK_EQ( search_lmr_research_depth_probe(RESEARCH_CHILD_DEPTH, 3,
  //   score, alpha, best), RESEARCH_CHILD_DEPTH + 1 )
  //   values: CHECK_EQ( 6, 7 )        D09, D01 and D11 read the same
  //   values: CHECK_EQ( 8, 7 )        D06
  TEST_CASE(
      "the deeper margin is measured from the fail-soft best and not "
      "from the window")
  {
    REQUIRE(LMR_DEEPER_MIN_REDUCTION <= 3);

    // The margin has to be able to separate the two bases at all: at 0 every
    // score above either of them clears the condition and the case reads
    // nothing.
    REQUIRE(LMR_DEEPER_MARGIN > 0);

    const int alpha = 0;

    // One point below alpha, which is the whole of the difference between the
    // two bases and is not a corner: `best` is at or below alpha at every site
    // the rule sees, since alpha is raised to the best score the moment one
    // beats it.
    const int best = alpha - 1;

    // Exactly on the deeper margin measured from the **window**, so a rule
    // reading alpha as its base does not clear it, while the shipped rule --
    // measuring from `best` -- clears it by the one point that separates the
    // two bases.
    const int score = alpha + LMR_DEEPER_MARGIN;

    REQUIRE(score > alpha);
    REQUIRE_FALSE(score > alpha + LMR_DEEPER_MARGIN);
    REQUIRE(score > best + LMR_DEEPER_MARGIN);

    CHECK_EQ(search_lmr_research_depth_probe(RESEARCH_CHILD_DEPTH, 3, score,
                                             alpha, best),
             RESEARCH_CHILD_DEPTH + 1);
  }


  // Mutation: D01_deeper_inverted, D06_deeper_two_plies,
  // D09_deeper_margin_off_alpha and D11_cap_one_ply_low -- each of them moves
  // what the rule answers over the region this case walks.
  //
  // **This case is what the precedence case became.** It was written for
  // `D05_precedence_swapped` and for the region where both paths could fire;
  // that region left with the shallower path and so did the mutant. What it
  // walks now is the same region under its own description, and it is the
  // region the surviving path actually fires in: the fail-soft best far below
  // the window, where a score that barely beat alpha still clears `best` by a
  // margin. The census measures that as 6.89 % of re-search sites, and it is
  // the whole reason the deeper path is reachable at a scout node at all.
  //
  //   search: pruning and reduction guards
  //    a score that barely beat alpha goes a ply deeper when the fail-soft
  //    best is far below it
  //   CHECK_EQ( search_lmr_research_depth_probe(RESEARCH_CHILD_DEPTH,
  //   reduction, score, alpha, low_best), RESEARCH_CHILD_DEPTH + 1 )
  //   values: CHECK_EQ( 6, 7 )        D01, D09 and D11 read the same
  //   values: CHECK_EQ( 8, 7 )        D06
  TEST_CASE(
      "a score that barely beat alpha goes a ply deeper when the fail-soft "
      "best is far below it")
  {
    REQUIRE(LMR_DEEPER_MIN_REDUCTION <= 3);

    const int alpha = 0;
    const int score = alpha + 1;

    // The region, and it is not a corner: at a scout node `best` is below
    // alpha at every site, because a zero-window node that raises alpha cuts
    // off instead of continuing, so this is what every node that has not yet
    // found a move looks like. A score one point over the window is the
    // weakest fail-high the site can hand over, and the rule deepens it
    // anyway, because what it measures against is what the node already has.
    const int best = alpha - (LMR_DEEPER_MARGIN + 100);

    REQUIRE(score > alpha);
    REQUIRE(score > best + LMR_DEEPER_MARGIN);
    REQUIRE_FALSE(score > alpha + LMR_DEEPER_MARGIN);

    int in_the_region = 0;

    for (int reduction = LMR_DEEPER_MIN_REDUCTION; reduction <= 6;
         ++reduction) {
      for (int under_alpha : {LMR_DEEPER_MARGIN + 1, LMR_DEEPER_MARGIN + 100,
                              LMR_DEEPER_MARGIN + 1000}) {
        const int low_best = alpha - under_alpha;

        // The region's defining pair, both read at this point rather than
        // argued from the one above: over the margin from `best`, under it
        // from the window.
        REQUIRE(score > low_best + LMR_DEEPER_MARGIN);
        REQUIRE_FALSE(score > alpha + LMR_DEEPER_MARGIN);

        CHECK_EQ(search_lmr_research_depth_probe(
                     RESEARCH_CHILD_DEPTH, reduction, score, alpha, low_best),
                 RESEARCH_CHILD_DEPTH + 1);
        in_the_region++;
      }
    }

    REQUIRE(in_the_region > 0);
  }


  // Mutation: D06_deeper_two_plies -- the cap is raised and the depth passes
  // it.
  //
  // **Three mutants this case used to kill left the registry with the branch
  // they broke.** `D04_shallower_guard_dropped` and `D07_shallower_two_plies`
  // were the strict inequality's, and `D10_floor_dropped` was the floor's:
  // with the shallower path gone the rule answers `child_depth` or
  // `child_depth + 1` and nothing else, so no input reaches either. The floor
  // clamp went with them and the corner that drove it went with the clamp; the
  // bound below stays because the rule still declares and asserts it, now as a
  // consequence of its own preconditions rather than as something a clamp has
  // to produce. It is a bound no mutant on the registry can move, and that is
  // said here rather than left for a reader to work out.
  //
  //   search: pruning and reduction guards
  //    the re-search depth stays inside its cap, floor and inequality
  //   CHECK( depth <= child_depth + 1 )
  //   values: CHECK( 3 <= 2 )         D06
  TEST_CASE("the re-search depth stays inside its cap, floor and inequality")
  {
    // The whole input domain the rule declares, and deliberately wider than
    // the one the engine reaches: the site clamps the reduction to
    // `[0, child_depth - 1]` and never asks for a reduction of 10 at a child
    // depth of 1, but the cap is what a later step moving that clamp runs
    // into, and an unreachable clamp is still a clamp somebody can reach. The
    // rule's own preconditions -- a child depth of at least 1, a reduction of
    // at least 1 and a score above alpha -- are respected because they are
    // what it asserts in the Debug build.
    int checked = 0;

    for (int child_depth = 1; child_depth <= 10; ++child_depth) {
      for (int reduction = 1; reduction <= 10; ++reduction) {
        for (int alpha : {-1000, 0, 1000}) {
          // One point over the window, two, one point over the margin the rule
          // reads, and far past everything: the four score classes the one
          // surviving condition can tell apart.
          for (int over_alpha : {1, 2, LMR_DEEPER_MARGIN + 1, 200}) {
            const int score = alpha + over_alpha;

            for (int best : {alpha - 1000, alpha - 1, alpha, score}) {
              const int depth = search_lmr_research_depth_probe(
                  child_depth, reduction, score, alpha, best);

              // The whole point of the rule: whatever it chooses, it is a
              // search the reduced one did not already do.
              CHECK(depth > child_depth - reduction);

              // The cap, and the lower bound the rule still declares.
              CHECK(depth <= child_depth + 1);
              CHECK(depth >= 1);

              checked++;
            }
          }
        }
      }
    }

    REQUIRE(checked > 0);
  }


  // Every re-search the probed node made, as the site recorded it, together
  // with the depth the **table** says that child was actually searched to.
  //
  // `table_depth` is the second oracle and it is the load-bearing one: the
  // probe records what the rule answered, so a recursion that computed the
  // answer and then searched at `child_depth` anyway would agree with itself
  // for ever. The child's own entry does not -- it is stored at the depth the
  // child ran at, and the table keeps the deeper entry within one search, so a
  // re-search that really went a ply deeper leaves an entry a ply deeper.
  struct research_site_t
  {
    int child_depth;
    int reduction;
    int depth;
    int score;
    int alpha;
    int best;
    int base;
    move_t move;
    int table_depth;
  };


  // The positions the two site cases below drive, read rather than pinned:
  // adocs/data/S024_census_positions.txt, this project's own self-play and the
  // same 400 the firing census drove, so nothing in either case is a number
  // read off a run (DEC-142) and the two are over the same board positions.
  //
  // Same reader as read_defender_set() above: skip blanks and comments, split
  // on tabs, the FEN is the third field.
  static std::vector<std::string> read_census_positions()
  {
    const std::string path = std::string(CHESSO_SOURCE_DIR) +
                             "/adocs/data/S024_census_positions.txt";

    std::ifstream file(path);
    REQUIRE_MESSAGE(file.good(), ("Cannot open " + path));

    std::vector<std::string> fens;
    std::string line;

    while (std::getline(file, line)) {
      if (line.empty() || line[0] == '#') { continue; }

      std::vector<std::string> field;
      std::istringstream stream(line);
      std::string cell;

      while (std::getline(stream, cell, '\t')) {
        field.push_back(cell);
      }

      if (field.size() >= 3) { fens.push_back(field[2]); }
    }

    return fens;
  }


  // Drives each position as a scout node over a sweep of alphas and collects
  // every re-search the probed node made.
  //
  // A sweep and not one window, and no hand-picked position: what these cases
  // need is a node where a **reduced** move beat alpha, and whether a given
  // window produces one is a property of the tree rather than something to
  // assert by hand. Sweeping alpha across the position's own score and taking
  // what comes back makes them self-deriving, and makes them fail loudly when
  // the rule stops firing, which is what they are for.
  //
  // A scout node because that is what the engine mostly searches and because
  // it is where the rule bites: a zero-window node that raises alpha cuts off
  // instead of continuing, so `best_so_far` sits at or below alpha at every
  // site and the deeper path is reachable at all.
  struct research_drive_t : guard_fixture_t
  {
    // Deep enough that the table's own reduction reaches 2 and 3 on the late
    // quiets -- the census measured `r >= 2` at about half of all re-search
    // sites -- and shallow enough that the whole sweep is under a second.
    static constexpr int DRIVE_DEPTH = 8;

    // How far down the file the sweep may go. Not a golden: the scan stops as
    // soon as it has what it was asked for, and this is only the point at
    // which "the rule never fired" is reported instead of searched for.
    static constexpr size_t POSITIONS = 30;

    int deeper = 0;
    int unchanged = 0;

    // Sites the rule sent **below** `child_depth`. It has had no way to do
    // that since the shallower path left, so this is the removal's own
    // invariant and the case at the foot of this block asserts it is 0 rather
    // than dropping the counter: a path that comes back is a path a count
    // catches.
    int shallower = 0;

    // `want_each` is the early stop and it waits for the one outcome the rule
    // still has. **Every case below asks for the whole file with `scan(0)`**,
    // which is what all three already read: until the removal the stop waited
    // for both outcomes and the shallower one never came, so the sweep ran to
    // the end anyway and every case saw the same 305 sites. Keeping that
    // population is the point -- S098 verdict 3's leg 1 briefly taught the
    // stop rule to skip an outcome the constants had switched off, which
    // ended the sweep at the third deeper site and left the case below reading
    // 24 sites where the file holds 305. A case whose reach moves with a
    // constant reads a different sample than the one it was written against.
    std::vector<research_site_t> scan(int want_each)
    {
      const std::vector<std::string> fens = read_census_positions();

      REQUIRE(fens.size() >= POSITIONS);

      std::vector<research_site_t> sites;

      for (size_t p = 0; p < POSITIONS; ++p) {
        for (int alpha = -500; alpha <= 500; alpha += 10) {
          load(fens[p], 1);

          negamax_probed(alpha, alpha + 1, DRIVE_DEPTH, 1, &game, &state, 0,
                         false, true);

          for (int k = 0; k < probe.move_count; ++k) {
            if (!probe.researched[k]) { continue; }

            // The child's own entry, read while the table this drive filled is
            // still standing. -1 where the child left none, which a case below
            // reports rather than passing over.
            int table_depth = -1;

            REQUIRE(make_move(&game, probe.moves[k]));

            const tt_entry_t* entry = tt_get_entry(&tt, &game.board);

            if (entry != nullptr) { table_depth = entry->depth; }

            unmake_move(&game);

            const research_site_t site = {DRIVE_DEPTH - 1,
                                          probe.reduction[k],
                                          probe.research_depth[k],
                                          probe.research_score[k],
                                          probe.research_alpha[k],
                                          probe.research_best[k],
                                          probe.research_base[k],
                                          probe.moves[k],
                                          table_depth};

            sites.push_back(site);

            if (site.depth == site.child_depth + 1) {
              deeper++;
            } else if (site.depth == site.child_depth - 1) {
              shallower++;
            } else {
              unchanged++;
            }
          }
        }

        if (want_each > 0 && deeper >= want_each) { break; }
      }

      return sites;
    }
  };


  // Mutation: D06_deeper_two_plies -- the cap is raised and the site's own
  // recorded depth passes it.
  //
  //   search: pruning and reduction guards
  //    the node re-searches at the depth the rule returns
  //   CHECK( site.depth <= site.child_depth + 1 )
  //   values: CHECK( 9 <= 8 )        D06
  //
  // **What this case cannot see, stated because it was measured.** It replays
  // the rule on the numbers the node recorded, so a *call site* that hands the
  // rule the wrong variable moves both sides of the comparison together and
  // reads as agreement. The Tier-1 check applied exactly that bug -- the call
  // passing `alpha` where the fail-soft best belongs -- and the whole fast
  // suite stayed green while the bench moved. The case after this one is what
  // answers it, and `research_base` exists for it.
  TEST_CASE_FIXTURE(research_drive_t,
                    "the node re-searches at the depth the rule returns")
  {
    const std::vector<research_site_t> sites = scan(0);

    REQUIRE_MESSAGE(!sites.empty(),
                    "no reduced move beat alpha anywhere in the sweep, so "
                    "nothing here is evidence about the re-search depth");

    for (const research_site_t& site : sites) {
      CHECK_EQ(site.depth, search_lmr_research_depth_probe(
                               site.child_depth, site.reduction, site.score,
                               site.alpha, site.base));

      CHECK(site.depth > site.child_depth - site.reduction);
      CHECK(site.depth <= site.child_depth + 1);
      CHECK(site.depth >= 1);
    }
  }


  // Mutation: D12_site_rebases_on_alpha -- the call hands the rule the node's
  // window where the fail-soft best belongs, which is the published re-basing
  // undone at the site instead of inside the rule.
  //
  //   search: pruning and reduction guards
  //    the node measures the deeper margin from its own fail-soft best
  //   CHECK_EQ( site.base, site.best )
  //   values: CHECK_EQ( -500, -504 )   D12
  TEST_CASE_FIXTURE(
      research_drive_t,
      "the node measures the deeper margin from its own fail-soft best")
  {
    // The two numbers are read from different places and that is the whole of
    // the case: `best` is `best_so_far` taken straight off the node, `base` is
    // what `lmr_research_depth` reports having measured the deeper margin
    // from. A replay cannot separate them -- it would feed the rule whichever
    // one the site recorded and agree with itself -- so the rule echoes its own
    // base back out and this compares the two.
    const std::vector<research_site_t> sites = scan(0);

    REQUIRE_MESSAGE(!sites.empty(),
                    "no reduced move beat alpha anywhere in the sweep, so "
                    "nothing here is evidence about the base");

    int separating = 0;

    for (const research_site_t& site : sites) {
      CHECK_EQ(site.base, site.best);

      // The precondition, counted rather than assumed: the case says nothing
      // at a site whose fail-soft best already equals its window, because the
      // wrong variable is then the right number. `best <= alpha` holds at every
      // site -- alpha is raised to the best score the moment one beats it -- so
      // what is needed is a site where it is strictly below.
      if (site.best != site.alpha) { separating++; }
    }

    REQUIRE_MESSAGE(separating > 0,
                    "every site in the sweep had its fail-soft best equal to "
                    "its window, so handing the rule either one would look the "
                    "same and this case establishes nothing");
  }


  // Mutation: D08_site_ignores_the_rule -- the recursion re-searches at
  // `child_depth` and the rule is computed and thrown away, which is the whole
  // step wired up and switched off in one line. **This case is the only one in
  // the suite that kills it**, on leg 1's tree as on verdict 3's.
  //
  // Mutation: D06_deeper_two_plies and D11_cap_one_ply_low, which stop the
  // site reaching `child_depth + 1` for their own reasons.
  //
  //   search: pruning and reduction guards
  //    a re-search that went a ply deeper left a table entry a ply deeper
  //   REQUIRE( witnessed > 0 )
  //   values: REQUIRE( 0 >  0 )       D06, D08 and D11
  TEST_CASE_FIXTURE(
      research_drive_t,
      "a re-search that went a ply deeper left a table entry a ply deeper")
  {
    // The probe is the node's own word and the table is the tree's, and only
    // the second one can say a recursion ignored the rule: a site that
    // computes the depth and then searches at `child_depth` anyway agrees with
    // every replay of itself. The child's entry does not agree -- it is stored
    // at the depth the child ran at, and the table keeps the deeper entry
    // within one search ("within one search the deeper entry keeps the slot"),
    // so the only way an entry reaches `child_depth + 1` is a search that ran
    // there.
    REQUIRE(LMR_DEEPER_MIN_REDUCTION <= 6);

    // **The whole file and not an early stop**, because the aggregate below is
    // a statement about a population and an early stop makes the population a
    // property of the constants: at `scan(3)` this case read 24 sites where
    // the file holds 305, and `24 > 0` is not the claim `303 > 2` is. Every
    // configuration reads the same 305.
    const std::vector<research_site_t> sites = scan(0);

    int witnessed = 0;
    int entryless = 0;
    int deep_enough = 0;
    int short_entry = 0;

    for (const research_site_t& site : sites) {
      if (site.table_depth < 0) {
        entryless++;
        continue;
      }

      // The child's entry is at least the depth the rule asked for, which is
      // what a child that searched and stored leaves behind. It can be deeper
      // -- the full-window re-search below, or a transposition -- and that is
      // not what this case is about.
      if (site.table_depth >= site.depth) {
        deep_enough++;
      } else {
        short_entry++;
      }

      if (site.depth == site.child_depth + 1 &&
          site.table_depth >= site.child_depth + 1) {
        witnessed++;
      }
    }

    // **The one assertion here, and the only one the table can carry.** A
    // site that re-searched at `child_depth + 1` and left an entry that deep
    // is a recursion that used the rule's answer: the probe is the node's own
    // word and would agree with itself for ever, and `negamax_at` stores at
    // the depth it ran at, so no other search in this drive can put an entry
    // there. Without such a site the case says nothing at all.
    REQUIRE_MESSAGE(witnessed > 0,
                    "no re-search in the sweep went a ply deeper, so the table "
                    "says nothing here about whether the site reads the rule");

    // **Two blind classes, counted rather than asserted away, and the second
    // one was found by S098 verdict 3's leg 1.** A node returns without
    // storing on several paths -- a null-move cutoff returns `null_score`, a
    // reverse-futility cutoff returns `static_eval - margin`, a draw returns
    // `DRAW_SCORE`, a table answer returns `tt_score`, and `negamax_at`
    // reaches its one store only past its move loop -- so a child the rule
    // re-searched at depth d can leave the slot exactly as it was. When the
    // slot was empty that is `entryless`; when the reduced search's own entry
    // was already in it, the slot reads **below** d, which is `short_entry`:
    // `tt_store_entry` is depth-preferred inside one search, so nothing
    // shallower overwrote anything and what is left is the entry the reduced
    // search wrote before the re-search declined to store over it.
    //
    // **The two sites of 305 this tree has are exactly that**, instrumented
    // rather than inferred: both read `child_depth 7, reduction 3, depth 7,
    // table_depth 4`, so both are *unchanged* sites -- the rule asked for
    // `child_depth`, the re-search ran there and returned through one of the
    // early exits above without storing, and the reduced search's depth-4
    // entry stayed. Neither is the site disobeying the rule, and neither can
    // be told apart from one that did **from here**. That is why the per-site
    // `table_depth >= depth` over all sites was retired: it is a claim the
    // engine does not make, not a claim that was inconvenient. What replaces
    // it is the population statement, over the whole file so that its reach
    // does not move with a constant.
    CHECK(deep_enough > short_entry + entryless);

    MESSAGE("re-search sites: " << sites.size() << ", entry at the rule's "
                                << "depth or deeper " << deep_enough
                                << ", shallower entry " << short_entry
                                << ", no child entry " << entryless);
  }


  // Mutation: D11_cap_one_ply_low -- the deeper path is clamped away and stops
  // reaching a real search at all.
  // Mutation: D06_deeper_two_plies -- the site lands two plies deeper, which
  // is neither of the two outcomes this case classifies.
  //
  //   search: pruning and reduction guards
  //    every re-search depth the rule admits is reached in a real search
  //   REQUIRE( deeper > 0 )
  //   values: REQUIRE( 0 >  0 )       D06 and D11
  //
  //   CHECK_EQ( site.depth, site.child_depth )
  //   values: CHECK_EQ( 9, 7 )        D06
  TEST_CASE_FIXTURE(research_drive_t,
                    "every re-search depth the rule admits is reached in a "
                    "real search")
  {
    // The bound the counts below are read against: the largest reduction the
    // census saw at a real site. At `LmrDeeperMinReduction`'s range top -- the
    // rule's off value -- every re-search runs at `child_depth`, which is the
    // inert-by-rebuild property the bisection rested on, and this case would
    // then be reading a rule that fires nowhere.
    REQUIRE(LMR_DEEPER_MIN_REDUCTION <= 6);

    const std::vector<research_site_t> sites = scan(0);

    REQUIRE_MESSAGE(!sites.empty(),
                    "no reduced move beat alpha anywhere in the sweep, so "
                    "nothing here is evidence about the re-search depth");

    for (const research_site_t& site : sites) {
      if (site.depth == site.child_depth + 1) {
        // The guard, read off the site rather than off the rule.
        CHECK(site.reduction >= LMR_DEEPER_MIN_REDUCTION);
      } else {
        // The only other answer the rule has. A site below `child_depth` fails
        // here and is counted as `shallower` below, which is the same
        // statement read from its other end.
        CHECK_EQ(site.depth, site.child_depth);
      }
    }

    // The path the rule admits reaches a real search. A rule that fires
    // nowhere is one an SPRT would price at exactly zero for a reason that is
    // not the technique, which is what verdict 1 cost the plan (DEC-212,
    // DEC-214) -- so the one path this engine ships is asserted to fire, and
    // the one it removed is asserted to fire **nowhere**, which is the other
    // half of the same rule and just as measurable.
    REQUIRE(deeper > 0);
    CHECK_EQ(shallower, 0);
    CHECK(unchanged >= 0);

    MESSAGE("re-search sites by outcome: deeper " << deeper << ", unchanged "
                                                  << unchanged << ", shallower "
                                                  << shallower);
  }


  // ----------------------------------------------------------------------
  // SINGULAR EXTENSION AND MULTICUT, S097. One verification search and the
  // two answers it gives: the table move extended where every alternative
  // fails below a window under the entry's score, and the multicut where one
  // of them clears it instead. Each is its own verdict and its own default --
  // `SeExtend` and `SeMultiCut`, both 1 since verdict 2 -- and each has a case
  // in the tune build that drives its off value, because a compiled constant
  // cannot be moved by a case in the build that folds it away (DEC-118).
  // ----------------------------------------------------------------------

  // The position every drive of the block runs at, and the same one "reverse
  // futility does not fire above its depth bound" uses for the same reason.
  // Four blocked pawn pairs two files apart and the two kings: from a tool
  // (CLAUDE.md), python-chess reports `is_valid() True`, `is_check() False`
  // and 5 legal moves, all of them king moves. No pawn can advance and none
  // can capture, on either side, ever.
  //
  // That is what makes a node at `SeMinDepth` affordable in a suite the gate
  // runs. Five quiet moves per node, no capture anywhere below so quiescence
  // stands pat immediately, and a king that walks back to a square it came
  // from repeats a position the search has already been at -- which
  // negamax_at() answers with DRAW_SCORE above the probe, the search and the
  // store alike, for every position **inside** the tree. The drive position
  // itself is the one exception and it is the engine's own rule, not this
  // fixture's: `classify_repetition` counts the root's own entry as pre-root,
  // so the first return to it is searched and any later one is a draw.
  static const std::string SE_DRIVE_POS =
      "4k3/8/8/p1p1p1p1/P1P1P1P1/8/8/4K3 w - - 0 1";

  // A ceiling on the drives, so a rule that stopped bounding the tree fails
  // loudly instead of hanging the suite. Every case asserts `!state.aborted`
  // after its drive, which is what makes this a safety net and not a setting:
  // a drive that reaches it is a red case and not a shorter measurement.
  static constexpr uint64_t SE_DRIVE_NODE_LIMIT = 5000000;

  // What the table has to say about this position for the block to fire, as
  // three numbers a case can deny one of at a time.
  struct se_plant_t
  {
    int entry_depth;
    ::node_type_t type;
    int score;
  };

  // One drive of the singular-extension block at SE_DRIVE_POS.
  //
  // Every number is derived from the parameters rather than written out: a fit
  // that moves `SeMinDepth` moves the drive with it, where a literal would
  // leave a case that silently stops verifying anything and goes on passing.
  struct se_drive_t : guard_fixture_t
  {
    // The node's own remaining depth: the shallowest one the block admits, so
    // the drive is the cheapest node that can verify at all.
    static int node_depth() { return SE_MIN_DEPTH; }

    // The shallowest entry the depth margin still accepts, and one ply below
    // it. Both are entries this node cannot take a cutoff from --
    // `tt_entry_answers` wants `entry->depth >= depth` -- which is what makes
    // the block, and not the table, what the drive observes.
    static int deep_enough() { return SE_MIN_DEPTH - SE_TT_DEPTH_MARGIN; }
    static int too_shallow() { return deep_enough() - 1; }

    // The window the block derives from an entry saying `score`.
    static int singular_beta_for(int score)
    { return score - SE_MARGIN_PER_DEPTH * node_depth(); }

    // The move planted as the entry's, which is the move the block is about.
    // A king step this position really has, through the generator: a move
    // built by hand carries the flags the test expected rather than the ones
    // the generator emits.
    move_t table_move = 0;

    // What the drive's node returned. The probe records what the node decided
    // and not what it answered with, and the multicut is a rule whose whole
    // effect is the value that comes back -- returning `singular_beta` where
    // the fail-soft score was meant is a bound in place of a score, which no
    // field of the probe can see. S097 verdict 2.
    int last_score = 0;

    // `is_pv` is the drive's own and defaults to the label every case before
    // verdict 2 used, so the fifteen of them are unchanged by its arrival. The
    // multicut's PV gate is the one rule here that needs the other label.
    search_node_probe_t run(size_t ply,
                            const se_plant_t& plant,
                            int alpha,
                            int beta,
                            move_t excluded,
                            bool is_pv = false)
    {
      load(SE_DRIVE_POS, static_cast<int>(ply));

      REQUIRE(!is_check(&game));

      table_move = quiet_move(&game, e1, e2);

      REQUIRE(table_move != 0);

      tt_store_entry(&tt, &game.board, plant.entry_depth, plant.score,
                     plant.type, table_move);

      // The precondition every case rests on, established in the same sequence
      // as the drive and not in one that might not be what the node reads.
      const tt_entry_t* planted = tt_get_entry(&tt, &game.board);

      REQUIRE_MESSAGE(planted != nullptr,
                      "the planted entry is not in the table, so this drive is "
                      "about a node the table has nothing for");
      REQUIRE_EQ(planted->best_move, table_move);
      REQUIRE_EQ(planted->depth, plant.entry_depth);

      // The entry orders this node and never answers it, at every plant these
      // cases use. Without this a case reading `se_verified` false would be
      // reading a node that returned before the block.
      REQUIRE(plant.entry_depth < node_depth());

      // The rest of the block's conditions, so each case denies exactly one.
      // `ply` and the entry's own fields are the case's to choose; these two
      // are properties of the drive.
      REQUIRE(node_depth() >= SE_MIN_DEPTH);
      REQUIRE(static_cast<int>(ply) < SE_PLY_FACTOR * node_depth());

      // What search() does at the root, written here because a drive that
      // calls negamax() directly does not go through it. `load_FEN` leaves the
      // history empty, so this is 0 either way and the drive is not changed by
      // it; what it buys is that the repetition rule this node searches under
      // is the one the engine searches under, whatever a later fixture loads.
      state.root_history_size = game.history.size;
      state.node_limit = SE_DRIVE_NODE_LIMIT;

      last_score = negamax_probed(alpha, beta, node_depth(), ply, &game, &state,
                                  0, is_pv, false, excluded);

      REQUIRE_MESSAGE(!state.aborted,
                      "the drive hit its node ceiling, so nothing it recorded "
                      "is evidence about the block");

      return probe;
    }
  };

  // An entry score far above anything this position can produce, so every
  // alternative fails below the window the block derives from it and the table
  // move is singular. The fortress evaluates near zero and every line in it is
  // a draw, so the verification comes back at DRAW_SCORE.
  static constexpr int SE_SINGULAR_SCORE = 500;

  // And one far below it, so an alternative clears the window instead and the
  // verification fails high -- the multicut's own precondition.
  static constexpr int SE_NOT_SINGULAR_SCORE = -500;

  // A window inside the mate band, for the reason "search: pruning and
  // reduction guards" already drives the node-type cases with one: it switches
  // the shallow-depth block, the null move and reverse futility off at this
  // node **and in its whole subtree**, because every one of them requires
  // `beta < MATE_MIN`. Nothing beats an alpha of MATE_MIN short of a forced
  // mate, so the node runs its whole move loop and the depth recorded per move
  // is the one the block decided on rather than one a pruned sibling moved.
  //
  // The verification search below is not affected: its window is derived from
  // the entry's score, so the rules are live inside it -- which is what S097
  // section 5 asks for, the quiet tail pruned there as it is everywhere else.
  static constexpr int SE_BAND_ALPHA = MATE_MIN_LOCAL;
  static constexpr int SE_BAND_BETA = MATE_MIN_LOCAL + 1;


  // Mutation: E01_extension_on_every_move, E03_extension_dropped,
  // E13_verification_depth_full, E14_singular_beta_sign.
  //
  //   search: pruning and reduction guards
  //    the extension lands on the table move and on no other
  //   REQUIRE_EQ( probe.child_depth[k], se_drive_t::node_depth() - 1 )
  TEST_CASE_FIXTURE(se_drive_t,
                    "the extension lands on the table move and on no other")
  {
    const se_plant_t plant = {deep_enough(), TT_BETA_NODE, SE_SINGULAR_SCORE};
    const search_node_probe_t record =
        run(1, plant, SE_BAND_ALPHA, SE_BAND_BETA, 0);

    // The block ran, and it ran on the window the entry's score and the margin
    // define -- the form is the assertion, so a sign slip or a margin read at
    // the wrong depth fails here rather than costing rating quietly.
    REQUIRE(record.se_verified);
    REQUIRE_EQ(record.se_singular_beta, singular_beta_for(SE_SINGULAR_SCORE));
    REQUIRE_EQ(record.se_vdepth, (node_depth() - 1) / 2);

    // ... and it came back below that window, which is what "singular" is.
    REQUIRE(record.se_vscore < record.se_singular_beta);
    REQUIRE(record.se_extended);

    // The whole of the extension, read off the site: the table move's child
    // was searched a ply deeper than the node's own remaining depth allows,
    // and every other move's was not. A ply landing on the wrong move is
    // silent -- no crash, no wrong node count, only rating -- which is why the
    // depth per move is recorded rather than inferred from the tree.
    REQUIRE(record.move_count > 1);

    int extended = 0;

    for (int k = 0; k < record.move_count; ++k) {
      if (record.moves[k] == table_move) {
        REQUIRE_EQ(record.child_depth[k], node_depth());
        extended++;
      } else {
        REQUIRE_EQ(record.child_depth[k], node_depth() - 1);
      }
    }

    REQUIRE_EQ(extended, 1);
  }


  // Mutation: E02_extension_condition_inverted.
  //
  //   search: pruning and reduction guards
  //    a verification that fails high extends nothing
  //   REQUIRE( !record.se_extended )
  //   values: REQUIRE( false )
  TEST_CASE_FIXTURE(se_drive_t,
                    "a verification that fails high extends nothing")
  {
    const se_plant_t plant = {deep_enough(), TT_BETA_NODE,
                              SE_NOT_SINGULAR_SCORE};
    const search_node_probe_t record =
        run(1, plant, SE_BAND_ALPHA, SE_BAND_BETA, 0);

    // The precondition, and it is the inverse of the case above: an
    // alternative reached the window, so nothing here is singular.
    REQUIRE(record.se_verified);
    REQUIRE(record.se_vscore >= record.se_singular_beta);

    REQUIRE(!record.se_extended);

    for (int k = 0; k < record.move_count; ++k) {
      REQUIRE_EQ(record.child_depth[k], node_depth() - 1);
    }
  }


  // The node's own beta, set below the entry's score so that the verification
  // search's own answer clears it. Every other drive in this block runs at
  // `SE_BAND_BETA`, a mate distance, and the multicut wants `vscore >= beta`,
  // so it cannot fire under any of them at either value of the switch -- which
  // is why verdict 2's flip leaves every other case in this block reading
  // exactly what it read before.
  static constexpr int SE_MULTICUT_BETA = SE_NOT_SINGULAR_SCORE - 100;

  // And the same drive's beta moved into the **negative** mate band, which is
  // the one guard of the rule no other window here can deny. `SE_BAND_BETA` is
  // the positive band and `SE_MULTICUT_BETA` is an ordinary number; a node
  // whose beta sits at or below `-MATE_MIN` is a node inside a mate proof as
  // the defender, where every score clears beta and a reduced search's word is
  // exactly what must not end it (S165). The edge itself is the value that
  // denies the guard, because the guard is a strict `beta > -MATE_MIN`.
  static constexpr int SE_DEFENDER_BETA = -MATE_MIN_LOCAL;


  // THE MULTICUT ITSELF, S097 verdict 2, and the direct guard case DEC-141
  // clause 2 asks of a new pruning rule. Every condition is established at the
  // drive rather than assumed, and what is read back is the whole of the rule:
  // the verification failed high at or above this node's own beta, the node
  // returned without searching a move, and the value that left it is the
  // **fail-soft score the verification found** and never `singular_beta`, the
  // bound the window was set to.
  //
  // The two choices this project made where the published record is silent are
  // both pinned here (DEC-221, and the step file records them): the fail-soft
  // score rather than the bound, and no firing at a PV node. The drive asserts
  // the score and the bound are different numbers, so "never `singular_beta`"
  // is a claim about the rule and not about two values that coincide.
  //
  // Three legs, one per thing the rule never does, and the third is the only
  // guard of the block a window can deny at this fortress. The guard on the
  // **returned value** -- never a mate-range score -- is not pinned here: this
  // drive asserts the verification's score is outside the band rather than
  // assuming it, which is what makes the first two legs about the rule, but a
  // drive whose scores sit there cannot show what that guard refuses. What
  // holds it is the case below, S243's, with the mined row in "pruning does
  // not hide a forced mate" as a second witness, and its mutant is E21.
  //
  // Mutation: E20_multicut_returns_singular_beta,
  // E22_multicut_pv_gate_dropped, E23_multicut_defender_beta_gate_dropped.
  //
  //   search: pruning and reduction guards
  //    the multicut returns the verification's score and searches nothing
  //   REQUIRE( record.se_multicut )
  TEST_CASE_FIXTURE(se_drive_t,
                    "the multicut returns the verification's score and "
                    "searches nothing")
  {
    // The default this case is written for, stated rather than assumed: at 0
    // the release build folds the branch away and there is no rule to drive.
    REQUIRE_EQ(SE_MULTICUT, 1);

    const se_plant_t plant = {deep_enough(), TT_BETA_NODE,
                              SE_NOT_SINGULAR_SCORE};
    const search_node_probe_t record =
        run(1, plant, SE_MULTICUT_BETA - 1, SE_MULTICUT_BETA, 0);

    // Every condition of the rule, read off the drive.
    REQUIRE(record.se_verified);
    REQUIRE(record.se_vscore >= record.se_singular_beta);
    REQUIRE(record.se_vscore >= SE_MULTICUT_BETA);
    REQUIRE(record.se_vscore < MATE_MIN_LOCAL);
    REQUIRE(record.se_vscore > -MATE_MIN_LOCAL);
    REQUIRE(SE_MULTICUT_BETA > -MATE_MIN_LOCAL);

    REQUIRE(record.se_multicut);

    // The whole point of a cutoff, and the half a returned score cannot show:
    // the node answered without searching a move. `move_count` counts searched
    // moves, so 0 is a move loop never reached and not a loop that found
    // nothing.
    REQUIRE_EQ(record.move_count, 0);

    // What the node answered with. The bound and the score are different
    // numbers at this drive, and that is asserted **first**: without it the
    // two lines below would both hold at a drive where the rule returned the
    // bound, and "never `singular_beta`" would be a tautology rather than a
    // claim. It is also the line that reddens, and says why, if a later tree
    // makes the verification come back at exactly its own window here -- a
    // reason that is not the rule, and one a reader should be told about at
    // the site rather than left to find.
    REQUIRE(record.se_vscore != record.se_singular_beta);
    REQUIRE_EQ(last_score, record.se_vscore);
    REQUIRE(last_score != record.se_singular_beta);

    // And it left the node outside the mate band, which is the property the
    // guard exists for: a reduced search is the instrument that misses a mate
    // and a mate score out of one is a distance nothing proved.
    REQUIRE(last_score < MATE_MIN_LOCAL);
    REQUIRE(last_score > -MATE_MIN_LOCAL);

    // THE PV GATE, the same drive relabelled and nothing else changed, so what
    // this leg denies is the node's type alone. A PV node's line is reported
    // and played, and a score no move was searched for is not a line.
    const search_node_probe_t pv =
        run(1, plant, SE_MULTICUT_BETA - 1, SE_MULTICUT_BETA, 0, true);

    REQUIRE(pv.se_verified);
    REQUIRE(pv.se_vscore >= pv.se_singular_beta);
    REQUIRE(pv.se_vscore >= SE_MULTICUT_BETA);
    REQUIRE(pv.se_vscore < MATE_MIN_LOCAL);
    REQUIRE(pv.se_vscore > -MATE_MIN_LOCAL);

    REQUIRE(!pv.se_multicut);
    REQUIRE(pv.move_count > 0);

    // THE DEFENDER'S BETA, S165's guard on this rule, and the third thing the
    // multicut never does. The same plant and the same fortress with the
    // node's window moved into the negative mate band: the node is then inside
    // a mate proof as the defender, every score it can produce clears beta,
    // and a reduced search's fail-high says nothing about whether the mate is
    // held. Every other condition still holds -- the verification ran, failed
    // high, cleared this beta easily and is itself nowhere near the band --
    // so what this leg denies is `beta > -MATE_MIN` and nothing else.
    //
    // The edge is the value that denies it, the guard being a strict `>`, and
    // the drive asserts that rather than assuming it.
    const search_node_probe_t defender =
        run(1, plant, SE_DEFENDER_BETA - 1, SE_DEFENDER_BETA, 0);

    REQUIRE(SE_DEFENDER_BETA <= -MATE_MIN_LOCAL);

    REQUIRE(defender.se_verified);
    REQUIRE(defender.se_vscore >= defender.se_singular_beta);
    REQUIRE(defender.se_vscore >= SE_DEFENDER_BETA);
    REQUIRE(defender.se_vscore < MATE_MIN_LOCAL);
    REQUIRE(defender.se_vscore > -MATE_MIN_LOCAL);

    REQUIRE(!defender.se_multicut);
    REQUIRE(defender.move_count > 0);
  }


  // THE MULTICUT'S MATE BAND, S243: the guard on the value the node hands
  // back, driven directly, where the case above could only assert that its
  // drive's scores sit outside the band. A half-depth search under a window
  // below the entry's score is the instrument that misses mates, so a mate
  // distance out of one is a distance nothing proved, and the rule never ends
  // a node on one. Until this case the guard was held by a mined row alone
  // (DEC-238), which moved with the tree at three rebases in a row; that row
  // stays in "pruning does not hide a forced mate" as a second witness.
  //
  // The position, from tools and not from the board (CLAUDE.md): python-chess
  // reports `is_valid()` True, `is_check()` False, 17 legal moves, no capture
  // and no promotion, and a1a8 -- Ra8 -- checkmate; stockfish at depth 20
  // through python-chess reports **`#+1`, pv a1a8**, and over all 17 root
  // moves (multipv) no other mate. g1f1, the table move planted below, is
  // legal and neither check nor mate. `.tuning/coord/S243_logs/oracle.py`
  // asked both and `oracle_candidate1.txt` is what they answered. No capture
  // means ProbCut has nothing to try, and a drive at ply 1 with no previous
  // move has neither reverse futility nor the null move, so nothing above the
  // singular block ends the node first -- `se_verified` is what shows it.
  static const std::string SE_MATE_DRIVE_POS =
      "6k1/5ppp/8/8/8/8/8/R5K1 w - - 0 1";

  // An entry score whose derived window no move but the mate can reach here,
  // so every alternative the verification searches fails low under it and its
  // one fail-high is Ra8. The case asserts that rather than trusting it: the
  // value that comes back must be the mate itself, so an alternative that
  // reached the window instead would fail the case at its precondition, and
  // loudly. Below the mate band by a margin, because the block refuses an
  // entry score inside it.
  static constexpr int SE_MATE_WINDOW_SCORE = 3000;

  struct se_mate_drive_t : guard_fixture_t
  {
    // The shallowest node the block admits and the shallowest entry its depth
    // margin accepts, as se_drive_t derives them, so a refit moves this drive
    // with the rest.
    static int node_depth() { return SE_MIN_DEPTH; }
    static int entry_depth() { return SE_MIN_DEPTH - SE_TT_DEPTH_MARGIN; }

    move_t table_move = 0;
    move_t mating_move = 0;
    int last_score = 0;

    search_node_probe_t run(size_t ply, int beta)
    {
      load(SE_MATE_DRIVE_POS, static_cast<int>(ply));

      REQUIRE(!is_check(&game));

      table_move = quiet_move(&game, g1, f1);
      mating_move = quiet_move(&game, a1, a8);

      REQUIRE(table_move != 0);
      REQUIRE(mating_move != 0);

      // The mate, by the engine's own rules as well as the tools': after Ra8
      // the side to move is in check and has no legal reply.
      {
        REQUIRE(make_move(&game, mating_move));

        move_t replies[MAX_MOVES];
        const bool mated = is_check(&game) && legal_moves(&game, replies) == 0;

        unmake_move(&game);

        REQUIRE(mated);
      }

      tt_store_entry(&tt, &game.board, entry_depth(), SE_MATE_WINDOW_SCORE,
                     TT_BETA_NODE, table_move);

      const tt_entry_t* planted = tt_get_entry(&tt, &game.board);

      REQUIRE(planted != nullptr);
      REQUIRE_EQ(planted->best_move, table_move);
      REQUIRE_EQ(planted->depth, entry_depth());

      // The entry orders the node and never answers it, as in se_drive_t.
      REQUIRE(entry_depth() < node_depth());
      REQUIRE(static_cast<int>(ply) < SE_PLY_FACTOR * node_depth());

      state.root_history_size = game.history.size;
      state.node_limit = SE_DRIVE_NODE_LIMIT;

      last_score = negamax_probed(beta - 1, beta, node_depth(), ply, &game,
                                  &state, 0, false, false, 0);

      REQUIRE_MESSAGE(!state.aborted,
                      "the drive hit its node ceiling, so nothing it recorded "
                      "is evidence about the block");

      return probe;
    }
  };


  // Every condition of the multicut is established at the drive but the one
  // this case is about, so a node that goes on to search does so because the
  // value is a mate: the verification ran and failed high, cleared this
  // node's own beta, the node is not a PV node and its beta is not a defender's
  // -- and what came back is **mate in one, Ra8, delivered one ply below this
  // node**. MATE_MAX - (ply + 1) is negamax_at()'s own arithmetic, a mated
  // node at ply p scoring -(MATE_MAX - p), and not a number read off a run;
  // the drive reads the same value back.
  //
  // Mutation: E21_multicut_mate_band_gate_dropped.
  //
  //   search: pruning and reduction guards
  //    the multicut never ends a node on a mate from its verification
  //   CHECK( last_score < MATE_MIN_LOCAL )
  //   REQUIRE( !record.se_multicut )
  TEST_CASE_FIXTURE(se_mate_drive_t,
                    "the multicut never ends a node on a mate from its "
                    "verification")
  {
    REQUIRE_EQ(SE_MULTICUT, 1);

    const size_t ply = 1;
    const search_node_probe_t record = run(ply, SE_MULTICUT_BETA);

    REQUIRE(record.se_verified);
    REQUIRE_EQ(record.se_singular_beta,
               SE_MATE_WINDOW_SCORE - SE_MARGIN_PER_DEPTH * node_depth());
    REQUIRE_EQ(record.se_vdepth, (node_depth() - 1) / 2);
    REQUIRE(record.se_vscore >= record.se_singular_beta);
    REQUIRE(record.se_vscore >= SE_MULTICUT_BETA);
    REQUIRE(SE_MULTICUT_BETA > -MATE_MIN_LOCAL);

    // The value, named: the mate the verification found, inside the band.
    REQUIRE_EQ(record.se_vscore, MATE_MAX_LOCAL - static_cast<int>(ply + 1));
    REQUIRE(record.se_vscore >= MATE_MIN_LOCAL);

    // THE GUARD, in the accepts' own words: the node does not return the
    // verification's mate. The node's own search is a zero window at
    // `SE_MULTICUT_BETA` and fails high on its first move, the table move,
    // with a centipawn score (-345 on the tree this was written on, read once
    // and not asserted), so a mate coming back from this drive can only be the
    // verification's -- under E21 it is exactly that, 48998. A CHECK and not a
    // REQUIRE, so the branch below is still read when this fails: were a later
    // tree to make the node's own search reach Ra8 first, a proved mate, this
    // line would redden alone, and the branch is what tells the two apart.
    CHECK(last_score < MATE_MIN_LOCAL);

    // And the branch: the rule did not fire, and the node searched its own
    // moves instead.
    REQUIRE(!record.se_multicut);
    REQUIRE(record.move_count > 0);
  }


#ifdef CHESSO_TUNE
  // THE EXTENSION'S OWN OFF VALUE, DEC-215 clause 2, and the only build that
  // can drive it. `SeExtend` is a compiled constant in the release build, so a
  // case there cannot turn the block off; in the tune build it is a variable
  // and `search_param_set` is the setter the tuner uses. Both builds run this
  // file and the gate runs both builds (DEC-118), so the switch is held by a
  // case in the one build that can hold it and by a bench equality in the one
  // that cannot: the tune build at `SeExtend` 0 prints the parent commit's
  // total with all eight `bestmove` replies identical.
  //
  // The restorer is not decoration. doctest runs the cases of a binary in one
  // process, so a parameter left at 0 by a failing assertion would silently
  // switch the feature off for every case after this one.
  //
  // Mutation: E18_extend_switch_inverted -- the gate reads `SE_EXTEND == 0`,
  // so the block runs at the off value and not at the on one. Killed in the
  // release build by "the extension lands on the table move and on no other",
  // which is why the mutant is written against the gate and not against this
  // case.
  TEST_CASE_FIXTURE(se_drive_t, "the extension does not run at its off value")
  {
    struct restore_t
    {
      ~restore_t() { search_param_set("SeExtend", 1); }
    } restore;

    const se_plant_t plant = {deep_enough(), TT_BETA_NODE, SE_SINGULAR_SCORE};

    // The control: at the shipped value this exact drive verifies and extends,
    // so what the drive below denies is the switch and nothing else.
    REQUIRE_EQ(SE_EXTEND, 1);

    const search_node_probe_t on =
        run(1, plant, SE_BAND_ALPHA, SE_BAND_BETA, 0);

    REQUIRE(on.se_verified);
    REQUIRE(on.se_extended);

    REQUIRE(search_param_set("SeExtend", 0));
    REQUIRE_EQ(SE_EXTEND, 0);

    const search_node_probe_t off =
        run(1, plant, SE_BAND_ALPHA, SE_BAND_BETA, 0);

    REQUIRE(!off.se_verified);
    REQUIRE(!off.se_extended);

    // And the node searched its moves at the depth it would have searched them
    // at before this step: no move is extended, so every child depth is the
    // node's own remaining depth less one.
    REQUIRE(off.move_count > 1);

    for (int k = 0; k < off.move_count; ++k) {
      REQUIRE_EQ(off.child_depth[k], node_depth() - 1);
    }
  }


  // THE MULTICUT'S OWN OFF VALUE, DEC-215, and the mirror of the case above.
  // Until verdict 2 this case lived in both builds and read the other way
  // round -- the switch shipped at 0, so a release-build case could assert
  // that every condition of the rule held and the node searched anyway, which
  // was all a folded-away branch could be held to. The flip makes that reading
  // the off value's, so the case moves here with the rest of the off values:
  // `SeMultiCut` is a compiled constant in the release build too, and the tune
  // build is in the gate for exactly this class of difference (DEC-118).
  //
  // What the release build holds instead is the bench signature -- at
  // `SeMultiCut` 0 the tune build prints the reference tree's own total to the
  // node -- which is the same pairing `SeExtend` has above.
  //
  // The restorer is not decoration: doctest runs a binary's cases in one
  // process, so a parameter left at 0 by a failing assertion would switch the
  // rule off for every case after this one.
  //
  // Mutation: none of this step's own -- E20 to E23 mutate the rule and are
  // killed in the release build, where the rule is compiled in at the shipped
  // default. A switch read the wrong way round is E18's shape and the multicut
  // has no equivalent, because its gate is one term of a condition the release
  // build folds rather than a block of its own.
  TEST_CASE_FIXTURE(se_drive_t, "the multicut does not fire at its off value")
  {
    struct restore_t
    {
      ~restore_t() { search_param_set("SeMultiCut", 1); }
    } restore;

    const se_plant_t plant = {deep_enough(), TT_BETA_NODE,
                              SE_NOT_SINGULAR_SCORE};

    // The control: at the shipped value this exact drive fires, so what the
    // drive below denies is the switch and nothing else.
    REQUIRE_EQ(SE_MULTICUT, 1);

    const search_node_probe_t on =
        run(1, plant, SE_MULTICUT_BETA - 1, SE_MULTICUT_BETA, 0);

    REQUIRE(on.se_multicut);
    REQUIRE_EQ(on.move_count, 0);

    REQUIRE(search_param_set("SeMultiCut", 0));
    REQUIRE_EQ(SE_MULTICUT, 0);

    const search_node_probe_t off =
        run(1, plant, SE_MULTICUT_BETA - 1, SE_MULTICUT_BETA, 0);

    // Every condition of the rule but the switch, read off the drive, so the
    // node that searched anyway did it because the switch said to.
    REQUIRE(off.se_verified);
    REQUIRE(off.se_vscore >= off.se_singular_beta);
    REQUIRE(off.se_vscore >= SE_MULTICUT_BETA);
    REQUIRE(off.se_vscore < MATE_MIN_LOCAL);
    REQUIRE(off.se_vscore > -MATE_MIN_LOCAL);
    REQUIRE(SE_MULTICUT_BETA > -MATE_MIN_LOCAL);

    REQUIRE(!off.se_multicut);

    // And the node did what a node that takes no cutoff does: it searched.
    REQUIRE(off.move_count > 0);
  }
#endif


  // Mutation: E04_root_gate_dropped.
  //
  //   search: pruning and reduction guards
  //    the root never runs a verification search
  //   REQUIRE( !at_root.se_verified )
  //   values: REQUIRE( false )
  TEST_CASE_FIXTURE(se_drive_t, "the root never runs a verification search")
  {
    const se_plant_t plant = {deep_enough(), TT_BETA_NODE, SE_SINGULAR_SCORE};

    const search_node_probe_t at_root =
        run(0, plant, SE_BAND_ALPHA, SE_BAND_BETA, 0);

    REQUIRE(!at_root.se_verified);

    // The precondition: the same plant one ply down does verify, so what the
    // drive above denied is the ply and not some other condition of the block.
    const search_node_probe_t below =
        run(1, plant, SE_BAND_ALPHA, SE_BAND_BETA, 0);

    REQUIRE(below.se_verified);
  }


  // Mutation: E05_entry_depth_margin_dropped.
  //
  //   search: pruning and reduction guards
  //    an entry shallower than the depth margin verifies nothing
  //   REQUIRE( !shallow.se_verified )
  //   values: REQUIRE( false )
  TEST_CASE_FIXTURE(se_drive_t,
                    "an entry shallower than the depth margin verifies nothing")
  {
    const se_plant_t shallow_plant = {too_shallow(), TT_BETA_NODE,
                                      SE_SINGULAR_SCORE};

    // The margin has to leave room for a shallower entry to exist at all: at
    // SeTtDepthMargin's own range top this drive would be asking for an entry
    // at a depth the table cannot hold apart from a quiescence one.
    REQUIRE(too_shallow() >= 0);

    const search_node_probe_t shallow =
        run(1, shallow_plant, SE_BAND_ALPHA, SE_BAND_BETA, 0);

    REQUIRE(!shallow.se_verified);

    const se_plant_t deep_plant = {deep_enough(), TT_BETA_NODE,
                                   SE_SINGULAR_SCORE};
    const search_node_probe_t deep =
        run(1, deep_plant, SE_BAND_ALPHA, SE_BAND_BETA, 0);

    REQUIRE(deep.se_verified);
  }


  // Mutation: E06_bound_type_gate_widened.
  //
  //   search: pruning and reduction guards
  //    an upper-bound entry verifies nothing
  //   REQUIRE( !upper.se_verified )
  //   values: REQUIRE( false )
  TEST_CASE_FIXTURE(se_drive_t, "an upper-bound entry verifies nothing")
  {
    // A TT_ALPHA_NODE score is a ceiling: the position is worth *at most* this
    // much, which is not a claim a margin can be subtracted from to build a
    // bar the alternatives have to clear.
    const se_plant_t upper_plant = {deep_enough(), TT_ALPHA_NODE,
                                    SE_SINGULAR_SCORE};
    const search_node_probe_t upper =
        run(1, upper_plant, SE_BAND_ALPHA, SE_BAND_BETA, 0);

    REQUIRE(!upper.se_verified);

    // Both bounds the rule does admit, so the case is about the type and not
    // about the score or the depth beside it.
    const se_plant_t lower_plant = {deep_enough(), TT_BETA_NODE,
                                    SE_SINGULAR_SCORE};
    const search_node_probe_t lower =
        run(1, lower_plant, SE_BAND_ALPHA, SE_BAND_BETA, 0);

    REQUIRE(lower.se_verified);

    const se_plant_t exact_plant = {deep_enough(), TT_PV_NODE,
                                    SE_SINGULAR_SCORE};
    const search_node_probe_t exact =
        run(1, exact_plant, SE_BAND_ALPHA, SE_BAND_BETA, 0);

    REQUIRE(exact.se_verified);
  }


  // Mutation: E16_entry_mate_band_gate_dropped, E17_window_mate_band_gate_
  // dropped.
  //
  //   search: pruning and reduction guards
  //    a mate score never becomes a verification window
  //   REQUIRE( !mate_entry.se_verified )
  //   values: REQUIRE( false )
  TEST_CASE_FIXTURE(se_drive_t,
                    "a mate score never becomes a verification window")
  {
    // A mate score is a distance and not a value, so a margin subtracted from
    // one is arithmetic on two different units.
    const se_plant_t mate_plant = {deep_enough(), TT_BETA_NODE,
                                   MATE_MAX_LOCAL - 20};
    const search_node_probe_t mate_entry =
        run(1, mate_plant, SE_BAND_ALPHA, SE_BAND_BETA, 0);

    REQUIRE(mate_plant.score > MATE_MIN_LOCAL);
    REQUIRE(!mate_entry.se_verified);

    // The second half, and it is the one an eye misses: a score one point
    // **outside** the band passes the first guard and still lands inside it
    // once the margin comes off. The window itself has to be checked in its
    // own right, which is what the guard beside it does.
    const int just_outside = -MATE_MIN_LOCAL + 1;

    REQUIRE(just_outside > -MATE_MIN_LOCAL);
    REQUIRE(singular_beta_for(just_outside) <= -MATE_MIN_LOCAL);

    const se_plant_t edge_plant = {deep_enough(), TT_BETA_NODE, just_outside};
    const search_node_probe_t edge =
        run(1, edge_plant, SE_BAND_ALPHA, SE_BAND_BETA, 0);

    REQUIRE(!edge.se_verified);
  }


  // Mutation: E07_recursion_gate_dropped.
  //
  //   search: pruning and reduction guards
  //    a node searched under an exclusion starts no verification of its own
  //   REQUIRE( !excluded.se_verified )
  //   values: REQUIRE( false )
  TEST_CASE_FIXTURE(
      se_drive_t,
      "a node searched under an exclusion starts no verification of its own")
  {
    const se_plant_t plant = {deep_enough(), TT_BETA_NODE, SE_SINGULAR_SCORE};

    // The move the entry carries is the move this drive excludes, which is
    // exactly the node a verification search creates. Taken from the first
    // drive's own plant so the two are the same move.
    const search_node_probe_t ordinary =
        run(1, plant, SE_BAND_ALPHA, SE_BAND_BETA, 0);

    REQUIRE(ordinary.se_verified);

    const move_t excluded_here = table_move;

    REQUIRE(excluded_here != 0);

    const search_node_probe_t excluded =
        run(1, plant, SE_BAND_ALPHA, SE_BAND_BETA, excluded_here);

    REQUIRE(!excluded.se_verified);

    // And the exclusion really took the move out of the node: the record holds
    // every move the node searched, and this one is not among them.
    REQUIRE(excluded.move_count > 0);
    REQUIRE_EQ(searched_index(excluded, excluded_here), -1);
  }


  // Mutation: E08_tt_cutoff_gate_dropped.
  //
  //   search: pruning and reduction guards
  //    an excluded node takes no table cutoff
  //   REQUIRE( with_exclusion.move_count > 0 )
  //   values: REQUIRE( 0 > 0 )
  TEST_CASE_FIXTURE(guard_fixture_t, "an excluded node takes no table cutoff")
  {
    // An entry deep enough to answer this node outright and a lower bound
    // above the window: `tt_entry_answers` returns its score and the node
    // searches nothing. That is the answer the verification must not be given
    // -- the entry was written by a search that was allowed to play the very
    // move the verification is asking the node to do without, so it would
    // answer the question with the thing being asked about.
    const int depth = 4;
    const int beta = 100;
    const int planted_score = 500;

    load(SE_DRIVE_POS, 1);

    const move_t table_move = quiet_move(&game, e1, e2);

    REQUIRE(table_move != 0);

    tt_store_entry(&tt, &game.board, depth, planted_score, TT_BETA_NODE,
                   table_move);

    REQUIRE(planted_score >= beta);

    // The control: with nothing excluded the entry answers and the node never
    // reaches its move loop. Without this the case below would pass at a node
    // whose entry could not have answered anyway.
    const int answered =
        negamax_probed(beta - 1, beta, depth, 1, &game, &state, 0, false);

    REQUIRE_EQ(answered, planted_score);
    REQUIRE_EQ(probe.move_count, 0);

    // The same node, the same entry, one move set aside. The table may still
    // order the node -- `tt_move` is copied out as it always was -- and it may
    // not end it.
    probe = {};
    probe.ply = 1;

    negamax_probed(beta - 1, beta, depth, 1, &game, &state, 0, false, false,
                   table_move);

    REQUIRE(probe.move_count > 0);
    REQUIRE_EQ(searched_index(probe, table_move), -1);
  }


  // Mutation: E09_store_gate_dropped.
  //
  //   search: pruning and reduction guards
  //    an excluded node writes no entry for the position
  //   REQUIRE( tt_get_entry(&tt, &game.board) == nullptr )
  //   values: REQUIRE( false )
  TEST_CASE_FIXTURE(guard_fixture_t,
                    "an excluded node writes no entry for the position")
  {
    // Shallow on purpose: the store is the last thing negamax_at does and it
    // does not care how deep the node was.
    const int depth = 3;

    load(SE_DRIVE_POS, 1);

    const move_t excluded = quiet_move(&game, e1, e2);

    REQUIRE(excluded != 0);

    // The table was wiped by load(), so an entry for this position afterwards
    // was written by this drive or by something below it -- and nothing below
    // it can be this position at all. The shallowest recurrence of any position
    // is four plies away: the side to move has to be the same again, so the
    // count is even, and two plies cannot do it because each of them changes
    // something. This drive is three deep and quiescence adds no move, there
    // being no capture in the position to make.
    REQUIRE(tt_get_entry(&tt, &game.board) == nullptr);

    negamax_probed(-30000, 30000, depth, 1, &game, &state, 0, false, false,
                   excluded);

    REQUIRE(probe.move_count > 0);
    REQUIRE_MESSAGE(tt_get_entry(&tt, &game.board) == nullptr,
                    "the verification's own score was written under the key of "
                    "the position it was computed without a move of");

    // The control: the same drive with nothing excluded does store, so what
    // the assertion above read is the gate and not a node that stores nowhere.
    load(SE_DRIVE_POS, 1);

    REQUIRE(tt_get_entry(&tt, &game.board) == nullptr);

    negamax_probed(-30000, 30000, depth, 1, &game, &state, 0, false);

    REQUIRE(tt_get_entry(&tt, &game.board) != nullptr);
  }


  // Mutation: E10_nmp_gate_dropped.
  //
  //   search: pruning and reduction guards
  //    an excluded node makes no null move
  //   REQUIRE( !probe.null_move_made )
  //   values: REQUIRE( false )
  TEST_CASE_FIXTURE(guard_fixture_t, "an excluded node makes no null move")
  {
    // The position the null-move cases already drive: both sides castled
    // behind an untouched pawn wall, so the phase is off zero and no capture
    // exists for either colour.
    const std::string fen = "r4rk1/pppppppp/8/8/8/8/PPPPPPPP/R4RK1 b - - 4 5";

    load(fen, 1);

    // The node's own static score since S114's second verdict; ORDINARY_BETA's
    // comment has why, and why it stayed.
    const int beta = evaluate(&game.board);
    require_null_move_preconditions(NULL_DRIVE_DEPTH, beta, PREV_MOVE);

    // The control first: this node does pass, so the drive below is a decision
    // the guard took and not a block that was never entered.
    negamax_probed(beta - 1, beta, NULL_DRIVE_DEPTH, 1, &game, &state,
                   PREV_MOVE, false);

    REQUIRE(probe.null_move_made);

    load(fen, 1);

    const move_t excluded = quiet_move(&game, a7, a6);

    REQUIRE(excluded != 0);

    negamax_probed(beta - 1, beta, NULL_DRIVE_DEPTH, 1, &game, &state,
                   PREV_MOVE, false, false, excluded);

    // A null-move bound answers the verification with no alternative searched,
    // which is the one thing that search exists to do.
    require_the_node_reached_its_move_loop();
    REQUIRE(!probe.null_move_made);
  }


  // Mutation: E11_rfp_gate_dropped.
  //
  //   search: pruning and reduction guards
  //    an excluded node runs no reverse futility
  //   REQUIRE( !probe.rfp_cutoff )
  //   values: REQUIRE( false )
  TEST_CASE_FIXTURE(guard_fixture_t,
                    "an excluded node runs no reverse futility")
  {
    const std::string fen =
        "r1bqkbnr/pppp1ppp/2n5/4p3/2B1P3/5N2/PPPP1PPP/RNBQK2R b KQkq - 4 3";

    const int depth = 3;

    load(fen, RFP_MIN_PLY);

    REQUIRE(!is_check(&game));

    // The table was just wiped, so negamax computes this number itself. Beta
    // is the exact value that makes `static_eval - margin >= beta` true by
    // equality, so the only thing between this node and a cutoff is the guard
    // the case is named for.
    const int beta = evaluate(&game.board) - (RFP_MARGIN * depth);

    REQUIRE(depth <= RFP_MAX_DEPTH);
    REQUIRE(beta < MATE_MIN_LOCAL);
    REQUIRE(beta > -MATE_MIN_LOCAL);

    // The control: the cutoff really is on offer here.
    negamax_probed(beta - 1, beta, depth, static_cast<size_t>(RFP_MIN_PLY),
                   &game, &state, 0, false);

    REQUIRE(probe.rfp_cutoff);

    load(fen, RFP_MIN_PLY);

    const move_t excluded = quiet_move(&game, a7, a6);

    REQUIRE(excluded != 0);

    negamax_probed(beta - 1, beta, depth, static_cast<size_t>(RFP_MIN_PLY),
                   &game, &state, 0, false, false, excluded);

    // A static bound can only fail the node high, so inside a verification it
    // can only ever answer "not singular" -- and it answers it without a move
    // having been searched, which is what the verification is for. This
    // engine's choice and not a traced practice; S097 records it.
    REQUIRE(!probe.rfp_cutoff);
    REQUIRE(state.explored_nodes > 1);
  }


  // Mutation: E12_loop_skip_dropped.
  //
  //   search: pruning and reduction guards
  //    the excluded move is the one move the node does not search
  //   REQUIRE( without_the_mate < MATE_MIN_LOCAL )
  //   values: REQUIRE( 48998 < 48000 )
  TEST_CASE_FIXTURE(
      guard_fixture_t,
      "the excluded move is the one move the node does not search")
  {
    // A mate in one with **exactly one** mating move, which is what makes the
    // exclusion observable in the score: take that move away and no mate is
    // left, take any other away and the mate is still there. Not read off the
    // board (CLAUDE.md): python-chess reports `is_valid() True`,
    // `is_check() False`, 16 legal moves and exactly one of them -- a1a8 --
    // giving checkmate, and stockfish at depth 20 through python-chess answers
    // `#+1` in 320 nodes with `pv a1a8` (S033's protocol; the same position is
    // TOOLCHAIN.md's own oracle example). It is the third row of "mate in one"
    // in this file, where the engine is already required to find it.
    const std::string fen = "7k/6pp/8/8/8/8/8/R6K w - - 0 1";

    // One ply, so that "no mate is left" is a property of the position and not
    // a hope about the tree. Enumerated rather than reasoned about: after every
    // one of White's 16 legal moves python-chess reports Black with **no
    // capture at all** and in check only after a1a8, so every child of this
    // node is a quiescence that stands pat, and the one score in the mate band
    // this drive can produce is the one the excluded move delivers.
    const int depth = 1;

    // A window inside the mate band, which switches reverse futility, the null
    // move and the whole shallow-depth block off at this node and below it:
    // each of them requires `beta < MATE_MIN`. Nothing then stands between the
    // three drives below but the exclusion.
    const int alpha = MATE_MIN_LOCAL;
    const int beta = MATE_MIN_LOCAL + 1;

    load(fen, 1);

    move_t buffer[MAX_MOVES];
    const size_t legal_count = legal_moves(&game, buffer);

    REQUIRE_EQ(legal_count, 16u);

    const move_t mating = quiet_move(&game, a1, a8);
    const move_t ordinary = quiet_move(&game, a1, a7);

    REQUIRE(mating != 0);
    REQUIRE(ordinary != 0);
    REQUIRE(mating != ordinary);

    // The control: the mate is there, at the seam this case drives. The
    // previous move is 0 and not `PREV_MOVE`: White is to move here, so a
    // White previous move is one no game reaches, and the null-move block this
    // file's other cases need it for is already off under this window.
    const int found = negamax(alpha, beta, depth, 1, &game, &state, 0, false);

    REQUIRE(found >= MATE_MIN_LOCAL);

    // The mating move set aside: the node has to come back with an ordinary
    // score, because the one move that mates is the one move it may not play.
    load(fen, 1);

    const int without_the_mate =
        negamax(alpha, beta, depth, 1, &game, &state, 0, false, false, mating);

    REQUIRE(without_the_mate < MATE_MIN_LOCAL);
    REQUIRE(without_the_mate > -MATE_MIN_LOCAL);

    // Any other move set aside: exactly one move is excluded and it is the one
    // that was named, so the mate survives.
    load(fen, 1);

    const int with_another_gone = negamax(alpha, beta, depth, 1, &game, &state,
                                          0, false, false, ordinary);

    REQUIRE(with_another_gone >= MATE_MIN_LOCAL);

    // The same fact read off the node instead of off the score: every legal
    // move but the excluded one was searched.
    //
    // **It is the mating move that is excluded here and not the ordinary one,
    // and the reason is a measured red.** With any other move set aside the
    // mate is still on the list, it scores above beta, and the loop breaks on
    // it -- the count then measures where the ordering put the mate and not
    // what the exclusion did: this case read `REQUIRE_EQ( 1, 15 )` written the
    // other way round. With the mating move gone nothing in the position can
    // beat an alpha of MATE_MIN, so every legal move fails low, the loop runs
    // to the end, and the count is exact. The window admits no pruning either,
    // so no legal move is skipped for a second reason.
    load(fen, 1);

    negamax_probed(alpha, beta, depth, 1, &game, &state, 0, false, false,
                   mating);

    REQUIRE_EQ(searched_index(probe, mating), -1);
    REQUIRE_EQ(static_cast<size_t>(probe.move_count), legal_count - 1);
  }


  // Mutation: E15_no_legal_alternative_return_dropped.
  //
  //   search: pruning and reduction guards
  //    a node whose only move is excluded is neither mated nor stalemated
  //   REQUIRE_EQ( in_check, alpha )
  //   values: REQUIRE_EQ( -48999, -1234 )
  TEST_CASE_FIXTURE(
      guard_fixture_t,
      "a node whose only move is excluded is neither mated nor stalemated")
  {
    // An alpha nothing in either position can produce, so the value the rule
    // returns is distinguishable from a real score as well as from the two
    // terminal ones.
    const int alpha = -1234;
    const int beta = alpha + 1;
    const int depth = 2;
    const size_t ply = 1;

    // In check with exactly one legal escape. From a tool (CLAUDE.md):
    // python-chess reports `is_valid() True`, `is_check() True`,
    // `is_checkmate() False` and one legal move, h8g8; stockfish at depth 20
    // answers `#-2` with `pv h8g8 g6f6`, so the side to move is lost and is
    // not mated here -- which is the whole distinction this case is about.
    {
      load("7k/8/6K1/8/8/8/8/7R b - - 0 1", static_cast<int>(ply));

      REQUIRE(is_check(&game));

      move_t buffer[MAX_MOVES];

      REQUIRE_EQ(legal_moves(&game, buffer), 1u);

      const move_t only = quiet_move(&game, h8, g8);

      REQUIRE(only != 0);

      const int score = negamax(alpha, beta, depth, ply, &game, &state, 0,
                                false, false, only);

      // Not a mate score. The move that answers the check is on the board and
      // this search set it aside; saying "mated" would be a claim about a
      // position nobody is in, and it would reach the block that asked as a
      // distance it never proved.
      REQUIRE(score > -MATE_MIN_LOCAL);
      REQUIRE_EQ(score, alpha);
    }

    // Not in check, and exactly one legal move. python-chess reports
    // `is_valid() True`, `is_check() False`, `is_stalemate() False` and one
    // legal move, a8a7; stockfish at depth 20 answers `#-7` with `pv a8a7
    // b1b5`, so this is a lost position and not a drawn one, which is what
    // makes a returned DRAW_SCORE a wrong answer and not a harmless one.
    {
      load("k7/8/8/8/8/8/8/KQ6 b - - 0 1", static_cast<int>(ply));

      REQUIRE(!is_check(&game));

      move_t buffer[MAX_MOVES];

      REQUIRE_EQ(legal_moves(&game, buffer), 1u);

      const move_t only = quiet_move(&game, a8, a7);

      REQUIRE(only != 0);

      const int score = negamax(alpha, beta, depth, ply, &game, &state, 0,
                                false, false, only);

      // And not a draw. DRAW_SCORE here reads as a **fail-high** to a
      // verification whose window sits below zero, which is the multicut's own
      // precondition: the node would be cut on the strength of a stalemate
      // that does not exist.
      REQUIRE_NE(score, DRAW_SCORE_LOCAL);
      REQUIRE_EQ(score, alpha);
    }
  }


  // ----------------------------------------------------------------------
  // PROBCUT, S113. A good capture's shallow search clearing `beta +
  // ProbCutMargin` ends a non-PV node before its move loop. One drive fires
  // the block and every other case denies exactly one of its conditions on the
  // same drive, so a case reading "the block did not run" reads a guard and
  // not some other early return.
  // ----------------------------------------------------------------------

  // 1.e4 d6 2.Qg4, Black to move. From a tool (CLAUDE.md): python-chess
  // reports `is_valid() True`, `is_check() False`, 25 legal moves and exactly
  // one capture, Bxg4. What the capture is worth is not this file's claim --
  // the block's own recorded score is, and the fire case asserts it.
  static const std::string PC_DRIVE_POS =
      "rnbqkbnr/ppp1pppp/3p4/8/4P1Q1/8/PPPP1PPP/RNB1KBNR b KQkq - 1 2";

  // The node's window. An ordinary beta, and a drive at ply 1 with no
  // previous move: reverse futility wants `ply >= RfpMinPly` and the null move
  // wants `prev_move != 0`, so neither can end the node above the block. The
  // singular block is kept out by construction, not by depth: it needs a table
  // move at the node, and every drive starts from a cleared table and plants
  // none -- the one case that plants an entry plants it without a move -- so
  // it cannot run at the node whatever `SeMinDepth` is, and each drive
  // asserts that it did not. Its children are searched at most a ply
  // shallower, below `SeMinDepth`, so it runs nowhere in the drive. Until S261
  // this was `node_depth() < SE_MIN_DEPTH`, which the lane's `SeMinDepth` 6
  // beside `ProbCutMinDepth` 6 made unsatisfiable at any depth the block
  // admits (DEC-277 (4)).
  static constexpr int PC_BETA = 0;

  // A ceiling on every drive, as S097's drives have one: a drive that reaches
  // it fails its `!state.aborted` requirement rather than hanging the suite.
  static constexpr uint64_t PC_DRIVE_NODE_LIMIT = 5000000;

  struct probcut_drive_t : guard_fixture_t
  {
    // The shallowest depth the block admits, so the drive is the cheapest
    // node that can fire. Derived, so a refit moves the drive with it.
    static int node_depth() { return PROBCUT_MIN_DEPTH; }

    // The capture's child is searched at `child_depth()`; counting the capture
    // itself, that proves `shallow_depth()` about the node, which is what the
    // table skip and the store both read.
    static int child_depth() { return node_depth() - PROBCUT_DEPTH_OFFSET; }
    static int shallow_depth() { return child_depth() + 1; }

    int last_score = 0;

    // Everything the fire drive rests on that is not the case's to deny,
    // asserted rather than assumed.
    static void require_drive_conditions()
    {
      REQUIRE(RFP_MIN_PLY > 1);
      REQUIRE(node_depth() - 1 < SE_MIN_DEPTH);
      REQUIRE(child_depth() >= 1);
    }

    // The node's half of the isolation, read off the drive rather than argued:
    // the singular block did not run at the node.
    void require_no_singular_block() const
    {
      REQUIRE_MESSAGE(!probe.se_verified,
                      "the singular block ran at the node, so the drive is "
                      "not evidence about ProbCut alone");
    }

    search_node_probe_t run(const std::string& fen,
                            size_t ply,
                            int alpha,
                            int beta,
                            int depth,
                            bool is_pv = false)
    {
      require_drive_conditions();
      load(fen, static_cast<int>(ply));

      state.root_history_size = game.history.size;
      state.node_limit = PC_DRIVE_NODE_LIMIT;

      last_score = negamax_probed(alpha, beta, depth, ply, &game, &state, 0,
                                  is_pv, false, 0);

      REQUIRE_MESSAGE(!state.aborted,
                      "the drive hit its node ceiling, so nothing it recorded "
                      "is evidence about the block");
      require_no_singular_block();

      return probe;
    }
  };


  // THE BLOCK FIRES, and every part of what it does is read off the node.
  //
  // Mutation: B01_probcut_margin_dropped, B03_probcut_tt_skip_inverted,
  // B07_probcut_no_return.
  //
  //   search: pruning and reduction guards
  //    probcut ends a node whose good capture clears beta by the margin
  TEST_CASE_FIXTURE(probcut_drive_t,
                    "probcut ends a node whose good capture clears beta by "
                    "the margin")
  {
    const search_node_probe_t record =
        run(PC_DRIVE_POS, 1, PC_BETA - 1, PC_BETA, node_depth());

    REQUIRE(!is_check(&game));

    const move_t bxg4 = capture_move(&game, c8, g4);

    REQUIRE(bxg4 != 0);

    REQUIRE(record.probcut_entered);
    REQUIRE(!record.probcut_tt_skip);
    REQUIRE_EQ(record.probcut_tried, 1);
    REQUIRE_EQ(record.probcut_searched, 1);
    REQUIRE(record.probcut_cutoff);
    REQUIRE_EQ(record.probcut_move, bxg4);

    // The bar is the node's beta plus the margin, and never beta alone.
    REQUIRE_EQ(record.probcut_beta, PC_BETA + PROBCUT_MARGIN);
    REQUIRE(record.probcut_value >= record.probcut_beta);
    REQUIRE_EQ(record.probcut_depth, shallow_depth());

    // Fail soft: the node returned the shallow search's score, not the bar.
    REQUIRE_EQ(last_score, record.probcut_value);

    // And nothing else ran: the node never reached its move loop.
    REQUIRE_EQ(record.move_count, 0);
  }


  // THE CUT IS STORED, at the node-level depth the shallow search proved --
  // one more than the depth it ran at, since the capture counts -- and as a
  // lower bound: a fail-high establishes nothing else. Stored at the node's
  // own depth it would answer a later full-depth probe with a shallow result.
  //
  // Mutation: B05_probcut_store_exact, B06_probcut_store_full_depth.
  //
  //   search: pruning and reduction guards
  //    a probcut cutoff is stored as a lower bound at the shallow depth
  TEST_CASE_FIXTURE(probcut_drive_t,
                    "a probcut cutoff is stored as a lower bound at the "
                    "shallow depth")
  {
    const search_node_probe_t record =
        run(PC_DRIVE_POS, 1, PC_BETA - 1, PC_BETA, node_depth());

    REQUIRE(record.probcut_cutoff);

    const tt_entry_t* entry = tt_get_entry(&tt, &game.board);

    REQUIRE(entry != nullptr);
    REQUIRE_EQ(static_cast<int>(entry->type), static_cast<int>(TT_BETA_NODE));
    REQUIRE_EQ(static_cast<int>(entry->depth), shallow_depth());
    REQUIRE_EQ(entry->best_move, record.probcut_move);

    // Not a mate score, so the stored number is the returned one.
    REQUIRE(record.probcut_value < MATE_MIN_LOCAL);
    REQUIRE_EQ(static_cast<int>(entry->score), record.probcut_value);
  }


  // S099. The block's store carries the node's raw static evaluation and not
  // the corrected one, like the node's other store: the entry is what
  // evaluate() said, so a correction read back through it is applied once.
  // The same drive with a pawn correction table attached and one evaluation
  // unit planted in the node's own slot -- the smallest correction there is,
  // so the subtree's own reads of the slot move as little as they can. The
  // cutoff is required again rather than assumed, and the node's stack slot is
  // the precondition that the correction was live at the node.
  //
  // Mutation: CH08_probcut_store_writes_corrected.
  TEST_CASE_FIXTURE(probcut_drive_t,
                    "a probcut store keeps the raw static evaluation")
  {
    require_drive_conditions();
    load(PC_DRIVE_POS, 1);

    const int raw = evaluate(&game.board);

    correction_reset(&correction_table);
    correction_table
        .entries[game.board.active_color]
                [correction_slot<CORRHIST_PAWN_ENTRIES>(game.board.pawn_hash)] =
        CORRHIST_GRAIN;

    state.pawn_correction = &correction_table;
    state.root_history_size = game.history.size;
    state.node_limit = PC_DRIVE_NODE_LIMIT;

    negamax_probed(PC_BETA - 1, PC_BETA, node_depth(), 1, &game, &state, 0,
                   false, false, 0);

    REQUIRE(!state.aborted);
    require_no_singular_block();
    REQUIRE(probe.probcut_cutoff);
    REQUIRE_EQ(state.static_evals[1], raw + 1);

    const tt_entry_t* entry = tt_get_entry(&tt, &game.board);

    REQUIRE(entry != nullptr);
    REQUIRE_EQ(static_cast<int>(entry->depth), shallow_depth());
    CHECK_EQ(static_cast<int>(entry->eval), raw);
  }


  // Mutation: B02_probcut_pv_gate_dropped.
  //
  //   search: pruning and reduction guards
  //    probcut does not run at a PV node
  TEST_CASE_FIXTURE(probcut_drive_t, "probcut does not run at a PV node")
  {
    const search_node_probe_t record =
        run(PC_DRIVE_POS, 1, PC_BETA - 1, PC_BETA, node_depth(), true);

    REQUIRE(!record.probcut_entered);
    REQUIRE(!record.probcut_cutoff);
    REQUIRE(record.move_count > 0);
  }


  // The root is driven as a non-PV node here, so `ply > 0` is the guard this
  // case reads and not `is_pv`.
  //
  // Mutation: B08_probcut_root_gate_dropped.
  //
  //   search: pruning and reduction guards
  //    probcut does not run at the root
  TEST_CASE_FIXTURE(probcut_drive_t, "probcut does not run at the root")
  {
    const search_node_probe_t record =
        run(PC_DRIVE_POS, 0, PC_BETA - 1, PC_BETA, node_depth());

    REQUIRE(!record.probcut_entered);
    REQUIRE(record.move_count > 0);
  }


  // One ply short of the minimum, the drive otherwise unchanged.
  //
  // Mutation: B13_probcut_min_depth_off_by_one.
  //
  //   search: pruning and reduction guards
  //    probcut does not run below its minimum depth
  TEST_CASE_FIXTURE(probcut_drive_t,
                    "probcut does not run below its minimum depth")
  {
    const search_node_probe_t record =
        run(PC_DRIVE_POS, 1, PC_BETA - 1, PC_BETA, node_depth() - 1);

    REQUIRE(!record.probcut_entered);
    REQUIRE(record.move_count > 0);
  }


  // S097's verification searches its node with the table move set aside, and
  // the capture loop would search the excluded move itself. The excluded move
  // here is a quiet the fire drive never looks at, so the only difference from
  // that drive is the exclusion.
  //
  // Mutation: B14_probcut_excluded_gate_dropped.
  //
  //   search: pruning and reduction guards
  //    probcut does not run while a move is excluded
  TEST_CASE_FIXTURE(probcut_drive_t,
                    "probcut does not run while a move is excluded")
  {
    require_drive_conditions();
    load(PC_DRIVE_POS, 1);

    const move_t excluded = quiet_move(&game, e7, e5);

    REQUIRE(excluded != 0);

    state.root_history_size = game.history.size;
    state.node_limit = PC_DRIVE_NODE_LIMIT;
    negamax_probed(PC_BETA - 1, PC_BETA, node_depth(), 1, &game, &state, 0,
                   false, false, excluded);

    REQUIRE(!state.aborted);
    require_no_singular_block();
    REQUIRE(!probe.probcut_entered);
    REQUIRE(probe.move_count > 0);
  }


  // 1.e4 c5 2.Nf3 d6 3.Bb5+, the null-move in-check case's own position. From
  // a tool, python-chess reports `is_check() True` and four legal replies:
  // Qd7, Bd7, Nd7, Nc6.
  //
  // Mutation: B09_probcut_in_check_gate_dropped.
  //
  //   search: pruning and reduction guards
  //    probcut does not run in check
  TEST_CASE_FIXTURE(probcut_drive_t, "probcut does not run in check")
  {
    const std::string fen =
        "rnbqkbnr/pp2pppp/3p4/1Bp5/4P3/5N2/PPPP1PPP/RNBQK2R b KQkq - 1 3";

    // A beta far under anything the node can return, so the node is one the
    // block would end if the guard let it in.
    const int beta = -2000;
    const search_node_probe_t record =
        run(fen, 1, beta - 1, beta, node_depth());

    REQUIRE(is_check(&game));
    REQUIRE(!record.probcut_entered);
    REQUIRE(record.move_count > 0);
  }


  // BOTH EDGES OF THE MATE BAND. At or below -MATE_MIN the node is a defender
  // inside a mate proof, where every shallow score clears the bar and the
  // shallow search is the instrument that misses the mate (S165). At the top
  // the bar is what is tested, so a margin cannot lift it into the band.
  //
  // Mutation: B04_probcut_defender_gate_dropped,
  // B10_probcut_attacker_gate_dropped.
  //
  //   search: pruning and reduction guards
  //    probcut does not run with beta in the mate band
  TEST_CASE_FIXTURE(probcut_drive_t,
                    "probcut does not run with beta in the mate band")
  {
    {
      const int beta = -MATE_MIN_LOCAL;
      const search_node_probe_t record =
          run(PC_DRIVE_POS, 1, beta - 1, beta, node_depth());

      REQUIRE(!record.probcut_entered);
      REQUIRE(record.move_count > 0);
    }

    {
      // One above that edge, where the block does run: the leg above reads
      // the edge and not some other early return.
      const int beta = -MATE_MIN_LOCAL + 1;
      const search_node_probe_t record =
          run(PC_DRIVE_POS, 1, beta - 1, beta, node_depth());

      REQUIRE(record.probcut_entered);
    }

    // At a margin of 0 -- in range -- the bar is beta and the positive edge is
    // the beta guard's, so these two legs have no bar of their own to deny.
    if (PROBCUT_MARGIN > 0) {
      // The lowest beta whose bar reaches the band. Below MATE_MIN itself, so
      // the other rules still see an ordinary window and the only thing this
      // leg denies is the bar.
      const int beta = MATE_MIN_LOCAL - PROBCUT_MARGIN;

      REQUIRE(beta < MATE_MIN_LOCAL);

      const search_node_probe_t record =
          run(PC_DRIVE_POS, 1, beta - 1, beta, node_depth());

      REQUIRE(!record.probcut_entered);

      // And one below it, where the bar sits just under the band: the block
      // runs, so the leg above is the edge.
      const int below = MATE_MIN_LOCAL - PROBCUT_MARGIN - 1;
      const search_node_probe_t runs =
          run(PC_DRIVE_POS, 1, below - 1, below, node_depth());

      REQUIRE(runs.probcut_entered);
    }
  }


  // THE TABLE ENTRY SKIP. An entry at least as deep as the shallow search that
  // bounds the node from above under the bar answers the block's question
  // before any capture is tried; a lower bound at the same score does not, and
  // neither does an upper bound too shallow to speak for the shallow search.
  // Every plant is shallower than the node, so none answers the node itself.
  //
  // Mutation: B03_probcut_tt_skip_inverted, B11_probcut_tt_skip_any_bound,
  // B12_probcut_tt_skip_any_depth.
  //
  //   search: pruning and reduction guards
  //    probcut skips a node the table already bounds under its bar
  TEST_CASE_FIXTURE(probcut_drive_t,
                    "probcut skips a node the table already bounds under its "
                    "bar")
  {
    require_drive_conditions();

    // Under the bar and above the node's own beta, so a lower bound there
    // would not answer the node either.
    const int score = PC_BETA + PROBCUT_MARGIN - 1;

    const auto plant_and_run = [&](int entry_depth, ::node_type_t type) {
      load(PC_DRIVE_POS, 1);
      tt_store_entry(&tt, &game.board, entry_depth, score, type, 0);

      const tt_entry_t* planted = tt_get_entry(&tt, &game.board);

      REQUIRE(planted != nullptr);
      REQUIRE_EQ(static_cast<int>(planted->depth), entry_depth);
      REQUIRE(entry_depth < node_depth());

      state.root_history_size = game.history.size;
      state.node_limit = PC_DRIVE_NODE_LIMIT;
      last_score = negamax_probed(PC_BETA - 1, PC_BETA, node_depth(), 1, &game,
                                  &state, 0, false, false, 0);

      REQUIRE(!state.aborted);
      require_no_singular_block();

      return probe;
    };

    const search_node_probe_t upper =
        plant_and_run(shallow_depth(), TT_ALPHA_NODE);

    REQUIRE(upper.probcut_entered);
    REQUIRE(upper.probcut_tt_skip);
    REQUIRE_EQ(upper.probcut_tried, 0);
    REQUIRE(!upper.probcut_cutoff);

    const search_node_probe_t exact =
        plant_and_run(shallow_depth(), TT_PV_NODE);

    REQUIRE(exact.probcut_entered);
    REQUIRE(exact.probcut_tt_skip);
    REQUIRE_EQ(exact.probcut_tried, 0);

    const search_node_probe_t lower =
        plant_and_run(shallow_depth(), TT_BETA_NODE);

    REQUIRE(lower.probcut_entered);
    REQUIRE(!lower.probcut_tt_skip);
    REQUIRE(lower.probcut_cutoff);

    const search_node_probe_t shallow =
        plant_and_run(shallow_depth() - 1, TT_ALPHA_NODE);

    REQUIRE(shallow.probcut_entered);
    REQUIRE(!shallow.probcut_tt_skip);
    REQUIRE(shallow.probcut_cutoff);
  }


  // A CAPTURE THAT LEAVES A DEAD BOARD IS ANSWERED AS THE DRAW IT IS, S244
  // (S113's open finding 6). Nothing left can force mate, so the capture's
  // value is DRAW_SCORE and neither the preliminary nor the shallow search is
  // asked for it. Entered, quiescence would score the material left and store
  // that at TT_DEPTH_QS -- what S210's test in quiescence exists to prevent,
  // and this loop is the one caller that enters quiescence at a child
  // negamax_at never screened. The draw then meets the bar like any other
  // value: a bar above it leaves the node to its move loop, a bar on it ends
  // the node on the draw.
  //
  // White's king takes Black's last pawn, which leaves king against king and
  // knight. From a tool (CLAUDE.md): python-chess reports `is_valid() True`,
  // `is_check() False`, 7 legal moves and exactly one capture, Kxd4, after
  // which `is_insufficient_material()` is True; that the engine agrees is
  // asserted below. What quiescence would make of the board after Kxd4 is not
  // this file's claim; the two observables are that it was never asked.
  //
  // The betas are derived from the margin, so a refit moves the bar with them:
  // `DRAW_SCORE - ProbCutMargin` puts the bar on the draw and one more puts it
  // a point above. The two observables are CHECKs, so a red run shows both.
  //
  // Mutation: PD01_probcut_dead_screen_dropped,
  // PD02_probcut_dead_child_never_cuts.
  //
  //   search: pruning and reduction guards
  //    probcut answers a capture that leaves a dead board as a draw
  TEST_CASE_FIXTURE(probcut_drive_t,
                    "probcut answers a capture that leaves a dead board as a "
                    "draw")
  {
    const std::string fen = "n6k/8/8/8/3pK3/8/8/8 w - - 0 1";

    // After a drive: the capture leaves a board the engine calls dead, and
    // the table holds nothing for that board, which a preliminary entered
    // there would have stored its material score in.
    const auto require_dead_child_unstored = [&](move_t capture) {
      REQUIRE(make_move(&game, capture));

      const bool dead = is_insufficient_material(&game.board);
      const tt_entry_t* entry = tt_get_entry(&tt, &game.board);
      const int stored_depth = (entry != nullptr) ? entry->depth : 0;
      const int stored_score = (entry != nullptr) ? entry->score : 0;

      unmake_move(&game);

      REQUIRE(dead);
      CHECK_MESSAGE(entry == nullptr,
                    ("the dead child has an entry, depth " +
                     std::to_string(stored_depth) + " score " +
                     std::to_string(stored_score)));
    };

    // A bar one above the draw: the draw does not clear it, the node goes on
    // to its move loop, and the capture still paid for no search.
    {
      const int beta = DRAW_SCORE_LOCAL - PROBCUT_MARGIN + 1;
      const search_node_probe_t record =
          run(fen, 1, beta - 1, beta, node_depth());

      REQUIRE(!is_check(&game));

      const move_t kxd4 = capture_move(&game, e4, d4);

      REQUIRE(kxd4 != 0);
      REQUIRE(record.probcut_entered);
      REQUIRE(!record.probcut_tt_skip);
      CHECK_EQ(record.probcut_tried, 0);
      REQUIRE_EQ(record.probcut_searched, 0);
      REQUIRE(!record.probcut_cutoff);
      REQUIRE(record.move_count > 0);

      require_dead_child_unstored(kxd4);
    }

    // The bar on the draw: the draw clears it, and the node ends on the draw
    // with the capture as its move, before its move loop.
    {
      const int beta = DRAW_SCORE_LOCAL - PROBCUT_MARGIN;
      const search_node_probe_t record =
          run(fen, 1, beta - 1, beta, node_depth());

      const move_t kxd4 = capture_move(&game, e4, d4);

      REQUIRE(kxd4 != 0);
      REQUIRE(record.probcut_entered);
      REQUIRE(!record.probcut_tt_skip);
      CHECK_EQ(record.probcut_tried, 0);
      REQUIRE_EQ(record.probcut_searched, 0);
      REQUIRE(record.probcut_cutoff);
      REQUIRE_EQ(record.probcut_beta, DRAW_SCORE_LOCAL);
      REQUIRE_EQ(record.probcut_move, kxd4);
      REQUIRE_EQ(record.probcut_value, DRAW_SCORE_LOCAL);
      REQUIRE_EQ(last_score, DRAW_SCORE_LOCAL);
      REQUIRE_EQ(record.move_count, 0);

      require_dead_child_unstored(kxd4);
    }
  }


#ifdef CHESSO_TUNE
  // THE OFF VALUE, DEC-215: `ProbCut` 0 skips the block whole, on the drive
  // that fires it at 1. What the release build holds instead is the bench
  // signature -- at 0 the tune build prints the parent's total to the node.
  // The restorer keeps a failed assertion from leaving the rule off for every
  // later case in the process.
  //
  // Mutation: none of its own; B01 to B13 are killed in the release build.
  TEST_CASE_FIXTURE(probcut_drive_t, "probcut does not run at its off value")
  {
    struct restore_t
    {
      ~restore_t() { search_param_set("ProbCut", 1); }
    } restore;

    REQUIRE_EQ(PROBCUT, 1);

    const search_node_probe_t on =
        run(PC_DRIVE_POS, 1, PC_BETA - 1, PC_BETA, node_depth());

    REQUIRE(on.probcut_cutoff);

    REQUIRE(search_param_set("ProbCut", 0));
    REQUIRE_EQ(PROBCUT, 0);

    const search_node_probe_t off =
        run(PC_DRIVE_POS, 1, PC_BETA - 1, PC_BETA, node_depth());

    REQUIRE(!off.probcut_entered);
    REQUIRE(off.move_count > 0);
  }


  // THE CHILD KEEPS A REAL PLY. `depth - ProbCutDepthOffset >= 1` is dead at
  // the seeds -- the minimum depth 8 clears the offset 5 by three plies -- and
  // live only where the two are set within a ply of each other, which only
  // the tune build can do. There, at an offset equal to the minimum depth, a
  // node at that depth would search its captures' children at depth 0, which
  // is quiescence: the preliminary asked twice. One ply deeper the child keeps
  // a ply and the block runs, so the refusal is this guard's.
  //
  // Mutation: B15_probcut_child_depth_gate_dropped, declared equivalent in
  // tools/mutants/S113_probcut.py because the release build folds the term to
  // true; this case is what kills it, observed by hand in the tune build.
  TEST_CASE_FIXTURE(probcut_drive_t,
                    "probcut does not search a capture's child at depth zero")
  {
    struct restore_t
    {
      const int min_depth = PROBCUT_MIN_DEPTH;
      const int offset = PROBCUT_DEPTH_OFFSET;
      ~restore_t()
      {
        search_param_set("ProbCutMinDepth", min_depth);
        search_param_set("ProbCutDepthOffset", offset);
      }
    } restore;

    REQUIRE(search_param_set("ProbCutMinDepth", 3));
    REQUIRE(search_param_set("ProbCutDepthOffset", 3));
    REQUIRE_EQ(PROBCUT_MIN_DEPTH - PROBCUT_DEPTH_OFFSET, 0);

    load(PC_DRIVE_POS, 1);
    state.node_limit = PC_DRIVE_NODE_LIMIT;
    negamax_probed(PC_BETA - 1, PC_BETA, 3, 1, &game, &state, 0, false, false,
                   0);

    REQUIRE(!state.aborted);
    REQUIRE(!probe.probcut_entered);
    REQUIRE(probe.move_count > 0);

    load(PC_DRIVE_POS, 1);
    state.node_limit = PC_DRIVE_NODE_LIMIT;
    negamax_probed(PC_BETA - 1, PC_BETA, 4, 1, &game, &state, 0, false, false,
                   0);

    REQUIRE(!state.aborted);
    REQUIRE(probe.probcut_entered);
  }
#endif
}


TEST_SUITE("search: root node attribution")
{
  // S132's accepts, and the identity the whole node-fraction time manager
  // stands on: every node a search() call visits is inside exactly one root
  // move's bucket, except the root's own, which is inside none.
  //
  // **Not a golden** (DEC-142): both sides are read off the same run, so any
  // tree, any depth and any machine satisfy it, and a search change moves both
  // together. What it fails on is a bucket that misses a subtree, one that
  // counts a subtree twice, or a key that collides -- which is the whole of
  // what the published record got wrong at this technique three separate
  // times, each fixed in a follow-up commit (the step file's section 5).
  TEST_CASE_FIXTURE(search_fixture_t,
                    "the root's per-move buckets account for every node")
  {
    struct case_t
    {
      std::string fen;
      int depth;
      bool shares_from_to;  // has moves that differ only in the promotion
    };

    const std::vector<case_t> cases = {
        {DEFAULT_POSITION, 6, false},
        {KIWIPETE_POS, 5, false},
        {KILLER_POS, 5, true},
    };

    static std::atomic_bool never_stop = false;

    for (const case_t& test : cases) {
      REQUIRE_MESSAGE(load_FEN(test.fen, &game), ("FEN: " + test.fen));

      // The engine's own generator answers how many moves the root has; no
      // count is written out here (DEC-023 in its small form -- a position's
      // move list is a tool's answer and not an author's).
      move_t root_moves[MAX_MOVES];
      const size_t root_legal = legal_moves(&game, root_moves);

      REQUIRE(root_legal > 1);

      // The precondition that makes the third row the promotion case: several
      // of its moves share a (from, to) pair and differ only in what the pawn
      // becomes. A bucket keyed on squares would hold fewer buckets than the
      // root has moves, which is exactly what the count below would catch.
      size_t distinct_squares = 0;

      for (size_t i = 0; i < root_legal; ++i) {
        bool seen = false;

        for (size_t j = 0; j < i; ++j) {
          seen =
              seen || (MOVE_FROM(root_moves[i]) == MOVE_FROM(root_moves[j]) &&
                       MOVE_TO(root_moves[i]) == MOVE_TO(root_moves[j]));
        }

        if (!seen) { distinct_squares++; }
      }

      REQUIRE_MESSAGE(
          (distinct_squares < root_legal) == test.shares_from_to,
          ("FEN: " + test.fen + " has " + std::to_string(distinct_squares) +
           " distinct (from, to) pairs over " + std::to_string(root_legal) +
           " moves, which is not what this row is here for"));

      never_stop = false;
      tt_reset(&tt);
      tt_new_search(&tt);

      search_state_t state = {};
      state.tt = &tt;
      state.stop = &never_stop;

      const search_t first = search(test.depth, &game, &state);

      REQUIRE_MESSAGE(first.best_move != 0, ("FEN: " + test.fen));
      REQUIRE_FALSE(state.aborted);

      const std::string where =
          test.fen + " at depth " + std::to_string(test.depth);

      // THE IDENTITY. The root counts itself at the top of negamax and nothing
      // else at ply 0 counts a node before the move loop, so the residual is
      // exactly one. A root-level feature added later that searches anything
      // of its own breaks this loudly, which is the second reason it is here.
      CHECK_MESSAGE(
          state.explored_nodes == 1 + root_nodes_total(&state),
          ("nodes " + std::to_string(state.explored_nodes) + " against 1 + " +
           std::to_string(root_nodes_total(&state)) + " bucketed, " + where));

      // One bucket per legal root move, which is the keying: a window this
      // wide cannot cut the root off, so every legal move is searched, and
      // fewer buckets than moves means two moves shared a key.
      CHECK_MESSAGE(state.root_move_count == root_legal,
                    (std::to_string(state.root_move_count) + " buckets over " +
                     std::to_string(root_legal) + " legal moves, " + where));

      // Every key is a move this root actually has, and no bucket is empty: a
      // subtree is at least the child's own node.
      for (size_t i = 0; i < state.root_move_count; ++i) {
        CHECK_MESSAGE(move_is_legal(&game, state.root_move_keys[i]),
                      ("bucket " + std::to_string(i) + " is keyed on a move " +
                       "this position does not have, " + where));
        CHECK_MESSAGE(state.root_move_nodes[i] > 0,
                      ("empty bucket at " + std::to_string(i) + ", " + where));
      }

      // AND THEY ACCUMULATE. A second call on the same state is what an
      // aspiration re-search and the next iteration both are -- search() does
      // not clear the counter and does not clear the buckets -- so the
      // identity's residual grows by exactly one per call and the denominator
      // is the whole `go`'s and not one iteration's. Stormphrax shipped the
      // other reading and had to fix it (section 1).
      const uint64_t after_first = state.explored_nodes;

      search(test.depth, &game, &state);

      REQUIRE_FALSE(state.aborted);
      CHECK_MESSAGE(state.explored_nodes > after_first, where);
      CHECK_MESSAGE(state.explored_nodes == 2 + root_nodes_total(&state),
                    ("after two calls: nodes " +
                     std::to_string(state.explored_nodes) + " against 2 + " +
                     std::to_string(root_nodes_total(&state)) + ", " + where));
      CHECK_MESSAGE(state.root_move_count == root_legal, where);
    }
  }
}


TEST_SUITE("search: mate line completion")
{
  // MATE_MAX is search.cpp's and not exported; pinned here for the reason the
  // quiescence transposition suite above gives.
  static constexpr int MATE_MAX_WALK = 49000;

  // The walk takes a move certified at the distance the line still owes before
  // a bound entry's move. S202, DEC-251.
  //
  // Mate in three from the root, S145's mate set row
  // `rbrb4/p1p1p1k1/P1P1P3/6K1/8/3Q4/8/8 w`, key d3h3. Black has two replies:
  // g7g8, mated in two more (g5g6 g8f8 h3h8), and g7f8, mated at once
  // (h3h8). Re-derived by `~/.venv/chess/bin/python
  // adocs/data/S202_walk_fixture.py`: python-chess enumerates that after g7g8
  // g5g6 the only reply is g8f8 and the only mate h3h8, and that after g7f8
  // the only mate is h3h8; stockfish picks g5g6 after g7g8.
  //
  // The table is planted, not searched, so the case is the walk's alone: the
  // position after d3h3 carries an *upper bound* naming g7f8 -- the defender's
  // reply that is mated two plies early, the shape (a mate reached too early)
  // S202 measured in 16 of 33 short lines -- and the position after g7g8
  // carries an exact mate at the distance the line owes there, naming g5g6.
  // A walk that takes a bound
  // entry's move first plays g7f8, finds nothing certified past it and
  // refuses (DEC-122), leaving the one-ply line; a walk that prefers the
  // certified child completes all five plies. Mutant MW01 in
  // tools/mutants/S202_mate_walk.py is the first walk.
  TEST_CASE_FIXTURE(
      search_fixture_t,
      "the walk takes a certified child over a bound entry's move")
  {
    const std::string fen = "rbrb4/p1p1p1k1/P1P1P3/6K1/8/3Q4/8/8 w - - 0 1";

    auto uci = [](move_t move) { return print_move(move).substr(0, 4); };

    auto find = [&](const std::string& text) -> move_t {
      move_t moves[MAX_MOVES];
      const size_t count = legal_moves(&game, moves);
      for (size_t i = 0; i < count; ++i) {
        if (uci(moves[i]) == text) { return moves[i]; }
      }
      FAIL("no legal move " << text << " in " << generate_FEN(&game.board));
      return 0;
    };

    REQUIRE(load_FEN(fen, &game));
    tt_reset(&tt);
    tt_new_search(&tt);

    const move_t key = find("d3h3");
    REQUIRE(make_move(&game, key));

    // The defender's node, one ply from the root: an upper bound naming the
    // reply that is mated sooner. The score is a bound and claims no distance
    // the walk could certify.
    const move_t early = find("g7f8");
    const move_t holds = find("g7g8");
    tt_store_entry(&tt, &game.board, 4, -(MATE_MAX_WALK - 2), TT_ALPHA_NODE,
                   early);

    // The child the line should go through, two plies from the root: exact,
    // white mates in three plies from here, which is five from the root -- the
    // distance the root's `mate 3` owes at this point.
    REQUIRE(make_move(&game, holds));
    const move_t follow = find("g5g6");
    tt_store_entry(&tt, &game.board, 3, MATE_MAX_WALK - 3, TT_PV_NODE, follow);
    unmake_move(&game);

    // Precondition: the bound entry is what the walk reads first at that node,
    // and its move is the early one. Without it the case passes by default.
    const tt_entry_t* bound = tt_get_entry(&tt, &game.board);
    REQUIRE(bound != nullptr);
    REQUIRE_EQ(static_cast<int>(bound->type), static_cast<int>(TT_ALPHA_NODE));
    REQUIRE_EQ(bound->best_move, early);

    unmake_move(&game);

    static std::atomic_bool never_stop = false;
    search_state_t state = {};
    state.tt = &tt;
    state.stop = &never_stop;

    pv_t pv = {};
    pv.table[0] = key;
    pv.length = 1;

    const std::string before = generate_FEN(&game.board);
    complete_mate_pv(&game, &state, &pv, 3);

    // Reporting only: the walk leaves the board where it found it.
    REQUIRE_EQ(generate_FEN(&game.board), before);

    std::string line;
    for (size_t i = 0; i < pv.length; ++i) {
      line += (i ? " " : "") + uci(pv.table[i]);
    }

    CHECK_MESSAGE(pv.length == 5, ("line: " + line));
    CHECK_EQ(line, "d3h3 g7g8 g5g6 g8f8 h3h8");
  }


  // S119's partial key: a probe can return another position's entry, and the
  // walk must not publish a line on one. The same fixture as above, with the
  // entry two plies from the root written under **another hash** that agrees
  // with that position's in its low 32 bits and its cluster -- exactly what a
  // collision is -- carrying an exact mate at the distance the line owes there
  // and a move from another position: d3h3, the root's key move, which the
  // generator does not produce two plies on (the queen has left d3).
  //
  // The control first, so the refusal is not a walk that never reached the
  // entry: the same entry naming g5g6 completes all five plies. Then the
  // forged move: the walk takes g7g8 on the entry's certificate, refuses
  // d3h3 at the generator, and leaves the one-ply line (DEC-122's all or
  // nothing). The score itself is not authenticated by anything; what a
  // collision cannot do is extend a line that does not deliver.
  TEST_CASE_FIXTURE(search_fixture_t,
                    "a colliding table entry cannot extend a mate line")
  {
    const std::string fen = "rbrb4/p1p1p1k1/P1P1P3/6K1/8/3Q4/8/8 w - - 0 1";

    auto uci = [](move_t move) { return print_move(move).substr(0, 4); };

    auto find = [&](const std::string& text) -> move_t {
      move_t moves[MAX_MOVES];
      const size_t count = legal_moves(&game, moves);
      for (size_t i = 0; i < count; ++i) {
        if (uci(moves[i]) == text) { return moves[i]; }
      }
      FAIL("no legal move " << text << " in " << generate_FEN(&game.board));
      return 0;
    };

    const auto walk = [&](const std::string& planted) -> std::string {
      REQUIRE(load_FEN(fen, &game));
      tt_reset(&tt);
      tt_new_search(&tt);

      const move_t key = find("d3h3");
      REQUIRE(make_move(&game, key));
      REQUIRE(make_move(&game, find("g7g8")));

      // The move to plant: g5g6 is legal here; d3h3 is the root's move.
      move_t move = 0;
      if (planted == "g5g6") {
        move = find("g5g6");
      } else {
        move = key;

        move_t moves[MAX_MOVES];
        const size_t count = legal_moves(&game, moves);
        for (size_t i = 0; i < count; ++i) {
          REQUIRE_MESSAGE(moves[i] != move, "the forged move is legal here");
        }
      }

      // Another position, as far as the table can tell: same low 32 bits,
      // same cluster, a different hash.
      board_t other = game.board;
      other.hash = game.board.hash + (1ULL << 32);
      REQUIRE_EQ(tt_cluster_index(&tt, other.hash),
                 tt_cluster_index(&tt, game.board.hash));
      REQUIRE_EQ(tt_key_of(other.hash), tt_key_of(game.board.hash));

      tt_store_entry(&tt, &other, 3, MATE_MAX_WALK - 3, TT_PV_NODE, move);

      // The probe of the real position returns it.
      const tt_entry_t* read = tt_get_entry(&tt, &game.board);
      REQUIRE(read != nullptr);
      REQUIRE_EQ(read->best_move, move);

      unmake_move(&game);
      unmake_move(&game);

      static std::atomic_bool never_stop = false;
      search_state_t state = {};
      state.tt = &tt;
      state.stop = &never_stop;

      pv_t pv = {};
      pv.table[0] = key;
      pv.length = 1;

      const std::string before = generate_FEN(&game.board);
      complete_mate_pv(&game, &state, &pv, 3);
      REQUIRE_EQ(generate_FEN(&game.board), before);

      std::string line;
      for (size_t i = 0; i < pv.length; ++i) {
        line += (i ? " " : "") + uci(pv.table[i]);
      }

      return line;
    };

    REQUIRE_EQ(walk("g5g6"), "d3h3 g7g8 g5g6 g8f8 h3h8");
    CHECK_EQ(walk("d3h3"), "d3h3");
  }
}


TEST_SUITE("search: pawn correction history")
{
  // search.cpp's MATE_MIN, pinned here as the other suites pin it.
  static constexpr int MATE_MIN_LOCAL = 48000;
  static constexpr int MATE_MAX_LOCAL = 49000;

  // The entry's clamp at the shipped CorrHistMax, derived the way the update
  // derives it.
  static int entry_bound()
  { return CORRHIST_MAX * CORRHIST_GRAIN; }

  // Whether any slot of the table holds anything. A table nothing has written
  // is all zero, which is correction_reset()'s state and a value-initialised
  // table's.
  static bool table_is_empty(const pawn_correction_t& table)
  {
    for (const auto& side : table.entries) {
      for (const int32_t entry : side) {
        if (entry != 0) { return false; }
      }
    }

    return true;
  }

  // Every slot of both sides at one value. Used to put the largest correction
  // the table can hold under every position a search reaches.
  static void fill_table(pawn_correction_t & table, int32_t value)
  {
    for (auto& side : table.entries) {
      for (int32_t& entry : side) {
        entry = value;
      }
    }
  }

  static int32_t& slot_of(pawn_correction_t & table, const board_t& board)
  {
    return table
        .entries[board.active_color]
                [correction_slot<CORRHIST_PAWN_ENTRIES>(board.pawn_hash)];
  }


  struct correction_fixture_t : search_fixture_t
  {
    std::atomic_bool never_stop{false};
    search_state_t state = {};
    search_node_probe_t probe = {};

    // Both tables cleared, the board on `fen`, and a state that carries
    // the correction table only when the case asks for it.
    void load(const std::string& fen, bool attach)
    {
      REQUIRE_MESSAGE(load_FEN(fen, &game), ("FEN: " + fen));

      tt_reset(&tt);
      tt_new_search(&tt);
      correction_reset(&correction_table);

      never_stop = false;
      state = {};
      state.tt = &tt;
      state.stop = &never_stop;
      state.root_history_size = game.history.size;
      state.pawn_correction = attach ? &correction_table : nullptr;

      probe = {};
    }
  };


  // THE ACCEPTS' BOUND: a corrected score never reaches the mate band or
  // crosses it, asserted directly on the function negamax_at applies, at raw
  // scores no evaluate() produces as well as at ordinary ones, under the
  // largest correction either way and under entries no update can write.
  //
  // The positive half is checked against its own precondition: at a raw score
  // ten under the band's edge, the planted correction alone would carry the
  // sum into the band, so a result outside it is the clamp's and not the
  // inputs'.
  //
  // Mutation: CH01_mate_clamp_dropped, CH02_read_clamp_dropped.
  TEST_CASE_FIXTURE(correction_fixture_t,
                    "a corrected score never reaches the mate band")
  {
    load(DEFAULT_POSITION, true);

    REQUIRE(CORRHIST_MAX > 10);
    REQUIRE(MATE_MIN_LOCAL - 10 + CORRHIST_MAX >= MATE_MIN_LOCAL);

    const std::vector<int> raws = {0,
                                   1,
                                   -1,
                                   1000,
                                   -1000,
                                   22945,
                                   -22945,
                                   32767,
                                   -32767,
                                   MATE_MIN_LOCAL - 10,
                                   -(MATE_MIN_LOCAL - 10),
                                   MATE_MIN_LOCAL - 1,
                                   -(MATE_MIN_LOCAL - 1),
                                   MATE_MIN_LOCAL,
                                   -MATE_MIN_LOCAL,
                                   MATE_MAX_LOCAL,
                                   -MATE_MAX_LOCAL};

    // The largest entry an update can write, either sign; and entries far
    // past it, which only a planted table holds -- the read has to bound
    // those too.
    const std::vector<int32_t> plants = {
        entry_bound(), -entry_bound(), std::numeric_limits<int32_t>::max(),
        std::numeric_limits<int32_t>::min(), 0};

    for (const int32_t plant : plants) {
      slot_of(correction_table, game.board) = plant;

      // The planted entry is what the node reads, and it never applies more
      // than CorrHistMax: the precondition at raw 0, and the read clamp.
      const int at_zero = search_corrected_eval_probe(&state, &game.board, 0);

      REQUIRE(at_zero <= CORRHIST_MAX);
      REQUIRE(at_zero >= -CORRHIST_MAX);

      if (plant == entry_bound()) { REQUIRE_EQ(at_zero, CORRHIST_MAX); }
      if (plant == -entry_bound()) { REQUIRE_EQ(at_zero, -CORRHIST_MAX); }

      for (const int raw : raws) {
        const int corrected =
            search_corrected_eval_probe(&state, &game.board, raw);
        const std::string title = "raw " + std::to_string(raw) + ", entry " +
                                  std::to_string(plant) + ", corrected " +
                                  std::to_string(corrected);

        REQUIRE_MESSAGE(corrected < MATE_MIN_LOCAL, title);
        REQUIRE_MESSAGE(corrected > -MATE_MIN_LOCAL, title);

        // Away from the band's edge the clamp does not bind, and the
        // correction is the read and nothing else.
        if (std::abs(raw) < MATE_MIN_LOCAL - 1 - CORRHIST_MAX) {
          REQUIRE_MESSAGE(corrected - raw == at_zero, title);
        }
      }
    }
  }


  // No table, no correction: a state that carries none sees the raw number
  // whatever the board is, which is what keeps every case in this file that
  // drives search() on its own state on the tree before S099.
  TEST_CASE_FIXTURE(correction_fixture_t,
                    "a search state with no table reads the raw score")
  {
    load(KIWIPETE_POS, false);

    REQUIRE(state.pawn_correction == nullptr);

    for (const int raw : {0, 250, -250, MATE_MIN_LOCAL - 1}) {
      CHECK_EQ(search_corrected_eval_probe(&state, &game.board, raw), raw);
    }
  }


  // Side to move relative, INV-5's own reading: an observation for one side
  // moves that side's slot for the structure and leaves the other side's
  // alone, and a positive difference raises the corrected score while a
  // negative one lowers it. Nothing is negated anywhere -- the corrected score
  // is the raw one plus the slot of whoever is to move.
  //
  // Mutation: CH09_read_side_flipped.
  TEST_CASE_FIXTURE(correction_fixture_t,
                    "a side's observation moves its own slot and no other")
  {
    load(KIWIPETE_POS, true);

    REQUIRE(game.board.active_color == WHITE);

    const hash_t key = game.board.pawn_hash;
    const int raw = evaluate(&game.board);

    // Two pawns of difference, observed deep enough for the capped weight,
    // until the slot has saturated.
    for (int i = 0; i < 64; ++i) {
      correction_update(&correction_table, WHITE, key, 188, 20);
    }

    const int white = correction_value(&correction_table, WHITE, key);

    REQUIRE(white > 0);
    REQUIRE(white <= CORRHIST_MAX);
    CHECK_EQ(correction_value(&correction_table, BLACK, key), 0);
    CHECK_EQ(search_corrected_eval_probe(&state, &game.board, raw),
             raw + white);

    for (int i = 0; i < 64; ++i) {
      correction_update(&correction_table, BLACK, key, -188, 20);
    }

    CHECK(correction_value(&correction_table, BLACK, key) < 0);
    CHECK_EQ(correction_value(&correction_table, WHITE, key), white);
  }


  // The update's arithmetic, at the three places a regression would hide: one
  // shallow observation moves an entry by its small weight, a deep one by the
  // cap and no more, and no observation however large takes an entry past its
  // clamp. The expectations are the published form written out here, not read
  // from the engine.
  //
  // Mutation: CH12_weight_cap_dropped.
  TEST_CASE("the update is the capped moving average and stays clamped")
  {
    const hash_t key = 0x9e3779b97f4a7c15ULL;
    const size_t slot = correction_slot<CORRHIST_PAWN_ENTRIES>(key);
    const int scale = CORRHIST_SCALE;

    // Depth 1: weight (1 + 1)^2 = 4, below the cap. One observation of +10
    // from an empty slot moves it 10 * grain * 4 / scale.
    correction_reset(&correction_table);
    REQUIRE(4 < CORRHIST_WEIGHT_CAP);
    REQUIRE(10 <= CORRHIST_MAX);
    correction_update(&correction_table, WHITE, key, 10, 1);
    CHECK_EQ(correction_table.entries[WHITE][slot],
             (10 * CORRHIST_GRAIN * 4) / scale);

    // Depth 30: (30 + 1)^2 = 961, so the cap decides, and an empty slot moves
    // cap / scale of the way. The precondition is that the cap binds at all.
    correction_reset(&correction_table);
    REQUIRE(31 * 31 > CORRHIST_WEIGHT_CAP);
    REQUIRE(CORRHIST_WEIGHT_CAP < scale);
    correction_update(&correction_table, WHITE, key, 10, 30);
    CHECK_EQ(correction_table.entries[WHITE][slot],
             (10 * CORRHIST_GRAIN * CORRHIST_WEIGHT_CAP) / scale);

    // Unbounded differences, both signs, a thousand times: the entry stays
    // inside its clamp and the read inside CorrHistMax.
    for (const int diff :
         {std::numeric_limits<int>::max(), std::numeric_limits<int>::min(),
          1000000, -1000000}) {
      correction_reset(&correction_table);

      for (int i = 0; i < 1000; ++i) {
        correction_update(&correction_table, BLACK, key, diff, 30);

        const int32_t entry = correction_table.entries[BLACK][slot];

        REQUIRE(entry <= entry_bound());
        REQUIRE(entry >= -entry_bound());
      }

      const int value = correction_value(&correction_table, BLACK, key);

      CHECK(std::abs(value) <= CORRHIST_MAX);
      // Saturated in the difference's direction, so the loop above was not
      // vacuous: at least half the clamp after a thousand capped steps. (The
      // truncating division stops an entry one short of its clamp from below,
      // so a saturated read is CorrHistMax - 1 and not CorrHistMax.)
      CHECK(std::abs(value) >= CORRHIST_MAX / 2);
      CHECK((value > 0) == (diff > 0));
    }
  }


  // THE GATE, clause by clause, each refusal beside the twin it refuses: the
  // same inputs with only that clause made true are taught, so no refusal
  // below passes because some other clause had already said no.
  //
  // The two moves are encodings and nothing else -- the gate reads one flag
  // of the best move, the capture bit -- so neither is asked to be legal on
  // any board.
  //
  // Mutation: CH03_mate_gate_dropped, CH04_bound_direction_dropped,
  // CH05_capture_gate_dropped, CH06_check_gate_dropped,
  // CH15_capture_gate_refuses_fail_low.
  TEST_CASE("the gate refuses each published case and nothing else")
  {
    const move_t quiet =
        static_cast<move_t>(NEW_MOVE(e2, e4, W_PAWN, TO_NONE, 0, 1, 0, 0));
    const move_t capture =
        static_cast<move_t>(NEW_MOVE(e4, d5, W_PAWN, TO_NONE, 1, 0, 0, 0));

    REQUIRE(MOVE_CAPTURE(quiet) == 0);
    REQUIRE(MOVE_CAPTURE(capture) != 0);

    const int raw = 100;

    // The twin every refusal below is one change away from.
    REQUIRE(
        search_correction_may_learn_probe(false, raw, quiet, TT_PV_NODE, 150));

    // In check, and the in-check sentinel on its own.
    CHECK_FALSE(
        search_correction_may_learn_probe(true, raw, quiet, TT_PV_NODE, 150));
    CHECK_FALSE(search_correction_may_learn_probe(false, TT_EVAL_NONE, quiet,
                                                  TT_PV_NODE, 150));

    // A capture best move, at an exact score and at a fail-high; the twin of
    // each is the quiet move at the same type and score, taught here and below.
    CHECK_FALSE(search_correction_may_learn_probe(false, raw, capture,
                                                  TT_PV_NODE, 150));
    CHECK_FALSE(search_correction_may_learn_probe(false, raw, capture,
                                                  TT_BETA_NODE, 150));
    // A fail-low's best move is only the highest of its upper bounds -- this
    // engine's form of the published "no best move", since negamax_at always
    // names one (it asserts so before its store) -- so a capture there is
    // taught, on the bound's own direction: at or below the raw score, and
    // not above it.
    CHECK(search_correction_may_learn_probe(false, raw, capture, TT_ALPHA_NODE,
                                            raw - 50));
    CHECK(search_correction_may_learn_probe(false, raw, capture, TT_ALPHA_NODE,
                                            raw));
    CHECK_FALSE(search_correction_may_learn_probe(false, raw, capture,
                                                  TT_ALPHA_NODE, raw + 50));

    // A mate score either way, and the last value under the band taught.
    CHECK_FALSE(search_correction_may_learn_probe(false, raw, quiet, TT_PV_NODE,
                                                  MATE_MIN_LOCAL));
    CHECK_FALSE(search_correction_may_learn_probe(false, raw, quiet, TT_PV_NODE,
                                                  -MATE_MIN_LOCAL));
    CHECK_FALSE(search_correction_may_learn_probe(false, raw, quiet, TT_PV_NODE,
                                                  MATE_MAX_LOCAL - 3));
    CHECK(search_correction_may_learn_probe(false, raw, quiet, TT_PV_NODE,
                                            MATE_MIN_LOCAL - 1));
    CHECK(search_correction_may_learn_probe(false, raw, quiet, TT_PV_NODE,
                                            -(MATE_MIN_LOCAL - 1)));

    // A lower bound teaches only at or above the raw score, an upper bound
    // only at or below it, an exact score on either side.
    CHECK(search_correction_may_learn_probe(false, raw, quiet, TT_BETA_NODE,
                                            raw + 50));
    CHECK(search_correction_may_learn_probe(false, raw, quiet, TT_BETA_NODE,
                                            raw));
    CHECK_FALSE(search_correction_may_learn_probe(false, raw, quiet,
                                                  TT_BETA_NODE, raw - 50));
    CHECK(search_correction_may_learn_probe(false, raw, quiet, TT_ALPHA_NODE,
                                            raw - 50));
    CHECK(search_correction_may_learn_probe(false, raw, quiet, TT_ALPHA_NODE,
                                            raw));
    CHECK_FALSE(search_correction_may_learn_probe(false, raw, quiet,
                                                  TT_ALPHA_NODE, raw + 50));
    CHECK(search_correction_may_learn_probe(false, raw, quiet, TT_PV_NODE,
                                            raw - 50));

    // And a type no store writes teaches nothing.
    CHECK_FALSE(search_correction_may_learn_probe(false, raw, quiet,
                                                  TT_EMPTY_NODE, raw));
  }


  // THE SITE AGAINST THE GATE. Every third test position, searched to depth
  // one at a PV node with the table attached, three times -- a full window,
  // and a one-wide window fifty above and fifty below the raw score -- so each
  // of the three bound types is stored, and each side of the raw score is
  // reached by each bound. At depth one the node's children are quiescence,
  // which neither reads nor writes the table, so the node itself is the
  // table's only possible writer, and the table must hold exactly what the gate
  // and the published update say: in the node's own slot, the reference
  // update of `returned - raw` at depth 1 where the gate teaches and the slot
  // as it was where it does not, and nothing anywhere else.
  //
  // The node's slot starts at ten evaluation units, alternately raised and
  // lowered, so the node reads a corrected score that differs from its raw
  // one: the difference it learns from and the evaluation it stores must both
  // be the raw one's, and a site that used the corrected number for either
  // disagrees with the reference by those ten units. At a PV node of depth
  // one nothing the correction moves decides the score -- no margin is read
  // there and every child is quiescence -- and the case reads `returned`
  // rather than predicting it anyway.
  //
  // The node's best move and bound type are read off its own store, the last
  // write the drive makes, and its score is what it returned -- the search's
  // own number, not the ply-adjusted one in the entry.
  //
  // A PV node so nothing returns before the store: no table cutoff, reverse
  // futility, razoring or null move happens at one, and ProbCut and the
  // singular block want more depth. The transposition table is not cleared
  // between drives, only aged: the node's own store replaces whatever an
  // earlier drive left for it.
  //
  // Which positions are in check, which best moves are captures and which
  // scores fall where is the engine's answer and nobody's judgement; the
  // floors at the bottom are what make the case non-vacuous.
  //
  // Mutation: CH07_store_writes_corrected, CH10_update_sign_flipped,
  // CH14_update_learns_corrected. Not the gate's own mutants: the expectation
  // here is read through the gate, so a gate mutant moves both sides of this
  // comparison together and the gate case above is what kills it.
  TEST_CASE_FIXTURE(correction_fixture_t,
                    "the search teaches the table exactly where the gate does")
  {
    // Once: the state is 1.4 MiB and zeroing it for every drive would cost
    // more than the drives. Nothing a depth-one node reads from it decides
    // what this case compares -- the case reads the node's outputs, whatever
    // the ordering tables made of them.
    load(DEFAULT_POSITION, true);

    size_t driven = 0;
    size_t taught = 0;
    size_t taught_nonzero = 0;
    size_t taught_capture_fail_low = 0;
    size_t refused_in_check = 0;
    size_t refused_capture = 0;
    size_t refused_mate = 0;
    size_t refused_direction = 0;

    const std::vector<std::string>& fens = all_test_fens();

    for (size_t f = 0; f < fens.size(); f += 3) {
      for (int window = 0; window < 3; ++window) {
        REQUIRE_MESSAGE(load_FEN(fens[f], &game), ("FEN: " + fens[f]));

        tt_new_search(&tt);
        correction_reset(&correction_table);
        state.root_history_size = game.history.size;
        state.explored_nodes = 0;

        const int32_t plant =
            ((f / 3 + static_cast<size_t>(window)) % 2 == 0 ? 10 : -10) *
            CORRHIST_GRAIN;

        slot_of(correction_table, game.board) = plant;

        const bool in_check = is_check(&game);
        const int raw = in_check ? TT_EVAL_NONE : evaluate(&game.board);
        const int centre = in_check ? 0 : raw;

        const int alpha = (window == 0)   ? -SEARCH_SCORE_INF
                          : (window == 1) ? centre + 50
                                          : centre - 51;
        const int beta = (window == 0) ? SEARCH_SCORE_INF : alpha + 1;

        const board_t before = game.board;

        const int returned = negamax(alpha, beta, 1, 1, &game, &state, 0, true);

        REQUIRE(!state.aborted);
        REQUIRE(std::memcmp(&before, &game.board, sizeof(board_t)) == 0);

        const std::string where =
            "FEN " + fens[f] + ", window " + std::to_string(window);

        // No store by this drive: a draw by rule, or no legal move. An entry
        // of this search's generation at depth 1 is the node's own; anything
        // else is an earlier drive's, of a FEN differing in a clock only.
        const tt_entry_t* stored = tt_get_entry(&tt, &game.board);

        if (stored == nullptr || stored->depth != 1 ||
            stored->generation != tt.generation) {
          REQUIRE_MESSAGE(slot_of(correction_table, game.board) == plant,
                          where);
          slot_of(correction_table, game.board) = 0;
          REQUIRE_MESSAGE(table_is_empty(correction_table), where);
          continue;
        }

        ++driven;

        // The node read its plant -- the corrected score is on its stack slot
        // -- and stored the raw one. Asked only of a node that stored, because
        // one that returned on a draw by rule did so before it wrote the slot,
        // which then still holds an earlier drive's number; and only out of
        // check, because in check there is no static score to correct, and the
        // entry may keep an evaluation an earlier drive's quiescence recorded
        // for the position (S108's rule for a TT_EVAL_NONE store).
        if (!in_check) {
          const int corrected = raw + plant / CORRHIST_GRAIN;

          REQUIRE_MESSAGE(state.static_evals[1] == corrected, where);
          CHECK_MESSAGE(static_cast<int>(stored->eval) == raw, where);
        }

        const move_t best = stored->best_move;
        const node_type_t type = static_cast<node_type_t>(stored->type);
        const bool teaches = search_correction_may_learn_probe(
            in_check, raw, best, type, returned);

        // The slot as the published update leaves it from the plant, or the
        // plant untouched.
        correction_reset(&reference_table);
        slot_of(reference_table, game.board) = plant;

        if (teaches) {
          correction_update(&reference_table, game.board.active_color,
                            game.board.pawn_hash, returned - raw, 1);
        }

        const int32_t expected = slot_of(reference_table, game.board);

        REQUIRE_MESSAGE(slot_of(correction_table, game.board) == expected,
                        where);

        // And nothing else: the reference wrote one slot too.
        slot_of(correction_table, game.board) = 0;
        REQUIRE_MESSAGE(table_is_empty(correction_table), where);

        if (teaches) {
          ++taught;

          if (expected != plant) { ++taught_nonzero; }
          if (MOVE_CAPTURE(best) != 0) { ++taught_capture_fail_low; }
        } else {
          // Classified in the gate's own order; a fail-low's capture is not
          // the gate's capture clause, so it falls through to the others.
          if (in_check) {
            ++refused_in_check;
          } else if (type != TT_ALPHA_NODE && MOVE_CAPTURE(best) != 0) {
            ++refused_capture;
          } else if (std::abs(returned) >= MATE_MIN_LOCAL) {
            ++refused_mate;
          } else {
            ++refused_direction;
          }
        }
      }
    }

    MESSAGE("correction site census: "
            << driven << " stores, " << taught << " taught (" << taught_nonzero
            << " moved a slot, " << taught_capture_fail_low
            << " a fail-low with a capture best), " << refused_in_check
            << " in check, " << refused_capture << " capture, " << refused_mate
            << " mate, " << refused_direction << " bound direction");

    // Each path at least once. Not goldens: a floor of one is the property's
    // own non-vacuity, and the counts move with every search change. A mate
    // is not required: the gate case above holds that clause directly.
    REQUIRE(taught_nonzero > 0);
    REQUIRE(refused_in_check > 0);
    REQUIRE(refused_capture > 0);
    REQUIRE(refused_direction > 0);
  }


  // APPLIED AT THE CONSUMER AND NOWHERE ELSE. A correction planted in the
  // drive node's own slot moves the reverse-futility decision -- both ways --
  // while the evaluation the node stores stays what evaluate() said and the
  // stack slot improving reads holds the corrected number.
  //
  // The drive is the reverse-futility estimate cases' own: the same position,
  // python-chess's `is_valid() True`, `is_check() False`, black to move, 31
  // legal replies; a non-PV node at RfpMinPly, depth 3. No table entry is
  // planted, so the estimate is the static score and the only thing moving
  // the decision is the correction. Each half runs the drive without the
  // table first: that is the precondition, the decision the raw score makes.
  //
  // Mutation: CH07_store_writes_corrected, CH09_read_side_flipped.
  TEST_CASE_FIXTURE(correction_fixture_t,
                    "a correction moves reverse futility and not the store")
  {
    const std::string fen =
        "r1bqkbnr/pppp1ppp/2n5/4p3/2B1P3/5N2/PPPP1PPP/RNBQK2R b KQkq - 4 3";
    const int depth = 3;
    const size_t ply = static_cast<size_t>(RFP_MIN_PLY);
    const int margin = RFP_MARGIN * depth;

    REQUIRE(depth <= RFP_MAX_DEPTH);
    REQUIRE(CORRHIST_MAX > 0);

    auto drive = [&](bool attach, int32_t plant, int beta) {
      load(fen, attach);
      REQUIRE(!is_check(&game));

      if (attach) { slot_of(correction_table, game.board) = plant; }

      probe.ply = static_cast<int>(ply);
      state.probe = &probe;
      state.node_limit = 2000000;

      const int score =
          negamax_probed(beta - 1, beta, depth, ply, &game, &state, 0, false);

      REQUIRE(!state.aborted);

      return score;
    };

    load(fen, false);
    const int raw = evaluate(&game.board);

    // Raised: beta where only the corrected score clears it.
    {
      const int beta = raw + CORRHIST_MAX - margin;

      REQUIRE(beta < MATE_MIN_LOCAL);
      REQUIRE(beta > -MATE_MIN_LOCAL);

      drive(false, 0, beta);
      REQUIRE_FALSE(probe.rfp_cutoff);

      const int score = drive(true, entry_bound(), beta);

      CHECK(probe.rfp_cutoff);
      CHECK_EQ(score, raw + CORRHIST_MAX - margin);
      CHECK_EQ(state.static_evals[ply], raw + CORRHIST_MAX);
    }

    // Lowered: beta where the raw score clears it and the corrected one does
    // not, so the node searches and reaches its store.
    {
      const int beta = raw - margin;

      drive(false, 0, beta);
      REQUIRE(probe.rfp_cutoff);

      drive(true, -entry_bound(), beta);

      CHECK_FALSE(probe.rfp_cutoff);
      CHECK(probe.move_count > 0);
      CHECK_EQ(state.static_evals[ply], raw - CORRHIST_MAX);

      const tt_entry_t* stored = tt_get_entry(&tt, &game.board);

      REQUIRE(stored != nullptr);
      REQUIRE_EQ(stored->depth, depth);
      CHECK_EQ(static_cast<int>(stored->eval), raw);
    }
  }


  // The step's Hazard, re-run: "pruning does not hide a forced mate"'s mate in
  // two rows with the correction live, three ways -- a table that starts cold
  // and learns as the search goes, which is what play does, and tables that
  // start with the largest correction there is under every structure, raised
  // and lowered, which no game produces but a learned table may hold anywhere.
  //
  // The rows are that case's own, with its tool-checked labels: the two
  // mirrored queen mates and S109's mate by a hanging quiet. The depths are
  // its own. A red row here is a finding about the correction and the
  // pruning rules together, to be taken to the owner, and never a reason to
  // relax the row.
  TEST_CASE_FIXTURE(correction_fixture_t,
                    "the correction table hides no forced mate")
  {
    const std::vector<std::string> rows = {
        MATE_IN_2_W_POS, MATE_IN_2_B_POS,
        "6qk/7p/2p2p1B/4R2P/4P1Q1/1p4P1/5P2/6K1 w - - 1 43"};

    const std::vector<int32_t> starts = {0, entry_bound(), -entry_bound()};

    for (const int32_t start : starts) {
      for (const std::string& row : rows) {
        for (int depth = 3; depth <= 6; ++depth) {
          load(row, true);
          fill_table(correction_table, start);

          // The planted start is what the root reads.
          const int raw = evaluate(&game.board);
          REQUIRE_EQ(search_corrected_eval_probe(&state, &game.board, raw),
                     raw + start / CORRHIST_GRAIN);

          const search_t result = search(depth, &game, &state);
          const std::string title = row + ", depth " + std::to_string(depth) +
                                    ", start " + std::to_string(start);

          REQUIRE_MESSAGE(result.mate_found, title);
          REQUIRE_MESSAGE(result.mate_in == 2, title);
        }
      }
    }
  }
}
