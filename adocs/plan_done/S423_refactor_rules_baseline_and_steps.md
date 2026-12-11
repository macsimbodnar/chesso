id:         S423
goal:       the refactor of the engine's code starts from a record: the owner's rules written down, the analysis and its baseline readings in the tree, and the refactor's steps filed (the proposal's step 0; DEC-408)
accepts:    (1) the rules of the refactor, as the owner's words and answers of 2026-12-10 give them (DEC-408), are a list in `DEV_MANUAL.md`, each rule with one example from `src/` of what it keeps and one of what it removes; the text of the project rule for `AGENTS.md` is drafted in the step's lines for the diff DEC-409 (3) shows the owner, and `AGENTS.md` is not edited here; (2) the analysis of 2026-12-10 is brought into `adocs/data/` as this step's record (the plan and the findings on style, board, search, evaluation, front end and the compiler's readings), each count the later steps rely on re-derived by a script kept beside it at the step's commit: lines of code and comment by file, the symbols of the engine library that only tests and tools use, struct sizes from the compiler, the mutants anchored on source text by file, the symbol citations pending step files make into `src/`, and the bench's nodes-per-second noise; a count that does not re-derive is corrected and said; (3) the proof each class of change owes is written once, in the plan: object code byte-identical for a comment-only commit, INV-6 for a behaviour-neutral change with every re-anchored mutant shown still killed, DEC-266's floor for a speed claim, and the closing non-regression SPRT; the script that proves a comment-only commit is written, with its self-test seeing a planted code change red; (4) the proposal's steps 1 to 12 are written as step files, each with testable accepts, its `touches:` and its place behind the pending `src/` work it has to follow; S386 is widened by a dated amendment and not rewritten; step 8's file holds the checkpoint: its result is shown to the owner and steps 9 and 10 start on his word; what becomes of S311 to S313 is proposed; (5) the Open-list entries are proposed in the lines file, and nothing in `src/` changes
touches:    DEV_MANUAL.md, adocs/data/, adocs/plan_todo/, tests/CMakeLists.txt, tests/test_object_identity.py, tools/object_identity.py
excludes:   any change under `src/`; `AGENTS.md` and `CLAUDE.md`; tests' and tools' own code, which the owner left out of the refactor; the zero-weight evaluation terms, which stay
decisions:  DEC-408, DEC-266, DEC-141, DEC-392, DEC-342
closes:
paused_by:
author:     Opus 5.5 subagent, 2026-12-10, briefed by the coordinator (DEC-185)
done:       2026-12-10, by the subagent in the worktree `chesso-s423` at `2f874677`, staged, nothing committed; the coordinator commits; three rounds, the second and third after the fast checks. (1) Fifteen rules in `DEV_MANUAL.md`'s "Code style of the engine (`src/`)", his words quoted, each rule with a line of `src/` it keeps and one it removes or changes, 32 cited lines found at `2f874677` by `git show`, each clause traced to his words, his answers or the proposal in the checks file; the `STYLE` rule drafted for S437's diff, `AGENTS.md` not edited. (2) The record `adocs/data/S423_refactor_analysis.md` and nine `S423_*.py` scripts with their outputs, each re-run and `cmp`-identical; the owner's 2025 lines corrected to 4436 from 4185; the census reads release, tune and Debug links and folded constants, compile-time reads in constexpr and template bodies included, and every S446 candidate is compiled away in a scratch clone (61 definitions, all compile, two only with their candidate caller); the bench spread over six runs at nice 10 quiet 1.91 % (sd 0.63 %), loaded 2.35 %. (3) The proofs written once in the record, the SPRT's form with DEC-143's prices; `tools/object_identity.py` with `test_object_identity` (fast, six cases, run under the fixture's git environment), red on a one-token change and on a unit on one side only in the fixture and on a one-token change on the engine, identical on a 104-line comment cut. (4) S440 to S450 filed with `decisions:`, every `touches:` path existing; S386 amended by 24 appended lines. (5) Open-list entries and the clauses for S311 to S313 proposed in the lines file; `git diff` over `src/` empty. The TESTS command as `AGENTS.md` states it, at nice 10, on the round-two staged tree `846e64d`, 22:41:18 to 22:57:51: 104 of 104 fast in `build` and in `build-tune`, format check green; no second tier, nothing under `src/` changed. Round three changed no file under `src/`, `tests/` or `tools/` and ran no TESTS, by the coordinator's word: his commit gate runs both builds. `plan_prose_check.py` bare, `--prose`, `--citations`, `--touches`, `--gate` exit 0; `DEV_MANUAL.md` checked and changed (the style section); `MANUAL.md` checked, no change: nothing the engine does over UCI moved.

## Why

The owner asked on 2026-12-10 for the engine's code to be made smaller, plainer and his own in style before phase
one closes, and ruled the whole proposal with a checkpoint after its eighth step (DEC-408). The proposal and its
findings were written by five readers and one measuring agent at `2fb871b` and live outside the tree; a refactor
of twelve steps over two or three weeks needs its rules, its counts and its proofs where every implementer and
reviewer reads them.

## Order and price

Now; nothing in it waits for S126. One agent step, documents and scripts, one compile window for the baseline
readings. The proposal's steps 1 and 2 (the search and the transposition table's comments and dead code;
`leaf_walk` out of the engine library) follow S126's landing and S351, whose uncommitted diffs touch tests they
edit.

## Work

All at `2f874677`, in the worktree `chesso-s423`, nothing under `src/` changed. Commands and outputs are in the
step's checks file; the counts are the scripts' outputs under `adocs/data/`.

- The rules: `DEV_MANUAL.md`'s "Code style of the engine (`src/`)", fifteen rules, each with a line of `src/` it
  keeps and one it removes or changes, found by `git show`; checked against DEC-408's words and against `git blame` on the
  branch `bitboard` (its 2025 lines hold no lambda, no `namespace`, no `enum class`, one `class stopwatch_t`; the
  generator's lambdas there are 2026 lines). The `STYLE` rule for `AGENTS.md` is drafted in the lines file.
- The record: `adocs/data/S423_refactor_analysis.md` and the scripts `S423_lines.py`, `S423_findings.py`,
  `S423_symbols.py`, `S423_structs.py`, `S423_mutants.py`, `S423_citations.py`, `S423_asserts.py`,
  `S423_bench6.py`, each with its output. `src/` 22904 lines, 8945 comment; 265 mutants, 7 on comment text; 33
  citations from 59 pending step files; 1556 sections the engine does not reach, 45 symbols named by tests only;
  48 structs named, 46 found; 228 asserts in 13 files, no `__LINE__`. The findings file locates 102 rows, none
  missing. The owner's 2025 lines re-derive as 4436 of 5543, not the analysis's 4185.
- The proofs: written once in the record. `tools/object_identity.py` and `tests/test_object_identity.py` (fast,
  six fixture cases). On the engine in a scratch clone: 104 comment lines of
  `src/search.cpp` removed and a comment word changed, 21 of 21 objects identical in each build, exit 0; one
  token of `src/transposition_table.cpp` changed, that unit's objects differ in both builds, exit 1.
- The bench's spread, six runs of the Release binary at nice 10, 4586026 nodes each, twice: loaded (load 0.94,
  a reviewer's build running; `adocs/data/S423_bench6_loaded.txt`) sd 0.82 %, range 2.35 %; quiet (load 0.42, no
  `cc1plus`; `adocs/data/S423_bench6.txt`) mean 3904919 nps, sd 0.63 %, range 1.91 %, under DEC-266's 2 % floor.
  The later steps read against the quiet one.
- The steps: S440 to S450 filed in `adocs/plan_todo/`, the proposal's steps 1, 2 and 4 to 12; S386 widened by
  its dated amendment, nothing above it changed.
- Round two, after the fast check read "not fit" on five points. The census now links a tune and a Debug build too
  and reads the value of a folded constant by its use sites in `src/`: `CHESSO_PROJECT_SEED` is read by
  `init_zobrist`, `gen_masks` and `print_move` are named by Debug code, `search_param_count` and `search_param_info`
  by the tune build; S446's candidates are 63 symbols, 21919 bytes (after round three), and its keep reasons and accept (2) follow. The
  rules lost rule 1's `// clang-format off` clause, rule 4's "out-parameters" (S443 drops F26 with it), the
  bitboard loop form and round one's provenance-line wording; each remaining clause is traced to his words, his
  answers or the proposal in the checks file; rule 15 has its two lines. S440, S442 and S444 name S102's carried
  diff; S440 and S441 start after S126's landing and S351; S441 moves `leaf_walk` to `tools/support/` and widens the
  tools that read `src/` as the engine; S443 and S444 carry the second tier and S440, S442 to S445 S312's two guards
  in their accepts; S447 brings `generate_moves_body` and `make_move_impl` under rule 11; S449 and S450 say what
  they do if S447 and S448 are declined. The tool's test runs it under the fixture's git environment and has a
  sixth case, a unit on one side only; each new part was seen red on a break in a sandbox copy.
- Round three, after the second fast check. The census counts a read inside a constexpr, consteval or template body
  and on a constant expression's line: `outpost_score` is "engine reads its value", and S446's candidates are 63
  symbols, 21919 bytes. `adocs/data/S423_candidates_compile.py` blanks each candidate's definition in a scratch clone
  and compiles its unit with the release command: 59 of 61 definitions compile away alone, `count_legal_moves` and
  `get_ambiguous_move` with their one caller `move_to_algebraic`; the control `outpost_score` does not compile. S449
  no longer admits an id line and lists the two cited blocks rule 10 keeps; S443's comment commit drops the id in
  the Polyglot block; S441 touches `src/search.hpp`, follows S440, finds every place naming the old path by
  `git grep`, and its new test case is the support target on B only.
