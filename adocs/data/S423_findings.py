#!/usr/bin/env python3
"""S423: the refactor's findings in src/, each located by its text at a commit.

    python3 -I -B adocs/data/S423_findings.py [--rev REV]

The findings are the 2026-12-10 analysis's (style, board, search, eval and
front analysts, at 2fb871b), condensed to what the refactor's steps need and
each given to one step (S440 to S448, or S386, the proposal's step 3). Each row
names a file and a pattern, and this script finds the lines at REV (default
HEAD) through `git show`, never the working tree, and prints the commit it
read. A row whose pattern does not match as the row says is printed as
MISSING and the script exits 1: a later commit that moves the text is seen,
and the row is re-anchored or dropped with the reason.

Modes:
  line   the one line matching START (a second match is an error);
  each   every line matching START (at least one);
  func   from the line matching START to the brace that closes the first
         `{` at or after it, counted on the code with comments and literals
         blanked (S423_lines.py's scanner);
  span   from the line matching START to the first line at or after it
         matching END;
  block  the run of comment-only lines holding the line matching START.

Prints, per step and then per file, `id kind lines what`, the number of lines
each row covers and the total per step. Line counts here are of the spans as
written; what a step removes is its own reading. After each row, the mutants of
tools/mutants/ at REV whose anchor text covers a line of the row's span
(S423_mutants.py's loader): each must be re-anchored, or shown still killed,
by the step that edits those lines. Last, per step, the mutants anchored
anywhere in the files the step edits (STEP_FILES): a comment pass over a
whole file can move any of them.
"""
import os
import re
import subprocess
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from S423_lines import count, scan  # noqa: E402
from S423_mutants import load as load_mutants  # noqa: E402

# The files each step edits as a whole (a comment pass, a move, a rename).
STEP_FILES = {
    "S440": ["src/search.cpp", "src/search.hpp", "src/transposition_table.cpp",
             "src/transposition_table.hpp", "src/correction_history.hpp"],
    "S441": ["src/leaf_walk.cpp", "src/leaf_walk.hpp"],
    "S442": ["src/bitboard.cpp", "src/bitboard.hpp", "src/data_structures.hpp", "src/bb_tables.hpp",
             "src/utils.cpp", "src/utils.hpp", "src/log.hpp"],
    "S443": ["src/chesso.cpp", "src/uci.hpp", "src/openings.cpp", "src/openings.hpp", "src/main.cpp",
             "src/openings_embedded.S"],
    "S444": ["src/evaluation.cpp", "src/evaluation.hpp", "src/eval_tables.hpp", "src/eval_trace.hpp"],
    "S445": ["src/search_params.hpp", "src/search_params.cpp"],
}

# (step, file, id, kind, what, mode, start, end)
ROWS = [
    # S440, the proposal's step 1: search and TT, comments then dead and redundant code.
    ("S440", "src/search.cpp", "F01", "redundant", "one boolean computed twice under two names",
     "each", r"const bool whole_search_(mated_entry|found_mated) =", None),
    ("S440", "src/search.cpp", "F04", "redundant", "one-argument history_gravity_update overload",
     "span", r"^void history_gravity_update\(int16_t& entry, int bonus\)$", r"^\{ history_gravity_update"),
    ("S440", "src/search.cpp", "F09", "dead", "unused include <limits>", "line", r"^#include <limits>", None),
    ("S440", "src/search.cpp", "F14", "redundant", "checkmate test written five times",
     "each", r"^\s+is_check\(game\)(;| &&)$", None),
    ("S440", "src/search.cpp", "F08", "redundant", "zero_window_research() returns scouted_child()",
     "func", r"^static constexpr child_label_t zero_window_research\(", None),
    ("S440", "src/transposition_table.cpp", "F05", "redundant", "tt_free = assert + tt_release",
     "func", r"^void tt_free\(transposition_table_t\* tt\)", None),
    ("S440", "src/transposition_table.cpp", "F18", "redundant", "tt_store_entry scans the cluster twice",
     "func", r"^void tt_store_entry\(", None),
    ("S440", "src/correction_history.hpp", "F03", "redundant",
     "function templates over correction_table_t, one instantiation", "each", r"^template <size_t Entries>", None),
    ("S440", "src/data_structures.hpp", "F03", "false",
     "correction_table_t's comment: the S110/S111 tables it reserves for were reverted (H0)",
     "block", r"S110 and S111 hold in reserve", None),
    ("S440", "src/data_structures.hpp", "F03", "redundant", "template correction_table_t, one instantiation",
     "span", r"^template <size_t Entries>$", r"^\};"),
    ("S440", "src/search.cpp", "C1", "comment", "largest comment block of search.cpp",
     "block", r"^  // Reverse futility pruning, also called", None),

    # S441, step 2: leaf_walk leaves the engine library.
    ("S441", "src/leaf_walk.cpp", "F02", "tool-only", "datagen's corpus walk, whole file", "span", r"\A", r"\Z"),
    ("S441", "src/leaf_walk.hpp", "F02", "tool-only", "its header, whole file", "span", r"\A", r"\Z"),

    # S386, step 3: dead code and false statements outside S440's files.
    ("S386", "src/bb_tables.hpp", "B01", "dead", "passed_w_pawns_masks, read by nothing (S411 cites it)",
     "span", r"passed_w_pawns_masks\[64\] = \{", r"^\};"),
    ("S386", "src/bb_tables.hpp", "B01", "dead", "passed_b_pawns_masks, read by nothing (S411 cites it)",
     "span", r"passed_b_pawns_masks\[64\] = \{", r"^\};"),
    ("S386", "src/utils.hpp", "B02", "dead", "index_to_file, no caller (owner's helper)",
     "func", r"^inline uint8_t index_to_file", None),
    ("S386", "src/utils.cpp", "B02", "dead", "piece_to_char, only a commented-out call (owner's)",
     "func", r"^inline char piece_to_char", None),
    ("S386", "src/utils.cpp", "B02", "dead", "print_bboard, no caller (owner's)",
     "func", r"^std::string print_bboard\(bb_t board\)", None),
    ("S386", "src/log.hpp", "B02", "dead", "to_hexstr, no caller (owner's)", "func", r"^inline std::string to_hexstr", None),
    ("S386", "src/data_structures.hpp", "B02", "dead", "POP_BIT, no user (owner's)", "line", r"^#define POP_BIT", None),
    ("S386", "src/data_structures.hpp", "B03", "dead", "unpacked_move_t::operator bool, no boolean use",
     "span", r"explicit operator bool\(\) const", r"^  \}"),
    ("S386", "src/data_structures.hpp", "B05", "dead", "unused includes <list>, <stack>",
     "each", r"^#include <(list|stack)>", None),
    ("S386", "src/bitboard.cpp", "B05", "dead", "unused include <limits>", "line", r"^#include <limits>", None),
    ("S386", "src/bitboard.cpp", "B05", "dead", "commented-out flags under the TODO in algebraic_to_move (S348 first)",
     "block", r"// TODO: Use this", None),
    ("S386", "src/utils.cpp", "B05", "dead", "commented-out call", "line", r"// res \+= piece_to_char", None),
    ("S386", "src/log.hpp", "B05", "dead", "commented-out log file", "each", r"^// (#include <fstream>|static std::ofstream)", None),
    ("S386", "src/bitboard.cpp", "B08", "dead", "if (king_bb): false arm never taken since S223/S208",
     "each", r"^\s*if \(king_bb\) \{", None),
    ("S386", "src/bitboard.cpp", "B08", "dead", "pawn mask that never changes all_pawns",
     "line", r"& 0x00FFFFFFFFFFFF00ULL", None),
    ("S386", "src/bitboard.cpp", "B09", "dead", "castling_rook()'s default arm", "span",
     r"^static inline castling_rook_t castling_rook\(", r"^\}"),
    ("S386", "src/bitboard.cpp", "B09", "dead", "rook.piece != EMPTY, always true", "each", r"if \(rook\.piece != EMPTY\)", None),
    ("S386", "src/bitboard.cpp", "B10", "dead", "size() < 1 in load_FEN: split_string yields no empty token",
     "each", r"\.size\(\) < 1", None),
    ("S386", "src/data_structures.hpp", "B30", "false", "board_t: scalars no longer follow hash",
     "block", r"follow `hash` immediately", None),
    ("S386", "src/data_structures.hpp", "E10", "false", "storm: 'nothing computes one today'",
     "line", r"nothing computes$", None),
    # E10 in src/eval_tables.hpp, 'A pawn priced at 78', dropped by "Correct the fit comment above the
    # piece-square tables (S126)": that commit rewrote the sentence, so the row has no text left to find.
    ("S386", "src/evaluation.cpp", "E10", "false", "'fitted value of 83'", "line", r"fitted value of 83", None),
    ("S386", "src/evaluation.cpp", "E10", "false", "mop-up 'Unneeded ... while weights are all zero'",
     "block", r"Unneeded in the engine library$", None),
    ("S386", "src/evaluation.cpp", "E10", "false", "'at the identity neither is compiled in' (mop-up is)",
     "block", r"at the identity neither is compiled in", None),
    ("S386", "src/evaluation.cpp", "E10", "false", "'it is not the rule any more' against CLAUDE.md's hazard",
     "line", r"it is not the rule any more", None),
    ("S386", "src/evaluation.hpp", "E10", "false", "undated timing '1.36 ns, against 15.93'", "block", r"1\.36 ns, against 15\.93", None),
    ("S386", "src/evaluation.cpp", "E10", "false", "undated '164 instructions'", "line", r"same 164 instructions with the term", None),
    ("S386", "src/evaluation.cpp", "E09", "dead", "unused includes", "each",
     r'^#include (<iostream>|<unordered_map>|"transposition_table\.hpp"|"utils\.hpp")', None),
    ("S386", "src/search_params.hpp", "F29", "false", "'not asked for quiets at all' (it is)",
     "line", r"not asked for quiets at all", None),
    ("S386", "src/chesso.cpp", "F1", "dead", "is_debug, written and never read (owner's)", "each", r"\bis_debug\b", None),
    ("S386", "src/uci.hpp", "F2", "dead", "searchmoves, ponder, mate_in_n_moves: never read or written",
     "each", r"^\s+(std::vector<move_t> searchmoves|bool ponder|int mate_in_n_moves)", None),
    ("S386", "src/chesso.cpp", "F3", "redundant", "opening_book_loaded = book non-empty", "each", r"\bopening_book_loaded\b", None),
    ("S386", "src/openings.cpp", "F6", "dead", "swap_endian(uint32_t), no caller (owner's)",
     "func", r"^inline uint32_t swap_endian\(uint32_t num\)", None),
    ("S386", "src/openings.cpp", "F7", "dead", "CASTLING_SIZE, TURN_SIZE, read by nothing",
     "each", r"^#define (CASTLING_SIZE|TURN_SIZE)", None),
    ("S386", "src/openings.cpp", "F11", "dead", "MSVC arm of U64 (no MSVC arm builds, DEC-130)",
     "span", r"^#ifdef _MSC_VER|^#if defined\(_MSC_VER\)", r"^#endif"),
    ("S386", "src/chesso.cpp", "F10", "dead", "commented-out reply", "line", r"// uci_reply\(\"info score 0", None),
    ("S386", "src/chesso.cpp", "F24", "false", "'the three lines above' (five option lines)", "block", r"the three lines above", None),
    ("S386", "src/chesso.cpp", "F24", "false", "'the check must be wick'", "block", r"the check must be wick", None),
    ("S386", "src/chesso.cpp", "TODO", "dead", "bare TODO in command_ponderhit (S386's list)", "line", r"^  // TODO$", None),
    ("S386", "src/openings.cpp", "TODO", "dead", "'More efficient way to loop over pieces' (S386's list)",
     "line", r"TODO: More efficient way", None),

    # S442, step 4: board, generator, parsers -- comments, then compaction.
    ("S442", "src/utils.cpp", "B12", "compact", "char_to_piece unordered_map (one letter table covers it)",
     "span", r"char_to_piece", r"^\}"),
    ("S442", "src/bitboard.cpp", "B12", "compact", "generate_FEN's 12-case piece switch",
     "span", r"^std::string generate_FEN\(", r"^\}"),
    ("S442", "src/bitboard.cpp", "B15", "compact", "fix_weirdo_castling written twice", "each",
     r"^(move_t|unpacked_move_t|bool|void) fix_weirdo_castling\(", None),
    ("S442", "src/bitboard.cpp", "B17", "compact", "initialize_game_const_data: bishop and rook blocks alike",
     "func", r"^void initialize_game_const_data\(", None),
    ("S442", "src/bitboard.cpp", "B19", "redundant", "promotion maps = pawn + promoted_to",
     "each", r"^static constexpr piece_t (w|b)_promotion_map|(w|b)_promotion_map\[", None),
    ("S442", "src/bitboard.cpp", "B20", "construct", "template <color_t> only to pick a base index",
     "each", r"^template <color_t Color>$", None),
    ("S442", "src/bitboard.cpp", "B21", "compact", "six public generator wrappers", "each",
     r"^size_t generate_(moves|captures|quiets)\(", None),
    ("S442", "src/bitboard.cpp", "B22", "compact", "cleanup_board rewrites what its memset zeroed",
     "func", r"^void cleanup_board\(", None),
    ("S442", "src/bitboard.hpp", "B32", "construct", "enum class repetition_kind_t", "line", r"^enum class repetition_kind_t", None),
    ("S442", "src/bitboard.hpp", "C5", "naming", "colour beside color", "each", r"\bcolour\b", None),
    ("S442", "src/data_structures.hpp", "F06", "redundant", "transposition_table_t::entry_count = clusters x 3",
     "line", r"^  size_t entry_count = 0;", None),
    ("S442", "src/data_structures.hpp", "B03", "construct", "position_t constructors and operators, used for .file/.rank only",
     "span", r"^struct position_t$", r"^\};"),
    ("S442", "src/log.hpp", "C7", "construct", "class stopwatch_t (owner's)", "span", r"^class stopwatch_t", r"^\};"),
    ("S442", "src/data_structures.hpp", "C1", "comment", "largest comment block of data_structures.hpp",
     "block", r"^// THE PAWN TABLE, S118", None),

    # S443, step 5: UCI front end -- comments, then compaction.
    ("S443", "src/chesso.cpp", "F4", "redundant", "promotion_to_string duplicates utils' promotion_to_str (owner's)",
     "func", r"^std::string promotion_to_string\(const promotion_t promotion\)", None),
    ("S443", "src/openings.cpp", "F5", "redundant", "poly_promo_to_bb_promo is the identity on 0..4 (owner's)",
     "func", r"^promotion_t poly_promo_to_bb_promo\(", None),
    ("S443", "src/openings.cpp", "F14", "compact", "three swap_endian overloads + entry_key/entry_field_16",
     "each", r"^inline (uint16_t|uint32_t|uint64_t) swap_endian|^(static )?(inline )?uint(16|64)_t entry_(key|field_16)\(", None),
    ("S443", "src/chesso.cpp", "F12", "compact", "four legality searches over one generated list",
     "each", r"^(bool|static bool|move_t|static move_t) (check_move_legality|try_move|validate_book_move|first_legal_move)\(", None),
    ("S443", "src/chesso.cpp", "F17", "compact", "17 per-handler 'Command [x]' logs, 5 naming the wrong command",
     "each", r'LOG_I << "Command \[', None),
    ("S443", "src/chesso.cpp", "F19", "compact", "algebraic_to_uci_move's promotion switch",
     "func", r"algebraic_to_uci_move\(", None),
    ("S443", "src/uci.hpp", "F26", "style", "reference out-parameters", "each", r"(int|uint64_t)& out", None),
    ("S443", "src/chesso.cpp", "C1", "comment", "iterative_deepening_search's history blocks",
     "block", r"^    // An aborted iteration is still worth to evaluate", None),

    # S444, step 6: evaluation -- comments, dead code, move ordering out.
    ("S444", "src/evaluation.cpp", "E01", "placement", "move ordering at the head of evaluation.cpp",
     "span", r"^#define MVV_|^static constexpr int MVV_|MVV_", r"piece_values_abs\[\]|piece_values_abs\[[0-9A-Z_]*\] ="),
    ("S444", "src/evaluation.cpp", "E01", "placement", "capture_score / score_move at the tail of evaluation.cpp",
     "span", r"captured_piece\(", r"\Z"),
    ("S444", "src/evaluation.hpp", "E01", "placement", "capture_score, quiet_history_sum, score_move in the header",
     "each", r"^(inline )?(int|int32_t|static inline int) (capture_score|quiet_history_sum|score_move)\(", None),
    ("S444", "src/evaluation.cpp", "E11", "construct", "std::conditional_t local", "line", r"std::conditional_t<collect", None),
    ("S444", "src/evaluation.cpp", "C7", "construct", "lambdas all/any/at", "each", r"const auto (all|any|at) = \[", None),
    ("S444", "src/evaluation.cpp", "C1", "comment", "largest comment block of evaluation.cpp", "block", r"^// Landed at zero, deliberately, and fitted by tools/tuner", None),
    ("S444", "src/evaluation.hpp", "E15", "comment", "LAZY_EVAL_MARGIN described where it does not live",
     "block", r"^// score: cheap - LAZY_EVAL_MARGIN at beta", None),

    # S445, step 7: search_params.hpp, one line per parameter.
    ("S445", "src/search_params.hpp", "C3", "comment", "the X-macro list", "span",
     r"^#define CHESSO_SEARCH_PARAMS\(X\)", r"^\s*$"),

    # S446, step 8: test- and tool-only code out of the engine library.
    ("S446", "src/bitboard.cpp", "B11", "test-only", "see(), the oracle of see_ge (tests only)", "func", r"^int see\(", None),
    ("S446", "src/bitboard.cpp", "B11", "test-only", "SAN writer and its helpers",
     "span", r"get_ambiguous_move\(", r"^std::string move_to_algebraic|^\}$"),
    ("S446", "src/bitboard.cpp", "B11", "test-only", "move_to_algebraic", "func", r"^std::string move_to_algebraic\(", None),
    ("S446", "src/bitboard.cpp", "B11", "test-only", "algebraic_to_move (tools and tests; S348 edits it)",
     "func", r"^move_t algebraic_to_move\(", None),
    ("S446", "src/bitboard.cpp", "B11", "test-only", "is_capturing_king", "func", r"^bool is_capturing_king\(", None),
    ("S446", "src/bitboard.cpp", "B11", "test-only", "magic_is_collision_free (test_engine, magic_gen)",
     "func", r"^bool magic_is_collision_free\(", None),
    ("S446", "src/data_structures.hpp", "B11", "test-only", "TT_SIZE, THREE_FOLD_REP_2_POS, CLOSED_POSITION",
     "each", r"^#define (TT_SIZE|THREE_FOLD_REP_2_POS|CLOSED_POSITION)", None),

    # S447, step 9: structure.
    ("S447", "src/search.cpp", "C2", "structure", "negamax_at", "func", r"^negamax_at\(|^static int negamax_at\(|^int negamax_at\(", None),
    ("S447", "src/search.cpp", "C2", "structure", "quiescence", "func", r"^static int quiescence\(|^int quiescence\(", None),
    ("S447", "src/bitboard.cpp", "C2", "structure", "load_FEN", "func", r"^bool load_FEN\(", None),
    ("S447", "src/chesso.cpp", "C2", "structure", "iterative_deepening_search, the root loop",
     "func", r"^uci_search_result_t iterative_deepening_search\(", None),
    ("S447", "src/search.cpp", "F13", "compact", "TT entry copied into six locals", "each",
     r"^\s+(const )?(move_t|int|int16_t|uint8_t|bool) tt_(move|eval|entry_depth|entry_type|entry_score|entry_no_move_skipped) =", None),
    ("S447", "src/search.cpp", "F17", "construct", "two lambdas memoising is_check", "each", r"= \[&\]\(\)", None),
    ("S447", "src/bitboard.cpp", "B31", "uniform", "the tables parameter beside game_tables()", "each", r"game_tables\(\)", None),

    # S448, step 10: efficiency, kept only if simpler or measured.
    ("S448", "src/bitboard.cpp", "B23", "speed", "unmake calls the runtime-dispatched eval hooks", "each",
     r"^\s+eval_(add|remove)_piece\(board, ", None),
    ("S448", "src/bitboard.cpp", "B26", "speed", "side key toggled as two xors", "each", r"side_randoms\[(us|them)\]", None),
    ("S448", "src/data_structures.hpp", "F20", "speed", "killer_moves[2][MAX_PLY]: a ply's two killers 512 bytes apart",
     "line", r"killer_moves\[2\]\[MAX_PLY\]", None),
    ("S448", "src/data_structures.hpp", "B27", "speed", "zobrist_randoms_t inside every game_t", "span",
     r"^struct zobrist_randoms_t", r"^\};"),
    ("S448", "src/search.cpp", "F24", "speed", "lmr_node_adjustment's five ifs", "func", r"lmr_node_adjustment\(", None),
]


# Names the rows call dead or unread: every place each occurs as a word in the
# code (comments and literals blanked) of src/, tests/ and tools/ at REV is
# printed, so "read by nothing" is the list showing its definition alone.
DEAD_NAMES = ["passed_w_pawns_masks", "passed_b_pawns_masks", "index_to_file", "piece_to_char",
              "print_bboard", "to_hexstr", "POP_BIT", "is_debug", "searchmoves", "mate_in_n_moves",
              "CASTLING_SIZE", "TURN_SIZE", "count_legal_moves", "gen_masks", "move_belongs_to_side_to_move"]


def code_uses(rev, name, texts):
    out = subprocess.run(["git", "grep", "-n", "-w", "-e", name, rev, "--", "src", "tests", "tools"],
                         stdout=subprocess.PIPE).stdout.decode("utf-8", "replace")
    uses = []
    for line in out.splitlines():
        _rev, path, num, _rest = line.split(":", 3)
        if path not in texts:
            texts[path] = git("show", "%s:%s" % (rev, path)).decode("utf-8", "replace")
        if path not in CODE:
            CODE[path] = scan(texts[path])[1].split("\n")
        if re.search(r"\b%s\b" % re.escape(name), CODE[path][int(num) - 1]):
            uses.append("%s:%s" % (path, num))
    return uses


CODE = {}


def git(*args):
    return subprocess.run(["git"] + list(args), check=True, stdout=subprocess.PIPE).stdout


def brace_end(code_lines, start):
    depth, seen = 0, False
    for k in range(start, len(code_lines)):
        for ch in code_lines[k]:
            if ch == "{":
                depth += 1
                seen = True
            elif ch == "}":
                depth -= 1
                if seen and depth == 0:
                    return k
    return None


def locate(text, mode, start, end):
    """[(first, last)] 1-based spans, or None when the row does not hold."""
    lines = text.split("\n")
    if start == r"\A":
        return [(1, len(lines) - (1 if text.endswith("\n") else 0))]
    flags, code, _mask = scan(text)
    code_lines = code.split("\n")
    hits = [k for k, line in enumerate(lines) if re.search(start, line)]
    if not hits:
        return None
    if mode == "line":
        return [(hits[0] + 1, hits[0] + 1)] if len(hits) == 1 else None
    if mode == "each":
        return [(k + 1, k + 1) for k in hits]
    k = hits[0]
    if mode == "func":
        last = brace_end(code_lines, k)
        return None if last is None else [(k + 1, last + 1)]
    if mode == "span":
        for j in range(k, len(lines)):
            if (end == r"\Z" and j == len(lines) - 1) or (end != r"\Z" and j > k and re.search(end, lines[j])):
                return [(k + 1, j + 1)]
        return None
    if mode == "block":
        def comment_only(j):
            return flags[j][1] and not flags[j][0]
        if not comment_only(k):
            return None
        a = k
        while a > 0 and comment_only(a - 1):
            a -= 1
        b = k
        while b + 1 < len(lines) and comment_only(b + 1):
            b += 1
        return [(a + 1, b + 1)]
    raise SystemExit("unknown mode " + mode)


def main(argv):
    rev = "HEAD"
    if argv[:1] == ["--rev"]:
        rev = argv[1]
    elif argv:
        raise SystemExit(__doc__)
    sha = git("rev-parse", rev).decode().strip()
    print("findings located at: %s %s" % (rev, sha))
    texts = {}
    missing = 0
    by_step = defaultdict(list)
    anchored = defaultdict(lambda: defaultdict(set))  # file -> line -> mutant ids
    for mu in load_mutants(rev):
        f = mu["file"]
        if f not in texts:
            texts[f] = git("show", "%s:%s" % (rev, f)).decode("utf-8", "replace")
        for old, _new in mu["pairs"]:
            if texts[f].count(old) != 1:
                continue
            first = texts[f].count("\n", 0, texts[f].find(old)) + 1
            for k in range(first, first + old.count("\n") + 1):
                anchored[f][k].add(mu["id"])
    for step, path, fid, kind, what, mode, start, end in ROWS:
        if path not in texts:
            texts[path] = git("show", "%s:%s" % (rev, path)).decode("utf-8", "replace")
        spans = locate(texts[path], mode, start, end)
        if spans is None:
            missing += 1
            by_step[step].append((path, fid, kind, what, None, 0, set()))
            continue
        covered = sum(b - a + 1 for a, b in spans)
        where = ",".join("%d" % a if a == b else "%d-%d" % (a, b) for a, b in spans)
        hit = set()
        for a, b in spans:
            for k in range(a, b + 1):
                hit |= anchored[path].get(k, set())
        by_step[step].append((path, fid, kind, what, where, covered, hit))
    for step in sorted(by_step):
        rows = by_step[step]
        print()
        hits = set().union(*(r[6] for r in rows))
        print("%s: %d rows, %d lines covered, %d mutants anchored in them" % (
            step, len(rows), sum(r[5] for r in rows), len(hits)))
        for path, fid, kind, what, where, covered, hit in sorted(rows, key=lambda r: r[0]):
            print("  %-26s %-5s %-10s %-16s %4s  %s" % (
                path[4:], fid, kind, where if where else "MISSING", covered, what))
            if hit:
                print("  %-26s       mutants: %s" % ("", " ".join(sorted(hit))))
        if step in STEP_FILES:
            sums = dict(total=0, code=0, comment=0, blank=0)
            for f in STEP_FILES[step]:
                if f not in texts:
                    texts[f] = git("show", "%s:%s" % (rev, f)).decode("utf-8", "replace")
                c = count(texts[f], f)
                for key in sums:
                    sums[key] += c[key]
            print("  lines of the %d files %s edits: total %d, code %d, comment %d, blank %d" % (
                len(STEP_FILES[step]), step, sums["total"], sums["code"], sums["comment"], sums["blank"]))
            whole = defaultdict(set)
            for f in STEP_FILES[step]:
                for ids in anchored[f].values():
                    whole[f] |= ids
            print("  mutants anchored in the files %s edits: %d (%s)" % (
                step, len(set().union(*whole.values())),
                ", ".join("%s %d" % (f[4:], len(ids)) for f, ids in sorted(whole.items()) if ids) or "none"))
    print()
    print("names called dead or unread, each place they occur in code of src/, tests/, tools/:")
    for name in DEAD_NAMES:
        uses = code_uses(sha, name, texts)
        print("  %-28s %d  %s" % (name, len(uses), " ".join(uses)))
    print()
    print("rows %d, missing %d" % (len(ROWS), missing))
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
