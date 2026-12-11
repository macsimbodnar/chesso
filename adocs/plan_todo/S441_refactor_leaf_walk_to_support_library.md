id:         S441
goal:       `leaf_walk` leaves the engine library for a support library under `tools/support/` that the tests and the tools link and the engine does not (the refactor's step 2, DEC-408 (3)); no step alters play
accepts:    (1) first, `tools/mutation_check.py` accepts a mutant whose file is under `tools/support/` as well as `src/`, and still refuses any other path: a guard test in `tests/test_mutation_check.py` holds both halves, and a mutant of that guard (the path test widened to any file) is shown killed by it, command and output in this file; (2) a support library target built from `tools/support/` and linked by `test_leaf_walk` and `datagen` holds `leaf_walk.cpp` and `leaf_walk.hpp`, moved whole (`git mv`, content unchanged but for include paths and the comments that name their own old path); `chesso_engine` and `chesso_engine_trace` no longer compile it; (3) `tools/object_identity.py` builds and compares the support library's objects and reads the tokens of `tools/support/` as it does `src/`'s, so moved code is neither unbuilt nor unchecked, its fast test extended by one case, the support target present on B only (the shape accept (4)'s own run has, which the tool refuses with exit 2 today), reported as its objects on B only with exit 1, shown red on a break first; (4) the move's proof: the engine's objects byte-identical before and after, release and tune, every unit but the moved one, by `tools/object_identity.py`, whose only differences are the moved unit's lines (its objects on A only under the engine and on B only under the support library, `file src/leaf_walk.cpp on A only`, `file src/leaf_walk.hpp on A only` and the two `tools/support/` files on B only; exit 1, read as that), and the bench total is the parent's (`No functional change`); (5) the moved unit's release and tune objects, compiled at its new path, are byte-identical to its old ones (`cmp`, command and output in this file), and `test_leaf_walk` is green; (6) the nine mutants of `tools/mutants/S082_leaf_walk.py` are re-anchored on the new path in the same commit and each shown killed by `tools/mutation_check.py --only <id>`, verdicts in this file; (7) `cmake/pgo.cmake` no longer exempts `src/leaf_walk.cpp` (its header paragraph and its `set_source_files_properties` row go: the unit is no longer compiled into `chesso_engine`), and `./build_release.sh`'s three passes still complete with eight profile files; (8) `adocs/data/S423_lines.py` counts `tools/support/` as a row of its own beside `src/`, so the refactor's before-and-after totals neither lose the moved lines nor count them as engine; (9) `DEV_MANUAL.md`'s Layout names the support library and what goes in it; (10) every place that names the old path is found by tool and brought to the new one in the moving commit (rule 15): after it, `git grep -n 'src/leaf_walk'` prints nothing outside `adocs/`'s evidence (step files, `adocs/data/`, audit reports), the command and its output in this file; at `2f874677` it finds `src/search.hpp`'s comment on the probe the walk calls, four places in `DEV_MANUAL.md` (twice in "The release build: profile-guided", twice in "Generate self-play data and fit the evaluation"), `cmake/pgo.cmake`, `tests/CMakeLists.txt`, `tools/datagen.cpp`, `tools/mutants/S082_leaf_walk.py` and the moved file's own comment
touches:    src/CMakeLists.txt, src/leaf_walk.cpp, src/leaf_walk.hpp, src/search.hpp, tools/support/, tools/CMakeLists.txt, tools/datagen.cpp, tools/mutation_check.py, tools/object_identity.py, tools/mutants/S082_leaf_walk.py, tests/CMakeLists.txt, tests/test_leaf_walk.cpp, tests/test_mutation_check.py, tests/test_object_identity.py, cmake/pgo.cmake, adocs/data/S423_lines.py, DEV_MANUAL.md
excludes:   any change to what the engine or `datagen` computes; the walk's own code and comments beyond include paths (rule 15 binds the next edit of them); the other test- and tool-only code (S446)
decisions:  DEC-408, DEC-141, DEC-142, DEC-421
closes:
paused_by:
author:
done:

## Why

The owner's answer (3) of 2026-12-10 (DEC-408): the test- and tool-only code that moves cleanly goes to a support
library the tests link. `src/leaf_walk.cpp` is `datagen`'s corpus walk: 248 lines, 410 with `src/leaf_walk.hpp`.
The census of S423 (`adocs/data/S423_symbols.txt`) finds none of its external symbols reached from the engine's
`main` in a release, a tune or a Debug link; `test_leaf_walk` and `datagen` name them.

The library lives under `tools/support/`, not under `src/`: `src/` holds what ends in the engine (the coordinator's
ruling on S423, which the owner may overturn; S423's lines file states the alternative). Three things read `src/`
as "the engine" and would otherwise lose the moved code: `tools/mutation_check.py` refuses a mutant whose file is
outside `src/` (its loader, "is outside `src/`"), `tools/object_identity.py` builds only the targets of
`src/CMakeLists.txt` and reads only `src/`'s tokens, and `adocs/data/S423_lines.py` counts only `src/`. Accepts
(1), (3) and (8) widen each before or with the move. S446's accept (6) follows the same rule for what it moves.

## Order and price

Second, after S440: both edit `src/search.hpp` (S440's comment commit and this step's one comment naming the walk's
path). It starts after S126's landing and S351 have landed: both of their uncommitted diffs touch
`tests/CMakeLists.txt`, which this step edits. Of the pending steps whose `touches:` name `src/search.hpp`, only
S440 comes before it (S444 and S447 follow), and S386, whose `touches:` name `src/` whole, follows it. It creates
the support library S446 later fills.

Proof class: a tool change first (a guard test and its killed mutant), then a move, by object identity of every
other unit and the bench total; nine mutants re-anchored and killed; the release build's three PGO passes. No second
tier: neither the generator, `make_move`, `unmake_move` nor the search is touched. Agent work about a day; machine:
four object builds, nine mutation runs and one `./build_release.sh`. No step alters play.
