id:         S435
goal:       `DEV_MANUAL.md` is rewritten in the order a newcomer works -- build, test, format, measure, play, rate, tune, tools -- each fact once and the per-step history out, that history left to the step files and git (the owner, DEC-409 (2))
accepts:    (1) the manual's sections stand in that order, with a line at its head saying that what it said at a step is `git show <sha>:DEV_MANUAL.md`; each fact is stated once, with a pointer where another document holds it; no paragraph narrates a step's history that the step's file holds; (2) three or four commits, one per group of sections, each `No functional change` and each with the TESTS gate green in both builds; (3) the TESTS command stays fenced once and byte-equal with `AGENTS.md`'s (`--gate`), and every number `--params` reads in the manual keeps a form it reads; (4) `adocs/data/S358_archive_table.py` is run over `.tuning/` with `--repo` at the parent and at each commit (the same folder, the same cache), and the two tables' status per entry are diffed: an entry whose status moves because the manual stopped naming it is listed with the record that still names it, and none moves to `no record`; the run-directory paths the manual names before (62 strings naming 40 of the entries of 2026-12-10, S419's reading) and after are listed in the step's record; (5) every `adocs/data/` path the removed text names is still named by another tracked file, shown by a script; `adocs/data/S414_index_check.py`, and `adocs/data/S385_provenance.py` on a scratch commit, exit 0; (6) a heading that code or a test quotes (the gate's messages name "Build"; comments in 20 files name sections such as "Test" and "The gate") is kept, or every quoting site is edited in the same commit, found by a search the stamp shows; (7) the step says what becomes of three lists the manual holds -- the refactor's rules S423 writes, what the gate test's rows do not hold (S417, DEC-410), and S420's -- each kept once in its section
touches:    DEV_MANUAL.md, tools/, tests/, adocs/data/
excludes:   `AGENTS.md`, and the TESTS command's change of DEC-416 (b), which S437 lands in both files in one commit; `src/`; any test's assertion and any check's behaviour; `MANUAL.md`, `TOOLCHAIN.md` and `adocs/specs.md`, which are S436's
decisions:  DEC-409, DEC-017, DEC-416, DEC-401, DEC-410, DEC-408, DEC-140
closes:
paused_by:
author:     Opus 5.5 subagent, 2026-12-17, briefed by the coordinator (DEC-185)
done:

## Why

The manual is 10054 lines at `2f87467`. S419's counts: 1584 lines name a step or a decision, 346 carry a dated
clause, 268 share a ten-word run with another document; "Test" alone is 3554 lines, "The gate" 1735 and "The node
signature" 1055, a per-step account of bench totals that every commit's `Bench:` trailer already holds. The owner
ruled the rewrite without per-step history (DEC-409 (2)).

## Order and price

After S433 (true statements and their check first) and S434 (its ruled lines and its proposal frame the rewrite); after S423, which writes
the refactor's rules into this manual; while no other step edits the same section (S424 and S386 also edit the
manual). Before S391. The largest of the clean-up's steps by lines: agent work, three or four commits, and S358's
table run at the parent and at each commit, with its cache.

## The record

**The plan, four commits** (base `72af7d6d`, 10827 lines). Each commit leaves the file whole and true: a group
not yet rewritten stands under its present headings.

| part | sections | lines before |
|---|---|---:|
| 1 | head, Layout, Build (with the flags, the clang build, the instruction set, the release build, the tune build), Format, Code style (moved after Format) | 637 |
| 2 | Test: the labels, the sandbox rules, the gate, the extra gate, the Debug self-play habit, mate safety, the stale-timer stress, goldens, the mutation check | 3816 |
| 3 | Measure (with Profile), Play games, Rate (with the reference engines) | 2977 |
| 4 | Tune (SPSA, the lazy evaluation margin, self-play data and the fit), Tools (the archive, magics and keys, the book, game analysis, error profiles), the head's line on the order | 3397 |

**Part one, 2026-12-17.** 637 lines to 593. The head says what the file holds and that what it said at a step is
`git show <sha>:DEV_MANUAL.md`; it does not yet claim the newcomer's order, which holds only after part four.

- Stale, corrected: `RfpMargin`'s default given as 75 in the readback example (the code ships 63); the release
  build's option lines given as three (`test_uci_surface` asserts five); `Use Book`, which is `OwnBook`, and `Hash`
  called log-only on a bad value (it refuses over UCI in both builds); `fastchess.sh`'s book given as the 175 MB
  unbalanced one (it plays `noob_3moves.epd`); the trace library's linkers missing `margin_census` and
  `test_audit_design`; `adocs/` said to hold a testing ledger; the `avx2` row's "the switch S032's magic path keys
  off" (no source reads `__BMI2__`; S032 is carried, not built); Format silent on the `adocs/` and
  `tests/third_party/` exclusions and on the workstation's `CLANG_FORMAT_MAJOR=22`; the release workload said to be
  drawn (it is the first 16 rows of each phase, in file order); and, found by the clean reading of round two,
  `count_bits` said to run "in `game_phase`, and throughout move generation" (`game_phase()` returns
  `board->phase`; `src/bitboard.cpp` has five uses), a sentence the old text had too.
- Put back in round two, each a reason or a check the first cut had dropped: why a profile-guided binary is timed
  on positions it was not trained on; that a release binary's `chesso bench` equals `build/`'s; the root
  `.clang-format-ignore`, empty on purpose; the node-count check driven over UCI by hand, since
  `tools/search_bench.py` sends no `setoption`; "a refused search parameter", since `Hash` refuses in both builds.
  Explained at first use: the owner, the workstation, the Mac; what `not_plain_release()` checks; the doctest URL
  check as steps; why the clang stage needs `CLANG_FORMAT_MAJOR=22`.
- Out, held elsewhere: the per-step history of the tune build (S073, S137), the release-build gap (S302), the PGO
  run's table and resolution (S104), the LTO run's figures (S270), the padding run's layouts (S273), the clang
  incident's functions (S340), the libc++ case's counts (S341), the submodule URL's history (S413), the owner's words
  quoted in the code-style preamble (DEC-408).
- Quoting sites edited: `tools/spsa_driver.py`, three comments that quoted the removed `RfpMargin` node counts.
- Headings kept for their quoting sites: "Build" (`tools/gate.sh`, `fastchess.sh`, `rating.sh`, `tools/gate_extra.sh`),
  "The tune build" (`tools/spsa_driver.py`), "Code style of the engine (`src/`)" and its rule numbers (S386, S442,
  S443, S454), "Wait for `bestmove` when you script it" (`build_release.sh`); "The instruction set, and which binary
  ships" and "The release build: profile-guided, one arch at a time" kept, now level three under Build.
- Accept (4): the manual names the same entries of `.tuning/` before and after (`S419_disk.py --check`, both texts
  against one listing: 42 at round one, 41 at round two, `coord/NO_COMPILE` having left the disk), and 68 distinct
  `.tuning/` strings before and after. The table itself is owed at each commit, the coordinator's run: at
  the parent and at the part's commit, the same folder and cache, its status per entry diffed.
- Accept (5): no `adocs/data/` path left the manual (395 before, 395 after).
- Accept (7): the refactor's rules (S423) stay once, in "Code style of the engine (`src/`)", the fifteen rules as
  written; the gate test's list (S417, DEC-410) and S420's list are part two's.
