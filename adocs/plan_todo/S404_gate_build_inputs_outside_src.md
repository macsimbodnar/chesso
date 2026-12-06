id:         S404
goal:       S400's both-mode rule extended to the build inputs outside `src/` -- `CMakeLists.txt`, `cmake/`, `tests/`, `.clang-format` -- for untracked files the build reads and index flags that hide an edit, or the reason recorded why not
accepts:    (1) the inputs listed from the build, not from memory: what the top-level `CMakeLists.txt`, `src/CMakeLists.txt`, `tests/CMakeLists.txt` and `cmake/` read by glob, `include`, `add_subdirectory` or `configure_file`, what the suite's tests read from `tests/`, and what `clang-format.sh` reads, each named in the step file with the command it was found by; (2) a test first, red on today's gate, for each class: an untracked file the build reads outside `src/`, where a glob or a directory read makes one possible, and a tracked input marked skip-worktree or assume-unchanged and edited, each passing both modes today; (3) the gate refuses each in both modes before the suite, by S400's reading -- `git ls-files --others --directory --no-empty-directory` and `git ls-files -s -v` with each flagged entry read by `git hash-object` -- naming the path and the remedy; or, for an input where a refusal costs more than it buys, a decision proposed saying why it stays unasked; (4) no ordinary checkout refused: the main tree and every worktree at the step's parent, and a by-ref sweep in S400's form over the commits since S400, the same verdicts from both gates; (5) each new rule's mutants killed, in S400's script form; the TESTS gate in both builds and the format check green; `DEV_MANUAL.md` follows; no `src/` change
touches:    tools/gate.sh, tests/test_gate_script.sh, tests/CMakeLists.txt (only if a new part needs an entry), adocs/data/ (the mutant script and its table), DEV_MANUAL.md
excludes:   `src/`, which S400 covers; what the build does with its inputs; files the build does not read
decisions:  DEC-171
closes:
paused_by:
author:
done:

## Why

S400 made the gate refuse, in both modes, a file under `src/` that git does not track and a `src/` path whose index
flag hides its working file, because the suite builds the checkout and the commit holds only what git sees. The
same holds for every other input the build or the suite reads: an assume-unchanged edit to `tests/CMakeLists.txt`
or to a test script, or an untracked file a glob picks up, changes what the suite runs while both modes read the
tree as clean. S400 left them out of its scope and named them in its hand-back. Filler under DEC-171: none reaches
play, the UCI surface or a reported score.

## Order and price

After S400; gates in compile windows, a by-ref sweep of minutes.
