// S102 phase 1, 2026-11-11: the readings for the owner's ruling on the red
// clamp case, tests/test_tuner_gradient.cpp "the clamp's derivative is exact
// where it binds" -- 1.29173e-6 at 1211, space_eg[0], against its 1e-6 at
// CLAMP_PUSH +40, and adocs/data/S083_tuner_preconditions.cpp `clamp` answering
// no push (adocs/data/S102_preconditions.txt). A reading: it changes no test,
// no source and no golden, and asserts nothing about the options. The test
// file is included, not copied, so the fixture, labels, K, helpers and
// check_differences() are the cases' own. The output, with the closing table,
// is adocs/data/S102_clamp_options.txt.
//
// UNDER OPTION B1, landed with S102's phase 1 by DEC-361 (2026-11-11, the S102
// step file): this program includes the test file, so check_differences() is
// B1's since, and the line "reproduction: check_differences() at +40" reads
// the scaled step, no longer the case as it was when this ran. Every other
// column here is this program's own central difference, the "today" one at
// s_p = 1, and reads what it read. adocs/data/S102_clamp_options.txt is the run
// of 2026-11-11 before B1, and its section 2 read the endgame rows libstdc++'s
// std::shuffle drew; since S341 (DEC-359) the included population is the
// tree's own shuffle's, so a re-run there reads other rows. Not re-run at the
// landing (the S102 step file, 2026-11-13).
//
// THE RULES, written 2026-11-11 before this program first ran. None was tuned
// after a number was seen; a revision keeps the first and its numbers beside
// it and says so.
//
// COMMON. The clamp case's setting: tests/test_eval_positions.hpp's rows as
// write_fixture() writes them (labels 1, 0.5, 0 cycling by row), K 1, the
// shipped constants with PUSH added to each of the eighteen king safety weights
// in both halves, gradient() and error_range() on one thread. THE SCRIPT'S
// RULE is S083_tuner_preconditions.cpp `clamp`'s, unchanged but for the clause
// an option names: among the pushes +10 to +200 by 10 at which (1) the clamp
// binds on some rows and not all, (2) every row is more than a centipawn from
// the kink, (3) the finite-difference worst relative error over all 1214
// parameters is at most 2e-7, and (4) on the bound rows the clamped block's
// gradient is exactly 0 and the rest's above 1e-9, the push whose nearest row
// to the kink is farthest from it, ties to the smaller push. The metric is
// check_differences()'s everywhere: |num - ana| / max(|num|, |ana|), the
// absolute difference when both are under 1e-12.
//
// TODAY. The central difference at h 0.005 (the clamp case) and 0.01 (the
// gradient, factor and group cases). Read first, as the check that this
// program reproduces the case: +40 must read 1.29173e-6 at 1211, and the sweep
// the table in adocs/data/S102_preconditions.txt.
//
// OPTION B, the step scaled per column: parameter p's central difference at
// h_p = h / s_p, h the case's own step, all else the case's. D_rp is the
// derivative of row r's model score (tuner_trace::score(), centipawns, White
// relative, the case's own model) with respect to p at the case's parameters
// -- for the clamp case at each push, the pushed ones -- taken as the central
// difference of that score at 2^-10. Every term of the model is linear,
// bilinear (the factor) or quadratic (the curve) in one parameter between
// kinks, so that difference is the derivative. For a linear weight outside the
// clamp and the factor D_rp is its trace coefficient times its taper weight,
// the coefficient the parameter takes in the row's score; on a row the clamp
// binds the clamped block's D_rp is 0, as the score's is.
//   B1  s_p = max(1, the largest |D_rp| over the rows)
//   B2  s_p = max(1, the root mean square of D_rp over the rows where it is
//       not 0); 1 for a column no row moves.
// Read under each: (a) the clamp sweep with the script's rule, clause (3) under
// the scaled step at 2e-7: the pick, the worst and its parameter at every push,
// the top five at the pick, and the case at the pick against 1e-6. (b) The
// file's three other finite-difference cases, today and scaled: "gradient() is
// the derivative of the error it descends" (all 1214), "the endgame factor's
// gradient is the derivative, chain rule in" (its reached set over
// endgame_rows(true)) and "a nonlinear group's gradient is the derivative of
// the error" (its ten, the danger model). With the pairs out, each fixture
// written over the shorter list as write_fixture() would, labels cycling on:
// the gradient case and the clamp sweep without DEC-316's pair at S101's
// candidate as DEC-354 re-picked it (`1r2k2r/R3P2R/8/8/8/8/8/4K3 w k - 1 2` and
// its mirror; 130 rows), and without that pair and S135's (rows 41 and 42, a
// coverage row since DEC-347; 128 rows); the factor case without DEC-356's pair
// (placements() alone, the same drop of the rows whose E1 is zero). The
// gradient case's non-vacuity count (parameters from MOB_MG_BASE at or under
// 1e-12) is printed beside each, since S135's pair is coverage. (c) Plants: the
// analytic gradient times (1 + e), e 1e-5 then 1e-4, at one parameter at a time
// -- (i) the smallest |analytic| above 1e-12 at that push, (ii) 1213, (iii) the
// median |analytic| among those above 1e-12 (the lower middle one, ties to the
// smaller index) -- under today's step and each scaled one, at +40 and at each
// B pick: the planted parameter's error and the case's worst with it, red or
// not at 1e-6 and at 2e-7. (d) The cancellation floor: at each B's pick (+40 if
// it picks none), the ten parameters with the smallest h_p (ties to the smaller
// index), the relative error at h_p, h_p / 2 and h_p / 4.
//
// OPTION C, Richardson's difference, (4 D(h / 2) - D(h)) / 3 at h 0.005, the
// metric unchanged: the sweep's worst and parameter at each push, and the rule
// with clause (3) under it at 2e-7 and again at 1e-6, each pick.
//
// OPTION E, the rule's limit: today's sweep (central, h 0.005) with clause (3)
// at 4e-7 and at 1e-6 in place of 2e-7, each pick and its kink clearance.
//
// OPTION A, DEC-316's rows for 1211, in adocs/data/S124_gradient_rows.cpp's
// mode (DEC-316's rule at the clamp case's setting; DEC-343, DEC-354 and
// DEC-356 applied the same rule in their cases): TARGET 1211 (space_eg[0]),
// PUSH +40 (the carried CLAMP_PUSH), MULTIPLE 3. The base is the whole
// fixture, 132 rows. Candidates: all_test_fens() in its order -- the fixture's
// own source, the order S101_gradient_rows.cpp and DEC-354's re-pick used;
// DEC-356's rule took its own case's source, placements(80), in order -- a
// position the base holds either way round skipped, and one already tried.
// Eligible as S124_gradient_rows.cpp has it: the position and its mirror
// (canonical_castling(mirror_fen())) each load and trace, phase 1 to 23, each
// more than a centipawn from the kink at the push, each more than a centipawn
// inside the clamp at the shipped constants, each within 800 cp of level there
// (evaluate(), White relative), each loading with either side to move. The
// pick: the first eligible pair, appended after the base with the labels
// continuing, whose |dE/d TARGET| at the push is at least MULTIPLE times the
// base's. None in all_test_fens(): said so, and then -- not a precedent rule,
// read only then -- S083's corpus (S102_CLAMP_OPTIONS_CORPUS, sha256
// 2e0e3de9..., the second source of S121's coverage rule) in file order, its
// first 1000000 rows at most, the same test. Then read: the clamp case at +40
// with the pair, the script's sweep with the pair under today's step and its
// pick, 1211's and 1213's relative errors at each push, and the gradient case's
// worst with the pair. Each picked position is checked VALID by python-chess
// outside this program.
//
// OPTION A2, rows for 1213 as well: after A's pair, the same rule with TARGET
// 1213 (space_eg[2]) and MULTIPLE 3, A's pair in the base, the candidates
// continuing in order after A's pick; then the same readings with both pairs.
// Read only if A found a pair.
//
// Built from the worktree root after `cmake --build build` (the library has to
// be the tree's), in one line, with the test target's own flags so that its
// numbers reproduce:
//
//   g++ -O3 -DNDEBUG -std=gnu++20 -march=native -DCHESSO_TRACE
//       -DCHESSO_SOURCE_DIR=\"$PWD\" -I src -I tools -I tests
//       -isystem tests/doctest/doctest -isystem tests/third_party/nlohmann
//       adocs/data/S102_clamp_options.cpp build/src/libchesso_engine_trace.a
//       -lpthread -o <scratch>/S102_clamp_options
//
//   S102_CLAMP_OPTIONS_CORPUS=<S083's corpus> <scratch>/S102_clamp_options
//       -tc='S102 clamp options*'
//
// The corpus is read only if option A finds no pair in all_test_fens().
#include "test_tuner_gradient.cpp"

#include <cstdlib>
#include <set>

namespace s102_clamp_options
{

using tuner_trace::model_t;

constexpr double CLAMP_H = 0.005;
constexpr double CASE_H = 0.01;
constexpr double CASE_BOUND = 1e-6;
constexpr double RULE_LIMIT = 2e-7;
constexpr double SLOPE_STEP = 1.0 / 1024.0;
constexpr size_t SPACE_COUNT_EG = tuner_layout::SPC_EG_BASE + 0;
constexpr size_t SPACE_PIECES_EG = tuner_layout::SPC_EG_BASE + 2;
constexpr double MULTIPLE = 3.0;
constexpr double A_PUSH = 40.0;
constexpr int SCORE_LIMIT = 800;
constexpr size_t CORPUS_ROWS = 1000000;

const char* const S101_PAIR[2] = {"1r2k2r/R3P2R/8/8/8/8/8/4K3 w k - 1 2",
                                  "4k3/8/8/8/8/8/r3p2r/1R2K2R b K - 1 2"};
const char* const S135_PAIR[2] = {
    "1r1Nk2r/ppp1n1pp/8/2b5/8/2P5/PP2BPPP/R3K2R w KQk - 2 9",
    "r3k2r/pp2bppp/2p5/8/2B5/8/PPP1N1PP/1R1nK2R b Kkq - 2 9"};


std::string param_name(size_t p)
{
  using namespace tuner_layout;
  struct block_t
  {
    size_t base;
    const char* name;
  };
  static const block_t blocks[] = {
      {0, "material"},
      {MG_BASE, "psqt_mg"},
      {EG_BASE, "psqt_eg"},
      {MOB_MG_BASE, "mobility_mg"},
      {MOB_EG_BASE, "mobility_eg"},
      {KS_MG_BASE, "king_safety_mg"},
      {KS_EG_BASE, "king_safety_eg"},
      {PP_MG_BASE, "passed_pawn_mg"},
      {PP_EG_BASE, "passed_pawn_eg"},
      {PS_MG_BASE, "pawn_structure_mg"},
      {PS_EG_BASE, "pawn_structure_eg"},
      {PL_MG_BASE, "piece_placement_mg"},
      {PL_EG_BASE, "piece_placement_eg"},
      {TEMPO_MG_BASE, "tempo_mg"},
      {TEMPO_EG_BASE, "tempo_eg"},
      {PF_MG_BASE, "passed_free_mg"},
      {PF_EG_BASE, "passed_free_eg"},
      {PSF_MG_BASE, "passed_safe_mg"},
      {PSF_EG_BASE, "passed_safe_eg"},
      {PKO_MG_BASE, "passed_king_own_mg"},
      {PKO_EG_BASE, "passed_king_own_eg"},
      {PKE_MG_BASE, "passed_king_enemy_mg"},
      {PKE_EG_BASE, "passed_king_enemy_eg"},
      {CP_MG_BASE, "candidate_passer_mg"},
      {CP_EG_BASE, "candidate_passer_eg"},
      {IB_MG_BASE, "isolated_backward_mg"},
      {IB_EG_BASE, "isolated_backward_eg"},
      {ISF_MG_BASE, "isolated_file_mg"},
      {ISF_EG_BASE, "isolated_file_eg"},
      {DBF_MG_BASE, "doubled_file_mg"},
      {DBF_EG_BASE, "doubled_file_eg"},
      {BKR_MG_BASE, "backward_rank_mg"},
      {BKR_EG_BASE, "backward_rank_eg"},
      {PHX_MG_BASE, "phalanx_mg"},
      {PHX_EG_BASE, "phalanx_eg"},
      {SUP_MG_BASE, "supported_mg"},
      {SUP_EG_BASE, "supported_eg"},
      {WKU_MG_BASE, "weak_unopposed_mg"},
      {WKU_EG_BASE, "weak_unopposed_eg"},
      {TPW_MG_BASE, "threat_pawn_mg"},
      {TPW_EG_BASE, "threat_pawn_eg"},
      {TPC_MG_BASE, "threat_piece_mg"},
      {TPC_EG_BASE, "threat_piece_eg"},
      {TMN_MG_BASE, "threat_minor_mg"},
      {TMN_EG_BASE, "threat_minor_eg"},
      {HGP_MG_BASE, "hanging_piece_mg"},
      {HGP_EG_BASE, "hanging_piece_eg"},
      {HGW_MG_BASE, "hanging_pawn_mg"},
      {HGW_EG_BASE, "hanging_pawn_eg"},
      {TKG_MG_BASE, "threat_king_mg"},
      {TKG_EG_BASE, "threat_king_eg"},
      {TPU_MG_BASE, "threat_push_mg"},
      {TPU_EG_BASE, "threat_push_eg"},
      {KSK_MG_BASE, "ks_checks_mg"},
      {KSK_EG_BASE, "ks_checks_eg"},
      {KSW_MG_BASE, "ks_weak_mg"},
      {KSW_EG_BASE, "ks_weak_eg"},
      {KSD_MG_BASE, "ks_defenders_mg"},
      {KSD_EG_BASE, "ks_defenders_eg"},
      {KSS_MG_BASE, "ks_storm_mg"},
      {KSS_EG_BASE, "ks_storm_eg"},
      {KSC_MG_BASE, "ks_curve_mg"},
      {KSC_EG_BASE, "ks_curve_eg"},
      {MOP_MG_BASE, "mopup_mg"},
      {MOP_EG_BASE, "mopup_eg"},
      {EGS_BASE, "endgame_scale"},
      {OUT_MG_BASE, "outpost_mg"},
      {OUT_EG_BASE, "outpost_eg"},
      {SPC_MG_BASE, "space_mg"},
      {SPC_EG_BASE, "space_eg"},
      {PARAM_COUNT, "danger_mg"},
      {PARAM_COUNT + DANGER_INPUTS, "danger_eg"},
  };
  const block_t* found = &blocks[0];
  for (const block_t& b : blocks) {
    if (b.base <= p) { found = &b; }
  }
  return std::string(found->name) + "[" + std::to_string(p - found->base) + "]";
}


double relative(double numeric, double analytic)
{
  const double scale = std::max(std::fabs(numeric), std::fabs(analytic));
  return (scale > 1e-12) ? std::fabs(numeric - analytic) / scale
                         : std::fabs(numeric - analytic);
}


struct fixture_t
{
  dataset_t data;
  std::vector<uint32_t> index;
  std::vector<double> target;
};


std::vector<double> cycling(size_t n)
{
  std::vector<double> t(n);
  for (size_t i = 0; i < n; ++i) {
    t[i] = (i % 3 == 0) ? 1.0 : ((i % 3 == 1) ? 0.5 : 0.0);
  }
  return t;
}


// write_fixture() over any list, then the case's own load_fixture().
fixture_t clamp_fixture(const std::vector<std::string>& fens)
{
  const std::string path = fixture_path();
  {
    std::ofstream out(path);
    REQUIRE(out.good());
    static const double results[3] = {1.0, 0.5, 0.0};
    int score = -280;
    for (size_t i = 0; i < fens.size(); ++i) {
      out << fens[i] << '\t' << results[i % 3] << '\t' << score << '\t'
          << engine_phase(fens[i]) % (GAME_PHASE_MAX + 1) << '\n';
      score += 41;
      if (score > 300) { score -= 600; }
    }
    REQUIRE(out.good());
  }
  fixture_t f;
  REQUIRE(load_fixture(path, &f.data));
  std::filesystem::remove(path);
  REQUIRE(f.data.size() == fens.size());
  f.index = every_row(f.data);
  f.target = results_of(f.data);
  return f;
}


std::vector<std::string> without(const std::vector<std::string>& fens,
                                 const std::vector<std::string>& out)
{
  std::vector<std::string> kept;
  size_t dropped = 0;
  for (const std::string& fen : fens) {
    if (std::find(out.begin(), out.end(), fen) != out.end()) {
      dropped++;
      continue;
    }
    kept.push_back(fen);
  }
  REQUIRE(dropped == out.size());
  return kept;
}


std::vector<double> pushed(double push)
{
  std::vector<double> params(PARAM_COUNT, 0.0);
  tuner_layout::starting_params(params.data());
  for (size_t t = 0; t < KING_SAFETY_COUNT; ++t) {
    params[KS_MG_BASE + t] += push;
    params[KS_EG_BASE + t] += push;
  }
  return params;
}


std::vector<size_t> range(size_t first, size_t last)
{
  std::vector<size_t> cols;
  for (size_t p = first; p < last; ++p) {
    cols.push_back(p);
  }
  return cols;
}


std::vector<double> analytic_of(const model_t& model,
                                const fixture_t& f,
                                const std::vector<double>& params)
{
  std::vector<double> g;
  tuner_trace::gradient(model, f.data, params.data(), 1.0, f.index, 0,
                        f.index.size(), 1, f.target, &g);
  return g;
}


// check_differences()'s numeric derivative, step by column.
double central_one(const model_t& model,
                   const fixture_t& f,
                   std::vector<double>* params,
                   size_t p,
                   double h)
{
  const double saved = (*params)[p];
  (*params)[p] = saved + h;
  const double up =
      tuner_trace::error_range(model, f.data, params->data(), 1.0, f.index, 0,
                               f.index.size(), 1, f.target);
  (*params)[p] = saved - h;
  const double down =
      tuner_trace::error_range(model, f.data, params->data(), 1.0, f.index, 0,
                               f.index.size(), 1, f.target);
  (*params)[p] = saved;
  return (up - down) / (2.0 * h);
}


std::vector<double> central(const model_t& model,
                            const fixture_t& f,
                            std::vector<double> params,
                            const std::vector<size_t>& cols,
                            const std::vector<double>& step)
{
  std::vector<double> numeric(model.param_count, 0.0);
  for (const size_t p : cols) {
    numeric[p] = central_one(model, f, &params, p, step[p]);
  }
  return numeric;
}


std::vector<double> errors_of(const std::vector<double>& numeric,
                              const std::vector<double>& analytic,
                              const std::vector<size_t>& cols)
{
  std::vector<double> err(analytic.size(), -1.0);
  for (const size_t p : cols) {
    err[p] = relative(numeric[p], analytic[p]);
  }
  return err;
}


struct worst_t
{
  double value = 0.0;
  size_t param = 0;
};


// check_differences()'s order: the first column to exceed wins a tie.
worst_t worst_of(const std::vector<double>& err,
                 const std::vector<size_t>& cols,
                 size_t skip = SIZE_MAX)
{
  worst_t w;
  for (const size_t p : cols) {
    if (p == skip) { continue; }
    if (err[p] > w.value) {
      w.value = err[p];
      w.param = p;
    }
  }
  return w;
}


struct scales_t
{
  std::vector<double> b1;
  std::vector<double> b2;
};


scales_t scales(const model_t& model,
                const dataset_t& data,
                std::vector<double> params,
                const std::vector<size_t>& cols)
{
  scales_t s;
  s.b1.assign(model.param_count, 1.0);
  s.b2.assign(model.param_count, 1.0);
  for (const size_t p : cols) {
    const double saved = params[p];
    double largest = 0.0;
    double squares = 0.0;
    size_t moved = 0;
    for (size_t row = 0; row < data.size(); ++row) {
      params[p] = saved + SLOPE_STEP;
      const double up = tuner_trace::score(model, data, row, params.data());
      params[p] = saved - SLOPE_STEP;
      const double down = tuner_trace::score(model, data, row, params.data());
      params[p] = saved;
      const double d = (up - down) / (2.0 * SLOPE_STEP);
      if (d == 0.0) { continue; }
      largest = std::max(largest, std::fabs(d));
      squares += d * d;
      moved++;
    }
    s.b1[p] = std::max(1.0, largest);
    s.b2[p] =
        moved ? std::max(1.0, std::sqrt(squares / static_cast<double>(moved)))
              : 1.0;
  }
  return s;
}


std::vector<double> steps(double h, const std::vector<double>& scale)
{
  std::vector<double> out(scale.size());
  for (size_t p = 0; p < scale.size(); ++p) {
    out[p] = h / scale[p];
  }
  return out;
}


// The case's clamped block: every weight on a clamped site, and S122's curve.
const std::vector<uint8_t>& clamped_block()
{
  static const std::vector<uint8_t> block = [] {
    std::vector<uint8_t> b(PARAM_COUNT, 0);
    for (const tuner_trace::feature_t& f :
         tuner_trace::feature_table().features) {
      if (tuner_trace::clamped_site(f.site)) {
        b[f.mg] = 1;
        b[f.eg] = 1;
      }
    }
    for (const auto& [mg, eg] : tuner_trace::engine_model().groups[0].inputs) {
      b[mg] = 1;
      b[eg] = 1;
    }
    return b;
  }();
  return block;
}


// The script's clauses (1), (2) and (4), as S083_tuner_preconditions.cpp
// reads them.
struct geometry_t
{
  size_t bound = 0;
  double bound_at = 0.0;
  double next = 0.0;
  double kink = 1e300;
  bool binds = false;
  bool clear = false;
  bool silent = false;
};


geometry_t geometry(const fixture_t& f, const std::vector<double>& params)
{
  geometry_t g;
  const double margin = LAZY_EVAL_MARGIN;
  std::vector<uint32_t> binding;
  for (size_t row = 0; row < f.data.size(); ++row) {
    const double two = std::fabs(stage_two(f.data, row, params.data()));
    g.kink = std::min(g.kink, std::fabs(two - margin));
    if (two > margin) {
      binding.push_back(static_cast<uint32_t>(row));
      g.bound_at = std::max(g.bound_at, two);
    } else {
      g.next = std::max(g.next, two);
    }
  }
  g.bound = binding.size();
  g.binds = !binding.empty() && binding.size() < f.data.size();
  g.clear = g.kink > 1.0;
  if (g.binds) {
    std::vector<double> on;
    tuner_trace::gradient(f.data, params.data(), 1.0, binding, 0,
                          binding.size(), 1, f.target, &on);
    double block = 0.0;
    double rest = 0.0;
    for (size_t p = 0; p < PARAM_COUNT; ++p) {
      if (clamped_block()[p]) {
        block = std::max(block, std::fabs(on[p]));
      } else {
        rest = std::max(rest, std::fabs(on[p]));
      }
    }
    g.silent = block == 0.0 && rest > 1e-9;
  }
  return g;
}


struct push_reading_t
{
  int push = 0;
  geometry_t geo;
  std::vector<double> params;
  std::vector<double> analytic;
  scales_t scale;
  std::vector<double> err_today;
  std::vector<double> err_b1;
  std::vector<double> err_b2;
  std::vector<double> err_rich;
  std::vector<double> num_today;
  std::vector<double> num_b1;
  std::vector<double> num_b2;
};


std::vector<push_reading_t> sweep(const fixture_t& f,
                                  bool scaled,
                                  bool richardson)
{
  const model_t& model = tuner_trace::engine_model();
  const std::vector<size_t> cols = range(0, PARAM_COUNT);
  std::vector<push_reading_t> out;

  for (int push = 10; push <= 200; push += 10) {
    push_reading_t r;
    r.push = push;
    r.params = pushed(push);
    r.geo = geometry(f, r.params);
    r.analytic = analytic_of(model, f, r.params);
    r.num_today = central(model, f, r.params, cols,
                          std::vector<double>(PARAM_COUNT, CLAMP_H));
    r.err_today = errors_of(r.num_today, r.analytic, cols);
    if (richardson) {
      const std::vector<double> half =
          central(model, f, r.params, cols,
                  std::vector<double>(PARAM_COUNT, CLAMP_H / 2.0));
      std::vector<double> rich(PARAM_COUNT, 0.0);
      for (const size_t p : cols) {
        rich[p] = (4.0 * half[p] - r.num_today[p]) / 3.0;
      }
      r.err_rich = errors_of(rich, r.analytic, cols);
    }
    if (scaled) {
      r.scale = scales(model, f.data, r.params, cols);
      r.num_b1 = central(model, f, r.params, cols, steps(CLAMP_H, r.scale.b1));
      r.num_b2 = central(model, f, r.params, cols, steps(CLAMP_H, r.scale.b2));
      r.err_b1 = errors_of(r.num_b1, r.analytic, cols);
      r.err_b2 = errors_of(r.num_b2, r.analytic, cols);
    }
    out.push_back(r);
  }
  return out;
}


using errors_member = std::vector<double> push_reading_t::*;


struct pick_t
{
  int push = 0;
  double kink = -1.0;
};


pick_t pick(const std::vector<push_reading_t>& readings,
            errors_member err,
            double limit)
{
  const std::vector<size_t> cols = range(0, PARAM_COUNT);
  pick_t chosen;
  for (const push_reading_t& r : readings) {
    const bool fd = worst_of(r.*err, cols).value <= limit;
    if (r.geo.binds && r.geo.clear && r.geo.silent && fd &&
        r.geo.kink > chosen.kink) {
      chosen.push = r.push;
      chosen.kink = r.geo.kink;
    }
  }
  return chosen;
}


const push_reading_t* at_push(const std::vector<push_reading_t>& readings,
                              int push)
{
  for (const push_reading_t& r : readings) {
    if (r.push == push) { return &r; }
  }
  return nullptr;
}


void print_pick(const char* what,
                const std::vector<push_reading_t>& readings,
                errors_member err,
                double limit)
{
  const pick_t p = pick(readings, err, limit);
  if (p.push == 0) {
    printf("  %-44s limit %.0e: no push from +10 to +200 meets the rule\n",
           what, limit);
    return;
  }
  const push_reading_t& r = *at_push(readings, p.push);
  const worst_t w = worst_of(r.*err, range(0, PARAM_COUNT));
  printf(
      "  %-44s limit %.0e: picks %+d, every row %.2f from the kink; the "
      "case there %.6g at %zu %s, x%.2f under 1e-6\n",
      what, limit, p.push, p.kink, w.value, w.param,
      param_name(w.param).c_str(), CASE_BOUND / w.value);
}


std::string rule_mark(const push_reading_t& r)
{
  std::string why;
  if (!r.geo.binds) { why += " none/all"; }
  if (!r.geo.clear) { why += " kink<=1"; }
  if (r.geo.binds && !r.geo.silent) { why += " not-silent"; }
  return why;
}


void print_sweep(const char* title,
                 const std::vector<push_reading_t>& readings,
                 bool scaled,
                 bool richardson)
{
  const std::vector<size_t> cols = range(0, PARAM_COUNT);
  printf("%s\n", title);
  printf("%5s %5s %8s %6s %7s  %-20s", "push", "bound", "bound at", "next",
         "kink", "today h.005");
  if (scaled) { printf("  %-20s  %-20s", "B1", "B2"); }
  if (richardson) { printf("  %-20s", "Richardson"); }
  printf("  %-26s  %-26s  clauses 1,2,4\n", "1211 today/B1/B2",
         "1213 today/B1/B2");
  for (const push_reading_t& r : readings) {
    const worst_t t = worst_of(r.err_today, cols);
    printf("%+5d %5zu %8.1f %6.1f %7.2f  %9.3g at %-7zu", r.push, r.geo.bound,
           r.geo.bound_at, r.geo.next, r.geo.kink, t.value, t.param);
    if (scaled) {
      const worst_t b1 = worst_of(r.err_b1, cols);
      const worst_t b2 = worst_of(r.err_b2, cols);
      printf("  %9.3g at %-7zu  %9.3g at %-7zu", b1.value, b1.param, b2.value,
             b2.param);
    }
    if (richardson) {
      const worst_t c = worst_of(r.err_rich, cols);
      printf("  %9.3g at %-7zu", c.value, c.param);
    }
    if (scaled) {
      printf("  %8.3g %8.3g %8.3g  %8.3g %8.3g %8.3g",
             r.err_today[SPACE_COUNT_EG], r.err_b1[SPACE_COUNT_EG],
             r.err_b2[SPACE_COUNT_EG], r.err_today[SPACE_PIECES_EG],
             r.err_b1[SPACE_PIECES_EG], r.err_b2[SPACE_PIECES_EG]);
    } else {
      printf("  %8.3g %17s  %8.3g %17s", r.err_today[SPACE_COUNT_EG], "",
             r.err_today[SPACE_PIECES_EG], "");
    }
    printf(" %s\n", rule_mark(r).c_str());
  }

  // Added after the first run, print only: the table's worst parameters
  // named, with what a scaled step did to each where it was worst.
  printf("  the worsts named, at the push each method read it worst:\n");
  for (const push_reading_t& r : readings) {
    std::vector<std::pair<const char*, size_t>> named = {
        {"today", worst_of(r.err_today, cols).param}};
    if (scaled) {
      named.push_back({"B1", worst_of(r.err_b1, cols).param});
      named.push_back({"B2", worst_of(r.err_b2, cols).param});
    }
    if (richardson) {
      named.push_back({"Richardson", worst_of(r.err_rich, cols).param});
    }
    std::vector<std::pair<std::string, size_t>> distinct;
    for (const auto& [method, p] : named) {
      bool seen = false;
      for (auto& d : distinct) {
        if (d.second == p) {
          d.first += std::string("/") + method;
          seen = true;
        }
      }
      if (!seen) { distinct.push_back({method, p}); }
    }
    for (const auto& [method, p] : distinct) {
      printf("    %+4d %-24s %5zu %-24s |g| %9.3e", r.push, method.c_str(), p,
             param_name(p).c_str(), std::fabs(r.analytic[p]));
      if (scaled) {
        printf("  s1 %7.3f s2 %7.3f; rel today %9.3g B1 %9.3g B2 %9.3g",
               r.scale.b1[p], r.scale.b2[p], r.err_today[p], r.err_b1[p],
               r.err_b2[p]);
      }
      printf("\n");
    }
  }
}


// (c): one parameter's analytic gradient times (1 + e), the rest as read.
void plant(const char* method,
           const push_reading_t& r,
           const std::vector<double>& numeric,
           const std::vector<double>& err)
{
  const std::vector<size_t> cols = range(0, PARAM_COUNT);
  std::vector<std::pair<double, size_t>> live;
  for (const size_t p : cols) {
    if (std::fabs(r.analytic[p]) > 1e-12) {
      live.push_back({std::fabs(r.analytic[p]), p});
    }
  }
  std::sort(live.begin(), live.end());
  const size_t smallest = live.front().second;
  const size_t median = live[(live.size() - 1) / 2].second;

  struct target_t
  {
    const char* label;
    size_t param;
  };
  const target_t targets[3] = {{"(i) smallest |g|", smallest},
                               {"(ii) 1213", SPACE_PIECES_EG},
                               {"(iii) median |g|", median}};
  for (const target_t& t : targets) {
    for (const double e : {1e-5, 1e-4}) {
      const double planted =
          relative(numeric[t.param], r.analytic[t.param] * (1.0 + e));
      const double others = worst_of(err, cols, t.param).value;
      const double worst = std::max(others, planted);
      printf(
          "  %-6s %+4d  %-17s %5zu %-22s |g| %9.3e  e %.0e: unplanted "
          "%9.3g, planted %9.3g; case worst %9.3g -> %s at 1e-6, %s at "
          "2e-7\n",
          method, r.push, t.label, t.param, param_name(t.param).c_str(),
          std::fabs(r.analytic[t.param]), e, err[t.param], planted, worst,
          worst >= CASE_BOUND ? "RED  " : "green",
          worst > RULE_LIMIT ? "RED  " : "green");
    }
  }
}


// (d): the ten smallest scaled steps, each read at h_p, h_p / 2 and h_p / 4.
void floor_reading(const char* method,
                   const fixture_t& f,
                   const push_reading_t& r,
                   const std::vector<double>& scale)
{
  const model_t& model = tuner_trace::engine_model();
  std::vector<std::pair<double, size_t>> order;
  for (size_t p = 0; p < PARAM_COUNT; ++p) {
    order.push_back({CLAMP_H / scale[p], p});
  }
  std::sort(order.begin(), order.end());
  std::vector<double> params = r.params;
  for (size_t i = 0; i < 10; ++i) {
    const size_t p = order[i].second;
    const double h = order[i].first;
    printf(
        "  %-3s %+4d %5zu %-22s s %8.3f h_p %9.3e |g| %9.3e: rel at h_p "
        "%9.3g, h_p/2 %9.3g, h_p/4 %9.3g\n",
        method, r.push, p, param_name(p).c_str(), scale[p], h,
        std::fabs(r.analytic[p]),
        relative(central_one(model, f, &params, p, h), r.analytic[p]),
        relative(central_one(model, f, &params, p, h / 2.0), r.analytic[p]),
        relative(central_one(model, f, &params, p, h / 4.0), r.analytic[p]));
  }
}


void top_five(const char* method,
              const push_reading_t& r,
              const std::vector<double>& err,
              const std::vector<double>& scale)
{
  std::vector<std::pair<double, size_t>> order;
  for (size_t p = 0; p < PARAM_COUNT; ++p) {
    order.push_back({err[p], p});
  }
  std::sort(order.rbegin(), order.rend());
  for (size_t i = 0; i < 5; ++i) {
    const size_t p = order[i].second;
    printf(
        "  %-3s %+4d top %zu: %5zu %-22s rel %9.3g  |g| %9.3e  s %8.3f  h_p "
        "%9.3e\n",
        method, r.push, i + 1, p, param_name(p).c_str(), order[i].first,
        std::fabs(r.analytic[p]), scale[p], CLAMP_H / scale[p]);
  }
}


// A case read today, under B1 and under B2, at its own h over its own columns.
struct case_reading_t
{
  worst_t today;
  worst_t b1;
  worst_t b2;
};


case_reading_t read_case(const char* name,
                         const model_t& model,
                         const fixture_t& f,
                         const std::vector<double>& params,
                         const std::vector<size_t>& cols,
                         double h)
{
  const std::vector<double> analytic = analytic_of(model, f, params);
  const scales_t s = scales(model, f.data, params, cols);
  case_reading_t out;
  out.today =
      worst_of(errors_of(central(model, f, params, cols,
                                 std::vector<double>(model.param_count, h)),
                         analytic, cols),
               cols);
  out.b1 = worst_of(errors_of(central(model, f, params, cols, steps(h, s.b1)),
                              analytic, cols),
                    cols);
  out.b2 = worst_of(errors_of(central(model, f, params, cols, steps(h, s.b2)),
                              analytic, cols),
                    cols);
  printf(
      "  %-52s %5zu rows %4zu params: today %9.4g at %4zu %-22s | B1 "
      "%9.4g at %4zu %-22s | B2 %9.4g at %4zu %-22s\n",
      name, f.data.size(), cols.size(), out.today.value, out.today.param,
      param_name(out.today.param).c_str(), out.b1.value, out.b1.param,
      param_name(out.b1.param).c_str(), out.b2.value, out.b2.param,
      param_name(out.b2.param).c_str());
  return out;
}


// The gradient case's non-vacuity over MOB_MG_BASE on: |g| at or under 1e-12,
// S122's curve constant at its seed excepted as the case excepts it.
size_t vacuous(const fixture_t& f, std::string* which)
{
  const std::vector<double> g =
      analytic_of(tuner_trace::engine_model(), f, pushed(0.0));
  size_t count = 0;
  for (size_t p = MOB_MG_BASE; p < PARAM_COUNT; ++p) {
    if (!(std::fabs(g[p]) > 1e-12)) {
      count++;
      *which += " " + std::to_string(p) + " " + param_name(p);
    }
  }
  return count;
}


// The factor case's rows over any list: endgame_rows(true)'s drop.
fixture_t endgame_fixture(const std::vector<std::string>& fens)
{
  game_t game;
  initialize_game_const_data(&game);
  std::vector<double> shipped(PARAM_COUNT, 0.0);
  tuner_layout::starting_params(shipped.data());
  fixture_t f;
  for (const std::string& fen : fens) {
    REQUIRE(load_FEN(fen, &game));
    tuner_trace::row_trace_t trace;
    std::string error;
    REQUIRE(tuner_trace::trace_board(&game.board, &trace, &error));
    dataset_t one;
    tuner_trace::append_row(trace, 0.5f, 0, 0, &one);
    if (tuner_trace::smooth(tuner_trace::engine_model(), one, 0, shipped.data())
            .e1 == 0.0) {
      continue;
    }
    tuner_trace::append_row(trace, 0.5f, 0, 0, &f.data);
  }
  f.index = every_row(f.data);
  f.target = cycling(f.data.size());
  return f;
}


std::vector<size_t> factor_columns()
{
  std::vector<uint8_t> reached(PARAM_COUNT, 0);
  for (size_t p = 0; p < MATERIAL_COUNT; ++p) {
    reached[p] = 1;
  }
  for (const tuner_trace::feature_t& f :
       tuner_trace::feature_table().features) {
    if (f.site == tuner_trace::SITE_POSITIONAL) { reached[f.eg] = 1; }
  }
  for (size_t p = MOP_MG_BASE; p < tuner_layout::ENDGAME_SCALE_END; ++p) {
    reached[p] = 1;
  }
  std::vector<size_t> cols;
  for (size_t p = 0; p < PARAM_COUNT; ++p) {
    if (reached[p]) { cols.push_back(p); }
  }
  return cols;
}


// ------------------------------------------------------------- option A

game_t candidate_game;


// S121_coverage_rows.cpp's, as S124_gradient_rows.cpp has it.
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


bool trace_fen(const std::string& fen, tuner_trace::row_trace_t* trace)
{
  if (!load_FEN(fen, &candidate_game)) { return false; }
  std::string error;
  return tuner_trace::trace_board(&candidate_game.board, trace, &error);
}


std::string with_side_to_move(const std::string& fen, char side)
{
  std::string flipped = fen;
  flipped[fen.find(' ') + 1] = side;
  return flipped;
}


bool loads_either_side(const std::string& fen)
{
  return load_FEN(with_side_to_move(fen, 'w'), &candidate_game) &&
         load_FEN(with_side_to_move(fen, 'b'), &candidate_game);
}


double row_stage_two(const tuner_trace::row_trace_t& trace, const double* p)
{
  dataset_t one;
  tuner_trace::append_row(trace, 0.5f, 0, 0, &one);
  return stage_two(one, 0, p);
}


bool eligible(const std::string& fen,
              const std::string& mirror,
              const double* shipped,
              const double* at_push,
              tuner_trace::row_trace_t* a,
              tuner_trace::row_trace_t* b)
{
  if (split_string(fen).size() != 6) { return false; }
  if (!trace_fen(fen, a) || !trace_fen(mirror, b)) { return false; }
  const double margin = LAZY_EVAL_MARGIN;
  const auto ok = [&](const tuner_trace::row_trace_t& t) {
    return t.phase >= 1 && t.phase <= GAME_PHASE_MAX - 1 &&
           std::fabs(std::fabs(row_stage_two(t, at_push)) - margin) > 1.0 &&
           std::fabs(row_stage_two(t, shipped)) < margin - 1.0 &&
           std::abs(t.engine_white) <= SCORE_LIMIT;
  };
  return ok(*a) && ok(*b) && loads_either_side(fen) &&
         loads_either_side(mirror);
}


struct pair_search_t
{
  std::vector<std::string> rows;  // the base, then each pick
  size_t next_list = 0;           // where all_test_fens() resumes
  size_t next_corpus = 0;         // where the corpus resumes, in rows
  std::set<std::string> tried;
};


// One round of the rule: the first eligible pair raising |dE/d target| at
// A_PUSH to MULTIPLE times the base's. Appends it to s->rows and returns true.
bool find_pair(pair_search_t* s, size_t target)
{
  initialize_game_const_data(&candidate_game);
  std::vector<double> shipped(PARAM_COUNT, 0.0);
  tuner_layout::starting_params(shipped.data());
  const std::vector<double> at = pushed(A_PUSH);
  const model_t& model = tuner_trace::engine_model();

  const fixture_t base = clamp_fixture(s->rows);
  const double base_g = analytic_of(model, base, at)[target];
  const double wanted = MULTIPLE * std::fabs(base_g);
  printf(
      "  TARGET %zu %s at %+.0f over %zu rows: |g| %.6e, the rule wants "
      "%.6e\n",
      target, param_name(target).c_str(), A_PUSH, s->rows.size(),
      std::fabs(base_g), wanted);

  std::set<std::string> held(s->rows.begin(), s->rows.end());
  size_t eligible_count = 0;
  double largest = 0.0;
  std::string largest_fen;

  const auto try_one = [&](const std::string& fen, const char* source,
                           size_t ordinal) {
    if (split_string(fen).size() != 6) { return false; }
    const std::string mirror = canonical_castling(mirror_fen(fen));
    if (held.count(fen) || held.count(mirror) || s->tried.count(fen) ||
        s->tried.count(mirror)) {
      return false;
    }
    s->tried.insert(fen);
    tuner_trace::row_trace_t a;
    tuner_trace::row_trace_t b;
    if (!eligible(fen, mirror, shipped.data(), at.data(), &a, &b)) {
      return false;
    }
    eligible_count++;
    fixture_t with = base;
    static const float results[3] = {1.0f, 0.5f, 0.0f};
    const size_t n = with.data.size();
    tuner_trace::append_row(a, results[n % 3], 0, 0, &with.data);
    tuner_trace::append_row(b, results[(n + 1) % 3], 0, 0, &with.data);
    with.index = every_row(with.data);
    with.target = results_of(with.data);
    const double g = std::fabs(analytic_of(model, with, at)[target]);
    if (g > largest) {
      largest = g;
      largest_fen = fen;
    }
    if (g < wanted) { return false; }
    printf(
        "  PICK after %zu eligible pairs (%s, candidate %zu): |g| %.6e, "
        "x%.2f\n    %s\n    %s\n",
        eligible_count, source, ordinal + 1, g, g / std::fabs(base_g),
        fen.c_str(), mirror.c_str());
    // The shortcut above against the case's own path, written and loaded.
    std::vector<std::string> rows = s->rows;
    rows.push_back(fen);
    rows.push_back(mirror);
    const fixture_t loaded = clamp_fixture(rows);
    const double g_loaded = std::fabs(analytic_of(model, loaded, at)[target]);
    printf("    written and loaded as the case does: |g| %.6e (%s)\n", g_loaded,
           g_loaded == g ? "identical" : "DIFFERS");
    s->rows = rows;
    return true;
  };

  const std::vector<std::string>& list = all_test_fens();
  for (; s->next_list < list.size(); ++s->next_list) {
    if (try_one(list[s->next_list], "all_test_fens()", s->next_list)) {
      ++s->next_list;
      return true;
    }
  }
  printf(
      "  all_test_fens(): no eligible pair qualifies (%zu eligible, the "
      "largest |g| %.6e, %s)\n",
      eligible_count, largest, largest_fen.c_str());

  const char* corpus = std::getenv("S102_CLAMP_OPTIONS_CORPUS");
  if (corpus == nullptr) {
    printf("  S102_CLAMP_OPTIONS_CORPUS not set: the corpus is not read\n");
    return false;
  }
  std::ifstream in(corpus);
  REQUIRE_MESSAGE(in.good(), corpus);
  std::string line;
  size_t row = 0;
  for (; row < s->next_corpus && std::getline(in, line); ++row) {}
  while (row < CORPUS_ROWS && std::getline(in, line)) {
    const std::string fen = line.substr(0, line.find('\t'));
    const bool found = try_one(fen, "S083's corpus", row);
    ++row;
    if (found) {
      s->next_corpus = row;
      return true;
    }
  }
  s->next_corpus = row;
  printf(
      "  S083's corpus, %zu rows: no eligible pair qualifies (%zu eligible "
      "in all, the largest |g| %.6e, %s)\n",
      row, eligible_count, largest, largest_fen.c_str());
  return false;
}


void read_with_rows(const char* what, const std::vector<std::string>& rows)
{
  const fixture_t f = clamp_fixture(rows);
  const std::vector<push_reading_t> readings = sweep(f, false, false);
  print_sweep(what, readings, false, false);
  const push_reading_t& at40 = *at_push(readings, 40);
  const worst_t w = worst_of(at40.err_today, range(0, PARAM_COUNT));
  printf(
      "  the clamp case at +40 (the carried CLAMP_PUSH): %.6g at %zu %s, "
      "%s\n",
      w.value, w.param, param_name(w.param).c_str(),
      w.value < CASE_BOUND ? "green" : "RED");
  print_pick("the script's rule, today's step", readings,
             &push_reading_t::err_today, RULE_LIMIT);
  const model_t& model = tuner_trace::engine_model();
  const std::vector<double> shipped = pushed(0.0);
  const std::vector<size_t> cols = range(0, PARAM_COUNT);
  const worst_t main =
      worst_of(errors_of(central(model, f, shipped, cols,
                                 std::vector<double>(PARAM_COUNT, CASE_H)),
                         analytic_of(model, f, shipped), cols),
               cols);
  printf("  the gradient case with these rows: %.6g at %zu %s\n", main.value,
         main.param, param_name(main.param).c_str());
}

}  // namespace s102_clamp_options


using namespace s102_clamp_options;


TEST_CASE("S102 clamp options 1: the clamp sweep, today, B, C and E")
{
  REQUIRE(SPACE_COUNT_EG == 1211);
  REQUIRE(SPACE_PIECES_EG == 1213);

  const fixture_t f = clamp_fixture(positions);
  printf("== 1. the clamp case's sweep on the %zu rows, +10 to +200 by 10\n",
         f.data.size());

  // The check that this reproduces the case: check_differences() itself at
  // +40, against this program's central difference at s_p = 1.
  {
    const std::vector<double> at = pushed(40.0);
    const std::vector<double> g =
        analytic_of(tuner_trace::engine_model(), f, at);
    const difference_check_t c =
        check_differences(tuner_trace::engine_model(), f.data, at, 1.0, f.index,
                          f.target, g, CLAMP_H);
    printf(
        "reproduction: check_differences() at +40, h 0.005: %.6g at %zu "
        "(the case's MESSAGE read 1.29173e-06 at 1211)\n",
        c.worst, c.worst_param);
  }

  const std::vector<push_reading_t> readings = sweep(f, true, true);
  print_sweep(
      "columns: worst relative error and its parameter; 1211 and 1213 "
      "each method's own error",
      readings, true, true);
  {
    const worst_t w =
        worst_of(at_push(readings, 40)->err_today, range(0, PARAM_COUNT));
    printf("this program's today at +40: %.6g at %zu\n", w.value, w.param);
  }

  printf(
      "\n== picks: the script's rule, its clause (3) as each option "
      "reads it\n");
  print_pick("today (central h 0.005)", readings, &push_reading_t::err_today,
             RULE_LIMIT);
  print_pick("E: today's step, the limit raised", readings,
             &push_reading_t::err_today, 4e-7);
  print_pick("E: today's step, the limit raised", readings,
             &push_reading_t::err_today, 1e-6);
  print_pick("C: Richardson at h 0.005", readings, &push_reading_t::err_rich,
             RULE_LIMIT);
  print_pick("C: Richardson at h 0.005", readings, &push_reading_t::err_rich,
             1e-6);
  print_pick("B1: h / max |D|", readings, &push_reading_t::err_b1, RULE_LIMIT);
  print_pick("B2: h / rms D", readings, &push_reading_t::err_b2, RULE_LIMIT);

  const pick_t b1 = pick(readings, &push_reading_t::err_b1, RULE_LIMIT);
  const pick_t b2 = pick(readings, &push_reading_t::err_b2, RULE_LIMIT);
  const push_reading_t& r40 = *at_push(readings, 40);
  const push_reading_t& rb1 = *at_push(readings, b1.push ? b1.push : 40);
  const push_reading_t& rb2 = *at_push(readings, b2.push ? b2.push : 40);

  printf(
      "\n== B: the five worst at each B's pick (+40 where it picks "
      "none)\n");
  top_five("B1", rb1, rb1.err_b1, rb1.scale.b1);
  top_five("B2", rb2, rb2.err_b2, rb2.scale.b2);
  printf("  and at +40:\n");
  top_five("B1", r40, r40.err_b1, r40.scale.b1);
  top_five("B2", r40, r40.err_b2, r40.scale.b2);

  printf(
      "\n== B (c): plants, the analytic gradient times (1 + e) at one "
      "parameter\n");
  std::vector<int> plant_pushes = {40};
  for (const int p : {rb1.push, rb2.push}) {
    if (std::find(plant_pushes.begin(), plant_pushes.end(), p) ==
        plant_pushes.end()) {
      plant_pushes.push_back(p);
    }
  }
  for (const int push : plant_pushes) {
    const push_reading_t& r = *at_push(readings, push);
    plant("today", r, r.num_today, r.err_today);
    plant("B1", r, r.num_b1, r.err_b1);
    plant("B2", r, r.num_b2, r.err_b2);
  }

  printf(
      "\n== B (d): the cancellation floor, the ten smallest h_p at each "
      "B's pick\n");
  floor_reading("B1", f, rb1, rb1.scale.b1);
  floor_reading("B2", f, rb2, rb2.scale.b2);
}


TEST_CASE("S102 clamp options 2: the other finite-difference cases")
{
  const model_t& model = tuner_trace::engine_model();
  printf(
      "\n== 2. the file's other finite-difference cases, today and under "
      "B, with and without the pairs\n");

  {
    const std::vector<double> shipped = pushed(0.0);
    const std::vector<size_t> cols = range(0, PARAM_COUNT);
    const std::vector<std::string> no_s101 =
        without(positions, {S101_PAIR[0], S101_PAIR[1]});
    const std::vector<std::string> no_both = without(
        positions, {S101_PAIR[0], S101_PAIR[1], S135_PAIR[0], S135_PAIR[1]});
    const struct
    {
      const char* name;
      const std::vector<std::string>* rows;
    } fixtures[3] = {
        {"gradient case, the landed fixture", &positions},
        {"gradient case, without DEC-316's S101/S122 pair", &no_s101},
        {"gradient case, without that pair and S135's", &no_both},
    };
    for (const auto& x : fixtures) {
      const fixture_t f = clamp_fixture(*x.rows);
      read_case(x.name, model, f, shipped, cols, CASE_H);
      std::string which;
      const size_t n = vacuous(f, &which);
      printf(
          "    non-vacuity: %zu parameters from MOB_MG_BASE at or under "
          "1e-12%s\n",
          n, which.c_str());
    }
  }

  {
    std::vector<double> params(PARAM_COUNT, 0.0);
    tuner_layout::starting_params(params.data());
    force_endgame_family(&params);
    const std::vector<size_t> cols = factor_columns();
    const fixture_t with =
        endgame_fixture(test_endgame_positions::population());
    const fixture_t without_pair =
        endgame_fixture(test_endgame_positions::placements());
    REQUIRE(with.data.size() == endgame_rows(true).size());
    read_case("factor case, population() (DEC-356's pair in)", model, with,
              params, cols, CASE_H);
    read_case("factor case, placements() (DEC-356's pair out)", model,
              without_pair, params, cols, CASE_H);
  }

  {
    const model_t danger = danger_model();
    fixture_t f;
    f.data = danger_positions();
    f.index = every_row(f.data);
    f.target = cycling(f.data.size());
    std::vector<double> params(danger.param_count, 0.0);
    tuner_layout::starting_params(params.data());
    for (size_t i = 0; i < DANGER_INPUTS; ++i) {
      params[PARAM_COUNT + i] = 6.0 + i;
      params[PARAM_COUNT + DANGER_INPUTS + i] = 3.0 + i;
    }
    read_case("nonlinear group case, the danger model", danger, f, params,
              range(PARAM_COUNT, danger.param_count), CASE_H);
  }
}


TEST_CASE("S102 clamp options 3: the clamp sweep without the pairs")
{
  printf("\n== 3. the clamp sweep with the pairs out, today and under B\n");
  const std::vector<std::string> no_s101 =
      without(positions, {S101_PAIR[0], S101_PAIR[1]});
  const std::vector<std::string> no_both = without(
      positions, {S101_PAIR[0], S101_PAIR[1], S135_PAIR[0], S135_PAIR[1]});
  for (const auto* rows : {&no_s101, &no_both}) {
    const fixture_t f = clamp_fixture(*rows);
    const std::vector<push_reading_t> readings = sweep(f, true, false);
    const std::string title =
        std::to_string(f.data.size()) + " rows (" +
        (rows == &no_s101 ? "S101/S122's pair out" : "both DEC-316 pairs out") +
        ")";
    print_sweep(title.c_str(), readings, true, false);
    print_pick("today", readings, &push_reading_t::err_today, RULE_LIMIT);
    print_pick("B1", readings, &push_reading_t::err_b1, RULE_LIMIT);
    print_pick("B2", readings, &push_reading_t::err_b2, RULE_LIMIT);
  }
}


TEST_CASE("S102 clamp options 4: options A and A2, DEC-316's rows")
{
  printf("\n== 4. option A: DEC-316's pair for 1211 at +40\n");
  pair_search_t s;
  s.rows = positions;
  if (!find_pair(&s, SPACE_COUNT_EG)) {
    printf("option A: no pair; A2 not read\n");
    return;
  }
  for (size_t i = positions.size(); i < s.rows.size(); ++i) {
    printf("PICK A %s\n", s.rows[i].c_str());
  }
  read_with_rows("the sweep with A's pair, today's step", s.rows);

  printf("\n== option A2: a further pair for 1213 at +40\n");
  const size_t before = s.rows.size();
  if (!find_pair(&s, SPACE_PIECES_EG)) {
    printf("option A2: no pair\n");
    return;
  }
  for (size_t i = before; i < s.rows.size(); ++i) {
    printf("PICK A2 %s\n", s.rows[i].c_str());
  }
  read_with_rows("the sweep with A's and A2's pairs, today's step", s.rows);
}
