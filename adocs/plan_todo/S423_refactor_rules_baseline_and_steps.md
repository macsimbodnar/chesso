id:         S423
goal:       the refactor of the engine's code starts from a record: the owner's rules written down, the analysis and its baseline readings in the tree, and the refactor's steps filed (the proposal's step 0; DEC-408)
accepts:    (1) the rules of the refactor, as the owner's words and answers of 2026-12-10 give them (DEC-408), are a list in `DEV_MANUAL.md`, each rule with one example from `src/` of what it keeps and one of what it removes; the text of the project rule for `AGENTS.md` is drafted in the step's lines for the diff DEC-409 (3) shows the owner, and `AGENTS.md` is not edited here; (2) the analysis of 2026-12-10 is brought into `adocs/data/` as this step's record (the plan and the findings on style, board, search, evaluation, front end and the compiler's readings), each count the later steps rely on re-derived by a script kept beside it at the step's commit: lines of code and comment by file, the symbols of the engine library that only tests and tools use, struct sizes from the compiler, the mutants anchored on source text by file, the symbol citations pending step files make into `src/`, and the bench's nodes-per-second noise; a count that does not re-derive is corrected and said; (3) the proof each class of change owes is written once, in the plan: object code byte-identical for a comment-only commit, INV-6 for a behaviour-neutral change with every re-anchored mutant shown still killed, DEC-266's floor for a speed claim, and the closing non-regression SPRT; the script that proves a comment-only commit is written, with its self-test seeing a planted code change red; (4) the proposal's steps 1 to 12 are written as step files, each with testable accepts, its `touches:` and its place behind the pending `src/` work it has to follow; S386 is widened by a dated amendment and not rewritten; step 8's file holds the checkpoint: its result is shown to the owner and steps 9 and 10 start on his word; what becomes of S311 to S313 is proposed; (5) the Open-list entries are proposed in the lines file, and nothing in `src/` changes
touches:    DEV_MANUAL.md, adocs/data/, adocs/plan_todo/, tests/
excludes:   any change under `src/`; `AGENTS.md` and `CLAUDE.md`; tests' and tools' own code, which the owner left out of the refactor; the zero-weight evaluation terms, which stay
decisions:  DEC-408, DEC-266, DEC-141, DEC-392, DEC-342
closes:
paused_by:
author:
done:

## Why

The owner asked on 2026-12-10 for the engine's code to be made smaller, plainer and his own in style before phase
one closes, and ruled the whole proposal with a checkpoint after its eighth step (DEC-408). The proposal and its
findings were written by five readers and one measuring agent at `2fb871b` and live outside the tree; a refactor
of twelve steps over two or three weeks needs its rules, its counts and its proofs where every implementer and
reviewer reads them.

## Order and price

Now; nothing in it waits for S126. One agent step, documents and scripts, one compile window for the baseline
readings. The proposal's steps 1 and 2 (the search and the transposition table's comments and dead code;
`leaf_walk` out of the engine library) touch files no pending diff touches and follow at once.
