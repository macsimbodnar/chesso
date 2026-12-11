id:         S449
goal:       a fast test holds `src/` to the rules of its code style that a script can check, so the refactor's result does not drift back (the refactor's step 11, DEC-408 (6))
accepts:    (1) a test registered in `tests/CMakeLists.txt` with the label `fast` reads every file git tracks under `src/`, comments and literals told apart from code, and fails naming file and line on: `class`, `virtual`, `enum class`, `namespace` and smart pointers in code; a lambda that is not a `std::thread`'s body; `colour`; a comment line naming a step, decision or audit id; commented-out code; a comment block over three lines; a function over 150 lines that is not on the test's own list of search routines and parsers; each check traced to its rule number in `DEV_MANUAL.md`'s "Code style of the engine (`src/`)", and the rules a script cannot check named there as such; (2) red first: each check seen failing on a planted violation in a sandbox copy of `src/` outside every checkout, and the test green on the tree; (3) the exceptions the tree still needs at this step (the evaluation's term functions over 150 lines, phase two's; a namespace a test binds) listed in the test with the reason, each one shown needed by removing it in the sandbox; among them the two cited blocks rule 10 keeps in place, both over three lines: the Polyglot table's source above `polyglot_randoms` in `src/openings.cpp` and splitmix64's dedication above `project_random_next` in `src/bitboard.cpp`, each with no step, decision or audit id left in it; (4) if the owner declined S447 at S446's checkpoint, or S447 left a function whole on his word, the functions over 150 lines that are neither a search routine nor a parser (`generate_moves_body` and `make_move_impl` at `2f874677`) are on the test's exception list with the decision that left them, and `DEV_MANUAL.md`'s rule 11 names them in the same commit; a declined S448 changes nothing here, its changes being no style check; (5) `DEV_MANUAL.md`'s rule list says which rules the test checks; `AGENTS.md`'s `STYLE` rule is S437's, not this step's
touches:    tests/CMakeLists.txt, tests/, DEV_MANUAL.md
excludes:   any change under `src/` (a violation found is a finding for the step that owns its file, or a step of its own); `AGENTS.md`; tests' and tools' own style
decisions:  DEC-408, DEC-142, DEC-409
closes:
paused_by:
author:
done:

## Why

DEC-408's answer (6): the style rule becomes a project rule in `AGENTS.md`, its list in `DEV_MANUAL.md`, with one
fast test for what a script can check. S423 wrote the list; S437 carries the `AGENTS.md` rule in the one diff of the
rule files the owner sees (DEC-409 (3)).

## Order and price

After S448, the last refactor step that changes `src/`, so the test is written against the refactored tree and
adds exceptions only for what the owner kept. If the owner declines S447 and S448 at S446's checkpoint, this step
follows S446 directly, with accept (4)'s exceptions; if he declines one, it follows the other. Its commit is the candidate of S450's SPRT.

No `src/` change, so no proof class beyond the test's own red-first cases. Agent work a day; machine: the gate.
No step alters play.
