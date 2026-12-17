id:         S433
goal:       the false statements S419 found in the manuals are fixed, and every statement about a flag, a default, a path or a command in the manuals that a script can check is checked by one, held by a fast test (DEC-017, DEC-409)
accepts:    (1) three of the false statements of `adocs/data/S419_inventory.md`, section 1, are corrected to what the code does, each traced to its code path: the fit `src/eval_tables.hpp` carries, in `DEV_MANUAL.md` (S083's, not S028's); the fast tests that need python-chess, in `DEV_MANUAL.md` (`test_s379_oracle` and `test_s379_classify` beside `test_bare_fen_relay`); the arches `build_release.sh` takes, in `MANUAL.md`; the fourth outside the rule files, where parallel search sits, lies in `adocs/specs.md`'s "Open items", which S386's accept (2) brings to DEC-394, and is left to S386; the three in `AGENTS.md` and `CLAUDE.md` are written as hunks in the step's lines for S437's diff and not applied; (2) a standard-library script reads `DEV_MANUAL.md`, `MANUAL.md`, `TOOLCHAIN.md` and `adocs/specs.md` but its "Open items" section and checks each statement of a form it recognises: a flag in a fenced command exists in the named tool's source, a backticked repository path exists in the tree, a stated default of a script's variable equals the script's own `${VAR:-default}`, and a stated default of a UCI option equals the engine's option line; the forms, and what it does not check, are listed in its docstring; (3) every statement it finds false at the step's base commit is fixed, or listed in the stamp with why it is not a statement about the tree (a planted example, a path narrated as removed); a fix that stops naming a run-directory entry or an `adocs/data/` path is listed with the tracked file that still names it, `adocs/data/S419_disk.py --check` over the old and new text showing which entries it named; (4) a fast test runs it over the tree and goes red on a planted false statement of each form, red first observed; `tests/test_uci_surface.cpp`, `--params` and `--gate` green; the TESTS gate in both builds green
touches:    DEV_MANUAL.md, MANUAL.md, TOOLCHAIN.md, adocs/specs.md, tools/, tests/, tests/CMakeLists.txt
excludes:   `AGENTS.md` and `CLAUDE.md`, whose hunks S437 carries; `adocs/specs.md`'s "Open items" section, S386's; a rewrite of any section, which is S435's and S436's; `src/`; `README.md`, the owner's
decisions:  DEC-409, DEC-017, DEC-392, DEC-142
closes:
paused_by:
author:     Opus 5.5 subagent, 2026-12-17, briefed by the coordinator (DEC-185)
done:       2026-12-17 03:23 CET, by the subagent in the worktree `chesso-s433` at `59377168`, staged, nothing committed; the coordinator commits. (1) `DEV_MANUAL.md`'s python-chess tests (three, `test_s379_oracle` and `test_s379_classify` added) and `MANUAL.md`'s arches (`CHESSO_ARCH`'s four, `build_release.sh` refusing `native`) corrected and traced; the fit was already true at the base (`e1087601`, S126); S419's (1), (6), (7) are hunks for S437, (5) is S386's. (2) `tools/doc_statement_check.py`, four forms, read 200 flags, 1609 paths, 9 variable defaults, 15 option defaults; round two, after the fast check, tightens FLAG, drops the caller's git configuration, skips doctest flags, reads a bare value whole and `value` by default. (3) no false statement about the tree; 20 texts excepted, each with its reason, `datagen --allow-tactical` the twentieth; no fix stops naming an entry, `S419_disk.py --check` 0 and 0. (4) `test_doc_statements`, red first on a planted statement of each form in `TOOLCHAIN.md`; all thirteen checker mutants killed, the excludes-file one after round three's case; `--params`, `--gate`, `--citations`, `--touches`, `--prose`, `test_plan_citations`, S414 and S385 on a scratch commit green. Not run here: `test_uci_surface` and the TESTS gate in both builds, the coordinator's commit gate; python 3.9 and macOS. `MANUAL.md` and `DEV_MANUAL.md` checked and changed; `TOOLCHAIN.md` and `specs.md` checked, no change; no behaviour change, so no `specs.md` wording; `src/` untouched.

## Why

DOCS asks that a statement about a flag, a default or a path be traced to the code that produces it. S419 found
seven false statements among 31 the analysis checked by hand, all seven still false at `2f87467`, and 2 false of
27 in a seeded sample. Nothing checks such statements today but `test_uci_surface` (names only) and `--params`
(search parameters only), so a rewrite of the manuals would carry the rest unchecked.

## Order and price

After S432, before S435 and S436, so that the rewrites start from true statements and keep the check that holds
them. Agent work: one script, one fast test, about a dozen lines of documents; no machine beyond the gate.

## Work, 2026-12-17

Tree: the worktree `chesso-s433` at `59377168`, staged, nothing committed. Scratch under the coordinator's
`.tuning/coord/S433/`.

**Where the check lives.** `tools/doc_statement_check.py`, run by `tests/test_doc_statements.py`
(`test_doc_statements`, fast). `tools/` because it is a tool a writer runs after editing a manual, beside
`tools/plan_prose_check.py`, and the fast label runs it over the tree; `adocs/data/` holds a step's evidence, not a
check the gate keeps. It imports `search_params()` from `tools/plan_prose_check.py` rather than parse the list again,
and does not read what `--params` reads (a search parameter's table row and prose default).

**The forms**, each in the docstring with what it compares and what it skips. Counts at this tree, the step's own
paragraph included: FLAG 200, PATH 1608, VAR 8, OPTION 15.

- FLAG: a flag in a fenced command occurs as a whole token in the program's source; the program a tracked file, or
  `build*/<dir>/<name>` built from `<dir>/<name>.cpp`; a program path under a tracked top-level directory that names
  no tracked file is false.
- PATH: a word with a `/` in a code span outside fences, starting at a tracked top-level entry, is a tracked file or
  directory, or a target an `add_executable` declares (`tools/tuner`, `src/chesso`).
- VAR: "`VAR` defaults to", "(default", ", by default" against the `${VAR:-default}` of the nearest script named
  before it in its section, else of the one script that has one; ambiguous is false.
- OPTION: `option name` lines, `MANUAL.md`'s table rows and three prose forms against the golden
  `expected_option_lines` of `tests/test_uci_surface.cpp`, which that test holds verbatim against the binary's `uci`
  reply; the tune build's lines against `src/search_params.hpp`. The engine is not run.

**Skipped by rule, not by list**: a word with `<>*?[]{}$~` or `...` (placeholders, globs); a path git ignores
(`.tuning/`, `build/`, `books/*.epd`) or under a submodule; a path not starting at a tracked top-level entry (the
owner's machine, a bare file name); a program not in the tree; a doctest binary's own flags; a variable no script
reads as `${VAR:-...}`. **Named, with reasons, in `NOT_ABOUT_THE_TREE`**: 18 path texts of `DEV_MANUAL.md` and one
of `specs.md`, below. An entry that matches no false statement is red, and so is a form that matches nothing.

**False statements the check found at `59377168`**: none about the tree. Each one it reads false is one of these,
excepted with its reason:

- planted examples, the untracked files the gate's source rules refuse: `src/.DS_Store`, `src/.a.cpp.swp`,
  `tests/.test_search.cpp.swp`, `tools/.DS_Store`, `tests/vector`, `tests/third_party/nlohmann/vector`,
  `tools/json.py`, `adocs/data/json.py`, `tests/json.pyc`, `cmake/version.h.in`, `cmake/sub/x.cmake`;
- planted examples of a log path spelt two ways: `adocs/data/./x.log`, `adocs/data/x.log`;
- the throwaway repository's file of `tests/test_mutation_check.py`: `src/x.cpp`;
- narrated as gone: `tools/eval_model.hpp` and `tools/tuner_model.hpp` (deleted at S276), `.tuning/anchors.py` (moved
  at S192), `adocs/data/S231_sprt_pinned.sh` (the text says it does not exist), and `specs.md`'s `adocs/testing.md`
  (deleted by the moltke v1 migration, DEC-109).

**S419's seven.** (1, 6, 7) in `CLAUDE.md` and `AGENTS.md`: hunks written for S437, not applied. (2) the fit in
`DEV_MANUAL.md`: already true at the base. `e1087601` (S126) rewrote "That fit is the one in `eval_tables.hpp`
today" to "the file's fit today is the one the provenance record's row for it names", and
`src/eval_tables.hpp`'s comment says the same ("Which fit, and on what, is recorded in the provenance record's
row"). The row in `adocs/data/S385_provenance.py` `file_row('src/eval_tables.hpp'` names S126's T0 fit, so the fit
is neither S028's nor S083's now. Nothing left to edit. (3) `DEV_MANUAL.md` "One fast test needs python-chess" is
now "Three", naming `test_s379_oracle` and `test_s379_classify`. `tests/CMakeLists.txt` passes
`${CHESSO_CHESS_PYTHON}` to both, labels them `fast` with `SKIP_RETURN_CODE 77`, and both scripts' `self_test`
import `chess`, re-exec under that python or return `SKIP`. The paragraph's singular "the test", "the relay" follows
it. (4) `MANUAL.md` "the same four `build_release.sh` takes" is now "the four `CHESSO_ARCH` takes", and
`build_release.sh` takes the first three and refuses `native`. `cmake/arch.cmake` lists `bmi2 avx2 portable
native`; `build_release.sh`'s `case` takes `bmi2|avx2|portable|all` and exits 2 on `native`. (5) is in
`specs.md`'s "Open items", S386's.

**Accept (3)'s disk reading.** No fix stops naming a run-directory entry or an `adocs/data/` path: the removed lines
name no `adocs/data/` path, and `S419_disk.py --check --tuning <main>/.tuning` over the removed and the added text
reads 0 entries named in each, of 2392.

**Red first.** One false statement of each form appended to `TOOLCHAIN.md` and `test_doc_statements` run
(`Tree`), each red with the statement named, then the file restored: FLAG `tools/plan_prose_check.py
--planted-flag`, PATH `tools/planted_missing.py`, VAR `REF=HEAD~2` against `fastchess.sh`'s `${REF:-HEAD}`, OPTION
`Hash=64` against 16. Six mutants of the checker, each killed: FLAG, PATH, VAR and OPTION-prose verdicts forced true;
the stale-exception and empty-form checks removed.

**Not checked, and not claimed**: what a flag does; a flag in prose or in an inline command; a path in a fence other
than a program; a code span wrapped over more than one line break; a default stated about a CMake or C++ name
(`CHESSO_ARCH`); prose statements of other shapes, which is where three of S419's seven live (the fit, the test
count, the arches); `AGENTS.md`, `CLAUDE.md`, `README.md` and the plan files. The check over those three reads 34
paths and no false one. Python 3.9 is not on this machine: both files parse under `ast.parse(feature_version=(3,
9))`, and they ran under 3.12 only. macOS was not run.

## Round two, 2026-12-17, after the fast check

The fast check (`S433_review.md` in the coordinator's scratch) found the check too loose in one form and dependent
on the caller's git configuration. Each fix below has a planted case. On round one's code, each case was observed to
read the wrong way first:

1. **FLAG counted a flag named anywhere in the source.** Fixed: a flag counts only as a string literal or, in a
   shell script, as a case pattern (`parses`). The planted `build/tools/datagen --allow-tactical` read true on round
   one and reads FALSE now. At the tree it turns red `DEV_MANUAL.md`'s fenced S065 command. The paragraph narrates a
   past run: "S065's, made before S082 by", then "which `datagen` refuses since S082". So it is excepted with that
   reason, and the statement stays as history. The other 199 flags still pass.
2. **The ignore rule read the caller's git configuration.** Fixed: `GIT_CONFIG_GLOBAL` is `os.devnull`,
   `GIT_CONFIG_NOSYSTEM=1`, `core.excludesFile` is `os.devnull`, and `tracked_ignores` counts a path as ignored only
   by a non-`!` pattern of a tracked `.gitignore`. Planted: a global `*.log` at the XDG default and through
   `core.excludesFile`. On round one it hid `adocs/data/S999_missing_run.log` (FLAG 0, PATH 0); now it reads FALSE.
   A record unit case covers `.git/info/exclude` and the negation. Outside a checkout the check now prints that it
   needs a git checkout and exits 2. Round one gave a `CalledProcessError` traceback, exit 1. The fast suite runs
   in a checkout, so a repository is required, not emulated.
3. **A doctest binary's long flags read FALSE.** Fixed: every flag of a C++ source that includes `doctest.h` is
   skipped. Planted: `build/tests/test_movegen --test-case="x" --success` read FALSE twice on round one; now it is
   not read. Round one's detector also took `tools/plan_prose_check.py` for a doctest source, because its text
   names `doctest.h`. That cost nothing at the tree, where it only skipped short flags.
4. **VAR cut a bare value at `~`.** Fixed: a bare value runs to the next space or backtick, trailing `.,;:)`
   dropped. Planted: "`REF` defaults to HEAD~3" read `REF=HEAD` true on round one; now `REF=HEAD~3` is FALSE.

On the coordinator's notes:

- `RELAY_PYTHON`'s sentence ("names the python, `~/.venv/chess/bin/python` by default") is one more plain form,
  "`value` by default" after the variable's name with no other code span between. It is now recognised, with `~/`
  read as `$HOME/`. Planted: `~/other/python` was not read on round one and reads FALSE now.
- `TC` and `HASH` are stated apart from their names ("The defaults — `8+0.08` and `16` MB —"). No plain form covers
  that, so the docstring and `DEV_MANUAL.md` name it as the limit.
- The FALSE, STALE and EMPTY messages now say where to act; round one's planted STALE, EMPTY and FALSE cases fail on
  the new wording.
- The manual's commands show `-B`. The script also sets `sys.dont_write_bytecode` before loading
  `plan_prose_check`, so a run without `-B` writes no `__pycache__`. "Its session" is now "The relay test's
  session".

Readings at this tree: FLAG 200, PATH 1608, VAR 9, OPTION 15, 20 texts excepted, none false. Thirteen checker mutants
were run against the test, and twelve were killed in round two. The thirteenth drops `core.excludesFile=/dev/null`,
and round two called that line redundant. That was false; round three corrects it. Each form's planted tree red was observed again in `TOOLCHAIN.md`, and the file was
restored. `test_s380_causes` runs its oracle part under a hard-coded `~/.venv/chess/bin/python`; it is left as it is.

## Round three, 2026-12-17, after the delta check

1. **`core.excludesFile=/dev/null` is load-bearing.** `check-ignore -v` prints only the winning pattern, and a
   caller's directory pattern (`books/`) wins over the tracked `books/*.epd` for a path under it. `tracked_ignores`
   then drops that record, and the path reads FALSE. The code comment now says so. A planted case covers it: an
   XDG `git/ignore` holding `books/`, and a document naming `books/no_such.epd`. It must stay unread (exit 0, PATH
   0). It was observed red first on round two's code without the `-c` (FALSE PATH `books/no_such.epd`), and green
   with it. All thirteen mutants are now killed.
2. **`.git/info/exclude` can shadow the same way, and it cannot be turned off.** The docstring and
   `DEV_MANUAL.md` state this limit in a sentence. They and the commit message no longer say "never the caller's git
   configuration". Main's `info/exclude` holds no directory pattern today.
3. **The by-default form** leaves a statement unread when the words before the value end in "under", "in" or
   "below": those name where the default lies, not the default. Planted: "`OUT` names the run directory, under
   `.tuning/` by default", with "in" and "below" too. On round two's code each read FALSE `OUT=.tuning/` against
   `fastchess.sh`'s `$repo/.tuning/sprt_...`; now none is read.

Readings: FLAG 200, PATH 1609 (the new limit sentence names `books/`), VAR 9, OPTION 15, 20 excepted, none false; 30 tests OK.
