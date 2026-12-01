#pragma once
// The tuner's `--only` groups and the parameter range each one frees. S041.
//
// Split out of tools/tuner.cpp so a test can reach it. The function below has
// swallowed the term appended after it four times -- its own comments record
// all four -- and nothing in tests/ linked tuner.cpp at all
// (2026-08-13_adversarial-F07). tests/test_tuner_groups.cpp now holds the three
// properties the ranges have to have: non-empty, pairwise disjoint, and a union
// of exactly [0, PARAM_COUNT).
//
// A header rather than a second translation unit because free_mask() has no
// state and needs nothing but the layout constants, in tools/tuner_layout.hpp
// since S262 (tools/eval_model.hpp until then). The
// using-declarations below are what let the function body stay byte-identical
// to the one that lived in tuner.cpp; they are visible as tuner_groups::MG_BASE
// and so on, which is a small price for a move that changed no line of the
// body.
//
// Since S275 it also holds the seven gauges, the null directions a fit keeps
// still, because whether one is held depends on the same mask; since S126 the
// eight mobility levels' hold beside them, for the same reason.
#include <algorithm>
#include <cmath>
#include <cstddef>
#include <cstdint>
#include <cstdlib>
#include <string>
#include <utility>
#include <vector>
#include "tuner_layout.hpp"

namespace tuner_groups
{

using tuner_layout::EG_BASE;
using tuner_layout::KS_MG_BASE;
using tuner_layout::MATERIAL_COUNT;
using tuner_layout::MG_BASE;
using tuner_layout::MOB_MG_BASE;
using tuner_layout::PARAM_COUNT;
using tuner_layout::PIECE_PLACEMENT_COUNT;
using tuner_layout::PL_EG_BASE;
using tuner_layout::PL_MG_BASE;
using tuner_layout::PP_MG_BASE;
using tuner_layout::PS_MG_BASE;
using tuner_layout::TEMPO_MG_BASE;


inline constexpr const char* GROUP_LIST =
    "all, material, psqt, mobility, king_safety, passed_pawns, "
    "pawn_structure, piece_placement, tempo, passed_advance, passed_kings, "
    "candidate_passers, isolated_backward, isolated_files, doubled_files, "
    "backward_ranks, phalanx, supported, weak_unopposed, threat_pawn, "
    "threat_piece, threat_minor, hanging_piece, hanging_pawn, threat_king, "
    "threat_push, ks_checks, ks_weak, ks_defenders, ks_storm, ks_curve, mopup, "
    "endgame_scale, outposts, space";


// The piece placement group's terms, S135, each a name `--only` and `--freeze`
// take beside the groups above. DEC-259's screen fits every term of a family
// alone with every other constant frozen, and then the terms that passed
// together: `--only piece_placement.bad_bishop` for one term, and `--only
// piece_placement --freeze piece_placement.trapped` for the group without
// one. A term is one or more adjacent columns of the group, middlegame and
// endgame both, so the two bad bishop counts are screened as one term and the
// two trapped piece counts as another.
//
// Not in GROUP_LIST, on purpose: those partition the vector and
// tests/test_tuner_groups.cpp holds them to it, and a term is a part of one of
// them, so it overlaps the group it belongs to by construction. The same file
// holds the terms to their own partition of the group instead.
//
// The columns are numbered by hand. The engine's own enum is inside
// src/evaluation.cpp, where no tool can include it; its order is stated in
// prose over piece_placement_mg in src/evaluation.hpp, and the assert below
// ties the widths to the engine's arrays through tools/tuner_layout.hpp.
struct placement_term_t
{
  const char* name;
  size_t first;  // the term's first column within the group
  size_t width;  // how many adjacent columns it holds
};

inline constexpr placement_term_t PLACEMENT_TERMS[] = {
    {"piece_placement.bishop_pair", 0, 1},
    {"piece_placement.rook_open", 1, 1},
    {"piece_placement.rook_half_open", 2, 1},
    {"piece_placement.bad_bishop", 3, 2},
    {"piece_placement.trapped", 5, 2},
};

inline constexpr size_t PLACEMENT_TERM_COUNT =
    sizeof(PLACEMENT_TERMS) / sizeof(PLACEMENT_TERMS[0]);

static_assert(PLACEMENT_TERMS[PLACEMENT_TERM_COUNT - 1].first +
                      PLACEMENT_TERMS[PLACEMENT_TERM_COUNT - 1].width ==
                  PIECE_PLACEMENT_COUNT,
              "the engine's piece placement arrays changed width: name the "
              "terms here again");

inline constexpr const char* PLACEMENT_TERM_LIST =
    "piece_placement.bishop_pair, piece_placement.rook_open, "
    "piece_placement.rook_half_open, piece_placement.bad_bishop, "
    "piece_placement.trapped";


// S122's curve's terms, the same way (DEC-344 (3)): P5 frees the curve's core
// -- the constant, the four attacker counts and the incidences -- and the
// inputs of the P1 to P3 parts that survived, so a dropped part's count stays
// at zero in the curve as well. Columns of the ks_curve group, its
// ks_curve_input_t order.
inline constexpr placement_term_t CURVE_TERMS[] = {
    {"ks_curve.core", 0, 6},
    {"ks_curve.checks", 6, 4},
    {"ks_curve.weak", 10, 1},
    {"ks_curve.defenders", 11, 1},
};

inline constexpr size_t CURVE_TERM_COUNT =
    sizeof(CURVE_TERMS) / sizeof(CURVE_TERMS[0]);

static_assert(CURVE_TERMS[CURVE_TERM_COUNT - 1].first +
                      CURVE_TERMS[CURVE_TERM_COUNT - 1].width ==
                  tuner_layout::KS_CURVE_COUNT,
              "the engine's curve changed width: name its terms here again");

inline constexpr const char* CURVE_TERM_LIST =
    "ks_curve.core, ks_curve.checks, ks_curve.weak, ks_curve.defenders";


// The king safety group's terms, S126 (DEC-376 (1)), the same way over the
// king_safety group's two halves, in king_safety_feature_t's order
// (src/evaluation.hpp): the linear five -- the four attacker counts and the
// zone attacks, which S122's curve reads again and nearly duplicates, so S126's
// refit freezes them -- then the two shield cells and the two open-file cells.
inline constexpr placement_term_t KING_SAFETY_TERMS[] = {
    {"king_safety.attackers", KS_KNIGHT_ATTACKERS, KS_ZONE_ATTACKS + 1},
    {"king_safety.shield", KS_SHIELD_NEAR, 2},
    {"king_safety.files", KS_OPEN_FILE, 2},
};

inline constexpr size_t KING_SAFETY_TERM_COUNT =
    sizeof(KING_SAFETY_TERMS) / sizeof(KING_SAFETY_TERMS[0]);

static_assert(KS_KNIGHT_ATTACKERS == 0 && KS_ZONE_ATTACKS == 4 &&
                  KS_SHIELD_NEAR == 5 && KS_SHIELD_FAR == 6 &&
                  KS_OPEN_FILE == 7 && KS_HALF_OPEN_FILE == 8 &&
                  KING_SAFETY_TERMS[KING_SAFETY_TERM_COUNT - 1].first +
                          KING_SAFETY_TERMS[KING_SAFETY_TERM_COUNT - 1].width ==
                      tuner_layout::KING_SAFETY_COUNT,
              "the engine's king safety features changed order or count: name "
              "the terms here again");

inline constexpr const char* KING_SAFETY_TERM_LIST =
    "king_safety.attackers, king_safety.shield, king_safety.files";


// S124's scale factor parts, the screen's three (DEC-350 (7), the research
// pass's order): F1 the classes the tables and the games both read drawn, F2
// the pawn cells the tables read won, F3 the opposite-bishop cells no five-man
// row reaches. Not adjacent columns, so each names its cells by
// endgame_cell_t, a bit each; together they are the endgame_scale group.
struct scale_term_t
{
  const char* name;
  uint32_t cells;  // bit c for cell c
};

inline constexpr uint32_t cell_bit(endgame_cell_t cell)
{ return uint32_t{1} << static_cast<int>(cell); }

inline constexpr scale_term_t SCALE_TERMS[] = {
    {"endgame_scale.f1", cell_bit(ENDGAME_CELL_P0_D0) |
                             cell_bit(ENDGAME_CELL_P0_D1) |
                             cell_bit(ENDGAME_CELL_OCB_LOW)},
    {"endgame_scale.f2",
     cell_bit(ENDGAME_CELL_P0_D2) | cell_bit(ENDGAME_CELL_P1_D0) |
         cell_bit(ENDGAME_CELL_P1_D1) | cell_bit(ENDGAME_CELL_P1_D2) |
         cell_bit(ENDGAME_CELL_P2_D0) | cell_bit(ENDGAME_CELL_P2_D1) |
         cell_bit(ENDGAME_CELL_P2_D2)},
    {"endgame_scale.f3", cell_bit(ENDGAME_CELL_OCB_MID) |
                             cell_bit(ENDGAME_CELL_OCB_HIGH) |
                             cell_bit(ENDGAME_CELL_OCB_ROOK)},
};

inline constexpr size_t SCALE_TERM_COUNT =
    sizeof(SCALE_TERMS) / sizeof(SCALE_TERMS[0]);

static_assert((SCALE_TERMS[0].cells | SCALE_TERMS[1].cells |
               SCALE_TERMS[2].cells) ==
                      (uint32_t{1} << ENDGAME_CELL_COUNT) - 1 &&
                  (SCALE_TERMS[0].cells & SCALE_TERMS[1].cells) == 0 &&
                  (SCALE_TERMS[0].cells & SCALE_TERMS[2].cells) == 0 &&
                  (SCALE_TERMS[1].cells & SCALE_TERMS[2].cells) == 0,
              "the three parts are the thirteen cells, each once");

inline constexpr const char* SCALE_TERM_LIST =
    "endgame_scale.f1, endgame_scale.f2, endgame_scale.f3";


// S102's parts (DEC-351 (2), (3) and (7)), the screen's nine in its order (Q4
// (a)): the page's outpost and its factor, then the four departures, then
// space's count and the weight's two factors. Columns of the outposts and
// space groups, in outpost_feature_t's and space_feature_t's order. The names
// are the ruling's own, `outpost.` before the outposts group's parts.
inline constexpr placement_term_t OUTPOST_TERMS[] = {
    {"outpost.knight", 0, 4}, {"outpost.exchange", 4, 1},
    {"outpost.hole", 5, 1},   {"outpost.flank", 6, 1},
    {"outpost.bishop", 7, 1}, {"outpost.reach", 8, 1},
};

inline constexpr size_t OUTPOST_TERM_COUNT =
    sizeof(OUTPOST_TERMS) / sizeof(OUTPOST_TERMS[0]);

static_assert(OUTPOST_TERMS[OUTPOST_TERM_COUNT - 1].first +
                      OUTPOST_TERMS[OUTPOST_TERM_COUNT - 1].width ==
                  tuner_layout::OUTPOST_COUNT,
              "the engine's outpost arrays changed width: name the parts here "
              "again");

inline constexpr placement_term_t SPACE_TERMS[] = {
    {"space.count", 0, 1},
    {"space.open", 1, 1},
    {"space.pieces", 2, 1},
};

inline constexpr size_t SPACE_TERM_COUNT =
    sizeof(SPACE_TERMS) / sizeof(SPACE_TERMS[0]);

static_assert(SPACE_TERMS[SPACE_TERM_COUNT - 1].first +
                      SPACE_TERMS[SPACE_TERM_COUNT - 1].width ==
                  tuner_layout::SPACE_COUNT,
              "the engine's space arrays changed width: name the parts here "
              "again");

inline constexpr const char* OUTPOST_SPACE_TERM_LIST =
    "outpost.knight, outpost.exchange, outpost.hole, outpost.flank, "
    "outpost.bishop, outpost.reach, space.count, space.open, space.pieces";


// Marks the parameters a --only group leaves free; the rest keep the value the
// engine ships and come out of the run unchanged.
//
// This exists for attribution under SPRT. Fitting a new term jointly also
// refits the 781 constants that were already fitted, so the match that follows
// measures two changes at once and its number says nothing about either. One
// change at a time; DEC-020 is what that rule cost to learn.
//
// Each group is one contiguous range because tools/tuner_layout.hpp lays the
// vector out that way.
inline bool free_mask(const std::string& group, std::vector<uint8_t>* mask)
{
  // A piece placement term, S135: its columns in both halves of the group,
  // which are two ranges and not one, so it is handled before the single-range
  // groups below.
  for (const placement_term_t& term : PLACEMENT_TERMS) {
    if (group != term.name) { continue; }

    mask->assign(PARAM_COUNT, 0);

    for (size_t i = 0; i < term.width; ++i) {
      (*mask)[PL_MG_BASE + term.first + i] = 1;
      (*mask)[PL_EG_BASE + term.first + i] = 1;
    }

    return true;
  }

  // A curve term, S122, the same way over the curve's two halves.
  for (const placement_term_t& term : CURVE_TERMS) {
    if (group != term.name) { continue; }

    mask->assign(PARAM_COUNT, 0);

    for (size_t i = 0; i < term.width; ++i) {
      (*mask)[tuner_layout::KSC_MG_BASE + term.first + i] = 1;
      (*mask)[tuner_layout::KSC_EG_BASE + term.first + i] = 1;
    }

    return true;
  }

  // A king safety term, S126, the same way over the group's two halves.
  for (const placement_term_t& term : KING_SAFETY_TERMS) {
    if (group != term.name) { continue; }

    mask->assign(PARAM_COUNT, 0);

    for (size_t i = 0; i < term.width; ++i) {
      (*mask)[KS_MG_BASE + term.first + i] = 1;
      (*mask)[tuner_layout::KS_EG_BASE + term.first + i] = 1;
    }

    return true;
  }

  // An outpost or a space part, S102, the same way over its group's halves.
  const struct
  {
    const placement_term_t* terms;
    size_t count;
    size_t mg_base;
    size_t eg_base;
  } s102_groups[] = {
      {OUTPOST_TERMS, OUTPOST_TERM_COUNT, tuner_layout::OUT_MG_BASE,
       tuner_layout::OUT_EG_BASE},
      {SPACE_TERMS, SPACE_TERM_COUNT, tuner_layout::SPC_MG_BASE,
       tuner_layout::SPC_EG_BASE},
  };

  for (const auto& parts : s102_groups) {
    for (size_t t = 0; t < parts.count; ++t) {
      const placement_term_t& term = parts.terms[t];
      if (group != term.name) { continue; }

      mask->assign(PARAM_COUNT, 0);

      for (size_t i = 0; i < term.width; ++i) {
        (*mask)[parts.mg_base + term.first + i] = 1;
        (*mask)[parts.eg_base + term.first + i] = 1;
      }

      return true;
    }
  }

  // A scale factor part, S124, its cells of the one-half block.
  for (const scale_term_t& term : SCALE_TERMS) {
    if (group != term.name) { continue; }

    mask->assign(PARAM_COUNT, 0);

    for (size_t c = 0; c < tuner_layout::ENDGAME_SCALE_COUNT; ++c) {
      if ((term.cells >> c) & 1) { (*mask)[tuner_layout::EGS_BASE + c] = 1; }
    }

    return true;
  }

  size_t first = 0;
  size_t last = 0;

  if (group == "all") {
    first = 0;
    last = PARAM_COUNT;
  } else if (group == "material") {
    first = 0;
    last = MATERIAL_COUNT;
  } else if (group == "psqt") {
    first = MG_BASE;
    last = MOB_MG_BASE;
  } else if (group == "mobility") {
    first = MOB_MG_BASE;
    last = KS_MG_BASE;
  } else if (group == "king_safety") {
    // Ends at the passed pawn block, not at PARAM_COUNT. A group that reaches
    // to the end of the vector silently swallows whatever term is appended
    // after it, and the run that follows measures two changes at once.
    first = KS_MG_BASE;
    last = PP_MG_BASE;
  } else if (group == "passed_pawns") {
    // Ends at the pawn structure block for the reason above, and it reached to
    // PARAM_COUNT until that block was appended -- the same bug the comment
    // over king_safety describes, one term later.
    first = PP_MG_BASE;
    last = PS_MG_BASE;
  } else if (group == "pawn_structure") {
    // Ends at the piece placement block for the reason above, and it reached to
    // PARAM_COUNT until that block was appended -- the third time this same
    // function has swallowed the term appended after it.
    first = PS_MG_BASE;
    last = PL_MG_BASE;
  } else if (group == "piece_placement") {
    // Ends at the tempo block for the reason above, and it reached to
    // PARAM_COUNT until that block was appended -- the fourth term in a row to
    // meet the same defect in the same function.
    first = PL_MG_BASE;
    last = TEMPO_MG_BASE;
  } else if (group == "tempo") {
    // Ends at its own block since S123. It ran to PARAM_COUNT until then and
    // would have swallowed S123's family appended after it -- the fifth time
    // this function met the defect. Every group now ends at its block's end
    // constant in tools/tuner_layout.hpp, and tests/test_tuner_groups.cpp
    // holds each to exactly its block, so the last one is no exception.
    first = TEMPO_MG_BASE;
    last = tuner_layout::TEMPO_END;
  } else if (group == "passed_advance") {
    // S123's A: the free and safe increments, both halves.
    first = tuner_layout::PF_MG_BASE;
    last = tuner_layout::PASSER_ADVANCE_END;
  } else if (group == "passed_kings") {
    // S123's B: both kings' distance slopes, both halves.
    first = tuner_layout::PKO_MG_BASE;
    last = tuner_layout::PASSER_KINGS_END;
  } else if (group == "candidate_passers") {
    // S123's C.
    first = tuner_layout::CP_MG_BASE;
    last = tuner_layout::CANDIDATE_PASSER_END;
  } else if (group == "isolated_backward") {
    // S125's seven, one block each (DEC-331 (4)): P1, isolated pawns with
    // their stop attacked. Screened as an increment over isolated and backward;
    // since S125's close the pawns' own weight, and backward's flat holds none
    // of them (DEC-331 (3)).
    first = tuner_layout::IB_MG_BASE;
    last = tuner_layout::ISOLATED_BACKWARD_END;
  } else if (group == "isolated_files") {
    // P2, isolated pawns by file.
    first = tuner_layout::ISF_MG_BASE;
    last = tuner_layout::ISOLATED_FILE_END;
  } else if (group == "doubled_files") {
    // P3, doubled pawns by file.
    first = tuner_layout::DBF_MG_BASE;
    last = tuner_layout::DOUBLED_FILE_END;
  } else if (group == "backward_ranks") {
    // P4, backward pawns not isolated by rank.
    first = tuner_layout::BKR_MG_BASE;
    last = tuner_layout::BACKWARD_RANK_END;
  } else if (group == "phalanx") {
    // P5.
    first = tuner_layout::PHX_MG_BASE;
    last = tuner_layout::PHALANX_END;
  } else if (group == "supported") {
    // P6.
    first = tuner_layout::SUP_MG_BASE;
    last = tuner_layout::SUPPORTED_END;
  } else if (group == "weak_unopposed") {
    // P7.
    first = tuner_layout::WKU_MG_BASE;
    last = tuner_layout::WEAK_UNOPPOSED_END;
  } else if (group == "threat_pawn") {
    // S101's P1, a piece a pawn attacks; its parts below in the screen's order.
    first = tuner_layout::TPW_MG_BASE;
    last = tuner_layout::THREAT_PAWN_END;
  } else if (group == "threat_piece") {
    // P2, a piece a lesser piece attacks.
    first = tuner_layout::TPC_MG_BASE;
    last = tuner_layout::THREAT_PIECE_END;
  } else if (group == "threat_minor") {
    // P3, a minor a minor attacks.
    first = tuner_layout::TMN_MG_BASE;
    last = tuner_layout::THREAT_MINOR_END;
  } else if (group == "hanging_piece") {
    // P4, a piece attacked and undefended.
    first = tuner_layout::HGP_MG_BASE;
    last = tuner_layout::HANGING_PIECE_END;
  } else if (group == "hanging_pawn") {
    // P5, a pawn attacked and undefended.
    first = tuner_layout::HGW_MG_BASE;
    last = tuner_layout::HANGING_PAWN_END;
  } else if (group == "threat_king") {
    // P6, a man only the king attacks, undefended.
    first = tuner_layout::TKG_MG_BASE;
    last = tuner_layout::THREAT_KING_END;
  } else if (group == "threat_push") {
    // P7, a piece a safe pawn push would attack.
    first = tuner_layout::TPU_MG_BASE;
    last = tuner_layout::THREAT_PUSH_END;
  } else if (group == "ks_checks") {
    // S122's P1 (DEC-344 (3)), safe checks on empty targets by type.
    first = tuner_layout::KSK_MG_BASE;
    last = tuner_layout::KS_CHECKS_END;
  } else if (group == "ks_weak") {
    // P2, weak zone squares.
    first = tuner_layout::KSW_MG_BASE;
    last = tuner_layout::KS_WEAK_END;
  } else if (group == "ks_defenders") {
    // P3, zone squares own knights and bishops attack.
    first = tuner_layout::KSD_MG_BASE;
    last = tuner_layout::KS_DEFENDERS_END;
  } else if (group == "ks_storm") {
    // P4, the storm's seven cells in S118's slot.
    first = tuner_layout::KSS_MG_BASE;
    last = tuner_layout::KS_STORM_END;
  } else if (group == "ks_curve") {
    // P5, the curve's inputs, its constant among them: a nonlinear group's
    // parameters (tools/tuner_trace.hpp, engine_model()).
    first = tuner_layout::KSC_MG_BASE;
    last = tuner_layout::KS_CURVE_END;
  } else if (group == "mopup") {
    // S124's mop-up, its three pairs (DEC-350 (4)): fitted by SPSA on a
    // conversion objective, not by the loss, so a loss fit frees it only
    // to read what the loss does with it.
    first = tuner_layout::MOP_MG_BASE;
    last = tuner_layout::MOPUP_END;
  } else if (group == "endgame_scale") {
    // S124's thirteen factors, one half each; the parts above split it.
    first = tuner_layout::EGS_BASE;
    last = tuner_layout::ENDGAME_SCALE_END;
  } else if (group == "outposts") {
    // S102's outposts, nine cells a half (DEC-351 (2)); its six parts above.
    first = tuner_layout::OUT_MG_BASE;
    last = tuner_layout::OUTPOST_END;
  } else if (group == "space") {
    // S102's space, three cells a half (DEC-351 (3)); its three parts above.
    first = tuner_layout::SPC_MG_BASE;
    last = tuner_layout::SPACE_END;
  } else {
    return false;
  }

  mask->assign(PARAM_COUNT, 0);

  for (size_t i = first; i < last; ++i) {
    (*mask)[i] = 1;
  }

  return true;
}


// Holds the named groups at what the engine ships and leaves everything else as
// the mask found it. The inverse of --only, which frees one group: this frees
// all of them but a few. S065 needed "everything except tempo and
// piece_placement" and --only could only say "tempo" or "piece_placement".
//
// It does not touch the partition above -- it selects among the same ranges
// free_mask already defines, so test_tuner_groups' three properties are
// unaffected by anything here. A name free_mask refuses is refused here too,
// and an empty list is a no-op, which is what keeps the default behaviour of a
// run that passes no --freeze byte-identical.
//
// Why freeze during the fit rather than zero two groups afterwards: with the
// two groups held, the remaining 815 absorb what they would have taken (817 at
// S065, before S134 narrowed the vector to 823; still 815 since S135 widened
// it to 831, the four columns it added being piece placement's). Fitting all
// of them and then zeroing the two leaves those 815 fitted against values
// that are no longer there. DEC-057.
inline bool freeze_mask(const std::string& groups, std::vector<uint8_t>* mask)
{
  if (mask->size() != PARAM_COUNT) { return false; }

  std::string name;
  std::vector<uint8_t> group_mask;

  // One pass over the list, closing each name at a comma and at the end.
  for (size_t i = 0; i <= groups.size(); ++i) {
    const char c = (i < groups.size()) ? groups[i] : ',';

    if (c == ' ') { continue; }

    if (c != ',') {
      name.push_back(c);
      continue;
    }

    if (name.empty()) { continue; }

    // `all` is accepted by free_mask and would freeze the whole vector, which
    // is a run that fits nothing and reports the starting error. Refused here
    // rather than obeyed, because nothing wants it and a typo that produces it
    // is silent.
    if (name == "all") { return false; }

    if (!free_mask(name, &group_mask)) { return false; }

    for (size_t j = 0; j < PARAM_COUNT; ++j) {
      if (group_mask[j]) { (*mask)[j] = 0; }
    }

    name.clear();
  }

  return true;
}


// `--only` with a list, S123: the union of the named groups and terms, each
// as free_mask() frees it. S123's screen frees a part's own weights with the
// earlier survivors' -- `--only passed_advance,passed_kings` -- and one name
// is the list of one, so every run before it frees exactly what it did. A
// name free_mask() refuses refuses the list, and so does `all` beside
// another name, which would be the whole vector whatever the rest said.
inline bool only_mask(const std::string& groups, std::vector<uint8_t>* mask)
{
  if (groups.find(',') == std::string::npos) { return free_mask(groups, mask); }

  mask->assign(PARAM_COUNT, 0);

  std::string name;
  std::vector<uint8_t> group_mask;
  size_t names = 0;

  for (size_t i = 0; i <= groups.size(); ++i) {
    const char c = (i < groups.size()) ? groups[i] : ',';

    if (c == ' ') { continue; }

    if (c != ',') {
      name.push_back(c);
      continue;
    }

    if (name.empty()) { return false; }
    if (name == "all") { return false; }
    if (!free_mask(name, &group_mask)) { return false; }

    for (size_t j = 0; j < PARAM_COUNT; ++j) {
      if (group_mask[j]) { (*mask)[j] = 1; }
    }

    names++;
    name.clear();
  }

  return names > 0;
}


// The evaluation's exact null directions, and where a fit holds them. S275.
//
// tools/feature_audit's identity report puts the design at rank 784 of 823
// (S134). Thirty-two of the 39 null directions are single pawn columns on ranks
// 1 and 8, which no row can touch -- load() refuses a pawn there -- and Adam
// leaves those exactly where they started: a gradient of exactly zero keeps the
// moment and the velocity at zero, and the step is 0 / (0 + epsilon). The other
// seven are spread over many columns, and there Adam's per-coordinate scaling
// does not keep a step orthogonal to them, so a fit walks along them for
// nothing: no evaluation moves, but up to 129 shipped numbers do, and two fits'
// tables stop being comparable. These are the seven:
//
//   material/table, one per piece but the king: piece_value[t] + c and every
//     square of psqt_mg[t] and psqt_eg[t] a piece of type t can stand on - c.
//     The taper's two weights sum to one, so no piece's score moves.
//   psqt_mg[king] and psqt_eg[king]: every square + c. One king a side, so the
//     White king's + c and the Black king's - c cancel before the taper; load()
//     refuses a row without one king a side, as load_FEN() does.
//
// The gauge picks one point on each of those lines: the level -- the sum over
// the squares its direction moves, psqt_mg[t] and psqt_eg[t] together for a
// piece, one king table's own sum for the king -- stays at the value the fit
// started from, and a piece's value carries the shift. With material and psqt
// both free, a fit's tables then compare square by square with the ones it
// started from, and a change in what a piece is worth shows up in its define,
// where a reader looks for it. Under --only psqt or --freeze material only the
// two king sums are held: the values are frozen, so the tables carry any change
// in a piece's worth, as they always did.
inline constexpr size_t KING_TYPE = 5;

struct gauge_t
{
  std::string name;
  std::vector<size_t> level;  // the columns whose sum is held
  size_t absorb =
      PARAM_COUNT;  // the column the shift goes to; PARAM_COUNT: none
};


// The model's square, mirrored for Black, so one test covers both colours: 0..7
// is a pawn's own eighth rank and 56..63 its own first.
inline bool pawn_can_stand(size_t square)
{ return square >= 8 && square < 56; }


// The seven, in the order feature_audit reports them. The pawn's level leaves
// out the 32 columns no pawn can reach, so a hold never moves them either.
inline std::vector<gauge_t> gauges()
{
  static const char* const names[KING_TYPE + 1] = {"pawn", "knight", "bishop",
                                                   "rook", "queen",  "king"};
  const size_t bases[2] = {MG_BASE, EG_BASE};

  std::vector<gauge_t> out;

  for (size_t type = 0; type < MATERIAL_COUNT; ++type) {
    gauge_t gauge;
    gauge.name = std::string("material/table ") + names[type];
    gauge.absorb = type;

    for (const size_t base : bases) {
      for (size_t square = 0; square < 64; ++square) {
        if (type == 0 && !pawn_can_stand(square)) { continue; }
        gauge.level.push_back(base + type * 64 + square);
      }
    }

    out.push_back(gauge);
  }

  for (const size_t base : bases) {
    gauge_t gauge;
    gauge.name = (base == MG_BASE) ? "psqt_mg[king] sum" : "psqt_eg[king] sum";

    for (size_t square = 0; square < 64; ++square) {
      gauge.level.push_back(base + KING_TYPE * 64 + square);
    }

    out.push_back(gauge);
  }

  return out;
}


// The gauges a run holds: those whose every column the mask leaves free. A
// direction with a frozen column needs no hold -- the free parameters cannot
// move along it without moving that column -- and holding it anyway would write
// a parameter --only or --freeze promised to leave bit-identical.
inline std::vector<gauge_t> held_gauges(const std::vector<uint8_t>& mask)
{
  std::vector<gauge_t> out;

  for (const gauge_t& gauge : gauges()) {
    bool free = (gauge.absorb == PARAM_COUNT) || mask[gauge.absorb] != 0;

    for (const size_t column : gauge.level) {
      free = free && mask[column] != 0;
    }

    if (free) { out.push_back(gauge); }
  }

  return out;
}


// Puts each held gauge's level back where `start` had it and moves the
// difference into the piece's value: c off every column of the level and onto
// the absorbing one, a move along the null direction and so invisible to every
// evaluation. Called after each step, so no vector a fit reports or emits is
// ever off the gauge.
inline void hold_gauges(const std::vector<gauge_t>& held,
                        const double* start,
                        double* params)
{
  for (const gauge_t& gauge : held) {
    double drift = 0.0;

    for (const size_t column : gauge.level) {
      drift += params[column] - start[column];
    }

    drift /= static_cast<double>(gauge.level.size());

    for (const size_t column : gauge.level) {
      params[column] -= drift;
    }

    if (gauge.absorb < PARAM_COUNT) { params[gauge.absorb] += drift; }
  }
}


// S124's box (DEC-350 (5)): each scale factor back into [0, F] after a step,
// as the gauges are held after one; tools/tuner.cpp calls it after each step
// and its ties. Below 0 the factor would flip E1's sign, above F it is no
// factor toward a draw; a factor inside the box, every frozen one among them,
// is left bit-identical.
inline void box_scales(double* params)
{
  for (size_t c = 0; c < tuner_layout::ENDGAME_SCALE_COUNT; ++c) {
    double& f = params[tuner_layout::EGS_BASE + c];
    f = std::clamp(f, 0.0, static_cast<double>(ENDGAME_SCALE_ONE));
  }
}


// Tied mobility cells, S121. A cell the corpus barely reaches is not fitted
// on its own -- AdaGrad and Adam step a coordinate at the learning rate however
// few rows its gradient comes from, so a cell a handful of rows reach walks to
// whatever those rows' results say -- and it is not left at its seed either,
// because DEC-084 ships no constant unfitted. It is tied: it shares one
// parameter with a supported cell of the same piece and half, and ships that
// cell's fitted value times the tie's scale. The tie list is a run's input,
// written before the fit from tools/feature_audit's support report
// (adocs/data/S121_screen.py ties), and stamped into the emitted header.
//
// The same map serves the linear model DEC-326 screens a part over when the
// curve itself is dropped: every cell of a row tied to its count-1 cell with
// scale c, so the row is c times one weight -- the four-weight term S121
// replaced, over whatever count the part defines.
//
// One line a tie, `#` to the end of a line a comment:
//
//   <row> <cell> <anchor> [<scale>]
//
// row mobility_<piece>_<half>, piece knight, bishop, rook or queen, or since
// S123 one of its passed pawn arrays, passed_free, passed_safe,
// passed_king_own, passed_king_enemy or candidate_passer, followed by _<half>,
// whose cells are the own ranks from the second (DEC-329 (4): a weight under
// its support is tied to its nearest rank's same term), or since S125 one of
// its arrays, isolated_backward, isolated_file, doubled_file, backward_rank,
// phalanx, supported or weak_unopposed, followed by _<half>, whose cells are
// its weights' (src/evaluation.hpp; DEC-331 (6): the nearest supported cell of
// the same array and half), or S101's seven arrays and S122's four linear
// ones the same way, never the curve; half mg or eg; or since S124
// endgame_scale, its thirteen factors, one half and so no suffix; or since
// S102 outpost or space followed by _<half>, by their weights' cells
// (DEC-326 (5): the 7-and-8 knight cell is one cell already); scale 1 when
// absent. A cell is tied
// once at most, never to itself, and an anchor is never tied, so no tie reads a
// value another tie has yet to write.
struct tie_t
{
  size_t tied;
  size_t anchor;
  double scale;
};


// A tie row's name to its first parameter and its width; false for a name
// that is no row.
inline bool tie_row(const std::string& name, size_t* base, size_t* width)
{
  static const char* const pieces[4] = {"knight", "bishop", "rook", "queen"};

  for (int p = 0; p < 4; ++p) {
    for (const char* half : {"mg", "eg"}) {
      if (name == std::string("mobility_") + pieces[p] + "_" + half) {
        *base = ((half[0] == 'm') ? tuner_layout::MOB_MG_BASE
                                  : tuner_layout::MOB_EG_BASE) +
                static_cast<size_t>(MOBILITY_OFFSET[p]);
        *width = static_cast<size_t>(MOBILITY_WIDTH[p]);
        return true;
      }
    }
  }

  struct family_row_t
  {
    const char* name;
    size_t mg_base;
    size_t eg_base;
    size_t width;
  };

  static const family_row_t rows[] = {
      {"passed_free", tuner_layout::PF_MG_BASE, tuner_layout::PF_EG_BASE,
       tuner_layout::PASSED_FREE_COUNT},
      {"passed_safe", tuner_layout::PSF_MG_BASE, tuner_layout::PSF_EG_BASE,
       tuner_layout::PASSED_SAFE_COUNT},
      {"passed_king_own", tuner_layout::PKO_MG_BASE, tuner_layout::PKO_EG_BASE,
       tuner_layout::PASSED_KING_COUNT},
      {"passed_king_enemy", tuner_layout::PKE_MG_BASE,
       tuner_layout::PKE_EG_BASE, tuner_layout::PASSED_KING_COUNT},
      {"candidate_passer", tuner_layout::CP_MG_BASE, tuner_layout::CP_EG_BASE,
       tuner_layout::CANDIDATE_PASSER_COUNT},
      {"isolated_backward", tuner_layout::IB_MG_BASE, tuner_layout::IB_EG_BASE,
       tuner_layout::ISOLATED_BACKWARD_COUNT},
      {"isolated_file", tuner_layout::ISF_MG_BASE, tuner_layout::ISF_EG_BASE,
       tuner_layout::ISOLATED_FILE_COUNT},
      {"doubled_file", tuner_layout::DBF_MG_BASE, tuner_layout::DBF_EG_BASE,
       tuner_layout::DOUBLED_FILE_COUNT},
      {"backward_rank", tuner_layout::BKR_MG_BASE, tuner_layout::BKR_EG_BASE,
       tuner_layout::BACKWARD_RANK_COUNT},
      {"phalanx", tuner_layout::PHX_MG_BASE, tuner_layout::PHX_EG_BASE,
       tuner_layout::PHALANX_COUNT},
      {"supported", tuner_layout::SUP_MG_BASE, tuner_layout::SUP_EG_BASE,
       tuner_layout::SUPPORTED_COUNT},
      {"weak_unopposed", tuner_layout::WKU_MG_BASE, tuner_layout::WKU_EG_BASE,
       tuner_layout::WEAK_UNOPPOSED_COUNT},
      {"threat_pawn", tuner_layout::TPW_MG_BASE, tuner_layout::TPW_EG_BASE,
       tuner_layout::THREAT_PAWN_COUNT},
      {"threat_piece", tuner_layout::TPC_MG_BASE, tuner_layout::TPC_EG_BASE,
       tuner_layout::THREAT_PIECE_COUNT},
      {"threat_minor", tuner_layout::TMN_MG_BASE, tuner_layout::TMN_EG_BASE,
       tuner_layout::THREAT_MINOR_COUNT},
      {"hanging_piece", tuner_layout::HGP_MG_BASE, tuner_layout::HGP_EG_BASE,
       tuner_layout::HANGING_PIECE_COUNT},
      {"hanging_pawn", tuner_layout::HGW_MG_BASE, tuner_layout::HGW_EG_BASE,
       tuner_layout::HANGING_PAWN_COUNT},
      {"threat_king", tuner_layout::TKG_MG_BASE, tuner_layout::TKG_EG_BASE,
       tuner_layout::THREAT_KING_COUNT},
      {"threat_push", tuner_layout::TPU_MG_BASE, tuner_layout::TPU_EG_BASE,
       tuner_layout::THREAT_PUSH_COUNT},
      // S122's linear four. The curve has no tie row: a tie scales an
      // anchor's linear weight, and a curve input's weight enters squared.
      {"ks_checks", tuner_layout::KSK_MG_BASE, tuner_layout::KSK_EG_BASE,
       tuner_layout::KS_CHECKS_COUNT},
      {"ks_weak", tuner_layout::KSW_MG_BASE, tuner_layout::KSW_EG_BASE,
       tuner_layout::KS_WEAK_COUNT},
      {"ks_defenders", tuner_layout::KSD_MG_BASE, tuner_layout::KSD_EG_BASE,
       tuner_layout::KS_DEFENDERS_COUNT},
      {"ks_storm", tuner_layout::KSS_MG_BASE, tuner_layout::KSS_EG_BASE,
       tuner_layout::KS_STORM_COUNT},
      // S102's two, by outpost_feature_t's and space_feature_t's cells.
      {"outpost", tuner_layout::OUT_MG_BASE, tuner_layout::OUT_EG_BASE,
       tuner_layout::OUTPOST_COUNT},
      {"space", tuner_layout::SPC_MG_BASE, tuner_layout::SPC_EG_BASE,
       tuner_layout::SPACE_COUNT},
  };

  for (const family_row_t& row : rows) {
    for (const char* half : {"mg", "eg"}) {
      if (name == std::string(row.name) + "_" + half) {
        *base = (half[0] == 'm') ? row.mg_base : row.eg_base;
        *width = row.width;
        return true;
      }
    }
  }

  // S124's factors, one half and so no suffix: OCB_PURE P>=5 is tied to P 3
  // to 4 at scale 1 before any fit (DEC-350 (2)), `endgame_scale 11 10`.
  if (name == "endgame_scale") {
    *base = tuner_layout::EGS_BASE;
    *width = tuner_layout::ENDGAME_SCALE_COUNT;
    return true;
  }

  return false;
}


inline bool parse_ties(const std::string& text,
                       std::vector<tie_t>* out,
                       std::string* error)
{
  out->clear();
  std::vector<uint8_t> tied(PARAM_COUNT, 0);
  std::vector<uint8_t> anchors(PARAM_COUNT, 0);
  size_t line_number = 0;
  size_t start = 0;

  while (start < text.size()) {
    size_t end = text.find('\n', start);
    if (end == std::string::npos) { end = text.size(); }

    std::string line = text.substr(start, end - start);
    start = end + 1;
    line_number++;

    const size_t hash = line.find('#');
    if (hash != std::string::npos) { line.resize(hash); }

    std::vector<std::string> words;
    std::string word;
    for (const char c : line + " ") {
      if (c == ' ' || c == '\t' || c == '\r') {
        if (!word.empty()) { words.push_back(word); }
        word.clear();
      } else {
        word.push_back(c);
      }
    }

    if (words.empty()) { continue; }

    const auto refuse = [&](const std::string& why) {
      *error = "tie line " + std::to_string(line_number) + ": " + why;
      return false;
    };

    if (words.size() != 3 && words.size() != 4) {
      return refuse("expected `<row> <cell> <anchor> [<scale>]`");
    }

    size_t base = PARAM_COUNT;
    size_t width = 0;

    if (!tie_row(words[0], &base, &width)) {
      return refuse("no table named " + words[0]);
    }

    const auto cell_of = [&](const std::string& s, size_t* cell) {
      if (s.empty() || s.size() > 2 ||
          s.find_first_not_of("0123456789") != std::string::npos) {
        return false;
      }
      const unsigned long value = std::stoul(s);
      if (value >= width) { return false; }
      *cell = static_cast<size_t>(value);
      return true;
    };

    size_t cell = 0;
    size_t anchor = 0;
    if (!cell_of(words[1], &cell) || !cell_of(words[2], &anchor)) {
      return refuse("a cell outside " + words[0] + "'s row");
    }

    if (cell == anchor) { return refuse("a cell tied to itself"); }

    double scale = 1.0;
    if (words.size() == 4) {
      char* rest = nullptr;
      scale = std::strtod(words[3].c_str(), &rest);
      if (rest == words[3].c_str() || *rest != '\0' || !std::isfinite(scale)) {
        return refuse("an unreadable scale " + words[3]);
      }
    }

    // S124's factors are boxed to [0, F] after the ties are copied, so a tie
    // there scaled by anything but 1 would be broken by the box wherever its
    // anchor times the scale left [0, F], the tied cell then not the anchor
    // times the scale; a boxed row takes scale 1 alone.
    if (base == tuner_layout::EGS_BASE && scale != 1.0) {
      return refuse(
          "a tie on endgame_scale takes scale 1: the box after the "
          "ties would break any other");
    }

    const tie_t tie{base + cell, base + anchor, scale};

    if (tied[tie.tied]) { return refuse("a cell tied twice"); }
    if (tied[tie.anchor] || anchors[tie.tied]) {
      return refuse(
          "a chain: an anchor that is tied, or a tied cell that "
          "anchors another");
    }

    tied[tie.tied] = 1;
    anchors[tie.anchor] = 1;
    out->push_back(tie);
  }

  return true;
}


// A tie binds only where the fit is free to move both ends: a frozen anchor
// would hand a frozen value to a cell the fit means to fit, and a frozen tied
// cell would be written by a run that promised to leave it alone.
inline bool ties_fit_mask(const std::vector<tie_t>& ties,
                          const std::vector<uint8_t>& mask,
                          std::string* error)
{
  for (const tie_t& tie : ties) {
    if (!mask[tie.tied] || !mask[tie.anchor]) {
      *error = "a tie whose cell or anchor the run holds frozen";
      return false;
    }
  }

  return true;
}


// The step's half of a tie: the tied cell takes no step of its own -- its
// parameter is the anchor's -- and its gradient joins the anchor's through the
// chain rule, d(error)/d(anchor) += scale * d(error)/d(tied).
inline void fold_ties(const std::vector<tie_t>& ties, std::vector<double>* grad)
{
  for (const tie_t& tie : ties) {
    (*grad)[tie.anchor] += tie.scale * (*grad)[tie.tied];
    (*grad)[tie.tied] = 0.0;
  }
}


// And the value's half: every tied cell is its anchor times the scale. The
// tuner calls it once before the first step -- after the run's start figures
// are read at the shipped constants, so a fit's gain is still read against
// what ships (DEC-315), and so the first gradient is taken on the tied
// parameterisation -- and after every step.
inline void copy_ties(const std::vector<tie_t>& ties, double* params)
{
  for (const tie_t& tie : ties) {
    params[tie.tied] = tie.scale * params[tie.anchor];
  }
}


// S121's eight mobility levels, the null directions of a table whose every
// piece adds one cell: per piece type and half, c on every cell of the row and
// -c on every square of the piece's table half moves no row the clamp does
// not bind (tools/feature_audit lists them). No gauge holds them: a gauge
// keeps the table's sum and would move the clamped rows by whatever that sum
// drifted. A mask that frees both sides of one is a fit that walks it for
// nothing but the clamped rows, S275's drift in another form, unless
// `tuner --hold-levels` holds it by projection (S126, below).
struct level_t
{
  std::string name;             // "knight middlegame", as the refusal says it
  size_t type = 0;              // 1 knight to 4 queen: its table and gauge
  bool endgame = false;         // the half
  std::vector<size_t> cells;    // the row's cells, +1 along the level
  std::vector<size_t> squares;  // the table half's squares, -1 along it
};


// The eight, piece by piece, the middlegame half first.
inline std::vector<level_t> levels()
{
  static const char* const pieces[4] = {"knight", "bishop", "rook", "queen"};
  std::vector<level_t> out;

  for (int type = 0; type < 4; ++type) {
    for (int half = 0; half < 2; ++half) {
      level_t level;
      level.name = std::string(pieces[type]) +
                   ((half == 0) ? " middlegame" : " endgame");
      level.type = static_cast<size_t>(type + 1);
      level.endgame = (half == 1);

      const size_t cells = ((half == 0) ? tuner_layout::MOB_MG_BASE
                                        : tuner_layout::MOB_EG_BASE) +
                           static_cast<size_t>(MOBILITY_OFFSET[type]);
      for (int c = 0; c < MOBILITY_WIDTH[type]; ++c) {
        level.cells.push_back(cells + static_cast<size_t>(c));
      }

      const size_t table = ((half == 0) ? MG_BASE : EG_BASE) + level.type * 64;
      for (size_t square = 0; square < 64; ++square) {
        level.squares.push_back(table + square);
      }

      out.push_back(level);
    }
  }

  return out;
}


// The levels `--hold-levels` holds: those whose every square the mask frees
// and every cell it frees or ties at scale 1 to a free anchor, and an endgame
// level only while every S124 factor is frozen at F in `start`.
// tools/tuner.cpp takes a tied cell out of the mask, so the tie list is what
// says the cell still moves. The hold moves every cell of a row by one amount,
// which keeps a tie of scale 1 and breaks any other, and a hold over part of
// a level would write a column --only or --freeze promised to leave
// bit-identical. The factor scales E1, the material and the positional
// endgame sum, which holds a table's endgame squares and not its mobility
// row, so off F a move along an endgame level moves every row whose E1 picks
// that factor: there is no null direction left to hold. DEC-371 (2) freezes
// the thirteen at F.
inline std::vector<level_t> held_levels(const std::vector<uint8_t>& mask,
                                        const std::vector<tie_t>& ties,
                                        const double* start)
{
  std::vector<uint8_t> follows(PARAM_COUNT, 0);
  for (const tie_t& tie : ties) {
    if (tie.scale == 1.0 && mask[tie.anchor] != 0) { follows[tie.tied] = 1; }
  }

  bool factors_at_one = true;
  for (size_t c = 0; c < tuner_layout::ENDGAME_SCALE_COUNT; ++c) {
    const size_t column = tuner_layout::EGS_BASE + c;
    factors_at_one = factors_at_one && mask[column] == 0 &&
                     start[column] == static_cast<double>(ENDGAME_SCALE_ONE);
  }

  std::vector<level_t> out;

  for (const level_t& level : levels()) {
    if (level.endgame && !factors_at_one) { continue; }

    bool free = true;
    for (const size_t cell : level.cells) {
      free = free && (mask[cell] != 0 || follows[cell] != 0);
    }
    for (const size_t square : level.squares) {
      free = free && mask[square] != 0;
    }

    if (free) { out.push_back(level); }
  }

  return out;
}


// False, with `error` naming the first, for a mask that frees both sides of a
// level `held` does not hold; true when every level has a frozen side or is
// held. Without --hold-levels `held` is empty: every `--only mobility` and
// `--only psqt` fit passes and `--only all` is refused, as since S121.
inline bool mobility_levels_held(const std::vector<uint8_t>& mask,
                                 std::string* error,
                                 const std::vector<level_t>& held = {})
{
  for (const level_t& level : levels()) {
    bool cells_free = false;
    for (const size_t cell : level.cells) {
      cells_free = cells_free || mask[cell] != 0;
    }

    bool table_free = false;
    for (const size_t square : level.squares) {
      table_free = table_free || mask[square] != 0;
    }

    bool is_held = false;
    for (const level_t& h : held) {
      is_held = is_held || h.name == level.name;
    }

    if (cells_free && table_free && !is_held) {
      *error = "the free set walks the mobility level of the " + level.name +
               " half: its row's cells and its piece-square table are both "
               "free and nothing holds the level; freeze one side, or hold it "
               "with --hold-levels, which needs every cell and square of the "
               "level free, every tie on its row at scale 1 and, for an "
               "endgame level, every endgame_scale factor frozen at F";
      return false;
    }
  }

  // S126, phase 2 (phase 1's fast check, finding (b)). The levels are not a
  // piece's only null directions through its mobility rows. Its value is
  // untapered and the rows' two taper weights sum to one, so piece_value[t] +
  // c with every cell of mobility_mg[t] and mobility_eg[t] - c moves no row
  // the clamp does not bind while S124's factors sit at F: the piece's gauge
  // less its two levels, g - d_mg - d_eg, which uses no table column. Per
  // piece, a direction a g + b d_mg + e d_eg moves material by a, the rows by
  // b and e and the table halves by -(a + b) and -(a + e); the free set can
  // walk it where every block it moves has a free column, and the run holds
  // it where it lies in the span of the held gauge and levels. A free set
  // that can walk one it does not hold is refused: with the table frozen no
  // hold exists, so it is the value or the rows that must be frozen. The
  // levels' own case is refused above with its own message.
  const std::vector<gauge_t> held_g = held_gauges(mask);
  static const char* const pieces[5] = {"", "knight", "bishop", "rook",
                                        "queen"};

  for (size_t type = 1; type <= 4; ++type) {
    bool any_free[5] = {mask[type] != 0, false, false, false, false};
    bool holds[3] = {false, false, false};

    for (const level_t& level : levels()) {
      if (level.type != type) { continue; }
      const size_t half = level.endgame ? 1 : 0;
      for (const size_t cell : level.cells) {
        any_free[1 + half] = any_free[1 + half] || mask[cell] != 0;
      }
      for (const size_t square : level.squares) {
        any_free[3 + half] = any_free[3 + half] || mask[square] != 0;
      }
      for (const level_t& h : held) {
        holds[1 + half] = holds[1 + half] || h.name == level.name;
      }
    }
    for (const gauge_t& gauge : held_g) {
      holds[0] = holds[0] || gauge.absorb == type;
    }

    // The coefficients (a, b, e) a frozen block forces to zero, a row each;
    // then the same with each direction the run does not hold forced to zero
    // as well. The free set walks an unheld direction when the second rank
    // exceeds the first.
    static const double block_row[5][3] = {
        {1, 0, 0}, {0, 1, 0}, {0, 0, 1}, {1, 1, 0}, {1, 0, 1}};
    std::vector<std::vector<double>> rows;
    for (size_t b = 0; b < 5; ++b) {
      if (!any_free[b]) {
        rows.push_back({block_row[b][0], block_row[b][1], block_row[b][2]});
      }
    }

    const auto rank = [](std::vector<std::vector<double>> m) {
      size_t r = 0;
      for (size_t c = 0; c < 3 && r < m.size(); ++c) {
        size_t pivot = r;
        while (pivot < m.size() && std::fabs(m[pivot][c]) < 1e-12) {
          pivot++;
        }
        if (pivot == m.size()) { continue; }
        std::swap(m[pivot], m[r]);
        for (size_t i = 0; i < m.size(); ++i) {
          if (i == r) { continue; }
          const double f = m[i][c] / m[r][c];
          for (size_t k = 0; k < 3; ++k) {
            m[i][k] -= f * m[r][k];
          }
        }
        r++;
      }
      return r;
    };

    const size_t walkable = rank(rows);
    for (size_t d = 0; d < 3; ++d) {
      if (!holds[d]) {
        std::vector<double> unit(3, 0.0);
        unit[d] = 1.0;
        rows.push_back(unit);
      }
    }

    if (rank(rows) > walkable) {
      *error = std::string("the free set walks a null direction of the ") +
               pieces[type] +
               "'s value and mobility rows that nothing holds: piece_value[" +
               pieces[type] +
               "] + c with every cell of both its mobility "
               "rows - c moves no row the clamp does not bind, the material "
               "untapered and the rows' taper weights summing to one; with its "
               "piece-square table frozen no hold exists, so freeze material "
               "or mobility, or free the table too and hold the levels with "
               "--hold-levels";
      return false;
    }
  }

  return true;
}


// S126: the levels held by projection, `tuner --hold-levels` (DEC-371 (3)).
//
// A level's sum is its row's cells less its table half's squares: d . p, with
// d +1 on every cell and -1 on every square. After every step the hold puts
// each held level's sum back at the start's by moving along d alone, which
// removes the step's component along d: d . (p - start) is that component
// times |d|^2, and the vector before the step had it at zero. It is measured
// from `start`, not from the vector before the step, so no rounding carries
// from one step to the next and a sum is off the start's by one hold's
// rounding however many steps ran.
//
// A held level shares its table half with its piece's gauge, so neither hold
// alone keeps the other: the gauge's move takes c off every square and puts
// 64 c onto the level's sum, and the level's move puts its squares' shift
// into the gauge's sum. A run holding both holds them jointly: the sums kept
// are the levels' and those gauges', the moves are along the levels and those
// gauges, and the amounts are the one solution of M a = r, r each sum's drift
// from the start and M[i][j] the i-th sum of the j-th move. Every move is
// along a null direction -- an endgame level's only at F, which held_levels()
// requires -- so no row the clamp does not bind sees the hold, and each
// gauge's table sum stays where hold_gauges() put it. Per piece M is the
// 3 x 3 block {{W + 64, 0, 64}, {0, W + 64, 64}, {-64, -64, -128}} for a row W
// wide, determinant -128 W (W + 64), never zero; 2 x 2 or 1 x 1 where its gauge
// or a half is not held.
struct kept_t
{
  std::vector<std::pair<size_t, double>> sum;    // the sum kept at the start's
  std::vector<std::pair<size_t, double>> along;  // the direction keeping it
};

struct level_hold_t
{
  std::vector<level_t> levels;  // the levels held, for the run's report
  std::vector<kept_t> kept;
  std::vector<double> inverse;  // M's inverse, kept.size() squared, by row
};


// Built once a run from its held levels and its held gauges; a gauge joins
// only where it shares a square with a held level. With no level held it is
// empty and hold_levels() writes nothing.
inline level_hold_t level_hold(const std::vector<level_t>& held,
                               const std::vector<gauge_t>& gauges)
{
  level_hold_t hold;
  hold.levels = held;

  std::vector<uint8_t> level_square(PARAM_COUNT, 0);

  for (const level_t& level : held) {
    kept_t kept;
    for (const size_t cell : level.cells) {
      kept.sum.push_back({cell, 1.0});
    }
    for (const size_t square : level.squares) {
      kept.sum.push_back({square, -1.0});
      level_square[square] = 1;
    }
    kept.along = kept.sum;
    hold.kept.push_back(kept);
  }

  for (const gauge_t& gauge : gauges) {
    bool shared = false;
    for (const size_t column : gauge.level) {
      shared = shared || level_square[column] != 0;
    }
    if (!shared) { continue; }

    // The gauge's own move, as hold_gauges() makes it.
    kept_t kept;
    for (const size_t column : gauge.level) {
      kept.sum.push_back({column, 1.0});
      kept.along.push_back({column, -1.0});
    }
    if (gauge.absorb < PARAM_COUNT) {
      kept.along.push_back({gauge.absorb, 1.0});
    }
    hold.kept.push_back(kept);
  }

  const size_t n = hold.kept.size();
  std::vector<double> m(n * n, 0.0);
  std::vector<double> column(PARAM_COUNT, 0.0);

  for (size_t j = 0; j < n; ++j) {
    for (const auto& [c, a] : hold.kept[j].along) {
      column[c] = a;
    }
    for (size_t i = 0; i < n; ++i) {
      double s = 0.0;
      for (const auto& [c, a] : hold.kept[i].sum) {
        s += a * column[c];
      }
      m[i * n + j] = s;
    }
    for (const auto& [c, a] : hold.kept[j].along) {
      column[c] = 0.0;
    }
  }

  // Gauss-Jordan with partial pivoting, the identity beside M.
  hold.inverse.assign(n * n, 0.0);
  for (size_t i = 0; i < n; ++i) {
    hold.inverse[i * n + i] = 1.0;
  }

  for (size_t col = 0; col < n; ++col) {
    size_t pivot = col;
    for (size_t r = col + 1; r < n; ++r) {
      if (std::fabs(m[r * n + col]) > std::fabs(m[pivot * n + col])) {
        pivot = r;
      }
    }

    for (size_t k = 0; k < n; ++k) {
      std::swap(m[pivot * n + k], m[col * n + k]);
      std::swap(hold.inverse[pivot * n + k], hold.inverse[col * n + k]);
    }

    const double p = m[col * n + col];
    for (size_t k = 0; k < n; ++k) {
      m[col * n + k] /= p;
      hold.inverse[col * n + k] /= p;
    }

    for (size_t r = 0; r < n; ++r) {
      const double f = m[r * n + col];
      if (r == col || f == 0.0) { continue; }

      for (size_t k = 0; k < n; ++k) {
        m[r * n + k] -= f * m[col * n + k];
        hold.inverse[r * n + k] -= f * hold.inverse[col * n + k];
      }
    }
  }

  return hold;
}


// Puts every kept sum back where `start` had it. tools/tuner.cpp calls it
// after each step and its ties (tuner_optimiser::fit_step()), so no vector a
// fit reports or emits has walked a held level.
inline void hold_levels(const level_hold_t& hold,
                        const double* start,
                        double* params)
{
  const size_t n = hold.kept.size();
  if (n == 0) { return; }

  std::vector<double> drift(n, 0.0);
  for (size_t i = 0; i < n; ++i) {
    for (const auto& [c, a] : hold.kept[i].sum) {
      drift[i] += a * (params[c] - start[c]);
    }
  }

  for (size_t j = 0; j < n; ++j) {
    double amount = 0.0;
    for (size_t i = 0; i < n; ++i) {
      amount += hold.inverse[j * n + i] * drift[i];
    }

    for (const auto& [c, a] : hold.kept[j].along) {
      params[c] -= amount * a;
    }
  }
}

}  // namespace tuner_groups
