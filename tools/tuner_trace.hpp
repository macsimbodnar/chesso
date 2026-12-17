#pragma once
// The tuner's model of evaluate(), read from evaluate() itself. S262.
//
// Until S262 the tuner fitted tools/eval_model.hpp, a hand-written copy of the
// evaluation -- its own feature extractors, its own sum -- held to the engine
// by tests/test_eval_model.cpp to within the truncation bound, and its gradient
// was a third copy whose comments record three terms whose block was forgotten
// and whose weights came back exactly as they went in. Here the engine's trace
// build (src/eval_trace.hpp, CHESSO_TRACE) records, per position, the
// coefficient of every weight evaluate() applies, and the model below is a sum
// over those records. A new linear term costs its trace call in evaluation.cpp,
// its line in term_layout() below and its parameters' block in
// tools/tuner_layout.hpp; nothing here re-derives what it counts, and one loop
// differentiates every term the trace records.
//
// Implemented from the descriptions in Grant, "Evaluation & Tuning in Chess
// Engines" (2020) -- the wrapped evaluation, the sparse per-position
// coefficient layout, the derivatives of linear terms and of a per-side
// transform -- and the Chess Programming Wiki's "Texel's Tuning Method" for the
// objective. DEC-221: no engine's tuner source was read.
//
// **The contract is an identity, and it is checked on every row loaded.**
// exact_score() recomputes a row's score from its trace with the engine's own
// integer arithmetic -- the four truncating tapers, the clamp over stage two --
// and at the weights the engine was built with it equals evaluate() exactly.
// load() checks that on every row it reads and the tuner refuses a corpus on
// which it fails: a trace that disagrees with the engine is a model of a
// different function, which is the failure tools/eval_model.hpp could only
// bound.
//
// **What the fit descends is the smooth relaxation of that score**, score()
// below: the same sum with every taper exact in floating point instead of
// truncated, and the clamp kept. Truncation is dropped because a step function
// has no derivative to descend; it moves a row by less than one centipawn per
// taper that rounds, four at most (3 (T - 1) / T while tempo is zero,
// 4 (T - 1) / T once it is not, T = GAME_PHASE_MAX). The clamp is kept, and
// differentiated exactly -- gradient() below has why, and that it reverses the
// treatment the tuner had before S262.
//
// S124's endgame scale factor (DEC-350 (5)) is a product, f_c times E1, and
// carried here in full: the row's two candidate cells, a byte each, picked by
// the sign of E1 at the weights being read; the factor inside exact_parts()'s
// one positional division, smooth()'s (f_c / F - 1) E1 w_eg, and gradient()'s
// chain rule into the cells, the material and the positional endgame weights.
//
// Nonlinear groups -- a per-side transform of a weighted sum, the shape a
// king-safety curve takes -- are carried by the same records: each side's
// coefficients, not their difference, and a model_t that names the group's
// transform. S122's curve is the one evaluate() has (DEC-344): inside the
// clamp, at the king safety site, and exact_score() carries its integer
// arithmetic. tests/test_tuner_gradient.cpp also fits a synthetic one, outside
// the clamp, through this path.
#include <algorithm>
#include <chrono>
#include <cinttypes>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <limits>
#include <sstream>
#include <string>
#include <thread>
#include <utility>
#include <vector>
#include "bitboard.hpp"
#include "data_structures.hpp"
#include "eval_trace.hpp"
#include "evaluation.hpp"
#include "tuner_layout.hpp"
#include "tuner_split.hpp"
#include "tuner_target.hpp"

#ifndef CHESSO_TRACE
#error "tools/tuner_trace.hpp reads the trace build: link chesso_engine_trace"
#endif

namespace tuner_trace
{

using eval_trace::term_t;
using tuner_target::LN10_OVER_400;
using tuner_target::sigmoid;


// ---------------------------------------------------------------- the layout
//
// Where each term's weighted sum goes once evaluate() has it, which is fixed by
// where the term sits in src/evaluation.cpp and is the one thing the trace does
// not record. exact_score() is what keeps this table honest: put a term on the
// wrong site and the rows where the two tapers round differently disagree with
// evaluate().
//
//   MATERIAL    board->material, added untapered in evaluate_cheap()
//   POSITIONAL  board->psqt plus the pawn terms (S123's and S125's families
//               among them), one taper
//               and S124's mop-up and S102's outposts and space, and S124's
//               factor scales E1 -- the material and this site's endgame
//               sum -- inside that taper
//   TEMPO       its own taper, added after the side-to-move sign
//   MOBILITY    its own taper, in evaluate_expensive(); S101's threat family
//               is summed into its pair, so it shares that one taper
//   KING_SAFETY its own taper, and the two summed and clamped to the margin;
//               S122's linear groups are summed into its pair, and its curve
//               is added to the pair's halves before that taper
enum site_t : uint8_t
{
  SITE_MATERIAL,
  SITE_POSITIONAL,
  SITE_TEMPO,
  SITE_MOBILITY,
  SITE_KING_SAFETY,
  SITE_COUNT
};

constexpr bool clamped_site(site_t site)
{ return site == SITE_MOBILITY || site == SITE_KING_SAFETY; }

constexpr uint32_t NO_PARAM = std::numeric_limits<uint32_t>::max();

// One weight array pair of the evaluation: how many entries, where its
// middlegame and endgame halves sit in the parameter vector, and its site. An
// untapered array has one half, `eg_base` NO_PARAM.
struct term_layout_t
{
  size_t width;
  uint32_t mg_base;
  uint32_t eg_base;
  site_t site;
};

// The trace's terms against tools/tuner_layout.hpp's vector. The declaration a
// new linear term adds, beside its trace call and its weights.
inline term_layout_t term_layout(term_t term)
{
  using namespace tuner_layout;

  switch (term) {
    case eval_trace::TERM_MATERIAL:
      return {MATERIAL_COUNT, 0, NO_PARAM, SITE_MATERIAL};
    case eval_trace::TERM_PSQT:
      return {SQUARE_COUNT, MG_BASE, EG_BASE, SITE_POSITIONAL};
    case eval_trace::TERM_MOBILITY:
      return {MOBILITY_COUNT, MOB_MG_BASE, MOB_EG_BASE, SITE_MOBILITY};
    case eval_trace::TERM_KING_SAFETY:
      return {KING_SAFETY_COUNT, KS_MG_BASE, KS_EG_BASE, SITE_KING_SAFETY};
    case eval_trace::TERM_PASSED_PAWN:
      return {PASSED_PAWN_COUNT, PP_MG_BASE, PP_EG_BASE, SITE_POSITIONAL};
    case eval_trace::TERM_PAWN_STRUCTURE:
      return {PAWN_STRUCTURE_COUNT, PS_MG_BASE, PS_EG_BASE, SITE_POSITIONAL};
    case eval_trace::TERM_PIECE_PLACEMENT:
      return {PIECE_PLACEMENT_COUNT, PL_MG_BASE, PL_EG_BASE, SITE_POSITIONAL};
    case eval_trace::TERM_TEMPO:
      return {TEMPO_COUNT, TEMPO_MG_BASE, TEMPO_EG_BASE, SITE_TEMPO};
    // S123's family is summed into the pawn terms' pair in stage one, so it
    // shares their one taper and adds no truncating division.
    case eval_trace::TERM_PASSED_FREE:
      return {PASSED_FREE_COUNT, PF_MG_BASE, PF_EG_BASE, SITE_POSITIONAL};
    case eval_trace::TERM_PASSED_SAFE:
      return {PASSED_SAFE_COUNT, PSF_MG_BASE, PSF_EG_BASE, SITE_POSITIONAL};
    case eval_trace::TERM_PASSED_KING_OWN:
      return {PASSED_KING_COUNT, PKO_MG_BASE, PKO_EG_BASE, SITE_POSITIONAL};
    case eval_trace::TERM_PASSED_KING_ENEMY:
      return {PASSED_KING_COUNT, PKE_MG_BASE, PKE_EG_BASE, SITE_POSITIONAL};
    case eval_trace::TERM_CANDIDATE_PASSER:
      return {CANDIDATE_PASSER_COUNT, CP_MG_BASE, CP_EG_BASE, SITE_POSITIONAL};
    // S125's family, summed into the same pair in stage one, so the same one
    // taper.
    case eval_trace::TERM_ISOLATED_BACKWARD:
      return {ISOLATED_BACKWARD_COUNT, IB_MG_BASE, IB_EG_BASE, SITE_POSITIONAL};
    case eval_trace::TERM_ISOLATED_FILE:
      return {ISOLATED_FILE_COUNT, ISF_MG_BASE, ISF_EG_BASE, SITE_POSITIONAL};
    case eval_trace::TERM_DOUBLED_FILE:
      return {DOUBLED_FILE_COUNT, DBF_MG_BASE, DBF_EG_BASE, SITE_POSITIONAL};
    case eval_trace::TERM_BACKWARD_RANK:
      return {BACKWARD_RANK_COUNT, BKR_MG_BASE, BKR_EG_BASE, SITE_POSITIONAL};
    case eval_trace::TERM_PHALANX:
      return {PHALANX_COUNT, PHX_MG_BASE, PHX_EG_BASE, SITE_POSITIONAL};
    case eval_trace::TERM_SUPPORTED:
      return {SUPPORTED_COUNT, SUP_MG_BASE, SUP_EG_BASE, SITE_POSITIONAL};
    case eval_trace::TERM_WEAK_UNOPPOSED:
      return {WEAK_UNOPPOSED_COUNT, WKU_MG_BASE, WKU_EG_BASE, SITE_POSITIONAL};
    // S101's family, summed into mobility's pair in stage two, so the same
    // taper and under the clamp; exact_score() and gradient() read it from the
    // site.
    case eval_trace::TERM_THREAT_PAWN:
      return {THREAT_PAWN_COUNT, TPW_MG_BASE, TPW_EG_BASE, SITE_MOBILITY};
    case eval_trace::TERM_THREAT_PIECE:
      return {THREAT_PIECE_COUNT, TPC_MG_BASE, TPC_EG_BASE, SITE_MOBILITY};
    case eval_trace::TERM_THREAT_MINOR:
      return {THREAT_MINOR_COUNT, TMN_MG_BASE, TMN_EG_BASE, SITE_MOBILITY};
    case eval_trace::TERM_HANGING_PIECE:
      return {HANGING_PIECE_COUNT, HGP_MG_BASE, HGP_EG_BASE, SITE_MOBILITY};
    case eval_trace::TERM_HANGING_PAWN:
      return {HANGING_PAWN_COUNT, HGW_MG_BASE, HGW_EG_BASE, SITE_MOBILITY};
    case eval_trace::TERM_THREAT_KING:
      return {THREAT_KING_COUNT, TKG_MG_BASE, TKG_EG_BASE, SITE_MOBILITY};
    case eval_trace::TERM_THREAT_PUSH:
      return {THREAT_PUSH_COUNT, TPU_MG_BASE, TPU_EG_BASE, SITE_MOBILITY};
    // S122's family, summed into king safety's pair in stage two, so its taper
    // and under the clamp. The curve's width is its inputs': it is a group's
    // term (group_of_term() below), recorded per side, and has no feature.
    case eval_trace::TERM_KS_CHECKS:
      return {KS_CHECKS_COUNT, KSK_MG_BASE, KSK_EG_BASE, SITE_KING_SAFETY};
    case eval_trace::TERM_KS_WEAK:
      return {KS_WEAK_COUNT, KSW_MG_BASE, KSW_EG_BASE, SITE_KING_SAFETY};
    case eval_trace::TERM_KS_DEFENDERS:
      return {KS_DEFENDERS_COUNT, KSD_MG_BASE, KSD_EG_BASE, SITE_KING_SAFETY};
    case eval_trace::TERM_KS_STORM:
      return {KS_STORM_COUNT, KSS_MG_BASE, KSS_EG_BASE, SITE_KING_SAFETY};
    case eval_trace::TERM_KS_CURVE:
      return {KS_CURVE_COUNT, KSC_MG_BASE, KSC_EG_BASE, SITE_KING_SAFETY};
    // S124's mop-up, summed into stage one's pair, so the positional taper.
    case eval_trace::TERM_MOPUP:
      return {MOPUP_COUNT, MOP_MG_BASE, MOP_EG_BASE, SITE_POSITIONAL};
    // S102's outposts and space, summed into the same pair (space's count and
    // open-files product through the pawn entry's score), so the same taper,
    // inside E1.
    case eval_trace::TERM_OUTPOST:
      return {OUTPOST_COUNT, OUT_MG_BASE, OUT_EG_BASE, SITE_POSITIONAL};
    case eval_trace::TERM_SPACE:
      return {SPACE_COUNT, SPC_MG_BASE, SPC_EG_BASE, SITE_POSITIONAL};
    case eval_trace::TERM_COUNT:
      break;
  }

  return {0, NO_PARAM, NO_PARAM, SITE_COUNT};
}


// Which group of engine_model() a per-side trace entry feeds, -1 for a linear
// term. A term evaluate() records with EVAL_TRACE_SIDE gets its group declared
// in engine_model() and its index here, and until then load() refuses its
// records rather than dropping them. S122's curve is group 0.
inline int group_of_term(term_t term)
{ return (term == eval_trace::TERM_KS_CURVE) ? 0 : -1; }


// A feature is one coefficient slot of a row: one entry of one linear term,
// and so one parameter pair. Numbered term by term in term_t's order, so the
// dataset stores a 16-bit feature and not a 32-bit parameter twice. A group's
// term has none: its parameters are its group's inputs.
struct feature_t
{
  uint32_t mg;
  uint32_t eg;
  site_t site;
};

struct feature_table_t
{
  std::vector<feature_t> features;
  uint32_t base[eval_trace::TERM_COUNT + 1];
};

inline const feature_table_t& feature_table()
{
  static const feature_table_t table = [] {
    feature_table_t out;
    uint32_t next = 0;

    for (int t = 0; t < eval_trace::TERM_COUNT; ++t) {
      const term_layout_t layout = term_layout(static_cast<term_t>(t));
      out.base[t] = next;

      if (group_of_term(static_cast<term_t>(t)) >= 0) { continue; }

      for (size_t i = 0; i < layout.width; ++i) {
        const uint32_t eg = (layout.eg_base == NO_PARAM)
                                ? NO_PARAM
                                : layout.eg_base + static_cast<uint32_t>(i);
        out.features.push_back(
            {layout.mg_base + static_cast<uint32_t>(i), eg, layout.site});
      }

      next += static_cast<uint32_t>(layout.width);
    }

    out.base[eval_trace::TERM_COUNT] = next;
    return out;
  }();

  return table;
}


// ------------------------------------------------------- nonlinear groups
//
// A group's score is a transform of each side's own weighted sum, subtracted:
//
//   x[side] = sum_i coef[side][i] * w[i]              (mg and eg halves apart)
//   group   = sign * (T(x[WHITE]) - T(x[BLACK])), each half, then tapered
//
// tapered as the linear terms are, and either outside the clamp, added to the
// score after it, or `clamped`: added to stage two before the clamp, as
// S122's curve is (DEC-344 (2)), so a row the clamp binds on gives it nothing.
// The one transform provided is the one that curve is written for, T(x) =
// max(0, x)^2 / divisor: convex, zero below zero, and with a derivative of
// exactly zero at x = 0 -- which is why a group of these cannot start from
// zero weights. The curve starts from its constant (DEC-344 (2)), and
// derive_seed() is S262's other answer (DEC-134 form b).
enum transform_t : uint8_t
{
  TRANSFORM_SQUARED_POSITIVE
};

inline double transform(transform_t, double divisor, double x)
{
  const double positive = (x > 0.0) ? x : 0.0;
  return positive * positive / divisor;
}

inline double transform_slope(transform_t, double divisor, double x)
{ return (x > 0.0) ? 2.0 * x / divisor : 0.0; }

struct group_t
{
  std::string name;
  transform_t transform = TRANSFORM_SQUARED_POSITIVE;
  double divisor = 1.0;
  double sign = 1.0;
  bool clamped = false;
  // One (mg, eg) parameter pair per input, in input order.
  std::vector<std::pair<uint32_t, uint32_t>> inputs;
};

// What is being fitted: how long the vector is, and the groups on top of the
// linear terms. The engine's own is tools/tuner_layout.hpp's PARAM_COUNT, 831
// since S135, 955 since S121 and 1171 since S122, and S122's curve; a test
// grows it to fit a synthetic group.
struct model_t
{
  size_t param_count = tuner_layout::PARAM_COUNT;
  std::vector<group_t> groups;
};

// S122's curve (src/evaluation.hpp): White's king's T less Black's taken off
// White's score, so its sign is -1, at the engine's divisor, inside the clamp,
// one input per ks_curve_input_t.
inline const model_t& engine_model()
{
  static const model_t model = [] {
    model_t m;
    group_t curve;
    curve.name = "ks_curve";
    curve.divisor = KS_CURVE_DIVISOR;
    curve.sign = -1.0;
    curve.clamped = true;

    for (size_t i = 0; i < tuner_layout::KS_CURVE_COUNT; ++i) {
      curve.inputs.push_back(
          {static_cast<uint32_t>(tuner_layout::KSC_MG_BASE + i),
           static_cast<uint32_t>(tuner_layout::KSC_EG_BASE + i)});
    }

    m.groups.push_back(curve);
    return m;
  }();

  return model;
}


// ---------------------------------------------------------------- the data
//
// One row is the sparse list of (feature, coefficient) its trace summed to,
// zeros dropped, plus the per-side entries of any group. Measured storage and
// extraction time are in DEV_MANUAL.md and the S262 step file.
struct entry_t
{
  uint16_t feature;
  int16_t coef;
};

struct side_entry_t
{
  uint8_t group;
  uint8_t side;  // 0 White, 1 Black
  uint16_t input;
  int16_t coef;
};

struct dataset_t
{
  std::vector<entry_t> entries;
  std::vector<uint32_t> offsets{0};  // rows + 1, into `entries`
  std::vector<side_entry_t> side_entries;
  std::vector<uint32_t> side_offsets{0};  // rows + 1, into `side_entries`

  // The phase evaluate() tapered on, as the trace recorded it: the engine's
  // own, so a corpus's stored phase column is read for its range and nothing
  // else (2026-09-10_adversarial-F36 was the copy trusting it).
  std::vector<uint8_t> phase;

  // +1 White to move, -1 Black: what turns the White-relative scores here
  // into evaluate()'s side-to-move-relative one.
  std::vector<int8_t> stm;

  std::vector<float> result;
  // datagen's search score, White relative, for --lambda. S075.
  std::vector<int16_t> score;
  // The ply each row stands at; the S066 split reads it and nothing else.
  std::vector<uint32_t> ply;
  // datagen's game id a row, 0 without the column, for the split to cut where
  // it changes. S399. Filled by load() alone: a dataset built row by row with
  // append_row() leaves it empty, which game_starts() reads as no ids.
  std::vector<uint32_t> game;

  // S124: the row's two candidate cells, 2 * row the cell if White is the
  // strong side and 2 * row + 1 if Black is, eval_trace::NO_CELL for none.
  // Both, because which side is strong is E1's sign and moves with a fit.
  std::vector<uint8_t> cells;

  size_t size() const { return phase.size(); }
};


// The candidate E1's sign picks: White's for E1 > 0, Black's for E1 < 0, and
// none at 0, where the factor's term is zero whichever cell it were.
inline uint8_t picked_cell(const dataset_t& data, size_t row, double e1)
{
  if (e1 > 0.0) { return data.cells[2 * row]; }
  if (e1 < 0.0) { return data.cells[2 * row + 1]; }
  return eval_trace::NO_CELL;
}


// One position's trace, summed per feature. `engine_white` is what evaluate()
// returned, turned White relative, for the identity check.
struct row_trace_t
{
  std::vector<entry_t> entries;
  std::vector<side_entry_t> side_entries;
  uint8_t cells[2] = {eval_trace::NO_CELL, eval_trace::NO_CELL};
  int phase = 0;
  int stm = 1;
  int engine_white = 0;
};


// Sums one evaluate() record per feature into `out`'s entries, zeros dropped,
// and its per-side entries into their groups. False, with `error` saying why,
// on a record the dataset cannot hold: one past its capacity, without a usable
// phase, with an index outside its term, a per-side entry for a term no group
// is declared for, a White-minus-Black entry for a group's term, which has no
// feature to sum it into, or a summed coefficient outside int16. The summing
// buffer is thread local and left all zero on every return, refused or not, so
// a refused record cannot leak into the next. Split from trace_board() so a
// test can hand it a record evaluate() could not write.
inline bool sum_record(const eval_trace::record_t& record,
                       row_trace_t* out,
                       std::string* error)
{
  thread_local std::vector<int32_t> dense;

  const feature_table_t& table = feature_table();

  if (dense.size() != table.features.size()) {
    dense.assign(table.features.size(), 0);
  }

  const auto refuse = [&](const char* why) {
    std::fill(dense.begin(), dense.end(), 0);
    *error = why;
    return false;
  };

  if (record.overflow) { return refuse("the trace overflowed its record"); }

  if (record.phase < 0 || record.phase > GAME_PHASE_MAX) {
    return refuse("the trace recorded no usable phase");
  }

  for (const uint8_t cell : record.cells) {
    if (cell != eval_trace::NO_CELL && cell >= ENDGAME_CELL_COUNT) {
      return refuse("a candidate cell outside the factor's thirteen");
    }
  }

  out->entries.clear();
  out->side_entries.clear();

  for (size_t i = 0; i < record.count; ++i) {
    const eval_trace::entry_t& e = record.entries[i];

    if (e.term >= eval_trace::TERM_COUNT ||
        e.index >= term_layout(e.term).width) {
      return refuse("a trace entry outside its term");
    }

    if (e.side != eval_trace::SIDE_BOTH) {
      const int group = group_of_term(e.term);

      if (group < 0) {
        return refuse(
            "a per-side trace entry for a term no group is declared for");
      }

      out->side_entries.push_back({static_cast<uint8_t>(group),
                                   static_cast<uint8_t>(e.side), e.index,
                                   static_cast<int16_t>(e.coef)});
      continue;
    }

    if (group_of_term(e.term) >= 0) {
      return refuse("a White-minus-Black trace entry for a group's term");
    }

    dense[table.base[e.term] + e.index] += e.coef;
  }

  // In feature order, zeros dropped: a White and a Black piece on the same
  // mirrored square cancel here, and so do the many zero mobility counts.
  for (size_t f = 0; f < dense.size(); ++f) {
    const int32_t coef = dense[f];
    dense[f] = 0;

    if (coef == 0) { continue; }

    if (coef < std::numeric_limits<int16_t>::min() ||
        coef > std::numeric_limits<int16_t>::max()) {
      return refuse("a trace coefficient outside int16");
    }

    out->entries.push_back(
        {static_cast<uint16_t>(f), static_cast<int16_t>(coef)});
  }

  out->phase = record.phase;
  out->cells[0] = record.cells[0];
  out->cells[1] = record.cells[1];
  return true;
}


// Runs evaluate() on `board` with the trace on and sums what it recorded.
// False, with `error` saying why, on a record sum_record() refuses.
inline bool trace_board(const board_t* board,
                        row_trace_t* out,
                        std::string* error)
{
  thread_local eval_trace::record_t record;

  record.clear();
  eval_trace::sink = &record;
  const int engine = evaluate(board);
  eval_trace::sink = nullptr;

  if (!sum_record(record, out, error)) { return false; }

  out->stm = (board->active_color == WHITE) ? 1 : -1;
  out->engine_white = out->stm * engine;

  return true;
}


inline void append_row(const row_trace_t& trace,
                       float result,
                       int16_t score,
                       uint32_t ply,
                       dataset_t* data)
{
  data->entries.insert(data->entries.end(), trace.entries.begin(),
                       trace.entries.end());
  data->offsets.push_back(static_cast<uint32_t>(data->entries.size()));
  data->side_entries.insert(data->side_entries.end(),
                            trace.side_entries.begin(),
                            trace.side_entries.end());
  data->side_offsets.push_back(
      static_cast<uint32_t>(data->side_entries.size()));
  data->phase.push_back(static_cast<uint8_t>(trace.phase));
  data->stm.push_back(static_cast<int8_t>(trace.stm));
  data->result.push_back(result);
  data->score.push_back(score);
  data->ply.push_back(ply);
  data->cells.push_back(trace.cells[0]);
  data->cells.push_back(trace.cells[1]);
}


// --------------------------------------------------------- the exact score

// The engine's taper, written out: halves weighted by the phase and one
// division truncating towards zero. src/evaluation.hpp's taper() takes a packed
// score; the halves of a packed sum are exactly these separate sums while each
// fits 16 bits, which the engine's static_asserts guarantee for any weights it
// can be built with.
inline int64_t exact_taper(int64_t mg, int64_t eg, int phase)
{ return (mg * phase + eg * (GAME_PHASE_MAX - phase)) / GAME_PHASE_MAX; }


// The four tapered sums and the material a row's exact score is built from,
// before the clamp, so a caller can ask whether it binds. `e1` and `cell` are
// S124's: E1 at these weights and the cell its sign picked, whose factor is
// inside `positional`.
struct exact_parts_t
{
  int64_t material = 0;
  int64_t positional = 0;
  int64_t tempo = 0;
  int64_t mobility = 0;
  int64_t safety = 0;
  int64_t e1 = 0;
  uint8_t cell = eval_trace::NO_CELL;
};

inline exact_parts_t exact_parts(const dataset_t& data,
                                 size_t row,
                                 const int64_t* w)
{
  const std::vector<feature_t>& features = feature_table().features;

  int64_t mg[SITE_COUNT] = {};
  int64_t eg[SITE_COUNT] = {};
  exact_parts_t parts;

  for (uint32_t j = data.offsets[row]; j < data.offsets[row + 1]; ++j) {
    const entry_t e = data.entries[j];
    const feature_t& f = features[e.feature];

    if (f.site == SITE_MATERIAL) {
      parts.material += e.coef * w[f.mg];
      continue;
    }

    mg[f.site] += e.coef * w[f.mg];
    eg[f.site] += e.coef * w[f.eg];
  }

  // S122's curve, the engine's integer arithmetic: each king's x per half,
  // T = max(0, x)^2 / divisor truncating, the group's sign on White's T less
  // Black's, added to the king safety halves before their taper. A group the
  // engine's model does not declare -- a test's synthetic one -- has no engine
  // arithmetic to be exact to and is not read.
  const std::vector<group_t>& groups = engine_model().groups;

  for (size_t g = 0; g < groups.size(); ++g) {
    const group_t& group = groups[g];
    int64_t x_mg[2] = {0, 0};
    int64_t x_eg[2] = {0, 0};

    for (uint32_t j = data.side_offsets[row]; j < data.side_offsets[row + 1];
         ++j) {
      const side_entry_t e = data.side_entries[j];

      if (e.group != g) { continue; }

      x_mg[e.side] += e.coef * w[group.inputs[e.input].first];
      x_eg[e.side] += e.coef * w[group.inputs[e.input].second];
    }

    const int64_t divisor = static_cast<int64_t>(group.divisor);
    const int64_t sign = static_cast<int64_t>(group.sign);

    for (int side = 0; side < 2; ++side) {
      const int64_t side_sign = (side == 0) ? sign : -sign;
      const int64_t m = std::max<int64_t>(x_mg[side], 0);
      const int64_t n = std::max<int64_t>(x_eg[side], 0);

      mg[SITE_KING_SAFETY] += side_sign * (m * m / divisor);
      eg[SITE_KING_SAFETY] += side_sign * (n * n / divisor);
    }
  }

  const int phase = data.phase[row];

  parts.positional =
      exact_taper(mg[SITE_POSITIONAL], eg[SITE_POSITIONAL], phase);

  // S124's factor, the engine's integer form (src/evaluation.hpp): E1 is the
  // material and the positional endgame sum, its sign picks the cell, and
  // the factor's share joins taper()'s numerator before the one division by
  // GAME_PHASE_MAX F. Exactly taper()'s integer at f = F.
  parts.e1 = parts.material + eg[SITE_POSITIONAL];
  parts.cell = picked_cell(data, row, static_cast<double>(parts.e1));

  if (parts.cell != eval_trace::NO_CELL) {
    const int64_t one = ENDGAME_SCALE_ONE;
    const int64_t f = w[tuner_layout::EGS_BASE + parts.cell];
    const int64_t x = mg[SITE_POSITIONAL] * phase +
                      eg[SITE_POSITIONAL] * (GAME_PHASE_MAX - phase);

    parts.positional =
        (one * x + (f - one) * parts.e1 * (GAME_PHASE_MAX - phase)) /
        (GAME_PHASE_MAX * one);
  }

  parts.tempo = exact_taper(mg[SITE_TEMPO], eg[SITE_TEMPO], phase);
  parts.mobility = exact_taper(mg[SITE_MOBILITY], eg[SITE_MOBILITY], phase);
  parts.safety = exact_taper(mg[SITE_KING_SAFETY], eg[SITE_KING_SAFETY], phase);

  return parts;
}


// A row's score, White relative, recomputed from its trace with the engine's
// integer arithmetic at integer weights `w`: material untapered, then four
// truncating tapers, the last two summed and clamped to LAZY_EVAL_MARGIN. At
// the weights the engine was built with this is evaluate() exactly, which is
// what load() checks on every row. Tempo's coefficient carries the side to
// move's sign, and both the taper's truncation and the clamp are odd, so the
// White-relative form is the engine's side-to-move one negated, digit for
// digit. S122's curve is in exact_parts()'s king safety halves; a group the
// engine does not have is not read.
inline int64_t exact_score(const dataset_t& data, size_t row, const int64_t* w)
{
  const exact_parts_t parts = exact_parts(data, row, w);
  const int64_t margin = LAZY_EVAL_MARGIN;

  return parts.material + parts.positional + parts.tempo +
         std::clamp(parts.mobility + parts.safety, -margin, margin);
}


// S122's curve's share of a row's smooth score less its exact one, at integer
// weights `w`, exactly and with its sign (DEC-355; signed since the fast
// check's finding 2, 2026-11-06, |C| before). Each king's T truncates
// (x^2 mod divisor) / divisor in each half where the smooth score keeps it, so
// a half's two kings, one taken off and one added, leave d_h = the group's
// signed difference of the two remainders over the divisor, and king safety's
// taper turns them into C = (d_mg phase + d_eg (T - phase)) / T, under 1 in
// size. Zero at the curve's seed, where both kings' x is the constant. Read
// from the same side entries and the same x as exact_parts().
inline double curve_residual(const dataset_t& data,
                             size_t row,
                             const int64_t* w)
{
  const std::vector<group_t>& groups = engine_model().groups;
  const int phase = data.phase[row];
  double residual = 0.0;

  for (size_t g = 0; g < groups.size(); ++g) {
    const group_t& group = groups[g];
    int64_t x_mg[2] = {0, 0};
    int64_t x_eg[2] = {0, 0};

    for (uint32_t j = data.side_offsets[row]; j < data.side_offsets[row + 1];
         ++j) {
      const side_entry_t e = data.side_entries[j];

      if (e.group != g) { continue; }

      x_mg[e.side] += e.coef * w[group.inputs[e.input].first];
      x_eg[e.side] += e.coef * w[group.inputs[e.input].second];
    }

    const int64_t divisor = static_cast<int64_t>(group.divisor);
    const int64_t sign = static_cast<int64_t>(group.sign);
    int64_t lost_mg = 0;
    int64_t lost_eg = 0;

    for (int side = 0; side < 2; ++side) {
      const int64_t side_sign = (side == 0) ? sign : -sign;
      const int64_t m = std::max<int64_t>(x_mg[side], 0);
      const int64_t n = std::max<int64_t>(x_eg[side], 0);

      lost_mg += side_sign * (m * m % divisor);
      lost_eg += side_sign * (n * n % divisor);
    }

    // One division, of an integer numerator: the residual is exact but for
    // that division's rounding.
    residual += static_cast<double>(lost_mg * phase +
                                    lost_eg * (GAME_PHASE_MAX - phase)) /
                static_cast<double>(GAME_PHASE_MAX * divisor);
  }

  return residual;
}


// What a row's taperings lost: |smooth - exact - C|, `smooth_less_exact` the
// row's smooth score less its exact one and C its curve_residual(). Wherever
// stage two's clamp does not bind it is exactly the taperings' loss, on the
// 1/T lattice at F; where the clamp binds it is bounded by the same
// (truncation_bound(), below) and off the lattice. The reading
// tests/test_eval_trace.cpp and tools/truncation_scan hold to that bound.
inline double taperings_loss(const dataset_t& data,
                             size_t row,
                             const int64_t* w,
                             double smooth_less_exact)
{ return std::fabs(smooth_less_exact - curve_residual(data, row, w)); }


// A reading past a value on the 1/T lattice by no more than this is on it:
// a row exactly at 3 (T - 1) / T reads past it by an ulp (the fast check's
// finding 1, 2026-11-06), so a pick or a precondition that needs a row past a
// lattice bound asks for this much more. adocs/data/S136_screen.py's margin.
inline constexpr double LATTICE_MARGIN = 1e-6;


// The most taperings_loss() can read on a row at integer weights `w`:
// tests/test_eval_trace.cpp holds every row it reads to it and
// tools/truncation_scan every corpus row, the one definition both read
// (DEC-355). Each truncating taper loses under one unit, at most (T - 1) / T,
// T = GAME_PHASE_MAX: three while tempo's weights are zero, whose division
// then truncates 0 / T exactly, four once they are not (DEC-053). A row whose
// S124 cell is off F at `w` divides stage one once by T F and loses up to
// (T F - 1) / (T F) there in place of (T - 1) / T (DEC-350 (1)). S122's curve
// is read off the difference with its sign, not added to the bound. Where the
// clamp binds on both sides the reading is |t_pos - C|, and on one side the
// clamp's integer step lies between 0 and the clamped sum's own difference t +
// C, so the reading less t_pos lies between -C and t: neither passes three
// taperings' loss.
inline double truncation_bound(const dataset_t& data,
                               size_t row,
                               const int64_t* w)
{
  const exact_parts_t parts = exact_parts(data, row, w);
  const bool tempo_unfitted = (w[tuner_layout::TEMPO_MG_BASE] == 0) &&
                              (w[tuner_layout::TEMPO_EG_BASE] == 0);
  const double t = GAME_PHASE_MAX;
  const double tf = GAME_PHASE_MAX * ENDGAME_SCALE_ONE;
  const double tempo = tempo_unfitted ? 0.0 : (t - 1.0) / t;
  const bool off_f =
      parts.cell != eval_trace::NO_CELL &&
      w[tuner_layout::EGS_BASE + parts.cell] != ENDGAME_SCALE_ONE;

  return (off_f ? 2.0 * (t - 1.0) / t + (tf - 1.0) / tf : 3.0 * (t - 1.0) / t) +
         tempo;
}


// The vector the engine was built with, as integers, for exact_score().
inline std::vector<int64_t> engine_weights()
{
  std::vector<double> params(tuner_layout::PARAM_COUNT, 0.0);
  tuner_layout::starting_params(params.data());

  std::vector<int64_t> out(params.size());
  for (size_t i = 0; i < params.size(); ++i) {
    out[i] = static_cast<int64_t>(std::llround(params[i]));
  }

  return out;
}


// ---------------------------------------------------------------- loading

struct load_report_t
{
  uint64_t rows = 0;
  uint64_t mismatches = 0;  // exact_score() against evaluate()
  uint64_t clamped = 0;     // rows where the engine's clamp binds
  uint64_t entries = 0;
  std::string first_mismatch;
  double seconds = 0.0;
};


// A parsed corpus line, before the engine sees it.
struct line_t
{
  std::string fen;
  float result = 0.0f;
  int16_t score = 0;
  uint32_t ply = 0;
  uint32_t game = 0;
};


// `fen result score phase`, datagen's format, strictly. The stored phase is
// read for its range and nothing else; the trace's phase is the engine's.
inline bool parse_line(const std::string& text, line_t* out, std::string* error)
{
  std::istringstream fields(text);
  std::string fen, result_text, score_text, phase_text;

  if (!std::getline(fields, fen, '\t') ||
      !std::getline(fields, result_text, '\t') ||
      !std::getline(fields, score_text, '\t') ||
      !std::getline(fields, phase_text, '\t')) {
    *error = "fewer than four tab-separated fields";
    return false;
  }

  // Read whole, as the score is: atof() and atoi() read a prefix, `1.0x` as 1
  // and `18x` as 18. The range test is written so that a NaN fails it, since
  // every comparison with NaN is false and `nan` is a number to strtod(). S464.
  char* end = nullptr;
  const double result = std::strtod(result_text.c_str(), &end);

  if (end == result_text.c_str() || *end != '\0' ||
      !(result >= 0.0 && result <= 1.0)) {
    *error = "unusable result column, not a number in [0, 1]";
    return false;
  }

  uint32_t stored_phase = 0;
  if (!tuner_split::whole_number(phase_text, &stored_phase) ||
      stored_phase > static_cast<uint32_t>(GAME_PHASE_MAX)) {
    *error = "unusable phase column, not a whole number in [0, " +
             std::to_string(GAME_PHASE_MAX) + "]";
    return false;
  }

  // Refused rather than defaulted, as the mirror's load() did until S276 and
  // for its reason: 0 is a legal score, and --lambda would fit to it. S075.
  int score = 0;
  if (!tuner_target::parse_score(score_text, &score)) {
    *error = "unusable score column";
    return false;
  }

  // The split reconstructs games from this; a row it cannot place is refused
  // rather than guessed at. S066; datagen's ply column, S082.
  if (!tuner_split::row_ply(text, &out->ply)) {
    *error = "no usable ply: the FEN's move number, or datagen's ply column";
    return false;
  }

  if (!tuner_split::row_game(text, &out->game)) {
    *error = "unusable game id column";
    return false;
  }

  out->fen = fen;
  out->result = static_cast<float>(result);
  out->score = static_cast<int16_t>(score);
  return true;
}


// Reads a corpus into `data`, tracing every row through evaluate(), and checks
// exact_score() against evaluate() on each at the shipped weights. Lines are
// read in blocks and traced on `threads` threads, each with its own game, then
// appended in file order, so the dataset is the same whatever the thread count.
// False, with `error` naming the line, on a line that does not parse, a FEN the
// engine refuses -- load_FEN() refuses a board without exactly one king a side,
// which the king gauges need (S275) -- or a trace the dataset cannot hold. A
// mismatch is counted, not refused here: the caller decides, and the tuner
// refuses.
inline bool load(const std::string& path,
                 dataset_t* data,
                 load_report_t* report,
                 std::string* error,
                 unsigned threads = 1)
{
  const auto started = std::chrono::steady_clock::now();
  std::ifstream file(path);

  if (!file) {
    *error = "cannot read " + path;
    return false;
  }

  if (threads == 0) { threads = 1; }

  {
    game_t warm;
    initialize_game_const_data(&warm);
  }

  const std::vector<int64_t> weights = engine_weights();
  const int64_t margin = LAZY_EVAL_MARGIN;

  constexpr size_t BLOCK = 1 << 16;
  std::vector<std::string> lines;
  std::vector<line_t> parsed(BLOCK);
  std::vector<row_trace_t> traces(BLOCK);
  std::vector<std::string> failures(threads);
  std::vector<size_t> failed_at(threads);

  bool done = false;

  while (!done) {
    lines.clear();
    std::string text;

    while (lines.size() < BLOCK && std::getline(file, text)) {
      if (text.empty()) { continue; }
      lines.push_back(text);
    }

    if (lines.size() < BLOCK) { done = true; }
    if (lines.empty()) { break; }

    std::vector<std::thread> workers;

    for (unsigned t = 0; t < threads; ++t) {
      failures[t].clear();

      workers.emplace_back([&, t]() {
        game_t game;
        initialize_game_const_data(&game);

        for (size_t i = t; i < lines.size(); i += threads) {
          std::string why;

          if (!parse_line(lines[i], &parsed[i], &why)) {
            failures[t] = why + ": " + lines[i];
            failed_at[t] = i;
            return;
          }

          std::string reason;
          if (!load_FEN(parsed[i].fen, &game, &reason)) {
            failures[t] =
                "the engine refuses the FEN" +
                (reason.empty() ? std::string() : " (" + reason + ")") + ": " +
                lines[i];
            failed_at[t] = i;
            return;
          }

          if (!trace_board(&game.board, &traces[i], &why)) {
            failures[t] = why + ": " + lines[i];
            failed_at[t] = i;
            return;
          }
        }
      });
    }

    for (std::thread& worker : workers) {
      worker.join();
    }

    // The earliest failing line, whichever thread found it, so the message
    // does not depend on the thread count.
    size_t first = lines.size();
    for (unsigned t = 0; t < threads; ++t) {
      if (!failures[t].empty() && failed_at[t] < first) {
        first = failed_at[t];
        *error = failures[t];
      }
    }

    if (first < lines.size()) { return false; }

    for (size_t i = 0; i < lines.size(); ++i) {
      if (data->entries.size() + traces[i].entries.size() >
          std::numeric_limits<uint32_t>::max()) {
        *error = "the corpus has more trace entries than a 32-bit offset holds";
        return false;
      }

      append_row(traces[i], parsed[i].result, parsed[i].score, parsed[i].ply,
                 data);
      data->game.push_back(parsed[i].game);

      const size_t row = data->size() - 1;

      if (exact_score(*data, row, weights.data()) != traces[i].engine_white) {
        if (report->mismatches == 0) { report->first_mismatch = lines[i]; }
        report->mismatches++;
      }

      // The rows the identity reaches the clamp on, counted so a reader can
      // see the clamp was exercised and not merely never reached.
      const exact_parts_t parts = exact_parts(*data, row, weights.data());
      const int64_t two = parts.mobility + parts.safety;
      if (two > margin || two < -margin) { report->clamped++; }
    }
  }

  report->rows = data->size();
  report->entries = data->entries.size();
  report->seconds =
      std::chrono::duration<double>(std::chrono::steady_clock::now() - started)
          .count();

  if (data->size() == 0) {
    *error = "no rows in " + path;
    return false;
  }

  return true;
}


// -------------------------------------------------------- the smooth score

// A group's two per-side sums, middlegame and endgame halves apart.
struct group_sums_t
{
  double mg[2] = {0.0, 0.0};
  double eg[2] = {0.0, 0.0};
};

inline group_sums_t group_sums(const group_t& group,
                               size_t g,
                               const dataset_t& data,
                               size_t row,
                               const double* p)
{
  group_sums_t sums;

  for (uint32_t j = data.side_offsets[row]; j < data.side_offsets[row + 1];
       ++j) {
    const side_entry_t e = data.side_entries[j];

    if (e.group != g) { continue; }

    const std::pair<uint32_t, uint32_t>& in = group.inputs[e.input];
    sums.mg[e.side] += e.coef * p[in.first];
    sums.eg[e.side] += e.coef * p[in.second];
  }

  return sums;
}


struct smooth_t
{
  double score = 0.0;                  // White relative
  bool clamp_binds = false;            // stage two lies beyond the margin
  double e1 = 0.0;                     // S124's E1 at these weights
  uint8_t cell = eval_trace::NO_CELL;  // the cell its sign picked
  double stage_two = 0.0;              // before the clamp, its groups in it
};


// The score the fit descends, White relative: exact_score() with every taper
// exact instead of truncated, the clamp kept, and the groups added on top.
inline smooth_t smooth(const model_t& model,
                       const dataset_t& data,
                       size_t row,
                       const double* p)
{
  const std::vector<feature_t>& features = feature_table().features;

  const double phase = data.phase[row];
  const double mg_weight = phase / GAME_PHASE_MAX;
  const double eg_weight = (GAME_PHASE_MAX - phase) / GAME_PHASE_MAX;

  double material = 0.0;
  double mg[SITE_COUNT] = {};
  double eg[SITE_COUNT] = {};

  for (uint32_t j = data.offsets[row]; j < data.offsets[row + 1]; ++j) {
    const entry_t e = data.entries[j];
    const feature_t& f = features[e.feature];

    if (f.site == SITE_MATERIAL) {
      material += e.coef * p[f.mg];
      continue;
    }

    mg[f.site] += e.coef * p[f.mg];
    eg[f.site] += e.coef * p[f.eg];
  }

  smooth_t out;

  // A group's score: each side's transform, White's less Black's, its sign
  // and the halves' taper weights.
  const auto group_score = [&](size_t g) {
    const group_t& group = model.groups[g];
    const group_sums_t x = group_sums(group, g, data, row, p);

    const double half_mg = transform(group.transform, group.divisor, x.mg[0]) -
                           transform(group.transform, group.divisor, x.mg[1]);
    const double half_eg = transform(group.transform, group.divisor, x.eg[0]) -
                           transform(group.transform, group.divisor, x.eg[1]);

    return group.sign * (half_mg * mg_weight + half_eg * eg_weight);
  };

  // One clamp over the two expensive terms together, where evaluate() puts it,
  // a clamped group's score in it (S122's curve, DEC-344 (2)).
  const double margin = LAZY_EVAL_MARGIN;
  double stage_two = (mg[SITE_MOBILITY] + mg[SITE_KING_SAFETY]) * mg_weight +
                     (eg[SITE_MOBILITY] + eg[SITE_KING_SAFETY]) * eg_weight;

  for (size_t g = 0; g < model.groups.size(); ++g) {
    if (model.groups[g].clamped) { stage_two += group_score(g); }
  }

  out.stage_two = stage_two;

  if (stage_two > margin) {
    stage_two = margin;
    out.clamp_binds = true;
  } else if (stage_two < -margin) {
    stage_two = -margin;
    out.clamp_binds = true;
  }

  out.score = material + (mg[SITE_POSITIONAL] + mg[SITE_TEMPO]) * mg_weight +
              (eg[SITE_POSITIONAL] + eg[SITE_TEMPO]) * eg_weight + stage_two;

  // S124's factor, exact: (f_c / F - 1) E1 w_eg, zero at f_c = F and at E1 =
  // 0, where the pick switches, so the score is continuous across it.
  out.e1 = material + eg[SITE_POSITIONAL];
  out.cell = picked_cell(data, row, out.e1);

  if (out.cell != eval_trace::NO_CELL) {
    const double f = p[tuner_layout::EGS_BASE + out.cell];
    out.score += (f / ENDGAME_SCALE_ONE - 1.0) * out.e1 * eg_weight;
  }

  for (size_t g = 0; g < model.groups.size(); ++g) {
    if (!model.groups[g].clamped) { out.score += group_score(g); }
  }

  return out;
}


inline double score(const model_t& model,
                    const dataset_t& data,
                    size_t row,
                    const double* p)
{ return smooth(model, data, row, p).score; }

inline double score(const dataset_t& data, size_t row, const double* p)
{ return smooth(engine_model(), data, row, p).score; }


// Mean squared error over [first, last) of `index`, against `target`. Which
// target is the caller's choice and it is load bearing: the blended one is
// what the fit descends, the game result alone is what compares two lambdas.
// DEC-064. Strided by thread and summed in thread order, as
// tools/tuner_model.hpp's was, so a run is reproducible at a given --threads.
inline double error_range(const model_t& model,
                          const dataset_t& data,
                          const double* params,
                          double k,
                          const std::vector<uint32_t>& index,
                          size_t first,
                          size_t last,
                          unsigned threads,
                          const std::vector<double>& target)
{
  if (last <= first) { return 0.0; }

  const size_t count = last - first;
  std::vector<double> partial(threads, 0.0);
  std::vector<std::thread> workers;

  for (unsigned t = 0; t < threads; ++t) {
    workers.emplace_back([&, t]() {
      double sum = 0.0;

      for (size_t i = first + t; i < last; i += threads) {
        const size_t row = index[i];
        const double diff =
            target[row] - sigmoid(score(model, data, row, params), k);
        sum += diff * diff;
      }

      partial[t] = sum;
    });
  }

  for (std::thread& worker : workers) {
    worker.join();
  }

  double total = 0.0;
  for (const double value : partial) {
    total += value;
  }

  return total / static_cast<double>(count);
}

inline double error_range(const dataset_t& data,
                          const double* params,
                          double k,
                          const std::vector<uint32_t>& index,
                          size_t first,
                          size_t last,
                          unsigned threads,
                          const std::vector<double>& target)
{
  return error_range(engine_model(), data, params, k, index, first, last,
                     threads, target);
}


// The full-batch gradient of error_range() over [first, last), against
// `target`. One loop over a row's trace, whatever the term: a term the trace
// records is a term this differentiates, which is the failure the old
// per-term blocks had three times. The groups: the chain rule through each
// side's transform.
//
// **The clamp is differentiated exactly, and that reverses the parent's
// treatment.** Until S262 the tuner's gradient (tools/tuner_model.hpp) ignored
// it on purpose -- "treating the boundary as flat would stop the fit moving a
// weight it should move" -- while its forward model clamped, so the gradient
// was not the derivative of the error it reported. Here a row on which the
// tapered mobility-plus-king-safety sum lies beyond LAZY_EVAL_MARGIN gives
// those weights nothing, because they do not move its score there: the true
// gradient of the objective the fit minimises, which S262's accepts (3) checks
// against finite differences. The clamp binds on 0.338 % of the dedup corpus's
// rows at the shipped weights (36503 of 10795695), and S262's held-out
// comparison (6)
// -- 0.118446 against the old path's 0.118449 -- was taken under this
// treatment. S039 read H0 and kept the clamp (record ca578de, revert 74d0adf),
// so the treatment stays; S122's design, written for an unclamped king safety,
// took the owner's amendment before S121 started (DEC-258): DEC-324 keeps the
// shortcut and the clamp, and S122 re-sizes LAZY_EVAL_MARGIN from its own
// fitted spread. At exactly the margin the inside derivative is taken. A
// clamped group -- S122's curve -- is silent on a bound row as the clamped
// sites are, for the same reason; a group outside the clamp is not.
inline void gradient(const model_t& model,
                     const dataset_t& data,
                     const double* params,
                     double k,
                     const std::vector<uint32_t>& index,
                     size_t first,
                     size_t last,
                     unsigned threads,
                     const std::vector<double>& target,
                     std::vector<double>* out)
{
  const size_t count = last - first;
  const size_t width = model.param_count;
  std::vector<std::vector<double>> partial(threads,
                                           std::vector<double>(width, 0.0));
  std::vector<std::thread> workers;

  for (unsigned t = 0; t < threads; ++t) {
    workers.emplace_back([&, t]() {
      const std::vector<feature_t>& features = feature_table().features;
      std::vector<double>& grad = partial[t];

      for (size_t i = first + t; i < last; i += threads) {
        const size_t row = index[i];
        const double phase = data.phase[row];
        const double mg_weight = phase / GAME_PHASE_MAX;
        const double eg_weight = (GAME_PHASE_MAX - phase) / GAME_PHASE_MAX;

        const smooth_t s = smooth(model, data, row, params);
        const double sig = sigmoid(s.score, k);

        // d/ds of (target - sigma)^2 through the sigmoid. S075: the target is
        // a constant of the row whatever lambda built it.
        const double outer =
            -2.0 * (target[row] - sig) * sig * (1.0 - sig) * k * LN10_OVER_400;

        // S124's factor and its chain rule. With r = f_c / F the score holds
        // (r - 1) E1 w_eg, E1 the material and the positional endgame sum:
        // so d/df_c = E1 w_eg / F, a piece value's coefficient gains (r - 1)
        // w_eg, and a positional endgame weight's taper weight w_eg becomes
        // r w_eg. With the old constants frozen only the first is read; S126
        // refits everything and reads the rest. r = 1 on a row with no cell.
        double ratio = 1.0;

        if (s.cell != eval_trace::NO_CELL) {
          const size_t cell = tuner_layout::EGS_BASE + s.cell;
          ratio = params[cell] / ENDGAME_SCALE_ONE;
          grad[cell] += outer * s.e1 * eg_weight / ENDGAME_SCALE_ONE;
        }

        const double material_weight = 1.0 + (ratio - 1.0) * eg_weight;

        for (uint32_t j = data.offsets[row]; j < data.offsets[row + 1]; ++j) {
          const entry_t e = data.entries[j];
          const feature_t& f = features[e.feature];
          const double c = outer * e.coef;

          if (f.site == SITE_MATERIAL) {
            grad[f.mg] += c * material_weight;
            continue;
          }

          if (s.clamp_binds && clamped_site(f.site)) { continue; }

          grad[f.mg] += c * mg_weight;
          grad[f.eg] +=
              c * eg_weight * ((f.site == SITE_POSITIONAL) ? ratio : 1.0);
        }

        for (size_t g = 0; g < model.groups.size(); ++g) {
          const group_t& group = model.groups[g];

          if (s.clamp_binds && group.clamped) { continue; }

          const group_sums_t x = group_sums(group, g, data, row, params);

          double slope_mg[2];
          double slope_eg[2];
          for (int side = 0; side < 2; ++side) {
            slope_mg[side] =
                transform_slope(group.transform, group.divisor, x.mg[side]);
            slope_eg[side] =
                transform_slope(group.transform, group.divisor, x.eg[side]);
          }

          for (uint32_t j = data.side_offsets[row];
               j < data.side_offsets[row + 1]; ++j) {
            const side_entry_t e = data.side_entries[j];

            if (e.group != g) { continue; }

            // White's transform is added and Black's subtracted.
            const double side_sign = (e.side == 0) ? 1.0 : -1.0;
            const double c = outer * group.sign * side_sign * e.coef;
            const std::pair<uint32_t, uint32_t>& in = group.inputs[e.input];

            grad[in.first] += c * mg_weight * slope_mg[e.side];
            grad[in.second] += c * eg_weight * slope_eg[e.side];
          }
        }
      }
    });
  }

  for (std::thread& worker : workers) {
    worker.join();
  }

  out->assign(width, 0.0);

  for (const std::vector<double>& part : partial) {
    for (size_t i = 0; i < width; ++i) {
      (*out)[i] += part[i];
    }
  }

  for (size_t i = 0; i < width; ++i) {
    (*out)[i] /= static_cast<double>(count);
  }
}

inline void gradient(const dataset_t& data,
                     const double* params,
                     double k,
                     const std::vector<uint32_t>& index,
                     size_t first,
                     size_t last,
                     unsigned threads,
                     const std::vector<double>& target,
                     std::vector<double>* out)
{
  gradient(engine_model(), data, params, k, index, first, last, threads, target,
           out);
}


// ------------------------------------------------- a group's starting point
//
// A group of max(0, x)^2 started at zero weights never moves: every side's sum
// is 0, the transform's slope there is exactly 0, and so is every gradient the
// fit will ever see. DEC-134 form (b), a derivation over chesso's own data:
// seed each input so the mean of a side's pre-transform sum over the rows
// [first, last) of `index` -- both sides of every row -- is the transform's
// own unit, the x at which it reads one centipawn (sqrt(divisor) here), each
// input contributing an equal share of it. Every side then sits on the
// transform's rising part on average, with a slope of 2 / sqrt(divisor), and
// the fit has a gradient to follow. Middlegame and endgame halves are seeded
// alike. An input whose mean coefficient is not positive cannot raise a sum
// from there and is seeded at zero.
inline void derive_seed(const model_t& model,
                        size_t g,
                        const dataset_t& data,
                        const std::vector<uint32_t>& index,
                        size_t first,
                        size_t last,
                        double* params)
{
  const group_t& group = model.groups[g];
  std::vector<double> sum(group.inputs.size(), 0.0);
  double sides = 0.0;

  for (size_t i = first; i < last; ++i) {
    const size_t row = index[i];
    sides += 2.0;

    for (uint32_t j = data.side_offsets[row]; j < data.side_offsets[row + 1];
         ++j) {
      const side_entry_t e = data.side_entries[j];
      if (e.group == g) { sum[e.input] += e.coef; }
    }
  }

  size_t active = 0;
  for (const double value : sum) {
    if (value > 0.0) { active++; }
  }

  const double unit = std::sqrt(group.divisor);

  for (size_t input = 0; input < group.inputs.size(); ++input) {
    const double mean = (sides > 0.0) ? sum[input] / sides : 0.0;
    const double seed =
        (mean > 0.0) ? unit / (static_cast<double>(active) * mean) : 0.0;

    params[group.inputs[input].first] = seed;
    params[group.inputs[input].second] = seed;
  }
}

}  // namespace tuner_trace
