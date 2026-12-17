# Measured on the DEC-049 machine, 2026-08-14: the whole "fast" label is 18 s
# in Release and the two slowest binaries are 165 s and 216 s in Debug, so the
# Debug budget is a little over twice the slowest of those and the Release one
# is unchanged. A build type this does not name gets the Debug figure, which is
# the safe direction: a wrong timeout that is too long only delays a hang
# report, and one that is too short reports a failure that is not there.
if(CMAKE_BUILD_TYPE STREQUAL "Release" OR CMAKE_BUILD_TYPE STREQUAL "MinSizeRel")
     set(CHESSO_TEST_TIMEOUT 60)
else()
     set(CHESSO_TEST_TIMEOUT 600)
endif()
message("-- Test timeout ${CHESSO_TEST_TIMEOUT}s (build type ${CMAKE_BUILD_TYPE})")

# Every python3 below runs with -B (S418). Python otherwise caches a module it
# imports under __pycache__/ beside the source, and -I does not imply -B, so a
# first run of the suite in a fresh clone left tools/__pycache__/ and
# adocs/data/__pycache__/ behind. Two lines are the exception: test_s198_pairs
# and test_s105_pairs keep their text, which S408's mutants I01 and I02 anchor
# on, and their scripts set sys.dont_write_bytecode themselves. -B does not
# reach a process the test starts; DEV_MANUAL.md, "Test", names the scripts
# and children that set it themselves.

# Every doctest binary needs the same include paths and the same engine
# library, and every ctest entry of theirs is expected to finish in seconds but
# test_tuner_gradient_plants_king_curve. That one and test_perft, which is not
# doctest and is registered separately further down, carry the "slow" label.
#
# The library is chesso_engine for every test but those of the tuner's model,
# which link its trace build (S262, src/eval_trace.hpp) through
# add_trace_doctest_target below; one test binary cannot link both.
function(add_doctest_target_linking name library)
     add_executable(${name} ${name}.cpp)

     target_include_directories(${name} SYSTEM PRIVATE doctest/doctest)
     target_include_directories(${name} SYSTEM PRIVATE third_party/nlohmann)
     target_include_directories(${name} PRIVATE ${CMAKE_CURRENT_SOURCE_DIR})
     target_include_directories(${name} PRIVATE ../src)

     target_link_libraries(${name} PRIVATE ${library})

     # The source tree, for every doctest binary, so a new one reads its
     # fixtures from there, and the tally ctest reads from any directory,
     # without a line of its own (S322). Until S322 each binary took its own
     # line, and one without it passed under ctest, run from build/tests on the
     # copy of tests/assets/ this file made until S324, and failed from anywhere
     # else. What reads through it: the JSON suites and the perft assets, by
     # test_helpers.hpp's load_json (S310) and test_chesso's own loader (S320);
     # adocs/data/S165_defender_set.tsv, the 104 proved defender nodes S165 built
     # to measure the mate-band guard, by test_search's pruning and reduction
     # guards (S191) and test_engine's mate-safety defender root (S289, and S292
     # after S289's guard was reverted); adocs/data/S024_census_positions.txt by
     # test_search's re-search site cases; S145's sets by test_mate_breadth
     # (S156) and test_mate_pv (S147); S170's cases by test_mate_carry; and
     # MANUAL.md by test_uci_surface.
     target_compile_definitions(${name}
          PRIVATE CHESSO_SOURCE_DIR="${CMAKE_SOURCE_DIR}")

     # Anything past the two named arguments goes to the binary: a doctest filter,
     # where one binary is split over several entries.
     add_test(NAME ${name} COMMAND ${CMAKE_CURRENT_BINARY_DIR}/${name} ${ARGN})

     # A fast test that stops making progress is a bug. Without an explicit
     # timeout it would burn CTest's 1500 second default before saying so.
     #
     # It has to be the build's timeout and not one number, though. 60 s is
     # right for the Release build the gate runs -- the whole label is 18 s --
     # and impossible for the Debug one, where the assertions INV-2 and INV-4
     # live in are on and the optimiser is off: `ctest --test-dir build-debug
     # -L fast` reported Timeout on test_movegen and test_search until S067,
     # and run directly they take 165.33 s and 215.91 s and pass, 14 of 14 and
     # 44 of 44. So the only command that runs those two invariants reported a
     # failure that was the clock rather than an assertion.
     # 2026-08-14_test_review-F03.
     set_tests_properties(${name}
          PROPERTIES LABELS "fast" TIMEOUT ${CHESSO_TEST_TIMEOUT})
endfunction()

function(add_doctest_target name)
     add_doctest_target_linking(${name} chesso_engine)
endfunction()

function(add_trace_doctest_target name)
     add_doctest_target_linking(${name} chesso_engine_trace ${ARGN})
endfunction()

add_doctest_target(test_chesso)
add_doctest_target(test_openings)
add_doctest_target(test_movegen)
add_doctest_target(test_evaluation)
add_doctest_target(test_search)
add_doctest_target(test_engine)

# The label `debug` puts a test in tools/gate_extra.sh's Debug stage, the only
# run in which src/'s asserts are live. It goes to a test that makes moves or
# searches and is cheap in Debug (DEC-416 (c)), or that reads differently there
# (test_tuner_gradient, DEC-406), and is set beside its registration. These six
# are DEC-167 (2)'s.
set_property(TEST test_chesso test_openings test_movegen test_evaluation
                  test_search test_engine
             APPEND PROPERTY LABELS debug)

# S028 wrote this as the check on the tuner's hand-written model of evaluate(),
# tools/eval_model.hpp: a model that drifts from the engine tunes the wrong
# function and nothing downstream notices. Since S262 the tuner fits the
# engine's trace (test_eval_trace below), and S276 deleted the mirror when
# tools/feature_audit and tools/truncation_scan moved to the trace too. What
# this file holds now is the engine's counts, per colour, against the hand walk
# in tests/test_walked_counts.hpp and against hand-worked placements. It
# includes from tools/ for the layout's widths, tools/tuner_layout.hpp.
add_doctest_target(test_eval_model)
target_include_directories(test_eval_model PRIVATE ../tools)

# S124's phase 2a: tools/feature_audit's design, tools/audit_design.hpp, held
# to the trace's smooth score at the shipped weights, where S122's curve is
# linearised at each side's own x, and to the shared form at the curve's seed.
# The positions only, no corpus, so it is a fast test like the rest.
add_trace_doctest_target(test_audit_design)
target_include_directories(test_audit_design PRIVATE ../tools)

# S041: the tuner's --only groups have to partition its parameter vector, and
# free_mask() has swallowed the term appended after it four times with nothing
# in tests/ linking tuner.cpp at all. Needs no dataset, so it is a fast test
# like the rest.
add_doctest_target(test_tuner_groups)
target_include_directories(test_tuner_groups PRIVATE ../tools)

# S066: the tuner held out rows and datagen writes a game's rows contiguously,
# so 99.5 % of games had rows on both sides of the validation split. The split
# is cut between games now, and this is what holds it there. Its corpus is a
# fixture it writes into the temp directory and removes again, so it is a fast
# test like the rest.
add_doctest_target(test_tuner_split)
target_include_directories(test_tuner_split PRIVATE ../tools)

# S082: the corpus row names the leaf quiescence resolves a position to, walked
# by src/leaf_walk.cpp, which datagen calls and no engine binary links. Holds
# the leaf quiet by construction -- every recorded position read back from its
# FEN alone is one quiescence stands pat at -- and a walk its ply bound stops
# refused as truncated rather than recorded, over the JSON suites' positions.
# tools/mutants/S082_leaf_walk.py lists the mutants it kills. No dataset, so it
# is a fast test like the rest. Not in the `debug` label: 297 s in Debug under
# load (S362), half the Debug limit, so out on cost (DEC-416 (c)).
add_doctest_target(test_leaf_walk)

# S331: what ends a datagen self-play game, tools/datagen_rules.hpp's
# terminal_result(), which tools/datagen.cpp plays every game by: a draw on the
# third occurrence of a position, never on the second; and since S352 the order
# its rules are read in, the laws', one case a kind; and play_game(), the game
# loop, on scripted moves with no search, at most four a game, so it is a fast
# test like the rest.
add_doctest_target(test_datagen)
target_include_directories(test_datagen PRIVATE ../tools)
set_property(TEST test_datagen APPEND PROPERTY LABELS debug)

# S352: a mate whose move takes the halfmove clock to 100 ends the datagen game
# as a win, as the search has played it since S162, and not as the draw
# terminal_result() scored while it read the fifty-move clock first.
# 2026-12-01_adversarial-F06 wrote this file and observed it red at d10092f,
# and left it out of this file for the fix to register. No game is played, so
# it is a fast test like the rest.
add_doctest_target(test_audit_datagen_mate_on_hundredth)
target_include_directories(test_audit_datagen_mate_on_hundredth PRIVATE ../tools)
set_property(TEST test_audit_datagen_mate_on_hundredth
             APPEND PROPERTY LABELS debug)

# S082: tools/corpus_split.py, which builds the fixed validation set every later
# fit and screen reads (DEC-259) and samples the corpora fitted against it. No
# game on both sides, no position on both sides, nothing lost, seeded, and a
# pool too small refused. Synthetic pools in a temp dir, stdlib only, under a
# second.
add_test(NAME test_corpus_split
         COMMAND python3 -B ${CMAKE_CURRENT_SOURCE_DIR}/test_corpus_split.py)
set_tests_properties(test_corpus_split PROPERTIES LABELS "fast" TIMEOUT 60)

# S082: datagen exits non-zero when its files fall short of what it counted --
# a failed write or flush (/dev/full), or fewer games than booked (every
# opening discarded) -- and 0 on a run that wrote what it counted. Three runs
# of one game at a few hundred nodes, about a second.
add_test(NAME test_datagen_exit
         COMMAND bash ${CMAKE_CURRENT_SOURCE_DIR}/test_datagen_exit.sh
                      $<TARGET_FILE:datagen>)
set_tests_properties(test_datagen_exit PROPERTIES LABELS "fast" TIMEOUT 60)
set_property(TEST test_datagen_exit APPEND PROPERTY LABELS debug)

# S124: tools/tuner boxes every endgame scale factor to [0, F] after each step
# and its ties. A 48-row fit whose step drives one cell to 0 and one to F, read
# from the emitted header and vector (test_tuner_box.sh says what and why).
add_test(NAME test_tuner_box
         COMMAND bash ${CMAKE_CURRENT_SOURCE_DIR}/test_tuner_box.sh
                      $<TARGET_FILE:tuner>)
set_tests_properties(test_tuner_box PROPERTIES LABELS "fast" TIMEOUT 60)

# S365, 2026-12-01_tools_methods-F09: the tuner reads every number whole and in
# its range or refuses it by name, before any file is opened. The audit's four
# cases and one row per rule and option on an eight-row corpus, each run
# stopped at its first report; the second argument names the build, whose
# `--margin` rows differ.
add_test(NAME test_audit_tuner_options
         COMMAND bash ${CMAKE_CURRENT_SOURCE_DIR}/test_audit_tuner_options.sh
                      $<TARGET_FILE:tuner>
                      $<IF:$<BOOL:${CHESSO_TUNE}>,tune,default>)
set_tests_properties(test_audit_tuner_options PROPERTIES LABELS "fast"
                     TIMEOUT ${CHESSO_TEST_TIMEOUT})

# S395: datagen, feature_audit and margin_census read every number whole and
# in its range or refuse it by name, with S365's parser. One row per rule and
# option, each run at a missing output or corpus, so no row plays a game or
# loads a corpus. S468 added six more tools, a row per numeric option.
add_test(NAME test_corpus_tool_options
         COMMAND bash ${CMAKE_CURRENT_SOURCE_DIR}/test_corpus_tool_options.sh
                      $<TARGET_FILE:datagen> $<TARGET_FILE:feature_audit>
                      $<TARGET_FILE:margin_census> $<TARGET_FILE:truncation_scan>
                      $<TARGET_FILE:eval_spread> $<TARGET_FILE:magic_gen>
                      $<TARGET_FILE:make_book> $<TARGET_FILE:mate_trace>
                      $<TARGET_FILE:node_share_census>)
set_tests_properties(test_corpus_tool_options PROPERTIES LABELS "fast"
                     TIMEOUT ${CHESSO_TEST_TIMEOUT})

# S465: margin_census reads a row's game id whole or refuses the corpus with
# the line named, as tools/tuner_split.hpp reads it. Three corpora of two
# rows, each loaded in well under a second.
add_test(NAME test_margin_census_game_id
         COMMAND bash ${CMAKE_CURRENT_SOURCE_DIR}/test_margin_census_game_id.sh
                      $<TARGET_FILE:margin_census>)
set_tests_properties(test_margin_census_game_id PROPERTIES LABELS "fast"
                     TIMEOUT ${CHESSO_TEST_TIMEOUT})

# S331: datagen plays on past the second occurrence of a position, and its
# closing `repetition:` line and `--games-out` file are the games and rows it
# actually wrote -- the counts the rule before S331 is read by. Six games at
# 1000 nodes a move, under a second.
add_test(NAME test_datagen_repetition
         COMMAND bash ${CMAKE_CURRENT_SOURCE_DIR}/test_datagen_repetition.sh
                      $<TARGET_FILE:datagen>)
set_tests_properties(test_datagen_repetition PROPERTIES LABELS "fast" TIMEOUT 60)
set_property(TEST test_datagen_repetition APPEND PROPERTY LABELS debug)

# S331: adocs/data/S331_measure.sh, the measurement's wrapper, over a stub
# datagen: its arguments reach datagen intact, a finished run is read again and
# not replayed, an unfinished one and an overlapping seed range are refused, and
# an edit to the script mid-run does not reach the run -- the failure of the
# measurement's first run. A few seconds, no game played.
add_test(NAME test_s331_measure
         COMMAND bash ${CMAKE_CURRENT_SOURCE_DIR}/test_s331_measure.sh
                      ${CMAKE_SOURCE_DIR})
set_tests_properties(test_s331_measure PROPERTIES LABELS "fast" TIMEOUT 60)

# S100: the fit's two unchecked halves -- that the columns load() packs are the
# columns evaluate_position() reads, and that gradient() is the derivative of
# the error it descends. Nothing in tests/ could name either until S100 moved
# dataset_t, load(), evaluate_position(), error_range() and gradient() out of
# tools/tuner.cpp's anonymous namespace into tools/tuner_model.hpp. Its corpus
# is a fixture it writes into the temp directory from the same curated FEN list
# test_eval_model runs over, so it is a fast test like the rest.
#
# Since S262 its model is the engine's trace (tools/tuner_trace.hpp), so it
# links the trace build, as does test_eval_trace below.
#
# The planted recoveries are nearly all of this binary's time and every family
# adds to them, so each family is a case of its own and an entry of its own. A
# later family's epochs then count on its own clock and not on another's. In a
# serial run, which is how the gate runs, that is the whole of it. Under -j the
# entries still share the machine and can slow each other: threats reads 11.2 s
# serial and 18.8 s at -j12 (S309). A new family is a TEST_CASE named "a planted
# vector comes back: <word>" and the word here.
#
# The main entry's exclusions come from the same list as the filters, so a case
# runs in exactly one entry. A case with no word runs in the main entry, which
# costs time and never coverage. A word with no case selects nothing and doctest
# exits 0 for that, which is what the regex is for: it adds to the exit code,
# where PASS_REGULAR_EXPRESSION would replace it.
#
# PROCESSORS is the threads these cases really run, and ctest counts an entry as
# one slot unless told. fit() in test_tuner_gradient.cpp passes a literal 4 to
# tuner_trace::gradient(), which spawns them every epoch; change the two
# together. The main entry runs them too, in "at any thread count", "stuck at
# zero" and "adagrad". Undeclared, -j12 ran the machine oversubscribed and
# threats read 29.4 s against 18.8 s declared (S309). It changes nothing without
# -j.
set(CHESSO_PLANT_FAMILIES base pawns threats king_safety endgame)
# S122's curve recovers from its seed only past 28000 and 76000 epochs on these
# rows (test_tuner_gradient.cpp says what was measured), so it cannot meet
# S309's 30 s at -j12 and runs under the `slow` label, an entry of its own, out
# of the main entry like the fast families.
set(CHESSO_SLOW_PLANT_FAMILIES king_curve)
set(chesso_plant_cases "")
foreach(family IN LISTS CHESSO_PLANT_FAMILIES CHESSO_SLOW_PLANT_FAMILIES)
     list(APPEND chesso_plant_cases "a planted vector comes back: ${family}")
endforeach()
list(JOIN chesso_plant_cases "," chesso_plant_exclusions)

set(CHESSO_FIT_THREADS 4)

add_trace_doctest_target(test_tuner_gradient
                         "--test-case-exclude=${chesso_plant_exclusions}")
target_include_directories(test_tuner_gradient PRIVATE ../tools)

# The JSON suites come from the source tree, so the binary reads the same tally
# from any directory. The main entry runs from the repository root and the plant
# entries from the binary's own directory, so the suite keeps both true.
set_tests_properties(test_tuner_gradient PROPERTIES
                     PROCESSORS ${CHESSO_FIT_THREADS}
                     WORKING_DIRECTORY ${CMAKE_SOURCE_DIR})

# The main entry alone, not the plants: S407 read it red in GCC Debug on a
# tree the gated Release build read green (DEC-406).
set_property(TEST test_tuner_gradient APPEND PROPERTY LABELS debug)

foreach(family IN LISTS CHESSO_PLANT_FAMILIES)
     add_test(NAME test_tuner_gradient_plants_${family}
              COMMAND test_tuner_gradient
                      "--test-case=a planted vector comes back: ${family}")
     set_tests_properties(test_tuner_gradient_plants_${family} PROPERTIES
                          LABELS "fast"
                          TIMEOUT ${CHESSO_TEST_TIMEOUT}
                          PROCESSORS ${CHESSO_FIT_THREADS}
                          FAIL_REGULAR_EXPRESSION "test cases: +0 [|]")
endforeach()

# The threats plant's clock, the coordinator's ruling at S126's landing
# (DEC-393 (3)): since S126's refit its threat_king plant runs 96000 epochs,
# the smallest measured green (test_tuner_gradient.cpp says why), and the case
# stays under `fast` with this entry's timeout raised to 240 s where the
# build's is shorter. Measured standalone in Release while S126's landing was
# prepared, on the 132-row fixture: 66.2 s with the machine loaded (load average 5.9 to 9.9,
# another session's six engines beside it), 63 s before the landing
# (adocs/data/S126_goldens.txt sections 12 and 14); on the 134-row fixture
# at the landing, 2026-12-11, 39.5 s in Release and 39.8 s in the tune build
# inside the TESTS command, the machine alone (section 15). Raised and never
# lowered: a build whose own timeout is longer, Debug's and the sanitizer's
# 600 s, keeps it (gate_extra's sanitizer stage read 381 s while the landing
# was prepared, 268.8 s at the landing).
if(CHESSO_TEST_TIMEOUT LESS 240)
     set_tests_properties(test_tuner_gradient_plants_threats PROPERTIES
                          TIMEOUT 240)
endif()

# Measured under the corpus's load at phase 1: the two curve plants' 112000
# epochs in 265 s in Release, so an hour's clock covers Debug's budget too.
foreach(family IN LISTS CHESSO_SLOW_PLANT_FAMILIES)
     add_test(NAME test_tuner_gradient_plants_${family}
              COMMAND test_tuner_gradient
                      "--test-case=a planted vector comes back: ${family}")
     set_tests_properties(test_tuner_gradient_plants_${family} PROPERTIES
                          LABELS "slow"
                          TIMEOUT 3600
                          PROCESSORS ${CHESSO_FIT_THREADS}
                          FAIL_REGULAR_EXPRESSION "test cases: +0 [|]")
endforeach()

# S262: the trace build's contract. The trace, scored the engine's way, is
# evaluate() exactly on every position here -- the curated list both ways
# round and the 2696 positions of the JSON suites, the clamp binding on 492 of
# them at S321 on `d0220d1`, 246 each way, where no curated row does (478 of
# the 2764 positions the list held at `f57b92f` bound it) -- and every
# coefficient is the count its index names, against counts the trace did not
# take. Since S276 it also holds the four positions pinned for the truncation
# bound, moved from test_eval_model with the mirror. No dataset, so it is a
# fast test like the rest.
add_trace_doctest_target(test_eval_trace)
target_include_directories(test_eval_trace PRIVATE ../tools)

# S278: no object reaches eval_trace::sink through a TLS wrapper, the path that
# made the sanitizer build stop on a false "store to null pointer". The doctest
# case for it in test_eval_trace bites only under the sanitizer and only where
# GCC's register choice exposes it; this reads the symbols, so it holds in every
# build. Reads every object under the build directory: seconds, nothing built.
add_test(NAME test_trace_sink_tls
         COMMAND bash ${CMAKE_CURRENT_SOURCE_DIR}/test_trace_sink_tls.sh
                      ${CMAKE_BINARY_DIR})
set_tests_properties(test_trace_sink_tls PROPERTIES LABELS "fast" TIMEOUT 60)

# S075: the label the tuner fits against is now a blend of the game result and
# datagen's score column, and `--lambda 0` has to be the pre-S075 fit bit for
# bit. Needs no dataset -- it is arithmetic and one parser -- so it is a fast
# test like the rest.
add_doctest_target(test_tuner_target)
target_include_directories(test_tuner_target PRIVATE ../tools)

# S077: the SHA-256 an emitted weight table names its corpus by. Written from
# FIPS 180-4 rather than taken from a library so the value is checkable by
# `sha256sum`, which is only worth anything if the implementation is right.
# Needs no dataset -- it writes its own fixtures into the temp directory -- so
# it is a fast test like the rest.
add_doctest_target(test_corpus_hash)
target_include_directories(test_corpus_hash PRIVATE ../tools)

# S076: the corpus dedupe pass. Its fixture is a handful of FENs in memory and
# the key comes from the engine it already links, so it is a fast test like the
# rest.
add_doctest_target(test_corpus_dedupe)
target_include_directories(test_corpus_dedupe PRIVATE ../tools)

# S288, 2026-09-10_adversarial-F25: tools/eval_spread's candidate margins left
# out the 184 that shipped, so the tool judging the margin never reported it.
# The list is tools/eval_spread_margins.hpp, read from search_params.hpp; this
# holds the shipped value first in both builds, and in the tune build that it
# follows the parameter when set. No dataset, so it is a fast test like the
# rest.
add_doctest_target(test_eval_spread)
target_include_directories(test_eval_spread PRIVATE ../tools)

# S161: the FEN load boundary. 2026-08-22_adversarial-F01 -- load_FEN()
# validated syntax and not semantics, so castling rights with no king or rook on
# their squares, and en-passant squares with no victim, were accepted; the moves
# they licensed xor pieces onto empty squares and corrupt the board silently in
# Release. Perft (INV-1) cannot see it because every perft FEN is semantically
# valid. The test file was written by the audit before the fix and observed red.
# No dataset and no search -- it loads FENs and counts flags -- so it is a fast
# test like the rest.
add_doctest_target(test_audit_fen_semantics)
set_property(TEST test_audit_fen_semantics APPEND PROPERTY LABELS debug)

# S042: the en-passant square is kept only when a pawn of the side to move can
# capture it. 2026-09-11_adversarial (DEC-187) -- make_move_impl keyed the
# square unconditionally on every double push, so a position that recurs by
# the rules of chess hashed differently depending on how it was reached, and
# classify_repetition()'s key compare never saw the recurrence. No dataset and
# no deep search -- one fixed-depth search over a handful of plies and a
# handful of load_FEN/make_move calls -- so it is a fast test like the rest.
add_doctest_target(test_en_passant_key)
set_property(TEST test_en_passant_key APPEND PROPERTY LABELS debug)

# S175: the Polyglot key on an edge-file en-passant square.
# 2026-09-03_adversarial-F01 -- get_key() looked for the capturing pawn with
# +7/+9 (-9/-7) index offsets, which wrap round the board edge for an en-passant
# square on the a- or h-file, so a same-side pawn on the wrapped square switched
# the en-passant component on against the format. Seven of the shipped book's
# 172232 entries carried such a key and no other Polyglot reader could find
# them. The expected keys are python-chess's, an independent implementation of
# the same specification; the file was written by the audit before the fix and
# observed red, 7 of 10. No dataset and no search, so it is a fast test like the
# rest.
add_doctest_target(test_audit_polyglot_key)

# S348: the SAN parser returns the one generated move a token names, or 0.
# 2026-12-01_adversarial-F01 and -F03 wrote this file at d10092f and observed it
# red -- `O-O` came back as castling where castling was not legal, and `Qh4e1`
# as another queen's move -- and left it out of this file for the fix to
# register. S348 added a grammar table, a round trip over python-chess's SAN for
# every legal move of seventeen positions and one over the engine's own, both
# tables under tests/assets/. No dataset and no search, so it is a fast test
# like the rest.
add_doctest_target(test_audit_san_parser)

# S210: `go infinite` answers `stop` and nothing else.
# 2026-09-04_adversarial-F01 wrote this file and observed it red at 36b9f36 --
# a root whose tree collapses (insufficient material, a stalemate, a checkmate)
# reaches MAX_DEPTH in under a millisecond, so the depth loop ended and
# `bestmove` was printed unasked -- and left it out of this file deliberately,
# for the fix to register. 2026-09-10_adversarial-F19 is the same defect
# reached through a limit on the line instead of through the position, and
# DEC-197 widened it to `nodes` as well as `depth`; both live here now. No
# dataset, three short searches and three held-open ones, so it is a fast test
# like the rest.
add_doctest_target(test_audit_go_infinite)
set_property(TEST test_audit_go_infinite APPEND PROPERTY LABELS debug)

# S351: a `position` whose base token the engine does not know changes nothing.
# 2026-12-01_adversarial-F05 wrote this file at d10092f and observed it red --
# `position startpoz moves e7e5` after 1. e4 dropped the token and played e7e5
# on the board the engine was already on -- and left it out of this file for
# the fix to register. No dataset, and its three searches are a `go depth 1`
# and two `go infinite` stopped at once, so it is a fast test like the rest.
add_doctest_target(test_audit_position_unknown_base)

# S354: a tab, or any run of white space, separates two tokens as a space does.
# 2026-12-01_adversarial-F08 wrote this file at d10092f and observed it red --
# `position<TAB>startpos` was one token, named no command and was dropped --
# and left it out of this file for the fix to register. No dataset; its
# searches are shallow (`go depth 1`, `go nodes 2000`, `go depth 6`, `test 1`,
# `bench 1`) and `go infinite` stopped at once, a few per form, and one stop
# waits out a 3 s rescue by design, so it is a fast test like the rest.
add_doctest_target(test_audit_tab_separator)

# S353: a FEN's numeric fields are read whole or refused.
# 2026-12-01_adversarial-F07 -- load_FEN() stored the fullmove number through a
# cast into its 16-bit field, so 70000 loaded as 4464 without a word. S353 wrote
# this file before the fix and observed it red at 59377168: the audit's case and
# a table over every numeric field, each row through load_FEN() and `position
# fen`. S460 added the fullmove number at 65535: a Black move in a `moves` list
# refused rather than wrapped to 0, written before its fix and observed red at
# e6038d4a on 2026-12-17: 2 of 8 cases, 8 assertions. No dataset; two `go depth
# 6` from the position after 1. e4, so it is a fast test like the rest.
add_doctest_target(test_audit_fen_numeric_fields)

# S190: INV-2 and INV-4 in the Release gate. Both gated builds are Release, so
# the assert(squares_match_bitboards) / assert(eval_accumulators_match) pairs in
# src/bitboard.cpp are dead in the only builds the gate runs, and neither
# invariant had any enforcement `ctest -L fast` could reach
# (2026-09-04_test_review-F01). This walks the corpus at depth 2 and the hash
# oracle's five positions at their own depths, 2.1 M make_move calls, and runs
# both from-scratch rebuilds after every make and unmake.
#
# Its own binary rather than a case in test_engine, for the reason stated at
# test_mate_breadth below: a cost this size is reported rather than absorbed.
# Measured on the machine .moltke.local.md describes, 2026-09-09: 1.816 s
# +/- 0.018 s over ten hyperfine runs in Release and 12.7 s in Debug, so the
# shared 60 s / 600 s timeouts of add_doctest_target hold both with room and
# it needs no timeout of its own.
add_doctest_target(test_invariants)
set_property(TEST test_invariants APPEND PROPERTY LABELS debug)

# S073: the tunable search parameters. Compiled in both configurations and the
# same file in both -- the release build and the tune build each hold their live
# values against the one table that is outside every #ifdef, which is how two
# builds are compared member by member from inside one binary.
add_doctest_target(test_search_params)

# S320: the binaries that read tests/assets/ -- the JSON suites and the perft
# assets through test_helpers.hpp's load_json, and test_chesso through its own
# loader -- read them out of the source tree, so each reads the same tally from
# the repository root, from build/tests and from anywhere else. Their entries
# run from the root, as test_tuner_gradient's main entry does, because
# build/tests held a copy of the assets until S324 that a relative read passed
# on: from the root each of these read 1 to 20 cases red until this. The
# definition that makes them read the source tree, CHESSO_SOURCE_DIR, comes from
# add_doctest_target_linking since S322, as for every doctest binary.
foreach(name IN ITEMS test_chesso test_movegen test_evaluation test_eval_model
                      test_leaf_walk test_eval_trace test_invariants)
     set_tests_properties(${name} PROPERTIES
                          WORKING_DIRECTORY ${CMAKE_SOURCE_DIR})
endforeach()

# The surface guard reads MANUAL.md out of the source tree.
add_doctest_target(test_uci_surface)
set_property(TEST test_uci_surface APPEND PROPERTY LABELS debug)

# S393: a `setoption name Hash` the machine cannot allocate in full says so on
# stdout. The linker makes the failure: --wrap sends the engine's mmap() and
# calloc() to the test's own two, which refuse a request over a size the case
# sets and pass every other to the real one, so the engine runs its shipped
# code. Apple's linker has no --wrap, so off Linux the entry prints why and
# exits 77, which ctest lists as skipped rather than passed. Four cases, the
# largest table 256 MB mapped and never touched, one `go depth 3` and one
# `go infinite` stopped at once, so it is a fast test like the rest.
if(CMAKE_SYSTEM_NAME STREQUAL "Linux")
     add_doctest_target(test_hash_allocation)
     target_link_options(test_hash_allocation PRIVATE
                         -Wl,--wrap=mmap -Wl,--wrap=calloc)
else()
     add_test(NAME test_hash_allocation
              COMMAND sh -c "echo 'test_hash_allocation: not built, this linker has no --wrap (S393, Linux only)' && exit 77")
     set_tests_properties(test_hash_allocation PROPERTIES LABELS "fast"
                          TIMEOUT 60 SKIP_RETURN_CODE 77)
endif()

# S156: the mined breadth set, scored as a count with a floor. It reads
# adocs/data/S145_mined_set.tsv out of the source tree.
#
# Its own binary and not another case inside test_engine, for one measured
# reason: 318 positions at depth 10 cost 18.28 s in Release on the machine
# .moltke.local.md describes, against 28.50 s for the whole fast label before
# it. Folded into test_engine that would take its line from 3.19 s to 21.5 s
# with nothing in the ctest output to say where the time went. A cost this size
# is reported rather than absorbed.
#
# The timeout is its own for the same reason, and the Debug figure is why it
# has to be: the same binary is 697 s in Debug, 38 times the Release one, so
# the shared 60 s of add_doctest_target would report a failure that is the
# clock. 1500 s is a little over twice the measured Debug run, which is the
# rule the timeout block at the top of this file states, and 120 s is over six
# times the Release one.
add_doctest_target(test_mate_breadth)

if(CMAKE_BUILD_TYPE STREQUAL "Release" OR CMAKE_BUILD_TYPE STREQUAL "MinSizeRel")
     set(CHESSO_MATE_BREADTH_TIMEOUT 120)
else()
     set(CHESSO_MATE_BREADTH_TIMEOUT 1500)
endif()
set_tests_properties(test_mate_breadth
     PROPERTIES LABELS "fast" TIMEOUT ${CHESSO_MATE_BREADTH_TIMEOUT})

# S147: every info line claiming a mate carries a line that reaches it. Reads
# both S145 sets out of the source tree.
#
# Its own binary for the same reason and at a fraction of the cost: 400
# positions at depth 8, which is enough for both sets to report mates and does
# not buy mate finding this file asserts nothing about. The Debug ratio
# test_mate_breadth measured (38x) is what sets the second timeout; neither is
# tight.
add_doctest_target(test_mate_pv)

if(CMAKE_BUILD_TYPE STREQUAL "Release" OR CMAKE_BUILD_TYPE STREQUAL "MinSizeRel")
     set(CHESSO_MATE_PV_TIMEOUT 120)
else()
     set(CHESSO_MATE_PV_TIMEOUT 1500)
endif()
set_tests_properties(test_mate_pv
     PROPERTIES LABELS "fast" TIMEOUT ${CHESSO_MATE_PV_TIMEOUT})

# S170: a mate score a search inherited -- from an entry an earlier move's
# search wrote, or from a proof this search then overwrote -- still carries a
# line that reaches it. Reads adocs/data/S170_cases.tsv out of the source tree.
#
# Its own binary because it is the only test here that replays whole games
# through one process without a `ucinewgame` between the plies, which is the
# only shape that reproduces the defect at all: test_mate_pv gives every case
# a cold table and cannot see it. 146 searches over four games at their own
# node budgets, 6.3 s in Release when the cases were chosen. The Debug ratio
# test_mate_breadth measured (38x) is what sets the second timeout; neither is
# tight.
add_doctest_target(test_mate_carry)

if(CMAKE_BUILD_TYPE STREQUAL "Release" OR CMAKE_BUILD_TYPE STREQUAL "MinSizeRel")
     set(CHESSO_MATE_CARRY_TIMEOUT 120)
else()
     set(CHESSO_MATE_CARRY_TIMEOUT 1500)
endif()
set_tests_properties(test_mate_carry
     PROPERTIES LABELS "fast" TIMEOUT ${CHESSO_MATE_CARRY_TIMEOUT})

# S369: the engine mates a bare king from two won starts, playing both sides
# at 100000 nodes a move with no adjudication, the game ended by datagen's own
# terminal_result(). Its own binary because it plays whole games through one
# UCI layer, whose table and options no other case may have touched.
add_doctest_target(test_conversion)
target_include_directories(test_conversion PRIVATE ../tools)

# The SPRT harness is a shell script, and until S035 nothing in tests/
# exercised any shell script at all -- which is how a rename could break the
# only tool that can decide a change (INV-6) and stay broken across a commit.
# The smoke run plays no games: fastchess is a stub on PATH and the whole run
# happens in a throwaway git repository.
#
# S440: four entries, one a part, as S415 split the gate test, because the
# whole file took 85 to 89 s on the MacBook against its 60 (S403's R4, 88
# sandbox commits signed there). `refs` runs cases 1 to 11, 44 and 47,
# `builds` 12 to 21, 45, 46 and 48, `sides` 22 to 31, 42 and 43, `bounds` 32
# to 41; a guard in every part fails when a case is in no part or two, or a
# part is not registered here once. Under
# ctest on the MacBook, signing on, 2026-12-11: `refs` 18.2 and 21.1 s
# (build, build-tune), `builds` 23.7 and 23.2, `sides` 28.1 and 25.9,
# `bounds` 21.1 and 22.4.
add_test(NAME test_fastchess_script
         COMMAND bash ${CMAKE_CURRENT_SOURCE_DIR}/test_fastchess_script.sh
                      ${CMAKE_SOURCE_DIR}/fastchess.sh refs)
set_tests_properties(test_fastchess_script PROPERTIES LABELS "fast" TIMEOUT 60)
add_test(NAME test_fastchess_builds
         COMMAND bash ${CMAKE_CURRENT_SOURCE_DIR}/test_fastchess_script.sh
                      ${CMAKE_SOURCE_DIR}/fastchess.sh builds)
set_tests_properties(test_fastchess_builds PROPERTIES LABELS "fast" TIMEOUT 60)
add_test(NAME test_fastchess_sides
         COMMAND bash ${CMAKE_CURRENT_SOURCE_DIR}/test_fastchess_script.sh
                      ${CMAKE_SOURCE_DIR}/fastchess.sh sides)
set_tests_properties(test_fastchess_sides PROPERTIES LABELS "fast" TIMEOUT 60)
add_test(NAME test_fastchess_bounds
         COMMAND bash ${CMAKE_CURRENT_SOURCE_DIR}/test_fastchess_script.sh
                      ${CMAKE_SOURCE_DIR}/fastchess.sh bounds)
set_tests_properties(test_fastchess_bounds PROPERTIES LABELS "fast" TIMEOUT 60)

# 2026-12-01_tools_methods wrote this file and observed its cases 1, 2 and 4
# red at e6037c2 -- HEAD played HEAD as an SPRT beside an untracked note or an
# edited document (F01), and a Debug build/ played a Release reference with no
# word of it (F02) -- and left it out of this file for the fix to register.
# S361 registers it as the audit wrote it. Its own sandbox, nothing built.
add_test(NAME test_audit_fastchess_candidate
         COMMAND bash ${CMAKE_CURRENT_SOURCE_DIR}/test_audit_fastchess_candidate.sh
                      ${CMAKE_SOURCE_DIR}/fastchess.sh)
set_tests_properties(test_audit_fastchess_candidate PROPERTIES LABELS "fast" TIMEOUT 60)

# The format check is one of the three commands in .moltke.json's
# step-completion gate, and until S054 it selected tracked files only -- so a
# step that added a source file was checked on everything except the files it
# had just added. Same shape as the fastchess smoke run: no games, no builds,
# and every fixture inside a throwaway git repository.
add_test(NAME test_clang_format_script
         COMMAND bash ${CMAKE_CURRENT_SOURCE_DIR}/test_clang_format_script.sh
                      ${CMAKE_SOURCE_DIR}/clang-format.sh)
set_tests_properties(test_clang_format_script PROPERTIES LABELS "fast" TIMEOUT 60)

# S174: the two tools that sit on algebraic_to_move(), run on fixture PGNs.
# 2026-09-03_adversarial-F02 -- the parser's failure paths were `assert(false)`
# with no return, so in Release an unparseable SAN token became a fabricated
# move that make_move() applied, and make_book wrote a loadable book from a
# rewritten board while pgn_to_positions -- the DEC-023 board tool -- printed
# positions that never occurred, both with exit 0. Nothing in tests/ ran either
# tool. Same shape as the script tests above: fixtures in a throwaway directory,
# no engine searched. The binaries come from tools/, hence the target files.
add_test(NAME test_make_book_tools
         COMMAND bash ${CMAKE_CURRENT_SOURCE_DIR}/test_make_book_tools.sh
                      $<TARGET_FILE:make_book> $<TARGET_FILE:pgn_to_positions>)
set_tests_properties(test_make_book_tools PROPERTIES LABELS "fast" TIMEOUT 60)

# S177: rating.sh's terminal marker, and the GNU tools both it and
# build_release.sh assumed. 2026-09-03_adversarial-F03 -- on a machine without
# coreutils `./rating.sh --bracket` died at `$(nproc)` with exit 127 before the
# RATING-RUN-* trap was armed, so a detached run would have left its watcher
# spinning (the class S167 fixed for fastchess.sh). Same shape as the fastchess
# smoke run: no game, a throwaway directory, and a PATH holding only the
# utilities the test links in, so the result does not depend on the machine.
add_test(NAME test_rating_script
         COMMAND bash ${CMAKE_CURRENT_SOURCE_DIR}/test_rating_script.sh
                      ${CMAKE_SOURCE_DIR}/rating.sh ${CMAKE_SOURCE_DIR}/build_release.sh)
set_tests_properties(test_rating_script PROPERTIES LABELS "fast" TIMEOUT 60)

# S189: the commit gate. Nine cases over the one thing gate.sh decides -- is a
# signature owed, is the one in the message the one the binary prints -- in a
# throwaway git repository whose PATH holds stubs for cmake, ctest and
# clang-format.sh. git is real, because the touched-paths and message reading
# is the half of the logic a stub would hide. No suite runs and no game is
# played, so it costs nothing and does not depend on the machine. Since S362
# the stubs record every call and can each be turned red, so the test fails on
# a gate that stops running the suite (2026-12-01_tools_methods-F03), and the
# cases cover what the gate reads of the two caches (F10), a file that enters
# by rename (F07) and every number of DEC-220's block (F08). Since S350 a binary
# that benches what the checkout holds covers the tree a ref is judged on, a
# cached --build-parent binary and a block's log by ref
# (2026-12-01_adversarial-F04). Cases 1 to 43 were the `base` part until
# S415; S359's cases 44 to 56 are the `standing` entries', and S400's 57 on
# the ones after. Since S415 this entry runs cases 1 to 8, 10 to 17, 21 to 28
# and 9: the signature, the block's six lines, the working-tree candidate and
# the suite itself, 28 reading the second repository 10 makes.
add_test(NAME test_gate_script
         COMMAND bash ${CMAKE_CURRENT_SOURCE_DIR}/test_gate_script.sh
                      ${CMAKE_SOURCE_DIR}/tools/gate.sh base)
set_tests_properties(test_gate_script PROPERTIES LABELS "fast" TIMEOUT 60)

# S415: the rest of cases 1 to 43, three entries, because the one `base` part
# timed out at nice 10 beside 12 busy loops at nice 0 (S408 read 102.5 to
# 106.7 s of its 60 there by hand). `sizes` runs 18 to 20, 29, 36 and 37, the
# size line and the entries it must read right; `numbers` 30 to 35, every
# number of the block against its log, one chain on case 31's saved lines;
# `refs` 38 to 43, the tree a ref is judged on and the cached parent, in their
# own repository. Split, by hand under that load, three runs each (S415):
# `base` 28.9 to 29.8 s, `sizes` 20.9 to 22.4, `numbers` 32.9 to 33.6, `refs`
# 21.7 to 22.2.
add_test(NAME test_gate_sizes
         COMMAND bash ${CMAKE_CURRENT_SOURCE_DIR}/test_gate_script.sh
                      ${CMAKE_SOURCE_DIR}/tools/gate.sh sizes)
set_tests_properties(test_gate_sizes PROPERTIES LABELS "fast" TIMEOUT 60)
add_test(NAME test_gate_numbers
         COMMAND bash ${CMAKE_CURRENT_SOURCE_DIR}/test_gate_script.sh
                      ${CMAKE_SOURCE_DIR}/tools/gate.sh numbers)
set_tests_properties(test_gate_numbers PROPERTIES LABELS "fast" TIMEOUT 60)
add_test(NAME test_gate_refs
         COMMAND bash ${CMAKE_CURRENT_SOURCE_DIR}/test_gate_script.sh
                      ${CMAKE_SOURCE_DIR}/tools/gate.sh refs)
set_tests_properties(test_gate_refs PROPERTIES LABELS "fast" TIMEOUT 60)

# S359, DEC-136: the same file's `standing` part, cases 44 to 56 -- plan.md's
# standing, cost and ledger held to the ledger at the parent, the ledger the
# commit itself leaves (--pending, or --rev <ref>), and the production
# standing_start held to this repository's history as a golden, which is why
# it needs the git checkout. An entry of its own because the two parts in one
# ran 35 to 38 s of the 60 s limit near idle before the cases after S359's fast
# check were added, and neither limit is raised. Since S415 this entry runs
# 48, 45, 46, 49 and 50, and three more share the sixth sandbox.
add_test(NAME test_gate_standing
         COMMAND bash ${CMAKE_CURRENT_SOURCE_DIR}/test_gate_script.sh
                      ${CMAKE_SOURCE_DIR}/tools/gate.sh standing)
set_tests_properties(test_gate_standing PROPERTIES LABELS "fast" TIMEOUT 60)

# S415: the rest of cases 44 to 56, three entries, because the one `standing`
# part timed out at nice 10 beside 12 busy loops at nice 0 (S408 read 125.5 to
# 130.7 s of its 60 there by hand). Every case after 45 reads the commit V2
# that 45 makes, and 47 and 51 to 56 the commit C1 that 46 makes, so each of
# these entries first makes them by those cases' own commands. `stamps` runs
# 44, a commit a row behind the ledger and each stamp bent; `table` 47, 52, 54
# and 55, the table edited by hand, a verdict naming no step, and by ref with
# HEAD elsewhere; `overrides` 51, 53 and 56, an override row, a garbled
# subject's correction (53 calling a function 51 defines), and the table's
# header line. Split, by hand under that load, three runs each, the file as
# shipped (S415): `standing` 31.7 to 35.2 s, `stamps` 39.0 to 41.4, `table`
# 32.8 to 33.9, `overrides` 34.1 to 36.2.
add_test(NAME test_gate_stamps
         COMMAND bash ${CMAKE_CURRENT_SOURCE_DIR}/test_gate_script.sh
                      ${CMAKE_SOURCE_DIR}/tools/gate.sh stamps)
set_tests_properties(test_gate_stamps PROPERTIES LABELS "fast" TIMEOUT 60)
add_test(NAME test_gate_table
         COMMAND bash ${CMAKE_CURRENT_SOURCE_DIR}/test_gate_script.sh
                      ${CMAKE_SOURCE_DIR}/tools/gate.sh table)
set_tests_properties(test_gate_table PROPERTIES LABELS "fast" TIMEOUT 60)
add_test(NAME test_gate_overrides
         COMMAND bash ${CMAKE_CURRENT_SOURCE_DIR}/test_gate_script.sh
                      ${CMAKE_SOURCE_DIR}/tools/gate.sh overrides)
set_tests_properties(test_gate_overrides PROPERTIES LABELS "fast" TIMEOUT 60)

# S400: the same file's `tree` part, cases 57 to 64 -- an untracked or ignored
# file under src/ and a path an index flag hides, refused in both modes; a
# binary that never answers its bench or a cached parent's `uci`, stopped at
# the gate's deadline with nothing it started left alive; a `Log |` path not
# spelt as git names the file; and the production deadline as a golden. It
# copies this repository's .gitignore, so it reads the source tree. An entry
# of its own because cases 1 to 43 already read 20 to 29 s of their 60 near
# idle, and these wait out three 3 s deadlines. Since S405 cases 60 and 61 are
# the `probe` entry's; since S408 cases 62 and 71 are the next entry's, and
# this one keeps 57 to 59, 63 and 64.
add_test(NAME test_gate_tree
         COMMAND bash ${CMAKE_CURRENT_SOURCE_DIR}/test_gate_script.sh
                      ${CMAKE_SOURCE_DIR}/tools/gate.sh tree)
set_tests_properties(test_gate_tree PROPERTIES LABELS "fast" TIMEOUT 60)

# S408: the same file's `links` part, cases 62 and 71 -- a `Log |` path not
# spelt as git names the file, and one git holds as a symbolic link, 71 on the
# log 62 commits -- in the same sandbox, split from `tree`, which with 71 read
# 34 to 35 s of its 60 at nice 10 beside 12 busy loops at nice 0.
add_test(NAME test_gate_links
         COMMAND bash ${CMAKE_CURRENT_SOURCE_DIR}/test_gate_script.sh
                      ${CMAKE_SOURCE_DIR}/tools/gate.sh links)
set_tests_properties(test_gate_links PROPERTIES LABELS "fast" TIMEOUT 60)

# S405: the same file's `probe` part, cases 60 and 61 -- a binary that never
# answers, its output cut short -- split from `tree`, in the same sandbox and
# their own order, because that part read 45 to 54 s of its 60 at nice 10
# under 12 busy loops at nice 0, and timed out at nice 19; case 60 waits out
# four 3 s deadlines, a 1 s answer and a 4 s suite.
add_test(NAME test_gate_probe
         COMMAND bash ${CMAKE_CURRENT_SOURCE_DIR}/test_gate_script.sh
                      ${CMAKE_SOURCE_DIR}/tools/gate.sh probe)
set_tests_properties(test_gate_probe PROPERTIES LABELS "fast" TIMEOUT 60)

# S405: the same file's `stops` part, cases 72 and 73 -- the gate stopped by
# INT, TERM or HUP mid-suite, ending 128 + n with a marker naming the signal;
# and the probe's clock, counted from each probe's start and not doubled --
# in the same sandbox. An entry of its own so that neither entry above takes
# S405's waits.
add_test(NAME test_gate_stops
         COMMAND bash ${CMAKE_CURRENT_SOURCE_DIR}/test_gate_script.sh
                      ${CMAKE_SOURCE_DIR}/tools/gate.sh stops)
set_tests_properties(test_gate_stops PROPERTIES LABELS "fast" TIMEOUT 60)

# S405: the engine starts no process -- no fork, exec, posix_spawn, popen,
# system, setsid, daemon or clone call in the C and C++ sources git tracks
# under src/, comments and literals blanked first. The gate's probe kills a
# binary's process group and nothing outside it, and S405 recorded that rather
# than handled it on this premise, so a call added under src/ turns this red
# and the decision is revisited. Each name is first shown found when planted
# in a sandbox copy of src/, and each non-call form shown passing. About 1 s,
# stdlib only, nothing built.
add_test(NAME test_src_starts_no_process
         COMMAND python3 -B ${CMAKE_CURRENT_SOURCE_DIR}/test_src_starts_no_process.py
                 ${CMAKE_SOURCE_DIR})
set_tests_properties(test_src_starts_no_process PROPERTIES LABELS "fast" TIMEOUT 60)

# S423: tools/object_identity.py, the proof a comment-only commit of the
# refactor owes (DEC-408), answers "different" to a one-token code change in a
# release branch, in a tune branch and in a header no unit includes, and to a
# unit on one side only, and "identical" to a reworded comment. A fixture of
# four files in a temporary repository, so no case compiles the engine.
add_test(NAME test_object_identity
         COMMAND python3 -B ${CMAKE_CURRENT_SOURCE_DIR}/test_object_identity.py)
set_tests_properties(test_object_identity PROPERTIES LABELS "fast" TIMEOUT 120)

# S404: the same file's cases 65 to 70 -- an untracked file under tests/,
# tools/ or cmake/, inside the doctest submodule, or at the root under a name
# CMake or clang-format looks up there, and a path outside src/ that an index
# flag hides, refused in both modes; what a suite leaves behind,
# __pycache__/*.pyc, passing twice in a row; and this repository's root
# .clang-format-ignore held tracked and free of patterns, the file that keeps
# one above the checkout out of the format check. Each planted file is shown
# read first by the tool that reads it, so they run the C++ compiler's
# preprocessor, python3, cmake, clang-format (18 or later, from
# clang-format.sh's candidates) and this repository's clang-format.sh, which
# needs its pinned major (CLANG_FORMAT_MAJOR), and copy this repository's
# .gitignore. An entry of their own because test_gate_script and
# test_gate_tree already read about 30 and 27 s of their 60 near idle. Since
# S408 five entries, each building the eighth sandbox for itself: the one
# `inputs` part read 59 to 60 s of its 60 at nice 10 beside 12 busy loops at
# nice 0, and 68 to 69 s with S408's case 74; 65 to 67 as one part read 26 to
# 49 s there. `untracked` runs 65, an untracked file under tests/, tools/ or
# cmake/; `strays` 66 and 67, root names and what a suite leaves behind;
# `inputs` 68 and 70, the flags outside src/ and the root's
# .clang-format-ignore, 70 reading the file 68 commits; `doctest` 69, the
# submodule; `adocs` S408's 74, a flag hiding an edit to what the suite reads
# under adocs/.
add_test(NAME test_gate_untracked
         COMMAND bash ${CMAKE_CURRENT_SOURCE_DIR}/test_gate_script.sh
                      ${CMAKE_SOURCE_DIR}/tools/gate.sh untracked)
set_tests_properties(test_gate_untracked PROPERTIES LABELS "fast" TIMEOUT 60)
add_test(NAME test_gate_strays
         COMMAND bash ${CMAKE_CURRENT_SOURCE_DIR}/test_gate_script.sh
                      ${CMAKE_SOURCE_DIR}/tools/gate.sh strays)
set_tests_properties(test_gate_strays PROPERTIES LABELS "fast" TIMEOUT 60)
add_test(NAME test_gate_inputs
         COMMAND bash ${CMAKE_CURRENT_SOURCE_DIR}/test_gate_script.sh
                      ${CMAKE_SOURCE_DIR}/tools/gate.sh inputs)
set_tests_properties(test_gate_inputs PROPERTIES LABELS "fast" TIMEOUT 60)
add_test(NAME test_gate_doctest
         COMMAND bash ${CMAKE_CURRENT_SOURCE_DIR}/test_gate_script.sh
                      ${CMAKE_SOURCE_DIR}/tools/gate.sh doctest)
set_tests_properties(test_gate_doctest PROPERTIES LABELS "fast" TIMEOUT 60)
add_test(NAME test_gate_adocs
         COMMAND bash ${CMAKE_CURRENT_SOURCE_DIR}/test_gate_script.sh
                      ${CMAKE_SOURCE_DIR}/tools/gate.sh adocs)
set_tests_properties(test_gate_adocs PROPERTIES LABELS "fast" TIMEOUT 60)

# S417: case 74's rows by the names this checkout's index holds under adocs/
# in the flag rule's classes, so a class cut down to the files the rows above
# plant is red, and so is a file left unasked under one mode and flag: one row
# for each pair, all the names with the one flag, the eighth sandbox built for
# each: `names` by ref with assume-unchanged, `names2` under --message with
# skip-worktree, `names3` by ref with skip-worktree, `names4` under --message
# with assume-unchanged. A part for each row, one gate run each, because the
# gate reads each flagged file with a git call of its own: four gate runs in
# one part, an earlier form of the test, read 148.4 s at nice 10 beside 12
# busy loops at nice 0 (S417). One row a part, by hand under that load, three
# runs each: `names` 32.3 to 34.3 s, `names2` 24.3 to 33.7, `names3` 30.5 to
# 33.9, `names4` 29.8 to 34.3.
add_test(NAME test_gate_names
         COMMAND bash ${CMAKE_CURRENT_SOURCE_DIR}/test_gate_script.sh
                      ${CMAKE_SOURCE_DIR}/tools/gate.sh names)
set_tests_properties(test_gate_names PROPERTIES LABELS "fast" TIMEOUT 60)
add_test(NAME test_gate_names2
         COMMAND bash ${CMAKE_CURRENT_SOURCE_DIR}/test_gate_script.sh
                      ${CMAKE_SOURCE_DIR}/tools/gate.sh names2)
set_tests_properties(test_gate_names2 PROPERTIES LABELS "fast" TIMEOUT 60)
add_test(NAME test_gate_names3
         COMMAND bash ${CMAKE_CURRENT_SOURCE_DIR}/test_gate_script.sh
                      ${CMAKE_SOURCE_DIR}/tools/gate.sh names3)
set_tests_properties(test_gate_names3 PROPERTIES LABELS "fast" TIMEOUT 60)
add_test(NAME test_gate_names4
         COMMAND bash ${CMAKE_CURRENT_SOURCE_DIR}/test_gate_script.sh
                      ${CMAKE_SOURCE_DIR}/tools/gate.sh names4)
set_tests_properties(test_gate_names4 PROPERTIES LABELS "fast" TIMEOUT 60)

# S362: 2026-12-01_tools_methods wrote this file and observed cases 2 and 4 red
# at bbe2cec -- a file renamed and grown past 20 MB passed --message (F07), and
# a block with its estimate's sign and its verdict turned over passed (F08) --
# with case 1, the suite red in build-tune, red on a gate with the suite
# deleted (F03), and left it out of this file for the fix to register. Same
# sandbox as test_gate_script, so nothing is built and no suite runs.
add_test(NAME test_audit_gate_script
         COMMAND bash ${CMAKE_CURRENT_SOURCE_DIR}/test_audit_gate_script.sh
                      ${CMAKE_SOURCE_DIR}/tools/gate.sh)
set_tests_properties(test_audit_gate_script PROPERTIES LABELS "fast" TIMEOUT 60)

# S197: the second tier of the gate. gate_extra.sh is detached and watched
# (WATCHERS rule, DEC-061), so a run that ends without exactly one
# GATE-EXTRA-DONE or GATE-EXTRA-FAILED line leaves its watcher spinning to the
# ceiling -- the failure S167 removed from fastchess.sh and S177 from rating.sh,
# both found after the fact. Seventeen cases over the marker, the stage order,
# the refusals that come before any stage, the environment the stages run in
# (S225) and the clang stage's choice of compiler and its cache checks (S298),
# in a throwaway directory whose PATH holds stubs for cmake, ctest, python3,
# nproc, ninja and the compilers, and the two engine binaries. Nothing is built
# and no stage does real work, so it costs seconds and does not depend on the
# machine -- which is why the script whose stages take about 22 minutes (1322 s
# on the workstation, S298) has a test in the fast label.
add_test(NAME test_gate_extra_script
         COMMAND bash ${CMAKE_CURRENT_SOURCE_DIR}/test_gate_extra_script.sh
                      ${CMAKE_SOURCE_DIR}/tools/gate_extra.sh)
set_tests_properties(test_gate_extra_script PROPERTIES LABELS "fast" TIMEOUT 60)

# S241, DEC-235: tools/trim_console.py, the filter rating.sh writes its report
# through. Ten cases over a planted console stream: the threefold-repetition
# block goes whole and is counted per engine, and the "Incomplete mating PV"
# block -- same three context lines, counted per side by S238's pairs reading
# -- passes untouched. Driven as a subprocess over stdin, the way the pipeline
# drives it. 0.3 s, stdlib only, nothing built.
add_test(NAME test_trim_console
         COMMAND python3 -B ${CMAKE_CURRENT_SOURCE_DIR}/test_trim_console.py)
set_tests_properties(test_trim_console PROPERTIES LABELS "fast" TIMEOUT 60)

# S228, 2026-09-12_plan_adversarial-F02: the build stamp follows the tree. The
# commit in `id name` is generated on every build by cmake/build_info.cmake and
# not at configure time (DEC-204 (a)), because fastchess.sh refuses a run whose
# engine answers a sha other than the one it labelled that side with -- a stamp
# captured once and reused refuses a good run and names a commit its binary was
# not built from. Five cases over a throwaway git repository in a temp dir: the
# clean sha with the arch and tune values, the dirty suffix and the commit that
# clears it, an untracked file that is not dirty, the unchanged tree that is
# not rewritten, and the plain directory that stamps "unknown".
#
# It drives the real script as `cmake -P` the way the chesso_build_info target
# does, and takes the cmake that configured this tree rather than whatever is
# first on PATH. There is no configure step in script mode at all, which is the
# property: the header follows the tree from the re-run alone. Observed red
# against a copy that captures the stamp once. Seconds, nothing compiled.
#
# A sixth case takes the two CMake files below as text and pins the wiring the
# other five cannot see: the custom target exists with ALL and runs the script
# with all four values, no configure-time execute_process() or configure_file()
# names the script or the header, and chesso_engine still depends on the
# target. Delete ALL or the dependency and cases 1 to 5 stay green.
#
# A seventh reads fastchess.sh's `head_sha` line and holds the stamp to the
# name it gives the side where git abbreviates to eight digits (S451).
add_test(NAME test_build_info_freshness
         COMMAND bash ${CMAKE_CURRENT_SOURCE_DIR}/test_build_info_freshness.sh
                      ${CMAKE_SOURCE_DIR}/cmake/build_info.cmake
                      ${CMAKE_COMMAND}
                      ${CMAKE_SOURCE_DIR}/CMakeLists.txt
                      ${CMAKE_SOURCE_DIR}/src/CMakeLists.txt
                      ${CMAKE_SOURCE_DIR}/fastchess.sh)
set_tests_properties(test_build_info_freshness
                     PROPERTIES LABELS "fast" TIMEOUT 60)

# S084: the SPSA driver. Python, and the first test in this directory that is
# neither doctest nor shell -- the driver is a tool and the objective it has to
# be right about is a noisy quadratic, not a chess position.
#
# It plays no games. The gate is a synthetic objective with a known optimum,
# because a driver tested by playing games cannot tell a bug in itself from
# noise in the objective at any budget this machine can afford: a sign error and
# a parameter that does not matter produce the same flat trajectory. The
# sign-flipped run is asserted to FAIL the criterion the honest one passes.
#
# ~4 s, which is a third of the fast suite as it stands, so the convergence runs
# are sized by measurement rather than by preference: 5000 iterations x 4 pairs
# converges the same objective as 20000 x 1 and costs a quarter of the wall
# time. The system python3 is enough -- stdlib only, no python-chess.
#
# S364 added the run directory's refusals, the marker on every exit and the
# crash void, against a fake fastchess first on PATH: ~5 s.
add_test(NAME test_spsa_driver
         COMMAND python3 -B ${CMAKE_CURRENT_SOURCE_DIR}/test_spsa_driver.py)
set_tests_properties(test_spsa_driver PROPERTIES LABELS "fast" TIMEOUT 120)

# S364: 2026-12-01_tools_methods-F05 and -F06. The audit wrote this file and
# left it out of this one for the fix to register; S364 saw its five cases red
# on the unfixed driver first. A fresh run into a used directory spliced two
# trajectories and played the earlier run's engine.snapshot, and three exits
# ended in a traceback rather than SPSA-FAILED. No game is played, the system
# python3 is enough, ~0.3 s.
add_test(NAME test_audit_spsa_run_directory
         COMMAND python3 -B ${CMAKE_CURRENT_SOURCE_DIR}/test_audit_spsa_run_directory.py)
set_tests_properties(test_audit_spsa_run_directory
                     PROPERTIES LABELS "fast" TIMEOUT 60)

# S214, 2026-09-10_adversarial-F28: tools/analyse_game.py, the tool CLAUDE.md
# mandates *because* agent chess judgement is banned. It used to initialise
# `score, best = 0, "-"` and return them when no `info` line carrying a score
# and a pv arrived, so an engine answering `bestmove` alone produced a game in
# which every position was a dead draw -- and the cost table that came out of
# that is indistinguishable from a real one.
#
# The engine is a four-line /bin/sh stub, the same device test_mutation_check
# uses: the three answers under test -- none, a bound only, a bound after a real
# score -- are ones no correct engine produces on demand, so a real engine
# could not reach the cases and would be testing itself anyway. 0.1 s, stdlib
# only, nothing built.
add_test(NAME test_analyse_game
         COMMAND python3 -B ${CMAKE_CURRENT_SOURCE_DIR}/test_analyse_game.py)
set_tests_properties(test_analyse_game PROPERTIES LABELS "fast" TIMEOUT 60)

# S379, ruling 1: tools/error_profile.py's `Engine`, which tools/depth_vs_eval.py
# imports and S379 scores every position through, given analyse_game.py's
# refusals. A position answered with no score line, bound lines only, or a score
# with no pv beside a real move stops the run naming the game and the ply; a
# score with no pv beside `bestmove (none)`, the answer to a position with no
# legal move, is still a value. Stub engine and stub converter, 0.8 s, stdlib
# only, nothing built.
add_test(NAME test_error_profile
         COMMAND python3 -B ${CMAKE_CURRENT_SOURCE_DIR}/test_error_profile.py)
set_tests_properties(test_error_profile PROPERTIES LABELS "fast" TIMEOUT 60)

# S214, and the Tier-1 fast check over S214's own diff: the reachability probe
# in tools/spsa_driver.py `check`, which is what stands between an SPSA run and
# an axis wired to a variable nothing reads. It had no test at all, and three
# things were wrong with it -- a one-sided jitter guard that passed a bimodal
# dead axis as reachable about a fifth of the time per axis, a failure message
# quoting a measurement that had not happened, and bounds that round to one UCI
# value being probed twice at that value and then blamed by name.
#
# The engine is a stub whose `info ... nodes N` is a formula over the option,
# the `go` command and how many probes came before it, so a case can be a live
# axis, a dead one, one only a clock rung can see, or a machine whose clock
# count alternates on its own. None of the four is a sequence a correct engine
# produces on demand, and the jittery one cannot be produced at all without
# controlling the clock. S304 added shell stubs that close their output or cut a
# line, tools/depth_vs_eval.py's included. 32 cases, under 20 s, one of them
# waiting out that tool's QUIT_WAIT_S, stdlib only, nothing built.
add_test(NAME test_spsa_probe
         COMMAND python3 -B ${CMAKE_CURRENT_SOURCE_DIR}/test_spsa_probe.py)
set_tests_properties(test_spsa_probe PROPERTIES LABELS "fast" TIMEOUT 120)

# S196: the gate on tools/mutation_check.py, the driver that measures what this
# suite detects by breaking the engine on purpose. Also python, also no engine:
# `cmake`, `ctest` and the engine are stubs on PATH over a four-line sandbox
# source in a throwaway git repository, so a full pass -- forty builds and forty
# runs of this suite, better than an hour -- is not what proves the driver
# right. What can break in it is an anchor counted wrong, a revert that leaves a
# mutant behind, a verdict on the wrong branch or a missing marker, and every
# one of those resolves in under a second. Registered on DEC-118's argument: the
# moment somebody next needs this tool is the moment they are adding a pruning
# rule and want to know their new test bites (DEC-141 clause 2). 31 cases,
# ~3.8 s; 33 since S338 added the run's exclusion of the label below and the
# check that the entry below keeps `fast` beside it, 5.5 s with every core held;
# 38 since S339 added the rows of tests that did not run and two refusals, 17 to
# 18 s inside a `ctest -j12`; 40 since S342 added the malformed entries and the
# unmeasured row's note, 14.1 s alone.
# Its class is named because the file holds a second one that a mutation run
# must not run, and an entry naming none would run both.
add_test(NAME test_mutation_check
         COMMAND python3 -B ${CMAKE_CURRENT_SOURCE_DIR}/test_mutation_check.py MutationCheckTest)
set_tests_properties(test_mutation_check PROPERTIES LABELS "fast" TIMEOUT 60)

# S338: the real list, tools/mutants/, against this tree's src/ -- every anchor
# exactly once, by the tool's own load_mutants and validate, nothing built and
# no mutant applied. S102 moved an anchor under PT08 and both gates stayed
# green, because the entry above reads a sandbox and nothing read the real
# list; the tool would have refused every mutation run over the directory. A
# red names the mutant, its file, the count and the anchor, and the fix is a
# re-anchor, never a deletion.
#
# `mutant_list` is what keeps it out of a mutation run, which excludes that
# label: a mutant applied removes its own anchor, and this test was red under
# 261 of the 264 mutants the day it landed. The class reads its own
# registration from this file's live calls, comments dropped: every entry
# running test_mutation_check.py names exactly one class, every class has one,
# and every entry running this class carries `mutant_list`. That this entry
# also keeps `fast` is checked by the entry above, which runs whatever happens
# to this one. 4 cases, 0.16 s in ctest with every core held, stdlib only.
add_test(NAME test_mutant_anchors
         COMMAND python3 -B ${CMAKE_CURRENT_SOURCE_DIR}/test_mutation_check.py MutantAnchorsTest)
set_tests_properties(test_mutant_anchors PROPERTIES LABELS "fast;mutant_list" TIMEOUT 60)

# S233, DEC-220: tools/ledger.py, which is now the only author of plan.md's
# cost section. Two things in it can break where nothing else would notice. Its
# arithmetic over adocs/data/ledger_seed.tsv sets the mean, the median and the
# two class means every cost projection in the plan is derived from, and a
# wall time parsed wrong moves them quietly; its parser is the
# only reader of DEC-220's commit block, so a line it silently skips is a
# verdict dropped from the ledger rather than a refusal. The four figures and
# the row count are goldens with the command that re-derives them (DEC-142),
# taken with --no-git so they do not move as commits land, and every refusal
# the parser owes is a case. Stdlib only and nothing built; no git call on this
# repository, but the cases that read commits -- S256's diff, S334's and
# S337's overrides, S359's --rev and --pending -- each build a throwaway one.
# 81 cases since S359, 4 to 10 s here, nearly all of it git.
add_test(NAME test_ledger
         COMMAND python3 -B ${CMAKE_CURRENT_SOURCE_DIR}/test_ledger.py)
set_tests_properties(test_ledger PROPERTIES LABELS "fast" TIMEOUT 60)

# S257, DEC-254: adocs/data/S198_pairs.py, the band check DEC-143's A/A is
# read with after every harness change. It passed the literal `candidate` to
# S105_pairs.report, S256 renamed every candidate `cand-...`, and a name that is
# no side scored every game as Black's and printed a wrong variance with exit 0.
# The run is rare and the reading lands long after the rename that breaks it,
# so the reader's own --self-test is registered here rather than left for
# someone to remember: three candidate names, both refusals, S105_pairs' guard,
# and the band under its own name and renamed. 13 cases, ~0.2 s, stdlib only,
# nothing built; it reads S219_aa_calibration.pgn out of the source tree.
add_test(NAME test_s198_pairs
         COMMAND python3 -I ${CMAKE_SOURCE_DIR}/adocs/data/S198_pairs.py --self-test)
set_tests_properties(test_s198_pairs PROPERTIES LABELS "fast" TIMEOUT 60)

# S373: tools/sprt_replay.py and tools/sprt_sim.py, which price the SPRT's
# stopping rules on the committed logs and on a simulation of the latest A/A.
# The GSPRT LLR against values derived by hand and against fastchess's own
# printed blocks; every rule on fixture paths whose decision is known by
# construction; the simulation's screened path held to the brute-force exact
# path; the two prior forms on data with a known answer; the prior's assembly,
# the error bars and the frontier's flags by hand; the replay's command line
# in a subprocess; the calls into tools/ledger.py with read_commits mocked. The
# full simulation that writes adocs/data/S373_stopping_rules.txt is a tool
# run, not this test. adocs/data/S373_mutants.py runs this file against
# single-line mutants of the two tools. 66 cases, ~2 s, stdlib only, nothing
# built, no git call.
add_test(NAME test_sprt_tools
         COMMAND python3 -B ${CMAKE_CURRENT_SOURCE_DIR}/test_sprt_tools.py)
set_tests_properties(test_sprt_tools PROPERTIES LABELS "fast" TIMEOUT 60)

# S258, DEC-171: adocs/data/S105_pairs.py's own command line, the post-SPRT
# pairs reading. It passed `chesso-a`, S105's calibration name, to every PGN:
# ten SPRT readings were scored from Black's side with exit 0, and since S257
# every fastchess.sh PGN was refused. It now takes the side from the PGN by
# S024_pair_stats.is_candidate and falls back to `chesso-a` only where the PGN
# names it. Registered for the same reason as the case above: the reading
# lands after the run, long after a rename that breaks it. 14 cases, ~0.1 s,
# stdlib only, nothing built; it reads S105's two PGNs and S219's band and log
# out of the source tree.
add_test(NAME test_s105_pairs
         COMMAND python3 -I ${CMAKE_SOURCE_DIR}/adocs/data/S105_pairs.py --self-test)
set_tests_properties(test_s105_pairs PROPERTIES LABELS "fast" TIMEOUT 60)

# S408: no adocs/data/ script the suite runs takes a module from adocs/data/
# before the standard library. The gate does not ask about untracked files
# there (S404's D-a), so a planted adocs/data/json.py was the `json` of
# test_s198_pairs and test_s105_pairs, run without -I until S408, of five
# scripts that put their own directory first on sys.path, and of two lines in
# shell scripts the suite runs. Every adocs/data/ script this file runs is run
# with -I; each script the suite runs or imports, its top level run under -I
# in a sandbox with a planted json.py, leaves json the standard library's; the
# shell scripts the suite runs start python3 with -I. About 1 s, stdlib only,
# nothing built.
add_test(NAME test_adocs_import_order
         COMMAND python3 -I -B ${CMAKE_CURRENT_SOURCE_DIR}/test_adocs_import_order.py
                 ${CMAKE_SOURCE_DIR})
set_tests_properties(test_adocs_import_order PROPERTIES LABELS "fast" TIMEOUT 60)

# S267, DEC-366 (2): adocs/data/S267_gauntlet_reading.py, the reader the
# seven-anchor gauntlet's R, h, fitted line and near-mark mean come from.
# Registered for the reason the two cases above are: the reading lands hours
# after the run, and a parser that has drifted from rating.sh's report would be
# found then. S240's committed report re-derives its record's mean and spread,
# the per-anchor solves and this tool's own figures over them; a fabricated run
# directory checks the ordo tables, the PGN and the list date against each
# other, four refusals, and S349's candidate names. 33 cases, ~0.1 s, stdlib only,
# nothing built.
add_test(NAME test_s267_gauntlet_reading
         COMMAND python3 -I -B ${CMAKE_SOURCE_DIR}/adocs/data/S267_gauntlet_reading.py --self-test)
set_tests_properties(test_s267_gauntlet_reading PROPERTIES LABELS "fast" TIMEOUT 60)

# S152, DEC-258 (1): adocs/data/S152_gauntlet_reading.py, the claim's reader,
# built on S267's (imported, not edited); adocs/data/S152_probe.py, the anchor
# probes' admission rule; adocs/data/S152_load_census.py, abort clause (4) as a
# census test. Registered for the same reason: each is read hours after its
# run. The reader re-derives S267's R and h and the methods study's
# random-effects figures from S267's committed reading, reads a fabricated run
# at two controls and refuses a census that does not stand and an anchor on the
# list twice; the probe reader applies A0 to A5 to fabricated facts and
# directories, ordo replaced by fixed tables; the census reads fabricated
# censuses (a quiet run, a build, a second fastchess, the run reaped by systemd,
# a load before the first game, a late or gapped census; since S376 one cut
# early, another run's, and the three values `read` requires). ~0.3 s, stdlib
# only, nothing built, no engine and no ordo run.
add_test(NAME test_s152_gauntlet_reading
         COMMAND python3 -I -B ${CMAKE_SOURCE_DIR}/adocs/data/S152_gauntlet_reading.py --self-test)
set_tests_properties(test_s152_gauntlet_reading PROPERTIES LABELS "fast" TIMEOUT 60)
add_test(NAME test_s152_probe
         COMMAND python3 -I -B ${CMAKE_SOURCE_DIR}/adocs/data/S152_probe.py --self-test)
set_tests_properties(test_s152_probe PROPERTIES LABELS "fast" TIMEOUT 60)
add_test(NAME test_s152_load_census
         COMMAND python3 -I -B ${CMAKE_SOURCE_DIR}/adocs/data/S152_load_census.py --self-test)
set_tests_properties(test_s152_load_census PROPERTIES LABELS "fast" TIMEOUT 60)
# S358, DEC-372 (4): adocs/data/S358_archive_table.py, the table of what under
# `.tuning/` is large, who names and reads it and whether the owner's archive
# holds it, the removal candidates, the byte check before a removal, and the
# manifest an archive of a run is built from. The owner decides a removal on its
# reading, so a wrong "held" or a missed reader is a lost run: registered rather
# than left to its next reader. A fabricated `.tuning/`, archive folder and
# repository: held by path and by content, a short file by content alone, the
# four sidecar failures, the threshold edge and the `coord/` split, the hold
# list over an archived unit, markers, open steps, records through a path, a
# bare name, a `_files` alias and a glob with the near misses refused, reads by
# Python and shell code against docstrings, comments and consoles, reads through
# a data file a fixed list names (S258_reread.py's form) against names only
# concatenated, a test's paths under its planted root, links into an entry,
# whole against in part, runs against hand-back material, `--verify` on a file
# changed in place and on a short file held at another path, a unit's spelling
# and its real path, a unit through any symlink, the restore commands, the
# owner's rulings on readings, which release a hold whole or not at all (a
# ruling for another script, a second holder and a kept ruling release nothing),
# and `main()` and `render()` driven end to end on the planted folders. 161
# checks, ~0.4 s, stdlib only, nothing built; every write of the test's own
# helpers checked to lie in its temporary directory, which is its working
# directory while it runs; git, the test's and the script's, in an environment
# built from nothing (the caller's PATH, a planted home, the user's and the
# system's configuration shut out, the search for a repository stopped at the
# temporary directory), stopped before it runs if any other variable is set; the
# test's own git run in the temporary directory, a path outside refused in four
# forms (absolute, after --option=, climbing, an existing name); a new name
# under the test's link `up` gets through, which only an added call can make, no
# cut, and which reaches TMPDIR's top.
add_test(NAME test_s358_archive_table
         COMMAND python3 -I -B ${CMAKE_SOURCE_DIR}/adocs/data/S358_archive_table.py --self-test)
set_tests_properties(test_s358_archive_table PROPERTIES LABELS "fast" TIMEOUT 60)
# The void-anchor rule with two anchors over the forfeit rate: tools/forfeit_report.py prints them on
# one line, `FORFEIT-RATE-EXCEEDED: A, B`, which `S152_reading.sh read` and `S152_gauntlet_solve.sh`
# took as one engine until 2026-12-02 (DEC-383), voiding a run the rule reads; since S376, `read`'s
# census is refused when it is cut early or logged against another process than the run's. A
# fabricated run in a sandbox tree, the scripts copied in; ordo is required on PATH and never run. ~1 s.
# Skipped (77) where /proc/stat is not readable, the MacBook: the census and the scripts are Linux's
# (S440, DEC-441).
add_test(NAME test_s152_void_anchor
         COMMAND bash ${CMAKE_CURRENT_SOURCE_DIR}/test_s152_void_anchor.sh)
set_tests_properties(test_s152_void_anchor PROPERTIES LABELS "fast" TIMEOUT 60 SKIP_RETURN_CODE 77)

# S375: adocs/data/S375_pooled.py, the extension's pooled reader -- S152's nine and the admitted
# new anchors in one sweep at each control, read against the owner's bar, R - h >= 3000. A
# synthetic claim run and extension run in a temporary directory, ordo replaced by a star solve
# computed in Python; the fourth sameness gate on synthetic ELF files; refusals of the rename
# before the gates pass, a pairing short of its games on either side, a PGN name in neither
# manifest, and 30+0.6 without the 10+0.2 pass line. ~0.1 s, stdlib only, nothing built, no
# engine and no ordo run.
add_test(NAME test_s375_pooled
         COMMAND python3 -I -B ${CMAKE_SOURCE_DIR}/adocs/data/S375_pooled.py --self-test)
set_tests_properties(test_s375_pooled PROPERTIES LABELS "fast" TIMEOUT 60)

# S379: adocs/data/S379_census.py, the no-engine census of a gauntlet frame, which reproduces S152's
# records before it prints anything new. Planted fastchess-shaped games -- every termination and draw
# kind, a forfeit 38 ms over, the screen, pairs, a book line lost with both colours -- the records
# reproduced and refused when any one is off, six refusals; and the clock reconstruction against the
# three overruns fastchess printed in the committed adocs/data/S088_rated_c12_INVALID.pgn, to the
# millisecond. ~0.3 s, stdlib only, nothing built.
add_test(NAME test_s379_census
         COMMAND python3 -I -B ${CMAKE_SOURCE_DIR}/adocs/data/S379_census.py --self-test)
set_tests_properties(test_s379_census PROPERTIES LABELS "fast" TIMEOUT 60)

# S368: adocs/data/S368_bounds.py, the reader that computes the compile-time overflow
# proofs (psqt_bound, stage_one_bound, stage_one_with_mopup, mobility_bound) another way --
# a dynamic programme over the men and the squares -- than S126_refit.py's closed forms,
# which the S126 refit's `feasible` stage and the screens' `headroom` repeat. On the tree's
# own constants and 300 seeded random vectors the two agree and S368's form is never above
# the one before it; every snippet S126_refit.py holds is in the working sources; the eight
# accept (3) plants land where they say; the applier writes the constants back unchanged.
# Registered so a source change that moves a proof's text without its readers is red here
# and not at a refit's paste; the compiler's own values are `S368_bounds.py compiler`'s, which
# needs a compiler and is run by hand. ~2 s, stdlib only, nothing built, no compiler, no git.
add_test(NAME test_s368_bounds
         COMMAND python3 -I -B ${CMAKE_SOURCE_DIR}/adocs/data/S368_bounds.py --self-test)
set_tests_properties(test_s368_bounds PROPERTIES LABELS "fast" TIMEOUT 60)

# S380: adocs/data/S380_causes.py, why the anchors disagree. The method's gate on a planted git repository (its
# own commit, a moved step file with records after the marker, an edited method, a commit off HEAD's line); the
# line structure of planted fastchess-shaped runs (one group of shared lines, a probe's two halves, six arms at
# a round count that splits them and one that does not, a partial overlap flagged); the fit against exact
# scores and against ordo on planted games when ordo is on PATH; the zero, e1, e2, e3, o-read and count modes
# end to end on planted runs and records, S375's two pooled sets among them, with ordo replaced by the fit;
# count's and counts' ledger rows, intent before any input is opened, their refusal of a script off HEAD and of
# a rerun under other scripts without --supersede, and the supersede row with it (S397); both sides of every
# decision rule. ~15 s beside a six-worker Stockfish run, stdlib only, nothing built, no engine.
add_test(NAME test_s380_causes
         COMMAND python3 -I -B ${CMAKE_SOURCE_DIR}/adocs/data/S380_causes.py --self-test)
set_tests_properties(test_s380_causes PROPERTIES LABELS "fast" TIMEOUT 60)

# S380: adocs/data/S380_stage.sh's check paths with stub engines and a stub fastchess in a planted repository:
# E4 refused, E2's three option lines matched by name, type and default whatever follows (a changed default
# refused), E3 refused without its trigger, O's runs refused unless --run/--record pairs and refused at check for
# a run directory that does not exist, a live fastchess refused before anything, and the header's usage of `read`
# naming the arguments the verb takes (it named a `<census>` the code no longer takes). Skipped (77) off this
# machine (the book, /proc, md5sum, 12 cores, the pinned kernel) or while anything the stage's orphan check
# matches is alive, Stockfish included. Nothing is played. Each stage run starts in a new second: the stage
# names its directory by the second and refuses one that exists. ~5 s, 2 CPU-s.
add_test(NAME test_s380_stage
         COMMAND python3 -I -B ${CMAKE_CURRENT_SOURCE_DIR}/test_s380_stage.py checks)
set_tests_properties(test_s380_stage PROPERTIES LABELS "fast" TIMEOUT 120 SKIP_RETURN_CODE 77)
# The stage's run path (review 2, N1): a stub fastchess writing planted games, censuses planted by hand -- a
# killed launch closed by `abandon`, every hub played then valid on a standing census and the read then running the
# reader with the sheet's arguments and ending on its status (it ended on `exec causes`, a shell function: status
# 127 at e1-nine, e1-seven and e2, 2026-12-05), an error and no event on
# a census the reader gives no verdict on, void on an empty census, a row cut short, a census never taken and a
# foreign load (one more launch allowed), a unit void twice not launched again, a process left alive stopping
# the next hub, the ruled stop (TERM to the stage's group) recorded void by the trap, a short PGN void before
# played, a relaunch under a changed script voided at `counts` without --supersede and played with it (S397).
# And the paths after `run`'s change of directory (S380's two defects of 2026-12-04): every game stage
# and O launched from the root by the stage's relative path with relative arguments, the stub fastchess refusing an
# empty or non-executable cmd= as fastchess does, a stub oracle (O's python, no Stockfish) refusing a path that
# does not resolve from where it starts, and an engine gone between two hubs failing the stage before that hub's
# launch is recorded. E2 and E3 ask the claim's preserved binary its id name: without it those two launches are
# skipped, every other check runs, and the test exits 77 unless one failed (a partial run is never a pass).
# ~62 s, ~47 CPU-s in all beside a six-worker Stockfish run (2026-12-05); 64 s, 41 CPU-s with S397's two
# relaunch checks, the machine lightly loaded (2026-12-05).
add_test(NAME test_s380_stage_run
         COMMAND python3 -I -B ${CMAKE_CURRENT_SOURCE_DIR}/test_s380_stage.py run)
set_tests_properties(test_s380_stage_run PROPERTIES LABELS "fast" TIMEOUT 300 SKIP_RETURN_CODE 77)

# S377, 2026-12-03_claim-F03: adocs/data/S377_agreement.py, which counts a run's decisive adjudications fired without
# three moves of agreement, since `twosided=true` compares no signs. Eight planted games, each read otherwise by a
# reader counting by another rule: agreement at exactly 4.00, the loser reporting a win, a ply sent with no score,
# an engine with two scored moves, a drawn adjudication, a mate, a FEN with Black to move, a depth-1 score of the
# wrong sign; and a reason its Result header contradicts, refused. ~0.1 s, stdlib only, nothing built, no engine.
add_test(NAME test_s377_agreement
         COMMAND python3 -I -B ${CMAKE_SOURCE_DIR}/adocs/data/S377_agreement.py --self-test)
set_tests_properties(test_s377_agreement PROPERTIES LABELS "fast" TIMEOUT 60)

# S272: tools/bare_fen_relay.py, which S272's validation match launches both
# engines through (`BARE_FEN=1 ./fastchess.sh`). A session fastchess sent one
# engine, recorded, and two games sent a position at every ply are replayed
# through it to a stub engine: every line arrives in order, each `position` as
# a bare FEN and the rest byte for byte, the replies come back byte for byte,
# and every FEN sent is the board chesso's own `fen` reaches from the original
# line -- castling, en passant, promotion and both counters, two
# implementations agreeing, so no expected FEN is written down. Plus the lines
# it cannot read, the kept board, its exit with the engine's status, and a
# reply while its input is still open, which is how fastchess talks to it.
#
# The first test in this directory that needs python-chess, because the relay
# does: CHESSO_CHESS_PYTHON names the interpreter, the workstation's venv by
# default (TOOLCHAIN.md). The system python3 starts the file and it re-runs
# itself under that interpreter; when neither imports python-chess it prints
# why and exits 77, which ctest lists as skipped rather than failed -- a
# machine without the venv lacks a tool, its relay is not broken. ~1 s.
set(CHESSO_CHESS_PYTHON "$ENV{HOME}/.venv/chess/bin/python" CACHE FILEPATH
    "A python with python-chess, for the tests of tools that need it")
add_test(NAME test_bare_fen_relay
         COMMAND python3 -B ${CMAKE_CURRENT_SOURCE_DIR}/test_bare_fen_relay.py ${CHESSO_CHESS_PYTHON}
                 ${CMAKE_SOURCE_DIR}/tools/bare_fen_relay.py $<TARGET_FILE:chesso>
                 ${CMAKE_CURRENT_SOURCE_DIR}/assets/bare_fen_relay_session.txt)
set_tests_properties(test_bare_fen_relay PROPERTIES LABELS "fast" TIMEOUT 60
                     SKIP_RETURN_CODE 77)

# S459: a UCI line ends at `\n` or at `\r`, as UCI.txt allows. The real binary
# is driven over a pipe in four line ends -- `\n`, a lone `\r`, `\r\n`, `\n\r`
# -- and each answers as the `\n` form: a session whose every reply is awaited
# while the input is open, as a GUI awaits it, a `quit`, and the end of the
# input with and without a last line end. A reply not seen in 30 s is read as
# never coming, and the input is then closed: on the green path it comes in
# milliseconds and the wait decides nothing, and the test is 17 engine starts;
# the red path waits out the 30 s once per case that hangs, so the timeout is
# raised to 240 s and never lowered: Debug's and the sanitizer's 600 s stay.
# Stdlib only.
add_test(NAME test_uci_line_ends
         COMMAND python3 -B ${CMAKE_CURRENT_SOURCE_DIR}/test_uci_line_ends.py $<TARGET_FILE:chesso>)
set_tests_properties(test_uci_line_ends PROPERTIES LABELS "fast"
                     TIMEOUT ${CHESSO_TEST_TIMEOUT})
if(CHESSO_TEST_TIMEOUT LESS 240)
     set_tests_properties(test_uci_line_ends PROPERTIES TIMEOUT 240)
endif()

# S379: adocs/data/S379_oracle.py and S379_classify.py, the study's driver and its no-engine classifier,
# both needing python-chess through CHESSO_CHESS_PYTHON as test_bare_fen_relay does (skipped, 77, where no
# python has it). The driver: the sample's seeds re-derived in the test from pools larger than the sample,
# U3's three bands through the value function with the flag, the two replays refusing a game that differs
# (dropped under 5 % of the frame, the stage FAILED over it), positions with no legal move valued by
# python-chess and never sent, a refusal naming game and ply, resume, a split stage, the confirmation, the
# re-ask costed by the step's own value function, the calibration's prices and ceilings, the method gate --
# planted legal games, stub engines and a table-lookup converter; the real tablebase against TOOLCHAIN.md's
# recorded answer when ~/syzygy is there; resume, split and calibration refusals (N2, N4, N5, N6). ~7 s, ~6
# CPU-s. The classifier: one planted game per class, the flag matrix, routing to (ii) and to (iii) by
# Newcombe's lower end, the header and confirmation-list checks, rule (f) from planted commits (f-none and an
# addition, its 10-event threshold on every read, the dry run, its fixed destination, one (f) commit a frame,
# frame B refused before it) and the side-by-side
# refusal across (f) states, Wilson and Newcombe against their published values, the audit.
# ~0.6 s. Nothing built, no real engine.
add_test(NAME test_s379_oracle
         COMMAND python3 -I -B ${CMAKE_SOURCE_DIR}/adocs/data/S379_oracle.py --self-test ${CHESSO_CHESS_PYTHON})
set_tests_properties(test_s379_oracle PROPERTIES LABELS "fast" TIMEOUT 60 SKIP_RETURN_CODE 77)
add_test(NAME test_s379_classify
         COMMAND python3 -I -B ${CMAKE_SOURCE_DIR}/adocs/data/S379_classify.py --self-test ${CHESSO_CHESS_PYTHON})
set_tests_properties(test_s379_classify PROPERTIES LABELS "fast" TIMEOUT 60 SKIP_RETURN_CODE 77)

# S348: the two SAN tables test_audit_san_parser reads are python-chess's, so
# adocs/data/S348_san_oracle.py re-derives them and compares byte for byte, and
# refuses a row where the parser's contract and python-chess disagree without a
# note. Through CHESSO_CHESS_PYTHON as test_bare_fen_relay (skipped, 77, where
# no python has python-chess). Nothing built. ~0.3 s.
add_test(NAME test_s348_san_oracle
         COMMAND python3 -I -B ${CMAKE_SOURCE_DIR}/adocs/data/S348_san_oracle.py --check ${CHESSO_CHESS_PYTHON})
set_tests_properties(test_s348_san_oracle PROPERTIES LABELS "fast" TIMEOUT 60 SKIP_RETURN_CODE 77)

# The four runs of tools/plan_prose_check.py below are the tool itself, run by
# ctest with no test file around it, so the caller's repository is kept out
# here (S418): every variable `git rev-parse --local-env-vars` lists is unset
# for them, as every other test that runs git unsets them itself, or the
# tool's `git -C <checkout>` reads the repository an exported GIT_DIR names.
execute_process(COMMAND git rev-parse --local-env-vars
                OUTPUT_VARIABLE chesso_git_local_vars
                OUTPUT_STRIP_TRAILING_WHITESPACE
                RESULT_VARIABLE chesso_git_local_status)
if(NOT chesso_git_local_status EQUAL 0)
     message(WARNING "git rev-parse --local-env-vars failed (${chesso_git_local_status}): "
             "the four plan_prose_check tests run with the caller's git variables")
endif()
string(REPLACE "\n" ";" chesso_git_local_vars "${chesso_git_local_vars}")
set(CHESSO_GIT_UNSET "")
foreach(name IN LISTS chesso_git_local_vars)
     list(APPEND CHESSO_GIT_UNSET "--unset=${name}")
endforeach()

# S141: `--touches`, the one mode of tools/plan_prose_check.py that is in the
# suite. The other two are not, and DEV_MANUAL.md says why: any source commit
# shifts lines under fifty step files at once, so gating on citation freshness
# would make red the normal state and this the check that gets weakened to clear
# it. That reason does not reach here. `--touches` holds no line numbers: it
# fires only when a step's goal names a code symbol that no file the step may
# touch carries, which changes when a step file is written or a symbol changes
# file, and both are rare and both are one line to fix.
#
# 0.2 s, no build products read, and it skips itself with exit 0 outside a git
# checkout. 2026-08-20_plan_review-F06 is the finding; S039 is the case, and it
# was observed red on that step before the repair.
add_test(NAME test_plan_touches
         COMMAND ${CMAKE_COMMAND} -E env ${CHESSO_GIT_UNSET}
                 python3 -B ${CMAKE_SOURCE_DIR}/tools/plan_prose_check.py
                         --touches)
set_tests_properties(test_plan_touches PROPERTIES LABELS "fast" TIMEOUT 60)

# S150: `--params`, the second mode in the suite. Same reasoning as `--touches`
# and for the same reason it is not `--citations`: it holds no line numbers, so
# an unrelated source commit cannot make it red. It fires only when a document
# states a different number for a search parameter than src/search_params.hpp
# compiles, which is exactly the class 2026-08-21_adversarial-F02 found -- three
# values S085 retuned and the prose did not follow, in specs.md and MANUAL.md,
# with specs.md first in the reading order. Observed red on all three before the
# repair, the third against `eaad88b^:adocs/specs.md` where its wording still
# lives.
#
# It can also go red on a rewrite rather than on a drift: PARAM_PHRASES keys on
# the wording of sentences that never name their parameter, and a rule that
# matches nothing reports STALE. That is the check's maintenance cost and it is
# meant to be visible rather than silent.
#
# S184 widened what it reads: the four documents above **plus every file in
# adocs/plan_todo/ and adocs/plan_current/**, matched on the C++ symbol as well
# as the UCI name, because a step file names `ASPIRATION_DELTA` where a manual
# names `AspirationDelta` and the four-document set could not see the class at
# all. It found four on the day it was written -- S082 and S115 at pre-S085
# values, S127, and S184's own text. adocs/plan_done/ stays out: it is history.
# Cost on the workstation, 68 pending files: 0.37 s over the four documents,
# 1.27 s over the whole set, once per build.
add_test(NAME test_plan_params
         COMMAND ${CMAKE_COMMAND} -E env ${CHESSO_GIT_UNSET}
                 python3 -B ${CMAKE_SOURCE_DIR}/tools/plan_prose_check.py
                         --params)
set_tests_properties(test_plan_params PROPERTIES LABELS "fast" TIMEOUT 60)

# S214, DEC-184 item 1: `--gate`, the fourth mode in the suite. The
# step-completion command is written out in two documents -- AGENTS.md's TESTS
# rule, which an agent obeys, and DEV_MANUAL.md's test section, which a human
# reads -- and nothing held them equal. S143 added `build-tune` to the gate
# (DEC-118) by editing both by hand, and the next such edit has no reason to
# find the second copy; a gate that two documents disagree about is one that
# gets run in whichever form the reader happened to open.
#
# It belongs here for the same reason as `--touches` and `--params`: it holds no
# line numbers, so no source commit can move it, and what turns it red is one
# document being edited without the other -- one line to fix, in the commit that
# made the difference. Both copies are found by content, not by position. 0.01 s,
# stdlib only, reads two files.
add_test(NAME test_plan_gate
         COMMAND ${CMAKE_COMMAND} -E env ${CHESSO_GIT_UNSET}
                 python3 -B ${CMAKE_SOURCE_DIR}/tools/plan_prose_check.py
                         --gate)
set_tests_properties(test_plan_gate PROPERTIES LABELS "fast" TIMEOUT 60)

# S433: tools/doc_statement_check.py over DEV_MANUAL.md, MANUAL.md, TOOLCHAIN.md
# and adocs/specs.md -- a flag in a fenced command, a backticked path, a script
# variable's stated default, a UCI option's stated default, each against the
# tree -- and the planted cases that show each form flags a false statement.
# The test clears the caller's git variables itself. About 1.5 s, stdlib only.
add_test(NAME test_doc_statements
         COMMAND python3 -B ${CMAKE_CURRENT_SOURCE_DIR}/test_doc_statements.py)
set_tests_properties(test_doc_statements PROPERTIES LABELS "fast" TIMEOUT 60)

# S187: the planted-case gate on `--citations` itself. Not a check over the
# plan -- that is test_plan_citations' sibling below -- but a check that the
# checker still recognises a citation. Each case writes one step file into a
# temporary directory and runs the mode over that file alone, so a plan edit
# cannot turn it red and a recogniser that stopped firing cannot hide behind a
# green real set.
#
# It resolves the symbols its passing cases name against this checkout:
# `negamax` in src/search.cpp, "pruning does not hide a forced mate" in
# tests/test_search.cpp, `GAME_PHASE_MAX` in the comment in src/search_params.hpp
# that must stay comment-only for the negative case to mean anything. Renaming
# one turns this red, and the rename is the fix. 0.7 s, stdlib only.
add_test(NAME test_plan_citations
         COMMAND python3 -B ${CMAKE_CURRENT_SOURCE_DIR}/test_plan_citations.py)
set_tests_properties(test_plan_citations PROPERTIES LABELS "fast" TIMEOUT 120)

# S187: `--citations` itself, the third mode in the suite. It was kept out
# until now for a reason stated at test_plan_touches above -- "any source
# commit shifts lines under fifty step files at once, so gating on citation
# freshness would make red the normal state" -- and that reason no longer
# reaches it. Since DEC-135 a citation from a pending step file into code
# names a symbol and no line, so a commit that moves lines moves nothing this
# check reads. What turns it red is a renamed or deleted symbol with a pending
# step still citing it, which is the event the plan wants to hear about and is
# one line to fix, in the same commit as the rename. DEC-159.
#
# 0.45 s over the 66 pending files, median of five on the workstation, against
# 6.3 s under the retired DRIFT class, which ran `git show` per baseline-and-
# path pair. Nothing consults a previous commit now. It skips itself with exit
# 0 outside a git checkout, the way `--touches` does.
add_test(NAME test_plan_citation_freshness
         COMMAND ${CMAKE_COMMAND} -E env ${CHESSO_GIT_UNSET}
                 python3 -B ${CMAKE_SOURCE_DIR}/tools/plan_prose_check.py
                         --citations)
set_tests_properties(test_plan_citation_freshness
                     PROPERTIES LABELS "fast" TIMEOUT 60)

# S434: adocs/status.md holds one dated section, the close, of at most ten
# lines (DEC-409 (1)); every decision from DEC-406 on but DEC-440 to DEC-445
# (DEC-446 (4)) is in the short form, its Why: one sentence (DEC-409 (4)), and
# a heading naming one is spelt exactly, its id unused. Each rule is shown
# red on planted text beside its green twin. Under 0.1 s, stdlib only, no git,
# nothing built.
add_test(NAME test_document_size
         COMMAND python3 -I -B ${CMAKE_CURRENT_SOURCE_DIR}/test_document_size.py
                 ${CMAKE_SOURCE_DIR})
set_tests_properties(test_document_size PROPERTIES LABELS "fast" TIMEOUT 60)

# S438: adocs/register.md, the register of the decisions and the step ids
# (DEC-409 (4)), is byte for byte what tools/register.py writes from the tree's
# decisions.md and step files; the red prints the command that regenerates it.
# Each reading rule (the state only from explicit marks, the stamp's date, the
# anomalies) is shown on planted trees in temporary directories. ~0.3 s,
# stdlib only, no git, nothing built, nothing written into the tree.
add_test(NAME test_register
         COMMAND python3 -I -B ${CMAKE_CURRENT_SOURCE_DIR}/test_register.py
                 ${CMAKE_SOURCE_DIR})
set_tests_properties(test_register PROPERTIES LABELS "fast" TIMEOUT 60)

# Perft. Not a doctest binary: it has its own main() and reports through the
# process exit code. Minutes, not seconds, so it carries the "slow" label and
# is skipped by `ctest -L fast`.
add_executable(test_perft test_perft.cpp)
target_include_directories(test_perft SYSTEM PRIVATE third_party/nlohmann)
target_include_directories(test_perft PRIVATE ../src)
target_link_libraries(test_perft PRIVATE chesso_engine)
# S320: its assets from the source tree and its entry from the root, for the
# reason the S320 block after test_search_params gives. Not a doctest target, so
# add_doctest_target_linking does not give it the definition and it takes its
# own.
target_compile_definitions(test_perft
     PRIVATE CHESSO_SOURCE_DIR="${CMAKE_SOURCE_DIR}")
add_test(NAME test_perft COMMAND ${CMAKE_CURRENT_BINARY_DIR}/test_perft)
set_tests_properties(test_perft PROPERTIES LABELS "slow" TIMEOUT 1800
                     WORKING_DIRECTORY ${CMAKE_SOURCE_DIR})

# Move generation benchmark. Registered so it can be run through ctest, but
# under its own label and with no threshold: timings depend on the machine, so
# there is nothing here that can pass or fail. It prints, and you compare two
# runs yourself.
add_executable(bench_movegen bench_movegen.cpp)
target_include_directories(bench_movegen PRIVATE ../src)
target_link_libraries(bench_movegen PRIVATE chesso_engine)
add_test(NAME bench_movegen COMMAND ${CMAKE_CURRENT_BINARY_DIR}/bench_movegen)
set_tests_properties(bench_movegen PROPERTIES LABELS "bench" TIMEOUT 600)

# Evaluation benchmark. Same reasoning and same label as bench_movegen: it
# prints, nothing passes or fails. It exists because a term that changes the
# score changes the tree, so no search timing can price a term on its own.
add_executable(bench_eval bench_eval.cpp)
target_include_directories(bench_eval PRIVATE ../src)
target_link_libraries(bench_eval PRIVATE chesso_engine)
add_test(NAME bench_eval COMMAND ${CMAKE_CURRENT_BINARY_DIR}/bench_eval)
set_tests_properties(bench_eval PROPERTIES LABELS "bench" TIMEOUT 600)

# Perft generation program
add_executable(debug_perft_app debug_perft_app.cpp)
target_include_directories(debug_perft_app PRIVATE ../src)
target_link_libraries(debug_perft_app chesso_engine)

# Debug main
add_executable(debug_main debug_main.cpp)
target_include_directories(debug_main PRIVATE ../src)
target_link_libraries(debug_main chesso_engine)
